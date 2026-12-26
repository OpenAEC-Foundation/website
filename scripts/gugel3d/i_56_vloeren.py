"""Gugel, plaat II.1: vloerverdelingen. Mozaïek, marmer en parket, van boven gezien; het model legt de vloer plat."""
from i_55_ijzeren_kolommen import *
from shapely.affinity import rotate, scale, translate

B_56 = '090L'
MARMER, ZWARTMARMER, ROODMARMER, GROENMARMER, GEELMARMER, GRIJSMARMER, NOTEN, AHORN = range(25, 33)
W_, Z_, R_, G_, O_, Y_ = MARMER, ZWARTMARMER, ROODMARMER, GROENMARMER, GEELMARMER, GRIJSMARMER
DIK, VOEG = 2.4, .13                                                                     # dikte van een plaat, halve voegbreedte


# ---- Gereedschap: vloeren ----
def leg(g, p, mat, t=0., d=DIK, voeg=VOEG):
    """Leg één steen met de bovenkant op hoogte t; rondom blijft een halve voeg vrij."""
    p = p.buffer(-voeg-.07, join_style=2, mitre_limit=5).buffer(.07, join_style=2, mitre_limit=5) if voeg else p      # heen en terug: haardunne reststrookjes vallen weg
    for q in delen(p):
        if q.area > .15 and not q.buffer(-.05).is_empty: plaatje(g, q.simplify(.008), d, t-d/2, mat)


def bed(g, p, u=-DIK, d=3.5, mat=MORTEL):
    """De specie of de ondervloer onder de stenen."""
    plaatje(g, p, d, u-d/2, mat)


def inleg(g, grond, mat, stukken, t=0., voeg=VOEG):
    """Een vloer van passende stukken: wat later in de lijst staat ligt boven op wat ervoor staat, de grond vult de rest.
    Een stuk is (vorm of lijst vormen, materiaal); mat None laat een opening."""
    klaar = Polygon()
    for q, m in stukken[::-1]:
        q = [w for v in (q if isinstance(q, (list, tuple)) else [q]) for w in delen(v.intersection(grond)) if w.area > .1]
        rest = [w for v in q for w in delen(v.difference(klaar)) if w.area > .1] if not klaar.is_empty else q
        if m is not None:
            for w in rest: leg(g, w, m, t, voeg=voeg)
        klaar = unary_union([klaar, *(w.buffer(.004, join_style=2) for w in q)])
    if mat is not None: leg(g, grond.difference(klaar), mat, t, voeg=voeg)


def rand(p, a, b): return p.buffer(-a, join_style=2).difference(p.buffer(-b, join_style=2))


def kader(x0, y0, x1, y1, b):
    """De vier stroken van een lijst, in verstek."""
    return [Polygon(q) for q in ([(x0, y0), (x1, y0), (x1-b, y0+b), (x0+b, y0+b)], [(x1, y0), (x1, y1), (x1-b, y1-b), (x1-b, y0+b)], [(x1, y1), (x0, y1), (x0+b, y1-b), (x1-b, y1-b)], [(x0, y1), (x0, y0), (x0+b, y0+b), (x0+b, y1-b)])]


def ruit_(cx, cy, a, b=None): b = b or a; return Polygon([(cx-a, cy), (cx, cy-b), (cx+a, cy), (cx, cy+b)])


def veelhoek(cx, cy, r, n, a0=90): return Polygon([(cx+r*math.cos(math.radians(a0+360*i/n)), cy-r*math.sin(math.radians(a0+360*i/n))) for i in range(n)])


def cirkel(cx, cy, r): return Point(cx, cy).buffer(r, 24 if r > 20 else 14)


def ring_56(cx, cy, r0, r1): return cirkel(cx, cy, r1).difference(cirkel(cx, cy, r0))


def ruitjes(x0, y0, x1, y1, nx, ny):
    dx, dy = (x1-x0)/nx, (y1-y0)/ny; return [[box(x0+i*dx, y0+j*dy, x0+(i+1)*dx, y0+(j+1)*dy) for i in range(nx)] for j in range(ny)]


def blokjes(g, lijnen, b=1.75, stap=2.35, mat=W_, t=.35):
    """Mozaïekblokjes langs lijnen; op een hoek ligt altijd een blokje."""
    gehad = set()
    for l in lijnen:
        P = list(l.coords)
        for (ax, ay), (bx, by) in zip(P, P[1:]):
            L = math.hypot(bx-ax, by-ay)
            if L < .3: continue
            n = max(1, round(L/stap)); ux, uy = (bx-ax)/L*b/2, (by-ay)/L*b/2
            for i in range(n+1):
                x, y = ax+(bx-ax)*i/n, ay+(by-ay)*i/n; k = (round(x*1.2), round(y*1.2))
                if k in gehad: continue
                gehad.add(k); g.zet(mat, 0, -t, .3, [round(v, 2) for q in ((x-ux+uy, y-uy-ux), (x+ux+uy, y+uy-ux), (x+ux-uy, y+uy+ux), (x-ux-uy, y-uy+ux)) for v in (q[0], g.H-q[1])])


def muur_56(g, p, h=15, mat=N):
    """Een afgesneden muur op de vloer."""
    plaatje(g, p, h+DIK+3.5, (h-DIK-3.5)/2, mat)


def zuil_56(g, x, y, r, plint, voet, h=20, mat=N):
    """Een afgesneden kolom met een ronde voet op een vierkante plint."""
    if plint: g.vlak(box(x-plint, y-plint, x+plint, y+plint), 2.6, 0, mat); u = 2.6
    else: u = 0
    P = [(r+.7, 0), (r+.7, 1), (r, 1.7), (r, h)] if not voet else [(voet-.3, u), (voet, u+.5), (voet, u+1.3), (voet-.5, u+1.9), (r+1.4, u+2.4), (r+1, u+3), (r+1.5, u+3.4), (r+1.5, u+3.9), (r+.5, u+4.4), (r, u+5.4), (r, h)]
    g.zet(mat, 7, round(x, 2), round(g.H-y, 2), [round(v, 2) for a, b in [(0, h), *P[::-1], (0, u)] for v in (a, -b)])


def kubussen(vak, cx, cy, dx, a, b):
    """Het patroon van dobbelstenen: staande ruiten (half a breed, half b hoog) en twee soorten scheve ruiten; dx is de afstand van de kolommen."""
    x0, y0, x1, y1 = vak.bounds; S, L, M = [], [], []
    for i in range(math.floor((x0-cx)/dx)-1, math.ceil((x1-cx)/dx)+2):
        for j in range(math.floor((y0-cy)/b/2)-2, math.ceil((y1-cy)/b/2)+2):
            x, y = cx+i*dx, cy+j*2*b+(b if i % 2 else 0); w = dx-a
            S.append(ruit_(x, y, a, b)); L.append(Polygon([(x+a, y), (x+a+w, y), (x+w, y+b), (x, y+b)])); M.append(Polygon([(x+a, y), (x+a+w, y), (x+w, y-b), (x, y-b)]))
    return S, L, M


def sluit(p, vak): return [q for v in p for q in delen(v.intersection(vak)) if q.area > .1]


def fig_1(g):
    """Gang van de opera te Parijs, mozaïek."""
    X, Y = (78, 105.7, 188, 215.7), (143.5, 170.2, 253.2, 280.5, 361.8, 388.5); S = []
    for y0, y1 in zip(Y[::2], Y[1::2]):
        for x0, x1 in ((X[0], X[1]), (X[2], X[3])):
            cx, cy = (x0+x1)/2, (y0+y1)/2; k = box(cx-9.2, cy-9.2, cx+9.2, cy+9.2); S += [(box(x0, y0, x1, y1), W_), (k, Z_), (k.buffer(-2, join_style=2), O_), (cirkel(cx, cy, 3.6), R_)]
        S += [([box(X[1], y0, 146.8, y1), box(146.8, y0, X[2], y1)], Y_)]
    for y0, y1 in ((Y[1], Y[2]), (Y[3], Y[4])):
        for x0, x1 in ((X[0], X[1]), (X[2], X[3])):
            k = box(x0+4.7, y0+3.7, x1-4.7, y1-4.6); S += [(box(x0, y0, x1, y1), W_), (k, Z_)]; a, b, c, d = k.buffer(-2.2, join_style=2).bounds
            for j, r in enumerate(ruitjes(a, b, c, d, 2, 10)): S += [(q, (R_, O_)[(i+j) % 2]) for i, q in enumerate(r)]
        cx, cy, h = 146.85, (y0+y1)/2, 41.15; S.append((box(X[1], y0, X[2], y1), W_))
        for sx in (-1, 1):
            for sy in (-1, 1):
                f = lambda P: Polygon([(cx+sx*x, cy+sy*y) for x, y in P]); hoek = f([(37.8, 37.8), (10.4, 37.8), (37.8, 10.4)]); r = cirkel(cx+sx*29.6, cy+sy*29.6, 6.5); S += [(hoek, Z_), (hoek.buffer(-1.1, join_style=2), O_), (r.buffer(1.1), Z_), (r, R_)]
        S += [([f_ for f_ in kader_ruit(cx, cy, h, 3.2)], W_)]
        for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
            x, y = cx+dx*h/2, cy+dy*h/2; S += [(ruit_(x, y, h/2), W_), (ruit_(x, y, 15.8), G_), (box(x-7.7, y-7.7, x+7.7, y+7.7), O_)]
    v = box(X[0], Y[0], X[3], Y[-1]); bed(g, v); inleg(g, v, None, S)


def kader_ruit(cx, cy, h, b): return [rotate(q, 45, (cx, cy)) for q in kader(cx-h/2**.5, cy-h/2**.5, cx+h/2**.5, cy+h/2**.5, b/2**.5)]


