"""Gugel, plaat IV.15: borstweringen. Staande uitgezaagde planken tussen een handregel en een onderregel; elke plank is los en de openingen liggen op de naden."""
from i_152_vullingen import *

B_153 = '187L'


# ---- Een plank uit de plaat ----
def plank_153(naam, y0, y1, vakken, wel, k=0., sym=1, onder=0, open_=.9, niveau=.35, dik=.6, steun=.09, klein=1.5, dicht=(), groei=1.2, blad_=None):
    """De openingen in een staande plank, in de maat (0 tot p, y): de planken `vakken` = [(links, rechts, gespiegeld)] op elkaar gelegd, met sym=1 ook met hun spiegelbeeld. `wel` zijn punten op de plaat in de openingen, `k` is hoeveel mm de figuur per mm naar beneden opzij loopt, met onder=1 loopt een opening aan de onderkant door en `dicht` zijn lijnen op de plaat waar de omtrek te licht gedrukt is."""
    blad_ = blad_ or B_153; alle = bestand(blad_); sleutel = json.dumps([y0, y1, vakken, wel, k, sym, onder, open_, niveau, dik, steun, klein, dicht, groei]); p = round(sum(v[1]-v[0] for v in vakken)/len(vakken), 2)
    if alle.get(naam, {}).get('eis') != sleutel:
        Z = 8; m, n = round((y1-y0)*Z), round(p*Z); ym = (y0+y1)/2; veld = (min(v[0] for v in vakken)-6, y0-4, max(v[1] for v in vakken)+6, y1+4); h = Hek(blad_, veld, (0, 0)); dst = nd.distance_transform_edt; som = []
        for xa, xb, om in vakken:
            t = (np.arange(n)+.5)/n; T, Y = np.meshgrid(t[::-1] if om else t, y0+(np.arange(m)+.5)/Z); X = xa+T*(xb-xa)+k*(Y-ym); a = nd.map_coordinates(h.a, [(Y-veld[1]+6)*2-.5, (X-veld[0]+6)*2-.5], order=1, mode='nearest'); a = nd.gaussian_filter(np.clip(a, 0, 1), 1.2)
            if som: a = min((nd.shift(a, (i, j), order=0, mode='nearest') for i in range(-10, 11, 2) for j in range(-8, 9, 2)), key=lambda b: float(((b-som[0])[10:-10, 10:-10]**2).sum()))
            som.append(a)
        a = np.mean(som, 0); a = (a+a[:, ::-1])/2 if sym else a; w = 3*Z; a = np.pad(a, ((0, 0), (w, w)), mode='symmetric'); a = np.pad(a, ((w, 0), (0, 0)), constant_values=1.); a = np.pad(a, ((0, w), (0, 0)), constant_values=0. if onder else 1.)
        def plaats(x, y): xa, xb, om = next(v for v in vakken if v[0] <= x-k*(y-ym) <= v[1]); t = (x-k*(y-ym)-xa)/(xb-xa); return 1-t if om else t
        for q in dicht:
            for (x0, y0_), (x1, y1_) in zip(q, q[1:]):
                for t in np.linspace(0, 1, 60):
                    x, y = x0+(x1-x0)*t, y0_+(y1_-y0_)*t; s_ = plaats(x, y)
                    for s in ((s_, 1-s_) if sym else (s_,)): i, j = int((y-y0)*Z)+w, int(s*n)+w; a[max(i-3, 0):i+4, max(j-3, 0):j+4] = 1.
        wit = a < niveau; ruim = dst(~(dst(wit) > open_*Z)) <= open_*Z+.5; lab, _ = nd.label(ruim); kies = set()
        for x, y in wel:
            for s in ((plaats(x, y), 1-plaats(x, y)) if sym else (plaats(x, y),)): i, j = int((y-y0)*Z)+w, int(s*n)+w; q = lab[max(i-5, 0):i+6, max(j-5, 0):j+6]; kies |= set(q[q > 0].tolist())
        ruim = np.isin(lab, sorted(kies)); ruim |= (dst(~ruim) <= groei*Z) & (a < .45); ruim = dst(~(dst(ruim) > .3*Z)) <= .3*Z+.5; c = (dst(ruim)-dst(~ruim))/Z+dik; vol = vlakken_152(np.pad(nd.gaussian_filter(c, 2.), 1, constant_values=-1.), 0., lambda x, y: ((x-1+.5-w)/Z, y0+(y-1+.5-w)/Z)).intersection(box(0, y0, p, y1+(3 if onder else 0)))
        alle[naam] = {'eis': sleutel, 'v': [[[round(v, 2) for xy in list(e.coords)[:-1] for v in xy] for e in (d.exterior, *(i for i in d.interiors if Polygon(i).area > .4))] for d in delen(vol.simplify(steun)) if d.area > klein]}; MAP.mkdir(exist_ok=True); (MAP/f'{blad_}.json').write_text(json.dumps(alle, separators=(',', ':'))+'\n', encoding='utf-8', newline='\n')
    r = lambda v: list(zip(v[::2], v[1::2])); return p, unary_union([Polygon(r(d[0]), [r(i) for i in d[1:]]).buffer(0) for d in alle[naam]['v']])


