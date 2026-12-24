"""Bouw de tekeningen van Gugels platen op als 3D-modellen: elke figuur van een blad op zijn plaats in de tekening.

    python scripts/build-gugel3d.py [blad ...]

Schrijft data/leesboeken/3d/gugel-platen-stenen.json. Maten zijn beeldpunten van de plaat (data/leesboeken/bladen),
met y naar beneden; in het model is een beeldpunt een millimeter. Bouwstenen staan in scripts/boekgevels.py.
"""
import json, math, os, sys
from pathlib import Path
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).parent))
from boekgevels import *
from boekprofielen import lijn
from boekornament import motief

ROOT = Path(__file__).resolve().parents[1]; DOEL = ROOT/'data/leesboeken/3d/gugel-platen-stenen.json'
BLAD = {}


def blad(sleutel, naam, zicht=(-30, 12), hoogte=1500):
    def zet(f):
        BLAD[sleutel] = (naam, list(zicht), hoogte, f); return f
    return zet


def pad(tekst):
    """Een profiel als tekst: `x,y` is een rechte lijn, `Acx,cy,x,y,+` een cirkelboog om (cx, cy) met de klok mee
    (- is ertegenin) `Bx1,y1,x2,y2,x,y` een vloeiende kromme en `^h:x,y` een boog met pijl h.
    Loopt de omtrek met de klok mee, dan is een positieve pijl bol en een negatieve hol."""
    p = []
    for w in tekst.split():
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
    p = lijn(blad_, tekst, X, schaal); OVER.setdefault(blad_, []).append(p); return p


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
        for q in motief(soort, [v*schaal for v in vak], n):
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
        im = Image.open(ROOT/f'data/leesboeken/bladen/gugel-platen/{s}.webp').convert('RGB'); im = im.resize((im.width*2, im.height*2)); g = ImageDraw.Draw(im)
        for p in OVER[s]:
            g.line([(2*x+1, 2*y+1) for x, y in p], fill=(230, 0, 0), width=3)
        im.save(f'{m}/ov-{s}.png')


@blad('003L', 'Bouwkunstige leden: rondstaven, kwartronden en hollijsten')
def _(b, H):
    for t, r in (
        ('225,170 225,198 A218,322,225,445,- 225,476', 300),
        ('454,170 454,198 A454,322,386,425,- 326,425 326,476', 494),
        ('671,170 671,198 A692,327,562,327,- A655,327,638,418,- 560,418 560,476', 715),
        ('877,165 877,195 A877,297,779,297,- A936,297,859,434,- 777,434 777,476', 915),
        ('93,544 93,571 104,571 A290,571,290,757,- 290,790', 315),
        ('350,544 350,570 361,571 A550,580,479,754,- 479,790', 522),
        ('568,544 568,571 586,571 586,577 A590,599,568,600,- B568,645,630,712,695,754 689,757 689,790', 728),
        ('871,541 871,571 B800,600,763,665,761,715 B761,735,768,747,782,751 760,760 760,790', 909),
        ('90,853 90,881 A90,1065,274,1065,+ 287,1066 287,1101', 308),
        ('361,853 361,881 A361,972,429,911,+ A312,1017,463,1062,+ 492,1062 492,1101', 520),
        ('549,855 549,883 A549,1019,679,1064,+ 711,1064 711,1101', 744),
        ('771,855 771,881 A777,978,770,1076,+ 770,1101', 907),
        ('175,1167 175,1191 A175,1286,114,1359,+ 90,1359 90,1407', 299),
        ('427,1169 427,1195 A427,1242,474,1242,+ A325,1240,349,1386,+ 349,1411', 492),
        ('522,1170 522,1216 547,1216 A606,1291,606,1386,+ 606,1413', 727),
        ('753,1171 753,1198 B815,1215,864,1275,865,1330 B865,1355,852,1377,834,1378 834,1418', 905)):
        lid(b, t, r, H)


@blad('004L', 'Bouwkunstige leden: ojieven en samengestelde leden')
def _(b, H):
    for t, r in (
        ('132,180 132,235 A132,312,210,312,+ A289,312,289,389,- 289,422', 335),
        ('422,180 422,233 A394,338,499,309,+ A606,281,578,386,- 578,422', 640),
        ('703,177 703,230 A703,349.4,813,303,+ A925,264.6,925,383,- 925,419', 994),
        ('396,497 396,541 A396,664,289,603,- A135,514.3,135,692,+ 135,758', 441),
        ('493,497 493,561 547,561 A624,561,624,638,- A624,714,702,714,+ 741,714 741,758', 785),
        ('838,495 838,526 880,533 A880,575,880,616,- A880,658,893,697,+ 925,727 925,758', 994),
        ('390,825 390,897 362,897 A269,897,269,990,+ A269,1081,176,1081,- 135,1081 135,1143', 421),
        ('609,825 609,885 597,897 A563,929,592,967,+ 543,1001 A566,1043,543,1081,- 471,1081 471,1143', 681),
        ('736,825 736,877 791,877 A802,927,771,968,- A940,714,826,998,- B845,1006,866,1013,881,1024 A849,1066,891,1095,+ 925,1095 925,1147', 994),
        ('135,1208 135,1233 147,1233 A323,1233,232,1381,- A276,1399,323,1399,+ 323,1437', 369),
        ('411,1209 411,1233 440,1233 B433,1242,431,1250,432,1262 B433,1300,475,1338,517,1352 522,1347 B521,1328,537,1314,558,1314 B590,1316,610,1338,612,1360 617,1404 625,1412 617,1417 617,1440', 662),
        ('711,1211 A737,1236,703,1245,- A836,1211,791,1332,- A825,1339,856,1326,+ 867,1365 A925,1341,925,1402,- 925,1446', 994)):
        lid(b, t, r, H)


SOKKELS_3 = [
    ('121,180 121,367 108,367 108,481', 188), ('246,180 246,307 235,307 235,418 225,418 225,481', 312), ('367,180 367,243 !358.5,243 !358.5,308 348,308 348,481', 428),
    ('497,180 497,243 485,243 485,307 476,307 476,430 464,430 464,482', 555), ('620,186 620,240 609,240 609,402 598,402 598,438 583,438 583,481', 680),
    ('744,180 744,240 714,240 714,266 729,266 729,425 707,425 707,480', 810), ('872,170 872,266 860,266 832,476', 924),
    ('990,170 990,238 !964,238 !964,264 980,264 !963,422 !946,422 942,475', 1034), ('1232,170 1232,354 1177,354 1177,391 !1184,391 !1184,396 !1124,396 !1124,431 !1070,433 1070,475', 1303),
    ('1423,205 1423,391 1353,391 !1353,404 !1363,404 !1363,473', 1475),
    ('219,555 219,628 202,635 ~137,735 137,766 116,773 116,855', 383), ('520,555 520,630 498,637 498,656 ~520,680 ~446,745 446,772 418,780 418,852', 612),
    ('722,555 722,628 708,635 708,656 ~670,700 ~704,765 664,775 664,851', 818), ('938,565 938,625 922,633 922,651 934,658 ~867,725 ~884,762 854,772 854,851', 1010),
    ('1181,550 1181,620 1168,628 1168,640 1173,648 ~1112,690 ~1066,735 ~1080,762 1052,773 1052,848', 1245, 648, [.55]), ('1403,560 1403,620 ~1286,722 ~1307,750 1275,765 1275,845', 1490, 620, [.66, .33]),
    ('255,922 255,1040 231,1050 228,1060 ~240,1080 ~134,1145 ~147,1166 117,1180 117,1262', 385, 1082, [.67, .32]), ('564,935 564,1018 547,1024 547,1040 ~427,1152 427,1172 406,1180 406,1262', 620, 1041, [.55]),
    ('770,922 770,995 743,1013 ~769,1045 ~704,1085 704,1108 ~641,1155 ~652,1174 640,1182 640,1262', 822), ('988,920 988,992 979,998 ~908,1074 908,1088 ~860,1130 ~876,1157 849,1168 849,1257', 1048, 998, [.55]),
    ('1241,915 1241,988 1220,995 1220,1008 1230,1020 ~1126,1095 ~1138,1117 1126,1130 ~1078,1177 1078,1255', 1297, 1020, [.75, .38]),
    ('1415,915 1415,985 1392,1005 1392,1013 ~1363,1045 ~1391,1075 ~1342,1150 1342,1172 1321,1184 1321,1255', 1488),
    ('276,1332 276,1418 270,1424 ~243,1462 ~255,1480 ~138,1580 138,1592 113,1605 113,1687', 383, 1480, [.5]), ('540,1332 540,1420 522,1426 522,1445 534,1455 ~441,1545 ~455,1565 442,1575 ~396,1622 396,1685', 596, 1455, [.52]),
    ('764,1318 764,1395 ~744,1412 744,1424 ~722,1450 ~735,1475 ~661,1555 661,1566 ~632,1598 ~653,1622 625,1632 625,1685', 821), ('944,1318 944,1390 ~920,1412 920,1422 ~896,1450 ~919,1477 ~881,1545 881,1555 ~848,1595 ~876,1627 845,1638 845,1685', 1010),
    ('1126,1325 1126,1352 1115,1356 1115,1415 1104,1424 ~1075,1505 1081,1515 1080,1530 ~1056,1580 1054,1595 1046,1600 1046,1682', 1208),
    ('1413,1320 1413,1350 1402,1356 1402,1372 ~1384,1390 ~1402,1412 1393,1418 1393,1432 ~1307,1520 ~1332,1543 1304,1547 ~1262,1590 1262,1613 1234,1625 1234,1682', 1493, 1432, [.7]),
    ('295,1755 295,1842 270,1866 ~254,1893 ~268,1912 ~138,2025 138,2040 ~92,2090 ~117,2108 86,2130 86,2198', 397, 1912, [.48]), ('608,1752 608,1813 ~585,1833 ~606,1848 ~560,1925 ~577,1940 ~456,2036 456,2050 ~424,2085 ~455,2118 411,2137 411,2196', 645, 1940, [.78]),
    ('888,1738 888,1803 872,1806 872,1823 ~846,1865 846,1878 ~829,1898 ~844,1918 ~722,2024 722,2042 ~684,2085 ~706,2108 670,2126 670,2196', 920, 1918, [.55]),
    ('1090,1742 1090,1803 1069,1819 1069,1832 1076,1834 ~1091,1856 1091,1942 1070,1942 1070,1960 ~996,2042 996,2054 ~953,2095 ~972,2117 953,2122 953,2196', 1126),
    ('1246,1740 1246,1802 1206,1807 1206,1843 1213,1843 ~1232,1868 1232,1877 1245,1877 1245,1923 ~1226,1934 ~1238,1946 ~1182,2044 1182,2064 ~1156,2095 ~1182,2118 1156,2130 1156,2195', 1295),
    ('1456,1745 1456,1803 1420,1835 1420,1850 1424,1855 ~1446,1900 ~1403,2000 1403,2010 1381,2037 1381,2050 ~1321,2105 ~1325,2122 1323,2122 1323,2196', 1525, 1803, [.36])]


@blad('005L', 'Sokkellijsten: vlakke, holle en ronde voeten', hoogte=1460)
def _(b, H):
    lijsten(b, H, '006L', .6256, SOKKELS_3)


