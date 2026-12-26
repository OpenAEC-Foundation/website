"""Gugel, plaat IV.11: topversieringen. Makelaars, uitgezaagde planken en gekruiste windveren op de punt van een houten topgevel, met een nokkam en twee bekroningen op een tentdak."""
from i_59_verschillende_vloeren import *
from i_06_bekleedingen import vloei
from i_12_dakvensters import opvlak
from i_30_borstweringen import balk
from i_31_balustraden import gedraaid, mantel, omtreklijn
from i_33_hekken import plaatje
from i_47_torendaken import romp, straal, wanden, vloer_47
from i_52_afsluithekken import patroon_52
from i_144_tafels import hout_
from i_145_gevellijsten import rak_
from i_147_acroterien import acro_
from i_161_tuinhuis import bk, dakschild
from snede import piramide
from shapely.affinity import affine_transform, rotate, scale, translate

B_149 = '183L'


# ---- Bouwdoos ----
def plank_(g, v, u, t, ri=None, G=None, d=1.1, mat=HOUT):
    """Een plank met de voorkant op u en t dik, met de nerf in de richting `ri`; de lijnen G zijn er d diep ingestoken."""
    ri = ri or ((0, 0), (1, 0)); v = g.vorm(v)
    if v.is_empty or v.area < .5: return
    if G is None: hout_(g, v, u, u-t, ri=ri, mat=mat)
    else: hout_(g, v, u-d, u-t, ri=ri, mat=mat); hout_(g, v.difference(G), u, u-d, ri=ri, mat=mat)


STAAND = ((0, 0), (0, 1))
grootste = lambda v: max(getattr(v, 'geoms', [v]), key=lambda q: q.area)
groef_ = lambda P, b=1.: LineString(P).buffer(b/2, quad_segs=3)
om_as = lambda c, P: Polygon([*[(c-x, y) for x, y in P], *[(c+x, y) for x, y in P[::-1]]]).buffer(0)
keer = lambda v, c: scale(v, -1, 1, origin=(c, 0))
kiem = lambda x, y, r, n=8: Point(x, y).buffer(r, quad_segs=n)


def lens(p, q, b):
    """Een spits blad van p naar q, b breed."""
    l = math.dist(p, q); c, s = (q[0]-p[0])/l, (q[1]-p[1])/l; f = lambda t, w: (p[0]+c*t*l-s*w, p[1]+s*t*l+c*w); H = [(0, 0), (.2, .33), (.5, .5), (.8, .33), (1, 0)]; return Polygon([*vloei([f(t, w*b) for t, w in H], 3), *vloei([f(t, -w*b) for t, w in H[::-1]], 3)]).buffer(0)


def acht(g, c, P, u=0., n=8):
    """Een gestoken makelaar met n zijden; een lang recht stuk is een eigen stijl, met de draad omhoog."""
    los = [i for i in range(len(P)-1) if not isinstance(P[i], list) and not isinstance(P[i+1], list) and P[i][0] == P[i+1][0] and P[i+1][1]-P[i][1] > 20]; van = 0
    for i in [*los, None]:
        stuk = P[van:] if i is None else P[van:i+1]
        if len(stuk) > 1: romp(g, c, n, stuk, HOUT, 0, u)
        if i is not None: r = P[i][0]/math.cos(math.pi/n); vloer_47(g, Polygon([(r*math.sin(a), -u-r*math.cos(a)) for a in (2*math.pi*(j+.5)/n for j in range(n))]), P[i][1], P[i+1][1], c, HOUT); van = i+1


def draai_as(g, c, P, u=0., mat=HOUT): gedraaid(g, c, u, P, None, 0, mat)


def gewrongen(g, c, u, P, n=4, p=26., d=2.4, soort='draai', cel=.5):
    """Een stuk van een spil met n schuin omlopende pijpen (of bladen); de kern is het gedraaide lijf zelf, d dunner."""
    P = [(r-d*.8, y) for r, y in P]; draai_as(g, c, P, u); y0, y1 = P[0][1], P[-1][1]; q = omtreklijn(P)
    def pijpen(k): a = (k.X-c)/np.maximum(np.interp(k.Y, [y+i*1e-4 for i, (_, y) in enumerate(q)], [r for r, _ in q]), 1); k.h = .2+d*np.abs(np.cos((n*a+(k.Y-y0)*2*math.pi/p)/2))**.75
    mantel(g, c, u, [P], y0+.2, y1-.2, pijpen if soort == 'draai' else lambda k: patroon_52(k, c, [P], soort, n, p, d, y0), n if soort == 'draai' else 4, cel, mat=HOUT)


class Helling:
    """De rand van een topgevel: t loopt van de top c, y langs de helling naar beneden, w staat er haaks op naar binnen; kant 1 is rechts, -1 links."""
    def __init__(s, c, y, hel): s.c, s.y = c, y; l = math.hypot(1, hel); s.k, s.z = 1/l, hel/l

    def p(s, t, w=0., kant=1): return s.c+kant*(s.k*t-s.z*w), s.y+s.z*t+s.k*w

    def v(s, q, kant=1):
        q = q if hasattr(q, 'area') else Polygon(q); return affine_transform(q, [kant*s.k, -kant*s.z, s.z, s.k, s.c, s.y])

    def zij(s, kant): return box(s.c, -9e3, s.c+9e3, 9e3) if kant > 0 else box(s.c-9e3, -9e3, s.c, 9e3)

    def band(s, w0, w1, t, kant): return s.v(box(-90, w0, t, w1), kant).intersection(s.zij(kant))

    def ri(s, kant): return s.p(0, 0, kant), s.p(100, 0, kant)

    def lijst(s, g, tekst, T, u, achter, w=0., b=None, mat=HOUT):
        """Een geschaafde lijst langs beide hellingen, in de top in verstek."""
        for kant, t in zip((-1, 1), T):
            m = w*s.z/s.k; A, B = s.p(-m, w, kant), s.p(t, w, kant); rak_(g, A, B, tekst, b, u, achter, (0, 1) if kant < 0 else (1, 0), mat=mat)

    def dak(s, g, T, voor, achter, b=9., h=8., mat=LEI, w=0., dik=3., voet=None):
        """De beide dakschilden achter de windveer; `voet` is de achterkant onderaan als het dak schuin tegen een ander dak loopt."""
        for kant, t in zip((-1, 1), T): (x0, y0), (x1, y1) = s.p(-w*s.z/s.k, w, kant), s.p(t, w, kant); dakschild(g, [(x0, voor, y0), (x1, voor, y1), (x1, achter if voet is None else voet, y1), (x0, achter, y0)], b, h, mat, 'recht', dik, beschot=HOUT)


def hangstijl(g, c, b, y0, y1, u, t, V=(), f=3.):
    """Een stijl met schuine kanten tussen de hoogten V = [(van, tot), ...]."""
    v = box(c-b, y0, c+b, y1); hout_(g, v, u, u-t, [((c+k*b, a), (c+k*b, e), 'ss') for a, e in V for k in (-1, 1)], f, 0, STAAND, HOUT)


def laag_dak(g, c, y, r, Y, u=0., mat=LEI):
    """Het flauwe tentdak waar een bekroning op staat."""
    for a in (0, 90, 180, 270): wanden(g, c, 0, lambda h: dakschild(h, [(-2, 2, y), (2, 2, y), (r, r, Y), (-r, r, Y)], 11, 9, mat, 'recht', 3.), (a,), u)


# ---- 1: een nokkam op het eind van een dak ----
def fig_1(g):
    c, u = 364., 0.
    acht(g, c, [(10.4, 105.4), (12.6, 107.4), (12.6, 110), (6, 117.6), (6.4, 119.4), (9.6, 123.6), (12, 126.6), (12, 253)], u, 4)
    for k in (-1, 1):                                                          # de ingekeepte rand van de kop
        for d in (-7.2, 0, 7.2):
            wanden(g, c, 12.6, lambda h: bk(h, [(d-3, 104), (d+3, 104), (d+1.6, 107.6), (d-1.6, 107.6)], 0, -3), (0, 180) if k > 0 else (90, 270), u)
    X0, X1 = c+12, 546.; S = 54.8; T = [c+63.4+S*i for i in range(-1, 4)]; D = [c+36.6+S*i for i in range(4)]; veld = box(X0, 0, X1, 999)
    for y0, y1, w in ((162, 181, 4.6), (203.6, 219.6, 4.6)): plank_(g, box(X0, y0, X1, y1), u+w, 2*w)
    for x in T:                                                                # de dubbele zwaluwstaarten boven op de regel
        v = om_as(x, [(8.6, 163), (13.4, 154.4), (11.2, 154.4), (15.4, 146)]).intersection(veld); plank_(g, v, u+3, 6, STAAND)
    for x in D:
        v = box(x-13.8, 219.4, x+13.8, 230).intersection(veld); plank_(g, v, u+3, 6)
        for k in (-1, 1):                                                      # de zigzag van latten, elk een eigen stuk
            a, e = (x, 209.4), (x+k*S/2, 176); v = LineString([a, e]).buffer(4.7, cap_style=2).intersection(box(X0, 181, X1, 203.6)).intersection(box(x, 0, x+80, 999) if k > 0 else box(x-80, 0, x, 999)); plank_(g, v, u+2.6, 5.2, (a, e))
    # het dak: de nok met een deklijst, het voorschild, het achterschild en het schild op het eind
    y, Y, m = 251., 283., 52.; balk(g, c+8, X1, [(5, 246), (5, 249), (8, 252.6), (-8, 252.6), (-5, 249), (-5, 246)], HOUT)
    for s in (1, -1): dakschild(g, [(c, s*.5, y), (X1, s*.5, y), (X1, s*m, Y), (c-m, s*m, Y)], 11, 8, LEI, 'recht', 3., buiten=(0, s, -1))
    dakschild(g, [(c, .5, y), (c, -.5, y), (c-m, -m, Y), (c-m, m, Y)], 11, 8, LEI, 'recht', 3., buiten=(-1, 0, -1))


