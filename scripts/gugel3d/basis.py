"""Bouwstenen voor de platen van Gugel in 3D. Zie docs/leesboeken.md en scripts/build-gugel3d.py.

Maten zijn beeldpunten van de plaat (data/leesboeken/bladen), met y naar beneden; in het model is een beeldpunt een
millimeter. Het vooraanzicht ligt in het vlak x-z; y loopt van de kijker af, het muurvlak ligt op 0.
"""
import json, math, os, sys
from functools import lru_cache
from pathlib import Path
import numpy as np
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).parents[1]))
from boekgevels import *
from boekprofielen import lijn
from boekornament import motief, bolmotief

ROOT = Path(__file__).resolve().parents[2]
BLAD, LIGT = {}, {}


def blad(sleutel, naam, zicht=(-30, 12), hoogte=1500, ligt=0):
    """ligt: 1 is een vloer die van boven is getekend, -1 een zoldering die van onderen is getekend."""
    def zet(f):
        LIGT[sleutel] = ligt
        BLAD[sleutel] = (naam, list(zicht), hoogte, f); return f
    return zet


def pad(tekst):
    """Een profiel als tekst: `x,y` is een rechte lijn, `Acx,cy,x,y,+` een cirkelboog om (cx, cy) met de klok mee
    (- is ertegenin) `Bx1,y1,x2,y2,x,y` een vloeiende kromme en `^h:x,y` een boog met pijl h.
    Loopt de omtrek met de klok mee, dan is een positieve pijl bol en een negatieve hol.
    Zuivere leden tussen twee punten: `Hx,y` een kwartboog die horizontaal begint en verticaal eindigt, `Vx,y` andersom,
    `Sx,y` een ojief met horizontale einden (sima), `Rx,y` een ojief met verticale einden, `Th:x,y` een rondstaf (halve
    boog) die h naar links uitsteekt; met een negatieve h een keel."""
    p = []
    for w in tekst.split():
        w = w.lstrip('!')
        if w[0] in 'HVSRT':
            h, q = w[1:].split(':') if ':' in w else (0, w[1:]); x, y = map(float, q.split(',')); x0, y0 = p[-1]; h = float(h or 0); dx, dy = x-x0, y-y0
            if w[0] in 'HV':
                t = [i/7*math.pi/2 for i in range(1, 8)]; p += [(x0+dx*math.sin(a), y0+dy*(1-math.cos(a))) if w[0] == 'H' else (x0+dx*(1-math.cos(a)), y0+dy*math.sin(a)) for a in t]
            elif w[0] == 'T':
                p += [(x0+dx*(1-math.cos(a))/2-h*math.sin(a), y0+dy*(1-math.cos(a))/2) for a in (i/12*math.pi for i in range(1, 13))]
            else:
                k = h or .56; u, v = ((x0+k*dx, y0), (x-k*dx, y)) if w[0] == 'S' else ((x0, y0+k*dy), (x, y-k*dy))
                p += [((1-t)**3*x0+3*(1-t)**2*t*u[0]+3*(1-t)*t*t*v[0]+t**3*x, (1-t)**3*y0+3*(1-t)**2*t*u[1]+3*(1-t)*t*t*v[1]+t**3*y) for t in (i/14 for i in range(1, 15))]
            continue
        if w[0] == 'A':
            *g, r = w[1:].split(','); cx, cy, x, y = map(float, g); x0, y0 = p[-1]
            a0, a1 = math.atan2(y0-cy, x0-cx), math.atan2(y-cy, x-cx); r0, r1 = math.hypot(x0-cx, y0-cy), math.hypot(x-cx, y-cy)
            d = (a1-a0) % (2*math.pi) if r == '+' else -((a0-a1) % (2*math.pi)); n = max(3, math.ceil(abs(d)/math.radians(4)))
            p += [(cx+(r0+(r1-r0)*i/n)*math.cos(a0+d*i/n), cy+(r0+(r1-r0)*i/n)*math.sin(a0+d*i/n)) for i in range(1, n)]+[(x, y)]
        elif w[0] == 'B':
            x1, y1, x2, y2, x, y = map(float, w[1:].split(',')); x0, y0 = p[-1]; n = 18
            p += [((1-t)**3*x0+3*(1-t)**2*t*x1+3*(1-t)*t*t*x2+t**3*x, (1-t)**3*y0+3*(1-t)**2*t*y1+3*(1-t)*t*t*y2+t**3*y) for t in (i/n for i in range(1, n+1))]
        elif w[0] == '^':
            h, q = w[1:].split(':'); h = float(h); x, y = map(float, q.split(',')); x0, y0 = p[-1]; c = math.hypot(x-x0, y-y0); t = 4*math.atan(2*h/c); n = max(3, math.ceil(abs(t)/math.radians(9)))
            m = (c*c/4-h*h)/(2*h); nx, ny = (y-y0)/c, -(x-x0)/c; cx, cy = (x0+x)/2-nx*m, (y0+y)/2-ny*m
            for i in range(1, n):
                a = t*i/n; u, v = x0-cx, y0-cy; p.append((cx+u*math.cos(a)-v*math.sin(a), cy+u*math.sin(a)+v*math.cos(a)))
            p.append((x, y))
        else:
            p.append(tuple(map(float, w.split(','))))
    return p


