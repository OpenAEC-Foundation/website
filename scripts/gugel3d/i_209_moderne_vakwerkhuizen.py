"""Gugel, plaat IV.71: moderne vakwerkhuizen. Een stadshuis in twee gevels en een vrijstaand huis met een overhoekse erker, elk met twee platte gronden."""
from i_161_tuinhuis import *
from i_158_woon_en_tuinhuis import delen_h
from i_170_vakwerkhuizen import dwarskap, dakkapel, deur_h, voet_h, pionnen, boog_h, schoorsteen
from i_195_blokbouw import zaagwerk, kerf
from plan import plan, recht, wentel, bordes

B_209 = '243L'


# ---- Hulpfuncties voor gemetselde huizen met een houten verdieping ----
def seg(x0, y0, x1, y1, p):
    """Een opening met een segmentboog: p is de pijl, y0 de kruin."""
    m, r = (x0+x1)/2, ((x1-x0)**2/4+p*p)/(2*p); a = math.asin((x1-x0)/2/r); return Polygon([(x0, y1), *[(m+r*math.sin(-a+2*a*i/12), y0+r-r*math.cos(-a+2*a*i/12)) for i in range(13)], (x1, y1)])


def spits(x0, y0, x1, y1):
    """Een opening met een spitsboog."""
    w = x1-x0; ys = y0+w*.88; q = Point(x1, ys).buffer(w*1.01, quad_segs=16).intersection(Point(x0, ys).buffer(w*1.01, quad_segs=16)).intersection(box(x0, 0, x1, ys)); return q.union(box(x0, ys-.1, x1, y1)).buffer(0)


def boogring(h, q, t, ys, n, uit=1.2, mat=N, diep=3.):
    """De losse stenen van een boog om de opening q, tot de geboorte ys."""
    x0, y0, x1, _ = q.bounds; m = (x0+x1)/2; R = q.buffer(t, join_style=1, quad_segs=8).difference(q).intersection(box(x0-t, y0-t-1, x1+t, ys)); r = max(x1-x0, ys-y0)*2; c = (m, ys+(0 if ys-y0 > (x1-x0)*.4 else (x1-x0)*.6))
    for i in range(1, n): a = math.pi*i/n; R = R.difference(LineString([c, (c[0]+r*math.cos(a), c[1]-r*math.sin(a))]).buffer(.22))
    for d in delen(R): bk(h, d, uit, uit-diep, mat)


def steenwand(h, x0, x1, y0, y1, gaten=(), dik=12., laag=5., strek=13., los=()):
    """Een bakstenen muur tussen x0 en x1 met openingen; `los` zijn vlakken die door ander werk worden ingenomen."""
    G = unary_union([h.vorm(v) for v in (*gaten, *los)]) if gaten or los else Polygon(); q = box(x0, y0, x1, y1).difference(G); stenen_h(h, q, laag, strek, 0, 2., BAK, voeg=.55, y0=y1); O = unary_union([h.vorm(v) for v in gaten]) if gaten else Polygon(); bk(h, box(x0, y0, x1, y1).difference(O), -2.4, -dik, MORTEL)


def raam_s(h, q, nx=2, ny=(), uit=-3.):
    """Een houten raam in een gemetselde opening van willekeurige vorm; ny zijn de hoogten van de regels."""
    venster_h(h, q, nx, list(ny), uit, 6, 2.2, 1.6)


def hek_h(h, x0, x1, y0, y1, uit=0., steek=6.6):
    """Een houten borstwering met spitse openingen tussen twee regels."""
    n = max(2, round((x1-x0)/steek)); w = (x1-x0)/n; m = y1-y0; zaagwerk(h, x0, x1, y0+m*.16, y1-m*.14, n, [(.2, y0+m*.26), (w*.26, y0+m*.42), (w*.26, y1-m*.24)], uit, 1.8, op_naad=0); bk(h, (x0, y0, x1, y0+m*.17), uit+1.2, uit-3); bk(h, (x0, y1-m*.15, x1, y1), uit+1, uit-2.6)


def topvlak(f, x0, m, x1, onder, p=4.):
    """Het driehoekige vlak onder de daklijn f(x, afstand), recht afgesneden op de hoogte `onder`."""
    e = max(f(x0, p), f(x1, p), onder)+9; return Polygon([(x0, e), (x0, f(x0, p)), (m, f(m, p+1)), (x1, f(x1, p)), (x1, e)]).intersection(box(x0-1, 0, x1+1, onder))


def leistuk(g, P, buiten, b=7., h=5., mat=LEI, vorm='rond', dik=1.8): dakschild(g, P, b, h, mat, vorm, dik, buiten=buiten)


def schoor_v(g, x0, x1, y0, y1, uitsteek, y=0., holte=.8, br=5., dy=0.):
    """Gezwenkte schoren onder een uitkraging, loodrecht op de gevel, op de plaatsen x0 en x1."""
    for x in (x0, x1): dwars_h(g, x, lambda h: bk(h, [(y, y0), (y+uitsteek, y0), (y+uitsteek, y0+4), *[(y+uitsteek*(1-holte*math.sin(math.radians(a))), y0+4+(y1-y0-8)*(1-math.cos(math.radians(a)))) for a in range(15, 91, 15)], (y+uitsteek*(1-holte), y1), (y, y1)], br/2, -br/2))


# ---- Fig. 1: het stadshuis; de maten zijn die van fig. 1b, de voorgevel is het vlak 0 ----
XL, XR, UB = 805., 1000., -325.
UQ = -84.                                                               # de nok van de dwarskap
KQ, NQ = 1.44, 231.
KR, NR = .925, 262.


def lantaarn(g, x, u, y0, y1):
    """Een smalle schoorsteen met een open bekroning en een puntdakje."""
    romp(g, x, 8, [(5, y1+34), (7.4, y1+35), (7.4, y1+38), (6, y1+40), (6, y0)], BAK, 0, u); romp(g, x, 8, [(8.6, y1+13), (8.6, y1+15.4), (6, y1+17), (6, y1+18)], N, 0, u)
    for a in range(0, 360, 45): t = math.radians(a+22.5); lig(g, x+5*math.sin(t)-1, x+5*math.sin(t)+1, u+5*math.cos(t)+1, u+5*math.cos(t)-1, y1+17.6, y1+34.6, N)
    romp(g, x, 8, [(3.4, y1+18), (3.4, y1+34)], GROND, 0, u); romp(g, x, 8, [(.6, y1+4), (4.4, y1+8), (8.4, y1+13.4)], N, 0, u); g.b.d and bal(g, x, u, y1+2, 2.4, N)


