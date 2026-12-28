"""Van gescande inkt naar hartlijnen: drempel, skelet, paden en zwarte vlakken.
boekherken.py maakt er tekenobjecten van.
"""
import math
from collections import defaultdict

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from skimage.measure import approximate_polygon, find_contours

UP = 3                                   # vergroting waarop de hartlijn wordt gezocht
AROUND = [(-1, 0), (0, 1), (1, 0), (0, -1), (-1, 1), (1, 1), (1, -1), (-1, -1)]


def trace(skel):
    """Volg het skelet van knoop naar knoop. Geeft paden als lijsten (y, x)."""
    pts = set(map(tuple, np.argwhere(skel).tolist()))
    def near(p):
        out = [(p[0]+dy, p[1]+dx) for dy, dx in AROUND[:4] if (p[0]+dy, p[1]+dx) in pts]
        for dy, dx in AROUND[4:]:
            q = (p[0]+dy, p[1]+dx)
            # Een schuine stap telt alleen als er geen rechte omweg is.
            if q in pts and (p[0]+dy, p[1]) not in pts and (p[0], p[1]+dx) not in pts:
                out.append(q)
        return out
    links = {p: near(p) for p in pts}
    nodes = {p for p, n in links.items() if len(n) != 2}
    done, paths = set(), []
    def walk(a, b):
        path = [a, b]
        while path[-1] not in nodes:
            n = [q for q in links[path[-1]] if q != path[-2]]
            if not n or n[0] == path[0]:
                path += n[:1]; break
            path.append(n[0])
        return path
    for p in sorted(nodes):
        for q in links[p]:
            if (p, q) in done:
                continue
            path = walk(p, q); done.add((path[0], path[1])); done.add((path[-1], path[-2])); paths.append(path)
    paths += [[p, p] for p in nodes if not links[p]]        # een punt
    seen = {p for path in paths for p in path} | nodes
    for p in sorted(pts):
        if p not in seen:
            path = walk(p, links[p][0]); seen.update(path); paths.append(path)
    return paths, nodes, links


def simplify(p, tol):
    """Douglas-Peucker; geeft de nummers van de punten die blijven."""
    keep = {0, len(p)-1}; todo = [(0, len(p)-1)]
    while todo:
        a, b = todo.pop()
        if b-a < 2:
            continue
        d = p[b]-p[a]; n = float(d@d); q = p[a+1:b]-p[a]
        at = np.clip(q@d/n, 0, 1) if n > 1e-9 else np.zeros(len(q))
        dist = np.hypot(q[:, 0]-at*d[0], q[:, 1]-at*d[1])
        k = int(dist.argmax())
        if dist[k] > tol:
            keep.add(a+1+k); todo += [(a, a+1+k), (a+1+k, b)]
    return sorted(keep)


def direction(path, end, reach=14):
    p = path if end == 0 else path[::-1]
    a, b = p[0], p[min(len(p)-1, reach)]
    v = (b[0]-a[0], b[1]-a[1]); n = math.hypot(*v) or 1
    return v[0]/n, v[1]/n


