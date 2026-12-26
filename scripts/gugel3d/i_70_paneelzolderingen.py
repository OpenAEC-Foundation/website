"""Gugel, plaat II.15: vak- en paneelzolderingen uit de Renaissance. Een zoldering uit Rouaan met gedraaide knoppen (1), de paneelzoldering van Beauregard met zeshoeken om een achthoek (2), de zoldering van de bibliotheek in Chenonceau (3) en een Duitse vakzoldering met arabesken en haar kroonlijst (4).
De diepten komen uit de doorsneden 1b, 2b, ab en 4c; van de vakken in 4 geeft Gugel geen doorsnede, hun lijst is afgeleid uit de breedten in 4b. De houtkleuren en de vergulde korven zijn een eigen keuze."""
from i_69_vakzolderingen import *

B_70 = '104L'
draai_ = lambda p, a, o=(0, 0): rotate(p, a, origin=o)


def spiegels(p, cx, cy, op=0): return [scale(p, i, j, origin=(cx, cy)) for i in (1, -1) for j in ((1, -1) if not op else (1,))]


def ruit(x, y, h): return Polygon([(x, y-h), (x+h, y), (x, y+h), (x-h, y)])


def diep(g, p, L, U, K=None, mat=HOUT):
    """De lijst langs de binnenrand van een vak, met (afstand, diepte): een positieve diepte gaat de zoldering in, een negatieve steekt uit."""
    return zoom(g, p, [(a, -v) for a, v in L], U, K, mat)


def kussens(g, naam, vak, vorm_, U, hoog, mat, cel=.6, s0=4., grond=.3, bron=B_70, niveau=.45):
    """Snijwerk uit de plaat: elk door lijnen omsloten deel wordt een bol kussen, de open grond eromheen blijft vlak."""
    L = unary_union(lijnwerk(bron, naam, list(vak), niveau, .4, 0., .07, .3)); q = Klei(tuple(v+d*cel for v, d in zip(vorm_.bounds, (-1, -1, 1, 1))), cel); d = q.masker(vorm_); lijn = np.ones_like(d)
    for m in delen(L): lijn = np.where(q.masker(m) > 0, 0, lijn)
    vrij, n = nd.label((lijn > 0) & (d > 0)); rand_nr = set(np.unique(vrij[(d > 0) & (d < cel*2.5)])) - {0}; open_ = np.isin(vrij, list(rand_nr)); s = nd.distance_transform_edt((lijn > 0))*cel; h = hoog*np.sqrt(1-(1-np.clip(s/s0, 0, 1))**2)
    q.h = np.where((d > 0) & ~open_ & (nd.distance_transform_edt(~open_)*cel > .4), np.maximum(h, .5), 0); q.klaar(g, U-grond, mat, .3, None, 1, 7)


def lijnen(naam, vak, niveau=.5, tegel=(64, 64)):
    """De getekende lijnen in een groot veld, per tegel nagetrokken en weer aan elkaar gezet."""
    x0, y0, x1, y1 = vak; n, m = max(1, round((x1-x0)/tegel[0])), max(1, round((y1-y0)/tegel[1])); X, Y = [round(x0+(x1-x0)*i/n) for i in range(n+1)], [round(y0+(y1-y0)*i/m) for i in range(m+1)]
    return unary_union([d.buffer(.3, join_style=2) for i in range(n) for j in range(m) for d in lijnwerk(B_70, f'{naam}-{i}{j}', [X[i], Y[j], X[i+1], Y[j+1]], niveau, .4, 0., .07, .2)]).buffer(-.28, join_style=2).simplify(.12)


def penseel(g, naam, vak, U, binnen, mat=NOTEN, dik=.8, klein=.8, niveau=.5, tegel=(64, 64)):
    """Een groot nagetrokken ornament als dunne laag op het vlak U."""
    q = schoon(lijnen(naam, vak, niveau, tegel).intersection(binnen)); glad(g, lambda: [plaatje(g, e, dik+.4, U+dik/2-.2, mat) for d in delen(q) if d.area > klein and not streep(d) for e in stukken_(d)])


schoon = lambda q: q.buffer(-.06, join_style=2).buffer(.06, join_style=2).simplify(.04)      # zonder haarfijne halsjes, die bij het afronden over elkaar vallen


def streep(d):
    """Een los recht lijntje: de rand van een lijst die met het ornament is meegetrokken."""
    c = list(d.minimum_rotated_rectangle.exterior.coords); a, b = sorted((math.dist(c[0], c[1]), math.dist(c[1], c[2]))); return b > 7 and a < 1.9


# ---- 1: de zoldering uit Rouaan ----
VAK_1 = [(0, 0), (0, 2), (2.6, 3), (2.6, 5), *boogje(8.6, 4.6, 6, 5, 180, 90, 4), (8.6, 11), (10.4, 11.6), (10.4, 13), *boogje(14.6, 12.6, 4.2, 3.6, 180, 90, 3), (14.6, 16)]
KROON_1 = [(0, 0), (0, 2), *boogje(4, 2, 4, 6, 180, 90, 4), (4, 9.6), (8, 10.4), (11, 12), (14, 16), (17, 21), (18, 26), (18, 28), (22, 28), (22, 30)]


def hangknop(g, x, y, U):
    """Een zware gedraaide knop met een gesneden blaadjespunt, hangend aan het vlak U."""
    P = [(0, 0), (0, 1.4), (-1.4, 2), (-1.6, 5), (.2, 7.4), (.2, 9.6), (-.8, 10.4), (-1.6, 13.4), (-3.4, 16.4), (-6, 18.4), (-8, 19), (-8.4, 20), (-5.8, 22.4), (-5, 24.4), (-6.8, 27), (-9.4, 31), (-9.6, 31.4)]
    g.knop(x, y, 10, [(-r, h) for r, h in P], U, NOTEN, 2)


def kruisstuk(g, U, armen, x, y, K=None):
    """Het snijwerk om een knop: op elke arm van het kruis een cartouche van bladen met een punt; wat K doorsnijdt blijft een vlakke cartouche."""
    for a in armen:
        e = math.radians(a); f = lambda s, t: (x+s*math.sin(e)+t*math.cos(e), y-s*math.cos(e)+t*math.sin(e)); v = Polygon([f(9, -8.6), f(20, -8.6), f(24, -7), f(27, -4), f(27.6, -1.6), f(31.4, -1.6), f(33, -2.8), f(33, 2.8), f(31.4, 1.6), f(27.6, 1.6), f(27, 4), f(24, 7), f(20, 8.6), f(9, 8.6)]).buffer(0)
        if K is not None and not K.contains(v): g.vlak(v.intersection(K), U+.8, 1, NOTEN); v = v.buffer(-2.4).intersection(K); g.vlak(v, U+1.8, 1, HOUT); continue
        g.vlak(v, U+.8, 1, NOTEN)
        for t in (-1, 1): bloemblad(g, *f(13, t*4.4), 11, 6.4, a, 1.8, U+.7, .7, HOUT); bloemblad(g, *f(21, t*4), 8, 5.4, a-t*28, 1.8, U+.7, .8, HOUT)
        bol(g, *f(18, 0), 2.2, 2.2, hoog=2, uit=U+.7, mat=HOUT); bloemblad(g, *f(25, 0), 8, 3.6, a, 1.6, U+.7, 1, HOUT)


