"""Gugel, plaat II.8: balkenzolderingen. Drie middeleeuwse houtzolderingen en een moderne, van onderen gezien, met de balken, planken en consoles in doorsnede en van opzij.

De hoogte van de balken volgt uit de doorsneden op dezelfde plaat. De kleuren rood, groen en geel op de planken van figuur 1 noemt Gugel, de verdeling ervan is een eigen keuze.
"""
from i_59_verschillende_vloeren import *

B_63 = '097L'


# ---- Balken met een geprofileerde kant die voor het einde ophoudt ----
def spiegel_63(P):
    """Een half profiel [(afstand uit het hart (negatief), uit), ...] van de rand naar het hart, aangevuld met zijn spiegelbeeld."""
    return [*P, *[(-d, u) for d, u in reversed(P) if d < -.01]]


def boogje_63(cx, cy, r, a0, a1, n=8, ry=None):
    """Punten op een boog; graden met 0 naar rechts en 90 naar beneden op de plaat."""
    return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)), cy+(ry or r)*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]


def balk_63(g, p, q, P, begin=None, eind=None, U=0., zak=4., kop0=(), kop1=(), knip=None, mat=HOUT):
    """Een balk of lat van p naar q op de plaat met het dwarsprofiel P = [(d, uit), ...]; d loopt voor een liggende balk naar beneden en voor een staande naar rechts.
    `begin` en `eind` = [(d, afstand tot het einde), ...] zijn de lijnen waarop het profiel ophoudt; daarbuiten is de balk vol, met de voorkant op U.
    `kop0` en `kop1` = [(afstand tot het einde, uit), ...] is de vorm van het uiterste stuk over de hele breedte. Buiten `knip` valt alles weg."""
    L = math.dist(p, q); ex, ey = (q[0]-p[0])/L, (q[1]-p[1])/L; fx, fy = (ey, -ex) if abs(ey) > .99 else (-ey, ex); P = [(round(d, 2), round(u, 2)) for d, u in P]; S0, S1 = kop0[-1][0] if kop0 else 0, L-(kop1[-1][0] if kop1 else 0); uit = []
    lijn_ = lambda K, d: float(np.interp(d, [k[0] for k in K], [k[1] for k in K])) if K[0][0] <= K[-1][0] else float(np.interp(d, [k[0] for k in K][::-1], [k[1] for k in K][::-1]))
    kn = None if knip is None else Polygon([((x-p[0])*ex+(y-p[1])*ey, -((x-p[0])*fx+(y-p[1])*fy)) for x, y in knip.exterior.coords], [[((x-p[0])*ex+(y-p[1])*ey, -((x-p[0])*fx+(y-p[1])*fy)) for x, y in r.coords] for r in knip.interiors]).buffer(0)

    def zet(pt, a, ka=0., k=1):
        v = Polygon(pt)
        if v.area < .02: return
        v = v if v.is_valid else v.buffer(0)
        for w in ([v] if kn is None or kn.contains(v) else zonder_gaten(v.intersection(kn))):
            if w.area > .02: uit.append([mat, 0, round(a, 4), zak, [round(c, 2) for xy in list(w.exterior.coords)[:-1] for c in xy], *([round(ka, 6), 0, k] if ka else [])])
    for (d0, u0), (d1, u1) in zip(P, P[1:]):
        if d1-d0 < .015: continue
        D = sorted({d0, d1, *(round(k[0], 2) for K in (begin, eind) if K for k in K if d0+.05 < k[0] < d1-.05)}); h = (u1-u0)/(d1-d0)
        for a, b in zip(D, D[1:]):
            s0, s1, t0, t1 = (max(S0, lijn_(begin, a)), max(S0, lijn_(begin, b))) if begin else (S0, S0), None, (min(S1, L-lijn_(eind, a)), min(S1, L-lijn_(eind, b))) if eind else (S1, S1), None
            zet([(s0[0], -a), (t0[0], -a), (t0[1], -b), (s0[1], -b)], -u0+h*d0, h)
            if begin: zet([(S0, -a), (s0[0], -a), (s0[1], -b), (S0, -b)], -U)
            if eind: zet([(t0[0], -a), (S1, -a), (S1, -b), (t0[1], -b)], -U)
    for kop, f in ((kop0, lambda s: s), (kop1, lambda s: L-s)):
        for (s0, u0), (s1, u1) in zip(kop, kop[1:]):
            if s1-s0 < .015: continue
            a, b = sorted((f(s0), f(s1))); h = (u1-u0)/(f(s1)-f(s0)); zet([(a, -P[0][0]), (b, -P[0][0]), (b, -P[-1][0]), (a, -P[-1][0])], -u0+h*f(s0), -h, 0)
    if uit: g.b.d.append({'g': uit, 'm': [round(v, 5) for v in (ex, 0, -fx, p[0], 0, 1, 0, 0, -ey, 0, fy, g.H-p[1])], 'n': 1})


def kops_63(g, v, L=20., uit=0., achter=None):
    """Een doorgesneden balk of plank: het zaagvlak vooraan, `L` mm lang naar achteren en in elk geval zo lang dat de nerf naar achteren loopt."""
    v = g.vorm(v); c = list(v.exterior.simplify(.05).coords); L = max(L, 1.06*max(math.dist(a, b) for a, b in zip(c, c[1:]))); [g.zet(HOUT, 0, round(-uit, 2), round(L-uit, 2), [round(w, 2) for x, y in list(d.simplify(.04).exterior.coords)[:-1] for w in (x, g.H-y)]) for d in zonder_gaten(v)]


def hout_63(doe): return van(HOUT)(doe)


def schuin_63(p, q):
    """Een plaatselijk stelsel: t langs de lijn van p naar q, n loodrecht erop (rechts van een lijn die naar beneden loopt is negatief)."""
    L = math.dist(p, q); e = ((q[0]-p[0])/L, (q[1]-p[1])/L); return lambda t, n: (p[0]+e[0]*t+e[1]*n, p[1]+e[1]*t-e[0]*n)


def zet_63(g, m, doe):
    """Teken `doe` op een eigen vlak en zet het met de matrix m (drie rijen van vier) op zijn plaats; onderdelen met een eigen matrix mogen erin voorkomen."""
    w = Bouw(); w.X = 9e3; doe(Gevel(w, g.H)); M = np.array([*[m[i:i+4] for i in (0, 4, 8)], [0, 0, 0, 1]], float); los = [e for e in w.d if not (isinstance(e, dict) and 'm' in e)]
    if los: g.b.d.append({'g': los, 'm': [round(float(v), 5) for v in m]})
    for e in w.d:
        if isinstance(e, dict) and 'm' in e: g.b.d.append({**e, 'm': [round(float(v), 5) for v in (M@np.array([*[e['m'][i:i+4] for i in (0, 4, 8)], [0, 0, 0, 1]], float))[:3].ravel()]})


