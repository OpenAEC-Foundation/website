"""Gugel, plaat IV.59: bierhallen en restaurants. Vier houten hallen die rondom zijn afgebouwd, met de diepte uit hun vijf platte gronden."""
from i_161_tuinhuis import *
from i_170_vakwerkhuizen import deur_h, voet_h
from loof import acanthus, voluut, steel, wijnblad
from plan import plan, recht, wentel

B_197 = '231L'


# ---- Hulpfuncties voor hallen van hout en glas ----
def kam(h, x0, x1, y, s, hoog, u, dik=1.4, mat=STAAL, voet=1.):
    """Een kam van ronde tanden op een lijst: s is de steek, y de voet."""
    n = max(1, round((x1-x0)/s)); s = (x1-x0)/n; P = [(x0, y)]
    for i in range(n): P += [(x0+(i+.5)*s-s*.46*math.cos(t), y-voet-(hoog-voet)*math.sin(t)**.7) for t in (math.pi*j/6 for j in range(7))]
    bk(h, Polygon(P+[(x1, y)]).buffer(0), u, u-dik, mat, klein=.1)


def ring_h(g, V, P, mat=HOUT, diep=6.):
    """Een lijst helemaal rond een plattegrond V = [(x, uit), ...], van rechtsachter over voor naar linksachter; P = [(uitsprong, y), ...] van boven naar beneden."""
    q = [(v, g.H-y) for v, y in P[::-1]]; i = min(v for v, _ in q)-diep; g.zet(mat, 5, [round(w, 2) for x, u in V for w in (x, -u)], 1, [round(w, 2) for e in q+[(i, q[-1][1]), (i, q[0][1])] for w in e])


def zijden_h(V): return [(b, a) for a, b in zip(V, V[1:]+V[:1])]           # de wanden bij zo'n plattegrond, elk van links naar rechts van buiten gezien


def plaat_h(g, V, y0, y1, mat=N): g.zet(mat, 2, round(g.H-y1, 2), round(g.H-y0, 2), [round(w, 2) for x, u in V for w in (x, -u)])


def kap_h(g, V, top, y0, y1, b, h, over=0., mat=LEI, dik=2.4, rib=.9):
    """Een kap op de veelhoek V: schilden van de goot op y0 (met overstek) naar de nok `top` = [(x, uit)] of twee punten op y1."""
    W = list(Polygon(V).buffer(over, join_style=2).exterior.coords)[:-1]; T = LineString(top) if len(top) > 1 else None; dicht_ = lambda p: min(top, key=lambda t: math.dist(p, t)); m = Polygon(V).centroid
    for a, e in zip(W, W[1:]+W[:1]):
        s, t = dicht_(a), dicht_(e); P = [(*a, y0), (*e, y0), (*t, y1)]+([(*s, y1)] if s != t else []); P = [(x, u, y) for x, u, y in P]; n = ((a[1]-e[1]), -(a[0]-e[0])); k = math.hypot(*n); n = (n[0]/k, n[1]/k); mx, mu = (a[0]+e[0])/2-m.x, (a[1]+e[1])/2-m.y; n = n if n[0]*mx+n[1]*mu > 0 else (-n[0], -n[1])
        dakschild(g, P, b, h, mat, 'recht', dik, buiten=n)
    return W


def hoekrib(g, A, E, r=1., mat=LOOD):
    """Een loden rib tussen twee punten (x, uit, y)."""
    d = np.array([E[0]-A[0], A[1]-E[1], A[2]-E[2]], float); L = float(np.linalg.norm(d)); d /= L; a = np.array([0, 1., 0]) if abs(d[1]) < .9 else np.array([1., 0, 0]); e = np.cross(a, d); e /= np.linalg.norm(e); f = np.cross(d, e)
    g.b.d.append({'g': [[mat, 6, 0, 0, [0, 0, r, 0, r, round(L, 2), 0, round(L, 2)]]], 'm': [round(float(v), 5) for i, o in zip(range(3), (A[0], -A[1], g.H-A[2])) for v in (e[i], f[i], d[i], o)]})


def latten(h, v, s, u, br=.8, mat=HOUT, achter=NOTEN):
    """Een vak met kruislings latwerk voor een donker paneel."""
    q = h.vorm(v); x0, y0, x1, y1 = q.bounds; b = y1-y0; n = int((x1-x0+b)/s)+1; W = unary_union([LineString([(x0+i*s-(b if t else 0), y0), (x0+i*s-(0 if t else b), y1)]).buffer(br/2, cap_style=2) for i in range(n+1) for t in (0, 1)]).intersection(q)
    for d in delen(W): bk(h, d, u, u-1, mat, klein=.1)
    bk(h, q, u-.9, u-2.4, achter)


def strepen(h, v, s, u, mat=HOUT, dik=3.):
    """Een borstwering van smalle staande delen met een ronde naad."""
    x0, y0, x1, y1 = h.vorm(v).bounds; n = max(1, round((x1-x0)/s)); s = (x1-x0)/n; [bk(h, (x0+i*s+.35, y0, x0+(i+1)*s-.35, y1), u, u-dik, mat) for i in range(n)]; bk(h, (x0, y0, x1, y1), u-1.2, u-dik-.4, mat)


def lamellen(h, v, s, u, mat=HOUT, dik=2.6):
    """Liggende delen die over elkaar vallen."""
    q = h.vorm(v); x0, y0, x1, y1 = q.bounds; n = max(1, round((y1-y0)/s)); s = (y1-y0)/n
    for i in range(n): d = q.intersection(box(x0, y0+i*s+.45, x1, y0+(i+1)*s)); [bk(h, e, u, u-dik, mat) for e in delen(d)]
    bk(h, q, u-1.4, u-dik-.4, mat)


def gordijn(h, P, s, u, mat=WIT):
    """Een gordijn met staande plooien in de omtrek P."""
    q = h.vorm(P); x0, y0, x1, y1 = q.bounds; n = max(2, round((x1-x0)/s)); s = (x1-x0)/n
    for i in range(n):
        for d in delen(q.intersection(box(x0+i*s, y0-1, x0+(i+1)*s, y1+1))): d.area > .3 and bk(h, d, u+(.9 if i % 2 else 0), u-1, mat, klein=.2)


def rozet_h(h, x, y, r, u, mat=HOUT, hart=HOUT, n=8):
    """Een rond medaillon met een lijst en een bloem."""
    h.knop(x, y, r, 'o1.2+1.6 r1 h1.2-1.6', u, mat); [bloemblad(h, x, y, r*.62, r*.36, 360/n*i, 1.2, u+.2, .3, hart, .7) for i in range(n)]; bol(h, x, y, r*.16, r*.16, hoog=1.6, uit=u+.2, mat=hart)


def piek(g, x, u, y0, y1, r, mat=STAAL, armen=True):
    """Een ijzeren piek met twee knopen en een kruis van blaadjes."""
    h = y0-y1; hals(g, x, u, [(r, y0), (r*.5, y0-h*.05), (r*.5, y0-h*.2), (r*1.1, y0-h*.24), (r*.4, y0-h*.29), (r*.35, y0-h*.5), (r*.9, y0-h*.53), (r*.35, y0-h*.57), (r*.25, y0-h*.8), (.1, y1)], mat)
    for a in (0, 90, 180, 270) if armen else (): straal(g, x, lambda q: steel(q, [(0, y0-h*.5), (r*1.5, y0-h*.52), (r*2.6, y0-h*.58), (r*2.9, y0-h*.66)], r*.28, r*.1, 0, 1.6, mat), (a,), u)


