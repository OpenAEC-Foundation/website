"""Doorsneden en metselwerk per laag: gemetselde lijsten, goten, balken en lood, in aanzicht, in doorsnede en op de hoek.

Een doorsnede is een plak van `D` diep; x ligt op de plaat, dus wat links uitsteekt steekt in het echt voor de muur uit.
"""
from gevel import *

__all__ = ['D', 'Snede', 'rijen', 'muizentand', 'klosrij', 'keer', 'schelp', 'spits', 'diamant', 'diamantblok', 'piramide', 'draai_om', 'gewaad']
D = 62


class Snede:
    def __init__(s, b, H, blad_=None):
        s.b, s.H, s.k = b, H, blad_

    def stuk(s, mat, tekst, d0=0, d1=D):
        """Een vol stuk met de omtrek `tekst` (zoals `pad`) of een vak (x0, y0, x1, y1), van diepte d0 tot d1."""
        q = Polygon(pad(tekst)).buffer(0) if isinstance(tekst, str) else box(*tekst) if len(tekst) == 4 and not hasattr(tekst[0], '__len__') else Polygon(tekst).buffer(0)
        for d in zonder_gaten(q):
            if d.area > .5: s.b.d.append([mat, 0, round(d0, 1), round(d1, 1), rond(Polygon([(x, s.H-y) for x, y in d.exterior.coords]))])
        return q

    def strook(s, mat, weg, dik=4, d0=0, d1=D, rond_=1):
        """Een plaat of leiding die de lijn volgt: lood, zink, leien, gootwanden."""
        q = LineString(pad(weg) if isinstance(weg, str) else weg).buffer(dik/2, quad_segs=3, cap_style=1 if rond_ else 2)
        for d in zonder_gaten(q): s.b.d.append([mat, 0, round(d0, 1), round(d1, 1), rond(Polygon([(x, s.H-y) for x, y in d.exterior.coords]))])

    def staaf(s, mat, x, y, r, d0=0, d1=D):
        """Een ronde staaf of rol die naar achteren loopt."""
        s.b.d.append([mat, 0, round(d0, 1), round(d1, 1), rond(Point(x, s.H-y).buffer(r, quad_segs=5))])

    def ring(s, mat, x, y, r, r2, d0=0, d1=D):
        """Een oog of ring waar je doorheen kijkt."""
        for d in zonder_gaten(Point(x, s.H-y).buffer(r, quad_segs=6).difference(Point(x, s.H-y).buffer(r2, quad_segs=6))): s.b.d.append([mat, 0, round(d0, 1), round(d1, 1), rond(d)])

    def muur(s, x0, x1, y0, y1, n, strek=38, d0=0, d1=D, mat=BAK, voeg=1., begin=0):
        """Doorgesneden metselwerk: n lagen, om en om versprongen."""
        h = (y1-y0)/n
        for i in range(n):
            x = x0-(strek/2 if (i+begin) % 2 else 0)
            while x < x1-.5:
                e = x1 if x+strek > x1-6 else x+strek; s.stuk(mat, (max(x0, x+voeg/2 if x > x0 else x0), y0+i*h+voeg/2, e-(voeg/2 if e < x1 else 0), y0+(i+1)*h-voeg/2), d0, d1); x = e
        s.stuk(MORTEL, (x0+.6, y0+.4, x1-.6, y1-.4), d0+.8, d1-.8)

    def hoekmuur(s, rijen, X, L=200, strek=26, kop=13, mat=BAK, voeg=1.1, snij=38):
        """Metselwerk op de hoek: vooraan de doorsnede, links de zijkant die naar achteren loopt. `rijen` = [(y0, y1, x[, (breedte, steek, x2, eerste)])];
        met het laatste staan er tanden op x voor een wand op x2."""
        for i, (y0, y1, x, *t) in enumerate(rijen):
            w = t[0][2] if t else x; a, e = y0+voeg/2, y1-voeg/2; xs = [w+kop]
            while xs[-1] < X: xs.append(X if xs[-1]+snij*(.5 if len(xs) == 1 and i % 2 else 1) > X-8 else xs[-1]+snij*(.5 if len(xs) == 1 and i % 2 else 1))
            for p, q in zip(xs, xs[1:]): s.stuk(mat, (p+voeg/2, a, q-(voeg/2 if q < X else 0), e), 0, L)
            d = -(strek/2 if i % 2 else 0)
            while d < L-.5: v = L if d+strek > L-6 else d+strek; s.stuk(mat, (w, a, w+kop-voeg/2, e), max(0, d+voeg/2 if d > 0 else 0), v-(voeg/2 if v < L else 0)); d = v
            s.stuk(MORTEL, (w+1, y0-.1, X-.7, y1+.1), .9, L-.9)
            if t:
                b_, st, _, eerste = t[0]; d = eerste
                while d < L-2: s.stuk(mat, (x, a, w+3, e), max(0, d), min(L, d+b_)); d += st


