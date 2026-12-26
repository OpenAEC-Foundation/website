"""Gugel, plaat IV.52: vogelhuizen en duivenhuizen. Een groot vogelhuis met een kruisdak, een omgang en een duiventil erop (met plattegrond en
doorsnede), een vogelhuis onder een vrij spant, een duiventil op een zadeldak, een duivenhuis op een paal, een vogelhuis in twee verdiepingen
en een voederhuisje op een paal. Alles staat rondom af; de zeshoekige en achthoekige huisjes volgen de verkorting van de zijvlakken op de plaat."""
from shapely.affinity import scale as schaal_
from i_189_wijnhuis_en_laiterie import *
from gevel import poort, cirkelboog, leden_neg
from loof import bol, bloemblad

B_190 = '224L'
ZES, ACHT = tuple(range(0, 360, 60)), tuple(range(0, 360, 45))
tg = lambda n: math.tan(math.pi/n)


# --- Hulpen ----------------------------------------------------------------------------------
def om_as(c, u, a):
    """Rekent (zijwaarts, afstand tot de as) aan de zijde met hoek a om naar (x, uit)."""
    t = math.radians(a); p, s = math.cos(t), math.sin(t); return lambda x, d: (c+x*p+d*s, u+d*p-x*s)


def schulprand(h, x0, x1, y0, y1, n, u, dik=1.6, mat=HOUT, op=0, spits=0., gat=1, lang=0.):
    """Een plank met n uitgezaagde schulpen langs de onderkant (of met `op` de bovenkant) en een gaatje boven elke insnijding."""
    s = (x1-x0)/n; r = s*.47; w = y1-y0; ym = max(y1-(lang or r)-spits, y0+w*.3); T = [box(x0, y0, x1, ym)]
    for i in range(n):
        m = x0+(i+.5)*s; T.append(schaal_(Point(m, ym).buffer(r, 6), 1, (y1-spits-ym)/r, origin=(m, ym)))
        if spits: T.append(Polygon([(m-r*.5, y1-spits*1.6), (m, y1), (m+r*.5, y1-spits*1.6)]))
    q = unary_union(T); G = [Point(x0+i*s, ym-r*.1).buffer(s*.17, 4) for i in range(1, n)] if gat else []; q = q.difference(unary_union(G)) if G else q
    if op: q = schaal_(q, 1, -1, origin=(0, (y0+y1)/2))
    for d in delen(q): bk(h, d, u, u-dik, mat)


def gaas(h, v, steek, u, dik=.45, mat=STAAL):
    """Vlechtwerk van dun draad, schuin in twee richtingen achter elkaar."""
    q = h.vorm(v); x0, y0, x1, y1 = q.bounds; w, l = x1-x0, y1-y0
    for k in (0, 1):
        t = -l
        while t < w:
            L = LineString([(x0+t, y1), (x0+t+l, y0)] if k else [(x0+t, y0), (x0+t+l, y1)]).intersection(q); t += steek
            for d in getattr(L, 'geoms', [L]): d.length > 1 and bk(h, d.buffer(dik/2, cap_style=2), u-k*dik, u-(k+1)*dik, mat, klein=.05)


GOLF = vloei_6([(0, 0), (.06, .42), (.3, .86), (.62, 1), (.9, .84), (.93, .56), (.76, .44), (.68, .58), (.56, .5), (.6, .26), (.84, .12), (1.04, .1), (1.04, 0)], 3)


def golfkam(h, A, B, n, hoog, u, dik=2.4, mat=HOUT):
    """Een kam van omslaande golfjes op de lijn van A naar B, met de koppen in de richting van B."""
    l = math.dist(A, B)/n; a = math.atan2(B[1]-A[1], B[0]-A[0]); p, s = math.cos(a), math.sin(a); k = 1 if B[0] > A[0] else -1; f = lambda t, v: (A[0]+t*l*p+v*hoog*s*k, A[1]+t*l*s-v*hoog*p*k)
    for i in range(n): bk(h, Polygon([f(t+i, v) for t, v in GOLF]).buffer(0), u, u-dik, mat); h.knop(*f(i+.72, .72), hoog*.13, 'k1+.8', u, mat)


def hanger(h, x, y, r, l, u=0., mat=HOUT):
    """Een gedraaide hangende knop onder een hoek, van y naar beneden."""
    hals(h, x, u, [(.3, y+l), (r*.55, y+l*.86), (r*.34, y+l*.74), (r, y+l*.56), (r*.5, y+l*.36), (r*.9, y+l*.26), (r*.9, y)], mat, 2)


def piek(h, x, y, r, l, u=0., mat=HOUT):
    """Een klein pinakel van y naar boven."""
    hals(h, x, u, [(r, y), (r, y-l*.1), (r*.45, y-l*.2), (r*.85, y-l*.38), (r*.4, y-l*.52), (.25, y-l)], mat, 2)


def vogeltje(g, x, y, s, u=0., a=1., mat=N):
    """Een zittende duif op (x, y), de kop naar rechts (s = 1) of links."""
    bol(g, x, y-4.4*a, 5*a, 4.6*a, 4.6*a, s*28, 2.6*a, u, 0, mat); bol(g, x+s*2.2*a, y-9.4*a, 3.2*a, 1.7*a, 1.7*a, 0, 1.7*a, u, 0, mat); bk(g, [(x+s*3.4*a, y-10*a), (x+s*5.6*a, y-9*a), (x+s*3.4*a, y-8.6*a)], u+.5, u-.5, GEEL, klein=.05)
    bk(g, [(x-s*1.4*a, y-3*a), (x-s*5.6*a, y+3.4*a), (x-s*3.6*a, y+4*a), (x+s*.4*a, y-1.6*a)], u+.8, u-.8, mat)
    for d in (-.8, .8): stok(g, (x+d*a, u, y-1.6*a), (x+d*a, u, y), .3, .3, STAAL)


def wandplank(h, v, b, u, dik=2., mat=HOUT, gaten=()):
    """Een beschot van staande delen in het vlak v, met openingen."""
    q = h.vorm(v)
    for w in gaten: q = q.difference(h.vorm(w))
    x0, y0, x1, y1 = q.bounds; n = max(1, round((x1-x0)/b)); s = (x1-x0)/n
    for i in range(n):
        for d in delen(q.intersection(box(x0+i*s+.25, y0, x0+(i+1)*s-.25, y1))): d.area > .4 and bk(h, d, u, u-dik, mat)
    bk(h, q, u-.6, u-dik-.4, mat)


# --- Fig. 1: het grote vogelhuis ---------------------------------------------------------------
C1, D1 = 562., -92.                                                     # de as van het vogelhuis
KRUIS = lambda a, b: box(-a, -b, a, b).union(box(-b, -a, b, a))


def helft(h, deel):
    """Tekent stukken alleen aan de kant `deel` (-1, 0 = heel, 1) van het midden."""
    K = None if not deel else box(0, 0, 999, 9e3) if deel > 0 else box(-999, 0, 0, 9e3)
    def P(v, u0, u1, mat=HOUT, gaten=()):
        for d in delen(h.vorm(v) if K is None else h.vorm(v).intersection(K)): bk(h, d, u0, u1, mat, gaten)
    return P, [s for s in (-1, 1) if not deel or s == deel]


def vak_s(s, a, e, y0, y1):
    """Een rechthoek van a tot e aan de kant s van het midden."""
    return box(min(s*a, s*e), y0, max(s*a, s*e), y1)


def arm_1(h, deel=0):
    """De kop van een arm van het kruis: twee vensters met gaas tussen de stijlen, met een lijst en een schulprand erboven."""
    P, K = helft(h, deel); P((-47, 372, 47, 378), 1, -9); P((-47, 471, 47, 476), 2, -6); P((-37, 378, 37, 386), -3, -5); P((-39, 388.6, 39, 391), 5, -5); P((-38, 391, 38, 394), 3, -5); P((-37, 394, 37, 399), 0, -5); P((-4, 399, 4, 471), 0, -5); P((-3, 416, 3, 424), 1.6, -1)
    for s in K:
        P(vak_s(s, 37, 47, 378, 471), 0, -4); schulprand(h, min(s*.2, s*38), max(s*.2, s*38), 383, 388.6, 5, 4)
        for y in (399, 431, 442): P(vak_s(s, 36.4, 47.6, y, y+2.4), 1.4, -1)
        o = vak_s(s, 6.5, 32, 402, 468).difference(unary_union([Point(s*x, 402).buffer(5.4, 6) for x in (6.5, 32)])); P(vak_s(s, 4, 37, 399, 471), -.8, -4.6, HOUT, [o])
        gaas(h, o, 5, -2.8); kruisjes(h, min(s*6.5, s*32), max(s*6.5, s*32), 450, 468, 2, 1.7, -1.4, 1.2); P(vak_s(s, 6.5, 32, 448, 450), -1.2, -2.6)