# ---- 1: zoldering met een bekleding van twee lagen planken ----
RAND_1 = [(0, 4.2), (1.4, 4.2), (2, 3.2), (3.4, 2.5), (4.8, 3), (5.4, 4), (6.4, 4.2), (7.4, 3.4), (8.6, 3.1), (9.4, 3.6), (10, 4.4), (10, 5)]
LIJST_1 = [(-12.5, 7.4), (-11, 8), (-10.2, 8), (-10, 9.6), (-9, 11.6), (-7.6, 12.6), (-7.6, 13.8), (-6.8, 14.8), (-5.8, 14.4), (-5.4, 15.4), (-4.2, 16.4), (-3, 17.4), (-3, 18), (0, 18)]


def fig_1a(g):
    T = lambda x, y: (x+.0085*(y-320), y-.0045*(x-240)); y0, y1 = 118, 523
    for a, b in ((103, 152.5), (179.5, 228.5), (255, 305), (331, 380.6)):
        w = (b-a)/2; balk_63(g, T((a+b)/2, y0), T((a+b)/2, y1), spiegel_63([(-w+d, u) for d, u in RAND_1]+[(0, 5)]), zak=0)
    for a, b in ((140, 192), (216, 267), (292.5, 343.5)):                                          # de planken erachter, met een overlap onder de voorste
        balk_63(g, T((a+b)/2, y0), T((a+b)/2, y1), [((a-b)/2, 0), ((b-a)/2, 0)], zak=5)
    for y in (199.6, 477.4): balk_63(g, T(94, y), T(386, y), spiegel_63(LIJST_1), zak=-4.6)
    schijven = unary_union([Point(278.6, y).buffer(12.4) for y in (273.6, 341, 410)])
    for naam, vak, delen_ in (('ster', (267.4, 212.5, 290.6, 463), ((schijven, RO), (box(0, 0, 900, 900).difference(schijven), GR))), ('rank', (341.6, 212.5, 366.4, 463), ((box(0, 0, 900, 900), GR),))):
        for d in lijnwerk(B_63, naam, vak, .5, .8, .05, .08, .1):
            for w, m in delen_:
                for q in delen(d.intersection(w)):
                    if q.area > .3: glad(g, lambda: [g.zet(m, 0, -5.5, -4.8, [round(v, 2) for x, y in list(e.exterior.coords)[:-1] for v in (x, g.H-y)]) for e in stukken_(q) if e.area > .02 and e.buffer(-.02).area > 0])


@hout_63
def fig_1b(g):
    g.vlak([(192, 554), (243, 554), (148, 708), (95, 706)], 0, 36); g.vlak([(219.5, 593), (389, 593), (389, 627), (199.5, 627)], -.4, 30)
    for a, b in ((201, 216), (250.5, 326), (363, 389)): kops_63(g, (a, 627.2, b, 633.4), 40)
    e = [(-1, 640.4), (0, 637.4), (2.4, 637), (4.4, 639.6), (6, 638), (9.4, 637.6), (11, 640), (12.6, 637.6), (15.4, 637.8), (16.4, 641)]
    for a, b in ((217, 251), (324.5, 363.5)): kops_63(g, [(a-16.4, 633.6), (b+16.4, 633.6), *[(b+x, y) for x, y in e[::-1]], *[(a-x, y) for x, y in e]], 40)
    # de schuine kant: planken en de lijst c in doorsnede
    f = schuin_63((208, 612), (148, 708)); v = lambda P: [f(t, n) for t, n in P]
    kops_63(g, v([(31, .6), (52, .6), (52, 8), (50, 8), (48, 6.4), (45, 8.6), (43, 7), (36, 7.6), (31, 8)]), 40); g.vlak(v([(80, .6), (113, .6), (113, 9.6), (80, 9.6)]), 0, 34)
    kops_63(g, v([(45, 9), (47, 14), (50, 14.6), (52, 18), (56, 20.6), (60, 21.6), (61, 25.6), (78, 25.6), (79.6, 23), (80, 12), (78, 9.8)]), 30)
    for a, b, u in ((0, 8.4, -4), (8.4, 13.4, -8), (13.4, 18.2, -13)):                            # de lijst c loopt achter de doorsnede door, de knik om
        n = lambda d: ((208.2+.62*d, 640+d), f(113, 9.8+.86*d)); (p0, q0), (p1, q1) = n(a), n(b); g.vlak([(389, 640+a), p0, p1, (389, 640+b)], u, 34); g.vlak([p0, q0, q1, p1], u, 34)


# ---- 2: zoldering uit de dom te Brandenburg ----
DEK_2 = [(-5.8, 0), (-5.8, 1.2), (-5.2, 1.3), (-4.4, 2.2), (-3.6, 1.7), (-2.6, 1.6), (-1.9, 2.4), (-1.2, 1.9), (0, 1.8)]
BINT_2 = [(-11.8, 0), (-11.8, 15), (-10, 17), (-9.8, 22.4), (-9, 24), (-8, 24.6), (-7.4, 23.6), (-6.6, 24.6), (-4.6, 24.6), (-4, 23), (-3, 21.6), (-1.6, 20.8), (0, 20.6)]
MOER_2 = [(-11.6, 24.6), (-11.6, 38.6), (-10.4, 39.4), (-9.8, 41), (-9.6, 42.4), (-8.4, 42.6), (-8, 45), (-6.8, 47.2), (-5.4, 48), (-5.2, 49.6), (-4.2, 50.6), (-3.2, 49), (-1.6, 49.4), (-1, 50.6), (0, 50.6)]


