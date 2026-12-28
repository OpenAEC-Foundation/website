"""Gugel, plaat II.22: spiegelgewelven. In de plattegronden hangen de holle flanken en de vlakke spiegel boven de kijker; in de doorsneden loopt de achterste flank naar voren.
De plaat is een lijntekening; de kleuren zijn een eigen keuze."""
from i_76_koepelgewelven import *

B_77 = '111L'


def lijn_(naam, vak): return Lijnen(naam, vak, B_77)


class Spiegel:
    """Een spiegelgewelf van onderen gezien: vier holle flanken binnen `vak` rond de vlakke `spiegel`, die `hoog` hoger ligt. Met `veld` alleen het deel dat getekend is."""
    def __init__(s, g, vak, spiegel, hoog, veld=None, stap=6.):
        s.g, s.hoog = g, hoog; a, b, c, d = vak; e, f, h, i = spiegel; s.veld = veld if veld is not None else box(*vak); T = lambda o, r, w: Ton(g, o, r, w, 0., 1., hoog/r, 1, stap)
        s.kap = [(Polygon(q).intersection(s.veld), t) for q, t in (([(a, b), (e, f), (e, i), (a, d)], T(e, e-a, 'x')), ([(c, b), (h, f), (h, i), (c, d)], T(h, c-h, 'x')), ([(a, b), (e, f), (h, f), (c, b)], T(f, f-b, 'y')), ([(a, d), (e, i), (h, i), (c, d)], T(i, d-i, 'y')))]
        s.kap = [(v, t) for v, t in s.kap if not v.is_empty]+[(box(*spiegel).intersection(s.veld), Plat(g, hoog))]; s.vak, s.sp = vak, spiegel

    def vlak(s, q, uit=0., diep=1., mat=WIT):
        q = unary_union(q) if isinstance(q, (list, tuple)) else q
        for v, t in s.kap:
            if q.intersects(v): t.vlak(q.intersection(v), uit, diep, mat)

    def muur(s, dik, uit=8.):
        """De doorgesneden muur rondom."""
        q = box(*s.vak).buffer(dik, join_style=2).difference(box(*s.vak)).intersection(s.veld.buffer(dik, join_style=2)) if s.veld.equals(box(*s.vak)) else box(*s.vak).buffer(dik, join_style=2).difference(box(*s.vak)).intersection(s.veld); gesneden(s.g, q, uit, uit+6)


    def graten(s, mat, b, u):
        """Een smalle rib op de vier graten, van de hoek tot de spiegel."""
        a, y0, c, y1 = s.vak; e, f, h, i = s.sp; z = lambda X, Y: s.hoog*np.sqrt(np.maximum(1-np.maximum(np.abs(X-np.clip(X, e, h))/(e-a), 0)**2, 0))
        for p, q in (((a, y0), (e, f)), ((c, y0), (h, f)), ((a, y1), (e, i)), ((c, y1), (h, i))):
            if s.veld.buffer(1).contains(Point(p)): boogrib(s.g, p, q, z, [(-b, -1), (-b, u), (b, u), (b, -1)], mat, 16, .004)


def schild(g, plek, m, w, hoog, dik, staand=False, mat=WIT, raam=0.):
    """De wand onder een steekkap, op plaats `plek` van de plaat; met `raam` een rond venster van die straal."""
    W = Polygon([(m+w*v, hoog*(1-v*v)) for v in np.linspace(-1, 1, 25)]); a, b = sorted((plek, plek+dik)) if staand else sorted((g.H-plek, g.H-plek-dik)); R = Point(m, hoog*.44).buffer(raam, 6) if raam else Polygon()
    for q, k, t in ((W.difference(R), mat, 0.), (R, GLAS, .5)):
        for e in zonder_gaten(q) if not q.is_empty else []: g.b.d.append([k, 1 if staand else 2, round(a+t, 2), round(b-t, 2), [round(float(v), 2) for x, d in list(e.exterior.coords)[:-1] for v in ((d, g.H-x) if staand else (x, d))]])


def gesneden(g, q, uit=0., diep=8.):
    """Doorgesneden metselwerk met een donker snijvlak."""
    for p in delen(q): g.vlak(p, uit, diep, N); g.vlak(p, uit+.6, .6, LEI)


def vakken(K, V, D, kleur, lijn=GOUD, basis=WIT, groot=45., smal=2.8, diep=4., uit=1.2, zak=1.4, naad=.7):
    """Een verdeeld gewelfvlak: de getekende lijnen worden lijstjes en wat ze insluiten wordt een verdiept vak in de kleur `kleur`(vak). Onderbrekingen in een lijn tot twee keer `naad` tellen als gesloten."""
    d = [p for p in delen(D.intersection(V)) if p.area > .35]; dicht = unary_union(d).buffer(naad).buffer(.15-naad); R = [q for r in delen(V.difference(dicht)) if r.area > groot for q in delen(r.buffer(-1.3).buffer(1.2, join_style=2)) if q.area > groot and q.area > .7*q.convex_hull.area and not q.buffer(-smal).is_empty]
    R = [(r.buffer(.3), kleur(r)) for r in R]; P = [r for r, m in R if m is not None]
    K.vlak(V.difference(unary_union(P)) if P else V, 0, diep, basis)
    for m in {m for _, m in R if m is not None}: K.vlak([r for r, n in R if n == m], -zak, diep-zak, m)
    K.vlak(d, uit, uit, lijn)