def stervorm(g, x, y, r, u, h, n=8, mat=NOTEN):
    """Een klein rozet: een schijf met bladen om een knopje."""
    straalveld(g, x, y, r, lambda q, a: kom(q, [(0, h), (r*.22, h*.8), (r*.26, h*.4), (r*.9, h*.45), (r, h*.3)])+bladen(q, a, n, r*.28, r*.95, h*.5, .85, 0, .4), u, max(.3, r/22), mat)


def cellen_1():
    X, Y = (112, 249.5, 386, 523), (217, 363, 508.6, 654); C = []
    for i in range(3):
        for j in range(3):
            a, b, c, d = X[i]+10, Y[j]+10, X[i+1]-10, Y[j+1]-9.6; hx, hy = 63, 65; rechts, onder = i % 2 == 0, j % 2 == 0; k = [(a, b), (c, b), (c, d), (a, d)]; q = (2 if rechts else 3) if onder else (1 if rechts else 0); u, v = k[q]; sx, sy = (-1 if rechts else 1), (-1 if onder else 1); C.append((Polygon([p for n, e in enumerate(k) for p in ([e] if n != q else sorted([(u, v+sy*hy), (u+sx*hx, v)], key=lambda p: math.dist(p, k[q-1])))]), (X[i]+X[i+1])/2, (Y[j]+Y[j+1])/2, sx, sy))
    return C


def vak_1(g, p, U, K, ribben):
    """Een vak met zijn lijst; de smalle ribben verdelen de bodem in kleine paneeltjes."""
    q, u = diep(g, p, VAK_1, U, K, HOUT); q = q.buffer(.2, join_style=2); D = delen(q.difference(ribben)) if ribben is not None else [q]; r = schoon(q.difference(unary_union(D)).intersection(K)); r.area > .5 and g.vlak(r, u, 5, HOUT)
    for d in D: w, v = diep(g, d, [(0, 0), (.4, 1.4), (.8, 4), (1.8, 5.6), (3.4, 6), (3.4, 7)], u, K, HOUT); g.vlak(w.buffer(.2, join_style=2).intersection(K), v, 4, AHORN)


def fig_1a(g):
    U = 23; K = box(80.6, 185, 521, 653); R = box(102.6, 207, 900, 900); X, Y = (112, 249.5, 386, 523), (217, 363, 508.6, 654); C = cellen_1(); ruiten = [(249.5, 363), (523, 363), (249.5, 654), (523, 654)]; V = [Polygon([(x, y-60), (x+55.6, y), (x, y+60), (x-55.6, y)]) for x, y in ruiten]
    g.vlak(R.intersection(K).difference(unary_union([*(c[0] for c in C), *V])), U, 5, HOUT); knip_rand(g, R, [(a, d) for a, d in KROON_1], U, K, HOUT, 6, 0)
    for p, x, y, sx, sy in C:
        r = unary_union([LineString([(x, y), (x, y+sy*200)]), LineString([(x, y), (x+sx*200, y)]), LineString([(x, y), (x-sx*100, y-sy*103)])]).buffer(.9); vak_1(g, p, U, K, r)
        if y < 640: stervorm(g, x, y, 10, U-16, 5)
    for p in V: q, u = diep(g, p, VAK_1, U, K, HOUT); g.vlak(q.buffer(.3, join_style=2).intersection(K), u, 5, AHORN)
    for x, y in ruiten: korf(g, x, y, U-16, K)
    for i, x in enumerate(X):
        for j, y in enumerate(Y):
            if (x, y) in ruiten or i == 3 and j % 2: continue
            heel = x < 500 and y < 640; kruisstuk(g, U, [a for a, ok in ((0, j > 0), (90, i < 3), (180, j < 3), (270, i > 0)) if ok], x, y, None if heel else K); (hangknop(g, x, y, U) if heel else halfknop(g, x, y, U, K))
    for x, y in [(249.5, 291), (249.5, 436.4), (249.5, 582), (181, 363), (317, 363), (455, 363), (181, 651), (317, 651), (455, 651)]: y < 640 and stervorm(g, x, y, 6.4, U-.3, 3, 6)


def halfknop(g, x, y, U, K):
    """Een doorgesneden knop aan de rand van het getekende stuk, als hoogteveld."""
    P = [(0, 31), (.6, 31), (3, 27), (5, 24), (4, 22), (1.8, 20), (4, 18.4), (6.6, 16.4), (8.4, 13.4), (9.2, 10), (10, 9.6), (10, 0)]; straalveld(g, x, y, 10, lambda r, a: kom(r, P), U-.3, .5, NOTEN, knip=K)


def korf(g, x, y, U, K):
    """De diep hangende korf van verguld metaal: het getekende vlechtwerk op een bolle kom."""
    L = unary_union(lijnwerk(B_70, '1ak', [212, 323, 288, 403], .5, .5, 0., .07, .15)); V = Polygon([(x, y-41), (x+38, y), (x, y+41), (x-38, y)]); cel = .6; q = Klei((x-39, y-42, x+39, y+42), cel); d = q.masker(V); r = np.hypot((q.X-x)/38, (q.Y-y)/41); m = np.zeros_like(d)
    for e in delen(affine_transform(L, [1, 0, 0, 1, x-249.5, y-363])): m = np.maximum(m, q.masker(e))
    m = np.maximum.reduce([m, m[:, ::-1], m[::-1], m[::-1, ::-1]]); s = np.clip(nd.gaussian_filter((m > .1).astype(float), .7), 0, 1); q.h = np.where((d > 0) & ((s > .3) | (r < .5)), 1.4+17*np.clip(1-(r/.86)**2, 0, 1)**.8+1.8*s, 0); q.beperk(K) if x > 500 or y > 600 else None; q.klaar(g, U-.3, KOPER, .3, None, 1, 6)


def fig_1b(g):
    """De snede midden door een rij vakken; erachter de knoppen van de volgende bint."""
    U, Y = 23, 127; L = lambda x, s: [(x+s*a, Y+U-v) for a, v in VAK_1]+[(x+s*w, Y+U-16-v) for w, v in ((15.4, 4), (18, 6), (18, 7))]; K = box(77, 0, 521, 46); C = [box(a+10, -900, b-10, 33) for a, b in ((112, 249.5), (249.5, 386), (386, 523))]
    def plan(q):
        q.vlak(K.intersection(box(102.6, 0, 900, 90)).difference(unary_union(C)), U, 4, HOUT); knip_rand(q, box(102.6, -900, 900, 900), [(a, d) for a, d in KROON_1], U, K, HOUT, 6, 0)
        for (a, b), c in zip(((112, 249.5), (249.5, 386), (386, 523)), C): x = (a+b)/2; vak_1(q, c, U, K, box(x-.9, -900, x+.9, 900))
        for x in (112, 249.5, 386): hangknop(q, x, 43, U)
    opzij_(g, 0, 0, 0, Y, 50, plan); P = [(77, 118), (77, 180), *[(102.6-a, Y+U+d) for a, d in KROON_1[::-1]]]
    for a, b in ((112, 249.5), (249.5, 386), (386, 523)): x = (a+b)/2; P += [*L(a+10, 1), (x-4.5, Y), (x-1.9, Y+3), (x-.9, Y+7), (x+.9, Y+7), (x+1.9, Y+3), (x+4.5, Y), *L(b-10, -1)[::-1]]
    kops(g, Polygon([*[p for p in P if p[0] <= 521], (521, Y+U), (521, 118)]).buffer(0), 52.4)


