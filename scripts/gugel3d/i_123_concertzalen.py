"""Gugel, plaat III.27: concertzalen. Zes concertgebouwen van boven gezien, op borsthoogte doorgesneden, met de treden van zaal en orkest."""
from shapely.prepared import prep
from i_59_verschillende_vloeren import *
from plan import *

B_123 = '157L'


# ---- Bouwstenen voor openbare gebouwen; ook gebruikt op de volgende platen van deel III ----
def sp(deel, m):
    """Een trapdeel, vak of veelhoek gespiegeld om de staande lijn x = m/2."""
    if hasattr(deel, 'exterior'): return Polygon([(m-x, y) for x, y in deel.exterior.coords])
    if isinstance(deel, list) and not isinstance(deel[0][0], (int, float)): return [sp(d, m) for d in deel]
    if deel[0] == 'recht': _, x0, y0, x1, y1, n, k = deel; return ('recht', m-x1, y0, m-x0, y1, n, {'<': '>', '>': '<'}.get(k, k))
    if deel[0] == 'vlak': return ('vlak', [[m-x, y] for x, y in deel[1]])
    if deel[0] == 'wentel': _, cx, cy, r0, r1, a0, a1, n = deel; return ('wentel', m-cx, cy, r0, sp(r1, m) if hasattr(r1, '__len__') else r1, 180-a0, 180-a1, n)
    if hasattr(deel[0], '__len__'): return [(m-x, y) for x, y in deel]
    return (m-deel[2], deel[1], m-deel[0], deel[3]) if len(deel) == 4 else (m-deel[0], *deel[1:])


def schuin_(p, q, breed, n):
    """Een rechte steek van n treden die schuin over de plaat loopt, van het midden van de voet p naar het midden van de kop q."""
    L = math.dist(p, q); u = ((q[0]-p[0])/L, (q[1]-p[1])/L); w = (-u[1]*breed/2, u[0]*breed/2); P = lambda t, s: (p[0]+u[0]*L*t+w[0]*s, p[1]+u[1]*L*t+w[1]*s); return [bordes(P(i/n, -1), P(i/n, 1), P((i+1)/n, 1), P((i+1)/n, -1)) for i in range(n)]


def rondom(vak, gat, volgorde, nx, ny):
    """Een trap om een open vak: `volgorde` noemt de armen (r rechts, o onder, l links, b boven) in klimrichting, met een bordes op elke hoek ertussen."""
    (a, b, c, d), (x0, y0, x1, y1) = vak, gat; klok = 'rolbr'.find(volgorde[:2]) >= 0; H = {'ro': (x1, y1, c, d), 'ol': (a, y1, x0, d), 'lb': (a, b, x0, y0), 'br': (x1, b, c, y0)}
    A = {'r': (x1, y0, c, y1, ny, 'v' if klok else '^'), 'l': (a, y0, x0, y1, ny, '^' if klok else 'v'), 'o': (x0, y1, x1, d, nx, '<' if klok else '>'), 'b': (x0, b, x1, y0, nx, '>' if klok else '<')}; uit = []
    for i, k in enumerate(volgorde):
        uit.append(recht(*A[k]))
        if i+1 < len(volgorde): h = H.get(k+volgorde[i+1]) or H[volgorde[i+1]+k]; uit.append(bordes(*h))
    return uit


def stadion(cx, cy, l, r0, r1, n, m, staand=0):
    """Een ovale spiltrap: twee halve ronden met rechte stukken van lengte l ertussen."""
    a = l/2
    if staand: return [recht(cx+r0, cy-a, cx+r1, cy+a, m, 'v'), wentel(cx, cy+a, r0, r1, 0, 180, n), recht(cx-r1, cy-a, cx-r0, cy+a, m, '^'), wentel(cx, cy-a, r0, r1, 180, 330, n)]
    return [recht(cx-a, cy+r0, cx+a, cy+r1, m, '<'), wentel(cx-a, cy, r0, r1, 90, 270, n), recht(cx-a, cy-r1, cx+a, cy-r0, m, '>'), wentel(cx+a, cy, r0, r1, -90, 60, n)]


def stoep3(buiten, binnen, n, z=3.):
    """Een stoep met treden aan alle vrije kanten: n in elkaar liggende vakken, voor in `extra`."""
    return [(tuple(a+(b-a)*i/n for a, b in zip(buiten, binnen)), 0, z*(i+1)/n, N) for i in range(n)]


def boog3(a, b, c, n=24):
    """De punten van de cirkelboog van a door b naar c."""
    (x1, y1), (x2, y2), (x3, y3) = a, b, c; d = 2*(x1*(y2-y3)+x2*(y3-y1)+x3*(y1-y2)); ux = ((x1*x1+y1*y1)*(y2-y3)+(x2*x2+y2*y2)*(y3-y1)+(x3*x3+y3*y3)*(y1-y2))/d; uy = ((x1*x1+y1*y1)*(x3-x2)+(x2*x2+y2*y2)*(x1-x3)+(x3*x3+y3*y3)*(x2-x1))/d
    t = [math.atan2(y-uy, x-ux) for x, y in (a, b, c)]; h = (t[2]-t[0]) % (2*math.pi); h = h if (t[1]-t[0]) % (2*math.pi) < h else h-2*math.pi; r = math.hypot(x1-ux, y1-uy); return [(ux+r*math.cos(t[0]+h*i/n), uy+r*math.sin(t[0]+h*i/n)) for i in range(n+1)]


