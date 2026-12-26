"""Plattegronden: van een vak op de plaat naar een gebouw dat op borsthoogte is doorgezaagd.

Voorbeeld, een hele figuur in een aanroep (alle maten in plaatmillimeters, x naar rechts, y omlaag):

    from plan import *
    def fig_3b(g):
        plan(g, '3b', (143, 430, 480, 742), dun=4.4,                    # naam, vak op de plaat, dunste muur
             trap=[((342, 480, 372, 583), (350, 502))],                 # trap: vak en een punt op de onderste trede; de treden worden gelezen
             stoep=[recht(299, 691, 334, 735, 6, '^')],                 # stoep: vak, aantal treden, klimrichting
             poort=[(294, 479, 334, 491)])                              # een deur die niet vanzelf gevonden is

De muren, ramen, deuren, treden en vloerlijnen komen uit de rechtgezette foto. Wat gelezen is staat daarna in plannen/<blad>.json; een volgende bouw leest
alleen dat bestand en heeft de foto niet nodig. Verandert de opgave, dan wordt de figuur opnieuw gelezen (dan moet GUGEL_KIJK naar de map met foto's wijzen).
Nakijken: `python scripts/gugel3d/plan.py 136L 1,2a,3b 3` legt het gelezene over de foto (muren rood, ramen blauw, deuren groen, treden genummerd,
vloerlijnen paars) en bewaart dat als $GUGEL_KIJK/136-plan.png.

Drie manieren van lezen
    gewoon       grote plattegronden (muren vanaf 4 mm): `dun` iets onder de dunste muur, 3,5 tot 4,5
    fijn=1       kleine plattegronden met zware zwarte muren, waarin ramen en deuren lichte streepjes zijn: dun=2.3
    soepel=1     kleine plattegronden met dunne muren en openingen van bleke of gestippelde lijntjes: dun=2.1, wijd=26
Staan de figuren vrij op de plaat, geef dan ook overal=1: losse muurstukken horen er dan bij. Zonder overal valt weg wat niet aan het huis vastzit.

Lezen
    dun          dunner dan dit is geen muur maar een lijn (mm)
    wis          vakken of veelhoeken waarvan de inkt niet meetelt: buurfiguren, arceringen, letters, meubels, leuningen
    bij, weg     vlakken die bij de muren komen of eraf gaan
    poort        vakken van openingen die gemist zijn; laat ze de muur aan beide kanten raken
    ramen, deuren  hetzelfde, maar dan zeker een raam of zeker een deur
    dicht        punten in openingen die er geen zijn
    vast         punten van losse stukken (kolommen) die moeten blijven
    huis         vakken die samen de vloer van het huis zijn, tot halverwege de buitenmuren: nodig als de omtrek niet vanzelf sluit
    gat          zo ver (mm, aan weerszijden) worden gaten in de omtrek vanzelf gesloten
    wijd         grootste opening die gezocht wordt; lijn: kleinste vakje tussen vloerlijnen (0 = geen vloerlijnen); schuin=0: alles haaks; rond_=0: geen bogen
Bouwen
    h, vloer     hoogte van de muren boven de vloer en hoogte van de vloer
    trap, stoep  trappen binnen (tot bijna de bovenkant) en buiten (tot de vloer): `recht`, `wentel`, `bordes`, een lijst daarvan als een trap uit delen
                 bestaat, of (vak, beginpunt[, eindpunt[, streep]]) om de treden te laten lezen
    top          hoogte van de trappen, een getal of een lijst per trap (bijvoorbeeld 3 voor vier treden in de gang)
    raam, deur   punten in openingen die toch een raam of een deur zijn
    hof          punten in ruimten zonder dak: verlaagde grijze vloer, en de openingen eromheen worden ramen
    vloeren      [(materiaal, [punten])], tegel [(x, y, maat, materiaal)]: andere vloer of een tegelvloer in de kamer om dat punt
    extra        [(vak of veelhoek, z0, z1, materiaal)]; met `leuning(...)` een trapleuning; `ruiten(g, ...)` los voor schuin gelegde tegels
    bed (x0, y0, x1, y1, kant van het kussen l r b o), pot (x, y), fornuis (vak), spil (x, y, r), kruis (vak met een kruis), streep (lijn buiten)
    wand, snede, grond, strepen  materialen van muur, snijvlak, vloer en vloerlijnen
"""
import functools, hashlib
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import ConvexHull
from skimage.measure import find_contours
from gevel import *

MAP_PLAN = Path(__file__).with_name('plannen'); FP = 4                  # beeldpunten per millimeter waarin de foto gelezen wordt


# ---- De foto lezen ----
def inkt(blad_, vak, rand=8):
    """De inkt (0 wit, 1 zwart) in een vak van de plaat, op FP beeldpunten per millimeter, met `rand` eromheen."""
    f = Path(os.environ.get('GUGEL_KIJK', '-'))/f'foto/{blad_}.webp'
    if not f.exists(): raise SystemExit(f'{blad_}: deze plattegrond staat nog niet in {MAP_PLAN.name}/; bouw met GUGEL_KIJK en de foto van de plaat')
    a = 1-np.asarray(Image.open(f).convert('L')).astype(np.float32)/255; r = 80; x0, y0, x1, y1 = (int(round(2*v)) for v in (vak[0]-rand, vak[1]-rand, vak[2]+rand, vak[3]+rand))
    a = np.pad(a, r)[max(0, y0+r):y1+r, max(0, x0+r):x1+r]; return np.clip(nd.zoom(a, FP/2, order=3), 0, 1), (x0/2, y0/2)


def schijf(d, hoek=None):
    """Een schuifmal van d millimeter: een schijf, of met een hoek een vierkant."""
    n = d*FP/2; k = int(n+1); y, x = np.mgrid[-k:k+1, -k:k+1]
    if hoek is None: return x*x+y*y <= n*n
    c, s = math.cos(math.radians(hoek)), math.sin(math.radians(hoek)); return (abs(c*x+s*y) <= n) & (abs(c*y-s*x) <= n)


def open_(m, k): return nd.binary_dilation(nd.binary_erosion(m, k), k)


# ---- Omtrekken strak trekken ----
def lijnpas(P):
    c = P.mean(0); u, s, v = np.linalg.svd(P-c, full_matrices=False); d = v[0]; return c, d, np.abs((P-c)@np.array([-d[1], d[0]])).max()


def boogpas(P):
    A = np.c_[2*P, np.ones(len(P))]; q = np.linalg.lstsq(A, (P**2).sum(1), rcond=None)[0]; r = math.sqrt(max(1e-9, q[2]+q[0]**2+q[1]**2)); return q[:2], r, np.abs(np.hypot(*(P-q[:2]).T)-r).max()


def dp(P, tol):
    """Douglas-Peucker: de plaatsen van de hoekpunten in een open rij punten; `tol` per punt."""
    uit = [0, len(P)-1]; st = [(0, len(P)-1)]
    while st:
        i, j = st.pop()
        if j-i < 2: continue
        d = P[j]-P[i]; L = math.hypot(*d); q = P[i+1:j]-P[i]; e = (np.abs(q[:, 0]*d[1]-q[:, 1]*d[0])/L if L > 1e-6 else np.hypot(*q.T))/tol[i+1:j]; k = int(e.argmax())
        if e[k] > 1: k += i+1; uit.append(k); st += [(i, k), (k, j)]
    return sorted(uit)


