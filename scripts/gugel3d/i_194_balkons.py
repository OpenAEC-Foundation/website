"""Gugel, plaat IV.56: balkons. Zes houten balkons met hun leuningen, vloer, balken en schoren, van voren en van opzij, en details van stijlen, schoren en vloerrand.
Elk balkon is een lichaam dat van de muur af naar voren steekt; het zijaanzicht is hetzelfde balkon, een kwartslag gedraaid."""
from i_59_verschillende_vloeren import *
from i_78_zichtbare_kappen import draai_78, dwars_78, stang_78, muur_78
from i_85_schoorsteenen import romp as romp_85
from i_139_balkprofielen import trek_
from i_163_loges import st, om_uit, kruis_163

B_194 = '228L'


# ---- bouwstenen: u is de afstand voor de muur ----
def V_(*P): return Polygon(trek_(*P)).buffer(0)


def uy(X, *P):
    """Een omtrek uit het zijaanzicht als [(y, u), ...]: X is de plaats van de muur, met een minteken als de muur links staat."""
    return [(y, round((X-x) if X > 0 else x+X, 2)) for x, y in (list(P[0].exterior.coords)[:-1] if hasattr(P[0], 'area') else trek_(*P))]


def kap4(g, x, u, P, mat=HOUT):
    """Leden rondom een vierkante stijl om de as (x, u): P = [(halve breedte, y), ...] van boven naar beneden."""
    e = .5; q = [(max(b, .06)-e, g.H-y) for b, y in omtreklijn(P)]; q = [*q, (-.46, q[-1][1]), (-.46, q[0][1])]; g.zet(mat, 5, [round(w, 2) for a, c in ((x-e, u-e), (x-e, u+e), (x+e, u+e), (x+e, u-e))[::-1] for w in (a, -c)], 1, [round(w, 2) for p in q[::-1] for w in p])


def stijl4(g, x, u, b, y0, y1, vel=0., mat=HOUT):
    """Een rechte vierkante stijl, zo nodig met afgeschuinde ribben."""
    h = b/2; v = [(-h, -h), (h, -h), (h, h), (-h, h)] if not vel else [(-h+vel, -h), (h-vel, -h), (h, -h+vel), (h, h-vel), (h-vel, h), (-h+vel, h), (-h, h-vel), (-h, -h+vel)]; g.zet(mat, 2, round(g.H-y1, 2), round(g.H-y0, 2), [round(w, 2) for a, c in v for w in (x+a, -u-c)])


def balk3(g, A, B, b, h, n=None, vel=0., mat=HOUT):
    """Een balk tussen twee punten (x, u, y) in de ruimte: b breed, h dik in de richting n (x, u, omhoog)."""
    a, e = (np.array([p[0], -p[1], g.H-p[2]], float) for p in (A, B)); d = e-a; L = float(np.linalg.norm(d)); d /= L; f = np.array([n[0], -n[1], n[2]], float) if n else np.array([0, 0, 1.]); f -= d*float(f@d); f /= np.linalg.norm(f); s = np.cross(f, d); p, q = b/2, h/2
    v = [(-p, -q), (p, -q), (p, q), (-p, q)] if not vel else [(-p+vel, -q), (p-vel, -q), (p, -q+vel), (p, q-vel), (p-vel, q), (-p+vel, q), (-p, q-vel), (-p, -q+vel)]
    g.b.d.append({'g': [[mat, 1, 0, round(L, 2), [round(w, 2) for c in v for w in c]]], 'm': [round(float(w), 5) for i in range(3) for w in (d[i], s[i], f[i], a[i])]})


def voor_(g, U, doe): draai_78(g, [1, 0, 0, 0, 0, 1, 0, -U, 0, 0, 1, 0], doe)


def zij_l(g, X, doe):
    """Teken op het vlak x = X dat naar links kijkt: x van de tekening is dan de afstand voor de muur."""
    draai_78(g, [0, 1, 0, X, -1, 0, 0, 0, 0, 0, 1, 0], doe)


def vloer_(g, x0, x1, u0, u1, y0, y1, d, n):
    """Vloerdelen evenwijdig aan de muur, van hoogte y0 bij de muur naar y1 vooraan."""
    w = (u1-u0)/n; f = lambda u: y0+(y1-y0)*(u-u0)/(u1-u0)
    for i in range(n): a, e = u0+i*w+.2, u0+(i+1)*w-.2; dwars_78(g, x0, x1, [(f(a), a), (f(e), e), (f(e)+d, e), (f(a)+d, a)])


def zijaanzicht(g, X, x0, doe, kant=1, dy=0.):
    """Zet een balkon van opzij neer: de muur komt op X; met kant 1 steekt het naar links, met -1 naar rechts, en het vlak x0 ligt vooraan. dy schuift het omhoog."""
    s = 1 if x0 >= 0 else -1; draai_78(g, [0, kant, 0, X, s, 0, 0, -s*abs(x0), 0, 0, 1, dy], doe)


# ---- 1: een balkon met andreaskruisen op zware consoles ----
def leuning_1(h, x0, x1, vakken, stijlen):
    """Een vak van de leuning: handregel, bovenregel, kruisen met een doorgaande middenregel, en de onderregel."""
    dwars_78(h, x0, x1, [(228, -8), (228, 8), (231, 9.4), (236, 9), (238, 6), (238, -6), (236, -9), (231, -9.4)]); st(h, (x0, 238.2, x1, 252), -5, 5); dwars_78(h, x0, x1, [(252, -6.4), (252, 6.4), (255.4, 6.4), (255.4, -6.4)])
    voet = box(x0, 330, x1, 354.6).difference(unary_union([Polygon([(a+4, 356), (a+4, 351), (a+7, 348.4), (e-7, 348.4), (e-4, 351), (e-4, 356)]) for a, e in vakken])); st(h, voet, -6, 6); dwars_78(h, x0, x1, [(325.6, -4), (325.6, 4), (330, 7), (330, -7)])
    for a, e in vakken: kruis_163(h, a, 255.4, e, 325.6, 8.6, -3.4, 3.4)
    for x in stijlen: st(h, (x-5, 255.4, x+5, 325.6), -4, 4); h.knop(x, 291, 6.2, 'k2.4+2 r1 k2+1.6 r.8', 5.4, STAAL, 1)
    st(h, (x0, 286, x1, 296), 2, 5.6)


KOP_1 = [(0, 203.6), (3, 205), [(6.4, 207.4), (9, 210)], (9.6, 214), (5, 216), (4.6, 219), (6.8, 222), (6.8, 225), (11.4, 227), (11.4, 230.6), (15.2, 232), (15.2, 236), (9.6, 237.4), (9.6, 240), (12, 250), (8.6, 251.4)]


