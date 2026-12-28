"""Gugel, plaat II.20: versiering van kruisgewelven. Zes gewelven en twee details, van onderen gezien: de kappen zijn echte tongewelven die elkaar in de graten snijden.
De kleuren van figuur 1 (goud, rood, groen, blauwgrijs en zilver) en figuur 4 (blauw, goud en zwart) staan in Gugels tekst; de verdeling ervan en de pijl van de bogen zijn een eigen keuze."""
from i_59_verschillende_vloeren import *
import shapely
import smeed
from shapely import affinity
from scan import beeldwerk

B_75 = '109L'
ROOD, GROEN, BLAUW, GOUD = 19, 20, 21, 23                               # geschilderde kleuren en verguldsel


# ---- Gebogen vlakken ----
class Ton:
    """Een tongewelf van binnen gezien, waarop je tekent in de maten van de plaat. Dwars op de beschrijvende (langs x of y) loopt een cirkelboog om (o, d0);
    `rek` en `pijl` maken er een ellips van. `kant` is de richting waarin de booghoek toeneemt. De uitslag wordt vlak getekend en daarna om de as gebogen."""
    def __init__(s, g, o, R, dwars='x', d0=0., rek=1., pijl=1., kant=1, stap=6.):
        s.g, s.o, s.R, s.dwars, s.d0, s.rek, s.pijl, s.kant, s.st = g, o, R, dwars, d0, rek, pijl, kant, math.radians(stap)*R

    def u(s, w): return s.R*np.arcsin(np.clip((np.asarray(w, float)-s.o)*s.kant/(s.R*s.rek), -.9999, .9999))

    def diep(s, w): return s.d0+s.pijl*np.sqrt(np.maximum(s.R**2-((np.asarray(w, float)-s.o)/s.rek)**2, 0))

    def naar(s, P):
        """Punten van de plaat naar de uitslag: (booglengte, plaats langs de beschrijvende)."""
        P = np.asarray(P, float); return np.stack([s.u(P[:, 0]), P[:, 1]] if s.dwars == 'x' else [s.u(P[:, 1]), P[:, 0]], 1)

    @property
    def om(s): return (s.kant < 0) == (s.dwars == 'x')                  # de uitslag ligt gespiegeld ten opzichte van de plaat

    def doe(s, teken):
        """Teken vlak in de uitslag (hoogte 0 bovenaan, y naar beneden) en buig het."""
        w = Bouw(); w.X = 9e3; teken(Gevel(w, 0))
        if not w.d: return
        k, H, r = s.kant*s.rek, s.g.H, lambda l: [round(float(v), 5) for v in l]
        m = r((k, 0, 0, s.o, 0, -s.pijl, 0, s.d0, 0, 0, 1, H)) if s.dwars == 'x' else r((0, 0, -1, 0, 0, -s.pijl, 0, s.d0, -k, 0, 0, H-s.o))
        s.g.b.d.append({'g': [{'g': w.d, 'm': [1, 0, 0, 0, 0, -1, 0, round(-s.R, 3), 0, 0, 1, 0], 'w': [0, round(s.R, 3), 3, 0]}], 'm': m})

    def stroken(s, q):
        """Een vlak van de plaat als stroken in de uitslag, smal genoeg om mee te buigen."""
        uit = []
        for p in delen(q):
            if p.area < .05: continue
            p = shapely.segmentize(p, 4.); v = Polygon(s.naar(p.exterior.coords), [s.naar(i.coords) for i in p.interiors]).buffer(0); v = v.simplify(.02)
            a, _, b, _ = v.bounds
            for i in range(math.floor(a/s.st), math.ceil(b/s.st)): uit += [e for e in zonder_gaten(v.intersection(box(i*s.st, -9e3, (i+1)*s.st, 9e3))) if e.area > .04 and e.area > .06*e.length]
        return uit

    def vlak(s, q, uit=0., diep=1., mat=WIT):
        """Een vlak (of een lijst vlakken als een stuk) op het gewelf; `diep` is wat erachter zit."""
        for l in ([q] if hasattr(q, 'geom_type') else q):
            st = s.stroken(l)
            if st: s.doe(lambda h: h.b.d.append({'g': [[mat, 0, round(-uit, 2), round(diep, 2), [round(float(c), 3) for x, y in list(e.exterior.coords)[:-1] for c in (x, -y)]] for e in st], 'n': 1}))

    def weg(s, P, dicht=0):
        """Een pad van de plaat in de uitslag, met een punt op elke strook die het kruist."""
        P = [tuple(p) for p in P]; P = P+[P[0]] if dicht == 1 and P[0] != P[-1] else P; uit = []; j = 0 if s.dwars == 'x' else 1
        for a, b in zip(P, P[1:]):
            ua, ub = s.u([a[j], b[j]]); k = np.arange(math.floor(min(ua, ub)/s.st)+1, math.ceil(max(ua, ub)/s.st))*s.st; t = [0.]
            if abs(b[j]-a[j]) > 1e-6: t += [float(v) for v in sorted((s.o+s.kant*s.rek*s.R*math.sin(e/s.R)-a[j])/(b[j]-a[j]) for e in k) if v*math.dist(a, b) > 5 and (1-v)*math.dist(a, b) > 5]
            uit += [(a[0]+(b[0]-a[0])*v, a[1]+(b[1]-a[1])*v) for v in t]
        uit = uit if dicht == 1 else uit+[P[-1]]; w = [(round(float(x), 2), round(float(y), 2)) for x, y in s.naar(uit)]; return w[::-1] if s.om else w

    def lijst(s, P, leden_, uit=0., dicht=0, mat=WIT, zak=1.5):
        """Een lijst langs een pad in plaatmaten; de leden gaan links van het pad naar buiten."""
        w = s.weg(P, dicht); s.doe(lambda h: h.lijst(w, leden_, uit, dicht, mat, zak))

    def rand(s, q, leden_, uit=0., binnen=1, mat=WIT, zak=1.5):
        """Een gesloten lijst om een vak, de leden naar binnen of naar buiten."""
        r = q.exterior; p = list(r.coords)[:-1]; s.lijst(p[::-1] if r.is_ccw == bool(binnen) else p, leden_, uit, 1, mat, zak)


