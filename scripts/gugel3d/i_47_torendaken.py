"""Plaat V·12: torendaken, zeventien torens.

Iedere toren staat vrij om een as op diepte 0. Een zijde wordt één keer getekend en met `wanden` op alle zijden gezet; leien liggen
met `leidak` rij voor rij op rechte en gebogen dakvlakken.
"""
from i_46_erkers import *

B_47 = '080L'
VIER, DWARS, ACHT_8 = (0, 90, 180, 270), (45, 135, 225, 315), tuple(range(0, 360, 45))
T8 = math.tan(math.pi/8)                                               # halve breedte van een zijde van een achtkant, per eenheid afstand


def los_kopie(e): return json.loads(json.dumps(e))


def wanden(g, c, U, doe, hoeken=VIER, u=0.):
    """Teken `doe(h)` met het nulvlak op afstand U voor de as (c, u) en x = 0 in het midden, en zet het op elke zijde (0 = voor, 90 = rechts)."""
    w = Bouw(); w.X = 9e3; doe(Gevel(w, g.H)); r = lambda *v: [round(q, 5) for q in v]
    for e in w.d:
        for a in hoeken: t = math.radians(a); p, s = math.cos(t), math.sin(t); g.b.d.append({'g': [los_kopie(e)], 'm': r(p, -s, 0, c+s*U, s, p, 0, -u-p*U, 0, 0, 1, 0)})


def straal(g, c, doe, hoeken=DWARS, u=0.):
    """Teken `doe(h)` in het staande vlak door de as: x is de afstand tot de as, voor elke hoek."""
    w = Bouw(); w.X = 9e3; doe(Gevel(w, g.H))
    for e in w.d:
        for a in hoeken: t = math.radians(a); p, s = math.cos(t), math.sin(t); g.b.d.append({'g': [los_kopie(e)], 'm': [round(q, 5) for q in (s, p, 0, c, -p, s, 0, -u, 0, 0, 1, 0)]})


def romp(g, c, n, P, mat=N, draai=0, u=0., hol=None):
    """Een regelmatig veelhoekig lichaam: P = [(afstand van de zijde tot de as, y), ...] van boven naar beneden, een lijst daarin vloeit; met `hol` een ring van die dikte."""
    q = [(max(r, .02), y) for r, y in omtreklijn(P)][::-1]; R = max(4., sum(r for r, _ in q)/len(q)); k = 1/math.cos(math.pi/n)
    weg = [v for i in range(n) for a in [math.radians(draai+180/n-i*360/n)] for v in (round(c+R*k*math.sin(a), 3), round(-u-R*k*math.cos(a), 3))]
    i = [(.02, q[-1][1]), (.02, q[0][1])] if hol is None else [(q[-1][0]-hol, q[-1][1]), (q[0][0]-hol, q[0][1])]; d = [(r-R, g.H-y) for r, y in q+i]; d = [e for j, e in enumerate(d) if math.dist(e, d[j-1]) > .004]
    g.zet(mat, 5, weg, 1, [round(v, 3) for e in d for v in e])


def acht_(P): return [(r, r*T8, y) for r, y in omtreklijn(P)]


def vier_(P): return [(r, r, y) for r, y in omtreklijn(P)]


LEIVORM = {
    'ruit': lambda b, h, e: [(0, -h+e), (b/2-e, 0), (0, h-e), (-b/2+e, 0)], 'recht': lambda b, h, e: [(-b/2+e, e), (b/2-e, e), (b/2-e, h), (-b/2+e, h)],
    'rond': lambda b, h, e: [(-b/2+e, h), (-b/2+e, h*.45), (-b*.3, h*.12), (0, e), (b*.3, h*.12), (b/2-e, h*.45), (b/2-e, h)],
    'schub': lambda b, h, e: [(-b/2+e, h), *[(-(b/2-e)*math.cos(math.pi*i/8), h*.62-(h*.62-e)*math.sin(math.pi*i/8)) for i in range(9)], (b/2-e, h)]}


def vloer_47(g, v, y0, y1, c, mat=N):
    """Een vlakke plaat met plattegrond v = (x vanaf de as, diepte) tussen de hoogten y0 en y1."""
    [g.zet(mat, 2, round(g.H-y1, 2), round(g.H-y0, 2), [round(w, 2) for x, y in list(p.exterior.coords)[:-1] for w in (x+c, y)]) for p in zonder_gaten(v)]


def console_47(h, X, P, b=3., mat=N):
    """Kraagstukken op de harten X: P = [(uit, y), ...] is de doorsnede, een lijst daarin vloeit."""
    q = Polygon(vl(*P)); [zij_(h, x+b/2, 0, lambda k: k.vlak(Polygon([(-u, y) for u, y in list(q.exterior.coords)[:-1]]), 0, b, mat)) for x in X]


def ruitpatroon(b, h, net=ZWART, veld_=LEI, dik=.2):
    """Een net van donkere ruiten over een leiendak."""
    return lambda x, y: net if abs(abs((x/b) % 1-.5)*2+abs((y/h) % 1-.5)*2-1) < dik else veld_


def zigzag(b, h, y0=0., net=ZWART, veld_=LEI, deel=.42):
    """Zigzagbanden over een leiendak."""
    return lambda x, y: net if ((y-y0)/h+abs((x/b) % 1-.5)*b/h) % 1 < deel else veld_


def haak_47(g, c, P, r0, r1, hoeken=VIER, u=0., mat=STAAL):
    """Een gesmede krul P = [(afstand tot de as, y), ...] in de staande vlakken door de as."""
    straal(g, c, lambda h: steel(h, vloei(P, 4), r0, r1, 0, 1, mat), hoeken, u)


def spits_7(g, c):
    spil_47(g, c, [(.4, 585.6), (1.4, 587), (1.2, 588.8), (.5, 590), (.5, 609), (1.8, 610), (.8, 612.6), (.8, 624), (1.1, 628), (1, 634), (3, 637.6), (1, 643.6), (1, 644.6), (3.4, 646), (1, 647), (1, 648), (3.2, 651), (1, 653.6), (1.5, 657), (4, 659), (3, 662), (1.7, 665)])
    v = lambda *p: Polygon([(c+x, y) for x, y in p]); w = lambda b, *p: LineString([(c+x, y) for x, y in vloei(p, 4)]).buffer(b/2)   # de windwijzer: een draak tussen twee pijlen
    vaantje(g, c, unary_union([box(c-13, 598.4, c+25, 599.6), v((-17.6, 599), (-14, 597.6), (-12.6, 594.6), (-11, 597.6), (-11, 600.4), (-14, 600.4)), Point(c-14, 602).buffer(1.2), v((25.6, 599), (21, 597.6), (19.6, 599), (21, 600.4)), box(c-1, 607.4, c+26, 608.6), v((27, 608), (22, 606.2), (20.4, 608), (22, 609.8)),
        v((-2, 599), (4, 597.8), (8, 598.4), (12, 597.6), (17, 598.6), (13, 601.4), (12, 605), (8, 606.6), (5, 604.4), (0, 605)), Point(c+3, 596.6).buffer(1.5), Point(c+3.4, 607.6).buffer(2), Point(c+15.4, 607.6).buffer(1.9), Point(c+7, 612.4).buffer(1.9), Point(c+11.4, 612.4).buffer(1.9), box(c+8.2, 604, c+9.6, 612),
        w(1.4, (0, 599.6), (-3.4, 601.6), (-4.2, 605), (-1, 608)), w(1.5, (9, 599), (9.6, 595), (12.6, 592.4)), w(1.3, (9.6, 595), (8, 593), (6.6, 592.4)), w(1.4, (11, 602), (14, 603.4), (15.6, 602.4)), w(1.3, (13, 600), (16.4, 598), (15.6, 595.6))]), 1)
    haak_47(g, c, [(.6, 627.6), (2.4, 627.4), (3, 625.6), (2, 623.4)], .8, .4); haak_47(g, c, [(.6, 628.4), (3, 628), (4.2, 630), (2.8, 631.6), (2, 630.4)], .6, .45); haak_47(g, c, [(1, 637.6), (5, 637.4), (8.6, 638.6), (8.6, 641.6), (6, 642.4), (4.6, 640.6), (6, 639.6)], .8, .45); haak_47(g, c, [(4, 637.6), (4.8, 634.4), (7, 633.6), (7.6, 636)], .5, .4)
    haak_47(g, c, [(1, 659.6), (5, 660), (8.8, 660)], 1.1, .8); straal(g, c, lambda h: gedraaid(h, 8.9, 0, [(.4, 657.6), (.9, 659), (1, 660), (.9, 661), (.4, 662.4)], None, 0, STAAL), VIER); haak_47(g, c, [(4, 678), (6.2, 676.6), (5.2, 674), (5, 672), (7, 671.6)], .7, .5)
    romp(g, c, 4, [(1.7, 664.6), (4, 678.4), (4.8, 681), (6.6, 684), (7.5, 685.6), (6.2, 688.4), (6.6, 690.4)], LOOD)


def klok_7(h, y, r):
    """De wijzerplaat met ringen, cijfers en wijzers in een vierkante lijst."""
    V = box(-r-1.6, y-r-1, r+1.6, y+r+1); h.vlak(V, .4, 1, MORTEL); rand_(h, V, [(0, 0), (0, 1.8), (1.2, 1.8), (1.2, 2.6), (3.4, 2.6), (3.4, 0)], .4, 0, N, 1)
    for i in range(9): h.vlak((-18+i*4.5-1.3, y-r-3.4, -18+i*4.5+1.3, y-r-2), 3.6, 0); h.vlak((-18+i*4.5-1.3, y+r+2, -18+i*4.5+1.3, y+r+3.4), 3.6, 0)
    schijf(h, 0, y, [(r+.2, .4), (r+.2, 2.2), (r-1, 2.6), (r-1.8, 1.6), (r-2.4, 2.4), (r-3.2, 1.2)], 0, N, 1); h.vlak(Point(0, y).buffer(r-3, 24), 1., 0, ZWART); schijf(h, 0, y, [(r*.48, .9), (r*.48, 1.6), (r*.4, 1.6), (r*.38, .9)], 0, N, 0)
    for s in (1, -1):
        for t in (1, -1): plaatje(h, Polygon([(s*(r+1), y+t*(r+.6)), (s*(r-4.6), y+t*(r+.6)), (s*(r-1.8), y+t*(r-1.8)), (s*(r+1), y+t*(r-4.6))]), 1.2, .9, N)
    for i in range(12):
        def cijfer(i=i):
            for d in ((0,) if i in (1, 5, 9) else (-.7, .7)): plaatje(h, box(d-.32, y-r+3.8, d+.32, y-r+8.6), .5, 1.2, KOPS)
        rondom(h, 0, y, 30*i, cijfer)
    rondom(h, 0, y, 330, lambda: plaatje(h, Polygon([(-.8, y+3), (.8, y+3), (.35, y-13), (-.35, y-13)]), .5, 1.9, GEEL)); rondom(h, 0, y, 65, lambda: plaatje(h, Polygon([(-1, y+2.4), (1, y+2.4), (.5, y-9), (-.5, y-9)]), .5, 1.6, GEEL)); bol(h, 0, y, 1.3, 1.3, hoog=1, uit=2, mat=GEEL)


def fig_7(g):
    c = 283.7; spits_7(g, c); naald, voet = [(6.6, 6.6, 690), (43.8, 43.8, 863)], [(43.8, 43.8, 863), (63, 63, 876.4)]
    leidak(g, c, naald, 4.6, 2.9, 'recht', dik=.6, tint=ruitpatroon(27, 40)); leidak(g, c, voet, 4.6, 2.7, 'recht', dik=.6, tint=zigzag(15, 12)); dakrib(g, c, naald, 1.2, r1=1.); dakrib(g, c, voet, 1.2)

    def kapel(h):
        schuin(h, Polygon([(-6.4, 750.4), (0, 737.4), (6.4, 750.4)]), (737.4, 7.4), (750.4, -1), 14, LEI); schuin(h, Polygon([(-4.4, 750.2), (0, 741.2), (4.4, 750.2)]), (737.4, 7.8), (750.4, -.6), 2, N); schuin(h, poort(-2.2, 2.2, 750.4, 747.6), (737.4, 7.6), (750.4, -.2), 1, ZWART)
        spil_47(h, 0, [(.3, 721), (1, 722), (.4, 723.4), (.5, 728), (1, 731), (.5, 732), (.5, 734), (2, 735), (.7, 736.4), (.8, 741)], 1); haak_47(h, 0, [(.4, 729.4), (2.4, 728.6), (3, 731), (1.6, 731.6)], .6, .4, VIER, 1)
    wanden(g, c, 21, kapel)

    def huis(h):
        dak = [[(1, 803), (2.4, 812), (4.8, 822), (7.8, 831.6), (11.2, 837.8)]]; spil_47(h, 0, [(.3, 781), (1, 782), (.5, 783.4), (.5, 789), (1.4, 791.6), (.6, 794), (.6, 798), (1.3, 799.4), (.8, 803.6)], -.6); haak_47(h, 0, [(.4, 790.6), (3, 790), (4.4, 792), (3.2, 794.4), (1.8, 793)], .7, .45, VIER, -.6); haak_47(h, 0, [(.4, 801), (5, 801)], .8, .9, VIER, -.6)
        romp(h, 0, 4, [*dak, (11.4, 839.2), (8.8, 841.4), (7.4, 842)], LEI, 0, -.6); leidak(h, 0, vier_(dak), 3.4, 2.6, 'schub', LEI, VIER, -.6, .5, .1, onder=0)
        p = poort(-4.2, 4.2, 860.6, 848.6); h.vlak((-7.4, 841, 7.4, 863.4), 0, 16, N, [p]); h.vlak(p.buffer(.2), -1.8, 3, ZWART); h.lijst([(-4.2, 860.6), (-4.2, 848.6), *cirkelboog(0, 848.6, 4.2, 180, 0, stap=9), (4.2, 848.6), (4.2, 860.6)], [(0, -1), (0, .5), (1.4, .5), (1.5, 0)], 0, 0, N, 1)
        omtrek(h, -7.4, 7.4, 0, 16, [(1, 848), (1, 849.6), (0, 850)]); omtrek(h, -7.4, 7.4, 0, 12, [(0, 860.4), (1.4, 861), (1.4, 863), (0, 863.6)])
    wanden(g, c, 52.8, huis)
    romp(g, c, 4, [(62.6, 876), (63.6, 877), (62.4, 879.4), (56.6, 880.4), (55.6, 888), (54.8, 889), (54.8, 892.4), (52.8, 893), (52.8, 942.6), (62.4, 943.4), (62.6, 946), (58, 947.6), (56.6, 949.6), (53.4, 951.6), (52.8, 952)]); klos = [(9.6, 879.6), [(9.6, 881), (7, 884), (4, 887), (3, 893.6)], (-.6, 893.6), (-.6, 879.6)]

    def uurwerk(h):
        klok_7(h, 916.4, 19.4); [bol(h, -51.4+4.28*i, 884.4, 1.3, 1.6, hoog=1.2, uit=2.4) for i in range(25)]
        for s in (1, -1):
            h.vlak((min(s*49.6, s*44.6), 896, max(s*49.6, s*44.6), 938.6), 1.4, 1); omtrek(h, *sorted((s*50.8, s*43.8)), -1.4, 1, [(1, 893), (1, 895), (0, 896.4)]); h.vlak((min(s*23.8, s*29.6), 896, max(s*23.8, s*29.6), 938.6), 1.4, 1); omtrek(h, *sorted((s*23.2, s*30.2)), -1.4, 1, [(1, 893), (1, 895), (0, 896.4)])
            for a, e in ((43.4, 51.2), (22.8, 30.6)): h.vlak((min(s*a, s*e), 938.4, max(s*a, s*e), 943), 2.2, 1)
            beeld_(h, s*39.4, 893.6, 942.6, 2, s, 'krul', (((-.2, .16), (-.09, .04)), ((.2, .16), (.09, .04))), .1, s, 1); console_47(h, (s*39.4,), klos, 7); omtrek(h, s*39.4-7.4, s*39.4+7.4, -6, 1, [(1, 951), (0, 953), (0, 956), (-2.4, 960.6)])
        h.vlak((-31, 951.6, 31, 953), .8, 1)
    wanden(g, c, 52.8, uurwerk); metsel4(g, c, 53, 952, 961, 1, 17.6, mat=N, d=1.2); metsel4(g, c, 53, 961, 966.6, 1, 17.6, mat=N, d=1.2); romp(g, c, 4, [(52, 951), (52, 968)], MORTEL)
    luifel = [(53, 53, 966.4), (91.4, 91.4, 989.6)]; leidak(g, c, luifel, 4.6, 2.9, 'recht', dik=.6, tint=zigzag(19, 14)); dakrib(g, c, luifel, 1.2); R, L = 78.6, 17.4
    romp(g, c, 4, [(91.4, 989.4), (92, 990.6), (91.4, 992.6), (88.6, 993.4), (88, 995), [(87.8, 995.2), (84, 997), (82, 999.4)], (80.4, 999.6), (80.4, 1003.2), (81, 1003.8), (79.4, 1005.4)]); harten = [L*k for k in range(-3, 4)]; gat = unary_union([poort(x-6.4, x+6.4, 1032, 1018.6) for x in harten]+[box(-60.4, 1029.6, 60.4, 1053.6), *[box(min(s*69, s*76), 1030, max(s*69, s*76), 1051) for s in (1, -1)]])

    def galerij(h):
        [h.vlak((-R+i*4.36, 999.8, -R+i*4.36+2.2, 1003), 3.4, -1.6) for i in range(37)]; h.vlak((-R, 1005, R, 1054), -.5, 5, MORTEL, [gat]); h.baksteen((-R, 1005.2, R-4, 1024.2), 5, 11, [gat.buffer(.3)], 0, .5, N, .6, rest=.06); h.vlak(gat.intersection(box(-R, 1024, R, 1060)).union(box(-R, 1024.2, R, 1054)).difference(gat), 0, .6)
        ring_ = unary_union([Point(x, 1018.6).buffer(8.9, 24).difference(Point(x, 1018.6).buffer(6.4, 24)).intersection(box(-90, 1000, 90, 1020.6)) for x in harten]); [plaatje(h, q, 1.6, .5, N) for q in delen(ring_.difference(unary_union([Point(x, 1018.6).buffer(6.4, 24) for x in harten])))]
        for x in [L*(k+.5) for k in range(-4, 4)]: gedraaid(h, x, -2.4, [(3, 1027), (3, 1029), [(2.6, 1029.4), (1.6, 1032.6)], (2, 1033), (2, 1033.8), (1.5, 1034.2), (1.5, 1049.4), (2.2, 1050), (2.2, 1051), (1.8, 1051.4), (2.6, 1052), (2.6, 1053.8)])
        for s in (1, -1): omtrek(h, min(s*R, s*60.6), max(s*R, s*60.6), 0, 5, [(2.2, 1024), (2.2, 1026.4), (.6, 1027.6), (0, 1028)], int(s > 0), int(s < 0)); h.vlak((min(s*69, s*76), 1030, max(s*69, s*76), 1051), -1.6, 3, MORTEL)
    wanden(g, c, R, galerij); romp(g, c, 4, [(63, 1004), (63, 1055)], ZWART); romp(g, c, 4, [(R, 1053.6), (81, 1054.4), (81.6, 1056), (81, 1057.8), (79.4, 1058.6), (R, 1059.4), (R, 1068), (80.6, 1068.6), (80.6, 1070.4), (R, 1071), (R, 1071.4)])
    kraag = [(0, 1071), (0, 1086), (-2, 1087.4), [(-2.4, 1088), (-3, 1092), (-6, 1094.6)], (-6, 1096), [(-6.4, 1096.4), (-8, 1101), (-13, 1106)], (-14.8, 1110), (-16, 1110), (-16, 1071)]

    def onder(h):
        gat_ = [poort(x-6.4, x+6.4, 1090, 1083) for x in harten]; h.vlak((-R, 1071, R, 1085.6), 0, 4, N, gat_); [h.boogstenen(x, 1083, 6.4, 8.6, 7, .8, 1, 179, .4, N, 1) for x in harten]; h.baksteen((-R, 1071.4, -61.6, 1084), 3, 9, (), .4, .5, N, 1, rest=.05); h.baksteen((61.6, 1071.4, R, 1084), 3, 9, (), .4, .5, N, 1, rest=.05); console_47(h, [L*(k+.5) for k in range(-4, 4)], kraag, 4.4)
        h.baksteen((-R, 1059.6, R-2, 1068), 2, 13, (), .9, .5, N, 1.6, rest=.05)
    wanden(g, c, R, onder); wanden(g, c, 0, lambda h: romp(h, -69.6, 4, [(9, 1084), (9.8, 1084.8), (9.8, 1087), (8, 1090), (6, 1091), (5, 1097), (3, 1100), (2.4, 1104), (.6, 1107)], N, 0, 69.6)); romp(g, c, 4, [(63.6, 1071), (63.6, 1110), (65.6, 1110.6), (65.6, 1116.6), (64, 1117.4), (62.6, 1117.6), (62.6, 1172)]); metsel4(g, c, 64, 1117.6, 1172, 8, 17, mat=N, d=1.6)