# ---- Fig. 1: de bierhal met twee vleugels ----
C_1 = 552.5; G_1 = 555.; M_1 = 2.46
W1 = [('n', 170.5, 200), ('b', 200, 293), ('n', 293, 320.5), ('b', 320.5, 413.5), ('n', 413.5, 436)]
DW, DM = 184., 20.                                                       # diepte van de vleugels en voorsprong van het midden


def hal_1(h, vakken, dicht=False):
    """De wand van een vleugel: smalle vakken met latwerk en een rozet, brede vakken met ronde hoeken, en eronder de geribde borstwering."""
    a, e = vakken[0][1], vakken[-1][2]
    for y0, y1, u in ((422, 429, 1), (453.6, 459, .8), (515.6, 521, 1.6), (539.6, 545.6, 1.6)): bk(h, (a, y0, e, y1), u, -6)
    for x in {v for _, p, q in vakken for v in (p, q)}: bk(h, (x-3 if x > a else x, 411, x+3 if x < e else x, 546), 1.8 if a < x < e else 1.7, -6.4); [bk(h, (max(a, x-3.8), y-1.6, min(e, x+3.8), y+1.6), 2.8, 0) for y in (425.5, 456, 518, 541)]
    for s, p, q in vakken:
        p, q = p+3, q-3; m = (p+q)/2; bk(h, (p, 411, q, 422), -1.6, -5, NOTEN); n = max(1, round((q-p)/12)); w = (q-p)/n; [bk(h, (p+(i+.12)*w, 414, p+(i+.88)*w, 420.6), -.2, -3, WIT) for i in range(n)]
        if s == 'n':
            r = min(9.4, (q-p)/2-.8); bk(h, (p, 429, q, 453.6), 0, -4, HOUT, [Point(m, 441.4).buffer(r-1)]); bk(h, Point(m, 441.4).buffer(r), -2, -4, NOTEN); h.boog(m, 441.4, r-1.2, 'o1.6+1.4', 0, 180, -180, mat=HOUT); [bloemblad(h, m, 441.4, r*.62, r*.4, 72*i, 1.2, -2, .3, WIT, .7) for i in range(5)]
            latten(h, (p, 459, q, 515.6), 5.4, -1.2); strepen(h, (p, 521, q, 539.6), 3.4, 0)
        else:
            O = Polygon([(p+2, 453.7), (p+2, 449), *[(p+20-18*math.cos(t), 449-17.4*math.sin(t)) for t in (math.pi/2*i/8 for i in range(9))], *[(q-20+18*math.sin(t), 449-17.4*math.cos(t)) for t in (math.pi/2*i/8 for i in range(9))], (q-2, 453.7)])
            bk(h, (p, 429, q, 453.7), 0, -5, HOUT, [O]); h.lijst([c for c in list(O.exterior.coords)[1:-2]], 'o1.4+1.2', 0, 0, HOUT, 1); strepen(h, (p, 521, q, 539.6), 3.6, 0)
            for x in (p, q-2.6): bk(h, (x, 459, x+2.6, 515.6), 0, -5)
            if dicht: bk(h, (p+2, 459, q-2, 515.6), -3, -4, GLAS); bk(h, O, -3, -4, GLAS); [bk(h, (x-.6, 431.6, x+.6, 515.6), -2, -4.4) for x in (m-(q-p)/6, m+(q-p)/6)]
            else: gordijn(h, [(p+2, 432), (q-2, 432), (q-2, 451), *[(q-2-(q-p-4)*i/6, 451-6*math.sin(math.pi*i/6)) for i in range(1, 6)], (p+2, 451)], 6, -4)


def doeken_1(h, s, x0, x1):
    """De opgenomen gordijnen onder het kalf, zoals getekend."""
    f = (lambda v: x0+v*(x1-x0)) if s > 0 else (lambda v: x1-v*(x1-x0)); gordijn(h, [(f(0), 459), (f(1), 459), (f(.98), 462), (f(.72), 471), (f(.45), 478), (f(.2), 474), (f(.05), 466)], 5, -3); gordijn(h, [(f(.28), 476), (f(.45), 478), (f(.72), 471), (f(.98), 462), (f(1), 515), (f(.32), 515)], 3.2, -4.6)