def console_1(g, x):
    """De console: een zware arm, een muurstijl met voetstuk, een schoor en een tegenschoor."""
    b = 11; dwars_78(g, x-b, x+b, uy(-90, V_((90, 383.4), (250, 383.4), (255, 387), (259.4, 389), [(255, 393), (259.6, 398), (259, 406)], [(252, 411), (249.4, 414)], (249.4, 418), (90, 418))))
    stang_78(g, (x-b-2, 162.4, 399.6), (x+b+2, 162.4, 399.6), 6.4, HOUT, [(0, 4), (1.4, 6.2), (2*b+2.6, 6.2), (2*b+4, 4)])
    dwars_78(g, x-b, x+b, uy(-90, (90, 418.2), (107, 418.2), (107, 562), (90, 562))); dwars_78(g, x-b-4, x+b+4, uy(-90, (90, 562), (110, 562), (110, 566), (113, 568), (113, 575), [(110, 584), (102, 590), (95, 592)], (95, 598), (90, 598)))
    dwars_78(g, x-b+1, x+b-1, uy(-90, (107, 547), (240, 418.2), (211, 418.2), (107, 519))); dwars_78(g, x-b+4, x+b-4, uy(-90, (107, 430), (151, 477), (167.4, 461.4), (124, 418.2)))
    for y0, y1, e in ((393, 401, 2.4), (406, 418, 1.2)): st(g, (x-b-.8, y0, x+b+.8, y1), 158 if y0 > 400 else 150, 161.4+e)
    [st(g, (x+k*6.4-1.8, 406, x+k*6.4+1.8, 417.6), 160, 164.6) for k in (-1, 0, 1)]; [st(g, (x+k*7-2.2, 577, x+k*7+2.2, 590), 16, 24) for k in (-1, 0, 1)]; [st(g, (x+s*b-1.4, 432, x+s*b+1.4, 542), 16.6, 18) for s in (1, -1)]


def balkon_1(g, x1, consoles):
    U = 148.; X = 335.
    om_uit(g, [(322, 0), (322, 160), (x1, 160)], [(0, 353.4), (5, 353.4), (6, 356), (6, 360), (3, 361.6), [(1, 364), (0, 368)], (0, 380), (1.4, 381), (1.4, 383.2)], HOUT, 0, 26); dwars_78(g, 322, x1, [(357.4, 0), (357.4, 20), (383.2, 20), (383.2, 0)])
    for x in [x for x in (334, 377, 420, 463, 506, 549, 588) if x < x1-6]: st(g, (x-7, 359, x+7, 383), 20, 134)
    vloer_(g, 324, x1, 1, 159, 347, 352.4, 5.6, 11); kap4(g, X, U, KOP_1); stijl4(g, X, U, 19, 250, 331, 1.6); stijl4(g, X, U, 25, 330, 353.4)
    pan = [(350, 398), (408, 458), (468, 523), (533, 588)]; voor_(g, U, lambda: leuning_1(g, X+8, x1, [(a, min(e, 588)) for a, e in pan if e <= x1], [x for x in (403, 463, 528, 591) if x < x1-1]))
    zij_l(g, X, lambda: leuning_1(g, 0, U-8, [(5, 64), (73, 133)], [68.6])); stijl4(g, X, 3, 5, 228, 353)
    for x in consoles: console_1(g, x); piramide(g, (x-5, 363, x+5, 377), 161, 5, HOUT)


def fig_1(g):
    gat = [box(480, 188, 640, 353), box(500, 467, 640, 610)]; muur = V_((286, 180), (594, 180), (594, 384), (601, 388), (605, 420), (601, 455), (604, 500), (600, 560), (603, 605), (286, 605)); st(g, muur.difference(unary_union(gat)), -26, 0, WIT)
    for v in ((480, 188, 594, 353), (500, 467, 600, 605)): st(g, v, -20, -17, GLAS); g.lijst([(v[0], v[3]), (v[0], v[1]), (v[2], v[1])][::1], [(-9, -20), (-9, -10), (-5, -8), (-4, -4), (0, -4), (0, -20)], 0, 0, HOUT, 0); st(g, ((v[0]+v[2])/2-2.6, v[1]+6, (v[0]+v[2])/2+2.6, v[3]), -22, -9)
    dwars_78(g, 282, 321, [(355, 0), (355, 12), (361, 12), (363, 8), (366, 6), (376, 6), (379, 10), (383, 10), (383, 0)], N); g.lijst([(500, 605), (500, 467), (602, 467)], [(0, 0), (0, 3), (3, 4), (5, 2), (5, 0)], 0, 0, N, 0)
    balkon_1(g, 594, (332, 463)); n = (0, 128, -133); f = lambda y, o=0.: 17+(547-y)*133/128-9+o
    balk3(g, (343, f(428), 428), (453, f(540), 540), 17, 9, n, 1.6); balk3(g, (343, f(540, -5), 540), (453, f(428, -5), 428), 17, 9, n, 1.6); stang_78(g, (398, f(484, -4), 484), (398, f(484, 10), 498), 7.4, STAAL, [(0, 7.4), (14, 7.4), (17, 5), (19, 0.4)])


def fig_1a(g):
    def doe():
        balkon_1(g, 380, (333,)); st(g, (326, 185, 380, 600), -11, 0, WIT); dwars_78(g, 326, 380, uy(-90, (64, 342), (89.6, 342), (89.6, 418), (94, 424), (92, 458), (84, 466), (82, 478), (64, 478)), N)
    zijaanzicht(g, 90, -380, doe, -1)


# ---- 2: een balkon met traliewerk, voor een venster met maaswerk ----
def leuning_2(h, x0, x1, y=0.):
    """Handregel met nagelkoppen, ruitvormig latwerk in twee lagen en een onderregel."""
    dwars_78(h, x0, x1, [(238, -8), (238, 8), (241, 9), (244, 8.4), (247, 6), (250, 5.4), (250, -5.4), (247, -6), (244, -8.4), (241, -9)]); st(h, (x0, 250, x1, 257), -4.4, 4.4); n = round((x1-x0-14)/16.6); [h.knop(x0+7+(x1-x0-14)*i/n, 253.4, 2.3, 'k1.2+1.6 r1.1', 4.4, STAAL, 1) for i in range(n+1)]
    dwars_78(h, x0, x1, [(257, -5), (257, 5), (260, 6), (260, -6)]); dwars_78(h, x0, x1, [(322.6, -5), (322.6, 5), (327, 7), (330, 7.6), (333.4, 6), (333.4, -6), (330, -7.6), (327, -7)]); veld = box(x0, 260, x1, 322.8); m = (x0+x1)/2
    for s, a, e in ((1, -3.2, 0), (-1, 0, 3.2)):
        k = -12
        while k < 13:
            c = m+33.2*k; k += 1; L = LineString([(c-s*60, 291.4-60), (c+s*60, 291.4+60)])
            for b, o in ((3.3, 0), (1.5, .9)): [st(h, p, a if not o else (e if s < 0 else a-o), e if not o else (e+o if s < 0 else a), klein=.5) for p in delen(L.buffer(b, cap_style=2).intersection(veld)) if p.area > 1]
    voet = box(x0, 333.4, x1, 353.6); l = x1-x0; n = max(1, round(l/60)); voet = voet.difference(unary_union([Polygon([(x0+l*i/n+7, 355), (x0+l*i/n+7, 350), (x0+l*i/n+10, 347), (x0+l*(i+1)/n-10, 347), (x0+l*(i+1)/n-7, 350), (x0+l*(i+1)/n-7, 355)]) for i in range(n)])); st(h, voet, -5, 5)


KOP_2 = [(0, 215.4), (16.6, 221.6), (16.6, 224), (15, 225), (15, 227), (12.6, 229), (12.6, 236.4), (15, 237.4), (15, 239.6), (13, 240.4)]