def voorgevel_1(g):
    A = lambda m, y0, y1, p: seg(m-20.4, y0, m+20.4, y1, p); c = 904.5
    G = [A(846, 541, 648, 5), A(963, 541, 648, 5), box(882, 541, 927, 648), seg(828, 433, 864, 508, 5), seg(945, 433, 981, 508, 5), *[box(x, 664, x+11, 681) for x in (830, 866, 932, 968)]]
    steenwand(g, XL, XR, 420, 683, G, los=[box(XL, 652, XR, 657.4)])
    for q, ys, n in ((G[0], 547, 11), (G[1], 547, 11), (G[3], 439, 10), (G[4], 439, 10)): boogring(g, q, 7, ys, n)
    for m in (846, 963): raam_s(g, A(m, 541, 648, 5), 4, (550, 575, 632)); bk(g, (m-18, 633, m+18, 646), -3.4, -7, HOUT, [box(m-17+i*8.7, 635, m-10.4+i*8.7, 644) for i in range(4)])
    raam_s(g, G[2], 5, (550, 575, 632)); [raam_s(g, q, 3, (443, 468)) for q in (G[3], G[4])]; [bk(g, q, -8, -9, GROND) for q in G[5:]]
    bk(g, (XL-3, 652, XR+3, 657.4), 4, -12, N); bk(g, (XL, 518, XR, 522), 2.4, -3, N); [bk(g, (m-22, 508, m+22, 512), 3, -8, N) for m in (846, 963)]; [bk(g, (a, y, a+w, y+8), 1.2, -3, N) for y in range(530, 650, 17) for a, w in ((XL, 14 if y % 2 else 9), (XR-(14 if y % 2 else 9), 14 if y % 2 else 9))]
    # ---- de houten erker, met de uitgebouwde vakwerkverdieping erboven ----
    a, e, U = 877., 932., 36.
    def erk(h, l):
        n = 4 if l > 40 else 2; X = [2.6, l-2.6]; vakwand(h, X, [424, 509, 520], 0, 6, 5.2, gaten=[(5.2, 426.6, l-5.2, 506.4)], kruis={(0, 1): 'x'} if n == 2 else {}); venster_h(h, (5.2, 426.6, l-5.2, 506.4), n, [466], -.6, 5, 2, 2.2); bk(h, (0, 463.6, l, 468.4), 1, -5)
        [bk(h, seg(5.4+i*(l-10.8)/n+1.6, 429, 5.4+(i+1)*(l-10.8)/n-1.6, 438, 6).symmetric_difference(box(5.4+i*(l-10.8)/n, 427, 5.4+(i+1)*(l-10.8)/n, 438)).buffer(0), .2, -3) for i in range(n)]
        if n == 4: [bk(h, [(x0, 519), (x1, 519), ((x0+x1)/2, 511)], 1, -.2) for x0, x1 in ((6, 27), (28, 49))]
    for p, q in (((a, 0), (a, U)), ((a, U), (e, U)), ((e, U), (e, 0))): wandvlak(g, p, q, erk)
    lig(g, a-1, e+1, U+1, 0, 520, 526); schoor_v(g, a+3, e-3, 526, 582, U-2); [lig(g, x-3, x+3, 5, 0, 576, 582, N) for x in (a+3, e-3)]
    def hout(h, l, X, R): vakwand(h, X, [361, 378, 408, 418.6], 0, 6, 5, gaten=[(X[i]+2.5, 363.5, X[i+1]-2.5, 405.5) for i in R], kruis={(0, 1): '/', (len(X)-2, 1): '\\'} if len(X) > 3 else {}); [venster_h(h, (X[i]+2.5, 363.5, X[i+1]-2.5, 405.5), 3 if X[i+1]-X[i] > 30 else 2, [377], -.6, 5, 2, 1.5) for i in R]; bk(h, (-2, 417, l+2, 422), 2.6, -8); kerf(h, 0, l, 422, 424.6, 6, 1.6, 2.4, 'tand')
    U2 = U+3
    wandvlak(g, (XL-2, 2), (a-3, 2), lambda h, l: hout(h, l, [2.6, 18, 56, l-2.6], [1])); wandvlak(g, (e+3, 2), (XR+2, 2), lambda h, l: hout(h, l, [2.6, l-56, l-18, l-2.6], [1])); wandvlak(g, (a-3, U2), (e+3, U2), lambda h, l: hout(h, l, [2.6, 11, l-11, l-2.6], [1]))
    for p, q in (((a-3, 2), (a-3, U2)), ((e+3, U2), (e+3, 2))): wandvlak(g, p, q, lambda h, l: hout(h, l, [2.6, l-2.6], []))
    lig(g, a-3, e+3, U2, -8, 356, 361.4); lig(g, a-3, e+3, U2, 0, 417.4, 420)
    # ---- het topgeveltje met een roos ----
    k = 2.2; f = lambda x: NR+abs(x-c)*k; roos = Point(c, 334).buffer(16, quad_segs=9); q = topvlak(lambda x, p=0.: f(x)+p, c-41, c, c+41, 361, 5).intersection(box(a-3, 0, e+3, 361)); bk(g, q, U2-1, U2-6, WIT, [roos]); bk(g, roos.buffer(4, quad_segs=9), U2+.8, U2-4, HOUT, [roos]); bk(g, roos.buffer(.2), U2-4, U2-5, GROND)
    vier = unary_union([Point(c+7*math.cos(t), 334+7*math.sin(t)).buffer(6, quad_segs=5) for t in (0, math.pi/2, math.pi, 3*math.pi/2)]); bk(g, vier.difference(unary_union([Point(c+7*math.cos(t), 334+7*math.sin(t)).buffer(3.6, quad_segs=5) for t in (0, math.pi/2, math.pi, 3*math.pi/2)])), U2-1.6, U2-4.4, WIT); bk(g, unary_union([box(c-16, 333, c+16, 335), box(c-1, 318, c+1, 350)]).difference(vier).intersection(roos), U2-2, U2-4.4, HOUT)
    bk(g, (c-1.8, 270, c+1.8, 314), U2+.4, U2-3); bk(g, (c-41, 354, c+41, 361), U2+1, U2-4); boog = LineString([(c+26*math.cos(math.radians(t)), 336-27*math.sin(math.radians(t))) for t in range(-14, 195, 8)]).buffer(1.9); bk(g, boog, U2+9, U2+6)
    veer_h(g, [(c-41, f(c-41, )+1), (c, NR+1), (c+41, f(c+41)+1)], 5, U2+12, U2+8.6); [bk(g, Point(c+s*40, 351).buffer(4, quad_segs=5), U2+12.6, U2+8, HOUT, [Point(c+s*40, 351).buffer(1.6, quad_segs=4)]) for s in (-1, 1)]
    dwarskap(g, c, NR, k, 41, U2+10, lambda y: UQ+(y-NQ)/KQ, 8, 7, PAN, dik=2.4); pionnen(g, B_209, 'gevelvaan', (521, 193, 556, 252), 537.6, [(c, U2+8, 9)], 1.1)


