"""Gugel, plaat III.23: musea. Doorsneden van schilderijenzalen met bovenlicht te München, Düsseldorf, Berlijn, Kassel en Amsterdam, twee stelsels van lichtinval en drie plattegronden.
De gebouwen zijn opengesneden zoals op plaat III.4: vooraan het snijvlak, daarachter loopt de zaal door tot een achterwand. De omtrek van het gesneden werk is van de plaat genomen
en strak getrokken; de diepte van de zalen staat niet op de plaat en is gekozen."""
from i_97_bovenlichten import *
from scan import beeldwerk
from smeed import bestand, foto, MAP

B_118 = '152L'


# ---- Hulpen voor opengesneden gebouwen ----
def strak(p, tol=.35, hoek_=5., kort=2.2):
    """Een ring met rechte lijnen: bijna liggende en staande kanten worden precies liggend en staand."""
    p = list(Polygon(p).simplify(tol).exterior.coords)[:-1]; n = len(p); X, Y = list(range(n)), list(range(n))
    def top(V, i):
        while V[i] != i: i = V[i]
        return i
    for i in range(n):
        (x0, y0), (x1, y1) = p[i], p[(i+1) % n]; l = math.hypot(x1-x0, y1-y0); a = abs(math.degrees(math.atan2(y1-y0, x1-x0))) % 180
        if l < kort: continue
        if min(a, 180-a) < hoek_: Y[top(Y, i)] = top(Y, (i+1) % n)
        elif abs(a-90) < hoek_: X[top(X, i)] = top(X, (i+1) % n)
    def gem(V, k):
        S = {}
        for i in range(n): S.setdefault(top(V, i), []).append(p[i][k])
        return [sum(S[top(V, i)])/len(S[top(V, i)]) for i in range(n)]
    return list(zip(gem(X, 0), gem(Y, 1)))


def massa(blad_, naam, vak, dun=2.4, klein=8., tol=.35, wis=(), bij=(), niveau=.5):
    """Het zwarte, gesneden werk in `vak`: alles wat dikker is dan `dun`, met rechte kanten. `wis` haalt vlakken weg, `bij` voegt ze toe; het resultaat wordt bewaard in smeedwerk/."""
    alle = bestand(blad_); sleutel = json.dumps(['massa', list(vak), dun, klein, tol]+([niveau] if niveau != .5 else []))
    if alle.get(naam, {}).get('eis') != sleutel:
        from skimage.measure import find_contours
        a = foto(blad_, vak, 3); f = 4; a = nd.gaussian_filter(nd.zoom(a, 2, order=1), .9)*.5/niveau; m = a > .5; m = nd.binary_fill_holes(m) & (m | (nd.uniform_filter(a, 5) > .5)); r = dun/2*f
        kern_ = nd.distance_transform_cdt(np.pad(m, 1), 'chessboard')[1:-1, 1:-1] > r; ruim = nd.distance_transform_cdt(~kern_, 'chessboard') <= r+1; q = np.pad(np.where(ruim, a, 0), 1); vol = Polygon(); uit = []
        for c in sorted((c for c in find_contours(q, .5) if len(c) > (16 if dun > 1 else 8)), key=len, reverse=True):
            d = Polygon([(vak[0]-3+(x-1+.5)/f, vak[1]-3+(y-1+.5)/f) for y, x in c]).buffer(0)
            if d.area > (klein if not vol.intersects(d) else 2): vol = vol.symmetric_difference(d)
        for d in delen(vol.intersection(box(*vak)).buffer(.15, join_style=2).buffer(-.45 if dun > 1 else -.17, join_style=2).buffer(.3 if dun > 1 else .02, join_style=2)):
            if d.area < klein: continue
            v = Polygon(strak(d.exterior.coords, tol), [strak(i.coords, tol) for i in d.interiors if Polygon(i).area > 2]).buffer(0); uit += [e for e in delen(v) if e.area > klein]
        alle = bestand(blad_); alle[naam] = {'eis': sleutel, 'v': [[[round(v, 2) for xy in list(e.coords)[:-1] for v in xy] for e in (d.exterior, *d.interiors)] for d in uit]}; MAP.mkdir(exist_ok=True)
        (MAP/f'{blad_}.json').write_text(json.dumps(alle, separators=(',', ':'))+'\n', encoding='utf-8', newline='\n')
    p = lambda v: list(zip(v[::2], v[1::2])); vorm_ = lambda v: v if hasattr(v, 'area') else Polygon(pad(v)).buffer(0) if isinstance(v, str) else box(*v) if len(v) == 4 and not hasattr(v[0], '__len__') else Polygon(v).buffer(0)
    q = unary_union([Polygon(p(d[0]), [p(i) for i in d[1:]]).buffer(0) for d in alle[naam]['v']]+[vorm_(v) for v in bij])
    return q.difference(unary_union([vorm_(v) for v in wis])) if wis else q


def P3(g, p): return np.array([p[0], p[1], g.H-p[2]], float)


def ligger(g, p, q, b, h, mat=HOUT, op=0.):
    """Een rechte balk of staaf in de ruimte tussen twee punten (x, diepte, y): `h` hoog in het staande vlak, `b` breed; met `op` ligt de bovenkant zoveel boven de lijn."""
    A, E = P3(g, p), P3(g, q); u = E-A; l = float(np.linalg.norm(u)); u /= l; v = np.array([0, 0, 1.])-u*u[2]; v = v/np.linalg.norm(v) if np.linalg.norm(v) > .05 else np.array([0, -1., 0]); n = np.cross(u, v)
    g.b.d.append({'g': [[mat, 0, -b/2, b/2, [0, round(op-h, 2) if op else -h/2, round(l, 2), round(op, 2) if op else h/2]]], 'm': [round(float(e), 5) for r in range(3) for e in (u[r], n[r], v[r], A[r])]})


def vlak3(g, P, dik=1.2, mat=WIT, op=0.):
    """Een plaat door de punten P = (x, diepte, y) in een vlak; `op` schuift de plaat langs de normaal naar boven (of naar voren)."""
    Q = [P3(g, p) for p in P]; o = Q[0]; u = Q[1]-Q[0]; u /= np.linalg.norm(u); n = np.cross(u, next(q-o for q in Q[2:] if np.linalg.norm(np.cross(u, q-o)) > .1)); n /= np.linalg.norm(n)
    if n[2] < -.001 or abs(n[2]) < .001 and n[1] > 0: n = -n
    v = np.cross(n, u); V = Polygon([(float((q-o)@u), float((q-o)@v)) for q in Q]).buffer(0)
    for d in delen(V): g.b.d.append({'g': [[mat, 0, round(-op, 2), round(dik-op, 2), [round(e, 2) for c in list(d.exterior.coords)[:-1] for e in c]]], 'm': [round(float(e), 5) for r in range(3) for e in (u[r], -n[r], v[r], o[r])]})


def glasvlak(g, P, X, dik=.8, b=1.2, h=2., mat=STAAL, glas=GLAS):
    """Een hellend glasdak: het vlak P in glas, met roeden tussen de punten van X = [(p, q), ...]."""
    vlak3(g, P, dik, glas); [ligger(g, p, q, b, h, mat, 1.) for p, q in X]


def lijstwerk(g, vak, d, rand=4., blad_=None, mat=NOTEN, doek=N, uit=2.4):
    """Een schilderij met lijst op de achterwand op diepte d; met `blad_` staat de tekening van de plaat erop."""
    x0, y0, x1, y1 = vak; r = rand; g.lijst([(x0+r, y0+r), (x1-r, y0+r), (x1-r, y1-r), (x0+r, y1-r)], f'r{r*.18:.2f}+{uit*.5:.2f} o{r*.4:.2f}+{uit*.5:.2f} t{r*.27:.2f}+{uit*.25:.2f} r{r*.15:.2f}-{uit*.6:.2f}', -d, 1, mat, .5)
    g.vlak((x0+r-.4, y0+r-.4, x1-r+.4, y1-r+.4), -d+.7, d+.2, doek)
    if blad_: prent(g, blad_, (x0+r+.5, y0+r+.5, x1-r-.5, y1-r-.5), d-.7, NOTEN)


def prent(g, blad_, vak, d, mat=LEI, hoog=.35, dun=.3, klein=.4, tol=.12, wis=(), zak=.2, niveau=.34):
    """De getekende lijnen in een vak (een schilderij, een sgraffito, een fijn ornament) als dun opgelegd werk op een vlak op diepte d."""
    q = massa(blad_, 'prent '+','.join(f'{v:g}' for v in vak), vak, dun, klein, tol, wis, niveau=niveau); plak(g, q, d-hoog, d+zak, mat, klein=.2)


def ringen_(g, v, T, mat=WIT, kop=BAK, d0=0.):
    """Alle stukken van een doorsnede (een vlak uit `massa`) naar achteren doortrekken."""
    for q in delen(v): snij(g, q, T, mat, kop, d0)


