"""Gugel, plaat II.5: perklijsten en rozetten. Vijf plafonds met hun perklijsten, zevenentwintig profielen, versierde lijsten en rozetten van stuc, van onderen gezien."""
import functools
from PIL import Image, ImageDraw
from skimage.measure import find_contours
from i_59_verschillende_vloeren import *

B_60 = '094L'
SNIJ = LEI                                                              # de kleur van een snijvlak


# ---- Gegoten versiering, getrokken uit de plaat ----
@functools.lru_cache(None)
def gipskaart(blad_, naam, vak, dam=(), keel=1.2, fijn=.25, niveau=.5, klein=.5, sluit=.35, **k):
    """Verdeel het wit tussen de getekende lijnen in vakken: nauwe doorgangen (tot twee keer `keel`) scheiden twee vakken, `dam` sluit een open omtrek met lijnstukken (x0, y0, x1, y1).
    Geeft de afstand tot de lijn en per vakje het nummer van het vak, van groot naar klein; 0 is een lijn."""
    from skimage.segmentation import watershed
    x0, y0, x1, y1 = vak; n, m = int(round((x1-x0)/fijn)), int(round((y1-y0)/fijn)); im = Image.new('1', (n, m)); d = ImageDraw.Draw(im); P = lambda r: [((x-x0)/fijn-.5, (y-y0)/fijn-.5) for x, y in r.coords]
    for q in sorted(lijnwerk(blad_, naam, vak, niveau, klein, 0., .05, sluit, **k), key=lambda q: -Polygon(q.exterior).area): d.polygon(P(q.exterior), fill=1); [d.polygon(P(r), fill=0) for r in q.interiors]
    for a in dam: d.line([((a[0]-x0)/fijn, (a[1]-y0)/fijn), ((a[2]-x0)/fijn, (a[3]-y0)/fijn)], fill=1, width=3)
    wit = ~np.asarray(im); D = nd.distance_transform_edt(wit)*fijn; los, a = nd.label(wit); kern, b = nd.label(D > keel); heeft = np.unique(los[kern > 0]); rest = wit & ~np.isin(los, heeft); M = np.where(kern > 0, kern, np.where(rest, los+b, 0))
    W = watershed(-D, M, mask=wit); nr, tel = np.unique(W[W > 0], return_counts=True); vol = np.zeros(W.max()+1, int); vol[nr[np.argsort(-tel, kind='stable')]] = np.arange(1, len(nr)+1); return D, vol[W]


def vloei(p, n=3):
    """Een vloeiende rank door de hoekpunten van een pad."""
    p = [np.array(q, float) for q in p]
    for _ in range(n): p = [p[0], *[q for a, b in zip(p, p[1:]) for q in (a*.75+b*.25, a*.25+b*.75)], p[-1]]
    return [(float(a), float(b)) for a, b in p]


def delen_lijn(r):
    from shapely.ops import linemerge
    r = linemerge(r) if hasattr(r, 'geoms') else r; return list(r.geoms) if hasattr(r, 'geoms') else [r]


def ringvlak(cx, cy, r0, r1): return cirkel(cx, cy, r1).difference(cirkel(cx, cy, r0)) if r0 > 0 else cirkel(cx, cy, r1)


def gips(g, naam, vak, U=0., grond=(), top=3.6, basis=1.3, rand=2.6, cel=.6, binnen=None, hoog=None, alleen=None, bodem=None, dek=0, kopie=None, mat=WIT, lijn_=.9, blad_=None, fijn=.25, **k):
    """Gegoten ornament op het vlak `U`: de vakken tussen de getekende lijnen komen bol naar voren, de lijnen worden groeven, de vakken met een nummer in `grond` blijven leeg. `hoog` geeft vakken een eigen hoogte,
    `alleen` neemt alleen die vakken. `bodem(x, y)` is de welving van de lijst onder het ornament; met `dek` wordt ook het lege veld daarvan meegenomen.
    `kopie` = [(nummers, dx, dy), ...] herhaalt vakken op een andere plek."""
    D, W = gipskaart(blad_ or B_60, naam, vak, fijn=fijn, **k); x0, y0, x1, y1 = vak
    for nr, dx, dy in kopie or ():
        a, b = round(dy/fijn), round(dx/fijn); M = nd.shift(np.isin(W, nr).astype(float), (a, b), order=0) > .5; W, D = np.where(M, 900, W), np.where(M, nd.shift(D, (a, b), order=1), D)
    weg = np.isin(W, list(grond)) if alleen is None else ~np.isin(W, [0, *alleen]); heel = np.ones(W.shape, bool)
    if binnen is not None:
        R = Image.new('1', (W.shape[1], W.shape[0])); T = ImageDraw.Draw(R)
        for q in delen(binnen): T.polygon([((x-x0)/fijn-.5, (y-y0)/fijn-.5) for x, y in q.exterior.coords], fill=1); [T.polygon([((x-x0)/fijn-.5, (y-y0)/fijn-.5) for x, y in r.coords], fill=0) for r in q.interiors]
        heel = np.asarray(R); weg = weg | ~heel
    vol = (W > 0) & ~weg; d = np.where(vol, D, 0); T_ = np.full(W.shape, float(top))
    for i, h in (hoog or {}).items(): T_[W == i] = h
    t = np.clip(d/rand, 0, 1); h = np.where(vol, basis+(T_-basis)*np.sqrt(1-(1-t)**2), 0); dicht = heel & ~weg & (nd.distance_transform_edt(~vol)*fijn <= lijn_); h = np.where(vol, h, np.where(dicht, basis*.8, 0)); M = heel if dek else h > 0
    h = nd.gaussian_filter(h, cel/fijn*.42); K = Klei(vak, cel); P = [((K.Y-K.y0)/fijn).ravel(), ((K.X-K.x0)/fijn).ravel()]; K.h = np.maximum(nd.map_coordinates(h, P, order=1, mode='nearest'), .4).reshape(K.h.shape)
    if bodem: K.h = K.h+bodem(K.X, K.Y)
    K.h = np.where(nd.map_coordinates(M.astype(float), P, order=1, mode='constant').reshape(K.h.shape) > .5, K.h, 0); K.klaar(g, U, mat, 0, None, 1, 40 if bodem else 5)


def prof_(tekst): P = pad(tekst) if isinstance(tekst, str) else tekst; return [a for a, _ in P], [b for _, b in P]
def welf(tekst, a): X, Y = prof_(tekst); return np.interp(a, X, Y)


def lauwer(g, weg, R, uit, steek=11., b=8., l=15., plat=.8, bessen=1, staaf=1, rijen=(-.62, 0, .62)):
    """Een ronde staaf met laurierbladen die elkaar overlappen, met bessen ertussen; zonder `staaf` alleen de bladen, op een lijst die er al ligt."""
    p = g.weg(weg)
    if staaf: steel(g, p, R, R, uit, plat, WIT)
    L = LineString(p); n = max(2, round(L.length/steek)); s = L.length/n
    for i in range(n):
        for j, v in enumerate(rijen):
            t = s*(i+(.5 if j % 2 else 0)); A, B = L.interpolate(t), L.interpolate(min(t+2, L.length)); a = math.atan2(B.y-A.y, B.x-A.x) if B.distance(A) > .1 else a; x, y = A.x-math.sin(a)*v*R, A.y+math.cos(a)*v*R; u = uit+plat*math.sqrt(1-v*v)*R
            bloemblad(g, x, y, min(l, L.length-t+2), b, math.degrees(a)+90+v*16, b*.36, u-b*.16, .8, WIT)
            if bessen and j % 2 == 0 and i % 2 == 0: bol(g, x-math.sin(a)*v*R*.35, y+math.cos(a)*v*R*.35, 1.7, 1.7, hoog=2, uit=u, mat=WIT)


def vormen_(m, x0, y0, fijn=.25, klein=.5, glad_=1.2):
    """De omtrekken van een masker op de fijne kaart, in maten van de plaat."""
    f = nd.gaussian_filter(np.pad(m.astype(np.float32), 3), glad_); R = [Polygon([(x0+(x-2.5)*fijn, y0+(y-2.5)*fijn) for y, x in c]).buffer(0) for c in find_contours(f, .5) if len(c) > 5]; q = Polygon()
    for r in sorted((r for r in R if r.area > klein), key=lambda r: -r.area): q = q.symmetric_difference(r)
    return q.simplify(.07)


def schilder(g, naam, vak, U=0., lijn_=LOOD, vlakken_=(), binnen=None, dik=.5, blad_=None, niveau=.5, **k):
    """Schilderwerk: de getekende lijnen als een dun laagje verf, en eventueel vakken (kleur, nummers) in een eigen kleur."""
    if lijn_ is not None:
        q = unary_union(lijnwerk(blad_ or B_60, naam, vak, niveau, k.get('klein', .5), 0., .05, k.get('sluit', .35))); q = q if binnen is None else q.intersection(binnen); g.vlak(q, U+dik, 1-U, lijn_, klein=.3)
    for mat, nr in vlakken_:
        D, W = gipskaart(blad_ or B_60, naam, vak, niveau=niveau, **k); q = vormen_(np.isin(W, list(nr)), vak[0], vak[1]).buffer(.35); q = q if binnen is None else q.intersection(binnen); g.vlak(q, U+dik*.55, 1-U, mat, klein=.4)


# ---- Lijsten ----
def grootste(q): return rond(max(delen(q.buffer(0)), key=lambda d: d.area))


