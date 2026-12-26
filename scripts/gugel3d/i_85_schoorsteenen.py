"""Gugel, plaat II.30: schoorsteenen. Twee romaansche stookplaatsen, een Gothische boezem, vier schouwen uit de Renaissance en een halve boezem met leliën."""
from i_59_verschillende_vloeren import *
from loof import acanthus as blad_op, krul as krul_om

B_85 = '119L'
IJZER = STAAL


# ---- Lichamen op een plattegrond ----
def kern_(g, V, y0, y1, mat=N):
    """Een staand blok met de plattegrond V = [(x, uit), ...] tussen de hoogten y0 en y1."""
    for d in zonder_gaten(V if hasattr(V, 'area') else Polygon(V).buffer(0)):
        if d.area > .5: g.zet(mat, 2, round(g.H-y1, 2), round(g.H-y0, 2), [round(w, 2) for x, u in list(d.exterior.coords)[:-1] for w in (x, -u)])


def romp(g, V, P, mat=N, zak=3., vol=1, lijf=None, knip=None):
    """Leden om een lichaam: V = [(x, uit), ...] is de plattegrond van links naar rechts, P = [(uitsprong, y), ...] van boven naar beneden.
    `lijf` is de gesloten plattegrond als het lichaam niet tegen de muur staat; `knip` snijdt de vulling af."""
    q = omtreklijn(P)[::-1]; i = min(0, min(v for v, _ in q))-zak; d = [(v, g.H-y) for v, y in q]+[(i, g.H-q[-1][1]), (i, g.H-q[0][1])]; d = [e for j, e in enumerate(d) if e != d[j-1]]
    g.zet(mat, 5, [round(w, 2) for x, u in V[::-1] for w in (x, -u)], 0, [round(w, 2) for e in d for w in e])
    if vol:
        a, b = V[0], V[-1]; k = Polygon(lijf or [(a[0], a[1]-60), *V, (b[0], b[1]-60)]).buffer(0).buffer(i+.6, join_style=2).intersection(box(-9e3, -9e3 if lijf else min(a[1], b[1]), 9e3, 9e3)); k = k if knip is None else k.intersection(knip)
        kern_(g, k, q[-1][1], q[0][1], mat)


def langs_(V, af=0.):
    """De plattegrond V met een uitsprong `af`, met de hoeken in verstek."""
    L = LineString(V).parallel_offset(af, 'left', join_style=2, mitre_limit=8) if af else LineString(V); p = list(L.coords); return p if math.dist(p[0], V[0]) < math.dist(p[-1], V[0]) else p[::-1]


def rondom_(g, V, af, doe, klein=3.):
    """Teken doe(h, lengte) op elk recht stuk van de plattegrond V, `af` voor het lichaam."""
    for p, q in zip(langs_(V, af), langs_(V, af)[1:]):
        if math.dist(p, q) > klein: op_vlak(g, p, q, doe)


def eieren_(g, V, af, y0, y1, w, hoog=2.4, mat=N):
    """Een rij eieren rondom een lijst, met pijltjes ertussen."""
    def rij_(h, L): n = max(1, round(L/w)); s = L/n; h.samen(lambda: [bol(h, s*(i+.5), (y0+y1)/2, min(s*.3, (y1-y0)*.52), (y1-y0)*.44, hoog=hoog, uit=0, mat=mat) for i in range(n)]+([bloemblad(h, s*(i+.5)+k*s*.3, y0+.4, (y1-y0)*.95, (y1-y0)*.4, 180, hoog*.5, 0, mat=mat) for i in range(n) for k in (-1, 1)] if s > 2.2*(y1-y0) else [])); [h.vlak((s*i-.4, y0+.4, s*i+.4, y1-.2), hoog*.6, 1, mat, klein=.1) for i in range(1, n)]
    rondom_(g, V, af, rij_)


def tanden_(g, V, af, y0, y1, w, d=3., vul=.62, mat=N):
    rondom_(g, V, af, lambda h, L: [h.vlak((L/n*(i+.5-vul/2), y0, L/n*(i+.5+vul/2), y1), d, 1, mat, klein=.1) for n in (max(1, round(L/w)),) for i in range(n)])


def koord_(g, V, af, y, r, w, mat=N):
    """Een gedraaid koord rondom een lijst."""
    rondom_(g, V, af, lambda h, L: h.samen(lambda: [bol(h, L/n*(i+.5), y, r*.62, r*1.15, draai=48, hoog=r, uit=0, mat=mat) for n in (max(1, round(L/w)),) for i in range(n)]))


def ellips(c, a, b, t0, t1, u=0., n=None):
    """Een boog in plattegrond om (c, u), van t0 naar t1 graden; 0 is rechts tegen de muur en 90 het verste punt."""
    n = n or max(2, round(abs(t1-t0)/6)); return [(c+a*math.cos(math.radians(t)), u+b*math.sin(math.radians(t))) for t in (t0+(t1-t0)*i/n for i in range(n+1))]


def kapvlak(g, A, B, y0, y1, n, strek, mat=BAK, dik=5., voeg=.7, s0=0., s1=1.):
    """Een schuin (en zo nodig gewrongen) vlak in losse stenen: A en B zijn de zijkanten, elk als ((x, uit) boven, (x, uit) onder)."""
    dA, dB = [(q[1][0]-q[0][0], q[1][1]-q[0][1]) for q in (A, B)]; h = (y1-y0)/n; L = max(math.dist(A[0], B[0]), math.dist(A[1], B[1]))*(s1-s0); m = max(1, round(L/strek)); K = 100*dik/max(math.hypot(*dA), math.hypot(*dB), 1)
    def stuk_(sa, sb, a, b, k0, k1, mt):
        f = lambda s: [round(v, 4) for v in (A[0][0]+(B[0][0]-A[0][0])*s, -(A[0][1]+(B[0][1]-A[0][1])*s), (dA[0]+(dB[0]-dA[0])*s)/100, -(dA[1]+(dB[1]-dA[1])*s)/100)]; e = lambda y: 100*(y-y0)/(y1-y0)
        g.zet(mt, 3, f(sa), f(sb), [round(v, 2) for v in (e(b)-k0, g.H-b, e(a)-k0, g.H-a, e(a)-k1, g.H-a, e(b)-k1, g.H-b)])
    for i in range(n):
        X = [0, *[(j+(.5 if i % 2 else 0))/m for j in range(0 if i % 2 else 1, m)], 1]; X = [s0+(s1-s0)*x for x in X]; v = voeg/2/max(L, 1)*(s1-s0)
        for p, q in zip(X, X[1:]): stuk_(p+(v if p > s0 else 0), q-(v if q < s1 else 0), y0+i*h+voeg/2, y0+(i+1)*h-voeg/2, 0, K, mat)
    # het mortelvlak ligt een halve millimeter achter de stenen, gemeten langs de plattegrond
    e = math.dist(A[1], B[1]); nx, nu = -(B[1][1]-A[1][1])/e, (B[1][0]-A[1][0])/e; q = .5 if nx*(A[0][0]-A[1][0]+B[0][0]-B[1][0])+nu*(A[0][1]-A[1][1]+B[0][1]-B[1][1]) >= 0 else -.5
    A, B = [tuple((x+nx*q, u+nu*q) for x, u in V) for V in (A, B)]; stuk_(s0, s1, y0+.3, y1-.3, 0, K, MORTEL)


def visgraat(g, vak, u, b, l, hoek, gaten=(), diep=8, mat=BAK, voeg=.8, buiten=None):
    """Lagen baksteen onder een hoek: stenen van l bij b in halfsteensverband."""
    v = (buiten if buiten is not None else box(*vak)); [v := v.difference(g.vorm(q)) for q in gaten]; x0, y0, x1, y1 = v.bounds; cx, cy = (x0+x1)/2, (y0+y1)/2; R = math.hypot(x1-x0, y1-y0)/2; a = math.radians(hoek); c, s = math.cos(a), math.sin(a)
    for i in range(-int(R/b)-1, int(R/b)+2):
        for j in range(-int(R/l)-2, int(R/l)+2):
            p, q = (j+(.5 if i % 2 else 0))*l, i*b; e = Polygon([(cx+x*c-y*s, cy+x*s+y*c) for x, y in ((p+voeg/2, q+voeg/2), (p+l-voeg/2, q+voeg/2), (p+l-voeg/2, q+b-voeg/2), (p+voeg/2, q+b-voeg/2))]).intersection(v)
            for d in delen(e):
                if d.area > .5*b: g.vlak(d, u, diep, mat, klein=.3)
    g.vlak(v, u-.8, diep, MORTEL)


def op_schuin(g, p, q, doe, xa=0., xb=None, y1=0., leun=(0., 0.)):
    """Teken doe(h) op een vlak van p naar q, twee punten (x, uit) op hoogte y1; de tekening loopt daar van xa tot xb. Met `leun` = (dx, duit) per mm omhoog helt het vlak."""
    L = math.dist(p, q); a, b = (q[0]-p[0])/L, -(q[1]-p[1])/L; s = 1. if xb is None else L/(xb-xa); w = Bouw(); w.X = 9e3; doe(Gevel(w, g.H)); z = g.H-y1
    g.b.d.append({'g': w.d, 'm': [round(v, 5) for v in (a*s, -b, leun[0], p[0]-a*s*xa-leun[0]*z, b*s, a, -leun[1], -p[1]-b*s*xa+leun[1]*z, 0, 0, 1, 0)]})


def gespiegeld(g, c, doe):
    """Teken doe() gespiegeld om de as c."""
    i = len(g.b.d); doe(); spiegel(g.b, i, 2*c)


def meander_(g, x0, y0, w, n, u, mat, staand=0, d=1.):
    """n haken van een meander, elk w breed en hoog, vanaf (x0, y0) naar rechts of naar beneden."""
    P = [(0, .86), (0, .1), (.8, .1), (.8, .72), (.32, .72), (.32, .42), (.54, .42)]
    for i in range(n):
        q = [(x0+w*(i+.1+x), y0+w*y) for x, y in P]; q = [(x0+(y-y0), y0+(x-x0)) for x, y in q] if staand else q; g.vlak(LineString(q).buffer(w*.075, cap_style=3, join_style=2), u+d, d, mat, klein=.1)