# ---- 2: een achtkante makelaar met een smeedijzeren bekroning ----
SPIL_2 = [(11.8, 385.6), (12.8, 390.6), (11.5, 392), (11.5, 394), (14, 395), (14, 404), (15.4, 406.6), (18.4, 408.6), (17.8, 411), (13, 412.6), (12, 415), (12, 419), (14.5, 438.6), (12.8, 442), (15.2, 445), (15.8, 449), (18.8, 451.6), (21.4, 453), (21.4, 456), (17.5, 458),
          (16.8, 462), (15, 464), (14.8, 467), (16.2, 469), (16.8, 472.6), (20, 474.4), [(23.6, 477.4), (24.8, 481.6), (23.4, 486)], (17.2, 492), (15.5, 495), (14.9, 497), (14.9, 616), (17, 617.4), (17, 619.4), (15.4, 620.4), (13.2, 624), (15, 627), (15, 629), (13.8, 631), (15, 634), (15, 638), (11.2, 643), (4, 661)]


def fig_2(g):
    c, u = 577.8, 0.; h = Helling(c, 530.6, 1.03); T = (158, 146); acht(g, c, SPIL_2, u)
    draai_as(g, c+1.6, [(.4, 115), (3.8, 119.4), (1.9, 122.6), (1.7, 126), (2, 244), (2.4, 247), [(4.6, 250.6), (7.4, 253.4), (12.6, 255.4)], (13, 257.6), [(9.4, 259.4), (5.6, 261), (4.8, 263)], [(4.8, 270), (3.4, 284), (3.4, 296), (4.8, 306)], (4.8, 312), ('t', 312, 329, 8.4), (4.6, 330), (4, 340), (6, 366), (10, 386)], u, STAAL)
    b = c+1
    for k in (-1, 1):
        m = lambda x: b+k*(x-580)
        plaatje(g, Polygon([(m(586), 317), (m(594), 317), (m(600), 310), (m(604.6), 310), (m(604.6), 331), (m(600), 331), (m(594), 324), (m(586), 324)]), 6, u, STAAL)
        g.zet(STAAL, 11, [round(w, 1) for x, y in vloei([(m(581), 312), (m(585), 296), (m(594), 281), (m(607), 270.4), (m(622), 266), (m(636), 268.6), (m(648), 274.6)], 5) for w in (x, g.H-y)], round(-u, 1), [3., 2.6])
        rol = [(m(631.5+r*math.cos(t)), 284.4+r*math.sin(t)) for i in range(50) for t in [-1.0+i*.262] for r in [13.6-i*.24]]; g.zet(STAAL, 11, [round(w, 1) for x, y in [(m(630), 267), *rol] for w in (x, g.H-y)], round(-u, 1), [2.2, 1.3])
        v = Polygon([(m(x), y) for x, y in [*vloei([(642, 270), (652, 273.4), (660, 275), (668, 273.4), (674, 267.4), (677.4, 264.6)], 4), *vloei([(678.4, 269), (675.6, 275.4), (669, 280.6), (664, 286.6), (658, 283), (650, 281), (641, 275.4)], 4)]]).buffer(0); plaatje(g, v, 7, u, STAAL)
    straal(g, c, lambda q: [q.zet(STAAL, 11, [round(w, 1) for x, y in vloei(P, 5) for w in (x, q.H-y)], 0, r) for P, r in (([(4, 334), (13, 344), (18, 355), (17, 366), (13.4, 378), (12.6, 390)], [2.2, 1.6]), ([(12, 343), (20, 354), (28, 361), (37, 364.6)], [3., .8]), ([(4, 372), (9, 362), (9, 352), (5, 350), (4, 355)], [1.5, 1.2]))], (0, 90, 180, 270), u)
    # de windveren: een buitenlat met lijst en een binnenplank, in verstek voor de makelaar
    h.lijst(g, 'r3+2 r2-1.4 h3-1.6 r5+0', T, u+20, 8)
    for k, t in zip((-1, 1), T): plank_(g, h.band(13.6, 29, t-8, k).difference(box(c-15.4, 0, c+15.4, 999)), u+13, 9, h.ri(k))
    plank_(g, h.v(box(-90, 13, 999, 40), 1).union(h.v(box(-90, 13, 999, 40), -1)).union(Polygon([(c, 560), (c-60, 618), (c+60, 618)])).intersection(box(c-46, 598, c+42, 616.4)).difference(box(c-15.4, 0, c+15.4, 999)), u+3, 8)
    h.dak(g, T, u+16, u-70, mat=LEI)


# ---- 3: een uitgezaagde nokplank tussen steile windveren ----
def fig_3(g):
    c = 778.6; v = acro_(B_149, 'f3', (726, 142, 831, 306), half=-1, dun=99, weg=[[(778.6, 233), (838, 340), (838, 400), (720, 400), (720, 340)]], gat=[(779, 158), (779, 175), (768.5, 185), (788.5, 185), (779, 195.6), (768, 205.6), (788.5, 205.6)], dicht=[[(757, 212.4), (773, 212.4), (778.6, 203), (784, 212.4), (800, 212.4), (802, 232), (808, 233), (805, 243), (801, 250), (756, 250), (752, 243), (749, 233), (755, 232)]])
    v = v.difference(unary_union([Polygon([(c, 246), (c+60, 356), (c-60, 356)]), Point(c, 220.6).buffer(1.8), *(keer(Polygon(P), c) if k > 0 else Polygon(P) for k in (-1, 1) for P in ([(759.4, 210), (759.4, 217), (766, 217)], [(759.4, 224.4), (759.4, 231.2), (766, 224.4)], [(756.8, 241), (760, 244), (764.4, 240.6), (762.6, 248), (760.2, 254.4), (758.4, 248)])), *(Point(c+k*32.4, 281.4).buffer(1.9) for k in (-1, 1))])); h = Helling(c, 233, 1.83); T = (136, 113)
    plank_(g, v, 4, 8, STAAND)
    h.lijst(g, 'r3.4+2 r2-1.4 r3+.6 h3-1.2 r3+0', T, 11, 5)
    for k, t in zip((-1, 1), T):
        n = int((t-20)/17.6); gaten = [lens((24+17.6*i, 21.6), (35+17.6*i, 19.6), 4.4) for i in range(n+1)]; rand = [Polygon([(28+17.6*i-9, 24.4), *vloei([(28+17.6*i-9, 24.4), (28+17.6*i-4, 26.4), (28+17.6*i+3, 26.6), (28+17.6*i+8.6, 24.4)], 3)]).buffer(.02) for i in range(-1, n+1)]
        q = unary_union([box(-60, 14.6, t-3, 24.5), *rand]).difference(unary_union(gaten)).intersection(box(-60, 0, t-3, 60)); plank_(g, h.v(q, k).intersection(h.zij(k)), 8, 7, h.ri(k))
    h.dak(g, T, 6, -60)