def balkon_2(g, x1, half=1):
    X, U = 656., 135.; V = [(643, 0), (643, 148), (x1, 148)]
    om_uit(g, V, [(0, 353.6), (17, 353.6), (17, 357.4), (13, 359.4), (13, 362), (11, 363), (11, 366.6), (9, 368), (9, 383), (12.4, 384.6), (12.4, 387), (6, 389), (5, 393.6)], HOUT, 0, 14); vloer_(g, 646, x1, 0, 146, 351, 354, 6, 9)
    dwars_78(g, 644, x1, [(362, 0), (362, 18), (393, 18), (393, 0)]); [st(g, (x-8, 362, x+8, 393), 18, 134) for x in (656, 702, 748, 794, 840) if x < x1-9]
    for u in (U, 11.):
        kap4(g, X, u, KOP_2); stijl4(g, X, u, 26, 240, 325.6, 3); kap4(g, X, u, [(13, 325), (16, 328), (16, 332), (17.4, 334), (17.4, 353.6)]); stijl4(g, X, u, 26, 393.6, 475, 3)
        [g.knop(X+e*6, 233, 1.7, 'k.9+1.2 r.8', u+12.6, STAAL, 1) for e in (-1, 0, 1)]
    voor_(g, U, lambda: leuning_2(g, X+13, x1)); zij_l(g, X, lambda: leuning_2(g, 24, U-13))
    # de zijkant onder de vloer: een raamwerk met een opening, het dekstuk en de gesneden console
    om_uit(g, [(643, 0), (643, 148), (669, 148), (669, 0)], [(0, 475), (4, 475.4), (5, 478), (5, 481), (2, 483), (0, 486.6)], HOUT, 0, 12); gat = box(920, 415, 1010, 456).difference(unary_union([Point(965, 415).buffer(4, 5), Point(965, 456).buffer(4, 5), Point(920, 435).buffer(4, 5), Point(1010, 435).buffer(4, 5)]))
    vak = box(918, 393.8, 1016, 475).difference(gat); zij_l(g, X, lambda: [st(g, affinity.scale(vak, -1, 1, origin=(520, 0)), -5, 5), [g.knop(1040-x, y, 3.4, 'k1.4+1.4 r1', 13, STAAL, 9) for x in (905, 1027) for y in (407, 464)]])
    c = V_((1040, 487), (894, 487), [(893, 491), (897, 495), (904, 497)], [(906, 502), (904, 508)], (898, 511), [(910, 509.6), (922, 513), (936, 514)], [(943, 508), (946, 507)], (948, 514), [(953, 520), (958, 517)], [(966, 511), (980, 509.6), (995, 515), (1008, 527), (1013, 543), (1010, 556)], (1006, 560), (1016, 566), [(1010, 572), (1011, 578)], [(1020, 577), (1030, 581)], (1040, 591)); [dwars_78(g, a, e, uy(1040, d)) for a, e, d in ((X-11, X-3.6, c), (X-3.6, X+3.6, c.intersection(affinity.translate(c, 4, -4))), (X+3.6, X+11, c))]
    for x in (X-11.6, X+11): draai_78(g, [0, 1, 0, x, -1, 0, 0, 0, 0, 0, 1, 0], lambda: [st(g, LineString([(1040-a, b) for a, b in W]).buffer(1., 3), -.8, .8) for W in (voluut(937, 503, 5.4, -1, 0, 1.4), voluut(900, 505, 5, 1, 90, 1.3), voluut(1033, 577, 5, -1, 180, 1.3), vloei([(1012, 545), (1008, 530), (996, 518), (980, 513), (966, 514)], 5))])
    if half: return
    p = V_((669, 394), (760, 394), (757, 400), (755, 410), [(748, 412), (742, 418)], [(735, 414), (728, 420)], [(716, 416), (704, 418), (690, 426), (681, 440), (682, 452)], (688, 459), [(680, 462), (676, 470)], (669, 474)); st(g, p.difference(rozet_x(685, 406)), 130, 140); st(g, affinity.scale(p, -1, 1, origin=(799, 0)).intersection(box(0, 0, x1, 9e3)), 130, 140)
    for x, y in ((735, 407), (753, 401)): st(g, LineString(voluut(x, y, 4.6, 1, 0, 1.3)).buffer(.9, 3), 139.6, 141.4)


def rozet_x(x, y): return unary_union([affinity.rotate(Polygon([(x-1.4, y), (x-2.6, y-7), (x, y-9), (x+2.6, y-7), (x+1.4, y)]), a, origin=(x, y)) for a in range(0, 360, 60)]).buffer(0)


def venster_2(g, x1):
    """Het venster onder het balkon: een ronde boog over twee kleinere, met een roos ertussen."""
    c, y = 799., 540.; onder = 598.; R = box(0, 0, x1, 9e3); boog = lambda cx, r: Point(cx, y).buffer(r, 32).intersection(box(0, 0, 9e3, y)).union(box(cx-r, y-.1, cx+r, onder))
    groot = boog(c, 126); muur = box(640, 394, x1, onder); g.blokken((640, 394, x1, onder), 9, 46, uit=0, diep=24, gaten=[groot], voeg=1.2)
    klein_ = [boog(k, 47) for k in (740, 858)]; roos = Point(c, 460).buffer(23, 20)
    vier = unary_union([Point(c+a, 460+b).buffer(10.4, 8) for a, b in ((9.6, 0), (-9.6, 0), (0, 9.6), (0, -9.6))]); spie = [unary_union([Point(s*(737-c)+c+a, 454+b).buffer(5.4, 6) for a, b in ((-8, 7), (6, 8), (6, -5))]) for s in (1, -1)]
    st(g, groot.difference(unary_union([*klein_, vier, *spie])).intersection(R), -20, -10, N); st(g, groot.intersection(R), -18.4, -16.4, GLAS)
    knip = lambda P: [q for q in (LineString(P).intersection(R),) if not q.is_empty and q.geom_type == 'LineString']; a1 = lambda r: math.degrees(math.acos(max(-1, min(1, (x1-c)/r))))
    for r, w in ((126, 'r3+4 k5+3 h5-6 r2'), (110, 't4+2.4')): g.lijst([(c-r, onder), *cirkelboog(c, y, r, 180, a1(r) if x1-c < r else 0, stap=4)], w, -10 if r < 120 else -2, 0, N, 8)
    for k in (740, 858):
        for r, w in ((47, 'k4+3 r2 h4-3'), (57, 't3+2')): P = [(k-r, onder), *cirkelboog(k, y, r, 180, 0, stap=5), (k+r, onder)]; [g.lijst(list(q.coords), w, -10, 0, N, 8) for q in knip(P)]
    for r, w in ((23, 't3.6+3'), (31, 'k3+3 r3 k3-3')): g.lijst(cirkelboog(c, 460, r, 0, 360, stap=8)[:-1][::-1], w, -10, 1, N, 8)
    for v in (*[(k-1.2, 494, k+1.2, onder) for k in (739, 856)], *[(k-46, 542, min(k+46, x1), 544.6) for k in (740, 858)]): st(g, v, -16.6, -14, HOUT)


def fig_2(g): balkon_2(g, 862, 0); venster_2(g, 862)


def fig_2a(g):
    def doe(): balkon_2(g, 730); st(g, (640, 340, 730, 591), -8, 0, N)
    zijaanzicht(g, 1040, 636, doe)


