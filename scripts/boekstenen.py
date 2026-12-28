"""Haal de omtrek van iedere steen uit een tekening van metselwerk.

Een steen is een wit vlak dat geheel door lijnen is omsloten. Een kruis (drieklezoor) of
arcering (klisklezoor) deelt zo'n vlak in stukjes; die worden weer samengevoegd. Wat aan
elkaar vastzit hoort bij één aanzicht of plattegrond ('groep').
"""
import json, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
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


def knip(p, inkt, klein):
    """Naast elkaar liggende drieklezoren zijn samen een blok: knip waar een doorgaande lijn staat."""
    c = list(p.minimum_rotated_rectangle.exterior.coords)
    for a, b, d in ((c[0], c[1], c[3]), (c[1], c[2], c[0])):         # van a naar b schuiven, de lijn loopt van a naar d
        L, B = math.dist(a, b), math.dist(a, d)
        if L < 1.6*klein or B < .5*klein:
            continue
        u = np.array([(b[0]-a[0])/L, (b[1]-a[1])/L]); w = np.array([(d[0]-a[0])/B, (d[1]-a[1])/B]); v = np.arange(.08*B, .92*B, 1.)
        x = np.arange(klein*.55, L-klein*.55, 1.); P = np.array(a)+x[:, None, None]*u+v[None, :, None]*w
        X, Y = [np.clip(np.rint(P[..., k]).astype(int), 0, inkt.shape[1-k]-1) for k in (0, 1)]; vol = ndimage.maximum_filter1d(inkt[Y, X].astype(np.uint8), 5, axis=0).mean(1)
        plek = []
        for i in np.argsort(-vol, kind='stable'):
            if vol[i] < .78:
                break
            if all(abs(x[i]-q) > klein*.5 for q in plek):
                zelfde = np.nonzero((np.abs(x-x[i]) < 7) & (vol >= .78))[0]; plek.append(float(x[zelfde].mean()))
        if plek:
            uit, rand = [], [-9., *sorted(plek), L+9]
            for lo, hi in zip(rand, rand[1:]):
                h = [np.array(a)+u*s+w*t for s, t in ((lo+2, -9), (hi-2, -9), (hi-2, B+9), (lo+2, B+9))]; q = p.intersection(Polygon(h))
                uit += [k for g in getattr(q, 'geoms', [q]) if g.geom_type == 'Polygon' and g.area > .2*klein*klein for k in knip(g, inkt, klein)]
            return uit
    return [p]


def lijnen(donker, a, b, d):
    """Per plek van a naar b: welk deel van de lijn evenwijdig aan a-d donkerder is dan het papier ernaast."""
    L, B = math.dist(a, b), math.dist(a, d); u = np.array([(b[0]-a[0])/L, (b[1]-a[1])/L]); w = np.array([(d[0]-a[0])/B, (d[1]-a[1])/B])
    P = np.array(a)+np.arange(0, L+1)[:, None, None]*u+np.arange(.1*B, .9*B, 1.)[None, :, None]*w
    v = ndimage.map_coordinates(donker, [P[..., 1], P[..., 0]], order=1, mode='nearest'); top = ndimage.maximum_filter1d(v, 5, axis=0)
    return (top-ndimage.percentile_filter(v, 30, size=(41, 1)) > .035).mean(1), v.mean(1)


