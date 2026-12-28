"""Gugel, plaat III.4a: onderdeelen. Verlichting van gebouwen met bovenlicht: hallen en trappenhuizen in doorsnede, zaagtanddaken voor werkplaatsen, dakramen en lantaarns met hun
onderdelen, plafondramen en lichtopeningen in vloeren. De gebouwen zijn opengesneden zoals op plaat III.4; de diepte volgt waar mogelijk uit de plattegrond.
Van de onderdelen is een stuk getekend met de doorsnede vooraan. Glas is blauwgroen, lood en zink grijs, stopverf en mortel licht; gesneden hout is kops."""
from i_96_doorsneden import *

B_97 = '131L'


# ---- Hulpen ----
def hout_(g, v, T, d0=0): snij(g, v, T, HOUT, KOPS, d0)


def glasdak(g, p, q, d0, d1, n=6, dik=1., roede=1.6, hoog=2.4, mat=HOUT, op=0.):
    """Een hellend glasvlak tussen twee punten van de doorsnede, met n vakken in de diepte; de roeden lopen met de helling mee."""
    balk_(g, p, q, dik, d0, d1, GLAS); l = math.dist(p, q); nx, ny = (q[1]-p[1])/l, -(q[0]-p[0])/l; s = -1 if ny > 0 else 1; o = (nx*s*op, ny*s*op)
    for i in range(n+1): d = d0+(d1-d0-roede)*i/n; balk_(g, (p[0]+o[0], p[1]+o[1]), (q[0]+o[0], q[1]+o[1]), hoog, d, d+roede, mat)


def dakvlak(g, p, q, dik, d0, d1, mat=LEI, n=0):
    """Een dakvlak; met n > 0 liggen er n rijen leien of pannen op."""
    balk_(g, p, q, dik, d0, d1, HOUT if n else mat); l = math.dist(p, q); ux, uy = (q[0]-p[0])/l, (q[1]-p[1])/l; nx, ny = (uy, -ux) if ux > 0 else (-uy, ux)
    f = lambda t, h: (p[0]+ux*t*l+nx*(dik/2+h), p[1]+uy*t*l+ny*(dik/2+h))
    for i in range(n): a, e = i/n, min(1, (i+1.16)/n); plak(g, [f(a, .2), f(e, .9), f(e, .1), f(a, -.3)], d0, d1, mat)


def straal_licht(g, L, d=1.):
    """De lichtstralen van de plaat, als dunne onderbroken draden vlak achter het snijvlak."""
    for p, q in L:
        l = math.dist(p, q); n = max(2, round(l/4.6)); f = lambda t: (p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t)
        for i in range(n): balk_(g, f((i+.15)/n), f((i+.75)/n), .55, d, d+.55, KOPER)


def scheef_97(g, doe, a, b, c):
    """Wat `doe` tekent, met de diepte verschoven over a·x + b·y + c: zo ligt een plat stuk in een hellend vlak."""
    k = Bouw(); k.X = 9e3; doe(Gevel(k, g.H)); k.d and g.b.d.append({'g': k.d, 'm': [1, 0, 0, 0, round(a, 5), 1, round(-b, 5), round(c+b*g.H, 3), 0, 0, 1, 0]})


def hek_97(g, x0, x1, y0, y1, d, n, mat=STAAL, b=.9, kruis=0):
    """Een balustrade tussen y0 (boven) en y1: spijlen, of met `kruis` vakken met andreaskruisen."""
    plak(g, (x0, y0, x1, y0+1.4), d-1.1, d+1.1, mat); plak(g, (x0, y1-1.2, x1, y1), d-.8, d+.8, mat); w = (x1-x0)/n
    if kruis: plak(g, (x0, y0+3.4, x1, y0+4.2), d-.5, d+.5, mat)
    for i in range(n+1): x = x0+i*w; plak(g, (max(x0, x-b/2), y0+1, min(x1, x+b/2), y1-1), d-b/2, d+b/2, mat)
    for i in range(n if kruis else 0): x = x0+i*w; [balk_(g, (x, a), (x+w, e), .8, d-.35+.3*k, d+.05+.3*k, mat) for k, (a, e) in enumerate(((y0+4, y1-1), (y1-1, y0+4)))]


def trap_97(g, cx, r0, r1, a0, a1, y0, y1, n, dik=2.6, mat=HOUT, leuning=1, hoog=17., hek=STAAL):
    """Een halve wenteltrap om een as in het snijvlak, van hoek a0 (0 = rechts, 90 = naar achteren) op y0 naar a1 op y1."""
    f = lambda r, a: (cx+r*math.cos(math.radians(a)), r*math.sin(math.radians(a))); w = (a1-a0)/n; h = (y0-y1)/n
    for i in range(n):
        a, e = a0+i*w, a0+(i+1)*w; y = y0-(i+1)*h; v = [f(r0, a), f(r1, a), f(r1, (a+e)/2), f(r1, e), f(r0, e), f(r0, (a+e)/2)]; plat(g, v, y, y+1.1, mat); plat(g, [f(r0+.4, a+w*.12), f(r1-.4, a+w*.12), f(r1-.4, (a+e)/2), f(r1-.4, e), f(r0+.4, e), f(r0+.4, (a+e)/2)], y+1.1, y+dik+h*.9, mat)
        if leuning:
            x, d = f(r0+1, a+w*.4); plak(g, (x-.4, y-hoog, x+.4, y+.4), d-.4, d+.4, hek); plat(g, [f(r0+.1, a-w*.02), f(r0+2, a-w*.02), f(r0+2, e+w*.02), f(r0+.1, e+w*.02)], y-hoog-1.1+h*.0, y-hoog+.6+h, mat)


def groef_(x, y, r): return Point(x, y).buffer(r, quad_segs=8)


# ---- 1: overwelfde zaal met een dakraam dat grooter is dan het plafondlicht ----
def fig_1(g):
    T = 76
    links = Polygon([(89.6, 108), (99.8, 103), (99.8, 149.6), (128.4, 149.6), (128.4, 163), (119, 164.6), (110, 170.4), (103.4, 178.6), (101, 184.4), (99.8, 189), (99.8, 222), (89.6, 222)]); as_ = 152.4
    rechts = Polygon([(2*as_-x, y) for x, y in links.exterior.coords]).buffer(0).union(box(205, 150, 216.4, 222)).buffer(0)
    for v in (links, rechts): snij(g, v, T)
    # bovendak: het midden is van glas, daarnaast zink; de lage daken ernaast
    for s in (-1, 1):
        f = lambda x, y: (as_+s*(x-as_), y); dakvlak(g, f(130, 91), f(88, 107.6), 3.2, 0, T, LOOD); hout_(g, [f(97, 103), f(100.6, 101.6), f(100.6, 106), f(97, 107)], T)
        glasdak(g, f(152.4, 82), f(130, 91), 0, T, 6, 1, 1.6, 3.2, op=0); dakvlak(g, f(89.6, 115.4), f(56, 128.6), 2.4, 0, T, LEI, 8); [balk_(g, f(89.6, 120.4), f(60, 132.4), 2.2, d, d+3.4) for d in (2, 25, 48, T-6)]; hout_(g, sorted_vak(f(86, 119.6), f(89.6, 126.4)), T)
        hout_(g, sorted_vak(f(126, 151), f(130, 157.6)), T)
        plak(g, [f(99.8, 187), f(103, 187), f(101, 190), f(99.8, 194)], 0, T, WIT)
    hout_(g, (150.6, 81.4, 154.4, 86.4), T)
    # achterwand, met het gewelf dat ook daar aansluit, en het plafondlicht
    plak(g, Polygon([(99.8, 103), (152.4, 83), (205, 103), (205, 150), (99.8, 150)]), T, T+5, WIT); plak(g, (99.8, 186.6, 205, 222), T, T+5, WIT); g.kroon(99.8, 205, 193.4, 'o2+1.6 r1+.6 o3+2.6 r1.4+1', -T, 186.6, T+1, WIT, links=0, rechts=0); g.kroon(99.8, 205, 202.4, 'r1.4+1.2 r3+.6 r1+1', -T, 197, T+1, WIT, links=0, rechts=0)
    n = 12; langs(g, [(T, 187), *[(T-26+26*math.sin(math.pi/2*(1-i/n)), 187-24.6*math.sin(math.pi/2*i/n)) for i in range(n+1)], (T-26, 150), (T, 150)], 99.8, 205, WIT)
    plak(g, (128.4, 149.6, 176.4, 151), 0, 2, HOUT); plak(g, (128, 160.4, 176.8, 162), 1, T-26, GLAS); [plak(g, (x-.9, 159.4, x+.9, 163), 0, T-26, HOUT) for x in (129.2, 140.6, 152.4, 164.2, 175.6)]; [plak(g, (128.4, 159.8, 176.4, 162.6), d, d+1.8, HOUT) for d in (0, 16, 32, T-28)]
    straal_licht(g, [((130, 91), (130, 160)), ((174.8, 91), (174.8, 160)), ((130, 91), (205, 186)), ((174.8, 91), (99.8, 186)), ((101, 104), (199, 176)), ((204, 104), (106, 176))])


def sorted_vak(p, q): return (min(p[0], q[0]), min(p[1], q[1]), max(p[0], q[0]), max(p[1], q[1]))


# ---- 2, 3, 4: zaagtanddaken ----
def kolom_97(g, x, y0, y1, T, w=2.6, kop=0.):
    """IJzeren kolommen onder een goot, op drie plaatsen in de diepte."""
    for d in (5, T/2, T-5): g.draai(x, y1, w, [(0, .8), (2, .8), (2.6, 0), (y1-y0-4-kop, -.2), (y1-y0-3-kop, .9), (y1-y0-kop, 1.8), (y1-y0, 1.8)], -d, mat=STAAL)


def fig_2(g):
    T = 74; dx = 117.4; X1 = 505.6; k = box(0, 0, X1, 999)
    for i in range(3):
        o = i*dx; P = lambda *v: [(x+o, y) for x, y in v]; x = 254+o
        kolom_97(g, x, 178, 204, T, 2.6); snij(g, box(x-5, 168.6, x+5.4, 179), T, STAAL, STAAL); snij(g, Polygon(P((248.6, 163), (252, 170), (257.6, 171), (256, 168.6), (253.4, 166.6), (250, 160.4))), T, LOOD, LOOD)
        if i < 2:
            glasdak(g, *P((257.6, 164), (275.6, 125)), 0, T, 7, 1, 1.4, 3.6, STAAL); [balk_(g, *P((260.6, 169), (281, 128.4)), 1.8, d, d+3) for d in (2, T/2-1.5, T-5)]
            hout_(g, Polygon(P((272.4, 121.4), (281, 125.8), (279.4, 131.4), (271, 127))), T); hout_(g, box(256+o, 160.4, 261+o, 166), T)
            dakvlak(g, *P((268.4, 117), (343, 157.4)), 2.2, 0, T, LEI, 12); dakvlak(g, *P((343, 157.6), (361.4, 163.2)), 2, 0, T, LOOD); snij(g, Polygon(P((361, 162.2), (367, 170.4), (370, 172.6), (368, 174), (365.4, 172), (360, 164.6))), T, LOOD, LOOD)
            [balk_(g, *P((282, 130.6), (370, 176)), 2.8, d, d+3.4) for d in (2, T/2-1.7, T-5.4)]; hout_(g, box(308.4+o, 140, 312.6+o, 148), T); [balk_(g, *P((361, 164), (346, 164.6)), 2.4, d, d+3) for d in (2.2, T/2-1.5, T-5.2)]
            for d in (4, T/2, T-4): plak(g, (309.4+o, 146, 310.6+o, 177), d-.6, d+.6, STAAL); g.zet(STAAL, 9, 310+o, round(g.H-176.6, 1), [2, 2, 2, d+1.6, 3.2])
        else: glasdak(g, *P((257.6, 164), (270.8, 135.4)), 0, T, 7, 1, 1.4, 3.6, STAAL); [balk_(g, *P((260.6, 169), (270.8, 147)), 1.8, d, d+3) for d in (2, T/2-1.5, T-5)]; hout_(g, box(256+o, 160.4, 261+o, 166), T)
    for d in (4, T/2, T-4): plak(g, (248, 176, 505, 177.2), d-.6, d+.6, STAAL)
    dakvlak(g, (246, 165), (250.6, 168), 2, 0, T, LOOD)


def fig_3(g):
    T = 74
    for x in (545.6, 696.6): kolom_97(g, x, 187, 209.6, T, 2.7); snij(g, (x-4.6, 172, x+4.6, 187), T, STAAL, STAAL); snij(g, (x-3.4, 182, x+3.4, 184.6), T, STAAL, STAAL)
    for o in (0, 151.2):
        P = lambda *v: [(x+o, y) for x, y in v]; glasdak(g, *P((548, 169), (557, 123)), 0, T, 7, 1, 1.4, 3.4, STAAL); [balk_(g, *P((551, 171), (561, 129)), 1.8, d, d+3) for d in (2, T/2-1.5, T-5)]
        hout_(g, Polygon(P((553.6, 118.6), (561.4, 121), (559.6, 132), (552.4, 130))), T); hout_(g, box(545.6+o, 163, 551+o, 172), T)
    dakvlak(g, (549, 116), (690, 164.6), 2.2, 0, T, LEI, 17); dakvlak(g, (700, 117), (733.6, 128.6), 2.2, 0, T, LEI, 4); dakvlak(g, (523, 159.4), (539.6, 165.4), 2.2, 0, T, LEI, 2)
    for d in (2, T/2-2, T-6): balk_(g, (560, 129), (690, 173.6), 4, d, d+4); balk_(g, (708, 130), (733.6, 139), 4, d, d+4); balk_(g, (523, 168.4), (541, 175), 4, d, d+4); balk_(g, (559, 127), (613, 173.4), 2, d+1, d+3, STAAL); balk_(g, (707.4, 124), (733.4, 147), 2, d+1, d+3, STAAL); balk_(g, (627.6, 149), (619.6, 172), 4, d, d+4, STAAL); plak(g, (612, 171, 622.4, 178.6), d-.8, d+4.8, STAAL); plak(g, (525, 175.4, 729, 177.8), d+.8, d+3.2, STAAL)
    for x, y in ((578, 131), (600, 139), (622, 147), (644, 154.4), (666, 162), (688, 169.4), (729.6, 132), (536, 168.6)): snij(g, LineString([(x-2.8, y-1), (x+2.8, y+1)]).buffer(2.4, cap_style=2), T, HOUT, KOPS)
    for x in (541, 692.4): snij(g, [(x-2, 164.4), (x+1, 165.4), (x+1, 171), (x+5.4, 173), (x+8, 170), (x+9.4, 171.4), (x+6, 175.4), (x-1.4, 173)], T, LOOD, LOOD)


