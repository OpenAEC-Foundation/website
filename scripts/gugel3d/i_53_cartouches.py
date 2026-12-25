"""Gugel, plaat V.18: cartouches."""
from i_52_afsluithekken import *

B_53 = '086L'; KNOP_ = 16


def stuk(g, v, d, u, mat=N): plaatje(g, v, d, u, mat)


def rol(g, A, B, r, u, kop=.8, P=None, groef=(), mat=N):
    """Een rol met het hart van A naar B op diepte u. P = [(straal, plaats van 0 bij A tot 1 bij B), ...] geeft ringen en insnoeringen."""
    (x0, y0), (x1, y1) = A, B; l = math.hypot(x1-x0, y1-y0); c, s = (x1-x0)/l, (y0-y1)/l; P = [(q, t*l) for q, t in P] if P else [(r, 0), (r, l)]; (ra, a), *_ , (rb, b) = P
    w = [(0, a), (max(ra-kop, .1), a), (ra-kop*.3, a+kop*.3), (ra, a+kop), *P[1:-1], (rb, b-kop), (rb-kop*.3, b-kop*.3), (max(rb-kop, .1), b), (0, b)]
    g.b.d.append({'g': [[mat, 6, 0, round(-u, 2), [round(v, 2) for q in w for v in q], *groef]], 'm': [round(s, 5), 0, round(c, 5), round(x0, 2), 0, 1, 0, 0, round(-c, 5), 0, round(s, 5), round(g.H-y0, 2)]})


def ligrol(g, x0, x1, y, r, u, mat=N): rol(g, (x0, y), (x1, y), r, u, .5, mat=mat)


def om_(*P, n=5):
    """Een omtrek met rondingen: tussen twee hoekpunten (x, y, 1) loopt de lijn vloeiend door de overige punten."""
    k = next((i for i, p in enumerate(P) if len(p) > 2), None)
    if k is None: return Polygon(vloei([*P, P[0]], n)).buffer(0)
    P = [*P[k:], *P[:k+1]]; uit, stuk_ = [], [P[0][:2]]
    for p in P[1:]:
        stuk_.append(p[:2])
        if len(p) > 2: uit += (vloei(stuk_, n) if len(stuk_) > 2 else stuk_)[:-1]; stuk_ = [p[:2]]
    return Polygon(uit).buffer(0)


def draai_(g, cx, cy, hoek, doe):
    """Teken iets en draai het `hoek` graden met de klok mee om (cx, cy)."""
    w = Bouw(); w.X = 9e3; doe(Gevel(w, g.H)); a = math.radians(hoek); c, s = math.cos(a), math.sin(a); z = g.H-cy
    g.b.d.append({'g': w.d, 'm': [round(c, 5), 0, round(s, 5), round(cx-c*cx-s*z, 2), 0, 1, 0, 0, round(-s, 5), 0, round(c, 5), round(z+s*cx-c*z, 2)]})


def staarol(g, x, y0, y1, r, u, kop=1.2, mat=N):
    """Een staande rol met iets afgeronde einden."""
    gedraaid(g, x, u, [(r-kop, y0), [(r-kop*.4, y0+kop*.2), (r, y0+kop)], (r, y1-kop), [(r-kop*.2, y1-kop*.4), (r-kop, y1)]], mat=mat)


def sym(p, c):
    """Een vorm samen met zijn spiegelbeeld om de as x = c."""
    v = p if hasattr(p, 'area') else Polygon(p).buffer(0); return unary_union([v, schaal(v, -1, 1, origin=(c, 0))]).buffer(.02)


def om_as(g, c, doe):
    """Teken de linker helft en zet dezelfde helft gespiegeld aan de andere kant van de as x = c."""
    w = Bouw(); w.X = 9e3; doe(Gevel(w, g.H)); g.b.d += w.d; g.b.d.append({'g': json.loads(json.dumps(w.d)), 'm': [-1, 0, 0, round(2*c, 1), 0, 1, 0, 0, 0, 0, 1, 0]})


def buig(g, v, U, einden, d=4., staand=0, op=0., mat=N, stap=1.3):
    """Een plaat bandwerk met het voorvlak op U die aan de einden omkrult. einden = [(begin, eind, uitsprong), ...]: vanaf `begin` buigt de plaat tot het voorvlak bij `eind` op die uitsprong ligt, langs x of met `staand` langs y."""
    snij = lambda a, b: v.intersection(box(-9e3, a, 9e3, b) if staand else box(a, -9e3, b, 9e3)); lo, hi = -9e3, 9e3; heel = []
    vlak_ = lambda q, u: [plaatje(g, s, d, u+op-d/2, mat) for e in delen(q) for s in (stukken_(e) if e.interiors else [e])]
    for a, b, u in einden:
        s = 1 if b > a else -1; lo, hi = (max(lo, a), hi) if s < 0 else (lo, min(hi, a)); n = max(3, round(abs(b-a)/stap)); G = [a+(b-a)*i/n for i in range(n)]+[b+s*99]; i0 = len(g.b.d)
        for p, q in zip(G, G[1:]): vlak_(snij(*sorted((round(p, 2), round(q, 2)))), U)
        heel.append({'g': g.b.d[i0:], 'w': [round(g.H-a if staand else a, 2), round((b-a)**2/-2/(u-U), 3), 2 if staand else 1]}); del g.b.d[i0:]
    i0 = len(g.b.d); vlak_(snij(lo, hi), U); g.b.d[i0:] = [{'g': [*g.b.d[i0:], *heel], 'n': 1}]


def plaat(g, v, U, d=4., mat=N):
    """Een vlakke plaat bandwerk met het voorvlak op U."""
    glad(g, lambda: [plaatje(g, s, d, U-d/2, mat) for e in delen(v if hasattr(v, 'area') else Polygon(v).buffer(0)) for s in (stukken_(e) if e.interiors else [e])])


def beide_(c, *E):
    """De omgekrulde einden links, met hun spiegelbeeld rechts."""
    return [*E, *((2*c-a, 2*c-b, u) for a, b, u in E)]


def rug_(g, P, dik, u0, u1, hart=None, mat=N):
    """Een band op zijn kant: van voren zie je de dikte, hij is u0 tot u1 diep. `hart` = (x, y, r) vult het oog van de krul."""
    P = vloei(P, 3); v = LineString(P).buffer(dik/2, cap_style=2, join_style=1).union(Point(P[-1]).buffer(dik*.72, quad_segs=6)); glad(g, lambda: [plaatje(g, s, u1-u0, (u0+u1)/2, mat) for e in delen(v) for s in (stukken_(e) if e.interiors else [e])])
    if hart: x, y, r = hart; plaatje(g, Point(x, y).buffer(r, quad_segs=10), 2, u0+1, mat)


def bord(g, v, U, b=6., op=1.6, diep=2.4, veld_=.6):
    """Een verdiept schrijfbord met een geprofileerde lijst; v is de buitenrand van de lijst."""
    rand_(g, v, [(0, -.6), (0, op*.6), (b*.18, op), (b*.42, op), (b*.6, op*.3), (b*.72, -diep*.35), (b*.8, -diep*.35), (b, -diep)], U, 1); g.vlak(box(*v).buffer(-b+.5, join_style=2), U-diep, 3)


def waaier(g, x, y, R, a0, a1, n, u, b=1., op=4., cel=.42):
    """Een schelp van n ribben vanuit (x, y), tussen de hoeken a0 en a1; R(t) geeft de lengte langs de rand."""
    k = Klei((x-R(.5)-3, y-R(.5)-3, x+R(.5)+3, y+R(.5)+3), cel)
    for i in range(n):
        t = (i+.5)/n; a = math.radians(a0+(a1-a0)*t); l = R(t); w = l*math.radians(abs(a1-a0))/n*1.12*b; q = lambda f, s=0: (x+l*f*math.cos(a)-s*math.sin(a), y-l*f*math.sin(a)-s*math.cos(a))
        k.vorm(Polygon([q(.06, .4), q(.5, w*.27), q(.86, w*.47), q(.96, w*.36), q(1, 0), q(.96, -w*.36), q(.86, -w*.47), q(.5, -w*.27), q(.06, -.4)]), op, w*.42, .8, .8)
    for i in range(n+1): a = math.radians(a0+(a1-a0)*i/n); l = R(i/n); k.groef([(x+l*.2*math.cos(a), y-l*.2*math.sin(a)), (x+l*math.cos(a), y-l*math.sin(a))], l*.05, 1.4, .8, 0)
    k.klaar(g, u, N, .4, None, 1, 6, 1)


def fig_8(g):
    """Stadhuis te Parijs: een bord met omgekrulde uiteinden en aan beide kanten een schelp."""
    c, U = 194.4, 4; w = Point(c, 793).buffer(20.8, quad_segs=20).union(sym([(100, 773), (106.6, 779), (119, 785.4), (131, 788), (143.6, 788.8), (143.6, 793), (c, 793), (c, 858), (143.6, 858), (143.6, 863.6), (124, 864), (110, 868.4), (101, 876.6), (100, 876.6), (100, 845), (104, 840), (113.4, 835.4), (113.4, 813), (104, 808.4), (100, 803)], c))
    oog = Point(c, 793).buffer(10.4, quad_segs=14).intersection(box(0, 0, 999, 793)); gat = box(121.6, 803.8, 2*c-121.6, 844.8)
    buig(g, w.difference(gat).difference(oog), U, beide_(c, (117, 100, 25))); bord(g, (117.4, 799, 2*c-117.4, 849.6), U, 6.4)
    rand_(g, oog, [(0, -.6), (0, .9), (1.2, .9), (2, -.4)], U, 0); g.vlak(oog, U-2.6, 2); k = Klei((c-8, 784, c+8, 793), .4); k.bol(c, 793, 6, 7, 3.4); k.klaar(g, U-2.8, N, .3)
    om_as(g, c, lambda g: (stuk(g, box(92, 773, 100.6, 804), 11, 20), stuk(g, box(92, 844, 100.6, 873), 11, 20), stuk(g, Polygon([(92, 873), (100.6, 873), (100.6, 876.8)]), 11, 20), waaier(g, 113, 824, lambda t: 50.4-14*abs(2*t-1)**2.4, 122, 238, 9, .4, 1, 5)))


def fig_9(g):
    """Een bord met zwaluwstaarten opzij, kwasten eronder en twee kleine rollen erboven."""
    c, U = 193, 4; f = lambda *P: P
    w = sym([(132.6, 925), (155, 925), (161, 922.6), (164, 918), (170, 917), (186, 918), (c, 918), (c, 1004), (189, 1001), (185, 994.6), (178, 990), (170, 984.6), (163, 981.6), (158, 981), (158, 984.6), (132.6, 984.6)], c); gat = box(145, 937, 2*c-145, 970)
    arm = unary_union([Polygon([(134, 941), (127, 938.6), (121.6, 932.6), (118.4, 924.4), (112, 924.4), (112, 940.6), (119, 946), (127, 949.6), (134, 950.6)]).buffer(0), Polygon([(134, 964.6), (127, 966), (121, 972), (118.4, 986), (112, 986), (112, 966), (118, 960.6), (126, 956.6), (134, 955.6)]).buffer(0)])
    buig(g, w.union(sym(arm, c)).buffer(.02).difference(gat), U, beide_(c, (130, 112, 17))); bord(g, (140, 931.6, 2*c-140, 975), U, 6)

    def helft_(g):
        # de armen waaieren uit en krullen naar voren; ertussen ligt een derde band
        stuk(g, box(111.6, 924.4, 118, 941), 5, 14.6); stuk(g, box(111.6, 966, 118, 986), 5, 14.6)
        buig(g, Polygon([(134, 950.4), (122, 949), (111, 944.4), (107, 944.4), (107, 961.6), (111, 961.6), (122, 957), (134, 955.8)]).buffer(0), 0, [(126, 107, 10)], 3.4); stuk(g, box(106.6, 944.6, 111, 961.4), 4, 8.4)
        plaat(g, box(132.8, 984, 163, 987.4), U-.6, 3)
        for x in (138.4, 148, 157.6): g.zet(N, 6, round(x, 1), round(-U+1.6, 1), [0, round(g.H-994.4, 2), 3.6, round(g.H-994.4, 2), 1.6, round(g.H-986.6, 2), 0, round(g.H-986.6, 2)])
        # de rol op de bovenrand, met zijn krul naar het midden
        rug_(g, vloei([(187, 920), (183.4, 913.6), (179, 908.4)], 5)+rol_(173.4, 912.6, 6.4, -1, 55, 1.3), 1.9, U-2, U+7, (173.4, 912.6, 5)); ligrol(g, 150, 171, 913.4, 4.8, U+3.4); bol(g, 150, 913.4, 1.6, 4.8, hoog=4.8, uit=U-1.4)
    om_as(g, c, helft_)
    rand_(g, Polygon([(166, 984), (181, 989.6), (188, 997), (c, 1000.4), (2*c-188, 997), (2*c-181, 989.6), (2*c-166, 984)]), [(0, -.4), (0, .8), (1.2, .8), (1.8, -.4)], U, 1)
    lintje(g, [(c, 900.6), (c, 926)], 7.4, U+1.4); lintje(g, [(c, 995), (c+.4, 1002), (c-1, 1010)], 6.6, U+1.4); g.vlak((c-6, 924, c+6, 927), U+2.4, 0)


def lintje(g, P, b, u):
    """Het eind van een hangend lint, met een plooi in het midden."""
    k = Klei((min(x for x, _ in P)-b, min(y for _, y in P), max(x for x, _ in P)+b, max(y for _, y in P)), .4); k.vorm(LineString(P).buffer(b/2, cap_style=2), 2, 1.2, .6, .6); [k.groef([(x+s*b*.18, y) for x, y in P], 1.4, 1.2, .5, 0) for s in (1, -1)]; k.klaar(g, u, N, .3, None, 1, 6)


def fig_10(g):
    """Stadhuis te Parijs: een bord op twee voeten, de zijkanten als opkrullend papier en bovenop een grote dubbele krul."""
    c, U = 193, 4; w = sym([(95, 1046), (100, 1050.4), (107, 1055), (116, 1057.8), (128, 1058.6), (c, 1058.6), (c, 1129.4), (112.4, 1129.4), (112.4, 1103.4), (103, 1100.6), (95, 1093.6)], c); gat = box(132, 1077, 2*c-132, 1111.6); ruitje = sym(box(104, 1073, 112, 1087), c)
    S = beide_(c, (117, 95, 24)); buig(g, w.difference(gat).difference(ruitje), U, S); rand = w.difference(w.buffer(-6.4, join_style=2)); buig(g, rand.difference(box(150, 1040, 2*c-150, 1080)), U, S, 2.4, 0, 1.4)
    bord(g, (126.4, 1071.4, 2*c-126.4, 1117.4), U, 6.4)

    def helft_(g):
        stuk(g, box(87, 1046, 95.6, 1086), 10, 19.6); stuk(g, Polygon([(87, 1086), (95.6, 1086), (95.6, 1094)]), 10, 19.6)
        buig(g, Polygon([(150, 1121), (149.6, 1127), (146, 1134), (138, 1141.4), (165, 1141.4), (170, 1135), (173, 1127), (174, 1121)]).buffer(0), 5.6, [(1124, 1141.4, 17)], 4, 1); stuk(g, box(128, 1141, 170, 1148), 9, 13.6)
        # de grote krul
        rug_(g, vloei([(146.6, 1062), (148.4, 1052), (152.6, 1044.6), (158.6, 1040)], 5)+rol_(163.6, 1053.6, 14.4, 1, 112, 1.45), 5.2, U-3, U+15, (163.6, 1053.6, 12))
    om_as(g, c, helft_); stuk(g, box(161, 1034.6, 2*c-161, 1041.4), 18, U+6); plaat(g, sym([(147, 1059), (152, 1046), (162, 1038), (c, 1038), (c, 1068), (165, 1068), (156, 1064)], c), U+1.4, 4)
    lintje(g, [(c+.6, 1019), (c, 1035)], 10, U+4); [lintje(g, [(c+x, 1129), (c+x*1.1, 1139), (c+x*1.5-1, 1150)], 4.6, U) for x in (-3.6, 3)]


