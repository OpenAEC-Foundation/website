"""Deel I, plaat 47: poortdeuren en poorten uit de moderne Franse renaissance."""
from i_17_italie import *


# ---- Hulpen ----
def spieg(q, c): return Polygon([(2*c-x, y) for x, y in q.exterior.coords])


def beuk(g, v, uit, leden_, vloer, mat=HOUT, diep=6, vulling=None):
    """Een vak in houtwerk: een lijst naar binnen en een vloer (of glas) erachter. `v` = (x0, y0, x1, y1) of een vorm."""
    p = g.vorm(v); w = leden(leden_)[-1][0]; rand_(g, p, leden_, uit, 1, mat); q = p.buffer(-w+.4, join_style=2); g.vlak(q, vloer, diep, vulling or mat)


def ijzerkrul(g, x, y, r, kant, begin, slag, uit, dik=.24, aan=None): krul(g, x, y, r, kant, begin, slag, dik, aan, uit, STAAL)


def boogrij(g, x0, x1, y0, y1, nx, ny, r, uit, mat=STAAL):
    """Een rooster van over elkaar vallende halve bogen, als visschubben."""
    dx, dy = (x1-x0)/nx, (y1-y0)/ny
    for j in range(ny):
        for i in range(nx+(j % 2)):
            x = x0+dx*(i+(.5 if j % 2 == 0 else 0)); y = y0+dy*(j+1); w = [(x+dx*.5*math.cos(math.radians(a)), y-dy*1.05*math.sin(math.radians(a))) for a in range(180, -1, -20)]; w = [p for p in w if x0-.1 <= p[0] <= x1+.1]; len(w) > 1 and steel(g, w, r, r, uit, 1.2, mat)


