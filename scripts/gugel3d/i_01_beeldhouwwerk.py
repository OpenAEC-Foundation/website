"""Beeldhouwwerk op de lijsten van deel I: bladen, vlechtwerk, kanalen en ranken als hoogteveld op het gebogen vlak van een lijst."""
import copy

from gevel import *
from snede import *
from klei import Klei, nd
from i_11_kleine_vensters import rand_
from i_36_poorten import zet_om


def voorvlak(p, y):
    """Hoe ver de lijst met profiel `p` op hoogte y voor zijn muurvlak staat, gemeten vanaf het verste punt (altijd 0 of negatief)."""
    return -terug(p, min(max(y, p[0][1]+.05), p[-1][1]-.05))


def beeldhouw(g, p, X, y0, y1, doe, cel=.65, om=1, glad=.45, los=2., kort=0., mat=N, van=None, uit=0., sterk=1.35):
    """Boetseer op de lijst met profiel `p` tussen y0 en y1, van de hoek tot X. `doe` krijgt het veld (Klei) in plaatmaten;
    met `om` loopt het werk de hoek om. `kort` laat de zijkant eerder ophouden, `van` begint pas bij die x, `sterk` maakt al het werk hoger."""
    x0 = min(x for x, _ in p); D = min(X-x0, max(200, max(x for x, _ in p)-x0+12))-kort; k = Klei((x0-4, y0, X, y1), cel); doe(k); k.h = k.h*sterk; k.nx = max(2, min(k.nx, int((X-k.x0)/cel)+1))
    for n in ('h', 'X', 'Y', 'binnen'): setattr(k, n, getattr(k, n)[:, :k.nx])
    px = np.array([x0-voorvlak(p, y) for y in k.Y[:, 0]])[:, None]; k.h = np.where((k.X >= px-np.minimum(k.h*.55, los)) & (k.Y >= y0) & (k.Y <= y1), k.h, 0)
    if van is not None: k.h = np.where(k.X >= van, k.h, 0)
    drager = [(voorvlak(p, y)+uit, y) for y in np.linspace(y0, y1, max(12, int((y1-y0)/1.2)))]
    if om:
        z = copy.copy(k); z.h = np.where(k.X <= x0+D-1, k.h, 0); z.h[:, -1] = 0
        zet_om(g, [0, 1, 0, x0, 1, 0, 0, -x0, 0, 0, 1, 0], lambda h: z.klaar(h, mat=mat, glad=glad, drager=drager))
    k.klaar(g, mat=mat, glad=glad, drager=drager)


def rij(k, steek, eerste, y0, y1, doe, om=0, scheef=0.):
    """Zet een motief op elke steek; `doe` tekent het op een eigen veld met x = 0 in het hart. Met `om` staat elke tweede gespiegeld,
    `scheef` verschuift het motief naar beneden toe."""
    c = Klei((-steek/2-3, y0-3, steek/2+3, y1+3), k.cel); doe(c); u = k.X-eerste-scheef*(k.Y-y0); n = np.round(u/steek); v = u-n*steek; v = np.where(n % 2, -v, v) if om else v
    k.op(nd.map_coordinates(c.h, [(k.Y-c.y0)/c.cel, (v-c.x0)/c.cel], order=1)*((k.Y >= y0-2) & (k.Y <= y1+2)))


def kanalen(k, vakken, diep, dam=None, vlak=None, r=None):
    """Holle kanalen met ronde einden (x0, y0, x1, y1[, recht]) in een dam die `dam` hoog op de lijst ligt; `vlak` begrenst de dam."""
    q = unary_union([box(*v[:4]) if len(v) > 4 else stadion_(*v) for v in vakken]); d = dam or diep; m = k.masker(q); s = r or min((v[2]-v[0])/2 for v in vakken)
    top = np.full_like(k.h, d) if vlak is None else np.where(k.masker(box(*vlak)) > 0, d, 0); k.op(np.where(m > 0, np.maximum(d-diep*np.sqrt(np.clip(1-(1-np.clip(m/s, 0, 1))**2, 0, 1)), .4)*(top > 0), top))


def stadion_(x0, y0, x1, y1):
    r = (x1-x0)/2-.05; return LineString([((x0+x1)/2, y0+r), ((x0+x1)/2, y1-r)]).buffer(r, 8)


