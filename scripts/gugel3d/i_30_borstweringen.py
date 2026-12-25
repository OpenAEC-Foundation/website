"""Deel I, plaat 59: borstweringen. Zestien borstweringen in bergsteen, met hun doorsneden: arcaden, opengewerkte panelen, vlechtwerk en trapleuningen."""
from shapely.ops import linemerge

from i_29_gebakken_steen import *


# ---- Gereedschap ----
def balk(g, x0, x1, P, mat=N, dy=0):
    """Een doorsnede P = [(uit, y), ...] die van x0 tot x1 langs de muur doorloopt."""
    g.zet(mat, 1, round(x0, 1), round(x1, 1), rond(Polygon([(-u, g.H-y-dy) for u, y in P]).buffer(0)))


def snede_(g, P, X, s=-1, uit=0, diep=14, mat=N, dy=0):
    """Dezelfde doorsnede van opzij gezien: het muurvlak staat op x = X, met s = -1 ligt de voorkant links."""
    g.vlak(Polygon([(X+s*u, y+dy) for u, y in P]).buffer(0), uit, diep-uit, mat)


def beiderzijds(tekst, onder, voor, achter):
    """De doorsnede van een regel met dezelfde leden aan voor- en achterkant."""
    q = leden(tekst); return [(voor+w, onder-l) for l, w in q]+[(-achter-w, onder-l) for l, w in q[::-1]]


def regel(g, x0, x1, onder, tekst, voor, achter, mat=N):
    """Een doorgaande regel met leden aan voor- en achterkant; geeft de bovenkant."""
    balk(g, x0, x1, beiderzijds(tekst, onder, voor, achter), mat); return onder-leden(tekst)[-1][0]


def afgekant_(g, x0, x1, d0, d1, y0, y1, f, mat=N):
    """Een stijl met vier afgeschuinde ribben; d0 en d1 zijn de diepten van voor- en achterkant."""
    plan(g, [(x0+f, d0), (x1-f, d0), (x1, d0+f), (x1, d1-f), (x1-f, d1), (x0+f, d1), (x0, d1-f), (x0, d0+f)], y1, y0, mat)


def ring_(v, m=1.1):
    """De rand van een vak zonder heel korte stukjes: van twee punten vlak bij elkaar blijft de scherpste hoek over."""
    p = [tuple(q) for q in v.exterior.coords][:-1]
    def knik(i): a, b, c = p[i-1], p[i], p[(i+1) % len(p)]; w = math.atan2(c[1]-b[1], c[0]-b[0])-math.atan2(b[1]-a[1], b[0]-a[0]); return abs((w+math.pi) % (2*math.pi)-math.pi)
    while len(p) > 4:
        d, i = min((math.dist(p[i-1], p[i]), i) for i in range(len(p)))
        if d >= m: break
        p.pop(i if knik(i) < knik(i-1) else i-1)
    return Polygon(p)


def knip_rand(g, v, leden_, uit=0, knip=None, mat=N, zak=2, binnen=1):
    """Een lijst langs de rand van een vak, naar binnen; buiten `knip` houdt hij op."""
    v = ring_(g.vorm(v))
    if knip is None or knip.buffer(.01).contains(v): return rand_(g, v, leden_, uit, binnen, mat, zak)
    q = v.exterior; p = list(q.coords); p = p[::-1] if q.is_ccw == bool(binnen) else p; r = LineString(p).intersection(knip); r = linemerge(r) if r.geom_type == 'MultiLineString' else r
    for s in (r.geoms if hasattr(r, 'geoms') else [r]):
        if s.geom_type != 'LineString' or s.length < .5: continue
        c = list(s.coords)
        k = s.interpolate(min(.1, s.length/4)); m = LineString(p).project(k)-LineString(p).project(Point(c[0]))
        if -LineString(p).length/2 < m < 0 or m > LineString(p).length/2: c = c[::-1]                                       # met de rand mee, ook als het beginpunt van de rand op dit stuk ligt
        a, e = (abs(c[i][0]-c[j][0]) < .05 for i, j in ((0, 1), (-1, -2))); vlak_ = [abs(c[i][1]-c[j][1]) > .05 and min(abs(c[i][1]-w) for w in (knip.bounds[1], knip.bounds[3])) < .02 for i, j in ((0, 1), (-1, -2))]
        if (vlak_[0] and not a) or (vlak_[1] and not e): schuin_einde(g, c, leden_, uit, [0 if a else 3 if vlak_[0] else 2, 0 if e else 3 if vlak_[1] else 2], mat, zak); continue
        g.lijst(c, leden_, uit, {(0, 0): 2, (0, 1): 6, (1, 0): 7, (1, 1): 0}[(int(a), int(e))], mat, zak)


def schuin_einde(g, c, leden_, uit, soort, mat, zak):
    """Een schuin pad dat door een waterpas snijlijn wordt afgesneden: per einde 0 haaks, 2 loodrecht of 3 waterpas. Het pad wordt halverwege een schuin stuk gedeeld."""
    i = max((j for j in range(len(c)-1) if abs(c[j+1][0]-c[j][0]) > .3), key=lambda j: math.dist(c[j], c[j+1])); m = tuple((u+v)/2 for u, v in zip(c[i], c[i+1]))
    g.lijst([*c[:i+1], m], leden_, uit, {0: 7, 2: 2, 3: 4}[soort[0]], mat, zak); g.lijst([m, *c[i+1:]], leden_, uit, {0: 6, 2: 2, 3: 5}[soort[1]], mat, zak)


def krimp_(v, b): return v.buffer(-b, join_style=2, mitre_limit=12)


def doorbraak(g, vak, gaten, b=2.2, d=2, uit=0, diep=20, leden_=None, mat=N, bodem=None):
    """Een vlak met openingen waarvan de kant is afgeschuind; met `bodem` lopen ze niet door maar eindigen ze op die diepte."""
    vak = g.vorm(vak); O = [ring_(g.vorm(o)) for o in gaten]; I = [krimp_(o, b) for o in O]
    if b:
        g.vlak(vak, uit, d-uit, mat, O, klein=.3); [knip_rand(g, o, leden_ or [(0, 0), (b, -d)], uit, vak, mat, d+.3) for o in O if o.intersects(vak)]
    g.vlak(vak, uit-d if b else uit, diep if bodem is None else bodem, mat, I, klein=.3); bodem is None or g.vlak(vak, -bodem, diep, mat)


def gerend(g, x0, k, doe):
    """Teken iets waterpas en laat het met helling k oplopen vanaf x0 (trapleuningen)."""
    i = len(g.b.d); g.samen(doe); g.b.d[i:] = [{'g': [e for u in g.b.d[i:] for e in (u['g'] if isinstance(u, dict) and 'g' in u and 'm' not in u else [u])], 'm': [1, 0, 0, 0, 0, 1, 0, 0, round(k, 4), 0, 1, round(-k*x0, 2)]}]


def spaken(cx, cy, r, h, s):
    """De acht driehoeken tussen een kruis (halve breedte h) en een andreaskruis (halve breedte s) in een vierkant met halve zijde r."""
    q = box(cx-r, cy-r, cx+r, cy+r)
    if h: q = q.difference(box(cx-h, cy-r, cx+h, cy+r)).difference(box(cx-r, cy-h, cx+r, cy+h))
    for k in (1, -1): q = q.difference(LineString([(cx-2*r, cy-2*r*k), (cx+2*r, cy+2*r*k)]).buffer(s, cap_style=2))
    return delen(q)


def stijl(g, x0, x1, y0, y1, uit, achter, vak=None, leden_='p4-4', vloer=-4, mat=N):
    """De schacht van een pijler, met een verdiept vak in de voorkant."""
    g.vlak((x0, y0, x1, y1), uit, achter, mat, [vak] if vak else []); vak and inzet(g, vak, uit, leden_, uit+vloer, mat, achter-1)


def dakje(g, x0, x1, d0, d1, y, tekst, h, plat=0):
    """De lage piramide op een paal; x0..d1 zijn de maten van de schacht en `tekst` de leden van de dekplaat eronder."""
    w = leden(tekst)[-1][1]; x0, x1, d0, d1, z = x0-w, x1+w, d0-w, d1+w, g.H-y
    if plat: doos(g, x0, x1, d0, d1, y, f'p{h}-{plat}'); return
    p = ((x0+x1)/2, (d0+d1)/2, z+h); g.samen(lambda: [viervlak(g, ((x0, d0, z), (x1, d1, z), e, p)) for e in ((x1, d0, z), (x0, d1, z))])