def fig_2a(g):
    X, D = (426.3, 531.6, 639.4), (156, 197.6, 240, 280, 320, 361, 401.6, 443.4)
    for a, b in zip((120, *D), (*D, 470)): balk_63(g, (415, (a+b)/2), (657, (a+b)/2), [((a-b)/2+.2, 0), ((b-a)/2-.2, 0)], zak=4.2)
    for y in D: balk_63(g, (415, y), (657, y), spiegel_63(DEK_2), zak=-.1)
    ronde = [(-11.8, 14), (-9.8, 14), (-9, 16.5), (-4, 16.5), *[(4*math.cos(math.radians(a)), 17+7*math.sin(math.radians(a))) for a in range(180, -1, -20)], (4, 16.5), (9, 16.5), (9.8, 14), (11.8, 14)]
    for x in X: balk_63(g, (x, 116), (x, 469.5), spiegel_63(BINT_2), None, ronde, 24.6, 3, (), [(0, 24.6), (7, 24.6), (7.6, 18), (13, 18), (14, 24.6)])
    balk_63(g, (438.5, 481), (657, 481), spiegel_63(MOER_2), [(-11.6, 24), (-10, 26), (-8.6, 29), (-6.6, 31), (-4.4, 30.4), (-2.4, 28.4), (0, 27.4), (2.4, 28.4), (4.4, 30.4), (6.6, 31), (8.6, 29), (10, 26), (11.6, 24)], None, 50.6, 0, [(0, 50.6), (8.6, 50.6), (10, 38), (20, 38), (21.4, 50.6)])
    kops_63(g, (415, 469.6, 438.4, 492.4), 60, 56)


def krul_63(g, x, y, r, s, U, d, weg):
    """Een ingesneden voluut: een ronde ribbel die in de verdiepte schijf naar binnen draait."""
    steel(g, weg, 1.3, 1.1, U-d, 1.6, HOUT); steel(g, rol_(x, y, r, s, 90, 2.4, .2), 1.3, .8, U-d, 1.6, HOUT); g.knop(x, y, r*.2, 'k1.2+1.4 r1', U-d, HOUT)


@hout_63
def fig_2b(g):
    # de zijkanten van het kinderbint, plat uitgeslagen: onder ligt het hout terug, langs een holle lijst met krullen
    W = {'l': [(415, 580), (440, 580), (447, 578), (449.6, 573), (449.6, 569), (464, 569), (466, 574), (472, 577.6), (477, 574), (479, 569), (492, 569), (493.6, 577), (499, 584), (508, 586), (522, 584.4), (540, 581.4), (556, 580.4), (568, 583), (577, 591), (584, 607.6)], 'r': [(740.6, 607.6), (742, 598), (748, 587), (758, 579), (770, 576), (784, 577), (798, 580), (809, 581)]}
    for (x0, x1), naam, (cx, cy, s) in (((415, 629), 'l', (601, 568, 1)), ((692, 809), 'r', (722, 566, -1))):
        y0 = 543.5 if naam == 'l' else 541; w = vloei([p for p in W[naam]], 4) if naam == 'r' else W['l']; K = Klei((x0, y0, x1, 608), .7); boven = Polygon([(x0, y0), (x1, y0), (x1, 608), *([(584, 608)] if naam == 'l' else []), *(w[::-1] if naam == 'l' else []), *([] if naam == 'l' else [])]) if naam == 'l' else Polygon([(x0, y0), (x1, y0), *w[::-1], (x0, 608)])
        d = K.masker(box(x0, y0, x1, 608).difference(boven)); K.h = np.where(d > 0, 1.6+4.4*np.clip(1-d/9, 0, 1)**2, 6.); r = 17.6
        # de krul met zijn uitloper en de inkeping daaronder
        a = (lambda p: [(cx+s*(x-601), y+(cy-568 if y < 596 else 0)) for x, y in p]); staart = [(580.6, 570), (583.6, 585), (589, 595), (592, 599.4), (594, 598), (599, 589.6), (594, 585), (586, 574)]
        put = unary_union([Point(cx, cy).buffer(r+.6), Polygon(a(staart)).buffer(.8)]); q = K.masker(put); K.h = np.where(q > 0, np.maximum(6-1.4*q, 1.6), K.h)
        K.beperk(box(x0, y0, x1, 607.8).difference(Polygon(a([(584, 609), (592.6, 600), (601, 588.6), (606, 592), (609, 599), (609.6, 604), (613, 606), (616, 608), (616, 609)])))); K.h = np.where(K.binnen, np.maximum(K.h, 1.2), 0); K.klaar(g, 0, HOUT, .5, None, 1, 9, 2); g.vlak((x0+.3, y0+.3, x1-.3, 607.4), -.6, 14, N, [Polygon(a([(584, 609), (592.6, 600), (601, 588.6), (606, 592), (609, 599), (609.6, 604), (613, 606), (616, 608), (616, 609)]))])
        krul_63(g, cx, cy, 13.4, s, 6, 4.4, a([(590, 595.6), (585, 586), (583.6, 574), (587, 562), (594, 556), (601, 554.6)])); X = (430, 468, 504, 544, 580) if naam == 'l' else (739, 775.6)
        for x in X: g.knop(x, 554 if naam == 'l' else 549.6, 3.2, 'r.1+.6 k1+.6 r1', 6)
    kops_63(g, [(629, 541.4), (692, 541.4), (692, 584), (690, 587), (685.6, 588.6), (685.6, 604), (683, 607.6), (670, 607.6), *boogje_63(660.6, 610.6, 9, -24, -156), (651, 607.6), (638, 607.6), (634.6, 604), (634.6, 588.6), (631, 587), (629, 584)], 26); g.vlak((629.4, 584, 691.6, 608), -27, 60)
    # het moerbint van opzij, met een inkeping onderaan en een krul waar de profielen ophouden
    knip = Polygon([(418, 608.6), (737.8, 608.6), (737.8, 682.4), (562.6, 682.4), (551, 671.6), (540, 663), (533.6, 670), (531, 679), (524, 683.6), (418, 683.6)]); put = unary_union([Point(549.4, 642).buffer(17.8), Polygon([(566.6, 640), (566, 650), (560, 663), (551, 671.6), (540, 663), (550, 659), (558, 650)])])
    y = 646; P = [(609-y, 8), (650-y, 8), (650.4-y, 3), (651.6-y, 1), (654-y, 2.6), (656-y, 3), (659-y, 1.4), (660-y, 1), (660.4-y, 6), (664.6-y, 6), (665.4-y, 5), (666-y, 1), (669-y, -1.6), (673-y, -2.6), (677-y, -1.8), (679-y, -.6), (679.4-y, 1.6), (684-y, 1.6)]
    balk_63(g, (418, y), (737.8, y), P, [(650.2-y, 170), (655-y, 154), (660-y, 168), (660.4-y, 172), (666-y, 166.6), (672-y, 160), (678-y, 155.4), (684-y, 153)], None, 8, 40, (), (), knip.difference(put)); g.vlak(put.intersection(knip), 3.4, 40)
    krul_63(g, 549.4, 642, 14, -1, 8, 4.6, [(550, 667), (560, 657), (565, 644), (561, 633), (555, 629), (549.4, 628)]); g.vlak((418, 684, 489.6, 728.6), 0, 40)
    kops_63(g, [(738.4, 608), (809.6, 608), (809.6, 655), *boogje_63(800, 672, 14, -60, -172, 8), (789, 673.6), (793, 674.6), (793, 679), (789.6, 680.6), (785.6, 677.6), (780.6, 680.8), (775, 678), (769, 680.8), (763, 677.6), (759, 680.6), (755, 679), (755, 674.6), (758.6, 673.6), *boogje_63(747.6, 672, 14, -8, -120, 8), (738.4, 655)], 26); g.vlak((738.8, 655, 809.2, 681), -27, 60)