def linkergevel_1(g):
    """De linkerzijde: de maten in x zijn die van fig. 1a, verschoven over 170; achteraan het balkon, vooraan de woonkamer."""
    X = lambda x: x-170.
    def muur_(h, l):
        kelder = seg(X(187), 652, X(247), 706, 29); groot = box(X(194), 545, X(240), 630); D = box(X(192), 462, X(246), 524); W = [seg(X(430), 541, X(476), 628, 6), seg(X(430), 433, X(468), 514, 5)]; K = [seg(X(a), 648, X(a+15), 676, 3) for a in (420, 440, 460)]; deur = box(X(352), 462, X(386), 524)
        steenwand(h, 0, l, 420, 706, [kelder, groot, D, deur, *W, *K]); boogring(h, kelder, 8, 682, 17, 1.6); raam_s(h, groot, 3, (572,)); [raam_s(h, q, 3, (y, )) for q, y in zip(W, (574, 470))]; [raam_s(h, q, 2, (660,), -3) for q in K]; [boogring(h, q, 7, ys, n) for q, ys, n in ((W[0], 548, 12), (W[1], 439, 11))]; [boogring(h, q, 4, 652, 5) for q in K]
        for q in (D, deur): deur_h(h, q.bounds, 3 if q is D else 2, -3, 5, 2.4, .72)
        delen_h(h, kelder, 6.6, -5, 4, naad=.4); bk(h, kelder.buffer(.2), -9.4, -10.4, GROND); bk(h, kelder.intersection(box(0, 0, 999, 668)), -6, -8.6)
        for y0, y1, u in ((636, 641, 3.4), (518, 522, 2.4)): bk(h, (0, y0, l, y1), u, -3, N)
        bk(h, box(-1, 684, l+1, 706).difference(kelder.buffer(8)), 4, -6, N); bk(h, (X(192), 540, X(242), 545), 2, -8, N); bk(h, (X(190), 630, X(244), 634), 3, -8, N); [bk(h, (X(a), y, X(e), y+4), 3, -8, N) for a, e, y in ((428, 478, 628), (428, 470, 514))]
        [bk(h, (l-w, y, l, y+8), 1.2, -3, N) for y in range(530, 680, 17) for w in (14 if y % 2 else 9,)]
    wandvlak(g, (XL, UB), (XL, 0), muur_)
    def hout(h, l):
        Y = [361, 380, 408, 418.6]; P = [2.6, 26, 70, 84, 104]; Q = [168, 186, 210, 246, 262, 293, 310, l-2.6]
        for V, R in ((P, (1,)), (Q, (1, 4))):
            G = [(V[i]+2.5, 363.5, V[i+1]-2.5, 405.5) for i in R]; vakwand(h, V, Y, 0, 6, 5, gaten=G, kruis={(0, 1): '/', (len(V)-2, 1): '\\'} if V is Q else {(0, 1): '/'}); [venster_h(h, v, 3 if v[2]-v[0] > 30 else 2, [379], -.6, 5, 2, 1.5) for v in G]
        bk(h, (4, 361, l-4, 420), -4.6, -9, WIT, [(V[i]+2, 363, V[i+1]-2, 406) for V, i in ((P, 1), (Q, 1), (Q, 4))]); bk(h, (-2, 417, l+2, 422), 2.6, -8); kerf(h, 0, l, 422, 424.6, 6, 1.6, 2.4, 'tand')
    wandvlak(g, (XL-2, UB), (XL-2, 2), hout)
    # ---- de grote topgevel met horens op de nok ----
    def top(h, l):
        m = 87.; f = lambda x, p=0.: NQ+abs(x-m)*KQ+p*math.hypot(1, KQ); q = topvlak(f, -1, m, l, 361, 5); v = box(m-11.6, 297, m+11.6, 341); bk(h, q, 0, -6, WIT, [v]); venster_h(h, v, 2, [312], .6, 6, 2.2, 1.5, dorpel=2)
        for d in (box(m-2, f(m, 6), m+2, 294), box(-1, 350, l, 356)): bk(h, d.intersection(q), .8, -.4)
        for s in (-1, 1): bk(h, [(m, NQ), (m+s*88, f(m+88)), (m+s*88, f(m+88)+5), (m+s*84, f(m+88)+7), (m+s*72, f(m+72, 5)), (m, f(m, 6))], 15, 12); bk(h, Point(m+s*62, f(m+62, 9)).buffer(5, quad_segs=5), 14.6, 12.4, HOUT, [Point(m+s*62, f(m+62, 9)).buffer(2.2, quad_segs=4)])
        for s in (-1, 1): bk(h, LineString(vloei([(m-s*1.4, NQ+3), (m+s*7, 220), (m+s*12, 214), (m+s*16, 212.6)], 3)).buffer(1.9), 13.6-s*.9, 12.2-s*.9); h.knop(m+s*15.6, 213, 3, 'o1.4+1.6 r1', 13, HOUT)
        h.knop(m, 236.6, 7, 'o2+2 k3-1.4 r1+1.4', 14.6, HOUT); hals(h, m, 13, [(2, 234), (1.2, 212), (3, 208), (1, 204), (1, 197), (2.6, 194), (.8, 190), (.1, 178)], STAAL, 1)
    wandvlak(g, (XL-2, UQ-87), (XL-2, UQ+87), top); lig(g, XL-3, XL, 4, UQ-86, 354, 361)


def trapblok(g):
    """Het trappenhuis voor de linkerzijde, met het torentje, de loggia en het achterbalkon."""
    W0, U0, UM, U1 = 745., -243., -160., -85.; X = lambda x: x-252.
    lancet = [spits(X(271), 578, X(290), 630), spits(X(383), 538, X(398), 588), spits(X(261), 440, X(270), 466), spits(X(261), 476, X(270), 502)]; paar = [seg(X(a), 648, X(a+13), 676, 3) for a in (267, 283)]; hoog = [spits(X(294), 428, X(316), 470), seg(X(294), 482, X(316), 522, 3)]
    def buiten(h, l):
        blok = box(X(275), 418, X(333), 524).union(box(X(275), 520, X(290), 556)).union(box(X(290), 520, X(333), 532))   # de vooruitspringende voet van het torentje
        steenwand(h, 0, l, 524, 706, [*lancet[:2], *paar, box(X(318), 655, X(352), 706), box(X(318), 586, X(354), 648)], los=[blok]); steenwand(h, 0, X(335), 420, 524, [*lancet[2:], *hoog], los=[blok])
        zet_om(h, [1, 0, 0, 0, 0, 1, 0, -7, 0, 0, 1, 0], lambda q: (stenen_h(q, blok.difference(unary_union(hoog)), 5, 13, 0, 2, BAK, voeg=.55, y0=706), bk(q, blok.difference(unary_union(hoog)), -2.4, -8, MORTEL), bk(q, (X(273), 555, X(292), 560), 2, -7, N), bk(q, (X(288), 531, X(334), 536), 2, -7, N), bk(q, (X(291), 470.6, X(319), 474), 2, -5, N), bk(q, (X(291), 522, X(319), 526), 2.4, -5, N), boogring(q, hoog[0], 5, 447, 13), [raam_s(q, v, 2, (y,), -2) for v, y in zip(hoog, (446, 496))]))
        for v, ys, n in ((lancet[0], 594, 11), (lancet[1], 551, 11), (lancet[2], 448, 7), (lancet[3], 484, 7)): boogring(h, v, 4 if n > 8 else 2.6, ys, n)
        for v in paar: boogring(h, v, 4, 652, 5)
        for v in (*lancet, *paar): raam_s(h, v, 2 if v.bounds[2]-v.bounds[0] > 12 else 1, (v.bounds[1]+20,) if v.bounds[3]-v.bounds[1] > 30 else ())
        deur_h(h, (X(318), 655, X(352), 706), 2, -3, 5, 2.4, .4); deur_h(h, (X(318), 586, X(354), 648), 2, -3, 5, 2.4, .6)
        for a, e, y0, y1, u in ((0, l, 636, 641, 3.4), (0, l, 684, 706, 4)): bk(h, box(a, y0, e, y1).difference(box(X(318), 580, X(354), 708)), u, -5, N)
        bk(h, (X(252), 632, X(312), 635), 2.4, -4, N); bk(h, (X(378), 589, X(403), 592), 2.4, -4, N)
    wandvlak(g, (W0, U0), (W0, U1), buiten)
    wandvlak(g, (W0, U1), (XL, U1), lambda h, l: (steenwand(h, 0, l, 524, 706, [spits(22, 534, 38, 591), *[seg(a, 620, a+11, 660, 3) for a in (17, 31)]]), boogring(h, spits(22, 534, 38, 591), 5, 548, 13), raam_s(h, spits(22, 534, 38, 591), 2, (556,)), [(boogring(h, seg(a, 620, a+11, 660, 3), 3.6, 624, 5), raam_s(h, seg(a, 620, a+11, 660, 3), 2, (632,))) for a in (17, 31)], bk(h, (0, 594, l, 598), 2.6, -3, N), bk(h, (0, 684, l, 706), 4, -5, N)))
    wandvlak(g, (XL, U0), (W0, U0), lambda h, l: (steenwand(h, 0, l, 420, 706, [spits(22, 450, 38, 500)]), raam_s(h, spits(22, 450, 38, 500), 2, (470,)), bk(h, (0, 684, l, 706), 4, -5, N))); wandvlak(g, (W0, UM), (XL, UM), lambda h, l: steenwand(h, 0, l, 420, 524))
    # ---- het vakwerktorentje met zijn schilddak ----
    a, e, t0, t1 = 742., 800., -226., -156.; Y = [343, 360, 397, 412]
    def hout(h, l): v = (l/2-15, 354, l/2+15, 396); vakwand(h, [2.6, l/2-17.4, l/2+17.4, l-2.6], [342, 351.6, 398.4, 411], 0, 6, 4.8, gaten=[v], kruis={(0, 1): '/', (2, 1): '\\', (1, 2): '|'}); venster_h(h, v, 3, [367], -.6, 5, 2, 1.5); bk(h, (-2, 408, l+2, 419), 2.6, -6); bk(h, (-3, 410.6, l+3, 414), 4, -2); bk(h, (-2, 335, l+2, 341), 2.6, -6)
    for p, q in (((a, t0), (a, t1)), ((a, t1), (e, t1)), ((e, t1), (e, t0)), ((e, t0), (a, t0))): wandvlak(g, p, q, hout)
    lig(g, a, e+3, t1, t0, 411, 420); um = (t0+t1)/2; n0, n1 = 768., 786.
    lagen = ((224, 0., 0.), (290, 19., 23.), (322, 29, 35), (336, 36., 42.))
    for (y, dx, du), (z, ex, eu) in zip(lagen, lagen[1:]):
        for s in (-1, 1): leistuk(g, [(n0-dx, um+s*du, y), (n1+dx, um+s*du, y), (n1+ex, um+s*eu, z), (n0-ex, um+s*eu, z)], (0, s), 6, 5)
        for s, x in ((-1, n0), (1, n1)): leistuk(g, [(x+s*dx, um-du, y), (x+s*dx, um+du, y), (x+s*ex, um+eu, z), (x+s*ex, um-eu, z)], (s, .01), 6, 5)
    lig(g, n0-1, n1+1, um+1.4, um-1.4, 222, 226, LOOD); [hals(g, x, um, [(3, 225), (2, 221), (3.6, 219), (3.6, 217), (1.2, 214), (.8, 190), (.1, 167)], STAAL, 1) for x in (n0, n1)]
    bk(g, [(n0+.5, 180), (n0+13, 183), (n0+13, 187), (n0+.5, 187)], um+.4, um-.4, STAAL)
    # ---- de loggia vooraan en het balkon achteraan, onder een doorgaande lessenaarskap ----
    for u0, u1, w0 in ((UM, U1+3, W0), (-325., U0, 747.)):
        lig(g, W0-3, XL, u1+1, u0, 518, 526); leistuk(g, [(XL, u0-(3 if u0 < UM else 0), 421), (XL, u1+5, 421), (734, u1+5, 456), (734, u0-(3 if u0 < UM else 0), 456)], (-1, .01), 7, 5.4); lig(g, 736, 740, u1+3, u0, 456, 460)
        wandvlak(g, (W0, u0), (W0, u1), lambda h, l: (hek_h(h, 2, l, 505, 520, 0), bk(h, (0, 455, l, 461), 1, -4)))
        for u in (u0+3, u1-1): paal(g, (W0+3, 458), (W0+3, 520), 5, u+2, u-3, .8); bk(g, [(W0+1, 461), (W0+22, 461), (W0+12, 465), (W0+6, 472), (W0+5, 482), (W0+1, 482)], u+1, u-2); lig(g, W0+4, XL, u+1.6, u-2.6, 454, 459)
        for u, s in ((u1, 1), (u0, -1)):
            if (u, s) != (UM, -1) and (u, s) != (U0, 1): wandvlak(g, *(((W0, u), (XL, u)) if s > 0 else ((XL, u), (W0, u))), lambda h, l: hek_h(h, 2, l-2, 505, 520, 0))
    for u in (-318, -285, -250): bk(g, [(XL, 526), (W0+2, 526), (W0+2, 531), (XL-13, 560), (XL-6, 570), (XL-6, 578), (XL, 578)], u+2.6, u-2.6, HOUT, [Polygon([(XL-6, 532), (W0+16, 532), (XL-12, 552), (XL-6, 556)])])