# ---- 2: de paneelzoldering van Beauregard; maten uit 2c, vanuit het hart van de zoldering ----
ZES = Polygon([(-493, 83.5), (-493, -83.5), (-375, -132), (-259.5, -84), (-259.5, 84), (-375, 132)])
acht = lambda a: Polygon([(a/math.cos(math.pi/8)*math.cos(math.radians(22.5+45*i)), a/math.cos(math.pi/8)*math.sin(math.radians(22.5+45*i))) for i in range(8)])
pool = lambda r, a: (-r*math.cos(math.radians(a)), -r*math.sin(math.radians(a)))
STER_2 = Polygon([pool(r, 45*i+a) for i in range(8) for r, a in ((547.8, -11.9), (547.8, 11.9), (435, 22.4))])
VLIEGER = Polygon([(-536, -141), (-440, -181), (-475, -270), (-536, -209)])
ACHT_2 = Polygon([(-566, -231), (-231, -566), (231, -566), (566, -231), (566, 231), (231, 566), (-231, 566), (-566, 231)])
RING_2 = [(0, 0), (.6, -5), (3, -10), (6, -13), (11, -13.4), (16, -12), (22, -7), (27, -2.5), (29, 0), (36, 0), (42, 3.6), (42, 6.7), (73.5, 6.7), (73.5, 4)]


top_2 = lambda a: -float(np.interp(a, [e[0] for e in RING_2], [e[1] for e in RING_2]))      # hoogte van de ring op afstand a van zijn buitenrand


def ringwerk(g, zet, z, K):
    """Het snijwerk op de zware ring: ronde staafjes, breed en smal om en om, met een acanthusblad om elke hoek; alles volgt de bolling van de ring in stapjes."""
    pil = lambda i, t, r: draai_(LineString([(-182.6, t), (-166.4, t)]).buffer(r, quad_segs=5), 45*i); lob = [[], []]
    for i in range(8):
        x, y = pool(201, 22.5+45*i)
        for n, (h, l) in enumerate(((0, 27), (15, 28), (31, 28), (47, 24), (62, 19))):
            for s in (-1, 1)[:1 if h == 0 else 2]: c = math.radians(22.5+45*i+s*h); lob[n % 2].append(blad_v(x, y, x+l*math.cos(c), y+l*math.sin(c), 7.6))
    lob = [unary_union(v) for v in lob]; staven = unary_union([*(pil(i, 11.6*s, 3.5) for i in range(8) for s in range(-4, 5)), *(pil(i, 11.6*s+5.8, 1.1) for i in range(8) for s in range(-5, 5))]).difference(unary_union(lob).buffer(.8))
    for a in np.arange(3, 28, 2.5):
        rand = acht(190-a).difference(acht(187.5-a))
        for v, h in ((staven, 1.3), (lob[0], 2.4), (lob[1], 1.8)): [g.vlak(d, z(-top_2(a+1.25))+h, 1-z(0), NOTEN, klein=.02) for d in delen(zet(v.intersection(rand)).intersection(K)) if d.area > .05]


def zold_2(g, k, cx, cy, K, fijn):
    """De zoldering op schaal k met het hart op (cx, cy); K is het getekende stuk, `fijn` voegt cartouches en noppen toe."""
    zet = lambda p: affine_transform(p, [k, 0, 0, k, cx, cy]); z = lambda v: (9-v)*k; Q = lambda L: [(u*k, v*k) for u, v in L]; plak_ = lambda p, u, mat=HOUT, diep=None: (lambda q: q.area > .3 and g.vlak(q, u, 4*k if diep is None else diep, mat))(p.intersection(K))
    zes = [zet(draai_(ZES, 45*i)) for i in range(8)]; vl = [zet(draai_(e, 90*i)) for i in range(4) for e in (VLIEGER, scale(VLIEGER, 1, -1, origin=(0, 0)))]; ster = zet(STER_2); oct_ = zet(acht(216.5)); hoek = [zet(draai_(Polygon([(-566, -566), (-270, -566), (-566, -270)]), 90*i)) for i in range(4)]; muur = zet(box(-588, -588, 588, 588))
    plak_(muur.difference(zet(ACHT_2)).difference(unary_union(hoek)), z(-2.7)); plak_(zet(ACHT_2).difference(unary_union([ster, *vl])), z(0)); plak_(ster.difference(unary_union([*zes, oct_])), z(4), NOTEN)
    for p in hoek: q, u = diep(g, p, Q([(0, 0), (3, 3.4), (17, 3.4), (19, 6), (38, 6), (40, 9), (43, 9.6)]), z(-2.7), K, HOUT); plak_(q.buffer(.2), u, AHORN)
    for p in vl: q, u = diep(g, p, Q([(0, 0), (3, 2), (8, 2.6), (8, 6.7), (26, 6.7), (26, 4.4), (27, 4)]), z(0), K, HOUT); plak_(q.buffer(.2), u, AHORN)
    for p in zes: r = krimp(p, 25*k); plak_(p.difference(r), z(0)); q, u = diep(g, r, Q([(0, 0), (6, 3.4), (6, 6.7), (24, 6.7), (24, 4.4), (25, 4)]), z(0), K, HOUT); plak_(q.buffer(.2), u, AHORN)
    r = zet(acht(190)); plak_(oct_.difference(r), z(0)); q, u = diep(g, r, Q(RING_2), z(0), K, HOUT); plak_(q.buffer(.2), u, AHORN)
    if fijn: ringwerk(g, zet, z, K)
    else:
        for i in range(8):
            for s in range(-6, 7): p = zet(draai_(box(-185, s*11-3.6, -165, s*11+3.6), 45*i)).intersection(K); p.area > .05 and g.vlak(p, z(-top_2(15))+2*k, 1-z(0), NOTEN, klein=.02)
    Ka, Kb, Kc = pool(520, 10.6), pool(408, 22.4), pool(257.5, 22.4); arm = [(Ka, (Ka[0], -Ka[1])), (Ka, Kb), (Kb, pool(520, 34.4)), (Kb, Kc), (Kc, (Kc[0], -Kc[1]))]; platen = []
    for i in range(8):
        for A, B in arm:
            l = math.dist(A, B)/2-25; a = math.degrees(math.atan2(B[1]-A[1], B[0]-A[0])); p = Polygon([(-l, -13), (-l, -6), (-l+7, -5), (-l+7, 5), (-l, 6), (-l, 13), (-l+13, 19), (l-13, 19), (l, 13), (l, 6), (l-7, 5), (l-7, -5), (l, -6), (l, -13), (l-13, -19), (-l+13, -19)]).difference(box(-l+16, -11, l-16, 11)); platen.append(zet(draai_(translate(draai_(p, a), (A[0]+B[0])/2, (A[1]+B[1])/2), 45*i)))
        for x, y in (Ka, (Ka[0], -Ka[1]), Kb, Kc): p = zet(draai_(Point(x, y), 45*i)); ronde(g, p.x, p.y, k, z(4), K)
        for x, y in ((-477.5, -73.5), (-477.5, 73.5), (-375, -117), (-375, 117), (-273, -74), (-273, 74), (-201, -83)): p = zet(draai_(Point(x, y), 45*i)); K.buffer(-6*k).contains(p) and g.knop(p.x, p.y, 6*k, [(0, 0), (.4*k, 1.6*k), (2*k, 1.8*k), (2.6*k, .6*k), (3.4*k, .8*k), (5.9*k, 2.4*k)], z(0), NOTEN if fijn else HOUT, 1)
    [plak_(p, z(1.6), HOUT, 1-z(4)) for p in platen]; return zes, platen, z


