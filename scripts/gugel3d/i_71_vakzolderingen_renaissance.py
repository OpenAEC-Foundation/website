"""Gugel, plaat II.16: vakzolderingen van de Italiaanse renaissance. Houten zolderingen van onderen gezien, met verdiepte vakken tussen brede ribben met knoppen; 4a en 4b zijn een plan en zijn hoek op grotere schaal, 9a en 9b een gebeeldhouwde zoldering in Napels.
Gugel tekent geen doorsneden: de diepte van de lijsten is afgeleid uit hun breedte."""
from i_59_verschillende_vloeren import *
from scan import beeldwerk
from i_67_stuczolderingen import krimp, schijf, ronding, rustig, straalveld, kom, bladen

B_71 = '105L'


# ---- Bouwstenen voor vakzolderingen ----
def schuif(P, d):
    """De hoekpunten van een veelhoek (tegen de klok in), elke zijde d naar binnen geschoven."""
    n = len(P); r = [math.atan2(P[(i+1) % n][1]-P[i][1], P[(i+1) % n][0]-P[i][0]) for i in range(n)]; uit = []
    for i in range(n):
        h = ((r[i]-r[i-1]+math.pi) % (2*math.pi)-math.pi)/2; m = r[i]-h+math.pi/2; k = d/max(.08, math.cos(h)); uit.append((P[i][0]+k*math.cos(m), P[i][1]+k*math.sin(m)))
    return uit


def past(P, d):
    q = Polygon(schuif(P, d)); return q.is_valid and q.exterior.is_ccw and q.area > .5


def daal(g, p, L, U, knip=None, mat=HOUT, diepte=0):
    """De lijst van de rand van een vak naar zijn bodem. Waar een vak zo nauw is dat de lijsten van twee kanten elkaar raken, houdt daar de lijst op en loopt hij in de rest van het vak door. Geeft de bodems: [(vlak, hoogte)]."""
    q = leden(L) if isinstance(L, str) else L; w = q[-1][0]; p = orient(rustig(Polygon(p.exterior), w) if not diepte else p); P = [tuple(c) for c in p.exterior.coords][:-1]
    if past(P, w): knip_rand(g, p, q, U, knip, mat); return [(krimp(p, w), U+q[-1][1])]
    a, b = 0., w
    while b-a > .02: m = (a+b)/2; a, b = (m, b) if past(P, m) else (a, m)
    k = float(np.interp(a, [u for u, _ in q], [v for _, v in q]))
    if a > .12: knip_rand(g, p, [e for e in q if e[0] < a-.01]+[(a, k)], U, knip, mat)
    uit = []; rest = [(0., 0.), *[(u-a, v-k) for u, v in q if u > a+.02]]
    if diepte > 14 or len(rest) < 2: return uit
    for d in delen(krimp(p, a+.03)):
        c = [s for s, t in zip(d.exterior.coords, d.exterior.coords[1:]) if math.dist(s, t) > .3]
        if len(c) > 2 and Polygon(c).is_valid and Polygon(c).area > 1.5: uit += daal(g, Polygon(c), rest, U+k, knip, mat, diepte+1)
    return uit


def orient(p): return p if p.exterior.is_ccw else Polygon(list(p.exterior.coords)[::-1])


def om_as(L, cx=None, cy=None):
    """Lijnen of vlakken met hun spiegelbeeld om x = cx en y = cy."""
    L = [LineString(w) if isinstance(w, (list, tuple)) else w for w in L]
    if cx is not None: L = L+[scale(w, -1, 1, origin=(cx, 0)) for w in L]
    return L if cy is None else L+[scale(w, 1, -1, origin=(0, cy)) for w in L]


def bocht(cx, cy, r, a, b, n=None): return ronding(cx, cy, r, a, b, n or max(5, int(abs(b-a)/9)))


def zolder(g, veld, ribben, b, U, L, knip=None, knop=0, kh=2.2, mat=HOUT, grond=AHORN, eigen=None, klein=20, dik=5, los=()):
    """Een vakzoldering uit de hartlijnen van haar ribben: het bovenvlak, langs elk vak de lijst L (of eigen(vak)), de bodems en een knop op elk knooppunt van de ribben. Geeft de bodems: [(vlak, hoogte, vak)]."""
    ribben = om_as(ribben); G = unary_union([w.buffer(b/2, join_style=2, cap_style=2, mitre_limit=4) for w in ribben]).buffer(.03, join_style=2).buffer(-.03, join_style=2); v = g.vorm(veld)
    cel = [rustig(Polygon(p.exterior), 3.).simplify(.03) for p in delen(v.difference(G)) if p.area > klein and (knip is None or p.intersects(krimp(knip, .5)))]
    B = vakken(g, v, cel, U, L, knip, mat, grond, eigen, dik)
    if knop:
        for x, y in knooppunten(ribben, los): knopje(g, x, y, knop, U, kh, mat, knip)
    return B


def knooppunten(ribben, los=()):
    """De einden en hoeken van de hartlijnen, zonder de tussenpunten van bogen."""
    K = {}
    for w in ribben:
        c = list(w.coords); dicht = c[0] == c[-1]; c = c+[c[1]] if dicht else c
        for i, (x, y) in enumerate(c[1:] if dicht else c, 1 if dicht else 0):
            if i in (0, len(c)-1) and not dicht or 0 < i < len(c)-1 and abs((math.atan2(c[i+1][1]-y, c[i+1][0]-x)-math.atan2(y-c[i-1][1], x-c[i-1][0])+math.pi) % (2*math.pi)-math.pi) > .5: K[round(x), round(y)] = (x, y)
    K.update({(round(x), round(y)): (x, y) for x, y in los}); uit = []
    for q in K.values():
        if all(math.dist(q, e) > 1.6 for e in uit): uit.append(q)
    return uit


def vakken(g, v, cel, U, L, knip=None, mat=HOUT, grond=AHORN, eigen=None, dik=5):
    """Het bovenvlak van een zoldering met de gegeven vakken erin, hun lijsten en bodems."""
    boven = v.difference(unary_union(cel)); glad(g, lambda: g.vlak(boven if knip is None else boven.intersection(knip), U, dik, mat)); B = []
    for c in cel:
        l = eigen(c) if eigen else None
        for q, u in daal(g, c, l or L, U, knip, mat): bodem(g, q, u, knip, grond, dik); B.append((q, u, c))
    return B


def bodem(g, q, u, knip=None, mat=AHORN, dik=5):
    r = q.buffer(.3, join_style=2, mitre_limit=6); r = r if knip is None else r.intersection(knip)
    if r.area > .5: g.vlak(r, u, dik, mat, klein=.5)


