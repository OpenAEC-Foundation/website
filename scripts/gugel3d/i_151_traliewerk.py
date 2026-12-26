"""Gugel, plaat IV.13: wandbekleedingen, opengewerkt. Traliewerk van latten over en onder elkaar, uitgezaagde planken en arabische lattenpatronen die half in elkaar zijn gewerkt."""
from i_150_wandbekleedingen import *
from shapely.affinity import affine_transform, rotate
from shapely.geometry.polygon import orient

B_151 = '185L'
VEEG = lambda p: Polygon(p).buffer(0)


# ---- Latten, randen en gaten ----
def stuk_151(g, v, achter, voor, mat=HOUT): hout_150(g, v, achter, voor, mat, heel=1)


def lath_151(g, p, q, b, achter, voor, afs=0., knip=None, af=None, h=None):
    """Een lat van p naar q met schuine kanten, afgezaagd op het vak `knip`; waar `af` ligt is hij weggehakt."""
    L = math.dist(p, q); u = ((q[0]-p[0])/L, (q[1]-p[1])/L); n = (-u[1], u[0]); w = lambda a, e: Polygon([(c[0]+n[0]*r, c[1]+n[1]*r) for c, r in ((p, a), (q, a), (q, e), (p, e))])
    zone = lambda v: (lambda v: v if af is None else v.difference(af))(v if knip is None else v.intersection(knip)); stuk_151(g, zone(w(-b/2+afs, b/2-afs)), achter, voor)
    if afs:
        for e in (-1, 1): schuinkant_150(g, zone(w(e*(b/2-afs+.02), e*b/2)), (p[0]+n[0]*e*(b/2-afs), p[1]+n[1]*e*(b/2-afs)), (n[0]*e, n[1]*e), achter, voor, (h or afs)/afs)


def gatrand_151(g, v, b, h, achter, voor):
    """De schuine kant rond een gat met rechte zijden: `b` breed, `h` diep."""
    v = orient(g.vorm(v)); p = list(v.exterior.coords)[:-1]; n = len(p); R = []
    for a, e in zip(p, p[1:]+p[:1]): L = math.dist(a, e); R.append((a, ((e[0]-a[0])/L, (e[1]-a[1])/L)))
    def hoek(i):
        (_, u), (c, w) = R[i-1], R[i]; f = u[0]*w[1]-u[1]*w[0]; k = -b*math.tan((math.asin(max(-1, min(1, f))) if u[0]*w[0]+u[1]*w[1] > 0 else math.copysign(math.pi, f)-math.asin(max(-1, min(1, f))))/2); return c[0]-u[0]*k+u[1]*b, c[1]-u[1]*k-u[0]*b
    Q = [hoek(i) for i in range(n)]
    for i in range(n):
        j = (i+1) % n; u = R[i][1]; nn = (-u[1], u[0]); schuinkant_150(g, Polygon([p[i], p[j], Q[j], Q[i]]).buffer(0), Q[i], nn, achter, voor, h/b)


def uitgediept_151(g, v, gaten, b, h, achter, voor, planken, extra=()):
    """Planken met gaten die een schuine kant hebben: achter de volle vorm, voor een laag met grotere gaten en daartussen de schuine kanten."""
    ruim = [x.buffer(b-.02, join_style=2) for x in gaten]
    for a, e in planken:
        k = box(a+.12, -9e3, e-.12, 9e3); w = v.intersection(k); A = w.difference(unary_union(gaten)); V = w.difference(unary_union([*ruim, *extra]) if ruim or extra else Polygon()); D = [(d, p, q) for t, p, q in ((A, achter, voor-h), (V, voor-h, voor)) for d in sluit_150([d for z in delen(t) if z.area > .4 for d in stukken_(z)])]
        glad(g, lambda: [plak_150(g, d, p, q, HOUT, i) for i, (d, p, q) in enumerate(D)])
    for x in gaten:
        for z in delen(x.intersection(v)): gatrand_151(g, z, b, h, voor-h-.02, voor) if z.area > x.area*.98 else None


def spil_151(g, cx, cy, l, r, graden, uit=0.):
    """Een gedraaid spijltje van lengte l, met een kraal en twee ringen, onder een hoek."""
    P = [(0, 0), (1.5, 0), (2, -r*.42), (3.2, -r*.45), (l/2-1.4, -r*.2), (l/2, -r*.1), (l/2+1.4, -r*.2), (l-3.2, -r*.45), (l-2, -r*.42), (l-1.5, 0), (l, 0)]; rondom(g, cx, cy, graden, lambda: g.draai(cx, cy+l/2, r, P, uit, mat=HOUT))


def lijstje_151(g, weg, P, uit, zak):
    """Een geprofileerde lijst langs de binnenkant van een vak, met verstekken; de einden zijn recht afgezaagd."""
    g.lijst(weg, P, uit, 0 if weg[0][0] == weg[1][0] else 2, HOUT, zak)


KADER_151 = [(0, -1.5), (3, -1.5), (3.6, -3.4), (7, -3.4), (8, -6), (11, -7)]