def midden_1(g):
    """Het hogere middenstuk met de grote boog, twee smalle bogen, medaillons en een attiek."""
    c, u = C_1, DM; X = [437.5, 495, 610, 667.5]; a, e = 434.5, 670.5; O = poort(c-44.5, c+44.5, 548, 451); B_ = [poort(m-17, m+17, 515.6, 449) for m in (466, 2*c-466)]
    def voor(h):
        for x in X: paal(h, (x, 371), (x, 546), 6.4, 2, -6, 1.2); [bk(h, (x-4.4, y-2, x+4.4, y+2), 3.2, 0) for y in (374, 399, 427, 455, 518, 541)]
        for m, b in zip((466, 2*c-466), B_):
            p, q = m-25.4, m+25.4; M_ = Point(m, 397.6); bk(h, (p, 371, q, 424), 0, -4, HOUT, [M_.buffer(18.4)]); latten(h, box(p, 372, q, 423).difference(M_.buffer(21)), 5, 1.2, .8, HOUT, HOUT); h.boog(m, 397.6, 18, 'o2+2 r1.6 h2-1.6', .6, 180, -180, mat=HOUT); bk(h, M_.buffer(18.6), -2.6, -4, NOTEN)
            wijnblad(h, m, 402, 12, 0, 5, 60, -2.4, WIT); bol(h, m, 408, 7, 3.4, hoog=3, uit=-2, mat=WIT); bk(h, (p, 424, q, 429), 1, -5)
            bk(h, box(p, 429, q, 515.7).difference(b.buffer(3)), 0, -5, HOUT, [b]); bk(h, b.buffer(3).intersection(box(0, 0, 999, 515.6)), 1.2, -5, HOUT, [b]); bk(h, (m-17, 452, m+17, 455.4), 0, -4.4); [bk(h, (m+s*17-1.4, 455, m+s*17+1.4, 515.6), 2.2, 1) for s in (-1, 1)]
            gordijn(h, [(m-16, 456), (m+16, 456), (m+16, 515), (m+13, 495), (m, 458), (m-13, 495), (m-16, 515)], 3, -3); gordijn(h, [(m, 458), (m+12, 494), (m+14, 515), (m-14, 515), (m-12, 494)], 3.4, -6)
            strepen(h, (p, 521, q, 540), 3.6, 0); [bk(h, (p, y0, q, y1), 1.6, -5) for y0, y1 in ((515.7, 521), (540, 546))]
        # de grote boog met zijn zwikken, en twee vlakken latwerk daarboven
        for p, q in ((498.4, c-2.4), (c+2.4, 606.6)): latten(h, (p, 372, q, 397), 5.4, -.6)
        bk(h, (c-2.6, 371, c+2.6, 404), 1.4, -5); bk(h, (498, 396.6, 607, 401), 1, -5); Z = box(498.2, 401, 606.8, 546); bk(h, Z, -1, -6, HOUT, [O]); h.lijst([(c-49.5, 546), *cirkelboog(c, 451, 49.5), (c+49.5, 546)], 'r1.4+2 o3+1.6', -.8, 0, HOUT, 2)
        for s in (-1, 1): h.krul(c+s*46, 414, 6, -.6, 1.4, s, 90, HOUT); latten(h, Polygon([(c+s*53, 402), (c+s*20, 402), (c+s*37, 414), (c+s*50, 432), (c+s*53, 440)]), 5, -.2, .7, HOUT, HOUT); bk(h, (c+s*49-3, 453, c+s*49+3, 457), 3, 0); bk(h, (c+s*49-3, 536, c+s*49+3, 546), 3, 0)
        h.sluitsteen(c, 398, 409, 7, 5, 4, HOUT, 1)
        G = Point(c, 451).buffer(43.6).intersection(box(0, 0, 999, 432)); gordijn(h, G.difference(Point(c, 370).buffer(48)).union(Polygon([(c-42, 440), (c-30, 422), (c-24, 436), (c-36, 451)])).union(Polygon([(c+42, 440), (c+30, 422), (c+24, 436), (c+36, 451)])).intersection(Point(c, 451).buffer(43.6)), 5, -8); gordijn(h, G.intersection(Point(c, 370).buffer(48)), 5, -9.5)
        # het hoofdgestel met klossen
        bk(h, (a, 357, e, 371), 1, -6); n = 8; w = (e-a)/n
        for i in range(n): bk(h, (a+i*w+3.4, 359.4, a+(i+1)*w-3.4, 363), 1.8, 0, WIT); bk(h, (a+i*w+3.4, 365.6, a+(i+1)*w-3.4, 368.6), 1.8, 0, WIT)
        for i in range(n+1): x = min(max(a+i*w, a+2.4), e-2.4); bk(h, (x-2.4, 344, x+2.4, 371.4), 3.4, 0)
    i = len(g.b.d); voor(g); g.b.d[i:] = [{'g': g.b.d[i:], 'm': [1, 0, 0, 0, 0, 1, 0, -u, 0, 0, 1, 0]}]
    V = [(e, -DW), (e, u), (a, u), (a, -DW)]
    for A, E, l in (((a, -DW), (a, u), 204), ((e, u), (e, -DW), 204), ((e, -DW), (a, -DW), 236)):     # de zijkanten boven de vleugels en de achterkant
        wandvlak(g, A, E, lambda h, l: (bk(h, (0, 344, l, 412), -.4, -6), [latten(h, (l*i/4+4, 374, l*(i+1)/4-4, 404), 5.4, .8, .8, HOUT, HOUT) for i in range(4)], [bk(h, (max(0, l*i/4-2.4), 344, min(l, l*i/4+2.4), 412), 1.8, -4) for i in range(5)]))
    wandvlak(g, (a, 0), (a, u), lambda h, l: (bk(h, (0, 411, l-6, 546), 0, -6),)); wandvlak(g, (e, u), (e, 0), lambda h, l: (bk(h, (6, 411, l, 546), 0, -6),))
    ring_h(g, V, [(17, 338), (17, 340.6), (13, 344), (9, 347), (9, 349), (4, 351), (4, 355), (0, 357)]); plaat_h(g, V, 340, 343, LOOD)
    for A, E in zijden_h(V): wandvlak(g, A, E, lambda h, l: kam(h, -16, l+16, 338.4, 5.4, 6.4, 16))
    # de attiek met krullen, pieken en de vlaggenstok
    T = [(640, -110), (640, 8), (465, 8), (465, -110)]; kap_h(g, T, [(x, u_) for x, u_ in ((T[0][0]-9, T[0][1]+9), (T[1][0]-9, T[1][1]-9), (T[2][0]+9, T[2][1]-9), (T[3][0]+9, T[3][1]+9))], 340, 312, 7, 5.4, 0, LEI, 2); plaat_h(g, [(633, -103), (633, 1), (472, 1), (472, -103)], 311, 317, LOOD); ring_h(g, [(631, -101), (631, -1), (474, -1), (474, -101)], [(4, 308), (4, 310), (1.6, 311.6), (1.6, 313)], LOOD)
    for s in (-1, 1): x = c+s*87.5; steel(g, voluut(x+s*13, 326, 8.6, s, 180 if s < 0 else 0, 1.6, 36), 1.4, .8, 10, 1.4, STAAL); piek(g, x, 10, 338, 250, 3)
    g.samen(lambda: [bloemblad(g, c+s*b, 309, l, 7, s*r, 3, 6, .4, STAAL) for s in (-1, 1) for b, l, r in ((3, 14, 14), (8, 14, 50), (13, 16, 78))]); hals(g, c, 0, [(6, 309), (4, 302), (2.4, 298), (3.6, 290), (3.6, 286), (1.8, 280), (1.6, 200), (1.1, 140), (2.2, 137), (1.6, 131), (.2, 128)], HOUT)
    F = [(c+2, 158), (c+16, 166), (c+28, 180), (c+34, 192), (c+48, 196), (c+66, 192), (c+81, 200)]; Q = [(c+2, 222), (c+18, 219), (c+28, 218), (c+42, 222), (c+58, 232), (c+70, 231), (c+82, 232)]
    for t0, t1, m in ((0, 1/3, BAK), (1/3, 2/3, WIT), (2/3, 1, LEI)):
        A = [tuple(p[k]+(q[k]-p[k])*t0 for k in (0, 1)) for p, q in zip(F, Q)]; E = [tuple(p[k]+(q[k]-p[k])*t1 for k in (0, 1)) for p, q in zip(F, Q)]
        for i in range(len(A)-1): v = 2.4*math.sin(i*1.9); g.b.d.append({'g': [[m, 0, round(-v-.4, 2), round(-v+.4, 2), [round(w, 2) for x, y in (A[i], A[i+1], E[i+1], E[i]) for w in (x, g.H-y)]]], 'm': [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0]})


def fig_1(g):
    c = C_1; X = [(170.5, 436), (669, 934.5)]; zij = [('n', 0, 29), ('b', 29, 92), ('b', 92, 155), ('n', 155, DW)]
    for s, (a, e) in zip((-1, 1), X):
        i = len(g.b.d); W = W1 if s < 0 else [(k, 2*c-q, 2*c-p) for k, p, q in W1[::-1]]; hal_1(g, W); [doeken_1(g, k, p+5, q-5) for k, (t, p, q) in zip((-1, -1) if s < 0 else (1, 1), [w for w in W if w[0] == 'b'])]
        wandvlak(g, *(((a, -DW), (a, 0)) if s < 0 else ((e, 0), (e, -DW))), lambda h, l: hal_1(h, zij, True)); wandvlak(g, (e, -DW), (a, -DW), lambda h, l: hal_1(h, [('n', 0, 28), ('b', 28, l-28), ('n', l-28, l)], True))
        V = [(e, -DW), (e, 0), (a, 0), (a, -DW)]; ring_h(g, V, [(9, 402), (9, 404.6), (6, 407), (3, 409), (3, 411), (0, 412)]); plaat_h(g, V, 402.6, 405, LOOD)
        for A, E in zijden_h(V)[(0 if s > 0 else 1):(3 if s > 0 else 4)]: wandvlak(g, A, E, lambda h, l: kam(h, -8 if s < 0 or l < 200 else 0, l+8, 402.4, 7.4, 5, 8))
        V = [(e, -DW), (e, 4), (a-4 if s < 0 else a, 4), (a-4 if s < 0 else a, -DW)] if s < 0 else [(e+4, -DW), (e+4, 4), (a, 4), (a, -DW)]; plaat_h(g, V, 546, G_1, N); plaat_h(g, [(e-7, -DW+7), (e-7, -7), (a+7, -7), (a+7, -DW+7)], 543, 545.9, HOUT)
    midden_1(g); plaat_h(g, [(676, -DW), (676, DM+6), (429, DM+6), (429, -DW)], 546, G_1+.4, N); plaat_h(g, [(663, -DW+7), (663, DM-7), (442, DM-7), (442, -DW+7)], 543, 545.8, HOUT)
    for i in range(3): lig(g, c-54+i*2, c+54-i*2, DM+30-i*8, DM+5, G_1-(i+1)*3+.1, G_1-i*3+.5, N)
    # de toonbank en het achterhuis volgens de platte grond
    lig(g, 490, 610, -128, -140, 505, 543, NOTEN); lig(g, 487, 613, -125, -143, 501, 505, HOUT); lig(g, 490, 610, -DW+12, -DW+7, 440, 543, NOTEN); [lig(g, 494, 606, -DW+18, -DW+11, y, y+2, HOUT) for y in (460, 476, 492, 508)]
    a, e, d = 328., 865., -300.; V = [(e, d), (e, -DW-.4), (a, -DW-.4), (a, d)]; plaat_h(g, V, 546, G_1, N)
    for A, E in zijden_h(V):
        if A[1] == E[1] == -DW-.4: continue
        l_ = math.dist(A, E); n = round(l_/60); R = [box(l_*(i+.5)/n-11, 462, l_*(i+.5)/n+11, 512) for i in range(n)]
        wandvlak(g, A, E, lambda h, l: (bk(h, (0, 424, l, 546), -1.4, -6, HOUT, R), [bk(h, box(l*i/(n*4)+.3, 424, l*(i+1)/(n*4)-.3, 546).difference(unary_union(R)), 0, -1.6) for i in range(n*4)], [venster_h(h, r, 2, 3, .8, 5, 2.4, 1, 2) for r in R]))
    ring_h(g, V, [(7, 417), (7, 420), (3, 423), (0, 426)]); kap_h(g, V, [(e-60, d+58), (a+60, d+58)], 418, 400, 40, 16, 5, LOOD, 2)