def snijvlak(g, X, z, ka):
    """Het schuine vlak waarmee een lijst is afgesneden, als dun donker laagje."""
    g.zet(SNIJ, 2, round(z, 2), round(z+.5, 2), X, ka, ka, 1)


def perk(g, tekst, y1, dik=6.):
    """Een profiel van een perklijst: `tekst` is de onderkant van de doorsnede van links naar rechts. De lijst loopt tot y1 door en is bovenaan schuin afgesneden,
    zodat de doorsnede recht van voren precies zo te zien is als Gugel hem tekent."""
    p = pad(tekst) if isinstance(tekst, str) else tekst; yc = p[0][1]; OVER.setdefault(B_60, []).append(p); X = grootste(Polygon([(x, yc-y) for x, y in p]+[(p[-1][0], dik), (p[0][0], dik)])); g.zet(WIT, 2, round(g.H-y1, 1), round(g.H-yc, 1), X, 0, 1, 1); snijvlak(g, X, g.H-yc, 1); return p


def spie(tekst, c):
    """Een profiel dat om de as c gelijk is: alleen de linkerhelft staat in `tekst`."""
    p = pad(tekst); return p+[(2*c-x, y) for x, y in p[::-1]]


def langs_60(g, weg, P, uit=0., mat=WIT, dicht=0, zak=4):
    """Een lijst langs een pad; P = [(afstand links van het pad, uitsprong), ...] of tekst zoals `pad`."""
    P = pad(P) if isinstance(P, str) else P; g.lijst(weg, [(float(a), float(b)) for a, b in P], uit, dicht, mat, zak)


def boogband(g, cx, cy, P, a0=180., a1=0., mat=WIT, uit=0., zak=4, stap=3, eind=0):
    """Een stuk van een ronde lijst om (cx, cy); P = [(straal, uitsprong), ...] van binnen naar buiten, a0 naar a1 met de klok mee; `eind` 2 snijdt de uiteinden te lood af, 3 waterpas."""
    P = pad(P) if isinstance(P, str) else P; r = P[-1][0]; langs_60(g, cirkelboog(cx, cy, r, a0, a1, None, stap), [(a-r, b) for a, b in P], uit, mat, eind, zak)


def halfrond(g, cx, cy, P, kant):
    """De helft van een ronde rozet uit leden: P = [(straal, uitsprong), ...] van binnen naar buiten; `kant` is links, rechts, boven of onder. Het hart is draaiwerk, de ringen eromheen zijn lijsten langs een halve cirkel."""
    P = [(float(a), float(b)) for a, b in (pad(P) if isinstance(P, str) else P)]; k = max(i for i, (r, _) in enumerate(P) if r <= 46); q = [(P[k][0], 4), *[(r, -u) for r, u in P[k::-1]], (0, -P[0][1]), (0, 4)]
    c, s = {'rechts': (1, 0), 'links': (-1, 0), 'boven': (0, 1), 'onder': (0, -1)}[kant]; g.b.d.append({'g': [[WIT, 7, 0, 0, [round(w, 1) for p in q for w in p], 0, 0, 2]], 'm': [c, 0, -s, round(cx, 2), 0, 1, 0, 0, s, 0, c, round(g.H-cy, 2)]}); P = P[k:]
    while len(P) > 1:
        n = max(i for i, (r, _) in enumerate(P) if i == 1 or r <= max(P[0][0], 1)*2.3); boogband(g, cx, cy, P[:n+1], *{'rechts': (90, -90), 'links': (270, 90), 'boven': (180, 0), 'onder': (0, -180)}[kant], eind=2 if kant in ('links', 'rechts') else 3); P = P[n:]


def onderstuk(g, P, y):
    """Het schuin afgesneden einde onder aan een staande lijst: P = [(x, uitsprong), ...] boven het vlak; het snijvlak volgt de doorsnede die Gugel eronder tekent."""
    X = grootste(Polygon([*[(x, -max(u, 0)) for x, u in P], (P[-1][0], 0), (P[0][0], 0)])); g.zet(SNIJ, 2, round(g.H-y, 1), round(g.H-y+.05, 2), X, 1, 0, 1)


def ring_(cx, cy, r0, r1, a0=0., a1=360.):
    """Een ring of een deel ervan als vlak; hoeken in graden, 0 rechts en 90 boven."""
    q = cirkel(cx, cy, r1).difference(cirkel(cx, cy, r0)) if r0 > 0 else cirkel(cx, cy, r1)
    return q if a1-a0 >= 360 else q.intersection(Polygon([(cx, cy), *cirkelboog(cx, cy, r1*1.5, a0, a1)]))


def drager_(P, y0, y1, f=lambda y: y, n=40):
    """De welving onder een ornament: P = [(maat, uitsprong), ...]; f maakt van de y in het veld de maat in het profiel."""
    Q = sorted(P); return [(float(np.interp(f(y0+(y1-y0)*i/n), [a for a, _ in Q], [b for _, b in Q])), y0+(y1-y0)*i/n) for i in range(n+1)]


def om_as(g, cx, cy, hoeken, doe, spiegel_=0):
    """Hetzelfde stuk onder verschillende hoeken om (cx, cy), met de klok mee; `spiegel_` keert het eerst om de staande as."""
    w = Bouw(); w.X = 9e3; doe(Gevel(w, g.H)); z = g.H-cy; s = -1 if spiegel_ else 1
    for h in hoeken:
        t = math.radians(h); c, n = math.cos(t), math.sin(t); m = [s*c, 0, n, cx-s*c*cx-n*z, 0, 1, 0, 0, -s*n, 0, c, z+s*n*cx-c*z]
        for e in w.d: g.b.d.append({'g': [los_kopie(e)], 'm': [round(v, 5) for v in m]})


def kaats(g, van, cx=None, cy=None):
    """Zet alles vanaf onderdeel `van` ook gespiegeld om een staande (cx) of liggende (cy) as."""
    m = [-1, 0, 0, round(2*cx, 1), 0, 1, 0, 0, 0, 0, 1, 0] if cx is not None else [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, -1, round(2*(g.H-cy), 1)]
    for u in json.loads(json.dumps(g.b.d[van:])): g.b.d.append({'g': [u], 'm': [*m]})


# ---- 1 tot en met 5: plafonds ----
def plafond(g, omtrek, wand=2.4, hoog=16, open_=None):
    """Het stucplafond met de bovenkant van de muren eromheen; langs de lijn `open_` = (x, kant) is het doorgesneden en staat er geen muur."""
    q = g.vorm(omtrek); g.vlak(q, 0, 7, WIT); m = q.buffer(wand, join_style=2).difference(q)
    if open_: x, k = open_; m = m.intersection(box(x, 0, 9e3, 9e3) if k > 0 else box(0, 0, x, 9e3))
    g.vlak(m, hoog, 7, N)


def tint(g, v, d, x=0, y=0, r=0):
    """Een getint veld binnen de perklijst, `d` van de omtrek, zodat de lijst haar beloop laat zien; de rozet op (x, y) blijft vrij."""
    g.vlak(g.vorm(v).buffer(-d, join_style=2).difference(Point(x, y).buffer(r, quad_segs=24)), .3, 2, BL)


def fig_1(g):
    plafond(g, [(69, 107), (363, 107), (363, 341), (69, 341), (69, 253), (87, 253), (87, 195), (69, 195)])
    rand_(g, (88.5, 127, 341.5, 321), 'r2.6+1.6 h3.2+1.6 r1+.4 t4.4+1.6 r1-.6 k2.4-2.2', 0, 1, WIT); tint(g, (88.5, 127, 341.5, 321), 15, 217, 225, 28)
    g.knop(217, 225, 29.4, 'r4.6+1.6 r2+.7 t4.6+2 r1.2-.8 h3.6-1 r4.6+0 t1.4+.8 r3-.4 k4+2.4', 0, WIT)


def fig_2(g):
    plafond(g, (368.5, 109, 517.5, 258)); P = [(395.5, 120), (493.2, 120), (493.2, 135), (507, 135), (507, 232.5), (493.2, 232.5), (493.2, 247.8), (395.5, 247.8), (395.5, 233), (380.7, 233), (380.7, 135), (395.5, 135)]
    rand_(g, P, 'r1.4+1.4 k1.8+1.5 t2.2+1 h1.6-2.2', 0, 1, WIT); tint(g, P, 7.4)
    for x, y in ((387.6, 127.4), (500.5, 127.4), (387.6, 240), (500.5, 240)): g.knop(x, y, 3.2, 'r1+1 k1-.6 r.3 k.9+1.2', 0, WIT)


def fig_3(g):
    plafond(g, (567.5, 108, 715.5, 257)); a, b, c, d = 578.8, 118.4, 705.6, 246; e, f, h = 27, 26.5, 7.6
    P = [(a, b), (a+e, b), (a+e, b+h), (c-e, b+h), (c-e, b), (c, b), (c, b+f), (c-h, b+f), (c-h, d-f), (c, d-f), (c, d), (c-e, d), (c-e, d-h), (a+e, d-h), (a+e, d), (a, d), (a, d-f), (a+h, d-f), (a+h, b+f), (a, b+f)]
    rand_(g, P, 'r1.4+1.4 k1.8+1.5 t2.2+1 h1.6-2.2', 0, 1, WIT); tint(g, P, 7.4, 642, 181.5, 11.6); g.knop(642, 181.5, 12.6, 'r1.6+1.6 t2.4+1.4 r.8-1.2 h2-1 r3+.2 k2.6+1.4', 0, WIT)