def chain(paths):
    """Laat een lijn doorlopen over een kruising: verbind de twee takken in elkaars verlengde."""
    ends = defaultdict(list)
    for i, p in enumerate(paths):
        ends[p[0]].append((i, 0)); ends[p[-1]].append((i, 1))
    link = {}
    for at, es in ends.items():
        pairs = []
        for a in range(len(es)):
            for b in range(a+1, len(es)):
                if es[a][0] == es[b][0]:
                    continue
                u, v = direction(paths[es[a][0]], es[a][1]), direction(paths[es[b][0]], es[b][1])
                c = u[0]*v[0]+u[1]*v[1]
                if c < -.9 or len(es) == 2:
                    pairs.append((c, es[a], es[b]))
        for c, a, b in sorted(pairs):
            if a not in link and b not in link:
                link[a] = b; link[b] = a
    # Kleine onderbrekingen in de inkt: twee losse einden recht tegenover elkaar.
    loose = [(p, es[0]) for p, es in ends.items() if len(es) == 1]
    if len(loose) > 1:
        tree = cKDTree([p for p, _ in loose]); pairs = []
        for a, b in tree.query_pairs(2.6*UP):
            (p, i), (q, j) = loose[a], loose[b]
            if i[0] == j[0]:
                continue
            u, v = direction(paths[i[0]], i[1]), direction(paths[j[0]], j[1])
            gap = math.hypot(q[0]-p[0], q[1]-p[1]); w = ((q[0]-p[0])/gap, (q[1]-p[1])/gap)
            if -(u[0]*w[0]+u[1]*w[1]) > .8 and v[0]*w[0]+v[1]*w[1] > .8:
                pairs.append((gap, i, j))
        for gap, i, j in sorted(pairs):
            if i not in link and j not in link:
                link[i] = j; link[j] = i
    out, used = [], set()
    order = sorted(range(len(paths)), key=lambda i: ((i, 0) in link) + ((i, 1) in link))
    for i in order:
        if i in used:
            continue
        end = 0 if (i, 0) not in link else 1
        cur, full = (i, end), []
        while cur and cur[0] not in used:
            used.add(cur[0]); p = paths[cur[0]] if cur[1] == 0 else paths[cur[0]][::-1]
            full += p if not full or full[-1] != p[0] else p[1:]
            cur = link.get((cur[0], 1-cur[1]))
        out.append(full)
    return out


def ink_of(image):
    """image: grijswaarden 0 (inkt) - 1 (papier). Geeft de inkt en de halve dikte, UP keer vergroot."""
    big = np.clip(ndimage.zoom(image.astype(np.float32), UP, order=3, mode='nearest', grid_mode=True), 0, 1)
    big = ndimage.gaussian_filter(big, .8)
    # Drempel halverwege de lijn en het papier ernaast: zo blijven dunne grijze lijnen heel
    # en houdt een dichte arcering wit tussen de strepen.
    r = 2*3*UP+1
    lo = ndimage.gaussian_filter(ndimage.minimum_filter(big, r), UP)
    hi = ndimage.gaussian_filter(ndimage.maximum_filter(big, r), UP)
    depth = hi-lo
    half = big < lo+.52*depth
    faint, sure = half & (depth > .13) & (big < .93), half & (depth > .24) & (big < .84)
    marks, n = ndimage.label(faint, structure=np.ones((3, 3)))
    ok = np.zeros(n+1, bool); ok[np.unique(marks[sure])] = True; ok[0] = False
    ink = ok[marks] | (big < .3)
    marks, n = ndimage.label(ink, structure=np.ones((3, 3)))
    if not n:
        return ink, np.zeros(ink.shape, np.float32)
    size = np.bincount(marks.ravel()); small = size < 1.5*UP*UP; small[0] = False
    ink &= ~small[marks]
    holes, n = ndimage.label(~ink)
    size = np.bincount(holes.ravel()); tiny = size < 1.2*UP*UP; tiny[0] = False
    ink |= tiny[holes]
    return ink, ndimage.distance_transform_edt(ink)


def areas_of(ink, wide):
    """Zwarte vlakken als contouren."""
    # Zwarte vlakken: wat dikker is dan een lijn.
    core = wide > 2.6*UP
    solid = np.zeros_like(ink)
    if core.any():
        marks, n = ndimage.label(core); size = np.bincount(marks.ravel())
        ok = size > 14*UP*UP; ok[0] = False
        core = ok[marks]
        if core.any():
            solid = (ndimage.distance_transform_edt(~core) <= 2.6*UP+1) & ink
    areas = []
    if solid.any():
        for c in find_contours(np.pad(ndimage.gaussian_filter(solid.astype(np.float32), 1.2), 1), .5):
            c = approximate_polygon(c, .55*UP)
            if len(c) > 3:
                areas.append([((x-1+.5)/UP, (y-1+.5)/UP) for y, x in c])
    return solid, areas