def knopkapiteel(g, c, u, top, onder, r, w, k):
    """Een kapiteel met vier krullende knoppen onder de hoeken en een drieblad midden op elke zijde."""
    h = onder-top; g.draai(c, onder, 0, [(0, r), (h*.35, r*1.04), (h*.62, r*1.2), (h*.84, r*1.46), (h, r*1.62)], u); e = w*1.3
    def knop():
        for s in (1, -1):
            P = lambda a, y: (c+s*a, onder-y*h)
            steel(g, vloei([P(r*.96, 0), P(r*1.03, .3), P(r*1.2, .56), P(e*.7, .8), P(e*.92, .84), P(e, .72)], 4), 3.6*k, 3*k, u, 1.6); bal(g, P(e*.94, 0)[0], u, P(0, .62)[1], 4.6*k, N); bal(g, P(e*.83, 0)[0], u, P(0, .5)[1], 2.6*k, N)
            steel(g, vloei([P(r*1.1, .72), P(e*.6, .93), P(e*.9, .99), P(e*1.1, .9)], 4), 2.4*k, 1.6*k, u, 2.6)
    for a in (45, 135):
        i = len(g.b.d); g.samen(knop); s = g.b.d[i:]; del g.b.d[i:]; p, q = math.cos(math.radians(a)), math.sin(math.radians(a)); g.b.d.append({'g': s, 'm': [round(v, 5) for v in (p, -q, 0, c-p*c-q*u, q, p, 0, -u-q*c+p*u, 0, 0, 1, 0)]})
    def blad_():
        steel(g, [(c, onder), (c, onder-h*.5)], 1.9*k, 1.7*k, u+r*1.06, 1.3)
        for s in (1, -1): steel(g, vloei([(c+s*4.6*k, onder), (c+s*3.4*k, onder-h*.2), (c+s*4*k, onder-h*.32)], 4), 1.3*k, 1.6*k, u+r*1.04, 1.3); bol(g, c+s*6.6*k, onder-h*.36, 4.6*k, 4.4*k, hoog=4.6*k, uit=u+r*1.03)
        bol(g, c, onder-h*.58, 4.4*k, 5*k, hoog=5*k, uit=u+r*1.1)
    rondje(g, c, u, blad_, 4)


TORUS = lambda z, h, r, b: [(z+h*(1-math.cos(a))/2, r+b*math.sin(a)) for a in (i*math.pi/6 for i in range(7))]


# ---- Figuur 1: trapleuning met zuiltjes ----
LEUN_1 = [(-20, 173), (5, 184.5), (5, 188.8), (-1, 194.3), (-1, 199.6), (-4, 201), (-11, 199.4), (-14, 201), (-11, 204), (-11, 207), (-13, 208.6), (-44, 208.6), (-47, 203), (-48, 199), (-57, 197), (-57, 194)]


def zuil_1(g, c, u, y):
    """Het zuiltje onder de dekplaat; y is de bovenkant van de plaat."""
    doos(g, c-12.4, c+12.4, -u-12.4, -u+12.4, y+12, 't5.4+2 r0+.6 h5+1.4 r1.6')
    g.draai(c, y+88.6, 0, [(0, 13.8), (.8, 13.8), (4.6, 12.6), (4.8, 10), (7, 8.8), (9.6, 9.4), *TORUS(9.8, 6, 9.4, 2.4), (16, 8.2), (57.4, 8.2), *TORUS(57.6, 5, 9, 2.4), (62.8, 8.4), (68, 8.8), (73, 10.6), (76, 12.6), (77, 13.2)], u)
    rondje(g, c, u, lambda: [bloemblad(g, c+d, y+25.6, 11.6, 7.4, a, 1.8, u+8.3, .7) for d, a in ((0, 0),)]+[bloemblad(g, c+s*5.6, y+25.4, 12, 6, s*14, 1.8, u+6, .8) for s in (1, -1)], 4)


def fig_1(g):
    K = box(172, 90, 327, 369); k = .47; op = lambda x, y: y-k*(x-172); gerend(g, 172, k, lambda: balk(g, 172, 327, LEUN_1))
    for c, y in ((205, 203), (257, 178.4), (309.5, 153)):
        g.vlak([(c-14.5, op(c-14.5, 193)), (c+14.5, op(c+14.5, 193)), (c+14.5, y+.6), (c-14.5, y+.6)], 0, 44); afgekant_(g, c-14.5, c+14.5, 31, 44.5, y, y+91, 3); g.vlak((c-5, y+12, c+5, y+89), -20, 32); zuil_1(g, c, -15, y)
        g.vlak([(c-14.5, y+88.4), (c+14.5, y+88.4), (c+14.5, y+116.4), *[(c+14.5*math.cos(a), y+116.4+14.5*math.sin(a)) for a in (i*math.pi/12 for i in range(1, 12))], (c-14.5, y+116.4)], .3, 44)
    T = ((172, 178, 342, 358), (178, 230.5, 317.4, 333.2), (230.5, 282.6, 292.4, 307.6), (282.6, 327, 267.2, 282.4)); L3 = Polygon([(172, 367), (195.4, 367), (195.4, 342.6), (247, 342.6), (247, 318), (299, 318), (299, 292.6), (327, 292.6), (327, 369), (172, 369)])
    for a, b, y, z in T: schuin(g, [(a, y), (b, y), (b, z), (a, z)], (y, -14), (z, 0), 44)
    g.vlak(unary_union([box(a, z, b, 369) for a, b, y, z in T]), 0, 44, N, [L3]); gat = [[(204.6+x, 352.6-y), (227.6+x, 352.6-y), (204.6+x, 363.4-y)] for x, y in ((0, 0), (52.2, 24.6), (104, 49.6))]; g.vlak(L3, -3, 44, N, [Polygon(q).intersection(K) for q in gat])
    for q in gat:
        v = Polygon(q).intersection(K); g.vlak(v, -8, 44); knip_rand(g, Polygon(q), 'p2.6-4', -3, K, N, 4.6)
    lijn = lambda a, b: Polygon([(172, a+k*155), (327, a), (327, b), (172, b+k*155)]).intersection(K)
    for a, b, u in ((316, 322, 0), (322, 338, 2.4), (338, 351, 0), (351, 356, 2), (356, 365, 3.4), (365, 460, 1)): g.vlak(lijn(a, b), u, 4)
    # Doorsnede over de leuning, met een zuiltje en de trapboom erachter
    X = 142; g.vlak([(120, 197.6), (98, 197.6), (95, 194), (95, 190), (92, 187), (85, 186), (85, 184), (92, 177), (101, 172.6), (112, 170), (118.6, 168), (119.6, 164.5), (125, 164.5), (126, 168), (130, 170), (138, 171.5), (147, 174), (147, 176), (141.4, 181), (141.4, 187), (138, 188), (131, 186), (128, 188), (131, 191), (131, 195), (128, 198)], 0, 14)
    g.vlak((84.6, 153, 147, 178), -14, 34); g.vlak((119.4, 153, 125, 166), -10, 20); g.vlak((97.6, 178, 142, 202.4), -14, 43); afgekant_(g, 97.6, 111, 14, 43, 202, 318, 3.5); g.vlak((110.6, 212, 127, 291), -23.5, 33.5); zuil_1(g, 127, -28.5, 201.6)
    g.vlak([(142, 290), (142, 331), (128, 317), (121, 308), (117, 304), (115.4, 299), (115.4, 290)], -14, 43); g.vlak((111, 307.6, 142, 332), -20, 43); g.vlak([(87, 320), (98, 320), (101, 316), (128, 316), (142, 331), (142, 367), (87, 367)], 0, 43)
    # Plattegrond van stijl en zuiltje
    g.vlak(Point(127, 117).buffer(14.3), -10, 14); g.vlak(Point(127, 117).buffer(11.4), -7, 14); g.vlak(unary_union([Point(127, 117).buffer(8), Polygon([(98, 104), (101, 101), (112, 101), (118, 106.5), (116, 111), (121, 114), (121, 120), (116, 123), (118, 126), (112, 131), (101, 131), (98, 128)])]), 0, 14)


# ---- Figuur 2: een zuiltje met knopkapiteel ----
def fig_2(g):
    c, u = 386.6, -28; doos(g, c-28, c+28, 0, 56, 213, 'r13'); knopkapiteel(g, c, u, 213, 250.6, 16.6, 37, 1.3); doos(g, c-28, c+28, 0, 56, 371, 'r21.4')
    g.draai(c, 350, 0, [(0, 26), *TORUS(0, 9.4, 21.5, 9)[1:5], (9.6, 19.6), *TORUS(9.8, 4.4, 17.8, 2.6), (14.6, 16.6), (93.8, 16.6), *TORUS(94, 5.6, 17, 3), (99.8, 16.6)], u)


# ---- Figuur 3: boogjes op achtkante stijlen ----
KROON_3 = [(-24, 124.4), (12, 124.4), (12, 131), (7.4, 132), (10.6, 134.6), (11, 137.4), (8.6, 140.4), (3, 142.4), (1.6, 144), (4, 148.4), (3.6, 150), (0, 150.4), (0, 158), (-24, 158)]
VOET_3 = [(2, 340), (22, 340), (28, 350), (23, 354.4), (20, 352.6), (20, 357.4), (15.4, 359), (11, 363), (8.4, 366), (8, 374)]