def fig_8(g):
    c = 414.4; W, K, Z = 17.4, 50.4, 34.; plan_ = unary_union([box(-Z, -Z, Z, Z), box(-K, -W, K, W), box(-W, -K, W, K)]); r8 = [(4.6, 562), (20.4, 640), (40, 680)]
    spil_47(g, c, [(.3, 500), (.7, 502), (.7, 536)]); vaantje(g, c, unary_union([Point(c, 515).buffer(4.8).difference(Point(c, 515).buffer(3.2)), Point(c-6, 515.4).buffer(1.6), Polygon([(c+4, 512.6), (c+11, 512.4), (c+15.4, 509), (c+16, 512.4), (c+11, 514.8), (c+4, 514.8)]), Point(c+3.4, 515.4).buffer(1.6), LineString(vloei([(c+4, 517), (c+7.4, 518), (c+8.6, 521)], 4)).buffer(.8)]), .9)
    haak_47(g, c, [(.6, 530), (3, 527.4), (5.4, 528.4), (6.4, 530.6), (5, 531)], .8, .5); haak_47(g, c, [(4.4, 527.8), (6.6, 527.6), (7, 526)], .5, .4)
    romp(g, c, 4, [(.8, 535.6), (4.4, 536.6), (4.6, 538.4), (2, 540.6), (2.4, 548), (3.6, 548.6), (3.6, 550), (3, 551), (3.8, 559.6), (4.4, 560), (4.6, 561.4), (4.4, 565)], LOOD); leidak(g, c, vier_(r8), 5.4, 3.4, 'schub', dik=.6); dakrib(g, c, vier_(r8), .8, LOOD)
    vleugel = [(0, 58.6, 640), (25.4, 58.6, 681)]; leidak(g, c, vleugel, 5.4, 3.4, 'schub', dik=.6)
    stijl = lambda h, x, u: blokje(h, x, u, 1.6, 683, 742, HOUT)

    def hek(k, L):                                                      # tussen twee stijlen: gebogen kruisen onder een leuning
        x0, x1 = 1.6, L-1.6; w = x1-x0; k.vlak((0, 718, L, 720.8), 1.1, 1.1, HOUT); X = lambda *p: LineString(vloei([(x0+a*w, y) for a, y in p], 5)).buffer(1.05).intersection(box(x0, 720.8, x1, 738.4))
        plaatje(k, unary_union([X((0, 721), (.17, 726.6), (.5, 729.6), (.83, 726.6), (1, 721)), X((0, 738.2), (.17, 732.6), (.5, 729.6), (.83, 732.6), (1, 738.2))]), 1.3, 0, HOUT)

    def schot(k, L):
        n = max(1, round((L-3.2)/2.5)); w = (L-3.2)/n
        for i in range(n): x = 1.6+w*i; k.vlak([(x+.1, 684), (x+w-.1, 684), (x+w-.1, 699.4), (x+w/2, 701.2), (x+.1, 699.4)], .5, .5, HOUT)

    def arm(h):
        top = K+8; [h.vlak(Polygon([(-26.2, 683), (0, 640.6-d), (26.2, 683), (26.2-b, 683), (0, 640.6-d+b*1.62), (-26.2+b, 683)]), top+u, 2.2-top, HOUT) for b, d, u in ((3.2, 1.6, .4), (1.6, 1.8, 1.2))]; tri = Polygon([(-21, 686), (0, 652), (21, 686)])
        for i in range(17): p = box(-20.4+i*2.4, 650, -18.2+i*2.4, 684).intersection(tri); p.is_empty or h.vlak(p, K+5+(i % 2)*.5, -K-3, HOUT)
        h.vlak(tri, K+4.4, -K-2.4, HOUT); h.vlak([(-3.6, 686), (0, 678.6), (3.6, 686)], K+6.4, -K-4, WIT); [bol(h, x, 685, 1.1, 1.1, hoog=1, uit=K+5.6, mat=WIT) for x in (-14, -9, 9, 14)]; h.vlak((-W-1.6, 686, W+1.6, 690.6), K+6, -K+1.6, HOUT); console_47(h, (-W, 0, W), [(K+6.4, 690), [(K+6, 691), (K+4, 693), (K+3.4, 696), (K+1, 700)], (K, 700), (K, 690)], 2.6, HOUT)
        op_vlak(h, (-W, K), (0, K), hek); op_vlak(h, (0, K), (W, K), hek); stijl(h, 0, K); stijl(h, W, K); stijl(h, -W, K); stijl(h, Z, Z)
        for p, q in (((W, K), (W, Z)), ((W, Z), (Z, Z)), ((-Z, Z), (-W, Z)), ((-W, Z), (-W, K))): op_vlak(h, p, q, hek); op_vlak(h, p, q, schot)
        spil_47(h, 0, [(.2, 622.6), (.8, 628), (3.2, 629.6), (3, 631), (1, 632.6), (1.2, 641)], K+7, HOUT)
        console_47(h, (-W, 0, W), [(K, 741), [(K-.4, 742), (K-3, 744.6), (K-5, 745)], [(K-5.4, 745.4), (K-8, 748.4), (K-12, 749.6)], [(K-12.4, 750), (33.6, 751), (32.6, 754.4)], (31, 754.4), (31, 741)], 3.6, HOUT); console_47(h, (-30, 30), [(35, 741), [(35, 748), (34, 752), (33, 754.4)], (31, 754.4), (31, 741)], 4.4, HOUT)
    wanden(g, c, 0, arm); ringlijst(g, plan_, [(-1.6, 680.6), (2, 681), (2, 683.6), (-1.6, 684.4)], HOUT, 3, c); ringlijst(g, plan_, [(1.6, 738), (1.6, 740.6), (2.4, 741), (2.4, 742.4), (.6, 743)], HOUT, 3, c); vloer_47(g, plan_, 739, 742.4, c, HOUT); vloer_47(g, plan_, 681, 683, c, HOUT)
    romp(g, c, 4, [(32, 742), (32.4, 754), (35, 816)], MORTEL); gat = box(-3.4, 769.6, 3.4, 790)

    def muur(h, f): h.baksteen((-36, 743, 36, 816), 17, 13, [box(-6.6, 765.6, 6.6, 794.4)], 0, .4, N, 1, buiten=Polygon([(-32.6, 743), (32.6, 743), (35.5, 816), (-35.5, 816)]), rest=.05); h.vlak((-6.6, 765.6, 6.6, 794.4), .3, 1, N, [gat]); h.vlak(gat.buffer(.2), -.2, 1, ZWART); h.vlak((-7, 766, 7, 768.6), 1.2, 1); h.vlak((-6.6, 791, 6.6, 793.6), 1.6, 1)
    schuinvlak(g, c, (32.6, 743), (35.5, 816), muur)


def fig_10(g):
    c = 701.2; dak = [(2.4, 584), (6.7, 600), (10.8, 620), [(17.6, 640), (23.4, 655), (30, 667)], (44, 680.6)]
    spil_47(g, c, [(.2, 523), (.7, 530), (.8, 541), (2.6, 543.6), (.9, 546.6), (.8, 551), (1.6, 553), (.7, 555), (.7, 559), (2.6, 562.6), (.7, 567), (.9, 570)]); haak_47(g, c, [(.6, 548.6), (5, 549), (8.4, 547), (9.2, 543.6)], 1.2, .5, (90, -90)); haak_47(g, c, [(.6, 555), (3.4, 553), (4.6, 550)], .8, .5, (90, -90))
    romp(g, c, 4, [(.8, 569.6), (2.4, 571), (4.8, 573.4), (4.6, 575), (2.2, 577.4), (1.8, 578.4), (2.5, 584.4)], LOOD); leidak(g, c, vier_(dak), 4.6, 3.5, 'schub', dik=.6); dakrib(g, c, vier_(dak), .8)

    def kapel(h):
        kap = [[(.7, 627), (2.2, 637), (4.6, 645.6), (7.6, 650.6)]]; spil_47(h, 0, [(.3, 621), (.7, 623), (1.9, 625), (1.7, 627), (.7, 628.4)], -2); romp(h, 0, 4, [*kap, (7.8, 652), (6, 653.6), (5, 654)], LEI, 0, -2); leidak(h, 0, vier_(kap), 3.2, 2.6, 'schub', LEI, VIER, -2, .5, .1, onder=0)
        h.vlak([(-3.4, 652), (0, 643), (3.4, 652)], -4, 22, LEI); h.vlak((-5, 653, 5, 668), 0, 14, HOUT, [box(-3, 654.4, 3, 665.4)]); h.vlak((-3.2, 654.2, 3.2, 665.6), -1.6, 3, ZWART); h.vlak((-5.6, 665.6, 5.6, 667.4), .8, 1, HOUT); [h.vlak((x-.8, 653.6, x+.8, 665.6), .6, 1, HOUT) for x in (-3.8, 3.8)]
    wanden(g, c, 30, kapel)
    romp(g, c, 4, [(44, 680), (44.4, 681.4), (42, 683), (39.4, 684.6), (36, 686.4), (33.6, 687), (30.8, 687.4), (30.8, 731)], HOUT); X = [-32+12.8*i for i in range(6)]

    def vak(h):
        for i, (a, e) in enumerate(zip(X, X[1:])):
            a, e = a+1.5, e-1.5; m = (a+e)/2; p = poort(a+1.2, e-1.2, 694, 691, 687.8); h.vlak((a, 686.6, e, 692.6), .2, 1, HOUT, [p]); h.vlak(p.buffer(.1), -.8, 1.4, WIT)
            if i == 2: q = box(a+.6, 695, e-.6, 716); h.vlak((a, 694, e, 717), .2, 1, HOUT, [q]); h.vlak(q.buffer(.2), -1., 1.6, ZWART)
            else:
                h.vlak((a, 694, e, 717), -.8, 1.4, WIT); h.vlak((a, 704.2, e, 707), .4, .8, HOUT)
                for y0, y1 in ((695, 704.4), (706.8, 717)): [plaatje(h, LineString([(a-1, u), (e+1, v)]).buffer(.75, cap_style=2).intersection(box(a, y0, e, y1)), .9, -.1, HOUT) for u, v in ((y0, y1), (y1, y0))]
            h.vlak((a, 719, e, 726.6), .1, .8, HOUT); [plaatje(h, ruit4(m+d, 722.8, 1.5, 2.6), .6, .3, WIT) for d in (-2.6, 0, 2.6)]
        for x in X: h.vlak((x-1.5, 684.6, x+1.5, 731), 1, 1, HOUT); console_47(h, (x,), [(1.4, 729), (1.4, 733), [(1.2, 734), (-1, 737), (-3.6, 740)], (-5, 740), (-5, 729)], 3, HOUT)
        for y0, y1, u in ((692, 695, 2.4), (716.6, 719, 1.6), (726.6, 729, 1.8), (729, 732.4, 1.2)): h.vlak((-33.4-u+.6, y0, 33.4+u-.6, y1), u, 1.2, HOUT)
    wanden(g, c, 32.4, vak); romp(g, c, 4, [(33.4, 731), (33.4, 732.6), (28, 733), (28, 772)], MORTEL); metsel4(g, c, 28.8, 733, 772, 11, 9.6, mat=N, d=1, voeg=.4)


def fig_12(g):
    c = 991.7; naald = [(2.4, 522), (3.2, 531), (7.4, 552), (14.6, 591)]; vlucht = [[(14.6, 591), (18, 606), (22.4, 622), (28, 631), (36, 637.6)]]; luifel = [[(26.6, 691), (28.6, 700), (34, 712), (43, 722.6), (53, 732.4), (62, 737.8)]]
    spil_47(g, c, [(.3, 453), (.7, 456), (2, 460), (3, 462.6), (.9, 464), (.9, 484), (3, 486), (1.2, 487.4), (2.6, 489.6), (1, 492), (1, 500), (1.8, 506), (1.4, 508)]); [plaatje(g, box(c-a, y, c+e, y+1.2), .9, 0, STAAL) for a, e, y in ((6, 10, 467), (3, 10, 472))]; plaatje(g, box(c+8.6, 467, c+10, 473), .9, 0, STAAL); vaantje(g, c, box(c+.6, 467.6, c+9.6, 472.6), .4)
    haak_47(g, c, [(.8, 503.6), (3, 499), (6.4, 496.4), (10.6, 493.6)], 1.2, .7); haak_47(g, c, [(6, 496.6), (8, 497.4), (10, 497)], .5, .4); ring(g, c, 511.6, 2.4, 4.2, 1.8, 0)
    romp(g, c, 4, [(1.6, 515.4), (5, 517), (5.4, 518.6), (2.4, 520.4), (2.4, 523)], LOOD); [leidak(g, c, vier_(P), 3.6, 2.7, 'schub', dik=.5, onder=1.5) for P in (naald, vlucht)]; dakrib(g, c, vier_([*naald, *vlucht]), .6)

    def kapel(h):
        kap = [[(1, 590), (3, 600), (5.6, 607), (8.8, 611)]]; h.vlak([(-3.2, 604), (0, 592.6), (3.2, 604)], -1, 16, LEI); romp(h, 0, 4, [*kap, (8.8, 612.2), (6.4, 613)], LEI, 0, -.6); leidak(h, 0, vier_(kap), 3, 2.4, 'schub', LEI, VIER, -.6, .5, .1, onder=0)
        spil_47(h, 0, [(.2, 577.6), (.6, 580), (1.6, 582.8), (.5, 585), (.5, 588), (1, 589.4), (.9, 591)], -.6); haak_47(h, 0, [(.4, 589), (2.6, 588.6), (3.6, 590)], .6, .4, VIER, -.6); p = box(-3.2, 614.6, 3.2, 623); h.vlak((-5.8, 612.4, 5.8, 626), 0, 12, WIT, [p]); h.vlak(p.buffer(.2), -1.4, 3, GLAS)
    wanden(g, c, 22.4, kapel); romp(g, c, 4, [(35.6, 637.4), (36.4, 638.4), (35.8, 640), (23.6, 641), (23.6, 644)], HOUT)

    def open_(h):                                                       # drie stijlen met korbelen boven een dichte borstwering
        for x in (-21.2, 21.2): blokje(h, x, 21.2, 2.5, 642, 690, HOUT)
        blokje(h, 0, 21.2, 2.4, 642, 690, HOUT); h.vlak((-23.7, 640.6, 23.7, 644), 23.6, -18.8, HOUT); h.vlak((-26.4, 668, 26.4, 671), 25.6, -18, HOUT); h.vlak((-24, 671, 24, 688), 21.4, -20, LEI)
        for s in (1, -1):
            for a, e in ((2.4, 1), (18.7, -1)): plaatje(h, Polygon([(s*a, 657), (s*(a+e*1.8), 656.4), *[(s*(a+e*(8.2-6.4*math.cos(t))), 652.4-7.4*math.sin(t)) for t in [math.pi/2*i/8 for i in range(9)]], (s*(a+e*8.2), 643.6), (s*a, 643.6)]), 2.4, 21.2, HOUT)
            for x in (6.6, 10.6, 14.6): [plaatje(h, ruit4(s*x, y, 1.5, 2.4), .6, 21.6, LOOD) for y in (675, 680, 685)]
            omtrek(h, s*21.2-2.6, s*21.2+2.6, -24, -18.4, [(1, 680.6), (1.4, 682), (1, 684), (0, 684.6)], mat=HOUT); omtrek(h, s*21.2-2.6, s*21.2+2.6, -24, -18.4, [(0, 648), (.8, 649), (0, 650)], mat=HOUT); omtrek(h, s*21.2-2.6, s*21.2+2.6, -24, -18.4, [(0, 652.6), (1.8, 653.4), (1.8, 655.6), (0, 657)], mat=HOUT)
        [h.vlak([(x-1.5, 640), (x+1.5, 640), (x+1.2, 642.4), (x-1.2, 642.4)], 33, -30, HOUT) for x in [-31+6.2*i for i in range(11)]]
    wanden(g, c, 0, open_); romp(g, c, 4, [(26.8, 687), (27.6, 688), (27.4, 690), (26.4, 691.4)], HOUT); leidak(g, c, vier_(luifel), 4, 2.9, 'schub', dik=.6); dakrib(g, c, vier_(luifel), .8); romp(g, c, 4, [(25, 691), (30, 712), (56, 738)], HOUT)
    romp(g, c, 4, [(61.6, 737.4), (62.4, 738.4), (61.6, 740.4), (46, 741), (44, 742), (44, 842)], MORTEL); B = 45.2; ramen = (-22, 22); bogen_ = [Point(x, 766).buffer(10.6).intersection(box(-60, 740, 60, 769.4)) for x in ramen]; vrij = bogen_+[box(x-8, 768, x+8, 806) for x in ramen]

    def muur(h):
        for y0, y1, n in ((741, 769, 9), (772.4, 807, 11), (811.6, 842, 10)): h.baksteen((-B, y0, B-1.6, y1), n, 7.6, vrij, 0, .45, BAK, 1.6, rest=.05)
        h.vlak((-B-.4, 769, B-1.6, 772.4), .5, 2, N, [box(x-7, 760, x+7, 780) for x in ramen]); [h.vlak([(x-2.4, 740.6), (x+2.4, 740.6), (x+2, 743.4), (x-2, 743.4)], 13-abs(x)*.01, 2, HOUT) for x in [-54+9*i for i in range(13)]]
        for x in ramen:
            h.boogstenen(x, 766, 7.4, 10.4, 15, .4, 0, 180, .35, BAK, 2); h.vlak(Point(x, 766).buffer(7.4).intersection(box(-60, 740, 60, 768.6)), -.8, 2, BAK)
            v = box(x-4.8, 773.4, x+4.8, 802.6); h.vlak((x-7.6, 768.6, x+7.6, 803.6), .7, 2, N, [v]); h.vlak(v.buffer(.2), -.9, 2, GLAS); h.vlak((x-4.8, 786.6, x+4.8, 789), .3, 1, N); h.vlak((x-9, 803.2, x+9, 806.4), 2, 2); [h.vlak((x-.3, a, x+.3, e), -.4, 1, HOUT) for a, e in ((773.4, 786.6), (789, 802.6))]
        for s in (1, -1): X = s*37.2; vaantje(h, X, unary_union([box(X-.7, 748, X+.7, 768), ruit4(X, 758, 2.6, 5.4), ruit4(X, 751, 1.4, 2.4), ruit4(X, 765, 1.4, 2.4)]), .9, .5)
    wanden(g, c, B, muur); romp(g, c, 4, [(44, 806.8), (46.8, 807.6), (47.6, 809.2), (46.8, 811), (44, 811.8)])


def fig_17(g):
    c = 923.6; q = math.cos(math.pi/8); spits = [(1.3*q, 1190), (10.6*q, 1240), (24.9*q, 1324)]; voet = [(12.4, 12.4, 1308), (36, 36, 1336)]
    lelie = unary_union([Polygon(vloei([(c, 1170.6), (c+1.9, 1174), (c+2, 1177.6), (c+.8, 1183), (c-.8, 1183), (c-2, 1177.6), (c-1.9, 1174), (c, 1170.6)], 4)), *[LineString(vloei([(c+s*.8, 1182.6), (c+s*3, 1179), (c+s*5.6, 1178.6), (c+s*6.6, 1175.6)], 4)).buffer(.9) for s in (1, -1)], *[Point(c+s*4, 1182.6).buffer(1.6) for s in (1, -1)], box(c-4, 1180.4, c+4, 1181.8)]); vaantje(g, c, lelie, 1.4); vaantje_dwars(g, c, lelie, 1.4)
    romp(g, c, 8, [(.7, 1182), (.8, 1185.4), (4.4, 1187), (4.6, 1188.4), (1.8, 1190), (1.3, 1192)], LOOD); leidak(g, c, acht_(spits), 4.4, 4.2, 'schub', LEI, tuple(a+22.5 for a in ACHT_8), dik=.6, rand=.7); dakrib(g, c, acht_(spits), .9, LOOD, ACHT_8, r1=.5); leidak(g, c, voet, 5.2, 4.4, 'schub', dik=.7); dakrib(g, c, voet, .9)
    romp(g, c, 4, [(36, 1335.6), (36.6, 1337), (36, 1339.6), (31, 1340.4), (28.4, 1341), (28.4, 1346)], HOUT)

    def wand(h):
        for s in (1, -1):
            blokje(h, s*25.6, 25.6, 2.9, 1340, 1420, HOUT); omtrek(h, s*25.6-3, s*25.6+3, -28.6, -22.6, [(0, 1351), (1, 1352), (1, 1356), (0, 1357)], mat=HOUT); console_47(h, (s*25.6,), [(35, 1340), [(34.6, 1341.6), (32, 1343), (31, 1346), (28.4, 1348.6)], (27.6, 1348.6), (27.6, 1340)], 4.4, HOUT)
            h.vlak((min(s*18.6, s*21), 1341, max(s*18.6, s*21), 1417), 26.4, -22, HOUT); v = (min(s*3.6, s*18.6), 1347, max(s*3.6, s*18.6), 1393); h.vlak(v, 22.6, -21, ZWART)
            for i in range(9): x0, _, x1, _ = v; op = 1349.6+i*4.9; h.vlak([(x0, op), (x1, op), (x1, op+3.4), (x0, op+3.4)], 24.6, -23.4, HOUT)
            h.vlak((min(s*3.6, s*22.8), 1399, max(s*3.6, s*22.8), 1418), 23.4, -21, WIT); a, e = v[0], v[2]; [plaatje(h, LineString([(a-1, u), (e+1, w)]).buffer(1, cap_style=2).intersection(box(a, 1400, e, 1417.6)), 1.4, 24, HOUT) for u, w in ((1399, 1418), (1418, 1399))]
            for y in range(8): plaatje(h, LineString([(s*20.8, 1361+y*4.4), (s*22.8, 1358.6+y*4.4)]).buffer(.5), 1, 24, HOUT)
        h.vlak((-3.7, 1347, 3.7, 1418), 27, -22, HOUT); h.vlak((-28, 1340.6, 28, 1347.4), 26.6, -22, HOUT); h.vlak((-27, 1393, 27, 1399.4), 27.6, -22, HOUT); h.vlak((-28.6, 1417.4, 28.6, 1424), 28.8, -22, HOUT); [h.vlak((-28+i*2.95, 1424, -28+i*2.95+2.7, 1464-abs(i-9.5)*.2), 26.4+(i % 2)*.5, -22, HOUT) for i in range(19)]; [h.vlak((x-1.6, 1424, x+1.6, 1464), 28.4, -22, HOUT) for x in (-26.8, -18.6, 0, 18.6, 26.8)]
        h.vlak((-28, 1444, 28, 1447), 27.8, -22, HOUT)
    wanden(g, c, 0, wand); schuinnok(g, c, 48, 1417, 1423.4, 46.6, 1464)