# ---- 4 en 5: flauwe topgevels met een vulling tussen de windveren en de trekbalk ----
def fig_4(g):
    c = 270.6; h = Helling(c, 305, .556); T = (229, 252); U = 16.
    acht(g, c+1.2, [(.7, 169.4), (2.8, 171.6), (3.8, 176), (9.8, 240), (9.6, 243), (8.6, 247), (11.8, 249.4), (10.8, 253.6), (12.6, 256), (12.6, 259), (7, 260.4), (7.6, 264), (6.2, 265.4), (6.2, 267.4), (9, 270), (11.6, 271), (10.9, 275), (11.8, 280), (10.5, 281.4), (10.5, 330)], 0)
    for k in (-1, 1):                                                          # de klampen naast de makelaar, met een ingestoken krul
        P = [(c+k*x, y) for x, y in [(10, 289), *vloei([(13.4, 292), (17, 296.6), (22.6, 298.6), (27.6, 302.4), (29.6, 309), (28, 315.6), (30.6, 320.6)], 4), (33, 324.6), (10, 313)]]; rol = [(c+k*(20.6+r*math.cos(t)), 309+r*math.sin(t)) for i in range(34) for t in [-2.4+i*.3] for r in [7.4-i*.19]]; plank_(g, Polygon(P), 3, 6, STAAND, groef_(rol, 1.3))
    h.lijst(g, 'r2.6+6 r1.6-1.6 r2.6+1 h3-2.4 r5.4+0 r1.4-1.6 r17+0 k2-1.4', T, U, 7); h.dak(g, T, U+4, -70)
    stijl = box(c-10.4, 0, c+10.4, 999); onder = h.v(box(-300, 30, 999, 900), 1).intersection(h.v(box(-300, 30, 999, 900), -1))
    # de vulling: staande planken met een sleuf in het hart en een klokvormige uitsparing op elke naad
    veld = h.v(box(-300, 34, 999, 900), 1).intersection(h.v(box(-300, 34, 999, 900), -1)).intersection(box(0, 0, 999, 402.6)).difference(stijl)
    for k in (-1, 1):
        for i in range(5):
            a, e = 10.4 if not i else 33.4+23.9*(i-1), 33.4+23.9*i; q = veld.intersection(box(*sorted((c+k*(a+.35), c+k*(e-.35)))[:1], 0, sorted((c+k*(a+.35), c+k*(e-.35)))[1], 999)); y = q.bounds[1] if not q.is_empty else 0; x = c+k*(21.6+23.9*i); los = []
            if q.is_empty or q.area < 20: continue
            top = 348+(21.6+23.9*i)*.556+3.4
            if 398-top > 4: los += [box(x-.7, top, x+.7, 398), kiem(x, top, 1.9), kiem(x, 398, 1.9)]
            los += [Polygon([(c+k*z-4.2, 403), (c+k*z-3.8, 400.6), (c+k*z-.9, 396), (c+k*z+.9, 396), (c+k*z+3.8, 400.6), (c+k*z+4.2, 403)]) for z in (a, e) if z > 11]; plank_(g, q.difference(unary_union(los)), 3, 5, STAAND)
    b0 = onder.intersection(box(0, 402.6, 999, 412)).difference(stijl); plank_(g, b0, 8, 12); plank_(g, h.v(box(-300, 30, 226, 900), 1).intersection(h.v(box(-300, 30, 226, 900), -1)).intersection(box(0, 412, 999, 429)).difference(stijl), 12, 18)
    # de franje: losse plankjes, elk met een hanger en een ruit; op de naad een druppel
    f = h.v(box(-300, 33, 999, 900), 1).intersection(h.v(box(-300, 33, 999, 900), -1)).difference(stijl)
    for k in (-1, 1):
        for i in range(8 if k < 0 else 9):
            m = 21.2+23.95*i; e = [(0, 459.4), *vloei([(1, 457), (3.4, 452), (7.4, 448.6), (11.9, 447)], 4)]; q = Polygon([(-11.7, 429), *[(-x, y) for x, y in e[::-1]], *e[1:], (11.7, 429)]); d = Polygon([(12, 435), (9.6, 436.4), (8.6, 440), (10, 443.4), (12, 446.4)])
            q = q.difference(unary_union([Polygon([(0, 443.2), (3, 446.6), (0, 449.8), (-3, 446.6)]), d, scale(d, -1, 1, origin=(0, 0))])); q = translate(q, c+k*m, 0).intersection(f); plank_(g, q, 8, 5, STAAND)
    hangstijl(g, c, 10.4, 322, 471, U+4, 16, [(352, 400), (456, 471)], 3.4)
    acht(g, c, [(10.4, 470.8), (8.5, 474), (11, 477.6), (11, 479.4), (9.8, 481), (5.2, 483), (5.4, 485.4), (10.8, 487.6), (13, 490), (13, 492), (10.8, 494.6), (5.2, 496.2), (6.5, 498.6), (.6, 514)], U-4)


def fig_5(g):
    c = 886.4; h = Helling(c, 303, .553); T = (257, 226); U = 16.
    acht(g, c+1, [(.7, 170.4), (3.2, 175), (5, 191), (7, 200), (7, 204), (8.5, 205.6), (8.2, 208), (5, 210), (5, 219), (11, 220), (11.8, 223), (10.2, 228), (7, 229.6), (6.2, 231), (6.8, 243), (11, 244), (12.8, 248), (12, 252), (8, 254), (7.5, 256), (8, 266), (9.5, 269), (15.5, 272.6), (15.5, 275), (13.5, 277), (10.2, 278.4), (8.8, 281), (8.8, 283), (10.2, 287), (10.2, 330)], 0)
    h.lijst(g, 'r2.4+5.6 r1.4-1.6 h2.8-1.4', T, U+3, 10); h.dak(g, T, U+6, -70)
    p = 16.18; stijl = box(c-10, 0, c+10, 999)
    for k, t in zip((-1, 1), T):
        plank_(g, h.band(0, 24.6, t, k).difference(stijl), U-4, 9, h.ri(k)); plank_(g, h.band(24.6, 31, 200, k).difference(stijl).intersection(box(0, 0, 1999, 421)), U-5.6, 9, h.ri(k)); n = int(t/p)+1
        boven = [(-20, 6), (-20, 13.4)]+[q for i in range(-1, n) for m in [24.6+p*i] for q in ((m-7.8, 13.4), *vloei([(m-7.8, 13.4), (m-3.2, 11), (m-1.8, 8.8), (m, 7.6), (m+1.8, 8.8), (m+3.2, 11), (m+7.8, 13.4)], 3))]+[(n*p+24, 6)]
        onder = [(-20, 6), (-20, 13.4)]+[q for i in range(-1, n) for m in [24.6+p*i] for q in ((m-8.09, 13.2), *vloei([(m-8.09, 13.2), (m-4.4, 14.6), (m-1.9, 17.6), (m-1.1, 21.6)], 3), *vloei([(m+1.1, 21.6), (m+1.9, 17.6), (m+4.4, 14.6), (m+8.09, 13.2)], 3))]+[(n*p+24, 6)]
        for q, a, e in ((onder, U-1, 3), (boven, U+1.4, 2.4)): plank_(g, h.v(Polygon(q).buffer(0).intersection(box(-60, 0, t-2, 99)), k).intersection(h.zij(k)).difference(box(c-9, 330, c+9, 999)), a, e, h.ri(k))
    # de driehoekige vullingen: een raam met lijst, een zeslob in een ring en twee kleine driehoeken met neuzen
    for k in (-1, 1):
        m = lambda x: c+k*(886.4-x); M = lambda P: Polygon([(m(x), y) for x, y in P]).buffer(0); D = M([(700, 420), (876.4, 420), (876.4, 300), (700, 300)]).intersection(h.v(box(-300, 30.4, 999, 900), k)); binnen = D.buffer(-9.4, join_style=2)
        plank_(g, D.difference(D.buffer(-3.4, join_style=2)), 9, 12); plank_(g, D.buffer(-3.4, join_style=2).difference(D.buffer(-6.6, join_style=2)), 6.6, 9); plank_(g, D.buffer(-6.6, join_style=2).difference(binnen), 4.4, 7)
        x, y = m(847.6), 392; zes = unary_union([kiem(x+10.2*math.cos(a), y+10.2*math.sin(a), 6.2) for a in (math.radians(30+60*i) for i in range(6))]+[kiem(x, y, 10)])
        neus = M([(780, 407.6), (802, 396), (806, 395.4), (808.4, 397.4), (811.6, 394.4), (827.4, 383.6), (826, 388), (822.6, 389.4), (822, 392), (825, 393.4), (824, 399), (828, 407.4), (813, 407.4), (811, 404.6), (806, 404.4), (803.4, 407.6)]); klein = M([(866, 357), (866, 374), (863.6, 371), (862, 366.4), (858.6, 368.4), (852, 367.4), (857.4, 363)])
        q = binnen.buffer(.4, join_style=2).difference(unary_union([zes, neus, klein, kiem(m(865), 405.6, 2.2)])); ring = kiem(x, y, 20.6, 14).difference(kiem(x, y, 18.2, 14)).intersection(binnen); plank_(g, q, 2, 5); plank_(g, ring, 3.6, 1.8)
    plank_(g, h.v(box(-300, 24.6, 999, 900), 1).intersection(h.v(box(-300, 24.6, 999, 900), -1)).intersection(box(c-206, 420, c+188, 438.6)).difference(stijl), 11, 17)
    for x in (732.4, 1038.6):                                                    # de koppen van de gordingen
        y = 436 if x < c else 434; hout_(g, box(x-8.4, y, x+8.4, y+20), U+2, -60, ri=((0, 0), (1, 0)), mat=KOPS); plank_(g, box(x-8.4, y, x+8.4, y+20).difference(box(x-5.4, y+8, x+5.4, y+16)), U+3.4, 1.4)
    hangstijl(g, c-1.4, 10, 312, 469, U+4, 16, [(346, 408), (444, 467)], 3.4); g.knop(c-.4, 318, 4, 'r1.4 k2+2', U+4, HOUT)
    acht(g, c-1.8, [(10, 468.8), (7.5, 471), (7, 473), (9, 475), (10.8, 481), (7, 483), (6, 485), (7.4, 487), (7.4, 491), (10.4, 492.6), (10.4, 494), (5.5, 500), (.7, 512)], U-4)