def kamer(d, punt, vak):
    """De vloer van de ruimte om een punt, tussen de muren en de openingen van een gelezen plattegrond."""
    q = box(*vak).difference(unary_union([d['muur'], *(o[0].buffer(.02) for o in d['open'])])); return next(k for k in delen(q) if k.contains(Point(*punt)))


def zuiltjes(g, P, r, z0, z1, mat=N, n=8):
    """Ronde kolommen of palen op de punten P."""
    for x, y in P: zet_(g, Point(x, y).buffer(r, n), z0, z1, mat, .1)


def lijntjes(g, L, z, mat=31, dik=.9, z0=0.):
    """Lijnen in de vloer, zoals gewelfribben en balken die erboven liggen."""
    for l in L: zet_(g, LineString(l).buffer(dik/2, cap_style=2), z0, z+.35, mat, .05)


def stoelen(g, x0, y0, x1, y1, n, m, z, rug='o', mat=HOUT):
    """Een veld van n rijen van m stoelen met de rugleuning onder (o) of boven (b)."""
    dx, dy = (x1-x0)/m, (y1-y0)/n
    for j in range(n):
        for i in range(m):
            x, y = x0+i*dx, y0+j*dy; zet_(g, box(x+.5, y+.3*dy, x+dx-.5, y+.92*dy), z, z+2.6, mat, .1); k = (y+.78*dy, y+.92*dy) if rug == 'o' else (y+.3*dy, y+.44*dy); zet_(g, box(x+.5, k[0], x+dx-.5, k[1]), z+2.6, z+5, mat, .1)


def inktlijnen(g, naam, vlak, wis=(), grens=.5):
    """Het lijnwerk (plafondvakken, vloerlijsten) binnen een vlak van de plaat, als vlakken; wordt net als de muren bewaard in plannen/<blad>.json."""
    f = sys.modules['plan'].MAP_PLAN/f'{g.k}.json'; alle = json.loads(f.read_text(encoding='utf-8')) if f.exists() else {}; q = vlak_(vlak); W = [vlak_(v) for v in wis]; r = lambda k: [round(w, 1) for c in k.exterior.coords for w in c]; eis = hashlib.md5(json.dumps([1, r(q), [r(k) for k in W], grens]).encode()).hexdigest()[:10]
    if alle.get(naam, {}).get('eis') != eis:
        a, (x0, y0) = inkt(g.k, q.bounds, 3); R = []
        for c in find_contours(np.pad(a, 1), grens):
            if len(c) > 5: k = Polygon([(x0+(x-1+.5)/FP, y0+(y-1+.5)/FP) for y, x in c]).buffer(0); R += [k] if k.area > .5 else []
        L = Polygon()
        for k in sorted(R, key=lambda k: -k.area): L = L.symmetric_difference(k)
        L = L.simplify(.22).buffer(0).intersection(q.buffer(-.4)).difference(unary_union([*W, Polygon()])); alle[naam] = {'eis': eis, 'vak': [round(v, 1) for v in q.bounds], 'muur': [pl(d) for d in delen(L) if d.area > 1.5], 'open': [], 'trap': [], 'cel': []}
        f.write_text(json.dumps(alle, separators=(',', ':'))+'\n', encoding='utf-8', newline='\n')
    return unary_union([uit_pl(l) for l in alle[naam]['muur']])


def binnen_(O, W, hoven, uitgang=(), grens=.1):
    """Punten in de openingen die als buitenmuur tellen maar aan beide kanten een vertrek hebben: van geen van beide kanten zie je tussen de muren door naar buiten.
    `O` zijn de openingen, `W` de muren, `hoven` vlakken van of punten in open plaatsen; een opening aan een hof blijft een venster. Door een opening uit `uitgang` kijk je heen."""
    dicht_ = unary_union([W, *(q for q, _, _ in O if not any(q.buffer(1.5).contains(Point(*p)) for p in uitgang))]); x0, y0, x1, y1 = dicht_.bounds; R = math.hypot(x1-x0, y1-y0); uit = []; grof = prep(dicht_)
    for q, s, b in O:
        if not b: continue
        r = list(q.minimum_rotated_rectangle.exterior.coords); c = q.centroid; open_kant = kanten = 0
        for (ax, ay), (bx, by) in ((r[0], r[1]), (r[1], r[2])):
            l = math.hypot(bx-ax, by-ay) or 1; u, v = (bx-ax)/l, (by-ay)/l; m = math.hypot(r[2][0]-r[1][0], r[2][1]-r[1][1])/2 if (ax, ay) == r[0] else math.hypot(r[1][0]-r[0][0], r[1][1]-r[0][1])/2
            for k in (1, -1):
                p = next((p for e in (1.2, 3, 5, 8) for p in [(c.x-k*v*(m+e), c.y+k*u*(m+e))] if not grof.intersects(Point(p))), None)
                if not p: continue
                kanten += 1
                if any(h.buffer(5).contains(Point(p)) if h.area else not grof.intersects(LineString([p, h.coords[0]])) for h in hoven): open_kant = 1; continue
                a = math.degrees(math.atan2(p[1]-c.y, p[0]-c.x)); vrij = sum(not grof.intersects(LineString([p, (p[0]+R*math.cos(math.radians(a+t)), p[1]+R*math.sin(math.radians(a+t)))])) for t in range(-80, 81, 8)); open_kant |= vrij/21 > grens
        if kanten > 1 and not open_kant: p = q.representative_point(); uit.append((p.x, p.y))
    return uit