def snijwerk(g, vak, U, hoog=2.4, as_=None, kant=0, grond=1, rond_op=1.4, cel=.5, binnen=None, mat=N, sluit=1.2, steek=0, keer=1, steil=4, bron=B_85):
    """Ondiep beeldhouwwerk naar de plaat. grond=1: op een donkere grond staan de lichte vormen bol, grond=2: op een lichte grond de donkere; grond=0: wat binnen de getekende omtrek ligt staat bol, met de lijnen als groeven.
    Met `as_` is het werk om die as gelijk (kant 1: naar de rechter helft, -1: naar de linker), met steek en keer wordt een herhaling gemiddeld."""
    f = VELD/f'{bron}.json'; alle = json.loads(f.read_text(encoding='utf-8')) if f.exists() else {}; s = 'snij,'+','.join(f'{v:g}' for v in (*vak, as_ or 0, kant, grond, rond_op, cel, sluit, steek, keer))
    if s not in alle:
        foto = Path(os.environ.get('GUGEL_KIJK', '-'))/f'foto/{bron}.webp'
        if not foto.exists(): raise SystemExit(f'{bron}: {s} staat niet in {f.name}; bouw met GUGEL_KIJK en de foto van de plaat')
        a = nd.gaussian_filter(np.asarray(Image.open(foto).convert('L')).astype(np.float32), .7); x0, y0, x1, y1 = vak; F = .25; X, Y = np.meshgrid(np.arange(x0, x1+F, F), np.arange(y0, y1+F, F)); lees = lambda X: nd.map_coordinates(a, [Y*2-.5, X*2-.5], order=1, mode='nearest')
        if as_ is not None: M = 2*as_-X; X = [np.where(X < as_, X, M)] if kant < 0 else [np.where(X > as_, X, M)] if kant > 0 else [X, M]
        else: X = [X]
        L = sum(lees(x+k*steek) for x in X for k in range(keer))/len(X)/keer; L = np.clip((L-70)/140, 0, 1); licht = L > .5
        if grond: m = ~licht if grond == 2 else licht
        else:
            r = int(sluit/F); w = nd.binary_closing(np.pad(~licht, r+1), np.hypot(*np.mgrid[-r:r+1, -r:r+1]) <= r+.3); w = nd.binary_opening(nd.binary_fill_holes(w)[r+1:-r-1, r+1:-r-1], iterations=2); m = licht & w
        d = np.clip(nd.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1]*F/rond_op, 0, 1); h = np.sqrt(d*(2-d)); h = np.where(m, .25+.75*h, 0) if grond else np.where(w, np.maximum(.3+.7*h*m, .25), 0)
        nx, ny = int((x1-x0)/cel)+1, int((y1-y0)/cel)+1; h = nd.map_coordinates(nd.gaussian_filter(h, .9), np.mgrid[0:ny, 0:nx]*cel/F, order=1, mode='nearest'); alle[s] = [nx, ''.join(LETTERS[int(round(min(1, max(0, v))*63))] for v in h.ravel())]
        VELD.mkdir(exist_ok=True); f.write_text(json.dumps(alle, separators=(',', ':'))+'\n', encoding='utf-8', newline='\n')
    n, t = alle[s]; h = np.array([LETTERS.index(c) for c in t]).reshape(-1, n)/63*hoog; k = Klei(vak, cel); k.h[:h.shape[0], :n] = np.where(h > hoog*.14, h, 0); k.h[:, n:] = 0
    if binnen is not None: k.h = np.where(k.masker(binnen) > 0, k.h, 0)
    k.klaar(g, U, mat, .3, None, 1, steil, 1)


# ---- Figuur 1 en 2 ----
def fig_1a(g):
    """Een halfronde nis met een trechter van bergsteen op kraagsteenen."""
    c, F, R, ax = 231, 462, 49, 14; Y = [115, 148, 180, 212, 247, 274, 319, 376, 408, 440, F]; nis = Point(c, ax).buffer(R, quad_segs=16)
    for i, (a, b) in enumerate(zip(Y, Y[1:])):
        x0, x1 = ((143, 317) if i % 2 else (156, 306)); S = [x0, *([c-20, c+34] if i % 2 else [c-38, c+8]), x1]
        for p, q in zip(S, S[1:]): kern_(g, box(p+(.5 if p > x0 else 0), -56, q-(.5 if q < x1 else 0), 0).difference(nis), a+.5, b-.5)
    kern_(g, box(158, -55, 304, -1).difference(nis.buffer(.8)), 116, F-1, MORTEL)
    # de bekleding van de nis: stenen op hun kant, laag om laag naar links en naar rechts hellend
    for j in range(12):
        y = 331+11*j
        for i in range(17): rondom_as(g, c, ax, 180+(i-8)*8.6, lambda s=1 if j % 2 else -1: g.vlak([(c-5.4-1.7, y+5.5+s*5.4-s*1.7), (c-5.4+1.7, y+5.5+s*5.4+s*1.7), (c+5.4+1.7, y+5.5-s*5.4+s*1.7), (c+5.4-1.7, y+5.5-s*5.4-s*1.7)], ax+R, 3-ax-R, BAK))
    for x in (c-53, c+53):
        omtrek(g, x-10, x+10, -18, 0, [(0, 451), (0, F)]); gedraaid(g, x, 9, [(8.4, 440), ('t', 440, 444, 10), (8.8, 444.6), (8.8, 446), ('t', 446, 451.4, 10.6)]); gedraaid(g, x, 9, [(7.8, 354), (8, 440.4)], (14, .8))
        gedraaid(g, x, 9, [(9.6, 337), [(9.4, 340), (8, 346), (7.6, 351)], ('t', 350.4, 354.6, 9.6)]); omtrek(g, x-10, x+10, -19, 0, [(0, 332.6), (0, 335), (-1, 337.4)])
        for a in range(0, 360, 45): rondom_as(g, x, 9, a, lambda: bloemblad(g, x, 351, 13, 6, 0, 2.4, 16.6, .6))
        for i in range(4):                                             # vier kraagsteenen, elk verder naar voren
            u, y = 18+7.4*i, 332.6-17.6*i; balk(g, x-9+i*.1, x+9-i*.1, [(-2, y), (u, y), (u+1.4, y-1), (u+1.4, y-4), *vloei([(u, y-4.4), (u+.6, y-9), (u+3, y-13), (u+6.4, y-15.6)], 4), (u+7.4, y-15.6), (u+7.4, y-17.3), (-2, y-17.3)])
    W = ellips(c, 78, 58, 0, 180, n=36)[::-1]; Q = [(6, 213), (6, 218), [(5.6, 219), (3.6, 221), (3, 224.4)], ('t', 224.6, 231, 5), (0, 231.4), (0, 250), (-6, 258), (-6, 262)]; romp(g, W, Q, N, 16, 0)
    for p, q in zip(langs_(W, -2.6), langs_(W, -2.6)[1:]): op_vlak(g, p, q, lambda h, L: [h.vlak(LineString(P).buffer(.62, cap_style=2), 1.2, 1, klein=.1) for P in (((0, 250.6), (L/2, 257.4)), ((L/2, 257.4), (L, 250.6)))])
    for j, (y1, y0) in enumerate(((213, 181), (181, 149), (149, 117))):  # de rookvanger in drie lagen blokken
        T = [0, 26, 58, 92, 126, 156, 180] if j % 2 else [0, 40, 74, 108, 142, 180]; o = lambda y: -3-.24*(213-y)
        for a, b in zip(T, T[1:]):
            w = .35 if a else 0; e = .35 if b < 180 else 0; q = ellips(c, 78, 58, a+w, b-e)
            g.zet(N, 5, [round(v, 2) for x, u in q for v in (x, -u)], 0, [round(v, 2) for v in (o(y1), g.H-y1+.4, o(y0), g.H-y0-.4, o(y0)-9, g.H-y0-.4, o(y1)-9, g.H-y1+.4)])
    for i, (a, b) in enumerate(((143, 180), (181, 232), (233, 284), (285, 317))): kern_(g, box(a, -38, b, 24 if i % 2 else 18), F+.3, F+6); kern_(g, box(a, 19+(6 if i % 2 else 0), b, 70), F+.3, F+6)


def fig_1b(g):
    """De doorsnede over den ring en het begin van den rookvanger."""
    W = [(42+80*math.cos(math.radians(t)), -80*math.sin(math.radians(t))) for t in range(0, 41, 4)]; zet_ = lambda P: g.zet(N, 5, [round(v, 2) for x, u in W[::-1] for v in (x, -u)], 0, [round(v, 2) for x, y in P for v in (x-122, g.H-y)])
    zet_([(83, 220.4), (88, 272), (107, 272), (107, 269), (114.6, 262), (114.6, 242), (118, 241.4), (119.6, 239), (119, 235.6), (117.6, 233), (118.4, 229), (122, 226), (122, 220.4)]); zet_([(106.6, 219.6), (101, 201), (81, 206), (83, 219.6)])


def fig_1c(g):
    """De plattegrond: de muren staan een stuk op."""
    g.vlak(Polygon([(301, 357), (324, 315), (400, 315), (422, 357)]).difference(Point(361, 368.7).buffer(40.7, quad_segs=20)), 14, 0)
    for x in (312.5, 410.5): g.vlak((x-7.4, 357.3, x+7.4, 362.6), 5, 0); g.vlak(Point(x, 358).buffer(5, quad_segs=8).intersection(box(0, 357.2, 999, 999)), 14, 0)