def portaal_1(g):
    """Het houten portaal met de buitentrap voor de zijdeur."""
    c, W, E = -162., 745., 701.; k = 1.5; f = lambda u, p=0.: 528+abs(u-c)*k+p*1.8
    lig(g, W, 712, c+27, c-27, 648, 653); lig(g, 710, 715, c+28, c-28, 646, 655)
    for u in (c-24, c+24): paal(g, (712, 574), (712, 706), 5, u+2.5, u-2.5, .8); lig(g, 708.6, 715.4, u+3.4, u-3.4, 592, 596); lig(g, W, 710, u+2.4, u-2.4, 571, 577); bk(g, [(W, 577), (W-13, 577), (W-9, 580), (W-4, 586), (W-3, 596), (W, 596)], u+1.6, u-1.6); bk(g, [(714, 577), (728, 577), (723, 580), (717, 588), (716, 596), (714, 596)], u+1.6, u-1.6)
    wandvlak(g, (712, c-24), (712, c+24), lambda h, l: (hek_h(h, 2, l-2, 628, 648), bk(h, (0, 571, l, 577), 2, -3), bk(h, boog_h(3, 596, l-3, 596, 574, 3), 1, -2))); wandvlak(g, (W, c-24), (712, c-24), lambda h, l: hek_h(h, 1, l-2, 628, 648))
    for s in (-1, 1): leistuk(g, [(W, c, 528), (E, c, 528), (E, c+s*33, f(c+33)), (W, c+s*33, f(c+33))], (.01, s), 6.4, 5)
    lig(g, W, E-1, c+1.4, c-1.4, 525.6, 530, LOOD); wandvlak(g, (E, c-33), (E, c+33), lambda h, l: (veer_h(h, [(0, f(c-33, 1)), (33, 529), (66, f(c+33, 1))], 4.4, 1.6, -1.4), bk(h, (13, 556, 53, 560), 0, -3), bk(h, (31, 530, 35, 558), .6, -3), delen_h(h, [(14, 560), (52, 560), (52, 572), (14, 572)], 4, -1, 2))); hals(g, E+2, c, [(2.4, 528), (1, 524), (2, 521), (.2, 517)], HOUT, 1)
    def trap_(h):                                                       # x is de uitsprong: van het bordes naar voren omlaag
        n = 8; a, e = c+27, c+82
        for i in range(n): bk(h, (a+i*(e-a)/n, 654+i*6.4, a+(i+1)*(e-a)/n+1, 656+i*6.4), 0, -28, HOUT)
        for z in (0, -26): bk(h, [(a-1, 650), (e+2, 701), (e+2, 706), (e-3, 706), (a-1, 657)], z, z-2); bk(h, [(a-1, 628), (e, 678), (e, 681.4), (a-1, 631.4)], z+.6, z-2.6); m = 9; [bk(h, [(a+i*(e-a)/m, 632+i*5.6), (a+i*(e-a)/m+2.6, 633.6+i*5.6), (a+i*(e-a)/m+2.6, 654+i*5.6), (a+i*(e-a)/m, 652+i*5.6)], z, z-1.6) for i in range(m)]; paal(h, (e+2, 673), (e+2, 706), 5, z+1, z-4, .8)
    dwars_h(g, 713, trap_)


def terras_1(g):
    lig(g, 815, XR+3, 66, 0, 655, 660, N); wandvlak(g, (815, 63), (XR, 63), lambda h, l: steenwand(h, 0, l, 660, 683, [box(x, 666, x+12, 682) for x in (24, 60, 126, 160)])); wandvlak(g, (XR, 63), (XR, 0), lambda h, l: steenwand(h, 0, l, 660, 683)); lig(g, 816, XR-1, 52, 0, 660, 683, GROND)
    for i in range(5): lig(g, 765+i*10, 815, 62, 4, 655.4+(4-i)*5.5, 683-.1*i, N)
    lig(g, 764, XR, 63, 0, 683, 706, N)                                 # de hogere grond voor het huis
    wandvlak(g, (XR, 64), (XR, 2), lambda h, l: hek_h(h, 3, l, 628, 655)); paal(g, (XR-2, 624), (XR-2, 655), 6, 65, 59, 1); bal(g, XR-2, 62, 621, 3, HOUT)
    bk(g, (745, 683, 815, 706), 0, -80, N)


