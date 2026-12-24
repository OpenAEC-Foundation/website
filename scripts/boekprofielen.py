"""Lees een lijstprofiel uit een scan: de linkerrand van de tekening wordt een reeks rechte lijnen en cirkelbogen.

Wie de tekening leest, wijst de hoekpunten aan (scripts/build-gugel3d.py). `lijn` volgt daartussen de getekende lijn,
`pas` legt daar zo weinig mogelijk rechte lijnen en cirkelbogen op die binnen een beeldpunt blijven, en `punten` maakt
er een vloeiende omtrek van.
"""
import math
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from skimage.graph import route_through_array

ROOT = Path(__file__).resolve().parents[1]


@lru_cache(None)
def inkt(blad, boek='gugel-platen', grens=150):
    a = np.asarray(Image.open(ROOT/f'data/leesboeken/bladen/{boek}/{blad}.webp').convert('L')) < grens
    n, k = ndimage.label(a, np.ones((3, 3))); g = np.bincount(n.ravel()); g[0] = 0
    return (g >= 9)[n]                                                 # losse spikkels tellen niet mee


def cirkel(p):
    """Beste cirkel door de punten: (cx, cy, r), of None als ze op een lijn liggen."""
    m = p.mean(0); q = p-m; s = np.hypot(*q.T).max() or 1; q = q/s
    A = np.c_[q, np.ones(len(q))]; z = (q**2).sum(1)
    w, *_ = np.linalg.lstsq(A, z, rcond=None); cx, cy = w[0]/2, w[1]/2; r2 = w[2]+cx*cx+cy*cy
    return None if r2 <= 0 or r2 > 400 else (cx*s+m[0], cy*s+m[1], math.sqrt(r2)*s)


