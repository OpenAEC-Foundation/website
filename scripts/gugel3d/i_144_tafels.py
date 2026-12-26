"""Gugel, plaat IV.6: tafels en banken. Een vierkante, een langwerpige en twee ronde tafels, een stoel, een bank met zijstukken en een kerkbank."""
from i_59_verschillende_vloeren import *

B_144 = '178L'


# ---- Timmerwerk: een stuk hout met de nerf in de lengte en afgeschuinde kanten die op een stuit eindigen ----
def helften(q):
    """Verdeel een vorm in stukken zonder gaten, altijd minstens twee, zodat het geheel een plank met een doorgaande nerf wordt."""
    r = [d for d in zonder_gaten(q) if d.area > .15]
    if len(r) != 1: return r
    x0, y0, x1, y1 = r[0].bounds; m = (x0+x1)/2 if x1-x0 > y1-y0 else (y0+y1)/2
    return [d for h in ((box(x0-1, y0-1, m, y1+1), box(m, y0-1, x1+1, y1+1)) if x1-x0 > y1-y0 else (box(x0-1, y0-1, x1+1, m), box(x0-1, m, x1+1, y1+1))) for d in delen(r[0].intersection(h)) if d.area > .1]


def hout_(g, v, u1, u0, kanten=(), f=3., rug=0, ri=None, mat=N, gaten=()):
    """Een stuk hout met de omtrek `v` tussen de vlakken u1 (voor) en u0 (achter). `kanten` = [(p, q[, einden]), ...] zijn de lijnstukken op de omtrek
    die over `f` zijn afgeschuind, met `rug` ook aan de achterkant; einden: s een stuit, d door tot het eind, m in verstek. `ri` = twee punten in de richting van de nerf."""
    v = g.vorm(v).buffer(0)
    for a in gaten: v = v.difference(g.vorm(a))
    (ax, ay), (bx, by) = ri or ((kanten[0][0], kanten[0][1]) if kanten else ((0, 0), (1, 0))); l = math.hypot(bx-ax, by-ay); c, s = (bx-ax)/l, (ay-by)/l; o = v.centroid; O = (o.x, g.H-o.y)
    T = lambda x, y: ((x-O[0])*c+(g.H-y-O[1])*s, -(x-O[0])*s+(g.H-y-O[1])*c); lok = lambda q: Polygon([T(*p) for p in q.exterior.coords], [[T(*p) for p in i.coords] for i in q.interiors])
    V = unary_union([lok(d) for d in delen(v)]); los, D = [], []
    for p, q, *e in kanten:
        e = (e[0] if e else 'ss'); p, q = T(*p), T(*q); k = 1 if abs(p[0]-q[0]) < abs(p[1]-q[1]) else 0        # k: 0 loopt langs de nerf, 1 dwars
        if p[k] > q[k]: p, q, e = q, p, e[::-1]
        a, b, w = p[k], q[k], (p[1-k]+q[1-k])/2; m = Point(*(((a+b)/2, w+.6) if not k else (w+.6, (a+b)/2))); z = 1 if V.buffer(.05).contains(m) else -1; P = lambda s_, t: (s_, w+z*t) if not k else (w+z*t, s_)
        A, B = {'s': (0, f), 'd': (0, 0), 'm': (f, 0)}[e[0]], {'s': (0, f), 'd': (0, 0), 'm': (f, 0)}[e[1]]                # inspringen van de binnenste en de buitenste lijn
        stuk = [(Polygon([P(a+A[0], f), P(b-B[0], f), P(b-B[1], 0), P(a+A[1], 0)]), -z, w+z*f, 1-k)]
        if e[0] == 's': stuk.append((Polygon([P(a, f), P(a+f, 0), P(a, 0)]), 1, a, k))
        if e[1] == 's': stuk.append((Polygon([P(b, f), P(b-f, 0), P(b, 0)]), -1, b, k))
        for d, h, nul, as_ in stuk: D.append((d.buffer(0), h, nul, as_)); los.append(d.buffer(.004, join_style=2))
    R = lambda d: [round(w, 2) for p in list(d.exterior.coords)[:-1] for w in p]; W = V.difference(unary_union(los)) if los else V; uit = [[mat, 0, round(-u1, 2), round(-u0, 2), R(d)] for d in helften(W.simplify(.02))]
    for d, h, nul, as_ in D: uit.append([mat, 0, round(-u1-h*nul, 3), round(-u0+(h*nul if rug else 0), 3), R(d if d.exterior.is_ccw else Polygon(d.exterior.coords[::-1])), h, -h if rug else 0, as_])
    for i, e in enumerate(uit): e += [round((i+1)*1e-7, 8)]*2 if len(e) == 5 else []             # elk stuk een eigen, onmerkbare helling: zo blijft het geheel een plank en wordt het niet nog eens opgedeeld
    g.b.d.append({'g': uit, 'n': 1, 'm': [round(q, 5) for q in (c, 0, -s, O[0], 0, 1, 0, 0, s, 0, c, O[1])]})


def lat_(g, A, B, b, u1, u0, V=(), f=3., rug=1, knip=None, mat=N, eind='ss'):
    """Een rechte balk van A naar B, b breed; `V` = [(van, tot), ...] zijn de stukken van de lengte (0 tot 1) waar beide kanten zijn afgeschuind."""
    l = math.dist(A, B); nx, ny = -(B[1]-A[1])/l*b/2, (B[0]-A[0])/l*b/2; P = lambda t, k: (A[0]+(B[0]-A[0])*t+k*nx, A[1]+(B[1]-A[1])*t+k*ny); v = Polygon([P(0, 1), P(1, 1), P(1, -1), P(0, -1)])
    hout_(g, v if knip is None else v.intersection(g.vorm(knip)), u1, u0, [(P(a, k), P(e, k), eind) for a, e in V for k in (1, -1)], f, rug, (A, B), mat)


def rol_144(g, A, B, u, P, mat=N):
    """Draaiwerk om de as van A naar B (x, y) op diepte u; P = [(afstand vanaf A, straal), ...], een lijst daarin vloeit."""
    q = omtreklijn([[(b, a) for a, b in w] if isinstance(w, list) else (w[1], w[0]) for w in P]); l = math.dist(A, B); c, s = (B[0]-A[0])/l, (A[1]-B[1])/l; d = [(0, q[0][1]), *q, (0, q[-1][1])]; d = [e for i, e in enumerate(d) if not i or math.dist(e, d[i-1]) > .01]
    g.b.d.append({'g': [[mat, 6, 0, round(-u, 2), [round(v, 2) for r, t in d for v in (max(r, 0), t)]]], 'm': [round(s, 5), 0, round(c, 5), round(A[0], 2), 0, 1, 0, 0, round(-c, 5), 0, round(s, 5), round(g.H-A[1], 2)]})


def ruimte_(g, m, doe):
    """Teken `doe` en zet het geheel met de matrix m neer; draaien, spiegelen en schalen mag."""
    w = Bouw(); w.X = 9e3; doe(Gevel(w, g.H)); g.b.d += [{'g': [e], 'm': [round(v, 5) for v in m]} for e in w.d]