def vaantje_dwars(g, c, p, d, u=0., mat=STAAL):
    """Hetzelfde plaatje een kwartslag gedraaid om de as."""
    straal(g, c, lambda h: [plaatje(h, q, d, 0, mat) for q in delen(translate(p, -c, 0))], (0,), u)


def schuinnok(g, c, b, y0, y1, d, onder):
    """Het zadeldak waar een nokruiter uit oprijst: nok langs x van -b tot b, met een loden vorst."""
    leidak(g, c, [(.6, b, y0+1), (d*.6, b, onder)], 6, 4.6, 'recht', LEI, (0, 180), dik=.6); [g.zet(LOOD, 1, round(c-b, 1), round(c+b, 1), [round(v, 2) for q in P for v in q]) for P in ([(-4.2, g.H-y1), (-.8, g.H-y0), (.8, g.H-y0), (4.2, g.H-y1), (3, g.H-y1), (0, g.H-y0-2), (-3, g.H-y1)],)]; regel_(g, c-b, c+b, 0, 1.1, [(.3, y0-1.4), (1.1, y0-.4), (.3, y0+.8)], 0, LOOD)


def leidak(g, c, P, b, h, vorm='ruit', mat=LEI, hoeken=VIER, u=0., dik=.7, rand=0., voeg=.12, onder=1.5, fase=0, tint=None):
    """Leien op een dakvlak: P = [(afstand tot de as, halve breedte, y), ...] van boven naar beneden, recht of gebogen. Elke rij is een plat strookje dat
    het vlak raakt; rijen in hetzelfde rechte vlak vormen samen één onderdeel. `onder` is de dikte van het beschot, 0 laat het weg; `tint(x, y)` kiest het materiaal per lei."""
    Q = P[::-1]; S = [0.]
    for a, e in zip(Q, Q[1:]): S.append(S[-1]+math.hypot(a[0]-e[0], a[2]-e[2]))
    op = lambda s, i: float(np.interp(s, S, [q[i] for q in Q])); ruit_ = vorm == 'ruit'; vlak = {}; n = int(S[-1]/h)+1
    for j in range(n+(1 if ruit_ else 0)):
        s = j*h; m = min(max(s+(0 if ruit_ else h/2), .3), S[-1]-.3); i = max(k for k in range(len(S)-1) if S[k] <= m); (r0, _, y0), (r1, _, y1) = Q[i], Q[i+1]; l = S[i+1]-S[i]
        if l > 1.6*h: sleutel = ('recht', i); ty, tz, s0, ro, zo = (r0-r1)/l, (y0-y1)/l, S[i], r0, g.H-y0
        else:
            A, E = max(m-h/2, 0), min(m+h/2, S[-1]); l = E-A; sleutel = ('rij', j); ty, tz, s0, ro, zo = (op(A, 0)-op(E, 0))/l, (op(A, 2)-op(E, 2))/l, A, op(A, 0), g.H-op(A, 2)
            l = math.hypot(ty, tz); ty /= l; tz /= l
        lo, hi = max(s-(h if ruit_ else 0), 0), min(s+h, S[-1])
        if hi-lo < .25: continue
        knik = [lo, *[v for v in S if lo < v < hi], hi]; W = lambda v: max(op(v, 1)-rand, .05); vak = Polygon([(-W(v), v-s0) for v in knik]+[(W(v), v-s0) for v in knik[::-1]]); w = W(lo); k = (dik-.1)/(hi-lo)
        for x in range(-int(w/b)-1, int(w/b)+2):
            X = (x+(.5 if (j+fase) % 2 else 0))*b; M = tint(X, op(min(s+h/2, S[-1]), 2)) if tint else mat
            for d in delen(Polygon([(X+a, s-s0+e) for a, e in LEIVORM[vorm](b, h, voeg)]).intersection(vak).buffer(0)):
                if d.area > .12: vlak.setdefault(sleutel, [(ty, tz, ro, zo), []])[1].append([M, 0, round(-dik-k*(lo-s0), 3), .3, [round(v, 2) for q in list(d.exterior.coords)[:-1] for v in q], round(k, 5), 0, 1])
    if onder:
        for i, ((r0, w0, y0), (r1, w1, y1)) in enumerate(zip(Q, Q[1:])):
            l = S[i+1]-S[i]
            if l > 1.6*h: vlak.setdefault(('recht', i), [((r0-r1)/l, (y0-y1)/l, r0, g.H-y0), []])[1].append([mat, 0, 0, onder, [round(v, 2) for v in (-w0, 0, w0, 0, w1, l, -w1, l)]])
    for (ty, tz, ro, zo), l in vlak.values():
        for a in hoeken: t = math.radians(a); p, s = math.cos(t), math.sin(t); g.b.d.append({'g': los_kopie(l), 'm': [round(v, 5) for v in (p, -s*tz, -s*ty, c+s*ro, s, p*tz, p*ty, -p*ro-u, 0, -ty, tz, zo)]})


def dakrib(g, c, P, r=.8, mat=LOOD, hoeken=DWARS, u=0., r1=None):
    """Een ronde rib op de hoekkepers: P zoals bij `leidak`."""
    straal(g, c, lambda h: steel(h, [(math.hypot(a, w), y) for a, w, y in P[::-1]], r, r1 or r, 0, 1, mat), hoeken, u)


def stok(g, A, B, r=.8, r1=None, mat=LOOD):
    """Een ronde staaf tussen twee punten (x, uit, y) in de ruimte."""
    op_vlak(g, A[:2], B[:2] if math.dist(A[:2], B[:2]) > .05 else (A[0]+1, A[1]), lambda h, L: steel(h, [(0, A[2]), (L if math.dist(A[:2], B[:2]) > .05 else 0, B[2])], r, r1 or r, 0, 1, mat))


def metsel4(g, c, U, y0, y1, lagen_, strek, gaten=(), mat=BAK, d=4., voeg=.5, hoeken=VIER, u=0.):
    """Metselwerk om een vierkante toren: elke zijde loopt links door tot de hoek en stoot rechts tegen de volgende."""
    wanden(g, c, U, lambda h: h.baksteen((-U, y0, U-d, y1), lagen_, strek, gaten, 0, voeg, mat, d, rest=.05), hoeken, u)


def schuinvlak(g, c, A, E, doe, hoeken=VIER, u=0.):
    """Teken op het hellende vlak van A = (afstand, y) boven naar E = (afstand, y) onder: `doe(h, f)`, waarbij f een vorm uit het vooraanzicht op het vlak legt."""
    l = math.hypot(E[0]-A[0], E[1]-A[1]); k = l/(E[1]-A[1]); ty, tz = (E[0]-A[0])/l, (E[1]-A[1])/l; w = Bouw(); w.X = 9e3; doe(Gevel(w, g.H), lambda p: schaal(p, 1, k, origin=(0, E[1]))); z = g.H-E[1]
    for e in w.d:                                                       # plaatselijk (x, diepte, hoogte boven de voet)
        for a in hoeken: t = math.radians(a); p, s = math.cos(t), math.sin(t); g.b.d.append({'g': [los_kopie(e)], 'm': [round(v, 5) for v in (p, -s*tz, -s*ty, c+s*E[0]+s*ty*z, s, p*tz, p*ty, -p*E[0]-u-p*ty*z, 0, -ty, tz, z-tz*z)]})


def weg_47(v):
    """Een plattegrond (x, diepte) als gesloten pad met de leden naar buiten."""
    from shapely.geometry.polygon import orient
    return list(orient(v.simplify(.01), -1).exterior.coords)[:-1]


def ringlijst(g, v, P, mat=N, dik=4., c=0.):
    """Een gesloten lijst om de plattegrond v: P = [(uitsprong, y), ...] van boven naar beneden, hol van binnen."""
    q = [(a, y) for a, y in omtreklijn(P)][::-1]; d = q+[(-dik, q[-1][1]), (-dik, q[0][1])]; g.zet(mat, 5, [round(w, 2) for x, y in weg_47(v) for w in (x+c, y)], 1, [round(w, 2) for a, y in d for w in (a, g.H-y)])


def stapel(h, x0, x1, u0, u1, Y, mat=N, voeg=.5, kern=MORTEL):
    """Gestapelde blokken van diepte u0 tot voorvlak u1, met verdiepte voegen op de hoogten Y."""
    [h.vlak((x0, a+voeg/2, x1, b-voeg/2), u1, -u0, mat) for a, b in zip(Y, Y[1:])]; h.vlak((x0+.5, Y[0]+.1, x1-.5, Y[-1]-.1), u1-.5, -u0-.5, kern)


def dakhuis(h, b, yn, yg, y1, d, ruimte, dak=LEI, mat=N, t=1., over=1., roe=(1, 1), rond=1, lijst=.9):
    """Een dakkapel met een zadeldakje: nok yn, goot yg, voet y1, `d` diep; ruimte = (halve breedte, bovenkant) van het venster tot de voet."""
    w, yt = ruimte; p = poort(-w, w, y1-1.4, yt+w, yt) if rond else box(-w, yt, w, y1-1.4); k = (yg-yn)/b
    h.vlak([(-b, y1), (-b, yg), (0, yn), (b, yg), (b, y1)], 0, d, mat, [p]); h.vlak(p.buffer(.2), -1.4, 2.4, GLAS); h.vlak(p.buffer(lijst, join_style=2).intersection(box(-99, 0, 99, y1-1.4)), .5, .4, mat, [p]); h.vlak((-w-1.2, y1-1.6, w+1.2, y1), 1, 1.4, mat)
    o = b+over; h.vlak([(-o, yn+k*o), (0, yn), (o, yn+k*o), (o, yn+k*o-t*1.3), (0, yn-t*1.6), (-o, yn+k*o-t*1.3)], over, d, dak)
    if roe[0]*roe[1] > 1: [plaatje(h, q, .6, -1, HOUT) for q in delen(unary_union([box(-w+2*w*i/roe[0]-.25, 0, -w+2*w*i/roe[0]+.25, 9e3) for i in range(1, roe[0])]+[box(-w, yt+(y1-yt)*i/roe[1]-.25, w, yt+(y1-yt)*i/roe[1]+.25) for i in range(1, roe[1])]).intersection(p))]


def kruisje(h, y, r, mat=STAAL, u=0.):
    """Een smeedijzeren lelie op een spil."""
    for a in (0, 90): straal(h, 0, lambda k: steel(k, vloei([(0, y), (r*.5, y-r*.5), (r, y-r*.15), (r*.95, y+r*.25)], 4), .55, .35, 0, 1, mat), (a, a+180), u)


def spits_5(g, c):
    spil_47(g, c, [(.3, 127.4), (.8, 129), (.6, 131), (1.3, 135), (.6, 138.6), (.6, 149), (1.7, 153.4), (.7, 158), (.8, 160), (.9, 169), (2.2, 171.4), (1.7, 173.4), (3.4, 175.4), (5.6, 177.6), (5.4, 178.8), (3, 180.4), (1.8, 182)])
    vaantje(g, c, unary_union([box(c-8, 141.6, c+6, 143), Polygon([(c-9.6, 142.3), (c-6, 140.4), (c-6, 144.2)]), Polygon([(c-4, 143), (c+7.4, 141), (c+6, 146), (c+1, 144.6), (c-3.6, 146.6)])]), .9)
    straal(g, c, lambda h: (steel(h, vloei([(0, 169), (2.6, 166.6), (4.4, 163.4), (6.2, 161)], 4), 1.1, .5, 0, 1, STAAL), bal(h, 4.4, 0, 168, 1.8, STAAL)), VIER)


def fig_3(g):
    c = 556.8; hoek = 49.6
    for r0, r1 in ((8.3, 9.5), (12.6, 14)): ring(g, c, 114.5, r0, r1, 1.2, 0)
    for a in range(8):
        t = a*math.pi/4; x, y = math.cos(t), math.sin(t); strip(g, [(c, 114.5), (c+14.6*x, 114.5+14.6*y)], .9, 1, 0); bal(g, c+13.4*x, 0, 114.5+13.4*y, 2., STAAL); a % 2 and strip(g, [(c+14*x, 114.5+14*y), (c+17*x, 114.5+17*y)], 1.1, 1, 0)
    for s in (1, -1): strip(g, [(c+s*14, 114.5), (c+s*20.6, 114.5)], 1, 1, 0); bal(g, c+s*18, 0, 114.5, 1.6, STAAL)
    spil_47(g, c, [(.3, 76), (1.2, 84), (2.3, 88), (.9, 91), (1.3, 95), (.9, 99), (1.2, 101), (1.1, 128), (1.1, 160), (3.4, 162.4), (2.6, 165.6), (1, 169.4)])
    romp(g, c, 4, [[(1.4, 169), (2.8, 172), (2.9, 175.4)], (3.6, 176.4), (3.6, 178), (1.7, 179.6), (1.9, 183), (5.2, 184.2), (4.9, 186.6), (2.7, 188), (3.1, 191.6), (4.9, 192.6), (4.8, 195), (3.3, 196), (4.7, 203.8), (6.5, 204.4), (6.3, 206.6), (4.9, 207.4), (6.1, 214)])
    wanden(g, c, 11.4, lambda h: h.vlak((-11.4, 213.4, 10, 222), 0, 1.4, N, [Point(x, 217.6).buffer(2.6) for x in (-7, 0, 7)])); romp(g, c, 4, [(9, 214.4), (9, 222)]); romp(g, c, 4, [(12.4, 221.8), (12.4, 223.6), (11, 224.4), (11.2, 227), (12.9, 228.6), (12.9, 230.8), (10.9, 233), (10.4, 234)])
    A, E = (10.4, 234), (38.2, 388); romp(g, c, 4, [(8.8, 234), (36.6, 388)]); veld = Polygon([(-33.4, 386), *[(6.3*math.cos(t), 245-6.3*math.sin(t)) for t in [math.pi-math.pi*i/20 for i in range(21)]], (33.4, 386)])

    def vlak3(h, f):
        v = Polygon([(-10.4, 234), (10.4, 234), (38.2, 388), (-38.2, 388)]); h.vlak(f(v), 0, 1.7, N, [f(veld)]); rand_(h, f(veld), [(0, 0), (0, .5), (1, .5), (1.4, -.2), (1.8, -1.2)], 0, 1, N, 2)
        for y0, y1, d in ((270.4, 273, .9), (273, 277, .3), (277, 281, .9)): w = 6.3+(y1-245)*.193; h.vlak(f(box(-w, y0, w, y1)), d-.9, 1.6)
    schuinvlak(g, c, A, E, vlak3)
    def huis(h): dakhuis(h, 5.6, 262.6, 268.6, 280.4, 8, (3, 270.6), N, over=1.2); piron(h, 0, .4, [(1, 262.6), (1.6, 260.4), (.2, 257.8)])
    wanden(g, c, 20.4, huis)

    def groot(h):
        dakhuis(h, 7.6, 326, 334.4, 387.6, 19, (5.2, 335.4), N, over=1.6, t=1.2, roe=(2, 3))
        for s in (1, -1): gedraaid(h, s*6.7, .9, [(1.7, 338.4), (1.7, 340.4), (1.2, 341.4), (1.2, 376), (1.7, 377.4), (1.7, 380)]); h.vlak((s*6.7-1.9, 380, s*6.7+1.9, 387.6), 2.4, 2)
        romp(h, 0, 4, [[(.3, 310), (1.6, 311)], (2.9, 314), (1.4, 315.6), (2.2, 317.6), (1.5, 320), (1.2, 327)], N, 0, .2)
    wanden(g, c, 38.4, groot)
    romp(g, c, 4, [(38.2, 386), (40, 387), (40, 389.4), (39, 390.4), (39, 416)])
    def lijst3(h): h.vlak((-39, 394.6, 37.6, 398.4), 1.2, 1); [h.vlak([(x-1.5, 390.4), (x+1.5, 390.4), (x+1.5, 398.6), (x+.6, 400.6), (x-.6, 400.6), (x-1.5, 398.6)], 1.8, 1) for x in [(i-4)*8.8 for i in range(9)]]; [h.vlak((-39, y, 39, y+.7), .5, .5) for y in (404, 410)]; h.vlak((-6, 401.8, 6, 416), .9, 1, N, [box(-5, 403, 5, 416)]); h.vlak((-5, 403, 5, 416), .3, 1, GLAS)
    wanden(g, c, 39, lijst3)

    def toren3(h):                                                      # een hoektorentje, in de hoek links voor
        x, u = -hoek, hoek; spil_47(h, x, [(.2, 342.6), (.7, 348), (2.7, 351.6), (2.3, 353.6), (1, 357), (.9, 359)], u, N); romp(h, x, 4, [(2.6, 358.6), (2.6, 360.6), (1.2, 362), (8.4, 386.8), (11.6, 387), (12, 388), (11.6, 390.4), (10, 391.4), (10, 398.4), (10.6, 398.8), (10.6, 400), (10, 400.4), (10, 416)], N, 0, u)
        for s in (1, -1):
            for t in (1, -1): romp(h, x+s*10.4, 4, [[(.3, 380.4), (1.4, 381.4), (1.5, 383)], (1, 384.4), (1.3, 387.2)], N, 0, u+t*10.4)
        wanden(h, x, 10, lambda k: (k.vlak([(-6.6, 387.2), (-1.4, 382.6), (0, 380.2), (1.4, 382.6), (6.6, 387.2)], .8, 1.4, N, [poort(-2.6, 2.6, 387, 385.6, 383.6)]), k.vlak((-2.6, 383, 2.6, 387), -.2, 1.2, N), venster(k, (-2.4, 403.6, 2.4, 415), .7, 1, rond=1, glas=.1, diep=.8)), VIER, u)
    wanden(g, c, 0, toren3)
    plat = box(-67, -67, 67, 67).union(unary_union([box(s*52.2-19, t*52.2-19, s*52.2+19, t*52.2+19) for s in (1, -1) for t in (1, -1)])); in_ = lambda d: plat.buffer(-d, join_style=2)
    ringlijst(g, in_(0), [(0, 415), (.9, 415.6), (.9, 417.2), (0, 418)], N, 5, c); ringlijst(g, in_(0), [(0, 426.6), (0, 430), (.4, 430.6), [(.6, 431), (2.4, 433.4), (2.4, 437.6), (.6, 440.4)], (0, 441), (0, 445)], N, 5, c); ringlijst(g, in_(0), [(0, 444.4), (0, 448)], N, 3.6, c)
    [g.zet(N, 2, round(-g.H+0, 1)*0+round(g.H-430.6, 1), round(g.H-426, 1), [round(v, 1) for x, y in p.exterior.coords[:-1] for v in (x+c, y)]) for p in delen(in_(4.6))]

    def balie(h):                                                       # balusters en stenen kraagstukken langs het midden en de hoeken
        for x0, x1, U in ((-33, 33, 67), (-71.2, -33.4, 71.2), (33.4, 71.2, 71.2)):
            m = round((x1-x0)/3.3); w = (x1-x0)/m
            for i in range(m+1): x = x0+w*i; dik = i in (0, m); (h.vlak((x-1.2, 418, x+1.2, 426.8), U-.6, 3-U) if dik else gedraaid(h, x, U-2.2, [(.9, 418), (.9, 419), (.5, 419.6), (1.15, 423), (.6, 425.4), (.9, 426), (.9, 426.8)]))
            k = 5 if U < 70 else 3; w = (x1-x0)/k; boogfries(h, x0, x1, k, 445, 456, U, 3.4, .74)
            for i in range(k+1):
                x = min(max(x0+w*i, x0+1.6), x1-1.6)
                if abs(x) < 60: zij_(h, x+1.5, 0, lambda q: q.vlak(vloei([(-U, 456), (-U+1, 459), (-61.5, 463.4), (-59.8, 466.6)], 3)+[(-57, 466.6), (-57, 446), (-U, 446)], 0, 3, N))
    wanden(g, c, 0, balie); straal(g, c, lambda h: plaatje(h, Polygon(vloei([(99, 456), (98, 459), (89, 463.4), (84.6, 466.6)], 3)+[(80, 466.6), (80, 446), (99, 446)]), 4, 0, N)); romp(g, c, 4, [(58, 444.8), (58, 466), (60, 466.4), (60.4, 468), (59, 470)])
    Y = [470+6.35*i for i in range(13)]
    def pijler3(h): stapel(h, -58.6, -39.4, 39.4, 58.6, Y)
    wanden(g, c, 0, pijler3); R, y = 33, 517.4

    def boog3(h):
        w = box(-39.6, 470, 39.6, Y[-1]); h.vlak(w, -3.4, 13, N, [poort(-R, R, Y[-1]+9, y, y-R)]); h.boogstenen(0, y, R, 39.2, 13, -2.2, 1, 179, .5, N, 3)
        for s in (1, -1): a, e = sorted((s*(R-2.4), s*39.4)); omtrek(h, a, e, 2, 12, [(1.4, 516.4), (1.4, 519.4), (.2, 521.4)], int(s > 0), int(s < 0)); [h.vlak((min(s*R, s*39), v, max(s*R, s*39), v+.6), -3, 3.3, MORTEL) for v in (527.4, 533.8, 540)]
    wanden(g, c, 58.6, boog3)