def lijstwerk(g, x0, x1, L, diep, links=True, rechts=True, mat=WIT):
    """Een kroonlijst op de achterwand die langs de zijwanden naar voren loopt: [(y0, y1, uitsteek)]."""
    for a, b, u in L:
        g.vlak(box(x0, a, x1, b), -diep+u, u+3, mat)
        if links: g.vlak(box(x0, a, x0+u, b), 0, diep-u, mat)
        if rechts: g.vlak(box(x1-u, a, x1, b), 0, diep-u, mat)


def facetten(g, Q, dik=3., mat=WIT):
    """Een gebogen vlak uit driehoeken: elke driehoek is drie punten (x, y, diepte)."""
    d = []
    for t in Q:
        p = np.round(np.array(t, float), 1); (ax, ay), (bx, by) = p[1, :2]-p[0, :2], p[2, :2]-p[0, :2]; n = ax*by-ay*bx
        if abs(n) < .15: continue
        c = np.linalg.solve(np.c_[p[:, :2], np.ones(3)], p[:, 2]); d.append({'g': [[mat, 0, 0, dik, [round(float(v), 3) for x, y, _ in (p if n < 0 else p[::-1]) for v in (x, g.H-y)]]], 'm': [1, 0, 0, 0, round(float(c[0]), 7), 1, round(-float(c[1]), 7), round(float(c[2]+c[1]*g.H), 4), 0, 0, 1, 0]})
    g.b.d.append({'g': d, 'n': 1})


# ---- 1 en 2: verdeelde flanken ----
def fig_1a(g):
    K = Ton(g, 230, 123, 'y', 161-113, 1., 113/123, 1, 5); D = lijn_('1a', (60, 84, 250, 264)); P = [(84, 230), (84, 214), (86, 196), (89, 180), (95, 164), (103, 150), (113.6, 137), (126, 126), (141, 117.4), (158, 111), (176, 108), (196, 107)]; V = Polygon(P+[(247.6, 107.2), (247.6, 229.6)]).buffer(0)
    vakken(K, V, D, lambda r: GR if r.area > 700 else None if r.area > 200 else BLAUW, naad=1.5); K.vlak(box(102.6, 189.6, 111.4, 198.4), .5, .5, BLAUW); gesneden(g, Polygon(P+[(196, 88), (185, 87.6), (150, 92), (128, 101), (110, 112), (94, 130), (82, 152), (74, 184), (73.4, 276), (84, 276)]), 0, 161)
    W = Plat(g, 48); f = box(196, 94, 247.6, 107.2); W.vlak(f, 0, 5, WIT); W.vlak([p for p in delen(D.intersection(f)) if p.area > .35], 1.4, 1.4, GOUD); g.vlak(box(196, 90.6, 247.6, 94), 0, 48, WIT); Plat(g, 161).vlak(box(84, 229.6, 247.6, 276), 0, 6, WIT)
    lijstwerk(g, 84, 247.6, ((230, 233, 7), (233, 236, 9), (236, 242.6, 5), (242.6, 246, 3), (250, 252, 1.4), (258, 260, 1.4)), 161, rechts=False); Plat(g, 161).vlak([Point(x, 239.6).buffer(1.7, quad_segs=3) for x in np.arange(92, 247, 4.6)], 7, 3, GOUD)


def fig_2a(g):
    K = Ton(g, 215, 40, 'y', 161-43, 1., 43/40, 1, 6); D = lijn_('2a', (246, 146, 416, 250)); P = [(408.4, 215), (407.6, 206), (404, 197), (397.6, 189), (389, 182.4), (378, 177.6), (366, 175.2), (357, 175)]; V = Polygon(P+[(248.4, 175), (248.4, 215)]).buffer(0)
    vakken(K, V, D, lambda r: RO); gesneden(g, Polygon(P+[(357, 173), (346, 157), (248.4, 157), (248.4, 150), (357, 150), (390, 164), (414.6, 180), (414.6, 278), (408.4, 278)]), 0, 161); W = Plat(g, 118); f = Polygon([(248.4, 157), (346, 157), (357, 173), (357, 175), (248.4, 175)]); W.vlak(f, 0, 5, WIT); W.vlak([p for p in delen(D.intersection(f)) if p.area > .35], 1.4, 1.4, GOUD)
    Plat(g, 161).vlak(box(248.4, 214.8, 408.4, 278), 0, 6, WIT); lijstwerk(g, 248.4, 408.4, ((212, 214, 1.2), (230, 233, 9), (233, 236.6, 11), (236.6, 240, 7), (240, 243, 4), (245, 247, 2)), 161, links=False)


def fig_1b(g):
    K = Spiegel(g, (82, 295, 414, 622), (197, 409, 299, 513), 123, box(82, 295, 247.6, 622), 5); D = lijn_('1b', (70, 286, 250, 634)); W = K.kap[-1][0]; kern_ = box(95.4, 308, 300, 609); vakken(K, K.veld.intersection(kern_).difference(W), D, lambda r: GR if r.area > 700 else BLAUW if r.area > .034*r.length**2 else None, groot=30, smal=1.6, naad=1.5); om = K.veld.difference(kern_); K.vlak(om, 0, 4, WIT); ring_ = lambda a, b: box(82+a, 295+a, 414-a, 622-a).difference(box(82+b, 295+b, 414-b, 622-b)); K.vlak(ring_(9.4, 10.6), 1.4, 1.4, GOUD); K.vlak(ring_(12, 13), 1.4, 1.4, GOUD)
    rij = [box(83.4, y-5.6, 90.4, y+5.6) for y in (322, 345, 368, 391, 421, 441, 461, 481, 501, 531, 553, 575, 597)]+[box(x-w, y-3.5, x+w, y+3.5) for x, w in ((108, 9), (141, 9), (173, 9), (217, 9), (242, 5.6)) for y in (299.9, 617.1)]; K.vlak([q.buffer(1.2, join_style=2).difference(q) for q in rij], 1.4, 1.4, GOUD); K.vlak(rij+[Polygon([(159.6, 521), (159.6, 530.5), (169, 521)]), Polygon([(177, 548.5), (185, 548.5), (185, 540)])], .5, .5, BLAUW)
    f = W.difference(box(207.6, 420, 299, 502)); K.vlak(f, 0, 5, WIT); K.vlak([p for p in delen(D.intersection(W)) if p.area > .35], 1.4, 1.4, GOUD); K.vlak(W.difference(f), -4, 2, BL); K.muur(8.6); K.graten(WIT, 1.4, .8)