def lobblad(c, x, y0, y1, b, n=2, top=4., zij=.34, krom=.5, midden=.36, nerf=1.1, basis=.8, van=.02, tot=.5, spits=.36):
    """Een blad van wortel y0 naar punt y1 met n paar lobben; b is de hele breedte."""
    s = y1-y0
    for i in range(n):
        f = van+(tot-van)*i/max(1, n-1); w = b/2*(1-.32*i/max(1, n-1)); l = min(.98, f+spits)
        for e in (-1, 1): c.blad([(x, y0+s*f), (x+e*w*krom, y0+s*(f+.1*spits/.36)), (x+e*w*.86, y0+s*(f+l)/2), (x+e*w, y0+s*l)], b*zij, top*.82, basis, nerf*.8, .5)
    c.blad([(x, y0-s*.04), (x, y1)], b*midden, top, basis, nerf, .45); return c


def hartblad(c, x, y0, y1, b, top=3.5, rand=1.6, nerf=1.2, hart=.6):
    """Een waterblad: een brede, bolle tong met opstaande rand en een nerf, van y0 naar de punt y1."""
    q = Polygon([(x-b*.42, y0), (x-b*.5, y0+(y1-y0)*.35), (x-b*.36, y0+(y1-y0)*.68), (x-b*.12, y0+(y1-y0)*.9), (x, y1), (x+b*.12, y0+(y1-y0)*.9), (x+b*.36, y0+(y1-y0)*.68), (x+b*.5, y0+(y1-y0)*.35), (x+b*.42, y0)]).buffer(.8).buffer(-.8)
    m = c.masker(q); c.op(np.where(m > 0, np.where(m < rand, top*np.sqrt(np.clip(m/rand*2-(m/rand)**2, 0, 1)), top*(hart+(1-hart)*np.exp(-((m-rand)/3)**2))), 0)); c.streng([(x, y0), (x, y0+(y1-y0)*.92)], b*.14, top, 0, b*.05); return c


def spiraal(x, y, r, kant=1, begin=90, slag=1.4, kern=.2, n=26):
    """Punten van een voluut, van buiten naar binnen; kant 1 draait met de klok mee op het papier."""
    return [(x+r*(1-(1-kern)*i/n)*math.cos(t), y-r*(1-(1-kern)*i/n)*math.sin(t)) for i in range(n+1) for t in [math.radians(begin)-kant*2*math.pi*slag*i/n]]


def vloei(p, n=6):
    """Een vloeiende lijn door de punten."""
    q = [p[0], *p, p[-1]]; uit = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for i in range(n): t = i/n; uit.append(tuple(.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(3*b[j]-a[j]-3*c[j]+d[j])*t**3) for j in (0, 1)))
    return uit+[tuple(p[-1])]


# ---- Steenwerk ----
def stuk(g, x0, y0, x1, y1, u, h, cx, cy=None, half=0, mat=N):
    """Een stuk met afgeschuinde kanten: het grondvlak ligt op `u`, de voorkant h hoger en cx en cy smaller aan elke kant.
    Met `half` is de rechterkant recht afgesneden."""
    cy = min(cx if cy is None else cy, (y1-y0)/2-.01); cx = min(cx, (x1-x0)/(1 if half else 2)-.01); H = g.H
    g.zet(mat, 3, [round(x0, 2), round(-u, 2), round(cx/h, 4), -1], [round(x1, 2), round(-u, 2), 0 if half else round(-cx/h, 4), -1], [0, round(H-y1, 2), h, round(H-y1+cy, 2), h, round(H-y0-cy, 2), 0, round(H-y0, 2)])


def kussen(g, x0, y0, x1, y1, u, h, c, half=0, rond_=0, mat=N):
    """Een blok met afgeschuinde of (met `rond_`) afgeronde kanten."""
    if not rond_: return stuk(g, x0, y0, x1, y1, u, h, c, None, half, mat)
    for i in range(3):
        a, b = i*math.pi/6, (i+1)*math.pi/6; s = c*(1-math.cos(a)), c*(1-math.cos(b)); stuk(g, x0+s[0], y0+s[0], x1-(0 if half else s[0]), y1-s[0], u+h*math.sin(a), h*(math.sin(b)-math.sin(a)), s[1]-s[0], None, half, mat)


