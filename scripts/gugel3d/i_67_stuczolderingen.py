"""Gugel, plaat II.12: stuczolderingen met ribben. Zes plafonds van onderen gezien, met bij het derde en het zesde de doorsneden van lijsten, ribben en rozetten.
De hoogten van kroonlijst, perklijst, ribben en middelrozet zijn die van 3b tot en met 3e en van de doorsnede naast 6; de kleuren van het schilderwerk zijn een eigen keuze."""
from i_59_verschillende_vloeren import *
from shapely.ops import polygonize

B_67 = '101L'
RIB_67 = 'k1.3-1.2 r1.4 o2.6-3 r1-1.2'


# ---- Bouwstenen voor zolderingen ----
def net_67(lijnen, veld=None):
    """De vakken tussen een net van hartlijnen."""
    L = unary_union([w if hasattr(w, 'geom_type') else LineString(w) for w in lijnen]); return [p for p in polygonize(L) if p.area > 4 and (veld is None or p.representative_point().within(veld) or p.intersection(veld).area > 4)]


def krimp(p, d): return p.buffer(-d, join_style=2, mitre_limit=12)


def ronding(cx, cy, r, a0=0, a1=360, n=None):
    """Punten van een cirkelboog in graden, met de klok mee vanaf boven."""
    n = n or max(6, int(abs(a1-a0)/360*max(36, min(96, r*2.4)))); return [(cx+r*math.sin(math.radians(a0+(a1-a0)*i/n)), cy-r*math.cos(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]


def schijf(cx, cy, r): return Polygon(ronding(cx, cy, r)[:-1])


def rustig(p, w):
    """De omtrek zonder de korte stukjes van een boog vlak naast een hoek, waar een lijst van w breed in verstek geen plaats voor heeft."""
    P = [tuple(q) for q in p.exterior.coords][:-1]; s = 1 if p.exterior.is_ccw else -1; n = len(P); r = [math.atan2(P[(i+1) % n][1]-P[i][1], P[(i+1) % n][0]-P[i][0]) for i in range(n)]; k = [s*((r[i]-r[i-1]+math.pi) % (2*math.pi)-math.pi) for i in range(n)]; weg = set()
    for i in range(n):
        if k[i] < .5: continue
        d = w*math.tan(min(k[i], 3.)/2)*1.2+.3
        for e in (1, -1):
            j = (i+e) % n
            while math.dist(P[i], P[j]) < d and abs(k[j]) < .5 and len(weg) < n-4: weg.add(j); j = (j+e) % n
    return Polygon([q for i, q in enumerate(P) if i not in weg])


def zoom(g, p, L, U, knip=None, mat=WIT):
    """De lijst langs de binnenrand van een vak; geeft het vlak binnen de lijst en de hoogte ervan."""
    q = leden(L) if isinstance(L, str) else L; p = rustig(Polygon(p.exterior), q[-1][0]); w = q[-1][0]; d = min([w+1, *[r for r in wijk(p) if r > .25]])
    if d < w-.25:                                                     # een kort stuk van de omtrek loopt binnen de lijst dood: daar begint de rest van de lijst met een hoek minder
        k = float(np.interp(d, [u for u, _ in q], [v for _, v in q])); knip_rand(g, p, [e for e in q if e[0] < d-.01]+[(d, k)], U, knip, mat); r = max(delen(krimp(p, d+.02)), key=lambda e: e.area); r = Polygon([a for a, b in zip(r.exterior.coords, r.exterior.coords[1:]) if math.dist(a, b) > .3])
        return zoom(g, r, [(0, 0), *[(u-d, v-k) for u, v in q if u > d+.01]], U+k, knip, mat)
    knip_rand(g, p, q, U, knip, mat); return krimp(p, w), U+q[-1][1]


def wijk(p):
    """Hoe ver elke zijde van een veelhoek naar binnen kan schuiven voor hij tot niets krimpt."""
    P = [tuple(q) for q in p.exterior.coords][:-1]; s = 1 if p.exterior.is_ccw else -1; n = len(P); r = [math.atan2(P[(i+1) % n][1]-P[i][1], P[(i+1) % n][0]-P[i][0]) for i in range(n)]; t = [math.tan(max(-1.5, min(1.5, s*((r[i]-r[i-1]+math.pi) % (2*math.pi)-math.pi)/2))) for i in range(n)]
    return [math.dist(P[i], P[(i+1) % n])/(t[i]+t[(i+1) % n]) for i in range(n) if t[i]+t[(i+1) % n] > .02]


def vloer(g, p, U, gaten=(), knip=None, mat=WIT, diep=9, over=.3):
    """Het vlak tussen de lijsten, dat een fractie onder de lijst doorloopt."""
    q = p.buffer(over, join_style=2, mitre_limit=12); q = q.difference(unary_union([krimp(e, .3) if e.area > 9 else e for e in gaten])) if gaten else q; g.vlak(q if knip is None else q.intersection(knip), U, diep, mat)


def ribbenveld(g, veld, vakken, L, U, knip=None, mat=WIT, diep=9):
    """Een net van ribben: het bovenvlak `U` boven de zoldering, en langs elk vak de lijst `L` naar beneden. Geeft de bodems van de vakken."""
    v = g.vorm(veld); vakken = [rustig(Polygon(p.exterior), leden(L)[-1][0]) for p in vakken]; glad(g, lambda: g.vlak((v if knip is None else v.intersection(knip)).difference(unary_union(vakken)), U, diep, mat)); return [zoom(g, p, L, U, knip, mat) for p in vakken]


def verf(g, p, U, mat=BL, dik=.5):
    """Schilderwerk: een dunne laag op het vlak U."""
    for e in delen(p): e.area > .4 and g.vlak(e.simplify(.05), U+dik, -U+.1 if U < 0 else 0, mat, klein=.4)


def bandje(p, a, b): return krimp(p, a).difference(krimp(p, b))


def schilder(g, naam, vak, U, binnen=None, mat=BL, bron=None, dik=.5, niveau=.5, klein=.6, wit=0, aan=0.):
    """Geschilderd ornament, nagetrokken uit de plaat: de donkere vormen (of met `wit` de lichte) als een dunne laag."""
    q = unary_union(lijnwerk(bron or B_67, naam, vak, niveau, klein, 0., .07, .15)); q = box(*vak).difference(q) if wit else q; q = q.buffer(aan) if aan else q; q = q if binnen is None else q.intersection(binnen); D = [d for d in delen(q) if d.area > klein]
    if D: glad(g, lambda: [plaatje(g, e, dik+.4, U+dik/2-.2, mat) for d in D for e in stukken_(d)])


def straalveld(g, x, y, R, f, U, cel=.5, mat=WIT, glad_=.3, knip=None, steil=6):
    """Een rozet als hoogteveld: f(r, a) geeft de hoogte op afstand r en hoek a (radialen, met de klok mee vanaf boven)."""
    k = Klei((x-R-cel, y-R-cel, x+R+cel, y+R+cel), cel); r, a = np.hypot(k.X-x, k.Y-y), np.arctan2(k.X-x, y-k.Y); k.h = np.where(r < R, np.maximum(f(r, a), .4), 0)
    if knip is not None: k.beperk(knip)
    k.klaar(g, U, mat, glad_, None, 1, steil)


def kom(r, P):
    """De omwenteling: hoogte uit de punten [(straal, hoogte), …]."""
    return np.interp(r, [p[0] for p in P], [p[1] for p in P])


def bladen(r, a, n, r0, r1, h, b=.86, draai=0., kop=.3, hol=0):
    """n ronde of holle blaadjes tussen de stralen r0 en r1, met een ronde kop over het laatste deel `kop`; de waarde is de extra hoogte."""
    s = 2*math.pi/n; t = (r-r0)/(r1-r0); w = np.abs(((a-draai)/s+.5) % 1-.5)*2/b; k = np.where(t > 1-kop, np.sqrt(np.clip(1-((t-1+kop)/kop)**2, 0, 1)), 1.); q = np.where((t > 0) & (t < 1) & (k > 0), 1-(w/np.maximum(k, .05))**2, -1.); v = np.clip(q, 0, 1)
    return np.where(q > 0, h*(np.sqrt(v) if not hol else 1-.9*np.sqrt(v)), 0)


def knoop(g, x, y, r, U, h=3.4, mat=WIT, half=0):
    """Een gedraaide knop op de kruising van ribben: een ring met een bol hart; half -1 laat alleen de linkerhelft staan, 2 de rechterhelft."""
    q = [(0, 0), (0, h*.42), (r*.1, h*.55), (r*.24, h*.6), (r*.34, h*.5), (r*.42, h*.36), (r*.48, h*.36), (r*.52, h*.62), (r*.62, h*.84), (r*.78, h*.97), (r, h)]
    if not half: g.knop(x, y, r, q, U, mat); return
    g.zet(mat, 7, round(x, 1), round(g.H-y, 1), [round(v, 1) for e in [(r, 2), *[(max(0, r-u), -U-v) for u, v in q], (0, 2)] for v in e], 0, 0, half)


# ---- 1: ruitvormig net van ribben ----
def rozet_1(g, x, y, U, knip=None):
    f = lambda r, a: np.maximum(kom(r, [(0, 5.6), (2.6, 5.2), (4.4, 3.6), (5.2, 2.2), (6.4, 2.2), (15, 1.2), (16.6, 1.2), (16.8, 2.6), (18.4, 3), (19.4, 1.4)]), bladen(r, a, 16, 6.2, 16.2, 1.7, .8)+kom(r, [(0, 0), (6, 0), (6.2, 2.4), (16, 1.6), (16.2, 0)])*(bladen(r, a, 16, 6.2, 16.2, 1, .8) > 0)); straalveld(g, x, y, 19.4, f, U, .5, knip=knip)


def fig_1(g):
    X = 474.4; x0, y0, dx, dy = 145.2, 188.7, 82.1, 82.8; K = box(60, 100, X, 610); P = box(x0, y0, x0+8*dx, y0+4*dy); N_ = lambda i, j: (x0+i*dx, y0+j*dy); U = 5.4
    L = [P.exterior]+[LineString([N_(k, 0), N_(k+4, 4)]).intersection(P) for k in range(-4, 9, 2)]+[LineString([N_(k+4, 0), N_(k, 4)]).intersection(P) for k in range(-4, 9, 2)]
    V = [krimp(p, 2.1) for p in net_67([w for w in L if w.length > 1]) if p.bounds[0] < X-9]; buiten = P.buffer(2.1, join_style=2); ribbenveld(g, buiten, V, RIB_67, U, K)
    vloer(g, krimp(P, 3).intersection(K), 0)
    # de perklijst om het net, de vlakke rand en de kroonlijst langs de muren
    rand_k = lambda p, L, U: knip_rand(g, p, L, U, K, WIT, 2, 0); rand_k(buiten, 'k1.3-1.2 r.8 r1.2-.6 r5.6 o3.4+2.6 r.6+.8 t3+.8 r.4 o4-2.4 r1.2-1 r2 h3.4-2.6 r1-1', U)
    A = P.buffer(29.5, join_style=2); B = P.buffer(58.7, join_style=2); vloer(g, B.difference(krimp(A, 1)), 0, (), K); rand_k(B, 'r.6+1.2 o4+3.4 r1+.8 h4+3.6 r1+1 k3+2 r.6+.6', 0)
    # knoppen op de kruisingen en rozetten in de vakken
    for i in range(5):
        for j in range(5):
            x, y = N_(i, j)
            if (i+j) % 2 == 0 and i < 4: knoop(g, x, y, 7, U-.6, 4.4)
            elif (i+j) % 2 == 0: knoop(g, X, y, 7, U-.6, 4.4, half=-1)
            elif 0 < i and 0 < j < 4: rozet_1(g, x, y, 0, K if i == 4 else None)
    # het schilderwerk in de hoek: strepen langs de ribben, lofwerk en de rand
    for x, y in ((226, 215), (160, 271), (308, 260)):
        p = next(q for q in V if q.contains(Point(x, y))); verf(g, bandje(p, 9.4, 12), 0, BR); verf(g, bandje(p, 15.6, 17.6), 0, BL)
        b = p.bounds; q = krimp(p, 18.4); schilder(g, f'1v{x}', [round(v) for v in b], 0, q.difference(Point(308.4, 271.4).buffer(20.4)))
    schilder(g, '1r', [88, 132, 241, 156], 0); schilder(g, '1l', [88, 156.5, 111.6, 287], 0)


# ---- 2: ribben die zich uit het midden ontwikkelen ----
def fig_2(g):
    X, Y = 474.6, 354.3; K = box(X, 100, 830, 610); U = 5.4; M = lambda p: [p, [(x, 2*Y-y) for x, y in p]]; x1, y1 = 761.8, 171.5
    a, b, c, d, e, m, n = (528, 225), (603, 225), (657, y1), (709.4, 224), (x1, y1), (603, 301), (709.4, 302); t = [(X+39.5*math.sin(math.radians(w)), Y-39.5*math.cos(math.radians(w))) for w in (22.5, 67.5)]
    H = [q for p in ([(X, y1), a, b, c, d, e], [a, t[0]], [b, m, t[1]], [m, (657, Y)], [(657, Y), n, d], [n, (x1, Y)]) for q in M(p)]; ring = LineString(ronding(X, Y, 39.5, n=96)); P = box(2*X-x1, y1, x1, 2*Y-y1)
    L = [LineString(p) for p in H]; L += [scale(w, -1, 1, origin=(X, Y)) for w in L]; L = [w.difference(schijf(X, Y, 39.4)) for w in L]; V = [krimp(p, 1.9) for p in net_67([*L, ring, P.exterior])]
    V = [v for v in V if v.bounds[2] > X+3]; buiten = P.buffer(1.9, join_style=2); ribbenveld(g, buiten, V, 'k1.2-1.2 r1 o2-3 r.8-1.2', U, K); vloer(g, box(X, y1+3, x1-3, 2*Y-y1-3), 0)
    rand_k = lambda p, L, U: knip_rand(g, p, L, U, K, WIT, 2, 0); rand_k(buiten, 'k1.2-1.2 r1 o2-2.6 r3.2 r.6-1.6', U); A = P.buffer(9.6, join_style=2); B = P.buffer(20.6, join_style=2); vloer(g, B.difference(krimp(A, 1)), 0, (), K)
    rand_k(B, 'r.6+1.2 o3.6+2.6 r.8+.8 h3.6+3 r1+1 t3+1 r1 o4.4+2.6 r1.2+1 r8.6 r.6+1 k3+2.4 r.8+.8 r2.6', 0)
    for p in (a, b, c, d, e, m, n, *t, (657, Y), (x1, Y)):
        for y in {round(p[1], 1), round(2*Y-p[1], 1)}: knoop(g, p[0], y, 4.6, U-.6, 3.4)
    # in de bovenste helft zijn de ribben met gekleurde strepen bezoomd
    for v in V: v.distance(Point(X, Y)) > 5 and verf(g, bandje(v, 6.4, 10.2).intersection(box(X+.2, 100, 830, Y+2)), 0, RO)
    middelrozet_2(g, X, Y, K)


def middelrozet_2(g, X, Y, K):
    """De halve middelrozet: een bladrand, een tandlijst en een kom met acht bladen om een bol hart."""
    P = [(0, 7), (2.4, 6.6), (4, 5), (4.6, 3), (15.4, 1.4), (16.4, 1.6), (16.6, 4.4), (18.4, 4.6), (19, 2.6), (19.4, 2.4), (25, 2.8), (25.4, 1.8), (26, 1.4), (31.4, 1), (31.6, 2.6), (33.4, 2.6)]
    f = lambda r, a: kom(r, P)+bladen(r, a, 8, 4.6, 15.6, 3, .9, 0, .55)+bladen(r, a, 40, 19.4, 25, 1.4, .7, 0, .2)+bladen(r, a, 20, 26, 31.4, 2.2, .85, 0, .6); straalveld(g, X, Y, 33.6, f, 0, .4, knip=K)


# ---- 3: plafond met een rijk omlijst middenvak ----
def in_vlak(g, x, y, X, Y, graden, doe):
    """Teken iets om het punt (x, y) en zet het gedraaid (met de klok mee) om (X, Y) in het vlak van de zoldering."""
    w = Bouw(); w.X = 9e3; doe(Gevel(w, g.H)); a = -math.radians(graden); c, s = math.cos(a), math.sin(a); z, Z = g.H-y, g.H-Y
    if w.d: g.b.d.append({'g': w.d, 'm': [round(c, 5), 0, round(-s, 5), round(X-c*x+s*z, 2), 0, 1, 0, 0, round(s, 5), 0, round(c, 5), round(Z-s*x-c*z, 2)]})


def opzij_(g, cx, cy, X, Y, u, doe):
    """Teken een stuk zoldering van onderen en zet het waterpas, van opzij gezien: het punt (cx, cy) komt op X, het vlak van de zoldering op de hoogte Y, met cy op diepte u; wat lager op de plaat staat ligt verder naar achteren."""
    w = Bouw(); w.X = 9e3; doe(Gevel(w, g.H)); g.b.d.append({'g': w.d, 'm': [1, 0, 0, round(X-cx, 2), 0, 0, -1, round(g.H-cy-u, 2), 0, 1, 0, round(g.H-Y, 2)]})


def snijvlak(g, tekst, uit, diep=-1, mat=WIT, dik=2.4):
    """Een doorsnede: het gesneden vlak als een dunne grijze plak, met daarachter het lichaam zelf tot `diep` achter het muurvlak."""
    v = g.vorm(tekst); g.vlak(v, uit, dik-uit, BETON); diep > dik-uit and g.vlak(v, uit-dik, diep, mat); return v


def noot(x0, y0, x1, y1, l=0, r=0, b=0, o=0, h=10.5):
    """Een rechthoek met in het midden van de zijden een inham van l, r, b (boven) of o (onder) diep."""
    c, m = (x0+x1)/2, (y0+y1)/2; q = box(x0, y0, x1, y1)
    for d, v in ((l, (x0-9, m-h, x0+l, m+h)), (r, (x1-r, m-h, x1+9, m+h)), (b, (c-h, y0-9, c+h, y0+b)), (o, (c-h, y1-o, c+h, y1+9))): q = q.difference(box(*v)) if d else q
    return q


def oren(x0, y0, x1, y1, welke='abcd', d=2.6, b=6.4):
    """Een rechthoek met oren op de hoeken: a linksboven, b rechtsboven, c rechtsonder, d linksonder."""
    P = dict(a=(x0, y0, 1, 1), b=(x1, y0, -1, 1), c=(x1, y1, -1, -1), d=(x0, y1, 1, -1)); return unary_union([box(x0, y0, x1, y1), *[box(*sorted((x-i*d, x+i*(b-d)))[:1], min(y-j*d, y+j*(b-d)), max(x-i*d, x+i*(b-d)), max(y-j*d, y+j*(b-d))) for x, y, i, j in (P[k] for k in welke)]])


def sleutelrand(n, kort, P, b):
    """Een meander van n sleutels: P(s, h) geeft het punt op s (0 tot 1 langs de rand) en h (0 tot 1 dwars erop); b is de breedte van de band."""
    W = [LineString([P((k+s)/n, h) for s, h in ((1, 0), (0, 0), (0, 1), (.74, 1), (.74, kort), (.36, kort), (.36, .66))]) for k in range(n)]; return unary_union([w.buffer(b/2, cap_style=3, join_style=2) for w in W]).buffer(.02, join_style=2)


C_3 = (439.3, 878.)
KNOP_3 = [(0, 16.6), (3.4, 16.6), (4.6, 14), (5, 11), (5.4, 9), (4.2, 8.4), (3.6, 7)]


def rozet_3a(r, a):
    """Het middelrozet van figuur 3a, met de hoogten van 3c: twee ringen, een kom met groeven, acht palmetten en een meander."""
    P = [(0, 7), (3.4, 6.4), (6, 4), (8.7, 3), (12.2, 3.4), (12.8, 8), (13.6, 8.4), (14.8, 8), (15.2, 4), (16, 3.6), (17, 5.2), (23, 4.6), (27, 3), (28, 3), (28.4, 6.2), (29.4, 6.8), (30.6, 6.2), (31, 2.8), (33, 2.2), (47.6, 2.2), (47.8, 3.4), (49, 3.4), (49.2, 2.4), (57.6, 2.2), (57.8, 3.2), (59, 3.2), (59.4, 2), (62, 1.6), (62.2, .4)]
    h = kom(r, P)+bladen(r, a, 16, 5.6, 12.4, 1.6, .8)+bladen(r, a, 30, 15.4, 27.8, 1.5, .84, 0, .16); d = 2*math.pi/8; b = (a+d/2) % d-d/2; u, v = r*np.sin(b), r*np.cos(b)-34.2; p, f = np.hypot(u, v), np.arctan2(u, v); L = 13.2-2.6*(f/1.9)**2
    w = np.abs((f/.43+.5) % 1-.5)*2; k = np.clip((L-p)/2.6, 0, 1); lob = np.where((p > 1.6) & (p < L) & (np.abs(f) < 1.93), 2.3*np.sqrt(np.clip(1-(w/.84)**2, 0, 1))*np.sqrt(k)*np.clip(p/5, .4, 1), 0); hart = 3*np.clip(1-(u/2.4)**2-((v+.4)/2.8)**2, 0, 1)**.5
    e = r*np.sin(np.abs(b)-d/2); rank = np.maximum(2.4*np.clip(1-(e/1.5)**2-((r-43)/3.6)**2, 0, 1)**.5, 2*np.clip(1-((np.abs(e)-2-(r-40)*.35)/1.1)**2-((r-41.4)/2.6)**2, 0, 1)**.5)
    return h+np.where((r > 31) & (r < 47.6), np.maximum(np.maximum(lob, hart), rank), 0)


def fig_3a(g):
    cx, cy = C_3; U = 4.4; L = 'r.4-.8 k1.2-1.1 r.6 o1.9-2'; A = 'r.4-.6 k1.5-1'; D = 'r.4-.5 o2.8-1.7 r.4-.4'; ro = (398.4, 698); rk = (159.3, cy)
    om = lambda p: [scale(p, i, j, origin=(cx, cy)) for i in (1, -1) for j in (1, -1)]; twee = lambda p, i: [p, scale(p, 1-2*i, 2*i-1, origin=(cx, cy))]
    vakken = []                                                     # (vak, paneel met oren, het verdiepte paneel)
    vakken += [(a, b, c) for a, b, c in zip(om(noot(127.4, 665.5, 190.6, 730, 6.4, 6.4, 6.4, 6.4)), om(oren(139, 678.4, 179, 717.6)), om(box(142.6, 682, 175.4, 714)))]
    vakken += list(zip(om(noot(199.6, 665.5, 398, 730, 6.4).difference(schijf(*ro, 45.6))), om(oren(212.6, 678.6, 398, 717.4, 'ad').difference(schijf(*ro, 54.6))), om(box(216.4, 682.2, 398, 713.8).difference(schijf(*ro, 58)))))
    vakken += list(zip(om(schijf(*ro, 34).intersection(box(300, 600, ro[0], 800)).difference(box(392, 687.5, 410, 708.5))), om(schijf(*ro, 28.4).intersection(box(300, 600, 389.8, 800))), om(schijf(*ro, 25.6).intersection(box(300, 600, 387, 800)))))
    vakken += list(zip(twee(noot(408, 665.5, 470.6, 730, 6.4, 6.4, 6.4, 6.4), 0), twee(box(418.6, 676, 460, 719.6), 0), twee(box(421.6, 679, 457, 716.6), 0)))
    e = schijf(*rk, 44.6); vakken += list(zip(om(noot(127.4, 738.2, 190.6, 900, 0, 0, 6.4).difference(e).intersection(box(0, 0, 300, cy))), om(oren(139, 751.4, 179.6, 870, 'ab').difference(schijf(*rk, 51)).intersection(box(0, 0, 300, 850))), om(box(142.6, 755, 176, 870).difference(schijf(*rk, 55)).intersection(box(0, 0, 300, 850)))))
    vakken = [v for v in vakken]; rond = [schijf(rk[0], cy, 31.8), schijf(2*cx-rk[0], cy, 31.8)]; mid = box(199.6, 738.2, 2*cx-199.6, 2*cy-738.2); veld = box(119.6, 658.4, 2*cx-119.6, 2*cy-658.4)
    F = ribbenveld(g, veld, [v[0] for v in vakken]+rond+[mid], L, U)
    for n, ((p, u), (_, E, R)) in enumerate(zip(F, vakken)):
        glad(g, lambda: vloer(g, p, u, [E])); q, w = zoom(g, E, A, u); glad(g, lambda: vloer(g, q, w, [R])); q, w = zoom(g, R, D, w); vloer(g, q, w); verf(g, krimp(q, 1.4), w, RO if n < 4 else BL, .3)
        if n in (1, 5, 9, 15): schilder(g, f'3v{n}', [round(v) for v in R.bounds], w, krimp(q, 2.6 if n != 9 else 1.6), WIT, dik=.8, wit=1)
    for p, u in F[len(vakken):-1]: vloer(g, p, u); verf(g, krimp(p, 1.4), u, BL, .3)
    # de lijst om de ribben, de hol met de palmetten en de kroonlijst
    rand_(g, veld, 'r.4+1.2 t3.4+.8 r1 o2.2+1.4 r1-1 h1.5-6 h11+8.4 r.4+1 k6+4.4 r2.2+1 h6+2.6 r.4+1 r4.2 r.2+1.4 k2.4+1.8', U, 0, WIT, 9)
    # het middenveld: een smalle lijst met uitgesneden hoeken, vier hoekstukken en twee plaatjes
    p, u = F[-1]; hol = lambda r: schijf(270, 807, r); h = lambda q: q.intersection(box(0, 0, cx+.02, cy+.02)); m = box(212.4, 749, 500, 900).difference(box(200, 740, 278.6, 772)).difference(box(200, 740, 235.4, 816)); m = m.difference(box(235, 771, 270.2, 807).difference(hol(35))); m = m.difference(box(401.6, 740, 500, 768.4))
    M_ = unary_union(om(h(m))).buffer(.03).buffer(-.03, join_style=2); H_ = om(box(212.4, 749, 271, 808).difference(box(228, 765.6, 280, 820)).union(box(212.4, 749, 270.4, 808).difference(hol(41.6)).intersection(box(200, 740, 270.4, 807))).buffer(-.05, join_style=2)); T = twee(box(408.4, 748.6, 2*cx-408.4, 761), 0)
    M_ = max(delen(M_), key=lambda q: q.area).simplify(.05); H_ = [max(delen(q), key=lambda r: r.area) for q in H_]; K = 'k1.8-1.4 r1.4 r.4-.6'; glad(g, lambda: vloer(g, p, u, [M_, *H_, *T]))
    for q in [M_, *H_, *T]: r, w = zoom(g, q, K if q.area > 900 else 'k1.4-1.2 r.4-.4', u); vloer(g, r, w); q.area > 900 and verf(g, bandje(q, 6.8, 8.6), w, BR)
    straalveld(g, cx, cy, 62.2, rozet_3a, -2, .5); g.knop(cx, cy, 5.4, [(5.4-r, z) for r, z in KNOP_3[::-1]], 0, WIT)
    for i in range(8): a = 45*i; b_, c_ = cx+53.4*math.sin(math.radians(a)), cy-53.4*math.cos(math.radians(a)); g.knop(b_, c_, 4.2, 'r.2+1.2 r1.4 r1-.6 r1.6+1.2', .4, WIT, 2); [glad(g, lambda m=m: plaatje(g, m, 1, .7, WIT)) for m in stukken_(sleutelrand(4, .27, lambda s, h: (cx+(49.8+7*h)*math.sin(math.radians(a+5.2+34.6*s)), cy-(49.8+7*h)*math.cos(math.radians(a+5.2+34.6*s))), 1.15))]
    for i in range(96): a = 2*math.pi*i/96; bol(g, cx+64.8*math.sin(a), cy-64.8*math.cos(a), 1.8, 1.8, hoog=1.6, uit=-2, mat=WIT)
    # knoppen waar de ribben elkaar ontmoeten
    for x, y in ((195.1, 697.8), (159, 734.1), (403.2, 697.8)):
        for i in (0, 1):
            for j in (0, 1): knoop(g, 2*cx-x if i else x, 2*cy-y if j else y, 6.2, U, 3)
    # de uitgewerkte hoek linksonder: schilderwerk in de vakken, een parelsnoer en gesneden leden in de kroonlijst
    q = H_[1]; b = q.bounds; schilder(g, '3h', [round(v) for v in b], -1.5, krimp(q, 8.8)); q = T[1]; b = q.bounds; schilder(g, '3t', [round(b[0]), round(b[1]), 440, round(b[3])], -1.1, krimp(q, 2.4))
    s = LineString([*M_.exterior.coords]); s = Polygon(s).buffer(-11.4, join_style=2).exterior; n = int(s.length/3.9)
    for i in range(n):
        q = s.interpolate((i+.5)*s.length/n)
        if q.x < cx and q.y > cy: bol(g, q.x, q.y, 1.6, 1.6, hoog=1.5, uit=-2.6, mat=WIT)
    lofrand_3(g)


def lofrand_3(g):
    """Linksonder is de kroonlijst uitgewerkt: palmetten in de hol, een eierlijst en een parelrand."""
    cx, cy = C_3; x0, y1 = 119.6, 2*cy-658.4

    def band_(lang):
        # getekend langs de onderkant, van de hoek naar rechts; de linkerkant is dezelfde strook een kwartslag gedraaid
        def doe(q):
            Y = lambda d: y1+d; k = Klei((x0-18, Y(9.4), x0+lang, Y(20.6)), .45); n = int((lang+8)//17.6)
            for i in range(n):
                x = x0+4+17.6*i; k.streng(ronding(x, Y(15.2), 5.4, n=20), 1, 1.2)
                for j in range(-3, 4): a = j*.62; r = 4.6-.25*abs(j); k.bol(x+r*.62*math.sin(a), Y(12+r*.72*math.cos(a)), .62, r*.4, 1.5, -math.degrees(a))
                k.bol(x+8.8, Y(13.4), 1, 1.7, 1.2); k.bol(x+8.8, Y(17.6), 1.5, 1.1, 1.2)
            k.klaar(q, 0, WIT, .2, [(0, Y(9.4)), (.4, Y(11.6)), (1.8, Y(14.6)), (4, Y(17.6)), (8, Y(20.2)), (8.4, Y(20.6))])
            m = int((lang+22)/9.6)
            for i in range(m): x = x0-20+9.6*(i+.5); bol(q, x, Y(25.2), 2.8, 2.6, hoog=2, uit=12.4, mat=WIT); bol(q, x+4.8, Y(25), .7, 2.4, hoog=1.4, uit=12.4, mat=WIT)
            m = int((lang+36)/8.8)
            for i in range(m): bol(q, x0-34+8.8*(i+.5), Y(37.7), 1.5, 1.5, hoog=1.5, uit=18.2, mat=WIT)
        return doe
    band_(231)(g)
    w = Bouw(); w.X = 9e3; band_(176)(Gevel(w, g.H)); Z = g.H-y1                         # om de verstekhoek gespiegeld
    g.b.d.append({'g': w.d, 'm': [0, 0, 1, round(x0-Z, 2), 0, 1, 0, 0, 1, 0, 0, round(Z-x0, 2)]})


def fig_3b(g):
    """De hoek van het vertrek, doorgesneden: links de wand met de kroonlijst, de hol en de perklijst, daarachter dezelfde lijsten langs de achterwand boven de geschilderde fries."""
    f = g; w_ = Bouw(); w_.X = 9e3; g = Gevel(w_, f.H); D, X = 172, 1038.4; W = '835,319.6 835,312.4 836.8,312.4 837.2,309 H840,307.6 840,300.4 835,300 835,232 838.6,232 S842,223.6 842,208.4 843.4,207.6 S849,201.4 850.4,201 T-1.8:851.4,192 853,191.4 854,188.6 881.4,188.6 881.8,181 884.4,180.4 884.4,172 887,171.4 S897,156.4 899,156 899,151.4 901,150 '
    Z = 'B890,140,892,124,905,117.4 B915,112.6,938,112,946,118.6 B951,123,949,130,951,133.6 S959,142 959.6,142.8 958.6,143.6 H959.8,154.8 984.2,154.8 V985.4,143.6 984.4,142.8 S991,136 993,134.6 V1000.4,128.6 1012,128 1020,127.4 1021,122.6 '
    v = snijvlak(g, '831.6,319.6 '+W+Z+'1038.4,122.6 1038.4,110.4 831.6,110.4', D, 6)
    P = pad(W+Z+'1038.4,122.6')[:-1]; g.zet(WIT, 5, [X, 0, 835, 0], 0, [round(w, 1) for x, y in [*P, (1021, 111), (835-3, 111), (835-3, 319.6)] for w in (x-835, g.H-y)]); g.vlak((832, 110.4, X, 319.6), 0, 6, WIT)
    g.vlak((834.6, 110.6, X, 120), D-2.6, 5, WIT)
    # snijwerk op de leden langs de achterwand
    def snij(naam, vak, drager, top=1.4, wit=0, klein=.8, rand=1.):
        q = unary_union(lijnwerk(B_67, naam, vak, .5, klein, 0., .07, .15)); q = box(*vak).buffer(-.1).difference(q) if wit else q; k = Klei((vak[0]-.5, vak[1]-.5, vak[2]+.5, vak[3]+.5), .42); k.vorm(q, top, rand, 0, .3); k.klaar(g, 0, WIT, .25, drager)
    for m in stukken_(sleutelrand(11, .28, lambda s, h: (845+192*s, 220.8-10.6*h), 1.9)): glad(g, lambda m=m: plaatje(g, m, 1.6, 7.6, WIT))
    n = 11; k = Klei((840, 156, X, 172), .45)
    for i in range(n):
        x = 854+17.4*i; [k.streng([(x+1.6*math.sin(a), 169.6-1.6*math.cos(a)), (x+7*math.sin(a), 169.8-(11.6 if abs(j) < 2 else 11-abs(j)*.5)*math.cos(a))], 1, 1.9, 0, 2.6) for j in range(-4, 5) for a in [j*.36]]; k.bol(x, 169.6, 1.8, 1.8, 2); k.streng(ronding(x, 169.4, 8.2, -100, 100, 16), .9, 1.3)
    k.beperk(box(841, 156.4, X-.4, 171.6)).klaar(g, 0, WIT, .25, [(64.4, 156.4), (62, 157), (58.6, 161), (55, 167), (52, 171.4)])
    for i in range(38): g.vlak((845+5.1*i, 173.6, 848.2+5.1*i, 180), 51.4, -48.6, WIT)
    for i in range(21): x = 843+9.1*(i+.5); bol(g, x, 196.6, 3, 3.4, 3.8, hoog=2.6, uit=16.6, mat=WIT); bol(g, x+4.55, 196.6, .8, 3.8, hoog=1.8, uit=16.6, mat=WIT)
    for i in range(22): x = 846+8.8*i; bloemblad(g, x, 231, 6.6, 4.4, 0, 1.2, 4.4, mat=WIT); bol(g, x+4.4, 226, .7, 2.6, hoog=1.2, uit=5, mat=WIT)
    for i in range(18): bol(g, 846+11*i, 304, 3.2, 3.2, hoog=1.6, uit=4.8, mat=WIT)
    schilder(g, '3bf', [838, 236, 1026, 299.4], 0, None, BR, niveau=.45, klein=1)
    # het gesneden blad in de hol, van opzij: een krul met waaierende nerven
    k = Klei((884, 108, 954, 154), .5); o = Polygon(pad('891,148 B888,140,889,133,893,128 B900,117,914,112.6,930,112.6 B942,112.6,949,118,948,126 B947,134,940,139,932,143 B920,149,905,151.6,891,148')); k.vorm(o, 9, 11)
    for i in range(6): s = i/5; k.groef([(905+3*s, 127+13*s), (917, 118.6+19*s), (930, 117+20*s), (944-3*s*s, 117.4+20*s)], 2, 2.6)
    k.streng(voluut(898.6, 139.4, 6.2, 1, 40, 1.4), 2.6, 11, 4); k.bol(898.6, 139.4, 1.6, 1.6, 11.6); k.beperk(o); k.klaar(g, D-16, WIT, .3)
    f.b.d.append({'g': w_.d, 'm': [1, 0, 0, 0, 0, 1, 0, 90, 0, 0, 1, 0]})


def fig_3c(g):
    """De helft van het middelrozet, over het midden doorgesneden: het profiel met daarachter de kwart cirkel met zijn bladwerk."""
    X, Y, k = 1020, 363, 152/62.2; D = 24
    B = [(16.6, 10), (15, 15), (11.6, 19), (8.4, 21), (8, 25), (10.4, 26.4), (12.6, 29), (13.2, 32), (12.6, 35), (10.4, 37.6), (8.4, 39), (8, 47.4), (6.4, 48.4)]
    P = [(834, 350.6), (834, Y), (868, Y), *[(X-r, Y+max(1, k*float(rozet_3a(np.array(r/k), np.array(-math.pi/2))))) for r in np.linspace(151.9, 17, 270)], *[(X-r, Y+z) for r, z in B], *[(X+r, Y+z) for r, z in B[::-1]], (1037, 373), (1037, 350.6)]
    snijvlak(g, Polygon(P).buffer(0).simplify(.12), D, -1); g.vlak((834, 350.6, 1037, 362.6), D-2.4, 160, WIT)
    def veld(q):
        f = lambda r, a: np.maximum(1, k*rozet_3a(r/k, a)); K = Klei((-153, 0, 17, 153), 1.1); r, a = np.hypot(K.X, K.Y), np.arctan2(K.X, -K.Y); K.h = np.where(r < 151.6, f(r, a), 0.); K.klaar(q, 0, WIT, .4, None, 1, 8)
    opzij_(g, 0, 0, X, Y, D-2.6, veld)
    opzij_(g, 0, 0, X, Y, D-2.6, lambda q: q.lijst(ronding(0, 0, 14, 90, 270, 18), [(r-14, z) for r, z in [*B, (1.6, 48.4)][::-1]], 0, 0, WIT, 2))


def ribprofiel(g, X, Y, U, half, L, u, links, rechts, bodem=None):
    """Twee ribben die elkaar kruisen, waterpas gehangen en door de ene heen gesneden; `links` en `rechts` zijn de einden, `half` de halve breedte van het ondervlak."""
    def plan(q):
        a, b = links-X, rechts-X; K = box(a, 0, b, 92); d = 46; V = [box(-half-300, d+half, -half, 400), box(half, d+half, 300, 400), box(-half-300, -400, -half, d-half), box(half, -400, 300, d-half)]; F = ribbenveld(q, box(-299, -399, 299, 399), V, L, U, K); vloer(q, K if bodem is None else box(a, 0, bodem-X, 92), 0)
    opzij_(g, 0, 0, X, Y, u, plan)


def ribsnede(X, Y, U, half, L, links, rechts, boven):
    """De omtrek van een doorgesneden rib met de zoldering erboven, met dezelfde lijst als de ribben die erachter lopen."""
    q = leden(L); return [(links, boven), (links, Y), *[(X-half-u, Y+U+v) for u, v in q[::-1]], *[(X+half+u, Y+U+v) for u, v in q], *rechts, (rechts[-1][0], boven)]


def fig_3d(g):
    X, U, L = 934.6, 16, 'k5-3.6 r.4-1.6 r.8 o7-8.2 r.6-2.6'; v = snijvlak(g, ribsnede(X, 463, U, 14.6, L, 834, [*pad('984,463 V988.6,458 990,455.4 S998,451 1002,450.4'), (1038.4, 450.4)], 444.6), 22)
    ribprofiel(g, X, 463, U, 14.6, L, 19.4, 834, 1038.4, 980); g.vlak(v.intersection(box(979, 400, 1100, 500)), 19.4, 72, WIT)
    g.draai(X, 491, 11.6, 'k1.6+1.6 r8.4 k1.4-1 r1', 6, 479, None, WIT); om_54(g, X, 6, range(0, 360, 20), lambda h: bol(h, X, 485.4, 1.7, 4, hoog=1, uit=19, mat=WIT))


def fig_3e(g):
    X, U, L = 934.4, 17, 'k5-4.4 r.4-1.6 r.8 o8.6-8.4 r.6-2.6'; snijvlak(g, ribsnede(X, 540, U, 23, L, 834, [(1038.4, 540)], 522.6), 22); ribprofiel(g, X, 540, U, 23, L, 19.4, 834, 1038.4)
    g.draai(X, 572, 1.2, [(0, 0), (3, 3.6), (4.4, 6), (6, 9.6), (15, 11)], 0, 557, None, WIT)
    om_54(g, X, 0, range(0, 360, 45), lambda h: h.lijst([(X-2.6, 566), (X+2.6, 566)], [(0, 8.4), (2, 13), (3.4, 16.6), (4.6, 17.4), (5.4, 16.4), (4.4, 13), (3.2, 9)], 0, 0, WIT, -8))


# ---- 4: plafond met een groot rond middenvak ----
def fig_4(g):
    cx, cy = 239.2, 1326.4; U = 3.6; K = 'k1-.9 o1.8-2 r.4-.7'; R = box(87.6, 1174.6, 2*cx-87.6, 2*cy-1174.6); om = lambda p: [scale(LineString(p), i, j, origin=(cx, cy)) for i in (1, -1) for j in (1, -1)]
    a, b, c, d = 157.4, 122.8, 1210.6, 1244.2; rond = [(cx, c+16.8), (cx, 2*cy-c-16.8), (b+17.2, cy), (2*cx-b-17.2, cy)]; O = [schijf(x, y, 16.9) for x, y in rond]; M_ = schijf(cx, cy, 80)
    L = [q for p in ([(a, c), (cx, c)], [(b, d), (cx, d)], [(a, c), (a, cy)], [(b, d), (b, cy)], [(a, c), (a-37, c-37)], [(b, d), (b-37, d-37)]) for q in om(p)]; L = [w.intersection(R).difference(unary_union([krimp(o, .05) for o in O]+[krimp(M_, .05)])) for w in L]
    V = [q for p in net_67([*L, R.exterior, M_.exterior.difference(unary_union([krimp(o, .05) for o in O])), *[o.exterior for o in O]]) for q in delen(krimp(p, 1.9).buffer(-.6).buffer(.6, join_style=2)) if q.area > 60]
    F = ribbenveld(g, R.buffer(1.9, join_style=2), V, K, U); rand_(g, R.buffer(1.9, join_style=2), 'r.4+1 t2+.7 r.8-.6 r1.6 h3+5 r.4+1 r1.4 k1.4+1.4', U, 0, WIT, 9)
    for p, u in F:
        m = p.centroid; gat = []; w, h = p.bounds[2]-p.bounds[0], p.bounds[3]-p.bounds[1]; naam = f'4v{round(m.x)}'
        if m.distance(Point(cx, cy)) < 3:                              # het ronde middenvak met zijn eigen lijst en kom
            q = schijf(cx, cy, 68.6); vloer(g, p, u, [q]); r, v = zoom(g, q, 'r.4+1.6 t2.6+1 r1-1.8 h3.4-2.4 r1 r.4-.8', u); vloer(g, r, v); verf(g, krimp(r, 1.4).difference(schijf(cx, cy, 25)), v, BL, .3)
            f = lambda r, a: kom(r, [(0, 8.4), (3, 8), (4.4, 6), (4.8, 3), (8.6, 2.6), (9, 5.6), (10, 5.6), (10.4, 3), (17.6, 1.8), (18.2, 4), (19, 4), (19.2, 1.2), (22.6, 1.2), (23, 3.4), (25, 2.8)])+bladen(r, a, 20, 4.8, 8.8, 1.6, .74)+bladen(r, a, 32, 10.4, 17.8, 2.2, .74, 0, .2)+bladen(r, a, 34, 19.4, 22.6, 1.8, .7, 0, .5); straalveld(g, cx, cy, 25.4, f, v, .42)
        elif m.distance(unary_union([Point(q) for q in rond])) < 3: vloer(g, p, u); g.knop(m.x, m.y, 13, 'r.4+.8 r6.6 r.6+1.6 t2.4+.8 r.4-1 r.8 k1.8+2', u, WIT, 2)
        elif max(abs(m.x-cx), abs(m.y-cy)) > 118 or m.distance(Point(cx, cy)) > 140: vloer(g, p, u)
        else:
            q = max(delen(krimp(p, 3.6 if w*h > 900 else 2.6)), key=lambda e: e.area); vloer(g, p, u, [q] if q.area > 60 else ())
            if q.area > 60: r, v = zoom(g, q, 'r.4-.7 k1-.7', u); vloer(g, r, v); verf(g, krimp(r, 1.2), v, BL if w*h > 900 else RO, .3); m.y > 1410 and schilder(g, naam, [round(e) for e in q.bounds], v, krimp(r, 2.4), WIT, dik=.8, niveau=.45, wit=1)
        if m.y > 1445 and abs(m.x-cx) < 9: friezen_4(g, p, u, cx)


def friezen_4(g, p, u, cx):
    """Onder is een zijvak uitgewerkt: twee parelranden met een meander ertussen, in kleur."""
    q = krimp(p, 2.2); t = lambda a, b: q.intersection(box(0, a, 999, b))
    for a, b, m in ((1442, 1451.6, BL), (1454.2, 1455.4, BR), (1465.8, 1467, BR), (1468.4, 1478, BL)): verf(g, t(a, b), u, m, .4)
    for y, n in ((1447, 19), (1472.4, 23)): [bol(g, cx+(i-(n-1)/2)*9.4, y, 2.4, 2.4, hoog=1.8, uit=u+.3, mat=WIT) for i in range(n)]
    n = 21; m = sleutelrand(n, .28, lambda s, h: (cx+(s-.5)*n*9.2, 1464.4-7.6*h), 1.5).intersection(t(1455.6, 1465.6)); verf(g, m, u, RO)


# ---- 5: platte banden die door elkaar gevlochten zijn ----
def fig_5(g):
    C, U = 929.2, 2.6; K = box(815, 610, 1045, 1150.4); B = box(866.5, 660.5, 2*C-866.5, 1400); b = 9.; as_ = [B.exterior]; ruit = lambda x, y, w, h: Polygon([(x, y-h), (x+w, y), (x, y+h), (x-w, y)])
    zij = lambda y: [(877.6, y), (2*C-877.6, y)]; klein = [(C, 671.6), *zij(717.4), (C, 763), *zij(814), (C, 865.4), (C, 998.4), *zij(1049), (C, 1100.6), *zij(1147)]; V = [box(890, 683.4, 2*C-890, 751.4), box(890, 1111.6, 2*C-890, 1179.6)]; R = [ruit(C, 932, 41, 58.4)]; r = [ruit(x, 932, 11.6, 16.6) for x, _ in zij(0)]; O = [schijf(C, 814, 39.6), schijf(C, 1049, 39.6)]
    band_ = unary_union([w.buffer(b/2, join_style=2, mitre_limit=8) for w in [*as_, *[q.exterior for q in [*V, *R, *r, *O]]]]+[schijf(x, y, 16.6).difference(schijf(x, y, 7.8)) for x, y in klein]); band_ = band_.buffer(.05).buffer(-.05, join_style=2)
    gat = unary_union([schijf(x, y, 7.8) for x, y in klein]+[krimp(q, b/2) for q in r]); band_ = band_.difference(gat); band_ = band_.intersection(box(0, 0, 2e3, 1190)); vol = Polygon(max(delen(band_), key=lambda q: q.area).exterior); vakken = [q for q in delen(vol.difference(band_)) if q.area > 40 and q.bounds[1] < 1149]
    # waar de ene streng over de andere gaat, loopt de rand van de bovenste als een groef door
    N5 = [LineString(ronding(x, y, 16.6, q, q+90)) for x, y in klein for q in ((0, 180) if x == C else (90, 270))]+[LineString(s) for x, y in zij(932) for s in ([(x-16.6, y), (x, y-23.6)], [(x+16.6, y), (x, y+23.6)])]; boven = band_.intersection(K).difference(unary_union([w.buffer(.5) for w in N5]))
    glad(g, lambda: g.vlak(boven, U, 1.1-U, WIT)); glad(g, lambda: g.vlak(band_.intersection(K), U-1, 9, WIT))
    bodem = []
    for v in [v for v in vakken if v.area < 200 and v.bounds[3] > 1150]: r = krimp(v, 1.8); vloer(g, r, 0, (), K); g.vlak(v.difference(r).intersection(K), U-1.2, 9, WIT); vakken.remove(v)
    for v in vakken: p, u = zoom(g, v, 'k1-.8 r.5 r.3-1.8', U, K); vloer(g, p, u, (), K); verf(g, krimp(p, .8).intersection(K), u, BL, .3); bodem.append((p, u))
    # middenstukken in de vakken
    for y in (814, 1049): g.knop(C, y, 14.2, 'r.4+1 k2+1 r2 h1.6-1 r8', 0, WIT)
    q = ruit(C, 932, 13, 18); rand_(g, q, 'r.4+.8 k1.6+1 r1', 0, 1, WIT); g.vlak(krimp(q, 2.8), 1.8, 0, WIT)
    for y in (717.4, 1149): q = box(C-12.4, y-10.6, C+12.4, y+10.6); knip_rand(g, q, 'r.4+.8 k1.6+1 r1', 0, K, WIT); g.vlak(krimp(q, 2.8).intersection(K), 1.8, 0, WIT)
    verf(g, box(C-9.4, 709.8, C+9.4, 725), 1.8, RO, .3); ster = lambda r, a: kom(r, [(0, 1.8), (2, 1.6), (2.2, .4), (9, .4)])+bladen(r, a, 8, 2, 7.4, 1.4, .8, 0, .6); straalveld(g, C, 717.4, 7.6, ster, 2.1, .36)
    for x, y in ((C, 671.6), (877.6, 717.4)): straalveld(g, x, y, 6.8, lambda r, a: kom(r, [(0, 2), (1.6, 1.8), (1.8, .5), (7, .6)])+bladen(r, a, 6, 1.6, 6.4, 1.3, .84, 0, .6), 0, .36)
    # de rand eromheen en de kroonlijst langs de muren
    A = box(844, 638, 2*C-844, 1400); vloer(g, A.difference(vol.buffer(-.4)), 0, (), K); knip_rand(g, A, 'r.5+1.2 r5.4 r.4+2 h4+8 r2.6+2 o5+9 r.4+2 k3+4 r.8', 0, K, WIT, 9, 0)
    X = 926; vlecht_5(g, 863, X, 647, 0); w = Bouw(); w.X = 9e3; vlecht_5(Gevel(w, g.H), 863, 943, 647, 1); Z = g.H-638; g.b.d.append({'g': w.d, 'm': [0, 0, -1, round(844+Z, 2), 0, 1, 0, 0, -1, 0, 0, round(Z+844, 2)]})
    for i in range(9): bol(g, 838+10.8*i, 621.4, 1.7, 1.7, hoog=1.6, uit=22, mat=WIT)
    for i in range(10): bol(g, 827.4, 632+10.8*i, 1.7, 1.7, hoog=1.6, uit=22, mat=WIT)


def vlecht_5(g, x0, x1, y, om):
    """Een band van twee gevlochten strengen om een rij knoppen, op een geschilderde grond."""
    verf(g, box(844.6 if not om else 862, 638.8, x1, 655.4), 0, BL, .3); n = round((x1-x0)/10.6); e = (x1-x0)/n; k = Klei((x0-1, 638, x1+1, 656), .42)
    for s in (0, 1):
        for i in range(n): q = lambda t: (x0+(i+t)*e, y+(1 if (i+s) % 2 else -1)*5.2*math.sin(math.pi*t)); k.streng([q(t/10) for t in range(11)], 3, 1.6 if (i+s) % 2 else 1.9)
    for i in range(n): k.bol(x0+(i+.5)*e, y, 1.6, 1.6, 1.8)
    k.beperk(box(x0, 638.6, x1, 655.6)).klaar(g, .2, WIT, .25)


# ---- 6: paneelzoldering met de doorsnede ----
def fig_6(g):
    cx, cy = 691.3, 1326; om = lambda p: [scale(p, i, j, origin=(cx, cy)) for i in (1, -1) for j in (1, -1)]; U = 5.6; L = 'r.4-.6 o8-4.2 r.8-.8'
    V = om(box(477.6, 1231, 583.6, 1318.6)); T = om(Polygon([(596.2, 1231), (685, 1231), (685, 1241.4), (611, 1318.6), (596.2, 1318.6)])); ruit = lambda d: Polygon([(cx, cy-d), (cx+d, cy), (cx, cy+d), (cx-d, cy)]); W = ruit(71)
    A = box(415.6, 1167, 2*cx-415.6, 2*cy-1167); F1 = krimp(A, 25); F2 = krimp(A, 47.4); F3 = krimp(A, 51.4); glad(g, lambda: vloer(g, F1, 0, [krimp(F2, .5)])); rand_(g, F2, 'r.4+1.2 o3.2+3.8 r.4+.6', 0, 1, WIT)
    rand_(g, F1, 'r.4+.6 h3+2.8 r9 r.4+2.4 h3.6+4 r1+1.6 k3+5 r.6+1 o3+5 r1', 0, 0, WIT, 9); F = ribbenveld(g, F3, [*V, *T, W], L, U)
    for i, (p, u) in enumerate(F):
        if i < 8:
            q = krimp(p, 8.4 if i < 4 else 4.2); m = q.centroid; glad(g, lambda: vloer(g, p, u, [krimp(q, .4)])); verf(g, krimp(p, .8).difference(q), u, BL, .3); rand_(g, q, 'r.4+.8 o3+2.6 r.6+.8', u, 1, WIT); g.vlak(krimp(q, 3.8), u+4.2, 9, WIT)
            if i < 4: d = Polygon([(m.x, m.y-11.6), (m.x+11.6, m.y), (m.x, m.y+11.6), (m.x-11.6, m.y)]); rand_(g, d, 'r.3+.9 k1.4+.8', u+4.2, 1, WIT); g.vlak(krimp(d, 1.6), u+5.9, -u-4, WIT); g.knop(m.x, m.y, 7, 'r.3+.8 r1.6 r.3-.5 h2+1 k1.6+1.4 r1.2', u+5.9, WIT, -u-4)
            else: x, y = (626, 1261) if m.x < cx else (2*cx-626, 1261); g.knop(x, y if m.y < cy else 2*cy-y, 6, 'r.3+1 k1.8+1.2 r.6 h1.4-1 k1.4+1.2', u+4.2, WIT, -u-3)
        else:
            vloer(g, p, u); verf(g, krimp(p, .8), u, BL, .3); g.knop(cx, cy, 41, 'r.4+.9 o2.4+1.6 r12.6 r.4+1 t2.4+.8 r.6-.8 r13.6 r.4+1.2 k2+1.6 h1.6-1 k3+2', u, WIT, 2)
            for a in range(4): g.knop(cx+[0, 48.6, 0, -48.6][a], cy+[-48.6, 0, 48.6, 0][a], 3.4, 'r.3+.8 k1.6+1.2', u, WIT, 2)
    # de doorsnede ernaast
    b = 'S979,1168.6 984,1171 985.4,1168 1005,1168 1005.4,1169.4 H1010,1172.6 1013,1173 1013.6,1175 H1018.6,1177.6 1019.6,1179 B1020,1181,1021,1181.6,1024,1181.8 1024.4,1190.6 S1027,1194 1028,1194.4 1028,1215 S1023,1218.4 1022.4,1219 1022.4,1232.4 S1027.6,1242.6 1028.2,1243.4 1028.2,1250 S1024.4,1254.4 1024,1255 1024,1298.4 S1027.6,1303 1028.2,1303.6 1028.2,1310.4 S1023,1318.6 1022.4,1319.4'
    P = pad('974,1167.4 '+b); m = 1326.6; Q = [*P, *[(x, 2*m-y) for x, y in P[::-1]]]; Q += [(974, 2*m-1161), (1037.6, 2*m-1161), (1037.6, 1161), (974, 1161)]; g.vlak(Polygon(Q), 24, -21.6, BETON); g.vlak(Polygon(Q), 21.6, 9, WIT)


@blad(B_67, 'Stuczolderingen met ribben', (12, -58), 1575, ligt=-1)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3a, fig_3b, fig_3c, fig_3d, fig_3e, fig_4, fig_5, fig_6): f(g)
