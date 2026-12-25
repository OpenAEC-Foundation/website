"""Smeedwerk: krullen, ringen en bogen die precies op de lijnen van de plaat liggen.

Een hek bestaat uit gelijke vakken die vaak ook nog spiegelbeeldig zijn. Die herhalingen worden eerst op elkaar gelegd en
gemiddeld, zodat hobbels en gaatjes van de druk verdwijnen. Elke krul staat in de code met ongeveer zijn hart, straal en
draaiing; die getallen schuiven daarna tot de lijn midden op de inkt van dat schone vak ligt. De uitkomst staat vast in
smeedwerk/<blad>.json, zodat de bouw zonder de foto's kan."""
import functools
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.interpolate import CubicSpline
from scipy.optimize import minimize
from gevel import *

MAP = Path(__file__).with_name('smeedwerk'); FO, F = 2, 4               # beeldpunten per millimeter plaat: de foto en het gemiddelde vak


def foto(blad_, vak, rand=6):
    f = Path(os.environ.get('GUGEL_KIJK', '-'))/f'foto/{blad_}.webp'
    if not f.exists(): raise SystemExit(f'{blad_}: dit smeedwerk staat nog niet in {MAP.name}; bouw met GUGEL_KIJK en de foto van de plaat')
    a = np.asarray(Image.open(f).convert('L')).astype(np.float32)/255; x0, y0, x1, y1 = (int(round(v*FO)) for v in (vak[0]-rand, vak[1]-rand, vak[2]+rand, vak[3]+rand)); return 1-np.pad(a, 40, constant_values=1.)[y0+40:y1+40, x0+40:x1+40]


def recht(a, zoek=.02):
    """De scheefstand van de afdruk: hoeveel x verloopt met y en y met x."""
    r = []
    for b in (a, a.T):
        n, m = b.shape; best = (0, 0.); o = int(n*zoek+2)
        for k in np.linspace(-zoek, zoek, 41):
            s = np.zeros(m+2*o)
            for y in range(0, n, 2): d = int(round(k*(y-n/2)))+o; s[d:d+m] += b[y]
            best = max(best, (float((s**2).sum()), k))
        r.append(float(best[1]))
    return r


class Hek:
    """Een figuur op de plaat, rechtgezet. Maten in millimeters van de plaat."""
    def __init__(s, blad_, vak, scheef_=None):
        a = foto(blad_, vak); s.vak = vak; s.k = scheef_ or recht(a); s.a = nd.spline_filter(a, 3); s.c = ((vak[0]+vak[2])/2, (vak[1]+vak[3])/2)

    def cel(s, x0, y0, x1, y1, dx=0., dy=0., om=False, op=False, rand=2., F=F):
        n, m = int(round((x1-x0+2*rand)*F)), int(round((y1-y0+2*rand)*F)); X, Y = np.meshgrid(x0-rand+(np.arange(n)+.5)/F, y0-rand+(np.arange(m)+.5)/F)
        if om: X = x0+x1-X
        if op: Y = y0+y1-Y
        X, Y = X+dx, Y+dy; U, V = X-s.c[0], Y-s.c[1]; return np.clip(nd.map_coordinates(s.a, [(Y-s.k[1]*U-s.vak[1]+6)*FO-.5, (X-s.k[0]*V-s.vak[0]+6)*FO-.5], order=3, prefilter=False, mode='constant'), 0, 1)

    def gemiddeld(s, cellen, vak, om=False, op=False, zoek=2.):
        """Leg alle herhalingen op elkaar: (dx, dy[, gespiegeld om de staande as[, om de liggende]])."""
        V = [(c[0], c[1], m, n) for c in cellen for m in ((False, True) if om else (len(c) > 2 and bool(c[2]),)) for n in ((False, True) if op else (len(c) > 3 and bool(c[3]),))]; schuif = [(0., 0.)]*len(V); beeld = lambda i, a, b, f=F: s.cel(*vak, V[i][0]+(-a if V[i][2] else a), V[i][1]+(-b if V[i][3] else b), V[i][2], V[i][3], F=f); ref = beeld(0, 0, 0, 2)
        if len(V) == 1: return beeld(0, 0, 0)
        for bereik, stap in ((zoek, 1.), (1., .5), (.5, .25)):
            ref = nd.gaussian_filter(ref, .8); R = np.arange(-bereik, bereik+.01, stap); schuif = [max((float((beeld(i, u, v, 2)*ref).sum()), -abs(u)-abs(v), u, v) for u in a+R for v in b+R)[2:] for i, (a, b) in enumerate(schuif)]; g = np.mean(schuif, 0)
            schuif = [(a-g[0]*om, b-g[1]*op) for a, b in schuif]; ref = np.mean([beeld(i, *q, 2) for i, q in enumerate(schuif)], 0)        # de spiegelas blijft in het midden van het vak
        return np.mean([beeld(i, *q) for i, q in enumerate(schuif)], 0)