def acht(x0, y0, x1, y1, c, open_x=870.5):
    """De linkerhelft van een achthoekige rand als open pad, tegen de klok in: van rechtsonder naar rechtsboven."""
    return [(open_x, y1), (x0+c, y1), (x0, y1-c), (x0, y0+c), (x0+c, y0), (open_x, y0)]


def fig_4(g):
    X = 870.5; q = box(722, 106, X, 341); g.vlak(q, 0, 7, WIT); g.vlak(q.buffer(2.4, join_style=2).difference(q).intersection(box(0, 0, X, 9e3)), 16, 7, N)
    u = lambda x, y0, y1: [(X, y1), (x, y1), (x, y0), (X, y0)]; langs_60(g, u(740.4, 125, 324), '0,0 0,1.2 1.4,1.2 1.4,0')
    langs_60(g, u(751, 135.6, 314.6), '0,0 0,1.4 ^.5:2.2,3 3,3 T-.8:5.4,2.4 5.4,0'); g.vlak(box(751, 135.6, X, 314.6).difference(box(757, 141, X, 308)), .8, 5, WIT)
    for x, y in [(754, y) for y in (138.3, 167.2, 196, 225, 254, 282.4, 311.6)]+[(x, y) for x in (783.6, 813.4, 842.8) for y in (138.3, 311.6)]: g.knop(x, y, 3.3, 'k1+1.2 r.4 h.8-.7 r.2 k.8+1.2', .8, WIT)
    langs_60(g, u(760.6, 144.4, 305), '0,0 0,1.6 1.2,1.6 T-1.2:3.6,2.4 3.6,0')
    A = acht(767.6, 152.4, 0, 297.2, 26); langs_60(g, A, '0,0 0,3 1.4,3 1.4,1.8 7,1.8 7,3.6 8.2,3.6 8.2,0'); B = LineString(acht(762.9, 148, 0, 301.6, 27.6)); n = 62
    for i in range(n+1): p = B.interpolate(i/n, normalized=True); bol(g, p.x, p.y, 2, 2, hoog=2, uit=1.7, mat=WIT)
    langs_60(g, acht(779.4, 164.6, 0, 285, 21), '0,0 0,1.4 T-.8:2.2,1.4 2.2,.6 9.4,.6 9.4,1.6 11,1.6 11,0'); C = LineString(acht(773.4, 158.7, 0, 291, 23.4)); n = 74
    for i in range(n):
        p, r = (C.interpolate((i+d)/n, normalized=True) for d in (.5, .52)); a = math.atan2(r.y-p.y, r.x-p.x); s, c = math.sin(a)*3.4, math.cos(a)*3.4; steel(g, [(p.x-s, p.y+c), (p.x+s, p.y-c)], .85, .85, .5, 1, WIT)
    for y, k in ((144.6, 1), (304.8, -1)):                              # de driehoekige velden, elk met een blad zoals in figuur 37
        g.vlak([(761, y), (785.4, y), (761, y+k*24.4)], .9, 5, WIT)
        for h, l, b in ((135, 14.5, 7), (103, 17, 6.4), (167, 17, 6.4), (92, 11, 4), (178, 11, 4)): bloemblad(g, 762.6, y+k*1.6, l, b, h if k > 0 else 180-h, 1.7, .9, .7, WIT)
        bol(g, 764.6, y+k*3.6, 2, 2, hoog=2.4, uit=.9, mat=WIT)
    tint(g, acht(790.8, 176, X, 273.6, 14.3), 0, X, 224.2, 18.6); g.zet(WIT, 7, 870.5, round(g.H-224.2, 1), KNOP_5, 0, 0, -1)


KNOP_5 = [19.6, 2, 19.6, -1.4, 18.4, -2.6, 16.6, -2.4, 16, -1.2, 14.6, -1, 14.4, -2.2, 13.4, -3, 12, -2.4, 11.4, -.8, 6, -.8, 5, -2.2, 2.6, -3.4, 0, -3.8, 0, 2]


def fig_5(g):
    X = 870.5; q = Polygon([(X, 106), (1022, 106), (1022, 190), (1000, 190), (1000, 256), (1022, 256), (1022, 341), (X, 341)]); g.vlak(q, 0, 7, WIT); g.vlak(q.buffer(2.4, join_style=2).difference(q).intersection(box(X, 0, 9e3, 9e3)), 16, 7, N)
    for v in ([(X, 126), (1001, 126), (1001, 179.6), (1009.6, 179.6), (1009.6, 117), (X, 117)], [(X, 330), (1006.6, 330), (1006.6, 267), (998, 267), (998, 321), (X, 321)]): langs_60(g, v, '0,0 0,1.8 T-1.2:2.4,1.8 2.4,.7 2.8,.7 2.8,0'); g.vlak(Polygon(v), .7, 5, WIT)
    langs_60(g, [(X, 144), (981.6, 144), (981.6, 302.4), (X, 302.4)], '0,0 0,1 1,1 T-1.6:4.6,1.4 4.6,.9 ^.4:6.2,1.8 6.2,0')
    b = lambda cx, cy, r, a, e: cirkelboog(cx, cy, r, a, e, None, 6)
    C = [(932.5, 160.4), (932.5, 169), *b(932.5, 194.6, 25.6, 88, 2), (958.1, 194.6), (967, 194.6), (967, 251.8), (958.1, 251.8), *b(931, 251.8, 27.1, -2, -88), (931, 278.9), (931, 286.4)]; tint(g, Polygon([(X-40, 160.4), *C, (X-40, 286.4)]).buffer(-7.8, join_style=2).intersection(box(X, 0, 9e3, 9e3)), 0, X, 224.2, 18.6)
    langs_60(g, [(X, 160.4), *C, (X, 286.4)], '0,0 0,1.2 T-1:2.4,1.4 2.4,.8 4.2,.8 ^.5:5.4,2 7.4,2.6 7.4,0')
    for y, k in ((152.2, 1), (293.4, -1)): p = [(946, y), (974, y), (974, y+k*28)]; g.vlak(Polygon([p[0], p[1], p[2], *[(960+1.6*math.sin(math.pi*i/8)+14*(1-i/4), y+k*(14-1.6*math.sin(math.pi*i/8)+14*(1-i/4))) for i in range(1, 8)]]), 1.1, 5, WIT)
    g.zet(WIT, 7, X, round(g.H-224.2, 1), KNOP_5, 0, 0, 2)