def gebouw(g, naam, vak, klim=(), h=20, vloer=3, wis=(), extra=(), uitgang=None, vul=0, omtrek=(), plaats=(), schacht=(), lijst=(), kaal=(), buiten=(), **kw):
    """Een plattegrond met `plan`, met de trappen in `klim`: een lijst delen, of (van, tot, delen) met de hoogte als deel van de verdieping. De inkt van de treden telt niet mee bij het lezen.
    Met `uitgang` (punten in de buitendeuren) worden alle andere openingen in de buitenmuren vensters, behalve die tussen twee vertrekken; `buiten` zijn vlakken in de open lucht die geen `plaats` zijn. Met `vul` krijgt alles binnen de muren een vloer, ook waar de omtrek
    gaten tot tweemaal die maat heeft, en alles binnen de vlakken `omtrek`; `plaats` zijn punten in of vlakken van een open binnenplaats (grijze vloer), `schacht` vlakken zonder vloer.
    `lijst` zijn vertrekken (vlak of (vlak, [vakken met letters])) waarvan het lijnwerk als banden in de vloer komt; in `kaal` telt geen enkele lijn mee."""
    ruim = box(vak[0]-9, vak[1]-9, vak[2]+9, vak[3]+9); K = []
    for t in klim: a, b, t = t if isinstance(t, tuple) and not isinstance(t[0], str) else (0, 1, t); K.append((a, b, [q for e in (t if isinstance(t, list) else [t]) for q in steek(e, ruim)]))
    lijst = [v if isinstance(v, tuple) and isinstance(v[1], list) else (v, []) for v in lijst]; wis = [*wis, *(vlak_(v).buffer(-.3, join_style=2) for v in (*kaal, *(l for l, _ in lijst))), *(q.buffer(-.3) for *_, Q in K for q in Q if q.buffer(-.3).area > .2)]
    if uitgang is not None:
        los = {k: v for k, v in kw.items() if k not in ('hof', 'deur', 'raam', 'kruis', 'bed', 'pot', 'fornuis', 'streep', 'vloeren', 'strepen', 'tegel', 'spil', 'grond', 'gat', 'huis', 'top')}; gat = kw.get('gat', 4.); huis = kw.get('huis', ())
        D_ = lees(g.k, naam, vak, trap=[], leeg=kw.get('tegel', ()), gat=min(gat, 3) if huis else gat, huis=huis, wis=wis, **los); O, W_ = D_['open'], D_['muur']; uitgang = [*uitgang, *binnen_(O, W_, [Point(*v) if isinstance(v, tuple) and len(v) == 2 else vlak_(v) for v in (*plaats, *schacht, *buiten)], uitgang)]; kw['raam'] = [*kw.get('raam', ()), *((c.x, c.y) for q, s, b in O if b and s == 'deur' and not any(q.buffer(1.5).contains(Point(*p)) for p in uitgang) for c in [q.representative_point()])]; kw['deur'] = [*kw.get('deur', ()), *uitgang]
    d = plan(g, naam, vak, h=h, vloer=vloer, wis=wis, extra=extra, **kw); W = d['muur']; H = h-1.5
    if vul:
        A = unary_union([W, *(q for q, _, _ in d['open'])]).buffer(.08); dicht_ = lambda r: W.buffer(r, join_style=2, mitre_limit=2).buffer(-r-.02, join_style=2, mitre_limit=2); vol = lambda q: unary_union([Polygon(k.exterior) for k in delen(q)])
        romp = omtrek_(A, min(kw.get('gat', 4.), 3) if kw.get('huis') else kw.get('gat', 4.)).union(unary_union([vlak_(v) for v in kw.get('huis', ())]+[Polygon()])); H_ = unary_union([vol(dicht_(vul)).buffer(-.6), unary_union([vlak_(v) for v in omtrek]+[Polygon()]).intersection(vol(dicht_(15)))]); leeg_ = unary_union([vlak_(v) for v in schacht]+[Polygon()])
        for k in delen(H_.difference(unary_union([romp, W, leeg_, *(q.buffer(.02) for q, _, _ in d['open'])])).buffer(-.05)):
            if k.area > 2: zet_(g, k, 0, vloer, kw.get('grond', 32))
        hoven = [vlak_(v) for v in plaats if len(v) > 2]; punten = [Point(*v) for v in plaats if len(v) == 2]
        for k in delen(H_.difference(dicht_(5))) if punten else ():
            if any(k.contains(c) for c in punten): hoven.append(k.buffer(1.5, join_style=2))
        for k in hoven: zet_(g, k.difference(W), 0, vloer+.35, HOF_)
    for i, (v, w) in enumerate(lijst): zet_(g, inktlijnen(g, f'{naam}-lijst{i+1}', v, w).difference(W), vloer, vloer+.35, 31)
    for a, b, Q in K:
        for i, q in enumerate(Q): zet_(g, q.difference(W), 0, vloer+H*(a+(b-a)*(i+1)/len(Q)), N)
    return d