def fig_2b(g):
    K = Spiegel(g, (88, 300, 408.6, 621), (127, 340, 369.4, 581), 40, box(248.4, 300, 408.6, 621), 7); D = lijn_('2b', (246, 286, 418, 634)); W = K.kap[-1][0]; vakken(K, K.veld.difference(W), D, lambda r: RO if r.bounds[2] < 409.5 else None); f = W.difference(box(248, 375, 336, 547)); K.vlak(f, 0, 5, WIT); dk = box(248, 351, 361.6, 572).difference(box(248, 365.6, 346.6, 557)); K.vlak(dk, .5, .5, GOUD)
    K.vlak([p for p in delen(D.intersection(dk)) if p.area > .35], 1.6, 1.2, BLAUW); K.vlak([p for p in delen(D.intersection(W.difference(dk))) if p.area > .35], 1.4, 1.4, GOUD); K.vlak(W.difference(f), -4, 2, GE); K.muur(8.6); K.graten(GOUD, 1, .8)


# ---- 3: steekkappen ----
def fig_3a(g):
    D = lijn_('3a', (420, 86, 1060, 352)); y0, h, a, T = 258, 108, 75, 239; K = Ton(g, y0, h, 'y', T-a, 1., a/h, 1, 5); C = ((511, 80), (738, 82), (967, 80)); boog_ = lambda c, w, k, n=22: [(c-w*math.cos(q), y0-k*math.sin(q)) for q in np.linspace(0, math.pi, n+1)]; V = box(431, 150, 1048.6, y0).difference(unary_union([Polygon(boog_(c, w, h)) for c, w in C]))
    band = [V.intersection(box(x, 150, x+13, 256)) for x in (598, 636)]; K.vlak(V, 0, 5, WIT); K.vlak(band, .4, .5, GOUD); dk = unary_union(band); K.vlak([p for p in delen(D.intersection(dk)) if p.area > .35], 1.2, .8, BLAUW); K.vlak([p for p in delen(D.intersection(V.difference(dk))) if p.area > .35], 1.2, 1.2, GOUD)
    for c, w in C:
        A, B = boog_(c, w, 83), boog_(c, w, h); Q = []
        for i in range(22): a0, a1, b0, b1 = [(*p, d) for p, d in ((A[i], T), (A[i+1], T), (B[i], float(K.diep(B[i][1]))), (B[i+1], float(K.diep(B[i+1][1]))))]; Q += [(a0, a1, b1), (a0, b1, b0)]
        facetten(g, Q, 4, BL); g.boog(c, y0, w-6, 'r1.6+3 k2+1 r2.4-1', -T, 0, 180); g.vlak(Polygon(boog_(c, w, 83)).difference(Polygon(boog_(c, w-6, 77))), -T+.1, 14, WIT); boogrib_(g, c, w, h, y0, K)
    R = Plat(g, 206); R.vlak(scale(ring_v(511, 160, 19, 15, 32), 1, .42), 1, 2, BLAUW)
    W = Plat(g, T-a); f = box(533, 100, 946, 150.4); W.vlak(f, 0, 6, WIT); kop = box(533, 131, 740, 148); W.vlak(kop, .4, .5, GOUD); W.vlak([p for p in delen(D.intersection(kop)) if p.area > .35], 1.2, .8, BLAUW); W.vlak([p for p in delen(D.intersection(f.difference(kop))) if p.area > .35], 1.4, 1.4, GOUD)
    gesneden(g, Polygon([(422, 178), (422, 160), (482, 130), (560, 95), (738, 91), (920, 88), (1000, 122), (1057.4, 150), (1057.4, 172), (1048.6, 172), (1036, 162), (1010, 152), (970, 146), (946, 147), (946, 130), (940, 120), (922, 117), (905, 103), (872, 103), (860, 117), (843, 117), (828, 100), (800, 100), (738, 101), (690, 100), (648, 103), (634, 118), (618, 118), (606, 103), (572, 103), (556, 118), (548, 120), (533, 132), (533, 149), (500, 150), (470, 157), (440, 170), (431, 178)]), 0, T-a)
    for x0, x1 in ((422, 431), (1048.6, 1057.4)): gesneden(g, box(x0, 160, x1, 345), 0, T)
    zuil_ = lambda x: g.b.d.append([WIT, 6, x, round(T+8, 1), [round(float(v), 1) for r, y in ((0, 350), (11, 350), (11, 316), (12.6, 315), (12.6, 312), (11.4, 311), (12, 306), (15, 302), (15.6, 300), (0, 300)) for v in (r, g.H-y)], 0, 0, 0])
    for x in (605, 641, 835, 871):
        zuil_(x)
        for k in range(-3, 4): r = 11*math.sin(k*.42); g.vlak(box(x+r-.6, 317, x+r+.6, 349), -T-8+11*math.cos(k*.42)+.5, 1, N)
    for c in (623, 853):
        for a_, b_, w, u in ((258, 261, 44, 10), (261, 265, 41, 8), (265, 270, 37, 5), (270, 274, 33.6, 2), (274, 286, 31, 0), (286, 289.6, 33, 2), (289.6, 294, 32, 1), (294, 300, 34, 3)): g.vlak(box(c-w, a_, c+w, b_), -T+12+u, 36+2*u, WIT)
    for x0, x1, s in ((431, 442, 1), (1037.6, 1048.6, -1)):
        for a_, b_, u in ((258, 262, 11), (262, 267, 7), (267, 274, 4), (286, 290, 3), (299, 303, 6), (303, 308, 3)): g.vlak(box(x0, a_, x0+u, b_) if s > 0 else box(x1-u, a_, x1, b_), -T+12, 36, WIT)