def lid(b, tekst, rechts, H, diep=130, mat=NATUUR):
    """Een lijst in doorsnede: het profiel links, de steen loopt door tot `rechts`."""
    p = pad(tekst); q = Polygon([(x, H-y) for x, y in [*p, (rechts, p[-1][1]), (rechts, p[0][1])]])
    assert q.is_valid, tekst
    b.glad(mat, 0, 0, diep, q)


def hoek(b, p, X, H, diep=None, mat=NATUUR, kant=(), as_=None, voor=0):
    """Een lijst die links de hoek om gaat: `p` is de omtrek van de hoek in het aanzicht, de voorkant loopt door tot `X`.
    De lijst springt aan de zijkant even ver uit als aan de voorkant, met het verstek op 45 graden.
    `kant` geeft de tussenribben van een afgeknotte hoek (als deel van de uitsprong), gemeten vanaf `as_`."""
    b.X = X
    x0 = min(x for x, _ in p); Y = min(X-x0, max(diep or 200, max(x for x, _ in p)-x0+12)); hoogst, laagst = p[0][1], p[-1][1]; delen_ = []
    if not kant:
        for as__, om, a, e in ((0, [(x, H-y) for x, y in p]+[(x0+Y, H-laagst), (x0+Y, H-hoogst)], -x0-voor, Y-voor), (1, [(x-x0-voor, H-y) for x, y in p]+[(Y-voor, H-laagst), (Y-voor, H-hoogst)], x0+voor, X)):
            q = Polygon(om); q = q if q.is_valid else q.buffer(0); assert q.geom_type == 'Polygon', om
            delen_.append([mat, as__, round(a, 1), round(e, 1), rond(q), 1, 0, 0])
        b.d.append({'g': delen_}); return
    v = [1, *kant]; w = v[::-1]; ry = as_-x0; e = [(max(0., as_-x), H-y) for x, y in p]; om = rond(Polygon([*e, (-.01, H-laagst), (-.01, H-hoogst)]).buffer(0))
    delen_.append([mat, 3, [round(as_, 1), round(Y, 1), -1, 0], [round(as_, 1), round(ry, 1), -1, -w[0]], om])
    delen_ += [[mat, 3, [round(as_, 1), round(ry, 1), -v[i], -w[i]], [round(as_, 1), round(ry, 1), -v[i+1], -w[i+1]], om] for i in range(len(v)-1)]
    delen_.append([mat, 3, [round(as_, 1), round(ry, 1), -v[-1], -1], [round(X, 1), round(ry, 1), 0, -1], om])
    if Y > ry:
        delen_.append([mat, 0, round(ry, 1), round(Y, 1), [round(as_, 1), H-laagst, round(X, 1), H-hoogst]])
    b.d.append({'g': delen_})