def fig_4(g):
    T = 74
    for x in (793.6, 974.2): kolom_97(g, x, 204, 214, T, 2.6); snij(g, (x-3, 176.4, x+3, 204), T, HOUT, KOPS)
    for o in (0, 180.6):
        P = lambda *v: [(x+o, y) for x, y in v]; glasdak(g, *P((796.4, 166), (806.6, 117)), 0, T, 7, 1, 1.4, 3.4, STAAL); [balk_(g, *P((800.4, 168), (811.4, 120)), 1.8, d, d+3.4) for d in (2, T/2-1.7, T-5.4)]
        hout_(g, Polygon(P((803, 109.6), (811.4, 112.6), (809.4, 121), (802, 118.6))), T); hout_(g, box(797+o, 150.4, 802.6+o, 156), T)
    dakvlak(g, (801.4, 108), (960.4, 167), 2.4, 0, T, LEI, 19); dakvlak(g, (983.6, 109.4), (1011.4, 119.8), 2.4, 0, T, LEI, 3); dakvlak(g, (748, 157), (784, 170), 2.4, 0, T, LEI, 4)
    for a, e in (((784, 170.4), (799, 158)), ((960.4, 167), (979, 157.4))): dakvlak(g, a, e, 1.6, 0, T, LOOD)
    snij(g, '780,169 786,166 797.6,164 797.6,176.4 789,176.4', T, HOUT, KOPS); snij(g, '962,168.4 978,161 978,176.4 971,176.4', T, HOUT, KOPS)
    for d in (2, T/2-2, T-6):
        balk_(g, (810, 116), (962, 171.4), 3.8, d, d+4); balk_(g, (990, 115.6), (1010, 123), 3.8, d, d+4); balk_(g, (750, 162), (785, 175), 3.8, d, d+4); plak(g, (764.6, 171, 1005.6, 177), d, d+4, HOUT); plak(g, (879.2, 140.4, 883, 177.4), d-.6, d+4.6, HOUT)
        balk_(g, (814, 171.6), (879.4, 146), 4, d+.3, d+3.7); balk_(g, (883, 147.6), (948, 171.6), 4, d+.3, d+3.7); balk_(g, (803, 142), (836, 123.6), 3.4, d+.3, d+3.7); balk_(g, (994, 172.4), (1012, 164.6), 3.4, d+.3, d+3.7)
        for x in (766.6, 784, 812.4, 946.4, 966, 998): plak(g, (x-1, 169.4, x+1, 178.6), d-1, d+5, STAAL)
    hout_(g, (878, 140, 884, 146.4), T); hout_(g, [(833, 118.6), (839, 120.8), (837.4, 126), (831, 123.6)], T)


# ---- 5: trappenzaal met een lantaarn ----
def fig_5(g):
    T = 64; c = 153.6
    snij(g, '61,304 78.4,304 78.4,293.6 86.4,293.6 86.4,288 89,283 97,283 97,289 92,293 90.4,300 90.4,306.4 88.6,341 78.4,341 78.4,312 61,312', T, N); snij(g, '232.6,304 247,304 245.4,312 232.6,312 232.6,341 219.6,341 219.6,306 218.6,300 216,293 210,289 210,285.6 232.6,285.6', T, N)
    snij(g, (96.4, 279, 124, 289), T, WIT); snij(g, (182.6, 279, 212, 289), T, WIT); plak(g, (124, 279.6, 182.6, 288.6), T-14, T, WIT); [plak(g, (124, y, 182.6, y+1.6), T-15, T-14, WIT) for y in (281, 285.4)]; plak(g, (124, 278.4, 182.6, 279.8), T-14.6, T, HOUT)
    # de lantaarn: stijlen, glaswanden, zinken daken
    for s in (-1, 1):
        f = lambda x, y: (c+s*(x-c), y); [plak(g, sorted_vak(f(123, 232), f(126, 279)), d, d+3, HOUT) for d in (0, 20, 40, T-3)]; plak(g, sorted_vak(f(124.2, 234), f(124.8, 279)), 1, T, GLAS); [plak(g, sorted_vak(f(123.6, y), f(125.4, y+1.2)), 1, T, HOUT) for y in (248, 263)]
        [plak(g, sorted_vak(f(97.4, 240), f(101.6, 279)), d, d+4, HOUT) for d in (0, 30, T-4)]; hout_(g, sorted_vak(f(96.6, 239.4), f(102, 244.6)), T); hout_(g, sorted_vak(f(121.6, 230), f(127, 235)), T)
        dakvlak(g, f(152.6, 223.6), f(120, 228.6), 2.6, 0, T, LOOD); dakvlak(g, f(124, 232.4), f(92.6, 238.4), 2.6, 0, T, LOOD); dakvlak(g, f(100, 243), f(61.6, 257.6), 2.6, 0, T, LEI, 9); [balk_(g, f(99, 247.4), f(62, 261.6), 2.6, d, d+3.6) for d in (1, 30, T-5)]; [balk_(g, f(121, 236.8), f(99, 240.6), 2.2, d, d+3) for d in (1, 30, T-5)]
    for d in (1, 21, 41, T-4): plak(g, (124, 236.6, 183.2, 238.6), d, d+3, HOUT); balk_(g, (125, 236), (c, 230.6), 1.8, d, d+3); balk_(g, (c, 230.6), (182.4, 236), 1.8, d, d+3); plak(g, (151, 229, 156, 238), d-.6, d+3.6, HOUT)
    plak(g, (101, 240, 206, 279), T, T+3, WIT, [(126, 242, 181, 276)]); g.raam((126, 242, 181, 276), 5, 2, 1.6, -T, HOUT, 1.1, dikte=2)
    # galerijhek met het middenstuk, de lijst eronder en de pilasters
    plak(g, (90.4, 288.6, 219.6, 306.6), T, T+4, WIT); hek_97(g, 91, 219, 288.8, 306, 3, 31, HOUT, 1.9); plak(g, (137.4, 290.4, 169.4, 305.4), 1.2, 4.8, HOUT); g.paneel((139.6, 292.4, 167.2, 303.4), 'r.8+.8 o1-.3', -1.2, HOUT)
    [plak(g, q, .2, 1.4, HOUT) for q in lijnwerk(B_97, 'hekstuk', (139.4, 291.4, 167.4, 304.4), klein=.8, dik=.1, steun=.1)]
    plak(g, (88.6, 306.4, 219.6, 330), 6, T, WIT); plak(g, (88.6, 305.8, 219.6, 307.4), 0, 6, HOUT); g.kroon(88.6, 219.6, 312.6, 'o2.4+2.4 r1.2+1 r1.4+.6', -6, 306.6, 7, WIT, links=0, rechts=0); g.kroon(88.6, 219.6, 331, 'o1.6+1 r1.4+.4 r1.8+.6 o2+1.6 r1.4+.6', -6, 321, 7, WIT, links=0, rechts=0)
    for i in range(18): g.knop(93.4+i*7.1, 316.6, 1.7, 'k1.7+1.4', -5.4, WIT)
    plak(g, (88.6, 330, 219.6, 341), T-18, T-14, WIT)
    for x0, x1 in ((110.6, 119.4), (190.6, 199.4), (88.6, 91.4), (216.6, 219.6)): g.pilaster(x0, x1, 341, 331, -6.4, '', 'o1.4+1 r.8+.4', 3 if x1-x0 > 5 else 0, 12, WIT)
    for x0, x1 in ((71.6, 78.4), (232.6, 239.4)): g.pilaster(x0, x1, 341, 321, -T+14, '', 'o1.4+1 r.8+.4', 2, T, WIT); plak(g, (61 if x0 < 99 else 232.6, 312, 78.4 if x0 < 99 else 246, 341), T, T+4, WIT); g.kroon(61 if x0 < 99 else 232.6, 78.4 if x0 < 99 else 246, 321, 'o2+1.6 r1.4+1 o2.4+1.6 r1+.6', -T+12, 312, T, WIT, links=0, rechts=0)
    # de trap links naar de lantaarn
    for i in range(4): plak(g, (76+i*5.4, 303.4-(i+1)*5, 97, 303.4-i*5), T-26, T-8, HOUT)
    plak(g, (76.6, 282.4, 97, 284), T-27, T-25.4, STAAL); [plak(g, (x, 283, x+.9, 303.4-max(0, i)*5), T-26.6, T-25.8, STAAL) for i, x in enumerate((77.4, 82.4, 88, 93.4))]