def boogrib_(g, c, w, h, y0, K):
    """De graat tussen steekkap en flank, als smalle lijst langs de snijlijn."""
    P = [(c-w*math.cos(q), y0-h*math.sin(q)) for q in np.linspace(.06, math.pi-.06, 40)]; Q = [(c-(w+3)*math.cos(q), y0-(h+3)*math.sin(q)) for q in np.linspace(.06, math.pi-.06, 40)]; K.vlak(Polygon(P+Q[::-1]).buffer(0), 2, 2.4, GOUD)


def kappen_(g, vak, sp, boven, zij, hoog):
    """Vlakken van een spiegelgewelf met steekkappen: flanken en kappen zijn parabolisch, zodat ze elkaar precies op de getekende graten snijden. Geeft [(vlak, Schol)]."""
    a, b, c, d = vak; e, f, h, i = sp; uit = []; kap = []
    for y, y_, s in ((b, f, 1), (d, i, -1)):
        for m, w in boven: q = Polygon([(m-w, y), (m+w, y), (m, y_)]); kap.append(q); uit.append((q, Schol(g, m, y, (hoog, 0, 0, -hoog/w**2, 0))))
    for x, x_ in ((a, e), (c, h)):
        for m, w in zij: q = Polygon([(x, m-w), (x, m+w), (x_, m)]); kap.append(q); uit.append((q, Schol(g, x, m, (hoog, 0, 0, 0, -hoog/w**2))))
    alle = unary_union(kap)
    for q, S in ((box(e, b, h, f), Schol(g, e, f, (hoog, 0, 0, 0, -hoog/(f-b)**2))), (box(e, i, h, d), Schol(g, e, i, (hoog, 0, 0, 0, -hoog/(d-i)**2))), (box(a, f, e, i), Schol(g, e, f, (hoog, 0, 0, -hoog/(e-a)**2, 0))), (box(h, f, c, i), Schol(g, h, f, (hoog, 0, 0, -hoog/(c-h)**2, 0)))):
        r = q.difference(alle)
        if not r.is_empty: uit.append((r, S))
    return uit


def fig_3b(g):
    D = lijn_('3b', (420, 352, 1060, 884)); sp = (510, 452, 966, 788); vak = (431, 383, 1046.6, 858); L = kappen_(g, vak, sp, ((511, 80), (738, 82), (966, 80)), ((453.6, 71), (622, 69), (788, 70)), 108); M = Plat(g, 108)
    donker = unary_union([box(514, 457, 748, 475), box(514, 457, 532, 630), box(431, 531, 514, 549), box(597, 383, 614, 457), box(634, 383, 651, 457)])
    for V, K in L:
        dk = V.intersection(donker); vakken(K, V.difference(donker), D, lambda r: BL if V.geom_type == 'Polygon' and len(V.exterior.coords) == 4 else GE, groot=150, smal=5)
        if dk.area > 2: K.vlak(dk, 0, 4, GOUD); K.vlak([p for p in delen(D.intersection(dk)) if p.area > .35], 1, 1, BLAUW)
        for p in ((511, 412.6), (738, 412), (966, 411), (462, 455), (462, 622), (1015, 451), (1014, 620), (462, 789), (1013.6, 787), (511, 829), (738, 829), (964, 828.6)):
            s_ = Point(p).buffer(13.6)
            if V.contains(s_): K.vlak(s_, .3, .5, GE if p[0] > 520 or p[1] > 460 else ROOD); K.vlak([q for q in delen(D.intersection(s_)) if q.area > .35], 1.2, .8, GOUD)
    v = box(*sp); binnen = box(549, 490, 929, 754); rand_v = v.difference(binnen); car = Polygon([(690, 572), (786, 572), (786, 581), *((798+40*math.sin(q)+4, 622-40*math.cos(q)) for q in np.linspace(.1, math.pi-.1, 24)), (786, 663), (786, 674), (690, 674), (690, 663), *((676-40*math.sin(q)-2, 622+40*math.cos(q)) for q in np.linspace(.1, math.pi-.1, 24)), (690, 581)]).buffer(0)
    vakjes = [(x, y) for y in (530, 592, 651.6, 713) for x in (587, 647, 706.6, 767, 827, 887) if y in (530, 713) or x in (587, 887)]; hol = unary_union([box(x-26, y-25, x+26, y+25) for x, y in vakjes]); M.vlak(rand_v, 0, 5, WIT); dk = rand_v.intersection(donker.union(box(533, 476, 740, 490)).union(box(533, 476, 549, 624))); M.vlak(dk, .4, .5, GOUD); M.vlak([p for p in delen(D.intersection(dk)) if p.area > .35], 1.2, .8, BLAUW); M.vlak([p for p in delen(D.intersection(rand_v.difference(dk))) if p.area > .35], 1.4, 1.4, GOUD)
    rooster = binnen.difference(hol).difference(car); links = box(549, 490, 740, 628); M.vlak(rooster, 0, 5, WIT); r2 = rooster.difference(car.buffer(10)); M.vlak(rooster.intersection(links), .4, .5, GOUD); M.vlak([p for p in delen(D.intersection(rooster.intersection(links))) if p.area > .35], 1.2, .8, BLAUW); M.vlak([p for p in delen(D.intersection(r2.difference(links))) if p.area > .35], 1.4, 1.4, GOUD); M.vlak([p for p in delen(D.intersection(rooster.difference(r2).difference(links))) if p.area > .35], 1.4, 1.4, GOUD)
    for x, y in vakjes:
        for i, (k, m) in enumerate(((26, WIT), (21.6, GOUD), (17.6, WIT))): b = (21.6, 17.6, 14.4)[i]; M.vlak(box(x-k, y-k*.97, x+k, y+k*.97).difference(box(x-b, y-b*.97, x+b, y+b*.97)), -3*(i+1), 4, m)
        M.vlak(box(x-14.4, y-14, x+14.4, y+14), -11, 3, BLAUW)
        if (x, y) in ((587, 530), (647, 530), (706.6, 530), (587, 592)): M.vlak(ster_v(x, y, 13, 9, 8), -9, 2, GOUD); M.vlak(ster_v(x, y, 8, 5, 8, .39), -7.4, 1.6, GOUD); M.vlak(Point(x, y).buffer(3), -6, 1.4, GOUD)
    M.vlak(car, -6, 3, BL); M.vlak(car.difference(car.buffer(-4)), -3, 3, GOUD); ei = lambda a, b: scale(Point(736.6, 621.6).buffer(1, 24), a, b); M.vlak(ei(42, 25).difference(ei(36, 20)), -4, 2, GOUD); M.vlak(ei(36, 20), -5.2, .8, RO)
    for x0, y0, x1, y1 in ((592, 360, 653.6, 383), (822, 359, 884, 383), (592, 858, 655, 882), (820, 858, 884, 882), (423, 362, 431, 386), (1046.6, 362, 1055, 386), (423, 525, 431, 554), (423, 690, 431, 719), (1046.6, 522, 1055, 550), (1046.6, 688, 1055, 717), (423, 858, 431, 882), (1046.6, 858, 1055, 882)): gesneden(g, box(x0, y0, x1, y1), 14, 24)
    for x0, x1 in ((431, 592), (654, 821), (884, 1046.6)):
        for y0, y1 in ((367, 383), (858, 875)): q = box(x0, y0, x1, y1); m = (x0+x1)/2; S = Schol(g, m, y0, (108, 0, 0, -108/((x1-x0)/2)**2, 0)); S.vlak(q, 0, 6, WIT); S.vlak([p for p in delen(D.intersection(q)) if p.area > .35], 1.2, 1.2, GOUD)
    for m, w in ((453.6, 71), (622, 69), (788, 70)): schild(g, 431, m, w, 108, -5, True); schild(g, 1046.6, m, w, 108, 5, True)