def rijen(g, x0, x1, lijst_, strek=40, diep=30, mat=BAK, voeg=1.1):
    """Metselwerk in aanzicht met een eigen uitsprong per laag: [(y0, y1, uit[, tanden, uit2])]; `tanden` = [(a, e), ...] of (eerste, breedte, steek).
    Bij tanden staan de stenen op `uit` en ligt de wand ertussen op `uit2`."""
    for i, (y0, y1, uit, *t) in enumerate(lijst_):
        a, e, w = y0+voeg/2, y1-voeg/2, t[1] if t else uit; x = x0-(strek/2 if i % 2 else 0)
        while x < x1-.5:
            v = x1 if x+strek > x1-.2*strek else x+strek; g.vlak((max(x0, x+voeg/2 if x > x0 else x0), a, v-(voeg/2 if v < x1 else 0), e), w, diep, mat, klein=.5); x = v
        g.vlak((x0+.3, y0-.2, x1-.3, y1+.2), w-1, diep-1, MORTEL)
        if t:
            p = t[0]
            if not hasattr(p[0], '__len__'): p = [(p[0]+k*p[2], p[0]+k*p[2]+p[1]) for k in range(200) if p[0]+k*p[2] < x1-2]
            for u, v in p:
                if min(v, x1) > max(u, x0)+1: g.vlak((max(u, x0), a, min(v, x1), e), uit, -w+4, mat, klein=.5)


def muizentand(g, x0, x1, y0, y1, steek, uit, terug_, mat=BAK):
    """Een rij overhoekse stenen: driehoekige tanden met de punt naar voren."""
    n = max(1, round((x1-x0)/steek)); w = (x1-x0)/n
    for i in range(n): g.zet(mat, 2, round(g.H-y1+.5, 1), round(g.H-y0-.5, 1), [round(v, 1) for v in (x0+i*w+.6, -terug_+2, x0+i*w+.6, -terug_, x0+(i+.5)*w, -uit, x0+(i+1)*w-.6, -terug_, x0+(i+1)*w-.6, -terug_+2)])


def klosrij(b, H, blad_, wand, tekst, plaatsen, **k):
    """Consoles (zoals `Lijst.klos`) tegen een rechte wand: `wand` is het muurvlak in de doorsnede, `plaatsen` zijn (xa, xb) in het aanzicht."""
    l = Lijst(Bouw(), H, blad_, wand, 9e3); l.klos(tekst, plaatsen, **k); b.d += l.los


def keer(tekst):
    """Dezelfde profiellijn in spiegelbeeld, voor doorsneden die naar rechts uitsteken (gebruik dan ook de muur met een minteken)."""
    return ' '.join(f'{-x:.2f},{y:.2f}' for x, y in pad(tekst))


def schelp(g, cx, cy, r, n, voor, achter, mat=N):
    """De schelp van een nis: n holle ribben vanuit het midden (cx, cy), van diepte `achter` in het hart naar `voor` aan de rand."""
    def rib(a, w, op):
        k = [(-(achter+(voor-achter)*(1-math.cos(t*math.pi/18))+op*math.sin(t*math.pi/18)), r*math.sin(t*math.pi/18)) for t in range(1, 10)]; q = k+[(y+4, z) for y, z in reversed(k)]
        t = math.tan(w); c, s_ = math.cos(a), math.sin(a)
        g.b.d.append({'g': [[mat, 1, 0, 0, [round(v, 2) for p in q for v in p], round(-t, 4), round(t, 4), 1]], 'm': [round(c, 5), 0, round(s_, 5), round(cx, 2), 0, 1, 0, 0, round(-s_, 5), 0, round(c, 5), round(g.H-cy, 2)]})
    w = math.pi/n
    for i in range(n): rib(-math.pi/2+w*(i+.5), w/2, 0)
    for i in range(1, n): rib(-math.pi/2+w*i, w*.13, 2.2)