# ---- 6: gekruiste windveren van rijk zaagwerk voor een groot dak met een nokkam ----
def fret_6(h, kant, k0, k1, t):
    """De windveer: per motief een oog in een ring, ruiten en bladeren als openingen, onderaan hangende knoppen. Geeft de plank en de ingestoken lijnen."""
    p = 18.57; V, L, G = [], [], []; sp = lambda P: Polygon([*P, *[(-x, y) for x, y in P[::-1] if x]]); tand = sp([(0, 14.6), (3.4, 14.6), (3, 19)])
    rand = sp([(0, 47.6), (2.3, 47.6), (2.9, 45.8), (4.6, 45), (6.2, 46), (7.6, 48.4), (8.2, 50.4), (7.1, 52.4), (7.5, 54.4), (9.29, 55.4), (9.29, 18.6), (0, 18.6)])
    gat = [kiem(0, 27, 1.8), sp([(0, 20), (1.7, 21.4), (2.4, 23.4), (4.8, 25.2), (4.4, 27), (2.6, 25.4), (0, 24.2)])]+[q for s in (-1, 1) for q in (lens((s*7, 34), (s*2.4, 42.6), 3.3), lens((s*6.3, 36.6), (s*6.5, 45.2), 2.9), Polygon([(s*9.4, 20), (s*6.3, 22.6), (s*9.4, 26.4)]))]
    boog = [(6.6*math.cos(a), 27+6.6*math.sin(a)) for a in (math.radians(-6+192*i/20) for i in range(21))]
    for i in range(k0, k1): x = 53.5+p*i; V += [translate(q, x, 0) for q in (rand.buffer(.01), tand)]; L += [translate(q, x, 0) for q in gat]; G += [translate(groef_(q, 1.1), x, 0) for q in (boog, [(6.4, 27), (9.29, 35)], [(-6.4, 27), (-9.29, 35)], [(9.29, 35), (9.29, 52)], [(-9.29, 35), (-9.29, 52)])]
    f = lambda q: h.v(unary_union(q).intersection(box(-60, 0, t, 99)), kant).intersection(h.zij(kant)); return f(V).difference(f(L)), f(G)


def fig_6(g):
    c, U, ACH = 268.4, 46., -96.; h = Helling(c, 754, .968); T = (264, 264); y0, Y = 763., 982.; diep = lambda y: ACH+(y-y0)*.5
    # het grote dak: liggende delen met roeven, die onderaan vertakken
    n = 18; s = (Y-y0)/n; X0, X1 = 66., 484.; geul = h.v(box(-90, 0, 999, 999), 1).intersection(h.v(box(-90, 0, 999, 999), -1))
    def vlak(q, f):
        A = f((X0, diep(y0), y0)); E = f((X1, diep(Y), Y)); k = (E[1]-A[1])/(Y-y0); op = lambda x, y: (A[0]+(x-X0)*(E[0]-A[0])/(X1-X0), A[1]+(y-y0)*k); zet = lambda P: Polygon([op(*w) for w in P])
        los = Polygon([op(*w) for w in geul.intersection(box(X0-9, y0-30, X1+9, Y+9)).exterior.coords])
        for i in range(n): v = zet([(X0, y0+i*s+.25), (X1, y0+i*s+.25), (X1, y0+(i+1)*s-.25), (X0, y0+(i+1)*s-.25)]).difference(los); plank_(q, v, 0, 4)
        for x in range(-5, 6):
            if not x: continue
            m = c+42.2*x+(-1.2 if x < 0 else 3.4); r = [LineString([op(m, y0), op(m, 868)]).buffer(3.6, cap_style=2)]+[LineString([op(m, 866), op(m+e*21, 886), op(m+e*21, Y)]).buffer(2.4, cap_style=2, join_style=2) for e in (-1, 1)]; v = unary_union(r).intersection(zet([(X0, y0), (X1, y0), (X1, Y), (X0, Y)])).difference(los); plank_(q, v, 3, 3, STAAND)
    opvlak(g, [(X0, diep(y0), y0), (X1, diep(y0), y0), (X1, diep(Y), Y), (X0, diep(Y), Y)], vlak, (0, 1, -1))
    # de nokkam uit losse staande plankjes
    for y, e, w in ((753.4, 762, 5), (762, 766, 3)): [plank_(g, box(a, y, b, e), ACH+w, 2*w) for a, b in ((X0, c-16), (c+16, X1))]
    sp = lambda P: Polygon([*P, *[(-x, y) for x, y in P[::-1] if x]]); kam = sp([(0, 709), (7.7, 717), (12.4, 717), (12.4, 722.6), (16.5, 722.6), (16.5, 730), (12.6, 730), (11.6, 731.6), (16.5, 748.6), (16.5, 753.4), (0, 753.4)])
    kam = kam.difference(unary_union([sp([(0, 718.6), (3.8, 722.6), (8, 722.6), (8, 725), (4.7, 726.2), (3.8, 729.6), (0, 729.6)]), sp([(0, 748.6), (5.2, 734.8), (0, 734.8)]), *[Polygon([(e*8.6, 734.8), (e*12.2, 748.4), (e*5.4, 748.4)]) for e in (-1, 1)]]))
    for i in range(1, 7):
        for k in (-1, 1): q = translate(kam, c+.4+k*33.45*(i-.012), 0).intersection(box(X0, 0, X1, 999)); plank_(g, q, ACH+2.5, 5, STAAND)
    for k in (-1, 1): plank_(g, Polygon([(c+k*x, y) for x, y in [(16, 752), (49.6, 752), (50.6, 758), (47, 762.6), *vloei([(40, 763), (36, 766.4), (30, 768.6), (24, 767), (20, 763)], 3), (16, 763)]]), ACH+7, 5)
    # het dwarse dak en de windveren
    h.dak(g, T, U-1, ACH-3, 10, 9, HOUT, voet=diep(h.p(T[0])[1])-3); h.lijst(g, 'r2.2+3 r1.6-1.2 r3.2+.8 h2-1.4 r5+0', T, U, 8); [plank_(g, h.band(12, 21, T[0]-3, k), U-7, 5, h.ri(k)) for k in (-1, 1)]
    for k in (-1, 1): v, G = fret_6(h, k, -1, 12, 262); plank_(g, v, U-1, 6, h.ri(k), G, .9)
    # de plank in de as, boven als bekroning en onder als hanger
    top = acro_(B_149, 'f6top', (238, 576, 301, 770), half=1, dun=99, weg=[[(200, 700), (251, 700), (251, 736), (253.4, 742), (252, 770), (200, 780)], [(330, 700), (287.6, 700), (287.6, 736), (284.6, 742), (285.6, 770), (330, 780)], [(268.4, 753), (300, 784), (238, 784)]], lijn=[[(252.6, 736), (253, 768), (285.4, 768), (285.4, 736)]], gat=[(270, 607), (264.4, 632), (275.4, 632), (270, 705), (270, 720.5), (270, 734)])
    a = top.centroid.x; ster = lambda x, y, r, n=8: unary_union([lens((x+r*.2*math.cos(t), y+r*.2*math.sin(t)), (x+r*math.cos(t), y+r*math.sin(t)), r*.44) for t in (2*math.pi*i/n for i in range(n))]); top = top.difference(ster(a, 679, 11.4)); plank_(g, top, U-8, 7, STAAND)
    los = [ster(c-1.4, 1030.6, 9.4)]; v = om_as(c-1.4, [(15.4, 790), (15.4, 996), (18.6, 996), (18.6, 1013.4), (16, 1015), (13.4, 1019), (12.6, 1025), (16.8, 1029), (16.6, 1035), (12, 1036.4), (9.6, 1042), (0, 1047)]); x = c-1.4
    for i in range(8):
        y = 829+23.2*i; kr = unary_union([LineString([(x-6.4, y-6.4*k), (x+6.4, y+6.4*k)]).buffer(2.5, cap_style=2) for k in (-1, 1)]+[kiem(x, y, 4)]); los += [kr, *[Polygon([(x+e*9.6-3, y), (x+e*9.6, y-3.2), (x+e*9.6+3, y), (x+e*9.6, y+3.2)]) for e in (-1, 1)]]
        if i < 7: y += 11.6; los += [Polygon([(x-3.6, y), (x, y-3.9), (x+3.6, y), (x, y+3.9)]), *[Polygon([(x+e*5.4, y), (x+e*8.6, y-3.4), (x+e*12.4, y-4.6), (x+e*12.4, y+4.6), (x+e*8.6, y+3.4)]) for e in (-1, 1)]]
    plank_(g, v.difference(unary_union(los)).intersection(h.v(box(-90, 12.6, 999, 999), 1)).intersection(h.v(box(-90, 12.6, 999, 999), -1)), U-8, 5, STAAND)
    # de armen: de windveren lopen in de top over elkaar door
    arm = acro_(B_149, 'f6arm', (100, 660, 216, 780), dun=99, weg=[[(60, 704), (128, 704), (150, 730), (182, 768), (188, 790), (60, 800)], [(162, 698), (196, 716), (188.6, 728), (212.6, 748), (230, 740), (230, 690)], [(222, 742), (204, 754), (216, 790), (240, 790)], [(186, 768), (196, 783), (216, 790), (170, 790)]], lijn=[[(212, 747.4), (193, 768)], [(187, 763), (193, 769)]], gat=[(123, 684), (145, 705), (150.6, 711)])
    kruis = lambda x, y, r: [rotate(Polygon([(x, y-1.1), (x-r*.72, y-r), (x+r*.72, y-r)]), 45+90*i, origin=(x, y)) for i in range(4)]; arm = grootste(arm.difference(unary_union([q for x, y in ((174.6, 736.4), (186.4, 747.4), (198, 758.4)) for q in kruis(x, y, 6.6)]+[Polygon([(157, 721), (162.6, 712.6), (163, 719)]), box(161, 720, 165.4, 725.4)])))
    A = ((123, 684), (198, 758)); arm = arm.union(Polygon([(212.4, 747), (218, 752.6), (220.6, 763), (231, 768.4), (258, 800), (240, 830), *vloei([(207.4, 806), (210, 798), (207.6, 787), (203, 778)], 4), (197, 776.4), (192.6, 769)]).buffer(.05))
    plank_(g, arm, U-15.4, 6, A); plank_(g, keer(arm, c), U-22, 6, ((c*2-A[0][0], A[0][1]), (c*2-A[1][0], A[1][1])))
    # de wand onder het dak: staande delen met een lat op de naden
    wand = h.v(box(-90, 22, 999, 999), 1).intersection(h.v(box(-90, 22, 999, 999), -1)).intersection(box(c-150, 0, c+150, 978)); X = [c-150+15*i for i in range(21)]
    for a, b in zip(X, X[1:]): q = wand.intersection(box(a+.2, 0, b-.2, 999)); plank_(g, q, 0, 4, STAAND)
    for x in X[1:-1:3]: q = wand.intersection(box(x-2, 0, x+2, 999)); plank_(g, q, 2, 2, STAAND)