def knopje(g, x, y, r, U, h=2.2, mat=HOUT, knip=None):
    """Een gedraaide knop op een knooppunt: een ring met een bol hart. Op de snijrand blijft de halve staan."""
    q = [(0, 0), (0, h*.4), (r*.12, h*.5), (r*.26, h*.5), (r*.36, h*.34), (r*.42, h*.36), (r*.48, h*.66), (r*.64, h*.88), (r, h)]
    if knip is not None:
        a, b, c, d = knip.bounds
        if x < a-.5 or x > c+.5 or y < b-.5 or y > d+.5: return
        for s, t in ((abs(x-c) < r, -1), (abs(x-a) < r, 2)):
            if s: g.zet(mat, 7, round(x, 1), round(g.H-y, 1), [round(v, 1) for e in [(r, 2), *[(max(0, r-u), -U-v) for u, v in q], (0, 2)] for v in e], 0, 0, t); return
        if abs(y-b) < r or abs(y-d) < r: return
    g.knop(x, y, r, q, U, mat)


def stippels(g, p, diep, steek, r, uit, waar=None, mat=HOUT, lang=1., plat=.9):
    """Parels, eieren of langwerpige kralen in de lijst langs de binnenkant van een vak, op `diep` van de rand."""
    P = [tuple(q) for q in krimp(p, diep).exterior.coords]
    for a, b in zip(P, P[1:]):
        l = math.dist(a, b); n = round(l/steek)
        for i in range(n):
            t = (i+.5)/n; x, y = a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t
            if waar is None or waar.contains(Point(x, y)): bol(g, x, y, r, r*lang, hoog=r*plat, uit=uit, mat=mat, draai=round(math.degrees(math.atan2(b[0]-a[0], a[1]-b[1])) % 180, 1) if lang != 1 else 0)


def snijwerk(g, naam, vak, U, binnen=None, top=1.6, rand=1.6, klein=.8, cel=.5, mat=AHORN, wit=0, bron=None, niveau=.5, om=None, aan=0.):
    """Gesneden loofwerk, nagetrokken uit de plaat: de donkere vormen (of met `wit` de lichte) bol op het vlak U."""
    q = unary_union(lijnwerk(bron or g.k, naam, vak, niveau, klein, 0., .07, .15)); q = box(*vak).buffer(-.1).difference(q) if wit else q; q = q if binnen is None else q.buffer(aan).intersection(binnen); q = unary_union([d for d in delen(q) if d.area > klein])
    if q.is_empty: return
    if om is not None: q = scale(q, -1, 1, origin=(om, 0))
    x0, y0, x1, y1 = q.bounds; k = Klei((x0-1, y0-1, x1+1, y1+1), cel); k.vorm(q, top, rand, 0, .4); k.klaar(g, U, mat, .3, None, 1, 6)


def ster(g, x, y, R, f, U, cel=.5, mat=AHORN):
    """Een los rozet als hoogteveld f(r, a), met de grond zichtbaar tussen de bladen."""
    k = Klei((x-R-cel, y-R-cel, x+R+cel, y+R+cel), cel); r, a = np.hypot(k.X-x, k.Y-y), np.arctan2(k.X-x, y-k.Y); k.h = np.where(r < R, f(r, a), 0.); k.h[k.h < .25] = 0; k.klaar(g, U, mat, .3, None, 1, 6)


def bloem(g, x, y, r, U, n=6, h=2.4, mat=HOUT, knip=None, cel=.5):
    """Een rond bloemknopje: een ring, n blaadjes en een hart."""
    if knip is None or knip.contains(Point(x, y)): straalveld(g, x, y, r, lambda q, a: np.maximum(kom(q, [(0, h), (r*.2, h*.9), (r*.27, h*.3), (r*.8, h*.25), (r*.86, h*.6), (r, h*.45)]), bladen(q, a, n, r*.24, r*.84, h*.85, .84, 0, .5)), U, cel, mat, .25, knip)


KROON_71 = 'r.4+1.4 r1.2 r.4+1 o4+3.6 r1+.9 h4.4+3.8 r1+.9 k3+2.4 r.4+.7 r2.4'          # een kroonlijst langs de muur, 18 breed
SMAL_71 = 'r.3-.7 k1.3-1.3 r.3-.6 o2.2-2.6 r.5-.7'                                       # 4.6 breed, 5.9 diep


def raamlijst(g, p, L, U, knip=None, mat=HOUT, zak=6):
    """De lijst om een zoldering heen, naar buiten en omhoog."""
    knip_rand(g, p, L, U, knip, mat, zak, 0)


# ---- 1: middenvak met acht zijden ----
def fig_1(g):
    X, Y, U = 248.3, 266.8, 10.; ring = lambda *v: box(*v).exterior
    R = [ring(117.2, 157.6, 150.2, 190.8), [(133.7, 125.3), (133.7, 157.6)], [(84.1, 174.2), (117.2, 174.2)], [(150.2, 174.2), (182.6, 174.2)], [(133.7, 190.8), (133.7, 223.6)]]; R = om_as(R, X, Y)
    R += om_as([ring(182.6, 157.6, 314, 190.8), [(X, 125.3), (X, 157.6)], [(X, 190.8), (X, 223.4)]], None, Y)+om_as([ring(117.2, 223.6, 150.2, 310), [(84.1, Y), (117.2, Y)], [(150.2, Y), (180.7, Y)]], X)
    acht = [(X+s*a, Y+t*b) for s, t, w in ((-1, -1, 0), (1, -1, 1), (1, 1, 0), (-1, 1, 1)) for a, b in (((67.6, 17.4), (41.5, 43.4)) if not w else ((41.5, 43.4), (67.6, 17.4)))]; R += [Polygon(acht).exterior, ring(84.1, 125.3, 412.5, 408.3)]
    L = 'r.4-1 k2.2-2 r.4-.8 o3.4-3.8 r.8-.8 r.4-1 r.6'; diep = 'r.4-1 k2.2-2 r.4-.8 o3.4-3.8 r1.4-1 k3.2-3 r.4-1 o3-2.4 r.4-.8'
    m = Point(X, Y); hoek = [Point(133.7+230*i-0.8*i, 174.2+185.2*j) for i in (0, 1) for j in (0, 1)]
    V = box(80.2, 121.4, 416.4, 412.2); los = [(182.6, 174.2), (314, 174.2), (182.6, 2*Y-174.2), (314, 2*Y-174.2)]
    zolder(g, V, R, 7.8, U, L, None, 3.2, 2.4, eigen=lambda c: diep if c.contains(m) else 'r.4-1 k1.8-1.8 r.4-.8 o2.8-3.4 r.6-.8 r.3-1' if any(c.contains(h) for h in hoek) else None, los=los)
    raamlijst(g, V, KROON_71, U)
    for i in range(27): bol(g, 72+6.6*i, 109.6, 1.4, 1.4, hoog=1.4, uit=U+15, mat=HOUT)
    for i in range(20): bol(g, 68.4, 116+6.6*i, 1.4, 1.4, hoog=1.4, uit=U+15, mat=HOUT)
    p = Polygon(schuif(acht, 3.9)); stippels(g, p, 8.6, 3.4, .9, U-8.2, box(0, 0, X, Y))