def fig_2a(g):
    """Een rechthoekige stookplaats, half in den muur en half ervoor, met een segmentboog tusschen twee wangen."""
    U, A, F, c = 48, 29, 463, 592.5; boog_ = poort(504, 681, F, 284, 248); R = (88.5**2+36**2)/(2*36); cy = 248+R; h = math.degrees(math.asin(88.5/R)); ring = lambda d: Point(c, cy).buffer(R+d, quad_segs=90)
    # wangen van blokken, van den achterwand tot aan de zuiltjes
    for x0, x1, L in ((481, 503.6, (210, 242, 291, 311, 355, 384, 411, 433, F)), (681.4, 704, (210, 242, 291, 311, 353, 383, 411, 433, F))):
        for a, b in zip(L, L[1:]):
            q = box(x0, a+.4, x1, b-.4); g.vlak(q.difference(ring(14.6)) if b < 292 else q, U if b < 292 else U-12, A)
        g.vlak((x0+.6, 293, x1-.6, F-1), U-12.6, A, MORTEL); x = 495.4 if x0 < 600 else 689.4; v = U-6.6
        g.vlak((x0, 283.4, x1, 291.8), U, 9); omtrek(g, x-8, x+8, -U, -U+15, [(0, 441), (0, F)]); gedraaid(g, x, v, [(6.6, 432.6), ('t', 432.6, 435.4, 8), (6.8, 435.8), ('t', 436, 441, 8.4)]); gedraaid(g, x, v, [(5.8, 326), (6.2, 433)])
        gedraaid(g, x, v, [(7, 315), [(7, 316), (6, 320), (5.8, 324)], ('t', 323.6, 327, 7)]); omtrek(g, x-7.6, x+7.6, -v-7.6, -v+7.6, [(0, 311.6), (0, 313.6), (-.8, 315.4)])
        balk(g, x-7.4, x+7.4, [(30, 311.4), (v+6.6, 311.4), *vloei([(v+6.4, 309), (v+4, 303), (v+7, 297), (U-.4, 292.4)], 4), (30, 292.4)]); [bol(g, x+6.4*math.sin(t), 304-6.4*math.cos(t), 3.2, 3.2, hoog=3.4, uit=U-3) for t in (i*math.pi/3 for i in range(6))]; g.knop(x, 304, 5, 'k1.4+1.6 r1.4-1', U-2.4)
    # de voorkant boven den boog: boogsteenen en blokken, met de wijzerband om de opening
    buiten = box(481, 210, 704, 291.6).difference(ring(14.6)).difference(box(503.6, 284, 681.4, 400)); H_ = [math.degrees(math.asin(max(-1, min(1, (x-c)/(R+20))))) for x in (510, 556, 628, 676)]
    kr = Point(c, cy).buffer(R+27, quad_segs=60)
    for a, e in zip([-60, *H_[1:3]], [*H_[1:3], 60]): g.vlak(kr.intersection(buiten).intersection(Polygon([(c, cy), *[(c+400*math.sin(math.radians(a+(e-a)*i/6)), cy-400*math.cos(math.radians(a+(e-a)*i/6))) for i in range(7)]])).buffer(-.4, join_style=2), U, -U+16)
    for v in ((481, 210, 530, 242), (530, 210, 570, 242), (570, 210, 615, 242), (615, 210, 654, 242), (654, 210, 704, 242)): g.vlak(box(*v).buffer(-.4, join_style=2).difference(kr), U, -U+16)
    g.vlak(buiten.buffer(-.6), U-1, -U+17, MORTEL); P = [(c+R*math.sin(math.radians(t)), cy-R*math.cos(math.radians(t))) for t in np.linspace(-h, h, 41)]
    g.lijst(P, [(0, 0), (0, -16), (3, -16), (3, 1.4), (4, 2.6), (5.4, 1.4), (5.6, .4), (7, 2), (8.4, .6), (8.4, 2.6), (13.4, 4.4), (14.8, 4.4), (14.8, -2)], U, 0, zak=17); n = 34
    for i in range(n): t = math.radians(-h-1.4+(2*h+2.8)*(i+.5)/n); r = R+10.8; bol(g, c+r*math.sin(t), cy-r*math.cos(t), 2.4, 1.8, draai=math.degrees(t), hoog=2.4, uit=U+2.6)
    # lijst en schuin oploopende boezem
    romp(g, [(481, 0), (481, U), (704, U), (704, 0)], [(6, 199), (6, 203.6), [(5.4, 205), (2, 207.6), (0, 210)]], N, 5)
    top = lambda x: 125+16*((x-c)/89)**2; k = .31; i = len(g.b.d); vorm_ = Polygon([(485, 199), *[(x, top(x)) for x in np.linspace(503, 682, 25)], (700, 199)]); Y = [125, 132.6, 142, 151.4, 160.6, 169.6, 178.6, 187.6, 199]
    g.blokken((478, 125, 706, 199), Y, 31, uit=U-3, voeg=.9, diep=-U+15, verspring=.45, buiten=vorm_); hel(g.b, i, g.H-199, k)
    for X, s in ((485, 1), (700, -1)):
        for j, (a, b) in enumerate(zip(Y[2:], Y[3:])):
            S = (0, .5, 1) if j % 2 else (0, .3, .75, 1); xa, xb = X+s*(199-a)*k, X+s*(199-b)*k; ua, ub = U-3.4-k*(199-a), U-3.4-k*(199-b)
            kapvlak(g, *(((xa, 0), (xb, 0)), ((xa, ua-9), (xb, ub-9)))[::s], a, b, 1, 22, N, 9)
    # de achterwand: baksteen tusschen blokken bergsteen
    bak = unary_union([box(*v) for v in ((548, 339, 638, 354), (534, 354, 650, 368), (546, 368, 660, 382), (534, 382, 650, 410), (504, 410, 681, 432), (534, 432, 650, F))]); g.baksteen((504, 339, 681, F), 29, 17, uit=-A, voeg=.7, diep=A+9, buiten=bak)
    rest = box(481.4, 205, 703.6, F).difference(bak); L = [205, 226, 248, 270, 291, 310.6, 330, 339, 354, 368, 382, 396, 410, 432, 447, F]
    for i, (a, b) in enumerate(zip(L, L[1:])):
        for p, q in zip([481, *range(512 if i % 2 else 528, 690, 32)], [*range(512 if i % 2 else 528, 690, 32), 704]):
            for d in delen(rest.intersection(box(p+.4, a+.4, q-.4, b-.4))): d.area > 9 and g.vlak(d, -A, A+9)


def fig_2b(g):
    """De doorsnede: boezem, lijst, segmentboog en kraagsteen."""
    g.vlak([(403.4, 178), (419, 160), (431.6, 199.6), (423, 249.6), (424.6, 249.6)], 0, 40); g.vlak([(410, 199), (442.6, 199.6), (442.6, 203.4), *vloei([(441.6, 205), (437.6, 208), (436, 211)], 4), (436, 246), (433, 249.6), (424, 249.6)], .4, 40)
    [g.vlak((a, 250, b, 283.6), -u, 40) for a, b, u in ((424.4, 429.6, 14), (429.6, 432.6, 11), (432.6, 436, 8))]
    g.vlak([(424.4, 284), (436, 284), *vloei([(436, 292), (432.6, 296), (427.6, 303), (430, 307), (427, 312)], 5), (415, 312)], -8, 40); [bol(g, 430.4+2.6*math.cos(t), 301+6*math.sin(t), 2, 2.6, hoog=2, uit=-8) for t in (-1.6, -.5, .5, 1.6)]
    gedraaid(g, 420.6, -20, [(6.2, 312), (6.2, 315.6), (5.2, 316), (4.6, 323.4), ('t', 323.6, 327, 5.6), (4.2, 327.4), (4.2, 333)])


def fig_2c(g):
    """De plattegrond met de twee wangen."""
    wang = lambda s: vloei([(402.5+s*56, 434), (402.5+s*52.6, 446), (402.5+s*51, 456), (402.5+s*47.6, 460), (402.5+s*44, 456), (402.5+s*43, 446)], 4)
    g.vlak([(326, 440.6), (333, 424), (344, 409), (461, 409), (473, 421), (474, 438.6), *wang(1), (445.5, 423), (359.5, 423), *wang(-1)[::-1]], 14, 0)


def fig_3(g):
    """Een Gothische schoorsteen: gemetselde boezem met een ontlastingsboog, een zware lijst en aan elken kant twee zuilen."""
    U, F = 46, 461; V = [(752, -6), (752, 0), (789, U), (978, U), (1015, 0), (1015, -6)]; T = 24
    romp(g, V, [(6, 268.6), (9, 270.4), [(11.6, 272.6), (12, 275), (10, 278.6)], (5, 280), (3, 281), (2.4, 288), (3.6, 288.6), (3.6, 290.4), (0, 292), (0, 308), (3, 310), ('t', 310, 318, 6), (2, 318.6), (1, 324), (-1, 330), (-3, 334), (-4, 336), (-4, 339)], N, 12)
    # de boezem, naar boven smaller
    i = len(g.b.d); k = (U-T)/120; trap = Polygon([(795, 150), (972, 150), (979, 270), (787, 270)]); c = 882.5; stuk_ = [box(795, 199, 822, 213.4), box(811, 180, 838, 198.6), box(943, 197, 972, 211.6), box(927, 178, 955.6, 196.6)]; gat = Point(c, 212).buffer(60.4, quad_segs=24).intersection(box(0, 0, 9e3, 213.6))
    kr = Point(c, 212).buffer(75, quad_segs=24).difference(Point(c, 212).buffer(60.4, quad_segs=24)); wig = Polygon([(c, 212), (c-95, 212-57), (c-40, 80), (c+40, 80), (c+95, 212-57)]); boog_ = kr.intersection(wig)
    st = [q.difference(gat).difference(boog_) for q in stuk_]; weg = unary_union([*st, boog_]); g.baksteen((787, 137, 979, 270), 33, 15, [weg, gat], 0, .7, BAK, 9, trap.union(box(822, 137, 945, 151))); [g.vlak(q.buffer(-.4, join_style=2), .4, 9) for q in st]
    g.baksteen((820, 149.1, 946, 213.6), 16, 15, (), -2.4, .7, BAK, 9, gat); g.vlak(boog_, -.6, 8, MORTEL); g.boogstenen(c, 212, 60.6, 74.6, 30, .6, 149, 31, .9, BAK, 9); hel(g.b, i, g.H-270, k); g.b.d[i:] = [{'g': [e], 'm': [1, 0, 0, 0, 0, 1, 0, -(U-2), 0, 0, 1, 0]} for e in g.b.d[i:]]
    for A, B in ((((795, 0), (746, 0)), ((795, T-2.4), (787, U-2.4))), (((971.8, T-2.4), (979, U-2.4)), ((971.8, 0), (1020, 0)))): kapvlak(g, A, B, 150, 270, 30, 15, BAK, 9)
    W = [(795, 0), (795, T), (972, T), (972, 0)]; romp(g, W, [(17, 120), (17, 124), [(15.4, 125), (11.4, 128), (10, 132)], (10, 134), (7, 135), (7, 137)], N, 9)
    for x0, x1 in ((795, 822), (945, 972)): kern_(g, box(x0, 0, x1, T), 137, 150.4)
    for s, x in ((-1, 795), (1, 972)): g.vlak([(x, 137), (x+s*7, 137), *vloei([(x+s*7, 140), (x+s*5, 144), (x+s*3, 147), (x, 150.4)], 4)], T-2, 0)
    # het schildje midden op de lijst
    g.vlak([(870, 270.4), (899, 270.4), *vloei([(899, 276), (894, 280), (889.6, 281), (888.6, 290), (884.6, 298), (880.6, 290), (879.6, 281), (875, 280), (870, 276)], 4)], U+14, -U); stomp(g, [(872, 272), (897, 272), (896, 277), (884.6, 280), (873, 277)], U+14, 2, 2)
    # zijmuurtjes met de zuilen ervoor
    for s in (-1, 1):
        X = lambda x: c+s*(x-c); V2 = [(X(775), 0), (X(796), 32), (X(806), 32), (X(806), -22), (X(775), -22)]; n = 28
        for j in range(n): a, b = 339+(F-339)*j/n, 339+(F-339)*(j+1)/n; q = Polygon(V2); m = box(-9e3, 8 if j % 2 else -2, 9e3, 9e3); [kern_(g, d, a+.35, b-.35, BAK) for z in (m, box(-9e3, -9e3, 9e3, 7.4 if j % 2 else -2.6)) for d in delen(q.intersection(z))]
        kern_(g, Polygon(V2).buffer(-.7), 339.4, F-.4, MORTEL)
        for x, u in ((772, 12), (793.6, 37)):
            x = X(x); gedraaid(g, x, u, [(7.4, 419), [(8, 420), (9.4, 423), (9, 426)], (9, 427), [(9.6, 427.6), (11, 430), (10.6, 432)]]); [gedraaid(g, x, u, [(7.4, 353.4+6.6*j+.25), (7.4, 353.4+6.6*(j+1)-.25)], mat=BAK) for j in range(10)]; gedraaid(g, x, u, [(6.8, 353), (6.8, 420)], mat=MORTEL)
            gedraaid(g, x, u, [(12, 338), [(11.6, 339), (8.6, 343), (7.6, 348)], ('t', 349, 353.6, 9.4)]); vierkant_(g, x, u, [(12.4, 331), (12.4, 337), (11.4, 338.4)])
            q = Polygon([(x+a, u+b) for a, b in ((-11.6, -6), (-6, -11.6), (6, -11.6), (11.6, -6), (11.6, 6), (6, 11.6), (-6, 11.6), (-11.6, 6))]); kern_(g, q, 432, 450); kern_(g, box(x-11.6, u-11.6, x+11.6, u+11.6), 455, F); kern_(g, q.buffer(.0), 450, 455.2)
    g.baksteen((804, 330, 960, F), 30, 14, uit=-20, voeg=.7, diep=30)