# ---- 7: een gedraaide makelaar op een achtkante stijl ----
def fig_7(g):
    c = 729.4
    draai_as(g, c+1.6, [(.4, 497), (2.5, 527), (3.2, 530), (5.6, 532), ('t', 533.6, 538.2, 8.3), (5.6, 540), (4.2, 541.4), (4.8, 544), (3.2, 548), (7.8, 626), (8.5, 631), (12, 635.2), (11.8, 637.6), (8.8, 639.4), (8.2, 640.4), [(10.8, 643.6), (12.8, 649), (13, 654.6), (11.2, 661.6)], (13.8, 662.8), (13.8, 665.4), (12.2, 667.2), (11.8, 671),
                        (13.8, 673), (13.8, 676), [(9.6, 679), (6.9, 684), (6.3, 688), (7.4, 695), (9.8, 700), (14.4, 705.4)], (14.6, 708), (22, 709), ('t', 709.2, 719.8, 28.4), (22, 720)])
    draai_as(g, c, [(14, 719.9), (15, 723.6), (8.4, 725), (7.5, 726.6), [(8.4, 729.6), (12.2, 733), (15.4, 735.2)], (15.8, 738.4), (12.2, 740), [(9.6, 742.4), (8.5, 745.6), (9.2, 749)], (11.8, 751), (11.8, 754), (8.8, 757.4), (8.5, 762), (10.8, 785.6), (15.5, 853), [(16.4, 868), (18.4, 885), (18.9, 892), (17.4, 896.4)], (13.2, 898.6), (12.8, 901), (16.4, 903.4), (17.5, 905.4), (16.4, 908),
                     (14, 909.6), (14, 911), (20, 912.6), ('t', 912.6, 919.6, 22.6), (20, 920), (18.8, 922.4), (16.5, 924.6), (16, 926), (17.2, 991), (20.2, 996), (15.2, 998), (12.7, 1001), (13.8, 1003.6), (12.6, 1006), (13.2, 1008), (16.8, 1010), (20.8, 1012.4), [(23.4, 1014.8), (23.8, 1018), (21, 1022.6)], (19, 1023)])
    acht(g, c-1.6, [(20, 1022.8), (26.6, 1025.6), (27, 1031), (26.6, 1036.6), (22.9, 1043.4), (22.9, 1048), (20.6, 1049.8), (20.6, 1065.6), (19.4, 1067), (20.6, 1069), (20.2, 1071), (20.2, 1110)])


# ---- 8: een gewrongen makelaar op gekruiste windveren met hartjes ----
def fig_8(g):
    c = 882.4; h = Helling(c, 757, .948); T = (160, 170); U = 14.
    acht(g, c+.6, [(.6, 520.6), (9.8, 536), (9.8, 539), (8, 541), (6.4, 543), (7.8, 546), (7.8, 549), (4.5, 552.6), (4.2, 555), (5.8, 557), (8.8, 558.6), (11.6, 561), (11.6, 563.4), (8, 567.4), (8, 577), (9, 581), (9, 587.6), (6.8, 590), (7.2, 595), (6.2, 598.4)])
    gewrongen(g, c, 0, [(6.4, 598), (6.8, 612), (9, 655), (10.4, 688.6)], 3, 16, 3.4); draai_as(g, c, [(9, 688), (11.5, 689.6), (14, 690.6), ('t', 690.8, 700.4, 17.5), (13.4, 700.6), (12, 703)])
    kop = om_as(c, [(12.6, 700.6), (12.8, 706), (14.8, 711), (15.2, 719), (15, 731), (11.6, 736.6), (12.4, 743), (11, 752), (12.6, 760), (14, 772)]); ruit = lambda x, y, r, k=1.2: Polygon([(x-r, y), (x, y-r*k), (x+r, y), (x, y+r*k)])
    los = [ruit(c-.2, 712.4, 3.6), Polygon([(c, 723), (c+3.4, 732.6), (c, 730.6), (c-3.4, 732.6)]), Polygon([(c, 735), (c+2.6, 743), (c+4.6, 746.6), (c, 749), (c-4.6, 746.6), (c-2.6, 743)]), kiem(c-5.8, 751.8, 2.4), kiem(c+5.8, 751.8, 2.4)]
    G = [groef_(vloei([(c+k*x, y) for x, y in P], 4), 1.) for k in (-1, 1) for P in ([(0, 704.6), (4, 708.6), (7.8, 712.6), (4.6, 716.4), (6.4, 719), (9.4, 722), (10.4, 728), (9.8, 734.4)], [(9.8, 734.4), (5.4, 733), (6.4, 739), (8.6, 745), (6.4, 747.4)])]; plank_(g, kop.difference(unary_union(los)), 4, 8, STAAND, unary_union(G), 1.1)
    # de armen boven de kruising, met een ring en een boogvormige opening
    ring = kiem(820.6, 708, 11.4, 12); arm = Polygon([(872, 779), (818.4, 725.4), (823, 720), (828, 712), (834, 713), (840.4, 704.6), (843.6, 709.6), (841.4, 713.6), *vloei([(845, 714.4), (852, 719.6), (856.6, 727), (858, 733.6)], 4), (862.4, 728.8), (866.6, 733), (874, 742), (888, 760)]).union(ring).buffer(-.4).buffer(.4)
    D = Polygon([(828.4, 724), *vloei([(832, 719.6), (839, 717.8), (846.6, 721.4), (852, 728.4), (853.4, 736), (849, 742.4)], 4)]); knop = Polygon(vloei([(855, 749), (856.4, 743), (861.6, 739.4), (866, 742), (866, 748.6), (863, 753.6), (858.6, 754), (855, 749)], 3))
    arm = arm.difference(unary_union([kiem(820.6, 708, 7.4, 10), D, knop])); bezet = box(c-9, 700, c+9, 790)
    for q, u in ((arm, U-10), (keer(arm, c), U-10.6)): plank_(g, q.difference(h.v(box(-90, 3, 999, 999), 1).intersection(h.v(box(-90, 3, 999, 999), -1))).difference(bezet).difference(kop.buffer(.2)), u, 6, ((820, 708), (872, 766)) if q is arm else ((945, 708), (893, 766)))
    # de windveren: kraallijst, hartjes, een ingestoken zigzag en halfronde openingen langs de onderkant
    h.lijst(g, 'r2.4+3 r1.4-1.4 h2.2-1.2', T, U, 8); h.dak(g, T, U+1, -60); p = 16.69
    for k, t in zip((-1, 1), T):
        L, G = [], []
        for i in range(8):
            x = 40.4+p*i; q = h.p(x, 12.6, k); hart = Polygon(vloei([(0, 3.6), (-3.6, .2), (-3.6, -2.8), (-1.8, -3.8), (0, -2.2), (1.8, -3.8), (3.6, -2.8), (3.6, .2), (0, 3.6)], 3)); L.append(affine_transform(hart, [1, 0, 0, 1, *q])); d = x-8.6; L.append(h.v(Polygon([(d+5.4*math.cos(a), 28.8-5.4*math.sin(a)) for a in (math.pi*j/12 for j in range(13))]), k)); G.append(h.v(groef_([(d-.4, 14), (d+7.9, 21.6), (d+p-.4, 14)], 1.1), k))
        v = h.band(5.4, 30.6, t, k).intersection(box(0, 0, 9e3, 870)).difference(box(c-12, 774, c+12, 999)); plank_(g, v.difference(unary_union(L)), U-2, 7, h.ri(k), unary_union(G), 1.)
        for i in range(int((t-12)/4.17)): x, y = h.p(12+4.17*i, 7, k); g.knop(x, y, 1.5, 'k1.5+1.3', U-2.2, HOUT)
    v = om_as(c-.4, [(12, 774), (12, 789), (9.6, 797), (11.6, 801), (10.4, 806), (6, 811), (3.6, 814.6), (6.4, 818), (11.4, 817), (8, 823), (10.4, 829), (4.4, 828.4), (0, 833.6)]).buffer(-.3).buffer(.3); los = [ster_(c-.4, 823, 4.8, 2.4), kiem(c-6, 788, 3), kiem(c+6, 788, 3), Polygon([(c-2.4, 791), (c+2.4, 791), (c+3.6, 797), (c, 804.6), (c-3.6, 797)])]
    plank_(g, v.intersection(h.v(box(-90, 5.4, 999, 999), 1)).intersection(h.v(box(-90, 5.4, 999, 999), -1)).difference(unary_union(los)), U-.6, 8, STAAND); g.knop(c, 771.6, 5.2, 'r1.2 o3.2+3', U-.6, HOUT)