def fig_12(g):
    """Stadhuis te Parijs: een bord tussen twee uitlopende banden, met rolwerk boven en onder."""
    c, U = 906, 4; plaat(g, box(824, 797, 988, 859.6).difference(box(839, 812, 973, 845)), U); bord(g, (833.4, 806.6, 2*c-833.4, 850.6), U, 7)

    def helft_(g):
        v = Polygon([(825, 816.6), (816, 816), (804, 812.6), (795, 808.4), (792, 806.6), (792, 849), (796, 846.6), (806, 842), (816, 838.8), (825, 838)]).buffer(0); buig(g, v.difference(Point(809.8, 828).buffer(3.4)), 3, [(822, 792, 14)], 3.6); g.knop(809.8, 828, 4.6, [(0, -.4), (0, 1), (1.4, 1), (1.6, -.6)], 4)
        for y, s in ((797, 1), (859.6, -1)):
            P = lambda *q: [(x, y-s*h) for x, h in q]; rug_(g, vloei(P((857, -1), (864, 6), (872, 10.6), (879, 11.4)), 5)+rol_(880.4, y-s*2.4, 9, s, s*92, 1.35), 2.6, U-2, U+9, (880.4, y-s*2.4, 7))
            plaat(g, Polygon(P((858, -1), (865, 5.4), (873, 10), (880, 11), (892, 13), (897, 10.4), (906.1, 9.6), (906.1, -11), (886, -11), (876, -1))).buffer(0), U+.6, 3.4)
    om_as(g, c, helft_)
    for y, s in ((797, 1), (859.6, -1)):
        for x0, x1, r in ((889, 899, 9), (898.4, 913.6, 7), (913, 923, 9)): ligrol(g, x0, x1, y-s*1.6, r, U+3.4)


def ovaal(x, y, a, b, n=20): return schaal(Point(x, y).buffer(1, quad_segs=n), a, b, origin=(x, y))


def klei_(g, vak, u, maak, cel=.45, glad_=.4, steil=6):
    k = Klei(vak, cel); maak(k); k.klaar(g, u, N, glad_, None, 1, steil, 1)


def om_klei(k, c, doe):
    """Hetzelfde werk links en gespiegeld rechts in een veld klei."""
    [doe(lambda *P, s=s: [(c+s*(x-c), y) for x, y in P], s) for s in (1, -1)]


def fig_3(g):
    """Zeventiende eeuw: een bol ovaal schild met een schuine balk, in een lijst die rondom is opgerold."""
    c, U = 191.2, 5; w = sym(om_((c, 347, 1), (163, 347, 1), (160, 354), (152, 361, 1), (151, 380), (150, 404), (153, 420), (157.6, 430, 1), (162, 432.4), (164, 437, 1), (167, 434.4), (171, 434.6, 1), (175, 442), (176.6, 451), (174, 463.6, 1), (180, 463.8), (185, 461), (188, 456.8), (c, 455.4, 1)), c); gat = ovaal(c, 394.4, 25, 38)
    plaat(g, w.difference(gat), U, 5); rand_(g, ovaal(c, 394.4, 28.4, 41.6), [(0, -.6), (0, 1.6), (1, 2.4), (2.2, 1.6), (2.8, .4), (4, .4), (4.6, -2.6)], U, 1)
    # het schild zelf, met de schuine balk
    k = Klei((165, 355, 218, 434), .42); k.vorm(ovaal(c, 394.4, 25, 38), 9, 24, 1.4); r = lambda x, y, X, Y: LineString([(x, y), (X, Y)]); h = k.h.copy(); m = k.masker(Polygon([(196.4, 352), (210, 356), (184.6, 436), (171, 432)]).intersection(ovaal(c, 394.4, 24.4, 37.4))) > 0; k.h = np.where(m, h+1.5, h)
    for P in ([(196.4, 352), (171, 432)], [(210, 356), (184.6, 436)]): D, _ = k.langs(P); k.h = np.where((D < 1.1) & (h > 2), h+2.4, k.h)
    k.klaar(g, -2, N, .35, None, 5, 8, 1)

    def helft_(g):
        # bovenaan twee grote krullen, opzij twee rollen onder elkaar, onderaan een kleine voet
        rug_(g, vloei([(160.4, 354), (162, 345), (164, 336.6), (168, 330)], 5)+[(x, 339+(y-339)*1.28) for x, y in rol_(172.4, 339, 9.4, 1, 100, 1.35)], 2.8, U-3, U+10, (172.4, 339, 8)); ligrol(g, 180.6, 187.4, 339, 8.4, U+1); ligrol(g, 187, c+.02, 337.4, 11.4, U+1)
        staarol(g, 143.4, 377.6, 399, 8.2, U+1.6); rug_(g, vloei([(154, 366.4), (149, 364.4), (144.6, 363.8)], 5)+rol_(144.4, 372.4, 8.6, -1, 92, 1.4), 2.6, U-2, U+11, (144.4, 372.4, 7))
        zet_om(g, [1, 0, -.2, .2*(g.H-410), 0, 1, 0, 0, 0, 0, 1, 0], lambda g: staarol(g, 146.4, 400, 424, 7, U+1)); schijf(g, 145.4, 411.6, [(2.8, 0), (2.6, 1.4), (1.6, 2.2), (0, 2.6)], U+7.6); rug_(g, rol_(151.4, 426.4, 7.2, -1, 180, 1.3), 2.2, U-2, U+10, (151.4, 426.4, 6))
        rug_(g, vloei([(177.4, 445), (178.4, 453), (176.6, 460), (171.4, 463)], 5)+rol_(170, 456.4, 6.6, 1, 260, 1.3), 2.2, U-3, U+7, (170, 456.4, 5.6))
    om_as(g, c, helft_); schijf(g, c+.6, 446, [(3.6, 0), (3.2, 1.6), (2, 2.8), (0, 3.4)], U)


def fig_13(g):
    """Zeventiende eeuw: een leren schild met een dwarsbalk, de rand rondom omgekruld."""
    c, U = 904.8, 5
    w = sym(om_((c, 1021, 1), (884, 1021, 1), (866, 1025), (854, 1030, 1), (849, 1040), (851.6, 1050), (850, 1061), (846.4, 1067, 1), (848, 1077, 1), (851, 1086), (858, 1095), (866, 1101, 1), (872, 1103), (878, 1109), (880.6, 1118), (880, 1127, 1), (886, 1133), (889, 1141, 1), (c, 1141, 1)), c); S = [(870, 846, 0), (2*c-870, 2*c-846, 0)]
    buig(g, w, U, S, 4); [buig(g, box(848, y0, 2*c-848, y1).intersection(w), U+2, [(870, 846, 2), (2*c-870, 2*c-846, 2)], 3) for y0, y1 in ((1054, 1058.6), (1073.8, 1078.4))]; buig(g, box(848, 1058, 2*c-848, 1074).intersection(w), U+1, [(870, 846, 1), (2*c-870, 2*c-846, 1)], 2)

    def helft_(g):
        # bovenaan de lus met zijn krul, en de rol ertussen
        rug_(g, vloei([(866, 1020.6), (871, 1025), (877.6, 1023.6), (879.4, 1016), (879, 1003), (880.8, 995), (885.6, 992.2), (890, 995.6), (892, 1004), (890.6, 1013), (887, 1016.6), (884, 1012), (883.8, 1004), (886, 1000.4)], 5), 2.4, U-3, U+11); plaat(g, om_((881, 1022, 1), (880.6, 1002), (886, 993), (891, 997), (892.6, 1006), (891, 1022, 1)), U+3, 4)
        # het omgeslagen oor
        rol(g, (846.6, 1018.4), (872, 1011), 8.4, U+1.4, 1.4, [(7.4, 0), (8, .1), (8.6, .3), (7.8, .62), (7.2, .8), (5.4, 1)]); rug_(g, vloei([(873.6, 1006.4), (866, 1007), (860.6, 1010.4), (856, 1009.4)], 5), 2, U+4, U+11.4); rug_(g, rol_(853.4, 1012.6, 4.6, -1, 60, 1.2), 1.7, U+3, U+11.6); plaat(g, om_((847, 1018, 1), (872, 1014, 1), (872, 1025, 1), (858, 1027.4), (852, 1031, 1)), U-1, 4)
        # drie rollen naast elkaar en de ingekeepte rand eronder
        rol(g, (832.6, 1030.4), (852, 1034.6), 5, U+1, 1.4, [(5, 0), (5.2, .4), (2.4, 1)]); rol(g, (831, 1039), (846.4, 1042.6), 5.4, U, 1.4, [(5.4, 0), (5.2, .5), (3, 1)]); rol(g, (832.6, 1048.4), (842.6, 1048), 4.2, U-1, 1.4, [(4, 0), (4.2, .4), (2.6, 1)])
        rug_(g, vloei([(843, 1039.4), (849.6, 1044.6), (851.6, 1053), (848.4, 1061), (841, 1066.4)], 6), 2.6, U-3, U+6); staarol(g, 838.4, 1062.6, 1083, 8, U-1.4, 1.6); [plaat(g, LineString([(838, y), (849, y+3)]).buffer(.9), U+3, 3) for y in (1070, 1074)]
        # de slip met zijn dubbele krul
        plaat(g, om_((852.4, 1078, 1), (844, 1085), (838, 1094), (837.4, 1104), (843, 1114), (850, 1124), (858, 1131), (866, 1133), (871, 1129), (871.6, 1122), (867.6, 1114), (868, 1107), (864.4, 1101, 1), (856, 1093), (851, 1085)), U+1.4, 5); rug_(g, vloei([(852.6, 1076.4), (844, 1084.6), (837.6, 1094), (837, 1104), (843, 1115), (850, 1125), (858, 1131.6), (866, 1133.4), (871.4, 1129)], 5), 2.4, U-1, U+7)
        rug_(g, rol_(842.6, 1092.6, 4.6, 1, 200, 1.1)[::-1]+vloei([(847, 1091), (851.6, 1094.6)], 3)+rol_(846.8, 1099, 6.6, 1, 40, 1.3), 1.9, U+1, U+9); schijf(g, 855.6, 1117.6, [(3, 0), (2.7, 1.4), (1.7, 2.2), (0, 2.6)], U+1.4); rug_(g, vloei([(866, 1111), (862.6, 1116), (865, 1121), (862, 1127)], 5), 1.8, U, U+4.4)
        rug_(g, vloei([(864, 1105.6), (869, 1103), (875, 1105.4), (879.4, 1111), (881, 1119), (880.4, 1127), (886, 1132), (889.4, 1141)], 5), 2.4, U-3, U+4)
        rug_(g, rol_(893.4, 1137.4, 5, -1, 120, 1.3), 1.9, U, U+7.4, (893.4, 1137.4, 4.2))
    om_as(g, c, helft_); g.vlak((886, 1008, 2*c-886, 1026), U-3, 3); rol(g, (889, 1005), (2*c-889, 1005), 12.6, U-1, 1, [(12.6, 0), (12.6, .28), (9.6, .38), (9.6, .62), (12.6, .72), (12.6, 1)]); rol(g, (896, 1137.6), (2*c-896, 1137.6), 6.4, U+1, .6); [rug_(g, vloei([(c+x, 1131), (c+x+1.6, 1135), (c+x-1, 1140)], 5), 1.4, U+3, U+8.4) for x in (-4, 3)]


def fig_4(g):
    """Zestiende of zeventiende eeuw: een staand ovaal in rolwerk, met een festoen van bladen en vruchten."""
    c, U = 906.8, 5; hol = ovaal(874.4, 341.4, 10.6, 11).union(Polygon([(874, 341), (858, 332), (858, 345)]))
    w = sym([(c, 317), (890, 317), (882, 319), (874, 322.4), (869.4, 329), (868.6, 336.6), (880, 335.6), (887, 344), (884, 354), (858, 356), (858, 362), (848, 372), (852, 376.4), (852, 385.6), (859, 388), (863.6, 394), (863.6, 401), (859, 405.6), (853.4, 407.6), (853.4, 415), (847, 419), (844.4, 427), (847, 435), (854, 439.4), (861, 441), (868, 451), (878, 460.6), (888, 467), (899, 470), (c, 471)], c).difference(sym(hol, c)); gat = ovaal(c, 402.6, 34, 46)
    plaat(g, w.difference(gat), U, 5); rand_(g, ovaal(c, 402.6, 37.6, 50), [(0, -.6), (0, 1.2), (1.2, 2), (2.6, 2), (3.6, .6), (4.4, -2.6)], U, 1); g.vlak(gat.buffer(.4), U-3, 3)
    sik = lambda a, b: Polygon([(c+a*math.cos(t), 402.6+(a+12)*math.sin(t)) for t in (math.radians(v) for v in range(14, 72, 3))]+[(c+b*math.cos(t), 402.6+(b+12)*math.sin(t)) for t in (math.radians(v) for v in range(71, 13, -3))]); plaat(g, sym(sik(49, 42), c), U+1.6, 2)

    def helft_(g):
        plaat(g, Polygon([(859, 366), (868, 366), (873.6, 371), (869.6, 384.6), (860, 380.6)]), U+1.6, 2)
        rug_(g, [(874.4+12.4*math.cos(math.radians(a)), 341.4-12.8*math.sin(math.radians(a))) for a in range(48, -205, -7)], 2.6, U-2, U+4)
        staarol(g, 848.4, 325, 360, 9.4, U+3, 3); rug_(g, vloei([(858, 368), (850, 369), (843, 364), (840, 356)], 5)+rol_(848.4, 355, 8.4, 1, 190, 1.2), 2.6, U-2, U+14)
        [bol(g, 848.4, y, 9, 2, hoog=9, uit=U+4) for y in (333, 341)]
        rug_(g, vloei([(882, 318), (884, 310), (888, 303.6)], 5)+rol_(894, 309.6, 8, 1, 120, 1.35), 2.6, U-2, U+9, (894, 309.6, 7))
    om_as(g, c, helft_); ligrol(g, 901, 2*c-901, 308.4, 8.4, U); plaat(g, sym([(884, 318), (888, 304), (894, 300), (c, 300), (c, 318)], c), U-1, 4)
    g.knop(c, 336.4, 9.4, [(0, -.6), (0, 1.4), (1.2, 2.2), (2.6, 2.2), (3.6, .8), (4.4, .8), (5.4, 3), (7.4, 4.2), (9.4, 4.6)], U)

    def loof(k):
        def half(P, s):
            S = lambda Q, b, h, e=None: k.streng(vloei(P(*Q), 6), b, h, .8, e); L = lambda x, y, a, l, b, h=6: k.blad(vloei(P((x, y), (x+l*.55*math.sin(math.radians(a+8)), y-l*.55*math.cos(math.radians(a+8))), (x+l*math.sin(math.radians(a)), y-l*math.cos(math.radians(a)))), 5), b, h, .8, 1.2, .42, .4, 3)
            S([(856, 424), (857, 436), (859, 447), (866, 460), (878, 471), (892, 478), (c, 479)], 5, 6)
            for x, y, a, l, b in ((857, 440, 200, 13, 7), (858, 442, 150, 14, 7), (858, 452, 235, 12, 7), (862, 456, 190, 16, 8), (861, 452, 130, 13, 7), (866, 464, 215, 13, 8), (870, 466, 175, 17, 9), (868, 462, 110, 13, 7), (876, 472, 200, 15, 8), (880, 474, 160, 14, 8), (884, 476, 70, 13, 7), (888, 478, 190, 12, 7)): L(x, y, a, l, b)
            for x, y, r in ((870.4, 473.6, 5.4), (863.4, 465.6, 3.8), (879, 467.4, 4), (893.4, 476, 4.6)): k.bol(*P((x, y))[0], r, r, 9.4); k.bult(*P((x, y))[0], 1.6, 1.6, -2)
            S([(899, 478), (893, 471), (888, 474), (889.6, 481), (896, 482), (897.4, 476.6)], 2.8, 9)
            for y, a, l in ((489, 118, 10), (494, 128, 13), (501, 122, 13), (507, 132, 11), (512, 160, 9)): L(c-1, y, 360-a, l, 6, 7)
        om_klei(k, c, half); S = lambda Q, b, h, e=None: k.streng(vloei(Q, 6), b, h, .8, e); k.vorm(sym([(c, 455), (902.6, 456), (902.6, 470), (896, 480), (892, 488), (898, 492), (c, 493)], c), 8, 4, 1.4); [S([(c+x, 458), (c+x*1.6, 474), (c+x*2.6, 490)], 2.4, 10, 1.6) for x in (-2.4, 0, 2.4)]; S([(c, 490), (c, 519)], 6, 8, 2)
    klei_(g, (838, 420, 976, 523), U-1, loof, .45, .4)


