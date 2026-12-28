"""Gugel, plaat IV.14: vullingen. Uitgezaagde planken met rozetten, ranken en cirkels in driehoeken, ruiten en banden, getrokken uit de foto van de plaat."""
from i_151_traliewerk import *
import numpy as np
from shapely.affinity import scale
from shapely.ops import nearest_points
from smeed import Hek, MAP, F as FIJN, bestand
from scipy import ndimage as nd

B_152 = '186L'


# ---- De gaten uit de plaat ----
def vlakken_152(veld, niveau, punt, klein=.3):
    """De vlakken boven `niveau` in een raster, als omtrekken met gaten; `punt` rekent een beeldpunt om naar de plaat."""
    from skimage.measure import find_contours
    R = [r for r in (np.array([punt(x, y) for y, x in q]) for q in find_contours(veld, niveau) if len(q) > 8)]; A = [float(np.sum(r[:-1, 0]*r[1:, 1]-r[1:, 0]*r[:-1, 1]))/2 for r in R]; teken_ = 1 if A and max(A, key=abs) > 0 else -1; uit = [(Polygon(r).buffer(0), []) for r, a in zip(R, A) if a*teken_ > klein]; boom = STRtree([p for p, _ in uit])
    for r, a in zip(R, A):
        if a*teken_ < -klein: g = Polygon(r).buffer(0); k = [i for i in boom.query(g) if uit[i][0].area > g.area and uit[i][0].contains(g.representative_point())]; k and uit[min(k, key=lambda i: uit[i][0].area)][1].append(g)
    return unary_union([p.difference(unary_union(g)) if g else p for p, g in uit])


def trek_152(blad_, naam, soort, veld, dik=.35, sluit=.3, klein=1.2, open_=.8, scheef=None, glad_=.5, steun=.08, vorm=None, weg=None, dun=0., hoog=0, wel=(), snij=()):
    """De gaten in een zaagstuk, uit de foto van de plaat. Soort `lijn`: elk gat is met een lijn omtrokken; `zwart`: de gaten zijn zwart; `wit`: het hout is gearceerd en de gaten zijn wit. `dik` is de halve dikte van de omtreklijn, `sluit` dicht onderbrekingen, `open_` is de halve maat waaronder wit tussen de arcering geen gat is. Alleen binnen `vorm` en buiten de cirkel `weg` (x, y, straal); zwart smaller dan tweemaal `dun` is een lijn en geen gat. Met `wel` tellen alleen de gaten mee waar een van die punten in ligt; `snij` zijn lijnen waarover een gat van de arcering wordt gescheiden."""
    alle = bestand(blad_); sleutel = json.dumps([soort, list(veld), dik, sluit, klein, open_, scheef, glad_, steun, vorm, weg, dun, hoog, wel, snij])
    if alle.get(naam, {}).get('eis') != sleutel:
        Z = FIJN*2; h = Hek(blad_, veld, scheef); a = nd.gaussian_filter(h.cel(*veld, rand=2., F=Z), glad_*Z/4); inkt = a > .5; dst = nd.distance_transform_edt
        if soort != 'wit':
            from skimage.draw import polygon2mask
            Y, X = (np.indices(a.shape)+.5)/Z; X, Y = X+veld[0]-2, Y+veld[1]-2
            if dun: inkt = dst(~(dst(inkt) > dun*Z)) <= dun*Z+.5
            if vorm: inkt &= polygon2mask(a.shape, [((y-veld[1]+2)*Z, (x-veld[0]+2)*Z) for x, y in vorm])
            if weg: inkt &= np.hypot(X-weg[0], Y-weg[1]) > weg[2]
            if sluit: inkt = dst(dst(~inkt) <= sluit*Z) > sluit*Z-.01
            if soort == 'lijn': inkt = nd.binary_fill_holes(inkt)
            c = dst(inkt)-dst(~inkt); c = c/Z-dik if soort == 'lijn' else c/Z
        else:
            wit = ~inkt; kern_ = dst(wit) > open_*Z; ruim = dst(~kern_) <= open_*Z+.5; c = dst(ruim)-dst(~ruim); c = c/Z+dik
        c = np.pad(nd.gaussian_filter(c.astype(float), .6), 1, constant_values=-1.); vol = vlakken_152(c, 0., lambda x, y: (veld[0]-2+(x-.5)/Z, veld[1]-2+(y-.5)/Z))
        binnen = Polygon(vorm) if vorm else box(*veld); vol = vol.intersection(binnen).difference(unary_union([LineString(q).buffer(.3) for q in snij])); D = [d for d in delen(vol.simplify(steun)) if d.area > klein and d.bounds[3]-d.bounds[1] >= hoog and (not wel or any(d.distance(Point(q)) < .3 for q in wel))]; alle[naam] = {'eis': sleutel, 'v': [[[round(v, 2) for xy in list(e.coords)[:-1] for v in xy] for e in (d.exterior, *(i for i in d.interiors if Polygon(i).area > .4))] for d in D]}; MAP.mkdir(exist_ok=True); (MAP/f'{blad_}.json').write_text(json.dumps(alle, separators=(',', ':'))+'\n', encoding='utf-8', newline='\n')
    p = lambda v: list(zip(v[::2], v[1::2])); return [Polygon(p(d[0]), [p(i) for i in d[1:]]).buffer(0) for d in alle[naam]['v']]


def dubbel_152(D, x=None, y=None):
    """Van de helft links van x (en boven y) een spiegelbeeldig geheel."""
    v = unary_union(D)
    if x is not None: v = v.intersection(box(-99, -99, x+.02, 9e3)); v = v.union(spiegel_151(v, x))
    if y is not None: v = v.intersection(box(-99, -99, 9e3, y+.02)); v = v.union(flip_150(v, y))
    return [d for d in delen(v.buffer(.03).buffer(-.03)) if d.area > .8]