def ronde(g, x, y, k, u, K):
    """Een gedraaide knop op een knooppunt van het regelwerk; aan de rand van het getekende stuk als doorgesneden schijf."""
    p = Point(x, y).buffer(19*k, quad_segs=12)
    if not p.intersects(K): return
    if K.contains(p): g.knop(x, y, 19*k, [(0, 0), (0, 2.6*k), (1.4*k, 3.4*k), (3*k, 3.4*k), (3.6*k, 2.4*k), (8*k, 2.4*k), (9*k, 4.6*k), (11*k, 5*k), (12*k, 3.4*k), (15*k, 6*k), (18.8*k, 7.4*k)], u, HOUT, 2)
    else: [g.vlak(Point(x, y).buffer(r*k, quad_segs=12).intersection(K), u+h*k, 1-u, HOUT, klein=.2) for r, h in ((19, 2.6), (15.4, 3.4), (10, 5))]


def fig_2a(g):
    k = 1/3.6; cx, cy = 247.2, 853; K = box(84.6, 692, 410, 852.6); zes, _, z = zold_2(g, k, cx, cy, K, 0)
    for x, y, R, h in [*((cx-375*k*math.cos(math.radians(45*i)), cy-375*k*math.sin(math.radians(45*i)), 17, 2.4) for i in range(5)), (cx, cy, 24, 3)]:
        g.vlak(Point(x, y).buffer(R).difference(Point(x, y).buffer(R-1)).intersection(K), z(4)+.8, 1-z(4), NOTEN); straalveld(g, x, y, R*.66, lambda r, a: np.where(r < R*.3, h*np.sqrt(np.clip(1.1-(r/(R*.3))**2*.6, 0, 1)), np.where((np.abs((a*8/(2*np.pi)) % 1-.5) < .16) & (r > R*.48), 0, h*.6)), z(4)-.3, .35, NOTEN, knip=K)


def fig_2c(g):
    K = box(83.4, 997, 671, 1222.6); zes, platen, z = zold_2(g, 1, 671, 1222.6, K, 1); P = [krimp(p, 50) for p in zes]
    kussens(g, '2cr', (229, 1144, 364, 1222.6), P[0].intersection(K), z(4), 4, NOTEN); kussens(g, '2cu', (340, 997, 470, 1045), P[1].intersection(K), z(4), 4, NOTEN); kussens(g, '2cc', (556, 1108, 671, 1222.6), affine_transform(acht(115), [1, 0, 0, 1, 671, 1222.6]).intersection(K), z(4), 5, NOTEN)
    penseel(g, '2cb', [130, 997, 600, 1222], z(1.6), unary_union(platen).buffer(-.3).intersection(K), dik=.6)


def fig_2b(g):
    """De snede langs de as: de vlakke regels en panelen, de zware ring en het gesneden rozet; erachter de ring, in de diepte ingekort, en de kroonlijst langs de wand."""
    P = [(85, 892), (85, 918), (116, 918), (116, 914), (162, 914), (162, 907.6), (226, 907.6), (226, 914), (262, 914), (266, 911), (270, 908.6), (273, 908.6), (273, 903.6), (300, 903.6), (300, 908), (316, 908), (317, 906), (343, 906), (344, 908), (370, 908), (371, 906), (376, 906), (377, 909), (385, 905), (391, 906), (396, 909), (400, 907), (405, 909), (411, 906), (418, 905), (426, 909), (427, 906), (434, 906), (435, 908), (460, 908), (461, 906), (486, 906), (487, 908), (503, 908), (503, 903.6), (530, 903.6), (530, 908.6), (534, 908.6), (538, 911), (541, 914), (578, 914), (578, 907.6), (640, 907.6), (640, 914), (680, 914), (682, 921), (684, 927), (688, 932), (694, 934), (711, 934), (715, 927), (720, 917), (723, 914), (737, 913), (740, 909), (747, 909), (747, 906), (789, 906), (789, 910), (832, 910), (833, 908.4), (870, 908.4), (871, 911), (880, 910), (884, 908), (903, 905), (904, 909), (910, 909), (911, 903), (923, 906), (930, 906), (944, 910), (950, 909), (965, 909.6), (975, 910), (985, 907), (992, 909.6), (1003, 906), (1017, 907), (1017, 892)]
    v = Polygon(P).buffer(0); g.vlak(v, 97, -60, HOUT); g.vlak((85, 892.4, 1017, 903), 60, 70, HOUT); g.vlak((85, 903, 1017, 913.7), 30, 70, HOUT); kops(g, v, 100)
    # de ring loopt recht en dan schuin naar achteren en langs de overkant door: gebouwd in plan en waterpas opgehangen
    w = Bouw(); w.X = 9e3; q = Gevel(w, g.H); K = box(-191, 0, 28, 191); diep(q, acht(190), RING_2[:10], 0, K, HOUT); ringwerk(q, lambda p: p, lambda v: -v, K); f = .45; g.b.d.append({'g': w.d, 'm': [1.5, 0, 0, 975, 0, 0, -f, round(f*g.H-60, 2), 0, 1.5, 0, round(g.H-914, 2)]})
    staaf(g, [(-70, 916), (-30, 916), (-30, 921), (-34, 922), *boogje(-34, 931, 12, 9, 270, 180, 4), (-46, 932), (-56, 938), (-58, 945), (-62, 946), (-63, 953), (-66, 954), (-67, 957), (-70, 957)], 85, 1017, HOUT)


# ---- 3: de bibliotheek van Chenonceau ----
VAK_AB = [(0, 0), (.6, -3), (3, -5.6), (7, -9.4), (13.4, -9.4), (13.4, -7.6), *boogje(13.6, 2.4, 11, 10, -90, 0, 5), (25, 4), (37, 4), (37, 12.4), (41, 12.4), (41, 14.6), (46, 15.4), (47.4, 18.6), (50, 22), (53.4, 23.4), (53.4, 25)]
KROON_AB = [(0, 0), (.4, -6), (7, -6), (7, 0), *boogje(20, 0, 13, 13, 180, 90, 5), (25.6, 13), *boogje(25.6, 26, 12, 13, 270, 360, 5), (38, 28), (46, 28)]