# ---- De vormen: een letter met getallen ----
def rol_(x, y, r, kant, begin, slag, kern=.2):
    """Een voluut van buiten naar binnen: hart, straal, draairichting (1 is met de klok mee), beginhoek (0 rechts, 90 boven) en het aantal slagen."""
    n = max(10, int(abs(slag)*26)); return [(x+q*math.cos(a), y-q*math.sin(a)) for i in range(n+1) for t in [i/n] for q in [r*(kern+(1-kern)*(1-t)**1.15)] for a in [math.radians(begin-kant*360*slag*t)]]


def brug(p, a, q, b, h, n=14):
    """Een vloeiende verbinding van p (richting a) naar q (aankomst in richting b)."""
    L = math.dist(p, q)*h; p1, q1 = (p[0]+a[0]*L, p[1]+a[1]*L), (q[0]-b[0]*L, q[1]-b[1]*L); return [tuple((1-t)**3*p[k]+3*(1-t)**2*t*p1[k]+3*(1-t)*t*t*q1[k]+t**3*q[k] for k in (0, 1)) for t in (i/n for i in range(1, n))]


def kant_(p, q): L = math.dist(p, q) or 1.; return (q[0]-p[0])/L, (q[1]-p[1])/L


def vloei_(p, n=8):
    """Een vloeiende lijn door de punten; door drie punten een flauwe boog."""
    q = np.array(p, float)
    if len(q) < 3: return [tuple(q[0]+(q[-1]-q[0])*i/n) for i in range(n+1)]
    t = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T)+1e-6)]; return [tuple(v) for v in CubicSpline(t, q)(np.linspace(0, t[-1], n*(len(q)-1)+1))]


def lijn(soort, v):
    """De punten van een vorm. K: krul met krul (hart, straal, kant, begin, slag, twee keer, en de spanning van het tussenstuk); A: aanloop door punten naar een krul; V: vloeiende lijn door punten; C: ring; B: boog."""
    if soort == 'K': a, b = rol_(*v[:6]), rol_(*v[6:12]); return a[::-1]+brug(a[0], kant_(a[1], a[0]), b[0], kant_(b[0], b[1]), v[12])+b
    if soort == 'A': b = rol_(*v[:6]); p = [tuple(v[i:i+2]) for i in range(6, len(v), 2)]; w = vloei_(p) if len(p) > 1 else p; r = kant_(w[-2], w[-1]) if len(w) > 1 else kant_(w[-1], b[0]); return w+brug(w[-1], r, b[0], kant_(b[0], b[1]), .36)+b
    if soort == 'V': return vloei_([tuple(v[i:i+2]) for i in range(0, len(v), 2)])
    if soort == 'C': n = max(20, int(12*math.sqrt(v[2]))); return [(v[0]+v[2]*math.cos(2*math.pi*i/n), v[1]-v[2]*math.sin(2*math.pi*i/n)) for i in range(n+1)]
    if soort == 'B': n = max(6, int(abs(v[4]-v[3])/8)); return [(v[0]+v[2]*math.cos(math.radians(v[3]+(v[4]-v[3])*i/n)), v[1]-v[2]*math.sin(math.radians(v[3]+(v[4]-v[3])*i/n))) for i in range(n+1)]


def ruimte(soort, v):
    """Hoever elk getal mag schuiven."""
    k = [1.2, 1.2, .9, 0, 26, .14]
    return {'K': [*k, *k, .12], 'A': k+[1.]*(len(v)-6), 'V': [1.]*len(v), 'C': [1.2]*3, 'B': [1.2, 1.2, 1.2, 9, 9]}[soort]