@hout_63
def fig_2c(g):
    for a, b in ((515.6, 563), (563.4, 618.6)): kops_63(g, (a, 711, b, 722), 60)
    P = [(540, 722.3), (540, 725.4), (542.6, 726), (545.4, 730.4), (549, 727.4), (553, 727.4), (556, 731), (560.6, 727.6), (566, 727.6), (571, 731.4), (574, 727.4), (578.4, 727.4), (581.6, 730.4), (584.6, 726.4), (587, 725.6), (587, 722.3)]; kops_63(g, P, 60)


# ---- 3: zoldering in het stadhuis te Nordhausen, met schuin gelegde planken ----
PLANK_3 = [(-10.4, .6), (-9.9, .6), (-9.6, 1.8), (-8.9, 1), (-8.3, 1.1), (-7.9, 2), (-7.3, 1.4), (-7, 1.5), (-6.8, 2.5), (0, 2.5)]
BINT_3 = [(-11, 2), (-11, 10.6), (-10.4, 11.6), (-8.8, 12.6), (-8.6, 14), (-5.8, 14.4), (-5, 17), (-4.4, 18.8), (-3.2, 19.2), (-2.6, 21.6), (-1.4, 24), (0, 24.6)]
MOER_3 = [(-12, 24.8), (-12, 36), (-10.4, 37), (-10, 39.6), (-8.6, 40.6), (-7, 41), (-6.8, 43.6), (-4.6, 44.6), (-3.4, 45), (-3, 47.4), (0, 47.4)]


def fig_3a(g):
    X = (709, 803, 899, 994.2); vak = box(687.6, 112, 1016.4, 518)
    for (a, b), xr, yr, h in zip(((687.6, 709), (709, 803), (803, 899), (899, 994.2), (994.2, 1016.4)), (697, 720, 887, 911, 1007), (128.6, 154, 150.8, 152, 123.4), (.67, -.68, .665, -.69, .68)):
        w = box(a, 112, b, 518); c = 1/math.hypot(1, h); m = (a+b)/2
        for k in range(-5, 18):                                                                  # de voorste planken met hun geprofileerde kanten, en de smallere kieren met de plank erachter
            y = yr+29.5*(k+.5)+h*(m-xr); L = (b-a)/2/c+16
            if y+60 < 112 or y-60 > 518: continue
            p, q = (m-L*c, y-L*h*c), (m+L*c, y+L*h*c); balk_63(g, p, q, spiegel_63(PLANK_3), zak=0, knip=w); balk_63(g, (p[0], p[1]-14.75), (q[0], q[1]-14.75), [(-6, -.2), (6, -.2)], zak=2.4, knip=w)
    stop = [(-11, 5), (-9, 4), (-7, 2), (-5.4, 1.4), (-3.6, 2.4), (-1.6, 5), (0, 6.4), (1.6, 5), (3.6, 2.4), (5.4, 1.4), (7, 2), (9, 4), (11, 5)]; K = [(0, 24.6), (6.6, 24.6), (7.2, 22.6), (8.6, 22), (9.4, 20), (11.6, 20), (12.6, 22), (14, 22), (15, 19), (16.4, 19), (17, 24.6)]
    for x in X:
        balk_63(g, (x, 113), (x, 463.4), spiegel_63(BINT_3), None, [(d, s+17) for d, s in stop], 24.6, 2, (), K); balk_63(g, (x, 487.2), (x, 518), spiegel_63(BINT_3), [(d, s+17) for d, s in stop], None, 24.6, 2, K)
    balk_63(g, (687, 475.2), (1016.4, 475.2), spiegel_63(MOER_3), zak=-20)


@hout_63
def fig_3b(g):
    g.vlak((835.6, 555.4, 1011.6, 561.4), 0, 60, MORTEL); g.vlak((835.6, 561.6, 1011.6, 566), -.6, 59, GROND); g.vlak((835.6, 566.2, 1013, 570.6), .4, 60); g.vlak((835.6, 570.9, 1013, 575.6), 0, 60)
    y = 605; P = [(575.8-y, 14), (590-y, 14), (590.4-y, 12.4), (594.6-y, 11), (595-y, 8), (601-y, 5), (603-y, 6.6), (603.4-y, 3), (609-y, 0), (613-y, -1.6), (613.4-y, 1), (616-y, 1.4), (619.4-y, -.6), (619.8-y, -4), (622-y, -2.6), (624.4-y, -4), (625-y, -8), (631-y, -11), (636.4-y, -12)]
    put = Point(897, 626).buffer(9.4); knip = Polygon([(836, 575.8), (943.6, 575.8), (943.6, 636.4), (920, 636.4), (917, 632.6), (913, 636.4), (909, 630), (905, 636.4), (836, 636.4)])
    balk_63(g, (836, y), (943.6, y), P, None, [(-29.2, 66), *[(yy-y, 943.6-(878+30*math.sqrt(max(0, 1-((632-yy)/42)**2)))) for yy in (590, 592, 595, 599, 604, 610, 618, 626, 632)], (31.4, 35.6)], 14, 30, (), (), knip.difference(put)); g.vlak(put.intersection(knip), -4, 30); g.knop(897, 626, 6, [(0, 0), (.8, 3.4), (2.4, 6), (4.4, 7.4), (6, 7.8)], -4)
    kops_63(g, [(944.4, 575.8), (1004, 575.8), (1004, 598), (998, 603), (995, 604), (994, 608.6), (988, 610), (986.4, 619), (981.6, 621), (979, 630), (974.4, 636.4), (970, 630), (967.6, 621), (962, 619), (960.6, 610), (954.4, 608.6), (953.6, 604), (950.6, 603), (944.4, 598)], 30); g.vlak((945, 598, 1003.4, 636.4), -31, 60); g.vlak((1004.6, 575.8, 1011, 635.4), -31, 60)