# ---- 2: middenvak met ronde einden tussen twee kruisen ----
def fig_2(g):
    X, Y, U = 541., 269.4, 7.; R = om_as([[(454, 198), (495, 198), (495, 146)], [(454, 239.4), (495, 239.4), (495, Y)], [(523, 146), (523, 158.6), (510, 158.6), (510, 186), (523, 186), (523, 198), (541, 198)], [(495, 172.4), (510, 172.4)], bocht(X, 238.6, 25.4, 0, -90, 12), [(515.6, 239.4), (508, 239.4), (508, Y)], [(495, Y), (508, Y)]], X, Y)
    R += om_as([[(X, 198), (X, 213.2)]], None, Y)+[box(454, 146, 628, 2*Y-146).exterior]; V = box(451.8, 143.8, 630.2, 2*Y-143.8); zolder(g, V, R, 4.4, U, SMAL_71, None, 2.4, 1.8); raamlijst(g, V, 'r.3+1 r1.2 r.3+.8 o3+3 r.6+.8 h3+2.6 r.4+.8 r1.8', U)


# ---- 3: de rechterhelft van een zoldering met kruisvormige vakken ----
def fig_3(g):
    X, Y, U = 648.5, 267.3, 12.; K = box(X, 90, 1060, 440); b = 8.6; bd = lambda cx, cy, r, y=None, kant=1: (cx+kant*math.sqrt(r*r-(y-cy)**2), y); hoek_ = lambda cx, cy, p: math.degrees(math.atan2(p[0]-cx, cy-p[1])) % 360
    p, q = bd(X, 318, 27, 323.6), bd(844.5, 319.5, 25.5, 323.6, -1); r = (2*844.5-q[0], 323.6); o = (690.5+11, Y+math.sqrt(33.3**2-121))
    R = [[(X, 378), (700, 378), (700, 404.5), (806, 404.5), (806, 378), (884, 378), (884, 404.5), (1018, 404.5), (1018, Y)], [(X, 345), (X, 378)], [*bocht(X, 318, 27, 180, hoek_(X, 318, p), 10), (o[0], 323.6), (o[0], o[1])], bocht(690.5, Y, 33.3, hoek_(690.5, Y, o), 90, 10), [(723.8, Y), (809, Y), (809, 323.6), q], bocht(844.5, 319.5, 25.5, hoek_(844.5, 319.5, q), hoek_(844.5, 319.5, r), 14),
        [r, (880.6, 323.6), (880.6, Y), (941, Y), (941, 328.5), (950, 344.6), (976, 344.6), (987.4, 326.5), (987.4, Y), (1018, Y)], [(844.5, 345), (844.5, 378)], [(963, 344.6), (963, 404.5)]]
    R = om_as(R, X, Y); G = unary_union([w.buffer(b/2, join_style=2, cap_style=2) for w in R]); buiten = Polygon(max(delen(G), key=lambda e: e.area).exterior)
    smal = 'r.4-1.4 k2.4-2.6 r.4-1 o3.4-4.4 r.6-1'; breed = 'r.4-1.4 k2.4-2.6 r.4-1 o3.4-4.4 r.6-1 r1.4-.8 h6-5 r.4-1 k3-2.6 r.6-.8'
    los = [(752, 404.5), (752, 2*Y-404.5), (766, Y), (911, Y), (923, 404.5), (923, 2*Y-404.5), (1018, 311), (1018, 358), (1018, 2*Y-311), (1018, 2*Y-358), (963, 344.6), (963, 2*Y-344.6), (X, 378), (X, 2*Y-378)]
    midden = [Point(c) for c in ((660, Y), (844, Y), (963, Y))]; B = zolder(g, buiten, R, b, U, breed, K, 2.7, 2, eigen=lambda c: smal if any(c.contains(m) for m in midden) else None, los=los)
    # buiten het net loopt de lijst omlaag naar een strook, en daarna omhoog langs de muur
    A = box(2*X-1033, Y-150, 1033, Y+150); knip_rand(g, buiten, smal, U, K, HOUT, 6, 0); u = U-10.4; h = buiten.buffer(7, join_style=2); glad(g, lambda: g.vlak(A.buffer(.4, join_style=2).difference(h).intersection(K), u, 5, AHORN)); raamlijst(g, A, 'r.3+2.6 r1.6 r.4+1.4 o3.6+4.4 r.6+1 h3.6+3.6 r.6+1 k2.3+2 r1.2', u, K)
    # linksboven is het snijwerk van de lijsten getekend
    W = box(X, 100, 812, Y-4)
    for q, u, c in B:
        if c.bounds[1] < Y-40 and c.bounds[0] < 760 and c.bounds[2] < 900: stippels(g, c, 5.6, 4.2, 1.1, U-9, W); stippels(g, c, 11.6, 9.6, 1.9, U-14.4, W, lang=1.5)
    for i in range(23): bol(g, 652+8.7*i, 117, 1.7, 2.2, hoog=2, uit=u+9.4, mat=HOUT)
    for q in (box(X, 121, 691, 149), box(815, 121, 845, 149)): snijwerk(g, f'3{int(q.bounds[0])}', [round(e) for e in q.bounds], u, q.buffer(-1.4), 2, 2, 2)