def fig_3(g):
    K = box(447, 158, 651, 280.6); S = (395.7, 498, 600.3, 702.6)
    [balk(g, a, b, KROON_3) for a, b in ((447, 549.6), (550.2, 651))]; [balk(g, a, b, [(4, 298.6), (8, 309), (8, 317), (1, 324), (-24, 324), (-24, 298.6)]) for a, b in ((447, 580.8), (581.4, 651))]; [balk(g, a, b, [*VOET_3, (-29, 374), (-29, 334.6)]) for a, b in ((447, 495.8), (496.4, 651))]
    def opening(a, b):
        boog = lambda c, s: [(c-s*25*math.cos(t), 200.4-24.4*math.sin(t)) for t in (i*math.pi/20 for i in range(11))]
        return Polygon([(a, 320), *boog(a+25, 1), (a+25, 163.2), (b-25, 163.2), *boog(b-25, -1)[::-1], (b, 320)])
    doorbraak(g, K, [opening(a+11, b-11).buffer(6.5, join_style=2) for a, b in zip(S, S[1:])], 6.5, 6.5, 0, 24)
    for c in S[1:3]:
        g.vlak((c-12.6, 280, c+12.6, 298.6), -3, 25); g.vlak(Polygon([(c-12.6, 292), (c-8.4, 289.6), (c-4.2, 287), (c-6, 282.6), (c-8, 280), (c+8, 280), (c+6, 282.6), (c+4.2, 287), (c+8.4, 289.6), (c+12.6, 292), (c+12.6, 298.6), (c-12.6, 298.6)]), 1.4, 4)
        plan(g, [(c-12.6, -.6), (c-5.6, -7.9), (c+5.6, -7.9), (c+12.6, -.6), (c+12.6, 24), (c-12.6, 24)], 334, 315.6); w = lambda s: [(c+s*(12+(38-12)*t), 332.6+7.6*(1-math.cos(math.pi*t))/2) for t in (i/10 for i in range(11))]
        schuin(g, Polygon([*w(-1)[::-1], *w(1), (c+38, 341), (c-38, 341)]).intersection(box(447, 300, 651, 400)), (332.6, 8), (340.6, 22), 29)
    # Doorsnede
    X = 687; snede_(g, [*KROON_3[:-1], (-7, 164.4), (-17.6, 164.4), (-24, 158)], X); snede_(g, [(5, 298.6), (8, 309), (8, 317), (1, 325), (-24, 325), (-24, 298.6)], X); snede_(g, [*VOET_3, (6, 376), (5.6, 382), (-29, 382), (-29, 334.6)], X)
    afgekant_(g, 687, 711, 14, 36, 160, 281, 6.6); g.vlak((684.6, 280.6, 711, 299), -14, 38); g.vlak((679.4, 316, 711, 335), -14, 38); g.vlak([(679.4, 334), (711, 334), (690, 341), (665, 341)], -14, 38); schuin(g, [(687, 158), (711, 158), (711, 178), (687, 178)], (158, -14), (178, -14), 36)


# ---- Figuur 4: spitse driepas-arcade op zuiltjes ----
KROON_4 = [(-38, 127), (14, 127), (16, 129.4), (15.6, 133), (13.4, 134.4), (1.4, 145.4), (0, 146.4), (0, 163), (-38, 163)]
ONDER_4 = [(1, 318.6), (1, 333), (3.6, 334.6), (29, 360), (23, 365), (20, 361.4), (14, 360), (9, 361.6), (5.6, 366.4), (3.6, 374.6), (1, 376)]


def zuil_4(g, c, u, voet=309):
    knopkapiteel(g, c, u, 207, 226.4, 7.6, 15, .62); doos(g, c-13, c+13, -u-13, -u+13, 207, 'r4+.4 h2.4+2.6 r1.4 p2.2-2.6 r1.6'); g.draai(c, 318.4, 0, [(0, 14), (6, 9.6), (6.4, 10), (8, 10), (9.4, 8.6), (9.8, 7.6), (88, 7.6), *TORUS(88.2, 3.8, 7.8, 2.2), (92.2, 7.6)], u)


def fig_4(g):
    K = box(737.6, 146.4, 948.6, 207); S = (680.7, 762, 843.3, 924.6, 1005.9); balk(g, 737.6, 948.6, [*KROON_4[:7], (-38, 146.4)]); balk(g, 737.6, 948.6, [*ONDER_4, (-38, 376), (-38, 318.6)])
    pas = lambda r, d: [unary_union([Point((a+b)/2, 181.5).buffer(15.5+d, 24), Point((a+b)/2-15, 196).buffer(15+d, 24), Point((a+b)/2+15, 196).buffer(15+d, 24)]).intersection(box(0, 0, 2000, 196.1)).union(box((a+b)/2-30-d, 196, (a+b)/2+30+d, 210)) for a, b in zip(S, S[1:])]
    drie = [unary_union([Point(c-7, 159).buffer(12, 20), Point(c+7, 159).buffer(12, 20), Point(c, 171).buffer(11.6, 20)]) for c in S[1:4]]
    g.vlak(K, 0, 7.5, N, [*pas(15.5, 4.8), *drie]); g.vlak(K, -7.4, 38, N, [*pas(15.5, 0), *[krimp_(q, 4) for q in drie]]); [rand_(g, q, 't1.4+.6 h2.8-4', 0, 1, N, 4.6) for q in drie]; [knip_rand(g, q, 't1.6+.8', 0, K, N, 2, 0) for q in pas(15.5, 4.8)]
    for c in S[1:4]: g.vlak([(max(737.6, c-12.4), 196), (c+12.4, 196), (c+12.4, 309), (c+21, 318.6), (max(737.6, c-21), 318.6), (max(737.6, c-12.4), 309)], -18, 38); zuil_4(g, c, -7.5)
    for i in range(7): c = 762+27.1*i; bol(g, c, 142, 6.4, 8, .4, hoog=4, uit=3.4); bloem(g, c, 138.6, 5.4, 5, 5.4, N, 1); bol(g, c, 138.6, 1.7, 1.7, hoog=2, uit=7.6)
    X = 980; snede_(g, [*KROON_4[:-2], (0, 163), (-1.6, 165), (-6, 163.4), (-7.5, 166.6), (-38, 166.6)], X, diep=12); snede_(g, [(1, 318.6), (1, 333.6), (-38, 333.6), (-38, 318.6)], X, diep=12); snede_(g, [(1, 334), *ONDER_4[2:-1], (0, 374), (-3.6, 373), (-4, 383), (-38, 383), (-38, 334)], X, diep=12)
    bol(g, 975, 139, 4.6, 4.8, hoog=5, uit=0); g.vlak((980, 160, 1018, 197), -12, 30); g.vlak((987.4, 160, 1018, 197), -10, 30); g.vlak((980, 180.6, 1018, 197), -14, 40); g.vlak((998, 196, 1018, 318.6), -12, 37); g.vlak((996, 309.6, 1017, 318.6), -10, 37); zuil_4(g, 987.5, -24.5)


# ---- Figuur 5: massief paneel met pilaster ----
KAP_5 = [(-43.5, 415.6), (0, 415.6), (9.5, 426), (9.5, 441), (6, 442.4), (3.4, 442.6), (0, 445.4), (0, 449), (-52.5, 449), (-52.5, 426)]
VOET_5 = [(-52.5, 559), (0, 559), (9.5, 562), (9.5, 593), (-52.5, 593)]


def fig_5(g):
    K = box(171, 420, 412, 580); W = [(100, 471, 194, 543.6), (211.6, 471, 319.4, 543.6), (420, 471, 520, 543.6)]
    [balk(g, a, b, KAP_5, N, 2.4) for a, b in ((171, 368.8), (369.4, 412))]; [balk(g, a, b, VOET_5, N, 2.4) for a, b in ((171, 367.4), (368, 412))]
    for x0, x1 in ((171, 338), (401, 412)): g.vlak((x0, 451, x1, 561.6), -13.6, 43, N, W[:2])
    for v in W[:2]: knip_rand(g, v, 'p2-1 h4-6.6', -13.6, K, N, 8.6); g.vlak(box(*v).intersection(K), -21.2, 42)
    g.vlak((345.8, 451, 393.2, 561.6), 0, 52.5); a = [i*math.pi/16 for i in range(9)]; P = [(0, 451), *[(-8*math.sin(t), 473+5.4*(1-math.cos(t))) for t in a], *[(-8*math.sin(t), 545-5.4*(1-math.cos(t))) for t in a[::-1]], (0, 561.6), (-52.5, 561.6), (-52.5, 451)]
    for x0, x1 in ((337.8, 345.8), (393.2, 401.2)): balk(g, x0, x1, P)
    X = 141.5; snede_(g, KAP_5, X, 1); snede_(g, VOET_5, X, 1); snede_(g, [(-13.6, 449), (-13.6, 467.6), (-15, 469), (-20, 471), (-21.2, 474), (-21.2, 535), (-20, 537.6), (-13.6, 541.4), (-13.6, 559), (-43, 559), (-43, 538), (-38.4, 534), (-38.4, 470), (-43, 466), (-43, 449)], X, 1, diep=10)
    g.vlak((89, 449, 141.5, 559), -10, 34, N, [(133.6, 474, 142, 536)]); g.vlak((133, 473, 141.5, 537), -18, 34)
    for y, s in ((474, 1), (536, -1)): g.vlak(Polygon([(133.6, y), *[(141.5-7.9*math.sin(t), y-s*5.4*math.cos(t)) for t in a], (133.6, y-s*.02)]).buffer(0), -9.4, 12)


