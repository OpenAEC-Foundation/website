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
    onder = dubbel_152(trek_152(B_152, 'palmet', 'wit', (185, 615, 365, 704), open_=.8, klein=2, vorm=[(180, 703), (365, 612), (365, 703)], wel=[(323.5, 648.8), (308.5, 648.5), (298.1, 652.5), (285.8, 659.6), (280.2, 664.2), (258.3, 672.7), (300.4, 674.1), (230.8, 686.9), (238.1, 687.3), (245.2, 689.6), (264.2, 686.4), (206.2, 698.3), (224.8, 696.8), (274.2, 697.2), (285.5, 698.5), (295.8, 698.8), (306.9, 695.6), (331, 692.7), (343, 701.5)], snij=[[(291, 658.1), (290.5, 661.2), (292.3, 665)], [(301.9, 681.9), (298.8, 684.2), (298.1, 691.2)]]), 350.9)
    boven = trek_152(B_152, 'ranken', 'wit', (380, 520, 545, 704), open_=.8, klein=2, vorm=[(372, 703), (372, 610), (536, 530), (536, 703)], wel=[(523.6, 540.9), (491.7, 558.8), (503.2, 576.3), (518.1, 563.7), (478.4, 586.5), (459.9, 573.7), (419.2, 597.8), (446, 588), (403.4, 612.1), (504.4, 595.3), (527.6, 594.2), (507.9, 605.7), (491.7, 621.2), (472.5, 625.7), (452, 629.1), (445.2, 625.6), (465.2, 641.5), (447.4, 646.8), (429, 640), (421.6, 622.7), (470.5, 659.4), (501, 661.1), (486.1, 664.5), (509.6, 647.6), (522.8, 645.8), (511.7, 675.2), (486.1, 649.6)], snij=[[(448.8, 638.9), (450.5, 643.2), (449.6, 647), (447.4, 653)], [(505.4, 672.2), (506.6, 677.7), (503.3, 684.6)], [(509.5, 576.3), (510, 581)], [(474.3, 589.2), (478.9, 592.6), (475.9, 595.5)]])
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
    D = trek_152(B_152, 'hoek4', 'wit', (858, 512, 982, 636), open_=.8, klein=1.5, vorm=[(866, 519.4), (974, 519.4), (866, 627.4)], wel=[(870.4, 525.2), (890.7, 524.7), (907, 527.8), (928.6, 525.2), (960.8, 522), (887.5, 541), (908.1, 547.3), (927.1, 546.3), (945.5, 534.7), (914.9, 565.8)]); s = lambda d: affine_transform(d, [0, 1, 1, 0, 860-515.6, 515.6-860]); half = VEEG([(860, 515.6), (1000, 515.6), (1000, 655.6)]); h = [e for d in D for e in delen(d.intersection(half)) if e.area > .8]; D = [d for d in delen(unary_union([*h, *(s(e) for e in h)]).buffer(.04).buffer(-.04))]
    zaag_152(g, VEEG([(860, 515.6), (980, 515.6), (860, 635.6)]), D)


def fig_5(g):
    D = trek_152(B_152, 'hoek5', 'wit', (122, 512, 268, 656), open_=.8, klein=1.5, vorm=[(131.6, 521.6), (256, 521.6), (131.6, 646)], wel=[(224.9, 528.9), (142.2, 605.8), (177, 538.4), (142.2, 563.7), (178.5, 570.5), (136.9, 528.9), (163.8, 557.1)], snij=[[(172.2, 595.3), (156.4, 608.5), (153.2, 612.2), (134.3, 630.1)]]); zaag_152(g, VEEG([(124, 515.4), (264, 515.4), (124, 655.4)]), D)


def fig_6(g):
    D = trek_152(B_152, 'wig', 'wit', (112, 1014, 482, 1136), open_=.8, klein=1.5, scheef=(0, 0), vorm=[(126, 1022), (470, 1121), (470, 1123.4), (126, 1123.4)], wel=[(133.6, 1040.7), (217.9, 1060.8), (211.4, 1113.4), (230.1, 1071.3), (217.2, 1094), (131.5, 1117.7), (259.7, 1069.2), (240.7, 1085.8), (276.3, 1083.2), (289.9, 1078.1), (261.1, 1106.2), (235.2, 1102.6), (242.4, 1117), (284.9, 1117), (307.9, 1083.2), (328.1, 1089.6), (351.9, 1094.7), (293.5, 1106.2), (333.2, 1109.8), (311.6, 1114.1), (355.5, 1114.9), (410.2, 1114.9), (447, 1120.3), (390.8, 1104.8)], snij=[[(264.7, 1110.8), (266.5, 1112)]])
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
    T = [affine_transform(d, [1, 0, 0, 1, -c[0], -c[1]]) for d in trek_152(B_152, 'roos11', 'wit', (550, 226, 652, 330), open_=1., scheef=(0, 0), wel=[(574.9, 247.2), (562, 279.5), (567.6, 268.5), (615.3, 260.8), (564.2, 297.9)])]; W = rond_152(B_152, 'rad11', 'wit', (392.3, 372.05), 50, 4); V = pak_152(W, (-12, -39), (0, -15)); D = [d for t in T for d in delen(unary_union(om_152([t], c, 8)))]
    D += [e for s in (0, 1) for d in [*P, *om_152(V[:1], k, 4), *delen(unary_union(om_152(V[1:], k, 4))), *(Point(k[0]+a*26.2, k[1]+b*26.6).buffer(4.5, 9) for a in (-1, 1) for b in (-1, 1))] for e in [spiegel_151(d, m) if s else d]]+[Point(m, 208.4).buffer(4.4, 9), Point(c).buffer(7.4, 10)]
    v = VEEG([(m, 178.6), (2*m-145, 444.6), (145, 444.6)]); ster = [Polygon([(c[0]+(15 if i % 2 == 0 else 8.6)*math.sin(math.pi*i/8), c[1]-(15 if i % 2 == 0 else 8.6)*math.cos(math.pi*i/8)) for i in range(16)]).difference(Point(c).buffer(7.4, 10))]; u = heel_152(v.difference(unary_union(D))).simplify(.04); hout_150(g, u, -7, -1.6); hout_150(g, u.difference(ster[0]), -1.6, 0)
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