# ---- 6: ronde trap naast een achthoekig voorportaal, doorsnede en plattegrond ----
def fig_6(g):
    T = 42; K = ((318.4, 13), (343.6, 38), (370.4, 38), (395.6, 13))
    snij(g, '251.6,524 427.6,524 427.6,533.4 403.6,533.4 403.6,540 393,540 393,533.4 321.4,533.4 321.4,540 251.6,540', T, N); snij(g, (256.6, 483, 290, 487.4), T, HOUT, KOPS)
    # wanden links en rechts
    zijmuur(g, 261.6, 265.8, 326, 367, T, [(0, 14, 332, 364)]); zijmuur(g, 261.6, 265.8, 376, 439, T, [(16, 36, 384, 426)]); zijmuur(g, 261.6, 265.8, 446, 483, T); zijmuur(g, 261.6, 265.8, 487.4, 524, T, [(0, 18, 487.4, 524)]); zijraam(g, 263.6, 0, 14, 332, 364, 1, 3, 1.4, .8, dik=1); zijraam(g, 263.6, 16, 36, 384, 426, 2, 3, 1.4, .8, dik=1)
    snij(g, (392.4, 311, 400.4, 367.6), T); snij(g, (392.4, 375, 400.4, 439), T); snij(g, '380,446 404,446 404,457.6 400,460.6 392.4,460.6 392.4,453', T); plak(g, (285.4, 487.4, 287.4, 524), T-20, T-16, HOUT)
    b = [(401, 459.4), *[(401+15.4*math.sin(math.radians(a)), 476-16.4*math.cos(math.radians(a))) for a in range(10, 91, 10)], (417.4, 524), (412.8, 524), (413, 476), *[(401+12*math.sin(math.radians(a)), 475.4-12.6*math.cos(math.radians(a))) for a in range(80, -1, -10)]]; snij(g, b, 1, N)
    n = 12           # de halfronde nis rechts, half
    for i in range(n):
        a, e = math.radians(90*i/n), math.radians(90*(i+1)/n); plat(g, [(401+r*math.cos(t), r*math.sin(t)) for r, t in ((12, a), (15.4, a), (15.4, e), (12, e))], 476, 524, WIT)
        for j in range(6): p, q = math.radians(15*j), math.radians(15*(j+1)); r = 13.8*math.cos((p+q)/2); plat(g, [(401+r*math.cos(a), r*math.sin(a)), (401+(r+2.4)*math.cos(a), (r+2.4)*math.sin(a)), (401+(r+2.4)*math.cos(e), (r+2.4)*math.sin(e)), (401+r*math.cos(e), r*math.sin(e))], 476-14.4*math.sin(q), 476-14.4*math.sin(p), WIT)
    # vloeren met de lijsten
    snij(g, '255.6,438.6 266,438.6 266,446 255.6,446', T, N); snij(g, '315.6,438.6 414,438.6 412.6,446.4 380,446.4 332,446.4 321,453 321,460.6 316,460.6 316,452 314.6,451.4', 13); snij(g, (400.4, 438.6, 414, 446.4), T, N); plak(g, (321, 438.6, 392.4, 446.4), 13, T, WIT)
    snij(g, '255.6,367.6 316,367.6 414,367.6 412.6,374.6 392.4,374.6 392.4,376.6 321,376.6 316,384 315.4,376 255.6,376', T, WIT); snij(g, '252,320 252,326.6 262,326.6 262,324 392.4,324 392.4,318 266,318', T, WIT); snij(g, '316,303.6 410.6,303.6 409.6,311 316,311', T, WIT)
    dakvlak(g, (316, 296), (252, 320), 2.6, 0, T, LOOD); [plak(g, (x-1.6, 311, x+1.6, 318), 1, 6, WIT) for x in (322, 343, 370, 391)]; plak(g, (316, 311, 392.4, 318), 14, T, WIT)
    # achthoekig portaal: de zuilen op hun plaats in de plattegrond, met entablement, zoldering, deur en banken
    S = [(318.4, 13), (343.6, 38), (370.4, 38), (395.6, 13)]
    for x, d in S: plak(g, (x-3.4, 512, x+3.4, 524), d-3.4, d+3.4, N); plak(g, (x-4, 522, x+4, 524), d-4, d+4, N); zuil_96(g, x, d, 512, 459, 2.6, 4, 5)
    W = [(318.4, 0), *S, (395.6, 0)]
    for p, q in zip(W, W[1:]):
        q_ = LineString([p, q]); plat(g, q_.buffer(3, cap_style=3 if p[1] and q[1] else 2, join_style=2), 453, 459, N); plat(g, q_.buffer(4.2, cap_style=3 if p[1] and q[1] else 2, join_style=2), 451.4, 453.4, N)
    for p, q, r, s in (((318.4, 13), (343.6, 38), (333, 7), (349, 22)), ((343.6, 38), (370.4, 38), (349, 22), (365, 22)), ((370.4, 38), (395.6, 13), (365, 22), (381, 7)), ((318.4, 0), (318.4, 13), (333, 0), (333, 7)), ((395.6, 13), (395.6, 0), (381, 7), (381, 0))):      # het hellende deel van de zoldering
        for i in range(6): f = lambda a, b, t: (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t); t0, t1 = i/6, (i+1)/6; plat(g, Polygon([f(p, r, t0), f(p, r, t1), f(q, s, t1), f(q, s, t0)]).buffer(.05), 451.6-5.4*t1, 451.6-5.4*t0+.8, WIT)
    plak(g, (266, 446.4, 392.4, 524), T, T+4, WIT, [box(346.6, 478, 367.6, 524)]); g.deur((346.6, 478, 367.6, 524), 2, ((0, .3), (.34, 1.)), -T, HOUT, 2.2, 'o1+.6'); g.lijst([(346.6, 524), (346.6, 478), (367.6, 478), (367.6, 524)], 'r1+1 o1.6+1 r.8+.4', -T, 0, N, 1); g.kroon(342.4, 371.8, 472.6, 'o1.6+1.4 r2.4+1.4 r1.2+.6', -T, 467, T+1, N, links=0, rechts=0)
    for a, e in ((321.4, 340.8), (373.4, 392.6)): p, q = ((318.4, 13), (343.6, 38)) if a < 350 else ((370.4, 38), (395.6, 13)); v = LineString([p, q]).buffer(1.2, cap_style=2); plat(g, v, 502.6, 504.4, HOUT); plat(g, v, 511, 512.8, HOUT); [plat(g, box(p[0]+(q[0]-p[0])*i/10-.7, p[1]+(q[1]-p[1])*i/10-.7, p[0]+(q[0]-p[0])*i/10+.7, p[1]+(q[1]-p[1])*i/10+.7), 504, 511.4, HOUT) for i in range(2, 9)]
    for i, y in enumerate((513, 516.6, 520.2)): plat(g, Polygon([(319.6+i*1.4, 15), (341.6+i*1.4, 37), (346+i*2.4, 32.6), (324+i*2.4, 10.6)]), y, y+3.8, HOUT)
    # de trap in twee slagen, steeds de achterste helft
    trap_97(g, 303, 16.4, 37.4, 22, 158, 517, 485, 9, hoog=17); trap_97(g, 303, 16.4, 37.4, 12, 158, 438.6, 404.6, 10, hoog=17); snij(g, (264, 402.4, 288, 407), 16, HOUT, KOPS); hek_97(g, 281, 289, 386, 403, 1.4, 3, STAAL)
    plak(g, (265.8, 326, 316, 524), T, T+4, WIT); g.kroon(265.8, 316, 384, 'r2+1.4 o3+2 r1.4+1', -T, 376, T+1, WIT, links=0, rechts=0)
    [plak(g, (317, y0, 320.6, y1), 11, 15, WIT) for y0, y1 in ((324, 367.6), (384, 438.6))]
    # de verdiepingen boven het portaal
    for y0, y1, D, hek in ((376.6, 438.6, ((344, 398, 370, 438.6),), (344, 371.6, 422.6)), (324, 367.6, ((323.6, 329, 335, 367.6), (380, 329, 391, 367.6)), (338.4, 377, 350.6))):
        plak(g, (321, y0, 392.4, y1), T, T+4, WIT, [box(*v) for v in D]); g.kroon(321, 392.4, y0+7, 'o2+1.6 r1+.6 o2.6+2 r1.4+.6', -T, y0, T+1, WIT, links=0, rechts=0)
        for v in D: g.deur(v, 2 if v[2]-v[0] > 20 else 1, ((0, .3), (.34, 1.)), -T, HOUT, 1.8, 'o1+.6'); g.lijst([(v[0], v[3]), (v[0], v[1]), (v[2], v[1]), (v[2], v[3])], 'r1+1 o1.6+.8', -T, 0, WIT, 1)
        hek_97(g, hek[0], hek[1], hek[2], y1, T-16, 12 if y0 > 370 else 4, STAAL, .9, 0 if y0 > 370 else 1); [plak(g, (x-1.8, y0, x+1.8, y1), T-18, T-14, WIT) for x in (hek[0]-1.6, hek[1]+1.6)] if y0 > 370 else None
    g.kroon(342, 372, 396, 'o1.6+1.2 r2+.8 r1.2+.6', -T, 390, T+1, WIT, links=0, rechts=0); [g.paneel((a, y0, e, y1), 'r.6+.8 o1-.3', -T, WIT) for a, e in ((323.4, 335.6), (377.4, 390)) for y0, y1 in ((385.6, 394), (397.6, 436))]
    # de lantaarn op het dak
    for x, d in S: plak(g, (x-2.4, 259, x+2.4, 303.6), d-2.4, d+2.4, HOUT)
    [plak(g, (x-3, 259, x+3, 303.6), 0, 4, HOUT) for x in (317.6, 396.6)]
    R = [(318.4, 3), *S, (395.6, 3)]
    for p, q in zip(R, R[1:]):
        l = math.dist(p, q); n = max(1, round(l/6.4)); f = lambda t: (p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t); plat(g, LineString([p, q]).buffer(.35, cap_style=2), 259, 303.6, GLAS); [plat(g, LineString([p, q]).buffer(1, cap_style=2), y, y+1.4, HOUT) for y in (263.4, 289, 302.4)]
        for i in range(1, n): x, d = f(i/n); plak(g, (x-.6, 262, x+.6, 290), d-.8, d+.8, HOUT)
    hek_97(g, 332, 381, 291, 303.6, 35.4, 5, STAAL, .9, 1); snij(g, '308.6,247.6 312,247.6 314,250 321,250 321,259.4 314,259.4 312.4,253', T, HOUT, KOPS); snij(g, '405.4,247.6 402,247.6 400,250 393,250 393,259.4 400,259.4 401.6,253', T, HOUT, KOPS); plak(g, (321, 250, 393, 259.4), T-3, T, HOUT); g.kroon(321, 393, 259.4, 'r1.6+1 r2.4+.6 o3+2 r1.4+.6', -T+3, 250, T, HOUT, links=0, rechts=0)
    glasdak(g, (357, 232), (312, 247.6), 0, T, 5, 1, 1.4, 2.6, op=.4); glasdak(g, (357, 232), (402, 247.6), 0, T, 5, 1, 1.4, 2.6, op=.4); hout_(g, (354.6, 230.6, 359.4, 235), T); g.draai(357, 231, 2, 'r1.4+.6 r1-1.4 k3+1.6 t2-1.4', -2, mat=LOOD); plak(g, (320.4, 246.6, 393.6, 248), T-1, T, HOUT)
    hek_97(g, 280.6, 312.6, 289.6, 309, T-8, 3, STAAL, .8); trap = [(288, 309, 295, 304), (293, 304.6, 300, 300.4), (298, 301, 316, 296.6)]; [plak(g, v if v[1] < v[3] else (v[0], v[3], v[2], v[1]), T-24, T-9, HOUT) for v in trap]
    # plattegrond
    P = 14; muur = [box(278.6, 553, 316, 557.6), box(312, 551.6, 322, 559.4), box(260.4, 561, 278, 565), box(268, 633, 316, 637.4), box(312, 630.6, 322.6, 638.6), box(276, 626.8, 285, 634), box(292, 626, 300, 634), box(284, 627.6, 292, 629.6), box(393, 551.6, 403.4, 559.4), box(401, 553.4, 417, 556.8), box(401, 551, 405, 562), box(393, 630.6, 403.4, 638.6), box(401, 634, 417, 637.4), box(401, 627.6, 405, 638), box(401, 574, 405, 585), box(401, 606, 405, 616)]
    kring = Point(303, 595).buffer(41, quad_segs=24).difference(Point(303, 595).buffer(37.4, quad_segs=24)); sector = Polygon([(303, 595), (240, 604), (240, 540), (281, 540)]); nis = Point(402.6, 595).buffer(14.8, quad_segs=16).difference(Point(402.6, 595).buffer(11.4, quad_segs=16)).intersection(box(403, 560, 430, 630))
    binnen = Point(303, 595).buffer(17, quad_segs=20).difference(Point(303, 595).buffer(14.4, quad_segs=20)).intersection(Polygon([(303, 595), (283, 592), (283, 625), (297, 612)])); M = unary_union([*muur, kring.intersection(sector), nis, binnen, Point(295, 612.6).buffer(2)]); snij(g, M, P+3, N)
    plak(g, box(262, 553, 416, 637).difference(Point(303, 595).buffer(37.4)), P, P+3, WIT); plak(g, Point(303, 595).buffer(37.6, quad_segs=24), P+1, P+3, WIT)
    for x, y in ((343.6, 556.4), (370.4, 556.4), (395.6, 581), (395.6, 608.6), (343.6, 633.6), (370.4, 633.6), (318.4, 581), (318.4, 608.6)): g.knop(x, y, 3.4, 'r.01+.4', -.4, N, P); plak(g, (x-3.8, y-3.8, x+3.8, y+3.8), P-2, P+1, N)
    g.lijst([(342.6, 588), (342.6, 602), (351, 610.4), (364.4, 610.4), (372.8, 602), (372.8, 588), (364.4, 579.6), (351, 579.6)], 'r1+1', -P, 1, N, 1)
    q = lambda r, a: (303+r*math.cos(math.radians(a)), 595-r*math.sin(math.radians(a)))
    for i in range(26): a = 28+i*10.4; plak(g, [q(17, a), q(37.4, a), q(37.4, a+5.2), q(37.4, a+10.4), q(17, a+10.4), q(17, a+5.2)], P-1-i*.42, P+1.4, HOUT)
    plak(g, [(322, 580), (322, 558.8), (346.6, 558.8), (346.6, 564), (327, 583)], P-1.6, P+1, HOUT); [plak(g, LineString([a, e]).buffer(.4), P-2.4, P-1.6, HOUT) for a, e in (((325, 559), (322, 566)), ((334, 559), (322, 578)), ((344, 559), (325, 582)))]
    g.boog(303, 595, 16.4, 'r1.2+9', -P+1, 28, 298, mat=STAAL, zak=2)