def rond_152(blad_, naam, soort, c, R, n, open_=.8, dik=.35, glad_=.8, steun=.1, klein=.8):
    """De gaten in een rozet met hart c en straal R: de n gelijke stukken en hun spiegelbeelden op elkaar gelegd. De gaten staan om het punt (0, 0)."""
    alle = bestand(blad_); sleutel = json.dumps(['rond', soort, c, R, n, open_, dik, glad_, steun, klein])
    if alle.get(naam, {}).get('eis') != sleutel:
        Z = FIJN*2; q = (c[0]-R-3, c[1]-R-3, c[0]+R+3, c[1]+R+3); a = Hek(blad_, q, (0, 0)).cel(*q, rand=0., F=Z); dst = nd.distance_transform_edt
        if soort == 'wit': wit = nd.gaussian_filter(a, Z/8) < .5; a = (dst(~(dst(wit) > open_*Z)) <= (open_+dik)*Z).astype(float)
        a = nd.gaussian_filter(a, glad_*Z/4); m = int((R+1)*Z); X, Y = np.meshgrid((np.arange(2*m)+.5)/Z-m/Z, (np.arange(2*m)+.5)/Z-m/Z); r, t = np.hypot(X, Y), np.arctan2(Y, X); som = np.mean([nd.map_coordinates(a, [(R+3+r*np.sin(w))*Z-.5, (R+3+r*np.cos(w))*Z-.5], order=1, mode='nearest') for k in range(n) for s in (1, -1) for w in (s*t+2*math.pi*k/n,)], 0); vol = vlakken_152(np.pad(np.where(r < R, som, 0.), 1), .5, lambda x, y: ((x-.5)/Z-m/Z, (y-.5)/Z-m/Z))
        alle[naam] = {'eis': sleutel, 'v': [[[round(v, 2) for xy in list(e.coords)[:-1] for v in xy] for e in (d.exterior, *(i for i in d.interiors if Polygon(i).area > .4))] for d in delen(vol.simplify(steun)) if d.area > klein]}; MAP.mkdir(exist_ok=True); (MAP/f'{blad_}.json').write_text(json.dumps(alle, separators=(',', ':'))+'\n', encoding='utf-8', newline='\n')
    p = lambda v: list(zip(v[::2], v[1::2])); return [Polygon(p(d[0]), [p(i) for i in d[1:]]).buffer(0) for d in alle[naam]['v']]


def pak_152(D, *P): return [min((d for d in D if d.distance(Point(q)) < .4), key=lambda d: d.area) for q in P]


def om_152(D, c, n, s=1, k=1.): return [affine_transform(rotate(scale(d, k*f, k, origin=(0, 0)), 360*i/n, (0, 0)), [1, 0, 0, 1, *c]) for d in D for i in range(n) for f in ((1, -1) if s else (1,))]


def gaten_152(tekst):
    """Getekende gaten, gescheiden door een streep: elk een omtrek van punten waar een vloeiende lijn doorheen loopt; bij een punt met een uitroepteken zit een hoek."""
    uit = []
    for t in tekst.split('|'):
        P = [(*map(float, q.strip('!').split(',')), q.endswith('!')) for q in t.split()]; h = [i for i, q in enumerate(P) if q[2]]; Q = [q[:2] for q in P]; n = len(Q)
        if h: r = [e for i, j in zip(h, h[1:]+[h[0]+n]) for e in vloei([Q[k % n] for k in range(i, j+1)], 4)[:-1]]
        else: r = vloei([*Q[-3:], *Q, *Q[:3]], 4)[8:-12]
        uit.append(Polygon(r).buffer(0))
    return uit


def ring_152(c, P):
    """Een zeshoek om c uit de top en de hoek linksboven, gespiegeld naar beneden en naar rechts."""
    (_, a), (x, y) = P; return [(c[0]+p, c[1]+q) for p, q in ((0, a), (x, y), (x, -y), (0, -a), (-x, -y), (-x, y))]


def heel_152(v, brug_=.75):
    """Een zaagstuk is een geheel: losse snippers vervallen en losse blaadjes krijgen een steeltje naar het hout ernaast."""
    D = sorted(delen(v.buffer(-.12).buffer(.12)), key=lambda d: -d.area); h = D[0]; los = [d for d in D[1:] if d.area > 2.2]
    ver = [d.distance(h) for d in los]
    while los:
        i = min(range(len(los)), key=lambda j: ver[j]); d = los.pop(i); ver.pop(i); a, b = nearest_points(d, h); L = math.dist(a.coords[0], b.coords[0]) or 1.; u = ((b.x-a.x)/L, (b.y-a.y)/L); h = unary_union([h, d, LineString([(a.x-u[0]*1.2, a.y-u[1]*1.2), (b.x+u[0]*1.2, b.y+u[1]*1.2)]).buffer(brug_, cap_style=2)]); h = max(delen(h), key=lambda e: e.area); ver = [min(v, e.distance(d)) for v, e in zip(ver, los)]
    return h


def zaag_152(g, vorm, gaten, achter=-6, voor=2, knip=None): v = g.vorm(vorm).difference(unary_union([d.buffer(0) for d in gaten])); v = v if knip is None else v.intersection(knip); hout_150(g, heel_152(v).simplify(.04), achter, voor)