# ---- 4: vakverdeling met banden van paneeltjes ----
def fig_4(g):
    U = 6.; L = 'r.3-.9 r1 r.3-.6 o1.6-2'; F = 'r.2-.6 k1-1'; V = box(78.6, 456, 424.4, 798.6); C = []; X1, X2 = 170.6, 331.6
    kwart = lambda p, cx, cy: om_as([Polygon(p)], cx, cy); twee = lambda p, cx=None, cy=None: om_as([Polygon(p)], cx, cy); sier = {}
    for rij, Y in ((0, 548.4), (1, 707.4)):
        d = Y-548.4; s = lambda P: [(x, y+d) for x, y in P]
        C += kwart(s([(104.6, 482), (139, 482), (104.6, 517)]), X1, Y)+twee(s([(144, 484), (197.2, 484), (212, 498), (197.2, 512), (144, 512), (129.2, 498)]), None, Y)+twee(s([(106.4, 522), (120.6, 508), (135.4, 522), (135.4, 574.8), (120.6, 588.8), (106.4, 574.8)]), X1)
        C += [Polygon([(X1+30.6*math.cos(a)/math.cos(math.pi/8), Y+30.6*math.sin(a)/math.cos(math.pi/8)) for a in (math.pi/8+math.pi/4*i for i in range(8))])]
        if not rij: C += kwart([(128, 500), (147.4, 521), (143.4, 525), (124, 504.4)], X1, Y)
        C += kwart(s([(264.8, 482), (299.4, 482), (264.8, 518.6)]), X2, Y)+twee(s([(309, 482), (354.2, 482), (374, 502.6), (354.2, 524), (309, 524), (289, 502.6)]), None, Y)+twee(s([(264.8, 529), (284.6, 507.6), (307, 529), (307, 567.8), (284.6, 589), (264.8, 567.8)]), X2)+[box(311, Y-20.4, 352, Y+20.4)]
    # de banden: kleine vierkanten op de kruisingen, paneeltjes ertussen
    X, Y = [91.6, 252, 411.4], [468.4, 548.4, 628, 707.4, 786.6]; vk = [(X[0], y) for y in Y]+[(X[1], y) for y in Y[:3]]+[(X[1], Y[4]), (X[2], Y[0]), (X[2], Y[2]), (X[2], Y[4]), *[(X1, y) for y in (Y[0], Y[2], Y[4])]]; C += [box(x-10.2, y-10.6, x+10.2, y+10.6) for x, y in vk]
    for y in (Y[0], Y[2], Y[4]):
        C += [box(105, y-10.8, 157.4, y+10.8), box(184.4, y-10.8, 237, y+10.8), sleutel(264.4, y, 1), sleutel(398.8, y, -1), long_(X2, y)]
    for x, rij in ((X[0], (0, 1)), (X[1], (0,)), (X[2], ())):
        for r in rij: m = Y[1]+159*r; C += [box(x-10.4, m-66, x+10.4, m-15.4), box(x-10.4, m+15.4, x+10.4, m+66)]
    for x, m in ((X[1], Y[3]), (X[2], Y[1]), (X[2], Y[3])): dr = lambda p: affine_transform(p, [0, -1, 1, 0, x+m*0, m]); C += [dr(translate(q, -X2, -Y[0])) for q in (sleutel(264.4, Y[0], 1), sleutel(398.8, Y[0], -1), long_(X2, Y[0]))]
    B = vakken(g, V, C, U, L, None, HOUT, AHORN, lambda c: F if c.bounds[2]-c.bounds[0] < 34 and c.bounds[3]-c.bounds[1] < 34 and c.area < 260 else None); raamlijst(g, V, 'r.4+1.2 r1.4', U)
    for q, u, c in B:
        x, y = c.centroid.x, c.centroid.y; w, h = c.bounds[2]-c.bounds[0], c.bounds[3]-c.bounds[1]
        if abs(w-20.4) < .1 and abs(h-21.2) < .1:
            if y > 600 and (x > 300 or x < 240): bloem(g, x, y, 4.6, u, 8 if x == X1 else 4, 1.8, cel=.4)
        elif y > 612 and x < 240 and c.area > 700 and abs(x-X1)+abs(y-Y[3]) > 8 and c.area < 2300 or (y > 640 and 264 < x < 400 and c.area > 1300 and abs(x-X2)+abs(y-Y[3]) > 8): snijwerk(g, f'4{round(x)}_{round(y)}', [round(e) for e in c.bounds], u, krimp(q, .2), 1.7, 1.2, .8, .42, wit=min(w, h) > 24 and x < 240)
        if y > 640 and c.area > 300 and (x < 240 or 264 < x < 400) and y < 775: stippels(g, c, 1.2, 4.4, .5, U-.8)
    for i in (-1, 1):
        for j in (-1, 1): bloem(g, X1+i*34.4, Y[3]+j*34.4, 7, U, 6, 2, cel=.42)


def sleutel(x, y, s):
    """Een klein paneel dat met een smalle hals in het lange paneel ernaast grijpt."""
    return Polygon([(x, y-9.6), (x+s*30, y-9.6), (x+s*30, y-4.6), (x+s*34.4, y-4.6), (x+s*34.4, y+4.6), (x+s*30, y+4.6), (x+s*30, y+9.6), (x, y+9.6)])


def long_(x, y): return Polygon([(x-32.4, y-9.6), (x+32.4, y-9.6), (x+32.4, y-6.8), (x+29.4, y-6.8), (x+29.4, y+6.8), (x+32.4, y+6.8), (x+32.4, y+9.6), (x-32.4, y+9.6), (x-32.4, y+6.8), (x-29.4, y+6.8), (x-29.4, y-6.8), (x-32.4, y-6.8)])


# ---- 4a en 4b: een plan met sterren en vierkanten, en zijn hoek op grotere schaal ----
def fig_4a(g):
    X, Y, U = 900.4, 596.4, 8.; K = box(822.4, 440, 1060, 750); L = 'r.3-.9 k1.7-1.7 r.3-.7 o2.8-3.4 r.6-.9'; S = 978.4
    C = [Polygon(p) for p in ([(980.6, 474), (1023, 474), (1023, 516), (1003.8, 516), (1003.8, 493), (980.6, 493)], [(903, 474), (976.6, 474), (976.6, 493), (952.6, 493), (952.6, 516.4), (937.4, 516.4), (937.4, 505), (929, 505), (914.6, 491), (914.6, 481.4), (903, 481.4)], [(1003.8, 521), (1023, 521), (1023, 593.6), (1003.8, 593.6), (1003.8, 580), (994, 570.6), (980.6, 570.6), (980.6, 544), (1003.8, 544)],
        [(937.4, 520.6), (952.6, 520.6), (952.6, 544), (976.6, 544), (976.6, 570.6), (963, 570.6), (952.6, 581), (952.6, 593.6), (926.4, 593.6), (926.4, 570.6), (903, 570.6), (903, 555.4), (914.6, 555.4), (914.6, 545), (927.4, 532.8), (937.4, 532.8)])]; C = om_as(C, X, Y)
    ster_ = Polygon([(891.4, 486), (909.4, 486), (909.4, 491.6), (926, 509.6), (932.4, 509.6), (932.4, 527.6), (926, 527.6), (909.4, 545), (909.4, 551), (891.4, 551), (891.4, 545), (874.8, 527.6), (868.4, 527.6), (868.4, 509.6), (874.8, 509.6), (891.4, 491.6)])
    C += om_as([ster_, box(956.8, 498, 1000, 540)], None, Y)+om_as([scale(box(956.8, 498, 1000, 540), -1, 1, origin=(X, 0))], None, Y)+[box(879.4, 575, 921.4, 2*Y-575)]; a = 9.4; C += om_as([Polygon([(S-21.4, Y-21.4+a), (S-21.4+a, Y-21.4), (S+21.4-a, Y-21.4), (S+21.4, Y-21.4+a), (S+21.4, Y+21.4-a), (S+21.4-a, Y+21.4), (S-21.4+a, Y+21.4), (S-21.4, Y+21.4-a)])], X)
    V = box(2*X-1028.4, 469.6, 1028.4, 2*Y-469.6); vakken(g, V, [c for c in C if c.bounds[2] > K.bounds[0]+1], U, L, K); raamlijst(g, V, 'r.4+1.4 r1.4 r.4+1 o3.4+3.4 r.8+.8 h3.4+3 r.8+.8 k2.4+2 r.4+.8 r1.6', U, K)