# ---- 6 tot en met 32: profielen ----
def fig_6(g): perk(g, '373,307 387,307 387,311 H393.5,319 396,319 ^-13:418.5,324 421.5,324 ^9:440.5,316 443.5,316 ^-3.6:453.5,316 ^1.4:459,311 459,307 469,307', 360)
def fig_7(g): perk(g, '479,307 490,307 490,313 ^-2.6:499,312 502,312 ^1.2:510,310 H521.5,326 525.5,326 ^-17:558,326 562.5,326 V574,310 ^1.2:583,312 586.5,312 ^-2.6:595.5,313 595.5,307 605,307', 360)
def fig_8(g): perk(g, '609,307 618,307 618,318 627.5,318 627.5,313 ^3.4:636,313 640,313 640,307 678,307 678,313 682,313 ^3.4:690.5,313 690.5,318 700,318 700,307 708,307', 360)
def fig_9(g): perk(g, '53,377.5 70,377.5 70,390 76.5,390 76.5,397 107,397 107,395 V111,389.5 111,391 ^-6.8:125.5,390 ^-1:122,384.5 ^1.4:126.5,380.5 126.5,377.5 144,377.5', 430)
def fig_10(g): perk(g, '151,377.5 181,377.5 181,383.5 H190,393 210.5,393 210.5,387.5 215,387.5 215,391.5 ^-2.4:227,391.5 232,386 ^2:241,380.5 ^.8:243.5,385.5 248.5,385.5 248.5,377.5 261,377.5', 441)
def fig_11(g): perk(g, '278,378 293.5,378 293.5,395.5 H303,405.5 318,405.5 318,397 322.5,397 322.5,401 ^-2.6:334,400.5 ^1.8:347,389 351,389 351,384.5 353.5,384.5 353.5,387 ^-2.6:363,383 363,378 369,378', 430)
def fig_12(g): perk(g, '58,448.5 70,448.5 70,442.5 76,442.5 76,466 H83,473 101,473 101,464.5 105.5,464.5 105.5,467 ^-1.8:119,470.5 ^1.2:138,459.5 138,454 141,454 141,456 ^-4:151,456 151,448.5 163,448.5', 508)
def fig_13(g): perk(g, '171,448.5 181,448.5 181,455.5 189,455.5 ^-13:224,468 225,464 230,464 230,462 V240,454.5 244.5,454.5 244.5,448.5 252,448.5', 508)
def fig_14(g): perk(g, '258,448.5 269,448.5 269,458.5 274.5,458.5 274.5,460 ^-12:296.5,467 303,467 303,466 V329,449 H338.5,458.5 342,458.5 ^-4.5:353,460 ^1.2:361.5,454 362,448.5 370,448.5', 508)
def fig_21(g): perk(g, '374,449.5 387.5,449.5 387.5,454 H404.5,467 408,468 ^-2.5:416,467 V431.5,454 431.5,449.5 450.5,449.5 450.5,460.5 ^-3.4:475.5,452.5 479,451 479,455 ^-2.2:487.5,454 488,449.5 511.5,449.5 511.5,453 537,453', 508)
def fig_22(g): perk(g, '555,449 566.5,449 566.5,454 H575,460 578,461 578,463 ^-3:587,460 587,458 589.5,458 V595.5,452 595.5,449 652.5,449 652.5,457 656,460.5 ^1:667,465 668,471 671.5,471 671.5,474 ^-4.6:687.5,468 687.5,460 691,460 691,458 V698.5,453.5 698.5,449 707,449', 508)
def fig_15(g): perk(g, '55,519.5 71,519.5 71,540.5 89,540.5 89,535 95.5,535 95.5,532 V111,521 H118.5,528 122.5,528 122.5,530 ^-2.8:134,535.5 ^-.8:166,525.5 171,528 ^-2.2:179.5,524 179.5,519.5 187,519.5', 580)
def fig_16(g): perk(g, '196,519.5 204,519.5 H213,528 226.5,528 226.5,542.5 243,542.5 243,541 V252,536.5 253,531.5 260,531.5 260,533 ^-15.6:294.5,533 300.5,531.5 300.5,530 V312,524.5 312,519.5 343.5,519.5 343.5,524.5 H353,533 353,534.5 363,534.5 363,519.5 386,519.5', 580)
def fig_23(g): perk(g, spie('421,519 454.5,519 454.5,523.5 ^1:463,529.5 ^-1.2:470.5,531 470.5,528.5 472.5,528.5 472.5,532.5 491.5,532.5 491.5,540 498.5,540 498.5,538 ^1.8:511,535.5 518,543 ^-2.2:531.5,546.5 531.5,544 535,544 535,552 V540.5,558.5', 540.5), 584)
def fig_24(g): perk(g, '377,590.5 385,590.5 385,596 H396,605.5 401.5,605.5 ^-10.4:434,618 434,617 440,617 V464,603.5 ^1.2:482,609 486,605.5 ^-2.4:497,606 ^1:508,599.5 510,600 V515,597 540.5,597 540.5,590.5 590,590.5', 650)
def fig_25(g): perk(g, '590,590.5 642.5,590.5 642.5,599 649.5,599 649.5,597 ^4:666,606.5 670.5,607.5 670.5,611 ^-3.2:683,613.5 ^1.4:697.5,605.5 697.5,600.5 702,600.5 702,603 ^-2.4:711.5,602 713,590.5 721,590.5', 650)
def fig_27(g): perk(g, spie('851,376.5 870.5,376.5 870.5,385 877,385 877,389 ^-6.4:897,396 897,393 903,393 903,401 920,401 920,394.5', 943.2), 430)
def fig_30(g): perk(g, spie('693,518.5 719,518.5 719,513 727,513 727,518.5 H734.5,526 740.5,526 740.5,531 S767.5,555 767.5,558.5', 774.8), 582, 9)
def fig_31(g): perk(g, spie('882,518.5 906,518.5 906,525 ^1:914,532 ^-.8:921.5,532 936,532.5 936,538.5 H947,547 V957,555.5', 957), 582)
def fig_32(g): perk(g, '754,590 758.5,590 758.5,595 H765,597.5 780,597.5 780,599 ^-15.4:821,617 827,616.5 V842,603.5 842.5,597.5 917.5,597.5 917.5,590 972,590 H981,597.5 987.5,597.5 987.5,600 ^-6.6:1004,600 1004,597.5 1012.5,597.5 1012.5,590 1021,590', 650)


def gegoten(g, tekst, yc, y1):
    """De aparte gegoten lijst in de doorsnede: de gearceerde omtrek loopt door langs de getrokken lijst, met een licht snijvlak."""
    p = pad(tekst); X = grootste(Polygon([(x, yc-y) for x, y in p])); g.zet(WIT, 2, round(g.H-y1, 1), round(g.H-yc, 1), X, 0, 1, 1); g.zet(BETON, 2, round(g.H-yc, 2), round(g.H-yc+.5, 2), X, 1, 1, 1)


def fig_26(g):
    perk(g, spie('709,377.5 721,377.5 721,382 H733.5,392 V740,400.5 ^-.8:745,398 745,395 748.6,395 ^-4:757,395', 776.5), 430)


def fig_17(g):
    yc = 589.5; perk(g, '57,589.5 70.5,589.5 70.5,594.5 H80,602 80,603.5 84,603.5 84,605 ^-9.6:104,621 109.5,620.5 109.5,619 V139,608 139,603.5 142,603.5 142,605 ^-3.6:151.5,603 151.5,597 153.5,597 V164,590 193,589.5 H199.5,596 199.5,598.5 208.5,598.5 208.5,589.5 219,589.5', 650, 9)
    gegoten(g, '110,619 V139,608 139,609.5 134,611 132.6,613.6 127.6,614 125,618 120,616.6 116.6,620 110,620.6', yc, 650)
    for i in range(4):                                                   # het blad op de gegoten strook: een rij omkrullende lobben
        y = 616+i*6.4
        for x, u, w in ((114, 30.4, 4), (121, 27.4, 5), (129, 24.4, 5), (136, 20.6, 4)): bloemblad(g, x, y+(31-u)*-.6, 14, w*1.7, 180, 2, u-.8, .7, WIT)


def fig_18(g):
    yc = 589.5; perk(g, '226,589.5 237.5,589.5 237.5,597.5 247.5,597.5 247.5,620.5 262.5,620.5 262.5,616 V300,602.5 322,602.5 322,603.5 ^-3.2:328.5,603.5 328.5,600 351.5,600 351.5,602 ^-3.5:363,602 363,589.5 372,589.5', 650, 9)
    gegoten(g, '273,608 280,604.6 291,602.8 315,602.4 ^4.6:299,619.6 ^2:283,620 ^2.4:273,612', yc, 650)
    lauwer(g, [(294.4, 621), (294.4, 647.6)], 18.6, 13, 6.6, 12, 14, 1, 0, 0)


def fig_28(g):
    yc = 448.5; perk(g, '711,448.5 720,448.5 ^-.8:725,455 727,454.6 H740.5,466 747.6,466 747.6,461 779.4,461 779.4,466 786.5,466 V800,454.6 802,455 ^-.8:807,448.5 822,448.5', 506)
    gegoten(g, '748,461 779,461 780.6,465 ^13:746.4,465', yc, 506); lauwer(g, [(763.5, 478.6), (763.5, 503.6)], 17.5, 11.3, 6.2, 11, 13, 1, 0, 0)
    perk(g, '823,448.5 833.5,448.5 833.5,454 H844,464 ^1:850.5,461 ^1:857,464 V867.5,454 867.5,448.5 880,448.5', 506); [bol(g, 850.5, y, 5.4, 5.2, hoog=5.4, uit=13.5, mat=WIT) for y in (471, 481.6, 492.2, 501.4)]


def fig_29(g):
    yc = 447.5; perk(g, '882,447.5 901,447.5 901,452 ^-1:913,464.5 ^-1.6:921.5,465 921.5,461.5 926,461.5 926,468 936,468 938,462.5 977,462.5 979,468 987.5,468 987.5,461.5 991.5,461.5 991.5,465 ^-2.5:1001,464 V1014,453.5 1014,447.5 1030,447.5', 506)
    gegoten(g, '939,462.5 976,462.5 981.6,466 ^13.4:933.4,466', yc, 506); lauwer(g, [(957.5, 480), (957.5, 503.6)], 27.6, 3.6, 5.9, 15, 13, 1, 0, 0)


# ---- 19 en 20: rozetten in doorsnede ----
def schijfdeel(g, tekst, kant, yc=379., top=372.):
    """Een taartpunt van een rozet onder een zoldering; het snijvlak door de as staat naar voren. `tekst` is de onderkant van de doorsnede."""
    X = 542.; p = pad(tekst); OVER.setdefault(B_60, []).append(p); q = Polygon([(abs(x-X)-.6, g.H-y) for x, y in p]+[(abs(p[-1][0]-X)-.6, g.H-top), (abs(p[0][0]-X)-.6, g.H-top)]).buffer(0); q = max(delen(q.intersection(box(0, 0, 9e3, 9e3))), key=lambda d: d.area); q = q if q.exterior.is_ccw else Polygon(q.exterior.coords[::-1])
    w = [(X+.6*math.cos(t), .6*math.sin(t)) for t in ([math.pi-math.pi/20*i/8 for i in range(9)] if kant < 0 else [math.pi/20*(1-i/8) for i in range(9)])]; Q = rond(q); g.zet(WIT, 5, [round(v, 3) for c in w for v in c], 0, Q)
    g.zet(SNIJ, 0, -.5, 0, rond(Polygon([(X+kant*(a+.6), z) for a, z in q.exterior.coords])))


def fig_19(g): schijfdeel(g, '368,379 368,395 384,395.5 ^1.4:398,379 432,379 ^-1.5:438,387.5 ^-2:461,387.5 462,383.5 471,382 472,379 479,379 ^-1:484,389 489,388 ^1:497,390 ^-1.5:508,400.5 514,400 516,404 ^-1:523,406 524,410 ^-1:530,412 529.5,418 ^-1:537,429 ^-1.4:536,436 ^-1.4:542,448', -1)
def fig_20(g): schijfdeel(g, '542,448 ^-1.5:552,440 ^-1:556,432 558,424.5 ^-3.4:568,415 560,414 560,408 564,406.5 578,406 ^-3:584,396 594,394 601,388 604,385 606,386 ^-3.4:616,385 617,379.5 633,379 ^2.4:643,390.5 648,391 648,396.5 654,397 ^-12.4:676,397 681.5,396.5 681.5,379 697,379', 1)