def raam_152(g, buiten, binnen, achter, voor, f=0., h=0.):
    """Een lijstwerk van losse regels met verstekken tussen twee gelijkvormige omtrekken; `f` breed en `h` diep is de schuine kant aan de binnenzijde."""
    for i in range(len(buiten)):
        j = (i+1) % len(buiten); a, b, c, d = buiten[i], buiten[j], binnen[j], binnen[i]; t = 1-f/(LineString([a, b]).distance(Point(d)) or 1.) if f else 1.; m0, m1 = [tuple(p[k]+(e[k]-p[k])*t for k in (0, 1)) for p, e in ((a, d), (b, c))]; stuk_151(g, VEEG([a, b, m1, m0]), achter, voor)
        if f: L = math.dist(m0, m1); n = (-(m1[1]-m0[1])/L, (m1[0]-m0[0])/L); s = 1 if (d[0]-m0[0])*n[0]+(d[1]-m0[1])*n[1] > 0 else -1; schuinkant_150(g, VEEG([m0, m1, c, d]), m0, (n[0]*s, n[1]*s), achter, voor, h/f)


# ---- De vullingen ----
def fig_1(g):
    veld = (244, 116, 508, 220); D = trek_152(B_152, 'band', 'lijn', veld, vorm=[(256, 129), (503, 131), (503, 205), (256, 204.6)], klein=2.4); D += [VEEG([(504, 167.6), (486.6, 190), (494, 190.8), (504, 192)]), VEEG([(498.6, 132.8), (504, 132.8), (504, 139.6)])]
    v = VEEG([(247.4, 119.6), (503, 121), (502, 140), (503.6, 158), (502.4, 178), (503.6, 196), (502.6, 215), (247.4, 214)]); zaag_152(g, v, D)


def fig_2(g):
    m = 550.6
    # het onderste veld is een palmet, gelijk aan weerskanten van zijn as; daarboven een rank met een bladkelk, een krul en een rozet
    onder = dubbel_152([*gaten_152('''341,631! 317,641.6! 321,650 326.6,656 331.4,662 333.4,668! 336,665.4 339.4,668.6! 339.6,660.6 343,660 345.6,663.6 347.6,661 347,656.4 343.6,653.6 339.6,655.8 334,655.6 330,652 324.8,654! 323,648 324.6,644 328.4,638.6! 331.4,642 337.6,642 341,646.6 345.6,651 348,648.6! 347,645 343.4,642 342.2,636
        | 313,644! 304.6,648.6! 307,651 309.6,653! 312,653.4! | 302,648.4! 292,654! 296,655 300,657 303,659.6! 301.6,654 | 290,655! 281.6,660! 284,663 288,662 290.6,664.4! 290,659 | 279.6,662.4 276.2,665 278.6,668.4 283,668.8 286.2,666 283.6,662.8 | 265.4,667! 249.4,676.6! 252.6,680 256,679.6 259.6,676.4 262.6,672 266.8,669.6!
        | 257.4,682! 262,684.4 267.6,684.4 273.6,681.6! 270.6,685.4 267.8,688.4 262.6,689.4 258.6,687 | 245,681.4! 241,685 240.6,690 244,695.4 248,697 249.6,693 249.4,688 246,685.4 | 236,682! 223.6,688.2! 230.6,690.6 236.4,693.6! 235.4,688 | 214,691! 211.6,695 212.6,699 216,700 219.4,698 218.4,694.6 215.6,695 217,692 | 208.6,694.6! 196.6,700.2! 210.4,700.2! 209.4,697.6 | 222.4,693.4! 221.6,700.2! 234.6,700.2! 229,696.6
        | 294.4,679.4! 293.6,677 299.6,671.6 308,669.4 317,669.2 325.4,672 333,678.6! 324,673.6 315,672 306,674.2 299.4,678.8 | 278.6,690! 279,699.6! 266.6,699.6! 274,695 | 281.4,699.8! 285.8,695! 287.4,699.8! | 290.4,699.8! 295.4,695.4! 301,699.8! | 287.6,691.6! 294.4,691.6! 291,696.4! | 307.6,686! 304.6,690 304.6,695 307.4,699.4! 308.6,694 307.4,690
        | 327,696! 327.4,691.6 331.4,690.2 335,692.6 334.6,696 331.6,698! 330.8,694.4 | 322,687! 325,683.4 329.6,683.4 332.6,687! 328,685.8'''), Point(313.4, 683).buffer(1.8, 6), Point(350.9, 696).buffer(2.6, 6)], 350.9)
    hart = (487.4, 643); boven = [*gaten_152('''529.6,537! 518,542.8! 521.4,546.2 525.4,543 | 501,551.4! 486.6,558.4! 490,562 490.6,568! 493.4,564 497.6,558.6 501.6,555.4! | 474.4,567! 468.6,573 466.6,577.6! 471,577.4 478,574.6! 478.2,580 474.6,588 479,592 476,596.6 472.4,600.8 468.4,604.6! 478,604.8 486,604.6 493.6,606! 491,601 487.4,595.4 487,592 483.6,588 481,584.6! 488.4,583.6! 488.6,577 486.4,571.6 479,571.2
        | 466.4,567.6! 452.6,575.6! 458,576.4 463.4,579.6! 464.6,573.6 | 499.4,585! 498.2,576 500,567 505,560.6 512,558.4 519,559.6 522.6,563.6 521.6,567.6 517.6,569 514.4,566.6 515.2,563.6! 510,562.6 505.4,566.4 505,572 508,576.4 513.6,578.6! 506,581 | 531.4,578.6! 526,586.6 523,595.6 522.8,603 526,607.4 531.4,607.6! | 500.6,590.4! 510.6,592.6! 506.6,596 504,599.4! 502.6,595 | 503.6,601.4! 511.6,601.4! 507.6,608!
        | 443,589.6 447,584 453,582.8 458.4,586 460.6,591.6 459.4,597.6! 457.6,592 454.6,587.6 450.4,586.8 449,589.4 452,590.8! 449,593.4 444.4,593.2 | 428,588.6! 404,600.2! 414,600.8 424,604.4 431.6,607! 433.6,601.4 430.6,597.6! 426,595 431,590.6! | 442,601.6! 439,607.6 443,609 446.6,607.4 | 392.6,620.6! 390.6,614 395.4,608 403,605.4 410,607.4 412.6,612.6! 406.6,612 401.6,616.4 395.6,616.6 | 419.6,615! 417.4,621 413,626 407.6,628.4! 417.4,628 427.4,623.6! 423,619.6
        | 462,614.8! 452,618.8 445,626 440.6,635.6! 446,628.4 452.6,621.6 | 464.6,617! 456.6,621 449.8,628.6 447.4,636! 450.6,635.4 454.6,629.4 458.4,623 | 431,632! 425.6,637.6 419,643.4! 424,645.6 429.4,643.4 432.6,638.6 434,636! | 446.6,640! 443.6,646 440.6,651 443.6,657! 447,652 449,646 448.6,640.6!
        | 476.4,619.4! 470.4,622.6 466,628.6! 470,631.4 476.6,631.6! | 483.4,618.4! 493.4,627.4! 497,622.6 502.6,620.4! 494,617.6 | 463.6,633.6! 468.6,640 469.2,645 463.4,649.6! 460.6,642 | 463.6,654.4! 472,654.6! 474.6,660 474,665.6! 468,662 | 485.6,660! 480,665 479,668! 487.6,669 494.6,667.6! 490.6,663.6 | 497,655! 507.6,657.4! 503.6,662 499,666! 497.4,660 | 501.6,630.6! 508,632 512,639! 506.6,637.4 | 504.4,643.4! 511.6,642.4! 508.6,652! 505.4,647
        | 516,629.6! 520,637 521.6,646 521,650.6! 525.4,653.4 524,657.4! 528.4,657.6! 526.6,648 522.6,638 | 527,661! 521,660.4 517,666 512,671 506,672.6! 507.6,679 504,684.6! 514,690 529,697.6! 526,690 522.6,684.6! 517,684.2 513,681.4 512.4,677.4! 518,676 520.6,669.6 522.6,664.4 | 510.6,612.4! 518,611.6! 516.4,617! | 523,620! 530.6,620.6! 531,636.6! 526.6,627 | 446,658.6! 454,663 458.6,664.6! 456.6,657.6! 451,660 | 489,679.2! 498.6,678.6 499.6,683.6!'''),
        Polygon([(hart[0]+r*math.sin(i*math.pi/8), hart[1]-r*math.cos(i*math.pi/8)) for i in range(16) for r in (6.8 if i % 2 == 0 else 3.2,)])]
    lat = VEEG([(352, 612), (536, 706), (526, 706), (345, 614.6)]); D = [d.difference(lat.buffer(.6)) for d in boven]+onder
    romp = VEEG([(136.4, 715), (541.4, 512.8), (541.4, 715)])
    for s in (0, 1): f = (lambda d: spiegel_151(d, m)) if s else (lambda d: d); zaag_152(g, f(romp), [f(d) for d in D], -6, 0)
    a = [(541.4, 512.8), (136.4, 715), (541.4, 715)]; b = [(541.4, 522.4), (170, 707.6), (541.4, 707.6)]
    for f in (lambda p: p, lambda p: (2*m-p[0], p[1])):
        for i, j in ((0, 1), (1, 2)): v = VEEG([f(a[i]), f(a[j]), f(b[j]), f(b[i])]); stuk_151(g, v, .02, 3)
    # de middenstijl: gegroefd, met een kop en een voet
    hout_150(g, VEEG([(m, 507), (m+9, 511.6), (m+9, 536), (m-9, 536), (m-9, 511.6)]), -9, 8); hout_150(g, box(m-11.6, 699.4, m+11.6, 715), -9, 9)
    g.draai(m, 699.4, 6.4, [(0, 3), (3, 3), (4, 1.6), (6.6, 2.6), (9, 2.2), (10, .2), (12, 0), (146, 0), (148, .4), (149, 2), (151.6, 2.4), (153, 1.4), (156, 1.4), (158, 2.8), (163.4, 2.8)], 0, mat=HOUT)