@hout_63
def fig_3c(g):
    e = [(0, 710.4), (0, 717), (3, 718.4), (6, 721.4), (9, 717.6), (13, 717), (18, 717.4), (21, 721.6), (24, 718), (29, 717.6), (34, 720.8), (37, 717.6), (40, 720.8)]; k = lambda x, s, y=0: [(x+s*a, b+y) for a, b in e]
    for P in ([(640.4, 710.4), (694, 710.4), *k(694, -1), (640.4, 721.6)], [(759.4, 710.2), (898.6, 710), *k(898.6, -1, -.4), *k(759.4, 1)[::-1]], [(964.6, 709.6), (1017, 709.4), (1017, 719.6), *k(964.6, 1, -1)[::-1]]): kops_63(g, P, 90)
    for a, b in ((651, 799), (861, 1003)): kops_63(g, [(a, 710.1), *vloei([(a, 709.6), (a+13, 703), (a+28, 699.6), (a+50, 698.8), (b-52, 698.8), (b-30, 699.6), (b-14, 703), (b, 709.4)], 5), (b, 710)], 90)


# ---- 4, 5 en 6: profielen van balken en hun eindiging ----
@hout_63
def fig_4(g):
    y = 795; put = Point(123.4, 813.6).buffer(14.6)
    P = [(764-y, 15), (774.8-y, 15), (775.2-y, 11), (780-y, 8.6), (786-y, 4), (789.4-y, 1.6), (790-y, 0), (793-y, 1.6), (796-y, 2), (799.6-y, 1), (800-y, 3), (803-y, -2), (806.6-y, -2.4), (807-y, -5), (812-y, -9), (818-y, -13), (821-y, -13.6), (822-y, -12), (827.4-y, -12)]; Q = lambda s: s-94
    stop = [(775-y, Q(163)), (778-y, Q(155)), (783-y, Q(148)), (788-y, Q(143)), (792-y, Q(141)), (795-y, Q(145)), (799.8-y, Q(160)), (800-y, Q(166)), (803-y, Q(157)), (807-y, Q(150)), (813-y, Q(145)), (820-y, Q(142)), (827.4-y, Q(139))]
    knip = Polygon([(94, 764), (246, 764), (246, 827.4), (139, 827.4), (137, 823), (110, 827.4), (96, 827.4)]).difference(put); balk_63(g, (94, y), (246, y), P, stop, None, 15, 40, (), (), knip); g.vlak(put.intersection(box(94, 764, 246, 827.4)), -6, 40)
    g.knop(123.4, 813.6, 11.6, [(0, 0), (1, 5), (3, 9), (6, 12), (9, 13.4), (11.6, 13.8)], -6); [bol(g, 123.4+6*math.cos(math.radians(a)), 813.6+6*math.sin(math.radians(a)), 2.2, 2.2, hoog=2, uit=5.6) for a in range(0, 360, 60)]
    r = [(312.6, 764), (312.6, 773), (310.6, 776), (309.6, 780), (303, 787), (299.4, 789), (297, 790), (299, 793), (299.4, 797), (298, 800), (294, 803), (294.4, 807), (291.6, 810), (287, 813), (283.4, 818), (283.6, 824), (281.6, 827), (278.6, 827)]; kops_63(g, [*r, *[(558.8-x, b) for x, b in r[::-1]]], 40)


@hout_63
def fig_5(g):
    y = 795; b = 827.4; Q = lambda s: s-341
    P = [(760.6-y, 14), (766-y, 14), (766.4-y, 11), (773-y, 11), (773.4-y, 14), (778-y, 14), (778.6-y, 11), (782-y, 9), (786-y, 8), (788-y, 6), (789-y, 1), (795-y, -1.6), (803-y, -2.6), (812-y, -2), (812.6-y, 0), (815.6-y, 1), (816-y, -4), (820-y, -6.6), (824-y, -10), (827.4-y, -11)]
    boog_ = lambda yy: 464-62*math.sqrt(max(0, 1-((827.4-yy)/49.6)**2)); stop = [(766-y, Q(440)), (773.2-y, Q(449)), (778.2-y, Q(462)), *[(yy-y, Q(boog_(yy))) for yy in (779, 781, 784, 788, 793, 800, 808, 818, 827.4)]]
    balk_63(g, (341, y), (508, y), P, stop, None, 14, 40, (), (), Polygon([(343, 762), (508, 760.6), (508, b), (341, b), (345, 795)]))
    # het uitgestoken blad in de holte, met een knop aan het eind
    K = Klei((402, 780, 500, 827), .6); K.beperk(Polygon([(boog_(v)+2.4, v) for v in np.linspace(827, 779, 14).tolist()]+[(500, 779), (500, 827)])); K.streng(vloei([(408, 826), (418, 808), (434, 794), (452, 787), (468, 787)], 5), 3.4, 13, 9); K.streng(vloei([(415, 826), (426, 809), (440, 798), (456, 791)], 5), 2.4, 10, 6)
    K.vorm(Polygon(vloei([(411, 826), (420, 811), (434, 798), (450, 791), (466, 790), (470, 802), (462, 812), (452, 822), (434, 826), (411, 826)], 4)).buffer(0), 6.4, 9, 1)
    for w, br in (([(424, 821), (432, 814), (442, 809)], 9), ([(436, 811), (446, 803), (458, 797)], 10), ([(430, 822), (444, 818), (456, 816)], 8), ([(446, 813), (458, 809), (468, 806)], 9), ([(438, 803), (450, 796), (462, 792)], 7), ([(456, 819), (468, 815), (478, 811)], 7)): K.blad(vloei(w, 4), br*1.35, 11, 3, 1.6, .4, .34, 3)
    K.bol(472, 797, 10, 10, 17, 0, 2); K.streng(vloei([(480, 789), (489, 797), (490, 808), (482, 816), (468, 818), (458, 814)], 5), 7, 12, 1, 3); K.groef(vloei([(466, 791), (472, 794), (480, 794)], 4), 1.4, 1.4); K.groef(vloei([(464, 797), (472, 801), (480, 800)], 4), 1.4, 1.4); K.klaar(g, -5, HOUT, .5, None, 1, 6)
    r = [(563.4, 760.6), (561, 766), (560.4, 772), (563.4, 777), (563.4, 783), (560.4, 789), (554, 791), (550.6, 794), (548.6, 800), (548, 809), (551.4, 815), (548, 819), (544.4, 824), (539, 827.4), (535.6, 827.4)]; kops_63(g, [*r, *[(1071.2-x, v) for x, v in r[::-1]]], 40)