# ---- Tralies ----
def fig_1(g):
    VX, HY, Y = [150, 225.6, 301.2, 376.8], [(176, 194.5), (243, 270), (318.6, 345.6), (392, 421.6)], [218.6, 294.2, 369.6]
    for i, x in enumerate(VX):
        diep = [VEEG([(x+e*15.1, y-8.7), (x+e*5.4, y), (x+e*15.1, y+8.7)]) for y in Y for e in (-1, 1) if (i, e) not in ((2, 1), (3, -1), (3, 1))]; half = [VEEG([(x+e*15.1, y-7.6), (x+e*7.4, y), (x+e*15.1, y+7.6)]) for y in Y for e in (-1, 1) if (i, e) in ((2, 1), (3, -1))]
        v = box(x-15, 176, x+15, 421.6).difference(unary_union(diep)); groefplank_150(g, v, half or [Point(0, 0).buffer(.1)], -7, 0, 3.4)
    for a, b in HY:
        diep = [VEEG([(x-8.6, y), (x, y+e*9.4), (x+8.6, y)]) for x in (187.8, 263.4) for y, e in ((a, 1), (b, -1)) if y != 176]; half = [VEEG([(x-7.8, y), (x, y+e*8), (x+7.8, y)]) for x in (339,) for y, e in ((a, 1), (b, -1)) if y != 176]; groefplank_150(g, box(135, a, 392, b).difference(unary_union(diep)), half, .1, 7, 3.4)
        if a != 176: [nagel_150(g, x, (a+b)/2, 3.4, 7) for x in VX]


def raam_2(g, kant):
    """Het raam van fig. 2 en 3: de helft links of rechts van de as."""
    m = 574.6; los = [(197, 206), (215, 394), (403, 412)]
    if kant: lat_150(g, 700, 726, 166, 449, -14, 8, 7.6, los, 5, 'l'); lijstje_151(g, [(m, 428), (699.6, 428), (699.6, 182), (m, 182)], KADER_151, 8, 14)
    else: lat_150(g, 427, 451.4, 166, 449, -14, 8, 7.6, los, 5, 'r'); lijstje_151(g, [(m, 182), (451.8, 182), (451.8, 428), (m, 428)], KADER_151, 8, 14)
    a, b = (m+.1, 699.8) if kant else (451.6, m-.1); lat_150(g, 166, 181.8, a, b, -14, 8, 0, lig=1); lat_150(g, 428.2, 449, a, b, -14, 8, 7, [(300, 691)] if kant else [(460, 900)], 5, 'l', 1)
    v = box(m+.1, 193, 688.6, 417) if kant else box(462.8, 193, m-.1, 417)
    for i in range(7): lath_151(g, (269+55*(i-3), 0), (269+55*(i-3)+600, 600), 9.4, -7, -2.2, 2, v)
    for i in range(7): lath_151(g, (715+55*i, 0), (115+55*i, 600), 9.4, -2.2, 2.6, 2, v)


def fig_2(g): raam_2(g, 0)


def fig_3(g):
    raam_2(g, 1); m = 574.7; y0, y1 = 193, 417; ym = 305; nagels = [(603, 203), (678, 203), (678, 277.4), (678, 332.6), (603, 407), (678, 407)]
    driehoek = half_150(603, f'22,{y0} 21,194.6 17,195.6 14.6,199.6 13,204.6 9.6,208 6,209 5.8,213 3.4,217 0,218.6').buffer(0); V = [driehoek, flip_150(driehoek, ym)]
    hoek = VEEG([(688.6, y0), (637.6, y0), (640, 196.4), (643.4, 198.4), (646, 202.6), (647.6, 207.6), (650.6, 212), (654.4, 213.4), (657.6, 215), (658, 220.8), (664.8, 221.4), (666, 225.4), (668.4, 229), (672.6, 231.6), (677, 234.6), (681.4, 239), (684, 244), (688.6, 247)]); V += [hoek, flip_150(hoek, ym)]
    zij = [(688.6, 256.6), (684, 259), (681.4, 262.4), (676.6, 264), (671.6, 266.6), (670, 271), (665.4, 273), (662, 277.4)]; V += [VEEG(zij+[(x, 2*277.4-y) for x, y in zij[::-1][1:]]), VEEG([(x, y+55.2) for x, y in zij]+[(x, 610-y) for x, y in zij[::-1][1:]])]
    r = [(m, 258.6), (577.4, 262.6), (580.4, 268), (585, 270.4), (589, 273), (590.6, 277), (589.2, 280.6), (593.4, 287.4), (595.6, 290.4), (598.8, 292.4), (601.8, 292.4), (604.8, 291.2), (608.6, 293), (610, 296.6), (609.6, 300.4), (614, 301), (617.6, 302.6), (619.4, 305.4)]
    p = VEEG(r+[(x, 611-y) for x, y in r[::-1]]); oog = [Point(584.4, 283.6).buffer(2.7, 6), VEEG([(585, 281.2), (592.6, 277), (593.6, 286.4), (586, 285.6)]), Point(597, 297).buffer(2.7, 6), VEEG([(597.6, 294.4), (600.6, 288), (603.4, 291.8), (599.4, 297)])]; V.append(p.difference(unary_union([*oog, *(flip_150(o, 305.5) for o in oog), Point(m, 305.5).buffer(3, 8)])))
    for v in V: hout_150(g, v.intersection(box(m, y0, 688.4, y1)), 2.7, 6)
    [nagel_150(g, x, y, 3, 6) for x, y in nagels]
    for a, b, h in ((9.4, 6.4, 8.4), (6.4, 3, 7)): hout_150(g, Point(m, 305.5).buffer(a, 12).difference(Point(m, 305.5).buffer(b, 10)).intersection(box(m, 200, 700, 400)), 5.9, h)