def rond(q):
    return [int(v) if v == int(v) else v for v in (round(v, 1) for xy in list(q.simplify(.04).exterior.coords)[:-1] for v in xy)]


def volg(blad_, tekst, X, schaal):
    p = lijn(blad_, tekst, X, schaal) if '~' in tekst or blad_ < '018L' else [(x*schaal, y*schaal) for x, y in pad(tekst)]; OVER.setdefault(blad_, []).append(p); return p


def schuif(p, dx, dy=0):
    return [(x+dx, y+dy) for x, y in p]


def schuif3(b, van, d):
    """Alles vanaf onderdeel `van` d naar voren (negatief) of naar achteren schuiven."""
    for u in b.d[van:]:
        for c in (u['g'] if 'g' in u else [u]):
            if c[1] == 0:
                c[2], c[3] = round(c[2]+d, 2), round(c[3]+d, 2)
            elif c[1] == 1:
                k = c[5:7] if len(c) > 7 and c[7] == 0 else (0, 0); c[4] = [round(w+d, 2) if n % 2 == 0 else w for n, w in enumerate(c[4])]; c[2], c[3] = round(c[2]-k[0]*d, 2), round(c[3]-k[1]*d, 2)
            elif c[1] == 3:
                for e in (c[2], c[3]): e[1] = round(e[1]+d, 2)
            elif c[1] == 9: c[4][3] = round(c[4][3]+d, 2)
            elif c[1] == 10: c[4][2] = round(c[4][2]+d, 2)
            elif c[1] == 11: c[3] = round(c[3]+d, 2)


def lijsten(b, H, blad_, schaal, regels):
    """Per regel een figuur: het profiel, de rechterkant, en zo nodig de hoogte waaronder de hoek afgeknot is, met de tussenribben."""
    for r in regels:
        try:
            p = volg(blad_, r[0], r[1], schaal); X = r[1]*schaal
            if len(r) == 2:
                hoek(b, p, X, H); continue
            y, kant = r[2]*schaal, r[3]; i = next(i for i, q in enumerate(p) if q[1] >= y-.5)
            hoek(b, p[i:], X, H, kant=kant, as_=max(q[0] for q in p[i:]))
            if i:
                x0 = min(x for x, _ in p[i:]); t = p[:i+1]; d = min(x for x, _ in t)-x0; v = Bouw(); hoek(v, t, X, H)
                for c in v.d[0]['g']:                                  # het vierkante deel erboven staat even ver naar achteren
                    if c[1] == 0:
                        c[2] = round(c[2]+d, 1); c[3] = round(c[3]+d, 1)
                    else:
                        c[2] = round(c[2]-d, 1); c[4] = [round(u+d, 1) if n % 2 == 0 else u for n, u in enumerate(c[4])]
                b.d.append(v.d[0])
        except Exception as e:
            raise SystemExit(f'{blad_}: {r[0][:30]}: {e!r}')