# ---- 7: hal met galerijen onder een glazen dak, doorsnede en plattegrond ----
def fig_7(g):
    T = 54; G = 26; R = 'o1.6+1.2 r1+.6 o2+1.6 r1.2+.6'
    snij(g, '448,439 580.6,439 580.6,446.4 567,446.4 567,454 560,454 560,446.4 541.4,446.4 541.4,452 534,454 533.4,446.4 514.4,446.4 514.4,454.6 507.6,454.6 507.6,446.4 494.4,446.4 494.4,455.4 485.4,455.4 485.4,446.4 448,446.4', T, N)
    # buitenmuren en de vloeren van de galerijen; achter het trapgat loopt de galerij door
    for s, x0, x1 in ((-1, 462, 465), (1, 564.4, 567.6)):
        xm = lambda a: a if s < 0 else 1029.6-a
        for y0, y1, D in ((262, 300, ()), (300, 331, ((8, 24), (34, 50))), (339.4, 382, ((8, 24), (34, 50))), (390, 439, ((10, 26),))): zijmuur(g, x0, x1, y0, y1, T, [(a, e, y0+(5 if y1-y0 > 40 else 4), y1) for a, e in D]); [zijraam(g, (x0+x1)/2, a, e, y0+(5 if y1-y0 > 40 else 4), y1, 1, 3, 1.4, .8, dik=1) for a, e in D]
        for y0, y1 in ((331, 339.6), (382, 390)): snij(g, sorted_vak((xm(453.4), y0), (xm(490), y1)), T, WIT); plak(g, sorted_vak((xm(464), y0-.6), (xm(491), y0+.2)), .8, T, HOUT)
        snij(g, sorted_vak((xm(461), 292), (xm(490), 301)), T, WIT); dakvlak(g, (xm(462), 286), (xm(453.6), 291.6), 2, 0, T, LOOD); [balk_(g, (xm(461.6), 301), (xm(456), 293), 1.8, d, d+2.6) for d in (1, 25, T-4)]; plak(g, sorted_vak((xm(454), 301.6), (xm(462), 304.2)), 0, T, WIT)
    for y0, y1 in ((292, 301), (331, 339.6), (382, 390)): plak(g, (490, y0, 539.6, y1), G-3, T, WIT); plak(g, (489, y0-.8, 540.6, y0+.3), G-3.6, T, HOUT); plak(g, (493, y0+2.4, 536.6, y1-2), G-3.8, G-3, WIT)
    plak(g, (465, 300, 564.6, 301.6), G-4, T, WIT); plak(g, (465, 262, 564.6, 300), T, T+4, WIT, [(471, 268, 483.4, 280.6), (508.6, 268, 521, 280.6), (545.6, 268, 558, 280.6)])
    for x in (477.2, 514.8, 551.8): g.raam((x-6.2, 268, x+6.2, 280.6), 2, 2, 1.8, -T, HOUT, 1, dikte=2); g.lijst([(x-6.2, 280.6), (x-6.2, 268), (x+6.2, 268), (x+6.2, 280.6)][::1], 'r1.6+1.2', -T, 1, WIT, 1)
    g.kroon(465, 564.6, 288, 'r1+.8 o2+1.4 r1+.6', -T, 284.4, T+1, WIT, links=0, rechts=0)
    # verdiepingen: achterwand met deuren, zuilen om het trapgat en de hekken
    for y0, y1, D, dt, hy in ((301.6, 331, ((472, 483), (509, 520), (546.6, 557.4)), 306, 319), (339.6, 382, ((470.6, 484), (507.4, 521.4), (544, 557.6)), 353, 371.6)):
        V = [(a, dt, e, y1) for a, e in D]; plak(g, (465, y0, 564.6, y1), T, T+4, WIT, [box(*v) for v in V]); g.kroon(465, 564.6, y0+6, R, -T, y0, T+1, WIT, links=0, rechts=0)
        for v in V: g.deur(v, 1, ((0, .3), (.36, 1.)), -T, HOUT, 1.8, 'o1+.6'); g.lijst([(v[0], v[3]), (v[0], v[1]), (v[2], v[1]), (v[2], v[3])], 'r1+1 o1.4+.6' if y0 < 330 else 'r1.4+1.4 o1.8+.8', -T, 0, WIT, 1)
        for x in (490, 538): zuil_96(g, x, G, y1, y0, 2.2, 3.6, 4.4); [plak(g, (x-2.6, y0-1.4, x+2.6, y0), d-2.6, d+2.6, N) for d in (G,)]
        for x in (466.6, 563): g.pilaster(x-1.6, x+1.6, y1, y0, -T+2, '', 'o1.4+1 r.8+.4', 0, T, WIT); plak(g, (x-1.6, y0, x+1.6, y1), G-2, G+2, WIT)
        hek_97(g, 492, 536, hy, y1-1, G-1, 17 if y0 > 330 else 14, HOUT, 1.3); [langs(g, box(0, a, G, e), x-.8, x+.8, HOUT) for x in (490, 538) for a, e in ((hy, hy+1.4), (y1-2, y1-.8))]; [plak(g, (x-.6, hy+1, x+.6, y1-1.6), d-.6, d+.6, HOUT) for x in (490, 538) for d in range(1, G-3, 3)]
    # de begane grond: links een deur, in het midden het gemetselde trappenhuis, rechts een getoogde deur
    snij(g, (485.6, 390, 495, 439), G, WIT); snij(g, (535.4, 390, 541.4, 397), G, WIT); plak(g, (465, 390, 486, 439), T, T+4, WIT, [box(465.6, 404.6, 481.6, 439)]); g.deur((465.6, 404.6, 481.6, 439), 1, ((0, .3), (.34, 1.)), -T, HOUT, 2.4, 'o1.2+.7'); g.lijst([(465.6, 439), (465.6, 404.6), (481.6, 404.6), (481.6, 439)], 'r1+1.4 o2+1', -T, 0, WIT, 1); g.kroon(463.4, 484, 400.6, 'o1.6+1.4 r2.6+1.6 r1.2+.8', -T, 396, T+1, WIT, links=0, rechts=0)
    g.blokken((495, 390, 535.4, 439), [390+4.9*i for i in range(11)], 6.4, (), -G, .7, BAK, G+4); boogd = box(544.6, 409.6, 557.4, 439)
    g.blokken((541.4, 390, 560.4, 439), [390+4.9*i for i in range(11)], 6.4, [boogd, box(541.4, 403, 560.4, 410)], -T, .7, BAK, T+4); g.boogstenen(551, 452, 42.4, 49, 7, -T, 102.6, 77.4, .7, N, T+4); g.deur((544.6, 409.6, 557.4, 439), 1, ((0, .3), (.36, 1.)), -T, HOUT, 2, 'o1.2+.7')
    plak(g, (535.6, 397, 541, 439), G-2.6, G+2.6, WIT); plak(g, (534.6, 433.6, 542, 439), G-3.6, G+3.6, WIT); [plak(g, (560.6, 397, 566, 439), d-2.4, d+2.4, WIT) for d in (3, G, T-2)]
    for i in range(7): a, e = 180-90*i/7, 180-90*(i+1)/7; f = lambda r, a: (514+r*math.cos(math.radians(a)), r*math.sin(math.radians(a))); y = 412-i*1.65; plat(g, [f(6, a), f(19, a), f(19, (a+e)/2), f(19, e), f(6, e)], y, y+1, N); plat(g, [f(6.4, a), f(18.6, a), f(18.6, (a+e)/2), f(18.6, e), f(6.4, e)], y+1, y+5.6, WIT)
    for i in range(9): x = 514+i*2.4; y = 400.4-i*1.65; plak(g, (x, y, x+2.6, y+1), 6, 19, N); plak(g, (x+.2, y+1, x+2.4, y+5.6), 6.4, 18.6, WIT)
    balk_(g, (510, 392.6), (536, 374.6), 1.4, 6.2, 7.6, HOUT); [plak(g, (514.8+i*2.4, 389.6-i*1.65, 515.6+i*2.4, 401-i*1.65), 6.5, 7.3, STAAL) for i in range(9)]; plak(g, (510.6, 412, 514.6, 439), 2, 8, WIT)
    [plak(g, (568, y, 575.6, y+2.8), T-4, T, N) for y in range(393, 437, 4)]
    plak(g, (567.6, 339.6, 575.6, 439), T, T+3, WIT); plak(g, (567.8, 351, 575.6, 353.6), T-1.4, T, WIT); plak(g, (567.8, 351, 570.4, 382), T-1.4, T, WIT); plak(g, (454, 390, 462, 439), T, T+3, WIT); plak(g, (453.4, 427.6, 462, 429.8), T-1.4, T, WIT); plak(g, (453.4, 390, 462, 393), T-1.4, T, WIT)
    # het glazen dak op houten spanten
    for s in (-1, 1): f = lambda x, y: (514.6+s*(514.6-x), y) if s > 0 else (x, y); glasdak(g, f(514.6, 239), f(460, 259.6), 0, T, 7, 1.2, 1.4, 3, op=.2); hout_(g, sorted_vak(f(461.4, 259.4), f(465, 266)), T)
    for d in (2, 24, T-6):
        plak(g, (464, 261, 565.4, 265.4), d, d+4, HOUT); plak(g, (513, 240, 516.4, 261), d-.4, d+4.4, HOUT)
        for s in (-1, 1): f = lambda x, y: (1029.2-x, y) if s > 0 else (x, y); balk_(g, f(466, 260.4), f(513.4, 242.6), 3, d+.3, d+3.7); balk_(g, f(513, 259.6), f(491.4, 252), 2.6, d+.4, d+3.6); plak(g, sorted_vak(f(489.6, 251), f(492.4, 261)), d+.2, d+3.8, HOUT)
    hout_(g, (512.4, 237.4, 516.8, 242.4), T); [hout_(g, (x-1.8, y, x+1.8, y+3), T) for x, y in ((491, 248.6), (538.2, 248.6))]
    # plattegrond: muren, zuilen en de trap in het midden
    P = 14; xs, ys = (463, 489.6, 536, 562.6), (482, 507.6, 558.6, 585.6); M = [box(x-4.4, y-4.4, x+4.4, y+4.4) for x in xs for y in ys]+[box(464, 477.6, 562, 481.4).difference(unary_union([box(470, 470, 484, 490), box(543, 470, 557, 490)])), box(464, 585.4, 562, 589).difference(unary_union([box(470, 580, 484, 595), box(543, 580, 557, 595)]))]
    M += [box(a, 482, a+3.6, 586).difference(unary_union([box(400, e, 600, f) for e, f in ((488, 503), (513, 524) if a < 500 else (512, 526), (541, 553), (563, 580))])) for a in (460.6, 561.6)]+[box(487.6, 507.6, 491.6, 558.6), box(494, 506.6, 533, 509.6), box(494, 557.2, 536, 560.2), box(534.6, 527, 537.8, 557), box(511, 526, 534, 528.4), box(533, 527, 535, 541)]
    M += [box(456.4, 466, 463, 478), box(486, 470, 493, 478), box(559.6, 468, 566, 478), box(559.6, 589, 566, 601), box(452, 476.6, 460, 484), box(566, 477, 575, 484), box(456, 589, 462, 638), box(486.6, 589, 493, 638), box(452, 613.6, 458, 617), box(452, 627.6, 458, 631), box(462, 626.4, 475, 629.6)]
    snij(g, unary_union(M).intersection(box(451, 465, 576, 639)), P+3, N); plak(g, (456, 470, 566, 600), P, P+3, WIT, [box(492, 510, 534, 557)]); plak(g, (456.4, 600, 493, 638), P, P+3, WIT); plak(g, (491, 509, 538, 558), P+2, P+3, WIT)
    c = lambda r, a: (514+r*math.cos(math.radians(a)), 533.4-r*math.sin(math.radians(a)))
    for i in range(9): plak(g, (514+i*2.6, 510, 516.6+i*2.6, 526.6), P-9-i*.34, P+2.4, N); plak(g, (514+i*2.6, 540, 516.6+i*2.6, 557), P+1-(8-i)*.34, P+2.4, N)
    for i in range(12): a = 270-i*15; plak(g, [c(7, a), c(22.4, a), c(22.4, a-7.5), c(22.4, a-15), c(7, a-15), c(7, a-7.5)], P-2-i*.45, P+2.4, N)
    g.lijst([(537, 526.8), (514, 526.8), *[c(6.6, a) for a in range(105, 256, 15)], (514, 540), (537, 540)], 'r1.4+9', -P+2, 0, STAAL, 2)
    for x0, y0, x1, y1 in ((469, 486.6, 484.4, 503), (495, 486.6, 532, 503), (542, 486.6, 557, 503), (469, 513.4, 484.4, 554), (542, 513.4, 557, 554), (469, 564, 484.4, 580.6), (495, 564, 532, 580.6), (542, 564, 557, 580.6)): g.paneel((x0, y0, x1, y1), 'r1+1', -P, WIT)
    for i in range(9): plak(g, (462.4, 596.6+i*2.9, 472, 599.3+i*2.9), P-i*.6, P+2, N)


# ---- 8: een vestibule met gewelfde zoldering onder een schuin dakraam ----
def fig_8(g):
    T = 62; R = 20.4
    snij(g, '78.4,507.4 111,507.4 111,510 104,512 97.4,517.6 94.4,524 94.4,530.4 91,530.4 88,533 86.4,544 78.4,543.6', T); snij(g, '189,506 201,502.6 206,505.4 216,518.6 219.6,519.4 219.6,509.6 217,505 228,507.4 231.6,511 228,513.6 228,523 229.4,524 227.4,531 227.4,586.4 219.6,586.4 219.6,540 216,530.4 208,530.4 207.6,523 205,517 199,511.6 189,509.4', T, huid=[((224.6, 500, 240, 590), GEEL)])
    plak(g, (112, 508.6, 189, 509.6), 2, T-8, GLAS); [plak(g, (x-.9, 507.4, x+.9, 510.6), 0, T-6, HOUT) for x in (112.4, 131.4, 150.4, 169.4, 188.4)]; [plak(g, (111.6, 507.6, 189.4, 510.4), d, d+2, HOUT) for d in (0, 18, 36, T-8)]; hout_(g, (109.6, 505, 113, 511), T); hout_(g, (187.6, 503, 191, 510), T)
    # lichtkoker met schuine wand, dakraam op een gespannen spant en het dak ernaast
    snij(g, LineString([(131.4, 466), (112, 506)]).buffer(1.3, cap_style=2), T, HOUT, KOPS); hout_(g, (187, 489, 189.8, 504), T); plak(g, Polygon([(131.4, 466), (187, 492), (187, 506), (112, 506)]), T-4, T, HOUT, [box(143.6, 494, 156.4, 506)]); plak(g, (144.6, 495, 155.4, 505.6), T-2.4, T-1, HOUT); g.lijst([(143.6, 505.4), (143.6, 494), (156.4, 494), (156.4, 505.4)], 'r1.6+1', -T+4, 0, HOUT, 1)
    glasdak(g, (132, 460), (191.4, 489.4), 0, T, 6, 1.2, 1.8, 4, op=.6); hout_(g, (127.4, 458, 133.4, 465.6), T); [(balk_(g, (134, 466.6), (188, 491), 2, d, d+3), balk_(g, (134, 469), (157, 486.6), 1.4, d+.8, d+2.2, STAAL), balk_(g, (157, 486.6), (188, 494), 1.4, d+.8, d+2.2, STAAL), balk_(g, (157, 486.6), (161.8, 477), 1.6, d+.6, d+2.4, STAAL)) for d in (2, T/2-1.5, T-9)]
    dakvlak(g, (131, 459.4), (69, 430.6), 2, 0, T, LEI, 14); [balk_(g, (130, 463.8), (70, 435.6), 3, d, d+4) for d in (2, 29, T-6)]; dakvlak(g, (191.6, 490), (222, 505), 2, 0, T, LEI, 7); [balk_(g, (191, 494), (218, 508.6), 2.8, d, d+4) for d in (2, 29, T-6)]; snij(g, '222,504.6 229,505.4 230,503.6 231.8,504.4 231,510 226,511', T, LOOD, LOOD)
    for d in (2, 29, T-6): plak(g, (54, 463.6, 130, 469.4), d, d+4, HOUT); balk_(g, (99, 470), (126.6, 499), 3, d+.4, d+3.6); plak(g, (127.4, 466, 131, 503), d, d+4, HOUT) if d > 3 else None; plak(g, (61, 502.4, 111, 505.4), d, d+4, HOUT)
    planken(g, 61, 110.6, 501, 502.6, T, 8); planken(g, 191, 200, 501, 502.6, T, 8)
    for c in (81, 90): snij(g, (c-3.4, 430, c+3.4, 507.4), 14, BAK, BAK, 20); g.draai(c, 430, 3, 'r2+1 r3-.6 r2+1.4 r3-1.6 o2+1.6 r1.4+.4 t2-1.4', -27, mat=BAK)
    snij(g, (79, 424.4, 94, 426.4), 34, BAK, BAK, 20)
    # linkerzijgang met gewelf, en de wand van drie bogen op consoles
    plak(g, (80, 543.6, 93, 587), T-12, T, WIT); plak(g, (78.6, 560, 94.6, 568), T-13.4, T, WIT)
    snij(g, [(60, 533), *booglijn(62, 566, 32, 86, 42), (86, 545), *reversed(booglijn(62, 566, 26, 86, 40)), (60, 540)], T); plak(g, (60, 527, 78.4, 586), T, T+4, WIT); [balkvloer(g, 62, 79, 508, 526.6, T, 2, 2, 20, 5, 4, 0)]
    A = [Polygon([*booglijn(c, 559.4, R), (c+R, 560), (c-R, 560)]) for c in (111.4, 150, 188.6)]; plak(g, (86.4, 530, 219.6, 587), T, T+5, WIT, [q.buffer(-4.4) for q in A]); plak(g, (86.4, 510, 219.6, 531), T, T+5, WIT)
    for c in (111.4, 150, 188.6): g.boog(c, 559.4, 15.4, 'r1+1 r1.2-.6 o2+1.6 r1+.6', -T, mat=N); g.raam(Polygon([*booglijn(c, 559.4, 16), (c+16, 560), (c-16, 560)]), [c-5.6, c+5.6], 1, 1.4, -T-2, HOUT, 1.4, dikte=2)
    g.kroon(94.4, 208, 530, 'r1+.8 o2.4+2 r1.4+1 r1.6+.6', -T, 523.6, T+1, WIT, links=0, rechts=0); [g.knop(97+i*4.05, 527, 1.1, 'k1.1+1', -T+3.2, WIT) for i in range(28)]; g.kroon(86.4, 219.6, 569, 'o2+1.4 r1.6+1 r2-.4 o2+1.4 r1.4+.8', -T, 560, T+1, N, links=0, rechts=0)
    for c in (92, 130.7, 169.4, 208): plak(g, (c-3.4, 569, c+3.4, 587), T-2.4, T, WIT); [plak(g, q, T-3.4, T, WIT) for q in lijnwerk(B_97, f'zwik{round(c)}', (max(86, c-13), 531.4, min(217, c+13), 547), klein=1.4, dik=.15, steun=.12)]
    for c in (111.4, 150, 188.6):
        v = [(c-13.6, 586.4), (c-13.6, 571), (c+13.6, 571), (c+13.6, 586.4)]; g.lijst([*v], 'r1+1 r1.6-.4', -T, 0, WIT, 1); g.boog(c, 586.8, 6.6, 'r1.2+1 r1-.4', -T, mat=WIT); plak(g, (c-1.2, 571, c+1.2, 580), T-1, T, WIT)
    n = 8; langs(g, [(T, 524), *[(T-14+14*math.cos(math.pi/2*i/n), 524-14*math.sin(math.pi/2*i/n)) for i in range(n+1)], (T-14, 507.4), (T, 507.4)], 94.4, 207.6, WIT)