# ---- 2: Palladio, klooster della Carità te Venetië ----
def meander(n):
    """De twee lijnen van de rand, langs s met het hart van hokje k op 39.2 k; v loopt van -10 (buiten) tot 11."""
    L = [[], []]
    for i in (0, 1):
        for k in range(-1, n//2+2):
            c = 78.4*k+39.2*i; L[i] += [(c-10.3, -10), (c+24, -10), (c+24, .5), (c+14, .5), (c+14, 11), (c+49, 11), (c+49, -5), (c+59, -5), (c+59, 5.5), (c+68.1, 5.5)]
    return [LineString(p) for p in L]


def fig_2(g):
    x0, xm = 273, 538; zw = [box(x0, 126, xm, 153), box(x0, 153, 299.4, 383), box(x0, 383, xm, 408.5), box(x0, 456, xm, 484), box(x0, 484, 299.4, 625), box(x0, 625, xm, 652).difference(box(469, 637.5, 540, 660))]
    boven, midden, onder = box(299.4, 153, xm, 383), box(x0, 408.5, xm, 456), box(299.4, 484, xm, 625); apsis = cirkel(273, 553.5, 83.5).intersection(box(150, 400, 273, 700))
    nis = [Point(306.6, y).buffer(25.2, 24).intersection(k) for y, k in ((126, box(270, 90, 340, 126)), (652, box(270, 652, 340, 690)))]
    deur = [Polygon([(367, 126), (369.5, 109), (432, 109), (437.5, 126)]), box(260, 236, 273, 300), box(364, 652, 469, 660), box(469, 637.5, 538, 660)]
    bed(g, unary_union([box(x0, 126, xm, 652), apsis, *nis, *deur]))
    for q in zw: leg(g, q, Z_)
    # randen van mozaïek
    M = meander(9); baan = []
    def lig(cy, s, a, b, c0=286.3): baan.extend([translate(scale(l, 1, s, origin=(0, 0)), c0, cy).intersection(box(a, cy-12, b, cy+12)) for l in M])
    def sta(cy, s, a, b, st=1.): baan.extend([LineString([(286.8-v, cy+s*u*st) for u, v in l.coords]).intersection(box(270, a, 303, b)) for l in M])
    for cy, s in ((139.3, 1), (395.5, -1), (470, -1), (638, 1)): lig(cy, s, 298, xm-1); baan += [LineString([(276, cy-10*s), (298, cy-10*s)]), LineString([(296.8, cy-5*s), (298, cy-5*s)])]
    sta(139.3, 1, 128, 266.6); sta(395.5, -1, 266.6, 407); sta(470, 1, 459, 649.5, 1.0765); hoek = [box(285, 120, 303, 134.2), box(285, 400.6, 303, 412), box(270, 120, 303, 129.9), box(270, 404.9, 303, 412), box(285, 456, 303, 464.9), box(270, 456, 303, 460.6), box(270, 647.4, 303, 655), box(285, 633.6, 303, 655)]
    gat = box(468, 636, 540, 660); blokjes(g, [w for i, l in enumerate(baan) for w in lijnen_(l.difference(unary_union([gat, *hoek]) if i > 15 else gat))])
    K = [(286.3+39.2*k, y) for y in (139.3, 395.5, 470, 638) for k in range(7)]+[(286.8, y) for y in (178.5, 217.7, 256.9, 276.3, 316.9, 356.1, 512.2, 554.4, 596.2)]; K = [(x, y) for x, y in K if not (x > 460 and y > 630)]
    blokjes(g, [LineString([(x-5, y-5.3), (x+5, y-5.3), (x+5, y+5.3), (x-5, y+5.3), (x-5, y-5.3)]) for x, y in K])
    for x, y in K: leg(g, box(x-.9, y-.9, x+.9, y+.9), W_, .35, .6, 0)
    # voorste ruimte: zeshoeken in een net van driehoeken
    Z, D, R = [], [], []; a = 26.25
    for i in range(-1, 11):
        for j in range(-1, 9):
            x, y = 312.55+a*i, 186+33*j-(16.5 if i % 2 else 0); q = veelhoek(x, y, 16.5, 6); w = veelhoek(x, y, 9.6, 6); R.append(q.difference(w)); Z.append(w)
            D += [Polygon([(x+a/2, y-8.25), (x, y-16.5), (x+a/2, y-24.75)]), Polygon([(x-a/2, y-8.25), (x, y-16.5), (x-a/2, y-24.75)])]
    for q, m in ((sluit(R, boven), Z_), (sluit(Z, boven), W_), (sluit(D, boven), O_)): [leg(g, v, m) for v in q]
    # tussen de kolommen: dobbelstenen
    S, L, M_ = kubussen(midden, 475, 422.3, 13.25, 3.2, 6.72); vrij = midden.intersection(unary_union([box(285, 409.5, 328, 455), box(374, 409.5, xm, 455)]))
    for q, m in ((S, Z_), (L, R_), (M_, W_)): [leg(g, v, m) for v in sluit(q, vrij)]
    leg(g, box(328, 408.5, 374, 456), W_); inleg(g, box(x0, 408.5, 285, 456), Z_, [(box(273, 409, 283.5, 455), W_), (box(273, 413.3, 279.8, 450.8), Y_)]); [leg(g, box(a, b, c, d), Z_) for a, b, c, d in ((285, 408.5, 328, 409.5), (285, 455, 328, 456), (374, 408.5, xm, 409.5), (374, 455, xm, 456))]
    zuil_56(g, 351, 432.3, 18.2, 22.9, 22.3)
    # achterste ruimte: achthoeken, wit en zwart
    p = 15.66; A = {0: [], 1: []}; K = []
    for i in range(-1, 17):
        for j in range(-1, 11):
            x, y = 315+p*i, 499.6+p*j; A[(i+j) % 2].append(box(x-p/2, y-p/2, x+p/2, y+p/2).difference(unary_union([ruit_(x+s*p/2, y+t*p/2, 3.1) for s in (-1, 1) for t in (-1, 1)]))); K.append(ruit_(x+p/2, y+p/2, 3.1))
    for q, m in ((A[0], W_), (A[1], Z_), (K, R_)): [leg(g, v, m) for v in sluit(q, onder)]
    # apsis: schelp met een rand van blokjes
    c = (273, 553.5); half = box(150, 400, 273, 700); P = []
    for k in range(9):
        t = math.radians(100+20.05*k); u = (math.cos(t), -math.sin(t)); v = (-u[1], u[0]); f = lambda s, w: (c[0]+u[0]*s+v[0]*w, c[1]+u[1]*s+v[1]*w)
        def blad(r, s0): return Polygon([f(s0, .35), *[f(56+r*math.sin(q)*.95, r*math.cos(q)) for q in (math.pi*i/16 for i in range(17))], f(s0, -.35)])
        P.append((blad(7.6, 20).buffer(3), blad(7.6, 20)))
    st = [(unary_union([q for q, _ in P]), W_), ([q for _, q in P], Z_), (cirkel(*c, 16), W_), (cirkel(*c, 11.3), Z_), (cirkel(*c, 8.3), W_), (cirkel(*c, 7), Z_), (cirkel(*c, 5), W_)]
    inleg(g, apsis, Z_, [([w for w in (q if isinstance(q, list) else [q])], m) for q, m in st])
    boog = lambda r: LineString([(c[0]+r*math.cos(t), c[1]-r*math.sin(t)) for t in (math.radians(90+180*i/60) for i in range(61))]).simplify(.01)
    bl = []
    for i in range(23):
        t = math.radians(94+7.65*i); r0, r1 = ((72.5, 79.5) if i % 2 else (69, 74.5)); bl.append(LineString([(c[0]+r*math.cos(t), c[1]-r*math.sin(t)) for r in (r0, r1)]))
    for r, n in ((80, 88), (69, 78)):
        for i in range(n+1):
            t = math.radians(90.8+178.4*i/n); x, y = c[0]+r*math.cos(t), c[1]-r*math.sin(t); leg(g, rotate(box(x-.95, y-.95, x+.95, y+.95), -math.degrees(t), (x, y)), W_, .35, .65, 0)
    blokjes(g, bl, 1.9, 2.3)
    # drempels, nissen en muren
    for q in (*nis, *deur): leg(g, q, W_)
    binnen = unary_union([box(x0, 126, xm+5, 652), apsis, *nis, *deur, box(364, 652, 560, 690)])
    massa = unary_union([Polygon([(538, 111), (446, 111), (442, 104), (344, 104), (300, 100), (262, 118), (262, 200), (256, 236), (256, 302), (261, 345), (260, 465), (262, 640), (300, 675), (364, 673), (498, 675), (498, 660), (538, 660), (538, 111)]), cirkel(306.6, 126, 36.5), cirkel(273, 553.5, 91.6), cirkel(306.6, 652, 33)])
    muur_56(g, massa.difference(binnen.difference(box(364, 660, 500, 690))))


def lijnen_(l): return [q for q in (l.geoms if hasattr(l, 'geoms') else [l]) if q.geom_type == 'LineString' and q.length > .5]

# ---- 3: Peruzzi, paleis Massimi te Rome ----
def fig_3(g):
    vloer = unary_union([box(548, 130.5, 627, 402.5), box(620, 122.5, 838, 407), box(548, 122.5, 620, 130.5), box(838, 121.5, 857.5, 370), box(838, 365, 845, 407), box(548, 402.5, 842, 407)])
    S = []; vakken = [box(548, 130.5, 627, 363), box(673.5, 122.5, 838, 363)]
    # het raster van donkere tegels
    T = [box(554+10.43*(i-1), 123.8+12.06*j, 554+10.43*i, 123.8+12.06*(j+1)) for i in range(9) for j in range(21)]; T = sluit(T, vakken[0]); T2 = sluit([box(673.5+10.97*i, 122.5+12.03*j, 673.5+10.97*(i+1), 122.5+12.03*(j+1)) for i in range(15) for j in range(20)], vakken[1])
    zes = Polygon([(500, 183), (548, 183-.0), (599, 212.5), (599, 275.5), (548, 304.5), (500, 304.5)]).intersection(box(548, 150, 640, 330)); om = Polygon([(548, 173), (606, 206.8), (606, 280.8), (548, 314)])
    kub = box(725.2, 178.4, 786, 307.2); om2 = box(717.4, 171, 793.2, 315)
    T, T2 = ([q.buffer(-.34, join_style=2) for q in t] for t in (T, T2)); S += [(vakken, W_), (T, Z_), (T2, Z_), (om, W_), (om2, W_)]                    # lichte voegen, zoals op de plaat
    # zeshoeken, ruiten en driehoeken om de as
    Z, R = [], []
    for i in range(-2, 4):
        for j in range(-4, 6):
            x, y = 570+22.35*i, 231.6+26*j+(13 if i % 2 else 0); Z.append(veelhoek(x, y, 8.75, 6))
            for q in (0, 60, -60): a = math.radians(90+q); R.append(rotate(ruit_(x, y-13, 7.4, 4.25), q, (x, y)))
    S += [(zes, Z_), (sluit(R, zes), O_), (sluit(Z, zes), W_)]
    d, l, m = kubussen(kub, 740, 186.4, 15.25, 5, 8.1); S += [(sluit(l, kub), Y_), (sluit(m, kub), W_), (sluit(d, kub), Z_)]
    # stroken met ruiten
    S += [(box(627, 122.5, 673.5, 363), W_), (box(634, 130, 666.4, 355.4), Z_), ([ruit_(x, 348-15*j, 7.1) for x in (642.4, 657.8) for j in range(15)], W_)]
    for a, b, n, c in ((548, 627, 6, 548), (673.5, 838, 12, 680)): S += [(box(a, 363, b, 393.4), W_)]
    st = box(548, 370.2, 619.3, 386); S += [(st, Z_), (sluit([ruit_(612.6-13.4*k, 378, 6.7, 7.9) for k in range(7)], st), W_)]
    st = box(680, 370.2, 827.4, 386); S += [(st, Z_), (sluit([ruit_(680+13.4*k, 378, 6.7, 7.9) for k in range(12)], st), W_)]
    S += [(box(548, 393.4, 629, 402.5), Z_), (box(670, 393.4, 838, 402.5), Z_), (box(548, 402.5, 842, 407), W_), (box(548, 122.5, 627, 130.5), W_), (box(838, 121.5, 857.5, 407), W_), (box(845.6, 127, 850, 354), R_)]
    v = unary_union([vloer, box(627, 363, 673.5, 407)]); inleg(g, v, W_, S); bed(g, v.union(box(850, 175, 858, 308))); leg(g, box(857.5, 175, 866, 308), W_)
    leg(g, box(548, 407, 838, 411.5), N, -1.6, 2.2)                                           # de trede voor de kolommen
    zuil_56(g, 650, 386, 15.6, 20.4, 20.2)
    for P in ([(602, 107), (871, 105), (872, 140), (872, 174.5), (854, 174.5), (854, 143), (857.5, 143), (857.5, 121.5), (627, 122.5), (620, 127), (602, 122.5)], [(853, 310), (871, 310), (869, 398), (845, 398), (845, 370), (857.5, 370), (857.5, 341), (853, 341)]): muur_56(g, Polygon(P))


# ---- 4: opera te Parijs, gang ----
def fleuron(cx, cy, r): return unary_union([scale(cirkel(cx+dx*r*.62, cy+dy*r*.62, r*.38), 1 if dy else 1.25, 1 if dx else 1.25) for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0))]+[cirkel(cx, cy, r*.35)])


