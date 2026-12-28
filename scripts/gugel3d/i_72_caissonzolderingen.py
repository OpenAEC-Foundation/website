"""Gugel, plaat II.17: caissonzolderingen van de Italiaanse renaissance. Drie zolderingen van onderen gezien (1a, 2a, 3a), elk met een doorsnede over de kroonlijst of een caisson (1b, 2b, 3b).
De diepte van vakken en lijsten in 1a, 2a en 3a is uit de doorsneden genomen. In de doorsneden zelf is de maat naar de kijker toe ingekort, en in 1a hangt de kroonlijst minder ver naar beneden dan in 1b.
Kleuren volgens Gugel: 1 wit en goud; 2 blauwe caissons, een dieprood veld met zwarte arabesken, geelbruine balken en verguld werk; 3 blauw met goud, enkele bladlijsten bleekrood en de caissons op goudgrond."""
from i_74_versierde_tongewelven import *
from i_71_vakzolderingen_renaissance import vakken, bodem, snijwerk
from i_73_plafondverdeelingen import veelhoek
from i_15_deuren import vlechtband
from i_11_kleine_vensters import rondom
from snede import draai_om

B_72 = '106L'
WI, ZW, BLEEKROOD = 33, 34, 7
_lijn = {}


def lijnwerk_(naam, vak, niveau=.45):
    """Het getekende lijnwerk in een vak van de plaat, als een vlak."""
    if (vak, niveau) not in _lijn: _lijn[vak, niveau] = unary_union(delen(lijnen(B_72, naam, vak, None, niveau, .4, dik=.08))).intersection(box(*vak))
    return _lijn[vak, niveau]


# ---- Versiering van lijsten ----
def sierdeel(k, soort, x, s, y0, y1, hoog):
    """Een stukje van een versierde lijst in het hoogteveld k: midden x, steek s, van de buitenrand y0 naar de binnenrand y1."""
    h = y1-y0
    if soort == 'ei':
        k.streng(vloei([(x-.36*s, y0), (x-.35*s, y0+.45*h), (x-.22*s, y0+.84*h), (x, y0+.96*h), (x+.22*s, y0+.84*h), (x+.35*s, y0+.45*h), (x+.36*s, y0)], 4), max(.8, .1*s), .6*hoog).bol(x, y0+.38*h, .25*s, .5*h, hoog)
        k.blad([(x+.5*s, y0-.1*h), (x+.5*s, y1)], max(1., .13*s), .7*hoog, 0, .1, .6)
    elif soort == 'blad':
        k.blad([(x, y0-.25*h), (x, y1)], .66*s, hoog, 0, .35*hoog, .55).blad([(x+.5*s, y0-.3*h), (x+.5*s, y0+.8*h)], .24*s, .6*hoog, 0, .1, .4)
    elif soort == 'lelie':
        for e in (-1, 1): k.streng(vloei([(x+e*.46*s, y0+.1*h), (x+e*.33*s, y0+.24*h), (x+e*.27*s, y0+.62*h), (x+e*.12*s, y0+.8*h)], 4), .13*s, .75*hoog, 0, .06*s)
        k.blad([(x, y0), (x, y1)], .34*s, hoog, 0, .25*hoog, .6).blad([(x+.5*s, y0), (x+.5*s, y1)], .2*s, .7*hoog, 0, .1, .75)
    elif soort == 'tand': k.vorm(box(x-.36*s, y0+.05*h, x+.36*s, y1-.05*h), hoog, .4)
    elif soort == 'kraal': k.bol(x, (y0+y1)/2, .3*s, .46*h, hoog).bol(x+.5*s, (y0+y1)/2, .1*s, .42*h, hoog*.8)


def zij(g, a, b, sa, sb, d0, d1, soort, steek, prof, U, mat, hoog, cel=.6, n=None):
    """Versiering op één zijde van een lijst om een vak: a en b zijn de hoekpunten met het vak rechts, sa en sb zeggen hoeveel de zijde per mm naar binnen korter wordt en prof is het profiel [(naar binnen, hoogte)]."""
    L = math.dist(a, b); mx, my = (a[0]+b[0])/2, (a[1]+b[1])/2; l, r = lambda d: mx-L/2+sa*d, lambda d: mx+L/2-sb*d; dm = (d0+d1)/2; W = r(dm)-l(dm)
    if W < steek*.8: return
    n = n or max(1, round(W/steek)); k = Klei((l(d0)-1, my+d0-1, r(d0)+1, my+d1+1), cel).beperk(Polygon([(l(d0), my+d0), (r(d0), my+d0), (r(d1), my+d1), (l(d1), my+d1)]))
    for i in range(n): sierdeel(k, soort, l(dm)+(i+.5)*W/n, W/n, my+d0, my+d1, hoog)
    u, v = [e[0] for e in prof], [e[1] for e in prof]; drager = [(U+float(np.interp(d, u, v)), my+d) for d in np.linspace(d0-1, d1+1, 6)]
    rondom(g, mx, my, math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])), lambda: k.klaar(g, 0, mat, .25, drager, 1, 6, 1))


def rondgaand(g, p, d0, d1, soort, steek, prof, U, mat, hoog, cel=.6):
    """Dezelfde versiering langs alle zijden van een veelhoekig vak."""
    P = list(p.exterior.coords)[:-1]; P = P[::-1] if p.exterior.is_ccw is False else P; n = len(P); hoek = []
    P = P if sum((P[i][0]-P[i-1][0])*(P[i][1]+P[i-1][1]) for i in range(n)) < 0 else P[::-1]                                  # met de klok mee op de plaat: het vak ligt rechts
    for i in range(n):
        a, b, c = P[i-1], P[i], P[(i+1) % n]; w = (math.atan2(c[1]-b[1], c[0]-b[0])-math.atan2(b[1]-a[1], b[0]-a[0])+math.pi) % (2*math.pi)-math.pi; hoek.append(math.tan(w/2))
    for i in range(n): zij(g, P[i], P[(i+1) % n], hoek[i], hoek[(i+1) % n], d0, d1, soort, steek, prof, U, mat, hoog, cel)