def vakken_153(*X, om=()):
    """Planken tussen de naden X; `om` zijn de nummers van de gespiegelde planken."""
    return [(a, b, int(i in om)) for i, (a, b) in enumerate(zip(X, X[1:]))]


# naam: (y0, y1, planken om op elkaar te leggen, punten in de openingen, scheefloop, symmetrisch, onder open)
MOTIEF_153 = {
    'b2': (260.5, 400, vakken_153(429, 469, 509), [(431, 328), (449, 310), (449, 347.5)], 0, 1, 0),
    'b2v': (423, 463, vakken_153(429, 469, 509), [(431, 457), (449, 432)], 0, 1, 1),
    'b3': (261, 400, vakken_153(613, 655, 697.5), [(656, 272), (656, 300), (656, 317), (656, 330), (656, 341), (644.4, 341), (656, 355), (656, 385), (634, 271.5), (634, 288), (634, 367), (634, 385)], 0, 1, 0, dict(niveau=.16, open_=.7)),
    'b3v': (424, 463, vakken_153(613, 655, 697.5), [(657, 436), (634, 432), (657, 455)], 0, 1, 1, dict(niveau=.16, open_=.7)),
    'b4': (259, 399, vakken_153(834.5, 874.3, 914), [(836.5, 290), (836.5, 314), (836.5, 341), (836.5, 360), (836.5, 385), (854, 269), (854, 290), (854, 326), (854.5, 360), (854, 388)], 0, 1, 0),
    'b4v': (422, 462, vakken_153(834.5, 874.3, 914), [(836, 430), (836, 455), (854.5, 431.5)], 0, 1, 1, dict(niveau=.2)),
    'b5': (560, 689, vakken_153(191, 230, 269), [(231, 600), (231, 580), (231, 660), (231, 650)], 0, 1, 0, dict(niveau=.13, open_=.8)),
    'b6': (560, 688, vakken_153(401.5, 432.5, 463.5, 494), [(433, 590), (433, 573), (433, 612), (433, 650)], 0, 1, 0),
    'b7': (558, 688, vakken_153(594.5, 635, 676, 717), [(637, 589), (637, 638), (636, 574), (636, 620), (636, 652)], 0, 1, 0),
    'b8': (558, 687, vakken_153(806, 853, 898.5, om=(1,)), [(809, 574), (807.5, 600), (809, 630), (807.5, 645), (851, 571), (842, 598), (850, 614), (851, 640), (848, 654)], 0, 0, 0, dict(niveau=.15, open_=.7)),
    'b9': (858, 1043, vakken_153(177, 223, 269.5), [(224.5, 872), (224.5, 888), (226, 912), (224, 988), (224, 1010), (223, 1028.5)], -.01, 1, 0, dict(groei=.4, open_=.5)),
    'b10': (854, 1046, vakken_153(378.5, 425, 471, 517), [(427, 875), (427, 864), (426, 901), (426, 929), (434, 950), (426, 971), (426, 998), (426, 1020), (428, 1024), (426, 1034)], -.004, 1, 0, dict(groei=.4, open_=.5, niveau=.3)),
    'b11': (856, 1044, vakken_153(586, 632.5, 679, om=(0,)), [(634, 930), (633.5, 945.5), (634, 966), (634, 985), (640, 1003), (633.5, 1013), (634, 1023), (677, 891), (678, 903), (670, 914), (677, 930), (672, 947), (677.5, 969), (677.5, 980)], 0, 0, 0, dict(groei=.4, niveau=.15, open_=.6)),
    'b12': (855, 1043, vakken_153(782.5, 829.5, 876.5, 924), [(832, 875), (838, 875), (831, 866), (831, 893.5), (832, 903), (840, 902), (831, 932.5), (840, 946), (831, 962), (836, 990), (837, 980), (831, 1006.5), (831, 1022)], 0, 1, 0, dict(groei=.4, open_=.5, niveau=.2)),
    'b13': (1206, 1395, vakken_153(174, 220, 266), [(223, 1228), (222.5, 1252.5), (224, 1266), (223, 1290), (228, 1315), (220, 1342.5), (226, 1354), (219.5, 1373)], -.021, 1, 0, dict(groei=.4, niveau=.15, open_=.6)),
    'b14': (1206, 1397, vakken_153(375.5, 422, 469, 515.5), [(425, 1228), (424, 1240), (424, 1268.5), (423.5, 1334.5), (424, 1360), (424, 1374)], -.0125, 1, 0, dict(groei=.4, open_=.4)),
}