# ---- 1: de zaal met de landschappen van Rottmann, nieuwe Pinacotheek te Muenchen ----
def fig_1(g):
    T, X0 = 130, 66.; m = massa(B_118, '1', (240, 236, 330, 410), 4.2); k = m.intersection(box(296, 236, 330, 410)); snij(g, k, T, N); snij(g, '250,238.6 262,239.6 300,243.4 300,249 262,245 250,243.6', T, LOOD, LOOD); snij(g, '249.6,253.4 254,252 297,285 297,292.6', T, WIT, MORTEL)
    snij(g, (244.6, 237.6, 250, 259), 84, WIT, MORTEL); plak(g, (X0, 402.4, 297, 405.6), 0, T+6, N)
    # achterwand, schuine zoldering, fries en glazen kap
    plak(g, (X0, 289, 297, 403), T, T+6); vlak3(g, [(X0, 84, 255), (249.6, 84, 255), (297, T, 290.4), (X0, T, 290.4)], 2, WIT); plak(g, (X0, 237.6, 250, 256), 84, 88)
    kapje = lambda x: 6+max(0, x-172); X = [X0+3+i*12.62 for i in range(15)]; R = [((x, kapje(x), 200+(kapje(x)-6)*.474), (x, 84, 237)) for x in X if x < 246]
    glasvlak(g, [(X0, 6, 200), (172, 6, 200), (250, 84, 237), (X0, 84, 237)], R, h=3); glasvlak(g, [(172, 6, 200), (250, 84, 237), (250, 0, 237), (172, 0, 200)], [((172+max(0, d-6), d, 200+max(0, d-6)*.474), (250, d, 237)) for d in (1, 13.6, 26.2, 38.8, 51.4, 64)], h=3); vlak3(g, [(X0, 0, 200), (172, 0, 200), (172, 6, 200), (X0, 6, 200)], .8, GLAS)
    ligger(g, (172, 6, 200), (250, 84, 237), 2.4, 3.4, STAAL, 1.4); ligger(g, (X0, 6, 200), (173, 6, 200), 2.4, 3, STAAL, 1); ligger(g, (172, 0, 200), (172, 6, 200), 2.4, 3, STAAL, 1); ligger(g, (X0, 37.6, 217), (203.6, 37.6, 217), 2, 2, STAAL); ligger(g, (203.6, 37.6, 217), (203.6, 0, 217), 2, 2, STAAL)
    for y0, y1, u in ((236, 239, 2.6), (253, 257, 2)): plak(g, (X0, y0, 250, y1), 84-u, 84, HOUT); plak(g, (250-3-u, y0, 250-3, y1), 0, 84, HOUT)
    A = [(74.6, 93.6), (103, 121.6), (127, 145), (151, 169.4), (176.4, 194.6), (202, 219.6), (226, 243)]; [g.lijst([(a+2, 244), (a+2, 251), (e-2, 251), (e-2, 244)], 'r.6+1 o1.4-.4', -84, 1, NOTEN, .5) for a, e in A]
    cove = lambda x, y, u=0: (x, 84+(y-255)*46/35.4-u, y)
    for a, e in ((X0, 90.6), (107, 141), (156, 191), (206, 241)): [ligger(g, cove(*p), cove(*q), 2, 1.6, HOUT) for p, q in (((a, 260), (e, 260)), ((a, 288), (e, 288)), ((a+.5, 259.4), (a+.5, 288.6)), ((e-.5, 259.4), (e-.5, 288.6)))]
    for x in (97.4, 148.6, 198): [ligger(g, cove(x+s, 256), cove(x+s, 290), 3, 2.4, HOUT) for s in (-3.4, 0, 3.4)]
    for d in (0, 42): [ligger(g, (254, d+s, 257), (294, d+s, 287.6), 2, 1.6, HOUT) for s in (3, 36)]
    wandlijst(g, X0, 296.4, 292, 299, T, 'r2+1 o3+3 r2+1'); snij(g, (292.6, 292, 296.6, 299), T, HOUT, KOPS); wandlijst(g, X0, 296.4, 318.6, 327, T, 'r3+1.4 o3.4+2.4 r2+1'); snij(g, '282,318.6 296.6,318.6 296.6,335 293,328 284,326', T, WIT, MORTEL)
    for a, e in ((104, 143), (153.6, 193.4), (204.4, 243), (254.6, 293)):
        lijstwerk(g, (a-1.4, 345, e+1.4, 386), T, 5.4); lijstwerk(g, (a, 301.6, e, 317.6), T, 2.2, mat=HOUT, doek=WIT); n = 5; w = (e+4-a+4)/n; [g.lijst([(a-4+i*w+1.4, 391), (a-4+i*w+1.4, 399.4), (a-4+(i+1)*w-1.4, 399.4), (a-4+(i+1)*w-1.4, 391)], 'r.6+1 o1-.4', -T, 1, NOTEN, .5) for i in range(n)]
    lijstwerk(g, (X0-9, 345, 91, 386), T, 5.4); [g.lijst([(x+1.2, 391), (x+1.2, 399.4), (x+9, 399.4), (x+9, 391)], 'r.6+1 o1-.4', -T, 1, NOTEN, .5) for x in (X0+1, X0+12)]
    wandlijst(g, X0, 296.4, 386, 390, T, 'r1.6+1 o1.6+1 r.8+.6', NOTEN); wandlijst(g, X0, 296.4, 400.2, 403, T, 'r2+1.8 o.8-.8', NOTEN)
    # het zuilenhalletje in het midden: vlakke kap met schuine randen, hoofdgestel en zuilen
    snij(g, '66,292.6 186,292.6 190,295 247,317 247,322 236,322 186,300 66,300', 21, HOUT, KOPS); vlak3(g, [(X0, 21, 300), (187, 21, 300), (247, 81, 322), (X0, 81, 322)], 2.6, HOUT, 2.6); vlak3(g, [(187, 0, 300), (187, 21, 300), (247, 81, 322), (247, 0, 322)], 2.6, HOUT, 2.6); vlak3(g, [(X0, 0, 295.6), (187, 0, 295.6), (187, 21, 295.6), (X0, 21, 295.6)], 2.6, HOUT, 2.6)
    sch = lambda x, d: (x, d, 301+(d-21)*22/60); x = X0+4
    while x < 243: ligger(g, sch(x, max(22, x-187+21)), sch(x, 79), 2.4, 2, NOTEN); x += 9.15
    for d in (23, 50, 78): ligger(g, sch(X0, d), sch(187+d-21, d), 2.4, 2.2, NOTEN)
    plak(g, (X0, 319, 251, 331.4), 77, 85); wandlijst(g, X0, 251, 318.6, 324.4, 77, 'r2+.8 o2.4+2 r1.4+.8'); snij(g, '238,318 254.6,318 254.6,322 252.4,325 252.4,331.4 242,331.4 242,325 238,322', 85)
    for x, d in ((97.4, 81), (148.6, 81), (198.4, 81), (247.4, 81), (247.4, 31)): zuil_96(g, x, d, 402.4, 331.4, 4.4, 6, 9, MARMER, 'korinthisch', 5)


# ---- 2: de kunsthal te Duesseldorp ----
def fig_2(g):
    T = 112; m = massa(B_118, '2', (366, 205, 625, 408), 5.4, wis=[(366, 205, 381, 262)]); ringen_(g, m.difference(box(393, 219, 600, 379)).difference(box(437, 200, 556, 379)), T, N); snij(g, massa(B_118, '2a', (380, 205, 612, 262), 4).intersection(Polygon([(382, 214), (436, 208), (436, 221), (416, 224), (400, 235), (393, 256), (382, 256)]).union(Polygon([(556, 208), (612, 214), (612, 256), (600, 256), (594, 238), (576, 224), (556, 221)]))).buffer(.01), T)
    E = [(393, 255), *cirkelboog(437, 255.4, 44, 180, 90, 36.6), *cirkelboog(556, 255.4, 44, 90, 0, 36.6), (600, 255), (600, 380), (393, 380)]; plak(g, Polygon(E).buffer(1), T, T+6); plak(g, (382, 307, 392.4, 381), 46, T, N); plak(g, (393, 382, 598, 404), T, T+4)
    # het gebogen dak met zijn ribben en beschot, en de lantaarn
    for c, s in ((445, -1), (551, 1)):
        B0, B1 = (cirkelboog(c, 226, r, 90, 180, ry, 5) if s < 0 else cirkelboog(c, 226, r, 90, 0, ry, 5) for r, ry in ((62.5, 63), (53.6, 54))); k = box(380, 155, 431, 236) if s < 0 else box(562, 155, 615, 236)
        for l, dik, mat in ((B0, 3.2, LOOD), (B1, 2.4, WIT)): snij(g, LineString(l).buffer(dik/2, cap_style=2).intersection(k), T, mat, mat)
        for d in (2, 28, 56, 84, T-6):
            for i in range(1, len(B0)-3, 3): balk_(g, B0[i], B1[i], 1.8, d, d+4, HOUT)
            plak(g, LineString([((a+e)/2, (b+f)/2) for (a, b), (e, f) in zip(B0, B1)]).buffer(1.2, cap_style=2).intersection(k), d+.4, d+3.6, HOUT)
    for s in (-1, 1): X = lambda x: 496.4+s*x; balk_(g, (X(0), 134.6), (X(71), 156), 4, 0, T, LOOD); balk_(g, (X(0), 140), (X(64), 158), 1.6, 3, T-3, GLAS); [balk_(g, (X(26.4), 141.4), (X(17), 149), 1.8, d, d+3, HOUT) for d in (2, 54, T-6)]; balk_(g, (X(65.4), 158), (X(60), 208), 1.6, 0, T, WIT); snij(g, box(min(X(60), X(66)), 156, max(X(60), X(66)), 166), T, HOUT, KOPS)
    for d in (2, 54, T-6): plak(g, (470, 148.4, 522, 151), d, d+3, HOUT); plak(g, (434, 154, 560, 156), d, d+3, HOUT)
    for i in range(9): [balk_(g, (496.4, 137.4), (496.4+s*66, 157), 2.4, 4+i*13, 5.4+i*13, HOUT) for s in (-1, 1)]
    for s in (-1, 1): balk_(g, (496.4, 199), (496.4+s*62, 207), 1.2, 1, T-1, GLAS); [balk_(g, (496.4, 199), (496.4+s*62, 207), 2.4, i*13.6, i*13.6+1.4, HOUT) for i in range(9)]
    for a, e in ((430, 440), (552, 562)): snij(g, f'{a},206.6 {e},206.6 {e},214 {e-1 if a < 500 else e},220 {a if a < 500 else a+1},220 {a},214', T, HOUT, KOPS)
    [plak(g, (438, 209.6, 554, 219.6), d, d+3, HOUT) for d in (0, T-3)]
    # het lichtscherm op 6 m boven de vloer, aan vier staven
    snij(g, '436,254 440,254 441,262 445,265.4 436.6,266', T-16, HOUT, KOPS, 16); snij(g, '556,254 552,254 551,262 547,265.4 555.4,266', T-16, HOUT, KOPS, 16); plak(g, (437, 257.6, 555, 266), 16, 19, HOUT); plak(g, (437, 257.6, 555, 266), T-19, T-16, HOUT); plak(g, (439, 259, 553, 260.2), 17, T-17, GLAS); [plak(g, (439, 257.8, 553, 260.6), d, d+1.4, HOUT) for d in range(28, 92, 12)]
    for x in (440.4, 551.4): [g.draai(x, 256, .7, [(0, 0), (37, 0)], -d, mat=STAAL) for d in (18, T-18)]
    # achterwand met de schilderijen
    wandlijst(g, 393, 600, 254, 258.6, T, 'r1.4+1 o2.4+1.6 r.8+.6'); wandlijst(g, 392.4, 600, 360, 364, T, 'r1.4+1 o1.8+1.2 r.8+.4', NOTEN); wandlijst(g, 392.4, 600, 375.4, 379.4, T, 'r3+1.6 o1-1', NOTEN)
    for v in ((396.6, 265.4, 427.4, 311), (432, 269, 476.6, 288.6), (482, 269, 510.4, 309), (515.4, 269, 558.6, 288.6), (563, 265.4, 593.4, 311), (432.4, 291, 452, 322.6), (457, 292, 476.4, 307), (515, 292, 534.4, 307), (539, 291, 558.4, 322.6), (397.6, 326, 422, 355.4), (428, 326, 452.6, 355.4), (458.6, 311.4, 532.6, 356), (538.6, 326, 562, 355.4), (569, 326, 593, 355.4)): lijstwerk(g, v, T, 3.4, B_118)
    g.vlak((479, 361, 511, 379), -38, 66, NOTEN); g.vlak((477.4, 356, 512.6, 361), -36, 68, HOUT)
    # het lagere dak links en de bekroning van de gevel rechts
    for y in (155.6, 166, 174, 184, 195, 206): plak(g, (370.4, y-1.4, 382+(0 if y > 190 else 24), y+1.2), 2, 6, HOUT); plak(g, (370.4, y-1, 382, y+.8), 6, T, HOUT)
    snij(g, (381, 154, 386, 206), T, HOUT, KOPS); snij(g, '370.4,222 382,222 382,232.6 370.4,232.6', T, N)


