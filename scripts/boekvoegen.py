"""Zet stenen uit een oude tekening op baksteenmaat, met overal dezelfde voeg.

De omtrekken uit de druk wisselen een paar millimeter, waardoor de ene stootvoeg dicht zit en de
andere te wijd is. Rechte stenen gaan op het moduleraster (kop + voeg = 115 mm, per kwart; in een
aanzicht ook de lagenmaat). Wat daar niet op past, zoals schuine en gewelfde stukken, houdt zijn
vorm; daarvan schuiven alleen de zijden, tot de voeg met de buren klopt.
"""
import math
import numpy as np
from shapely import affinity
from shapely.geometry import LineString, Polygon
from shapely.strtree import STRtree

VOEG, KWART, LAAG, ZOEK = 10, 57.5, 65, 34


def hoek(q):
    """Richting van de langste zijde van het omhullende blok, 0 tot 90 graden."""
    r = list(q.minimum_rotated_rectangle.exterior.coords); a, b = max(((r[0], r[1]), (r[1], r[2])), key=lambda s: math.dist(*s))
    return math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])) % 90


def recht(q):
    return q.area/max(q.minimum_rotated_rectangle.area, 1) > .9


def fase(v, stap, ruimte):
    """Schaal en verschuiving waarmee de randen v het beste op veelvouden van stap vallen."""
    v = np.asarray(v); top = (0, 1, 0)
    for s in np.linspace(1-ruimte, 1+ruimte, 121):
        z = np.exp(2j*np.pi*v*s/stap).mean(); r = abs(z)-.6*abs(s-1)
        if r > top[0]:
            top = (r, s, np.angle(z)/(2*np.pi)*stap)
    return top


def veld(lagen, schuin, ruim):
    return [(i, j) for i, l in enumerate(lagen) for j, q in enumerate(l) if recht(q) and abs((hoek(q)-schuin+45) % 90-45) < ruim]


def zijden(q):
    c = list(Polygon(q.exterior).simplify(2.5).exterior.coords)[:-1]
    if not Polygon(c).exterior.is_ccw:
        c = c[::-1]
    return c


def snijpunt(p, r, q, s):
    d = r[0]*s[1]-r[1]*s[0]
    if abs(d) <= 1e-9+.12*math.hypot(*r)*math.hypot(*s):
        return None
    t = ((q[0]-p[0])*s[1]-(q[1]-p[1])*s[0])/d
    return p[0]+t*r[0], p[1]+t*r[1]


def nieuw(c, schuif):
    """Veelhoek c met iedere zijde naar buiten geschoven: (begin, eind) per zijde."""
    n = len(c); lijn = []
    for i in range(n):
        a, b = c[i], c[(i+1) % n]; L = math.dist(a, b) or 1; nx, ny = (b[1]-a[1])/L, -(b[0]-a[0])/L; u, v = schuif[i]
        p = (a[0]+nx*u, a[1]+ny*u); q = (b[0]+nx*v, b[1]+ny*v); lijn.append((p, (q[0]-p[0], q[1]-p[1]), q))
    uit = []
    for i in range(n):
        (p, r, e), (q, s, _) = lijn[i-1], lijn[i]; x = snijpunt(p, r, q, s)
        uit.append(x if x and math.dist(x, c[i]) < 40 else ((e[0]+q[0])/2, (e[1]+q[1])/2))
    return uit


def ontspan(stenen, vast, rondes=8):
    """Schuif vrije zijden tot de afstand tot de buren gelijk is aan de voeg."""
    vorm = [zijden(q) for q in stenen]
    for ronde in range(rondes):
        P = [Polygon(c).buffer(0) for c in vorm]; T = STRtree(P); klaar = True; volgende = list(vorm)
        for i, c in enumerate(vorm):
            if vast[i]:
                continue
            schuif = []
            for k in range(len(c)):
                a, b = c[k], c[(k+1) % len(c)]; L = math.dist(a, b)
                if L < 12:
                    schuif.append((0, 0)); continue
                nx, ny = (b[1]-a[1])/L, -(b[0]-a[0])/L; d = []
                for t in ((.2, .8) if L > 45 else (.5,)):
                    x, y = a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t; straal = LineString([(x-nx*14, y-ny*14), (x+nx*ZOEK, y+ny*ZOEK)]); best = None
                    for j in T.query(straal):
                        if j == i:
                            continue
                        s = straal.intersection(P[j])
                        if not s.is_empty:
                            w = min((qx-x)*nx+(qy-y)*ny for g in getattr(s, 'geoms', [s]) for qx, qy in g.coords)
                            if best is None or w < best[0]:
                                best = (w, vast[j])
                    d.append(None if best is None else (best[0]-VOEG)*(1 if best[1] else .5))
                g = [v for v in d if v is not None]
                if not g:
                    schuif.append((0, 0)); continue
                d = [v if v is not None else g[0] for v in d]
                u, v = (d[0], d[0]) if len(d) == 1 else (d[0]-(d[1]-d[0])/3, d[1]+(d[1]-d[0])/3)
                schuif.append((max(-16, min(16, u)), max(-16, min(16, v))))
            if max(abs(v) for s in schuif for v in s) > .4:
                n = nieuw(c, schuif); p = Polygon(n)
                if p.is_valid and .6*stenen[i].area < p.area < 1.7*stenen[i].area:
                    volgende[i] = n; klaar = False
        vorm = volgende
        if klaar:
            break
    return [max(getattr(p, 'geoms', [p]), key=lambda g: g.area) for p in (Polygon(c).buffer(0) for c in vorm)]