def fig_1a(g): plan(g, '1a', (664, 692, 984, 830), dun=2.4, h=14, vloer=2, wis=[(738, 705, 754, 735), (786, 730, 796, 742), (818, 712, 832, 732), (910, 712, 930, 730), (720, 776, 736, 792), (818, 778, 834, 792), (918, 776, 934, 792), (906, 702, 948, 742), (681, 760, 765, 805), (883, 760, 968, 805), (756, 702, 773, 726), (872.6, 702, 890, 724)], huis=[(669, 746, 980, 819), (736, 700, 950, 746), (777, 819, 871, 826)], trap=[recht(756, 728, 773, 744, 4, '>'), recht(849, 727, 866, 744, 5, '<'), recht(881, 727, 892, 744, 4, '<')], extra=[((803, 761, 847, 765), 2, 9, NOTEN), ((810, 749, 841, 753), 2, 13, NOTEN)], pot=[(771, 706), (771, 718), (876, 706), (876, 718), (919, 703), (933, 703), (945, 703), (946, 714), (946, 727), (945, 742)])


# ---- Fig. 2: het achtkante restaurant met twee hoekportalen ----
C_2 = 304.
V2 = [(429, -258), (429, -57), (378, 0), (230, 0), (179, -57), (179, -258)]


def wand_2(h, l, vakken, rand=0.):
    """De houten wand op de stenen voet: bovenlichtpanelen, ramen, en een borstwering met kruisen."""
    n = vakken; w = (l-2*rand)/n; bk(h, (0, 697, l, 700.5), .8, -5); X = [rand+i*w for i in range(n+1)]
    for y0, y1 in ((720.6, 725), (727.4, 731.4), (775.4, 780), (799, 805)): bk(h, (0, y0, l, y1), 1, -5)
    for x in [0, *X, l] if rand else X: bk(h, (max(0, x-2), 697, min(l, x+2), 805), 2, -5.4)
    for a, e in ([(0, rand), (l-rand, l)] if rand else []):               # de smalle eindvakken met sporten
        latten(h, (a+2, 700.5, e-2, 720.6), 5, -.6); [bk(h, (a+2, y, e-2, y+2.6), 0, -3) for y in range(734, 798, 7)]; bk(h, (a+2, 731, e-2, 799), -1.4, -4)
    for a, e in zip(X, X[1:]):
        p, q = a+2, e-2; bk(h, (p, 700.5, q, 720.6), 0, -4, HOUT, [(p+2.6, 703, q-2.6, 718.4)]); bk(h, (p+2.6, 703, q-2.6, 718.4), -1.6, -4); bk(h, (p+6, 706, q-6, 715.4), -.4, -2, WIT)
        venster_h(h, (p, 731.4, q, 775.4), 2, [738, 762], 0, 5, 2.2, .8); kr = box(p, 780, q, 799); bk(h, unary_union([LineString([(p, 780), (q, 799)]).buffer(1.4), LineString([(p, 799), (q, 780)]).buffer(1.4)]).intersection(kr), .4, -3); bk(h, kr, -1.6, -4, WIT); bk(h, (p, 725, q, 727.4), -.6, -4, WIT)


def portaal_2(h, l):
    """Het portaal voor een afgeschuinde hoek: deur, twee stijlen, een schilddakje en een stoep."""
    m = l/2; b = 27.; u = 36.; deur_h(h, (m-17, 726, m+17, 803), 2, -.6, 4, 2.4); bk(h, box(0, 697, l, 805).difference(box(m-17, 726, m+17, 803)), 0, -5); bk(h, (4, 700, l-4, 722), .8, -2, HOUT, [(8, 703, l-8, 719)])
    for x in (m-b, m+b): paal(h, (x, 722), (x, 804), 4.6, u, u-4.6, .8); paal(h, (x, 722), (x, 804), 4.6, 4.6, .1, .8); lig(h, x-1.8, x+1.8, u-4, 4, 722, 726.4); [dwars_h(h, x, lambda k: (paal(k, (u-3, 742), (u-13, 727), 2.4, 1.2, -1.2), bk(k, (4, 777, u-4, 779.4), 1, -1), bk(k, (4, 795, u-4, 797.4), 1, -1), [bk(k, (z, 779, z+1.6, 796), .8, -.8) for z in (9, 14, 19, 24, 29)])) for _ in (0,)]
    bk(h, (m-b-2, 721.6, m+b+2, 727), u, u-4); lig(h, m-b-3, m+b+3, u+1, 0, 718.6, 721.6)
    kap_h(h, [(m+b+4, 0), (m+b+4, u+2), (m-b-4, u+2), (m-b-4, 0)], [(m+10, 4), (m-10, 4)], 719, 702, 7, 5, 5, LEI, 1.6); [kam(h, m-b-9, m+b+9, 720, 4, -4.4, u+6.4, 1, HOUT)]
    lig(h, m-b-4, m+b+4, u+4, .2, 804, 828, N); [lig(h, m-b+4, m+b-4, u+4+(4-i)*8, u+3.8, 804+i*6+.1, 810+i*6 if i < 3 else 828, N) for i in range(4)]
    for s in (-1, 1): lig(h, m+s*(b)-3.6, m+s*(b)+3.6, u+38, u+3.9, 800+8, 828, N); h.draai(m+s*b, 808, 3.4, 'r3 o3+1 k3-3', u+34, mat=N)