# ---- Figuur 4 tot 8 ----
def blokpatroon(g, x0, y0, x1, y1, buiten, u, diep=9, s=23.4):
    """Vierkanten op hun punt: om en om drie stenen onder 45 graden en liggende lagen."""
    h = s/2; g.vlak(buiten, u-.8, diep, MORTEL)
    for j in range(int((y1-y0)/s)+2):
        for i in range(int((x1-x0)/s)+2):
            cx, cy = x0+s*i, y0+s*j; k = Polygon([(cx, cy-h), (cx+h, cy), (cx, cy+h), (cx-h, cy)]).buffer(-.35, join_style=2); e = 1 if j % 2 else -1; f = math.sqrt(.5); b = h*2*f/3
            for m in (-1, 0, 1):
                q = affinity.rotate(box(cx-h, cy+m*b-b/2+.35, cx+h, cy+m*b+b/2-.35), -e*45, origin=(cx, cy)).intersection(k).intersection(buiten); [g.vlak(d, u, diep, BAK) for d in delen(q)]
            cx, cy = cx+h, cy+h; k = Polygon([(cx, cy-h), (cx+h, cy), (cx, cy+h), (cx-h, cy)]).buffer(-.35, join_style=2)
            for m in range(6): [g.vlak(d, u, diep, BAK) for d in delen(box(cx-h, cy-h+m*s/6+.3, cx+h, cy-h+(m+1)*s/6-.3).intersection(k).intersection(buiten))]


def fig_4(g):
    """De schouw te Nantouillet: Gothische zuiltjes om de nis, daarboven een rechte boezem van baksteen met hoekblokken."""
    U, F, c = 40, 865, 231; V = [(86, 0), (109, U), (353, U), (376, 0)]; M = lambda x: 2*c-x
    # de zoldering erboven
    for i in range(12): g.vlak((78+26.6*i, 533, 88.6+26.6*i, 545.4), 76, 0, HOUT)
    for i in range(6): g.vlak((74+52*i+.3, 527, 74+52*(i+1)-.3, 532.8), 76, 0, HOUT)
    romp(g, V, [(9, 546), (9, 549), [(8.4, 550), (6, 553), (5, 556)], (3.6, 556.4), (3.6, 558), (0, 561.6)], N, 9)
    # de voorkant met hoekblokken en het patroon van baksteen
    H_ = [562, 579, 601, 622.4, 643.8, 665, 687]; Q = [(150 if i % 2 == 0 else 136.4) for i in range(6)]; veld_ = unary_union([box(q, a, 2*c-q, b) for q, a, b in zip(Q, H_, H_[1:])])
    for q, a, b in zip(Q, H_, H_[1:]): [g.vlak((x0, a+.35, x1, b-.35), U, 10) for x0, x1 in ((109, q-.35), (2*c-q+.35, 353))]
    blokpatroon(g, 125.8, 558.3, M(136), 687, veld_, U, 10); L = math.hypot(23, U)
    for p, q, s in ((V[0], V[1], 0), (V[2], V[3], 1)):                 # de schuine zijden: blok aan den hoek, verder baksteen
        def zij4(h, L):
            m = [(L*(.78 if i % 2 == 0 else .52)) for i in range(6)]; m = [(0, v) if not s else (L-v, L) for v in m]
            h.baksteen((0, 562, L, 687), 30, 14, [box(*((v[1] if not s else 0), a, (L if not s else v[0]), b)) for v, a, b in zip(m, H_, H_[1:])], 0, .7, BAK, 9)
            for v, a, b in zip(m, H_, H_[1:]): h.vlak((v[1]+.35, a+.35, L-.4, b-.35) if not s else (.4, a+.35, v[0]-.35, b-.35), 0, 9)
        op_vlak(g, p, q, zij4)
    kern_(g, Polygon([(100, -4), (113, U-9), (349, U-9), (362, -4)]), 562, 687, MORTEL)
    romp(g, V, [(10, 687.4), (10, 691), [(9.4, 693), (7, 695)], (6, 695.4), (6, 697), (3, 699.6)], N, 9)
    W = [(92, 0), (106, U-5), (356, U-5), (370, 0)]; romp(g, W, [(0, 699.6), (0, 712), ('t', 712.6, 718.6, 4.4), (.6, 719), (.6, 720), [(0, 720), (-6, 723), (-12, 727.6)], (-16, 728)], N, 17)
    x0, x1 = 125, 2*c-125; g.vlak(box(112, 700.4, 2*c-112, 712).difference(box(x0, 702.6, x1, 712)), U-1.6, 6); rand_(g, (x0, 702.6, x1, 711.8), 'r.6-1 h1.2-1.6', U-1.6)
    # de nis: posten met zuiltjes op hooge voeten
    for s in (0, 1):
        X = (lambda x: x) if not s else M; bk = lambda a, u0, b, u1, y0, y1, mat=N: kern_(g, box(min(X(a), X(b)), u0, max(X(a), X(b)), u1), y0, y1, mat)
        kern_(g, Polygon([(X(x), u) for x, u in ((99, -8), (99, 6), (110, 26), (142, 26), (142, -8))]), 718, F)
        for x, u, r in ((110.6, 27, 5), (127, 28, 5.6), (118.8, 27, 2.2)): gedraaid(g, X(x), u, [(r, 720), (r, 799), (r+.6, 799.6), (r+.6, 800.6), ('t', 800.6, 804, r+3), (r+1, 804.4), (r+.8, 806.6), ('t', 806.6, 810, r+4.2)])
        for x, u, r in ((110.6, 27, 9), (127, 28, 9.6)): q = Point(X(x), u).buffer(r*1.08, quad_segs=2); kern_(g, q, 810, 822.4); kern_(g, q.buffer(1.4, join_style=2), 822.4, F)
        bk(101.6, 0, 142, 27, 822.4, F)
        # het zwarte tusschendeel achter de zuiltjes sluit aan op den achterwand
    k = Point(c, 832).buffer(66, quad_segs=24); b = Point(c, 832).buffer(50, quad_segs=24); boog_ = k.difference(b).intersection(box(0, 0, 9e3, 832)); g.baksteen((142, 728, 2*c-142, F), 28, 15, [boog_], -8, .8, BAK, 8); g.vlak(boog_, -8.8, 7, MORTEL); g.boogstenen(c, 832, 50.4, 65.6, 26, -7.4, 180, 0, .8, BAK, 8)
    kern_(g, box(142, -9, 2*c-142, U-22), 722, 728.4)