# ---- 33 tot en met 43: versierde lijsten ----
P_33 = '0,0 0,13 9,13 9,18 S28,26 34,26 34,33 43,33 43,39 T-14.6:72,39 72,33 80,33 80,26 89,26 S121,7 130,7 130,0'


def fig_33(g):
    langs_60(g, [(345, 660), (69, 660), (69, 884)], P_33); onderstuk(g, [(69+a, u) for a, u in pad(P_33)], 884); a = lambda x, y: np.minimum(x-69, y-660); q = Polygon([(69, 884), (69, 660), (345, 660), (345, 884)])
    f = lambda x, y: 34+np.sqrt(np.clip(14.6**2-(a(x, y)-57.5)**2, 0, None)); vak = (100, 692, 355, 892); hoek = lambda b, e: Polygon([(69+b, 884), (69+b, 660+b), (344.5, 660+b), (344.5, 660+e), (69+e, 660+e), (69+e, 884)])
    gips(g, '33', vak, 0, (0,), 3.4, 1.1, 2, .6, hoek(43.6, 71.6), bodem=f, dek=1); h = lambda x, y: np.interp(a(x, y), *prof_('89,26 S121,7 130,7'))
    gips(g, '33', vak, 0, (11, 12, 53, 63), 5, 1.4, 3.2, .7, hoek(80.6, 129.6), {5: 5.4, 4: 5.4, 16: 5.4}, bodem=lambda x, y: h(x, y)+.3, dek=1)


def fig_34(g):
    langs_60(g, [(537, 668), (360, 668)], '0,0 0,7 7,7 T-3:31.5,7 31.5,11 38,11 38,9 S61,4 61,3 66.5,3 66.5,0')
    for i in range(8):                                                  # de geldrol: schijven die elkaar overlappen
        w = Bouw(); G = Gevel(w, g.H); G.knop(0, 687.2, 12, 'r1.6+1.4 t1.6+1 r.6-1 r4-.2 k2+1.4', 0, WIT, 1.6); x = 379+i*20.6; t = math.radians(9); z = g.H-687.2
        for e in w.d: g.b.d.append({'g': [e], 'm': [round(v, 4) for v in (math.cos(t), math.sin(t), 0, x, -math.sin(t), math.cos(t), 0, -11.4, 0, 0, 1, 0)]})
        g.vlak((x+9.6, 684, x+11.2, 690.4), 10.8, 0, WIT)
    gips(g, '34', (366, 704, 532, 732), 0, (1, 2, 3, 4), 3.6, 1.2, 2.2, .55, box(367, 706.6, 531, 728.6), bodem=lambda x, y: welf('38,9 S61,4 61,3', y-668)+.2, dek=1)


def fig_35(g):
    langs_60(g, [(800, 656), (540, 656)], '0,0 0,5 4,5 4,2 62,2 62,4 64.6,4 64.6,2 75,2 75,6 79.4,6 79.4,0'); [bol(g, 550+13.4*i, 726, 4.9, 4.9, hoog=4.6, uit=2, mat=WIT) for i in range(19)]
    gips(g, '35', (540, 658, 800, 722), 2, (1, 29, 35, 16, 27, 24, 38, 34, 42, 26, 69, 75), 3.4, 1.1, 2.6, .6, box(540, 660.4, 799.6, 717.6), {4: 5, 2: 5, 3: 5, 13: 5, 25: 5})


def tegel_(g, d, x, y, uit=0., draai=0., kantel=0.):
    """Zet stukken die om (0, 0) zijn gemaakt op (x, y): `draai` graden in het vlak, en eerst `kantel` graden achterover om de liggende as, zodat ze op een schuin lid liggen."""
    t, k = math.radians(draai), math.radians(kantel); c, s, ck, sk = math.cos(t), math.sin(t), math.cos(k), math.sin(k); H = g.H; m = [c, s*sk, s*ck, x-s*ck*H, 0, ck, -sk, sk*H-uit, -s, c*sk, c*ck, H-y-c*ck*H]
    g.b.d += [{'g': [los_kopie(e)], 'm': [round(v, 5) for v in m]} for e in d]


def ei_60(g, x, y, r, l, uit, draai=0, hoog=5., kantel=0.):
    """Een ei in zijn schaal, zoals op een eierlijst; `draai` 0 is de punt naar beneden."""
    w = Bouw(); G = Gevel(w, g.H); bol(G, 0, l*.42, r*.7, l*.36, l*.5, 0, hoog, -.6, 0, WIT); steel(G, [(-r, 0), (-r, l*.5), *[(-r*math.cos(t), l*.5+l*.5*math.sin(t)) for t in (math.pi*i/10 for i in range(1, 10))], (r, l*.5), (r, 0)], r*.17, r*.17, .2, 1.8, WIT); tegel_(g, w.d, x, y, uit, draai, kantel)


P_36 = '0,0 0,3 H7,10 11,12 11,14 16,14 16,5 ^3:27,2.5 38,6 44,13 44,17 50,21 63,25 72,25 72,31 77,32 78,39 ^-1:93,42 S106,14 108,13 108,5 123,5 123,0'


def fig_36(g):
    langs_60(g, [(838, 776), (902, 776), (902, 833)], P_36); onderstuk(g, [(902+a, u) for a, u in pad(P_36)], 833)
    w = Bouw(); steel(Gevel(w, g.H), [(0, 0), (0, 27)], .8, .8, 0, 1.6, WIT); streep = w.d
    for i in range(4):
        x, y = 860.5+i*25.6, 819-i*25.8; ei_60(g, x, 704.6, 9.2, 26, 25, 0, 7, 16)
        for d in (-1.9, 0, 1.9): tegel_(g, streep, x-12.8+d, 704.8, 25, 0, 16)
        if y > 736:
            ei_60(g, 974.8, y, 9.2, 26, 25, 90, 7, 16)
            for d in (-1.9, 0, 1.9): tegel_(g, streep, 974.8, y+12.9+d, 25, 90, 16)
    for h, l, b in ((225, 32, 10), (198, 21, 7), (252, 21, 7), (180, 15, 6), (270, 15, 6)): bloemblad(g, 973.6, 705.4, l, b, h, 4, 20.6, .7, WIT)
    for i in range(9):
        x, y = 845+i*7.4, 827-i*7.4
        if x < 905: ei_60(g, x, 764, 3.3, 6.6, 11.6, 0, 1.8)
        if y > 772: ei_60(g, 914, y, 3.3, 6.6, 11.6, 90, 1.8)


def fig_37(g):
    g.vlak((243, 827, 372, 833.4), 4, 1, WIT); f = lambda x, y: 1+5*np.clip(1-((x-308)/62)**2-((y-840)/60)**2, 0, 1)
    gips(g, '37', (240, 828, 375, 905), 0, (1, 2, 3), 5.4, 1.8, 3.6, .55, Polygon([(243, 833), (374, 833), (346, 872), (324, 890), (308, 904.6), (291, 890), (270, 872)]), bodem=f)