def chevron_63(g, x0, x1, y, h, steek, u, hoog=1.8, dik=2.6, s=1):
    """Een band met gestoken visgraten."""
    n = round((x1-x0)/steek); t = (x1-x0)/n
    for i in range(n):
        a = x0+t*i+.4; g.vlak(Polygon([(a, y-h/2), (a+dik, y-h/2), (a+dik+t*.52, y), (a+dik, y+h/2), (a, y+h/2), (a+t*.52, y)]) if s > 0 else Polygon([(a+t*.52, y-h/2), (a+t*.52+dik, y-h/2), (a+dik, y), (a+t*.52+dik, y+h/2), (a+t*.52, y+h/2), (a, y)]), u+hoog, 1-u)


@hout_63
def fig_6a(g):
    y = 792; P = [(760.4-y, 16), (771-y, 16), (771.4-y, 13.4), (783.4-y, 13.4), (783.8-y, 16), (786-y, 16.8), (789-y, 16), (789.4-y, 13), (793-y, 12.4), (796-y, 14.6), (799-y, 16), (801.6-y, 15), (802-y, 13), (807-y, 10.4), (810.6-y, 8.4), (811-y, 4), (814-y, 2.4), (815.4-y, 1), (816-y, -2), (818-y, -2.6), (818.4-y, -5), (821-y, -5.6), (823.6-y, -7)]
    balk_63(g, (658.6, y), (837.6, y), P, zak=36); g.vlak((759.6, 799.6, 822.4, 823.6), 16, 34)
    chevron_63(g, 659, 837.6, 777.4, 9.6, 12.7, 13.4); g.vlak((763, 824, 820, 829.6), 13, 34); g.vlak([(763, 830), (820, 830), (819.6, 855), (811, 854), (797, 856), (782, 855), (764, 857.4)], 11, 34)
    for i in range(24): bol(g, 662.6+7.5*i, 799.4, 3.4, 1.2, hoog=.9, uit=15.4) if not 757 < 662.6+7.5*i < 826 else None
    l = [(589, 761), (589, 789), (591.4, 793), (589, 797), (588.6, 801), (591, 807), (595, 811), (607, 811.6), (611, 816), (617.4, 816.6), (618, 821), (620.6, 823.6), (623.6, 823.6)]; kops_63(g, [*l, *[(1247.2-a, b) for a, b in l[::-1]]], 36)


@hout_63
def fig_6b(g):
    y = 796; P = [(760-y, 6), (789.6-y, 6), (790-y, 2), (799-y, 2), (799.4-y, 5), (801-y, 5), (803-y, 2.6), (806-y, 1.6), (808-y, 2.8), (809-y, 5), (813-y, 5.6), (816-y, 4.4), (817-y, 2.6), (819-y, 2.6), (820-y, 4.6), (823-y, 5), (826-y, 3.4), (827-y, 1), (832.6-y, 1)]
    balk_63(g, (866.6, y), (946, y), P, zak=50)
    for i in range(8): bol(g, 871.6+10.1*i, 794.4, 2.4, 5.2, None, -38, 3, 1.4, 1)
    kops_63(g, (952, 759.6, 1009.8, 832.4), 34); g.vlak((946.6, 759.8, 1016, 832), -36, 60)


# ---- 7: een moderne balkenzoldering ----
def console_7(g, mat=N):
    """De natuurstenen draagsteen van opzij in de maten van 7d (muur op x = 897), 40 breed naar achteren; drie ribben met daartussen terugliggende velden."""
    heel = Polygon([(897, 1336), (1009, 1338), (1009, 1341), (1005, 1343.4), *vloei([(1001, 1345), (1000.6, 1348), (1004, 1350), (1007.4, 1353), (1009, 1356.4)], 4), *vloei([(1004, 1356.4), (1006.4, 1363), (1004, 1370), (997, 1375), (988, 1375.4), (977, 1371.4), (972.6, 1369)], 5), *vloei([(972.8, 1371.6), (971, 1374.6), (968, 1375), (965.4, 1373), (965, 1370)], 4), *vloei([(961, 1370), (951, 1380), (940, 1388.4), (927, 1394.8), (911, 1399)], 5), *vloei([(912.6, 1402), (912, 1407), (909, 1410.6), (905, 1412)], 4), (905.6, 1416), (902.6, 1416.6), (900, 1411), (900, 1407), (897, 1405)]).buffer(0)
    gat = [Polygon([(914.6, 1352), (971, 1352.4), (958, 1364), (948, 1378), (936, 1387), (916, 1392.4)]), Point(990, 1361.6).buffer(10.4)]
    loof_ = unary_union([Polygon(vloei(p, 3)).buffer(0) for p in ([(914, 1351), (922, 1357), (929, 1360), (930, 1354), (934, 1353), (937, 1358), (936, 1364), (944, 1362), (949, 1364), (946, 1368), (938, 1370), (931, 1372), (931, 1380), (929, 1384), (925, 1380), (924, 1372), (914, 1374), (914, 1351)], [(946, 1372), (950, 1366), (951, 1361), (946, 1360), (946, 1356), (951, 1355), (954, 1351), (958, 1353), (959, 1358), (954, 1362), (953, 1368), (948, 1376), (946, 1372)], [(930, 1390), (938, 1384), (940, 1376), (935, 1374), (934, 1370), (939, 1370), (944, 1376), (942, 1385), (934, 1391), (930, 1390)])])
    klaver = unary_union([Point(990+5*math.cos(math.radians(a)), 1360+5*math.sin(math.radians(a))).buffer(3.8) for a in (-90, 150, 30)]+[Point(990, 1360).buffer(2.4)])
    open_ = heel.difference(unary_union(gat)); [g.vlak(open_, 0, 8), g.vlak(open_, -32, 40), g.vlak(open_, -16.4, 23.6)]; kern = Polygon(heel.buffer(-2.8, join_style=2).exterior).intersection(box(897, 1330, 996, 1420)).union(box(897, 1337, 905, 1404)); g.vlak(kern, -5, 35)
    for p, q in (((938, 1370), (966, 1402)), ((914, 1376), (928, 1416)), ((984, 1366), (992, 1396))): g.vlak(heel.intersection(LineString([p, q]).buffer(1.9)).difference(unary_union(gat)), -1, 39)
    for d in (0, 32): g.vlak(loof_.intersection(gat[0].buffer(1)), -d-(0 if d else 1.4), d+(6.6 if d else 6)); g.vlak(Point(990, 1361.6).buffer(10.5).difference(klaver).intersection(heel), -d-(0 if d else 1.4), d+(6.6 if d else 6))
    for x0, y0, x1, y1 in ((897, 1336, 901, 1405), (904, 1341, 908, 1398)): g.vlak((x0, y0, x1, y1), 1.4, 8)
    for a, b in ((1336.4, 1338.4), (1342, 1345.4)): g.vlak((901 if a < 1340 else 908, a, 999, b), 1.2, 8)


