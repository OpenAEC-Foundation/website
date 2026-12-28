"""Herken wat er op een gescande tekening staat en teken het opnieuw met echte
tekenobjecten: doorgaande lijnen, stippellijnen met een streeppatroon, cirkelbogen,
arceringen als vlak met een patroon en zwarte vlakken.

Alles wat geen object wordt, houdt precies de vorm van de inkt. Zo valt er niets weg.
"""
import math
import os
import tempfile
from collections import defaultdict

os.environ.setdefault('NUMBA_CACHE_DIR', os.path.join(tempfile.gettempdir(), 'boekherken'))
import numpy as np
from numba import njit
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.spatial import cKDTree
from shapely.geometry import LineString, MultiPoint, Polygon
from shapely.ops import unary_union
from skimage.measure import find_contours
from skimage.morphology import disk, skeletonize

from boeklijnen import UP, areas_of, chain, ink_of, simplify, trace

PENS = {1.1: 2.1, 1.8: 3, 3: 4.3, 5: 99}
pen = lambda width: next(p for p, top in PENS.items() if width < top)


class Line:
    __slots__ = 'a', 'b', 'w', 'dash', 'n'

    def __init__(self, a, b, w, dash=None, n=1):
        self.a, self.b, self.w, self.dash, self.n = np.asarray(a, float), np.asarray(b, float), w, dash, n

    @property
    def len(self):
        return math.hypot(*(self.b-self.a))

    @property
    def dir(self):
        d = self.b-self.a; n = math.hypot(*d)
        return d/n if n > 1e-9 else np.array([1., 0.])


# ---- losse stukken: recht, boog of vrij -------------------------------------------------

def fit_line(p):
    c = p.mean(0); u, s, v = np.linalg.svd(p-c, full_matrices=False)
    d = v[0]; t = (p-c)@d; off = np.abs((p-c)@np.array([-d[1], d[0]]))
    if t[0] > t[-1]:
        d = -d; t = -t
    return c+d*t.min(), c+d*t.max(), off.max(), (t[-1]-t[0])/max(1e-9, np.hypot(*np.diff(p, axis=0).T).sum())


def fit_arc(p):
    """Cirkel door de punten: middelpunt, straal, afwijking, begin- en draaihoek."""
    x, y = (p-p.mean(0)).T; A = np.c_[2*x, 2*y, np.ones(len(p))]
    sol, *_ = np.linalg.lstsq(A, x*x+y*y, rcond=None)
    r = math.sqrt(max(1e-9, sol[2]+sol[0]**2+sol[1]**2)); c = sol[:2]+p.mean(0)
    off = np.abs(np.hypot(*(p-c).T)-r).max()
    a = np.unwrap(np.arctan2(p[:, 1]-c[1], p[:, 0]-c[0]))
    back = np.diff(a); turn = a[-1]-a[0]
    steady = abs(turn)/max(1e-9, np.abs(back).sum())
    return c, r, off, a[0], turn, steady


def pieces(p, tol=.75):
    """Verdeel een gevolgd pad in rechte stukken, bogen en vrije stukken."""
    def kind(q):
        if len(q) < 3:
            return 'L', None
        a, b, off, straight = fit_line(q)
        if off <= tol and straight > .85:
            return 'L', None
        if len(q) >= 14:
            c, r, off, a0, turn, steady = fit_arc(q)
            long = np.hypot(*np.diff(q, axis=0).T).sum()
            if off <= min(tol*(1 if long < 60 else 1.35), .32+.014*r) and 2 < r < 2500 and abs(turn) > .3 and steady > .9:
                return 'A', (c, r, a0, turn)
        return None, None
    def split(i, j, depth=0):
        q = p[i:j+1]; k, info = kind(q)
        if k or j-i < 6 or depth > 14:
            return [(i, j, k or 'L', info)]
        cut = simplify(q, .01)[1:-1] if len(q) < 4 else None
        d = q[-1]-q[0]; n = float(d@d)
        at = np.clip((q-q[0])@d/n, 0, 1) if n > 4 else np.zeros(len(q))
        far = int(np.hypot(*(q-q[0]-np.outer(at, d)).T).argmax()); far = min(max(far, 2), len(q)-3)
        return split(i, i+far, depth+1)+split(i+far, j, depth+1)
    parts = split(0, len(p)-1)
    # Voeg buren samen zolang ze samen één lijn of één boog zijn.
    going = True
    while going and len(parts) > 1:
        going = False
        for k in range(len(parts)-1):
            i, j = parts[k][0], parts[k+1][1]; t, info = kind(p[i:j+1])
            if t:
                parts[k:k+2] = [(i, j, t, info)]; going = True; break
    return [(p[i:j+1], t, info) for i, j, t, info in parts]


# ---- rechte lijnen rechtstreeks uit de inkt -------------------------------------------------

DIRS = np.array([[math.cos(k*math.pi/120), math.sin(k*math.pi/120)] for k in range(120)])