def nabewerking(boek, naam, groepen, schaal=3):
    """Plattegronden: lichte voegen alsnog knippen, happen uit een steen dichten en overgeslagen stenen aanvullen."""
    donker = 1-beeld(boek, naam, schaal); uit = []
    def op_lijn(a, b):
        n = max(3, int(math.dist(a, b))); t = np.linspace(.08, .92, n); k = int(1.6*schaal)
        X, Y = a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t; H, W = donker.shape
        return np.mean([donker[max(0, int(y)-k):int(y)+k+1, max(0, int(x)-k):int(x)+k+1].max(initial=0) > .2 for x, y in zip(X, Y) if 0 <= x < W and 0 <= y < H] or [0])
    def op_hoek(r):
        k = int(2.4*schaal); return all(donker[max(0, int(y)-k):int(y)+k+1, max(0, int(x)-k):int(x)+k+1].max(initial=0) > .2 for x, y in r.exterior.coords[:-1])
    for g in groepen:
        G = [Polygon([(x*schaal, y*schaal) for x, y in q]).buffer(0) for q in g]; G = [q for q in G if q.geom_type == 'Polygon' and q.area > 0]
        if len(G) < 3:
            uit.append(g); continue
        zij = [sorted((math.dist(c[0], c[1]), math.dist(c[1], c[2]))) for c in (list(q.minimum_rotated_rectangle.exterior.coords) for q in G)]
        klein = float(np.median([a for a, _ in zij])); heel = 2*klein*klein
        for i, q in enumerate(G):                                    # een hap of een halve steen: neem de getekende rechthoek
            if q.is_empty:
                continue
            r = q.minimum_rotated_rectangle
            if q.area/r.area > .97 or r.area > 1.15*heel:
                continue
            snip = [j for j, p in enumerate(G) if j != i and p.area < .8*q.area and p.intersection(r).area > .7*p.area]
            ander = unary_union([p for j, p in enumerate(G) if j != i and j not in snip and p.distance(r) < 1])
            for vorm in (r, q.convex_hull):
                if vorm.intersection(ander).area < .05*vorm.area and (vorm is not r or op_hoek(r) and min(op_lijn(a, b) for a, b in zip(r.exterior.coords, r.exterior.coords[1:])) > .7):
                    G[i] = vorm
                    for j in snip:
                        if G[j].intersection(vorm).area > .7*G[j].area:
                            G[j] = Polygon()
                    break
        def smal(q):
            c = list(q.minimum_rotated_rectangle.exterior.coords); return min(math.dist(c[0], c[1]), math.dist(c[1], c[2]))
        G = [q for q in G if not q.is_empty and (q.area > .2*heel or smal(q) > .2*klein)]      # strepen van een arcering
        nieuw = []
        for q in G:                                                  # langer dan een hele steen: zoek de lichte voeg
            r = q.minimum_rotated_rectangle; c = list(r.exterior.coords); a, b, d = (c[0], c[1], c[3]) if math.dist(c[0], c[1]) > math.dist(c[1], c[2]) else (c[1], c[2], c[0])
            L, B = math.dist(a, b), math.dist(a, d); snee = []
            if q.area > 1.15*heel and q.area/r.area > .85:
                for a, b, d in ((a, b, d), (a, d, b)):
                    L = math.dist(a, b); vol, gem = lijnen(donker, a, b, d); m = int(max(5*1.5, .2*klein)); snee = []
                    for i in np.argsort(-vol[m:len(vol)-m]-gem[m:len(vol)-m], kind='stable')+m:
                        if vol[i] < .8:
                            continue
                        if all(abs(i-k) > .25*klein for k in snee):
                            snee.append(int(i))
                    if snee:
                        break
            if not snee:
                nieuw.append(q); continue
            u, w = [np.array([(e[0]-a[0]), (e[1]-a[1])])/math.dist(a, e) for e in (b, d)]; B = math.dist(a, d); grens = [-9, *sorted(snee), L+9]
            for lo, hi in zip(grens, grens[1:]):
                k = q.intersection(Polygon([np.array(a)+u*x+w*y for x, y in ((lo+1.5, -9), (hi-1.5, -9), (hi-1.5, B+9), (lo+1.5, B+9))]))
                nieuw += [e for e in getattr(k, 'geoms', [k]) if e.geom_type == 'Polygon' and e.area > .05*heel]
        # Een vak met aan alle zijden een lijn is een steen die bij het lezen is weggelekt of gearceerd was.
        U = unary_union(nieuw).buffer(2.4*schaal, join_style=2); a, b, c, d = [int(v) for v in U.bounds]; a, b = max(0, a-20), max(0, b-20); stuk = donker[b:d+20, a:c+20]
        for grens, maal in ((.12, 0), (.06, 0), (.12, 1), (.2, 1), (.2, 3)):
            vrij = ~ndimage.binary_dilation(stuk > grens, iterations=maal) if maal else stuk <= grens
            vakken, _ = ndimage.label(vrij)
            for k, vlak in enumerate(ndimage.find_objects(vakken), 1):
                m = vakken[vlak] == k
                if not .08*heel < m.sum() < 1.2*heel:
                    continue
                q = omtrek(m, a+vlak[1].start, b+vlak[0].start, .8*schaal)
                if q is None or q.geom_type != 'Polygon' or q.area/q.minimum_rotated_rectangle.area < .85:
                    continue
                r = q.minimum_rotated_rectangle.buffer(maal, join_style=2); om = r.buffer(.8*schaal, join_style=2)
                if smal(r) > .18*klein and U.distance(r) < 2 and r.intersection(unary_union(nieuw)).area < .08*r.area and min(op_lijn(x, y) for x, y in zip(om.exterior.coords, om.exterior.coords[1:])) > .8:
                    nieuw.append(r)
        sluit = lambda d, p: p.buffer(d, join_style=2).buffer(-d, join_style=2)
        U = sluit(2.4*schaal, unary_union(nieuw)); gat = sluit(.55*klein, U).difference(U.buffer(.8*schaal, join_style=2)).buffer(-.12*klein, join_style=2).buffer(.12*klein, join_style=2)
        for q in getattr(gat, 'geoms', [gat]):
            if q.geom_type != 'Polygon' or not .1*heel < q.area < 1.2*heel:
                continue
            r = q.minimum_rotated_rectangle.buffer(.8*schaal, join_style=2)
            if q.area/r.area > .8 and min(op_lijn(x, y) for x, y in zip(r.exterior.coords, r.exterior.coords[1:])) > .7 and r.intersection(unary_union(nieuw)).area < .1*r.area:
                nieuw.append(r.buffer(-.8*schaal, join_style=2))
        uit.append([[(x/schaal, y/schaal) for x, y in q.exterior.coords[:-1]] for q in nieuw])
    return uit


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