def flip_150(v, y): return affine_transform(v, [1, 0, 0, -1, 0, 2*y])


def fig_4(g):
    s = 47.75; x0, y0 = 775, 215; v = box(768, 184, 1022, 432); rond = unary_union([Point(x0+s*i+a*12, y0+s*.997*j+b*12).buffer(7.6, 6) for i in range(-1, 7) for j in range(-1, 6) if (i+j) % 2 for a in (-1, 1) for b in (-1, 1)])
    for k in range(-3, 6):
        c = x0-y0+2*s*k
        w = LineString([(c-100, -100), (c+900, 900)]).buffer(19.6, cap_style=2).intersection(v).difference(rond); [scheef_151(g, sluit_150(stukken_(d)), -45, (896, 310), -2, 5) for d in delen(w) if d.area > 3]
    for k in range(-1, 7):
        c = x0+y0+2*s*k; w = LineString([(c+100, -100), (c-900, 900)]).buffer(19.6, cap_style=2).intersection(v).difference(rond); [scheef_151(g, sluit_150(stukken_(d)), 45, (896, 310), -9, -2.1) for d in delen(w) if d.area > 3]
    for i in range(6):
        for j in range(5):
            if (i+j) % 2 == 0: nagel_150(g, x0+s*i, y0+s*.997*j, 4.2, 5)


# ---- Uitgezaagde planken ----
def fig_5(g):
    lat_150(g, 105.5, 130.6, 507.5, 877, -14, 8); lat_150(g, 269.4, 293, 507.5, 877, -14, 8); lat_150(g, 851.4, 877, 131, 269.2, -14, 8, lig=1); lijstje_151(g, [(131, 507.5), (131, 851), (269, 851), (269, 507.5)], [(0, -3), (2, -3), (4, -6), (7, -7.4)], 8, 14)
    v = box(138, 507.5, 262, 844); q = [(0, -26), (6.3, -18.8), (6.3, -7), (18.6, -7), (25.6, 0)]; q = q+[(x, -y) for x, y in q[::-1][1:]]; q = VEEG(q+[(-x, y) for x, y in q[::-1][1:-1]]); kruis = lambda x, y: affine_transform(q, [1, 0, 0, 1, x, y]); C = [(168.5+31.25*(i-1), 556+36*j) for i in range(-1, 5) for j in range(-2, 9) if (i+j) % 2]
    boven = [kruis(x, y) for x, y in C if y < 690]; onder = [kruis(x, y) for x, y in C if y > 690]; naden = [138, 168.5, 231, 262]
    knoop = [(168.5+31.25*(i-1), 556+36*j) for i in range(-1, 5) for j in range(-3, 6) if (i+j) % 2 == 0]; L = [LineString([(x+n*31.25*a-36*b*.0567*n, y+36*a+31.25*b*.0567*n) for a in (0, 1)]).buffer(.5, cap_style=2) for x, y in knoop for n in (-1, 1) for b in (-1, 1)]; L = [w.intersection(box(138, 507.5, 262, 690)) for w in L]
    uitgediept_151(g, v.difference(unary_union(boven)), onder, 2, 1.8, -7, 0, list(zip(naden, naden[1:])), L)