class Kruis:
    """Een kruisgewelf op een rechthoekig veld (halve maten a en b): vier kappen, elk een tongewelf tot aan de graten."""
    def __init__(s, g, cx, cy, a, b, pijl, d0=0., veld=None, stap=6., marge=0.):
        s.g, s.c, s.a, s.b, s.p, s.d0 = g, (cx, cy), a, b, pijl, d0; m = 1.02; H = [(cx-a*m, cy-b*m), (cx+a*m, cy-b*m), (cx+a*m, cy+b*m), (cx-a*m, cy+b*m)]; veld = veld if veld is not None else box(cx-a, cy-b, cx+a, cy+b)
        x = lambda: Ton(g, cx, a+marge, 'x', d0, 1., pijl/a, 1, stap); y = lambda: Ton(g, cy, b+marge, 'y', d0, 1., pijl/b, 1, stap)
        s.kap = {k: (Polygon([s.c, H[i], H[(i+1) % 4]]).intersection(veld), t()) for i, (k, t) in enumerate((('boven', x), ('rechts', y), ('onder', x), ('links', y)))}

    def diep(s, X, Y): return np.maximum(s.kap['onder'][1].diep(X), s.kap['links'][1].diep(Y))

    def vlak(s, q, uit=0., diep=1., mat=WIT, kappen=None):
        """Vlakken in plaatmaten, op elke kap waar ze over liggen."""
        q = unary_union(q) if isinstance(q, (list, tuple)) else q
        for k, (v, t) in s.kap.items():
            if (not kappen or k in kappen) and q.intersects(v): t.vlak(q.intersection(v), uit, diep, mat)


    def muur(s, kant, dik=5., onder=8., mat=WIT, van=-1., tot=1., open_=None):
        """De schildmuur onder een kap, van de boog tot `onder` onder de geboorte. `open_` is een Ton met de boog van een doorgang, een halve overspanning `open_.R` breed."""
        k, t = s.kap[kant]; plat = kant in ('boven', 'onder'); m, a, b = (s.c[0], s.a, s.b) if plat else (s.c[1], s.b, s.a); e = [m+a*math.sin(q) for q in np.linspace(van*math.pi/2, tot*math.pi/2, 25)]; W = Polygon([(v, float(t.diep(v))+1) for v in e]+[(e[-1], s.d0-onder), (e[0], s.d0-onder)]).buffer(0); r = 1 if kant in ('onder', 'rechts') else -1
        if open_: h = [open_.o+open_.R*math.sin(q) for q in np.linspace(-math.pi/2, math.pi/2, 25)]; W = W.difference(Polygon([(v, float(open_.diep(v))+3) for v in h]+[(h[-1], -200), (h[0], -200)]))
        o = s.g.H-s.c[1]-r*b if plat else s.c[0]+r*b; p, q = sorted((o, o+(-r if plat else r)*dik))
        for w in delen(W):
            if w.area > 2: s.g.b.d.append([mat, 2 if plat else 1, round(p, 2), round(q, 2), [round(float(c), 2) for x, d in list(w.exterior.coords)[:-1] for c in ((x, d) if plat else (d, s.g.H-x))]])


def boogrib(g, p, q, diep, P, mat=N, n=18, van=0., tot=1., los=0):
    """Een rib in een verticaal vlak van p naar q (punten op de plaat): `diep`(x, y) is de diepte van het welfvlak, P = [(breedte uit het hart, uitsteek)] de doorsnede."""
    L = math.dist(p, q); dx, dy = (q[0]-p[0])/L, (q[1]-p[1])/L; T = np.linspace(van, tot, n+1); X, Y = p[0]+dx*L*T, p[1]+dy*L*T; Z = np.asarray(diep(X, Y), float)
    w = [round(float(v), 2) for a, b in zip(T*L, Z) for v in (a, b)]; d = [round(float(v), 2) for b, u in P for v in (-u, b)]
    g.b.d.append({'g': [[mat, 4, w, 0, d]], 'm': [round(float(v), 5) for v in (dx, -dy, 0, p[0], 0, 0, 1, 0, -dy, -dx, 0, g.H-p[1])]})


def vlies(g, veld, S, hoog, mat=N, cel=1., dik=9., effen=1, vloei=4):
    """Beeldhouwwerk op een welfvlak `S` (een Schol): `hoog`(X, Y) steekt naar de kijker toe uit. Het rugvlak loopt per rij recht van rand tot rand, dus `dik` moet groter zijn dan de pijl in de breedte."""
    x0, y0, x1, y1 = veld.bounds; nx, ny = int((x1-x0)/cel)+4, int((y1-y0)/cel)+4; xs, ys = x0-1.5*cel+np.arange(nx)*cel, y0-1.5*cel+np.arange(ny)*cel; X, Y = np.meshgrid(xs, ys); M = shapely.contains_xy(veld, X, Y); M[0] = M[-1] = 0; M[:, 0] = M[:, -1] = 0
    h = np.where(M, dik+hoog(X, Y), 0); top = float(h.max()); t = ''.join(LETTERS[int(v)] for v in np.where(h > 0, np.clip(np.round(h/top*63), 1, 63), 0).ravel()); S.zet([[mat, 10, round(float(xs[0]), 2), round(float(g.H-ys[0]), 2), [cel, nx, round(dik, 2), round(top, 2), effen, vloei], t]], 0)


def tegels(P, t):
    """Verdeel vlakken over een raster van `t` mm: {(i, j): stukken zonder gaten}."""
    T = {}
    def deel(p, a, b, c, d):
        p = p.intersection(box(a*t, b*t, c*t, d*t))
        if p.is_empty: return
        if c-a <= 1 and d-b <= 1: T.setdefault((a, b), []).extend(e for q in delen(p) for e in zonder_gaten(q) if e.area > .05 and e.area > .03*e.length); return
        m, n = (a+c+1)//2, (b+d+1)//2
        for i, k in ((a, m), (m, c)):
            for j, l in ((b, n), (n, d)):
                if k > i and l > j: deel(p, i, j, k, l)
    for p in (q for v in (P if isinstance(P, (list, tuple)) else [P]) for q in delen(v)):
        a, b, c, d = p.bounds; deel(p, math.floor(a/t), math.floor(b/t), math.ceil(c/t), math.ceil(d/t))
    return {k: v for k, v in T.items() if v}