def motief_153(naam): y0, y1, v, wel, k, sym, onder, *meer = MOTIEF_153[naam]; return plank_153(naam, y0, y1, v, wel, k, sym, onder, **(meer[0] if meer else {}))


# ---- Het timmerwerk ----
def rij_153(naam, X, extra=()):
    """De openingen van een motief op hun plaats tussen de naden X = [(links, rechts, gespiegeld), ...], met de losse motieven `extra` erbij."""
    uit = []
    for a, b, om in X:
        for n in (naam, *extra):
            p, D = motief_153(n); D = affine_transform(D, [-1, 0, 0, 1, p, 0]) if om else D; uit.append(affine_transform(D, [(b-a)/p, 0, 0, 1, a, 0]))
    return uit


def planken_153(g, X, y0, y1, gaten, achter=-6., voor=0., grens=None, fase=None):
    """Losse planken naast elkaar met een open naad; `fase` = (breed, diep) geeft elke plank en elk gat een schuine kant."""
    weg = unary_union(gaten)
    for a, b, _ in X:
        v = box(a+.12, y0, b-.12, y1).difference(weg); v = v if grens is None else v.intersection(box(grens[0], y0, grens[1], y1))
        for d in delen(v.buffer(-.1).buffer(.1).simplify(.04)):
            if d.area < 6: continue
            if fase: afgeschuind_153(g, d, *fase, achter, voor)
            else: hout_150(g, d, achter, voor)


def gaaf_153(e, b):
    """Een gesloten omtrek zonder heel korte zijden, en zonder zijden die omklappen als hij `b` naar binnen schuift (met een minteken naar buiten)."""
    p = [(round(x, 1), round(y, 1)) for x, y in Polygon(e).exterior.coords][:-1]; p = p if Polygon(p).exterior.is_ccw else p[::-1]; ruim = Polygon(p).envelope.buffer(.15)
    while len(p) > 4:
        n = len(p); r = [((p[(i+1) % n][0]-p[i][0]), (p[(i+1) % n][1]-p[i][1])) for i in range(n)]; L = [math.hypot(*v) for v in r]; k = min(range(n), key=lambda i: L[i])
        if L[k] < .05: p.pop(k); continue
        hoek = [math.atan2(r[i-1][0]*r[i][1]-r[i-1][1]*r[i][0], r[i-1][0]*r[i][0]+r[i-1][1]*r[i][1]) for i in range(n)]
        if L[k] < .45: p.pop(k if abs(hoek[k]) < abs(hoek[(k+1) % n]) else (k+1) % n); continue
        over = [L[i]-b*(math.tan(max(-1.45, min(1.45, hoek[i]/2)))+math.tan(max(-1.45, min(1.45, hoek[(i+1) % n]/2)))) for i in range(n)]; k = min(range(n), key=lambda i: over[i])
        if over[k] > .02: break
        # de zijde vervalt: haar buren worden doorgetrokken, of, als die elkaar niet dichtbij snijden, het einde dat de omtrek het minst verandert
        j = (k+1) % n; (a, c), (d, e_), (dx, dy) = r[k-1], r[j], r[k]; det = a*e_-c*d; t = (dx*e_-dy*d)/det if abs(det) > 1e-6 else -9e3; x = (p[k][0]+a*t, p[k][1]+c*t); vlak = lambda u, v, w: abs((v[0]-u[0])*(w[1]-u[1])-(v[1]-u[1])*(w[0]-u[0])); keus = 0 if math.dist(x, ((p[k][0]+p[j][0])/2, (p[k][1]+p[j][1])/2)) < L[k]+.6 and ruim.covers(Point(x)) else 1 if vlak(p[k-1], p[k], p[j]) < vlak(p[k], p[j], p[(j+1) % n]) else 2
        if keus == 0: p[k] = x
        p.pop(k if keus == 1 else j)
    return Polygon(p)