def fig_6(g):
    lat_150(g, 436, 470, 507, 882, -14, 8, 4, None, 5, 'r'); lat_150(g, 683, 718, 507, 882, -14, 8, 4, None, 5, 'l'); lat_150(g, 507, 521, 470.2, 682.8, -14, 8, 3, None, 4, 'r', 1); lat_150(g, 846.4, 882, 470.2, 682.8, -14, 8, 3, None, 4, 'l', 1)
    c = (575.4, 632.4); buiten = '0,-90.5 -2.2,-90.4 -2.2,-84 -4.4,-77.5 -5.7,-75.7 -7.4,-76.2 -10.1,-80.2 -13.2,-82.7 -14.3,-83.2 -18.5,-83.7 -21.7,-83.4 -23.5,-82.3 -24.7,-80.9 -26.3,-79.7 -27.7,-77 -28.1,-74.2 -27.8,-73.4 -26.5,-73.6 -23.3,-75 -20,-75.5 -16.3,-74.5 -13.2,-73.1 -9.8,-70.8 -6.3,-66.8 -5.5,-64.8 -5.8,-63.5 -6.6,-62.3 -7.7,-61.8 -10.9,-61 -14.9,-58.7 -18.4,-55.5 -20.5,-52.6 -21.5,-51.9'; binnen = '-1.6,-46 -1.6,-50.3 -2.2,-51.3 -3.6,-56.8 -4.5,-57.7 -5.8,-57.8 -9,-57.2 -10.7,-56.3 -14.7,-53 -17.6,-50 -18.8,-48.3 -19.8,-47.7'; ster = '0,-47 -1.5,-46.8 -1.8,-43.8 -3.8,-43.2 -4.5,-42.7 -4.5,-42.2 -3.2,-39.7 -3,-38 -4.6,-35.7 -5.7,-34.9 -7.7,-34.6 -10.2,-35 -12,-37.2 -12.3,-40.8 -16.7,-41.1'
    def rond(t): p = pad(t); return VEEG([(c[0]+x*math.cos(a)-y*math.sin(a), c[1]+x*math.sin(a)+y*math.cos(a)) for k in range(8) for a in (-k*math.pi/4,) for x, y in [*((-x, y) for x, y in p[::-1]), *p]])
    amandel = [Polygon([(c[0]+x*math.cos(a)-y*math.sin(a), c[1]+x*math.sin(a)+y*math.cos(a)) for x, y in ((0, -38.2), (2.6, -34.4), (4.6, -30.6), (5.2, -27), (4.4, -23.4), (2.4, -20), (0, -17.4), (-2.4, -20), (-4.4, -23.4), (-5.2, -27), (-4.6, -30.6), (-2.6, -34.4))]) for k in range(8) for a in (k*math.pi/4,)]
    bw = rond(binnen); wiel = Point(c).buffer(91, 40).difference(Point(c).buffer(88.6, 40)).union(rond(buiten).intersection(Point(c).buffer(89, 40)).difference(bw)).union(rond(ster).union(unary_union([LineString([c, (c[0]+48*math.sin(k*math.pi/4), c[1]-48*math.cos(k*math.pi/4))]).buffer(1.3, cap_style=2) for k in range(8)]).difference(Point(c).buffer(40))).difference(unary_union(amandel)))
    gat = Point(c).buffer(88.6, 40).difference(wiel); plank = box(470.2, 521.2, 682.8, 660).difference(gat); zwik = box(480, 534, 670.6, 612).difference(Point(c).buffer(100, 40)); groefplank_150(g, plank, [zwik], -7, 2, 3.4)
    for k in range(8):
        for s in (-1, 1):
            a = math.radians(k*45+22.5); x, y = c[0]+15*math.sin(a), c[1]-15*math.cos(a)
            if s > 0 and y < 655: g.zet(HOUT, 9, round(x, 1), round(g.H-y, 1), [2.4, 5, 5, -2, 1.4, round(math.degrees(a), 1), .3])
    g.knop(*c, 8, 'q1+1 r2 w1-1 r1 k4+2', 2, HOUT, 1)
    b_ = [(535.2, 740), (618.6, 740), (493.4, 781.8), (576.8, 781.8), (660.2, 781.8), (535.2, 823.6), (618.6, 823.6), (493.4, 698.2), (576.8, 698.2), (660.2, 698.2)]; kl = [(493.4, 740), (576.8, 740), (660.2, 740), (535.2, 698.2), (618.6, 698.2), (535.2, 781.8), (618.6, 781.8), (493.4, 823.6), (576.8, 823.6), (660.2, 823.6)]
    gaten = [unary_union([Polygon([(x, y-16.6), (x+16.6, y), (x, y+16.6), (x-16.6, y)]), *(Point(x+a, y+e).buffer(6.6, 7) for a, e in ((0, 10.4), (0, -10.4), (10.4, 0), (-10.4, 0)))]) for x, y in b_]+[unary_union([Point(x+a, y+e).buffer(2.6, 4) for a, e in ((0, 2.4), (0, -2.4), (2.4, 0), (-2.4, 0))]) for x, y in kl]
    v = box(470.2, 692, 682.8, 846.2).difference(unary_union(gaten)); S_ = [1066, 1149, 1232.8, 1316.4, 1400, 1483.6, 1567]
    for a, b in zip(S_, S_[1:]):
        for d in delen(v.intersection(Polygon([(a+.2, 0), (b-.2, 0), (b-1500.2, 1500), (a-1499.8, 1500)]))): D = sluit_150(stukken_(d)); scheef_151(g, D, 45, (576, 770), -7, 1)


def scheef_151(g, D, graden, c, achter, voor):
    """Een schuine plank uit stukken: eerst liggend getekend en dan gedraaid, zodat de nerf met de plank mee loopt."""
    los = [rotate(d, graden, c) for d in D]; rondom(g, c[0], c[1], -graden, lambda: glad(g, lambda: [plak_150(g, d, achter, voor, HOUT, i) for i, d in enumerate(los)]))


def fig_7(g):
    lat_150(g, 840, 870, 508, 877, -14, 8, 4.6, None, 5, 'r'); lat_150(g, 1013.4, 1044, 508, 877, -14, 8, 4.6, None, 5, 'l'); lat_150(g, 846.2, 877, 870.2, 1013.2, -14, 8, 3.6, None, 4, 'l', 1); v = box(870.2, 508, 1013.2, 846); C = [(904.2+36.5*i, 558.4+36.45*j) for i in range(-1, 4) for j in range(-2, 9) if (i+j) % 2 == 0]
    k = [(3.6, -20.6), (20.6, -3.6), (20.6, 3.6), (3.6, 20.6), (-3.6, 20.6), (-20.6, 3.6), (-20.6, -3.6), (-3.6, -20.6)]; recht_ = lambda x, y: Polygon([(x+a, y+b) for a, b in k]); tand = [(-3.6, -20.6), (-1.9, -23), (0, -21.2), (1.9, -23), (3.6, -20.6)]; ruit = lambda x, y: Polygon([(x+a*c-b*s, y+a*s+b*c) for c, s in ((1, 0), (0, 1), (-1, 0), (0, -1)) for a, b in tand])
    boven = [ruit(x, y) for x, y in C if y < 702]; onder = [recht_(x, y) for x, y in C if y > 702]; K = [(904.2+36.5*i, 558.4+36.45*j) for i in range(-1, 5) for j in range(-1, 8) if (i+j) % 2 and 871 < 904.2+36.5*i < 1012 and 508 < 558.4+36.45*j < 846]
    top = [Point(x, y-1.4).buffer(3.2, 6) for x, y in K if y < 710]; X = [870.2, 904.2, 977.2, 1013.2]; uitgediept_151(g, v.difference(unary_union(boven+top)), onder, 4, 2.6, -7, 0, list(zip(X, X[1:])))
    [g.knop(x, y, 4.6, 'q1+1 k3.4+2.6', 0, HOUT, 1) for x, y in K if y > 710]