@njit(cache=True)
def reach_of(ink, ys, xs, dirs, hop):
    """Per punt de richting waarin de inkt het langst rechtdoor loopt, en hoe ver."""
    h, w = ink.shape; out = np.zeros((len(ys), 4), np.float32)
    for i in range(len(ys)):
        for k in range(len(dirs)):
            dx, dy = dirs[k]; ends = [0, 0]
            for side in (0, 1):
                sx, sy = (dx, dy) if side else (-dx, -dy); miss = 0; t = 0
                while t < 4000:
                    t += 1; x = int(xs[i]+sx*t+.5); y = int(ys[i]+sy*t+.5)
                    if x < 0 or y < 0 or x >= w or y >= h:
                        break
                    if ink[y, x]:
                        ends[side] = t; miss = 0
                    else:
                        miss += 1
                        if miss > hop:
                            break
            if ends[0]+ends[1] > out[i, 0]:
                out[i] = (ends[0]+ends[1], k, ends[0], ends[1])
    return out


@njit(cache=True)
def _fit(t, o, n):
    st = so = stt = sto = 0.
    for i in range(n):
        st += t[i]; so += o[i]
    st /= n; so /= n
    for i in range(n):
        stt += (t[i]-st)**2; sto += (t[i]-st)*(o[i]-so)
    k = sto/stt if stt > 0 else 0.
    return k, so-k*st


@njit(cache=True)
def _bow(t, o, n):
    """Kromming: coëfficiënt van t² na het wegnemen van de rechte lijn."""
    if n < 5:
        return 0.
    k, c = _fit(t, o, n); m = 0.
    for i in range(n):
        m += t[i]
    m /= n; s2 = s3 = 0.
    for i in range(n):
        s2 += (t[i]-m)**2; s3 += (t[i]-m)**3
    q = s2/n; r = s3/s2 if s2 > 0 else 0.; up = down = 0.
    for i in range(n):
        z = (t[i]-m)**2-r*(t[i]-m)-q; up += z*(o[i]-k*t[i]-c); down += z*z
    return up/down if down > 0 else 0.


@njit(cache=True)
def _straight(left, wide, ys, xs, far, order, dirs, least, up):
    h, w = left.shape; out = []; T = np.zeros(200000); O = np.zeros(200000); Y = np.zeros(200000, np.int64); X = np.zeros(200000, np.int64); U = np.zeros(200000); V = np.zeros(200000)
    for i in order:
        size = far[i, 0]
        if size < least*up:
            break
        if not left[ys[i], xs[i]]:
            continue
        dx, dy = dirs[int(far[i, 1])]; ax, ay = xs[i]-dx*far[i, 2], ys[i]-dy*far[i, 2]; bx, by = xs[i]+dx*far[i, 3], ys[i]+dy*far[i, 3]
        r = max(1.5, wide[ys[i], xs[i]])+2.2; good = True; cover = 0; n = 0; rows = 0; lo = hi = 0.; share = 0.
        for turn in range(2):
            size = math.hypot(bx-ax, by-ay)
            if size < 4:
                good = False; break
            dx, dy = (bx-ax)/size, (by-ay)/size; n = 0; R = int(r)+1
            for t in range(int(size)+1):
                for o in range(-R, R+1):
                    if abs(o) > r:
                        continue
                    x = int(math.floor(ax+dx*t-dy*o+.5)); y = int(math.floor(ay+dy*t+dx*o+.5))
                    if 0 <= x < w and 0 <= y < h and left[y, x] and n < 199999:
                        T[n] = t; O[n] = o; Y[n] = y; X[n] = x; n += 1
            if n < .5*size or n < 6:
                good = False; break
            k, c = _fit(T, O, n); res = np.empty(n)
            for q in range(n):
                res[q] = abs(O[q]-k*T[q]-c)
            top = max(1.2, 2.5*np.median(res)); rows = 0; cover = 0; last = -1.
            for q in range(n):
                if res[q] <= top:
                    U[rows] = T[q]; V[rows] = O[q]; rows += 1
                    if T[q] != last:
                        cover += 1; last = T[q]
            if rows < 6:
                good = False; break
            share = rows/n; k, c = _fit(U, V, rows); lo, hi = U[0], U[rows-1]; oa, ob = k*lo+c, k*hi+c
            nx, ny = ax+dx*lo-dy*oa, ay+dy*lo+dx*oa; bx, by = ax+dx*hi-dy*ob, ay+dy*hi+dx*ob; ax, ay = nx, ny
        if not good:
            continue
        size = math.hypot(bx-ax, by-ay)
        if size < least*up or cover < (.55 if size < 20*up else .72)*(hi-lo) or share < .7:
            continue
        # Een koorde van een cirkel past ook in de inkt; die verraadt zich door de kromming.
        rows = 0
        for q in range(n):
            if lo+up < T[q] < hi-up:
                U[rows] = T[q]; V[rows] = O[q]; rows += 1
        if rows > 5 and abs(_bow(U, V, rows))*(hi-lo)**2/4 > .3*up+.004*size:
            continue
        wd = np.empty(int(size)+1)
        for t in range(int(size)+1):
            x = min(w-1, max(0, int(round(ax+(bx-ax)*t/size)))); y = min(h-1, max(0, int(round(ay+(by-ay)*t/size)))); wd[t] = wide[y, x]
        half = np.median(wd)
        if size < 2.6*half:
            continue
        out.append((ax, ay, bx, by, half))
        for q in range(n):
            left[Y[q], X[q]] = False
    return out