# ---- Poorten ----
def fig_1(g):
    # 1: portiek: gegroefde zuilen op voetstukken voor een muur met diepe lagen, een balkon met balusters en een dubbele deur; eronder de plattegrond.
    c = 276; J = [294, 311.6, 329.4, 347, 365, 383, 400.6, 418.4, 436, 453.6, 471.4, 489, 507, 525]; Q0 = [277, *J]
    # de muur: baksteen met vertande hoekblokken, onderaan en boven natuursteen
    for s in (1, -1):
        N_ = [box(*sorted((c+s*165, c+s*(190 if i % 2 == 0 else 176)))[:1], y0, sorted((c+s*165, c+s*(190 if i % 2 == 0 else 176)))[1], y1) for i, (y0, y1) in enumerate(zip(Q0, Q0[1:]))]; a, b = sorted((c+s*165, c+s*214)); g.baksteen((a, 277, b, 525), 42, 13.4, N_, 0, .8, BAK, 14, rest=.05)
        [g.vlak(q.buffer(-.4, join_style=2), 1.4, 14) for q in N_]; g.vlak((a, 246, b, 277.4), 1, 14); voeglijn(g, (c+s*204, 249), (c+s*204, 277), 1, .8)
        L = [525, 545, 564.4, 585.6, 608.4, 640]
        for i, (y0, y1) in enumerate(zip(L, L[1:])): x = c+s*(198 if i % 2 == 0 else 185); [g.vlak((*sorted((p, q))[:1], y0+1, sorted((p, q))[1], y1-1), 1.6, 14) for p, q in ((c+s*214, x+s*.4), (x-s*.4, c+s*164))]
        g.vlak((a, 525, b, 640), .2, 13, MORTEL)
        # het penant naast de deur in twee sprongen, met diepe lagen
        for w0, w1, u in ((155, 166, 23),): p, q = sorted((c+s*w0, c+s*w1)); g.vlak((p, 277, q, 640), u-2.6, 34); [g.vlak((p, y0+1.5, q, y1-1.5), u, 30) for y0, y1 in zip(Q0, Q0[1:])]
    # de boogmuur met uitgesneden stenen
    O = poort(c-74.5, c+74.5, 645, 383.5); A = lambda x, r=74.5: 383.5-math.sqrt(r*r-x*x); S = [Polygon([(c-10, 299), (c+10, 299), (c+8.4, A(8.4)), (c, A(0)), (c-8.4, A(8.4))])]
    H_ = [[(10, 303), (30, 303), (26.6, A(26.6)), (17, A(17)), (8.4, A(8.4))], [(30, 303), (155, 303), (155, 311.6), (48, 311.6), (43, A(43)), (35, A(35)), (26.6, A(26.6))], [(48, 311.6), (77, 311.6), (77, 329.4), (61, 329.4), (55.6, A(55.6)), (49, A(49)), (43, A(43))], [(77, 311.6), (155, 311.6), (155, 329.4), (77, 329.4)], [(61, 329.4), (155, 329.4), (155, 347), (65, 347), (60.6, A(60.6)), (55.6, A(55.6))], [(65, 347), (155, 347), (155, 365), (72.2, 365), (69, A(69)), (65, 347)], [(72.2, 365), (155, 365), (155, 383), (74.5, 383), (73.8, A(73.8))]]
    H_ += [[(74.5, y0), (155, y0), (155, y1), (74.5, y1)] for y0, y1 in zip(J[5:], J[6:])]
    for q in H_: S += [Polygon([(c+s*x, y) for x, y in q]).buffer(0) for s in (1, -1)]
    g.vlak((c-155, 277, c+155, 640), 38.4, 40, N, [O]); [g.vlak(d, 41, 36) for q in S for d in delen(q.buffer(-1.4, join_style=2))]
    # hoofdgestel, kroonlijst en borstwering in vier sprongen
    Z = ((214, 0, 16), (165, 23, 24), (155, 41, 30), (130, 71, 60)); A_ = 'r22 r1+.6 r4+1.6 r1.6+1'; F = 'h5+3.6 r1+.8 r9+8 r1+1 k4+4 h8+6 r3.4+1.2'; R = 'r3 h4.4+3 r1+.6 r7+2.6 r1+.6 h3.4+2 r3.4+1'
    for w, u, d in Z:
        k = dict(links=0, rechts=0) if w == 214 else {}; g.vlak((c-w, 188, c+w, 277), u, d); kap_(g, c-w, c+w, 276.8, A_, u, d, **k); kap_(g, c-w, c+w, 221, F, u, d, **k)
        g.vlak((c-w, 178, c+w, 190), u+2, d)
        if w < 214: kap_(g, c-w, c+w, 142, R, u, d)
        else: kap_(g, c-w, c+w, 142, R, u, d, **k)
        if w == 130: [g.vlak((*sorted((c+s*98, c+s*w))[:1], 140, sorted((c+s*98, c+s*w))[1], 180), u, d) for s in (1, -1)]; g.vlak((c-98, 178, c+98, 181), u+1, d)
        else: g.vlak((c-w, 140, c+w, 180), u, d)
    g.balusters(c-96, c+96, 9, 178, 141.6, 7, None, 60)
    for x0, x1 in ((-93, -87), (-74, -68), (-54, -49), (-33, -31.5), (-14, -13), (6, 5.5), (26, 24), (45, 41), (65, 61), (83, 78)): voeglijn(g, (c+x0, 255), (c+x1, 276.6), 71, 1)
    for x in (-83, -33, 23, 73): voeglijn(g, (c+x, 236), (c+x, 248), 71, .8)
    for x in (-94, -49, 40, 84): voeglijn(g, (c+x, 206), (c+x, 214.6), 81.4, .7)
    voeglijn(g, (c-130, 159.4), (c-98, 159.4), 71, .8); voeglijn(g, (c+98, 157), (c+130, 157), 71, .8)
    g.vlak((c-214, 101, c+214, 120), -4, 14, N, [box(c-52, 90, c+52, 121)]); g.vlak((c-54, 101, c+54, 120), -14, 14, GLAS); [g.vlak((*sorted((c+s*52, c+s*(66)))[:1], 101, sorted((c+s*52, c+s*66))[1], 120), 0, 6) for s in (1, -1)]; [g.vlak((*sorted((c+s*56, c+s*59.6))[:1], 101, sorted((c+s*56, c+s*59.6))[1], 120), 1.6, 1) for s in (1, -1)]

    def zijde(s):
        x = c+s*113; u = 52                                                                      # zuil met voetstuk
        g.vlak((x-22.4, 276, x+22.4, 282.4), u+22.4, 6); g.draai(x, 301, 15.6, 'r1+.8 t2+1.2 r1-1.6 r6.4 r.8+.8 k6+5 r1+.8 r.6', u); g.schacht(x, 522.4, 300, 18.6, 15.6, u, 20); [g.draai(x, y+.4, 15.6+3*min(1, (y-300)/148)+.2, 'r.8', u, mat=MORTEL) for y in J[1:-1]]
        g.draai(x, 534.4, 18.6, 't8.6+5.4 r1-3 h2.4-2', u); g.vlak((x-25.6, 534, x+25.6, 544), u+25.6, 12); P = box(x-19, 562, x+19, 618); g.vlak((x-27.4, 553, x+27.4, 640), u+27, 12, N, [P]); inzet(g, P, u+27, 'r.6 h1.6-1.8 r.4', u+24.6, N, 1); C = 'h4.4+3 r1+.8 r3.4+1.6 r1+.6 r1.6+.6'; V = 'r5+4.4 r9.6-1.4 h1.6-2'
        kap_(g, x-27.4, x+27.4, 554.6, C, u+27, 12); kap_(g, x-27.4, x+27.4, 640, V, u+27, 12); [voeglijn(g, (x-18, y), (x+18, y), u+24.6, .7) for y in (585.6, 607.6)]
        for w0, w1, uu, d in ((75, 155, 41, 40), (150, 165, 23, 24)): a, b = sorted((c+s*w0, c+s*w1)); g.vlak((a, 525, b, 640), uu, d); l = dict(links=2 if s < 0 else 0, rechts=2 if s > 0 else 0); kap_(g, a, b, 554.6, C, uu, d, **l); kap_(g, a, b, 640, V, uu, d, **l); kap_(g, a, b, 534.4, 't9+3.4 r.6-3', uu, d, **l)
    for s in (1, -1): zijde(s)
    # de deur: bovenlicht met een rond venster, kalf, twee vleugels met een middenstijl
    X = 74.4; g.lijst(cirkelboog(c, 383.5, X, 0, 180, stap=5), 'r3 r1-1 h3.4-2.4 r2.6', 16, 0, HOUT); L = Point(c, 383.5).buffer(65, quad_segs=18).intersection(box(0, 300, 999, 377)); rond_ = Point(c, 348).buffer(30, quad_segs=12); g.vlak(L.buffer(1), 11, 6, HOUT, [Point(c, 348).buffer(22, quad_segs=12), *[max(delen(k), key=lambda q: q.area) for k in (L.buffer(-3.4, join_style=2).difference(rond_.buffer(1.4)).intersection(box(*b)) for b in ((0, 300, c, 380), (c, 300, 999, 380)))]])
    kring(g, c, 348, 22, 'k2+1.6 r1.6 r1-1 r2.4 h1.4-1', 11, HOUT); g.vlak(L, 7, 1, GLAS)
    for b in ((0, 300, c-1, 380), (c+1, 300, 999, 380)): q = max(delen(L.buffer(-3.4, join_style=2).difference(rond_.buffer(1.4)).intersection(box(*b))), key=lambda k: k.area); rand_(g, rondpunt(q.exterior.coords, .6), 'k2+1.6 r1.4 h1.4-1.6 r.4', 11, 1, HOUT)
    g.vlak((c-X, 377, c+X, 398), 12, 6, HOUT); kap_(g, c-X, c+X, 388.6, 'r1+.8 h3+2.4 r1+.6 r3+1.4 r1-1', 12, 6, HOUT, links=0, rechts=0); g.vlak((c-X, 396, c+X, 591), 8, 6, HOUT)
    for s in (1, -1):
        X_ = lambda a, b: sorted((c+s*a, c+s*b)); a, b = X_(8, 64); g.vlak((a, 398, b, 584), 11, 4, HOUT); p, q = X_(8.6, 63.4); rand_(g, (p, 399, q, 525.6), 'k1.6+1.4 r1 h1.4-1.8 r.4', 11, 1, HOUT); p, q = X_(8.6, 63.4); rand_(g, (p, 528.4, q, 583), 'k1.6+1.4 r1 h1.4-1.8 r.4', 11, 1, HOUT)
        p, q = X_(15, 58.6); rand_(g, (p, 404, q, 432.6), 'k2+2 r1 z4.4-2.2 r.6', 11, 1, HOUT); rand_(g, (p, 436.6, q, 519), 'k2+2 r1 z2.4-1.4 r.6', 11, 1, HOUT); m = c+s*36.8; r = 14.6; v = [(m-r, 516), (m-r, 456.6), *cirkelboog(m, 456.6, r, 180, 0, stap=12)[1:-1], (m+r, 456.6), (m+r, 516)]; rand_(g, v, 'k2+2 r1.4 z3-3 r.6', 11, 1, HOUT); g.vlak(krimp(Polygon(v), 6.6), 11.6, 1, GLAS)
        p, q = X_(16, 60); rand_(g, (p, 534, q, 577), 'k1+1 r.4 r.6-1', 11, 1, HOUT); R_ = box(p+2, 536, q-2, 575); mx, my = (p+q)/2, 555.5
        for a_, off in ((1, -9.6), (1, 9.6), (-1, -9.6), (-1, 9.6)):
            l = LineString([(mx-60, my-60*a_+off*1.42), (mx+60, my+60*a_+off*1.42)]); [g.vlak(k, 11.8+(.5 if a_ > 0 else 0), 1, HOUT) for k in delen(l.buffer(2.6, cap_style=2).intersection(R_))]; g.vlak(R_, 11.2, 1, HOUT) if off < 0 and a_ > 0 else None
    g.vlak((c-7, 398, c+7, 591), 10, 4, HOUT); g.draai(c, 590, 3.6, 'r4+1 r1-.6 r52 r1+1 t2+1 r1-1.4 r122 r1+.8 t1.6+.6 r1-1', 12, mat=HOUT); g.kapiteel('korinthisch', c, 404, 390, 3.6, 12, HOUT)
    # treden
    for y, u, w in ((590.6, 21, 74.4), (603.4, 41, 74.4), (616.6, 62, 85.4), (628.4, 83, 85.4)): g.vlak((c-w, y, c+w, 640), u, 22 if u > 41 else 6-0); kap_(g, c-w, c+w, y+2.6, 'r2.6+1.6', u, 1, links=0, rechts=0)
    g.vlak((62, 640, 492, 643), 92, 14)
    # de plattegrond, op dezelfde schaal en naar voren gehaald uit de schaduw van de treden
    k = 279.5; n_ = len(g.b.d)
    for s in (1, -1):
        P = lambda l: Polygon([(k+s*x, y) for x, y in l]); g.vlak(P([(177.5, 662), (177.5, 702), (157.5, 702), (157.5, 713), (145, 713), (145, 748.5), (79.5, 748.5), (79.5, 662)]), 4, 2); g.vlak(P([(170, 662), (170, 695), (155, 695), (155, 706), (138.5, 706), (138.5, 743.6), (85.5, 743.6), (85.5, 662)]), 7, 2)
        g.vlak(Point(k+s*112.5, 716).buffer(27.4, quad_segs=12).intersection(box(0, 690, 999, 760)), 9, 1); g.vlak(unary_union([P([(161.5, 662), (161.5, 688), (151, 688), (151, 706), (74.5, 706), (74.5, 674), (80, 674), (80, 662)]), Point(k+s*112.5, 717).buffer(20.6, quad_segs=12)]).simplify(.03), 14, 2)
        g.vlak(P([(1.4, 668), (74, 668), (74, 674.6), (58, 674.6), (56, 672.6), (22, 672.6), (20, 674.6), (1.4, 674.6)]), 12, 2, HOUT)
    g.vlak(Point(k, 673.6).buffer(4, quad_segs=6), 13, 2, HOUT); [g.vlak((k-w, 662, k+w, y), u, 2) for y, u, w in ((686, 5.6, 74.5), (706, 4, 74.5), (727, 2.6, 79.5), (748, 1, 79.5))]; vooruit(g, n_, 70)