def fig_5(g):
    """Zestiende of zeventiende eeuw: een ring in opengewerkt bandwerk, met een leeuwenmasker boven en een masker onder."""
    c, m, U = 192.9, 630.4, 4; gat = ovaal(c, m, 57.4, 49.6)
    plaat(g, ovaal(c, m, 69, 64).difference(gat), U); rand_(g, ovaal(c, m, 60.6, 52.8), [(0, -.4), (0, 1.2), (1, 2), (2.2, 2), (3.2, -.4)], U, 1)

    def helft_(g):
        S = lambda P, d, a, b, *r: rug_(g, vloei(P, 5), d, a, b, *r)
        # de vleugel die bovenaan naar voren krult
        buig(g, om_((146, 540, 1), (164, 540, 1), (174, 542), (183.4, 546, 1), (183.4, 572, 1), (166, 574), (157, 575, 1), (152.4, 569), (150, 561), (151, 555), (156.6, 553.6, 1), (156.6, 558), (160, 562.6), (166, 563.4, 1), (166.6, 561, 1), (170.4, 561, 1), (170, 555), (166, 547.6), (156, 541.6), (146, 541, 1)), U, [(556, 540, U+11)], 3.6, 1)
        plaatje(g, Polygon([(145.4, 536.4), (164.6, 536.4), (164.6, 541.2), (145.4, 541.2)]), 9, U+8.4, N); buig(g, om_((164.6, 536.6, 1), (174, 539), (183.8, 543.4, 1), (183.4, 547.2, 1), (174, 543.4), (164.6, 541.2, 1)), U+3, [(184, 164, U+12)], 5)
        # het rozetje op de schouder met zijn krul
        plaat(g, unary_union([Point(136.8+7*math.cos(a), 569+7*math.sin(a)).buffer(3.4) for a in (math.radians(20+90*i+d) for i in range(4) for d in (-17, 17))]+[Point(136.8, 569).buffer(7)]).intersection(Point(136.8, 569).buffer(10.6)), U+2, 3); schijf(g, 136.8, 569.4, [(2.6, 0), (2.4, 1.2), (1.4, 1.9), (0, 2.2)], U+2); [schijf(g, 136.8+6.8*math.cos(a), 569+6.8*math.sin(a), [(1.3, 0), (1, .8), (0, 1)], U+2) for a in (math.radians(20+90*i) for i in range(4))]
        plaat(g, om_((157, 575.6, 1), (146, 579), (137, 583), (130, 592), (127.6, 603, 1), (134, 604, 1), (147, 586), (158, 580, 1)), U, 4); S([(128.6, 601.4), (129.6, 592), (133.6, 584), (139, 580)], 2.6, U-2, U+6); rug_(g, rol_(139.8, 585.4, 5.8, 1, 100, 1.3), 2, U-2, U+6.4, (139.8, 585.4, 4.8)); S([(143, 580), (150, 578), (157.4, 574.6)], 2.2, U, U+4)
        # de hoge rol, met de band die eromheen slaat
        staarol(g, 100.4, 566, 634, 8.2, U+1, 3); rug_(g, rol_(104.6, 583, 5, -1, 60, 1.2), 1.9, U+5, U+11, (104.6, 583, 4)); S([(108, 590.6), (109, 599), (112, 607), (119.4, 611.4)], 2.2, U-2, U+4); plaat(g, om_((108, 591, 1), (109, 600), (113, 607), (119.6, 611, 1), (119.6, 597, 1), (126, 597, 1), (126, 603, 1), (124.6, 616, 1), (108, 616, 1)), U-1, 3); S([(108.6, 613.4), (101, 610.8)], 2.4, U+5, U+12)
        rug_(g, rol_(101.8, 616.4, 6, 1, 95, 1.2), 2.2, U+4, U+12, (101.8, 616.4, 5)); S([(95.8, 616.4), (95.6, 627), (97.6, 637), (102.8, 647)], 2.4, U+2, U+11)
        # de gesp opzij
        plaat(g, om_((94, 617, 1), (92.4, 620.6, 1), (87.4, 623), (85, 630), (87, 636.6), (90.6, 639.4, 1), (91.4, 644.6, 1), (103, 647.6, 1), (108, 645.4), (114, 646, 1), (126, 643, 1), (126, 617, 1)), U-1, 3); schijf(g, 92, 629.6, [(3, 0), (2.6, 1.4), (1.6, 2), (0, 2.4)], U-1)
        q = om_((108.4, 616.6, 1), (133, 616.6, 1), (133, 622, 1), (131, 626), (134.6, 630.4), (131, 635), (133, 638, 1), (133, 643.6, 1), (108.4, 643.6, 1)); oog = om_((112, 621, 1), (130, 621, 1), (126, 626), (124.4, 630), (126, 635), (130, 639.4, 1), (112, 639.4, 1), (116, 634), (117.4, 630), (116, 625))
        plaat(g, q.difference(oog), U+4, 3); g.vlak(oog, U-.2, 1); schijf(g, 110.8, 629.8, [(3.4, 0), (3, 1.4), (1.8, 2.2), (0, 2.6)], U+4)
        # daaronder: een haak, een hangende rol en een ruit aan twee riemen
        S([(107, 645.4), (114, 646.4), (118.8, 651), (120, 661.4)], 2.4, U-2, U+5); plaat(g, om_((108, 646, 1), (118, 650), (121, 662, 1), (112, 663.6), (106, 668), (105, 674, 1), (116, 672, 1), (122, 676), (125.6, 682, 1), (125.6, 696, 1), (138, 696, 1), (139, 676, 1), (130, 665), (124.6, 646, 1)), U-.6, 3)
        S([(121, 661.4), (112, 663), (106.4, 668)], 2.2, U-2, U+5); staarol(g, 110, 670, 690.6, 5.9, U+.6, 2.6); rug_(g, rol_(111, 672, 6, -1, 120, 1.3), 2, U+2, U+9, (111, 672, 5)); g.vlak((131, 684, 135, 694), U-.4, 3, KNOP_); [plaat(g, box(x, 683, x+2, 697), U+.6, 2) for x in (126, 128.8, 135, 137.4)]
        plaat(g, om_((126.4, 697, 1), (137.4, 697, 1), (136, 701), (138.8, 706.6), (136, 711), (131.8, 716, 1), (127.4, 711), (123.6, 706.6), (127.4, 701)), U+1, 4); schijf(g, 131.8, 707, [(3, 0), (2.7, 1.3), (1.6, 2.2), (0, 2.5)], U+1)
        [schijf(g, x, y, [(r, 0), (r*.88, r*.45), (r*.5, r*.75), (0, r*.85)], U) for x, y, r in ((148.4, 674.4, 3.4), (144.4, 668, 1.6), (155, 677.4, 1.6), (142, 679.8, 1.6))]
        plaat(g, om_((139, 681, 1), (143, 687), (150, 690.6), (156, 697), (164, 700.6), (175, 699.6, 1), (170, 696), (163, 692), (158, 686), (150, 682.4), (142, 678, 1)), U+1.4, 3); schijf(g, 159, 692.6, [(1.7, 0), (1.4, .8), (0, 1.2)], U+1.4)
        rol(g, (148.6, 706.2), (172, 706.2), 5.8, U+1, 2.6); rug_(g, vloei([(182, 704), (180, 708.6), (176, 711.6)], 4)+rol_(173, 704.6, 6.4, 1, 290, 1.4), 2, U+2, U+9, (173, 704.6, 5.4))
    om_as(g, c, helft_)
    # het klaverblad bovenop
    v = unary_union([Point(c+x, y).buffer(r, quad_segs=10) for x, y, r in ((-8.6, 531.4, 6), (8.6, 531.4, 6), (0, 525.4, 7.6))]+[box(c-6.4, 526, c+6.4, 543)]); gaten = unary_union([Point(c+x, y).buffer(1.9) for x, y in ((-8.8, 531.4), (8.8, 531.4), (0, 526))]); plaat(g, v.difference(gaten), U+3, 4); rug_(g, [(c-4.6*math.cos(a), 541.6-6*math.sin(a)) for a in (math.pi*i/14 for i in range(15))], 2, U+3, U+5); g.vlak((c-10.4, 542.8, c+10.4, 547.2), U+7, 6); g.vlak((c-13, 546, c+13, 551), U, 4)
    g.vlak((c-19.4, 550, c+19.4, 578), U+1.4, 4); g.vlak((c-19.4, 550, c+19.4, 552.6), U+3, 2); leeuwenkop(g, c, 566, .5, U+1, cel=.42)
    om_as(g, c, lambda g: rug_(g, vloei([(177, 571), (173.4, 575), (176, 578), (181, 576.6)], 5), 2, U+1, U+4))
    # het masker onderaan op zijn blok
    kop(g, c, 687, 17, U+1, 'krul', baard=.34, vrouw=0); g.vlak((c-7.6, 690, c+7.6, 704), U+.4, 4); plaat(g, om_((c-13.4, 696.6, 1), (c+13.4, 696.6, 1), (c+7.4, 701, 1), (c-7.4, 701, 1)), U+2, 4); plaat(g, Polygon([(183, 702.6), (2*c-183, 702.6), (2*c-183+4, 716), (179, 716)]), U+5, 7); g.vlak((183.6, 702.4, 2*c-183.6, 705.4), U+6.6, 0); schijf(g, c, 710.6, [(3, 0), (2.7, 1.4), (1.6, 2.2), (0, 2.6)], U+5)


def fig_7(g):
    """Zestiende of zeventiende eeuw: een ronde lijst met vier rozetten en op elke as een bekroning tussen twee krullen."""
    c, m, U = 905.2, 630, 3; o = lambda r: Point(c, m).buffer(r, quad_segs=28)
    plaat(g, o(59).difference(o(48.6)), U-1.4, 3); rand_(g, o(52.4), [(0, -1.6), (0, 1.4), (1, 2.2), (2, 2.2), (3, .6), (3.8, -.6)], U, 1); g.lijst(list(o(59).exterior.coords)[:-1], [(0, -1.6), (0, .8), (1, 1.4), (2, 1.4), (2.4, -1.6)], U, 1)
    for a in range(45, 360, 90):
        x, y = c+62*math.cos(math.radians(a)), m+61.6*math.sin(math.radians(a)); s, z = (1 if x > c else -1), (1 if y > m else -1)
        plaat(g, unary_union([box(x-6.2, y-6.2, x+6.2, y+6.2), *(Point(x+p, y+q).buffer(2.8) for p, q in ((-6, -4), (-6, 4), (6, -4), (6, 4), (-4, -6), (4, -6), (-4, 6), (4, 6)))]), U+1.6, 5); schijf(g, x, y, [(3.6, 0), (3.6, .8), (2.8, .9), (2.4, 1.9), (1.4, 2.7), (0, 3)], U+1.6)
        for d in (-26, 26): w = o(57.6).difference(o(53)).intersection(Polygon([(c, m), *[(c+90*math.cos(math.radians(a+d+e)), m+90*math.sin(math.radians(a+d+e))) for e in (-9, -4, 0, 4, 9)]])); g.vlak(w, U-.6, 0)

    def kroon(g, lang=1., spits=0):
        top = lambda y: 560-(560-y)*lang; v = om_((c-10.6, 561, 1), (c-10, 553.6, 1), (c-7.6, top(550), 1), (c-5, top(543)), (c-2.6, top(537)), (c, top(533.6)), (c+2.6, top(537)), (c+5, top(543)), (c+7.6, top(550), 1), (c+10, 553.6, 1), (c+10.6, 561, 1)); hol = Polygon([(c, 553), (c+4.6, 557.4), (c, 564), (c-4.6, 557.4)]).intersection(box(0, 0, 9e3, 560.8)); plaat(g, v.difference(hol), U+.6, 3.4)
        g.vlak([(c-10, 560.4), (c+10, 560.4), (c+6, 577), (c-6, 577)], U+2, 4); schijf(g, c, 574.4, [(2.6, 0), (2.3, 1.1), (1.4, 1.8), (0, 2)], U+2); schijf(g, c, top(541), [(1.5, 0), (1.2, .8), (0, 1.2)], U+.6)
        def h(g): plaat(g, om_((880, 574, 1), (880.6, 566), (886, 560.6), (895.4, 560.4, 1), (898.4, 568), (898, 577, 1)), U+.6, 4); rug_(g, vloei([(880.4, 575), (880.6, 567), (885, 561.4), (890.6, 560.4)], 5)+rol_(891, 567.2, 6.8, 1, 92, 1.4), 2.1, U, U+6, (891, 567.2, 5.8)); g.vlak([(c-5.6, 566), (c-1.6, 566), (c-3.4, 575), (c-6.4, 575)], U+2.8, 0)
        om_as(g, c, h)
    kroon(g); [draai_(g, c, m, a, lambda g: kroon(g, 1.1)) for a in (90, -90)]

    plaat(g, sym(om_((c, 678, 1), (c, 698, 1), (890, 697.6), (879, 696), (869.6, 689.6, 1), (878, 691), (884, 686), (889, 679.6, 1)), c), U+.6, 4); plaat(g, sym(om_((c, 696, 1), (c-4.4, 696, 1), (c-4.4, 702), (893, 700.4), (888, 700), (886.6, 704.4), (890, 708), (896, 707.4), (c-3.4, 711, 1), (c-6, 712), (c-9, 715.6), (c-5.6, 719), (c-3.4, 724), (c, 727.4, 1)), c), U+.5, 3.4)
    onder = lambda g: (rug_(g, vloei([(869.6, 689.6), (878, 695.6), (890, 697.4), (c, 697.4)], 5), 1.8, U, U+4.4), rug_(g, vloei([(878, 681), (884, 684)], 4)+rol_(889.6, 687.4, 5.8, 1, 150, 1.3), 2, U, U+6, (889.6, 687.4, 5)), rug_(g, rol_(891.4, 703.6, 3.9, -1, 80, 1.2), 1.5, U, U+3.6))
    om_as(g, c, onder); g.vlak((c-5.4, 678, c+5.4, 688), U+2.4, 5); [schijf(g, c, y, [(2.6, 0), (2.3, 1.2), (1.4, 1.9), (0, 2.2)], U+u) for y, u in ((683.6, 2.4), (699.4, .6), (715.6, .6))]


def loofklei(k, P, b, top, n=7, l=9., kant=(1, -1), a0=52, vol=.62, begin=0.):
    """Een tak met spitse, ingesneden bladen aan beide kanten langs een lijn."""
    P = vloei(P, 6); k.streng(P, b*.26, top*.8, .5); m = len(P)
    for i in range(n):
        t = begin+(1-begin)*(i+.6)/n; j = min(m-2, int(t*(m-1))); (x, y), (x1, y1) = P[j], P[j+1]; r = math.atan2(y1-y, x1-x); q = l*(1-.3*abs(2*t-1))
        for s in kant: a = r+s*math.radians(a0); k.blad(vloei([(x, y), (x+q*.55*math.cos(a-s*.16), y+q*.55*math.sin(a-s*.16)), (x+q*math.cos(a+s*.1), y+q*math.sin(a+s*.1))], 5), q*vol, top, .6, 1.1, .45, .42, 3)