@functools.lru_cache(None)
def bestand(blad_): f = MAP/f'{blad_}.json'; return json.loads(f.read_text(encoding='utf-8')) if f.exists() else {}


def gelijkmatig(w, d=.3):
    q = np.array(w); s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; t = np.linspace(0, s[-1], max(8, int(s[-1]/d))); return np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1])


def passen(blad_, naam, vak, cel, vormen, cellen=((0, 0),), om=False, op=False, bars=(), kijk=None):
    """Schuif elke vorm op de inkt van het gemiddelde vak. Staven (`bars`) tellen niet mee, want daar gaat de krul achter langs."""
    alle = bestand(blad_); sleutel = json.dumps([vak, cel, [list(c) for c in cellen], om, op, [list(b) for b in bars], vormen])
    if alle.get(naam, {}).get('eis') != sleutel or kijk is not None:
        h = Hek(blad_, vak); a = h.gemiddeld(list(cellen), cel, om, op); x0, y0 = cel[0]-2, cel[1]-2; vrij = np.ones(a.shape, np.float32)
        for q in bars: i, j, k, l = ((q[0]-x0)*F, (q[1]-y0)*F, (q[2]-x0)*F, (q[3]-y0)*F); vrij[max(0, int(j)):int(l)+1, max(0, int(i)):int(k)+1] = 0
        a = a+.8*(a-nd.gaussian_filter(a, .8*F)); uit = []
        for soort, *v in vormen:
            v = np.array(v, float); m = np.array(ruimte(soort, v)); los = np.nonzero(m)[0]; p = v.copy()
            for sigma in (.7, .3):
                b = nd.gaussian_filter(a, sigma*F); start = p.copy()

                def fout(z):
                    q = v.copy(); q[los] = v[los]+z*m[los]; X, Y = gelijkmatig(lijn(soort, q)); c = [(Y-y0)*F-.5, (X-x0)*F-.5]; w = nd.map_coordinates(vrij, c, order=1, mode='constant'); i = nd.map_coordinates(b, c, order=1, mode='constant'); return -float((i*w).sum()/max(6., w.sum()))+.022*float((z**2).sum())
                r = minimize(fout, (start[los]-v[los])/m[los], method='Powell', options={'maxiter': 14, 'xtol': .01, 'ftol': 1e-4}, bounds=[(-1.6, 1.6)]*len(los)); p[los] = v[los]+r.x*m[los]
            uit.append([soort, *(round(float(q), 2) for q in p), ]); kijk is not None and kijk.append((soort, v, p, -fout((p[los]-v[los])/m[los])))
        alle[naam] = {'eis': sleutel, 'v': uit}; MAP.mkdir(exist_ok=True); (MAP/f'{blad_}.json').write_text(json.dumps(alle, separators=(',', ':'))+'\n', encoding='utf-8', newline='\n')
    return [(q[0], q[1:]) for q in alle[naam]['v']]