def vak_3(g, p, U, k, K, mat=AHORN, tot=None):
    q, u = zoom(g, p, van(VAK_AB, k, None if tot is None else tot*k), U, K, HOUT); g.vlak(q.buffer(.25, join_style=2).intersection(K or q.buffer(1)), u, 4, mat); return q, u


def fig_3a(g):
    k = 1/6.9; U = 26*k; m = 644.4; sp = lambda p: [Polygon(p), scale(Polygon(p), -1, 1, origin=(m, 0))]
    L = [*sp([(604, 637), (642.4, 637), (642.4, 652), (609, 685.4), (581, 685.4)]), *sp([(587, 689), (610, 689), (642.4, 721.6), (642.4, 743.6), (620, 743.6), (587, 711)]), *sp([(620, 748), (642.4, 748), (642.4, 769), (609.6, 802), (587, 802), (587, 781)]), *sp([(551, 749), (583, 781), (583, 802), (561, 802), (551, 792)]), *sp([(561, 806.6), (583, 806.6), (583, 828), (573, 838.6), (551, 838.6), (551, 817)]), *sp([(587, 806.6), (609.6, 806.6), (641.6, 838.6), (598, 838.6), (587, 828)])]
    D = [ruit(x, y, 31.6) for x, y in ((m, 687), (585.6, 746), (703.2, 746), (m, 804.2))]; klein = [*sp([(582.6, 689), (582.6, 712), (553, 741.6)]), *sp([(551, 796), (559, 804), (551, 812)]), *sp([(585.4, 831), (593, 838.6), (578, 838.6)])]
    W = Polygon([(599.6, 628), (689.2, 628), (746.4, 740), (746.4, 848), (542.4, 848), (542.4, 740)]); g.vlak(W.difference(unary_union([*L, *D, *klein])), U, 4, HOUT); knip_rand(g, W, [(a*k*.9, d*k) for a, d in KROON_AB], U, None, HOUT, 5, 0)
    for p in L: vak_3(g, p, U, k, None)
    for p in klein: vak_3(g, p, U, k, None, HOUT, 13.5)
    for p in D: q, u = vak_3(g, p, U, k, None); c = p.centroid; g.knop(c.x, c.y, 7.2, 'r.4+.6 r.6 r.3-.4 r2 r.3+.6 k2+1 r.6', u, NOTEN, 2)
    snede_ab(g)


def snede_ab(g):
    """Doorsnede ab, op haar kant: de zoldering ligt links, het vak is boven en de kroonlijst onder."""
    P = [(474.4-v, 754-a) for a, v in VAK_AB]+[(449.4, 686), (440, 686), (440, 720), (453.4, 742), (453.4, 859), (500.6, 859)]+[(474.4+d, 814+a) for a, d in KROON_AB if a <= 38.4][::-1]; v = Polygon(P).buffer(0); staaf_op(g, [p for p in P if not (p[0] < 454 and p[1] > 686)], 516); kops(g, v, 60, KOPS)


def staaf_op(g, P, x1):
    """Wat achter de snede ligt: de leden lopen naar achteren door en zijn van opzij te zien tot x1."""
    v = Polygon(P).buffer(0); g.vlak(v, 57, 0, HOUT); treden = sorted([(y, x) for x, y in P if x > 455]); g.vlak((449.4, 686, x1, 859), 6, 2, HOUT)
    for (a, xa), (b, xb) in zip(treden, treden[1:]):
        if b-a > .4: h = 8+(max(xa, xb)-448)*.6; g.vlak((474, a, x1, b), h, 0, HOUT)


def fig_3b(g):
    k = 1/2.36; U = 25.4*k; K = box(703, 997, 1016.4, 1309.6); W = box(-900, -900, 1000, 1292.6)
    L = [Polygon(p) for p in ([(711.6, 1003), (772, 1003), (863.4, 1094.4), (863.4, 1157), (803, 1157), (711.6, 1063)], [(883, 1157), (883, 1097), (974, 1006), (974, 1129.6), (946, 1157)], [(883, 1175), (945.4, 1175), (974, 1204), (974, 1267), (911, 1267), (883, 1237)], [(803, 1175), (863.4, 1175), (863.4, 1237), (835.6, 1265.6), (712, 1265.6)])]; D = [ruit(873, 997, 80), ruit(702, 1166, 82)]; klein = [Polygon([(974, 1147), (974, 1186), (954.4, 1166.4)]), Polygon([(873, 1248), (892.4, 1267), (853.6, 1267)])]
    g.vlak(W.intersection(K).difference(unary_union([*L, *D, *klein])), U, 4, HOUT); knip_rand(g, W, [(a*k*.9, d*k) for a, d in KROON_AB], U, K, HOUT, 5, 0); F = [vak_3(g, p, U, k, K) for p in (*L, *D)]; [vak_3(g, p, U, k, K, HOUT, 13.5) for p in klein]
    for i, (q, u) in enumerate(F): b = q.intersection(K).bounds; penseel(g, f'3b{i}', [round(v) for v in b], u, krimp(q, 1.2).intersection(K), dik=1.1)
    balk = W.intersection(K).difference(unary_union([p.buffer(1.4, join_style=2) for p in (*L, *D, *klein)])); R = [(873, 1090), (797.6, 1166), (949.4, 1166), (873, 1239)]; vrij = balk.intersection(box(703, 999, 996, 1289)).difference(unary_union([Point(p).buffer(10.6) for p in R])); penseel(g, '3bl', [703, 989, 998, 1325], U, vrij, klein=1, tegel=(74, 56))
    for x, y in R: g.knop(x, y, 9.8, 'r.4+1.4 r1 r.4-.8 r1.4', U-.3, NOTEN, 2); stervorm(g, x, y, 7.6, U-.3, 3.4)


# ---- 4: een Duitse vakzoldering met arabesken; maten uit 4b, vanuit het hart van de zoldering ----
VAK_4 = [(0, 0), (0, 1.6), (2.6, 2.6), (3.4, 4.4), (6.4, 4.4), (6.4, 6), *boogje(15, 6, 8.6, 6, 180, 90, 4), (15, 13.4), (17.4, 14), (18, 16), (21, 16.4), (21, 18)]
KROON_4 = [(0, 0), (1.4, 1), (3, 1.4), (5, 3), (5, 5), (11, 5.4), (11, 7), (13.4, 8), (15, 10), (15, 17), (20, 17), (28, 17.2), (33, 18.4), (33, 20), (38, 21.4), (38, 23)]
VAKKEN_4 = [[(11, -411), (291, -411), (291, -317), (104.6, -317)], [(318, -411), (411, -411), (411, -318), (318, -318)], [(103, -289.6), (291, -289.6), (291, -103), (196, -8), (196, -196), (10, -196)], [(318, -289.6), (411, -289.6), (411, -9), (318, -102)], [(11.4, -169), (170, -169), (170, -10.4)]]
NOP_4 = [(71, -384), (265, -385), (114, -342), (265, -343), (343.6, -386), (386, -386), (343.6, -343.6), (386, -343.6), (113.6, -262), (264, -263), (71, -220.6), (221, -220), (263, -113), (221, -70.6), (343, -264), (385, -264), (342, -113), (383.6, -71.4), (71, -142.6), (143, -142.6), (143.6, -70)]