def fig_3(g):
    c = (548.1, 912.4); X, Y = c; ring_ = lambda P: ring_152(c, P)
    mid = Polygon(ring_([(0, -142.4), (-284.6, -18.6)])).buffer(0); binnen = Polygon(ring_([(0, -137.4), (-279.6, -15.4)])).buffer(0)
    kw = trek_152(B_152, 'raam', 'zwart', (255, 760, 552, 916), dun=.62, klein=1., scheef=(0, 0), sluit=0, glad_=.8, vorm=[(262, 916), (262, 893), (548.1, 772), (548.1, 916)]); K = (349.2, 912.4); kw = [d for d in kw if d.centroid.distance(Point(c)) > 91 and d.centroid.distance(Point(K)) > 32.4 and d.centroid.distance(Point(272, Y)) > 7]+[Point(275, Y).buffer(3, 9), box(268, Y-12, 270.6, Y+12)]; gaten = dubbel_152(kw, X, Y)
    R = om_152(rond_152(B_152, 'wiel3', 'zwart', (548.2, 912.7), 93, 8), c, 1, 0); S_ = [d for d in rond_152(B_152, 'wieltje3', 'zwart', (349.24, 912.4), 29.6, 12)]; gaten += [d for d in R if d.centroid.distance(Point(c)) < 86]; gaten += [affine_transform(d, [1, 0, 0, 1, X+s*198.9, Y]) for d in S_ for s in (-1, 1)]; zaag_152(g, mid, gaten, -7, -1)
    # het latwerk ligt op de vulling, half in elkaar gewerkt; op elk kruispunt een spijker
    b = 5.; schuin = [((-207, -65), (4, 146)), ((-207, 65), (4, -146)), ((207, -65), (-4, 146)), ((207, 65), (-4, -146)), ((-284, 29), (-190, -65)), ((-284, -29), (-190, 65)), ((284, 29), (190, -65)), ((284, -29), (190, 65))]
    for i, (p, q) in enumerate(schuin): lath_151(g, (X+p[0], Y+p[1]), (X+q[0], Y+q[1]), b, -.98, 1.5+i % 2*1.4, .8, binnen)
    for s in (-1, 1): stuk_151(g, box(X+s*98.6-b/2, Y-130, X+s*98.6+b/2, Y+130).intersection(binnen), -.98, 1.2); stuk_151(g, box(X-130, Y+s*99.4-b/2, X+130, Y+s*99.4+b/2).intersection(binnen), -.98, 1.1)
    kn = {(s*x, t*y) for s in (-1, 1) for t in (-1, 1) for x, y in ((98.6, 43.4), (42.6, 99.4), (142, 0), (255, 0))}; [nagel_150(g, X+x, Y+y, 1.9, 2.8) for x, y in kn]
    raam_152(g, ring_([(0, -147.4), (-289, -21.6)]), ring_([(0, -137.4), (-279.6, -15.4)]), -8, 5, 4.6, 2.4)


