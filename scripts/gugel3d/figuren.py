"""Welke onderdelen van een plaat horen bij welke figuur.

`verdeel(basis, blad)` bouwt een plaat en geeft per figuur de onderdelen. Bij de latere platen staat elke figuur in een eigen
functie `fig_…`; bij de eerdere platen (en bij functies met meer figuren tegelijk) worden onderdelen die elkaar in het
aanzicht raken een groep, en staat in figuren.json welke groep bij welke figuur hoort.
"""
import json
import os
import re
import sys

from shapely import STRtree
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union


def doos(u):
    """De omhullende (x0, x1, y0, y1, z0, z1) van een onderdeel, in beeldpunten van de plaat."""
    if isinstance(u, dict):
        v = [w for w in (doos(c) for c in u.get('g', u.get('l', ()))) if w]
        if not v: return None
        r = [f(b[i] for b in v) for i, f in enumerate((min, max)*3)]; m = u.get('m')
        if m:
            p = [[m[i]*x+m[i+1]*y+m[i+2]*z+m[i+3] for i in (0, 4, 8)] for x in r[:2] for y in r[2:4] for z in r[4:]]
            r = [f(q[i//2] for q in p) for i, f in enumerate((min, max)*3)]
        return r
    a, c = u[1], u
    mm = lambda q: (min(q), max(q))
    if a in (0, 1, 2):
        q = c[4]; p, r = mm(q[::2]), mm(q[1::2]); s = mm(c[2:4]); k = 0
        if len(c) > 6 and (c[5] or c[6]):
            t = r if (c[7] if len(c) > 7 else 1) else p; s = mm([w+f*v for w, f in ((c[2], c[5]), (c[3], c[6])) for v in t])
        return [*p, *s, *r] if a == 0 else [*s, *p, *r] if a == 1 else [*p, *r, *s]
    if a == 3:
        e = mm(c[4][::2]); return [*mm([k[0]+k[2]*w for k in c[2:4] for w in e]), *mm([k[1]+k[3]*w for k in c[2:4] for w in e]), *mm(c[4][1::2])]
    if a in (4, 5):
        x, y = mm(c[2][::2]), mm(c[2][1::2]); w, h = mm(c[4][::2]), mm(c[4][1::2]); s = max(abs(w[0]), abs(w[1]))*(1 if len(c[2]) < 9 else 1)
        x, y = (x[0]-s, x[1]+s), (y[0]-s, y[1]+s); return [*x, *h, *y] if a == 4 else [*x, *y, *h]
    if a in (6, 7, 12):
        r = max(map(abs, c[4][::2])); h = mm(c[4][1::2]); return [c[2]-r, c[2]+r, *((c[3]-r, c[3]+r) if a != 7 else h), *(h if a != 7 else (c[3]-r, c[3]+r))]
    if a == 8:                                                              # een kapiteel of voet: hoogte en straal
        z, *q = c[4]; r = max(map(abs, q))*1.3; return [c[2]-r, c[2]+r, c[3]-r, c[3]+r, z-r*.2, z+r]
    if a == 9:
        w, o, n, y, h = c[4][:5]; r = w if len(c[4]) < 6 or not c[4][5] else max(w, o, n); return [c[2]-r, c[2]+r, y-h, y, c[3]-(n if r == w else r), c[3]+(o if r == w else r)]
    if a == 10:
        k, n, y, h = c[4][:4]; return [c[2], c[2]+k*(n-1), y-h, y, c[3]-k*(len(c[5])//n-1), c[3]]
    if a == 11:
        r = max(c[4][:2]); x, z = mm(c[2][::2]), mm(c[2][1::2]); return [x[0]-r, x[1]+r, c[3]-r, c[3], z[0]-r, z[1]+r]
    raise ValueError(a)


def omtrek_(u, plat=lambda q: q):
    """De omtrekken van een onderdeel in het vooraanzicht."""
    if isinstance(u, dict):
        m = u.get('m'); f = plat if not m else lambda q: plat([(m[0]*x+m[2]*z+m[3], m[8]*x+m[10]*z+m[11]) for x, z in q])
        if m and abs(m[1])+abs(m[9]) > .05:                                 # draait de diepte in: neem de omhullende
            b = doos(u); return [Polygon(plat([(b[0], b[4]), (b[1], b[4]), (b[1], b[5]), (b[0], b[5])]))] if b else []
        return [q for c in u.get('g', u.get('l', ())) for q in omtrek_(c, f)]
    if u[1] == 0 and len(u[4]) > 4: return [Polygon(plat(list(zip(u[4][::2], u[4][1::2])))).buffer(0)]
    if u[1] in (4, 11):
        r = max(map(abs, u[4][::2])) if u[1] == 4 else max(u[4][:2]); p = plat(list(zip(u[2][::2], u[2][1::2]))); p = p+p[:1] if u[3] == 1 and u[1] == 4 else p
        if len(p) < 2: return []
        if u[1] == 11: return [LineString(p).buffer(max(r, .5), cap_style=2, join_style=2)]
        w = u[4][::2]; return [LineString(p).buffer(k, single_sided=True, join_style=2) for k in (max(w), min(w)) if abs(k) > .3] or [LineString(p).buffer(.5)]
    b = doos(u); return [Polygon(plat([(b[0], b[4]), (b[1], b[4]), (b[1], b[5]), (b[0], b[5])]))]


def groepen(d, ruim=.6, klein=.05):
    """Verdeel onderdelen in groepen die in het aanzicht los van elkaar staan; geeft lijsten van plaatsen in `d`.
    Een klein stuk dat binnen de omhullende van een groter stuk ligt, hoort daarbij."""
    v = [(i, q.buffer(ruim) if q.area else q.buffer(ruim+.3)) for i, u in enumerate(d) for q in omtrek_(u) if not q.is_empty]
    een = unary_union([q for _, q in v]); een = list(een.geoms) if een.geom_type == 'MultiPolygon' else [een]; boom = STRtree(een); hoort = {}
    for i, q in v: hoort.setdefault(i, []).append(next(int(k) for k in boom.query(q, predicate='intersects')))
    baas = list(range(len(een)))
    def b(i):
        while baas[i] != i: i = baas[i]
        return i
    for l in hoort.values():
        for k in l[1:]: baas[b(k)] = b(l[0])
    uit = {}
    for i, l in hoort.items(): uit.setdefault(b(l[0]), []).append(i)
    vak = {k: box(*unary_union([een[j] for j in range(len(een)) if b(j) == k]).bounds) for k in uit}; orde = sorted(uit, key=lambda k: -vak[k].area)
    for n, k in enumerate(orde[::-1]):
        for w in orde[:len(orde)-1-n]:
            if vak[k].area < klein*vak[w].area and vak[k].intersection(vak[w]).area > .7*vak[k].area: uit[w] += uit.pop(k); break
    return sorted((sorted(g) for g in uit.values()), key=lambda g: (round(-max((doos(d[i]) or [0]*6)[5] for i in g)/60), min((doos(d[i]) or [9e9]*6)[0] for i in g)))


def merk(basis, s):
    """Bouw plaat `s` en geef (onderdelen, per onderdeel de naam van zijn functie of None)."""
    _, _, H, f = basis.BLAD[s]; b = basis.Bouw(); mod = sys.modules[f.__module__]; spoor = []
    oud = {n: v for n, v in vars(mod).items() if n.startswith('fig_') and callable(v)}; diep = [0]
    def om(n, v):
        def w(g, *a, **k):
            if diep[0]: return v(g, *a, **k)
            diep[0] = 1; van = len(b.d)
            try: return v(g, *a, **k)
            finally: spoor.append((n, van, len(b.d))); diep[0] = 0
        return w
    nieuw = {n: om(n, v) for n, v in oud.items()}; vars(mod).update(nieuw); g = f.__globals__
    try: f(b, H)
    finally: g.update(oud)
    wie = [None]*len(b.d)
    for n, a, e in spoor: wie[a:e] = [n]*(e-a)
    n0 = len(b.d); d = b.uitvoer(); return d, wie+[None]*(len(d)-n0) if len(d) >= n0 else [None]*len(d), H


HIER = os.path.dirname(os.path.abspath(__file__))
ZELFDE = {'3b2': '3b', '19z': '19a', '19d': '19a', '1p': '1a'}                            # aparte tekenfuncties van een figuur


def nummer(naam):
    """Het figuurnummer uit de naam van een tekenfunctie: fig_1_deur is 1, fig_3_4 is 3–4, fig_29b is 29b."""
    m = re.match(r'fig_(\d+[a-z]?\d?|[a-z](?![a-z]))(?:_(\d+)$)?', naam); a = ZELFDE.get(m[1], m[1]); return f'{a}–{m[2]}' if m[2] else a


def orde(f):
    m = re.match(r'(\d*)(.*)', f); return (int(m[1]) if m[1] else 999, m[2])


def knip(u, vakken, H, over=25):
    """Een muurvlak of band die onder meer figuren doorloopt, per vak afgesneden: [(nummer, stuk)] of None."""
    if isinstance(u, dict) or u[1] not in (0, 5) or (u[1] == 5 and not (len(u[2]) == 4 and u[2][1] == u[2][3])): return None
    b = doos(u); q = {k: v for k, v in vakken.items() if min(b[1], v[2])-max(b[0], v[0]) > 4 and min(H-b[4], v[3])-max(H-b[5], v[1]) > .5*min(b[5]-b[4], v[3]-v[1])}
    if len(q) < 2 or b[1]-b[0] < over*2 or max(min(b[1], v[2])-max(b[0], v[0]) for v in q.values()) > b[1]-b[0]-over: return None
    rand = sorted(q.items(), key=lambda t: t[1][0]); uit = []
    for i, (k, v) in enumerate(rand):
        if i and v[0] < rand[i-1][1][2]-8: return None                         # vakken die in elkaar liggen: niet knippen
        lo, hi = max(b[0], v[0]), min(b[1], v[2])
        if u[1] == 5:
            x = u[2]; c = (lambda t: round(min(max(t, lo if lo > b[0] else -9e9), hi if hi < b[1] else 9e9), 1)); uit.append((k, [u[0], 5, [c(x[0]), x[1], c(x[2]), x[3]], *u[3:]])); continue
        p = Polygon([(x, z) for x, z in zip(u[4][::2], u[4][1::2])]) if len(u[4]) > 4 else box(u[4][0], u[4][1], u[4][2], u[4][3])
        for w in getattr(r := p.buffer(0).intersection(box(lo, b[4]-1, hi, b[5]+1)), 'geoms', [r]):
            if w.geom_type == 'Polygon' and w.area > 1: uit.append((k, [u[0], 0, u[2], u[3], [round(c, 2) for xz in list(w.exterior.coords)[:-1] for c in xz], *u[5:]]))
    return uit


def verdeel(basis, s):
    """Plaat `s` in genummerde figuren: ([(nummer, onderdelen, afgesneden stukken)], onderdelen die over meer figuren doorlopen, H)."""
    d, wie, H = merk(basis, s); kaart = json.load(open(os.path.join(HIER, 'figuren.json'), encoding='utf-8')).get(s, {})
    vakken, bij, namen = [kaart.get(k, {}) for k in ('vakken', 'groepen', 'namen')]; uit, heel, n = {}, [u for u in d if not doos(u)], 0
    def vak(u):
        b = doos(u); x0, x1, y0, y1 = b[0], b[1], H-b[5], H-b[4]; opp = max(x1-x0, .1)*max(y1-y0, .1)
        dek = {k: max(0, min(x1+.05, q[2])-max(x0-.05, q[0]))*max(0, min(y1+.05, q[3])-max(y0-.05, q[1]))/opp for k, q in vakken.items()}
        goed = [k for k in dek if dek[k] > .6]
        if goed: return min(goed, key=lambda k: (vakken[k][2]-vakken[k][0])*(vakken[k][3]-vakken[k][1]))
        if max(dek.values()) > 0: return max(dek, key=dek.get)
        return min(vakken, key=lambda k: abs((x0+x1)/2-(vakken[k][0]+vakken[k][2])/2)+abs((y0+y1)/2-(vakken[k][1]+vakken[k][3])/2))
    for naam in dict.fromkeys(wie):
        ix = [i for i, w in enumerate(wie) if w == naam]
        for g in groepen([d[i] for i in ix]):
            g = [ix[i] for i in g if doos(d[ix[i]])]
            if not g: continue
            k = bij.get(str(n)); n += 1
            if k == '*' or not k and vakken and '*' not in bij.values():                             # aan elkaar getekend: per onderdeel kijken in welk vak het ligt
                for i in g:
                    delen = knip(d[i], vakken, H)
                    if delen: heel.append(d[i])
                    for q, u in delen or [(vak(d[i]), d[i])]: uit.setdefault(q, []).append((i, u, bool(delen)))
                continue
            if not k and not naam: raise ValueError(f'{s}: groep {n-1} heeft geen figuurnummer')
            uit.setdefault(k or namen.get(nummer(naam), nummer(naam)), []).extend((i, d[i], False) for i in g)
    return [(k, *[[u for _, u, los in sorted(uit[k], key=lambda t: t[0]) if los == w] for w in (False, True)]) for k in sorted(uit, key=orde)], heel, H