def fig_4b(g):
    U = 18.; K = box(437, 451, 811, 737.4); C = [Polygon(p) for p in ([(494, 380), (607, 380), (607, 485), (541, 485), (541, 553), (494, 553)], [(623, 380), (798, 380), (798, 480.4), (756, 522), (733, 522), (733, 553), (692, 553), (692, 485), (623, 485)], [(692, 567), (733, 567), (733, 598), (756, 598), (798, 639.6), (798, 682), (623, 682), (623, 636), (692, 636)], [(494, 567), (541, 567), (541, 636), (607, 636), (607, 682), (494, 682)], [(748, 537), (774, 537), (854, 457), (854, 663), (774, 583), (748, 583)], [(556, 499), (676, 499), (676, 620), (556, 620)])]
    C += [Polygon([(816, 660), (900, 660), (900, 682), (816, 682)])]; L = 'r.4-1.6 k2.4-2.4 r.4-1 k5.6-5.6 r.4-.8 o4-3.4 r.6-1 r.8-.6'; V = box(479, 380, 900, 697); vakken(g, V, C, U, L, K, dik=8)
    for c in C[:6]: stippels(g, c, 6.4, 9.2, 1.7, U-8.4, K.buffer(-3), lang=1.9, plat=1.1)
    # de lijst langs de muur: een kralenlijst, een ojief, een hol lid en een tandlijst
    raamlijst(g, V, 'r.4-1.6 k2.4-1.6 r.4+1 k5.6+5.6 r.4+.8 r2.4 r.4+1.8 h5.4+5.6 r.6+1.4 o6+6.4 r.6+1.4 r1.4 r11 r.4+2.4 k2.4+2.2 r2', U, K, HOUT, 9)
    A = lambda d: V.buffer(d, join_style=2).exterior
    for x in np.arange(484, 811, 9.2): bol(g, x, 703, 3.2, 1.7, hoog=2, uit=U+.6, mat=HOUT)
    for y in np.arange(455, 694, 9.2): bol(g, 473, y, 1.7, 3.2, hoog=2, uit=U+.6, mat=HOUT)
    t = U+23.4; [g.vlak((x-3.6, 724.6, x+3.6, 732.6), t+4.4, -U, HOUT) for x in np.arange(444.6, 808, 12.2)]; [g.vlak((443.4, y-3.6, 451.4, y+3.6), t+4.4, -U, HOUT) for y in np.arange(456, 722, 12.2)]
    for x, y in ((486.4, 481.6), (486.4, 560), (486.4, 624.4), (486.4, 689.4), (550.4, 689.4), (615, 689.4), (693.4, 689.4), (773, 689.4), (548.4, 492.4), (615, 492.4), (683.4, 492.4), (548.4, 560), (683.4, 560), (548.4, 627.4), (615, 627.4), (683.4, 627.4), (741, 529.6), (763, 529.6), (741, 560), (741, 591.4), (763, 591.4)): bloem(g, x, y, 7, U, 6, 4.4, cel=.5)
    for y in (460, 484, 635.6, 660): bloem(g, 806.6, y, 7, U, 6, 4.4, HOUT, K, .5)


# ---- 5 en 6: vierkante vakken, en vakken die tot grotere zijn samengevoegd ----
def fig_5(g):
    Y, U = 924., 8.; K = box(80, 800, 424, 1040); R = [[(500, 840), (104.6, 840), (104.6, 1008), (500, 1008)]]; kant = lambda *w: om_as(list(w), None, Y)
    for n in range(3):
        t, c = 105.6+127.2*n, 169.2+127.2*n
        R += kant([(t-21.2 if n else 104.6, 862), (t+21.2, 862), (t+21.2, 840)], [(c, 840), (c, 884), (c-21.2, 884), (c-21.2, 902.6), (t if not n else t-42.4, 902.6)], [(c, 884), (c+21.2, 884), (c+21.2, 902.6), (c+42.4, 902.6)])+[[(t+21.2, 902.6), (t+21.2, 2*Y-902.6)]]
        if n: R += kant([(t-21.2, 840), (t-21.2, 862)], [(t, 862), (t, 902.6)], [(t-42.4, 902.6), (t+42.4, 902.6)])+[[(t-21.2, 902.6), (t-21.2, 2*Y-902.6)]]
        else: R += kant([(t, 902.6), (t+42.4, 902.6)])
    V = box(101.6, 837, 600, 2*Y-837); zolder(g, V, R, 6, U, 'r.3-.9 k1.4-1.4 r.3-.8 o2.8-3.6 r.4-.8', K, 2.7, 2); raamlijst(g, V, 'r.4+1.2 r1 r.4+1 o3.2+3 r.8+.8 h3+2.6 r.4+.8 r1.8', U, K)


def fig_6(g):
    U = 13.; K = box(440, 750, 782.4, 1040); X, Y = [472, 533.6, 595, 656.4, 718, 779.6, 841], [787, 842, 896.4, 950.4, 1005]; R = [[(900, Y[0]), (X[0], Y[0]), (X[0], Y[4]), (900, Y[4])], [(X[0], Y[1]), (900, Y[1])], [(X[0], Y[3]), (900, Y[3])], [(X[0], Y[2]), (X[1], Y[2])], [(X[3], Y[2]), (X[4], Y[2])]]+[[(X[i], Y[0]), (X[i], Y[4])] for i in (1, 3, 4, 6)]+om_as([[(X[i], Y[0]), (X[i], Y[1])] for i in (2, 5)], None, Y[2])
    V = box(466, 781, 960, 1011); los = [(x, y) for x in X for y in Y if not (x in (X[2], X[5]) and y == Y[2])]; B = zolder(g, V, R, 12, U, 'r.4-1.4 k1.8-2 r.4-1 h3.6-4.4 r.6-1 r.4-1.4 r2', K, 5.4, 3, los=los); raamlijst(g, V, 'r.4+1.4 r2 r.4+1.2 o4+4 r.8+1 h4+3.4 r.8+1 k1.6+1.4 r1', U, K)
    # de grote vakken houden een vlak raam met een schildering in het midden
    for q, u, c in B:
        if c.area < 9e3: continue
        x0, y0, x1, y1 = c.bounds; cx, cy = (x0+x1)/2, (y0+y1)/2; a, b = 40, 33.6; e = Polygon([(cx+s*x, cy+t*y) for s, t, o in ((-1, -1, 0), (1, -1, 1), (1, 1, 0), (-1, 1, 1)) for x, y in ([(a, 18.6), (a, b), (24, b)][::1 if not o else -1])]); e = unary_union([box(cx-35.6, cy-29, cx+35.6, cy+29), *om_as([box(cx-a, cy-b, cx-24, cy-18.6)], cx, cy)])
        knip_rand(g, e, 'r.3+1.2 k1.2+.8 r.6 r.3-.8', u, K, HOUT); r = krimp(e, 2.4); g.vlak(r.difference(box(cx-29.6, cy-23.6, cx+29.6, cy+23.6)).intersection(K), u+1.2, 0, HOUT); knip_rand(g, box(cx-29.6, cy-23.6, cx+29.6, cy+23.6), 'r.3-.4 k1-.6', u+1.2, K, HOUT); g.vlak(box(cx-28.6, cy-22.6, cx+28.6, cy+22.6).intersection(K), u+.3, 0, AHORN)