def straight(ink, skel, wide, least=6.):
    """Neem steeds de langste rechte lijn uit het skelet. Wat overblijft is krom of klein."""
    ys, xs = np.nonzero(skel); left = skel.copy()
    if not len(ys):
        return [], left
    far = reach_of(ink, ys, xs, DIRS, 2)
    out = _straight(left, wide.astype(np.float64), ys, xs, far, np.argsort(-far[:, 0], kind='stable'), DIRS, least, UP) if far[:, 0].max() >= least*UP else []
    return [Line(np.array([a, b])/UP+.5/UP, np.array([c, d])/UP+.5/UP, max(.6, (2*v-1)/UP)) for a, b, c, d, v in out], left


# ---- lijnen in elkaars verlengde ---------------------------------------------------------

def gather(lines, reach, solid_gap):
    """Maak van stukken op één lijn één lijn. reach: hoe ver buiten de lijn, in beeldpunten."""
    todo = sorted(lines, key=lambda l: -l.len); used = [False]*len(todo); out = []
    if not todo:
        return out
    A, B = np.array([l.a for l in todo]), np.array([l.b for l in todo]); L = np.hypot(*(B-A).T)
    U = (B-A)/np.maximum(L, 1e-9)[:, None]; alive = np.ones(len(todo), bool)
    for i, l in enumerate(todo):
        if not alive[i]:
            continue
        alive[i] = False
        a, b, w, wt = l.a, l.b, l.w*l.len, l.len
        if l.len >= 4:
            for _ in range(60):
                d = b-a; n = math.hypot(*d); d = d/n; m = np.array([-d[1], d[0]])
                oa, ob = (A-a)@m, (B-a)@m; ta, tb = (A-a)@d, (B-a)@d
                lo, hi = np.minimum(ta, tb), np.maximum(ta, tb)
                slack = min(reach, .45+n*.05)
                ok = alive & (np.abs(oa) < slack) & (np.abs(ob) < slack) & (lo < n+solid_gap) & (hi > -solid_gap)
                ok &= (np.abs(U@d) > .93) | (L < 2.5)
                if not ok.any():
                    break
                ids = np.flatnonzero(ok); alive[ids] = False
                w += (np.array([todo[k].w for k in ids])*L[ids]).sum(); wt += L[ids].sum()
                # Opnieuw door alle punten, zwaarder naarmate een stuk langer is.
                pts = np.r_[[a, b], A[ids], B[ids]]; g = np.r_[n, n, L[ids], L[ids]]+.1
                c = (pts*g[:, None]).sum(0)/g.sum(); q = (pts-c)*np.sqrt(g)[:, None]
                v = np.linalg.svd(q, full_matrices=False)[2][0]; v = v if v@d > 0 else -v
                t = (pts-c)@v; a, b = c+v*t.min(), c+v*t.max()
        out.append(Line(a, b, w/max(wt, 1e-9)))
    return out