# ---- De concertzalen ----
def fig_1a(g):
    vak = (70, 412, 680, 724)
    gebouw(g, '1a', vak, dun=3.2, wis=[[(90, 404), (320, 404), (320, 466), (236, 498), (90, 490)], [(556, 404), (690, 404), (690, 612), (664, 612), (556, 500)], (143, 673.5, 238, 690), (143, 698.5, 238, 724), (118, 716, 262, 732), (84, 632, 95, 660), (485, 645.5, 507, 662)],
        weg=[[(66, 512), (84, 504), (226, 494), (226, 506.8), (84, 516.8), (84, 678), (66, 678)]], bij=[[(74.5, 513.6), (226, 502.4), (226, 508.4), (84.3, 518.9), (84.3, 670.5), (79, 670.5)]],
        klim=[recht(105.5, 558, 148.5, 594.5, 15, '<'), [recht(100.5, 630.5, 119, 641.5, 8, '<'), recht(100.5, 652, 119, 662.5, 8, '>')], wentel(455, 444, 8, 17, 125, 350, 26), wentel(502, 650, 9, 23, 180, 360, 20), wentel(535, 624.5, 2.5, 12.5, 90, 270, 10), (0, .12, recht(538, 641.5, 553, 650, 4, 'v')), (0, .12, recht(604, 636, 619, 650, 4, '<')), (0, .12, schuin_((628, 632), (616.5, 620.5), 12, 4)), (0, .14, schuin_((477, 477), (466, 463), 12, 6)), (0, .14, schuin_((482, 455), (491, 468), 10, 6))],
        deuren=[(147, 663, 161, 672), (180, 663, 202, 672), (213, 663, 233, 672)], huis=[[(77, 517), (228, 506), (268, 489), (268, 667), (82, 667)]], extra=[((123, 672, 258, 720), 0, 1.2, 30), ((143, 672, 238, 676), 0, 2.2, N)])
    lijntjes(g, [l for a, b in ((143.5, 167), (169, 213), (215, 238)) for l in (((a, 690), (b, 676)), ((a, 676), (b, 690)), ((a, 698), ((a+b)/2, 719)), ((b, 698), ((a+b)/2, 719)))], 1.2)


def fig_1b(g):
    vak = (70, 74, 680, 480); Z = [(249, 223), (249, 235), (249, 258), (249, 270)]
    d = gebouw(g, '1b', vak, dun=3.2, wis=[(343, 158.5, 367, 172.5), (322, 342, 700, 500), [(560, 60), (690, 60), (690, 270), (560, 180)], (69, 484, 330, 500), *((x-4, y-4, x+4, y+4) for x, y in Z), (437, 180.5, 454, 308)],
        weg=[(66, 188, 82, 345)], bij=[[(74, 192), (82, 192), (83.6, 338.6), (77.5, 338.6)]], huis=[(109, 440, 309, 478), [(225, 168), (262, 153), (420, 153), (420, 180), (225, 182)]],
        klim=[(0, .5, [recht(103.5, 227.5, 145, 264.5, 16, '<'), bordes(84, 199, 103.5, 293)]), (.5, 1, recht(103.5, 201, 163, 221.5, 22, '>')), (.5, 1, recht(103.5, 270.5, 163, 292, 22, '>')), [recht(99.5, 300.5, 120, 313, 8, '<'), bordes(84, 300.5, 99.5, 332.5), recht(99.5, 321, 120, 332.5, 8, '>')],
              [recht(231, 181, 238, 191, 3, '>'), wentel(238, 167.5, 14, 23.5, 90, 0, 12)], wentel(238, 323, 14, 23.5, -90, 0, 14), wentel(457, 108, 9, 18, 110, 345, 27), wentel(503.5, 318, 9, 21.5, 180, 360, 20), wentel(535, 292, 2.5, 11, 90, 270, 10)],
        extra=[(boogmuur(489, 244, 33, 35.6, -92, -5), 0, 23, WIT), (boogmuur(489, 244, 33, 35.6, 5, 92), 0, 23, WIT), ((103.5, 223, 163, 226), 0, 23, WIT), ((103.5, 266, 163, 269), 0, 23, WIT),
               ([(74, 181), (196, 172.3), (196, 177), (79, 185.6), (79, 191), (74, 191)], 0, 6, WIT), ([(280, 147), (399, 101), (401, 106), (283, 152)], 0, 6, WIT)])
    zuiltjes(g, Z, 2.8, 0, 23.5); zaal = kamer(d, (340, 240), vak).intersection(unary_union([box(430, 178, 470.5, 310), Polygon([(470, 178), (489, 199), (489, 289), (470, 310)]), Point(489, 244).buffer(44.7, 24)]))
    for i in range(6): zet_(g, box(435.5+3*i, 178, 600, 310).intersection(zaal), 0, 3.8+.8*i, N if i < 5 else HOUT)