def zold_4(g, k, cx, cy, K, kwadranten, hart):
    """De zoldering op schaal k; kwadranten zijn de spiegelingen (sx, sy) die getekend worden."""
    U = 18.4*k; zet = lambda p, i=1, j=1: affine_transform(p, [k*i, 0, 0, k*j, cx, cy]); R = zet(box(-437, -437, 437, 437)); L = [zet(Polygon(p), i, j) for i, j in kwadranten for p in VAKKEN_4]; D = [zet(ruit(x, y, 78)) for x, y in ((0, -303), (302, 0), (0, 303), (-302, 0))]; H = zet(ruit(0, 0, hart[0])); h = lambda P: [(a*k, v*k) for a, v in P]
    g.vlak(R.intersection(K).difference(unary_union([*L, *D, H])), U, 4, HOUT); knip_rand(g, R, [(a, d) for a, d in h(KROON_4)], U, K, HOUT, 5, 0); F = [diep(g, p, h(VAK_4), U, K, HOUT) for p in (*L, *D)]; [g.vlak(q.buffer(.2, join_style=2).intersection(K), u, 4, AHORN) for q, u in F]
    # het middenvak: een ruit in een ruit, met een band van klosjes
    p, u = diep(g, H, h([(0, 0), (0, 1.6), (4, 3), (5.6, 3), (5.6, 5)]), U, K, HOUT); w = (hart[0]-hart[1])*.7071*k-5.6*k; r = krimp(p, w); g.vlak(p.difference(r).intersection(K), u, 4, HOUT); w2 = (hart[1]-hart[2])*.7071*k; s = krimp(r, w2); g.vlak(r.difference(s).intersection(K), u+1.6*k, 1-u, AHORN); q, v = diep(g, s, h([(0, 0), (0, 2), (3, 3), (4, 5), (8, 5.6), (9.6, 7)]), u+1.6*k, K, HOUT); t = krimp(q, (hart[3]-hart[4])*.7071*k); g.vlak(q.difference(t).buffer(.1).intersection(K), v, 3, AHORN); q, v = diep(g, t, h([(0, 0), (0, 2), (3, 3), (4, 5), (8, 5.6)]), v, K, HOUT); g.vlak(q.buffer(.2).intersection(K), v, 3, AHORN)
    for i, j in kwadranten:
        for x, y in NOP_4: z = zet(Point(x, y), i, j); bol(g, z.x, z.y, 3*k, 3*k, hoog=3*k, uit=U-18*k, mat=NOTEN)
    return U, zet


def fig_4b(g):
    K = box(553, 113.6, 1024.6, 587.6); U, zet = zold_4(g, 1, 549, 590, K, [(1, 1)], (139, 121, 89, 75.6, 53)); X, Y = 549, 590; dicht_ = unary_union([*(zet(Polygon(p)).buffer(1.6, join_style=2) for p in VAKKEN_4), *(zet(ruit(x, y, 80.4)) for x, y in ((0, -303), (302, 0))), zet(ruit(0, 0, 141.4))])
    for i, (q, u) in enumerate((((579, 218, 622, 264), U), ((578, 312, 623, 357), U), ((553, 376, 624, 420.4), U), ((720.4, 518, 745.4, 587.6), U), ((782, 518, 824, 562), U), ((877, 518, 918, 560), U), ((700, 578, 718.4, 587.6), U))): b = box(*q); penseel(g, f'4b{i}', [round(v) for v in b.bounds], u, b.difference(dicht_).intersection(K), klein=.5, niveau=.34)
    balk = zet(ruit(0, 0, 118).difference(ruit(0, 0, 92))).intersection(K); penseel(g, '4bh', [553, 448, 690, 588], U-3.4, balk, niveau=.34); penseel(g, '4bh', [553, 448, 690, 588], U+.1, zet(ruit(0, 0, 168).difference(ruit(0, 0, 141.6))).intersection(K).difference(dicht_), niveau=.34)
    for t in (-88, -80, -50, -42, -12, -4, 26, 34, 64, 72): c = draai_(box(-.9, -8, .9, -1), 45); p = translate(c, X+(130+t)/2+3, Y-(130-t)/2+3); K.contains(p) and g.vlak(p, U-1.6, 1-U, NOTEN)


def fig_4a(g):
    k = 1/4.02; K = box(784, 623, 1018, 855); cx, cy = 900.6, 739; U, zet = zold_4(g, k, cx, cy, box(700, 500, 1100, 900), [(1, 1), (1, -1), (-1, 1), (-1, -1)], (139, 121, 82, 68, 47))
    # de arabesken op de regels, klein herhaald uit 4b
    vrij = box(-500, -500, 500, 500).difference(unary_union([*(Polygon(p).buffer(2, join_style=2) for p in VAKKEN_4), ruit(0, -303, 81), ruit(302, 0, 81), ruit(0, 0, 142)]))
    A = [(n, b, vrij, U) for n, b in (('4b0', [579, 218, 622, 264]), ('4b1', [578, 312, 623, 357]), ('4b4', [782, 518, 824, 562]), ('4b5', [877, 518, 918, 560]), ('4b2', [553, 376, 624, 420]), ('4b3', [720, 518, 745, 588]), ('4bh', [553, 448, 690, 588]))]+[('4bh', [553, 448, 690, 588], ruit(0, 0, 118).difference(ruit(0, 0, 92)), U-3.4*k)]
    for n, b, waar, u in A:
        a = affine_transform(lijnen(n, b, .34), [1, 0, 0, 1, -549, -590]).intersection(waar); a = unary_union([d for d in delen(a) if not streep(d)]).buffer(.7)
        for i, j in ((1, 1), (1, -1), (-1, 1), (-1, -1)): v = schoon(zet(a, i, j)); glad(g, lambda: [plaatje(g, e, .5, u+.1, NOTEN) for d in delen(v) if d.area > .3 for e in stukken_(d)])
    stervorm(g, cx, cy, 5, U-14*k, 1.6, 8)


def lint(tekst):
    """Een platte band als vlak: `x,y,breedte` per punt van de hartlijn, vloeiend door de punten; zonder breedte geldt de laatst genoemde."""
    P, b = [], 4.
    for w in tekst.split(): q = [float(v) for v in w.split(',')]; b = q[2] if len(q) > 2 else b; P.append((q[0], q[1], b))
    P = np.array([2*np.array(P[0])-P[1], *P, 2*np.array(P[-1])-P[-2]]); C = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]): C += [.5*(2*b+(c-a)*s+(2*a-5*b+4*c-d)*s*s+(3*b-a-3*c+d)*s**3) for s in np.arange(8)/8]
    C = np.array([*C, P[-2]]); r = np.maximum(C[:, 2], .3)/2; T = np.gradient(C[:, :2], axis=0); T /= np.hypot(*T.T)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1)*r[:, None]; L, R = C[:, :2]+N, C[:, :2]-N
    return unary_union([MultiPoint([L[k], L[k+1], R[k+1], R[k]]).convex_hull for k in range(len(C)-1)]).buffer(.15).simplify(.06)


