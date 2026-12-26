"""Gugel, plaat II.14: vakzolderingen van hout. Een eiken zoldering met geschilderde panelen onder ijzeren moerbinten (1), een zoldering met binten op consoles (2), een Franse zoldering met verdiepte veelhoeken (3) en de doorsnede van een lichtere bint (4).
De diepte van de vakken komt uit de doorsneden 1c, 2c, 3a en 4. Donkere binten, lichte panelen, geeloker regels en vergulde en bronsgroene bladeren noemt Gugel zelf; de overige kleuren zijn een eigen keuze."""
from i_67_stuczolderingen import *
from shapely.affinity import affine_transform

B_69 = '103L'


# ---- Lijsten uit de doorsneden: (afstand tot het hart van de bint, hoogte boven de onderkant) ----
def boogje(cx, cy, rx, ry, a0, a1, n=5): return [(cx+rx*math.cos(math.radians(a0+(a1-a0)*i/n)), cy+ry*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]


BINT_1 = [*boogje(63, 0, 24, 42, 180, 90), (63, 48), *boogje(74.6, 59, 11.4, 11, -90, 40, 7), (77.4, 70), *boogje(88, 75, 10.6, 9.4, 180, 90), (97, 84), (97, 82), (106.4, 82), (109, 85), (109, 150), (115.6, 150), *boogje(115.6, 154, 4, 4, -90, 60, 3), (119.6, 158.4), (121, 158.4), *boogje(137, 158.4, 16, 15.6, 180, 90), (139, 174), (139, 188)]
RAAM_1C = [(139, 188), (183, 188), *boogje(183, 200, 17, 11.4, -90, 0, 4), (202, 200), (202, 204)]
BINT_2 = [(14, 0), (16, 2), (20, 3), (20, 7.6), (25, 7.6), (25, 10), (25, 32), (29.6, 32.6), *boogje(40, 33, 9.4, 11, 180, 90, 4), (40, 49), (56, 49), (56, 54)]
BINT_4 = [(45, 0), *boogje(45, 9, 9, 9, -90, 40, 6), (45.4, 18), *boogje(54, 18, 8.6, 12, 180, 90, 4), (54, 39), (60, 39), *boogje(71, 39, 10.6, 11, 180, 90, 4), (71, 54)]
RAAM_4 = [(71, 54), (108, 54), *boogje(108, 62, 12, 6.4, -90, 0, 4), (121, 62), (121, 67)]
VAK_3 = [(0, 0), (0, 1), (2, 1.2), (4.8, 2), (5, 4.4), (9, 6.6), (9, 8.4), (11, 8.6), (11, 10.4), (19, 11), (20, 12), (20, 17.6), (22, 17.8), (22, 20), (26, 23), (29, 28.6), (32, 31.8), (32, 32)]


def van(P, k=1., tot=None):
    """De lijst van een doorsnede op schaal k, vanaf haar eerste punt gerekend; `tot` breekt hem af op die breedte."""
    a, b = P[0]; q = [(round((u-a)*k, 3), round((b-v)*k, 3)) for u, v in P]; return q if tot is None else [e for e in q if e[0] <= tot]


def ribbels(g, cel, U, k, K, mat, P=((13, 18.6), (22.6, 28.2), (32.2, 37)), half=39.):
    """De gegroefde randen onderlangs een bint: dunne staafjes naast de rand van het vak."""
    K = box(-9e3, -9e3, 9e3, 9e3) if K is None else K
    for a, b in P: c, d = (half-b)*k, (half-a)*k; g.vlak(cel.buffer(d, join_style=2).difference(cel.buffer(c, join_style=2)).intersection(K), U+max(.4, 2.4*k), 1, mat)


def regel(g, p, u, b, h, K=None, mat=GE):
    """Een smalle regel op het vlak u: een lijn van b breed."""
    q = p if hasattr(p, 'area') and p.area else LineString(p).buffer(b/2, cap_style=2, join_style=2); q = q if K is None else q.intersection(K); g.vlak(q, u+h, -u+.2 if u < 0 else .5, mat)


def raam(p, b): return p.buffer(b/2, join_style=2).difference(p.buffer(-b/2, join_style=2))


def vakrond(g, cel, U, k, K, eind, mat=NOTEN):
    """De bekleding van de bint langs een vak van zoldering 1; geeft de binnenrand en de hoogte van het raamhout, en bij `eind` ook die van het paneel."""
    p, u = zoom(g, cel, van(BINT_1, k), U, K, mat); ribbels(g, cel, U, k, K, mat); return zoom(g, p, van(RAAM_1C, k), u, K, AHORN) if eind else (p, u)


def prent(g, k, dx, dy, U, dun=0., dik=.5):
    """De spreukband met loof en kroon uit het hoekvak van 1b, op schaal k: bruine omtrekken, groene bladeren en okeren banden."""
    vak = [666, 157, 862, 354]; L = unary_union(lijnwerk(B_69, '1bp', vak, .36, .3, 0., .07, .5)); zet = lambda q: affine_transform(q, [k, 0, 0, k, dx, dy]); B = box(*vak)
    [glad(g, lambda: [plaatje(g, e, dik+.4, U+dik/2-.2, BR) for d in delen(zet(L.buffer(dun).intersection(B))) if d.area > .2 for e in stukken_(d)])]
    for v in delen(B.difference(L.buffer(.12))):
        if 5 < v.area < 1500 and v.distance(B.exterior) > .3: glad(g, lambda: [plaatje(g, e, dik+.2, U+dik/2-.3, GR if v.area < 190 else GE) for e in stukken_(zet(v))])


def rozetband(g, b, w, U, r=1.5):
    """Een rand van bloemvierkantjes met ringen ertussen, langs de rechthoek b (het hart van de rand)."""
    x0, y0, x1, y1 = b; X, Y = [x0, (x0+x1)/2, x1], [y0, (y0+y1)/2, y1]
    for x in X:
        for y in Y:
            if (x, y) == (X[1], Y[1]): continue
            g.vlak((x-w/2, y-w/2, x+w/2, y+w/2), U+.5, 1-U, RO); [bloemblad(g, x, y, w*.5, w*.36, 45+90*i, .6, U+.4, 1, GE) for i in range(4)]
    for a, c in ((X[0], X[1]), (X[1], X[2])):
        for f in (.345, .66): x = a+(c-a)*f; [g.vlak(Point(x, y).buffer(r).difference(Point(x, y).buffer(r*.45)), U+.5, 1-U, BL, klein=.2) for y in (y0, y1)]
    for a, c in ((Y[0], Y[1]), (Y[1], Y[2])):
        for f in (.345, .66): y = a+(c-a)*f; [g.vlak(Point(x, y).buffer(r).difference(Point(x, y).buffer(r*.45)), U+.5, 1-U, BL, klein=.2) for x in (x0, x1)]


# ---- 1d: de rozet op de kruising van de binten ----
BLAD_1D = '914.6,756 914.6,709.6 903,712 897,718.6 893,713.4 888.6,716 887,727 881,730 881.6,757 867,722 861,712 857,715.6 846,707.6 842,713 824.6,711.4 826,729 824,731 830.6,741 827,746 838,751.6 871,767 841,768 844,771.6 829,775 826,786 824.6,800 868,800 893,800 893,778 914.6,778'


def bladrozet(g, x, y, k, U, cel, K=None):
    """De rozet van 1d op schaal k: een vergulde ster met een touwrand, bronsgroene bladeren en een vergulde bloem; de holte in het midden is die van doorsnede 1c."""
    vak = [785, 670, 1046, 926]; X, Y = 914.6, 799.8; L = unary_union(lijnwerk(B_69, '1d', vak, .5, .8, 0., .07, .15)); buiten = box(*vak).buffer(-1); ring_ = unary_union([d for d in delen(buiten.difference(L.buffer(1.6))) if d.distance(buiten.exterior) < .3]); alles = Polygon(max(delen(buiten.difference(ring_.buffer(1.6))), key=lambda d: d.area).exterior)
    b = Polygon(pad(BLAD_1D)).buffer(.6); b = unary_union([scale(b, i, j, origin=(X, Y)) for i in (1, -1) for j in (1, -1)]).buffer(.4).intersection(alles); hart = schijf(X, Y, 21); punt_ = [Polygon([(X, Y), *[(X+190*math.sin(math.radians(h)), Y-190*math.cos(math.radians(h))) for h in (a+33, a+57)]]).difference(schijf(X, Y, 100)) for a in (0, 90, 180, 270)]; b = b.union(unary_union(punt_).intersection(alles)).union(box(X-24, Y-24, X+24, Y+24)).buffer(.3); w = lambda p: affine_transform(p, [k, 0, 0, k, x-X*k, y-Y*k])
    holte = [(0, 14), (18, 14), (20, 13), (40, 14), (60, 19), (78, 27), (90, 33), (98, 34), (104, 31), (108, 20), (112, 14), (128, 11)]; lijnen = [w(d) for d in delen(L) if d.area > .8]
    for soort, vorm_, mat in ((0, alles, KOPER), (1, b.difference(hart), GR), (2, hart, KOPER)):
        v = w(max(delen(vorm_), key=lambda d: d.area)) if soort != 1 else w(vorm_); e = v.bounds; q = Klei((e[0]-cel, e[1]-cel, e[2]+cel, e[3]+cel), cel); r = np.hypot(q.X-x, q.Y-y)/k; d = q.masker(v)/k; s = np.ones_like(d)*99; 
        for m in lijnen: s = np.where(q.masker(m) > 0, 0, s)
        s = np.maximum(0, nd.distance_transform_edt(s > 0)*cel/k-.5); bol_ = 8*np.sqrt(1-(1-np.clip(s/11, 0, 1))**2)*np.clip(d/3, .3, 1); h = kom(r, holte)*.9+{0: -4, 1: 0, 2: 0}[soort]+bol_
        if soort == 2: h = np.maximum(h, np.where(r < 21, 13+8*np.sqrt(np.clip(1-(r/21)**2, 0, 1))+bladen(r, np.arctan2(q.X-x, y-q.Y), 8, 7, 20, 3, .9, 0, .5), 0))
        q.h = np.where(d > 0, np.maximum(h, 1)*k, 0)
        if K is not None: q.beperk(K)
        q.klaar(g, U+.3*soort, mat, .3, None, 1, 7)


def fig_1d(g): bladrozet(g, 914.6, 799.8, 1, 0, .9)


# ---- 1a: het plan van de zoldering ----
def fig_1a(g):
    k = 1/12; U = 204*k; x, y = [74.3, 182.9, 189.3, 476.3, 482.7, 590.2], [104.3, 213.9, 220.3, 522.6, 529, 636.2]; schouw = box(262, 621.4, 405.6, 700); A = box(70.8, 101, 593.6, 639.6).difference(schouw)
    C = [[box(x[2*i], y[2*j], x[2*i+1], y[2*j+1]) for i in range(3)] for j in range(3)]; C[2][1] = C[2][1].difference(schouw.buffer(3.3, join_style=2)); g.vlak(A.difference(unary_union([c for r in C for c in r])), U, 6, NOTEN)
    for j in range(3):
        for i in range(3):
            hoek = i != 1 and j != 1; p, u = vakrond(g, C[j][i], U, k, None, hoek, NOTEN); b = p.bounds
            if hoek:
                g.vlak(p.buffer(.3, join_style=2), u, 6, AHORN); q = krimp(p, 5.2); regel(g, raam(q, 1), u, 1, .5)
                if i == j == 0: rozetband(g, (82.6, 115.2, 171.4, 203.6), 4.6, 16*k, 1.2); e = krimp(q, 1).bounds; s = (e[2]-e[0])/196; prent(g, s, e[0]-666*s, e[1]-157*s, u, .7, .4)
            elif i == j == 1: midden_1(g, p, u, 0)
            else: lang_1(g, p, 1.1, j == 1, i == 0 or j == 0)
    bladrozet(g, 186.1, 217.1, .13, U, .34)


def lang_1(g, p, u, staand, schilderen):
    """Een lang vak met delen, regels op de naden en twee ramen van dubbele regels."""
    g.vlak(p.buffer(.3, join_style=2), u, 6, AHORN); b = p.bounds; stap = 10.65; lengte = (b[3]-b[1]) if staand else (b[2]-b[0]); n = round(lengte/stap); K = krimp(p, .4)
    for i in range(1, n): t = (b[1] if staand else b[0])+lengte*i/n; regel(g, [(b[0], t), (b[2], t)] if staand else [(t, b[1]), (t, b[3])], u, .9, .5, K)
    for d in (9.4, 21.6): v = krimp(box(*b), d); v = v.intersection(box(0, 0, 999, 608.4 if d > 10 else 619.6)); regel(g, raam(v, 1.7), u, 1, .8, K)
    if schilderen:
        D = 44 if staand else 52; h = (b[0], b[1], b[2], b[1]+D) if staand else (b[0], b[1], b[0]+D, b[3]); h = tuple(round(v) for v in h); vak = box(*h).intersection(K); lat = unary_union([raam(krimp(p, d), 2.6) for d in (9.4, 21.6)]); naam = '1as' if staand else '1al'
        for t, (z, m) in enumerate(((box(*b).difference(krimp(p, 8.4)), BR), (krimp(p, 10.6).difference(krimp(p, 20.4)), BL), (krimp(p, 22.8), RO))): schilder(g, f'{naam}{t}', list(h), u, vak.intersection(z).difference(lat), m, B_69, klein=1, dik=.4)


def midden_1(g, p, u, v):
    """Het middenvak: vier velden met liggende delen, een kruis van smalle ribben en een getrapte plaat met de rozet."""
    x, y = 332.8, 372.8; b = krimp(p, 4).bounds; U = 5.2; g.vlak(p.buffer(.3, join_style=2), 1.3, 6, NOTEN); velden = [box(b[0]+4, b[1]+4, x-4, y-3.8), box(x+4, b[1]+4, b[2]-4, y-3.8), box(b[0]+4, y+3.8, x-4, b[3]-4), box(x+4, y+3.8, b[2]-4, b[3]-4)]
    g.vlak(box(*b).difference(unary_union(velden)), U, 0, NOTEN)
    for q in velden:
        r, w = zoom(g, q, 'k1.6-1.8 r.8 r.3-1.4', U, None, NOTEN); e = r.bounds; t = [e[1]]+[t for t in np.arange(253.8, 500, 9.55) if e[1]+3 < t < e[3]-3]+[e[3]]
        for c, d in zip(t, t[1:]): g.vlak((e[0]-.3, c+.2, e[2]+.3, d-.2), 2, -1.2, AHORN)
    schilder(g, '1am', [209, 239, 262, 292], 2, box(208, 238, 262, 292).difference(unary_union([box(0, c-1.3, 999, c+1.3) for c in np.arange(253.8, 300, 9.55)])), GR, B_69, klein=1, dik=.4)
    T = unary_union([box(x-w, y-h, x+w, y+h) for w, h in ((36, 16.8), (24.6, 26.6), (17.4, 36))]); g.vlak(T.difference(krimp(T, 2.4)), U+1.6, -U+.2, NOTEN); g.vlak(krimp(T, 2.4), U+.7, -U+.2, AHORN); g.vlak(box(x-22, y-22.6, x+22, y+22.6), U+1.8, -U, NOTEN); bladrozet(g, x, y, .2, U+1.8, .4)


# ---- 1b: de hoek van het plan, groter ----
def fig_1b(g):
    k = 1/4.5; U = 204*k; K = box(611, 99.6, 1044, 639.4); C = [box(618.7, 109, 909.3, 400.3), box(926.7, 109, 1400, 400.3), box(618.7, 417.7, 909.3, 1100), box(926.7, 417.7, 1400, 1100)]; g.vlak(K.difference(unary_union(C)), U, 6, NOTEN)
    # het hoekvak met de geschilderde voorstelling en een beschilderd raam
    p, u = vakrond(g, C[0], U, k, K, 1); r = krimp(C[0], 22.4); rozetband(g, (645, 135, 883, 375), 9.6, 16*k, 2.4); g.vlak(p.buffer(.3, join_style=2), 0, 6, AHORN)
    q = box(664, 155, 864, 356); regel(g, raam(q, 1.2), 0, 1, .7); prent(g, 1, 0, 0, 0)
    # de lange vakken: zigzag, ranken en bloemen tussen de regels
    for i, c in ((1, C[1]), (2, C[2])):
        p, u = vakrond(g, c, U, k, K, 0); b = p.intersection(K).bounds; h = u-1; V = p.buffer(.3, join_style=2).intersection(K); g.vlak(V, h, 6, AHORN); a = krimp(c, 29.6); d1, d2 = 25.6, 55; r1, r2 = raam(krimp(a, d1), 3), raam(krimp(a, d2), 3)
        n = [470.6+30.2*j for j in range(6)] if i == 2 else [980, 1010, 1040]; lat = unary_union([r1, r2, *[LineString([(b[0]+.4, t), (b[2]-.4, t)] if i == 2 else [(t, b[1]+.4), (t, b[3]-.4)]).buffer(1.3, cap_style=2) for t in n]]).intersection(krimp(p, .4)).intersection(K); glad(g, lambda: g.vlak(lat, h+1, -h+.4, GE)); vrij = V.difference(lat.buffer(.7, join_style=2)); doos = [round(v) for v in b]
        for j, (z, m) in enumerate(((a.difference(krimp(a, 16.4)), BR), (krimp(a, 26.6).difference(krimp(a, 53.6)), BL), (krimp(a, 56.6), RO))): schilder(g, f'1b{i}{j}', doos, h, vrij.intersection(z), m, B_69, klein=1.4)
    # het middenvak met een tweede raam en een geschilderde rand
    p, u = vakrond(g, C[3], U, k, K, 0); r, w = zoom(g, p, 'r8 r.3-1.4 k4-1.4 r8 r.3-1.4 k5.4-2 r.4-1.2', u, K, AHORN); e = r.intersection(K).bounds; t = [e[1], *[t for t in (501, 531.2, 561.4, 591.6, 621.8)], e[3]]
    for c, d in zip(t, t[1:]): g.vlak((e[0]-.3, c+(.3 if c != t[0] else -.3), e[2], d-(.3 if d != t[-1] else 0)), w, 6, AHORN)
    [regel(g, [(e[0], c), (e[2], c)], w, 3, .9, K.intersection(r)) for c in t[1:-1]]; schilder(g, '1bm', [round(v) for v in e], w, krimp(r, 1).intersection(K).difference(unary_union([box(0, c-2.4, 2e3, c+2.4) for c in t[1:-1]])), GR, B_69, klein=1.4)
    bladrozet(g, 918, 409, .322, U, .42)


# ---- Doorsneden: het snijvlak vooraan, en erachter de zoldering zelf ----
def kops(g, v, u=40, mat=KOPS, dik=3): g.vlak(v if hasattr(v, 'area') else Polygon(pad(v)) if isinstance(v, str) else v, u, dik-u, mat)


def omlaag(P, X, Y, s=1, k=1.): return [(X+s*a*k, Y-v*k) for a, v in P]


def fig_1c(g):
    X, Y, Z = 297, 885, 681; U = Y-Z
    for x0, x1, C, wand in ((75, 518, [(-900, 258), (336, 900)], 0), (534.4, 775, [(-900, 716)], 1)):
        K = box(x0, 0, x1, 212); cel = [box(a, -900, b, 172) for a, b in C]
        def plan(q):
            q.vlak(K.difference(unary_union(cel)), U, 84-U, NOTEN)
            for c in cel: p, u = zoom(q, c, van(BINT_1), U, K, NOTEN); p, u = zoom(q, p, van(RAAM_1C), u, K, AHORN); q.vlak(p.buffer(.4, join_style=2).intersection(K), u, 14, AHORN)
            if not wand: bladrozet(q, X, 0, 1.11, U, 2, K)
        opzij_(g, 0, 0, 0, Z, 37, plan)
    # de bint: de kern, twee klossen, de zijplanken, de latten en het raamhout; het ijzer met zijn bouten
    kern_ = [(234, 800.2), (360, 800.2), *omlaag(BINT_1[:6][::-1], X, Y), *omlaag(BINT_1[:6], X, Y, -1)]; kops(g, Polygon(kern_).buffer(0)); kops(g, box(234, 743.6, 291, 790)); kops(g, box(302, 743.6, 360, 790)); kops(g, box(234, 790.2, 360, 800), 40.4, STAAL); kops(g, box(291.2, 665, 301.8, 790), 40.4, STAAL)
    for s in (-1, 1):
        plank = [*BINT_1[6:BINT_1.index((109, 150))+1], (109, 188), (63.2, 188)]; kops(g, Polygon(omlaag(plank, X, Y, s)).buffer(0)); lat = [(109.2, 150), *[p for p in BINT_1 if p[1] >= 150 and p[0] > 109]]+[(109.2, 188)]; kops(g, Polygon(omlaag(lat, X, Y, s)).buffer(0)); hout = [(85, 188.2), *[(a, v+.2) for a, v in RAAM_1C[1:-1]], (202, 204), (180, 204), (180, 220), (85, 220)]; kops(g, Polygon(omlaag(hout, X, Y, s)).buffer(0)); kops(g, box(min(X+s*180.2, 75 if s < 0 else 518), 665, max(X+s*180.2, 75 if s < 0 else 518), 681))
        x = X+s*34; g.vlak((x-15.4, 741, x+15.4, 743.6), 34, -4, STAAL); g.vlak((x-8, 734, x+8, 741), 30, -8, STAAL); g.vlak((x-4, 733.4, x+4, 741), 31.4, -6, STAAL)
    P = pad('438.6,885.6 B446,892,438,903,428,900 S411,906 412,908 S410,921 395,921 S352,903 334,900 320,899.6 S319,909 312,909 S308,906 308,903 286,903 S282,909 281,909 S274,909 273,900 260,900 S222,908 203,921 S184,921 182,909 V180,902 172,901.6 B150,906,150,892,158,885.6'); kops(g, Polygon(P).buffer(0), 40, KOPER); g.draai(X, 917.6, 11.6, 'r1+0 r11.4+0 r.4-2 r2', 26, mat=STAAL); g.draai(X, 924, 5, 'r1-1 r6+1.4', 26, mat=STAAL); g.draai(X, 933, 1, [(0, 0), (1, 3), (3, 5), (6, 5.8), (9, 5), (11, 3), (12, 0)], 26, mat=STAAL)
    # het stuk langs de wand
    X = 755; kops(g, Polygon([(692.2, 800.2), *omlaag(BINT_1[:6][::-1], X, Y, -1), (775, 885), (775, 800.2)]).buffer(0)); kops(g, box(692.2, 697, 775, 800)); plank = [*BINT_1[6:BINT_1.index((109, 150))+1], (109, 188), (63.2, 188)]; kops(g, Polygon(omlaag(plank, X, Y, -1)).buffer(0)); lat = [(109.2, 150), *[p for p in BINT_1 if p[1] >= 150 and p[0] > 109], (109.2, 188)]; kops(g, Polygon(omlaag(lat, X, Y, -1)).buffer(0))
    kops(g, Polygon(omlaag([(85, 188.2), *[(a, v+.2) for a, v in RAAM_1C[1:-1]], (202, 204), (178, 204), (178, 220), (85, 220)], X, Y, -1)).buffer(0)); kops(g, box(534.4, 665, 576.8, 681)); g.vlak((758.6, 885.4, 775, 908), 40, 170, MORTEL)


# ---- 2: zoldering met binten op consoles ----
def staaf(g, P, x0, x1, mat):
    """Een lijst die liggend langs de wand loopt van x0 tot x1; P is de doorsnede als (uitsprong, hoogte op de plaat)."""
    p = Polygon(P).buffer(0); p = max(delen(p), key=lambda d: d.area); r = list(p.exterior.coords)[:-1]; r = r if p.exterior.is_ccw else r[::-1]; g.zet(mat, 5, [round(x1, 1), 0, round(x0, 1), 0], 0, [round(w, 1) for u, y in r[::-1] for w in (u, g.H-y)])


KROON_2 = [(87, 3), (82, 5), (77, 11), (72, 14), (67, 18), (67, 31), (34, 31), (34, 33), (29, 34), *boogje(29, 43, 8, 9, 270, 180, 4), (16, 43), (16, 57), *boogje(16, 68, 15, 11, 270, 180, 5), (1, 85), (0, 85)]      # (afstand tot de wand, diepte onder de binten)
CONSOLE_2 = [(87, 3), (85.6, 12), (81, 24), *boogje(48, 12, 32, 33, 20, 90, 6), (37, 47), (36, 52), (39, 55), *boogje(36, 88, 32, 33, 270, 180, 6), (5, 85), (11, 86), (11, 92), (5, 93), (5, 100)]


def fig_2b(g):
    k = 1/1.95; V = 54*k; K = box(464, 926, 868.6, 1211); cx, cy = 754.5, 1211; cel = [box(531.6, 994.6, 640, 1102.6), box(652, 994.6, 802.4, 1102.6), box(814, 994.6, 960, 1102.6), box(531.6, 1113.6, 640, 1400), box(652, 1113.6, 736, 1205).difference(schijf(cx, cy, 59.4)), box(747.6, 1113.6, 1100, 1400).union(schijf(cx, cy, 47.6))]
    W = box(469.6, 932.4, 1100, 1500); R = krimp(W, 87*k); g.vlak(R.intersection(K).difference(unary_union(cel)), V, 5, HOUT); F = [zoom(g, c, van(BINT_2, k), V, K, HOUT) for c in cel]; [g.vlak(p.buffer(.3, join_style=2).intersection(K), u, 5, AHORN) for p, u in F]
    for c in cel: g.vlak(bandje(c, 3.4, 5.5).intersection(K), V-7.6*k+.4, 2-V, ZW)
    for i, (m, vak) in enumerate(((BL, (553, 1017, 618, 1080)), (BL, (674, 1017, 782, 1080)), (BL, (836, 1017, 869, 1080)), (RO, (553, 1134, 618, 1211)), (BL, (674, 1134, 716, 1186)), (RO, (734, 1196, 776, 1211)))): schilder(g, f'2b{i}', list(vak), 0, krimp(F[i][0], 1).intersection(box(*vak)), m, B_69, klein=1)
    # de kroonlijst en de wand erboven, van onderen gezien
    L = [((87-a)*k, (d-3)*k) for a, d in KROON_2]; knip_rand(g, R, L, V, K, HOUT, 9, 0); T = V+(85-3)*k; g.vlak(K.difference(W), T+4, 14-T, WIT); g.vlak(W.difference(krimp(W, .5)).intersection(K), T, 5, HOUT)
    for x in np.arange(486.4, 868, 11.75): bol(g, x, 946, 2, 2.6, hoog=2.4, uit=V+36*k, mat=HOUT)
    for y in np.arange(947.6, 1210, 11.9): bol(g, 482.6, y, 2.6, 2, hoog=2.4, uit=V+36*k, mat=HOUT)
    for x in np.arange(484, 868, 13.3): schelp(g, x, 933.6, V+60*k, 0)
    for y in np.arange(944, 1210, 13.3): schelp(g, 470.8, y, V+60*k, 1)
    # de consoles
    for x in (526.4, 646.4, 807.8): console_2(g, x, 932.4, V)
    for y in (988.6, 1108.8): w = Bouw(); w.X = 9e3; console_2(Gevel(w, g.H), 0, 0, V); g.b.d.append({'g': w.d, 'm': [0, 0, -1, round(469.6+g.H, 2), 0, 1, 0, 0, 1, 0, 0, round(g.H-y, 2)]})


def schelp(g, x, y, u, staand):
    """Een half schelpje in de holle lijst langs de wand."""
    P = [(x+(5.6*math.sin(a) if not staand else 6.4*math.cos(a)), y+(6.4*math.cos(a) if not staand else 5.6*math.sin(a))) for a in np.linspace(-math.pi/2, math.pi/2, 9)]; g.vlak(P, u, 1, HOUT); Q = [(x+(p[0]-x)*.7, y+(p[1]-y)*.7) for p in P]; g.vlak(Q, u+.8, 1, HOUT)


def console_2(g, x, y, V):
    """Een console onder een bint, van onderen gezien: x is het hart, y de lijn van de wand."""
    k = 1/1.95; b = 10.8; P = [(V-3*k, 0)]+[(V+d*k, a*k) for a, d in CONSOLE_2[::-1]]; w = Bouw(); w.X = 9e3; q = Gevel(w, g.H); staaf(q, [(u, y+a) for u, a in P]+[(V-3*k, y+87*k)], x-b, x+b, HOUT); g.b.d += w.d
    top = lambda a: V+k*float(np.interp(a, [p[0] for p in CONSOLE_2[::-1]][5:], [p[1] for p in CONSOLE_2[::-1]][5:]))
    for i in (-1, 1):
        for a in (52, 73): g.knop(x+i*5, y+a*k, 4, 'r.4+.8 r.8 r.3-.5 r1', top(a)-.4, HOUT, 3)
    for i in (-1, 0, 1):
        for a in (42, 62.6, 82): (i == 0) == (a == 62.6) and g.knop(x+i*9, y+a*k, 1.2, 'k1+1', top(a)-.2, HOUT, 3)
    for i in range(5): g.vlak((x-8.7+4*i, y+1.4, x-7.3+4*i, y+18), V+60*k, 2, NOTEN)


def fig_2a(g):
    k = 1/7.4; U = 54*k; x, y = 961, 1080.4; L = van(BINT_2, k); W = box(889.4, 980.4, 1032.6, 1180.6); R = box(904, 995, 1018, 1165.6); h = lambda *b: [box(b[0], b[1], b[2], b[3]), box(b[0], 2*y-b[3], b[2], 2*y-b[1])]; r = 13.6; schijven = [schijf(x-.4, 1055, r), schijf(x-.4, 2*y-1055, r)]
    cel = [q for a, b in ((905.4, 935.4), (986.6, 1016.6)) for q in (*h(a, 996.4, b, 1025.8), *h(a, 1029.4, b, 1062.8), box(a, 1066.2, b, 1094.8))]+h(938, 996.4, 984, 1025.8)+[q.difference(unary_union([s.buffer(2) for s in schijven])) for a, b in ((938, 959), (962.2, 984)) for q in h(a, 1029.4, b, 1049.4)]+[box(938, 1052.6, 984, 2*y-1052.6).union(unary_union(schijven))]
    g.vlak(R.difference(unary_union(cel)), U, 4, HOUT)
    for i, c in enumerate(cel):
        p, u = zoom(g, c, L, U, None, HOUT); g.vlak(p.buffer(.3, join_style=2), u, 4, AHORN); m = p.representative_point() if i > 11 else p.centroid
        if i < 12: g.knop(m.x, m.y, 2.6, 'r.3+.6 k1+.8 r.4', u, RO, 2)
    for v in (1054.4, 2*y-1054.4): g.knop(x-.4, v, 2.8, 'r.3+.6 k1+.8 r.4', 0, RO, 2)
    straalveld(g, x-.4, y, 4.6, lambda r, a: np.where(r < 3+1.4*np.cos(4*a), 1.4, 0), 0, .3, GE); K = [((a-87)*-k, (d-3)*k) for a, d in KROON_2]; rand_(g, R, K, U, 0, HOUT, 5); g.vlak(W.difference(R.buffer(87*k-.3, join_style=2)), U+85*k, 4, WIT)
    t = U+30*k
    for a in (911, 937.4, 985.6, 1016.4): [g.vlak((a-2.6, b, a+2.6, c), t+3, -U, HOUT) for b, c in ((984, 994.6), (2*y-994.6, 2*y-984))]
    for b in (1000, 1027.6, 1064.4, 1096.4, 1133.4, 1160.8): [g.vlak((a, b-2.6, c, b+2.6), t+3, -U, HOUT) for a, c in ((893, 903.6), (1018.4, 1029))]


def fig_2c(g):
    """De snede langs de wand: links de wand en de kroonlijst doorgesneden, daarnaast de binten; erachter de overwand met consoles, eierlijsten en festoenen."""
    T, y0 = 128, 1300; x0, x1 = 473, 1032; ww = lambda P: [(a, y0+d) for a, d in P]; kr = [(0, y0+3), *ww(KROON_2), (0, 1390)]; staaf(g, kr, x0, x1, HOUT); g.vlak((x0, 1230.6, x1, 1500), 0, 6, AHORN)
    staaf(g, [(0, 1384), (6, 1384.6), (11, 1386), (11, 1391.6), (7, 1392.4), (5, 1395), (0, 1395)], x0, x1, HOUT); staaf(g, [(0, 1454), (9, 1455), (9, 1459), (6, 1461), (6, 1464.6), (5, 1476), (3, 1478), (2.4, 1485), (0, 1486.4)], x0, x1, HOUT); g.vlak((x0, 1486, x1, 1500), 1.2, 0, HOUT)
    # de vakken en de binten, tot aan het snijvlak
    P = lambda s, X: omlaag(BINT_2, X, 1297, s); B = [580, 804.6]; g.vlak((x0+88, 1231, x1, 1243), T-3, 0, AHORN); kops(g, box(463, 1231, x1, 1243), T, KOPS)
    for X in B:
        v = Polygon([*P(-1, X)[::-1], *P(1, X), (X+56, 1243.2), (X-56, 1243.2)]).buffer(0); v = v if X > 700 else v.intersection(box(X-20, 0, 2e3, 2e3)); g.vlak(v, T-3, -60, HOUT); kops(g, v, T)
    # de wand achter in de vakken loopt met dezelfde lijst rond
    staaf(g, [(0, 1243.2), (62, 1243.2), (62, 1248), (72, 1248), (72, 1253), (78, 1258), (82, 1265), (87, 1265), (87, 1290), (87, 1303.4), (0, 1303.4)], 601, x1, HOUT)
    [bol(g, x+d, 1288.4, 1.3, 1.3, hoog=1.2, uit=87, mat=HOUT) for x in range(631, 1030, 31) for d in (-3.4, 0, 3.4) if abs(x+d-804.6) > 24]
    # snijwerk: eieren in de bovenste, schelpen in de onderste lijst
    for i in range(24):
        x = 611+20.4*i
        if x < x1-6 and abs(x-804.6) > 26: bol(g, x, 1337.4, 6, 5.4, hoog=5, uit=24, mat=HOUT); ring_boog(g, x, 1335, 8.6, 26); bol(g, x+10.2, 1338, 1.6, 5, hoog=3, uit=24, mat=HOUT)
    for i in range(16):
        x = 612.6+26.2*i
        if x < x1-10 and abs(x-804.6) > 30: waaier_2(g, x, 1358.4, 10.6, 9.4); bol(g, x+13.1, 1363, 1.4, 5, hoog=2.4, uit=7.6, mat=HOUT)
    for x in (507, 533): bol(g, x+14, 1337.4, 6, 5.4, hoog=5, uit=24, mat=HOUT); waaier_2(g, x-13, 1358.4, 10.6, 9.4)
    for X in B: console_2c(g, X)
    # de linkerwand met zijn kroonlijst, doorgesneden, en ervoor het profiel van zijn console
    v = Polygon([(463, 1231), (560, 1231), *[(x0+a, y0+d) for a, d in KROON_2], (x0, 1384), (x0+11, 1386), (x0+11, 1391.6), (x0+5, 1395), (x0, 1395), (x0, 1454), (x0+9, 1455), (x0+9, 1459), (x0+6, 1461), (x0+5, 1476), (x0+2.4, 1485), (x0, 1486.4), (x0, 1503), (463, 1503)]).buffer(0); g.vlak(v, T-3, 8, HOUT); kops(g, v, T, BETON)
    c = Polygon([(x0, y0+3), *[(x0+a, y0+d) for a, d in CONSOLE_2], (x0+5, 1413), (x0, 1413)]).buffer(0); g.vlak(c, 60, -20, HOUT); g.knop(x0+5, 1401, 5, 'k3+3 r1', 50, HOUT, -40)
    # het fries: gobelin met festoenen aan strikken
    g.vlak((x0, 1395, x1, 1454), .8, 0, BL); S = [(511, 1412), (690.6, 1412), (869, 1412), (1048, 1412)]
    for (a, y), (b, _) in zip(S, S[1:]): festoen(g, a+8, b-8, y+4, 28, min(b, x1))
    for x, y in S[:3]: strik(g, x, y-1, 24, 11, 3.4, 3, RO); [g.lint(f'{x+s*2},{y+3} B{x+s*9},{y+12},{x+s*1},{y+20},{x+s*7},{y+28} S{x+s*5},{y+33} {x+s*13},{y+38}', 3.4, 2.4, 1.6, RO, 1) for s in (-1, 1)]


def ring_boog(g, x, y, r, u):
    """De schaal om een ei."""
    k = [(x+r*math.sin(a), y+r*math.cos(a)) for a in np.linspace(-1.5, 1.5, 11)]; g.vlak(LineString(k).buffer(1, cap_style=2), u, -14, HOUT)


def waaier_2(g, x, y, r, u):
    """Een half schelpje met stralen in de holle lijst."""
    u += 4;     k = [(x+r*math.sin(a), y+r*math.cos(a)) for a in np.linspace(-1.54, 1.54, 13)]; g.vlak(k, u, 0, HOUT); g.vlak(LineString(k).buffer(1, cap_style=2), u+1.8, 0, HOUT)
    for a in np.linspace(-1.2, 1.2, 5): g.vlak(LineString([(x+3*math.sin(a), y+3*math.cos(a)), (x+(r-1)*math.sin(a), y+(r-1)*math.cos(a))]).buffer(.6, cap_style=2), u+1.2, 0, HOUT)
    g.vlak([(x+3*math.sin(a), y+3*math.cos(a)) for a in np.linspace(-1.54, 1.54, 7)], u+1.8, 0, HOUT)


def console_2c(g, X):
    """Een console van voren: twee rijen spiegels, een band, groeven en een neus met een knop."""
    b = 20.4; P = [(0, 1303), *[(a, 1300+d) for a, d in CONSOLE_2[:-1]], (0, 1393)]; staaf(g, P, X-b, X+b, HOUT); rand = [(X-b, 1393), (X+b, 1393), (X+b, 1401), (X+13, 1401), *[(X+13*math.cos(a), 1401.5+12.4*math.sin(a)) for a in np.linspace(0, math.pi, 13)], (X-13, 1401), (X-b, 1401)]; g.vlak(Polygon(rand).buffer(0), 6, 0, HOUT); g.knop(X, 1401.4, 5.4, 'r.4+2 r1.4 r.6-1 k3+3', 6, HOUT, 0)
    g.vlak((X-b-5.6, 1386.4, X+b+5.6, 1392), 14, 0, HOUT); u = lambda y: max(a for a, d in dicht(CONSOLE_2) if abs(1300+d-y) < 1.6)
    for s in (-1, 1): q = Polygon([(X+s*3.4, 1309), (X+s*5.4, 1306.4), (X+s*13, 1306.4), (X+s*15, 1309), (X+s*15, 1330), (X+s*13, 1333.4), (X+s*5.4, 1333.4), (X+s*3.4, 1330)]); schuin(g, raam(q, 1.4), u, 1.2)
    for y in (1306.4, 1336.4): [bol(g, X+s*17.2*(s != 0), y, 1.7, 1.7, hoog=2, uit=u(y)-.6, mat=HOUT) for s in (-1, 0, 1)]
    for s in (-1, 1): schuin(g, raam(box(min(X+s*4, X+s*15), 1337.6, max(X+s*4, X+s*15), 1345), 1.2), u, 1.2)
    g.vlak((X-b+2, 1349.4, X+b-2, 1355), 40.4, -30, HOUT)
    for i in range(5): q = LineString([(X-15.6+7.8*i, 1362), (X-15.6+7.8*i, 1381)]).buffer(2.6); schuin(g, raam(q, 1.1), u, 1)


def dicht(P, n=8): return [(a+(c-a)*i/n, b+(d-b)*i/n) for (a, b), (c, d) in zip(P, P[1:]) for i in range(n+1)]


def schuin(g, v, u, h):
    """Een vlak ornament op een gebogen voorkant, in reepjes die elk op hun eigen hoogte liggen."""
    y0, y1 = v.bounds[1], v.bounds[3]; n = max(3, round((y1-y0)/1.5))
    for i in range(n): a, b = y0+(y1-y0)*i/n, y0+(y1-y0)*(i+1)/n; w = max(u(a), u((a+b)/2), u(b)); [g.vlak(e, w+h, 3-w, HOUT, klein=.05) for e in delen(v.intersection(box(-9e3, a, 9e3, b))) if e.area > .1]


def festoen(g, a, b, y, zak, tot):
    """Een zware guirlande van bladeren met vruchten in hun kleur."""
    n = 22; P = lambda t: (a+(b-a)*t, y+zak*4*t*(1-t)); toeval = [(i*7919 % 97)/97 for i in range(200)]
    for i in range(1, n):
        t = i/n; x, z = P(t); d = 5+10*math.sin(math.pi*t)**.8
        if x > tot-6: continue
        for s in (-1, 1): bloemblad(g, x, z+s*d*.45, d*1.1, d*.7, (90+s*48 if t < .5 else 270-s*48)+toeval[3*i+s+1]*24, 4, 1, 1, GR)
        for j, s in enumerate((-.42, .02, .44)): r = d*(.2+.17*toeval[(5*i+31*j) % 97]); bol(g, x+d*.4*(toeval[(2*i+17*j) % 97]-.5), z+s*d, r, r, hoog=r*1.5, uit=3.6, mat=(RO, GE, BR, GE)[(i*3+j*2) % 4])


# ---- 3: zoldering met verdiepte veelhoeken ----
def fig_3b(g):
    U = 32; K = box(73, 1009, 434.4, 1348.6); A = box(-200, 800, 434.4, 1348.6); cel = [box(143, 1076.4, 299.2, 1214.6), Polygon([(319, 1070.4), (366.4, 1022.6), (414, 1070.4), (414, 1220), (366.4, 1267.6), (319, 1220)]), Polygon([(135.4, 1234), (305.6, 1234), (352, 1282), (305.6, 1330), (135.4, 1330), (87, 1282)]), Polygon([(136.6, 1057), (306, 1057), (354, 1009), (306, 961), (136.6, 961), (88.6, 1009)]), Polygon([(122.6, 1070.6), (122.6, 1221.6), (75, 1269), (28, 1221.6), (28, 1070.6), (75, 1023)])]
    drie = [Polygon([(379, 1281), (414, 1246), (414, 1316)]), Polygon([(332, 1328.6), (366, 1294.4), (400, 1328.6)]), Polygon([(379, 1009), (414, 974), (414, 1044)]), Polygon([(109, 1330.8), (75, 1296.8), (41, 1330.8)])]; g.vlak(A.intersection(K).difference(unary_union([*cel, *drie])), U, 5, HOUT)
    for c in cel: p, u = zoom(g, c, van(VAK_3), U, K, HOUT); g.vlak(p.buffer(.3, join_style=2).intersection(K), u, 5, HOUT)
    for c in drie: p, u = zoom(g, c, van(VAK_3, 1, 11), U, K, HOUT); g.vlak(p.buffer(.3, join_style=2).intersection(K), u, 26, HOUT)
    K2 = box(73, 1009, 447.6, 1362.6); knip_rand(g, box(-200, 800, 434.4, 1348.6), 'r.3+1 r2.4 r.3+1 h4.4+4 r.4+1 r4 r.4+1', U, K2, HOUT, 5, 0)


def fig_3a(g):
    """De snede over 3b: de binten en hun schuine bekleding doorgesneden, erachter de panelen."""
    Y = 951; U = 32; K = box(74, 0, 434.4, 70); cel = [box(143, -69, 299.2, 58), box(319, -69, 414, 58), box(27.6, -69, 122.6, 58)]
    def plan(q):
        q.vlak(K.difference(unary_union(cel)), U, 4, HOUT)
        for c in cel: p, u = zoom(q, c, van(VAK_3), U, K, HOUT); q.vlak(p.buffer(.3, join_style=2).intersection(K), u, 5, HOUT)
        knip_rand(q, box(-900, -900, 434.4, 900), 'r.3+1 r2.4 r.3+1 h4.4+4 r.4+1 r4 r.4+1', U, box(74, 0, 447.6, 70), HOUT, 4, 0)
    opzij_(g, 0, 0, 0, Y, 21, plan); snee = lambda X, s: [(X+s*a, 983-v) for a, v in VAK_3]
    for a, b in ((122.6, 143), (299.2, 319), (414, 434.4)):
        v = [*(snee(a, -1)[::-1]), *(snee(b, 1) if b < 430 else [(434.4, 983), (434.8, 984), (437, 984.4), (437.4, 985), (441.6, 989), (446.6, 991), (446.6, 951)])]; v = Polygon(v).buffer(0); k = [(a-5, 951), (b+5 if b < 430 else 446.6, 951)]; kern_ = box(k[0][0], 940, k[1][0], 1000); kops(g, v.intersection(kern_), 24); [kops(g, e, 23.4) for e in delen(v.difference(kern_.buffer(.1))) if e.area > 2]
    for a, b in ((74, 102.8), (162.6, 279), (339.4, 394)): kops(g, box(a, 946, b, 951), 24); g.vlak((a, 946, b, 951), 21, 63, HOUT)


# ---- 4: de lichtere bint ----
def fig_4(g):
    Y = 1488; U = 67; Z = Y-U
    for x0, x1, C, X in ((85, 296, [(-900, 171), (261, 900)], 216), (305.4, 451, [(-900, 392)], 437)):
        K = box(x0, 0, x1, 128); cel = [box(a, -900, b, 82) for a, b in C]; groef = unary_union([c.buffer(21, join_style=2).difference(c.buffer(8, join_style=2)) for c in cel]).intersection(K)
        def plan(q):
            q.vlak(K.difference(unary_union([*cel, groef])), U, 4, NOTEN); q.vlak(groef, U-9, 4, NOTEN)
            for c in cel: p, u = zoom(q, c, van(BINT_4), U, K, NOTEN); smal = x0 > 300 or c.bounds[0] > 0; p, u = zoom(q, box(p.bounds[0], -900, p.bounds[2], 900) if smal else p, van(RAAM_4), u, K.intersection(p) if smal else K, AHORN); q.vlak(p.buffer(.4, join_style=2).intersection(box(x0, 0, x1, 56) if smal else K), u, 11, AHORN)
        opzij_(g, 0, 0, 0, Z, 21, plan); gat = unary_union([schijf(X+s*30.4, Y, 6.4) for s in (-1, 1)])
        q = [p for p in BINT_4 if p[1] <= 39 and p[0] <= 54]; n = omlaag(q, X, Y, -1); r = omlaag(q[::-1], X, Y) if X < 300 else [(451, Y)]; v = Polygon([(X-54, 1434.2), *n[::-1], *r[::-1], (X+54 if X < 300 else 451, 1434.2)]).buffer(0).difference(gat); kops(g, v, 24)
        for s in ((-1, 1) if X < 300 else (-1,)):
            lat = [(54.2, 39), *[p for p in BINT_4 if p[1] >= 39 and p[0] >= 60], (54.2, 54)]; kops(g, Polygon(omlaag(lat, X, Y, s)).buffer(0), 24); b = 36.2 if X < 300 else 37; hout = [(b, 54.2), *[(a, w+.2) for a, w in RAAM_4[1:-1]], (121, 67), (102, 67), (102, 79.4), (b, 79.4)]; h = Polygon(omlaag(hout, X, Y, s)).buffer(0).intersection(box(x0, 0, x1, 2e3)); kops(g, h, 24)
            if s < 0: kops(g, box(x0, 1408.6, X-102.2, 1421), 24)
    kops(g, box(180.2, 1408.4, 251.8, 1433.6), 24); kops(g, box(180, 1399.6, 252, 1408.2), 24.4, STAAL); kops(g, box(211, 1369.6, 219.6, 1399.8), 24.4, STAAL); g.vlak((211, 1369.6, 219.6, 1408), 21, 100, STAAL); g.vlak((180, 1399.6, 252, 1408.2), 21, 100, STAAL)
    for x in (196, 234.4): g.vlak((x-10, 1397.6, x+10, 1399.8), 20, -2, STAAL); g.vlak((x-6.6, 1392.6, x+6.6, 1397.6), 17, -5, STAAL)
    kops(g, box(60, 1408.6, 82, 1421), 24); g.vlak((60, 1408.6, 82, 1421), 21, 100, AHORN); g.vlak((437.6, 1487.4, 451, 1502.6), 24, 100, MORTEL)


@blad(B_69, 'Vakzolderingen', (12, -58), 1570, ligt=-1)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1a, fig_1b, fig_1c, fig_1d, fig_2a, fig_2b, fig_2c, fig_3a, fig_3b, fig_4): f(g)