def fig_8(g):
    X = [103, 163.4, 222, 280.4, 338.6]; Y = [949, 1007.2, 1065.4, 1123, 1180]; ruit = lambda x, y, r: Polygon([(x, y-r), (x+r, y), (x, y+r), (x-r, y)]); C = [134.4, 192.7, 251.2, 309.2]
    gaten = [ruit(x, y, 6.2 if y == 949 or x in (103, 338.6) or y == 1180 else 4.6) for x in X for y in Y]+[unary_union([Point(c+a*6.6, y+b*6).buffer(7, 7) for a in (-1, 1) for b in (-1, 1)]+[box(c-5, y-5, c+5, y+5)]) for c in C for y in (979, 1036.6)]
    vier = [unary_union([box(c-8.4, y-6.5, c+8.4, y+6.5), box(c-6.5, y-8.2, c+6.5, y+8.2), *(Point(c+a, y+b).buffer(6.5, 7) for a, b in ((8.6, 0), (-8.6, 0), (0, 8.2), (0, -8.2)))]) for c in C for y in (1093.8, 1151.4)]
    lijn = [LineString([(X[0], 1007.2), (X[-1], 1007.2)]).buffer(.5)]
    for i, (a, b) in enumerate(zip(X, X[1:])):
        w = box(a+.12, 949, b-.12, 1180).difference(unary_union(gaten+vier)); boven = w.intersection(box(0, 0, 999, 1065.4)); groef = boven.difference(unary_union(lijn)); D = [(d, p, q) for t, p, q in ((w, -8, -1.8), (groef, -1.8, 0)) for z in delen(t) if z.area > .4 for d in stukken_(z)]; P = []
        for y0, y1, y in ((1065.4, 1123, 1093.8), (1123, 1180, 1151.4)):
            cel = box(a+.12, y0, b-.12, y1).difference(unary_union([ruit(x, z, 6.4) for x in (a, b) for z in (y0, y1)])); knip_rand(g, cel, [(0, -1.75), (2.6, 0)], 0, None, HOUT, 1.79); c = C[i]
            hoeken = [LineString([(c+e*23.5, y+f*22), (c+e*15.6, y+f*17.4), (c+e*9.6, y+f*14.4)]).buffer(.55, cap_style=2).union(LineString([(c+e*15.6, y+f*17.4), (c+e*16.4, y+f*12), (c+e*10, y+f*13.2)]).buffer(.55)) for e in (-1, 1) for f in (-1, 1)]; P += [(d, -1.8, 0) for z in delen(cel.buffer(-2.57, join_style=2).difference(unary_union([vier[2*i+(y > 1100)], *hoeken]))) if z.area > .4 for d in stukken_(z)]
        D += P; lagen = [[e for e in D if e[2] == q] for q in (-1.8, 0)]; glad(g, lambda: [plak_150(g, e, w[0][1], w[0][2], HOUT, j) for w in lagen for j, e in enumerate(sluit_150([d for d, _, _ in w]))])


# ---- De hoge deur met traliewerk ----
def knob_151(x, y, a, r=6, w=5.7):
    """Een liggend lateind naar rechts tot x, met een hals en een ronde knop."""
    return unary_union([box(a, y-w, x-12.2, y+w), Point(x-r, y).buffer(r, 7), box(x-13, y-3.4, x-r, y+3.4)]).difference(unary_union([Point(x-12.4, y+e*5.2).buffer(1.9, 5) for e in (-1, 1)]))


def spiegel_151(v, x): return affine_transform(v, [-1, 0, 0, 1, 2*x, 0])


def staan_151(v, x, y): return affine_transform(v, [0, 1, -1, 0, x, y])


