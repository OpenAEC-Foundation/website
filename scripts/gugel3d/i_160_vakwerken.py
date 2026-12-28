"""Gugel, plaat IV.22: vakwerkmuren. Elk hout is een eigen stuk met afgeschuinde kanten en halfhoutse kruisingen; de vullingen liggen steen voor steen in het
getekende verband, met zwarte stenen waar de plaat ze arceert. Daarbij de opbouw van een wand, zes doorsneden en zes schema's voor de plaatsing van schoren."""
from i_168_tolhuis import *

B_160 = '194L'
DIK, KANT, TERUG = 23., 4.2, 3.4                                                   # dikte van het hout, breedte van de schuine kant, en hoeveel de steen terugligt


def schoor_160(p, q, b, vak):
    """De omtrek van een schuin hout van p naar q, aan de einden afgesneden door het vak."""
    dx, dy = (q[0]-p[0])*.2, (q[1]-p[1])*.2; return LineString([(p[0]-dx, p[1]-dy), (q[0]+dx, q[1]+dy)]).buffer(b/2, cap_style=2).intersection(vlak_(vak))


def open_160(vak, *hout): return [d for d in delen(vlak_(vak).difference(unary_union(hout)) if hout else vlak_(vak)) if d.area > 60]


def zijden_160(q, s, c):
    """Per zijde van een opening: begin en eind van de afschuining en haar plaats in het hout ernaast."""
    P = [(x, y) for x, y in q.exterior.coords[:-1]]; P = P if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(P, P[1:]+P[:1])) > 0 else P[::-1]; uit = []
    for a, b in zip(P, P[1:]+P[:1]):
        l = math.hypot(b[0]-a[0], b[1]-a[1])
        if l < 2*s+2*c+3: continue
        t = ((b[0]-a[0])/l, (b[1]-a[1])/l); n = (t[1], -t[0]); K = lambda d, w: (a[0]+t[0]*d+n[0]*w, a[1]+t[1]*d+n[1]*w); uit.append((Polygon([K(s, -.05), K(l-s, -.05), K(l-s-c, c), K(s+c, c)]), K(s+c, 0), K(l-s-c, 0)))
    return uit


def wand_160(g, hout, vakken, schoren=(), u=0., D=DIK, c=KANT, s=5.):
    """Het geraamte: `hout` zijn stijlen en regels, `schoren` paren die elkaar halfhouts kruisen; langs elke opening worden de kanten afgeschuind."""
    Z = [z for q in vakken for z in zijden_160(q, s, c)] if c else []; N_ = unary_union([z[0] for z in Z]) if Z else Polygon(); alle = unary_union([v for p in schoren for v in p]) if schoren else Polygon()

    def stuk(v, voor=None, achter=None):
        if voor is None and achter is None: st(g, v, u-D, u-c); [st(g, d, u-c, u) for d in delen(v.difference(N_)) if d.area > 1]; return
        a = v.difference(voor) if voor is not None else v; b = v.difference(achter) if achter is not None else v; [st(g, d, u-D, u-D/2) for d in delen(b)]; [st(g, d, u-D/2, u-c) for d in delen(a)]; [st(g, d, u-c, u) for d in delen(a.difference(N_)) if d.area > 1]
    [stuk(d) for v in hout for d in delen(vlak_(v).difference(alle)) if d.area > 8]
    for p in schoren: stuk(p[0], None, p[1] if len(p) > 1 else None); len(p) > 1 and stuk(p[1], p[0], None)
    for _, a, b in Z:                                                                                                                 # de schuine kanten zelf
        dx, dz = b[0]-a[0], a[1]-b[1]; l = math.hypot(dx, dz); C, S = dx/l, dz/l; draai_78(g, [C, 0, -S, a[0], 0, 1, 0, 0, S, 0, C, g.H-a[1]], lambda: dwars_78(g, 0, round(l, 2), [(g.H-c, u-c), (g.H-c, u), (g.H, u-c)]))