def hoek_1(h, K=(-1, 1)):
    """De korte zijwand van een arm in de inspringende hoek: drie gepleisterde vakken in een raam."""
    for s in K:
        a, e = sorted((s*48, s*63.6)); G = [(a+3, y0, e-3, y1) for y0, y1 in ((381, 398), (402.6, 430), (434.6, 441), (445.6, 470))]; bk(h, (a, 372.4, e, 475.6), 0, -4, HOUT, G); bk(h, (a+2, 380, e-2, 471), -1.4, -3.4, WIT)
        for y in (398.8, 430.8, 441.8): bk(h, (a+.4, y, e-.4, y+2.8), 1, -.6)


def voet_1(h, deel=0):
    """De onderbouw onder de vloer: gepleisterde vakken met twee deurtjes van schuine planken."""
    P, K = helft(h, deel); P((-47, 507, 47, 526), -1, -4, NOTEN); P((-47, 524, 47, 527), .6, -4); P((-47, 554, 47, 558), 1.4, -4); P((-4, 527, 4, 554), 0, -4)
    for s in K:
        o = vak_s(s, 8, 32, 527, 554); P(vak_s(s, 37, 47, 527, 554), 0, -4); schuin_delen(h, o, 6.4, -s, -.8, 1.6); P(vak_s(s, 4, 37, 527, 554), -.4, -3.6, HOUT, [o])


def hoekvoet_1(h, K=(-1, 1)):
    for s in K: a, e = sorted((s*48, s*63.6)); bk(h, (a, 507, e, 558), 0, -4, HOUT, [(a+3, 511, e-3, 553)]); bk(h, (a+2, 510, e-2, 554), -1.4, -3.4, WIT)


def omgang_1(h, deel=0, knop=0):
    """Het hek van de omgang langs een arm, met de stijlen door tot op de treden."""
    X = [x for x in (-70, -35, 0, 35, 70) if not deel or x*deel >= 0]
    for x in X:
        bk(h, (x-3.2, 473, x+3.2, 549), 0, -6.4); bk(h, (x-4.4, 548, x+4.4, 558), 1.2, -7.6, N); bk(h, (x-4, 508, x+4, 511), .8, -7.2); bk(h, (x-3.8, 470.6, x+3.8, 473.4), .6, -7)
        if knop: hals(h, x, -3.2, [(3.4, 470.6), (1.2, 468), (2.8, 465), (.3, 461)], HOUT, 2)
        else: bk(h, (x-2.6, 469.4, x+2.6, 470.6), -.6, -5.8)
    for a, e in zip(X, X[1:]): hek(h, a+3.2, e-3.2, 476, 500, 6, 1.9, -3.2, 4.4, 3)


def hekhoek_1(h, K=(-1, 1)):
    for s in K: hek(h, min(s*72, s*82), max(s*72, s*82), 476, 500, 2, 1.9, -2.6, 4.4, 3)


SCHOOR = Polygon([(-1, 376), (27, 376), (27, 379), *vloei_6([(26, 380), (21, 384), (20, 388), (13, 390), (10, 396), (4, 399), (3, 404)], 3), (-1, 406)]).buffer(0)


def schoor_1(h, K=(-1, 1)):
    """De gezwenkte schoren onder het overstek, op de hoekstijlen van een arm."""
    for s in K: dwars_h(h, s*42, lambda d: bk(d, SCHOOR, 2.4, -2.4, HOUT, [Polygon([(4, 379.6), (17, 379.6), (12, 385), (4, 391)]).buffer(-.8).buffer(.8)])); bk(h, (s*42-2.6, 372, s*42+2.6, 376.4), 29, -3)


def kopgevel_1(h):
    """De windveren aan het eind van een dakarm, met een piek in de top en gezwenkte punten aan de voet."""
    veer_h(h, [(-64, 373.4), (0, 338), (64, 373.4)], 5.4, 1.4, -1.4); bk(h, vloei_6([(-3, 341), (-2, 334), (0, 326), (2, 334), (3, 341), (2, 352), (0, 358), (-2, 352), (-3, 341)], 3), 2.4, -2.2)
    for s in (-1, 1): bk(h, vloei_6([(s*60, 370), (s*65, 366), (s*66, 372), (s*64, 384), (s*62, 379), (s*58, 376), (s*60, 370)], 3), 2.4, -2.2)


def timpaan_1(h):
    bk(h, [(0, 342), (-56, 373), (56, 373)], -.6, -4); snijwerk(h, B_190, 'timpaan', (525, 349, 601, 370.6), 3.4, 1.6, [(562, 350.4), (524, 370.6), (602, 370.6)], dx=-C1); veer_h(h, [(-45, 371), (0, 346), (45, 371)], 3, 4.6, -.4); bk(h, (-48, 370, 48, 373), 4.8, -4)


def kruisdak_1(g, C, U, hoeken, half=0):
    """Vier zadeldaken op een kruis, die elkaar in de kilgoten ontmoeten."""
    for a in hoeken:
        f = om_as(C, U, a)
        for s in (-1, 1) if not half or a == 180 else (1,) if a == 90 else (-1,):
            b = f(s, 0); dakschild(g, [(*f(0, 0), 338), (*f(0, 95), 338), (*f(s*62, 95), 372), (*f(s*62, 62), 372)], 7, 5, LEI, 'recht', 2.2, buiten=(b[0]-C, b[1]-U), beschot=HOUT)
            wandvlak(g, f(s*42, 46), f(s*42, 92), lambda h, L: bk(h, (0, 361.6, L, 366), 2.4, -2.4))
        stok(g, (*f(0, 20), 337.4), (*f(0, 95.6), 337.4), 1.5, 1.5, LOOD)


def lantaarn_1(h, deel=0):
    """Een zijde van de duiventil op het dak: een vlieggat in een paneel tussen twee stijlen."""
    P, K = helft(h, deel); o = (-4.4, 293, 4.4, 307); P((-16, 268, 16, 351), -1, -3, WIT, [o]); P((-22.4, 319, 22.4, 322), 1.6, -3); P((-16, 268, 16, 272), .6, -3); P((-16, 283, 16, 286), 0, -3); P((-7, 290, 7, 310), 1, -2.6, HOUT, [o]); P((-8.6, 309, 8.6, 311), 5.4, -2); P((-1.6, 322, 1.6, 351), 0, -3); P((-22.4, 336, 22.4, 338), .8, -3)
    for s in K: P(vak_s(s, 15.6, 21.4, 266, 319), 0, -4); P(vak_s(s, 15.6, 21.8, 322, 352), .4, -4)


def top_1(g, C, U, half=0):
    P = [(4, 247), (12, 250.6), (24, 256.6), (40, 263.4)]
    if half:
        for (a, y0), (e, y1) in zip(P, P[1:]):
            dakschild(g, [(C-a, U-a, y0), (C+a, U-a, y0), (C+e, U-e, y1), (C-e, U-e, y1)], 5, 4, vorm='rond', dik=1.4, buiten=(0, -1), beschot=HOUT)
            for s in (-1, 1): dakschild(g, [(C+s*a, U, y0), (C+s*a, U-a, y0), (C+s*e, U-e, y1), (C+s*e, U, y1)], 5, 4, vorm='rond', dik=1.4, buiten=(s, 0), beschot=HOUT)
    else:
        Q = [(r, r, y) for r, y in P]; leidak(g, C, Q, 5, 4, 'rond', u=U); dakrib(g, C, Q, .8, u=U); romp(g, C, 4, [(39, 263.4), (40.6, 264), (40.6, 265.4), (22, 268)], HOUT, u=U)
        straal(g, C, lambda h: bk(h, vloei_6([(51, 266), (53, 262), (58, 256), (59, 266), (58.6, 277), (54, 270), (51, 266)], 3), .8, -.8), u=U)
    wanden(g, C, 40, lambda h: schulprand(h, -39, 39, 264, 271, 15, 0, 1.4), (180,) if half else (0, 90, 180, 270), U)
    hals(g, C, U, [(5.4, 249), (5, 246.6), (2.6, 245), (6, 243.6), (6, 241.6), (2.2, 240), (3.6, 236), (2.8, 230), (1.2, 221), (.3, 198)], LOOD, 2)