def fig_2(g):
    """Duitse renaissance, eenvoudig: een lang schrijfbord met uitwaaierende einden, een schelp boven en een masker tussen slingers onder."""
    c, U = 548.6, 5; bord_ = box(391, 312.8, 2*c-391, 340); veld_ = unary_union([bord_, *(ovaal(x, 326.4, 7.6, 9.4) for x in (391, 2*c-391))])
    h = om_((c, 303, 1), (522, 303, 1), (522, 299, 1), (503, 299, 1), (503, 303, 1), (492, 303.4), (478, 299.6), (462, 294), (450, 291.6, 1), (450, 306, 1), (384, 306, 1), (383, 311.6, 1), (372, 310), (358, 303), (348, 294), (344, 283, 1), (338, 283, 1), (338, 309, 1), (345, 311), (352, 318), (360.4, 321, 1), (360.4, 333, 1), (352, 335), (345, 342), (338, 345.4, 1), (338, 371, 1), (344, 371, 1), (348, 360), (358, 350.6), (372, 344.6), (383, 343, 1), (384, 348, 1), (450, 348, 1), (450, 359.6, 1), (460, 359), (474, 354), (490, 349.6), (510, 348.6, 1), (510, 354.4, 1), (c, 354.4, 1))
    gat = sym(Polygon([(364.6, 319.6), (379, 322.6), (379, 330.6), (364.6, 333.8)]), c); buig(g, sym(h, c).difference(veld_).difference(gat), U, beide_(c, (366, 338, U+17)), 4, stap=2)
    rand_(g, veld_.buffer(2.4, quad_segs=3).buffer(-.8, quad_segs=3).simplify(.05), [(0, -.6), (0, 1.2), (1, 2), (2, 2), (2.8, .4), (3.6, -2.6)], U, 1); g.vlak(veld_.buffer(-1), U-2.8, 3)

    def helft_(g):
        plaatje(g, box(337.4, 282.4, 344.4, 309), 7, U+14.6, N); plaatje(g, box(337.4, 345.4, 344.4, 371.4), 7, U+14.6, N); [rug_(g, vloei([(337.6, y), (346, y+s*2.4), (353, y+s*8), (361, y+s*11.6)], 5), 2, U-1, U+4) for y, s in ((309.6, 1), (344.6, -1))]
        # de kleine krullen, de liggende rollen en de banden die daaruit komen
        for y, s in ((304.6, -1), (347.6, 1)):
            Y = lambda v: y+s*v; rug_(g, rol_(386, Y(5), 5.6, s, -s*70, 1.3)[::-1]+vloei([(388, Y(-.6)), (397, Y(1.4)), (409, Y(1))], 4), 2.2, U-1, U+6, (386, Y(5), 4.6))
            rol(g, (408, Y(4.4)), (448, Y(5.4)), 8, U+1.6, 1.6, [(5.8, 0), (6.6, .08), (5.4, .3), (6, .6), (8.4, .84), (8.4, 1)]); rug_(g, rol_(449, Y(5.4), 8, -s, s*60, 1.2)[::-1]+vloei([(455, Y(11.4)), (466, Y(9.6)), (478, Y(4.4)), (490, Y(1.4)), (497, Y(1.4))], 5), 2.4, U-1, U+10, (449, Y(5.4), 7))
        # de helft van de bekroning
        g.vlak((497, 294.6, 503, 304), U+2, 6); g.vlak((522, 290, 535, 304), U-1, 3); plaat(g, om_((507, 291, 1), (510, 283), (517, 275), (528, 270.6), (541, 273, 1), (541, 291, 1)), U+3, 5); rug_(g, vloei([(506.6, 291.6), (510, 283), (517, 275), (526, 271)], 5)+rol_(527.4, 279.4, 8.4, 1, 88, 1.35), 2.4, U, U+15, (527.4, 279.4, 7)); rol(g, (533, 280), (546, 281), 9.6, U+3, .8, [(9.6, 0), (8.6, .6), (6.4, 1)])
        S = lambda P, d, a, b, *r: rug_(g, vloei(P, 5), d, a, b, *r); S([(535, 303), (540.6, 302.6), (541.4, 296), (c-1, 294.4)], 2, U-1, U+3)
        # onderaan: de grote krul naast het masker en het lint met de slinger
        S([(510.6, 354.6), (519, 357), (526.4, 364), (527.4, 374), (524, 381)], 2.4, U-3, U+5); rug_(g, rol_(518, 374.6, 9, 1, -40, 1.5), 2.6, U-2, U+9, (518, 374.6, 7.6)); rol(g, (524, 374.6), (541, 374), 8, U-1, .8, [(8, 0), (6.8, .5), (7.6, 1)])
        S([(492, 356.4), (498, 352.6), (504.6, 356), (504, 363), (500.6, 369), (504, 376), (512, 375)], 2.4, U-3, U+3); S([(447, 357.6), (451.6, 364), (452, 370), (446, 373.4), (439, 370.6), (433, 371), (430, 375.6), (434, 379)], 2, U-3, U+2)
        def loof(k):
            loofklei(k, [(452, 361), (462, 372), (476, 379), (490, 379), (503, 373)], 7, 5.6, 8, 11); loofklei(k, [(463, 366), (474, 369), (488, 366)], 6, 7, 4, 9); [k.bol(x, y, q, q, 8.4) for x, y, q in ((471, 374, 3.6), (479, 371, 3.4), (484, 377, 3.8), (476.4, 380, 3))]; k.streng(vloei([(486, 384), (491, 391), (494, 388)], 5), 2.2, 4, .6)
        klei_(g, (448, 356, 508, 396), U-3, loof, .42, .4)
        # de waaier van bladwerk aan het uiteinde
        def palmet(k):
            m = (326.4, 326.4); f = lambda x, y, s: (x, 326.4+s*y); k.vorm(om_((338, 304, 1), (330, 303.6), (318, 306), (308, 312), (303, 320), (302, 326.4), (303, 333), (308, 341), (318, 347), (330, 349), (338, 348.6, 1)), 2.4, 3, .8)
            for s in (1, -1):
                k.streng([f(x, y, s) for x, y in vloei([(337, 14.6), (333, 21), (326, 21.4)], 5)], 3, 5, 1); k.streng(vloei([f(*q, s) for q in ((331, 1), (325, 8.4), (319, 12.6), (311.4, 13), (306.6, 8), (308.6, 2.8), (313.4, 3.4), (313.6, 7.4), (310.6, 8))], 6), 2.8, 5.6, 1.4); k.streng(vloei([f(*q, s) for q in ((321, .6), (314.6, 1), (306, 1.6))], 4), 2.2, 5, 1)
                [k.bol(*f(329.6-24.6*math.sin(math.radians(a)), 23.4*math.cos(math.radians(a)), s), 2.3, 2.3, 4.6) for a in range(10, 82, 12)]
            k.streng([(306, 326.4), (286, 326.4)], 2.6, 4.6, 1); [k.blad([(299, 326.4), (299-1.4*s*0+x, 326.4+s*y)], 5.4, 5, .8, .8, .5) for s in (1, -1) for x, y in ((0, 9), (-4.4, 6))]; k.blad([(293, 326.4), (281.6, 326.4)], 6.6, 5.4, .8, .8, .5)
        klei_(g, (279, 299, 341, 354), U-4, palmet, .42, .36); g.vlak(om_((338, 312, 1), (338, 341, 1), (361, 333, 1), (361, 320, 1)), U-3, 3)
    om_as(g, c, helft_)
    waaier(g, c, 271.4, lambda t: 16.8+13.4*math.sin(math.pi*t)**1.3, 176, 4, 9, U+1, 1, 6); g.vlak((c-10, 268, c+10, 296), U, 4); rol(g, (c-8, 277), (c+8, 277), 3.4, U+5, .8); g.vlak([(c-17.6, 348), (c+17.6, 348), (c+10, 355), (c-10, 355)], U+2, 6)
    leeuwenkop(g, c, 367, .5, U, cel=.42); g.vlak(om_((c-10, 354, 1), (c+10, 354, 1), (c+12, 366), (c+8, 381), (c, 385), (c-8, 381), (c-12, 366)), U-2, 3)


def bokkenkop(g, x, y, u, s=1.):
    """Een bokkenkop van voren, met lange snuit, oren en gekrulde hoorns."""
    k = Klei((x-20*s, y-30*s, x+20*s, y+22*s), .36); P = lambda *q: [(x+a*s, y+b*s) for a, b in q]
    k.bol(*P((0, -4))[0], 9.4*s, 11*s, 7*s); k.streng(P((0, -8), (0, 6), (0, 15)), 11*s, 8.6*s, 1, 8*s); k.bol(*P((0, 15))[0], 5*s, 4.4*s, 9*s)
    for z in (1, -1):
        k.blad(vloei(P((z*7, -6), (z*12, -3), (z*15, 4)), 5), 5.4*s, 5*s, .8, 1.2); k.streng(vloei(P((z*4, -11), (z*6, -18), (z*12, -22), (z*17, -19)), 6), 4.6*s, 7*s, .8, 1.6*s); k.bol(*P((z*5.4, -5.4))[0], 3*s, 2*s, 9*s); k.bult(*P((z*5, -3))[0], 2*s, 1.4*s, -2.6*s); k.bol(*P((z*5, -3))[0], 1*s, 1*s, 7.4*s); k.groef(P((z*2, 14), (z*4, 16.6)), 1.3*s, 2.4*s)
    k.groef(P((-3.4, 18), (0, 16.8), (3.4, 18)), 1.2*s, 2*s); k.groef(P((0, 11.6), (0, 16.6)), .9*s, 1.6*s); k.streng(vloei(P((0, 18), (1, 21), (0, 21.6)), 4), 4*s, 5*s, .8, 1*s); k.klaar(g, u, N, .34, None, 1, 6, 1)


def fig_6(g):
    """Vredeman de Vries, Antwerpen 1555: een spiegel in rolwerk met koppen van een leeuw, twee bokken en een vrouw."""
    c, U = 549, 5; boog = lambda y, d, s: [(c+27.6*math.cos(a)*-1, y+s*d*math.sin(a)) for a in (math.pi*i/20 for i in range(11))]
    P = [*boog(565.5, 19.6, -1)[::-1], (451.2, 565.5), (451.2, 607), (420, 629), (451.2, 651), (451.2, 691.4), *boog(691.4, 14.6, 1)]; gat = Polygon([*P, *[(2*c-x, y) for x, y in P[-2:0:-1]]])
    w = om_((c, 512, 1), (537, 512.6), (531, 516), (526.4, 523), (523, 529.8, 1), (519, 529.8, 1), (519, 536.4, 1), (503.3, 536.4, 1), (503.3, 530, 1), (499, 527, 1), (476.7, 527, 1), (476.7, 533.3, 1), (473, 534, 1), (463.6, 541.7, 1), (445.2, 541.7, 1), (445.2, 537.4, 1), (439.8, 536.4), (434.6, 532), (429, 533.3), (425.2, 531, 1), (416.4, 537, 1), (420.7, 541.7), (419, 548.8), (424.3, 554.8, 1), (424.8, 560.2, 1), (428.3, 560.2, 1), (428.3, 589.3, 1), (427, 597), (420, 602.6), (414.8, 599.6, 1), (406.4, 600.7, 1), (405.2, 608), (399.4, 612), (395, 606), (390, 602, 1), (389, 622, 1), (367, 622, 1), (367, 638.6, 1), (389, 638.6, 1), (392, 656, 1), (398, 652), (403, 650), (407, 654.6), (411, 652), (415.6, 651.2), (421.6, 655), (423, 663.4, 1), (428, 663.8, 1), (428, 696.4, 1), (420.7, 697.2), (414.8, 704), (412.4, 713), (416, 722, 1), (443.3, 722, 1), (443.3, 716.7, 1), (448.1, 711.2, 1), (482.6, 711.2, 1), (482.6, 716.7, 1), (487.4, 717.4, 1), (487.4, 722.6, 1), (499.3, 722.6, 1), (499.3, 716.7, 1), (504, 716.7, 1), (504, 711.2, 1), (512.4, 714.3), (520.7, 723.8), (526, 728), (537, 733, 1), (c, 733, 1))
    plaat(g, sym(w, c).difference(gat), U, 5); rand_(g, gat.buffer(1.8, join_style=2).simplify(.12), [(0, -.6), (0, 1.4), (1.2, 2), (2.4, 2), (3, .4), (5.6, -2.4), (5.6, -5)], U, 1)
    for x, y, q in ((434.6, 546, 4), (437, 602, 2.6), (438.4, 656, 2.6), (436.6, 704.4, 4), (494, 707, 4), (525.6, 535.6, 2.2)): [schijf(g, X, y, [(q, 0), (q*.88, q*.44), (q*.5, q*.74), (0, q*.84)], U) for X in (x, 2*c-x)]
    [roosje(g, X, 546.4, 6.8, 6, U-.4) for X in (486.4, 2*c-486.4)]

    def rolblok(g):
        """De grote geribde rol met zijn slakkenhuis, en de band naar het zijstuk."""
        g.b.d.append([N, 6, 370.8, round(-U+2, 2), [round(v, 2) for y, q in ((581, 0), (581, 19.6), (559.4, 19.6), (558, 18.8)) for v in (q, g.H-y)]]); g.b.d.append([N, 6, 370.8, round(-U+2, 2), [0, g.H-558, 18.8, g.H-558, 18.8, g.H-546, 0, g.H-546], 34, 1.1]); g.b.d.append([N, 6, 370.8, round(-U+2, 2), [round(v, 2) for y, q in ((546, 0), (546, 18.8), (545, 19.8), (541.6, 19.8), (539.4, 18.6), (538, 15), (537.6, 0)) for v in (q, g.H-y)]])
        rug_(g, vloei([(375.6, 609.6), (366, 605.6), (357, 597), (352.4, 587)], 5)+rol_(371, 580.4, 18.8, 1, 190, 2.1), 3, U+13, U+23, (371, 580.4, 17)); plaat(g, om_((353.4, 601.6, 1), (360, 608), (371.4, 615.6, 1), (376.4, 615.6, 1), (376.4, 604, 1), (366, 601), (355, 592, 1)), U+13, 4)
        rug_(g, vloei([(389.6, 588), (394, 591), (399, 590.4)], 4), 2.2, U+10, U+17)

    def helft_(g):
        S = lambda P, d, a, b, *r: rug_(g, vloei(P, 5), d, a, b, *r)
        rolblok(g); g.b.d.append((lambda q: {'g': q.d, 'm': [1, 0, 0, 1.8, 0, 1, 0, 0, 0, 0, -1, round(2*g.H-1252.4, 2)]})((lambda q: (setattr(q, 'X', 9e3), rolblok(Gevel(q, g.H)), q)[2])(Bouw())))
        # het zijstuk
        v = om_((353, 601, 1), (345, 601, 1), (337, 600), (328.6, 604.6), (322.6, 612), (322, 617.4), (325.6, 620.6, 1), (321, 624.6), (316.4, 630, 1), (321, 635.6), (325.6, 639, 1), (321.8, 643), (323, 650), (329, 656.6), (337, 660), (345, 659.4, 1), (353, 659.4, 1)); plaat(g, v, U+9, 5); g.vlak((345, 601, 353, 659.4), U+12, 3); g.knop(336.8, 630.4, 5.6, [(0, -.4), (0, 1.4), (1.4, 1.8), (2.4, .4), (2.6, -.4)], U+9)
        for Y in (lambda y: y, lambda y: 1260.6-y): S([(349.4, Y(620)), (342, Y(619)), (335, Y(613.6)), (334.4, Y(606)), (339.4, Y(602.4)), (343, Y(606)), (340, Y(609.6))], 2, U+8, U+13)
        g.vlak((367, 622, 370.6, 638.6), U+2.6, 3); schijf(g, 380, 630.4, [(2.4, 0), (2, 1), (1.2, 1.7), (0, 2)], U); bokkenkop(g, 401, 630.6, U+1, .92)
        S([(381, 603.4), (389, 602.6), (394, 607), (396, 613)], 2.4, U-2, U+5); S([(382.6, 657), (388, 655.4), (392.4, 651), (394, 647)], 2.4, U-2, U+5); S([(382.6, 658), (390, 663), (397.6, 660), (402, 652)], 2.4, U-2, U+5)
        # de kleine rol met zijn band naar de tweetand
        rol(g, (406, 583.6), (424, 578), 7, U+1, 1.6, [(6.6, 0), (7, .2), (6.4, .5), (7.2, .8), (6, 1)]); rug_(g, vloei([(393, 591.4), (398.6, 590.6)], 3)+rol_(405, 585.4, 6.6, 1, 200, 1.4), 2.2, U+3, U+11, (405, 585.4, 5.4)); plaat(g, box(415, 556, 420, 574), U-1, 4)
        A = om_((394.6, 522, 1), (407.6, 511.6, 1), (412.8, 517.6, 1), (412.4, 529.8, 1), (420, 523.4, 1), (421, 535), (420.7, 542, 1), (420, 549), (425, 556, 1), (418.4, 559), (405, 550), (397, 537)); buig(g, A, U-1, [(546, 512, U+15)], 4.6, 1); stuk(g, Polygon([(394.6, 522), (407.6, 511.6), (412.8, 517.6), (399.6, 526.8)]), 7, U+13)
        V = om_((417.6, 502.6, 1), (431.6, 493.4, 1), (435.8, 499.4, 1), (432, 508), (432, 520), (437, 533, 1), (429, 534, 1), (425, 531, 1), (420.6, 533, 1), (421.4, 520), (418, 510)); buig(g, V, U+1, [(532, 494, U+17)], 4.6, 1); stuk(g, Polygon([(417.6, 502.6), (431.6, 493.4), (435.8, 499.4), (421.6, 508)]), 7, U+15)
        # de krullen op de bovenrand
        plaat(g, om_((445.2, 536.4, 1), (448, 530), (454, 526.8), (460, 529), (463.4, 535, 1), (463.6, 542, 1), (445.2, 542, 1)), U+1.4, 3); rug_(g, vloei([(474.6, 534), (476, 527), (474, 520.6)], 4)+rol_(466.8, 525.8, 7.4, -1, 40, 1.4), 2.4, U-1, U+7, (466.8, 525.8, 6)); S([(466, 518.4), (476, 516), (484, 515)], 2.2, U-1, U+5); S([(490, 515.4), (496, 519.4), (498, 526.6)], 2.2, U-1, U+5)
        plaat(g, Point(486.6, 512.4).buffer(9.4).union(box(482.8, 516, 490.4, 528)), U+3, 4); schijf(g, 486.8, 512, [(2.4, 0), (2, 1.1), (1.2, 1.7), (0, 2)], U+3)
        # de rollende band naar de bekroning
        plaat(g, om_((499.3, 528, 1), (516.7, 528, 1), (513, 511), (507, 502), (498, 495.7, 1), (491, 499, 1), (497, 505), (500, 516)), U+1, 4); rol(g, (487, 492), (505, 484), 9, U+4, 2, [(8.6, 0), (9, .25), (7.6, .5), (8.4, .8), (7.6, 1)])
        rug_(g, vloei([(533, 505), (532, 494), (528, 482), (520, 473.4), (512, 471)], 5)+rol_(511, 479.8, 8.6, -1, 85, 1.45), 2.6, U+1, U+14, (511, 479.8, 7.4)); S([(500, 476.6), (505, 472.6), (512, 470.6)], 2.4, U+1, U+12); plaat(g, Polygon([(507.6, 487.4), (515.6, 484.4), (521.4, 494.6), (516, 497.6)]), U+3, 4); [plaat(g, LineString([(509.6+q, 487+q*-.4), (515+q, 496.6-q*.4)]).buffer(.8, cap_style=2), U+4.4, 2) for q in (.6, 4)]
        # onderaan: de bladkrul op de hoek, twee voluten met hun band, het lipje en de grote voluut
        plaat(g, om_((410, 722.6, 1), (415, 727), (421, 727.6), (427, 721), (432, 713.6, 1), (437.6, 718), (440.4, 727), (437, 734), (431.4, 737.6, 1), (431.4, 746), (425.4, 752.6), (419.4, 747), (419, 737, 1), (413, 734), (410.4, 728)), U+3, 4); schijf(g, 425.4, 731.4, [(2.4, 0), (2, 1.1), (1.2, 1.7), (0, 2)], U+3); S([(410, 722.8), (416, 727), (423, 725.4), (429, 718)], 2.2, U+1, U+8)
        rug_(g, vloei([(450, 711.4), (442, 716), (438.4, 723.6)], 4)+rol_(445.4, 728.8, 7.4, -1, 160, 1.3), 2.4, U-1, U+7, (445.4, 728.8, 6)); plaat(g, Polygon([(448, 711.2), (483, 711.2), (483, 723.4), (463, 723.4), (463, 718.8), (448, 718.8)]), U+1, 4)
        rug_(g, vloei([(463.4, 723.6), (468, 726), (470, 732)], 4)+rol_(479.4, 729.8, 9.4, -1, 200, 1.45), 2.6, U-1, U+8, (479.4, 729.8, 7.8)); plaat(g, om_((486, 740, 1), (490, 746), (494, 749.4, 1), (499, 745), (500.6, 736, 1), (489, 734, 1)), U-1, 4); schijf(g, 494.4, 742, [(1.8, 0), (1.4, .8), (0, 1.2)], U-1)
        rug_(g, vloei([(487, 723), (499, 722.8), (507, 726), (508.4, 734), (504, 744)], 5)+rol_(521.6, 751.4, 14.6, -1, 170, 1.6), 3, U, U+13, (521.6, 751.4, 12)); S([(520, 766), (530, 766.6), (541, 766)], 2.6, U, U+10)
        # de ossenhoorns van de vrouwenkop
        klei_(g, (518, 704, 546, 742), U, lambda k: [k.streng(vloei(q, 6), 4.4, 7, 1, 1.4) for q in ([(541, 722), (533, 720), (526, 714), (523.6, 706.6)], [(541, 715), (536, 709), (541, 706)], [(542, 736), (535, 733.6), (533, 727)])], .4)
    om_as(g, c, helft_)
    # de bekroning: een spreidende kap met omgeslagen randen en een halve maan
    kap = sym(om_((c, 456.6, 1), (497, 456.6, 1), (512, 461), (524, 468.6), (530.4, 479), (532.6, 489, 1), (532.6, 503, 1), (533, 516, 1), (541, 516, 1), (542, 503, 1), (545, 510), (c, 512.6, 1)), c); buig(g, kap, U+1, [(492, 456, U+17)], 4, 1); [g.vlak(q, U+17.4, -9) for q in ((497, 447.8, 531.4, 457.8), (2*c-531.4, 447.8, 2*c-497, 457.8))]
    rug_(g, vloei([(530.6, 450), (536, 455), (c, 458.6), (2*c-536, 455), (2*c-530.6, 450)], 5), 5.4, U+9, U+16.6); plaat(g, sym(om_((c, 456, 1), (c, 442.4, 1), (545, 440.8), (543.4, 434, 1), (538, 432), (531, 435), (526, 442.6, 1), (533, 441.6), (538.6, 446), (540, 455, 1)), c), U+11, 5)
    buig(g, box(539.8, 467.6, 2*c-539.8, 503), U+3.6, [(492, 467, U+16)], 3.4, 1); g.vlak((539.6, 467.4, 2*c-539.6, 472), U+16.4, -10); schijf(g, c, 495, [(3.4, 0), (3, 1.4), (1.8, 2.2), (0, 2.6)], U+3.6)
    leeuwenkop(g, c, 527, .36, U+1, cel=.38); g.vlak((517.4, 736, 2*c-517.4, 742.4), U+2, 5); plaat(g, sym(om_((c, 740, 1), (539, 740, 1), (542, 747, 1), (536, 757), (534, 766, 1), (c, 766, 1)), c), U+1, 4); kop(g, c, 725.4, 21, U+2, 'golf')
    plaat(g, sym(om_((c, 756, 1), (540, 756, 1), (541, 768), (538, 777), (531, 783), (523.4, 784, 1), (524, 789.6), (531, 794), (539, 793, 1), (541.6, 799.6), (c, 804, 1)), c), U+3, 5); g.knop(c, 783.4, 7, [(0, -.4), (0, 1.4), (1.6, 2), (2.8, .4), (3, -.4)], U+3); schijf(g, c, 752.6, [(2.4, 0), (2, 1.1), (1.2, 1.7), (0, 2)], U+1); schijf(g, c, 760.6, [(4.4, 0), (4, 1.6), (2.4, 2.8), (0, 3.2)], U+3)