class Stuk:
    """Een recht of rond stuk van een omtrek."""
    def __init__(s, P, i, j, tol):
        s.i, s.j = i, j; n = j-i; k = min(n//5, 3); Q = P[np.arange(i+k, j-k+1) % len(P)]; s.P = Q; s.L = float(np.hypot(*(P[j % len(P)]-P[i % len(P)]))); s.c, s.d, s.fout = lijnpas(Q); s.boog = None
        if s.d@(P[j % len(P)]-P[i % len(P)]) < 0: s.d = -s.d


def strak(P, tol=.55, rond_=True, ruw=None):
    """Knip een gesloten rij punten in rechte en ronde stukken; `ruw` zegt welke punten in een schuin of rond stuk liggen (de rest ligt al op het raster)."""
    P = np.asarray(P); n = len(P); T = np.full(n, tol) if ruw is None else np.where(ruw, tol, min(tol, .34)); c = P.mean(0); b = int(np.hypot(*(P-c).T).argmax()); P = np.roll(P, -b, 0); T = np.roll(T, -b); m = int(np.hypot(*(P-P[0]).T).argmax()); K = sorted({*dp(P[:m+1], T[:m+1]), *(m+k for k in dp(np.r_[P[m:], P[:1]], np.r_[T[m:], T[:1]]))}); K = K[:-1]
    S = [Stuk(P, a, e, tol) for a, e in zip(K, K[1:]+[K[0]+n])]
    if not rond_: return P, S
    draai_ = lambda a, e: math.degrees(math.atan2(a.d[0]*e.d[1]-a.d[1]*e.d[0], a.d@e.d))
    i = 0
    while i < len(S) and len(S) > 3:                                    # ronde stukken: een rij even lange stukken die steeds dezelfde kant op draaien
        k = 1; w = 0
        while k < len(S):
            a, e = S[(i+k-1) % len(S)], S[(i+k) % len(S)]; h = draai_(a, e)
            if a.boog or e.boog or not 7 < abs(h) < 52 or h*w < 0 or max(a.L, e.L) > 3.2*min(a.L, e.L)+1: break
            w += h; k += 1
        if k > 1 and i+k <= len(S):
            a, e = S[i], S[i+k-1]; Q = P[np.arange(a.i, e.j+1) % n]; q, r, f = boogpas(Q[2:-2]); g = float(np.hypot(*np.diff(Q, axis=0).T).sum())/r
            if f < tol*1.05 and r > 7*tol and g*r > 14*tol and (k > 2 or g > 1) and r*(1-math.cos(min(math.pi, g/2))) > 1.5*tol:
                s = Stuk(P, a.i, e.j, tol); s.boog = (float(q[0]), float(q[1]), float(r)); s.L = s.L or 1; S[i:i+k] = [s]
        i += 1
    return P, S


def snijpunt(a, b):
    """Snijpunt van twee rechte stukken (c, d), of niets als ze bijna evenwijdig zijn."""
    (p, u), (q, v) = a, b; k = u[0]*v[1]-u[1]*v[0]
    if abs(k) < .2: return None
    t = ((q[0]-p[0])*v[1]-(q[1]-p[1])*v[0])/k; return p+t*u


def op_boog(b, p): d = p-np.array(b[:2]); return np.array(b[:2])+d*b[2]/max(1e-6, math.hypot(*d))


def snij_boog(b, l, p):
    """Snijpunt van een cirkel met een rechte lijn, het dichtst bij p; raakt de lijn net niet, dan het punt van de cirkel dat het dichtst bij de lijn ligt."""
    q, u = l; m = np.array(b[:2]); t = (m-q)@u; v = q+t*u; h = math.hypot(*(v-m))
    if h > b[2]: return op_boog(b, v) if h < b[2]+.8 else None
    w = math.sqrt(b[2]**2-h*h); return min((v+w*u, v-w*u), key=lambda c: math.hypot(*(c-p)))


def tros(w, tol):
    """Voeg waarden (waarde, gewicht) die dichter dan tol bij elkaar liggen samen; geeft per waarde de gezamenlijke waarde."""
    K = []
    for i in sorted(range(len(w)), key=lambda i: -w[i][1]):
        v, g = w[i]; k = min(K, key=lambda k: abs(k[0]-v), default=None)
        if k is None or abs(k[0]-v) > tol: K.append([v, [(v, g)], [i]])
        else: k[1].append((v, g)); k[2].append(i); k[0] = sum(a*b for a, b in k[1])/sum(b for _, b in k[1])
    uit = [0.]*len(w)
    for k in K:
        for i in k[2]: uit[i] = k[0]
    return uit


def richt(S, hoeken, tol=.75):
    """Zet alle rechte stukken op vaste richtingen en op gezamenlijke lijnen, en ronde stukken op gezamenlijke middelpunten."""
    L = [s for s in S if not s.boog]; gr = lambda s: math.degrees(math.atan2(s.d[1], s.d[0])) % 180
    for s in L:
        a = gr(s); s.a = a; ruim = max(2.5, min(12, math.degrees(math.atan2(.5, s.L))))
        for h in hoeken:
            if abs((a-h+90) % 180-90) < ruim: s.a = h; break
    vrij = [s for s in L if s.a not in hoeken]
    for s, a in zip(vrij, tros([(s.a, s.L) for s in vrij], 1.6)): s.a = a
    per = {}
    for s in L: per.setdefault(round(s.a, 3), []).append(s)
    for a, l in per.items():
        u = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]); n = np.array([-u[1], u[0]])
        for s, r in zip(l, tros([(float(s.c@n), s.L) for s in l], tol)): s.c = s.c+(r-s.c@n)*n; s.d = u if s.d@u > 0 else -u
    B = [s for s in S if s.boog]
    for i, s in enumerate(B):
        for t in B[:i]:
            if math.hypot(s.boog[0]-t.boog[0], s.boog[1]-t.boog[1]) < .06*s.boog[2]+1.2:
                m = np.array(t.boog[:2]); s.boog = (*t.boog[:2], float(np.hypot(*(s.P-m).T).mean())); break