def bandwerk(g, B, U, kopieen, V, dik=1.6, mat=NOTEN):
    """Een arabesk van platte banden: B = vlakken; de banden liggen om en om iets hoger, zodat te zien is hoe ze over elkaar lopen."""
    for i, v in enumerate(B): q = unary_union([zet(v) for zet in kopieen]).intersection(V); glad(g, lambda: [g.vlak(d, U+dik+.35*(i % 5), .5-U, mat, klein=.4) for d in delen(q)])


def blad_v(x0, y0, x1, y1, b, bocht=0):
    """Een spits blad tussen twee punten als vlak, met een bocht opzij."""
    dx, dy = x1-x0, y1-y0; L = math.hypot(dx, dy); n = (-dy/L, dx/L); f = lambda t, s: (x0+dx*t+n[0]*(bocht*4*t*(1-t)+s*b*math.sin(math.pi*t**.7)/2), y0+dy*t+n[1]*(bocht*4*t*(1-t)+s*b*math.sin(math.pi*t**.7)/2)); T = [i/12 for i in range(13)]; return Polygon([f(k, 1) for k in T]+[f(k, -1) for k in T[::-1][1:-1]]).buffer(0)


def fig_4c(g):
    """De kroonlijst in doorsnede en aanzicht, met een triglief en het fries met arabesken."""
    kr = [(0, 1264), (97, 1264), (97, 1267), (92, 1269), (86, 1275), (81, 1283), (76, 1292), (70, 1294), (69, 1297), (65, 1300), (64, 1304), (64, 1326), (60, 1326), (60, 1324), (17, 1324), (14, 1327), (12, 1333), (7, 1334), (6, 1338), (1, 1341), (0, 1342)]; voet = [(0, 1428), (12.6, 1428), (12.6, 1434), (7, 1441), (6.4, 1444), (6.4, 1459), (3.4, 1461), (3, 1471), (.6, 1473), (.2, 1481), (0, 1481)]; ww = lambda P: [(104+a, y) for a, y in P]; staaf(g, kr, 104, 480, HOUT); staaf(g, voet, 104, 480, HOUT); g.vlak((104, 1300, 480, 1481), 0, 10, AHORN)
    g.vlak((189.6, 1341, 229.6, 1428), 8, 0, HOUT); [g.vlak((x, 1346, x+3, 1428), 9.6, 0, NOTEN) for x in (193.6, 200, 206.4, 213, 219.6)]
    for a, b, h in ((1324, 1329, 25), (1329, 1334, 21), (1334, 1338, 14.6), (1338, 1342, 10)): d = (h-10)*.72; g.vlak((189.6-d, a, 229.6+d, b), h, 0, HOUT)
    Y, X = 1382.5, 421; op = lambda q: q; neer = lambda q: scale(q, 1, -1, origin=(0, Y)); om = lambda q: scale(q, -1, 1, origin=(X, 0)); V = box(243, 1342, 480, 1426)
    ring = Point(X, Y).buffer(17.6).difference(unary_union([Point(X, Y).buffer(8), *(Point(X+a, Y+b).buffer(7.6) for a, b in ((-6, -6), (6, -6), (6, 6), (-6, 6)))]))
    plaat = unary_union([Polygon([(308, Y), (310, 1377), (314, 1375), (322, 1376), (328, 1371), (334, 1370), (340, 1371), (342, 1378), (346, 1381), (346, Y+.2), (308, Y+.2)])]).difference(scale(Point(334, Y).buffer(1), 4.4, 6.6))
    eind = [box(262, Y-1.7, 377, Y+.2), lint('277,1378,3 285,1368,5 293,1358.6,7 301,1357.4,7 307.4,1364,6 306.6,1372,5 302,1377.4,4 297.4,1376.4,3 295.8,1370.4,.6'), box(272.8, 1361, 277.2, Y+.2), lint('273,1377,3 268,1374.6,4 267,1370,3 270.4,1367,.8'), plaat,
            lint('320,1363.4,2 323,1366,3 319,1368.4,4 314,1364,5 313.4,1356,5 318.6,1349,5 328,1346.2,5 345,1351.6,5 358,1358.6,4.8 372,1368,4.4 386,1376.6,3.6 403,1381.6,2.4'), box(316.4, 1370, 319.8, Y+.2), box(332, 1355, 336, 1371), box(325, 1364.6, 345, 1367.6), blad_v(262, Y, 244, Y, 10), blad_v(263, 1380.6, 258, 1369.6, 6, 2), blad_v(369, Y, 380, Y, 9), box(355, 1347, 359, Y+.2)]
    hart = [lint('346,1359.6,2 342.6,1362,3 343.4,1367,4 349,1371.4,5 357,1371.6,5 364.6,1367,5 368,1360,5 366.8,1352,5'), lint('366,1352.6,5.4 379,1345,4.6 393,1343.2 402,1347.4 405.6,1355,5 404.4,1363.6 399,1369,4.4 392,1369.6 385.6,1365.6,5 384,1360,5 387,1355.4 392,1354,5 396.6,1357,4 396,1361,3 393,1360.6,2'), box(404, 1352.6, 422, 1357.4), box(402, 1351, 409.6, 1360), box(393.4, 1369, 398, Y), blad_v(384.6, 1360.6, 375, 1361.4, 8), ring]
    alle = (op, neer, om, lambda q: om(neer(q))); bandwerk(g, eind, 0, (op, neer), V); bandwerk(g, [*hart, box(X-2, 1345, X+2, 1372)], 0, alle, V)
    for x, y in ((275.4, Y), (310, Y), (327, Y), (342, Y), (357, Y), (406.4, Y), (436, Y), (406, 1355.6), (X, 1367.6), (395.4, 1370.4)): [g.knop(q.x, q.y, 1.5, 'r.2+.5 k.8+.6', 2.8, AHORN, 1) for q in {(round(e.x, 1), round(e.y, 1)): e for e in (f(Point(x, y)) for f in (alle if x > 390 else (op, neer)))}.values() if V.contains(q.buffer(2))]
    v = Polygon([(85, 1264), *ww(kr[1:]), *ww(voet), (85, 1481)]).buffer(0); g.vlak(v, 109, 10, HOUT); kops(g, v, 112)