def ster_(x, y, R, r, n=6): return Polygon([(x+q*math.sin(a), y-q*math.cos(a)) for i in range(2*n) for q, a in ((r if i % 2 else R, math.pi*i/n),)])


# ---- 9 en 10: bekroningen met vier klampen op een tentdak ----
def fig_9(g):
    c = 574.6; laag_dak(g, c, 1091, 106, 1106)
    draai_as(g, c+.6, [(.6, 682.6), [(3.4, 685.4), (6.2, 691), (7.2, 696.6), (6.8, 700)], (10, 702), (10, 705), [(8.6, 708.4), (6.2, 712), (4.3, 717)], (4.5, 727), (7, 729.2), (6.8, 732), (4.8, 734), (4.8, 738), (7, 777), (10, 856), (11, 865.6), (8.8, 868.6), (11, 871.4), (11, 875.4), (8.4, 878.4), (10.4, 881)])
    gewrongen(g, c, 0, [(11, 880.6), (12.6, 912), (14, 941)], 4, 21, 3.6)
    draai_as(g, c-.4, [(12, 940.6), (18.8, 941), [(17.2, 945), (17.4, 951), (16.2, 956.6), (14.2, 959.8)], ('t', 960.4, 970, 20.8), (11.5, 970.4), [(8.4, 973.4), (7.2, 977), (8.2, 981), (13, 984.8)], (13.6, 989), [(16.4, 991.6), (19, 995.4), (21.2, 999)], (26.8, 1000), (26.6, 1002.4), (22, 1007.6), (20.8, 1010.6), (17, 1011)])
    gewrongen(g, c-.4, 0, [(20.4, 941.4), (18.8, 946), (18.8, 951), (17.4, 956.6)], 12, 7.6, 2., 'blad')
    acht(g, c, [(16.4, 1010.6), (16.4, 1104)])
    v = Polygon([(15, 1012.6), *vloei([(19, 1012.4), (25, 1015.6), (31, 1019.4), (40, 1021.6), (47.6, 1024.6), (51.6, 1031), (52, 1040), (50.6, 1053), (49, 1063)], 4), *vloei([(49, 1063), (52, 1070), (60, 1073), (69, 1076.6), (72, 1084), (73, 1088)], 4), (78, 1091), (79.4, 1097), (79, 1103), (40, 1097.4), *vloei([(40, 1097), (35, 1088), (31, 1078.4), (25, 1071), (15, 1068.6)], 4)])
    rond = kiem(29, 1042, 14.4, 10); vul = kiem(29, 1042, 14.6, 10).difference(unary_union([lens((29+3.4*math.cos(t), 1042+3.4*math.sin(t)), (29+13.4*math.cos(t), 1042+13.4*math.sin(t)), 6) for t in (math.pi*i/4 for i in range(8))]))
    straal(g, c, lambda q: (plank_(q, v.difference(rond), 5, 10, STAAND, v.buffer(-4).difference(v.buffer(-5.1)).difference(kiem(29, 1042, 17)), 1.), plank_(q, vul, 2.4, 4.8, STAAND)), (0, 90, 180, 270))


def fig_10(g):
    c = 172.6; laag_dak(g, c, 1212, 96, 1226)
    draai_as(g, c+.8, [(.6, 998.6), (2.2, 1012), (2.8, 1028), (3.8, 1032.6), (7, 1035.4), ('t', 1036, 1044, 10.2), (4.6, 1046), (3.8, 1049), ('t', 1050.6, 1056, 8.2), (4, 1058), (4.2, 1062.6), [(6.8, 1070), (11.4, 1075), (13, 1079.4), (12.4, 1083)], (10.6, 1085), (12.8, 1088.4), (17, 1090), (25.6, 1094.6), (25.6, 1097.4), (16, 1100.6), [(10.4, 1104), (8.2, 1108), (8.8, 1112.6)], ('t', 1113.6, 1121.6, 14.8), (18.4, 1122.6), (18.4, 1125), (14.8, 1129.8), (10, 1131.4)])
    draai_as(g, c, [(9, 1131), (9, 1143), (10.6, 1144.4), (10.6, 1147), (9, 1148.4), (9, 1160), (10.6, 1161.4), (10.6, 1164), (9, 1165.4), (9, 1178), (13.4, 1180), (14, 1184), (11, 1187.4), (11, 1190.6), (14, 1192.6), (11, 1195), (11, 1200.6), (25, 1202), (28.4, 1204), (28.4, 1207), (25, 1208.8), (11, 1209.6), (11, 1224)])
    v = Polygon([(7, 1133), (17.4, 1133), (20, 1140.6), (24, 1146), (29, 1147.6), (29, 1156.4), (25, 1156.6), *vloei([(22, 1161), (21, 1167), (23.4, 1173.4), (31, 1177)], 4), (42, 1177.6), (43, 1183), *vloei([(48, 1184.6), (51.4, 1191), (53.4, 1200), (57.6, 1208.4), (64, 1210.6), (69, 1207.6), (72, 1204)], 4), (72.4, 1223.4), (20, 1214), (7, 1214)])
    straal(g, c, lambda q: plank_(q, v.difference(box(0, 1201, 28.8, 1210)), 3.6, 7.2, STAAND), (0, 90, 180, 270))