def fig_4(g):
    cx = 962.4; x0, x1 = 910.6, 1014.4; S = [([box(x0, a, x1, b) for a, b in ((109.5, 214.6), (214.6, 267.5), (267.5, 369.5))], W_)]
    for x, y, h in ((cx, 162.4, 46.7), (cx, 319.5, 46.2)):
        q = box(x-h, y-h, x+h, y+h); S += [(rand(q, 0, 2.6), R_), (rand(q, 7, 7.9), Z_), (rand(q, 10.6, 13), Z_), (q.buffer(-13, join_style=2), O_)]
    # boven: een kring met vier kleinere kringen
    x, y = cx, 162.4; S += [(ring_56(x, y, 28.2, 30.2), G_), (cirkel(x, y, 28.2), W_)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            a, b = x+20.2*sx, y+20*sy; c = cirkel(a, b, 11.6); w = Point(x, y); S += [(cirkel(a, b, 14), Z_), (c, W_), (cirkel(a, b, 8.6).intersection(w.buffer(25.6, 24)), R_), (cirkel(a, b, 9.4).difference(w.buffer(33, 24)), G_), (ring_56(x, y, 28.2, 30.2).intersection(c), G_)]
    ster = lambda r: Polygon([(x+r*u, y+r*v) for u, v in [(math.copysign(1, a)-math.copysign(1, a)*math.sin(t), math.copysign(1, b)-math.copysign(1, b)*math.cos(t)) for a, b, k in ((1, -1, 0), (1, 1, 1), (-1, 1, 0), (-1, -1, 1)) for t in [math.pi/2*(i if k == 0 else 8-i)/8 for i in range(9)]]]).buffer(0)
    S += [(ster(16.5), Z_), (ster(16.5).buffer(-1.7, join_style=2), O_)]
    # midden: ruiten met bladkruisen
    q = box(cx-46.7, 220.5, cx+46.7, 262); k = box(cx-39.6, 226.6, cx+39.6, 256); w = k.buffer(-1.6, join_style=2)
    S += [(rand(q, 0, 2.6), R_), (k, Z_), (w, Z_), (sluit([ruit_(cx+6.35*i, 241.3+6.6*j, 5.8, 6) for i in range(-8, 9) for j in range(-4, 5) if (i+j) % 2 == 0], w), W_), ([fleuron(cx+25.4*i, 241.3, 5) for i in (-1, 0, 1)], R_)]
    # onder: een kring met vier bladen
    x, y = cx, 319.5; R = 32; c = cirkel(x, y, R); L = [c.intersection(Point(x+a*R, y+b*R).buffer(R, 32)) for a in (-1, 1) for b in (-1, 1)]; hol = c.difference(unary_union([Point(x+a*R, y+b*R).buffer(R, 32) for a in (-1, 1) for b in (-1, 1)]))
    S += [(L, Z_), ([q.buffer(-1.5) for q in L], W_), ([q.buffer(-4.2) for q in L], G_), (hol, W_), (hol.buffer(-3.6, join_style=2), O_), (fleuron(x, y, 4.6), R_), ([cirkel(x+a, y+b, 1.6) for a, b in ((0, -13), (0, 11.5), (-11.5, 0), (10.5, 0))], R_)]
    zw = box(x-33, y-33, x+33, y+33).difference(c.buffer(2.6)); S += [([q.buffer(-1, join_style=2) for q in delen(zw)], R_)]
    # de drempels in de deuren
    D = [box(a, b, c, d) for a, b, c, d in ((896.5, 132, x0, 194.5), (x1, 130.5, 1028.5, 193), (896.5, 288, x0, 350.5), (x1, 287, 1028.5, 349.5))]; S += [(D, W_), ([d.buffer(-2.8, join_style=2) for d in D], Y_)]
    v = unary_union([box(x0, 109.5, x1, 369.5), *D]); inleg(g, v, W_, S); bed(g, v)
    for s, a in ((-1, x0), (1, x1)):
        for y0, y1, k in ((107, 132 if s < 0 else 130.5, 1), (194.5 if s < 0 else 193, 288 if s < 0 else 287, 0), (350.5 if s < 0 else 349.5, 372, -1)):
            muur_56(g, unary_union([box(*sorted((a, a+3*s))[:1], y0, sorted((a, a+3*s))[1], y1)]+[box(min(a, a+15*s), e, max(a, a+15*s), f) for e, f in ([(y1-3, y1)] if k == 1 else [(y0, y0+3)] if k == -1 else [(y0, y0+3), (y1-3, y1)])]))


def fig_5(g):
    """Tegels overhoeks in een rand van rechte tegels."""
    x0, y0, n, m, a = 56.5, 475.5, 5, 7, 17.2; v = box(x0-3.3, y0-3.3, x0+a*(n+2)+3.3, y0+a*(m+2)+3.3); b = box(x0+a, y0+a, x0+a*(n+1), y0+a*(m+1))
    S = [(box(x0, y0, x0+a*(n+2), y0+a*(m+2)), W_), ([box(x0+a*i, y0+a*j, x0+a*(i+1), y0+a*(j+1)) for i in range(n+2) for j in range(m+2) if i in (0, n+1) or j in (0, m+1)], W_)]
    for w, k in ((W_, 0), (Z_, 1)): S.append((sluit([ruit_(x0+a+a/2*i, y0+a+a/2*j, a/2) for i in range(2*n+1) for j in range(2*m+1) if (i+j) % 2 == 1 and j % 2 == k], b), w))
    bed(g, v); inleg(g, v, None, [(kader(*v.bounds, 3.3), Z_), *S])


# ---- 6: opera te Parijs, parket ----
def hol_vak(x0, y0, x1, y1, b): return kader(x0, y0, x1, y1, b)


def fig_6(g):
    x0, x1, ym = 548, 883.5, 554.2; E, D = HOUT, NOTEN; S = []
    s = lambda *v: box(*v)
    # friezen met hoekblokken
    buiten = s(x0, 462.7, x1, 645.5); S += [(buiten, E)]
    S += [([s(x0, 470, 705, 488.4), s(723.6, 470, 857, 488.4), s(x0, 620, 705, 638.3), s(723.6, 620, 857, 638.3), s(705, 488.4, 723.6, 620), s(857, 488.4, 875.8, 620)], D)]
    for a in (705, 857):
        for b in (470, 620): h = 18.5; S += [(kader(a, b, a+h, b+h, 6), E), (s(a+6, b+6, a+h-6, b+h-6), D)]
    # links: het lange paneel, half
    def lijst(a, b, c, d, m, w):
        S.append(([Polygon(q).intersection(buiten) for q in kader(2*x0-c, a, c, b, w)], m))
    for a, b, c, w, m in ((488.4, 620, 705, 7, E), (495.4, 613, 698, 7.6, D), (503, 605.4, 690.4, 7, E), (510, 598.4, 683.4, 2.1, D), (512.1, 596.3, 681.3, 7.4, E), (519.5, 588.9, 673.9, 6.3, D)): lijst(a, b, c, 0, m, w)
    S += [([s(577.2, 525.8, 584, 582.4), s(602.6, 525.8, 610.2, 582.4)], E), (kader(584, 525.8, 602.6, 582.4, 6.9), D), (s(590.9, 532.7, 595.7, 575.5), E)]
    for c in (x0, 638.8):
        h = 28.4; y = ym-.1; S += [([Polygon([(c-h, y-h), (c+h, y-h), (c, y)]), Polygon([(c+h, y-h), (c+h, y+h), (c, y)]), Polygon([(c+h, y+h), (c-h, y+h), (c, y)]), Polygon([(c-h, y+h), (c-h, y-h), (c, y)])], D)]
        S += [([Polygon([(c+i*21.3, y+j*21.3), (c+i*21.3, y+j*7.1), (c+i*7.1, y+j*21.3)]) for i in (-1, 1) for j in (-1, 1)], E)]
        for r, m in ((h, E), (18, D), (8, E)): S += [([Polygon([(c, y), (c+i*r, y), (c, y+j*r)]) for i in (-1, 1) for j in (-1, 1)] if r > 8 else [ruit_(c, y, r)], m)]
    # rechts: het vierkante paneel met de ster
    c, y = 790.4, ym; h = 66.7
    for a, w, m in ((66.6, 7.2, E), (59.4, 7.3, D)): S.append((kader(c-a, y-a+.0, c+a, y+a, w), m))
    h = 52; k = 42.6; S += [(kader(c-h, y-h, c+h, y+h, 26), E)]
    for i in (-1, 1):
        for j in (-1, 1): f = lambda P: Polygon([(c+i*a, y+j*b) for a, b in P]); S += [(f([(h, 0), (k, 22.7), (22.7, k), (0, h)]), D), (f([(k, 22.7), (k, k), (22.7, k)]), D), (f([(h, h), (k, k), (22.7, k), (0, h)]), E), (f([(h, h), (k, k), (k, 22.7), (h, 0)]), E)]
    S += [([rotate(q, 45, (c, y)) for q in kader(c-h/2**.5, y-h/2**.5, c+h/2**.5, y+h/2**.5, 7.2)], E), (ruit_(c, y, 41.6), D)]
    ring = [ring_56(c, y, 29.3, 36).intersection(Polygon([(c, y), *[(c+60*math.cos(math.radians(t)), y-60*math.sin(math.radians(t))) for t in (q, q+22, q+45)]])) for q in range(0, 360, 45)]; S += [(ring, E), (cirkel(c, y, 29.3), D)]
    punt = lambda t0, r0, r1: Polygon([(c+r*math.cos(math.radians(t)), y-r*math.sin(math.radians(t))) for i in range(8) for r, t in ((r1, t0+45*i), (r0, t0+45*i+22.5))])
    S += [(punt(22.5, 13.6, 29.3), AHORN), ([Polygon([(c, y), *[(c+r*math.cos(math.radians(t)), y-r*math.sin(math.radians(t))) for r, t in ((13.6, q-22.5), (29.3, q), (13.6, q+22.5))]]) for q in range(0, 360, 45)], E), (cirkel(c, y, 4.5), D)]
    bed(g, buiten, d=2.6, mat=HOUT); inleg(g, buiten, None, S, voeg=.08)


def fig_7(g):
    x0, y0, x1, y1 = 890.4, 475.6, 1026.2, 633; v = box(x0, y0, x1, y1); S = [(kader(x0, y0, x1, y1, 6.8), W_), (kader(x0+6.8, y0+6.8, x1-6.8, y1-6.8, 2.3), Z_), (kader(x0+9.1, y0+9.1, x1-9.1, y1-9.1, 12.4), W_)]
    X = [915.3+21.93*i for i in range(5)]; Y = [499.6+22*j for j in range(6)]; r = 2.9; k = box(X[0]-r, Y[0]-r, X[-1]+r, Y[-1]+r); S.append((k, Z_))
    S += [([box(a+r, c+r, b-r, d-r) for a, b in zip(X, X[1:]) for c, d in zip(Y, Y[1:])], W_), ([Polygon([(a, c), (a+r, c-r), (b-r, c-r), (b, c), (b-r, c+r), (a+r, c+r)]) for a, b in zip(X, X[1:]) for c in Y]+[Polygon([(a, c), (a+r, c+r), (a+r, d-r), (a, d), (a-r, d-r), (a-r, c+r)]) for a in X for c, d in zip(Y, Y[1:])], R_)]
    bed(g, v); inleg(g, v, W_, S)

# ---- 8, 11: randen met vierkanten op een hoek ----
def fig_8(g):
    x1, y0 = 268, 655; h = lambda x, y: box(x, y0, x1, y); S = [(h(74, 790.8), Y_), (h(83.7, 780.3), W_)]
    S += [(box(90.7, y0, 113.6, 744), Z_), ([box(95, 668+18.8*j, 109.6, 682.6+18.8*j) for j in range(-1, 4)], O_), (box(121, 750.7, x1, 774.4), Z_), ([box(125.2+18.83*i, 754.6, 140+18.83*i, 770) for i in range(9)], O_)]
    S += [(kader(90.7, 750.2, 113.6, 774, 4.3), Z_), (box(95, 754.5, 109.3, 769.7), R_)]
    S += [(h(120.7, 744.3), Y_), (h(131.2, 734), R_), (h(135.6, 729.6), W_), (box(143.6, y0, 165.2, 691.6), Z_), (box(147.6, y0, 160.8, 687.6), G_), (box(143.6, 700, 165.2, 721.4), Z_), (box(147.8, 704.3, 161, 717), R_)]
    S += [(h(173.2, 721.4), Z_), (box(177.3, y0, 191, 700.6), G_), (box(177.3, 704.4, 191, 717.2), R_), (box(195, 705, x1, 717.6), G_), (h(195, 700.6), W_), (cirkel(240, 655.8, 41.2), O_)]
    v = h(74, 790.8); bed(g, v); inleg(g, v, None, S)


def fig_11(g):
    x1, y0 = 284, 812; h = lambda x, y: box(x, y0, x1, y); S = [(h(74.6, 955.4), Y_), (h(101.6, 929.3), W_)]
    S += [(box(108.7, y0, 132.6, 892), Z_), ([box(113, 831.6+20*j, 128.5, 847.6+20*j) for j in range(-1, 3)], O_), (box(139.6, 899.6, x1, 923.3), Z_), ([box(143.7+20.15*i, 903.7, 160+20.15*i, 919.3) for i in range(8)], O_), (box(108.7, 899, 132.6, 922.8), Z_), (box(113, 903.4, 128.5, 919), R_), (h(139.6, 892), G_), (h(150, 880.6), W_)]
    f = h(157.6, 873.7); C = [(208.5+25.4*i, 848.5+25.4*j) for i in range(-3, 5) for j in range(-3, 3) if (i+j) % 2 == 0]; N = [(208.5+25.4*i, 848.5+25.4*j) for i in range(-3, 5) for j in range(-3, 3) if (i+j) % 2]
    S += [(f, Z_), (sluit([ruit_(x, y, 5.9) for x, y in N], f), O_), (sluit([ruit_(x, y, 19.5) for x, y in C], f), W_), (sluit([ruit_(x, y, 13.7) for x, y in C], f), R_)]
    v = h(74.6, 955.4); bed(g, v); inleg(g, v, None, S)


def driehoeken(b):
    a, c, d, e = b.bounds; m = ((a+d)/2, (c+e)/2); H = [(a, c), (d, c), (d, e), (a, e)]; return [Polygon([H[i], H[(i+1) % 4], m]) for i in range(4)]


def fig_9(g):
    """Vierkante tegels, zesmaal anders verdeeld."""
    x0, y0, a = 724.2, 681.5, 20.03; v = box(x0, y0, 856.5, 791.7); S = [(v, W_), (rand(v.union(box(600, 600, 856.5, 791.7)), 0, 2).intersection(v), Z_), (rand(box(600, 600, 846, 782), 0, 1.7).intersection(v), Z_)]
    for i in range(6):
        for j in range(5):
            t = box(x0+a*i, y0+a*.99*j, x0+a*(i+1), y0+a*.99*(j+1)); c = t.centroid; d = driehoeken(t)
            if i < 2 and j < 2: S += [(t, W_), (t.buffer(-2.2, join_style=2), Z_)]+[(q, (O_, R_)[k % 2]) for k, q in enumerate(driehoeken(t.buffer(-3, join_style=2)))]
            elif i < 2: S += [(q, (W_, R_)[k % 2]) for k, q in enumerate(d)]
            elif i < 4: S += [(t, Z_), (t.buffer(-1.5, join_style=2), W_)]+([(cirkel(c.x, c.y, 4.6), R_)] if j < 2 else [])
            else: S += [(t, (W_, Y_)[(i+j) % 2])]+([(cirkel(c.x, c.y, 4.6), R_)] if j < 2 else [])
    bed(g, v); inleg(g, v, None, S)


def fig_10(g):
    """Overhoekse tegels: met banden, met vierkanten en glad."""
    v = box(881.5, 678, 1018, 793); L, R = box(881.5, 678, 934.4, 781.5), box(934.4, 678, 1006.5, 781.5); buiten = lambda x, y: box(700, 500, x, y); s = 14.55
    S = [(v, W_), (rand(buiten(1018, 793), 0, 2.4).intersection(v), Z_), (rand(buiten(1008.4, 783.4), 0, 2).intersection(v), Z_), (L, R_)]
    S += [(sluit([ruit_(905.3+s*i, 696.9+s*j, s-2.5) for i in range(-3, 4) for j in range(-3, 8) if (i+j) % 2 == 0], L), W_), (sluit([ruit_(905.3+s*i, 696.9+s*j, 2.4) for i in range(-3, 4) for j in range(-3, 8) if (i+j) % 2], L), Z_)]
    P = [(948.9+14.75*i, 710.6+14.45*j) for i in range(-3, 6) for j in range(-4, 7) if (i+j) % 2 == 0]
    for x, y in P:
        k = round((y-710.6)/14.45); S += [(sluit([ruit_(x, y, 14.75, 14.45)], R), (W_, Y_)[k % 2])]
        if k in (0, -2): S += [(sluit([box(x-7.3, y-7.2, x+7.3, y+7.2)], R), R_)]
    bed(g, v); inleg(g, v, None, S)


def fig_12(g):
    x, y = 947.9, 893.8; q = lambda h: box(x-h, y-h, x+h, y+h); r = lambda b: rotate(b, 45, (x, y)); w = 2**.5; k = lambda h, b: kader(x-h, y-h, x+h, y+h, b)
    S = [(k(69.6, 2.3), Z_), (k(67.3, 5.3), W_), (k(62, 2.4), Z_), (k(59.6, 4.4), W_), (k(55.2, 5.4), Y_), (k(49.8, 2.4), Z_), (k(47.4, 3), W_), (q(44.4), G_)]
    S += [([r(b) for b in k(69.3/w, 4.3)], W_), ([r(b) for b in k(63.2/w, 4)], O_), (r(q(57.6/w)), Z_)]
    a, b = 57.6/w-1.2, 23.4; c = b+1.6
    S += [([r(box(x-b+.8, y-a, x+b-.8, y-c)), r(box(x-b+.8, y+c, x+b-.8, y+a)), r(box(x-a, y-b+.8, x-c, y+b-.8)), r(box(x+c, y-b+.8, x+a, y+b-.8))], W_), (r(q(b-.6)), W_), (r(q(22.6/w)), Z_), (r(q(22.6/w-2)), O_), (r(q(18/w-1)), R_)]
    for i in (-1, 1):
        for j in (-1, 1): m = r(box(*sorted((x+i*c, x+i*a))[:1], min(y+j*c, y+j*a), max(x+i*c, x+i*a), max(y+j*c, y+j*a))); S += [(m, O_), (cirkel(m.centroid.x, m.centroid.y, 5.8), G_)]
    bed(g, q(69.6)); inleg(g, q(69.6), Z_, S)

# ---- 13 tot en met 16: vloeren rond een middelpunt ----
def sec(c, r0, r1, a0, a1, s=1):
    """Vak van een ring; hoeken in graden vanaf de verticale as, s=-1 naar links."""
    n = max(2, round(abs(a1-a0)/3)); H = [math.radians(a0+(a1-a0)*i/n) for i in range(n+1)]
    return Polygon([(c[0]+s*r1*math.sin(h), c[1]-r1*math.cos(h)) for h in H]+[(c[0]+s*r0*math.sin(h), c[1]-r0*math.cos(h)) for h in H[::-1]])


def omweg(c, P):
    """Trek een lijn door de punten; waar die ver doorloopt volgt hij de boog om het midden."""
    U = []
    for (ax, ay), (bx, by) in zip(P, P[1:]):
        U.append((ax, ay)); a, b = (math.atan2(y-c[1], x-c[0]) for x, y in ((ax, ay), (bx, by))); r, q = math.dist(c, (ax, ay)), math.dist(c, (bx, by)); n = int(abs(b-a)/.05)
        U += [(c[0]+(r+(q-r)*i/n)*math.cos(a+(b-a)*i/n), c[1]+(r+(q-r)*i/n)*math.sin(a+(b-a)*i/n)) for i in range(1, n)]
    return U+[P[-1]]


def fig_13(g):
    """Rome, S. Maria del Popolo: friezen en velden in stralen en ringen om het midden van een achthoek."""
    c = (541.5, 971); X, Y = 541.3, 970.6; sp = lambda P: P+[(y-429.5, x+429.5) for x, y in P[::-1]]; s = lambda *a: sec(c, *a, s=-1); twee = lambda r0, r1, a, b: [s(r0, r1, a, b), s(r0, r1, 90-b, 90-a)]
    vol = box(280, 690, X, Y); muur = Polygon([(295, Y), (295, 830), (296.5, 820), (300, 817), (304, 811), (304.5, 806), (310, 801), (313, 788), (314, 780), (318.5, 770), (324, 760), (332, 753), (341, 747.5), (352, 745), (366, 742.5), (379, 739.5), (380, 737.5), (387.5, 733), (388, 727.5), (393, 724), (396.5, 718), (396.5, 713), (399, 710), (406, 710), (406, 716), (412.5, 716), (412.5, 745), (406, 745), (406, 752.7), (395, 752.7), (387.5, 759.7), (383.3, 756), (377, 762.3), (331.5, 806), (326, 812.5), (329.8, 816.8), (322.5, 823.7), (322.5, 835.7), (303.3, 835.7), (303.3, Y)])
    schuin = Polygon([(377, 762.3), (331.5, 806), (500, 975), (546, 931)]); nis = cirkel(356.3, 785.8, 32).difference(schuin); muur_56(g, muur.difference(nis))
    lijn2 = Polygon([(308, Y), (308, 841.5), (328, 841.5), (328, 826.5), (337.5, 817), (334, 812.8), (383, 764), (387.7, 768.7), (398, 758), (412.5, 758), (412.5, 751), (419, 751), (419, 711.5), (412, 711.5), (412, 705), (X, 705), (X, Y)])
    lijn3 = Polygon([(328, Y), (328, 847), (333.5, 847), (333.5, 828), (345, 817), (341.5, 813), (382.7, 772), (387.5, 776), (400, 763.7), (418.5, 763.7), (418.5, 757), (X, 757), (X, Y)])
    v = box(303.3, 705, X, Y).difference(muur).intersection(unary_union([lijn2, Polygon([(303.3, Y), (303.3, 835.7), (322.5, 835.7), (322.5, 823.7), (329.8, 816.8), (326, 812.5), (331.5, 806), (377, 762.3), (383.3, 756), (387.5, 759.7), (395, 752.7), (406, 752.7), (406, 745), (412.5, 745), (412.5, 716), (412, 705), (X, 705), (X, Y)])]))
    for q in delen(v.difference(lijn2)): plaatje(g, q.simplify(.05), 5, .1, N)
    plaatje(g, nis, 6, 2.6, W_); bed(g, v)
    S = [(lijn2, W_), (box(314, 847, 328, Y), W_), (box(425, 751, X, 757), W_), (box(425, 705, X, 711.5), W_)]
    paneel = box(420, 716.6, X, 745).difference(cirkel(419.1, 730.8, 15.4)); S += [(paneel, G_), (box(420, 721.2, X, 740).difference(cirkel(419.1, 730.8, 21.4)), O_)]
    S += [(lijn3, G_), (Polygon([(339.5, Y), (339.5, 831.5), (403.5, 770), (X, 770), (X, Y)]).difference(cirkel(*c, 221.5)), W_), (cirkel(*c, 211.3), W_)]
    S += [(s(a, b, 0, 90), W_) for a, b in ((198.8, 211.3), (158.6, 169.2), (85, 91.8), (63.6, 70), (40.7, 44.4))]
    S += [(s(168.4, 198.6, 0, 14.5), R_), (s(168.4, 198.6, 75.5, 90), R_), (s(169.3, 198.9, 30.7, 59.3), R_), (twee(169.8, 199, 18.5, 27), G_), (twee(175.3, 191.6, 20.2, 25), O_)]
    ring = [Point(541.5, 844.8), Point(415.3, 971)]
    S += [([s(91.9, 158.3, 0, 14.5), s(91.9, 158.3, 75.5, 90)], G_), ([p.buffer(25.3, 24) for p in ring], W_), ([p.buffer(19.3, 24) for p in ring], O_), (twee(93.6, 158.7, 18, 26.8), Z_), (twee(97.5, 152, 20, 24.7), W_)]
    mid = s(97.2, 151.8, 33.6, 56.4); S += [(s(92.5, 158.5, 30.6, 59.4), G_), (mid, W_), (mid.buffer(-3.8, join_style=2), R_)]
    S += [([s(70, 85, 0, 14.5), s(70, 85, 75.5, 90), s(70, 85, 31, 59)], R_), (twee(70, 85, 19.5, 27.2), Z_), (twee(73.8, 81.2, 21.6, 25.2), W_)]
    S += [([s(44.4, 63.2, 0, 14.8), s(44.4, 63.2, 75.2, 90), s(44.4, 63.2, 31, 59)], G_), (twee(44.8, 64, 20, 26.9), Z_), (s(0, 40.7, 0, 90), O_)]
    p = lambda r, a: (c[0]-r*math.sin(math.radians(a)), c[1]-r*math.cos(math.radians(a)))
    for a in (22.5, 67.5): S += [(Polygon([p(40.6, a), p(20.6, a-22.5), c]), W_), (Polygon([p(40.6, a), p(20.6, a+22.5), c]), Z_)]
    inleg(g, v, None, S)


def fig_14(g):
    """Rome, S. Pietro in Montorio: vloer van de onderaardse kapel."""
    c = (541.7, 971.6); X, Y = 542., 971.2; s = lambda *a: sec(c, *a); w = lambda *P: omweg(c, list(P)); vol = box(X, 690, 830, Y)
    bin_ = w((628, 737.5), (628, 741.5), (655, 753), (656.5, 750.2), (668.5, 757), (668, 760.5), (691.5, 775.5), (693.5, 773.5), (761.5, 852.5), (759.5, 854), (772, 880), (775, 879.5), (780, 892.5), (778, 893.5), (784.5, 921), (788.5, 920.5), (793, Y))
    buit = w((602.5, 721), (602.5, 704.5), (609, 705), (612.5, 713), (616, 717.5), (616.5, 721.5), (630, 726), (650, 736.5), (660, 741), (676, 747), (690, 758), (700, 766), (718, 781), (738, 800), (753, 818), (766, 840), (786, 885), (800, 935), (805, Y))
    L2 = w((625.5, 737.5), (623.5, 743.5), (655.5, 757), (657.5, 754), (665, 757.7), (663.5, 760.8), (692, 780), (694.5, 777.5), (758, 850.5), (755, 852.5), (770.5, 883.5), (773.5, 882.5), (776.5, 890), (773, 891.5), (782, 924.5), (785.5, 924), (790, Y))
    L3 = w((617, 743), (615.3, 747.5), (640, 757), (660, 768.5), (691, 788.5), (694, 786.5), (748.5, 849.5), (746, 851), (775.5, 931), (780, 930.5), (783, Y)); zuil = cirkel(608.7, 732.2, 12.8)
    muur = Polygon(buit+bin_[::-1]+[(622.5, 736), (612, 733)]).buffer(0); muur_56(g, unary_union([muur, zuil])); m = unary_union([muur, zuil])
    plaatje(g, Polygon(L2+bin_[::-1]).buffer(0).difference(m.buffer(.05)), 7, 1, N); plaatje(g, Polygon(L3+L2[::-1]).buffer(0).difference(m.buffer(.05)), 5, -.6, GRIJSMARMER)
    v = Polygon([(X, Y), (X, 747.5)]+[(615.3, 747.5)]+L3[2:]).buffer(0).difference(m); v = v.intersection(unary_union([cirkel(*c, 236), Polygon(L3[2:]+[c])])).buffer(0); v = delen(v)[0] if len(delen(v)) == 1 else max(delen(v), key=lambda q: q.area); S = [(v, W_)]
    S += [(s(a, b, 0, 90), W_) for a, b in ((219.8, 246), (123.8, 137), (49.2, 61.6), (26.6, 35.5))]
    nier = glad_lijn([(500, 762), (520, 758), (541.7, 757.3), (555, 758.5), (570, 762), (583, 768), (593, 776), (600, 786), (603.6, 797), (602, 808), (597, 818), (588, 826), (578, 830.5), (567, 832), (555, 830.8), (541.7, 829.7), (520, 831), (500, 833)])
    S += [(s(137, 219.5, 0, 22.9), O_), (Polygon([(600, 800.5), (613, 805), (610.5, 811.3), (598, 806.8)]), G_), (nier, G_), (nier.buffer(-6.6), W_)]
    S += [([s(136.5, 219.8, 26.6, 31.3), s(137.5, 220.4, 67.6, 72.5)], R_)]
    q = Point(677.3, 855); r = 36.4; veld = s(137.5, 220.6, 34.7, 63.9).difference(q.buffer(r, 32)); k = lambda a: (c[0]+300*math.sin(math.radians(a)), c[1]-300*math.cos(math.radians(a)))
    veld = veld.difference(LineString([c, k(49.3)]).buffer(3.3)).difference(ring_56(*c, 175.8, 182.4)); S += [([z for z in delen(veld)], O_), (q.buffer(29.6, 32), G_)]
    lijst = s(137.5, 222, 76, 90); in_ = s(143.2, 214.2, 78, 90); d = Point(717.5, 934.8); h = [(684.5, 971.6), (756, 971.6)]
    S += [(lijst, G_), (in_, O_), (in_.intersection(d.buffer(20.6, 24)), G_), (in_.intersection(d.buffer(14.8, 24)), W_), ([in_.intersection(Point(p).buffer(21, 24)) for p in h], G_), ([in_.intersection(Point(p).buffer(16, 24)) for p in h], W_)]
    vier = unary_union([Point(541.7, 871.2).buffer(17.5, 24), Point(559.8, 881.7).buffer(13.7, 24), Point(541.7, 889).buffer(16.6, 24)]).buffer(1.2).buffer(-1.2)
    S += [(s(61.7, 122.7, 0, 23), O_), (vier.buffer(4.9), W_), (vier, G_), ([s(61.6, 122.8, 26.7, 31.4), s(61.8, 123.8, 67.5, 72.5)], R_)]
    S += [(s(62.1, 123.8, 34.8, 63.9), G_), (Polygon([(595, 896), (634.8, 891.4), (623.6, 930.6), (588.4, 931.6)]), W_), (Polygon([(598.2, 900.2), (628.6, 896.6), (620.4, 926.3), (593.4, 927.4)]), R_)]
    ei = glad_lijn([(608.3, 985), (608.2, 971.5), (610, 963), (615.5, 957.7), (625, 955), (640, 952.6), (650, 954.2), (657, 960), (661, 968), (661.3, 976), (655, 990)])
    S += [(s(62.4, 124.3, 75.7, 90), O_), (ei.buffer(4.8), W_), (ei, G_), (s(35.5, 49.2, 0, 90), R_), (s(0, 26.6, 0, 90), Z_), (s(0, 24.6, 0, 90), O_)]
    bed(g, v); inleg(g, v, None, S)


def glad_lijn(P, n=5):
    """Vloeiende gesloten vorm door de punten."""
    U = []; m = len(P)
    for i in range(m):
        a, b, c, d = (P[(i+k) % m] for k in (-1, 0, 1, 2))
        for j in range(n):
            t = j/n; U.append(tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(3*b[k]-a[k]-3*c[k]+d[k])*t**3) for k in (0, 1)))
    return Polygon(U).buffer(0)