def boom_1(g, C, U, y0, y1):
    """De middenstijl met de zitstokken voor de vogels."""
    bk(g, (C-3.4, y0, C+3.4, y1), U+3.4, U-3.4)
    for y, a, e in ((399.6, -40, -3), (399.6, 3, 42), (419, -28, -3), (435.4, 3, 20), (451, -38, -3), (451, 3, 36), (476, -26, -3)): stok(g, (C+a, U, y), (C+e, U, y), 1, 1, HOUT)
    for y, l in ((408, 36), (428, 30), (460, 34)): stok(g, (C, U-l, y), (C, U-3, y), 1, 1, HOUT)


def vogelhuis_1(g, C, U, half=0):
    """Het vogelhuis op zijn treden; met `half` alleen de achterste helft, voor de doorsnede."""
    H4 = ((180, 0), (90, 1), (270, -1)) if half else ((0, 0), (90, 0), (180, 0), (270, 0)); M = lambda v: schuif_(v.intersection(box(-999, 0, 999, 999)) if half else v, 0, -U)
    for a, d in H4:
        K = (d,) if d else (-1, 1); W = lambda U_, doe: wanden(g, C, U_, doe, (a,), U)
        W(64, lambda h: arm_1(h, d)); W(48, lambda h: hoek_1(h, K)); W(64, lambda h: voet_1(h, d)); W(48, lambda h: hoekvoet_1(h, K)); W(88, lambda h: omgang_1(h, d, half)); W(72, lambda h: hekhoek_1(h, K)); W(64, lambda h: schoor_1(h, K)); W(21.4, lambda h: lantaarn_1(h, d))
        if not d: W(93.4, kopgevel_1); W(64, timpaan_1)
    kruisdak_1(g, C, U, [a for a, _ in H4], half); top_1(g, C, U, half); vloer_47(g, M(KRUIS(90, 74)), 500.4, 507, C, HOUT)
    for r, y0, y1 in ((132, 558, 565), (144, 565, 571.4), (155, 571.4, 578.4), (167, 578.4, 586)):
        vloer_47(g, M(box(-r, -r, r, r)), y0+.2, y1, C, N)
        if not half: ringlijst(g, M(box(-r, -r, r, r)), [(.6, y0), (1.4, y0+.5), (1.4, y0+2), (0, y0+2.6)], N, 5, C)
    for s in (-1, 1): stok(g, (C+s*21, U, 301.4), (C+s*54, U, 301.4), 1.1, 1.1, HOUT); bk(g, [(C+s*21, 302), (C+s*30, 302), (C+s*21, 310)], U+.8, U-.8)
    if not half: ringlijst(g, M(KRUIS(90, 74)), [(.4, 500), (3, 500.6), (3, 503.4), (1.6, 504), (1.6, 507), (-1, 508)], HOUT, 6, C); boom_1(g, C, U, 340, 501)


def fig_1(g): vogelhuis_1(g, C1, D1)


# --- Fig. 1a en 1b: de plattegrond en de doorsnede ------------------------------------------------
def fig_1a(g):
    c, m = 883.4, 339.; q = lambda a, b: schuif_(KRUIS(a, b), c, m); R, I = q(44, 35.6), q(32.4, 24); P = lambda x, y, r, u0, u1, mat=HOUT: bk(g, (c+x-r, m+y-r, c+x+r, m+y+r), u0, u1, mat)
    for i, (r, k) in enumerate(((83.4, 82), (77.6, 76.6), (71.6, 71.2), (65.8, 65.4))): bk(g, (c-r, m-k, c+r, m+k), 2.4*(i+1), 0, N)
    bk(g, R, 11, 0, HOUT); bk(g, R.difference(R.buffer(-2.8, join_style=2)), 15, 10.6, HOUT); bk(g, I.difference(I.buffer(-3, join_style=2)), 22, 10.4, WIT)
    for s in (-1, 1):
        for t in (-1, 1):
            for a, b in ((42.4, 34), (42.4, 17), (34, 42.4), (17, 42.4)): P(s*a, t*b, 1.8, 19, 10.8)
            for a, b in ((30.8, 22.4), (22.4, 30.8), (22.4, 22.4)): P(s*a, t*b, 2.2, 25, 10.2)
        P(s*42.4, 0, 1.8, 19, 10.8); P(0, s*42.4, 1.8, 19, 10.8); P(s*30.8, 0, 2, 24, 10.2); P(0, s*30.8, 2, 24, 10.2)
        for i in range(-3, 4): bk(g, (c+i*5.6-1.8, m+s*23.4-1, c+i*5.6+1.8, m+s*23.4+1), 11.6, 10.8, NOTEN); bk(g, (c+s*23.4-1, m+i*5.6-1.8, c+s*23.4+1, m+i*5.6+1.8), 11.6, 10.8, NOTEN)
    P(0, 0, 3, 30, 10)


def fig_1b(g):
    c = 243.; h = Gevel(g.b, g.H-332, g.k); vogelhuis_1(h, c, 0, 1); G = lambda v, u0=0., u1=-4., mat=KOPS: bk(h, v, u0, u1, mat)
    def T(x0, y0, x1, y1, u0=0., u1=-4., mat=KOPS):
        for s in (-1, 1): G((min(c+s*x0, c+s*x1), y0, max(c+s*x0, c+s*x1), y1), u0, u1, mat)
    for v in ((60.6, 376, 65.8, 499.6), (4, 366, 95, 370.6), (21.4, 337, 90, 341), (90, 337, 93.2, 366)): T(*v)              # stijlen, trekbalk en nok in de snede
    for v in ((62, 341, 66, 366), (27, 341, 31.6, 366), (4, 371, 95, 376), *[(4, y, 17, y+3.4) for y in (268, 282, 307.6, 321.6)]): T(*v, u0=-.6, mat=HOUT)
    T(17, 268, 21.4, 337, .4); T(59.6, 470.6, 66.8, 473.4, 1); T(66.4, 502.6, 97, 507.4, .4); T(4, 499.8, 66, 503); T(85, 473, 91, 548.6); T(83.6, 548.6, 92.4, 558, 1, mat=N)
    for s in (-1, 1):
        bk(h, [(c+s*4, 257), (c+s*40, 269.4), (c+s*39, 272), (c+s*4, 260.4)], .2, -3, KOPS); bk(h, [(c+s*22, 272), (c+s*31, 272), *[(c+s*x, y) for x, y in vloei_6([(31, 273), (25, 277), (22, 285)], 3)]], -.4, -2.4); stok(h, (c+s*21, 0, 301.4), (c+s*54, 0, 301.4), 1.1, 1.1, HOUT)
        for a, e in ((66, 92), (4, 18)): bk(h, Polygon([(c+s*a, 376), (c+s*e, 376), *[(c+s*(a+(e-a)*p), 376+q) for p, q in vloei_6([(.9, 3), (.72, 6), (.66, 11), (.36, 14), (.26, 22), (.05, 26)], 3)], (c+s*a, 406)]), -.2, -3.4)
        hals(h, c+s*88, -3, [(4.2, 473), (4.2, 470.6), (1.4, 468), (3, 465), (.3, 461)], HOUT, 2)
    T(55, 503.4, 70, 517, mat=N); T(58, 517, 68.6, 560.6, mat=HOUT); T(55, 561, 70, 581, .4, mat=N); T(51.6, 581, 73, 597, .4, -20, N); G((c-10, 560, c+10, 579.6), -.2, -14, N); boom_1(h, c, -3.6, 256, 578)
    for i, (a, y) in enumerate(((129, 567), (139, 574), (151, 581), (163, 586.6))): G((c+113, y, c+a, 592), 1.2-.3*i, -8+.3*i, N)
    G((c-140, 566, c-117, 590), 1, -8, N); r = random.Random(5)
    for _ in range(64):                                                   # de hoop stenen om de voet van de middenstijl
        a = r.random()**.8; w = 3+3*r.random(); bol(h, c+r.choice((-1, 1))*(5+a*44), 558-48*(1-a)**1.5*r.random(), w*2.4, w*.8, w*.7, r.random()*50-25, 4, -5-r.random()*8, 0, N)
    for x, y, s in ((203, 301, -1), (281, 301, 1), (214, 398.6, -1), (268, 398.6, 1), (229, 418, -1), (256, 434.4, 1), (264, 434.4, 1), (212, 450, -1), (226, 450, 1), (224, 475, -1)): vogeltje(h, x, y-1, s, -3.6 if y > 390 else 0, 1.05)


# --- Fig. 2: het vogelhuis onder het vrije spant ----------------------------------------------------
C2, U2, KG, HD = 285., -125., 94/197, 97/140                              # hart, diepte van de grote nok en de hellingen van topgevel en hoofddak
y2 = lambda x, p=0.: 198+abs(x-C2)*KG+p