# ---- Figuur 6: ovale openingen ----
def fig_6(g):
    T = 'z4.6+6.4 r0+1.4 r8 h3.4+2.2 r0+2 r4'; a = -16.6; x0, x1 = 463.4, 524.8; d = lambda m: (-14-m, 47.2+m); y = doos(g, x0, x1, *d(0), 443, T); dakje(g, x0, x1, *d(0), y, T, 2.4); g.vlak((x0, 443, x1, 557), 14, 47)
    doos(g, 451, 537.4, *d(12.4), 598, 'r23 k6-3 h6-7 r0-1 r7'); doos(g, 505, 551, -4, 37, 443.6, T); g.vlak((x1-3, 443, 551, 557.4), 4, 37); g.vlak((x1-3, 557, 552.4, 600), 5.6, 39)
    regel(g, 550, 672.6, 444.6, T, 0, 33); regel(g, 552, 672.6, 600, 'r36.4 r0-2 r6.6', 3.2, 36); F = box(563.6, 457.8, 672.6, 545); C = (585.4, 620, 654.8); lang = lambda c, r, y0, y1: LineString([(c, y0), (c, y1)]).buffer(r, 20)
    g.vlak((551, 444, 672.6, 558), 0, 33, N, [F]); doorbraak(g, unary_union([lang(c, 23.7, 481.4, 521.2) for c in C]).intersection(F), [lang(c, 13.4, 479.6, 522.6) for c in C], 2.4, 2.4, -.6, 29); g.vlak(F, -5, 28, N, [lang(c, 13, 479.6, 522.6) for c in C])


# ---- Figuur 7: kwartvakken om een ring ----
def fig_7_(g):
    T = 'h7+4.6 r0+1.2 r4 k9.6+5.8 r0+1.4 r4.4'; x0, x1 = 719.6, 789.6; y = doos(g, x0, x1, -18, 52, 438, T); dakje(g, x0, x1, -18, 52, y, T, 5.4); stijl(g, x0, x1, 438, 552, 18, 52, (728.8, 446.4, 779.6, 542.4))
    doos(g, 712, 794, -25.7, 59.7, 601, 'r39.4 r0-3.2 t7+3.2 r0-.8 h3-3.6'); regel(g, 789, 1015.6, 439.4, T, 0, 34); regel(g, 789, 1015.6, 602, 'r37.8 r0-2 t7.2+2.6 r0-.6 h3.4-3', 6.4, 40)
    W = [box(792.6, 443.4, 898.4, 549.4), box(902.2, 443.4, 1008.6, 549.4), box(1012.4, 443.4, 1030, 549.4)]; K = box(789, 439, 1015.6, 553); g.vlak(K, 0, 34, N, W); g.vlak(W[2].intersection(K), -1.4, 33)
    for c, v in ((844.6, W[0]), (954.8, W[1])):
        q = [box(c+(6.6 if s > 0 else -40.5), 497+(6.6 if t > 0 else -40.5), c+(40.5 if s > 0 else -6.6), 497+(40.5 if t > 0 else -6.6)).difference(Point(c, 497).buffer(28.8, 32)) for s in (1, -1) for t in (1, -1)]; doorbraak(g, v, [*q, Point(c, 497).buffer(16.2, 24)], 2.2, 2, -1.4, 33)


# ---- Figuur 8: kruisen in een vierkant ----
def fig_8_(g):
    T = 'z9.6+7.8 r0+1.2 r10 h5.4+3 r0+2.4 r3.2'; x0, x1 = 88.4, 161.2; y = doos(g, x0, x1, -18, 54.8, 701.6, T); dakje(g, x0, x1, -18, 54.8, y, T, 6.6); stijl(g, x0, x1, 701, 827, 18, 54.8, (98.4, 711.6, 151.6, 816.4))
    doos(g, 80, 167.6, -26, 63, 871, 'r37.6 r0-1 h6.4-6.4'); regel(g, 160, 410, 704.4, T, 0, 37); regel(g, 160, 410, 874, 'r38 r0-1 h6-4.4', 5.4, 42); K = box(160, 704, 410, 830)
    W = [box(164.2, 706.8, 281.6, 824.6), box(285, 707.6, 401.8, 826), box(405.4, 707.6, 500, 826)]; g.vlak(K, 0, 37, N, W); g.vlak(W[2].intersection(K), -1.6, 36)
    for i, (c, y) in enumerate(((222.6, 765.8), (343.6, 767.6))):
        F = box(c-51.8, y-52.4, c+51.8, y+52.4); g.vlak(W[i], -1.6, 36, N, [F]); rand_(g, F, 'p3-2.4', -1.6, 1, N, 4.6); doorbraak(g, krimp_(F, 2.9), spaken(c, y, 42.6, 4.6, 5.2), 2.2*i, 2, -4, 34)
    g.knop(343.6, 767.6, 7.8, 'r1.6 r0-.6 h2-2 r.4', -4); g.knop(343.6, 767.6, 5.2, 'k2.4+0 r.4', -2.4)


# ---- Figuur 9: vlechtwerk van gerekte ringen ----
def fig_9(g):
    K = box(436, 712.4, 722, 839.4); O = (398.8, 471, 543.2, 615.4, 687.6, 759.8); R = (434.9, 507.1, 579.3, 651.5, 723.7); M = 775.6
    regel(g, 436, 722, 712.6, 'r0+1.4 r7 z6.4+6 r0+1.2 r15.6 h4.4+3 r0+1 r5', 0, 26); regel(g, 436, 722, 877.4, 'r33 h5-4 r0-1 r.2', 5, 31)
    def ring(c, w, h, r, s):
        """Rechthoek met een boog boven en onder; s is de schouder naast de boog."""
        y = math.sqrt(max(0, r*r-(w-s)**2)); t = M-h; b = Point(c, t+r).buffer(r, 40).intersection(box(c-w+s, 0, c+w-s, t+r-y+.05)); return unary_union([box(c-w, t+r-y, c+w, 2*M-t-r+y), b, Point(c, 2*M-t-r).buffer(r, 40).intersection(box(c-w+s, 2*M-t-r+y-.05, c+w-s, 3000))])
    G = [ring(c, 15.2, 49.2, 12.2, 3) for c in O]; B = [ring(c, 29.2, 63.2, 25, 7.6) for c in O]; g.vlak(K, -6, 26, N, G)
    g.vlak(unary_union(B).intersection(K), -1.6, 7, N, G); g.vlak(unary_union([krimp_(b, 2.6) for b in B]).intersection(K), 0, 3, N, [*G, *[Point(c, M).buffer(9.5, 24) for c in R]]); schijf = lambda c, r: Point(c, M).buffer(r, 32)
    for c in R:
        s = unary_union([schijf(c, 21).intersection(box(c-21, 0, c+6.6, M)), schijf(c, 21).intersection(box(c-6.6, M, c+21, 2000))]).difference(schijf(c, 9.5)); g.vlak(s.intersection(K), 1.2, 6, N, G); g.vlak(schijf(c, 9.6).difference(schijf(c, 7)).intersection(K), -.4, 6); g.vlak(schijf(c, 7.1).intersection(K), -2.4, 6)
        for a, y0, y1, u in ((c-21, M, M+26, 1), (c+9.6, M-26, M, 1)): schuin(g, box(a, y0, a+11.4, y1).difference(unary_union(G)).intersection(K), (y0, 1.2 if a < c else 0), (y1, 0 if a < c else 1.2), 3)
        436 < c-3 and c < 720 and (g.knop(c, M, 6.6, 'k3+1 r.6', -2.4), bol(g, c, M, 2.6, 2.6, hoog=2.4, uit=-1))
    def bloesem(c, half):
        def tak(s=1):
            P = lambda x, y: (c+s*x, y); steel(g, vloei([P(1.6, 741), P(4, 733), P(6.4, 726), P(8.4, 721.4), P(11, 719.4), P(13.4, 721), P(12.4, 723.6)], 4), 1.7, 1, -2.4, 1.4); bol(g, *P(11.6, 722.4), 1.8, 1.6, hoog=2.4, uit=-.4); steel(g, vloei([P(1, 738), P(2.4, 730), P(5, 722)], 4), 1.3, .9, -3, 1.3)
            bloemblad(g, *P(.6, 735), 23, 6.6, s*7, 3, -4, .8); bol(g, *P(4.4, 747), 2.8, 3.4, hoog=3, uit=-6, draai=s*30); steel(g, [P(5.4, 750), P(1, 753.6)], 1, .6, -6, 1.4)
        half or (beide(g, c, tak), bloemblad(g, c, 733, 20.6, 6, 0, 3.6, -3.4, .8), bol(g, c, 748, 2.8, 5, hoog=3.6, uit=-6)); half and tak(half)
    for c, half in ((435.6, 1), (507.1, 0), (579, -1)):
        i = len(g.b.d); g.samen(lambda: bloesem(c, half)); s = json.loads(json.dumps(g.b.d[i:])); g.b.d.append({'g': s, 'm': [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, -1, round(2*(g.H-M), 2)]})