def fig_5(g):
    """De schouw te Bourges: een hooge lijst met een fries van paneeltjes op gecanneleerde pilasters, in de nis een visgraatverband en een ijzeren haardplaat."""
    F, c = 865, 592.5; M = lambda x: 2*c-x
    leden_ = [(18, 500.4), (18, 502.6), (15, 503), (13.6, 508), (13.4, 511.6), [(12, 512), (8, 514), (5.6, 517)], (5.2, 518), (5.2, 527.4), (3.6, 528), (2, 530.6), ('t', 531, 535.6, 3.4), (0, 536), (0, 593.6), (1.6, 594), (1.6, 598), (2, 598.4), (2, 603.6), (3.6, 604), (3.6, 607), (2.6, 607.6), [(3, 608), (6, 610.6), (12, 613)], (13, 614), (13, 616.6), (11, 617), (9.4, 622), (8.4, 622.6), [(8, 623), (5, 627), (4, 631)], (1.6, 632), (0, 633.6), (0, 651), (1.6, 651.6), (2, 654), [(3, 655), (6, 657), (8, 659)], (8.4, 659.4), (8.4, 661), [(8, 661.4), (5, 663), (4, 666)], (0, 667)]
    R = ((434.6, 2*c-434.6, 30), (447.6, 2*c-447.6, 40), (447, 473.6, 44), (M(473.6), M(447), 44.2))
    for x0, x1, u in R: omtrek(g, x0, x1, -u, 0, leden_)
    omtrek(g, 434.6, 2*c-434.6, -30, 0, [(0, 667), (0, 692.6)]); omtrek(g, 447.6, 2*c-447.6, -40, 0, [(0, 667), (0, 676.4), (-.6, 677), (-2, 681.6), (-2.6, 682)]); [omtrek(g, a, b, -44, -8, [(0, 667), (0, 676.6), (-1.6, 677.4), (-3, 682)]) for a, b, _ in R[2:]]
    for x0, x1, u in R:                                               # versierde leden, op elk deel van de lijst
        V = [(x0, 0), (x0, u), (x1, u), (x1, 0)]; k = x1-x0 < 40; V = V if x0 != 447.6 and u != 40 else [(474, u), (711, u)]
        parels_ = lambda h, L: h.samen(lambda: [bol(h, L/n*(i+.5), 505.4, 2.2, 2, hoog=2.2, uit=0) for n in (max(2, round(L/12)),) for i in range(n)]+[bloemblad(h, L/n*i, 508, 5, 3, 0, 1.6, 0) for n in (max(2, round(L/12)),) for i in range(1, n)])
        rondom_(g, V, 14.4, parels_); rondom_(g, V, 5.2, lambda h, L: [h.vlak([(L/n*(i+.18), 519), (L/n*(i+.82), 519), (L/n*(i+.82), 522), (L/n*(i+.62), 526.4), (L/n*(i+.38), 526.4), (L/n*(i+.18), 522)], 1.6, 1, klein=.1) for n in (max(1, round(L/11.6)),) for i in range(n)])
        koord_(g, V, 1.2, 596, 1.7, 4); koord_(g, V, 9.8, 619.6, 2.2, 5.4)
    # het fries: paneeltjes met snijwerk
    for a, b, u in ((436.4, 446, 30), (450.4, 470.4, 44), (478, 507.6, 40), (512.6, 536, 40), (542, 575, 40), (580.6, 604.4, 40), (610, 643, 40), (M(536), M(512.6), 40), (M(507.6), M(478), 40), (M(470.4), M(450.4), 44), (M(446), M(436.4), 30)):
        rand_(g, (a, 538, b, 591.4), 'r.8+1 k1+.6 r.5-1.6', u, 1); w = b-a > 28; snijwerk(g, (a+1.6, 539.6, b-1.6, 589.8), u, 2.6, as_=None if 540 < a < 650 and w else (a+b)/2, grond=1, rond_op=1.2, cel=.45)
    for x in (460.6, M(460.6)): roosje(g, x, 642.4, 6.8, 5, 44)
    # pilasters met cannelures, de binnenrand en de achterliggende pilasters
    for s in (1, -1):
        X = lambda x: x if s > 0 else M(x); B = lambda a, b: (min(X(a), X(b)), max(X(a), X(b)))
        x0, x1 = B(448, 474); omtrek(g, x0, x1, -44, 0, [(0, 682), (0, 829)])
        x0, x1 = B(474, 480); g.b.d.append([N, 0, -40.8, -39, [round(v, 1) for i in range(26) for v in ((x0+x1)/2-.7+1.2*math.sin(i*1.3), g.H-(684+i*5.7))]+[round(v, 1) for i in range(25, -1, -1) for v in ((x0+x1)/2+.7+1.2*math.sin(i*1.3), g.H-(684+i*5.7))]])
        kern_(g, box(X(474.4) if s > 0 else X(480), -9, X(480) if s > 0 else X(474.4), 1), 676, 843); omtrek(g, *B(474.2, 479.6), -39.6, 0, [(0, 682.4), (0, 829)])
        x0, x1 = B(434.6, 447.8); omtrek(g, x0, x1, -30, 0, [(0, 692), (0, 829)]); rand_(g, (min(X(436.4), X(446)), 721, max(X(436.4), X(446)), 826), 'k.8+.8 r.4-1', 30, 1); ranken_ = lambda: snijwerk(g, (437.6, 722.4, 445, 825), 30, 1.8, grond=1, rond_op=1, cel=.45); ranken_() if s > 0 else gespiegeld(g, c, ranken_)
        for i in range(4): x = X(451.4+6.4*i); rand_(g, LineString([(x, 724), (x, 823)]).buffer(2.3, quad_segs=6), 'k.8+.8 r.3-.8', 44, 0)
        for i in range(4): x = X(451.4+6.4*i); g.vlak(LineString([(x, 791.6), (x, 822)]).buffer(1.5, quad_segs=6), 45, 1)
        # kapiteelen en voeten
        a, b = B(443.6, 478.4); omtrek(g, a+2, b-2, -45.4, -20, [(0, 682), (0, 684.4), (-1.4, 686)]); m = (a+b)/2; omtrek(g, *B(448, 474), -45, -10, [(1.6, 712.6), ('t', 713, 717, 4), (.6, 717.4), (.6, 720)])
        for q in (-1, 1): krul_om(g, m+q*12, 690, 4.2, q, 90, 1.4, .3, [(m+q*1, 686.4), (m+q*7, 685.6)], 46); blad_op(g, m+q*8.6, 696, 712, 9, 45, 3)
        blad_op(g, m, 690, 712, 11, 46, 3); bol(g, m, 688, 3, 3, hoog=4, uit=46); omtrek(g, *B(434.6, 447.6), -31, 0, [(5, 692.6), (5, 696), [(4.4, 698), (2, 704), (.6, 710)], ('t', 712.4, 716.6, 3), (.4, 717), (.4, 719.6)]); blad_op(g, X(441), 698, 712, 10, 32.4, 3)
        for (a, b), u in ((B(448, 480), 44), (B(434.6, 448.4), 30)): omtrek(g, a, b, -u, 0, [(0, 829), ('t', 829.4, 832.6, 3), (1, 833), (1, 834.6), ('t', 835, 839, 5), (4.6, 839.4), (4.6, 842)])
        a, b = B(442, 480); omtrek(g, a, b, -47, 0, [(0, 842), (0, F)]); a, b = B(430, 443); omtrek(g, a, b, -33, 0, [(0, 842), (0, F)])
    # de achterwand in visgraat, de plaat en de vloer van den haard
    plaat = unary_union([box(537, 734, 652, 818), Point(c, 740).buffer(25.6, quad_segs=16)]); wand = box(480, 676, 705, 843)
    for a, b, h in ((480, c, 45), (c, 705, -45)): visgraat(g, (a, 676, b, 843), -8, 6.1, 18, h, [plaat.buffer(-3)], 8)
    g.vlak((480, 676, 705, 843), -8.8, 10, MORTEL); g.vlak(plaat, -5, 3, IJZER); rand_(g, plaat, 't4+2.4', -5, 1, IJZER)
    for x, y in ((537, 734), (652, 734), (566, 734), (619, 734)): g.knop(x, y, 5.2, 'k5+4', -5, mat=IJZER)
    snijwerk(g, (541.6, 737.4, 647.4, 814), -5, 3.4, as_=591.6, grond=0, rond_op=1.6, cel=.5, mat=IJZER, binnen=box(541.6, 737.4, 647.4, 814).difference(Point(591.6, 762).buffer(26)))
    rand_(g, Point(591.6, 762).buffer(23, quad_segs=16), 't5+3.4', -5, 1, IJZER); stomp(g, [(581, 750), (602, 750), (602, 764), (598, 771), (591.6, 776), (585, 771), (581, 764)], -5, 3, 1.4, IJZER)
    [bol(g, 591.6+8*i, 744.6-2*(i == 0), 2.4, 3.4, hoog=3, uit=-4, mat=IJZER) for i in (-1, 0, 1)]; g.vlak((581.6, 747, 601.6, 749.6), -2, 3, IJZER); [bol(g, 591.6+dx, 760+dy, 2, 2.6, hoog=2, uit=-2.4, mat=IJZER) for dx, dy in ((-5, -4), (5, -4), (0, 5))]
    for i, (a, b) in enumerate(((843, 849), (849, 854.6), (854.6, 860), (860, F))): g.vlak((480, a+.2, 705, b-.2), 36+4*i, 10)


def hoornen(g, u):
    """Het fries van figuur 6: twee hoornen van overvloed, een kwast en gestrikte linten."""
    k = Klei((850, 616, 962, 666), .5); Q = lambda P, n=6: vloei(P, n)
    for s in (1, -1):
        X = lambda x: 906+s*(x-906); P = lambda *q: Q([(X(x), y) for x, y in q])
        k.streng(P((896, 625), (893, 634), (884, 640), (872, 642)), 13, 5, .4, 4).streng(P((873, 642), (862, 644), (854, 650), (852, 660)), 3.4, 2.6, .4, 2).streng(P((852, 660), (854, 663), (858, 662), (858, 658), (855, 658)), 2.4, 2.8).streng(P((863, 644), (874, 646), (878, 653), (874, 660), (871, 658)), 3, 2.6, .4, 1.8)
        k.streng(P((872, 641), (877, 634), (876, 627), (872, 627)), 3.6, 3, .4, 1.8).streng(P((905, 630), (900, 644), (893, 650), (886, 652), (886, 659), (882, 664), (875, 662), (869, 658)), 4, 3, .4, 2.4)
        for x, y, r in ((888, 621, 3.4), (893, 618.6, 3.4), (899, 619, 3.6), (903, 623, 3), (896, 623.6, 3.8), (890, 626, 2.8)): k.bol(X(x), y, r, r, 5.6)
        for i, h in enumerate((-10, 14, 38, 62, 86)): a = math.radians(h); k.blad([(X(852+1.4*math.sin(a)), 637-2*i*.4), (X(852+12*math.sin(a+.12)), 634-12*math.cos(a))], 4, 3.2, .4, .5)
        for i in range(3): k.groef(P((899-3*i, 628), (895-3*i, 636-i), (884, 640.6-2*i), (872, 642-.6*i)), 1, 1.4)
    k.streng([(906, 624), (906, 652)], 2, 2.6).bol(906, 627, 2, 2.6, 3).bol(906, 646, 1.8, 2, 3).blad([(906, 648), (906, 667)], 10, 5, .6, 1, .7).klaar(g, u, N, .3, None, 1, 4, 1)


def consolerank(g, u):
    """De bloemrank in het veld van een console."""
    k = Klei((868, 726, 950, 784), .5); P = lambda *q: vloei(list(q), 6)
    k.streng(P((948, 751), (932, 747), (920, 740), (908, 738), (894, 742), (885, 752), (880, 764), (876, 772)), 3, 3, .4, 2.2).streng(P((936, 748), (928, 742), (929, 734), (936, 733)), 3, 2.8, .4, 1.6).streng(P((938, 748), (926, 746), (920, 750), (924, 756)), 3, 2.8, .4, 1.6).streng(P((884, 753), (884, 761), (892, 762)), 3, 2.8, .4, 1.4).streng(P((881, 758), (876, 753), (879, 748)), 2.6, 2.6, .4, 1.4)
    k.blad(P((916, 739), (908, 744), (896, 753)), 12, 4.6, .6, .9, .45, .3, 5).blad(P((914, 738), (902, 733), (891, 737)), 6, 3.6, .5, .7).blad([(890, 744), (887, 733)], 5, 3.4, .5, .6).blad([(893, 743), (899, 732)], 5, 3.4, .5, .6)
    for a, l in ((-46, 9), (0, 14), (46, 9)): k.blad([(877, 766), (877+l*math.sin(math.radians(a))*.8-2*(a == 0), 766+l*math.cos(math.radians(a)))], 5.4, 4, .5, .7)
    for a, l in ((-30, 9), (30, 9), (90, 7)): k.blad([(918, 741), (918+l*math.sin(math.radians(a)), 741-l*math.cos(math.radians(a)))], 5, 3.6, .5, .6)
    k.klaar(g, u, N, .3, None, 1, 4, 1)


def fig_6(g):
    """De schouw te Gubbio van opzij: een hellende boezem op een hoofdgestel, dat op twee groote consolen rust."""
    W, X = 190, 964; V = [(845, 0), (X, 0), (X, -W), (845, -W)]
    g.vlak([(845, 505), (944, 505), (955.4, 576), (845, 576)], -8, W-8)
    P = [(45, 576.4), (45, 577.6), (43, 578), [(42, 579), (37, 583), (34, 584.4)], (31, 585), (31, 592), (28, 592.4), [(27.6, 593), (23, 597), (19.6, 598.6)], (17, 599), (13.6, 606), (11, 606.4), [(10, 607), (7, 611), (3.4, 612.6)], (0, 613.6), (0, 667), (5, 667.6), (5, 671), [(4.6, 673), (2.4, 677)], (2, 681), (1.4, 681.6), (1.4, 690.6), (2.6, 691), (2, 695), (0, 696), (-.6, 705), (-1.4, 705.6), (-2, 714)]
    romp(g, V, P, N, 6, lijf=V, knip=box(845, -9e3, 9e3, 9e3)); eieren_(g, V, 37, 578.6, 584, 22, 3); tanden_(g, V, 31, 586, 591, 4.4, 1.6); eieren_(g, V, 22.4, 593, 598.4, 21, 3); tanden_(g, V, 15, 599.6, 605.6, 4.6, 2)
    # het fries met twee hoornen van overvloed en een kwast
    for p, q in zip(V, V[1:]):
        def fries_(h, L):
            n = max(1, round(L/112)); s = L/n
            for i in range(n):
                rand_(h, (s*i+4.6, 616, s*(i+1)-4, 665.4), 'r.6+.8 k1+.6 r.5-1.4', 0, 1); w = Bouw(); w.X = 9e3; hoornen(Gevel(w, h.H), 0); k = s/119; h.b.d.append({'g': w.d, 'm': [round(k, 4), 0, 0, round(s*i-846.4*k, 2), 0, 1, 0, 0, 0, 0, 1, 0]})
        op_vlak(g, p, q, fries_)
    for u in (0, -W+27):                                               # consolen met pilasters
        onder = vloei([(962, 740), (961, 748), (952, 757), (936, 762), (912, 766), (893, 771), (880, 778), (875, 787)], 5); g.vlak([(847, 714), (959.6, 714), (959.6, 732), *onder, (868, 790), (857.4, 794), (847, 794)], u-2, 25-u)
        v = u-2; g.vlak(Polygon([(857.4, 714), (960, 714), (960, 724.6), (868, 724.6), (868, 790), (857.4, 794)]), v+2, 3); steel(g, onder, 1.5, 1.5, v+.3); steel(g, [(x-.6, y-4) for x, y in onder[2:]], 1., 1., v)
        krul_om(g, 952.4, 739.4, 9.6, 1, 0, 2.2, .24, None, v+.4); krul_om(g, 880, 786, 6.8, -1, 180, 2, .24, None, v+.4); g.vlak(Point(952.4, 739.4).buffer(9.8), v+.5, 24-v); g.vlak(Point(880, 786.4).buffer(7), v+.5, 24-v)
        consolerank(g, v)
        kern_(g, box(845, u-24, 850, u-3), 794, 832); omtrek(g, 845, 851, -u+3, -u+24, [(4.6, 794), (4.6, 798), (3.4, 798.6), (3, 803.6), (2, 804), (-.4, 818), ('t', 818, 821, 1.4), (-.6, 821.6), (-1, 832)]); [bol(g, 851.6, y, 3.4, 3.4, hoog=3, uit=u-3.4) for y in (810, 817.6)]
    g.vlak((833, 505, 845, 832), 10, W+10)