def gelijk(lagen, soort):
    """Geef de lagen terug met stenen op maat en gelijke voegen, en hoeveel stenen op het raster staan."""
    alle = [q for l in lagen for q in l]
    if len(alle) < 3:
        return lagen, 0
    # De afstand tussen de getekende stenen, om van steen naar moduul te rekenen.
    T = STRtree(alle); g = [q.distance(alle[j]) for l in lagen for q in l for j in T.query(q.buffer(18)) if alle[j] is not q and any(alle[j] is x for x in l)]
    half = min(8, max(0, float(np.median([v for v in g if v < 18] or [6]))/2)); op = {}
    richtingen = [0] if soort == 'gevel' else []
    if soort == 'lagen':
        rest = [q for q in alle if recht(q)]
        while len(rest) >= 4 and len(richtingen) < 3:
            h = [hoek(q) for q in rest]; tel = [sum(abs((a-b+45) % 90-45) < 2.5 for b in h) for a in h]; k = int(np.argmax(tel))
            if tel[k] < 4:
                break
            m = h[k]+float(np.median([(b-h[k]+45) % 90-45 for b in h if abs((h[k]-b+45) % 90-45) < 2.5])); richtingen.append(0 if min(m, 90-m) < 1.2 else m)
            rest = [q for q, b in zip(rest, h) if abs((m-b+45) % 90-45) >= 2.5]
    schaal = None
    for w in richtingen:
        wie = [k for k in veld(lagen, w, 2.5) if k not in op]
        if len(wie) < 4:
            continue
        draai = {k: affinity.rotate(lagen[k[0]][k[1]], -w, origin=(0, 0)) for k in wie}; B = {k: q.bounds for k, q in draai.items()}
        fx = fase([v for b in B.values() for v in (b[0]-half, b[2]+half)], KWART, .07); fy = fase([v for b in B.values() for v in (b[1]-half, b[3]+half)], LAAG if soort == 'gevel' else KWART, .12 if soort == 'gevel' else .07)
        if soort == 'lagen':                             # een plattegrond heeft in beide richtingen dezelfde schaal
            s = schaal or (fx[1]*fx[0]+fy[1]*fy[0])/max(fx[0]+fy[0], .01); schaal = s
            fx, fy = [(abs(z.mean()), s, np.angle(z.mean())/(2*np.pi)*KWART) for z in (np.exp(2j*np.pi*np.array([v for b in B.values() for v in r(b)])*s/KWART) for r in (lambda b: (b[0]-half, b[2]+half), lambda b: (b[1]-half, b[3]+half)))]
        elif schaal is None:
            schaal = (fx[1], fy[1])
        for k, b in B.items():
            nu = []
            for lo, hi, (r, s, o), stap in ((b[0], b[2], fx, KWART), (b[1], b[3], fy, LAAG if soort == 'gevel' else KWART)):
                a, c = ((lo-half)*s-o)/stap, ((hi+half)*s-o)/stap; n = max(1, round(c-a)); m = round((a+c-n)/2)
                if r < .45 or abs((c-a)-n) > .34 or abs((a+c-n)/2-m) > .42:
                    nu = None; break
                nu.append((m*stap+o+VOEG/2, (m+n)*stap+o-VOEG/2))
            if nu:
                (a, c), (d, e) = nu; op[k] = affinity.rotate(Polygon([(a, d), (c, d), (c, e), (a, e)]), w, origin=(0, 0))
    if schaal is None:
        schaal = 1
    sx, sy = schaal if isinstance(schaal, tuple) else (schaal, schaal); uit = []
    for i, l in enumerate(lagen):
        los = [affinity.scale(q, sx, sy, origin=(0, 0)) for q in l]; v = [(i, j) in op for j in range(len(l))]
        nu = [op.get((i, j), los[j]) for j in range(len(l))]
        # Twee stenen op dezelfde plek: de slechtst passende gaat terug naar zijn eigen omtrek.
        for a in range(len(nu)):
            for b in range(a):
                if v[a] and v[b] and nu[a].intersects(nu[b]):
                    k = max((a, b), key=lambda n: nu[n].symmetric_difference(los[n]).area/los[n].area); nu[k] = los[k]; v[k] = False
        uit.append(ontspan(nu, v))
    return uit, len(op)