def dak_2(g):
    m = lambda x: U2+(y2(x)-195)/HD; U = 46
    for s in (-1, 1): dakschild(g, [(C2, U, 198), (C2+s*197, U, 292), (C2+s*197, m(C2+197), 292), (C2, m(C2), 198)], 9, 7, LEI, 'recht', 2.6, buiten=(s, 0), beschot=HOUT)
    dakschild(g, [(92, U2, 195), (470, U2, 195), (470, m(470), y2(470)), (C2, m(C2), 198), (92, m(92), y2(92))], 9, 7, LEI, 'recht', 2.6, buiten=(0, 1), beschot=HOUT); dakschild(g, [(92, U2, 195), (470, U2, 195), (470, U2-140, 292), (92, U2-140, 292)], 9, 7, LEI, 'recht', 2.6, buiten=(0, -1), beschot=HOUT)
    stok(g, (91, U2, 194), (471, U2, 194), 2.2, 2.2, LOOD); stok(g, (C2, U2, 197), (C2, U+1, 197), 1.6, 1.6, LOOD)
    for x in (104, 128, 442, 462): dwars_h(g, x, lambda d: [bk(d, LineString([(U2, 200), (U2+s*132, 200+132*HD)]).buffer(2.6, cap_style=2), 2.4, -2.4) for s in (1, -1)])   # sporen en gordingen onder het hoofddak
    for u in (-6, -244): lig(g, 98, 464, u+3, u-3, 195+abs(u-U2)*HD+7, 195+abs(u-U2)*HD+13)


def zijkant_2(h, top):
    """Een zijgevel onder het hoofddak: beschot, stijlen en regels, met een venster."""
    wandplank(h, [(6, 487), (6, top(6)), (125, top(125)), (244, top(244)), (244, 487)], 11, -2, gaten=[(107, 393, 143, 439)]); venster_h(h, (106, 392, 144, 440), 2, 3, -.6, 5, 3, 1.4)
    for y in (292, 372, 478): bk(h, (6, y, 244, y+8), 0, -6)
    for x in (66, 125, 184): bk(h, (x-5, 300, x+5, 372), -.4, -6); x == 125 or bk(h, (x-5, 380, x+5, 478), -.4, -6)


def achterkant_2(h, L):
    wandplank(h, (6, 294, L-6, 487), 11, -2, gaten=[(113, 380, 172, 486)]); wandplank(h, (111, 379, 174, 486), 10, -2.8)
    for v in ((6, 286, L-6, 294), (6, 372, L-6, 380), (6, 478, 110, 486), (175, 478, L-6, 486)): bk(h, v, 0, -6)
    for x in (60, 105, 180, 225): bk(h, (x-5, 294, x+5, 372), -.4, -6); bk(h, (x-5, 380, x+5, 478), -.4, -6)
    for y in (388, 430, 474): bk(h, (112, y, 173, y+7), -1, -2.6)
    h.knop(166, 422, 2, 'k1+1.6', -2.6, STAAL)


def romp_2(g):
    """Het huis zelf: een beschoten romp met zware hoekstijlen, rondom dicht behalve de voliere aan de voorkant."""
    top = lambda t: 195+abs(-t-U2)*HD+5; wandvlak(g, (146, -250), (146, 0), lambda h, L: zijkant_2(h, lambda t: top(L-t))); wandvlak(g, (431, 0), (431, -250), lambda h, L: zijkant_2(h, top)); wandvlak(g, (431, -250), (146, -250), achterkant_2)
    for x in (146, 431): bk(g, (x-7, 295, x+7, 490), 1, -13); bk(g, (x-7, 290, x+7, 490), -237, -250.4)
    lig(g, 146, 431, -8, -249, 486, 491)


def spant_2(g):
    """Het vrije spant: windveren met een schulprand en een golfkam, een hangende makelaar en gezwenkte punten aan de voet."""
    U = 46; veer_h(g, [(C2-197, 293), (C2, 199), (C2+197, 293)], 8, U+2, U-3)
    for s in (-1, 1):
        golfkam(g, (C2+s*8, y2(C2+8, -3.6)), (C2+s*178, y2(C2+178, -3.6)), 9, 13.6, U+1.4); bk(g, [(C2+s*2, y2(C2+2, -4)), (C2+s*197, y2(C2+197, -4)), (C2+s*197, y2(C2+197, -1)), (C2+s*2, y2(C2+2, -1))], U+3.4, U-4)
        for i in range(18): x = C2+s*(16+i*9.4); bk(g, Point(x, y2(x, 8.4)).buffer(4.6, 6).union(box(x-4.6, y2(x, 5), x+4.6, y2(x, 9))), U+.6, U-2)
        e = C2+s*199; bk(g, vloei_6([(e-s*13, 283), (e-s*6, 270), (e+s*1, 258), (e+s*1.6, 288), (e+s*.6, 318), (e-s*4, 306), (e-s*12, 296), (e-s*13, 283)], 3), U+4, U-5)
        A, E = (C2+s*146, 1, 381), (C2+s*187, U-6, 296); V = (A, E) if s > 0 else (E, A)
        def schoor(h, L):
            a, e = (0, V[0][2]), (L, V[1][2]); paal(h, a, e, 9, 4.5, -4.5, 1.4); p = lambda t: (a[0]+(e[0]-a[0])*t, a[1]+(e[1]-a[1])*t)
            for t in (.28, .7): bk(h, LineString([p(t), p(t+.06)]).buffer(6, cap_style=2), 5.8, -5.8)
        wandvlak(g, V[0][:2], V[1][:2], schoor)
        for x in (C2+s*146, C2+s*75): bk(g, (x-5, y2(x, 9), x+5, y2(x, 21)), U-3.4, -8)
    bk(g, (C2-5, 200, C2+5, 234), U+3, U-5); hanger(g, C2, 233, 5, 16, U-1); hals(g, C2, U, [(7, 201), (7, 196), (3, 192), (6.4, 186), (3, 180), (5.6, 172), (4.6, 166), (.4, 154)], HOUT, 2); bk(g, (C2-4, 206, C2+4, 216), U-3.4, -4)


def gevel_2(g):
    """De topgevel achter het spant: beschot, een klein fronton met cirkels, balkkoppen en daaronder de zijvakken van de voorgevel."""
    wandplank(g, Polygon([(C2, 206), (C2+190, y2(C2+190, 8)), (C2+146, 296), (C2-146, 296), (C2-190, y2(C2-190, 8))]).intersection(box(C2-146, 0, C2+146, 282)), 9, -5); veer_h(g, [(C2-92, 283), (C2, 237), (C2+92, 283)], 5, 6, -4); bk(g, [(C2, 238), (C2+88, 282), (C2-88, 282)], -1, -4, NOTEN)
    for s in (-1, 1):
        x = C2+s*13.4; o = Point(x, 264); K = [Point(x+4.6*math.cos(t), 264+4.6*math.sin(t)) for t in (math.pi/2+i*2*math.pi/3 for i in range(3))]; bk(g, o.buffer(13, 12), 4, -1.4, HOUT, [o.buffer(10.6, 12)]); q = unary_union([p.buffer(4.4, 6) for p in K]).difference(unary_union([p.buffer(2.7, 6) for p in K]))
        for d in delen(q): bk(g, d, 3, -1.4)
        for a, y, r, t in ((36, 269, 8, 1), (51, 273, 5.4, -1), (63, 276, 3.4, 1)): g.krul(C2+s*a, y, r, -1, 4, s*t, 90, HOUT)
        for a, y, l, d in ((27, 277, 8, 40), (43, 263, 7, -30), (58, 270, 6, -40), (71, 279, 7, 80)): bloemblad(g, C2+s*a, y, l, 3.4, s*d, 1.6, 1.6, .4, HOUT)
        a, e = sorted((C2+s*105, C2+s*139)); wandplank(g, (a, 382, e, 486), 9, -5); band(g, [(a, -4), (e, -4)], [(2, 367), (7, 368), (7, 371), (4, 372), (4, 376), (6, 377), (6, 380), (0, 382)])
    for l, d in ((10, 0), (7, -34), (7, 34)): bloemblad(g, C2, 252, l, 4, d, 1.8, 1.6, .4, HOUT)
    bk(g, (139, 281, 437, 295), 3, -12); bk(g, (150, 295, 425, 299), 0, -8, NOTEN); wandplank(g, (153, 299, 424, 367), 9, -5)
    for x in (201.6, 259, 316, 372): bk(g, (x-5.6, 298.4, x+5.6, 310), 9, -8, KOPS); bk(g, (x-6.4, 296, x+6.4, 298.4), 10, -8)