def fig_2(g):
    # 2: rondboog in blokken met een grote gebeeldhouwde sluitsteen, een smeedijzeren bovenlicht en twee deuren met opzetstukken.
    c = 780; Y = 332; B = 251; V = 218; P = lambda r, a: (c+r*math.sin(math.radians(a)), Y-r*math.cos(math.radians(a))); O = [(c-147.5, 743), (c-147.5, Y), *cirkelboog(c, Y, 147.5, 180, 0, stap=4)[1:-1], (c+147.5, Y), (c+147.5, 743)]; O2 = box(c-163, Y, c+163, 743)
    g.vlak((c-V, 92, c+V, 742), 4, 20, N, [unary_union([Polygon(O), O2])]); R = [92, 136, 174, 212, 252, 291, 329, 364.6, 402, 440.4, 478.6, 516, 555, 593.4, 631]
    # de boogstenen met ronde hoeken aan de binnenkant
    J = [(62, 92, 44.6, 167), (113, 92, 76.4, None), (143, 136, 102, None), (168, 174, 124.6, None), (181, 212, 145, None), (190, 252, 158.6, None), (198, 291, 168.6, None)]; pt = lambda x: Y-math.sqrt(171.4**2-x*x) if x < 171.4 else Y
    E = [((a, y), (x, q or pt(x))) for a, y, x, q in J]; S = []
    S.append([E[0][0], E[1][0], E[1][1], E[0][1]]); K = ((161, 1), (178, 2), (192, 3))
    for i in range(1, 6): (a, y0), p0 = E[i]; (b, y1), p1 = E[i+1]; v = {1: 161, 2: 178, 3: 192}.get(i, V); S.append([(a, y0), (v, y0), (v, y1), (b, y1), p1, p0]); v < V and S.append([(v, y0), (V, y0), (V, y1), (v, y1)])
    S.append([E[6][0], (V, 291), (V, 329), (170.6, 329), (170.8, 320), E[6][1]]); S += [[(168, y0), (V, y0), (V, y1), (168, y1)] for y0, y1 in zip(R[7:], R[8:])]
    for q in S:
        for s in (1, -1): p = Polygon([(c+s*x, y) for x, y in q]).buffer(0).buffer(-1.1, join_style=2); p = p.buffer(-4.4, quad_segs=5).buffer(4.4, quad_segs=5) if p.area > 500 else p; g.vlak(p.simplify(.03), 10, 4); g.vlak(p.buffer(-1.4).simplify(.03), 11, 1)
    # het buitenste penant met een lijst bovenaan
    for s in (1, -1):
        a, b = sorted((c+s*V, c+s*B)); l = dict(links=2 if s > 0 else 0, rechts=2 if s < 0 else 0); g.vlak((a, 92, b, 742), 18, 20); [g.vlak((a+(1.1 if s > 0 else 0), y0+1.1, b-(1.1 if s < 0 else 0), y1-1.1), 21, 1) for y0, y1 in zip(R[1:], R[2:])]; kap_(g, a, b, 124, 'r2.4+2 r1+1.4 h6+5 r1+1 r9+4 r1+1 h4+2.6 r4+1.4', 20, 20, **l); g.vlak((a, 92, b, 136), 20, 20)
        F = 'r43+13.6 r1.4-1 z11.4-5.4 r.6-.6 r21 r.4+1 t15.6-.8 r.4-2.6 r3.6-.6 r1-1 h4-2.6'; kap_(g, a, b, 742, F, 20, 20, **l); a, b = sorted((c+s*163, c+s*(V+1))); kap_(g, a, b, 742, F, 10, 20, **l)
        # de imposten onder de boog
        a, b = sorted((c+s*154, c+s*V)); g.vlak((a, 331, b, 365), 10, 20); kap_(g, a, b, 364.6, 'r1.6+1 r1+.6 r1.6+.8 h6+5.4 r1+.8', 10, 20, **l)
    # de sluitsteen
    wigsteen(g, (c-59, c+59), (c-38, c+38), [(20, 92), (18, 181)], 20); u = 19
    def loofkant(s):
        for k in range(7): y = 95+k*4.4; b = 57-(y-92)*.24; n = 4 if k < 6 else 3; [bol(g, c+s*(42.6+(b-42.6)*(q+(.5 if k % 2 else .1))/n), y, 2.5, 2.7, 2.7, 0, 3.2, u, 0, N) for q in range(n)]
    for s in (1, -1):
        loofkant(s); steel(g, [(c+s*49, 129.4), (c+s*45, 130.4), (c+s*41.4, 128)], .8, .8, u, 1.2); bol(g, c+s*31, 136, 3.4, 4, hoog=3, uit=u); g.vlak(Polygon([(c+s*32, 160), (c+s*38, 164), (c+s*37, 169), (c+s*29, 165)]), u+1.4, -10)
        steel(g, vloei([(c+s*41.4, 128), (c+s*38.6, 144), (c+s*32, 159), (c+s*22, 168), (c+s*13, 167), (c+s*9.4, 158), (c+s*11, 149), (c+s*16, 146.4), (c+s*20, 151), (c+s*19, 158.6), (c+s*15.4, 158.6)], 4), 2.3, 1.2, u, 1.3)
    q = Polygon(vloei([(c-32, 92), (c-31, 108), (c-27, 126), (c-15, 140), (c, 146.4), (c+15, 140), (c+27, 126), (c+31, 108), (c+32, 92)], 4)); g.vlak(q, u+2, -10); g.lijst([(x, y) for x, y in list(q.exterior.coords)[:-1]][::-1], 'k2.6+2.4 r2.4 h2-1.8 r.6', u+2, 0)
    steel(g, vloei([(c-23, 100), (c-18.6, 97.6), (c-15.6, 103), (c-13.4, 111), (c-9, 114), (c+9, 114), (c+13.4, 111), (c+15.6, 103), (c+18.6, 97.6), (c+23, 100)], 4), 2.4, 2.4, u+2, 1.3); [g.vlak((c-11+5.2*k, 107.6, c-8+5.2*k, 113), u+4.4, -10) for k in range(5)]
    [bol(g, c-11+5.5*k, 119.4, 1.7, 1.7, hoog=2, uit=u+2) for k in range(5)]; [bloemblad(g, c-14+5*k, 122, 9, 4.6, 156, 2.4, u+2, .2) for k in range(6)]; bol(g, c, 103, 7, 6, hoog=6, uit=u+2); steel(g, vloei([(c-8.6, 107), (c-7.6, 99), (c, 95), (c+7.6, 99), (c+8.6, 107)], 4), 1.3, 1.3, u+2.4, 1.2); steel(g, vloei([(c-20, 131), (c-9, 131.4), (c, 138.6), (c+9, 131.4), (c+20, 131)], 4), 1.2, 1.2, u+2, 1.2)
    bol(g, c, 155, 3.4, 4.8, hoog=4, uit=u); palmet(g, c, 176, 17, 15, 7, u, N); bol(g, c, 146, 3, 3, hoog=3.4, uit=u+3)
    # het smeedijzeren bovenlicht
    u = -6; H = lambda r0, r1, uu, d, mat=STAAL: g.vlak(ringsteen(c, Y, r0, r1, 180, 0), uu, d, mat); H(143.4, 147.5, 2, 10, HOUT); H(140, 143.4, 0, 8, HOUT); H(122, 124.4, u+1.2, 7); H(31.8, 34, u+1, 6.6); H(14, 16, u+1, 6.6); H(9, 10.4, u+1, 6.6); g.vlak(Polygon(cirkelboog(c, Y, 146, 180, 0, stap=4)), u-6, 8, GLAS)
    for i in range(21): a = -90+(i+.5)*180/21; rondom(g, c, Y, a, lambda: (ijzerkrul(g, c-1.4, Y-132.6, 6.4, 1 if i % 2 else -1, 270, 1.5, u, .2), bloem(g, c-1, Y-132.4, 2.6, 5, u+1, STAAL, 1)))
    for i in range(-3, 4):
        def vak():
            y = lambda r: Y-r; [bloemblad(g, c, y(108), 10, 3.4, 45*j+22.5*0, 2, u+1.4, .3, STAAL) for j in range(8)]; bol(g, c, y(108), 3.2, 3.2, hoog=4, uit=u+1.4, mat=STAAL); ijzer(g, [(c, y(104)), (c, y(40))], 1, u); steel(g, vloei([(c-24.4, y(107)), (c-21.4, y(117)), (c-11, y(120.6)), (c, y(121.6)), (c+11, y(120.6)), (c+21.4, y(117)), (c+24.4, y(107))], 3), 1.5, 1.5, u+.6, 1.2, STAAL)
            for s in (1, -1): ijzerkrul(g, c+s*11.6, y(107), 6.4, -s, 270, 1.35, u+.6, .24, vloei([(c+s*24.4, y(107)), (c+s*20.6, y(100)), (c+s*15, y(98.6))], 3)); steel(g, vloei([(c+s*24.4, y(106)), (c+s*17, y(86)), (c+s*3, y(68)), (c-s*8, y(56)), (c-s*13, y(47))], 3), 1.1, .9, u, 1.2, STAAL)
        rondom(g, c, Y, i*180/7, vak)
    for i in range(6):
        def straal():
            ijzer(g, [(c, Y-15), (c, Y-122)], 1.2, u); g.vlak((c-4, Y-112, c+4, Y-107), u+3, 1, STAAL); g.vlak((c-3, Y-60, c+3, Y-56.6), u+3, 1, STAAL)
            for s in (1, -1): ijzerkrul(g, c+s*7, Y-66, 4.6, s, 180 if s > 0 else 0, 1.3, u+.6, .28, [(c+s*1.4, Y-54), (c+s*2, Y-62)]); ijzerkrul(g, c+s*5.6, Y-49, 3.8, -s, 180 if s > 0 else 0, 1.3, u+.6, .28, [(c+s*1.4, Y-59), (c+s*1.6, Y-52)])
        rondom(g, c, Y, (i-2.5)*180/7, straal)
    for a in range(-60, 61, 30): rondom(g, c, Y, a, lambda: ijzer(g, [(c, Y-16), (c, Y-32)], .8, u))
    # het kalf en de middenstijl
    g.vlak((c-154, 332, c+154, 366), 2, 14); kap_(g, c-154, c+154, 363.6, 'r2+.6 r1.6+.8 r1.6+.6 r5 r11 r4.4+.8 r2.6+.8 r5+1.4', 2, 14, links=0, rechts=0); g.vlak((c-163, 364, c+163, 742), -12, 8, N, [box(c+s*87.4-49, 480, c+s*87.4+49, 719) for s in (1, -1)])
    g.vlak((c-13, 352, c+13, 372), 2, 14); kap_(g, c-9, c+9, 366, 'r2+1 r1+.8 h8+7 r1.6+1', 2, 14); g.vlak((c-8, 364, c+8, 462), 0, 13); g.vlak((c-8.6, 394, c+8.6, 402), 2, 13); [bol(g, c+s*3.6, 397.6, 1.4, 1.4, hoog=1.4, uit=2) for s in (1, -1)]; [krul(g, c+s*10, 371.6, 3, s, 270, 1.3, .3, aan=[(c+s*7, 394), (c+s*9.6, 384), (c+s*11.6, 377)], uit=-1) for s in (1, -1)]; [g.vlak(poort(c+d-1.6, c+d+1.6, 434, 403.6), 1.6, 1) for d in (-3.6, 3.6)]
    g.vlak((c-7.6, 441, c+7.6, 452), 2, 13); [steel(g, [(c-4.6, 442.6), (c+4.6, 450.6)][::k] if k > 0 else [(c+4.6, 442.6), (c-4.6, 450.6)], .8, .8, 2, 1) for k in (1, -1)]; rand_(g, (c-6, 441.6, c+6, 451.6), 'r.8+.6 r.4-.4', 2, 1)
    g.draai(c, 484, 8.4, 'r2+.8 t3+1 r1-1 h7+2.4 r1+1 r3 r1+1 r3+1 t3.6+1.4 r1-1.4 h8-5 r1-.6', -4); g.schacht(c, 682, 482, 8.8, 8.2, -4, 12); g.draai(c, 693, 9.6, 't4+1.4 r1-1.4 h3+-.6 t2.6+.6 r1-1'.replace('+-', '-'), -4); g.vlak((c-11.6, 692, c+11.6, 742.4), 8, 13)

    def deurtje(m):
        q = lambda a, y0, b, y1: (m+a, y0, m+b, y1); u = -9
        rondkap(g, m-50, m+50, 393, 371.4, 'k2.4+2 r3.4 r1+1 r3+1.6', 'r1+.6 z2.6+2 r1+.6', u+4, u+3, N, 6); kap_(g, m-42, m+42, 403, 'h4+3.4 r1+.8 r4.6+3.4 r1+.8', u+1, 6)
        # opzet met in- en uitspringende lijst en zijvoluten
        W = Polygon([(m-72, 446), (m-40, 446), (m-40, 402), (m+40, 402), (m+40, 446), (m+72, 446), (m+72, 460), (m-72, 460)]); g.vlak(W, u, 6); L = [(m-74, 444.8), (m-39.4, 444.8), (m-39.4, 404.6), (m+39.4, 404.6), (m+39.4, 444.8), (m+74, 444.8)]; g.lijst(L[::-1], 'r1.2+3.6 k2-1 r1-.6 r2.4 r.8-.8', u, 0); kap_(g, m-72, m+72, 460.4, 'k1.4+1.6 r.8', u, 6, links=0, rechts=0)
        rand_(g, q(-25.6, 417, 26, 453), 'r.8+.6 r.4-.4', u, 1); rand_(g, q(-19.4, 422.6, 20.4, 447), 'k1.6+1.4 r.6 r.6-1', u, 1); wigsteen(g, (m-5.4, m+5.4), (m-4.4, m+4.4), [(u+7, 399), (u+6, 411)], 1)
        for s in (1, -1): krul(g, m+s*54.6, 431, 8, s, 90, 1.7, .22, aan=vloei([(m+s*42, 405), (m+s*41.6, 414), (m+s*45.6, 421), (m+s*54, 423)], 3), uit=u+1); g.vlak(Polygon([(m+s*39, 404), (m+s*43, 404), (m+s*42.6, 414), (m+s*47, 421), (m+s*56, 422.6), (m+s*62.6, 431), (m+s*58, 440), (m+s*39, 440)]), u-2, 4); loofblad(g, [(m+s*48, 434), (m+s*44, 428), (m+s*41.6, 421)], 3, 8, u+.6); g.vlak((*sorted((m+s*39, m+s*70))[:1], 440, sorted((m+s*39, m+s*70))[1], 447), u, 6)
        # tandlijst, sluitsteen met diamant en de gegroefde stijltjes
        g.vlak(q(-72, 459, 72, 486), u-1, 6); g.tanden(m-60, m+60, 460.6, 467, 19, u-1, 3, .56); wigsteen(g, (m-12.4, m+12.4), (m-9, m+9), [(u+8, 459.6), (u+6, 499)], 3); piramide(g, Polygon([(m-8.6, 463.4), (m+8.6, 463.4), (m+6.2, 495), (m-6.2, 495)]), u+7, 5)
        for s in (1, -1):
            x = m+s*66.4; g.vlak((x-6.6, 460, x+6.6, 519), u+3, 6); kap_(g, x-6.6, x+6.6, 468, 'r1+.8 k3+2 r3+.8', u+3, 6); [g.vlak((x+d-1, 468, x+d+1, 482), u+4.6, 1) for d in (-3.4, 0, 3.4)]; [g.vlak(poort(x+d-1.6, x+d+1.6, 512, 490.6), u+4.4, 1) for d in (-3, 3)]; kap_(g, x-6.6, x+6.6, 521, 'r1.4+1.8 r2.4+.4 r.8-1.4', u+3, 6); [g.vlak([(x+d-1.4, 525), (x+d+1.4, 525), (x+d+1, 521), (x+d-1, 521)], u+4, 5) for d in (-5, -1.7, 1.7, 5)]
        # de omlijsting met oren en de beslagen deur
        a = 'r1+1 r3-.4 r1-.6 k3+2 r2-.6'; Z = [(m+49.6, 681), (m+49.6, 512), (m+46.6, 512), (m+46.6, 495.6), (m+28, 495.6), (m+28, 491.6), (m-28, 491.6), (m-28, 495.6), (m-46.6, 495.6), (m-46.6, 512), (m-49.6, 512), (m-49.6, 681)]; g.lijst(Z[::-1], 'k2+1.4 r1.6 r1+1 r3.6 r1.4+.8', u-2, 0)
        g.vlak(q(-49, 480, 49, 719), u-6, 2, HOUT, [box(m-35, 509, m+35, 706)]); rand_(g, q(-35, 509, 35, 706), 'k1.6+1.4 r1 h1.4-2.4 r4 k1.4+1.2 r.8 r.6-1.4', u-6, 1, HOUT); g.vlak(q(-35.4, 508.6, 35.4, 706.4), u-8, 1, HOUT)
        for y0, y1, top in ((523, 591, 1), (625, 692, 0)):
            p = box(m-21.4, y0, m+21.4, y1).difference(Point(m, 607.6).buffer(27.4, quad_segs=16)); rand_(g, p.simplify(.1), 'k1.2+1.2 r1 r.6-1', u-8, 1, HOUT); y = y0 if top else y1-10; [(g.vlak((m+s*16.4-5, y, m+s*16.4+5, y+10), u-6, 1, HOUT), kring(g, m+s*16.4, y+5, 1.8, 'k1+1 r.4-.4', u-6, HOUT)) for s in (1, -1)]
        for r, l in ((19, 'k1+1 r.6 r.4-.6'), (11.6, 'k1+1.2 r.6 r.4-.6'), (4, 'k.8+1 r.4-.6')): kring(g, m, 607.6, r, l, u-8, HOUT)
        nop(g, m, 607.6, 3, u-8, HOUT)
        for x, y in [(s*41.6, 505+26*i) for i in range(9) for s in (1, -1)]+[(s*13.6, y) for y in (505, 713) for s in (1, -1)]: spijker(g, m+x, y, 3, u-6, STAAL); steel(g, [(m+x-1.6, y), (m+x+1.6, y)], .5, .5, u-4.2, 1.2, STAAL)
        g.vlak(q(-49.6, 718.6, 49.6, 742.4), u, 6)
    for s in (1, -1): deurtje(c+s*87.4)
    for a, b in ((c-163, c-137), (c-38, c+38), (c+137, c+163)): g.vlak((a, 681, b, 742.4), -9, 6)
    g.vlak((c-B, 742, c+B, 745), 40, 20)