def fig_9(g):
    y_ = -14; los = [(0, 1149), (1163, 1172), (1266, 1346), (1367, 1441), (1455, 1463)]; [lat_150(g, a, b, 918, 1484, y_, 8, 8, los, 5) for a, b in ((400, 451.8), (704.2, 756))]
    run = [(463, 482), (492, 567), (588, 663), (673, 692)]; lat_150(g, 1189.2, 1229.8, 452, 704, y_, 8, 8, run, 5, lig=1); lat_150(g, 1484.2, 1541, 400, 756.4, y_, 8, 7.6, [(461, 695)], 5, 'l', 1)
    lijstje_151(g, [(452, 918), (452, 1189), (704, 1189), (704, 918)], KADER_151, 8, 14); rand_(g, (452, 1230, 704, 1484), KADER_151, 8, 1, HOUT, 14); Z = lambda *v: fase_150(g, unary_union(v), 1.5, 1.3, -9, -4); L = lambda *v: fase_150(g, unary_union(v), 1.5, 1.3, -4, 1)
    [lat_150(g, a, b, 918, 1178, -9, -4, 1.5, None, 1.3) for a, b in ((462.8, 469), (488.6, 500), (554.6, 566), (585.6, 597), (653.8, 665.4), (685.2, 693))]; [lat_150(g, a, b, 462.8, 693, -4, 1, 1.5, None, 1.3, lig=1) for a, b in ((950, 960.4), (981, 991.4), (1140, 1150.4), (1171.4, 1178))]
    for c in (528, 625.2):
        q = unary_union([Polygon([(c-5.8, 941.6), (c, 935.4), (c+5.8, 941.6), (c+5.8, 995), (c-5.8, 995)]), Point(c, 1000.6).buffer(6.6, 8)]).difference(unary_union([Point(c+e*6.2, 996.6).buffer(2, 5) for e in (-1, 1)])); Z(q); Z(unary_union([box(c-5.8, 1138, c+5.8, 1178), Point(c, 1132.4).buffer(6.6, 8)]).difference(unary_union([Point(c+e*6.4, 1138).buffer(1.8, 5) for e in (-1, 1)])))
        for e in (-1, 1):
            x = lambda d: c+e*d; ruit = [(x(28), 992), (x(13.6), 992), (x(13.8), 995.2), (x(19.4), 997), (x(23), 1000.6), (x(24.4), 1005.4), (x(28), 1005.6)]; hout_150(g, VEEG(ruit), -9, -4); hout_150(g, VEEG([(a, 1131.6-(b-1000)) for a, b in ruit]), -9, -4); hout_150(g, unary_union([Point(x(20.6), 943).buffer(7.4, 8), box(min(x(28), x(20)), 937, max(x(28), x(20)), 949.8), box(min(x(28), x(13.4)), 946.4, max(x(28), x(13.4)), 949.8)]), -9, -4)
    for y in (1018, 1050.2, 1082.2, 1114.2): v = knob_151(516.4, y, 462.8); L(v); L(spiegel_151(v, 577.9)); w = knob_151(613.4, y, 577); L(w.union(spiegel_151(w, 577.1)))
    P = lambda a, b, e0, e1, y=923.8: Polygon([(a+(6 if e0 else 0), y-5.7), (b-(6 if e1 else 0), y-5.7), *([(b, y)] if e1 else []), (b-(6 if e1 else 0), y+5.7), (a+(6 if e0 else 0), y+5.7), *([(a, y)] if e0 else [])]); L(P(462.8, 516, 0, 1)); L(P(540, 612.6, 1, 1)); L(P(637.6, 693, 1, 0))
    m = (576.4, 971); hout_150(g, box(m[0]-16.2, m[1]-16, m[0]+16.2, m[1]+16).difference(unary_union([Point(m[0]+a, m[1]+b).buffer(4.6, 7) for a, b in ((0, 0), (16.4, 0), (-16.4, 0), (0, 16), (0, -16))])), 1, 4)
    # het onderste vak
    c = (577.4, 1356.6); lat_150(g, 542, 553.4, 1320, 1392, -14, -9, 1.5, None, 1.3); lat_150(g, 602, 613.4, 1320, 1392, -14, -9, 1.5, None, 1.3); [lat_150(g, a, b, 553.4, 602, -14, -9, 1.5, None, 1.3, lig=1) for a, b in ((1320, 1331.4), (1381, 1392.4))]
    [lat_150(g, a, b, 1241, 1473, -9, -4, 1.5, None, 1.3) for a, b in ((462.8, 469), (488.4, 500), (656, 667), (686.4, 693))]; [lat_150(g, a, b, 462.8, 693, -4, 1, 1.5, None, 1.3, lig=1) for a, b in ((1241, 1247.4), (1268, 1279.4), (1434, 1445.4), (1465.4, 1473))]
    A = [(6, 3.8), (16, 3.8), (17.6, 5.8), (20, 4.6), (22, 6.4), (41, 6.4), (43, 9), (47, 11), (53, 10.4), (58, 8.2), (64, 6.4), (68, 7.2), (69.4, 11), (73, 11.4), (77, 9.8), (89, 7), (91, 5), (93.4, 5), (95, 7), (100, 6.6), (103, 3), (104.6, 0)]; arm = Polygon([(t, w) for t, w in A]+[(t, -w) for t, w in A[::-1][1:]]); arm = unary_union([arm, rotate(arm, 180, (0, 0)), box(-8, -3.8, 8, 3.8)]); D_ = [(0, 5.6), (50, 5.6), (51, 8), (54, 10), (60, 10.4), (64, 7.8), (66, 9.6), (70, 9.4), (72, 5.6), (84, 5.6), (85, 8.6), (88, 9.4), (90, 7), (92.5, 9.2), (100, 9.4), (102, 8), (102, 0)]; dia = Polygon([(t, w) for t, w in D_]+[(t, -w) for t, w in D_[::-1][1:]]).buffer(0); dia = dia.union(rotate(dia, 180, (0, 0)))
    zet = lambda v, a: affine_transform(rotate(v, a, (0, 0)), [1, 0, 0, 1, *c]); fase_150(g, zet(arm, 90), 1.3, 1.1, -9, -4); fase_150(g, zet(arm, 0), 1.3, 1.1, -4, 1); vak = box(462.8, 1241, 693, 1473); d = 107.6
    for s, a, b in ((1, 1.1, 5.1), (-1, 5.2, 9.2)):
        schuinzaag_151(g, zet(dia, 45*s), 45*s, c, a, b); p = [(c[0]-d, c[1]), (c[0], c[1]+d*s)], [(c[0], c[1]-d*s), (c[0]+d, c[1])]
        for q0, q1 in p: k = 12/math.dist(q0, q1); lath_151(g, (q0[0]-(q1[0]-q0[0])*k, q0[1]-(q1[1]-q0[1])*k), (q1[0]+(q1[0]-q0[0])*k, q1[1]+(q1[1]-q0[1])*k), 11, a, b, 1.6, vak)
    g.knop(*c, 6, 'q1+1 r1 w1.4-1.4 k2+1', 9, HOUT, 1)