def fig_4(g):
    c = 830.8; mid = tuple(a+22.5 for a in ACHT_8)
    spil_47(g, c, [(.3, 116), (.8, 120), (.8, 133), (2.4, 135.4), (.9, 138), (.9, 162), (3.2, 165.6), (1.3, 168.6), (1.8, 192), (2.8, 197), (4, 200.4), (2, 203), (5.9, 208.2), (2.4, 212.4), (4.9, 214.4), (3, 217), (2.8, 228), (4.6, 232.6), (3.4, 236), (5.2, 241), (3.6, 243.4)], mat=LOOD)
    romp(g, c, 8, [(3.6, 243), (5.9, 277.4), (11.7, 281.6), (11.7, 283), (8.8, 285.4), (5, 287), (4.8, 290), (7.6, 293)], LOOD)
    v = lambda *p: Polygon([(c+x, y) for x, y in p])                     # de windwijzer: een ster, een opengewerkte band en een krullende staart
    vaantje(g, c, unary_union([Point(c-17, 144.6).buffer(5.4), *[rotate_(v((-18.6, 141), (-17.8, 134.6), (-16.2, 134.6), (-15.4, 141)), a, (c-17, 144.6)) for a in (30, 90, 150, 210, 270, 330)], box(c-14, 139.4, c+4, 149.6)]).difference(unary_union([Point(c-17, 144.6).buffer(1.6), *[Point(c-8.6+e*5, 144.4).buffer(1.5) for e in range(3)]])), 1)
    for y, s in ((141, 1), (147.4, -1)): strip(g, vloei([(c+3, 144.4), (c+7, y), (c+11, y-s*1.4), (c+14.6, y-s*2)], 5), 1.7, 1, 0); bal(g, c+14, 0, y-s*2, 1.7, STAAL)
    klok = [[(8.4, 293.2), (12.8, 297), (16.4, 303), (18.2, 311.2)]]; romp(g, c, 8, [*klok, (25.6, 313.8), (25.8, 315), (22, 317), (19.4, 319.6), (18.2, 320)], LEI); leidak(g, c, acht_(klok), 3, 1.9, hoeken=ACHT_8, dik=.5, rand=.7, onder=0); dakrib(g, c, acht_(klok), .7, LEI, mid)
    romp(g, c, 8, [(16.6, 319), (16.6, 351)], LEI)

    def galm(h):
        W = 18.2*T8; h.vlak((-W, 319.6, W, 351), 0, 3, LEI, [box(-5, 330.6, 5, 347.6)]); rand_(h, box(-5, 330.6, 5, 347.6), [(-.9, 0), (-.9, .5), (0, .5), (0, -1)], 0, 1, HOUT, 1)
        for i in range(6): zij_(h, 5, 0, lambda k: k.vlak([(-.4, 333.4+i*2.8), (1.4, 331+i*2.8), (1.4, 331.6+i*2.8), (-.4, 334+i*2.8)], 0, 10, HOUT))
    wanden(g, c, 18.2, galm, ACHT_8)
    dom = [[(18.2, 361), (18, 367), (20.6, 374), (28, 381), (38, 388.6), (47, 398), (52.4, 408), (55.2, 420), (57, 432), (59.4, 440)]]
    romp(g, c, 8, [(18.4, 350), (20.6, 351.6), (27.2, 353.4), (27.4, 354.6), (22, 357), (19.4, 358), (19.4, 360.4), (18.2, 361)], LOOD); romp(g, c, 8, dom, LEI); leidak(g, c, acht_(dom), 4.6, 2.9, hoeken=ACHT_8, dik=.7, rand=1.6, onder=0); dakrib(g, c, acht_(dom), 1.5, LOOD, mid)
    wanden(g, c, 0, lambda h: viervlak(h, [(0, -84.5, h.H-440.6), (-24.4, -58.6, h.H-440.6), (24.4, -58.6, h.H-440.6), (0, -54.4, h.H-415)], LEI), DWARS)
    romp(g, c, 4, [(59.6, 439.8), [(59.6, 440), (63, 443), (70, 444.6)], (70.8, 445), (70.4, 446.8), (68.4, 447.4), (68, 449.4), (62.6, 450.6), (61, 453.4), (56, 454), (55.2, 454.4), (55.2, 458.6), (57, 459.2), (57.8, 461), (56.6, 463), (55.4, 465), (55, 468), (55.9, 468.6), (55.9, 472.8), (54.6, 473.6), (54, 474), (54, 515)])

    def kapel(h):
        oog = Point(0, 431.4).buffer(10, 32); h.vlak((-15, 418, 15, 444), 0, 22, N, [oog]); rand_(h, oog, [(-2.2, 0), (-2.2, .8), (-1.4, 1.3), (-.6, .8), (0, .8), (0, -2)], 0, 1, N, 1); h.vlak(oog.buffer(.2), -2.4, 3, GLAS)
        for s in (1, -1):
            h.vlak((min(s*13.4, s*19.6), 419, max(s*13.4, s*19.6), 441), -1.4, 20); gedraaid(h, s*16.4, .9, [(2.5, 419), (2.5, 420.6), (1.8, 421.6), (1.6, 423), (1.9, 436), (2.5, 438), (2.6, 440)]); h.vlak((s*16.4-3, 440, s*16.4+3, 444.6), 3.6, 5)
            romp(h, s*16.2, 4, [[(.3, 395.6), (1.3, 397.6), (1.7, 400)], (.8, 402), [(1, 402.6), (2.6, 405), (1.4, 408)], (2.4, 409), (2.4, 411)], N, 0, 1.4)
            h.vlak(pad(f'{s*19.4},420 B{s*21},428,{s*20},434,{s*24.6},438.4 L{s*24.6},444 L{s*19.4},444'.replace(' L', ' ')), -2, 4, N); krul(h, s*22.4, 440.4, 3, s, 90, 1.3, .3, None, -2, N)
        omtrek(h, -19.4, 19.4, -2.4, 20, [(1.4, 411), (1.6, 412.4), (.4, 413.6), (0, 414), (0, 416.6), (.8, 417.2), (.8, 418.4), (0, 419.2)]); h.vlak([(-17, 411), (0, 402.4), (17, 411)], 1.6, 18)
        h.lijst([(-19.6, 411.2), (0, 401.2), (19.6, 411.2)], [(0, 0), (0, 2), (1, 2.4), (1.6, 3.2), (2.4, 3.2), (2.4, 0)], 1, 2, N, 18); romp(h, 0, 4, [[(.3, 379), (1.4, 382), (2, 386)], (1, 389), [(1.2, 389.6), (3.2, 392.6), (3, 396), (1.6, 398.4)], (2.6, 399.6), (2.6, 402)], N, 0, 1)
    wanden(g, c, 60, kapel, (0, 180))
    metsel4(g, c, 54.6, 474, 515, 16, 9.6, [box(-26.4, 470, 26.4, 520), box(-60, 470, -46, 520), box(46, 470, 60, 520)], BAK, 2, .4)
    def hoekstuk(h): [h.vlak((-55.4, y+.25, -55.4+(8.4 if i % 2 else 12.2), min(y+5.3, 515)), 55.4, -55.4+(12.2 if i % 2 else 8.4), N) for i, y in enumerate([474+5.55*j for j in range(8)])]
    wanden(g, c, 0, hoekstuk)

    def risaliet(h):
        omtrek(h, -27, 27, -3, 2, [(4.4, 450.4), (2.8, 453.2), (0, 454)]); h.vlak((-27, 453.8, 27, 473.4), 3, 2, N, [box(-21.6, 455.6, 21.6, 467.6)]); h.vlak((-21.6, 455, 21.6, 468), 1.6, 0); rand_(h, box(-21.6, 455.6, 21.6, 467.6), [(-1.2, 0), (-1.2, .7), (0, .7), (0, -1)], 3, 1, N, 1)
        for i in range(5):
            for y in (458.6, 464.6): bloem(h, -17.2+i*8.6, y, 2.5, 5, 1.6)
            i < 4 and bol(h, -12.9+i*8.6, 461.6, 1.4, 1.4, hoog=1.2, uit=1.6)
        omtrek(h, -28, 28, -4, 2, [(2.4, 472.6), (3, 474), (1.6, 475.4), (1.4, 477.4), (0, 478)]); h.vlak((-27, 477.8, 27, 482), 3.2, 2)
        for s in (1, -1): h.vlak((min(s*22, s*26.6), 482, max(s*22, s*26.6), 515), 3, 2); h.vlak((min(s*22, s*30.8), 485.4, max(s*22, s*30.8), 491.6), 3.6, 2)
        h.vlak((-22, 482, 22, 486), 1.6, 2, HOUT); h.vlak((-22, 486, 22, 515), .3, 1, GLAS); [h.vlak((x-1.4, 486, x+1.4, 515), 1.2, 2, HOUT) for x in (-20.6, -7, 7, 20.6)]; [h.vlak((x+1.4, 500, x+12.2, 500.7), .2, 1, HOUT) for x in (-20.6, -7, 7)]
    wanden(g, c, 54.6, risaliet)


def fig_6(g):
    c = 125.4; mid = tuple(a+22.5 for a in ACHT_8)
    spil_47(g, c, [(.2, 402.6), (.5, 408), (1, 440), (1.5, 446), (1.1, 450), (1.8, 456), (1.2, 462), (1.5, 474), (1.4, 482)]); romp(g, c, 8, [(1.4, 481.4), [(1.6, 482), (4.6, 484.4), (5.9, 487.8), (4.6, 491), (1.8, 493.6)], (1.5, 496), (6.6, 497), (7, 498.6), (2, 500), (4.8, 502), (4.4, 503.6), (1.8, 506), (2.4, 509), (7.6, 510.4), (7.8, 511.6), (3.4, 513.6), (3, 516)], LOOD)
    for y, l, a in ((441.4, 5.6, 50), (451.4, 5.8, 50), (459.6, 6.6, 46), (473, 8.6, 38), (477, 5.6, 44), (481.4, 4.4, 44)): blad_47(g, c, y, l, 1.6, a, VIER)
    naald = [(3, 516), (6.4, 545), (19, 631)]; rok = [[(19, 631.2), (20.6, 635.4), (28.4, 646)]]
    romp(g, c, 8, [*naald, *rok, (28.6, 647.4), (24.6, 649.6), (20.6, 652.6), (18.4, 653.6), (17.8, 667)], LEI)
    for P, h_ in ((naald, 3.8), (rok, 3.6), ([(18.4, 654), (17.8, 667)], 3.8)): leidak(g, c, acht_(P), 5.4, h_, 'recht', LEI, ACHT_8, dik=.55, rand=.2, onder=0)

    def krulstuk(h):                                                    # de haken op de hoofdrichtingen halverwege de spits
        plaatje(h, Polygon([(17, 627), (28.6, 627), (20, 635)]), 2.6, 0, LOOD); steel(h, [(26, 629.4), (32, 623), (37.4, 618.4)], 1.1, .7, 0, 1, STAAL); steel(h, spiraal(29.4, 622.6, 3.6, 1, 60, 1.5), .9, .4, 0, 1, STAAL); bal(h, 34, 0, 621.2, 1.3, STAAL); [steel(h, [(37, 618.6), (37+a, 618.6+e)], .8, .4, 0, 1, STAAL) for a, e in ((.4, -2.8), (2.4, .6))]
    straal(g, c, krulstuk, VIER); wanden(g, c, 21, lambda h: (h.vlak([(-6.4, 633.4), (0, 621.6), (6.4, 633.4)], 0, 6, LOOD), h.lijst([(-7, 634), (0, 620.8), (7, 634)], [(0, 0), (0, 1), (1.2, 1), (1.2, 0)], 0, 0, LOOD, 5)), VIER)
    dom = [[(23.2, 686.6), (28, 691), (34.4, 698), (41.6, 708.6), (45, 720), (45.4, 732)]]; rand = [[(45.6, 733.6), (49, 737.6), (56, 744.6)]]
    romp(g, c, 8, [(17.8, 667), (19.6, 669.4), [(20, 669.8), (23.8, 672), (24.4, 675), (22.8, 677.8), (18.6, 679.8)], (17.6, 681.4), (18, 683), (21, 684), (22.8, 685.4), *dom, (45.6, 733.4), *rand, (57, 745.4), (57, 747), (52, 747.6), (51, 750), (47, 753.4), (44.6, 754)], LEI); [leidak(g, c, acht_(P), 7, 3.9, 'recht', LEI, ACHT_8, dik=.6, rand=.3, onder=0) for P in (dom, rand)]; dakrib(g, c, acht_([*dom, *rand]), .5, LOOD, mid)

    def kapel(h):
        dik = lambda P, mat, u=-3.2: romp(h, 0, 4, P, mat, 0, u); p = poort(-3.2, 3.2, 731.4, 720.6, 717.4)
        h.vlak((-5.8, 713.4, 5.8, 733), 0, 12, N, [p]); h.vlak(p.buffer(.2), -1.6, 3, GLAS); h.vlak(p.buffer(1.6, join_style=2).intersection(box(-9, 700, 9, 731.4)), .7, .4, N, [p]); h.vlak((-6.6, 731.2, 6.6, 733.4), 1.4, 2)
        dik([[(1.1, 682.4), (2.6, 690), (4.8, 700), (7, 707.6), (9.8, 712.4)], (10.2, 713.2), (9.8, 714.4), (6, 716)], LEI); leidak(h, 0, vier_([(1.4, 684), (2.6, 690), (4.8, 700), (7, 707.6), (9.8, 712.4)]), 4, 3.4, 'recht', LEI, VIER, -3.2, .5, .1, onder=0)
        spil_47(h, 0, [(1.6, 658), (.6, 661), (.6, 671), (.9, 675), (.7, 679.4), (3.6, 681), (3.2, 682), (1.2, 684)], -3.2); kruisje(h, 677, 7.6, u=-3.2); kruisje(h, 672, 3.4, u=-3.2); straal(h, 0, lambda k: steel(k, [(0, 661.6), (2.6, 658.6)], .7, .5, 0, 1, STAAL), VIER, -3.2)
        for s in (1, -1): zij_(h, s*5+.6, 0, lambda k: plaatje(k, Polygon(vloei([(.2, 721), (-2.4, 719), (-4.6, 720.4), (-5.6, 717.4)], 4)+[(-5.4, 714), (.2, 714)]), 1.2, -.6, N))
    wanden(g, c, 47.6, kapel); W = 44*T8; r = 12.
    romp(g, c, 8, [(44, 753.8), (44, 761), (46.4, 761.6), (46.4, 763), (45.2, 764.4), (44.6, 766), (44, 766.6), (44, 768)])

    def boog6(h):
        for i in range(24): h.vlak((-21.8+i*1.9-.55, 747.4, -21.8+i*1.9+.55, 749.6), 7.4, -5) if abs(-21.8+i*1.9) < 20.8 else None
        v = box(-13, 754.8, 13, 760.4); rand_(h, v, [(0, 0), (0, .8), (.9, .8), (1, 0)], 0, 1, N, 1); [h.vlak((-11.4, y, 11.4, y+.7), .5, 1) for y in (756.4, 757.9, 759.3-.5)]
        boogwand(h, W, 767.4, 820.6, [0], r, 787, 811, 5, (786.2, 790.6, 1.2), None, 3.6, 1.1); h.lijst([(-r-1.8, 787), *cirkelboog(0, 787, r+1.8, 180, 0, stap=6), (r+1.8, 787)], [(0, 0), (0, 1.6), (.7, 1.6), (.8, 0)], 0, 0, N, 1); g_ = [(-2.2, 774.6), (-3.2, 766.4), (3.2, 766.4), (2.2, 774.6)]; h.vlak(g_, 2.2, 2)
        for y0, y1, u in ((811, 814.4, -1.8), (814.4, 818, -.4)): h.vlak((-r, y0, r, y1), u, 4.6)
    wanden(g, c, 44, boog6, ACHT_8); wanden(g, c, 44/math.cos(math.pi/8)-.6, lambda h: schijf(h, 0, 757.4, [(4., 1.2), (3.8, 1.8), (2.6, 1.8), (2.3, .9), (0, .9)], 0, N, 3), mid)
    romp(g, c, 8, [(44.2, 820.4), (46, 821), (46.8, 822.6), (46, 824.4), (44.6, 826), (44, 826.4), (44, 832), (45.8, 832.8), (45.8, 834.6), (44.4, 835.4), (44.8, 838), (47, 839.6)])


def boogfries(h, x0, x1, n, y0, y1, uit=0, diep=2., vul=.6, mat=N, been=.5):
    """Een rij boogjes onder een lijst: `vul` is het open deel van de breedte, `been` het deel van de hoogte van de rechte kant."""
    w = (x1-x0)/n; r = w*vul/2; t = y1-(y1-y0)*been; p = box(x0, y0, x1, y1).difference(unary_union([poort(x0+w*(i+.5)-r, x0+w*(i+.5)+r, y1+1, t, t-min(r, (t-y0)*.8)) for i in range(n)])); [plaatje(h, q, diep, uit-diep/2, mat) for q in delen(p)]


def venster(h, v, uit=.8, b=1.2, roe=(1, 1), mat=N, glas=-.8, hout=.5, diep=1.5, rond=0):
    """Een klein raam met een lijst eromheen, `roe` = aantal ruiten naast en boven elkaar."""
    x0, y0, x1, y1 = v; p = poort(x0, x1, y1, y0+(x1-x0)/2) if rond else box(*v); R = p.buffer(b, join_style=2).intersection(box(-1e4, -1e4, 1e4, y1)) if rond else p.buffer(b, join_style=2)
    h.vlak(R, uit, diep, mat, [p]); h.vlak(p.buffer(.2, join_style=2), glas, 1.4-glas, GLAS); nx, ny = roe
    X = [box(x0+(x1-x0)*i/nx-hout/2, y0-9, x0+(x1-x0)*i/nx+hout/2, y1) for i in range(1, nx)]+[box(x0, y0+(y1-y0)*i/ny-hout/2, x1, y0+(y1-y0)*i/ny+hout/2) for i in range(1, ny)]
    if X: [plaatje(h, q, .7, glas+.45, HOUT) for q in delen(unary_union(X).intersection(p))]


def boogwand(h, W, y0, y1, X, r, ys, ye, diep=5., kraag=None, voet=None, b=1.4, d=.8, mat=N):
    """Een wand met rondbogen op pijlers: X = harten, r = straal, ys = geboorte, ye = onderkant. `kraag` en `voet` = (y0, y1, uitsteek) van impost en basis."""
    h.vlak((-W, y0, W, y1), 0, diep, mat, [poort(x-r, x+r, ye, ys) for x in X])
    for x in X: h.lijst([(x-r, ys), *cirkelboog(x, ys, r, 180, 0, stap=6), (x+r, ys)], [(0, 0), (0, d), (b*.7, d), (b, d*.4), (b, 0)], 0, 0, mat, 1)
    K = [-W, *[v for x in X for v in (x-r, x+r)], W]
    for t in (kraag, voet):
        if t:
            for a, e in zip(K[::2], K[1::2]): s0, s1 = (0 if a == -W else t[2]), (0 if e == W else t[2]); omtrek(h, a-s0+(t[2] if a != -W else 0), e+s1-(t[2] if e != W else 0), 0, diep-.3, [(t[2], t[0]), (t[2], t[1])], 0 if a == -W else 1, 0 if e == W else 1, 0, mat)


def spil_47(g, c, P, u=0., mat=STAAL, groef=None): gedraaid(g, c, u, P, groef, 0, mat)


def vaantje(g, c, p, d=.8, u=0., mat=STAAL): [plaatje(g, q, d, u, mat) for q in delen(p)]


def blad_47(g, c, y, l, b, hoek, hoeken=(90, -90), mat=STAAL, u=0., krul_=.5):
    """Smeedijzeren blaadjes om een spil: vanaf de as naar buiten en omlaag gebogen."""
    a = math.radians(hoek); straal(g, c, lambda h: steel(h, vloei([(.3, y), (l*.45, y-l*.45*math.tan(a)-l*.12), (l*.85, y-l*.62*math.tan(a)-l*.1), (l, y-l*.5*math.tan(a)+l*krul_*.4)], 4), b*.45, b, 0, 1, mat), hoeken, u)


# ---- Figuur 1: een vierkante toren met vier hangtorens ----
C_1, D_1 = 165.7, 29.6


def hangtoren_1(h):
    x, q = -D_1, D_1; t = lambda P, mat=N: gedraaid(h, x, q, P, None, 0, mat)
    t([(.15, 212), (.5, 220), (1, 234), (1.5, 239), (2.2, 240), [(2.6, 242), (6.1, 255), (9.4, 268), (11, 272)], (13.4, 274.4), (13.2, 275.8)], LEI)
    t([(12.4, 275.8), (11.2, 277), (9.9, 278.4), *[v for y in range(6) for v in ((9.9, 281.7+y*3.7), (9.55, 281.9+y*3.7), (9.55, 282.1+y*3.7), (9.9, 282.3+y*3.7))], (9.9, 303.8), (10.6, 304.6), (12.4, 306), (12.4, 307.6), (10, 309.6), *[v for y in range(6) for v in ((9.3, 312.4+y*3.5), (8.95, 312.6+y*3.5), (8.95, 312.8+y*3.5), (9.3, 313+y*3.5))], (9.3, 331.6), (7.8, 332.6), *[v for y in range(4) for v in ((7.8, 340.6+y*3.5), (7.5, 340.8+y*3.5), (7.5, 341+y*3.5), (7.8, 341.2+y*3.5))], (7.8, 353), (6.4, 354.4), (5.8, 361.6)])
    wanden(h, x, 9.3, lambda k: boogfries(k, -2.45, 2.45, 1, 331, 338, 0, 1.9), tuple(range(0, 360, 30)), q)
    wanden(h, x, 7.7, lambda k: boogfries(k, -2.03, 2.03, 1, 352.4, 361.4, 0, 2.1, been=.75), tuple(range(0, 360, 30)), q)
    wanden(h, x, 9.9, lambda k: venster(k, (-2.9, 283, 2.9, 297.6), .8, 1, (1, 2), glas=.1, diep=1.2), (0, -90), q)