def fig_3(g):
    # 3: blokwerk met pilasters op voetstukken met een diamant, en een rondboog tot onder de architraaf.
    c = 286; Y = 1106; B = 210; J = [957, 980.6, 1014, 1045, 1075.6, 1105.4, 1136, 1166, 1194.4, 1225, 1256, 1287]; O = [(c-107, 1430), (c-107, Y), *cirkelboog(c, Y, 105, 180, 0, stap=4)[1:-1], (c+107, Y), (c+107, 1430)]; k = dict(links=0, rechts=0)
    g.vlak((c-B, 955, c+B, 1429), 0, 16, N, [Polygon(O)]); g.lijst(cirkelboog(c, Y, 105, stap=4), 'r3.6+1.6 r.4-1.6', 0); A = lambda x: Y-math.sqrt(109.4**2-x*x)
    H = [[(18, 957), (53, 957), (40, A(40)), (27, A(27)), (14, A(14))], [(53, 957), (84, 957), (84, 980.6), (64, A(64)), (52, A(52)), (40, A(40))], [(84, 957), (142.6, 957), (142.6, 980.6), (84, 980.6)], [(84, 980.6), (105, 980.6), (105, 1014), (86, A(86)), (75, A(75)), (64, A(64))], [(105, 980.6), (142.6, 980.6), (142.6, 1014), (105, 1014)], [(105, 1014), (121, 1014), (121, 1045), (101.6, A(101.6)), (94, A(94)), (86, A(86))], [(121, 1014), (142.6, 1014), (142.6, 1045), (121, 1045)], [(121, 1045), (130.6, 1045), (130.6, 1075.6), (107.6, A(107.6)), (105, A(105)), (101.6, A(101.6))], [(130.6, 1045), (142.6, 1045), (142.6, 1075.6), (130.6, 1075.6)], [(130.6, 1075.6), (142.6, 1075.6), (142.6, 1105.4), (109, 1105.4), (107.6, A(107.6))]]
    H += [[(107, y0), (142.6, y0), (142.6, y1), (107, y1)] for y0, y1 in zip(J[6:], J[7:])]+[[(107, 1287), (142.6, 1287), (142.6, 1317), (107, 1317)]]+[[(184.4, y0), (B, y0), (B, y1), (184.4, y1)] for y0, y1 in zip(J, J[1:]+[1317])]
    S = [Polygon([(c-18, 957), (c+18, 957), (c+14, A(14)), (c, A(0)), (c-14, A(14))])]+[Polygon([(c+s*x, y) for x, y in q]).buffer(0) for q in H for s in (1, -1)]; kussens(g, S, 5, 3, 2.4, diep=2)
    # hoofdgestel met sprongen boven de pilasters
    F = 'r1+1 h6+5 r1+.8 r10+7.6 r1.4+1 r3+.8 t5+5 r.4-1'; A_ = 'r11 r9.6+.8 r1+.8 h3+2.6 r2.6+1'; W = [(c-B, c+B, 5, k)]+[(c+s*163.5-21, c+s*163.5+21, 13, {}) for s in (1, -1)]
    for x0, x1, u, e in W: g.vlak((x0, 876, x1, 958), u, 16); kap_(g, x0, x1, 957, A_, u, 16, **e); kap_(g, x0, x1, 906, F, u, 16, **e)
    g.vlak((c-B, 865, c+B, 879), 8, 16); [voeglijn(g, (c+s*x, 866), (c+s*x, 877.6), 8, .7) for s in (1, -1) for x in (54, 86, 113, 133)]; [voeglijn(g, (c+s*x, 907), (c+s*x, 929), 5, .7) for s in (1, -1) for x in (41, 122)]; [voeglijn(g, (c+s*x, 947), (c+s*x, 957), 5, .7) for s in (1, -1) for x in (41, 122)]

    def half():
        x = c-163.5; a, b = x-21, x+21; g.vlak((a, 955, b, 1290), 10, 12); kap_(g, a, b, 983, 'r.6+.8 t2+1 r.8-1.8 r7.6 r1+1 k5+4.6 r1+1 r2+1 r5+2.4', 10, 14); kussens(g, [box(a, y0, b, y1) for y0, y1 in zip(J[1:], J[2:])], 14, 3, 2.6, diep=-8)
        # voet, voetstuk met diamant en plint
        kap_(g, a, b, 1336, 'r2+8 r6+1 h9+3.6 r1-3.4 r8-1 r7.6-1.4 r1-.6 t8-1 r1-1.6 h4-3', 12, 14); g.vlak((a-7, 1334, b+7, 1398), 20, 14); q = (x-24, 1342, x+24, 1390); rand_(g, q, 'k2.4+2 r1.4-1', 20, 1); [g.vlak(v, 20.4, 1) for v in (box(*q).buffer(-3, join_style=2),)]; helling = [(x-20, 1346), (x+20, 1346), (x+20, 1386), (x-20, 1386)]
        piramide(g, helling, 20.4, 12); g.vlak((x-7, 1359, x+7, 1373), 30, -20); rand_(g, (x-7, 1359, x+7, 1373), 'r1.4+1.6 r.6-1', 30, 1); bol(g, x, 1366, 3, 3, hoog=3, uit=30); kap_(g, a-7, b+7, 1428.4, 'z8+14 r1-3 r7-.4 r1-.6 r8-2.6 h7-5 r1-1.4', 20, 14)
        for p, q_, u in ((c-B, x-20, 0), (x+20, c-107, 0)): l = dict(links=0, rechts=2 if p > x else 0); kap_(g, p, q_, 1336, 'r2+3 r15+.6 r2-1', u, 16, **l); kap_(g, p, q_, 1428.4, 'z8+7 r1-1.6 r7-.4 r1-.6', u, 16, **l)
        kap_(g, c-142.6, c-107, 1128.6, 'r2.4+1.6 r8+1.4 r1.4+1 h4+4 r1+.6 r4+1.6', 1, 16, links=0)
    beide(g, c, half); g.vlak((c-B, 1428, c+B, 1462), 46, 18)