def fig_2(g):
    vak = (708, 100, 1010, 700); m = 1709; s = lambda *v: [*v, *(sp(q, m) for q in v)]; TR = [wentel(760, 245, .5, (754.5, 245, 768.5, 256.5), 160, 0, 6), recht(760, 229.5, 768.5, 245, 8, '^')]; HT = [recht(750, 526, 790, 537.5, 16, '>'), bordes(790, 526, 797.5, 552), recht(750, 540, 790, 552, 16, '<')]
    d = gebouw(g, '2', vak, dun=2.6, wijd=30, wis=[(786, 278, 922.5, 485), *s((751, 261.5, 771.5, 489)), (712, 216, 726, 264), (710, 516, 727, 563), (985.5, 215, 1008, 262), (829, 104, 882, 116), (778, 651.5, 806, 663), (897, 651.5, 925, 663), *s((790.5, 259.5, 802, 272)), *((x0, 497, x1, 519) for x0, x1 in ((764, 773), (931, 940)))],
        weg=[(773, 493.5, 799.6, 522), (904.4, 493.5, 931, 522)], bij=[(777.3, 131, 780, 167), (777.3, 188, 780, 201), (777.3, 222, 780, 229), (931.5, 124, 934, 141), (931.5, 156, 934, 172), (931.5, 187, 934, 224), (936, 159, 981, 161.4), *(q for m2 in (0, 1) for v in ((774, 493.5, 783.5, 522), (783, 500.3, 799.6, 502.7), (783, 512.6, 799.6, 515), (797.4, 493.5, 799.6, 502), (797.4, 513, 799.6, 522)) for q in [sp(v, 1704) if m2 else v])],
        huis=[(730, 128, 980, 256), (794, 122, 920, 160), (737, 256, 972, 524), (728, 524, 980, 646), (812, 646, 890, 695)],
        klim=[TR, sp(TR, m), HT, sp(HT, m-5), (0, .12, recht(728, 233, 742, 248.5, 6, '>')), (0, .12, sp(recht(728, 233, 742, 248.5, 6, '>'), m)), *(((0, .8, sp(q, m-3) if k else q)) for k in (0, 1) for q in (recht(740, 508, 748.5, 521, 6, 'v'), recht(750.5, 508, 763, 521, 6, 'v')))],
        extra=[*stoep3((984, 218, 1006, 259), (984, 229, 997, 248), 4), ((727, 229, 713, 250), 0, 3, N), *((box(713, a, 727.5, b), 0, z, N) for a, b, z in ((219, 222.3, 1), (222.3, 225.6, 2), (225.6, 229, 3), (229, 250, 3), (250, 253, 3), (253, 256, 2.2), (256, 259, 1.4), (259, 262, .7), (518, 521.6, .8), (521.6, 525.2, 1.6), (525.2, 529, 2.4), (529, 549, 3), (549, 552.6, 2.4), (552.6, 556.3, 1.6), (556.3, 560, .8))), ((710.5, 218, 713, 262), 0, 9, N), ((710.5, 517, 713, 561), 0, 9, N),
               ((809, 692.5, 892.5, 698), 0, 3, N), *((q, a, b, m_) for q in ((809.5, 693, 815.5, 697.5), (838.5, 693, 843.5, 697.5), (860.3, 693, 864.8, 697.5), (886, 693, 892, 697.5)) for a, b, m_ in ((0, 19.6, WIT), (19.6, 20, 12))), ((847, 109, 864, 117.5), 0, 3, N), ((831, 106, 880.5, 108.8), 0, 9, N), *((q, 0, .5*(i+1), N) for i in range(6) for q in ((831+2.7*i, 109, 847, 117.5), (864, 109, 880.5-2.7*i, 117.5))), *stoep3((780, 651, 806, 661), (787, 651, 801, 654), 3), *stoep3((898, 651, 924, 661), (903, 651, 917, 654), 3)])
    zaal = kamer(d, (855, 275), vak); niche = zaal.intersection(box(789, 157, 921, 272)); Y = 90
    for i, (a, b, c) in enumerate((((788, 257), (855, 266), (921, 257)), ((794, 226), (855, 211), (916, 226)), ((799, 202), (855, 193), (911, 202)), ((811, 181), (855, 177), (899, 181)), ((829, 169), (855, 162), (881, 169)))):
        zet_(g, Polygon([(780, a[1]), *boog3(a, b, c), (930, c[1]), (930, Y), (780, Y)]).intersection(niche), 0, (6, 7.5, 9, 10.5, 12)[i], HOUT)
    zet_(g, Polygon([(800, 239), (910, 239), (910, 224.5), *boog3((910, 224.5), (855, 211.6), (800, 224.5))]), 0, 6.8, HOUT)
    for k in (0, 1):
        q = lambda *v: vlak_(sp(v, m) if k else v)
        for i, (a, b) in enumerate(((766, 772.5), (760.5, 766), (755, 760.5))): zet_(g, q(a, 280, b, 489).intersection(zaal), 0, 5+2*i, HOUT)
        zet_(g, q(753, 262, 755, 489).intersection(zaal), 0, 13, HOUT); zet_(g, q(773, 280, 775.2, 489).difference(d['muur']), 0, 10, WIT)
        for i in range(6): zet_(g, q(760.5, 268, 778-2.8*i, 279.6).intersection(zaal), 0, 4+i, N)
        for i in range(4): zet_(g, q(792, 270-2.6*i, 801.5, 259.5).intersection(zaal), 0, 3.7+.7*i, N)
    for x in (788.5, 859.5): stoelen(g, x, 280, x+59, 482.5, 31, 13, 3)