# ---- Figuur 10: trapleuning van krullen ----
KRUL_10 = {   # randen in plaatmaten: elke lijst punten is een vloeiende lijn, een nieuwe lijst begint met een knik
    'S': [[[(752, 758), (750, 764), (754.6, 770.4)], [(754.6, 770.4), (763, 779), (775, 784.2), (787, 788.4), (797.6, 795), (802.6, 802), (803.8, 807)], [(803, 812), (837, 800)], [(832.6, 798), (834.6, 790), (840, 782.4), (850, 773), (860, 765), (870, 756), (879.6, 745.4), (887, 734), (894, 722.6)], [(897.6, 721.4), (904, 712)], [(880, 714), (879.4, 722.6)], [(879.4, 722.6), (874.6, 731.4), (866, 742.6), (858, 750), (847, 758.8), (832, 770.4), (822, 784), (818, 796)], [(814.4, 797), (808, 786), (797, 778.4), (785, 774.2), (775, 770.6), (768, 767), (764.6, 762)]]],
    'V': [[[(804, 733), (838, 721)], [(836.6, 723), (833, 730.6), (837, 739), (846, 744.6), (858, 750)], [(864, 753), (853, 763)], [(847, 759), (833, 751.6), (825.4, 745), (822, 738)], [(819.4, 738.8), (817, 747), (812.6, 758), (806, 768.6), (797, 779)], [(794, 783), (781, 779)], [(785, 775), (793, 767), (801, 757), (807, 746), (807.6, 738.6), (804.6, 733)]],
          [[(866, 752), (857, 762)], [(860, 765), (868.6, 770), (875, 777.4), (877, 786), (875, 795.6)], [(874, 799), (908, 787.6)], [(907, 785), (904, 776), (906.4, 763), (916, 751), (930, 742)], [(934, 738), (920, 733)], [(916.4, 738), (905, 750), (896.6, 764), (891.4, 777.4)], [(888.6, 777.4), (886, 770), (879, 761), (870, 756)]]],
    'K': [[[(803, 806), (836, 795)], [(835.6, 800), (834, 802.6), (839.4, 807), (846, 807.6), (850.6, 804.4)], [(852.4, 799.4), (851, 801), (848, 803), (843, 803), (839, 797), (839.4, 791.4), (844, 786.6), (851, 785), (859, 789), (863, 797), (861.8, 806), (855, 815.4), (843.6, 820), (835, 820), (828, 817), (823.4, 812.4)], [(817, 814.6), (815, 823), (809.4, 830), (801, 834), (791, 833.6), (782, 828.6), (776.4, 821), (776, 812.6), (781, 807), (788, 804.8), (794.6, 807.6), (798, 814), (796.4, 819), (792, 821), (788.6, 820), (786.6, 818)], [(787.6, 820.6), (791, 823.4), (796, 822.6), (801, 819), (804.4, 812.6)]],
          [[(888, 706), (885.4, 701.6), (878, 698.6), (868.6, 698), (861, 701.6), (855, 708.4), (853, 717), (856, 725), (862, 729.4), (868.6, 729.4), (874.4, 726), (877.4, 720), (876.6, 715), (873, 711.6), (868.6, 711.4), (865, 714), (863.4, 718)], [(863.6, 713), (867, 709), (872, 708.6), (876, 711), (878.4, 716)], [(879, 722), (907, 711)], [(905.4, 706), (908.4, 697), (914, 693), (919.4, 694)], [(921.6, 698), (920, 696), (917, 695.4), (913, 698), (911.2, 703), (913, 709.6), (918, 713), (925, 712), (931, 706), (933, 698), (929.4, 689), (921.6, 684.4), (913, 684), (903, 687.6), (896, 696), (894, 703)]]],
    'B': [[[(802, 807), (837, 795.4)], [(837.6, 801.4), (803, 813.4)]], [[(877, 716.6), (908, 705.6)], [(909, 711.6), (878, 723)]]]}


def fig_10(g):
    K = box(749, 600, 1009, 900); k = .3425; D = (143.6, -48.7); onder = lambda x: 853-k*(x-749); boven = lambda x: 739.4-k*(x-749)
    gerend(g, 749, k, lambda: (balk(g, 749, 1009, [(1.6, 739.4), (1.6, 731.4), (3, 728.6), (7, 725), (8, 725), (8, 722), (9, 718), (12.6, 713), (14, 713), (14, 709.6), (-15, 691), (-44, 709.6), (-44, 713), (-38, 725), (-32, 731), (-32, 739.4)]), balk(g, 749, 1009, [(-32, 853), (1.6, 853), (1.6, 865), (3, 869.4), (6.6, 873), (8, 873), (8, 876.4), (11, 878), (11, 890.6), (-41, 890.6), (-41, 878), (-38, 873), (-32, 865)])))
    tussen = Polygon([(749, boven(749)-1), (1009, boven(1009)-1), (1009, onder(1009)+1), (749, onder(749)+1)]); maak = lambda randen, dx, dy: Polygon([(x+dx, y+dy) for r in randen for x, y in (vloei(r, 5) if len(r) > 2 else r)]).buffer(0).intersection(tussen)
    for soort, u, d in (('V', -5, 26), ('S', 0, 29), ('K', .6, 30), ('B', 3, 33)):
        for q in delen(unary_union([maak(r, D[0]*i, D[1]*i) for i in (-1, 0, 1, 2) for r in KRUL_10[soort]])): g.vlak(q, u, d)
    for i in (-1, 0, 1, 2):
        dx, dy = D[0]*i, D[1]*i
        for x0, x1, y, s in ((801, 840, 0, 1), (872, 909, 0, -1)):                                     # de blokjes aan de regels waar de banden op uitkomen
            a, b = x0+dx, x1+dx; r = boven if s > 0 else onder
            g.vlak(Polygon([(a, r(a)-s), (b, r(b)-s), (b, r(b)+s*9.4), (a, r(a)+s*9.4)]).intersection(tussen), 1.6, 32); g.vlak(Polygon([(a+3, r(a+3)+s*9), (b-3, r(b-3)+s*9), (b-3, r(b-3)+s*13.6), (a+3, r(a+3)+s*13.6)]).intersection(tussen), .6, 31)
    trede = lambda x, y: [(x+6.6, y+30), (x+6.6, y+9.6), (x+4.4, y+8.6), (x+4.4, y+7), (x+1.6, y+6.4), (x, y+3.6), (x+1.4, y+.8), (x+4, y)]
    g.vlak([(1007, 817), (998, 817), *trede(994, 817)[::-1][1:-1], (1000.6, 844.6), *trede(912, 843)[::-1], (918.6, 872.6), *trede(831, 871)[::-1], (837.6, 899.6), (826, 899.6), (824, 904), (836, 909), (900, 905), (960, 896), (1000, 886), (1009, 870)], -34, 60)