def band(g, x0, x1, y0, y1, soort, xs, s, prof, mat, hoog, cel=.6):
    """Versiering op een liggende lijst in een doorsnede; prof is de profiellijn [(uitsprong, y)]."""
    k = Klei((x0, y0-1, x1, y1+1), cel).beperk(box(x0, y0, x1, y1)); P = sorted(prof, key=lambda e: e[1])
    for x in xs: sierdeel(k, soort, x, s, y0, y1, hoog)
    k.klaar(g, 0, mat, .3, [(float(np.interp(y, [e[1] for e in P], [e[0] for e in P])), float(y)) for y in np.linspace(y0-1, y1+1, 6)], 1, 6, 1)


def reeks(eerste, steek, tot): return [eerste+i*steek for i in range(int((tot-eerste)//steek)+1)]


def relief_(g, M, D, U, hoog, mat, rand=4., cel=.7):
    """Beeldhouwwerk: het silhouet M bol naar voren, met de getekende lijnen D als groeven erin."""
    M = unary_union([p for p in delen(M.buffer(0)) if p.area > 2.5])
    if M.area < 2: return
    x0, y0, x1, y1 = M.bounds; k = Klei((x0-1, y0-1, x1+1, y1+1), cel); a = k.masker(M); b = k.masker(M.difference(D)); f = lambda d, r: np.sqrt(np.clip(d/r, 0, 1)*(2-np.clip(d/r, 0, 1)))
    k.h = np.where(a > 0, .5+hoog*(.35+.35*f(a, rand)*f(b, 1.1)+.3*f(b, rand)), 0); k.klaar(g, U, mat, .35, None, 1, 6, 1)


def lauwer(g, cx, cy, r0, r1, U, vak, mat, cel=.6):
    """Een stuk van een lauwerkrans: bladen die van onderen naar boven lopen en als schubben over elkaar liggen, met bessen ertussen en bloemen onder, boven en opzij."""
    m = schijf(cx, cy, r1).difference(schijf(cx, cy, r0)).intersection(vak); x0, y0, x1, y1 = m.bounds; k = Klei((x0-1, y0-1, x1+1, y1+1), cel).beperk(m); n = 4; b = (r1-r0)/n; k.h = np.where(k.binnen, 1.4, 0)
    dx, dy = k.X-cx, k.Y-cy; R = np.hypot(dx, dy); A = np.degrees(np.arctan2(np.abs(dx), dy)); vlak_ = box(x0-24, y0-24, x1+24, y1+24)                                     # hoek 0 is onderaan
    P = lambda r, a: (cx+r*math.sin(math.radians(a)), cy+r*math.cos(math.radians(a))); lang, stap = 9.6, 6.8
    for i in range(25, -1, -1):                                                                                                                                             # van boven naar beneden: elke punt ligt op het volgende blad
        for j in (1, 3, 0, 2):
            a = 3+i*stap+(stap/2 if j % 2 else 0)
            if a > 173: continue
            t = (A-a)/lang; c = r0+(j+.5)*b+(j-1.5)*1.1*np.clip(t, 0, 1); f = np.clip(np.sin(math.pi*np.clip(t*.86+.14, 0, 1)), 0, 1)**.75*b*.66; d = np.abs(R-c); q = (t > 0) & (t < 1) & (d < f) & k.binnen
            h = (2.6+4.6*t)*(.45+.55*np.sqrt(np.clip(1-(d/np.maximum(f, .1))**2, 0, 1)))-1.1*np.clip(1-d/1.1, 0, 1); k.h = np.where(q, np.maximum(h, 1), k.h)
    for kant in (-1, 1):
        for i in range(0, 25, 3):
            for r in (r0+b, r1-b): k.bol(*P(r+(2 if i % 2 else -2), kant*(12+i*stap)), 2.3, 2.3, 7.6)
    for a in (0, 90, -90, 180):
        for r in (r0+b*1.05, r1-b*1.05):
            x, y = P(r, a)
            if vlak_.contains(Point(x, y)):
                for t in range(5): w = math.radians(72*t); k.bol(x+4.8*math.sin(w), y-4.8*math.cos(w), 3.7, 5, 9, 72*t)
                k.bol(x, y, 2.4, 2.4, 11)
    k.klaar(g, U, mat, .3, None, 1, 6, 1)


def spiegel(L, x): return L+[scale(q, -1, 1, origin=(x, 0)) for q in L]


def trek(g, mat, x0, x1, P, rug):
    """Een lijst die recht van x0 naar x1 loopt; P is de profiellijn [(uitsprong, y)] en rug ligt achter alles."""
    q = Polygon([(-u, g.H-y) for u, y in P]+[(rug, g.H-P[-1][1]), (rug, g.H-P[0][1])]).buffer(0)
    for d in delen(q): g.b.d.append([mat, 1, round(x0, 1), round(x1, 1), rond(d)])


def stuk(P, y0, y1):
    """Het deel van een profiellijn tussen twee hoogten (van onder naar boven getekend)."""
    q = LineString(P).intersection(box(-9e3, y0, 9e3, y1)); q = linemerge(q) if q.geom_type == 'MultiLineString' else q; q = max(delen_(q), key=lambda w: w.length); c = list(q.coords); return c if c[0][1] >= c[-1][1] else c[::-1]


def delen_(q): return list(q.geoms) if hasattr(q, 'geoms') else [q]


# ---- 1: wit en goud ----
P1 = [(0, 0), (.8, -.8), (1.2, -2), (12, -2), (12, -7), (12.6, -8.5), (14.5, -8.5), (14.5, -10.5), (18, -14), (19, -19), (19.5, -20), (28, -26.5), (28.5, -28.5), (29.5, -29), (32, -31), (35, -33), (38, -37), (39, -38.5), (39, -39.5), (42, -40.5), (45, -42.5), (47, -45), (48, -46), (48, -48)]
LIJST_1 = [(0, 34), (0, 30), (9, 30), (9.4, 26.5), (10, 25.5), (19, 24.5), (19.4, 14.5), (20, 14), (28, 11), (28.4, 9.4), (29.5, 9), (33, 7.5), (37, 4.6), (39.4, 1.2), (40, 0)]


def rozet_1(g, x, y, U, K):
    """De vergulde knop op een kruispunt: een krans van twaalf bladen, een kleinere krans en een hangende knop."""
    g.knop(x, y, 16.6, [(0, .5), (.4, 1.8), (1.4, 2.4), (2.4, 1.8), (2.8, .9), (16.6, .9)], U, GOUD); r = lambda n, a, b, w, h: [bol(g, x+(a+b)/2*math.sin(t), y-(a+b)/2*math.cos(t), w, (b-a)/2, None, math.degrees(t), h, U+.7, 0, GOUD) for t in (2*math.pi*i/n for i in range(n))]
    r(12, 9, 14.2, 2.7, 2.6), r(12, 4.6, 8.6, 1.7, 4.4); g.knop(x, y, 4.2, 'k1.2+7 r.4 k2.6+4', U, GOUD)


def fig_1a(g):
    K = box(66, 472, 577, 877); U = 0.; cel = [box(x-90, y-96, x+90, y+96) for x in (242.2, 454.8) for y in (653.2, 877.4)]
    for v in (box(66, 472, 577, 483), box(66, 483, 77.8, 877)): g.vlak(v, 34, 6, BAK)
    knip_rand(g, box(77.8, 483, 990, 1290), LIJST_1, 0, K, WIT, 6)
    vakken(g, box(117.6, 522.8, 577, 877), cel, U, P1, K, WIT, WIT, None, 54); E = cel[0]
    for a, b, sa, sb in (((77.8, 483), (353, 483), 1, 0), ((77.8, 770), (77.8, 483), 0, 1)):
        for d0, d1, s, st, h in ((14.4, 19, 'kraal', 9.6, 2.4), (20.4, 27.8, 'tand', 9.6, 4.), (28.6, 39.6, 'ei', 22.8, 3.4)): zij(g, a, b, sa, sb, d0, d1, s, st, LIJST_1, U, GOUD, h, .5)
    x0, y0, x1, y1 = E.bounds
    for p, q, n in (((x0+6.6, y0+6.6), (x1-6.6, y0+6.6), 14), ((x0+6.6, y1-6.6), (x1-6.6, y1-6.6), 14), ((x0+6.6, y0+18.6), (x0+6.6, y1-18.6), 13), ((x1-6.6, y0+18.6), (x1-6.6, y1-18.6), 13)): vlechtband(g, p, q, n, 5.1, U-1.9, GOUD)
    rondgaand(g, E, 19.6, 28, 'tand', 11, P1, U, GOUD, 3.4, .5); rondgaand(g, E, 29.5, 38.4, 'ei', 17.6, P1, U, GOUD, 2.8, .5); rondgaand(g, E, 39.4, 47.4, 'blad', 9.2, P1, U, GOUD, 2.4, .5)
    for i, x in enumerate((134.5, 348, 561)):
        for y in (540.6, 765.2):
            if i < 2: rozet_1(g, x, y, U, K)
            else: ring(g, x, y, 16.4, U, 2.4, 2, 5.2, WIT)
    for x, y in ((348, 653.2), (242.2, 765.2)): ring(g, x, y, 14.4, U, 2.4, 1.6, 0, WIT)
    vrij = unary_union([schijf(x, y, 18.6) for x in (134.5, 348) for y in (540.6, 765.2)])
    for naam, v in (('1a boven', (152, 525, 331, 556)), ('1a links', (119, 560, 151, 747))): snijwerk(g, naam, v, U, box(*v).difference(vrij), 2., 1.6, .8, .5, GOUD, 0, B_72, .5)
    f = lambda r, a: np.maximum(np.maximum(acanthus(r, a, 12, 9, 34, 7), acanthus(r, a, 12, 4, 21, 11, math.pi/12)), np.where(r < 5, 13*np.sqrt(np.clip(1-(r/5)**2, 0, 1)), 0)); roset(g, 242.2, 653.2, 34, f, U-48, .6, GOUD)
    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):                    # in elke hoek van de grond een blad dat naar het midden wijst
        cx, cy = 242.2+i*41, 653.2+j*47; k = Klei((cx-26, cy-26, cx+26, cy+26), .5).beperk(box(cx-26 if i > 0 else cx, cy-26 if j > 0 else cy, cx if i > 0 else cx+26, cy if j > 0 else cy+26))
        for w, l, b in ((0, 25, 9), (24, 22, 8), (-24, 22, 8), (43, 17, 6), (-43, 17, 6)): t = math.atan2(-j, -i)+math.radians(w); k.blad([(cx-i*1.5, cy-j*1.5), (cx-i*1.5+l*math.cos(t), cy-j*1.5+l*math.sin(t))], b, 4.4 if not w else 3.6, 0, .8, .6, .2, 3)
        k.klaar(g, U-48, GOUD, .3, None, 1, 6, 1)


C1 = [(86, 463), (86, 450), (108, 450), (108, 423), (112, 423), (112, 417.5), (114, 417), (114, 385), (118, 383.5), (123, 380), (126.5, 375.5), (128, 371), (128, 365.5), (107, 365.5), (107, 260.4), (110.5, 260), (112, 255), (116, 252), (122, 249), (124.5, 245.8), (127, 245), (127, 241.2), (123, 241), (123, 223), (142, 222.6), (142, 220), (150, 218.5), (157, 215.5), (162, 210)]
VAK_1 = [(163, 203), (166, 202), (166, 198), (232, 198), (232, 202), (235, 204), (238, 210)]
C1b = [(247, 210), (254, 208), (257, 203), (260, 202), (260, 198.2), (262, 196), (263, 191), (269, 189), (271, 183.4), (274, 183), (275, 180), (285, 166), (288, 165.6), (289, 161.4), (297, 160.6), (302, 156), (305, 147.6), (308, 147), (308, 143.2), (313, 141.6), (318, 134), (327, 131), (328, 128.6), (331, 128), (331, 123)]
_uit1 = lambda x: (x-86 if x < 142 else 56+.4*(x-142))-155.


def fig_1b(g):
    F = 10.; P = [(_uit1(x), y) for x, y in C1+C1b]; trek(g, WIT, 72, 577, P, 169); r = [(830-x, y) for x, y in C1b[::-1] if 830-x < 577]
    om = [(62, 102.5), (62, 463)]; vol = lambda m: Polygon(om+C1+m+C1b+r+[(577, 209), (577, 102.5)]).buffer(0); g.vlak(vol(VAK_1), F, 24-F, KOPS); g.vlak(vol([]), F-24, 169, KOPS)
    Q = lambda y0, y1: [(u, y) for u, y in P if y0-3 < y < y1+3]
    band(g, 86, 577, 417.6, 422.8, 'kraal', reeks(119, 12.9, 575), 12.9, Q(417, 423), GOUD, 2.4); band(g, 86, 577, 371.4, 384.6, 'ei', reeks(125.6, 17.72, 577), 17.72, Q(371, 385), GOUD, 4.)
    band(g, 86, 577, 246, 259.6, 'lelie', reeks(125.2, 19.32, 577), 19.32, Q(246, 260), GOUD, 4.); band(g, 86, 577, 210.6, 219.6, 'ei', reeks(222, 47.9, 577), 47.9, [(_uit1(142), 220), (_uit1(150), 218.5), (_uit1(157), 215.5), (_uit1(162), 210)], GOUD, 5.)
    for x in reeks(131.6, 19.36, 570): g.vlak(box(x, 224.4, x+14.2, 240), _uit1(123)+6, 169, GOUD)
    band(g, 262, 577, 167, 179.6, 'tand', reeks(284, 15.05, 550), 15.05, Q(166, 180), GOUD, 3.4, .5); band(g, 285, 545, 148, 160.4, 'ei', reeks(285.6, 36.8, 545), 36.8, Q(148, 161), GOUD, 4.5)
    band(g, 300, 530, 129.6, 142.6, 'lelie', reeks(314.4, 14.4, 520), 14.4, Q(129, 143), GOUD, 3.4)
    # de fries: twee ossen met een berijder, putti met een fakkel naast een kandelaar, en in het midden loofwerk
    q = lambda *p: Polygon(p).buffer(0); kan = q((199.5, 264.5), (206, 266), (215, 268), (219, 272), (216, 279), (214, 283), (214, 300), (212, 306), (211, 318), (205, 327), (203, 331), (212, 334), (217, 337), (215, 342), (212, 343), (214, 352), (219, 360), (221, 364.5), (199.5, 364.5))
    blad_ = q((221, 272), (226, 268), (230, 272), (229, 280), (231, 292), (236, 298), (230, 301), (225, 292), (222, 282)); hoorn = q((233, 273), (238, 268), (253, 266), (266, 270), (271, 277), (262, 280), (257, 286), (252, 294), (247, 292), (244, 282), (237, 278)); doek = LineString(vloei([(254, 310), (262, 323), (259, 334), (263, 344), (260, 354)], 5)).buffer(2.6)
    putto = unary_union([schijf(239, 293, 6.4), q((230, 301), (236, 298), (250, 303), (262, 296), (264, 300), (254, 309), (248, 316), (247, 326), (245, 338), (250, 352), (254, 362), (259, 364.5), (250, 364.5), (243, 354), (236, 341), (231, 334), (230, 342), (232, 350), (229, 362), (219, 364.5), (222, 358), (224, 350), (221, 342), (221, 330), (226, 316))])
    os_ = q((263.7, 306), (266, 296), (269, 289), (274, 287), (280, 290), (283, 284), (287, 287), (290, 296), (300, 301), (318, 301.5), (335, 302.5), (348, 304), (354, 311), (356, 322), (360, 338), (361, 349), (358, 364.5), (350, 364.5), (351, 350), (347, 336), (341, 330), (341, 346), (339, 364.5), (330, 364.5), (333, 350), (334, 338), (320, 337), (312, 337), (300, 339), (299, 352), (300, 364.5), (292, 364.5), (294, 350), (293, 340), (282, 340), (276, 345), (276, 357), (271, 358), (272, 347), (279, 338), (284, 332), (282, 322), (279, 310), (274, 304), (270, 308))
    horens = unary_union([LineString(vloei(p, 4)).buffer(1.1) for p in ([(274, 289), (270, 284), (271, 277)], [(284, 287), (289, 282), (288, 275)])]); ruiter = unary_union([schijf(303.6, 271, 5), q((283, 275), (293, 272), (301, 274), (309, 274), (318, 278), (328, 266), (333, 268), (326, 281), (318, 288), (311, 291), (317, 296), (319, 303), (306, 301), (298, 290), (288, 283))])
    rank = [LineString(vloei(p, 5)).buffer(b) for p, b in (([(412, 336), (404, 324), (392, 321), (380, 326), (375, 338), (379, 349), (390, 354), (401, 350), (405, 341), (401, 334)], 1.5), ([(413, 332), (407, 322), (396, 316), (384, 311), (374, 303), (366, 293), (358, 284), (347, 279), (335, 280), (328, 284)], 1.3),
        ([(369, 296), (366, 286), (369, 277), (380, 273.6), (391, 277)], 1.2), ([(354, 314), (360, 332), (370, 350), (382, 360), (396, 362), (411, 360)], 1.4), ([(412, 328), (403, 319), (393, 313), (390, 304)], 1.1))]+[schijf(380, 286, 6.4), schijf(391, 339, 8)]; steel_ = box(413, 304, 415.6, 352)
    kroon = q((396, 293), (404, 294), (414, 288), (424, 293), (433, 291), (428, 303), (421, 305), (414, 309), (407, 305), (400, 304)); half = [kan, blad_, hoorn, doek, putto, os_, horens, ruiter, *rank]; D = lijnwerk_('1b fries', (107.6, 264.2, 576.6, 364.8), .45)
    M = unary_union(spiegel(spiegel(half, 199.5), 414.2)+[kroon, steel_, D.intersection(box(109, 266.4, 576.6, 363.2)).buffer(.45)]).intersection(box(107.6, 264.4, 576.6, 364.8)); relief_(g, M, D, _uit1(107), 4.5, GOUD, 4., .7)
    # de hangende knop op het kruispunt en het doorgesneden rozet in de caisson
    g.draai(200, 245.4, 0, [(0, 1), (1, 4), (4, 7), (9, 8.4), (15, 8), (16.6, 6.6), (17, 10), (18.6, 11.4), (22, 13), (28, 16), (33, 20), (38, 25), (41, 29), (43, 29), (44, 24), (47, 24)], F-6, None, None, GOUD)
    g.vlak([(374, 123), (374.5, 134), (369, 142.5), (357, 147.5), (366, 152), (378, 149.6), (388, 137.5), (390, 138), (386.5, 148), (398, 148), (404.5, 135.5), (407, 133), (408, 138), (412, 141), (418, 137.5), (423, 140.5), (424.5, 132.5), (427, 133.5), (433, 148), (442.5, 148), (439, 137.5), (441, 137), (452, 149.6), (464, 152), (473, 147.5), (461, 142.5), (455, 134), (455.5, 123)], F, 16-F, GOUD)


# ---- 2: geelbruine balken, blauwe caissons en het wapen in een lauwerkrans ----
P2 = [(0, 0), (1.5, -2), (2, -5), (5, -8), (10, -13), (13, -15), (13, -20), (15, -21), (17, -22), (22, -27), (25, -34), (26, -35), (28, -36), (31, -41), (37, -44), (38, -47.5), (42, -49), (44, -53), (45, -55)]
P2v = [(0, 0), (1.5, -2), (2, -5), (4, -7), (10, -13), (13, -15), (13, -17.5), (19.6, -18.5), (20, -20)]
ZOOM = [(0, 0), (5.4, 6.4), (6, 7), (9.6, 7), (10, 6.6), (10, 0)]


def knop_2(g, x, y, K):
    g.knop(x, y, 27, [(0, 1), (.4, 7.6), (1, 8.2), (4, 8.2), (4.6, 9.4), (8, 10), (9, 11.4), (10, 11.2), (11.4, 9), (16, 7.6), (17.4, 8), (18, 10.4), (19.4, 13), (22, 15), (27, 16)], -7, GOUD, -3) if K.contains(schijf(x, y, 27)) else knip_rand(g, schijf(x, y, 27), 'r.4+7.6 r4+.6', -7, K, GOUD)


def fig_2a(g):
    X, Y = (632.3, 902.4), (248.6, 519.4, 789.4, 1056.6); K = box(590, 200, 1040.6, 1104); C = [box(655, 271.4, 879.6, 496.6), box(925, 271.4, 1149.6, 496.6), box(655, 542.2, 1149.6, 1033.6)]
    los = [box(385, a, 609.6, b) for a, b in ((0, 226), (271.4, 496.6), (542.2, 766.6), (812, 1033.6), (1079.4, 1300))]+[box(a, b, c, d) for a, c in ((655, 879.6), (925, 1149.6)) for b, d in ((0, 226), (1079.4, 1300))]
    rand = [q.buffer(10, join_style=2) for q in C+los]; bed = K.difference(unary_union(rand)); glad(g, lambda: g.vlak(bed, -7, 12, NOTEN))
    for q in rand: knip_rand(g, q, ZOOM, -7, K, GOUD)
    for q, p in zip(C, (P2, P2, P2v)):
        knip_rand(g, q, p, 0, K, HOUT); bodem(g, krimp(q, p[-1][0]), p[-1][1], K, BLAUW, 62)
    rondgaand(g, C[0], 3, 12.6, 'blad', 16.7, P2, 0, GOUD, 2.6); rondgaand(g, C[0], 15.4, 26, 'ei', 32., P2, 0, GOUD, 3.4)
    v = C[2]; x0, y0, y1 = v.bounds[0], v.bounds[1], v.bounds[3]
    for a, b, sa, sb in (((x0, y0), (900, y0), 1, 0), ((x0, y1), (x0, y0), 1, 1), ((900, y1), (x0, y1), 0, 1)): zij(g, a, b, sa, sb, 3, 12.6, 'blad', 16.6, P2v, 0, GOUD, 2.6)
    for y in (Y[0], Y[1], Y[3]): vlechtband(g, (669.6, y), (865.2, y), 12, 12.6, -6.4, AHORN); vlechtband(g, (939.4, y), (1021.6, y), 5, 12.6, -6.4, AHORN)
    for x, y0, y1, n in ((X[0], Y[0], Y[1], 12), (X[0], Y[1], Y[2], 12), (X[0], Y[2], Y[3], 12), (X[1], Y[0], Y[1], 12)): vlechtband(g, (x, y0+38.6), (x, y1-35.4), n, 12.6, -6.4, AHORN)
    for x, y in [(X[0], y) for y in Y]+[(X[1], y) for y in (Y[0], Y[1], Y[3])]: knop_2(g, x, y, K)
    f = lambda r, a: np.maximum(np.maximum(acanthus(r, a, 8, 14, 42, 16), acanthus(r, a, 8, 5, 24, 25, math.pi/8)), np.where(r < 7, 29*np.sqrt(np.clip(1-(r/7)**2, 0, 1)), 0))
    for x in (767.3, 1037.3): roset(g, x, 385.4, 42, f, -55, .7, GOUD, K)
    # het wapen: een lauwerkrans met linten om een dieprood veld
    V = (676, 566, 1040, 1010); D = lijnwerk_('2a wapen', V, .47); q = lambda *p: Polygon(p).buffer(0); cx, cy, U = 902, 787.8, -20.; veld = schijf(cx, cy, 175).intersection(K)
    laag(g, veld, U+.6, ROOD, 12)
    mid, s0, s1 = (cx, cy), [(781, 660), (748, 630), (600, 480)], [(790, 926), (750, 934), (600, 960)]                                                                            # de naden liggen onder de knopen van het lint
    for a in (q(mid, *s0, (1200, 480), (1200, cy)), q(mid, *s0, (500, 480), (500, 960), *s1[::-1]), q(mid, *s1, (600, 1200), (1200, 1200), (1200, cy))): lauwer(g, cx, cy, 173.6, 214, U, a.intersection(K), GOUD)
    lint_ = unary_union([q((704, 600), (706, 588), (714, 576), (727, 569), (740, 568), (752, 575), (758, 588), (763, 601), (775, 603), (788, 599), (792, 590), (788, 585), (778, 583), (770, 588), (771, 579), (779, 573), (790, 574), (798, 580), (801, 590), (797, 602), (785, 610), (770, 610), (755, 606), (747, 595), (741, 583), (732, 578), (722, 580), (713, 588), (711, 596)),
        q((704, 600), (720, 594), (735, 594), (748, 600), (757, 612), (765, 626), (771, 638), (758, 634), (750, 620), (742, 610), (728, 604), (714, 605), (702, 610), (696, 618), (698, 632), (706, 645), (715, 655), (721, 668), (719, 682), (710, 692), (700, 695), (690, 690), (683, 681), (682, 671), (688, 662), (697, 654), (700, 663), (704, 669), (696, 673), (690, 679), (697, 684), (706, 683), (710, 675), (708, 665), (700, 652), (692, 640), (689, 625), (692, 612)),
        q((702, 610), (713, 606), (718, 618), (728, 629), (742, 635), (760, 637), (775, 644), (786, 655), (780, 664), (773, 667), (765, 655), (750, 647), (735, 643), (720, 635), (708, 622))])
    onder = [(676, 900, 800, 1010)]; E = lijnwerk_('2a linten', onder[0], .42); W = box(*onder[0]).difference(E.buffer(2.2, 4)); uit = unary_union([p for p in delen(W) if p.touches(box(*onder[0]).exterior) or p.intersects(box(*onder[0]).exterior)]); lint2 = box(*onder[0]).difference(uit.buffer(2.2, 4)).difference(schijf(cx, cy, 213))
    knoop = [q((748, 622), (764, 634), (776, 642), (786, 655), (775, 668), (766, 655), (752, 648), (739, 641)), q((742, 926), (760, 929), (778, 920), (792, 921), (796, 928), (776, 937), (752, 941))]
    for m, u in ((lint_.difference(schijf(cx, cy, 213)), U), (unary_union([p for p in delen(lint2) if p.area > 60]), U), *[(k, U+8.5) for k in knoop]): relief_(g, m, D, u, 5 if u == U else 4, GOUD, 5., .7)
    schild = q((816, 729), (994.6, 729), (994.6, 862), (990, 886), (980, 908), (965, 928), (945, 945), (923, 954), (905, 957), (885, 953), (862, 942), (843, 927), (828, 905), (819, 880), (816, 850)); g.vlak(schild, U+4, -U-2, BLAUW); knip_rand(g, schild, 'r.4+1.2 r1.4 r.4-1.2', U+4, K, GOUD)
    baar = q((818, 730.6), (820.4, 730.6), (986.4, 893), (980.4, 905), (817.6, 747)); g.vlak(baar, U+6.4, -U-3, GOUD); staart = LineString(vloei([(956, 868), (971, 877), (978, 866), (977, 846), (978, 828), (986, 808), (990, 794), (984, 781.6), (974, 780), (965, 788), (966, 802), (969, 815), (968, 830)], 4)).buffer(2.4)
    leeuw = q((893, 747), (898, 744), (898, 732), (925, 731), (945, 731), (952, 733), (950, 742), (954, 752), (954, 770), (957, 785), (956, 800), (952, 815), (945, 827), (944, 838), (948, 850), (956, 866), (962, 876), (954, 882), (950, 886), (944, 892), (943, 900), (947, 908), (946, 915), (938, 925), (936, 940), (930, 943), (915, 949), (905, 953), (903, 945), (901, 940), (903, 932), (912, 928), (918, 931), (925, 925), (930, 915), (929, 908), (924, 902), (916, 896), (912, 888), (912, 880), (915, 874), (905, 880), (903, 895), (895, 896), (875, 887), (862, 881), (852, 880), (850, 872), (847, 868), (849, 860), (857, 857), (866, 862), (875, 870), (885, 877), (888, 872), (886, 862), (890, 852), (900, 846), (908, 845), (903, 836), (898, 828), (880, 825), (870, 820), (850, 817), (843, 817), (832, 813), (829, 806), (826, 800), (829, 793), (838, 790), (845, 795), (850, 799), (865, 801), (876, 803), (884, 804), (893, 806), (895, 804), (890, 798), (880, 782), (872, 773), (860, 768), (855, 758), (857, 749), (866, 743), (873, 748), (880, 762), (890, 773), (896, 781), (904, 770), (910, 762), (905, 757), (902, 752))
    for m in delen(unary_union([leeuw, staart]).difference(baar.buffer(.3)).intersection(schild.buffer(-2.4))): relief_(g, m, D, U+4, 5, WI, 5., .6)
    tiara = q((901, 613), (912, 625), (918, 630), (922, 638), (927, 652), (931, 665), (932, 685), (930, 692), (872, 692), (872, 665), (877, 650), (880, 637), (884, 631), (890, 624)); band_ = [q((822, 651), (829, 641), (840, 636), (851, 639), (858, 648), (861, 660), (861, 680), (865, 693), (874, 703), (880, 707), (866, 707), (856, 701), (850, 690), (849, 675), (851, 655), (848, 644), (841, 646), (834, 656)), q((975, 654), (967, 644), (960, 641), (954, 645), (950, 655), (951, 670), (954, 685), (949, 696), (944, 698), (940, 688), (938, 675), (937, 660), (940, 647), (948, 638), (960, 635), (970, 637), (978, 645), (981, 652))]
    sleutel = [q((785, 681), (807, 649), (849, 689), (831, 711)), q((1001, 645), (1027, 679), (983, 711), (963, 684)), q((856, 694), (865, 689), (916, 726), (904, 728), (895, 722)), q((942, 690), (950, 698), (906, 728), (888, 728))]
    relief_(g, tiara, D, U+.6, 8, WI, 12., .6)
    for m in band_: relief_(g, m.difference(unary_union([tiara, *sleutel[:2]]).buffer(.4)), D, U+.6, 4, WI, 3., .6)
    for m in sleutel: relief_(g, m.difference(unary_union([tiara, *band_, schild]).buffer(.4)), D, U+.6, 4, GOUD, 3., .6)
    rest = veld.buffer(-1.5).difference(unary_union([schild, tiara, *band_, *sleutel, *knoop]).buffer(1.2)); d = D.intersection(rest).intersection(schijf(cx, cy, 172.6)); laag(g, unary_union([p for p in delen(d) if p.area > .8]), U+1.2, ZW, 12)


C2 = [(592, 161), (597, 160.4), (600, 165.6), (606, 170), (610, 173.6), (612.6, 177), (616, 176.4), (619.6, 170), (646, 170), (650, 175), (653, 177), (656.4, 174), (657.4, 170.4), (664.6, 163.4), (668, 161), (669, 156.6), (671, 156), (676, 153), (680, 146), (681, 141), (684, 140), (688, 134), (695, 132), (697, 128), (701, 125.4), (702, 122)]
C2r = [(837, 122), (840, 125.4), (844, 128), (846, 132), (853, 134), (857, 140), (859, 146), (864, 153), (869, 156), (871, 161), (876, 164), (882, 170.4), (883, 174), (886, 177), (889, 175), (892, 170), (918.6, 170), (922, 176.4), (925.6, 177), (928, 174), (930, 170.4), (938, 163.4), (941, 161), (942, 156.6), (944, 156), (949, 153), (952.4, 146), (953.6, 141), (957, 140), (961, 134), (968, 132), (970, 128), (973.6, 125.4), (975, 122), (1041, 122)]


def fig_2b(g):
    F = 20.; f = lambda x: F-67+.6*(x-655); P = [(f(x), y) for x, y in C2[11:]]; trek(g, HOUT, 592, 1041, [(f(655)-4, 177), (f(655), 176.6), *P], 67-F+14); g.vlak(Polygon([(592, 99.6), *C2, *C2r, (1041, 99.6)]).buffer(0), F, 67-F+14, KOPS)
    band(g, 655, 882, 161.4, 170, 'blad', reeks(661.4, 16.6, 882), 16.6, P, GOUD, 2.4, .5); band(g, 668, 872, 141.4, 155.4, 'ei', reeks(685.4, 33.5, 870), 33.5, P, GOUD, 4., .5)
    R = [(743.6, 122), (745, 133), (741.4, 140), (734, 144.6), (729, 144), (735, 148.4), (745, 150.4), (756, 147.6), (760.4, 142.4), (763, 143), (761, 150.4), (769.4, 146), (777.6, 150.4), (775.6, 143), (778.2, 142.4), (783, 147.6), (794, 150.4), (804, 148.4), (810, 144), (805, 144.6), (797.4, 140), (793.6, 133), (795, 122)]
    for dx in (0, 270.6): v = Polygon([(x+dx, y) for x, y in R]).buffer(0).intersection(box(592, 90, 1041, 200)); [g.vlak(d, F, 20-F, GOUD) for d in delen(v)]


# ---- 3: achthoekige caissons van beschilderd hout ----
P3 = [(0, 0), (2.4, -.6), (3, -2), (3.4, -3), (5.2, -3.6), (5.6, -5), (8, -6), (13, -9), (16, -13), (16.6, -14), (18.6, -14.6), (19, -16), (24, -18), (28, -21), (30, -22.6), (30, -25)]
P3k = [(0, 0), (2.4, -.6), (3, -2), (3.4, -3), (5.2, -3.6), (5.6, -5), (7, -6), (7, -7)]
KNOP_3 = [(0, .4), (.3, 1.2), (1.4, 1.8), (2.6, 1.4), (3.4, 1.8), (5, 5), (7.4, 8), (10.4, 9)]
LIJST_3 = [(0, 48), (0, 44.6), (1.4, 44), (2, 41), (5, 40), (5.6, 38.4), (10, 36.6), (15, 31), (17.4, 25.4), (18, 24.6), (30, 24), (30, 13.6), (33, 12.4), (37, 9), (41, 4.6), (46, 2.6), (46.6, 1), (48.6, .8), (49, 0)]


def fig_3a(g):
    K = box(68, 903, 543.4, 1507.6); U = 0.; veld = box(140, 975, 543.4, 1507.6); O = [orient(veelhoek(x, y, 117, 8)) for x in (287, 544) for y in (1121, 1378)]; R = [orient(q) for x in (158, 415) for y in (992, 1249.6, 1507.6) for q in delen(Polygon([(x-59, y), (x, y+59), (x+59, y), (x, y-59)]).intersection(box(170, 1004, 700, 1700)))]
    for v in (box(68, 903, 543.4, 927), box(68, 927, 91.6, 1507.6)): g.vlak(v, 48, 6, BAK)
    knip_rand(g, box(91.6, 927, 1090, 2090), LIJST_3, 0, K, BLAUW, 6); half = next(r for r in R if abs(r.centroid.x-415) < 1 and r.centroid.y > 1500); R.remove(half); V = O+R; vakken(g, box(140.5, 975.9, 543.4, 1507.6).difference(half), V, U, P3, K, BLAUW, GOUD, lambda q: P3k if q.area < 6000 and q.bounds[0] < 171 or q.bounds[1] < 1005 and q.area < 6000 else None, 32)
    a, t, b = (474, 1507.6), (415, 1448.6), (356, 1507.6); m = (t[0]+9, t[1]+9); g.lijst([a, m], P3, U, 4, BLAUW, 6); g.lijst([m, t, b], P3, U, 5, BLAUW, 6); bodem(g, krimp(half, 30), U-25, K, GOUD, 32)      # de ruit die door de onderrand wordt afgesneden
    for a, b, sa, sb in (((91.6, 927), (543.4, 927), 1, 0), ((91.6, 1333), (91.6, 927), 0, 1)): zij(g, a, b, sa, sb, 6, 17, 'ei', 24.4, LIJST_3, U, GOUD, 1.8); zij(g, a, b, sa, sb, 30.6, 46, 'lelie', 20.8, LIJST_3, U, BLEEKROOD, 1.8)
    for q in (O[0], next(r for r in R if abs(r.centroid.x-415) < 1 and abs(r.centroid.y-1249) < 1)): rondgaand(g, q, 6, 16, 'ei', 17, P3, U, GOUD, 1.6); rondgaand(g, q, 19.4, 29.6, 'blad', 9.6, P3, U, BLEEKROOD, 1.4)
    c = krimp(O[0], 30.6); L = unary_union([LineString([(c.centroid.x+k*17-200, c.centroid.y-200*e), (c.centroid.x+k*17+200, c.centroid.y+200*e)]).buffer(.35, cap_style=2) for k in range(-12, 13) for e in (-1, 1)]).intersection(c); laag(g, L, U-24.4, BRUIN, 30)
    ring(g, 415, 1249, 6.6, U-25, 1.6, 1.2, 0, GOUD); kn = [(x, y) for x, y in ((157.4, 993), (233, 993), (338.6, 993), (490.6, 993), (157.4, 1067.4), (415, 1067.4), (157.4, 1175), (415, 1175), (233, 1249.6), (338.6, 1249.6), (490.6, 1249.6), (157.4, 1326), (415, 1326), (157.4, 1433), (415, 1432), (233, 1507.6), (338.6, 1507.6), (490.6, 1507.6))]
    for x, y in kn:
        if y < 1500: g.knop(x, y, 10.4, KNOP_3, U, GOUD)
        else: rondom(g, x, y, 90, lambda: g.zet(GOUD, 7, round(x, 1), round(g.H-y, 1), [round(w, 1) for e in [(10.4, 2), *[(10.4-a, -U-c) for a, c in KNOP_3], (0, 2)] for w in e], 0, 0, -1))      # op de snijrand de bovenste helft
    D = lijnwerk_('3a balken', (140, 975, 506, 1340), .5); vrij = box(146, 980.6, 506, 1337).difference(unary_union([q.buffer(1.6, join_style=2) for q in V+[half]]+[schijf(x, y, 11.6) for x, y in kn])); laag(g, unary_union([p for p in delen(D.intersection(vrij)) if p.area > .7]), U+.7, GOUD, 4)


C3 = [(603.6, 1509), (603.6, 1491), (606, 1490.8), (606, 1470), (608.6, 1469.8), (608.6, 1444), (612, 1443.6), (614, 1436), (619, 1431), (625, 1429.6), (625, 1421.6), (603, 1421.4), (603, 1307), (606, 1306), (607, 1302), (610, 1299), (613, 1298), (613, 1294), (622, 1292), (632, 1285), (637, 1275), (638, 1268), (663, 1267.6), (663, 1247), (668, 1245), (676, 1240), (682, 1230), (690, 1224.4), (696, 1224), (696, 1218)]
VAK_3 = [(701, 1218), (704, 1212), (711, 1209), (711, 1204), (757.4, 1204), (757.4, 1209), (764, 1212), (767, 1218)]
C3b = [(770, 1218), (773, 1214), (774, 1210), (782, 1207.6), (788, 1199), (790, 1191.6), (795.6, 1191), (795.6, 1187.4), (804, 1186), (811, 1180), (815, 1174.6), (821, 1174), (821, 1168)]


def fig_3b(g):
    F = 20.; T = F-212.; f = lambda x: T+(x-603 if x < 697 else 93+.4*(x-696)); P = [(f(x), y) for x, y in C3]; Q = [(f(x), y) for x, y in C3b]; rug = -T+16
    trek(g, HOUT, 590, 1037, stuk(P, 1421.5, 1509), rug); trek(g, BLAUW, 590, 1037, stuk(P, 1218, 1421.4), rug); trek(g, BLAUW, 860, 1037, Q, rug); trek(g, GOUD, 860, 1037, [(f(821)-1, 1174), (f(821)-1, 1166)], rug)
    om = [(558, 1136.6), (558, 1509)]; vol = lambda m: Polygon(om+C3+m+C3b+[(1037, 1168), (1037, 1136.6)]).buffer(0); g.vlak(vol(VAK_3), F, 22-F, KOPS); g.vlak(vol([]), F-22, rug, KOPS)
    g.vlak(box(700, 1207, 862, 1218.7), T+100, 60, BLAUW)                                            # het vlak tussen de lijst en het achthoekige vak
    g.draai(734, 1218.6, 0, [(0, 1), (.4, 2.6), (2.4, 3), (3.6, 2.4), (4, 4), (6, 8.4), (8.6, 14), (10, 16), (11.4, 16.4), (11.6, 14)], F-12, None, None, GOUD)
    W = [(.525*(x-821), y) for x, y in C3b]                                                          # de schuine zijde van de achthoek komt naar de kijker toe
    def schuin(h):
        trek(h, BLAUW, -134, 12, W, 40)
        band(h, -128, 6, 1191.6, 1209.4, 'ei', [-20-27*i for i in range(4)], 27, W, GOUD, 2.4, .6); band(h, -128, 6, 1174.8, 1186.6, 'blad', [-6-18*i for i in range(7)], 18, W, BLEEKROOD, 2.2, .6)
    draai_om(g.b, g.H, 921.5, round(-f(821), 1), -math.degrees(math.atan(.4)), schuin, B_72)
    band(g, 904, 1037, 1191.6, 1209.4, 'ei', reeks(939, 36, 1037), 36, Q, GOUD, 2.4); band(g, 914, 1037, 1174.8, 1186.6, 'blad', reeks(931, 24.8, 1037), 24.8, Q, BLEEKROOD, 2.2)
    band(g, 640, 1037, 1225, 1245.6, 'lelie', reeks(696, 42.6, 1040), 42.6, P, BLEEKROOD, 2.6); band(g, 605, 1037, 1268.6, 1293.6, 'ei', reeks(682, 49.6, 1040), 49.6, P, GOUD, 3.)
    for x in reeks(673, 16.9, 1030): g.vlak(box(x, 1250.4, x+7.4, 1264), f(663)+1.2, rug, GOUD); g.vlak(box(x-4.6, 1250.4, x-2.2, 1264), f(663)+.7, rug, GOUD)
    # de fries: een halffiguur tussen griffioenen en vazen
    q = lambda *p: Polygon(p).buffer(0); m = 824.6
    vaas = q((657, 1312), (663, 1318), (665, 1321), (660, 1325), (660, 1334), (666, 1343), (670, 1349), (669, 1356), (667, 1370), (663, 1380), (660, 1388), (660, 1393), (659, 1402), (662, 1408), (668, 1412), (671, 1416.6), (657, 1416.6)); fig = q((m, 1313), (833, 1313), (839, 1318), (840, 1326), (837, 1334), (832, 1339), (836, 1342), (846, 1345), (856, 1351), (862, 1358), (860, 1364), (852, 1360), (842, 1354), (838, 1358), (836, 1366), (838, 1380), (845, 1388), (853, 1392), (846, 1396), (838, 1395), (836, 1404), (832, 1412), (827, 1404), (m, 1392))
    grif = [q((757, 1318), (764, 1314), (769, 1318), (768, 1326), (772, 1338), (768, 1341), (763, 1338), (755, 1336), (754, 1326)), q((703, 1322), (712, 1328), (722, 1336), (733, 1341), (745, 1340), (752, 1348), (750, 1360), (738, 1363), (726, 1357), (718, 1345), (708, 1332)), q((722, 1338), (722, 1330), (728, 1322), (740, 1322), (752, 1328), (757, 1336), (745, 1337), (736, 1332), (733, 1338)),
        q((745, 1340), (757, 1342), (767, 1345), (769, 1365), (773, 1378), (766, 1388), (772, 1396), (758, 1400), (756, 1411), (750, 1412), (744, 1400), (738, 1392), (742, 1375), (742, 1362), (750, 1356)), q((662, 1395), (668, 1390), (678, 1388), (684, 1380), (688, 1388), (696, 1396), (700, 1403), (724, 1404), (724, 1410), (704, 1409), (690, 1407), (676, 1406), (664, 1402))]
    D = lijnwerk_('3b fries', (604, 1309.6, 1037, 1420), .5); M = unary_union(spiegel(spiegel([vaas], 657)+grif+[fig], m)+[D.intersection(box(604, 1312, 1037, 1417.6)).buffer(1.4).buffer(-.9)]).intersection(box(611, 1310, 1037, 1420)); relief_(g, M, D, f(603), 3.4, GOUD, 4., .7)


@blad(B_72, 'Caissonzolderingen', (12, -58), 1571, ligt=-1)
def _(b, H):
    g = Gevel(b, H, B_72)
    for f in (fig_1a, fig_1b, fig_2a, fig_2b, fig_3a, fig_3b): f(g)
