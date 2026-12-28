"""Plaat V.6: glasdeuren en binnenpuien, met zeventien patronen voor glas in lood (a tot en met q) en zeven deuren en puien."""
from i_40_dubbele_deuren import *
from shapely import set_precision

B_41 = '074L'; ROOD, GROEN, BLAUW, GEEL = 19, 20, 21, 22


def lijn_41(*p): return LineString(p)


def draden(V, steek, x, y, hoeken=(45, -45)):
    """Een net van schuine lijnen door het punt (x, y), met `steek` als afstand langs de regel."""
    a, b, c, d = V; n = int((c-a+d-b)/steek)+2; h = d-b+c-a
    return [LineString([(x+k*steek-s*h, y-h), (x+k*steek+s*h, y+h)]) for k in range(-n, n+1) for s in [1 if w > 0 else -1 for w in hoeken]]


def rooster_(x0, x1, y0, y1, X=(), Y=()): return [LineString([(x, y0), (x, y1)]) for x in X]+[LineString([(x0, y), (x1, y)]) for y in Y]


def stukken_(p, n=36):
    """Verdeel een net van lood in kleine stukken zonder gaten. Elke naad heeft aan beide kanten dezelfde punten, zodat hij in de viewer wegvalt."""
    uit = halveer(p, n); P = np.unique(np.round([c for e in uit for c in e.exterior.coords], 2), axis=0) if len(uit) > 1 else None; r = []
    for e in uit:
        if P is None: return uit
        q = [(round(x, 2), round(y, 2)) for x, y in e.exterior.coords]; w = []
        for a, b in zip(q, q[1:]):
            w.append(a)
            for k in (0, 1):
                if a[k] == b[k] and a != b: lo, hi = sorted((a[1-k], b[1-k])); m = sorted(P[(P[:, k] == a[k]) & (P[:, 1-k] > lo) & (P[:, 1-k] < hi)][:, 1-k].tolist(), reverse=a[1-k] > b[1-k]); w += [(a[0], y) if k == 0 else (y, a[1]) for y in m]
        r.append(Polygon(w))
    return [e if e.is_valid else o for e, o in zip(r, uit)]