def fig_4(g):
    D = gaten_152('''867.4,522.8! 873.8,522.8! 873.8,529.4! 867.4,529.4! | 888.6,520.6! 897.6,520.6! 890.4,526.6 884.6,529! 888.4,525.4 | 914,520.6! 905,526 901,534! 907.6,530.4 912,528.6! 913.4,524 | 922.6,520.6! 935.4,520.6! 933,528.6! 926.8,528.4! | 941.6,543.4! 940.8,534 943.6,528 947,526.4 949.2,529.4 948.6,532.4! 952.4,533! 946,539.4
        | 958.6,520.6! 965,520.6! 959.8,525.6! | 902.8,543 905,549 911,553 917,553.6! 915,550 914,546.4! 908.6,544.4 905.4,541.6 | 928.4,541.6! 926,550.4! 929.4,547.6 930,544 | 883.6,537.8! 890.8,537.4! 890.8,542.6 892.8,548.4! 886,548! 882,540! | 914,564.6! 922.6,561.8! 916.8,572.4! 911.4,567!'''); s = lambda d: affine_transform(d, [0, 1, 1, 0, 860-515.6, 515.6-860]); half = VEEG([(860, 515.6), (1000, 515.6), (1000, 655.6)]); h = [e for d in D for e in delen(d.intersection(half)) if e.area > .8]; D = [d for d in delen(unary_union([*h, *(s(e) for e in h)]).buffer(.04).buffer(-.04))]
    zaag_152(g, VEEG([(860, 515.6), (980, 515.6), (860, 635.6)]), D)


def fig_5(g):
    D = trek_152(B_152, 'hoek5', 'wit', (122, 512, 268, 656), open_=.8, klein=1.5, vorm=[(131.6, 521.6), (256, 521.6), (131.6, 646)], wel=[(224.9, 528.9), (142.2, 605.8), (177, 538.4), (142.2, 563.7), (178.5, 570.5), (136.9, 528.9), (163.8, 557.1)], snij=[[(172.2, 595.3), (156.4, 608.5), (153.2, 612.2), (134.3, 630.1)]]); zaag_152(g, VEEG([(124, 515.4), (264, 515.4), (124, 655.4)]), D)


def fig_6(g):
    D = [Point(234.6, 1102.4).buffer(2.7, 7), *gaten_152('''128.6,1032! 147,1037.4! 137,1043 128.8,1052! | 208,1053.6! 226,1060! 219,1064 214.6,1068.6! 212,1061 | 235.4,1066.6! 229,1070.4 224.4,1075! 233,1074.4! | 253,1065.4! 256,1070 262,1071.8 268,1072.4! 264,1067.6 258.6,1065.6 | 236.4,1081.6! 240.6,1081.6 244,1086 245,1093! 240.6,1088.6 | 272.6,1077! 277,1081 279,1088 279.6,1092! 276,1089.6 274.6,1083
        | 285.6,1073.6! 294.6,1076.6! 290,1084! 288.4,1078.6 | 217,1089.6! 221.6,1095! 214.6,1098.6! | 257.4,1105 259.6,1109.2 264,1110.8 270.4,1108.8 276,1104.4! 269,1106.4 264.4,1106.4! 265,1103.6 262,1101.4 258.8,1102.2 | 211,1106! 199.6,1121.4! 221.6,1121.4! 219.6,1117 214.6,1112 | 236.4,1117.6 238,1113.6 242,1112.2 246,1114.2 248.6,1118.4 250.6,1121.6! 244,1121.6! 243.6,1118.8 240.6,1117.4 238,1119.6!
        | 285,1110.4! 272.6,1121! 293.6,1121! 288.6,1116 | 128.8,1113! 128.6,1121.4! 139.6,1121.4! | 292,1095.6! 294.4,1101 297.6,1107.4! 299.4,1105 298.2,1099.4 296,1097! | 303,1083 306,1080.8 310,1081.2 315.4,1083! 309.6,1085.4 305,1085.4 | 324,1090 326,1086.6 330,1085.4 334.6,1087.8 337.8,1092.8! 332.6,1089.8 330.6,1091.6 328.6,1093.6 325.4,1092.8 | 311,1097.6 313.6,1095.4 316,1095 314.6,1098.2 312.4,1099.4
        | 345.8,1090.8! 357.6,1094.4! 349,1099.4! 347.6,1095 | 339.8,1101! 339,1106 334.6,1111 329,1113.4! 330.6,1109.4 334.6,1105 | 314.4,1109! 310,1112 303.4,1113.6! 309,1116.4 317.6,1117.4! 314.6,1113.6 | 334,1122.6! 345,1117.6 353,1110 361,1106.4 368.6,1107 373.4,1111 373.4,1115! 370.4,1113.6 370.8,1110.8 366.6,1109.2 361.6,1111.8 360,1117 361.8,1122.6! | 384.6,1101.6! 389,1106 394.4,1107 397.8,1104.4! 391,1103.4
        | 407,1107.8! 414,1109.4 419.6,1113 420,1118 416.6,1122.4! 399.6,1122.4! 400.6,1118.6! 406.6,1117 409.4,1112.4 | 434.6,1120.6 436.4,1118 440.6,1117.2 447,1117.8 462,1122.4! 437,1122.4!''')]
    c = (166.5, 1081.6); D += [unary_union([Point(c[0]+a, c[1]+b).buffer(4.9, 9) for a, b in ((0, 7), (0, -7), (7, 0), (-7, 0))]+[Point(c).buffer(5)])]
    for k in range(8): a = math.radians(45*k); D.append(Point(c[0]+24*math.cos(a), c[1]+24*math.sin(a)).buffer(2.9, 7)); D.append(affine_transform(rotate(VEEG([(-3.6, -39.4), (0, -40.2), (3.6, -39.4), (0, -32.6)]), 45*k+22.5, (0, 0)), [1, 0, 0, 1, *c]))
    zaag_152(g, VEEG([(117.4, 1017), (470, 1119.4), (478.6, 1128.4), (117.4, 1128.4)]), D)
    for p in ([(117.4, 1037), (114.2, 1037), (114.2, 1107.6), (117.4, 1107.6)], [(137, 1128.4), (137, 1131.6), (451, 1131.6), (451, 1128.4)], [(136, 1022.4), (137, 1019.2), (440, 1107.2), (439, 1110.4)]): stuk_151(g, VEEG(p), -3.6, -.6)