def kwartslag(g, x0, X, U, doe, kant=1, ky=1., dy=0.):
    """Een stuk dat van opzij getekend is haaks op het vlak: de plaatmaat x0 komt op diepte U en loopt naar achteren, het voorvlak wijst naar links (kant -1) of rechts (1) en ligt op x = X."""
    ruimte_(g, (0, -kant, 0, X, 1, 0, 0, -U-x0, 0, 0, ky, dy), doe)


def groefwerk(g, v, u, naam, vak, d=1.2, diep=4., rand=.6, binnen=None, extra=(), **k):
    """Een plank met ingesneden lijnen die uit de plaat zijn overgetrokken: de bovenste d mm zijn bij de lijnen weggesneden, `extra` zijn openingen door en door."""
    v = g.vorm(v); L = unary_union(lijnwerk(g.k, naam, vak, **{'klein': .8, 'sluit': .15, **k})).intersection(v.buffer(-rand)); L = L if binnen is None else L.intersection(g.vorm(binnen))
    for e in extra: v = v.difference(g.vorm(e))
    hout_(g, v, u-d, u-diep); hout_(g, v.difference(L), u, u-d)


def silh(P, c):
    """Een symmetrische omtrek uit de linkerhelft (van boven naar beneden) om de as c."""
    p = pad(P) if isinstance(P, str) else P; return Polygon(p+[(2*c-x, y) for x, y in p[::-1]]).buffer(0)


# ---- 1: vierkante tafel op een kruis van schoren ----
C1, U1 = 341.5, -200.


@van(HOUT)
def fig_1(g):
    c, u, k = C1, U1, math.sqrt(2); D = lambda x: c+(x-c)*k                      # de schoren staan in de diagonaal
    doos(g, c-196.5, c+196.5, -u-196.5, -u+196.5, 212, 'r2 r1+1.2 k2.4+1 r2.4 k2.4-1 r.4-1')
    L = '163,211 163,214 V172,219.5 175,220 S183,226 186,226 187,223.5 189.5,223.5 192,230'
    for i, h in enumerate((45, -45)):
        def ligger(h_, i=i):
            p = [(D(x), y) for x, y in pad(L)]; v = Polygon(p+[(2*c-x, y) for x, y in p[::-1]]).buffer(0); hout_(h_, v.difference(box(c-6, 211 if i else 220, c+6, 220.2 if i else 231)), u+6, u-6, [((D(a), 230), (D(b), 230)) for a, b in ((192, 248), (283, 326), (357, 400), (435, 491))], 2.6, 1, ((0, 0), (1, 0)))
        om_54(g, c, u, (h,), ligger)

    def arm(h):                                                                    # een kwart: schoor onder, schoor boven en het gezaagde plaatje ertussen
        lat_(h, (D(211), 436), (D(342), 305), 12.7, u+6, u-6, [(.12, .4), (.47, .8)], 2.6, 1, (0, 0, D(333), 430.5)); lat_(h, (D(264), 224), (D(340), 300), 12.7, u+6, u-6, [(.18, .66)], 2.6, 1, (0, 229.6, D(333), 999))
        hout_(h, Polygon(pad('335,282 315,282 S316,291 T1.6:315,303 316,303 S315,318 316,322 335,322')).buffer(0), u+2.5, u-2.5, ri=((0, 0), (0, 1)))
    om_54(g, c, u, (45, 135, 225, 315), arm)
    post_(g, c, u, 8, [(13.2, 229.5), (13.2, 237), (10.2, 240), (10.2, 276), (13.2, 280), (13.2, 329), (10.8, 332.5), (12, 334), (12, 338), (9.4, 341), (9.4, 346)])
    for a in range(8): om_54(g, c, u, (a*45,), lambda h: hout_(h, (c-2.6, 244, c+2.6, 272), u+10.9, u+9, [((c-2.6, 244), (c-2.6, 272), 'mm'), ((c+2.6, 244), (c+2.6, 272), 'mm'), ((c-2.6, 244), (c+2.6, 244), 'mm'), ((c-2.6, 272), (c+2.6, 272), 'mm')], .9))
    gedraaid(g, c, u, [(9.4, 345), [(9.2, 346), (7.6, 351), (8.4, 356)], ('t', 356, 361, 10.4), [(8.6, 361), (7.6, 367), (4, 374), (0, 377.5)]], mat=HOUT)

    def voet(h, half):                                                             # een regel van het voetraam met de koppen van de dwarsregels
        hout_(h, (c-half, 430, c+half, 448.5), u+155.5, u+137.5, [((c+s*a, y), (c+s*b, y)) for s in (-1, 1) for a, b in ((18, 114),) for y in (430, 448.5)], 4, 1)
        for s in (-1, 1):
            x = c+s*146.5; h.vlak((x-9, 430, x+9, 448.5), u+159, -u-155, N); stomp(h, (x-9, 430, x+9, 448.5), u+159, 3, 3); h.knop(x, 439.2, 5, 'k3+2.6 r2', u+162, N)
            for a in range(8): t = math.radians(a*45); bol(h, x+5.4*math.sin(t), 439.2-5.4*math.cos(t), 1.1, 2.4, 2.4, a*45, 1.1, u+161, 1)
    om_54(g, c, u, (0, 180), lambda h: voet(h, 155.5)); om_54(g, c, u, (90, 270), lambda h: voet(h, 137.3))
    for sx in (-1, 1):
        for d in (-1, 1): gedraaid(g, c+sx*146.5, u+d*146.5, [(9, 448), (9, 450), ('t', 450, 454, 10.6), (7.4, 455), [(7.2, 456.5), (9.2, 460), (8.6, 463), (7, 468)]], mat=HOUT)


@van(HOUT)
def fig_1a(g):
    """De hoek van het voetraam van boven gezien: twee regels half over elkaar, met hun koppen en de schoor in de diagonaal."""
    a = lambda p, q: ((p, q),)
    hout_(g, [(784, 803.5), (926, 803.5), (926, 839), (784, 839)], 0, -17, [((892, 803.5), (926, 803.5), 'sd'), ((892, 839), (926, 839), 'sd')], 6)
    for v in ((797.5, 714, 834, 803.2), (797.5, 839.3, 834, 849)): hout_(g, v, 0, -34, [((797.5, 714), (797.5, 748), 'ds'), ((834, 714), (834, 748), 'ds')] if v[1] < 800 else [], 6, 0, ((0, 0), (0, 1)))
    g.vlak((797.5, 800, 834, 842), -17.4, 34)
    kop_ = lambda h: (romp(h, 0, 4, [(12, H_(h, 12.5)), (14, H_(h, 12)), (18, H_(h, 8)), (18, H_(h, 0))], N), h.b.d.append([N, 6, 0, 0, [0, 12, 10.5, 12, 10.5, 13.5, 8.6, 16, 8, 19, 6, 21.6, 3, 23, 0, 23.4]]))
    ruimte_(g, (0, 0, -1, 797.5, 0, 1, 0, 18, -1, 0, 0, g.H-821.2), kop_); ruimte_(g, (1, 0, 0, 815.7, 0, 1, 0, 18, 0, 0, -1, g.H-839), kop_)
    r = math.sqrt(.5); schuin = lambda h: hout_(h, [(0, H_(h, 0)), (94, H_(h, 66)), (94, H_(h, 36)), (43, H_(h, 0))], 17.4, -17.4, [((22, H_(h, 15.5)), (94, H_(h, 66)), 'sd')], 5, ri=((0, H_(h, 0)), (94, H_(h, 66))))
    ruimte_(g, (r, r, 0, 817, 0, 0, -1, -.3, r, -r, 0, g.H-822), schuin)