# ---- 9: trappenhuis tusschen twee gangen, met een lantaarn ----
def fig_9(g):
    T = 60; as_ = 142.6
    for s, x0, x1 in ((-1, 88, 96.4), (1, 188.8, 197.2)):
        f = lambda x: x if s < 0 else 2*as_-x; snij(g, (x0, 682, x1, 731), T); snij(g, (x0, 757, x1, 805.4), T); snij(g, (x0, 833, x1, 875), T); [zijmuur(g, x0, x1, y0, y1, T, [(6, 27, y0+3, y1), (33, 54, y0+3, y1)]) for y0, y1 in ((737.6, 757), (811.6, 833))]
        [langs(g, box(a, y, e, y+1.4), x0-1, x1+1, N) for y in (757, 833) for a, e in ((0, T),)]
        dakvlak(g, (f(112), 677.4), (f(54), 683), 2, 0, T, LOOD); [balk_(g, (f(110), 681), (f(56), 686), 2.4, d, d+4) for d in (1, 28, T-5)]; [balk_(g, (f(60), 687) if s < 0 else (f(72), 712), (f(81), 731), 3.4, d+.4, d+3.6) for d in (1, 28, T-5)] if s < 0 else [balk_(g, (212, 716), (203, 731), 3.4, d+.4, d+3.6) for d in (1, 28, T-5)]
        snij(g, Polygon([(f(96.4), 682), (f(110), 680), (f(108), 697.6), (f(96.4), 697.6)]).buffer(0), T, WIT, MORTEL); snij(g, LineString([(f(112.6), 677), (f(108.6), 697.6)]).buffer(1.6, cap_style=2), T, HOUT, KOPS)
    for y0, y1 in ((731, 737.6), (805.4, 811.8)): snij(g, (49.6, y0, 217, y1), T, WIT); g.kroon(96.4, 188.8, y1+4, 'o2+1.4 r1+.6 r1+.4', -T, y1, T+1, WIT, links=0, rechts=0); plak(g, (49.6, y0-.8, 88, y0), 0, T, N); plak(g, (197.2, y0-.8, 217, y0), 0, T, N)
    # linkergang: penanten met bogen
    for y0, y1, t in ((737.6, 763, 745), (811.8, 838, 820)):
        snij(g, (55.4, y0, 64, y1), T); r = 12; v = box(64, y0, 88, y1+42).difference(boogopening(64.4, 87.6, 999, t+11.8)); plak(g, v.intersection(box(0, 0, 999, y1-6)), T-12, T-6, WIT); [langs(g, box(d, y1-6, d+9, y1), 54.4, 65, N) for d in (0, T-9)]; plak(g, (64, y0, 88, y1+42 if y0 < 800 else 875), T, T+4, WIT); plak(g, (49.6, y0, 56, y1+42 if y0 < 800 else 875), T, T+4, WIT)
    for y0, y1 in ((763, 805.4), (838, 875)): zijmuur(g, 56, 63.4, y0, y1, T, [(0, 22, y0-1, y1+1), (28, T+1, y0-1, y1+1)], WIT)
    plak(g, (197.2, 683, 216, 875), T, T+4, WIT); [plak(g, (197.2, y, 215, y+1.8), T-1.4, T, WIT) for y in (740, 798.6, 814)]; plak(g, (199.6, 738, 201.4, 800), T-1.4, T, WIT)
    # lantaarn en plafondlicht
    for s in (-1, 1): glasdak(g, (as_, 667.6), (as_+s*34, 676.6), 0, T, 6, 1, 1.5, 2.6, op=.3)
    hout_(g, (as_-2.4, 666.6, as_+2.4, 671), T); [balk_(g, (as_-s*1, 671), (as_-s*30, 678.4), 1.8, d, d+3) for s in (-1, 1) for d in (1, 28, T-4)]; plak(g, Polygon([(113, 677), (142.6, 669), (172.2, 677), (176, 697.6), (109, 697.6)]), T-3, T, WIT); g.knop(as_, 682.6, 2.8, 'r1+1.2 r1-.4', -T+3, WIT)
    g.kroon(109, 176, 697.6, 'r1.4+1 r2+.6 r1.4-.4 r2+1 r1.6+.6', -T+3, 688, T, WIT, links=0, rechts=0); snij(g, (96.4, 697.4, 110, 706), T, WIT, MORTEL); snij(g, (175.4, 697.4, 188.8, 706), T, WIT, MORTEL); plak(g, (110, 699, 175.4, 700), 1, T-1, GLAS); [plak(g, (109.6+i*13.16-.9, 697.8, 109.6+i*13.16+.9, 701.4), 0, T-1, HOUT) for i in range(6)]; [plak(g, (110, 698, 175.4, 701), d, d+1.8, HOUT) for d in (0, 19, 38, T-3)]; plak(g, (110, 701, 175.4, 706), T-6, T, WIT)
    # achterwand: vensters tot onder het plafond, en de drie getraliede bogen per verdieping
    V = [(100.6, 709.4, 186.6, 726), (100.6, 766, 186.6, 802), (100.6, 842, 186.6, 876)]; plak(g, (96.4, 706, 188.8, 731), T, T+4, WIT, [box(*V[0])]); plak(g, (96.4, 757.6, 188.8, 805.4), T, T+4, WIT, [box(*V[1])]); plak(g, (96.4, 831.6, 188.8, 875), T, T+4, WIT, [box(*V[2])])
    for v, ny in zip(V, (1, [784], [859])): g.raam(v, [117, 133.4, 150, 166.4], ny, 2, -T, HOUT, 1.4, dikte=2); g.lijst([(v[0], min(875, v[3])), (v[0], v[1]), (v[2], v[1]), (v[2], min(875, v[3]))], 'r1.6+1.2 r1-.4', -T, 1 if v[3] < 870 else 0, WIT, 1)
    for y0, y1 in ((737.6, 757.6), (811.8, 831.6)):
        O = [Polygon([(c-12, y1-.4), (c-12, y0+8.4), *[(c-12+24*i/8, y0+8.4-4*(1-(i/4-1)**2)) for i in range(1, 8)], (c+12, y0+8.4), (c+12, y1-.4)]) for c in (110.6, 141.6, 173.4)]; plak(g, (96.4, y0, 188.8, y1), T, T+4, WIT, O); plak(g, (96.4, y1-1, 188.8, y1+1.4), T-2.4, T+1, N)
        for c, o in zip((110.6, 141.6, 173.4), O):
            x0, a, x1, e = o.bounds; plak(g, o, T+3, T+5, GLAS); plak(g, o.buffer(1.4, join_style=2).difference(o).intersection(box(0, 0, 999, y1)), T-1, T+1, N)
            for k in range(-4, 9): [plak(g, LineString([(x0+k*6, e), (x0+k*6+s*(e-a), a)]).buffer(.5, cap_style=2).intersection(o), T+.8+.7*(s > 0), T+1.4+.7*(s > 0), STAAL) for s in (-1, 1)]
    # de trap
    n = 13
    for i in range(n): x, y = 118+i*3.6, 808.4+i*2.5; plak(g, (x, y, x+4.4, y+1), 18, 38, HOUT); plak(g, (x, y+1, x+.9, y+2.6), 18.4, 37.6, HOUT)
    for d in (17, 38): balk_(g, (117, 809), (166, 842.6), 3.4, d, d+1.4); balk_(g, (164.6, 858.6), (140, 875), 3.4, d-0, d+1.4) if d < 20 else None
    [balk_(g, (164.6, 858.6), (140, 875), 3.4, d, d+1.4) for d in (-0, 15)]; plak(g, (165, 839.6, 188.8, 842), 0, 40, HOUT)
    for i in range(8): x, y = 162-i*3.4, 857.6+i*2.3; plak(g, (x-.6, y, x+3.6, y+1), .4, 15.4, HOUT)
    [plak(g, (x-1, 826, x+1, 875), d-1, d+1, HOUT) for x in (165.4, 187.4) for d in (17, 38)]; plak(g, (165, 856.6, 188.8, 859), .4, 40, HOUT); hek_97(g, 166.4, 187.4, 826, 839.6, 38, 5, HOUT, 1.1); [balk_(g, (145, 812.2), (165, 826.6), 1.6, d, d+1.6) for d in (16.8, 38)]; [plak(g, (128+i*7.2, max(811.8, 802+i*5), 129.2+i*7.2, 816+i*5), d+.2, d+1.4, HOUT) for i in range(5) for d in (16.8, 38)]


# ---- 10: een groot liggend dakraam: plattegrond, doorsnede en onderdelen ----
def fig_10a(g):
    k = .297; N0 = 642.4; D = 12
    def vlak(s):                                                        # een van beide hellingen, met roeden, glas en koperen haken
        def doe(h):
            X = [(N0, 1008.6)] if s > 0 else [(607, N0)]; x0, x1 = X[0]; gl = [(660.6, 1015.6)] if s > 0 else [(607, 625.4)]; R = [(234.6, 250.6), (341.6, 347.6), (440.6, 456.4)]
            plak(h, (N0, 234.6, 660, 456.4) if s > 0 else (625.4, 234.6, N0, 456.4), 0, D, HOUT)
            for a, e in R: plak(h, (x0, a, x1, e), 0, D, HOUT)
            for a, e in ((250.6, 341.6), (347.6, 440.6)):
                plak(h, (gl[0][0], a-1.4, gl[0][1], e+1.4), 3.4, 4.6, GLAS); kit = [(gl[0][0], a), (gl[0][1], a), (gl[0][1], a+2.4), (gl[0][0]+(2.4 if s > 0 else 0), a+2.4), (gl[0][0]+(2.4 if s > 0 else 0), e-2.4), (gl[0][1], e-2.4), (gl[0][1], e), (gl[0][0], e)] if s > 0 else [(625.4, a), (625.4, e), (607, e), (607, e-2.4), (623, e-2.4), (623, a+2.4), (607, a+2.4), (607, a)]
                plak(h, Polygon(kit), 1.6, 3.6, MORTEL)
                if s > 0: [plak(h, v, -.8, 5.4, KOPER) for v in ((994, a-1.6, 1017, a+1), (994, e-1, 1017, e+1.6))]
            if s > 0: plak(h, (985, 236, 1000, 455), D, D+14, HOUT)
        scheef_97(g, doe, s*k, 0, -s*k*N0)
    vlak(1); vlak(-1)


def fig_10b(g):
    T = 74; h = .297; L = lambda x, y0: y0+h*(x-642.4)
    # nok, roeden en glas
    snij(g, [(642.4, 468.6), (659.6, 473.8), (656.6, 487), (642.4, 481.4)], T, HOUT, KOPS); snij(g, [(642.4, 468.6), (625, 474.6), (627, 486), (642.4, 481.4)], T, HOUT, KOPS); snij(g, [(642.4, 493), (650, 496), (650, 515), (635.4, 515), (635.4, 495)], T, HOUT, KOPS)
    glas = [(657.6, L(657.6, 473.4)), (1012.6, L(1012.6, 472.6)), (1011.6, L(1012.6, 475.8)), (656.8, L(656.8, 476.8))]; roede = Polygon([(642.4, 468.6), (1000, L(1000, 468.6)), (998, L(998, 481)), (642.4, 481)])
    b = 28.
    for i in range(2): d = 33+i*37; plak(g, roede, d, d+4, HOUT)
    for i in range(2): d = i*37; plak(g, glas, d, d+33, GLAS); [plak(g, [(658, L(658, 470.6)), (998, L(998, 470.6)), (998, L(998, 473.4)), (658, L(658, 473.4))], a, a+1.6, MORTEL) for a in (d, d+31.4)]
    links = [(603, 482), (626, 475), (626, 485.6), (603, 492.6)]; plak(g, links, 0, 4, HOUT); plak(g, links, T-4, T, HOUT); plak(g, [(603, 484.4), (625, 478), (625, 481), (603, 487.4)], 4, T-4, GLAS)
    # spanten met gording, onderregel en de betimmering van de lichtkoker
    for d in (6, T-14): plak(g, [(649.6, L(649.6, 493.4)), (992, L(992, 493.4)), (986, L(986, 511)), (650, L(650, 512.4))], d, d+8, HOUT); plak(g, [(600, 505), (636, 494.6), (636, 515), (598, 526.6)], d, d+8, HOUT)
    snij(g, [(812.4, 542.6), (826, 546.6), (820, 567.4), (806, 563.4)], T, HOUT, KOPS); snij(g, [(991.4, 576), (1006.4, 580.6), (1001, 600), (988, 596)], T, HOUT, KOPS); snij(g, [(987.6, 597.4), (1003.4, 601.6), (998, 619.6), (983.4, 615.4)], T, HOUT, KOPS); plak(g, [(990, 573.6), (1008, 579), (1007.4, 581), (989.4, 575.8)], 0, T, LOOD); plak(g, [(1006.2, 580), (1008, 580.4), (1003.6, 596), (1001.6, 595.6)], 0, T, LOOD)
    dakvlak(g, (1000.4, 597.6), (1021.6, 603.8), 2.4, 0, T, LEI, 2); [balk_(g, (1000, 610), (1021.6, 616.4), 12, d, d+7) for d in (6, T-14)]
    rand = lambda x: 672+3*math.sin(x*1.1)+2*math.sin(x*2.3)
    X = [617, 641.4, 665.4, 689.4, 713.8, 738.4, 762.4, 786.6, 810.4, 834.8, 858.8, 883, 907.6, 931.6, 956.4, 980.4]
    for a, e in zip(X, X[1:]): t = lambda x: L(x, 509) if x > 642 else 516-h*(x-642.4); P = [(a+.3, t(a)+4), (e-.3, t(e)+4), *[(e-.3-(e-a-.6)*i/6, rand(e-(e-a)*i/6)) for i in range(7)]]; plak(g, P, T, T+5, HOUT)
    snij(g, [(980.4, 612), (984.4, 613.4), (984.4, 674), (980.4, 676)], T+5, HOUT, KOPS); plak(g, (984.4, 617, 998, 672), T-10, T, HOUT)
    # wat op de plaat gestippeld is: de spantbeenen achter de betimmering
    plak(g, (629.4, 516, 654, 668), T+5, T+15, HOUT); plak(g, (883, 590, 911, 668), T+5, T+15, HOUT); plak(g, (605, 614.6, 980, 638.6), T+15, T+25, HOUT)


def fig_a(g):
    T = 60
    snij(g, Polygon([(282.4, 661.6), (380, 690), (371, 714.6), (369.6, 724.6), (400, 733.4), (392, 761.4), (282.4, 730)]).difference(groef_(377, 727, 7)), T, HOUT, KOPS); snij(g, [(282.4, 661.6), (235, 677), (238, 690), (237, 704), (241, 718), (240, 732), (242, 744), (282.4, 730)], T, HOUT, KOPS)
    snij(g, [(234, 676), (282.4, 660), (380.4, 688.6), (390.6, 717.6), (400, 720.4), (399.6, 721.8), (389.4, 719), (379.4, 690.4), (282.4, 662), (234.4, 678)], T, LOOD, LOOD)
    snij(g, [(379.4, 690.6), (389.4, 719), (371.4, 714)], T-18, MORTEL, MORTEL); snij(g, [(370.6, 714.6), (452, 738.6), (450.4, 748.4), (369.4, 724.6)], T-18, GLAS, GLAS)
    for x, y in ((303.4, 666.4), (331.4, 674.6), (357.8, 682.4)): g.zet(STAAL, 6, x, 10, [0, round(g.H-y-1.2, 1), 3.6, round(g.H-y-1.2, 1), 2.6, round(g.H-y+1, 1), 0, round(g.H-y+2, 1)]); plak(g, [(x-.9, y), (x+.9, y), (x-2.6, y+13), (x-3, y+13)], -.3, .6, STAAL); g.zet(STAAL, 6, x, 44, [0, round(g.H-y-1.2, 1), 3.6, round(g.H-y-1.2, 1), 2.6, round(g.H-y+1, 1), 0, round(g.H-y+2, 1)])
    plak(g, [(380, 690.4), (446, 709.6), (441, 718), (444, 726), (440, 735.4), (428, 744), (430, 752), (426, 768), (438.6, 775.4), (433, 786), (436, 800), (424, 812), (430, 826), (426, 844), (428.6, 857.4), (323.6, 825.4), (282.4, 812.6), (282.4, 730), (392, 761.4), (400, 733.4), (371, 724.6), (371, 714.6)], T-18, T, HOUT)
    plak(g, [(282.4, 730), (242, 744), (239, 758), (244, 772), (238, 786), (243, 800), (238, 812), (240, 826.6), (282.4, 812.6)], T-18, T, HOUT)
    snij(g, [(242, 826), (282.4, 812.6), (323.6, 825.4), (323.6, 870), (312, 866), (300, 868), (288, 864), (276, 867), (262, 864.6), (252, 868), (242, 867)], T, HOUT, KOPS)