@blad('006L', 'Sokkellijsten: vlakke, holle en ronde voeten (tweede afdruk)', hoogte=1460)
def _(b, H):
    lijsten(b, H, '006L', .6256, SOKKELS_3)


@blad('007L', 'Sokkellijsten: versierde voeten, voeten van baksteen en in gebakken vormsteen', hoogte=1485)
def _(b, H):
    B, K = '007L', .6333
    for t, X, vakken in (
        ('149,175 !149,236 ~112,270 ~137,306 ~155,330 ~105,358 100,368 ~68,400 ~92,428 !68,430 !68,457', 379, [('touw', 4, 137, 250, 379, 303), ('ruit', 6, 105, 364, 379, 428)]),
        ('495,172 495,235 ~480,278 !472,285 ~428,380 428,412 406,422 406,452', 668, [('blad', 4, 482, 284, 668, 382)]),
        ('800,160 800,188 785,192 785,226 808,232 ~753,330 !753,338 ^7:!740,412 !719,417 719,452', 1062, [('blad', 5, 780, 228, 1060, 330)]),
        ('!1245,170 !1245,206 !1233,214 ^-9:!1150,308 !1130,322 ~1107,355 ~1120,400 1109,405 1109,422', 1470, [('blad', 5, 1235, 212, 1470, 308), ('ruit', 7, 1122, 326, 1470, 400)]),
        ('223,502 223,570 218,573 ~200,600 ~185,612 ~215,642 ~172,750 130,755 130,766 ~102,795 ~130,830 68,852 68,893', 386, [('groef', 6, 200, 648, 386, 752)]),
        ('560,490 560,555 535,558 ~522,578 533,596 527,600 ~514,618 525,625 525,640 ^-14:!438,748 435,765 ~405,800 ~425,833 398,847 398,883', 785, [('kelk', 1, 530, 640, 785, 745), ('vlecht', 5, 425, 766, 785, 834)]),
        ('!966,500 !966,546 ^-9:!960,590 ^7:!908,618 !905,640 !925,650 ^-9:!880,735 !856,742 !852,748 ^9:!852,832 !816,836 816,868', 1115, [('blad', 4, 955, 548, 1115, 616), ('groef', 6, 922, 652, 1115, 738), ('schub', 4, 852, 752, 1115, 830)]),
        ('!1212,500 !1212,548 !1200,560 !1184,572 !1184,600 !1172,606 ^-14:!1215,680 !1215,742 ^-12:!1145,820 !1145,835 !1142,860', 1483, [('touw', 4, 1205, 575, 1483, 640), ('groef', 16, 1218, 700, 1483, 748), ('blad', 8, 1180, 760, 1483, 812)])):
        p = volg(B, t, X, K); hoek(b, p, X*K, H, 100); versier(b, H, p, vakken, K)
    for t, X, v in (                                                    # 10-15: voeten van gewone en van vormsteen
        ('150,946 150,997 ~117,1025 117,1040 88,1073 88,1172', 188, (990, 1040, 1083, 1127)), ('303,946 303,992 ~266,1022 266,1038 ~227,1070 227,1168', 326, (995, 1037, 1083, 1127)),
        ('447,942 447,990 ~410,1020 410,1035 403,1038 403,1082 ~364,1110 364,1166', 470, (990, 1035, 1082, 1122)), ('586,940 586,986 ~547,1030 541,1033 541,1075 ~502,1100 502,1165', 606, (988, 1031, 1076, 1122)),
        ('726,937 726,986 ~691,1018 691,1030 665,1058 665,1073 ~629,1100 ~665,1120 665,1162', 752, (986, 1030, 1075, 1118)), ('868,937 868,980 838,1022 842,1028 815,1070 822,1074 793,1115 803,1118 803,1160', 911, (980, 1026, 1072, 1116))):
        lagen(b, volg(B, t, X, K), X*K, H, [u*K for u in v], strek=1e4, hoekom=False, diep=70)
    for t, X in (('167,1232 105,1295 105,1314', 241), ('320,1230 ~275,1275 275,1313', 411), ('500,1228 ~446,1283 446,1310', 581), ('655,1223 ~615,1265 ~655,1306 ~690,1298 !695,1305', 752), ('845,1220 782,1298 ~792,1314 ~802,1304 804,1303', 916)):
        p = volg(B, t, X, K); b.d.append([7, 0, 0, 70, rond(Polygon([(x, H-y) for x, y in [*p, (X*K, p[-1][1]), (X*K, p[0][1])]]).buffer(0))])
    lijsten(b, H, B, K, [('1064,905 1064,938 ~985,990 966,1003 969,1070 1015,1072 1015,1100', 1193), ('1351,890 1351,925 !1340,930 ~1240,988 1240,1062 1263,1082 1299,1082 1299,1097', 1483),
        ('!1050,1108 !1050,1122 !1043,1133 !1043,1180 ~1026,1205 1026,1220 ~976,1270 ~1010,1302 1030,1302 1030,1343', 1195), ('1378,1108 1378,1115 !1350,1120 ~1350,1160 ~1248,1250 ~1280,1296 1314,1298 1314,1330', 1483)])
    # 20-23: de voet onder een penant naast een borstwering (uitvergroot gemeten: 2 beeldpunten, vanaf y 860).
    k = lambda t: ' '.join((w[0] if w[0] in '~!' else '')+f"{float(w.lstrip('~!').split(',')[0])/2},{860+float(w.lstrip('~!').split(',')[1])/2}" for w in t.split())
    y = lambda v: H-860-v/2
    for t, X, pen, wand in (                                    # `wand` is de doorsnede over de borstwering, rechts in de figuur
        ('166,232 166,440 156,468 ~127,486 135,488 135,605', 505, 330, '470,232 470,250 453,275 ~427,298 435,302 440,605'),
        ('628,224 628,486 !612,489 588,506 581,600', 975, 778, '904,222 904,286 886,305 886,332 !906,334 906,484 885,505 877,600'),
        ('1040,216 1040,590', 1412, 1175, '1343,212 1343,408 !1335,425 !1318,430 1312,445 1312,586'),
        ('1620,210 1620,392 ~1580,425 !1592,434 !1568,440 1556,583', 1888, 1632, '1815,208 1815,390 ~1795,408 ~1800,432 1785,442 1780,578')):
        p = volg(B, k(t), X/2, 1); hoek(b, p, pen/2, H, 60); w = volg(B, k(wand), X/2, 1); x0 = min(x for x, _ in w)-(3 if len(p) < 3 else 0)
        b.d.append([NATUUR, 1, pen/2, X/2, rond(Polygon([*[(x-x0, H-v) for x, v in w], (60, H-w[-1][1]), (60, H-w[0][1])]).buffer(0))])
    for x in (1040, 1085, 1130):                                       # de groeven in het penant van figuur 22
        b.d.append([MORTEL, 0, -.4, .2, [x/2-2, y(216), x/2+3, y(216), x/2+3, y(488), x/2+.5, y(500), x/2-2, y(488)]])
    s24 = volg(B, k('204,655 204,728 186,746 187,888 !185,905 ~172,915 ~180,935 ~148,965 150,1092'), 184, 1)
    v24 = [860+u/2 for u in (682, 724, 766, 808, 850, 886, 978, 1022, 1062)]
    lagen(b, s24, 184, H, v24, strek=80, hoekom=False, diep=70)
    e24 = schuif(s24, 220-min(x for x, _ in s24)); d = [(x-220, H-v) for x, v in e24]; kap = lagen
    kap(b, e24, 411, H, v24, strek=80, diep=60, soort={4: (7, 58), 6: (7, 21)})
    for t, X, v, n in (('910,655 910,738 !884,765 ~900,785 ~880,820 884,1070', 530, (668, 712, 834, 880, 920, 960, 1002, 1042), {2: (NATUUR, 1e4)}),
                       ('1181,625 1181,672 1164,695 ~1176,735 !1160,770 ~1140,810 1131,825 1131,893', 652, (668, 836, 880), {1: (NATUUR, 1e4)}),
                       ('1634,625 1634,680 !1624,705 ~1630,735 ~1592,768 ~1600,787 1612,790 ~1575,870 1556,900 1556,1070', 955, (660, 787, 958, 1000, 1042), {1: (NATUUR, 1e4), 2: (NATUUR, 1e4)})):
        lagen(b, volg(B, k(t), X, 1), X, H, [860+u/2 for u in v], strek=80, hoekom=False, diep=70, soort=n)
    for t, X in (('1417,628 1417,660 1355,725 !1357,750 ~1375,770 !1410,778 ~1420,797 1422,870', 752), ('1422,872 1361,938 1361,965 !1378,980 ~1398,980 ~1420,1005 ~1408,1025 1422,1042 1424,1072', 752)):
        p = volg(B, k(t), X, 1); b.d.append([NATUUR, 0, 0, 70, rond(Polygon([(x, H-y) for x, y in [*p, (X, p[-1][1]), (X, p[0][1])]]).buffer(0))])
    lijsten(b, H, B, 1, [(k('1185,910 1185,945 ~1170,968 !1184,992 ~1145,1035 1132,1042 1133,1094'), 637)])