def H_(h, z): return h.H-z                                                         # een hoogte z boven de oorsprong van een eigen vlak


def post_(g, c, u, n, P, draai=0, mat=N):
    """Een veelhoekige stijl met de nerf in de lengte: P = [(afstand van de zijde tot de as, y), ...] van boven naar beneden, een derde getal is de diepte van een groef in elke zijde tot het volgende punt."""
    k = 1/math.cos(math.pi/n); hoek_ = lambda r, a: (c+r*math.sin(math.radians(a)), -u-r*math.cos(math.radians(a)))
    for a, b in zip(P, P[1:]):
        if b[1]-a[1] < .02: continue
        if abs(a[0]-b[0]) > .02: romp(g, c, n, [a[:2], b[:2]], mat, draai, u); continue
        r = a[0]; v = []
        for i in range(n):
            h = draai+i*360/n; v.append(hoek_(r*k, h-180/n))
            if len(a) > 2: s = r*math.tan(math.pi/n)*.62; q = lambda x, d: (c+(r-d)*math.sin(math.radians(h))+x*math.cos(math.radians(h)), -u-(r-d)*math.cos(math.radians(h))+x*math.sin(math.radians(h))); v += [q(-s, 0), q(0, a[2]), q(s, 0)]
        g.zet(mat, 2, round(g.H-b[1], 1), round(g.H-a[1], 1), [round(w, 2) for p in v for w in p])


def wit_(blad_, naam, vak, zaden, cellen=((0, 0),), om=False, op=False, groei=.35, klein=1.5, glad_=.5, niveau=.5):
    """Openingen die uit de plaat zijn overgetrokken: de witte velden om de punten `zaden`, begrensd door de getekende omtrek; `groei` legt de rand op het hart van die lijn."""
    from smeed import bestand, Hek, MAP, F
    alle = bestand(blad_); sleutel = json.dumps(['wit', list(vak), [list(z) for z in zaden], [list(c) for c in cellen], om, op, groei, klein, glad_, niveau])
    if alle.get(naam, {}).get('eis') != sleutel:
        from scipy import ndimage as nd
        from skimage.measure import find_contours
        X, Y = [c[0] for c in cellen], [c[1] for c in cellen]; h = Hek(blad_, (vak[0]-4+min(X), vak[1]-4+min(Y), vak[2]+4+max(X), vak[3]+4+max(Y)), (0, 0)); a = nd.gaussian_filter(h.gemiddeld([(0, 0, 0)] if len(cellen) == 1 and not om and not op else [(*c, 0) for c in cellen] if not om and not op else list(cellen), vak, om, op), glad_*F/2); l, _ = nd.label(a < niveau); uit = []
        for z in zaden:
            j, i = int((z[1]-vak[1]+2)*F), int((z[0]-vak[0]+2)*F); m = l == l[j, i]
            if not l[j, i]: raise SystemExit(f'{blad_} {naam}: op {z} staat een lijn')
            q = np.pad(nd.gaussian_filter(m.astype(float), .6), 1); r = sorted((Polygon([(vak[0]-2+(x-.5)/F, vak[1]-2+(y-.5)/F) for y, x in c]).buffer(0) for c in find_contours(q, .5) if len(c) > 8), key=lambda d: -d.area); v = r[0]
            for d in r[1:]: v = v.difference(d) if d.area > klein else v
            uit += [d for d in delen(v.buffer(groei).buffer(-.3).buffer(.3).simplify(.07)) if d.area > klein]
        alle[naam] = {'eis': sleutel, 'v': [[[round(v, 2) for xy in list(e.coords)[:-1] for v in xy] for e in (d.exterior, *d.interiors)] for d in uit]}; MAP.mkdir(exist_ok=True); (MAP/f'{blad_}.json').write_text(json.dumps(alle, separators=(',', ':'))+'\n', encoding='utf-8', newline='\n')
    p = lambda v: list(zip(v[::2], v[1::2])); return [Polygon(p(d[0]), [p(i) for i in d[1:]]).buffer(0) for d in alle[naam]['v']]


# ---- 2: langwerpige tafel op twee gekruiste schragen ----
C2 = 826.5


def lelie_144(c, y, k=1):
    """De ingesneden lelie: een spits blad tussen twee krullen; k = -1 staat ondersteboven."""
    L = [[(c, y-18.5), (c-5, y-10), (c-11.5, y-5.5), (c-18, y-2.5), (c-20.2, y+4), (c-17, y+10.5), (c-11, y+11.5), (c-7, y+7.5), (c-9.5, y+3.2), (c-13.5, y+5)]]
    q = [LineString(vloei(p, 5)).buffer(.85, quad_segs=3) for p in L]; q += [scale(d, -1, 1, origin=(c, y)) for d in q]; q = unary_union(q); return q if k > 0 else scale(q, 1, -1, origin=(c, y))