def fig_c(g):
    T = 60; D = 24
    snij(g, [(467.6, 743), (668, 803), (665, 813.4), (465, 753.4)], T-D, GLAS, GLAS)
    plak(g, [(487.4, 722), (575, 748), (583, 765.6), (672, 791.6), (668, 803), (467.6, 743), (485, 744), (482, 734)], T-D, T, HOUT)
    plak(g, [(530.4, 760.4), (535, 748.4), (576, 760), (583, 764.6), (676, 792.6), (679, 800), (675, 812.4), (664.4, 811), (666.6, 803)], T-D-1.6, T-D, KOPER); [plak(g, v, T-D-16, T-D, KOPER) for v in ([(668.4, 803.4), (677.6, 801), (675, 812.4), (665.4, 815.4)], [(640, 806), (665.4, 813.6), (665, 815.6), (639.4, 808)])]
    for x, y in ((546.4, 759.4), (567.6, 766)): g.knop(x, y, 3.2, 'k1.2+1.2 r2-.2', -(T-D-1.6), KOPER); plak(g, LineString([(x-2.6, y+.8), (x+2.6, y-.8)]).buffer(.4), T-D-3.2, T-D-2, ZWART)
    snij(g, [(524, 781.6), (600, 804), (595, 821.4), (530, 802.6), (518.4, 799)], T, HOUT, KOPS); snij(g, [(515, 799), (529.4, 803), (503, 894.4), (497, 890), (489, 889)], T, HOUT, KOPS); snij(g, [(530.4, 803.4), (576.6, 816.6), (558.6, 876), (554, 893.4), (508.6, 880)], T, HOUT, KOPS)
    snij(g, [(578.6, 817), (595, 821.8), (591.4, 834), (575, 829)], T, HOUT, KOPS); snij(g, [(574.6, 830.4), (591, 835.4), (587.6, 846), (571.4, 841.4)], T, HOUT, KOPS); snij(g, [(571, 842.8), (587, 847.4), (584.4, 853.4), (569.4, 849)], T, HOUT, KOPS)
    snij(g, [(560.6, 877), (600, 888.6), (596, 896), (598, 901), (594, 906), (555, 894)], T, HOUT, KOPS)
    snij(g, [(521, 777), (602, 800.8), (601.4, 805), (585.8, 858), (583.6, 857.4), (598.6, 805.4), (520.4, 782.4), (515, 799.6), (513, 799)], T, LOOD, LOOD); g.zet(LOOD, 0, 0, T, [round(w, 1) for a in range(12) for w in (582.6+4*math.cos(a*math.pi/6), g.H-860+5.4*math.sin(a*math.pi/6))]); snij(g, [(576.8, 817), (578.4, 817.6), (561, 875.4), (600.6, 887), (600.2, 889), (558.6, 876.8)], T, LOOD, LOOD)
    for x, y in ((566, 823.6), (563, 836)): balk_(g, (x, y), (x+28, y+8.4), 1.6, -.4, .8, STAAL)
    plak(g, [(516, 800), (463, 784), (468, 796), (460, 806), (464, 818), (454, 832), (458, 846), (449, 862.6), (491, 875)], T-D, T, HOUT)


def fig_e(g):
    T = 64
    v = Polygon([(749, 722), (781, 722), (781, 758.4), (814.4, 758.4), (814.4, 781), (787, 888), (776, 884), (768, 888), (758, 885), (750, 889), (745, 886), (716.6, 781), (716.6, 758.4), (749, 758.4)]).difference(unary_union([groef_(741, 758.4, 8.4), groef_(790, 758.4, 8.4)])); snij(g, v, T, HOUT, KOPS)
    for s in (-1, 1): f = lambda x, y: (765+s*(x-765), y); snij(g, Polygon([f(781, 746), f(832, 746), f(830, 750), f(832.6, 754), f(831, 758.4), f(781, 758.4)]), T, GLAS, GLAS); snij(g, Polygon([f(781.2, 734), f(790, 746), f(781.2, 746)]), T, HOUT, KOPS); snij(g, Polygon([f(781.2, 723.4), f(797, 745.8), f(790.4, 745.8), f(781.2, 733.6)]), T, MORTEL, MORTEL)
    snij(g, [(724.6, 744), (733.4, 744), (748.6, 719.6), (781.4, 719.6), (796.6, 744), (805.4, 744), (805.4, 746), (795.4, 746), (780.4, 722), (749.6, 722), (734.6, 746), (724.6, 746)], T, LOOD, LOOD)


def fig_g(g):
    T = 64
    snij(g, Polygon([(910, 723), (1007, 723), (1007, 788), (876.6, 788), (876.6, 758.4), (910, 758.4)]).difference(groef_(902, 758.4, 8.4)), T, HOUT, KOPS); snij(g, [(857.6, 746), (910, 746), (910, 758.4), (859, 758.4), (857, 754), (859, 750)], T, GLAS, GLAS)
    snij(g, [(909.8, 734), (909.8, 746), (901, 746)], T, HOUT, KOPS); snij(g, [(909.8, 724), (909.8, 733.6), (900.6, 745.8), (894, 745.8)], T, MORTEL, MORTEL); snij(g, [(917.6, 788.6), (966, 788.6), (966, 870), (917.6, 870)], T, HOUT, KOPS)
    for a, e in ((969.6, 980), (981, 994), (995, 1005.6)): snij(g, (a, 788.8, e, 815), T, HOUT, KOPS)
    snij(g, [(969.6, 852.4), (1015, 852.4), (1013, 857), (1016, 862), (1013, 866), (1015, 870), (966.6, 870), (966.6, 852)], T, HOUT, KOPS)
    snij(g, [(881.6, 744), (893, 744), (909.6, 720.4), (1010, 720.4), (1010, 822), (1007.2, 822), (1007.2, 723), (911, 723), (895, 746), (881.6, 746)], T, LOOD, LOOD); g.zet(LOOD, 0, 0, T, [round(w, 1) for a in range(12) for w in (1008.4+3.6*math.cos(a*math.pi/6), g.H-823+5.6*math.sin(a*math.pi/6))]); snij(g, [(966.2, 789), (969.4, 789), (969.4, 849.6), (1016, 849.6), (1016, 852.2), (966.2, 852.2)], T, LOOD, LOOD)
    for x, y0, y1 in ((943, 727, 815), (979.6, 774, 817), (996, 772, 817)): plak(g, (x-1.4, y0, x+1.4, y1), -.5, .7, STAAL); g.zet(STAAL, 9, x, round(g.H-(y1 if x > 950 else y0), 1), [4, 1.4, 2.4, 3.4, 5]) if x > 950 else plak(g, (x-3.4, 725.6, x+3.4, 728), -.5, .7, STAAL)


# ---- 11: dakraam met steilere helling dan het dak ----
def fig_11(g):
    T = 60; c = 932.4
    for s in (-1, 1):
        f = lambda x, y: (c+s*(c-x), y) if s > 0 else (x, y); glasdak(g, f(932.4, 463.4), f(901, 497), 0, T, 6, 1, 1.5, 2.8, op=.2); dakvlak(g, f(901, 497.6), f(847, 521.4), 2.4, 0, T, LEI, 9)
        hout_(g, Polygon([f(899, 495.6), f(903.6, 494), f(904, 502), f(899.6, 503)]), T); hout_(g, Polygon([f(868, 511.4), f(872.6, 509.6), f(873.6, 514.6), f(869, 516.4)]), T)
        for d in (2, T/2-2, T-6): balk_(g, f(850, 525.6), f(930.6, 491.4), 3.6, d, d+4); balk_(g, f(900.4, 508), f(930.4, 530), 3, d+.4, d+3.6)
    for d in (2, T/2-2, T-6): plak(g, (930, 462.4, 934.8, 531), d-.5, d+4.5, HOUT); plak(g, (871, 532.4, 1013.4, 534.4), d+.8, d+3.2, STAAL); plak(g, (929, 530, 935.8, 538.6), d-.8, d+4.8, STAAL)
    hout_(g, (930, 460.6, 934.8, 466), T)


# ---- 12, 13: plafondramen met zinken roeden ----
def fig_12a(g):
    c = (852, 935.4); H = 22; p = lambda r, a: (c[0]+r*math.cos(math.radians(a)), c[1]-r*math.sin(math.radians(a))); k = 1/math.cos(math.radians(22.5)); ring = lambda r: Polygon([p(r*k, 22.5+45*i) for i in range(8)])
    plak(g, ring(65.4), H-6, H+6, HOUT, [ring(61.8)]); plak(g, ring(61.8), H-3, H+6, LOOD, [ring(59)])
    for i in range(8):
        a = 45*i; n = (math.cos(math.radians(a)), -math.sin(math.radians(a))); h = .34
        def doe(m, a=a, i=i):
            los = i == 6; v = Polygon([p(5*k, a-22.5), p(59.6*k, a-22.5), p(59.6*k, a+22.5), p(5*k, a+22.5)]); plak(m, v.buffer(-.3), .8, 1.7, GLAS)
            for r in (52.8, 13): plak(m, Polygon([p(r*k, a-22.4), p((r+1.2)*k, a-22.4), p((r+1.2)*k, a+22.4), p(r*k, a+22.4)]), .2, 2.2, LOOD)
            for s in (-1, 1): plak(m, Polygon([p(4*k, a+22.5*s), p(60*k, a+22.5*s), (p(60*k, a+22.5*s)[0]+1.1*s*math.sin(math.radians(a+22.5*s)), p(60*k, a+22.5*s)[1]+1.1*s*math.cos(math.radians(a+22.5*s))), (p(4*k, a+22.5*s)[0]+1.1*s*math.sin(math.radians(a+22.5*s)), p(4*k, a+22.5*s)[1]+1.1*s*math.cos(math.radians(a+22.5*s)))]).buffer(0), -.6, 2.6, LOOD)
            if los: q = Polygon([p(13.6*k, a-20), p(52.4*k, a-21.6), p(52.4*k, a+21.6), p(13.6*k, a+20)]); plak(m, q.difference(q.buffer(-2, join_style=2)), -1.4, 0, KOPER)
        scheef_97(g, doe, h*n[0], h*n[1], H-3-60*h-h*(n[0]*c[0]+n[1]*c[1]))
    g.knop(*c, 6, 'r1+1 k3+2 r1+.6', -(H-3-60*.34)+.6, LOOD, 6)


def fig_12b(g):
    T = 70; X = 474
    for v in ([(65.4, 970), (75.6, 970), (75.6, 1016), (65.4, 1016)], (95, 1016, 149.6, 1077.6), [(149.8, 1016), (164, 1016), (164, 1058), (160.4, 1058.4), (160.4, 1086), (156, 1090), (149.8, 1090)], [(164, 1016), (177.6, 1016), (177, 1020), (174.4, 1026), (169, 1028.6), (168, 1032.4), (164, 1032.4)], [(75.6, 1003.4), (186.4, 1003.4), (185, 1008), (181, 1009.6), (179, 1016), (75.6, 1016)]): hout_(g, v, T)
    goot = [(163.4, 981), (158, 984), (154.4, 991), (150, 996), (144.6, 998), (139, 995.6), (136, 990.4), (133, 986), (128.6, 984), (125, 986), (124, 990), (124, 1003.2), (163.4, 1003.2)]; hout_(g, Polygon(goot).buffer(-.7), T); snij(g, LineString(goot[:11]).buffer(.9, cap_style=2, join_style=1), T, LOOD, LOOD); snij(g, LineString([(163.4, 982), (164.4, 992), (166.4, 995.6), (169.4, 994.6), (171, 989)]).buffer(.7, cap_style=2, join_style=1), T, LOOD, LOOD)
    for a, e in ((66, 82), (87.4, 102.4), (108, 124), (130, 145)): hout_(g, [(a+1.6, 1079), (e-1.6, 1079), (e, 1084.6), (a, 1084.6)], T)
    snij(g, [(62, 1084.8), (149.6, 1084.8), (149.6, 1090.4), (146.4, 1092), (145, 1096.4), (138, 1098.4), (133, 1103), (127, 1105.8), (121, 1103), (117, 1098.6), (110, 1097.4), (105, 1091), (62, 1091)], T, WIT, MORTEL); plak(g, (62, 1016, 95, 1077.6), T-14, T, HOUT)
    # het glas in zinken roeden, met de makelaar in het midden, en de achterste zijde van het kader
    n = 4
    for p, q in (((164, 984), (431.6, 924)), ((431.6, 924), (X, 934))):
        balk_(g, p, q, 1.4, .4, T, GLAS); [(balk_(g, (p[0], p[1]-1.6), (q[0], q[1]-1.6), 3.4, d, d+2.2, LOOD), balk_(g, (p[0], p[1]+2), (q[0], q[1]+2), 3, d+.6, d+1.6, LOOD)) for d in (0, (T-2)/3, (T-2)*2/3, T-2.2)]
    [snij(g, (429.6, 921, 434.4, 929), T, LOOD, LOOD)]; [plak(g, (429.6, 928, 434, 984), d, d+4, STAAL) for d in (0, T-6)]; snij(g, (213.6, 968.6, 220, 975.4), T, STAAL, STAAL)
    plak(g, (178, 1003.4, X, 1032.4), T, T+4, HOUT); plak(g, (164, 1016, X, 1090), T+2, T+12, HOUT); wandlijst(g, 184, X, 1003.4, 1016, T+.5, 'o4+2 r3+1.4 r5+1', HOUT); wandlijst(g, 176, X, 1016, 1032.4, T, 'r3+1.6 o5+4 r8+2', HOUT); wandlijst(g, 160.4, X, 1058, 1086, T+1.6, 'r26+1.4', HOUT); wandlijst(g, 150, X, 1086, 1095, T+1, 'o4+1.6 r4.4+1', WIT); wandlijst(g, 164, X, 984, 1003.4, T+.5, 'r7+1 r5+1.4 r1.6-1 r5+2', LOOD); plak(g, (217, 973, X, 975.4), T-2.4, T, STAAL)