# ---- Figuur 11: trapleuning met opengewerkt ruitvak ----
def fig_11(g):
    x0, x1 = 95.4, 149; d0, d1 = -10, 43.6; top = doos(g, x0, x1, d0, d1, 967.4, 'k5.4+5 r0+2.4 r4.6 h4+2.4 r0+2 r3.4'); g.vlak((x0, 967, x1, 1118), 10, 43.4); doos(g, x0, x1, d0, d1, 979, 't4+2.4'); doos(g, 83, 158.4, -22.4, 56, 1170, 'r36.6 r0-1 h6-5 r6 r0-3 r3.6'); k = .451
    def leuning():
        balk(g, 149, 311, [(0, 984), (1, 981), (2.4, 980.4), (2.4, 975), (3, 972), (6, 969.4), (7, 969.4), (7, 966), (8, 963.6), (10, 962), (11, 962), (11, 957), (-44, 957), (-44, 962), (-40, 969), (-35, 975), (-33, 984)]); balk(g, 149, 311, [(0, 1112), (1.2, 1113.4), (1.2, 1117.4), (3, 1117.6), (3, 1122), (4.4, 1122), (4.4, 1136.4), (-37, 1136.4), (-37, 1117), (-33, 1112)])
        K = box(149, 983.6, 311, 1112.6); V = [box(151.4, 984.6, 181.4, 1112), box(184.6, 984.6, 293, 1112), box(296.6, 984.6, 400, 1112)]; g.vlak(K, 0, 33, N, V); x = [191.6+18.76*i for i in range(6)]; y = [992.4+38*i for i in range(4)]
        for v, q in ((V[0], box(156.8, 991.4, 175, 1108)), (V[2], box(302.4, 991.4, 400, 1108))): g.vlak(v.intersection(K), -1.2, 32, N, [q]); g.vlak(q.intersection(K), -5, 30)
        g.vlak(V[1], -1.2, 32, N, [box(a+4.8, b+5.8, c-4.9, d-5.4) for a, c in zip(x, x[1:]) for b, d in zip(y, y[1:])])
        for a in x: g.vlak((a-1.2, y[0]-1.2, a+1.2, y[-1]+1.2), .2, 4)
        for b in y: g.vlak((x[0]-1.2, b-1.2, x[-1]+1.2, b+1.2), .2, 4)
        [bol(g, a, b, 2.8, 2.8, hoog=2.2, uit=.2) for a in x for b in y]
    gerend(g, 149, k, leuning)


# ---- Figuur 12: kruisen met schijven, en de paal met een bol ----
def bolkap(g, c, u, y, r=16.2):
    """Een halve bol op een ingesnoerde voet; y is de bovenkant van de paal."""
    g.draai(c, y, 0, [(0, r-2), (1, r-2.4), (2, r-3.6), (3.4, r-3.4), (4.6, r-1.4), (5.2, r), *[(5.2+(r+4.4)*math.sin(a), r*math.cos(a)) for a in (i*math.pi/20 for i in range(1, 11))]], u)


def fig_12(g):
    a = -10; T = 'r0+1.6 r5 h8.4+5.4 r4.4'; [regel(g, p, q, 988.6, T, 0, 20) for p, q in ((418, 455), (501, 652))]; [regel(g, p, q, 1175, 'r58', 3, 23) for p, q in ((418, 455), (501, 652))]; K = unary_union([box(418, 988, 455, 1117.4), box(501, 988, 652, 1117.4)]); X = [448.6+58.5*i for i in range(4)]; Y = (994.6, 1053.6, 1112.4)
    g.vlak(K, 0, 20, N, [q for x in (419.4, 536.4, 594.9, 653.4) for y in (1024.1, 1083) for q in spaken(x, y, 23.2, 0, 5)])
    for x in X:
        for y in Y:
            k = box(0, 988.6, 454.2, 1117.4) if x < 460 else box(502, 988.6, 652, 1117.4); s = Point(x, y); g.vlak(s.buffer(12.4, 24).intersection(k), 1.2, 4); g.vlak(s.buffer(10.4, 24).intersection(k), 2.4, 4)
            g.vlak(s.buffer(4.2, 16).difference(s.buffer(3, 16)), 3, 3); bol(g, x, y, 3, 3, hoog=1.8, uit=2.4)
    for x in (419.4, 536.4, 594.9, 652.4):
        for y in (1024.1, 1083): k = box(418, 0, 652, 2000); g.vlak(Point(x, y).buffer(5.6, 20).intersection(k), 1.2, 4); g.vlak(Point(x, y).buffer(3, 16).intersection(k), 2.2, 4); 420 < x < 650 and bol(g, x, y, 1.5, 1.5, hoog=1.2, uit=2.2)
    bolkap(g, 478.4, a, 953.6); stijl(g, 454.2, 502, 953.4, 1118, 14, 34, (459.4, 969, 496.8, 1110.6), 'r3.4-1.6 t2+.8 p1.8-1.6', -3.2); doos(g, 448, 505.6, -19, 39, 1174, 'r45 r0-1 h2.4-1.4 r8.6 r0-1 r1.4')
    # Doorsnede, met de paal erachter
    X = 366; r = lambda y0, y1, w: g.vlak((X-w, y0, X+w, y1), 0, 14); g.vlak([(X+s*w, y) for s, l in ((1, 1), (-1, -1)) for w, y in ((17.4, 967), (17.4, 970.4), (15, 973), (14, 980.6), (11, 985.4), (10, 986), (10, 998))[::l]], 0, 14); [r(*q, 10) for q in ((1014, 1028), (1044.6, 1057.6), (1073.6, 1086.6), (1103, 1116))]; r(1115.6, 1171.6, 13)
    g.vlak((X-10, 998, X+10, 1104), -14, 34); bolkap(g, X+.6, -38, 951.6); g.vlak((X-23.6, 951.6, X+24, 1116), -14, 62); g.vlak((X-26.4, 1115, X+26, 1128.6), -12, 64); g.vlak((X-29, 1128, X+28.4, 1171.6), -10, 66)
    g.vlak(unary_union([box(600, 919.6, 732, 946), box(636, 904.6, 693, 962)]), 0, 16)                              # plattegrond van paal en borstwering


# ---- Figuur 13: verdiepte kruisen en een paal met bladwerk ----
def fig_13(g):
    dy = 1.6; K = unary_union([box(677, 972, 843, 1141), box(890, 975, 928, 1143)])
    for p, q, e in ((677, 843, 0), (890, 928, 1.6)):
        k = box(p, 900, q, 1200); y = 974+e; g.vlak((p, y, q, y+7.4), 0, 20); g.vlak((p, y+148, q, y+162), 0, 20); g.vlak((p, y+161.6, q, y+206), 4, 24); R = box(p-300, y+7.4, 842, y+148) if not e else box(891, y+7.4, 1200, y+148); knip_rand(g, R, 's6.4', 0, k, N, 9); F = krimp_(R, 6.4).intersection(k)
        D = [t for c in ((676.6, 740, 803.4) if not e else (925,)) for r in (y+44, y+108) for t in spaken(c, r, 26.4, 0, 4.9)]; g.vlak(F, 0, 8, N, D); g.vlak(F, -8, 20)
    stijl(g, 842.4, 891, 955, 1125, 14, 34, (850.2, 975.4, 883.6, 1116), 'p4.6-3', -3); doos(g, 837, 895.4, -20, 40, 1181, 'r44 r0-1.4 h2-1.4 r10 r0-1.6 r1.6'); k = Klei((855.4, 980.4, 878.6, 1111), .55); M = 1046; c = 867
    for t in (1, -1):
        Y = lambda y: M+t*(y-M)
        for s in (1, -1):
            P = lambda x, y: (c+s*x, Y(y))
            for w in ([(1, 999), (3.6, 995), (4, 989), (5.4, 985.4), (9.6, 985.6)], [(1, 1027.6), (4.4, 1024), (4.8, 1016), (6.6, 1012), (9.6, 1011.4), (10.8, 1014)]): k.streng(vloei([P(*q) for q in w], 5), 3.4, 2.8, .4, 2, 2)
            for w in ([(0, 1002), (5, 1000.8), (11, 1003.6)], [(0, 1034), (5, 1032.6), (11.4, 1035)]): k.streng(vloei([P(*q) for q in w], 5), 3.8, 2.6, .4, 1.6, 2)
            k.bol(*P(4.4, 1046), 2.7, 2.9, 2.6, 0, .4)
        k.bol(c, Y(986), 2.4, 4.6, 3, 0, .4).streng([(c, Y(1000)), (c, Y(1008))], 4, 2.6, .4).streng([(c, Y(1007)), (c, Y(1022))], 2.6, 2.2, .4, .8).bol(c, Y(1029.6), 2.6, 2.6, 2.6, 0, .4).bol(c, Y(1041.6), 2.9, 2.7, 2.6, 0, .4)
    k.bol(c, M, 1.9, 1.9, 3.4, 0, .4).klaar(g, 11, N, .5)
    X = 971; snede_(g, [(0, 976.6), (0, 983), *[(-3.6*math.sin(a), 986.2-3.2*math.cos(a)) for a in (i*math.pi/8 for i in range(9))], (0, 996), (-7.6, 996), (-7.6, 1015.6), (0, 1015.6), (0, 1031), (-7.6, 1031), (-7.6, 1049.4), (0, 1049.4), (0, 1061), (-7.6, 1061), (-7.6, 1080), (0, 1080), (0, 1093.6), (-7.6, 1093.6), (-7.6, 1112.6), (0, 1112.6), (0, 1119), *[(-3.6*math.sin(a), 1122.2-3.2*math.cos(a)) for a in (i*math.pi/8 for i in range(9))], (0, 1140), (4, 1140), (4, 1184), (-23, 1184), (-23, 1140), (-20, 1140), (-20, 976.6)], X)
    g.vlak((957.4, 956, 1005, 1127), -14, 62); g.vlak((954.6, 1126.6, 1007, 1139.6), -12, 64); g.vlak((951.6, 1139, 1010.4, 1184.6), -10, 66)