def diamantkop(g, x0, y0, x1, y1, u, trap, half=0, mat=N):
    """Een diamantkop in trappen: `trap` = [(vlakke rand, hoogte, breedte van de schuine kant), ...] en tot slot de hoogte van de punt."""
    e = 1-half
    for r, h, c in trap[:-1]: x0 += r; y0 += r; x1 -= r*e; y1 -= r; stuk(g, x0, y0, x1, y1, u, h, c, None, half, mat); x0 += c; y0 += c; x1 -= c*e; y1 -= c; u += h
    r, h = trap[-1]; x0 += r; y0 += r; x1 -= r*e; y1 -= r; m = (y1-y0)/2
    if half and x1-x0 < m*1.9:                                             # een afgesneden kop: drie vlakken tot aan de snede
        w = x1-x0; t = min(1., w/m); H = g.H; f = lambda q, a, k, l: g.zet(mat, 0, round(a, 3), round(-u+.8, 2), [round(v, 2) for v in q], k, 0, l)
        f([x0, H-y1, x0+m*t, H-y1+m*t, x0+m*t, H-y0-m*t, x0, H-y0] if t < 1 else [x0, H-y1, x0+m, H-y0-m, x0, H-y0], -u+h/m*x0, -h/m, 0)
        f([x0, H-y1, x1, H-y1, x1, H-y1+m*t, x0+m*t, H-y1+m*t] if t >= 1 else [x0, H-y1, x1, H-y1, x1, H-y1+m*t], -u+h/m*(H-y1), -h/m, 1); f([x0, H-y0, x0+m*t, H-y0-m*t, x1, H-y0-m*t, x1, H-y0] if t >= 1 else [x0, H-y0, x1, H-y0-m*t, x1, H-y0], -u-h/m*(H-y0), h/m, 1); return
    stuk(g, x0, y0, x1, y1, u, h, (x1-x0)/2, m, 0, mat)


def om_hoek(g, p, X, doe, kort=0.):
    """Teken `doe` op de voorkant en, voor zover het erop past, ook op de zijkant van de hoek met profiel `p`."""
    x0 = min(x for x, _ in p); D = min(X-x0, max(200, max(x for x, _ in p)-x0+12))-kort; doe(g); w = Bouw(); w.X = 9e3; doe(Gevel(w, g.H)); reik = lambda u: max(u[2][0], u[3][0]) if u[1] == 3 else u[3] if u[1] == 1 else max(u[4][::2]); d = [u for u in w.d if reik(u) <= x0+D]
    if d: g.b.d.append({'g': d, 'm': [0, 1, 0, round(x0, 2), 1, 0, 0, round(-x0, 2), 0, 0, 1, 0]})


def blokwerk(g, p, X, voegen, strek, voeg=2.8, diep=3.2, soort=None, mat=N):
    """Een sokkel of muur uit gehouwen stenen, met duidelijke voegen: zoals `lagen`, maar met de kern verder terug."""
    b = g.b; i = len(b.d); lagen(b, p, X, g.H, voegen, mat=mat, strek=strek, voeg=voeg, soort=soort)
    b.d[i:] = [u for u in b.d[i:] if not (isinstance(u, dict) and u['g'][0][0] == MORTEL)]
    x0 = min(x for x, _ in p); Y = min(X-x0, max(90, max(x for x, _ in p)-x0+25)); t = Polygon([*p, (X, p[-1][1]), (X, p[0][1])]).buffer(0).buffer(-diep, join_style=2).intersection(box(x0, p[0][1]+1, X, p[-1][1]-1))
    for d in delen(t):
        for u in delen(d.intersection(box(x0-9, -9e3, x0+Y-1, 9e3))):
            b.d.append({'g': [[mat, 0, round(-x0, 1), round(Y-1, 1), rond(Polygon([(x, g.H-y) for x, y in u.exterior.coords])), 1, 0, 0], [mat, 1, round(x0, 1), round(X-.6, 1), rond(Polygon([(x-x0, g.H-y) for x, y in u.exterior.coords])), 1, 0, 0]]})


def naar_voren(g, d, doe, dx=0.):
    """Teken `doe` en zet het d dichter naar de kijker (negatief is verder weg)."""
    zet_om(g, [1, 0, 0, dx, 0, 1, 0, -d, 0, 0, 1, 0], doe)