def vouw_153(p, b):
    """De vlakken van een schuine kant langs de omtrek p, elk met een punt op de rand en de richting naar het hout toe, en of geen ervan omklapt."""
    p = list(p.exterior.coords)[:-1]; n = len(p); s = math.copysign(1, b); b = abs(b); N = [(-(y1-y0)/math.dist((x0, y0), (x1, y1))*s, (x1-x0)/math.dist((x0, y0), (x1, y1))*s) for (x0, y0), (x1, y1) in zip(p, [*p[1:], p[0]])]; r = []
    for i in range(n): (a, c), (d, e) = N[i-1], N[i]; k = b/max(.12, 1+a*d+c*e); r.append((p[i][0]+(a+d)*k, p[i][1]+(c+e)*k))
    V = [(p[i], N[i], Polygon([p[i], p[(i+1) % n], r[(i+1) % n], r[i]])) for i in range(n)]; binnen = Polygon(r); return [(a, c, v.buffer(0)) for a, c, v in V], binnen.is_valid and all(v.is_valid for *_, v in V)


def afgeschuind_153(g, d, b, h, achter=-6., voor=0., mat=HOUT):
    """Een uitgezaagd stuk met rondom en om elk gat een schuine kant, `b` breed en `h` diep. Smalle resten waar geen twee schuine kanten passen liggen iets dieper."""
    top = [q for q in delen(d.buffer(-b, join_style=2, mitre_limit=8).buffer(-.7, join_style=2).buffer(.7, join_style=2, mitre_limit=2.4).simplify(.06)) if q.area > 2]; vol = unary_union([q.buffer(b, join_style=2, mitre_limit=8) for q in top])
    for q in top:
        hout_150(g, q.buffer(.03, join_style=2), achter, voor, mat); w = q.buffer(b, join_style=2, mitre_limit=2.6)
        for e, binnen in ((w.exterior, 1), *((e, 0) for e in w.interiors)):
            p = gaaf_153(e, b if binnen else -b); V, vrij = vouw_153(p, b if binnen else -b)
            if vrij and (binnen or w.buffer(.1).covers(unary_union([f for *_, f in V]))): rand_(g, p, [(0, -h), (b, 0)], voor, binnen, mat, -achter-.02); continue
            ring = Polygon(w.exterior).difference(q) if binnen else Polygon(e).buffer(b, join_style=2, mitre_limit=8).difference(Polygon(e)).intersection(w).difference(q)
            glad(g, lambda: [schuinkant_150(g, v.intersection(ring), (x0+n[0]*b, y0+n[1]*b), (-n[0], -n[1]), achter, voor, h/b, mat) for (x0, y0), n, v in V])
    for q in delen(d.difference(vol.buffer(.05))):
        if q.area > 1.2 and not q.buffer(-.3).is_empty: hout_150(g, q, achter, voor-h*.7, mat)


def naadkant_153(g, v, a, e, los, b, h, achter=-6., voor=0.):
    """Een plank waarvan de lange kanten a en e over de stukken `los` zijn afgeschuind, met een schuine stop aan de einden."""
    S = [(box(x, p, x+b, q) if n > 0 else box(x-b, p, x, q), x, n, p, q) for x, n in ((a, 1), (e, -1)) for p, q in los]; hout_150(g, v.difference(unary_union([s[0] for s in S]).buffer(1e-4)), achter, voor)
    for _, x, n, p, q in S:
        c, m = x+n*b, min(b, (q-p)/2); schuinkant_150(g, VEEG([(c, p), (c, q), (x, q-m), (x, p+m)]), (c, p), (-n, 0), achter, voor, h/b); schuinkant_150(g, VEEG([(x, p), (c, p), (x, p+m)]), (x, p), (0, 1), achter, voor, h/m); schuinkant_150(g, VEEG([(x, q), (c, q), (x, q-m)]), (x, q), (0, -1), achter, voor, h/m)