def omloop_(P, S):
    """De hoekpunten van de omtrek uit zijn stukken; geeft punten en voor elk punt of het in een ronding ligt."""
    n = len(P); V = []
    for a, e in zip(S, S[1:]+S[:1]):
        p = P[a.j % n]
        if a.boog and e.boog: q = [(op_boog(a.boog, p)+op_boog(e.boog, p))/2]
        elif a.boog or e.boog:
            b, l = (a, e) if a.boog else (e, a); q = snij_boog(b.boog, (l.c, l.d), p); q = [q] if q is not None and math.hypot(*(q-p)) < 4 else [op_boog(b.boog, p)]
        else:
            q = snijpunt((a.c, a.d), (e.c, e.d)); q = [q] if q is not None and math.hypot(*(q-p)) < 4 else [a.c+((p-a.c)@a.d)*a.d, e.c+((p-e.c)@e.d)*e.d]
        V.append(q)
    U = []
    for k, s in enumerate(S):
        p, q = V[k-1][-1], V[k][0]; U.append((*p, 0)); U += [(*w, 0) for w in V[k-1][len(V[k-1]):]]
        if s.boog:
            m = np.array(s.boog[:2]); t = [math.atan2(*(w-m)[::-1]) for w in (p, P[((s.i+s.j)//2) % n], q)]; d = (t[2]-t[0]) % (2*math.pi); d = d if (t[1]-t[0]) % (2*math.pi) < d else d-2*math.pi
            N = max(2, math.ceil(abs(d)*s.boog[2]/2.2), math.ceil(abs(d)/math.radians(9))); U += [(m[0]+s.boog[2]*math.cos(t[0]+d*i/N), m[1]+s.boog[2]*math.sin(t[0]+d*i/N), 1) for i in range(1, N)]
        U.append((*q, 0))
    W = []
    for u in U:
        if not W or math.hypot(u[0]-W[-1][0], u[1]-W[-1][1]) > .05: W.append(u)
    return W


def ontdubbel(W, tol=.06):
    """Laat hoekpunten weg die op een rechte lijn tussen hun buren liggen."""
    def ring(r):
        P = [tuple(c) for c in r.coords[:-1]]; i = 0
        while i < len(P) and len(P) > 3:
            a, b, c = P[i-1], P[i], P[(i+1) % len(P)]; L = math.hypot(c[0]-a[0], c[1]-a[1])
            if L < 1e-6 or abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))/L < tol: P.pop(i); i = max(0, i-1)
            else: i += 1
        return P
    return unary_union([Polygon(ring(d.exterior), [ring(i) for i in d.interiors if Polygon(i).area > .5]).buffer(0) for d in delen(W)])


def omtrekken(m, o, hoeken=(0, 90, 45, 135), klein=5, tol=.55, rond_=True, zone=None):
    """De vlakken van een zwart-witbeeld als strakke veelhoeken; `zone` is waar het beeld schuin of rond is."""
    G = nd.gaussian_filter(np.pad(m, 2).astype(np.float32), 1.1); R = []
    for c in find_contours(G, .5):
        if len(c) < 12 or np.hypot(*(c[0]-c[-1])) > 1: continue
        P = np.c_[(c[:-1, 1]-1.5)/FP+o[0], (c[:-1, 0]-1.5)/FP+o[1]]
        if Polygon(P).area < klein: continue
        z = None if zone is None else zone[np.clip((c[:-1, 0]-2).round().astype(int), 0, m.shape[0]-1), np.clip((c[:-1, 1]-2).round().astype(int), 0, m.shape[1]-1)]
        R.append(strak(P, tol, rond_, z))
    for _ in range(3):
        richt([s for _, S in R for s in S], hoeken, tol); weg = 0
        for P, S in R:                                                  # korte sprongen tussen twee evenwijdige stukken verdwijnen
            i = 0
            while i < len(S) and len(S) > 4:
                a, k, e = S[i-1], S[i], S[(i+1) % len(S)]; evenwijdig = not a.boog and not e.boog and not k.boog and a.d@e.d > .985
                if evenwijdig and k.L < 1.7*tol and abs((e.c-a.c)@np.array([-a.d[1], a.d[0]])) < 1.7*tol:
                    g = a if a.L >= e.L else e; g.i, g.j, g.L = a.i, e.j if e.j > a.i else e.j+len(P), a.L+e.L; j = S.index(a), S.index(k), S.index(e); S[j[0]] = g; [S.pop(q) for q in sorted(j[1:], reverse=True)]; weg = 1
                    if g.j <= g.i: g.j += len(P)
                    i = max(0, i-2)
                elif not evenwijdig and not k.boog and k.L < .9*tol and not a.boog and not e.boog and abs(a.d@e.d) < .9: a.j = k.j; S.pop(i); weg = 1
                else: i += 1
        if not weg: break
    V = [omloop_(P, S) for P, S in R]; Q = [Polygon([v[:2] for v in p]) for p in V if len(p) > 2]; Q = [q if q.is_valid else max(delen(q.buffer(0)), key=lambda d: d.area, default=Polygon()) for q in Q]
    W = Polygon()
    for q in sorted(Q, key=lambda q: -q.area):                          # een omtrek binnen een andere is een gat, daarbinnen weer een vlak
        W = W.symmetric_difference(q)
    return ontdubbel(W.buffer(0)), [s.boog for _, S in R for s in S if s.boog]


def muurbeeld(a, dun, hoeken=(0, 45), grens=.58):
    """Alleen de muren: wat zwart is en overal minstens `dun` millimeter dik; streepjes en letters vallen weg."""
    m = a > grens; w = np.zeros_like(m)
    for h in {h % 90 for h in hoeken}: w |= open_(m, schijf(dun, h))
    L, n = nd.label(w)
    if n: dik = nd.maximum(nd.distance_transform_edt(w), L, range(n+1)); op = nd.sum(w, L, range(n+1))/FP**2; w &= ((np.asarray(dik) > .57*dun*FP) & (np.asarray(op) > 2.4*dun*dun))[L]
    return w


def lijnen_(w, dun, as_):
    """De plaatsen (in beeldpunten) waar in de hele figuur muurkanten liggen, op een as: de pieken in de lengte van de kanten."""
    h = np.abs(np.diff(np.pad(w.astype(np.float32), 1), axis=as_)).sum(1-as_)/FP; g = nd.gaussian_filter1d(h, .3*FP); ruim = max(.7, min(1.5, .45*dun))*FP; V = []; r = int(.5*FP); x = np.arange(len(h))
    piek = nd.gaussian_filter1d(np.eye(1, 4*FP+1, 2*FP)[0], .3*FP).max()
    while g.max() > .75*dun*piek:
        i = int(g.argmax()); s = slice(max(0, i-r), i+r+1); V.append(float((h[s]*x[s]).sum()/max(1e-6, h[s].sum()))); g[max(0, int(i-ruim)):int(i+ruim)+1] = 0
    return sorted(V)


def rooster(w, dun):
    """Zet de rechte muren op een raster van gezamenlijke lijnen; schuine en ronde stukken blijven zoals ze zijn."""
    X, Y = lijnen_(w, dun, 1), lijnen_(w, dun, 0); n, m = w.shape; I = np.pad(w.astype(np.float64).cumsum(0).cumsum(1), ((1, 0), (1, 0))); xs, ys = (np.array(sorted({0, k, *(int(round(v)) for v in V)})) for V, k in ((X, m), (Y, n)))
    C = I[np.ix_(ys[1:], xs[1:])]-I[np.ix_(ys[:-1], xs[1:])]-I[np.ix_(ys[1:], xs[:-1])]+I[np.ix_(ys[:-1], xs[:-1])]; C = C/np.outer(np.diff(ys), np.diff(xs)) > .5
    G = np.repeat(np.repeat(C, np.diff(ys), 0), np.diff(xs), 1); s = nd.gaussian_filter(w.astype(np.float32), .45*FP); gy, gx = np.gradient(s); k = np.hypot(gx, gy); h = np.degrees(np.arctan2(gy, gx)) % 90
    S = (k > .05) & (h > 11) & (h < 79); L, c = nd.label(S, np.ones((3, 3))); zone = np.zeros_like(S)
    for i, q in enumerate(nd.find_objects(L)):
        if math.hypot(*(v.stop-v.start for v in q))/FP > max(4, 2*dun): zone[q] |= L[q] == i+1
    zone = nd.binary_dilation(zone, schijf(1.5*dun)) if zone.any() else zone
    return np.where(zone, w, G), X, Y, zone


# ---- Openingen, buiten en binnen ----
def fijn_(a, o, dun, grens=.5, breed=3.4, kort=5.):
    """Voor kleine plattegronden, waar een raam of deur niet meer is dan een licht streepje in een zwarte muur: vul de muren op en zoek per muur, ook in de schuine, de lichtere stukken. Geeft (muurbeeld, lijnen, zone, vlakken)."""
    m = a > grens; n = int(breed*FP/2)*2+1; m = np.pad(m, n); m = nd.binary_erosion(nd.binary_dilation(m, np.ones((n, n))), np.ones((n, n)))[n:-n, n:-n]; w = muurbeeld(m.astype(np.float32), dun, (0, 45)); w, X, Y, zone = rooster(w, dun); V = []; k = int(11*FP); v = np.ones((1, k)); H, B = w.shape
    for draai_ in (0, 45):
        if draai_:
            D = int(math.hypot(H, B))+4; c = math.sqrt(.5); M = np.array([[c, c], [-c, c]]); c0 = np.array([H/2, B/2])-M@np.array([D/2, D/2]); A, Wd = (nd.affine_transform(q.astype(np.float32), M, c0, (D, D), order=1) for q in (a, w)); Wd = Wd > .5; punt = lambda x, y: tuple((M@np.array([y, x])+c0)[::-1])
        else: A, Wd, punt = a, w, lambda x, y: (x, y)
        lig, sta = nd.binary_opening(Wd, v), nd.binary_opening(Wd, v.T)
        if draai_: lig, sta = (nd.binary_opening(Wd, np.ones((int(dun*FP), k))), nd.binary_opening(Wd, np.ones((k, int(dun*FP)))))
        for as_, W in ((0, lig & ~sta), (1, sta & ~lig)):
            L, c = nd.label(W)
            for i, q in enumerate(nd.find_objects(L), 1):
                s, d = (A[q], L[q] == i) if as_ == 0 else (A[q].T, (L[q] == i).T); r = np.nonzero(d.mean(1) > .55)[0]
                if not len(r) or len(r) > 14*FP or len(r) < 1.6*FP: continue
                r0, r1 = r[0], r[-1]+1; e = max(1, int(.16*(r1-r0))); l, z = nd.label(nd.uniform_filter1d(s[r0+e:r1-e].mean(0), int(1.2*FP)) < .84)
                for u, in nd.find_objects(l):
                    if u.stop-u.start < kort*FP: continue
                    if draai_:                                          # naast een schuine muur ligt lucht; ligt er aan weerszijden muur, dan is het een rechte
                        K = Wd if as_ == 0 else Wd.T; f = (q[1] if as_ == 0 else q[0]).start; e0 = (q[0] if as_ == 0 else q[1]).start; z = slice(f+u.start, f+u.stop); los = [K[max(0, y0):max(0, y1), z] for y0, y1 in ((e0+r0-6, e0+r0-3), (e0+r1+3, e0+r1+6))]
                        if any(not l.size or l.mean() > .3 for l in los): continue
                    f = q[1].start if as_ == 0 else q[0].start; g = q[0].start if as_ == 0 else q[1].start; h = (f+u.start, g+r0-1, f+u.stop, g+r1+1); h = h if as_ == 0 else (h[1], h[0], h[3], h[2]); P = [punt(x, y) for x, y in ((h[0], h[1]), (h[2], h[1]), (h[2], h[3]), (h[0], h[3]))]; V.append(Polygon([(x/FP+o[0], y/FP+o[1]) for x, y in P]))
    return w, X, Y, zone, V


def peil_(a, o, x, y):
    """De inkt op een punt van de plaat."""
    i, j = (y-o[1])*FP, (x-o[0])*FP; return nd.map_coordinates(a, [np.atleast_1d(i), np.atleast_1d(j)], order=1, mode='constant')


def einden(W):
    """De koppen van muren: korte kanten met aan beide zijden een hoek; (p, q, normaal naar buiten)."""
    uit = []
    for d in delen(W):
        for gat, r in enumerate((d.exterior, *d.interiors)):
            P = [np.array(c) for c in r.coords[:-1]]; n = len(P); s = (1 if r.is_ccw else -1)*(-1 if gat else 1)
            for i in range(n):
                p, q = P[i], P[(i+1) % n]; v = q-p; L = math.hypot(*v)
                if not 1.5 < L < 20: continue
                a, b = p-P[i-1], P[(i+2) % n]-q; h = [math.degrees(math.atan2(u[0]*w[1]-u[1]*w[0], u@w))*s for u, w in ((a, v), (v, b))]
                if min(abs(h[0]), abs(h[1])) < 40 or max(h) < 40: continue
                nrm = np.array([v[1], -v[0]])/L*s; m = (p+q)/2+nrm*.3
                if W.contains(Point(*m)): nrm = -nrm
                uit.append((p, q, nrm))
    return uit


def dwarslijnen(a, o, p, q, u, g, n=61, licht=0):
    """De lijnen in een opening die van kop tot kop lopen: [(plaats 0..1 langs de kop, deel van de lengte dat inkt is)]."""
    L = math.hypot(*(q-p)); k = int((L+2.4)*6); T = (np.arange(k)/(k-1)*(L+2.4)-1.2)/L; s = np.linspace(.12, .88, n)*g
    X = p[0]+(q-p)[0]*T[:, None]+u[0]*s[None]; Y = p[1]+(q-p)[1]*T[:, None]+u[1]*s[None]; D = (peil_(a, o, X.ravel(), Y.ravel()).reshape(X.shape) > (.12 if licht else .33)).mean(1); D = nd.gaussian_filter1d(D, 1.); uit = []
    for i in range(1, k-1):
        if D[i] >= D[i-1] and D[i] > D[i+1] and D[i] > (.12 if licht else .25): uit.append((float(T[i]), float(D[i])))
    return uit


def omtrek_(q, gat=4.):
    """De buitenomtrek van het huis, gevuld; naden en gaten tot twee keer `gat` tellen als dicht."""
    return unary_union([Polygon(d.exterior) for d in delen(unary_union([Polygon(d.exterior) for d in delen(q)]).buffer(gat, join_style=2).buffer(-gat, join_style=2))]).union(q)


def openingen(W, a, o, wijd=36, poort=(), tel=lambda v: 0, recht_=0, soepel=0, gat=4., huis=()):
    """Zoek de onderbrekingen in de muren: van een muurkop recht vooruit tot de volgende muur, met de getekende lijnen erin. Geeft [(vlak, deur of raam, lijnen)]."""
    E = einden(W); uit = []; G = [e for d in delen(W) for e in (d.exterior, *d.interiors)]; muur = unary_union(G) if G else None
    for p, q, u in E:
        L = math.hypot(*(q-p)); afst = []
        for t in (.12, .3, .5, .7, .88):
            m = p+(q-p)*t+u*.15; s = LineString([m, m+u*wijd]).intersection(muur); d = [math.hypot(*(np.array(c)-m)) for g in ([s] if s.geom_type == 'Point' else getattr(s, 'geoms', [s])) for c in getattr(g, 'coords', [])]; afst.append(min(d, default=999))
        g = sorted(afst)[2]
        if g > wijd-1 or g < 3 or sum(abs(d-g) < 2.5 for d in afst) < 3: continue
        S = Polygon([p, q, q+u*(g+.15), p+u*(g+.15)])
        if S.intersection(W).area > .25*S.area or recht_ and min(abs(math.degrees(math.atan2(u[1], u[0]))-45*i) for i in range(-4, 5)) > 4: continue
        t = (q-p)/L; vrij = [LineString([c+k*1.3+u*.6, c+k*1.3+u*(g-.6)]) for c, k in ((p, -t), (q, t))]
        if max(l.intersection(W).length/l.length for l in vrij) > .5: continue
        D = dwarslijnen(a, o, p, q, u, g, licht=soepel); rand_l = [max((d for x, d in D if abs(x-e)*L < 1.7), default=0) for e in (0, 1)]
        tegen = soepel and any(u@w[2] < -.97 and abs((w[0]-p)@u-g) < 1.5 and min(max((w[0]-p)@t, (w[1]-p)@t), L)-max(min((w[0]-p)@t, (w[1]-p)@t), 0) > .6*max(L, math.hypot(*(w[1]-w[0]))) for w in E)
        if min(rand_l) < (.1 if soepel else .28) and sum(d > .8 for _, d in D) < 2 and not tegen: continue
        uit.append((S, D, L, g))
    U = []
    for S, D, L, g in sorted(uit, key=lambda v: -v[2]*v[3]):             # van twee koppen uit gevonden, of een getrapte dagkant: samen een opening
        for w in U:
            if S.intersection(w[0]).area > .3*S.area or S.boundary.intersection(w[0].buffer(.45)).length > .7*g+min(L, 2) and g > 5: w[0] = w[0].union(S.buffer(.12, join_style=2)); break
        else: U.append([S.buffer(.12, join_style=2), D, L, g])
    for v in poort:                                                     # opgegeven openingen gaan voor
        q = vlak_(v).difference(W); q = max(delen(q), key=lambda d: d.area, default=Polygon()); r = q.minimum_rotated_rectangle; U = [w for w in U if w[0].intersection(q).area < .3*w[0].area]+[[q, [(.4, 1), (.6, 1)] if tel(v) else [], 5, math.sqrt(q.area)]]
    romp = omtrek_(unary_union([W, *(w[0] for w in U)]).buffer(.05), gat).union(unary_union([vlak_(v) for v in huis]+[Polygon()])); uit = []
    for S, D, L, g in U:
        S = max(delen(S.difference(W).buffer(-.05).buffer(.05, join_style=2)), key=lambda d: d.area, default=None)
        if S is None or S.area < 3: continue
        buiten = S.buffer(.8).difference(romp).area > .35*g or bool(huis) and naast_(S, W, 5).difference(romp).area > .35*g; vast = [x for x, d in D if d > (.5 if soepel else .8)]; streep = [x for x, d in D if .2 < x < .8 and d < .75]
        uit.append([S.simplify(.05), 'raam' if buiten and (soepel or len(vast) >= 2 and len(streep) < 2) else 'deur', buiten])
    return uit


def naast_(q, W, d, deel=.7):
    """De strook aan weerszijden van een opening tot d mm ervoor en erachter, op het midden van de lengte."""
    p, a, L, n, B = richting(q, W); s = L*(1-deel)/2; return unary_union([Polygon([p+a*s+n*u, p+a*(L-s)+n*u, p+a*(L-s)+n*w, p+a*s+n*w]) for u, w in ((-d, 0), (B, B+d))])


def groeven_(W, O, vrij):
    """Een lichte streep die over de lengte tegen een muur ligt is een plint en geen opening: hij gaat bij de muur."""
    P, uit = [], []
    for o in O:
        s = naast_(o[0], W, 1.2); k = delen(s)
        if not vrij(o[0]) and max(d.intersection(W).area/d.area for d in k) > .6: P.append(o[0].buffer(.15, join_style=2))
        else: uit.append(o)
    return (ontdubbel(unary_union([W, *P])) if P else W), uit


def samen_(W, O):
    """Een venster dat in stukjes gevonden is (ruiten naast elkaar, een bredere dagkant erachter) wordt weer een opening."""
    O = [list(v) for v in O]; weer = True
    while weer:
        weer = False
        for i, (q, s, b) in enumerate(O):
            if s != 'raam': continue
            for j, (r, s2, b2) in enumerate(O):
                if i == j or q.distance(r) > 2.6: continue
                h = q.union(r).minimum_rotated_rectangle
                if h.area > 420 or h.intersection(W).area > .3*h.area or h.area > 1.75*(q.area+r.area): continue
                W = unary_union([d for d in delen(W) if d.area > 14 or d.intersection(h).area < .6*d.area]); m = max(delen(h.difference(W).buffer(-.1).buffer(.1, join_style=2)), key=lambda d: d.area); O[i] = [m, 'raam', True]; O.pop(j); weer = True; break
            if weer: break
    return W, [tuple(v) for v in O]


# ---- Dunne lijnen ----
def cellen(a, o, W, klein=9):
    """De vakjes die tussen de getekende lijnen liggen: velden in vloeren, tafels, bordessen, terrassen. Cijfers, letters en streeplijnen tellen niet mee."""
    b = (a > .4) | raster_(W.buffer(.2), a.shape, o); L, n = nd.label(~b); uit = []
    if not n: return uit
    I = range(n+1); op = nd.sum(~b, L, I)/FP**2; dik = nd.maximum(nd.distance_transform_edt(~b), L, I)*2/FP; rand_ = {int(v) for r in (L[0], L[-1], L[:, 0], L[:, -1]) for v in np.unique(r)}
    for i, q in enumerate(nd.find_objects(L), 1):
        if q is None or i in rand_ or op[i] < klein or dik[i] < 1.8: continue
        m = np.pad(nd.binary_fill_holes(L[q] == i), 12); m = nd.binary_erosion(nd.binary_dilation(m, schijf(2.6, 0)), schijf(2.6, 0)); m = open_(m, schijf(min(2., .6*dik[i]), 0)); Q, _ = omtrekken(m, (o[0]+(q[1].start-12)/FP, o[1]+(q[0].start-12)/FP), klein=4, tol=.55); Q = max(delen(Q), key=lambda d: d.area, default=None)
        if Q is not None: uit.append(ontdubbel(Q.buffer(.45, join_style=2, mitre_limit=2)))
    return uit


def raster_(W, vorm, o):
    """Een vlak als zwart-witbeeld op de schaal van de gelezen foto."""
    from PIL import ImageDraw
    im = Image.new('1', (vorm[1], vorm[0])); d = ImageDraw.Draw(im)
    for q in sorted(delen(W), key=lambda q: -q.area):
        d.polygon([((x-o[0])*FP, (y-o[1])*FP) for x, y in q.exterior.coords], fill=1)
        for i in q.interiors: d.polygon([((x-o[0])*FP, (y-o[1])*FP) for x, y in i.coords], fill=0)
    return np.asarray(im)


def treden(a, o, W, vak, begin, eind=None, streep=2., klein=1.5):
    """De treden van een trap op volgorde: de vakjes tussen de getekende lijnen, vanaf het punt `begin` telkens naar het buurvakje."""
    R = vlak_(vak).difference(W.buffer(.1)); r = raster_(R, a.shape, o); b = a > .4; n = max(1, int(streep*FP))
    if streep:
        c = b.copy()
        for h in range(0, 180, 15):
            k = np.zeros((2*n+1, 2*n+1), bool)
            for t in np.linspace(-n/2, n/2, 4*n): k[int(round(n+t*math.sin(math.radians(h)))), int(round(n+t*math.cos(math.radians(h))))] = 1
            c |= nd.binary_closing(np.pad(b, n), k)[n:-n, n:-n]
        b = c
    L, k = nd.label(r & ~b); op = nd.sum(r, L, range(k+1))/FP**2; L[(np.asarray(op) < klein)[L]] = 0
    if not L.any(): raise SystemExit(f'geen treden in {vak}')
    L = np.where(r, L[tuple(nd.distance_transform_edt(L == 0, return_distances=False, return_indices=True))], 0)
    buur = {}
    for u, v in ((L[1:], L[:-1]), (L[:, 1:], L[:, :-1])):
        w = (u != v) & (u > 0) & (v > 0)
        for p, q in zip(u[w], v[w]): buur[p, q] = buur.get((p, q), 0)+1; buur[q, p] = buur.get((q, p), 0)+1
    def bij(p): i, j = int((p[1]-o[1])*FP), int((p[0]-o[0])*FP); y, x = np.nonzero(L); m = ((y-i)**2+(x-j)**2).argmin(); return L[y[m], x[m]]
    nu, stop = bij(begin), bij(eind) if eind else -1; rij = [nu]
    while nu != stop:
        B = [(c, q) for (p, q), c in buur.items() if p == nu and q not in rij and c > .8*FP]
        if not B: break
        nu = max(B)[1]; rij.append(nu)
    M = nd.binary_fill_holes(np.isin(L, rij)); A, _ = omtrekken(nd.binary_dilation(M, schijf(.8)), o, klein=1, tol=.8, rond_=False); A = A.buffer(.05).intersection(R.buffer(.2)); H = []
    P = lambda m: np.c_[np.nonzero(m)[1]/FP+o[0], np.nonzero(m)[0]/FP+o[1]]
    for p, q in zip(rij, rij[1:]):                                      # de scheiding tussen twee treden is een rechte lijn
        m = (L == p) & nd.binary_dilation(L == q, np.ones((3, 3))) | (L == q) & nd.binary_dilation(L == p, np.ones((3, 3))); c, d, _ = lijnpas(P(m))
        for h in (0, 90):
            u = np.array([math.cos(math.radians(h)), math.sin(math.radians(h))])
            if abs(d@u) > .985: d = u
        H.append((c, d))
    uit = []
    for i, l in enumerate(rij):
        c = P(L == l); m = c.mean(0); Q = Polygon(c[ConvexHull(c).vertices]).buffer(1.2, join_style=2).intersection(A)
        for q, d in ([H[i-1]] if i else [])+([H[i]] if i < len(H) else []):
            n = np.array([-d[1], d[0]]); n = n if (m-q)@n > 0 else -n; Q = Q.intersection(Polygon([q-d*400, q+d*400, q+d*400+n*400, q-d*400+n*400]))
        Q = max(delen(Q), key=lambda d: d.area, default=None)
        if Q is not None: uit.append(Q.simplify(.1))
    return uit


def recht(x0, y0, x1, y1, n, kant):
    """Een rechte steek van n even brede treden in een vak; `kant` is waar hij heen klimt: > < ^ v."""
    return ('recht', x0, y0, x1, y1, n, kant)


def wentel(cx, cy, r0, r1, a0, a1, n):
    """Een spiltrap van n treden om (cx, cy), van hoek a0 naar a1 klimmend (graden, 0 is rechts, met de klok mee); de treden lopen tot de muren en niet verder dan r1: een straal of een vak (x0, y0, x1, y1)."""
    return ('wentel', cx, cy, r0, r1, a0, a1, n)


def steek(deel, vrij):
    """De treden van een opgegeven trapdeel, van onder naar boven; `vrij` is de ruimte tussen de muren."""
    if deel[0] == 'recht':
        _, x0, y0, x1, y1, n, k = deel; f = [i/n for i in range(n+1)]; q = [box(x0+(x1-x0)*a, y0, x0+(x1-x0)*b, y1) if k in '<>' else box(x0, y0+(y1-y0)*a, x1, y0+(y1-y0)*b) for a, b in zip(f, f[1:])]; return q if k in '>v' else q[::-1]
    if deel[0] == 'vlak': return [Polygon(deel[1])]
    _, cx, cy, r0, r1, a0, a1, n = deel; m = Point(cx, cy)
    if hasattr(r1, '__len__'): vrij = vrij.intersection(box(*r1)); r1 = 200
    k = max(delen(vrij), key=lambda d: d.intersection(m.buffer(r0+5)).area); uit = []
    for i in range(n): q = boogmuur(cx, cy, r0, r1, *sorted((a0+(a1-a0)*i/n, a0+(a1-a0)*(i+1)/n)), 8).buffer(.02).intersection(k); uit.append(max(delen(q), key=lambda d: d.area, default=Polygon()))
    return [q for q in uit if q.area > .1]


def bordes(*punten):
    """Een bordes in een trap: een vak (x0, y0, x1, y1) of de hoekpunten."""
    return ('vlak', [list(c) for c in vlak_(punten if len(punten) > 1 else punten[0]).exterior.coords])


def vlak_(v):
    return v if hasattr(v, 'area') else box(*v) if len(v) == 4 and not hasattr(v[0], '__len__') else Polygon(v)


def boogmuur(cx, cy, r0, r1, a0=0., a1=360., stap=6):
    """Een stuk ronde muur tussen de stralen r0 en r1, van hoek a0 tot a1 (graden, 0 is rechts, met de klok mee)."""
    n = max(2, math.ceil((a1-a0)/stap)); A = [math.radians(a0+(a1-a0)*i/n) for i in range(n+1)]; P = lambda r: [(cx+r*math.cos(a), cy+r*math.sin(a)) for a in A]
    if a1-a0 >= 359.9: return Polygon(P(r1)[:-1], [P(r0)[:-1]] if r0 else [])
    return Polygon(P(r1)+(P(r0)[::-1] if r0 else [(cx, cy)]))


# ---- Eenmaal lezen, daarna uit het bestand ----
def leuning(x0, y0, x1, y1, z1=9., mat=HOUT, dik=1.1):
    """Een trapleuning rond een schalmgat, met ronde einden: voor in `extra`."""
    r = min(x1-x0, y1-y0)/2-.05; q = box(x0, y0, x1, y1).buffer(-r).buffer(r, 6); return q.difference(q.buffer(-dik)), 0, z1, mat


def ruiten(g, veld, maat, z, mat=39, mat2=14, rand=16, band=0.):
    """Een vloer van schuin gelegde tegels in een veld (vak of veelhoek), met een effen band van `band` eromheen."""
    veld = vlak_(veld); zet_(g, veld, z-.4, z, rand); q = veld.buffer(-band, join_style=2); x0, y0, x1, y1 = q.bounds; mx, my, s = (x0+x1)/2, (y0+y1)/2, maat*math.sqrt(.5); n = int(max(x1-x0, y1-y0)/maat)+2
    for i in range(-n, n+1):
        for j in range(-n, n+1): x, y = mx+(i-j)*s, my+(i+j)*s; zet_(g, Polygon([(x, y-s+.2), (x+s-.2, y), (x, y+s-.2), (x-s+.2, y)]).intersection(q), z, z+.35, mat2 if (i+j) % 2 else mat, .8)


def pl(q): return [[round(v, 1) for c in list(r.coords)[:-1] for v in c] for r in (q.exterior, *q.interiors)]


def uit_pl(l): R = [list(zip(r[::2], r[1::2])) for r in l]; return Polygon(R[0], R[1:]).buffer(0)


def teksttrap(t):
    return [teksttrap(d) for d in t] if isinstance(t, list) else list(t) if isinstance(t[0], str) else [[round(w, 2) for c in vlak_(t[0]).exterior.coords for w in c], *t[1:]]


VERSIE = 12                                                               # ophogen als het lezen verandert: dan wordt elke plattegrond opnieuw uit de foto gehaald


def lees(blad_, naam, vak, dun=3., wis=(), bij=(), weg=(), rond_=1, schuin=1, wijd=36, trap=(), poort=(), ramen=(), deuren=(), fijn=0, soepel=0, vast=(), dicht=(), lijn=9, grens=.58, tol=.28, overal=0, leeg=(), gat=4., huis=()):
    """De plattegrond van een figuur: {muur, open, trap, lijn}, uit plannen/<blad>.json of, als hij daar nog niet zo in staat, uit de foto."""
    f = MAP_PLAN/f'{blad_}.json'; alle = json.loads(f.read_text(encoding='utf-8')) if f.exists() else {}; tekst = lambda v: [round(w, 2) for c in vlak_(v).exterior.coords for w in c]
    eis = json.dumps([VERSIE, list(vak), dun, [tekst(v) for v in wis], [tekst(v) for v in bij], [tekst(v) for v in weg], rond_, schuin if isinstance(schuin, int) else [tekst(v) for v in schuin], wijd, [teksttrap(t) for t in trap], [tekst(v) for v in poort], [[tekst(v) for v in l] for l in (ramen, deuren)], fijn, soepel, [list(v) for v in vast], [list(v) for v in dicht], lijn, grens, tol, overal, [list(v[:2]) for v in leeg], gat, [tekst(v) for v in huis]]); eis = hashlib.md5(eis.encode()).hexdigest()[:10]
    foto = (Path(os.environ.get('GUGEL_KIJK', '-'))/f'foto/{blad_}.webp').exists()
    if alle.get(naam, {}).get('eis') != eis and naam in alle and not foto: print(f'let op: {blad_} {naam} is veranderd, maar de foto ontbreekt; de bewaarde plattegrond is gebruikt')
    elif alle.get(naam, {}).get('eis') != eis:
        a, o = inkt(blad_, vak); a0 = a.copy()
        for v in wis: a[raster_(vlak_(v), a.shape, o)] = 0
        if fijn or soepel:
            for t in trap:
                for e in t if isinstance(t, list) else [t]: a[raster_(vlak_(e[0]) if not isinstance(e[0], str) else unary_union(steek(e, box(*vak))).buffer(-.2), a.shape, o)] = 0
        if fijn: w, X, Y, zone, V = fijn_(a, o, dun); poort = [*poort, *V]; poort = [v for v in poort if not any(vlak_(v).buffer(.3).contains(Point(*c)) for c in dicht)]; weg = [*weg, *poort]
        else: w = muurbeeld(a, dun, grens=grens); w, X, Y, zone = rooster(w, dun)
        poort = [*poort, *ramen, *deuren]; weg = [*weg, *ramen, *deuren]
        if schuin != 1: S = raster_(unary_union([vlak_(v) for v in schuin]) if schuin else Polygon(), a.shape, o); w = np.where(zone & ~S, rooster(np.where(S, 0, w), dun)[0], w); zone = zone & S
        naast = unary_union([Polygon(), *(vlak_(v) for v in poort)])
        W, B = omtrekken(w, o, tol=tol*dun, zone=zone, rond_=rond_, klein=2.4*dun*dun); W = ontdubbel(unary_union([W.difference(unary_union([vlak_(v) for v in weg])) if weg else W, *(vlak_(v) for v in bij)]))
        W = unary_union([d for d in delen(W) if d.area > 3 and box(*vak).buffer(5).contains(d) and not (fijn and d.area < 75 and max(d.bounds[2]-d.bounds[0], d.bounds[3]-d.bounds[1]) < 10 and d.distance(naast) > .5 and not any(d.buffer(1).contains(Point(*c)) for c in vast))]); W = unary_union([d for d in delen(W) if max(d.bounds[2]-d.bounds[0], d.bounds[3]-d.bounds[1]) > 12 or d.area > .84*d.convex_hull.area or d.distance(naast) < .5 or any(d.buffer(1).contains(Point(*c)) for c in vast)]); W = unary_union([d.centroid.buffer(math.sqrt(d.area/math.pi), 8) if not d.interiors and 4*math.pi*d.area/d.length**2 > .87 and d.area < 400 else d for d in delen(W)]); O = openingen(W, a, o, wijd, poort, lambda v: fijn or any(v is r for r in ramen), fijn, soepel, gat, huis); hoort = lambda q, l: any(q.contains(vlak_(v).centroid) for v in l); O = [(q, 'raam' if hoort(q, ramen) else 'deur' if hoort(q, deuren) else s, u) for q, s, u in O if not any(q.buffer(.5).contains(Point(*c)) for c in dicht) and q.buffer(.8).intersection(W).area > .5]
        if soepel: W, O = groeven_(W, O, lambda q: any(hoort(q, l) for l in (poort, ramen, deuren)))
        W, O = samen_(W, O); vrij = box(*vak).difference(unary_union([W, *(q.buffer(.05) for q, _, _ in O)]))
        T = [[pl(q.simplify(.08))[0] for e in (t if isinstance(t, list) else [t]) for q in (steek(e, vrij) if isinstance(e[0], str) else treden(a0, o, W, *e))] for t in trap]; l = cellen(a, o, unary_union([W, *(q for q, _, _ in O)]), lijn) if lijn else []
        for c in leeg: k = next((k for k in delen(vrij) if k.contains(Point(*c[:2]))), Polygon()); l = [q for q in l if q.intersection(k).area < .5*q.area]
        if not overal:                                                  # wat los van het huis ligt, hoort bij een andere figuur
            H = unary_union([W, *(q for q, _, _ in O)]).buffer(.1); al = unary_union([H, *(q.buffer(1.3) for q in l)]); kern = max(delen(al), key=lambda d: d.intersection(H).area); al = unary_union([d for d in delen(al) if d is kern or any(d.buffer(3).contains(Point(*c)) for c in vast)]); al = unary_union([kern, al]); W = unary_union([d for d in delen(W) if d.intersects(al)]); O = [v for v in O if v[0].intersects(al)]; l = [q for q in l if q.intersects(al)]
        alle[naam] = {'eis': eis, 'vak': [round(v, 1) for v in vak], 'muur': [pl(d) for d in delen(W)], 'open': [[s, int(u), pl(q.simplify(.08))[0]] for q, s, u in O], 'trap': T, 'cel': [pl(q.simplify(.12))[0] for q in l]}
        MAP_PLAN.mkdir(exist_ok=True); f.write_text(json.dumps(alle, separators=(',', ':'))+'\n', encoding='utf-8', newline='\n')
    u = alle[naam]; return {'muur': unary_union([uit_pl(l) for l in u['muur']]), 'open': [(uit_pl([q]), s, b) for s, b, q in u['open']], 'trap': [[uit_pl([q]) for q in t] for t in u['trap']], 'cel': [uit_pl([q]) for q in u['cel']]}


# ---- Het gebouw ----
LEI_, WIT_, VLOER_, HOF_ = 12, 14, 32, 3                                          # snijvlak, muren, planken vloer en het effen grijze plaveisel van een binnenplaats


def zet_(g, q, z0, z1, mat, klein=.4):
    """Een staand blok met plattegrond q van hoogte z0 tot z1 (hoogte is naar de kijker toe)."""
    for d in zonder_gaten(q):
        d = d.simplify(.03)
        if d.area > klein:
            x0, y0, x1, y1 = d.bounds; r = [x0, g.H-y1, x1, g.H-y0] if abs(d.area-(x1-x0)*(y1-y0)) < .03 else [w for x, y in list(d.exterior.coords)[:-1] for w in (x, g.H-y)]
            g.zet(mat, 0, round(-z1, 2), round(-z0, 2), [round(float(w), 2) for w in r])


def een_(g, doe):
    """Een lichaam uit meer stukken, zonder naden."""
    i = len(g.b.d); doe(); d = g.b.d[i:]; del g.b.d[i:]; g.b.d.append({'g': d, 'n': 1})


def raam_(g, q, richting_, z0, z1, h, hout=HOUT, wand=WIT_):
    """Een venster in de muur: borstwering, dorpel, en een houten kozijn met glas in het midden van de muur."""
    (p, u, L, n, B) = richting_; zet_(g, q, 0, z0+h*.34, wand); zet_(g, q, z0+h*.34, z0+h*.34+.7, N)
    s = lambda a, b, c, d: Polygon([(p[0]+u[0]*x+n[0]*y, p[1]+u[1]*x+n[1]*y) for x, y in ((a, c), (b, c), (b, d), (a, d))]); m = B*.42; k = min(1.5, L*.12, B*.3); o = z0+h*.34+.7
    v = [0, L] if L < 15 else [0, L/2, L] if L < 34 else [0, L/3, 2*L/3, L]
    for i, x in enumerate(v): a = x-(0 if i == 0 else k if i == len(v)-1 else k/2); zet_(g, s(a, a+k, m-k*.6, m+k*.6), o, z1-.25, hout, .1)
    for a, b in zip(v, v[1:]): zet_(g, s(a+k*.5, b-k*.5, m-k*.5, m+k*.5), o, o+k, hout, .1); zet_(g, s(a+k*.5, b-k*.5, m-.2, m+.2), o+k, z1-.6, GLAS, .05)


def bed_(g, x0, y0, x1, y1, kant, z, hoog):
    """Een bed: houten omranding, matras en een kussen aan de kant `kant` (l r b o)."""
    zet_(g, box(x0, y0, x1, y1).difference(box(x0+.8, y0+.8, x1-.8, y1-.8)), z, z+hoog, HOUT); zet_(g, box(x0+.8, y0+.8, x1-.8, y1-.8), z, z+hoog*.8, WIT_); w, d = x1-x0, y1-y0
    k = {'l': (x0+1.6, y0+1.8, x0+w*.24, y1-1.8), 'r': (x1-w*.24, y0+1.8, x1-1.6, y1-1.8), 'b': (x0+1.8, y0+1.6, x1-1.8, y0+d*.24), 'o': (x0+1.8, y1-d*.24, x1-1.8, y1-1.6)}[kant]; zet_(g, box(*k), z+hoog*.8, z+hoog*1.15, WIT_)


def richting(q, W):
    """Het assenstelsel van een opening: beginpunt, eenheidsvector langs de muur, lengte, eenheidsvector dwars en dikte. De koppen raken de muur."""
    r = q.minimum_rotated_rectangle; P = [np.array(c) for c in list(r.exterior.coords)[:-1]]; rand_ = W.buffer(.5); raak = [LineString([P[i], P[(i+1) % 4]]).intersection(rand_).length/max(.1, math.hypot(*(P[(i+1) % 4]-P[i]))) for i in range(4)]
    i = 0 if raak[0]+raak[2] >= raak[1]+raak[3] else 1; p, a, b = P[i], P[(i+1) % 4], P[(i+3) % 4]; L, B = math.hypot(*(b-p)), math.hypot(*(a-p)); return p, (b-p)/L, L, (a-p)/B, B


def plan(g, naam, vak, h=26, vloer=3, wand=WIT_, snede=LEI_, grond=VLOER_, trap=(), top=None, stoep=(), hof=(), deur=(), raam=(), vloeren=(), strepen=31, tegel=(), extra=(), spil=(), kruis=(), bed=(), pot=(), fornuis=(), streep=(), gat=4., huis=(), **lees_):
    """Bouw de plattegrond `naam` uit het vak op de plaat. Zie de uitleg bovenin."""
    gat = min(gat, 3) if huis else gat
    d = lees(g.k or g.blad, naam, vak, trap=[*trap, *stoep], leeg=tegel, gat=gat, huis=huis, **lees_); W, O = d['muur'], d['open']; z = vloer; raakt = lambda q, l: any(q.buffer(1.2).contains(Point(*c)) for c in l)
    O = [(q, 'raam' if raakt(q, raam) else 'deur' if raakt(q, deur) else s, b) for q, s, b in O]; T, S = d['trap'][:len(trap)], d['trap'][len(trap):]
    romp = omtrek_(unary_union([W, *(q for q, _, _ in O)]).buffer(.08), gat).union(unary_union([vlak_(v) for v in huis]+[Polygon()])); binnen = romp.buffer(-.08).difference(W); een_(g, lambda: zet_(g, W, 0, z+h, wand)); een_(g, lambda: zet_(g, W, z+h, z+h+.5, snede))
    diep = unary_union([k for k in delen(binnen.difference(unary_union([q.buffer(.02) for q, _, _ in O]+[Polygon()]))) if any(k.contains(Point(*c)) for c in hof)]+[Polygon()]); O = [(q, 'raam', True) if hof and s == 'deur' and not raakt(q, deur) and q.distance(diep) < .5 else (q, s, b) for q, s, b in O]
    for q, s, b in O:
        if s == 'raam': raam_(g, q, richting(q, W), z, z+h, h, wand=wand)
        else: zet_(g, q, 0, z+.25, N if b else grond)
    kamers = binnen.difference(unary_union([q.buffer(.02) for q, _, _ in O]+[Polygon()]).buffer(0)); weg = unary_union([q for t in T for q in t]+[Polygon()])
    for k in delen(kamers):
        if k.area < 1: continue
        m = next((m for m, l in vloeren if any(k.contains(Point(*c)) for c in l)), grond); laag = any(k.contains(Point(*c)) for c in hof); zet_(g, k, 0, .8 if laag else z, HOF_ if laag else m)
        for x, y, s, m2 in tegel:                                         # een vloer van losse tegels, gelijk verdeeld over de kamer
            if k.contains(Point(x, y)):
                a, b, c, e = k.bounds; nx, ny = max(1, round((c-a)/s)), max(1, round((e-b)/s)); ks = k.buffer(-.2)
                for i in range(nx):
                    for j in range(ny): zet_(g, box(a+(c-a)*i/nx+.3, b+(e-b)*j/ny+.3, a+(c-a)*(i+1)/nx-.3, b+(e-b)*(j+1)/ny-.3).intersection(ks), z, z+.35, m2 if (i+j) % 2 else WIT_)
    for q, z0, z1, m in extra: zet_(g, vlak_(q).difference(W), z0, z1, m)
    for x, y, r in spil: zet_(g, Point(x, y).buffer(r, 6), 0, z+h, HOUT)
    for q in kruis:                                                    # een vak met een kruis: kruisgewelf, bovenlicht of lift
        x0, y0, x1, y1 = q; r = unary_union([LineString([(x0, y0), (x1, y1)]).buffer(.4), LineString([(x0, y1), (x1, y0)]).buffer(.4), box(*q).boundary.buffer(.4, join_style=2)]).difference(W); zet_(g, r, z, z+.35, strepen or 31, .1)
    for x0, y0, x1, y1, kant in bed: bed_(g, x0, y0, x1, y1, kant, z, h*.3)
    for x, y, *r in pot: r = r[0] if r else 2.4; zet_(g, Point(x, y).buffer(r, 5), z, z+h*.28, WIT_); zet_(g, Point(x, y).buffer(r*.6, 5), z+h*.28, z+h*.28+.3, HOUT)
    for x0, y0, x1, y1 in fornuis:
        zet_(g, box(x0, y0, x1, y1), z, z+h*.5, 9); lang = x1-x0 > y1-y0; r = min(x1-x0, y1-y0)*.28
        for f in (.27, .73): zet_(g, Point(x0+(x1-x0)*(f if lang else .5), y0+(y1-y0)*(.5 if lang else f)).buffer(r, 5), z+h*.5, z+h*.5+.4, 18)
    for l in streep: zet_(g, LineString(l).buffer(.45, cap_style=2, join_style=2).difference(romp), 0, z*.45, N, .1)
    bezet = unary_union([q for t in T+S for q in t]+[Polygon()]).buffer(.4)
    for q in d['cel']:
        k = max(delen(kamers), key=lambda k: k.intersection(q).area, default=Polygon()); deel_ = q.difference(bezet)
        if deel_.area < .5*q.area or any(k.contains(Point(*c[:2])) for c in tegel): continue
        if k.intersection(q).area < .4*q.area: zet_(g, deel_.buffer(.35, join_style=2).difference(romp.buffer(.05)), 0, z*.7, N)
        elif strepen and q.area < .86*k.area: zet_(g, q.buffer(.05).difference(q.buffer(-.9, join_style=2)).intersection(k.buffer(-.3)).difference(bezet), z, z+.35, strepen, .3)
    for t in T:
        r = (top[T.index(t)] if isinstance(top, (list, tuple)) else top or h-1.5)/len(t)
        for i, q in enumerate(t): zet_(g, q.difference(W), 0, z+r*(i+1), N)
    for t in S:
        r = z/len(t)
        for i, q in enumerate(t): zet_(g, q.difference(W), 0, r*(i+1), N)
    return d


def kijk(blad_, namen=(), zoom=5):
    """Leg de bewaarde plattegronden over de foto, om na te kijken: muren rood, ramen blauw, deuren groen, treden genummerd, vakjes paars."""
    from PIL import ImageDraw
    alle = json.loads((MAP_PLAN/f'{blad_}.json').read_text(encoding='utf-8')); m = os.environ['GUGEL_KIJK']; f = Image.open(f'{m}/foto/{blad_}.webp').convert('RGB'); uit = []
    for n in namen or alle:
        u = alle[n]; x0, y0, x1, y1 = u['vak']; b = f.crop([round(2*v) for v in (x0, y0, x1, y1)]).resize((round((x1-x0)*zoom), round((y1-y0)*zoom)), Image.LANCZOS); b = Image.blend(b, Image.new('RGB', b.size, 'white'), .45); d = ImageDraw.Draw(b, 'RGBA'); T = lambda r: [((x-x0)*zoom, (y-y0)*zoom) for x, y in zip(r[::2], r[1::2])]
        for q in u['cel']: d.line(T(q)+T(q)[:1], fill=(150, 0, 200, 255), width=2)
        for l in u['muur']:
            for i, r in enumerate(l): d.polygon(T(r), fill=(230, 40, 40, 90) if not i else (255, 255, 255, 110), outline=(200, 0, 0, 255))
        for s, _, q in u['open']: d.polygon(T(q), fill=(0, 110, 255, 110) if s == 'raam' else (0, 170, 0, 110))
        for t in u['trap']:
            for i, q in enumerate(t): p = T(q); d.polygon(p, fill=(255, 170, 0, 60), outline=(200, 110, 0, 255)); d.text((sum(c[0] for c in p)/len(p)-4, sum(c[1] for c in p)/len(p)-5), str(i+1), fill=(0, 0, 0, 255))
        d.text((3, 3), n, fill=(200, 0, 0, 255)); uit.append(b)
    B = max(1900, max(b.width for b in uit)); x = y = h = 0; plaats = []
    for b in uit:
        if x and x+b.width > B: x = 0; y += h+6; h = 0
        plaats.append((x, y)); x += b.width+6; h = max(h, b.height)
    o = Image.new('RGB', (B, y+h), 'white'); [o.paste(b, q) for b, q in zip(uit, plaats)]; o.save(f'{m}/{blad_[:3]}-plan.png'); print(f'{m}/{blad_[:3]}-plan.png', o.size)


if __name__ == '__main__': kijk(sys.argv[1], sys.argv[2].split(',') if len(sys.argv) > 2 else (), float(sys.argv[3]) if len(sys.argv) > 3 else 5)