def steenlagen(g, p, X, lagen_, voeg=3.4, diep=4., mat=N):
    """Een muur met profiel `p` in lagen met opgegeven stootvoegen: lagen_ = [(y0, y1, [x van elke voeg]), ...]; de eerste steen gaat de hoek om."""
    x0 = min(x for x, _ in p); vol = Polygon([*p, (X, p[-1][1]), (X, p[0][1])]).buffer(0)
    for y0, y1, v in lagen_:
        q = vol.intersection(box(x0-9, y0+voeg/2, X+9, y1-voeg/2)); r = [(x, y) for x, y in list(q.exterior.coords)[:-1] if x < X-.01]; r.sort(key=lambda t: t[1]); d = min(x for x, _ in r)-x0; e = v[0]-voeg/2 if v else X; hoek(g.b, r, e, g.H, 60, mat, voor=-d)
        for a, b in zip(v, [*v[1:], X+voeg/2]): g.zet(mat, 1, round(a+voeg/2, 1), round(b-voeg/2, 1), rond(Polygon([*[(x-x0, g.H-y) for x, y in r], (r[-1][0]-x0+40, g.H-r[-1][1]), (r[0][0]-x0+40, g.H-r[0][1])]).buffer(0)))
    t = [(x+diep, y) for x, y in p]; hoek(g.b, t, X-.4, g.H, 60, mat, voor=-diep)


def ruis(k, grof=5., zaad=1):
    """Een onregelmatig gehakt vlak: waarden tussen 0 en 1 met vlekken van ongeveer `grof` mm."""
    r = np.random.default_rng(zaad); a = nd.gaussian_filter(r.random(k.h.shape), grof/k.cel/2, mode='reflect'); b = nd.gaussian_filter(r.random(k.h.shape), grof/k.cel/5, mode='reflect')
    s = lambda q: (q-q.min())/(q.max()-q.min()); return .7*s(a)+.3*s(b)


def ruwe_steen(k, vakken, hoog=5., ruw=3., rand=5., straal=4., grof=6., zaad=1, slag=.5):
    """Ruw gehakte stenen in de vakken (x0, y0, x1, y1): vanaf de rand bol oplopend, met een ongelijk vlak erop."""
    r = ruis(k, grof, zaad)
    for x0, y0, x1, y1 in vakken:
        m = k.masker(box(x0+straal, y0+straal, x1-straal, y1-straal).buffer(straal, 6)); t = np.clip(m/rand, 0, 1); k.op(np.where(m > 0, hoog*(1-(1-t)**2)**slag+ruw*(r-.4)*t, 0))


def snijvlak(g, p, X, dx=0., voor=1.5):
    """Rechts van het aanzicht staat de lijst in doorsnede: het profiel `p` (punten of tekst zoals `pad`), dx naar rechts, als gesneden plak vooraan."""
    p = pad(p) if isinstance(p, str) else p; q = Polygon([(x+dx, g.H-y) for x, y in p]+[(X, g.H-p[-1][1]), (X, g.H-p[0][1])]).buffer(0)
    for d in delen(q): g.zet(N, 0, -voor, 60, rond(d))


def loper(k, x0, X, y0, y1, steek, b=5., hoog=4., slag=1.5):
    """Een lopende hond: krullende golven die in elkaar overgaan, van x0 tot X, tussen y0 en y1."""
    r = (y1-y0)/2; m = (y0+y1)/2; n = int((X-x0)/steek)+2
    for i in range(n):
        c = x0+steek*(i+.5)+r*.2; s = spiraal(c, m, r-b/2, 1, 150, slag, .16, 40); w = vloei([(c-steek*.72, y1-b/2), (c-steek*.5, y1-b*1.1), (c-steek*.3, m+r*.1), s[0]], 5)[:-1]+s; k.streng(w, b, hoog, 0, b*.7, .4); k.bol(*s[-1], b*.62, b*.62, hoog*1.15)


def verkropping(g, p, dx, X, uit=14., diep=None):
    """De lijst springt rechts naar voren over een penant: hetzelfde profiel, dx naar rechts en `uit` dichterbij, tot X. Geeft het profiel terug."""
    q = [(x+dx, y) for x, y in p]; hoek(g.b, q, X, g.H, diep, voor=uit); return q