def dashes(lines, dots, ink):
    """Zoek reeksen streepjes (en punten) op één lijn: stippellijn of streep-stip-lijn."""
    items = [l for l in lines]+[Line(p, p, w) for p, w in dots]
    M = np.array([(l.a+l.b)/2 for l in items]) if items else np.zeros((0, 2)); L = np.array([l.len for l in items])
    A, B = (np.array([getattr(l, k) for l in items]) if items else M for k in 'ab')
    free = np.ones(len(items), bool); made = []
    for i in np.argsort(-L):
        if not free[i] or L[i] < 3.5 or L[i] > 90:
            continue
        a, d = items[i].a, items[i].dir; m = np.array([-d[1], d[0]])
        for _ in range(3):
            oa, ob = np.abs((A-a)@m), np.abs((B-a)@m); t = np.c_[(A-a)@d, (B-a)@d]; lo, hi = t.min(1), t.max(1)
            near = np.abs((M-a)@d)
            ok = free & (oa < 1.4+near*.012) & (ob < 1.4+near*.012) & (L < 120)
            ids = np.flatnonzero(ok); ids = ids[np.argsort(lo[ids])]
            k = int(np.flatnonzero(ids == i)[0]) if i in ids else None
            if k is None:
                break
            run = [i]
            for step in (1, -1):
                j, edge = k+step, (hi[i] if step > 0 else lo[i])
                while 0 <= j < len(ids):
                    q = ids[j]; gap = lo[q]-edge if step > 0 else edge-hi[q]
                    if gap > 13 or L[q] > 2.6*L[i]:
                        break
                    if gap > .4:
                        run.append(q); edge = hi[q] if step > 0 else lo[q]
                    j += step
            # Een doorgaand stuk aan het eind van een stippellijn hoort niet bij het patroon.
            if len(run) < 3 or np.mean(L[run] >= .5*L[i]) < .35:
                break
            pts = np.r_[A[run], B[run]]; c = pts.mean(0); v = np.linalg.svd(pts-c, full_matrices=False)[2][0]
            d = v if v@d > 0 else -v; a = c; m = np.array([-d[1], d[0]])
        else:
            run = sorted(run, key=lambda q: lo[q]); t = np.c_[(A[run]-a)@d, (B[run]-a)@d]; lo2, hi2 = t.min(1), t.max(1)
            size, gap = hi2-lo2, lo2[1:]-hi2[:-1]
            if np.abs(np.r_[(A[run]-a)@m, (B[run]-a)@m]).max() > 1.9:
                continue
            big = size > .42*np.percentile(size, 85); long, short = size[big], size[~big]
            g = float(np.median(gap)); even = np.abs(gap-g).mean()/max(g, 1)
            whole = float(np.median(long))
            dash = None
            # Is er in de onderbrekingen echt papier te zien?
            real = []
            for x0, x1 in zip(hi2[:-1], lo2[1:]):
                q = np.rint((a+d*np.linspace(x0+.3*(x1-x0), x1-.3*(x1-x0), 5)[:, None])*UP-.5).astype(int)
                q = np.clip(q, 1, [ink.shape[1]-2, ink.shape[0]-2])
                real.append(np.mean([ink[y-1:y+2, x-1:x+2].any() for x, y in q]) < .5)
            regular = len(short) >= .5*len(long) and even < .6
            if np.mean(real) < .6 or whole > 9 and not regular and g < max(1.4, .09*whole) or whole > 25 and not regular and g < .16*whole:
                # Een doorgaande lijn die op de scan hapert.
                free[run] = False
                made.append(Line(a+d*lo2.min(), a+d*hi2.max(), float(np.median([items[q].w for q in run]))))
                continue
            if len(short) >= 1 and len(long) >= (2 if whole < 25 else 3) and len(short) >= .3*len(long) and even < .6:
                dash = [whole, g, max(.1, float(np.median(short))), g]
            elif len(long) >= 4 and whole < 30 and even < (.55 if len(long) < 6 else .8) and np.abs(long-whole).mean()/whole < (.5 if len(long) < 6 else .65) and g > 1.1:
                dash = [whole, g]
            elif len(long) >= 3 and whole < 30 and even < .35 and np.abs(long-whole).mean()/whole < .3 and g > 1.6:
                dash = [whole, g]
            if dash and dash[0] < 80:
                free[run] = False
                made.append(Line(a+d*lo2.min(), a+d*hi2.max(), float(np.median([items[q].w for q in run])), dash, len(run)))
    n = len(lines)
    return [l for k, l in enumerate(lines) if free[k]], [d for k, d in enumerate(dots) if free[n+k]], made


# ---- arcering ----------------------------------------------------------------------------