def regel_153(g, x0, x1, P, achter=-12.): liggend_150(g, [(achter, P[0][1]), *P, (achter, P[-1][1])], x0, x1)


def klem_153(g, x0, x1, P, spijkers=()):
    """Een plint voor en een gelijke achter de planken langs."""
    regel_153(g, x0, x1, [(max(u, .1), y) for u, y in P], .02); liggend_150(g, [(-6.02, P[0][1]), (-6.02, P[-1][1]), *[(-6-u, y) for u, y in P[::-1]]], x0, x1)
    for x, y, u in spijkers: nagel_150(g, x, y, 2.1, u)


BOVEN_153 = [(8, 236.4), (8, 241), (6.6, 245), (3, 247.6), (3, 253.6), (5, 254.6), (5, 257), (2.4, 260)]; ONDER_153 = [(3, 400.6), (3.6, 403.6), (6, 406.4), (6, 415), (4.6, 418), (3, 420), (2.4, 422.6)]


def fig_1(g):
    los = [(266.4, 276.4), (285, 370.4), (382, 392)]; b = 4.4
    for a, e, _ in vakken_153(187.4, 228, 269.6, 309.8):
        a, e = a+.12, e-.12; m = (a+e)/2; naadkant_153(g, box(a, 236.4, e, 409).difference(unary_union([Point(m, y).buffer(r, 14) for y, r in ((276, 4.7), (377.4, 5.6))])), a, e, los, b, 3.4)
        v = VEEG([(a, 409.02), (e, 409.02), (e, 437), (m+16.4, 437.4), (m+4.8, 460), (m-4.8, 460), (m-16.4, 437.4), (a, 437)]); rond = Point(m, 428).buffer(4.8, 14); hout_150(g, v.buffer(-3.77, join_style=2).difference(rond), -6, 0); knip_rand(g, v, [(0, -2.6), (3.8, 0)], 0, None, HOUT, 5.98)
    klem_153(g, 185.6, 311, [(8, 235.6), (8, 238), (4.6, 242), (4.6, 245), (3, 246), (3, 249), (2.4, 252)]); klem_153(g, 185.6, 311, [(3, 401), (3.6, 403.6), (6, 406.6), (6, 414), (4.6, 415.6), (2.8, 419.6)])


def fig_2(g):
    N = (389, 429, 469, 511); X = vakken_153(*N); m = [409, 449, 489]; ruit = lambda x, y: VEEG([(x, y-3.2), (x+3.2, y), (x, y+3.2), (x-3.2, y)]); gaten = unary_union(rij_153('b2', X)+rij_153('b2v', X)+[Point(x, y).buffer(5, 12) for x in m for y in (257.2, 401.2)]+[ruit(x, y) for x in N for y in (267.8, 302.6, 355.4, 392)])
    for a, e, _ in X: a, e = max(a+.12, 392), e-.12; naadkant_153(g, box(a, 236.4, e, 462.6).difference(gaten), a, e, [(272, 298.4), (359.6, 387.8)], 3.6, 2.8)
    klem_153(g, 390.4, 512.4, BOVEN_153); klem_153(g, 390.4, 512.4, ONDER_153, [(x, 410.6, 6) for x in m])


def fig_3(g):
    X = vakken_153(613, 655, 697.6); alle = [(570.4, 613, 0), *X, (697.6, 740, 0)]; gaten = rij_153('b3', alle)+rij_153('b3v', alle); m = [591.7, 634, 676.3, 719]
    for x in m: gaten += [VEEG([(x-1.4, 294), (x+1.4, 294), (x+1.2, 303), (x+2.6, 306), (x+2, 309), (x-2, 309), (x-2.6, 306), (x-1.2, 303)]), VEEG([(x, 325.4), (x+2.6, 328), (x+1.6, 333.4), (x-1.6, 333.4), (x-2.6, 328)]), VEEG([(x-1.2, 360), (x+1.2, 360), (x+1, 352), (x+2.6, 350), (x, 346.6), (x-2.6, 350), (x-1, 352)]), VEEG([(x-1, 434), (x+1, 434), (x+1.8, 438.6), (x, 440.4), (x-1.8, 438.6)])]
    planken_153(g, alle, 236.4, 462.6, gaten, grens=(590, 719)); klem_153(g, 588.6, 720.4, BOVEN_153); klem_153(g, 588.6, 720.4, ONDER_153, [(x, 410.6, 6) for x in m[1:3]])


