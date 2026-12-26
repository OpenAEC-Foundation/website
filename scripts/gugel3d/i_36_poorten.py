"""Plaat V.1, Poorten en buitendeuren: tien deurpanelen en deurvleugels met spijkers en smeedwerk, drie hele poorten, en de doorsneden en sierspijkers a tot i."""
from i_35_pilasters import *
from basis import Bouw
from smeed import lijnwerk

P_, KOPS = '069L', 15                                                                # KOPS: hout op de kopse kant, voor de doorsneden


def verf(L, mat):
    """Alles wat standaard natuursteen zou zijn, krijgt het materiaal van de deur."""
    for u in L:
        if isinstance(u, dict): verf(u['g'], mat)
        elif u[0] == N: u[0] = mat


def van(mat):
    """Een figuur die in zijn geheel van een ander materiaal is."""
    def om_(doe):
        def f(g):
            w = Bouw(); w.X = 9e3; doe(Gevel(w, g.H)); verf(w.d, mat); g.b.d += w.d
        f.__name__ = doe.__name__; f.__module__ = doe.__module__; return f
    return om_


def houtvoeg(g, p, q, uit, dik=.8):
    """Een naad tussen twee stukken hout, als donkere lijn."""
    g.vlak(LineString([p, q]).buffer(dik/2, cap_style=2), uit+.25, 1, 31, klein=.1)


def zet_om(g, m, doe):
    """Teken `doe` op een eigen vlak en zet het met de matrix `m` (drie rijen van vier) op zijn plaats."""
    w = Bouw(); w.X = 9e3; doe(Gevel(w, g.H)); g.b.d.append({'g': [e for q in w.d for e in (q['g'] if isinstance(q, dict) and 'g' in q and 'm' not in q else [q])], 'm': [round(v, 5) for v in m]})


def naar(g, m, van_, op, doe):
    """Draai om het punt `van_` = (x, uit, y) van het eigen vlak en zet dat punt op `op`; `m` = de draaiing als drie rijen van drie."""
    a, b = [(p[0], -p[1], g.H-p[2]) for p in (van_, op)]; zet_om(g, [v for i in range(3) for v in (*m[i], b[i]-sum(m[i][j]*a[j] for j in range(3)))], doe)


OMLAAG = ((1, 0, 0), (0, 0, -1), (0, 1, 0))                                          # het voorvlak wijst naar beneden
def OPZIJ(a): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return ((c, s, 0), (-s, c, 0), (0, 0, 1))          # het voorvlak draait a graden naar rechts


def tor(a, b, u, h, n=12): return [(a+(b-a)*(1-math.cos(math.pi*i/n))/2, u+h*math.sin(math.pi*i/n)) for i in range(n+1)]


def schijf(g, x, y, P, uit=0, mat=N, zak=2): r = P[0][0]; g.knop(x, y, r, [(r-a, u) for a, u in P], uit, mat, zak)


def rij_(g, weg, steek, w, op, hoog, uit, mat=N, punt=0, eind=.5):
    """Bolletjes of blaadjes langs een lijn, dwars op de looprichting."""
    L = LineString(weg); n = max(1, round(L.length/steek))
    for i in range(n):
        s = (i+eind)/n*L.length; p, q = L.interpolate(max(s-.2, 0)), L.interpolate(min(s+.2, L.length)); c = L.interpolate(s); a = math.degrees(math.atan2(q.x-p.x, p.y-q.y))-90; bol(g, c.x, c.y, w, op, None, a, hoog, uit, punt, mat)


def nagels(g, X, Y, r, hoog, uit, weg=None):
    for x in X:
        for y in Y: (weg is None or not weg.contains(Point(x, y))) and piramide(g, (x-r, y-r, x+r, y+r), uit, hoog, STAAL)


def ruitnagels(g, P, r, hoog, uit):
    """Op hun punt gezette vierkante spijkers."""
    for x, y in P: piramide(g, [(x, y-r), (x+r, y), (x, y+r), (x-r, y)], uit, hoog, STAAL)


def op_lijn(x0, y0, x1, y1, n): return [(x0+(x1-x0)*i/(n-1), y0+(y1-y0)*i/(n-1)) for i in range(n)]


def ruit4(x, y, a, b): return Polygon([(x, y-b), (x+a, y), (x, y+b), (x-a, y)])