# ---- 11: een topgevel met windvaan, uitgezaagde klampen en gelobde windveren ----
def fig_11(g):
    c = 878.6; h = Helling(c, 1328, 1.0923); T = (290, 268); U = 18.
    draai_as(g, c+1.2, [(.5, 897), (1.4, 984), (2.4, 988), (2.4, 1024), (3, 1028), (2.8, 1059.6), (5.5, 1063), (9, 1064.8), ('t', 1064.8, 1069, 14.6), (9, 1069.4), (7, 1071.4), (4.8, 1075), (4.8, 1078)], 0, STAAL)
    draai_as(g, c, [(4.8, 1077.6), (7, 1080.6), (5, 1085)]); gewrongen(g, c, 0, [(5.2, 1084.6), (6.4, 1194)], 4, 9, 2., cel=.4)
    draai_as(g, c, [(5, 1193.6), (7, 1196), (14, 1196.8), (14.6, 1198.6), (12.4, 1201), (10.8, 1205), (15, 1206.4), (19, 1210.6), (23, 1213), (30, 1215), (36, 1217.4), (36, 1221), (30, 1223.6), (24, 1228), (17.8, 1232.4), (11.5, 1235), (9.2, 1238), (9.2, 1248), (11.8, 1251), (21.2, 1252.4), (21, 1254.6), (18.6, 1257.6), (9.6, 1260), (7, 1262)])
    # de windvaan: een getrapte vlag, een lange punt met een krul en aan de andere kant krulwerk
    plaatje(g, Polygon([(881, 988), (939, 988), (934.6, 992), (930, 996), (930, 1000), (924.6, 1000), (924.6, 1012), (909, 1012), (909, 1024), (881, 1024)]), 1.6, 0, STAAL); plaatje(g, box(850, 987.4, 958, 989.6), 2.4, 0, STAAL)
    st = lambda P, r: g.zet(STAAL, 11, [round(w, 1) for x, y in P for w in (x, g.H-y)], 0, r); rol = lambda x, y, r, a, s, k=1, n=26: [(x+q*math.cos(t), y+q*math.sin(t)) for i in range(n+1) for q, t in ((r*(1-.72*i/n), math.radians(a)+k*2*math.pi*s*i/n),)]
    for P, r in (([(958, 988.4), *rol(958, 983.4, 5, 90, 1.1, -1)], [1.1, .8]), (rol(850.6, 1001, 9.6, -70, 1.7, -1, 40), [1.3, .9]), (vloei([(850, 989), (842, 992.6), (838, 1000), (832, 1003.6), (826, 1000)], 5)+rol(828.6, 992, 4.6, 110, 1., -1), [1.2, .8]), (vloei([(826, 999), (822.6, 994), (817, 990), (813.6, 992)], 4), [1.1, .8]), (vloei([(851, 1010.6), (862, 1010), (872, 1014), (877, 1022)], 5), [1.2, 1.]), (rol(870.4, 1005, 4.6, 0, 1.2), [1.1, .7]), (rol(871, 1018.6, 4.2, 0, 1.2, -1), [1.1, .7]), (rol(867, 994.6, 4.4, 0, 1.2), [1.1, .7])): st(P, r)
    hout_(g, box(c-9.6, 1259, c+9.6, 1340), 7, -7, ri=STAAND, mat=HOUT)
    # de klampen boven de windveren
    v = acro_(B_149, 'f11', (796, 1274, 961, 1406), half=-1, dun=2.3, weg=[[(878, 1326), (960, 1417), (960, 1450), (796, 1450), (796, 1420)], [(868, 1255), (889, 1255), (889, 1330), (868, 1330)]], lijn=[[(869, 1270), (869, 1335)], [(888, 1270), (888, 1335)], [(878, 1327), (798, 1417)], [(878, 1327), (960, 1417)]], gat=[(861, 1305), (810.6, 1386.4)])
    v = v.difference(box(c-9.7, 0, c+9.7, 1999)); v = v.union(keer(v, c)); los = [q for k in (-1, 1) for x, y in ((c+k*34, 1329.6),) for q in (*[lens((x+15.6*math.cos(t-.62), y+15.6*math.sin(t-.62)), (x+15.6*math.cos(t+.62), y+15.6*math.sin(t+.62)), 4.6) for t in (math.pi/4+math.pi*i/2 for i in range(4))], *[lens((x+2.6*math.cos(t), y+2.6*math.sin(t)), (x+10.6*math.cos(t), y+10.6*math.sin(t)), 4.4) for t in (math.pi*i/2 for i in range(4))], *[kiem(x+8.4*math.cos(t), y+8.4*math.sin(t), 1.6) for t in (math.pi/4+math.pi*i/2 for i in range(4))])]
    G = unary_union([kiem(c+k*34, 1329.6, r, 12).difference(kiem(c+k*34, 1329.6, r-1.1, 12)) for k in (-1, 1) for r in (18.4,)]); v = v.difference(unary_union(los)).difference(Polygon([(c, 1338), (c+200, 1338+218.5), (c-200, 1338+218.5)])); plank_(g, v, 3, 6, STAAND, G)
    # de windveren met een gelobde bovenrand, en een smallere plank erachter
    p, hel = 32.05, h; n = 8; rand = []
    for i in range(n+1): m = 118+p*(i-3); rand += [(m-1.6, 0), (m-1.4, -5.2), (m+3.2, -4.6), *vloei([(m+4.4, -2.4), (m+9, -5.4), (m+17, -6.2), (m+24, -4.6), (m+28.6, -1)], 4)]
    for k, t in zip((-1, 1), T):
        q = Polygon([(-90, 32), (-90, 0), (106, 0), *[w for w in rand if w[0] > 106], (max(w[0] for w in rand)+1, 32)]).buffer(0).intersection(box(-90, -20, t, 99)); plank_(g, h.v(q, k).intersection(h.zij(k)), U, 9, h.ri(k)); plank_(g, h.band(28, 43, t-6, k), U-9, 6, h.ri(k))
    h.dak(g, T, U-3, -70)
    onder = h.v(box(-90, 34, 999, 999), 1).intersection(h.v(box(-90, 34, 999, 999), -1)); stijl = box(c-10, 0, c+10, 1999)
    # de vulling: een ring met een roos en klaverbladen in een driehoekig raam
    for k in (-1, 1):
        kant = box(c, 0, c+400, 1999) if k > 0 else box(c-400, 0, c, 1999); D = grootste(onder.intersection(box(0, 0, 1999, 1500)).intersection(kant).difference(stijl)); raam = D.difference(D.buffer(-8.6, join_style=2)); plank_(g, raam, 4, 7)
        x, y = c+k*37.4, 1467; ring = kiem(x, y, 21.6, 14).difference(kiem(x, y, 14.6, 12)); roos = unary_union([lens((x, y), (x+14.8*math.cos(t), y+14.8*math.sin(t)), 6) for t in (math.pi*i/4 for i in range(8))]+[kiem(x, y, 3.6)]); klaver = lambda x, y, r: unary_union([kiem(x+r*math.cos(a), y+r*math.sin(a), r*.94) for a in (math.radians(-90+120*i) for i in range(3))]).difference(unary_union([kiem(x+r*math.cos(a), y+r*math.sin(a), r*.4, 4) for a in (math.radians(-90+120*i) for i in range(3))]))
        hoek = [klaver(c+k*27, 1437, 7), klaver(c+k*70, 1484, 6.6), LineString([(x, y), (c+k*20, 1410)]).buffer(2.4).difference(kiem(x, y, 18)), LineString([(c+k*59, 1470), (c+k*92, 1488)]).buffer(2.2), kiem(c+k*17, 1488, 5).difference(kiem(c+k*17, 1488, 2.4))]
        plank_(g, unary_union([ring, roos, *hoek]).intersection(D.buffer(-8, join_style=2)), 1.6, 4, STAAND)
    plank_(g, onder.intersection(box(0, 1499, 1999, 1504)).difference(stijl), 8, 12); plank_(g, onder.intersection(box(0, 1504, 1999, 1519)).difference(stijl), 11, 16)
    for a in range(-16, 16):
        q = onder.intersection(box(c+a*10+.2, 1519, c+(a+1)*10-.2, 1582-(a % 3)*3)); plank_(g, q, 0, 4, STAAND)
    hangstijl(g, c, 10, 1352, 1588, U+3, 16, [(1392, 1492), (1524, 1580)], 2.6)


# ---- 12: gekruiste windveren met een snijplank erachter ----
ARM_12 = [(362, 1315), (374, 1324), (372, 1338), (376, 1350), (378, 1368), (570, 1311), (656, 1286), *vloei([(664, 1287), (675, 1284), (683, 1274), (686, 1264), (693, 1257)], 3), (706, 1256), (709, 1262), (716, 1257), (728, 1259.4), (734, 1257), (744, 1260), (750, 1257), (761, 1258.4), (766, 1255), (779, 1256), (785, 1252), (797, 1252.6), (803, 1247), (813, 1246), (817, 1240), (830, 1238.4), (831, 1232), (838.6, 1225),
          (833, 1217), (838.4, 1210), (832, 1205), (833.4, 1193), (826, 1191), *vloei([(822, 1187), (813, 1184), (805, 1186), (800, 1190.6)], 3), (789, 1194), (782, 1200), (770, 1203.4), (757, 1208), (754, 1216), (750, 1218), *vloei([(745, 1212), (736, 1208.4), (728, 1212.6), (725.6, 1220), (730, 1227), (738, 1229.6)], 3), (716, 1226.6), *vloei([(702, 1225), (686, 1225), (675, 1229), (669, 1238)], 3), *vloei([(663, 1237), (656, 1232.4), (645, 1233.4)], 3)]


def fig_12(g):
    c = 571.4; v = Polygon(ARM_12).buffer(0); rol = [(735+r*math.cos(t), 1219+r*math.sin(t)) for i in range(30) for t in [2.4+i*.3] for r in [6.6-i*.18]]; G = [groef_(rol, 1.2), groef_(vloei([(700, 1231), (740, 1236), (790, 1226), (826, 1212)], 5), 1.2), groef_(vloei([(690, 1246), (740, 1246), (796, 1238), (822, 1226)], 5), 1.2), groef_(vloei([(752, 1228), (780, 1212), (806, 1196)], 5), 1.2), groef_(vloei([(662, 1262), (672, 1252), (686, 1246)], 5), 1.2)]
    ogen = unary_union([kiem(x, y, 2.6) for x, y in ((681, 1246), (719, 1240), (799, 1201))]); G = unary_union(G); ri = ((362, 1340), (645, 1258))
    plank_(g, v.difference(ogen), 22, 10, ri, G, 1.3); plank_(g, keer(v.difference(ogen), c), 11.6, 10, ((c*2-362, 1340), (c*2-645, 1258)), keer(G, c), 1.3)
    boven = om_as(c, [(0, 1140), (5, 1150), (9, 1153), (17.6, 1154.6), (17.4, 1165.6), (25.4, 1169.6), (25.4, 1179.4), (21, 1181.6), *vloei([(28, 1186.6), (31.6, 1196), (31, 1204.6), (25.4, 1212.6)], 3), (31, 1218), (30.4, 1229.6), (27.4, 1231), (27.4, 1234.6), (30.6, 1236), (30.6, 1290)]); onder = om_as(c-1, [(30, 1280), (30, 1348), (25.4, 1352), (30.6, 1359.6), (25, 1365.6), (30, 1372), (24.6, 1384), (27.4, 1391), (20, 1393), (12.6, 1404.6), (0, 1419)])
    krul = [groef_([(c+k*(16.4+r*math.cos(t)), 1200+r*math.sin(t)) for i in range(26) for t in [.4+i*.34] for r in [11.4-i*.32]], 1.4) for k in (-1, 1)]; lijn_ = [groef_(vloei([(c+k*x, y) for x, y in P], 4), 1.3) for k in (-1, 1) for P in ([(4.6, 1216), (4, 1196), (10, 1180), (10, 1166)], [(6, 1226), (18, 1222), (28, 1222)], [(8, 1332), (9, 1360), (14, 1384), (6, 1398)], [(20, 1330), (20, 1350), (16, 1364)])]
    gat = unary_union([kiem(c, 1169, 2.4), *[kiem(c-1+k*14.6, 1384, 2.4) for k in (-1, 1)], kiem(c-1, 1396, 2.6)]); plank_(g, boven.union(onder).difference(gat), 1.2, 10, STAAND, unary_union([*krul, *lijn_, box(c-31, 1231, c+31, 1234.6)]), 1.4)
    g.knop(c-1.4, 1283, 7, 'r1.6 o3.4+4.6', 22, HOUT)