# ---- 3a: zaal van het oude museum te Berlijn, 3b: het stelsel van Tiede ----
def fig_3a(g):
    T = 112; ringen_(g, massa(B_118, '3a', (668, 196, 938, 408), 6).difference(box(696, 190, 911, 394)), T, N); snij(g, (693, 400, 913, 405.6), T, N); plak(g, (694, 198, 914, 401), T, T+6)
    c = 803.4
    for d in (3, 53, T-9):                                              # de oude houten kap, en de ijzeren spanten die het plafondlicht dragen
        for p, q in (((676, 152.6), (784, 125.6)), ((784, 125.6), (934, 190.4))): balk_(g, p, q, 3.4, d, d+6)
        for p, q in (((690, 160), (784, 136)), ((784, 136), (922, 195)), ((694, 166), (783, 143.6)), ((783, 143.6), (912, 196))): balk_(g, p, q, 1.8, d+1, d+5)
        for x, y in ((722, 141), (752, 133), (784, 130), (811, 138.4), (837, 150), (866, 163), (894, 174.6)): plak(g, (x-2.4, y-2, x+2.4, y+7), d, d+6, HOUT)
        balk_(g, (712, 154), (698, 164), 2.4, d, d+6); balk_(g, (709, 156), (690, 192), 2.4, d, d+6); plak(g, (675, 164, 710, 172), d+1, d+5, HOUT); plak(g, (683, 158, 691, 196), d, d+6, HOUT)
        for s in (-1, 1):
            X = lambda x: c+s*x; S = lambda p, q, b=2.4: balk_(g, (X(p[0]), p[1]), (X(q[0]), q[1]), b, d+2, d+4.4, STAAL)
            S((0, 152), (113, 197), 2.6); S((0, 181), (113, 198.6), 3); S((37, 167), (37, 187.6), 1.4); S((73, 181), (73, 199), 1.4); S((0, 181), (37, 166), 1.8); S((37, 188), (74, 180), 1.8)
        plak(g, (c-.8, 152, c+.8, 184), d+2, d+4.4, STAAL)
    for x, y in ((722, 137), (752, 129.6), (784, 122.6), (811, 135), (837, 146.4), (866, 159), (894, 171.6)): snij(g, (x-2.4, y-2.6, x+2.4, y+2.4), T, HOUT, KOPS)
    balk_(g, (676, 149.8), (784, 122.8), 1.2, 0, T, LOOD); balk_(g, (784, 122.8), (935, 188), 1.2, 0, T, LOOD)
    # zoldering: balken, het vak met cassetten in het midden en de holle rand
    for x in (731, 877): snij(g, (x-2.6, 190, x+2.6, 218), T, HOUT, KOPS)
    for a, e in ((695, 728), (880, 912)): plak(g, (a, 203, e, 206), 0, T, WIT)
    for x0, x1 in ((699, 709), (901, 910.6)): snij(g, (x0, 208, x1, 218), T, WIT, MORTEL)
    plak(g, (733, 191.6, 875, 193.4), 0, T, WIT)
    for x in (757, 781, c, 826, 851): snij(g, (x-3.4, 200, x+3.4, 210), T, HOUT, KOPS)
    plak(g, (756, 200.4, 852, 202.4), 0, T, GLAS); [plak(g, (756, 202.6, 852, 208), d, d+4, HOUT) for d in range(8, 108, 24)]
    g.kroon(695, 912, 246, 'r3+2 o4+3 r2-1 r2+3 o4+4 r3+2 r2-1 o4+4 r3+3 r3+3 r3+2', -T, 212, T+1, WIT, links=0, rechts=0)
    for s, x in ((1, 695.4), (-1, 911.6)): snij(g, Polygon([(x, 246), (x+s*3, 243), (x+s*3, 236), (x+s*8, 232), (x+s*8, 224), (x+s*13, 220), (x+s*13, 212), (x, 212)]), T, WIT, MORTEL)
    wandlijst(g, 694, 913, 261.6, 265.6, T, 'r1.4+1 o1.8+1 r.8+.5'); wandlijst(g, 694, 913, 376, 378.4, T, 'r1+.8 o1.4+.8', NOTEN); wandlijst(g, 694, 913, 393, 400, T, 'r5+1.6 o2-1.4', NOTEN)
    for x in range(700, 906, 26): g.lijst([(x, 381), (x, 390), (x+20, 390), (x+20, 381)], 'r.6+1 o1.4-.4', -T, 1, NOTEN, .5)
    p = cirkelboog(c, 305, 121, 150, 30, 113, 5); [balk_(g, a, e, .9, 1, 2, KOPER) for a, e in zip(p, p[1:]) if a[1] < 264]
    for s in (-1, 1): balk_(g, (c+s*109, 376), (c+s*100, 391), .9, 1, 2, KOPER)
    # rustbank in het midden
    D = 56; g.draai(802, 400, 27, [(0, 0), (4, 0), (4, -3), (6, -4)], -D, mat=NOTEN); g.draai(802, 394, 18, [(0, -3), (4, -3), (4, 2), (6, 3), (9, 2), (9, -9)], -D, mat=ROODMARMER); g.draai(802, 385, 7, [(0, 0), (2, .4), (16, -2.4), (17, -1), (21, -1.4), (21, -3), (22.4, -4)], -D, mat=MARMER)


def straal_118(g, p, q, r=.9, d=(0, .9), mat=KOPER): balk_(g, p, q, r, *d, mat)


def fig_3b(g):
    T = 40; c, y0 = 493.8, 1085; R = 117.4
    snij(g, box(391-3, 981, 391+.4, 1158), T, WIT, BAK); snij(g, box(597, 981, 600.4, 1158), T, WIT, BAK); snij(g, (372, 1157.4, 616, 1160.4), T, HOUT, KOPS); snij(g, (388, 980, 440, 983), T, WIT, BAK); snij(g, (551, 980, 600.4, 983), T, WIT, BAK); plak(g, (440, 981, 551, 982.2), .4, T, GLAS); [plak(g, (440+i*18.5-.6, 980.4, 440+i*18.5+.6, 983), .2, T, STAAL) for i in range(1, 6)]; plak(g, (391, 983, 597, 1157.6), T, T+3)
    p = cirkelboog(c, y0, R, 217, -37, stap=5); plak(g, LineString(p).buffer(.8, cap_style=2), -1.2, .2, STAAL)
    for y in (1125,): plak(g, (380, y-.5, 612, y+.5), -.8, 0, STAAL)
    plak(g, (478, y0-.5, 597, y0+.5), -.8, 0, STAAL); plak(g, (c-.5, 966, c+.5, 1157), -.8, 0, STAAL); g.knop(c, y0, 2.6, 'k1.4+1.4 r1', .8, STAAL)
    Y = [1031, 1057.4, 1085, 1111, 1139]
    for x0 in (440.4, 550.6): [straal_118(g, (x0, 983), (597, y), .9, (-1.6-i*.12, -.7)) for i, y in enumerate(Y)]
    for a, e in ((547, 565), (551, 568), (554, 575), (557, 580), (561, 581)):
        i = (547, 551, 554, 557, 561).index(a); y1 = (1015, 1035, 1056, 1077, 1102)[i]; y2 = (1000, 1014, 1037, 1061, 1088)[i]; q = [((1-t)**2*a+2*t*(1-t)*((a+e)/2-4)+t*t*e, (1-t)**2*y1+2*t*(1-t)*((y1+y2)/2-5)+t*t*y2) for t in (j/8 for j in range(9))]; plak(g, LineString(q).buffer(.45, cap_style=2), -2.2, -1.2, KOPER)
    plak(g, (596, 1031, 598.4, 1139), -1, T, NOTEN); [plak(g, (x-9, y-.6, x+9, y+.6), -1.4, 0, STAAL) for x in (391, 597) for y in (1031, 1139)]