# ---- 7: middenvak met acht zijden tussen vier hoekvakken ----
def fig_7(g):
    X, Y, U = 917.6, 896.6, 11.; P = [(X+s*a, Y+t*b) for s, t, w in ((-1, -1, 0), (1, -1, 1), (1, 1, 0), (-1, 1, 1)) for a, b in (((50.4, 22.8), (24.4, 50.4)) if not w else ((24.4, 50.4), (50.4, 22.8)))]
    R = [box(X-99.8, Y-99, X+99.8, Y+99).exterior, Polygon(P).exterior]+om_as([[(X-24.4, Y-99), (X-24.4, Y-50.4)], [(X-99.8, Y-22.8), (X-50.4, Y-22.8)]], X, Y); V = box(X-104.4, Y-103.6, X+104.4, Y+103.6)
    B = zolder(g, V, R, 9.2, U, 'r.4-1.2 k1.4-1.4 r.3-.8 r.2-.6 r5.2 r.3-1.6 k1.6-1.6 r.4-1 r.6', None, 5.2, 3); raamlijst(g, V, 'r.4+1.4 r1 r.4+1 o2+2 r.8', U)
    for q, u, c in B: stippels(g, c, 4.9, 6.9, 1.9, U-3.8, plat=.8)


# ---- 8: ronde en rechte binten door elkaar ----
def fig_8(g):
    Y, X, U = 1158.6, 243.6, 8.; K = box(80, 1030, 343, 1290); W = om_as([[(101, 1101), (119.4, 1101)], bocht(142.4, 1101, 23, 270, 90, 22), [(165.4, 1101), (201.4, 1101), (201.4, 1135)], bocht(205.4, Y, 24.4, -9.4, -90, 9), [(184, 1062), (184, 1101)], [(142.4, 1124), (142.4, Y)]], X, Y)+om_as([[(201.4, 1118), (2*X-201.4, 1118)]], None, Y)
    W += om_as([[(142.4, Y), (181, Y)]], X)+[box(101, 1062, 2*X-101, 2*Y-1062).exterior]; W += om_as([[(2*X-119.4, 1101), (2*X-101, 1101)]], None, Y)
    V = box(98, 1059.2, 2*X-98, 2*Y-1059.2); nok = om_as([box(138.8, 1055, 146, 1069), box(X-3.6, 1055, X, 1069)], X, Y)+om_as([box(95, Y-3.6, 108, Y+3.6)], X)+om_as([box(202, 1098, 211.6, 1118), box(202, 1118, 211.6, 1131)], X, Y)
    W = om_as(W); G = unary_union([w.buffer(2.9, join_style=2, cap_style=2) for w in W]+nok); cel = [rustig(Polygon(p.exterior), 3).simplify(.03) for p in delen(V.difference(G.buffer(.03, join_style=2))) if p.area > 20 and p.bounds[0] < K.bounds[2]-1]
    vakken(g, V, cel, U, 'r.3-.9 k1.3-1.4 r.3-.7 o2.2-3 r.4-.8', K); raamlijst(g, V, 'r.4+1.2 r.8 r.4+1 o2.8+2.6 r.8+.8 h2.4+2.2 r.4+.7 r.8', U, K)
    for x, y in knooppunten(W): knopje(g, x, y, 2.5, U, 1.8, HOUT, K)


# ---- 9: de zoldering van een kerk in Napels ----
AS_9 = 728.                                                            # de lengteas van de zoldering in 9b
KRUIS_9 = [(645, 1106), (645, 1172), (660, 1172), (660, 1187), (720.6, 1187), (720.6, 1268), (660, 1268), (660, 1283), (645, 1283), (645, 1368)]
M_9 = 1551.                                                            # het midden van het grote vak: hier spiegelt het patroon


def vakken_9():
    """De vakken van 9b, van de eindmuur tot het midden van het grote vak: [(soort, vlak)]."""
    k = Polygon([*KRUIS_9, *[(1207-x, y) for x, y in KRUIS_9[::-1]]]); r = lambda *v: box(*v); schijf_ = lambda q: schijf(541, 1492, q)
    een = [('hoek', Polygon([(486, 1106), (548, 1106), (548, 1157), (533, 1157), (533, 1172), (486, 1172)])), ('hoek', Polygon([(486, 1283), (533, 1283), (533, 1298), (548, 1298), (548, 1368), (486, 1368)])), ('kruis', k), ('zwik', r(486, 1384, 595, 1472).difference(schijf_(50))), ('rond', unary_union([schijf_(37), r(486, 1487, 595, 2*M_9-1487), schijf(541, 2*M_9-1492, 37)]))]
    uit = [(s, max(delen(q), key=lambda d: d.area)) for s, q in een]; uit += [(s, scale(q, -1, 1, origin=(AS_9, 0))) for s, q in uit]
    uit += [('lang', Polygon([(659, 1106), (797, 1106), (797, 1157), (780, 1157), (780, 1172), (676, 1172), (676, 1157), (659, 1157)])), ('lang', Polygon([(676, 1283), (780, 1283), (780, 1298), (797, 1298), (797, 1352), (659, 1352), (659, 1298), (676, 1298)]))]
    n = 2*M_9; uit += [('groot', Polygon([(613, 1384), (659, 1384), (659, 1368), (797, 1368), (797, 1384), (843, 1384), (843, n-1384), (797, n-1384), (797, n-1368), (659, n-1368), (659, n-1384), (613, n-1384)]))]; return uit


L_9 = dict(kruis='r.5-1.6 k3-3.2 r.5-1.2 r11 r.5-2 o3-4 r.5-1.4', hoek='r.5-1.6 k3-3 r.5-1.2 o4.4-5 r.6-1.2 r.5-1.4 k3-2.6 r.5-.8', groot='r.5-1.6 k4-4 r.5-1.4 r12 r.5-2.4 o4-5 r.5-1.6 r1')
L_9['lang'] = L_9['zwik'] = L_9['hoek']; L_9['rond'] = L_9['kruis']
KNOP_9 = [(478, 1098), (556, 1098), (651.6, 1098), (556, 1164), (541, 1179.6), (478, 1179.6), (651.6, 1164.6), (667.6, 1179.6), (478, 1275.6), (541, 1275.6), (556, 1290.6), (651.6, 1290.6), (667.6, 1275.6), (478, 1376), (556, 1376), (604, 1376), (651.6, 1376), (651.6, 1360), (478, 1478), (603, 1478)]