def fig_1(g):
    c = C_1; P = [(1., 9.4, 186), (27, 29.6, 269.3), (38.5, 29.6, 306)]; Q = [(9.4, 1., 186), (31.6, 29.6, 277.5), (38.5, 29.6, 306)]
    leidak(g, c, P, 4.2, 2.7, hoeken=(0, 180), dik=.8); leidak(g, c, Q, 4.2, 2.7, hoeken=(90, -90), dik=.8)
    [stok(g, (c+s*9.4, t, 186), (c+s*30.5, t*28.2, 273.2), .6, .8) for s in (1, -1) for t in (1, -1)]; doos(g, c-9.8, c+9.8, -1.6, 1.6, 186.4, 'r1.6+.6 r3-.4', LOOD); doos(g, c-37.6, c+37.6, -37.6, 37.6, 309.4, 'r1.4+.4 r1.4+1.2', N)
    for s in (-8, 8): spil_47(g, c+s, [(.15, 147), (.7, 160), (1.1, 169), (2.9, 170.4), (2.8, 171.6), (1.3, 173), (1.7, 178), (1.8, 181)])
    wanden(g, c, 0, hangtoren_1); romp(g, c, 4, [(35.4, 309), (35.4, 332), (33.4, 332.4), (33.4, 386)])

    wigvorm_1 = Point(0, 330).buffer(16.6, 32).intersection(Polygon([(0, 330), (-13.4, 315), (0, 300), (13.4, 315)]))

    def wand(h):
        m = 20.8; h.baksteen((-m, 309.4, m, 331.4), 6, 11, [wigvorm_1, box(-9.6, 324, 9.6, 340)], 0, .4, N, 2, rest=.05)
        h.boogstenen(0, 330, 11, 16.4, 11, 0, 48, 132, .4, N, 2.4); h.vlak(segmentvlak(8.1, 318.8, 8), -.9, 3)
        boogfries(h, -m, -9.6, 3, 330.8, 337.8, .7, 2.6); boogfries(h, 9.6, m, 3, 330.8, 337.8, .7, 2.6)
    wanden(g, c, 35.9, wand)

    def onder(h):
        h.baksteen((-24, 337.8, 24, 361.6), 7, 11, [box(-9.6, 330, 9.6, 350)], 0, .4, N, 2, rest=.05); h.baksteen((-33.9, 361.6, 31.9, 386), 7, 13, (), 0, .4, N, 2, rest=.05)
        venster(h, (-7, 326.4, 9-1.6, 346.4), 1.9, 1.6, (2, 2), glas=0, hout=.9, diep=3); h.vlak((-9.4, 319, 9.8, 325), 1.9, 3); h.vlak((-10.6, 347.6, 11, 350.4), 3, 4)
    wanden(g, c, 33.9, onder)


def segmentvlak(b, y, f, stap=8):
    """Het veld onder een segmentboog: halve breedte b, voet y, pijl f."""
    R = (b*b+f*f)/2/f; a = math.degrees(math.asin(b/R)); return Polygon(cirkelboog(0, y-f+R, R, 90+a, 90-a, stap=stap))


# ---- Figuur 5: een achtkante uitkijktoren op een boogfries ----
def fig_5(g):
    c = 949.3; dak = [(1.6, 181), (13, 219)]; rok = [(14.6, 225), [(14.8, 226), (18.4, 239), (22.4, 251.6), (25.6, 257.4), (31, 262.8)]]
    romp(g, c, 8, [*dak, (15.6, 223.4), (14.6, 225), *rok[1:], (31.4, 263.8), (28.6, 266), (26.6, 267.6)], LEI)
    leidak(g, c, acht_(dak), 3.2, 2.2, hoeken=ACHT_8, dik=.6, rand=.35); leidak(g, c, acht_(rok), 3.6, 2.5, hoeken=ACHT_8, dik=.6, rand=.5)
    dakrib(g, c, acht_(dak), .45, hoeken=tuple(a+22.5 for a in ACHT_8), r1=.35); dakrib(g, c, acht_(rok), .55, hoeken=tuple(a+22.5 for a in ACHT_8), r1=.45)

    def gevelt(h):                                                      # de dakkapelletjes halverwege, met een krul op de punt
        h.vlak([(-4.4, 224.6), (0, 215.6), (4.4, 224.6)], 0, 5, LOOD, [Point(0, 221.6).buffer(1.2)]); h.vlak(Point(0, 221.6).buffer(1.4), -1, 4, GLAS)
        for s in (1, -1): h.lijst([(-4.8, 225), (0, 215.2)] if s > 0 else [(0, 215.2), (4.8, 225)], [(0, 0), (0, 1), (1, 1), (1.2, 0)], 0, 0, LOOD, 5)
    wanden(g, c, 17.4, gevelt); straal(g, c, lambda h: (steel(h, vloei([(16.6, 215.4), (17.6, 213.4), (18.4, 211.8), (17.4, 210.6)], 4), .55, .4, 0, 1, STAAL)), VIER)
    spits_5(g, c)
    romp(g, c, 8, [(25.4, 267), (25.4, 299)], MORTEL); romp(g, c, 8, [(27, 299), (28.8, 300), (29, 301.4), (28.8, 303), (27, 304), (22.6, 304.4), (22.4, 360)], N)
    wanden(g, c, 26.5, lambda h: (h.baksteen((-26.5*T8, 267.4, 26.5*T8, 299), 7, 7.4, [box(-6.6, 260, 6.6, 294)], 0, .4, N, 1.6, rest=.05), venster(h, (-5, 269.6, 5, 291), .9, 1.5, (2, 2), hout=.8), h.vlak((-8, 291.6, 8, 294.6), 1.9, 2.6)), ACHT_8)
    wanden(g, c, 26.8, lambda h: boogfries(h, -11, 11, 3, 303.6, 318.6, 0, 4.4, been=.72, vul=.62), ACHT_8)
    wanden(g, c, 23.4, lambda h: h.baksteen((-23.4*T8, 309, 23.4*T8, 360), 9, 8.6, [box(-5.8, 314.6, 5.8, 337.4)], 0, .4, N, 1.4, rest=.05), ACHT_8)
    wanden(g, c, 23.4, lambda h: (venster(h, (-3.6, 317, 3.6, 334), .8, 1.4, (1, 2), hout=.8), h.vlak((-6.6, 334.4, 6.6, 337.4), 1.7, 2.4)), VIER); wanden(g, c, 23.4, lambda h: h.baksteen((-6, 314.6, 6, 337.4), 4, 8.6, (), 0, .4, N, 1.4, rest=.05), DWARS)


# ---- Figuur 2: een achtkante lantaarntoren met drie uien ----
def fig_2(g):
    c = 281.6; mid = tuple(a+22.5 for a in ACHT_8)
    spil_47(g, c, [(.2, 121), (.6, 126), (1.1, 147), (1.4, 149)]); bal(g, c, 0, 152.2, 3.2, LOOD); spil_47(g, c, [(1.4, 155), (1.5, 160), (2, 178), (3.4, 180.2), (5.2, 181.4), (5, 183), (2.6, 185.4), (2.2, 187)], mat=LOOD)
    romp(g, c, 8, [(2.2, 186.6), [(2.2, 192), (2.7, 199), (5.2, 207), (7.9, 213.6), (8.4, 218.6), (7.4, 223.4)], (9.8, 224.6), (9.4, 226.2), (6.4, 229), (7, 230.4), (6.8, 231.6), (5.6, 233), (6.4, 236), (12.8, 238), (12.8, 239.4), (9.9, 241.2), (9.8, 244.4), [(9.3, 245.4), (10, 250), (14.6, 256.2), (20.6, 262.6), (23.6, 269), (22.8, 273.4), (20.8, 276.2)], [(20.8, 276.3), (22.8, 279), (29.4, 280.6)], (29.2, 282.4), (24.6, 284.2), (22.4, 286.4), (20.4, 288.4), (19.4, 289)], LOOD)
    romp(g, c, 8, [(19.4, 288.8), (19.4, 292), (20, 292.4), (20, 293.6), (19.4, 294), (19.4, 299)]); W = 19.4*T8
    wanden(g, c, 19.4, lambda h: boogwand(h, W, 298.6, 330, [0], 5.1, 307.8, 330, 4, (307.4, 310.4, .7), (325.4, 330, .7), .9, .5), ACHT_8)
    romp(g, c, 8, [(19.6, 329.8), (22, 331.4), (27, 332.4), (27.4, 334.4), (24.4, 337), (22.4, 338.6)]); romp(g, c, 8, [[(22, 338.4), (31, 345.4), (38, 355), (40.8, 366), (39.6, 378), (34.6, 389.6), (28.4, 398)], [(28.4, 398.1), (32, 403), (40, 409), (51, 413.8), (63.4, 417)], (64.2, 418.2), (63.4, 419.6), (59.8, 420.6), (59.6, 422.4), (54, 423.8)], LOOD); dakrib(g, c, acht_([[(22.2, 338.6), (31, 345.4), (38, 355), (40.8, 366), (39.6, 378), (34.6, 389.6), (28.4, 398)], [(28.4, 398.1), (32, 403), (40, 409), (51, 413.8), (63, 417)]]), .55, hoeken=mid)

    def kapel(h):                                                       # een kapelletje op de grote ui: huisje, ingezwenkte kap, bol
        t = lambda P, mat: vierkant_(h, 0, 0, P, 0, mat); h.vlak((-7, 361, 7, 376.6), 5.4, 5.4, N, [Point(0, 369.6).buffer(2.9)]); h.vlak(Point(0, 369.6).buffer(3.1), 3.6, 0, GLAS); rand_(h, Point(0, 369.6).buffer(2.9), [(-1.5, 0), (-1.5, .9), (-.4, 1.1), (0, .3), (0, -1)], 5.4, 1, N, 1)
        for s in (-1, 1): h.vlak((min(s*5.2, s*7.4), 361, max(s*5.2, s*7.4), 377.6), 6.2, 4); 
        t([[(.7, 341), (1.2, 347), (3.8, 354), (8, 359), (11.4, 361)], (11.6, 362), (8.4, 363.6), (7.4, 364)], LOOD); spil_47(h, 0, [(.5, 334), (.6, 337), (1.7, 339), (.8, 341), (.9, 343)], mat=LOOD); bal(h, 0, 0, 332.8, 2.1, LOOD)
    wanden(g, c, 38.8, kapel)
    romp(g, c, 8, [(39.5, 422.6), (39.5, 437.6), (41, 438.2), (41.8, 439.6), (41, 441.2), (39.4, 442), (39.4, 444.6), (39, 445)]); W = 39.4*T8

    def fries(h):
        for x in (-8.3, 8.3): rand_(h, box(x-5.7, 425, x+5.7, 436.4), [(0, 0), (0, 1), (1.4, 1), (1.4, -.4)], 0, 1, N, 1); stomp(h, box(x-2.6, 427.8, x+2.6, 433.4), .1, 1.6, 1, N)
    wanden(g, c, 39.5, fries, ACHT_8); knie = [[(39.6, 437.4), (40.6, 431), (44.6, 427), (52, 425)], (54, 424.4), (54, 423), (39.4, 423)]
    for a in ACHT_8: straal(g, c, lambda h: plaatje(h, Polygon(vl(*[([(r/math.cos(math.pi/8), y) for r, y in p] if isinstance(p, list) else (p[0]/math.cos(math.pi/8), p[1])) for p in knie])), 2.2, 0, N), (a+22.5,))

    def boog(h):
        boogwand(h, W, 444.6, 503, [0], 11.6, 465, 503, 6.6, (464, 468.4, 1.), (498.6, 503, 1.), 1.9, .8)
        for s in (-1, 1): z = box(min(s*2.4, s*14.2), 448.4, max(s*2.4, s*14.2), 463).difference(Point(0, 465).buffer(14.8, 32)); [lijstje_5(h, p, .8, .7) for p in delen(z) if p.area > 6]
    wanden(g, c, 39.4, boog, ACHT_8); romp(g, c, 8, [(40.4, 502.6), (40.4, 506)])
    romp(g, c, 4, [(50.4, 505), (50.8, 506.2), (49, 508.4), (47.4, 510), (46.4, 512), (41, 513), (39.4, 513.4), (39.4, 516.2), (38.4, 516.4), (38.4, 525.4), (39.4, 525.6), (39.4, 529), (42, 529.6), (42.2, 532), (39.4, 534.6), (38.6, 535), (38.6, 572)])
    def voet(h): [h.vlak((x-.9, y-3, x+.9, y), 1.4, 1) for x in [(i-15.5)*2.4 for i in range(32)] for y in (516.6, 529)]; [stomp(h, box(x-3, 517.8, x+3, 524), -1, 2.2, .7, N) for x in (-30, -15, 0, 15, 30)]
    wanden(g, c, 39.4, voet); metsel4(g, c, 39.6, 535, 572, 11, 13, mat=N, d=1.4, voeg=.4)


def stuk_47(P, y0, y1):
    """Het deel van een daklijn (afstand, y) tussen twee hoogten, met de tussenliggende punten."""
    q = omtreklijn(P); r = lambda y: float(np.interp(y, [e[1] for e in q], [e[0] for e in q])); return [(r(y0), y0), *[e for e in q if y0+.2 < e[1] < y1-.2], (r(y1), y1)]


def rond_(P, n): return [(r, r*math.tan(math.pi/n), y) for r, y in omtreklijn(P)]


def steenlagen(h, x0, x1, Y, strek, gaten=(), d=2., voeg=.5, mat=N, uit=0.):
    """Natuursteen in lagen van ongelijke hoogte, om en om een halve steen verspringend."""
    for i, (a, e) in enumerate(zip(Y, Y[1:])): v = round((x1-x0)/strek); w = (x1-x0)/v; s = 0 if i % 2 else w/2; h.baksteen((x0-s, a, x1, e), 1, w, gaten, uit, voeg, mat, d, buiten=box(x0, a, x1, e), rest=.05)


def raamlijst_13(h, y0, y1, yk, kuif, rijk):
    """Een venster met dubbele lijst, een kroon met snijwerk en een onderdorpel op een hangend ornament."""
    v = box(-5.7, y0, 5.7, y1); buiten_ = box(-10.6, yk+3, 10.6, y1+.6); h.vlak(buiten_, 1.4, 3, N, [v]); rand_(h, v, [(-2, 0), (-2, 1.1), (-1, 1.1), (0, .2), (0, -2)], 1.4, 0, N, 1); h.vlak(v.buffer(.2), -1.2, 3, GLAS); h.vlak((-.35, y0, .35, y1), -.7, 1, HOUT); h.vlak((-5.7, (y0+y1)/2-.35, 5.7, (y0+y1)/2+.35), -.7, 1, HOUT)
    omtrek(h, -11, 11, -1.4, 1, [(2.4, yk), (2.8, yk+1), (1.6, yk+2), (.8, yk+3), (0, yk+3.6)]); omtrek(h, -11, 11, -1.4, 1, [(1.8, y1), (2.4, y1+1), (2.4, y1+2.4), (.6, y1+4), (0, y1+4.4)]); k = kuif
    bloemknop(h, 0, k+(yk-k)*.55, (yk-k)*.42, 6, 1.4, 1)
    for s in (1, -1): krul(h, s*6.6, yk-2.6, 2.5, -s, 90, 1.4, .3, [(s*1.6, yk-6)], 1.2); krul(h, s*10.4, yk-1.9, 1.7, s, 90, 1.2, .32, [(s*7.4, yk-4.6)], 1.2); bloemblad(h, s*3, yk-.4, (yk-k)*.62, 3, s*28, 1.4, 1.2)
    bloemblad(h, 0, k+(yk-k)*.3, (yk-k)*.45, 2.6, 0, 1.6, 1.4)
    if rijk: h.vlak([(-9, y1+4), (9, y1+4), (7.4, y1+7.4), (3, y1+9.6), (0, y1+11), (-3, y1+9.6), (-7.4, y1+7.4)], .6, 1); [krul(h, s*6.6, y1+6, 1.8, s, 270, 1.2, .3, None, .8) for s in (1, -1)]; [bloemblad(h, a*.4, y1+4.6, 6.2-abs(a)*.4, 2.6, 180+a*12, 1.6, .9) for a in (-3, 3, 0)]
    else:
        for s in (1, -1): krul(h, s*4.6, y1+5.6, 1.8, s, 270, 1.3, .3, [(s*9.6, y1+4.6)], .8)
        bloemblad(h, 0, y1+4, 4.4, 3, 180, 1.4, .8)


def fig_13(g):
    c = 125.3; dak, voet = [(17, 909), (36, 1009)], [(36, 1009), (47, 1022)]; L = lambda y: 17+(y-909)*.19; D = lambda y: 4.4+(y-909)*.316
    leidak(g, c, [(D(909), L(909), 909), (36, 36, 1009)], 9, 6, 'recht', LEI, (0, 180), dik=.6); leidak(g, c, [(L(909), D(909), 909), (36, 36, 1009)], 9, 6, 'recht', LEI, (90, -90), dik=.6); leidak(g, c, vier_(voet), 9, 6, 'recht', dik=.6); dakrib(g, c, vier_(voet), .9)
    [stok(g, (c+s*L(909), t*D(909), 909), (c+s*36, t*36, 1009), .8, .9) for s in (1, -1) for t in (1, -1)]
    for s in (1, -1):                                                   # de twee stijlen met een vaas, waartussen de opengewerkte nok
        g.zet(LOOD, 0, -4.6, 4.6, [round(v, 2) for x, y in ([(c+s*17.4, 909.6), (c+s*13.4, 885), (c+s*8.4, 885), (c+s*8.4, 909.6)][::-s]) for v in (x, g.H-y)]); doos(g, c+s*13-4.8, c+s*13+4.8, -6, 6, 909.6, 'r1.8+.6', LOOD); doos(g, c+s*10.8-4.6, c+s*10.8+4.6, -4.8, 4.8, 885.4, 'r1.2-1 r1.6', LOOD)
        spil_47(g, c+s*10.8, [(.2, 840), (.6, 846), (.7, 858), (2.6, 859.4), (.9, 861), (.9, 862.6), (3.2, 864), (1.2, 865.4), (1.2, 867), (2.8, 868.4), (2.4, 870), [(2.7, 872), (2.1, 876), (1, 879)], (1.8, 880.2), (2.6, 882.8), (3, 884)], mat=LOOD)
    M = c-8.4, c+8.4; gaten_ = [Point(c+x, 895.4).buffer(1.1) for x in (-5.7, -1.9, 1.9, 5.7)]; [g.vlak((M[0], y0, M[1], y1), u, u, LOOD, gt) for y0, y1, u, gt in ((891, 893, 1.7, ()), (893, 898, .9, gaten_), (898, 899.8, 1.7, ()), (904.6, 906.6, 1.7, ()))]; g.vlak((M[0], 906, M[1], 909.4), 4.4, 4.4, LOOD)
    romp(g, c, 4, [(46.6, 1021.6), (47.4, 1022.6), (46.6, 1024.4), (45.6, 1025), (45, 1027.6), (43.8, 1028.2), (43.4, 1029.8), (39, 1030.4), (35.4, 1030.6), (35.4, 1037), (40, 1037.4), (40.4, 1038.6), (40, 1040.4), (38, 1041.4), (35.4, 1042), (35.4, 1163)])
    Y = [1041.4, 1050.6, 1058.6, 1067, 1073, 1079.6, 1088.2, 1098, 1102.6, 1113, 1124, 1132.6, 1141, 1149, 1157.8, 1163]; gaten_ = [box(-10.4, 1073, 10.4, 1097), box(-10.4, 1123, 10.4, 1153)]

    def muur(h): steenlagen(h, -38.4, 37.4, [1030.6, 1037], 15.2); steenlagen(h, -38.4, 37.4, Y, 15.2, gaten_); raamlijst_13(h, 1077.6, 1096.4, 1067.6, 1057.6, 0); raamlijst_13(h, 1127.6, 1152, 1116.6, 1105.8, 1)
    wanden(g, c, 38.4, muur)