def voliere_2(g):
    U = 16; band(g, [(166, -4), (166, U+4), (412, U+4), (412, -4)], [(-6, 333), (4, 334), (4, 338), (0, 340), (0, 344), (3, 346), (3, 349), (-8, 352), (-14, 356)]); bk(g, (170, 334, 408, 352), U, -4); schulprand(g, 163, 415, 319.4, 333.6, 17, U+7.6, 2, op=1)
    for p in (((163, -4), (163, U+5)), ((415, U+5), (415, -4))): wandvlak(g, *p, lambda h, L: schulprand(h, 0, L, 319.4, 333.6, 2, -.4, 2, op=1))
    for x in (186, 287, 391):
        bk(g, (x-6, 381, x+6, 490), U, U-12)
        for y in (436, 444, 457): bk(g, (x-7.4, y, x+7.4, y+3), U+1.4, U-13)
    bk(g, (180, 352, 397, 381), U-1, U-11); g.omlijst((197, 359, 379, 371), leden_neg('r1+1.4 k1+.6 r.4-1.4'), U-1, 1, HOUT, 1); bk(g, (181, 377, 396, 381), U+1, U-11.6); lig(g, 180, 397, U+1, -8, 486, 491)
    for a, e in ((192, 281), (293, 385)):
        for s, x in ((1, a), (-1, e)):
            q = Polygon([(x, 381), (x+s*23, 381), *[(x+s*d, y) for d, y in vloei_6([(22, 386), (15, 391), (17, 400), (14, 408), (8, 414), (4, 426), (0, 438)], 3)]]).union(Point(x+s*11.6, 401).buffer(6.4, 10)); bk(g, q, U-1.4, U-8, HOUT, [Point(x+s*11.6, 401).buffer(3.6, 10)])
        gaas(g, (a, 381, e, 486), 7, U-9.4, .5)
        for y0, y1 in ((431, 458.4), (458.4, 486)): kruisjes(g, a, e, y0, y1, 3, 1.6, U-7, 1.4)
    for s, x in ((-1, 180), (1, 397)): bk(g, (min(x, x-s*2), 356, max(x, x-s*2), 486), U-12, -8)
    for y, u in ((420, -60), (445, -110), (400, -160)): stok(g, (152, u, y), (425, u, y), 1.6, 1.6, HOUT)


def fig_2(g): dak_2(g); romp_2(g); spant_2(g); gevel_2(g); voliere_2(g)


# --- Fig. 3: de achthoekige duiventil op het zadeldak -------------------------------------------------
C3, D3, K3 = 880., -146., 70/143
R8 = lambda r: (r, r*tg(8))
TUSSEN = [a+22.5 for a in ACHT]


def zijde_3(h, gat=0):
    w = 61*tg(8); G = [(-w+5.4, 719, w-5.4, 788), (-w+5.4, 797, w-5.4, 823), (-w+5.4, 842, w-5.4, 900)]; o = (-10.6, 739, 10.6, 765); bk(h, (-w, 706, w, 832), 0, -4, HOUT, G[:2]); bk(h, (-w-.8, 833, w+.8, 912), 2, -4, HOUT, [G[2]]); bk(h, (-w-1.4, 829, w+1.4, 833), 3.4, -4)
    for i, (x0, y0, x1, y1) in enumerate(G):
        u = 2 if i == 2 else 0; wandplank(h, (x0-.6, y0-.6, x1+.6, y1+.6), 6, u-2.4, 1.4, gaten=[o] if gat and not i else ()); h.omlijst((x0, y0, x1, y1), leden_neg('r.8+1 k1.2+.8 r.4-1.4'), u, 1, HOUT, 1)
    if gat: bk(h, (-12.6, 737, 12.6, 767), -.6, -4, HOUT, [o]); bk(h, (-14, 765, 14, 767.6), 6, -4); bk(h, o, -3.4, -4.4, ZWART)
    bk(h, (-w, 706, w, 710), 1.6, -1); wandplank(h, (-w, 671, w, 706), 7, .4, 3)


def kap_3(g):
    """Het dakje van de duiventil: een lijst met schulpen naar boven en naar beneden, en een kroon van krullen om de spits."""
    w = 120*tg(8); k = 1/math.cos(math.pi/8); leidak(g, C3, [(*R8(20), 636), (*R8(70), 648), (*R8(118), 660)], 9, 5, 'recht', HOUT, ACHT, D3); dakrib(g, C3, [(*R8(20), 636), (*R8(118), 660)], 1, HOUT, TUSSEN, D3)
    romp(g, C3, 8, [(116, 661), (121, 662.4), (121, 664), (122.4, 664.6), (122.4, 667), (121, 668), (60, 672)], HOUT, u=D3); wanden(g, C3, 120, lambda h: (schulprand(h, -w, w, 648, 664, 7, .6, 1.8, op=1, lang=10.6), schulprand(h, -w, w, 667, 679, 7, .6, 1.8)), ACHT, D3)
    schoor = Polygon([(60*k, 672), (112*k, 671), *vloei_6([(108*k, 677), (92*k, 681), (80*k, 690), (73*k, 688), (72*k, 700), (62*k, 712)], 3), (60*k, 714)]).buffer(0)
    straal(g, C3, lambda h: (bk(h, vloei_6([(124, 666), (127, 655), (131.6, 640), (131.6, 666), (131, 692), (127, 680), (124, 666)], 3), 1.4, -1.4), bk(h, schoor, 2, -2, HOUT, [Point(89*k, 677).buffer(3.4, 8)])), TUSSEN, D3)
    romp(g, C3, 8, [(8, 612), (9.6, 622), (13, 632), (22, 639)], HOUT, u=D3); kroon = Polygon(vloei_6([(6, 615), (12, 612.6), (17.6, 615), (18.6, 622), (20, 629), (24, 634), (30, 636.4), (36, 634), (38.6, 628), (36, 622.6), (30, 621.6), (26.4, 625), (28, 629), (31.6, 628.6), (31, 625.6), (34, 627), (33, 631), (28, 632), (24, 628.6), (23.8, 623), (28, 618.6), (35, 619), (41, 625), (40.6, 633), (35, 639.4), (24, 641.4), (12, 639), (8, 630), (6, 615)], 3)).buffer(0)
    straal(g, C3, lambda h: [bk(h, d, 2.2, -2.2) for d in delen(kroon)], ACHT, D3)
    hals(g, C3, D3, [(10, 620), (10, 612), (4, 610), (6.6, 606), (4, 602.6), (6.6, 600), (5.4, 596), (.4, 550)], LOOD, 1)


def zitplank_3(h):
    bk(h, (-7, 762.6, 7, 768.6), 100, -2); bk(h, (-6, 760, 6, 762.6), 88, 84); dwars_h(h, 0, lambda d: bk(d, Polygon([(0, 768.6), (18, 768.6), *vloei_6([(17, 772), (11, 775), (9, 781), (2, 784)], 3), (0, 790)]), 2, -2))


def onderdak_3(g):
    """Het dak eronder: een zadeldak evenwijdig aan de plaat met een versierde topgevel naar voren."""
    L = 146; F = 879+L*K3; dakschild(g, [(C3-L, D3, 879), (C3+L, D3, 879), (C3+L, D3-130, F), (C3-L, D3-130, F)], 9, 7, LEI, 'recht', 2.4, buiten=(0, -1), beschot=HOUT)
    for s in (-1, 1):
        dakschild(g, [(C3, D3+146, 879), (C3+s*L, D3+146, F), (C3+s*L, D3+130, F), (C3, D3, 879)], 9, 7, LEI, 'recht', 2.4, buiten=(s, 0), beschot=HOUT); dakschild(g, [(C3, D3, 879), (C3+s*L, D3, 879), (C3+s*L, D3+130, F)], 9, 7, LEI, 'recht', 2.4, buiten=(0, 1), beschot=HOUT)
        golfkam(g, (C3+s*6, 877), (C3+s*96, 877+90*K3), 5, 13, D3+147, 2.4); g.krul(C3+s*61, 930, 6, D3+140, 3, s, 90, HOUT); stok(g, (C3+s*62, D3, 878), (C3+s*L, D3, 878), 1.8, 1.8, LOOD)
        p, q = (C3+s*124, D3+118), (C3+s*124, D3-118); wandvlak(g, *((p, q) if s > 0 else (q, p)), lambda h, _: wandplank(h, [(118, 884), (0, 944), (0, 950), (236, 950), (236, 944)], 11, 0))
    stok(g, (C3, D3+62, 878), (C3, D3+147, 878), 1.6, 1.6, LOOD); veer_h(g, [(C3-L-1, 880+(L+1)*K3), (C3, 880), (C3+L+1, 880+(L+1)*K3)], 6, D3+148, D3+144); hanger(g, C3, 884, 5, 30, D3+146); piek(g, C3, 882, 4, 46, D3+146)
    q = Polygon([(C3, 889), (C3+68, 889+68*K3), *vloei_6([(C3+x, y) for x, y in ((62, 936), (50, 930), (42, 921), (30, 927), (16, 921), (0, 930), (-16, 921), (-30, 927), (-42, 921), (-50, 930), (-62, 936))], 3), (C3-68, 889+68*K3)]).buffer(0)
    bk(g, q, D3+143, D3+140, HOUT, [Point(C3+s*x, y).buffer(r, 8) for s in (-1, 1) for x, y, r in ((9, 902, 3.6), (22, 906, 3.6), (34, 912, 3), (45, 917, 2.4))])
    wandvlak(g, (C3-124, D3+118), (C3+124, D3+118), lambda h, _: wandplank(h, [(124, 884), (0, 884+124*K3), (0, 950), (248, 950), (248, 884+124*K3)], 11, 0)); wandvlak(g, (C3+124, D3-118), (C3-124, D3-118), lambda h, L_: wandplank(h, (0, 944, L_, 950), 11, 0))