def fig_4(g):
    X = vakken_153(794.4, 834.5, 874.3, 914.4); gaten = rij_153('b4', X)+rij_153('b4v', X)+[box(x-m, p, x+m, q) for N, m, R in (((814.4, 854.4, 894.4), 4.4, ((280, 301), (353, 383))), ((834.5, 874.3), 6.1, ((275, 306), (347, 376)))) for x in N for p, q in R]; planken_153(g, X, 235, 459, gaten, grens=(796, 913.4)); klem_153(g, 794.4, 915, [(u, y-1.8) for u, y in BOVEN_153]); klem_153(g, 794.4, 915, [(u, y-1.4) for u, y in ONDER_153], [((a+b)/2, 408.8, 6) for a, b, _ in X])


def zoom_153(g, x0, x1, P, y=689.4):
    """De plint onder de planken: een lat en daaronder een plank met een uitgezaagde onderkant."""
    regel_153(g, x0, x1, [(5.4, y), (5.4, y+2.6), (4, y+3.8)], .02); hout_150(g, VEEG([(x0, y+3.82), *P, (x1, y+3.82)]), .02, 3.4)


def vier_153(g, naam, X, grens, P, y=538.4):
    """Planken onder een lijst, met de zoomplank langs de onderkant."""
    planken_153(g, X, y, 706, rij_153(naam, X), grens=grens); klem_153(g, grens[0]-1.4, grens[1]+1.4, [(8, y), (8, y+3.6), (5.4, y+6.6), (5.4, y+16.4), (3, y+18), (2.4, y+20)]); zoom_153(g, grens[0]-1, grens[1]+1, P)


def boogje_153(x0, x1, y, h, n=9):
    """Een hangend boogje in de zoom van x0 tot x1."""
    return [(x0+(x1-x0)*(1-math.cos(math.pi*i/n))/2, y+h*math.sin(math.pi*i/n)) for i in range(n+1)]


def fig_5(g):
    X = vakken_153(191, 230, 269.4, 308); vier_153(g, 'b5', X, (192, 306), [(191, 724.6), (196, 725.6), *boogje_153(203, 219, 719.6, 6), (214.4, 717.6), *vloei([(214.4, 717), (217, 710), (223, 706.6), (230, 705.6), (237, 706.6), (243, 710.4), (245.6, 717)], 4), (245, 718.6), *boogje_153(241.6, 256, 719.6, 5), *boogje_153(256.4, 282, 721.6, 5), *boogje_153(282.4, 296, 719.6, 5.6), (290.4, 716.6), *vloei([(290.4, 716.6), (292.4, 711), (298, 707), (307, 705.6)], 4)])


def fig_6(g):
    X = vakken_153(401.6, 432.6, 463.6, 494.6); vier_153(g, 'b6', X, (400.4, 495), [*vloei([(399.4, 709), (407, 710.4), (414, 714), (417.6, 720)], 4), *boogje_153(411, 431, 721, 7), *boogje_153(431.4, 471, 721.4, 7), *boogje_153(465.4, 483, 721, 7.4)[2:], *vloei([(479.6, 717.6), (483, 712), (489, 709.6), (496, 708.6)], 4)])


def fig_7(g):
    X = vakken_153(594.4, 635, 676, 717.4); vier_153(g, 'b7', X, (594.8, 717), [(593.8, 730), (600, 728.6), (606, 725.6), (611, 722.6), *boogje_153(611.4, 626.6, 720.6, 6), *vloei([(620.6, 717.4), (619.6, 713), (624, 708), (634, 705.8), (644, 708), (649, 713), (647.4, 718)], 4), *boogje_153(642, 658, 720.6, 4.6), *boogje_153(658.4, 692, 722.4, 7.4), *boogje_153(692.4, 709, 720.4, 6.4), *vloei([(703, 717), (702.4, 711.4), (707.4, 706.8), (718, 704.8)], 4)], 537.8)