def tafel_2(g, half=0):
    """De tafel van het hoofdeinde gezien; met `half` alleen wat achter de lengtedoorsnede ligt, met de afgebroken bladen."""
    c = C2; vak = box(c, 0, 9e3, 9e3) if half else box(0, 0, 9e3, 9e3); K = lambda v: g.vorm(v).intersection(vak); L = 292; kant = lambda V: [k for k in V if not half or min(k[0][0], k[1][0]) >= c-.1]
    x0, x1 = (c, c+159) if half else (c-159, c+159)
    if half:
        prof = [(0, 201), (0, 205), (1.6, 208.4), (3.2, 208.6), (3.2, 211.2)]; g.zet(N, 1, x0, x1-3, rond(Polygon([(d, g.H-y) for d, y in [*prof, (97, 211.2), (96, 206), (98, 201)]])))
    else: doos(g, c-155.8, c+155.8, 3.2, L-3.2, 211.2, 'r2.4 k2.6+3.2 r3.6 k1.6-1.4')
    hoofd = silh('678.5,211.4 678.5,235 798,235 T1.2:803,235 T1.6:811,235 T1.2:815,235', c)
    T = silh('718,232 721,235 B733,247,741,257,745,261 751,262.5 757,262 V755,268 B756,281,768,290,779,295 B791,301,794,309,792,320 800,331 808.5,341.5 796.5,356 B798,368,792,379,777,389 B764,396,757,404,758,413 755,418 745,418.5 706,467', c)
    top, onder = silh('757,230 826.5,311.6', c), silh('826.5,364 742,467', c); T = T.difference(top).difference(onder)
    ruit_1 = Polygon([(c, 311.6), (842, 332), (848.5, 341.5), (c, 364), (811, 346), (804.5, 341.5)]); A = T.intersection(box(0, 0, c, 341.5).union(box(c, 341.5, 9e3, 9e3))).union(T.intersection(ruit_1)).buffer(.01).buffer(-.01); B = T.difference(A)
    pen = box(c-8.5, 331, c+8.5, 351)
    for i, d in enumerate([29] if half else [29, L-44]):
        v, a = -d, -d-15                                                           # voor- en achterkant van de schraag
        for q, ri in ((A, ((757, 235), (905, 467))), (B, ((896, 235), (748, 467)))): hout_(g, K(q.difference(pen)), v, a, (), ri=ri)
        hout_(g, K((689, 211.4, 964, 234.9)), v, a, ri=((0, 0), (1, 0)))
        o = -d+14 if not i else a; hout_(g, K(hoofd.difference(lelie_144(c, 226))), o, o-14, kant([((s*140+c, 235), (s*56+c, 235)) for s in (-1, 1)]), 4, 0, ((0, 0), (1, 0)))
        krul_ = unary_union([scale(LineString(vloei([(c-14.5, 228), (c-16, 223), (c-10.5, 219.8), (c-4.5, 222), (c-3, 228), (c-7, 230), (c-9.5, 227)], 5)).buffer(1.1, quad_segs=3), s, 1, origin=(c, 0)) for s in (1, -1)])
        # de gevulde driehoeken met ingesneden lelies en doorboorde gaatjes
        boven, beneden = silh('752,235 826.5,319', c), silh('826.5,356 766,434', c); gat = lambda x, y, r: Point(x, y).buffer(r, quad_segs=5); ruitje = lambda y: Polygon([(c, y-5), (c+5, y), (c, y+5), (c-5, y)])
        for w, L_, G in ((boven, lelie_144(c, 265.5), (gat(c, 266, 3), ruitje(283.5), gat(c, 295, 2.6))), (beneden, lelie_144(c, 410, -1), (ruitje(387), gat(c, 405, 2.4), gat(789.5, 427, 2.4), gat(863.5, 427, 2.4)))):
            q = w.difference(unary_union(G)); hout_(g, K(q), v-5.2, a+4, ri=((0, 0), (0, 1))); hout_(g, K(q.difference(L_)), v-4, v-5.2, ri=((0, 0), (0, 1)))
        hout_(g, K((763, 434.2, 890, 455)), v-3, a+3, ri=((0, 0), (1, 0)))
    b0, b1 = (44, 109) if half else (44, L-44)                                     # de doorgaande regel met zijn pennen
    g.zet(N, 1, *((c, c+7.5) if half else (c-7.5, c+7.5)), rond(Polygon([(b0, g.H-y) for y in (329,)]+[(b1, g.H-329), (b1, g.H-351), (b0+24, g.H-351), (b0+20, g.H-348), (b0+16, g.H-350.4), (b0+11, g.H-348), (b0+6, g.H-351), (b0, g.H-351)])))
    for s, d in ((1, 44),) if half else ((1, 44), (-1, L-44)):
        w = [(0, 331), (-19, 331), (-26, 331), (-31, 335.5), (-35, 341), (-31, 346.5), (-26, 351), (0, 351)]; g.zet(N, 1, *((c, c+8) if half else (c-8, c+8)), rond(Polygon([(d+s*x, g.H-y) for x, y in w]).buffer(0)))
        g.vlak(K((c-17, 336.4, c+17, 345)), -d+s*21.8 if s > 0 else -d-15.3, d-15.3 if s > 0 else d+21.8)
    for s in (1,) if half else (-1, 1):                                            # de onderste langsregels, ingelaten in de buitenkant van de poten
        v = Polygon([(c+s*x, y) for x, y in ((83.5, 423), (90, 419.6), (106.5, 440), (100, 444.6))]).buffer(0)
        for d in delen(v): g.zet(N, 0, 29.5, 146 if half else L-29.5, rond(Polygon([(x, g.H-y) for x, y in d.exterior.coords])))


@van(HOUT)
def fig_2(g):
    tafel_2(g); ruimte_(g, (0, 1, 0, 558, 1, 0, 0, -C2, 0, 0, 1, 0), lambda h: tafel_2(h, 1))


# ---- 3: ronde tafel met zeskante stijl op drie poten ----
C3, U3 = 343.6, -128.


def tafel_3(g):
    c, u, k = C3, U3, 1/math.cos(math.pi/6); X = lambda x: c-(c-x)*k               # twee poten staan 30 graden naar voren
    gedraaid(g, c, u, [(127, 500), (127.6, 500.5), (127.6, 503), (126.8, 503.6), (126.8, 505.6), (127.6, 506.2), (127.6, 508.6), (126.6, 509.4)], mat=N)
    ligger = Polygon(pad('238.6,509.6 238.6,513 A243,513,247,514.8,- 249,513.6 277,513.6 S283,520.8 352,520.8 352,509.6')).buffer(0)
    om_54(g, c, u, (0, 90, 180, 270), lambda h: (hout_(h, ligger.intersection(box(0, 0, c-.1, 999)), u+6, u-6, [((286, 520.8), (324, 520.8))], 2.2, 1, ((0, 0), (1, 0))), lat_(h, (292, 513.5), (342, 563.5), 13, u+5.5, u-5.5, [(.32, .74)], 2.6, 1, (0, 520.4, c, 999))))
    post_(g, c, u, 6, [(9.6, 509.5), (9.6, 527), (9.6, 527, 2.6), (9.6, 560), (9.6, 566), (8, 568), (8, 573), (8, 573, 3.4), (8, 615), (8, 619), (9.6, 620), (9.6, 627.5), (12.9, 631), (12.9, 668), (9.2, 671), (9.2, 677), (9.2, 677, 3.6), (9.2, 730), (9.2, 735), (12.9, 739), (12.9, 767), (10, 769.5)])

    def poot(h):
        v = Polygon([(X(229), 749), (X(232), 749), (X(233), 746.8), (c, 746.8), (c, 765), (X(238), 765), (X(233), 762), (X(229), 762)]); hout_(h, v, u+8.5, u-8.5, [((X(a), y), (X(b), y)) for a, b in ((272, 318),) for y in (746.8, 765)], 4, 1, ((0, 0), (1, 0)))
        lat_(h, (X(253), 755), (X(335), 646), 12, u+6, u-6, [(.22, .72)], 2.6, 1, (0, 0, c, 746.6)); gedraaid(h, X(246), u, [(8, 764.8), ('t', 765, 769.6, 8.8), (7.4, 770.4), [(7.4, 771.5), (8.6, 775), (8, 778.5), (6.4, 782.3)]], mat=N)
    om_54(g, c, u, (30, 150, 270), poot)


@van(HOUT)
def fig_3(g): tafel_3(g)


@van(HOUT)
def fig_3a(g):
    """De stijl in doorsnede met de drie poten eronder; tweemaal zo groot."""
    c, y, a = 654, 569, 27.9; Z = lambda r, h: (c+r*math.sin(math.radians(h)), y-r*math.cos(math.radians(h)))
    zes = Polygon([Z(a/math.cos(math.pi/6), 60*i) for i in range(6)]); ster = Polygon([p for i in range(6) for p in [Z(a/math.cos(math.pi/6), 60*i)]+[(lambda x, d, h: (c+(a-d)*math.sin(math.radians(h))+x*math.cos(math.radians(h)), y-(a-d)*math.cos(math.radians(h))+x*math.sin(math.radians(h))))(x, d, 60*i+30) for x, d in ((-9.5, 0), (0, 8.5), (9.5, 0))]])
    g.vlak(zes, -14, 60); g.vlak(ster, 0, 13.7, KOPS)
    for h, l, P in ((270, 80, [(-1, 0), (1.5, 4), (-1.2, 9), (.8, 17), (-1.5, 24), (0, 31)]), (30, 78, [(0, 0), (.6, 10), (-.6, 20), (0, 31)]), (150, 78, [(0, 0), (1, 6), (-.8, 13), (1, 21), (-.5, 31)])):
        s, k = math.sin(math.radians(h)), -math.cos(math.radians(h)); f = lambda r, t: (c+r*s-t*k, y+r*k+t*s); v = Polygon([f(a-.5, 15.8), f(a-.5, -15.8), *[f(l+d, -15.8+t*31.6/31) for d, t in P]]).buffer(0); hout_(g, v, -22, -56, ri=((c, y), f(l, 0)))