def poort_5(g):
    # 5: dubbele deur met een waaier van smeedwerk, een rooster van schubben en schampblokken.
    c = 287; k = dict(links=0, rechts=0); Y = 1200; O = [(c-55.6, 1376), (c-55.6, Y), *cirkelboog(c, Y, 55.6, 180, 0, stap=5)[1:-1], (c+55.6, Y), (c+55.6, 1376)]; V = box(c-64, 1135.6, c-20, 1173).difference(Point(c, Y).buffer(72, quad_segs=24)); T = rondpunt(max(delen(V), key=lambda q: q.area).exterior.coords, .7)
    g.vlak((c-69, 1130, c+69, 1377), 0, 10, N, [Polygon([(c-62.4, 1377), (c-62.4, 1202), (c-55.6, 1202), (c-55.6, Y), *cirkelboog(c, Y, 55.6, 180, 0, stap=5)[1:-1], (c+55.6, Y), (c+55.6, 1202), (c+62.4, 1202), (c+62.4, 1377)]), T, spieg(T, c)]); [inzet(g, q, 0, 'r.8+.6 r.4-1.4 r.4', -1, N, 9) for q in (T, spieg(T, c))]; g.lijst(cirkelboog(c, Y, 55.6, stap=5), 'r1.6+.8 r5 r.4+.6 r.6-.6', 0)
    g.vlak((c-94, 1108, c+94, 1131), 2, 10); kap_(g, c-94, c+94, 1131, 'r8 r7+.8 r1+.8 h3+2.4 r3.4+1.4', 2, 10, **k)

    def half():
        a, b = c-94, c-81.6; g.vlak((a, 1130, b, 1304), 5, 10); l = dict(links=0, rechts=2); kap_(g, a, b, 1152.4, 'r.6+.6 r1.6+.6 r.6-1.2 r3.4 r.8+.8 k3.4+3.4 r1+.8 r4+1 r2.6+1.6', 5, 10, **l); kap_(g, a, b+3, 1316, 'r4+3.4 h4-1.6 r1-.6 t4+-.4 r1-.6'.replace('+-', '-'), 5, 10, **l); g.vlak((a, 1314, b+7, 1377), 8, 10); kap_(g, a, b+7, 1322, 'h2.4+1.6 r1+.6 r2.6+1', 8, 10, **l); kap_(g, a, b+7, 1376.4, 'r7+5 r1.4-1 h5-3 r1.4-1', 8, 10, **l); g.vlak((c-74, 1331, c-66, 1377), 3, 10)
        g.vlak((c-69, 1202, c-61.4, 1217.6), 1.4, 10); kap_(g, c-69, c-61.4, 1217.4, 'r.6+.6 r1.4+.4 r.6-1 r6 r.6+.6 h2.4+1.8 r2+.8', .6, 10, links=0)
        # vleugel met een klein paneel, een rooster en een onderpaneel
        x = c-32; u = -5; g.vlak((c-62.4, 1216, c, 1377), u-3, 5, HOUT); g.samen(lambda: g.vlak((c-62, 1217, c-3, 1374), u, 3, HOUT, [box(x-11.6, 1253, x+11.6, 1303.4)])); L = 'k1.6+1.4 r1 h1.4-1.6 r.8 k1+.8 r.4-.6'
        rand_(g, (x-23, 1224.6, x+23, 1314.4), L, u, 1, HOUT); rand_(g, (x-15, 1233, x+15, 1246), 'k1.4+1.4 r.8 z2.4-1.2 r.4', u, 1, HOUT); rand_(g, (x-15, 1249, x+15, 1307), 'k1.4+1.4 r1 r1-.6', u, 1, HOUT); g.vlak((x-12, 1252.6, x+12, 1303.8), u-2.4, 1, ZWART); boogrij(g, x-11.6, x+11.6, 1252, 1303, 2, 9, 1, u-1.6); [steel(g, [(x+d, 1254), (x+d, 1302.6)], .8, .8, u-1.6, 1.2, STAAL) for d in (-10.8, 10.8)]
        rand_(g, (x-23, 1322, x+23, 1367), L, u, 1, HOUT); rand_(g, (x-15, 1330.6, x+15, 1360), 'k1.6+1.6 r1 z2.4-1.6 r.4', u, 1, HOUT); g.vlak([(x-3.6, 1315), (x+3.6, 1315), (x+1.6, 1320), (x-1.6, 1320)], u+4, -1, STAAL); kring(g, x, 1323.6, 3.6, 'k1.6+2 r.6-1', u+2, STAAL); bol(g, x, 1329, 2.4, 2, hoog=3, uit=u+3, mat=STAAL)
        # het schampblok in de hoek
        q = [(c-62.4, 1345), (c-55, 1345), (c-55, 1354), (c-47.6, 1361), (c-45, 1376.6), (c-62.4, 1376.6)]; g.vlak(q, 4, 8); [bloemblad(g, c-58+i*3.6, 1374, 13-i*2, 5.4, 10+i*16, 2.4, 4, .4) for i in range(4)]; krul(g, c-58.4, 1350, 3, -1, 270, 1.3, .3, uit=4); steel(g, [(c-58, 1354), (c-47, 1363)], 1.4, 1.4, 4, 1.2)
    beide(g, c, half); g.draai(c, 1374, 2.6, 'r5+.8 r1-.8 r149 r1+.6 r2', -4, mat=HOUT); kap_(g, c-61.4, c+61.4, 1217, 'r11 r1+.6 r3+.8', -2, 8, N, **k); g.vlak((c-61.6, 1202, c+61.6, 1217), -2, 8)
    # de waaier
    u = -5; g.vlak(Polygon(cirkelboog(c, Y, 55, 180, 0, stap=5)), u-3, 2, GLAS); g.vlak(ringsteen(c, Y, 52.6, 55.6, 180, 0), u+2, 6, HOUT); g.vlak(ringsteen(c, Y, 50.6, 52.6, 180, 0), u, 3, STAAL); g.vlak(ringsteen(c, Y, 12.6, 14.6, 180, 0), u+1.4, 4, STAAL); g.vlak((c-52, 1199, c+52, 1202.4), u+1, 4, STAAL)
    for i in range(9): rondom(g, c, Y, -80+20*i, lambda: (loofblad(g, [(c, Y-14), (c, Y-30), (c, Y-50)], 5, 15, u-.6, 0, STAAL, 1.8, 1, .4), [ijzerkrul(g, c+s*3.4, Y-27, 2.4, s, 270, 1.2, u+.6, .3) for s in (1, -1)]))
    for i in range(10): rondom(g, c, Y, -90+20*i+(.8 if i == 0 else -.8 if i == 9 else 0), lambda: ijzer(g, [(c, Y-14), (c, Y-51)], .7, u-.6))
    [ijzerkrul(g, c+s*5, Y-5.4, 4, -s, 270, 1.5, u, .26) for s in (1, -1)]; palmet(g, c, Y-1, 7, 10, 5, u, STAAL); g.vlak((185, 1376.4, 392, 1379), 18, 10)