# ---- 13: twee paardenkoppen op de kruising van de windveren ----
def fig_13(g):
    c = 987.8; h = Helling(c, 1167.6, 1.33); T = (124, 127); v = acro_(B_149, 'f13', (905, 1086, 1070, 1276), half=1, dun=99, weg=[[(981, 1060), (995.4, 1060), (995.4, 1100), (1003, 1097), (1003, 1086), (972, 1086), (972, 1097), (981, 1100)]], lijn=[[(980, 1112), (982, 1128), (994, 1128), (996, 1112)], [(908, 1268.6), (961, 1272)], [(1012, 1273), (1068, 1273)]])
    draai_as(g, c, [(.7, 1003), (3, 1006.6), (4.4, 1011), (2.5, 1014.6), (3.2, 1043), (4.2, 1054.6), (5.5, 1055.4), (8.5, 1058), (10.6, 1061), (10.6, 1066), (8.8, 1068.6), (9, 1073.6), (10.8, 1076.2), (6.5, 1078.6), (5, 1081), (6.5, 1084), (4.8, 1086), (8, 1088.6), (4.8, 1090.6), (4.8, 1092), (12.2, 1095.8), (14.2, 1098), (10, 1100.4), (7.4, 1102), (7.4, 1140)])
    a = v.centroid.x; v = v.difference(box(a-7.8, 0, a+7.8, 1132)); G = []
    for k in (-1, 1):
        x = a+k*22; m = lambda P: [(a+k*q, y) for q, y in P]; G += [kiem(x, 1159.6, 11.4, 10).difference(kiem(x, 1159.6, 10, 10)), kiem(x, 1159.6, 6, 8), groef_(m(vloei([(12, 1112), (20, 1105), (32, 1103), (40, 1108)], 4)), 1.1), groef_(m(vloei([(8, 1128), (14, 1118), (24, 1112)], 4)), 1.1), groef_(m([(36, 1100), (39, 1104)]), 1.2), kiem(a+k*45, 1112, 1.6), groef_(m([(52, 1121), (57, 1124)]), 1.2)]
        G.append(groef_([(a+k*(37.6+r*math.cos(t)), 1188+r*math.sin(t)) for i in range(26) for t in [-2.6+i*.33] for r in [8-i*.24]], 1.3)); G += [kiem(a+k*31.6, 1247, 6.4).difference(kiem(a+k*31.6, 1247, 4.6)), kiem(a+k*31.6, 1247, 2)]
    G += [lens((a, 1150), (a, 1133), 5)]+[lens((a+k*2, 1150), (a+k*q, y), 4) for k in (-1, 1) for q, y in ((10, 1138), (9, 1149))]; plank_(g, v, 4, 10, STAAND, unary_union(G), 1.3)
    h.lijst(g, 'r2.6+2.4 r1.4-1.4 r3+.6 r1.4-1.4 r2.6+0', T, 8, 5); [plank_(g, h.band(24, 27.4, t-22, k).intersection(v.buffer(.2)), 6, 3, h.ri(k)) for k, t in zip((-1, 1), T)]; g.knop(a, 1206.6, 8, 'r1.4 o2.4+2.2 r1.6 o3-1', 4, HOUT)
    [g.knop(a+k*22, 1159.6, 4.4, 'k4.4+3', 3, HOUT) for k in (-1, 1)]; h.dak(g, T, 6, -60)


# ---- 14: een makelaar met een zonnerad ----
def fig_14(g):
    c, U = 167.4, 14.; x, y = 169.2, 1296.; n = 18; h = Helling(c, 1476, 1.05)
    rad = Polygon([w for i in range(n) for t in [2*math.pi*(i+.5)/n] for w in ((x+38.6*math.sin(t), y-38.6*math.cos(t)), *[(x+r*math.sin(t+e*2*math.pi/n), y-r*math.cos(t+e*2*math.pi/n)) for e, r in ((.25, 35.4), (.5, 34.6), (.75, 35.4))])]); punt = [Polygon([(x+q*math.sin(t+e), y-q*math.cos(t+e)) for q, e in ((23.4, 0), (12.6, .34), (11.4, 0), (12.6, -.34))]) for t in (math.pi*i/4 for i in range(8))]
    voet = om_as(x, [(14, 1322), (13, 1328), (9.6, 1332), (9.4, 1337.4)]); plank_(g, rad.union(voet).difference(unary_union(punt)), 4, 8, STAAND, kiem(x, y, 29.4, 16).difference(kiem(x, y, 27.6, 16)).union(kiem(x, y, 25.6, 16).difference(kiem(x, y, 24.4, 16))), 1.2)
    for a in (1, -1): plank_(g, kiem(x, y, 11.2, 12), 5.6 if a > 0 else -3.9, 1.7, STAAND, kiem(x, y, 8, 10).difference(kiem(x, y, 6.4, 10)), .9)
    g.knop(x, y, 4, 'k3+2', 5.6, HOUT)
    acht(g, c+1, [(9.4, 1336.6), (7, 1339), (6.8, 1341.4), (8.8, 1344), (13.8, 1345), (15, 1349), (20.6, 1351), (20.6, 1353), (15.2, 1360), (13.6, 1363.4), (11, 1364.6), (13.6, 1366), (14.2, 1368), (14, 1371.4), (11.2, 1373), (10.2, 1377), (10.2, 1404.6), (14.6, 1406), (13, 1408.4), (12.8, 1410), (16.2, 1412), (14.8, 1414.4), (13.2, 1416), (15, 1419), (19, 1421), (29, 1423.6), (30.2, 1425.4), (28.6, 1426.6),
                    (30.4, 1430), (28, 1433), (19.8, 1434.4), (15.5, 1436), (12.5, 1440.6), (15.5, 1445), (14, 1447), (11.5, 1448), (12, 1452), (17, 1455), (17, 1458.4), (14, 1460), (14, 1462)])
    hout_(g, box(c-14.4, 1461, c+14.4, 1584), U, -14, ri=STAAND, mat=HOUT); plank_(g, om_as(c-.6, [(14, 1550), (16.4, 1551), (18, 1554), (25, 1557.4), (29.2, 1559.6), (26, 1564), (18.8, 1566), (18.5, 1569), (20, 1571), (17, 1575), (17, 1584)]).difference(box(c-14.4, 0, c+14.4, 1999)), 8, 16, STAAND)
    a = c; plank_(g, box(a-16, 1489.6, a+16, 1517.6), U+2, 2); piramide(g, box(a-13.4, 1492, a+13.4, 1515.2), U+2, 9, HOUT)
    # de klampen: een omlijst vierkant met een schuine opening, en een trap die op de windveer uitloopt
    for k in (-1, 1):
        m = lambda P: Polygon([(c+k*q, w) for q, w in P]).buffer(0); v = m([(14.5, 1477), *vloei([(17, 1477.4), (23, 1476.6), (28, 1472.6), (29.4, 1468)], 3), (29.4, 1449.4), (69.4, 1449.4), (69.4, 1489.6), (54.6, 1489.6), (54.6, 1494), *vloei([(46, 1494), (36.6, 1496.4), (33.4, 1503), (37, 1509.6), (46, 1511)], 3), *vloei([(50, 1513), (52.4, 1519), (51, 1525), (54.6, 1529)], 3), (54.6, 1547), (71.4, 1547), (71.4, 1565.4), (89, 1565.4), (89, 1582), (72, 1582), (17.4, 1530), (14.5, 1530)])
        gat = m([(42, 1477.6), (46.4, 1466.4), (54, 1466), (54, 1475.6), (48, 1476)]); lijst = m([(29.4, 1449.4), (69.4, 1449.4), (69.4, 1489.6), (62.4, 1489.6), (62.4, 1456.4), (36.4, 1456.4), (36.4, 1468), (29.4, 1468)]); plank_(g, v.difference(gat).difference(lijst), 3, 8, STAAND)
        plank_(g, lijst, 5.6, 10.6); plank_(g, lijst.buffer(-2.2, join_style=2), 6.8, 1.2)
    for k in (-1, 1): plank_(g, h.v(box(20, 15, 150, 36), k).intersection(h.zij(k)).intersection(box(0, 1530, 999, 1586)).difference(box(c-14.4, 0, c+14.4, 1999)), 8, 7, h.ri(k)); plank_(g, h.v(box(60, 0, 150, 24), k).intersection(h.zij(k)).intersection(box(0, 1530, 999, 1586)), -5.4, 5, h.ri(k))
    h.dak(g, (146, 146), -10.6, -60, w=5)


# ---- 15: het uiteinde van een windveer ----
def fig_15(g):
    v = acro_(B_149, 'f15', (276, 1414, 558, 1524), dun=99, gat=[(326, 1503)]); G = [groef_(vloei(P, 5), 1.3) for P in ([(322, 1497), (340, 1494), (356, 1490), (374, 1484)], [(346, 1484), (366, 1478), (384, 1470), (398, 1464)], [(392, 1488), (408, 1484), (426, 1484), (440, 1480)], [(398, 1498), (414, 1500), (430, 1494)], [(424, 1458), (436, 1458), (446, 1454)], [(334, 1514), (342, 1506), (352, 1500)])]
    G += [groef_([(469+r*math.cos(t), 1490+r*math.sin(t)) for i in range(18) for t in [1+i*.36] for r in [6-i*.24]], 1.2), groef_([(287+r*math.cos(t), 1495+r*math.sin(t)) for i in range(14) for t in [-1.6-i*.36] for r in [5-i*.24]], 1.1)]; plank_(g, v.difference(kiem(443.4, 1466.6, 2.6)), 10, 20, ((440, 1484), (540, 1455)), unary_union(G), 1.5)


@blad(B_149, 'Top-versieringen', (-26, 10), 1653)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9, fig_10, fig_11, fig_12, fig_13, fig_14, fig_15): f(g)