def fig_38(g):
    c = (538.5, 947.5); halfrond(g, *c, '.1,10 8,10 9,8 17,8 18,6 26,6 26,9 35,9 36,4 76,4 76,7 81,8 82,5 88.5,5 89.5,8 ^-1.4:104,8 105,5 108,9 115,9 116,6 122,6 123,4 154,4 154,7 159,8 160,10 164,8 166,4 166,0', 'boven')
    vak = (372, 745, 708, 947.5); half = box(300, 700, 800, 947); kop = Polygon([(490, 780), (586, 780), (565, 801), (565, 829), (570, 843.6), (508, 843.6), (512, 829), (512, 801)])
    gips(g, '38', vak, 7, (), 5, 1.6, 2.6, .55, ringvlak(*c, 1, 17).intersection(half)); gips(g, '38', vak, 4, (12, 13, 34, 29, 61, 62, 93, 148, 36), 3.6, 1, 2.2, .6, ringvlak(*c, 36, 75).intersection(half))
    gips(g, '38', vak, 5, (), 2.8, .9, 1.8, .6, ringvlak(*c, 78, 89).intersection(half)); gips(g, '38', vak, 4, (), 3.6, .8, 1.8, .6, ringvlak(*c, 123.4, 153.6).intersection(half).difference(kop).difference(box(372, 919, 446, 948)).difference(box(631, 919, 708, 948)))
    f = np.interp; m = c[0]; K = Klei((484, 750, 593, 846), .6); r = lambda k: np.hypot(k.X-c[0], k.Y-c[1]); p = [(497, 767), (504, 765), (512, 768), (521, 779), (524, 779), (524, 773), (528, 773), (528, 767), (531, 767), (533, 762), (536.6, 758), (m, 752.6)]     # het schild boven op de ring
    q = Polygon(p+[(2*m-x, y) for x, y in p[::-1]]+[(574, 779), (565, 790), (561, 805), (561, 822), (566, 842), (511, 842), (516, 822), (516, 805), (512, 790), (503, 779)]); K.vorm(q, 4, 3, 2.2); K.h = np.where(K.h > 0, K.h+f(r(K), [162, 176], [9, 4]), 0); K.klaar(g, 0, WIT, .3, None, 1, 40)
    van = len(g.b.d); steel(g, vloei([(503, 787), (499, 789), (494, 786), (493, 781), (498, 778), (506, 780), (512, 788), (516, 799), (517, 813), (514, 828), (508, 837), (501, 840)]), 2.4, 2, 10, 1.4, WIT); g.vlak((507.6, 799, 519.4, 811), 14, 0, WIT); g.vlak((509.4, 801, 517.6, 809), 15, 0, WIT)
    steel(g, vloei([(m, 779), (529, 792), (524.6, 806), (527, 816), (533, 820), (m, 814)]), 1.3, 1.3, 12.8, 1.4, WIT); steel(g, vloei([(m, 778), (533.4, 769), (535, 765), (m, 768)]), 1.1, 1.1, 9, 1.6, WIT); steel(g, vloei([(530, 813), (529, 809), (532.6, 807.6), (536, 811), (537, 818)]), 1.1, 1.1, 12.8, 1.4, WIT); [bloemblad(g, m-1, 811, l, w, h, 2, 12.6, .8, WIT) for h, l, w in ((-9, 26, 5), (-26, 18, 5), (-48, 12, 4.4))]; kaats(g, van, cx=m)
    g.vlak([(m-11, 829), (m+11, 829), (m+16, 838), (m-16, 838)], 14.4, 0, WIT); steel(g, vloei([(m, 818), (m, 838)]), 1.6, 2.4, 13.6, 1.4, WIT); van = len(g.b.d); K = Klei((214, 872, 438, 948), .7)                         # de omgekrulde uiteinden naast de ring
    K.vorm(Polygon([(218, 946.6), (219, 944), (230, 943), (240, 937), (236, 935), (241, 928), (250, 936), (262, 941), (275, 941), (288, 937), (297, 936), (300, 940), (290, 946.6)]), 3.6, 3, 1.6); K.vorm(Polygon([(308, 924), (322, 913), (340, 909), (355, 914), (358, 924), (351, 935), (330, 935), (318, 931)]), 3, 3, 1.6)
    K.vorm(Polygon([(278, 915), (293, 904), (299, 904), (300, 914), (306, 923), (316, 930), (330, 935), (345, 936), (363, 936), (346, 946.6), (288, 946.6), (298, 940), (297, 936), (288, 933), (281, 924)]), 5.4, 5, 1.8)
    K.vorm(Polygon([(351, 896), (372, 881), (385, 878), (378, 884), (376, 892), (377, 902), (383, 912), (395, 918), (412, 921), (428, 917), (433, 908), (431, 920), (428, 932), (433, 946.6), (344, 946.6), (352, 943), (363, 937), (364, 934), (374, 934), (374, 931), (363, 926), (356, 918), (351, 908)]), 6, 6, 2.2)
    K.h = np.where(K.h > 0, K.h+f(r(K), [160, 178], [8, 1]), 0); K.klaar(g, 0, WIT, .3, None, 1, 40)
    for w, a, b, u in (([(386, 879), (377, 884), (374.6, 894), (377, 905), (384, 914), (395, 919.6), (410, 921.6), (424, 919), (432, 911), (430, 905)], 2, 1.8, 11), ([(299.4, 904), (300.4, 914), (306, 923), (316, 930), (330, 934.6), (352, 935.6)], 1.8, 1.4, 4), ([(241, 928.6), (250, 936.6), (262, 941.4), (275, 941.4), (290, 936)], 1, 1, 3), ([(310, 924.6), (324, 916), (340, 912), (351, 915), (355.4, 924), (349, 932.4), (341.6, 930), (340.6, 925), (344, 923.4)], 2, 1.6, 3.4),
                       ([(328, 934), (331, 926), (338, 921), (345, 921)], 1.4, 1, 3), ([(384, 931), (380.6, 929), (380, 933), (385, 936), (396, 932), (408, 930.6), (415, 935), (412.6, 940.6), (407, 939)], 1.6, 1.4, 12), ([(376, 945), (386, 937)], 1.4, 1.4, 11), ([(390, 938), (398, 943), (410, 945)], 1.4, 1, 12)): steel(g, vloei(w), a, b, u, 1.4, WIT)
    [bol(g, 323.6+4.2*i, 909.4-3.4*math.sin(math.pi*(i+.5)/7.4), 2.5, 3.2, hoog=3, uit=1, mat=WIT) for i in range(7)]; [bol(g, x, 944, 2.4, 2.4, hoog=3, uit=2, mat=WIT) for x in (240, 305)]; g.vlak((398, 909, 409, 921), 15, 0, WIT); g.vlak((400, 911, 407, 919), 16, 0, WIT); kaats(g, van, cx=m)


def fig_39(g):
    c = (538.5, 951.5); halfrond(g, *c, '.1,8 18,8 19,11 23,11 24,8 26,8 30,6 30,4 113.5,4 113.5,8 116,8 118,10 122,10 124,7 ^-1.4:133,7 133,4 155.5,4 155.5,8 158,9 161,9 161,6 ^1.4:167,3 167,0', 'onder')
    vak = (366, 951, 710, 1121); half = box(300, 952, 800, 1200); gips(g, '39', vak, 4, (17, 21, 20, 19, 22, 13, 23, 25), 4, 1.2, 2.2, .6, ringvlak(*c, 30.6, 113).intersection(half)); gips(g, '39', vak, 4, (), 3.6, .8, 1.8, .6, ringvlak(*c, 133.6, 155).intersection(half))


def fig_40(g):
    langs_60(g, [(896, 784), (672, 784)], '0,0 0,6 7.5,6 7.5,2 86.5,2 86.5,6 92.5,6 92.5,0'); gips(g, '40', (675, 788, 898, 874), 2, (1, 10, 45, 39, 42), 3, .9, 2.4, .6, box(675, 791.8, 895.6, 870.2), {2: 5, 3: 5, 4: 5, 5: 5, 6: 5, 7: 3.6, 8: 3.6, 13: 4})


P_41 = '0,0 0,8 1.5,8 1.5,6 20.5,6 20.5,8 22,8 22,12 ^-1.2:28,12 28,11 S59,4 59,3 70,3 70,1.5 77,1.5 77,0'


def fig_41(g):
    langs_60(g, [(971, 1051), (971, 892), (835, 892)], P_41); a = lambda x, y: np.minimum(971-x, y-892); hoek = lambda b, e: Polygon([(971-b, 1050.6), (971-b, 892+b), (835.4, 892+b), (835.4, 892+e), (971-e, 892+e), (971-e, 1050.6)]); vak = (835, 890, 1012, 1055)
    gips(g, '41', vak, 6, (), 3.4, .9, 2, .55, hoek(1.8, 20.2)); gips(g, '41', vak, 0, (5, 31, 1), 4, 1, 2.6, .6, hoek(28.4, 58.8), bodem=lambda x, y: np.interp(a(x, y), *prof_('28,11 S59,4'))+.3, dek=1, kopie=[((3, 59, 29), 0, 67), ((4,), -67, 0)])
    g.vlak((983.6, 890, 1012, 1051), 2, 1, WIT); [g.vlak((x, 890, x+2, 1051), 4, 1, WIT) for x in (983.6, 1010)]; gips(g, '41', vak, 2, (2, 12, 13, 4), 5, 1.4, 4, .6, box(986, 890.6, 1009.8, 1050.6))


def fig_42(g):
    langs_60(g, [(884, 976), (714, 976)], '0,0 0,9 6,9 9,7 9,2 48,2 48,5 51,5 ^-1.2:57,5 57,0'); f = lambda x, y: 2+3*np.sin(np.clip((y-985)/39, 0, 1)*math.pi)
    gips(g, '42', (712, 978, 885, 1025), 0, (), 3, 1, 2.4, .55, box(714.4, 985.4, 883.6, 1023.6), {3: 5, 2: 5, 1: 1, 11: 1.2, 10: 1.6, 9: 1.6, 12: 1.6, 17: 1.6, 19: 1.6}, bodem=f, dek=1)


P_43 = '0,0 0,11 8,11 8,24 16,24 S34,13 38,10.5 ^4:67,10 69,16 77,16 S89,7 90,6 94,6 94,0'


def fig_43(g):
    langs_60(g, [(288, 964.5), (69, 964.5), (69, 1115)], P_43); X = [(69+a, u) for a, u in pad(P_43)]; onderstuk(g, [(50, 4), (69, 4), *X[1:]], 1115); g.vlak(Polygon([(50, 1115), (50, 945.5), (288, 945.5), (288, 964.5), (69, 964.5), (69, 1115)]), 4, 1, WIT)
    a = lambda x, y: np.minimum(x-69, y-964.5); F = [((152+12.05*i-4.2, 1003.6, 152+12.05*i+4.2, 1032.2)) for i in range(-1, 12)]+[((108, 1040+12.05*i-4.2, 136.4, 1040+12.05*i+4.2)) for i in range(7)]
    K = Klei((100, 995, 290, 1116), .6); d = np.full(K.X.shape, 9.)                                                             # de cannelures: holle groeven met ronde einden in de holte
    for v in F:
        r = 4.2; hx, hy = (v[2]-v[0])/2-r, (v[3]-v[1])/2-r; d = np.minimum(d, np.hypot(np.maximum(np.abs(K.X-(v[0]+v[2])/2)-hx, 0), np.maximum(np.abs(K.Y-(v[1]+v[3])/2)-hy, 0))/r)
    k = 2.6*np.clip(d, 0, 1)**2; A = a(K.X, K.Y); K.h = np.where((A > 38.3) & (A < 66.7) & (K.X < 287.6) & (K.Y < 1114.6), welf('38,10.5 ^4:67,10', A)+.3+k, 0); K.klaar(g, 0, WIT, .3, None, 1, 40)
    for i in range(5): ei_60(g, 172+25*i, 1043.6, 8.6, 12, 9.6, 0, 4.4)
    for i in range(2): ei_60(g, 148.6, 1068+25*i, 8.6, 12, 9.6, -90, 4.4)
    for i in range(5): bloemblad(g, 184.5+25*i, 1043.6, 11.4, 5.4, 180, 2.4, 10, 1, WIT)
    for y in (1080.5, 1105.5): bloemblad(g, 148.6, y, 11.4, 5.4, 90, 2.4, 10, 1, WIT)
    for h, l, b in ((135, 16, 7), (158, 11, 4.4), (112, 11, 4.4)): bloemblad(g, 148, 1043.6, l, b, h, 3, 10.4, .7, WIT)