@van(HOUT)
def fig_3b(g): ruimte_(g, (-.5, 0, 0, 846.6+.5*C3, 0, 0, .5, -.5*(g.H-782.3), 0, .5, 0, g.H-588+.5*U3), tafel_3)


# ---- 4: ronde tafel met gezaagde poten ----
C4, U4 = 345., -114.
POOT_4 = '345,977.5 332,977.5 V327.5,983 S320.5,989 319.4,993 321,996.6 318,997 318,1014.6 311.2,1015.4 V310.8,1019 314.4,1021.4 S311,1027 301,1033.6 286,1042.6 V281,1050.6 271,1051.2 268,1057 265.6,1057.6 265.6,1064 262.4,1064.8 261.4,1071 256.4,1071.8 256.4,1077.4 284.4,1077.4 S289,1070.6 285,1067.4 285.6,1064.6 299,1064.4 T1.2:301,1058 S306.6,1054 305,1049.6 328,1035.6 334,1033 345,1033'
KLOS_4 = '345,824.4 262.2,824.4 262.2,829 263.6,830 V262.8,834.5 T-2.6:270.4,834.5 275,836.4 275,842 308.6,842 S311,847.6 320,850.6 319.6,856.8 325,857.6 V327.6,861 T-2.6:334.4,861 336,859 345,859'


@van(HOUT)
def fig_4(g):
    c, u, k = C4, U4, 1/math.cos(math.pi/6); X = lambda t: Polygon([(c-(c-x)*k, y) for x, y in pad(t)]).buffer(0).intersection(box(0, 0, c-.1, 9e3))
    gedraaid(g, c, u, [(113.4, 811.6), [(113.6, 812), (114.4, 815), (113.8, 818), (111.4, 819.8)], (109.6, 820.4), (109.6, 822.6), (108.6, 824.3)], mat=N)
    om_54(g, c, u, (30, 150, 270), lambda h: (hout_(h, X(KLOS_4), u+5, u-5, ri=((0, 0), (0, 1))), hout_(h, X(POOT_4), u+5.5, u-5.5, ri=((256, 1077), (345, 1010)))))
    post_(g, c, u, 6, [(8.6, 824.2), (8.6, 891)]); gedraaid(g, c, u, [(9, 890.6), (12, 891.4), [(13.6, 892), (14.4, 893.6), (13.4, 895.4)], (11.6, 896), (11.6, 898.6), (9, 900)], mat=N); post_(g, c, u, 6, [(8.6, 899), (8.6, 905), (9.8, 906), (9.8, 908), (8.6, 909), (8.6, 950)])
    gedraaid(g, c, u, [(9, 949.6), ('t', 950.4, 953, 11.6), (10.4, 953.4), (11.8, 955), (9, 957)], mat=N); post_(g, c, u, 6, [(8.6, 956), (8.6, 971), (9.2, 974), (9.2, 1035.4)]); gedraaid(g, c, u, [(11, 1035), [(14.8, 1037.4), (15.4, 1039.6)], [(14, 1041), (11.6, 1044), (8.4, 1046)], (6.4, 1046.6), [(6.4, 1048), (5, 1051.4), (0, 1053)]], mat=N)


# ---- 5: stoel met een hoge rug ----
C5 = 657.4