def fig_3(g):
    vak = (52, 738, 542, 1164); m = 595; s = lambda *v: [*v, *(sp(q, m) for q in v)]; HT = [recht(87, 1072, 160, 1091.5, 24, '<'), bordes(71, 1072, 87, 1117.5), recht(87, 1097.5, 160, 1117.5, 24, '>')]; F = rondom((158, 880, 198, 915), (169, 891, 187, 903), 'brol', 6, 5); O = stadion(178, 1016, 14, 5, 13.5, 12, 5); Y = (774, 819, 857.5, 896, 935, 973, 1011, 1049, 1095); hof = [(177, 845), (177, 981), (417, 845), (417, 981)]
    d = gebouw(g, '3', vak, dun=3., wijd=30, wis=[*s((157.5, 815, 197.5, 873), (157.5, 966, 197.5, 997.5), (225, 780, 236, 1064)), (245.5, 752, 349.5, 1067), (258, 752, 337, 790), (169.5, 891.5, 186.5, 902.5), (166, 1008.5, 190, 1023.5), (395+13.5, 891.5, 425.5, 902.5), (405, 1008.5, 429, 1023.5)], huis=[(66, 749, 530, 1119), (221, 745, 373, 1157)], hof=hof,
        klim=[HT, sp(HT, m), F, sp(F, m), O, sp(O, m), stadion(363, 1137.5, 13, 2, 8, 8, 5, 1), rondom((158, 754, 197.5, 796.5), (170, 765, 186.5, 785), 'rolb', 6, 8)],
        ramen=[*((62.5, y-6, 70, y+6) for y in Y), *((525.5, y-6, 533.5, y+6) for y in Y), *((x-5, 742, x+5, 752) for x in (259, 282, 297, 313, 336))],
        bij=[(148, 1066, 162, 1072)], extra=[*((q, 0, 23, WIT) for q in s((92, 1092.8, 148, 1096.2))), *((LineString([(x-7, 1016), (x+7, 1016)]).buffer(a), 0, z, m2) for x in (178, 417) for a, z, m2 in ((4.8, 23, WIT), (2, 23.5, 12)))])
    zaal = kamer(d, (297, 900), vak); W = d['muur']
    zet_(g, box(245, 748, 350, 804.5).intersection(zaal), 0, 6, HOUT)
    for i in range(5): zet_(g, box(243, 1054+2.8*i, 352, 1069).intersection(zaal), 0, 4.2+1.2*i, HOUT)
    zet_(g, box(239, 771.5, 257, 774.8).difference(W), 0, 12, WIT); zet_(g, box(338, 771.5, 356, 774.8).difference(W), 0, 12, WIT)
    orgel(g, [(257.5, 752), (337.5, 752), (337.5, 775), (319, 775), (319, 782.5), (276, 782.5), (276, 775), (257.5, 775)], [((260, 773), (274, 773), 6), ((278.5, 780.5), (316.5, 780.5), 14), ((321, 773), (335, 773), 6)], 6)
    for k in (0, 1):
        q = lambda *v: vlak_(sp(v, m) if k else v).difference(W)
        for a, b in ((800, 921), (948, 1066)): zet_(g, q(224.3, a, 239, b), 0, 6.5, HOUT); zet_(g, q(239.5, a, 242.6, b), 0, 11.5, WIT)
        for y in (799, 818, 838, 857, 877, 896.5, 973, 993, 1012, 1031, 1051): zet_(g, q(224.3, y-1, 239.5, y+1), 6.5, 12, HOUT)
        for i in range(5): zet_(g, q(224.3, 922.5, 242-2.8*i, 947), 0, 3.7+.7*i, N)
        zuiltjes(g, [sp((241.5, y), m) if k else (241.5, y) for y in (1086, 1104)], 2.2, 0, 23.5)


def orgel(g, kast, rijen, z):
    """Een orgel: een houten kast met op de voorkant rijen tinnen pijpen (begin, eind, aantal), in het midden het hoogst."""
    zet_(g, Polygon(kast), z, z+11, HOUT); zet_(g, Polygon(kast).buffer(-3.5, join_style=2), z+11, z+17, HOUT)
    for (x0, y0), (x1, y1), n in rijen:
        for i in range(n): t = (i+.5)/n; zet_(g, Point(x0+(x1-x0)*t, y0+(y1-y0)*t).buffer(1.15, 6), z+11, z+17+5*math.sin(math.pi*t), STAAL, .1)