def lagen(b, p, X, H, voegen, mat=7, diep=None, strek=80, voeg=2.5, hoekom=True, stoot=True, soort=None):
    """Een muur of sokkel in lagen: tussen de lintvoegen ligt het profiel in losse stenen, de hoek om in verband.
    `soort` geeft per laag een ander materiaal of een andere steenlengte: {laag: (materiaal, lengte)}."""
    b.X = X
    x0 = min(x for x, _ in p); Y = max(diep or 90, max(x for x, _ in p)-x0+25); top, bot = p[0][1], p[-1][1]
    vol = Polygon([*p, (X, bot), (X, top)]).buffer(0); v = [top-voeg, *voegen, bot+voeg]; groep = []
    for i, (a, e) in enumerate(zip(v, v[1:])):
        m, s = (soort or {}).get(i, (mat, strek)); q = vol.intersection(box(x0-9, a+voeg/2, X+9, e-voeg/2))
        for d in delen(q):
            r = [(x, H-y) for x, y in d.exterior.coords[:-1]]; l = min(x for x, _ in r); k = s*(.5 if i % 2 else 1); k = x0+k+s*max(0, math.ceil((max(x for x, y in d.exterior.coords if x < X-1)-x0+4-k)/s))
            if not hoekom:
                if m == 7 or s < 1e3:
                    x = l; xs = [x0+(s*(.5 if i % 2 else 1))]
                    while xs[-1] < X-6: xs.append(xs[-1]+s)
                    for g, h in zip([x0-9, *xs], [*xs, X+9]):
                        for t in delen(d.intersection(box(g+voeg/2, -9e3, h-voeg/2, 9e3))):
                            b.d.append([m, 0, 0, Y, rond(Polygon([(x, H-y) for x, y in t.exterior.coords]))])
                else:
                    b.d.append([m, 0, 0, Y, rond(Polygon(r))])
                continue
            k = min(k, X); xs = [k]
            while stoot and xs[-1] < X: xs.append(X if xs[-1]+s > X-8 else xs[-1]+s)
            if not stoot: xs = [k, X] if k < X else [k]
            links = d.intersection(box(x0-9, -9e3, x0+Y, 9e3)); voor = [(x-x0, H-y) for x, y in links.exterior.coords[:-1]] if links.geom_type == 'Polygon' else []
            if not voor:
                continue
            r = xs[0]-(voeg/2 if len(xs) > 1 else 0); g = []
            for n, u in ((0, delen(links.intersection(box(-9e3, -9e3, r, 9e3)))), (1, delen(links.intersection(box(-9e3, -9e3, r-.01, 9e3))))):
                g += [[m, n, round(x0 if n else -x0, 1), round(r if n else Y, 1), rond(Polygon([(x-(x0 if n else 0), H-y) for x, y in w.exterior.coords])), 1, 0, 0] for w in u]
            b.d.append({'g': g})
            for g, h in zip(xs, xs[1:]):
                b.d.append([m, 1, round(g+voeg/2, 1), round(h-(voeg/2 if h < X else 0), 1), rond(Polygon(voor))])
    # De specie ligt een beeldpunt terug.
    t = vol.buffer(-1.6, join_style=2).intersection(box(x0, top+1, X, bot-1))
    for d in delen(t):
        r = [(x, H-y) for x, y in d.exterior.coords[:-1]]
        if hoekom:
            links = d.intersection(box(x0-9, -9e3, x0+Y-1, 9e3))
            for u in delen(links):
                b.d.append({'g': [[MORTEL, 0, round(-x0, 1), round(Y-1, 1), rond(Polygon([(x, H-y) for x, y in u.exterior.coords])), 1, 0, 0], [MORTEL, 1, round(x0, 1), round(X-1, 1), rond(Polygon([(x-x0, H-y) for x, y in u.exterior.coords])), 1, 0, 0]]})
        else:
            b.d.append([MORTEL, 0, 1.5, Y-1.5, rond(Polygon(r))])


def versier(b, H, p, werk, schaal=1., hoog=2.6, mat=NATUUR):
    """Beeldhouwwerk op de voorkant van de lijst met profiel `p`: `werk` is een rij (motief, aantal, x0, y0, x1, y1).
    Elk stukje volgt de helling van de lijst; op een bolle of holle lijst steekt de achterkant er diep genoeg in."""
    for soort, n, *vak in werk:
        plat, bol = bolmotief(soort, [v*schaal for v in vak], n)
        for x, y, w, op, neer, draai, bolling, *punt in bol:
            if x+w*.6 > getattr(b, 'X', 9e3): continue
            z = [y-op+(op+neer)*i/6 for i in range(1, 6)]; d = [terug(p, v) for v in z]; k = max(-1.6, min(1.6, (d[-1]-d[0])/max(z[-1]-z[0], .5)))
            b.d.append([mat, 9, round(x, 1), round(H-y, 1), [round(v, 2) for v in (w, op, neer, max(u-k*(v-y) for u, v in zip(d, z)), bolling)]+([round(draai, 1), *punt] if draai or punt else []), *([round(-k, 3)] if abs(k) > .02 else [])])
        for q in plat:
            q = q.intersection(box(-9e3, -9e3, getattr(b, 'X', 9e3), 9e3))
            if q.is_empty or q.geom_type != 'Polygon':
                continue
            a, c = q.bounds[1], q.bounds[3]; z = [a+(c-a)*i/8 for i in range(9)]; y = [terug(p, v) for v in z]; k = max(-1.6, min(1.6, (y[-1]-y[0])/max(c-a, 1)))
            r = [u-k*v for u, v in zip(y, z)]; m, e = min(r), max(r)
            for d in zonder_gaten(q):
                b.d.append([mat, 0, round(m+k*H-hoog, 2), round(e+k*H+1.2, 2), rond(Polygon([(x, H-v) for x, v in d.exterior.coords])), round(-k, 3), round(-k, 3), 1])