def fig_4d(g):
    """De arabesk van dichtbij: banden met krullen om een gedraaide knop, op een lichte grond."""
    B = unary_union([box(545, 1349, 972, 1481), box(580, 1224, 698, 1360), box(580, 1470, 698, 1504)]).buffer(-3).buffer(3); g.vlak(B, 0, 6, AHORN); X, Y = 638.6, 1416; V = B.buffer(-.8)
    neer, om = lambda q: scale(q, 1, -1, origin=(0, Y)), lambda q: scale(q, -1, 1, origin=(X, 0)); alle = (lambda q: q, neer, om, lambda q: om(neer(q)))
    arm = [box(680, Y-4.4, 722, Y+.2), lint('669.4,1363.4,2 667,1359.4,3.6 661.4,1362.6,4.6 663.4,1368.6,5 673,1369.6,5.6 686,1364,6.4 697,1359,7.4 710,1358.4,9 724,1361.6,8.4 738,1368.6,7.4 754,1376.6,6'), lint('708,1360,7 697,1363.6,7 688.4,1373 686.8,1386,7.4 691,1398.6 701,1406,7 711.4,1403.4,6.6 718.4,1396,6.6 719.6,1386,6.6 716,1378 709,1374.6,6 702.4,1378.4,5.6 700.6,1386.6,5 704.6,1392.6,4 710,1391,3 709.4,1386.6,1.6'), lint('718,1414,7 729,1405.4,8 736,1394.4,7.4 742,1386.6,5 748.6,1386,3.6 749,1391.4,.8'),
           lint('719,1415,7 740,1409.6,6 757,1403.4,6 766.6,1396,6 776,1389.6,5.6 786,1388,5.6 792.6,1394,5 791,1401,4 785.4,1401.6,3 785.6,1397.4,1.6'), lint('757.6,1381,7.4 759.4,1395,7 766.4,1406.4,7 777,1412.6,7 790,1415,7'), lint('803,1381,6 806,1391.4,8 804.6,1402.4,8 798.6,1410.4,7.4 788,1415,6'), lint('760,1377,5 775,1377.4,6 790,1370.6,8 803,1364,7 818,1360.4,4 831,1363.4,.6'), lint('783,1374,5 786.4,1365.6,5 781.4,1359.4,4 773,1362.4,.8'), lint('736,1367,4 745,1359.6,4 758,1357.4,.6'), lint('842,1381,5 832,1373.4,5 818,1371,.6'), lint('736,1384,3 729,1378,3 732,1367.6,4'), Polygon([(750.6, 1371), (753, 1371), (753, 1368), (759, 1368), (759, 1371), (762, 1371), (762, 1382), (750.6, 1382)]),
           box(800, 1378.2, 852, 1383.6), lint('848,1381,5.4 856.4,1373,7 864.4,1363.6,8 875,1360 886.6,1364.4 893.4,1374 893.2,1386,7.6 886,1394.6,7 875,1396.6,7 865,1391,6 860.8,1381.4,6 865,1372.4,5.4 874,1368.4,5.4 882,1373.6,5 883,1381,4 877.4,1384.4,3 875,1380.6,1.6'), Polygon([(888, 1377.4), (902, 1377.4), (902, 1378.4), (924, 1379), (917, 1385), (900, 1385), (898, 1390), (888, 1390)]), lint('918,1381,6 911.6,1393,8 914,1405,8 922,1413,7 936,1415.6,5'), box(872.4, 1398, 879.6, Y+.2), Point(876, 1397).buffer(6.4), lint('842,1383,7 852,1397,8 864,1407.6,8 878,1413.6,6 895,1412.6,6 912,1408,4'), lint('914,1404,5 924,1397.4,6 937,1394.6,6 946,1401.4,6 944,1409,4.4 937.4,1407.4,3.4 938.4,1402,1.6'),
           lint('860,1415,3 843,1411,5 830,1403,7.4 829.4,1394,5 839,1390,.6'), box(794, Y-2.6, 956, Y+.2), lint('950,1413,5 960,1411.6,4 964,1406.4,3 958,1403,.8'), blad_v(954, Y, 972, Y, 10), blad_v(776, Y, 754, Y, 9), blad_v(772, 1415, 752, 1412, 4)]
    top_ = [box(X-1.9, 1252, X+.2, 1334), lint('649,1345,5 657,1337,8 668,1326.4,9 682,1312.6,9.6 688.6,1300,11 687.6,1288,11 680,1279.6,9.6 670,1278.6,9 661,1283.4,8 657.6,1291,7 661,1300,7 670,1303.4,6.6 678.4,1299,5.6 679,1291.4,4.4 672.4,1287.6,3.6 667,1291.4,3 669.6,1296,1.6'), Polygon([(X-.2, 1286.4), (651, 1286.4), (651, 1282.6), (660, 1282.6), (660, 1299), (655, 1299), (651, 1295.4), (643, 1295.4), (643, 1290.4), (X-.2, 1290.4)]), lint('642,1290,3.6 649.4,1310,4.4 663,1328.6,5 676,1336,5.6 684,1337,4 683.4,1330.6,1'), lint('663.6,1333,6 676,1340,8 682.6,1349.6,7 680.4,1356.6,5 673.4,1353,.8'),
            lint('643.6,1331.6,2.4 646,1328.4,3.6 650,1333.4,5 650,1343,5 655,1350.4,5 662.4,1347.6,1.6'), lint('640,1372,3 644.4,1356.6,5 649,1346,4'), lint('640,1340,3 640,1349,1'), lint('642,1285,4 647,1271.4,6 657,1263.4,7 672,1258,6 684,1251.6,4 694,1241.6,.6'), lint('652,1267,3 664,1264.6,5 678,1262.6,.8'), lint('639,1254,5 646,1253.6,8 652,1249,7 660,1245,5.6 666,1247,4 665.6,1251.6,1'), blad_v(X, 1257, X, 1228, 15)]
    bandwerk(g, arm, 0, alle, V); bandwerk(g, top_, 0, alle, V); g.vlak(Point(X, Y).buffer(45).difference(Point(X, Y).buffer(31)), 3.4, 0, NOTEN); g.vlak(unary_union([box(X-52, Y-7, X-42, Y+7), box(X+42, Y-7, X+52, Y+7), box(X-6, Y-52, X+6, Y-42), box(X-6, Y+42, X+6, Y+52)]), 2.9, 0, NOTEN)
    for x, y in [(X+a, Y+b) for a, b in ((38, 0), (-38, 0), (0, 38), (0, -38))]: g.knop(x, y, 2.8, 'r.3+.8 k1.4+1', 3.4, AHORN, 1)
    for x, y in ((756, 1376), (718, Y), (789, Y), (894, 1382), (877, 1397), (945, Y), (655, 1291)): [g.knop(q.x, q.y, 2.6, 'r.3+.8 k1.4+1', 2.4, AHORN, 1) for q in {(round(e.x, 1), round(e.y, 1)): e for e in (f(Point(x, y)) for f in alle)}.values() if V.contains(q.buffer(3))]
    g.knop(X, Y, 32, [(0, 0), (.4, 4), (2, 5.4), (4.6, 5.4), (6, 3.4), (9, 3.4), (11, 7), (14, 9)], 0, HOUT, 2); stervorm(g, X, Y, 18.6, 8, 9, 8)


@blad(B_70, 'Vak- en paneelzolderingen', (12, -58), 1576, ligt=-1)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1a, fig_1b, fig_2a, fig_2b, fig_2c, fig_3a, fig_3b, fig_4a, fig_4b, fig_4c, fig_4d): f(g)