def fries7(k):
    """Het fries boven het relief: een doek in het midden, aan weerszijden een kind tusschen het loofwerk."""
    c = 391.8; k.vorm(box(228, 942, 556, 973), 2, 1); k.vorm(Polygon(vloei([(350, 943), (434, 943), (428, 962), (414, 968), (392, 974), (370, 968), (358, 962)], 4)), 5.4, 7)
    for x in (366, 380, 392, 404, 418): k.streng(vloei([(c+(x-c)*1.3, 944), (c+(x-c)*.9, 958), (c+(x-c)*.7, 970)], 5), 7, 6.6, 2, 5)
    for s in (1, -1):
        X = lambda x: c+s*(x-c); P = lambda *q: vloei([(X(x), y) for x, y in q], 6)
        k.bol(X(319), 952, 7, 7.6, 8).bol(X(311), 962, 9, 7, 6.4).streng(P((326, 958), (336, 962), (346, 954)), 6, 6, 1, 4).streng(P((306, 966), (296, 970), (286, 964)), 6.6, 6, 1, 4)
        k.streng(P((282, 950), (272, 944), (258, 945), (252, 956), (260, 966), (272, 963), (272, 954), (264, 954)), 5, 5.4, 1, 3).bol(X(264), 957, 4.4, 4.4, 6.4).streng(P((252, 958), (242, 966), (232, 958), (238, 948), (246, 950)), 5, 5, 1, 3).blad(P((282, 966), (292, 954), (300, 944)), 9, 5.6, 1, .8, .45, .3, 4)


def fig_7(g):
    """De schouw te Châlons-sur-Marne: een reliëf tusschen twee karyatiden, een mantel op hermpilasters en een gegoten haardplaat met haardbokken."""
    A, U, F, c = 26, 46, 1470, 391.8; M = lambda x: 2*c-x; Va = [(163, 0), (163, A), (M(163), A), (M(163), 0)]; Vm = [(162, 0), (162, U), (M(162), U), (M(162), 0)]
    # de bovenste kroonlijst
    romp(g, Va, [(43, 901.4), (43, 903.6), [(42, 904), (34, 906), (32, 909.6)], (31, 910), (30, 914), (29, 914.4), (29, 921), (20, 921.4), [(19.4, 922), (18, 926), (13, 930)], (7, 931), (7, 939), (2, 939.6), (2, 941.4), (0, 942), (0, 1122.4)], N, 8)
    rondom_(g, Va, 30.6, lambda h, L: h.samen(lambda: [bloemblad(h, L/n*(i+.5), 910, 4, 5, 180, 1.4, 0) for n in (round(L/7.4),) for i in range(n)])); eieren_(g, Va, 15.6, 922.4, 930, 11.7, 3.4); tanden_(g, Va, 7, 932, 938.6, 9, 4.4)
    # het fries boven het relief, de omlijsting en het relief zelf
    beeld_48(g, (228, 942.4, M(228), 972.6), fries7, .55, A, 1.4, N, 1.2, .4, 0, 0, None, B_85); rand_(g, (222, 973, M(222), 1121.6), 'r1+2.4 r1.6-1 k2.4+1.4 r7+0 k1.6-1.4', A, 1); koord_(g, [(222.6, A), (M(222.6), A)], 2, 975, 1.1, 3.4)
    rand_(g, (237.6, 990.6, M(237.6), 1108.6), 'r.8+1 t4+2 r.8-1', A, 1)
    for i in range(27): [g.vlak((242+11.3*i, y-1, 249+11.3*i, y+1), A+3.4, 2, klein=.1) for y in (992.6, 1106.6)]
    def tafereel(k):
        """De Samaritaansche vrouw bij de put."""
        k.vorm(box(241.6, 994.6, 542, 1104.6), 1.6, 1); k.vorm(Polygon([(241, 1078), (300, 1090), (400, 1098), (542, 1078), (542, 1105), (241, 1105)]), 2.6, 9)
        k.streng(vloei([(252, 1104), (254, 1070), (252, 1034), (262, 1000)], 6), 13, 5, 0, 9); [k.bol(x, y, r, r*.8, 5) for x, y, r in ((258, 1004, 13), (276, 1002, 12), (248, 1018, 9), (270, 1020, 10), (286, 1010, 7), (284, 1024, 7))]
        k.vorm(Polygon([(299, 1010), (324, 1006), (324, 1041), (299, 1041)]), 4.4, 1.6).vorm(Polygon([(300, 1000), (312, 994.6), (324, 1006), (300, 1011)]), 5, 2).vorm(Polygon([(324, 1006), (320, 995), (346, 1006), (350, 1014)]), 4, 2).vorm(box(324, 1012, 348, 1036), 3.2, 1.6)
        k.bol(286, 1053, 8, 9, 4.4).bol(275, 1056, 6, 12, 4.6).streng([(270, 1064), (268, 1080)], 5, 3.6).streng([(290, 1060), (293, 1079)], 4, 3.4).streng([(292, 1062), (300, 1066), (301, 1074)], 3.6, 3)   # de lastdieren
        k.vorm(Point(402, 1048).buffer(31, quad_segs=12).intersection(box(371, 1038, 433, 1060)), 6.6, 5).vorm(Polygon([(373, 1050), (432, 1050), (430, 1098), (402, 1101.6), (375, 1098)]), 7.6, 22).bol(401, 1046, 25, 7, .6, 0, 0)
        k.h = np.where(((k.X-401)/24)**2+((k.Y-1046.6)/6.4)**2 < 1, np.minimum(k.h, 3.4), k.h)
        k.streng([(394, 994), (394, 1040)], 10, 3.2)                   # de paal van de put
        k.bol(359, 1018, 9, 11, 9.6).vorm(Polygon(vloei([(344, 1030), (358, 1026), (376, 1034), (384, 1046), (368, 1060), (372, 1076), (366, 1100), (330, 1100), (330, 1080), (322, 1070), (338, 1056)], 4)), 8.6, 9).streng(vloei([(348, 1034), (334, 1048), (316, 1054)], 4), 8, 9.4, 1, 5).streng(vloei([(372, 1036), (384, 1042)], 4), 7, 9, 1, 5).streng(vloei([(352, 1064), (334, 1070), (328, 1096)], 5), 13, 9.6, 1, 8).bol(332, 1101, 7, 3.4, 6)
        k.bol(454, 1008, 8.6, 11, 9.6).vorm(Polygon(vloei([(444, 1022), (462, 1020), (474, 1028), (478, 1048), (482, 1076), (482, 1102), (438, 1102), (440, 1070), (446, 1048), (440, 1036)], 4)), 8.8, 11).streng(vloei([(446, 1026), (436, 1034), (428, 1024)], 4), 7, 9.4, 1, 5).streng(vloei([(472, 1030), (474, 1042), (456, 1046)], 4), 7, 9.6, 1, 5).bol(427, 1034, 7, 10, 7).streng(vloei([(404, 996), (420, 1008), (428, 1022)], 4), 5, 5)
        [k.vorm(box(*v), h, 1.4) for *v, h in ((490, 1004, 512, 1026, 3), (524, 996, 541, 1014, 3), (526, 1030, 541, 1062, 3.6), (504, 996, 511, 1006, 3.4))]; k.bol(509, 1094, 8, 8, 6).bol(509, 1103, 6, 2, 5).streng([(500, 1088), (517, 1087)], 3, 6)
        k.streng(vloei([(484, 1068), (510, 1062), (540, 1066)], 4), 7, 3)
    beeld_48(g, (241, 994, 542.6, 1105.2), tafereel, .7, A-1.4, 1.1, N, 2, .45, 1, 0, None, B_85)
    # de karyatiden
    def kar(k):
        k.bol(170, 1088, 13, 24, 5).streng(vloei([(166, 1108), (176, 1121), (184, 1106)], 4), 8, 5).bol(170, 1052, 11, 9, 6).bol(212, 1098, 12, 22, 6)
        k.streng(vloei([(203, 1030), (208, 1052), (205, 1078), (206, 1106)], 6), 13, 7, .4, 8).streng(vloei([(218, 1024), (212, 1048), (219, 1078), (214, 1114)], 5), 9, 5.4, .4, 7)
        k.streng(vloei([(173, 1010), (170, 1024), (172, 1040)], 5), 11, 6, .4, 8)
        # romp, heup en standbeen
        k.vorm(Polygon(vloei([(184, 971), (178, 980), (180, 998), (181, 1012), (177, 1030), (178, 1048), (183, 1064), (185, 1082), (186, 1098), (189, 1112), (186, 1119), (198, 1119), (196, 1104), (196, 1086), (197, 1066), (199, 1046), (203, 1030), (206, 1014), (211, 996), (214, 980), (208, 969), (196, 968)], 5)), 13, 11)
        k.bult(193, 1034, 13, 16, 3).bult(190, 1062, 7, 22, 3).bult(191, 1096, 5, 14, 1.6).bult(187, 990, 7, 7, 2.4).bult(203, 989, 7, 7, 2.4).bult(194, 1016, 10, 11, 1.8).bult(191, 1080, 5, 5, 1.2).groef(vloei([(195, 976), (195, 996), (194, 1014)], 4), 3, 1.2).groef([(180, 1022), (190, 1034), (196, 1038)], 3, 1.6).groef([(203, 1024), (198, 1036)], 3, 1.6)
        k.streng(vloei([(181, 978), (174, 992), (174, 1006), (181, 1012)], 5), 9, 12, 1, 6).streng(vloei([(207, 974), (217, 964), (218, 957), (210, 948), (203, 946)], 5), 9.6, 13, 1, 6)
        k.streng([(193, 976), (188, 962)], 9, 13)
    beeld_48(g, (163.4, 942, 227, 1122), kar, .6, A, .9, N, 2.4, .5, 0, 0, None, B_85); gespiegeld(g, c, lambda: beeld_48(g, (163.4, 942, 227, 1122), kar, .6, A, .9, N, 2.4, .5, 0, 0, None, B_85))
    hoofd_ = lambda: kop(g, 186, 956, 19, A+5, 'krul'); hoofd_(); gespiegeld(g, c, hoofd_)
    for x in (194, M(194)): g.vlak((x-22, 1118, x+22, 1122.4), A+15, 1)
    romp(g, [(176, 0), (176, U-8), (M(176), U-8), (M(176), 0)], [(0, 1122.4), (0, 1128)])
    # het hoofdgestel van den mantel
    romp(g, Vm, [(20, 1128), (20, 1129.6), [(19, 1130), (14, 1132), (12, 1136)], (11.4, 1136.6), (11.4, 1139), (9, 1139.4), (9, 1145), (6, 1145.6), [(5.6, 1146), (4, 1150), (1, 1153.4)], (0, 1154), (0, 1172.6), (1, 1173), (2.4, 1174), (2.4, 1177.4), (-2, 1178.4), (-2, 1186.6), (-3, 1187), (-3, 1190.6)], N, 8); eieren_(g, Vm, 3.4, 1146.6, 1152.6, 12, 2.6)
    snijwerk(g, (163, 1155, c, 1172), U, 2.6, grond=1, rond_op=1.2, cel=.5); gespiegeld(g, c, lambda: snijwerk(g, (163, 1155, c, 1172), U, 2.6, grond=1, rond_op=1.2, cel=.5)); koord_(g, Vm, 11.4, 1137.8, .9, 3)
    def post():
        x0, x1 = 167.6, 218; g.vlak((x0, 1190, x1, F), 24, 10); m = 193.4
        omtrek(g, x0-.6, x1+.6, -U+4, -20, [(0, 1190.6), (0, 1206)]); [stomp(g, v, U-4, 2, 2.4) for v in ((168.6, 1192, 176, 1205), (211, 1192, 218, 1205))]; stomp(g, (179, 1192.4, 209, 1204.6), U-4, 2.4, 3.4)
        g.vlak([(173, 1206), (213, 1206), (212, 1300), (174, 1300)], U-12, 1); g.vlak([(176, 1240), (211, 1240), (209.6, 1295.4), (177, 1295.4)], U-9, 1); rand_(g, [(176, 1240), (211, 1240), (209.6, 1295.4), (177, 1295.4)], 'r1.2+1 h2.4-1.6', U-9, 1)
        kop(g, m, 1221, 25, U-10, 'golf', N, .7, 0); omtrek(g, 173, 213, -U+10, -20, [(0, 1295.8), (1.4, 1296.4), (1.4, 1299), (0, 1299.6)])
        g.vlak([(173.6, 1300), (212.6, 1300), (208.4, 1400), (177.8, 1400)], U-12, 1); q = [(176.4, 1303), (210, 1303), (206.4, 1397), (180, 1397)]; rand_(g, q, 'r1.4+2 h2.4-2', U-12, 1); snijwerk(g, (178, 1301.6, 209, 1358), U-12, 4.4, grond=0, rond_op=1.8, cel=.5, sluit=1.4)
        omtrek(g, x0, x1, -U+8, -20, [(0, 1400), (.6, 1401), (2.4, 1404), ('t', 1404, 1413.6, 3), (0, 1414)]); omtrek(g, x0, x1, -U+8, -10, [(0, 1414), (0, 1457.6), (2, 1459), (2, F)]); rand_(g, (173, 1419, 212.6, 1454), 'r1+1 r3+0 k1.6-1 r2+0 k1+1', U-8, 1)
    post(); gespiegeld(g, c, post)
    for x in (176.6, 574.4): snijwerk(g, (x, 1423.6, x+32, 1449.4), U-8, 1.6, grond=2, rond_op=.9, cel=.4)   # de naam van den maker en het jaartal
    # de achterwand: stenen onder 45 graden tusschen strekkenlagen, en de haardplaat
    for a, b, h in ((1190, 1236, -45), (1256, 1282, 45), (1282, 1308, -45), (1326, 1353, -45), (1353, 1380, 45), (1400, 1426, 45), (1426, 1452, -45)): visgraat(g, (218, a+.3, M(218), b-.3), -9, 5.9, 400, h, (), 8)
    for a, b in ((1236, 1256), (1308, 1326), (1380, 1400), (1452, F)): g.baksteen((218, a, M(218), b), 2, 29, uit=-9, voeg=.8, diep=9)
    haardplaat(g, c, M); haardbok(g, 326); haardbok(g, M(326), 1)
    for u, r, y, a, b in ((8, 17, 1409, 300, M(300)), (-3, 14, 1398, 306, M(296)), (12, 11, 1423, 296, M(310))): blok_hout(g, a, b, u, y, r)