def fig_7(g):
    buiten = [(678, 1065), (979.4, 1065), (979.4, 1222), (678, 1142.6)]; b2 = [(687.6, 1074.6), (970.4, 1074.6), (970.4, 1210), (687.6, 1135.4)]; C = [(724.6, 1110.6, 31.2), (806.9, 1121.2, 42.6), (908.8, 1134.2, 53.4)]
    D = []; cel = []
    for i, (x, y, r) in enumerate(C):
        q = (round(x-r-1.6, 1), round(y-r-1.6, 1), round(x+r+1.6, 1), round(y+r+1.6, 1)); cirkel = [tuple(round(v, 1) for v in p) for p in list(Point(x, y).buffer(r-.4, 12).exterior.coords)[:-1]]; D += trek_152(B_152, f'kruis7{i}', 'wit', q, open_=.8, scheef=(0, 0), vorm=cirkel, wel=[(round(x+a*r, 1), round(y+b*r, 1)) for a, b in ((.6, 0), (-.6, 0), (0, .6), (0, -.6))]); cel += trek_152(B_152, f'blad7{i}', 'wit', q, open_=.24, dik=.06, klein=.35, glad_=.3, scheef=(0, 0), vorm=cirkel)
    ring = unary_union([Point(x, y).buffer(r+3.6) for x, y, r in C])
    H = trek_152(B_152, 'zwikken7', 'zwart', (676, 1062, 982, 1226), dun=.42, sluit=0, klein=1.2, scheef=(0, 0), vorm=b2); D += [d.difference(ring) for d in H]; zaag_152(g, VEEG([(683, 1070), (974.6, 1070), (974.6, 1216), (683, 1139)]), D, -5, 1); open__ = unary_union(D).buffer(.2)
    # de bladeren in de cirkels: de nerven van de tekening zijn groeven tussen de verhoogde blaadjes
    for d in cel:
        for e in delen(d.difference(open__).buffer(-.05)): hout_150(g, e, .98, 1.9, klein=.3)
    for x, y, r in C:
        hout_150(g, Point(x, y).buffer(r+3.4, 28).difference(Point(x, y).buffer(r+.4, 28)).intersection(VEEG(b2)), .98, 2.2)
    raam_152(g, buiten, b2, -7, 5, 4, 2.6)


def fig_8(g):
    c = (413, 1299.6); X, Y = c; ring_ = lambda P: ring_152(c, P); k = (X-184.6, Y)
    kw = trek_152(B_152, 'zwikken8', 'zwart', (115, 1150, 416, 1302), dun=.4, sluit=0, klein=1.5, scheef=(0, 0), vorm=[(133.4, 1302), (133.4, 1284.6), (412.6, 1163.6), (416, 1163.6), (416, 1302)], weg=(*c, 118)); kw = [d.difference(Point(k).buffer(48.2)) for d in kw]; D = dubbel_152([e for d in kw for e in delen(d)], X, Y)
    D += om_152(rond_152(B_152, 'wiel8', 'zwart', (412.95, 1299.65), 116, 8), c, 1, 0)+[affine_transform(d, [1, 0, 0, 1, X+s*184.6, Y]) for d in rond_152(B_152, 'wieltje8', 'zwart', (228.5, 1299.3), 47.4, 8) for s in (-1, 1)]; u = [(0, -148.6), (-291.6, -21.2)]; zaag_152(g, Polygon(ring_([(0, -142), (-285, -17.4)])).buffer(0), D, -6, 0)
    for p, r in ((c, 118.6), (k, 48.8), ((X+184.6, Y), 48.8)): hout_150(g, Point(p).buffer(r+.8, 40).difference(Point(p).buffer(r-1.6, 40)).intersection(Polygon(ring_([(0, -136), (-279.6, -14.8)])).buffer(0)), -.02, 1.4)
    raam_152(g, ring_(u), ring_([(0, -136), (-279.6, -14.8)]), -8, 5, 6.4, 2.6); h = math.dist(*u); n = (-127.4/h, -291.6/h); l = (-291.6/h, 127.4/h)
    for s in (-1, 1):
        for t in (-1, 1): stuk_151(g, VEEG([(X+s*(u[0][0]+l[0]*a+n[0]*b), Y+t*(u[0][1]+l[1]*a+n[1]*b)) for a, b in ((16, 0), (h-14, 0), (h-14, 2.8), (16, 2.8))]), -4, -.6)