# ---- 1: een cassette met een schelpenroos ----
@van(HOUT)
def fig_1(g):
    c, y = 192, 263; K = box(74, 143, 278, 343); M = box(111, 181, 275, 343.6); g.vlak(K.difference(M), 0, W_); g.vlak(unary_union([box(74, 143, 80, 343), box(74, 143, 278, 149)]), 2.4, 0); g.vlak(unary_union([box(105, 175, 111, 343), box(105, 175, 278, 181)]), 1, 0)
    rij_(g, [(77, 343), (77, 146)], 4.4, 1.7, 2.5, 1.4, 2.4); rij_(g, [(78, 146), (278, 146)], 4.4, 1.7, 2.5, 1.4, 2.4); rij_(g, [(108, 343), (108, 178)], 6.5, 2.3, 2.3, 2.6, 1); rij_(g, [(108, 178), (277, 178)], 6.5, 2.3, 2.3, 2.6, 1); g.vlak((275, 181, 278, 343), 1, W_)
    rand_(g, M, [(0, 0), (.6, 1.6), (2.6, 1.6), (3, .4), *tor(3.2, 5, .2, 1), (5.4, 0), (10, -4.6), (10.4, -4), (11.4, -4), (11.8, -5.6), (13, -6)], 0, 1, N, W_); V = box(123.6, 193.4, 262.4, 331); H_ = []
    for s in (1, -1):
        for t in (1, -1): H_.append(Polygon([(c+s*65.5, y-t*65.6), (c+s*27, y-t*65.6), *[(c+s*68.6*math.sin(a), y-t*68.6*math.cos(a)) for a in (math.radians(v) for v in range(25, 66, 4))], (c+s*65.5, y-t*28)]).buffer(-.4).buffer(.3))
    g.vlak(V, -6, W_+4, N, H_+[Point(c, y).buffer(60)]); [(treden_(g, q, [(1, -7), (2, -8)], N, 3), g.vlak(q, -9.4, W_+4)) for q in H_]
    schijf(g, c, y, [(66.6, -6), (66.2, -3.4), (64.8, -2.6), (64.4, -4.4), (58.4, -4.4), (58, -2.4), *[(57.6-a, u) for a, u in tor(0, 5.6, -2, 2.4)], (51.6, -5), (48.6, -5), (48.2, -8), (0, -8)], 0, N, W_+2)
    o = lambda r, a0=0, a1=360, n=60: [(c+r*math.sin(math.radians(a0+(a1-a0)*i/n)), y-r*math.cos(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]; rij_(g, o(61.4, n=120), 7, 3.1, 2.9, 2.4, -4.6, N, -.5); rij_(g, o(61.4, 3.3, 363.3, 120), 7, 1, 2.6, 1.6, -4.6); rij_(g, o(50.2, n=120), 3.5, 1.4, 1.4, 1.5, -5)

    def roos(k):
        for i in range(5):
            a = math.radians(72*i); f = lambda l, w, a=a: (c+l*math.sin(a)+w*math.cos(a), y-l*math.cos(a)+w*math.sin(a)); e = [(19, 2), (24, 5.4), (29, 9.4), (34, 11.8), (39, 12), (43, 10), (46.4, 6), (48, 1.6)]; p = Polygon([f(l, -w) for l, w in e]+[f(l, w) for l, w in e[::-1]])
            k.vorm(p, 5, 5, 1.4); k.vorm(p.buffer(-1.8), 6.2, 9, 3); [k.groef([f(21, w*.16), f(30, w*.62), f(39, w*1.02)], 1.6, 1.8, 1, .3) for w in (-9, -5.4, -1.8, 1.8, 5.4, 9)]
            b = a+math.radians(36); h = lambda l, w, b=b: (c+l*math.sin(b)+w*math.cos(b), y-l*math.cos(b)+w*math.sin(b)); k.blad([h(20, 0), h(34, 0), h(47, 0)], 11, 3.8, .8, 1.4, .62, .3, 3); [k.blad(vloei([h(26, s*2), h(36, s*6), h(45, s*13)], 5), 6.4, 3.2, .8, 1, .6, .25, 3) for s in (1, -1)]
    veld(g, (c-49, y-49, c+49, y+49), -8, roos, .7, .5); schijf(g, c, y, [(19.6, -8), (19.6, -3.4), (18.4, -2.4), (16.2, -2.4), (15, -3.4), (15, -5), (0, -5)], 0, N, 4); [bloemblad(g, c+7*math.sin(a), y-7*math.cos(a), 7.6, 6.4, math.degrees(a), 2, -5, .6) for a in (2*math.pi*i/8 for i in range(8))]; roosje(g, c, y, 6.6, 6, -5)

    def rank(k, f, L):
        # het fries: een doorlopende rank met spitsovale velden, een knop in elk veld en bladeren aan de kruisingen
        n = 80
        for l0, l1 in L:
            m, h = (l0+l1)/2, (l1-l0)/2
            for s in (1, -1): k.streng([f(l0+2*h*i/n, s*8.4*math.sin(math.pi*i/n)**.8) for i in range(n+1)], 2, 3.4, .5); [k.blad(vloei([f(m+t*h, s*.6), f(m+t*h*.8, s*4.6), f(m+t*h*.44, s*10)], 5), 5, 3.4, .6, .8, .5, .25, 3) for t in (1, -1)]; [k.blad(vloei([f(m-t*h*.1, 0), f(m+t*h*.3, s*3.6), f(m+t*h*.56, s*4)], 5), 4, 3.6, .6, .8) for t in (1, -1)]
            [k.blad([f(m-t*2, 0), f(m+t*h*.6, 0)], 5.4, 4, .8, .9, .5, .2, 3) for t in (1, -1)]; k.bol(*f(m, 0), 3, 3, 5)
    veld(g, (80.4, 174, 104.6, 343), 0, lambda k: rank(k, lambda l, w: (92.4+w, l), [(176, 201), (202, 248), (250, 268), (269, 311), (312, 342)]), .5); veld(g, (105, 149.4, 278, 174.6), 0, lambda k: rank(k, lambda l, w: (l, 162+w), [(106, 133), (134, 190), (192, 248), (249, 277)]), .5)
    schijf(g, 92.4, 161.6, [(11.6, 0), (11.6, 2), (10.6, 3), (9.4, 2), (9, .4), (0, .4)]); [bloemblad(g, 92.4+2*math.sin(a), 161.6-2*math.cos(a), 6.2, 4, math.degrees(a), 1.8, .4, .5) for a in (2*math.pi*i/8 for i in range(8))]; bol(g, 92.4, 161.6, 2, 2, hoog=2.4, uit=.4)
    for q in H_: x, z = q.centroid.x, q.centroid.y; s, t = (1 if x > c else -1), (1 if z < y else -1); X, Z = c+s*61, y-t*61; f = lambda a, b, s=s, t=t, X=X, Z=Z: (X-s*a, Z+t*b); veld(g, (min(X, X-s*36)-2, min(Z, Z+t*36)-2, max(X, X-s*36)+2, max(Z, Z+t*36)+2), -9.4, lambda k: (k.blad([f(0, 0), f(12, 12)], 8, 4, 1, 1, .5, .3, 3), [k.blad(vloei([f(1, 1) if not o_ else f(1, 1), f(*((14, 1) if not o_ else (1, 14))), f(*((29, 0) if not o_ else (0, 29)))], 6), 7, 3.6, .8, 1, .35, .3, 4) for o_ in (0, 1)], [k.streng(vloei([f(*w) for w in (((4, 3), (12, 8), (17, 5.6)) if not o_ else ((3, 4), (8, 12), (5.6, 17)))], 5), 1.8, 3, .6) for o_ in (0, 1)]), .5)


@van(KOPS)
def doorsnede_a(g):
    p = [(73, 101), (260, 101), (260, 131), (232, 129), (228, 130), *vloei([(221, 122), (216, 120), (211, 120)], 4), (210, 112), (203, 112), (203, 116), (196, 118), *vloei([(190, 121), (180, 122), (170, 121)], 4), *vloei([(157, 123), (148, 127.4), (140, 130), (128, 134), (115, 130)], 5)[1:], (111, 129), (111, 134), (101, 134), (100, 129), (85, 128), (79, 132), (73, 132)]
    g.vlak(p, 0, 16, N); g.vlak([(157, 129.6), (170, 121), (222, 121), (234, 129.6)], -4, 16, N)


# ---- 2: vier ruitvormige panelen in een raamwerk ----
@van(HOUT)
def fig_2(g):
    V = [(303, 105.5, 379, 198.5), (398, 105.5, 472.6, 198.5), (303, 216.5, 379, 309), (398, 216.5, 472.6, 309)]; g.vlak((281, 103, 480, 345), 0, 14, N, V)
    for v, (cx, cy) in zip(V, ((341, 152), (435.3, 152.4), (341, 262.6), (435.3, 263))):
        inzet(g, v, 0, [(0, 0), (.8, 0), (1, -1.6), *tor(1.2, 4.6, -1.8, 1.8), (5, -2.4), (6, -2.6), (7, -4), (9.4, -5.6), (12.2, -6), (12.4, -8), (13, -8)], -11, N, 14); x0, y0, x1, y1 = v; R = ruit4(cx, cy, 25, 33); g.vlak(R, -8.4, 8, N, [ruit4(cx, cy, 24, 31.6)])
        rand_(g, ruit4(cx, cy, 25, 33), [(0, -8.4), (0, -6), (.6, -5), (1.8, -5), (2.2, -6), *[(2.4+a, u) for a, u in tor(0, 2.4, -6.2, 1.2)], (5, -7.4), (6, -8.6)], 0, 1, N, 11); g.vlak(ruit4(cx, cy, 25, 33), -8.6, 11); [treden_(g, q, [(2, -9)], N, 3) for q in delen(box(x0+13, y0+13, x1-13, y1-13).difference(ruit4(cx, cy, 25, 33))) if q.area > 9]
        def blad4(k, cx=cx, cy=cy):
            for a in range(4):
                f = lambda l, w, a=a: (cx+(l*math.sin(a*math.pi/2)+w*math.cos(a*math.pi/2))*16.4/20, cy-(l*math.cos(a*math.pi/2)-w*math.sin(a*math.pi/2))); k.vorm(Polygon([f(*q) for q in ((2, -2), (6, -6.4), (10, -5), (11, -7), (15, -4.4), (20, 0), (15, 4.4), (11, 7), (10, 5), (6, 6.4), (2, 2))]), 4, 3, .8); k.groef([f(3, 0), f(18, 0)], 1.2, 2, 1); [k.groef([f(4, 0), f(9.6, s*5)], 1, 1.4, 1) for s in (1, -1)]
        veld(g, (cx-17, cy-21, cx+17, cy+21), -8.6, blad4, .45); bol(g, cx, cy, 3.6, 3.6, hoog=5.4, uit=-8.6)
    for x, y0, y1, X in ((302, 199, 215.6, 313.4), (302, 309, 325, 313.4)): houtvoeg(g, (x, 103 if y0 < 250 else y0), (x, y1), .05, .8); houtvoeg(g, (x, y1), (X, y1), .05, .7)
    houtvoeg(g, (302, 325), (302, 345), .05, .8); houtvoeg(g, (302, 199.4), (380, 199.4), .05, .7); [houtvoeg(g, (302, y), (397, y), .05, .7) for y in (310,)]
    for x0, x1, y in ((380, 397, 190), (380, 397, 226.6), (380, 397, 298.6)): houtvoeg(g, (x0, y), (x1, y), .05, .7)
    for x in (380, 397): [houtvoeg(g, (x, a), (x, b), .05, .7) for a, b in ((190, 199), (216, 226.6), (298.6, 310))]
    [g.knop(x, y, 1.6, 'k.5+.8', 0, KOPS) for x, y in ((307, 204), (307, 211), (385, 194.6), (392, 194.6), (385, 221.4), (392, 221.4), (307, 314), (307, 321), (385, 304.4), (392, 304.4))]


# ---- 3: een vleugel met vijf nagelvakken, links de opzet en rechts de uitwerking ----
@van(HOUT)
def fig_3(g):
    Y = (132, 166.6, 200.6, 235, 269.6); L = [(528.4-.6*i*.6, y, 550.4-.36*i, y+22.2) for i, y in enumerate(Y)]; R = [(565-.5*i, y, 587.4-.5*i, y+22.2) for i, y in enumerate(Y)]; g.vlak((501, 107, 611, 333), 0, 10, N, L+R)
    lijst_ = [(0, 0), (0, 4), (2.4, 4), (2.8, 3), (4.4, 3), *tor(4.8, 7.4, 2.6, 1.4), (8, 1.6), (8.4, .4), (10, 0)]; rand_(g, (501, 107, 611, 318), lijst_, 0)
    for v in L: g.vlak(v, 2, 10)
    g.vlak([(519, 112), (521, 112), (521, 313), (519, 313)], 1.2, 0); g.vlak((592.6, 112, 595, 313), 1.2, 0); g.vlak((511, 122.6, 601, 125), 1.2, 0); g.vlak((511, 299, 601, 301.4), 1.2, 0)
    for x0, y0, x1, y1 in R:
        inzet(g, (x0, y0, x1, y1), 0, [(0, 0), (0, 3.4), (1, 3.8), (2.4, 3), (3.8, -1), (4.6, -1)], -1, N, 10); cx, cy = (x0+x1)/2, (y0+y1)/2; o = lambda r: [(cx+r*math.cos(math.radians(a)), cy-r*math.sin(math.radians(a))) for a in range(22, 383, 45)][:8]; g.vlak(o(6.4), 2, 2); rand_(g, o(6.4), [(0, 2), (2.4, 3.6), (3, 3.6)], 0, 1); g.vlak(o(3.6), 3.6, 0)
    vrij = unary_union([box(*v).buffer(1.6) for v in R]); X = [560.4+5.85*i for i in range(9)]; Z = [128.4+6.62*i for i in range(26)]
    for x in X:
        for y in Z: (x > 590.5 or vrij.contains(Point(x, y)) or 298 < y < 302) or nop(g, x, y, .75, 0)
    for x in X: [nop(g, x, y, .75, 1.2 if y in (123.8, 300.2) else 0) for y in (123.8, 300.2, 320.6, 325.6, 331)]
    for y in [115.6, 119.6]+Z+[303.6, 308]: nop(g, 593.8, y, .75, 1.2)
    for y in [112+6.62*i for i in range(31)]: nop(g, 607.4, y, .75, 3)
    for x in [560.4+5.85*i for i in range(8)]: [nop(g, x, y, .75, 3) for y in (110.6, 314.4)]


@van(KOPS)
def doorsnede_b(g):
    p = [(609, 75), (609, 98), *vloei([(609, 98), (612, 104), (620, 111)], 4)[1:], (624, 114), (627, 114), (627, 130), *vloei([(627, 130), (633, 137), (638, 143), (638, 147), (632, 151), (627, 158), (626.4, 166), (628, 175), (632, 181), (637, 186)], 4)[1:], (637, 191), *vloei([(637, 191), (631, 196), (626, 203)], 4)[1:], (626, 217), *vloei([(626, 217), (633, 225), (637, 231)], 4)[1:], (637, 260), *vloei([(637, 260), (639, 268), (645, 277), (648, 284), (655, 291)], 4)[1:], (655, 345), (660, 345), (660, 75)]; g.vlak(p, 0, 18, N)
    for x, y in ((627, 121), (626, 210), (637, 246)): zijde(g, x, 0, lambda h, y=y: schijf(h, -9, y, [(6, 0), (6, 2.2), (4.6, 2.6), (4.4, 5), (3, 8), (2.6, 9.6), (0, 10.4)], 0, STAAL))


# ---- 4: kruisvormige velden met ronde nagels, ei- en hartlijsten en een hoekschijf ----
@van(HOUT)
def fig_4(g):
    K = box(660, 108, 833, 349); k2 = [(693, 170), (740, 170), (740, 187.6), (756.6, 187.6), (756.6, 234), (740, 234), (740, 251), (692, 251), (692, 234), (674.4, 234), (674.4, 187.6), (693, 187.6)]; k1 = [(675.4, 107), (675.4, 132.2), (692.6, 132.2), (692.6, 151.6), (741, 151.6), (741, 132.6), (758, 132.6), (758, 107)]; F = [(0, 0), (0, 2.6), (.8, 3.4), (3, 3.4), (3.4, 2.4), (4, 2.4), (5, 1), (7.6, -.6), (8.6, -3), (9.2, -3)]
    A, B = Polygon(k1).intersection(box(0, 108, 999, 999)), Polygon(k2); g.vlak((660, 108, 769, 263), 0, 10, N, [A, B])
    for p, kn in ((B, None), (Polygon([(x, 98 if y == 107 else y) for x, y in k1]), K)): knip_rand(g, p, F, 0, kn, N, 10); g.vlak(p if kn is None else p.intersection(K), -3, 10)
    v = box(660, 108, 769, 263)
    for x, y, u in ((775, 269, 1.4), (779, 273, 1.4), (784.4, 279, -2.6), (801.4, 296, 2), (802.4, 297, 3.6), (807, 302, 3), (814, 311, 2.4), (820, 318, 4), (833, 349, 5.4)): q = box(660, 108, x, y); g.vlak(q.difference(v), u, 10); v = q
    R = Polygon(k1).buffer(1).union(B.buffer(1)); [nop(g, x, y, 2.1, 0) for x in (668, 687, 700.6, 715.6, 730.4, 745.4, 763.6) for y in (122, 138, 156, 164.6, 181, 196, 210, 224, 240.6, 257) if not R.contains(Point(x, y))]
    ei = lambda x, y, st, w, op, h, u: (rij_(g, [(x, 108.4), (x, y-w)], st, w, op, h, u), rij_(g, [(660.4, y), (x+w*.6, y)], st, w, op, h, u)); ei(772, 266, 6, 2.5, 2.9, 2.4, 1.4); ei(804.8, 299.6, 4.6, 1.7, 1.7, 1.7, 3); ei(817, 314.6, 7, 2.9, 3, 2.6, 4); [nop(g, 778, 112+7*i, 1.2, 1.4) for i in range(23)]; [nop(g, 664+7*i, 271.4, 1.2, 1.4) for i in range(17)]; [nop(g, 811, 112+7.1*i, 1.3, 2.4) for i in range(28)]; [nop(g, 664+7.1*i, 306.6, 1.3, 2.4) for i in range(21)]

    def harten(k):
        for i in range(11):
            y = 111+14.5*i; h = lambda P: [(793.6+a, y+b) for a, b in P]
            for s in (1, -1): k.streng(vloei(h([(0, 12.6), (s*4, 8), (s*6, 3.4), (s*4.4, .4), (s*1.6, 1.2), (s*1.4, 4)]), 5), 1.9, 3.4, .6, 1.4)
            k.blad(h([(0, 11), (0, 4.4)]), 4, 3.4, .6, .8); k.bol(793.6, y+13.6, 1.7, 1.7, 3.6)
    veld(g, (786, 108.4, 801.4, 270), 2, lambda k: (harten(k), k.beperk(box(786, 108.4, 801.4, 269))), .4)

    for j in range(3): [g.vlak(box(max(660, 658.4+5*i+2.5*(j % 2)), 283+3.2*j, 662.6+5*i+2.5*(j % 2), 285.6+3.2*j).buffer(-.3).buffer(.3), 3, 0) for i in range(19)]
    veld(g, (754, 279, 775, 297), 2, lambda k: [k.blad([(757, 287.8), (757+12*math.cos(a), 287.8-9*math.sin(a))], 5, 3.4, .8, 1, .6) for a in (math.radians(v) for v in (-72, -36, 0, 36, 72))], .4); schijf(g, 793, 289, [(21, 2), (21, 5), (20, 6), (12.4, 6), (12, 7.4), (10.8, 8.2), (9.6, 7.4), (9.4, 5.4), (7.4, 5.4), *[(7*math.cos(a), 5.4+5*math.sin(a)) for a in (math.pi*i/20 for i in range(10))], (0, 10.4)], 0, N, 4); [nop(g, 793+16.6*math.cos(a), 289-16.6*math.sin(a), 2, 6) for a in (math.pi*i/4+math.pi/8 for i in range(8))]


# ---- 5: een nagelvlak met cassetten met bladwielen ----
@van(HOUT)
def fig_5(g):
    K = box(834, 108, 1035, 396); V = box(834, 108, 984, 326); C1, C2 = box(849.6, 191.4, 948.6, 292.4), box(849.6, 55, 949.6, 156); g.vlak(V, 0, 10, N, [C1, C2]); g.lijst([(834, 340), (996.6, 340), (996.6, 108)], [(0, 3), (.6, 4), (2.6, 4), (3, 3.2), *tor(3.4, 7, 3, 1.8), (7.6, 2.4), (10, 1), (12.6, 0)], 0, 0, N, 10); g.vlak(K.difference(box(834, 108, 996, 339.6)), 3, 10)
    for v, x, y in ((C1, 899, 242), (C2, 899.6, 105.6)):
        knip_rand(g, v, [(0, 0), (0, 2.6), (.6, 3.4), (3.4, 3.4), (4, 2), (6, 1), (8, -3.4), (8.6, -3.4)], 0, K, N, 10); s = lambda q: q.intersection(K); g.vlak(s(v), -3.4, 10); P = Point(x, y)
        for a, e, u in ((39.4, 37.4, -.6), (37.6, 31.6, 1.6), (32, 28, -.4), (11, 8.6, 2), (8.8, 0, .8)): g.vlak(s(P.buffer(a, quad_segs=24).difference(P.buffer(e, quad_segs=20)) if e else P.buffer(a, quad_segs=16)), u, 6)
        def wiel(k, x=x, y=y):
            for i in range(8): a = math.pi*i/4; k.blad([(x+9*math.sin(a), y-9*math.cos(a)), (x+28.6*math.sin(a), y-28.6*math.cos(a))], 11, 5, .8, 1.2, .5, .42, 3); k.streng([(x+9*math.sin(a), y-9*math.cos(a)), (x+24*math.sin(a), y-24*math.cos(a))], 2, 5.6, 1, 1)
            for s_ in (1, -1):
                for t in (1, -1): [k.blad(vloei([(x+s_*41, y+t*42), (x+s_*(41-a), y+t*(42-b)), (x+s_*(41-c), y+t*(42-d))], 5), 6.4, 4.4, .8, 1, .5, .34, 3) for a, b, c, d in ((6, 6, 12.4, 12.4), (8, 2, 16, .6), (2, 8, .6, 16))]
            k.beperk(K)
        veld(g, (x-42, y-43, x+42, y+43), -3.4, wiel, .5)
        [bol(g, x+4.4*math.sin(a), y-4.4*math.cos(a), 1.9, 2.6, None, math.degrees(a), 2, .8) for a in (math.pi*i/3 for i in range(6)) if y-4.4*math.cos(a) > 110]; y > 200 and bol(g, x, y, 2.4, 2.4, hoog=3, uit=.8)
    b = [114.6, 127, 139.4, 151.4, 163, 173.6, 185, 198, 210.4, 222.6, 235.4, 248, 260.4, 273, 286, 298, 310, 321.6]; nagels(g, (840, 955.6, 966.6, 978), b, 3.3, 4, 0); nagels(g, (853, 866, 878.4, 891, 904, 916.4, 929, 941.4), (163, 173.6, 185, 298, 310, 321.6), 3.3, 4, 0)
    r = [123.6, 141, 158, 175, 191.6, 208.6, 226, 242.8, 259.6, 276.6, 293, 310, 327.4]; nagels(g, (1000.6, 1016, 1031), r, 3.3, 4, 3); nagels(g, (848, 864.4, 881, 896.8, 912.6, 928.6, 944.8, 961.4, 978, 995, 1012, 1028), (344.6, 360.8, 377, 392.4), 3.3, 4, 3)


# ---- 6: een buitendeur met ijzeren vierpasroosters ----
def fig_6(g):
    x0, x1 = 97, 296; K = box(86, 375, 325, 757)
    def hout(g):
        V = [(117, 360, 276, 430.4), (117, 457.4, 276, 616)]; g.vlak((97, 375, 296, 640), 0, 12, N, [box(137, 375, 258, 415.6), (137.6, 478, 257.6, 596.6)]); LP = [(0, 0), (0, 2), (1, 2.6), (8.6, 2.6), (9.4, 1.6), (10, 1.6), *tor(10.2, 13.4, 1.4, 1.6), (13.8, .6), (15, .4), (16, 1.4), (17.6, 1.4), (18.2, .2), (20.4, -5), (20.4, -8)]
        knip_rand(g, box(117, 330, 276, 436), LP, 0, K, N, 2); knip_rand(g, box(*V[1]), LP, 0, None, N, 2)
        for q in ([(121.6, 375.4), (121.6, 431.6), (271.4, 431.6), (271.4, 375.4)], [(121.6, 461.8), (121.6, 611.6), (271.4, 611.6), (271.4, 461.8), (121.6, 461.8)]): [rij_(g, [a, b], 5.4, 2.3, 3.6, 2, 2.6, N, -.6) for a, b in zip(q, q[1:])]
        for q in ([(134.6, 376), (134.6, 418.6), (258.6, 418.6), (258.6, 376)], [(133.8, 474), (133.8, 599.8), (259.2, 599.8), (259.2, 474), (133.8, 474)]): [rij_(g, [a, b], 3.6, 1.3, 1.3, 1.4, 1.2) for a, b in zip(q, q[1:])]
        for x, y in ((107, 447), (287, 448), (106.6, 625), (286, 627)): rand_(g, box(x-9.4, y-9.4, x+9.4, y+9.4), [(0, 0), (0, 1.8), (1, 1.8), (1.4, .6), (2, 0)], 0); bloemknop(g, x, y, 7.6, 8, 0)
        R = [(0, 0), (1, 1.6), *tor(1.2, 4.6, 1.4, 1.8), (5, 1.4), (5.6, 3), (8, 3.6), (8.4, 5), (11, 5)]; g.lijst([(97, 727), (97, 375)], R, 0, 0, N, 12); g.lijst([(296, 375), (296, 727)], [(u*8/11, v) for u, v in R], 0, 0, N, 12)
        g.vlak((304, 375, 325, 727), 0, 12); [houtvoeg(g, (x, 375), (x, 727), .05, .7) for x in (308,)]; g.lijst([(325, 720), (311, 720), (311, 651), (325, 651)][::-1], [(0, 0), (0, 2), (1.4, 2), (2, 1), (5, .2)], 0, 0, N, 2)
        balk(g, 97, 296, [(0, 632.4), (2, 633), (2.6, 634.6), (1.4, 637), (1.4, 639.6), (4, 640), (4, 643), (6.4, 643.6), (6.4, 646.4), (3, 648), (0, 648.4)]); g.vlak((97, 640, 296, 727), 0, 12, N, [(95+3, 651, 293, 720)]); inzet(g, (98, 651, 293, 720), 0, [(0, 0), (0, 2), (1.2, 2.6), (2, 2), (4, .4), (5, -2), (5.4, -2)], -2, N, 12)
        for x in (113.6, 280): houtvoeg(g, (x, 457), (x, 616), .05, .6)
    van(HOUT)(hout)(g); g.vlak((131, 375, 264, 421.6), -12.2, 15, GLAS); g.vlak((131.6, 472, 263.6, 602.6), -12.2, 15, GLAS)
    for y in (396.6, 497.4, 537.2, 577): [vierpas(g, x, y, 9, 9.8, 1.7, 2.2) for x in (157.4, 197.4, 237.4)]; [blokje_ijzer(g, x, y, 1) for x in (177.4, 217.4)]
    for x in (157.4, 197.4, 237.4): [blokje_ijzer(g, x, y, 0) for y in (517.3, 557.1)]
    balk(g, 86, 206, [(0, 727.4), (7, 728), (7, 757), (0, 757)], N)


def blokje_ijzer(g, x, y, staand): plaatje(g, (x-(1.2 if staand else 2.6), y-(2.6 if staand else 1.2), x+(1.2 if staand else 2.6), y+(2.6 if staand else 1.2)), 4)


# ---- c en d: de achtkante spijker van voren en opzij ----
def spijker_d(g, c, y):
    """Een zware spijker met de punt omlaag: vierkante plaat, blok, holle hals, kraag en een achtkante kop."""
    f = lambda P: [[(a, y+b) for a, b in p] if isinstance(p, list) else (p[0], y+p[1]) for p in P]; vierkant_(g, c, 0, f([(23.4, 0), (23.4, 6), (19.6, 6.2), (19.6, 21), [(19, 21.2), (13, 25), (10.8, 30), (10.8, 33)], (10.8, 34)]), 0, STAAL)
    A = f([(16.4, 36), (17, 36.6), (17, 39.6), (16, 40.2), (16, 44), (15.4, 45)]); gedraaid(g, c, 0, f([(10.8, 33.6)])+A[:1]+A, None, 0, STAAL); achtkant(g, c, 0, [(y+44, 16.2, 6.7), (y+52, 12.4, 5.1), (y+64, .4, .2)], STAAL)


def fig_c(g):
    spijker_d(g, 755.4, 367); naar(g, ((1, 0, 0), (0, 0, 1), (0, -1, 0)), (755.4, 0, 367), (353.6, 0, 388), lambda h: spijker_d(h, 755.4, 367))


# ---- 7: een deur met verdiepte vakken en ruitvormige spijkers ----
@van(HOUT)
def fig_7(g):
    K = box(787, 420, 1032, 645); F1 = [(0, 0), (.6, 0), (1, 2), *tor(1.4, 6, 1.6, 3.4), (6.6, 1), (8, .6), (9, 1.6), (10.4, 1.2), (12, -1), (14, -3), (15, -4)]; F2 = [(0, -4), (0, -1.6), *tor(.6, 3.8, -2, 2), (4.6, -3), (6, -3.6), (7.6, -6), (8, -9), (9, -9)]
    p, q, r, s, t = box(847, 450.4, 1004, 610.4), box(700, 450.4, 836, 609.6), box(847, 619.6, 1003.6, 760), box(700, 619.6, 835.6, 760), box(1013, 421, 1031, 645); g.vlak(K, 0, 12, N, [a.intersection(K) for a in (p, q, r, s)]); g.lijst([(787, 440.6), (1013.4, 440.6), (1013.4, 645)], [(0, 0), (.6, 1.6), (3, 1.6), *tor(3.4, 7, 2, 2.2), (7.6, 2), (10, 2), (10.6, 3.4), (13, 3.4), (13.4, 4.6), (18, 4.6)], 0, 0, N, 12)
    for v in (p, q, r, s): knip_rand(g, v, F1, 0, K, N, 12); w = v.buffer(-14.9, join_style=2); a = w.buffer(-13, join_style=2); g.vlak(w.intersection(K), -4, 12, N, [a] if v in (p, q) else [])
    for v in (p, q):
        a = v.buffer(-27.9, join_style=2); knip_rand(g, a, F2, 0, K, N, 12); b = a.buffer(-8.9, join_style=2); g.vlak(b.intersection(K), -9, 12, N, [b.buffer(-4.6, join_style=2)]); x0, y0, x1, y1 = b.bounds; g.vlak(b.buffer(-4.6, join_style=2).intersection(K), -6, 12)
        for i in range(14): X = x0+2.4+(x1-x0-4.8)*i/13; [X > 789 and g.vlak((X-2, Y-2.1, X+2, Y+2.1), -6.4, 10) for Y in (y0+2.3, y1-2.3)]
        for i in range(1, 13): Y = y0+2.4+(y1-y0-4.8)*i/13; [X > 789 and g.vlak((X-2.1, Y-2, X+2.1, Y+2), -6.4, 10) for X in (x0+2.3, x1-2.3)]
    x, y = 924.6, 530.4; R = [Point(x+a*17, y+b*17.6) for a in (1, -1) for b in (1, -1)]; alles = unary_union([c.buffer(16.6, quad_segs=16) for c in R]+[ruit4(x, y, 27, 27)]+[Polygon([(x+33*a, y+33*b), (x+24*a-6*b, y+24*b+6*a), (x+24*a+6*b, y+24*b-6*a)]) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]); g.vlak(alles, -4, 8)
    for a, u in ((14.4, -2.6), (8.4, -2), (4.6, -.6)): g.vlak(unary_union([c.buffer(a, quad_segs=14) for c in R]), u, 6)
    [g.vlak(c.buffer(14.4, quad_segs=14).difference(c.buffer(12, quad_segs=14)), -1, 6) for c in R]; [bol(g, c.x, c.y, 3.2, 3.2, hoog=3, uit=-.6) for c in R]; M = ruit4(x, y, 27, 27); g.vlak(M, -.8, 6, N, [ruit4(x, y, 20, 20)]); rand_(g, ruit4(x, y, 27, 27), [(0, -.8), (.6, 1), (2.6, 1.6), (4.4, .6), (4.8, -1)], 0); inzet(g, ruit4(x, y, 20.4, 20.4), -.8, [(0, 0), (.4, 2), (2, 2), (3, 0), (4, -3)], -4, N, 6)
    for a in range(-1, 2):
        for b in range(-1, 2): X, Y = x+(a+b)*5.4*.9, y+(a-b)*5.4*.9; piramide(g, ruit4(X, Y, 4.4, 4.4), -4, 2.6 if (a or b) else 4)
    ruitnagels(g, op_lijn(803.7, 443.6, 1009.6, 445.8, 12), 4, 4, 0); ruitnagels(g, op_lijn(840.4, 463.6, 837.6, 632, 10), 4, 4, 0); ruitnagels(g, op_lijn(1009, 465.6, 1006, 635, 10), 4, 4, 0); ruitnagels(g, [(x, 613+.02*(x-800)) for x in (801, 819.6, 856, 874.6, 893.4, 912.6, 931.4, 950.4, 969.4, 988)], 4, 4, 0)
    ruitnagels(g, op_lijn(869.4, 473.4, 980, 474.6, 8), 3.7, 3.6, -4); ruitnagels(g, op_lijn(868, 585.4, 978, 586.2, 8), 3.7, 3.6, -4); ruitnagels(g, [(869, 489.6+15.9*i) for i in range(6)], 3.7, 3.6, -4); ruitnagels(g, [(979.4, 490.4+15.9*i) for i in range(6)], 3.7, 3.6, -4)
    ruitnagels(g, [(812-.2*i, 472+16.2*i) for i in range(8)], 3.7, 3.6, -4); ruitnagels(g, [(796, 471.6), (795, 585)], 3.7, 3.6, -4); ruitnagels(g, [(866+15.8*i, 640.4) for i in range(8)]+[(794.6, 640), (810, 640.6)], 3.6, 3.4, -4)


@van(KOPS)
def doorsnede_e(g):
    b = lambda x, y, r, a0, a1: [(x+r*math.cos(math.radians(a0+(a1-a0)*i/12)), y+r*math.sin(math.radians(a0+(a1-a0)*i/12))) for i in range(13)]
    p = [(799, 649.6), (799, 670), (860, 670), (862, 674), (864.6, 675), *b(870, 675.6, 6.2, 160, 20), (878, 674), *vloei([(878, 674), (882, 667.6), (888, 665)], 4)[1:], (892, 660.6), *vloei([(892, 660.6), (896.4, 656), (898.4, 650.4)], 4)[1:], (917, 650.4), (917, 658), *vloei([(917, 658), (921, 665), (928, 666.6), (936, 668)], 4)[1:], (936.4, 673.6), *b(942, 676.4, 5.8, 165, 15), (949, 674), (970.6, 674), *b(978.6, 676.4, 6, 170, 30), *vloei([(984.4, 681), (992, 679.4), (997, 685.6)], 4), (999, 690), *b(1005.6, 691, 6, 165, 15), (1013, 687), (1018, 684), (1036, 684), *vloei([(1036, 684), (1040, 689), (1044, 697)], 4)[1:], (1044, 649.6)]; g.vlak(p, 0, 18, N); g.vlak([(799.6, 670), (850, 670), *vloei([(850, 670), (848.6, 675.4), (842, 677.6)], 4)[1:], (799.6, 678)], -1, 17)
    for x, y in ((960, 674), (1027, 684)): naar(g, OMLAAG, (x, 0, 500), (x, -9, y), lambda h, x=x: ruitnagels(h, [(x, 500)], 9, 10.4, 0))


# ---- 8: gekruiste planken met verdiepte ruiten ----
@van(HOUT)
def fig_8(g):
    K = box(840, 700, 1027, 936); A, B, C, D, E_ = (838, 752), (932, 845), (836, 937), (1025, 755), (1023, 940); lat_ = unary_union([LineString([(p[0]-400*a, p[1]-395*b*a), (p[0]+400*a, p[1]+395*b*a)]).buffer(13.4, cap_style=2) for p, a, b in ((B, 1, 1), (B, 1, -1), ((1025, 755), 1, 1), ((838, 752), 1, -1), (E_, 1, -1), (C, 1, 1))])
    V = box(840, 560, 1140, 936).difference(lat_); V = [d for d in delen(V) if d.area > 300 and d.intersection(K).area > 60]; g.vlak((816, 700, 1027, 962), 0, 12, N, [d.buffer(-.02) for d in V]); balk(g, 816, 1027, [(0, 961), (4, 962), (4, 970), (0, 970.4)])
    F = [(0, 0), (.6, 0), (1, 1.8), (3, 1.8), (3.4, .4), *tor(3.6, 7.4, .2, 2), (8, -1), (9.6, -1.4), (11, -3), (14, -6), (16, -6.4), (17, -5.4), (18.4, -5.4), (19, -8), (20, -8)]
    for d in V:
        d = d.simplify(.3); klein = d.intersection(K).area < 1500; g.vlak(d.intersection(K), -8, 12)
        if klein: [g.vlak(d.buffer(-a, join_style=2, mitre_limit=8).difference(d.buffer(-e, join_style=2, mitre_limit=8)).intersection(K), u, 9) for a, e, u in ((0, 3.2, 1.8), (3.2, 7.4, 1), (7.4, 11, -2), (11, 15, -5))]
        else: knip_rand(g, d, F if d.within(K) else [(a*.8, u) for a, u in F], 0, K, N, 12)
    x, y = 932.6, 752

    def roos(k):
        for i in range(16):
            a = 2*math.pi*i/16; l = 40/(abs(math.cos(a))+abs(math.sin(a))); f = lambda r, w: (x+r*math.sin(a)+w*math.cos(a), y-r*math.cos(a)+w*math.sin(a)); e = [(7, 1), (l*.4, l*.1), (l*.7, l*.17), (l*.88, l*.12), (l, 0)]; k.vorm(Polygon([f(r, -w) for r, w in e]+[f(r, w) for r, w in e[::-1][1:]]), 4.6, 3, 1); k.groef([f(7, 0), f(l*.9, 0)], 1.5, 2.2, 1)
        k.bol(x, y, 7, 7, 6); [k.bol(x+4.6*math.sin(b), y-4.6*math.cos(b), 1.7, 1.7, 5.4) for b in (2*math.pi*i/8 for i in range(8))]
    veld(g, (x-42, y-42, x+42, y+42), -8, roos, .6)

    def waaier5(k, c, d, r):
        for t in (-2, -1, 0, 1, 2): a = math.radians(d+t*42); k.blad([(c[0]+1*math.sin(a), c[1]-1*math.cos(a)), (c[0]+r*(1.2-.14*abs(t))*math.sin(a), c[1]-r*(1.2-.14*abs(t))*math.cos(a))], r*.62, 4.4, 1, 1.4, .62)
        k.bol(*c, r*.26, r*.26, 5.6)
    veld(g, (854, 818, 896, 872), -8, lambda k: (waaier5(k, (864, 845), 90, 13), [k.blad(vloei([(862, 845+t*6), (863, 845+t*14), (860, 845+t*24)], 5), 5.4, 3.6, .8, 1, .5, .3, 2) for t in (1, -1)]), .45)
    veld(g, (893, 884, 970, 919), -8, lambda k: (waaier5(k, (931, 912), 0, 13), [k.blad(vloei([(931+t*6, 914), (931+t*15, 911), (931+t*27, 915)], 5), 5.4, 3.6, .8, 1, .5, .3, 2) for t in (1, -1)]), .45)

    def anker_(k):
        k.streng([(1024+11*math.cos(a), 845-11*math.sin(a)) for a in (math.radians(v) for v in range(96, 265, 8))], 2.2, 3.6, .8); [k.bol(1026-5*math.cos(a), 845-5*math.sin(a), 2.4, 2.4, 3.6) for a in (math.radians(v) for v in (-75, -25, 25, 75))]
        for t in (1, -1):
            f = lambda P: [(x, 845+t*y) for x, y in P]; k.streng(f(vloei([(1022, 13), (1018, 17), (1011, 18), (1005, 13), (1003, 6)], 5)), 2.2, 3.6, .8)
            for x, y, w, n in ((1012, 27, 7, 6), (996, 10, 5.4, 5)): k.streng([(x+w*math.cos(a), 845+t*y+w*math.sin(a)) for a in (2*math.pi*i/20 for i in range(21))], 1.9, 3.4, .8); [k.bol(x+w*.42*math.cos(a), 845+t*y+w*.42*math.sin(a), w*.26, w*.26, 3) for a in (2*math.pi*i/n for i in range(n))]
            k.streng(f(vloei([(1019, 30), (1023, 36), (1019, 43), (1014, 40)], 5)), 2.2, 3.4, .8, 1.4); [k.blad(f([(1003, 20), (1003+9*math.cos(a), 20+9*math.sin(a))]), 3.6, 3.2, .7, .8) for a in (math.radians(v) for v in (60, 100, 140, 180))]; k.blad(f(vloei([(991, 4), (986, 6), (981, 1)], 5)), 4, 3.4, .8, .9)
        k.blad([(990, 845), (976, 845)], 4.6, 3.8, .8, 1); k.beperk(box(970, 790, 1026.8, 900))
    veld(g, (972, 796, 1027, 894), -8, anker_, .4)
    for x, y in (A, B, C): piramide(g, (x-6, y-6, x+6, y+6), 0, 4.4, STAAL)
    for x, y in (D, E_): piramide(g, (x-6, y-6, 1027, y+6), 0, 4.4, STAAL)
    nagels(g, (828, 850), (739.4, 763), 2.7, 3, 0); nagels(g, (920, 944), (832, 856), 2.7, 3, 0); nagels(g, (825, 848), (923.6, 946), 2.7, 3, 0); nagels(g, (1013.6,), (741, 765, 927, 949), 2.7, 3, 0)
    for p, q in ((A, B), (D, B), (B, C), (B, E_)):
        l = math.dist(p, q); u = ((q[0]-p[0])/l, (q[1]-p[1])/l); n = (-u[1], u[0])
        for o in (-4.4, 4.4): houtvoeg(g, (p[0]+u[0]*20+n[0]*o, p[1]+u[1]*20+n[1]*o), (q[0]-u[0]*20+n[0]*o, q[1]-u[1]*20+n[1]*o), .05, .6)
    houtvoeg(g, (840, 700), (840, 962), .05, .7); houtvoeg(g, (816, 937), (1027, 937), .05, .7)


# ---- f, g, h en i: sierspijkers en een ijzeren kruis ----
def fig_f(g):
    def kop4(h):
        plaatje(h, (-6, 794, 6, 806), 66, -31)
        for a in (45, 135, 225, 315):
            t = math.radians(a); f = lambda l, w: (l*math.sin(t)+w*math.cos(t), 800-l*math.cos(t)+w*math.sin(t)); e = [(1, 0), (7, 5), (13, 9.4), (20, 11.4), (26, 9.6), (30.4, 5), (31.6, 0)]; o = vloei([f(l, -w) for l, w in e]+[f(l, w) for l, w in e[::-1][1:]], 4); steel(h, o, 3, 3, 3, 1.2, STAAL); h.vlak(o, 1.6, 2, STAAL); bol(h, *f(15, 0), 3.4, 9, None, a, 4, 1.6, 0, STAAL)
        bol(h, 0, 800, 5, 5, hoog=8, uit=1, mat=STAAL)
    naar(g, OPZIJ(38), (0, 0, 800), (91, 18, 807), kop4)


def fig_g(g):
    for p, q in (((181, 744), (225, 822)), ((194, 742), (151, 820)), ((149.6, 790), (190, 858)), ((225, 789), (189, 858))): balkje(g, p, q, 2.4, 2.4, 1.2)

    def meloen(h):
        k = Klei((-26, 774, 26, 826), .55); a = np.arctan2(k.Y-800, k.X); R = 24.6*(.84+.16*np.abs(np.sin(5*a))**.55); q = np.hypot(k.X, k.Y-800)/R; k.op(np.where(q < 1, 23*np.sqrt(np.clip(1-q*q, 0, 1))+1, 0)); k.klaar(h, 0, STAAL, .3, None, 1, 40)
    naar(g, OPZIJ(-34), (0, 0, 800), (188, 5, 807), meloen)


def fig_h(g):
    c = 279; gedraaid(g, c, 0, [[(.2, 729.4), (5, 731.6), (11, 738), (15, 746), (16, 750)], (16.4, 750.4), (16.4, 751.6), (15, 752)], None, 0, STAAL); gedraaid(g, c, 0, [(46, 752), (46, 754.8), (0.2, 754.8)], None, 0, STAAL); [obelisk(g, c+s*3, 0, .3, 761, 1.6, 754.6, STAAL, .3) for s in (1, -1)]
    y = 808.4; V = Point(c, y).buffer(46, quad_segs=24); ker = []
    for i in range(8):
        a = math.radians(45*i+22.5); f = lambda l, w: (c+l*math.sin(a)+w*math.cos(a), y-l*math.cos(a)+w*math.sin(a)); ker.append(Polygon([f(50, -9), f(37.6, -.8), f(37.6, .8), f(50, 9)]))
        b = math.radians(45*i); ker += [Point(c+36*math.sin(b), y-36*math.cos(b)).buffer(6.4, quad_segs=10), Polygon([(c+(29+l)*math.sin(a)+w*math.cos(a), y-(29+l)*math.cos(a)+w*math.sin(a)) for l, w in ((-2.4, 0), (2, -2.6), (2, 2.6))])]
    plaatje(g, V.difference(unary_union(ker)), 3, 1.5); schijf(g, c, y, [(15.4, 3), (15.2, 5), *[(15*math.cos(t), 5+21*math.sin(t)**.9) for t in (math.pi*i/28 for i in range(1, 14))], (0, 26)], 0, STAAL)


def fig_i(g):
    c, y = 143, 1438; h = vloei([(0, -32), (2.6, -27), (10, -21.4)], 4)+vloei([(10, -21.4), (11.4, -14), (14, -11.4), (21.4, -10)], 5)+vloei([(21.4, -10), (27, -2.6), (32, 0)], 4); kw = lambda a, b: [(a*p, b*q) for p, q in h]; O = kw(1, 1)+kw(1, -1)[::-1]+kw(-1, -1)+kw(-1, 1)[::-1]; p = Polygon([(c+a, y+b) for a, b in O]).buffer(0)
    g.vlak(p, 2.4, 0, STAAL); treden_(g, p, [(1.6, 3.4)], STAAL, 3)
    for a in range(4): t = math.pi/2*a; bol(g, c+23*math.sin(t), y-23*math.cos(t), 4.4, 7.6, None, math.degrees(t), 5.6, 2.4, .5, STAAL)
    f = lambda r, a: (c+r*math.sin(math.radians(a)), y-r*math.cos(math.radians(a)))
    for i in range(4):
        for s in (1, -1): q = [(c, y), f(18, 90*i), f(6.4, 90*i+s*45)]; vlakje(g, q, (13, 2.4, 2.4), STAAL)
    V = [(286.4, 1395), (297, 1395), (297, 1435), (305, 1435), (305, 1443), (297, 1443), (297, 1485), (286.4, 1485)]; g.vlak([v for v in V], 0, 16, KOPS, [(280, 1435, 310, 1443)]); g.vlak((284, 1435.2, 305, 1442.8), -4, 12, STAAL)
    g.vlak([(286.4, 1406), (284, 1406), (283.6, 1409), (278, 1412), (275, 1416), (278, 1420), (283.6, 1423), (283.6, 1428), (268, 1439), (283.6, 1450), (283.6, 1455), (278, 1458), (275, 1462), (278, 1466), (283.6, 1469), (284, 1472), (286.4, 1472)], -4, 12, STAAL)


def vlakje(g, P, U, mat=N):
    """Een schuin driehoekig facet: P = drie punten, U = hun uitsprong; de achterkant ligt op het laagste punt."""
    viervlak(g, [*[(x, -u, g.H-y) for (x, y), u in zip(P, U)], (sum(x for x, _ in P)/3, -min(U)+1.6, g.H-sum(y for _, y in P)/3)], mat)


def waaierwerk(g, naam, vak, M, d, u, **k):
    """Het smeedwerk van een bovenlicht, nagetrokken uit de plaat en afgesneden op het vlak M."""
    for q in lijnwerk(P_, naam, vak, **{'niveau': .3, 'dik': 0., 'klein': 1.2, **k}):
        for e in delen(q.intersection(M)): e.area > .8 and glad(g, lambda e=e: plaatje(g, e, d, u))


def ruwblok(g, V, vak, uit, hoog, zaad=3, rand=3.2):
    """Een bossageblok: een gefrijnde rand om een ruw gehakt hart."""
    P = Polygon(V); g.vlak(P, uit, 10); bossage(g, [P.buffer(-rand, join_style=2)], vak, uit, hoog, 1.7, 1.4, zaad)


def kaderdeur(g, x0, x1, y0, y1, L, uit, zak=4):
    """Een lijst langs drie zijden van een deurvak: links, boven en rechts naar binnen toe."""
    g.lijst([(x1, y1), (x1, y0), (x0, y0), (x0, y1)], L, uit, 0, N, zak)


def fig_9(g):
    c, Y, X = 555, 546, 554.6; boog = lambda r, a0=180, a1=90, s=3: cirkelboog(c, Y, r, a0, a1, stap=s); kwart = lambda r: Polygon([(c, Y), *boog(r)]); O = box(300, 349.6, X, Y)
    g.vlak(kwart(215.4).intersection(O).difference(kwart(169)), 0, 16); g.vlak(kwart(169.4).intersection(O).difference(kwart(156)), -6, 16)
    g.lijst(boog(169), [(0, -6), (0, -2), (1.4, -1), (3.6, -.6), (3.8, .8), (5, 1.4), (6.4, 1.6), (6.6, .4), (7.4, .4), (7.4, -1)], 0, 0, N, 4)
    ruwblok(g, [(387, 409), (358, 456), (403, 477), (426, 440)], (352, 402, 432, 482), 5, 5, 3)
    B = Polygon([(461, 351), (483, 395), (523, 383), (517.6, 351)]); K = Polygon([(526.4, 351), (529, 380.4), (X, 378.4), (X, 351)])
    for V, W, z in ((B, [(475, 351), (486.6, 387), (515.4, 378), (509, 351)], 5), (K, [(531, 351), (533, 373), (X, 371), (X, 351)], 7)):
        W = Polygon(W); g.vlak(V.difference(W), 5, 10); R = [(q.buffer(-a), u) for q in (W,) for a, u in ((0, 3.4), (1.6, 2))]
        for (v, u), (w, _) in zip(R, [*R[1:], (None, 0)]): g.vlak(v, u, 9)
        bossage(g, [W.buffer(-2.6, join_style=2).intersection(box(300, 353, X, 500))], (468, 350, 560, 392), 2, 4, 1.6, 1.4, z)
    # de dagkant met de blokken en het basement
    g.vlak((340, 546, 379, 799), 0, 16); g.vlak((385, 546, 399, 994), -6, 16); g.vlak((340, 798, 386, 994), -2, 16); g.lijst([(379, 799), (379, 546)][::-1], [(0, 0), (.6, .8), (2, .8), (2.2, -.6), (4, -1.4), (6.4, -3), (6.6, -5), (7, -6)], 0, 0, N, 8)
    for y0, y1, z in ((548.4, 595.4, 11), (674.6, 723.6, 13)):
        for a, u in ((0, 4), (1.8, 5), (3.6, 6)): g.vlak((340, y0+a*.4, 393.4-a, y1-a*.4), u, 14)
        bossage(g, [box(341, y0+3.4, 387.4, y1-3.4)], (339, y0, 390, y1), 6, 5, 1.7, 1.4, z)
    v = [(-14, 799.4), (3, 799.4), (3, 800.4), (12.4, 802), (12.4, 819), (9, 819.6), *vloei([(9, 820), (4.4, 824), (3, 830.6)], 5), (-1, 831), (-1, 834.6), (6, 835), (6, 893), (3, 893.4), (3, 895.4), *tor(895.6, 898.6, 3, 1.4, 6), (4, 899), (4, 903), *vloei([(4, 903), (8, 907), (13, 914.4)], 5), (15, 914.6), (15, 917.6), *tor(918, 926.4, 15, 9, 14), (17, 926.8), (17, 930), (24.4, 930.4), (24.4, 993.6), (-14, 993.6)]
    v = [(b, a) if a > 700 else (a, b) for a, b in v]; omtrek(g, 340, 379, 0, 26, [(max(u, -4), y) for u, y in v if y > 799 and u > -9], 0, 1); bossage(g, [box(341, 836, 384.6, 892.6)], (339, 834, 388, 894), 6, 5, 1.7, 1.4, 17)


@van(HOUT)
def fig_9_deur(g):
    c, Y, X = 555, 546, 554.6; M = Polygon([(c, Y+.6), *cirkelboog(c, Y, 153.6, 180, 90, stap=2)]).intersection(box(300, 300, X, 600)); g.lijst(cirkelboog(c, Y, 153, 180, 90, stap=2), [(0, -14), (.8, -10), (2.6, -10), (3.4, -12)], 0, 0, STAAL, 18)
    waaierwerk(g, 'waaier 9', (400, 391, 555.4, 546.6), M, 2.2, -13, niveau=.27)
    for x, y in ((440.6, 534.4), (446.4, 507.4), (456, 486.6), (474, 464.6), (491.4, 450.6), (515.8, 438), (538.4, 432.6)): bol(g, x, y, 1.8, 1.8, None, 0, 2, -11.8, .5, STAAL)
    g.vlak(M, -17.6, 19.6, GLAS)
    # het kalf
    for P in ([(-22, 546), (-9, 546), (-8.4, 547), (-8.4, 550), (-10, 551), (-10, 552.4), (-6, 553), (-6, 557.4), (-8, 557.8), (-8, 562.8), (-10, 563.4), (-10, 565), (-22, 565)], [(-22, 585), (-10, 585), (-10, 587), (-8, 587.6), (-7.4, 589), (-9, 590.4), (-9, 592), (-7.4, 592.6), (-8, 594), (-12, 596.4), (-22, 596.4)]): balk(g, 399, X, P, N)
    parels(g, [(400, 560.3), (X, 560.3)], 5.6, 1.7, -7.6, .55); g.vlak((399, 565, X, 585), -10, 20, N, [(407, 566, 535.4, 584.4)]); g.vlak((406, 565, 536, 585), -14.6, 20)
    for i in range(7): x = 415.6+18.6*i; kring(g, x, 575.4, 8, [(0, -4), (.6, -1.4), (1.6, -1.4), (2, -4)], -10); bloemknop(g, x, 575.4, 6.2, 12, -14.4)
    for i in range(8): [nop(g, 406.3+18.6*i+(3 if not i else -1.6 if i == 7 else 0), y, 1.3, -14.4, N) for y in (568.6, 582.2)]
    g.vlak((541.6, 565.4, X, 584.6), -7, 12); kopvlakken(g, (543.6, 567.4, X+9, 583), (X-1, 575.2), (X, 575.2), -7, 5, (540, 560, X, 590))
    g.kroon(541, X, 596.4, [(0, 0), (4, 1.4), (4, 2.6), (8.4, 2.6)], -8, 588, 14, N, 0, 1, 0)
    # de makelaar: een blad als console en een roedenbundel met linten
    g.vlak((541, 596, X, 929), -14, 20); g.vlak([(542, 596.4), (X, 596.4), (X, 656), (547, 656), (545.6, 640), (544, 616)], -10.8, 15)
    veld(g, (541.6, 596.4, X, 657), -10.8, lambda k: (k.vorm(Polygon([(542, 596.4), (554.6, 596.4), (554.6, 656), (547, 656), (545.4, 640), (543.4, 616)]), 1.6, 1.4, .6), [k.blad(vloei([(550.6, 650-17*i), (549.6, 641-17*i), (547+(i == 0), 632-17*i)], 5), 7.6, 6-.2*i, 1.4, 1.2, .5, .36, 3) for i in range(3)], k.streng([(551, 598), (551, 654)], 2.6, 6, 1.2, .7)), .45)
    for i in range(3): x = 546.4+2.6*i; gedraaid(g, x, -13.4, [(1.5, 656), (1.5, 927)], None, 0, N)
    for y in (680, 728, 778, 830, 880):
        for s in (1, -1): lint(g, vloei([(544.6, y-s*7), (549, y-s*1.6), (X-.6, y+s*5)], 6), 1.7, -11.2, 1.1)
    balk(g, 540, X, [(-22, 926), (-9, 926), (-8, 928), (-8, 931), (-10, 932), (-10, 935), (-6, 936.6), (-6, 942), (-22, 942)], N)


@van(HOUT)
def fig_9_vleugel(g):
    c = 470.6; onder = lambda x0, x1, y0, y1, k: Polygon([(x0, y0), (x1, y0), *[(x1+(x0-x1)*i/16, k+(y1-k)*((i-8)/8)**2) for i in range(17)]])
    V, W = onder(410.4, 531, 609.6, 713, 692), Polygon([(408.4, 936), (408.4, 733.6), *[(408.4+122*i/20, 706.4+27.2*((i-10)/10)**2) for i in range(1, 20)], (530.4, 733.6), (530.4, 936)])
    g.vlak((399, 596, 541.4, 942), -14, 22, N, [V, W]); L = [(0, 0), (.6, .9), (1.8, .9), (2.2, -1.4), (4.6, -2.2), (5.4, -1.2), (6.6, -1.2), (7, -3.4), (10.4, -4.4), (11, -3.2), (12.2, -3.2), (12.8, -6), (15.4, -6.6)]; treden_(g, V, [(.6, -13.4), (1.8, -13), (3.2, -15.4), (4.8, -16), (6.8, -15.2), (8.6, -17.6), (10.6, -18.4), (12.4, -17.2), (13.8, -19.6), (15.4, -20.4)], N, 6); g.vlak(V.buffer(-14, join_style=2), -20.6, 23)
    q = lambda d: onder(434+d, 507-d, 634+d, 673-d, 666-d).difference(unary_union([Point(x, y).buffer(5.4+d*.6, quad_segs=10) for x in (434, 507) for y in (634, 673.6)])); g.vlak(q(0), -19, 21); treden_(g, q(0), [(1.4, -17.8), (1.6, -16.8)], N, 2); g.vlak(q(3), -17.4, 20)
    # de omlijsting met het boogfronton
    w = [(530.4, 930), (530.4, 733.6), *[(408.4+122*i/20, 706.4+27.2*((i-10)/10)**2) for i in range(19, 0, -1)], (408.4, 733.6), (408.4, 930)]; g.lijst(w, [(0, 0), (.6, 1.6), (3.4, 1.8), (4, .4), (4.6, .4), (5.4, -1.4), (8.6, -1.8), (9.4, -.4), (11, -.4), (11.6, -2.2), (14.6, -3.4), (15.2, -4.4), (17.6, -4.8)], -14, 0, N, 10)
    rij_(g, [(412+117.2*i/40, 714+25.4*((i-20)/20)**2) for i in range(2, 39)], 3.1, 1.15, 1.9, 1.5, -15.8); g.vlak(W.buffer(-14, join_style=2).union(box(424, 740, 515, 936)), -20, 23, N, [(437, 786, 505, 931)])
    balk(g, 417.6, 521.4, [(-22, 735.4), (-12.6, 735.4), (-12.6, 737), (-14.4, 737.4), (-14.4, 742), (-12, 742.4), (-11, 743), (-11, 746.6), (-14, 747.4), (-22, 747.4)], N); parels(g, [(418, 739.7), (521, 739.7)], 3, 1.6, -14, .7)
    for x0, x1 in ((420.6, 446), (491.6, 519.6)):
        omtrek(g, x0+4, x1-4, 14, 22, [(3.4, 747.2), (3.4, 750), [(3, 750.4), (1.4, 752), (.6, 754.6)], (.6, 755)], 1, 1); m = (x0+x1)/2; g.vlak((x0+1.6, 755, x1-1.6, 771.6), -18, 22)
        veld(g, (x0+1, 754.6, x1-1, 772), -18, lambda k, m=m: [acanthus(k, m+s*5.8, 772, 756, 11.4, 2.4, 3) for s in (1, -1)], .45)
    g.vlak((446, 755, 491.6, 771.6), -18, 22); rand_(g, (446, 755.4, 492, 770.4), [(0, 0), (1, .8), (1.8, .8), (2.4, -.4), (2.4, -1)], -18, 1, N, 2); kopvlakken(g, (448.6, 757.6, 489.6, 768.2), (454, 762.9), (484, 762.9), -18, 3)
    R = [(0, 0), (.6, 1.4), (4, 1.6), (4.6, .2), (5.4, .2), (6, -1), (8, -1.6), (8.6, -.4), (11.4, -.8), (12, -2.4), (14.8, -3)]; kaderdeur(g, 422.6, 519.4, 772, 931, R, -17, 5); g.vlak((437, 786, 505, 931), -21, 24, N, [(438.4, 789.6, 500.6, 805.6), (438, 812, 500.6, 902.6), (438, 911, 500.6, 925)])
    for y0, y1 in ((789.6, 805.6), (911, 925)): rand_(g, (438.2, y0, 500.6, y1), [(0, 0), (.8, .8), (1.8, .8), (2.6, -1.6)], -21, 1, N, 4); g.vlak((438, y0, 501, y1), -22.4, 25)
    rand_(g, (438, 812, 500.6, 902.6), [(0, 0), (.8, 1), (1.8, 1), (2.4, -.8)], -21, 1, N, 4); g.vlak((438, 812, 501, 903), -23, 27, N, [(449, 823, 489.4, 890.4)]); g.vlak((448, 822, 490, 891), -27, 30)
    for y0, y1 in ((815, 821), (893, 899)): [g.vlak(box(x-.55, y0, x+.55, y1).buffer(.2), -22, 25) for x in (449.6+1.94*i for i in range(21))]
    for x0, x1 in ((441, 447), (491.4, 497.4)):
        [g.vlak(box(x0, y-.55, x1, y+.55).buffer(.2), -22, 25) for y in (824+1.95*i for i in range(35))]
        for y in (817.8, 896): rand_(g, (x0-.6, y-3.6, x1+.6, y+3.6), [(0, 0), (.5, 1.6), (1.2, 1.6), (1.4, .4)], -23, 1, N, 2); bol(g, (x0+x1)/2, y, 2, 2, None, 0, 2.6, -23)
    # de cartouche: banden met schelpen boven en onder en een gat in elke hoekoor
    m = 469.2; schijf_ = lambda y, r: Point(m, y).buffer(r, quad_segs=14); hart = box(456.6, 838, 481.8, 877.4); P = unary_union([schijf_(838.6, 15.6), schijf_(877, 15.6), box(454, 830, 484.4, 885.6), box(449.4, 829.4, 489, 835), box(449.4, 880.6, 489, 886.2)]).intersection(box(449.2, 822.8, 489.2, 890.6)); G = unary_union([schijf_(838.6, 11), schijf_(877, 11), hart]); oren_ = unary_union([box(x-3.2, y-3.2, x+3.2, y+3.2) for x in (456.8, 481.6) for y in (842, 873.6)])
    g.vlak(P.difference(G), -24, 28); g.vlak(oren_.difference(unary_union([Point(x, y).buffer(1.5) for x in (456.8, 481.6) for y in (842, 873.6)])), -22.6, 28); g.vlak(oren_.buffer(-.4), -25.4, 28)
    for y, s in ((838.6, 1), (877, -1)): [g.vlak([(m, y), (m+10.6*math.cos(a-.15), y-s*10.6*math.sin(a-.15)), (m+11*math.cos(a), y-s*11*math.sin(a)), (m+10.6*math.cos(a+.15), y-s*10.6*math.sin(a+.15))], -25.4+(i % 2)*.8, 28) for i, a in enumerate(math.pi*(j+.5)/9 for j in range(9))]
    for y in (838.6, 877): bol(g, m, y, 2.6, 2.6, None, 0, 2.4, -25)
    # dorpel en plinten
    for x0, x1, u in ((404, 429.4, -8), (429.4, 508.4, -12), (508.4, 533.6, -8), (533.6, 554.6, -10)): balk(g, x0, x1, [(-22, 929), (u-4, 929), (u-2.6, 931), (u-2.6, 934), (u, 936.4), (u, 942), (u-1, 943), (u-1, 993.6), (-22, 993.6)], N)


def fig_10(g):
    c, Y = 555, 517.5; boog = lambda r, s=3: cirkelboog(c, Y, r, 60, 0, stap=s)
    g.vlak([*boog(198), (753, 523), (722, 523), *boog(167)[::-1]], 0, 16); g.lijst([*boog(167), (722, 523)], [(0, -10), (0, -.4), (.8, 1), (16.6, 1), (17.4, 2.4), (19, 2.6), (19.8, 3.6), (28, 3.6), (28.8, 5), (31, 5)], 0, 0, N, 4)
    # imposten en dagkant
    g.vlak((716.6, 523, 754, 995), 0, 16); omtrek(g, 720, 754, 2, 14, [(2, 523), (2, 527), (0, 527.6), (0, 531.4), (1, 532), [(1, 532.4), (2, 537), (6, 541)], (6, 542.4), (4.4, 543), (4.4, 544.6), (0, 545)], 1, 0); omtrek(g, 717, 754, 0, 14, [(1.4, 556), (1.4, 557.6), (3, 558), (3, 560.6), (0, 561)], 1, 0)
    # het profiel van de geblokte pijler ernaast
    P = [(0, 449), (0, 482), [(0, 482), (-6, 485), (-9.4, 490), (-7.4, 496), (-3, 500)], (0, 501), (0, 532), [(0, 532), (-3, 533.4), (-9, 540), (-7, 545), (-3, 549)], (0, 552), (0, 583), [(0, 583), (-4, 587), (-9, 593), (-7, 598), (-3, 602)], (0, 603), (1, 632), [(1, 632), (-3, 635), (-8, 641), (-6, 647), (0, 651)], (1, 655), (1, 684), [(1, 684), (-4, 688), (-6, 693)], (5, 697), (5, 710), [(5, 710), (1, 718), (-5, 721), (2, 729)], (4, 731), [(6, 733), (9, 742), (8, 752), (3, 763)], [(3, 763), (-2, 767), (-5, 771)], (-6, 773), (-6, 777), [(-6, 777), (0, 783), (3, 787)], (4, 788), (4, 804), (11, 804), [(11, 804), (12, 811), (17, 816)], (17, 819), [(22, 819.4), (26, 822), (27.4, 826), (25, 830), (22, 832)], (17, 832), (17, 836), [(24, 837), (27, 846), (29, 858), (27, 878), (28, 890), (30, 905), (26, 918)], (22, 922), (22, 929), [(22, 929), (26, 932), (27, 934)], (27, 994)]
    g.vlak((746, 449.4, 775, 994), -2, 16); omtrek(g, 754, 775, -10, 40, P, 1, 0); bossage(g, [box(747.4, 733, 774, 762)], (744, 730, 776, 766), 17, 5, 1.7, 1.2, 5); bossage(g, [box(728.6, 838, 774, 920)], (726, 836, 776, 922), 37, 5, 1.7, 1.2, 8)
    g.vlak((710, 929, 728, 995), 6, 16); gedraaid(g, 729, 22, [[(.2, 943), (14, 945), (24, 950), (31, 957), (36, 966), (39, 978), (40, 990)], (40, 995)])
    g.vlak((555, 994.6, 740, 999), 24, 16); g.vlak((399, 993.6, 555, 999), 24, 16)


@van(HOUT)
def fig_10_deur(g):
    c, Y, x0, x1 = 555, 517.5, 555, 716.6; boog = lambda r, s=3: cirkelboog(c, Y, r, 90, 0, stap=s); R = Polygon([(c, 517.5), *boog(167)]); G = Polygon([(c, 511), (711, 511), *boog(156)[::-1][3:]]).intersection(box(c, 300, 800, 511))
    g.vlak(R.difference(G), -8, 14); g.lijst([(c, 511.4), (710.6, 511.4), *boog(156, 2)[::-1][3:]], [(0, -4), (.8, 1.4), (3, 1.6), (4.8, .4), (5.6, 2.4), (6.6, 2.6), (7.2, 0)], -8, 0, N, 8)
    G.area > 9 and g.vlak(G, -13, 14.6, GLAS)
    # het kalf met drie versierde leden
    balk(g, x0, 709, [(-22, 518), (-5, 518), (-4, 519.4), (-4, 522.4), (-7, 523.4), (-7, 531), (-5, 532), (-22, 532)], N); balk(g, x0, 713, [(-22, 532), (-4.6, 532), *[(-4.6+3.6*math.sin(t), 532.4+8.6*(1-math.cos(t))) for t in (math.pi/2*i/8 for i in range(9))], (-2, 541.6), (-2, 544), (-22, 544)], N); balk(g, x0, x1, [(-22, 544), (-7, 544), (-7, 556), (-5.6, 556.6), (-5, 559), (-5.6, 560.6), (-8, 561), (-22, 561)], N)
    eieren(g, [x0+3+5.9*i for i in range(26)], 523.6, 531.4, 5.9, -7, 2.4); veld(g, (x0, 532, 712, 541), 0, lambda k: k.streng([(x0+a, 536.6+2.8*math.sin(a*.95)) for a in (i*.8 for i in range(196))], 1.9, 2.6, .8), .45, .35, [(-4.8, 532), (-3.6, 535), (-2.2, 538.6), (-1.2, 541)]); parels(g, [(x0, 542.8), (713, 542.8)], 5, 1.3, -1.8, .55)
    # het bovenpaneel met de rand van eieren
    S = [(702.6, 657), (702.6, 580), (571.6, 580), (571.6, 657)]; g.vlak((x0, 560.6, x1, 995), -8, 20, N, [(571.6, 580, 702.6, 709.4), (569, 712, 703, 926)]); g.vlak((700, 518, 723, 562), -9, 14); g.lijst(S, [(0, 0), (.6, 1.4), (1.6, 1.4), (2, -2.4), (6.4, -2.4), (6.8, .2), (8.4, .2), (8.8, -3)], -8, 0, N, 8); g.vlak((571, 580, 703.4, 700), -12, 21)
    rij_(g, [(576, 584.2), (698.6, 584.2)], 7.4, 2.3, 2.1, 2.6, -10.6); [rij_(g, [(x, 590), (x, 650)], 7.4, 2.3, 2.1, 2.6, -10.6) for x in (575.8, 698.4)]
    F = lambda d: Polygon([(584+d, 700), (584+d, 602+d), (592+d, 602+d), (592+d, 594+d), (683-d, 594+d), (683-d, 602+d), (691-d, 602+d), (691-d, 700)]); g.vlak(F(0).difference(F(1.8)), -10.4, 14); g.vlak(F(1.8).difference(F(4)), -9.4, 14); g.vlak(F(4), -11, 14); [bol(g, x, 596, 2.6, 2.6, None, 0, 3, -12) for x in (586.4, 688.6)]
    # het fronton
    a, b, t, y = 558.4, 714, 636.6, 619.4
    T = Polygon([(a+4, 660), (t, y+2), (b-4, 660), (706, 668), (567, 668)]); g.vlak(T, -8, 16)
    for d0, d1, u in ((0, 2.6, 0), (2.6, 4.4, -1), (4.4, 12, -2.4), (12, 14.4, -4), (14.4, 17, -5.4), (17, 22, -7)):
        z = lambda d: 0 if d < 3 else 1.9*(d-3); q = Polygon([(a+z(d0), 658.4+d0), (t, y+d0), (b-z(d0), 658.4+d0), (b-z(d1), 658.4+d1), (t, y+d1), (a+z(d1), 658.4+d1)]).intersection(box(500, 600, 800, 666)); [g.vlak(e, u, 14) for e in delen(q)]
    for s in (1, -1): rij_(g, [(t+s*3, 644), (t+s*50, 665.6)], 7.4, 1.7, 1.7, 2, -7)
    balk(g, 567.4, 706, [(-20, 665.6), (-2, 665.6), (-2, 667), (-3.4, 667.4), (-3.4, 669), (-4, 669.6), (-4, 675.4), (-7, 676), (-20, 676)], N); g.vlak((570, 676, 704, 709), -10.4, 16); rij_(g, [(584, 678.4), (690, 678.4)], 7.6, 2.3, 2, 3, -10)
    # het fries: bladconsoles, voluutsteunen en een paneel
    for s in (1, -1):
        q = lambda P: [(t+s*(x-t), y_) for x, y_ in P]; X = sorted(v[0] for v in q([(570, 0), (582, 0)])); omtrek(g, X[0]+1, X[1]-1, 6, 14, [(1, 676.4), (1, 679), (0, 680), (0, 709)], 1, 1); veld(g, (X[0]-.6, 679, X[1]+.6, 709.4), -6, lambda k, m=(X[0]+X[1])/2: (acanthus(k, m, 709, 688, 12.4, 2.8, 4), acanthus(k, m, 694, 680, 11.4, 3.4, 3)), .45)
        W = Polygon(q([(599.6, 682), (599.6, 708.6), (581.6, 708.6), *vloei([(583, 706.6), (591, 702), (596, 695), (597.6, 688)], 5), (594, 687), (593, 683)])).buffer(0); g.vlak(W, -6.6, 12); bol(g, *q([(595.6, 685.4)])[0], 3, 3, None, 0, 2, -6.6)
        veld(g, (min(v[0] for v in q([(581, 0), (600, 0)])), 682, max(v[0] for v in q([(581, 0), (600, 0)])), 709), -6.6, lambda k: (k.blad(q(vloei([(597.6, 706), (591, 704.6), (584, 707.4)], 5)), 5, 3.4, .7, 1, .5, .4, 3), k.streng(q(vloei([(598.4, 690), (597, 698), (590, 704)], 6)), 1.4, 2.6, .6), k.beperk(W)), .45)
    g.vlak((601.6, 684, 671.4, 707), -7, 12, N, [(604.6, 686.6, 668.6, 704.6)]); rand_(g, (604.6, 686.6, 668.6, 704.6), [(0, 0), (.7, .8), (1.6, .8), (2.4, -1.4)], -7, 1, N, 4); g.vlak((604, 686, 669, 705), -8.4, 13)
    # de geoorde omlijsting en het deurpaneel
    U = lambda d: Polygon([(565.4+d, 709.6+d), (706-d, 709.6+d), (706-d, 733.6-d), (701.8-d, 733.6-d), (701.8-d, 928.4-d*.8), (688.4, 928.4-d*.8), (688.4, 722.4), (580.6, 722.4), (580.6, 928.4-d*.8), (567.4+d, 928.4-d*.8), (567.4+d, 733.6-d), (565.4+d, 733.6-d)])
    for d, e, u in ((0, 1.2, -4), (1.2, 3.6, -1.6), (3.6, 5.4, -4.6), (5.4, 8, -6.8), (8, None, -4.6)): g.vlak(U(d) if e is None else U(d).difference(U(e)), u, 14)
    g.lijst([(690, 948), (690, 723), (579.6, 723), (579.6, 948)], [(0, -4), (0, 3), (1.4, 3.4), (2.6, 2), (5.4, 1), (7.6, .4)], -8, 0, N, 6); g.vlak((579.6, 722.6, 690, 950), -6.2, 14, N, [(598.4, 741, 673.8, 815), (598.4, 827, 673.4, 846.4), (598.2, 858.2, 673, 932.4)]); g.vlak((598, 740, 674.4, 933), -14, 17)
    L = [(0, 0), (.6, 1), (4.6, .6), (5.2, -1.6), (6.6, -1.6), (7, -4)]
    for y0, y1 in ((741, 815), (827, 846.4), (858.2, 932.4)): rand_(g, (598.4, y0, 673.4, y1), L if y1-y0 > 40 else [(0, 0), (.6, 1), (3.4, .6), (4, -1.6)], -6.2, 1, N, 8)
    x, y_ = 636, 778; g.vlak((604, 746.6, 668.4, 809.4), -11.6, 15, N, [Point(x, y_).buffer(26, quad_segs=16)]); kring(g, x, y_, 12.6, [(19-a, v) for a, v in ((0, 0), (.6, 2.4), (1.6, 2.4), (2, .4), (6.4, .4), (6.8, 2.2), (7.6, 2.2), (8, -.2), (11, -.8), (11.4, 1.6), (12.2, 1.6), (12.6, .6), (13.6, 1.8), (15.6, 2.4), (17.6, 1.8), (18.6, .4), (19, -1.4))][::-1], -11.6, N, 4); g.vlak(Point(x, y_).buffer(14, quad_segs=14), -13, 16)
    rij_(g, cirkelboog(x, y_, 27.4, 359.9, 0, stap=5), 4.8, 1.6, 1.6, 1.8, -11.2); rij_(g, cirkelboog(x, y_, 16, 359.9, 0, stap=5), 4.3, 1.4, 2.6, 1.5, -9.4, N, .8)
    g.vlak((602, 830.6, 670, 842.8), -11.4, 15, N, [(615, 830.6, 656.6, 842.8)]); [bloemknop(g, x_, 836.6, 5.4, 6, -11.2, 1) for x_ in (608, 663.8)]; rand_(g, (615, 831, 656.6, 842.4), [(0, 0), (.6, .8), (1.4, .8), (2, -1.4)], -11.4, 1, N, 2); g.vlak((615, 831, 656.6, 842.4), -13, 16)
    g.vlak((604.6, 864.6, 667, 926), -11.4, 15, N, [(608.6, 868.6, 662.6, 922.6)]); rand_(g, (608.6, 868.6, 662.6, 922.6), [(0, 0), (.6, -1.6), (4.8, -1.6), (5.4, .6), (6.6, .6), (7.2, -1.6), (8.4, -2)], -11.4, 1, N, 4); g.vlak((615, 875, 656, 916), -13.4, 16)
    for p, q_, n in (((612, 871.4), (660, 871.4), 9), ((612, 919.8), (660, 919.8), 9), ((611.4, 876), (611.4, 916), 7), ((659.8, 876), (659.8, 916), 7)): rij_(g, [p, q_], math.dist(p, q_)/n, 1.7, 2.4, 1.8, -13, N, .7)
    omtrek(g, 586, 683.4, 6, 16, [(0, 944.6), [(1.4, 945), (2.4, 947), (3, 949)], (3.6, 949.4), [(4, 949.6), (6, 951), (6.6, 953)], (6.6, 954.6), (5.6, 955), (5.6, 994.6)], 1, 1)


L_KLOK = [(33, 923.6), (33, 926), [(32.6, 926.4), (30, 927), (25.6, 929.4), (23, 932.6)], (21.6, 933), (21.6, 935), (19.6, 935.4), (19.6, 940), (12, 940.4), (11.4, 943), (9.6, 943.4), (9.6, 947.4), (5.4, 948), (4, 951), (0, 951.4), (0, 980.6), (3, 981), (3, 984.6), (1.4, 985), (1.4, 993), (.5, 993.4), (.5, 1000), (2.4, 1000.4), (3.4, 1004.6), (0, 1005)]


def fig_11(g):
    c, Y = 241, 1122; A = lambda r, a: (c-r*math.cos(math.radians(a)), Y-r*math.sin(math.radians(a))); muur = box(73, 1005, 343, Y); schijf_ = lambda r: Point(c, Y).buffer(r, quad_segs=40)
    # het hoofdgestel, links naar voren gekropt boven de zuil
    omtrek(g, 57, 343, 0, 18, L_KLOK, 0, 0); omtrek(g, 57, 72, -16, 6, L_KLOK, 0, 1)
    for x0, x1, u, L in ((128, 147, 0, 1), (198, 217, 0, 1), (269, 288, 0, 1), (57, 69, 16, 0)):
        g.vlak((x0, 951, x1, 981), u+1, 10); n = 4 if L else 3; w = (x1-x0-2)/n if L else 4.4
        for i in range(n): x = x0+(1 if L else 0)+w*i; g.vlak([(x+.5, 981), (x+.5, 954.4), (x+1.2, 953.6), (x+w-1.2, 953.6), (x+w-.5, 954.4), (x+w-.5, 981)], u+3.4, 10)
        omtrek(g, x0, x1, -u-1, 8, [(5, 947.6), (4.4, 949), [(4, 949.4), (1.6, 951), (1, 954)], (.6, 954.2)], L, 1); g.vlak((x0-1, 984.6, x1+(1 if L else 0), 986), u+3, 10)
        for i in range(5 if L else 3): gedraaid(g, x0+1.8+(x1-x0-3.6)*i/(4 if L else 2.4), u+1.6, [(1, 985.6), (1.7, 988.2)])
    # de boogtrommel: vlakke strook met verdiept hoekveld en de boog van blokken
    M = muur.difference(schijf_(96)); Z = lambda a, r: box(82+a, 1011+a, 230, 1111-a).difference(schijf_(r)); Q = max(delen(Z(0, 121.4)), key=lambda q: q.area); Q2 = lambda q, a, r: max(delen(q(a, r)), key=lambda e: e.area)
    g.vlak(M.difference(Q), 0, 18); treden_(g, Q.buffer(-.3).buffer(.3), [(.6, .8), (2.4, 1.2), (3, -.4), (4.4, -1.4)], N, 5); g.vlak(Q, -2.6, 18)
    ang = [(11.9, 23.6), (34.6, 44.9), (56.2, 67.8)]; sector = lambda a, b, r0, r1: [A(r0, a), *[A(r1, a+(b-a)*i/8) for i in range(9)], *[A(r0, b-(b-a)*i/8) for i in range(8)]]
    grens = [(0, 11.9), (23.6, 34.6), (44.9, 56.2), (67.8, 80.8)]
    for k in (0, 1):
        om_ = (lambda a: 180-a) if k else (lambda a: a); X = 343 if k else 400
        for a, b in grens:
            for r0, r1, u in ((96, 101, 3.4), (101, 109.8, 2.2), (109.8, 111.6, 3.4), (111.6, 121 if b < 70 else 128, 4.4)):
                V = Polygon(sector(om_(a), om_(b), r0, r1)).intersection(box(57, 990, 343, Y)); [g.vlak(e, u, 14) for e in delen(V) if e.area > 1]
        for a, b in ang:
            V = Polygon([A(96, om_(a)), A(121.6, om_(a)), A(121.6, om_(b)), A(96, om_(b))]).intersection(box(57, 990, 343, Y)); m = (om_(a)+om_(b))/2; p = A(108, m); v = list(V.exterior.coords)[:-1]; g.vlak(V, 5, 14)
            piramide(g, V, 5, 8) if len(v) == 4 and p[0] < 338 else kopvlakken(g, (V.bounds[0], V.bounds[1], V.bounds[2]+12, V.bounds[3]), (343, p[1]-2), (343, p[1]+2), 5, 6, (0, 0, 343, 2000)) if V.area > 9 else 0
    for s_ in (1, -1): g.vlak([(c+s_*(x-c), y) for x, y in ((216, 994.6), (231, 994.6), (233, 1028), (222, 1030))], 6, 14)
    K = [(229.4, 969.6), (256, 969.6), (250.4, 1028), (233, 1028)]; g.vlak(K, 14, 14); treden_(g, Polygon(K).buffer(-.2).buffer(.1), [(1.4, 15.4)], N, 2); kop(g, 243, 985.4, 14, 15, 'leeg', N, 0, 1)

    def haardos(k):
        m = 243; [k.streng(vloei([(m+s*.4, 976.6), (m+s*5, 977.6), (m+s*7, 983), (m+s*6.2, 989), (m+s*3.6, 994.4), (m+s*1.4, 999)], 6), 5.4, 6.4, 1, 3.6) for s in (1, -1)]
        for s in (1, -1):
            for a, y in ((2.6, 975.8), (6, 976.4), (8.2, 979.6), (8.6, 983.6), (8, 987.6), (6.4, 991.4), (4.4, 995)): k.bol(m+s*a, y, 2.4, 2.4, 8)
            k.blad(vloei([(m+s*5, 976), (m+s*9, 975.6), (m+s*10.4, 971.6)], 5), 5, 5.4, 1, 1.2, .6)
        k.bol(m, 974, 3, 2.4, 6.4); [k.vorm(Polygon([(m-a, y0), (m+a, y0), (m+b, y1), (m-b, y1)]), t, 1.6, 1) for a, b, y0, y1, t in ((2.4, 4, 996, 1003, 4.4), (4.2, 3, 1003, 1005.4, 3.6), (3, 5.4, 1005, 1011, 4.6), (4.4, 2.6, 1011, 1018, 4))]
        k.groef(vloei([(m-3, 998), (m+1, 1001), (m+3.4, 1004)], 5), 1.4, 1.8).groef([(m-1.6, 1006), (m-2.6, 1011)], 1.2, 1.4).groef([(m+1.6, 1006), (m+2.6, 1011)], 1.2, 1.4).groef([(m, 1012), (m, 1018)], 1.2, 1.4); k.bol(m, 1019, 1.4, 1.8, 3)
    veld(g, (229, 969.8, 257, 1022), 14, haardos)
    # impost en geblokte penant
    for x0, x1, li, re_ in ((73, 146.4, 0, 1), (335.6, 343, 1, 0)):
        omtrek(g, x0, x1, 0, 18, [(0, 1121.6), (5, 1122), (5, 1125.6), (3.4, 1126), (3.4, 1130), (2, 1131), (1, 1134), (0, 1134.4)], li, re_)
        for i, (y0, y1) in enumerate(((1134.4, 1158.4), (1158.4, 1183), (1183, 1207.6), (1207.6, 1232.6), (1232.6, 1257.6))):
            t = .5; q = (x0, y0+t, x1, y1-t); g.vlak((x0, y0, x1, y1), -1.4, 18)
            if i % 2: [g.vlak(e, 0, 18) for e in ((x0, q[1], 125.4, q[3]), (126.4, q[1], x1, q[3]))] if re_ else g.vlak(q, 0, 18)
            else:
                re_ and g.vlak((x0, q[1], 108.4, q[3]), 0, 18); m = (y0+y1)/2; v = (109.4, q[1], x1, q[3]) if re_ else (x0, q[1], x0+37, q[3]); g.vlak(v if re_ else q, 1, 18); kopvlakken(g, v, (v[0]+12, m), (v[2]-12, m), 1, 7, (0, 0, 343, 2000))
        B = [(0, 1257.6), (1, 1258), (1, 1261.6), (2.4, 1262), (2.4, 1277), (6, 1277.4), (6, 1281), (5, 1281.6), (3.6, 1285), (4.4, 1285.4), (4.4, 1289.4), (1, 1290), (1, 1335.6), (3, 1336), (3, 1339.6), [(3, 1340), (4, 1343), (6.4, 1346)], (7, 1346.4), (7, 1349.6), (7, 1380)]; omtrek(g, x0, x1, 0, 18, B, li, re_)
        for a, b in ((79, 109), (113, 143)) if re_ else ((339, 369),):
            v = (a, 1293.4, b, 1332.6); knip = (0, 0, 343, 2000); w = (a, 1293.4, min(b, 343), 1332.6); g.vlak(w, 1.6, 14); kopvlakken(g, v, ((a+b)/2, 1308.4), ((a+b)/2, 1318.4), 1.6, 5, knip)
    g.vlak((57, 1378, 343, 1382), 16, 18)
    # de halve zuil met de wandpijler en het voetstuk
    g.vlak((57, 1005, 74.6, 1258), 3, 18); u, z = 9, 57; omtrek(g, z, 72, -9, 10, [(6, 1005), (6, 1007), (3, 1008), (3, 1010)], 0, 1); gedraaid(g, z, u, [(13.4, 1010), (13.4, 1012), (15, 1012.4), (15, 1021), (13.6, 1022), (15, 1022.6), (15, 1025.4), (12.4, 1026), (12.6, 1206), (15.4, 1206.4), (15.4, 1208.4), (14, 1209), (14, 1211), (16.4, 1211.6), (16.4, 1214), [(17, 1214.4), (19.4, 1218), (19.6, 1221), (18, 1223)], (22, 1223.4), (22, 1226), [(20, 1226.6), (18, 1228.6), (15.6, 1230)], (15.6, 1232), (12.4, 1232.6), (12.4, 1257.6), [(13, 1257.8), (15, 1259.4), (15.8, 1261)], (15.8, 1262)], (0, 0, 2))
    x = 71.4; g.vlak(Point(x, 1016).buffer(9.4, quad_segs=14), 21, -9); krul(g, x, 1016, 9.6, 1, 90, 2.3, .19, None, 21, N)
    omtrek(g, 57, 72, -16, 10, [(0, 1262), (0, 1277), (6, 1277.4), (6, 1281), (5, 1281.6), (3.6, 1285), (4.4, 1285.4), (4.4, 1289.4), (0, 1290), (0, 1335.6), (2, 1336), (2, 1339.6), [(2, 1340), (3, 1343), (5.4, 1346)], (6, 1346.4), (6, 1380)], 0, 1); g.vlak((57, 1293.4, 68, 1332.6), 17, 6); kopvlakken(g, (34, 1293.4, 68, 1332.6), (51, 1308.4), (51, 1318.4), 17, 5, (57, 0, 300, 2000))


@van(HOUT)
def fig_11_licht(g):
    c, Y = 241, 1122; S_ = lambda r: Point(c, Y).buffer(r, quad_segs=40); half = box(0, 900, 500, Y); O = S_(87.6).intersection(box(0, 900, 500, 1098.4)).difference(unary_union([box(190.4, 900, 197.6, 1100), box(288, 900, 295.4, 1100)])); L_ = box(153.6, 1106, 328.4, Y).intersection(S_(88))
    g.vlak(S_(96.4).intersection(half).difference(O).difference(L_), -8, 14); g.vlak(S_(96).intersection(half), -14, 16, GLAS)
    [treden_(g, q.buffer(-.4).buffer(.3), [(.5, -7.4), (1.4, -7), (2, -8.8)], N, 12) for q in delen(O)]
    M = S_(86.6).intersection(box(222, 1020, 335, 1098.6)).difference(box(287.4, 1000, 296, 1100)); waaierwerk(g, 'waaier 11', (222, 1030, 331, 1100), M, 2, -10.4, niveau=.5, sluit=.2); kring(g, c, 1066, 17, [(0, 0), (.4, 1.4), (1.8, 1.4), (2.2, 0)], -9.6, STAAL)
    waaierwerk(g, 'stijl 11', (287, 1052, 296.4, 1100), box(287.6, 1054, 295.8, 1099), 1.4, -7.6, niveau=.5, sluit=.1)
    # de onderstrook met het boogfrontonnetje en het bekroninkje op de makelaar
    g.vlak(L_, -12, 15); R, y0 = 30.7, 1135.8; bg = lambda r, a, b: cirkelboog(289.4, y0, r, a, b, stap=3)
    for a, b in ((153.4, 108), (72, 26.6)): g.lijst(bg(R-6.4, a, b), [(0, 0), (.5, 2), (1.8, 2), (2.2, 1), (3.6, 1), (4, 2.8), (6, 3), (6.4, 2)], -12, 0, N, 3)
    for s_ in (1, -1): krul(g, 289.4+s_*8.8, 1112.6, 4.4, s_, 90, 1.5, .3, None, -12, N)
    veld(g, (280, 1106, 299, 1121.6), -12, lambda k: (k.bol(289.4, 1108.6, 3, 2, 3.6), k.bol(289.4, 1112, 1.7, 2.4, 3.8), k.bol(289.4, 1116.4, 1.3, 1.7, 3), [k.blad(vloei([(289.4+s*2, 1109), (289.4+s*5, 1107.6), (289.4+s*7, 1109)], 4), 2.6, 3, .8, 1, .4) for s in (1, -1)]), .4)
    waaierwerk(g, 'bekroning 11', (223, 1104, 260, 1122), box(224, 1106.6, 259, 1117.4), 2.4, -10.6, niveau=.45); g.vlak((236, 1116, 247, Y), -9.6, 14)


@van(HOUT)
def fig_11_deur(g):
    X0, X1 = 146.4, 335.6; c = 241
    # het kalf: consoles met slingers, velden ertussen
    balk(g, X0, X1, [(-22, 1121.6), (-2.6, 1121.6), (-2, 1123), (-2, 1125.6), (-5, 1126.4), (-5, 1129.4), (-4, 1130), (-4, 1131), (-3, 1131.6), (-3, 1133.6), (-8, 1134.4), (-22, 1134.4)], N); g.vlak((X0, 1134, X1, 1152), -9, 18)
    for x0, x1 in ((148.4, 173), (215.4, 237.6), (245.6, 269.4), (311, 335)):
        omtrek(g, x0+3, x1-3, -1, 14, [(-1, 1121.8), (-1, 1125), (.6, 1125.6), (1, 1129), (2.4, 1131.4), (3, 1134), (3, 1146.6)], 1, 1); g.vlak(box(x0+1.4, 1135.4, x1-1.4, 1146).difference(box(x0+3.4, 1137, x1-3.4, 1144.6)), 5, 2)
        veld(g, (x0+3, 1136.6, x1-3, 1145), 4, lambda k, a=x0+4.6, b=x1-4.6: ([k.bol(a+(b-a)*i/8, 1138.6+4*(1-((i-4)/4)**2), 1.5, 1.5, 2.2+.6*(i % 2)) for i in range(9)], [k.streng([(x, 1138), (x, 1143)], 1.6, 2, .6, .5) for x in (a, b)]), .35)
        omtrek(g, x0+1, x1-1, 2, 14, [(0, 1146.6), (1.4, 1147), (1.4, 1149.6), (0, 1150.4), (0, 1152)], 1, 1)
    for x0, x1 in ((174, 214.6), (270.4, 310.4)):
        g.vlak(box(x0, 1138, x1, 1151.4), -6, 14); g.vlak(box(x0+1.6, 1139.4, x1-1.6, 1150.4).difference(box(x0+5, 1142, x1-5, 1148)), -4.8, 12); diamantblok(g, x0+7, x1-7, 1142.6, 1147.4, -6, 1.6)
        for i in range(10): g.vlak((x0+1+3.9*i, 1134.4, x0+3.2+3.9*i, 1137.8), -4.6, 12)
    balk(g, X0, X1, [(-22, 1151.6), (-6, 1151.6), (-5, 1152.6), (-5, 1154.4), (-3.6, 1155), (-3.6, 1156.6), (-5.6, 1157.4), (-5.6, 1159), (-22, 1159)], N)
    for x0, x1 in ((180, 208), (276, 304)): parels(g, [(x0, 1156), (x1, 1156)], 2.8, 1, -3.4, .6)
    # de vleugels
    V = [(153.6, 1168, 229.4, 1286.6), (252, 1168, 328.4, 1286.6), (152.6, 1298, 227, 1338.4), (251, 1298.6, 326.4, 1339)]; g.vlak((X0, 1159, X1, 1380), -10, 16, N, V)
    for v in V: rand_(g, v, [(0, 0), (.6, .8), (1.6, .8), (2.2, -.4), (3, -.4), (3.6, -3.4), (4.8, -4)], -10, 1, N, 7); g.vlak(box(*v).buffer(-4.4, join_style=2), -14, 19)
    for a in (192.4, 290.4): aedicula_11(g, a, a > 240)
    for a in (190.4, 288.4):
        y = 1318.6; r = lambda w, u: g.vlak(ruit4(a, y, w, w), u, 18)
        [r(w, u) for w, u in ((10.6, -12.4), (7.6, -11.2), (4.8, -10))]; piramide(g, ruit4(a, y, 3.4, 3.4), -10, 2)
        for s_ in (1, -1):
            f = lambda d, k: Polygon([(a+s_*x_, y_) for x_, y_ in ((27.6-d, y-10.4+d), (27.6-d, y+10.4-d), (6+2.4*d, y+10.4-d), (16.4+k*d, y), (6+2.4*d, y-10.4+d))]).buffer(0); [g.vlak(f(d, 1.2), u, 18) for d, u in ((0, -12.4), (2.6, -11), (4.8, -10))]
    # de makelaar
    x = 240.6
    gedraaid(g, x, -8, [(4.6, 1159), (4.6, 1160.4), (6.4, 1161), (6.4, 1163.4), (4.2, 1164.4), [(4.2, 1165), (3.2, 1168), (3.6, 1171), (4.4, 1172.6)], (5, 1173), (5, 1182)]); mantel(g, x, -8, [(5, 1172), (5.4, 1184)], 1172, 1184, lambda k: k.blad([(0, 1173), (0, 1183.6)], 6, 3, .7, 1.4, .4, .5, 2), 6, .4)
    gedraaid(g, x, -8, [(5.2, 1182), (4.9, 1195), (3.8, 1229)], (14, .7)); gedraaid(g, x, -8, [(4, 1229), (4, 1230.6), (3, 1231), (2.8, 1240), (2.9, 1258), (4, 1258.6), (4, 1261), (3, 1261.4), (3.2, 1268), [(4, 1269), (6, 1271.6), (6, 1273.6), (4, 1276)], (4.4, 1276.6), (4.4, 1284), (6.8, 1284.6), (7, 1287), (5.4, 1288), (5.4, 1290)])
    omtrek(g, x-4.4, x+4.4, 4, 14, [(0, 1289.6), (0, 1338), (1.6, 1338.4), (1.6, 1341), [(1.8, 1341.4), (2.4, 1345), (3.4, 1349)], (3.4, 1350), (3, 1350.4), (3, 1380)], 1, 1); balk(g, 153, 321.6, [(-20, 1347), (-8, 1347), (-7, 1348.4), (-7, 1350.4), (-8, 1351), (-8, 1380), (-20, 1380)], N)


def aedicula_11(g, c, rijk):
    """Een vensternisje op een deurvleugel: twee pilasters met een doorbroken fronton om een spiegel."""
    F = -14; f = lambda P: [[(c+s*x, y) for x, y in P] for s in (1, -1)]
    for P in f([(28.4, 1189.6), (8.6, 1174.6), (10.4, 1181.4), (21.6, 1189.6)]): g.vlak(P, F+6, 16)
    for P in f([(28.8, 1190.6), (8.2, 1174), (7.6, 1175.6), (26.4, 1190.6)]): g.vlak(P, F+7.4, 16)
    omtrek(g, c-22, c+22, 13, 18, [(6.8, 1190), (6.8, 1191.4), (5.8, 1192), (5.8, 1193), (2.4, 1194), (1.4, 1196), (0, 1197), (0, 1203), (2, 1203.4), (2, 1204.6), (0, 1205), (0, 1208.6)], 1, 1)
    for x in (-18, 18): bol(g, c+x, 1200, 2.4, 2.4, None, 0, 2, F+1); g.vlak((c+x-4.4, 1198, c+x+4.4, 1202), F+1.6, 14)
    for s_ in (1, -1):
        x = c+s_*18.6; g.vlak((x-4.4, 1217, x+4.4, 1256), F+2, 16); [g.vlak(box(x-3.9+1.7*i, 1218.4, x-2.9+1.7*i, 1254.6).buffer(.3), F+3.2, 14) for i in range(5)]
        g.vlak([(x-4, 1217.6), (x-5, 1210), (x+5, 1210), (x+4, 1217.6)], F+2.4, 16); g.vlak((x-6.4, 1208.4, x+6.4, 1210), F+5, 16)
        veld(g, (x-7, 1209.6, x+7, 1218.6), F+2.4, lambda k, x=x: ([k.blad([(x+t*3.2, 1218), (x+t*3.8, 1212)], 3.4, 3, .8, .8, .5) for t in (-1, 0, 1)], [k.bol(x+t*5.2, 1211.6, 1.9, 1.7, 3.6) for t in (-1, 1)]), .35)
        omtrek(g, x-4.6, x+4.6, 12, 17, [(0, 1254.4), (1, 1255), (1, 1256.4), (.4, 1256.6), (1.4, 1257), (1.4, 1259)], 1, 1); omtrek(g, x-4, x+4, 12.4, 17, [(0, 1263.6), (0, 1266), (-1.4, 1266.4), (-1.4, 1269), (0, 1269.4), (0, 1276)], 1, 1)
    g.vlak((c-12.6, 1208, c+12.6, 1256), F-1, 18); w = box(c-6.4, 1218, c+6.4, 1250); R = unary_union([w.buffer(2, join_style=2), box(c-3.4, 1210.4, c+3.4, 1258), box(c-12.4, 1230, c+12.4, 1237)]); g.vlak(R.difference(w), F+1.6, 17); kopvlakken(g, w.bounds, (c, 1223.6), (c, 1244), F-1, 4)
    for x, y in ((0, 1214.4), (0, 1254), (-10.2, 1233.6), (10.2, 1233.6)): g.vlak(box(c+x-1.7, y-1.7, c+x+1.7, y+1.7), F+2.8, 16)
    omtrek(g, c-24, c+24, 11, 18, [(0, 1255.6), (0, 1257.6), (3.4, 1258), (3.4, 1260.4), (2, 1261), (.6, 1263), (0, 1263.6)], 1, 1)
    if rijk:
        veld(g, (c-15, 1171, c+15, 1191), F, lambda k: (k.streng([(c, 1172), (c, 1190)], 2.4, 3.6, .9), k.bol(c, 1173.4, 2, 1.8, 4), [k.blad(vloei([(c, y), (c+s*3, y-1), (c+s*4.6, y-3)], 4), 2.8, 3.4, .8, .9, .5) for y in (1179, 1183) for s in (1, -1)], [k.streng(vloei([(c+s*1.4, 1187), (c+s*6, 1189), (c+s*10, 1186), (c+s*9.4, 1182), (c+s*6.4, 1182.6), (c+s*7, 1185)], 6), 1.7, 3.2, .8, .7) for s in (1, -1)]), .4)
        veld(g, (c-34, 1218, c-22, 1242), F, lambda k: (k.streng(vloei([(c-25.4, 1234), (c-29, 1238.4), (c-31.6, 1233), (c-31.4, 1226), (c-28.4, 1221)], 6), 3, 4, .9, .7), k.bol(c-26.6, 1236.4, 2.2, 2.2, 4), k.blad(vloei([(c-29, 1231), (c-26.4, 1228), (c-26, 1224.6)], 4), 3, 3.4, .8)), .4); veld(g, (c+22, 1218, c+34, 1242), F, lambda k: (k.streng(vloei([(c+25.4, 1234), (c+29, 1238.4), (c+31.6, 1233), (c+31.4, 1226), (c+28.4, 1221)], 6), 3, 4, .9, .7), k.bol(c+26.6, 1236.4, 2.2, 2.2, 4), k.blad(vloei([(c+29, 1231), (c+26.4, 1228), (c+26, 1224.6)], 4), 3, 3.4, .8)), .4)
        veld(g, (c-14, 1263, c+14, 1277.6), F, lambda k: ([k.bol(c-9+18*i/10, 1266.4+7.4*(1-((i-5)/5)**2), 1.7+.7*(1-abs(i-5)/5), 1.8, 3+.6*(i % 2)) for i in range(11)], [(k.streng(vloei([(c+s*9, 1266), (c+s*11.6, 1268), (c+s*11, 1275)], 5), 2, 3, .8, .8), k.bol(c+s*10, 1265.4, 1.8, 1.8, 3.6)) for s in (1, -1)]), .4)


BOOG_12 = vloei([(407, 1199), (408.8, 1190), (416, 1180), (438, 1165), (460, 1153.4), (480, 1145.4), (500, 1139.8), (524, 1135.6), (546.5, 1134)], 5)


def spiegel_12(P, c=546.5): return [*P, *[(2*c-x, y) for x, y in P[::-1][1:]]]


def fig_12(g):
    W = spiegel_12(BOOG_12); O = Polygon([*W, (686, 1204), (407, 1204)]); g.vlak(box(355, 1081, 737.6, 1200).difference(O.buffer(9)), 0, 18); g.vlak(O.buffer(10).difference(O).intersection(box(355, 1081, 737.6, 1200)), -7, 18)
    g.lijst(W, [(9, -7), (9, 0), (10, 1.2), (14, 1.2), (14.6, 2.4), (16.4, 2.4), (17, 1), (32, 1), (32.8, 2.6), (34.6, 2.6), (35.2, 4), (38, 4)], 0, 3, N, 4)
    balk(g, 355, 737.6, [(-18, 1067.6), (8, 1067.6), (8, 1070.6), (5, 1071.4), (3, 1074), (3, 1080.6), (0, 1081.4), (-18, 1081.4)], N)
    # de sluitsteen als console boven de makelaar
    c = 547.4; K = [(c-23.6, 1082), (c+23.6, 1082), (c+18.6, 1134.4), (c-18.6, 1134.4)]; g.vlak(K, 12, 16); f = lambda x, y: c+(x-c)*(1-.2*(y-1087)/47); [g.vlak(v, 13.6, -11) for v in delen(Polygon(K).buffer(-.2).difference(box(0, 1086, 2000, 1131)))]
    for i in range(4):
        a, b = c-23+4+10.4*i, c-23+4+10.4*i+6.6
        g.vlak([(f(a, 1088), 1088.4), (f(b, 1088), 1088.4), (f(b, 1129), 1130), (f(a, 1129), 1130)], 12.4, -11); [bol(g, f((a+b)/2, y), y, 2.6, r, None, 0, 2.6, 12.6) for y, r in ((1090.4, 2.2), (1094.8, 2.4))]
    for i in range(5): a, b = (c-23.6 if not i else c-23+.2+10.4*i), (c+23.6 if i == 4 else c-23+4+10.4*i); g.vlak([(f(a, 1086), 1086), (f(b, 1086), 1086), (f(b, 1131), 1131), (f(a, 1131), 1131)], 13.6, -11)
    for s_ in (1, -1): g.vlak([(c+s_*x, y) for x, y in ((22, 1086.4), (27, 1086.4), (28.4, 1094), (25.6, 1094.6), (25, 1104.4), (21, 1104.4))], 9, 12); g.vlak([(c+s_*x, y) for x, y in ((22.6, 1096), (25.4, 1096), (24.8, 1103.6), (21.4, 1103.6))], 11, -8)
    omtrek(g, c-14, c+14, -6, 10, [(5, 1134.4), (6, 1135), (6, 1139.4), [(5.4, 1140), (2.6, 1142), (-2, 1144.6)], (-7, 1145), (-7, 1149), (-3, 1149.6), (-3, 1152.6)], 1, 1)
    # de dagkanten met een ruw blok als impost
    for x0, x1, li, re_, dy in ((355, 396, 0, 1, 0), (697, 737.6, 1, 0, 2.4)):
        t = lambda u, y: (u, y+dy); omtrek(g, x0, x1, 0, 18, [t(4, 1197.6), t(4, 1199.6), t(9.4, 1200), t(9.4, 1218.6), t(8, 1219), [t(8, 1219.4), t(7, 1223), t(3, 1225.6)], t(1.6, 1226), t(1.6, 1227), t(0, 1227.4), t(0, 1240), t(3, 1240.4), t(3, 1243.6), t(1.6, 1244), t(2.4, 1251), t(0, 1251.4), t(-1, 1406.6), t(0, 1407), t(0, 1410), t(2, 1410.6), t(2, 1413.6), t(1, 1414), [t(1, 1414.4), t(4, 1418), t(6.4, 1422)], t(7, 1422.4), t(7, 1467-dy)], li, re_)
        a, b = (355.6, 403) if re_ else (690, 737); bossage(g, [box(a, 1203+dy, b, 1217+dy)], (a-1, 1202+dy, b+1, 1218+dy), 9.4, 4, 1.6, 1.4, 5+int(dy))
        g.vlak((396, 1196, 408, 1467) if re_ else (685, 1196, 698, 1467), -7, 18)


@van(HOUT)
def fig_12_licht(g):
    W = spiegel_12(BOOG_12); O = Polygon([*W, (686, 1204), (407, 1204)]); hyp = lambda a, b, d=0: [(a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t+d*4*t*(1-t)) for t in (i/12 for i in range(13))]
    T1 = Polygon([*hyp((424.6, 1188.4), (523.4, 1147), -8), (523.4, 1188.8)]); S_ = Point(584.4, 1181); T2 = Polygon([(580, 1150), *hyp((580, 1150), (667, 1190.6), -6)[1:], (603, 1190.6), *[(584.4+22.4*math.cos(a), 1181-22.4*math.sin(a)) for a in (math.radians(v) for v in range(-20, 86, 7))], (580, 1163)]).buffer(0); T3 = Polygon([(607, 1165), *hyp((607, 1165), (644, 1182.6), -1.4)[1:], (611, 1182.6)])
    g.vlak(O, -14, 18, N); g.vlak(O.difference(unary_union([T1, T2])), -10, 12); m = [(.6, -9.2), (2.6, -8.9), (4.6, -10.5), (5.4, -11)]
    treden_(g, T1, m, N, 8); V = max(delen(T1.buffer(-9.4, join_style=2, mitre_limit=9)), key=lambda q: q.area); g.vlak(V, -11.6, 13); treden_(g, V, [(1.4, -10.6)], N, 2)
    treden_(g, T2, m, N, 8); g.vlak(T3.buffer(3), -11.6, 13); g.vlak(T3, -10.8, 13); piramide(g, T3, -10.8, 4)
    # links een voluutsteun, rechts een schelpvormige krul
    veld(g, (496, 1150, 541, 1201), -10, lambda k: ([k.streng(vloei(P, 6), b, 6, 1, 1.2) for P, b in (([(507, 1196), (504.4, 1198.6), (501, 1196), (501, 1191), (506, 1188.4), (512, 1190), (517, 1194), (524, 1194), (531, 1188), (534.6, 1180), (535.6, 1172)], 3.4), ([(536, 1158.6), (533.4, 1160), (531.4, 1157.4), (533.4, 1154), (537, 1154), (539.6, 1157), (538, 1161.6)], 2.6), ([(530.4, 1158), (531.4, 1163), (534.6, 1167), (535, 1172)], 2.6))], k.blad(vloei([(527, 1192), (517, 1188), (508, 1188.6)], 6), 6, 6, 1, 1.2, .5, .3, 3), k.vorm(box(530, 1172, 539, 1179), 5, 1.4, 2), k.blad([(531, 1175.4), (526, 1175.4)], 5, 4.6, 1, 1), k.vorm(Polygon([(527, 1197), (536, 1197), (536, 1188)]), 4, 1, 2)), .45)

    def schelp_12(k):
        a = lambda r, v0, v1: [(584.4+r*math.cos(math.radians(v)), 1181-r*math.sin(math.radians(v))) for v in range(v0, v1, 6 if v1 > v0 else -6)]
        k.streng([(584.4+(10.4-9*i/60)*math.cos(math.radians(200-13*i)), 1181-(10.4-9*i/60)*math.sin(math.radians(200-13*i))) for i in range(56)], 2.7, 6, 1.2)
        [k.streng(a(r, v0, v1), 2.6, 6-.3*j, 1, .8) for j, r in enumerate((13.6, 16.8, 20)) for v0, v1 in ((68, 20), (-22, -72), (150, 100))]; k.vorm(Polygon([(580.6, 1164), (590, 1164), (588, 1174), (583, 1174)]), 6, 1.4, 3); k.vorm(Polygon([(594, 1180), (604, 1178), (604, 1187), (594, 1185)]), 6, 1.4, 3); k.vorm(box(577, 1190, 587, 1196.6), 6, 1.4, 3); k.vorm(box(572.6, 1196.6, 591, 1199.6), 5, 1, 3)
        [k.blad(vloei([(556.6+4.6*j, 1160+5*j), (559+4.4*j, 1174+2.6*j), (567+3.4*j, 1186-.4*j), (577, 1191-2.4*j)], 6), 5.4, 6, 1, 1, .5, .4) for j in range(4)]
        k.streng(vloei([(560, 1159), (557.6, 1157), (559.4, 1153.6), (563, 1155.4), (563, 1159.6), (567, 1163), (571, 1165.6), (570, 1169), (567, 1167.6)], 6), 2.5, 5, 1, .9); k.blad(vloei([(567, 1165), (569, 1158), (573.6, 1152.6)], 5), 6, 5.4, 1, 1.4); k.vorm(Polygon([(557.4, 1197), (567, 1197), (557.4, 1188)]), 4, 1, 2)
    veld(g, (554.6, 1150, 606, 1201), -10, schelp_12)
    # de makelaar
    c = 546.2; g.vlak((c-9, 1152.4, c+9, 1200), -4, 16); omtrek(g, c-9.4, c+9.4, 2, 14, [(0, 1149), (2, 1149.4), (2, 1152.4), (0, 1153)], 1, 1); g.vlak(box(c-9, 1153, c+9, 1200).difference(box(c-5.6, 1155, c+5.6, 1198)), -2, 12); [g.vlak((x-.8, 1154, x+.8, 1199), -1, 8) for x in (c-7.6, c+7.6)]
    veld(g, (c-6, 1154, c+6, 1199), -4, lambda k: ([k.streng(vloei([(c+s*1, 1163), (c+s*4.4, 1161), (c+s*4, 1157), (c+s*1.6, 1157.4), (c+s*2, 1159.4)], 5), 1.8, 3.6, .8, .8) for s in (1, -1)], k.streng([(c, 1163), (c, 1197)], 1.6, 3, .8), [k.blad(vloei([(c+s*.6, y+7), (c+s*3, y+3), (c+s*4.6, y-1)], 4), 3.6, 3.8, .8, 1, .5) for y in (1167, 1177, 1187) for s in (1, -1)], [k.bol(c, y, 1.6, 2.6, 4.4) for y in (1166, 1174.4, 1185)], [k.bol(c+s*2.8, 1195.4, 2, 2, 3.4) for s in (1, -1)]), .4)
    # het kalf
    balk(g, 406, 687, [(-20, 1198), (-7, 1198), (-7, 1199.6), (-4, 1200.4), (-3, 1201.6), (-3, 1203.6), (-5, 1204.4), (-6, 1206.4), (-8, 1207), (-8, 1213.6), (-5, 1214.4), (-5, 1216.4), (-6, 1217), (-6, 1219), (-10, 1219.6), (-20, 1219.6)], N)
    g.vlak((c-9, 1200, c+9, 1219), 0, 14); omtrek(g, c-9, c+9, -1, 12, [(1.4, 1201), (1.4, 1202.8), (0, 1203.2)], 1, 1); piramide(g, box(c-6, 1204, c+6, 1210.6), 0, 3.4); [g.vlak((c-5.6+4*i, 1212, c-3+4*i, 1216.4), 1.4, 10) for i in range(3)]; omtrek(g, c-9, c+9, -1, 12, [(1, 1217), (1.6, 1217.4), (1.6, 1219.6), (0, 1220)], 1, 1)


def nagel_12(g, x, y, uit):
    for a, b in ((0, -2), (0, 2), (-2, 0), (2, 0)): piramide(g, ruit4(x+a, y+b, 1.9, 1.9), uit, 2.2, STAAL)


@van(HOUT)
def fig_12_deur(g):
    U = -12; g.vlak((406, 1219, 687, 1467), U-3, 16, N, [(407.6, 1221, 533.4, 1449), (554, 1223, 683, 1451)]); m = [(0, 0), (.6, 1.2), (2.6, 1.2), (3, 0), (4, -.4), (7, -1.6), (7.6, -4), (9.4, -4.4), (10, -5.4)]
    A = [(420.5, y0, 521, y1) for y0, y1 in ((1232.6, 1269.6), (1283, 1385.6), (1399.6, 1436.6))]; B = [(568.4, y0, 667.4, y1) for y0, y1 in ((1234.4, 1271), (1284.4, 1387), (1401.4, 1438.4))]
    for V, v in (((408.6, 1221.6, 532.6, 1447.6), A), ((555, 1222.4, 682, 1449.6), B)):
        g.vlak(V, U, 18, N, v)
        for q in v:
            rand_(g, q, m, U, 1, N, 7); g.vlak(box(*q).buffer(-9, join_style=2), U-5.6, 20)
            if q[3]-q[1] < 50: x0, y0, x1, y1 = q; y = (y0+y1)/2; kopvlakken(g, (x0+10.4, y0+10.4, x1-10.4, y1-10.4), (x0+19, y), (x1-19, y), U-5.4, 5)
    [nagel_12(g, x, y, U) for x in (415, 470.6, 526.6) for y in (1226.6, 1275.6, 1392, 1441.6)]; balk(g, 403, 685, [(-20, 1449), (-13, 1449), (-11, 1450), (-11, 1454), (-9, 1454.6), (-9, 1467), (-20, 1467)], N)
    # het middenpaneel rechts: vier hoekstukken om een rozet
    c, y = 618, 1335.4; F = U-5.6
    for s_ in (1, -1):
        for t in (1, -1):
            f = lambda d: Polygon([(c+s_*a, y+t*b) for a, b in ((3+d, 36-d), (35-d, 36-d), (35-d, 3+d), (18+d, 3+d), (18+d, 20+d), (3+d, 20+d))]); g.vlak(f(0).difference(f(4.4)), F+1.4, 21); treden_(g, f(1.4), [(1.6, F+2.6)], N, 2); g.vlak(f(4.4), F+4, 21); bol(g, c+s_*26.4, y+t*28, 3.8, 3.8, None, 0, 4, F+3.8)
    r = lambda w, u: g.vlak(box(c-w, y-w, c+w, y+w), u, 21); r(14.6, F+1); r(10.4, F+2.6); treden_(g, box(c-14.6, y-14.6, c+14.6, y+14.6), [(1.6, F+3)], N, 2); kopvlakken(g, (c-8.4, y-8.4, c+8.4, y+8.4), (c-.4, y), (c+.4, y), F+2.6, 5)
    for a in range(4): [bloemblad(g, c+12*math.sin(math.pi/2*a), y-12*math.cos(math.pi/2*a), l, w, 90*a+h, 3, F+3) for h, l, w in ((0, 5.6, 5), (58, 6.4, 3.4), (-58, 6.4, 3.4))]
    # de makelaar onder het kalf
    c = 543.4; g.vlak((c-8, 1219, c+8, 1467), -9, 18); omtrek(g, c-7, c+7, 3, 12, [(2, 1219.6), (2, 1221), (0, 1221.4), (0, 1235), (1, 1235.4), (1, 1237.4), (-1.4, 1238), (-1.4, 1350.4), (0, 1351), (0, 1353.4), (-1, 1354), (-1, 1366), (.6, 1366.4), (.6, 1369), (-1, 1369.6), (-1, 1440.4), (.4, 1441), (.4, 1443), (-.4, 1443.4), (1, 1446), (1.6, 1449), (1.6, 1467)], 1, 1)
    veld(g, (c-9, 1220, c+9, 1236.6), -3, lambda k: ([k.blad([(c+t*4.6, 1236), (c+t*5, 1225.6)], 5.6, 4.4, 1, 1.2, .5, .5, 2) for t in (-1, 0, 1)], [k.bol(c+t*5.8, 1224, 3, 2.8, 5) for t in (-1, 1)], k.bol(c, 1223, 1.8, 1.8, 4)), .4)
    [g.vlak((c+t-1, 1239, c+t+1, 1349.6), -2.6, 8) for t in (-4.4, 4.4)]; veld(g, (c-4, 1238, c+4, 1259), -4.4, lambda k: [k.blad(vloei([(c, y_+6), (c+s*1.6, y_+3), (c+s*2.8, y_)], 4), 3, 3.4, .8, 1, .5) for y_ in (1239.6, 1245.6, 1251.4) for s in (1, -1)], .35)
    kopvlakken(g, (c-4.6, 1355.4, c+4.6, 1364.6), (c-.2, 1360), (c+.2, 1360), -4, 2.4); [g.vlak((c+t-1, 1370.6, c+t+1, 1439.6), -2.6, 8) for t in (-4.4, 4.4)]
    cartouche_12(g, 470.6, F)


def cartouche_12(g, c, F):
    """Het rolwerk op de linker deur: een klein tempelfront met schelpen, een kopje en twee grote krullen."""
    P = Polygon([(c-25, 1291), (c+25, 1291), (c+25, 1318), (c+30, 1330), (c+30, 1344), (c+24.4, 1349), (c+24.4, 1361), (c+31, 1372.4), (c+9, 1372.4), (c+15, 1358), (c, 1366), (c-15, 1358), (c-9, 1372.4), (c-31, 1372.4), (c-24.4, 1361), (c-24.4, 1349), (c-30, 1344), (c-30, 1330), (c-25, 1318)]).buffer(0)
    g.vlak(P, F+2, 21); treden_(g, P, [(1.2, F+3)], N, 2)
    for s_ in (1, -1):
        f = lambda V: [(c+s_*x, y) for x, y in V]; g.vlak(f([(0, 1289.6), (30, 1299.6), (30, 1301), (24, 1301), (0, 1294)]), F+8, 21); g.vlak(f([(0, 1289), (31, 1299), (31, 1300.6), (0, 1291)]), F+9.4, 21)
        a, b = sorted((c+s_*12.6, c+s_*30)); omtrek(g, a+3.4, b-3.4, -F-3.4, 20, [(3.4, 1300.6), (3.4, 1302), (2, 1302.6), (1.4, 1304), (0, 1305), (0, 1306.4)], 1, 1); schijf(g, c+s_*21, 1309, [(2.8, 0), (2.6, 1.4), (1.6, 1.8), (0, 1.2)], F+3)
        x, y = c+s_*31, 1333; boog = [(x+s_*17*math.cos(a), y-18*math.sin(a)) for a in (math.radians(v) for v in range(-118, 151, 7))]
        veld(g, (min(x-s_*19, x+s_*19)-1, 1312, max(x-s_*19, x+s_*19)+1, 1354), F+2, lambda k: (k.streng(boog, 4.2, 6.4, 1.6), k.streng([(c+s_*23+(6.4-5.4*i/40)*math.cos(math.radians(90-s_*14*i)), 1326-(6.4-5.4*i/40)*math.sin(math.radians(90-s_*14*i))) for i in range(38)], 2.8, 6, 1.6), [k.blad([(x+s_*2, 1336), (x+s_*(2+11*math.cos(a)), 1336-11*math.sin(a))], 5.4, 4.6, 1, 1.2, .5, .4) for a in (math.radians(v) for v in (70, 20, -30, -80))], k.bol(x+s_*1, 1336, 3.4, 3.4, 5.4)), .45)
    # romp met twee schelpen
    for y, s_ in ((1315.4, 1), (1352.6, -1)):
        half = Polygon([(c+14.6*math.cos(a), y-s_*14.6*math.sin(a)) for a in (math.pi*i/20 for i in range(21))]); g.vlak(half.difference(half.buffer(-2)).union(LineString([(c-14.6, y), (c+14.6, y)]).buffer(1, cap_style=2)), F+7, 21); g.vlak(half, F+3.4, 21)
        for i in range(7): a = math.pi*(i+.5)/7; bloemblad(g, c+2.4*math.cos(a), y-s_*2.4*math.sin(a), 10, 4.4, math.degrees(math.atan2(math.cos(a), s_*math.sin(a))), 2.8, F+3.4)
        bol(g, c, y-s_*2, 2.6, 2, None, 0, 3.4, F+4)
    v = (c-16, 1316.4, c+16, 1351.6); g.vlak(v, F+4.4, 21, N, [(c-8.8, 1323.4, c+8.8, 1345.6)]); rand_(g, v, [(0, 0), (.6, 1.8), (2, 1.8), (6.6, -.4), (7.2, -.4), (7.4, -1.6)], F+4.4, 1, N, 4); g.vlak((c-9, 1323, c+9, 1346), F+2, 21); kop(g, c, 1334.6, 11, F+3, 'krul', N, 0, 1)
    veld(g, (c-9, 1323, c+9, 1346), F+2, lambda k: [k.bol(c+s*6.6, y, 1.7, 1.9, 3) for s in (1, -1) for y in (1326, 1330.4, 1335, 1339.6, 1343.6)]+[k.bol(c+x, 1343.4, 1.8, 1.6, 3) for x in (-3, 0, 3)], .4)
    veld(g, (c-10, 1364, c+10, 1382), F+2, lambda k: ([k.blad([(c, 1369), (c+9.6*math.sin(a), 1369+9.6*math.cos(a))], 4.4, 5, 1, 1.1, .5) for a in (math.radians(v) for v in (-72, -36, 0, 36, 72))], k.bol(c, 1369, 2.6, 2.6, 6)), .45)
    for s_ in (1, -1): g.vlak([(c+s_*x, y) for x, y in ((9, 1371), (18, 1371), (20.4, 1364.6), (22.6, 1371), (31, 1371), (31, 1374.4), (9, 1374.4))], F+5, 21)


C_13, Y_13 = 864.5, 1129
GESTEL_13 = [(16, 1128.4), (16, 1130), [(15.6, 1130.4), (13.6, 1133), (10, 1135)], (9.4, 1135.6), (9.4, 1137.6), (8.4, 1138), (8.4, 1143.4), (6.4, 1144), [(6.2, 1144.4), (4.6, 1147), (1.6, 1149)], (1.6, 1151), (0, 1151.6), (0, 1170.6), (2, 1171), (2, 1173.4), (.6, 1174), (.6, 1180.6)]


def fig_13(g):
    c, Y = C_13, Y_13; boog = lambda r, a=180, b=0: cirkelboog(c, Y, r, a, b, stap=3); S_ = lambda r: Point(c, Y).buffer(r, quad_segs=48); vak = box(745, 984, 1026, Y)
    balk(g, 745, 1042, [(-18, 979), (7, 979), (7, 981.6), (5, 982.2), (4, 984), (0, 985), (-18, 985)], N)
    # de boogtrommel met de verdiepte hoekvelden, rechts met rankwerk
    H_ = [Polygon([(c+s*36.5, 989), (c+s*143.5, 989), (c+s*143.5, 1108), *[(c+s*x, y) for x, y in [(145*math.cos(t), Y-145*math.sin(t)) for t in (math.radians(8.4+66.6*i/24) for i in range(25))]]]).buffer(0) for s in (1, -1)]
    K_ = [Polygon([(c+s*71.6, 997), (c+s*137.4, 997), (c+s*137.4, 1062), *[(c+s*x, y) for x, y in [(151*math.cos(t), Y-151*math.sin(t)) for t in (math.radians(26.6+34.4*i/14) for i in range(15))]]]).buffer(0) for s in (1, -1)]
    g.vlak(vak.difference(S_(100)).difference(unary_union(H_)), 0, 18)
    for q, k in zip(H_, K_):
        for a, b, u in ((0, 1.2, .8), (1.2, 2.6, -.8), (2.6, None, -2)): v = q.buffer(-a, join_style=2, mitre_limit=8); v = v.difference(k if b is None else q.buffer(-b, join_style=2, mitre_limit=8)).intersection(vak); [g.vlak(e, u, 18) for e in delen(v) if e.area > .3]
        [g.vlak(e, -5, 20) for e in delen(k.intersection(vak))]
    g.lijst(boog(100), [(0, -8), (0, 0), (10, 0), (10.6, 1.8), (24.6, 1.8), (25.2, 3.2), (27, 3.4), (27.6, 3), (28.6, 3.2), (31, 4.6), (32.6, 6), (33, 7), (36, 7), (36.6, 8), (38, 8)], 0, 0, N, 5)
    for i in range(47): a = math.radians(1.2+80*i/46); bloemblad(g, c+127.8*math.cos(a), Y-127.8*math.sin(a), 5.6, 4, 90-math.degrees(a), 2.4, 3.6)

    def ranken(k):
        R = lambda x, y, r, s, b, w=2.6, sl=1.5, aan=(): (k.streng([*aan, *[(x+(r-(r-.9)*i/40)*math.cos(math.radians(b-s*360*sl*i/40)), y-(r-(r-.9)*i/40)*math.sin(math.radians(b-s*360*sl*i/40))) for i in range(41)]], w*1.35, 5, 1, 1.5), k.bol(x, y, 1.7, 1.7, 5.4))
        B = lambda P, b=6: k.blad(vloei(P, 6), b, 4.4, .8, 1.1, .5, .4, 3)
        R(953, 1002.4, 3.8, 1, 180, 1.8); R(969, 1003.6, 5.6, 1, 180, 2.5, 1.6, vloei([(976, 1019), (967, 1016), (963, 1009)], 5)); R(981, 1004.4, 5.6, -1, 0, 2.5, 1.6, vloei([(980, 1018), (986, 1012), (987, 1008)], 5))
        R(993, 1017.6, 5.8, -1, 90, 2.5, 1.6, vloei([(984, 1019), (987, 1013.4)], 4)); R(995, 1031, 5, -1, 60, 2.3, 1.5, vloei([(982, 1023), (984, 1031), (991, 1036)], 5)); R(995.6, 1046, 3.6, -1, 90, 1.8, 1.3)
        for P in ([(976, 1019), (971, 1014), (971, 1009.6)], [(978, 1016), (975, 1011), (977, 1008.6)], [(963.4, 1006), (960, 1002), (958, 998.6)], [(990, 1008), (993, 1004), (1000, 999)], [(989, 1006), (990, 1001), (990.4, 998)], [(992, 1009.6), (997, 1008), (1001, 1005)], [(983, 1021), (978, 1021), (973.6, 1020)], [(985, 1026), (990, 1027), (993, 1025)], [(986, 1031), (991, 1032), (994, 1036)], [(990, 1038), (994, 1040), (999, 1040)], [(997, 1050), (999.6, 1054), (1001, 1058)], [(949, 1004), (945, 1001), (941, 998.4)]): B(P)
        k.beperk(K_[0].buffer(-.6))
    veld(g, (936, 996, 1003, 1063), -5, ranken)
    # sluitsteen met holle banen
    f = lambda x, y: (864.8+(x-864.8)*(1-.36*(y-983)/50), y); K = Polygon([f(842.6, 983), f(887, 983), f(887, 1034), f(842.6, 1034)]); g.vlak(K, 9.4, 18)
    for a, b in ((842.6, 844.4), (846, 848.2), (861.4, 863.4), (866.2, 868.2), (881.4, 883.6), (885.2, 887)): g.vlak([f(a, 983), f(b, 983), f(b, 1034), f(a, 1034)], 13.4, 6)
    for a, b in ((844.4, 846), (863.4, 866.2), (883.6, 885.2)): g.vlak([f(a, 983), f(b, 983), f(b, 1034), f(a, 1034)], 11.6, 6)
    for a, b in ((848.2, 861.4), (868.2, 881.4)):
        m = (a+b)/2; w = b-a; Q = lambda P: [f(x, y) for x, y in P]; g.vlak(Q([(a, 984.6), (b, 984.6), (b, 995.4), (m+w*.2, 996.6), (m-w*.1, 994.6), (a, 996.4)]), 15, 6); g.vlak(Q([(a, 983), (b, 983), (b, 986), (m, 988), (a, 986)]), 16.4, 6); g.vlak(Q([(a, 1027), (m, 1025.4), (b, 1027), (b, 1034), (m, 1032.6), (a, 1034)]), 12.6, 6)
    # de geblokte pilaster rechts
    V = [(0, 985)]
    for y0, y, y1 in ((985, 991, 997), (1033, 1038, 1043), (1079, 1084.4, 1089), (1126.4, 1131, 1136), (1175, 1179.4, 1184), (1221, 1225.4, 1230), (1267.6, 1272.4, 1277.6), (1315, 1320, 1325)): V += [(0, y0), (-4.4, y), (0, y1)]
    omtrek(g, 1011.6, 1042, -8, 18, [*V[1:], (0, 1361), (-3.4, 1364.4)], 1, 0); balk(g, 1003, 1042, [(-18, 1364), (6, 1364), (6, 1367.6), (7, 1368), (8, 1372), (11, 1375), (12, 1375.4), (12, 1383.6), (9, 1384.4), (9, 1477), (-18, 1477)], N)
    # het hoofdgestel in drie vlakken: tussenveld, wandpijler en het gekropte deel boven de zuil
    for x0, x1, u, li, re_ in ((767, 962, 0, 0, 0), (745, 767.6, 4, 0, 1), (961, 1012, 4, 1, 0), (745, 758.6, 30, 0, 1), (970.6, 999, 30, 1, 1)): omtrek(g, x0, x1, -u, 4 if u == 30 else 18, GESTEL_13, li, re_)
    for x0, x1, u in ((879, 948, 0), (971, 999, 30)): rij_(g, [(x0, 1146.8), (x1, 1146.8)], 3.6, 1.7, 2.4, 2, u+3.4)
    g.vlak((767, 1180, 776, 1445), -2, 18); g.vlak((952.4, 1180, 962, 1445), -2, 18)
    # het fries: links een glad paneel, rechts rankwerk, op de blokken een diamantkop
    L = [(0, 0), (.6, 1), (1.6, 1), (2, 0)]; rand_(g, (778, 1156, 853, 1168), L, 0, 1, N, 4); rand_(g, (876, 1157, 953, 1169), L, 0, 1, N, 4); rankwerk(g, 878.4, 950.6, 1159, 1167, 5, 0, N, 1, 5)
    for x, s, y in ((778, -1, 1162), (953, 1, 1163)): g.vlak([(x, y-6), (x+s*4.6, y-6.6), (x+s*4.6, y+6.6), (x, y+6), (x+s*2.6, y)], 1, 9)
    for a, b, y, k in ((974.6, 994.4, 1164.6, None), (735.6, 754.4, 1162, box(745, 0, 2000, 2000))):
        knip_rand(g, (a, y-5.4, b, y+5.4), [(0, 0), (.4, 1.4), (2.6, 1.4), (3, .4)], 30, k, N, 4); kopvlakken(g, (a+3, y-2.6, b-3, y+2.6), (a+7, y), (b-7, y), 30, 2.6, (745, 0, 2000, 2000))
    # het kopje met de schelp in het midden
    g.vlak([(850, 1128.6), (879, 1128.6), (873.6, 1139), (855.6, 1139)], 12, 6); g.vlak((856.4, 1138, 872.6, 1181), 4, 10); g.vlak(Point(c, 1152).buffer(13, quad_segs=14).intersection(box(0, 0, 2000, 1153)), 4.4, 6)
    veld(g, (850, 1138, 879, 1156), 4.4, lambda k: [k.streng([(c+5*math.sin(a), 1153-4*math.cos(a)), (c+12*math.sin(a), 1153-12.6*math.cos(a))], 1.4, 4.4, .8, 4.6) for a in (math.radians(-78+26*i) for i in range(7))]); kop(g, c, 1160.6, 17, 5, 'golf', N, 0, 1)
    rij_(g, vloei([(853.4, 1158), (854.6, 1167), (857.4, 1174), (861, 1177.6), (864.5, 1178.6), (868, 1177.6), (871.6, 1174), (874.4, 1167), (875.6, 1158)], 6), 2.3, 1.3, 1.3, 2.2, 6)
    # zuilen op voetstukken: rechts met een versierde trommel, links tot de as getekend
    P = [(13.8, 1206.4), ('t', 1207, 1210, 15), (13, 1210.4)]; B = [(13, 1300.6), (14, 1301), (15.6, 1301.6), (15.6, 1304.6), (13.4, 1305), (13.6, 1356), (15.6, 1356.6), (15.6, 1359.6), (14, 1360), (13.8, 1363.4), ('t', 1364, 1371, 19.6), (16, 1371.6)]; voet = [(4, 1371), (4, 1372.6), (3, 1373), (4.6, 1374), (4.6, 1376.6), (3, 1377.4), [(3, 1378), (1.6, 1379), (1, 1380.4)], (0, 1381), (0, 1430), (1, 1430.4), (1, 1433), (3, 1434), (3, 1461.6)]; u = 16
    x = 983.8; korinth(g, x, u, 1207, .176, .149, 0, 2.6); gedraaid(g, x, u, P); g.vlak((x-10, 1181, x+10, 1184), 26, -6); gedraaid(g, x, u, [(13, 1210.4), (13.2, 1255), (13.4, 1300.6)], (20, .9)); gedraaid(g, x, u, B); omtrek(g, x-20.4, x+20.4, -36.4, 4, voet, 1, 1)
    z = 745; i = len(g.b.d); korinth(g, z, u, 1205, .176, .149, 1, 2.6); d = g.b.d[i:]; del g.b.d[i:]; g.b.d.append({'g': d, 'm': [-1, 0, 0, 2*z, 0, 1, 0, 0, 0, 0, 1, 0]}); half = lambda V: [(v[0], *(w-2 for w in v[1:-1]), v[-1]) if v[0] == 't' else (v[0], v[1]-2) for v in V]
    gedraaid(g, z, u, half(P), (0, 0, 2)); gedraaid(g, z, u, [(13, 1208.4), (13.2, 1255), (13.4, 1298.6)], (20, .9, 2)); gedraaid(g, z, u, half(B), (0, 0, 2)); omtrek(g, z, z+20.4, -36.4, 4, voet, 0, 1)

    def trommel(k):
        k.bol(x, 1310.6, 4, 3.6, 3.6); [k.bol(x+2.4*math.cos(t), 1310.6+2.2*math.sin(t), 1.5, 1.5, 4.2) for t in (math.pi*i/3 for i in range(6))]
        for s in (1, -1):
            V = lambda P: vloei([(x+s*a, y) for a, y in P], 6); k.streng(V([(1, 1318), (5, 1320), (9, 1316), (8.4, 1310), (5.8, 1310.4), (6.4, 1313)]), 2.2, 3, .6, 1); k.streng(V([(1, 1346), (6, 1350), (9.4, 1345), (7.4, 1341), (5, 1343), (6.6, 1345)]), 2.2, 3, .6, 1)
            for P in ([(1, 1329), (3.4, 1323), (7, 1321)], [(1, 1336), (4, 1331), (8.4, 1329)], [(1, 1343), (4, 1338), (8.8, 1336)], [(1, 1354), (4, 1353), (8.6, 1354)]): k.blad(V(P), 4, 3.2, .6, .9, .5, .4, 3)
            [k.bol(x+s*a, y, 1.8, 1.8, 3.4) for a, y in ((10, 1324.6), (10, 1328.6), (9.4, 1332.6))]
        k.blad([(x, 1341), (x, 1321)], 6, 4, .8, 1.1, .5, .3, 3); k.blad([(x, 1356), (x, 1343)], 5, 3.4, .6, 1, .5, .4, 3)
    mantel(g, x, u, [(13.4, 1305.4), (13.6, 1356)], 1306, 1356, trommel, 4, .45)
    for s in (1, -1):
        for a, b, r in ((14.4, 0, 2.6), (15.6, 3.4, 2.4), (14.2, 6, 2.4), (15.4, -3, 2), (13.8, 9.4, 1.8)): bol(g, x+s*a, 1329+b, r, r, None, 0, r*1.6, u-r)
    F = 36.4
    for a, b, k in ((x-15.6, x+14.6, None), (z-13.4, z+13.4, box(745, 0, 2000, 2000))): y = 1389 if k is None else 1386; knip_rand(g, (a, y, b, y+37), [(0, 0), (.4, 1.2), (1, 1.2), (6.4, 3.6), (7.2, 3.8), (7.6, .6)], F, k, N, 4); m = (a+b)/2; kopvlakken(g, (a+7.4, y+7.4, b-7.4, y+29.6), (m, y+18), (m, y+19), F, 5, (745, 0, 2000, 2000))
    # de wandpijlers achter de zuilen en de twee treden
    W = [(0, 1180.6), (0, 1358.4), (3.4, 1359), (3.6, 1363), [(4, 1363.4), (5.4, 1366), (7.6, 1368)], (8.4, 1368.4), (8.4, 1372), (6, 1372.6), (4, 1375), (3, 1377), (0, 1378), (0, 1430), (1, 1430.4), (1, 1445)]; omtrek(g, 745, 767.6, -4, 14, W, 0, 1); omtrek(g, 961.4, 1012, -4, 14, W, 1, 0); g.vlak((1000, 1129, 1026, 1476), 0, 14)
    omtrek(g, 745, 984, -58, 18, [(3, 1443), (3, 1447), (0, 1447.6), (0, 1461.6)], 0, 1); omtrek(g, 745, 1024, -88, 18, [(3, 1461.4), (3, 1465.6), (0, 1466), (0, 1477)], 0, 1)


@van(HOUT)
def fig_13_deur(g):
    c, Y = C_13, Y_13; S_ = lambda r: Point(c, Y).buffer(r, quad_segs=48).intersection(box(0, 900, 2000, Y)); g.vlak(S_(99), -14, 16, GLAS); g.lijst(cirkelboog(c, Y, 94.6, 180, 0, stap=3), [(0, -14), (0, -9), (.8, -8), (2, -8), (2.4, -9.4), (4, -9.4), (5.4, -9.4)], 0, 0, N, 16)
    waaierwerk(g, 'waaier 13', (767.4, 1032, 961.4, 1127), S_(94.8).intersection(box(700, 1000, 1000, 1126.4)), 2, -10.6, niveau=.45); balk(g, 768, 961, [(-20, 1125.6), (-8, 1125.6), (-8, 1129), (-20, 1129)], N)
    U = -10; g.vlak((776, 1180, 952.6, 1445), U-2, 16, N, [box(785, 1205, 848.6, 1320).difference(unary_union([box(780, 1232, 788.6, 1330), box(844.6, 1232, 860, 1330)])), box(880.6, 1207, 944.4, 1322).difference(unary_union([box(870, 1234, 884.4, 1330), box(940.4, 1234, 960, 1330)])), (791, 1359, 840, 1408), (887, 1361, 936, 1410)]); balk(g, 776, 952.6, [(-20, 1424), (-10, 1424), (-8, 1424.6), (-8, 1427), (-7, 1428), (-7, 1430), (-5, 1430.6), (-5, 1445), (-20, 1445)], N)
    for x, d, rijk in ((816.6, -1.2, 0), (912.4, 1.2, 1)):
        t = lambda P: [(x+a, b+d) for a, b in P]; bx = lambda a, b, e, f: (x+a, b+d, x+e, f+d)
        # gebroken rond fronton met een urn
        for s in (1, -1):
            A = [(x+s*a, b+d) for a, b in ((37.6, 1190), (32, 1185.6), (25, 1181.8), (18, 1180.4), (12.6, 1181.4))]; g.lijst(vloei(A if s < 0 else A[::-1], 5), [(-3.4, 0), (-3, 2), (-1.6, 3), (0, 3.4), (.4, 4.4), (1.4, 4.4)], U, 0, N, 4); krul(g, x+s*14, 1186.2+d, 4.8, s, 90, 1.6, .34, None, U+1, N); g.vlak([(x+s*a, b+d) for a, b in ((36, 1191), (31, 1187.4), (25, 1184.4), (18, 1183), (12, 1184), (10, 1191))], U-.6, 14)
        gedraaid(g, x, 2, [(0, 1167.6+d), (1.6, 1168.6+d), (1.2, 1170.4+d), (2.6, 1171.4+d), (4, 1173+d), (9.6, 1174.4+d), (9.6, 1175.6+d), (8, 1176.4+d), [(10.4, 1177+d), (11.4, 1179+d), (9.6, 1182.6+d), (5, 1185.4+d), (2.4, 1186.6+d)], (2.2, 1188+d), (4.6, 1188.6+d), (4.6, 1191.4+d)])
        omtrek(g, *bx(-33, 0, 33, 0)[::2], -U, 14, [(4.6, 1190.4+d), (4.6, 1193+d), (4, 1193.6+d), (4, 1199.6+d), [(3.6, 1200+d), (2.6, 1202+d), (.8, 1203+d)], (.6, 1203.4+d), (.6, 1205.4+d)], 1, 1)
        # geoorde omlijsting om het getoogde raam
        O = Polygon(t([(-33.4, 1205), (33.4, 1205), (33.4, 1234), (29.4, 1234), (29.4, 1312), (-29.4, 1312), (-29.4, 1234), (-33.4, 1234)])); g.vlak(O.difference(Polygon(poort(*bx(-18, 0, 18, 0)[::2], 1319+d, 1236+d, 1218.4+d))).intersection(box(700, 0, 1000, 1304+d)), U, 14); knip_rand(g, O, [(0, 0), (.4, 1.8), (1.6, 1.8), (2, 3), (3.4, 3), (4, 1.6), (4.8, 1.2), (5.2, 0)], U, box(700, 1200, 1000, 1304+d), N, 6)
        g.vlak(box(*bx(-33, 1303, 33, 1320.6)).difference(Polygon(poort(*bx(-18, 0, 18, 0)[::2], 1330+d, 1236+d, 1218.4+d))), U, 14); R = lambda r, y: [(x-r, y), (x-r, 1236+d), *cirkelboog(x, 1236+d, r, 180, 0, stap=5)[1:-1], (x+r, 1236+d), (x+r, y)]; g.lijst(R(17.8, 1319+d), [(0, -8), (0, .6), (1, 1), (2, .6), (2.4, 0)], U, 0, N, 14)
        for a in (-26.6, 26.6): g.vlak(bx(a-5.4, 1303.6, a+5.4, 1319.6), U+3.4, 13)
        for a in (-19, 19): g.vlak(bx(a-1.4, 1232, a+1.4, 1236), U+2.4, 13)
        for q in (((-20.8, 1236), (-20.8, 1214.6), (20.8, 1214.6), (20.8, 1236)),): g.lijst(t(q), [(-.5, 0), (-.4, .8), (.4, .8), (.5, 0)], U, 0, N, 3)
        g.vlak(Polygon(poort(*bx(-19, 0, 19, 0)[::2], 1320+d, 1236+d, 1217+d)), U-8, 21, GLAS)
        # de vensterbank, het paneel eronder en de voluutrand
        omtrek(g, *bx(-31, 0, 31, 0)[::2], -U, 14, [(0, 1318.6+d), (3, 1319.4+d), (6.6, 1320+d), (6.6, 1322.6+d), (5, 1323.4+d), [(4.6, 1323.8+d), (3, 1326+d), (.4, 1327.4+d)], (0, 1328+d), (0, 1339+d), (1.6, 1339.4+d), (1.6, 1341.6+d), (0, 1342+d)], 1, 1)
        if rijk: rij_(g, [(x-32, 1325+d), (x+32, 1325+d)], 4, 1.6, 1.6, 2, U+2.6, N, .6); [rand_(g, bx(a, 1330.6, b, 1337.8), [(0, 0), (.4, .8), (1.2, .8), (1.4, 0)], U, 1, N, 3) for a, b in ((-28.6, -9), (9, 28.6))]; bol(g, x, 1334.2+d, 6.6, 4, None, 0, 4.4, U); g.vlak(Point(x, 1334.2+d).buffer(7.4, quad_segs=10).intersection(box(*bx(-9, 1329, 9, 1339))), U+1, 10)
        for s in (1, -1): steel(g, [(x+s*a, b+d) for a, b in vloei([(27, 1346.6), (28.6, 1345), (30.4, 1346.4), (29, 1349), (25.6, 1347), (25.6, 1343.6), (22, 1344), (14, 1347.6), (8, 1350.4), (3.6, 1348), (4.4, 1343.6), (8.6, 1343), (10.4, 1346), (8.6, 1347.8), (7, 1346.4)], 6)], 1, .8, U-2, 1.6)
        bol(g, x, 1349+d, 2.2, 2.2, None, 0, 2.4, U-2)
        # het onderpaneel met de schijf
        y = 1383.6+d; g.vlak(bx(-25, 1358, 25, 1409), U-6, 20); rand_(g, bx(-30.6, 1353.4, 30.6, 1413.8), [(0, 0), (.4, 1.4), (1.6, 1.4), (2, 2.4), (3.4, 2.4), (4, 1), (5.4, .4), (5.8, -4)], U-2, 1, N, 8)
        kring(g, x, y, 19.4, [(0, 0), (.4, 1.6), (1, 2.2), (2.2, 2.6), (3, 2), (3.4, 0)], U-6, N, 8); g.vlak(Point(x, y).buffer(20, quad_segs=20), U-5, 19); schijf(g, x, y, [(8.4, 0), (8, 1.4), (6.8, 1.4), (6.6, .4), (0, .4)], U-5); bloemknop(g, x, y, 6.6, 6, U-4.6, 1)
        if rijk: strook = [(x+13.6*math.cos(q), y-13.6*math.sin(q)) for q in (math.radians(60-4*i) for i in range(63))]; steel(g, strook, .3, 1.4, U-5, 1.); steel(g, [(x+a, y+b) for a, b in vloei([(14, -5), (15.4, 0), (14, 7), (9, 12), (2, 14.4)], 5)], .3, .3, U-5, 1.)
        for a, b in ((-20.4, -20.4), (20.4, -20.4), (-20.4, 20.4), (20.4, 20.4)): bol(g, x+a, y+b, 2.4, 2.4, None, 0, 2.6, U-6)
    O = Polygon(poort(894.6, 930.2, 1320.4, 1237.2, 1219.6)); waaierwerk(g, 'rooster 13', (891.4, 1216, 931.6, 1319), O, 1.8, -15.4, niveau=.5)
    # de makelaar: een gecanneleerd zuiltje met een versierde trommel
    x, u = 863.8, -4
    g.vlak((855.6, 1180, 872, 1445), U, 14); ionisch_vlak(g, x-10.4, x+10.4, 4, 12, 1181.6, 1187, 4.4, 1186.6, 1192.6, .4, 2, 3); g.vlak((x-13, 1180.6, x+13, 1183), 6, 16); gedraaid(g, x, u, [(9.4, 1192), [(9.4, 1192.6), (10.6, 1195), (9, 1200), (8.4, 1203)], (8.8, 1203.4), (8.8, 1205), (7.4, 1205.4)]); gedraaid(g, x, u, [(7.4, 1205.4), (7.6, 1260), (7.8, 1318.4)], (12, .9))
    gedraaid(g, x, u, [(7.8, 1318), (9.6, 1319), (9.8, 1322), (8, 1323.6), (8, 1325), (7.8, 1325.4), (8, 1358), (9.8, 1360), (10, 1363), (8.6, 1364), (8.8, 1365), ('t', 1365.4, 1369, 12.6), (11.4, 1369.4), ('t', 1370, 1374, 13), (11.6, 1374.6), (11, 1377), (8.6, 1380)])
    mantel(g, x, u, [(7.8, 1325.4), (8, 1358)], 1326, 1357.6, lambda k: (k.bol(x, 1341, 3.4, 6.6, 3), k.streng([(x+4.6*math.cos(a), 1341-8*math.sin(a)) for a in (math.pi*i/14 for i in range(29))], 1.5, 2.2, .5), [k.blad([(x+s*1, y0), (x+s*4.6, y1)], 3, 2.2, .5, .7, .5) for s in (1, -1) for y0, y1 in ((1331.6, 1327), (1350.6, 1355.6))], [k.bol(x, y, 1.8, 1.8, 2.4) for y in (1329, 1353.6)]), 4, .4)
    omtrek(g, x-8, x+8, 4, 14, [(0, 1380), (0, 1422.6), [(.4, 1423), (3, 1427), (5, 1430.4)], (5, 1431), (5, 1445)], 1, 1); rand_(g, (x-5.2, 1385, x+4.8, 1420.6), [(0, 0), (.4, .8), (1, .8), (1.4, 0)], -4, 1, N, 3); kopvlakken(g, (x-4, 1386.2, x+3.6, 1419.4), (x-.2, 1390.6), (x-.2, 1415), -4, 2.6)


@blad('069L', 'Poorten en buitendeuren', (18, 5), 1559)
def _(b, H):
    g = Gevel(b, H)
    for doe in (fig_1, doorsnede_a, fig_2, fig_3, doorsnede_b, fig_4, fig_5, fig_6, fig_c, fig_7, doorsnede_e, fig_8, fig_f, fig_g, fig_h, fig_i, fig_9, fig_9_deur, fig_9_vleugel, fig_10, fig_10_deur, fig_11, fig_11_licht, fig_11_deur, fig_12, fig_12_licht, fig_12_deur, fig_13, fig_13_deur): doe(g)