def fig_3(g):
    wanden(g, C3, 61, lambda h: zijde_3(h, 1), (0, 90, 180, 270), D3); wanden(g, C3, 61, zijde_3, (45, 135, 225, 315), D3); kap_3(g); wanden(g, C3, 61, zitplank_3, (90, 270), D3); onderdak_3(g)


# --- Fig. 4: het duivenhuis op de paal ---------------------------------------------------------------
C4, D4 = 560.6, -110.
A6 = math.cos(math.pi/6)                                                  # afstand van een zijde van een zeshoek tot de as, per eenheid van de as tot de hoek
R6 = lambda r: (r*A6, r/2)
H6 = [a+30 for a in ZES]


def deur_4(h):
    """De deur in haar rijke omlijsting: een schulprand, een lijstje en een deurblad met geslepen ruiten."""
    schulprand(h, -27, 27, 796, 809, 5, .4, 2, spits=2); bk(h, (-27, 796, 27, 812), -1.6, -4, NOTEN); band(h, [(-27.4, 0), (27.4, 0)], [(1, 811), (4, 812), (4, 815), (2, 817), (0, 818)]); o = box(-14, 829, 14, 924); ruit = lambda y0, y1, x: Polygon([(0, y0), (x, y0+x), (x, y1-x), (0, y1), (-x, y1-x), (-x, y0+x)])
    q = unary_union([box(-23, 819, 23, 829), box(-18, 819, 18, 924), box(-27.4, 818.4, 27.4, 821), *[Point(s*18, 863).buffer(4.6, 1) for s in (-1, 1)], *[Point(s*21, 827).buffer(5, 8) for s in (-1, 1)]]); bk(h, (-27.4, 818, 27.4, 924), -1.2, -4, HOUT, [o]); bk(h, q, 1, -3, HOUT, [o]); bk(h, [(-9, 820), (0, 812), (9, 820)], 2.4, 0)
    for s in (-1, 1): h.knop(s*21, 826, 2.6, 'k1.4+1.2', 1, HOUT)
    G = [ruit(836, 860, 6), Point(0, 868).buffer(6.4, 1), ruit(877, 905, 6)]; bk(h, o, -2.6, -4, NOTEN); bk(h, box(-11, 832, 11, 922), -1.2, -3, HOUT, G)
    for d in G: bk(h, d, -1.9, -2.8, GLAS)


def lancet_4(h):
    """Een lancetvenster boven liggende planken."""
    o = Polygon([(-9, 856), (-9, 818), *cirkelboog(5, 818, 14, 180, 111, stap=9), *cirkelboog(-5, 818, 14, 69, 0, stap=9), (9, 818), (9, 856)]).buffer(0); bk(h, (-27.4, 796, 27.4, 860), -.6, -4, HOUT, [o]); bk(h, o.buffer(3.4, join_style=2).intersection(box(-20, 700, 20, 856)), 1.2, -3, HOUT, [o]); bk(h, o, -2.6, -4, GLAS); bk(h, (-.7, 804, .7, 856), -1.6, -3); bk(h, (-14, 856, 14, 859.4), 3, -3)
    for i in range(6): bk(h, (-27.4, 860.4+i*10.6, 27.4, 870.6+i*10.6), -.4-.5*(i % 2), -4)
    for s in (-1, 1):
        for i in range(5): bk(h, (s*22-2, 803+i*11, s*22+2, 808+i*11), .6, -1)


def zijde_4(h, vulling):
    """Een zijde van het huisje tussen twee hoekstijlen."""
    w = 34; bk(h, (-w, 762, w, 792), -1, -4); bk(h, (-w, 792, w, 796), 2, -4); bk(h, (-w, 924, w, 929), 1, -4); vulling(h)
    for s in (-1, 1): bk(h, (s*30.7-3.3, 762, s*30.7+3.3, 924), .6, -4)


def dak_4(g):
    P = [(*R6(38), 745), (*R6(70), 750), (*R6(124), 758)]; leidak(g, C4, P, 8, 5, 'recht', LEI, ZES, D4); dakrib(g, C4, P, 1.1, LOOD, H6, D4); romp(g, C4, 6, [(107, 758), (110, 758.6), (110, 760), (109, 761), (111, 761.6), (111, 764), (107, 765.6), (58, 768)], HOUT, u=D4)
    straal(g, C4, lambda h: piek(h, 121, 758.6, 3.4, 13), H6, D4); straal(g, C4, lambda h: piek(h, 105, 757.6, 4.6, 23), ZES, D4); w = 18.6; o = (-14, 723, 14, 741)
    wanden(g, C4, 32.6, lambda h: (bk(h, (-w, 717, w, 752), 0, -3, HOUT, [o]), bk(h, o, -2.4, -3.4, NOTEN), gaas(h, o, 4, -1, .7, HOUT), bk(h, (-w-.6, 742, w+.6, 745), 1.4, -2)), ZES, D4)
    romp(g, C4, 6, [(33, 716), (34.6, 717), (34.6, 720), (33, 721)], HOUT, u=D4); leidak(g, C4, [(3, 1.8, 696), (12, 7, 703), (34.6, 20, 716)], 5, 4, 'recht', LEI, ZES, D4); straal(g, C4, lambda h: (bk(h, (35.6, 706, 38.6, 720), 1.5, -1.5), piek(h, 37, 707.6, 2.8, 9), bal(h, 37, 0, 696.6, 1.7, HOUT)), H6, D4)
    hals(g, C4, D4, [(3.4, 698), (3, 694), (7, 691), (7, 688), (3, 685), (1, 678), (5, 674.6), (1, 673), (.8, 660), (1.7, 658), (.8, 656), (.7, 646), (2, 644), (.7, 642), (.6, 622), (1.6, 620), (.5, 618), (.2, 602)], LOOD, 1)
    bk(g, [(542, 626.4), (597, 626.4), (597, 628), (582, 632), (580, 638), (553, 638), (551, 634), (556, 630), (554, 628.4), (542, 628)], D4+.7, D4-.7, STAAL, [Point(565, 633.6).buffer(1.7, 6), Point(573, 632.4).buffer(1.3, 6)]); bk(g, [(540, 627.2), (547, 623.6), (545, 627.2), (547, 631)], D4+.9, D4-.9, STAAL); g.krul(550, 634, 4, D4-.9, 1.6, 1, 0, STAAL)


def hekje_4(h):
    """Een vak van de omloop: ringen op schuine kruisen tussen stijltjes."""
    w = 43.5; n = 5; s = 2*w/n; bk(h, (-w-1, 897, w+1, 899.4), 2, -4); bk(h, (-w, 903, w, 905), .6, -2.6); bk(h, (-w, 920, w, 924), .8, -2.8)
    for i in range(n):
        m = -w+(i+.5)*s; a = Point(m, 912.4).buffer(6.4, 2); bk(h, a, 0, -2, HOUT, [Point(m, 912.4).buffer(3.8, 6)]); i and bk(h, (-w+i*s-1, 905, -w+i*s+1, 920), .2, -2.2)
        for d in delen(unary_union([LineString([(m-4.6*t, 905), (m+4.6*t, 920)]).buffer(.9, cap_style=2) for t in (-1, 1)]).intersection(box(m-s/2+1, 905, m+s/2-1, 920)).difference(a.buffer(-.1))): bk(h, d, -.4, -1.6)