def holle(g, O, x0, x1, T, dik=2., mat=WIT):
    """De holle rand van een koofplafond langs de achterwand: O = [(voorsprong, y), ...] van onder naar boven, met de hoeken in verstek tegen de zijkanten x0 en x1."""
    for (a, y), (b, z) in zip(O, O[1:]): vlak3(g, [(x0+a, T-a, y), (x1-a, T-a, y), (x1-b, T-b, z), (x0+b, T-b, z)], dik, mat)


# ---- 4: de oude Pinacotheek te Muenchen ----
def fig_4(g):
    T = 118; V = (36, 440, 490, 884); m = massa(B_118, '4', V, 5.4); w = [box(92, 580, 164.6, 600), box(92, 620, 164, 738), box(184, 600, 357, 738), Polygon([(184, 602), (184.6, 590), (187, 577), (191, 562), (197, 548), (206, 535), (218, 526), (238, 519), (304, 519), (324, 526), (336, 535), (345, 548), (351, 562), (355, 577), (357, 590), (357, 602)]), box(378, 600, 455, 738), box(361, 660, 375, 728), box(40, 756, 80, 884), box(464, 756, 490, 884), box(100, 830, 145, 884), box(405, 830, 445, 884), box(250, 820, 290, 884), box(60, 520, 164, 590), box(378, 520, 485, 590), box(246, 455, 298, 497)]
    dun_ = massa(B_118, '4b', V, 2.6, 4).intersection(unary_union([box(92, 734, 166, 760), box(186, 734, 357, 760), box(376, 734, 456, 760), box(92, 596, 166, 616), box(376, 603, 456, 614)])).difference(unary_union([Polygon([(x0, 762), *cirkelboog(c, 762, h, 180, 0, r), (x1, 762)]) for x0, x1, c, h, r in ((93, 163, 124, 30, 15.6), (184, 358, 271, 80, 17.5), (377, 455, 420, 30, 15.6))]))
    ringen_(g, m.difference(unary_union(w)).union(dun_), T, WIT)
    plak(g, (183, 736, 358, 739), .4, T, NOTEN); plak(g, (92, 736, 166, 739), .4, T, NOTEN); plak(g, (376, 736, 456, 739), .4, T, NOTEN); snij(g, (40, 880, 484, 883.6), T+8, N, MORTEL)
    # benedenverdieping: gewelven met gordelbogen, penanten en deuren
    plak(g, [(72, 881), (72, 760), (470, 760), (470, 881)], T, T+6, WIT, [box(203-1, 844, 244, 0), box(257, 829, 285, 881.4), box(111, 846, 133.4, 881.4), box(409, 846, 430, 881.4)][1:])
    for v, k in (((257, 829, 285, 881), 5.4), ((111, 846, 133.4, 881), 4.4), ((409, 846, 430, 881), 4.4)): deur_96(g, v, T, k, mat=NOTEN, vleugels=2)
    plak(g, Polygon([(184, 881), (184, 787), *[(x, y+.6) for x, y in cirkelboog(271, 826.6, 95.4, 155, 25, 87.4, 4)], (358, 787), (358, 881)]).buffer(0), T-.1, T, WIT, [box(257, 829, 285, 882)])
    for d in (26, T-10): plak(g, LineString([(186.6, 880), (186.6, 788), *cirkelboog(271, 826.6, 93, 155, 25, 80, 4), (355.4, 788), (355.4, 880)]).buffer(2, join_style=2).intersection(box(184, 700, 358, 880)), d, d+9, N)
    for x0, x1 in ((92, 153), (389, 451)):
        c, r = (x0+x1)/2, (x1-x0)/2
        for d in (26, T-10): plak(g, LineString([(x0+1.6, 880), (x0+1.6, 779), *cirkelboog(c, 779, r-1.6, 180, 0, 25.4), (x1-1.6, 779), (x1-1.6, 880)]).buffer(1.8, join_style=2), d, d+9, N)
        plak(g, Polygon([(x0-14, 776), *[(x, y-2) for x, y in cirkelboog(c, 779, r, 180, 0, 27)], (x1+14, 776), (x1+14, 745), (x0-14, 745)]).buffer(0).intersection(box(x0-1, 740, x1+1, 780)), 26, 30, WIT)
    for a, e in ((153, 184), (358, 389), (71, 92), (451, 470)): plak(g, (a, 758, e, 881), 22, 48, WIT); plak(g, (a, 758, e, 881), T-22, T, WIT); plak(g, (a-1, 861, e+1, 881), 21, 49, N); plak(g, (a-1, 861, e+1, 881), T-23, T, N)
    wandlijst(g, 184, 358, 860, 863, T, 'r1.4+1 o1.6-.6'); [wandlijst(g, a, e, 860, 863, T, 'r1.4+1 o1.6-.6') for a, e in ((92, 105), (140, 153), (389, 403), (437, 451))]
    # zuilen voor de gevel, met het balkon links
    for s, x, r in ((1, 51.6, 6), (1, 64.6, 3.4), (-1, 474, 3.6)): [zuil_96(g, x, d, 880.6, 762, r, 6, 6, N, 'ionisch') for d in (24, 84)]
    plak(g, (44, 748, 84, 762), 10, T, N); plak(g, (42, 737, 84, 742), 6, T, N); plak(g, (44, 742, 84, 748), 9, T, N); plak(g, (44, 712.6, 80, 717), 8, T, N); plak(g, (45, 731, 80, 737), 8, T, N)
    [g.balusters(47, 79, 4, 731, 717, 2.2, uit=-d, mat=N) for d in (11,)]; [g.draai(48, 731, 1.6, [(0, 0), (4, 1), (9, -.6), (14, .4)], -d, mat=N) for d in range(20, 114, 7)]
    for x0, x1 in ((66, 92), (455, 472)): plak(g, (x0+6 if x0 < 100 else x0, 611, x1 if x0 < 100 else x1-4, 738), 24, 50, WIT); plak(g, (x0+6 if x0 < 100 else x0, 611, x1 if x0 < 100 else x1-4, 738), T-20, T, WIT)
    for x in (74, 465.6): [zuil_96(g, x, d, 712, 660, 4.4, 5, 6, N, 'ionisch', 4) for d in (24, 84)]; [plak(g, (x-5, 618, x+5, 646), d-5, d+5, N) for d in (24, 84)]
    # bovenzaal: achterwand, holle rand, schilderijen
    D = [(257, 680, 284, 737.4), (110.6, 680, 137.4, 737.4), (425, 706, 445, 737.4)]; plak(g, (183, 598, 359, 738), T, T+6, WIT, [box(*D[0])]); plak(g, (92, 600, 165, 738), T, T+6, WIT, [box(*D[1])]); plak(g, (377, 600, 456, 738), T, T+6, WIT, [box(*D[2])]); [deur_96(g, v, T, 4.6, mat=NOTEN, vleugels=2) for v in D]
    O = [(0, 600), (.6, 590), (3, 577), (7, 562), (13, 548), (22, 535), (34, 525), (52, 518)]; holle(g, O, 184, 358, T); wandlijst(g, 184, 358, 600, 612, T, 'r2+1.6 o2.4+1.6 r1+.6 r2-.6 o2.6+2.4 r1.6+1')
    cv = lambda x, y, u=0.: (x, T-float(np.interp(y, [q[1] for q in O[::-1]], [q[0] for q in O[::-1]]))-u, y)
    for a, e in ((184, 224), (232, 252), (259, 281), (289, 310), (318, 358)):
        a, e = max(a, 190), min(e, 352); [ligger(g, cv(*p, .8), cv(*q, .8), 1.6, 2, NOTEN) for p, q in (((a, 572), (e, 572)), ((a, 592), (e, 592)), ((a, 572), (a, 592)), ((e, 572), (e, 592)))]
        [ligger(g, cv((a+e)/2-k*(e-a)*.28, 582, 1), cv((a+e)/2+k*(e-a)*.28, 582, 1), 1, 7, KOPER) for k in (1,)]
    for y, h in ((562, 2.6), (553, 2)): x = float(np.interp(y, [q[1] for q in O[::-1]], [q[0] for q in O[::-1]])); ligger(g, cv(184+x, y, 1), cv(358-x, y, 1), 2, h, NOTEN)
    for x in (241, 306): g.b.d.append({'g': [[KOPER, 7, 0, 0, [9, 1, 9, -1.6, 6.4, -2.4, 4, -1, 0, -.6, 0, 1]]], 'm': [1.25, 0, 0, x, 0, .75, .66, T-19, 0, -.66, .75, round(g.H-539, 1)]})
    for v in ((192, 623, 239, 681), (249.6, 626, 293.6, 667), (303, 623, 351, 683), (191.6, 693, 203.4, 712), (207.4, 688, 225, 711), (232, 693, 246.6, 712), (297.4, 693, 311, 712), (317.6, 688, 335.6, 712), (341, 693, 355, 712)): lijstwerk(g, v, T, 4.4 if v[2]-v[0] > 30 else 2.6, B_118)
    wandlijst(g, 184, 253, 718, 721, T, 'r1+1 o1.4+.8 r.6+.4', NOTEN); wandlijst(g, 289, 358, 718, 721, T, 'r1+1 o1.4+.8 r.6+.4', NOTEN); [plak(g, (x, 721, x+1.4, 736), T-1, T, NOTEN) for x in (184, 196, 210, 224, 238, 290, 303, 317, 331, 345, 356)]
    # zijzalen: gewelf, wandvlakken met grotesken, lunetten
    for x0, x1, c, y in ((92, 164, 123, 645), (378, 455, 419.6, 645)):
        r = 31.6; wandlijst(g, x0, x1, 646, 658, T, 'r2+1.6 o2.6+2 r1+.6 r2-.6 o2.6+2 r1.8+1'); g.boog(c, 646, r-4, 'r1+1.4 t1.8+1 r1.2-.4', -T, ry=29, mat=N)
        prent(g, B_118, (c-r+6, 616, c+r-6, 645), T, NOTEN, .5)
    prent(g, B_118, (97, 666, 106, 716), T, KOPER, .5); prent(g, B_118, (142.6, 666, 150.6, 716), T, KOPER, .5); prent(g, B_118, (100, 660, 146, 673), T, NOTEN, .5); prent(g, B_118, (154, 660, 163, 716), T, NOTEN, .5); prent(g, B_118, (154, 620, 163, 645), T, NOTEN, .5)
    for v in ((386, 666, 441.4, 678.6), (381, 684, 397.6, 712), (402, 684, 417, 712), (422, 685, 446, 693)): lijstwerk(g, v, T, 2.4, B_118)
    wandlijst(g, 378, 421, 718, 721, T, 'r1+1 o1.4+.8 r.6+.4', NOTEN); wandlijst(g, 449, 455, 718, 721, T, 'r1+1 o1.4+.8 r.6+.4', NOTEN)
    # hogere hoekpaviljoens achter de lage daken: lunetvensters, pijlers, kariatide en schilddak
    for s in (0, 1):
        X = (lambda x: x) if not s else (lambda x: 541.6-x); U = 56; k = lambda a, y0, e, y1: (min(X(a), X(e)), y0, max(X(a), X(e)), y1)
        L = Polygon([(X(q), y) for q, y in cirkelboog(123, 569, 27, 180, 0, 26)]); plak(g, box(*k(84, 527, 165, 592)), U, U+6, WIT, [L]); plak(g, L, U+4, U+5, GLAS); [plak(g, box(X(x)-.7, 540, X(x)+.7, 569).intersection(L), U+2.6, U+5, HOUT) for x in (107, 115, 123, 131, 139)]; plak(g, box(*k(96, 556, 150, 557.6)).intersection(L), U+2.6, U+5, HOUT)
        g.boog(X(123), 569, 27, 'r2+1.4 o2.4-.6 r1-.8', -U, ry=26, mat=N); g.vlak([(X(120), 536), (X(126), 536), (X(125.2), 546), (X(120.8), 546)], -U+3, U+1, N)
        a, _, e, _ = k(64, 0, 165, 0); g.kroon(a+8 if not s else a, e if not s else e-8, 540, 'r3+1 o4+3 r2+1 r3+3 o3+2 r2+1', -U, None, 128, N, links=1-s, rechts=s); wandlijst(g, *((92, 165) if not s else (377, 450)), 568, 573, U, 'r2+1 o2.4+1.4 r.6+.4', N)
        plak(g, box(*k(84, 540, 92, 590)), U-3, U+4, N); plak(g, box(*k(62, 570, 78, 573)), U-6, U+10, N); plak(g, box(*k(64, 573, 76, 588)), U-4, U+8, N); plak(g, box(*k(62, 588, 78, 592)), U-6, U+10, N); plak(g, box(*k(66, 536, 84, 540)), U-3, U+8, N)
        g.samen(lambda: gewaadbeeld(g, X(71), 540, 570, -U+1)) if not s else plak(g, box(*k(66, 540, 76, 570)), U-3, U+7, N)
        H_ = [(X(70), U-6, 526), (X(165), U-6, 526), (X(230), 112, 484), (X(178), 112, 484)]; vlak3(g, H_, 1.6, LOOD); vlak3(g, [(X(70), U-6, 526), (X(178), 112, 484), (X(70), 176, 526)], 1.6, LOOD); vlak3(g, [(X(70), 176, 526), (X(178), 112, 484), (X(230), 112, 484), (X(165), 176, 526)], 1.6, LOOD)
        for x in (66, 82): g.b.d.append({'g': [[N, 0, 0, 5, [round(v, 1) for c in ((X(x)-3.4, g.H-526), (X(x)+3.4, g.H-526), (X(x)+3, g.H-518), (X(x), g.H-514), (X(x)-3, g.H-518)) for v in c]]], 'm': [1, 0, 0, 0, 0, 1, 0, U-9, 0, 0, 1, 0]})
        plak(g, LineString([(X(166), 577), (X(92), 591)]).buffer(1.2, cap_style=2), 0, U, LOOD); [plak(g, LineString([(X(166), 581), (X(94), 594)]).buffer(1, cap_style=2), d, d+3, HOUT) for d in (2, 26, 50)]; plak(g, (k(92, 594, 166, 597)), 2, 5, HOUT)
    # kap en lantaarn
    for s in (-1, 1):
        X = lambda x: 271.4+s*x; balk_(g, (X(31), 497), (X(110), 526), 3, 0, T, LOOD); [balk_(g, (X(34), 503), (X(100), 529), 2, d, d+3, HOUT) for d in (3, 58, T-6)]
        [balk_(g, (X(36), 508), (X(72), 553), 2.2, d, d+3, HOUT) for d in (3, 58, T-6)]; [balk_(g, (X(62), 520), (X(84), 551), 2.2, d, d+3, HOUT) for d in (3, 58, T-6)]
        balk_(g, (X(32), 496), (X(23), 460), 1.2, 6, T-6, GLAS); [balk_(g, (X(32), 496), (X(23), 460), 2.4, 5+i*15, 7+i*15, STAAL) for i in range(8)]; balk_(g, (X(0), 453), (X(24), 460), 1.2, 4, T-4, GLAS); [balk_(g, (X(0), 453), (X(24), 460), 2.2, 4+i*15, 5.6+i*15, STAAL) for i in range(8)]
        balk_(g, (X(0), 485), (X(33), 497), 1.2, 1, T-1, GLAS); [balk_(g, (X(0), 485), (X(33), 497), 2.2, 2+i*15, 3.6+i*15, HOUT) for i in range(8)]; snij(g, box(min(X(30.4), X(33)), 497, max(X(30.4), X(33)), 520), T, HOUT, KOPS)
    for d in (4, T-6): plak(g, (248, 458.6, 295, 461), d, d+2, STAAL); [plak(g, (271.4+x-1, 460, 271.4+x+1, 495), d, d+2, STAAL) for x in (-21, -10.5, 0, 10.5, 21)]
    plak(g, (240, 498, 303, 519), T-8, T-5, WIT); g.lijst([(246, 503), (246, 512), (297, 512), (297, 503)], 'r1+1 o2+.6', -T+8, 1, NOTEN, .5)