def fig_13(g):
    H = 20; k = .36; V = (486, 981); y = 934.2
    kader = [box(485.4, 909, 491, 981), box(670.4, 909, 676.4, 981), box(485.4, 976, 676.4, 981)]; [plak(g, v, H-6, H+5, HOUT) for v in kader[:2]]; plak(g, box(491, 976, 670.4, 981), H-6, H+5, HOUT)
    def voor(m):                                                        # het voorste glasvlak, met het draaibare ruitje
        plak(m, Polygon([(532.6, y), (629, y), (670.4, 976), (491, 976)]), .8, 1.7, GLAS); [plak(m, (x-.9, y, x+.9, 976), -.4, 2.4, LOOD) for x in (532.6, 581, 629)]; plak(m, (500, 966.8, 662, 968.4), .2, 2.2, LOOD)
        q = Polygon([(501, 967.4), (532.6, y+1), (532.6, 967.4)]); plak(m, q.buffer(1).difference(q.buffer(-1.4, join_style=2)), -2, .4, KOPER)
        for p, r in (((532.6, y), (490.6, 976.4)), ((629, y), (670.8, 976.4))): plak(m, LineString([p, r]).buffer(1, cap_style=2), -.4, 2.6, LOOD)
    scheef_97(g, voor, 0, k, H-4-k*976)
    for s in (-1, 1):
        x0, x1 = (491, 532.6) if s < 0 else (670.4, 629); h = k*(976-y)/abs(x1-x0)
        def zij(m, x0=x0, x1=x1):
            plak(m, Polygon([(x0, 976), (x1, y), (x1+(x0-x1)*.62, 909), (x0, 909)]).buffer(0), .8, 1.7, GLAS); plak(m, (min(x0, x1) if x0 < x1 else x1, y-.8, max(x0, x1), y+.8), -.4, 2.4, LOOD); a = 500 if x0 < x1 else 662; plak(m, (a-.7, 910, a+.7, 968), .2, 2.2, LOOD); plak(m, LineString([(x1, y), (x1+(x0-x1)*.62, 909)]).buffer(1, cap_style=2), -.4, 2.6, LOOD)
        scheef_97(g, zij, s*h, 0, H-4-s*h*x0)
    def achter(m): plak(m, Polygon([(532.6, y), (629, y), (654.8, 909), (506.8, 909)]), .8, 1.7, GLAS); [plak(m, (x-.9, 911, x+.9, y), -.4, 2.4, LOOD) for x in (532.6, 581, 629)]
    scheef_97(g, achter, 0, -k, H-4-k*976+2*k*y); d = H-4-k*(976-y); plak(g, (531.6, y-1.2, 630, y+1.2), d-.8, d+2.6, LOOD)


# ---- 14: lantaarn met staande en liggende glasramen ----
def fig_14a(g):
    c = 1008.6; n = 14; hk = math.pi*2/n; V = lambda R, k: (c-R*math.cos(hk*k), R*math.sin(hk*k)); T = 176
    def zijde(k, R, doe, half=0):                                       # een zijde van de veelhoek: u langs de zijde, de diepte naar buiten
        (x0, d0), (x1, d1) = V(R, k), V(R, k+1); w = math.dist((x0, d0), (x1, d1)); ex, ed = (x1-x0)/w, (d1-d0)/w; b = Bouw(); b.X = 9e3; doe(Gevel(b, g.H), w/2 if half else w)
        g.b.d.append({'g': b.d, 'm': [round(v, 5) for v in (ex, -ed, 0, x0, ed, ex, 0, d0, 0, 0, 1, 0)]})
    R0 = 169.6
    def wand(m, w):
        plak(m, (0, 1059.6, 3.4, 1125), -4, 4, HOUT); w > 30 and plak(m, (w-3.4, 1059.6, w, 1125), -4, 4, HOUT); plak(m, (0, 1046, w, 1060), -5, 4, HOUT); plak(m, (0, 1125, w, 1131), -7, 6, HOUT); plak(m, (3.4, 1060, w, 1125), -.6, .6, GLAS); plak(m, (0, 1038, w, 1046), -4, 5, HOUT)
        plak(m, (0, 1131, w, 1170), -2, 5, HOUT, [box(5, 1139, w-(5 if w > 30 else 0), 1164)]); q = box(5, 1139, w-(5 if w > 30 else 0), 1164)
        for i in range(-6, 16): v = Polygon([(i*7, 1164), (i*7+6.4, 1164), (i*7+18.4, 1139), (i*7+12, 1139)]).intersection(q); v.area > 1 and plak(m, v, 0, 4, HOUT)
        for y0, y1, u in ((1170, 1173.6, 8), (1173.6, 1185, 4), (1185, 1187.6, 6)): plak(m, (0, y0, w, y1), -u, 5, WIT)
    for k in range(4): zijde(k, R0, wand, k == 3)
    # het glazen dak: hellende vakken tusschen de roeden
    R1, R2, y1, y2 = 188, 46.6, 1046, 985; ap = math.cos(hk/2)
    def dak(m, w):
        W = 2*R1*math.sin(hk/2); r = R2/R1; half = w < W-1; h = (R1-R2)*ap/(y1-y2)                  # diepte per hoogte
        t = lambda u, y: W/2+(u-W/2)*(1-(1-r)*(y1-y)/(y1-y2)); q = Polygon([(0, y1), (t(0, y2) , y2), (W-t(0, y2), y2), (W, y1)])
        def vl(z):
            k_ = box(0, 0, W/2 if half else W, 9999); plak(z, q.intersection(k_), .4, 1.4, GLAS); [plak(z, LineString([(e, y1), (W/2+(e-W/2)*r, y2)]).buffer(2.4, cap_style=2).intersection(k_), -1.6, 4, HOUT) for e in (1.4, W-1.4)]; plak(z, box(0, y1-4, W, y1).intersection(k_), -1, 3, LOOD)
        scheef_97(m, vl, 0, h, -h*y1)
    for k in range(4): zijde(k, R1, dak, k == 3)
    # opzet en topversiering, links van de as
    def kast(R, y0, y1, mat=LOOD): return lambda: [zijde(k, R, lambda m, w: plak(m, (0, y0, w, y1), 0, 3, mat), k == 3) for k in range(4)]
    kast(47, 970, 996)(); kast(35, 954, 971)()
    for r0, r1, a, e in ((48, 34, 970.4, 964.4), (36, 7, 954.6, 941)):
        for k in range(4): zijde(k, r0, lambda m, w, r0=r0, r1=r1, a=a, e=e: scheef_97(m, lambda z: plak(z, Polygon([(0, a), (r0*math.sin(hk/2)*(1-r1/r0), e), (min(w, 2*r0*math.sin(hk/2)-r0*math.sin(hk/2)*(1-r1/r0)), e), (w, a)]).buffer(0), 0, 1.6, LOOD), 0, (r0-r1)*ap/(a-e), -(r0-r1)*ap/(a-e)*a), k == 3)
    P = [(0, 21), (4, 24.6), (8, 23), (11, 14), (14, 13), (16, 20), (19, 22.4), (22, 14), (26, 13), (31, 14.6), (37, 23), (43, 21), (48, 14), (54, 13), (57, 15.6), (60, 11), (64, 13), (67, 9), (72, 8)]; g.zet(LOOD, 6, c, 0, [round(v, 1) for u, r in [(0, 0), *P, (72, 0)] for v in (r, g.H-957+u)], 0, 0, -1)
    # de doorsnede aan de linkerkant: stijl, dorpels, boeideel en de vloer met zijn lichtkap
    for v in ([(834, 1052.6), (846, 1052.6), (846, 1060), (834, 1060)], [(829, 1125.6), (848.6, 1125.6), (848.6, 1131.6), (829, 1131.6)]): snij(g, v, 5, HOUT, KOPS)
    snij(g, '838.6,1150 848,1150 848,1171 838.6,1171', 7, HOUT, KOPS); plak(g, (834.6, 1060, 837, 1125.6), .4, 5, HOUT); plak(g, (842.6, 1060, 845, 1125.6), .4, 5, HOUT); plak(g, (836, 1131.6, 846.6, 1150), .4, 5, HOUT); snij(g, '818,1048.6 834,1040 834,1052 830,1049', 5, HOUT, KOPS); plak(g, (834, 1036.6, 846, 1052.6), .4, 5, HOUT); balk_(g, (818, 1048.6), (846, 1036), 2.4, 0, 5, LOOD); balk_(g, (846, 1041), (962, 989), 6, 0, 4, HOUT)
    snij(g, '804,1149.6 836,1149.6 836,1154 804,1154', 70, LOOD, LOOD); snij(g, '804,1161 830,1161 830,1168.4 804,1168.4', 70, WIT, KOPS); snij(g, (804, 1170, 838, 1173.4), 70, HOUT, KOPS); snij(g, Polygon([(807, 1176), (837, 1176), (837, 1185.4), (807, 1185.4)]).difference(unary_union([Point(816, 1180.6).buffer(3, quad_segs=1), Point(826.6, 1180.6).buffer(3, quad_segs=1)])), 70, HOUT, KOPS)


def fig_14b(g):
    T = 90; D = 34
    # glas in twee stukken, met de koperen haak en het bevestigingsstrookje
    snij(g, [(67, 1291), (549, 1079.6), (556, 1097.4), (74, 1308)], D, GLAS, GLAS); snij(g, [(566, 1072.6), (649.6, 1037), (657.4, 1053.4), (573, 1088.6)], D, GLAS, GLAS)
    haak = Polygon([(54, 1290.6), (84, 1277.6), (87.4, 1284), (62, 1295), (68.6, 1308), (296.6, 1207.6), (304.4, 1206), (304.4, 1252.6), (298.4, 1252.6), (298.4, 1211.4), (150, 1277.4), (148, 1280), (66.4, 1313.4)]); snij(g, haak, 16, KOPER, KOPER, 8)
    # het hout in doorsnede
    snij(g, Polygon([(268.4, 1221), (298.2, 1208), (298.2, 1393)]).union(box(268.4, 1221, 298.2, 1377)).difference(Polygon([(268, 1200), (298.4, 1200), (298.4, 1208), (268, 1221)])).union(Point(284, 1394).buffer(15.6, quad_segs=10)).union(box(279, 1376, 298.2, 1394)), T, HOUT, KOPS)
    snij(g, [(298.4, 1353.4), (458, 1353.4), (458, 1446), (434, 1471.6), (338.4, 1471.6), (338.4, 1457), (298.4, 1457)], T, HOUT, KOPS); snij(g, [(299, 1457.6), (329.6, 1457.6), (329.6, 1471.6), (314, 1471.6), (306, 1468), (301, 1462)], T, HOUT, KOPS); snij(g, [(330.4, 1457.6), (337.8, 1457.6), (337.8, 1478.6), (330.4, 1478.6)], T, HOUT, KOPS)
    snij(g, [(458.6, 1136), (488.4, 1123), (488.4, 1362), (480, 1365), (472, 1374), (468, 1391), (458.6, 1391)], T, HOUT, KOPS)
    snij(g, Polygon([(489, 1122.6), (530, 1113), (550, 1128), (549, 1139), (540, 1142), (543, 1155), (526, 1166), (514, 1184), (511.4, 1200), (514, 1218), (523, 1232), (512, 1244), (489, 1258)]).difference(groef_(513, 1117, 10)), T, HOUT, KOPS)
    snij(g, Polygon([(686, 1021), (766.6, 1021), (766.6, 1185.6), (684, 1185.6), (674, 1181), (668.6, 1172), (667.6, 1167.6), (655.4, 1166), (658, 1150), (654.4, 1136), (645.6, 1125), (632, 1118), (634.6, 1101), (624, 1104.6), (624, 1071.6), (657.6, 1056), (657.6, 1034)]).difference(groef_(640, 1066, 8.6)), T, HOUT, KOPS)
    snij(g, [(686.4, 943), (694, 946), (702, 943), (712, 947), (724, 943), (734, 946), (742.6, 942), (742.6, 1020.8), (686.4, 1020.8)], T, HOUT, KOPS); snij(g, [(686, 1186), (786.6, 1186), (786.6, 1195.6), (776, 1200), (768.6, 1209.6), (760.6, 1209.6), (759, 1204), (754.4, 1204), (754.4, 1210), (708.6, 1210), (702, 1200), (686, 1195.6)], T, HOUT, KOPS)
    # de roede achter het glas: rug boven het glas, geprofileerd been eronder, afgebroken in het midden
    bo = [(103.6, 1259.6), (127.6, 1222.4), (538, 1045.4), (543, 1056), (541, 1062), (549.6, 1079.6), (110, 1272)]; plak(g, bo, D, T, HOUT); plak(g, [(103.6, 1259.6), (127.6, 1222.4), (130, 1228), (543, 1050), (546, 1058), (108, 1264)], D-3, D, HOUT)
    plak(g, [(553, 1038.6), (686, 981), (686, 1021), (657.4, 1035), (566, 1073), (559, 1060), (561, 1052)], D, T, HOUT); plak(g, [(553, 1038.6), (686, 981), (686, 1007), (559, 1060.6)], D-3, D, HOUT)
    st = Polygon([(110, 1286), (127, 1315.6), (139, 1310.6), (150, 1314), (160, 1325), (172, 1347), (184, 1366), (196, 1375.6), (207, 1377), (218, 1371), (224, 1356.6), (232, 1358.6), (240, 1365), (247.6, 1377.6), (268.4, 1366), (268.4, 1219)]); plak(g, st, D, T, HOUT)
    plak(g, [(488.4, 1123), (556, 1097), (565, 1112), (563, 1124), (578, 1142), (576, 1158), (590, 1172), (588, 1190), (604, 1208), (608, 1216), (523, 1254), (489, 1262)], D, T-8, HOUT); plak(g, [(573, 1088.6), (626, 1066), (668, 1100), (668, 1167), (686, 1186), (630, 1209.4), (621, 1190), (618, 1176), (607, 1164), (604, 1150), (595, 1136), (592, 1122), (582, 1108)], D, T-8, HOUT)
    for p, q in (((549, 1128), (566, 1120.4)), ((541, 1154), (584, 1137)), ((523, 1228), (600, 1194.6)), ((590, 1112), (634, 1094.6)), ((596, 1136), (634, 1120)), ((617, 1184), (668, 1164))): balk_(g, p, q, 5, D-2.4, D, HOUT)


def fig_14c(g):
    T = 90; c = 637; sp = lambda P: Polygon([*P, *[(2*c-x, y) for x, y in reversed(P)]])
    snij(g, sp([(637, 1288.4), (695.6, 1303), (695.6, 1317.6), (663, 1317.6)]).difference(unary_union([Point(x, 1318).buffer(7.4) for x in (596, 679)])), T, HOUT, KOPS)
    snij(g, sp([(662.6, 1319.4), (662.6, 1331.4), (695.6, 1331.4), (695.6, 1376), (684, 1376), (687, 1387.4), (675, 1393), (666, 1403), (661.6, 1417), (661, 1432), (664, 1446), (653.4, 1450.4), (654.6, 1460), (650, 1469), (642, 1474)]).difference(unary_union([Point(x, 1336).buffer(7.4) for x in (590, 685)])).difference(unary_union([box(578, 1331, 583, 1337), box(692, 1331, 697, 1337)])), T, HOUT, KOPS)
    for a, e in ((566, 606), (668, 731.6)): snij(g, (a, 1318.4, e, 1331), T, GLAS, GLAS)
    plak(g, (635.8, 1300, 638.2, 1352), 8, 10.6, STAAL); snij(g, (611, 1317.7, 662.6, 1319.3), T, LOOD, LOOD)