def huis_1(g):
    voorgevel_1(g); linkergevel_1(g); trapblok(g); portaal_1(g); terras_1(g)
    dwars_h(g, 904.5, lambda h: ([bk(h, schuif_(d, -495, 0), 1.2, -1.2, STAAL) for d in lijnwerk(B_209, 'uithang', (549, 297, 598, 328), dik=.1, klein=1.)], bk(h, (57, 301, 97, 324), .5, -.5, LOOD), bk(h, (40, 296, 58, 298), .9, -.9, STAAL)))   # het naambord aan de topgevel
    # ---- de blinde rechterzijde en de achtergevel ----
    def rechts(h, l):
        steenwand(h, 0, l, 420, 706); bk(h, (0, 518, l, 522), 2.4, -3, N); bk(h, (0, 684, l, 706), 4, -6, N); vakwand(h, [2.6+i*(l-5.2)/8 for i in range(9)], [361, 380, 408, 418.6], 0, 6, 5, kruis={(0, 1): '/', (7, 1): '\\'}); bk(h, (-2, 417, l+2, 422), 2.6, -8)
    wandvlak(g, (XR, 0), (XR, UB), rechts); [lig(g, XR, XR+10, u+13, u-13, 420, 706, BAK) for u in (-46, -272)]; [bk(g, [(XR, 412), (XR+11, 420), (XR+11, 423), (XR, 423)], u+14, u-14, N) for u in (-46, -272)]
    m = 87.; fq = lambda x, p=0.: NQ+abs(x-m)*KQ+p*math.hypot(1, KQ)
    wandvlak(g, (XR+2, UQ+87), (XR+2, UQ-87), lambda h, l: (bk(h, topvlak(fq, 0, m, l, 361, 5), 0, -6, WIT), [bk(h, box(x-2.4, 200, x+2.4, 356).intersection(topvlak(fq, 0, m, l, 361, 6)), .8, -.4) for x in (30, 58, m, 116, 144)], bk(h, (20, 318, l-20, 323), 1, -.4), veer_h(h, [(-1, fq(-1, 1)), (m, NQ+1.4), (l+1, fq(l+1, 1))], 6, 8, 5)))
    def achter(h, l):
        G = [seg(a, y, a+40, y+92, 6) for a in (22, 78, 134) for y in (436, 541)]; steenwand(h, 0, l, 420, 706, G); [raam_s(h, q, 3, (q.bounds[1]+34,)) for q in G]; [boogring(h, q, 7, q.bounds[1]+7, 11) for q in G]; bk(h, (0, 518, l, 522), 2.4, -3, N); bk(h, (0, 684, l, 706), 4, -6, N)
        R = [(1, 1), (4, 1), (7, 1)]; X = [2.6, 22, 58, 76, 88, 114, 126, 144, 180, l-2.6]; V = [(X[i]+2.5, 363.5, X[i+1]-2.5, 405.5) for i in (1, 4, 7)]; vakwand(h, X, [361, 380, 408, 418.6], 0, 6, 5, gaten=V, kruis={(0, 1): '/', (8, 1): '\\'}); [venster_h(h, v, 3, [379], -.6, 5, 2, 1.5) for v in V]; bk(h, (-2, 417, l+2, 422), 2.6, -8)
        c = l/2; f = lambda x, p=0.: NR+abs(x-c)*KR+p*math.hypot(1, KR); q = topvlak(f, 0, c, l, 361); v = box(c-15, 300, c+15, 340); bk(h, q, 0, -6, WIT, [v]); venster_h(h, v, 3, [314], .4, 5, 2.2, 1.5); [bk(h, d.intersection(q).difference(v.buffer(2)), .8, -.4) for d in (box(c-60, 344, c+60, 349), box(c-34, 270, c-29, 361), box(c+29, 270, c+34, 361), box(c-2.4, 262, c+2.4, 298))]
        veer_h(h, [(-9, f(-9, 1)), (c, NR+1), (l+9, f(-9, 1))], 6, 18, 15)
    wandvlak(g, (XR, UB), (XL, UB), achter)
    # ---- de kappen: de dwarskap en de lagere kap erachter ----
    X0, X1 = 788., 1008.; yq = NQ+KQ*89
    for s in (-1, 1): dakschild(g, [(X0, UQ, NQ), (X1, UQ, NQ), (X1, UQ+s*89, yq), (X0, UQ+s*89, yq)], 8, 7.4, PAN, dik=2.8, buiten=(0, s))
    lig(g, X0-1, X1+1, UQ+2.4, UQ-2.4, NQ-3, NQ+3, PAN)
    c = 902.5; z = NR+KR*107; nu = UQ-(NR-NQ)/KQ
    for s in (-1, 1): dakschild(g, [(c, nu, NR), (c, UB-19, NR), (c+s*107, UB-19, z), (c+s*107, UQ-(z-NQ)/KQ, z)], 8, 7.4, PAN, dik=2.8, buiten=(s*.7, -.01)); lig(g, *sorted((c+s*105, c+s*109)), UB-18, UQ-87, z, z+4, LOOD)
    lig(g, c-2.4, c+2.4, nu+2, UB-20, NR-3, NR+3, PAN); [lig(g, X0+2, X1-2, u+2, u-2, yq, yq+4, LOOD) for u in (UQ+89, UQ-89)]
    schoorsteen(g, 875, -148, 22, 23, 320, 217, 5); lantaarn(g, 889, -225, 276, 215)


def fig_1a(g): keer_h(g, 90, (XL, 0), (495, 0), huis_1)


def fig_1b(g): huis_1(g)


# ---- Fig. 2c: het vrijstaande huis met de overhoekse erker ----
GR = 1410.
NM, UM2, KM = 1012., -160., 1.164                                       # nok, diepte en helling van het hoofddak
hm = lambda y: UM2+(y-NM)/KM


def hout_2(h, l, X, R=(), nx=2, onder='x', Y=(1183, 1199, 1233, 1252), schoor=()):
    """De vakwerkverdieping: ramen in de vakken R en schoren als {(kolom): soort}."""
    b = 5.; G = [(X[i]+b/2, Y[0]+b/2, X[i+1]-b/2, Y[2]-b/2) for i in R]; K = {(i, 2): onder for i in R}; K.update(dict(schoor)); vakwand(h, X, Y, 0, 6, b, gaten=G, kruis=K); [venster_h(h, v, nx if isinstance(nx, int) else nx[j], [1199], -.6, 5, 2, 1.8) for j, v in enumerate(G)]
    bk(h, (-1, 1250, l+1, 1257), 2.6, -8); kerf(h, 0, l, 1257, 1260, 7, 1.8, 2.8, 'tand'); bk(h, (-1, 1174, l+1, 1180.6), 2.4, -8)


def steen_2(h, l, G=(), D=()):
    """De gemetselde bouwlagen: ramen G en deuren D, met een band, een plint en lichte omlijstingen."""
    A = [box(*v) for v in (*G, *D)]; om = [q.buffer(3.4, join_style=2) for q in A]; steenwand(h, 0, l, 1257, 1392, A, los=[*om, box(0, 1339, l, 1344)]); [bk(h, o, 1.2, -4, N, [q]) for o, q in zip(om, A)]
    bk(h, box(0, 1339, l, 1344).difference(unary_union(om) if om else Polygon()), 2.6, -3, N); bk(h, box(-1, 1390, l+1, GR).difference(unary_union(A) if A else Polygon()), 4, -12, N)
    for v in G: raam_s(h, v, 2, (v[1]+15,)); bk(h, (v[0]-6, v[3]+1, v[2]+6, v[3]+5), 4, -4, N)
    for v in D: deur_h(h, v, 2 if v[2]-v[0] > 20 else 1, -2.4, 6, 2.4, .66)


def balkon_2(g, V, y0, y1, dicht=0):
    """De balustrades langs de punten V = (x, uit)."""
    for a, e in zip(V, V[1:]): wandvlak(g, a, e, lambda h, l: hek_h(h, 0, l, y0, y1, 0, 6.2))