def fig_15(g):
    """Pantheon: vierkanten met cirkels en vierkanten, los van de ronde plattegrond."""
    c = (541.5, 970.6); X, Y = 541.2, 971.3; kw = box(250, Y, X, 1260); R = 228.6                    # hoeken vanaf de horizontale as naar beneden
    s = lambda r0, r1, a, b: Polygon([(c[0]-r*math.cos(math.radians(h)), c[1]+r*math.sin(math.radians(h))) for r, H in ((r1, [a+(b-a)*i/20 for i in range(21)]), (r0, [b-(b-a)*i/20 for i in range(21)])) for h in H])
    v = cirkel(*c, R).buffer(0).intersection(kw); S = [(v, W_)]+[(box(541.6-41.35*i+16.7, 960, 541.6-41.35*(i-1)-16.7, 1220), W_) for i in range(1, 7)]
    for i in range(6):
        for j in range(6):
            x, y = 541.6-41.35*i, 970.7+41.1*j; S.append((box(x-16.7, y-16.7, x+16.7, y+16.7), O_ if (i+j) % 2 == 0 else Y_)); S.append((cirkel(x, y, 11.2), R_ if j % 2 == 0 else G_) if (i+j) % 2 == 0 else (box(x-11, y-11, x+11, y+11), W_ if j % 2 else R_))
    for a, b in ((9, 36.1), (54.7, 81.8)):
        m = s(R+.1, 246.5, a, b); h = math.radians((a+b)/2+(.4 if a < 20 else -.4)); d, t = (-math.cos(h), math.sin(h)), (math.sin(h), math.cos(h)); P = lambda r, q: (c[0]+d[0]*r+t[0]*q, c[1]+d[1]*r+t[1]*q); vak = lambda r0, r1, q0, q1: Polygon([P(r0, q0), P(r1, q0), P(r1, q1), P(r0, q1)])
        muur_56(g, m.difference(vak(220, 234.4, -5.6, 5.6)).intersection(kw))
        plaatje(g, vak(227.6, 234.3, -5.5, 5.5), 6, 2, N); aed = vak(210.7, 226.2, -17.8, 17.8); S.append((vak(210.7, 240, -17.8, 17.8), None)); plaatje(g, aed.difference(vak(217.4, 226.2, -9.6, 9.6)), 6.5, -.7, N); plaatje(g, vak(217.4, 226.2, -9.6, 9.6), 4, -1, W_)
        for q in (-13.5, 13.5): zuil_56(g, *P(215.4, q), 3.2, 3.9, 0, 15); plaatje(g, vak(219.6, 226, *sorted((q*.71, q*1.31))), 5, 4.8, N)
    plaatje(g, s(R+.1, 242.6, .2, 9), 5, -1, N); plaatje(g, s(R+.1, 242.6, 36.1, 54.7), 5, -1, N); plaatje(g, s(R+.1, 240.2, 81.8, 89.9), 4, -1.6, Y_)
    for r, a in ((235.4, 5.2), (235.2, 40.1), (234.6, 50.6)): h = math.radians(a); zuil_56(g, c[0]-r*math.cos(h), c[1]+r*math.sin(h), 6.3, 0, 0, 15)
    bed(g, v); inleg(g, v, None, S)