def fig_8(g):
    X = [(762, 806, 1), (806, 853, 0), (853, 898.5, 1), (898.5, 945, 0)]; vier_153(g, 'b8', X, (762.6, 944.6), [(761.6, 730), (766, 727), (773, 725.6), (781, 727), (788.6, 721.6), *boogje_153(789, 800, 721.4, 5.6), *vloei([(795.4, 719), (796, 715.6), (800.6, 713), (806, 712.6), (811.4, 713.6), (815, 717), (814, 721)], 4), *boogje_153(814.6, 827, 721.4, 5.4), (832, 725), (842, 726), (849, 725.6), (852.6, 729.4), (856, 725.8), (863, 725), (870, 724.6), (877.6, 721.6), *boogje_153(878, 890, 721.4, 5.6), *vloei([(887, 719), (888, 714.6), (892.6, 711.8), (898.6, 711), (905, 712.4), (909, 716.6), (909.6, 720.6)], 4), *boogje_153(910, 925, 720.8, 5.4), (931.6, 724.6), (938, 725), (941.6, 728), (945.6, 730)], 537)


def leuning_153(g, x0, x1, y, Y=(0, 7.4, 9.6, 18.6, 21.6, 28, 31.4), u=11., achter=-17.):
    """Een handregel uit een stuk: een plat bovenblad, een band, een hol en een onderlijst."""
    a = [y+v for v in Y]; hol = [(u-1.6-3.6*math.sin(math.radians(w)), a[3]+(a[4]-a[3])*(1-math.cos(math.radians(w)))) for w in (0, 30, 60, 90)]; P = [(u, a[0]), (u, a[1]-1), (u-1, a[1]), (u-1.6, a[2]), *hol, (u-4.4, a[4]), (u-4.4, a[5]), (u-7.4, a[6])]
    liggend_150(g, [*P, *[(-6-q, w) for q, w in P[::-1]]] if achter < -16 else [(achter, a[0]), *P, (achter, a[6])], x0, x1)


def voet_153(g, x0, x1, y, h=24.6):
    """De onderregel met een afgeschuinde bovenkant."""
    P = [(1.4, y), (5.4, y+6.4), (5.4, y+h)]; liggend_150(g, [*P, *[(-6-q, w) for q, w in P[::-1]]], x0, x1)


def staand_153(g, naam, X, grens, y, yv, extra=(), vast=(), b=2.6, h=2., Y=None):
    """Planken met schuine kanten tussen een handregel en een onderregel."""
    planken_153(g, X, y+31.6, yv-.2, (rij_153(naam, X, extra) if naam else [])+list(vast), grens=grens, fase=(b, h)); leuning_153(g, grens[0]-2, grens[1]+1.6, y, *([Y] if Y else [])); voet_153(g, grens[0]-2, grens[1]+1, yv)


def ster_153(x, y): return spiegel_153(x, [(0, y-12), (2.9, y-6.4), (10.6, y-9.4), (7.2, y-3), (14, y), (7.2, y+3), (10.6, y+9.4), (2.9, y+6.4), (0, y+12)])


def spiegel_153(x, p):
    """Een symmetrische opening om de naad x; `p` is de rechterhelft van boven naar beneden."""
    return VEEG([(x+a, b) for a, b in p]+[(x-a, b) for a, b in p[::-1] if a > .01])


def fig_9(g):
    X = vakken_153(177, 223, 269.5, 316); staand_153(g, 'b9', X, (178, 316), 823.4, 1048.4, vast=[ster_153(x, 950) for x in (177, 223, 269.5, 316)], Y=(0, 7.8, 12, 21, 22.8, 28, 31.4))
    for i in range(15): x = 178.6+9.1*i; hout_150(g, VEEG([(x, 836), (x+8.6, 836), (x+4.3, 843.4)]).intersection(box(176, 0, 317.6, 999)), 9.42, 11)


def fig_10(g): staand_153(g, 'b10', vakken_153(378.6, 425, 471, 517), (379, 516.6), 823.6, 1048.6, Y=(0, 8, 11, 19, 22, 27.6, 31.4))