def fig_9b(g):
    U = 22.; K = box(430, 1050, 1026, 1500); C = vakken_9(); V = box(470, 1090, 2*AS_9-470, 1700); soort = {id(q): s for s, q in C}; B = vakken(g, V, [q for _, q in C], U, None, K, HOUT, AHORN, lambda c: L_9[soort[id(c)]], 9)
    for a in range(-80, 81, 20):                                        # de klosjes straalsgewijs om het ronde vak
        for X in (541, 2*AS_9-541): m, n = math.sin(math.radians(a)), -math.cos(math.radians(a)); [g.vlak([(X+m*r+n*h, 1492+n*r-m*h) for r, h in ((r1, -h), (r1, h), (r0, h), (r0, -h))], U+z, -8, HOUT) for r0, r1, h, z in ((24, 32.8, 2.2, -1.6), (25.4, 30, 1.3, -.4))]
    for s, q in C:
        if s in ('kruis', 'groot'): consoles(g, q, U-6, K, 4.4 if s != 'groot' else 5.4, 9.4 if s != 'groot' else 10.4, 17.4)
    for i in (0, 1):
        for x, y in [*KNOP_9, *([(AS_9, 1098), (AS_9, 1179.6), (AS_9, 1275.6), (AS_9, 1360)] if not i else [])]: g.knop(2*AS_9-x if i else x, y, 5.6, [(0, .4), (.4, 2), (1.8, 2.6), (2.8, 1.4), (3.2, .9), (3.6, 2.4), (4.6, 3.4), (5.6, 3.8)], U, HOUT)
    sier_9(g, B, soort, K, U)
    # de geschubde banden om het eerste hoekvak
    for a, b in (((478, 1098), (556, 1098)), ((556, 1098), (603, 1098)), ((478, 1098), (478, 1179.6)), ((478, 1179.6), (478, 1232)), ((556, 1098), (556, 1164)), ((478, 1179.6), (541, 1179.6))): schubben(g, a, b, U)
    # de rand langs de muur met panelen en dubbele klossen
    knip_rand(g, V, 'r.6+1.6 k2.4+2 r.6+1 o4+3.4 r.4+1', U, K, HOUT, 9, 0); W = U+9; r0 = V.buffer(8, join_style=2); rand = r0.buffer(32, join_style=2).difference(r0.buffer(-.3, join_style=2)); X = [478, 556, 651.6, AS_9, 2*AS_9-651.6, 2*AS_9-556, 978]; Y = [1098, 1179.6, 1275.6, 1376, 1478]; P = [box(438, 1058, 464, 1083)]
    P += [box(a+13, 1058, b-13, 1077.6) for a, b in zip(X, X[1:])]+[scale(P[0], -1, 1, origin=(AS_9, 0))]; P += [q for a, b in zip(Y, [*Y[1:], 1560]) for q in om_as([box(438, a+13, 457.6, b-13)], AS_9)]; Bp = vakken(g, rand, P, W, 'r.4-1.4 k1.6-2.4 r.4-1.2', K, HOUT, AHORN, None, 9)
    for x in X: klos(g, x, 1066, W, 0)
    for y in Y: [klos(g, x, y, W, 1) for x in (446, 2*AS_9-446)]
    for q, u, c in Bp:
        x0, y0, x1, y1 = c.bounds
        if x0 < 640 and y1 < 1086 or x0 < 460 and y1 < 1265 and y0 > 1090: snijwerk(g, f'9r{round(x0)}_{round(y0)}', [round(e) for e in c.bounds], u, krimp(q, .4), 1.8, 1.4, 1, .5)


def consoles(g, q, u, K, a, b, steek):
    """Klosjes op de vlakke band rondom een vak, tussen a en b van de rand, met een kleiner blokje op de kop."""
    P = [tuple(c) for c in orient(q).exterior.coords]
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        l = math.dist((x0, y0), (x1, y1))
        ex, ey = (x1-x0)/l, (y1-y0)/l; e0, e1 = (b+8.4 if q.buffer(-.5).contains(Point(x-ey*2+s*ex*2, y+ex*2+s*ey*2)) and not q.contains(Point(x-ey*2-s*ex*2, y+ex*2-s*ey*2)) else 5 for x, y, s in ((x0, y0, 1), (x1, y1, -1))); n = round((l-e0-e1)/steek)+1 if l > 30 else 0
        for i in range(n):
            t = (e0+(l-e0-e1)*i/max(1, n-1))/l; x, y = x0+(x1-x0)*t, y0+(y1-y0)*t; w = lambda d, e, h: g.vlak([(x+ex*s-ey*d_, y+ey*s+ex*d_) for s, d_ in ((-h, d), (h, d), (h, e), (-h, e))], u+(4.4 if h > 2 else 5.6), 2-u, HOUT)
            if K.buffer(-6).contains(Point(x-ey*b, y+ex*b)) and q.contains(Point(x-ey*b, y+ex*b)): w(a+.2, b+4, 2.6); w(a+3, b+2.4, 1.6)


def klos(g, x, y, W, staand):
    """Een paar klossen op de rand langs de muur, met een groef ertussen."""
    for s in (-1, 1):
        r = lambda a, b, h: g.vlak((x+s*4-a, y-b, x+s*4+a, y+b) if staand else (x-b, y+s*5-a, x+b, y+s*5+a), W+h, 4, HOUT)
        r(3.2, 5.4, 3.4); r(2, 4, 4.6)
    for s in (-1, 1): g.vlak((x-10.6, y+s*8.4-1.6, x+10.6, y+s*8.4+1.6) if staand else (x+s*8.4-1.6, y-12, x+s*8.4+1.6, y+12), W+1.8, 4, HOUT)


def schubben(g, a, b, U):
    """Een band van schuine blaadjes aan weerszijden van een middennerf."""
    l = math.dist(a, b)-13; n = round(l/4.2); ex, ey = (b[0]-a[0])/(l+13), (b[1]-a[1])/(l+13); d = math.degrees(math.atan2(ex, -ey))
    for i in range(n):
        t = 6.5+l*(i+.5)/n; x, y = a[0]+ex*t, a[1]+ey*t
        for s in (-1, 1): bol(g, x-ey*s*3.4, y+ex*s*3.4, 1.5, 4.4, hoog=1.8, uit=U-.2, mat=HOUT, draai=d+s*52, punt=1)