def halveer(p, n):
    """Halveren door het midden, tot elk stuk eenvoudig is."""
    uit = []
    for e in delen(p):
        if not e.interiors and len(e.exterior.coords) <= n: uit.append(e); continue
        x0, y0, x1, y1 = e.bounds; q = [r.centroid for r in map(Polygon, e.interiors)] or [e.centroid]; k = int(y1-y0 > x1-x0); w = sorted((r.x, r.y)[k] for r in q)[len(q)//2]; w = round(min(max(w+.17, (x0, y0)[k]+.1*(x1-x0, y1-y0)[k]), (x1, y1)[k]-.1*(x1-x0, y1-y0)[k]), 2)
        if max(x1-x0, y1-y0) < 1.2: uit += [Polygon(e.exterior)] if not e.interiors else zonder_gaten(e); continue
        for h in ((box(x0-1, y0-1, w, y1+1), box(w, y0-1, x1+1, y1+1)) if not k else (box(x0-1, y0-1, x1+1, w), box(x0-1, w, x1+1, y1+1))): uit += halveer(e.intersection(h), n)
    return uit


def loodraam(g, vak, L, U=0, b=1.1, ronds=(), tint=(), rand=1.5, dik=2.2, extra=None, open_=(), kleur=None, schijfglas=GLAS):
    """Glas in lood. `L` zijn de loodlijnen, `ronds` schijven (x, y, r, soort) met een eigen loodrand; soort 'b' is een gegoten rondel, 'k' een knop en 'v' vlak glas. Elk vlak tussen het lood is een los stuk glas; `tint` = [(x, y, glas), ...] kleurt het vlak waar dat punt in ligt; `kleur(x, y, opp, e)` geeft het glas van elk ander vlak en `schijfglas` dat van de rondellen en knoppen."""
    V = vak if hasattr(vak, 'bounds') else box(*vak); L = [LineString(l) if isinstance(l, (list, tuple)) else l for l in L]
    net = unary_union([l.buffer(b/2, cap_style=2, join_style=2, quad_segs=4) if l.geom_type != 'Polygon' else l for l in L]); s = [Point(x, y).buffer(r+b/2, quad_segs=12) for x, y, r, _ in ronds]
    for q in s: net = net.difference(q)
    net = unary_union([net, *[q.difference(Point(x, y).buffer(r-b/2, quad_segs=12)) for q, (x, y, r, _) in zip(s, ronds)], *([V.exterior.buffer(rand, join_style=2)] if rand else []), *([extra] if extra is not None else [])]).intersection(V.buffer(0)); net = set_precision(net, .01); dicht = net.buffer(.02, join_style=2).buffer(-.02, join_style=2); net = (dicht if abs(dicht.area-net.area) < .01*net.area else net).simplify(.03)
    for e in delen(net): e.area > .5 and glad(g, lambda e=e: [plaatje(g, q, dik, U-dik/2, LOOD) for q in stukken_(e)])
    rest = V.difference(net.buffer(-.12)); vol = unary_union([Point(x, y).buffer(r-b/2, quad_segs=12) for x, y, r, k in ronds if k != 'v']) if ronds else None
    if vol is not None: rest = rest.difference(vol)
    weg = unary_union([*open_]) if open_ else None; P = [(Point(x, y), m) for x, y, m in tint]
    for e in delen(rest if weg is None else rest.difference(weg)):
        if e.area > .7: k = next((m for p, m in P if e.contains(p)), None) or (kleur(e.centroid.x, e.centroid.y, e.area, e) if kleur else GLAS); glad(g, lambda e=e, k=k: plaatje(g, e.simplify(.04), .9, U-dik/2, k))
    for x, y, r, k in ronds:
        r = r-b/2+.05
        if k == 'b': schijf(g, x, y, [(r, 0), (r, .5), (r*.86, 1.1), (r*.72, .7), (r*.6, .5), (r*.5, 1.2), (r*.38, 1.4), (r*.26, .9), (r*.16, 1.9), (0, 2.2)], U-1.6, schijfglas, .6)
        elif k == 'k': schijf(g, x, y, [(r, 0), *[(r*math.cos(a), .4+r*.62*math.sin(a)) for a in (math.pi*i/14 for i in range(1, 7))], (0, .4+r*.62)], U-1.6, schijfglas, .6)


def boogstuk_(x, y, r, a0, a1, n=8): return [(x+r*math.cos(math.radians(a0+(a1-a0)*i/n)), y-r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]


def dambord(x, y, x0, y0, s, q=None, k=(GROEN, GLAS)):
    """De kleur van een ruit in een schuin net (steek s bij q): om en om, als op een dambord."""
    p, r = (x-x0)/s, (y-y0)/(q or s); return k[(math.floor(p+r)+math.floor(p-r)) % 2]


def paneel_a(g):
    c, y0, y1, s = 141.6, 98.8, 431.2, 39.8; m = 266.9; V = (c-65, y0, c+65, y1); I = (c-59, 106.2, c+59, 425.4); K = [(c+i*s, m+j*s) for i in (-1, 0, 1) for j in (-3.5, -2.5, -1.5, 1.5, 2.5, 3.5)]; k = [q for q in [(c+(i+.5)*s, m+j*s) for i in (-2, -1, 0, 1) for j in range(-4, 5)] if math.dist(q, (c, m)) > 52]
    grote = Point(c, m).buffer(49.6, quad_segs=24); h = [(c+a*(51.6), m+b*153.4) for a in (-1, 1) for b in (-1, 1)]; H = unary_union([Point(p).buffer(17, quad_segs=16) for p in h]); binnen = box(*I)
    L = [l.intersection(binnen).difference(grote).difference(H) for l in draden(I, s, c, m-.5*s)]; L += rooster_(c-65, c+65, y0, y1, (c-62.2, c+62.2, c-59, c+59), (y0+3, y1-3, 106.2, 425.4))
    L += [lijn_41((c+t*65, m+j*s), (c+t*59, m+j*s)) for t in (-1, 1) for j in range(-3, 4)]+[lijn_41((c+t*s/2, a), (c+t*s/2, b)) for t in (-1, 1) for a, b in ((y0, 106.2), (425.4, y1))]
    ringen = [Point(c, m).buffer(r+d, quad_segs=24).difference(Point(c, m).buffer(r-d, quad_segs=24)) for r, d in ((49.4, .6), (43.2, 1.1), (36.8, 1.2))]
    klein = [Point(x, y).buffer(4, quad_segs=9).difference(Point(x, y).buffer(2.9, quad_segs=9)).intersection(binnen) for x, y in k if abs(x-c) > 40 or not 110 < y < 422]; schoon = unary_union([Point(x, y).buffer(3.4) for x, y in k])
    rest = [(x, y, 8.8, 'b') for x, y in K if min(math.hypot(x-p, y-q) for p, q in h) > 25]; half = [(x, y) for x, y in K if min(math.hypot(x-p, y-q) for p, q in h) <= 25]
    hoeken = [Point(p).buffer(r+d, quad_segs=16).difference(Point(p).buffer(r-d, quad_segs=16)).intersection(box(c-62.4, y0+2.8, c+62.4, y1-2.8)) for p in h for r, d in ((16.8, .7),)]+[Point(p).buffer(9.2, quad_segs=12).difference(Point(p).buffer(8.2, quad_segs=12)).difference(H) for p in half]
    L = [l.difference(schoon) if hasattr(l, 'difference') else l for l in L]; L = [l.difference(unary_union([Point(p).buffer(8.6) for p in half])) for l in L]
    L = [l.difference(H.intersection(box(c-62, y0+3.4, c+62, y1-3.4))) for l in L]
    loodraam(g, V, [q for l in L for q in ([l] if l.geom_type == 'LineString' else l.geoms) if q.length > .3], 0, 1.1, [*rest, *[(x, y, 4-.5, 'k') for x, y in k if abs(x-c) < 40 and 110 < y < 422], *[(x, y, 12.2, 'b') for x, y in h]], [(c, m, GEEL)], 1.2, extra=unary_union(ringen+klein+hoeken), schijfglas=GROEN, kleur=lambda x, y, o, e: BLAUW if abs(x-c) > 59 or not 106 < y < 425.6 or 1050 < o < 1120 else GEEL if o < 12 and abs(x-c) < 59 else GLAS)


def paneel_b(g):
    c, s, h = 143.2, 38.4, 7.7; x0, x1, y0, y1 = c-65, c+65, 444.4, 548.8; I = box(c-58.2, y0, c+58.2, 544.6); Y = [444.4+19.75*j for j in range(-1, 7)]
    P = [(c+s*(i+(.5 if j % 2 else 0)), y) for j, y in enumerate(Y, 1) for i in range(-2, 3)]; R = unary_union([Polygon([(x, y-h), (x+h, y), (x, y+h), (x-h, y)]) for x, y in P])
    L = [l.difference(R).intersection(I) for l in rooster_(x0, x1, y0, y1, [c+s/2*i for i in range(-3, 4)], Y)]+[Polygon([(x, y-h), (x+h, y), (x, y+h), (x-h, y)]).exterior.intersection(I) for x, y in P]
    L += [lijn_41((c+t*58.2, y0), (c+t*58.2, y1-4.2)) for t in (-1, 1)]+[lijn_41((c+t*62.6, y), (c+t*58.2, y)) for t in (-1, 1) for y in (453.2, 476, 491.4, 515.4, 530.8)]+[lijn_41((c-62, 544.6), (c+62, 544.6))]
    loodraam(g, (x0, y0, x1, y1), los_(L), 0, 1.2, rand=.8, extra=box(x0, y0, x1, y1).difference(box(x0+2.8, y0, x1-2.8, y1-1.8)), kleur=lambda x, y, o, e: BLAUW if abs(x-c) > 58.4 or y > 544.6 else GEEL if R.buffer(.1).contains(e) else GROEN)


def los_(L): return [q for l in L for q in ([l] if l.geom_type == 'LineString' else [e for e in getattr(l, 'geoms', []) if e.geom_type == 'LineString']) if q.length > .3]


def cartouche_41(g):
    """De loden cartouche op paneel c: een vierkant lijstwerk om een ronde opening, met putti, maskers en rolwerk."""
    c, m, U = 190.8, 720, 1.4; M = LOOD; gat = Point(c, m).buffer(54, quad_segs=24); T = U+1; R = lambda P: Polygon(vloei([*P, P[0]], 4)).buffer(0)
    zij = [(c-64, 685), (111, 685.6), (107.6, 692), (111.6, 698), (105.6, 705), (103.6, 713), (103.6, 727), (106, 733), (111, 745), (106.6, 750), (108, 755), (118.6, 756), (126, 766)]

    def helft_(g):
        krulband(g, [(c-61.4, 662), (c-61.4, 787)], [8.4, 8.4], T+1, 1, .8, M); [krulband(g, [(c-65, y), (c-14, y)], [8.4, 8.4], T+1, 1, .8, M) for y in (658.4, 790.6)]
        [bol(g, c-61.4, 667+7.2*i, 1.9, 2.6, hoog=1.8, uit=T+1, mat=M) for i in range(17)]; [bol(g, c-57+6.6*i, y, 2.4, 1.9, hoog=1.8, uit=T+1, mat=M) for i in range(6) for y in (658.4, 790.6)]
        k = Klei((100, 627, c+.3, 812), .5); s = lambda P, b=2.6, h=4.4: k.streng(vloei(P, 6), b*1.3, h, .8, b*.95)
        # rolwerk opzij, met de schelp
        s([(119, 690.6), (121, 688.4), (123.6, 691), (121.4, 695), (117, 694), (117, 688), (124, 686)], 2.2); s([(126, 688), (125.6, 697), (121, 700.6), (115, 697.6), (108.4, 705), (107, 711), (110.4, 713), (112, 709.8)]); k.vorm(R([(109, 691), (111, 687.4), (116, 688), (116, 694), (112, 696)]), 3, 1.6, .6, .6)
        s([(112.4, 716.6), (109, 714), (110.4, 709), (116.6, 706.6), (119.6, 712), (118.4, 720), (119.6, 727), (116.6, 733.4), (110.4, 731), (109, 726), (112, 723.6)]); s([(111, 729), (107, 732), (109.6, 740), (113.6, 747), (120, 744.6), (125, 746), (126.6, 753)]); k.vorm(R([(107, 750.6), (112, 749), (118.6, 750.4), (124, 752), (118.6, 755), (110, 754.4)]), 4, 2, .8, .6)
        for a in (-68, -44, -20, 4, 28, 52, 74): r = math.radians(180+a); k.blad([(109.6+1.6*math.cos(r), 720+1.6*math.sin(r)), (109.6+9.4*math.cos(r), 720+9.4*math.sin(r))], 3.6, 3.6, .6, .8, .7)
        k.bol(110, 720, 2.4, 2.4, 4.6); [k.bol(123.6, y, 1.8, 2.2, 4.4) for y in (705, 711, 717, 723, 729)]; k.bol(124, 737.4, 3.6, 4.6, 5); [k.bult(124+q, 736, .9, .8, -1.6) for q in (-1.4, 1.4)]; k.groef([(122.6, 739.6), (125.4, 739.6)], 1, 1.6)
        # het kind: vleugels, lijf, arm, benen en het doek om zijn heup
        k.vorm(R([(121.4, 630), (126, 633.4), (131.6, 633.6), (134.4, 638), (133.6, 646), (129.6, 650), (125.4, 645), (124.4, 639)]), 4.4, 2.4, 1, .6); [k.groef(vloei(P, 4), 1.1, 2) for P in ([(123.4, 632.4), (127, 639), (128.6, 646)], [(126.6, 634.4), (130, 640), (131, 647)], [(130.4, 634.6), (132.4, 640), (132.6, 645)])]
        k.vorm(R([(150, 642), (156, 640.4), (162, 637), (160.4, 641.4), (156, 645.6), (150, 650), (147.6, 647)]), 3.6, 2, .8, .6); k.groef(vloei([(150.4, 645), (156, 643), (160.6, 638.6)], 4), 1, 1.6)
        k.vorm(R([(109.4, 648), (111, 656), (114.6, 664), (121, 669.6), (132, 670.6), (126, 666), (119, 659), (116, 651), (116.4, 646)]), 3, 2, .8, .6); s([(127, 645.4), (119.6, 648), (116, 655), (118, 662.4), (124, 667.4), (132, 668.4)], 3, 5); s([(126, 650), (122, 655), (123.4, 661), (129, 664)], 2.6, 4)
        k.vorm(R([(124, 641.4), (128.6, 647), (131.6, 652), (130, 658), (124.6, 656.4), (119.6, 652), (120, 646)]), 6.4, 4, 1, .8); k.vorm(R([(130, 654), (134, 646), (139, 642), (143, 645), (145, 652), (140, 658), (134, 659)]), 7, 4.4, 1.4, .8); s([(140.6, 646), (143.6, 653), (148, 660), (152, 663.6)], 4.4, 7.6); k.bol(152.6, 664, 2.4, 1.9, 6)
        k.vorm(R([(119.4, 669), (118.6, 678), (116, 686), (120.4, 687.6), (124.6, 678), (125.6, 669)]), 5, 2.8, 1, .8)
        for x, y, r in ((140.6, 641, 3), (143, 637.6, 3.2), (147, 636, 3.2), (151, 637.6, 3), (153, 641.4, 2.6), (140.6, 645.4, 2.4), (145, 640, 2.4), (149.4, 640, 2.4)): k.bol(x, y, r, r*.9, 8.6 if y > 639.5 else 7.4)
        # vruchten, kroon en doek naast het bovenste masker
        [k.bol(x, y, r, r, 3.4+r*.6) for x, y, r in ((157.4, 650, 2.4), (161, 646.4, 2.6), (164.6, 650.4, 2.6), (167, 645.6, 2.2), (161.4, 652.4, 2), (168.6, 650, 2))]; s([(184, 634), (181.6, 640), (176.6, 644), (171.6, 646), (171, 650.4), (175, 651), (175.4, 647.6)], 3, 6); s([(186.6, 637), (184.6, 643), (180.4, 648)], 2.2, 5)
        s([(168, 652.6), (169, 658.4), (174.4, 661), (180.4, 657.4), (182, 650)], 2.4, 4.6); s([(171.4, 653), (174, 657), (178, 655.6), (179.6, 650)], 2, 4)
        # dieren en blad in de binnenhoeken
        k.vorm(R([(140, 668.6), (147, 664), (153, 666), (160, 663.6), (163, 665.4), (157, 670), (150, 674), (146, 671.4), (142, 673)]), 4.6, 2.6, .8, .7); k.vorm(R([(135, 672), (141, 673.4), (147, 676.4), (141, 678), (136, 682), (133.8, 676)]), 4, 2, .8, .6); k.blad(vloei([(148, 677), (141, 684), (136.6, 693)], 4), 5, 4.4, .8, 1, .5, .6, 4); k.blad(vloei([(135.4, 684), (134.6, 694), (134, 703)], 4), 3.4, 3.6, .8, .8, .5, .4, 4)
        k.vorm(R([(136.6, 776), (146, 775), (153, 778), (161.4, 780.6), (159, 784), (152, 783.6), (146, 781), (143, 785.4), (138, 784), (139.6, 780)]), 4.6, 2.6, .8, .7); s([(143, 770), (145.6, 768), (143.4, 765.6), (139.8, 768), (141, 773), (147, 774.4), (154, 777)], 2.2); s([(134, 752), (136, 760), (141, 764.4)], 2.4); k.blad(vloei([(134.4, 772), (138, 766), (136, 759)], 4), 4, 3.8, .8, .8, .5, .4, 3)
        for i in range(60): a = math.radians(93+6*i); x, y = c+63.4*math.cos(a), m-63.4*math.sin(a); 134.8 < x < c-15 and 664 < y < 785 and k.bol(x, y, 1.7, 1.7, 3.2)
        # onderhoek en het rolwerk naast de vrouwenkop
        s([(117.4, 789.4), (118.6, 786.4), (115, 784.8), (112.2, 789), (115, 794), (123, 799.6), (130, 806), (137, 807.8), (142, 804), (140.4, 799.8), (137.2, 801.6)], 3.4, 5.4); k.vorm(R([(119, 793), (127, 795), (135, 797.4), (133.6, 803), (130, 805), (124, 800)]), 3.6, 2, .8, .6); s([(133, 797), (133.4, 803), (137, 806)], 2, 4.4)
        s([(160, 783.6), (166, 787), (167, 795), (161, 800), (152, 799)], 3, 5); s([(167, 798), (175, 799), (179.6, 793), (178, 788), (173, 789.6)], 2.8, 5); s([(162, 780), (171, 783.6), (178, 785)], 2, 4); s([(182, 787), (179.6, 796), (180.6, 806.6)], 2.8, 4.6); s([(183.4, 797), (185, 804.4), (c, 808)], 2.8, 4.6); s([(184.6, 799.6), (187, 803), (c, 804)], 2, 4)
        k.h = np.where(k.masker(gat.buffer(6.4)) > 0, 0, k.h); k.klaar(g, T, M, .3, None, 1, 7)
        i = len(g.b.d); kop(g, 147, 645.6, 10.4, T+4, 'leeg', M)

    half = unary_union([box(c-66, 654, c, 796), Polygon(zij), Polygon([(c-32, 656), (c-24, 645), (c-9, 635), (c, 634), (c, 656)]), R([(115, 794), (124, 796), (140, 797), (131, 805), (124, 801)])]); grond_ = unary_union([half, schaal(half, -1, 1, origin=(c, 0))]).buffer(.02).difference(gat); glad(g, lambda: [plaatje(g, e, 2, U, M) for e in stukken_(grond_)])
    for z in (1, -1): zet_om(g, [z, 0, 0, 0 if z > 0 else 2*c, 0, 1, 0, 0, 0, 0, 1, 0], helft_)
    kring(g, c, m, 51.4, [(0, -1), (0, 1.4), (.9, 2.2), (4.6, 2.2), (5.6, 3), (6.2, 3), (7, 1.8), (8.4, 1.4), (8.8, 0)], T, M, 2)
    kop(g, c, 653, 16, T+2.4, 'leeg', M, 0, 0); kapsel(g, c, 793, 14, T+2.4, M); k = Klei((c-10, 632, c+10, 668), .4)
    k.vorm(Polygon(vloei([(c-8.4, 652), (c-6, 660), (c, 665.4), (c+6, 660), (c+8.4, 652), (c+4, 657.6), (c, 658.6), (c-4, 657.6), (c-8.4, 652)], 5)), 5.6, 2, .6); [k.groef(vloei([(c+a*.7, 657.6), (c+a, 664)], 4), .8, 1.8) for a in (-5, -2.4, 0, 2.4, 5)]; k.bol(c, 640, 3.4, 4.6, 4.4); k.streng([(c-9, 646.4), (c+9, 646.4)], 2.6, 6); k.klaar(g, T+2, M, .3)


def paneel_c(g):
    c, m = 191.6, 720.4; x0, x1, y0, y1 = c-112.6, c+112.6, 580.8, 860.4; V = box(x0, y0, x1, y1); L = []; R = []; s = 36.5
    for t in (-1, 1):
        X = lambda a: c+t*a
        L += [lijn_41((X(a), 611.4), (X(a), 830)) for a in (104.6, 89.6)]+[lijn_41((X(a), y0), (X(a), y1)) for a in (110, 85.6, 83)]
        for j in range(-3, 4): y = m+j*s; R += [(X(97.2), y, 4.4, 'k')]; L += [lijn_41((X(104.6), y), (X(89.6), y))]
        for j in range(-3, 3): y = m+(j+.5)*s; R += [(X(104.6), y, 4.4, 'k'), (X(89.6), y, 4.4, 'k')]; L += [lijn_41((X(104.6), y), (X(89.6), y))]
        for y in (595.8, 845.6): R.append((X(97.6), y, 7.4, 'k')); L += [lijn_41((X(110), y), (X(85.6), y)), lijn_41((X(97.6), y-12.4), (X(97.6), y+12.4))]; L += [LineString(boogstuk_(X(97.6)+a*12, y+b*12.4, 6.6, 0, 360, 24)).intersection(box(X(97.6)-12, y-12.4, X(97.6)+12, y+12.4)) for a in (-1, 1) for b in (-1, 1)]
    for a, b, d in ((588.4, 604, 596.2), (837.4, 853, 845.2)):
        L += [lijn_41((c-83, y), (c+83, y)) for y in (a, b)]+[lijn_41((c-83+0, y), (c+83, y)) for y in ()]
        R += [(c+33.3*i, y, 4.4, 'k') for i in range(-2, 3) for y in (a, b)]+[(c+33.3*(i+.5), d, 4.4, 'k') for i in range(-2, 2)]; L += [lijn_41((c+33.3*(i+.5), a), (c+33.3*(i+.5), b)) for i in range(-2, 2)]
    L += [lijn_41((x0, y), (x1, y)) for y in (y0+2.8, 608.8, 611.4, 830, 832.6, y1-2.8)]
    I = box(c-83, 611.4, c+83, 830); p = 18.45
    for i in range(-5, 6):
        for j in range(8):
            ya = 590.75+30.25*j; x = c+(i+(.5 if j % 2 else 0))*p; L += [e.intersection(I) for e in (lijn_41((x, ya), (x, ya+20.6)), lijn_41((x, ya+20.6), (x-p/2, ya+30.25)), lijn_41((x, ya+20.6), (x+p/2, ya+30.25)))]
    spiegel_ = Point(190.8, 720).buffer(56, quad_segs=24); L = [l.difference(spiegel_) for l in los_(L)]
    loodraam(g, V, los_(L), 0, 1.1, R, rand=1.1, schijfglas=GROEN, kleur=lambda x, y, o, e: BLAUW if o < 15000 and spiegel_.buffer(4).contains(e) else GLAS if o > 15000 else ROOD if max(abs(x-c)/112.6, abs(y-m)/139.8) > .972 else (BLAUW if 85 < abs(x-c) or abs(y-m) > 111.6 else ROOD if abs(x-c) > 82.8 or abs(y-m) > 109.8 else GEEL))
    cartouche_41(g)


def paneel_d(g):
    c, x, s, e = 192, 28.2, 57, 5.3; V = box(c-83.6, 881.4, c+83.6, 1051.8); I = box(c-55.8, 881.4, c+55.8, 1023.6); L = []; R = []
    for i in (-2, -1, 0, 1):
        for j in (-1, 0, 1, 2):
            X, Y = c+x*(2*i+1), 938.3+s*j; P = lambda a, b: (X+a, Y+b); r = 16.6
            for t in (-1, 1):
                L += [lijn_41(P(-r, t*e), P(-e, t*e)), lijn_41(P(e, t*e), P(r, t*e)), lijn_41(P(t*e, -r), P(t*e, -e)), lijn_41(P(t*e, e), P(t*e, r)), lijn_41(P(t*r, -e), P(t*r, e)), lijn_41(P(-e, t*r), P(e, t*r))]
                for u in (-1, 1): L += [lijn_41(P(t*r, u*e), P(t*x, u*r)), lijn_41(P(t*e, u*r), P(t*r, u*s/2))]
                L += [lijn_41(P(t*x, r), P(t*x, s-r)), lijn_41(P(t*r, s/2), P(t*x, s/2))]
            if 885 < Y < 1020 and abs(X-c) < 50: R.append((X, Y, 3.6, 'k'))
            L += [lijn_41(P(t*2.9, u*2.9), P(t*e, u*e)) for t in (-1, 1) for u in (-1, 1)]
    L = [l.intersection(I) for l in L]; los = []
    for i in range(-1, 2):
        for j in range(3): X, Y = c+56.4*i, 909.8+s*j; (R if abs(i) < 1 and j < 2 else los).append((X, Y, 3.8, 'k'))
    los += [(c+x*(2*i+1), 881.4, 3.6, 'k') for i in (-1, 0)]; dicht = unary_union([Point(a, b).buffer(3.6) for a, b, *_ in los]); L = [l.difference(dicht) for l in L]; ringen = unary_union([Point(a, b).buffer(4.1, quad_segs=9).difference(Point(a, b).buffer(3, quad_segs=9)).intersection(I) for a, b, *_ in los])
    for t in (-1, 1):
        L += [lijn_41((c+t*a, 881.4), (c+t*a, b)) for a, b in ((79.4, 1047.8), (75.4, 1043.6), (67.7, 1035), (59.8, 1027.6), (55.8, 1023.6))]
        for j, y in enumerate((881.4, 909.8, 938.3, 966.6, 995.3)):
            L.append(lijn_41((c+t*83.6, y), (c+t*55.8, y)))
            if j % 2: R.append((c+t*67.7, y, 7.4, 'b'))
            else: L.append(Polygon([(c+t*67.7, y-4), (c+t*67.7+4, y), (c+t*67.7, y+4), (c+t*67.7-4, y)]).exterior.intersection(V))
        R.append((c+t*66.8, 1035, 8.8, 'b')); L += [lijn_41((c+t*83.6, 1051.8), (c+t*75.4, 1043.6)), lijn_41((c+t*59.8, 1027.6), (c+t*55.8, 1023.6)), lijn_41((c+t*x, 1023.6), (c+t*x, 1051.8)), Polygon([(c+t*x, 1031), (c+t*x+4.4, 1035.4), (c+t*x, 1039.8), (c+t*x-4.4, 1035.4)]).exterior]
    L += [lijn_41((c-a, y), (c+a, y)) for a, y in ((79.4, 1047.8), (75.4, 1043.6), (66, 1035.4), (59.8, 1027.6), (55.8, 1023.6))]; R.append((c, 1035.4, 7.8, 'b'))
    ruit_ = unary_union([Polygon([(X, Y-3.8), (X+3.8, Y), (X, Y+3.8), (X-3.8, Y)]) for t in (-1, 1) for X, Y in ((c+t*67.7, 881.4), (c+t*67.7, 938.3), (c+t*67.7, 995.3), (c+t*x, 1035.4))]); L = [l if l.geom_type == 'LinearRing' else l.difference(ruit_.buffer(-.4)) for l in L]
    loodraam(g, V, los_(L)+[LineString(l.coords) for l in L if l.geom_type == 'LinearRing'], 0, 1.2, R, rand=1.2, extra=ringen, schijfglas=GROEN, kleur=lambda x, y, o, e: (ROOD if ruit_.buffer(.1).contains(e) else BLAUW if max(abs(x-c), y-(1051.8-83.6)) > 75.4 or max(abs(x-c), y-967.8) < 59.8 else GLAS) if abs(x-c) > 55.8 or y > 1023.6 else GEEL if o < 134 else GROEN if 300 < o < 440 else GLAS)


def paneel_e(g):
    c, s, h = 152.4, 48.4, 47.9; V = box(c-72.8, 1082, c+72.8, 1190.6); L = []; a, i, k = 12.1, 7.2, 5.9
    for u in (-1, 0, 1):
        for j, y in enumerate((1106.6, 1154.4)):
            X = c+u*s; W = lambda r: Polygon([(X-r, y-r), (X+r, y-r), (X+r, y+r), (X-r, y+r)]).exterior; L.append(W(a)); y2 = y+h/2; L.append(lijn_41((X-a, y2+(.4 if j else 0)), (X+a, y2+(.4 if j else 0))))
            if not j: L.append(W(i)); L += [lijn_41((X-a, y-a), (X+a, y+a)), lijn_41((X-a, y+a), (X+a, y-a))]
            for t in (-1, 1):
                L.append(lijn_41((X+t*s/2, y-a-.4), (X+t*s/2, y+a+.4)))
                for v in ((-1, 1) if not j else (-1,)): Q = (X+t*(s/2-k), y+v*(h/2-k)); L += [lijn_41((X+t*a, y+v*a), Q), lijn_41(Q, (X+t*s/2, y+v*(a+.4))), lijn_41(Q, (X+t*a, y+v*h/2)), lijn_41(Q, (Q[0], y+v*h/2)), lijn_41(Q, (X+t*s/2, Q[1]))]
                if j: L += [lijn_41((X+t*s/2, y+a), (X+t*a, y2)), lijn_41((X+t*a, y+a), (X+t*18.3, y2-6.1)), lijn_41((X+t*a, y2), (X+t*s/2, y2+12)), lijn_41((X+t*18.3, y2+6), (X+t*a, y2+12))]
    loodraam(g, V, [LineString(l.coords).intersection(V) if l.geom_type == 'LinearRing' else l.intersection(V) for l in L], 0, 1.1, rand=1.1, kleur=lambda x, y, o, e: (ROOD if o < 53 else GEEL) if 1090 < y < 1120 and o < 76 and min(abs(x-c-u*s) for u in (-1, 0, 1)) < 13 else BLAUW if o < 130 else GROEN if 300 < o < 340 else GLAS)


def paneel_f(g):
    x0, x1, y0, y1 = 79.6, 224.4, 1211.6, 1330.6; I = box(83.4, 1217, 220.2, 1329.8); L = []; s = 22.42
    for i in range(-5, 7):
        for j in range(-4, 7):
            if (i+j) % 2: continue
            o, p = 137.2+s*i, 1239.4+s*j; q = 7.5; A = lambda l: LineString([(o+a, p+b) for a, b in l])
            L += [A([(0, 0), (29.7, 0)]), A([(0, -q), (14.8, -q), *[(14.8+7.4*math.sin(t), -q*math.cos(t)) for t in (math.pi/2*k/7 for k in range(1, 8))]]), A([(29.7, q), (14.2, q), *[(14.2-7*math.sin(t), q*math.cos(t)) for t in (math.pi/2*k/7 for k in range(1, 8))]]),
                  A([(-q, -14.9), (-q, 14.9)]), A([(0, -14.9), (0, 0), *[(-q+q*math.cos(t), q*math.sin(t)) for t in (math.pi/2*k/7 for k in range(1, 8))]]), A([(-2*q, 14.9), (-2*q, 0), *[(-q-q*math.cos(t), -q*math.sin(t)) for t in (math.pi/2*k/7 for k in range(1, 8))]])]
    dik = box(x0, y0, x1, y1).difference(box(83.2, 1217, 220.4, 1329.6)); goot = unary_union([box(x0+1, y0+1, 82, y1), box(221.6, y0+1, x1-1, y1), box(x0+1, y0+1, x1-1, 1215.6)])
    loodraam(g, (x0, y0, x1, y1), los_([l.intersection(I) for l in L]), 0, 1.1, rand=1, extra=dik.difference(goot), kleur=lambda x, y, o, e: ROOD if goot.buffer(1).contains(e) else GLAS if 280 < o < 320 or o < 38 else BLAUW if e.bounds[2]-e.bounds[0] > e.bounds[3]-e.bounds[1] else GROEN)


def paneel_g(g):
    x0, x1, y0, y1 = 78.8, 223.8, 1348.6, 1475.6; V = box(x0, y0, x1, y1); L = []; s = 36.3; gaten = []
    for i in range(-1, 5):
        for j in range(-1, 5):
            for t in (0, 1):
                X, Y = 96.7+s*(i+t/2), 1366.2+36.4*(j+t/2); D = lambda r: Polygon([(X, Y-r), (X+r, Y), (X, Y+r), (X-r, Y)]); gaten.append(D(10.4 if t == 0 else 0.1)); L += [LineString(D(14.2).exterior.coords), LineString(D(10.4).exterior.coords)]
                if t == 0: L.append(LineString(box(X-4.8, Y-4.8, X+4.8, Y+4.8).exterior.coords))
                L += [lijn_41((X, Y-18.2), (X, Y+18.2)), lijn_41((X-18.2, Y), (X+18.2, Y))]
    w = unary_union(gaten); L = [l.intersection(V).difference(w.buffer(-.2)) if len(l.coords) == 2 else l.intersection(V) for l in L]
    loodraam(g, V, los_(L), 0, 1., rand=1.1, kleur=lambda x, y, o, e: ROOD if 80 < o < 90 else GEEL if o < 50 else BLAUW if ((x-96.7) % s < s/2) == ((y-1366.2) % 36.4 < 18.2) else GROEN)


def paneel_h(g):
    c, y0, s = 949, 94.4, 22.5; V = box(c-67.5, y0, c+67.5, y0+275.6); q = 22.97; Y = [y0+q*i for i in range(13)]; I = box(c-45, Y[1], c+45, Y[11]); M = [(c, Y[3]), (c, Y[9])]; W = unary_union([Point(m).buffer(31, quad_segs=20) for m in M])
    L = [lijn_41((c+t*45, y0), (c+t*45, Y[12])) for t in (-1, 1)]+[lijn_41((c-67.5, Y[i]), (c+67.5, Y[i])) for i in (1, 11)]+[lijn_41((c+t*67.5, Y[i]), (c+t*45, Y[i])) for i in range(2, 11) for t in (-1, 1)]+[lijn_41((c+s*i, a), (c+s*i, b)) for i in (-1, 0, 1) for a, b in ((y0, Y[1]), (Y[11], Y[12]))]
    L += [schaal(l, 1, q/s, origin=(c-45, Y[1])).intersection(I).difference(W) for l in draden((c-45, Y[1], c+45, Y[11]+8), s, c-45, Y[1])]+[lijn_41((c, Y[1]), (c, Y[11])).difference(W), lijn_41((c-45, Y[6]), (c+45, Y[6]))]+[lijn_41((c-45, m[1]), (c+45, m[1])).difference(W) for m in M]
    extra = []
    for x, y in M:
        extra += [Point(x, y).buffer(r+d, quad_segs=20).difference(Point(x, y).buffer(r-d, quad_segs=20)) for r, d in ((30.6, .9), (21.4, 1.1))]; ring = Point(x, y).buffer(30.6).difference(Point(x, y).buffer(21.4)); L += [lijn_41((x-40, y-39.8), (x+40, y+39.8)).intersection(ring), lijn_41((x-40, y+39.8), (x+40, y-39.8)).intersection(ring), lijn_41((x-40, y), (x+40, y)).intersection(ring), lijn_41((x, y-40), (x, y+40)).intersection(ring)]
        L.append(LineString(vloei([(x-4, y-20.6), (x-9.6, y-3), (x-13.6, y+9.4), (x-13.4, y+15), (x-8, y+20.4), (x-1.4, y+19.6), (x+5, y+13.4), (x+9.4, y+4), (x+16.4, y-13)], 4)+[(x-4, y-20.6)]))
    loodraam(g, V, los_(L), 0, 1.7, tint=[(x+a, y+b, k) for x, y in M for a, b, k in ((-2, 2, ROOD), (12, 10, GEEL), (-13, -8, GEEL))], rand=1.6, extra=unary_union(extra), kleur=lambda x, y, o, e: next((GLAS if math.dist((x, y), m) < 24 else GEEL for m in M if math.dist((x, y), m) < 31), None) or ((ROOD if (round((y-y0)/q-.5)+(round((x-c)/s-.5) if abs(x-c) < 45 else 0)) % 2 else BLAUW) if abs(x-c) > 45 or not Y[1] < y < Y[11] else dambord(x, y, c-45, Y[1], s, q)))


def paneel_i(g):
    c, s = 947.6, 22.4; V = box(c-45, 396.4, c+45, 531.2); Y = 408; r = 11.1; X = [c+s*i for i in range(-3, 4)]; H = [c+s*(i+.5) for i in range(-3, 3)]; L = []
    for h in H: L += [lijn_41((h, 396.4), (h, Y)), lijn_41((h, Y), (h-r, Y+r)), lijn_41((h, Y), (h+r, Y+r)), lijn_41((h, Y+2*r), (h-r, Y+r)), lijn_41((h, Y+2*r), (h+r, Y+r)), lijn_41((h, Y+2*r), (h-r, Y+3*r)), lijn_41((h, Y+2*r), (h+r, Y+3*r)), lijn_41((h, 519), (h, 531.2)), lijn_41((h, 519), (h-r, 508)), lijn_41((h, 519), (h+r, 508))]
    for x in X: L += [lijn_41((x, Y+3*r), (x, 452.4)), lijn_41((x, 497.6), (x, 508))]
    L += [lijn_41((c-45, y), (c+45, y)) for y in (452.4, 497.6)]+[lijn_41((c+t*s, 452.4), (c+t*s, 497.6)) for t in (-1, 1)]+[lijn_41((c+t*45, 475), (c+t*19, 475)) for t in (-1, 1)]+[lijn_41((c, a), (c, b)) for a, b in ((452.4, 456), (494, 497.6))]
    loodraam(g, V, los_([l.intersection(V) for l in L]), 0, 1.4, [(c, 475, 18.8, 'v')], [(c, 475, BLAUW)], rand=1.6, kleur=lambda x, y, o, e: GLAS if o < 90 or abs(y-475) < 22 and abs(x-c) < 22 else GEEL if y < 418 or abs(x-c) > 22 and 452 < y < 498 and y < 475 else (ROOD if round((y-Y)/r) % 2 else GROEN) if o > 100 else GEEL)
    g.lijst([(c-45, 396.4), (c-45, 531.2), (c+45, 531.2), (c+45, 396.4)][::-1], [(0, 0), (0, .4), (3, 2.6), (4.2, 2.6), (4.6, 3.6), (9.6, 3.6), (9.6, 0)], 0, 0, HOUT, 4)


def paneel_k(g):
    x0, x1, y0, y1 = 786.4, 941.6, 571, 672.6; V = box(x0, y0, x1, y1); X = [799.8+43.6*i for i in range(4)]; Y = [577.8+43.9*i for i in range(3)]; r = 7.2; L = [lijn_41((x, y0), (x, y1)) for x in (789.8, 792.8, *X)]+[lijn_41((792.8, y), (x1, y)) for y in Y]
    for x in X:
        for y in Y: L += [lijn_41((x-r, y-r), (x+r, y+r)), lijn_41((x-r, y+r), (x+r, y-r))]
    for i in range(4):
        for j in range(-1, 3): x, y = X[i]+r, Y[0]+43.9*j+r; L.append(LineString(box(x, y, x+29.2, y+29.5).exterior.coords))
    loodraam(g, V, los_([l.intersection(V) for l in L]), 0, 1.2, rand=1.2, kleur=lambda x, y, o, e: GLAS if o > 700 else GROEN if 190 < o < 230 else BLAUW if x < 792.8 else GEEL)


def paneel_l(g):
    c, s = 981, 12.2; V = box(c-31, 568.4, c+31, 691.6); y0 = 569.2; Y = [y0+s*i for i in range(11)]; I = box(c-18.3, Y[1], c+18.3, Y[9]); m = 629.9; L = [LineString(I.exterior.coords)]
    L += [l.difference(I) for l in draden(V.bounds, s, c-18.3, Y[1])]+[lijn_41((c+t*6.1, Y[1]), (c+t*6.1, Y[9])) for t in (-1, 1)]+[lijn_41((c-18.3, y), (c+18.3, y)) for y in (Y[2], Y[3], Y[4], Y[6], Y[7], Y[8])]; D = Point(c, m).buffer(17.4, quad_segs=16); L = [l.intersection(V).difference(D) for l in L]; ring = D.difference(Point(c, m).buffer(12.6))
    L += [lijn_41((c+17.4*math.cos(a), m+17.4*math.sin(a)), (c+12*math.cos(a), m+12*math.sin(a))) for a in (math.radians(w) for w in (35, 90, 145, 215, 270, 325))]+[lijn_41((c+t*13.4, m+u*11), (c+t*18.3, m+u*12.2)) for t in (-1, 1) for u in (-1, 1)]
    loodraam(g, V, los_(L), 0, 1.4, tint=[(c, m, ROOD)], rand=1.6, kleur=lambda x, y, o, e: (BLAUW if o > 25 else GLAS) if math.hypot(x-c, y-m) < 17.4 else GEEL if I.buffer(.1).contains(e) and abs(x-c) < 6.1 else dambord(x, y, c-18.3, Y[1], s, None, (GROEN, GLAS)), extra=unary_union([Point(c, m).buffer(r+.8, quad_segs=16).difference(Point(c, m).buffer(r-.8, quad_segs=16)) for r in (17.2, 12.6)]))


def paneel_m(g):
    c, m = 863.4, 772.6; a, b = 77.4, 87.2; V = box(c-a, m-b, c+a, m+b); L = []; R = []; dd = [(70.6, 80.4), (54.6, 64.6), (49.4, 59)]
    L += [LineString(box(c-p, m-q, c+p, m+q).exterior.coords) for p, q in dd]+[LineString(box(c-62.8, m-72.6, c+62.8, m+72.6).exterior.coords)]
    for t in (-1, 1):
        for u in (-1, 1): L += [lijn_41((c+t*a, m+u*b), (c+t*70.6, m+u*80.4)), lijn_41((c+t*62.8, m+u*72.6), (c+t*49.4, m+u*59)), lijn_41((c+t*20.9, m+u*b), (c+t*20.9, m+u*80.4)), lijn_41((c+t*a, m+u*36.4), (c+t*70.6, m+u*36.4))]
        L.append(lijn_41((c+t*a, m), (c+t*70.6, m)))
    ruiten = []
    for t in (-1, 1): ruiten += [(c+x, m+t*72.6, 1) for x in (-41.8, 0, 41.8)]+[(c+t*62.8, m+y, 0) for y in (-54.4, -18.2, 18.2, 54.4)]; R += [(c+x, m+t*72.6, 4.6, 'k') for x in (-62.8, -20.9, 20.9, 62.8)]+[(c+t*62.8, m+y, 4.6, 'k') for y in (-36.4, 0, 36.4)]
    D = [Polygon([(x, y-4.8), (x+4.8, y), (x, y+4.8), (x-4.8, y)]) for x, y, _ in ruiten]; L = [l.difference(unary_union(D)) for l in L]; L += [LineString(d.exterior.coords) for d in D]; L += [lijn_41((x, y-8), (x, y-4.8)) if w else lijn_41((x-8, y), (x-4.8, y)) for x, y, w in ruiten]+[lijn_41((x, y+8), (x, y+4.8)) if w else lijn_41((x+8, y), (x+4.8, y)) for x, y, w in ruiten]
    ov = lambda p, q: Polygon([(c+p*math.cos(w), m+q*math.sin(w)) for w in (2*math.pi*i/96 for i in range(96))]); O = ov(54.4, 64.4); L = [l.difference(O) if l.bounds[2]-l.bounds[0] < 99.5 and l.length > 300 else l for l in L]; R += [(c+t*39, m+u*49, 8.4, 'b') for t in (-1, 1) for u in (-1, 1)]
    P = [(c+t*a, m+u*b, BLAUW) for a, b in ((46.4, 56), (46.4, 38), (24, 56.6)) for t in (-1, 1) for u in (-1, 1)]
    loodraam(g, V, los_(L), 0, 1.2, R, [(c, m, GEEL), *P, *[(x, y, ROOD) for x, y, _ in ruiten]], 1.4, schijfglas=GROEN, kleur=lambda x, y, o, e: ROOD if o > 1000 else BLAUW if max(abs(x-c)/a, abs(y-m)/b) > .915 else GEEL if max(abs(x-c)/54.6, abs(y-m)/64.6) < 1 and max(abs(x-c)/49.4, abs(y-m)/59) > 1 and o > 120 else GLAS, extra=unary_union([ov(54.4, 64.4).difference(ov(53.2, 63.2)), ov(47.6, 57.4).difference(ov(46.2, 56))]))


def paneel_n(g):
    c, s, m = 980.6, 12.2, 799.2; V = box(c-31.2, 738, c+31.2, 861); L = [lijn_41((c-31, m+t*48.2), (c+31, m+t*48.2)) for t in (-1, 1)]+[lijn_41((c+t*18.2, 738), (c+t*18.2, 861)) for t in (-1, 1)]+[lijn_41((c+t*6.1, m+u*62), (c+t*6.1, m+u*48.2)) for t in (-1, 1) for u in (-1, 1)]+[lijn_41((c+t*31, m+12.05*i), (c+t*18.2, m+12.05*i)) for t in (-1, 1) for i in range(-3, 4)]
    I = box(c-18.2, m-48.2, c+18.2, m+48.2); D = Point(c, m).buffer(17.6, quad_segs=16); L += [l.intersection(I).difference(D) for l in draden(I.bounds, s, c-6.1, m-48.2)]; L += [lijn_41((c+17.6*math.cos(a), m+17.6*math.sin(a)), (c+12*math.cos(a), m+12*math.sin(a))) for a in (math.radians(w) for w in (0, 45, 90, 135, 180, 225, 270, 315))]
    loodraam(g, V, los_(L), 0, 1.4, [(c+t*18.2, m+u*48.2, 6, 'k') for t in (-1, 1) for u in (-1, 1)], [(c, m, BLAUW)], 1.7, schijfglas=GROEN, kleur=lambda x, y, o, e: GEEL if math.hypot(x-c, y-m) < 17.4 else dambord(x, y, c-6.1, m-48.2, s, None, (ROOD, GLAS)) if I.contains(e.representative_point()) else GROEN, extra=unary_union([Point(c, m).buffer(r+.8, quad_segs=16).difference(Point(c, m).buffer(r-.8, quad_segs=16)) for r in (17.2, 12.6)]))


def paneel_o(g):
    c = 898.6; V = box(c-100, 870.2, c+100, 1048.6); L = []; T = []; I = box(c-75, 870.2, c+75, 1023.4); W = [(849.2, 950.2), (898.6, 950.2), (948, 950.2)]+[(c+24.7*(2*i+1), y) for i in (-2, -1, 0, 1) for y in (888.9, 1011.5)]
    for x, y in W:
        for t in (-1, 1):
            for u in (-1, 1): L.append(LineString([(x+t*a, y+u*b) for a, b in ((6.2, 12.4), (12.4, 6.2), (6.2, 0), (0, 0), (0, 6.2), (6.2, 12.4))]))
            L += [lijn_41((x+12.4, y+t*6.2), (x+37, y+t*6.2))]
    L += [lijn_41((x-37, y+t*6.2), (x-12.4, y+t*6.2)) for x, y in W[:1] for t in (-1, 1)]
    L += [lijn_41((x+t*6.2, a), (x+t*6.2, b)) for x, _ in W[:3] for t in (-1, 1) for a, b in ((870.2, 882.7), (1017.7, 1023.4))]
    for x, y in W:
        for t in (-1, 1): L += [lijn_41((x+t*6.2, y+12.4), (x+t*6.2, y+61.3-6.2)), lijn_41((x+t*6.2, y-12.4), (x+t*6.2, y-61.3+6.2))]
    L = [l.intersection(I) for l in L]
    for t in (-1, 1):
        X = lambda a: c+t*a
        L += [lijn_41((X(a), 870.2), (X(a), b)) for a, b in ((94.8, 1048.6), (79.4, 1043), (74.8, 1048.6))]
        for y0, y1 in ((876.2, 901.6), (907, 932), (937, 962.2), (967.4, 992.8), (998, 1023.4), (1028.8, 1043)): L += [lijn_41((X(94.8), y0), (X(79.4), y0)), lijn_41((X(94.8), y1), (X(79.4), y1)), lijn_41((X(94.8), y0), (X(79.4), y1)), lijn_41((X(94.8), y1), (X(79.4), y0))]; T += [(X(92.6), (y0+y1)/2), (X(81.6), (y0+y1)/2)] if y1 < 1030 else [(X(87.1), y0+3), (X(87.1), y1-3)]
        L += [lijn_41((X(a), y), (X(b), y)) for y in (904.3, 934.5, 964.8, 995.4) for a, b in ((100, 94.8), (79.4, 74.8))]
    L += [lijn_41((c-100, y), (c+100, y)) for y in (1023.4, 1028.8, 1043)]
    for i in range(-2, 3):
        x = c+30.7*i; a, b = x-12.9, x+12.9; L += [lijn_41((a, 1028.8), (a, 1043)), lijn_41((b, 1028.8), (b, 1043)), lijn_41((a, 1028.8), (b, 1043)), lijn_41((a, 1043), (b, 1028.8))]; T += [(x, 1031), (x, 1041)]
        if i < 2: L += [lijn_41((x+15.35, p), (x+15.35, q)) for p, q in ((1023.4, 1028.8), (1043, 1048.6))]
    loodraam(g, V, los_(L), 0, 1.2, tint=[(x, y, BLAUW) for x, y in T], rand=1.3, kleur=lambda x, y, o, e: (GEEL if 79.4 > abs(x-c) or abs(x-c) < 94.8 and y < 1043 or y < 1043 and abs(x-c) < 74.8 else ROOD) if abs(x-c) > 74.8 or y > 1023.4 else GROEN if o < 110 else GLAS)


def paneel_p(g):
    c = 941; V = box(c-72, 1064.6, c+72, 1265.6); I = box(c-57.2, 1064.6, c+57.2, 1250.4); b, R_ = 8.2, 25.5; X, Y = (897.6, 984.6), (1061.9, 1148.8, 1236.4); K = [(x, y) for x in X for y in (1105.3, 1192.7)]; w = math.degrees(math.acos(8.5/R_))
    def streng_(P, Q): return LineString([p for p, q in zip(P, [None, *P]) if q is None or math.dist(p, q) > .3]).buffer(4.5, join_style=2, mitre_limit=2.2, cap_style=2)
    staand_ = {(x, s): streng_([(x+s*b, 1050), *[p for y in (1105.3, 1192.7) for p in cirkelboog(x+s*16.7, y, R_, 90+s*(90-w), 270-s*(90-w) if s > 0 else -90+(90-w), stap=6)], (x+s*b, 1262)], 0) for x in X for s in (1, -1)}
    liggend_ = {(y, s): streng_([(870, y+s*b), *cirkelboog(940.8, y+s*16.7, R_, 180-(90-w) if s > 0 else 180+(90-w), 90-w if s > 0 else 270+w, stap=6), (1012, y+s*b)], 0) for y in Y for s in (1, -1)}
    rand__ = lambda q: q.exterior
    lijn__ = {**{('v', *k): rand__(q) for k, q in staand_.items()}, **{('h', *k): rand__(q) for k, q in liggend_.items()}}; band__ = {**{('v', *k): q for k, q in staand_.items()}, **{('h', *k): q for k, q in liggend_.items()}}
    onder_ = [(('v', x, -t), ('v', x, t), (x, y-t*19.3)) for x in X for y in (1105.3, 1192.7) for t in (1, -1)]+[(('h', y, t), ('h', y, -t), (940.8-t*19.3, y)) for y in Y for t in (1, -1)]
    for y in Y:
        for x, over in ((X[0], {(1, -1): 'v', (1, 1): 'h', (-1, -1): 'h', (-1, 1): 'v'}), (X[1], {(-1, -1): 'h', (-1, 1): 'v', (1, -1): 'v', (1, 1): 'h'})):
            for (s, t), k in over.items(): A, B = ('v', x, s), ('h', y, t); onder_.append((B, A, (x+s*b, y+t*b)) if k == 'v' else (A, B, (x+s*b, y+t*b)))
    for laag, hoog_, m in onder_: lijn__[laag] = lijn__[laag].difference(band__[hoog_].buffer(-.05).intersection(Point(m).buffer(8.1)))
    q = unary_union([l.buffer(.55, cap_style=2, join_style=2) for l in lijn__.values()]).intersection(I); L = [LineString(I.exterior.coords)]; R = []
    for t in (-1, 1):
        L += [lijn_41((c+t*a, 1064.6), (c+t*a, 1261.4)) for a in (68.2, 61.4)]; Y = (1075.2, 1105.4, 1135, 1161.6, 1193, 1222.6, 1257.6); T_ = [(c+t*64.8, y) for y in Y]
        for x, y in T_: L += [LineString(box(x-3, y-3, x+3, y+3).exterior.coords), lijn_41((c+t*72, y), (c+t*68, y)), lijn_41((c+t*61.6, y), (c+t*57.2, y))]
        for a, b in zip((1064.6, *[y+3 for y in Y[:-1]]), (*[y-3 for y in Y[:-1]], 1249)): L += [lijn_41((c+t*(64.8+d), a), (c+t*(64.8+d), b)) for d in (-1.7, 0, 1.7)]
        L += [lijn_41((c+t*61.4, 1253.8), (c+t*72, 1253.8))]
    L += [lijn_41((c-61.4, 1254.4), (c+61.4, 1254.4)), lijn_41((c-72, 1261.4), (c+72, 1261.4))]; X = (c-30.6, c, c+30.6)
    for x in X: L += [LineString(box(x-3.2, 1254.4, x+3.2, 1261.4).exterior.coords), lijn_41((x, 1250.4), (x, 1254.4)), lijn_41((x, 1261.4), (x, 1265.6))]
    for a, b in zip((c-57, *[x+3.2 for x in X]), (*[x-3.2 for x in X], c+57)): L += [lijn_41((a, 1257.9+d), (b, 1257.9+d)) for d in (-1.7, 0, 1.7)]
    banden = unary_union([*staand_.values(), *liggend_.values()])
    ringen = [Point(c-.4, y).buffer(r+d, quad_segs=24).difference(Point(c-.4, y).buffer(r-d, quad_segs=24)) for y in (1103.6, 1192.2) for r, d in ((25.8, .5), (22.4, .6), (19, .6))]
    loodraam(g, V, L, 0, .8, tint=[(c+20.4, y, k) for y, k in ((1103.6, ROOD), (1192.2, ROOD))], rand=1, kleur=lambda x, y, o, e: (GEEL if o < 1500 else GROEN) if o > 1000 else ROOD if min(math.dist((x, y), (c, q)) for q in (1103.6, 1192.2)) < 24 else (GROEN if o < 34 else BLAUW) if not I.buffer(.5).contains(e) else GEEL if banden.contains(e.representative_point()) else BLAUW if o < 130 else GROEN, extra=unary_union([q, *ringen]))


def paneel_q(g):
    c, s, h = 942.6, 25.75, 26.02; V = box(c-72.6, 1300.4, c+72.6, 1476.2); X = [c+s*i for i in range(-2, 3)]; Y = [1300.4+h*j*.997 for j in range(7)]; L = []; R = []
    L += [lijn_41((x, Y[0]), (x, Y[6])) for x in X]+[lijn_41((X[0], y), (X[4], y)) for y in Y[1:]]
    for i in range(4):
        for j in range(6):
            x, y = (X[i]+X[i+1])/2, (Y[j]+Y[j+1])/2; L.append(LineString(box(x-4, y-4, x+4, y+4).exterior.coords)); L += [lijn_41((x+t*4, y+u*4), (x+t*s/2, y+u*h/2)) for t in (-1, 1) for u in (-1, 1)]
    for t in (-1, 1):
        L += [lijn_41((c+t*a, 1300.4), (c+t*a, b)) for a, b in ((55.8, 1461), (60.6, 1476.2), (66.2, 1464.6))]+[lijn_41((c+t*51.5, Y[6]), (c+t*60.6, 1464.6))]
        for y in Y[1:]: L.append(lijn_41((c+t*72.6, y), (c+t*51.5, y))) if y < 1450 else None; R.append((c+t*66.2, y, 3.6, 'k'))
        L += [lijn_41((c+t*72.6, 1464.6), (c+t*60, 1464.6))]
    L += [lijn_41((c-55.8, 1461), (c+55.8, 1461)), lijn_41((c-60.6, 1464.6), (c+60.6, 1464.6)), lijn_41((c-60.6, 1470.4), (c+60.6, 1470.4))]+[lijn_41((x, Y[6]), (x, 1476.2)) for x in X]; R += [(x+(.6 if i > 2 else 0), 1470.4, 3.6, 'k') for i, x in enumerate(X)]
    loodraam(g, V, L, 0, 1.1, R, rand=1.1, schijfglas=GROEN, kleur=lambda x, y, o, e: BLAUW if abs(x-c) > 60 or y > 1464.6 else ROOD if o < 53 and abs(x-c) < 50 else GEEL if abs(x-c) > 51.5 or y > 1450 else GLAS if (abs((y-Y[0])/h % 1-.5) > abs((x-X[0])/s % 1-.5)) else GROEN)


# ---- Deuren en puien ----
ROEDE = [(0, 0), (0, .8), (.7, 1.4), (1.8, 1.1), (2.6, -.4), (2.8, -4.6)]
SMAL = [(0, 0), (0, .5), (.6, .7), (1, .2), (1.2, -4.6)]
KLEIN = [(0, 0), (0, .5), (.6, .9), (1.3, .4), (1.8, -1.4), (2.1, -1.4)]


def ruit_41(g, v, L, U, lat=ROEDE, b=1., vorm_=None, **k):
    """Een glasopening in een plaat op U: een lat langs de rand en daarachter het glas in lood; `vorm_` is de omtrek van het glas als die van de opening afwijkt."""
    q = g.vorm(v); rand_(g, q, lat, U, 1, N, 9); glas = q.buffer(-(lat[-1][0]-.3), join_style=2)
    if vorm_ is not None: glad(g, lambda: [plaatje(g, e, 4, U-3, N) for w in delen(glas.difference(vorm_)) for e in stukken_(w)]); glas = glas.intersection(vorm_.buffer(.2))
    loodraam(g, glas, [l.intersection(glas) if hasattr(l, 'intersection') else LineString(l).intersection(glas) for l in L] if not k.get('los', 1) else los_([(l if hasattr(l, 'intersection') else LineString(l)).intersection(glas) for l in L]), U-4.4, b, rand=.7, dik=1.8, **{a: w for a, w in k.items() if a != 'los'})


def ruitnet(V, x0, y0, x1, y1, n, m):
    """Een net van n bij m ruiten met korte stukjes lood naar de rand V."""
    a, b, c, d = V; w, h = (x1-x0)/n, (y1-y0)/m; L = []
    for i in range(n):
        for j in range(m): L += [lijn_41((x0+i*w, y0+j*h), (x0+(i+1)*w, y0+(j+1)*h)), lijn_41((x0+(i+1)*w, y0+j*h), (x0+i*w, y0+(j+1)*h))]
    return L+[lijn_41((x0+i*w, p), (x0+i*w, q)) for i in range(n+1) for p, q in ((b, y0), (y1, d))]+[lijn_41((p, y0+j*h), (q, y0+j*h)) for j in range(m+1) for p, q in ((a, x0), (x1, c))]


def veldje(g, v, U, L=KLEIN, vloer=-1.4, op=None):
    """Een klein verdiept paneel, met `op` een opliggend veld op de vloer."""
    verdiepveld(g, v, U, L, vloer, None, 0., 8)
    if op is not None: q = g.vorm(op); rand_(g, q, [(0, -.6), (0, .9), (.6, 1.4), (1.4, .9), (1.7, .5)], U+vloer, 1, N, 2); g.vlak(q.buffer(-1.5, join_style=2), U+vloer+.5, 2)


def strook_41(g, x0, x1, y0, y1, P, U=0):
    """Een doorgaande lijst tussen y0 en y1; P = [(deel van de hoogte van onder af, uitsprong), ...]."""
    g.lijst([(x0, y1), (x1, y1)], [(a*(y1-y0), u) for a, u in P], U, 0, N, 10)


KIM = [(0, 0), (0, .8), (.2, 1), (.34, 2.2), (.5, 2.6), (.66, 2.2), (.8, 1), (1, .8), (1, 0)]
AFZAAT = [(0, 0), (0, 2.6), (.3, 2.8), (.62, 1.8), (.8, 1), (1, .8), (1, 0)]


@recht(0, HOUT)
def fig_1(g):
    c = 316.9; G = [(245.3, 196, 306.5, 274), (2*c-306.5, 196, 2*c-245.3, 274)]; P = [(226, 242.8), (309, 2*c-309), (2*c-242.8, 2*c-226)]
    g.vlak((226, 192, 2*c-226, 285), 0, 12, N, G)
    for x0, x1 in P:
        m, h = (x0+x1)/2, 6.6; w = (m-h, 199.6, m+h, 269.6); g.vlak((x0, 193, x1, 277), 2, 10, N, [w]); veldje(g, w, 2, [(0, 0), (0, .5), (.8, 1), (1.7, .5), (2.4, -1.4), (3.4, -1.4)], -1.4, (m-3, 204.5, m+3, 267)); g.vlak((x0-.5, 195.6, x1+.5, 197.4), 2.8, 8); omtrek(g, x0, x1, -2, 12, [(0, 270.8), [(.6, 271.2), (.8, 272.4), (.6, 273.6)], (1.2, 274), (1.2, 277)])
    LB = 'r1.4+.8 h2.6+1.2 r.8+.4 k3+1.2 r1.4+.2'; kap_(g, 226, 2*c-226, 193.4, LB, links=0, rechts=0); [kap_(g, x0, x1, 193.4, LB, 2, links=2*(i > 0), rechts=2*(i < 2)) for i, (x0, x1) in enumerate(P)]
    for a, s in ((c, 1), (c, -1)):
        X = lambda x: x if s > 0 else 2*c-x; bx = lambda x0, y0, x1, y1: (min(X(x0), X(x1)), y0, max(X(x0), X(x1)), y1); v_ = bx(245.3, 196, 306.5, 274); i0, i1 = sorted((X(254.5), X(300)))
        ruit_41(g, v_, [lijn_41((x, 190), (x, 280)) for x in (i0, i1)]+[lijn_41((v_[0], 204.5), (v_[2], 204.5)), lijn_41((i0, 266.5), (i1, 266.5))]+ruitnet((i0, 204.5, i1, 266.5), i0+4, 208, i1-4.3, 263.2, 3, 4), 0, SMAL)
        # het deurblad
        d = bx(228.4, 300, 314.8, 521); V = [bx(*q) for q in ((233, 304, 240.5, 311.6), (244.6, 304, 298.4, 311.6), (302, 304, 309.4, 311.6), (233, 316, 240.5, 470), (302, 316, 309.4, 470), (233, 473.6, 240.5, 482), (244.6, 473.6, 298.4, 482), (302, 473.6, 309.4, 482))]; O = bx(245, 317, 297.5, 469.6); K = bx(231, 490, 311, 517)
        g.vlak(d, -1.4, 8, N, [*V, O, K]); [veldje(g, q, -1.4) for q in V]; xa, xb = O[0]+7.5, O[2]-7.7; m = (xa+xb)/2; L = [lijn_41((x, 310), (x, 475)) for x in (xa, xb)]+[lijn_41((O[0], y), (O[2], y)) for y in (324.2, 365.5, 372.5, 413.5, 420.8, 462)]; E = []
        for y in (344.8, 392.9, 441.3):
            E.append(Point(m, y).buffer(13.4, quad_segs=14).difference(Point(m, y).buffer(11, quad_segs=14)))
            for i in range(8):
                r = math.pi*i/4; f = lambda a, b: (m+a*math.cos(r)-b*math.sin(r), y+a*math.sin(r)+b*math.cos(r)); E += [Polygon([f(11.4, 1.6), f(11.4, -1.6), f(7.6, 0)]), Polygon([f(13, 2.6), f(13, -2.6), f(14.6, -.9), f(17, 0), f(14.6, .9)])]
                hx, hy = (xb-xa)/2, 20.6; q = (m+(hx if math.cos(r) > .1 else -hx if math.cos(r) < -.1 else 0), y+(hy if math.sin(r) > .1 else -hy if math.sin(r) < -.1 else 0)); L.append(lijn_41(f(16, 0), q))
        ruit_41(g, O, L, -1.4, SMAL, extra=unary_union(E), tint=[(m, y, ROOD) for y in (344.8, 392.9, 441.3)])
        g.lijst([(d[0]+.4, 488.4), (d[2]-.4, 488.4)], [(0, 0), (0, 1), (.8, 1.8), (1.8, 1.4), (2.6, .4), (2.8, 0)], -1.4, 0, N, 6); rand_(g, K, [(0, 0), (0, .5), (.6, .8), (1.2, -.2), (1.4, -1.6), (5.4, -1.6), (5.5, .6), (6.4, 1.6), (7.4, .8), (7.8, -.6), (10.8, -.6), (11, .2), (11.6, .4), (12, .4)], -1.4, 1, N, 7); g.vlak(g.vorm(K).buffer(-11.8, join_style=2), -1, 5)
        strook_41(g, d[0], d[2], 519.4, 523.4, AFZAAT, -1); p0, p1 = sorted((X(227), X(314.6))); g.vlak((p0, 523.4, p1, 542.6), 1.2, 8); q0, q1 = sorted((X(226.2), X(228.4))); g.vlak((q0, 300, q1, 523.4), .4, 10)
    strook_41(g, 226, 2*c-226, 276.4, 285.8, [(0, 0), (0, 2), (.12, 2.8), (.3, 2.6), (.4, 1.4), (.62, 1.8), (.68, 3), (.8, 2.8), (.86, 1), (1, .7), (1, 0)]); g.vlak((226, 285, 2*c-226, 300), .5, 12); strook_41(g, 226, 2*c-226, 295.8, 300.6, KIM, .4)
    gedraaid(g, c, 0, [(2.1, 300.4), (2.1, 519.6)]); g.vlak((c-2.1, 300, c+2.1, 523), .2, 8); g.vlak((c-3.3, 520, c+3.3, 542.6), 2.4, 8)


@recht(0, WIT)
def fig_2(g):
    c, m = 544.2, 276.6; W = poort(c-87.6, c+87.6, 279.2, m, m-87.6).difference(poort(c-43.8, c+43.8, 290, m, m-43.8)); vol = poort(c-102, c+102, 293, m, m-102); bin_ = poort(c-30, c+30, 283, m, m-30); g.vlak(vol, 0, 12, N, [W, bin_])
    g.lijst([(c-87.4, 286), *cirkelboog(c, m, 87.4, 180, 0, stap=3), (c+87.4, 286)], [(0, -5), (0, .5), (1, 1.1), (3, 1.1), (4, .6), (9, .6), (9.8, 2), (11.4, 3), (13, 2.6), (14, 1.4), (14.6, 1.2), (14.6, 0)], 0, 0, N, 11)
    g.lijst([(c-29.6, 286), *cirkelboog(c, m, 29.6, 180, 0, stap=4), (c+29.6, 286)], [(0, -2), (0, 1), (1.4, 1.8), (2.6, 1.6), (3.2, .5), (6, .5), (6.6, 1.8), (7.6, 2.6), (8.8, 2), (10, .9), (12.4, .9), (13.4, .3), (14.4, 0), (14.4, -5)], 0, 0, N, 11)
    g.vlak(bin_.buffer(.4), -1.6, 8); h = Polygon([*cirkelboog(c-.4, 279, 23.8, 180, 0, stap=9)]); rand_(g, h, [(0, -.6), (0, 1.2), (.7, 2), (1.6, 1.8), (2.4, .4), (2.6, 0)], -1.6, 1, N, 3); g.vlak(h.buffer(-2.4), -1.7, 3)
    f = lambda r, a, d=0: (c+r*math.cos(math.radians(a))-d*math.sin(math.radians(a)), m-r*math.sin(math.radians(a))-d*math.cos(math.radians(a))); L, dots = [], []; bk = lambda r, a, d: f(math.sqrt(r*r-d*d), a, d)
    for a in (45, 90, 135):
        for d in (5.5, -5.5): L.append(lijn_41(bk(44, a, d), bk(87.4, a, d))); dots += [bk(44.6, a, d), bk(86.4, a, d)]
    R_ = []
    for s in (1, -1):
        X = lambda x: c+s*x; L += [lijn_41((X(43), y), (X(87.6), y)) for y in (268.5, 276.4)]; dots += [(X(43.8), 268.5), (X(86.8), 268.5), (X(43.8), 276.4), (X(87), 276.4)]
        for (x, y), H_ in (((25.8, 215.8), [bk(86, 90, 5.5), bk(44.8, 90, 5.5), bk(86, 135, -5.5), bk(44.8, 135, -5.5)]), ((61, 251.4), [bk(86, 135, 5.5), bk(44.8, 135, 5.5), (c-86, 268.5), (c-44, 268.5)])):
            R_.append((X(x), y, 4, 'v')); L += [lijn_41((X(x), y), (q if s < 0 else (2*c-q[0], q[1]))).difference(Point(X(x), y).buffer(3.8)) for q in H_]
    loodraam(g, W, los_([l.intersection(W) for l in L]), -3.6, 1., R_, rand=.8, dik=1.8, extra=unary_union([Point(q).buffer(1.6, quad_segs=6) for q in dots]))
    [strook_41(g, a, b, 282.8, 286, [(0, 0), (0, .6), (.3, 1.4), (.7, 1.2), (1, .3), (1, 0)]) for a, b in ((445.4, 506.6), (2*c-506.6, 2*c-445.4))]; g.vlak((c-32, 281.6, c+32, 285), -.2, 6)
    strook_41(g, 442.2, 2*c-442.2, 286, 293.4, [(0, 0), (0, .9), (.14, 1.1), (.24, 2), (.44, 3), (.6, 3), (.66, 2.2), (.8, 1.8), (1, 1.6), (1, 0)]); g.vlak((442.2, 292.6, 2*c-442.2, 301), .4, 12); strook_41(g, 442.2, 2*c-442.2, 299.6, 305, [(0, 0), (0, .8), (.3, 1.2), (.4, 2.2), (.7, 2.6), (1, 1.6), (1, 0)], .4)
    for x0, x1 in ((445, 508.2), (511.6, 2*c-511.6), (2*c-508.2, 2*c-445)):
        k = (x0+x1)/2-.2; O = (k-25.4, 312.4, k+25.4, 478); B = (k-25.2, 483, k+25.2, 514.6); g.vlak((x0, 305, x1, 521), -1.2, 8, N, [O, B]); ruit__ = box(k-22.6, 315.2, k+22.6, 475.2); ruit__ = ruit__.difference(unary_union([box(k+s*22.6-(0 if s < 0 else 6), 315.2, k+s*22.6+(6 if s < 0 else 0), 321.2).difference(Point(k+s*16.6, 321.2).buffer(6, quad_segs=10)) for s in (1, -1)]))
        L = [lijn_41((k-24, y), (k+24, y)) for y in (324, 364, 372.5, 415.5, 425.5, 466.5)]; R_ = []
        for y0, y1 in ((324, 364), (372.5, 415.5), (425.5, 466.5)): y = (y0+y1)/2; R_.append((k, y, 3.9, 'k')); L += [lijn_41((k, y), (k+a*22.6, q)).difference(Point(k, y).buffer(3.7)) for a in (1, -1) for q in (y0, y1)]
        ruit_41(g, O, L, -1.2, ROEDE, vorm_=ruit__, ronds=R_)
        rand_(g, B, [(0, 0), (0, .6), (.7, 1), (1.6, .5), (2.4, -1.8), (6, -1.8), (6.1, .4), (6.8, 1.2), (7.8, 1), (8.6, -.2), (9, -.3)], -1.2, 1, N, 7); g.vlak(g.vorm(B).buffer(-8.8, join_style=2), -1.5, 6)
    for a, b in ((442.2, 445), (508.2, 511.6), (2*c-511.6, 2*c-508.2), (2*c-445, 2*c-442.2)): g.vlak((a, 304.6, b, 522), .4, 10)
    strook_41(g, 442.2, 2*c-442.2, 520.6, 527, AFZAAT, -.4); g.vlak((442.2, 526.4, 2*c-442.2, 542.6), 1.4, 10)


KRAAL = [(0, 0), (0, 1), (.8, 1.6), (1.8, 1.2), (2.5, .1), (2.6, 0)]


def ster_5(c, y, a, b, d, n):
    """Een vierpuntige ster met langwerpige ruiten opzij, tussen x = a en x = b om het midden c."""
    L = [LineString([(c-3.4, y-4.5), (c, y-n), (c+3.4, y-4.5)]), LineString([(c-3.4, y+4.5), (c, y+n), (c+3.4, y+4.5)])]
    for s, e in ((-1, a), (1, b)): L += [lijn_41((c+s*3.4, y+t*4.5), (e, y+t*4.5)) for t in (1, -1)]+[LineString([(c+s*(d+4), y-4.5), (c+s*d, y), (c+s*(d+4), y+4.5)])]
    return L


@recht(0, HOUT)
def fig_3(g):
    c = 773; x0, x1 = 682.6, 2*c-682.6; O = (699, 196, 2*c-699, 261); g.vlak((x0, 180.6, x1, 542.6), 0, 12, N, [O, (684.8, 298.4, 760.4, 523), (2*c-760.4, 298.4, 2*c-684.8, 523), (763.4, 298.4, 2*c-763.4, 522)])
    rand_(g, (x0, 180.6, x1, 543), [(0, 0), (0, 2.2), (.7, 3), (1.7, 2.8), (2.4, 1.2), (2.6, .6), (3.4, .4), (3.6, 0)], 0, 1, N, 10); rand_(g, (686, 184, 2*c-686, 272.6), [(0, 0), (0, 1), (.8, 1.6), (1.8, 1.2), (2.6, .4), (2.9, 0)], 0, 1, N, 3)
    X = [709.6-c, 735.3-c, 743.8-c, 769.6-c]; X = [c+a for a in X]+[c-a for a in X]; L = [lijn_41((x, 190), (x, 270)) for x in X]+[lijn_41((690, y), (2*c-690, y)) for y in (208.6, 249.2)]
    def ster(m, y, h, w, q):
        R_ = Polygon([(m, y-h), (m+w*h/(h+q), y), (m, y+h), (m-w*h/(h+q), y)]); return [l for s in (1, -1) for l in (lijn_41((m, y-h), (m+s*w, y+q)), lijn_41((m, y+h), (m+s*w, y-q)))]+[lijn_41((m-w, y+t*q), (m+w, y+t*q)).difference(R_) for t in (1, -1)]
    for m in (722.5, 756.7, 2*c-756.7, 2*c-722.5): L += ster(m, 229, 15.5, 12.9, 7.5)
    ruit_41(g, O, L, 0, [(0, 0), (0, .8), (.8, 1.4), (2, 1), (3, -.8), (3.4, -1.2), (4.2, -1.4), (4.4, -4.6)], tint=[(m, 229, BLAUW) for m in (722.5, 756.7, 2*c-756.7, 2*c-722.5)])
    strook_41(g, 685, 2*c-685, 272.6, 285, [(0, 0), (0, .8), (.1, 1.4), (.26, 1.4), (.3, 2.6), (.42, 3.4), (.56, 3), (.68, 1.8), (.76, 1.8), (.8, 1), (1, .8), (1, 0)]); rand_(g, (684.8, 284.6, 2*c-684.8, 291.8), [(0, 0), (0, .5), (.7, .7), (1, -.6), (1.2, -1)], 0, 1, N, 4)
    strook_41(g, 685, 2*c-685, 291.6, 298.4, [(0, 0), (0, 1.2), (.2, 2.2), (.4, 2.2), (.5, 1.2), (.76, 1), (1, .4), (1, 0)])
    for s in (1, -1):
        bx = lambda a, y0, b, y1: (a, y0, b, y1) if s < 0 else (2*c-b, y0, 2*c-a, y1); V = [bx(684.8, 298.4, 758.4, 469.6), bx(684.8, 469.6, 758.4, 484), bx(684.8, 484, 758.4, 520.6)]; O = bx(698.2, 309.6, 746.2, 459.4); g.vlak(bx(684.8, 298.4, 758.4, 520.6), -1.4, 8, N, [O]); [rand_(g, q, KRAAL, -1.4, 1, N, 3) for q in V]
        m = (O[0]+O[2])/2; L = [lijn_41((m+t*12, 300), (m+t*12, 465)) for t in (1, -1)]+[lijn_41((O[0], y), (O[2], y)) for y in (322.6, 359, 367.3, 403.2, 411.5, 447)]
        for y in (340.6, 385.2, 429.4): L += ster(m, y, 12.8, 12, 6.2)
        ruit_41(g, O, L, -1.4, [(0, 0), (0, 1), (1, 1.8), (2.2, 1.4), (3, -.4), (3.4, -1.2), (4.2, -1.4), (4.4, -4.6)], tint=[(m, y, BLAUW) for y in (340.6, 385.2, 429.4)])
        rand_(g, bx(694, 491, 749, 512.6), [(0, 0), (0, .8), (.8, 1.2), (1.8, .8), (2.9, -1.2), (6.2, -1.2), (6.3, .2), (7, .8), (7.8, .4)], -1.4, 1, N, 7); g.vlak(g.vorm(bx(694, 491, 749, 512.6)).buffer(-7.6, join_style=2), -1.2, 5)
        g.vlak(bx(758.4, 298.4, 760.4, 523), .3, 9); g.vlak(bx(684.8, 520.6, 758.4, 523), -.4, 8)
    # de middenstijl met een ketting van ringen
    rand_(g, (763.4, 298.4, 2*c-763.4, 522), [(0, 0), (0, .8), (.8, 1.2), (1.8, .6), (2.4, -2.8), (3, -2.8)], 0, 1, N, 7); g.vlak((765.6, 300.6, 2*c-765.6, 519.8), -2.8, 6)
    ring_ = [plaat for plaat in zonder_gaten(Point(0, 0).buffer(5, quad_segs=7).difference(Point(0, 0).buffer(3, quad_segs=7)))]
    for i in range(38): y = 304.6+5.62*i; g.b.d.append({'g': [[N, 0, -.75, .75, [round(w, 2) for q in list(p.exterior.coords)[:-1] for w in q], .22, .22, 1] for p in ring_], 'm': [1, 0, 0, round(c-.4, 2), 0, 1, 0, .8, 0, 0, 1, round(g.H-y, 2)]})
    strook_41(g, 685, 2*c-685, 523, 527.8, [(0, 0), (0, 2.2), (.3, 2.6), (.6, 1.6), (1, .8), (1, 0)]); g.vlak((x0, 527, 757.6, 542.6), 1.6, 8); g.vlak((2*c-757.6, 527, x1, 542.6), 1.6, 8); g.vlak((757.6, 525.4, 2*c-757.6, 542.6), 2.8, 8)


@recht(0, HOUT)
def fig_4(g):
    c, m = 423.6, 675; f = lambda r, a: (c+r*math.cos(math.radians(a)), m-r*math.sin(math.radians(a))); F = Polygon([(c+79.4, 677), *cirkelboog(c, m, 79.4, 0, 180, stap=3), (c-79.4, 677)]); vol = poort(c-84.4, c+84.4, 981, m, m-84.4); d_ = [(345.6, 713.2, 420, 950.6), (2*c-420, 713.2, 2*c-345.6, 950.6)]
    g.vlak(vol, 0, 12, N, [F, *d_]); g.lijst([(c-79.2, 678.4), *cirkelboog(c, m, 79.2, 180, 0, stap=3), (c+79.2, 678.4)], [(0, -5), (0, .5), (.6, 1.4), (1.6, 1.8), (2.6, 1.2), (3, .5), (5.2, .5), (5.2, 0)], 0, 0, N, 11)
    L = [LineString(cirkelboog(c, m, r, 0, 180, stap=6)) for r in (40.4, 17.8)]; R_ = [(*f(40.4, 22.5*k), 2.1, 'k') for k in range(1, 8)]
    for k in range(17):
        a = 11.25*k; 0 < k < 16 and L.append(lijn_41(f(40.4, a), f(70.6, a))); L += [lijn_41(f(70.6, a), f(80, a+t*11.25)) for t in (1, -1) if 0 <= k+t <= 16]
        if not k % 2 and 0 < k < 16: L.append(lijn_41(f(17.8, a), f(40.4, a)))
        if k % 4 == 2: L += [lijn_41(f(12.2, a), f(17.8, a+t*22.5)) for t in (1, -1)]+[lijn_41(f(12.2, a), f(6.3, a))]
    dicht = unary_union([Point(x, y).buffer(1.9) for x, y, *_ in R_]); h = Point(c, m).buffer(6.3); loodraam(g, F, los_([l.intersection(F).difference(dicht).difference(h) for l in L]), -4, .9, R_, rand=.8, dik=1.8, extra=h.exterior.buffer(.5).intersection(F))
    strook_41(g, c-84.4, c+84.4, 678, 689.4, [(0, 0), (0, .6), (.1, .8), (.2, 1.6), (.3, 1.6), (.36, 2.8), (.5, 3.4), (.64, 2.8), (.72, 1.6), (.86, 1.2), (1, .6), (1, 0)]); rand_(g, (343.6, 689.4, 2*c-343.6, 696.8), [(0, 0), (0, .4), (.6, .6), (.9, -.8), (1.2, -1)], .4, 1, N, 6); g.vlak((c-84.4, 688.6, c+84.4, 698), .4, 10, N, [(343.6, 689.4, 2*c-343.6, 696.8)]); g.vlak((344, 690, 2*c-344, 696.4), -.6, 6)
    strook_41(g, c-84.4, c+84.4, 696.8, 707.4, [(0, 0), (0, .8), (.2, 1.2), (.26, 2.2), (.4, 2.6), (.46, 3.4), (.62, 3.4), (.7, 2.2), (.8, 1.4), (1, .8), (1, 0)]); strook_41(g, c-84.4, c+84.4, 711.8, 713.6, [(0, 0), (0, 1), (.5, 1.4), (1, 1), (1, 0)])
    for a, b in ((c-84.4, 345.6), (420, 2*c-420), (2*c-345.6, c+84.4)): g.vlak((a, 707, b, 952), .8, 6); g.vlak((a if a < 345 or a > 430 else a-1.8, 953.6, b if b > 430 and a > 430 or b < 350 else b+1.8, 981), 2.6, 9) if a != c-84.4 and a <= 430 else g.vlak((a, 953.6, b+1.8, 981) if a < 345 else (a-1.8, 953.6, b, 981), 2.6, 9)
    for s in (1, -1):
        bx = lambda a, y0, b, y1: (a, y0, b, y1) if s < 0 else (2*c-b, y0, 2*c-a, y1); O = bx(355.2, 723.4, 411.8, 888); g.vlak(bx(345.6, 713.2, 420, 950.6), -1.4, 8, N, [O]); [rand_(g, bx(345.6, a, 420, b), KRAAL, -1.4, 1, N, 3) for a, b in ((713.2, 896.8), (896.8, 906.6), (906.6, 950.6))]
        X = [383.4+t*17 for t in (-1, 0, 1)] if s < 0 else [2*c-383.4+t*17 for t in (-1, 0, 1)]; Y = (737.8, 758.5, 777, 786, 806.5, 826, 835, 856, 874.5); q = [(X[1], y, 2.4) for y in Y if y not in (758.5, 806.5, 856)]+[(x, y, 2.4) for x in (X[0], X[2]) for y in (758.5, 806.5, 856)]+[(X[1], y, 6.2) for y in (758.5, 806.5, 856)]
        D = [Polygon([(x, y-r), (x+r, y), (x, y+r), (x-r, y)]) for x, y, r in q]; W = unary_union(D); ruit_41(g, O, [l.difference(W) for l in [lijn_41((x, 720), (x, 890)) for x in X]+[lijn_41((O[0], y), (O[2], y)) for y in Y]]+[LineString(e.exterior.coords) for e in D], -1.4, [(0, 0), (0, .8), (.7, 1.3), (1.6, .8), (1.9, .8), (2.6, .2), (3.4, -1), (3.8, -4.6)], .9)
        B = bx(355.2, 914, 411.6, 941.4); rand_(g, B, [(0, 0), (0, 1.2), (.8, 2), (1.8, 1.6), (2.4, -.6), (3.4, -.6), (4.6, .2), (4.8, .2)], -1.4, 1, N, 5); g.vlak(g.vorm(B).buffer(-4.6, join_style=2), -1.2, 5); g.vlak(bx(347.8, 953.6, 417.8, 981), 1.4, 8)
    strook_41(g, c-84.4, c+84.4, 950.6, 953.8, [(0, 0), (0, 2.8), (.4, 3), (.7, 1.6), (1, 1), (1, 0)])


def boog_56(x, d=0): return 949.2-math.sqrt((356.7-d)**2-(x-651)**2)


@recht(0, HOUT)
def fig_5(g):
    m, x0 = 651.2, 555.8; pad_ = lambda a, b, d: [(a+(b-a)*i/20, boog_56(a+(b-a)*i/20, d)) for i in range(21)]; F = Polygon([*pad_(560.2, m, 5.8), (m, 676.4), (560.2, 676.4)]); D = (560.8, 711, 648.6, 950.8); g.vlak(Polygon([*pad_(x0, m, 0), (m, 981), (x0, 981)]), 0, 12, N, [F, D])
    g.lijst([(x0+.2, 676.2), *pad_(x0+.2, m, 0)][::-1], [(0, 0), (0, .8), (.8, 1.2), (3.6, 1.2), (4.2, .4), (4.4, 0)], 0, 0, N, 10); g.lijst([(560.4, 676.2), *pad_(560.4, m, 6)][::-1], [(0, 0), (0, 1), (.6, 1), (1.2, -.6), (1.4, -5)], 0, 0, N, 11)
    L = [lijn_41((570.3, 600), (570.3, 680)), lijn_41((646.6, 590), (646.6, 633)), lijn_41((646.6, 642), (646.6, 680)), LineString([(560, 616.7), *pad_(570.3, m, 13.4)]), lijn_41((560, 667.6), (m, 667.6)), lijn_41((608.3, 600), (608.3, 629.4)), lijn_41((608.3, 645.8), (608.3, 667.6)), lijn_41((561.4, 633.2), (570.3, 642.2)), lijn_41((561.4, 642.2), (570.3, 633.2)), LineString([(646.6, 633.2), (m, 637.7), (646.6, 642.2)]), *ster_5(608.3, 637.7, 570.3, 646.6, 7.9, 8.3)]
    G = Polygon([*pad_(561.4, m, 7), (m, 675), (561.4, 675)]); loodraam(g, G, los_([l.intersection(G) for l in L]), -4, .9, rand=.7, dik=1.8)
    strook_41(g, x0, m, 675.6, 690, [(0, 0), (0, .8), (.08, 1.2), (.14, 2.4), (.28, 3), (.34, 2.2), (.42, 2.8), (.52, 2.6), (.58, 1.4), (.7, 1), (.9, .8), (1, .4), (1, 0)]); strook_41(g, x0, m, 696, 705, [(0, 0), (0, .8), (.24, 1.2), (.3, 1.8), (.6, 2.6), (.84, 2.8), (1, 1.6), (1, 0)]); strook_41(g, x0, m, 709.8, 712, [(0, 0), (0, 1), (.5, 1.5), (1, 1), (1, 0)])
    for a, b, k in ((x0, 560.8, 562.8), (648.6, m, m)): g.vlak((a, 705, b, 951), .8, 6); g.vlak((a if b < 600 else a-2.8, 953.6, k, 981), 2.6, 9)
    O = (570, 719.8, 640.4, 938.6); g.vlak(D, -1.4, 8, N, [O]); rand_(g, D, KRAAL, -1.4, 1, N, 3); a, b = 584.4, 626.6; R_ = []; e = (576.4, 634)
    L = [lijn_41((e[0], y), (e[1], y)) for y in (734, 775.7, 784, 827, 835.5, 878.2, 886, 927.6)]; Y = (724.6, 734, 775.7, 784, 827, 835.5, 878.2, 886, 927.6, 934)
    for y, y0, y1 in ((755.2, 734, 775.7), (805.4, 784, 827), (856.4, 835.5, 878.2), (906.8, 886, 927.6)): L += [*ster_5(604.8, y, a, b, 6.3, 7.4), lijn_41((604.8, y0), (604.8, y-7.4)), lijn_41((604.8, y+7.4), (604.8, y1))]+[lijn_41((p, y-s*4.5), (q, y+s*4.5)) for s in (1, -1) for p, q in ((e[0]-1, a), (b, e[1]+1))]+[lijn_41((x, p), (x, q)) for x in (a, b) for p, q in ((y0, y-4.5), (y+4.5, y1))]
    L += [lijn_41((x, p), (x, q)) for x in (a, b) for p, q in ((720, 734), (775.7, 784), (827, 835.5), (878.2, 886), (927.6, 938))]; R_ = [(x, y, 1.75, 'v') for x in (*e, a, b) for y in Y]; dicht = unary_union([Point(x, y).buffer(1.5) for x, y, *_ in R_])
    ruit_41(g, O, [l.difference(dicht) for l in L], -1.4, [(0, 0), (0, 1), (1, 1.8), (2, 1.4), (2.8, -.8), (3.6, -1), (4.2, -.4), (4.8, -1), (5, -4.6)], .8, ronds=R_)
    strook_41(g, x0, m, 950.8, 954.2, [(0, 0), (0, 2.8), (.4, 3), (.7, 1.6), (1, 1), (1, 0)]); g.vlak((562.8, 953.6, 645.8, 981), 1.4, 9)


def ster_6(m, y):
    """Een achtpuntige knoop van ruiten en gevlochten banden om (m, y), 47,5 breed en 56,3 hoog."""
    L = []
    for s in (1, -1):
        X = lambda a: m+s*a
        L += [LineString([(X(13.5), y-14.4), (X(27.8), y), (X(13.5), y+14.4)]), LineString([(X(13.5), y-7), (X(20.6), y), (X(13.5), y+7), (X(6.6), y), (X(13.5), y-7)]), lijn_41((X(20.6), y), (X(24.2), y-3.4)), lijn_41((X(20.6), y), (X(24.2), y+3.4))]
        for t in (1, -1):
            Y = lambda b: y+t*b; L += [LineString([(X(13.5), Y(14.4)), (X(-3.5), Y(31.6))]), LineString([(X(6.8), Y(14.4)), (X(-3.5), Y(24.6))]), LineString([(m, Y(7.2)), (X(6.8), Y(14.4))]), lijn_41((X(6.8), Y(14.4)), (X(13.5), Y(14.4))), lijn_41((X(13.5), Y(7)), (X(13.5), Y(14.4))), LineString([(X(3.9), Y(11)), (X(3.9), Y(3.4)), (X(10), Y(3.4))]), lijn_41((X(13.5), Y(14.4)), (X(23.7), Y(24.8)))]
    return L


@recht(0, HOUT)
def fig_6(g):
    m, x1 = 651.4, 749.6; pad_ = lambda a, b, d: [(a+(b-a)*i/20, boog_56(a+(b-a)*i/20, d)) for i in range(21)]; F = Polygon([(m, 676.4), *pad_(m, 743.8, 5.8), (743.8, 676.4)]); D = (653.4, 700.6, 746.4, 949.6); g.vlak(Polygon([(m, 981), *pad_(m, x1, 0), (x1, 981)]), 0, 12, N, [F, D])
    g.lijst([*pad_(m, x1-.2, 0), (x1-.2, 676.2)][::-1], [(0, 0), (0, .8), (.8, 1.2), (3.6, 1.2), (4.2, .4), (4.4, 0)], 0, 0, N, 10); g.lijst([*pad_(m, 743.6, 6), (743.6, 676.2)][::-1], [(0, 0), (0, 1), (.6, 1), (1.2, -.6), (1.4, -5)], 0, 0, N, 11)
    A, B, C, D_, E, F_ = (666.5, 626.5), (696, 626.5), (724.5, 626.5), (666.5, 656.5), (696, 656.5), (724.5, 656.5); ruit__ = lambda x, y, r: LineString([(x, y-r), (x+r, y), (x, y+r), (x-r, y), (x, y-r)]); S_ = lambda *p: LineString(p)
    L = [S_((652.2, 600), (652.2, 676)), S_((737.8, 606), (737.8, 676)), LineString(pad_(652, 737.8, 10)), S_((652.4, 613.4), (663.3, 613.4)), S_((669.7, 613.4), (692.8, 613.4)), S_((699.2, 613.4), (721.3, 613.4)), S_((727.7, 613.4), (737.8, 613.4)), S_((652, 669.6), (744, 669.6)), *[ruit__(x, 613.4, 3.2) for x in (666.5, 696, 724.5)], *[ruit__(709.8, y, 2.8) for y in (626.5, 656.5)], *[S_((652.2, y-3.2), (655.4, y), (652.2, y+3.2)) for y in (626.5, 656.5)]]
    for x, y, t in ((681.2, 641.4, 1),): L += [S_((x-4, y-12), (x-4, y-4), (x-11, y-4)), S_((x+3.6, y-12), (x+3.6, y-4.4), (x+11, y-4.4)), S_((x-10.6, y+3.6), (x-4, y+3.6), (x-4, y+11.6)), S_((x+11, y+3.6), (x+3.6, y+3.6), (x+3.6, y+11.6))]
    L += [S_((x, y-7), (x+7, y), (x, y+7), (x-7, y), (x, y-7)) for x, y in ((681.2, 626.5), (681.2, 656.5))]+[S_((x, y-7.2), (x+7.4, y), (x, y+7.2), (x-7.2, y), (x, y-7.2)) for x, y in ((666.5, 641.5), (696, 641.5), (724.5, 641.8))]
    L += [S_(A, (652.4, 641.2), D_), S_((666.5, 634.4), (656, 645)), S_((666.5, 648.8), (655.6, 637.8)), S_(B, (709.9, 641.3), E), S_((696, 634.4), (706.3, 645)), S_((696, 648.8), (706.3, 637.8)), S_(C, (709.9, 641.3), F_), S_((724.5, 634.4), (713.4, 645)), S_((724.5, 649), (713.4, 637.8))]
    L += [S_(A, (680.7, 613.2), B), S_((674.4, 626.5), (684.4, 616.4)), S_((688, 626.5), (677.6, 616.2)), S_(D_, (680.7, 670), E), S_((674.4, 656.5), (684.4, 666.4)), S_((688, 656.5), (677.6, 666.6)), S_((653, 613.6), A), S_(B, (709.8, 613.4), C), S_(C, (737.4, 613.6)), S_((731.6, 626.5), (737.8, 620)), S_(D_, (653.4, 669.6)), S_(E, (709.6, 669.6), F_), S_(F_, (737.4, 669.6)), S_((730.6, 656.5), (737.8, 663.8))]
    for y in (626.5, 656.5): L += [S_((655.4, y), (674.4, y)), S_((688, y), (707, y)), S_((712.6, y), (731.6, y))]
    L += [S_((666.5, 600), (666.5, 610.2)), S_((666.5, 616.6), (666.5, 634.4)), S_((666.5, 648.8), (666.5, 676)), S_((696, 604), (696, 610.2)), S_((696, 616.6), (696, 634.4)), S_((696, 648.8), (696, 666.6), (693, 669.6)), S_((676.5, 602.6), (680.7, 607), (684, 603)), S_((680.7, 607), (680.7, 613.4)), S_((705.6, 605.6), (709.8, 611), (714, 607.4)), S_((709.8, 611), (709.8, 623.7)), S_((709.8, 629.3), (709.8, 653.7)), S_((709.8, 659.3), (709.8, 669.6)), S_((724.5, 616.6), (724.5, 634.4)), S_((724.5, 649), (724.5, 666.4)), S_((721, 669.6), (724.5, 666.4), (728, 669.6)), S_((663.6, 669.6), (666.5, 666.6), (669.4, 669.6)), S_((680.7, 669.6), (680.7, 676))]
    L += [S_((731.6, 626.5), (735.4, 630.4), (735.4, 638), (729, 638)), S_((731, 645.4), (735.2, 645.4), (735.2, 652), (730.6, 656.5)), S_((735.4, 630.6), (737.8, 630.6)), S_((652.2, 606.4), (655.6, 602.6)), S_((655.6, 602.6), (655.6, 598))]
    G = Polygon([(m, 675), *pad_(m, 742.4, 7), (742.4, 675)]); loodraam(g, G, los_([l.intersection(G) for l in L]), -4, .8, rand=.7, dik=1.8)
    strook_41(g, m, x1, 675.6, 690, [(0, 0), (0, .6), (.06, 1.8), (.16, 2.8), (.26, 2.4), (.34, 3), (.46, 2.4), (.54, 1.6), (.62, 2.4), (.74, 2), (.84, .8), (1, .4), (1, 0)]); strook_41(g, m, x1, 695.6, 701.6, [(0, 0), (0, 1.4), (.3, 1.8), (.4, 2.8), (.7, 2.8), (1, 1.4), (1, 0)])
    O = (666.8, 711.8, 735, 892.8); g.vlak(D, -1.4, 8, N, [O]); [rand_(g, (653.4, a, 746.4, b), [(0, 0), (0, 1.2), (.7, 1.8), (1.6, 1.4), (2.2, .7), (2.8, .7), (3.4, .1), (3.5, 0)], -1.4, 1, N, 3) for a, b in ((700.6, 902.4), (902.4, 949.6))]
    V = (671.6, 717.4, 730, 889); I = box(*V); L = [l for y in (719, 775.3, 831.6, 887.9) for l in ster_6(701, y)]; hoog_ = (722.5, 744.4, 750.5, 800.5, 807, 856.6, 863, 883); K = box(673, 722.5, 729.4, 883); L = [l.intersection(K) for l in L]+[S_((x, 715), (x, 890)) for x in (677, 724.6)]+[S_((V[0], y), (V[2], y)) if y in (722.5, 883) else l for y in hoog_ for l in ([S_((V[0], y), (697.6, y)), S_((704.5, y), (V[2], y))] if y not in (722.5, 883) else [S_((V[0], y), (V[2], y))])]
    ruit_41(g, O, L, -1.4, [(0, 0), (0, .8), (.8, 1.3), (1.8, 1), (2.6, 0), (3.2, .3), (4, -.2), (4.8, -1.2), (5, -4.6)], .8)
    B = (667.2, 911, 735.2, 941.4); rand_(g, B, [(0, 0), (0, .8), (.8, 1.3), (1.8, 1), (2.6, -.2), (3.2, .1), (4, -.4), (5, -1.4), (5.6, -1.4)], -1.4, 1, N, 6); g.vlak(g.vorm(B).buffer(-5.2, join_style=2), -2.8, 4)
    strook_41(g, m, x1, 949.6, 954.6, [(0, 0), (0, 2.8), (.4, 3.2), (.6, 2.8), (.7, 1.6), (1, .8), (1, 0)]); g.vlak((m, 954, 655, 981), 2.6, 9); g.vlak((655, 954, x1, 981), 1.6, 9)


PUNTVELD = [(1.1, .5), (2.4, .9), (3, -1.9)]


def knoopruit(X, Y, V, r=3.6):
    """Een raster van roeden met een open ruitje op elke kruising en driehoekjes langs de rand; geeft lijnen en knopen."""
    V = V if hasattr(V, 'bounds') else box(*V); a, b, c, d = V.bounds; K = [(x, y) for x in X for y in Y if V.buffer(-3).contains(Point(x, y))]; ruit__ = lambda x, y, q: Polygon([(x, y-q), (x+q, y), (x, y+q), (x-q, y)])
    open__ = unary_union([ruit__(x, y, r-1.7) for x, y in K]); L = [lijn_41((x, b-1), (x, d+1)) for x in X]+[lijn_41((a-1, y), (c+1, y)) for y in Y]
    return [l.intersection(V).difference(open__) for l in L], unary_union([ruit__(x, y, r) for x, y in K]).difference(open__)


def blok_41(g, v, uit, diep):
    """Een houten blok dat dieper is dan breed: twee lagen als een stuk, zodat de draad in het voorvlak ligt."""
    glad(g, lambda: [g.vlak(v, uit, 0), g.vlak(v, 0, diep)])


@recht(0, HOUT)
def fig_7(g):
    c = 546.; M = lambda x: 2*c-x; sp = lambda q: (M(q[2]), q[1], M(q[0]), q[3]); om_ = lambda q: [q, sp(q)]; x0, x1 = 265, M(265); mz, my, mr = 366.5, 1208.5, 1204
    A = [(mz, my, 61.4), (M(mz), my, 61.4), (c, mr, 78)]; licht = [poort(a-r, a+r, 1216.4, y, y-r) for a, y, r in A]; S_ = [q for v in ((296, 1091, 437, 1106.2),) for q in om_(v)]+[(457, 1091, M(457), 1106.2)]
    # de zwikken naast de bogen
    Z = []
    for a, y, r in A[:2]: Z += [box(a-71, 1113.4, a+71, 1200).difference(Point(a, y).buffer(78.4, quad_segs=40)).difference(Point(a, 1122).buffer(11.6, quad_segs=14))]
    Z.append(box(457, 1113.4, M(457), 1200).difference(Point(c, mr).buffer(95, quad_segs=48))); Z = [e.simplify(.02) for z in Z for e in delen(z) if e.area > 60]; H = [(a, 1122) for a in (mz, M(mz))]
    ruiten = [(343, 1244.4, 389, 1364.2), (473, 1244.4, 499, 1364.2)]; deuren = [q for v in ruiten for q in om_(v)]+[(515, 1244.4, M(515), 1364.2)]
    rij = [(309.6, 328), (342.6, 389.4), (404, 421.6), (472.4, 498.8)]; vak = [((a, y0, b, y1), k) for y0, y1, k in ((1368.4, 1387, 3.7), (1410.6, 1449.2, 3.7)) for a, b in rij]+[((a, 1244, b, 1364.4), 3.9) for a, b in ((309.6, 328), (404, 421.6))]
    vak += [((a, 1394.6, b, 1402.4), 0) for a, b in ((309.2, 330), (339.4, 391.6), (400.8, 422.8), (470.4, 502.2))]; vak = [(q, k) for v, k in vak for q in om_(v)]+[((515, a, M(515), b), k) for a, b, k in ((1368.4, 1387, 3.7), (1410.6, 1449.2, 3.7))]+[((510.4, 1394.6, M(510.4), 1402.4), 0)]
    diep_ = [q for v in ((268, 1243.6, 301.8, 1387.4), (430.4, 1243.6, 462.2, 1387.4), (268, 1410.4, 301.2, 1449.4), (430.4, 1410.4, 462.2, 1449.4)) for q in om_(v)]; fr = [q for v in ((306.8, 1223.6, 424.8, 1234.6),) for q in om_(v)]+[(467.6, 1223.6, M(467.6), 1234.6)]
    g.vlak((x0, 1087, x1, 1474.6), 0, 12, N, [*licht, *S_, *Z, *[Point(p).buffer(8.6, quad_segs=14) for p in H], *deuren, *[v for v, _ in vak], *diep_, *fr])
    [veldje(g, v, 0, KLEIN, -1.4, tuple(a+b for a, b in zip(v, (k, k, -k, -k))) if k else None) for v, k in vak]; [verdiepveld(g, v, 0, [(0, 0), (0, .8), (.8, 1.2), (1.6, .6), (2.2, -2), (2.6, -2)], -2, None, 0., 8) for v in diep_]
    # de ruiten in de deuren
    for v, X in ((deuren[0], (347.5, 384.5, 2)), (deuren[1], (M(384.5), M(347.5), 2)), (deuren[2], (477.6, 494.4, 1)), (deuren[3], (M(494.4), M(477.6), 1)), (deuren[4], (520.6, M(520.6), 3))): ruit_41(g, v, ruitnet(v, X[0], 1250, X[1], 1358.6, X[2], 6), 0, SMAL)
    # de bovenlichten
    for (a, y, r), X, Y in zip(A, ([321.8, 336.2, 351.2, 366.5, 381.8, 396.8, 411.2], [M(q) for q in (321.8, 336.2, 351.2, 366.5, 381.8, 396.8, 411.2)], [c+15.3*i for i in range(-4, 5)]), ((1150.4, 1166.8, 1183, 1198.8),)*2+((1133, 1148, 1166, 1183, 1198.8),)):
        V = poort(a-r+1.8, a+r-1.8, 1215.2, y, y-r+1.8); L, K = knoopruit(X, Y, V); L = [l if r > 70 or not (l.length and abs(l.bounds[1]-1150.4) < .1 and abs(l.bounds[3]-1150.4) < .1) else l for l in L]
        K = unary_union([K, *[Polygon([(q-3, 1215.2), (q, 1211.6), (q+3, 1215.2)]) for q in X]]); loodraam(g, V, los_(L), -4, 1., rand=.9, dik=2, extra=K)
        g.lijst([(a-r, 1218), *cirkelboog(a, y, r, 180, 0, stap=3), (a+r, 1218)], [(-2, -5), (-2, -1.2), (-1.4, -.6), (-.6, -.8), (-.5, .2), (0, .4), (.8, 1.1), (1.7, .5), (7.4, .5), (7.9, 1), (10.2, 1.3), (11.2, 2.4), (13.2, 3.2), (15, 2.8), (15.9, 1), (16, 0)], 0, 0, N, 11); g.lijst([(a-r, 1216.4), (a+r, 1216.4)], [(0, 0), (0, .6), (.8, .9), (1.3, .5), (1.4, -5)], 0, 0, N, 11)
    for z in Z: treden_(g, z, PUNTVELD); g.vlak(z.buffer(-2.9, join_style=2, mitre_limit=8), -1.9, 6); [stomp(g, e.simplify(.05), -1.9, 1.7, 1.1, N) for e in delen(z.buffer(-5, join_style=2, mitre_limit=8)) if e.area > 8]
    for a, y in H: kring(g, a, y, 8.4, [(0, -2.6), (0, .8), (.9, 1.6), (1.9, 1), (2.6, 0)], 0, N, 6); g.vlak(Point(a, y).buffer(8.5, quad_segs=14), -2.6, 4); kapsel(g, a, y+.4, 12.4, -2.4, N)
    # het fries met de meander
    for v, n, w in ((S_[0], 5, 11.), (S_[1], 5, 11.), (S_[2], 7, 10.75)):
        a, b = v[0], v[2]; m = (a+b)/2; verdiepveld(g, v, 0, [(0, 0), (0, .7), (.8, 1.1), (1.6, .6), (2, -1.6), (2.2, -1.6)], -1.6, None, 0., 8)
        for s in (1, -1):
            X = lambda q: m+s*(q-m); veldje_ = (min(X(a+3.8), X(a+10.8)), 1095, max(X(a+3.8), X(a+10.8)), 1102); g.vlak(veldje_, -.4, 3); nokkop(g, [(veldje_[0]+1, 1096), (veldje_[2]-1, 1096), (veldje_[2]-1, 1101), (veldje_[0]+1, 1101)], ((veldje_[0]+veldje_[2])/2-.1, 1098.5), ((veldje_[0]+veldje_[2])/2+.1, 1098.5), -.4, 1.2); g.vlak((X(a+13)-.8, 1092.8, X(a+13)+.8, 1104.4), -.2, 4)
            h = m-n*w; W = []
            for i in range(n): p = h+i*w; W += [[(p+.6, 1101.6), (p+.6, 1095.2), (p+8, 1095.2), (p+8, 1099.6), (p+4.6, 1099.6), (p+4.6, 1097.5), (p+6.4, 1097.5)], [(p+2.6, 1101.6), (p+w+.6, 1101.6)]]
            for l in W: l = LineString([(X(x), y) for x, y in l]).intersection(box(m-n*w-1, 1090, m+n*w+1, 1110)); l.length > .5 and plaatje(g, l.buffer(.55, cap_style=3, join_style=2), 1.8, -.8, N)
    # lijsten: kroonlijst, onder het fries en de impost
    KL = 'r1.2+1 r2.4+2.2 k2.2+1.4 r2.4+.4'; kap_(g, x0, x1, 1088.4, KL, links=0, rechts=0); LT = [(0, 0), (0, 1), (.25, 1.4), (.35, 2.2), (.7, 2.6), (1, 1), (1, 0)]; IM = [(0, 0), (0, 1.6), (.3, 2.2), (.4, 3.4), (.7, 3.6), (.8, 2), (1, 1.4), (1, 0)]
    for a, b in ((296, 437), (456, M(456)), (M(437), M(296))): strook_41(g, a, b, 1108.4, 1112.2, LT)
    strook_41(g, x0, x1, 1217.6, 1223.6, IM); strook_41(g, x0, x1, 1234.4, 1238.6, [(0, 0), (0, .8), (.3, 1), (.4, 2.2), (.8, 2.6), (1, 1), (1, 0)])
    # de donkere friezen met een rij knoppen en druppels
    for a, y0, b, y1 in fr:
        verdiepveld(g, (a, y0, b, y1), 0, [(0, 0), (0, .3), (.8, .5), (1.2, -2), (1.4, -2)], -2, None, 0., 8); n = round((b-a-4)/5.3); w = (b-a-4)/n; g.vlak((a+1.6, 1224.8, b-1.6, 1226), -.6, 4)
        for i in range(n): x = a+2+w*(i+.5); bol(g, x, 1228.4, 1.5, 1.6, 1.6, 0, 1.6, -2, 0, N); bloemblad(g, x+w/2, 1229, 3.6, 2.4, 180, 1.2, -2, 1, N) if i < n-1 else None
    # de stijlen en lijntjes van de onderpui
    for a in (334.4, 395.6, 506.4):
        for X in (a, M(a)): g.vlak((X-3, 1238.4, X+3, 1456.4), .7, 5); g.vlak((X-1.3, 1238.4, X+1.3, 1456.4), 2, 5); g.vlak((X-3.4, 1456, X+3.4, 1474.6), 2.4, 6)
    for y in (1391.6, 1404): [strook_41(g, a, b, y-.7, y+.7, [(0, 0), (0, .7), (.5, 1), (1, .7), (1, 0)]) for a, b in ((x0, 331.4), (337.4, 392.6), (398.6, 503.4), (509.4, M(509.4)), (M(503.4), M(398.6)), (M(392.6), M(337.4)), (M(331.4), x1))]
    strook_41(g, x0, x1, 1454.8, 1457.2, [(0, 0), (0, 1.8), (.5, 2.2), (1, 1.4), (1, 0)]); g.vlak((x0+3, 1457, x1-3, 1474.6), 1.2, 8)
    # de zuilen
    for k in (285.2, 446.8, M(446.8), M(285.2)):
        a, b = {285.2: (x0, 306.6), 446.8: (425.4, 467.2)}.get(k, (0, 0)); a, b = (a, b) if b else ((M(467.2), M(425.4)) if k < 700 else (M(306.6), x1))
        for y0, y1 in ((1223.8, 1234.2), (1238.8, 1391), (1404.8, 1454.6)): H_ = [v for v in diep_ if v[0] > a-1 and v[2] < b+1 and y0 < v[1] < y1]; g.vlak((a, y0, b, y1), .8, 1.4, N, H_)
        # boven: een stijl met een halfronde staaf, een ring en een gebroken kroonlijst
        g.vlak((k-6.9, 1088, k+6.9, 1218), 3.4, 6); gedraaid(g, k, 3.2, [(4, 1088.2), (4, 1108.6), [(4.6, 1109), (5.4, 1110), (5.6, 1111), (5.4, 1112), (4.6, 1113)], (4, 1113.4), (4, 1215), (5.2, 1216), (5.2, 1217.8)]); g.vlak((k-7.5, 1109.6, k+7.5, 1112.4), 4.2, 6)
        kap_(g, k-6.9, k+6.9, 1088.4, KL, 7.2, 2); doos(g, k-7, k+7, -12, 6, 1223.6, 'r1.8+.6 h1+1 r2.4+.6 r.8+.2', N)
        # onder: kapiteel, schacht, gedraaide voet en postament
        gedraaid(g, k, 5, [(8.4, 1223.4), (8.6, 1224.2), (7.4, 1225), [(6.4, 1226.4), (5.4, 1229), (4.9, 1231)], (4.8, 1231.6), [(5.6, 1232), (5.9, 1232.8), (5.6, 1233.6)], (4.9, 1234), [(5.1, 1270), (5.6, 1305), (6.4, 1339)], (6.5, 1352), [(7.4, 1352.8), (8.4, 1354.4), (8.8, 1356), (8.4, 1357.4)], (6.9, 1358.2), [(6.4, 1359.4), (6.9, 1360.8)], [(7.3, 1362), (6.7, 1363.6)], [(6.4, 1364.6), (7.2, 1366.2), (6.6, 1368.2)], (5.6, 1369.6), [(6.3, 1372), (7.1, 1376), (7.6, 1380), (8.2, 1384)], [(8.8, 1385), (8.8, 1386.6), (7.6, 1387.8)], [(8, 1388.6), (9.4, 1390.2), (10.2, 1391.6), (9.6, 1393.2), (8, 1395.4)], (7, 1396.4)])
        for i in range(-2, 3): r = 36*i; rr = math.radians(r); q = math.cos(rr); bloemblad(g, k+6.3*math.sin(rr), 1232.2, 8, 3.4*q+.8, 9*math.sin(rr), 2.2, 4.6+5.2*q, .8, N); bloemblad(g, k+6.6*math.sin(rr), 1352.4, 13, 3.2*q+.7, 3*math.sin(rr), 1.2, 4.6+6.2*q, 1.6, N); bloemblad(g, k+7*math.sin(rr), 1383.6, 12, 3.4*q+.7, -5*math.sin(rr), 1.4, 4.4+6.6*q, 1.6, N)
        [bol(g, k+s*7.2, 1226.2, 1.9, 1.9, 1.9, 0, 1.8, 7.4, 0, N) for s in (1, -1)]; bol(g, k, 1225.8, 1.7, 1.7, 1.7, 0, 1.4, 11.6, 0, N)
        doos(g, k-7, k+7, -12, 0, 1408.4, 'r12.4+.1', N); blok_41(g, (k-7, 1396, k+7, 1408.4), 12.2, 10); kopvlakken(g, (k-4.4, 1398.4, k+4.4, 1405.6), (k-1, 1402), (k+1, 1402), 12.2, 1.4); g.vlak((k-6.6, 1408.2, k+6.6, 1450.4), 11.4, 12, N, [(k-3.6, 1411.4, k+3.6, 1447.4)]); rand_(g, (k-3.6, 1411.4, k+3.6, 1447.4), [(0, 0), (0, .4), (.6, .7), (1.2, -.8), (1.4, -.8)], 11.4, 1, N, 4); g.vlak((k-2.6, 1412.4, k+2.6, 1446.4), 10.6, 4)
        doos(g, k-6.6, k+6.6, -11.4, 4, 1456.4, 'r2+3.4 p3.2-2.8 r.8+0', N); blok_41(g, (k-9.4, 1456, k+9.4, 1474.6), 13.6, 14)


@blad(B_41, 'Glasdeuren en binnenpuien', (18, 5), 1562)
def _(b, H):
    g = Gevel(b, H); [f(g) for f in (paneel_a, paneel_b, paneel_c, paneel_d, paneel_e, paneel_f, paneel_g, paneel_h, paneel_i, paneel_k, paneel_l, paneel_m, paneel_n, paneel_o, paneel_p, paneel_q, fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7)]