# ---- 44 tot en met 52: rozetten en banden ----
def fig_44(g):
    c = (285.5, 1264); halfrond(g, *c, '.1,13 8,13 11,11 11,8 13,8 13,11 20,11 21,7 31,6 31,4 57.6,4 58,8 64,9 65.5,9 65.5,11 ^-1:73,11 74,8 74,4 140.6,4 140.6,8 ^-1.2:147.2,8 147.2,4 163.6,4 163.6,8 167,9 167,11 ^-1.4:176,10 176,7 184,5 184,3 190,3 190,0', 'links')
    vak = (98, 1075, 287, 1450); half = box(0, 1000, 285, 1500); gips(g, '44', vak, 4, (), 4, 1.2, 2.6, .6, ringvlak(*c, 31.4, 57).intersection(half)); gips(g, '44', vak, 6, (), 3, 1, 1.6, .6, ringvlak(*c, 20, 31).intersection(half))
    gips(g, '44', vak, 4, (25, 45, 49, 54, 59, 55, 15, 87, 2, 4), 4.6, 1.1, 2.6, .6, ringvlak(*c, 74.4, 140).intersection(half)); gips(g, '44', vak, 4, (2, 3), 3.6, .9, 1.8, .6, ringvlak(*c, 147.6, 163.2).intersection(half))


def fig_45(g):
    c = (285.5, 1263.2); halfrond(g, *c, '.1,1.6 30,1.6 48.5,1.6 48.5,4 T-1.4:54.5,4 54.5,2 58.8,2 58.8,4 ^-1:65,4 65,2 74,2 74,3 82,3 82,0', 'rechts'); half = box(286, 1000, 500, 1500); vak = (286, 1075, 470, 1445)
    q = Polygon([c, *cirkelboog(*c, 182, 90, -90)]).intersection(box(0, 1078, 470, 1445)); g.vlak(q, 0, 4, WIT); schilder(g, '45', vak, 0, LOOD, [(N, range(2, 700))], q.difference(cirkel(*c, 82.6)).intersection(half), .5)
    gips(g, '45', vak, 1.6, (), 3, 1, 2.4, .6, ringvlak(*c, 9, 48).intersection(half)); g.zet(WIT, 7, 285.5, round(g.H-c[1], 1), [8, 0, 8, -4, 6, -5.4, 3, -6, 0, -6.4, 0, 0], 0, 0, 2); schilder(g, '45', vak, 2, LOOD, (), ringvlak(*c, 65.6, 73.4).intersection(half), .4)


def fig_46(g):
    c = (789, 1267); q = heel = unary_union([cirkel(731.5, 1127.5, 82.4), cirkel(647.5, 1207.7, 81.6), cirkel(647.5, 1326.6, 81.6), cirkel(731.5, 1406.8, 82.4), cirkel(*c, 110), Polygon([(789, 1127), (731, 1127), (647, 1207), (647, 1326), (731, 1406), (789, 1406)])]); q = heel.intersection(box(560, 1040, 788.6, 1492)); vak = (566, 1040, 791, 1490)
    g.vlak(q, .8, 4, WIT); veld_ = {i: 1.2 for i in (3, 4, 5, 6, 7, 8, 9, 10)}; r = cirkel(*c, 93)
    gips(g, '46', vak, .8, (1, 11, 12), 4.6, .9, 2.6, .65, q.buffer(-.4).difference(r), veld_); halfrond(g, *c, '.1,10 9,10 10,8 16,8 17,6 26.4,6 26.4,8 ^-1:36.4,8 36.4,4 48,4 48,7 53,7 53,4 60,4 60,8 66,9 69,9 70,2 92.6,2 92.6,0', 'links')
    r = LineString(list(heel.exterior.coords)).intersection(box(0, 0, 788.4, 9e3)); r = max(delen_lijn(r), key=lambda d: d.length); r = list(r.coords); r = r if r[0][1] < r[-1][1] else r[::-1]; langs_60(g, r, '0,0 0,5 7,5 7,4 S20,2.2 20,3.2 21.4,3.2 21.4,0', 0, WIT, 2); lauwer(g, cirkelboog(*c, 81.4, 267, 93), 10.4, 2, 8, 7.4, 12, .8, 0); [bol(g, c[0]-r_*math.cos(h), c[1]-r_*math.sin(h), 2.4, 2.4, hoog=2.6, uit=9.6, mat=WIT) for r_, m in ((2.6, 1), (6.4, 5)) for h in ([0] if m == 1 else [math.radians(-68+34*i) for i in range(5)])]
    half = box(560, 1000, 788.4, 1500); gips(g, '46', vak, 5, (), 3, 1, 1.8, .55, ringvlak(*c, 16.4, 26).intersection(half)); gips(g, '46', vak, 4, (), 4, 1, 2, .55, ringvlak(*c, 36.8, 47.6).intersection(half)); gips(g, '46', vak, 4, (), 4, 1, 2, .55, ringvlak(*c, 53.4, 59.6).intersection(half))


def fig_47(g):
    c = (789.5, 1267.7); g.vlak((789, 1053, 1009, 1487), 0, 4, WIT); langs_60(g, [(789, 1487), (1009, 1487), (1009, 1053), (789, 1053)], '0,0 0,8 ^-1:5,8 5,5 12,5 S23,3 24,3 24,1.6 37,1.6 37,4 S45,1 46,1 46,0')
    halfrond(g, *c, '.1,10 12,10 13,8 18,8 18,6 32,6 32,9 ^-1:46.6,9 47,4 78,4 78,7 80.8,7 80.8,5 88,5 88,7 93,6 93,0', 'rechts'); half = box(790, 1000, 1100, 1500); vak = (788, 1098, 964, 1442)
    gips(g, '47', vak, 5, (), 3, 1, 1.8, .55, ringvlak(*c, 18.4, 31.6).intersection(half)); gips(g, '47', vak, 4, (), 4.4, 1.2, 2.6, .6, ringvlak(*c, 47.4, 77.6).intersection(half))
    [bol(g, c[0]+84.4*math.cos(t), c[1]-84.4*math.sin(t), 2.3, 2.3, hoog=2.6, uit=4.8, mat=WIT) for t in (math.radians(-88+4*i) for i in range(45))]
    n = len(g.b.d); gips(g, '47', vak, 0, (1, 2, 3, 4, 5, 6), 4.4, 1.2, 2.8, .6, box(789.6, 1267.7, 963, 1441).difference(cirkel(*c, 93.6))); kaats(g, n, cy=c[1])
    for k in range(20):                                             # het bandje met blokjes en kralen op de rand
        y = 1101+k*18.9
        if y < 1438: g.vlak((973.6, y-3.4, 983.6, y+3.4), 3.6, 0, WIT); bol(g, 978.6, y+9.4, 4.2, 4.6, hoog=3.4, uit=1.6, mat=WIT)
        x = 799+k*18.9
        if x < 960:
            for y in (1085.4, 1454.6): g.vlak((x-3.4, y-5, x+3.4, y+5), 3.6, 0, WIT); bol(g, x+9.4, y, 4.6, 4.2, hoog=3.4, uit=1.6, mat=WIT)
    for y in (1085.4, 1454.6): g.vlak((973.4, y-5.2, 983.8, y+5.2), 3.6, 0, WIT); [bloemblad(g, 978.6, y, 6, 3.4, h, 1.6, 3.4, .8, WIT) for h in (45, 135, 225, 315)]; bol(g, 978.6, y, 1.6, 1.6, hoog=2, uit=4.2, mat=WIT)


def fig_48(g):
    c = (287.5, 1261.5); boogband(g, *c, '184,0 184,5 187,5 187,3 190,3 190,5 195.6,5 195.6,2 220.4,2 220.4,5 226,5 226,3 229,3 229,5 232,5 232,0', 67, 35); q = ringvlak(*c, 196, 220).intersection(Polygon([c, *cirkelboog(*c, 300, 66.6, 35.4)]))
    gips(g, '48', (352, 1040, 482, 1160), 2, (1, 2), 4, 1, 2.4, .55, q)