def fig_16(g):
    c = 556.2; kap, kop_ = [[(25.6, 1301), (27, 1304), (41, 1310), (52, 1315), (62, 1320.6), (72.5, 1330), (79.6, 1340), (84.4, 1350), (88, 1360), (91.4, 1370), (94, 1380), (96.4, 1390), (99, 1400), (102.6, 1408), (108, 1413), (112, 1414.6)]], [[(12.6, 1188), (17.4, 1194), (20.6, 1201), (23, 1208), (25, 1214.6)]]
    spil_47(g, c, [(.2, 1091), (.8, 1105), (1, 1118), (2.8, 1121.6), (1, 1124), (2.6, 1127), (1, 1129.6), (1.2, 1131), (3.2, 1133.4), (1.2, 1135), (2.2, 1139), (1.4, 1141.6), (3.8, 1143), (2.4, 1145), (2.8, 1148.6), (1.2, 1151), (3.6, 1154), (1, 1156), (1.4, 1158), (5.4, 1160.4), (6, 1162), (4.6, 1163.6), (1.6, 1165.6), (1.4, 1167.4), (3, 1169.4)], mat=LOOD)
    romp(g, c, 4, [(3.8, 1168.6), (4.4, 1169.6), (5.4, 1172), (8.6, 1173), (9.4, 1174.6), (9, 1176.4), (6.8, 1177.6), (6.4, 1178), (6.4, 1187.4), (12, 1187.8), (12.4, 1188.6)], LOOD)
    straal(g, c, lambda h: plaatje(h, unary_union([band_([(9, 1178), (12.4, 1180), (11.4, 1183.6), (14, 1186), (13, 1188.4)], [2, 2.6, 2.2, 3, 2]), Point(11.6, 1180.4).buffer(1.9), Point(13.6, 1186.4).buffer(2), Polygon([(8.4, 1177.6), (11, 1178), (12, 1188.4), (8.4, 1188.4)])]), 3, 0, LOOD)); romp(g, c, 4, kop_, LEI); leidak(g, c, vier_(kop_), 4.8, 3.9, 'schub', dik=.7, rand=.3, onder=0); dakrib(g, c, vier_(kop_), .7)
    romp(g, c, 4, [(25, 1214.4), (30.4, 1215.4), (31.4, 1216.6), (30.4, 1218.4), [(29.6, 1218.8), (27, 1220), (26, 1222)], (24.6, 1222.6), (24, 1223), (24, 1229), (25, 1229.4), (25, 1231), (24, 1231.6), (24, 1232.4)])

    def lantaarn(h):
        boogwand(h, 24, 1232, 1288.4, [-11.9, 11.9], 9, 1242.6, 1289, 5, None, None, 1.6, .8)
        for a, e in ((-24.8, -14.8), (-5.8, 5.8), (14.8, 24.8)): h.vlak((a, 1279, e, 1288.4), .8, 5)
    wanden(g, c, 24, lantaarn); romp(g, c, 4, [(24.6, 1288), (33.4, 1291), (34.4, 1292.2), (33.4, 1293.6), (32.4, 1294.2), (31.6, 1297), (28.4, 1298), (28, 1299.4), (25.6, 1300), (25.6, 1301.4)], LOOD); romp(g, c, 4, kap, LEI)
    for y0, y1, b, r, vorm in ((1305, 1316, 10.4, 5.4, 'recht'), (1316.4, 1337.4, 10.2, 5.4, 'ruit'), (1337.8, 1362.8, 10.2, 8, 'schub'), (1363.2, 1368.6, 10.2, 5, 'recht'), (1369, 1393.2, 10.2, 6.2, 'ruit'), (1393.6, 1414, 10.2, 5.2, 'recht')): leidak(g, c, vier_(stuk_47(kap, y0, y1)), b, r, vorm, dik=.8, rand=5.4, onder=0, voeg=.3)
    dakrib(g, c, [(r-.8, w-.8, y) for r, w, y in vier_(kap)], 1.7); romp(g, c, 4, [(111, 1414.2), (126.4, 1415), (127.6, 1416.4), (126.6, 1418.4), (125, 1419), [(124.6, 1419.6), (121.6, 1424), (118.6, 1427)], (118, 1427.4), (118, 1430.6), (112.6, 1431.4), (112.6, 1433), (110, 1434), (109.6, 1435.6), (104.4, 1436.2), (104.4, 1438.4), (102.2, 1439), (102.2, 1459.4), (104.6, 1460), (104.6, 1462.4), (102.2, 1463), (101, 1463.4), (101, 1470.4), (101.8, 1470.8), (101.8, 1472)])
    T = [s*x for x in (17.2, 51.6, 86) for s in (1, -1)]

    def fries(h):
        for x in T: h.vlak((x-7.7, 1437.6, x+7.7, 1441), 2.4, 1); triglief(h, x-7.5, x+7.5, 1441, 1459.8, .2, 1.9); h.vlak((x-7.8, 1462.2, x+7.8, 1463.8), 2.2, 1); druppels(h, x-7.6, x+7.6, 1463.8, 1467, 6, 1.1, 1.1)
        for x in (-34.4, 34.4): schijf(h, x, 1450, [(8.2, 0), (8.2, 1.4), (7.4, 1.8), (6.4, 1.8), (5.8, .7), (4.4, .7), (4, 1.6), (3, 1.8), (2.6, .9), (0, .9)], 0, N, 1)
        for x in (-68.8, 0, 68.8): h.b.d.append({'g': maak_47(h, lambda q: ossenkop(q, 0, 1449.6, 0)), 'm': [.76, 0, 0, x, 0, .7, 0, 0, 0, 0, .86, round((h.H-1449.4)*.14, 3)]})
        for s in (1, -1): h.vlak((min(s*98.6, s*101.4), 1439, max(s*98.6, s*101.4), 1459.8), .7, 1)
    wanden(g, c, 102.2, fries)


def maak_47(h, doe):
    """De onderdelen van `doe` als losse lijst, om ze met een eigen matrix te plaatsen."""
    w = Bouw(); w.X = 9e3; doe(Gevel(w, h.H)); return w.d


def fig_15(g):
    c, S2 = 183.6, math.sqrt(.5); H4 = (45, 135, 225, 315); wig = Polygon([(0, 0), (-66, 66), (66, 66)]); erker = Polygon([(0, -33), (33, 0), (0, 33), (-33, 0)]); plan_ = wig.union(erker); B = 33*S2; k = lambda *P: [(r*S2, y) if not isinstance(r, tuple) else [(a*S2, e) for a, e in (r, y)] for r, y in P]
    spits = [(r*S2, r*S2, y) for r, y in ((2.6, 1180), (6.4, 1200), (15, 1240), (22, 1270), (27.4, 1284.6), (32.4, 1292.4))]
    spil_47(g, c, [(.3, 1139), (1.8, 1142), (.7, 1145), (.8, 1148), (4, 1148.4), (4, 1152), (1.3, 1153), (1.3, 1155), (3.4, 1158), (1.3, 1160.6), (2, 1166), (1.9, 1173), (5, 1173.6), (5, 1177), (2.4, 1177.8), (3.4, 1179), (3.2, 1181)], mat=LOOD); leidak(g, c, spits, 4.6, 4.2, 'ruit', LEI, H4, dik=.7); dakrib(g, c, spits, .8, LOOD, VIER, r1=.6)
    def luik(h): gat = Polygon([(-2.6, 1238.6), (0, 1228), (2.6, 1238.6)]); h.vlak([(-4.6, 1240.4), (0, 1221.6), (4.6, 1240.4)], 0, 8, LOOD, [gat]); h.vlak(gat.buffer(.2), -.7, 1.4, ZWART); h.vlak([(-5.6, 1240.4), (0, 1219.6), (5.6, 1240.4), (4.4, 1240.4), (0, 1224), (-4.4, 1240.4)], .7, 6, LOOD)
    wanden(g, c, 13.4, luik, H4); vloer_47(g, wig.buffer(-1, join_style=2), 1294, 1475, c, MORTEL); romp(g, c, 4, [(B-1.6, 1292), (B-1.6, 1428)], MORTEL, 45)
    ringlijst(g, plan_, [(-1, 1291.6), (3.4, 1292), (3.8, 1293.4), (3, 1295), (1.4, 1295.6), (1.4, 1299.4), (.6, 1300), (0, 1301)], HOUT, 5, c); vloer_47(g, plan_, 1291.8, 1294, c, LOOD); ringlijst(g, plan_, [(0, 1419.6), (1.4, 1420.4), (1.4, 1422), (3, 1422.6), (4.6, 1424.6), (4.4, 1426.4), (2, 1427.6), (0, 1428.6)], N, 5, c); romp(g, c, 4, k((33.6, 1428), (30, 1429), (28.6, 1430.6))+[[(r*S2, y) for r, y in ((27, 1431), (22, 1434.6), (16, 1439), (12, 1443.4), (8.6, 1449.6), (6.6, 1456), (5.6, 1461))]]+k((7, 1462), (7, 1464), (5.6, 1465.6), (4, 1469), (3.4, 1473.6), (.6, 1474.6)), N, 45)
    for s in (-1, 1):                                                   # de twee muren, schuin naar achteren
        def muur(h, s=s):
            a, e = sorted((s*B, s*92.6)); [h.baksteen((a, y0, e, y1), n, 9.4, (), .6, .4, BAK, 1.6, rest=.05) for y0, y1, n in ((1301, 1340, 11), (1347, 1369, 6), (1376, 1402, 7))]; [h.vlak((a, y0, e, y1), .9, 1.6) for y0, y1 in ((1340.2, 1346.8), (1369.2, 1375.8), (1402.2, 1411.8))]; steenlagen(h, a, e, [1412, 1420], 14, uit=.6); steenlagen(h, *sorted((0, s*92.6)), [1428.6, 1437, 1445.4, 1453.8, 1462, 1474], 15, uit=.6)
            for x in (31, 88): [h.vlak((min(s*x-3, s*x+3), 1410, max(s*x-3, s*x+3), 1412), 2.4, 1), h.vlak((s*x-2.4, 1412, s*x+2.4, 1420), 1.6, 1)]
            for i in range(24): x = s*(27+i*2.9); h.vlak((x-.8, 1296, x+.8, 1299.2), 2.4, -1, HOUT)
        wanden(g, c, 0, muur, (45*s,))

    def zijde15(h):
        W = 13.8; [h.vlak((-B+1.2+i*2.93, 1296, -B+2.8+i*2.93, 1299.2), 2.4, -1, HOUT) for i in range(16)]; h.vlak((-B, 1300.6, B, 1313.6), 0, 1.6, HOUT); h.vlak((-W-2, 1303, W+2, 1311.6), .6, 0, HOUT, [box(-W, 1304.6, W, 1310)])
        omtrek(h, -B+3, B-3, 0, 1.6, [(1, 1313.4), (1.4, 1314.4), (.6, 1316), (0, 1316.6)], mat=HOUT)
        for s in (1, -1): x = sorted((s*(W+.8), s*B)); h.vlak((x[0], 1316, x[1], 1411), 0, 1.6, HOUT); h.vlak((x[0]+2.2, 1319, x[1]-2.2, 1374), .7, 0, HOUT); omtrek(h, x[0]+1.4, x[1]-1.4, 0, 1, [(.8, 1375), (1.6, 1376), (1.6, 1379), (.4, 1380.6), (0, 1381)], mat=HOUT)
        lichten_ = [box(a, y0, a+W-2, y1) for a in (-W+.6, 1.4) for y0, y1 in ((1318.6, 1339.6), (1348, 1374.6))]; h.vlak((-W-.8, 1316, W+.8, 1377), -.3, 1.6, HOUT, lichten_); [(rand_(h, v, [(0, 0), (0, .6), (.9, .6), (1.2, -1)], -.3, 1, HOUT, 1), h.vlak(v.buffer(.2), -1.2, 1.7, GLAS)) for v in lichten_]
        [h.vlak(box(a, 1364, a+W-2, 1374.8), -1., 1.6, WIT) for a in (-W+.6, 1.4)]; omtrek(h, -W-.8, W+.8, 0, 1.6, [(.9, 1340.4), (1.4, 1341.4), (1.4, 1344.6), (.4, 1346.4), (0, 1347)], mat=HOUT); omtrek(h, -W-3, W+3, 0, 1.6, [(1.6, 1377), (2, 1378), (2, 1381.6), (.8, 1383), (0, 1384)], mat=HOUT)
        h.vlak((-W-.8, 1383, W+.8, 1404.6), -.6, 1.6, HOUT); [h.vlak((-W+i*2.3+.12, 1385, -W+(i+1)*2.3-.12, 1403.6), -.3, 1, HOUT) for i in range(12)]; [plaatje(h, LineString([(-W-1, u), (W+1, v)]).buffer(1.3, cap_style=2).intersection(box(-W-.8, 1384.4, W+.8, 1404)), 1.2, .3, HOUT) for u, v in ((1384, 1404.4), (1404.4, 1384))]
        omtrek(h, -B, B, 0, 1.6, [(.8, 1404), (1.4, 1405), (1.4, 1409), (.6, 1410.4), (0, 1411)], 0, 0, mat=HOUT); h.vlak((-B, 1410.8, B, 1420), -.8, .6, HOUT)
        for x in (-19, -6.4, 6.4, 19): omtrek(h, x-2.4, x+2.4, .8, 1.6, [(2.2, 1411), (2.2, 1413), [(2, 1414), (1.4, 1418), (.6, 1420)]], mat=HOUT)
    wanden(g, c, B, zijde15, H4)


def fig_14(g):
    c, R, X0, X1 = 993, 28.5, -53, -19; huis = box(X0, 0, X1, 50); vrij = lambda n, a0=0.: tuple(a0+360*i/n for i in range(n) if not 92 < (-(a0+360*i/n)) % 360 < 136); K = [(4.4, 917), (12.4, 945), (33, 1018)]
    spil_47(g, c, [(.4, 846), (1, 852), (2.6, 854), (1, 857), (1.2, 863), (4, 865.6), (1.6, 868), (2.6, 870), (1.8, 873), (2, 878), (4.4, 882.6), (2, 886), (3.8, 891), (3.4, 898), (1.4, 904), (5.4, 909.6), (3, 913.6), (4.6, 916.4), (4.4, 918)], mat=LOOD); gedraaid(g, c, 0, [(4.4, 917), (12.4, 945), (13.4, 945.6), (13, 947.4)], None, 0, LOOD)
    for y, r in ((917.6, 4.8), (928, 7.7), (938.6, 10.8)): gedraaid(g, c, 0, [(r, y-1), (r+.8, y), (r+.8, y+1), (r+.3, y+1.6)], None, 0, LOOD); wanden(g, c, r, lambda h: krul(h, 0, y-1.4, 1.3, 1, 90, 1.2, .5, None, 1.6, LOOD), tuple(range(0, 360, 45))); straal(g, c, lambda h: steel(h, vloei([(r, y+1.4), (r+2.4, y+.6), (r+3.4, y-1.4), (r+2, y-2.6)], 4), 1, .6, 0, 1, LOOD), tuple(range(22, 382, 45)))
    leidak(g, c, rond_(K[1:], 24), 5.4, 4.3, 'recht', LEI, vrij(24, 7.5), dik=.55)
    P = [(X1+4, 4, 1018), (X0, 4, 1018), (X0, -36, 949.4)]; Q = [(X1+4, 4, 1018), (X1+4, -50, 1018), (X0, -50, 949.4), (X0, -36, 949.4)]; [dakvlak(g, [(c+x, u, y) for x, u, y in V], 1.6, LEI, (8, 4.4, 'recht'), b) for V, b in ((P, (0, 1)), (Q, (1, 0)))]; stok(g, (c+X1+4, 4, 1018), (c+X0, -36, 949.4), 1, 1)

    def lijst14(L):                                                     # dezelfde lijst rond de toren en langs de muren
        gedraaid(g, c, 0, [(R+a, y) for a, y in L]); ringlijst(g, huis, L, N, 5, c)
    for L in ([(4.4, 1017.4), (5.8, 1018.6), (5, 1021), (3, 1022.6), (2.6, 1025.4), (1.4, 1027), (0, 1028)], [(-.2, 1043), (.9, 1043.6), (.9, 1045), (.1, 1045.6), (.1, 1049.6), (.9, 1050.2), (.9, 1053.4), (3.4, 1054), (3.4, 1056.6), (.4, 1057.4)], [(0, 1069), (1.6, 1070), (2.2, 1071.4), (.6, 1073), (.6, 1075), (0, 1076)], [(0, 1114.4), (1.8, 1115.2), (2.4, 1117), (1, 1118.8), (0, 1119.4)], [(0, 1137.6), (1.6, 1138.4), (2, 1140), (.8, 1141.8), (0, 1142.4)], [(0, 1177.4), (2.4, 1178.4), (2.9, 1180), (1.6, 1182), (1.6, 1184), (.6, 1185.6), (0, 1186.4)]): lijst14(L)
    gedraaid(g, c, 0, [(R-1.6, 1019), (R-1.6, 1187)], None, 0, MORTEL); vloer_47(g, huis.buffer(-1.6, join_style=2), 1019, 1232, c, MORTEL); f = R*math.tan(math.pi/24)

    def rij(h): [h.baksteen((-f, y0, f, y1), n, 2*f, (), 0, .45, N, 1.4, rest=.02) for y0, y1, n in ((1076, 1114.6, 5), (1119.4, 1137.8, 2), (1142.4, 1177.6, 5))]; h.vlak([(-2.3, 1057), (2.3, 1057), (2.3, 1066), (1.6, 1069.4), (-1.6, 1069.4), (-2.3, 1066)], 2.6, 1); [h.vlak((-2.3, y, 2.3, y+1.2), 3, 0) for y in (1059, 1062.6)]
    wanden(g, c, R, rij, vrij(24, 7.5)); e = R*math.tan(math.pi/12); raam = box(-4.4, 1029.4, 4.4, 1041.4)

    def zolder(h): h.vlak((-e, 1027.8, e, 1043.4), 0, 1.4, N, [raam]); h.vlak(raam.buffer(.2), -1.2, 2, ZWART); h.vlak((-5.4, 1041.2, 5.4, 1042.8), .9, 0); h.vlak((-.3, 1029.4, .3, 1041.4), -.6, 1, HOUT)
    wanden(g, c, R, zolder, tuple(a for a in vrij(12, -6) if not 20 < a % 360 < 70))
    def wand14(h, L, keer):
        x = lambda v: v if not keer else L-v; a = lambda p, q: tuple(sorted((x(p), x(q)))); ramen = [box(a(p, q)[0], 1029.4, a(p, q)[1], 1041.4) for p, q in ((1, 7), (12, 20))]; h.vlak((0, 1027.8, L, 1043.4), 0, 1.6, N, ramen); [h.vlak(v.buffer(.2), -1.2, 2, ZWART) for v in ramen]
        [h.baksteen((0, y0, L, y1), n, 9.6, (), 0, .45, N, 1.6, rest=.05) for y0, y1, n in ((1076, 1114.6, 5), (1119.4, 1137.8, 2), (1142.4, 1177.6, 5))]; [(h.vlak((q-2.3, 1057, q+2.3, 1069), 2.6, 1), [h.vlak((q-2.3, y, q+2.3, y+1.2), 3, 0) for y in (1059, 1062.6)]) for q in [4+7.5*i for i in range(int((L-3)/7.5))]]
        steenlagen(h, 0, L, [1186.4, 1194, 1201.6, 1209.2, 1212.6], 11, d=1.6); steenlagen(h, 0, L, [1217.4, 1225, 1232], 11, d=1.6); h.vlak((a(L-7, L)[0], 1186.4, a(L-7, L)[1], 1232), 1.2, 1.6)
    op_vlak(g, (c+X0, 0), (c+X1, 0), lambda h, L: wand14(h, L, 0)); op_vlak(g, (c+X1, 0), (c+X1, -50), lambda h, L: wand14(h, L, 1)); ringlijst(g, huis, [(0, 1212), (2, 1212.8), (2.6, 1214.4), (1.6, 1216.6), (0, 1217.6)], N, 4, c)
    gedraaid(g, c, 0, [(29, 1185.6), (27.4, 1187), (28, 1189), [(28.4, 1190), (28, 1193), (26, 1195.4)], (26, 1196.4), (27.4, 1197), (27.8, 1198.8), (26.8, 1200.4), [(26.4, 1200.8), (22, 1204), (17.6, 1208)], (16.4, 1209), (18.4, 1210.4), (18.6, 1212.6), [(18, 1213.4), (15.6, 1216.4), (11.4, 1218.4)], (11, 1219.4), (12.6, 1220.6), [(12.4, 1221.4), (10.4, 1226), (5, 1229.6)], (.6, 1231)])

    def erker14(h):                                                     # de vensterrij op de hoek
        kast = lambda b, y0, y1, u, P=(), t=14: omtrek(h, -b, b, -u, t, [(0, y0), *P, (0, y1)])
        kast(12.4, 1006, 1054, 0); p = box(-5.6, 1018, 5.6, 1049); h.vlak((-10.8, 1016.6, 10.8, 1050), .5, 0, N, [p]); h.vlak(p, .3, 0, ZWART); h.vlak((-.4, 1018, .4, 1049), .7, 0, HOUT); h.vlak((-5.6, 1032, 5.6, 1033), .7, 0, HOUT)
        for s in (1, -1): gedraaid(h, s*8.8, .6, [(2.2, 1016.6), (2.2, 1018), (1.6, 1019), (1.4, 1021), (1.6, 1045), (2.3, 1046.4), (2.3, 1049.6)])
        kast(12.4, 1002.4, 1007, 0, [(3.4, 1002.4), (3.8, 1003.4), (2.6, 1005), (1, 1006.4)]); kast(12.4, 1012.4, 1016.8, 0, [(1.6, 1013), (2, 1014.4), (.6, 1016)]); kast(12.4, 1049.6, 1054.6, 0, [(1.4, 1050), (2.4, 1051), (2.4, 1053.6)])
        kast(11.6, 1054, 1076, -3, [[(5, 1055), (4.6, 1060), (1.6, 1066), (0, 1070)], (1, 1071), (1, 1074)])
        top = unary_union([Point(0, 995).buffer(8.4).intersection(box(-20, 980, 20, 1002.6)), box(-12, 997.6, 12, 1002.6)]); h.vlak(top, 0, 12); kring(h, 0, 995, 4.4, [(0, 0), (0, 1.2), (1.6, 1.2), (1.8, 0)], 0, N, 1); schijf(h, 0, 995, [(2.6, 0), (2.2, 1), (0, 1.4)], 0, N, 1); [krul(h, s*10.6, 997.4, 2.6, s, 90, 1.4, .34, [(s*7, 991)], 0) for s in (1, -1)]
        romp(h, 0, 4, [(3.4, 980.6), (3.8, 981.6), (3, 983.4), (2.4, 984), (2.4, 987), (4, 988)], N, 0, -4); p = box(-4.6, 1081, 4.6, 1110); kast(10.4, 1076, 1114.6, -5, [], 10); h.vlak((-9, 1078, 9, 1112), -4.5, 6, N, [p]); h.vlak(p, -4.8, 6, ZWART); h.vlak((-4.6, 1090, 4.6, 1092), -4.2, 6)
        for s in (1, -1): gedraaid(h, s*7.4, -4.4, [(1.8, 1078), (1.8, 1080), (1.2, 1081), (1.2, 1107), (1.8, 1108.6), (1.8, 1112)])
        kast(8, 1119, 1138, -7.4, [], 10); h.vlak((-5.6, 1122, 5.6, 1135), -7, 9, N); kast(6.4, 1142, 1178, -8, [], 10); h.vlak((-3, 1146, 3, 1174), -7.6, 9, ZWART)
    wanden(g, c, 38, erker14, (45,))