# ---- 4: Nijverheids-Museum te Weenen ----
def fig_4(g):
    K = Ton(g, 785, 54, 'y', 60, 1., 60/54, 1, 5); D = lijn_('4', (82, 656, 398, 884)); P = [(99.4, 785), (102, 774), (107, 763.6), (115, 753), (126, 743.6), (140, 736), (160, 731)]; V = Polygon(P+[(395, 731), (395, 785)]); d_ = lambda v: [p for p in delen(D.intersection(v)) if p.area > .35]; mooi = V.intersection(box(80, 731, 258, 770))
    ei = [scale(Point(x, 750).buffer(1, 16), 17, 12) for x in (203, 299)]+[scale(Point(396, 750).buffer(1, 16), 17, 12).intersection(box(300, 700, 395, 800))]; ruit_ = [box(x-9.6, 742, x+9.6, 758.6) for x in (156.6, 251, 347.4)]; vol = unary_union(ei+ruit_); K.vlak(V, 0, 5, WIT); K.vlak(mooi.difference(vol), .4, .5, GE)
    K.vlak(d_(mooi.difference(vol)), 1.2, .8, ROOD); K.vlak(d_(V.difference(mooi).difference(vol)), 1.4, 1.4, GOUD); K.vlak(ei, .4, .5, BLAUW); K.vlak(ruit_, .4, .5, GR); K.vlak(d_(vol), 1.2, .8, GOUD)
    gesneden(g, Polygon(P+[(160, 712), (156.6, 712), (156.6, 724), (99.4, 724), (99.4, 660), (86, 660), (86, 879), (99.4, 879)]), 0, 120); W = Plat(g, 120); W.vlak(box(99.4, 785, 395, 879), 0, 6, WIT); fr = box(99.4, 779, 395, 785.4)
    lijstwerk(g, 99.4, 395, ((786, 789, 10), (789, 793, 7), (793, 798, 4), (798, 801, 2), (859, 862, 2), (862, 865.6, 3.6)), 120, rechts=False); vakken(Plat(g, 116), box(99.4, 801, 395, 859), D, lambda r: GR if r.bounds[2]-r.bounds[0] > 14 else RO, diep=4, smal=2.2); W.vlak([Point(x, 796).buffer(1.1, quad_segs=2) for x in np.arange(112, 395, 3.4)], 5.4, 1.6, GOUD); K.vlak(fr, .4, .5, BLAUW)
    R = Plat(g, 60); band = box(160, 712, 395, 731); R.vlak(band, 0, 6, WIT); R.vlak(d_(band), 1.4, 1.4, GOUD); lijn_b = [(160, 707.6), (180, 702), (205, 697.6), (230, 695), (252, 694), (395, 694)]; R.vlak(Polygon(lijn_b+[(395, 711), (160, 711)]), -2, 1.2, GLAS); R.vlak(Polygon(lijn_b+[(395, 690.6), (252, 690.6), (228, 692), (203, 694.6), (178, 699), (158, 706)]), 2, 5, STAAL); R.vlak([box(160, 708.6, 395, 712)]+[box(x-.8, max(694, 707.6-(x-160)*.2), x+.8, 709) for x in np.arange(178, 395, 19.6)], 0, 3, STAAL)
    R.vlak([box(a, 660, b, 692) for a, b in ((159, 163), (252.6, 256.6), (346, 350))], 0, 4, STAAL); R.vlak([box(99.4, 670, 395, 672.4)]+[box(x-1.4, 660, x+1.4, 670) for x in (118, 138.6, 184, 208, 232, 278, 302, 325, 372)], -4, 4, STAAL)