BALK_7 = [(-13.8, 0), (-13.8, 13.4), (-13.4, 14.8), (-12.2, 15.8), (-11, 15), (-10.4, 13.6), (-10.2, 20), (-9, 20.4), (-8.6, 21.6), (-7.6, 22.2), (-6.4, 21), (-5, 20.6), (-3.6, 21.8), (-3.5, 24), (-2.6, 26.8), (-1.4, 28), (0, 28.6)]
KANT_7 = [(0, 0), (0, 3.6), (1, 4), (1.6, 3.2), (3, 2), (4.4, 1.6), (5, 1), (6.6, .8), (6.6, 0)]
STOP_7 = [(d*s, u) for s, V in ((-1, [(13.8, 33), (12.6, 33), (11.8, 34.4), (11, 35.8), (9.6, 36), (8.6, 34.6), (7.8, 33), (6.4, 32.4), (5.4, 31.6), (4.6, 29.6), (3.4, 28.6), (0, 28)]), (1, [(3.4, 28.6), (4.6, 29.6), (5.4, 31.6), (6.4, 32.4), (7.8, 33), (8.6, 34.6), (9.6, 36), (11, 35.8), (11.8, 34.4), (12.6, 33), (13.8, 33)])) for d, u in V]


def fig_7a(g):
    c, D = 554.6, (1014.4, 1120.4, 1227.2); S = (231.4, 339, 446.8); x1 = 2*c-138.4

    @hout_63
    def doorlopend(h):
        for y0, y1 in ((915, 1016), (1014, 1120), (1120, 1227), (1227, 1304)):                    # planken tegen de zoldering, evenwijdig aan de balken
            V = np.linspace(y0, y1, 5).tolist(); [h.vlak((134, a+.15, 2*c-134, b-.15), 0, 4) for a, b in zip(V, V[1:])]
        for a, b in ((1028.4, 1106.4), (1134.4, 1213), (1241.4, 1330)): knip_rand(h, (138.4, a, x1, b), KANT_7, 0, box(0, 0, 2000, 1304), N, 0)
        for y in D: balk_63(h, (138.4, y), (x1, y), spiegel_63(BALK_7), STOP_7, STOP_7, 20, 3)
        balk_63(h, (138.4, 905.4), (x1, 905.4), [(-13.6, 20), (13, 20)], zak=3)                   # het strijkbint langs de smalle wand
        for x in (*S, c, *(2*c-x for x in S)):                                                    # de steekbinten, in verstek in de eerste balk
            balk_63(h, (x, 918.4), (x, 1015), spiegel_63(BALK_7), [(d, s-7) for d, s in STOP_7], None, 20, 3, knip=Polygon([(x-13.8, 918), (x+13.8, 918), (x+13.8, 1000.4), (x, 1014.2), (x-13.8, 1000.4)]))
        for a, b in ((166, 211), (252, 318), (359, 426), (467, 534)):
            for p, q in ((a, b), (2*c-b, 2*c-a)): balk_63(h, (p, 917.6), (q, 917.6), [(-3, 20), (-2.4, 20.8), (-1.6, 20.4), (.8, 17)], [(-3, 5), (.8, 1)], [(-3, 5), (.8, 1)], 20, -16)
        for a, b in ((138.4, 217.4), (245.4, 325), (353, 432.8), (460.8, 540.6)): [rand_(h, (p, 918.6, q, 1000.4), KANT_7, 0, 1, N, 0) for p, q in ((a, b), (2*c-b, 2*c-a))]
    doorlopend(g)

    def helft():
        # strijkbinten langs de draagmuren, met een afgeschuinde kant tussen de balken
        balk_63(g, (124, 892), (124, 1304), [(-12, 20), (14.2, 20)], zak=3)
        for a, b in ((925, 991), (1034, 1100), (1141, 1206), (1248, 1304)): balk_63(g, (137.4, a), (137.4, b), [(-3.2, 20), (-2.6, 20.8), (-1.8, 20.4), (1, 17)], [(-3.2, 5), (1, 1)], [(-3.2, 5), (1, 1)] if b < 1300 else None, 20, -16)
        weg = [(110, 1304)]                                                                       # de lat langs de wand loopt om de consoles heen
        for y in D[::-1]: weg += [(110, y+9.6), (161.8, y+9.6), (161.8, y-9.6), (110, y-9.6)]
        weg += [(110, 912.2), (161.8, 912.2), (161.8, 893)]
        for x in (*S, c): weg += [(x-9.6, 893), (x-9.6, 942), (x+9.6, 942), (x+9.6, 893)][:4 if x < c-1 else 2]
        weg += [(c, 942)]
        hout_63(lambda h: h.lijst(weg[::-1], [(0, 0), (0, 2.6), (1, 3.2), (1.8, 2.4), (2.8, 1.6), (3.2, 0)], 20, 0, N, -18))(g)
        for y in (902.6, *D): console_plan_7(g, 110, y, 1, 0)
        for x in S: console_plan_7(g, x, 893, 0, 1)
    beide(g, c, helft); console_plan_7(g, c, 893, 0, 1)
    for y in D: roos_7(g, c, y, 14, 21)


def console_plan_7(g, x, y, ex, ey, U=20.2, k=.46):
    """De draagsteen van onderen gezien: (x, y) is het midden tegen de wand, (ex, ey) de richting van de wand af."""
    b = 20*k; zet_63(g, (k*ex, -k*ey, 0, x-897*k*ex+b*ey, 0, 0, k, -U-(g.H-1336)*k, -k*ey, -k*ex, 0, g.H-y+897*k*ey+b*ex), console_7)