def kromme_47(h, P, r=.8, mat=LOOD):
    """Een ronde lijst door de ruimtelijke punten P = [(x, uit, y), ...]."""
    for a, e in zip(P, P[1:]): stok(h, a, e, r, r, mat)


def bies_11(g, c, r, y0, y1):
    """Een loden band om het dak met schuine streepjes."""
    romp(g, c, 4, [(r, y0-.2), (r+1.3, y0), (r+1.3, y1), (r, y1+.2)], LOOD); n = round(2*r/4.4)
    wanden(g, c, r+1.3, lambda h: [h.vlak([(-r+i*2*r/n+.6, y1-.5), (-r+i*2*r/n+2, y1-.5), (-r+i*2*r/n+3.6, y0+.5), (-r+i*2*r/n+2.2, y0+.5)], .3, 0, ZWART) for i in range(n)])


def topgevel_11(h):
    """De opengewerkte top op vier stijlen; het nulvlak ligt in het hart van de stijlen, 64 voor de as."""
    k = 42.6/83.; vak = Polygon([(0, 766), (-38.6, 841), (38.6, 841)]); h.vlak(vak, 7, -5, ZWART); X = (-38.6, -13, 13, 38.6)
    h.lijst([(-44.6, 846), (0, 758), (44.6, 846)], [(0, 0), (0, 3), (1, 3.6), (3.4, 3.6), (4, 2.4), (4, 0)], 11, 4, HOUT, 3); h.lijst([(-40.4, 843), (0, 763.6), (40.4, 843)], [(0, 0), (0, 1.2), (1.4, 1.2), (1.4, 0)], 11, 5, WIT, 3)
    for x in X: y = 763+abs(x)/k*.98; h.vlak((x-1.1, min(y+3, 838), x+1.1, 852), 9, -4.5, HOUT); omtrek(h, x-1.2, x+1.2, -9.6, -4, [(.8, 848), (1, 850), [(.8, 851), (-.6, 854.6)]], mat=HOUT)
    for y, b in ((807.6, 22), (838.6, 38)): h.vlak((-b, y-.9, b, y+.9), 9, -4.5, HOUT)
    def krul11(x, y, r, s, a=90, aan=None): krul(h, x, y, r, s, a, 1.35, .5, aan, 7.2, KOPS)
    for s in (1, -1):
        krul11(s*4.2, 782, 2.6, s, 90, [(0, 772)]); krul11(s*4.6, 792, 3.6, s, 270, [(0, 798)]); krul11(s*6, 802, 4.6, -s, 90, [(s*1, 795)]); krul11(s*17.4, 803.6, 2.8, s, 270)
        for m, b in ((6.4, 5), (20, 5), (30.6, 3.6)): krul11(s*m, 825, b, s, 90, [(s*(m-b*.6), 836)]); krul11(s*(m-.4), 814.6+(m > 30)*3, b*.62, -s, 270, [(s*(m-b*.5), 821)]); bloemblad(h, s*(m+b*.2), 836, 6, 3, s*50, 1.4, 7.2, mat=KOPS)
        [bloemblad(h, s*x, y, l, b, s*a, 1.6, 7.2, mat=KOPS) for x, y, l, b, a in ((1.4, 790, 8, 3, 14), (1.2, 806, 9, 3.4, 40), (9, 806, 6, 3, -20), (15, 836, 11, 4, 0), (24.4, 836, 12, 4, 6), (11.4, 836, 11, 4, 12), (34, 837, 8, 3, -28), (2, 836, 10, 4, -6), (17, 806, 8, 3, -10), (13.6, 822, 9, 3, -4), (26, 822, 7, 3, -24))]
    for a, e in zip(X, X[1:]):                                          # de boogjes en schoren tussen de stijlen
        m = (a+e)/2; b = (e-a)/2-1; h.vlak(box(m-b, 839, m+b, 849).difference(Polygon(vloei([(m-b, 850), (m-b+1.6, 845), (m-b+5, 846), (m-3.4, 841.6), (m, 843.4), (m+3.4, 841.6), (m+b-5, 846), (m+b-1.6, 845), (m+b, 850)], 5)).buffer(0)), 8, -5, HOUT)
    for x in X: h.vlak((x-1.2, 846, x+1.2, 879), 1.2, 1.2, HOUT); console_47(h, (x,), [(1, 868), (1, 846), (10, 846), (10, 849), [(8, 850), (4, 856), (2.6, 864)]], 1.8, HOUT)
    for y0, y1, u in ((851, 853, 1.8), (853, 858, 1), (869, 871, 1), (873.6, 878, 1.4)): h.vlak((-39.8, y0, 39.8, y1), u, .8, HOUT)
    for a, e in zip(X, X[1:]):
        for u, v in ((a, e), (e, a)): plaatje(h, LineString([(u, 858), ((u+v)/2, 870)]).buffer(.9, cap_style=2).intersection(box(a, 858, e, 870)), 1.4, .2, HOUT)


def fig_11(g):
    c = 830.4; dak = [(12, 665), (56, 840), (65, 870), [(74, 900), (80, 910), (89, 920), (98, 930.6)]]; onder = [(78, 1008), (93.4, 1047)]
    spil_47(g, c, [(.2, 530), (.7, 549), (.8, 570), (4, 571), (1.5, 573.4), (3.6, 576), (1, 577), (1, 581), (7.4, 582), (5, 585.6), (2.6, 588), (1, 590), (4.6, 592), (1.2, 594), (1, 599.4), (4.8, 600), (4.6, 603), (1.4, 604.4)])
    vlag = Polygon([(c, 551.4), (c+20.6, 551.4), (c+18, 553.6), (c+14.6, 556), (c+18, 557.4), (c+20.6, 560.4), (c, 560.4)]); vaantje(g, c, vlag, .7); [strip(g, [(c-9, y), (c+20, y)], .9, 1, 0) for y in (551.6, 560)]; [bal(g, c-9.6, 0, y, 1.4, STAAL) for y in (551.6, 560)]
    romp(g, c, 4, [(1.3, 603), [(2, 612), (3.6, 628), (6.4, 645), (11.4, 662)], (13.4, 663.6), (13.4, 665.4), (12, 666.4)], LOOD); leidak(g, c, vier_(dak), 7.4, 4.4, 'recht', dik=.6); dakrib(g, c, vier_(dak), .9)
    for y0, y1, r in ((768.4, 772, 38.8), (867, 871, 65), (902.4, 906, 78)): bies_11(g, c, r, y0, y1)
    A, B, C, D = (0, 80, 762), (0, 38, 773), (44, 80, 842), (38, 48, 842); w = Bouw(); w.X = 9e3; h = Gevel(w, g.H)
    for s in (1, -1): dakvlak(h, [(s*x, u, y) for x, u, y in ((A, B, D, C) if s > 0 else (A, C, D, B))], 1.4, LEI, (7.4, 4.4, 'recht'), (s, 0)); h.zet(HOUT, 2, h.H-842.6, h.H-840.8, [round(v, 2) for x, u in ((40, 80), (44, 80), (39, 48), (35, 48))[::s] for v in (s*x, -u)])
    stok(h, (0, 80, 761), (0, 36, 772.6), 1.2, 1.2); spil_47(h, 0, [(.4, 723), (.7, 725), (2.8, 725.6), (.7, 727), (.7, 733), (4, 735), (1.2, 736.6), (3.4, 739), (.8, 740.6), (.8, 746), (4.2, 748), (3.6, 751), (1.6, 753.6), (1, 757), (2, 761)], 78); haak_47(h, 0, [(.6, 740), (3.6, 739), (5.4, 735.6)], .7, .5, VIER, 78)
    [g.b.d.append({'g': [los_kopie(e)], 'm': [round(v, 5) for v in (math.cos(t), -math.sin(t), 0, c, math.sin(t), math.cos(t), 0, 0, 0, 0, 1, 0)]}) for e in w.d for t in (0, math.pi/2, math.pi, -math.pi/2)]; wanden(g, c, 64, topgevel_11)

    def schort(h, f):                                                   # het voorschot onder de stijlen, tegen het dak
        h.vlak(f(box(-45, 878.6, 45, 889)), 2.6, 0, HOUT); [h.vlak(f(box(-45+i*6, 878.6+j*3.5+.15, -39+i*6-.3, 882+j*3.5)), 3.2, -2, LEI) for i in range(15) for j in range(3)]; h.vlak(f(box(-41, 889, 41, 905.6)), .8, 1, ZWART)
        for x in (-38.6, -13, 13, 38.6): h.vlak(f(box(x-1.6, 889, x+1.6, 916)), 3, 0, HOUT); h.vlak(f(box(x-2.2, 902, x+2.2, 904)), 3.6, 0, HOUT)
        for m in (-25.8, 0, 25.8): h.vlak(f(box(m-11.4, 889, m+11.4, 899).difference(Polygon(vloei([(m-11.4, 900), (m-10, 895.6), (m-7, 897), (m-4.6, 893), (m-2, 892), (m, 893.4), (m+2, 892), (m+4.6, 893), (m+7, 897), (m+10, 895.6), (m+11.4, 900)], 5)).buffer(0))), 2.4, 0, HOUT); h.vlak(f(box(m-3.4, 893, m+3.4, 905)), 1.6, 0, HOUT)
    schuinvlak(g, c, (68, 878), (81, 916), schort)
    romp(g, c, 4, [(98.4, 930.4), (101, 932.4), (101.2, 935), (97, 937.4), (90, 938.4), (72, 938.6), (72, 939.4)], HOUT)
    wanden(g, c, 101, lambda h: [h.vlak((-99+i*6+.6, 932.8, -99+i*6+3.4, 934.6), .5, 0, WIT) for i in range(33)])

    def stoel(h):                                                       # de klokkenstoel: stijlen, schoren en het hek van de omgang
        for s in (1, -1):
            h.vlak([(s*62, 938), (s*70, 938), (s*70.8, 996), (s*62.6, 996)], 0, 7, HOUT); h.vlak((min(s*41, s*49), 938, max(s*41, s*49), 996), -.6, 6.4, HOUT)
            h.vlak(Polygon(vloei([(s*62.4, 951), (s*60, 944), (s*56, 941.6), (s*51, 944), (s*48.6, 951)], 6)+[(s*48.6, 938), (s*62.4, 938)]), -1.4, 5, HOUT)
        for x in (-39, -13, 13, 39): h.vlak((x-1.5, 938, x+1.5, 996), 1.6, 1, HOUT); h.vlak((x-2, 957, x+2, 959), 2.2, 1, HOUT)
        for m in (-26, 0, 26): h.vlak(box(m-11.6, 938, m+11.6, 953).difference(Polygon(vloei([(m-11.6, 954), (m-10.4, 947.6), (m-6, 948.6), (m-5.6, 943), (m-2, 940.6), (m, 942.6), (m+2, 940.6), (m+5.6, 943), (m+6, 948.6), (m+10.4, 947.6), (m+11.6, 954)], 5)).buffer(0)), .8, .6, HOUT)
        h.vlak((-39, 969.6, 39, 971), 1.2, 1, HOUT); h.vlak((-39, 971, 39, 977), .2, 1, KOPS)
    wanden(g, c, 70.6, stoel); romp(g, c, 4, [(4, 938.4), (4, 996)], HOUT)
    for x in (-27.6, 27.6):                                             # twee klokken aan een balk
        gedraaid(g, c+x, 42, [(1, 943.6), (2.6, 944.4), (2.6, 947), [(4.6, 947.6), (5.8, 949.4), (6.2, 955), (7.2, 960), (10, 964.4)], (10, 966), (8.4, 966)], None, 0, GEEL); bal(g, c+x, 42, 967.4, 1.6, STAAL); g.vlak((c+x-9, 940, c+x+9, 944), 45, -39, HOUT); [plaatje(g, LineString([(c+x+s*2, 944), (c+x+s*7, 951)]).buffer(.7), 1, 44, STAAL) for s in (1, -1)]
    [stok(g, (c+s*3, 0, 962), (c+s*13, 0, 948), 1.6, 1.6, HOUT) for s in (1, -1)]
    romp(g, c, 4, [(88, 992.6), (92, 994.6), (92.4, 996.6), (91, 998.4), (84, 999.4), (78, 1000), (78, 1009)], HOUT)

    def hek(h):
        h.vlak((-87.4, 974.6, 87.4, 977.2), .8, .8, HOUT); h.vlak((-87.4, 991.4, 87.4, 993.4), .6, .6, HOUT); n = 8; b = 174.8/n
        for i in range(n):
            m = -87.4+(i+.5)*b; h.vlak((m-b/2-.9, 977, m-b/2+.9, 992), .8, .8, HOUT)
            for s in (1, -1): x = m+s*5.2; steel(h, [*vloei([(m, 978.4), (m+s*2, 984), (m+s*1.2, 990.6)], 4)], .8, .8, 0, 1, HOUT); steel(h, spiraal(x, 983, 3.6, s, 180 if s > 0 else 0, 1.15), 1, .5, 0, 1, HOUT); steel(h, vloei([(m+s*1.4, 989), (x, 989.6), (m+s*9.6, 985.6), (m+s*9.8, 979)], 4), .8, .6, 0, 1, HOUT); bol(h, x, 983.4, 1.1, 1.1, hoog=1, uit=0, mat=HOUT)
        spil_47(h, -87.4, [(.4, 969.6), (1.8, 971.4), (1.8, 973), (1, 974), (1.6, 975), (1.6, 994)], mat=HOUT)
    wanden(g, c, 87.4, hek)

    def kraag(h):
        for i in range(27): h.vlak((-76.4+i*5.8, 1000, -76.4+i*5.8+2.4, 1008.6), .5, 0, ZWART)
        console_47(h, (-66, -40, -13.4, 13.4, 40, 66), [(-1, 999), (11, 999), (11, 1001), [(9.6, 1003), (6.6, 1003.4), (6.4, 1006.6)], (7.4, 1008.6), [(6.4, 1011), (4.6, 1012), (5.4, 1016)], (4.4, 1018.6), (2, 1018.6), (-1, 1010)], 3.4, HOUT)
    wanden(g, c, 78, kraag); leidak(g, c, vier_(onder), 7.4, 4.1, 'recht', dik=.6); dakrib(g, c, vier_(onder), .9); bies_11(g, c, 93, 1046, 1049.6)
    romp(g, c, 4, [(92, 1046), (96, 1050), (103, 1053.6), (103.4, 1056), (101.6, 1057.6), (101.4, 1060.4), [(100.4, 1060.8), (97.4, 1062), (95.6, 1065)], (94, 1066), (91.4, 1066.6), (91.4, 1156)])

    def muur(h):
        h.vlak((-93, 1065, 91, 1071), 0, 2); h.vlak((-93, 1071, 91, 1081.4), -1.2, 2); rand_(h, box(-92.6, 1071, 92.6, 1081.4), [(0, 0), (0, 1), (.9, 1), (.9, 0)], -1.2, 1, N, 1); m = 1076.2; steel(h, [(x*.5-90, m+2.6*math.cos(math.pi*(x*.5)/11.6)) for x in range(361)], .5, .5, -1.2, 1.2)
        for i in range(15): x = -84.2+i*11.6; s = 1 if i % 2 else -1; steel(h, spiraal(x+3, m+s*.2, 3.1, s, 180, 1.5), .6, .4, -1.2, 1.2); bloemblad(h, x-3, m+s*1, 4.4, 1.8, 90-s*50, 1, -1.2)
        spleten = [box(-56.4, 1081.8, -52, 1096.8), box(48.6, 1081.8, 53, 1096.8)]
        for y0, y1, J in ((1081.4, 1097, (-93, -74.4, -54.2, -28.4, -11.6, 10.4, 28.6, 50.8, 73.6, 91)), (1097, 1113, (-93, -64.4, -41.4, -1.8, 38.6, 62.6, 91)), (1113, 1127.4, (-93, -74.4, -50, -20, 10.4, 40, 73.6, 91)), (1127.4, 1141.6, (-93, -64.4, -38, -1.8, 38.6, 62.6, 91)), (1141.6, 1156, (-93, -74.4, -50, -20, 10.4, 40, 73.6, 91))): [h.vlak(q, 0, 2) for a, e in zip(J, J[1:]) for q in delen(box(a+.3, y0+.3, e-.3, y1-.3).difference(unary_union(spleten)))]
        [h.vlak(v, -1.4, 2, ZWART) for v in spleten]
    wanden(g, c, 93, muur)


def lantaarn_9(g, c):
    mid = tuple(a+22.5 for a in ACHT_8); kap = [[(12, 637), (16.6, 641), (21, 648), (24, 656), (26.4, 665), (29.6, 674), (32.4, 677)]]
    spil_47(g, c, [(.2, 492), (1.4, 517), (2, 521), (5.2, 523.6), (5.4, 526), (2.4, 528.6), (1.6, 531), (1.8, 537), (6, 540), (5.6, 542), (3, 544.6), (3, 548)], mat=LOOD); romp(g, c, 8, [(3, 546), (8.4, 612), (8.4, 618)], LOOD); dakrib(g, c, acht_([(3, 547), (8.4, 612)]), .6, LOOD, mid)
    wanden(g, c, 13, lambda h: [(h.vlak([(-3.6, 625), (-3.6, 617), (-1.6, 613), (0, 604.6), (1.6, 613), (3.6, 617), (3.6, 625)], 0, 1.4, LOOD), bol(h, 0, 618.6, 1.6, 2.2, hoog=1.2, uit=0, mat=LOOD))], ACHT_8); straal(g, c, lambda h: spil_47(h, 13.8, [(.2, 604.6), (.9, 611), (1.9, 615), (1.1, 617), (1.6, 624.4)], mat=LOOD), mid)
    romp(g, c, 8, [(13.4, 616), (13.4, 617.6), (11.4, 618), (11.4, 621.6), (13.4, 622.6), (13.6, 625), (12, 627), (10.4, 628), (10.4, 631.6), (12.6, 632.6), (13.4, 634.6), (12.4, 636.6), *kap, (33, 678.6), (31.6, 680), (31, 680.4), (31, 687), (33.4, 688), (33.8, 690), (32, 691.6), (30, 692.4), (30, 693)], LOOD)
    leidak(g, c, acht_(kap), 5.4, 2.7, 'recht', LEI, ACHT_8, dik=.45, rand=1.6, onder=0); dakrib(g, c, acht_(kap), 1.3, LOOD, mid)

    def kapvlak(h): plaatje(h, ruit4(0, 662, 2.6, 3.4), 1, 26.4, LOOD); bol(h, 0, 662, 1.3, 1.6, hoog=1, uit=26.9, mat=LOOD); [bloemblad(h, a*.9, 640, 11-abs(a)*1.6, 2.6, 180+a*7, 1.4, 17.4, mat=LOOD) for a in (-2, 2, -1, 1, 0)]
    wanden(g, c, 0, kapvlak, ACHT_8); straal(g, c, lambda h: (krul(h, 36, 672.4, 3.2, -1, 270, 1.4, .4, [(33, 680)], 0, LOOD), bloemblad(h, 34, 690, 9, 5, 10, 2, 0, mat=LOOD), steel(h, vloei([(33, 690), (37, 686), (36, 680), (38.6, 676)], 5), 2, 1.4, 0, 1, LOOD)), mid)
    W = 29.6*T8
    def boog9(h): boogwand(h, W, 692.4, 730, [0], 7.4, 701.6, 731, 4, (700.6, 703, .9), (727, 730.4, .8), 1.3, .9); [h.vlak((min(s*8.6, s*9.6), 704, max(s*8.6, s*9.6), 726), .4, 0) for s in (1, -1)]
    wanden(g, c, 29.6, boog9, ACHT_8); straal(g, c, lambda h: (bal(h, 33.4, 0, 727, 3, N), gedraaid(h, 32, 0, [(1.3, 692), (1.3, 700), (2, 701), (2, 702.6), (1.3, 703.6), (1.3, 723.6)])), mid)
    romp(g, c, 8, [(41, 730), (41.4, 731.4), (40, 732.4), (40, 736), (38.6, 737.2)], N, 0, 0, 4); romp(g, c, 8, [(39, 753), (40.4, 753.8), (40.4, 756), (39.6, 756.6), (39.6, 759.6), (42.6, 760.2), (43.4, 761.6), (42, 763.4), (38, 765.4), (36, 766.4), (35, 768), (33, 776), (33.4, 777.4), (31.4, 778.6), (31, 779), (31, 787.6), (33, 788.4), (33.4, 790), (32.8, 792), (31.4, 793), [(31.6, 793.4), (34, 796), (37.6, 797.4)], (38.4, 798.4), (38.4, 801.4), (34, 802)])
    b = 39.4*T8

    def hek9(h):
        for s in (1, -1): h.vlak((min(s*b*.6, s*b), 737, max(s*b*.6, s*b), 754), .4, 3)
        h.balusters(-b*.56, b*.56, 2, 753.6, 737, 2.7, None, -1.4)
    wanden(g, c, 39.4, hek9, ACHT_8); wanden(g, c, 34.4, lambda h: [h.vlak(poort(-13+i*2.9-1, -13+i*2.9+1, 776, 769.4), .9, 1) for i in range(10)], ACHT_8); wanden(g, c, 38.4, lambda h: [h.vlak([(-15+i*2.6, 801), (-14+i*2.6, 801), (-13+i*2.6, 798.8), (-14+i*2.6, 798.8)], .4, 0, ZWART) for i in range(11)], ACHT_8)
    straal(g, c, lambda h: (spil_47(h, 42.6, [(.2, 721), (.8, 725), (1.6, 728), (1.2, 730)], mat=N), gedraaid(h, 42, 0, [(2.4, 730), (2.4, 735), (1.8, 737), [(2, 738), (3, 748), (2.4, 753)], (2.6, 760)])), mid)