def fig_49(g):
    langs_60(g, [(47, 1148), (47, 1290)], '0,0 0,3 3,3 3,.4 42,.4 42,3 45,3 45,1.6 47,1.6 47,3 49,3 49,0')
    gips(g, '49', (46, 1146, 94, 1292), 0, (), 3, 1, 1.8, .55, box(50.4, 1148.4, 89, 1289.6), bodem=lambda x, y: 1+.7*np.sqrt(np.clip(19.6**2-(x-69.7)**2, 0, None)), dek=1)
    for y in (1177, 1244): h = [(51.4+37*i/12, y-7+15*i/12, 1.4+.7*math.sqrt(max(0, 19.6**2-(51.4+37*i/12-69.7)**2))+3) for i in range(13)]; [g.vlak(Polygon([(a[0], a[1]-3.4), (b[0]+.2, b[1]-3.4), (b[0]+.2, b[1]+3.4), (a[0], a[1]+3.4)]), (a[2]+b[2])/2, 0, WIT) for a, b in zip(h, h[1:])]


def fig_50(g):
    c = (287.5, 1261.5); boogband(g, *c, '203,0 203,3 207,3 207,5 212,5 212,2 240,2 240,5 243,5 243,3 252,3 252,0', 232, 192); lauwer(g, cirkelboog(*c, 226, 231.4, 192.6), 12.6, 2, 11, 9, 16)
    [bol(g, c[0]+247.4*math.cos(t), c[1]-247.4*math.sin(t), 3.1, 3.1, hoog=3.4, uit=2.8, mat=WIT) for t in (math.radians(192.8+1.62*i) for i in range(25))]


def fig_51(g):
    langs_60(g, [(50, 1508), (308, 1508)], '0,0 0,4 3,4 3,3 7,3 7,1 43,1 43,3 ^-.8:47,3 47,4 50,4 50,0'); steel(g, [(84, 1482), (264, 1482)], 1.6, 2.4, 1.4, 1.6, WIT)
    for i in range(9):                                                   # de lauriertak: telkens twee bladen, een middenblad en bessen
        x = 262-i*20.6; bloemblad(g, x-2, 1482, 27, 9.4, 270, 3.4, 3, .9, WIT)
        for k in (-1, 1): bloemblad(g, x, 1482+k*2, 29, 10, 270-k*30, 3.4, 1.4, .9, WIT); [bol(g, x-7+4*m, 1482+k*(17-2.4*abs(m)), 2.3, 2.3, hoog=2.8, uit=1, mat=WIT) for m in ((-.6, .6) if i % 2 else (0,))]
    [bloemblad(g, 283, 1481, 21, 13, 60*i, 4.6, 5, .6, WIT) for i in range(6)]; [bloemblad(g, 283, 1481, 13, 8, 30+60*i, 3.6, 8, .6, WIT) for i in range(6)]; bol(g, 283, 1481, 4.6, 4.6, hoog=5, uit=9.4, mat=WIT); g.knop(283, 1481, 15, 'r3+4 r12+1', 1, WIT)


def fig_52(g):
    a = LineString([(311, 1480.4), (371, 1480.4), (531, 1326)]); n = (.6943, .7197)
    d = lambda x, y: np.minimum(np.where(x < 371, np.abs(y-1480.4), np.hypot(x-371, y-1480.4)), np.where((x-371)*.7197-(y-1480.4)*.6943 > 0, np.abs((x-371)*n[0]+(y-1480.4)*n[1]), 9e3))
    weg = list(a.coords); g.lijst(weg[::-1], [(-26, 0), (-26, 3), (-21, 3), (-19, 1), (19, 1), (21, 3), (27, 3), (27, 0)], 0, 0, WIT, 4); g.lijst(weg[::-1], [(27, 0), (27, 2), (34, 2), (34, 0)], 0, 0, WIT, 4)
    gips(g, '52', (310, 1330, 535, 1505), 0, (1, 2), 3.4, 1, 1.8, .55, a.buffer(17.6, cap_style=2, join_style=2).intersection(box(311, 1330, 531, 1505)), bodem=lambda x, y: 1+.5*np.sqrt(np.clip(18**2-d(x, y)**2, 0, None)), dek=1)
    k = LineString([(389.4, 1505.4), (531, 1369.4)]); m = int(k.length/7.4); [bol(g, *k.interpolate((i+.5)/m, normalized=True).coords[0], 3, 3, hoog=3.2, uit=1.8, mat=WIT) for i in range(m)]


# ---- a tot en met e: losse rozetten ----
def fig_a(g):
    c = (334.7, 1018.2); g.knop(*c, 25.4, 'r1+1.6 r.8+.8 t2.4+1 r1-1 r1+0 r12.8+0 r.4+1.6 t1.6+1 r1-1 h2-.6 r1+1.4', 0, WIT)
    def tak(G): steel(G, cirkelboog(c[0], c[1]-11.6, 4.1, 180, -180, None, 20), .9, .9, .5, 2, WIT); bol(G, c[0]+18.6*math.sin(math.pi/8), c[1]-18.6*math.cos(math.pi/8), 1.6, 2.4, hoog=2, uit=2, draai=22.5, mat=WIT)
    om_as(g, *c, [45*i for i in range(8)], tak); [bol(g, c[0]+3.4*math.cos(t), c[1]+3.4*math.sin(t), 1.5, 1.5, hoog=1.6, uit=3.6, mat=WIT) for t in (math.pi/3*i for i in range(6))]


def bloem_60(g, c, r0, r1, n, w0, w1, uit, half=0, kant=1):
    """Een krans van gelepelde bladen: elk een bol blad met een opgewerkte rand."""
    def b(G):
        x, y = c; steel(G, [(x-w0, y-r0), (x-w1, y-r1+w1), *[(x-w1*math.cos(t), y-r1+w1-w1*math.sin(t)) for t in (math.pi*i/8 for i in range(1, 8))], (x+w1, y-r1+w1), (x+w0, y-r0)], .9, .9, uit+.6, 1.6, WIT); bol(G, x, y-r0-(r1-r0)*.55, (w0+w1)/2*.62, (r1-r0)*.32, (r1-r0)*.5, 0, 2, uit, 0, WIT)
    s = 180/n if half else 360/n; om_as(g, *c, [(s*(i+.5) if kant > 0 else -s*(i+.5)) for i in range(n)] if half else [s*i for i in range(n)], b)


def fig_b(g):
    c = (512.7, 1176.2); g.knop(*c, 53.4, 'h2+2.4 r1+1 t3+1.2 r1-1.6 k2-2 r25.6+0 r.6+2 r13+0', 0, WIT); bloem_60(g, c, 23, 43.6, 24, 1.6, 4.4, 1.4); g.knop(*c, 21.6, 'r1+1.6 t2.4+1 r1-1', 1, WIT)
    [bol(g, c[0]+r*math.cos(t+f), c[1]+r*math.sin(t+f), w, w, hoog=w*.9, uit=3.6, mat=WIT) for r, w, k, f in ((14.4, 3.9, 8, .39), (8, 2.6, 8, 0)) for t in (2*math.pi*i/k for i in range(k))]; bol(g, *c, 3.6, 3.6, hoog=4, uit=4.4, mat=WIT)


def zijstuk(g, x, p, kant=1):
    """De doorsnede van een rozet, om de snijlijn x omgeklapt zoals Gugel hem tekent: p = [(uitsprong, y), ...]."""
    q = Polygon([(-u, g.H-y) for u, y in p]+[(0, g.H-p[-1][1]), (0, g.H-p[0][1])]); g.zet(SNIJ, 1, round(x-.1, 1), round(x+.1, 1), grootste(q), *((0, -1) if kant > 0 else (1, 0)), 0)


def spiegelprofiel(c, p): return [(u, c-r) for r, u in p]+[(u, c+r) for r, u in p[::-1]]


def fig_c(g):
    c = (535, 1264); g.knop(*c, 32, 'r1+1 r12+1.6 r4+1 r1+2 t3+1.6 r1-1.4 h5-2 r1+1 k3+3 r1+0', 0, WIT); bloem_60(g, c, 17, 31.6, 12, 4, 6.4, 2.4)
    zijstuk(g, 475, spiegelprofiel(1264, [(33.4, 2), (31, 4), (24, 4), (22.6, 8), (18, 10), (14, 8), (13, 5), (12, 5), (11, 11), (6, 13), (0, 13)]))


def halve(g, x, cy, kant):
    P = [(.1, 14), (6, 13), (7, 9), (16, 9), (17, 11), (24, 9), (26, 5), (48, 3), (50, 5), (53, 4), (53, 0)]; halfrond(g, x, cy, P, 'links' if kant < 0 else 'rechts')
    bloem_60(g, (x, cy), 26, 50, 7, 3.6, 8.4, 3.6, 1, kant); bloem_60(g, (x, cy), 8, 22, 6, 1.6, 4, 9, 1, kant); zijstuk(g, x-kant*.2, spiegelprofiel(cy, P[::-1]), -kant)


def fig_d(g): halve(g, 514.6, 1451, -1)
def fig_e(g): halve(g, 555.4, 1451, 1)


@blad(B_60, 'Perklijsten en rozetten', (-20, 24), 1567, -1)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9, fig_10, fig_11, fig_12, fig_13, fig_14, fig_15, fig_16, fig_17, fig_18, fig_19, fig_20, fig_21, fig_22, fig_23, fig_24, fig_25, fig_26, fig_27, fig_28, fig_29, fig_30, fig_31, fig_32, fig_33, fig_34, fig_35, fig_36, fig_37,
              fig_38, fig_39, fig_40, fig_41, fig_42, fig_43, fig_44, fig_45, fig_46, fig_47, fig_48, fig_49, fig_50, fig_51, fig_52, fig_a, fig_b, fig_c, fig_d, fig_e): f(g)