# ---- 3: een balkon van gedraaide stijlen op gedraaide schoren ----
STIJL_3 = [[(0, 1132), (4, 1133.4), (12, 1139), (13, 1144), (10, 1147), (10, 1150), (18.5, 1151), (18.5, 1155), (13, 1157), (12, 1160), ('t', 1161, 1165, 14), (12, 1166), (14, 1170)], (1171, 1199, 14.4),
           [(13, 1199), (13, 1203), ('t', 1204, 1210, 15.6), (13, 1211), (13.4, 1215), (11, 1218), (11, 1225), [(13, 1229), (15.4, 1234)], (15.4, 1237), (12, 1240), (12, 1248), (14, 1250)], (1250, 1278, 14.4),
           [('t', 1278, 1283, 15.6), (11, 1285), (11, 1296), [(13.4, 1299), (14.8, 1304)], (14.8, 1345), [(14, 1348), (12, 1351)], ('t', 1354, 1365, 16.4), [(12, 1367), (14.4, 1370), (15, 1375)], (15, 1410), [(14, 1416), (12, 1420)], (12, 1425), (11, 1431), ('t', 1432, 1438, 15), (12, 1438), (12, 1441)], (1441, 1469, 14.4),
           [(11, 1469), ('t', 1470, 1474, 13), [(11, 1475), (14.8, 1482)], (14.8, 1487), (9, 1490), (12, 1494)], (1494, 1522, 17)]
SPIL_3 = [[(0, 1201), [(4.6, 1206), (6.4, 1212)], (4, 1217), (11, 1218.6), (11, 1221), (5, 1224), (6.4, 1230), (4.6, 1236), (6, 1240), (5, 1250)], (1250, 1276, 7.6),
          [(5, 1276), ('t', 1280, 1285, 11), (5, 1286), (6, 1294), (4.6, 1300), (5, 1335), [(9, 1342), (10, 1347)], (4.6, 1353), ('t', 1355, 1365, 8.6), (5, 1367), [(10, 1371), (10, 1376), (6, 1381)], (4.6, 1385), (4.6, 1420), (6, 1428), ('t', 1431, 1437, 11), (5, 1440)], (1440, 1468, 7.6), [(4, 1468), [(8, 1478), (10, 1486)], (4, 1493), (9, 1498), (9, 1500), (5, 1506), (0, 1511)]]


def spil(g, x, u, L, k=1., y0=0., r=1., mat=HOUT):
    """Een gedraaide stijl met vierkante blokken: een lijst is draaiwerk [(straal, y), ...], een drietal (van, tot, halve breedte) een blok; k schaalt om y0."""
    f = lambda y: y0+y*k
    for d in L:
        if isinstance(d, tuple): stijl4(g, x, u, 2*d[2]*k*r, f(d[0]), f(d[1]), .7*k, mat)
        else: gedraaid(g, x, u, [[(a*k*r, f(b)) for a, b in p] if isinstance(p, list) else ('t', f(p[1]), f(p[2]), p[3]*k*r) if p[0] == 't' else (p[0]*k*r, f(p[1])) for p in d], mat=mat)


def regel_3(g, x0, x1, u, k, y0):
    """De drie regels van de leuning, met hun leden."""
    f = lambda P: [(y0+y*k, w*k) for y, w in P]; q = lambda P: dwars_78(g, x0, x1, [(y, u+w) for y, w in f([*P, *[(y, -w) for y, w in P[::-1]]])])
    q([(1171, 9), (1173, 12), (1178, 12), (1182, 8), (1188, 8), (1192, 11), (1198, 11), (1199, 8)]); q([(1253, 6), (1256, 9), (1262, 9), (1266, 7), (1270, 7), (1273, 9), (1275, 8)]); q([(1445, 6), (1448, 9), (1455, 9), (1458, 7), (1463, 7), (1466, 9), (1468, 8)])


def bout_3(g, x, u, y, k, kant=0):
    """De ronde knop op een blok, naar voren of naar opzij."""
    if not kant: g.knop(x, y, 10.4*k, f'r{1.6*k}+{2.4*k} k{2*k}+{1*k} h{3*k}-{2*k} k{3*k}+{2.4*k} r{.8*k}', u, HOUT, 2)
    else: stang_78(g, (x, u, y), (x+kant*13*k, u, y), 3, HOUT, [(0, 10*k), (3*k, 10*k), (5*k, 7*k), (12*k, 1.4*k)])


def schoor_3(g, x, A, B, r=7.):
    """Een gedraaide schoor van de muur naar de vloerbalk: ringen bij de einden, daartussen een ronde stok."""
    L = math.dist(A, B); P = [(0, r), (16, r), (17, r*1.3), (20, r*1.3), (21, r*.8), (24, r*.8), (25, r*1.3), (28, r*1.3), (29, r*.7), (33, r), (L*.62, r*.86), (L*.62+3, r*1.4), (L*.62+8, r*1.2), (L*.62+10, r*.8), (L*.62+16, r), (L*.62+17, r*1.3), (L*.62+20, r*1.3), (L*.62+21, r), (L, r)]; stang_78(g, (x, *A), (x, *B), r, HOUT, P)


def fig_3(g):
    U = 80.; k, o = .5, 638-1132*.5; F = lambda y: o+y*k; c = 285.4; R, yc = 276., 1239.
    muur = V_((70, 612), (180, 612), (393, 612), (500, 612), (505, 700), (498, 800), (520, 860), (524, 900), (516, 980), (520, 1048), (70, 1048)); boven = box(179, 600, 393, 836); onder = Polygon([(177, 1050), (177, 985), *cirkelboog(c, yc, R, 113, 67, stap=2), (393.6, 985), (393.6, 1050)]); rug = Polygon([*cirkelboog(c, yc, R+59, 113, 67, stap=2), *cirkelboog(c, yc, R, 67, 113, stap=2)])
    g.baksteen((70, 612, 524, 1048), 42, 25, [boven, onder, rug.buffer(.6)], 0, 1.1, diep=30, buiten=muur); st(g, muur.buffer(-1.4).difference(unary_union([boven, onder]).buffer(1)), -29, -1.1, MORTEL)
    [g.boogstenen(c, yc, R+a+.4, R+a+29, 9, 0, s, e, 1.1, BAK, 30) for a in (0, 29.4) for s, e in ((113, 95.1), (84.9, 67))]; g.vlak([(256, 885), (314.6, 885), (309, 965), *cirkelboog(c, yc, R, 85, 95, stap=2), (262, 965)], 4, 30, N)
    for v in ((179, 612, 393, 836), (177, 966, 393.6, 1048)): w = box(*v).intersection(onder) if v[1] > 900 else box(*v); st(g, w, -26, -23, GLAS); st(g, w.difference(w.buffer(-7, join_style=2)), -27, -14); st(g, (c-3, v[1]+5, c+3, v[3]), -27, -15)
    dwars_78(g, 70, 516, [(863, 0), (863, 9), (868, 9), (870, 6), (878, 5), (881, 3), (881, 0)], N)
    # vloer, leuning en stijlen
    om_uit(g, [(112, 0), (112, U+9), (459, U+9), (459, 0)], [(0, 834.6), (8, 834.6), [(9.6, 836), (9.6, 838)], (8, 840), (5, 841), (5, 843.4), (2, 845)], HOUT, 0, 12); vloer_(g, 114, 457, 1, U+7, 835, 836.4, 8, 6); om_uit(g, [(116, 0), (116, U+7), (455, U+7), (455, 0)], [(0, 845), (0, 858), (1.6, 859.4), (1.6, 861.6)], HOUT, 0, 9)
    for x in (121.6, 450): spil(g, x, U, STIJL_3, k, o); [bout_3(g, x, U+7.2, F(y), k) for y in (1185, 1264, 1455)]; [bout_3(g, x+s*7.2, U, F(y), k, s) for s in ((-1,) if x < 200 else (1,)) for y in (1185, 1264, 1455)]; spil(g, x, 5, STIJL_3, k, o)
    regel_3(g, 121.6, 450, U, k, o); [spil(g, x, U, SPIL_3, k, o) for x in (153, 179, 204, 259.6, 286, 312, 366, 393, 420)]; [spil(g, x, U, [[(7, 1171), (12, 1172)], *STIJL_3[2:7:1], [(11, 1469), ('t', 1470, 1474, 13), [(11, 1476), (14.8, 1487)], (9, 1494), (12, 1500), (6, 1510), (0, 1514)]], k, o, .82) for x in (232, 340)]
    for x in (121.6, 450): draai_78(g, [0, -1, 0, x, 1, 0, 0, 0, 0, 0, 1, 0], lambda: (regel_3(g, -U, -5, 0, k, o), [spil(g, -u, 0, SPIL_3, k, o) for u in (24, 43, 62)]))
    for x in (121.6, 450):                                                     # de consoles
        st(g, (x-9, 845.4, x+9, 866), 0, U+9); [st(g, (x-10, 845, x+10, 866.4), U-7, U+10.4)]; bout_3(g, x, U+10.4, 855, .56); gedraaid(g, x, U, [(8, 866), (8.6, 868), [(8, 870), (3, 874)], (0, 876)], mat=HOUT)
        schoor_3(g, x, (5, 962), (U-6, 864), 5.6); schoor_3(g, x, (5, 926), (44, 864), 5.4); muurklos_3(g, x)