# ---- 5: het museum te Kassel ----
def fig_5(g):
    T = 118; X0, X1 = 520, 946; m = massa(B_118, '5', (518, 450, 950, 884), 6); w = [box(592, 525, 783, 700), box(590, 440, 785, 512), box(520, 440, 575, 850), box(801, 440, 912, 700), box(600, 712, 780, 803), box(800, 712, 905, 800), box(800, 818, 905, 866), box(640, 695, 740, 714)]
    ringen_(g, m.difference(unary_union(w)), T, WIT); snij(g, Polygon([(801, 706), (830, 700.6), (866, 699.4), (912, 706), (912, 711), (880, 704.6), (855, 703), (830, 704.6), (801, 711)]), T, WIT)
    snij(g, (598, 806, 781, 882), T, GROND, GROND); snij(g, (520, 848, 575, 882), T, GROND, GROND); snij(g, (641, 868, 904, 882), T, GROND, GROND); snij(g, (935, 827, X1, 882), T, GROND, GROND)
    # gewelf onder de grote zaal met de lichtkoker, en dat onder de zijzaal
    B0 = [(608, 713), (640, 706.4), (672, 698.4), (672, 693), (706, 693), (706, 698.4), (738, 706.4), (770, 713), (770, 719.6), (736, 712), (706, 704), (689, 702.4), (672, 704), (642, 712), (608, 719.6)]; snij(g, Polygon(B0).difference(box(673, 690, 705, 706)), T, WIT)
    plak(g, Polygon([(598, 803), (598, 720), (608, 714), (672, 703), (706, 703), (770, 714), (781, 720), (781, 803)]).buffer(0), T, T+6, WIT, [box(673, 752, 703.6, 803.4)]); plak(g, box(598, 720, 781, 806).difference(Polygon([(607, 806), (607, 748), *cirkelboog(689, 782, 91, 157, 23, 82), (771, 748), (771, 806)])), T-20, T, N)
    deur_96(g, (673, 752, 703.6, 803), T, 3.6, panelen=((.0, .2), (.24, .72), (.77, 1.)), vleugels=2, mat=NOTEN); plak(g, (598, 803, 781, 806.4), .3, T, NOTEN)
    for x in (606, 632, 741, 770): plak(g, (x-1, 722, x+1, 803), T-1, T, N)
    plak(g, (801, 703, 912, 806), T, T+6, WIT, [box(839, 752, 868, 803)]); g.boog(855, 750, 52, 'r1.4+1.6 o2+1.2 r1.2+.6', -T, mat=N, onder=788, ry=48); g.boog(855, 750, 57, 'r1+1', -T, mat=N, onder=803, ry=54); deur_96(g, (839, 753, 868, 803), T, 3.6, ((.0, .2), (.24, .72), (.77, 1.)), 2, NOTEN)
    wandlijst(g, 801, 834, 787, 790, T, 'r1.4+1 o1.6-.6', N); wandlijst(g, 873, 909, 787, 790, T, 'r1.4+1 o1.6-.6', N); plak(g, (801, 803, 912, 806), .3, T, NOTEN); plak(g, (801, 812, 913, 868), T, T+6, WIT); plak(g, box(801, 812, 905, 868).difference(Polygon([(804, 869), (804, 832), *cirkelboog(855, 846, 52, 162, 18, 27), (905, 832), (905, 869)])), T-14, T, WIT)
    # vloeren met de roosters
    for a, e, y in ((592, 672, 694), (706, 782, 694), (801, 912, 694)): plak(g, (a, y-1.4, e, y+1), .3, T, HOUT); n = round((e-a)/11); [snij(g, (a+2+i*(e-a)/n, y+1, a+5.4+i*(e-a)/n, y+5), T, HOUT, KOPS) for i in range(n)]
    for y in (695, 807): snij(g, (520, y-1.6, 578, y+1.6), T, HOUT, KOPS); [snij(g, (522+i*11, y+1.6, 525.6+i*11, y+6), T, HOUT, KOPS) for i in range(5)]; snij(g, (520, y+6, 578, y+8), T, WIT, MORTEL)
    # bovenzaal: achterwand met het grote schilderij, zijvakken met deuren, bank en holle rand
    plak(g, (590, 568, 786, 694), T, T+6, WIT, [box(603, 628, 617, 693), box(760, 628, 774.4, 693)]); lijstwerk(g, (625, 576, 751, 676), T, 4.6); [lijstwerk(g, v, T, 3) for v in ((593.6, 577, 622, 619), (754, 577, 783, 619))]
    for v in ((603, 628, 617, 693), (760, 628, 774.4, 693)): deur_96(g, v, T, 3.4, mat=NOTEN); g.kroon(v[0]-3.4, v[2]+3.4, v[1]-3.4, 'r1.4+1 o2+1.6 r1.6+1', -T, None, T+6, WIT)
    for x in (621, 755.6): plak(g, (x-2, 576, x+2, 693), T-2, T, HOUT)
    wandlijst(g, 590, 786, 562, 575, T, 'r2+1.6 o3+2 r1.6+1 r2-1 o3+2.6 r1.4+1'); O = [(0, 562), (1, 554), (5, 546), (12, 540), (22, 536)]; holle(g, O, 592, 784, T)
    cv = lambda x, y, u=0.: (x, T-float(np.interp(y, [q[1] for q in O[::-1]], [q[0] for q in O[::-1]]))-u, y); [ligger(g, cv(x, 560, .6), cv(x, 539, .6), 1.6, 1.4, HOUT) for x in (614, 636, 663, 689, 715, 742, 764)]; prent(g, B_118, (650, 537, 730, 560), T-13, N, 2., .7)
    for a, e in ((628, 672), (706, 751)): plak(g, (a, 675, e, 678), T-12, T-2, HOUT); plak(g, (a, 678, e, 691), T-9, T-7, NOTEN); [plak(g, (a+i*(e-a)/3+1, 680, a+(i+1)*(e-a)/3-1, 689), T-10, T-9, HOUT) for i in range(3)]; plak(g, (a, 690, e, 693), T-13, T-1, HOUT)
    snij(g, '662,680 669,680 671,684 671,693 660,693', 60, WIT, MORTEL, 26); snij(g, '716,680 709,680 707,684 707,693 718,693', 60, WIT, MORTEL, 26); plak(g, (669, 667, 709, 670), 24, 62, HOUT); plak(g, (671, 670, 707, 693), 28, 58, NOTEN)
    snij(g, '590,534 626,524 640,530 640,536 612,540 600,550 594,562 590,562', T, WIT, MORTEL); snij(g, '786,534 752,524 738,530 738,536 766,540 778,550 783,562 786,562', T, WIT, MORTEL)
    # plafondlicht op spanten, en de ijzeren kap uit de tekening
    balk_(g, (640, 527), (689, 515.6), 1.2, 0, T, GLAS); balk_(g, (689, 515.6), (738, 527), 1.2, 0, T, GLAS); [plak(g, (640, 528, 738, 534), d, d+4, HOUT) for d in range(1, 116, 28)]; [balk_(g, a, (689, 515.6), 2.6, d, d+2, HOUT) for a in ((640, 527), (738, 527)) for d in range(1, 116, 14)]
    for s in (-1, 1):                                                  # het ijzeren spant: twee randen met staven ertussen, een trekband en de stijl
        X = lambda x: 689+s*x
        for d in (0, 56, T-6):
            for a, e, w_ in (((3, 467), (108, 501), 2.6), ((2, 474), (106, 506), 1.8), ((0, 480), (62, 498), 1.6), ((0, 487), (104, 503), 2.4), ((0, 503), (100, 502), 2.4), ((0, 494), (66, 514), 2), ((66, 514), (104, 505), 2), ((62, 498), (66, 514), 1.4), *[((x, 466+x*.324), (x-6, 474+(x-6)*.306), 1.4) for x in range(12, 104, 10)], ((36, 478), (36, 490), 1.4), ((18, 474), (36, 490), 1.4), ((62, 486), (62, 498), 1.4), ((36, 502), (18, 486), 1.6), ((66, 514), (58, 527), 2), ((104, 506), (92, 526), 2)): balk_(g, (X(a[0]), a[1]), (X(e[0]), e[1]), w_, d, d+3, STAAL)
    for d in (0, 56, T-6): plak(g, (687.6, 461, 690.4, 504), d-.2, d+3.2, STAAL)
    for s in (-1, 1):
        X = lambda x: 689+s*x; balk_(g, (X(0), 460.4), (X(16), 464), 2, 0, T, STAAL); balk_(g, (X(14), 465), (X(52), 477), 1.2, 0, T, GLAS); [balk_(g, (X(14), 465), (X(52), 477), 2.4, d, d+1.6, STAAL) for d in range(1, 116, 14)]; balk_(g, (X(52), 477), (X(110), 495.6), 2, 0, T, LEI); [snij(g, box(X(x)-1.6, y-1.6, X(x)+1.6, y+3), T, STAAL, STAAL) for x, y in ((18, 468), (36, 474), (54, 479.4), (72, 485), (92, 491))]
        plak(g, (min(X(97), X(84)), 505, max(X(97), X(84)), 520), T, T+2, WIT)
    snij(g, (584, 494, 590, 500), T, STAAL, STAAL); plak(g, (592, 505, 786, 526), T, T+3, WIT)
    # rechterzaal en de lagere daken met de gevelbekroning
    plak(g, (801, 512, 912, 694), T, T+6, WIT, [box(880, 648, 900, 693)]); deur_96(g, (880, 648, 900, 693), T, 2.4, mat=NOTEN); wandlijst(g, 801, 912, 585, 590, T, 'r1.6+1.4 o2+1.4 r1+.6'); snij(g, (801, 562, 912, 569), T, HOUT, KOPS); plak(g, (801, 569.4, 912, 572), 0, T, WIT)
    plak(g, (803, 675, 876, 678), T-11, T-1, HOUT); plak(g, (803, 678, 876, 691), T-9, T-7, NOTEN); [plak(g, (804+i*18, 680, 820+i*18, 689), T-10, T-9, HOUT) for i in range(4)]; plak(g, (803, 690, 876, 693), T-12, T-1, HOUT)
    balk_(g, (798, 498), (918, 541), 2.2, 0, T, LEI); [balk_(g, (800, 503), (914, 544), 2.6, d, d+4, HOUT) for d in (3, 56, T-8)]; [snij(g, box(x-1.6, y-1.8, x+1.6, y+2.4), T, HOUT, KOPS) for x, y in ((826, 512), (852, 521.4), (880, 531))]; [plak(g, (801, 540, 912, 543.4), d, d+4, HOUT) for d in (3, 56, T-8)]
    balk_(g, (584, 498), (520, 517), 2.2, 0, T, LEI); [balk_(g, (584, 503), (520, 522), 2.6, d, d+4, HOUT) for d in (3, 56, T-8)]; snij(g, (520, 528, 578, 532), T, WIT, MORTEL); snij(g, (520, 562, 578, 569), T, WIT, MORTEL); wandlijst(g, 520, 578, 581, 585, T, 'r1.4+1 o2+1.4 r.6+.4')
    plak(g, (520, 532, 578, 848), T, T+6, WIT, [box(555, 762, 572, 803)]); deur_96(g, (555, 762, 572, 803), T, 3, ((.0, .24), (.28, .72), (.77, 1.)), 1, NOTEN); [plak(g, (522+i*3, 544, 523.4+i*3, 561), 40, 42, HOUT) for i in range(10)]; plak(g, (520, 542, 552, 544), 39, 43, HOUT)
    for a, e, d0, w_ in (((553, 651), (520, 632), 26, 20), ((553, 651), (520, 671), 50, 20), ((553, 723), (520, 703), 26, 20), ((553, 723), (520, 743), 50, 20), ((550, 803), (520, 784), 26, 20), ((550, 806), (520, 825), 50, 20)):
        n = 8; dx, dy = (e[0]-a[0])/n, (e[1]-a[1])/n; q = [(a[0]+i*dx, a[1]+j*dy) for i in range(n) for j in ((i, i+1) if dy < 0 else (i, i))]; P = [(a[0]+dx*i, a[1]+dy*(i+(1 if dy < 0 else 0))) for i in range(n)]; [plak(g, (x+dx, y, x, y+3.6), d0, d0+w_, N) for x, y in P]
    for y in (651, 723): plak(g, (553, y, 578, y+3.6), 26, 70, N)
    # gevel rechts: vensters in de dag, borstwering met beeld, keldervenster
    for y0, y1 in ((580, 688), (724, 788)): plak(g, (917 if y0 < 600 else 912, y0, 929, y1), 26, 52, N); plak(g, (917 if y0 < 600 else 912, y0, 929, y1), T-14, T, N); zijraam(g, 924, 0, 26, y0, y1, 1, 4, 2); zijraam(g, 924, 52, T-14, y0, y1, 2, 4, 2)
    snij(g, (929, 512, 943, 517), T, N); plak(g, (931, 517, 941, 545), .4, T, N); g.samen(lambda: gewaadbeeld(g, 935, 468, 512, -14))