@blad('008L', 'Sokkellijsten: profielen en hun uitvoering in baksteen en vormsteen', hoogte=1470)
def _(b, H):
    B, K = '008L', .647
    lijsten(b, H, B, K, [
        ('220,207 220,267 189,322 195,531', 270), ('342,207 342,265 ~337,272 ~290,328 !290,336 292,530', 395), ('466,204 466,257 ~455,272 ~466,290 ~420,335 411,345 417,526', 515),
        ('590,200 590,257 !579,258 !577,270 ^-4:!552,310 ~530,335 ~541,360 537,372 ~531,378 ~537,388 533,392 531,497 526,500 526,523', 640),
        ('735,208 735,253 !718,254 ^-5:!695,276 !693,289 !680,290 ^-6:!654,322 648,329 651,521', 785), ('864,196 864,245 870,250 ~823,275 ~839,297 ~844,320 ~822,346 !820,352 !805,357 ~776,390 ~803,428 784,440 786,520', 915),
        ('1033,193 1033,245 ~1005,262 ~1018,278 ~974,318 ~911,385 923,403 927,517', 1085), ('1215,185 1215,240 !1190,241 !1182,264 ^-10:!1180,291 !1150,305 !1127,310 !1124,335 ~1112,360 ~1047,399 1047,425 1035,437 1037,513', 1270),
        ('1422,180 1422,232 !1388,242 !1394,262 ^-10:!1393,313 !1350,325 !1328,318 !1312,345 !1301,360 !1301,380 ^16:!1285,434 !1300,437 !1274,467 1274,507', 1475),
        ('262,588 262,668 269,672 ~248,703 ~270,752 ^-10:!240,785 ~203,822 ~221,855 ~203,874 206,1020', 320), ('393,588 393,665 399,670 ~363,703 !363,718 ~380,760 ~345,815 ~296,848 ~314,874 ~297,892 298,1020', 445),
        ('518,585 518,664 526,666 !497,698 ~517,742 ~460,802 ~427,845 ~447,877 ~427,900 428,1018', 575), ('652,580 652,660 659,664 ~621,688 ~636,745 ~592,805 ~562,845 ~582,883 ~565,903 566,1015', 705),
        ('815,578 815,657 821,662 ~782,680 ~806,745 ~732,812 ~688,850 ~697,880 688,893 690,1010', 870), ('930,582 930,640 ~916,656 !908,670 ~885,695 ~909,720 ~928,758 ~879,812 !860,838 ~839,870 ~868,910 845,920 845,1007', 985),
        ('1051,570 1051,655 1038,670 ~1005,740 ~1016,756 1008,770 ~1008,820 ~973,870 977,905 976,1003', 1105), ('1237,565 1237,650 !1228,657 ~1193,680 ~1202,700 ~1221,740 !1175,750 ~1172,768 ~1084,840 ~1099,860 ~1088,878 ~1098,893 1088,903 1090,1000', 1290),
        ('1427,560 1427,646 !1405,646 !1398,662 ^-7:!1400,706 !1378,712 !1350,720 ^14:!1298,790 !1316,793 !1302,820 1301,862 !1309,866 !1300,872 !1298,908 1254,960 1254,997', 1480)])
    for t, X, v, vorm, dx, dy, Xe in (
        ('268,1088 268,1145 ~255,1165 ~232,1193 !228,1205 215,1222 220,1503', 376, (1112, 1143, 1203, 1235, 1264, 1293, 1322, 1353, 1383, 1412, 1443, 1474), 2, 187, -3, 592),
        ('693,1080 693,1135 !668,1160 ~675,1180 ~650,1213 641,1232 642,1495', 800, (1104, 1131, 1223, 1253, 1284, 1313, 1344, 1375, 1405, 1435, 1466), 2, 187, -3, 1022),
        ('1124,1068 1124,1105 !1118,1122 ~1075,1160 ~1096,1195 ~1095,1212 1077,1228 1078,1492', 1237, (1096, 1122, 1213, 1245, 1277, 1307, 1337, 1367, 1398, 1429, 1460), 2, 185, -4, 1446),
        ('281,1667 281,1758 ~262,1772 ~276,1790 ~230,1840 243,1853 229,1862 231,2117', 390, (1694, 1726, 1757, 1850, 1880, 1910, 1940, 1970, 2000, 2030, 2058, 2086), 3, 243, -5, 740),
        ('965,1568 ~966,1595 945,1605 ~930,1660 912,1690 913,1835 901,1845 ~883,1885 ~890,1905 ~864,1915 861,1935 862,2108', 1074, (1597, 1685, 1720, 1748, 1778, 1808, 1838, 1927, 1960, 1990, 2020, 2050, 2080), 1, 295, -8, 1455)):
        p = volg(B, t, X, K); v = [u*K for u in v]; s = {vorm: (7, 1e4)}; e = {vorm: (7, 17)}
        if len(v) == 13:
            s[7] = (7, 1e4); e[7] = (7, 70)
        lagen(b, p, X*K, H, v, strek=66, hoekom=False, diep=60, soort=s); lagen(b, schuif(p, dx*K, dy*K), Xe*K, H, [u+dy*K for u in v], strek=66, diep=50, soort=e)


@blad('009L', 'Sokkels: samengestelde voeten met lijst en plint', hoogte=1640)
def _(b, H):
    lijsten(b, H, '009L', 1, [
        ('196,340 198,531 !184,546 186,642', 250), ('308,340 310,500 !295,512 ^3:!295,526 !291,531 292,640', 370), ('424,340 427,480 !427,497 !413,505 !405,515 !398,523 400,637', 480),
        ('535,340 536,462 !530,466 ^-4:!528,480 ^5:!516,498 !513,502 509,635', 590), ('641,345 641,445 !627,462 ^6:!620,483 !615,487 617,632', 695), ('768,328 768,400 !764,430 !745,452 ^4:!741,464 738,466 735,578 725,583 725,630', 820),
        ('891,325 893,395 !880,434 !868,440 868,462 866,466 859,568 849,572 845,628', 945), ('989,382 991,515 !991,545 !978,550 979,625', 1040),
        ('245,690 246,785 !250,788 ~232,805 !227,815 229,934 ~210,950 209,964 210,1045', 322), ('401,702 402,780 !389,783 !392,798 ^-4:!386,814 387,936 ~368,968 !355,980 354,1040', 468),
        ('547,693 547,768 !547,785 !536,788 536,855 !529,862 !533,876 ^-3:!506,915 !512,922 499,936 499,1037', 608), ('679,682 680,760 ~667,773 669,912 !663,915 !668,920 ~650,946 644,952 645,1033', 765),
        ('840,678 841,722 !836,728 !836,745 ^-4:!820,762 822,920 !817,932 !798,953 !792,970 792,1031', 905), ('972,675 972,715 !968,735 948,778 948,785 952,925 !936,936 937,1028', 1020),
        ('249,1095 249,1195 ~236,1212 236,1278 !224,1290 223,1428 !215,1432 !218,1450 ~214,1462 !190,1482 !186,1488 186,1544', 292), ('387,1095 387,1155 !366,1175 !366,1190 365,1330 354,1338 355,1408 !347,1415 ~351,1428 !333,1442 !338,1449 327,1458 327,1540', 433),
        ('521,1095 522,1157 !512,1168 513,1235 !510,1245 !513,1248 !503,1262 504,1405 !498,1410 ^-3:!475,1448 468,1454 468,1536', 573), ('668,1088 668,1135 !656,1148 656,1222 ~650,1235 638,1245 640,1365 !632,1372 !634,1385 ~620,1410 !622,1420 ~608,1437 607,1532', 711),
        ('822,1085 823,1127 !813,1133 !815,1150 ^-4:!786,1175 791,1322 779,1336 780,1388 ^4:!774,1405 ~778,1412 !765,1432 ~747,1450 748,1530', 867)])
    p = volg('009L', '953,1097 954,1137 !944,1150 !950,1157 ~922,1175 922,1200 915,1212 920,1400 ~920,1420 !911,1428 911,1502 905,1507 904,1528', 1070, 1)
    lagen(b, p, 1070, H, [1109, 1123, 1137, 1187, 1205, 1227, 1256, 1270, 1285, 1300, 1314, 1329, 1343, 1358, 1372, 1386, 1401, 1440, 1455, 1470, 1485, 1502], strek=54, voeg=1.6, diep=90, soort={3: (7, 11), 6: (7, 13.5), 18: (7, 11), 22: (NATUUR, 1e4)})


@blad('010L', 'Sokkels: hoge sokkels met rustiek, dekstuk en versierde fries', hoogte=1625)
def _(b, H):
    B = '010L'
    lijsten(b, H, B, 1, [
        ('!167,373 !172,380 !180,390 !180,405 !190,406 ^-4:!203,425 212,432 216,620 !205,640 !198,655 !198,688', 285), ('!337,328 !342,340 !355,345 !355,365 !372,390 374,550 ~370,565 374,580 !372,588 ~348,615 344,625 344,686', 432),
        ('!526,310 526,370 528,568 !515,592 !496,608 497,684', 612), ('684,335 685,537 ~666,573 !652,580 649,580 649,600 645,601 644,684', 752), ('!795,285 !797,292 !804,300 !804,310 !825,320 !842,338 842,355 842,548 ^-3:!826,580 !808,588 !806,602 !799,614 799,680', 880),
        ('978,357 970,440 966,545 !961,548 !962,605 !950,618 !950,680', 1060), ('230,732 231,798 206,800 !206,836 !212,848 ~230,868 231,895 ~202,925 ~212,950 !222,953 ~199,995 ~218,1038 !205,1048 !200,1058 202,1120', 376),
        ('244,1153 244,1173 !232,1183 !227,1200 227,1250 !222,1262 ~210,1275 ~226,1302 226,1445 !211,1465 207,1477 207,1574', 345),
        ('408,1140 407,1280 !403,1295 !391,1308 !408,1318 412,1322 411,1370 ~384,1398 383,1432 !390,1438 !410,1450 !410,1465 !388,1482 381,1487 370,1572', 570),
        ('635,1152 635,1172 !642,1180 635,1186 635,1218 !620,1230 !601,1233 !604,1243 !616,1250 !628,1270 616,1280 617,1335 !632,1345 !618,1358 !630,1372 620,1380 621,1445 !635,1452 !636,1462 !618,1470 617,1510 611,1527 610,1570', 820)])
    for t, X, v, l in (('490,740 490,795 445,801 445,822 !451,826 ~474,852 437,1045 428,1118', 600, (852, 893, 940, 988, 1040), 66), ('705,738 706,792 670,797 670,823 !676,827 ~694,850 665,1036 650,1048 638,1116', 830, (850, 893, 940, 989, 1037), 85),
                       ('940,725 !938,742 !940,750 !894,752 !894,762 !905,770 ~930,800 905,935 !900,1000 ~885,1025 !886,1035 865,1048 865,1117', 1073, (800, 865, 937, 1003, 1040), 82)):
        lagen(b, volg(B, t, X, 1), X, H, list(v), mat=NATUUR, strek=l, voeg=4, diep=150, soort={0: (NATUUR, 1e4), 5: (NATUUR, 1e4), **({4: (NATUUR, 1e4)} if l == 82 else {})})
    p = volg(B, '!864,1175 !874,1188 886,1195 886,1215 !905,1235 905,1288 !912,1298 912,1320 914,1485 ~896,1520 !868,1525 !864,1540 862,1545 862,1567', 1080, 1)
    hoek(b, p, 1080, H); versier(b, H, p, [('groef', 16, 890, 1196, 1080, 1216), ('eieren', 9, 900, 1218, 1080, 1235), ('groef', 3, 908, 1240, 946, 1288), ('rozet', 1, 948, 1241, 992, 1287), ('groef', 3, 994, 1240, 1032, 1288), ('rozet', 1, 1034, 1241, 1078, 1287), ('punt', 14, 912, 1296, 1080, 1306)])