def muurklos_3(g, x, k=.5, X=391., Y=835., y0=1198., b=9.):
    """De muurstijl met zijn voluut, en het kraagstuk onder de balk, naar het detail."""
    f = lambda P: [(Y+(y-y0)*k, (X-a)*k) for a, y in P]; dwars_78(g, x-b, x+b, f(trek_((391, 1340), (380, 1340), (379, 1486), (371, 1486), [(367, 1492), (367, 1502), (373, 1509), (380, 1508)], (377, 1514), (383, 1524), (378, 1526), (378, 1532), (384, 1535), (380, 1544), (391, 1546)))); y = Y+(1498-y0)*k
    stang_78(g, (x-b-1.6, (X-379)*k, y), (x+b+1.6, (X-379)*k, y), 4, HOUT, [(0, 8*k), (1.4, 9.4*k), (2*b+1.8, 9.4*k), (2*b+3.2, 8*k)]); dwars_78(g, x-b+1, x+b-1, f(trek_((391, 1260), (335, 1260), [(331, 1265), (331, 1273), (338, 1281), (350, 1282)], [(362, 1282), (371, 1290), (374, 1300)], (370, 1302), [(369, 1312), (375, 1318), (382, 1318)], (382, 1332), (391, 1332))))


def fig_3a(g):
    spil(g, 125, 0, STIJL_3); [bout_3(g, 125, 14.4, y, 1.) for y in (1185, 1264, 1455)]; [bout_3(g, 110.6, 0, y, 1., -1) for y in (1185, 1264, 1455)]; regel_3(g, 125, 230, 0, 1., 0.); spil(g, 190, 0, SPIL_3)
    dwars_78(g, 88, 228, [(1522, -26), (1522, 26), (1526, 28), (1530, 25), (1534, 25), (1538, 23), (1541, 23), (1541, -26)]); st(g, (106, 1541, 139, 1545.6), -20, 18)


def fig_3b(g):
    W = lambda *P: V_(*P); D = -26.
    spil(g, 281, -9, [[(17, 1134), (17, 1157), [(16, 1159), (14.6, 1160)], ('t', 1161, 1167, 18), (14.6, 1168), (17, 1171)], (1171, 1198, 17)]); st(g, (373, 1140, 390, 1198), -20, -4)
    st(g, (372, 1159, 391, 1168), -21, -3)
    vl, vr = W([(252, 1198), (246, 1200), (245, 1207), (252, 1216)], (258, 1219), (324, 1219), (328, 1210), (322, 1204), (326, 1198)), W((334, 1198), (374, 1198), (374, 1210), (334, 1210), (330, 1205)); [(st(g, v, -60, -1.2), st(g, v, -1.2, 0, KOPS)) for v in (vl, vr)]
    st(g, W((263, 1219.4), (322, 1219.4), (325, 1226), (320, 1234), (324, 1244), (319, 1252), (322, 1260), (263, 1260)), D, -3); st(g, W((336, 1210.4), (374, 1210.4), (374, 1260), (330, 1260), (334, 1246), (329, 1238), (336, 1228), (331, 1220)), D, -3); st(g, (262, 1218, 301, 1261), D-3, 1); st(g, (302, 1219.4, 320, 1230), -3, 0)
    gedraaid(g, 281, -13, [(16, 1261), (17, 1264), [(15, 1268), (6, 1274)], (0, 1277)], mat=HOUT); stang_78(g, (262, -13, 1240), (244, -13, 1240), 6, HOUT, [(0, 13), (3, 13), (6, 9), (14, 4), (17, .4)])
    for A, B in (((376, -13, 1451), (268, -13, 1300)), ((378, -13, 1382), (312, -13, 1282))):
        L = math.dist(A, B); r = 9.4; P = [(0, r), (30, r), (31, r*1.35), (36, r*1.35), (37, r*.8), (41, r), (44, r*1.35), (48, r*1.35), (49, r*.7), (56, r*1.), (L-66, r*.86), (L-60, r*1.42), (L-52, r*1.3), (L-49, r*.84), (L-44, r), (L-33, r), (L-32, r*1.3), (L-28, r*1.3), (L-27, r*.8), (L-19, r*1.36), (L-13, r*1.2), (L-9, r*.7), (L, r*.5)] if L > 150 else [(0, r), (34, r), (35, r*1.35), (40, r*1.35), (41, r*.8), (46, r), (60, r), (61, r*1.35), (66, r*1.35), (67, r*.8), (72, r), (92, r), (93, r*1.3), (97, r*1.3), (98, r*.8), (106, r*1.3), (112, r), (L, r*.5)]
        stang_78(g, A, B, r, HOUT, P)
    draai_78(g, [0, 1, 0, 391, 1, 0, 0, 13, 0, 0, 1, 0], lambda: muurklos_3(g, 0, 1., 391., 1198., 1198., 12.)); muur_78(g, (391.4, 1140, 400, 1553), -2, -30, 10.6, 9, zij=(0, 1))


# ---- 4: een balkon met uitgezaagde planken ----
def zaag_4(X, x0, x1):
    """De planken tussen x0 en x1, met openingen op de naden X en in het midden van elke plank."""
    h = lambda x, P: Polygon([(x+a, y) for a, y in P]+[(x-a, y) for a, y in P[::-1]]).buffer(0); G, O = [], []
    for x in X:
        G += [h(x, [(.3, 706), (.3, 710), (3.2, 714), (1, 718), *vloei([(1, 718), (6, 719), (8, 723), (4, 729), (3.4, 732)], 4), *vloei([(3.4, 732), (7.4, 736), (8, 743), (5.6, 756), (2.4, 768)], 4), (.3, 775), (.3, 777), (3, 780), (.3, 783), *vloei([(.3, 783), (6, 784), (7, 788), (3, 793)], 4), (.3, 797)])]; O.append(h(x, [(.3, 806), (.3, 808), (3, 811), (1, 814), (6.4, 820), (1, 826), (3, 833), (.3, 834)]))
    for a, b in zip(X, X[1:]):
        m = (a+b)/2; G += [unary_union([Point(m-2.7, 715).buffer(2.9, 6), Point(m+2.7, 715).buffer(2.9, 6), Polygon([(m-5.2, 716), (m+5.2, 716), (m, 725)])]), h(m, [(1, 753), (2.6, 757), (1.4, 760), (5, 767), (5.4, 771), (0.1, 772)])]; O += [Point(m, 818).buffer(3.6, 8)]
    onder = unary_union([box(x0, 806, x1, 828)]+[Point((a+b)/2+s*4.6, 828).buffer(3.8, 6) for a, b in zip(X, X[1:]) for s in (-1, 1)]).intersection(box(x0, 806, x1, 833)); return box(x0, 706, x1, 798).difference(unary_union(G)), onder.difference(unary_union(O))