def om_ligt(g, y, doe):
    """Teken de bovenste helft en zet dezelfde helft gespiegeld onder de liggende as y."""
    w = Bouw(); w.X = 9e3; doe(Gevel(w, g.H)); g.b.d += w.d; g.b.d.append({'g': json.loads(json.dumps(w.d)), 'm': [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, -1, round(2*(g.H-y), 2)]})


def ym(P, y): return [*P, *[(p[0], 2*y-p[1], *p[2:]) for p in P[::-1]]]


def koker(g, x0, x1, y, r, u, P, hoek=0., gat=5., groef=None, mat=N):
    """Een opgerolde band als liggende koker van x0 tot x1, open aan het linkereind en met `hoek` graden dat eind naar voren gedraaid. P = [(straal, plaats 0..1), ...]; `groef` = (plaats, plaats, straal) is een geribde ring."""
    a = math.radians(hoek); c, s = math.cos(a), math.sin(a); l = (x1-x0-2*r*s)/c; m = [0, round(-s, 5), round(c, 5), round(x0+r*s, 2), 0, round(c, 5), round(s, 5), round(-u-l*s/2, 2), -1, 0, 0, round(g.H-y, 2)]
    w = [(0, 7), (r-gat, 7), (r-gat, .5), (r-gat+.5, 0), (r-.6, 0), (r, .6), *[(q, t*l) for q, t in P], (P[-1][0]-.7, l), (0, l)]
    g.b.d.append({'g': [[mat, 6, 0, 0, [round(v, 2) for q in w for v in q]], *([[mat, 6, 0, 0, [0, round(groef[0]*l, 2), groef[2], round(groef[0]*l, 2), groef[2], round(groef[1]*l, 2), 0, round(groef[1]*l, 2)], 22, .8]] if groef else [])], 'm': m})


def getrapt(g, v, U, trap=((0, 0), (1.2, 1.2)), d=3.):
    """Een plaat bandwerk met een smalle verhoogde binnenplaat: trap = [(inspringing, hoogte), ...]."""
    for i, (a, h) in enumerate(trap): plaat(g, v.buffer(-a, join_style=2) if a else v, U+h, d if not i else h-trap[i-1][1]+.6)


def randje(g, v, U, a=.8, b=2.4, op=1.4, mat=N):
    """Een opstaand bandje langs de rand van een gebogen plaat, `a` tot `b` mm naar binnen."""
    plaat(g, v.buffer(-a, join_style=2).difference(v.buffer(-b, join_style=2)).buffer(.01), U+op, op+.8, mat)


def sikkel(g, x, y, R, r1, dy, a0, a1, U, d=5., rand=1.6):
    """Een sikkel: het stuk van de cirkel (R) buiten een tweede cirkel (r1) die dy langs de as is verschoven; a0 is de richting van de as."""
    a = math.radians(a0); v = Point(x, y).buffer(R, quad_segs=24).difference(Point(x-dy*math.cos(a), y+dy*math.sin(a)).buffer(r1, quad_segs=24)); plaat(g, v, U, d); rand and plaat(g, v.buffer(-rand).buffer(.01), U+1, 1.6)
    return v


def veren(k, P, tip, b, top, basis=0, stap=.45):
    """Een rij veren vanaf een lijn P naar de punten van de lijn `tip`."""
    A, B = LineString(P), LineString(tip); n = max(3, round(max(A.length, B.length)/b))
    for i in range(n): t = (i+.5)/n; p, q = A.interpolate(t, True), B.interpolate(t, True); k.blad([(p.x, p.y), ((p.x+q.x)/2, (p.y+q.y)/2), (q.x, q.y)], b*1.35, top*(1-.012*i), basis, .5, stap)