# ---- 5: klein spiegelgewelf van bergsteen ----
def fig_5(g):
    K = Spiegel(g, (90, 896, 485, 1336), (134, 938, 443, 1293), 44, None, 8); D = lijn_('5', (86, 892, 490, 1340)); M = Plat(g, 44); buiten, half, binnen = box(90, 896, 485, 1336), box(110, 916.4, 465.4, 1317), box(134, 938, 443, 1293); K.vlak(buiten.difference(binnen), -1.2, 5, LEI); g.vlak(buiten.buffer(5, join_style=2).difference(buiten), 0, 52, N); K.graten(LEI, .5, .2)
    voeg = ((buiten.difference(half), ((126, 211, 288, 367, 458), (118, 160, 219, 292, 374, 447), (925, 1010, 1098, 1150, 1232, 1306), (925, 981, 1032, 1128, 1210, 1302))), (half.difference(binnen), ((157, 222, 296, 326, 430), (148, 231, 317, 350, 421), (948, 1032, 1111, 1180, 1224, 1273), (950, 1046, 1082, 1116, 1185, 1226))))
    zijde = lambda q: ((Polygon([(90, 896), (485, 896), (443, 938), (134, 938)]), 0), (Polygon([(90, 1336), (485, 1336), (443, 1293), (134, 1293)]), 1), (Polygon([(90, 896), (134, 938), (134, 1293), (90, 1336)]), 2), (Polygon([(485, 896), (443, 938), (443, 1293), (485, 1336)]), 3))[q]
    for ring_, V in voeg:
        for q, naden in enumerate(V): r = ring_.intersection(zijde(q)[0]).difference(unary_union([box(a-.4, 890, a+.4, 1340) if q < 2 else box(80, a-.4, 490, a+.4) for a in naden])); K.vlak([p.buffer(-.4, join_style=2) for p in delen(r)], 0, 2, N)
    vk = lambda a, b, c, d: box(a, b, c, d); kader = lambda a, b: a.difference(b); r0, r1, r2, r3, r4 = binnen, vk(153.6, 957.6, 422.6, 1273), vk(161.6, 965.6, 415, 1265.6), vk(178, 982, 398.4, 1249), vk(187.6, 991.6, 388.6, 1239); ov = lambda a, b: scale(Point(288, 1113.6).buffer(1, 32), a, b)
    O = [ov(109, 131.6), ov(92.6, 118), ov(92.6, 118).buffer(-8.5), ov(69, 88), ov(62, 81)]; M.vlak(kader(r0, r1), 0, 6, N); blad_ = kader(r0, r1).intersection(vk(136, 1108, 153.4, 1291).union(vk(136, 1274, 290, 1291))); M.vlak([p for p in delen(blad_.difference(D.intersection(blad_).buffer(-.3))) if p.area > .5], 2, 2, N); M.vlak(kader(r1, r1.buffer(-2.4, join_style=2)), 7, 13, N); M.vlak(kader(r1.buffer(-2.4, join_style=2), r2), 4.6, 11, N); M.vlak(kader(r2, r3), 0, 6, N)
    M.vlak([vk(164.4, y, 175.6, y+5) for y in np.arange(1112, 1250, 7.5)]+[vk(x, 1251.6, x+5, 1263) for x in np.arange(186, 288, 7.5)], 3, 3, N); M.vlak(kader(r3, r3.buffer(-3, join_style=2)).difference(O[0]), 6, 12, N); M.vlak(kader(r3.buffer(-3, join_style=2), r4).difference(O[0]), 3, 9, N); M.vlak(r4.difference(O[0]), -2, 4, N)
    M.vlak(kader(O[0], O[1]), 3, 9, N); s_ = kader(O[0].buffer(-2), O[1].buffer(2)).intersection(vk(170, 1112, 290, 1260)); M.vlak([p for p in delen(s_.difference(D.intersection(s_).buffer(-.3))) if p.area > .5], 4.8, 1.8, N); M.vlak(kader(O[0], O[0].buffer(-1.8)), 5, 2, N)
    for a, b, u in ((0, 2.4, 6), (2.4, 5.6, 9), (5.6, 8.6, 6.6)): M.vlak(kader(O[1].buffer(-a), O[1].buffer(-b)), u, u+6, N)
    M.vlak(kader(O[2], O[3]), 0, 6, N); go = kader(O[2].buffer(-1.4), O[3].buffer(1.4)).intersection(vk(200, 1108, 296, 1230)); M.vlak([p for p in delen(D.intersection(go)) if p.area > .5], 1.8, 1.8, N); M.vlak(kader(O[3], O[3].buffer(-3)), 5, 10, N); M.vlak(kader(O[3].buffer(-3), O[4]), 3, 8, N); M.vlak(O[4], -4, 3, N)
    for x, y in ((203, 1007), (374, 1007), (203, 1223), (374, 1224)): M.vlak(ring_v(x, y, 13, 10.6, 32), 1.4, 3.4, N); M.vlak(Point(x, y).buffer(3.4), 3, 5, N); M.vlak(ster_v(x, y, 10, 6.4, 8), .4, 2.4, N) if (x, y) == (203, 1223) else None
    b_ = Bouw(); beeldwerk(b_, g.H, B_77, (228, 1022, 348, 1200), -44+4, 10, .7, 100, 4, mat=N, buiten=ov(59, 82).buffer(-1)); g.b.d += b_.d