@blad('011L', 'Sokkels: getrapte en hellende sokkels, kussens en diamantkoppen', hoogte=1515)
def _(b, H):
    B = '011L'; v = lambda t, X: volg(B, t, X, 1)
    lijsten(b, H, B, 1, [('247,157 247,208 !241,212 !235,236 !170,238 !170,248 !182,262 182,320 !152,322 152,338 !122,340 122,362 !89,364 89,441', 262),
        ('396,133 396,152 !403,160 !383,178 383,202 !300,205 !300,213 ~317,230 !317,252 !305,262 !281,265 281,277 354,278 354,310 !345,322 345,350', 441),
        ('413,646 413,677 396,681 396,703 406,705 ~414,721 404,726 404,797 !409,800 ~374,838 374,848 374,928', 490)])
    p = v('!319,352 265,360 265,372 !276,382 !276,430 !257,455 257,470 !212,478 212,500 !173,504 173,526 125,534 125,560', 395); hoek(b, p, 395, H); boss(b, p, H, [(284, 386, 326, 426), (331, 386, 373, 426)], 6, 4)
    p = v('470,138 470,150 460,155 !462,170 476,182 476,272 448,279 !450,290 !470,318 !475,340 460,465 446,470 446,555', 795); lagen(b, p, 795, H, [343, 373, 402, 433, 463, 493, 520], mat=NATUUR, strek=62, voeg=1.6, soort={0: (NATUUR, 1e4)})
    p = v('!600,133 !600,142 !592,152 569,157 ~590,182 !596,186 !596,235 !582,268 !565,278 !565,312 570,320 575,343 557,465 543,472 543,555', 795); d = Bouw()
    lagen(d, p, 795, H, [343, 373, 402, 433, 463, 493, 520], mat=NATUUR, strek=62, voeg=1.6, soort={0: (NATUUR, 1e4)}); versier(d, H, p, [('meander', 7, 568, 284, 795, 309)])
    blokjes(d, p, H, [(616, 186, 756, 234)], 5)
    for u in d.d:                                                      # het middendeel staat naar voren
        for c in (u['g'] if 'g' in u else [u]):
            if c[1] == 0:
                c[2] = round(c[2]-45, 1); c[3] = round(c[3]-45, 1)
            else:
                c[4] = [round(w-45, 1) if n % 2 == 0 else w for n, w in enumerate(c[4])]; c[2] = round(c[2]+(45 if len(c) > 5 else 0), 1)
        b.d.append(u)
    p = v('962,125 962,163 867,170 867,187 877,192 877,215 865,218 ~858,245 !830,262 830,267 !855,292 862,300 829,550', 992); lagen(b, p, 992, H, [308, 356, 402, 452, 501], mat=NATUUR, strek=1e4, voeg=1.6)
    p = v('136,640 136,691 ~121,712 ~109,725 ~119,732 !119,773 !123,779 !119,785 !119,822 !123,828 !119,833 !119,868 125,872 ~109,895 109,932', 314)
    lagen(b, p, 314, H, [732, 779, 828, 871], mat=NATUUR, strek=94, voeg=1.2, soort={0: (NATUUR, 1e4), 4: (NATUUR, 1e4)})
    p = v('577,610 577,636 !580,642 ~556,688 543,689 543,710 ~564,725 564,828 ~546,850 542,870 542,929', 738); hoek(b, p, 738, H); boss(b, p, H, [(573, 735, 672, 828), (693, 735, 738, 828)], 13, 8)
    p = v('835,597 ~831,640 !826,655 ~802,672 ~806,682 820,688 820,730 !826,735 820,742 820,780 !826,783 820,792 820,828 !826,838 ~800,890 800,893 !800,922', 997); hoek(b, p, 997, H)
    blokjes(b, p, H, [(826, 696, 997, 727), (826, 744, 997, 777), (826, 792, 997, 822)], 4)
    p = v('153,970 153,988 !157,990 153,993 153,1030 !157,1032 153,1036 153,1071 151,1073 151,1092 154,1095 154,1162 148,1166 ~155,1180 ~140,1195 102,1201 102,1217 ~126,1237 127,1370 114,1390 114,1422', 356); hoek(b, p, 356, H)
    blokjes(b, p, H, [(162, 1103, 219, 1155), (239, 1103, 327, 1155), (337, 1103, 356, 1155), (132, 1241, 197, 1275), (204, 1241, 342, 1275), (349, 1241, 356, 1275), (132, 1281, 271, 1316), (278, 1281, 356, 1316), (132, 1323, 197, 1356), (204, 1323, 342, 1356), (349, 1323, 356, 1356)], 5)
    p = v('462,965 462,1152 !455,1165 ~442,1190 442,1204 403,1208 403,1224 ~418,1237 432,1248 432,1358 ~415,1382 415,1420', 626); hoek(b, p, 626, H)
    blokjes(b, p, H, [(467, 980, 604, 1031), (467, 1037, 551, 1088), (467, 1095, 604, 1147), (467, 965, 551, 973)], 5); blokjes(b, p, H, [(478, 990, 593, 1021), (478, 1047, 540, 1078), (478, 1105, 593, 1137)], 10)
    boss(b, p, H, [(447, 1262, 527, 1345), (541, 1262, 621, 1345)], 14, 9)
    p = v('738,960 ~752,980 ~740,995 740,1033 ~752,1045 ~740,1060 740,1100 !745,1113 708,1118 708,1130 ~733,1150 735,1158 735,1278 ~712,1325 666,1328 ~675,1352 !668,1365 665,1378 !665,1420', 1015); hoek(b, p, 1015, H)
    boss(b, p, H, [(748, 1164, 852, 1266), (865, 1164, 965, 1266), (977, 1164, 1015, 1266)], 16, 10)


@blad('012L', 'Kordonlijsten: vlakke, holle en versierde banden', hoogte=1515)
def _(b, H):
    B = '012L'; v = lambda t, X: volg(B, t, X, 1)
    lijsten(b, H, B, 1, [('163,114 163,147 135,148 135,245 162,245 162,282', 180), ('247,114 247,147 201,148 201,215 218,215 248,245 248,282', 262), ('387,113 387,147 288,147 303,165 303,215 355,215 387,243 387,282', 401),
        ('160,540 160,571 108,579 ~108,590 ~122,602 122,652 144,652 ~158,672 ~152,682 160,684 160,715', 246), ('320,540 320,571 267,576 267,583 ~275,600 275,650 294,650 ~308,665 ~311,680 315,690 315,712', 374),
        ('452,538 452,569 397,577 397,584 ~405,595 405,641 433,642 ~446,665 ~444,675 444,680 449,681 449,712', 505), ('602,540 602,568 536,575 536,583 ~549,600 549,635 567,636 ~597,665 602,673 !602,710', 648),
        ('!156,735 !156,765 102,770 !102,790 !110,797 110,832 129,833 ~147,860 ~154,888 158,890 158,910', 246), ('!318,738 !318,766 269,777 !269,800 !272,828 285,829 285,840 ~286,850 ~313,880 ~311,893 320,896 320,906', 391),
        ('!476,745 !476,762 414,768 414,773 ~426,788 426,830 452,830 !452,843 ~462,870 ~461,882 466,884 466,908', 536), ('631,738 631,762 564,784 564,794 ~581,815 581,843 608,844 ~624,872 ~625,890 627,893 627,908', 686),
        ('792,744 792,764 709,769 709,778 ~722,790 722,826 758,826 ~784,838 !784,868 ~782,873 !789,885 789,907', 838), ('946,745 946,764 862,768 862,777 ~885,797 893,803 893,845 917,846 ~945,870 ~948,888 952,890 952,908', 1002),
        ('!152,945 !152,970 74,983 74,993 ~93,1015 93,1052 127,1053 ~152,1082 ~145,1092 152,1095 152,1150', 243), ('!312,945 !312,970 261,982 261,995 ~277,1015 277,1058 343,1060 ~366,1090 ~357,1098 366,1104 366,1150', 418),
        ('552,943 552,967 432,976 432,990 ~455,1015 455,1052 507,1053 !507,1060 ^-10:!545,1100 !545,1113 552,1114 552,1160', 590), ('759,943 759,966 606,979 606,990 ~631,1010 631,1019 640,1021 640,1060 !712,1060 !712,1075 ^-4:!734,1090 ~736,1101 ~757,1120 757,1155', 796),
        ('960,940 960,965 811,977 811,990 ~837,1015 841,1018 841,1056 912,1057 ~948,1100 ~950,1118 962,1122 962,1182', 1004), ('!150,1217 !150,1256 74,1270 74,1277 ~95,1295 87,1342 118,1343 ~146,1380 148,1383 148,1408', 248),
        ('746,1186 ~705,1238 651,1246 651,1252 ~668,1280 668,1311 708,1313 ~733,1340 ~736,1352 !745,1355 745,1392 ~730,1402 ~746,1412 746,1430', 796)])
    # 4-7: een uitstekende steen met een verdiept paneel erin.
    for wand, x0, t, o, X, (y0, y1), pane, voet in ((446, 424, 140, 243, 540, (110, 283), (433, 153, 233, 20, 20), ''), (598, 569, 135, 240, 686, (110, 283), (578, 151, 231, 20, 18), ''),
            (742, 711, 134, 238, 838, (105, 278), (720, 152, 229, 14, 16), '!711,238 ~730,250 ~745,263 746,277'), (907, 860, 130, 226, 1006, (100, 275), (868, 147, 218, 16, 15), '!883,226 ~905,256 !905,262 !890,264 !898,275')):
        s = wand-x0; b.d.append([NATUUR, 0, s, s+45, [wand, H-t, X, H-y0]]); hoek(b, [(wand, t), (x0, t+7)], X, H, s+45); paneel(b, H, x0, t+7, X, o, pane, s+45)
        if voet:
            p = v(voet, X); d = min(x for x, _ in p)-x0; hoek(b, p, X, H, 60, voor=-d)
        else:
            b.d.append([NATUUR, 0, s, s+45, [wand, H-y1, X, H-o]])
    for t, X, orn in (('162,318 162,353 104,361 104,366 ~118,384 !127,386 127,434 113,440 113,448 ~134,455 ~150,485 ~150,492 162,494 162,508', 275, [('meander', 3, 128, 390, 275, 431)]), ('317,320 317,353 290,357 290,366 ~305,385 317,405 317,455 309,460 ~309,473 322,478 322,507', 401, [('vlecht', 2, 318, 406, 401, 454)]),
            ('697,320 697,349 659,355 659,361 ~672,377 684,389 690,390 !690,462 675,468 ~676,475 ~692,490 699,492 699,510', 842, [('blad', 1, 690, 396, 722, 460), ('rozet', 1, 722, 394, 790, 460), ('ring', 1, 789, 418, 803, 432), ('rozet', 1, 802, 394, 842, 460)]), ('719,536 719,567 670,572 670,579 ~683,587 683,626 692,626 ~720,660 ~712,666 720,670 ~720,683 722,712', 809, [('eieren', 5, 693, 628, 809, 658)]),
            ('905,536 905,549 821,564 821,577 ~839,588 843,600 843,628 877,630 ~898,650 898,675 ~902,690 905,690 !905,712', 1006, [('ranken', 3, 880, 632, 1006, 676)]), ('363,1218 363,1258 262,1264 262,1275 ~273,1293 273,1343 339,1345 339,1352 ~345,1378 365,1385 365,1410', 417, [('groef', 4, 281, 1298, 417, 1341), ('eieren', 3, 340, 1353, 417, 1384)]),
            ('!478,1215 !478,1245 428,1262 428,1296 ~456,1320 457,1363 !498,1364 !498,1390 !505,1392 !505,1410', 695, [('punt', 6, 460, 1322, 695, 1338), ('punt', 6, 500, 1372, 695, 1388)])):
        p = v(t, X); hoek(b, p, X, H); versier(b, H, p, orn)
    recht(b, v('503,318 503,350 ~483,365 ~498,385 504,390 504,444 ~484,458 504,478 504,507', 516), 419, 516, H); recht(b, v('633,318 633,347 ~612,365 ~622,380 631,397 631,444 ~620,458 ~632,487 632,510', 645), 544, 645, H)
    hoek(b, schuif(v('984,316 984,345 940,353 940,360 ~950,375 ~965,390 970,395 970,457 !978,457 ^-5:!986,458 986,500', 1006), -76), 1006, H)
    for y0, y1 in ((1185, 1221), (1256, 1330), (1364, 1401)):
        b.d.append([NATUUR, 0, 0, 40, [814, H-y1, 1032, H-y0]])
    b.X = 1032
    boss(b, [(814, 1185), (814, 1221)], H, [(815+36*i, 1186, 850+36*i, 1220) for i in range(6)], 13, 0); versier(b, H, [(814, 1250), (814, 1405)], [('vlecht', 4, 815, 1262, 1031, 1324), ('lijst', 1, 814, 1256, 1032, 1330), ('pijl', 6, 816, 1366, 1030, 1399)])