def terug(p, z):
    """Hoe ver ligt de voorkant van profiel `p` op hoogte z achter het verste punt?"""
    w = [u[0]+(v[0]-u[0])*(z-u[1])/(v[1]-u[1]) for u, v in zip(p, p[1:]) if min(u[1], v[1]) <= z <= max(u[1], v[1]) and u[1] != v[1]]
    return (min(w) if w else p[0][0])-min(x for x, _ in p)


def recht(b, p, links, X, H, diep=25, mat=NATUUR):
    """Een lijst die rechtdoor loopt, zonder hoek: `p` is de doorsnede, van `links` tot `X`."""
    b.X = X
    x0 = min(x for x, _ in p); Y = max(x for x, _ in p)-x0+diep
    b.d.append([mat, 1, links, X, rond(Polygon([*[(x-x0, H-y) for x, y in p], (Y, H-p[-1][1]), (Y, H-p[0][1])]).buffer(0))])


def blokjes(b, p, H, vakken, uit=8, mat=NATUUR):
    """Tanden, kussens en andere rechthoekige stukken (x0, y0, x1, y1) die `uit` voor de lijst staan."""
    for x0, y0, x1, y1 in vakken:
        d = terug(p, (y0+y1)/2); b.d.append([mat, 0, round(d-uit, 1), round(d+1, 1), [x0, H-y1, x1, H-y0]])


def boss(b, p, H, vakken, hoog=12, rand=8, mat=NATUUR):
    """Een diamantkop: een vlakke rand met een piramide erop. Een half vak aan de rechterkant wordt recht afgesneden."""
    for x0, y0, x1, y1 in vakken:
        d = round(terug(p, (y0+y1)/2), 1); h = y1-y0; half = x1-x0 < .8*h
        if rand:
            b.d.append([mat, 0, round(d-3, 1), d+1, [x0, H-y1, x1, H-y0]]); d -= 3
        a, c = x0+rand, x1-(0 if half else rand); r = (h/2-rand)/hoog; q = [0, H-y1+rand, hoog, H-(y0+y1)/2, 0, H-y0-rand]
        if half:                                                       # afgesneden: linkervlak, boven- en ondervlak apart
            m, w, e = H-(y0+y1)/2, h/2-rand, 1/((h/2-rand)/hoog); t = min(c-a, w)
            b.d.append({'g': [[mat, 0, round(d+a*e, 2), d+1, [round(v, 1) for v in ([a, m-w, a+t, m-w+t, a+t, m+w-t, a, m+w] if w-t > .5 else [a, m-w, a+t, m, a, m+w])], round(-e, 4), 0, 0],
                *[[mat, 0, round(d-w*e+k*m*-e, 2), d+1, [round(v, 1) for v in [a, m+k*w, c, m+k*w, c, m+k*(w-t), a+t, m+k*(w-t)]], round(k*e, 4), 0, 1] for k in (1, -1)]]}); continue
        b.d.append([mat, 3, [a, d, round(r if half else (c-a)/2/hoog, 3), -1], [c, d, 0 if half else round(-(c-a)/2/hoog, 3), -1], q])