def fig_4(g):
    vak = (702, 742, 1024, 1162); T1 = [recht(885.3, 873, 898, 899, 11, '^'), bordes(885.3, 864, 916, 873), recht(901.5, 873, 916, 899, 11, 'v')]; T2 = [recht(885.3, 965, 898, 990, 11, 'v'), bordes(885.3, 990, 916, 995), recht(901.5, 965, 916, 990, 11, '^')]
    d = gebouw(g, '4', vak, dun=3.2, wijd=19, wis=[(974, 829.5, 1007.5, 915), (974, 949, 1000.5, 1030.5), (716.5, 755, 877.5, 870.5), (1018.2, 730, 1034, 1172)], hof=[(985, 870), (985, 990)], huis=[(711, 749, 881, 1153), (881, 760, 1012, 1131)],
        klim=[T1, T2, [recht(943, 934, 974, 945, 12, '>'), bordes(974, 920, 985, 945), recht(943, 920, 974, 931.5, 12, '<')]], bij=[(1008, 757, 1018, 1157), (1002, 912, 1010, 1157), (997, 1031, 1010, 1157), *(Polygon(q).buffer(1.3, join_style=2).difference(Polygon(q).buffer(-1.3, join_style=2)) for q in ([(988.5, 931.5), (988.5, 913), (994, 906), (1003, 906), (1003, 931.5)], [(988.5, 931.5), (988.5, 948), (995, 955), (1003, 955), (1003, 931.5)]))], deuren=[(986.8, 922, 990.2, 928.5), (986.8, 934.5, 990.2, 941)],
        ramen=[*((x-8, 745, x+8, 754.5) for x in (732, 757.5, 783, 809, 836, 862)), *((708, y-7, 716, y+7) for y in (779, 813, 848, 885, 926, 965, 1006, 1043, 1086, 1130)), *((x-6, 756, x+6, 763.5) for x in (901, 919, 937.5, 956, 975))], extra=[((885, 1134.5, 998, 1151), 0, 3, 30), ((885, 1150.8, 998, 1154), 0, 9, WIT)])
    M = 797; z = 4.5
    for i in range(7): y = 852.5-7.05*i; e = 860.5-7.2*i; zet_(g, Polygon([(743.5, e), (776, y), (2*M-776, y), (2*M-743.5, e), (2*M-743.5, 796), (743.5, 796)]), 0, z+1.7*i, HOUT)
    for i, (a, b) in enumerate(((783, 796.5), (768, 783), (755, 768))): zet_(g, box(716.7, a, 877.4, b), 0, 16.4+1.7*i, HOUT)
    zet_(g, Polygon([(777, 846), (817, 846), (814, 865), (806, 865), (806, 871), (788, 871), (788, 865), (780, 865)]), 0, 8.4, HOUT)
    for x0, x1 in ((736, 744.5), (2*M-744.5, 2*M-736)):
        for i in range(10): zet_(g, box(x0, 796.5, x1, 825-2.85*i), 0, 4.2+1.2*i, HOUT)
    for x0, x1 in ((718, 743.5), (2*M-743.5, 2*M-718)): zet_(g, box(x0, 832.3, x1, 835.3), 0, 11, WIT)
    for i in range(3): zet_(g, box(718+2.9*i, 797, 876-2.9*i, 1147-2.9*i).difference(box(719.1+2.9*i, 790, 874.9-2.9*i, 1145.9-2.9*i)).difference(d['muur']), 0, 3.4, 31, .1)
    for i in range(2): q = box(886.5+2.6*i, 1037+2.6*i, 995.5-2.6*i, 1127.5-2.6*i); zet_(g, q.difference(q.buffer(-1, join_style=2)), 0, 3.4, 31, .1)
    zuiltjes(g, [(x, y) for x, y in ((744, 834), (850, 834), (745, 796.5), (772, 796.5), (822, 796.5), (849, 796.5))], 2.3, 0, 23.5)


def fig_5(g):
    vak = (70, 1186, 440, 1504); zaal = unary_union([box(158, 1262, 345, 1427.5), Point(344, 1345).buffer(82.6, 24).intersection(box(344, 1200, 440, 1500))]); ring = lambda d: unary_union([box(171+d, 1276+d, 345, 1414-d), Point(344.5, 1345).buffer(69-d, 24).intersection(box(344.5, 1200, 440, 1500))])
    gebouw(g, '5', vak, dun=3.2, wijd=22, overal=1, weg=[zaal], huis=[(78, 1194, 430, 1496)],
        klim=[(0, .5, [recht(344, 1456, 397, 1471, 18, '>'), bordes(397, 1436, 411, 1491.5)]), (.5, 1, recht(338, 1436.5, 397, 1452, 20, '<')), (.5, 1, recht(338, 1476, 397, 1491.5, 20, '<')), [recht(149, 1458, 156, 1473, 6, '^'), wentel(159.5, 1457.5, 3, (149, 1445, 170, 1457.6), 180, 360, 10), recht(163, 1458, 170, 1473, 6, 'v')],
              wentel(307.5, 1237.5, 2.5, 15, 0, 270, 24), wentel(409, 1279, 5, 17.5, -95, 85, 18), wentel(407, 1409, 5, 19, -60, 150, 22), (0, .14, recht(402, 1243, 417.5, 1254, 4, 'v'))],
        extra=[((344, 1453, 396, 1455.4), 0, 23, WIT), ((344, 1472, 396, 1475), 0, 23, WIT), (ring(0).difference(ring(7)), 0, 10, WIT), (ring(-.6).difference(ring(1.4)), 0, 11, N), (ring(5.6).difference(ring(7.6)), 0, 11, N)], spil=[(307.5, 1237.5, 2.4)])