def blok_hout(g, x0, x1, u, y, r):
    """Een blok brandhout, liggend langs x, met een ruwe bast."""
    q = [(-u+r*(1+.06*math.sin(3*t)+.04*math.sin(7*t))*math.cos(t), y+r*(1+.05*math.sin(4*t))*math.sin(t)) for t in (2*math.pi*i/26 for i in range(26))]; g.zet(HOUT, 1, x0, x1, [round(v, 2) for d, h in q for v in (d, g.H-h)]); s = Polygon([(d, h) for d, h in q])
    for x, e in ((x0, -.4), (x1, .4)): g.zet(KOPS, 1, *sorted((x, x+e)), [round(v, 2) for d, h in list(s.buffer(-1.6).exterior.coords)[:-1] for v in (d, g.H-h)])


def haardplaat(g, c, M):
    """De gegoten plaat: meanders, eierlijst, rolwerk en een schild met een monogram."""
    Z = -9; q = Polygon([(262, 1262), (326, 1262), (326, 1236), (344, 1240), (372, 1232), (386, 1223), (c, 1222), (c, 1412), (262, 1412)]).union(Polygon([(316, 1240), (c, 1240), (c, 1251), (322, 1251)])).union(Polygon(vloei([(259, 1262.6), (258, 1252), (266, 1244), (280, 1245), (291, 1256), (326, 1258)], 4)+[(326, 1262.6)])).union(Polygon(vloei([(263, 1290), (257, 1306), (261, 1326), (268, 1352), (270, 1400)], 4)+[(285, 1400), (285, 1290)])); q = unary_union([q, affinity.scale(q, -1, 1, origin=(c, 0))]); g.vlak(q, Z+3, 3, IJZER)
    omtrek(g, 264, M(264), -4, 9, [(0, 1411), (0, 1448), (1, 1449), (2, 1453), (0, 1454), (2, 1458), (2, 1470)], mat=IJZER); u = Z+3
    for x0, x1 in ((270, 283), (289, 350), (356, M(356)), (M(350), M(289)), (M(283), M(270))): rand_(g, (x0, 1415.4, x1, 1449), 'r1.2+1 h1.6-1.6', 4, 1, IJZER)
    for x0, y0, x1, y1 in ((326, 1250, M(326), 1263), (262, 1262.6, 337, 1273), (M(337), 1262.6, M(262), 1273)): rand_(g, (x0, y0, x1, y1), 'r1+1.6 r.4-1', u, 1, IJZER)
    meander_(g, 328, 1251.6, 10, 13, u, IJZER); meander_(g, 263.6, 1263.6, 8.8, 8, u, IJZER); meander_(g, M(335.4), 1263.6, 8.8, 8, u, IJZER)
    for x in (272.4, M(282.4)): rand_(g, (x, 1273.6, x+10, 1411), 'r.8+1.6 r.4-1', u, 1, IJZER); meander_(g, x+1, 1275, 8.6, 15, u, IJZER, 1)
    for x0, y0, x1, y1 in ((283.4, 1273.6, 296, 1411), (M(296), 1273.6, M(283.4), 1411)): rand_(g, (x0, y0, x1, y1), 'r1+1.4 r.4-1', u, 1, IJZER); g.samen(lambda: [bol(g, (x0+x1)/2, 1280+10.4*i, 2.6, 3.4, hoog=2.4, uit=u, mat=IJZER) for i in range(13)])
    g.samen(lambda: [bol(g, 303+10.4*i, 1271.6 if 337 < 303+10.4*i < M(337) else 1278, 3, 2.6, hoog=2.4, uit=u, mat=IJZER) for i in range(18)])
    R = lambda P, r=1.5: steel(g, P, r, r*.8, u, 1.2, IJZER)
    for s in (1, -1):
        X = (lambda x: x) if s > 0 else M; K = lambda x, y, r, k, b=90, sl=1.6, aan=None: krul_om(g, X(x), y, r, k*s, b if s > 0 else 180-b, sl, .3, None if aan is None else vloei([(X(a), h) for a, h in aan], 5), u, IJZER)
        K(380, 1238, 9.6, -1, 90, 2, [(312, 1238), (336, 1239), (356, 1232), (372, 1227)]); [bol(g, X(x), 1238-(x-330)*.18, 1.2, 1.2, hoog=2, uit=u, mat=IJZER) for x in range(334, 370, 6)]; K(267, 1254, 8, -1, 90, 1.6, [(302, 1258), (290, 1254), (282, 1244)]); K(266, 1308, 8, 1, 270, 1.5, [(271, 1354), (268, 1330)]); K(318, 1258, 6, 1, 90)
        K(363, 1290, 7, 1, 90, 1.5, [(346, 1312), (346, 1296), (353, 1286)]); K(330, 1286, 6, 1, 90, 1.4, [(300, 1282), (318, 1282)]); K(300, 1288, 7, -1, 90, 1.5); R(vloei([(X(352), 1330), (X(342), 1322), (X(342), 1304)], 4)); R(vloei([(X(352), 1346), (X(342), 1352), (X(341), 1368), (X(356), 1382)], 4)); K(298, 1325, 6, 1, 270, 1.4); K(298, 1350, 6, -1, 90, 1.4); R(vloei([(X(300), 1306), (X(309), 1322), (X(309), 1344), (X(300), 1364)], 5)); [K(x, 1380, 4, 1) for x in (364, 382)]; bloemblad(g, X(386), 1221, 13, 6, -28*s, 3, u, mat=IJZER)
    bloemblad(g, c, 1221, 16, 7, 0, 3.4, u, mat=IJZER); kop(g, c, 1278, 27, u, 'blad', IJZER); y = 1338
    for r, l in ((42, 't4+3.4'), (33.6, 't2.4+2')): rand_(g, Point(c, y).buffer(r, quad_segs=20), l, u, 1, IJZER)
    for x in (-15, 15): omtrek(g, c+x-3, c+x+3, -u-3, -u+1, [(2.4, 1318), (2.4, 1320), (0, 1320.6), (0, 1353), (2.4, 1353.6), (2.4, 1355.6)], mat=IJZER)
    g.vlak((c-13, 1336, c+13, 1339), u+2.4, 3, IJZER); g.samen(lambda: [bol(g, c+dx, 1345+dy, 3.4, a, hoog=3.4, uit=u, mat=IJZER) for dx, dy, a in ((-3, 0, 16), (3, 2, 17), (0, 10, 10))]); [bloemblad(g, c, 1320, 12, 6, a, 3, u, mat=IJZER) for a in (-70, 70, -20, 20)]; R(vloei([(c-3, 1322), (c+5, 1330), (c-5, 1338), (c, 1346)], 4), 1)