# ---- Figuur 14: opengewerkt paneel met cartouche ----
def fig_14(g):
    K = box(155, 1276, 377, 1430); cy = 1353; C = (109, 265.2, 421.4); r = 61.8; T = 'p6+4 r16.4 h3+2 r1.6 k2.6-3'; regel(g, 155, 377, 1276.8, T, 2.4, 24.4); regel(g, 155, 377, 1450.6, 'r18.6 p3-4 r.4', 5.6, 27.6)
    F = [box(c-r, cy-r, c+r, cy+r) for c in C]; P = [(183, 191), (340, 348)]; g.vlak(K, 0, 22, N, [*F, *[box(a, 1276, b, 1430) for a, b in P]]); [plan(g, [(a, 0), ((a+b)/2, 3.4), (b, 0), (b, 22), (a, 22)], 1429, 1276) for a, b in P]
    strook = lambda c, a, d, s, t: Polygon([(c+s*x, cy+t*y) for x, y in ((a, a), (a, a-d), (0, -d), (-d, 0), (a-d, a))]).intersection(box(c-a, cy-a, c+a, cy+a))      # |x-y| < d binnen het vierkant a
    boog = [(2, 31), (3, 26.6), (7, 22.6), (14, 19.2), (20.4, 14.2)]; boog = vloei([*boog, *[(y, x) for x, y in boog[::-1]]], 4)
    for c in C:
        k = box(c-40, 0, c+40, 3000); H = [(s, t) for s in (1, -1) for t in (1, -1)]; krt = Polygon([(c+x, cy+y) for x, y in [*[(-x, -y) for x, y in boog][::-1], *[(x, -y) for x, y in boog], *[(x, y) for x, y in boog][::-1], *[(-x, y) for x, y in boog]]]).buffer(0)
        open_ = delen(unary_union([strook(c, 51.6, 19.4, s, t) for s, t in H])); riem = unary_union([box(min(c+s*a, c+s*b), min(cy+t*d, cy+t*e), max(c+s*a, c+s*b), max(cy+t*d, cy+t*e)) for s, t in H for a, b, d, e in ((25, 32.6, 0, 33), (0, 33, 25, 32.6))])
        vol = unary_union([strook(c, r, 34.4, s, t) for s, t in H]); g.vlak(vol.intersection(K), -6.8, 19, N, open_)                                                   # de banden om de hoekopeningen
        for s, t in H:
            v = strook(c, r-3.6, 28.6, s, t).difference(box(c-30, cy-30, c+30, cy+30)); g.vlak(v.intersection(K), -5, 8, N, open_)
            if c == 265.2: treden_(g, strook(c, r, 34.4, s, t).difference(box(c-31, cy-31, c+31, cy+31)), [(1.8, -6.2), (3.4, -5.6)], N, 7.4)
        if c != 265.2: g.samen(lambda: [g.vlak(Point(c+s*r, cy).buffer(10.6, 20).intersection(F[0] if s > 0 else F[2]).intersection(K), -4, 18) for s in ((1,) if c < 200 else (-1,))]); [bol(g, c+s*(r-3.4), cy+d, 2.6, 2.6, hoog=2.2, uit=-4) for s in ((1,) if c < 200 else (-1,)) for d in (-5.6, 0, 5.6)]; continue
        smal = riem.difference(box(c-24.9, cy-24.9, c+24.9, cy+24.9)).difference(krt); g.vlak(smal.intersection(unary_union([*open_, box(c-33, cy-33, c+33, cy+33)])), -3, 18); g.vlak(krimp_(riem, 2.5).difference(krt), -1.4, 6)
        for s, t in H: g.vlak((c+s*31-4, cy+t*31-4, c+s*31+4, cy+t*31+4), -1, 18); piramide(g, (c+s*31-3, cy+t*31-3, c+s*31+3, cy+t*31+3), -1, 2)
        gat = [Point(c, cy).buffer(17.4, 32)]; ruitje = [Polygon([(c+x*21.8+a, cy+y*21.8+b) for a, b in ((0, -2.6), (2, 0), (0, 2.6), (-2, 0))]) for x, y in ((0, 1), (0, -1), (1, 0), (-1, 0))]; g.vlak(krt, -1.6, 20, N, gat); g.vlak(krt.buffer(-1.5), 0, 4, N, [*gat, *ruitje])
        def arm():
            for s in (1, -1): krul(g, c+s*5, cy-32, 3.8, s, 180 if s > 0 else 0, 1.3, .5, vloei([(c+s*3, cy-25), (c+s*1.6, cy-29)], 3), -2)
            for a, l in ((0, 14), (26, 12), (-26, 12), (56, 9.4), (-56, 9.4)): bloemblad(g, c+4*math.sin(math.radians(a)), cy-34, l, 5.2, a, 3, -4, .7)
            g.vlak(Point(c, cy-r).buffer(10.6, 20).intersection(box(c-20, cy-r, c+20, cy)), -4, 18); [bol(g, c+7.4*math.sin(a), cy-r+7.4*math.cos(a), 2.4, 2.6, hoog=2.4, uit=-4) for a in (-1.15, -.4, .4, 1.15)]; bol(g, c, cy-r+2.6, 2.2, 2.4, hoog=2.6, uit=-4); g.vlak((c-3, cy-34, c+3, cy-24), -5, 18)
        [rondom(g, c, cy, a, arm) for a in (0, 90, 180, 270)]
    X = 118; half = lambda P: [(X+w, y) for w, y in P]+[(X-w, y) for w, y in P[::-1]]
    g.vlak(half([(0, 1243), (10, 1243.8), (20.4, 1247.4), (20.4, 1249.4), (18, 1252.4), (17.6, 1269), (13.4, 1275), (11, 1275.4), (11, 1290), (8, 1290.6), (7, 1295), (4, 1300)]), 0, 12); g.vlak(half([(4, 1304), (5.6, 1310), (7.4, 1316), (7.6, 1326), (4, 1334)]), 0, 12); g.vlak(half([(4, 1368), (7.6, 1376), (7.6, 1386), (4.6, 1398)]), 0, 12)
    g.vlak(half([(4, 1403), (8, 1412), (11, 1414), (11, 1426.6), (14, 1427), (16.6, 1431), (16.4, 1449.4)]), 0, 12); g.vlak((X-11, 1289, X+11, 1415), -12, 40, N, [(X-7, 1290, X+7, 1414)]); g.vlak((X-8, 1290, X+8, 1414), -14, 40, N, [(X-4, 1299, X+4, 1404)])


# ---- Figuur 15: ronde opening in een vierkant ----
KROON_15 = [(0, 1284), (.8, 1276.6), (3.4, 1272), (5, 1271), (5, 1266.4), (1.4, 1265), (1, 1250.4), (4.4, 1248.6), (7, 1246.4), (7.4, 1241.6), (10, 1239), (13, 1235), (13.4, 1229), (8, 1225.4), (-29, 1224.6)]