# ---- 6: het Rijksmuseum te Amsterdam (a) en twee stelsels van kleine kabinetten (b, c) ----
def fig_6a(g):
    T = 92; c = 192.6
    for s in (-1, 1): f = lambda P: Polygon([(c+s*x, y) for x, y in P]); q = f([(116, 1050), (54, 1046), (52, 1058), (62, 1058), (76, 1060), (92, 1067), (100, 1076), (100, 1210), (117.6, 1210), (117.6, 1054)]).difference(f([(103, 1050), (64, 1050), (64, 1054), (78, 1055.4), (90, 1060), (96, 1065), (103, 1064)])); snij(g, q, T, N)
    plak(g, (90, 1048, 295, 1212), T, T+6, WIT); wandlijst(g, 92, 293, 1079, 1088, T, 'r1.4+1 o2+1.4 r1-.4 r1.6+1 o2+1.6 r1+.6'); wandlijst(g, 92, 293, 1181, 1185, T, 'r1.4+1 o1.8+1 r.8+.4', NOTEN); plak(g, (92, 1185, 293, 1203), T-.8, T, NOTEN); snij(g, (75.6, 1203.6, 309, 1209.6), T, N, MORTEL)
    for s in (-1, 1):
        X = lambda x: c+s*x; snij(g, [(X(55), 1048), (X(130), 1052), (X(88), 1014)], T, LEI, MORTEL); balk_(g, (X(16.6), 905), (X(87), 1015), 1.4, 0, T, GLAS); [balk_(g, (X(16.6), 905), (X(87), 1015), 3, i*15, i*15+1.6, STAAL) for i in range(7)]
    snij(g, [(c, 881), (c+16.6, 904.6), (c, 938), (c-16.6, 904.6)], T, LEI, HOUT)
    p = cirkelboog(c, 1113, 82, 135, 45, 82.6, 5); plak(g, LineString(p).buffer(1.1, cap_style=2), 0, T, GLAS); [plak(g, LineString(p).buffer(1.6, cap_style=2), i*15, i*15+1.6, STAAL) for i in range(7)]
    for s in (-1, 1):
        X = lambda x: c+s*x; straal_licht(g, [((X(98), 1181), (X(57), 1053)), ((X(57), 1053), (X(0), 938)), ((X(98), 1181), (X(-57), 1053)), ((X(-57), 1053), (X(-88), 1014)), ((X(100), 1092), (X(-57), 1053))], -.8)
    straal_licht(g, [((c, 940), (c, 1203))], -.8)