def fig_6(g):
    vak = (456, 1224, 1006, 1466); m = 2*1346; w = lambda v: (v[0], m-v[3], v[2], m-v[1]); X = (690, 755, 819, 882.5); K = [recht(590.3, 1262, 601, 1283, 10, '^'), bordes(590.3, 1250, 614, 1262), recht(603.5, 1262, 614, 1283, 10, 'v')]; R = [recht(921, 1266, 942, 1277, 9, '<'), bordes(909.5, 1249.5, 921, 1277), recht(921, 1249.5, 942, 1262, 9, '>')]
    om = lambda q: ('recht', q[1], m-q[4], q[3], m-q[2], q[5], {'^': 'v', 'v': '^'}.get(q[6], q[6])) if q[0] == 'recht' else ('vlak', [[x, m-y] for x, y in q[1]]); ST = [((707, 1239, 737, 1249), (713, 1245, 731, 1249)), ((759, 1229, 815, 1249), (769, 1239, 805, 1249)), ((836, 1239, 866, 1249), (842, 1245, 860, 1249))]
    d = gebouw(g, '6', vak, dun=2.8, wijd=24, wis=[(643, 1258, 852, 1434), *(v for a, _ in ST for v in ((a[0]-2, a[1]-2, a[2]+2, 1247), (a[0]-2, 1445, a[2]+2, m-a[1]+3))), (598, 1298, 641, 1394), (618.5, 1407, 640, 1437), (500, 1240, 573, 1248.5)],
        klim=[K, [om(q) for q in K], R, [om(q) for q in R]], huis=[(498, 1252, 588, 1438), (588, 1247, 668, 1444), (668, 1252, 907, 1440), (907, 1247, 989, 1446), (950, 1318, 999, 1378)],
        ramen=[*((x-5.5, 1248.6, x+5.5, 1257) for x in X), *((x-5.5, 1436, x+5.5, 1444) for x in X), (715.5, 1248.6, 730.5, 1257), (844, 1248.6, 858.5, 1257), (780, 1248.6, 794, 1257), (715.5, 1436, 730.5, 1444), (844, 1436, 858.5, 1444), (780, 1436, 794, 1444), (648, 1244, 663, 1257), (648, 1436, 663, 1447)],
        extra=[*(e for a, b in ST for e in stoep3(a, b, 4)), *(e for a, b in ST for e in stoep3(w(a), w(b), 4)), *((box(502+2.2*i, 1242, 572, 1249.5), 0, .3*(i+1), N) for i in range(10)), ((502, 1240.4, 572, 1242), 0, 8, N)])
    zaal = kamer(d, (750, 1346), vak); boven = [(641, 1288), (667, 1288), (696, 1288), (723, 1288), (752, 1288), (781, 1288), (810, 1288), (838, 1276), (865, 1276)]
    P = boven+[(x, m-y) for x, y in boven]+[(x, y) for x in (616.5, 641, 667.5) for y in (1317, 1372)]+[(616.5, 1346), (641, 1346)][:0]
    lijntjes(g, [boven, [(x, m-y) for x, y in boven], *([(x, 1290), (x, 1402)] for x in (616.5, 641)), [(667.5, 1256), (667.5, 1437)]], 3, 31, 1.6); zuiltjes(g, P, 1.7, 0, 23.5, STAAL)
    podium = zaal.intersection(box(854.3, 1250, 955, 1442)); zet_(g, podium, 0, 6.5, HOUT); zet_(g, box(845, 1337.5, 854.4, 1354.5).buffer(-2).buffer(2), 0, 6.5, HOUT)
    rechts = kamer(d, (880, 1346), vak).intersection(box(850, 1250, 955, 1442)); K = lambda r: Point(822, 1346).buffer(r, 32); r_ = [47+9.85*i for i in range(7)]
    for i, r in enumerate(r_): zet_(g, box(861, 1250, 960, 1442).difference(K(r)).intersection(rechts), 0, 8.2+1.7*i, HOUT)


@blad(B_123, 'Concertzalen', (-16, 42), 1557, 1)
def _(b, H):
    g = Gevel(b, H, B_123)
    for f in (fig_1a, fig_1b, fig_2, fig_3, fig_4, fig_5, fig_6): f(g)