def erker_2(g):
    V = [(446, -63), (430, -47), (480, 3), (517, -34)]
    def vlak_(h, l):
        if l < 30: steenwand(h, 0, l, 1262, 1340); vakwand(h, [2.4, l-2.4], [1183, 1233, 1252], 0, 6, 4.8); return
        n = 3 if l > 60 else 2; v = (6, 1186, l-6, 1230); w = (6, 1266, l-6, 1318); vakwand(h, [3, l-3], [1183, 1233, 1252], 0, 6, 5.6, gaten=[v], kruis={(0, 1): 'v'}); venster_h(h, v, n, [1200], -.6, 5, 2.2, 3)
        vakwand(h, [3, l-3], [1263, 1321, 1337], 0, 6, 5.6, gaten=[w]); venster_h(h, w, n, [1282], -.6, 5, 2.2, 3); m = 4 if n == 3 else 3; [bk(h, Point(l*(i+.5)/m, 1329).buffer(5, quad_segs=5), .6, -2, HOUT, [Point(l*(i+.5)/m, 1329).buffer(2.6, quad_segs=4)]) for i in range(m)]
        bk(h, (-1.5, 1250, l+1.5, 1260), 3, -7); kerf(h, 0, l, 1254, 1257, 6, 4, 2, 'boog'); bk(h, (-1.5, 1175, l+1.5, 1181), 3, -6)
    for a, e in zip(V, V[1:]): wandvlak(g, a, e, vlak_)
    ommuring(g, V[::-1], [(4, 1336), (4, 1340), (1, 1343)], N)
    c = (473., -44.); R = [(1.04, 1340), (1.04, 1344), (.86, 1348), (.8, 1354), (.56, 1361), (.5, 1366), (.2, 1372), (.02, 1378)]
    for (r, y), (s, z) in zip(R, R[1:]):                                # de getrapte voet, als omgekeerde piramide tegen de muur
        W = [(517, -36), (480, 4), (429, -47), (446, -64)]; P = [(c[0]+(x-c[0])*r, c[1]+(u-c[1])*r) for x, u in W]; Q = [(c[0]+(x-c[0])*s, c[1]+(u-c[1])*s) for x, u in W]
        for i, bu in ((0, (.7, .7)), (1, (-.7, .7)), (2, (-.7, -.7))): opvlak(g, [(*P[i], y), (*P[i+1], y), (*Q[i+1], z), (*Q[i], z)], lambda q, f: q.vlak(Polygon([f((*P[i], y)), f((*P[i+1], y)), f((*Q[i+1], z)), f((*Q[i], z))]).buffer(0), 0, 4, N), bu)
    # ---- de toren boven de erker ----
    T, U, r = 481., -72., 36.
    def kant(h, voor=1): v = (-19, 1112, 19, 1149); vakwand(h, [-r+2.6, -21.5, 21.5, r-2.6], [1109, 1151.6, 1166, 1178], 0, 6, 5, gaten=[v] if voor else [], kruis={} if voor else {(0, 0): '/', (2, 0): '\\'}); voor and venster_h(h, v, 4, [1126], -.6, 5, 2.2, 1.8); bk(h, (-r-2, 1102, r+2, 1108), 2.6, -6)
    wanden(g, T, r, kant, (0, -90), U); wanden(g, T, r, lambda h: kant(h, 0), (90,), U)
    for P, bu in (([(480, U+r+.4, 1156), (426, -49, 1181), (480, 9, 1181)], (-.6, .7)), ([(480, U+r+.4, 1156), (480, 9, 1181), (524, -34, 1181)], (.6, .7)), ([(T-r-.4, U+r+.4, 1174), (426, -49, 1181), (443, -66, 1181)], (-1, .1))): dakschild(g, P, 7, 5, LEI, dik=1.6, buiten=bu)
    P = [(.6, 989), (7.4, 1012), (16, 1046), (26, 1078), (33, 1094), (44, 1104)]; spits_h(g, T, U, 4, P, 7.4, 5.4, LEI, rib=1.); rd = lambda y: float(np.interp(y, [b for _, b in P], [a for a, _ in P])); lig(g, T-r-1, T+r+1, U+r+1, U-r-1, 1100, 1104)
    q = Polygon([(-14, 1070), *[(14*math.cos(math.radians(a)), 1070-11*math.sin(math.radians(a))) for a in range(180, -1, -20)]])
    for a in (90, 0, 180): straal(g, T, lambda h: (bk(h, q, rd(1070)+2, rd(1059)-2, LEI, [q.buffer(-2.4)]), bk(h, q.buffer(-2.2), rd(1070)-.4, rd(1070)-1.6, GROND)), (a,), U) if a == 90 else straal(g, T, lambda h: dakkapel(h, 0, rd(1076)+1, 12, 1077, 1068, 1056, rd, 5, 4, over=2), (a,), U)
    pionnen(g, B_209, 'torenvaan', (461, 916, 490, 991), 480.3, [(T, U, 0)], 1.1)


def topgevel_2(g):
    """De vleugel rechts: de topgevel met zijn stijlen, de band met vierpassen en het brede raam."""
    c = 669.5; k = 1.47; f = lambda x, p=0.: 1050+abs(x-c)*k+p*math.hypot(1, k)
    q = topvlak(f, 603, c, 736, 1149); v = (646, 1107, 693, 1147); bk(g, q.difference(box(*v)), -1.4, -6, WIT)
    houtnet(g, [box(603, 1144, 736, 1150), box(c-28, 1100, c+28, 1105.6), box(641, 1080, 646, 1149), box(693, 1080, 698, 1149), box(652, 1078, 687, 1083), box(c-2.4, 1050, c+2.4, 1080), band_h([(630, 1149), (658, 1078)], 5), band_h([(709, 1149), (681, 1078)], 5), band_h([(654, 1100), (668, 1083)], 4), band_h([(685, 1100), (671, 1083)], 4)], 0, -6, binnen=q.difference(box(*v))); venster_h(g, v, 4, [1122], -.6, 5, 2.2, 2)
    # de band met vierpassen op een iets vooruitstekende balk
    vakwand(g, [606, 640, 656.6, 682.4, 699, 733], [1153, 1177], 2, 8, 5, kruis={(0, 0): '^', (4, 0): '^'})
    for x in (648.3, 669.5, 690.7): bk(g, unary_union([wentel_(box(x-6, 1159, x+6, 1171), 45, origin=(x, 1165))]), 2.6, -3, HOUT, [Point(x+3.4*a, 1165+3.4*b).buffer(2.2, quad_segs=4) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))])
    lig(g, 601, 739, 7, -4, 1149, 1153); lig(g, 601, 739, 8, -4, 1175.4, 1180.4); [dwars_h(g, x, lambda h: bk(h, [(0, 1180), (7, 1180), (7, 1183), (3, 1190), (0, 1196)], 2.4, -2.4)) for x in (606, 634, 705, 733)]
    wandvlak(g, (603, 0), (737, 0), lambda h, l: hout_2(h, l, [2.6, 30, 104, l-2.6], (1,), 4, 'x', schoor={(0, 1): '\\', (2, 1): '/'}.items()))
    for x in (651.6, 669.5, 688): bk(g, (x-1.8, 1184, x+1.8, 1232), 1, -5)
    wandvlak(g, (603, 0), (737, 0), lambda h, l: steen_2(h, l, [(29, 1268, 57, 1318), (77, 1268, 105, 1318), (29, 1350, 53, 1390), (76, 1350, 100, 1390)])); [bk(g, (a, y, a+w, y+9), 1.4, -3, N) for y in range(1348, 1388, 13) for a, w in ((603, 12 if y % 2 else 8), (737-(12 if y % 2 else 8), 12 if y % 2 else 8))]
    veer_h(g, [(c-69.5, f(c-69.5, 1)), (c, 1051), (c+69.5, f(c+69.5, 1))], 7, 13, 9.6); dwarskap(g, c, 1050, k, 70, 12, hm, 8, 6, PAN, dik=2.6); pionnen(g, B_209, 'nokvaan', (654, 976, 684, 1030), 667.8, [(c, 10, 2)], 1.1); hals(g, c, 10, [(2.4, 1051), (1.4, 1044), (2.6, 1040), (1.2, 1036), (.8, 1024)], STAAL, 1)