# ---- 16: opus alexandrinum ----
def geruit(vak, x0, y0, a, b, doe):
    """Overhoeks net met halve diagonalen a en b; doe(i, j, x, y) geeft de stenen van één ruit."""
    X0, Y0, X1, Y1 = vak.bounds; U = []
    for i in range(math.floor((X0-x0)/a)-1, math.ceil((X1-x0)/a)+2):
        for j in range(math.floor((Y0-y0)/b)-1, math.ceil((Y1-y0)/b)+2):
            if (i+j) % 2 == 0: U += doe(i, j, x0+a*i, y0+b*j)
    return [(q, m) for p, m in U for q in delen(p.intersection(vak)) if q.area > .3]


def kruisvak(P, m0, m1):
    """Vier driehoeken in een vierhoek."""
    a, b, c, d = P; o = tuple(sum(p[k] for p in P)/4 for k in (0, 1)); return [(Polygon([a, b, o]), m0), (Polygon([b, c, o]), m1), (Polygon([c, d, o]), m0), (Polygon([d, a, o]), m1)]


def ruitveld(vak, x0, y0, dx, dy):
    """Dambord van gladde vierkanten en vierkanten van vier driehoeken."""
    X1, Y1 = vak.bounds[2:]; U = []
    for i in range(math.ceil((X1-x0)/dx)):
        for j in range(math.ceil((Y1-y0)/dy)):
            x, y = x0+i*dx, y0+j*dy; P = [(x, y), (x+dx, y), (x+dx, y+dy), (x, y+dy)]; U += [(Polygon(P), W_)] if (i+j) % 2 == 0 else kruisvak(P, R_, G_)
    return [(q, m) for p, m in U for q in delen(p.intersection(vak)) if q.area > .3]