def fig_15(g):
    """Vulling naar Prof. A. Kirbacher, Salzburg: rolwerk om een gevleugeld kinderkopje."""
    c, m, U = 796.5, 1345.2, 1; B = box(561, 1224.4, 1031.6, 1466); g.vlak(B, 0, 4)
    f = [(c, 1256, 1), (781.6, 1256, 1), (778, 1249), (772.8, 1243.6, 1), (772.8, 1235.4, 1), (589, 1235.4, 1), (589, 1240, 1), (584, 1247.6), (576.6, 1252, 1), (571.6, 1252, 1), (571.6, 1325.4, 1), (578.4, 1325.4, 1), (582, 1331), (589, 1336, 1), (600, 1336, 1)]
    veld_ = sym(om_(*ym(f, m)), c); rand_(g, B, [(0, 0), (0, 5), (1, 6), (2.6, 6)], 0, 1); plaat(g, B.buffer(-2, join_style=2).difference(veld_), 5, 5.4); rand_(g, veld_.buffer(3, join_style=2), [(0, 4.6), (0, 6.2), (1.2, 6.8), (2, 6), (3, 3), (3, 0)], 0, 1)
    [schijf(g, *p, [(2.6, 0), (2.2, 1.1), (1.2, 1.7), (0, 2)], 5) for p in ((576, m), (2*c-576, m))]
    # het onderste bandwerk, een lange plaat die boven en onder om de middenplaat ligt
    b = [(c, 1262), (757.7, 1262), (757.7, 1273.5), (652, 1273.5), (652, 1270.8), (635.8, 1270.8), (635.8, 1281), (628, 1281), (628, 1293.6), (662, 1293.6), (662, m), (c, m)]
    onder = om_((c, m, 1), (662, m, 1), (662, 1380, 1), (646, 1380, 1), (638, 1378.4), (630, 1374), (625, 1366, 1), (618, 1366, 1), (618, 1381, 1), (629, 1381, 1), (634, 1384), (642.3, 1387.4, 1), (642.3, 1419.6, 1), (652, 1419.6, 1), (652, 1417, 1), (757.7, 1417, 1), (757.7, 1428.4, 1), (c, 1428.4, 1)); band_ = sym(Polygon(b).union(onder).buffer(.01), c); getrapt(g, band_, U+5, ((0, 0), (2.2, 1)), 6)
    # de middenplaat met zijn vier tongen
    q = [(c, 1254, 1), (786.5, 1254, 1), (786.5, 1277.3, 1), (783.4, 1284), (778, 1287.4, 1), (778, 1296.5, 1), (688.5, 1296.5, 1), (688.5, 1290, 1), (653.8, 1290, 1), (653.8, 1315.8, 1), (646, 1315.8, 1), (646, 1325, 1), (640, 1327.4), (633.6, 1332.6), (628, 1336.6, 1), (606, 1336.6, 1)]
    mid = sym(om_(*ym(q, m)), c); vak = box(677, 1311, 2*c-677, 1380); sleuf = unary_union([box(c-2.6, 1256, c+2.6, 1278).union(Point(c, 1278).buffer(2.6)), box(c-2.6, 2*m-1278, c+2.6, 2*m-1256).union(Point(c, 2*m-1278).buffer(2.6)), sym(box(600, m-2.4, 621, m+2.4).union(Point(621, m).buffer(2.4)), c)])
    plaat(g, mid.difference(vak).difference(sleuf), U+9, 9); plaat(g, mid.buffer(-2.4, join_style=2).difference(vak).difference(sleuf.buffer(1.4)), U+10.2, 2); g.vlak(sleuf, U+7.4, 5); rand_(g, vak.buffer(2, join_style=2), [(0, 10), (0, 11.4), (1.2, 12), (2, 11), (2, 5)], U, 1); g.vlak(vak, U+5.4, 4)
    for x in (651.2, 2*c-651.2): g.knop(x, m, 9, [(0, 9.8), (0, 11.6), (1.4, 12.4), (2.8, 11), (3.4, 10.4), (3.8, 12.6), (6, 15), (9, 16)], U)

    def hoek_(g):
        """Een kwart: de koker en het bandwerk naast de zijsikkel."""
        koker(g, 652, 717.4, 1262.6, 18.6, U+20, [(18.6, .4), (17.8, .44), (15.4, .46), (15.4, .66), (17.8, .68), (18.6, .72), (18, .86), (16.4, .97)], 26, 5.4, (.45, .67, 16.4))
    om_as(g, c, lambda g: om_ligt(g, m, hoek_))

    def helft_(g):
        # de arm die omhoog omkrult tot een spijkerplaat
        arm = om_((601, 1249, 1), (604, 1259), (610, 1269), (619, 1277), (629, 1281, 1), (629, 1293.4, 1), (621, 1290.6), (611.5, 1284.6), (606, 1276), (601, 1270, 1), (587, 1270, 1), (587, 1249, 1)); buig(g, arm, U+5.2, [(626, 590, U+19)], 4); g.vlak((586.6, 1248.6, 601, 1293.8), U+20, 7)
        glad(g, lambda: rand_(g, (586.6, 1248.6, 601, 1293.8), [(0, 0), (0, 1), (1.4, 1), (2, 0)], U+20, 1)); plaat(g, LineString([(593.6, 1257), (593.6, 1285)]).buffer(1.3, cap_style=2), U+21, 2); [schijf(g, 593.6, y, [(3, 0), (2.6, 1.6), (1.4, 2.4), (0, 2.8)], U+20) for y in (1255, 1287)]
        # de staande band achter de zijsikkel
        gat = box(605, 1310, 610.6, 1322); plaat(g, om_((588, 1293, 1), (591, 1301), (597, 1307), (603, 1308.6, 1), (603, 1336, 1), (619.4, 1336, 1), (619.4, 1306.6, 1), (616, 1301), (610, 1296.6), (603.6, 1293, 1)).difference(gat), U+7, 6); plaat(g, box(602.6, 1354, 618.6, 1396).difference(box(605, 1369, 608.8, 1391)), U+7, 6)
        plaat(g, Polygon([(618.6, 1353), (629, 1353), (629, 1391), (623.6, 1399.6), (618.6, 1391)]), U+7.6, 5); plaat(g, Polygon([(621, 1355), (626.6, 1355), (626.6, 1389.6), (623.8, 1394.6), (621, 1389.6)]), U+8.8, 2)
        # het oog aan de hals
        hals = om_((609, 1395, 1), (610, 1400), (608.4, 1405, 1), (611, 1408), (611.6, 1414, 1), (633, 1414, 1), (633, 1405), (636, 1400), (637, 1390), (635, 1383, 1), (629, 1380, 1), (629, 1392, 1), (623.6, 1400, 1), (618, 1394, 1)); plaat(g, hals, U+7, 5); koog = Point(623.6, 1425).buffer(14.6, quad_segs=12); plaat(g, koog.difference(Point(623.6, 1425).buffer(5.4)), U+10, 8); plaat(g, Point(620.6, 1426.6).buffer(16, quad_segs=12).difference(Point(623.6, 1425).buffer(5.4)), U+6, 5); g.knop(623.6, 1425, 7.4, [(0, 0), (0, 1.2), (1, 1.8), (2, 1)], U+10)
        # de sikkel opzij
        sikkel(g, 609, m, 22.4, 27.4, 18.4, 180, 0, U+13); schijf(g, 592.4, m, [(3, 0), (2.6, 1.6), (1.4, 2.4), (0, 2.8)], U+13.6)
    om_as(g, c, helft_)
    for y, a in ((1272.7, 90), (2*m-1272.7, -90)): sikkel(g, c, y, 31, 34, 14.3, a, 0, U+13); schijf(g, c, y+(-25.4 if a > 0 else 25.4), [(3, 0), (2.6, 1.6), (1.4, 2.4), (0, 2.8)], U+13.6)

    # het kopje met de vleugels
    def vlerk(k):
        R = vloei([(766, 1340), (756, 1338), (745, 1332), (738, 1323), (731, 1317.4), (718, 1319.6), (705, 1327), (694, 1338), (686, 1352), (681, 1368), (679.6, 1382)], 5)
        veren(k, R[10:], [(764, 1371), (752, 1376), (738, 1379), (722, 1381), (706, 1382), (692, 1383), (681, 1384)], 10.6, 5.4, 0, .82); veren(k, R[12:-3], [(764, 1361), (750, 1364), (736, 1366), (722, 1367), (708, 1369), (695, 1372)], 8.6, 7.6, 2, .8); veren(k, R[8:-10], [(764, 1352), (752, 1353), (740, 1353), (728, 1353), (716, 1354), (706, 1358)], 7, 9.4, 4, .76)
        k.vorm(Polygon([*R[4:-4], (690, 1366), (712, 1362), (738, 1360), (766, 1360)]), 6.6, 5, 2); k.streng(R[8:], 6, 11, 3, 2.4); k.streng(R[:14], 6, 9, 3, 4)
    om_as(g, c, lambda g: klei_(g, (674, 1310, 776, 1388), U+7.6, vlerk, .42, .36))

    def borst(k):
        for s in (1, -1): [k.blad(vloei([(c+s*x0, 1366), (c+s*(x0+x1)/2+s*1.4, 1377), (c+s*x1, y1)], 5), 12.6, h, .6, .7, .66, .18, 3) for x0, x1, y1, h in ((20, 25, 1384, 8), (14, 16.6, 1391, 10), (6, 5.6, 1387, 12))]
    klei_(g, (c-34, 1360, c+34, 1393), U+7.6, borst, .42, .36)

    def hoofd(k):
        x = 798; k.bol(x, 1333, 30, 33, 15); k.bol(x, 1342.6, 20.6, 29, 25, 0, 4); [k.bol(x+s*7.6, 1351, 10.6, 11.6, 24.4, 0, 6) for s in (1, -1)]; k.bol(x, 1361, 9, 8.6, 23.6, 0, 6)
        k.gezicht(x, 1317, 1369.6, 18.8, .05)
        def lok(X, Y, q, s, a0, h, n=.8): P = rol_(X, Y, q, s, a0, n, .3); k.bol(X, Y, q*.9, q*.9, h-2, 0, 3); k.streng(P, q*1.15, h, 3, q*.6); k.groef(P, q*.24, 1.3, 1, 0)
        for i, a in enumerate(range(-46, 227, 21)): q = math.radians(a); lok(x+31.4*math.cos(q), 1332-31*math.sin(q), 7.4-.8*(i % 2), 1 if a < 90 else -1, a+40*(1 if a < 90 else -1), 17+2*(i % 2))
        for i, a in enumerate(range(8, 180, 18)): q = math.radians(a); lok(x+22.6*math.cos(q), 1334-22.6*math.sin(q), 6.6, 1 if a < 90 else -1, a-30*(1 if a < 90 else -1), 23)
        lok(804, 1302, 7.4, 1, 150, 23, 1.1); lok(794, 1305, 6.4, -1, 40, 22, 1)
    klei_(g, (757, 1296, 839, 1376), U+8.6, hoofd, .42, .4)


def fig_11(g):
    """Moderne Franse omlijsting van architect Magne: een geoorde lijst op een trap van platen, met cartouches op de vier assen."""
    c, m, U = 549, 1011, 2; r4 = lambda x, y: box(x, y, 2*c-x, 2*m-y)
    g.vlak((356, 859, 2*c-356, 2*m-859), 0, 4); rand_(g, r4(356, 859), [(0, 0), (0, 1.4), (1.2, 2), (4, 2)], 0, 1); g.vlak(r4(358, 861), 2, 4); g.vlak(r4(371.4, 874.4), 5, 4); g.vlak(r4(380, 883.4), 8, 4)
    # de geoorde lijst: buitenlijst, wanden, bladlijst en binnenlijst
    oor = sym(Polygon(ym([(c, 909.8), (432.8, 909.8), (432.8, 898.6), (395, 898.6), (395, 936), (407.8, 936)], m)), c); binnen = r4(417.6, 918.6); plaat(g, oor.difference(binnen), 11, 4); rand_(g, oor, [(0, 8), (0, 10.6), (.8, 12), (2, 12.6), (3, 12), (3.4, 11)], 0, 1)
    rand_(g, binnen.buffer(.4, join_style=2), [(0, 10), (0, 12.6), (.8, 13.6), (1.8, 13.6), (2.8, 13), (3.2, 11.4), (3.2, 8)], 0, 1); g.vlak(r4(420, 921).difference(r4(431.4, 934.6)), 9, 4)
    rand_(g, r4(430.6, 933.8), [(0, 8), (0, 12.4), (1, 13), (5.6, 13), (6, 11.6), (8.6, 10.6), (9.6, 9), (9.6, 7), (12.6, 7), (13.6, 5.6), (13.6, 3)], 0, 1); g.vlak(r4(443.6, 946.8), 4, 3)

    def bladrij(g, lang, y0, y1, u):
        """Een staande rij bladeren met pijltjes, vanuit het midden van de zijde."""
        h = y1-y0; n = 2*round(lang/10.6/2); s = lang/n
        def eenheid():
            k = Klei((c-s/2-.8, y0-.4, c+s/2+.8, y1+.4), .42).beperk(box(c-s/2, y0, c+s/2, y1)); k.streng(vloei([(c-.46*s, y1), (c-.4*s, y0+.5*h), (c-.22*s, y0+.16*h), (c, y0+.06*h), (c+.22*s, y0+.16*h), (c+.4*s, y0+.5*h), (c+.46*s, y1)], 4), 1.7, 2.4, .4); k.blad([(c, y0+.2*h), (c, y1+1)], .52*s, 2.8, .4, .8, .5); [k.blad([(c+q*s, y0-1), (c+q*s, y1)], .22*s, 2, .3, .5, .4) for q in (-.5, .5)]; k.klaar(g, u, N, .3, None, 1, 6, 1)
        herhaal_52(g, [s*(i+.5-n/2) for i in range(n)], eenheid)
    B0 = 2*(c-431); H0 = 2*(m-934); om_ligt(g, m, lambda g: bladrij(g, B0+4, 922.6, 933.6, 9)); [draai_(g, c, m, a, lambda g: bladrij(g, H0+4, m-(c-420.6), m-(c-430.8), 9)) for a in (90, -90)]

    def hoekloof(k):
        x, y = 400.4, 903.6; k.vorm(Polygon([(x, y), (x+28, y), (x+28, y+9.4), (x+14, y+9.4), (x+12, y+13), (x+9.4, y+28), (x, y+28)]), 1.2, 1, .8)
        for P, b, h in (([(x+13, y+13), (x+7, y+7), (x+.6, y+1)], 11, 4), ([(x+12, y+9), (x+10, y+4), (x+12, y+.4)], 5.6, 4.4), ([(x+9, y+12), (x+4, y+10), (x+.4, y+12)], 5.6, 4.4), ([(x+13, y+7), (x+20, y+5), (x+27, y+6)], 6.6, 4), ([(x+17, y+7), (x+21, y+2.6), (x+25, y+1)], 4.6, 4.6), ([(x+7, y+13), (x+5, y+20), (x+6, y+27)], 6.6, 4), ([(x+7, y+17), (x+2.6, y+21), (x+1, y+25)], 4.6, 4.6)): k.blad(vloei(P, 4), b*1.3, h, .8, .7, .45, .22, 3)
        k.bol(x+12, y+12, 3, 3, 5.6)

    def kwart(g):
        S = lambda P, d, a, b, *r: rug_(g, vloei(P, 5), d, a, b, *r); klei_(g, (399, 902, 430, 933), 10.8, hoekloof, .4, .34)
        # de kop van de cartouche: plaat, krullend einde, blad en voluut
        plaat(g, box(448, 876.4, c, 894), 11, 5); plaat(g, box(449.6, 878, c, 892.4), 12, 2); plaat(g, om_((432.6, 875.4, 1), (439, 873.6), (447, 876), (453, 883), (454, 894, 1), (447.4, 894, 1), (446, 887), (441.6, 883), (436, 882, 1)), 14.4, 4)
        rug_(g, vloei([(453, 893), (451.4, 885), (446, 878), (440, 875)], 5)+rol_(438, 879.6, 4.6, -1, 85, 1.2), 1.9, 11, 18); S([(461, 877), (470, 880), (475, 887), (476.6, 894)], 2, 11, 14); S([(468, 877), (476, 881), (480, 888)], 1.6, 11, 13.4)
        def blad_(k): [k.blad(vloei(P, 5), b, h, .8, .8, .45, .4, 3) for P, b, h in (([(485, 893), (482, 886), (477, 880), (479, 874)], 7, 5), ([(486, 893), (487, 884), (485, 875)], 7.6, 7), ([(488, 893), (491, 887), (495, 884)], 6, 5))]
        klei_(g, (473, 871, 498, 896), 11.4, blad_, .4, .34)
        S([(488, 889), (493, 882), (500, 878), (512, 877), (524, 878)], 2.4, 11, 19); rug_(g, rol_(515.4, 890.6, 12.6, 1, 120, 1.55), 2.6, 11, 20, (515.4, 890.6, 11.4)); ligrol(g, 524, c+.2, 891, 10.4, 11, N)
        ligrol(g, 527.6, 546.6, 871.8, 4, 13); S([(526, 871), (529, 877.4), (537, 879), (545, 880.4)], 2, 11, 17)
        # opzij: twee voluten aan een staande band
        plaat(g, om_((371.6, 974, 1), (375, 966), (384, 961, 1), (384, 951, 1), (393, 951, 1), (393, 960, 1), (399, 968), (401, 978), (400, 1000, 1), (390.6, 1000, 1), (390.6, m, 1), (380.6, m, 1), (380.6, 1000, 1), (371.6, 1000, 1)), 12, 5); rug_(g, vloei([(393, 959), (384, 961), (376, 967)], 4)+rol_(387, 977.4, 12.8, -1, 140, 1.5), 2.6, 11, 19, (387, 977.4, 11.4)); staarol(g, 387, 982, 1000, 11.4, 9, 1.4)
        def hang(k):
            k.streng(vloei([(388, 954), (380, 950), (374, 942), (371.6, 932), (373, 925)], 5), 5, 5, .8, 2); [k.blad(vloei([(x, y), (x+u*.6, y+v*.4), (x+u, y+v)], 4), 7.6, 5.4, .8, .7, .45, .22, 3) for x, y, u, v in ((385, 953, -12, 4), (383, 951, 6, -9), (377, 947, -9, 2), (375, 941, 9, -4), (372.6, 936, -6, 2), (373, 932, 5, -5))]
        klei_(g, (365, 921, 393, 960), 5, hang, .4, .34)
    def loof(k):
        for s in (1, -1):
            f = lambda *P: vloei([(x, m+s*v) for x, v in P], 5)
            for P, b, h in ((f((382, -2), (375, -7), (367, -7)), 8.4, 5), (f((390, -3), (400, -8), (411, -8.6)), 9, 5.6)): k.blad(P, b, h, .8, .8, .42, .22, 3)
            k.streng(f((400, -7), (406, -10), (409.6, -16), (407, -22.4), (402, -22), (402.6, -18)), 4.6, 6, 1, 2); k.streng(f((401, -11), (404, -14), (405, -18)), 3.4, 5, .8, 1.6)
        k.blad([(381, m), (372, m), (363, m)], 9, 6.6, .8, .8, .42, .22, 3); k.blad([(390, m), (402, m), (416, m)], 10, 7.6, .8, .8, .42, .22, 3)
    om_as(g, c, lambda g: klei_(g, (361, 985, 418, 1037), 8, loof, .4, .34)); om_as(g, c, lambda g: om_ligt(g, m, kwart)); g.vlak((380.6, m-10, 390.6, m+10), 12, 5); g.vlak((2*c-390.6, m-10, 2*c-380.6, m+10), 12, 5)

    def palm(k):
        for a in range(-90, 91, 30): q = math.radians(a); k.blad(vloei([(c, 899), (c+11*math.sin(q), 899+9*math.cos(q)*1.1), (c+(21-3*math.cos(q))*math.sin(q), 899+20*math.cos(q)-3*abs(math.sin(q)))], 5), 8, 7-abs(a)*.02, .8, .9, .55, .35, 3)
        k.bol(c, 898, 5, 4.4, 8.6)
    om_ligt(g, m, lambda g: klei_(g, (c-25, 890, c+25, 923), 13.4, palm, .4, .34))