def fig_15(g):
    T = 'h5+4 r0+1.4 t4+1.6 r0-4.6 h1.4-1 r13 h2.6+3 r0+1.6 t4+2 r1.4+1.4 z6.8+5.6 r0+2 r6.4'; x0, x1 = 501.8, 557.6; y = doos(g, x0, x1, -18, 37.8, 1275.6, T); dakje(g, x0, x1, -18, 37.8, y, T, 2.4, 13); stijl(g, x0, x1, 1275, 1394, 18, 37.8, (508, 1282, 551, 1388), 'p6.6-5', -5)
    doos(g, 492.6, 564.4, -26.6, 46.4, 1454, 'r53.6 r0-1.4 h6.6-7.4'); K = box(556, 1281, 730, 1395); dy = 2.6; balk(g, 556, 730, [*KROON_15[1:], (-29, 1274), (-26, 1274), (-26, 1281)], N, dy); g.vlak([(560, 1400), (730, 1400), (730, 1445.4), (587, 1445.4), (580, 1447.4), (576, 1451), (574.6, 1455), (560, 1455)], 3.6, 31); balk(g, 556, 730, [(0, 1394), (.6, 1396), (3.6, 1400.4), (-31, 1400.4), (-31, 1394)])
    V = [box(562.4, 1284, 667.4, 1390.6), box(678, 1284.6, 783, 1391.6)]; g.vlak(K, 0, 26, N, V)
    for c, v in zip((614.8, 731), V):
        y = 1337.4+.8*(c > 700); w = krimp_(v, 7); knip_rand(g, v, 'p7-5', 0, K, N, 6); q = [box(min(c+s*3.2, c+s*42.8), min(y+t*3.2, y+t*43), max(c+s*3.2, c+s*42.8), max(y+t*3.2, y+t*43)).difference(Point(c, y).buffer(29.4, 40)) for s in (1, -1) for t in (1, -1)]
        doorbraak(g, w.intersection(K), [*q, Point(c, y).buffer(26.4, 40)], 4.6, 3.6, -5, 26); gr = unary_union([Point(c, y).buffer(28.6, 40).difference(Point(c, y).buffer(27.2, 40)), w.difference(krimp_(w, 1.6))]); g.vlak(gr.intersection(K), -4, 6)
        for s in (box(c-.9, y-43, c+.9, y-29), box(c-.9, y+29, c+.9, y+43), box(c-43, y-.9, c-29, y+.9), box(c+29, y-.9, c+43, y+.9)): g.vlak(s.intersection(K), -4, 6)
    X = 438.6; snede_(g, [(0, 1280), *KROON_15[1:], (-29, 1274), (-25.6, 1274), (-25.6, 1295), (-7.6, 1295), (-5, 1290), (-4, 1285.4)], X, 1); snede_(g, [(-25.6, 1325.6), (-7.6, 1325.6), (-4.4, 1329), (-4.4, 1337.6), (-7.6, 1341), (-25.6, 1341)], X, 1)
    snede_(g, [(-26, 1372), (-7.6, 1372), (-4.4, 1380), (-.8, 1385), (-.4, 1392.4), (3.6, 1393), (3.6, 1440), (-31, 1440), (-31, 1391), (-26, 1391)], X, 1); g.vlak((412.8, 1294, 434.4, 1373), -14, 30, N, [(412, 1296, 431, 1325), (412, 1341.6, 431, 1371.6)]); y = doos(g, 402, 456.8, 14, 70, 1275.6, T); dakje(g, 402, 456.8, 14, 70, y, T, 2.4, 13)
    g.vlak((438, 1275, 456.8, 1394), -14, 70); doos(g, 395, 463.4, 7, 77, 1451, 'r51 r0-1.4 h6.6-5.4')


# ---- Figuur 16: ringen van krullen ----
KROON_16 = [(46, 1250), (46, 1252.4), (43, 1255), (41, 1258.4), (37.6, 1259.4), (37, 1260), (37, 1278), (20, 1278), (20, 1282), (17, 1283), (14, 1287), (11.4, 1295.6), (6, 1296.4), (6, 1300.6), (2.6, 1302), (.6, 1308)]


def ringwerk(g, c, y, K, vol=1):
    """Een ring van vier krullen om vier gebogen vakken, met een vierkante opening in het hart."""
    s = Point(c, y); sectoren = [s.buffer(28.4, 48).difference(s.buffer(17.4, 40)).intersection(box(min(c+a*2.8, c+a*60), min(y+b*2.8, y+b*60), max(c+a*2.8, c+a*60), max(y+b*2.8, y+b*60))) for a in (1, -1) for b in (1, -1)]; hart = box(c-9.8, y-9.8, c+9.8, y+9.8)
    doorbraak(g, s.buffer(28.6, 48).intersection(K), sectoren, 2.2, 1.8, -1.2, 5, None, N, 4.4); [knip_rand(g, hart, [(0, 0), (2.8, -2)], -1.2, K, N, 2.6)]
    band = s.buffer(37, 60).difference(s.buffer(33.6, 60)); knoop = [s.buffer(37.2, 60).difference(box(c-6.4, 0, c+6.4, 3000)).difference(box(0, y-6.4, 3000, y+6.4))]
    g.vlak(band.intersection(knoop[0]).intersection(K), -.4, 5); g.vlak(s.buffer(36, 60).difference(s.buffer(34.6, 60)).intersection(knoop[0]).intersection(K), .8, 2)
    for a in (0, 90, 180, 270):
        if not vol and a == 270: continue
        def arm(halve=0):
            for t in (1, -1):
                if halve and t != halve: continue
                krul(g, c+t*7, y-31, 5.2, t, 90, 1.5, .34, vloei([(c+t*14, y-34), (c+t*10.4, y-35.6)], 3), -1.4)
            halve or (g.vlak([(c-2.2, y-26), (c-2.2, y-34.6), (c-1.4, y-36), (c, y-39), (c+1.4, y-36), (c+2.2, y-34.6), (c+2.2, y-26)], -.4, 5), steel(g, [(c, y-36), (c, y-39)], 1.2, .4, -.4))
        rondom(g, c, y, a, lambda: arm(0 if vol or a == 90 else (1 if a == 0 else -1)))


def fig_16(g):
    X0 = 750; balk(g, 750.4, 926, [(-28, 1250), (37, 1250), (37, 1278), (-28, 1278)]); balk(g, 800, 926, [*KROON_16[7:], (0, 1309), (-28, 1309), (-28, 1277)]); g.samen(lambda: kap_(g, 750.4, 926, 1260, 'r.6+.6 z6+5.6 r0+2.8 r3.4', 37, 28, N, 2, 0))
    K = box(824, 1309, 958, 1412); V = box(831.4, 1315.6, 1100, 1404.6); balk(g, 926, 951, [(6, 1300), (2.6, 1302), (.6, 1308), (0, 1309), (-28, 1309), (-28, 1300)]); W = krimp_(V, 2.6); Y = 1360.4; C = (833.8, 916.4, 999)
    g.vlak(K, 0, 28, N, [V]); knip_rand(g, V, [(0, 0), (.8, .8), (1.8, .8), (2.6, 0), (2.6, -4)], 0, K, N, 5); hart = [box(c-7, Y-7, c+7, Y+7) for c in C]; drie = []
    for m in (875.2, 957.8):
        for t in (1, -1): drie.append(box(m-24, min(Y+t*8, Y+t*38), m+24, max(Y+t*8, Y+t*38)).difference(unary_union([Point(m+s*41.3, Y).buffer(42.1, 60) for s in (1, -1)])))
    vlak_ = W.intersection(K).difference(unary_union([Point(c, Y).buffer(28.4, 48) for c in C])); doorbraak(g, vlak_, drie, 2.4, 1.8, -4, 9, None, N, 8.4); g.vlak(W.intersection(K), -8, 20, N, hart); ringwerk(g, C[1], Y, W.intersection(K)); ringwerk(g, C[0], Y, W.intersection(K), 0)
    x0, x1 = 779.4, 823.6; g.kroon(x0, x1, 1306, 'h7.4+5.4 r0+1.4 r4 r0+3 z12+9.6 r0+1.8 r3.8', 8.6, links=2, rechts=2, diep=28); g.vlak((x0, 1306, x1, 1413), 8.6, 28); g.kroon(768.6, 832.6, 1461.4, 'r40 r0-1 h9-9.4', 18.6, links=2, rechts=2, diep=28); balk(g, 832, 951, [(0, 1411.6), (1, 1415), (4, 1420), (9.6, 1423), (9.6, 1464), (-28, 1464), (-28, 1411.6)])
    X = 977; snede_(g, [(-28, 1252.4), *[(u, y+2) for u, y in KROON_16], (0, 1310), (0, 1318), (-1.6, 1319.4), (-4, 1319.6), (-4, 1325.4), (-1, 1327.6), (.6, 1330), (.6, 1334.6), (-1, 1338), (-4, 1340), (-4.6, 1345), (-6, 1347), (-6, 1352), (-4, 1354), (-4, 1356.6), (-20, 1356.6), (-20, 1310.6), (-28, 1310.6)], X)
    snede_(g, [(-20, 1370.6), (-4, 1370.6), (-6, 1373), (-6, 1379), (-4, 1382), (-4, 1390), (.6, 1391), (.6, 1397.6), (-1, 1400), (-4, 1401), (-4, 1408), (0, 1410), (0, 1415.6), (1, 1419), (4, 1422.6), (9.6, 1425), (9.6, 1466.6), (-28, 1466.6), (-28, 1417), (-20, 1417)], X)
    g.vlak((968.4, 1306, 1005, 1418), -14, 40); g.vlak([(968.4, 1311), (968, 1306), (965.6, 1302.6), (962, 1301.4), (961.6, 1297.6), (958.6, 1297), (955.4, 1289), (951.6, 1284.6), (948.4, 1283.6), (948.4, 1280), (980, 1280), (980, 1311)], -14, 40); g.vlak([(958.6, 1466), (958.6, 1425.4), (963, 1424), (966.4, 1420), (966.6, 1415.6), (980, 1415.6), (980, 1466)], -14, 40)


@blad('062L', 'Borstweringen: arcaden, opengewerkte panelen en trapleuningen, met doorsneden', (18, 5), 1568)
def _(b, H):
    g = Gevel(b, H); [f(g) for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7_, fig_8_, fig_9, fig_10, fig_11, fig_12, fig_13, fig_14, fig_15, fig_16)]