def fig_2(g):
    V = V2; Z = zijden_h(V); voet_h(g, [V[5], V[4], V[3], V[2], V[1], V[0], V[5]], 805, 828, 2, 5.8, 15); plaat_h(g, V, 801, 806, HOUT); plaat_h(g, V, 690, 694, WIT)
    for A, E in Z:
        l = math.dist(A, E)
        if A[1] == E[1] == 0: wandvlak(g, A, E, lambda h, l: wand_2(h, l, 4, 15.5))
        elif l < 90: wandvlak(g, A, E, portaal_2)
        elif A[0] == E[0]: wandvlak(g, A, E, lambda h, l: wand_2(h, l, 6))
        else: wandvlak(g, A, E, lambda h, l: wand_2(h, l, 8))
    ring_h(g, V, [(15, 680), (15, 683), (12, 686), (7, 688), (7, 690), (3, 692), (3, 696), (0, 698)])
    for A, E in Z: wandvlak(g, A, E, lambda h, l: (kam(h, -6 if l < 90 else -12, l+6 if l < 90 else l+12, 680.6, 5.2, 5, 13.6), kam(h, -5, l+5, 686, 4.4, -4.6, 11.6, 1.2, HOUT)))
    top = (C_2, -129); W = kap_h(g, V, [top], 680, 632, 11, 6.4, 13, LEI, 2.4)
    for x, u in W: hoekrib(g, (x, u, 679.4), (*top, 631), 1.1)
    romp(g, C_2, 6, [(3, 624), (3.4, 627), (8, 633), (9, 636)], LOOD, 0, -129); hals(g, C_2, -129, [(3, 627), (4.6, 622), (2.4, 618), (4.8, 612), (2.2, 608), (1.6, 602), (.2, 590)], STAAL)
    # het lage achterhuis met de trap
    a, e, d = 215., 396., -340.; V = [(e, d), (e, -258.4), (a, -258.4), (a, d)]; voet_h(g, [V[2], V[3], V[0], V[1]], 805, 828, 2, 5.8, 15)
    for A, E in zijden_h(V):
        if A[1] == E[1] == -258.4: continue
        wandvlak(g, A, E, lambda h, l: vakwand(h, [2.5+(l-5)*i/(6 if l > 100 else 3) for i in range(7 if l > 100 else 4)], [712, 734, 776, 802], 0, 5, 5, kruis={(0, 0): 'x', ((5 if l > 100 else 2), 0): 'x', (0, 2): 'x', ((5 if l > 100 else 2), 2): 'x'}))
    ring_h(g, V, [(8, 705), (8, 707), (4, 709), (0, 712)]); kap_h(g, V, [(e-46, d+46), (e-46, -262), (a+46, -262), (a+46, d+46)], 706, 688, 11, 6.4, 7, LEI, 2); plaat_h(g, [(e-46, d+46), (e-46, -259), (a+46, -259), (a+46, d+46)], 687, 690, LOOD)


def hoek_2(s):
    """De hoek met het portaal op de plattegrond: het schuine muurtje, de treden en de ronde stoepbanden."""
    x = lambda v: 553.5+s*(v-553.5); P = lambda *q: [(x(a), b) for a, b in q]
    return [(P((501, 748), (505, 748), (511, 756), (503, 764), (500, 761), (505, 756)), 0, 14, LEI), (P((526, 777), (526, 772), (521, 767), (513, 775), (516, 778), (521, 773)), 0, 14, LEI), (P((497, 764), (500, 761), (503, 764), (500, 768)), 0, 14, LEI), (P((509, 777), (513, 773), (516, 776), (512, 780)), 0, 14, LEI),
        *[(P((506.4+i*2.6-5, 761.6-i*2.6+5), (508.4+i*2.6-5, 759.6-i*2.6+5), (518.4+i*2.6-5, 769.6-i*2.6+5), (516.4+i*2.6-5, 771.6-i*2.6+5)), 0, 2.4+i*1.2, N) for i in range(4)], (LineString(P((498, 764.4), (512.6, 779.6))).buffer(4.6), 0, 1.6, N), (P((511.4, 756.4), (521, 766.6), (519.6, 768), (510, 757.8)), 0, 3, HOUT), (P((505.2, 751.4), (523.4, 751.4), (523.4, 771.4), (521.2, 766.8), (511.2, 756.2)), 0, 1.7, HOUT)]


HOEK_2 = hoek_2(1)+hoek_2(-1)+[((525.9, 771.6, 581.1, 777), 0, 14, LEI)]


def fig_2a(g): plan(g, '2a', (492, 620, 614, 790), dun=2.4, fijn=1, h=14, vloer=2, wis=[(527, 652, 541, 670), (566, 646, 584, 655), (560.6, 657.6, 586, 669), (506, 680, 521, 752), (584, 680, 598, 752), (521, 684, 583, 752), (524, 758, 582, 768), (490, 755, 523, 790), (583, 755, 616, 790)], huis=[(505, 674, 600, 752), (520, 750, 586, 772), (517, 642, 590, 672)], stoep=[recht(545, 626, 561, 640, 4, 'v')], extra=[((506, y, 519, y+9), 2, 8, HOUT) for y in (683, 703, 722, 741)]+[((586, y, 599, y+9), 2, 8, HOUT) for y in (683, 703, 722, 741)]+[((x, 760, x+10, 769), 2, 8, HOUT) for x in (529, 548, 567)]+[(Point(553, 728).buffer(r, 12).union(box(553-r, 684, 553+r, 728)).difference(Point(553, 728).buffer(r-1.2, 12).union(box(553-r+1.2, 683, 553+r-1.2, 728))), 2, z, NOTEN) for r, z in ((22.5, 9), (14, 9), (7, 9))]+HOEK_2+[((562+i*4, 657.6, 565.6+i*4, 669), 2, 3+i*1.6, HOUT) for i in range(6)])


# ---- Fig. 3: het restaurant met het halfronde terras ----
C_3 = 554.; X3 = [336, 371, 405, 440, 486, 531, 577, 622, 668, 703, 737, 772]
V3 = [(772, -214), (772, 0), (336, 0), (336, -214)]


def vak_3(h, p, q, soort):
    """Een vak van de wand: `s` luiken met een ruitvormig hart onder een kruis, `w` een raam onder een kruis, `g` helemaal glas."""
    m = (p+q)/2; w = q-p
    if soort in 'sw':
        lamellen(h, (p, 1030, q, 1069), 3.6, -1); K = box(p, 1030, q, 1069); bk(h, unary_union([LineString([(p, 1030), (q, 1069)]).buffer(1.5), LineString([(p, 1069), (q, 1030)]).buffer(1.5)]).intersection(K), .6, -1.6); h.knop(m, 1049.5, 3, 'o1+1 r.8', .5, HOUT)
    else:
        O = Polygon([(p+2, 1066), (p+2, 1040), (p+4, 1034), (p+10, 1032), (q-10, 1032), (q-4, 1034), (q-2, 1040), (q-2, 1066)]); bk(h, (p, 1029, q, 1069), 0, -5, HOUT, [O]); bk(h, O, -2.6, -3.4, GLAS); bk(h, (m-1, 1032, m+1, 1066), -1, -4)
    if soort == 's':
        for a, e in ((p, m-3), (m+3, q)): lamellen(h, (a, 1074, e, 1131), 3.4, -.6)
        bk(h, (m-3, 1074, m+3, 1131), .6, -3); bk(h, [(m, 1094), (m+5.4, 1103), (m, 1112), (m-5.4, 1103)], 1.8, 0, WIT); bk(h, [(m, 1091), (m+7.6, 1103), (m, 1115), (m-7.6, 1103)], 1.2, -1)
        for y in (1078, 1128): h.knop(m, y, 2, 'o.8+.8 k1+.4', .6, HOUT)
    else: venster_h(h, (p, 1073, q, 1131), 2, [1088] if soort == 'g' else 1, 0, 5, 2.4, 1)
    bk(h, (p, 1135, q, 1147), -.4, -4); bk(h, (p+3, 1137.4, q-3, 1144.6), .4, -1)