def vak_4(h, x0, x1, X):
    a, b = zaag_4(X, x0, x1); st(h, a, -2.4, 2); st(h, b, -2.4, 2); dwars_78(h, x0, x1, [(796.6, -5), (796.6, 6), (799, 8), (804, 8), (807.4, 5), (807.4, -5)]); [h.knop((p+q)/2, 801.6, 1.8, 'k1+1.2 r.8', 8, STAAL, 1) for p, q in zip(X, X[1:])]


def bovenrand_4(h, x0, x1, stijlen):
    """De open rand boven de handregel: een lat met kruisen tussen dubbele stijltjes."""
    dwars_78(h, x0, x1, [(660, 4), (660, 18), (663, 19), (666.4, 17), (666.4, 5)]); dwars_78(h, x0, x1, [(695, -9), (695, 24), (699, 26), (701, 24), (703, 18), (707, 14), (707, -7), (703, -9)])
    for x in stijlen: st(h, (x-2.6, 666.4, x+2.6, 695), 8, 14)
    for a, e in zip(stijlen, stijlen[1:]):
        if e-a > 25: kruis_163(h, a+2.6, 666.4, e-2.6, 695, 4.4, 8.6, 13.4, vel=.4)


def balkon_4(g, x1, consoles):
    U = 129.; X = 560.; J = [570.6, 596, 621.4, 646.6, 672]; K = [694, 719.4, 744.8, 770.2, 795.6, 821, 846.4]
    for x in consoles:
        stijl4(g, x, U, 21, 707, 849, 1.6); arm = [(1040-2, 857), (902, 857), (902, 848), (898, 848), (882, 860), (882, 873), [(888, 875), (891, 878)], (891, 882.6), (1038, 882.6)]
        dwars_78(g, x-9, x+9, uy(1038, *arm)); balk3(g, (x, 137, 847), (x, 161, 865.6), 30, 3.4); kap4(g, x, U, [(10.6, 846), (13.6, 850), (13.6, 861), (12, 864), (13.4, 866), (13.4, 868), (9, 868.4)])
        zaag = box(x-10, 882.8, x+10, 940).difference(unary_union([Point(x-2.6, 911).buffer(3, 6), Point(x+2.6, 911).buffer(3, 6), Polygon([(x-5.2, 912), (x+5.2, 912), (x, 922)]), Point(x-3, 897).buffer(1.8, 5), Point(x+3, 897).buffer(1.8, 5)])); st(g, zaag, 131, 137); stijl4(g, x, U-1, 14, 882.8, 936); [st(g, (x-10.6, y, x+10.6, y+4), U-9, U+9.4) for y in (883, 893, 902, 928, 936)]
        # muurstijl en schoor
        st(g, (x-11, 882.8, x+11, 976), 0, 18); om_uit(g, [(x-11, 0), (x-11, 18), (x+11, 18), (x+11, 0)], [(0, 975), (7, 976), (8, 979), (8, 983), (3, 985), (3, 988), (0, 990), (0, 997), (-3, 999)], HOUT, 1, 3); st(g, (x-8, 998, x+8, 1015.6), 0, 13); [st(g, (x-6, y, x+6, y+3), 17.6, 19.6) for y in (948, 955, 962)]
        dwars_78(g, x-6, x+6, uy(1038, V_((935, 882.8), [(940, 890), (947, 893)], (951, 899), (959, 900), [(969, 912), (983, 930), (993, 938)], (1000, 938.6), (1003, 947), (1009, 951), (1011, 957), (1020, 966), (1020, 940), (966, 882.8))))
    dwars_78(g, 552, x1, uy(1038, (920, 838.6), (940, 837.6), (940, 856.8), (920, 856.8))); dwars_78(g, 552, x1, uy(1038, (1014, 836), (1035, 835.4), (1035, 856.8), (1014, 856.8))); vloer_(g, 551, x1, 1, 126, 831, 834.6, 4.8, 8)
    voor_(g, U, lambda: (vak_4(g, 570.6, 672.4, J), vak_4(g, 693.6, x1, [k for k in K if k < x1-3]) if x1 > 720 else None, bovenrand_4(g, 545, x1, [x for x in (549, 567, 622, 674, 691, 746, 799, 850) if x < x1-1])))
    zij_l(g, X, lambda: (vak_4(g, 16, 118.4, [1038-x for x in (1022, 996.6, 971, 945.6, 920)]), bovenrand_4(g, 0, U+15, [4, 24, 71, 118, 137]))); stijl4(g, X, 8, 16, 707, 836, 1.4)


def fig_4(g): st(g, (545, 640, 860, 1020), -14, 0, WIT); balkon_4(g, 850, (560, 683))


def fig_4a(g):
    def doe(): st(g, (548, 648, 640, 1020), -13, 0, WIT); balkon_4(g, 640, (560,))
    zijaanzicht(g, 1038, -640, doe)


# ---- 5: een balkon op een gebroken plattegrond ----
P5 = [(436, 8), (496, 85), (624, 85), (684, 8)]
SPIL_5 = [(5, 1347), (6.4, 1349), (6.4, 1352), [(5, 1354), (4, 1357)], (4, 1359), (3.4, 1362), (4.4, 1392), (6.6, 1394), (6.6, 1397), [(4.6, 1398), (5, 1401), (8, 1405), (8.2, 1409), (6, 1414)], (4, 1417), (4.4, 1423), (6.4, 1427), (7, 1431)]
KOP_5 = [(0, 1308), [(4, 1309.6), (7, 1313), (8, 1318)], (9.6, 1319.6), (9.6, 1323.6), (7.6, 1325), (7.6, 1327), (9.8, 1329), (9.8, 1332.6), (9, 1334)]