def schuinzaag_151(g, v, graden, c, achter, voor):
    """Een schuin zaagstuk: liggend getekend met een nerf in de lengte en dan gedraaid."""
    w = rotate(v, -graden, c); rondom(g, c[0], c[1], graden, lambda: fase_150(g, w, 1.3, 1.1, achter, voor))


def fig_10(g):
    X = [812, 870.2, 928.6, 987, 1046]; v = box(812, 949, 1046, 1183); ruit = lambda x, y, r: Polygon([(x, y-r), (x+r, y), (x, y+r), (x-r, y)]); C = [840.8, 899.4, 957.8, 1016]; gaten, L = [], []
    for c in C:
        for y in (980, 1038): r = 21; ster = unary_union([Polygon([(c+r*math.sin(math.radians(a+k)), y-r*math.cos(math.radians(a+k))) for a in (0, 120, 240)]) for k in (0, 60)]); gaten.append(Point(c, y).buffer(19.4, 12).difference(ster)); L += [Point(c, y).buffer(2.5, 6)]+([Point(c, y).buffer(23.4, 12).difference(Point(c, y).buffer(21, 12))] if c > 930 else [])
        for y in (1095.6, 1153.8): gaten.append(unary_union([Point(c, y).buffer(10, 8), *(Point(c+13*math.sin(math.radians(a)), y-13*math.cos(math.radians(a))).buffer(6.7, 7) for a in range(0, 360, 60))]))
    for x in X: gaten += [ruit(x, 949, 7), ruit(x, 1008.6, 5.6), Point(x, 1066.6).buffer(4.6, 6), Point(x, 1124.6).buffer(4.8, 6), Point(x, 1183).buffer(5, 6)]; L += [ruit(x, y, 9.6).difference(ruit(x, y, 7.8)) for y in (1008.6, 1066.6) if 900 < x < 1040]
    L.append(box(812, 1066.1, 1046, 1067.1))
    for a, b in zip(X, X[1:]): groefplank_150(g, box(a+.12, 949, b-.12, 1183).difference(unary_union(gaten)), L, -7, 0, 1.6)


# ---- Arabische patronen ----
def fig_11(g):
    a, v, S0 = 144.*2/math.sqrt(3), box(84.6, 1211, 337.4, 1500.6), (253.2, 1356); sterren = [(S0[0]+a*(i+j/2), S0[1]+144*j) for i in range(-3, 4) for j in range(-2, 3)]; d, h = 15.5, 5.5; R = lambda t: (math.cos(math.radians(t)), -math.sin(math.radians(t)))
    H = {'l': [], 's': [], 'v': [], 'r': [], 'z': []}   # liggend, schuin (de ring), staand, en de twee schuine richtingen
    for x, y in sterren:
        for t in (0, 60, 120):
            u, n = R(t), R(t+90); q = (x+u[0]*a, y+u[1]*a)
            for s in (-1, 1):
                # de lijn eindigt bij de ster in een verstek van 120 graden
                P = []
                for e in (-h, h): k = (d+e)*math.tan(math.radians(30)); P.append(((x+n[0]*s*(d+e)+u[0]*k, y+n[1]*s*(d+e)+u[1]*k), (q[0]+n[0]*s*(d+e)-u[0]*k, q[1]+n[1]*s*(d+e)-u[1]*k)))
                H['l' if t == 0 else 'r' if t == 60 else 'z'].append((Polygon([P[0][0], P[0][1], P[1][1], P[1][0]]), u, s))
        A = 68.2
        for t in range(0, 360, 60):
            n = R(t); u = R(t+90); pts = [(x+n[0]*(A+e)+u[0]*w*(A+e)*math.tan(math.radians(30)), y+n[1]*(A+e)+u[1]*w*(A+e)*math.tan(math.radians(30))) for e, w in ((-h, -1), (-h, 1), (h, 1), (h, -1))]; H['v' if t % 180 == 0 else 's'].append((Polygon(pts), u, 0))
    alles = {k: unary_union([p for p, _, _ in w]) for k, w in H.items()}; boven = {'l': ['v', 'r', 'z'], 's': ['r', 'z'], 'v': [], 'r': [], 'z': []}
    for k, w in H.items():
        for p, u, s in w:
            if p.intersection(v).area < 2: continue
            over = [alles[j] for j in boven[k]]
            if k in 'rz':
                # bij elke ster ligt aan de ene kant de ene en aan de andere kant de andere bovenop
                ander = [q for q, _, _ in H['z' if k == 'r' else 'r'] if q.intersects(p) and q.intersection(p).area > 20]; over = [z for z in (q.intersection(p) for q in ander) if (round((z.centroid.y-S0[1])/15) % 2 == 0) == (k == 'r')]
            weg_ = unary_union(over) if over else Polygon(); mid = p.centroid; e = 2.2; n = (-u[1], u[0])
            for z, l, t in ((p.intersection(v), -8, -4), (p.intersection(v).difference(weg_), -4, 1)):
                if t < 0: z = z.difference(unary_union([alles[j] for j in alles if k in boven[j]]) if any(k in boven[j] for j in boven) else Polygon())
                kern_ = z.intersection(LineString([(mid.x-u[0]*400, mid.y-u[1]*400), (mid.x+u[0]*400, mid.y+u[1]*400)]).buffer(h-e, cap_style=2)) if t > 0 else z; stuk_151(g, kern_, l, t)
                if t > 0:
                    for f in (-1, 1): b0 = (mid.x+n[0]*f*(h-e), mid.y+n[1]*f*(h-e)); w_ = Polygon([(b0[0]+u[0]*i*400+n[0]*f*j, b0[1]+u[1]*i*400+n[1]*f*j) for i, j in ((-1, .02), (1, .02), (1, e+.1), (-1, e+.1))]); schuinkant_150(g, z.intersection(w_), b0, (n[0]*f, n[1]*f), l, t, .7)