def balkons_2(g):
    # ---- het middenbalkon in twee lagen ----
    X0, X1, U0, U1 = 540., 603., -36., 24.
    for y in (1339, 1251): lig(g, X0-3, X1+3, U1+1, U0, y, y+5)
    for y0, y1 in ((1319, 1340), (1232, 1252)): balkon_2(g, [(X0, U0), (X0, U1), (X1, U1), (X1, 0)], y0, y1)
    for x in (543, 600): paal(g, (x, 1256), (x, GR), 5.6, U1-1, U1-6.6, 1); [lig(g, x-4, x+4, U1+.4, U1-8, y, y+4) for y in (1286, 1344, 1404)]
    boog = lambda a, e, y, d: Polygon([(a, y), (e, y), (e, y+d), *[((a+e)/2+(e-a)/2*math.cos(math.radians(t)), y+d-(d-3)*math.sin(math.radians(t))) for t in range(0, 181, 12)], (a, y+d)])
    bk(g, boog(545.8, 597.2, 1256, 28), U1-2, U1-5); bk(g, boog(545.8, 597.2, 1344, 14), U1-2, U1-5); wandvlak(g, (X0+1, U0), (X0+1, U1-6), lambda h, l: bk(h, boog(0, l, 1256, 22), 0, -3))
    # ---- het voorhuis links met de trap ----
    a, e, u0, u1 = 354., 417., -273., -140.; stoep = lambda h, l: steenwand(h, 0, l, 1345, GR)
    wandvlak(g, (a, u1), (e, u1), lambda h, l: steenwand(h, 0, l, 1345, GR, [box(27, 1366, 42, 1388)])); wandvlak(g, (a, u0), (a, u1), stoep); wandvlak(g, (e, u0), (a, u0), stoep); lig(g, a-4, e, u1+4, u0-4, 1340, 1346); bk(g, (a+27, 1366, a+42, 1388), u1-8, u1-9, GROND)
    balkon_2(g, [(e, u0), (a, u0), (a, u0+30)], 1319, 1340); balkon_2(g, [(a, u1-46), (a, u1), (e, u1)], 1319, 1340)
    dakschild(g, [(e, u0-8, 1234), (e, u1+8, 1234), (328, u1+8, 1259), (328, u0-8, 1259)], 9, 7, LEI, dik=2.4, buiten=(-.3, .01)); [bk(g, [(e, 1239), (332, 1262.6), (332, 1266), (e, 1244)], u+2, u-2) for u in range(int(u0), int(u1)+3, 33)]
    for u in (u1, u1-46, u0+30, u0+4): paal(g, (a+3, 1259), (a+3, 1340), 5.4, u, u-5, 1)
    lig(g, a, a+6, u1+2, u0-2, 1257, 1262); bk(g, boog(a+6, e, 1255, 24), u1-1, u1-4); bk(g, boog(a+6, e, 1255, 24), u0+4, u0+1); wandvlak(g, (a, u1-46), (a, u1), lambda h, l: bk(h, boog(0, l-5, 1260, 20), 0, -3))
    for i in range(9): lig(g, a-6-(i+1)*7, a-4, u1-50, u0+34, 1347+i*7, GR-.1*i, N)
    # ---- het zijbalkon rechts, met een deur op de begane grond ----
    a, e, u0, u1 = 737., 795., -273., -97.; kant = lambda h, l: steenwand(h, 0, l, 1345, GR)
    wandvlak(g, (a, u1), (e, u1), lambda h, l: (steenwand(h, 0, l, 1345, GR, [box(13, 1348, 43, 1404)]), deur_h(h, (13, 1348, 43, 1404), 2, -2, 5, 2.4, .7), bk(h, (8, 1404, 48, GR), 14, -4, N))); wandvlak(g, (e, u1), (e, u0), kant); wandvlak(g, (e, u0), (a, u0), kant)
    for y in (1339, 1251): lig(g, a, e+3, u1+3, u0-3, y, y+6)
    for y0, y1 in ((1319, 1340), (1232, 1252)): balkon_2(g, [(a, u1), (e, u1), (e, u0), (a, u0)], y0, y1)
    for u in (u1, u1-57, u0+61, u0+5): paal(g, (e-3, 1256), (e-3, 1340), 5.6, u, u-5.4, 1)
    bk(g, boog(a, e-6, 1256, 26), u1-1, u1-4); bk(g, boog(a, e-6, 1256, 26), u0+4, u0+1); [wandvlak(g, (e, v), (e, v-51), lambda h, l: bk(h, boog(0, l, 1256, 22), 0, -3)) for v in (u1-5.6, u1-62.6, u0+55.4)]


def huis_2(g):
    # ---- buitenmuren, met de klok mee van voren ----
    wandvlak(g, (446, -36), (603, -36), lambda h, l: (steen_2(h, l, [], [(117, 1266, 143, 1340), (117, 1352, 143, 1408)]), hout_2(h, l, [73, 101, 114.5, 145.5, l-2.6], (2,), 2, '|', schoor={(0, 1): '/'}.items())))
    bk(g, (517, 1155, 603, 1171), -36, -44, WIT); lig(g, 517, 603, -28, -44, 1168, 1174.4); [bk(g, (x, 1157, x+1, 1168), -35.6, -37) for x in (540, 556, 592)]
    wandvlak(g, (603, -36), (603, 0), lambda h, l: (steen_2(h, l), hout_2(h, l, [2.6, l-2.6])))
    zijde = [((737, 0), (737, -273), (50, 160, 215)), ((737, -273), (417, -273), (40, 110, 190, 260)), ((417, -273), (417, -97), (20, 120))]
    for p, q, xs in zijde:
        def wand(h, l):
            n = round(l/27); X = [2.6+(l-5.2)*i/n for i in range(n+1)]; R = [min(range(n), key=lambda i: abs((X[i]+X[i+1])/2-x-13)) for x in xs]; D = [(x, 1268, x+26, 1340) for x in xs] if l < 300 else []; G = [(x, 1268, x+26, 1318) for x in xs] if l > 300 else []; steen_2(h, l, G+([(x, 1350, x+24, 1390) for x in xs] if l > 300 else []), D); hout_2(h, l, X, R, 2, 'x', schoor={(0, 1): '\\', (n-1, 1): '/'}.items()); bk(h, [(0, 1166), (15, 1151), (l, 1151), (l, 1176), (0, 1176)] if l > 300 else (0, 1165, l, 1176), -.6, -7, WIT); l < 300 and p[0] > 700 and bk(h, (0, 1153, 30, 1176), -.6, -7, WIT)
        wandvlak(g, p, q, wand)
    wandvlak(g, (417, -97), (446, -97), lambda h, l: (steen_2(h, l), hout_2(h, l, [2.6, l-2.6], schoor={(0, 1): '\\'}.items()), bk(h, (0, 1130, l, 1176), -.6, -7, WIT))); wandvlak(g, (446, -97), (446, -63), lambda h, l: (steen_2(h, l), hout_2(h, l, [2.6, l-2.6])))
    wandvlak(g, (446, -63), (446, -36), lambda h, l: steenwand(h, 0, l, 1341, GR))
    # ---- het hoofddak met een wolfseind links en een schild rechts ----
    ye = 1168.; UA, UV = 2*UM2-hm(ye), hm(ye); yl = 1100.; dl = (yl-NM)/KM; yk = 1150.
    dakschild(g, [(466, UM2, NM), (650, UM2, NM), (741, UV, ye), (517, UV, ye), (517, hm(yk), yk), (413, hm(yk), yk), (413, UM2+dl, yl)], 9, 6.6, PAN, dik=3, buiten=(0, 1)); dakschild(g, [(466, UM2, NM), (650, UM2, NM), (741, UA, ye), (413, UA, ye), (413, UM2-dl, yl)], 9, 6.6, PAN, dik=3, buiten=(0, -1))
    dakschild(g, [(466, UM2, NM), (413, UM2+dl, yl), (413, UM2-dl, yl)], 9, 6.6, PAN, dik=3, buiten=(-1, .01)); dakschild(g, [(650, UM2, NM), (741, UV, ye), (741, UA, ye)], 9, 6.6, PAN, dik=3, buiten=(1, .01)); lig(g, 465, 651, UM2+2.4, UM2-2.4, NM-3, NM+3, PAN)
    wandvlak(g, (417, UA+8), (417, hm(yk)), lambda h, l: (bk(h, [(0, 1176), (0, ye-2), (58, yl+3), (58+2*dl-12, yl+3), (l, yk+4), (l, 1176)], 0, -6, WIT), bk(h, (l-58, 1173, l, 1178), 1, -28), [bk(h, (x, yl+4, x+5, 1174), .8, -.6) for x in (62, 92, 122, 152, 182)], bk(h, (44, 1134, 208, 1139), 1, -.6))); bk(g, (417, 1154, 446, 1176), hm(yk)-.1, hm(yk)-6, WIT); lig(g, 413, 446, hm(yk)+3, hm(yk)-2, yk, yk+4, LOOD)
    lig(g, 413, 741, UA+3, UA-2, ye-1, ye+4, LOOD); lig(g, 517, 603, UV+3, UV-2, ye-1, ye+3, LOOD)
    # ---- de zijgevel rechts met een wolfje ----
    c = 160.; k = 1.47; f = lambda x, p=0.: 1047+abs(x-c)*k+p*math.hypot(1, k)
    wandvlak(g, (738, 0), (738, -273), lambda h, l: (bk(h, topvlak(f, c-79, c, c+79, 1176), 0, -6, WIT, [box(c-17, 1108, c+17, 1146)]), venster_h(h, (c-17, 1108, c+17, 1146), 3, [1122], .4, 5, 2.2, 1.8), houtnet(h, [box(c-79, 1148, c+79, 1153), box(c-30, 1080, c-25, 1150), box(c+25, 1080, c+30, 1150), box(c-60, 1100, c+60, 1105), box(c-2.4, 1050, c+2.4, 1100)], 1, -1, binnen=topvlak(f, c-79, c, c+79, 1176, 5).difference(box(c-19, 1106, c+19, 1148))), [bk(h, [(c+s*12, f(c+12, 1)), (c+s*82, f(c+82, 1)), (c+s*82, f(c+82, 7)), (c+s*9, f(c+12, 7))], 8, 5) for s in (-1, 1)]))
    kx = lambda y: 650+(y-NM)*91/156
    for s in (-1, 1): dakschild(g, [(kx(1047), -c, 1047), (737, -c, 1047), (749, -c+s*10.2, 1062), (745, -c+s*10.2, 1062), (745, -c+s*82, f(c+82)), (kx(f(c+82)), -c+s*82, f(c+82))], 9, 6.6, PAN, dik=2.6, buiten=(.01, s))
    dakschild(g, [(737, -c, 1047), (749, -c+10.2, 1062), (749, -c-10.2, 1062)], 9, 6.6, PAN, dik=2.4, buiten=(1, .01)); lig(g, kx(1047), 738, -c+2, -c-2, 1044.6, 1049.6, PAN)
    # ---- dakkapel, schoorstenen en bekroningen ----
    dakkapel(g, 577, UV-4, 30, 1155, 1120, 1096, hm, 7, 5, PAN, over=5, raam=1); hals(g, 577, UV-3, [(2.4, 1097), (1.2, 1090), (2, 1086), (.2, 1074)], STAAL, 1)
    schoorsteen(g, 616, -128, 34, 26, 1086, 1003, 5.4); lantaarn(g, 539, -176, 1034, 983)
    for x, u, y in ((650, UM2, 968), (466, UM2, 994)): hals(g, x, u, [(3.4, NM-2), (1.6, 1007), (3.6, 1004), (1.2, 1000), (.7, (y+1000)/2), (.1, y)], STAAL, 1)
    pionnen(g, B_209, 'zijvaan', (721, 1009, 746, 1043), 733.4, [(738, -c, 3)], 1.1)
    topgevel_2(g); erker_2(g); balkons_2(g)