def fig_4(g):
    # 4: poort met een geprofileerde boog uit losse stenen; de profielen lopen dood op een afgeschuinde dorpel boven een voetstuk.
    c = 787; Y = 1061; B = 202; R = 201; P = lambda r, a: (c+r*math.sin(math.radians(a)), Y-r*math.cos(math.radians(a))); G = [0, 6.9, 20, 33, 46, 59, 71.6, 84]; J = [1040.6, 1074.6, 1125.4, 1176, 1227, 1277.4]; L = 'r.4-4 r5.8 r.4+3 h12-10 r.4-1 r4.4-1 r.4-1 z23.2-5'
    boog_ = Polygon([*cirkelboog(c, Y, R, stap=3), (c+R, 1070), (c-R, 1070)]); m = box(c-B, 859, c+B, 1062).difference(boog_.buffer(.2)); S = [(859, 881, (145, 70)), (881, 920.6, (174.6,)), (920.6, 957, ()), (957, 1000, ()), (1000, 1062, ())]
    for y0, y1, v in S:
        for s in (1, -1): r_ = m.intersection(box(*sorted((c, c+s*B))[:1], y0, sorted((c, c+s*B))[1], y1)); x = [0, *v[::-1], B]; [g.vlak(d.buffer(-1.2, join_style=2).simplify(.03), 0, 18) for a, b in zip(x, x[1:]) for d in delen(r_.intersection(box(*sorted((c+s*a, c+s*b))[:1], 800, sorted((c+s*a, c+s*b))[1], 1100))) if d.area > 6]
    # de specie in de voegen: hetzelfde profiel iets naar achteren
    v = 3.; [g.vlak(d, -v, 17, MORTEL) for d in delen(m.buffer(-.3, join_style=2))]; g.vlak(Polygon([(c-R+.4, J[1]), *cirkelboog(c, Y, R-.4, 180, 0, stap=3), (c+R-.4, J[1]), (c+182, J[1]), *cirkelboog(c, Y, 182, 0, 180, stap=3), (c-182, J[1])]), 1.4-v, 17, MORTEL); g.lijst([(c+182, 1298), *cirkelboog(c, Y, 182, 0, 180, stap=3), (c-182, 1298)], L, 1.4-v, 0, MORTEL)
    # vijftien boogstenen, elk met zijn eigen stuk profiel
    A = [-a for a in G[::-1]][:-1]+G[1:]
    for a, b in zip(A, A[1:]): g.vlak(ringsteen(c, Y, 182, R, 90-a-.34, 90-b+.34), 1.4, 18); g.lijst(cirkelboog(c, Y, 182, 90-b+.38, 90-a-.38, stap=3), L, 1.4, 0)
    t = 6*math.pi/180
    for s in (1, -1):
        p = cirkelboog(c, Y, 182, 0, 6, stap=3) if s > 0 else cirkelboog(c, Y, 182, 174, 180, stap=3); w = [(c+182, J[1]), *p] if s > 0 else [*p, (c-182, J[1])]; g.lijst(w, L, 1.4, 0); a, b = sorted((c+s*182, c+s*R)); g.vlak(Polygon([(c+s*182, J[1]), (c+s*182, Y), (c+s*181, Y-19), (c+s*200, Y-21), (c+s*R, Y), (c+s*R, J[1])]), 1.4, 18)
        for y0, y1 in zip(J[1:], J[2:]+[1299]): g.vlak((a, y0+1.1, b, y1-1.1), 1.4, 18); g.vlak((a, y0, b, y1), 1.4-v, 17, MORTEL); g.lijst([(c+182, y1-1.1), (c+182, y0+1.1)] if s > 0 else [(c-182, y0+1.1), (c-182, y1-1.1)], L, 1.4, 0)
        a, b = sorted((c+s*135, c+s*182)); stut(g, a, b, [(-17, 1279), (-14, 1285), (-4, 1288), (3, 1299), (3, 1301)], 18); a, b = sorted((c+s*135.4, c+s*B)); g.vlak((a, 1298.6, b, 1424.6), 3, 18); kap_(g, a, b, 1424.6, 'r51+3 r.4-4 r1.8 r.4+3.6 h18-6.6 r4.4+2.4 r.6+1.4 r7.8 r.4+3.2 r10 k7-7', 3, 18, links=2 if s > 0 else 0, rechts=2 if s < 0 else 0)
    g.vlak((c-B-2, 1424, c+B+2, 1458), 12, 18)