def wand_3(h, X, code):
    l = X[-1]; a = X[0]
    for y0, y1, u in ((1025, 1030, 1.4), (1069, 1073.4, 1), (1131, 1135, 1.2), (1147, 1151, 1.6)): bk(h, (a, y0, l, y1), u, -5)
    for x in X:
        p, q = max(a, x-2.6), min(l, x+2.6); bk(h, (p, 1001, q, 1150), 2, -5.4); [bk(h, (max(a, x-3.8), y-2, min(l, x+3.8), y+2), 3, 0) for y in (1028, 1071, 1133)]
        i = len(h.b.d); dwars_h(h, min(max(x, a+2.6), l-2.6), lambda k: bk(k, pad('0,1001 17,1001 17,1004 B11,1006,9,1012,6,1016 B4,1020,2,1021,0,1026'), 2, -2)); bk(h, (max(a, x-1.6), 996, min(l, x+1.6), 1004), 19.6, 14)
    for p, q, s in zip(X, X[1:], code):
        vak_3(h, p+2.6, q-2.6, s); m = (p+q)/2; bk(h, (p+2.6, 1001, q-2.6, 1025), -2, -5, NOTEN)
        for a_, e_ in ((p+5, m-2.6), (m+2.6, q-5)): bk(h, box(a_, 1015, e_, 1023).buffer(-1).buffer(1), -.6, -2.6, WIT)


def antefix_3(h, x, y, u):
    h.samen(lambda: [bloemblad(h, x, y, 11 if not i else 9, 4, i*30, 2, u, .4, STAAL) for i in range(-2, 3)]); h.knop(x, y-2, 2.6, 'o1+1 k1.2+.6', u+.6, STAAL)


def fig_3(g):
    V = V3; plaat_h(g, [(778, -214), (778, 6), (330, 6), (330, -214)], 1151, 1162, N); plaat_h(g, [(766, -208), (766, -6), (342, -6), (342, -208)], 1148, 1150.8, HOUT); plaat_h(g, [(766, -208), (766, -6), (342, -6), (342, -208)], 1002, 1005, WIT)
    wand_3(g, X3, 'swsgggggsws'); Y = [214*i/5 for i in range(6)]; wandvlak(g, (336, -214), (336, 0), lambda h, l: wand_3(h, Y, 'swsws')); wandvlak(g, (772, 0), (772, -214), lambda h, l: wand_3(h, Y, 'swsws'))
    wandvlak(g, (772, -214), (336, -214), lambda h, l: wand_3(h, [0, 44, 88, l-88, l-44, l], 'sw.ws'.replace('.', 's')))
    ring_h(g, V, [(20, 988), (22, 991), (22, 994), (17, 997), (15, 1000), (15, 1001.6)]); plaat_h(g, [(788, -230), (788, 16), (320, 16), (320, -230)], 996, 1001, HOUT)
    kap_h(g, V, [(668, -107), (440, -107)], 990, 925, 12, 6.2, 19, LEI, 2.6)
    for x, u in ((791, -233), (791, 19), (317, 19), (317, -233)): hoekrib(g, (x, u, 989), (668 if x > C_3 else 440, -107, 924.4), 1.2)
    for A, E in zijden_h(V): wandvlak(g, A, E, lambda h, l: [antefix_3(h, x, 988, 20) for x in ([q-336 for q in X3] if l > 400 else Y)])
    bk(g, (440, 922, 668, 926), -104, -110, LOOD); kam(g, 440, 668, 923, 6, 6, -106.3); [piek(g, x, -107, 925, 886, 3.6, armen=False) for x in (440, 668)]
    for x, u in ((317, 19), (791, 19), (317, -233), (791, -233)): hals(g, x, u, [(3, 996), (3, 990), (4.4, 986), (4.6, 980), (2, 975), (2.6, 972), (.3, 966)], STAAL)
    # de schoorsteenen: drie ronde pijpen op een gemetselde voet
    lig(g, 527, 581, -94, -120, 912, 960, BAK); [lig(g, 554-w, 554+w, -107+w-14, -107-w+14, y0, y1, N) for w, y0, y1 in ((31, 908, 912.4), (28.4, 915, 917))]
    for x in (534, 554, 574): lig(g, x-6, x+6, -101, -113, 898, 908, N); hals(g, x, -107, [(5, 898), (5, 896), (4, 894), (4, 873), (5.6, 871), (5.6, 868), (4, 866), (4.6, 862), (6.8, 860), (6.8, 857)], BAK)
    # het achterhuis met de keuken
    a, e, d = 425., 683., -450.; V = [(e, d), (e, -214.4), (a, -214.4), (a, d)]; plaat_h(g, [(e+5, d-5), (e+5, -214.4), (a-5, -214.4), (a-5, d-5)], 1151, 1162, N)
    for A, E in zijden_h(V):
        if A[1] == E[1] == -214.4: continue
        l_ = math.dist(A, E); wandvlak(g, A, E, lambda h, l: wand_3(h, [l*i/6 for i in range(7)], 'swssws'))
    ring_h(g, V, [(20, 988), (22, 991), (22, 994), (17, 997), (15, 1000), (15, 1001.6)]); y_ = 925; dz = 129+19
    for s in (-1, 1): x = C_3+s*dz; dakschild(g, [(x, d-19, 990), (C_3, d+110, y_+.6), (C_3, -107, y_+.6), (x, -214-19+(0), 990)], 12, 6.2, LEI, 'recht', 2.6, buiten=(s, 0))
    dakschild(g, [(C_3-dz, d-19, 990), (C_3+dz, d-19, 990), (C_3, d+110, y_+.6)], 12, 6.2, LEI, 'recht', 2.6, buiten=(0, -1)); bk(g, (C_3-2, 922.6, C_3+2, 926), -110, d+110, LOOD); [hoekrib(g, (C_3+s*dz, d-19, 989), (C_3, d+110, 925), 1.2) for s in (-1, 1)]
    # het halfronde terras met drie stoepjes
    P = [(C_3+116*math.cos(t), 6+110*math.sin(t)) for t in (math.pi*i/28 for i in range(29))]; plaat_h(g, P, 1151.4, 1162, N); plaat_h(g, [(C_3+(x-C_3)*1.02, 6+(u-6)*1.02) for x, u in P], 1150.4, 1153, N)
    for t in (45, 90, 135):
        r = math.radians(t); x, u = C_3+116*math.cos(r), 6+110*math.sin(r); keer_h(g, 90-t, (0, 0), (x, u), lambda h: [lig(h, -17, 17, (3-i)*6, -8, 1152+i*3.4+.2, 1155.4+i*3.4 if i < 2 else 1162, N) for i in range(3)])