def fig_11(g):
    X = [(586, 632.5, 1), (632.5, 679.2, 0), (679.2, 726, 1)]; staand_153(g, 'b11', X, (586, 725.8), 823.8, 1048.6, vast=[ster_153(x, y) for x, y in ((632.5, 894.6), (726, 894.6), (586, 1021.6), (679.2, 1021.6))], Y=(0, 6.4, 9.4, 17, 21, 26.8, 31.4))


def fig_12(g): staand_153(g, 'b12', vakken_153(782.6, 829.5, 876.6, 923.6), (782.8, 923.4), 823.2, 1048.4, Y=(0, 6.4, 8, 16.4, 19.4, 26.6, 31.4))


def fig_13(g):
    X = vakken_153(174, 220, 266, 312.6); staand_153(g, 'b13', X, (174.4, 312.4), 1172.8, 1401.2, vast=[VEEG([(x, 1366.6), (x+5, 1372.4), (x, 1379), (x-5, 1372.4)]) for x in (174, 220, 266, 312.6)], Y=(0, 5.8, 6.6, 14, 17, 26.4, 31.4)); [nagel_150(g, x, 1195, 2., 6.6) for x in (176.6, 197, 220, 243, 266, 289, 311)]


def fig_14(g): X = vakken_153(375.6, 422, 469, 515.6); staand_153(g, 'b14', X, (376, 515), 1173, 1402.6, vast=[ster_153(x, 1301.6) for x in (375.6, 422, 469, 515.6)], Y=(0, 7, 8, 14.6, 16, 25.6, 31.4)); [nagel_150(g, x, 1194.4, 2.2, 6.6) for x in (378, 422, 469, 513)]


def fig_15(g):
    N = (585, 631.4, 678.5, 725.4); V = [Point(x, y).buffer(m, 12) for x in N for y, m in ((1251.8, 3.8), (1353.4, 3.8), (1303, 1.7))]
    for x in N: V += [spiegel_153(x, [(0, 1212.4), (4.2, 1221.6), (9, 1219.6), (15.6, 1227.4), (9.2, 1234.6), (4.6, 1232), (0, 1243.4)]), spiegel_153(x, [(0, 1361.8), (4.4, 1373.4), (9.2, 1370.2), (15.6, 1377.2), (9, 1384.6), (5, 1382.2), (0, 1393.6)]), *(VEEG([(x+a, y-5.8), (x+a+5.8, y), (x+a, y+5.8), (x+a-5.8, y)]) for a, y in ((0, 1293.1), (0, 1312.9), (-9.9, 1303), (9.9, 1303)))]
    staand_153(g, None, vakken_153(*N), (585, 725.2), 1173.4, 1403.6, vast=V, b=2.2, h=1.8, Y=(0, 7.6, 10.4, 16.6, 17.8, 26.6, 31.4))


def fig_16(g):
    N = (782.8, 829.5, 876.7, 923.8); boog = lambda y, h: [(6-w, y+h*math.sin(math.pi*w/12)) for w in (0, 1.5, 3, 4.5, 6)]; V = [Point(x, y).buffer(3.1, 12) for x in N for y in (1257.4, 1348.4)]+[Point((a+b)/2, y).buffer(4.7, 14) for a, b in zip(N, N[1:]) for y in (1275.4, 1332.8)]
    for x in N: V += [spiegel_153(x, [(0, 1220), (5.4, 1231.4), (13.4, 1231), (9, 1241.4), (13.8, 1243.6), *boog(1252, -1.8)]), spiegel_153(x, [(0, 1290.4), (4, 1296.4), (11.6, 1296.2), (7.4, 1303), (11.6, 1309.8), (3.8, 1309.8), (0, 1316)]), spiegel_153(x, [*boog(1353.6, 1.8)[::-1], (14, 1360.8), (9.4, 1365.2), (13.4, 1374), (5.4, 1373.6), (0, 1387.4)])]
    staand_153(g, None, vakken_153(*N), (783, 923.6), 1173.4, 1405, vast=V, b=2.4, h=1.8, Y=(0, 7, 9.6, 17.4, 18.4, 26.6, 31.4)); hout_150(g, box(781, 1184.4, 925.2, 1190.8).difference(unary_union([Point(913.4-15.1*i, 1190.8).buffer(5, 12) for i in range(9)])), 9.42, 11)


@blad(B_153, 'Borstweringen', (-26, 12), 1562)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9, fig_10, fig_11, fig_12, fig_13, fig_14, fig_15, fig_16): f(g)