def fig_5(g):
    buiten = V_((398, 1286), (735, 1286), (728, 1340), (734, 1400), (727, 1450), (734, 1500), (732, 1556), (398, 1556)); deur, raam_, strek = box(451, 1200, 668, 1450), box(470, 1537, 650, 1600), box(412, 1490, 706, 1537)
    hoek = unary_union([box(412 if i % 2 else 425, a+.6, 451, b-.6) for i, (a, b) in enumerate(zip((1286, 1308, 1344, 1379, 1416, 1450), (1308, 1344, 1379, 1416, 1450, 1490)))]+[box(668, a+.6, 706 if i % 2 else 694, b-.6) for i, (a, b) in enumerate(zip((1286, 1308, 1344, 1379, 1416, 1450), (1308, 1344, 1379, 1416, 1450, 1490)))]+[box(412, 1537.6, 470, 1556), box(650, 1537.6, 706, 1556)])
    [st(g, d, -30, 1.4, N) for d in delen(hoek.difference(deur))]; st(g, (451.6, 1450.6, 667.4, 1489.4), -30, 0, N); g.baksteen((398, 1286, 735, 1556), 38, 19, [hoek.buffer(.4), deur, raam_, strek, (440, 1449, 680, 1491)], 0, .9, diep=30, buiten=buiten); st(g, buiten.buffer(-1.4).difference(unary_union([hoek, deur, raam_, strek, box(440, 1449, 680, 1491)])), -29, -1, MORTEL)
    T, O = (412, 450, 493, 538, 580, 623, 670, 706), (412, 470, 505, 541, 577, 613, 650, 706); [st(g, [(a+.6, 1490.6), (b-.6, 1490.6), (d-.6, 1536.6), (c+.6, 1536.6)], -30, 1.4, N) for a, b, c, d in zip(T, T[1:], O, O[1:])]
    st(g, (451, 1286, 668, 1450), -26, -23, GLAS); st(g, box(451, 1280, 668, 1450).difference(box(459, 1270, 660, 1450)).intersection(box(0, 1286, 9e3, 9e3)), -27, -14); st(g, (556, 1286, 563, 1450), -27, -15); st(g, (470, 1537, 650, 1556), -26, -23, GLAS); st(g, box(470, 1537, 650, 1556).difference(box(477, 1544, 643, 1600)), -27, -14)
    balkon_5(g)


def balkon_5(g):
    romp = lambda P, zak, V=P5: romp_85(g, V, P, HOUT, zak, 0)
    romp([(6, 1334.6), (8, 1336), (8, 1340), (5, 1343), (5, 1347)], 6); romp([(5, 1431), (6.4, 1433), (6.4, 1443), (5, 1444.4)], 6); buiten = [(427, 0), (427, 17), (491, 98), (629, 98), (693, 17), (693, 0)]
    romp([(12, 1450), [(14.6, 1451.6), (14.6, 1454)], (13, 1457), (10, 1459), (8, 1465), (10, 1467), (10, 1469.6)], 7, [(427, 0), (427, 12), (488, 92), (632, 92), (693, 12), (693, 0)]); v = Polygon([(421, 0), (421, 14), (484, 96), (636, 96), (699, 14), (699, 0)]); n = 8
    for i in range(n): [g.zet(HOUT, 2, round(g.H-1455.6, 2), round(g.H-1450.4, 2), [round(w, 2) for x, u in list(d.exterior.coords)[:-1] for w in (x, -u)]) for d in delen(v.intersection(box(0, 12*i+.2, 9e3, 12*i+11.8)))]
    for x, u in P5: kap4(g, x, u, KOP_5); stijl4(g, x, u, 18, 1333.6, 1450, 1.2); g.knop(x, 1341.6, 4, 'r1+1.4 k1.4+1 h1-.6 k.6+1', u+9, HOUT, 2)
    for x in (518, 538.4, 559, 579.6, 600): gedraaid(g, x, 85, SPIL_5, mat=HOUT)
    for t in (.27, .5, .73): [gedraaid(g, x, 8+77*t, SPIL_5, mat=HOUT) for x in (436+60*t, 684-60*t)]
    k = lambda x, U: dwars_78(g, x-9, x+9, [(1470, 0), (1470, U), *[(1470+(b-1187)*.47, U+(a-718)*-.6) for a, b in trek_((718, 1188), (718, 1198), [(722, 1204), (719, 1213), (727, 1220)], [(727, 1226), (735, 1230)], (740, 1230))], (1490, 0)]); [k(x, u) for x, u in ((436, 30), (496, 112), (624, 112), (684, 30))]; [dwars_78(g, x-7, x+7, [(1459, 0), (1459, 88), (1469.8, 88), (1469.8, 0)]) for x in (540, 580)]


def fig_5a(g):
    """De plattegrond, als een laag model in het vlak van de plaat, doorgesneden boven de onderregel."""
    f = lambda P: [(x, 1169+u) for x, u in P]; [muur_plat(g, v, 30) for v in (V_((407, 1139), (455, 1139), (455, 1169), (407, 1169)), V_((663, 1139), (712, 1139), (712, 1169), (663, 1169)))]
    vloer = Polygon([(455, 1169), (443, 1176), (490, 1246), (630, 1246), (677, 1176), (663, 1169)]); [st(g, d, 0, 5) for i in range(8) for d in delen(vloer.intersection(box(0, 1169+10*i+.2, 9e3, 1169+10*i+9.8)))]; rand = Polygon(f([(414, 0), (414, 19), (476, 99), (644, 99), (706, 19), (706, 0)])).buffer(0); st(g, rand.difference(vloer.buffer(.3)).difference(box(407, 1100, 455, 1169)).difference(box(663, 1100, 712, 1169)), 0, 4)
    for x, y in ((436, 1193.6), (684, 1193.6), (496, 1274), (624, 1274)): st(g, (x-9, y-6, x+9, y+6), -9, -1)
    H_ = [LineString(f([a, b])).buffer(6.4, cap_style=2) for a, b in zip(P5, P5[1:])]; st(g, unary_union(H_), 4.6, 12)
    for x, u in P5: st(g, (x-9, 1169+u-9, x+9, 1169+u+9), 0, 28, HOUT); st(g, (x-9, 1169+u-9, x+9, 1169+u+9), 28, 29.2, KOPS)
    B = [(x, 1254) for x in (518, 538.4, 559, 579.6, 600)]+[(x, 1177+77*t) for t in (.27, .5, .73) for x in (436+60*t, 684-60*t)]
    for x, y in B: g.knop(x, y, 6.6, 'r.6+13 k1.6+3 r.4 r.5+4 r.1', 11, HOUT, 0)


def muur_plat(g, v, h):
    """Een stuk muur in plattegrond: een laag stenen met voegen."""
    x0, y0, x1, y1 = v.bounds; st(g, v.buffer(-.5, join_style=2), 0, h-.8, MORTEL); n = 3; b = (y1-y0)/n
    for i in range(n):
        m = 2; w = (x1-x0)/m; X = [x0, *[x0+w*(k+(.5 if i % 2 else 0)) for k in range(0 if i % 2 else 1, m)], x1]; [st(g, (p+.4, y0+b*i+.4, q-.4, y0+b*(i+1)-.4), 0, h, BAK) for p, q in zip(X, X[1:])]


def fig_5b(g):
    D = -70.; gedraaid(g, 760, -16, [(9, 1012), (10, 1034), (13, 1037), (13, 1041), (10, 1043), (10, 1050), (12.4, 1052), [(10, 1054), (14, 1060), (15, 1067), (12, 1075)], (8, 1080), (8, 1090), (11, 1094), (9, 1098), (14, 1104), (15, 1109), (15, 1117)], mat=HOUT); st(g, V_((744, 1014), (750, 1012), (756, 1016), (764, 1011), (772, 1014), (778, 1008), (778, 1117), (744, 1117)), -58, -40)
    zg = lambda v: (st(g, v, D, -1.2), st(g, v, -1.2, 0, KOPS)); zg(V_((748, 1117.4), (777.6, 1117.4), (777.6, 1139.6), (744, 1139.6), (744, 1120))); st(g, V_((778, 1117.4), (806, 1117.4), (803, 1124), (808, 1132), (806, 1139.6), (778, 1139.6)), -40, -14)
    st(g, (747, 1140, 777.6, 1157), -34, -12); zg(V_((747, 1157), (777.6, 1157), (777.6, 1193), (741, 1193), (739, 1186), (739, 1163), [(742, 1159), (744, 1158)])); zg(V_((778, 1155), (866, 1155), (864, 1161.6), (778, 1161.6))); st(g, V_((778, 1162), (864, 1162), (861, 1170), (865, 1180), (860, 1188), (778, 1188)), -30, -6); st(g, V_((778, 1162), (864, 1162), (861, 1170), (865, 1180), (860, 1188), (778, 1188)), -70, -54)
    k = V_((718, 1187), (738, 1187), (740, 1193.4), (778, 1193.4), (778, 1188.4), (860, 1188.4), (863, 1200), (858, 1212), (862, 1230), (737, 1230), [(730, 1229), (728, 1224), (733, 1219)], [(722, 1217), (718, 1209), (721, 1201)], (718, 1198)); st(g, k, -36, -1); g.knop(735, 1225, 4.4, 'k1.4+1.4 r1.4', -1, HOUT, 5)