def fig_14(g):
    """Vulling naar Prof. A. Kirbacher, Salzburg: een plaat met parelranden om een diamantkop, tussen vogels, ooft en rolwerk."""
    c, m, U = 305.5, 1343.4, 1; B = box(72, 1214, 2*c-72, 1473); S = lambda g, P, d, a, b, *r: rug_(g, vloei(P, 5), d, a, b, *r); g.vlak(B, 0, 4)
    f = [(c, 1238, 1), (290.6, 1238, 1), (288, 1230), (283, 1224.6, 1), (102.4, 1224.6, 1), (101, 1231), (96, 1237), (91, 1240), (85, 1241, 1), (85, 1446, 1), (91, 1447), (96, 1450), (101, 1456), (102.4, 1465.8, 1), (290.8, 1465.8, 1), (290.8, 1460, 1), (295.4, 1453, 1), (c, 1453, 1)]
    veld_ = sym(om_(*f), c); rand_(g, B, [(0, 0), (0, 5), (1, 6), (2.6, 6)], 0, 1); plaat(g, B.buffer(-2, join_style=2).difference(veld_), 5, 5.4); rand_(g, veld_.buffer(3, join_style=2), [(0, 4.6), (0, 6.2), (1.2, 6.8), (2, 6), (3, 3), (3, 0)], 0, 1)
    # de middenplaat met zijn vier tongen, de parelranden en de diamantkop
    q = [(c, 1240, 1), (290.6, 1240, 1), (290.6, 1258, 1), (287, 1263), (283, 1267, 1), (221.5, 1267, 1), (221.5, 1272.7, 1), (200.4, 1272.7, 1), (200.4, 1316, 1), (198, 1324), (191, 1330), (184, 1336.4, 1), (165.8, 1338, 1), (165.8, m, 1)]
    mid = sym(om_(*ym(q, m)), c); r4 = lambda x, y: box(x, y, 2*c-x, 2*m-y); sleuf = unary_union([box(c-3, 1241, c+3, 1256), box(c-3, 2*m-1256, c+3, 2*m-1241), sym(box(167, m-2.6, 181, m+2.6).union(Point(181, m).buffer(2.6)), c)])
    parel = [box(233, 1280.6, 286, 1293), box(212.6, 1298.6, 223.4, 2*m-1298.6)]; parel = unary_union([sym(v, c) for v in (parel[0], box(233, 2*m-1293, 286, 2*m-1280.6), parel[1])]); hart_ = r4(227.3, 1296.6); U1 = U+9
    plaat(g, mid.difference(unary_union([sleuf, parel, hart_])), U1, 9); g.vlak(sleuf, U1-2.4, 5); g.vlak(parel, U1-2, 6)
    for v in delen(parel): rand_(g, v.buffer(1, join_style=2), [(0, -.6), (0, .8), (1, 1), (1.6, 0), (1.6, -2)], U1, 1)
    herhaal_52(g, [7.3*i for i in range(7)]+[2*c-611+331-237+7.3*i for i in range(7)], lambda: [bol(g, 237.6, y, 3.4, 3.4, hoog=3.6, uit=U1-2) for y in (1286.8, 2*m-1286.8)])
    herhaal_52(g, [0, 2*c-2*218], lambda: [bol(g, 218, 1303.4+7.27*i, 3.4, 3.4, hoog=3.6, uit=U1-2) for i in range(12)])
    for x in (208, 2*c-227.4):
        for y in (1277.4, 2*m-1293.6): rand_(g, (x, y, x+19.4, y+16.2), [(0, 0), (0, 1), (.8, 1), (8, 6.4)], U1, 1); g.vlak((x+1, y+1, x+18.4, y+15.2), U1+.6, 3)
    rand_(g, hart_, [(0, -1), (0, 1.6), (1.4, 2.4), (4, 2.4), (5, 1), (6.4, .6), (7.4, -2), (9, -2.6), (10.4, -5), (17, -5)], U1, 1); g.vlak(r4(242, 1312), U1-5, 3)
    kop_ = r4(244.4, 1316.4); h2 = m-1316.4; rand_(g, kop_, [(0, -5), (0, -1.6), (1.4, -1.6), (h2-1.4, 7.4), (h2-1.4, 6.4)], U1, 1); g.vlak(kop_.buffer(-2, join_style=2), U1-2.4, 3)
    for x, y in ((c, 1319), (c, 2*m-1319), (248, m), (2*c-248, m)): g.vlak(Point(x, y).buffer(5, quad_segs=10).intersection(kop_), U1+.8, 4); schijf(g, x, y, [(2.2, 0), (1.6, 1), (0, 1.4)], U1+.8)
    [g.knop(x, m, 4.4, [(0, -2), (0, .6), (1, 1.4), (2.4, 1.4), (4.4, 2.4)], U1+6.4) for x in (283.4, 2*c-283.4)]
    for x, y, q in ((c, 1278.6, 1), (c, 2*m-1278.6, 1), (197.4, m, .74), (2*c-197.4, m, .74)): g.knop(x, y, 15.6*q, [(0, -.4), (0, 1.8), (1.4*q, 2.6), (3*q, 2.6), (4*q, 1.4), (4.6*q, 1), (5.4*q, 4.4), (8*q, 7), (11*q, 8.6), (15.6*q, 9.4)], U1)

    def helft_(g):
        # de spijkerplaat met ring, het hangende veld en de opgerolde band bovenaan
        plaat(g, om_((153.4, 1300.6, 1), (153.4, 1265, 1), (156, 1261), (156, 1257), (163, 1257), (163, 1261), (166, 1265, 1), (166, 1300.6, 1)).difference(box(157, 1268, 162.4, 1296)), U+8, 7); g.vlak((156, 1267, 163, 1297), U+6, 5); g.knop(159.5, 1254.6, 7, [(0, -.4), (0, 1.6), (1.4, 2.4), (2.8, 1), (3.4, -.6), (7, -.6)], U+8)
        hang = om_((171.6, 1259, 1), (198.4, 1259, 1), (198.4, 1309, 1), (191, 1311, 1), (183, 1304), (176, 1291), (172.4, 1276)); plaat(g, hang, U+5, 5); randje(g, hang, U+5, .8, 3.4, 1.8)
        rol(g, (170.6, 1244.4), (206, 1246.4), 10.8, U+11, 2.4, [(8.6, 0), (9.4, .1), (10.6, .18), (10.6, .4), (9, .44), (9, .5), (10.6, .54), (10.6, .74), (9.4, .78), (9.8, 1)]); rug_(g, rol_(212.4, 1246.6, 11, 1, 150, 1.3), 2.6, U+4, U+22, (212.4, 1246.6, 9.6)); schijf(g, 212.4, 1246.6, [(3.4, 0), (2.8, 1.6), (0, 2.6)], U+18)
        plaat(g, LineString(vloei([(160, 1300), (168, 1310), (166.4, 1322), (161, 1332), (160, m), (163, 1358), (170, 1368), (172, 1380), (171, 1396)], 5)).buffer(4.6, cap_style=2), U+5, 5)
        # de boog met voluut en klaverblad
        a_ = [(117+31*math.cos(math.radians(a)), 1331-31*math.sin(math.radians(a))) for a in range(176, 1, -8)]; plaat(g, LineString(a_).buffer(4.8, cap_style=2), U+8, 6); [S(g, [(117+(31+s*4)*math.cos(math.radians(a)), 1331-(31+s*4)*math.sin(math.radians(a))) for a in range(172, 6, -12)], 1.6, U+5, U+10) for s in (1, -1)]; schijf(g, 114.4, 1300.4, [(2.8, 0), (2.2, 1.3), (0, 2.2)], U+8)
        rug_(g, rol_(98.4, 1328.4, 12.4, -1, 170, 1.35), 2.8, U+2, U+13, (98.4, 1328.4, 11)); schijf(g, 98.4, 1328.4, [(4, 0), (3.4, 1.8), (0, 3)], U+12)
        plaat(g, unary_union([Point(139.6+dx, 1345.6+dy).buffer(q, quad_segs=10) for dx, dy, q in ((0, 0, 8.6), (-11, 0, 6.2), (12, 0, 6.2), (0, 11.4, 6.2), (2, -9, 7))]), U+8, 7); g.knop(139.6, 1345.6, 5.6, [(0, 0), (0, 1), (1, 1.6), (2.2, .6), (3, 2.4), (5.6, 3)], U+8); [schijf(g, x, y, [(1.8, 0), (1.4, .9), (0, 1.4)], U+8) for x, y in ((128.6, 1345.6), (151.6, 1345.6), (139.6, 1357))]
        strook = Polygon([(94, 1338), (99.6, 1337), (120.6, 1413), (114.6, 1415)]); plaat(g, strook, U+6, 5); rand_(g, strook, [(0, 0), (0, 1), (1, 1.2), (1.8, 0)], U+6, 1)
        S(g, [(142, 1360), (147, 1370), (143, 1379), (135, 1386), (131, 1398)], 2.4, U, U+7); S(g, [(92, 1370), (86.6, 1381), (91, 1391), (100, 1396), (106, 1404)], 2.4, U, U+7)
        # het onderste haakstuk met ring en lint, en de omgekrulde voet
        haak = om_((177, 1381, 1), (198, 1381, 1), (198, 1425, 1), (191, 1429), (185, 1423), (181, 1415), (183, 1406), (179, 1397), (172.4, 1391, 1)); plaat(g, haak, U+6, 6); randje(g, haak, U+6, .8, 3, 1.6); plaat(g, Point(173.4, 1406.4).buffer(9, quad_segs=12).difference(Point(173.4, 1406.4).buffer(3.6)), U+9, 9); g.knop(173.4, 1406.4, 6, [(0, 0), (0, 1), (1, 1.4), (2.2, 0)], U+9)
        plaat(g, LineString(vloei([(168, 1412), (176, 1424), (184, 1433), (193, 1440)], 5)).buffer(3.4, cap_style=2), U+8, 4)
        voet = om_((164.6, 1447.4, 1), (180, 1447, 1), (192, 1444), (200, 1435), (203, 1424), (205, 1418.6, 1), (222, 1418.6, 1), (218, 1430), (212, 1441), (205.4, 1448, 1), (205.4, 1456, 1), (164.6, 1456, 1)); buig(g, voet, U+5, [(1430, 1456, U+16)], 4, 1); g.vlak((164.6, 1447.4, 205.4, 1456), U+16.6, 9)
        # de voluut onder het bosje en de rol ernaartoe
        rug_(g, rol_(281, 1442.6, 10, -1, 60, 1.5), 2.6, U, U+15, (281, 1442.6, 8.8)); rol(g, (288, 1444), (c+.2, 1445), 8, U+6, .6, [(8.4, 0), (8, .3), (6, .5), (6, .66), (8.6, .74), (8.6, 1)])
        # de draperie met ooft tussen de knop en de bovenste sikkel
        schijf(g, 200.8, 1220, [(4.6, 0), (4, 2.4), (2.4, 4), (0, 4.8)], 5)
        def festoen(k):
            for P, b, h in (([(200.8, 1221), (214, 1235), (232, 1245), (244, 1248)], 5, 6), ([(200.8, 1221), (218, 1231), (236, 1238), (246, 1242)], 4, 5), ([(288, 1236), (280, 1243), (272, 1247), (264, 1248)], 5, 6), ([(288, 1236), (278, 1238), (268, 1242)], 4, 5)): Q = vloei(P, 6); k.streng(Q, b, h, 1, b*1.3); k.groef(Q, 1.2, 1.2, .8, 0)
            for x, y, dx, dy in ((244, 1244, -14, -7), (243, 1250, -15, 5), (248, 1254, -8, 9), (264, 1254, 7, 8), (268, 1249, 15, 6), (266, 1243, 12, -8), (256, 1238, 2, -10)): k.blad(vloei([(x, y), (x+dx*.55, y+dy*.4), (x+dx, y+dy)], 5), 7.6, 6, .8, .9, .45, .24, 3)
            for x, y, q, h in ((255.6, 1243, 6, 10), (249, 1250.6, 5.4, 9), (262, 1251, 6, 9.6), (255.6, 1255.6, 4.6, 8)): k.bol(x, y, q, q, h); k.groef([(x-q*.2, y-q*.5), (x+q*.25, y-q*.25)], 1, 1)
        klei_(g, (196, 1217, 292, 1266), U+1, festoen, .42, .36)
        # het bosje onderaan: spits blad om een hart
        def bosje(k):
            for i, a in enumerate(range(-60, 241, 30)): q = math.radians(a); l = 20-3.4*(i % 2); k.blad(vloei([(241+4*math.cos(q), 1441-4*math.sin(q)), (241+l*.6*math.cos(q+.12), 1441-l*.56*math.sin(q+.12)), (241+l*math.cos(q), 1441-l*.9*math.sin(q))], 5), 8.6, 6+1.4*(i % 2), .8, 1, .45, .24, 3)
            k.bol(241, 1440, 7, 7.6, 10); [k.bol(241+s*3, 1438, 1.7, 1.4, 10.6) for s in (1, -1)]; k.streng([(241, 1438), (241, 1443)], 2.2, 11.4, 4); k.groef([(238, 1445), (244, 1445)], 1.2, 1.6)
        klei_(g, (217, 1418, 266, 1462), U-1, bosje, .42, .36)
        # het ooft linksonder
        def ooft(k):
            for x, y, dx, dy in ((112, 1416, -16, -12), (106, 1420, -17, 2), (104, 1434, -10, 12), (118, 1438, -4, 17), (130, 1440, 6, 15), (142, 1432, 14, 14), (147, 1422, 18, 6), (150, 1412, 13, -9), (142, 1400, 8, -15), (128, 1402, -6, -14), (146, 1428, 20, 14)): k.blad(vloei([(x, y), (x+dx*.55-dy*.1, y+dy*.5+dx*.08), (x+dx, y+dy)], 5), 10, 6, .8, 1.1, .45, .26, 3)
            for x, y, q, h in ((137, 1409, 12, 13), (105, 1427, 9.4, 11), (132, 1432, 9, 12), (148, 1420, 7, 10), (117, 1437, 6, 9.6)): k.bol(x, y, q, q, h); [k.groef(vloei([(x+q*.1, y-q*.9), (x+s*q*.5, y), (x+q*.1, y+q*.9)], 4), 1.2, .8) for s in (-.8, .2, 1.1)] if q > 8 else k.groef([(x-q*.2, y-q*.6), (x+q*.2, y-q*.3)], 1, 1)
            bloem_52(k, 118.4, 1419.6, 7.6, 6, 13)
        klei_(g, (86, 1380, 172, 1460), U-1, ooft, .42, .36)
        # de vogel in de bovenhoek
        def vogel(k):
            A = vloei([(130, 1256), (118, 1249), (104, 1238), (94, 1230), (83, 1226)], 5); D = vloei([(127, 1262), (112, 1258), (98, 1259), (86, 1267), (76, 1282)], 5)
            veren(k, [(128, 1272), (120, 1282)], [(77, 1300), (86, 1310)], 6, 5, 0, .8); veren(k, D, [(121, 1279), (110, 1284), (98, 1287), (86, 1290), (75, 1293)], 8, 7, 1, .82); veren(k, D[:-5], [(123, 1271), (112, 1272), (100, 1273), (91, 1276)], 6.4, 9, 3, .76); k.streng(D, 4.4, 10, 3, 2)
            veren(k, A, [(127, 1263), (113, 1262), (100, 1252), (90, 1243), (81, 1234)], 8, 8, 1, .82); k.streng(A, 4.4, 10.4, 3, 2); k.bol(130.4, 1266, 8, 12.6, 13, 24); k.bol(137.4, 1255.4, 6.2, 5.6, 12.6); k.streng([(133, 1261), (137, 1256)], 8.6, 13, 2, 7.6); k.blad([(141, 1254.6), (145, 1256.4), (149, 1260)], 3.6, 10, 1, .4, .3); k.bol(139, 1253.8, 1.2, 1.2, 13.4); k.groef([(142, 1256.6), (147, 1258.8)], .9, 1.4)
            [k.streng(vloei(P, 4), 2.6, 7, 1, 1.4) for P in ([(131, 1276), (134, 1284), (140, 1286)], [(128, 1277), (129, 1287), (134, 1291)])]
        klei_(g, (72, 1222, 152, 1314), U+4, vogel, .42, .36)
    om_as(g, c, helft_)
    sikkel(g, c, 1245, 24, 27, 11, 90, 0, U1+4, 5, 1.8); schijf(g, c, 1226, [(2.6, 0), (2.2, 1.3), (0, 2.2)], U1+4.6); schijf(g, c, 1217.4, [(4, 0), (3.4, 2), (0, 3.6)], 6)
    [schijf(g, x, 1462.6, [(3.4, 0), (2.8, 1.6), (0, 2.6)], 5.4) for x in (87, 2*c-87)]