def fig_2c(g): huis_2(g)


# ---- De platte gronden ----
def fig_1d(g): plan(g, '1d', (106, 748, 256, 980), dun=2.2, fijn=1, h=16, vloer=2, wis=[(131.4, 822, 156.6, 896), (127, 847.6, 132, 870.4), (103, 872.6, 126.9, 900), (134, 942.8, 156.8, 981), (158, 943.7, 249, 949), (162, 829, 249, 835), (162, 895.6, 249, 902.4), (180, 690, 262, 749.5), (216, 834, 223, 892)],
    huis=[(157, 943.2, 251.6, 975), (220, 751, 251.6, 775.8), (110.4, 845, 126.7, 873.6)], vloeren=[(N, [(200, 960), (236, 765), (118, 860), (140, 920), (206, 765)])],
    bij=[(191.6, 750, 194, 778), (191.6, 750, 222.4, 752), (143, 821, 146.4, 841), (130, 840, 134, 843), (141, 840, 148.4, 843), (155.4, 840, 158, 843), (142.8, 848.6, 146, 886)], ramen=[(218.8, 752, 222.4, 776.4), (168, 937.6, 184.4, 943), (196, 937.6, 212.4, 943), (224, 937.6, 240.6, 943)], deuren=[(134, 840, 141, 843), (148.4, 840, 155.4, 843), (126.8, 847.6, 131.6, 870.4)],
    trap=[[recht(131.6, 848.6, 142.8, 886, 10, 'v'), bordes(131.6, 886, 156.4, 896), recht(146, 874, 156.4, 886, 4, '^')]], stoep=[recht(109.6, 874, 126.6, 897, 7, '^'), recht(137.4, 943, 156.8, 975, 6, '>')], pot=[(138.6, 827), (151, 827)])


def fig_1e(g): plan(g, '1e', (278, 774, 414, 962), dun=2.2, fijn=1, h=16, vloer=2, wis=[(287.6, 822, 297, 836.4), (288.4, 836.4, 312.6, 845.4), (294, 845, 325.4, 857), (344.8, 890.4, 376.4, 906.4), (317, 896, 344.8, 902.4), (376.4, 896, 403.6, 902.4), (354, 878, 372, 890.4)],
    bij=[(360.6, 781, 362.8, 797.4), (367, 781, 369.6, 797.4), (360.6, 795, 369.6, 797.4), (360.6, 809.4, 362.8, 831), (367, 809.4, 369.6, 831), (360.6, 809.4, 369.6, 811.6), (287, 831.6, 289.4, 836), (296, 831.6, 298, 836)], deuren=[(289.4, 831.6, 296, 836)], trap=[recht(295, 847, 324.8, 857, 11, '<')], pot=[(292.4, 826)], extra=[((348, 894, 373, 903.6), 7, 8.8, HOUT), ((352, 897, 369, 900.6), 2, 7, HOUT)])


def fig_2a(g): plan(g, '2a', (630, 770, 840, 922), dun=2.2, fijn=1, h=16, vloer=2, wis=[(767.8, 796, 794, 829.6)], huis=[(644, 776, 669, 828)], vloeren=[(N, [(656, 800), (806, 800), (806, 838), (732, 908)])], ramen=[(794.4, 806, 799, 818.4)], deuren=[(794.2, 831, 799, 843.6)], extra=[((779.4, 806, 782, 827), 2, 14, HOUT)],
    trap=[[recht(768, 806.6, 779, 828, 6, '^'), wentel(780.8, 806.6, 1.6, (768, 796.4, 794, 806.6), 180, 360, 6), recht(782.6, 806.6, 794, 827, 6, 'v')]], stoep=[recht(632, 793, 645, 829, 5, '>'), recht(820, 825, 837, 850, 6, '<')])


def fig_2b(g): plan(g, '2b', (872, 770, 1014, 922), dun=2.2, fijn=1, h=16, vloer=2, wis=[(980.4, 806.4, 1006.6, 828.4), (989.4, 802, 998.4, 807)], vloeren=[(N, [(940, 908)])], trap=[[recht(980, 815.6, 989.4, 827, 4, '^'), wentel(993.6, 815.6, 3, (980, 806.6, 1007, 815.6), 180, 360, 6), recht(998, 815.6, 1007, 827, 4, 'v')]])


@blad(B_209, 'Moderne vakwerkhuizen', (-26, 13), 1638)
def _(b, H):
    g = Gevel(b, H, B_209)
    for f in (fig_1a, fig_1b, fig_1d, fig_1e, fig_2a, fig_2b, fig_2c): f(g)