def roos_7(g, x, y, r, U):
    """Een gesneden rozet op een ronde schijf: acht bladen om een knop."""
    hout_63(lambda h: h.knop(x, y, r, [(0, 0), (0, 6), (.8, 7), (1.8, 7.2), (2.6, 6.4), (3, 5), (r, 5)], U))(g)
    for i in range(8): bloemblad(g, x+1.6*math.sin(math.radians(45*i)), y-1.6*math.cos(math.radians(45*i)), 9.4 if i % 2 == 0 else 8, 4.6, 45*i, 2.2, U+4.8, 1, HOUT)
    bol(g, x, y, 2.6, 2.6, hoog=2.4, uit=U+5.6, mat=HOUT)


def fig_7b(g):
    c = (231.6, 339.4, 447, 554.6, 662); X1 = 720.6
    # de wand met het geschilderde patroon van klaverkruisen, de rand om de consoles en de balk erboven
    g.vlak((109, 1360, X1, 1452), -1, 12, WIT); rand = [(109, 1360), (X1, 1360), (X1, 1373)]
    for x in c[::-1]: rand += [(x+20.4, 1373), (x+20.4, 1404), (x-20.4, 1404), (x-20.4, 1373)]
    R = Polygon([*rand, (109, 1373)]); veld = box(109, 1360, X1, 1452).difference(R)
    s = 25.2; ruiten = unary_union([LineString([(x-90, 1412-90), (x+90, 1412+90)]).buffer(.7) for x in (128.4+s*i for i in range(-3, 28))]+[LineString([(x+90, 1412-90), (x-90, 1412+90)]).buffer(.7) for x in (128.4+s*i for i in range(-3, 28))]).intersection(veld)
    kruis = []
    for j in range(-2, 5):
        for i in range(-1, 26):
            x, y = 116+s*i+(s/2 if j % 2 else 0), 1412.6+12.5*j; kruis.append(unary_union([Point(x+dx, y+dy).buffer(2.7, 5) for dx, dy in ((5.4, 0), (-5.4, 0), (0, 5.4), (0, -5.4))]+[box(x-5.4, y-2, x+5.4, y+2), box(x-2, y-5.4, x+2, y+5.4)]).buffer(-.5).buffer(.5).simplify(.08))
    grond = veld.difference(unary_union(kruis)); g.vlak(veld, -.7, 1.4, RO); [g.vlak(q.intersection(veld), -.2, 1.2, WI) for q in kruis if q.intersection(veld).area > 2]
    for q in halveer(ruiten, 60): g.vlak(q, -.3, 1.1, GE, klein=.2)
    g.vlak(R, -.4, 1.4, BR)
    lijn = [(112, 1367)]
    for x in c: lijn += [(x-15.4, 1367), (x-15.4, 1398.4), (x+15.4, 1398.4), (x+15.4, 1367)]
    lijn.append((X1-1, 1367)); W = LineString(lijn); n = round(W.length/6.4)
    for i in range(n): p = W.interpolate((i+.5)*W.length/n); g.vlak(Polygon([(p.x-2.4, p.y), (p.x, p.y-2.4), (p.x+2.4, p.y), (p.x, p.y+2.4)]), .1, 1.1, GE, klein=.2)
    hout_63(lambda h: [h.vlak((131.4, 1325, X1, 1330.4), 16, 0), h.vlak((133, 1330.6, X1, 1337), 13, 0), kops_63(h, (110, 1322, 129.6, 1359.6), 20, 40), h.vlak((129.8, 1325, 132.8, 1359.4), 20, 0)])(g)
    y = 1349; P = [(1337-y, 14), (1345.6-y, 14), (1346-y, 11), (1350-y, 8.6), (1351.4-y, 9.6), (1353.4-y, 7), (1355-y, 6), (1355.4-y, 9), (1356.4-y, 9.8), (1357.6-y, 9), (1358-y, 6), (1360-y, 5.4)]
    balk_63(g, (133, y), (X1, y), P, [(-3.2, 38), (-2.4, 34), (-1, 31), (1, 29), (4, 27.6), (8, 27), (11, 26.4)], None, 14, 0)
    k = .46; zet_63(g, (k, 0, 0, 110-897*k, 0, k, 0, -14, 0, 0, k, g.H-1362+(1336-g.H)*k), console_7)
    for x in c: zet_63(g, (0, k, 0, x-20*k, -k, 0, 0, 897*k, 0, 0, k, g.H-1362+(1336-g.H)*k), console_7)
    hout_63(lambda h: h.vlak((551, 1346.6, 560, 1356), 14, 0))(g)


@hout_63
def fig_7c(g):
    g.vlak((752, 1326.4, 870, 1335), 0, 60); kops_63(g, (789.6, 1335.4, 834, 1406), 60)
    r = [(834, 1410), (834, 1425), (830.6, 1425.4), (829.6, 1429.6), (826, 1429.6), (823, 1426.6), (820, 1427), (817.6, 1429.6)]; P = [*r, *boogje_63(811.8, 1435.6, 8.3, -46, 226, 16), *[(1623.6-x, y) for x, y in r[::-1]]]; kops_63(g, P, 60)
    for s in (1, -1):
        X = lambda x: 811.8+s*(x-811.8); v = lambda a, b, c, d: (min(X(a), X(c)), b, max(X(a), X(c)), d); kops_63(g, v(834.4, 1352.4, 842.4, 1364), 30)
        kops_63(g, [(X(834.4), 1371), (X(842.4), 1371), (X(842.4), 1410), *[(X(a), b) for a, b in boogje_63(838, 1414, 4.4, -40, 210, 9)], (X(834.4), 1410)], 60)
        g.vlak(v(834.4, 1345.4, 870, 1352), -.3, 60); g.vlak(v(852, 1374.6, 870, 1381.8), -.3, 60); kops_63(g, [(X(842.6), 1371), (X(850), 1371), (X(854), 1374.4), (X(849), 1377), (X(848), 1381.6), (X(845), 1382.6), (X(842.6), 1382.6)], 60); g.vlak(v(842.6, 1364, 870, 1371), -40, 60)


def fig_7d(g): console_7(g); g.vlak((896, 1336, 897.4, 1428), 2, 40, WIT)


@blad(B_63, 'Balkenzolderingen', (-24, 14), 1576)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1a, fig_1b, fig_2a, fig_2b, fig_2c, fig_3a, fig_3b, fig_3c, fig_4, fig_5, fig_6a, fig_6b, fig_7a, fig_7b, fig_7c, fig_7d): f(g)