def stenen(boek, naam, schaal=3, drempel=.62, min_deel=.12, hals=1.5, venster=None, club=90):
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
    kort = math.sqrt(norm/2); heel, los = [], []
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
        groep = [open_.pop()]; rij = list(groep)
        while rij and len(groep) < club:
            for j in buur[rij.pop()] & open_:
                open_.discard(j); groep.append(j); rij.append(j)
        p, k = los[groep[0]]
        if len(groep) == 1:
            heel.append([p, k]); continue
        blok = unary_union([los[c][0].buffer(lijn*.75) for c in groep]).buffer(-lijn*.75)
        heel += [[q, k] for g in getattr(blok, 'geoms', [blok]) for q in knip(g, inkt, kort)]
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
    # Een gearceerde steen aan de rand is geen gat: een vlak vol strepen binnen de omtrek van de tekening.
    dek = Image.new('1', inkt.shape[::-1]); pen = ImageDraw.Draw(dek)
    for v in sam.values():
        for q in v:
            pen.polygon([(x, y) for x, y in q.exterior.coords], fill=1)
    over = ndimage.binary_fill_holes(ndimage.binary_closing(np.pad(inkt, 9), iterations=3))[9:-9, 9:-9] & ~ndimage.binary_dilation(np.asarray(dek), iterations=int(1.2*schaal))
    streep, aantal = ndimage.label(ndimage.binary_opening(over, iterations=int(3*schaal)))
    for i, vlak in enumerate(ndimage.find_objects(streep), 1):
        m_ = streep[vlak] == i; deel = inkt[vlak][m_].mean()
        if not min_deel*norm < m_.sum() < 1.6*norm or not .18 < deel < .75:
            continue
        p = omtrek(m_, vlak[1].start, vlak[0].start, .8*schaal)
        if p is None or p.geom_type != 'Polygon' or p.area/max(p.minimum_rotated_rectangle.area, 1) < .8:
            continue
        dichtst = min(sam.values(), key=lambda v: min(q.distance(p) for q in v))
        if min(q.distance(p) for q in dichtst) < 2*lijn:
            dichtst.append(netjes(p, .5*schaal))
    res = [[[(x/schaal, y/schaal) for x, y in q.exterior.coords[:-1]] for q in v] for v in sam.values()]
    res.sort(key=lambda v: (round(min(y for q in v for _, y in q)/40), min(x for q in v for x, _ in q)))
    return res