def hatches(lines):
    """Evenwijdige streepjes op vaste afstand vormen samen één gearceerd vlak."""
    deg = np.array([math.degrees(math.atan2(*l.dir[::-1])) % 180 for l in lines]); L = np.array([l.len for l in lines])
    free = np.ones(len(lines), bool); found = []
    off_axis = np.minimum(deg % 90, 90-deg % 90)
    cand = (L > 2.2) & (L < 170)
    for _ in range(14):
        ids = np.flatnonzero(free & cand & (off_axis > 14))
        if len(ids) < 5:
            break
        # De sterkste richting die nog over is.
        hist = np.bincount((deg[ids]).astype(int) % 180, minlength=180).astype(float)
        wide = sum(np.roll(hist, k) for k in range(-6, 7)); top = int(wide.argmax())
        if wide[top] < 5:
            break
        near = np.abs((deg-top+90) % 180-90)
        ids = np.flatnonzero(free & cand & (near < 13+np.minimum(12, 40/np.maximum(L, 1))) & (off_axis > 8))
        mid = math.radians(top+float(np.median((deg[ids]-top+90) % 180-90)))
        d = np.array([math.cos(mid), math.sin(mid)]); m = np.array([-d[1], d[0]])
        A, B = np.array([lines[k].a for k in ids]), np.array([lines[k].b for k in ids])
        t = np.c_[A@d, B@d]; lo, hi = t.min(1), t.max(1); v = ((A+B)/2)@m
        tree = cKDTree(np.c_[v, (lo+hi)/2]); up = [[] for _ in ids]; links = []
        for i in range(len(ids)):
            best = None
            for j in tree.query_ball_point([v[i], (lo[i]+hi[i])/2], 90):
                dv = v[j]-v[i]
                if not 1.3 < dv < 11:
                    continue
                over = min(hi[i], hi[j])-max(lo[i], lo[j]); least = min(hi[i]-lo[i], hi[j]-lo[j])
                if over > .3*least and over > .8 or over > -.8 and least < 6 and dv < 5:
                    if best is None or dv < best[0]:
                        best = dv, j
            if best:
                links.append((i, best[1], best[0]))
        parent = list(range(len(ids)))
        def root(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]; i = parent[i]
            return i
        for i, j, _ in links:
            parent[root(i)] = root(j)
        groups = defaultdict(list)
        for i, j, dv in links:
            groups[root(i)].append((i, j, dv))
        hit = False
        for g in groups.values():
            members = {i for x in g for i in x[:2]}
            step = np.array([dv for _, _, dv in g]); s = float(np.median(step))
            if len(members) < 5:
                continue
            good = [(i, j) for i, j, dv in g if dv < 1.9*s+.6]
            if len(good) < 4 or np.abs(step-s).mean()/s > .55:
                continue
            seg = lambda i: [tuple(A[i]), tuple(B[i])]
            area = unary_union([MultiPoint(seg(i)+seg(j)).convex_hull.buffer(.35) for i, j in good]).buffer(s*.8, join_style=2).buffer(-s*.8, join_style=2)
            shapes = [q for q in getattr(area, 'geoms', [area]) if q.area > 2.5*s*s]
            if not shapes:
                continue
            inside = [i for i in members if any(q.distance(MultiPoint(seg(i))) < .6 for q in shapes)]
            free[ids[inside]] = False; hit = True
            wt = L[ids[inside]]; bend = (deg[ids[inside]]-top+90) % 180-90
            a = float(np.degrees(mid) if wt.sum() < 1 else top+np.average(bend, weights=wt**2))
            thick = float(np.median([lines[k].w for k in ids[inside]]))
            found.append({'deg': a % 180, 'step': s, 'w': thick, 'n': len(inside), 'shapes': [q.simplify(.8) for q in shapes]})
        if not hit:
            cand[ids[near[ids] < 4]] = False
    for h in found:
        area = unary_union(h['shapes']).buffer(h['step']*.6)
        for k in np.flatnonzero(free & (L < 60)):
            if abs((deg[k]-h['deg']+90) % 180-90) < 24 and off_axis[k] > 5:
                seg = LineString([lines[k].a, lines[k].b])
                if seg.length and area.intersection(seg).length > .8*seg.length:
                    free[k] = False
    return [l for k, l in enumerate(lines) if free[k]], found


def styles(found):
    """Vlakken met vrijwel dezelfde arcering delen één patroon."""
    out = []
    for h in sorted(found, key=lambda h: -h['n']):
        for s in out:
            if abs((h['deg']-s['deg']+90) % 180-90) < 7 and abs(h['step']-s['step']) < .22*s['step']+.2 and pen(h['w']) == pen(s['w']):
                s['shapes'] += h['shapes']; break
        else:
            out.append(dict(h, shapes=list(h['shapes'])))
    return out


# ---- netjes maken ------------------------------------------------------------------------

def align(lines):
    """Zet bijna waterpas en bijna lood gelijk met de stand van de hele tekening."""
    ok = [l for l in lines if l.len > 8]
    if not ok:
        return
    lean = []
    for l in ok:
        d = math.degrees(math.atan2(*l.dir[::-1])); d = (d+45) % 90-45
        if abs(d) < 3:
            lean.append((d, l.len))
    skew = 0
    if lean:
        lean.sort(); tot = sum(w for _, w in lean); run = 0
        for d, w in lean:
            run += w
            if run >= tot/2:
                skew = d; break
        if abs(skew) < .25:
            skew = 0
    for l in lines:
        d = math.degrees(math.atan2(*l.dir[::-1])); near = round((d-skew)/90)*90+skew; off = d-near
        if l.len > 3 and abs(off) < max(1.1, min(9, 75/l.len)) and l.len*abs(math.sin(math.radians(off)))/2 < 1.3:
            c, h, r = (l.a+l.b)/2, l.len/2, math.radians(near); v = np.array([math.cos(r), math.sin(r)])*h
            l.a, l.b = c-v, c+v


def join(lines, arcs):
    """Laat einden precies op de lijn komen waar ze tegenaan lopen, en sluit hoeken."""
    if len(lines) < 2:
        return
    A, B = np.array([l.a for l in lines]), np.array([l.b for l in lines]); D = B-A; N = np.maximum(np.hypot(*D.T), 1e-9); D = D/N[:, None]
    for i, l in enumerate(lines):
        if N[i] < 4:
            continue
        for end in 'ab':
            p = getattr(l, end); t = np.clip(((p-A)*D).sum(1), 0, N); dist = np.hypot(*(A+D*t[:, None]-p).T); dist[i] = 9e9
            cross = np.abs(D[:, 0]*D[i, 1]-D[:, 1]*D[i, 0]); dist[(cross < .25) | (N < 4)] = 9e9
            k = int(dist.argmin())
            if dist[k] > 2.6:
                continue
            q = A[k]-p; c = D[i, 0]*D[k, 1]-D[i, 1]*D[k, 0]; s = (q[0]*D[k, 1]-q[1]*D[k, 0])/c
            if abs(s) < 3.6:
                setattr(l, end, p+D[i]*s)