def fig_3a(g): plan(g, '3a', (808, 910, 1000, 1168), dun=2.4, h=14, vloer=2, wis=[(898, 950, 916, 968), (896, 1060, 914, 1074), (898, 1120, 912, 1136)], huis=[(817, 1022, 991, 1105), (856, 928, 952, 1022), (953, 980, 980, 1021)], trap=[recht(878, 994, 929, 1003, 14, '>'), recht(878, 1008, 929, 1018, 14, '<')], stoep=[recht(956, 934, 973, 976, 13, 'v')], extra=[((879, 1038, 928, 1050), 2, 10, NOTEN), ([(857, 1109.4), *[(904.6-47*math.cos(t), 1109.4+47*math.sin(t)) for t in (math.pi*i/20 for i in range(1, 20))], (952, 1109.4)], 0, 1.8, N), ((895, 1157, 916, 1163), 0, 1, N), ([(864, 1136), (860, 1141), (874, 1154), (878, 1149)], 0, 1, N), ([(945, 1136), (949, 1141), (935, 1154), (931, 1149)], 0, 1, N), ((893, 915, 917, 923), 0, 1, N)])


def fig_3b(g): plan(g, '3b', (106, 880, 304, 1160), dun=3., h=14, vloer=2, wis=[(200, 950, 216, 964), (200, 1030, 214, 1046), (200, 1070, 216, 1084), (180, 992, 230, 1001.4), (180, 1006, 230, 1015), (257.4, 929, 271, 992)], huis=[(116, 1020, 295, 1105), (157, 928, 254, 1016), (257, 990, 274, 1015)], trap=[recht(180, 992, 229, 1001, 13, '>'), recht(180, 1006, 229, 1015, 13, '<')], stoep=[recht(258, 931, 271, 991, 16, 'v')], extra=[((187, 976, 224, 985), 2, 8, NOTEN), ([(158, 1108), *[(205-48*math.cos(t), 1108+47.6*math.sin(t)) for t in (math.pi*i/20 for i in range(1, 20))], (253, 1108)], 0, 1.8, N)])


# ---- Fig. 4: de lange zaal met twee portalen ----
C_4 = 555.; D_4 = -359.
V4 = [(905, D_4), (905, 0), (205, 0), (205, D_4)]


def paneel_4(h, v, u, d=1.4):
    x0, y0, x1, y1 = v; bk(h, v, u, u-3); bk(h, (x0+3, y0+3, x1-3, y1-3), u+d, u-1) if x1-x0 > 9 and y1-y0 > 9 else None


def gestel_4(h, x0, x1, X, u=0.):
    """Het hoofdgestel: architraaf, een fries met langwerpige panelen en medaillons, en klossen boven de stijlen X."""
    bk(h, (x0, 1268, x1, 1299), u, u-6); [bk(h, (x0, a, x1, e), u+k, u-1) for a, e, k in ((1285.6, 1288.6, 1.8), (1290.6, 1293, 1), (1296, 1299.6, 2.4))]
    for x in X: bk(h, (max(x0, x-5), 1270, min(x1, x+5), 1286), u+3, u-1); [bk(h, (max(x0, x-5)+i*3.4+.6, 1272, max(x0, x-5)+i*3.4+2.4, 1284), u+4, u) for i in range(3) if max(x0, x-5)+i*3.4+2.4 < min(x1, x+5)]
    for a, e in zip(X, X[1:]):
        m = (a+e)/2; p, q = a+7, e-7
        if q-p < 14: continue
        if q-p > 50: [bk(h, v, u+1.6, u-1, WIT) for v in ((p, 1273, m-8, 1283), (m+8, 1273, q, 1283))]; h.knop(m, 1278, 6.4, 'o1.4+1.4 r1 h1.4-1.2 r1 k1.6+1', u, HOUT)
        else: bk(h, (p, 1273, q, 1283), u+1.6, u-1, WIT)


def wand_4(h, X, code, u=0.):
    """De wand onder het hoofdgestel: g vier-ruits venster boven een geribde borstwering, p een smal paneel met een rozet, . leeg."""
    a, e = X[0], X[-1]; [bk(h, (a, y0, e, y1), u+k, u-6) for y0, y1, k in ((1419, 1424.6, 2), (1447, 1452, 2.4), (1452, 1476, 4))]; bk(h, (a, 1456, e, 1459), u+6, u)
    for x in X: bk(h, (max(a, x-7), 1299.6, min(e, x+7), 1452), u+2, u-6); [bk(h, (max(a, x-7)+i*3.6+1, 1308, min(e, max(a, x-7)+i*3.6+3), 1414), u+3, u) for i in range(4) if max(a, x-7)+i*3.6+3 < min(e, x+7)]; bk(h, (max(a, x-8), 1299.6, min(e, x+8), 1305), u+3.6, u); bk(h, (max(a, x-8), 1414, min(e, x+8), 1424), u+3.4, u)
    for p, q, s in zip(X, X[1:], code):
        p, q = p+7, q-7; m = (p+q)/2
        if q <= p: continue
        if s == 'g': venster_h(h, (p, 1299.6, q, 1419), [p+(q-p)*.27, p+(q-p)*.73], [1324], u, 6, 4, 1.4); bk(h, (p, 1321, q, 1326), u+1, u-5); lamellen(h, (p, 1424.6, q, 1447), 3.8, u+.4)
        elif s == 'p': bk(h, (p, 1299.6, q, 1419), u-2, u-6); r = min(9, (q-p)/2-1); rozet_h(h, m, 1312, r, u-1.6); paneel_4(h, (p+1.4, 1327, q-1.4, 1416), u-.6); paneel_4(h, (p+1.4, 1427, q-1.4, 1445), u-.6); bk(h, (p, 1322, q, 1325), u, u-3)


def portaal_4(g, c):
    """Een portaal: hoekpijlers, een dubbele deur onder een boog, een spiegel erboven, en een laag tentdak."""
    b, D = 63., 81.; V = [(c+b, 0), (c+b, D), (c-b, D), (c-b, 0)]; plaat_h(g, [(c+b+5, 0), (c+b+5, D+5), (c-b-5, D+5), (c-b-5, 0)], 1452, 1476.4, N)
    def voor(h):
        gestel_4(h, c-b, c+b, [c-b+5, c-b+25, c+b-25, c+b-5]); O = poort(c-24.6, c+24.6, 1458, 1361.6); bk(h, box(c-b, 1299, c+b, 1458), 0, -7, HOUT, [O])
        for s in (-1, 1):
            for x, w in ((c+s*56, 6.4), (c+s*41.5, 4.4)): bk(h, (x-w, 1299, x+w, 1452), 3, -1); [bk(h, (x-w+k*2.8+.9, 1330, x-w+k*2.8+2.4, 1412), 4, 1) for k in range(int(w*2/2.8))]; bk(h, (x-w-1, 1418, x+w+1, 1425), 4.6, 0); bk(h, (x-w-1, 1440, x+w+1, 1458), 4.6, 0); bk(h, (x-w-.6, 1299, x+w+.6, 1305), 4.4, 0)
            acanthus(h, c+s*41.5, 1322, 1350, 9.6, 3, 4, HOUT); h.knop(c+s*41.5, 1355, 4, 'o1.2+1.4 k2.4+1', 3, HOUT)
        bk(h, (c-36, 1301, c+36, 1323), 1, -2, HOUT); bk(h, (c-33, 1306, c+33, 1318), 2.4, 0, WIT); [bk(h, (c-36.6, y0, c+36.6, y1), 3.4, -1) for y0, y1 in ((1301, 1303.6), (1321, 1325))]
        h.lijst([(c-24.6, 1452), *cirkelboog(c, 1361.6, 24.6), (c+24.6, 1452)], 'r2+1.4 o3+1.4 r2 h2-2.4', 0, 0, HOUT, 2); h.sluitsteen(c, 1330, 1339, 7, 5, 5, HOUT, 1)
        bk(h, O.intersection(box(0, 0, 9999, 1364)), -1.6, -6, HOUT, [Point(c, 1361.6).buffer(20).intersection(box(0, 0, 9999, 1359))]); bk(h, Point(c, 1361.6).buffer(21).intersection(box(0, 0, 9999, 1360)), -4, -5, GLAS); bk(h, (c-24.6, 1360, c+24.6, 1366), 0, -6); h.knop(c, 1360, 3, 'o1+1.2 k1.4+.6', .2, HOUT); deur_h(h, (c-24.6, 1363, c+24.6, 1458), 2, -1.6, 5, 2.6, .58)
    i = len(g.b.d); voor(g); g.b.d[i:] = [{'g': g.b.d[i:], 'm': [1, 0, 0, 0, 0, 1, 0, -D, 0, 0, 1, 0]}]
    for A, E in (((c-b, 0), (c-b, D)), ((c+b, D), (c+b, 0))): wandvlak(g, A, E, lambda h, l: (gestel_4(h, 0, l-.2, [5, l-5]), wand_4(h, [0, 7, l-7, l-.1], '.p.')))
    ring_h(g, V, [(9, 1260), (9, 1262.6), (6, 1265), (3, 1267), (3, 1269), (0, 1270)]); kap_h(g, V, [(c, 24)], 1261, 1244, 11, 6, 7, LEI, 2); [hoekrib(g, (c+s*(b+7), D+7, 1260.4), (c, 24, 1243.4), 1) for s in (-1, 1)]
    for i in range(3): lig(g, c-34, c+34, D+5+(3-i)*8, D+4.8, 1458+i*6+.2, 1464+i*6 if i < 2 else 1476.4, N)