def fig_12(g):
    v = box(794.6, 1201, 1069.6, 1517.4); A = 156.5; H0 = (931.6, 1279.2); hart = [(H0[0]+A*math.sqrt(3)/2*i, H0[1]+A*(j+(i % 2)/2)) for i in range(-2, 3) for j in range(-2, 4)]; R = lambda t, r=1.: (r*math.cos(math.radians(t)), -r*math.sin(math.radians(t)))
    zes = lambda x, y, r, t0=0: Polygon([(x+R(t0+60*k, r)[0], y+R(t0+60*k, r)[1]) for k in range(6)]); wit = {}
    for x, y in hart:
        for k in range(6): p = (x+R(60*k, 51.3)[0], y+R(60*k, 51.3)[1]); wit[round(p[0]), round(p[1])] = zes(*p, 12.2)
    W = unary_union(list(wit.values())); klein = lambda p: p.intersection(v)
    def balk_(c, t, r0, r1, half): u, n = R(t), R(t+90); return Polygon([(c[0]+u[0]*a+n[0]*b, c[1]+u[1]*a+n[1]*b) for a, b in ((r0, -half), (r1, -half), (r1, half), (r0, half))])
    al = set(); spil = lambda c, t, a, b: v.contains(Point(c[0]+R(t, (a+b)/2)[0], c[1]+R(t, (a+b)/2)[1])) and spil_151(g, c[0]+R(t, (a+b)/2)[0], c[1]+R(t, (a+b)/2)[1], b-a, 7.4, 90-t, -4)
    for c in hart:
        z = klein(zes(*c, 25.2)); z.area > 1 and groefplank_150(g, z, [zes(*c, 20.4).difference(zes(*c, 19.2))], -8, 0, 1.2)
        for t in range(30, 390, 60):
            b = klein(balk_(c, t, 33.8, 54.8, 19.6).difference(W)); b.area > 1 and stuk_151(g, b, -8, 0); spil(c, t, 21.8, 33.8); spil(c, t, 54.8, 66.7); m = (c[0]+R(t, A/2)[0], c[1]+R(t, A/2)[1])
            if (round(m[0]), round(m[1])) not in al: al.add((round(m[0]), round(m[1]))); q = klein(balk_(m, t, -11.6, 11.6, 11.6)); q.area > 1 and stuk_151(g, q, -8, 0)
        for t in (0, 60, 120, 180, 240, 300):
            s = (c[0]+R(t, A/math.sqrt(3))[0], c[1]+R(t, A/math.sqrt(3))[1]); sl = (round(s[0]), round(s[1]))
            if sl in al: continue
            al.add(sl); f = 60 if round(t/60) % 2 == 0 else 0; dri = Polygon([(s[0]+R(f+120*k, 46.4)[0], s[1]+R(f+120*k, 46.4)[1]) for k in range(3)]).difference(W); L = [LineString([(s[0]+R(q+90, e*11.2)[0]+R(q, -60)[0], s[1]+R(q+90, e*11.2)[1]+R(q, -60)[1]), (s[0]+R(q+90, e*11.2)[0]+R(q, 60)[0], s[1]+R(q+90, e*11.2)[1]+R(q, 60)[1])]).buffer(.45) for q in (0, 60, 120) for e in (-1, 1)]
            for d in delen(klein(dri)): d.area > 2 and groefplank_150(g, d, L, -8, 0, 1.2)
            for k in range(3): spil(s, f+60+120*k, 23.2, A/math.sqrt(3)/2-11.4)


@blad(B_151, 'Wandbekleedingen, opengewerkt', (-26, 12), 1629)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9, fig_10, fig_11, fig_12): f(g)