@blad('013L', 'Kordonlijsten: lijsten met tanden, consoles en fries', hoogte=1500)
def _(b, H):
    B = '013L'; v = lambda t, X: volg(B, t, X, 1)
    p = v('277,133 277,167 211,174 211,185 ~227,220 ~239,238 253,238 253,277 ~273,308 277,309 277,383', 294); recht(b, p, 116, 294, H); blokjes(b, p, H, [(122, 238, 148, 271), (162, 238, 187, 271), (200, 238, 225, 271), (239, 238, 264, 271)], 13)
    lijsten(b, H, B, 1, [('446,138 446,167 351,175 337,193 ~368,225 368,238 372,240 372,275 !415,275 ~436,305 436,324 444,324 444,383', 506), ('701,132 701,166 563,173 563,182 ~577,202 577,248 639,248 ~657,265 663,265 663,297 688,297 ~702,317 !702,335 694,335 694,401', 749),
        ('743,785 743,808 650,817 650,824 ~665,842 669,849 669,878 694,878 ~713,897 713,920 727,920 ~742,940 743,942 743,1030 736,1034 ~737,1046 745,1052 745,1088', 795)])
    p = v('950,131 950,163 805,176 805,186 ~823,220 828,221 ~838,243 838,266 862,266 ~871,290 !940,297 !940,354 !926,356 !930,373 !936,378 !937,390 943,404 950,404 950,430', 999); hoek(b, p, 999, H); console(b, v('!873,296 ~927,330 ~918,345 !926,354', 940), 941, 805, 936, 988, H)
    p = v('272,444 272,475 237,489 237,505 ~253,520 ~268,548 276,549 276,631 266,631 266,650 277,651 277,710', 294); recht(b, p, 113, 294, H); versier(b, H, p, [('lelie', 2, 114, 553, 294, 630)])
    for t, X, orn, tand in (
        ('406,448 406,475 309,492 309,500 ~329,522 ~336,543 !379,543 !379,569 386,569 ~392,588 398,590 398,673 379,676 ~379,687 390,690 398,700 398,740', 498, [('lijst', 1, 400, 592, 520, 671), ('ranken', 2, 417, 609, 498, 656)], [(367+22*i, 543, 380+22*i, 569) for i in range(6)]),
        ('563,442 563,474 525,486 525,577 546,577 ~556,605 570,610 570,668 559,672 ~559,685 566,700 566,740', 748, [('groef', 2, 529, 490, 543, 574), ('lijst', 1, 546, 490, 748, 574), ('ranken', 3, 556, 503, 742, 562), ('lelie', 3, 572, 613, 748, 667)], []),
        ('927,443 927,472 767,485 767,494 ~790,517 788,521 788,570 808,572 ~835,607 843,617 843,670 831,676 ~832,686 838,694 !838,745', 1005, [('lelie', 3, 820, 619, 1030, 669)], []),
        ('168,778 168,808 97,817 97,824 ~109,833 ~116,848 116,871 138,871 ~162,900 ~160,907 166,909 166,977 ~156,984 ~165,994 165,1055', 299, [('lijst', 1, 178, 914, 330, 963), ('ranken', 2, 184, 919, 299, 959)], []),
        ('380,785 380,808 324,833 324,841 ~330,862 340,863 340,892 368,892 ~373,906 376,906 376,970 363,971 363,981 ~369,994 372,996 372,1035 377,1036 377,1088', 470, [('ring', 1, 398, 907, 463, 970)], []),
        ('567,779 567,808 496,814 496,889 534,889 534,900 ~560,928 565,932 565,1040 551,1043 551,1049 565,1060 565,1090', 627, [('lijst', 1, 504, 824, 660, 880)], []),
        ('938,792 938,810 813,820 813,828 ~833,848 834,862 843,863 843,893 !886,893 !886,928 917,930 ~936,948 ~941,960 941,1047 930,1050 ~930,1060 942,1066 942,1088', 1010, [], [(874, 893, 905, 928), (917, 893, 946, 928), (956, 893, 983, 928), (993, 893, 1010, 928)])):
        p = v(t, X); hoek(b, p, X, H); versier(b, H, p, orn); blokjes(b, p, H, tand, 12)
    for t, X, j, n in (('161,1152 161,1195 124,1202 124,1216 130,1220 130,1266 !142,1266 ^-5:!152,1266 ~156,1290 161,1313 159,1384', 241, (1167, 1194, 1267, 1290, 1315, 1338, 1362), 2), ('372,1152 372,1196 309,1206 309,1217 ~326,1228 326,1255 !334,1254 ^-4:!350,1256 ~354,1275 ~366,1290 372,1292 372,1384', 454, (1167, 1195, 1291, 1317, 1341, 1365), 2),
            ('560,1152 560,1192 517,1201 517,1212 ~529,1227 529,1255 !537,1255 ^-4:!547,1262 ~553,1283 559,1290 558,1384', 641, (1167, 1193, 1290, 1315, 1340, 1365), 2), ('744,1155 744,1192 714,1201 ~727,1235 727,1243 !729,1245 !729,1268 ~750,1298 745,1302 743,1388', 828, (1170, 1194, 1219, 1243, 1268, 1293, 1316, 1340, 1365), 0),
            ('929,1157 929,1198 888,1216 ~917,1242 ~926,1288 !912,1295 ~926,1320 931,1330 931,1390', 1013, (1172, 1197, 1222, 1247, 1272, 1297, 1321, 1346, 1372), 0)):
        lagen(b, v(t, X), X, H, list(j), strek=60, hoekom=False, diep=110, voeg=2, soort={n: (NATUUR, 1e4)} if n else None)


@blad('015L', 'Borstweringslijsten: afdekkingen met waterhol', hoogte=1590)
def _(b, H):
    B = '015L'; v = lambda t, X: volg(B, t, X, 1)
    for t, X, dx in (('264,157 264,207 225,209 225,221 ~235,232 235,275 250,275 ^-7:267,275 267,347', 282, -87), ('804,151 804,200 762,205 762,216 ~771,228 771,268 779,268 ^-6:!798,271 !798,280 805,281 804,342', 819, -100), ('272,400 272,448 234,453 234,465 ~243,472 243,507 248,507 ^-4:!258,503 ~267,524 !265,526 265,535 273,536 274,604', 288, -92),
            ('796,394 796,443 744,452 744,463 ~751,475 750,506 ^-6:!768,504 ~796,534 !790,536 790,546 796,546 797,598', 837, -88), ('285,657 285,706 ~230,712 ~231,725 236,727 ~243,738 243,763 !256,763 ^-6:!268,765 ~285,792 !280,795 288,796 288,860', 323, -99), ('!289,997 237,1004 237,1020 240,1022 ~262,1050 ~264,1055 ~262,1064 266,1066 266,1083 271,1084 271,1168', 289, -81),
            ('467,1268 405,1279 405,1286 379,1295 379,1332 !387,1332 ^-4:!393,1332 393,1344 !399,1346 !405,1351 404,1376', 467, -54), ('645,1263 555,1277 555,1303 565,1311 ~595,1325 !597,1345 608,1346 608,1376', 645, -55), ('828,1262 739,1277 ~762,1322 ~777,1342 789,1346 789,1371', 828, -56),
            ('1011,1262 960,1279 ~934,1298 ~935,1342 943,1337 943,1350 949,1351 949,1368 !959,1370 !959,1384 965,1385 965,1474', 1011, -57)):
        hoek(b, schuif(v(t, X), dx), X, H)
    recht(b, v('431,157 431,207 392,211 392,220 ~403,232 403,275 432,268 432,347', 446), 323, 446, H); recht(b, v('600,157 600,205 555,228 578,272 585,272 ^-6:600,272 600,345', 616), 492, 616, H)
    lijsten(b, H, B, 1, [('926,150 926,196 864,205 864,216 ~873,228 873,257 !880,257 ^-6:!897,258 ~918,277 918,282 924,282 924,345', 1002), ('376,398 376,447 322,458 322,466 ~334,479 334,513 !345,513 ^-5:!359,515 ~373,529 370,531 370,536 378,536 378,600', 448),
        ('541,398 541,447 487,455 487,467 ~495,480 495,507 !502,507 ^-5:!516,507 ~533,530 ~534,538 ~535,548 543,548 543,600', 615), ('931,392 931,440 875,449 875,459 ~884,470 884,498 !890,497 ^-5:!900,503 ~927,530 ~926,536 ~927,545 933,545 933,597', 1000),
        ('415,656 415,703 369,710 369,718 ~384,740 384,770 !393,769 ^-4:!406,769 ~415,792 ~410,797 ~415,802 416,857', 495), ('592,653 592,700 ~540,707 ~541,722 547,724 ~552,735 552,763 !562,762 ^-4:!578,763 ~588,784 584,786 584,791 ~590,801 594,801 594,858', 664),
        ('766,653 766,700 ~709,706 ~710,722 715,725 ~721,738 721,767 !730,765 ^-4:!747,767 ~766,791 761,791 761,799 768,799 768,858 762,859 762,866 768,866 768,886', 832), ('926,651 926,700 878,705 878,714 ~888,733 888,765 !895,764 ^-4:!908,766 ~923,787 920,790 ~920,797 927,800 927,854 930,855 ~931,866 928,866 928,878', 1004),
        ('371,830 371,853 ~339,873 339,882 ~350,893 350,909 358,910 ~368,928 372,928 372,948 ~365,952 372,958 372,978', 435), ('189,900 189,914 159,918 159,931 ~183,955 183,960 189,960 189,986', 286), ('!428,991 325,1005 325,1018 ~349,1041 349,1052 358,1052 358,1080 364,1080 364,1170', 437),
        ('532,908 532,950 ~478,998 478,1008 488,1009 488,1043 508,1043 508,1049 ~525,1083 528,1086 528,1166', 625), ('710,908 710,937 ~669,997 669,1041 683,1042 ~677,1052 683,1064 ~695,1090 ~700,1101 702,1102 702,1166', 817), ('891,908 891,951 ~858,997 858,1007 862,1010 ~870,1036 879,1040 ~886,1055 888,1057 888,1085 893,1086 893,1164', 1003),
        ('234,1222 234,1255 ~148,1319 148,1336 152,1338 ~153,1350 160,1351 ~190,1385 ~195,1395 201,1397 ~208,1412 214,1412 214,1476', 290)])
    # 28-34: doorsneden van dekstukken met het waterhol aan een of twee kanten.
    blok(b, H, '443,1129 481,1129 508,1173 508,1185 502,1185 A496,1185,490,1185,- 490,1191 490,1220 435,1220 435,1191 435,1185 A429,1185,423,1185,- 417,1185 417,1174')
    for t, X in (('600,1173 568,1205 !574,1212 ^-8:605,1224 614,1225 614,1248', 648), ('!770,1170 ~759,1183 ~770,1194 ~783,1212 !778,1217 784,1217 784,1245', 825), ('!955,1155 ~941,1167 ~953,1180 ~975,1205 ~970,1217 980,1224 980,1249', 1015), ('540,1418 540,1425 ~549,1432 !552,1452 554,1452 554,1467 557,1467 557,1486', 609), ('!727,1415 705,1424 718,1437 !723,1434 ~727,1447 733,1450 733,1486', 779)):
        p = v(t, X); b.d.append([NATUUR, 0, 0, 70, rond(Polygon([(x, H-y) for x, y in [*p, (X, p[-1][1]), (X, p[0][1])]]).buffer(0))])
    blok(b, H, '371,1416 455,1416 455,1466 440,1466 440,1455 417,1455 417,1466 408,1466 408,1488 388,1488 388,1466 380,1466 A373,1466,366,1466,- 359,1466 348,1447')


