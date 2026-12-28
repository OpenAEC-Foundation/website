"""Gugel, plaat IV.1: balken- en sparrenprofielen. Gesneden koppen van balken en gevelsparren, elk als een massief stuk hout."""
from i_59_verschillende_vloeren import *
from smeed import MAP, bestand, foto, rol_
import numpy as np
from PIL import Image
from scipy import ndimage as nd

B_139 = '173L'


# --- Omtrekken uit de plaat ---------------------------------------------------------------
def strak(w, dicht=1, hoek=38, recht_=.55, glad_=.9, tol=.1):
    """Maak een nagetrokken lijn strak: scherpe hoeken blijven staan, vlakke stukken worden recht en de rest vloeiend."""
    q = np.array(w, float); q = np.vstack([q, q[:1]]) if dicht and np.hypot(*(q[0]-q[-1])) > .01 else q; s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; n = max(12, int(s[-1]/.2)); t = np.linspace(0, s[-1], n+1)
    p = np.c_[np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1])]; p = p[:-1] if dicht else p; N = len(p); d = s[-1]/n; k = max(3, int(round(1.5/d))); i = np.arange(N); a = lambda o: p[(i+o) % N] if dicht else p[np.clip(i+o, 0, N-1)]
    u, v = a(0)-a(-k), a(k)-a(0); h = np.abs(np.degrees(np.arctan2(u[:, 0]*v[:, 1]-u[:, 1]*v[:, 0], (u*v).sum(1)))); r = 2*k
    C = [j for j in range(N) if h[j] > hoek and h[j] >= max(h[(j+o) % N] if dicht else h[min(max(j+o, 0), N-1)] for o in range(-r//2-1, r//2+2))]; C = [j for m, j in enumerate(C) if not m or j-C[m-1] > k//2]
    if dicht and len(C) > 1 and C[0]+N-C[-1] <= k//2: C.pop()
    if not dicht: C = sorted({0, N-1, *C})
    elif len(C) < 2:
        g = nd.gaussian_filter1d(p, glad_/d, axis=0, mode='wrap'); return [tuple(e) for e in np.array(LineString(np.vstack([g, g[:1]])).simplify(tol).coords)[:-1]]
    stukken = []
    for m in range(len(C) if dicht else len(C)-1):
        b, e = C[m], C[(m+1) % len(C)]; e = e+N if e <= b else e; z = p[np.arange(b, e+1) % N]; L = np.hypot(*(z[-1]-z[0])); af = np.abs((z[-1]-z[0])[0]*(z-z[0])[:, 1]-(z[-1]-z[0])[1]*(z-z[0])[:, 0])/max(L, .1); c = min(len(z)//5, int(.9/d))
        if af.max() < recht_ and L > 1.4*0+.8:
            y = z[c:len(z)-c] if len(z)-2*c > 3 else z; o = y.mean(0); f = np.linalg.svd(y-o)[2][0]; f = f if f@(z[-1]-z[0]) > 0 else -f; stukken.append(('r', o, f, z))
        else:
            o = max(3, int(3*glad_/d)); o = min(o, len(z)-1); g = nd.gaussian_filter1d(np.vstack([2*z[0]-z[o:0:-1], z, 2*z[-1]-z[-2:-o-2:-1]]), glad_/d, axis=0)[o:o+len(z)]; stukken.append(('k', None, None, g))
    uit = []; M = len(stukken)
    for m in range(M):                                                 # twee rechte stukken snijden elkaar precies op de hoek
        a_, b_ = stukken[m-1], stukken[m]; pt = b_[3][0]
        if (dicht or m) and a_[0] == b_[0] == 'r':
            D = a_[2][0]*b_[2][1]-a_[2][1]*b_[2][0]
            if abs(D) > .2: w_ = b_[1]-a_[1]; x = a_[1]+a_[2]*((w_[0]*b_[2][1]-w_[1]*b_[2][0])/D); pt = x if np.hypot(*(x-pt)) < 2 else pt
        elif (dicht or m) and a_[0] != b_[0]:
            l = a_ if a_[0] == 'r' else b_; pt = l[1]+l[2]*((pt-l[1])@l[2])
        stukken[m] = (*b_[:3], np.vstack([pt, b_[3][1:]])); a_[3][-1] = pt if (dicht or m) else a_[3][-1]
    for s_, _, _, z in stukken: uit += [tuple(z[0])] if s_ == 'r' else [tuple(e) for e in list(LineString(z).simplify(tol).coords)[:-1]]
    return uit if dicht else [*uit, tuple(stukken[-1][3][-1])]


def bewaard(blad_, naam, eis, doe):
    """Wat een keer uit de foto is gehaald staat in smeedwerk/<blad>.json, zodat de bouw zonder foto kan."""
    alle = bestand(blad_); eis = json.dumps(eis)
    if alle.get(naam, {}).get('eis') != eis: alle[naam] = {'eis': eis, 'v': doe()}; MAP.mkdir(exist_ok=True); (MAP/f'{blad_}.json').write_text(json.dumps(alle, separators=(',', ':'))+'\n', encoding='utf-8', newline='\n')
    return alle[naam]['v']


def inkt(blad_, vak, dicht=(), niveau=.5, wit=()):
    """De inkt in een vak als masker van vier beeldpunten per millimeter; `dicht` zijn extra lijnen of vlakken die mee gelden als inkt, `wit` juist niet."""
    from PIL import ImageDraw
    a = nd.gaussian_filter(nd.zoom(foto(blad_, vak), 2, order=1), .8); m = a > niveau; P = lambda x, y: ((x-vak[0]+6)*4, (y-vak[1]+6)*4)
    for L, v in ((dicht, 1), (wit, 0)):
        if not L: continue
        im = Image.new('1', m.shape[::-1]); T = ImageDraw.Draw(im); [T.polygon([P(*q) for q in l[1]], fill=1) if l[0] == 'v' else T.line([P(*q) for q in l], fill=1, width=4) for l in L]; m = m | np.asarray(im) if v else m & ~np.asarray(im)
    return m


def contouren(m, vak, klein=4., glad_=2.):
    """De omtrekken van een masker, met gaten, in plaatmaten."""
    from skimage.measure import find_contours
    f = nd.gaussian_filter(np.pad(m.astype(np.float32), 8), glad_); P = [Polygon([((x-7.5)/4+vak[0]-6, (y-7.5)/4+vak[1]-6) for y, x in c]).buffer(0) for c in find_contours(f, .5) if len(c) > 8]; vol = Polygon()
    for p in sorted((p for p in P if p.area > klein), key=lambda p: -p.area): vol = vol.symmetric_difference(p)
    return [d for d in (vol.geoms if hasattr(vol, 'geoms') else [vol]) if d.area > klein]


def vlak_uit(v): return Polygon(list(zip(v[0][::2], v[0][1::2])), [list(zip(i[::2], i[1::2])) for i in v[1:]]).buffer(0)


def in_getallen(D): return [[[round(float(e), 2) for c in r for e in c] for r in d] for d in D]


def silhouet(blad_, naam, vak, dicht=(), wit=(), knip=None, dun=.9, in_=.55, klein=30, hoek=38, recht_=.55, glad_=.9, niveau=.5, sluit=.6):
    """Het silhouet van een getekend stuk: alles wat de lijnen van buiten afsluiten. `dicht` sluit de open einden, `dun` haalt uitstekende lijntjes weg en `in_` brengt de rand op het hart van de lijn; buiten `knip` = (x0, y0, x1, y1) wordt het stuk recht afgesneden."""
    def doe():
        m = inkt(blad_, vak, dicht, niveau, wit); h = np.zeros(m.shape, bool); x0, y0, x1, y1 = knip or vak; i = lambda v, w: max(0, int(round((v-w+6)*4))); h[i(y0, vak[1]):i(y1, vak[1])+1, i(x0, vak[0]):i(x1, vak[0])+1] = 1; m = nd.binary_closing(np.pad(m & h, 9), schijfje(int(round(sluit*4))))[9:-9, 9:-9]; lab, n = nd.label(~m); rand = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]))-{0}; s = ~np.isin(lab, list(rand)); r = int(round(dun*4)); s = nd.binary_opening(np.pad(s, 9), schijfje(r))[9:-9, 9:-9]; uit = []
        for d in sorted(contouren(s, vak, klein, 1.2), key=lambda d: -d.area):
            d = max(delen(d.buffer(-in_, join_style=2).intersection(box(*(knip or vak)))), key=lambda e: e.area); uit.append([strak(list(d.exterior.coords)[:-1], 1, hoek, recht_, glad_)])
        return in_getallen(uit)
    return [vlak_uit(v) for v in bewaard(blad_, naam, ['silhouet', list(vak), [list(d) for d in dicht], [list(d) for d in wit], knip, dun, in_, klein, hoek, recht_, glad_, niveau, sluit], doe)]


def schijfje(r): y, x = np.ogrid[-r:r+1, -r:r+1]; return x*x+y*y <= r*r+.4


def donker(blad_, naam, vak, dik=2.4, klein=8, niveau=.5, hoek=38, recht_=.4):
    """De dikke zwarte stroken (schuine kanten in de schaduw) in een vak: alle inkt van minstens `dik` mm."""
    def doe():
        m = nd.binary_opening(np.pad(inkt(blad_, vak, (), niveau), 9), schijfje(int(round(dik*2))))[9:-9, 9:-9]; return in_getallen([[strak(list(d.exterior.coords)[:-1], 1, hoek, recht_, .6)] for d in contouren(m, vak, klein, 1.)])
    return [vlak_uit(v) for v in bewaard(blad_, naam, ['donker', list(vak), dik, klein, niveau, hoek, recht_], doe)]


def groeven(blad_, naam, vak, binnen, dik=0, klein=.8, niveau=.5, wit=()):
    """De lijnen die binnen een vlak in het hout zijn gestoken; met `dik` tellen alleen lijnen van minstens zoveel mm mee, zodat de houtnerf wegvalt."""
    def doe():
        m = inkt(blad_, vak, (), niveau, wit); m = nd.binary_opening(np.pad(m, 9), schijfje(max(1, int(round(dik*2)))))[9:-9, 9:-9] if dik else m; r = []
        for d in contouren(m, vak, .3, 1.):
            for e in delen(d.intersection(binnen)):
                if e.area > klein: r.append([list(q.coords)[:-1] for q in (e.simplify(.09).exterior, *(h for h in e.simplify(.09).interiors if Polygon(h).area > .3))])
        return in_getallen(r)
    return [vlak_uit(v) for v in bewaard(blad_, naam, ['groeven', list(vak), [round(v, 1) for v in binnen.bounds], round(binnen.area), dik, klein, niveau, [list(d) for d in wit]], doe)]


# --- Timmerwerk ---------------------------------------------------------------------------
def boog_(a, b, s, n=0):
    """Een boog van a naar b, zonder b; `s` is de pijl als deel van de halve koorde, positief bolt hij naar rechts van de looprichting."""
    if abs(s) < .02: return [a]
    L = math.dist(a, b); h = 2*math.atan(abs(s)); R = L/2/math.sin(h) if abs(s) < 1 or h < math.pi else L/2; d = ((b[0]-a[0])/L, (b[1]-a[1])/L); r = (-d[1]*(1 if s > 0 else -1), d[0]*(1 if s > 0 else -1)); m = ((a[0]+b[0])/2-r[0]*(R-abs(s)*L/2), (a[1]+b[1])/2-r[1]*(R-abs(s)*L/2)); n = n or max(3, min(16, int(R*2*h/1.6)+2))
    return [(m[0]+R*(r[0]*math.cos(q)+d[0]*math.sin(q)), m[1]+R*(r[1]*math.cos(q)+d[1]*math.sin(q))) for i in range(n) for q in [-h+2*h*i/n]]


def trek_(*P):
    """Een lijn uit rechte stukken en bogen: (x, y) of (x, y, pijl), en een lijst punten voor een vloeiend stuk."""
    w = []; v = None
    for p in P:
        if isinstance(p, list): q = [*([v] if v else []), *p]; w += vloei(q, 4)[:-1]; v = p[-1]
        else: w += (boog_(v, p[:2], p[2]) if len(p) > 2 else [v]) if v else []; v = tuple(p[:2])
    return [*w, v]


def rechtgetrokken(Q, lijnen):
    """Trek de rand van een nagetrokken vlak recht waar hij (binnen 2 mm) langs een van de `lijnen` loopt; de lijn zelf wordt op de rand gepast."""
    for a, b in lijnen:
        c = list(Q.exterior.coords)[:-1]
        for ruim in (2.2, 1.1):
            L = math.dist(a, b); d = ((b[0]-a[0])/L, (b[1]-a[1])/L); T = lambda p: (p[0]-a[0])*d[0]+(p[1]-a[1])*d[1]; bij = lambda p: abs((p[0]-a[0])*d[1]-(p[1]-a[1])*d[0]) < ruim and -1.2 < T(p) < L+1.2; k = next((i for i, p in enumerate(c) if not bij(p)), None)
            if k is None: break
            c = c[k:]+c[:k]; loop = [[]]
            for i, p in enumerate(c): loop[-1].append(i) if bij(p) else loop.append([])
            r = max(loop, key=lambda r: abs(T(c[r[-1]])-T(c[r[0]])) if len(r) > 1 else 0)
            if len(r) < 2: break
            z = np.array([q for i in r[:-1] for n in [max(1, int(math.dist(c[i], c[i+1])))] for m in range(n+1) for q in [(c[i][0]+(c[i+1][0]-c[i][0])*m/n, c[i][1]+(c[i+1][1]-c[i][1])*m/n)]]); o = z.mean(0); e = np.linalg.svd(z-o)[2][0]; pr = lambda p: tuple(o+e*((np.array(p)-o)@e))
            u, v = pr(c[r[0]]), pr(c[r[-1]]); a, b = (u, v) if T(u) < T(v) else (v, u)
            if ruim < 2: q = Polygon([*c[:r[0]], u, v, *c[r[-1]+1:]]); Q = q if q.is_valid else Q
    return Q


def omloop(Q, p, q, lang=0):
    """Het stuk omtrek van p naar q (de kortste kant op, of met `lang` de andere), zo gericht dat een lijst erlangs naar binnen valt."""
    c = list(Q.exterior.coords)[:-1]; c = c[::-1] if Q.exterior.is_ccw else c; L = LineString([*c, c[0]]); T = L.length; a, b = sorted((L.project(Point(p)), L.project(Point(q)))); s = [0]
    for u, v in zip([*c, c[0]], [*c[1:], c[0], c[1]]): s.append(s[-1]+math.dist(u, v))
    if (b-a > T/2) != bool(lang): a, b = b, a+T
    P = [L.interpolate(a), *[Point(c[i % len(c)]) for r in (0, 1) for i in range(r*len(c), (r+1)*len(c)) if a+.05 < s[i % len(c)]+r*T < b-.05], L.interpolate(b % T)]; w = [(e.x, e.y) for e in P]
    for e in (0, 1):                                                   # begin en eind schuiven naar een hoek vlakbij
        h = min(c, key=lambda h: math.dist(h, w[-e])); w[-e] = h if math.dist(h, w[-e]) < .7 else w[-e]
    return [e for i, e in enumerate(w) if not i or math.dist(e, w[i-1]) > .02]


def facet(g, P, t=1., mat=N):
    """Een schuin vlakje door drie of meer punten (x, y, uitsprong), `t` dik naar achteren."""
    A = np.array([[1, x, y] for x, y, _ in P], float); a, bx, by = np.linalg.lstsq(A, np.array([u for *_, u in P], float), rcond=None)[0]; q = Polygon([(x, y) for x, y, _ in P]).buffer(0)
    if q.area < .05: return
    g.b.d.append({'g': [[mat, 0, 0, round(t, 2), [round(v, 2) for x, y in list(q.exterior.coords)[:-1] for v in (x, g.H-y)]]], 'm': [1, 0, 0, 0, round(-bx, 5), 1, round(by, 5), round(-(a+by*g.H), 3), 0, 0, 1, 0]})


def schuin(g, weg, leden_, uit, mat=N, zak=6., dicht=0):
    """Een lijst langs een lijn, op honderdsten: `leden_` = [(naar binnen, uitsprong), ...]."""
    d = [(u, -uit-v) for u, v in leden_]; r = zak-uit; d += [(d[-1][0], r), (d[0][0], r)]; g.zet(mat, 4, [round(v, 2) for x, y in weg for v in (x, g.H-y)], dicht, [round(v, 2) for e in d for v in e])


def ruim_(w, d):
    """Laat punten weg waar een schuine kant van `d` breed over zichzelf heen zou vallen, en korte haken aan de einden."""
    w = [tuple(c) for c in w]
    while len(w) > 2:
        R = [((b[1]-a[1])/L, -(b[0]-a[0])/L) for a, b in zip(w, w[1:]) for L in [math.dist(a, b) or 1e-9]]; q = []                  # naar binnen, in plaatmaten
        for i in range(len(w)): v, u = R[max(i-1, 0)], R[min(i, len(R)-1)]; k = max(1+v[0]*u[0]+v[1]*u[1], .15); q.append((w[i][0]+d*(v[0]+u[0])/k, w[i][1]+d*(v[1]+u[1])/k))
        slecht = [i for i in range(len(R)) if (q[i+1][0]-q[i][0])*(w[i+1][0]-w[i][0])+(q[i+1][1]-q[i][1])*(w[i+1][1]-w[i][1]) < 1e-3]
        if not slecht: break
        i = min(slecht, key=lambda i: math.dist(w[i], w[i+1])); j = i if i == 0 else i+1 if i == len(R)-1 else i if 1+R[i-1][0]*R[i][0]+R[i-1][1]*R[i][1] > 1+R[i][0]*R[i+1][0]+R[i][1]*R[i+1][1] else i+1; del w[j]
    return w


def biljoen(g, Q, van, tot, d, uit, h=None, mat=N, lang=0, stop=1):
    """Een schuine kant van `d` breed en `h` diep langs de omtrek van een stuk hout, met een schuin stopje aan beide einden (`stop` 1), alleen boven (2), alleen onder (3) of nergens (0); geeft de stroken terug die er lager liggen."""
    p = omloop(Q, van, tot, lang); w = [p[0]]; h = h or d; ring = LineString(Q.exterior.coords); uit_ = []
    for c in p[1:-1]:
        if math.dist(c, w[-1]) > .45 and math.dist(c, p[-1]) > .45: w.append(c)
    w = ruim_(LineString([*w, p[-1]]).simplify(.05).coords, d); schuin(g, w, [(0, -h), (d, 0)], uit, mat, h+.6)
    for a, b, z in ((w[0], w[1], w[-1]), (w[-1], w[-2], w[0])):
        if stop != 1 and not (stop == 2 and a[1] < z[1] or stop == 3 and a[1] > z[1]): continue
        L = math.dist(a, b); r = ((a[0]-b[0])/L, (a[1]-b[1])/L); e = (a[0]+r[0]*d*.9, a[1]+r[1]*d*.9); n = (-r[1], r[0]); n = n if Q.buffer(-.02).contains(Point(a[0]+n[0]*.6, a[1]+n[1]*.6)) else (r[1], -r[0])
        if ring.distance(Point(e)) < .25: i = (a[0]+n[0]*d, a[1]+n[1]*d); facet(g, [(*a, uit-h), (*i, uit), (*e, uit)], h+.5, mat); uit_.append(Polygon([a, i, e]))
    return unary_union([LineString(w).buffer(d, cap_style=2, join_style=2, mitre_limit=2.5).intersection(Q), *uit_]).buffer(0)


def kerf(g, a, b, top, uit, h, mat=N):
    """Een kerf in de rand: van de punt `top` op het vlak loopt een schuin driehoekje naar de rand tussen a en b, daar `h` diep."""
    facet(g, [(*a, uit-h), (*b, uit-h), (*top, uit)], h+.4, mat); return Polygon([a, b, top])


def houtstuk(g, velden, dik, uit, draad=0, mat=N):
    """Vlakken met elk hun eigen voor- en achterkant [(vlak, voor, achter)] als een enkel stuk hout, met de nerf onder `draad` graden (0 ligt, 90 staat)."""
    t = math.radians(draad); c, s = math.cos(t), math.sin(t); d = []; e = []
    for q, v, a in velden:
        for w in delen(rotate_(q.simplify(.02), c, s, g.H)): e += [(h, v, a) for h in (halveer(w, 36) if w.interiors else [w]) if h.area > .15]
    if len(e) == 1:                                                    # in tweeen, zodat de kern de nerf over het geheel legt; de naad valt weg
        w, v, a = e[0]; x0, y0, x1, y1 = w.bounds; m = round((x0+x1)/2+.13, 2); h = [q for b in (box(x0-1, y0-1, m, y1+1), box(m, y0-1, x1+1, y1+1)) for q in delen(w.intersection(b))]; e = [(q, v, a) for q in h]
    R = [[(round(x, 1), round(y, 2)) for x, y in list(w.exterior.coords)[:-1]] for w, _, _ in e]; P = {}
    for r in R:
        for x, y in r: P.setdefault(('x', x), set()).add(y); P.setdefault(('y', y), set()).add(x)
    for i, (r, (_, v, a)) in enumerate(zip(R, e)):
        k = []
        for p, q in zip(r, r[1:]+r[:1]):                               # elke naad krijgt aan beide kanten dezelfde punten
            k += [p] if not k or p != k[-1] else []
            if p[0] == q[0] and p != q: k += [(p[0], y) for y in sorted((y for y in P['x', p[0]] if min(p[1], q[1]) < y < max(p[1], q[1])), reverse=p[1] > q[1])]
            elif p[1] == q[1] and p != q: k += [(x, p[1]) for x in sorted((x for x in P['y', p[1]] if min(p[0], q[0]) < x < max(p[0], q[0])), reverse=p[0] > q[0])]
        k = k[:-1] if k[0] == k[-1] else k; n = 1e-4*(i % 40)           # een spoor dieper: zo blijven de stukken bij het inpakken los van elkaar en legt de kern er een nerf over
        if len(k) > 2: d.append([mat, 0, round(-v+n, 4), round(a+n, 4), [float(z) for p in k for z in p]])
    g.b.d.append({'g': d, 'm': [round(v, 6) for v in (c, 0, -s, 0, 0, 1, 0, 0, s, 0, c, 0)], 'n': 1})


def rotate_(q, c, s, H):
    """Van plaatmaten naar de maten van een stuk hout met zijn eigen looprichting."""
    f = lambda r: [(x*c+(H-y)*s, -x*s+(H-y)*c) for x, y in list(r.coords)[:-1]]
    return unary_union([Polygon(f(e.exterior), [f(i) for i in e.interiors]).buffer(0) for e in delen(q)])


def hout(g, Q, dik=36, bil=(), kerven=(), groef=(), gd=1.5, lager=(), gaten=(), draad=0, uit=None, mat=N, vrij=1):
    """Een massief stuk hout met zijaanzicht Q. `bil` = [(van, tot, breedte[, diepte[, stopjes]])] zijn schuine kanten, `kerven` = [(a, b, top, diepte)] inkepingen in de rand, `groef` gestoken lijnen
    van `gd` diep en `lager` = [(vlak, diepte)] teruggezette velden. Met `vrij` staat hetzelfde ook op de achterkant."""
    uit = dik/2 if uit is None else uit; Q = Q if hasattr(Q, 'geom_type') else Polygon(Q).buffer(0); L = []; i = len(g.b.d)
    for b in bil: v, w, d, h, stop = *b, *(None, 1)[len(b)-3:]; L.append((biljoen(g, Q, v, w, d, uit, h, mat, 0, stop), h or d))
    for a, b, top, h in kerven: L.append((kerf(g, a, b, top, uit, h, mat), h))
    if vrij: g.b.d.extend({'g': [w], 'm': [1, 0, 0, 0, 0, -1, 0, round(dik-2*uit, 2), 0, 0, 1, 0]} for w in los_kopie(g.b.d[i:]))
    G = unary_union([q.buffer(0) for q in groef]).intersection(Q) if len(groef) else Polygon(); L = [*[(g.vorm(q), h) for q, h in lager], *([(G, gd)] if not G.is_empty else []), *L]; rest = Q.difference(unary_union([g.vorm(q) for q in gaten])) if len(gaten) else Q; velden = []
    for q, h in L: q = q.intersection(rest).buffer(-.004).buffer(.004); velden.append((q, uit-h, dik-uit-(h if vrij else 0))); rest = rest.difference(q)
    houtstuk(g, [(rest, uit, dik-uit), *velden], dik, uit, draad, mat); return Q


def krul_139(x, y, r, kant=1, begin=90, slag=1.4, b=1.3, kern=.2):
    """Een gestoken krullijn met een oog, als vlak om uit het hout te halen."""
    return LineString(rol_(x, y, r, kant, begin, slag, kern)).buffer(b/2, quad_segs=3).union(Point(x, y).buffer(max(r*.16, b*.6)))


def kringlijn(x, y, r, b=1.3): return Point(x, y).buffer(r+b/2, quad_segs=12).difference(Point(x, y).buffer(r-b/2, quad_segs=12))


def veeg(P, b0, b1=0, oog=0):
    """Een gestoken haal die van `b0` naar `b1` breed loopt, met een rond `oog` aan het begin: de slierten en blaadjes naast een krul."""
    w = vloei(P, 5); n = len(w)-1; q = [Polygon([(a[0]-r*(b[1]-a[1])/L, a[1]+r*(b[0]-a[0])/L), (a[0]+r*(b[1]-a[1])/L, a[1]-r*(b[0]-a[0])/L), (b[0]+s*(b[1]-a[1])/L, b[1]-s*(b[0]-a[0])/L), (b[0]-s*(b[1]-a[1])/L, b[1]+s*(b[0]-a[0])/L)]).buffer(.05) for i, (a, b) in enumerate(zip(w, w[1:])) for L in [math.dist(a, b) or 1] for r, s in [((b0+(b1-b0)*i/n)/2, (b0+(b1-b0)*(i+1)/n)/2)]]
    return unary_union([*q, *([Point(P[0]).buffer(oog)] if oog else [])]).buffer(.3).buffer(-.3).simplify(.05)


def randlijn(Q, van, tot, d, b=1.1, lang=0):
    """Een gestoken lijn op `d` mm van de rand, evenwijdig aan het stuk omtrek van `van` naar `tot`."""
    w = LineString(omloop(Q, van, tot, lang)); e = w.offset_curve(-d, join_style=1); m = e if e.length and Q.buffer(-d*.5).contains(e.interpolate(.5, True)) else w.offset_curve(d, join_style=1); return unary_union([m.simplify(.08)]).buffer(b/2, cap_style=2, quad_segs=2)


def dek(g, a, b, lagen, breed=84, mat=N):
    """Dakbeschot of een deklijst in lagen op de sparren: a-b is de bovenlijn, `lagen` = [(van, tot, terug aan a, terug aan b[, breedte])] haaks op die lijn."""
    L = math.dist(a, b); d = ((b[0]-a[0])/L, (b[1]-a[1])/L); n = (-d[1], d[0]); n = n if n[1] > 0 else (-n[0], -n[1])
    for l in lagen:
        t0, t1, s0, s1 = l[:4]; B = l[4] if len(l) > 4 else breed; p = lambda s, t: (a[0]+d[0]*s+n[0]*t, a[1]+d[1]*s+n[1]*t)
        houtstuk(g, [(Polygon([p(s0, t0), p(L-s1, t0), p(L-s1, t1), p(s0, t1)]), B/2, B/2)], B, B/2, math.degrees(math.atan2(-d[1], d[0])), mat)


def muur_139(g, P, dik=84, laag=18.6, lang=70, y0=None, versprong=0):
    """Een doorgesneden stuk muur in losse stenen met voegen."""
    V = Polygon(P).buffer(0); x0, y_, x1, y1 = V.bounds; y = y0 if y0 is not None else y_; g.vlak(V.buffer(-.9, join_style=2), dik/2-1, dik/2-1, MORTEL); i = versprong
    while y < y1:
        x = x0-(lang/2 if i % 2 else 0)
        while x < x1:
            for q in delen(V.intersection(box(x, y, x+lang-1.8, y+laag-1.8))):
                if q.area > 6: g.vlak(q, dik/2, dik/2, BAK)
            x += lang
        y += laag; i += 1


# naam: (vak, vulling binnen de omtrek, waar het stuk hout is afgebroken)
KOPPEN = {
    '1': ((118, 186, 294, 252), ((124, 194.5), (284, 196.4), (280, 216), (262, 224), (256, 240), (124, 240)), (124, 0, 999, 9999)),
    '1a': ((114, 268, 294, 330), ((124, 275), (284, 276), (280, 290), (270, 296), (266, 301), (206, 316), (196, 310), (190, 318), (178, 314), (168, 320), (124, 320)), (124, 0, 999, 9999)),
    '1b': ((114, 346, 294, 414), ((126, 357), (280, 358), (280, 384), (270, 392), (250, 390), (242, 384), (230, 384), (206, 394), (180, 402), (166, 396), (154, 402), (126, 402)), (126, 0, 999, 9999)),
    '1c': ((112, 426, 294, 496), ((126, 438), (280, 438), (280, 466), (260, 468), (242, 484), (224, 480), (212, 484), (126, 486)), (126, 0, 999, 9999)),
    '1d': ((106, 505, 294, 576), ((120, 516), (280, 517), (280, 540), (270, 546), (262, 560), (252, 558), (248, 549), (236, 553), (238, 565), (120, 565)), (120, 0, 999, 9999)),
    '2': ((340, 188, 534, 254), ((358, 197), (525, 197.4), (522, 218), (510, 224), (414, 238), (412, 242), (358, 243)), (358, 0, 999, 9999)),
    '2a': ((340, 268, 534, 332), ((356, 276.3), (524, 276.3), (524, 306), (521, 306), (508, 304), (500, 300), (488, 304), (474, 314), (460, 312), (440, 316), (432, 321), (356, 321)), (356, 0, 999, 9999)),
    '2b': ((340, 348, 534, 416), ((358, 355.6), (523, 355.8), (520, 372), (504, 384), (505, 396), (499, 400), (492, 398), (484, 396), (474, 404), (358, 404)), (358, 0, 999, 9999)),
    '2c': ((338, 426, 534, 498), ((350, 434.2), (522.6, 434), (520, 456), (490, 462), (474, 474), (456, 476), (446, 468), (440, 476), (420, 484), (350, 487)), (350, 0, 999, 9999)),
    '2d': ((336, 505, 534, 577), ((350, 516), (520, 516), (520, 526), (514, 536), (518, 546), (508, 554), (496, 548), (488, 556), (440, 556), (426, 566), (350, 566)), (350, 0, 999, 9999)),
    '3a': ((630, 188, 738, 254), ((640.5, 197), (716, 197), (716, 243), (668, 243), (660, 234), (654, 242), (644, 236), (650, 226), (643, 222)), (0, 0, 716, 9999)),
    '3b': ((630, 268, 740, 332), ((640.5, 276.2), (720, 276.2), (720, 321), (668, 321), (662, 308), (652, 298), (643, 290)), (0, 0, 720, 9999)),
    '3c': ((630, 348, 728, 416), ((639.5, 356.8), (717, 356.4), (717, 404), (670, 404), (660, 398), (650, 406), (643, 399), (646, 390), (649, 384), (650, 370)), (0, 0, 717, 9999)),
    '3d': ((630, 424, 730, 498), ((661, 433.4), (712, 433.4), (712, 486), (674, 486), (674, 470), (664, 458), (652, 464), (652, 450), (643, 446)), (0, 0, 712, 9999)),
    '3e': ((630, 504, 728, 577), ((654, 516), (712, 516), (712, 568.6), (682, 568.6), (675, 558), (676, 562), (666, 567), (659, 562), (660, 554), (667, 548), (668, 540), (650, 536), (643, 522)), (0, 0, 712, 9999)),
    '3f': ((750, 188, 852, 254), ((760.6, 196.6), (836, 196), (836, 243), (806, 243), (800, 235), (784, 235), (780, 220), (764, 208)), (0, 0, 836, 9999)),
    '3g': ((750, 268, 864, 332), ((759.6, 275.8), (838, 275.4), (838, 321), (782, 321), (774, 314), (764, 320), (770, 304), (770, 294), (763, 286)), (0, 0, 838, 9999)),
    '3h': ((750, 348, 852, 414), ((763, 360), (836, 360), (836, 404), (770, 398), (764, 402), (766, 386), (766, 372)), (0, 0, 836, 9999)),
    '3l': ((750, 424, 850, 498), ((758.6, 432.8), (834, 432.6), (834, 486), (804, 486), (790, 474), (778, 474), (776, 466), (780, 450), (762, 444)), (0, 0, 834, 9999)),
    '3m': ((750, 503, 848, 576), ((762, 515), (832, 515), (832, 565), (798, 565), (796, 550), (770, 538), (770, 526), (762, 516)), (0, 0, 832, 9999)),
    '3o': ((872, 184, 1032, 254), ((883, 194.8), (1008, 193.4), (1008, 244.4), (921, 245.4), (1008, 241), (924, 242), (912, 240), (910, 224), (886, 206)), (0, 0, 1008, 9999)),
    '3p': ((870, 264, 1030, 334), ((910, 274.4), (1008, 273.4), (1008, 323.4), (918, 323.8), (1008, 320), (922, 320), (914, 315), (908, 320), (903, 316), (908, 308), (904, 299), (888, 297), (884, 289)), (0, 0, 1008, 9999)),
    '3r': ((870, 346, 1030, 414), ((898.6, 357), (1008, 355.8), (1008, 402), (928, 402), (920, 398), (922, 386), (898, 384), (890, 374), (884, 367)), (0, 0, 1008, 9999)),
    '3s': ((870, 422, 1030, 500), ((880, 432), (1008, 430.8), (1008, 488.4), (926, 489), (1008, 486), (894, 486), (896, 458), (888, 442)), (0, 0, 1008, 9999)),
    '3t': ((870, 502, 1026, 577), ((878.6, 510.8), (1006, 510), (1006, 567.6), (932.4, 568), (1006, 564), (928, 565), (924, 561), (925, 548), (916, 542), (904, 544), (892, 541), (887, 528), (881, 522)), (0, 0, 1006, 9999)),
    '4': ((136, 636, 388, 762), ((146, 730.4), (366, 646.6), (366, 690), (262, 728), (262, 716), (244, 720), (240, 730), (160, 746), (147, 740)), (0, 0, 366, 9999)),
    '5': ((440, 626, 716, 762), ((450.4, 730), (664, 649.6), (664, 698), (632, 712), (574, 712), (560, 726), (484, 732), (476, 746), (458, 738)), (0, 0, 664, 9999)),
    '6': ((778, 636, 1010, 762), ((784.6, 730.4), (1008, 646), (1005, 690), (904, 726), (880, 728), (866, 738), (806, 740)), (0, 0, 1005, 9999)),
    '7': ((136, 774, 398, 912), ((145, 876.6), (380, 787), (380, 834), (290, 868), (234, 876), (176, 896), (164, 898), (152, 888)), (0, 0, 380, 9999)),
    '8': ((440, 774, 712, 912), ((449, 878.4), (702, 782.4), (702, 830), (610, 864), (548, 876), (520, 894), (458, 898)), (0, 0, 702, 9999)),
    '10': ((134, 934, 376, 1056), ((142, 1026.4), (364, 941.2), (364, 988), (308, 1006), (266, 1006), (256, 1020), (156, 1040)), (0, 0, 364, 9999)),
    '11': ((440, 924, 712, 1054), ((447, 1027.4), (700, 931.4), (700, 978), (566, 1026), (546, 1022), (530, 1036), (474, 1036), (468, 1045), (460, 1045)), (0, 0, 700, 9999)),
    '13': ((132, 1084, 374, 1206), ((139.4, 1175.6), (364, 1091), (364, 1138), (320, 1154), (300, 1154), (284, 1166), (258, 1164), (244, 1178), (172, 1182), (164, 1196)), (0, 0, 364, 9999)),
    '14': ((440, 1078, 712, 1210), ((447, 1178), (702, 1081), (702, 1124), (668, 1134), (594, 1164), (580, 1160), (570, 1174), (498, 1178), (484, 1196), (462, 1196)), (0, 0, 702, 9999)),
}


RECHT = {'4': [((146.6, 730.6), (146.6, 741)), ((262, 731.6), (366, 691.8))], '1': [((124, 243.6), (257, 243.6))], '1a': [((124, 324.5), (166, 324.5))], '1b': [((126, 407), (156, 407))], '1c': [((126, 489.6), (214, 489.6))], '1d': [((120, 569), (240, 569))], '2': [((358, 246.6), (412, 246.6))], '2a': [((356, 324.6), (430, 324.6))],
    '2b': [((358, 407.6), (476, 407.6))], '2c': [((350, 490.4), (424, 490.4))], '2d': [((350, 570), (428, 570)), ((442, 558.6), (489, 558.6))], '3a': [((668, 246), (716, 246))], '3b': [((668, 324.8), (720, 324.8))], '3c': [((668, 407), (717, 407))], '3d': [((674, 489.4), (712, 489.4))],
    '3f': [((806, 246), (836, 246)), ((779, 238.4), (797, 238.4))], '3g': [((779, 325), (838, 325))], '3h': [((798, 406.6), (836, 406.6))], '3l': [((803, 489.4), (834, 489.4))], '3m': [((797, 568.4), (832, 568.4))], '3o': [((922, 245.4), (1008, 244.4))], '3p': [((918, 323.8), (1008, 323.2))],
    '3r': [((925, 406), (1008, 405.4))], '3s': [((926, 489), (1008, 488.4))], '3t': [((933, 568), (1006, 567.6))], '5': [((598, 724.6), (664, 699.6)), ((476, 749), (466, 752))], '6': [((962, 715), (1005, 698.6)), ((892, 741), (905, 736))], '7': [((290, 870.8), (380, 836.4))],
    '8': [((608, 865.6), (702, 831.4))], '10': [((308, 1011), (364, 989.4))], '11': [((566, 1031), (700, 979.8))], '13': [((322, 1157.6), (364, 1141.6))], '14': [((668, 1138), (702, 1125))]}
ERBIJ = {'2b': [Point(497.6, 395.2).buffer(8.8, quad_segs=10)], '3c': [Point(649.8, 398.4).buffer(9.8, quad_segs=12), Polygon([(650, 376), (648.6, 383), (644, 389.4), (641, 394.6), (650, 400), (654, 386)])], '3t': [Polygon([(925, 560), *cirkelboog(927.6, 562.4, 3.8, 200, 300, stap=20), (932, 568), (936, 560)])]}


@lru_cache(maxsize=None)
def kop_(n):
    """De omtrek van een balk- of sparkop, uit de foto getrokken en daarna strak gemaakt."""
    v, vul, k = KOPPEN[n]; x = k[0] or k[2]; Y = [y for a, y in vul if abs(a-x) < 1] or [0]; rand = [((x, min(Y)-5.4), (x, max(Y)+5.4))] if x else []; Q = max(silhouet(B_139, 'kop '+n, v, [('v', vul), *rand], (), k), key=lambda q: q.area)
    if n in ERBIJ: Q = max(delen(unary_union([Q, *ERBIJ[n]]).buffer(.2).buffer(-.2)), key=lambda q: q.area)
    (a, c), (b, d) = vul[:2]; op = lambda x: Q.intersection(LineString([(x, 0), (x, 9999)])).bounds[1]; u, v = op(a+(b-a)*.12), op(b-(b-a)*.12); h = (v-u)/.76*.14; return rechtgetrokken(Q, [((a-.6, u-h), (b+3, v+h+3*(v-u)/(b-a)/.76)), *RECHT.get(n, [])])


def tand_(n, cx, b, h, d=5, hoek=0):
    """Een driehoekige kerf in de onderkant van kop `n`, die onder `hoek` graden oploopt."""
    c, s = math.cos(math.radians(hoek)), math.sin(math.radians(hoek)); y = kop_(n).intersection(LineString([(cx, 0), (cx, 9999)])).bounds[3]; return ((cx-c*b/2, y+s*b/2), (cx+c*b/2, y-s*b/2), (cx-s*h, y-c*h), d)


def balkkop(g, n, bil=(), kerven=(), groef=(), lager=(), draad=0): return hout(g, kop_(n), 36, bil, kerven, groef, 1.5, lager, draad=draad)


SPAR = 20.8


# --- Fig. 1 tot en met 3: balkkoppen --------------------------------------------------------
@van(HOUT)
def fig_1(g): balkkop(g, '1', [((166, 244), (284, 203), 5)])


@van(HOUT)
def fig_1a(g): balkkop(g, '1a', [((199, 309), (284, 277), 4.5)])


def rad_(g, x, y, r, uit, n=4, diep=4):
    """Een verdiept rond veld met een opstaande rand en een bloem van `n` spitse bladen met een nerf."""
    g.lijst(cirkelboog(x, y, r, 0, 360, stap=12)[:-1], [(0, 0), (.6, 1.4), (1.8, 1.4), (2.6, 0)], uit, 1, HOUT, 5)
    def blad(k):
        for i in range(n):
            for h, l, b, u in ((45, .92, .34, 5.2), (0, .8, .3, 3.4)): a = math.radians(360*i/n+h); e = (math.cos(a), math.sin(a)); f = lambda p, q: (x+r*(e[0]*p-e[1]*q), y+r*(e[1]*p+e[0]*q)); k.vorm(Polygon([f(.08, 0), f(.45, b), f(l, 0), f(.45, -b)]), u, r*.24, 1); k.groef([f(.1, 0), f(l, 0)], 1.4, 1)
        k.bol(x, y, r*.17, r*.17, 5.6, 0, 2)
    boetseer(g, (x-r, y-r, x+r, y+r), blad, uit-diep-.5)


def boetseer(g, vak, doe, uit, cel=.6, mat=HOUT):
    """Snijwerk als hoogteveld op een vlak dat `uit` voor de muur ligt."""
    k = Klei(vak, cel); doe(k); k.klaar(g, uit, mat)


@van(HOUT)
def fig_1b(g): balkkop(g, '1b', lager=[(Point(267, 378.8).buffer(14.2, quad_segs=12), 4)]); tweezijdig(g, 0, lambda: rad_(g, 267, 378.8, 14, 18))


@van(HOUT)
def fig_1c(g): balkkop(g, '1c', kerven=[tand_('1c', c, 11.4, 6.6) for c in (134, 147, 161, 174, 188)], groef=[krul_139(231.6, 474, 11.4, -1, 200, 1.2)])


@van(HOUT)
def fig_1d(g): balkkop(g, '1d', [((153, 569), (199, 569), 6)], [tand_('1d', 133, 13, 7), tand_('1d', 219, 13, 7)])


@van(HOUT)
def fig_2(g): balkkop(g, '2', [((412, 246), (525, 205), 5)])


@van(HOUT)
def fig_2a(g): balkkop(g, '2a', [((377, 324.6), (416, 324.6), 5.4), ((478, 317), (507, 305), 2.8)], groef=[kringlijn(467, 307, 7.2, 2), kringlijn(449, 312, 3.6, 1.2), krul_139(434, 313.4, 5, -1, 40, 1.1), veeg([(438, 319.6), (443, 315), (446, 310)], 1.2, 1.2), krul_139(512.4, 283.4, 3.4, 1, 90, 1.1), LineString([(520.6, 280), (520.6, 304.6), (511, 304.6)]).buffer(.7, cap_style=2, join_style=2)])


@van(HOUT)
def fig_2b(g): balkkop(g, '2b', [((389, 407.6), (452, 407.6), 5.4)])


@van(HOUT)
def fig_2c(g): balkkop(g, '2c', [((448, 471), (508, 467), 4.6)])


def boogkant(g, x, y, r, d, h, a0, a1):
    """Een schuine kant langs een cirkelboog, aan voor- en achterkant van een balk van 36 breed."""
    tweezijdig(g, 0, lambda: schuin(g, cirkelboog(x, y, r, a0, a1, stap=5), [(-d, -h), (0, 0)], 18, HOUT, h+1))


def ring_(x, y, r0, r1, a0=0, a1=90): return Polygon([*cirkelboog(x, y, r1, a0, a1, stap=5), *cirkelboog(x, y, r0, a1, a0, stap=5)])


@van(HOUT)
def fig_2d(g):
    oog = Point(510.6, 546).buffer(11.4, quad_segs=10); vak = Polygon([(524, 559), *cirkelboog(524, 559, 29, 90, 180, stap=5), (495, 575), (540, 575), (540, 530)])
    balkkop(g, '2d', [((428, 569), (489, 558.6), 4.4)], lager=[(kringlijn(510.6, 546, 5, 1.3), 4.4), (oog, 2.8), (vak, 6.4), (ring_(524, 559, 29, 33.6, 90, 180), 5)]); boogkant(g, 524, 559, 33.6, 4.6, 5, 180, 90)


@van(HOUT)
def fig_3a(g): balkkop(g, '3a', [((681, 246), (715.6, 246), 5)])


@van(HOUT)
def fig_3b(g): balkkop(g, '3b', [((680, 324.8), (719.6, 324.8), 5)])


@van(HOUT)
def fig_3c(g): balkkop(g, '3c', kerven=[tand_('3c', c, 10, 7.4) for c in (686, 697.6, 709.4)], groef=[krul_139(650.8, 398, 8, 1, 60, 1.25)])


@van(HOUT)
def fig_3d(g): balkkop(g, '3d')


@van(HOUT)
def fig_3e(g): balkkop(g, '3e')


@van(HOUT)
def fig_3f(g): balkkop(g, '3f', [((761.4, 211.6), (835.6, 246), 4.8)])


@van(HOUT)
def fig_3g(g): balkkop(g, '3g', [((810, 325), (837.6, 325), 5.6)], [tand_('3g', 784.6, 8.4, 5.6), tand_('3g', 794.4, 8.4, 5.6)])


def kwart(g, n, x, y, r, d, bil=()):
    """Een balkkop met een kwart cirkel waarin een gelobd blad ligt: een schuine kant langs de boog en daarbinnen het blad, met diepere gaten."""
    vak = Polygon([(x, y+9), (x-60, y+9), (x-60, y-r+d), *cirkelboog(x, y, r-d, 90, 0, stap=5), (x+r-d, y+9)]); D = groeven(B_139, 'maas '+n, KOPPEN[n][0], vak.buffer(-.3).intersection(kop_(n).buffer(-1.5)), 1.2, 5)
    balkkop(g, n, bil, lager=[*[(q, 13) for q in D], (vak, 5), (ring_(x, y, r-d, r), d)]); boogkant(g, x, y, r, d, d, 90, 0)


@van(HOUT)
def fig_3h(g): kwart(g, '3h', 757, 407, 41.4, 4.6)


@van(HOUT)
def fig_3l(g): balkkop(g, '3l')


@van(HOUT)
def fig_3m(g): balkkop(g, '3m', groef=[krul_139(775.8, 532.8, 8.8, 1, 150, 1.25)])


@van(HOUT)
def fig_3o(g): balkkop(g, '3o')


@van(HOUT)
def fig_3p(g): balkkop(g, '3p')


@van(HOUT)
def fig_3r(g): balkkop(g, '3r')


@van(HOUT)
def fig_3s(g): kwart(g, '3s', 888, 489, 42, 6, [((933, 488.8), (1007.6, 488.4), 6)])


@van(HOUT)
def fig_3t(g): balkkop(g, '3t')


# --- Fig. 4 tot en met 15: gevelsparren -----------------------------------------------------
def spar(g, n, bil=(), kerven=(), groef=(), draad=SPAR): balkkop(g, n, bil, kerven, groef, draad=draad)


@van(HOUT)
def fig_4(g): spar(g, '4', [((296, 718.6), (328, 706.4), 6)], [tand_('4', 285, 8, 5, 5, SPAR), tand_('4', 341, 8, 5, 5, SPAR)])


@van(HOUT)
def fig_5(g):
    Q = max(delen(kop_('5').buffer(.01).union(Polygon([(663, 650), (709, 632.6), (709, 682.6), (663, 700)]))), key=lambda q: q.area).simplify(.02); hout(g, Q, 36, [((477, 747), (571, 718), 4.5), ((618, 717), (655, 703), 5)], draad=SPAR)
    g.vlak([(664.4, 700), (705, 684.7), (705, 731), (664.4, 731)], 48, 48)


@van(HOUT)
def fig_6(g):
    Q = kop_('6'); spar(g, '6', [((874, 739), (1004, 699), 3.4)], groef=[randlijn(Q, (802, 753), (868, 741), 2.6), krul_139(856.4, 734, 10, 1, -20, 1.5, 1.7), *[veeg(P, *b) for P, b in (([(846, 732), (842, 731), (839, 726)], (3.4, .6)), ([(846, 737), (841, 738), (836, 742)], (3.6, .6)), ([(848, 742), (846, 744), (842, 743)], (2.4, .6)), ([(895, 737), (893, 729), (897, 722), (904, 724)], (3, .8)), ([(905, 730), (908, 722), (916, 724)], (2, .8)), ([(797, 748), (800, 740), (793, 735)], (2.6, 1)))]])


@van(HOUT)
def fig_7(g): spar(g, '7', [((300, 867), (340, 851.6), 6)], [tand_('7', 285, 7, 5, 5, SPAR), tand_('7', 363, 8, 5, 5, SPAR)])


@van(HOUT)
def fig_8(g): spar(g, '8', [((620, 861.3), (690, 835.7), 5)], groef=[krul_139(533.4, 878, 10.4, 1, 60, 1.25, 1.2)])


def topvlak(P): return max(delen(Polygon(P).buffer(0)), key=lambda q: q.area)


def spar_op(g, P, bil=(), groef=(), lager=(), dik=36, draad=SPAR): return hout(g, topvlak(P), dik, bil, (), groef, 1.5, lager, draad=draad)


@van(HOUT)
def fig_9(g):
    dek(g, (783.4, 879.4), (1041.6, 783), [(0, 2.6, 0, 0), (2.7, 5.2, .8, 0), (5.3, 8.6, 6, 0)])
    Q = spar_op(g, trek_((791.6, 885.6), (802.5, 909.6), (820, 903.4), [(821.4, 897), (826, 893), (836, 891.2), (858, 890.6), (880, 889.8), (893, 887.4), (902, 882), (907.4, 874.4)], (909.4, 872), (921, 879.4, -.5), (935.8, 874), (937.6, 867.4, -.2), (949.2, 862.8, .9), (955, 866.6, -.3), (969, 861.2), (1009, 846.2), (1009, 805.2)), [((820, 903.4), (921, 879.4), 4)])
    hout(g, topvlak(trek_((969.6, 861.4), (974.6, 870.6, -.45), (984.4, 872.2, -.45), [(980.6, 875), (979.8, 879), (983, 882.6), (992, 888.4), (1000, 893.6), (1004.6, 899.4), (1004.8, 904.6)], (1002.4, 908), (1006.4, 912), (1009, 912), (1009, 846.6))), 26, draad=90)
    muur_139(g, [(1009.2, 805), (1034, 795.8), (1034, 925), (1009.2, 925)], y0=797)


@van(HOUT)
def fig_10(g): spar(g, '10', [((320, 1006.4), (352, 994), 5)])


@van(HOUT)
def fig_11(g): spar(g, '11', [((468, 1045), (546, 1025), 2.8), ((577, 1026.8), (618, 1011.2), 5), ((650, 999), (692, 983), 5)], [tand_('11', c, 6.4, 4.4, 4, SPAR) for c in (626.4, 634, 641.6)], groef=[krul_139(532, 1022.4, 11, 1, -30, 1.3, 1.5)])


@van(HOUT)
def fig_12(g):
    dek(g, (776, 1021.4), (1010.6, 932.6), [(0, 2.4, 1, 0), (2.5, 5, 0, -1), (5.1, 7.6, 0, -2), (7.7, 9.6, 2, -2)])
    Q = spar_op(g, trek_((783, 1028.8), (786.6, 1036), (798.4, 1038.6, -.4), (801.4, 1037.4), [(804, 1042.4), (809.4, 1047.2), (817, 1049.4), (827, 1048.4), (842, 1043), (860, 1036), (880, 1028), (898, 1020.6)], (906, 1018.4, -.3), (909.8, 1022.4), (914.6, 1020.6), (926.4, 1019, .95), (931.6, 1022.2, -.3), (1007.8, 993), (1007.8, 944)), [((948, 1015.8), (999, 996.4), 4.6)],
        groef=[randlijn(topvlak([(798, 1038), (804, 1042.4), (809.4, 1047.2), (817, 1049.4), (827, 1048.4), (842, 1043), (860, 1036), (880, 1028), (898, 1020.6), (905, 1018), (900, 980), (800, 1000)]), (803, 1041), (903, 1018.6), 3, 1.2), krul_139(817, 1034.4, 9, 1, 200, 1.5, 1.4), kringlijn(920.6, 1020.4, 2.6, 1), LineString([(1004.6, 957), (1004.6, 990.4), (1002, 991.4)]).buffer(.6, cap_style=2, join_style=2), krul_139(1000.4, 957, 4.6, -1, 0, 1.3, 1.1),
            *[veeg(P, *b) for P, b in (([(824, 1032), (828, 1028), (835, 1026.6)], (2.6, .6)), ([(827, 1035), (833, 1033), (841, 1033.4)], (2.4, .5)), ([(824, 1038), (828, 1040), (833, 1037)], (2, .5)), ([(1001, 963), (1000, 967), (996.4, 969)], (1.8, .6)))]])
    muur_139(g, trek_((1008, 944), (1008, 1001.6), (1017, 1010, .4), (1019, 1010), (1019, 1042), (1036, 1042), (1036, 933)), y0=932)


@van(HOUT)
def fig_13(g): spar(g, '13', [((172.4, 1197.4), (258, 1169), 4.6)])


@van(HOUT)
def fig_14(g): spar(g, '14', groef=[krul_139(571.4, 1162, 11, 1, -30, 1.3, 1.5)])


@van(HOUT)
def fig_15(g):
    dek(g, (782, 1176.6), (992, 1097), [(0, 3.4, 0, 8), (3.5, 5.6, 2, 8), (5.7, 8.4, 9, 4), (8.5, 10.6, 10, 2)])
    Q = spar_op(g, trek_((793.2, 1184), (805, 1192.6, -.3), (806.6, 1196.8, -.3), (813, 1196.8), [(815.4, 1191.6), (820, 1188.8), (830, 1187.4), (845, 1187.6), (860, 1188.8), (874, 1190), (884, 1188.8), (890, 1185)], (892.4, 1179), (899, 1179.4, -2.2), (908, 1181.6, .1), (912, 1174.8, .2), (919.4, 1176.8, -2.2), (993.8, 1148.6), (993.8, 1108)), [((813, 1196.8), (892, 1181), 4.2)])
    hout(g, topvlak(trek_((943, 1168.4), (946.4, 1172.6, -.3), (951.6, 1174.6), (953.2, 1177), (985.6, 1164.6), (993.8, 1157), (993.8, 1149.4))), 40, draad=SPAR)
    K = topvlak(trek_((953.4, 1177), [(950.4, 1183), (950.8, 1191), (956.4, 1197.6), (965, 1202.6), (973, 1207.6), (978.4, 1212.4)], (984, 1217), (985.4, 1218), (985.4, 1164.8))).union(Point(978.8, 1217).buffer(5.6, quad_segs=10))
    hout(g, K, 22, groef=[krul_139(961.6, 1183, 8.4, 1, 60, 1.6, 1.3), veeg([(959, 1191), (966, 1195.6), (975, 1200.6), (981, 1207), (982.4, 1214)], 1.2, 1.2), krul_139(978.6, 1216.8, 3.2, -1, 60, 1, 1)], draad=90)
    hout(g, topvlak([(985.6, 1164.6), (993.8, 1157), (993.8, 1230), (991.4, 1230), (988, 1226), (985.6, 1223)]), 34, draad=90)
    muur_139(g, [(994, 1106), (1018, 1096.8), (1018, 1240), (994, 1240)], y0=1100)


LAT = 10.9


@van(HOUT)
def fig_16(g):
    houtstuk(g, [(topvlak(trek_((363.6, 1285.2), (142.6, 1327.8), (142.6, 1334.8, 1), (363.6, 1292.2))), 42, 42)], 84, 42, LAT); houtstuk(g, [(topvlak([(143.6, 1335.2), (143.6, 1338), (363.6, 1295.4), (363.6, 1292.4)]), 40.5, 40.5)], 81, 40.5, LAT)
    houtstuk(g, [(topvlak(trek_((143.8, 1338.2), (149.4, 1338.6), (152.2, 1343, -.2), (363.6, 1302), (363.6, 1295.6))), 38, 38)], 76, 38, LAT)
    P = trek_((152.4, 1343.2), (155.6, 1355.2), (159.8, 1354.4), [(159, 1360), (161.4, 1364.4), (168, 1368.6), (173.6, 1372)], (176.8, 1377), (190.6, 1375), [(191.6, 1370.6), (196, 1366), (205, 1362.2), (225, 1360.6), (250, 1361.8), (266, 1362), (279, 1360.6), (287, 1356), (292, 1349)], (293.6, 1344.4), (295.6, 1344), (311.6, 1343.6, 1.5), (318, 1353.4, -.3), (357.4, 1345.8), (357.4, 1303.4)); Q = topvlak(P)
    spar_op(g, P, groef=[randlijn(Q, (160, 1361), (176.4, 1375), 3, 1), randlijn(Q, (191, 1374), (292, 1349), 3, 1.1), krul_139(279.6, 1345, 10, 1, -10, 1.35, 1.2), LineString([(156, 1346.6), (353.6, 1308.4), (353.6, 1341), (322, 1347), (320.6, 1342.6)]).buffer(.55, cap_style=2, join_style=2), krul_139(324, 1342.4, 3.2, -1, 180, 1, 1), krul_139(346, 1314, 3.2, -1, -90, 1, 1), krul_139(351, 1323.6, 2.6, 1, 0, 1, 1),
        *[veeg(P, *b) for P, b in (([(163, 1349.6), (169, 1348), (177, 1346)], (2.4, .5, 1.8)), ([(170, 1355), (165.6, 1358), (166, 1363.6), (172, 1367.6)], (2.6, .6, 1.9)), ([(181, 1357.6), (175, 1357.6), (173, 1361), (180, 1369)], (3, .7, 2)), ([(187, 1363.6), (184, 1366), (183, 1371)], (1.8, .8, 1.6)))]], draad=LAT)
    tweezijdig(g, 0, lambda: [g.lijst(cirkelboog(303.6, 1347.4, 9, 0, 360, stap=15)[:-1], [(0, 0), (.6, 1.4), (1.8, 1.4), (2.6, 0)], 18, 1, HOUT, 5), schijf(g, 303.6, 1347.4, [(2.4, 0), (2, 1.2), (0, 2)], 18, HOUT, 1), *[schijf(g, 303.6+4.6*math.cos(a), 1347.4+4.6*math.sin(a), [(1.2, 0), (.8, 1), (0, 1.4)], 18, HOUT, 1) for a in (math.pi*k/4 for k in range(8))]])
    houtstuk(g, [(topvlak(trek_((357.6, 1303.4), (357.6, 1349.4), (363.4, 1349.4, 1), (363.4, 1302.2))), 26, 26)], 52, 26, 90); muur_139(g, [(363.8, 1301.4), (388, 1296.6), (388, 1386), (363.8, 1386)], y0=1298)


@van(HOUT)
def fig_17(g):
    dek(g, (504, 1330.4), (716, 1291.4), [(0, 2.3, 1, 0), (2.4, 4.4, 0, -.6), (4.5, 6.6, -1, -.6), (6.7, 8.8, 0, -1)])
    P = trek_((505.4, 1339.6), (505.6, 1347.6), (510.4, 1349.4, .3), [(511.8, 1352.6), (507.6, 1357.4), (506, 1361.6), (508.6, 1365.6), (513.4, 1366.4), (517.4, 1364.4)], (519, 1363), (520.4, 1365.8), (523, 1365.6), (530, 1358.8, .3), (540, 1357.8), (543.8, 1360.6, -.2), (547.6, 1360.2), (553.6, 1355.2, .4), (562, 1355), (600, 1357.4), [(614, 1358.8), (622, 1358), (627.6, 1354)], (630.4, 1348.8), (639, 1351.8, -1.2), (644, 1354.8, -.2), (658.8, 1352), (658.8, 1340), (701.4, 1340), (701.4, 1344.4), (716, 1341.8), (716, 1300.8)); Q = topvlak(P)
    spar_op(g, P, groef=[randlijn(Q, (524, 1364), (627, 1354.6), 2.5, 1), krul_139(620.6, 1346.6, 6.4, 1, -20, 1.3, 1.1), krul_139(633, 1342.4, 5, -1, 200, 1.2, 1.1), krul_139(511.8, 1360.6, 4, -1, 0, 1.1, 1), veeg([(515, 1343), (512, 1340.8), (509, 1341.6), (509.4, 1346), (513.4, 1349), (514.6, 1353), (511, 1357)], 1.4, 1, 1.6)], draad=10.4)
    g.vlak((659, 1340.2, 701.2, 1393), 46, 46)
    P = trek_((647.8, 1388.6), (654.6, 1384.2, -.35), (658.8, 1384.2), (658.8, 1393.2), (701.2, 1393.2), (701.2, 1452), (690, 1452), (686, 1446.4, .3), (677.8, 1447.4, 1.1), [(675.6, 1444), (673, 1447.6), (668, 1450.4), (662, 1449.4), (658.2, 1444.6), (657.4, 1438), (660, 1431), (663.6, 1424), (664.8, 1417.6), (662.6, 1413.4)], (653.6, 1414.8, .15), (648.2, 1409, .3)); Q = topvlak(P)
    hout(g, Q, 30, groef=[randlijn(Q, (654, 1414.6), (672, 1448), 2.8, 1), krul_139(668.6, 1441.4, 6.4, -1, 120, 1.3, 1.2), *[veeg(P, *b) for P, b in (([(652.6, 1407.6), (650, 1408.6), (651, 1411)], (1.8, .8, 1.8)), ([(659.4, 1406), (661, 1402), (666, 1400.6)], (2.6, .5, 1.7)), ([(664.6, 1408.6), (667, 1405.4), (670.6, 1404.6)], (2, .5, 1.6)), ([(676, 1413), (671, 1411.6), (667, 1412.6)], (2.4, .6, 1.6)), ([(681.6, 1438.4), (678, 1437), (674.6, 1440)], (2.2, .7, 1.8)))]], draad=90)
    houtstuk(g, [(topvlak([(701.4, 1384), (707, 1384), (707, 1459), (704, 1458), (701.4, 1455)]), 42, 42)], 84, 42, 90); muur_139(g, [(707.2, 1385), (718, 1385), (734, 1422), (738, 1460), (726, 1500), (722, 1528), (707.2, 1520)], y0=1385)


STER = lambda x, y, R, r, n, a=0: Polygon([(x+q*math.cos(h), y+q*math.sin(h)) for i in range(2*n) for q in [r if i % 2 else R] for h in [math.radians(a)+math.pi*i/n]])


@van(HOUT)
def fig_18(g):
    helling = math.degrees(math.atan2(51.4, 294)); L = lambda y: (lambda x: y-(x-716)*51.4/294)
    houtstuk(g, [(topvlak([(716, 1349.6), (1010, 1298.2), (1010, 1304.2), (716, 1355.6)]), 46, 46)], 92, 46, helling); houtstuk(g, [(topvlak([(716, 1355.8), (1010, 1304.4), (1010, 1310), (724, 1360), (720, 1361.4)]), 44, 44)], 88, 44, helling)
    for P in (trek_((722.6, 1360.4), (729, 1366.4, -.3), (772, 1358.8), (771.6, 1355.8), (776, 1354), (776, 1351.2)), [(949.8, 1320.8), (950.4, 1323), (953.4, 1324), (953.6, 1327), (995.6, 1319.8), (995.6, 1312.8)]): g.vlak(topvlak(P), 42, 42)
    houtstuk(g, [(topvlak([(772.2, 1354.6), (953, 1323), (953, 1325.8), (772.2, 1357.4)]), 40, 40)], 80, 40, helling)
    P = trek_((729, 1366.8), (729, 1380.4), (732.6, 1381.2), (739.4, 1388.4, -.3), (757.6, 1387.8, .8), (767.4, 1388.6, -1.2), (770.4, 1388.6), (770.4, 1392.8), (774.6, 1391.8), (782.4, 1389.8, .5), (788, 1385.6, -.5), (790.4, 1389.4), (857.6, 1377.7), (865.6, 1376.2, 1), (875, 1374.6), (995.6, 1353.4), (995.6, 1320.2))
    spar_op(g, P, [((795, 1388.6), (852, 1378.6), 4.4), ((924, 1366), (993, 1353.8), 4.4)], draad=helling)
    tweezijdig(g, 0, lambda: schijf(g, 879.8, 1356, [(8, 0), (8, 2), (6.4, 3.4), (4.8, 3.4), (4, 1.8), (2.4, 1.8), (2, 2.6), (0, 3)], 18, HOUT, 2)); g.vlak((996, 1311.4, 1008.8, 1351), 42, 42)
    S = trek_((875.4, 1374.8), (881, 1379.4), (886.8, 1384.8, 1), (890.6, 1387.4), (936, 1424.8), (942, 1431.6, -.3), (951, 1437.4, -.3), (995.6, 1474.6), (1000.4, 1478.4, 1), (1008.8, 1486), (1008.8, 1443), (1008.8, 1441.4), (919.4, 1367.2)); Q = topvlak(S)
    hout(g, Q, 32, [((891.4, 1388), (931, 1420.7), 4.2), ((957, 1442.4), (992, 1471.6), 4.2)], groef=[randlijn(Q, (924, 1371), (951, 1393.4), 3.2, 1.1), randlijn(Q, (973, 1411.7), (1003, 1436.6), 3.2, 1.1), veeg([(950, 1396.4), (950, 1401), (953.6, 1403.6), (957, 1403)], 1.1, 1.1), veeg([(966, 1410), (966, 1415), (969.4, 1417.4), (973, 1415.6)], 1.1, 1.1),
        krul_139(940, 1421.4, 4.6, 1, 180, 1.25, 1.1), krul_139(953, 1429.4, 4.4, -1, 60, 1.25, 1.1), *[veeg(P, *b) for P, b in (([(945, 1424), (946, 1420), (950, 1419.4), (951, 1424)], (1.8, .7)), ([(943.4, 1428), (946, 1426), (949, 1428)], (1.6, .6)))]], draad=-39.7)
    V = [(919.4, 1367), (995.6, 1353.6), (995.6, 1351.4), (1008.8, 1351.4), (1008.8, 1441.2)]
    O = topvlak(trek_((939.6, 1372.6), (964, 1368.4), (970, 1372.8, -.3), (973.4, 1372.6), (979, 1366.4, .3), (997.6, 1362.4), (997.6, 1384), (992, 1388.4, -.3), (997.6, 1396, -.3), (997.6, 1422.2), (974.8, 1403), (974.6, 1398.2, .8), (980, 1398), (980, 1391, .5), (979.6, 1384.4, .6), (972.4, 1386, .3), (965.6, 1388.6, .5), (967.6, 1393, .7), (962.4, 1392))).buffer(.8, quad_segs=3).buffer(-1.6, quad_segs=3).buffer(.8, quad_segs=3).simplify(.12)
    hout(g, topvlak(V), 14, gaten=[O], draad=helling); tweezijdig(g, 0, lambda: [houtstuk(g, [(O.buffer(b, quad_segs=3).difference(O), u, -5)], 4, u, helling) for b, u in ((1.7, 8), (.9, 8.9))])
    muur_139(g, trek_((1009, 1311), (1024, 1311), (1033, 1360), (1030, 1430), (1034, 1500), (1028, 1552), (1018.4, 1546), (1018.4, 1520.4), (1012.4, 1514, .5), (1009, 1508), (1005.4, 1507.4), (1005.4, 1502.6), (1009, 1502.6)), y0=1311)


@van(HOUT)
def fig_19(g):
    dek(g, (200.4, 1440), (446, 1393.4), [(0, 2.4, 0, 0), (2.5, 5, .6, -.6), (5.1, 7.6, 1, -1)]); g.vlak(veeg([(198.6, 1441), (195.6, 1438), (195, 1435), (197, 1432.4)], 1.4, 1.4), 42, 42)
    P = trek_((203.6, 1448), (203.6, 1474.6), (217, 1472), [(218.6, 1467.6), (223, 1464.8), (231, 1464), (243, 1466), (254, 1468), (262, 1467), (267, 1463)], (268.6, 1459.4), (262.4, 1457.2), (271, 1456), (275.8, 1464.6, -.2), (284, 1457.4, .3), (300, 1454.4), (308.8, 1458.4, -.2), (311.6, 1454), (310, 1449.2), (315.6, 1449.4), (319.4, 1455.6, -.2), (375.6, 1445.6), (433.4, 1434.4), (433.4, 1413.4), (427.6, 1405, -.3)); Q = topvlak(P)
    spar_op(g, P, [((322, 1455.2), (370, 1446.6), 4)], groef=[randlijn(Q, (204, 1450), (217, 1472), 3, 1, 0), randlijn(Q, (220, 1466.4), (264, 1466), 3, 1), randlijn(Q, (283, 1457.8), (302, 1454.2), 2.6, 1), LineString([(208, 1449.6), (424, 1408.6), (430.4, 1415), (430.4, 1431.6), (420, 1433.6)]).buffer(.5, cap_style=2, join_style=2)], draad=10.8)
    K = trek_((376, 1446), (377, 1451), (388, 1458, .3), (389.6, 1462.6), (393.6, 1462), [(392.4, 1468), (395, 1475), (402, 1480.6), (416, 1486), (429, 1491), (435, 1495.6), (436.6, 1501)], (434.4, 1504.4), (430.4, 1505.6), (433.4, 1511), (442, 1511), (442, 1433.4), (433.6, 1434.8)); Q = topvlak(K)
    hout(g, Q, 26, groef=[randlijn(Q, (393, 1465), (436, 1499), 3, 1.1), LineString([(439, 1450), (439, 1507.6), (434.6, 1507.6)]).buffer(.5, cap_style=2, join_style=2), krul_139(406.4, 1467, 6, -1, 0, 1.3, 1.1), krul_139(420, 1449.6, 4.2, -1, 30, 1.2, 1), *[veeg(P, *b) for P, b in (([(403, 1457.8), (416, 1455.6), (424, 1452), (427, 1446)], (1, 1, 0)), ([(406, 1475), (400, 1472.6), (398, 1467), (400, 1460)], (1.1, 1)), ([(430.6, 1439), (426, 1439), (423, 1441)], (1.6, .6, 1.3)), ([(434.6, 1438.6), (438.4, 1440), (439, 1446)], (1.4, .8, 1.4)))]], draad=90)
    tweezijdig(g, 0, lambda: [houtstuk(g, [(STER(409, 1439, 13, 9.6, 8, 0).buffer(.8).buffer(-.8).difference(STER(409, 1439, 9.4, 6.6, 8, 0).buffer(.5).buffer(-.5)), 21, -12.8)], 8, 21, 10.8), houtstuk(g, [(STER(409, 1439, 9.5, 6.7, 8, 0).buffer(.5).buffer(-.5), 18.6, -12.8)], 6, 18.6, 10.8)])
    muur_139(g, [(433.8, 1404.6), (447, 1402), (458, 1432), (462, 1470), (459, 1532), (436, 1532), (436, 1511.4), (442.2, 1511.4), (442.2, 1433), (433.8, 1433)], y0=1404)


@blad(B_139, 'Balken- en sparrenprofielen', (-26, 12), 1686)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_1a, fig_1b, fig_1c, fig_1d, fig_2, fig_2a, fig_2b, fig_2c, fig_2d, fig_3a, fig_3b, fig_3c, fig_3d, fig_3e, fig_3f, fig_3g, fig_3h, fig_3l, fig_3m, fig_3o, fig_3p, fig_3r, fig_3s, fig_3t,
              fig_4, fig_5, fig_6, fig_7, fig_8, fig_9, fig_10, fig_11, fig_12, fig_13, fig_14, fig_15, fig_16, fig_17, fig_18, fig_19): f(g)