def stoel(g, half=0):
    """De stoel van voren; met `half` alleen de rechterhelft, voor de doorsnede."""
    c = C5; vak = box(c, 0, 9e3, 9e3) if half else box(0, 0, 9e3, 9e3); K = lambda v: g.vorm(v).intersection(vak); Z = (1,) if half else (-1, 1); LIG, STA = ((0, 0), (1, 0)), ((0, 0), (0, 1))
    w = 'r1.4 k3+2.6 r4 k2-1.2'; x0, x1 = (c, c+82) if half else (c-82, c+82)     # de zitting
    if half: g.zet(N, 5, [round(v, 1) for v in (c, 153, c+82, 153, c+82, 3, c, 3)], 0, [round(v, 1) for q in [*[(b, g.H-921+a) for a, b in leden(w)], (-3, g.H-921+leden(w)[-1][0]), (-3, g.H-921)] for v in q]); g.vlak((c, 921-leden(w)[-1][0], c+79.5, 921), -5.5, 150.5)
    else: doos(g, x0, x1, 3, 153, 921, w)
    nok = lambda y, X, r=2.6: unary_union([Point(x, y).buffer(r, quad_segs=5) for x in X]); boogjes = (c-14, c, c+14)
    for s in Z:                                                                    # voorpoten, achterpoten en de zijkanten
        m = lambda x: c+s*x; hout_(g, (m(72), 920.4, m(55.4), 1077), -8, -25, [((m(x), 951), (m(x), 1077), 'sd') for x in (72, 55.4)], 3, 1); P = [(d, g.H-y) for d, y in ((126, 920.4), (144.5, 920.4), (150, 1000), (158, 1077), (141, 1077), (133, 1000))]
        g.zet(N, 1, *sorted((round(m(43), 1), round(m(56.4), 1))), rond(Polygon(P)))

        def zij(h, L):                                                             # de zijkant: maten langs het vlak, van voor (0) naar achter
            S = lambda x: (x-854)*L/133; Q = lambda y: 1077-(1079-y)/1.0197; F_ = lambda p: [(S(x), Q(y)) for x, y in p]
            hout_(h, Polygon(F_([(868, 914), (978, 914), (980, 941), (868, 941)])).difference(nok(Q(942.4), [S(x) for x in (912, 924, 936)])), 5, -5, [((S(882), Q(941)), (S(905), Q(941))), ((S(943), Q(941)), (S(968), Q(941)))], 2.6, 1, LIG)
            hout_(h, Polygon(F_([(868, 1036), (988, 1036), (990, 1051), (868, 1051)])), 5, -5, [((S(884), Q(y)), (S(972), Q(y))) for y in (1036, 1051)], 3, 1, LIG)
            for A, B, d in (((868, 951), (985, 1036), 0), ((980, 949), (868, 1036), 1)): lat_(h, *F_([A, B]), 12.4, 4.4-.8*d, -4.4+.8*d, [(.08, .41), (.59, .92)], 2.4, 1, Polygon(F_([(868, 941), (980, 941), (988, 1036), (868, 1036)])))
        i = len(g.b.d); op_vlak(g, (c+64, -8), (c+50, -141), zij)
        if s < 0: g.b.d[i:] = [{'g': [e], 'm': [-1, 0, 0, round(2*c, 1), 0, 1, 0, 0, 0, 0, 1, 0]} for e in g.b.d[i:]]
        krul_ = Polygon([(m(56), 942), (m(20), 942), (m(21), 945), *vloei([(m(27), 945.6), (m(30), 949), (m(35.6), 951)], 5), (m(36), 954.6), *vloei([(m(40), 955), (m(43.4), 958.6), (m(44), 964)], 5), (m(47.4), 964.6), *vloei([(m(47.8), 970), (m(51), 975), (m(52), 982)], 5), (m(56), 984)]).buffer(0); hout_(g, krul_, -12, -21, ri=((m(20), 942), (m(56), 984)))
    hout_(g, K(box(c-56, 920.4, c+56, 942).difference(nok(943.4, boogjes))), -10, -23, kant([((c+s*20, 942), (c+s*52, 942)) for s in Z]), 3, 0, LIG); hout_(g, K((c-56, 1036, c+56, 1051.5)), -10, -23, kant([((c+s*(0 if half else -46), y), (c+46, y), 'ds' if half else 'ss') for s in (1,) for y in (1036, 1051.5)]), 3, 1, LIG)
    g.zet(N, 1, round(c if half else c-44, 1), round(c+44, 1), rond(Polygon([(d, g.H-y) for d, y in ((128, 920.4), (142, 920.4), (142.6, 942), (129.4, 942))]))); g.zet(N, 1, round(c if half else c-44, 1), round(c+44, 1), rond(Polygon([(d, g.H-y) for d, y in ((139, 1036), (152, 1036), (153.4, 1051.5), (140.4, 1051.5))])))

    def rug_(h):                                                                   # de rugleuning, plat getekend: het voorvlak op 0
        for s in Z: m = lambda x: c+s*x; hout_(h, (m(58), 669.5, m(44.6), 910.4), 0, -18.5, [((m(58), 704), (m(58), 910.4), 'sd'), ((m(44.6), 704), (m(44.6), 741)), ((m(44.6), 762), (m(44.6), 848)), ((m(44.6), 868), (m(44.6), 910.4), 'sd')], 3, 1)
        for y0, y1, n0, n1 in ((683, 699.6, 1, 1), (744.6, 760, 1, 0), (848, 865.6, 0, 1)):
            q = box(c-44.8, y0, c+44.8, y1)
            if n0: q = q.difference(nok(y0-1.4, (c-20, c, c+20), 3.4))
            if n1: q = q.difference(nok(y1+1.4, (c-20, c, c+20), 3.4))
            hout_(h, K(q), -2, -16.5, ri=LIG)
        ringen = lambda x, y, R, d=1.6: unary_union([Point(x, y).buffer(r+d/2, quad_segs=12).difference(Point(x, y).buffer(r-d/2, quad_segs=12)) for r in R])
        # bovenste paneel: rankwerk om een ring, uit de plaat overgetrokken
        rank = unary_union(lijnwerk(B_144, 'stoelrank', (621, 706, 695, 740), klein=1.5, sluit=.1, om=True, cellen=((0, 0),))); rank = translate(rank, c-658, 0); P1 = box(c-44.8, 699, c+44.8, 745); hout_(h, K(P1), -9.2, -12.6, ri=LIG); hout_(h, K(P1.difference(rank.intersection(box(c-38, 709, c+38, 739)))), -8, -9.2, ri=LIG)
        # middenvak: vier schuine regels in een ruit, hoekplankjes met een nagel en een ruitvormig paneel met een rozet
        y = 804.5; M = box(c-44.8, 759.4, c+44.8, 848.6); hout_(h, K(M), -10, -12.6, ri=STA); ruit_ = lambda r: Polygon([(c, y-r), (c+r, y), (c, y+r), (c-r, y)])
        for sx in Z:
            for sy in (-1, 1): hout_(h, K(ruit_(43.6).difference(ruit_(31)).intersection(box(min(c, c+sx*99), min(y, y+sy*99), max(c, c+sx*99), max(y, y+sy*99))).buffer(-.05, join_style=2)), -3-(sx*sy > 0)*.4, -12, ri=((0, 0), (1, sx*sy))); h.knop(c+sx*36.6, y+sy*36, 2.8, 'k1.4+1.4 r1.4', -10, N)
        roos = unary_union([Point(c, y).buffer(12.6, quad_segs=12), *[box(c-3.4, y-16.8, c+3.4, y+16.8) for _ in (0,)], box(c-16.8, y-3.4, c+16.8, y+3.4), *[rotate(box(c-2.2, y-16.6, c+2.2, y+16.6), a, origin=(c, y)) for a in (45, 135)]]).buffer(-1.2).buffer(1.2); tak = roos.buffer(.7).difference(roos.buffer(-.7)); groef_ = unary_union([ringen(c, y, (20, 8.2)), tak, *[Point(c+s*11.4, y+k*11.4).buffer(1.5) for s in (1, -1) for k in (1, -1)], *[rotate(LineString([(c-4.6, y-23.4), (c, y-27.6), (c+4.6, y-23.4)]).buffer(.6), a, origin=(c, y)) for a in (0, 90, 180, 270)]])
        hout_(h, K(ruit_(31.2)), -8.2, -11, ri=STA); hout_(h, K(ruit_(31.2).difference(groef_)), -7, -8.2, ri=STA)
        # onderste paneel: een ring met vier bladen en vier nagels
        P3 = box(c-44.8, 865, c+44.8, 910.4); x, y = c, 890; blaadje = lambda a: rotate(Polygon(vloei([(x, y-2.4), (x-3.2, y-6.4), (x, y-10.8), (x+3.2, y-6.4), (x, y-2.4)], 5)).buffer(0), a, origin=(x, y)); vak_ = Point(x, y).buffer(12.8, quad_segs=14); L_ = vak_.difference(unary_union([Point(x, y).buffer(11, quad_segs=14).difference(unary_union([box(x-.9, y-12, x+.9, y+12), box(x-12, y-.9, x+12, y+.9)])), *[blaadje(a) for a in (45, 135, 225, 315)]])).union(unary_union([blaadje(a).buffer(.8).difference(blaadje(a)) for a in (45, 135, 225, 315)]))
        hout_(h, K(P3), -9.2, -12.6, ri=LIG); hout_(h, K(P3.difference(L_)), -8, -9.2, ri=LIG)
        for s in Z:
            for v in (876.4, 898.4): h.knop(c+s*31, v, 3.1, 'k1.6+1.6 r1.5', -8, N)
    a = math.radians(6.6); co, si = math.cos(a), math.sin(a); z = g.H-910.4; ruimte_(g, (1, 0, 0, 0, 0, co, si, 126-si*z, 0, -si, co, z-co*z), rug_)


def kant(V): return [k for k in V if math.dist(k[0], k[1]) > 1]


@van(HOUT)
def fig_5(g):
    stoel(g); ruimte_(g, (0, 1, 0, 846, 1, 0, 0, -C5, 0, 0, 1.0197, -13.45), lambda h: stoel(h, 1))