def lagen_160(g, q, y0, h, l, cx, donker=None, u=-TERUG, diep=DIK-TERUG, voeg=.8):
    """Lagen in halfsteensverband; `donker(i, y, x0, x1)` geeft per laag de stukken [(van, tot, materiaal)] die anders zijn."""
    q = vlak_(q); X0, Y0, X1, Y1 = q.bounds; st(g, q, u-diep, u-.7, MORTEL)
    for i in range(int((Y0-y0)//h), int((Y1-y0)//h)+1):
        a, b = y0+i*h, y0+(i+1)*h
        for d in delen(q.intersection(box(X0-1, a+voeg/2, X1+1, b-voeg/2))):
            x0, _, x1, _ = d.bounds; K = [(max(p, x0), min(r, x1), m) for p, r, m in (donker(i, (a+b)/2, x0, x1) if donker else ()) if r > x0+1 and p < x1-1]; vast = sorted({x0, x1, *[t for k in K for t in k[:2]]}); los = [cx+(j+(.5 if i % 2 else 0))*l for j in range(int((x0-cx)//l)-1, int((x1-cx)//l)+2)]
            J = sorted(vast+[t for t in los if x0 < t < x1 and all(abs(t-w) > l*.2 for w in vast) and not any(p < t < r for p, r, m in K)])
            for p, r in zip(J, J[1:]):
                m = next((m for a_, b_, m in K if a_-.1 <= (p+r)/2 <= b_+.1), BAK); [st(g, e, u-diep, u, m) for e in delen(d.intersection(box(p+(voeg/2 if p > x0 else 0), a, r-(voeg/2 if r < x1 else 0), b))) if e.area > 4]


def stenen_160(g, L, u=-TERUG, diep=DIK-TERUG, voeg=.8, vak=None):
    """Losse stenen: L = [(vorm, materiaal), ...]."""
    [st(g, e, u-diep, u, m) for v, m in L for e in delen((vlak_(v) if vak is None else vlak_(v).intersection(vak)).buffer(-voeg/2, join_style=2)) if e.area > 4]


def specie_160(g, q, u=-TERUG, diep=DIK-TERUG): [st(g, d, u-diep, u-.7, MORTEL) for d in delen(vlak_(q))]


def koppen_160(g, xs, b, y0, y1, u=0.):
    """Balkkoppen in de balklaag: een platte rand, twee rondstaven en een hol, ver genoeg uitstekend om onder te druipen."""
    k = (y1-y0)/36
    for x in xs: zijwand_78(g, x+b, u+9, 1, lambda: st(g, omtreklijn([(0, y0), (9+DIK, y0), (9+DIK, y1), (6, y1), (6, y1-3*k), [(3, y1-5*k), (2, y1-8*k)], (5, y1-9*k), [(1, y1-12*k), (1, y1-18*k), (5, y1-20*k)], (3, y1-21*k), [(0, y1-24*k), (0, y1-27*k)]]), -b, 0))


# ---- figuur 1 ----
def fig_1(g):
    """Twee vakken: a met een andreaskruis en visgraat, b met regels en een klein kruis; daaronder de balklaag met gevulde vakken tussen de koppen."""
    va = box(230, 227, 335, 502); A = [schoor_160((238, 227), (327, 502), 16, va), schoor_160((327, 227), (238, 502), 16, va)][::-1]; Qa = open_160(va, *A)
    vb = [box(357, 227, 440, 284), box(357, 298, 440, 432), box(357, 446, 440, 502)]; K = [schoor_160(p, q, 12, vb[1]) for p, q in (((361, 298), (436, 432)), ((436, 298), (361, 432)))]; Qb = [vb[0], *open_160(vb[1], *K), vb[2]]
    wand_160(g, [(203, 207, 461, 227), (203, 227, 230, 502), (335, 227, 357, 502), (440, 227, 461, 502), (203, 502, 461, 521.6), (357, 284, 440, 298), (357, 432, 440, 446)], Qb, [A, K])
    for q in Qa:                                                                                                                       # visgraat met ruiten
        x, y = q.centroid.x, q.centroid.y; zij = abs(x-282.5) > 15; r = lambda a, b, h: Polygon([(a, b-h), (a+h, b), (a, b+h), (a-h, b)]); X = 249.5 if x < 282.5 else 315.5
        L = [r(X, 344.6, 7), r(X, 386.4, 7)] if zij else [r(282.5, t if y < 365 else 729-t, h) for t, h in ((240.6, 7.4), (270, 7.4), (295, 5.4), (308, 4))]; L = [v.intersection(q) for v in L]
        vis_168(g, q.difference(unary_union(L)), -TERUG, (X, 365.5) if zij else (282.5, 270 if y < 365 else 459), 6.5, [(X, 365.5)] if zij else [], DIK-TERUG); stenen_160(g, [(v, ZWART) for v in L if v.area > 6]); specie_160(g, unary_union(L)); lijstjes_168(g, q, -TERUG, 2)
    for q, y0 in ((Qb[0], 227), *[(q, 298) for q in Qb[1:-1]], (Qb[-1], 446)): lagen_160(g, q, y0, 8.05, 33, 398.5)
    wand_160(g, [(203, 537, 474, 560), (203, 596.4, 474, 619)], [box(238, 560, 324, 596.4), box(356, 560, 444, 596.4)], s=7, c=3.4); koppen_160(g, (205, 325, 444.6), 30.4, 560.3, 596)
    q = (238, 562, 324, 594.6); specie_160(g, (235.4, 560, 325, 596.4)); w = 9.6; stenen_160(g, [((238+i*w, 562, 238+(i+1)*w, 594.6), (ZWART, BAK, ZWART)[i]) for i in range(3)]+[((266.8, y, 295.2, y+10.9), m) for y, m in ((562, ZWART), (572.9, BAK), (583.7, ZWART))]+[((295.2+i*w, 562, 295.2+(i+1)*w, 594.6), (ZWART, BAK, ZWART)[i]) for i in range(3)])
    specie_160(g, (355, 560, 445, 596.4)); w = 88/8; stenen_160(g, [((356+i*w, 562+j*10.9, 356+(i+1)*w, 562+(j+1)*10.9), ZWART if (i+j) % 2 else BAK) for i in range(8) for j in range(3)])


# ---- figuur 2 ----
def fig_2(g):
    """Een wand op halve schaal, onder een balklaag met drie soorten vulling: een kruis over drie vakhoogten en rechte vakken in halfsteensverband."""
    va = box(653, 263, 775, 600); A = [schoor_160((760, 263), (668, 600), 15, va), schoor_160((668, 263), (760, 600), 15, va)]; R = [(653, 372, 775, 380), (791, 372, 895, 380), (653, 506, 775, 514), (791, 506, 895, 514)]; top = Polygon([(700, 370), (728, 370), (728, 402), (700, 402)]); Qa = open_160(va.difference(top), *A, *[box(*r) for r in R[::2]]); Qb = [box(791, 263, 895, 372), box(791, 380, 895, 506), box(791, 514, 895, 600)]; s = dict(D=15, c=2.6, s=4)
    wand_160(g, [(610, 203, 911, 217), (610, 246, 911, 263), (636, 263, 653, 600), (775, 263, 791, 600), (895, 263, 911, 600), (636, 600, 911, 618), *R, top.difference(box(*R[0]))], Qa+Qb, [A], **s)
    [lagen_160(g, q, 263, 7.02, 21, 713 if q.centroid.x < 780 else 843, None, -2.2, 12.6, .7) for q in Qa+Qb]
    for x0, x1 in ((610, 624), (697.6, 717), (793, 815), (888.6, 911)): zijwand_78(g, x1, 6, 1, lambda: st(g, omtreklijn([(0, 217.3), (21, 217.3), (21, 245.7), (4, 245.7), (4, 243.4), [(2, 242), (1.4, 240)], (3.4, 239), [(.7, 236), (.7, 231), (3.4, 229.6)], (2, 229), [(0, 227), (0, 224)]]), -(x1-x0), 0))
    V = [(624.3, 217.3, 697.3, 245.7), (717.3, 217.3, 792.7, 245.7), (815.3, 217.3, 888.3, 245.7)]; [specie_160(g, v, -2.2, 12.6) for v in V]; y0, y1 = 219, 244.4; n = 12; w = (V[0][2]-V[0][0])/n; stenen_160(g, [((V[0][0]+i*w, y0, V[0][0]+(i+1)*w, y1), BAK) for i in range(n)], -2.2, 12.6, .7); L = []; x = V[1][0]; h = (y1-y0)/3
    for i in range(7):                                                                                                                # liggende drietallen naast staande stenen
        if i % 2 == 0: L += [((x, y0+j*h, x+13, y0+(j+1)*h), BAK) for j in range(3)]; x += 13
        else: L += [((x+j*3.9, y0, x+(j+1)*3.9, y1), BAK) for j in range(2)]; x += 7.8
    stenen_160(g, L, -2.2, 12.6, .6); q = box(V[2][0], y0, V[2][2], y1); vis_168(g, q, -2.2, (851.8, 231.7), 8.2, [], 12.6)


# ---- figuur 3: vijf vullingen ----
def fig_3(g):
    """Vijf vullingen onder een gezamenlijke bovenligger: een zeshoek met omlijsting, een kolom ruiten, vlechtwerk met een donkere zoom, en twee keer drie vakken."""
    y0, y1 = 690., 937.; ho = [(200, 672, 911, 690), (200, 937, 911, 955.6), (200, 690, 219, 937), (373, 690, 393, 937), (502, 690, 522, 937), (664, 690, 687, 937), (782, 690, 797, 937), (892, 690, 911, 937)]; reg = [(a, p, b, p+10) for a, b in ((687, 782), (797, 892)) for p in (750, 860)]
    zes = Polygon([(296, 700), (373, 752), (373, 874), (296, 927), (219, 874), (219, 752)]); hoek = [Polygon([(219, 690), (276, 690), (219, 729)])]; hoek += [maat_om(hoek[0], -1, 1, 296, 813.5), maat_om(hoek[0], 1, -1, 296, 813.5), maat_om(hoek[0], -1, -1, 296, 813.5)]; schoor = [d for d in delen(box(219, 690, 373, 937).difference(unary_union([zes, *hoek])))]
    V = {'b': box(393, 690, 502, 937), 'c': box(522, 690, 664, 937)}; D3 = [box(a, p, b, q) for a, b in ((687, 782), (797, 892)) for p, q in ((690, 750), (760, 860), (870, 937))]
    schoren_ = [(d.intersection(h),) for d in schoor for h in (box(219, 690, 296, 813.5), box(296, 690, 373, 813.5), box(219, 813.5, 296, 937), box(296, 813.5, 373, 937)) if d.intersects(h) and d.intersection(h).area > 5]; wand_160(g, ho+reg, [zes, *hoek, *V.values(), *D3], [(d,) for p in schoren_ for d in delen(p[0]) if d.area > 5])
    # a: de zeshoek met een rand van staande stenen, een strekse laag en een ruit in het midden
    specie_160(g, zes); L = []
    for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        f = lambda v: maat_om(vlak_(v), sx, sy, 296, 813.5); P = (296, 700); l = math.hypot(77, 52); t = (-77/l, 52/l); n = (52/l, 77/l); K = lambda d, w: (P[0]+t[0]*d+n[0]*w, P[1]+t[1]*d+n[1]*w); m = 8; w = l/m
        L += [(f(Polygon([K(i*w, 0), K((i+1)*w, 0), K((i+1)*w, 17), K(i*w, 17)])), ZWART if i % 2 else BAK) for i in range(-1, m+2)]; L += [(f(Polygon([K(d0, 17), K(d1, 17), K(d1, 26.4), K(d0, 26.4)])), BAK) for d0, d1 in ((-16, 24), (24, 58), (58, 100))]
    half = box(219, 690, 296, 814); L = [(v.intersection(maat_om(half, sx, sy, 296, 813.5)), m) for k, (v, m) in enumerate(L) for sx, sy in (((1, 1), (-1, 1), (1, -1), (-1, -1))[k//(len(L)//4)],)]; band = unary_union([v.buffer(.01) for v, m in L]).buffer(.3); zij = [box(a, y, a+9.4, z) for a in (219, 363.6) for y, z in ((770, 795.4), (795.4, 831.6), (831.6, 857))]; bin_ = zes.difference(band).difference(unary_union(zij).buffer(.1)); stenen_160(g, L, vak=zes); stenen_160(g, [(z.difference(band), BAK) for z in zij], vak=zes)

    def ruit(i, y, x0, x1): k = abs(round((y-813.5)/9.1)); return {0: [(262, 279.4, ZWART), (312.6, 330, ZWART)], 1: [(270.6, 288, ZWART), (304, 321.4, ZWART)], 2: [(279.4, 312.6, ZWART)], 3: [(288, 304, ZWART)]}.get(k, [])
    [lagen_160(g, d, 813.5-4.55, 9.1, 34, 296, ruit) for d in delen(bin_) if d.area > 200]
    for q, sx, sy in zip(hoek, (1, -1, 1, -1), (1, 1, -1, -1)):
        f = lambda v: maat_om(vlak_(v), sx, sy, 296, 813.5); specie_160(g, q); stenen_160(g, [(f((219, 690, 228.6, 699.4)), ZWART), (f((228.6, 690, 253, 699.4)), BAK), (f((253, 690, 280, 699.4)), ZWART), (f((219, 699.4, 228.6, 712)), BAK), (f((219, 712, 228.6, 740)), ZWART), (f((228.6, 699.4, 280, 740)), BAK)], vak=q)
    # b: een kolom van vier ruiten tussen donkere stenen
    q = V['b']; cx = 447.5; R = [743.6+i*46.6 for i in range(4)]; r = 23.3; ruiten = [Polygon([(cx, y-r), (cx+r, y), (cx, y+r), (cx-r, y)]) for y in R]; h = 9.15

    def kolom(i, y, x0, x1):
        if i < 2 or i > 24: return []
        k = min(abs(y-t) for t in R); return [(410.6, 484.4, ZWART)] if k > 4.7 else []
    lagen_160(g, q.difference(unary_union(ruiten)), 690, h, 35, 447.5, kolom)
    for j, y in enumerate(R):
        specie_160(g, ruiten[j]); k = math.sqrt(.5); S = lambda a, b: (cx+(a-b)*k, y+(a+b)*k); z = r*math.sqrt(2)/2; w = 7.6; i_ = z-w; o = 1 if j % 2 == 0 else -1
        stenen_160(g, [(Polygon([S(*p) for p in P]), BAK) for P in ([(-z, -z), (i_, -z), (i_, -i_), (-z, -i_)], [(i_, -z), (z, -z), (z, i_), (i_, i_)], [(-i_, i_), (z, i_), (z, z), (-i_, z)], [(-z, -i_), (-i_, -i_), (-i_, z), (-z, z)])]+[(Polygon([S(*(p if o > 0 else p[::-1])) for p in ((-i_, -i_+t*i_*2/3), (i_, -i_+t*i_*2/3), (i_, -i_+(t+1)*i_*2/3), (-i_, -i_+(t+1)*i_*2/3))]), BAK) for t in range(3)])
    # c: vlechtwerk onder 45 graden met een donkere zoom
    q = V['c']; specie_160(g, q); p = 27.8; k = math.sqrt(.5); z = p/2*math.sqrt(2)/2; L = []
    for i in range(-1, 12):
        for j in range(-1, 20):
            if (i+j) % 2: continue
            X, Y = 537+i*p/2, 704.4+j*p/2; S = lambda a, b: (X+(a-b)*k, Y+(a+b)*k); o = i % 2; d = ZWART if o == 0 and (i in (0, 8) or j in (0, 16)) else BAK
            for t in (-1, 0): P = ((-z, t*z), (z, t*z), (z, (t+1)*z), (-z, (t+1)*z)); L.append((Polygon([S(*(a if o else a[::-1])) for a in P]), d))
    stenen_160(g, L, vak=q)
    # d en e: drie vakken boven elkaar met donkere randen en middenstukken
    for k, x in enumerate((687, 797)):
        a, b = x, x+95; m = (a+b)/2; q = box(a, 690, b, 750); specie_160(g, q); E = 9.6; n = 8; w = (95-2*E)/n; L = [((a+i*95/3, y, a+(i+1)*95/3, y+E), ZWART) for i in range(3) for y in (690, 740.4)]+[((X, 690+E+t*20.4, X+E, 690+E+(t+1)*20.4), BAK if k == 0 and t else ZWART) for X in (a, b-E) for t in (0, 1)]+[((a+E+i*w, 709.6, a+E+(i+1)*w, 730.4), ZWART if i % 2 == k else BAK) for i in range(n)]+[((a+E+i*37.9, y, a+E+(i+1)*37.9, z), BAK) for i in range(2) for y, z in ((699.6, 709.6), (730.4, 740.4))]; stenen_160(g, L); lagen_160(g, D3[k*3+1], 760, 9.09, 35, m)
        q = D3[k*3+2]; h = 67/7

        def onder(i, y, x0, x1):
            if i in (0, 6): return [(a, a+22, ZWART), (b-22, b, ZWART)]+([(m-17, m+17, ZWART)] if i == 0 and k else [(m-15, m+15, ZWART)] if i == 6 and not k else [])
            rand = [(a, a+E, BAK if k == 0 else (ZWART if i in (1, 2, 4, 5) else BAK)), (b-E, b, BAK if k == 0 else (ZWART if i in (1, 2, 4, 5) else BAK))]; return rand+({1: [(m-8, m+8, ZWART)], 2: [(m-17, m+1, ZWART), (m+1, m+17, ZWART)], 3: [(m-26, m-9, ZWART), (m+9, m+26, ZWART)], 4: [(m-17, m-1, ZWART), (m-1, m+17, ZWART)], 5: [(m-8, m+8, ZWART)]}[i] if k == 0 else [])
        lagen_160(g, q, 870, h, 34, m, onder)


def maat_om(v, sx, sy, cx, cy): return affinity.scale(v, sx, sy, origin=(cx, cy))


# ---- figuur 4: vier vullingen ----
def fig_4(g):
    """Vier vakken onder een gezamenlijke bovenligger: ruiten van donkere stenen, een hoog kruis met staande stenen, twee kruisen met donkere randen en een smal ruitwerk."""
    va = box(193, 1039, 386, 1284); vb = box(408, 1039, 572, 1402); KB = [schoor_160((558, 1039), (422, 1402), 21, vb), schoor_160((422, 1039), (558, 1402), 21, vb)]; RB = [(408, 1147, 572, 1166), (408, 1273, 572, 1292)]; dicht = [Polygon([(478, 1146), (502, 1146), (502, 1190), (478, 1190)]), Polygon([(478, 1250), (502, 1250), (502, 1293), (478, 1293)])]
    QB = [q for q in open_160(vb.difference(unary_union(dicht)), *KB, *[box(*r) for r in RB])]; C = [box(594, 1039, 748, 1208), box(594, 1230, 748, 1402)]; KC = [[schoor_160((v.bounds[2]-12, v.bounds[1]), (v.bounds[0]+12, v.bounds[3]), 21, v), schoor_160((v.bounds[0]+12, v.bounds[1]), (v.bounds[2]-12, v.bounds[3]), 21, v)] for v in C]; QC = [open_160(v, *k) for v, k in zip(C, KC)]
    KD, QD = [], []
    for a in (769, 857.4):
        v = box(a, 1039, a+69, 1300); m = a+34.5
        for y in (1126.4, 1213): KD.append([schoor_160((m+36, y-36), (m-36, y+36), 18, v), schoor_160((m-36, y-36), (m+36, y+36), 18, v)])
        QD.append(sorted(open_160(v, *[s for k in KD[-2:] for s in k]), key=lambda q: (round(q.centroid.y/12), q.centroid.x)))
    vo = box(769, 1321, 927, 1403); KO = [schoor_160((927, 1321), (769, 1403), 18, vo), schoor_160((769, 1321), (927, 1403), 18, vo)]; QO = open_160(vo, *KO)
    wand_160(g, [(168, 1012, 948, 1039), (168, 1039, 193, 1284), (168, 1284, 386, 1306), (386, 1039, 408, 1402), (572, 1039, 594, 1402), (748, 1039, 769, 1402), (838, 1039, 857.4, 1300), (926.4, 1039, 948, 1402), (594, 1208, 748, 1230), (769, 1300, 926.4, 1321), (386, 1402, 948, 1424), *RB, *[d.difference(box(*r)) for d, r in zip(dicht, RB)]], [va, *QB, *[q for v in QC for q in v], *[q for v in QD for q in v], *QO], [KB, *KC, *KD, KO])

    def ruiten(i, y, x0, x1):                                                                                                         # a: donkere stenen langs twee stel schuine lijnen
        t = (y-1043.6)/92.4*85; P = sorted({round(293+85*n+k*t, 1) for n in range(-6, 7) for k in (-1, 1)}); P = [p for p in P if x0-9 < p < x1+9]; uit = []
        for p in P:
            if uit and p-9 < uit[-1][1]+5: uit[-1] = (uit[-1][0], p+9, ZWART)
            else: uit.append((p-9, p+9, ZWART))
        return uit
    lagen_160(g, va, 1039, 245/27, 36, 293, ruiten)
    # b: staande stenen in het hart van elk vak
    for q in QB:
        x, y = q.centroid.x, q.centroid.y; x0, y0, x1, y1 = q.bounds
        if abs(x-490) < 20:
            f = (lambda t: t) if y < 1200 else (lambda t: 2441-t); S = [box(490+(i-n/2)*9.8, min(f(a), f(b)), 490+(i-n/2+1)*9.8, max(f(a), f(b))) for n, a, b in ((5, 1058.8, 1078.6), (3, 1078.6, 1098.4), (1, 1098.4, 1128)) for i in range(n)]; hart = unary_union([s.buffer(.01) for s in S]); lagen_160(g, q.difference(hart), 1039 if y < 1200 else 1402-9.9*12, 9.9, 28, 490); specie_160(g, hart); stenen_160(g, [(s, BAK) for s in S], vak=q)
        elif 1166 <= y <= 1273:
            a = x0 if x < 490 else x1; k = 1 if x < 490 else -1; hart = box(min(a+k*19, a+k*48), 1184.8, max(a+k*19, a+k*48), 1251); hh = 66.2/7; specie_160(g, q); L = [((hart.bounds[0], 1184.8+i*hh, hart.bounds[2], 1184.8+(i+1)*hh), BAK) for i in range(7)]; w = 9.62
            for i in range(9):
                X = (min(a+k*i*w, a+k*(i+1)*w), max(a+k*i*w, a+k*(i+1)*w)); J = [1166, 1184.8, 1251, 1273] if 2 <= i <= 4 else [1166, 1182 if i % 2 else 1200, 1218 if i % 2 else 1237, 1255, 1273]; L += [((X[0], p, X[1], r), BAK) for p, r in zip(J, J[1:]) if not (2 <= i <= 4 and p == 1184.8)]
            stenen_160(g, L, vak=q)
        else: lagen_160(g, q, 1039 if y < 1200 else 1292, 9.9, 28, x0 if x < 490 else x1)
    # c: donkere stenen langs de schoren
    for v, qq in zip(C, QC):
        for q in qq:
            m = 671; links, rechts = q.bounds[0] < 594.5, q.bounds[2] > 747.5

            def langs(i, y, x0, x1):
                w = 15; L = []
                if not links or abs(q.centroid.x-m) < 20: L.append((x0-9, x0+w, ZWART))
                if not rechts or abs(q.centroid.x-m) < 20: L.append((x1-w, x1+9, ZWART))
                return [(x0, x1, ZWART)] if x1-x0 < 2*w+10 and len(L) == 2 or x1-x0 < w+8 else L
            lagen_160(g, q, v.bounds[1], (v.bounds[3]-v.bounds[1])/18, 30, m, langs)
    # d: huisvormige vakken, ruiten met een gedraaide vulling, en halve ruiten opzij
    for a, qq in zip((769, 857.4), QD):
        m = a+34.5
        for q in qq:
            x, y = q.centroid.x, q.centroid.y; x0, y0, x1, y1 = q.bounds; specie_160(g, q)
            if x1-x0 < 40: w = 9.6; b = box(x0, y0, x0+w, y1) if x < m else box(x1-w, y0, x1, y1); stenen_160(g, [(b, BAK), (q.difference(b), BAK)], vak=q); continue
            if abs(y-1169.7) < 8:                                                                                                    # de ruit
                k = math.sqrt(.5); r = (x1-x0)*k/2; S = lambda p, t: (m+(p-t)*k, y+(p+t)*k); w = (r-5)/2; L = [(Polygon([S(p, t) for p, t in ((-5, -5), (5, -5), (5, 5), (-5, 5))]), ZWART)]
                for z in (5+w, r): i_ = z-w; L += [(Polygon([S(*p) for p in P]), BAK) for P in ([(-z, -z), (i_, -z), (i_, -i_), (-z, -i_)], [(i_, -z), (z, -z), (z, i_), (i_, i_)], [(-i_, i_), (z, i_), (z, z), (-i_, z)], [(-z, -i_), (-i_, -i_), (-i_, z), (-z, z)])]
                stenen_160(g, L, vak=q); continue
            f = (lambda v_: vlak_(v_)) if y < 1169 else (lambda v_: maat_om(vlak_(v_), 1, -1, m, 1169.7)); Q = q if y < 1169 else maat_om(q, 1, -1, m, 1169.7); punt = Q.bounds[3]; recht_ = punt-34.5; E = 10.; nok = Polygon([(m, punt), (m-7.4, punt-7.4), (m, punt-14.8), (m+7.4, punt-7.4)]); rug = Q.difference(Q.buffer(-9.4, join_style=2)).difference(nok).intersection(box(a, recht_+1, a+69, punt+1))
            binnen = Polygon([(a+E, 1039), (a+69-E, 1039), (a+69-E, recht_+1), (m, recht_+1+24.5), (a+E, recht_+1)]).intersection(Q.buffer(-9.4, join_style=2).union(box(a+E, 1039, a+69-E, recht_+1))); stenen_160(g, [(f(v_), t) for v_, t in ((box(a, 1039, a+E, 1049), ZWART), (box(a+69-E, 1039, a+69, 1049), ZWART), (box(a, 1049, a+E, recht_+1), BAK), (box(a+69-E, 1049, a+69, recht_+1), BAK), (nok, ZWART), *[(d, BAK) for d in delen(rug)])], vak=q)
            lagen_160(g, f(binnen), 1039 if y < 1169 else 2*1169.7-1039-9.4*9, 9.4, 24, m, lambda i, yy, p, r: [(m-6.4, m+6.4, ZWART)] if abs((yy if y < 1169 else 2*1169.7-yy)-(1039+9.4*3.5)) < 3 else [])
    for q in QO:
        x, y = q.centroid.x, q.centroid.y; x0, y0, x1, y1 = q.bounds
        if abs(x-848) < 20: lagen_160(g, q, 1321 if y < 1362 else 1403-30, 10, 37, 848)
        else: specie_160(g, q); w = 9.6; stenen_160(g, [(box(x0+i*w, y0, x0+(i+1)*w, y1) if x < 848 else box(x1-(i+1)*w, y0, x1-i*w, y1), BAK) for i in range(6)], vak=q)


# ---- figuur 5: de opbouw van een vakwerkwand ----
def fig_5(g):
    """De hoek van een vakwerkgebouw: onderligger a, stijlen, schoren en regels, bovensloof b, de binten d van de balklaag en de sloof c van de verdieping."""
    D, L = 14., 130.

    def geraamte(x0, x1, y0, y1, regels, schoor, hoek):
        """Een wandvak tussen twee stijlen; de schoor ligt halfhouts over de regels."""
        v = box(x0+14, y0, x1-14, y1); s = schoor_160(*schoor, 13, v); [st(g, (x, y0+.2, x+14, y1-.2), -D, 0) for x in ((x0, x1-14) if hoek else (x1-14,))]
        for a, b in regels: r = box(x0+14, a, x1-14, b); [st(g, d, -D, -.2) for d in delen(r.difference(s))]; st(g, r, -D, -D*.55)
        st(g, s.difference(unary_union([box(x0, a, x1, b) for a, b in regels])), -D, 0); [st(g, s.intersection(box(x0, a, x1, b)), -D*.5, 0) for a, b in regels]
    # de gemetselde voet, op de hoek in verband
    for i, (a, b) in enumerate(((558.6, 568), (568, 577.6), (577.6, 587))): stenen_160(g, [((max(480, 606-(j+1)*28+(14 if i % 2 else 0)), a, min(606, 606-j*28+(14 if i % 2 else 0)), b), BAK) for j in range(6) if 606-j*28+(14 if i % 2 else 0) > 484], 6, 26); zijwand_78(g, 606, -20.4, 1, lambda: stenen_160(g, [((max(0, j*28-(14 if i % 2 else 0)), a, min(L-6, (j+1)*28-(14 if i % 2 else 0)), b), BAK) for j in range(5)], 0, 26))
    st(g, (481, 559.4, 605.4, 586.2), -19, 5.2, MORTEL); st(g, (580.8, 559.4, 605.2, 586.2), -L-13, -19.2, MORTEL)
    st(g, (480, 543, 600, 558), -D-1, 1); st(g, (585, 543, 601, 558), -L, -D-1.2); geraamte(480, 600, 327, 543, ((393, 402), (470, 480)), ((511, 543), (586, 327)), 1)
    zijwand_78(g, 600, -D, 1, lambda: geraamte(-14, L-14, 327, 543, ((358, 367), (436, 446)), ((96, 543), (14, 327)), 0))
    # sloven en binten; de koppen steken voor de wand uit
    st(g, (480, 315, 601, 327), -D-1, 1); st(g, (585, 315, 601, 327), -L, -D-1.2)
    for x in (504, 585): st(g, (x, 303, x+16, 314.7), -L, 9.4); st(g, (x, 303, x+16, 314.7), 9.5, 11, KOPS)
    st(g, (480, 291, 601, 302.7), -D-1, 1); st(g, (585, 291, 601, 302.7), -L, -D-1.2)
    # het begin van de verdieping, boven afgebroken
    geraamte(480, 600, 172, 291, ((225, 238),), ((506, 291), (546, 172)), 1); zijwand_78(g, 600, -D, 1, lambda: geraamte(-14, L-14, 172, 291, ((225, 238),), ((96, 291), (52, 172)), 0))
    [st(g, v, -D, -.4, KOPS) for v in ((480.3, 170.6, 493.7, 172), (586.3, 170.6, 599.7, 172))]; st(g, schoor_160((506, 291), (546, 172), 12.4, (494, 170.6, 586, 171.9)), -D, -.4, KOPS)


# ---- figuren 6 tot en met 11: doorsneden ----
S_160 = 58.


def snee_160(g, v, mat=HOUT, kop=KOPS): st(g, vlak_(v), -S_160, -1.4, mat); st(g, vlak_(v), -1.5, 0, kop)


def ring_160(g, v, c, stap=5.4):
    """De jaarringen op een zaagvlak."""
    v = vlak_(v).buffer(-.6); R = 80; [st(g, d, 0, .3, HOUT, klein=.2) for i in range(1, int(R/stap)) for d in delen(Point(c).buffer(i*stap, 14).difference(Point(c).buffer(i*stap-.8, 14)).intersection(v))]


def steen_160(g, x0, x1, L, diep=0.):
    """Doorgesneden halfsteenswerk: per laag een steen in de snede en de volgende erachter, om en om verspringend."""
    for i, (a, b) in enumerate(L):
        o = 0 if i % 2 else 26
        for p, q in ((0, 52-o), (52-o, 104-o)): st(g, (x0, a+.5, x1, b-.5), -min(q, S_160)+.4, -p-(.4 if p else 0)-diep, BAK) if p < S_160 else None
    st(g, (x0+.5, L[0][0]+.8, x1-.5, L[-1][1]-.8), -S_160, -.7-diep, MORTEL)


def zicht_160(g, v, a=-46, b=-30, mat=HOUT): st(g, vlak_(v), a, b, mat)


def fig_6(g):
    """De balklaag met uitstekende binten, van voren bekleed met een druiplijst en een gesneden plank."""
    steen_160(g, 971.6, 1011, [(160, 179), (179, 200.6)]); snee_160(g, (965, 201, 1011, 236)); ring_160(g, (965, 201, 1011, 236), (962, 240)); zicht_160(g, [(965, 160), (965, 200.8), (971.4, 200.8), (971.4, 172), (968, 168), (968, 160)])
    zicht_160(g, [(948, 256), (962, 236.2), (1041, 236.2), (1041, 297.8), (970, 297.8)], -40, -12); snee_160(g, omtreklijn([(964.8, 230), (970, 236), (946, 252), (936, 262), [(931, 263), (928, 259), (930, 255)]])); snee_160(g, omtreklijn([(938, 262.6), (947.4, 256.4), (969.6, 297.8), (965, 303), (958, 298), (957, 291), [(954, 293), (950, 291)], (949.6, 281), [(951, 274), (946, 268), (938, 266)]]))
    snee_160(g, (965, 298, 1011, 336)); ring_160(g, (965, 298, 1011, 336), (1014, 338)); steen_160(g, 971.6, 1011, [(336.6, 357), (357, 377), (377, 384)]); zicht_160(g, [(965, 336.4), (971.4, 336.4), (971.4, 383), (968, 383), (968, 366), (965, 362)])


def fig_7(g):
    """De balklaag met geprofileerde koppen onder een dekplank; tussen de binten is het vak dichtgemetseld."""
    steen_160(g, 971.6, 1011, [(402, 425), (425, 446)]); snee_160(g, (965, 446.4, 1011, 482)); ring_160(g, (965, 446.4, 1011, 482), (1016, 442)); zicht_160(g, [(965, 446), (971.4, 446), (971.4, 402), (968, 402), (968, 418), (965, 422)]); snee_160(g, (1011.4, 466, 1040, 477.4))
    steen_160(g, 971.6, 1011, [(482.4, 503), (503, 522.6), (522.6, 542.4)]); zicht_160(g, (1011.4, 477.8, 1041, 548), -40, -14); kop = omtreklijn([(971.2, 487), (971.2, 548), (958, 548), [(957, 541), (952, 543), (946, 542)], [(943, 537), (947, 532), (951, 526)], [(952, 519), (948, 513), (942, 513)], (935, 515.4), (931, 508)]); zicht_160(g, kop, -40, -14); snee_160(g, [(971.2, 470), (971.2, 484), (928, 510.6), (922, 505), (923, 501)]); g.krul(949.6, 536.6, 4, -14, .8, 1, 90, HOUT, 1.4, .2)
    snee_160(g, (965, 542.8, 1011, 579)); ring_160(g, (965, 542.8, 1011, 579), (1010, 562)); steen_160(g, 971.6, 1011, [(579.4, 598.4), (598.4, 618)]); zicht_160(g, [(965, 579.4), (971.4, 579.4), (971.4, 618), (968, 618), (968, 604), (965, 600)])


def fig_8(g):
    """De voet: de onderligger met een schuine kant op een rollaag, met een ankerstang in het metselwerk vastgezet."""
    steen_160(g, 935, 972.6, [(657, 677), (677, 696), (696, 715), (715, 734.6), (734.6, 753.4), (753.4, 771.6)]); v = [(930, 779), (936, 772), (972.6, 772), (972.6, 808), (930, 808)]; snee_160(g, v); ring_160(g, v, (930, 811)); zicht_160(g, (929.6, 657, 934.8, 771.6), -46, -26); snee_160(g, (973, 746, 1040, 757)); zicht_160(g, (973, 757.4, 1041, 808), -44, -10); st(g, (973, 785, 1018, 798), -10, -7.6, STAAL); [st(g, Point(x, 791.6).buffer(3, 8), -7.6, -5.4, STAAL) for x in (985, 1008)]
    rij = [(808.6, 827, ((919.6, 997), (997, 1037.4))), (827, 846, ((919.6, 997), (997, 1037.4)))]+[(846+i*19.6, 846+(i+1)*19.6, ((919.6, 958), (958, 1037.4)) if i % 2 == 0 else ((919.6, 997), (997, 1037.4))) for i in range(6)]; steen = lambda x0, y0, x1, y1: Polygon([(919.6, 819), (929, 808.6), (x1, 808.6), (x1, y1), (919.6, y1)]) if x0 < 920 and y0 < 820 else box(x0, y0, x1, y1)
    for p, q in ((0, 28.4), (28.4, S_160)):                                                                                           # de voet, twee stenen diep achter de snede
        stenen_160(g, [(steen(919.6, 808.6, 997, 846), BAK)]+[((x0, a, x1, b), BAK) for a, b, X in rij for x0, x1 in X if not (x0 < 920 and a < 830)], -p-(.4 if p else 0), q-p-.4, 1.1)
    st(g, [(920.4, 820), (930, 809.6), (1036.6, 809.6), (1036.6, 963), (920.4, 963)], -S_160, -.8, MORTEL); stang_78(g, (953, 1.2, 768), (953, 1.2, 944), 1.9, STAAL); st(g, (948, 764.4, 958, 768.6), -1, 3.4, STAAL); st(g, (944, 941, 962, 948), -1, 3, STAAL)


def fig_9(g):
    """Horizontale doorsnede over een stijl met aan weerszijden een halve steen; het hout steekt aan een kant voor."""
    steen_160(g, 983, 1020.4, [(1010, 1040.6)]); v = (983, 1041, 1028, 1083); snee_160(g, v); ring_160(g, v, (986, 1086)); steen_160(g, 983, 1020.4, [(1083.4, 1128)]); [zicht_160(g, w, -50, -14) for w in ((1020.8, 1010, 1028, 1040.6), (1020.8, 1083.4, 1028, 1128))]


def fig_10(g):
    """Horizontale doorsnede over een smallere stijl."""
    steen_160(g, 985, 1022, [(1164, 1207.4)]); v = (985, 1207.8, 1029.6, 1243.4); snee_160(g, v); ring_160(g, v, (1022, 1246)); steen_160(g, 985, 1022, [(1243.8, 1286)]); [zicht_160(g, w, -50, -14) for w in ((1022.4, 1163, 1029.6, 1207.4), (1022.4, 1243.8, 1029.6, 1284))]


def fig_11(g):
    """Horizontale doorsnede over een hoekstijl waar twee wanden op aansluiten."""
    steen_160(g, 986, 1024, [(1325, 1372)]); v = (980, 1372.4, 1032, 1427); snee_160(g, v); ring_160(g, v, (1005, 1403), 4.6); steen_160(g, 955, 979.6, [(1382, 1420)]); zicht_160(g, (1024.4, 1323, 1032, 1372), -50, -14); zicht_160(g, (954, 1420.4, 979.6, 1427), -50, -14)


# ---- schema's voor de plaatsing van de schoren ----
def schema_160(g, hout, schoren, D=8.):
    """Een klein geraamte van hout van zes breed; schoren kruisen elkaar en de regels halfhouts."""
    S = [schoor_160(p, q, 5.6, v) for p, q, v in schoren]; al = unary_union(S)
    for v in hout: v = vlak_(v); [st(g, d, -D, -.3) for d in delen(v.difference(al))]; [st(g, d, -D, -D*.6) for d in delen(v.intersection(al))]
    for i, s in enumerate(S): r = unary_union(S[:i]) if i else Polygon(); [st(g, d, -D*.6+.1, 0) for d in delen(s.difference(r))]; [st(g, d, -D, -D*.6) for d in delen(s.difference(unary_union([vlak_(v) for v in hout]+[r])))]


def stomp_160(x0, x1, *Y): return [(a, y, b, y+5.6) for y in Y for a, b in ((x0-11, x0), (x1, x1+11))]


def fig_f(g): v = box(86, 171, 183, 344); schema_160(g, [(80, 165, 200, 171), (80, 344, 197, 350), (80, 171, 86, 344), (183, 171, 189, 344), (86, 221.4, 183, 227), (86, 298.6, 183, 304.2), (189, 230, 199, 235.6), (189, 291, 199, 296.6)], [((84, 184), (174, 346), v), ((172, 169), (125, 246), v.intersection(Polygon([(86, 171), (183, 171), (183, 344), (174, 344), (84, 184)]))), ((137, 277), (96, 346), v.difference(Polygon([(86, 171), (183, 171), (183, 344), (174, 344), (84, 184)])))])


def fig_g(g): v = box(103, 453.6, 164, 531.4); schema_160(g, [(88, 401.6, 187, 407), (82, 576.6, 188, 582.2), (97, 407, 103, 576.6), (164, 407, 170, 576.6), (103, 448, 164, 453.6), (103, 531.4, 164, 537), *stomp_160(97, 170, 458, 520.6)], [((107, 453.6), (160, 531.4), v), ((160, 453.6), (107, 531.4), v)])


def fig_h(g): v = box(116.4, 634.4, 172, 784); schema_160(g, [(88, 629, 188, 634.4), (80, 784, 189, 789.6), (110.4, 634.4, 116.4, 784), (172, 634.4, 178, 784), (116.4, 681, 172, 686.6), (116.4, 733, 172, 738.6), *stomp_160(110.4, 178, 665, 750)], [((121, 634.4), (167.4, 784), v), ((167.4, 634.4), (121, 784), v)])


def fig_i(g): v, w = box(98, 842.4, 172, 905), box(98, 926, 172, 992); schema_160(g, [(82, 837, 188, 842.4), (80, 992, 189, 997.4), (92, 842.4, 98, 992), (172, 842.4, 178, 992), (98, 881, 172, 886.6), (98, 945.4, 172, 951), *stomp_160(92, 178, 881, 945.4)], [((102, 842.4), (174, 902), v), ((168, 842.4), (96, 902), v), ((96, 930), (168, 992), w), ((174, 930), (102, 992), w)])


def fig_k(g): v = box(84, 1052.4, 146, 1200.6); schema_160(g, [(62, 1047, 163, 1052.4), (60, 1200.6, 163, 1206), (78, 1052.4, 84, 1200.6), (146, 1052.4, 152, 1200.6), *stomp_160(78, 152, 1083, 1164)], [((82, 1062), (148, 1104), v), ((148, 1062), (82, 1104), v), ((82, 1148), (148, 1190), v), ((148, 1148), (82, 1190), v)])


def fig_l(g): v = box(81, 1263.4, 143, 1415); schema_160(g, [(56, 1258, 163, 1263.4), (54, 1415, 161, 1420.6), (75, 1263.4, 81, 1415), (143, 1263.4, 149, 1415), (81, 1371.6, 143, 1377), *stomp_160(75, 149, 1310.6, 1355)], [((98, 1263.4), (146, 1295), v), ((126, 1263.4), (78, 1295), v)])


@blad(B_160, 'Vakwerken', (-24, 12), 1557)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9, fig_10, fig_11, fig_f, fig_g, fig_h, fig_i, fig_k, fig_l): f(g)