def poort_6(g):
    # 6: deur in een dubbele boogomlijsting met medaillons, een kop met loof als sluitstuk en ijzeren roosters.
    c = 788; Y = 1186; k = dict(links=0, rechts=0); u = -7; O = [(c-57, 1372), (c-57, Y), *cirkelboog(c, Y, 57, 180, 0, stap=5)[1:-1], (c+57, Y), (c+57, 1372)]; buiten = lambda r, y: [(c-r, y), (c-r, Y), *cirkelboog(c, Y, r, 180, 0, stap=4)[1:-1], (c+r, Y), (c+r, y)]
    N1 = Polygon(buiten(80, 1344)).difference(Polygon(buiten(69.4, 1400))); g.vlak((c-94, 1096, c+94, 1352), 0, 10, N, [unary_union([Polygon(O), *delen(N1)])]); [g.vlak(d, -2.6, 8) for d in delen(N1.buffer(.4))]
    g.lijst(buiten(80, 1351), 'k1.6+1.4 r1 r.6-.6 r1.6 h1+1 r.8-1', 0); g.lijst(buiten(57, 1351), 'k2.4+1.6 r1 r.8-.8 r3 r.8+1 h2.4+1.4 r1.6-.6 r.4-.8', 0); [g.vlak((*sorted((c+s*69, c+s*87))[:1], 1344, sorted((c+s*69, c+s*87))[1], 1352), 1.4, 10) for s in (1, -1)]
    for s in (1, -1):
        x = c+s*73.4; [krans(g, x, 1117.6, 0, 0, 0) for _ in ()]; g.vlak(Point(x, 1117.6).buffer(14, quad_segs=12), 1.6, 1); kring(g, x, 1117.6, 9.4, 'k1.4+1.4 r1.4 r.6-1 r1', 1.6); bloem(g, x, 1117.6, 8.4, 8, 1.6); kop(g, x, 1117.6, 9, 2.6, 'golf')
        a, b = sorted((c+s*87, c+s*94)); g.vlak((a, 1080, b, 1352), 2.6, 10); g.vlak((a+2, 1080, b-2, 1352), 4, 1)
        p, q = sorted((c+s*94, c+s*105)); Z = [1080, 1097, 1123.6, 1145.4, 1166.6, 1188.4, 1210, 1231]; [g.vlak((p, y0+.7, q, y1-.7), 0, 10) for y0, y1 in zip(Z, Z[1:])]; g.vlak((p, 1078, q, 1352), -1.2, 8); g.vlak((p, 1237, q, 1272), .6, 10); g.vlak((p, 1275, q, 1352), 0, 10); kap_(g, p, q, 1237.6, 'r2+1.6 h2+1 r1.4+.8', .6, 10, **k); kap_(g, p, q, 1275.6, 'r1.6+1 r1.6+1', .6, 10, **k); w = [(c+s*105, 1241), (c+s*97.6, 1241), (c+s*97.6, 1268), (c+s*105, 1268)]; g.lijst(w if s < 0 else w[::-1], 'r.8+.6 r.4-.4', .6); kap_(g, p, q, 1352, 'r4+1.4 r1-.8', 0, 10, **k)
    g.vlak((c-105, 1057, c+105, 1098), 1, 10); kap_(g, c-105, c+105, 1103.6, 'r2.4+1 r1+.6 r2.4+.8 r.6-1.2', 0, 10, **k); kap_(g, c-105, c+105, 1081.4, 'r2+.8 r1+.6 r2.4+.8 k3+2.6 r1+.8 r4.6+4 r1+.8 r2+.8 h3+2.6 r3+1', 1, 10, **k); [rand_(g, (*sorted((c+s*27, c+s*87))[:1], 1083, sorted((c+s*27, c+s*87))[1], 1096.6), 'r.8+.6 r.4-.4', 1, 1) for s in (1, -1)]
    for s in (1, -1): [bloem(g, c+s*x, 1089.4, 4.4, 7, 1) for x in (33.4, 78.6)]; bol(g, c+s*56, 1089.4, 2, 2, hoog=2, uit=1)
    # de kop met loof en vruchten
    masker_(g, c-1, 1092, 26, 5, .8, 0, 'blad'); [loofblad(g, vloei([(c-1+s*7, 1112), (c-1+s*18, 1103), (c-1+s*23, 1088), (c-1+s*17, 1075)], 3), 6, 13, 3, 0) for s in (1, -1)]; [bol(g, c-1+s*a, y, 2.8, 2.8, hoog=3.4, uit=6) for s in (1, -1) for a, y in ((14, 1100), (18, 1094), (13, 1107), (19, 1083), (8, 1112))]; acanthus(g, c-1, 1068, 1082, 14, 5, 3); bloemblad(g, c-1, 1108, 12, 9, 180, 3, 5, .6)
    # de deur: boogvormig bovenlicht, twee vierkante roosters en twee vakken met een doorgestoken raam
    g.vlak(unary_union([Polygon(O)]), u-3, 6, HOUT); T = Polygon([*cirkelboog(c, Y, 55.4, 180, 0, stap=5), (c+55.4, 1189.6), (c-55.4, 1189.6)]); rand_(g, T, 'k1.6+1.4 r1 h1.6-1.4 r1', u-3, 1, HOUT); q = T.buffer(-5, join_style=2); g.vlak(q, u-2.6, 1, GLAS); y = 1184
    for i in range(5):
        def tak(): ijzer(g, [(c, Y-12), (c, Y-49)], 1, u-1.6); [ijzerkrul(g, c+s*6.4, Y-39, 5, s, 180 if s > 0 else 0, 1.4, u-1.6, .26, [(c+s*1, Y-24), (c+s*1.6, Y-33)]) for s in (1, -1)]; [ijzerkrul(g, c+s*4.4, Y-23, 3.4, s, 180 if s > 0 else 0, 1.3, u-1.6, .28, [(c+s*.8, Y-14), (c+s*1, Y-19)]) for s in (1, -1)]; bloemblad(g, c, Y-42, 7, 4, 0, 1.6, u-1, .4, STAAL)
        rondom(g, c, Y-2, (i-2)*36, tak)
    for i in range(6): rondom(g, c, Y-2, (i-2.5)*32, lambda: ijzer(g, [(c, Y-14), (c, Y-48)], .7, u-1.8))
    g.vlak(ringsteen(c, Y-2, 26.6, 28, 180, 0), u-.6, 2, STAAL); g.vlak((c-6.4, 1177, c+6.4, 1184), u, 2, WIT)

    def vleugel6():
        x = c-28.6; a, b = x-26.6, x+26.6; rand_(g, (a, 1193, b, 1247), 'k1.8+1.6 r1.6 h1.6-1.6 r1', u-3, 1, HOUT); K = box(x-20.6, 1199.4, x+20.6, 1240.6); g.vlak(K, u-2.6, 1, GLAS); rand_(g, K, 'r1+1 r.4-.6', u-2.6, 1, STAAL); y = 1220
        for i in range(4): rondom(g, x, y, 90*i, lambda: ([ijzerkrul(g, x+s*5, y-15.4, 3.4, s, 180 if s > 0 else 0, 1.4, u-1.6, .28, [(x+s*1, y-10), (x+s*1.4, y-14)]) for s in (1, -1)], [ijzerkrul(g, x+s*15.4, y-14.6, 3.4, -s, 270, 1.3, u-1.6, .28) for s in (1,)], loofblad(g, [(x+19, y-19), (x+12, y-12), (x+5.6, y-5.6)], 3, 8, u-1.8, 0, STAAL, 1.6)))
        w = [(x+(7.4+4.6*math.cos(4*t))*math.cos(t+math.pi/4), y+(7.4+4.6*math.cos(4*t))*math.sin(t+math.pi/4)) for t in (2*math.pi*i/48 for i in range(49))]; w = [(x+(10.4+3*math.cos(4*t))*math.cos(t), y+(10.4+3*math.cos(4*t))*math.sin(t)) for t in (2*math.pi*i/48 for i in range(49))]; steel(g, w, 1, 1, u-1.6, 1.2, STAAL)
        rand_(g, (a, 1252, b, 1371), 'k1.8+1.6 r1.6 h1.6-1.6 r1', u-3, 1, HOUT); g.vlak((x-20.4, 1258, x+20.4, 1344), u-2.6, 1, HOUT); f = lambda *v: g.vlak(v, u-.4, 3, HOUT); f(x-20.4, 1268, x+20.4, 1271); f(x-20.4, 1342, x+20.4, 1345.4); f(x-1.8, 1270, x+1.8, 1284); f(x-1.8, 1330, x+1.8, 1343); [f(*sorted((x+s*9, x+s*20.4))[:1], y-1.4, sorted((x+s*9, x+s*20.4))[1], y+1.4) for s in (1, -1) for y in (1296, 1318.4)]
        rand_(g, (x-10.6, 1283, x+10.6, 1331), 'k1.6+1.6 r1.6 r1.6-1.6 r.4', u-.6, 1, HOUT); g.vlak((x-10, 1283.6, x+10, 1330.4), u-1.8, 1, HOUT); kap_(g, x-20.4, x+20.4, 1371, 'r3.4+1.4 r3-.6 r1+.8 r2.6+.4 h3-1.4 r1-.6', u-2.6, 1, HOUT, **k); g.vlak([(c-64.6, 1372), (c-48.6, 1372), (c-50, 1351), (c-64, 1351)], 5, 10)
    beide(g, c, vleugel6); g.vlak((c-1.8, 1190, c+1.8, 1371), u, 4, HOUT); g.vlak((674, 1372, 907, 1374.4), 18, 10)


@blad('050L', 'Poortdeuren en poorten uit de moderne Franse renaissance: zes poorten met deuren, bovenlichten en blokwerk', (16, 6), 1470)
def _(b, H):
    g = Gevel(b, H)
    for f, d in ((fig_1, 1.2), (fig_2, 1.35), (fig_3, 1.35), (poort_5, 1.4), (fig_4, 1.6), (poort_6, 1.4)): dieper(g, d, lambda: f(g))