def spits(x0, x1, onder, geb, top):
    """Opening met een spitsboog: rechte dagkanten tot de geboorte `geb`, de punt op hoogte `top`."""
    w, h = (x1-x0)/2, geb-top; R = (w*w+h*h)/(2*w); a = math.atan2(h, R-w) if R > w else math.pi/2; k = [(x0+R-R*math.cos(a*i/8), geb-R*math.sin(a*i/8)) for i in range(9)]
    return Polygon([(x0, onder), *k, *[(x0+x1-x, y) for x, y in reversed(k[:-1])], (x1, onder)]).buffer(0)


def diamant(g, x0, x1, y0, y1, uit, hoog, mat=N):
    """Een diamantkop: een vierzijdige piramide op het vlak dat `uit` voor de muur ligt."""
    w = (x1-x0)/2; k = w/hoog; g.zet(mat, 1, round(x0-k*uit, 2), round(x1+k*uit, 2), [round(v, 2) for v in (-uit, g.H-y1, -uit-hoog, g.H-(y0+y1)/2, -uit, g.H-y0)], round(-k, 4), round(k, 4), 0)


def diamantblok(g, x0, x1, y0, y1, uit, hoog, links=1, rechts=1, mat=N):
    """Een langgerekte diamantkop met een nok; `links` en `rechts` zijn schuin (1) of recht afgesneden (0)."""
    k = (y1-y0)/2/hoog; a, e = k*links, k*rechts; g.zet(mat, 1, round(x0-a*uit, 2), round(x1+e*uit, 2), [round(v, 2) for v in (-uit, g.H-y1, -uit-hoog, g.H-(y0+y1)/2, -uit, g.H-y0)], round(-a, 4), round(e, 4), 0)


def piramide(g, v, uit, hoog, mat=N):
    """Een spitse kop op een willekeurig vierkant, wigvormig of driehoekig vlak: elke kant loopt schuin op naar het midden."""
    q = g.vorm(v); c = q.centroid; p = [(x, g.H-y) for x, y in q.exterior.coords[:-1]]; p = p if Polygon(p).exterior.is_ccw else p[::-1]; c = (c.x, g.H-c.y); d = []
    for (ax, az), (bx, bz) in zip(p, p[1:]+p[:1]):
        l = math.hypot(bx-ax, bz-az)
        if l < .5: continue
        ux, uz = (bx-ax)/l, (bz-az)/l; e, h = (c[0]-ax)*ux+(c[1]-az)*uz, -(c[0]-ax)*uz+(c[1]-az)*ux
        d.append({'g': [[mat, 0, round(-uit, 2), round(1-uit, 2), [0, 0, round(l, 2), 0, round(e, 2), round(h, 2)], round(-hoog/h, 4), 0, 1]], 'm': [round(ux, 5), 0, round(-uz, 5), round(ax, 2), 0, 1, 0, 0, round(uz, 5), 0, round(ux, 5), round(az, 2)]})
    g.b.d.append({'g': d})


def draai_om(b, H, cx, cy, graden, doe, blad_=None):
    """Teken iets op een vlak (x vanaf 0, `uit` is de afstand tot de as) en zet het gedraaid om de staande as (cx, cy); positief is naar links."""
    w = Bouw(); w.X = 9e3; doe(Gevel(w, H, blad_)); a = -math.radians(graden); c, s_ = math.cos(a), math.sin(a)
    plat = [e for u in w.d for e in (u['g'] if isinstance(u, dict) and 'g' in u and 'm' not in u and 'w' not in u else [u])]
    b.d.append({'g': plat, 'm': [round(c, 5), round(-s_, 5), 0, cx, round(s_, 5), round(c, 5), 0, cy, 0, 0, 1, 0]})


def gewaad(b, H, cx, cy, hoeken, lagen_, mat=N):
    """Een veelhoekige toren uit lagen: (y0, y1, straal onder, straal boven) worden dunne schijven; `hoeken` in graden, 90 is naar voren."""
    for y0, y1, r0, r1 in lagen_:
        n = 1 if abs(r0-r1) < .6 else max(2, round(abs(y1-y0)/2.5))
        for i in range(n):
            r = r1+(r0-r1)*(i+.5)/n; b.d.append([mat, 2, round(H-(y0+(y1-y0)*(i+1)/n), 1), round(H-(y0+(y1-y0)*i/n), 1), [round(v, 1) for a in hoeken for v in (cx+r*math.cos(math.radians(a)), cy-r*math.sin(math.radians(a)))]])