def paneel(b, H, x0, y0, X, y1, pane, Y=60, mat=NATUUR):
    """Een blok met een verdiept paneel: `pane` is (links, boven, onder, diepte, schuine rand)."""
    a, t, o, d, r = pane; z = lambda y: H-y; k = r/d
    b.d.append({'g': [[mat, 0, 0, Y, [x0, z(y1), a, z(y0)]], [mat, 0, 0, Y, [a, z(t), X, z(y0)]], [mat, 0, 0, Y, [a, z(y1), X, z(o)]], [mat, 0, d, Y, [a, z(o), X, z(t)]],
        [mat, 1, a, X, [0, z(t), d, z(t), d, z(t+r)], k, 0, 0], [mat, 1, a, X, [0, z(o), d, z(o-r), d, z(o)], k, 0, 0], [mat, 2, z(o), z(t), [a, 0, a+r, d, a, d], k, -k, 1]]})


def metsel(b, H, vak, n, strek=29, banden=(), los=(), diep=45, voeg=1.6, mat=7):
    """Een stuk muur in halfsteensverband: `n` lagen in het vak. `banden` = {laag: uitsprong}; `los` = [(omtrek, uitsprong[, diepte van het blokje])],
    vlakken die voor (positief) of achter (negatief) het muurvlak liggen en de lagen onderbreken."""
    x0, y0, x1, y1 = vak; h = (y1-y0)/n; banden = dict(banden); vlak = [Polygon(q[0]) if len(q[0]) != 4 or hasattr(q[0][0], '__len__') else box(*q[0]) for q in los]; weg = unary_union(vlak) if vlak else Polygon(); b.X = x1
    zet = lambda g, voor: [b.d.append([mat, 0, voor, diep, rond(Polygon([(x, H-y) for x, y in d.exterior.coords]))]) for d in zonder_gaten(g) if d.area > 6]
    for i in range(n):
        x = x0-(strek/2 if i % 2 else 0)
        while x < x1:
            e = x1 if x+strek > x1-7 else x+strek
            zet(box(max(x0, x+voeg/2), y0+i*h+voeg/2, e-(voeg/2 if e < x1 else 0), y0+(i+1)*h-voeg/2).difference(weg), -banden.get(i, 0)); x = e
    for g, q in zip(vlak, los):
        zet(g.buffer(-voeg/2, join_style=2) if q[1] else g, -q[1])
    for d in zonder_gaten(box(x0+1, y0+1, x1-1, y1-1).difference(weg.buffer(.3))):
        b.d.append([MORTEL, 0, 1.5, diep-1, rond(Polygon([(x, H-y) for x, y in d.exterior.coords]))])


def console(b, t, wand, x0, a, e, H, mat=NATUUR):
    """Een console onder een lijst: `t` is de zijkant, tot aan `wand`; aan de voorkant van a tot e, en om de hoek nog een."""
    v = [*t, (wand, t[-1][1]), (wand, t[0][1])]
    b.d.append([mat, 1, a, e, rond(Polygon([(x-x0, H-y) for x, y in v]).buffer(0))]); b.d.append([mat, 0, round(a-x0, 1), round(e-x0, 1), rond(Polygon([(x, H-y) for x, y in v]).buffer(0))])


def blok(b, H, punten, diep=70, mat=NATUUR):
    b.d.append([mat, 0, 0, diep, rond(Polygon([(x, H-y) for x, y in pad(punten)]))])


OVER = {}


def toon(s):
    """Met GUGEL_KIJK=<map>: de gevolgde lijnen over de scan, om na te kijken."""
    m = os.environ.get('GUGEL_KIJK')
    if m and s in OVER:
        from PIL import Image, ImageDraw
        f = Path(m)/f'foto/{s}.webp'; im = Image.open(f if f.exists() else ROOT/f'data/leesboeken/bladen/gugel-platen/{s}.webp').convert('RGB'); im = im if f.exists() else im.resize((im.width*2, im.height*2)); g = ImageDraw.Draw(im)
        for p in OVER[s]:
            g.line([(2*x+1, 2*y+1) for x, y in p], fill=(230, 0, 0), width=2)
        im.save(f'{m}/ov-{s}.png')