def omloop_4(g):
    romp(g, C4, 6, [(76, 923.4), (80, 924), (80, 927), (78.6, 928), (81.4, 929), (81.4, 931.4), (78, 933), (74, 936), (20, 936)], HOUT, u=D4); wanden(g, C4, 87*A6, hekje_4, ZES, D4); straal(g, C4, lambda h: (bk(h, (84.4, 896, 89.4, 925), 2.5, -2.5), piek(h, 87, 896.4, 3, 16), hanger(h, 80, 935.6, 5.6, 20)), H6, D4)
    G = [Polygon(vloei_6(p, 3)).buffer(0) for p in ([(22, 939), (51, 938.6), (46, 944), (38, 948), (29, 946), (22, 939)], [(11, 939), (18, 940), (22, 948), (30, 953), (22, 958), (14, 966), (11, 950), (11, 939)])]
    q = Polygon([(9, 938), (68, 936), *vloei_6([(64, 941), (54, 942), (46, 950), (37, 953), (36, 961), (26, 962), (20, 968), (14, 976)], 3), (9, 979)]).buffer(0).difference(unary_union(G)); straal(g, C4, lambda h: [bk(h, d, 2.6, -2.6) for d in delen(q)], H6, D4)


def paal_4(g):
    romp(g, C4, 6, [(9, 934), (9, 978), (15, 979), (15.6, 981), (12, 984), (9.6, 987), (9.6, 1004), (8.2, 1008), (8.2, 1246), (9, 1250), (14, 1251.4), (14, 1254), (10, 1256), (10, 1366), (14, 1368), (14, 1371)], HOUT, u=D4)
    q = Polygon([(9, 1257), (13, 1258), *vloei_6([(14, 1262), (15.6, 1280), (19, 1300), (24, 1318), (26, 1330), (24, 1340), (19, 1344), (23, 1350), (28, 1358), (34, 1367), (43, 1370)], 3), (43, 1372), (9, 1372)]).buffer(0); gat = Polygon(vloei_6([(11, 1290), (13.4, 1300), (18, 1318), (19.6, 1330), (17, 1337), (11, 1338), (11, 1290)], 3)).buffer(0)
    straal(g, C4, lambda h: (bk(h, q, 3, -3, HOUT, [gat]), [bk(h, d, 3.8, -3.8) for d in delen(q.difference(q.buffer(-1.8)).difference(box(0, 0, 11.4, 9e3)))]), H6, D4); r = random.Random(2)
    for R, y0, y1 in ((48, 1372, 1388.6), (57, 1389, 1409), (67, 1409.6, 1424)):
        a, w = R*A6, R/2; J = [-w, *[w*(2*i/3-1)+r.random()*4-2 for i in (1, 2)], w]; wanden(g, C4, a, lambda h: [bk(h, (p+(.4 if i else 0), y0, e-(.4 if i < 2 else 0), y1), .6*(i % 2), -9, N) for i, (p, e) in enumerate(zip(J, J[1:]))], ZES, D4); romp(g, C4, 6, [(a-.6, y0-.3), (a-.6, y1+.2)], MORTEL, u=D4)
    romp(g, C4, 6, [(48, 1371), (48, 1373.4), (44, 1374)], N, u=D4)


def fig_4(g):
    dak_4(g); wanden(g, C4, 68*A6, lambda h: zijde_4(h, deur_4), (0, 120, 240), D4); wanden(g, C4, 68*A6, lambda h: zijde_4(h, lancet_4), (60, 180, 300), D4); omloop_4(g); paal_4(g)


# --- Fig. 5: het vogelhuis in twee verdiepingen --------------------------------------------------------
C5, D5 = 282.6, -118.


def deur_5(h):
    o = poort(-9, 9, 1409, 1394); bk(h, (-20, 1257, 20, 1262), -.4, -4); bk(h, (-20, 1281, 20, 1291), 1, -4); band(h, [(-20, 0), (20, 0)], [(0, 1281), (4, 1282), (4, 1285), (1, 1287)]); bk(h, (-20, 1262, 20, 1281), -2, -4, NOTEN)
    for i in range(5): bk(h, Point(-16+i*8, 1271.6).buffer(4, 8), -1, -2.2, HOUT, [Point(-16+i*8, 1271.6).buffer(2.6, 8)])
    wandplank(h, (-20, 1291, 20, 1410), 5, -1, 2.4, gaten=[o]); bk(h, o, -3, -4, ZWART); h.knop(16, 1352, 1.8, 'k1+1.4', -1, STAAL)
    for d in delen(o.buffer(3).difference(o).intersection(box(-20, 0, 20, 1409))): bk(h, d, .8, -1.4)
    for y in (1306, 1368): bk(h, (-19, y, 13, y+3.6), -.4, -1.2, STAAL)


def zijde_5(h, deur=0):
    """Een zijde van de onderbouw: stijlen met om en om lagen baksteen en pleister, en onderaan een paneel."""
    w = 44.5; X = (-41, -23.4, 23.4, 41) if deur else (-41, 0, 41); Y = [1257, 1270, 1283, 1297, 1311, 1324, 1338, 1352]; bk(h, (-w, 1236, w, 1252), 0, -4); bk(h, (-w-1, 1252, w+1, 1257), 2.4, -4)
    for x in X: bk(h, (x-3.4, 1257, x+3.4, 1410), 0, -4)
    for a, e in zip(X, X[1:]):
        x0, x1 = a+3.4, e-3.4
        if x1-x0 > 39.9: deur_5(h); continue
        bk(h, (x0, 1352, x1, 1358), .6, -4); bk(h, (x0, 1358, x1, 1410), -.8, -4, HOUT, [box(x0+2, 1361, x1-2, 1407).buffer(-2).buffer(2)]); bk(h, (x0+1, 1360, x1-1, 1408), -2, -4, WIT)
        for i, (y0, y1) in enumerate(zip(Y, Y[1:])):
            if i % 2: stenen_h(h, box(x0, y0+.3, x1, y1-.3), 3.3, 9, -.8, 2.6, BAK)
            else: bk(h, (x0, y0+.3, x1, y1-.3), -1.4, -4, WIT)


def luifel_5(g, R, y0, P, n, hoog, b=9., h=6.6):
    """Een zeshoekig dak met houten spanen, een dakrand en een schulprand eronder; R is de afstand van de as tot de hoek."""
    Q = [(*R6(r), y) for r, y in P]; a = R*A6; w = (R-3)/2; leidak(g, C5, Q, b, h, 'recht', HOUT, ZES, D5); dakrib(g, C5, Q, 1.3, HOUT, H6, D5); romp(g, C5, 6, [(a-3, y0-.6), (a, y0), (a, y0+1.6), (a-1.2, y0+2.4), (a-1.2, y0+5), (a-4, y0+6), (a-40, y0+7)], HOUT, u=D5)
    wanden(g, C5, a-2.6, lambda k: schulprand(k, -w, w, y0+5, y0+5+hoog, n, 0, 1.8, spits=2.4), ZES, D5)


VOLUUT = Polygon([(4, 1194), (33, 1200), *vloei_6([(33, 1193), (28, 1187), (20, 1183), (12, 1178), (8, 1170), (8.6, 1162), (6, 1154), (7, 1142), (16, 1135.6), (27, 1136)], 4), (30, 1133), (0, 1133), (0, 1194)]).buffer(0)


def midden_5(h):
    """De voorkant van het middendeel: een vierpas in een ring tussen twee stijlen."""
    o = Point(0, 1160.4); wandplank(h, (-31.6, 1136, 31.6, 1178), 7, -2, 2.4, gaten=[o.buffer(11, 12)]); bk(h, o.buffer(16.6, 14), .6, -4, HOUT, [o.buffer(12.4, 14)]); bk(h, o.buffer(12.6, 14), -.6, -3.4, HOUT, [unary_union([Point(5.4*math.cos(t), 1160.4+5.4*math.sin(t)).buffer(4.9, 8) for t in (0, math.pi/2, math.pi, 3*math.pi/2)])]); bk(h, o.buffer(12, 12), -5, -6, NOTEN); bk(h, (-32, 1178, 32, 1181), 1.6, -4); bk(h, (-32, 1181, 32, 1196), -.6, -4)
    for s in (-1, 1):
        bk(h, (s*35-4, 1132, s*35+4, 1206), 1, -7)
        for y in (1136, 1172, 1184): bk(h, (s*35-5, y, s*35+5, y+2.6), 2, -7.4)


def flank_5(h):
    wandplank(h, (-51, 1136, 51, 1200), 8, -1, 2.4)
    for x in (-48, 0, 48): dwars_h(h, x, lambda d: bk(d, VOLUUT, 2, -2, HOUT, [Point(24, 1190.6).buffer(1.7, 6)]))