def mozaiekring(c, r0, r1, n, a0, a1, vak):
    """Drie rijen vierkantjes om en om glad en in vier driehoeken."""
    U = []; p = lambda r, a: (c[0]+r*math.cos(a), c[1]+r*math.sin(a)); da = 2*math.pi/n
    for i in range(round(a0/360*n), round(a1/360*n)):
        for k in range(3):
            a, r, q = i*da, r0+(r1-r0)*k/3, r0+(r1-r0)*(k+1)/3; P = [p(r, a), p(q, a), p(q, a+da), p(r, a+da)]; U += [(Polygon(P), W_)] if (i+k) % 2 == 0 else kruisvak(P, R_, G_)
    return [(q, m) for p_, m in U for q in delen(p_.intersection(vak)) if q.area > .2]


def kruisring(c, r0, r1, n, vak):
    """Ring van gekruiste lijnen: ruiten met driehoeken langs beide randen."""
    U = []; h = 2*math.pi/n; p = lambda r, a: (c[0]+r*math.cos(a*h), c[1]+r*math.sin(a*h)); m = (r0+r1)/2-.6
    for i in range(n): U += [(Polygon([p(r1, i), p(m, i+.5), p(r0, i), p(m, i-.5)]), O_), (Polygon([p(r1, i), p(r1, i+.5), p(r1, i+1), p(m, i+.5)]), R_), (Polygon([p(r0, i), p(r0, i+.5), p(r0, i+1), p(m, i+.5)]), G_)]
    return [(q, k) for p_, k in U for q in delen(p_.intersection(vak)) if q.area > .3]


def tandring(c, r0, r1, n, vak):
    U = []; h = 2*math.pi/n; p = lambda r, a: (c[0]+r*math.cos(a*h), c[1]+r*math.sin(a*h))
    for i in range(n): U += [(Polygon([p(r1, i), p(r0, i-.5), p(r0, i), p(r0, i+.5)]), G_), (Polygon([p(r0, i+.5), p(r1, i), p(r1, i+.5), p(r1, i+1)]), O_)]
    return [(q, k) for p_, k in U for q in delen(p_.intersection(vak)) if q.area > .3]


def fig_16(g):
    """S. Pietro in Montorio, opus alexandrinum: porfier en serpentijn tussen wit marmer."""
    c = (541.5, 972.3); X, Y = 542., 972.4; kw = box(X, Y, 1000, 1420); A, B = (857.5, 972.3), (541.5, 1283); C_ = lambda p, r: Point(p).buffer(r, 48)
    vloer = unary_union([C_(c, 331), C_(A, 116.6), C_(B, 115.6)]).intersection(kw); wand = unary_union([C_(c, 336), C_(A, 120.3), C_(B, 119.2)]).intersection(kw); buit = unary_union([C_(c, 345.4), C_(A, 129.6), C_(B, 128)]).intersection(kw)
    muur_56(g, buit.difference(wand)); plaatje(g, wand.difference(vloer).buffer(-.02), 5, .1, N); T = []; gat = []
    def vul(vak, stenen): gat.append(vak); T.extend(stenen)
    p1 = box(670.8, Y, 745.4, 1081.6); a, b = 7.36, 7.72
    vul(p1, geruit(p1, 678.4, 987.7, a, b, lambda i, j, x, y: [(ruit_(x, y, a, b), R_)] if j % 2 == 0 else [(ruit_(x, y, a, b).difference(box(x-3.7, y-3.9, x+3.7, y+3.9)), G_), (box(x-3.7, y-3.9, x+3.7, y+3.9), W_)]))
    p2 = box(X, 1100, 651.6, 1173.2); e, f = 7.72, 7.33
    vul(p2, geruit(p2, 557.9, 1107.2, e, f, lambda i, j, x, y: [(ruit_(x, y, e, f), G_)] if j % 2 == 0 else [(ruit_(x+dx, y+dy, e/2, f/2), R_ if dx else O_) for dx, dy in ((-e/2, 0), (e/2, 0), (0, -f/2), (0, f/2))]))
    p3 = box(670.8, 1100.6, 745.4, 1174.2); st = []
    for i in range(10):
        for j in range(10):
            x, y, d = 670.8+7.46*i, 1100.6+7.36*j, (7.46, 7.36); H = [(x, y), (x+d[0], y), (x+d[0], y+d[1]), (x, y+d[1])]; k = (i+j) % 2 == 0; st += [(Polygon([H[0], H[1], H[2]] if k else [H[1], H[2], H[3]]), (R_, W_)[(i+k) % 2]), (Polygon([H[0], H[2], H[3]] if k else [H[3], H[0], H[1]]), (W_, R_)[(i+k) % 2])]
    vul(p3, st)
    p4 = box(764.4, 1101.8, 880, 1300).intersection(C_(c, 315)); vul(p4, ruitveld(p4, 764.4, 1101.8, 7.15, 7.25)); p5 = box(670.6, 1193.6, 800, 1300).intersection(C_(c, 314)); vul(p5, ruitveld(p5, 670.6, 1193.6, 6.97, 6.97))
    p6 = max(delen(box(764.4, 1000, 838, 1082.6).difference(C_(A, 111.9))), key=lambda q: -q.centroid.x); vul(p6, geruit(p6, 767.7, 1079.2, 3.26, 3.2, lambda i, j, x, y: [(ruit_(x, y, 3.26, 3.2), (R_, O_)[i % 2])]))
    p7 = max(delen(box(600, 1193.4, 651.6, 1266).difference(C_(B, 110.6))), key=lambda q: -q.centroid.y); vul(p7, geruit(p7, 648.6, 1196.4, 2.95, 2.95, lambda i, j, x, y: [(ruit_(x, y, 2.95, 2.95), (R_, O_)[i % 2])]))
    for q, d in ((A, 0), (B, 0)):
        for r0, r1, doe in ((20, 31, lambda q=q: tandring(q, 20, 31, 18, kw)), (46.2, 61.8, lambda q=q: mozaiekring(q, 46.2, 61.8, 54, 0, 360, kw)), (76.2, 92.7, lambda q=q: kruisring(q, 76.2, 92.7, 54, kw))): vul(C_(q, r1).difference(C_(q, r0)).intersection(kw), doe())
    # de strengen: een band die om een schijf draait en onder zichzelf doorgaat
    K = (605, 1033.5); d, n = (.7106, -.7036), (.7036, .7106); P = lambda t, s: (K[0]+d[0]*t+n[0]*s, K[1]+d[1]*t+n[1]*s); vlak_ = lambda t0, t1, s0, s1: Polygon([P(t0, s0), P(t1, s0), P(t1, s1), P(t0, s1)]); lus = C_(K, 47.3); half = unary_union([vlak_(0, 90, -90, 90), vlak_(-90, 90, -11, 90)])
    ringen = lus.intersection(half).difference(C_(K, 11)); onder = vlak_(0, 130, -47.3, -11).difference(lus).intersection(kw); boven = vlak_(-130, 0, -47.3, -11).intersection(kw).difference(C_(K, 11)); mz = []
    for i in range(-24, 24):
        for k in range(3):
            t, s, w = i*4.95, -35.2+4.17*k, 4.95; H = [P(t, s), P(t+w, s), P(t+w, s+4.17), P(t, s+4.17)]; mz += [(q, m) for p_, m in ([(Polygon(H), W_)] if (i+k) % 2 == 0 else kruisvak(H, R_, G_)) for q in delen(p_.intersection(boven if i < 0 else onder)) if q.area > .2]
    mr = C_(K, 35.2).difference(C_(K, 22.7)).intersection(ringen); strook = vlak_(-130, 130, -35.2, -22.7); T += mz+mozaiekring(K, 22.7, 35.2, 36, 0, 360, mr)
    S = [(vloer, W_)]+[(q, W_) for q in (box(651.6, 960, 670.7, 1300), box(745.5, 960, 764.3, 1300), box(X, 1081.7, 900, 1100), box(X, 1174.3, 900, 1193.3))]+[(C_(q, b).difference(C_(q, a)), W_) for q in (A, B) for a, b in ((31, 46.2), (61.8, 76.2), (92.7, 112))]+[(C_(c, 31.6), O_), (C_(c, 29.4), R_), (onder, W_), (ringen, W_), (boven, W_), (C_(K, 11), G_), (mr, None), (strook.intersection(unary_union([onder, boven])), None)]+[(q, None) for q in gat]
    for q, a0 in ((A, 0), (B, 0)):
        h = lambda r, a: (q[0]+r*math.cos(math.radians(a)), q[1]+r*math.sin(math.radians(a))); a, b = ((0, 68.7) if q is A else (21.9, 90)); bank = Polygon([h(115.4, a+(b-a)*i/20) for i in range(21)]+[h(98.4, b-(b-a)*i/20) for i in range(21)]).intersection(kw).intersection(vloer); S.append((bank, None)); plaatje(g, bank, 5, .1, W_)
    bed(g, vloer, d=3.); inleg(g, vloer, None, S)
    for p, m in T: leg(g, p, m, voeg=.09)