# ---- 15, 16: trappen met lichtruimten langs de muren ----
def fig_15(g):
    P = 26; c = (55, 1179.6); X0 = 54; k = box(X0, 1100, 130, 1240)
    muur = unary_union([box(54, 1120, 124, 1127.4), box(104, 1120, 112.6, 1237.4), box(70, 1218, 120, 1237.4), box(54, 1120, 112.6, 1230)]).difference(Point(*c).buffer(49.6, quad_segs=24)).difference(box(54, 1218, 70, 1240)); snij(g, muur, P+3, N); plak(g, box(54, 1120, 112, 1237), P+14, P+17, WIT)
    q = lambda R, a: (c[0]+R*math.cos(math.radians(a)), c[1]-R*math.sin(math.radians(a)))
    for i in range(17):
        a = -80+i*10; v = Polygon([q(14.6, a), q(43.4, a), q(43.4, a+5), q(43.4, a+10), q(14.6, a+10), q(14.6, a+5)]).intersection(k); plak(g, v, P-3-i*1.15, P-.6-i*1.15+(1.2 if i else 6), HOUT)
        for R, b in ((13.6, 1.2), (43.4, 1.2)): plak(g, Polygon([q(R, a), q(R+b, a), q(R+b, a+5), q(R+b, a+10), q(R, a+10), q(R, a+5)]).intersection(k), P-6-i*1.15, P+1-i*1.15, STAAL if R < 20 else HOUT)
    plak(g, (54, 1219, 70, 1237), P-1, P+2, WIT); plak(g, (54, 1229.6, 70, 1231.4), P-2.4, P, N); plak(g, (54, 1235.6, 70, 1237.4), P-2.4, P, N)


def fig_16(g):
    P = 26; snij(g, unary_union([box(48, 1341.6, 171.6, 1349.4), box(52, 1349, 60, 1480), box(159, 1349, 167.4, 1480), box(48, 1480, 62.4, 1488.4), box(155, 1480, 171.6, 1488.4)]), P+3, N); plak(g, (60, 1349, 159, 1481), P+14, P+17, WIT)
    plak(g, (60, 1349.4, 159, 1380.6), P-14, P-11, HOUT); plak(g, (60, 1451.6, 159, 1481), P-2, P+2, WIT); plak(g, (60, 1379.4, 159, 1381.4), P-14.6, P-9, HOUT)
    for i in range(10):
        y1 = 1451.6-i*7.1; plak(g, (69.6, y1-7.1, 98.6, y1), P-2.8-i*.95, P+.6-i*.95, HOUT); plak(g, (119.6, y1-7.1, 149, y1), P-23.8+i*.95, P-20.6+i*.95, HOUT)
    for x, s in ((69, 1), (98.8, 1), (119, 0), (149.4, 0)): langs(g, [(P-1, 1451.6), (P-11, 1380.6), (P-16, 1380.6), (P-6, 1451.6)] if s else [(P-22, 1451.6), (P-12, 1380.6), (P-17, 1380.6), (P-27, 1451.6)], x-.6, x+.6, HOUT)
    [plak(g, (x-1.4, y-1.4, x+1.4, y+1.4), P-(17 if y < 1400 else 9), P, HOUT) for x in (69, 98.8, 119, 149.4) for y in (1380.6,)]


# ---- 17: vloeren die licht doorlaten ----
def fig_17(g):
    T = 60; X0, X1 = 701.6, 810.6
    for y in (1230, 1296):                                              # roosters met kleine, zware glasplaten op ijzeren ribben
        for x in (720.6, 791): snij(g, [(x-7, y+4.6), (x+6.6, y+4.6), (x+6.6, y+6), (x+4, y+8), (x+2.8, y+12), (x+2.8, y+16.6), (x-2.8, y+16.6), (x-2.8, y+12), (x-4, y+8), (x-7, y+6)], T, STAAL, STAAL)
        n, m = 9, 5; w, h = (X1-X0)/n, T/m
        for i in range(n+1): x = min(X1-1.6, max(X0, X0+i*w-.8)); plak(g, (x, y, x+1.6, y+4.8), 0, T, STAAL)
        for j in range(m+1): d = min(T-1.6, max(0, j*h-.8)); plak(g, (X0, y+.1, X1, y+4.7), d, d+1.6, STAAL)
        [plat(g, box(X0+i*w+1, j*h+1, X0+(i+1)*w-1, (j+1)*h-1), y+.5, y+3.9, GLAS) for i in range(n) for j in range(m)]; plak(g, (X0, y+8.6, X1, y+15.6), T-3, T, STAAL); plak(g, (X0, y+10, X1, y+11), T-4, T-3, STAAL)
    plak(g, (X0, 1258.6, X1, 1260), 0, T, WIT)
    for i in range(7): x = X0+i*(X1-X0-3)/6; plak(g, (x, 1281.4, x+3, 1287), 0, T, STAAL)
    for j in range(7): d = j*(T-2)/6; plak(g, (X0, 1282.4, X1, 1286), d, d+2, STAAL)


# ---- 18: koepelzaal met een lantaarn op het dak ----
def fig_18(g):
    T = 62; c = 922.6; E = lambda rx, ry, a0, a1, n=20, y0=1372.: [(c+rx*math.cos(math.radians(a0+(a1-a0)*i/n)), y0-ry*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
    for s in (-1, 1):
        f = lambda x, y: (2*c-x, y) if s > 0 else (x, y); snij(g, sorted_vak(f(845, 1309.6), f(853, 1427)), T); snij(g, sorted_vak(f(843.6, 1424), f(854.4, 1430)), T, N); zijmuur(g, *sorted((f(846, 0)[0], f(853, 0)[0])), 1430, 1488, T, [(0, 24, 1430, 1488), (38, 58, 1430, 1488)])
        boog = [(c+s*(p[0]-c), p[1]) for p in E(69.6, 64, 0, 66)]; buiten = [(c+s*(p[0]-c), p[1]) for p in E(77.6, 74, 0, 68)]; snij(g, Polygon([*boog, *reversed(buiten)]).buffer(0).intersection(box(845, 1290, 1000, 1372)), T); hout_(g, Polygon([f(890, 1303), f(896, 1303), f(897, 1314), f(891, 1316)]), T)
        for y0, y1 in ((1302.6, 1304.8), (1308.6, 1310.4)): plak(g, sorted_vak(f(835.6, y0), f(892, y1)), 0, T, HOUT if y0 < 1305 else WIT)
        [plak(g, sorted_vak(f(836, 1304.8), f(892, 1308.6)), d, d+4, HOUT) for d in (1, 20, 39, T-5)]; plak(g, sorted_vak(f(835.6, 1249), f(880, 1252)), 0, T, LOOD); [plak(g, sorted_vak(f(836, 1252), f(880, 1254.6)), d, d+4, HOUT) for d in (1, 29, T-5)]
        for x in (849, 866, 880.6): [plak(g, sorted_vak(f(x-1.9, 1254.6), f(x+1.9, 1302.6)), d, d+4, HOUT) for d in (1, 29, T-5)]
        snij(g, LineString([f(880.6, 1254), f(893.4, 1306)]).buffer(1.2, cap_style=2), T, HOUT, KOPS); glasdak(g, f(922.6, 1222.6), f(874.6, 1235), 0, T, 6, 1, 1.6, 2.8, op=.2); hout_(g, sorted_vak(f(879, 1233.6), f(884, 1237)), T); [plak(g, sorted_vak(f(880.6, 1237), f(882.6, 1249.6)), d, d+2, HOUT) for d in (0, 15, 30, 45, T-2)]; plak(g, sorted_vak(f(881.4, 1237), f(882, 1249.6)), .6, T, GLAS)
        for y0, y1 in ((1383, 1385), (1390, 1392)): plak(g, sorted_vak(f(830, y0), f(845, y1)), 0, T, WIT)
        plak(g, sorted_vak(f(830, 1385), f(845, 1390)), 1, 6, HOUT)
    hout_(g, (c-2, 1220.6, c+2, 1226), T)
    # plafondlicht in de kruin, achterwand met kroonlijst en deur
    P = [(c+x, 1307-6.4*(1-(x/28)**2)) for x in range(-28, 29, 7)]; [balk_(g, p, q, 1, .4, T, GLAS) for p, q in zip(P, P[1:])]; [(snij(g, LineString([p, q]).buffer(1.1, cap_style=2), 2, HOUT, HOUT), plak(g, LineString([p, q]).buffer(1.1, cap_style=2), T/2, T/2+2, HOUT), plak(g, LineString([p, q]).buffer(1.1, cap_style=2), T-2, T, HOUT)) for p, q in zip(P, P[1:])]; [plak(g, (x-.8, y-1.6, x+.8, y+1.6), .4, T, HOUT) for x, y in P]
    plak(g, (c-28, 1308.4, c+28, 1310), T-2, T, WIT)
    plak(g, Polygon([*E(69.8, 64.4, 0, 180, 32)]), T, T+4, WIT); plak(g, (853, 1372, 992.2, 1488), T, T+4, WIT, [box(908.4, 1429, 939.6, 1488)]); wandlijst(g, 853, 992.2, 1373, 1387, T, 'o2.4+1.6 r1.4+.8 r3-1 o3+3 r1.6+1'); g.deur((908.4, 1429, 939.6, 1488), 2, ((0, .3), (.34, 1.)), -T, HOUT, 3, 'o1.4+.8'); g.lijst([(908.4, 1488), (908.4, 1429), (939.6, 1429), (939.6, 1488)], 'r1+1.4 o2+1', -T, 0, WIT, 1)
    plak(g, Polygon([(882, 1250), (963.2, 1250), (950.6, 1306), (894.6, 1306)]), T-2, T, HOUT); plak(g, (881, 1236, 964, 1250), T-2, T, HOUT, [box(884, 1238, 961, 1249)]); plak(g, (884, 1238, 961, 1249), T-1.4, T-.6, GLAS); [plak(g, (x-.8, 1237, x+.8, 1249.6), T-2, T, HOUT) for x in (896, 909, 922.6, 936, 949)]; plak(g, (835.6, 1487.6, 1009.6, 1491), 0, T, N)
    straal_licht(g, [((898, 1252), (898, 1304)), ((947, 1252), (947, 1304)), ((882, 1252), (991, 1372)), ((963, 1252), (854, 1372)), ((900, 1252), (989, 1352)), ((945, 1252), (856, 1352))])


# ---- 19, 20, 21: glasroeden van hout, ijzer en zink ----
def fig_19(g):
    T = 60; c = 232
    snij(g, [(202.6, 1451), (213.6, 1451), (213.6, 1440), (216, 1437), (248, 1437), (250.4, 1440), (250.4, 1451), (261.4, 1451), (261.4, 1464), (252, 1465.4), (240, 1463.6), (228, 1465.6), (214, 1463.8), (202.6, 1465)], T, HOUT, KOPS)
    for s in (-1, 1): f = lambda x, y: (c+s*(x-c), y); snij(g, Polygon([f(251, 1445.6), f(281, 1445.6), f(281, 1450.8), f(251, 1450.8)]), T, GLAS, GLAS); snij(g, Polygon([f(250.6, 1438.6), f(260, 1445.4), f(250.6, 1445.4)]), T, MORTEL, MORTEL)
    snij(g, [(202, 1443.4), (214, 1431.6), (250, 1431.6), (262, 1443.4), (262, 1446), (258, 1446), (249, 1436.4), (215, 1436.4), (206, 1446), (202, 1446)], T, LOOD, LOOD); [g.zet(STAAL, 9, x, round(g.H-1431.6, 1), [2, 1.4, 1, d+2, 4]) for x in (222, 242) for d in (8, 38)]


def fig_20(g):
    T = 60; c = 533; f = lambda s, P: Polygon([(c+s*x, y) for x, y in P])
    snij(g, unary_union([f(s, [(0, 1383.4), (2.8, 1383.4), (2.8, 1393), (9.6, 1393), (10.4, 1403.4), (7, 1408.4), (3.4, 1411), (2.8, 1430), (0, 1430)]) for s in (-1, 1)]).buffer(.05), T, STAAL, STAAL)
    for s in (-1, 1): snij(g, f(s, [(9.8, 1393.4), (34, 1393.4), (34, 1398.2), (9.8, 1398.2)]), T, GLAS, GLAS); snij(g, f(s, [(10.4, 1398.4), (24, 1398.4), (24, 1402.6), (10.4, 1402.6)]), T, LOOD, LOOD); snij(g, f(s, [(3, 1385.6), (8.4, 1393), (13, 1393), (3, 1383.8)]), T, MORTEL, MORTEL)


def fig_21(g):
    T = 60; c = 754.4; f = lambda s, P: Polygon([(c+s*x, y) for x, y in P])
    snij(g, unary_union([f(s, [(0, 1377.6), (5, 1377.6), (5, 1391), (3, 1393), (2.8, 1428), (0, 1428)]) for s in (-1, 1)]).buffer(.05), T, STAAL, STAAL)
    for s in (-1, 1):
        snij(g, f(s, [(3.2, 1399.8), (34, 1399.8), (34, 1405), (3.2, 1405)]), T, GLAS, GLAS); snij(g, f(s, [(5.2, 1389), (13.6, 1399.6), (3.2, 1399.6), (3.2, 1393.2), (5.2, 1391.2)]), T, MORTEL, MORTEL)
        snij(g, LineString([(c+s*x, y) for x, y in ((15.6, 1405.4), (15.6, 1412), (9.4, 1415.6), (6.4, 1421), (5.4, 1427), (0, 1428.4))]).buffer(.9, cap_style=2, join_style=1), T, LOOD, LOOD); snij(g, LineString([(c+s*9.2+5.4*math.cos(math.radians(a)), 1405.6+4.4*math.sin(math.radians(a))) for a in range(0, 181, 20)]).buffer(.7, cap_style=2, join_style=1), T, LOOD, LOOD)


@blad(B_97, 'Onderdeelen: bovenlichten', (-26, 12), 1552)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9, fig_10a, fig_10b, fig_a, fig_c, fig_e, fig_g, fig_11, fig_12a, fig_12b, fig_13, fig_14a, fig_14b, fig_14c, fig_15, fig_16, fig_17, fig_18, fig_19, fig_20, fig_21): f(g)