# ---- 6: villa Giulia te Rome ----
def fig_6(g):
    D = lijn_('6', (506, 896, 1034, 1336)); H_ = 104; sx = lambda P: [(1538-x, y) for x, y in P][::-1]; sy = lambda P: [(x, 2230-y) for x, y in P][::-1]; A = [(567.6, 900.6), (574, 925), (583, 945), (595, 966), (610, 987), (628, 1011), (645, 1034), (658, 1050), (681.6, 1072), (693, 1061.6)]; B_ = [(670, 1082), (681.6, 1072), (658, 1050), (650, 1040.6), (625, 1020.6), (600, 1003), (580, 990.6), (555, 978), (530, 966), (510.6, 959.6)]
    boven = Polygon(A+sx(A)); links = Polygon(B_+[(x, 2230-y) for x, y in B_[::-1]]); acht = Polygon([(693, 1061.6), (845, 1061.6), (868, 1082), (868, 1148), (845, 1168.4), (693, 1168.4), (670, 1148), (670, 1082)]); T = lambda o, r, w: Ton(g, o, r, w, 0., 1., H_/r, 1, 4)
    L = ((boven, T(1061.6, 161.6, 'y')), (scale(boven, 1, -1, origin=(769, 1115)), T(1168.4, 161.6, 'y')), (links, T(670, 160, 'x')), (scale(links, -1, 1, origin=(769, 1115)), T(868, 160, 'x')))
    ov = [affinity.rotate(scale(Point(630, 1020).buffer(1, 16), 25, 32), -40), affinity.rotate(scale(Point(908, 1020).buffer(1, 16), 25, 32), 40), affinity.rotate(scale(Point(630, 1210).buffer(1, 16), 25, 32), 40), affinity.rotate(scale(Point(908, 1210).buffer(1, 16), 25, 32), -40)]; O = unary_union(ov)
    kl = lambda r: RO if r.representative_point().within(O) else BL if r.area > 4000 else GR if r.area > 700 and min(r.bounds[2]-r.bounds[0], r.bounds[3]-r.bounds[1]) > 24 else None
    kroon = [(0, 2.4, 9), (2.4, 5, 6.6), (6.4, 9, 6), (9, 11, 4), (12.4, 15.6, 5), (15.6, 18, 3), (19, 21.4, 4), (24.4, 28.6, 2.6)]
    for i, (V, K) in enumerate(L):
        V = V.buffer(0); rand_v = lambda a, b: V.intersection((box(500, 900.6+a, 1040, 900.6+b), box(500, 1329.4-b, 1040, 1329.4-a), box(510.6+a, 890, 510.6+b, 1340), box(1027.4-b, 890, 1027.4-a, 1340))[i])
        vakken(K, V.difference(rand_v(-9, 29)), D, kl, groot=300, smal=4); K.vlak(rand_v(-9, 29), 0, 4, WIT); [K.vlak(rand_v(a, b), u*.5, u*.5, GOUD if j % 2 == 0 else WIT) for j, (a, b, u) in enumerate(kroon)]
    M = Plat(g, H_); glas = box(702, 1094, 834, 1136); vakken(M, acht, D, lambda r: BLAUW if r.within(glas.buffer(4)) else RO, groot=60, smal=2.2, diep=6)


# ---- 7: steekkappen met een lichtraam ----
def fig_7a(g):
    D = lijn_('7a', (110, 1360, 306, 1482)); sp = (139, 1389.6, 275, 1450.4); vak = (117.6, 1368, 298, 1473); L = kappen_(g, vak, sp, ((143, 24.6), (207, 24.6), (271.4, 24.6)), ((1390, 21.6), (1451, 21.6)), 30); M = Plat(g, 30); glas = box(180, 1395, 238, 1444.6)
    for V, K in L: K.t = 6.; vakken(K, V, D, lambda r: GR, groot=22, smal=1.3)
    for x in (143, 207, 271.4): schild(g, 1368, x, 24.6, 30, -3); schild(g, 1473, x, 24.6, 30, 3)
    for y in (1390, 1451): schild(g, 117.6, y, 21.6, 30, -3, True, raam=8.); schild(g, 298, y, 21.6, 30, 3, True, raam=8.)
    vakken(M, box(*sp).difference(glas), D, lambda r: BLAUW if r.area > 200 else None, groot=100, smal=5); M.vlak(glas, -7, 1.4, GLAS); M.vlak([box(180, y-.6, 238, y+.6) for y in (1408, 1420, 1432)]+[box(x-.6, 1395, x+.6, 1444.6) for x in (189.6, 199, 208.6, 218, 228)], -5.6, 1.4, STAAL)
    r = box(113, 1364, 302, 1477).difference(box(*vak)); g.vlak(r, 4, 4, WIT); Plat(g, -4).vlak([p for p in delen(D.intersection(r)) if p.area > .35], 1.2, 1.2, GOUD)