def fig_9(g):
    a, b = [(857.6, 1233), (1030.6, 1422.4), (775, 1422.4)], [(859.2, 1243), (1017.6, 1416.4), (783.4, 1416.4)]; c = (877, 1355.4); D = trek_152(B_152, 'zwikken9', 'zwart', (770, 1228, 1035, 1430), dun=.35, sluit=0, klein=1.2, scheef=(0, 0), vorm=b, weg=(*c, 57.4)); zaag_152(g, VEEG([(858.4, 1238), (1024, 1419.4), (779.4, 1419.4)]), D+om_152(rond_152(B_152, 'wiel9', 'zwart', c, 50, 8), c, 1, 0)+[Point(c[0]+53.2*math.sin(math.pi*i/8), c[1]-53.2*math.cos(math.pi*i/8)).buffer(2.9, 7) for i in range(16)]+[d for i in range(16) for d in [LineString([(c[0]+53.2*math.sin(math.pi*i/8+t), c[1]-53.2*math.cos(math.pi*i/8+t)) for t in (.13, .2, .27)]).buffer(.8, 3)]], -6, 0)
    hout_150(g, Point(c).buffer(58.4, 32).difference(Point(c).buffer(56.8, 32)).intersection(VEEG(b)), -.02, 1.2); raam_152(g, a, b, -8, 5, 3.4, 2.4)


def fig_10(g):
    m = 153.8; D = dubbel_152(trek_152(B_152, 'paneel10', 'lijn', (82, 115, 226, 330), klein=.8, dik=.4, vorm=[(103, 136.4), (205.6, 136.4), (205.6, 306.4), (103, 306.4)]), m); w = lambda d: (84.4+d, 117.4+d, 223.2-d, 324.8-d); zaag_152(g, w(8), D, -6, -1)
    rand_(g, w(0), [(0, 0), (0, 3), (1, 4), (2.6, 4), (3.6, 3), (3.6, 2), (9.6, 2), (10, 3.4), (12.4, 3.4), (13.2, 1), (13.2, -1)], 2, 1, HOUT, 10)


def fig_11(g):
    m = 552.9; P = trek_152(B_152, 'gevel11', 'wit', (200, 195, 556, 432), open_=.8, klein=2, vorm=[(200, 430), (553, 196), (556, 196), (556, 430)], wel=[(263.7, 406.7), (333.5, 345.2), (397.2, 305), (448.8, 280), (534.6, 213.2), (438.5, 326.7), (456.4, 383.1), (434.9, 422.6), (334.3, 426.1), (358.3, 423.4), (482.2, 417.3), (284.7, 390.7), (298.6, 417.7), (325.2, 405.1), (345.7, 413.5), (405.6, 305)], snij=[[(257.4, 397.6), (259.5, 399.8)]]); c, k = (m, 324.6), (392.3, 372)
    # de grote roos: acht gelijke stralen; per straal aan weerskanten een bladgat met een lange staart en een klein blad, op de as een vierpuntje, tussen twee stralen een zwikje aan de rand
    straal = lambda P, h, z: Polygon([(c[0]+v*math.sin(h)+z*w*math.cos(h), c[1]-v*math.cos(h)+z*w*math.sin(h)) for v, w in P]).buffer(0)
    blad_ = vloei([(90.6, 2.4), (89, 7.8), (84.4, 11.8), (79.8, 12.6), (79.6, 9), (76.6, 5.8), (72.4, 5.4), (68, 6.6), (62.6, 9.4), (56, 10.8)], 4)+vloei([(56, 9.4), (62.4, 6.4), (70, 3.6), (80, 2.4)], 4); klein_ = vloei([(50.4, 5.2), (50.4, 9.2), (48.2, 12.8), (44, 13.6), (39.2, 12.8)], 4)+vloei([(39.2, 12.4), (42, 8.4), (45.4, 6.8)], 3)
    punt4 = [(35.4, .8), (30.8, 1.6), (28.8, 5.2), (28, 1.6), (24.2, -.8), (28, -1.6), (29.2, -5.2), (30.8, -1.6)]; zwik = [(92, 6.2), *vloei([(91, 4.6), (87, 1.6), (79.6, .3)], 3), *vloei([(79.6, -.3), (87, -1.6), (91, -4.6)], 3), (92, -6.2)]; A8 = [math.pi*i/4 for i in range(8)]; h8 = math.pi/8
    T = [straal(P, h+h8, z) for h in A8 for P in (blad_, klein_) for z in (1, -1)]+[straal(punt4, h+h8, 1) for h in A8]+[straal(zwik, h, 1) for h in A8]
    putjes = [Point(c[0]+v*math.sin(h)+w*math.cos(h), c[1]-v*math.cos(h)+w*math.sin(h)).buffer(1.5, 4) for h in A8 for v, w in ((81.8, 10.7), (81.8, -10.7), (70.7, 8.8), (70.7, -8.8), (59.8, 0))]
    lijn11 = lambda P, d=.75: LineString(vloei(P, 6)).buffer(d, 4)
    krul = [lijn11(P) for P in ([(300, 385), (301, 377), (307, 373), (314, 375), (316, 381), (311, 384), (308, 380)], [(409, 299), (412, 291.6), (419, 288.6), (425, 293), (424, 301), (418, 304)], [(429, 301), (433, 294.6), (440, 296), (439, 303), (433, 306)])]
    W = rond_152(B_152, 'rad11', 'wit', (392.3, 372.05), 50, 4); V = pak_152(W, (-12, -39), (0, -15)); D = T
    D += [e for s in (0, 1) for d in [*P, *om_152(V[:1], k, 4), *delen(unary_union(om_152(V[1:], k, 4))), *(Point(k[0]+a*26.2, k[1]+b*26.6).buffer(4.5, 9) for a in (-1, 1) for b in (-1, 1))] for e in [spiegel_151(d, m) if s else d]]+[Point(m, 208.4).buffer(4.4, 9), Point(c).buffer(7.4, 10)]
    v = VEEG([(m, 178.6), (2*m-145, 444.6), (145, 444.6)]); ster = [Polygon([(c[0]+(15 if i % 2 == 0 else 8.6)*math.sin(math.pi*i/8), c[1]-(15 if i % 2 == 0 else 8.6)*math.cos(math.pi*i/8)) for i in range(16)]).difference(Point(c).buffer(7.4, 10))]; u = heel_152(v.difference(unary_union(D))).simplify(.04); hout_150(g, u, -7, -1.6); sier = unary_union([*putjes, *krul, *(spiegel_151(d, m) for d in krul), Point(m, 208.4).buffer(12, 12).difference(Point(m, 208.4).buffer(10.6, 12)), *(Point(x+a*26.2, k[1]+b*26.6).buffer(8.2, 10).difference(Point(x+a*26.2, k[1]+b*26.6).buffer(6.9, 10)) for a in (-1, 1) for b in (-1, 1) for x in (k[0], 2*m-k[0]))]); hout_150(g, u.difference(ster[0]).difference(sier), -1.6, 0)
    b = [(m, 192.4), (2*m-186, 431.6), (186, 431.6)]; raam_152(g, [(m, 178.6), (2*m-145, 444.6), (145, 444.6)], b, .02, 3)
    for p, r in ((c, 97), (k, 51.4), ((2*m-k[0], k[1]), 51.4)): hout_150(g, Point(p).buffer(r+2.4, 40).difference(Point(p).buffer(r-1, 40)).intersection(VEEG(b)), .02, 1.6)


