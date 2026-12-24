"""Haal de omtrek van iedere steen uit een tekening van metselwerk.

Een steen is een wit vlak dat geheel door lijnen is omsloten. Een kruis (drieklezoor) of
arcering (klisklezoor) deelt zo'n vlak in stukjes; die worden weer samengevoegd. Wat aan
elkaar vastzit hoort bij één aanzicht of plattegrond ('groep').
"""
import json, math
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from shapely.geometry import Polygon, MultiPoint, box as rechthoek
from shapely.ops import unary_union
from shapely.strtree import STRtree
from skimage import measure, segmentation

DATA = Path(__file__).resolve().parents[1]/'data/leesboeken'


def beeld(boek, naam, schaal=3):
    """De tekening uit het schone blad, vergroot, als inktmasker."""
    p = DATA/f'bladen/{boek}/{naam[:4]}.json'; j = json.loads(p.read_text(encoding='utf-8'))
    im = Image.new('L', j['s'], 255); im.paste(Image.open(p.with_suffix('.webp')).convert('L'), tuple(j['b'][:2]))
    x, y, w, h = next(f[1:] for f in j['f'] if f[0] == naam+'.svg')
    c = im.crop([round(v) for v in (x-3, y-3, x+w+3, y+h+3)])
    return np.asarray(c.resize((c.width*schaal, c.height*schaal), Image.BICUBIC)).astype(np.float32)/255


def omtrek(mask, x0, y0, tol):
    m = np.pad(mask, 2)
    lijnen = measure.find_contours(ndimage.gaussian_filter(m.astype(np.float32), .8), .5)
    if not lijnen:
        return None
    c = max(lijnen, key=len); c = measure.approximate_polygon(c, tol)[:, ::-1]+[x0-2, y0-2]
    return Polygon(c[:-1]).buffer(0) if len(c) > 3 else None


def netjes(p, tol):
    """Maak een bijna-rechthoek echt haaks en haal overtollige hoeken weg."""
    r = p.minimum_rotated_rectangle
    if r.area and p.area/r.area > .9:
        return r
    return p.simplify(tol)


def beste(boek, naam, **opt):
    """Probeer lichtere lijnen en grotere onderbrekingen; houd wat de meeste nette stenen geeft."""
    top = (0, [])
    for drempel in (.62, .78, .88):
        for hals in (1.1, 1.8, 2.6, 3.6):
            r = stenen(boek, naam, **{'drempel': drempel, 'hals': hals, **opt})
            v = [Polygon(q) for g in r if len(g) > 2 for q in g]
            if not v:
                continue
            m = np.median([p.area for p in v])
            goed = sum(min(p.area, 2.5*m) for p in v if p.area/p.minimum_rotated_rectangle.area > .86)
            if goed > top[0]*1.03:
                top = (goed, r)
    return top[1]


def stenen(boek, naam, schaal=3, drempel=.62, min_deel=.12, hals=1.5, venster=None):
    """Geef [[polygoon, ...], ...]: per groep de stenen, in beeldpunten van het blad."""
    g = beeld(boek, naam, schaal)
    if venster:
        h, w = g.shape; a, b, c, d = venster; k = np.ones_like(g); s = np.s_[int(b*h):int(d*h), int(a*w):int(c*w)]; k[s] = g[s]; g = k
    inkt = g < drempel
    # Een lijn met een onderbreking lekt: knip het wit door waar de doorgang smaller is dan 2 x hals.
    groepen, n = ndimage.label(ndimage.binary_dilation(inkt, iterations=2))
    diep = ndimage.distance_transform_edt(~inkt)
    kern, m = ndimage.label(diep > hals*schaal)
    wit = segmentation.watershed(-diep, kern, mask=~inkt)
    rand = set(np.unique(np.r_[wit[0], wit[-1], wit[:, 0], wit[:, -1]]))
    vak = ndimage.find_objects(wit); opp = np.bincount(wit.ravel(), minlength=m+1)
    if m > 6000:
        return []
    delen = []
    for i in range(1, m+1):
        if i in rand or opp[i] < 14*schaal:
            continue
        s = vak[i-1]; mask = wit[s] == i
        p = omtrek(mask, s[1].start, s[0].start, .55*schaal)
        if p is None or p.is_empty or p.geom_type != 'Polygon':
            continue
        ys, xs = np.nonzero(mask); k = groepen[np.clip(s[0].start+ys[0]-2, 0, None), s[1].start+xs[0]]
        delen.append([p, int(k)])
    if not delen:
        return []
    # Driehoeken en strookjes: voeg samen tot een blok dat bijna een rechthoek is.
    lijn = 2.4*schaal
    vol = [d for d in delen if d[0].area/max(d[0].minimum_rotated_rectangle.area, 1) > .8]
    norm = np.median([d[0].area for d in vol]) if vol else np.median([d[0].area for d in delen])
    heel, los = [], []
    for p, k in delen:
        r = p.minimum_rotated_rectangle
        (heel if p.area > .42*norm and p.area/r.area > .72 else los).append([p, k])
    # Alleen snippers die elkaar over een flinke lengte raken horen bij dezelfde steen.
    dik = [p.buffer(lijn*.7) for p, _ in los]; buur = {i: set() for i in range(len(los))}
    if los:
        for i, j in zip(*STRtree(dik).query(dik, predicate='intersects')):
            if i < j and dik[i].intersection(dik[j]).area > .16*min(los[i][0].area, los[j][0].area)+lijn:
                buur[i].add(j); buur[j].add(i)
    open_ = set(buur)
    while open_:
        club = [open_.pop()]; rij = list(club)
        while rij and len(club) < 15:
            for j in buur[rij.pop()] & open_:
                open_.discard(j); club.append(j); rij.append(j)
        p, k = los[club[0]]
        heel.append([unary_union([los[c][0].buffer(lijn*.75) for c in club]).buffer(-lijn*.75), k] if len(club) > 1 else [p, k])
    uit = {}
    for p, k in heel:
        for q in ([p] if p.geom_type == 'Polygon' else list(p.geoms)):
            q = netjes(Polygon(q.exterior), .5*schaal)
            if q.area > min_deel*norm:
                uit.setdefault(k, []).append(q)
    # Groepen op echte aanraking: stenen die vlak naast elkaar liggen horen bij elkaar.
    alle = [q for v in uit.values() for q in v]; n = len(alle); ouder = list(range(n))
    def wortel(i):
        while ouder[i] != i:
            i = ouder[i]
        return i
    ruim = [q.buffer(lijn*.8) for q in alle]
    boom = STRtree(ruim)
    for i, j in zip(*boom.query(ruim, predicate='intersects')):
        if wortel(i) != wortel(j):
            ouder[wortel(i)] = wortel(j)
    sam = {}
    for i, q in enumerate(alle):
        sam.setdefault(wortel(i), []).append(q)
    # Een gearceerde steen blijft als gat achter: vul gaten ter grootte van een steen.
    for v in sam.values():
        u = unary_union([q.buffer(lijn*.8, join_style=2) for q in v])
        for vlak in (u.geoms if hasattr(u, 'geoms') else [u]):
            for gat in vlak.interiors:
                q = Polygon(gat).buffer(lijn*.3, join_style=2)
                if min_deel*norm < q.area < 1.6*norm and q.area/q.minimum_rotated_rectangle.area > .7:
                    v.append(netjes(q, .5*schaal))
    res = [[[(x/schaal, y/schaal) for x, y in q.exterior.coords[:-1]] for q in v] for v in sam.values()]
    res.sort(key=lambda v: (round(min(y for q in v for _, y in q)/40), min(x for q in v for x, _ in q)))
    return res