def haardbok(g, x, vrouw=0):
    """Een haardbok: drie gebogen pooten, een gecanneleerde schacht en een schild met een kopje."""
    U, m = 33, KOPER
    gedraaid(g, x, U, [(11.6, 1349), ('t', 1349, 1352, 13), (11, 1353), (10.4, 1358), ('t', 1358.4, 1361.4, 12.4), (9, 1362)], mat=m); gedraaid(g, x, U, [(8.6, 1362), (4.8, 1424)], (10, .8), 0, m); gedraaid(g, x, U, [(5, 1424), ('t', 1424, 1427, 9.6), (7, 1427.4), (7, 1430), ('t', 1430, 1433, 11), (5, 1434), (5, 1438)], mat=m); kern_(g, box(x-13, U-6, x+13, U+6), 1435, 1440, m)
    g.vlak(Point(x, 1330).buffer(17.4, quad_segs=14).union(box(x-12, 1330, x+12, 1350)), U+2, -U+4, m); rand_(g, Point(x, 1330).buffer(17.4, quad_segs=14), 't4+3', U+2, 1, m); kop(g, x, 1332, 17, U+2, 'golf', m, 0 if vrouw else .6, vrouw); krul_om(g, x+7, 1316, 5, 1, 90, 1.4, .34, None, U+4, m); bloemblad(g, x, 1314, 10, 7, 20, 3, U+2, mat=m)
    for a in (-1, 1): steel(g, vloei([(x+a*8, 1440), (x+a*15, 1444), (x+a*19, 1454), (x+a*25, 1462)], 5), 3.4, 2.4, U, mat=m); bol(g, x+a*28, 1466, 5, 3.6, hoog=6, uit=U-3, mat=m); [bol(g, x+a*(30+i*.6), 1468, 1.6, 1.8, hoog=3+2*i, uit=U-3, mat=m) for i in range(3)]; g.vlak([(x+a*13.6, 1355), (x+a*16, 1355), (x+a*14.6, 1370), (x+a*12.4, 1370)][::a], U+3, -U+6, m, klein=.5)
    g.vlak((x-3.4, 1440, x+3.4, 1467), U, -U+6, m); kern_(g, box(x-3, 0, x+3, U-4), 1434.6, 1440, m); kern_(g, box(x-3, 1, x+3, 7), 1440, 1470, m)


def fig_8(g):
    """Een halve schouw, doorgesneden op de as: een beschilderde schuine boezem met leliën, een bewerkte balk en een zuiltje op den hoek."""
    F, x = 1475, 748; Vb, Vt = [(x, 62), (912, 62), (960, 0)], [(x, 18), (872, 18), (887, 0)]; B_ = lambda V: dict(lijf=[(x-40, V[0][1]), *V, (V[-1][0], -40), (x-40, -40)], knip=box(x, 0, 9e3, 9e3))
    romp(g, Vt, [(-14, 932), (-11, 961), (8, 975), (5, 981), [(1, 981.6), (-1.4, 985), (1, 988)], ('t', 988.4, 994, 3.6)], N, 6, **B_(Vt)); op_schuin(g, (x, 7), (872, 7), lambda h: rand_(h, [(x+.4, 937), (859.6, 937), (862.4, 957.6), (x+.4, 957.6)], 'k1+.6 r.5-1.2', 0, 1), x, 872, 961, (0, -.1))
    # de schuine boezem: voorvlak en schuin zijvlak, met een ruitnet van cellen
    lu = (18-60)/206
    kapvlak(g, ((x, 18), (x, 60)), ((872, 18), (908, 60)), 994, 1200, 1, 900, N, 12, 0); kapvlak(g, ((872, 18), (908, 60)), ((887, 0), (958, 0)), 994, 1200, 1, 900, N, 12, 0)
    def leliën(h, vlak_, X0, n):
        rand_(h, vlak_, 'r1+1.4 k1.2-1.4', 0, 1, N); v = Polygon(vlak_).buffer(-2, join_style=2); h.vlak(v, .4, .2, RO); cel_ = lambda a, b: unary_union([*[Point(a+7.4*p, b+7.4*q).buffer(8.4, quad_segs=5) for p, q in ((1, 0), (-1, 0), (0, 1), (0, -1))], box(a-10.6, b-10.6, a+10.6, b+10.6)])
        for j in range(-1, 7):
            for i in range(-1, n):
                a, b = X0+33*i, 1015+32.6*j; zet_ = lambda p, u, mat: [h.vlak(d, u, 1.2, mat) for d in delen(p.intersection(v)) if d.area > 1]
                zet_(cel_(a, b), 1.8, BL); zet_(lelie(a, b, 12.6), 2.9, GE); p, q = a+16.5, b+16.3; zet_(unary_union([Point(p+4.2*e, q+4.2*f).buffer(2.9, quad_segs=4) for e, f in ((1, 0), (-1, 0), (0, 1), (0, -1))]+[box(p-2.4, q-2.4, p+2.4, q+2.4)]), 1.8, WI)
    op_schuin(g, (x, 60), (908, 60), lambda h: leliën(h, [(x+2, 999), (870, 999), (903, 1194.6), (x+2, 1194.6)], 765, 6), x, 908, 1200, (0, lu)); L = math.dist((908, 60), (958, 0)); t = ((887-872)*50+18*60)/L
    # op het zijvlak loopt de tekening van den hoek (0) naar den muur (L); boven is het vlak smaller
    d0 = (872-908)*50/L+(18-60)*-60/L; op_schuin(g, (908, 60), (958, 0), lambda h: leliën(h, [(d0+4, 999), (d0+t-3, 999), (L-5, 1194.6), (4, 1194.6)], L/2-33+4, 5), 0, None, 1200, tuple(v/206 for v in np.array([872-908, 18-60])-d0*np.array([50, -60])/L))
    romp(g, Vb, [(-1.6, 1199.6), (16, 1207), (15.4, 1210.6), (13, 1211), (12.6, 1213), (9.6, 1213.6), (8, 1216), (3.4, 1232), (3, 1233), (4.4, 1234), (4.4, 1236), (1, 1236.6), (0, 1239), (0, 1281.6), (-1.6, 1282), (-1.6, 1287), (-.6, 1287.6), ('t', 1288, 1296, 1)], N, 6, **B_(Vb))
    def knoppen_(h, L):
        n = max(1, round(L/17)); h.samen(lambda: [f for i in range(n) for s in (L/n*(i+.5),) for f in (bloemblad(h, s, 1232, 15, 8, 0, 4, 0), bloemblad(h, s-4, 1232, 9, 5, -24, 3, 0), bloemblad(h, s+4, 1232, 9, 5, 24, 3, 0))]); h.samen(lambda: [bol(h, L/n*i, 1228, 3, 3.4, hoog=3, uit=0) for i in range(1, n)])
    rondom_(g, Vb, 5, knoppen_)
    snijwerk(g, (x+.6, 1242, 876.6, 1277.4), 62, 2.4, grond=2, rond_op=1, cel=.4); rand_(g, (878, 1241.4, 910, 1299), 'r1+1 k1-1', 63.8, 1); omtrek(g, 877, 912, -63.8, -40, [(0, 1239.4), (0, 1300), (.8, 1300.4), (.8, 1302)]); snijwerk(g, (880.6, 1243, 908, 1296.6), 63.8, 2.4, grond=2, rond_op=1, cel=.4)
    op_schuin(g, (912, 62), (960, 0), lambda h: (rand_(h, (915, 1241.4, 957.6, 1280), 'r1+1 k1-1', 0, 1), snijwerk(h, (917, 1243, 955.6, 1278), 0, 2.4, grond=2, rond_op=1, cel=.4)), 913, 960)
    rondom_(g, Vb, 1, lambda h, L: [h.vlak(LineString([(L/n*(i+.5*j), 1294.4-5*(j % 2)) for j in range(3)]).buffer(.8, cap_style=2, join_style=2), 1.2, 1, klein=.1) for n in (max(1, round(L/12)),) for i in range(n)])
    # de zuil, de zijwand en de achterwand
    c, u = 894.6, 46; gedraaid(g, c, u, [(13, 1307), [(12.6, 1308), (10.6, 1313), (9, 1321)], (8.6, 1322), ('t', 1324, 1328, 11)]); vierkant_(g, c, u, [(16.6, 1302), (16.6, 1305), (14.6, 1308)])
    for a in range(0, 360, 60): rondom_as(g, c, u, a, lambda: (bloemblad(g, c, 1323, 15, 9, 0, 3, u+8.6), bol(g, c, 1311, 4, 3.4, hoog=5, uit=u+10)))
    gedraaid(g, c, u, [(8.8, 1328), (9.2, 1430), ('t', 1430, 1433.6, 11.4), (9.6, 1434), (10, 1436), ('t', 1436, 1440, 16.4)]); omtrek(g, c-14, c+14, -u-14, -u+14, [(2.6, 1440), (0, 1441.6), (0, 1451), (1.6, 1452), (1.6, 1454), (3.6, 1457), (3.6, F)])
    for k in range(2):                                                 # een rank die om de schacht draait
        P = [(180*k+i*20, 1334+i*5.2) for i in range(19)]
        for (a, y), (e, z) in zip(P, P[1:]): rondom_as(g, c, u, (a+e)/2, lambda: (steel(g, [(c-1.8, y), (c+1.8, z)], 1.1, 1.1, u+8.8), *([bloemblad(g, c, (y+z)/2, 9, 5, 40, 2, u+8.8), krul_om(g, c-2, (y+z)/2+4, 2.6, -1, 90, 1, .4, None, u+8.8)] if round(a) % 60 == 0 else [])))
    W = [(903, 40), (943, -10)]; n = (.78, .62)
    for a, b, m in ((1296, 1341, .72), (1341, 1385, .25), (1385, 1430, .72), (1430, 1441, None), (1441, 1453, None), (1453, F, None)):
        v = 0 if b < 1441 else 4 if b < 1454 else 9; q = [(884, 40+v), (903+v*.6, 40+v), (943+v*1.2, -10), (930, -10), (884, 22)]; m_ = None if m is None else (903+40*m, 40-50*m)
        if m_ is None: kern_(g, q, a+.35, b-.35)
        else: kern_(g, [q[0], q[1], (m_[0]-.3, m_[1]+.4), (m_[0]-14, m_[1]-8), (884, 22)], a+.35, b-.35); kern_(g, [(m_[0]+.3, m_[1]-.4), q[2], q[3], (m_[0]-13.4, m_[1]-8.8)], a+.35, b-.35)
    g.baksteen((x, 1296, 932, F), 26, 13.4, uit=-6, voeg=.8, diep=14)


@blad(B_85, 'Schoorsteenen', (-28, 12), 1549)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1a, fig_1b, fig_1c, fig_2a, fig_2b, fig_2c, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8): f(g)