def fig_12(g):
    c = (918.4, 223.2); K = dict(klein=.8, dik=.4); D = trek_152(B_152, 'kwadraat', 'lijn', (812, 115, 1028, 332), vorm=[(826, 128), (1013, 128), (1013, 318), (826, 318)], weg=(*c, 35.5), **K); D = dubbel_152(D, *c)+dubbel_152(trek_152(B_152, 'hart12', 'lijn', (880, 185, 956, 262), vorm=[tuple(round(v, 1) for v in p) for p in list(Point(c).buffer(30.6, 12).exterior.coords)[:-1]], **K), *c); zaag_152(g, (815.4, 119.6, 1021.4, 326.8), D)
    hout_150(g, Point(c).buffer(33, 36).difference(Point(c).buffer(30.4, 36)), 1.98, 3.4)


def fig_13(g):
    boog, mid, bi = (vloei(q, 6) for q in ([(81, 750.9), (100, 749.6), (121, 749.2), (142, 750), (164, 751.8), (190, 755), (218, 760), (245, 766.8), (271, 775), (295, 784), (318, 794), (350, 811), (383.6, 833.2)], [(81, 759), (100, 757.8), (121, 757.4), (150, 759), (178, 762), (214, 769.2), (249.6, 779.2), (282, 790), (314, 803), (345, 819), (375, 836.8)], [(81, 762.6), (100, 761.6), (121, 761.3), (150, 763), (178, 766.4), (211, 773), (242.4, 781.8), (275, 792.4), (306.8, 805), (335, 818), (362.4, 833.2)]))
    D = trek_152(B_152, 'boogveld', 'lijn', (78, 742, 396, 850), klein=1., vorm=[(82, 767), (121, 766), (178, 770.6), (242, 786), (306, 809), (344, 827), (82, 827)]); D = [d for d in D if d.centroid.x > 92]+[VEEG([(80, 771), (97.6, 771), (93.4, 775.6), (89.6, 781.6), (86.8, 790.8), (80, 793)]), VEEG([(80, 824), (101.8, 824), (93.6, 815), (88.8, 806.6), (86.4, 799), (80, 797)])]
    zaag_152(g, VEEG([*bi, (81, 833.2)]).buffer(2).intersection(box(81, 700, 400, 900)), D, -5, 0); vol = Polygon([*boog, (378, 844.6), (81, 844.6)]).buffer(0); m_ = Polygon([*mid, (81, 836.8)]).buffer(0); i_ = Polygon([*bi, (81, 833.2)]).buffer(0)
    for a, h in ((vol.difference(m_), 5), (m_.difference(i_), 3)):
        for d in (a.intersection(box(0, 0, 999, 833.2)), a.intersection(box(0, 833.24, 999, 999))): hout_150(g, d, -7, h)


def fig_14(g):
    a, b = [(750.6, 762.6), (980, 762.6), (980, 900.4)], [(764.4, 766.6), (975.8, 766.6), (975.8, 893)]; D = trek_152(B_152, 'driehoek14', 'lijn', (748, 758, 984, 904), klein=1.2, vorm=[(784, 771), (970.6, 771), (970.6, 882)]); zaag_152(g, VEEG([(757, 764.4), (978, 764.4), (978, 897)]), D, -5, 0); raam_152(g, a, b, -6, 3, 2.4, 1.6)


@blad(B_152, 'Vullingen', (-26, 12), 1556)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9, fig_10, fig_11, fig_12, fig_13, fig_14): f(g)