def openingen(blad_, naam, vak, cel, reeks, veld, niveau=.5, klein=.8):
    """De gaten in een dicht vlechtwerk: het gemiddelde vak (reeks: dx, dy, gespiegeld) over het hele veld herhaald, en daarvan de witte stukken als omtrek."""
    alle = bestand(blad_); sleutel = json.dumps([vak, cel, [list(c) for c in reeks], list(veld), niveau])
    if alle.get(naam, {}).get('eis') != sleutel:
        from skimage.measure import find_contours
        h = Hek(blad_, vak); a = h.gemiddeld(list(reeks), cel); r = 2*F; n, m = int(round((veld[2]-veld[0])*F)), int(round((veld[3]-veld[1])*F)); vol, gew = np.zeros((m, n)), np.full((m, n), 1e-6); X, Y = np.meshgrid(veld[0]+(np.arange(n)+.5)/F, veld[1]+(np.arange(m)+.5)/F)
        for dx, dy, om in reeks:
            U, V = X-dx-cel[0], Y-dy-cel[1]; b_, d_ = cel[2]-cel[0], cel[3]-cel[1]; U = b_-U if om else U; w = np.clip(1.5-np.maximum(np.maximum(-U, U-b_), np.maximum(-V, V-d_)), 0, 3)/3; vol += w*nd.map_coordinates(a, [(V+2)*F-.5, (U+2)*F-.5], order=1, mode='nearest'); gew += w
        q = np.pad(nd.gaussian_filter(vol/gew, .5), 1, constant_values=1.); uit = []
        for c in find_contours(q, niveau):
            p = Polygon([(veld[0]+(x-.5)/F, veld[1]+(y-.5)/F) for y, x in c]) if len(c) > 8 else None
            if p is None or p.area < klein or not math.dist(c[0], c[-1]) < 1e-6 or q[tuple(int(round(v)) for v in (p.representative_point().y*F-veld[1]*F+.5, p.representative_point().x*F-veld[0]*F+.5))] > niveau: continue
            p = p.buffer(.25).buffer(-.5).buffer(.25).simplify(.06); uit += [[round(v, 2) for xy in list(e.exterior.coords)[:-1] for v in xy] for e in (p.geoms if hasattr(p, 'geoms') else [p]) if e.area > klein]
        alle[naam] = {'eis': sleutel, 'v': uit}; MAP.mkdir(exist_ok=True); (MAP/f'{blad_}.json').write_text(json.dumps(alle, separators=(',', ':'))+'\n', encoding='utf-8', newline='\n')
    return [Polygon(list(zip(v[::2], v[1::2]))) for v in alle[naam]['v']]


def lijnwerk(blad_, naam, veld, niveau=.5, klein=.6, dik=0., steun=.06, sluit=.4, cellen=((0, 0),), om=False, op=False):
    """Eenmalig getekend smeedwerk: alle donkere lijnen in `veld` als vlakken met gaten, zonder losse spikkels kleiner dan `klein` mm2; `dik` maakt dunne lijnen aan beide kanten zoveel mm dikker, `sluit` dicht onderbrekingen tot tweemaal die maat. Met `cellen`, `om` en `op` worden herhalingen en spiegelbeelden eerst gemiddeld, zoals bij `passen`."""
    alle = bestand(blad_); C_ = [list(c) for c in cellen]; vast = C_ == [[0, 0]] and not om and not op; sleutel = json.dumps(['lijn', list(veld), niveau, klein, dik, steun, sluit]+([] if vast else [C_, om, op]))
    if alle.get(naam, {}).get('eis') != sleutel:
        from skimage.measure import find_contours
        from shapely.ops import unary_union
        X, Y = [c[0] for c in C_], [c[1] for c in C_]; h = Hek(blad_, (veld[0]-4+min(X), veld[1]-4+min(Y), veld[2]+4+max(X), veld[3]+4+max(Y))); a = h.gemiddeld([(0, 0, 0)] if vast else C_, veld, om, op); n, m = int(round((veld[2]-veld[0])*F)), int(round((veld[3]-veld[1])*F)); r = int(2*F); q = np.pad(nd.gaussian_filter(a, .5)[r:r+m, r:r+n], 1, constant_values=0.); vol = Polygon()
        for c in sorted((c for c in find_contours(q, niveau) if len(c) > 5), key=len, reverse=True):
            d = Polygon([(veld[0]+(x-.5)/F, veld[1]+(y-.5)/F) for y, x in c]).buffer(0); vol = vol.symmetric_difference(d)
        vol = unary_union([d.buffer(dik) for d in (vol.geoms if hasattr(vol, 'geoms') else [vol]) if d.area > klein]).buffer(sluit).buffer(-sluit).simplify(steun); D = [d for d in (vol.geoms if hasattr(vol, 'geoms') else [vol]) if d.area > klein*2]
        alle[naam] = {'eis': sleutel, 'v': [[[round(v, 2) for xy in list(e.coords)[:-1] for v in xy] for e in (d.exterior, *(i for i in d.interiors if Polygon(i).area > .25))] for d in D]}; MAP.mkdir(exist_ok=True); (MAP/f'{blad_}.json').write_text(json.dumps(alle, separators=(',', ':'))+'\n', encoding='utf-8', newline='\n')
    p = lambda v: list(zip(v[::2], v[1::2])); return [Polygon(p(d[0]), [p(i) for i in d[1:]]).buffer(0) for d in alle[naam]['v']]