def boven_5(h):
    """Een zijde van de bovenste verdieping: beschot met een vlieggat."""
    w = 33.5; o = poort(-9, 9, 1124.6, 1112); wandplank(h, (-26.6, 1068, 26.6, 1125), 6, -1.4, 2.4, gaten=[o]); bk(h, (-26.6, 1068, 26.6, 1076), .6, -2); bk(h, o, -3.2, -4, ZWART)
    for s in (-1, 1): bk(h, (s*30.2-3.3, 1066, s*30.2+3.3, 1125), .4, -4)
    for d in delen(unary_union([o.buffer(3.4), Polygon([(-5, 1101), (0, 1095), (5, 1101)])]).difference(o).intersection(box(-w, 0, w, 1125))): bk(h, d, .8, -2)


def fig_5(g):
    luifel_5(g, 129, 1213.6, [(43, 1190), (76, 1200), (128, 1213.4)], 8, 15); luifel_5(g, 98.6, 1055, [(6, 1014), (70, 1046), (98, 1054.6)], 7, 13, 8, 5.4); wanden(g, C5, 89*A6, lambda h: zijde_5(h, 1), (0,), D5); wanden(g, C5, 89*A6, zijde_5, ZES[1:], D5); romp(g, C5, 6, [(79, 1410), (80.6, 1412), (80.6, 1415), (79, 1416), (83, 1417.6), (83, 1425)], N, u=D5)
    straal(g, C5, lambda h: (bk(h, Polygon([(86, 1222), (118, 1222), *vloei_6([(114, 1226), (104, 1229), (98, 1236), (94, 1246), (90, 1256)], 3), (86, 1260)]), 2.4, -2.4), hanger(h, 66, 1133.6, 5, 19), bk(h, vloei_6([(70, 1126.4), (74, 1127.4), (76, 1125), (79, 1127.4), (84, 1129), (79, 1130.8), (76, 1133), (74, 1130.6), (70, 1131.6)], 3), 2, -2)), H6, D5)
    wanden(g, C5, 58, midden_5, (0, 180), D5); wanden(g, C5, 35, flank_5, (90, 270), D5); romp(g, C5, 6, [(60, 1124.6), (64, 1126), (65.6, 1127), (65.6, 1130), (63, 1131), (61, 1134), (20, 1134)], HOUT, u=D5); wanden(g, C5, 67*A6, boven_5, ZES, D5)
    romp(g, C5, 6, [(4.4, 984), (4.4, 1008), (7, 1012), (12, 1019)], HOUT, u=D5); oor = [Polygon(vloei_6(p, 4)).buffer(0) for p in ([(4, 990), (9, 987.4), (14, 991), (14.6, 998), (10, 1004), (7.6, 1010), (11, 1014), (16, 1015), (18, 1021), (10, 1019), (4, 1014)], [(6, 993), (9, 991), (11.4, 994), (10, 999), (6, 1001), (6, 993)])]
    straal(g, C5, lambda h: bk(h, oor[0], 1.8, -1.8, HOUT, oor[1:]), H6, D5); hals(g, C5, D5, [(4, 988), (4, 980), (9, 977), (9, 974.6), (3, 972), (4, 967), (6.6, 965.4), (6.6, 963), (2.6, 961), (2.2, 948), (.3, 922)], LOOD, 1)


# --- Fig. 6: het voederhuisje op de paal ------------------------------------------------------------------
C6, D6 = 845., -100.
VLEUGEL = Polygon([(72, 1056), (106, 1056), (106, 1059), *vloei_6([(104, 1064), (99, 1068), (98, 1074), (101, 1080), (96, 1085)], 3), (94, 1088), (94, 1148), *vloei_6([(97, 1152), (98, 1158), (106, 1164), (112, 1170), (116, 1175.6)], 3), (72, 1175.6)]).buffer(0)


def kast_6(h):
    """Een zijde van het binnenste kastje: twee verdiepingen met elk een vlieggat."""
    w = 40; bk(h, (-w-5, 1119, w+5, 1123), 7, -3)
    for y0, y1, t in ((1060, 1119, 1107), (1123, 1172, 1157)):
        o = poort(-9, 9, y1, t); wandplank(h, (-w+3.8, y0, w-3.8, y1), 7.4, 0, 2.4, gaten=[o]); bk(h, o, -2.6, -3.6, ZWART)
        for d in delen(o.buffer(2.4).difference(o).intersection(box(-w, 0, w, y1))): bk(h, d, 1.6, -1)
        for s in (-1, 1): bk(h, (s*(w-1.8)-2, y0, s*(w-1.8)+2, y1), 1.2, -3)


def rand_6(h):
    """De uitgezaagde rand van het plateau, met een knop op de stijlen."""
    bk(h, [(-85, 1176), (85, 1176), *vloei_6([(85, 1188), (74, 1192), (62, 1197), (49, 1193), (38, 1197), (26, 1196), (14, 1190), (0, 1189), (-14, 1190), (-26, 1196), (-38, 1197), (-49, 1193), (-62, 1197), (-74, 1192), (-85, 1188)], 4)], 0, -3)
    for x in (-49, 49): bk(h, (x-3, 1176.4, x+3, 1193), 1.4, -.6); h.knop(x, 1183, 2.4, 'k1+1.2', 1.4, HOUT)


def fig_6(g):
    P = [(5, 5, 1009), (96, 96, 1049)]; leidak(g, C6, P, 11, 7, 'recht', HOUT, u=D6, dik=1.2); dakrib(g, C6, P, 1.4, HOUT, u=D6); romp(g, C6, 4, [(94, 1048.6), (97.6, 1049.6), (97.6, 1051.4), (95.6, 1052.4), (95.6, 1055.4), (92, 1056.6), (50, 1058)], HOUT, u=D6); wanden(g, C6, 94, lambda h: schulprand(h, -94, 94, 1055, 1068, 15, 0, 1.8, spits=2.4), u=D6)
    for s in (-1, 1):
        for t in (-1, 1): x, u = C6+s*49, D6+t*49; bk(g, (x-3.4, 1057, x+3.4, 1196), u+3.4, u-3.4); hanger(g, x, 1195.6, 5.4, 17, u)
    gaten = [Point(83.4, 1087+i*9.6).buffer(2.7, 8) for i in range(7)]+[Point(91, 1164).buffer(5.6, 10), Point(101.6, 1170).buffer(2.4, 8)]
    straal(g, C6, lambda h: (bk(h, VLEUGEL, 2.2, -2.2, HOUT, gaten), bk(h, vloei_6([(116, 1177), (122, 1178.6), (125, 1176), (129, 1179), (138, 1181.4), (129, 1183.8), (125, 1187), (122, 1184), (116, 1186)], 3), 2.4, -2.4)), u=D6)
    wanden(g, C6, 38, kast_6, u=D6); romp(g, C6, 4, [(84, 1171), (87, 1172), (87, 1175), (85, 1176), (83, 1177), (60, 1178)], HOUT, u=D6); wanden(g, C6, 84, rand_6, u=D6)
    for u in (-49, 0, 49): lig(g, C6-80, C6+80, D6+u+3, D6+u-3, 1179, 1189)
    romp(g, C6, 4, [(8.6, 1180), (8.6, 1244), (12, 1246), (15, 1248), (15, 1253), (11, 1255), (9.4, 1260), (9.4, 1263), (11.6, 1264), (11.6, 1267), (8.8, 1269), (8.8, 1476)], HOUT, u=D6)
    straal(g, C6, lambda h: bk(h, Polygon([(8, 1244), (14, 1244), *vloei_6([(13, 1236), (16, 1228), (22, 1217), (27, 1210), (26, 1202), (30, 1192)], 3), (32, 1188.6), (17, 1188.6), *vloei_6([(15, 1200), (11, 1212), (8, 1222)], 3)]).buffer(0), 3.4, -3.4), (0, 90, 180, 270), D6)
    # het houtwerk in de grond: een kruisvoet met vier schoren, en een schijf grond op de hoogte van het maaiveld
    romp(g, C6, 16, [(90, 1428), (92, 1429), (90, 1433), (60, 1436)], MORTEL, u=D6); lig(g, C6-87, C6+87, D6+5.4, D6-5.4, 1463, 1474.6); lig(g, C6-5.4, C6+5.4, D6+87, D6-87, 1462.6, 1474.2); straal(g, C6, lambda h: paal(h, (62, 1465), (9, 1407), 7, 3.4, -3.4), (0, 90, 180, 270), D6)
    hals(g, C6, D6, [(8.4, 1011), (8.4, 1007), (5, 1005), (4.6, 990), (7.6, 987), (7.6, 984.6), (3, 982), (4, 978), (5.6, 974), (3, 968), (5, 966), (2.2, 963), (.3, 941)], HOUT, 1)


@blad(B_190, 'Vogelhuizen en duivenhuizen', (-24, 12), 1585)
def _(b, H):
    g = Gevel(b, H, B_190)
    for f in (fig_1, fig_1a, fig_1b, fig_2, fig_3, fig_4, fig_5, fig_6): f(g)