def fig_7b(g):
    D = lijn_('7b', (352, 1384, 488, 1444)); T = 52; d_ = lambda v: [p for p in delen(D.intersection(v)) if p.area > .35]; W = Plat(g, T); ra = [Point(x, 1409.6).buffer(8.6, 12) for x in (389, 450)]; lun = [Polygon([(x-27+3, 1421)]+[(x-26*math.cos(q), 1421-24.6*math.sin(q)) for q in np.linspace(0, math.pi, 24)]).intersection(box(369.6, 1390, 478, 1421)) for x in (389, 450)]; w = box(369.6, 1396.6, 478, 1421)
    K = Ton(g, 1421, 24.6, 'y', T-22, 1., 22/24.6, 1, 8); v = w.difference(unary_union(lun)); K.vlak(v, 0, 4, WIT); K.vlak(d_(v), 1.2, 1.2, GOUD); W.vlak([q.difference(unary_union(ra)) for q in lun], 0, 5, GR); W.vlak(d_(unary_union(lun).difference(unary_union(ra))), 1.4, 1.4, GOUD); W.vlak(ra, -3, 1.4, GLAS); W.vlak(box(369.6, 1421, 478, 1441), 0, 5, WIT)
    lijstwerk(g, 369.6, 478, ((1420, 1423, 3), (1427, 1431, 5), (1431, 1433.6, 7), (1436, 1440.6, 4)), T); [g.vlak(box(x-3, 1423, x+3, 1441), -T+8, 8, WIT) for x in (414, 425)]
    for q in (Polygon([(357, 1388.6), (398, 1388.6), (400, 1394), (398, 1396.6), (384, 1397.6), (374, 1403), (369.6, 1412), (369.6, 1441), (357, 1441)]), Polygon([(484, 1388.6), (440, 1388.6), (438, 1394), (441, 1396.6), (456, 1397.6), (470, 1403), (478, 1412), (478, 1441), (484, 1441)])): gesneden(g, q, 0, T)
    f = box(398, 1388, 441, 1397); Plat(g, 30).vlak(f, 0, 4, WIT); Plat(g, 30).vlak(d_(f), 1.4, 1.4, GOUD); g.vlak(box(398, 1386, 441, 1388.6), 0, 30, STAAL)


# ---- 8: arabesken in de hollen ----
def fig_8a(g):
    D = lijn_('8a', (540, 1382, 756, 1450)); T = 60; d_ = lambda v: [p for p in delen(D.intersection(v)) if p.area > .35]; P = [(551, 1421), (554, 1412), (560, 1405.6), (570, 1401.6), (584, 1400)]; V = Polygon(P+[(712, 1400), (727, 1401.6), (737, 1405.6), (743, 1412), (746.6, 1421)]); K = Ton(g, 1421, 21, 'y', T-20, 1., 20/21, 1, 8); K.vlak(V, 0, 4, GOUD); K.vlak(d_(V), 1, 1, BLAUW)
    W = Plat(g, T); W.vlak(box(551, 1421, 746.6, 1441), 0, 5, WIT); lijstwerk(g, 551, 746.6, ((1420, 1422.6, 3), (1427, 1430, 7), (1430, 1433, 5), (1437, 1440, 3)), T); W.vlak([Point(x, 1424.8).buffer(1.1, quad_segs=2) for x in np.arange(556, 744, 4.4)], 1.6, 1.6, GOUD); f = box(610, 1389, 684, 1400.4); F_ = Plat(g, T-20); F_.vlak(f, 0, 4, GOUD); F_.vlak(d_(f), 1, 1, BLAUW)
    gesneden(g, Polygon([(545, 1389), (616, 1389), (612, 1398), (584, 1400), (570, 1401.6), (560, 1405.6), (554, 1412), (551, 1421), (551, 1441), (549, 1447), (545, 1447)]), 0, T); gesneden(g, Polygon([(752, 1389), (681, 1389), (685, 1398), (712, 1400), (727, 1401.6), (737, 1405.6), (743, 1412), (746.6, 1421), (746.6, 1441), (748, 1447), (752, 1447)]), 0, T); g.vlak(box(616, 1386, 681, 1389), 0, T-20, STAAL)


def fig_8b(g):
    D = lijn_('8b', (808, 1364, 1008, 1474)); K = Spiegel(g, (822, 1377, 996, 1563), (841, 1396, 977, 1544), 20, box(822, 1377, 996, 1470.4), 9); d_ = lambda v: [p for p in delen(D.intersection(v)) if p.area > .35]; W = K.kap[-1][0]; hol = K.veld.difference(W); K.vlak(hol, 0, 4, GOUD); K.vlak(d_(hol), 1, 1, BLAUW); glas = box(870.6, 1435, 946.6, 1470.4); schrift = box(870, 1406, 944, 1417); M = Plat(g, 20)
    M.vlak(W.difference(glas), 0, 4, WIT); M.vlak(d_(W.difference(glas)), 1.2, 1.2, GOUD); M.vlak(schrift, .4, .5, BL); M.vlak(glas, -7, 1.4, GLAS); M.vlak([box(870.6, y-.6, 946.6, y+.6) for y in (1443, 1453, 1462.6)]+[box(x-.6, 1435, x+.6, 1470.4) for x in (881.6, 890, 899, 908, 917, 926, 935.6)], -5.6, 1.4, STAAL); M.vlak(glas.difference(box(872.6, 1437.6, 944.6, 1470.4)), 0, 7, GOUD)
    r = box(815, 1369.6, 1002.6, 1470.4).difference(box(822, 1377, 996, 1480)); g.vlak(r, 4, 12, WIT); Plat(g, -4).vlak(d_(r), 1.2, 1.2, GOUD)


@blad(B_77, 'Spiegelgewelven', (-16, -8), 1556)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1a, fig_1b, fig_2a, fig_2b, fig_3a, fig_3b, fig_4, fig_5, fig_6, fig_7a, fig_7b, fig_8a, fig_8b): f(g)