def pas(p, straf=9., fijn=.75, recht=True):
    """Verdeel de punten in lijnen en bogen; geeft [(x, y, holte)] met de pijl van de boog naar het volgende punt."""
    n = len(p); stap = max(1, n//95); k = list(range(0, n, stap)); k = k+[n-1] if k[-1] != n-1 else k; m = len(k)
    kost = [0.]+[1e18]*(m-1); van = [0]*m; soort = [0.]*m
    for j in range(1, m):
        for i in range(j):
            a, b = k[i], k[j]; q = p[a:b+1]; l = math.dist(p[a], p[b])
            if kost[i]+straf*.8 >= kost[j]:
                continue
            if l > .5:
                e = ((q-p[a])@np.array([-(p[b]-p[a])[1], (p[b]-p[a])[0]]))/l; c = float((np.clip(np.abs(e)-.35, 0, 9)**2).sum())/fijn**2
                w = kost[i]+straf*.8+c
                if w < kost[j]:
                    kost[j], van[j], soort[j] = w, i, 0.
            if b-a >= 7:
                c = cirkel(q)
                if c and c[2] > 2.5:
                    e = np.hypot(q[:, 0]-c[0], q[:, 1]-c[1])-c[2]; w = kost[i]+straf*1.15+float((np.clip(np.abs(e)-.35, 0, 9)**2).sum())/fijn**2
                    if w < kost[j]:
                        h = q[len(q)//2]; d = p[b]-p[a]; kant = np.sign(d[0]*(h-p[a])[1]-d[1]*(h-p[a])[0]) or 1
                        hoek = 0; v = np.unwrap(np.arctan2(q[:, 1]-c[1], q[:, 0]-c[0])); hoek = abs(v[-1]-v[0])
                        if hoek < 5.2:
                            kost[j], van[j], soort[j] = w, i, float(kant*c[2]*(1-math.cos(hoek/2)))
    s = [m-1]
    while s[-1]:
        s.append(van[s[-1]])
    s.reverse(); uit = [[*p[k[i]], soort[j]] for i, j in zip(s, s[1:])]+[[*p[-1], 0.]]
    # Bijna staande en liggende lijnen recht zetten.
    for i in range(len(uit)-1):
        a, b = uit[i], uit[i+1]
        if a[2] or not recht:
            continue
        dx, dy = abs(a[0]-b[0]), abs(a[1]-b[1])
        if dx <= max(1.6, .035*dy) and dy > 2:
            q = p[k[s[i]]:k[s[i+1]]+1, 0]; a[0] = b[0] = float(np.median(q))
        elif dy <= max(1.6, .035*dx) and dx > 2:
            a[1] = b[1] = (a[1]+b[1])/2
    return [tuple(round(v, 1) for v in u) for u in uit]


def punten(v, fijn=5):
    """Omtrek met bogen om de paar graden."""
    p = []
    for (x0, y0, h), (x1, y1, _) in zip(v, v[1:]):
        p.append((x0, y0)); l = math.hypot(x1-x0, y1-y0)
        if not h or l < .5:
            continue
        r = (l*l/4+h*h)/(2*abs(h)); half = math.asin(min(1, l/2/r)); half = math.pi-half if abs(h) > r else half
        n = max(2, math.ceil(math.degrees(2*half)/fijn)); s = 1 if h > 0 else -1
        mx, my = (x0+x1)/2, (y0+y1)/2; nx, ny = -(y1-y0)/l*s, (x1-x0)/l*s; cx, cy = mx+nx*(abs(h)-r), my+ny*(abs(h)-r)
        a0 = math.atan2(y0-cy, x0-cx); a = math.atan2(y1-cy, x1-cx); d = (a-a0) % (2*math.pi); d = d if abs(d-2*half) < abs(d-2*math.pi+2*half) or half > 3 else d-2*math.pi
        if abs(abs(d)-2*half) > .2:
            d = d-2*math.pi if d > 0 else d+2*math.pi
        p += [(cx+r*math.cos(a0+d*i/n), cy+r*math.sin(a0+d*i/n)) for i in range(1, n)]
    return p+[(v[-1][0], v[-1][1])]


def prijs(a, vak, bal=4):
    """Wat het kost om over een beeldpunt te lopen: niets op de buitenrand van de inkt, meer naar binnen en over wit.
    De buitenkant is waar een bal van links af bij kan; door een gaatje in de lijn past hij niet."""
    x0, y0, x1, y1 = vak; d = a[y0:y1, x0:x1]; m = bal+2; e = np.pad(np.pad(d, ((0, 0), (m, 0))), ((m, m), (0, 0)), mode='edge')
    n, _ = ndimage.label(ndimage.distance_transform_edt(~e) > bal); buiten = ndimage.distance_transform_edt(n != n[m, 0]) <= bal
    diep = ndimage.distance_transform_edt(~buiten)[m:-m, m:]
    return 1+1.6*np.clip(diep-1, 0, 6)+np.where(d, 0, 2.5*np.clip(ndimage.distance_transform_edt(~d), 0, 3))


def lijn(blad, tekst, rechts, schaal=1., boek='gugel-platen'):
    """Een profiel van boven naar beneden: `x,y` is een rechte lijn naar dat punt, `~x,y` volgt de getekende lijn
    ernaartoe en legt er lijnen en bogen op, `!x,y` neemt het punt letterlijk (waar de scan leeg is) en `^h:x,y`
    is een boog met pijl h: naar buiten bol als h positief is, hol als h negatief is."""
    a = inkt(blad, boek); q = []; hol = {}
    for i, w in enumerate(tekst.split()):
        if w[0] == '^':
            h, w = w[1:].split(':'); hol[i] = float(h)*schaal; w = '!'+w.lstrip('!')
        q.append((w[0] if w[0] in '~!' else '', *[float(v)*schaal for v in w.lstrip('~!').split(',')]))
    xs, ys = [v[1] for v in q], [v[2] for v in q]; h, b = a.shape
    vak = (max(0, int(min(xs))-9), max(0, int(min(ys))-7), min(b, int(max(max(xs)+9, rechts*schaal))), min(h, int(max(ys))+8)); c = None

    def vast(s, x, y):
        if s == '!':
            return x, y
        i, j = int(round(x)), int(round(y)); r = 4; w = np.argwhere(a[max(0, j-r):j+r+1, max(0, i-r):i+r+1])
        if not len(w):
            return x, y
        v = min(w.tolist(), key=lambda t: (t[0]+max(0, j-r)-y)**2+(t[1]+max(0, i-r)-x)**2); return v[1]+max(0, i-r)+.0, v[0]+max(0, j-r)+.0
    p = [vast(*q[0])]
    for i, (s, x, y) in enumerate(q[1:], 1):
        n = vast(s, x, y)
        if i in hol:
            p += punten([(*p[-1], hol[i]), (*n, 0)])[1:]; continue
        if s != '~':
            u = p[-1]                                                  # bijna recht is recht
            if abs(n[0]-u[0]) <= max(1.6, .03*abs(n[1]-u[1])) and abs(n[1]-u[1]) > 3:
                n = (u[0], n[1])
            elif abs(n[1]-u[1]) <= max(1.6, .03*abs(n[0]-u[0])) and abs(n[0]-u[0]) > 3:
                n = (n[0], u[1])
            p.append(n); continue
        if c is None:
            c = prijs(a, vak)
        t = lambda v: (int(np.clip(round(v[1])-vak[1], 0, c.shape[0]-1)), int(np.clip(round(v[0])-vak[0], 0, c.shape[1]-1)))
        w, _ = route_through_array(c, t(p[-1]), t(n), fully_connected=True, geometric=True); w = np.array([(v[1]+vak[0], v[0]+vak[1]) for v in w], float)
        if len(w) > 9:                                                 # de trapjes van het raster eruit
            g = ndimage.uniform_filter1d(w, 5, axis=0, mode='nearest'); g[:2], g[-2:] = w[:2], w[-2:]; w = g
        w[0] = p[-1]; p += punten(pas(w, recht=False))[1:]
    return p