class Schol:
    """Een welfvlak dat parabolisch in twee richtingen gebogen is: diepte = c0 + c1 dx + c2 dy + c3 dx² + c4 dy² om het punt (x, y) van de plaat."""
    def __init__(s, g, x, y, c, t=9.): s.g, s.x, s.y, s.c, s.t = g, x, y, [float(v) for v in c], t

    @classmethod
    def door(cls, g, x, y, P, gewicht=None, t=9.):
        """Het best passende welfvlak door punten (X, Y, diepte)."""
        P = np.asarray(P, float); w = np.ones(len(P)) if gewicht is None else np.asarray(gewicht, float); dx, dy = P[:, 0]-x, P[:, 1]-y; A = np.stack([np.ones(len(P)), dx, dy, dx**2, dy**2], 1); return cls(g, x, y, np.linalg.lstsq(A*w[:, None], P[:, 2]*w, rcond=None)[0], t)

    def z(s, X, Y): dx, dy = np.asarray(X, float)-s.x, np.asarray(Y, float)-s.y; c = s.c; return c[0]+c[1]*dx+c[2]*dy+c[3]*dx**2+c[4]*dy**2

    def zet(s, d, naadloos=1):
        """Buig vlakke onderdelen (op hun plaats in de plaat getekend) mee."""
        c, zm = s.c, s.g.H-s.y; R = lambda q: round(.5/q, 3) if abs(q) > 1e-7 else 1e7
        if d: s.g.b.d.append({'g': [{'g': [{'g': [{'g': d, 'n': 1}] if naadloos else d, 'w': [round(s.x, 2), R(c[3]), 1]}], 'w': [round(zm, 2), R(c[4]), 2]}], 'm': [1, 0, 0, 0, round(c[1], 7), 1, round(-c[2], 7), round(c[0]-c[1]*s.x+c[2]*zm, 3), 0, 0, 1, 0]})

    def vlak(s, P, uit=.5, diep=.8, mat=WIT): s.zet([[mat, 0, round(-uit, 2), round(diep, 2), [round(float(v), 2) for x, y in list(e.exterior.coords)[:-1] for v in (x, s.g.H-y)]] for V in tegels(P, s.t).values() for e in V])


def lijnen(blad_, naam, vak, veld=None, niveau=.5, klein=.5, sluit=.15, stuk=40, dik=0.):
    """De donkere lijnen in een groot vak als vlakken met gaten; met `veld` alleen wat daarin valt. Het vak wordt in stukken overgetrokken en niet rechtgezet, zodat de stukken precies op elkaar aansluiten."""
    alle = smeed.bestand(blad_); sleutel = json.dumps(['vak', list(vak), niveau, klein, dik, sluit])
    if alle.get(naam, {}).get('eis') != sleutel:
        from skimage.measure import find_contours
        F_, r = smeed.F, 2; x0, y0, x1, y1 = (int(round(v)) for v in vak); a = smeed.foto(blad_, (x0, y0, x1, y1)); m = np.arange(-r*F_, max(x1-x0, y1-y0)*F_+r*F_)+.5; k = lambda n: (m[:(n+2*r)*F_]/F_+6)*smeed.FO-.5
        a = nd.gaussian_filter(np.clip(nd.map_coordinates(a, np.meshgrid(k(y1-y0), k(x1-x0), indexing='ij'), order=3), 0, 1), .5); D = []
        for j in range(0, (y1-y0)*F_, stuk*F_):
            for i in range(0, (x1-x0)*F_, stuk*F_):
                q = np.pad(a[r*F_+j-2:min(r*F_+j+stuk*F_, r*F_+(y1-y0)*F_)+2, r*F_+i-2:min(r*F_+i+stuk*F_, r*F_+(x1-x0)*F_)+2], 1); vol = Polygon()
                for c in sorted((c for c in find_contours(q, niveau) if len(c) > 5), key=len, reverse=True): vol = vol.symmetric_difference(Polygon([(x0+(i+x-2.5)/F_, y0+(j+y-2.5)/F_) for y, x in c]).buffer(0))
                D += delen(vol)
        vol = unary_union([e for d in delen(unary_union(D)) if d.area > klein for e in delen(d.simplify(.04))]).buffer(dik+sluit, quad_segs=2).buffer(-sluit, quad_segs=2).simplify(.07); alle[naam] = {'eis': sleutel, 'v': [[[round(v, 2) for xy in list(e.coords)[:-1] for v in xy] for e in (d.exterior, *(i for i in d.interiors if Polygon(i).area > .25))] for d in delen(vol) if d.area > klein*2]}
        smeed.MAP.mkdir(exist_ok=True); (smeed.MAP/f'{blad_}.json').write_text(json.dumps(alle, separators=(',', ':'))+'\n', encoding='utf-8', newline='\n')
    p = lambda v: list(zip(v[::2], v[1::2])); D = unary_union([Polygon(p(d[0]), [p(i) for i in d[1:]]).buffer(0) for d in alle[naam]['v']]); return D if veld is None else D.intersection(veld)


def bont(D, veld, groot=95., seed=1, bloem=(ROOD, ROOD, RO), blad_=GROEN):
    """Plantenranken die in omtrek getekend zijn: de ingesloten stukken worden blad of bloem. Geeft {kleur: vlakken}."""
    rand_v = veld.boundary; dicht = D.buffer(.5).buffer(-.5).union(D); uit = {GR: [q for q in delen(D.intersection(veld)) if q.area > .4]}; r = np.random.default_rng(seed); W = [q for q in delen(veld.difference(dicht)) if .6 < q.area < 260 and q.distance(rand_v) > .01]; ronding = lambda q: 4*math.pi*q.area/q.length**2
    kern = lambda q: 2.4 < q.area < 13 and ronding(q) > .74; harten = [q.centroid for q in W if kern(q)]
    for q in W:
        n = any(h.distance(q) < 3.4 for h in harten)
        n = n and q.area < 90
        if n or q.area < groot: uit.setdefault(GE if n and kern(q) else bloem[int(r.integers(len(bloem)))] if n else blad_, []).append(q.buffer(.3))
    return uit


def ster_v(x, y, R, r, n=8, a0=0.):
    """Een ster met n punten."""
    return Polygon([(x+q*math.sin(t), y-q*math.cos(t)) for i in range(2*n) for q, t in ((R if i % 2 == 0 else r, a0+math.pi*i/n),)])