# ---- 6: een balkon met een dichte leuning van uitgezaagde planken ----
def leuning_6(h, x0, x1, X, gaten=()):
    dwars_78(h, x0, x1, [(1302, -9), (1302, 9), (1305, 10.4), (1308, 9), (1310, 6.4), (1314, 6.4), (1318, 4), (1318, -4), (1314, -6.4), (1310, -6.4), (1308, -9), (1305, -10.4)]); G = []
    for x in X:
        q = [(.35, 1317), (.35, 1335), *vloei([(.35, 1335), (5, 1336), (8, 1340), (7, 1344), (4.8, 1347)], 4), (4.8, 1356), (10, 1362), (4.8, 1368), *vloei([(4.8, 1377), (7, 1380), (8, 1384), (5, 1388), (.35, 1389)], 4), (.35, 1411)]; G += [Polygon([(x+a, y) for a, y in q]+[(x-a, y) for a, y in q[::-1]]).buffer(0), Point(x, 1326).buffer(5.8, 8), Point(x, 1397).buffer(5.8, 8)]
    st(h, box(x0, 1317.6, x1, 1410.4).difference(unary_union(G)), -2.6, 2.6); dwars_78(h, x0, x1, [(1410, -4), (1410, 4), (1413, 7), (1418, 7.6), (1418, -7.6), (1413, -7)]); st(h, box(x0, 1418, x1, 1436).difference(unary_union([V_((a, 1438), (a, 1432), [(a+4, 1430), (a+7, 1425)], (a+10, 1423), (e-10, 1423), [(e-7, 1425), (e-4, 1430)], (e, 1432), (e, 1438)) for a, e in gaten])), -5, 5)


KOP_6 = [(0, 1272), (16, 1277), (16, 1280), (13, 1283), (13, 1285), (10.4, 1288), (10.4, 1298), (12, 1300), (10.4, 1302)]


def balkon_6(g, x1):
    X, U, d = 796., 137., 246.; W = [(782, 0), (782, U+15), (x1, U+15)]; Y = lambda *P: [(y+d, w) for y, w in uy(1038, *P)]
    kap4(g, X, U, KOP_6); stijl4(g, X, U, 20.8, 1301.6, 1410, 2.4); kap4(g, X, U, [(10.4, 1408), (14, 1411), (15, 1414), (15, 1436)])
    voor_(g, U, lambda: leuning_6(g, X+10, x1, [x for x in (827.5, 849, 870.4, 891.8, 913.2, 934.6, 956, 975, 1016, 1037.4) if x < x1-6 and not 970 < x < 976], [(a, e) for a, e in ((826, 960), (1012, 1044)) if a < x1] if x1 > 960 else [(812, x1-4)])); zij_l(g, X, lambda: leuning_6(g, 0, U-10, [1038-x for x in (932.6, 954, 975.4, 996.8, 1018.2)], [(18, 112)]))
    if x1 > 1000: st(g, (980, 1318, 991.6, 1410), U-6, U+6); g.knop(986, 1426, 5.4, 'k1.6+1.6 r1.6', U+5, STAAL, 1)
    romp_85(g, W, [(0, 1434.6), (8, 1434.6), (10, 1437), (10, 1440), (6, 1442), (6, 1446)], HOUT, 20, 0); romp_85(g, W, [(0, 1446), (0, 1462), (-7, 1463), (-9, 1470), (-13, 1476)], HOUT, 24, 0); vloer_(g, 784, x1, 2, U+12, 1434.4, 1435.4, 7, 9); [st(g, (x-7, 1446, x+7, 1469), 1, U-6) for x in (846, 896, 946, 996, 1036) if x < x1-7]
    c1 = V_((1038, 1230), (890, 1230), (892, 1235), (898, 1236), (899, 1240), [(908, 1240), (916, 1236)], [(926, 1245), (937, 1250)], [(945, 1246), (947, 1241)], (950, 1250), [(957, 1250), (962, 1243)], (971, 1250), (1038, 1250)); c2 = V_((1038, 1250.4), (972, 1250.4), (977, 1257), (980, 1262), (980, 1269), [(986, 1271), (992, 1280), (1000, 1285), (1010, 1284)], (1012, 1278), (1015, 1284), (1038, 1285))
    x = 796; dwars_78(g, x-14, x+14, Y((1038, 1217), (880, 1217), (884, 1222), (888, 1229.8), (1038, 1229.8))); dwars_78(g, x-11, x+11, Y(c1)); dwars_78(g, x-11, x+11, Y(c2)); dwars_78(g, x-14, x+14, Y((1038, 1251), (970, 1251), (972, 1254), (974, 1256), (1038, 1256)))


def fig_6(g):
    muur = V_((742, 1296), (1050, 1296), (1047, 1340), (1052, 1400), (1048, 1470), (1052, 1520), (1048, 1552), (742, 1552)); deur = box(826, 1200, 1040, 1435); g.baksteen((742, 1296, 1052, 1552), 24, 25, [deur], 0, 1.1, diep=26, buiten=muur); st(g, muur.buffer(-1.4).difference(deur.buffer(1)), -25, -1, MORTEL)
    for a, e, w in ((1302, 1324, 4), (1432, 1446, 7), (1462, 1481, 6)): [dwars_78(g, p, q, [(a, 0), (a, w), (a+(e-a)*.3, w), (a+(e-a)*.5, w-2), (e, w-2.6), (e, 0)], N) for p, q in (((742, 825.6),) if a < 1400 else ((742, 1047),))]
    st(g, (826, 1296, 1040, 1435), -20, -17, GLAS); st(g, box(826, 1290, 1040, 1435).difference(box(834, 1280, 1032, 1435)).intersection(box(0, 1296, 9e3, 9e3)), -21, -8); st(g, (930, 1296, 936, 1435), -21, -9); balkon_6(g, 1044)


def fig_6a(g):
    def doe():
        balkon_6(g, 862); [st(g, (780+(20 if i % 2 else 0), 1281+11*i+.5, 862, 1281+11*i+10.5), -12, 0, BAK) for i in range(24)]; dwars_78(g, 780, 862, [(y+246, w) for y, w in uy(1038, (1038, 1189), (1006, 1189), (1011, 1200), (1011, 1217), (1016, 1222), [(1027, 1226), (1032, 1234)], (1034, 1246), (1038, 1246))], N)
    zijaanzicht(g, 1038, 779, doe, 1, 246)


@blad(B_194, 'Balkons', (-30, 12), 1606)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_1a, fig_2, fig_2a, fig_3, fig_3a, fig_3b, fig_4, fig_4a, fig_5, fig_5a, fig_5b, fig_6, fig_6a): f(g)