@blad('014L', 'Kordonlijsten van baksteen, met tegels en vormstenen', hoogte=1545)
def _(b, H):
    B = '014L'; v = lambda t, X: volg(B, t, X, 1); rij = lambda x, y, w, h, stap, n, uit: [((x+stap*i, y, x+stap*i+w, y+h), uit) for i in range(n)]
    metsel(b, H, (187, 155, 319, 288), 11, banden={3: 8, 6: 8}, los=[((187, 203.4, 319, 227.5), -9), *rij(189, 203.4, 11, 24.1, 23.8, 6, 5)])
    metsel(b, H, (408, 155, 537, 288), 11, banden={3: 8, 6: 8}, los=[((408, 203.4, 537, 227.5), -9), *rij(410, 203.4, 7, 24.1, 14.3, 9, 5)])
    metsel(b, H, (622, 155, 761, 288), 11, banden={3: 10}, los=[([(646+45*i, 237), (668+45*i, 215), (690+45*i, 237), (677+45*i, 250), (659+45*i, 250)], 9) for i in (0, 1)]+[([(622, 215), (645, 237), (632, 250), (622, 250)], 9), ([(761, 215), (736, 237), (749, 250), (761, 250)], 9)])
    metsel(b, H, (848, 150, 979, 284), 11, banden={4: 6}, los=[*rij(866, 210.9, 14, 12.2, 29, 4, 12), *rij(851, 223.1, 14, 12.2, 58, 3, 6)])
    metsel(b, H, (188, 350, 319, 484), 11, banden={3: 6, 6: 6}, los=[((188, 398.7, 319, 423.1), -4), *[([(190+26*i, 422), (214+26*i, 399.5), (214+26*i, 422)], 7) for i in range(5)], *rij(203, 435.3, 14, 12.2, 32, 4, 6), *rij(196, 447.5, 14, 12.2, 64, 2, 6)])
    metsel(b, H, (407, 350, 537, 484), 11, banden={2: 6, 8: 6}, los=[q for x in (412, 458, 504) for q in (((x+6, 398.7, x+18, 410.9), -10), ((x-3, 410.9, x+27, 423.1), -10), ((x+6, 423.1, x+18, 435.3), -10))])
    metsel(b, H, (621, 350, 760, 484), 11, banden={2: 6, 9: 6}, los=[q for x in (659, 724) for q in (((x-8, 386.6, x+8, 398.7), -10), ((x-22, 398.7, x-8, 410.9), -10), ((x+8, 398.7, x+22, 410.9), -10), ((x-34, 410.9, x-20, 423.1), -10), ((x+20, 410.9, x+31, 423.1), -10), ((x-22, 423.1, x-8, 435.3), -10), ((x+8, 423.1, x+22, 435.3), -10), ((x-8, 435.3, x+8, 447.5), -10))])
    # 8-11: een band van tegels of gebakken sierstenen tussen de lagen.
    for (x0, y0, x1, y1), n, t, werk in (((815, 345, 980, 485), 7, '797,394 797,402 ~808,418 815,424', [('eieren', 5, 808, 401, 980, 420)]), ((142, 552, 340, 733), 9, '132,614 132,620 141,628 141,658 134,661 134,667 142,672', [('hond', 6, 141, 628, 340, 657)]),
            ((394, 552, 594, 733), 9, '379,611 379,618 386,622 386,656 384,660 384,680 392,684 392,692 394,693', [('kraal', 7, 392, 681, 594, 691)]), ((781, 552, 984, 733), 9, '758,617 758,630 772,637 772,682 781,684', [('groef', 17, 772, 638, 984, 662), ('blad', 14, 772, 664, 984, 681)])):
        p = v(t, x1); q = Polygon([*p, (x1, p[-1][1]), (x1, p[0][1])]).bounds; metsel(b, H, (x0, y0, x1, q[1]), max(2, round((q[1]-y0)/20)), diep=40); metsel(b, H, (x0, q[3], x1, y1), max(2, round((y1-q[3])/20)), diep=40)
        m = len(b.d); hoek(b, p, x1, H, 60, mat=7); versier(b, H, p, werk, mat=7); schuif3(b, m, min(x for x, _ in p)-x0)
        if y0 == 552 and x0 == 394:
            m = len(b.d); boss(b, p, H, [(388+34*i, 623, 421+34*i, 655) for i in range(6)], 9, 2, mat=7); schuif3(b, m, min(x for x, _ in p)-x0)
    p = v('315,800 315,838 287,847 287,853 ~300,868 304,884 !314,885 !314,900 !314,966 308,967 308,983 315,984 315,1022', 535); lagen(b, p, 535, H, [819, 838, 856, 884, 966, 984, 1003], strek=36, voeg=1.8, soort={4: (7, 1e4)}); versier(b, H, p, [('lijst', 1, 314, 899, 560, 966), ('ranken', 4, 330, 904, 535, 961)], mat=7)
    for t, X, n in (('668,800 668,838 622,848 622,853 ~633,876 633,897 652,899 652,912 ~668,925 ~662,938 669,942 669,1022', 760, 12), ('893,800 893,838 845,848 845,853 ~855,862 ~849,884 868,886 868,900 ~882,905 ~893,940 893,1022', 987, 12)):
        y0, y1 = 800, 1022; lagen(b, v(t, X), X, H, [y0+(y1-y0)*i/n for i in range(1, n)], strek=36, hoekom=False, diep=120, voeg=1.8)
    p = v('319,1093 319,1133 274,1145 274,1152 ~288,1173 288,1196 304,1197 ~318,1215 ~315,1225 ~330,1250 333,1260 333,1325 ~318,1345 309,1353 309,1363 316,1364 316,1407', 499); lagen(b, p, 499, H, [1113, 1133, 1154, 1175, 1197, 1218, 1239, 1260, 1281, 1302, 1324, 1345, 1364, 1385], strek=40, voeg=1.8)
    p = v('805,1093 805,1133 759,1142 759,1150 ~770,1172 770,1175 782,1176 782,1188 ~800,1190 ~808,1200 798,1208 798,1218 807,1222 807,1305 792,1308 792,1318 805,1328 805,1409', 992); lagen(b, p, 992, H, [1113, 1133, 1154, 1176, 1199, 1222, 1243, 1264, 1285, 1305, 1328, 1348, 1368, 1389], strek=40, voeg=1.8)
    for t, X, j in (('578,790 578,800 555,820 ~568,830 ~578,850 578,880', 652, (799, 817, 835, 853, 868)), ('805,790 805,803 782,822 782,828 ~797,835 ~805,855 805,883', 880, (803, 820, 838, 856, 870)), ('567,948 567,982 549,999 ~560,1010 ~567,1030 567,1046', 665, (965, 982, 1002, 1022, 1034)),
            ('764,1175 764,1198 743,1220 ~758,1232 764,1240 764,1268', 791, (1198, 1219, 1240, 1255)), ('546,1275 546,1304 526,1325 526,1340 ~540,1345 ~530,1360 ~546,1380 546,1412', 603, (1284, 1303, 1322, 1341, 1361, 1381, 1399)), ('766,1300 766,1322 745,1335 745,1342 ~755,1350 ~752,1370 ~757,1382 766,1384 766,1407', 793, (1322, 1352, 1370, 1385))):
        lagen(b, v(t, X), X, H, list(j), strek=36, voeg=1.8, diep=40)
    metsel(b, H, (803, 955, 892, 1052), 6, strek=32, diep=40, los=[*rij(804, 987.3, 15, 32, 31, 3, 16), ((803, 1019.6, 892, 1043), -3)]); boss(b, [(803, 955), (803, 1052)], H, [(804+22*i, 1021, 825+22*i, 1042) for i in range(4)], 9, 0, mat=7)
    # 24 en 25: banden van staande en liggende stenen, en van stenen in visgraat.
    vak = box(365, 1430, 543, 1480); g = []
    for i in range(5):
        x = 365+37.5*i; g += [box(x, 1430+12.5*k, x+25, 1442.5+12.5*k) for k in range(2)]+[box(x+25+0, 1430, x+37.5, 1455), box(x, 1455, x+12.5, 1480)]+[box(x+12.5, 1455+12.5*k, x+37.5, 1467.5+12.5*k) for k in range(2)]
    vis = box(592, 1436, 776, 1482); w = []                              # links wijst de graat naar links, rechts naar rechts, met een ruit in het midden
    for i in range(-1, 7):
        for k in (1, -1):
            a = 661-11.5*i; f = lambda x: x if k > 0 else 2*684-x
            w += [Polygon([(f(a), 1459), (f(a-11.5), 1459), (f(a-11.5+23), e), (f(a+23), e)]) for e in (1436, 1482)] if i >= 0 else []
    w += [Polygon([(684+dx, 1459+dy-11.5), (684+dx+11.5, 1459+dy), (684+dx, 1459+dy+11.5), (684+dx-11.5, 1459+dy)]) for dx, dy in ((0, -11.5), (11.5, 0), (0, 11.5), (-11.5, 0))]
    for vlak, stenen in ((vak, g), (vis, w)):
        b.d.append([MORTEL, 0, 1.5, 24, rond(Polygon([(x, H-y) for x, y in vlak.exterior.coords]))])
        for q in stenen:
            for d in delen(q.intersection(vlak).buffer(-.8, join_style=2)):
                b.d.append([7, 0, 0, 25, rond(Polygon([(x, H-y) for x, y in d.exterior.coords]))])