def ring_v(x, y, r1, r0, n=24): return Point(x, y).buffer(r1, quad_segs=n//4).difference(Point(x, y).buffer(r0, quad_segs=n//4))


# ---- 4: S. Francesco te Lodi ----
def fig_4(g):
    c = (cx, cy) = (842, 991.4); a = 166; K = Kruis(g, cx, cy, a, a, 118); z = K.diep
    def om(p): x, y = p; return ((x, y), (cx-(y-cy), cy+(x-cx)), (2*cx-x, 2*cy-y), (cx+(y-cy), cy-(x-cx)))
    for i, k in enumerate(('onder', 'links', 'boven', 'rechts')):
        v, t = K.kap[k]; D = lambda q: affinity.rotate(q, 90*i, origin=c); t.vlak(v, 0, 5, WIT)
        B = lambda r, h, n=8: [(cx+r*math.sin(math.radians(q)), cy+r*math.cos(math.radians(q))) for q in np.linspace(h, -h, n)]
        P0 = D(Polygon([(cx-157.5, cy+162.4), (cx+157.5, cy+162.4), *B(59, 38.6)])); P1 = D(Polygon([(cx-126, cy+149.4), (cx+126, cy+149.4), *B(76, 26.4)])); m = D(Point(cx, cy+109))
        t.vlak(P0.buffer(-2, join_style=2).difference(P1.buffer(-2, join_style=2)), .5, .5, BLAUW); t.vlak(P1.buffer(-3, join_style=2).difference(m.buffer(31)), .5, .5, BLAUW)
        for q, S in ((P0, ((0, 4.8, 1.4), (.9, 3.9, 2.2), (1.7, 3.1, 2.8))), (P1, ((0, 5.4, 1), (.8, 2.4, 2.2), (3.6, 4.8, 1.8)))):
            for x0, x1, u in S: t.vlak(q.buffer(-x0-.01, join_style=2).difference(q.buffer(-x1, join_style=2)), u, .8, GOUD)
        t.vlak(ring_v(m.x, m.y, 33.6, 0, 40), .7, .5, ZW); t.rand(m.buffer(34, quad_segs=12), 't2+1.6 r1+.6 t1.6+.8 r.6', 0, 1, GOUD); t.rand(m.buffer(27, quad_segs=12), 'r.8+1 t2.4+1.4 r.8', 0, 1, GOUD)
        t.vlak([m.buffer(2.6), *(translate(m, 30.6*math.sin(h), -30.6*math.cos(h)).buffer(3.1) for h in (math.pi*j/3 for j in range(6)))], 2.6, .5, GOUD); t.vlak([translate(m, 30.6*math.sin(h), -30.6*math.cos(h)).buffer(1.3) for h in (math.pi*j/3 for j in range(6))], 3.4, .5, BLAUW)
        if not i:
            t.vlak([ster_v(x, y, 8.4, 3.4, 8) for s in (-1, 1) for x, y in ((cx+s*41.6, cy+89), (cx+s*62, cy+114.6), (cx+s*38.4, cy+132), (cx+s*87, cy+132))], 1.7, .5, GOUD)
            t.vlak([Point(cx+s*x, cy+y).buffer(1.9, quad_segs=3) for s in (-1, 1) for x, y in ((21.5, 77), (36, 72), (52, 103), (36.4, 108), (49.6, 124), (75.6, 124), (62, 136), (19.6, 139.4))], 1.7, .5, GOUD)
            for j, (r0, r1, mt) in enumerate(((8, 15, RO), (15, 22, GOUD), (22, 29, GR), (29, 36, BLAUW), (36, 43, RO), (43, 50, GOUD), (50, 54, GR))):
                n = 9+j*3; s_ = [Polygon([(cx+r*math.sin(q), cy+r*math.cos(q)) for r, q in ((r0+.5, h0), (r1-1.6, h0), (r1-.4, (h0+h1)/2), (r1-1.6, h1), (r0+.5, h1))]) for h0, h1 in ((math.radians(-44+88*(q+.12)/n), math.radians(-44+88*(q+.88)/n)) for q in range(n))]; t.vlak(unary_union(s_).intersection(v), .9+.12*j, .5, mt)
        t.lijst(sorted((tuple(p) for p in D(LineString(B(59, 42.6))).coords), key=lambda p: math.atan2(p[1]-cy, p[0]-cx) if i != 1 else math.atan2(p[1]-cy, p[0]-cx) % (2*math.pi)), 'r.8+1.2 k1+1 r1.6 k1-1 r.6', 0, 0, GOUD)
    for h in range(4):
        q = om((cx+a, cy+a))[h]; boogrib(g, c, q, z, [(-4.6, -3), (-4.6, 1.2), (-3.4, 1.8), (-2.6, 3), (0, 3.6), (2.6, 3), (3.4, 1.8), (4.6, 1.2), (4.6, -3)], WIT, 20, .03, .995)
    g.b.d.append([GOUD, 7, cx, round(g.H-cy, 1), [6.4, 122, 6.4, 114.6, 5, 113.4, 3.4, 113.4, 2.6, 112, 0, 111.6, 0, 122]])
    for k in K.kap: K.muur(k)


# ---- 1: mozaïeken van de Hagia Sophia ----
def kruisje(x, y, r, b, hoek=0.):
    """Een gelijkarmig kruis."""
    return affinity.rotate(unary_union([box(x-r, y-b, x+r, y+b), box(x-b, y-r, x+b, y+r)]), hoek, origin=(x, y))


def fig_1a(g):
    c = (cx, cy) = (262, 284); K = Kruis(g, cx, cy, 153, 180, 150); D = lijnen(B_75, '1a', (56, 98, 488, 488), None, .45, .4, dik=.12); welf = box(109, 105, 414.5, 465.5)
    L = Ton(g, 281.5, 173, 'y', -6, 1., 143/173, 1); R = Ton(g, 283.6, 113, 'y', 24, 1., 113/113, 1); vl, vr = box(58, 109, 109, 454), box(414.5, 171, 482, 396.6)
    K.vlak(welf, 0, 4, GOUD); L.vlak(vl, 0, 9, GOUD); R.vlak(vr, 0, 9, GOUD)
    for k in K.kap: K.muur(k, 5, 6, WIT, open_={'links': L, 'rechts': R}.get(k))
    W = (264.3, 284); q = lambda r: Point(*W).buffer(r, quad_segs=16); hoeken = ((109, 105), (414, 105), (414, 465), (109, 465)); B = unary_union([LineString([W, h]).buffer(8.5) for h in hoeken]+[q(42)]).difference(q(29)); on = box(118, 449, 407, 459.6); banden = unary_union([box(108.5, 283, 118, 460), box(409, 283, 416, 397)])
    K.vlak(B.intersection(welf), .3, .3, BL); K.vlak([on, banden.intersection(welf)], .3, .3, BL); L.vlak([box(72.5, 283, 100.5, 454), box(58, 283, 66, 454)], .3, .3, BL); R.vlak([box(433, 283.6, 470, 396.6), box(476, 283.6, 482, 396.6)], .3, .3, BL)
    zones = [(q(22.6), BLAUW), (q(30), ROOD), (Polygon([(254, 332.5), (275, 332.5), (299, 346), (303, 350), (324, 386), (303, 428), (275, 442), (254, 442), (225, 428), (205, 386), (226, 350), (229, 346)]), GR), (B, None), (on, None), (banden, None), (box(0, 0, 999, 999), ROOD)]; rest = D.intersection(welf)
    for v, m in zones:
        if m: K.vlak([p for p in delen(rest.intersection(v)) if p.area > .3], .9, .5, m)
        else:
            P = [p for p in delen(rest.intersection(v)) if p.area > .3]; vol = [p for p in P if p.area > .55*Polygon(p.exterior).area]; K.vlak([p for p in P if p not in vol], .9, .5, WI); K.vlak(vol, .9, .5, ROOD)
        rest = rest.difference(v)
    for t, v, k in ((L, vl, box(72.5, 0, 100.5, 999)), (R, vr, box(432, 0, 471, 999))): E_ = D.intersection(v); t.vlak([p for p in delen(E_.intersection(k)) if p.area > .3], .9, .5, GR); t.vlak([p for p in delen(E_.difference(k)) if p.area > .3], .9, .5, ROOD)
    for v in (Polygon([(414.5, 85), (481.5, 85), (485.5, 85), (485.5, 112), (481.5, 112), (481.5, 171), (414.5, 171)]), Polygon([(414.5, 397), (481.5, 397), (481.5, 455), (485.5, 455), (485.5, 481), (414.5, 481)])): g.vlak(v, 30, 54, WIT); g.vlak(v, 30.8, .8, LEI)
    for x0, y0, x1, y1, y, r in ((57, 82, 110, 110, 82, 1), (61, 453, 115, 481, 481, -1)):
        x = (x0+x1)/2; g.vlak(box(x0, y0, x1, y1), 4, 11, WIT); g.vlak(box(x0+3.6, y0+(3.6 if r < 0 else 0), x1-3.6, y1-(3.6 if r > 0 else 0)), 9, 5, WIT); g.b.d.append([WIT, 7, x, round(g.H-y, 1), [12.6, -34, 12.6, -24, 14, -23, 14, -21, 13, -20, 19, -9, 19, -8, 0, -8, 0, -34], 0, 0, 0]); g.b.d.append([LEI, 7, x, round(g.H-y, 1), [12.4, -34.8, 12.4, -34, 0, -34, 0, -34.8]])


def fig_1b(g):
    v = box(503, 131, 770, 433.6); t = Ton(g, 282, 640, 'y', -640+18, stap=1.6); t.vlak(v, 0, 8, GOUD); D = lijnen(B_75, '1b', (501, 128, 772, 436)).intersection(v)
    half = unary_union([Polygon([(x, y-19.6), (x+k*19.6, y), (x, y+19.6)]) for x, k in ((503, 1), (770, -1)) for y in (153.4, 240.6, 327, 412.4)]); D = D.union(half).difference(unary_union([kruisje(x, y, 8.6, 2.7) for x in (505, 768) for y in (153.4, 240.6, 327, 412.4)])).intersection(v)
    M = [(636, 208), (636, 358)]; ruit_ = unary_union([LineString([(636+a*(y-m)*.92, y) for y in (100, 470)]).buffer(15) for m in (208, 358) for a in (-1, 1)]).intersection(box(551, 131, 721, 433.6)); band = unary_union([Point(p).buffer(62.6) for p in M]+[ruit_])
    t.vlak([box(503, 131, 526, 433.6), box(747.6, 131, 770, 433.6)], .4, .4, BL); rest = D
    for w, m in ((band, ROOD), (box(530.5, 100, 553, 500), BLAUW), (box(720, 100, 743.5, 500), BLAUW), (box(500, 100, 527, 500), GR), (box(747, 100, 772, 500), GR), (v, ROOD)): t.vlak([p for p in delen(rest.intersection(w)) if p.area > .4], 1.4, .8, m); rest = rest.difference(w)


def fig_1c(g):
    c = (cx, cy) = (1010, 320); v = box(795, 103, 1010, 540); K = Kruis(g, cx, cy, 520, 605, 400, -330, v, 1.8); K.vlak(v, 0, 9, GOUD); D = lijnen(B_75, '1c', (793, 100, 1012, 543), None, .45, .4, dik=.15).intersection(v); q = lambda r: Point(*c).buffer(r, quad_segs=24)
    ruiten = [(880, 284, 27), (922, 215, 27), (990, 175, 38), (875.5, 362, 27), (917.4, 429.6, -4), (989.6, 461.8, 36), (865, 153, 2), (864, 491.7, -4)]; D = D.difference(unary_union([Point(x, y).buffer(10.8) for x, y, _ in ruiten])); kr = [kruisje(x, y, 8.4, 2.9, h) for x, y, h in ruiten]
    schijf = [Point(p).buffer(18.2) for p in ((868, 323), (892, 245), (952, 192), (891.4, 400), (950.4, 450.4), (840, 122), (891, 183), (891, 460.6), (837.6, 522))]
    ring_ = q(163).difference(q(118)).union(unary_union([LineString([c, (795, 71)]).buffer(24), LineString([c, (795, 569)]).buffer(24)]).difference(q(120))).intersection(v)
    K.vlak(ring_, .4, .4, BL); K.vlak(kr, 1.4, .8, GR); K.vlak([affinity.rotate(box(x-13, y-13, x+13, y+13), h, origin=(x, y)) for x, y, h in ruiten], .8, .3, WI); K.vlak(schijf, .8, .3, WI)
    rest = D
    for w, m in ((q(91), BLAUW), (q(113), ROOD), (unary_union(schijf), GR), (ring_, BLAUW), (v, ROOD)): K.vlak([p for p in delen(rest.intersection(w)) if p.area > .4], 1.5, .8, m); rest = rest.difference(w)


# ---- 2: St. Jacob te Luik ----
def fig_2(g):
    c = (cx, cy) = (358.6, 764); D = lijnen(B_75, '2', (355, 740, 626, 1022)).union(lijnen(B_75, '2 links', (290, 956, 356, 1019)).intersection(box(296, 962, 355, 1016))); s_ = lambda P: P+[(2*cx-x, y) for x, y in P[::-1]]
    P0, R0, y0 = 132, 300, 744; z = lambda X, Y: P0*(1-((np.asarray(X, float)-cx)**2+np.maximum(np.asarray(Y, float)-y0, 0)**2)/R0**2); S_ = Schol(g, cx, y0, (P0, 0, 0, -P0/R0**2, -P0/R0**2), 11)
    V = Polygon(s_([(92, 490), (92, 716), (97, 768), (134, 900), (158, 932), (262, 1006), (298, 1019)])[::1]).buffer(0); apsis = Polygon([(60, 764), (100, 764), (226, 722), (cx, 764), (2*cx-226, 722), (2*cx-100, 764), (660, 764), (660, 1100), (60, 1100)]); S_.vlak(V.intersection(apsis), 0, 10, WIT); Schol(g, cx, y0, (P0, 0, 0, -P0/R0**2, 0), 18).vlak(V.difference(apsis), 0, 10, WIT)
    halve = [(358, 764, 358, 621), (358, 621, 285, 543), (358, 764, 275, 650), (275, 650, 285, 543), (275, 650, 168, 628), (358, 764, 226, 722), (226, 722, 168, 628), (226, 722, 100, 764), (358, 764, 224, 806), (224, 806, 100, 764), (224, 806, 152, 902), (358, 764, 276, 877), (276, 877, 152, 906), (276, 877, 287, 1010), (358, 764, 358, 893), (358, 893, 288, 1008), (168, 628, 196, 542), (196, 542, 285, 543), (196, 542, 155, 490), (168, 628, 95, 504), (168, 628, 95, 680), (285, 543, 283, 490), (285, 543, 357, 495), (95, 680, 95, 752)]
    segs = {tuple(sorted(((a, b), (c_, d)))) for a, b, c_, d in halve} | {tuple(sorted(((2*cx-a, b), (2*cx-c_, d)))) for a, b, c_, d in halve if max(a, c_) < 357.9 or min(a, c_) < 357.9}
    P = [(-6.4, -2), (-6.4, 1), (-4.6, 2.2), (-3.6, 5.4), (-1.8, 7.6), (0, 8.2), (1.8, 7.6), (3.6, 5.4), (4.6, 2.2), (6.4, 1), (6.4, -2)]; ribben = []
    for i, (p, q) in enumerate(sorted(segs)):
        bont_ = min(p[0], q[0]) > 356 and min(p[1], q[1]) > 720; ribben.append(LineString([p, q]).buffer(7)); n = max(6, int(math.dist(p, q)/9)); boogrib(g, p, q, z, P, N, n)
        if bont_:
            for a, b, m in ((.1, .2, ROOD), (.2, .3, GOUD), (.7, .8, GOUD), (.8, .9, BLAUW)): boogrib(g, p, q, z, [(x*1.06, u+.45) for x, u in P], m, 3, a, b)
    ribben = unary_union(ribben); veld = V.intersection(box(364, 742, 626, 1020).union(Polygon([(364, 930), (364, 1016), (292, 1016)]))).difference(ribben.buffer(.6)); zon = Point(cx, 980).buffer(37)
    for m, W in bont(D.difference(zon), veld.difference(zon).buffer(-.3), 80, 3).items(): S_.vlak([w for v in delen(veld.difference(zon)) for q in W for w in [q.intersection(v)] if not w.is_empty], 1.6 if m == GR else 1, .8, m)
    bos = lambda x, y, r, m=GOUD, h=10: g.b.d.append([m, 7, round(x, 1), round(g.H-y, 1), [round(float(v), 1) for a, u in ((r, 1), (r, -h+5), (r-1.6, -h+3), (r-2.6, -h+3), (r-3.2, -h+1), (r-5.4, -h), (3.2, -h+.6), (2.8, -h-1.6), (0, -h-2.4), (0, 1)) for v in (a, u+float(z(x, y)))]])
    for x, y in ((285, 543), (357, 490), (95, 504), (95, 680)): [bos(X, y, 11) for X in {x, 2*cx-x} if abs(X-cx) > 1 or x == 357]
    for x, y in ((196, 542), (168, 628)): bos(x, y, 10, ROOD); bos(2*cx-x, y, 10, ROOD)
    for x, y in ((276, 877), (226, 722), (224, 806)): bos(2*cx-x, y, 9.4, BLAUW, 9.4)
    zk = float(z(cx, cy)); st = lambda r1, r0, n, y=cy: ster_v(cx, y, r1, r0, n); g.vlak(st(56, 13, 24), -zk+9.4, 6, ZW); g.vlak(st(44, 11, 24), -zk+10.2, .8, GOUD); b_ = Bouw(); beeldwerk(b_, g.H, B_75, (344, 738, 374, 794), -zk+10.4, 7, .6, 100, 3, mat=WIT, buiten=scale(Point(cx, 766).buffer(1), 13, 27)); g.b.d += b_.d
    S_.vlak(st(36, 25, 40, 980), 1.6, 1.4, GOUD); S_.vlak(ring_v(cx, 980, 26, 17), 2.6, 1.4, ROOD); S_.vlak(Point(cx, 980).buffer(17), 2, 1.4, BL); S_.vlak([Point(cx+21.4*math.sin(a), 980+21.4*math.cos(a)).buffer(2.4) for a in np.linspace(0, 2*math.pi, 17)[:-1]], 3.6, 1.4, GOUD); S_.vlak(D.intersection(Point(cx, 980).buffer(16)), 3, 1.2, ROOD)
    lid = 'r2+3 t4+2 r2+2 s4+2 r2+3 t5+3 r2+2 h5+4 r3+3'
    for S in (1, -1):
        f = lambda P: [(cx+S*(cx-x), y) for x, y in P]; w = lambda P: f(P) if S > 0 else f(P)[::-1]; spiegel = lambda P: w(P)
        for A, B in (((92, 490), (92, 716)), ((90, 800), (128, 905)), ((152, 934), (250, 1006))):
            q = [(cx-S*(cx-x), y) for x, y in (A, B)]; z0 = float(z(*A))*.5+float(z(*B))*.5; g.lijst(q[::-1] if S > 0 else q, lid, -z0-1, 0, N, 5)
        for v in ([(62, 708), (76, 712), (84, 728), (92, 730), (96, 745), (105, 764), (97, 784), (88, 798), (74, 808), (62, 804)], [(100, 900), (106, 892), (118, 898), (133, 899), (147, 912), (158, 926), (160, 958), (142, 966), (122, 964), (62, 1003), (62, 950), (94, 927)], [(232, 1014), (262, 1007), (290, 1012), (303, 1022), (315, 1040), (303, 1057), (283, 1069), (236, 1069), (240, 1046)]): q = Polygon([(cx-S*(cx-x), y) for x, y in v]); g.vlak(q, 34, 95, N); g.vlak(q, 34.8, .8, LEI)
        q = Polygon([(cx-S*(cx-x), y) for x, y in ((62, 552), (72, 560), (82, 566), (82, 578), (72, 584), (62, 591))]); g.vlak(q, 34, 80, N); g.vlak(q, 34.8, .8, LEI)
        for x, y in ((95, 752), (95, 774), (138, 907), (152, 926), (265, 1008), (290, 1014)): X = cx-S*(cx-x); g.b.d.append([N, 7, round(X, 1), round(g.H-y, 1), [6.4, -34, 6.4, float(round(z(X, y)))+6, 0, float(round(z(X, y)))+6, 0, -34]])
    g.lijst([(2*cx-298, 1019), (298, 1019)], lid, -float(z(cx, 1019))-1, 0, N, 5)


# ---- 3: Certosa te Pavia ----
def fig_3(g):
    c = (cx, cy) = (785.4, 594); a = 224; v = Polygon([(720, 565), (1009, 565), (1009, 816.4), (674, 816.4), (674, 778), (734, 778), (722, 735), (704, 722), (684, 663)]); K = Kruis(g, cx, cy, a, a, 160, 0, v); D = lijnen(B_75, '3', (655, 560, 1010, 818), None, .45, .4, dik=.1).intersection(v); K.vlak(v, 0, 5, WIT)
    d45 = lambda r, w0, w1: Polygon([(cx+r+w0*.7, cy+r-w0*.7), (cx+a+w0*.7, cy+a-w0*.7), (cx+a+w1*.7, cy+a-w1*.7), (cx+r+w1*.7, cy+r-w1*.7)]); hoek = Polygon([(785.4, 638), (929, 781), (560, 781), (642, 781)]).intersection(v); med = Point(785, 716).buffer(65.4); m2 = Point(915, 594).buffer(65); band = Polygon([(785.4, 601), (1003, 811), (674, 811), (674, 783), (934, 783), (785.4, 637), (735, 690), (700, 690)]).intersection(v)
    K.vlak(hoek.difference(med), .4, .4, GOUD); K.vlak(band, .4, .4, GE); K.vlak(Point(785, 716).buffer(44.6), .5, .5, WI); K.vlak(med.difference(Point(785, 716).buffer(45)), .4, .4, GOUD); rest = D
    roz = unary_union([Point(p).buffer(r) for r, P in ((13.4, ((785, 594), (785, 568), (760, 594), (811, 594), (785, 620))), (12, ((842, 675), (727, 677), (713, 798), (785, 798), (859, 798), (922, 798), (893, 723), (936, 767)))) for p in P])
    for w, m in ((roz, ROOD), (Point(785, 716).buffer(46), BR), (med, ROOD), (hoek, BLAUW), (band, GR), (m2, ROOD), (v, BR)): K.vlak([p for p in delen(rest.intersection(w)) if p.area > .4], 1.1, .6, m); rest = rest.difference(w)
    zs = K.diep
    for x, y, r in ((785, 594, 13), (785, 568, 12.4), (760, 594, 12.4), (811, 594, 12.4), (785, 620, 12.4), (702, 652, 12), (842, 675, 12), (727, 677, 12), (866, 651, 12), (713, 798, 12), (785, 798, 12), (859, 798, 12), (991, 593, 9), (991, 666, 9)): K.vlak(ring_v(x, y, r, r-2.6).intersection(v), 2, 1.6, GOUD)
    boogrib(g, c, (cx+a-3, cy+a-3), zs, [(-1.8, -2), (-1.8, 1.4), (0, 2.4), (1.8, 1.4), (1.8, -2)], GOUD, 24, .06, .97)
    K.muur('rechts', 5, 6, WIT, -.09, 1.); K.muur('onder', 5, 6, WIT, -.33, 1.); g.b.d.append([GOUD, 7, 1003, round(g.H-811, 1), [6.4, 4, 6.4, 0, 4.8, -2, 0, -2.6, 0, 4]])


# ---- 5: S. Anastasia te Verona ----
def lijn_y(P):
    """Een gebogen lijn y(x) of x(y) door punten, zonder knikken."""
    from scipy.interpolate import PchipInterpolator
    P = sorted(P); f = PchipInterpolator([p[0] for p in P], [p[1] for p in P], extrapolate=True); return lambda v: f(np.clip(v, P[0][0]-1, P[-1][0]+1))


def fig_5(g):
    cx, D0 = 358.2, 170.; L = lijnen(B_75, '5', (158, 1112, 558, 1512)); rx = lijn_y([(1090, 358.2), (1112, 344), (1160, 315), (1200, 291.6), (1250, 262), (1300, 236), (1350, 214.4), (1400, 197.6), (1450, 184.6), (1500, 175)]); ry = lijn_y([(0, 1500), (9.6, 1450), (22.6, 1400), (39.4, 1350), (61, 1300), (87, 1250), (116.6, 1200), (140, 1160), (169, 1112), (183.2, 1090)])
    by = lijn_y([(0, 1356), (18, 1357), (38, 1362.6), (78, 1379), (118, 1406), (148, 1437), (168, 1470), (183, 1500)]); e = lambda f, k: [(cx+k*x, float(f(x))) for x in np.linspace(0, 183, 40)]; boog = e(by, 1)[::-1]+e(by, -1)[1:]; top = Polygon([(170, 1112), (546.4, 1112), (546.4, 1500), (541, 1500)]+boog+[(175, 1500), (170, 1500)]).buffer(0)
    rib = [(u, float(ry(u)), D0*(1-u/183.2)) for u in np.linspace(2, 176, 40)]; Pm = [(cx+k*(183.2-u), y, d) for k in (-1, 1) for u, y, d in rib]+[(cx+k*x, float(by(x)), D0) for k in (-1, 1) for x in np.linspace(0, 160, 30)]
    kap = Polygon([(cx-(183.2-u), y) for u, y, _ in rib]+[(cx, 1084)]+[(cx+(183.2-u), y) for u, y, _ in rib[::-1]]+[(541, 1500), (175, 1500)]).buffer(0).intersection(top); midden = Schol.door(g, cx, 1240, Pm); zij = Schol.door(g, cx, 1300, [(cx+k*(183.2-u), y, d) for k in (-1, 1) for u, y, d in rib]+[(cx+k*x, y, d) for k in (-1, 1) for u, y, d in rib for x in (0, 100, 186)])
    bandv = unary_union([Polygon([(cx+k*(cx-float(rx(y))-w*(.55+.45*min(1, (1500-y)/250))), y) for w, r in ((23, range(1090, 1505, 10)), (-23, range(1500, 1085, -10))) for y in r]).buffer(0) for k in (-1, 1)])
    for Q, V in ((midden, kap), (zij, top.difference(kap))):
        Q.vlak(V, 0, 5, WIT); veld = V.buffer(-1).difference(bandv)
        for m, W in bont(L, veld.buffer(-.3), 95, 5).items(): Q.vlak([w for q in W for w in [q.intersection(veld)] if not w.is_empty], 1.6 if m == GR else 1, .8, m)
    h = math.hypot(183.2, D0)
    for k in (-1, 1):
        w = [round(float(v), 2) for y in list(range(1112, 1500, 12))+[1500] for v in ((183.2-(cx-float(rx(y))))/183.2*h, g.H-y)]; dx, dy = 183.2/h, D0/h
        for m, P in ((N, [(-25, -7), (-25, 2), (-22, 3), (-21, 5), (-19, 5), (-17, 3), (-15, 5), (-12.6, 9), (-9, 10), (-7, 9), (-6, 11), (-5, 15), (0, 18), (5, 15), (6, 11), (7, 9), (9, 10), (12.6, 9), (15, 5), (17, 3), (19, 5), (21, 5), (22, 3), (25, 2), (25, -7)]), (ROOD, [(-22, 2.4), (-21.2, 5.8), (-18.8, 5.8), (-17.4, 3)]), (ROOD, [(17.4, 3), (18.8, 5.8), (21.2, 5.8), (22, 2.4)]), (GOUD, [(-3, 15), (-2, 18), (2, 18), (3, 15)])): g.b.d.append([m, 4, w, 0, [round(float(v), 2) for b, u in P for v in (u, b)]]); u = g.b.d.pop(); g.b.d.append({'g': [u], 'm': [round(-k*dx, 5), round(-dy, 5), 0, round(cx+k*183.2, 2), round(-dy, 5), round(k*dx, 5), 0, D0, 0, 0, 1, 0]})
        x0, x1 = sorted((cx+k*186, cx+k*198)); g.vlak(box(x0, 1112, x1, 1508), 4, D0+14, N); g.lijst([((x0+x1)/2, 1508), ((x0+x1)/2, 1112)], 'r2+2 t4+2 r2-2', 4, 0, N)
    g.lijst(boog[::-1], 'r1+2 t2.4+1.6 r1+1 h2+2 r1-3', -D0+1, 0, N, 3); g.vlak(Polygon(boog+[(175, 1508), (541, 1508)]).buffer(0), -D0-4, 6, WIT)


# ---- 6: gewelf in den stijl der fransche Renaissance ----
def fig_6(g):
    S_ = Schol(g, 577.4, 1215, (74, 0, 0, -30/430**2, -44/285**2)); z = S_.z; vak = (566, 1134, 1010, 1506); D = lijnen(B_75, '6', vak); C = (1006, 1500); hoek = Point(1011, 1507).buffer(34.6)
    basis = box(577.4, 1194, 1004.4, 1497).union(Point(766, 1215).buffer(37.6)).difference(hoek); D = D.difference(box(577.4, 1212, 733, 1218.4).difference(box(626, 1200, 730, 1230))).difference(box(575, 1180, 579.4, 1512))
    S = unary_union([Polygon(p.exterior) for p in delen(D.buffer(.5)) if p.area > 30]).buffer(-.5); dichte = D.buffer(1.5).buffer(-1.5); V = basis.union(S.intersection(box(615, 1136, 733, 1215))).difference(hoek).intersection(box(577.4, 1130, 1004.4, 1497)); cel = .9; K = Klei((vak[0], vak[1], vak[2], vak[3]), cel); wit = V.difference(D.buffer(.05))
    gronden = [Point(p) for p in ((600, 1400), (590, 1320), (600, 1220), (850, 1280), (870, 1290), (700, 1450), (650, 1480), (750, 1485), (900, 1240), (990, 1300), (830, 1290), (720, 1330), (980, 1400), (700, 1330), (870, 1480), (940, 1490), (600, 1255))]; grond = unary_union([q for q in delen(V.difference(dichte)) if q.area > 4000 or any(q.contains(p) for p in gronden)]).buffer(.3)
    t = np.clip(K.masker(wit.difference(grond))/4.6, 0, 1); K.h = np.where(t > 0, 1.6+6.4*np.sqrt(1-(1-t)**2), .4)
    from scipy.ndimage import map_coordinates
    veld = nd.gaussian_filter(K.h, .55); hoog = lambda X, Y: map_coordinates(veld, [(Y-vak[1])/cel, (X-vak[0])/cel], order=1, mode='nearest'); vlies(g, V, S_, hoog)
    L = [((798, 1240), (997, 1473)), ((784, 1250), (981, 1486)), ((684, 1338), (975, 1481)), ((677, 1352), (977, 1500)), ((667, 1297), (738, 1233)), ((681, 1309), (752, 1246)), ((632, 1297), (577.4, 1241)), ((617, 1311), (577.4, 1268)), ((616, 1336), (577.4, 1355)), ((625, 1354), (577.4, 1377))]
    for p, q in L: boogrib(g, p, q, z, [(-3.4, -2), (-3.4, 3), (-2.4, 4), (-1.4, 4), (-1, 5.6), (0, 6.2), (1, 5.6), (1.4, 4), (2.4, 4), (3.4, 3), (3.4, -2)], WIT, max(4, int(math.dist(p, q)/16)))
    for x, y, R in ((766, 1215, 37), (650, 1327, 35.4)): zz = float(z(x, y)); g.b.d.append([WIT, 7, x, round(g.H-y, 1), [round(float(v), 1) for r, u in ((R, 4), (R, -4.6), (R-1, -6), (R-2.6, -6), (R-3.4, -4.6), (R-5, -4), (R-5.6, -2), (R-5.6, 4)) for v in (r, zz+u)]])
    for p, q, n in (((577.4, 1500), (977, 1500), 24), ((1006, 1198), (1006, 1473), 18)): boogrib(g, p, q, z, [(-4, -4), (-4, 2), (-3, 3), (-3, 5), (-2, 6.4), (-.6, 6.4), (0, 5), (1, 8), (3, 10), (4, 10), (4, -4)], WIT, n)
    q = hoek.intersection(box(900, 1400, 1009, 1504)); g.vlak(q, 20, 60, N)


@blad(B_75, 'Versiering van kruisgewelven', (-24, 14), 1569, -1)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1a, fig_1b, fig_1c, fig_2, fig_3, fig_4, fig_5, fig_6): f(g)