def plat_118(g, W, z=20, glas=(), vloer=None, dl=(), hout=()):
    """Een plattegrond op de plaat: muren van `z` hoog met een donkere snijkant, vloer, ramen (kozijn en glas) en lage dorpels."""
    q = unary_union(delen(W)); g.vlak(q, z, 1, WIT, klein=1); g.vlak(q, z+.5, -z, BAK, klein=1)
    if vloer is not None: g.vlak(g.vorm(vloer), 2, 1, N)
    for v in glas:
        x0, y0, x1, y1 = v; ligt = x1-x0 > y1-y0; b = (y1-y0 if ligt else x1-x0); k = (lambda a, e: (x0, y0+b*a, x1, y0+b*e)) if ligt else (lambda a, e: (x0+b*a, y0, x0+b*e, y1)); g.vlak(k(0, 1), 7, 1, WIT); g.vlak(k(.38, .62), z-1, 1-7, GLAS); g.vlak(k(.25, .75), 8.6, -6, HOUT); g.vlak(k(.25, .75), z, 2-z, HOUT)


def fig_6b(g):
    m = massa(B_118, '6b', (84, 1212, 292, 1314), 2.2, 4, wis=[(104, 1233, 121, 1244), (174, 1233, 194, 1244), (208, 1233, 226, 1244), (242, 1233, 260, 1244)]); X = 291
    R = [(107.6, 1301, 123, 1310.4), (142, 1301, 156, 1310.4), (176, 1301, 190, 1310.4), (210, 1301, 224, 1310.4), (243, 1301, 257.4, 1310.4), (277, 1301, X, 1310.4), *[(a, 1235.4, e, 1242.4) for a, e in ((106, 119.4), (176, 192), (210, 224), (244, 258))]]
    plat_118(g, m.intersection(box(84, 1212, X, 1314)), 20, R, box(94, 1236, X, 1309).union(box(94, 1214, X, 1237)).difference(box(84, 1212, 94, 1236)))


def fig_6c(g):
    m = massa(B_118, '6c', (108, 1372, 272, 1456), 2.2, 4); c = (190.6, 1448); m = m.difference(unary_union([Point(*c).buffer(75, quad_segs=16).difference(Point(*c).buffer(58, quad_segs=16)).intersection(Polygon([c, *[(c[0]+90*math.cos(math.radians(a)), c[1]-90*math.sin(math.radians(a))) for a in (h-7.6, h, h+7.6)]])) for h in (22, 57, 90, 123, 158)]))
    plat_118(g, m, 20, (), Polygon([(c[0]-65, 1447), *cirkelboog(*c, 65, 180, 0, 65), (c[0]+65, 1447)]).buffer(0))
    for h in (22, 57, 90, 123, 158):
        for r0, r1, z0, z1, mat in ((62.6, 68, 0, 7, WIT), (64.6, 66, 7, 19, GLAS), (64, 66.8, 7, 8.6, HOUT), (64, 66.8, 18.4, 20, HOUT)): g.vlak(Polygon([*cirkelboog(*c, r1, h-7.8, h+7.8, r1, 3), *cirkelboog(*c, r0, h+7.8, h-7.8, r0, 3)]), z1, -z0 if z0 else 1, mat)


# ---- 7: de Rembrandtzaal van het Rijksmuseum: doorsnede (a) en plattegrond (b) ----
def fig_7a(g):
    T = 100; m = massa(B_118, '7a', (676, 1040, 922, 1256), 3.6).difference(unary_union([box(694, 1156, 899, 1252), box(728, 1040, 862, 1140)])); k = unary_union([q for q in delen(m) if q.area > 60]); ringen_(g, k.difference(box(692, 1100, 899, 1160)), T, BAK); snij(g, (672, 1250, 926, 1253), T+6, N, MORTEL)
    plak(g, (690, 1050, 903, 1251), T, T+6, WIT); plak(g, (683, 1175, 689.6, 1251), 22, T, WIT); [plak(g, (903, a, 911, e), d0, d1, BAK) for a, e, d0, d1 in ((1078, 1108, 24, 44), (1078, 1108, 80, T))]; zijraam(g, 907, 0, 24, 1080, 1108, 1, 2); zijraam(g, 907, 44, 80, 1080, 1108, 2, 2); snij(g, (895.6, 1066, 899, 1118), T, BAK)
    # het dak: noorderlicht op de steile kant, leien op de lange kant
    A, N_, E_ = (683, 1048.6), (859.6, 955.6), (912, 1048.6); balk_(g, A, (710, 1034.4), 2.4, 0, T, LEI); balk_(g, (710, 1034.4), (850, 960.6), 1.4, 0, T, GLAS); [balk_(g, (710, 1034.4), (850, 960.6), 3, i*14, i*14+1.6, STAAL) for i in range(8)]; balk_(g, (850, 960.6), N_, 2.4, 0, T, LEI); balk_(g, N_, E_, 2.6, 0, T, LEI); snij(g, (856.6, 957, 862.6, 963), T, HOUT, KOPS)
    for d in (4, 48, T-8): plak(g, (683, 1047, 912, 1050), d, d+4, HOUT); balk_(g, (689, 1048), (856, 961), 2.4, d, d+4, HOUT); balk_(g, (858, 962), (906, 1048), 2.4, d, d+4, HOUT)
    # galerij: zuilen, hoofdgestel, dragers en het glazen plafond
    for s, a, z in ((1, 690, 721), (-1, 902, 866.6)):
        w = (min(a, z-s*2), max(a, z+s*2)); e = z+s*7
        q = Polygon([(a, 1142), (e, 1142), (e, 1146), (z+s*4, 1149), (z+s*4, 1157), (e-s*2, 1157), (e-s*2, 1163), (a, 1163)]); snij(g, q, T, N, N); snij(g, '690,1245 727,1245 728,1251 684,1251' if s > 0 else '902,1245 863,1245 861,1251 902,1251', T, N, N)
        r = 44 if s > 0 else 42; B0 = [(z+s*2, 1109), (z-s*10, 1110), (z-s*20, 1115), (z-s*27, 1122), (a, 1131)]; snij(g, LineString(B0).buffer(1.6, cap_style=2), T, WIT, BAK); snij(g, box(min(a, a+s*14), 1125, max(a, a+s*14), 1129), T, WIT, HOUT)
        for d in (8, 50, 92): zuil_96(g, z, d, 1245, 1163, 3.6, 5, 8, MARMER, 'korinthisch', 0); g.samen(lambda d=d: gewaadbeeld(g, z, 1113, 1142, -d+3)); g.pilaster(min(a, a+s*3), max(a, a+s*3), 1245, 1163, -d+4, 'r3+1', 'r1+.6 r4+.6 r1+.6', 0, d+4, N)
        snij(g, box(min(z-6, z+6), 1107, max(z-6, z+6), 1113), T, HOUT, KOPS)
    plak(g, (724, 1111, 864, 1114), 0, 3, HOUT); plak(g, (724, 1111, 864, 1114), T-3, T, HOUT); [plak(g, (724, 1111, 864, 1113), d, d+2, HOUT) for d in range(16, 96, 14)]; c = 793.6
    for p, q in (((724, 1108), (c, 1101)), ((c, 1101), (864, 1108))): balk_(g, p, q, 1.2, 0, T, GLAS); [balk_(g, p, q, 2.2, i*14, i*14+1.4, STAAL) for i in range(8)]
    wandlijst(g, 690, 903, 1142, 1163, T, 'r3+1.6 o3+2 r3-1 r5+.4 o4+2.6 r3+1.4'); straal_licht(g, [((703, 1041), (722, 1108)), ((850, 962), (863.6, 1108))], -.8)