def sier_9(g, B, soort, K, U):
    """De voorstellingen en het loofwerk op de bodems van de vakken."""
    for q, u, c in B:
        s = soort[id(c)]; r = q.intersection(K); e = [round(v) for v in r.bounds]
        if s == 'hoek': snijwerk(g, f'9{s[0]}{e[0]}_{e[1]}', e, u, krimp(q, 1.6), 2.4, 2, 1, .5)
        elif s == 'kruis':                                             # loofwerk om een rozet met acht bladen, en een knop in het einde van elke arm
            x, y = c.centroid.x, 1227.4; o = None if x < AS_9 else AS_9; k = [(603.5, 1130.6), (603.5, 1343.4), (510.4, y), (696.6, y)]; q = q if o is None else scale(q, -1, 1, origin=(o, 0))
            snijwerk(g, '9k', [round(v) for v in q.bounds], u, krimp(q, 2.2).difference(unary_union([schijf(603.5, y, 25), *[schijf(*p, 6) for p in k]])), 3.4, 1.8, 1, .5, om=o, aan=.3); [g.knop(p[0] if o is None else 2*o-p[0], p[1], 5.4, 'r.4+1.4 k2+1.4 r.6-.8 k2.2+2', u, HOUT) for p in k]
            ster(g, x, y, 25, lambda r, a: np.maximum.reduce([kom(r, [(0, 7), (2.6, 6.4), (3.2, 4), (10, 3.6), (11.4, 1.6), (12.4, .5), (12.5, 0)]), bladen(r, a, 12, 3, 11.4, 5.4, .84, 0, .5), bladen(r, a, 8, 9, 24.6, 3.4, .46, 0, .75), bladen(r, a, 8, 9, 19, 2.4, .5, math.pi/8, .7)]), u)
        elif s in ('lang', 'zwik'): beeldwerk(g.b, g.H, g.k, (e[0]+1, e[1]+1, e[2]-1, e[3]-1), u, 6, .7, 110, 3.4, AHORN, krimp(q, 1).intersection(K))
        elif s == 'rond': snijwerk(g, f'9o{e[0]}', e, u, krimp(q, 1).intersection(K), 3, 2, 1, .5)
    # het grote vak: een getrapt raam om de schildering
    p = Polygon([(650, 1424), (697, 1424), (697, 1404), (757, 1404), (757, 1424), (806, 1424), (806, 1700), (650, 1700)]); u = next(u for q, u, c in B if soort[id(c)] == 'groot'); knip_rand(g, p, 'r.5+2 k2+1.4 r1.4 r.5-1 o3.4-3 r.4-1', u, K, HOUT); q = krimp(p, 8.2); g.vlak(q.intersection(K), u-1.2, 9, AHORN)
    beeldwerk(g.b, g.H, g.k, (660, 1414, 796, 1499), u-1.2, 8, .7, 110, 3.6, AHORN, krimp(q, 1).intersection(K))


def fig_9a(g):
    U, k = 5.6, 1/4.15; Y = 1388.4; K = box(88.6, 1315, 418, 1462.4); X1, X2 = 211.6, 365.; zet_ = lambda q, X, s=1: affine_transform(q, [0, s*k, k, 0, X-s*k*M_9, Y-k*AS_9])
    C = vakken_9(); cel = [zet_(q, X1) for s, q in C]+[zet_(q, X1, -1) for s, q in C if s not in ('rond', 'groot')]+[zet_(q, X2) for s, q in C if s == 'zwik']+[zet_(q, X2, -1) for s, q in C if s in ('zwik', 'hoek', 'kruis', 'lang')]+[zet_(q, X2) for s, q in C if s == 'rond']
    ei = lambda a, b: Polygon([(X2+a*math.cos(t), Y+b*math.sin(t)) for t in np.linspace(0, 2*math.pi, 73)[:-1]]); ei_ = ei(35.6, 22.6); punt = [d for d in delen(box(X2-34, Y-26.4, X2+34, Y+26.4).difference(ei(41, 26.6))) if d.area > 20]; V = box(100.4, 1326-1.6, 700, 2*Y-1324.4)
    G = 'r.2-.6 k.9-1 r.2-.5 r1.4 r.2-.6 o1-1.2 r.3-.5'; H_ = 'r.2-.6 k.9-1 r.2-.5 o1.2-1.6 r.3-.5'; soorten = [s for s, _ in C]+[s for s, _ in C if s not in ('rond', 'groot')]+['zwik', 'zwik']+[s for s, _ in C if s in ('zwik', 'hoek', 'kruis', 'lang')]+['rond', 'rond']; S_ = {id(q): s for q, s in zip(cel, soorten)}
    cel = [c for c in cel if c.bounds[0] < K.bounds[2]-2]; B = vakken(g, V, [*cel, ei_, *punt], U, G, K, HOUT, AHORN, lambda c: H_ if S_.get(id(c)) in ('hoek', 'zwik', 'lang') else 'r.2-.6 k.8-1.4' if c in punt else None, 4)
    u = next(u for q, u, c in B if S_.get(id(c)) == 'groot'); p = unary_union([box(186, 1371.4, 2*X1-186, 2*Y-1371.4), box(181, 1381.4, 2*X1-181, 2*Y-1381.4)]); rand_(g, p, 'r.2+1 k1+.6 r.3-1 k.8-.8', u, 1, HOUT)
    R = sorted({(round(x, 1), round(y, 1)) for x, y in [(X1+s*k*(b-M_9), Y+t*k*(a-AS_9)) for s in (-1, 1) for t in (-1, 1) for a, b in [*KNOP_9, (AS_9, 1098), (AS_9, 1179.6), (AS_9, 1275.6)]]+[(X2-k*(b-M_9)*s, Y+t*k*(a-AS_9)) for s in (-1, 1) for t in (-1, 1) for a, b in KNOP_9[-2:]]+[(X2+37.6*math.cos(a), Y+24.6*math.sin(a)) for a in np.linspace(0, 2*math.pi, 13)[:-1]]})
    for x, y in R: knopje(g, x, y, 1.5, U, 1.1, HOUT, K)
    # de rand langs de muur, met een klos bij elke knop
    knip_rand(g, V, 'r.2+.6 k.8+.7 r.2+.4 r.8', U, K, HOUT, 4, 0); r0 = V.buffer(2, join_style=2); glad(g, lambda: g.vlak(r0.buffer(11, join_style=2).difference(r0.buffer(-.3, join_style=2)).intersection(K), U+1.7, 4, HOUT)); Q = V.buffer(2.6, join_style=2)
    boven = sorted({x for x, y in R if abs(y-(Y-k*250)) < 1}); links = sorted({y for x, y in R if abs(x-(X1-k*(M_9-1098))) < 1})
    for x in boven: [g.vlak(box(x+s*1.8-1, min(a, b), x+s*1.8+1, max(a, b)).intersection(K), U+2.8, 3, HOUT) for s in (-1, 1) for a, b in ((Q.bounds[1]-6.4, Q.bounds[1]), (Q.bounds[3], Q.bounds[3]+6.4))]
    for y in links: [g.vlak((90, y+s*1.8-1, Q.bounds[0], y+s*1.8+1), U+2.8, 3, HOUT) for s in (-1, 1)]


@blad(B_71, 'Vakzolderingen van de Italiaanse renaissance', (12, -58), 1568, ligt=-1)
def _(b, H):
    g = Gevel(b, H, B_71)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_4a, fig_4b, fig_5, fig_6, fig_7, fig_8, fig_9a, fig_9b): f(g)