# ---- 6: bank met gesloten zijstukken ----
C6 = 346.
WANG_6 = '593,1316.5 429,1316.5 V431.5,1306.6 436.4,1302 447,1296.6 B453,1291,455,1287,454.6,1280 B463,1278,467,1271,462.6,1262.6 455.6,1259.4 A456.4,1248,456.6,1236.6,+ 560,1236.6 B575,1235,585,1226,592.4,1207 592.4,1150 B593,1130,604,1118.6,619,1118.4 A619.6,1130.4,620,1142.4,+ B613,1142.6,612.6,1146,612.4,1152 612.4,1316.5'


def bank_6(g, half=0):
    """De bank van voren, van de linkerkant tot het midden of in zijn geheel; de zijmaten zijn gemeten vanaf de voorkant van de zitting (406)."""
    c = C6; D = lambda x: x-406; zs = (-1,) if half else (-1, 1); e = c if half else 2*c-126.4; vak = box(0, 0, c, 9e3) if half else box(0, 0, 9e3, 9e3); K = lambda v: g.vorm(v).intersection(vak); LIG, STA = ((0, 0), (1, 0)), ((0, 0), (0, 1))
    # de zitting met een lijst langs de voorkant en de zijkanten
    w = leden('r2 p2+3 r1 k4+3 r2.4+1.4 k3.6+2.4 r1 k1-1'); m = max(v for _, v in w); q = [round(v, 1) for a in [*[(b-m, g.H-1333.6+a) for a, b in w], (-14, g.H-1333.6+w[-1][0]), (-14, g.H-1333.6)] for v in a]; a = 126.4
    g.zet(N, 5, [round(v, 1) for p in ([(c, 0), (a, 0), (a, 207)] if half else [(e, 207), (e, 0), (a, 0), (a, 207)]) for v in p], 0, q); y0 = 1333.6-w[-1][0]; g.vlak((a+13.8, y0, c if half else e-13.8, 1333.6), -13.8, 207)

    def wang(h, buiten=1):                                                         # een zijstuk in de maten van het zijaanzicht; het voorvlak is de buitenkant
        W = Polygon(pad(WANG_6)).buffer(0); vul = box(482.6, 1253.6, 573.4, 1298.4)
        for o, i_, d in ((0, -5.6, 0), (-5.6, -11.4, 2.4), (-11.4, -17, 0)): hout_(h, W.buffer(-d, join_style=2).difference(vul), o, i_, ri=STA)       # langs de rand loopt een groef tussen twee ribben
        hout_(h, vul, -3.4, -13.6, ri=LIG)
        rand_(h, vul, 'o2.6-2', 0, 1, N, 4)
        # twee ringen met een gesneden wiel en een ruit ertussen
        P = vul.buffer(-3, join_style=2); G = [Point(x, 1276).buffer(16.6, quad_segs=14).difference(Point(x, 1276).buffer(13.8, quad_segs=14)) for x in (504, 552.6)]
        for x, k in ((504, 1), (552.6, -1)):
            for z in (0, 180): G.append(rotate(unary_union([LineString(vloei([(x-9.5*k, 1276-6), (x-3*k, 1276-10), (x+4*k, 1276-7), (x+4.6*k, 1276-1), (x, 1276+1)], 6)).buffer(1.7, quad_segs=4), Point(x-7.6*k, 1276-3.4).buffer(2.6), Point(x+8*k, 1276-3.4).buffer(1.6)]), z, origin=(x, 1276)))
        G += [Polygon([(528.3, 1262+dy), (521.6, 1260+dy), (535, 1260+dy)]) for dy in (0,)]+[Polygon([(528.3, 1289), (521.6, 1292), (535, 1292)]), Polygon([(528.3, 1271.4), (532.6, 1276), (528.3, 1280.6), (524, 1276)])]
        hout_(h, P.difference(unary_union(G)), -2.2, -3.6, ri=LIG)
        # het onderste vak: bovenregel, stijl, gebogen band, plint en vulling
        bocht = pad('444,1351.4 B474,1358,506,1387,505.4,1423 B506,1455,474,1484,441,1492'); binnen = pad('480,1351 B502,1365,518.6,1395,518.6,1423 B518,1455,498,1480,470,1492')
        hout_(h, Polygon([*pad('613,1334 429.6,1334 B430,1341,436,1344,440,1345 444,1351.4'), (613, 1351.4)]), 0, -17, [((470, 1351.4), (590, 1351.4))], 3, 0, LIG); hout_(h, (593.4, 1351.4, 613, 1491.6), 0, -17, [((593.4, 1356), (593.4, 1488))], 3); hout_(h, (428.6, 1491.6, 613, 1511), 3.4, -20.4, [((428.6, 1491.6), (613, 1491.6), 'dd')], 3, 1)
        hout_(h, Polygon(bocht+binnen[::-1]).buffer(0), 0, -17, ri=STA); veld = Polygon([*binnen, (594, 1492), (594, 1351)]).buffer(0); sterren = []
        for y in (1381, 1461.6):
            sterren.append(Polygon([(556+r*math.sin(i*math.pi/8), y-r*math.cos(i*math.pi/8)) for i in range(16) for r in (18.4 if i % 2 == 0 else 11,)]))
            ring = Point(556, y).buffer(20.6, quad_segs=14).difference(Point(556, y).buffer(18.4, quad_segs=14)); h.vlak(ring, -1.6, 9, N)
            for i in range(8): t = i*math.pi/4; h.knop(556+20.4*math.sin(t), y-20.4*math.cos(t), 2.2, 'k1.2+1.2 r1', -1.6, N)
        hout_(h, veld.difference(unary_union(sterren)), -3.4, -13.6, ri=STA)
        h.knop(497, 1423, 6.4, 'r.6+4 k2.4+2.2 r1 h1.4-1.4 r1', -2, N)

    for s in zs:
        ruimte_(g, (0, -s, 0, c+s*200, 1, 0, 0, -406, 0, 0, 1, 0), wang)
        # het gedraaide einde van de regel
        k = lambda v: c+s*(c-v); u = -D(556); rol_144(g, (k(115), 1423), (k(146), 1423), u, [(0, 0), [(.6, 2.4), (3, 5.2), (6.4, 6.4)], (7, 4.4), (9.4, 4.4), [(10, 6), (13, 8.6), (15.4, 7)], (16, 6), [(17, 8.6), (20, 11.6), (24, 10.6)], (25, 12.6), (28.6, 12.6)])
    P = [(0, 11.6), (3, 11.6), (3.4, 9.6), [(5, 11.6), (8, 11.8), (11, 9.4)], (12, 8), (13.6, 9.8), (15.6, 9.8), [(16.4, 7.6), (19, 6.4)], (134.6, 6.4), (135, 9.4), (137.4, 9.4), [(138.4, 7), (141, 7.6), (144, 11)], (145, 12.6), (147.6, 12.6), (148.2, 11), [(150, 13), (152.6, 16.8), (155.2, 13)], (157, 11), (157.6, 12.6), (160, 12.6), [(161, 11), (164, 7.6), (167, 7)], (168, 9.2), (170, 9.2), (170.6, 6.4)]
    rol_144(g, (163, 1423), (c, 1423), -D(556), [*P, (c-163, 6.4)]); half or rol_144(g, (2*c-163, 1423), (c, 1423), -D(556), [*P, (c-163, 6.4)])
    # de voorregel met zijn hangende klaverbladen, en een gelijke regel achter
    drop = lambda x: unary_union([box(x-15, 1350, x+15, 1357.4).difference(Point(x-15.4, 1361.4).buffer(5.6)).difference(Point(x+15.4, 1361.4).buffer(5.6)), Point(x-9.6, 1362.6).buffer(4.8), Point(x+9.6, 1362.6).buffer(4.8), box(x-9.6, 1356, x+9.6, 1366.6), Point(x, 1366).buffer(7.6)])
    v = box(163, 1333.6, 2*c-163, 1355.6); v = unary_union([v, *[drop(x) for x in (266.6, 2*c-266.6)], *[drop(x).intersection(box(163, 0, 2*c-163, 9e3)) for x in (165, 2*c-165)]]); [hout_(g, K(v if u > -99 else box(163, 1333.6, 2*c-163, 1355.6)), u, u-9, (), ri=LIG) for u in (-30, -182)]
    # de rug: raamwerk met staande planken en de openingen ertussen
    U = -(592.4-406)-3; [hout_(g, K(q), U, U-13, k_, 2.6, 0, r) for q, k_, r in ((box(163, 1142.4, 2*c-163, 1174), (), LIG), (box(163, 1296, 2*c-163, 1316.4), (), LIG), (box(163, 1174, 184.4, 1296), [((184.4, 1174), (184.4, 1296), 'mm')], STA), *(((box(2*c-184.4, 1174, 2*c-163, 1296), [((2*c-184.4, 1174), (2*c-184.4, 1296), 'mm')], STA),) if not half else ()))]
    g.zet(N, 1, 163, round(c if half else 2*c-163, 1), rond(Polygon([(-U+a_, g.H-y) for a_, y in ((-2.4, 1149.6), (-3.2, 1148.6), (-3.2, 1144), (-1.6, 1142.2), (14.6, 1142.2), (16.2, 1144), (16.2, 1148.6), (15.4, 1149.6))])))
    gat = unary_union(wit_(B_144, 'bankgat', (244, 1180, 280, 1294), ((262, 1198), (262, 1235), (262, 1274)), ((-36.2, 0, 0), (0, 0, 0), (36, 0, 0)), True, klein=8)); n = int((c-184.4)//36.1)
    for i in range(-n-1, n+1):                                                     # elke plank loopt van hart tot hart van twee openingen
        a, b = 262+36.1*(i+2), 262+36.1*(i+3); v = box(a+.15, 1172, b-.15, 1298).intersection(box(183, 0, 2*c-183, 9e3)).difference(translate(gat, a-262, 0)).difference(translate(gat, b-262, 0)); v = K(v)
        if v.area > 20: hout_(g, v, U-3.6, U-9, ri=STA)


@van(HOUT)
def fig_6(g):
    bank_6(g, 1); ruimte_(g, (0, 1, 0, 406, 1, 0, 0, -126.4, 0, 0, 1, 0), bank_6)


# ---- 7: kerkbank ----
L7 = 190.


def bank_7(g, snede_=1):
    """De bank in de lengtedoorsnede getekend: voor is het snijvlak, achteraan staat het zijstuk; zonder snede ook een zijstuk vooraan."""
    LIG, STA = ((0, 0), (1, 0)), ((0, 0), (0, 1))
    zij = Polygon(pad('661,1136 661,1511.4 832,1511.4 832,1484 H822.6,1479 816,1475.4 819.4,1471 B818,1455,810,1446,798,1443 798,1386 B798,1372,806,1363.4,820,1363.4 820,1322.6 801,1322.6 A730,1322.6,730,1253,- 730,1136')).buffer(0)
    U = [-L7-17]+([] if snede_ else [0])
    for u in U:
        voor, achter = (u+17, u) if u else (0, -17); v = zij.difference(box(722, 1149, 731, 1254)).difference(Point(730, 1322.6).buffer(71, quad_segs=24).difference(Point(730, 1322.6).buffer(62.6, quad_segs=24)).intersection(box(722, 1240, 802, 1322.6)))
        hout_(g, v, voor, achter, ri=STA); q = [round(w, 1) for p in ((8.4, voor), (0, voor-7), (0, achter+7), (8.4, achter)) for w in (p[0], -p[1])]
        # de afgeschuinde kant langs de rug en de armleuning, aan beide zijden
        w = [(730, 1149), *cirkelboog(730, 1322.6, 70, 90, 0)]; g.zet(N, 4, [round(z, 1) for x, y in w for z in (x, g.H-y)], 0, [-8.4, -voor, 0, 7-voor, 0, -achter-7, -8.4, -achter])
        g.vlak((800, 1322.4, 820.6, 1330), voor+1.6, -achter+1.6, N)
        # de kap rondom
        doos(g, 658.6, 732.4, -voor-1.6, -achter+1.6, 1137, 'k3+2 r3.4 s4+.8 r1+.6 r10 k3-2 r3 h3+2.6 r1.6 ')
        # de plint
        g.vlak((659, 1483.4, 833.6, 1511.4), voor+2.2, -achter+2.2, N)
    if not snede_:                                                                 # de lat langs de achterkant van het zijstuk
        hout_(g, Polygon(pad('661.6,1155 668,1155 670.6,1157.6 670.6,1443 668,1445.6 661.6,1445.6')), 2.4, -.2, [((670.6, 1160), (670.6, 1440))], 1.6, 0, STA)
    # rug, zitting, steunplank en voetregel
    a, b = (0, L7) if snede_ else (17, L7); R = lambda p: rond(Polygon([(x, g.H-y) for x, y in pad(p)]).buffer(0))
    for p in ('663,1156 A667.4,1154.6,671.8,1153.6,+ 676,1156 704.6,1337 703,1350.4 696,1350.4 693.6,1345', '703.4,1336.4 827.6,1336.4 A827.4,1341.4,828,1346.2,+ 823,1348.4 820,1350.4 703.4,1350.4'):
        q = Polygon(pad(p)).buffer(0); [g.zet(N, 0, a, b, rond(Polygon([(x, g.H-y) for x, y in d.exterior.coords]))) for d in delen(q)]
    steun = Polygon(pad('694.6,1350.6 694.6,1362 B706,1366,709.4,1372,709.4,1384 709.4,1440 B709.4,1452,704,1459,694.6,1461 694.6,1511.4 814,1511.4 814,1482 B812,1462,806,1450,796,1446 796,1386 B796,1374,803,1366,816,1363.4 816,1350.6')).buffer(0)
    for u in (62,) if snede_ else (62, 126): hout_(g, steun, -u, -u-13, ri=STA)
    g.zet(N, 0, a, b, [661.4, round(g.H-1511.4, 1), 693.8, round(g.H-1471.4, 1)]) if snede_ else None


@van(HOUT)
def fig_7(g):
    bank_7(g); ruimte_(g, (-1, 0, 0, 1732.6-6, 0, 1, 0, 0, 0, 0, 1, -3), lambda h: bank_7(h, 0))


@blad(B_144, 'Tafels en banken', (-24, 13), 1658)
def _(b, H):
    g = Gevel(b, H, B_144)
    for f in (fig_1, fig_1a, fig_2, fig_3, fig_3a, fig_3b, fig_4, fig_5, fig_6, fig_7): f(g)