def kapel_9(h):
    """De dakkapel: een boogdeur tussen pilasters, voluten opzij en een opbouw met een rond venster onder een gebogen fronton."""
    P = poort(-13, 13, 1002, 960); rond = Point(0, 909).buffer(7, 24); h.vlak((-35, 940, 35, 1002), 0, 50, N, [P]); h.vlak(P.buffer(.2), -4, 6, MORTEL); omtrek(h, -58, 58, -3, 30, [(0, 1000.8), (1, 1001.4), (1, 1003.4), (0, 1004), (0, 1007), (1.4, 1007.6), (1.4, 1010.6)])
    h.lijst([(-13, 1001), (-13, 960), *cirkelboog(0, 960, 13, 180, 0, stap=5), (13, 960), (13, 1001)], [(0, -2), (0, .8), (2.4, .8), (2.6, 1.6), (4, 1.8), (4.4, 2.6), (6, 2.6), (6, 0)], 0, 0, N, 1); vlak_ = box(-13, 960.6, 13, 1002)
    h.vlak(P.difference(vlak_).buffer(-.6), -2.6, 4, GLAS); h.vlak((-13, 960.6, 13, 964.6), -1, 4, HOUT); h.vlak((-13, 964.6, 13, 1002), -2.4, 4, HOUT, [box(-11, 966, -.8, 999), box(.8, 966, 11, 999)]); h.vlak((-11.2, 965.8, 11.2, 999.2), -3, 4.4, GLAS)
    [h.vlak([(s*13, 964.6), (s*8, 964.6), (s*8.6, 966.6), (s*10, 967.6), (s*10.6, 970.6), (s*13, 972.6)], -1.4, 3, HOUT) for s in (1, -1)]
    for s in (1, -1):
        a, e = sorted((s*21, s*32)); h.vlak((a, 947, e, 1001), 2, 0); h.vlak((a+4, 947, e-4, 1001), 2.6, 0); omtrek(h, a, e, -2, 1, [(1.8, 940.6), (2, 942), (.8, 943.6), (.4, 944), (.4, 945.6), (1.2, 946), (1.2, 947.4), (0, 948)]); omtrek(h, a, e, -2, 1, [(0, 981.4), (.8, 982), (.8, 984.6), (0, 985.2)]); omtrek(h, a, e, -2, 1, [(0, 998), (1, 998.8), (1, 1001)])
        h.vlak(Polygon(vloei([(s*34.6, 948), (s*35.6, 960), (s*39.6, 966.6), (s*46, 969), (s*48.6, 975), (s*53, 980), (s*56, 989), (s*55, 998)], 5)+[(s*54.6, 1001.6), (s*34.6, 1001.6)]), -3, 16)
        krul(h, s*46, 991, 10, -s, 90, 2, .3, None, -2.8); steel(h, vloei([(s*35.6, 952), (s*37, 961), (s*41, 966.4), (s*46.6, 966), (s*47.6, 969.6), (s*44.6, 971)], 5), 1.4, .8, -2.9, 1.2); steel(h, vloei([(s*46, 981), (s*48.6, 976), (s*44, 971.6)], 5), 1.3, .9, -2.9, 1.2); bloemblad(h, s*37.4, 1000, 26, 5, s*4, 1.8, -2.9); [bol(h, s*37, y, 1.3, 2, hoog=1.6, uit=-2.6) for y in (974, 979, 984)]
        a, e = sorted((s*10.6, s*18)); h.vlak((a, 897, e, 925), 1.6, 0); triglief(h, a+.6, e-.6, 902, 923, 1.6, 1.2); omtrek(h, a, e, -1.6, 1, [(.8, 899.4), (1, 901), (0, 902)])
        h.vlak(Polygon(vloei([(s*18, 906), (s*19.4, 912), (s*24, 914), (s*27.6, 918), (s*27, 924)], 5)+[(s*27, 925.4), (s*18, 925.4)]), -1, 10); krul(h, s*23.4, 919, 3.4, -s, 90, 1.5, .36, [(s*19, 906)], -.6)
    omtrek(h, -35, 35, 0, 40, [(4, 925), (4.4, 926.6), (3.4, 928.6), (1.6, 930), (1, 931.4), (.4, 932), (.4, 936.6), (1.4, 937.4), (1.4, 938.6), (.6, 940), (0, 941)]); h.vlak((-18, 896, 18, 925.6), 0, 32, N, [rond]); rand_(h, rond, [(-2.2, 0), (-2.2, .8), (-1.2, 1.4), (0, .6), (0, -1.6)], 0, 1, N, 1); h.vlak(rond.buffer(.2), -1.6, 3, GLAS); rand_(h, box(-10, 899, 10, 919), [(0, 0), (0, .9), (1, .9), (1, 0)], 0, 1, N, 1); omtrek(h, -11, 11, 0, 1, [(.8, 919), (1.2, 920.6), (.6, 922), (1.6, 923.4), (1.6, 925)])
    omtrek(h, -18, 18, -1.6, 30, [(5, 892.4), (5.4, 894), (4, 895.4), (2, 896.6), (.6, 897.6), (0, 898)]); boog_ = [(-22, 892.8), *cirkelboog(0, 910.8, 28.4, 141, 39, stap=5)[1:-1], (22, 892.8)]; h.vlak(boog_, 0, 28); h.lijst(boog_, [(0, 0), (0, 1), (1.2, 2.4), (2.6, 4), (3.8, 4.6), (3.8, 0)], 0, 0, N, 26); schelp(h, 0, 892, 6.4, 7, 1, .2); [steel(h, vloei([(s*7, 891), (s*11, 888), (s*16, 891)], 4), 1, .5, .2) for s in (1, -1)]
    romp(h, 0, 4, [(4.4, 873.4), (4.8, 874.6), (4, 876.4), (3.4, 877), (3.4, 886), (4.4, 887), (4.4, 892)], N, 0, 1); gedraaid(h, 0, 1, [(.2, 832), (.5, 846), (1, 853), (2.4, 855.6), (1.2, 857.4), [(1.4, 858), (3.4, 862), (3, 867)], (1.6, 868.6), (2.8, 870), (3, 873.4)], None, 0, LOOD); vaantje(h, 0, Polygon([(-4, 842), (5, 842), (4, 843.4), (-4, 843.4)]), .7, 1)


def fig_9(g):
    c = 556.; R = 116; koepel = [[(20, 809), (30, 812.6), (40, 819), (48, 830), (59.5, 850), (69, 870), (77, 890), (84, 910), (89.5, 930), (93.5, 950), (96, 970), (97.4, 990), (97.8, 1010.4)]]; Q = omtreklijn(koepel); r = lambda y: float(np.interp(y, [e[1] for e in Q], [e[0] for e in Q]))
    lantaarn_9(g, c); romp(g, c, 4, koepel, LOOD); leidak(g, c, vier_(stuk_47(koepel, 826.4, 1010)), 8, 4, 'ruit', dik=.6, rand=12.4, onder=0, voeg=.3); dakrib(g, c, vier_(stuk_47(koepel, 812, 1009)), 1.7); Y = [826.4+(1009-826.4)*i/16 for i in range(17)]

    def band9(h):                                                       # de brede hoekbanden met knoppen en de band boven langs
        for s in (1, -1):
            for d, q in ((12.4, 1), (10.6, .7), (2.4, .8)): kromme_47(h, [(s*(r(y)-d), r(y)+.4, y) for y in (Y if d > 9 else [815, 820, *Y])], q)
            y = 833.
            while y < 1008: bal(h, s*(r(y)-6.6), r(y)+.6, y, 2.4, LOOD); y += 5.6+6.2*(r(y+6)-r(y) < 5) + (r(y+6)-r(y) < 2)*.8
        for y, q in ((826.4, 1), (824.4, .7), (812.6, .8)): regel_(h, -r(y)+(12 if y > 820 else 2), r(y)-(12 if y > 820 else 2), r(y)+.3, q, [(q, y-q), (q, y+q)], 0, LOOD)
        for i in range(5): bal(h, -26+i*13, r(818.6)+.6, 818.6, 2.4, LOOD)
    wanden(g, c, 0, band9)

    def loof9(h):                                                       # bladkrullen op de vier kepers, onder de lantaarn
        steel(h, vloei([(44, 802), (52, 801), (58, 805), (63, 801.6), (69, 806), (72, 813), (77, 818), (78, 828)], 5), 2.4, 1.4, 0, 1.4, LOOD); krul(h, 60, 811, 5, -1, 90, 1.6, .42, None, 0, LOOD); krul(h, 71, 822.6, 5.6, 1, 270, 1.6, .4, None, 0, LOOD)
        [bloemblad(h, x, y, l, 6, a, 2.4, 0, mat=LOOD) for x, y, l, a in ((50, 806, 11, 60), (62, 806, 9, 20), (70, 812, 10, 70), (66, 826, 12, 30), (76, 830, 10, -10), (74, 834, 9, 40))]; krul(h, 82, 840, 2.6, 1, 180, 1.3, .5, [(76, 830)], 0, LOOD)
    straal(g, c, loof9); wanden(g, c, 103.6, kapel_9, (0, 180)); romp(g, c, 8, [(34, 801.6), (32, 805), (27, 808), (26, 813)], LOOD); vloer_47(g, box(-R-1, -R-1, R+1, R+1), 1009.4, 1012, c)
    for a, e in ((1, 1), (1, -1), (-1, 1), (-1, -1)):                    # obelisken op de hoeken van de balustrade
        x, u = c+a*105.6, e*105.6; gedraaid(g, x, u, [(.3, 924.6), (1.8, 928), (1.2, 930), (1.6, 931.4), (3, 933), (2.6, 935), (1.4, 937)]); romp(g, x, 4, [(1.6, 936.4), (6, 977), (7, 977.6), (7, 979), (5.6, 979.6), (5.6, 981.6), (6.8, 982), (6.8, 983.6), (5.2, 984.4), (5.2, 987)], N, 0, u); gedraaid(g, x, u, [(6, 986.6), (8, 987.6), [(9.4, 990), (9.4, 994), (6.4, 998)], (4.6, 999), (4.6, 1000.4), (7, 1001.6)]); romp(g, x, 4, [(7.4, 1001.4), (8.2, 1002.6), (9, 1004), (9, 1010)], N, 0, u)
        wanden(g, x, 6, lambda h: h.vlak([(-6, 978), (0, 968), (6, 978)], .8, 2), VIER, u)

    def balustrade(h):
        P = [(-116, -96.4, 'p'), (-58, -33.4, 'p'), (-33.4, -19, 'b'), (-19, 19, 'r'), (19, 33.4, 'b'), (33.4, 58, 'p'), (96.4, 116, 'p')]; omtrek(h, -R+4, R-4, 3.4, 11, [(5, 1010), (5.6, 1011.4), (4, 1012.8), (3.6, 1013.4), (3.6, 1014.6), (2.4, 1016)]); omtrek(h, -R+4, R-4, 3.4, 11, [(2.4, 1034.6), (3.4, 1035.4), (3.4, 1037.4), (4, 1038), (4, 1046.4)])
        for a, e, t in P:
            q = box(a+4, 1018.4, e-4, 1033); h.vlak((a, 1015.6, e, 1035), 0, 10, N, [q] if t != 'b' else ())
            if t == 'p': h.vlak(q.buffer(.2), -1.8, 6); rand_(h, q, [(0, 0), (0, -.6), (1.4, -1.8), (0, -1.9)], 0, 1, N, 1); h.vlak(q.buffer(-3.2, join_style=2), -.6, 4)
            if t == 'r': h.vlak(q.buffer(.2), -1.8, 6); [h.vlak(Polygon(v), -.3, 4) for v in ([(s*13.6, 1020), (s*13.6, 1031.4), (s*6.6, 1031.4), (s*11.4, 1025.7), (s*6.6, 1020)] for s in (1, -1))]; nokkop(h, [(-6.6, 1025.7), (0, 1019.4), (6.6, 1025.7), (0, 1032)], (0, 1025.7), (0, 1025.7), -1.6, 2)
            if t == 'b': m = (a+e)/2; kop(h, m, 1018.4, 5.6, .4, 'krul'); bloemblad(h, m, 1026, 7, 6, 180, 1.6, .2); omtrek(h, m-4, m+4, 0, 1, [(1.6, 1031), (2, 1033), (1, 1035)]); [bloemblad(h, m+s*4.4, 1030, 9, 2.4, -s*8, 1, .1) for s in (1, -1)]
            if t != 'r': h.vlak((a, 1037.6, e, 1048), 1.4, 4)
        for s in (1, -1): x = sorted((s*58, s*96.4)); h.balusters(x[0]+.6, x[1]-.6, 5, 1035, 1015.6, 3.1, None, -4.6)
    wanden(g, c, R, balustrade)
    romp(g, c, 4, [(R-4, 1046), (117, 1046.4), (147.4, 1052.8), (148.6, 1054), (148.6, 1056), [(148, 1056.4), (144, 1058.4), (142, 1061)], (140.4, 1061.6), (140.4, 1067.6), (126, 1068), (126, 1075.4), [(126.4, 1075.6), (125, 1078.4), (122, 1080)], (121.4, 1080.4), (121.4, 1082.4), (118, 1085.4), (R, 1086.4), (R, 1095), (119.4, 1095.8), (119.4, 1098), (117.4, 1099.4), (117, 1102), (118.6, 1102.6), (118.6, 1104.6), (R, 1105.4), (R, 1107)], N, 0, 0, 16)
    wanden(g, c, 126, lambda h: (console_47(h, [22.2*(i-5.5) for i in range(12)], [(-1, 1068), (12.6, 1068), (12.6, 1069.6), [(11.6, 1071.6), (8, 1072), (5, 1074), (1, 1075.6)], (-1, 1075.6)], 6.6), [h.vlak((22.2*(i-5)-6.4, 1067.2, 22.2*(i-5)+6.4, 1068.6), 11.6, -4) for i in range(11)]))

    def muur9(h):                                                       # het muurwerk is in het midden weggebroken, zoals op de plaat
        for s in (1, -1):
            Y0 = [1106.6+6.62*i for i in range(16)]; L = [(sorted((s*98.6, s*60)), 0), (sorted((s*47, s*30)), 1)]
            for (a, e), los in L:
                for i, y in enumerate(Y0[:-1]):
                    k = [6, 0, 10, 3, 8, 1][i % 6] if los else 0; x0, x1 = (a+(k if s > 0 else 0), e-(k if s < 0 else 0)); J = [x0, *[v for v in ([s*(98.6-19.3*j-(9.6 if i % 2 else 0)) for j in range(-1, 4)] if not los else [s*(47-(9.6 if i % 2 else 17))]) if x0+1 < v < x1-1], x1]; J.sort(); [h.vlak((u+.25, y+.25, v-.25, y+6.4), 0, 14) for u, v in zip(J, J[1:])]
            for b0, b1, soort in ((98.6, 116, 0), (47, 60, 1)):
                a, e = sorted((s*b0, s*b1)); [h.vlak((a, y0+.2, e, y1-.2), 2.4, 14 if soort else 2.4) for y0, y1 in (zip([1119, 1132, 1145.4, 1158.8, 1172, 1185.4, 1203], [1132, 1145.4, 1158.8, 1172, 1185.4, 1203]) if not soort else ((1119, 1203),))]; omtrek(h, a, e, -2.4, 2, [(0, 1201.4), (1.4, 1202), (1.8, 1203.6), (1, 1205), (1.6, 1206), (2.2, 1207.4), (2.6, 1207.8), (3, 1213)]); omtrek(h, a, e, -2.4, 2, [(0, 1118), (1.4, 1118.6), (1.4, 1120.4), (0, 1121)])
                omtrek(h, a, e, -2.4, 2, [(3, 1106.4), (3, 1108.4), (1.6, 1110), (.6, 1111.4), (0, 1112)]); h.vlak((a, 1111, e, 1119), 2.4, 1)
                if soort: [(bloemblad(h, (a+e)/2+d, 1119, l, 4.4, d*3, 2.2, 2.6)) for d, l in ((-4.6, 8), (4.6, 8), (0, 8.6))]; [krul(h, (a+e)/2+t*5.6, 1110, 1.8, t, 90, 1.3, .4, None, 3.4) for t in (1, -1)]; bloemknop(h, (a+e)/2, 1108.6, 1.7, 5, 5, 0)
                else: rand_(h, box(a+2.6, 1113, e-2.6, 1117.4), [(0, 0), (0, .8), (.8, .8), (.8, 0)], 2.4, 1, N, 1)
                h.vlak((a, 1240, e, 1290 if not soort else 1268), 2.4, 14 if soort else 2.4)
            a, e = sorted((s*R, s*42)); omtrek(h, a, e, 0, 14, [(8.6, 1212.6), (9.6, 1213.6), (9, 1216), (5.4, 1218), (4.4, 1219), (4, 1221), (1.4, 1223), (.6, 1224), (.6, 1229.6), (1.4, 1230.4), (1.4, 1232), (.8, 1233), (1.4, 1234.6), (1.4, 1236.4), (0, 1238), (0, 1240)], s < 0, s > 0)
            for i in range(4):
                x0, x1 = sorted((s*98.6, s*60)); J = sorted([x0, x1, *[v for v in (s*(98.6-19.3*j-(9.6 if i % 2 else 0)) for j in range(4)) if x0+1 < v < x1-1]]); [h.vlak((u+.25, 1240+6.7*i+.25, v-.25, 1246.4+6.7*i), 0, 14) for u, v in zip(J, J[1:])]
    wanden(g, c, R, muur9); [g.vlak((c+a-7, 1106.8, c+a+7, 1290), e*107+7, -e*107+7) for a in (-107.4, 107.4) for e in (1, -1)]

    def toren(h):                                                       # het traptorentje links achter de balustrade
        x, u = -113.4, 30; spil_47(h, x, [(.3, 833), (.7, 850), (1.4, 856), (.8, 859)], u, LOOD); vaantje(h, x, Polygon([(x-1, 839), (x+10, 839), (x+5, 841.4), (x+5, 843.4), (x-3.4, 843.4), (x-3.4, 842.6), (x-1, 842.6)]), .7, u); gedraaid(h, x, u, [(1.4, 859.6), (3, 861.4), (3.4, 863.4), (2.6, 865), (3.4, 867), [(4.6, 869), (4.6, 873), (3, 875.6)], (4.4, 876.6), (4.4, 878), (3, 879), (3.4, 881.4)], None, 0, LOOD)
        romp(h, x, 4, [(10.4, 881.4), (10.4, 885.4), (9.4, 886), (9.4, 889.4), (10.4, 890), (9.8, 894), (10.2, 896), (8.6, 898), (7, 899), (7, 922), (8.4, 922.6), (8.4, 924.6), (12.4, 925), (12.8, 927), (11, 929.4), (9, 931), (8, 931.6), (8, 1002), (9.6, 1003), (10.4, 1006), (12, 1007.4), (12, 1010)], N, 0, u); wanden(h, x, 7, lambda k: (rand_(k, box(-3, 903.6, 3, 921), [(0, 0), (0, .8), (1.2, .8), (1.2, 0)], 0, 1, N, 1), [bol(k, s*5.6, 902.6, 1.3, 1.6, hoog=1.2, uit=0) for s in (1, -1)]), VIER, u)
        wanden(h, x, 8, lambda k: (omtrek(k, -8, -3.6, -1, 1, [(1.4, 941), (1.4, 943.4), (.6, 944.6), (.6, 947.4), (0, 948)]), k.vlak((-8, 948, -3.6, 1003), 1, 1), k.vlak((-3, 950, 6.4, 1000), -.2, 1, MORTEL), omtrek(k, -8, -3.6, -1, 1, [(1.2, 981.6), (1.2, 984.6)])), VIER, u)
    w = Bouw(); w.X = 9e3; toren(Gevel(w, g.H)); g.b.d += [{'g': [los_kopie(e)], 'm': [1, 0, 0, c, 0, 1, 0, 0, 0, 0, 1, 0]} for e in w.d]
    regel_(g, c-106, c-60, -88, 30, [(2, 907), (2, 909.6), (0, 910), (0, 911), (16, 929), (18, 930), (18, 933), (13, 934), (13, 938), (15, 939), (15, 941), (12, 942), (12, 1010)], 0, LEI)

    def vleugel9(h):                                                    # het aansluitende dak rechts, afgebroken aan het eind
        L = 40; regel_(h, -54, L, 0, 1, [(6, 856.6), (6, 861), (4, 861.6), (18, 870), (36, 874.4), (40, 874.8), (40, 877.6), (37, 878.4)], 0, LOOD); regel_(h, -54, L, 0, 1, [(36, 878), (74, 1010)], 0, LEI); regel_(h, 0, L, 0, 1, [(79, 1009.6), (80, 1011.4), (78, 1013), (77, 1015.4), (74.6, 1016), (74.6, 1034.6), (77, 1035.4), (77, 1038), (76, 1038.4), (76, 1046), (108, 1053), (108.6, 1056), (102, 1061), (100.4, 1061.6), (100.4, 1067.6), (86, 1068), (86, 1075.4), (82, 1080), (81.4, 1082.4), (76, 1086), (76, 1095), (79, 1096), (79, 1098), (77, 1100), (77, 1102), (78.6, 1103), (76, 1105.4), (76, 1107)], 0)
    w = Bouw(); w.X = 9e3; vleugel9(Gevel(w, g.H)); g.b.d += [{'g': [los_kopie(e)], 'm': [1, 0, 0, c+R-.2, 0, 1, 0, 0, 0, 0, 1, 0]} for e in w.d]; op_ = lambda y: 37+(y-878)*38/132
    for t in (1, -1): dakvlak(g, [(c+66, t*op_(878), 878), (c+155.8, t*op_(878), 878), (c+155.8, t*op_(1009), 1009), (c+66, t*op_(1009), 1009)][::t], 1, LEI, (11, 6.6, 'recht'), (0, t))


@blad(B_47, 'Torendaken', (16, 5), 1559)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9, fig_10, fig_11, fig_12, fig_13, fig_14, fig_15, fig_16, fig_17): f(g)