def fig_4(g):
    c = C_4; V = V4; X = [205, 236, 366, 386, 468, 555, 642, 724, 744, 874, 905]; W = 'p.pggggp.p'
    W = [(p, q, s) for p, q, s in zip(X, X[1:], W)]; gestel_4(g, 205, 905, [210, 231, 366, 386, 468, 555, 642, 724, 744, 879, 900]); wand_4(g, X, 'p.pggggp.p'); [bk(g, (p, 1299, q, 1452), -.4, -6) for p, q, s in W if s == '.']
    plaat_h(g, [(911, D_4-6), (911, 6), (199, 6), (199, D_4-6)], 1458, 1476.2, N); I = [(898, D_4+7), (898, -7), (212, -7), (212, D_4+7)]; plaat_h(g, I, 1453, 1457.8, HOUT); plaat_h(g, I, 1268, 1271, WIT)
    n = 5; wandvlak(g, (905, D_4), (205, D_4), lambda h, l: (gestel_4(h, 0, l, [5, *[l*i/8 for i in range(1, 8)], l-5]), wand_4(h, [0, *[l*i/8 for i in range(1, 8)], l], 'gggggggg')))
    for A, E in (((205, D_4), (205, 0)), ((905, 0), (905, D_4))): wandvlak(g, A, E, lambda h, l: (gestel_4(h, 0, l, [5, l*.23, l*.5, l*.77, l-5]), wand_4(h, [0, l*.23, l*.77, l], 'p.p'), bk(h, (l*.23, 1299, l*.77, 1452), -.4, -6)))
    ring_h(g, V, [(11, 1260), (11, 1263), (8, 1265.4), (4, 1267), (4, 1269), (0, 1270)])
    for s, u0 in ((1, 12), (-1, D_4-12)): dakschild(g, [(210, u0, 1261.4), (900, u0, 1261.4), (900, D_4/2, 1223), (210, D_4/2, 1223)], 13, 6.2, LEI, 'recht', 2.6, buiten=(0, s))
    bk(g, (210, 1219.6, 900, 1224), D_4/2+3, D_4/2-3, LOOD); m = D_4/2
    for x in (205, 905):                                                 # de topgevels, die boven het dak uitsteken
        dwars_h(g, x, lambda h: (bk(h, [(8, 1271), (8, 1259), (m, 1219), (D_4-8, 1259), (D_4-8, 1271)], 4, -4), bk(h, [(13, 1259), (13, 1255.6), (m, 1214.6), (D_4-13, 1255.6), (D_4-13, 1259), (m, 1219.4)], 6, -6)))
        for u in (m,): lig(g, x-7, x+7, u+7, u-7, 1212, 1222, N); hals(g, x, u, [(6, 1212), (4, 1209), (7.4, 1206.6), (3, 1204), (1.6, 1200), (.2, 1194)], N)
    portaal_4(g, 293); portaal_4(g, 817)
    # het lage zijvertrek links en de halfronde nis rechts
    a, u0, u1 = 110., -75., -272.; V = [(205, u1), (205, u0), (a, u0), (a, u1)]; plaat_h(g, [(205, u1-5), (205, u0+5), (a-5, u0+5), (a-5, u1-5)], 1456, 1476.3, N)
    for A, E in zijden_h(V)[1:]:
        if A[0] == E[0] == 205: continue
        n = 3 if A[0] == E[0] else 2; wandvlak(g, A, E, lambda h, l: wand_4(h, [l*i/n for i in range(n+1)], 'g'*n) if n == 3 else wand_4(h, [0, l], 'g'))
    wandvlak(g, (205, u1), (a, u1), lambda h, l: wand_4(h, [0, l], 'g'))
    ring_h(g, [(203, u1), (203, u0), (a, u0), (a, u1)], [(11, 1290), (11, 1293), (7, 1296), (3, 1298), (3, 1303), (0, 1305)]); kap_h(g, V, [(204, (u0+u1)/2+40), (204, (u0+u1)/2-40)], 1291, 1267, 13, 6.2, 9, LEI, 2.4)
    R, cu = 97., (u0+u1)/2; P = [(905+R*math.cos(t), cu+R*math.sin(t)) for t in (math.pi*(.5-i/7) for i in range(8))]; plaat_h(g, [(905+(x-905)*1.05, cu+(u-cu)*1.05) for x, u in P], 1456, 1476.3, N)
    for i, (A, E) in enumerate(zip(P, P[1:])): wandvlak(g, A, E, lambda h, l: wand_4(h, [0, l], 'g')); dakschild(g, [(905+(A[0]-905)*1.11, cu+(A[1]-cu)*1.11, 1291), (905+(E[0]-905)*1.11, cu+(E[1]-cu)*1.11, 1291), (905.4, cu, 1267)], 13, 6.2, LEI, 'recht', 2.4, buiten=((A[0]+E[0])/2-905, (A[1]+E[1])/2-cu))
    g.zet(HOUT, 5, [round(w, 2) for x, u in P[::-1] for w in (x, -u)], 0, [round(w, 2) for e in [(v, g.H-y) for v, y in ((11, 1290), (11, 1293), (7, 1296), (3, 1298), (3, 1303), (0, 1305))[::-1]]+[(-6, g.H-1290), (-6, g.H-1305)] for w in e])


def fig_4a(g): plan(g, '4a', (742, 574, 904, 666), dun=2.2, fijn=1, h=14, vloer=2, wis=[(774, 608, 786, 622), (858, 608, 872, 622), (884, 606, 894, 622)], huis=[(765, 585, 882, 643), (750, 599, 766, 632), (771, 643, 791, 658), (856, 643, 877, 658)])


@blad(B_197, 'Bierhallen en restaurants', (-26, 16), 1598)
def _(b, H):
    g = Gevel(b, H, B_197)
    for f in (fig_1, fig_1a, fig_2, fig_2a, fig_3, fig_3a, fig_3b, fig_4, fig_4a): f(g)