def fig_7b(g):
    m = massa(B_118, '7b', (730, 1276, 868, 1452), 2.2, 6, wis=[(826, 1281, 838, 1292), (826, 1434, 838, 1445)]); m = m.intersection(unary_union([box(730, 1276, 756, 1452), box(730, 1276, 868, 1293), box(730, 1433, 868, 1452), box(846, 1276, 868, 1340), box(844, 1300, 859, 1452), box(844, 1390, 868, 1452), box(757, 1322, 766, 1408), box(832, 1322, 842, 1408)]))
    plat_118(g, m, 20, [(827, 1285.6, 837, 1289.6), (827, 1438, 837, 1442), (852, 1351, 857, 1385)], (741, 1287, 856, 1440)); P = [((764, 1307), (834, 1307)), ((834, 1307), (834, 1421)), ((834, 1421), (764, 1421)), ((764, 1421), (764, 1307)), ((744, 1287), (764, 1307)), ((854, 1288), (834, 1307)), ((764, 1421), (744, 1440)), ((834, 1421), (854, 1440))]
    for (a, b), (c, d) in P: l = math.dist((a, b), (c, d)); n = round(l/5); [g.vlak(LineString([(a+(c-a)*(i+.1)/n, b+(d-b)*(i+.1)/n), (a+(c-a)*(i+.7)/n, b+(d-b)*(i+.7)/n)]).buffer(.5, cap_style=2), 2.6, -1.9, NOTEN, klein=.1) for i in range(n)]
    n = 24; [g.vlak((726+i*6.2, 1363, 730+i*6.2, 1364), 21.4, -20.6, KOPER, klein=.1) for i in range(n)]


# ---- 8: kunstzaal van Arti et Amicitiae te Amsterdam ----
def fig_8(g):
    T = 104; c = 494; ringen_(g, massa(B_118, '8', (358, 1300, 630, 1492), 6.4).intersection(box(358, 1300, 373, 1490).union(box(615, 1300, 630, 1490))), T, WIT); snij(g, (370, 1475, 618, 1479), T, HOUT, KOPS); [snij(g, (380+i*15.6, 1479, 385+i*15.6, 1486), T, HOUT, KOPS) for i in range(15)]; snij(g, (370, 1486, 618, 1488.4), T, WIT, MORTEL)
    k = [(424, 1224), (564, 1224), (612, 1308), (376, 1308)]; plak(g, Polygon([(372, 1310), (433, 1228), (556, 1228), (616, 1310), (616, 1478), (372, 1478)]), T, T+6, WIT, [poort(446, 542, 1479, 1364, 1347)]); g.lijst([(440, 1248.4), (409, 1299), (579.6, 1299), (548, 1248.4)], 'r1.4+1.6 o2.6+1 r1.4-.6', -T, 1, NOTEN, .5); g.lijst([(457, 1258), (433, 1291), (564, 1291), (532, 1258)], 'r1.4+1.4 o1.8-.8', -T, 1, NOTEN, .5)
    # kap: sporen met leien, glas in beide dakvlakken, en het vlakke plafond in het midden
    for s in (-1, 1):
        X = lambda x: c+s*x; balk_(g, (X(0), 1132), (X(72), 1224), 2.4, 0, T, LEI); balk_(g, (X(74), 1222), (X(122), 1300), 1.6, 0, T, GLAS); [balk_(g, (X(74), 1222), (X(122), 1300), 3, i*14.6, i*14.6+1.6, STAAL) for i in range(8)]
        for d in (3, 50, T-9): balk_(g, (X(0), 1139), (X(66), 1224), 4, d, d+6, HOUT); balk_(g, (X(66), 1228), (X(114), 1310), 3, d, d+6, HOUT); balk_(g, (X(62), 1236), (X(106), 1310), 3, d, d+6, HOUT); balk_(g, (X(32), 1186), (X(2), 1208), 2.6, d, d+6, HOUT); [balk_(g, (X(66+q*48), 1228+q*82), (X(62+q*44), 1236+q*74), 1.8, d, d+6, HOUT) for q in (.3, .6, .86)]
        snij(g, Polygon([(X(63), 1222), (X(72), 1222), (X(74), 1230), (X(65), 1230)]), T, HOUT, KOPS)
        a, e = sorted((X(88), X(122))); snij(g, (a, 1308, e, 1320), T, WIT, KOPS); snij(g, (min(X(122), X(133)), 1303, max(X(122), X(133)), 1313), T, N, N)
    for d in (3, 50, T-9): plak(g, (c-3, 1140, c+3, 1228), d, d+6, HOUT); plak(g, (430, 1227, 558, 1231), d, d+6, HOUT)
    plak(g, (432, 1231, 556, 1236), 0, T, WIT)
    for x in (463, c, 524): g.knop(x, 1233.4, 2.4, 't1+.8 r.8 k.6+.6', .4, NOTEN)
    for s in (-1, 1): q = Polygon([(c+s*62, 1236), (c+s*38, 1236), (c+s*44, 1240), (c+s*52, 1243), (c+s*56, 1250), (c+s*62, 1252)]); [plak(g, q, d, d+5, NOTEN) for d in (2, 50, T-7)]
    # betimmering van de achterwand: kroonlijst, stijlen, deuropening met gordijnen en zijpanelen
    wandlijst(g, 374, 614, 1309, 1320, T, 'r2+1.6 o3+2.4 r1.4+1 r1.6-1 o2+1.6 r1.4+1', NOTEN); plak(g, (374, 1320, 614, 1475), T-1.4, T, NOTEN, [poort(447, 541, 1475.4, 1364, 1348)])
    for x0, x1, y0, y1 in ((441, 489, 1321, 1332), (498, 545, 1321, 1332), (402, 428, 1321, 1332), (560, 586, 1321, 1332)): g.lijst(stadion(x0, y0, x1, y1, 3), 'r.8+1.4 o1.6-.6', -T+1.4, 1, HOUT, .5)
    for a, e in ((389, 429), (557, 600)):
        g.lijst([(a, 1452), (a, 1352), *cirkelboog(a+10, 1352, 10, 180, 90, 11), *cirkelboog(e-10, 1352, 10, 90, 0, 11), (e, 1452)], 'r2+2 o3+1.4 r2-1', -T+1.4, 0, HOUT, .5); a1, e1 = (400, 420) if a < 500 else (568, 596); g.lijst(stadion(a1-1, 1350, e1+1, 1446, 4), 'r1+1.4 o1.6-.6', -T+1.4, 1, HOUT, .5); g.lijst(stadion(a1+5, 1354, e1-5, 1361, 3), 'r.8+1 o1.2-.4', -T+1.4, 1, HOUT, .5); g.lijst(stadion(a1-4, 1462, e1+4, 1470, 2), 'r.8+1.2 o1.4-.5', -T+1.4, 1, HOUT, .5)
    for a, e in ((374, 446), (542, 614)): wandlijst(g, a, e, 1452, 1458, T, 'r1.4+2 o2.6+1.6 r2+.8', HOUT); wandlijst(g, a, e, 1471, 1476, T, 'r3+2.4 o1.6-1', HOUT)
    for x in (433.6, 554.6): plak(g, (x-3, 1320, x+3, 1475), T-5, T-1, HOUT); [plak(g, (x+q-.7, 1340, x+q+.7, 1452), T-6, T-5, NOTEN) for q in (-1.6, 1.6)]; plak(g, (x-4.4, 1331, x+4.4, 1336), T-7, T-1, HOUT); plak(g, (x-4.4, 1452, x+4.4, 1475), T-7, T-1, HOUT)
    wandlijst(g, 376, 612, 1333, 1337, T, 'r1.4+2 o1.6+1 r1+.6', HOUT); g.lijst([(441, 1475), (441, 1352), *cirkelboog(453, 1352, 12, 180, 90, 11), *cirkelboog(535, 1352, 12, 90, 0, 11), (547, 1352), (547, 1475)], 'r1.6+2 o2.6+1.4 r1.4-.8', -T+1.4, 0, HOUT, .5)
    plak(g, (440, 1340, 548, 1478), T+24, T+28, WIT); plak(g, (440, 1476, 548, 1479), T, T+28, HOUT)
    for s in (-1, 1): gordijn_118(g, c, s, T+5)
    for s in (-1, 1): q = [(c+s*122, 1320), (c+s*90, 1320), (c+s*94, 1326), (c+s*104, 1328), (c+s*110, 1336), (c+s*118, 1342), (c+s*122, 1352)]; [plak(g, Polygon(q).difference(Point(c+s*106, 1326).buffer(2.4)), d, d+5, NOTEN) for d in (2, 50, T-9)]; [plak(g, box(min(c+s*119, c+s*122), 1320, max(c+s*119, c+s*122), 1475), d-1, d+6, NOTEN) for d in (2, 50, T-9)]
    straal_licht(g, [((c-65, 1198), (c-106, 1448)), ((c+62, 1198), (c+118, 1448)), ((362, 1280), (c+110, 1434))], -.9)


def gordijn_118(g, c, s, d, mat=ROODMARMER):
    """Een opgenomen gordijn: plooien als ronde strengen die naar het koord lopen, met een lambrekijn en een kwast."""
    X = lambda x: c+s*x; f = lambda P, r0, r1: steel(g, vloei([(X(x), y) for x, y in P], 5), r0, r1, -d, 1.1, mat)
    for i in range(8): t = i/7; f([(47-t*34, 1352), (47-t*26, 1384), (46-t*14, 1412), (46-t*3, 1431)], 3.4, 1.7)
    for i in range(6): t = i/5; f([(46-t*6, 1434), (47-t*8, 1452), (48-t*13, 1474)], 1.6, 2.6)
    g.draai(X(43), 1436, 2.6, [(0, 0), (1.4, .8), (3, .8), (4.4, 0)], -d+3, mat=KOPER)
    for i in range(4): f([(47, 1353+i*2), (40, 1358+i*5.4), (30, 1360+i*6.6), (18, 1358+i*5.4), (8, 1353+i*2)], 2.2, 2.2)
    f([(8, 1353), (3, 1366), (1.6, 1378)], 2.6, 2); f([(1, 1378), (1.6, 1390), (3, 1399)], 1.8, 2.6)


@blad(B_118, 'Musea', (-24, 12), 1501)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3a, fig_3b, fig_4, fig_5, fig_6a, fig_6b, fig_6c, fig_7a, fig_7b, fig_8): f(g)