@blad('016L', 'Chambranles: omlijstingen van deuren en vensters', hoogte=1560)
def _(b, H):
    B = '016L'; v = lambda t, X: volg(B, t, X, 1)
    for t, X, werk in (('123,120 123,146 104,151 104,158 ~118,182 127,190 131,374', 185, []), ('236,122 236,145 219,150 219,156 ~236,176 238,180 239,237 240,297 242,354', 287, []), ('345,125 345,144 322,150 322,156 ~338,175 338,192 344,198 347,262 349,262 349,317 354,317 354,374', 433, [('eieren', 6, 332, 157, 433, 188), ('kraal', 6, 340, 189, 433, 197), ('ring', 1, 373, 202, 424, 253)]),
            ('520,125 520,140 474,143 474,150 ~490,175 503,190 505,243 515,256 527,258 527,292 532,300 534,330', 591, [('blad', 5, 490, 157, 591, 186), ('kraal', 6, 503, 190, 591, 199), ('blad', 6, 518, 243, 591, 256), ('kraal', 4, 532, 293, 591, 301)]), ('670,125 670,140 632,142 632,150 ~650,172 658,188 660,230 667,240 667,266 672,274 674,304', 749, [('rozet', 7, 645, 152, 749, 164), ('eieren', 6, 652, 165, 749, 182), ('kraal', 8, 665, 231, 749, 239), ('kraal', 8, 672, 267, 749, 275)]),
            ('835,125 835,148 792,152 792,157 ~812,176 815,186 818,233 822,238 822,284 826,312', 860, []), ('936,140 ~925,155 903,163 903,172 ~920,190 924,205 ~928,220 936,235 938,266 946,290', 970, []), ('135,390 135,416 ~130,440 103,451 103,458 ~118,474 125,486 128,536 133,546 133,580 137,590 138,616', 227, [('rozet', 7, 115, 459, 227, 473), ('kraal', 6, 124, 485, 227, 492), ('punt', 11, 130, 537, 227, 546), ('kraal', 6, 136, 584, 227, 590)]),
            ('308,370 308,400 ~300,435 261,449 261,456 ~280,475 293,495 297,568 308,580 311,635', 394, [('eieren', 4, 288, 459, 394, 490), ('kraal', 6, 296, 491, 394, 498), ('blad', 9, 304, 569, 394, 581)]), ('476,370 476,400 ~470,440 437,449 437,460 ~452,480 460,503 464,575 478,595 481,633', 566, [('rozet', 3, 460, 463, 560, 494), ('kraal', 5, 462, 495, 561, 504), ('blad', 7, 474, 577, 560, 594)]),
            ('640,385 640,443 599,449 599,460 ~618,480 628,494 632,560 642,574 645,628', 738, [('eieren', 4, 618, 460, 738, 486), ('kraal', 8, 630, 487, 738, 497), ('blad', 9, 640, 560, 738, 574)]), ('797,362 797,441 772,445 772,460 ~790,485 798,492 801,545 808,556 808,612', 848, []), ('930,372 930,440 887,444 887,450 ~905,470 908,482 904,525 ~918,545 921,612', 970, []), ('883,482 883,500 832,503 832,512 ~855,532 872,540 865,575 885,580 !868,611 883,611 883,634', 895, [])):
        p = v(t, X); hoek(b, p, X, H, 70); versier(b, H, p, werk)
    # 15-32: de doorsnede van de lijst, een stukje rechtdoor.
    for t, X, l in (('191,668 191,686 178,694 178,714 ~186,724 191,730 191,809', 201, 126), ('282,668 282,690 265,697 ~272,718 281,724 281,809', 296, 211), ('383,668 383,688 357,694 ~372,712 ~372,735 383,740 383,795', 395, 308), ('478,668 478,684 452,686 452,697 ~463,725 466,740 ~468,765 480,775 480,792', 490, 405), ('568,664 568,682 556,684 556,700 ~545,712 ~555,735 566,744 568,785', 581, 502), ('665,664 665,683 632,685 632,710 ~650,728 655,745 ~660,775 668,797', 684, 596),
            ('764,660 764,680 748,684 748,700 ~755,725 762,732 764,760 770,771', 780, 700), ('860,660 860,680 847,683 847,700 ~862,712 ~855,735 866,760 872,768', 884, 787), ('956,657 956,678 948,680 948,700 ~965,725 980,740 982,747', 994, 897), ('193,852 193,888 ~204,905 ~215,925 238,937 238,955', 249, 130), ('286,848 286,888 ~302,900 ~315,935 332,946 332,957', 344, 255), ('384,846 384,888 ~400,900 ~418,928 438,943 440,957', 452, 352),
            ('479,846 479,895 ~490,915 ~505,935 510,945 512,960', 520, 456), ('566,818 566,840 ~552,860 ~566,880 577,890 590,945 590,952', 607, 526), ('668,820 668,840 ~640,865 ~640,880 660,887 672,890 685,940 685,950', 696, 616), ('764,793 764,810 756,812 756,850 760,860 757,912 ~756,925 766,940 768,948', 783, 700), ('860,783 860,808 829,810 829,820 ~850,845 858,852 858,910 ~846,925 860,938 862,946', 876, 797), ('967,780 967,808 938,810 938,820 946,830 946,887 ~965,895 ~968,920 975,940 978,945', 990, 897)):
        recht(b, v(t, X), l, X, H, 12)
    # 33-36: de neg met de omlijsting, van boven gezien: de vorm ligt plat en staat hier omhoog.
    plat = lambda t, mat, h=70: [b.d.append([mat, 0, 0, h, rond(Polygon([(x, H-y) for x, y in d.exterior.coords]))]) for d in delen(Polygon(pad(t)).buffer(0))]
    for t, m, h in (('131,994 246,994 246,1033 131,1033', 7, 70), ('131,1036 166,1036 168,1182 160,1191 131,1191', 7, 70), ('171,1037 323,1037 323,1101 313,1103 ^13:304,1118 306,1127 296,1136 ^-3:284,1134 253,1158 251,1168 241,1177 232,1174 ^11:217,1181 213,1181 203,1191 181,1191 172,1182', NATUUR, 70),
            ('366,994 483,994 483,1040 366,1040', 7, 70), ('366,1043 401,1043 402,1152 394,1160 366,1160', 7, 70), ('404,1044 483,1044 483,1081 513,1081 513,1095 505,1104 ^9:492,1120 491,1130 486,1137 ^-4:476,1135 456,1152 ^6:436,1148 432,1148 432,1160 412,1160 405,1152', NATUUR, 70), ('485,1018 526,1018 526,1064 533,1060 ^9:519,1072 515,1080 485,1080', HOUT, 75),
            ('592,1003 659,1003 666,1056 592,1056', 7, 70), ('592,1059 617,1059 618,1170 592,1170', 7, 70), ('621,1060 725,1060 727,1140 ^-3:716,1145 ^4:706,1146 690,1151 664,1153 ^5:656,1153 650,1157 ^7:634,1163 634,1169 621,1170', NATUUR, 70), ('661,1003 682,1003 684,1057 668,1057', HOUT, 75), ('686,1032 738,1032 741,1048 735,1057 686,1057', HOUT, 75), ('742,1024 767,1024 774,1036 768,1050 743,1050', HOUT, 75), ('775,1034 787,1034 787,1039 775,1039', GLAS, 75),
            ('802,1002 873,1002 882,1030 882,1088 802,1088', 7, 70), ('802,1091 827,1091 827,1176 802,1176', 7, 70), ('829,1093 939,1093 938,1152 ^7:929,1152 929,1160 924,1160 ^3:918,1152 878,1152 ^7:870,1153 869,1160 862,1161 856,1172 ^3:850,1172 ^3:845,1173 831,1175', NATUUR, 70), ('884,1030 891,1030 891,1090 884,1090', HOUT, 75), ('892,1022 946,1022 946,1034 892,1034', HOUT, 75), ('922,1035 937,1035 937,1079 922,1079', HOUT, 75), ('892,1052 921,1052 921,1060 892,1060', HOUT, 75), ('892,1080 946,1080 946,1092 892,1092', HOUT, 75),
            ('938,1035 965,1035 969,1046 965,1052 938,1052', HOUT, 75), ('938,1060 965,1060 969,1070 965,1079 938,1079', HOUT, 75), ('970,1041 985,1041 985,1046 970,1046', GLAS, 75), ('970,1067 985,1067 985,1072 970,1072', GLAS, 75)):
        plat(t, m, h)
    # 37-41: stijl met de doorsnede erboven; de stroken lopen verticaal door.
    for om, yv, onder, stroken in (([(117, 1290), (117, 1240), (303, 1240), (303, 1276), (290, 1276), (264, 1284), (232, 1284), (226, 1294), (202, 1296), (196, 1280), (190, 1278), (186, 1292), (154, 1292), (150, 1278), (142, 1296), (134, 1290)], 1296, 1464, [('boss', 5, 157, 1291, 188, 1464)]),
            ([(332, 1370), (332, 1326), (378, 1326), (448, 1238), (526, 1238), (526, 1254), (500, 1278), (494, 1294), (474, 1300), (468, 1318), (444, 1326), (438, 1344), (414, 1350), (410, 1366), (398, 1370)], 1370, 1460, [('rozet', 5, 414, 1356, 438, 1460), ('ranken', 3, 446, 1330, 470, 1460), ('punt', 9, 477, 1304, 493, 1460), ('lelie', 5, 501, 1284, 522, 1460)]),
            ([(558, 1330), (558, 1292), (640, 1292), (640, 1238), (678, 1238), (678, 1252), (716, 1252), (716, 1308), (688, 1310), (680, 1326), (652, 1330), (640, 1336), (606, 1338), (600, 1346), (578, 1348), (570, 1336)], 1348, 1458, [('rozet', 6, 581, 1346, 601, 1458), ('kraal', 6, 637, 1340, 646, 1458), ('lelie', 4, 689, 1314, 712, 1458)]),
            ([(745, 1312), (745, 1256), (810, 1256), (810, 1232), (844, 1232), (844, 1246), (870, 1246), (870, 1306), (812, 1306), (802, 1322), (786, 1328), (770, 1324), (758, 1328)], 1328, 1454, [('blad', 8, 785, 1326, 801, 1454), ('kelk', 3, 815, 1310, 855, 1454), ('kraal', 9, 859, 1310, 868, 1454)]),
            ([(899, 1288), (899, 1230), (981, 1230), (981, 1272), (964, 1276), (958, 1282), (936, 1286), (930, 1292), (912, 1292)], 1292, 1455, [('kraal', 9, 960, 1282, 971, 1455)])):
        # De plattegrond ligt boven de stijl: de voorkant is de onderkant van de tekening.
        q = Polygon([(x, yv-y) for x, y in om]).buffer(0); b.d.append([NATUUR, 2, H-onder, H-1289, rond(q)])
        for soort, n, x0, y0, x1, y1 in stroken:
            y0 = max(y0, 1291)
            kant = [yv-max(y for x, y in LineString([(u, 0), (u, 9e3)]).intersection(Polygon(om).buffer(0)).coords) for u in ((x0*3+x1)/4, (x0+x1)/2, (x0+x1*3)/4)]; d = min(kant)
            if soort == 'boss':
                st = (y1-y0)/n; boss(b, [(x0+d, y0), (x0+d, y1), (x0, y1)][:2]+[(x0, y1+1)], H, [], 0)
                for i in range(n):
                    a, c, z0, z1 = x0, x1, H-y0-st*(i+1)+2, H-y0-st*i-2; b.d.append([NATUUR, 3, [a, d, (c-a)/22, -1], [c, d, -(c-a)/22, -1], [0, z0, 11, (z0+z1)/2, 0, z1]])
                continue
            for g in motief(soort, (0, 0, y1-y0, x1-x0), n):
                b.d.append([NATUUR, 0, round(d-2.6, 1), round(max(kant)+4, 1), rond(Polygon([(x0+y, H-y1+x) for x, y in g.exterior.coords]))])
    plat('575,373 596,373 600,380 600,400 575,400', HOUT, 45)
    # S, V en t: hoe de afschuining van een dagkant begint en eindigt, met blad, ruit, bol en rozet.
    plat('735,1107 806,1107 806,1182 798,1182 ^-9:747,1182 735,1182 735,1170 ^-9:735,1121', NATUUR, 40); plat('734,1168 ^4:737,1130 ^3:734,1168', NATUUR, 34); plat('788,1184 ^4:750,1181 ^3:788,1184', NATUUR, 34)
    b.X = 9e3; b.d.append([NATUUR, 0, 0, 40, [737, H-1239, 803, H-1200]]); versier(b, H, [(737, 1200), (737, 1239)], [('kelk', 1, 748, 1203, 795, 1237)], hoog=5)
    b.d += [[NATUUR, 0, 0, 40, [540, H-1284, 572, H-1218]], [NATUUR, 3, [541, 0, 1.6, -1], [571, 0, -1.6, -1], [0, H-1283, 9, H-1267, 0, H-1251]], [NATUUR, 0, 0, 40, [583, H-1284, 628, H-1218]]]
    boss(b, [(583, 1218), (583, 1284)], H, [(588, 1234, 623, 1268)], 10, 0)
    for x0, z0, w in ((345, 1284, 'bol'), (960, 1240, 'rozet')):
        b.d.append([NATUUR, 2, H-z0, H-z0+90, [x0, 20, x0+20, 0, x0+56, 0, x0+56, 40, x0, 40]])
        for i in (0, 1):
            z = H-z0+30+40*i
            if w == 'bol':
                b.d += [[NATUUR, 2, z+dz, z+dz+3, [round(v, 2) for t in range(16) for v in (x0+10+math.sqrt(121-(dz+1.5)**2)*math.cos(t*math.pi/8), 10+math.sqrt(121-(dz+1.5)**2)*math.sin(t*math.pi/8))]] for dz in range(-10, 9, 3)]
            else:
                for g in motief('rozet', (0, 0, 28, 28), 1):
                    b.d.append([NATUUR, 0, -4, 8, rond(Polygon([(x0+24+x, z-14+y) for x, y in g.exterior.coords]))])
    # a-k: de vormen van de kleine profielen, l-q: hoe ze uit baksteen worden gemetseld.
    for t in ('67,197 106,196 108,258 89,278 69,278', '71,334 110,334 111,382 104,389 96,386 ^9:81,397 82,404 85,408 81,412 73,412', '75,537 114,537 115,584 ^-5:104,594 ^18:94,607 ^-4:83,617 77,617', '401,90 479,90 480,98 ^-8:473,111 ^16:462,121 ^-6:451,129 401,129', '552,88 631,88 631,92 ^-3:624,101 ^5:627,109 ^3:631,127 620,127 ^2:614,121 ^2:607,127 605,120 598,127 552,127',
            '983,188 1024,188 1024,238 ^3:1019,243 1017,242 ^-9:996,252 996,268 983,268', '985,436 1025,436 1025,484 ^-3:1009,500 ^-4:995,515 986,515', '987,545 1026,545 1026,597 1019,605 ^14:1008,616 1001,623 988,623', '80,818 172,818 172,881 145,881 ^-4:129,880 125,872 120,871 ^19:104,858 102,855 ^-10:88,840 80,832', '996,806 1033,806 1034,851 ^-4:1034,865 1033,868 ^8:1019,882 1016,885 ^-3:1003,886 997,886'):
        plat(t, NATUUR, 40)
    for (x0, y0, x1, y1), n, s_, t in (((228, 375, 282, 430), 2, 27, '228,375 281,375 281,405 ^4:270,416 268,417 ^3:258,430 228,430'), ((508, 346, 600, 430), 3, 26, '508,346 585,346 585,372 574,372 574,400 588,400 588,411 577,414 ^-3:568,428 508,428'), ((673, 343, 754, 427), 4, 28, '673,343 752,343 752,377 ^-4:736,397 727,397 721,409 ^12:714,419 708,425 673,425'),
            ((814, 349, 916, 421), 3, 26, '814,349 916,349 916,390 904,390 902,400 896,406 ^6:898,421 ^3:890,421 ^-4:883,421 843,421 ^-4:836,421 ^3:828,421 ^6:830,406 824,402 824,390 814,390'), ((936, 318, 1024, 422), 5, 29, '936,318 1021,318 1021,364 ^4:1006,372 1002,374 ^5:996,390 994,392 ^6:980,400 977,401 ^6:970,419 936,420'), ((216, 574, 302, 671), 4, 29, '231,574 302,574 302,611 292,622 279,624 279,630 273,632 ^13:264,641 257,647 257,662 246,672 216,672 216,651 234,651 234,605 231,605')):
        om = Polygon(pad(t)).buffer(0); h = (y1-y0)/n
        for i in range(n):
            x = x0-(s_/2 if i % 2 else 0)
            while x < x1:
                for d in delen(box(x+.8, y0+i*h+.8, x+s_-.8, y0+(i+1)*h-.8).intersection(om)):
                    if d.area > 5: b.d.append([7, 0, 0, 45, rond(Polygon([(u, H-w) for u, w in d.exterior.coords]))])
                x += s_
        for d in delen(om.buffer(-1.4)):
            b.d.append([MORTEL, 0, 1.5, 44, rond(Polygon([(u, H-w) for u, w in d.exterior.coords]))])