# ---- 17, 18: opus musivum, steentje voor steentje ----
# Op de plaat staat in dit vak een draaikruis; hier, net als bij de gewelven van II.20, een gelijkarmig kruis.
def armkruis(): return ['##############']*2+['######..######']*4+['##..........##']*2+['######..######']*4+['##############']*2


def ruitkruis(): return ['##############', '#####.##.#####', '####..##..####', '###...##...###', '##....##....##', '#.....##.....#', '######..######', '######..######', '#.....##.....#', '##....##....##', '###...##...###', '####..##..####', '#####.##.#####', '##############']


KRUISJE = ['#######', '#.###.#', '##.#.##', '###.###', '##.#.##', '#.###.#', '#######']


def steentjes(g, X, Y, kleur, vak=None, t=.35, d=2.2, voeg=.16):
    """Steentjes op een net: X en Y zijn (midden, maat) per kolom en rij, kleur(i, j) geeft de steensoort of None."""
    H = g.H
    for j, (y, b) in enumerate(Y):
        for i, (x, a) in enumerate(X):
            m = kleur(i, j)
            if m is None or (vak is not None and not vak.contains(Point(x, y))): continue
            p, q = a/2-voeg, b/2-voeg; g.zet(m, 0, -t, d, [round(v, 2) for v in (x-p, H-y-q, x+p, H-y-q, x+p, H-y+q, x-p, H-y+q)])


def fig_17(g):
    """Antiek Romeins mozaïek. Zoals op de plaat: boven het gelegde werk, onder het patroon dat op de specie is uitgezet."""
    x0, y0, e, f = 101.4, 1023.6, 1.182, 1.198; v = box(74, 1005.5, 263, 1229); bed(g, v)
    af = Polygon([(74, 1005.5), (263, 1005.5), (263, 1119), (258, 1117.4), (253, 1120.5), (248.4, 1127), (243, 1130), (240.3, 1135), (240.3, 1115), (236.4, 1115), (236.4, 1100.6), (227.6, 1100.6), (227.6, 1085.4), (211, 1085.4), (211, 1076), (186.6, 1076), (186.6, 1086), (182, 1092), (179.6, 1100.6), (101, 1100.6), (98, 1104), (98, 1121), (92, 1124.6), (90, 1124.6), (90, 1103), (85.5, 1100), (79, 1097.4), (74, 1099.4)])
    for q in (box(74, 1005.5, 263, 1012.6), box(74, 1012.6, 90.6, 1229), box(248.4, 1012.6, 263, 1229), box(90.6, 1012.6, 248.4, 1224)):
        for z in delen(q.intersection(af)): leg(g, z, Z_)
    def reeks(aantal, a, s):
        U, p = [], 0.
        for k in range(aantal*2-1): c = 7 if k % 2 == 0 else 14; U += [(k, i, a+(p+i+.5)*s, s) for i in range(c)]; p += c+.4
        return U
    KX, KY = reeks(6, x0, e), reeks(8, y0, f); D, R = armkruis(), ruitkruis()
    def kleur(i, j):
        k, a = KX[i][:2]; r, b = KY[j][:2]
        if k % 2 == 0 and r % 2 == 0: return W_ if KRUISJE[b][a] == '#' else None
        if k % 2 and r % 2: return W_ if (D if (k//2+r//2) % 2 == 0 else R)[b][a] == '#' else None
        return None
    X1, Y1 = KX[-1][2]+e, KY[-1][2]+f; a0, b0 = x0-3.6, y0-3.6; nx, ny = round((X1+3-a0)/1.3), round((Y1+3-b0)/1.3); sx, sy = (X1+3-a0)/nx, (Y1+3-b0)/ny; mx, my = 112, 152; tx, ty = 157/mx, 210.6/my
    def tand(i, j):
        diep = lambda k: 5-abs((k+4) % 8-4); a, b = min(i, mx-1-i), min(j, my-1-j); return W_ if min(a, b) < 5 and (a < diep(j) or b < diep(i)) else None
    def leggen():
        steentjes(g, [(x, s) for _, _, x, s in KX], [(y, s) for _, _, y, s in KY], kleur, af, voeg=.07)
        steentjes(g, [(a0+sx*(i+.5), sx) for i in range(nx)], [(b0+sy*(j+.5), sy) for j in range(ny)], lambda i, j: W_ if min(i, nx-1-i, j, ny-1-j) < 2 else None, af, voeg=.07)
        steentjes(g, [(91+tx*(i+.5), tx) for i in range(mx)], [(1013+ty*(j+.5), ty) for j in range(my)], tand, af, voeg=.07)
    glad(g, leggen)
    # het schema: getrokken lijnen op de gladde specie
    open_ = v.difference(af); vlak_ = box(74, 1090, 263, 1229).intersection(open_).union(box(180, 1076, 228, 1101).intersection(open_)); plaatje(g, max(delen(vlak_), key=lambda q: q.area), 1.2, -1.8, WIT)
    L = [((x, 1070), (x, 1212)) for x in (101, 109.8, 126.4, 135.4, 152, 161, 177.6, 186, 202.6, 211, 227.6, 236.4)]+[((101, y), (236.4, y)) for y in (1084.6, 1100.8, 1109.6, 1126.2, 1135, 1151.6, 1160.6, 1177.4, 1186.2, 1203.4, 1212)]
    L += [((x, 1090), (x, 1223.4)) for x in (90.4, 98, 240, 248)]+[((90.4, 1223.4), (248, 1223.4)), ((98, 1216.4), (240, 1216.4))]
    for a, b, y in ((91.2, 97.4, 1125), (247.2, 240.8, 1137.4)):
        n = round((1217-y)/5.55); P = [(b if k % 2 else a, 1222.6-(1222.6-y)*(1-k/n)) for k in range(n+1)]; L += list(zip(P, P[1:]))
    P = [(97.4+142.8*k/26, 1216.8 if k % 2 == 0 else 1222.8) for k in range(27)]; L += list(zip(P, P[1:])); lijn = unary_union([LineString(l).buffer(.32, cap_style=2) for l in L]).intersection(max(delen(vlak_), key=lambda q: q.area).buffer(-.3))
    for q in delen(lijn): plaatje(g, q, .35, -1.05, ZWART)


def fig_18(g):
    """Het mozaïek van 17 van dichtbij: elk steentje apart, met een gerafelde rand."""
    X = [('n', i, 801.4+3.86*i, 3.86) for i in range(7)]+[('w', i, 828.5+3.85*i, 3.85) for i in range(14)]+[('n', i, 882.5+3.85*i, 3.85) for i in range(7)]+[('w', i, 909.2+3.88*i, 3.88) for i in range(14)]+[('n', i, 963.1+3.9*i, 3.9) for i in range(7)]+[('b', i, 990+2.95*i, 2.95) for i in range(4)]+[('z', 0, 1001.6, 4.4)]+[('t', i, 1005.4+3.93*i, 3.93) for i in range(5)]+[('r', 0, 1024, 4.6)]
    X.insert(0, ('w', 13, 797.5, 3.86)); X = [('w', 12-i, 793.6-3.86*i, 3.86) for i in range(3)][::-1]+X
    Y = [('w', 9+i, 1099.8+3.75*i, 3.75) for i in range(5)]+[('n', i, 1118.6+3.86*i, 3.86) for i in range(7)]+[('w', i, 1145.6+3.74*i, 3.74) for i in range(14)]+[('n', i, 1198.1+3.86*i, 3.86) for i in range(7)]+[('b', i, 1224.6+2.75*i, 2.75) for i in range(4)]+[('z', 0, 1235.6, 2.7)]+[('t', i, 1239+3.88*i, 3.88) for i in range(5)]+[('r', 0, 1257.6, 4.4)]
    D, R = armkruis(), ruitkruis(); tand = lambda q, a: 5-round(abs((q-a+15.35) % 30.7-15.35)/3.84)
    def kleur(i, j):
        k, a, x, _ = X[i]; r, b, y, _ = Y[j]
        if 'r' in (k, r): return Z_
        if k == 't' or r == 't': return W_ if (k == 't' and 5-a <= tand(y, 1115.6)) or (r == 't' and 5-b <= tand(x, 817.3)) else Z_
        if 'z' in (k, r): return Z_
        if 'b' in (k, r): return W_
        if k == r == 'n': return W_ if KRUISJE[b][a] == '#' else Z_
        if k == r == 'w': return W_ if (R if (x < 885) == (y > 1140) else D)[b][a] == '#' else Z_
        return Z_
    vak = Polygon([(783, 1261), (783, 1253.4), (789, 1252), (789, 1231), (797, 1231), (800, 1212), (806, 1210), (807, 1200), (817, 1199), (818, 1191), (822, 1184), (826, 1172), (830, 1164), (838, 1156), (846, 1146), (853, 1141), (862, 1134), (870, 1126), (876, 1118), (880, 1108), (889, 1107), (898, 1101), (908, 1100), (908, 1105.5), (934, 1105), (945, 1102), (961, 1105.5), (961, 1101), (988.4, 1099), (988.4, 1106), (1000, 1106), (1001, 1105), (1011, 1101), (1016, 1104), (1022, 1105), (1022, 1100), (1027, 1100), (1027, 1261)])
    steentjes(g, [(x, s) for _, _, x, s in X], [(y, s) for _, _, y, s in Y], kleur, vak, t=0, d=2.6, voeg=.13)
    for q in delen(vak.intersection(box(782, 1098, 1026.2, 1259.7)).buffer(-1.2, join_style=2)): bed(g, q)


# ---- 19, 21, 22: gangen ----
def fig_19(g):
    """Gang met vakken die door smalle banen aan elkaar hangen."""
    v = box(80, 1279, 433, 1351.6); m = 1315.4; baan = [box(80, m-2.5, 433, m+2.5)]+[box(x-2.8, 1279, x+2.8, 1351.6) for x in (130, 190.4, 239.4, 289, 350, 410.7)]
    baan += [box(97.6, 1294.4, 161.4, 1336.4), box(218.4, 1294.4, 261.2, 1336.4)]+[box(x-10.7, m-10.3, x+10.7, m+10.3) for x in (190, 289, 410.5)]+[scale(Point(350, m).buffer(1, 32), 35, 20.7)]; p = unary_union(baan).intersection(v)
    S = [(p.buffer(2.9, join_style=2, mitre_limit=3), R_), (p, W_)]
    for q in (box(104, 1300.4, 155.7, 1330.6), box(224.4, 1300.4, 255, 1330.4)): S += [(q, Z_), (q.buffer(-2.2, join_style=2), G_)]
    ov = scale(Point(350, m).buffer(1, 32), 27.6, 14.4); S += [(ov, Z_), (ov.buffer(-2.2), G_)]
    for x in (190, 289, 410.5): S += [(box(x-4.8, m-4.6, x+4.8, m+4.6), Z_), (box(x-2.7, m-2.5, x+2.7, m+2.5), R_)]
    S += [(box(80, 1279, 433, 1281.4), Z_), (box(80, 1349.2, 433, 1351.6), Z_)]; bed(g, v); inleg(g, v, O_, S)


def fig_20(g):
    """Portaal van de kapel van het kasteel te Anet, van Philibert de l'Orme."""
    W = [box(48.5, 1359, 113.9, 1368), box(104, 1359, 113.9, 1369.8), box(48.5, 1359, 53, 1404), box(45.8, 1463.5, 52.6, 1505), box(154.2, 1359, 259.5, 1367.6), box(154.2, 1359, 164, 1369.8), box(245.7, 1359, 259.5, 1378.6), box(329.4, 1359, 434.4, 1367.8), box(329.4, 1359, 343.7, 1378.6), box(424.9, 1359, 434.4, 1370.8), box(475, 1361, 540.6, 1369), box(475, 1361, 484.6, 1370.8), box(530.8, 1361, 540.6, 1404)]
    nis = Point(514.3, 1435).buffer(36.3, 32); W.append(Polygon([(531, 1404), (540.6, 1402), (551, 1408), (557, 1418), (560.2, 1435), (559, 1450), (553, 1466), (549, 1480), (549, 1490), (553, 1506), (531, 1506)]).difference(nis).difference(box(520, 1407, 535, 1465.6)))
    w = unary_union(W); muur_56(g, w); v = unary_union([box(52.6, 1367.6, 531, 1500), box(113.9, 1369.7, 154.2, 1372), box(259.5, 1378, 329.4, 1380), box(434, 1370, 475, 1372), nis.intersection(box(530, 1405, 552, 1466)), Point(69, 1434).buffer(34, 32).intersection(box(30, 1404, 60, 1463.5))]).difference(box(113.9, 1360, 154.2, 1369.7)).difference(box(259.5, 1360, 329.4, 1378.5)).difference(box(434.4, 1360, 475, 1370.7)).difference(w); S = [(v, W_)]
    for x0, x1, a0, a1, L, cx, dy, open_ in ((71.6, 194.5, 83.2, 182.4, (87.5, 101.8, 163.6, 178), 132.7, 0, 0), (231.8, 354.5, 244.9, 342.6, (249.6, 262.6, 324.4, 337.5), 293.3, .4, 1), (393.2, 515.8, 404.6, 503.5, (409.6, 422.6, 484.8, 498.4), 453.9, 1.2, 0)):
        S += [(box(x0, 1386.8+dy, x1, 1482.6+dy), Z_), (box(a0, (1386.8 if open_ else 1398.4)+dy, a1, 1471.2+dy), W_), (box(L[0], 1402.8+dy, L[3], 1466+dy), W_)]; cy = 1434.3+dy
        if open_: S.append((box(a0, 1386.8+dy, a1, 1398.4+dy), W_))
        for a, b in (L[:2], L[2:]): S += [(box(a, 1402.8+dy, b, 1466+dy), Z_), (box((a+b)/2-2.3, 1407.4+dy, (a+b)/2+2.3, 1461.2+dy), W_)]
        S += [(unary_union([box(cx-21.2, cy-20.5, cx+21.2, cy+20.5)]+[Point(cx+i*20.6, cy+j*20.3).buffer(11, 20) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))]), Z_), (cirkel(cx, cy, 15.5), W_)]
    for a, b, c0, c1 in ((195, 231.4, 210, 217), (355, 392.7, 370.4, 376.8)): S += [(box(a, 1390, b, 1480), W_), (box(c0, 1398, c1, 1471.6), Y_)]
    for x, y in ((62.6, 1378.6), (203.5, 1378.3), (225.1, 1378.3), (362.9, 1378.7), (384.6, 1378.7), (522.9, 1379.4), (62.8, 1491.4), (201.5, 1490.8), (223.7, 1490.8), (361.8, 1491.6), (383.5, 1491.6), (523.2, 1492.4)): zuil_56(g, x, y, 9.2, 10.9, 10.9, 24)
    bed(g, v); inleg(g, v, None, S); plaatje(g, box(45.8, 1500.2, 549, 1509.6).difference(unary_union([w, *(box(a, 1478, b, 1503) for a, b in ((51, 74), (190, 235), (350, 395), (512, 535)))])), 4, -4.2, N)