def schild_1(g, c, kroon):
    """Een peervormig schild in rolwerk, op en over de lijsten van het fries."""
    U = 6; uit = om_((c, 181, 1), (c-12, 170, 1), (c-20.6, 154), (c-23, 140), (c-20, 127.4), (c-12, 119.4), (c, 117), (c+12, 119.4), (c+20, 127.4), (c+23, 140), (c+20.6, 154), (c+12, 170, 1), n=4); g.vlak(uit, U+1, 8)
    rand_(g, uit, [(0, 0), (0, 2.6), (1, 3.6), (2.6, 3.6), (3.4, 2.4), (4.4, 2.8), (5.6, 1.6), (6.4, 0), (6.4, -.6)], U, 1); k = Klei((c-18, 121, c+18, 176), .42); k.vorm(uit.buffer(-6.2), 3.4, 12, .6); k.klaar(g, U+.6, N, .5, None, 5, 6, 1)

    def helft_(g):
        plaat(g, om_((c, 172, 1), (c-12, 170, 1), (c-24, 163.6, 1), (c-28.4, 165, 1), (c-24, 173), (c-13, 180.6), (c-7.4, 186, 1), (c-5.4, 192), (c, 195.6, 1)), U+.6, 8); S = lambda P, d, a, b, *r: rug_(g, vloei(P, 5), d, a, b, *r)
        S([(c-11, 111.6), (c-20, 117), (c-30, 122.4)], 3.4, 0, U+3); S([(c-31.6, 129), (c-29.4, 137), (c-31.6, 146)], 3, 0, U+2); S([(c-28.4, 131), (c-25, 136), (c-22, 137)], 2.4, 0, U+1); S([(c-28.6, 146), (c-25, 142.6), (c-22, 142)], 2.4, 0, U+1); S([(c-28, 153.6), (c-23, 154.4), (c-20, 160)], 2.6, 0, U+1); S([(c-20, 160), (c-22, 164), (c-26, 166)], 2.4, 0, U+1)
        staarol(g, c-34, 117, 130.6, 4.6, U+1, 1.4); staarol(g, c-33, 146.6, 161.6, 5.2, U+1, 1.4); [schijf(g, c-34, y, [(2.2, 0), (1.8, 1), (0, 1.6)], U+5) for y in (121, 126.6)]
    om_as(g, c, helft_); g.vlak([(c-10, 107), (c+10, 107), (c+12, 119), (c-12, 119)], U+2, 9)
    if kroon:
        def beugel(g): rug_(g, vloei([(c-1, 104), (c-1.6, 97), (c-5, 91.4), (c-10, 89.6), (c-16, 91.4), (c-18.6, 97), (c-17.4, 103), (c-14, 108.6)], 6), 3.4, 2, 15)
        om_as(g, c, beugel); g.vlak(Polygon([(c-15, 109), (c-15.6, 101.4), (c-13, 103), (c-9.6, 100), (c-6, 103.4), (c-2.6, 101.6), (c, 100), (c+2.6, 101.6), (c+6, 103.4), (c+9.6, 100), (c+13, 103), (c+15.6, 101.4), (c+15, 109)]), 14, 10); g.vlak((c-15.6, 107.6, c+15.6, 110), 15, 9); [schijf(g, c+x, 105, [(1.6, 0), (1.3, 1), (0, 1.5)], 14) for x in (-9.8, 0, 9.8)]
        k = Klei((c-5, 77, c+5, 98), .4); k.bol(c, 82.4, 2.6, 3.4, 5); k.bol(c, 88, 3.4, 3.4, 6); k.streng([(c, 88), (c, 97)], 4.4, 5.4, 1); k.klaar(g, 9, N, .3, None, 1, 6, 1)
    else:
        def kuif(k):
            for a in range(-80, 81, 32): q = math.radians(a); k.blad(vloei([(c+2*math.sin(q), 104), (c+11*math.sin(q), 104-11*math.cos(q)), (c+19*math.sin(q), 104-17.6*math.cos(q))], 5), 9, 6.6, .8, .9, .55, .2, 3)
            for s in (1, -1): k.streng([(c+s*(x-c), y) for x, y in rol_(c+7, 101, 6, 1, 170, 1.2)], 2.6, 9, 3, 1.8)
            k.bol(c, 103, 3, 3, 9); [k.bol(c+s*x, 111, 3.2, 2.8, 7) for s in (1, -1) for x in (3.4, 9.6)]
        klei_(g, (c-21, 84, c+21, 116), 8, kuif, .4, .34)


def fig_1(g):
    """Fries met cartouches uit de binnenbouw van het nieuwe paleis van Justitie te Wenen. Gugel tekent het rankwerk alleen links; hier staat het gespiegeld ook rechts."""
    c, x0, x1 = 548.5, 212, 885; lijst_51(g, [(x0, 0), (x1, 0)], [(14, 72), (14, 76.6), (12.6, 77.4), (12, 78), (12, 79), (9, 85), (7.4, 88.6), (5.6, 88.6), (5.6, 99.4), (7, 99.4), (7, 101.4), (5.4, 102), (5.4, 104.6), (3, 105.4), (2.6, 109), (3, 112.4), (4.4, 112.8), (4.4, 114), (0, 114), (0, 181), (1.6, 181), (1.6, 183), (2.8, 183.4), (2.8, 185.6), (4.2, 186.4), (4.2, 189.4), (2.8, 190), (2.8, 198), (5, 198.6), (5, 200.4), (6, 200.4), (6, 210), (7.4, 210), (7.4, 223.6), (8.8, 223.6), (8.8, 232), (10, 233), (10, 236.4)], 4)
    n = 48; s = (x1-x0)/n
    def eenheid():
        k = Klei((x0, 78, x0+s, 89), .4).beperk(box(x0, 78.4, x0+s, 88.4)); x = x0+s/2; k.vorm(om_((x-.32*s, 77, 1), (x+.32*s, 77, 1), (x+.24*s, 82.6), (x, 85), (x-.24*s, 82.6)), 3.4, 2.4, .8); k.streng(vloei([(x-.46*s, 78), (x-.36*s, 84), (x, 87.4), (x+.36*s, 84), (x+.46*s, 78)], 5), 1.8, 2.6, .5); k.klaar(g, 0, N, .3, [(10.6, 78), (7.6, 85), (6, 89)], 1, 6, 1)
        kralen_ = [(x0+s*(.25+.5*i), 194, 2.6) for i in (0, 1)]; [bol(g, x, y, r+.6, r+.4, hoog=3.4, uit=2.8) for x, y, r in kralen_]; bol(g, x0+s*.5, 194, 1.2, 2.8, hoog=2.6, uit=2.8); bol(g, x0+s*.99, 194, 1.2, 2.8, hoog=2.6, uit=2.8); [bol(g, x0+s*(.125+.25*i), 210.4, 1.4, 1.2, hoog=1.6, uit=6.2) for i in range(4)]
    herhaal_52(g, [s*i for i in range(n)], eenheid); herhaal_52(g, [6*i for i in range(112)], lambda: (g.vlak((x0+.8, 89.6, x0+4.4, 98.6), 8.6, 4)))
    herhaal_52(g, [4.8*i for i in range(140)], lambda: bol(g, x0+2.6, 109, 4.6, 1.9, draai=-35, hoog=2.6, uit=2.6))
    schild_1(g, 260.4, 0); schild_1(g, 2*c-260.4, 1)

    def rank(k):
        st = lambda P, b, h, e=None, bas=.6: k.streng(vloei(P, 6), b, h, bas, e); bl = lambda P, b, h=5, t=.24: k.blad(vloei(P, 6), b, h, .8, 1, .45, t, 3)
        # het S-blad en de knoop naast het schild
        st([(294, 132), (300.6, 131), (305, 124), (311, 117.4), (318, 120), (318.4, 128), (311, 134.6), (304, 139), (302, 145), (308, 150)], 4, 5.6, 6.4); bl([(306, 149), (314, 151), (318, 157), (314, 162)], 8, 6); bl([(306, 148), (313, 147), (318, 141)], 6, 5); bl([(309, 121), (302, 121), (296, 126)], 6, 5)
        st([(293, 164), (301, 162), (311, 165), (318.6, 171), (317, 178), (308, 180.6), (301, 177), (301.6, 171), (308, 169.4), (312, 173)], 4.6, 6, 3); bl([(300, 170), (294, 172), (293, 178)], 7, 5); bl([(313, 167), (320, 165), (324, 160)], 6, 5)
        # de grote rank met bloem in het hart
        st([(335, 178), (328, 177), (326, 166), (327, 152), (330, 146)], 3.6, 5, 4.6); st([(326, 158), (331, 170), (342, 177), (356, 178.6), (370, 175), (379, 166), (380.6, 151), (375, 139), (364, 133), (352, 135), (345.6, 144), (347, 155), (356, 161), (364, 157), (365, 150), (360, 147.6)], 4.4, 6, 3.4); k.bol(357, 146, 3.4, 3.4, 6); k.bol(358, 130, 2.8, 2.8, 5)
        for P, b in (([(333, 170), (344, 171), (356, 168), (367, 167)], 7), ([(345, 145), (340, 151), (341, 158), (347, 163)], 8), ([(330, 146), (338, 144), (347, 139), (356, 136)], 8), ([(330, 145), (327, 138), (323, 134)], 6.6), ([(333, 143), (334, 136), (339, 133), (340, 139)], 5.6), ([(362, 135), (369, 141), (372, 150), (369, 156)], 7), ([(362, 148), (368, 146), (373, 152)], 5.6), ([(333, 152), (337, 157), (334, 163)], 6)): bl(P, b)
        st([(327, 121), (336, 121), (350, 116.6), (364, 115.6), (378, 118.6), (388, 124)], 3, 4.6, 4.6)
        for P, b in (([(331, 126), (342, 126), (352, 121), (361, 120)], 8), ([(341, 131), (350, 129), (357, 123)], 6), ([(361, 122), (369, 124), (378, 121)], 6.6), ([(387, 122), (394, 118), (400, 115)], 7), ([(391, 126), (395, 119), (401, 121)], 5.6)): bl(P, b)
        # de schuine bladstengel naar de griffioen
        st([(378, 122), (390, 126), (400, 137), (408, 147), (415, 155)], 5, 6.6, 6); st([(374, 134), (375, 127), (380, 123)], 3, 5, 3.6)
        for P, b in (([(398, 139), (390, 134), (381, 134)], 8), ([(396, 143), (388, 140), (380, 146)], 6.6), ([(405, 148), (397, 146), (389, 149), (380, 155)], 9), ([(412, 156), (402, 157), (392, 154)], 6), ([(379, 164), (384, 171), (383, 179)], 6), ([(380, 163), (388, 160), (398, 160)], 6.6)): bl(P, b)
        st([(406, 158), (396, 160), (391, 167), (393, 175), (399, 177), (404, 173)], 4, 5.6, 2.4)
        # de griffioen: vleugelpluimen, kop met snavel, lijf en staart
        for P, b, h in (([(410, 146), (404, 134), (403.6, 122), (409, 115.6), (416, 117), (416.6, 121.6)], 7, 7), ([(416, 146), (411, 137), (412, 131)], 6, 6), ([(428, 141), (422, 132), (420, 123)], 5, 5.6), ([(432, 141), (425.6, 130), (425.6, 120), (431, 115)], 5, 6.4), ([(436, 140), (430, 129), (430.6, 119), (436, 116.4), (439, 119.6)], 5, 7.4), ([(438, 137), (435, 131), (439, 128.4)], 3.6, 5)): st(P, b, h, b*.6); k.groef(vloei(P[:-1], 6), 1.1, 1.6, .8)
        st([(446, 152), (443.6, 142), (443.6, 131), (448, 122), (455, 118.6)], 8, 7.4, 7); k.bol(453, 119.6, 5, 4.6, 8.4); bl([(455, 118), (461, 118.6), (466, 121.6)], 4.4, 6, 0); k.bol(455, 118, .9, .9, 9); bl([(448, 118), (451, 114.6), (454, 114.6)], 3.4, 5, 0); st([(446, 147), (450, 149), (455, 148)], 3, 5, 2)
        k.bol(438, 150, 13, 8, 7.4, 8); [k.groef(vloei([(426+3*i, 146-i*.5), (432+3*i, 150), (437+3*i, 156)], 4), 1.1, 1.4) for i in range(4)]; st([(424, 145), (420.6, 153), (424, 162), (434, 169), (447, 171.4), (458, 167.6), (464, 161)], 5, 6.4, 6); st([(403, 163), (412, 171), (428, 176), (444, 176.4), (457, 172), (465, 163)], 3, 4.6, 3.6)
        st([(440, 156), (441, 164), (445, 168)], 4, 6, 2.4); [st([(446+3.4*i, 154), (447+3.4*i, 160), (446+3.4*i, 166)], 3.2, 6-.5*i, 2) for i in range(4)]
        # de krullen naar het middelste schild
        st([(463, 161), (472, 161.6), (479, 165.4), (482, 172), (478, 178.6), (471, 179), (467, 174), (471, 171), (475, 173)], 3.4, 5.6, 2.2); bl([(464, 160), (466, 168), (465, 176)], 6); st([(452, 117), (461, 116), (466, 119)], 2, 4, 2); st([(480, 122), (478, 128), (471, 130.4), (466, 126.6), (461, 129), (456, 128)], 3.2, 5, 2.4); bl([(481, 123), (475, 118), (468, 116)], 7); bl([(482, 125), (490, 121), (496, 115)], 7, 5)
        bl([(478, 125), (472, 126), (469, 122)], 5)
    om_as(g, c, lambda g: klei_(g, (290, 113.6, 500, 183), 0, rank, .42, .36))
    # het middelste schild: achthoekig bandwerk met drie roosjes in een verdiept bord
    m = 147; q = [(c, 118.6, 1), (531, 118.6, 1), (527, 122), (521, 127.4), (514, 126.8), (509, 121.4), (504.6, 123.4), (504.6, 130.4, 1), (499, 128.8), (495, 125.4, 1), (493, 131, 1), (484, 134.6), (471, 142.4, 1), (476, 145), (470, m, 1)]
    w = sym(om_(*ym(q, m)), c); vak = box(516.6, 134, 2*c-516.6, 160); acht = sym(Polygon(ym([(c, 131), (513, 131), (501, 143), (494, 143)], m)), c); plaat(g, w.difference(vak), 4, 5); plaat(g, acht.difference(vak), 5.4, 3); rand_(g, vak, [(0, 1.4), (0, 2.4), (.8, 2.6), (1.6, 1.4), (1.6, -2)], 4, 1); g.vlak(vak, 2, 3)
    for x in (c, c-20.6, c+20.6): k = Klei((x-8.6, 138.4, x+8.6, 155.6), .4); bloem_52(k, x, m, 8, 4 if x != c else 6, 3.6, 0); [k.bol(x+4.6*math.cos(a), m+4.6*math.sin(a), 1.5, 1.5, 3.4) for a in (math.pi/4+math.pi/2*i for i in range(4)) if x != c]; k.klaar(g, 2, N, .3, None, 1, 6, 1)

    def eind(g):
        rug_(g, [(513, 139.6), (508.6, 141), (506.4, m), (508.6, 153), (513, 154.4)], 1.8, 3, 7); k = Klei((473, 134, 497, 160), .4); [k.blad(vloei([(490, m), (490+u*.6, m+v*.7), (490+u, m+v)], 4), 7, 4.4, .8, .8, .5, .2, 3) for u, v in ((-14, 0), (-8, -9), (-8, 9), (2, -11), (2, 11))]; k.bol(489, m, 3.2, 3.2, 5.6); k.klaar(g, 4, N, .34, None, 1, 6, 1)
        rug_(g, vloei([(c, 125), (538, 125), (533, 123), (534, 119.6), (537, 120)], 4), 2.6, 3, 8)
    om_as(g, c, eind)
    def top_(k): [k.bol(c+x, y, a, b, h) for x, y, a, b, h in ((0, 112, 3, 3, 5), (-4.6, 112, 2.8, 3.4, 4), (4.6, 112, 2.8, 3.4, 4), (0, 107.6, 2.6, 2.6, 4), (0, 116.4, 2.8, 2.6, 4))]
    klei_(g, (c-9, 104, c+9, 120), 5, top_, .4, .3)
    def schelp(k):
        for s in (1, -1): k.streng([(c+s*(x-c), y) for x, y in rol_(c+10, 171, 5, 1, 200, 1.1)], 2.4, 6, 1.4, 1.6); [k.blad(vloei([(c+s*1, 174), (c+s*x*.6, y-1), (c+s*x, y)], 4), 5.6, 5.6, .8, .7, .55) for x, y in ((14, 180), (9, 183), (3, 184))]
        k.bol(c, 174, 3.4, 3, 7)
    klei_(g, (c-18, 164, c+18, 186), 4, schelp, .4, .34)


@blad(B_53, 'Cartouches', (16, 6), 1545)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9, fig_10, fig_11, fig_12, fig_13, fig_14, fig_15): f(g)