# ---- alles bij elkaar ---------------------------------------------------------------------

def recognise(image):
    ink, wide = ink_of(image)
    solid, areas = areas_of(ink, wide)
    skel = skeletonize(ink) & ~ndimage.binary_erosion(solid, disk(UP))
    if not skel.any():
        return {'areas': areas, 'lines': [], 'arcs': [], 'shapes': [], 'hatch': [], 'loss': 0}
    # Letters en cijfers: kleine losse figuurtjes met meer dan één haal.
    marks, n = ndimage.label(ink, structure=np.ones((3, 3))); boxes = ndimage.find_objects(marks)
    small = np.zeros(n+1, bool)
    for k, q in enumerate(boxes, 1):
        h, b = (q[0].stop-q[0].start)/UP, (q[1].stop-q[1].start)/UP
        small[k] = min(h, b) > 2.2 and (max(h, b) < 17 or max(h, b) < 27 and skel[q][marks[q] == k].sum()/UP < 5*max(h, b))
    # Een letter heeft weinig losse einden; een kluwen arceerstreepjes juist veel.
    tips = skel & (ndimage.convolve(skel.astype(np.uint8), np.ones((3, 3), np.uint8), mode='constant') == 2)
    tips_of = np.bincount(marks[tips], minlength=n+1); small &= tips_of <= 4
    letters = small[marks]
    # Eerst de zekere bogen, anders knippen de rechte lijnen ze in koorden.
    arcs, plain = [], skel & ~letters
    gone = Image.new('1', (ink.shape[1], ink.shape[0])); draw = ImageDraw.Draw(gone)
    for p in chain(trace(plain)[0]):
        if len(p) < 12*UP:
            continue
        q = np.array(p, float)[:, ::-1]/UP+.5/UP; q = ndimage.gaussian_filter1d(q, 1.6, axis=0, mode='nearest')
        for part, kind, info in pieces(q, .6):
            if kind != 'A':
                continue
            c, rad, a0, turn = info; size = rad*abs(turn)
            off = np.abs(np.hypot(*(part-c).T)-rad).max()
            if rad > 3 and off < .32+.012*rad and (size > 18 and abs(turn) > .45 or size > 11 and abs(turn) > 1.6):
                mid = part[::4]; w = float(np.median([wide[int(y*UP), int(x*UP)] for x, y in mid]))
                arcs.append([c, rad, a0, turn, max(.6, (2*w-1)/UP)])
                draw.line([(x*UP, y*UP) for x, y in arc_points(c, rad, a0, turn)], fill=1, width=int(2*w+3))
    # Losse rondjes (gaten, bouten, balletjes) worden hele cirkels.
    ys, xs = np.nonzero(letters & skel); own = marks[ys, xs]; order = np.argsort(own, kind='stable'); ys, xs, own = ys[order], xs[order], own[order]
    for k in np.unique(own):
        i, j = np.searchsorted(own, [k, k+1]); q = np.c_[xs[i:j], ys[i:j]]/UP+.5/UP
        if j-i < 12 or not tips_of[k] <= 1:
            continue
        c, rad, off, *_ = fit_arc(q); turn = np.sort(np.arctan2(q[:, 1]-c[1], q[:, 0]-c[0])); hole = np.diff(np.r_[turn, turn[0]+2*math.pi]).max()
        away = np.abs(np.hypot(*(q-c).T)-rad)
        if rad > 1.8 and hole < .9 and np.percentile(away, 90) < .3+.05*rad:
            arcs.append([c, rad, 0., 2*math.pi, max(.6, (2*float(np.median(wide[ys[i:j], xs[i:j]]))-1)/UP)]); letters &= marks != k; small[k] = False
    first, rest = straight(ink, plain & ~np.asarray(gone), wide)
    # Losse kruimels langs een weggenomen lijn horen bij die lijn.
    crumbs, m = ndimage.label(rest, structure=np.ones((3, 3))); size = np.bincount(crumbs.ravel())
    drop = size < 1.6*UP; drop[0] = False; own = np.zeros(m+1, bool); own[np.unique(crumbs[ndimage.binary_dilation(plain & ~rest, np.ones((3, 3))) & rest])] = True
    rest &= ~(drop & own)[crumbs]
    paths, nodes, links = trace(rest | (skel & letters))
    degree = defaultdict(int)
    for p in paths:
        degree[p[0]] += 1; degree[p[-1]] += 1
    kept = []
    for p in paths:
        ends = (degree[p[0]] == 1) + (degree[p[-1]] == 1)
        at = p[0] if degree[p[0]] > 1 else p[-1]
        if ends == 1 and len(p) < 1.05*wide[at]+1:
            continue
        kept.append(p)
    lines, free, text, dots = first, [], [], []
    toxy = lambda p: np.array(p, float)[:, ::-1]/UP+.5/UP
    for p in chain(kept):
        w = max(.6, (2*float(np.median([wide[y, x] for y, x in p]))-1)/UP)
        s = boxes[marks[p[len(p)//2]]-1]; h, b = (s[0].stop-s[0].start)/UP, (s[1].stop-s[1].start)/UP
        q = toxy(p); run = float(np.hypot(*np.diff(q, axis=0).T).sum())
        if max(h, b) < 2.6*max(1, w*.7) or run < .8:
            dots.append((q.mean(0), w)); continue
        if len(q) > 8:
            e = q.copy(); q = ndimage.gaussian_filter1d(q, 1.4, axis=0, mode='nearest'); q[0], q[-1] = e[0], e[-1]
        letter = small[marks[p[len(p)//2]]] and not (len(q) > 2 and fit_line(q)[2] < .7 and run > .8*math.hypot(h, b))
        if letter:
            text.append((w, q[simplify(q, .38)])); continue
        for part, kind, info in pieces(q):
            if kind == 'A':
                arcs.append([*info, w])
            else:
                a, b2, *_ = fit_line(part) if len(part) > 2 else (part[0], part[-1])
                lines.append(Line(a, b2, w))
    lines = gather(lines, 1.25, 2.4)
    lines, hatch = hatches(lines)
    lines, dots, dashed = dashes(lines, dots, ink)
    # Wat dan nog in elkaars verlengde ligt met een kleine onderbreking is een haperende lijn.
    lines = gather(lines, 1.1, 4.2)
    lines += dashed
    # Een los figuurtje zonder één lange lijn is een letter of cijfer: dat houdt zijn eigen vorm.
    at = lambda l: [marks[min(max(int(y*UP), 0), ink.shape[0]-1), min(max(int(x*UP), 0), ink.shape[1]-1)] for x, y in ((l.a+l.b)/2, l.a*.8+l.b*.2, l.a*.2+l.b*.8)]
    longest = np.zeros(n+1); home = [max(at(l)) for l in lines]
    for l, k in zip(lines, home):
        longest[k] = max(longest[k], l.len)
    for c, rad, a0, turn, w in arcs:
        mid = arc_points(c, rad, a0, turn, 7)
        for x, y in mid:
            k = marks[min(max(int(y*UP), 0), ink.shape[0]-1), min(max(int(x*UP), 0), ink.shape[1]-1)]; longest[k] = max(longest[k], rad*abs(turn))
    longest[0] = 99
    extent = np.zeros(n+1)
    for k, q in enumerate(boxes, 1):
        extent[k] = max(q[0].stop-q[0].start, q[1].stop-q[1].start)/UP
    skewed = lambda l: abs((math.degrees(math.atan2(*l.dir[::-1]))+45) % 90-45) > 12
    lines = [l for l, k in zip(lines, home) if l.dash or longest[k] >= (18 if extent[k] > 42 else 26) and l.len >= (14 if skewed(l) else 5)]
    align(lines); join(lines, arcs)
    out = {'areas': areas, 'lines': lines, 'arcs': arcs, 'hatch': styles(hatch)}
    # Alles wat niet herkend is, houdt precies de vorm van de inkt. Zo valt er niets weg.
    rest = ink & ~raster(out, image.shape, 1.3) & ~solid
    core = ndimage.binary_opening(rest, np.ones((3, 3))); bits, m = ndimage.label(rest, structure=np.ones((3, 3)))
    keep = np.zeros(m+1, bool); keep[np.unique(bits[core])] = True; keep &= np.bincount(bits.ravel(), minlength=m+1) >= 1.1*UP*UP; keep[0] = False
    rest = keep[bits]; out['loss'] = float((rest & skel).sum()/max(1, skel.sum()))
    # Neem bij een letter ook de randen mee die aan de herkende lijnen grensden.
    soft = ndimage.gaussian_filter(np.pad(rest, 2).astype(np.float32), .9); out['shapes'] = []
    for q in find_contours(soft, .56):
        q = (q[:, ::-1]-2)/UP+.5/UP; q = q[simplify(q, .17)]
        if len(q) > 3:
            out['shapes'].append(q)
    return out


def arc_points(c, r, a0, turn, n=None):
    n = n or max(6, int(abs(turn)*r/1.5)); a = a0+np.linspace(0, turn, min(n, 400))
    return np.c_[c[0]+r*np.cos(a), c[1]+r*np.sin(a)]


def raster(o, shape, extra):
    """Waar de herkende objecten de inkt bedekken, met extra beeldpunten speling."""
    im = Image.new('1', (shape[1]*UP, shape[0]*UP)); d = ImageDraw.Draw(im); up = lambda q: [(float(x)*UP, float(y)*UP) for x, y in q]
    for l in o['lines']:
        d.line(up([l.a, l.b]), fill=1, width=round((l.w+extra)*UP))
    for c, r, a0, turn, w in o['arcs']:
        d.line(up(arc_points(c, r, a0, turn)), fill=1, width=round((w+extra)*UP))
    for h in o['hatch']:
        for q in h['shapes']:
            d.polygon(up(q.buffer(.7).exterior.coords), fill=1)
    return np.asarray(im)


def outline(q):
    """Contour als pad met stapjes ten opzichte van het vorige punt, in tienden."""
    q = np.rint(q*10).astype(int); step = np.diff(q, axis=0); step = step[np.any(step, axis=1)]
    part = lambda v: ('-' if v < 0 else '')+(f'{abs(v)//10 or ""}.{abs(v)%10}' if v % 10 else str(abs(v)//10))
    text = 'M'+part(q[0][0])+' '+part(q[0][1])+'l'
    for k, (x, y) in enumerate(step):
        a, b = part(x), part(y)
        text += (' ' if k and a[0] != '-' else '')+a+('' if b[0] == '-' else ' ')+b
    return text+'z' if len(step) > 1 else ''


def svg(image, title):
    """De tekening als SVG, met de soorten in eigen groepen."""
    o = recognise(image); h, w = image.shape
    f = lambda v: f'{v:.1f}'.rstrip('0').rstrip('.') if '.' in f'{v:.1f}' else f'{v:.1f}'
    xy = lambda p: f(p[0])+' '+f(p[1])
    defs, body = '', ''
    for k, s in enumerate(o['hatch']):
        t = max(1.6, s['step']); deg = round(s['deg'])
        defs += f'<pattern id="h{k}" width="{t:.2f}" height="{t:.2f}" patternUnits="userSpaceOnUse" patternTransform="rotate({deg})"><path d="M0 {t/2:.2f}H{t:.2f}" stroke="#000" stroke-width="{min(pen(s["w"]), t*.5):.2g}"/></pattern>'
        ring = lambda r: 'M'+'L'.join(xy(p) for p in list(r.coords)[:-1])+'z'
        body += f'<path fill="url(#h{k})" fill-rule="evenodd" d="'+''.join(ring(q.exterior)+''.join(ring(i) for i in q.interiors if Polygon(i).area > 3*t*t) for q in s['shapes'])+'"/>'
    if body:
        body = '<g id="arcering">'+body+'</g>'
    if o['areas']:
        body += '<path id="vlak" fill-rule="evenodd" d="'+''.join('M'+'L'.join(xy(p) for p in a)+'z' for a in o['areas'])+'"/>'
    if o['shapes']:
        body += '<path id="inkt" fill-rule="evenodd" d="'+''.join(outline(q[:-1]) for q in o['shapes'])+'"/>'
    group = defaultdict(list); dashed, round_ = [], []; f2 = lambda v: f'{v:.2f}'
    for l in o['lines']:
        if l.dash:
            dashed.append(f'<path stroke-width="{pen(l.w)}" stroke-dasharray="{" ".join(f(max(pen(l.w)*(.9 if k == 2 else .1), v)) for k, v in enumerate(l.dash))}" d="M{xy(l.a)}L{xy(l.b)}"/>')
        else:
            group['lijn', pen(l.w)].append(f'M{xy(l.a)}L{xy(l.b)}')
    for c, r, a0, turn, wd in o['arcs']:
        p = arc_points(c, r, a0, turn, 3); q = lambda a: f'A{f(r)} {f(r)} 0 0 {int(turn > 0)} {xy(a)}'
        if abs(turn) > 6:
            round_.append(f'<circle cx="{f2(c[0])}" cy="{f2(c[1])}" r="{f2(r)}" stroke-width="{pen(wd)}"/>')
            continue
        group['boog', pen(wd)].append('M'+xy(p[0])+q(p[1])+q(p[2]))
    lines = ''
    for name in ('lijn', 'boog'):
        mine = ''.join(f'<path stroke-width="{p:g}" d="{"".join(d)}"/>' for (k, p), d in sorted(group.items()) if k == name)
        lines += f'<g id="{name}">{mine}</g>' if mine else ''
    if round_:
        lines += '<g id="cirkel">'+''.join(round_)+'</g>'
    if dashed:
        lines += '<g id="stippellijn" stroke-linecap="butt">'+''.join(dashed)+'</g>'
    body += f'<g fill="none" stroke="#000" stroke-linecap="round" stroke-linejoin="round">{lines}</g>'
    stats = {'lijn': sum(not l.dash for l in o['lines']), 'stippel': len(dashed), 'boog': len(o['arcs']), 'arcering': sum(len(s['shapes']) for s in o['hatch']), 'inkt': len(o['shapes']), 'rest': round(o['loss'], 3)}
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><title>{title}</title>'+(f'<defs>{defs}</defs>' if defs else '')+body+'</svg>\n', stats