def fig_21(g):
    """Gang met winkelhaken om een rechthoek."""
    v = box(757, 1274.4, 1023, 1370.4); S = [(box(757, 1274.4, 1023, 1277.8), Z_), (box(757, 1367, 1023, 1370.4), Z_)]; k = lambda q, b: q.buffer(-b, join_style=2, mitre_limit=5)
    for dx, dy in ((0, 0), (131.6, 2.2)):
        for P in ([(779.4, 1283), (822.6, 1283), (822.6, 1302.4), (799, 1302.4), (799, 1319.6), (779.4, 1319.6)], [(826.5, 1283.2), (870, 1283.2), (870, 1320.2), (851, 1320.2), (851, 1302.4), (826.5, 1302.4)], [(779.4, 1323), (799, 1323), (799, 1341.8), (822.6, 1341.8), (822.6, 1360.8), (779.4, 1360.8)], [(851, 1324), (870, 1324), (870, 1361.2), (826.5, 1361.2), (826.5, 1341.8), (851, 1341.8)], [(800.6, 1304.6), (848.2, 1304.6), (848.2, 1339.4), (800.6, 1339.4)]):
            q = translate(Polygon(P), dx, dy); S += [(q, Z_), (k(q, 2.4), W_), (k(q, 3.8), G_ if len(P) == 6 else O_)]
    for a, b, y0, y1, h in ((740, 772.5, 1283, 1360, 5), (875.8, 904.6, 1284.6, 1362, 5), (1008, 1040, 1286, 1363.6, 5)): q = box(a, y0, b, y1); S += [(q, W_), (k(q, h), Z_), (k(q, h+2.4), R_)]
    bed(g, v); inleg(g, v, Y_, S)


def fig_22(g):
    """Gang met vakken, ruiten en rondjes op drie assen."""
    v = box(692, 1390.6, 960, 1492.2); S = [(box(692.6, 1396, 958.6, 1487.4), Z_)]; sch = lambda q, cx, cy: q.difference(Point(cx, cy).buffer(6.7, 16))
    for a, b in ((695.4, 714), (759.6, 777.8), (872, 891.4), (937, 956)): S.append((box(a, 1398.8, b, 1484.6), Y_))
    for x0, x1 in ((717, 756.2), (804.6, 846.4), (895, 933.8)):
        x = (x0+x1)/2; y = 1441.8; S += [(box(x0, 1398.8, x1, 1417.2), W_), (box(x0, 1466.2, x1, 1484.6), W_), (box(x0, 1420.6, x1, 1462.8), W_)]
        for cy in (1408, 1475.4): S += [(cirkel(x, cy, 4.9), R_), (sch(box(x-14.8, cy-5, x-4, cy+5), x, cy), G_), (sch(box(x+4, cy-5, x+14.8, cy+5), x, cy), G_)]
        h, b = (x1-x0)/2, 21.1; rt = ruit_(x, y, h, b); S += [(rt, Z_), (rt.buffer(-1.5, join_style=2, mitre_limit=5), O_), (cirkel(x, y, 7.4), G_), (cirkel(x, y, 4.8), W_)]
        S += [([Polygon([(x+i*(h-1.6), y+j*(b-1.6)), (x+i*5.4, y+j*(b-1.6)), (x+i*(h-1.6), y+j*5.6)]) for i in (-1, 1) for j in (-1, 1)], R_)]
    for x0, x1 in ((781, 800.8), (850.2, 869)):
        x, y = (x0+x1)/2, 1441.8; S += [(box(x0, 1398.8, x1, 1417.2), W_), (box(x0, 1466.2, x1, 1484.6), W_), (box(x0, 1420.6, x1, 1462.8), W_), (cirkel(x, y, 4.9), R_)]
        S += [([box(x-5.1, cy-4.9, x+5.1, cy+4.9) for cy in (1408, 1475.4)]+[sch(box(x-5.1, y-16.8, x+5.1, y-4), x, y), sch(box(x-5.1, y+4, x+5.1, y+16.8), x, y)], G_)]
    bed(g, v); inleg(g, v, W_, S)


@blad(B_56, 'Vloerverdelingen', (12, 58), 1575, 1)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9, fig_10, fig_11, fig_12, fig_13, fig_14, fig_15, fig_16, fig_17, fig_18, fig_19, fig_20, fig_21, fig_22): f(g)