@blad('017L', 'Impostlijsten: lijsten op pijlers en muurstijlen', hoogte=1530)
def _(b, H):
    B = '017L'; v = lambda t, X: volg(B, t, X, 1)
    # 1-12 zijn in de druk half weggevallen: de bewaarde stukken lijn liggen vast, daartussen loopt de stijl recht door.
    lijsten(b, H, B, 1, [(t, X) for t, X in (('152,225 !120,226 120,234 ~132,248 ~146,258 154,264 !154,385', 324), ('!417,223 !375,224 375,234 !390,250 393,260 ~402,268 409,276 !414,280 !414,385', 543), ('!640,226 !597,226 597,236 !614,262 ~624,275 632,292 !632,348 !640,356 !640,385', 720), ('!838,218 !795,220 795,230 !820,276 824,290 830,300 !830,348 828,354 !838,358 !838,385', 955),
        ('!155,493 !95,493 95,500 ~112,515 112,520 !115,548 115,552 ~142,580 156,604 !156,642 145,652 157,674 !157,700', 276), ('!418,489 323,492 323,500 ~352,535 !355,566 !392,567 ~412,590 416,604 !416,680 408,684 420,710', 528), ('!638,490 !582,492 582,502 !592,508 612,532 !626,558 636,580 !636,634 630,636 638,644 !638,700', 775), ('!862,488 !803,490 803,500 822,528 !826,556 845,558 ~860,575 872,580 872,600 !870,680 !866,686 !872,690 !872,710', 960),
        ('160,868 145,876 145,884 ~160,905 162,908 !162,950 152,956 152,960 162,966 !162,1045', 322), ('!418,868 !388,884 388,896 ~402,912 418,930 !418,955 398,962 ~410,980 ~418,1000 418,1008 !418,1045', 522), ('!590,872 574,876 574,886 ~588,910 !592,914 !592,978 584,980 592,992 !592,1045', 725), ('!776,906 !750,908 750,914 770,932 !774,936 !774,984 766,990 !776,1000 !776,1045', 964))])
    for t, X, werk in (('162,1085 162,1114 67,1115 67,1121 ~90,1138 108,1153 !112,1160 ~128,1186 !136,1190 ~150,1210 162,1216 162,1338 136,1342 136,1349 ~150,1376 153,1404 158,1414 162,1436 163,1455', 321, [('blad', 11, 95, 1123, 321, 1152), ('eieren', 6, 128, 1160, 321, 1186), ('hond', 7, 150, 1192, 321, 1213), ('kelk', 1, 163, 1222, 200, 1336), ('ranken', 2, 202, 1222, 321, 1278), ('ranken', 2, 202, 1280, 321, 1336), ('blad', 9, 145, 1348, 321, 1374), ('ruit', 6, 152, 1376, 321, 1406), ('rozet', 7, 162, 1412, 321, 1435)]),
            ('432,1105 432,1114 347,1118 347,1122 ~370,1138 378,1146 378,1168 398,1172 ~412,1195 !428,1202 !428,1222 433,1226 433,1318 389,1322 389,1330 ~412,1355 420,1376 428,1380 428,1410 434,1412 434,1455', 537, [('blad', 9, 368, 1121, 537, 1139), ('rozet', 9, 380, 1148, 537, 1166), ('eieren', 6, 402, 1174, 537, 1198), ('blad', 6, 402, 1331, 537, 1354), ('hond', 5, 418, 1356, 537, 1378)]),
            ('!602,1105 !602,1115 !555,1118 !555,1160 575,1162 ~592,1182 !602,1190 !602,1240 595,1250 602,1258 !602,1300', 640, []), ('!711,1105 !711,1116 !650,1120 652,1130 ~664,1145 676,1162 !690,1200 692,1208 ~708,1225 711,1240 !711,1290', 740, []), ('!812,1105 !812,1112 758,1118 ~775,1130 ~790,1155 808,1164 !800,1200 800,1208 812,1222 !812,1285', 850, []),
            ('637,1300 637,1305 575,1309 575,1314 ~592,1330 602,1338 ~615,1362 632,1374 635,1420 625,1430 638,1440 638,1455', 743, [('blad', 14, 592, 1312, 743, 1326), ('groef', 16, 594, 1327, 743, 1336), ('schub', 9, 610, 1342, 743, 1364), ('rozet', 4, 637, 1384, 743, 1419)]), ('866,1285 866,1293 788,1295 788,1302 ~798,1314 838,1330 ~850,1350 860,1370 864,1405 860,1410 870,1415 870,1455', 970, [('blad', 14, 795, 1297, 970, 1312), ('blad', 10, 848, 1334, 970, 1348), ('rozet', 9, 858, 1354, 970, 1369), ('kraal', 8, 865, 1406, 970, 1412)]),
            ('!962,1085 !962,1111 933,1113 933,1122 ~945,1140 !955,1165 960,1168 !960,1200', 1010, [])):
        p = v(t, X); hoek(b, p, X, H, 90); versier(b, H, p, werk)


if __name__ == '__main__':
    kies = sys.argv[1:] or list(BLAD); uit = json.loads(DOEL.read_text(encoding='utf-8')) if DOEL.exists() and sys.argv[1:] else {}
    for s in kies:
        naam, zicht, H, f = BLAD[s]; b = Bouw(); f(b, H); d = b.uitvoer(); hart(d); uit[s] = {'n': naam, 's': 'opbouw', 'z': zicht, 'd': d}; print(s, len(d), end='  ', flush=True); toon(s)
    DOEL.write_text(json.dumps(dict(sorted(uit.items())), ensure_ascii=False, separators=(',', ':'))+'\n', encoding='utf-8', newline='\n')
    print('\n', len(uit), 'bladen,', round(DOEL.stat().st_size/1e6, 2), 'MB')
