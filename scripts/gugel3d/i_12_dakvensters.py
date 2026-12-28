"""Deel I, plaat 41: dakvensters en dakkapellen van hout, lood, baksteen en bergsteen, met zijaanzichten en doorsneden."""
from i_11_kleine_vensters import *
from snede import draai_om


# ---- Schuine vlakken in de ruimte ----
def stelsel(g, P, buiten=None):
    """Een assenstelsel op het vlak door de punten P = (x, uit, y): oorsprong, as naar rechts, as omhoog en de normaal naar buiten."""
    q = [(x, -u, g.H-y) for x, u, y in P]; n = [0., 0., 0.]
    for a, b in zip(q, q[1:]+q[:1]): n[0] += (a[1]-b[1])*(a[2]+b[2]); n[1] += (a[2]-b[2])*(a[0]+b[0]); n[2] += (a[0]-b[0])*(a[1]+b[1])
    l = math.sqrt(sum(v*v for v in n)); n = [v/l for v in n]; s = n[2] if buiten is None else n[0]*buiten[0]-n[1]*buiten[1]; n = n if s > 0 else [-v for v in n]
    v = [-n[2]*n[0], -n[2]*n[1], 1-n[2]*n[2]]; l = math.sqrt(sum(e*e for e in v)); v = [e/l for e in v]; u = [v[1]*n[2]-v[2]*n[1], v[2]*n[0]-v[0]*n[2], v[0]*n[1]-v[1]*n[0]]; return q[0], u, v, n


def opvlak(g, P, doe, buiten=None):
    """Teken op het vlak door P: `doe(q, f)` krijgt een eigen tekenblad en een functie die een punt (x, uit, y) naar dat blad omrekent."""
    o, u, v, n = stelsel(g, P, buiten); w = Bouw(); w.X = 9e3; f = lambda p: tuple(sum((e-a)*k for e, a, k in zip((p[0], -p[1], g.H-p[2]), o, as_))*z for as_, z in ((u, 1), (v, -1))); doe(Gevel(w, g.H, ''), f)
    g.b.d.append({'g': w.d, 'm': [round(e, 5) for r in range(3) for e in (u[r], -n[r], v[r], o[r]-g.H*v[r])]})


def omhoog(q, d): return rond(Polygon([(x, q.H-y) for x, y in d.exterior.coords[:-1]]))


def leien(q, v, b, h, vorm='recht', mat=LEI):
    """Leien in rijen in halfsteensverband op het vlak v: recht, rond of ruit; de onderkant ligt over de rij eronder."""
    x0, y0, x1, y1 = v.bounds; r = 0; y = y1
    while y > y0-h:
        for i in range(int((x1-x0)/b)+3):
            X = x0+(i-.5-(r % 2)/2)*b; e = .16
            s = box(X+e, y-h+.1, X+b-e, y) if vorm == 'recht' else Polygon([(X+e, y-h+.1), (X+b-e, y-h+.1), (X+b-e, y-b*.4), (X+b*.8, y-b*.12), (X+b/2, y), (X+b*.2, y-b*.12), (X+e, y-b*.4)]) if vorm == 'rond' else Polygon([(X+b/2, y), (X+b-e, y-h), (X+b/2, y-2*h), (X+e, y-h)])
            for d in delen(s.intersection(v)):
                if d.area > .5: z0, k = q.H-y, 1/(h if vorm != 'ruit' else 2*h); q.zet(mat, 0, round(-1.5-k*z0, 2), .2, omhoog(q, d), round(k, 5), 0, 1)
        y -= h; r += 1


def dakvlak(g, P, dik=2.4, mat=LOOD, dek=None, buiten=None):
    """Een plat dakvlak door de punten P (x, uit, y); `dek` = (breed, hoog, vorm) legt er leien op."""
    def doe(q, f):
        v = Polygon([f(p) for p in P]).buffer(0); q.vlak(v, 0, dik, mat); dek and leien(q, v, *dek)
    opvlak(g, P, doe, buiten)


def zadel(g, c, lijn, voor, achter, dik=2.4, mat=LOOD, dek=None):
    """Een zadeldak dat naar achteren doorloopt: `lijn` = [(halve breedte, y), ...] van de nok naar de voet, `voor` en `achter` als uitsprong."""
    for s in (1, -1):
        for (a, y), (b, z) in zip(lijn, lijn[1:]): dakvlak(g, [(c+s*a, voor, y), (c+s*b, voor, z), (c+s*b, achter, z), (c+s*a, achter, y)], dik, mat, dek)


def strook(weg, a, b, naar):
    """De strook tussen de afstanden a en b naast een lijn, aan de kant van het punt `naar`."""
    l = LineString(weg); d = [l.buffer(s*b, single_sided=True, join_style=2) for s in (1, -1)]; i = min((0, 1), key=lambda i: d[i].centroid.distance(Point(naar))); s = (1, -1)[i]; return d[i].difference(l.buffer(s*a, single_sided=True, join_style=2)) if a else d[i]


def ruitjes(g, v, b, h, uit, dik=.7, mat=LOOD):
    """Glas in lood met ruiten van b breed en h hoog."""
    v = v if hasattr(v, 'bounds') else box(*v); x0, y0, x1, y1 = v.bounds; n = int((x1-x0)/b+(y1-y0)/h)+2; w = (y1-y0)/h*b
    l = [LineString([(x0+i*b, y0), (x0+i*b+s*w, y1)]).buffer(dik/2, cap_style=2) for i in range(-n, 2*n) for s in (1, -1)]; staven(g, unary_union(l).intersection(v), uit, 1, mat)


def krulspits(g, x, uit, y0, y1, r=1.1, krullen=(), knoppen=()):
    """Een ijzeren piron: een stang van y0 naar y1, krullen (y, breed) en knoppen (y, straal)."""
    g.zet(STAAL, 6, round(x, 1), round(-uit, 1), [round(v, 1) for v in (0, g.H-y0, r, g.H-y0, r, g.H-(y0+y1)/2, r*.45, g.H-y1, 0, g.H-y1)])
    for y, b in krullen: beide(g, x, lambda: ijzer(g, [*pad(f'{x-r*.3},{y+b*.8} B{x-b*.2},{y+b*.1},{x-b*.35},{y-b*.35},{x-b*.72},{y-b*.35}'), *voluut(x-b*.72, y-b*.08, b*.27, -1, 90, .95, 12, .3)[1:]], .75, uit, .55))
    for y, k in knoppen: g.zet(STAAL, 6, round(x, 1), round(-uit, 1), [round(v, 1) for i in range(9) for v in (k*math.sin(math.pi*i/8), g.H-y-k*.8*math.cos(math.pi*i/8))])


def bal(g, x, uit, y, r, mat=LOOD, band=0):
    """Een holle bol op een as, met een band op halve hoogte."""
    q = [(r*math.sin(math.pi*i/14), -r*math.cos(math.pi*i/14)) for i in range(15)]; g.zet(mat, 6, round(x, 1), round(-uit, 1), [round(v, 1) for a, z in q for v in (a, g.H-y+z)])
    if band: g.draai(x, y+1.3, r*.6, [(0, 0), (0, r*.4+band-.6), (.6, r*.4+band), (2, r*.4+band), (2.6, r*.4+band-.6), (2.6, 0)], uit, mat=mat)


def hals(g, x, uit, punten, mat=LOOD, n=3):
    """Draaiwerk uit losse punten (straal, y) van onder naar boven; met n=1 blijven de hoeken scherp."""
    q = vloei([(g.H-y, r) for r, y in punten], n); g.zet(mat, 6, round(x, 1), round(-uit, 1), [round(v, 1) for v in (0, q[0][0], *[e for z, r in q for e in (max(0, r), z)], 0, q[-1][0])])


# ---- Figuren 1 tot en met 7 ----
def kapel_2(g, c):
    """Fig. 2: dakkapel met een overstekend spant, een driehoekig raam en een wolfseind met een loden piron."""
    L = [(0, 188), (25, 233), (58, 295), (82, 321)]; dakvlak(g, [(c-25, 37, 234), (c+25, 37, 234), (c, 0, 189)]); dakvlak(g, [(c, 0, 188), (c+25, 37, 233), (c+25, -44, 233), (c, -44, 188)]); dakvlak(g, [(c, 0, 188), (c-25, 37, 233), (c-25, -44, 233), (c, -44, 188)]); zadel(g, c, L[1:], 37, -44)
    hals(g, c, 0, [(11.6, 210), (8, 203), (5, 194), (3, 183), (2.2, 172), (2, 160)]); bal(g, c, 0, 157, 7); g.vlak((c-24.4, 232, c+24.4, 239), 37.6, -33.6, HOUT); g.lijst([(c-24, 236), (c+24, 236)], 'r1.4+1.4 r1.4+1', 37, 0, LOOD)
    for s in (1, -1): w = [(c+s*a, y) for a, y in L[1:]]; vl = box(c-90, 230, c+90, 323); g.vlak(strook(w, 0, 3, (c, 330)).intersection(vl), 38.6, -34, LOOD); g.vlak(strook(w, 3, 8.6, (c, 330)).intersection(vl), 37.6, -34, HOUT)
    been = Polygon([(c-64, 319), (c-22, 240), (c+22, 240), (c+64, 319)]).difference(Polygon([(c-47.5, 306.6), (c-17, 249), (c+17, 249), (c+47.5, 306.6)])); g.vlak(been, 28, -19, HOUT); g.vlak((c-13, 238.6, c+13, 244), 29.4, -20, HOUT); g.vlak((c-45, 316.6, c+45, 319), 29, -20, HOUT)
    gat = Polygon([(c-36, 301.4), (c-11, 252.4), (c+11, 252.4), (c+36, 301.4)]); g.vlak(Polygon([(c-64, 306), (c-14, 214), (c+14, 214), (c+64, 306)]), 0, 10, HOUT, [gat]); g.vlak((c-59, 305, c+59, 349.4), 0, 10, HOUT); ruit(g, gat, -5, 3.4, HOUT); rand_(g, [(c-43, 306), (c-13, 248), (c+13, 248), (c+43, 306)], 'r1+1.4 k2+1 r1', 0, 1, HOUT)
    for x in (c-54.5, c+54.5): stut(g, x-4.6, x+4.6, [(35, 311), (32, 315), (35, 318.6), (33.6, 321.6), (30.6, 320.6), (29, 323), (29, 330), (-9, 330)], -10, HOUT); stut(g, x-3, x+3, [(20, 330), (0, 349)], 6, HOUT); g.vlak((x-4.6, 330, x+4.6, 349.4), 1, 1, HOUT)


def kapel_5(g, c):
    """Fig. 5: dakkapel met een overstekende gevelspits op consoles, loden kilrollen en een bol als piron."""
    L = [(0, 184), (31, 234), (53, 269), (86, 304.6)]; dakvlak(g, [(c-31, 41, 235), (c+31, 41, 235), (c, -6, 184)]); [dakvlak(g, [(c, -6, 184), (c+s*31, 41, 234), (c+s*31, -62, 234), (c, -62, 184)]) for s in (1, -1)]; zadel(g, c, L[1:], 41, -62)
    hals(g, c, -6, [(12.6, 202), (9, 192), (6, 178), (4.4, 166), (3.6, 157)]); bal(g, c, -6, 148, 9, band=1.4); hals(g, c, -6, [(2.2, 141), (2, 132), (1, 124.6)]); g.vlak(cirkelboog(c, 184, 3, 200, -20, stap=20), -10, 62, LOOD)
    def rol_(q, f): [steel(q, [f((c+s*31, 41, 235)), f((c+s*8, 6, 197))], 4, 4, 1, 1, LOOD) for s in (1, -1)]
    opvlak(g, [(c-31, 41, 235), (c+31, 41, 235), (c, -6, 184)], rol_)
    g.vlak((c-31, 233, c+31, 237), 42, -37, LOOD)
    for s in (1, -1): w = [(c+s*a, y) for a, y in L[1:]]; vl = box(c-90, 233, c+90, 307); g.vlak(strook(w, 0, 3, (c, 330)).intersection(vl), 42.6, -38, LOOD); g.vlak(strook(w, 3, 9.6, (c, 330)).intersection(vl), 41.6, -38, HOUT);
    ster = lambda x, y, r: Polygon([(x+(r if i % 2 == 0 else r*.36)*math.sin(math.pi*i/4), y-(r if i % 2 == 0 else r*.36)*math.cos(math.pi*i/4)) for i in range(8)]); gaten = [Point(c-.6, 267).buffer(7.4, quad_segs=8), ster(c-.6, 249, 5), ster(c-.6, 284.6, 4.4), *[Point(c+s*25.4, 281.4).buffer(4.4, quad_segs=6) for s in (1, -1)]]
    veld = Polygon([(c-60, 293), (c-26, 238), (c+26, 238), (c+60, 293)]); g.vlak(veld, 28, -20, HOUT, gaten); kring(g, c-.6, 267, 7.4, 'r1.4+1.6 r1', 28, HOUT); [kring(g, c+s*25.4, 281.4, 4.4, 'r1.6+1.6', 28, HOUT) for s in (1, -1)]
    for s in (1, -1): g.vlak(LineString([(c+s*43, 291), (c+s*15.6, 246)]).buffer(1.5, cap_style=2), 30, -28, HOUT); g.vlak((c+s*15-.6, 243, c+s*15+.6, 291), 29, -28, HOUT)
    g.vlak((c-15, 241, c+15, 243), 29, -28, HOUT); g.vlak([(c-66, 303), (c-59, 291.4), (c+59, 291.4), (c+66, 303)], 30, -17, HOUT); g.vlak((c-39, 301, c+39, 303.6), 31.4, -29, HOUT)
    for s in (1, -1):
        x = c+s*51.6; g.vlak((x-7.4, 318, x+7.4, 420), 0, 14, HOUT); stut(g, x-7, x+7, [(35, 301), (32, 305), (35, 310), (34, 315.6), (31, 317.4), (29, 314), (26, 318.4)], 12, HOUT); g.vlak((x-7.4, 315, x+7.4, 319), 1, 12, HOUT); stut(g, x-4, x+4, [(24, 318.4), (23, 323), (20, 326), (16, 327.6), (15, 330), (10, 333), (6.4, 339), (5, 348), (0, 348)], 6, HOUT)
    [g.zet(HOUT, 1, round(c+s*57.4-1.2, 1), round(c+s*57.4+1.2, 1), [round(v, 1) for u, y in ((-13, 306), (-13, 420), (-62, 340), (-62, 306)) for v in (-u, g.H-y)]) for s in (1, -1)]
    g.vlak((c-58.8, 419.6, c+58.8, 442), 0, 14, HOUT); O = box(c-31, 329.6, c+31, 392.6); g.vlak(box(c-44.4, 300, c+44.4, 420).difference(O), -3, 11, HOUT); g.lijst([(c-41.4, 392), (c-41.4, 321), (c+41.4, 321), (c+41.4, 392)], 'r1.4+2 r3.6-1', -3, 0, HOUT); rand_(g, (c-36.4, 325, c+36.4, 398), 'r1+1.6 r4.4 r.8-1', -3, 1, HOUT); ruit(g, O, -8, 0); g.kroon(c-44.4, c+44.4, 420, 'r3+4 r1.4-1 h2.6-2.4', -3, links=0, rechts=0, diep=8, mat=HOUT); g.vlak((c-44.4, 398.6, c+44.4, 401.6), 0, 6, HOUT); g.vlak((c-44.4, 317.6, c+44.4, 320.6), 0, 6, HOUT)


def kapel_6(g, c):
    """Fig. 6: torentje op een punt in het dakvlak, met planken, twee ramen en een gezwenkte spits van ruitvormige leien."""
    K = [(3.4, 147), (15, 163), (27, 176), (40, 187)]                              # de gezwenkte lijn van de spits: (halve breedte, y)
    P = lambda i, s: (c+s*K[i][0], -3+K[i][0]*.03, K[i][1]); F = lambda i: (c, -3+K[i][0]*.73, K[i][1]); B = lambda i, s: (c+s*K[i][0], -52+(K[i][1]-137)*.53, K[i][1])
    for s in (1, -1):
        for i in range(3):
            dakvlak(g, [F(i), P(i, s), P(i+1, s), F(i+1)], 1.6, LEI, (7, 4.4, 'ruit')); dakvlak(g, [P(i, s), B(i, s), B(i+1, s)], 1.6, LEI, (7, 4.4, 'ruit')); dakvlak(g, [P(i, s), B(i+1, s), P(i+1, s)], 1.6, LEI, (7, 4.4, 'ruit'))
    g.zet(LOOD, 1, round(c-3.4, 1), round(c+3.4, 1), [round(v, 1) for u, y in ((-3, 147), (-3, 138), (-52, 138), (-47, 147)) for v in (-u, g.H-y)]); hals(g, c, -3, [(4.6, 150), (3.6, 143), (2.4, 126), (1.4, 104)]); bal(g, c, -3, 98, 5.2); g.zet(STAAL, 6, c, 3, [round(v, 1) for v in (0, g.H-94, .8, g.H-94, .4, g.H-80, 0, g.H-80)])
    plan(g, [(c-41, 2), (c, -27), (c+41, 2), (c+41, 26), (c-41, 26)], 190, 187, LOOD); l = math.hypot(31, 18)
    def wand(s):
        def doe(q, f):
            a, b, d, e = f((c+s*31, 0, 190)), f((c, 18, 190)), f((c, 18, 270)), f((c+s*31, 0, 240)); v = Polygon([a, b, d, e]); X = sorted((a[0], b[0])); m = lambda t: a[0]+(b[0]-a[0])*t/l; O = box(min(m(5.8), m(29)), a[1]+6, max(m(5.8), m(29)), a[1]+44); q.vlak(v, -1, 3, HOUT, [O]); y = a[1]
            while y < d[1]:
                [q.zet(HOUT, 0, round(-1.4-.12*(q.H-y-7), 2), .5, omhoog(q, p), .12, 0, 1) for p in delen(box(X[0], y+.2, X[1], y+7).intersection(v).difference(O)) if p.area > .5]; y += 7
            rand_(q, O, 'r1.4+1.4 r.6-1', .6, 0, HOUT); x0, y0, x1, y1 = O.bounds; t = 5.4; r = box(x0+(t if s < 0 else 0), y0, x1-(t if s > 0 else 0), y1); q.vlak(O.difference(r), -2, 3, HOUT); q.vlak(r, -4, 5, GLAS)
        opvlak(g, [(c+s*31, 0, 190), (c, 18, 190), (c, 18, 270), (c+s*31, 0, 240)], doe, (s*.5, 1))
        def zij(q, f):
            v = Polygon([f(p) for p in ((c+s*31, 0, 190), (c+s*31, 0, 240), (c+s*31, -26, 190))]); x0, y0, x1, y1 = v.bounds; q.vlak(v, -1, 3, HOUT); [q.zet(HOUT, 0, round(-1.4-.12*(q.H-y0-7*i-7), 2), .5, omhoog(q, p), .12, 0, 1) for i in range(8) for p in delen(box(x0, y0+7*i+.2, x1, y0+7*i+7).intersection(v)) if p.area > .5]
        opvlak(g, [(c+s*31, 0, 190), (c+s*31, 0, 240), (c+s*31, -26, 190)], zij, (s, 0))
    wand(1); wand(-1)


def fig_1_7(g):
    # 1: houten dakkapel met windveren, een gesneden topgevel en glas in lood.
    c = 93; zadel(g, c, [(0, 104), (50, 141)], 14, -40, 3, LEI)
    for s in (1, -1):
        w = [(c, 104), (c+s*50, 141)]; g.vlak(strook(w, 0, 3, (c, 170)).intersection(box(c-50, 90, c+50, 152)), 15, -11, HOUT); g.vlak(strook(w, 3, 9.4, (c, 170)).intersection(box(c-50, 90, c+50, 152)), 13.4, -10, HOUT); g.vlak(Polygon([(c+s*46.4, 140), (c+s*46.4, 137), (c+s*48, 135.6), (c+s*46.6, 131.6), (c+s*49.6, 129.4), (c+s*49.6, 150.6), (c+s*46.4, 148)]), 15.4, -11, HOUT)
        x = c+s*32; g.vlak((x-5, 160, x+5, 250), 4, 10, HOUT); g.vlak((x-5, 256, x+5, 271), 4, 10, HOUT); [g.vlak((x+d-.5, 163, x+d+.5, 246), 5, -3, HOUT) for d in (-2.6, 2.6)]
        for y0, y1, e in ((150, 160, 0), (250, 257, 0)): stut(g, x-4, x+4, [(12, y0), (12, y1-2), (9, y1)], 8, HOUT); g.vlak(Polygon([(c+s*36, y0), (c+s*41, y0), (c+s*45, (y0+y1)/2-1), (c+s*43, (y0+y1)/2+1.4), (c+s*40, y1), (c+s*36, y1)]), 6, 4, HOUT)
        g.vlak(Polygon([(c+s*5, 111), (c+s*36, 135), (c+s*36, 150), (c+s*5, 150)]), 3, 8, HOUT, [Polygon([(c+s*7, 121), (c+s*7, 146), (c+s*26, 146), (c+s*26, 136)])]); rand_(g, [(c+s*7, 121), (c+s*7, 146), (c+s*26, 146), (c+s*26, 136)], 'r1+1.6', 3, 0, HOUT); g.vlak(Polygon([(c+s*6, 119), (c+s*6, 147), (c+s*27, 147), (c+s*27, 135)]), -1, 5, HOUT); krul(g, c+s*14.6, 138.4, 5.6, -s, 90, 1.4, .34, uit=-1, mat=HOUT); steel(g, f'{c+s*20},137 B{c+s*19},130,{c+s*12},129,{c+s*9},124', 1.2, .8, -1, 1.3, HOUT); steel(g, f'{c+s*9},145 B{c+s*8},138,{c+s*9},132,{c+s*13},131', 1.2, .9, -1, 1.3, HOUT); bloemblad(g, c+s*21, 143, 6, 3.4, s*70, 1.6, -1, .6, HOUT)
        g.vlak((x-3.6, 137, x+3.6, 150), 5, 1, HOUT); O = (min(c+s*4.4, c+s*26), 163, max(c+s*4.4, c+s*26), 244); g.vlak(box(min(c+s*2.4, c+s*28), 160, max(c+s*2.4, c+s*28), 247), 0, 6, HOUT, [box(*O)]); g.vlak(box(*O).buffer(.4), -3, 5, GLAS); ruitjes(g, O, 10.8, 20.2, -2)
    g.vlak((c-4.4, 109, c+4.4, 150), 6, 8, HOUT); g.vlak((c-3, 160, c+3, 246), 4, 8, HOUT); g.vlak((c-37, 150, c+37, 160), 8, 8, HOUT); g.vlak((c-27, 245, c+27, 250), 3, 8, HOUT); g.vlak((c-37, 250, c+37, 257), 7, 8, HOUT); g.vlak((c-27, 256, c+27, 269), 1, 8, HOUT); g.vlak((c-27, 259.6, c+27, 262), 3, 1, HOUT)
    g.vlak(Polygon([(c, 85), (c+4, 89), (c+2, 97.4), (c+3.6, 98.4), (c+6, 95.6), (c+8, 99.4), (c+5, 101.4), (c+6, 108), (c-6, 108), (c-5, 101.4), (c-8, 99.4), (c-6, 95.6), (c-3.6, 98.4), (c-2, 97.4), (c-4, 89)]), 16, -11, HOUT)

    # 2: het aanzicht en de doorsnede.
    kapel_2(g, 181); hals(g, 333, -17, [(9, 192), (5.4, 182), (3, 172), (2.4, 158)]); bal(g, 333, -17, 153.5, 7)
    for v, mt, u in (('331,184 338,181.5 338,186 300,226 296,226 296,223', LOOD, 1), ('338,181.4 428,180.4 428,184.6 338,186', LOOD, 1), ('425,181 436,161 440,163 428,184.6 425,184.6', LOOD, 1), ('331,187 341,187 341,203 331,203', HOUT, 0), ('331,223.6 341,223.6 341,238 335,238 331,234', HOUT, 0), ('331,203 341,203 341,223.6 331,223.6', HOUT, -6), ('341,186 420,185 420,189 341,190', HOUT, -6), ('303,224.6 331,224.6 331,229.6 314,229.6 314,236 311,238.4 306,238 304,233', HOUT, 0), ('341,226.4 442,225.4 442,229.4 341,230.6', HOUT, 0), ('341,222.6 442,221.6 442,225 341,226', HOUT, -6), ('410,189 420,189 420,207 412.6,222 410,222', HOUT, -4), ('428,205 437,205 437,221.4 428,221.6', HOUT, 0), ('294.6,225.6 298.4,225.6 298.4,316 295.4,315', HOUT, 1), ('305,238 314,238 314,301 305,301', HOUT, -6), ('305.6,301 315,301 315,311 312,313 306,313', HOUT, 0),
                     ('298,310.6 354,310.6 354,322.6 304.6,322.6 302,320 300,323 298,320 301,315.6', HOUT, -6), ('315,323 333,343 333,323', HOUT, -7), ('333,235 336.4,237 336.4,297 333,299', HOUT, -4), ('335.6,238 344,235 344,246 341,246 339.6,242 335.6,242', HOUT, 0), ('337.4,242 338.6,242 338.6,296 337.4,296', GLAS, -1), ('330,300 336,295 340,296 343,290.6 344.6,302 340,305.6 330,303', HOUT, 0), ('333,304 343,304 343,357 333,357', HOUT, 0), ('343,307 357,306 357.4,316 343,317', HOUT, 1), ('357.4,311.6 372,311.6 375.4,314.4 373,316 357.4,316', HOUT, 0), ('354.6,316 358,316 358,373 354.6,373', HOUT, 0), ('334,357 354.6,357 354.6,376 334,376', HOUT, 1), ('332.6,343 332.6,350 307,396 303.6,394.4', LOOD, 1), ('333,356.6 333.6,361 314,396 311.6,395', HOUT, 0), ('357.6,372 358,378 349,391 400,391 400,394.6 344,394.6', HOUT, 1)): snit(g, v, '', mt, u, 34-abs(u))
    kring(g, 326.6, 330, 1, 'r1.4+1', 7, HOUT)

    # 3: driehoekig dakraam van lood met een rond venster en een ijzeren piron.
    c = 506; T = [(c-27.6, 222), (c, 141), (c+27.6, 222)]; [g.vlak(strook([(c, 141), (c+s*27.6, 222)], 0, 4, (c, 230)).intersection(box(0, 0, 2000, 222.6)), 0, 36, LOOD) for s in (1, -1)]; [g.vlak(strook([(c, 141), (c+s*27.6, 222)], a, e, (c, 230)).intersection(box(min(c, c+s*40), 0, max(c, c+s*40), 222.4)), u, 1, LOOD) for s in (1, -1) for a, e, u in ((0, 3, 5), (3, 6, 3.4))]
    rnd = Point(c+.6, 203).buffer(12, quad_segs=12); g.vlak([(c-21, 220), (c, 153), (c+21, 220)], -1, 10, HOUT, [rnd]); g.vlak((c-20, 217, c+20, 222), 1, 10, HOUT); kring(g, c+.6, 203, 12, 'r1.4+2 r1.4-.8', -1, HOUT); ruit(g, rnd, -5, 0); [g.vlak((c-w, y, c+w, y+1.8), .4, 2, HOUT) for w, y in ((7, 179.6), (8, 184.4))]; g.lijst([(c-20, 217), (c, 153), (c+20, 217)], 'r1+1 r1.4-1', -1, 0, HOUT)
    dakvlak(g, [(c-27.6, 4, 222), (c+27.6, 4, 222), (c+40, 16, 229.4), (c-40, 16, 229.4)]); [dakvlak(g, [(c+s*27.6, 4, 222), (c+s*40, 16, 229.4), (c+s*40, -36, 229.4), (c+s*27.6, -36, 222)]) for s in (1, -1)]; hals(g, c, 0, [(3.4, 149), (2.2, 141), (1.7, 131), (1.6, 116), (1, 104)]); krulspits(g, c, 0, 106, 80, 1, [(103, 9)], [(114.4, 2.8)]); g.draai(c, 129.4, 2, [(0, 0), (1.6, 4), (2.4, 4), (2.8, 0)], 0, mat=LOOD)

    # 4: dakvenster met een geribde koepel, consoles onder de kroonlijst en een boog met lobben.
    c = 477; D = -33; g.kroon(c-32, c+32, 386, 'r1.6+1.6 r1.4-.6 r1.4+1 r5.6-1 r7+0 r2+6 k3.6+5 r2+1.6 r1+1 o2.4+2 r1', 0, links=2, rechts=2, diep=66, mat=HOUT); g.vlak((c-32, 360, c+32, 387), -1, 60, HOUT)
    for i in range(7): x = c-30.4+10.13*i; stut(g, x-1.7, x+1.7, [(6, 369), (6, 372), (3, 375.6), (1.6, 376)], 1, HOUT)
    R = [(47, 361.4), (39, 356.4), (34, 352), (32.4, 343), (32, 332), (30, 321), (25.6, 312.6), (18, 306.4), (9, 302), (4.6, 298), (2.8, 291), (2, 275), (1.4, 260)]; q = vloei([(g.H-y, r) for r, y in R], 3); g.zet(LOOD, 6, c, -D, [round(v, 1) for v in (0, q[0][0], *[e for z, r in q for e in (r, z)], 0, q[-1][0])])
    for k in range(-4, 4):
        a = 22.5*k+11.25; draai_om(g.b, g.H, c, -D, -a, lambda w: w.zet(LOOD, 1, -1.1, 1.1, rond(Polygon([(-r-.9, z) for z, r in q if r > 5 and r < 41]+[(-r+1, z) for z, r in q[::-1] if r > 5 and r < 41]).buffer(0))), '')
    [g.zet(LOOD, 6, c, -D, [round(v, 1) for v in (r-1, g.H-y-.5, r+.5, g.H-y-.5, r+.5, g.H-y+.5, r-1, g.H-y+.5)]) for r, y in ((32.5, 344), (31.4, 327.4), (28.7, 319.4))]; bal(g, c, D, 253.6, 5, band=.8); g.zet(STAAL, 6, c, -D, [round(v, 1) for v in (0, g.H-249, .7, g.H-249, .4, g.H-232, 0, g.H-232)])
    O = poort(c-18.6, c+18.6, 456, 408, 389.6); g.vlak((c-32, 386, c+32, 456), 0, 8, HOUT, [O]); [g.vlak((min(c+s*31, c+s*32), 386, max(c+s*31, c+s*32), 456), 0, 60, HOUT) for s in (1, -1)]; ruit(g, O, -5, 0); g.lijst(cirkelboog(c, 408, 18.6, 180, 0, stap=9), 'r1+2 r2.6-.6 r1+.6', 0, 0, HOUT)
    for i in range(9): a = math.radians(170-20*i); g.vlak(Point(c+18.4*math.cos(a), 408-18.4*math.sin(a)).buffer(1.9, quad_segs=4), .6, 2, HOUT)
    wigsteen(g, (c-2.6, c+2.6), (c-1.8, c+1.8), [(5, 385.6), (5, 387), (3.6, 392)], 1, HOUT)
    def stijl():
        g.kroon(c-23, c-16.6, 415, 'r1.4+1 r3-1 k1.6+1.8 r1.6+.4', 1, links=0, rechts=2, mat=HOUT, diep=1); g.vlak((c-22.4, 408, c-18, 455), 1.6, 1, HOUT); g.vlak((c-31.6, 396, c-22.6, 450), 3, 1, HOUT); g.vlak((c-29.4, 398, c-24.8, 448), 3.8, 1, HOUT); g.kroon(c-31.6, c-22.6, 455.4, 'r2+3 k1.4-1 r1 k1.6-1.4', 3, links=2, rechts=2, diep=1, mat=HOUT); g.kroon(c-31.6, c-22.6, 397, 'k1.4+1 r1', 3, links=2, rechts=2, diep=1, mat=HOUT); [bloemblad(g, c-27.1+a, 395, 8.4, 3.4, a*4, 2.4, 3, .9, HOUT) for a in (-3.4, 0, 3.4)]; g.kroon(c-31.6, c-22.6, 388.4, 'h1.4+2 r1.2', 3, links=2, rechts=2, diep=1, mat=HOUT)
    beide(g, c, stijl); g.vlak((c-33, 455, c+33, 463.4), 1, 60, HOUT); g.kroon(c-33, c+33, 463.4, 'r5+1 r1+1 r1.4+1 h1.4-1', 1, links=2, rechts=2, diep=60, mat=HOUT)

    # 5: zijaanzicht, vooraanzicht en doorsnede.
    kapel_5(g, 743); draai_om(g.b, g.H-3, 599, 10, -90, lambda q: kapel_5(q, 0), ''); snit(g, '536,338 600,441 612,461 679,508 677,511 610,464 598,443.6 533.6,340', '', LEI, 12, 32)
    hals(g, 887, -17, [(9, 186), (5, 180), (4, 168), (3.6, 153)]); bal(g, 887, -17, 145, 9, band=1.4); hals(g, 887, -17, [(2.2, 138), (2, 130), (1, 121.4)]); steel(g, [(840, 227), (870, 199)], 3.8, 3.8, -6, 1, LOOD)
    for v, mt, u in (('886,181 894,182 956,181.4 957,186.6 891,187 844,232.6 840,232 841,227 872,200 876,192', LOOD, 1), ('890,187.4 957,187 957,190.6 889,191', HOUT, -6), ('887,191 889,193 862,218 859,216', HOUT, -6), ('881.6,196 886,192 891.6,192 891.6,219 881.6,219', HOUT, 0), ('942.4,191 953,191 953,217.4 942.4,217.4', HOUT, 0), ('882.6,219 891.6,219 891.6,287 882.6,287', HOUT, -6), ('943,217.4 953,217.4 953,287 943,287', HOUT, -6), ('882,287 892,287 892,300 882,300', HOUT, 0), ('942.4,287 953,287 953,300 942.4,300', HOUT, 0), ('848,228 857,228 860,224 864,224 864,240 853,240 853,234 848,233', HOUT, 0), ('853,240 861,240 861,257.4 853,257.4', HOUT, 0), ('861,240 864,240 864,288 861,288', HOUT, -3), ('853,269 861,269 861,288 853,288', HOUT, 0), ('852.6,288 864,288 864,301 852.6,301', HOUT, 1), ('839.6,232 843,232 843,304 840,304', HOUT, 1), ('864,291.6 882,291.6 882,296 864,296', HOUT, 0),
                     ('846,299 881,299 881,317 854.6,317 852,312.6 850,316 846.4,315.6 846,309 849,304', HOUT, -6), ('857,317.4 881,317.4 881,346 876,346 875,339 871,333 865,330 864.6,327 859,324', HOUT, -7), ('881,300 897,300 897,317 881,317', HOUT, 1), ('892,298 960,297.4 960,300.4 897,301', HOUT, -5), ('897,304 960,303 960,307.4 897,308.4', HOUT, 0), ('889.6,317.4 900,316 900,328 896.6,330 889.6,322', HOUT, 0), ('882,317.4 889.6,317.4 889.6,394 882,398', HOUT, -6), ('893.4,328 894.8,328 894.8,393 893.4,393', GLAS, -1), ('897,330 900,328 900,392 897,392', HOUT, -5), ('881,398.4 888,395 892,391 900,390.6 900,401 888,401', HOUT, 0), ('888,401 897,401 897,416 881,416 881,411 886,408', HOUT, 1), ('897.4,404 912,404 915.6,408 915.6,411 897.4,411', HOUT, 0), ('897.4,411.4 929,411.4 929,413.6 932.6,414 932,417 897.4,417', HOUT, 1), ('881,416.4 897,416.4 897,441 881,441', HOUT, 0), ('907.4,417.4 927.6,417.4 927.6,441 907.4,441', HOUT, 0), ('881,441 886,441 876,461 808,505 805.4,502 872.6,457.6', LEI, 1), ('924,441 928,441 911.6,470.6 908,469', HOUT, 1), ('880.6,452 882,450 881.4,459 876,467 817.4,508 816,506 874,464.6', HOUT, -1)): snit(g, v, '', mt, u, 34-abs(u))

    # 6: het torentje van voren en van opzij, met het dakvlak waar het op staat.
    kapel_6(g, 672); draai_om(g.b, g.H+1.4, 803, 4, -90, lambda q: kapel_6(q, 0), ''); snit(g, '746,130 831,287 828.4,288.4 743.4,131.4', '', LEI, 8, 24)

    # 7: klein gotisch dakvenster met een drielob en een ijzeren piron.
    c = 985; zadel(g, c, [(0, 138), (25, 197)], 7, -34, 3, LEI); [g.vlak(strook([(c, 138), (c+s*25, 197)], a, e, (c, 230)).intersection(box(min(c, c+s*30), 130, max(c, c+s*30), 199)), u, 1-6, HOUT) for s in (1, -1) for a, e, u in ((0, 2.4, 8.6), (2.4, 5.6, 7.4))]
    drie = lambda y, w, onder, a=12: Polygon([(c-w, onder), (c-w, y+a+4), *pad(f'{c-w},{y+a+4} B{c-w+1},{y+a},{c-w*.6},{y+a+1},{c-w*.55},{y+a-3} B{c-w*.6},{y+5},{c-w*.4},{y+2},{c},{y}')[1:], *[(2*c-x, z) for x, z in pad(f'{c-w},{y+a+4} B{c-w+1},{y+a},{c-w*.6},{y+a+1},{c-w*.55},{y+a-3} B{c-w*.6},{y+5},{c-w*.4},{y+2},{c},{y}')[::-1][1:]], (c+w, onder)]).buffer(0)
    O = drie(162, 12.4, 250.6, 14); g.vlak([(c-18.6, 257), (c-18.6, 188), (c, 145), (c+18.6, 188), (c+18.6, 257)], 0, 30, HOUT, [O]); g.vlak(O.buffer(.5), -12, 14, GLAS); g.vlak(box(c-13, 188, c+13, 196), -1, 6, HOUT); vul = box(c-13, 195, c+13, 216).difference(drie(201, 12.4, 220, 10)); g.vlak(vul, -2, 5, HOUT); rand_(g, O, 'r1.2+1.2', 0, 0, HOUT)
    hals(g, c, 0, [(3, 147), (2, 138), (1.5, 128), (2.4, 109), (1, 104)]); krulspits(g, c, 0, 108, 80, 1, [(98, 13)], [(122.6, 3)])


# ---- Figuren 8 tot en met 17 ----
def kruisbloem(g, x, uit, y0, y1, w, mat=N):
    """Een gotische kruisbloem of lelie: een kraag, een steel, twee kransen van bladeren en een spitse punt."""
    h = y0-y1; Y = lambda t: y0-h*t; hals(g, x, uit, [(w*.3, y0), (w*.25, Y(.06)), (w*.5, Y(.1)), (w*.5, Y(.12)), (w*.2, Y(.18)), (w*.13, Y(.34)), (w*.2, Y(.42)), (w*.12, Y(.5)), (w*.17, Y(.62)), (w*.11, Y(.72)), (w*.02, Y(1))], mat)
    for t, b, d in ((.4, .52, .19), (.66, .4, .12)):
        def blad_van(q): steel(q, f'0,{Y(t-.12)} B{w*.02},{Y(t+.02)},{w*b*.4},{Y(t+.05)},{w*b*.72},{Y(t+.03)} B{w*b},{Y(t+.02)},{w*b},{Y(t-.05)},{w*b*.74},{Y(t-.05)}', w*d*.62, w*d*.4, 0, 1.2, mat)
        for a in (0, 90, 180, 270): draai_om(g.b, g.H, x, -uit, a, blad_van, '')


def fig_8_12(g):
    # 8: gotisch dakvenster van bergsteen in een leien dak met een hoekkeper.
    c = 177.5; hd = lambda y: -4-(623-y)*.5
    kp = lambda y: 133+(y-423)*.595; [dakvlak(g, [(a, hd(y0), y0), (b(y0), hd(y0), y0), (b(y1), hd(y1), y1), (a, hd(y1), y1)], 3, LEI, (12.2, 6.2, 'recht')) for a, b, y0, y1 in ((100, lambda y: 131, 422.6, 623), (131, kp, 422.6, 565), (225, kp, 578, 623))]; [dakvlak(g, [(a, -4, 623), (b, -4, 623), (e, 9, 633), (a, 9, 633)], 3, LEI, (12.2, 4, 'recht')) for a, b, e in ((100, 131, 131), (225, 252, 269))]; [(g.vlak((a, 623, b, 646), -5, 16), g.kroon(a, b+1, 645, 'r3+2 r1.6-1 h4+4 r1.4+1 r2.4+1', 1, links=0, rechts=r, diep=14), g.vlak((a, 645, b+1.6, 670), 0, 16)) for a, b, r in ((100, 131, 0), (225, 262, 2))]; g.vlak((149, 574, 207, 664), -13, 14, HOUT); g.vlak((100, 669.6, 281.6, 673.4), 9, 16); g.vlak((100, 673.4, 279, 686), 6, 16)
    lijf = Polygon([(130, 669.6), (130, 558), (139, 558), (c, 487), (217, 558), (226, 558), (226, 669.6)]); boog = spits(145, 210.4, 669.6, 572, 532); klaver = unary_union([Point(c-.4+6.6*math.sin(a), 517+6.6*-math.cos(a)).buffer(6, quad_segs=7) for a in (0, 2.1, -2.1)]); g.vlak(lijf, 10, 20, N, [boog, klaver]); g.vlak(boog.buffer(.6), 0, 20, N, [box(150, 574, 206, 663.6)]); g.vlak(klaver.buffer(.6), 4, 1); [g.vlak(klaver.buffer(b).difference(klaver.buffer(a) if a else klaver), u, 1, klein=1) for a, b, u in ((0, 1.5, 11.8), (1.5, 2.3, 11.2), (2.3, 3, 10.6))]
    B_ = [q for q in boog.exterior.coords[:-1]]; i = max(range(len(B_)), key=lambda k: B_[k][1]-B_[k][0]*.01); B_ = B_[i:]+B_[:i]; B_ = B_ if B_[1][1] < 660 else [B_[0]]+B_[1:][::-1]; g.lijst([(x, min(y, 649)) for x, y in B_], 'r1+1.4 k1.6+1 r1.4-1 r1', 10, 0); g.lijst([(x, min(y, 649)) for x, y in B_][::-1], 'r1-1 h3.4-5 r1-1.6', 10, 0)
    for x0, x1 in ((152, 176), (180, 204.4)):
        g.vlak((x0, 584, x1, 656), -9, 2, HOUT); [g.zet(HOUT, 1, x0, round(x1, 1), [round(v, 1) for u, y in ((-2, y_+3.4), (-7, y_), (-8.4, y_+.6), (-3.4, y_+4)) for v in (-u, g.H-y)]) for y_ in [577+3.6*k for k in range(22)]]
    O2 = [Polygon([(x0, 656), (x0, 585), (x0+4, 581), (x0+4, 578), (x1-4, 578), (x1-4, 581), (x1, 585), (x1, 656)]) for x0, x1 in ((152, 176), (180, 204.4))]; g.vlak((149, 574, 207, 663.6), -1.4, 6, HOUT, O2); g.vlak((176.6, 584, 179.4, 662), 1, 1, HOUT); g.vlak((150, 656.6, 206, 663.6), 1, 2, HOUT)
    g.lijst([(138, 558), (c, 486), (218, 558)], 'r2+5 r6 k2-2', 10, 0); g.vlak([(134, 558), (c-4.6, 478), (c+4.6, 478), (221, 558), (217.6, 558), (c, 487.6), (138.6, 558)], 14, 20)
    def zij(s):
        x = c+s*41.8; g.vlak((min(c+s*39.6, c+s*51.4), 532, max(c+s*39.6, c+s*51.4), 557), 13, 20); g.kroon(min(c+s*40, c+s*50), max(c+s*40, c+s*50), 561.4, 'k3+3 r1.6+.4', 10, links=1, rechts=1, diep=18); g.zet(N, 1, *sorted((round(c+s*40, 1), round(c+s*51.4, 1))), [round(v, 1) for u, y in ((13, 532), (-18, 526), (-18, 532)) for v in (-u, g.H-y)])
        g.vlak((x-4.6, 499, x+4.6, 547), 17, -7); g.vlak((x-4.8, 482, x+4.8, 497.6), 17.4, -7); g.kroon(x-4.6, x+4.6, 500.6, 'k1.4+1.4 r1.6', 17, links=2, rechts=2, diep=-7); g.vlak([(x-4.6, 547), (x+4.6, 547), (x+3, 550), (x-3, 550)], 16, -7); kruisbloem(g, x, 12.4, 485, 449, 15)
        kap = box(min(c+s*11, c+s*37.6), 490, max(c+s*11, c+s*37.6), 496.4).difference(Polygon([(134, 558), (c-4.6, 478), (c+4.6, 478), (221, 558)])); g.vlak(kap, 7, 2); drie = Polygon([(c+s*12, 496), (c+s*37.4, 496), (c+s*37.4, 540)]).difference(Polygon([(134, 558), (c-4.6, 478), (c+4.6, 478), (221, 558)])); og = spits(c+s*27-6.6, c+s*27+6.6, 545, 508, 498.6); og2 = og.intersection(Polygon([(c+s*18, 497), (c+s*36, 497), (c+s*36, 530)])); [g.vlak(d, 4, 1) for d in delen(drie.difference(og2))]; g.lijst([(c+s*27-6.6, 509), (c+s*27-4, 502), (c+s*27, 498.8), (c+s*27+4, 502), (c+s*27+6.6, 509)], 'r1+1', 4, 0)
    zij(1); zij(-1); kruisbloem(g, c-1, 12, 484, 421, 23)

    # 9: torentje met een leien spits en gedraaide hoekstijlen.
    c = 302; D = -23; V = lambda r, f, y: [(c+f, D+r, y), (c+r, D+f, y), (c+r, D-f, y), (c+f, D-r, y), (c-f, D-r, y), (c-r, D-f, y), (c-r, D+f, y), (c-f, D+r, y)]
    lagen_ = [V(2.6, 1.8, 484), V(9.4, 6.4, 508), V(19.4, 14.4, 541), V(27, 22, 547)]
    for a, b in zip(lagen_, lagen_[1:]):
        for i in range(8): j = (i+1) % 8; dakvlak(g, [a[i], b[i], b[j], a[j]], 1.6, LEI, (4.4, 3.4, 'recht')) if i in (0, 1, 5, 6, 7) else dakvlak(g, [a[i], b[i], b[j], a[j]], 1.6, LEI)
    plan(g, [(x, -u) for x, u, _ in V(26, 21, 0)], 549, 546.6, LOOD); g.vlak((c-23, 548, c+23, 553.6), 0, 46, HOUT); g.kroon(c-23, c+23, 553.6, 'k2+1.4 r2.4+.6', 0, links=2, rechts=2, diep=46, mat=HOUT); hals(g, c, D, [(3, 486), (1.8, 478), (1.4, 466)]); bal(g, c, D, 463, 3.4); krulspits(g, c, D, 460, 437, 1, [(450, 8.6)], [(457, 1.4)])
    g.vlak((c-23.4, 596, c+23.4, 601), 0, 46, HOUT); O = box(292.4, 555.4, 312.4, 594.6); g.vlak(box(290, 553, 315, 596.4).difference(O), -3, 6, HOUT); ruit(g, O, -5, 0); rand_(g, O, 'r1+1', -3, 0, HOUT); g.vlak((282, 553, 322, 596), -8, 42, HOUT, [box(291, 554, 314, 595.6)])
    for x in (286, 319):
        for u in (-4.6, -41): g.draai(x, 596, 4.2, 'r1.4 h6-1.6 k5+1.6 r1-1.6 r1.4+1 r1-1 t6+1.4 r1-1 r1.4+1.4 r.6-1.4 h6-1.6 k6+3 r1.4-1', u, 560, mat=HOUT); g.vlak((x-4.4, 553, x+4.4, 560), u+4.4, 4.4-u, HOUT)

    # 10: trapgevel van baksteen met natuurstenen afdekkingen en een ezelsrugboog.
    c = 417; m = Muur(g, (357, 471, 478, 668), 46, 13, BAK); tr = unary_union([box(405.4, 471, 427.4, 500), box(390, 492.8, 443.6, 520), box(373.6, 515.6, 460.4, 545), box(357, 538.4, 478, 560), box(366, 571, 470, 668)]); m.gat.append(box(350, 460, 490, 670).difference(tr)); O = box(391.6, 560, 446, 684); lat = box(380, 544, 454, 560); m.gat += [O, lat]; m.klaar(16)
    for a, e, y0, y1 in ((403.4, 429, 464, 471.4), (388, 406, 485, 493.4), (427.4, 445.6, 485, 493.4), (371.4, 390.4, 508, 516), (443.4, 462.4, 508, 516), (355.4, 374, 530.4, 539), (460, 479.6, 530.4, 539)): g.vlak((a, y0, e, y1-2.6), 3, 18); g.vlak((a, y1-2.8, e, y1), 1.6, 17); g.zet(N, 1, a, e, [round(v, 1) for u, y in ((3, y0), (-18, y0), (-18, y0-2)) for v in (-u, g.H-y)])
    g.vlak(lat, 1, 16); H_ = pad('382.6,570.4 382.6,561 V392,551.6 408,551.6 B414,551.6,416,549,417,544'); H_ = [*H_, *[(2*c-x, y) for x, y in H_[::-1][1:]]]; 
    for s in (1, -1): q = [(c+s*(a), y) for a, y in ((60, 560), (60, 563), (58.6, 567.4), (55, 570), (53, 571.4), (25.6, 571.4), (25.6, 560))]; g.vlak(q, 1.4, 16)
    g.lijst(H_, 'r1.2+3 r1.6+1 k1.8-1.6 r1-1', 1.4, 0)
    venster_(g, None, (391.6, 560, 446, 673), [(397, 565, 415, 591), (420, 565, 440.6, 591), (397, 596, 415, 669), (420, 596, 440.6, 669)], -8); g.vlak((391.6, 672.6, 446, 679.4), -4, 14); g.vlak((391.6, 679.4, 446, 684), -1, 14); [g.vlak((a, 668, e, 684), 2, 16) for a, e in ((364.6, 391.6), (446, 472))]
    g.vlak(unary_union([box(414, 498, 418.4, 529), LineString(pad('409,531 B408,526,412,524,416,528')).buffer(1.6), LineString(pad('410,514 B411,510,414,511,418,511 422,508')).buffer(1.4), LineString(pad('412,501 B416,501,418,496,424,498')).buffer(1.6)]), 2.4, -1, STAAL, klein=.5); g.vlak((418.4, 491, 419.8, 536), 3, -1, STAAL, klein=.5); bol(g, 419.2, 491.4, 1.7, 1.7, hoog=2, uit=2.4, mat=STAAL); bol(g, 418.6, 536, 1.7, 1.7, hoog=2, uit=2.4, mat=STAAL)

    # 11: driehoekig dakvenstertje op twee stijlen met een drielob.
    c = 531.5; zadel(g, c, [(0, 485), (27, 548)], 6, -34, 3, LEI); [g.vlak(strook([(c, 485), (c+s*27, 548)], a, e, (c, 600)).intersection(box(min(c, c+s*30), 480, max(c, c+s*30), 548.6)), u, -5, HOUT) for s in (1, -1) for a, e, u in ((0, 2.4, 7.6), (2.4, 6, 6.4))]
    half = pad(f'{c-12},543 {c-12},540 B{c-11},534,{c-6},536,{c-4.6},532 B{c-7},526,{c-3.4},523,{c},521.6'); O = Polygon([*half, *[(2*c-x, y) for x, y in half[::-1][1:]]]).buffer(0); g.vlak([(c-20, 549), (c-20, 544), (c, 496), (c+20, 544), (c+20, 549)], 0, 30, HOUT, [O]); g.vlak(O.buffer(.5), -4, 6, ZWART); rand_(g, O.simplify(.15), 'r1.2+1.4', 0, 0, HOUT); g.knop(c, 514, 1.8, 'k1+1 r.8', 0, HOUT); g.vlak((c-20.4, 543.4, c+20.4, 549), 3, 30, HOUT)
    for x in (c-16.6, c+16.6): g.vlak((x-3.8, 549, x+3.8, 571), 1, 6, HOUT); g.kroon(x-3.8, x+3.8, 557, 'k1.4+1 r2 r1+1', 1, links=2, rechts=2, diep=6, mat=HOUT); g.vlak((x-4, 568, x+4, 571), 1.6, 6, HOUT)
    hals(g, c, 0, [(2.8, 492), (2, 484), (1.4, 472)]); bal(g, c, 0, 468.6, 3); krulspits(g, c, 0, 466, 440, .9, [(456, 8)], [(464, 1.2)])

    # 12: bergstenen dakvenster met een uurwerk onder een puntgevel en drie lelies.
    c = 626.6; cx, cy = 627, 690; nis = unary_union([box(595.4, 720, 662.6, 828), Point(cx, cy).buffer(30.4, quad_segs=14), box(cx-30.4, 690, cx+30.4, 721)]); onder = [(555.4, 842), (555.4, 830), *pad('555.4,830 B561,824,562,814,562.4,803 568,797')[1:], (568, 786), (572, 786), (572, 720)]
    g.vlak([*onder, *[(2*c-x, y) for x, y in onder[::-1]]], 0, 20, N, [nis]); g.vlak([(560, 722), (560, 677), (577, 677), (c, 613), (676, 677), (693.4, 677), (693.4, 722)], 4, 20, N, [nis]); [g.vlak([(c+s*66, 701), (c+s*66, 700.4), (c+s*70.4, 700.4), (c+s*70.4, 714), (c+s*64, 714), (c+s*61, 718), (c+s*60, 722), (c+s*38, 722), (c+s*38, 700.4)], 8, 20) for s in (1, -1)]
    g.vlak(nis.buffer(.6), -12, 22); [voeglijn(g, p, q, u, .8) for p, q, u in (((612, 633), (639, 633), 4), ((572, 751), (595, 751), 0), ((663, 751), (681, 751), 0), ((569, 786), (595, 786), 0), ((663, 786), (684, 786), 0))]
    g.lijst([(577, 677), (c, 613.4), (676, 677)], 'r1.4+4 r7.6+1 k3+2 r2', 4, 0); [voeglijn(g, (c+s*15, 633), (c+s*24, 624.6), 9, .8) for s in (1, -1)]
    for s in (1, -1): x = c+s*60.6; g.vlak((x-8.6, 663, x+8.6, 677.4), 8, 20); g.kroon(x-7.6, x+7.6, 679, 'k2+1.6 r1', 7, links=2, rechts=2, diep=20); g.vlak((x-6, 658, x+6, 664), 6, 20); kruisbloem(g, x, 0, 662, 592 if s < 0 else 587, 22)
    g.vlak([(c-9, 604), (c-5, 592), (c+5, 592), (c+9, 604), (c, 614)], 8, 5); kruisbloem(g, c-.8, 0, 598, 528, 24)
    g.boog(cx, cy, 30.4, 'r1.4+2 r3.4-1.4 r1.2+1.4', 4, 180, 0); [g.vlak((min(cx+s*30.4, cx+s*36.4), 690, max(cx+s*30.4, cx+s*36.4), 706), 5, 1) for s in (1, -1)]; [g.vlak(Polygon(wig(cx, cy, 31.6, 35, a, 2.2, 2.4)), 6, 1) for a in range(-84, 85, 14)]; [g.vlak((min(cx+s*31.4, cx+s*35), 694+7*i, max(cx+s*31.4, cx+s*35), 698.6+7*i), 6, 1) for s in (1, -1) for i in range(2)]
    kring(g, cx, cy, 26.4, 'r1.4+2 k1.4-1', -8, N, 4); g.vlak(Point(cx, cy).buffer(26.6, quad_segs=14), -9, 4, WIT); kring(g, cx, cy, 13.4, 'r1.6+1', -9, ZWART); kring(g, cx, cy, 19.4, 'r.6+.6', -9, ZWART); [g.vlak(Polygon(wig(cx, cy, 20, 26, 30*i, 1.4, 1.8)), -8.2, 9, ZWART, klein=.5) for i in range(12)]
    for a, l, w in ((-62, 19, 1.1), (207, 18, 1.4)): t = math.radians(a); g.vlak(LineString([(cx-4*math.sin(t), cy+4*math.cos(t)), (cx+l*math.sin(t), cy-l*math.cos(t))]).buffer(w*.7), -7, 8, ZWART, klein=.5); g.knop(cx+6*math.sin(t), cy-6*math.cos(t), 1.9, 'k1+.8 r.4', -7, ZWART)
    g.knop(cx, cy, 2.8, 'k1+1 r.8', -6.6, ZWART); g.vlak([(602, 828), (602, 740), (602, 721), (610, 712), (644, 712), (652, 721), (656, 728), (656, 828)], -9, 10, N, L2 := [Polygon([(x0, 806), (x0, 742), (x0+1, 738.6), (x0+4, 736), (x0+4, 730), (x1-4, 730), (x1-4, 736), (x1-1, 738.6), (x1, 742), (x1, 806)]) for x0, x1 in ((602.6, 626), (631.4, 655))]); g.vlak((595.4, 821, 662.6, 828), -2, 12)
    for x0, x1 in ((602.6, 626), (631.4, 655)):
        g.vlak((x0, 730, x1, 806), -14, 15, HOUT); g.vlak((x0, 797, x1, 806.4), -11, 12); [g.zet(HOUT, 1, round(x0, 1), round(x1, 1), [round(v, 1) for u, y in ((-10, y_+3.6), (-14, y_), (-14, y_+3.6)) for v in (-u, g.H-y)]) for y_ in [737+4*k for k in range(15)]]; [g.zet(HOUT, 1, round(x0+4.6, 1), round(x1-4.6, 1), [round(v, 1) for u, y in ((-10, y_+3.6), (-14, y_), (-14, y_+3.6)) for v in (-u, g.H-y)]) for y_ in (729, 733)]
    for s in (1, -1): x = c+s*51; g.kapiteel('korinthisch', x, 738.6, 723, 3.6, -1); g.schacht(x, 779, 738, 3.9, 3.6, -1); g.draai(x, 787, 5.6, 'r2 t2-.4 r1-1 t2-.4', -1, 778.4)


def kapel_16(g, c, w, stijlen_, top, ends, half):
    """Fig. 16 en 17: een kapelfront met een segmentvormige kroonlijst, een consoletje als sluitsteen en gegroefde stijlen."""
    yk = 709.4; Y = 716.4; x0, x1 = c-w, c+w; vakken = [box(a, Y, b, 784.6) for a, b in zip([c+p+5.4 for p in stijlen_], [c+p-5.4 for p in stijlen_[1:]])]; g.vlak((x0, 700, x1, 799), 0, 14, N, vakken)
    R_ = lambda y0: ((half)**2+(yk-6-y0)**2)/(2*(yk-6-y0)); veld = Polygon([(c-half, yk), *cirkelboog(c, top+7+R_(top+7), R_(top+7), 90+math.degrees(math.asin(half/R_(top+7))), 90-math.degrees(math.asin(half/R_(top+7))), stap=2.5), (c+half, yk)]); g.vlak(veld, 1, 14)
    a = math.degrees(math.asin(min(1, half/R_(top+7)))); g.boog(c, top+7+R_(top+7), R_(top+7), 'k1.6+2 r1+1 r2+1 h2+2 r1.4', 1, 90+a, 90-a)
    for s in (1, -1):
        p = veld.intersection(box(min(c+s*9, c+s*(half-7)), 0, max(c+s*9, c+s*(half-7)), yk-2)).buffer(-3.4, join_style=2); p = max(delen(p), key=lambda d: d.area); half > 45 and rand_(g, p, 'r1+1.4', 1, 0); g.vlak(p, 1.6, 1); X0, Y0, X1, Y1 = p.bounds; n = max(3, int((X1-X0)/8)); g.samen(lambda: [bloemblad(g, X0+(X1-X0)*(i+.5)/n, Y1-1, max(3.4, (Y1-1-min(y for x, y in p.exterior.coords if abs(x-(X0+(X1-X0)*(i+.5)/n)) < 9))*.8), 4.6, k, 1.8, 1.6, .7) for i in range(n) for k in (-36, 0, 36)]); krul(g, c+s*(half-1), top+5.6 if half < 45 else top+13, 3.2, s, 90, 1.4, .34, uit=3); steel(g, [(c+s*(half-3.6), yk-13), (c+s*(half-2), yk-8)], 1.1, 1.3, 3)
    g.kroon(c-w+1, c+w-1, yk+7, 'r5.4+2 r1+1 k1.6+1.6', 1, links=2, rechts=2, diep=14); beide(g, c, lambda: g.kroon(c-w-3, c-half+6, yk-1.4, 'k1.6+2 r1+1 o2+2 r1', 2, links=2, rechts=2, diep=14))
    wigsteen(g, (c-6.6, c+6.6), (c-4.4, c+4.4), [(12, top+3), (12, top+7), (5, yk+1)], 1); opvlak(g, [(c-6.6, 12, top+7), (c+6.6, 12, top+7), (c, 5, yk+1)], lambda q, f: (lambda A, B: (rand_(q, [(A[0]-4.6, A[1]+3), (A[0]+4.6, A[1]+3), (A[0]+3.2, B[1]-4), (A[0]-3.2, B[1]-4)], 'r1+1.2', 0), diamantblok(q, A[0]-2.6, A[0]+2.6, A[1]+4.6, B[1]-6, .2, 1.8)))(f((c, 12, top+7)), f((c, 5, yk+1)))); bol(g, c, yk+1, 3.4, 3, hoog=5, uit=2)
    g.vlak((c-6.6, top-6, c+6.6, top+4), 4, 12); g.draai(c, top-6, 6.4, 'r1+.6 r1-.6 k3-3 r1-1 h6+3.4 r1.4+1 r1-1 k4.4-5', -3)
    for p in stijlen_:
        x = c+p; diamantblok(g, x-3.6, x+3.6, Y+2, Y+9.6, .6, 2.4); rand_(g, (x-4.4, Y+1.4, x+4.4, Y+10.2), 'r.8+1.6', 0); g.pijpen((x-4.4, Y+12, x+4.4, Y+50), 3, 1.2, 1.2, .1); diamantblok(g, x-3.2, x+3.2, 790.6, 797, .6, 2.2); rand_(g, (x-4, 789.8, x+4, 797.8), 'r.8+1.4', 0)
    for a, b in zip(stijlen_, stijlen_[1:]): diamantblok(g, c+a+7, c+b-7, 791.4, 796.4, .6, 2.2); rand_(g, (c+a+5.4, 789.8, c+b-5.4, 797.8), 'r1+1.4', 0); O = box(c+a+5.4, Y, c+b-5.4, 784.6); ruit(g, O, -7, 3)
    g.kroon(c-w, c+w, 789, 'r1+1 r2+1 h1.4-1', 0, links=0, rechts=0, diep=1); g.kroon(c-w, c+w, 807, 'r7+2 h1.4-1.6', 0, links=2, rechts=2, diep=14); [g.vlak((min(c+s*(w-1), c+s*(w+8.4)), 799, max(c+s*(w-1), c+s*(w+8.4)), 805.6), -2, 14) for s in (1, -1)]
    [g.vlak([(c+s*(w-1), 760), (c+s*w, 774), *[(c+s*u, y) for u, y in vloei([(w+3, 777), (w+3.4, 782), (w+2, 788), (w+6, 795), (w+7, 799)], 3)], (c+s*(w-1), 799)], -2, 14) for s in (1, -1)]


def fig_13_17(g):
    # 13: dakvenster met een schelp in een rond fronton en voluten aan de voet.
    c = 743; O = box(721, 524, 768, 596); g.vlak((707, 505, 779, 598), 0, 16, N, [O]); P = [(716, 596), (716, 527), (711.4, 527), (711.4, 521), (774.6, 521), (774.6, 527), (770, 527), (770, 596)]; g.lijst(P, 'r1.4+2.4 r1+.6 h2-2 r1', 0, 0); ruit(g, O, -7, 3); g.kroon(707, 779, 598, 'r1.4+1 h2-1', 1, links=0, rechts=0, diep=1); g.vlak((699, 597.4, 787, 605), 2, 16); beide(g, c, lambda: (g.vlak((691, 592.4, 714, 597.6), 4, 14), g.lijst([(691, 595), (714, 595)], 'r1+1.4 r1-.6', 4, 0)))
    g.kroon(707, 779, 522.4, 'r3+1 r1+.6 r3+.8 r1.4+1 r7-1 r1+1 k2.4+3 r1+1 r3+3 o3+3 r1.4+1', 0, links=2, rechts=2, diep=16); half = Polygon([(c-31, 497), *cirkelboog(c, 505, 33, 166, 14, stap=6), (c+31, 497)]); nis = Polygon([(c-23, 497.4), *cirkelboog(c, 497.4, 21.6, 180, 0, stap=6), (c+23, 497.4)]).buffer(0); g.vlak(half, 0, 14, N, [nis]); g.boog(c, 503, 24, 'r1+1.4 h3+2 r1+1.4 r2.6 k1.6+2', 0, 166.6, 13.4); schelp(g, c, 497.4, 21.6, 9, .4, -9); g.vlak((c-24, 494.4, c+24, 497.6), 1, 14); bol(g, c, 496, 3.6, 3, hoog=4, uit=0)
    beide(g, c, lambda: g.zet(N, 1, 697, 713, [round(v, 1) for u, y in ((13, 497.6), (13, 496.6), (-14, 491), (-14, 497.6)) for v in (-u, g.H-y)])); g.vlak((735, 464, 751, 474), 3, 12); g.kroon(735, 751, 469, 'r1+1 r1', 3, links=2, rechts=2, diep=10); beide(g, c, lambda: krul(g, 736, 463.4, 3.2, -1, 60, 1.3, .36, uit=2.6)); g.draai(c, 461.6, 5.6, 'r1.6+.6 k2.4-3 r1-1 h3+1 r1-1', -3); bal(g, c, -3, 450.6, 3.9, N)
    def vleug(): krul(g, 706.6, 532, 3.6, -1, 0, 1.4, .34, uit=1.4); g.vlak([(708, 528), (707, 536), (707, 557), (705.4, 557.6), (705.4, 562.4), *pad('706.6,563 B706,568,701,568,701,574')[1:], *cirkelboog(701.4, 582.4, 7.2, 100, 250, stap=15), (699, 598), (708, 598)], 1, 14); krul(g, 701.6, 582.4, 6, -1, 90, 1.7, .26, uit=2); g.vlak((705, 557, 712, 562.6), 3, 1)
    beide(g, c, vleug)

    # 14: tweelichtvenster met een gedraaide stijl, S-krullen en drie pirons.
    c = 945.6; M = HOUT; O = box(902, 515, 989.4, 589.6); g.vlak((891, 505, 1000.4, 590), 0, 14, M, [O]); g.lijst([(893.6, 589.6), (893.6, 507), (997.6, 507), (997.6, 589.6)][::-1], 'r1.4+2 r1.4-1 k2-1 r2.4-.6 h1.4-1.4', 2, 0, M) ; [ruit(g, q, -7, 2.6, M) for q in (box(902, 515, c, 589.6), box(c, 515, 989.4, 589.6))]
    hals(g, c, 0, [(7.8, 590), (7.8, 587.4), (6.6, 586.6), (6, 584.4), (4.6, 582.6), (4.2, 580.6), (5.4, 580), (5.4, 578), (4.6, 577.4), (6, 575), (7, 571.4), (7.4, 567.6), (6.8, 565), (5.6, 563.6), (3.8, 563.2), (3.8, 561.8), (4.6, 561.2), (4.6, 558.6), (3.8, 558), (4.8, 556.6), (6.4, 554), (7.2, 551.4), (7.2, 550), (5, 549.6), (4.2, 540), (3.4, 526), (4.4, 525.4), (4.4, 523.4), (3.4, 522.8), (3.8, 520.4), (5.2, 518.6), (7.4, 517.6), (7.4, 515.4)], M, 1); g.vlak((896, 588.6, 995, 591.4), 2, 14, M); g.vlak((880, 590.6, 1011.4, 603), 4, 16, M)
    g.kroon(887, 1004.6, 509, 'k2.4+2 r1+1 r3.6+2.6 o3+3 r1.4+1', 1, links=2, rechts=2, diep=14, mat=M)
    def zij():
        g.draai(892, 565, 2, 'r40-.4 r1.4+1.4 r1-1 k3+1.6 r1.6+.6 r1.4-1.6 k4+2.4 r2', 2, 508, mat=M); g.draai(892, 568, 3, 't1.6+.4 r1.4-.6', 2, mat=M); g.vlak([(894, 566), (889.6, 566), *pad('889.6,566 B889,573,882,574,882,580')[1:], *cirkelboog(886.6, 580, 4.6, 180, 270, stap=20), (894, 584.8)], 0, 14, M); krul(g, 886.8, 580, 4, -1, 120, 1.6, .3, uit=1, mat=M); g.kroon(885, 902, 591, 'r3+1 k3-1.6 r1.4', 2, links=2, rechts=2, diep=14, mat=M)
        g.vlak((889, 490.6, 900.6, 499), 5, 12, M); g.kroon(889, 900.6, 492.6, 'k1.6+1.8 r2+.4 h2-2', 5, links=2, rechts=2, diep=12, mat=M); g.draai(894.8, 486.4, 3.4, 'r1.6 h3-1.6 r1.4+1 r1-.6', -2, mat=M); bal(g, 894.8, -2, 476.6, 4.8, M)
        rug = pad('901,496 B913,496,918,481,930,481 B935,481,938,483,940,484'); g.vlak([*rug, (940, 498), (901, 498)], 1, 10, M, [Polygon([(916, 495.4), (927.6, 486.6), (927, 495.4)])]); steel(g, rug, 1.3, 1.3, 1, 1.2, M); krul(g, 934.4, 489.6, 4.4, 1, 90, 1.7, .3, uit=1, mat=M)
    beide(g, c, zij); O = Polygon(cirkelboog(c, 484, 3.4, 0, -180, stap=20)); g.vlak((938.6, 479.6, 952.6, 498), 5, 10, M); g.vlak(poort(c-3, c+3, 498, 488, 484.4), 6, 1, M); g.kroon(938.6, 952.6, 481, 'k1.4+1 r2', 5, links=2, rechts=2, diep=10, mat=M); g.draai(c, 478.6, 7.4, 'r2 k3.4-3.4 r1-1 h3-.6 k3+3 k4-2 r1.6-1.4 r1+2.6 r2 r1-3', -3, mat=M)

    # 15: dakvenster met een driehoekig fronton, sluitsteen en grote voluten.
    c = 856; O = box(821, 677, 893, 803); g.vlak((795.6, 648, 916.4, 811), 0, 18, N, [O]); g.vlak((789.6, 648, 922.4, 672), -4, 18); ruit(g, O, -9, 4)
    g.lijst([(821, 809), (821, 677), (893, 677), (893, 809)], 'p3+3 r1.4+1 r1.4-1', -3, 0); g.zet(N, 1, 821, 893, [round(v, 1) for u, y in ((2, 809.6), (-9, 803), (-18, 803), (-18, 809.6)) for v in (-u, g.H-y)])
    [g.knop(c+s*51, 661.6, 7, 'r2+2.6 r.6-1.6 r2 r.4+1.4 k2+.6', 0) for s in (1, -1)]; wigsteen(g, (c-11, c+11), (c-7.4, c+7.4), [(7, 651), (7, 656), (5, 678)], 1); rand_(g, [(c-7.6, 654), (c+7.6, 654), (c+4.8, 675), (c-4.8, 675)], 'r1.4+1.2 r1-.6', 6)
    g.kroon(790, 922, 651.4, 'r1+1 h3+3 r2+1 r5+3.6 r1+.8 r1.4+1', 0, links=2, rechts=2, diep=18); g.geveltop(786, 926, 637.6, 607, 'r1+1.4 k3+2.4 r5+2', 'r1.4+1 o8+7 r2.4+1', 6, 1); g.vlak((783, 629, 929, 638), -6, 18)
    def vleug():
        g.vlak((790, 682, 800, 741), 2, 14); g.kroon(790, 800, 682.6, 'r1.6+1 r1.4-.6 k3+1.6 r1+1 r3.4+1', 2, links=2, rechts=0, diep=14); g.kroon(790, 800, 742, 'r1+.6 r1.4+1 k1.4+1.4 r5 k1.6-1.6 r1.4-1', 2, links=2, rechts=0, diep=14)
        g.vlak([*pad('790,741 B790,757,787,764,781,766 781,771 B768,779,772,796,759,802 759,811'), (801, 811), (801, 741)], 1, 14); krul(g, 790.4, 781.6, 10, -1, 0, 1.75, .2, uit=2.4); steel(g, pad('759.6,802 B772,796,768,779,781,771')[1:], 1, 1, 1); g.vlak((754, 812, 800.4, 826), 5, 18)
    beide(g, c, vleug); g.vlak((800, 810.6, 912, 826), 3, 18); g.vlak((757, 809, 955, 813.4), 3, 18)

    # 16 en 17: kapelfronten met een segmentvormige kroonlijst, met de doorsnede.
    kapel_16(g, 126, 33, (-27, 27), 690.6, 0, 36.6); kapel_16(g, 317, 58, (-51.4, 0, 51.4), 681, 0, 61)
    snit(g, '57,692.6 72,692.6 72,717 57,717', '', N, 1); snit(g, '72,692.6 80,692.6 82.4,695 81,702 77,711 74,714 72,714', '', N, -3, 20); snit(g, '58.4,717 73,717 73,788 58.4,788', '', N, -6, 24); g.draai(73.4, 727, 1.6, 't8+1', -8); snit(g, '52,787.4 71,787.4 74.4,790 75.4,794 72.4,799 53.4,799', '', N, 1); snit(g, '53.4,799.6 74,799.6 74,808 53.4,808', '', N, 2); g.vlak((58, 686, 71, 692.6), 0, 14); g.draai(64.6, 686, 6.4, 'r1+.6 r1-.6 k3-3 r1-1 h6+3.4 r1.4+1 r1-1 k4.4-5', -7)


# ---- Figuren 18 tot en met 24 ----
def obelisk(g, c, D, r0, y0, r1, y1, mat=N, dik=2.4):
    """Een vierkante, naar boven smallere naald of kap om de as (c, D)."""
    for a in range(4): t = math.radians(90*a); p = lambda x, u: (c+x*math.cos(t)-u*math.sin(t), D+x*math.sin(t)+u*math.cos(t)); dakvlak(g, [(*p(-r0, r0), y0), (*p(r0, r0), y0), (*p(r1, r1), y1), (*p(-r1, r1), y1)], dik, mat, None, (-math.sin(t), math.cos(t)))


def ovaal(c, r, y0, y1): return [*cirkelboog(c, y0, r, 180, 0, stap=7.5), *cirkelboog(c, y1, r, 0, -180, stap=7.5)]


def piron(g, x, uit, punten, mat=N): hals(g, x, uit, punten, mat, 1)


def bladkrul(g, x, y, r, kant, begin, aan, uit, dik=.3, slag=1.4, mat=N): krul(g, x, y, r, kant, begin, slag, dik, aan, uit, mat)


def fig_18_19(g):
    # 18: rond venster tussen gegroefde pilasters, met een segmentvormig fronton en een obelisk.
    c = 190; v = box(107, 864, 273, 1000); O = Point(190.5, 926).buffer(50.6, quad_segs=14); g.vlak(v, 0, 18, N, [O]); g.vlak(O.buffer(.6), -12, 14, GLAS); hoepel(g, 190.5, 926, 47.6, 50.6, -9, 3, HOUT); kring(g, 190.5, 926, 50.4, 'k4+3.4 r2.6 r1-1.4 h2-1.4', 0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            X, Y = 190.5+sx*56.4, 926+sy*(57 if sy < 0 else 56); d = box(min(190.5, X), min(926, Y), max(190.5, X), max(926, Y)).difference(Point(190.5, 926).buffer(64, quad_segs=14)).buffer(-1.4, join_style=2); d = max(delen(d), key=lambda e: e.area); X0, Y0, X1, Y1 = d.bounds; d = d.intersection(box(X0+(5 if sx > 0 else 0), Y0+(5 if sy > 0 else 0), X1-(5 if sx < 0 else 0), Y1-(5 if sy < 0 else 0))); rand_r(g, d.simplify(.5), 'r1.2+1.4 k1-1', 0, 1)
    def stijl():
        g.vlak([(105.4, 888), (128.6, 888), (127, 982), (108.4, 982)], 6, 14); g.vlak((106, 868, 127.6, 890), 6, 14); g.knop(117, 880, 9.4, 'r1+2 r.8-1 k5+6 k2.6+1', 6); g.kroon(106, 128, 896, 'r1.4+1 k3+1.6 r2+.6 r1.4-1.4', 6, links=2, rechts=2, diep=14); g.pijpen((107.4, 897, 127, 978), 4, 6, 1.8, .16, 1); g.kroon(108.4, 127, 988, 'r2+4 k3-2 r1-.6 h2-1', 6, links=2, rechts=2, diep=14); g.vlak((104.6, 987, 132, 999), 10, 14); g.vlak((101, 899, 107, 908), 2, 12); g.kroon(101, 107, 911, 'r3+.1', 1.4, links=0, rechts=0, diep=10); g.kroon(106, 128, 871, 'k3+2.4 r1.6+1.4', 6, links=2, rechts=2, diep=14)
    beide(g, c, stijl); g.vlak((131, 988, 249, 998), 3, 14); g.kroon(131, 249, 989.6, 'r1.4+1.4 r1-.6', 3, links=0, rechts=0, diep=1); g.vlak((100, 862, 280, 868), 4, 14)
    g.kroon(105, 275, 866, 'r7+5 r1+1 r2+1.6 r1.4-.6 r2+1.4', 6, links=2, rechts=2, diep=18); beide(g, c, lambda: g.kroon(94, 116, 853, 'r2+1 o7+5 r2.4+.6', 8.4, links=2, rechts=0, diep=26)); rondkap(g, 108, 272, 853, 817, 'r1+1 r6+4 r1.6+1 r2-.6', 'r1+.6 o5+4 r1.6+.4', 3.4, 2)
    wigsteen(g, (178, 202), (180, 200), [(17, 832), (18, 836), (11, 852)], 1); wigsteen(g, (178.4, 201.6), (182, 198), [(14, 852), (14, 857.6), (10, 859), (8, 878)], 8); [bol(g, x, 855, 1.9, 1.9, hoog=2, uit=14) for x in (183, 190, 197)]; rand_r(g, [(181.6, 862), (198.4, 862), (196, 876), (184, 876)], 'r1+1.4', 8); [bloemblad_r(g, x, 851, 16, 6, a, 3, 12.6, .7) for x, a in ((183.6, -6), (190, 0), (196.4, 6))]
    D = -4; g.vlak(Polygon([(178, 783), (201, 783), *[(x, y) for x, y in pad('201,784 B204,787,205,792,203,794 206,795 B207,800,210,803,213,803 213,811')], (166, 811), *[(379-x, y) for x, y in pad('201,784 B204,787,205,792,203,794 206,795 B207,800,210,803,213,803')[::-1]]]).buffer(0), 8, 14)
    for s in (1, -1): krul_r(g, 189.5+s*5.6, 789.6, 4.6, -s, 90, 1.5, .3, uit=8)
    g.kroon(180, 199, 784, 'r2+.6 k4+5 r2+1 r1-1 h2-1.6', 5, links=2, rechts=2, diep=13); obelisk(g, 189.5, D, 4.6, 739, 11.4, 773); g.kroon(185, 194, 739.4, 'k1.6+2.4 r2 r1-1', .4, links=2, rechts=2, diep=8.6); obelisk(g, 189.5, D, .2, 727, 5, 735, dik=1)
    g.kroon(98, 282, 1011, 'r1+1 h3+2 r1.4+1 t6+3 r1.4-1 h2-2', 8, links=2, rechts=2, diep=18); g.vlak((97, 1008, 283, 1019), 9, 18)
    kr = pad('102,1018 B102,1030,98,1038,91,1043'); g.vlak([*kr, (91, 1048), (290, 1048), *[(381-x, y) for x, y in kr[::-1]]], 4, 18); g.kroon(92, 289, 1047.4, 'r3+2 r1-1', 5, links=2, rechts=2, diep=17); g.vlak((88, 1047, 294, 1059), 12, 18)
    med = Point(191, 1029.6).buffer(16, quad_segs=10); pn = Polygon([(106, 1021), (276, 1021), *pad('276,1021 B276,1030,279,1036,281,1040')[1:], (100, 1040), *pad('100,1040 B103,1036,106,1030,106,1021')[1:]]).buffer(0)
    for d in delen(pn.difference(med)): rand_r(g, d.simplify(.6), 'r1+1.2 r1-.8', 4, 1)
    g.knop(191, 1029.6, 12, 'r1.4+2 r1-1 h2-.6 k6+2', 4)

    # 19: venster met grote voluten die onder de dorpel in twee krullen en een palmet samenkomen.
    c = 422.4; O = box(381.6, 867, 463.2, 986); g.vlak(box(360.4, 855, 484.4, 1000), 0, 18, N, [O]); ruit(g, O, -10, 3); rand_r(g, (375.4, 861, 469.4, 992), 'r1.4+2 r1-.6 h5-2.4', 0, 1); beide(g, c, lambda: g.vlak((360.4, 858, 372.4, 974), 5, 1))
    g.kroon(360.4, 484.4, 859.4, 't3+2.4 r1+1 r6-1.4 r1+1 h5+4 r2.4+2.4 r1+1 k4+3 r1+1 o4+5 r2.4+1', 5, links=2, rechts=2, diep=20)
    f = Polygon([(c-49, 829), *cirkelboog(c, 868, 62, 141, 39, stap=5), (c+49, 829)]); g.vlak(f, 1, 16); a0 = math.degrees(math.asin(37.4/57)); g.boog(c, 868, 57, 'r1+1.4 h4+3 r1.4+1 r1.4-.6 r3+2 k3+3 r1.4+1', 1, 180-a0, a0)
    g.vlak((407.4, 819, 437.4, 830), 6, 14); g.kroon(410, 434.6, 820, 'r1.4+2 r2.4-1 r1.6-1', 6, links=2, rechts=2, diep=14); g.vlak((410.6, 793, 434, 816), 6, 14); diamantblok(g, 414.4, 430.6, 797, 812.6, 6, 4); rand_r(g, (413, 795.6, 432, 814), 'r1+1', 6)
    g.kroon(410.6, 434, 793.6, 'r1+1 k3+3.4 r2+1.4 r1-1 h3-5', 6, links=2, rechts=2, diep=14); piron(g, c, -4, [(13, 787), (11, 783), (9, 780), (10, 779.4), (10.4, 777), (8.6, 775.4), (6.6, 773), (4.6, 769.6), (4.2, 767.6), (6, 767), (6.2, 765), (5, 764), (4.2, 761)]); bal(g, c, -4, 753, 10.4, N)
    V = Polygon([(361, 972), *pad('361,972 B350,974,345,984,347,994 B349,1012,366,1034,398,1039 B410,1040,418,1034,420,1026')[1:], *[(2*c-x, y) for x, y in pad('361,972 B350,974,345,984,347,994 B349,1012,366,1034,398,1039 B410,1040,418,1034,420,1026')[::-1]]]).buffer(0); g.vlak(V, -4, 18, N, [box(362, 960, 483, 998)])
    for s in (1, -1):
        m = lambda x: c-s*(c-x); steel(g, [(m(x), y) for x, y in pad('348,994 B350,1012,366,1033,398,1038 B410,1039,417,1034,418.4,1027')], 1.3, 1.3, -4.6, 1.2); krul_r(g, m(362), 986, 11.6, -s, 100, 1.35, .3, uit=-4); krul_r(g, m(411.6), 1022, 7, s, 0 if s < 0 else 180, 1.4, .34, uit=-4)
        [bloemblad_r(g, m(x), y, l, 6, s*-1*a, 2.4, -3.4, .8) for x, y, l, a in ((418, 1034, 14, 200), (420, 1040, 16, 190))]
    bloemblad_r(g, c, 1028, 30, 9, 180, 3.4, -3.4, .8); bol(g, c, 1031, 5, 4, hoog=5, uit=-3); [bloemblad_r(g, c, 1026, 14, 4, a, 2, -3.4, .8) for a in (0, -24, 24)]; g.vlak((c-7, 1024.4, c+7, 1027), 0, 1)
    g.kroon(371, 474, 1011, 'r2+1 r1+1 h4+3 r1.4+1 r2+2 r2+1 r1.6-1 r3+1', 0, links=2, rechts=2, diep=16)


def fig_20(g):
    # 20: rond gesloten dakvenster tussen Korinthische pilasters, met vazen, voluten en een open kruin.
    c = 631.4; O = poort(c-20.4, c+20.4, 1080, 1000, 979.6); g.vlak((c-41, 950, c+41, 1080), 0, 16, N, [O]); ruit(g, O, -10, 0); g.boog(c, 1000, 20.6, 'r1+1.4 r2-.6 r1.4+1', 0, 180, 0)
    def zij():
        g.vlak((590.4, 986, 605.4, 1080), 5, 1); rand_r(g, (593.4, 988.6, 602.6, 1076), 'r1.2+1.2 r1.2-1.4', 5); g.kapiteel('korinthisch', 598, 986, 970, 7, 0, plat=.8); g.vlak((590.4, 950, 604.4, 962), 5, 1); g.kroon(590.4, 604.8, 987, 't2+1.4 r1', 5, links=2, rechts=2, diep=1); g.kroon(604, 612.4, 1016, 't2.4+1 r1-.6 r5.4 r1+.6 k3+2.4 r2+1', 0, links=0, rechts=2, diep=14)
        g.vlak((551, 1053, 590.6, 1080), 0, 16); g.vlak((551, 1053, 567.4, 1080), 3, 1); rand_r(g, (554, 1057, 564.6, 1074.6), 'r1+1.2 r1-1', 3); rand_r(g, (570.6, 1057, 588.6, 1074.6), 'r1+1.2 r1-1', 0); g.kroon(551, 591, 1053.6, 'r1.6+1 r1+.6 r2+2 r2+1.6 r1.4+.6', 3, links=2, rechts=0, diep=18)
        g.vlak((551.4, 1043, 567.4, 1047.4), 2, 14); piron(g, 559.4, -6, [(7, 1043.4), (6, 1042), (3, 1041), (2.4, 1038), (3.4, 1036.6), (6.6, 1034), (8, 1030.6), (8, 1028.6), (6.4, 1027.6), (4.4, 1024), (2.6, 1019), (2, 1016), (3.4, 1015.4), (3.4, 1013), (1.8, 1012), (2, 1009.6), (4.6, 1008), (5.4, 1005.6), (4, 1005), (3.4, 1002), (1.6, 999.6), (0, 998.4)])
        rug = pad('588.6,1046 588.6,1023 B584,1023,583,1019,586,1016 B590,1010,588,1004,587,998'); lijn = pad('587.4,1002 B589,1010,584,1015,580,1020 B572,1026,568,1034,570,1041 B571,1045,574,1046.4,577,1046.4'); steel(g, lijn, 1.2, 1.7, 0, 1.3); krul_r(g, 584.6, 1000, 4.4, -1, 0, 1.3, .34, uit=0); krul_r(g, 580.6, 1037.6, 7.6, 1, 250, 1.6, .26, uit=0); g.vlak(Polygon([*lijn, (590.6, 1046.6), (590.6, 1004)]).buffer(0), -2, 6)
        [bloemblad_r(g, x, y, l, b, a, 2.4, 0, .8) for x, y, l, b, a in ((582, 1021, 11, 5, -44), (582, 1024, 8, 4, 100), (584, 1028, 9, 4, 210), (574, 1034, 7, 4, 70))]; krul_r(g, 587, 1020, 3, 1, 270, 1.2, .4, uit=0)
    beide(g, c, zij); g.kroon(c-41, c+41, 970, 'r2.4+1 r2.4+1 r1+1 r2.6+1', 0, links=2, rechts=2, diep=16); beide(g, c, lambda: g.kroon(590.4, 604.4, 970, 'r2.4+1 r2.4+1 r1+1 r2.6+1', 5, links=2, rechts=2, diep=1)); g.kroon(c-41, c+41, 951, 'r1.4+1.4 h1.6+2 r4+3 r1+1.6 o2.4+3 r1.6+1', 5, links=2, rechts=2, diep=22)
    # de open kruin: een ring tussen krullen en dolfijnen.
    g.boog(c, 919, 14, 'r1+2 r2.6-.6 r1.4-.8', 2, 450, 90); g.vlak(Point(c, 919).buffer(18.4, quad_segs=12), -4, 6, N, [Point(c, 919).buffer(14, quad_segs=12)]); g.vlak(Polygon([(c-51, 941), *pad(f'{c-51},941 B{c-44},930,{c-24},934,{c-23},914'), (c-19, 914), (c+19, 914), *[(2*c-x, y) for x, y in pad(f'{c-51},941 B{c-44},930,{c-24},934,{c-23},914')[::-1]]]).buffer(0).difference(Point(c, 919).buffer(17, quad_segs=12)), -3, 5)
    def kruin():
        steel(g, f'{c-21.6},908 B{c-20},918,{c-21},927,{c-34},932', 1.6, 2.6, 0, 1.3); krul_r(g, c-24, 911, 3.8, -1, 30, 1.3, .36, uit=0); steel(g, f'{c-33},932 B{c-40},934,{c-44},936,{c-50},937', 3.2, 2, 0, 1.3); [bloemblad_r(g, c+x, y, l, b, a, 2.4, 0, .9) for x, y, l, b, a in ((-34, 932, 7, 3.6, 6), (-48, 938, 6, 3, -70), (-47, 936, 6, 3, -40), (-38, 936, 10, 4, 60), (-40, 938, 12, 4, 84))]; krul_r(g, c-21, 937, 3.8, -1, 200, 1.4, .34, uit=0)
        steel(g, f'{c-19},905 B{c-12},904,{c-11},894,{c-5},892', 1.5, 1.3, 0, 1.3); krul_r(g, c-18.6, 906, 2.8, 1, 90, 1.2, .4, uit=0); krul_r(g, c-4.6, 898, 3.4, 1, 100, 1.3, .36, uit=0); krul_r(g, c-5, 892.4, 2.4, 1, 90, 1.2, .4, uit=0)
    beide(g, c, kruin); g.vlak([(c-9, 903), (c-6, 895), (c, 890), (c+6, 895), (c+9, 903)], -1, 4); rand_r(g, [(c+4.8*math.sin(a/6*math.pi), 888-6*math.cos(a/6*math.pi)) for a in range(12)], 'r1+1.4 r1-1', 0, 1); g.vlak(Polygon([(c+4.8*math.sin(a/6*math.pi), 888-6*math.cos(a/6*math.pi)) for a in range(12)]), 0, 4); bloemblad_r(g, c, 892.6, 8.4, 4.4, 0, 2, 0, .7)
    # het hoofdgestel waar het venster op staat.
    g.kroon(501, 755, 1136.6, 'r4 r1.6+1 r5 r2.4+1 r2.4+2 r1-3 r13.6 r1+2 r3+1 h2+2 r1.6+1 r3 r1+1 k3+3 r2+2 r2+1 r4 r1.4+1 r3-1', 0, links=0, rechts=0, diep=18)
    def pijler(): x0, x1 = 547.4, 571.4; g.vlak((x0, 1104, x1, 1137), 7, 1); g.kroon(x0, x1, 1108.6, 'r1.4+1 k3.4+3 r1.4+1.6 r1.6+1', 7, links=2, rechts=2, diep=1); g.kroon(x0, x1, 1127, 'r2+.8 r2.6+1.4', 7, links=2, rechts=2, diep=1); g.kroon(x0, x1, 1141.6, 'r2+.6 r2+1.4 r2-1', 7, links=2, rechts=2, diep=12)
    beide(g, 632.6, pijler)


def kapel_21(g, c):
    """Fig. 21: kapelletje met een puntgevel, een halfrond bovenlicht met een ring en zijstukken met een zwaai."""
    O = box(c-18.4, 899, c+18.4, 949.4); half = Polygon(cirkelboog(c, 888, 16.4, 180, 0, stap=7.5)); ringen = Point(c, 879).buffer(8.6, quad_segs=9); g.vlak((c-30, 862, c+30, 950), 0, 11, N, [O, half]); [g.vlak((min(c+s*30, c+s*33.6), 862, max(c+s*30, c+s*33.6), 899), -2, 11) for s in (1, -1)]; ruit(g, O, -6, 2.4)
    g.vlak(half.difference(ringen).difference(unary_union([Polygon([(c+s*15, 886), (c+s*8, 886), (c+s*8.4, 875.6)]) for s in (1, -1)])), -3, 7); kring(g, c, 879, 8.6, 'r1+1.4 r1-.8', -3); g.vlak(ringen, -6, 9, GLAS); g.vlak(half, -8, 10, GLAS); g.boog(c, 888, 17, 'r1+1 r1.6 r1.4+1', 0, 180, 0)
    def zij():
        g.vlak((c-29.6, 899.4, c-21.4, 949), 3, 1); rand_(g, [(c-28, 948), (c-28, 901), (c-25.5, 903.6), (c-23, 901), (c-23, 948), (c-25.5, 945.4)], 'r1+1.4 r.8-1', 3); g.kroon(c-29.6, c-21.4, 899.6, 'r5+1 k3+2 r1.4+.6', 3, links=2, rechts=2, diep=1); diamantblok(g, c-28.4, c-22, 867, 873, .4, 2.2); rand_(g, (c-29.2, 866.2, c-21.2, 873.8), 'r.8+1.2', 0)
        g.vlak([*pad(f'{c-33.4},899 {c-33.4},908 B{c-34},917,{c-44},917,{c-44.4},927 {c-46},930 {c-46},949.4'), (c-29.6, 949.4), (c-29.6, 899)], -1, 10); g.knop(c-40, 928.6, 3.2, 'k1.4+1.4 r1', -1); g.vlak((c-46, 955, c-29.4, 969), -1, 11); g.vlak((c-29.4, 955, c-20.6, 969), 3, 11); rand_(g, (c-28.6, 956.4, c-21.4, 967.6), 'r1+1.4', 3); g.vlak([(c-27.4, 957.6), (c-22.6, 957.6), (c-24.4, 962), (c-22.6, 966.4), (c-27.4, 966.4), (c-25.6, 962)], 4, -2)
        krul(g, c-34.6, 848.4, 2.6, 1, 90, 1.2, .4, uit=1); steel(g, [(c-32.4, 849), (c-33, 853)], .9, 1.2, 1); g.vlak((c-50, 974, c-31, 993), 1, 13)
    beide(g, c, zij); g.kroon(c-33.6, c+33.6, 899, 'r1.6+.6 r6 r1.4+.6', 0, links=2, rechts=2, diep=11); rand_(g, (c-16.6, 891.6, c+16.6, 897.4), 'r1+1.2', .6); g.vlak((c-20.6, 955, c+20.6, 969), -1, 11); rand_(g, (c-19.6, 956.4, c+19.6, 967.6), 'r1+1.2', -1)
    g.kroon(c-30, c+30, 955.6, 'r1.6+1 r1+1 k2.4+2 r1.6+1', 3, links=2, rechts=2, diep=14); beide(g, c, lambda: g.kroon(c-46, c-29, 955.6, 'r1.6+1 r1+1 k2.4+2 r1.6+1', -1, links=2, rechts=0, diep=11)); g.kroon(c-30, c+30, 975, 'r2+3 k3-2 r1.4-.6', 3, links=2, rechts=2, diep=11); beide(g, c, lambda: g.kroon(c-46, c-29, 975, 'r2+3 k3-2 r1.4-.6', -1, links=2, rechts=0, diep=11)); g.vlak((c-33, 974, c+33, 996), 7, 11)
    g.kroon(c-33.6, c+33.6, 864, 't2+1 r1-.4 r3 r1+1 k3+3 r1.6+1', -1, links=2, rechts=2, diep=56); g.geveltop(c-33, c+33, 853.4, 837, 'r1+1.4 r1.6+1 r1-.6', 'r1+.6 o2.6+3 r1.4+.6', 0, -1, diep=13); wigsteen(g, (c-6, c+6), (c-4, c+4), [(6, 842), (6, 848), (4, 856.4)], 1); g.vlak((c-5.2, 830.6, c+5.2, 842), 1, 10)
    piron(g, c, -5, [(5.6, 831), (5.4, 829), (4.4, 827), (3, 825.4), (2.6, 824.4), (4, 823.6), (4, 821.6), (2.4, 820.8), (2.6, 818.6), (4.6, 817), (5.4, 814), (5.6, 812), (4.2, 812)]); bal(g, c, -5, 811.4, 4, N)
    wangen = [(-11, 853), (-49.4, 853), (-12.4, 949), (-11, 949)]; [g.zet(N, 1, round(c+s*28-2, 1), round(c+s*28+2, 1), [round(v, 1) for u, y in wangen for v in (-u, g.H-y)]) for s in (1, -1)]
    for s in (1, -1): dakvlak(g, [(c, -10, 833.4), (c+s*39, -10, 852), (c+s*39, -49, 852), (c, -56, 833.4)], 2.4, LOOD)


def fig_21_24(g):
    # 21: het kapelletje van voren en van opzij, met de lijn van het dak.
    kapel_21(g, 747.4); draai_om(g.b, g.H, 949, 6, 90, lambda q: kapel_21(q, 0), ''); snit(g, '1015.6,811 1012.4,811 954,984 939,995 941,998 958,986.4', '', LEI, 34, 24)

    # 22: ovaal venster tussen hermen met ramskoppen, met een vaas met bloemranken en grote voluten.
    c = 861.6; P1 = ovaal(c, 41, 1048, 1089.6); O = Polygon(P1); g.vlak(Polygon([(c-73.4, 1153), (c-73.4, 1043), *cirkelboog(c, 1045, 70, 178, 2, stap=5), (c+73.4, 1043), (c+73.4, 1153)]), 0, 16, N, [O]); ruit(g, O, -10, 0); g.lijst(ovaal(c, 41, 1048, 1089.6), 'r1.4+1.4 k2-1 r6.4 r1.4+1.4 r1.4-1.4', 0, 1)
    a0 = 6; g.boog(c, 1045, 55, 'r1.4+2 r4.6 r1.4+1 r3+1 k3+2 r1+1 h3+3 r1.4+1', 0, 180-a0, a0); n = 46
    for i in range(n): a = math.radians(172-164*i/(n-1)); x, y = c+58.4*math.cos(a), 1045-58.4*math.sin(a); g.vlak(LineString([(x-1.9*math.cos(a+.6), y+1.9*math.sin(a+.6)), (x+1.9*math.cos(a+.6), y-1.9*math.sin(a+.6))]).buffer(.8, cap_style=2), 3, 1, N, klein=.4)
    def zij():
        g.vlak((788.4, 1036, 809.4, 1152), 4, 1); g.pijpen((791, 1077, 806.4, 1124), 3, 4, 1.6, .14); rand_(g, (790.4, 1076, 807, 1125), 'r.8+.8', 4); g.kroon(788.4, 809.4, 1136, 'r1+1 r2+1 r1-1', 4, links=2, rechts=2, diep=1); g.vlak((788.4, 1136, 809.4, 1150), 6, 1)
        kop(g, 799, 1056, 15, 5, 'leeg', baard=.6, vrouw=0); [krul_r(g, 799+s*10.6, 1048, 4.6, s, 200 if s > 0 else -20, 1.5, .4, uit=6) for s in (1, -1)]; [bloemblad_r(g, 799+x, 1062, l, 5, 180-a, 2.6, 5, .8) for x, l, a in ((0, 13, 0), (-4, 10, -26), (4, 10, 26))]; [bloemblad_r(g, 799, 1050, 8, 3.4, a, 2, 6, .8) for a in (0, -40, 40)]
        g.kroon(788.4, 808, 1044, 'r1.4+1 r5+1 r1+1 k3+3 r2+2.4 r1+1', 4, links=2, rechts=0, diep=18); [g.vlak((784+4.4*i, 1038, 786.8+4.4*i, 1042.6), 8, -5) for i in range(5)]
        lijn = pad('780,1067 B787,1078,785,1104,771,1124 B763,1136,752,1147,739,1147'); steel(g, lijn, 1.6, 2, 0, 1.3); krul_r(g, 772.4, 1061.4, 8.4, -1, 330, 1.5, .28, uit=0); krul_r(g, 739, 1136.6, 10.4, 1, 270, 1.6, .26, uit=0); g.vlak(Polygon([*pad('784,1066 784,1080 B785,1100,775,1124,760,1138 750,1149'), (789, 1149), (789, 1050), (780, 1058)]).buffer(0), -4, 12); g.vlak(Point(739, 1136.6).buffer(10, quad_segs=9), -3, 8); g.vlak((734, 1144, 789, 1150), -2, 12)
        [bloemblad_r(g, x, y, l, b, a, 2.4, 0, .85) for x, y, l, b, a in ((776, 1062, 13, 5, 160), (778, 1068, 10, 4.6, 190), (770, 1070, 8, 4, 150), (745, 1130, 9, 5, 40), (750, 1135, 9, 4.6, 24), (750, 1140, 11, 4.6, 70), (757, 1142, 9, 4, 50))]; [bloemblad_r(g, x, y, l, b, a, 2, -3, .8) for x, y, l, b, a in ((781, 1147, 22, 5, 0), (780, 1146, 14, 5, -36), (780, 1146, 10, 4, 40), (774, 1147, 12, 4.6, -60), (778, 1134, 8, 4, -50), (782, 1132, 8, 4, 30))]
        g.vlak((732, 1153, 789, 1172), -1, 14); g.kroon(735, 789, 1153.6, 'r1.4+2 h2.4-1.4', -2, links=2, rechts=0, diep=12); krul_r(g, 783.6, 1024, 5.6, 1, 270, 1.4, .34, uit=3); [bloemblad_r(g, x, y, l, b, a, 3, 3, .5) for x, y, l, b, a in ((786, 1022, 15, 5, -14), (788, 1022, 16, 5, 6), (790, 1023, 15, 5, 24), (784, 1020, 10, 4, -34))]; g.vlak((776, 1026, 790, 1033), 0, 10)
        bloem_r(g, 818.6, 1137, 7.4, 6, 0); [bloemblad_r(g, x, y, l, b, a, 2, 0, .8) for x, y, l, b, a in ((814, 1130, 12, 5, -14), (817, 1130, 10, 4.6, 20), (812, 1120, 11, 4, 2), (822, 1132, 9, 4.4, 50), (826, 1140, 9, 5, 60), (826, 1142, 10, 4.6, 100), (834, 1141, 9, 4.4, 70), (836, 1144, 10, 4.4, 104), (812, 1146, 7, 4, 200), (822, 1146, 6, 4, 170))]; steel(g, '830,1143 B838,1140,846,1146,857,1144', 1.2, .5, 0, 1.2); bloemblad_r(g, 842, 1144.6, 9, 4.4, 90, 2, 0, .9); bol(g, 857.6, 1144, 1.2, 1.2, hoog=2, uit=0)
    beide(g, c, zij); g.kroon(788.4, 934.8, 1153.6, 'r1.4+2 h2.4-1.4', 4, links=2, rechts=2, diep=1); g.vlak((787.6, 1153, 935.6, 1178), 6, 14)
    g.vlak((c-13, 958, c+13, 976), 2, 10); [g.vlak(LineString(pad(p)).buffer(.75, cap_style=2, join_style=2), 3.2, -2) for s in (1, -1) for p in (f'{c+s*1.4},971 {c+s*1.4},961.6 {c+s*11.4},961.6 {c+s*11.4},970 {c+s*4.6},970 {c+s*4.6},964.8 {c+s*8.4},964.8 {c+s*8.4},967.4',)]; g.kroon(c-13, c+13, 960, 'r1+.8 k2+1.6 r1.4+1', 2, links=2, rechts=2, diep=10)
    def ranken():
        kring(g, c-20.6, 967, 6, 'r1.2+1.6 r1-.8', 1); g.vlak(Point(c-20.6, 967).buffer(6, quad_segs=9), 1, 8); bloem_r(g, c-20.6, 967, 3.6, 4, 1); [bloemblad_r(g, c+x, y, 8, 3.6, a, 2, 1, .7) for x, y, a in ((-24, 972, 236), (-28, 975, 240), (-24, 974, 262), (-29, 977, 262))]; g.vlak([(c-34, 981), (c-26, 971), (c-12, 971), (c-12, 977)], 0, 8)
        steel(g, f'{c-2},905 B{c-6},903,{c-9},899,{c-12},894 B{c-16},890,{c-22},890,{c-26},893', 1.2, .8, -4, 1.3); [bloemblad_r(g, c+x, y, l, b, a, 1.8, -4, .9) for x, y, l, b, a in ((-9, 899, 9, 2.6, -4), (-13, 895, 7, 2.4, -20), (-25, 892, 9, 4, 236), (-26, 892, 11, 4, 258), (-24, 893, 10, 3.6, 206), (-31, 896, 6, 3, 290), (-31, 898, 7, 2.6, 190))]; bol(g, c-37, 904.4, 1.3, 1.3, hoog=2.4, uit=-5); steel(g, f'{c-32},899 {c-37},904', .5, .5, -4, 1); krul_r(g, c-13.4, 928, 2.6, -1, 0, 1.1, .4, uit=-4); bloemblad_r(g, c-14, 928, 7, 2.6, -10, 1.6, -4, .8); bloemblad_r(g, c-14, 928, 6, 2.6, 190, 1.6, -4, .8); krul_r(g, c-4.6, 928.6, 3.6, 1, 180, 1.4, .34, uit=7.4)
    beide(g, c, ranken); piron(g, c, -4, [(11.6, 956.4), (10.4, 955), (7, 953), (3.6, 950), (2.4, 947.6), (3.4, 947), (3.4, 945), (2.6, 944.4), (4.4, 942.6), (8.4, 939), (11.6, 934), (13, 929), (12.4, 925.6), (10, 923.4), (6, 922.4), (4, 921.6), (2.6, 920), (1.6, 918), (1.4, 914), (2.2, 909), (3.6, 906), (6.6, 904.6), (6.6, 903), (3, 902.4), (1.6, 900), (1.2, 896), (0, 889)]); [bloemblad_r(g, c, 904, 13, 4, a, 1.8, -3, .9) for a in (0, -20, 20)]; [bloemblad_r(g, c+x, 943, 9, 4, a, 2, 4, .7) for x, a in ((0, 0), (-3, -22), (3, 22))]

    # 23: open torentje van twee pijlers met een boogje, pirons en hangende knoppen.
    c = 103.5; T = 10
    def pijler():
        x = 82; g.vlak((77, 1158, 87, 1202), 5, 5); [g.knop(x, y, 3.2, 'k1.2+1.2 r1', 5) for y in (1161.4, 1182)]; rand_(g, (78.4, 1166, 85.6, 1177.6), 'r1+1.2', 5); rand_(g, (78.4, 1186.6, 85.6, 1199), 'r1+1.2', 5); g.kapiteel('korinthisch', x, 1158.6, 1147, 5, 0); g.kroon(77, 87, 1212.6, 'r4+2.4 r1-1 t2.4+.8 r1-1.4 h2-.6', 5, links=2, rechts=2, diep=5)
        g.vlak((74.6, 1218, 89, 1240), 7, 7); g.knop(x, 1226, 4.4, 'r1+1.4 r.8-.8 k1.6+1', 7); g.kroon(74.6, 89, 1221.6, 'r1.6+1 r1-.4 k3+2.4 r1.6+1', 7, links=2, rechts=2, diep=7); g.kroon(74.6, 89, 1238.6, 'r4 r1+1 r2.4+1 h2-2', 7, links=2, rechts=2, diep=7); piron(g, x, 0, [(0, 1263), (1.6, 1262), (2, 1260.4), (1.6, 1259), (3.6, 1257.6), (4.2, 1255.4), (3.6, 1254), (5.6, 1252.4), (6.4, 1250), (5, 1248.6), (4.6, 1246), (6.4, 1244.4), (8, 1241.6), (8, 1238)])
        g.vlak((76.6, 1129.4, 87.4, 1140), 6, 6); rand_(g, [(x, 1130.8), (x+3, 1134.8), (x, 1138.8), (x-3, 1134.8)], 'r1+1.2', 6); g.vlak((78, 1110, 86, 1119.6), 4, 4); g.kroon(78, 86, 1112, 'k1.4+1.6 r1.4+.6 r1-1.4', 4, links=2, rechts=2, diep=4); g.vlak((78.6, 1103.4, 85.4, 1109.6), 3.4, 3.4); piron(g, x, 0, [(3.4, 1104), (3, 1102.4), (2.2, 1101.6), (3.6, 1100), (3.6, 1098.4), (2.2, 1097.4), (1.6, 1091), (1, 1089.4), (1, 1088), (0, 1087.4)])
    beide(g, c, pijler); g.vlak((87, 1129.4, 120, 1140), 3, 3); g.knop(c, 1134.8, 4, 'r1+1.4 r.8-.8 k1.6+1', 3); g.kroon(76.6, 130.4, 1147.6, 'r2.6+.6 r1.6+.8 r1+.6 k2+1.6 r1.4+.6', 6, links=2, rechts=2, diep=6); g.vlak((77, 1140, 130, 1147.4), 5, 5); g.kroon(76.6, 130.4, 1130.6, 'r1.6+1 r1+2 r3+1.4 r1+1 o3.4+3 r1.6+1', 6, links=2, rechts=2, diep=12); g.vlak((74, 1119.4, 133, 1131), 5, 5)
    g.vlak((89, 1217, 118, 1240), 4, 4); g.kroon(89, 118, 1221.6, 'r1.6+1 r1-.4 k3+2.4 r1.6+1', 4, links=0, rechts=0, diep=4); g.kroon(89, 118, 1238.6, 'r4 r1+1 r2.4+1 h2-2', 4, links=0, rechts=0, diep=4); g.vlak(Polygon([*cirkelboog(c, 1117.6, 18, 180, 0, stap=7.5), (c+18, 1120), (c+14, 1120), *cirkelboog(c, 1117.6, 14, 0, 180, stap=7.5), (c-14, 1120), (c-18, 1120)]), 3, 3); g.boog(c, 1117.6, 14.4, 'r1+1 r1.6-.4 r1+.8', 3, 180, 0)
    g.vlak((c-4, 1089, c+4, 1101), 4, 4); g.kroon(c-4, c+4, 1091.4, 'k1.6+1.6 r1.4+.6 r1-1.4', 4, links=2, rechts=2, diep=4); g.vlak((c-3.6, 1082.4, c+3.6, 1088), 3.6, 3.6); piron(g, c, 0, [(4.4, 1083), (5.4, 1082.4), (5.4, 1080.6), (4, 1080), (4.2, 1077.4), (3, 1075), (2.4, 1074), (3.8, 1073), (3.8, 1071.4), (2.4, 1070.4), (1.4, 1062.4), (1.4, 1060), (0, 1058.6)])

    # 24: natuurstenen dakkapel met blokken en voluten in een dak van leien, met de goot en de balkkoppen.
    c = 292; hd = lambda y: 3-(1237-y)*.34; dakvlak(g, [(241, hd(1074), 1074), (341, hd(1074), 1074), (343, 3, 1237), (243, 3, 1237)], 3, LEI, (11, 5.1, 'recht')); g.kroon(242, 343, 1244, 'r2+2 h3+3 r2.4+1', 2, links=0, rechts=0, diep=12); g.vlak((242, 1240, 343, 1270), 0, 12, HOUT); [voeglijn(g, (242, y), (343, y), 0, .6) for y in (1256, 1260, 1264, 1268)]; [stut(g, x-4.4, x+4.4, [(14, 1249), (14, 1258), (10, 1261), (0, 1262)], 1, HOUT) for x in (253.6, 293.6, 333)]
    O = box(280, 1179, 306, 1222.6); K = pad('272,1177 272,1184 B271,1187,266,1188,267.6,1192 B269,1191,272,1190,272.6,1193 B274,1202,262,1204,259.6,1213 B258,1220,262,1223,266.4,1224 266.4,1229.6'); g.vlak([*K, *[(2*c-x, y) for x, y in K[::-1]]], 10, 14, N, [O]); g.vlak((271.4, 1153, 312.6, 1180), 8, 40); g.vlak((272, 1179, 312, 1222), 6, 34, N, [O]); ruit(g, O, 5, 2.4); rand_(g, O, 'r1.4+1', 10, 0)
    for s in (1, -1): krul_r(g, c-s*26.6, 1217, 6.6, -s, 180 if s > 0 else 0, 1.7, .24, uit=10); [g.vlak((min(c-s*19.8, c-s*w), y0, max(c-s*19.8, c-s*w), y1), 11.4, 1) for w, y0, y1 in ((13, 1156, 1163.6), (6.8, 1165, 1172))]; krul_r(g, c-s*32, 1143, 4.6, s, 270, 1.4, .3, uit=9); krul_r(g, c-s*14.4, 1120, 2.6, s, 20 if s < 0 else 160, 1.2, .4, uit=9); steel(g, [(c-s*x, y) for x, y in ((12, 1121), (12.6, 1126), (16, 1130))], .9, 1.2, 9)
    [voeglijn(g, (279, 1155.4+2.8*i), (305, 1155.4+2.8*i), 8, .5) for i in range(1, 6)]; g.kroon(271.4, 312.6, 1179.4, 'r2+1 r1+.6 k2+1.4 r1.6+.6', 10, links=2, rechts=2, diep=1); g.kroon(271.4, 312.6, 1156, 'r1.6+1 h2+3 r3+2 r1.4+1', 8, links=2, rechts=2, diep=40); g.geveltop(c-29, c+29, 1148.4, 1122.6, 'r1.2+1 k2+2 r2.6+1.4', 'r1+1 r4.4+1', 8, 7, diep=30); g.vlak((c-4, 1106, c+4, 1121), 9, 1); piron(g, c, 5, [(5.8, 1106.6), (5.8, 1104), (4, 1103), (2.6, 1102.6), (3.4, 1100.6), (3.6, 1098.6), (3, 1096.4), (3.8, 1095.4), (3.8, 1094), (2.4, 1093), (1.4, 1088), (1.6, 1086), (0, 1084)])


# ---- Figuren 25 tot en met 30 ----
def waaierblad(g, x, y, r, n, uit, b=0, hart=2.4, mat=N):
    """Een halfronde waaier van n bladen rond een bol hart."""
    b = b or math.pi*r*.62/n*1.25; g.samen(lambda: [bloemblad(g, x+hart*math.sin(a), y-hart*math.cos(a), r-hart, b, math.degrees(a), 2, uit, .15, mat, .78) for a in (math.radians(-90+180*(i+.5)/n) for i in range(n))]); bol(g, x, y, hart, hart, hoog=3, uit=uit, mat=mat)


def fig_25(g):
    # 25: ovaal venster met een ramskop als sluitsteen, voluten met bloemen en een smeedijzeren bekroning.
    c = 193.6; O = Polygon(ovaal(c, 39, 1305.6, 1347)); g.vlak(Polygon([(139, 1398), (139, 1290), *cirkelboog(c, 1304.7, 72, 165, 15, stap=5), (248.2, 1290), (248.2, 1398)]), 0, 16, N, [O]); ruit(g, O, -10, 0); g.lijst(ovaal(c, 39, 1305.6, 1347), 'r1.4+1 k3+2.4 r1.4-1 r3.4 r1+1 r3.4-.4 r1-1', 0, 1)
    a0 = 19.4; g.boog(c, 1304.7, 57, 'r1.4+2 r1+1 k3+2.4 r6+3 r1.4+1 r1-.6 o4+4 r1.6+.6', 1, 180-a0, a0)
    def zij():
        g.kroon(116.6, 140, 1298.6, 'r3+1 r1+1 k2.4+2 r6.4+5 r1+1 o3.6+3 r1.6+1', 2, links=2, rechts=0, diep=16); g.vlak((117.4, 1298, 139.4, 1312), 2, 14); [g.vlak((x, 1300.6, x+4, 1306), 3.4, -1) for x in (122, 129)]; g.vlak((121, 1300, 134.6, 1302), 4, -1); bol(g, 136.6, 1302, 1.6, 1.6, hoog=2, uit=2)
        # de voluut met het blad eronder en het bloemenveld.
        lijn = pad('136,1313 B131,1322,124,1332,118,1345 B111,1358,104,1370,103.6,1382 B103.6,1390,108,1396,116,1397'); steel(g, lijn, 1.8, 2.2, 2, 1.3); krul_r(g, 119.6, 1313.6, 7.6, -1, 45, 1.5, .28, uit=2); steel(g, pad('125,1308 B130,1309,134,1309,137,1306'), 1.8, 1, 2, 1.2); krul_r(g, 115.8, 1386.4, 10.4, -1, 270, 1.4, .24, uit=2); g.vlak(Polygon([*pad('139.4,1308 132,1316 B128,1326,122,1336,118,1345 B111,1358,104,1370,103.6,1382 B103.6,1390,108,1396,116,1397'), (139.4, 1397)]).buffer(0), -3, 12); g.vlak((103, 1391, 139.4, 1398), 0, 14)
        [bloemblad_r(g, x, y, l, b, a, 2.4, 1, .8) for x, y, l, b, a in ((126, 1314, 14, 6, 196), (122, 1319, 13, 6, 168), (117, 1319, 10, 5, 150), (128, 1326, 12, 4.6, 200), (134, 1312, 9, 4, 200), (136, 1318, 9, 4, 206))]; bloem_r(g, 129.6, 1374, 6, 6, -3); [bloemblad_r(g, x, y, l, b, a, 2.4, -3, .8) for x, y, l, b, a in ((130, 1366, 16, 6, 4), (127, 1367, 12, 5, -30), (134, 1367, 12, 5, 26), (124, 1378, 9, 5, 250), (128, 1380, 11, 5, 196), (134, 1380, 11, 5, 164), (132, 1352, 12, 5, 0))]; bol(g, 115.8, 1386.4, 4.6, 4.6, hoog=4, uit=1)
        g.vlak((139, 1368, 143.4, 1398), 2, 1); rand_(g, [(146, 1378), (146, 1394), (159.6, 1394)], 'r1+1.4', 0); g.kroon(111, 122.6, 1280, 'r2+1 r1.4-1', 6, links=2, rechts=2, diep=4)
        g.vlak([(110.6, 1276), (110.6, 1254.4), *pad('110.6,1254.4 B119,1254,122.6,1262,122.6,1276')[1:]], 4, 4); [bloemblad_r(g, 112, 1274-3.4*i, 10.4-.7*i, 4.2, 84-13*i, 2.2, 4, .4) for i in range(5)]; steel(g, [(112, 1275), (112, 1255)], 1.4, 1, 4.6, 1.2)
    beide(g, c, zij); leeuw(g, c, 1261, 8.6, 7); [krul_r(g, c+s*8.4, 1254.6, 3.4, s, 200 if s > 0 else -20, 1.3, .4, uit=9) for s in (1, -1)]; [bloemblad_r(g, c+x, 1264, l, 4, 180-a, 2.4, 8, .8) for x, l, a in ((0, 10, 0), (-4, 8, -22), (4, 8, 22))]
    g.kroon(102, 286, 1444, 'r14.6+1 t5.4+4 r1.4-1 h3-3 r1+.6 t5.4+1.4 r1-1 h4+3 r2+1.6 r1+1 r2.4+1 r1.4-.6', 4, links=2, rechts=2, diep=18); g.vlak((103, 1398, 285, 1444), 3, 17); [g.vlak(LineString([(x+3.4*i-4, 1417.4), (x+3.4*i, 1411.6)]).buffer(.9, cap_style=2), 9.4, -4) for x in (146, 194, 242) for i in range(4)]
    # de bekroning: een blok, een vaas van bladeren en twee smeedijzeren takken.
    g.vlak([(178, 1231), (182, 1227), (183, 1222), (204, 1222), (205, 1227), (209, 1231)], 6, 12); rand_(g, (186.6, 1223.6, 200.6, 1229.4), 'r1+1.2', 6); g.kroon(183, 204, 1223, 'r1.4+1.6 r1.4+.6 r1-1.6 k3.4-1 r1.4+.6', 6, links=2, rechts=2, diep=12); piron(g, c, -3, [(9, 1216), (10, 1212), (8, 1209.6), (5, 1208), (5.4, 1203), (7.4, 1198), (7.4, 1194), (5, 1192), (5.6, 1189), (7, 1186), (5, 1182), (4, 1178), (5, 1175), (3, 1171), (2, 1164), (1.8, 1156), (2.4, 1149), (1.6, 1146), (4.4, 1141.4), (4.4, 1139.4), (1.6, 1138), (1.2, 1130), (0, 1121.6)], STAAL)
    for dx, y, l, b, a in ((-6, 1214, 9, 5, -30), (6, 1214, 9, 5, 30), (0, 1213, 10, 5, 0), (-5, 1199, 12, 4, -26), (5, 1199, 12, 4, 26), (0, 1202, 9, 4, 0), (-4, 1184, 10, 4.4, 200), (4, 1184, 10, 4.4, 160), (-4, 1180, 9, 4, -24), (4, 1180, 9, 4, 24)): bloemblad_r(g, c+dx, y, l, b, a, 2, 2, .8, STAAL)
    def tak():
        steel(g, f'{c-2},1176 B{c-4},1166,{c-10},1163,{c-15},1165 B{c-20},1167,{c-22},1168,{c-24},1172', 1.2, .8, -3, 1.3, STAAL); steel(g, f'{c-2},1156 B{c-8},1155,{c-9},1160,{c-7},1163', 1.1, .8, -3, 1.3, STAAL); bloemblad_r(g, c-8, 1163, 11, 3.6, -14, 2, -3, .9, STAAL); krul_r(g, c-4.6, 1149.4, 2.6, -1, 0, 1.2, .4, uit=-3, mat=STAAL); [bloemblad_r(g, c+x, y, l, b, a, 2, -3, .8, STAAL) for x, y, l, b, a in ((-22, 1169, 10, 4.6, 236), (-22, 1170, 11, 4.6, 262), (-21, 1171, 9, 4, 206), (-23, 1168, 8, 4, 300), (-27, 1173, 6, 3, 250))]; steel(g, f'{c-28},1174 B{c-30},1177,{c-30},1179,{c-30},1181', .5, .5, -3, 1, STAAL); bol(g, c-30, 1182.6, 2, 2, hoog=3, uit=-4, mat=STAAL)
    beide(g, c, tak); bol(g, c, 1160.6, 6, 2, hoog=3, uit=-4, mat=STAAL)


def fig_26(g):
    # 26: rijk kruisvenster met een schelpfronton, een rankenfries, cartouche en grote voluten.
    c = 426; O = box(398, 1249, 454.4, 1353.4); g.vlak((360, 1206, 492, 1354), 0, 18, N, [O]); venster_(g, None, O.bounds, [(400, 1251, 421.6, 1272.6), (429.4, 1251, 452.4, 1272.6), (400, 1279, 421.6, 1353), (429.4, 1279, 452.4, 1353)], -8); g.lijst([(398, 1353.4), (398, 1249), (454.4, 1249), (454.4, 1353.4)], 'r1.4+1 k2+1.6 r2 r1.4+1 r2.6+.6 r1-1', 0, 0)
    def zij():
        g.vlak((370, 1250, 381.6, 1347), 4, 1); g.kapiteel('korinthisch', 375.8, 1250.6, 1236, 5.8, -.6, plat=.8); g.kroon(370, 381.6, 1253, 't2+1 r1', 4, links=2, rechts=2, diep=1); g.kroon(370, 381.6, 1354, 'r2.6+3 k2.4-1.4 r1-.6 k2-1', 4, links=2, rechts=2, diep=1)
        g.vlak((371, 1212, 381, 1228), 3, 1); g.pijpen((371.6, 1214, 380.4, 1226), 3, 4.4, 1.2, .1); g.kroon(371, 381, 1214, 'r1.4+1', 3, links=2, rechts=2, diep=1); g.vlak((360, 1212, 369, 1227), 1, 1)
        g.vlak([(360, 1211), (353, 1211), *pad('353,1211 B350.6,1216,354,1221,358,1225')[1:], (360, 1226)], 0, 12); krul_r(g, 355.4, 1215, 3, -1, 90, 1.3, .36, uit=0); x = 360; g.samen(lambda: piron(g, 358.6, -4, [(7, 1354), (7, 1350), (5.6, 1348), (3.4, 1346), (3.4, 1343), (6, 1340), (8, 1335.6), (7, 1332), (3.4, 1329.6), (2.6, 1327), (4.6, 1325.4), (4.6, 1323), (3, 1322), (4, 1318), (3.4, 1313), (1, 1309.6), (0, 1309)]))
        # het voetstuk met een verdiept veld en de voluut.
        g.vlak((367, 1361, 388, 1400.4), 4, 16); rand_r(g, (369.6, 1364, 385.4, 1399.6), 'r1+1.4 r1-1.6', 4); g.knop(377.4, 1366.6, 3.8, 'k1.4+2 r1', 4); [bloemblad_r(g, 377.4, 1371+7.4*i, 9, 7-.4*i, 180, 2, 4, .7) for i in range(4)]
        lijn = pad('352,1364 B345,1370,346,1381,337,1385 B333,1385,329,1387,326,1391'); steel(g, pad('353,1363 B345,1372,344,1384,337,1396'), 1.6, 1.6, 2, 1.3); g.vlak(Polygon([*pad('352,1361 B344,1368,345,1380,337,1384.6 B330,1384,325,1389,325.6,1396'), (324, 1400.6), (368, 1400.6), (368, 1361)]).buffer(0), -1, 14); krul_r(g, 334, 1392.4, 7.6, -1, 60, 1.6, .28, uit=1); krul_r(g, 354.6, 1370, 3.4, 1, 180, 1.2, .4, uit=0); [bloemblad_r(g, x_, y, l, b, a, 2.4, -1, .8) for x_, y, l, b, a in ((353, 1399, 24, 6, 6), (349, 1399, 18, 5, -14), (358, 1399, 20, 5, 12), (346, 1399, 11, 4, -30))]
        # de piron op de kroonlijst en de dolfijnachtige krul.
        x = 375.4; g.vlak((x-6, 1177, x+6, 1198), 6, 6); g.kroon(x-6, x+6, 1190, 'r3+.6', 6, links=2, rechts=2, diep=6); g.kroon(x-6, x+6, 1179, 'r1.4+1 r2.4+2 r1-1.4 r1.4-1', 6, links=2, rechts=2, diep=6); piron(g, x, 0, [(5, 1173), (5, 1171.6), (3, 1170), (2.6, 1167.6), (5, 1165), (7, 1162), (7, 1160.4), (5, 1159), (3.6, 1156), (3, 1152), (5.4, 1149), (5.4, 1147.4), (3, 1146), (1.8, 1142.6), (3.2, 1141), (3.2, 1139.6), (1.8, 1138.6), (2.4, 1131), (2, 1129), (2.4, 1128), (1.4, 1125.4), (0, 1125)])
        steel(g, pad('365.4,1183 B368,1192,364,1196,358,1196 B354,1194,352,1193,349,1196'), 1.6, 2, 4, 1.3); krul_r(g, 364.4, 1184, 3, -1, 0, 1.2, .4, uit=4); krul_r(g, 354, 1191.6, 3, -1, 20, 1.2, .4, uit=4); [bloemblad_r(g, x_, y, l, b, a, 2, 4, .8) for x_, y, l, b, a in ((350, 1197, 8, 3.6, -20), (354, 1196, 6, 3.4, -50), (358, 1196, 8, 3.4, 70))]
    beide(g, c, zij)
    g.kroon(360, 492, 1235, 'r5.4+1.4 r1+1 k2+1.4', 0, links=2, rechts=2, diep=18); g.kroon(360, 492, 1212, 'h3.4+6 r2+2 r1+4 r4.6+1 r1+1 o2.4+2 r1.6+.6', 0, links=2, rechts=2, diep=22); rankwerk_r(g, 383, 418, 1213.4, 1226, 2, 0, bloemen=4); g.samen(lambda: rankwerk_r(g, 434, 469, 1213.4, 1226, 2, 0, begin=-1, bloemen=4))
    g.vlak(Polygon([(c, 1204), *pad(f'{c},1204 B{c+9},1205,{c+7},1216,{c+4},1223')[1:], (c, 1233), *[(2*c-x, y) for x, y in pad(f'{c},1204 B{c+9},1205,{c+7},1216,{c+4},1223')[1:][::-1]]]).buffer(0), 9, -1); bol(g, c, 1213.6, 4, 6, hoog=3, uit=9); [krul_r(g, c-s*6.6, 1207.6, 2.8, s, 270, 1.2, .4, uit=7) for s in (1, -1)]
    # het ronde fronton met de schelp.
    f = Polygon([*cirkelboog(c, 1196.6, 36, 180, 0, stap=6), (c+36, 1199), (c-36, 1199)]); nis = Polygon([*cirkelboog(c, 1196.6, 31.4, 180, 0, stap=6), (c+31.4, 1199), (c-31.4, 1199)]); g.vlak(f, 4, 10, N, [nis]); g.vlak(nis.buffer(.5), -5, 14); g.boog(c, 1196.6, 31.6, 'r1+1 r4.6+1 r1+1 k2+1.6 r2.4+1', 4, 180, 0, onder=1199); waaierblad(g, c, 1191, 23.6, 9, -5, 6.4, 3); g.vlak((c-31.4, 1194.6, c+31.4, 1199), -1, 10)
    [krul_r(g, c-s*6.8, 1151.6, 3.6, -s, 200 if s < 0 else -20, 1.3, .38, uit=4) for s in (1, -1)]; g.vlak([(c-5, 1160), (c-3.6, 1148), (c+3.6, 1148), (c+5, 1160)], 6, 6); piron(g, c-.6, 0, [(5, 1149), (6, 1147), (5.4, 1145), (3, 1143.6), (2.2, 1140), (3, 1137.6), (4.8, 1136.6), (5.4, 1133), (4.6, 1129), (3.4, 1126), (4, 1124), (3, 1122.4), (2.6, 1120), (1.4, 1117), (0, 1116.4)]); [bloemblad_r(g, c-.6+x, 1137, 11, 4, a, 1.8, 4, .8) for x, a in ((-3, -10), (0, 0), (3, 10))]
    # de dorpel, de cartouche en de grote kroonlijst eronder.
    g.kroon(353, 499, 1361.6, 'k2+2 r1+1 r2+1 r1+.6 k1.6+1.4 r1.4+.6', 4, links=2, rechts=2, diep=20); g.vlak((353, 1360, 499, 1401), 0, 16); rand_r(g, (389.6, 1364, 464.6, 1399.4), 'r1+1', 0); g.vlak((397, 1373, 458, 1392), 3, 1); rand_r(g, (398.6, 1374.6, 456.4, 1390.4), 'r1.2+1.4', 3); [krul_r(g, c+s*34, y, 4.2, -s if y < 1380 else s, 90 if y < 1380 else 270, 1.4, .34, uit=1) for s in (1, -1) for y in (1370, 1396)]; [steel(g, [(c+s*30, y), (c+s*12, y)], 1, 1, 1, 1.2) for s in (1, -1) for y in (1370.4, 1395.6)]; [bol(g, c+s*34.4, 1383, 2.6, 3.4, hoog=3, uit=1) for s in (1, -1)]; [krul_r(g, c+s*7.4, y, 3.4, s if y < 1380 else -s, 90 if y < 1380 else 270, 1.3, .36, uit=1) for s in (1, -1) for y in (1369, 1396)]; bloemblad_r(g, c, 1375, 12, 7, 0, 2.6, 2, .8); bloemblad_r(g, c, 1390, 11, 7, 180, 2.6, 2, .8)
    c = 430; g.kroon(330.6, 530.6, 1471, 'r12 r4+1 r1+1 r4 r5+1 h1.6+2 r1.6+1.6 r1-5 r15.4-.6 r1.4+2 k4.4+2 r2.6+1.6 r8+5 r1+1 o6+5 r3.4+1', 4, links=2, rechts=2, diep=24); g.vlak((332, 1402, 529, 1470), 3, 24); [voeglijn(g, (x, 1428), (x, 1443), 5.6, .8) for x in (351, 509)]; g.vlak((340, 1399.6, 520, 1403), 8, 16)


def fig_27_29(g):
    # 27: rond venster met een gebroken lijst op krullen, een guirlande en een onderrand.
    c = 549; M = N; O = Point(c, 1233).buffer(19.4, quad_segs=14); v = unary_union([Point(c, 1233).buffer(30, quad_segs=14), box(522, 1242, 576, 1264)]); g.vlak(v, 0, 14, M, [O]); ruit(g, O, -8, 0); kring(g, c, 1233, 19.4, 'r1.4+1.6 k1.6-1', 0); [g.boog(c, 1233, 26.6, 'r1+1.4 r2.6+1 r1+1 h2+2 r1+.6', 0, a, b) for a, b in ((169, 101), (79, 11))]
    def zij():
        g.kroon(515, 524, 1234, 'k3+2 r1+1 h2+2 r1.4+1', 0, links=2, rechts=0, diep=14); krul_r(g, c-6.6, 1203.6, 4, 1, 90, 1.4, .34, uit=2); krul_r(g, 519, 1239.6, 4.6, 1, 0, 1.4, .34, uit=0); g.vlak([*pad('524,1244 B521,1248,524,1252,521.6,1256 519,1257.4 519,1264'), (526, 1264), (526, 1244)], 0, 14)
        steel(g, pad('520,1271 B528,1267,534,1277,545,1277 B549,1276,549,1272,548,1269'), 1, 1, 0, 1.2); krul_r(g, 521.4, 1271.6, 2.6, -1, 90, 1.2, .4, uit=0); krul_r(g, c-5, 1271.4, 3.4, -1, 0, 1.3, .36, uit=0); g.vlak(Polygon([*pad('522,1268 522,1269 B529,1267,535,1277,545,1276.6 549,1277'), (549, 1268)]).buffer(0), -2, 10)
    beide(g, c, zij); g.kroon(519, 579, 1268.6, 'r1.4+1 r3.4+1.4 r1-1.4', 0, links=2, rechts=2, diep=14); slinger_r(g, 523, 1241, c, 1259, 3, 5, 1, linten=0); slinger_r(g, c, 1259, 575, 1241, 3, 5, 1, linten=0); bloemblad_r(g, c+.4, 1274, 7, 5, 180, 2.4, 0, .8)
    palmet_r(g, c, 1200.6, 13, 13.6, 5, 1); g.vlak(Polygon([(c+6*math.sin(a/6*math.pi), 1194-7*math.cos(a/6*math.pi)) for a in range(12)]), 0, 8)

    # 28: gotisch venster met een wimberg, een driehoekig bovenlicht en metselwerk aan weerszijden.
    c = 634.6; O = box(618, 1288, 652.6, 1405); hol = [(c-3, 1186), (c-3.4, 1196), (c-7, 1206), (c-33, 1251)]; blad_ = lambda ap, w, onder, zak: Polygon([*pad(f'{c},{ap} B{c+w*.45},{ap+6},{c+w},{onder-14},{c+w},{onder} B{c+w*.5},{onder+zak*1.3},{c-w*.5},{onder+zak*1.3},{c-w},{onder} B{c-w},{onder-14},{c-w*.45},{ap+6},{c},{ap}')]).buffer(0)
    dr = blad_(1245, 18, 1273, 5); h_ = pad('634.6,1248.4 B630.4,1251.4,628.4,1256,627.6,1260.6 B622.6,1262.6,619.4,1268,619.2,1274.6 B624,1276.8,631,1276.6,634.6,1273.4'); lob = Polygon([*h_, *[(2*c-x, y) for x, y in h_[::-1]]]).buffer(0); g.vlak(unary_union([Polygon([(c-39.6, 1250), (c-32.6, 1250), (c, 1196), (c+32.6, 1250), (c+39.6, 1250), (c+39.6, 1284), (c+37, 1287.4), (c-37, 1287.4), (c-39.6, 1284)])]), 6, 20, N, [dr]); g.vlak(dr.difference(max(delen(lob), key=lambda d: d.area)), 1, 14); g.vlak(dr.buffer(.4), -5, 10, GLAS); rand_(g, dr.simplify(.3), 'r1+1.4 r1.6-.6', 6, 0)
    g.lijst([(c-33, 1263), (c, 1208.6), (c+33, 1263)], 'r1.4+3 r5+1 k2+2 r1.4', 6, 0); g.vlak([*hol, (c-36, 1256), (c-33, 1264), (c, 1208), (c+33, 1264), (c+36, 1256), *[(2*c-x, y) for x, y in hol[::-1]]], 9, 14); voeglijn(g, (c-9, 1230), (c+9, 1230), 6, .7); [voeglijn(g, (c+s*11.4, 1251), (c+s*21, 1251), 6, .7) for s in (1, -1)]
    def zij():
        g.knop(c-30, 1268, 3.6, 'k1.4+2 r1', 6); kruisbloem(g, c-36, 2, 1256, 1227, 9); g.vlak((c-38.4, 1250, c-33, 1258), 7, 10)
        g.vlak((603, 1287, 613.4, 1319), 0, 18); g.vlak((591, 1319, 613.4, 1406), 0, 18, N, [box(591, 1322, 603, 1341)]); g.vlak((590.6, 1321, 604, 1342), -4, 14); [voeglijn(g, (591.4, y), (613, y), 0, .7) for y in (1343, 1362, 1384)]; g.vlak((600, 1405, 619, 1440), 2, 18); voeglijn(g, (600.6, 1427), (618.6, 1427), 2, .7)
        m = Muur(g, (553, 1344, 590.6, 1396), 13, 10.6, BAK); m.klaar(14); g.vlak((553, 1396, 591, 1407), 2, 16)
        g.kroon(546, 601, 1440, 'r2+7 r1.6-1 k6+3 r2-3 h5-4 r3.6+2 r1.6-1 r9.4-1 r2+1', 3, links=0, rechts=2, diep=16)
    beide(g, c, zij); g.lijst([(618, 1405), (618, 1288), (652.6, 1288), (652.6, 1405)], 'r1.4+2 r2.4 r1.4-1.4', -1, 0); g.vlak((612, 1287, 657.4, 1289), 0, 18); venster_(g, None, O.bounds, [(620.4, 1290, 650.4, 1318), (620.4, 1325, 650.4, 1403.6)], -8); g.kroon(618, 652.6, 1324, 'r1.4+1 r2.4 r1.4-1', -3, links=0, rechts=0, diep=6)
    g.vlak((618, 1412, 652.6, 1427), -2, 18); g.kroon(618, 652.6, 1413, 'r2+1 r1.4+1.4 h3-2', -2, links=0, rechts=0, diep=18); g.vlak((618, 1427, 652.6, 1440), 0, 18); kruisbloem(g, c, 1, 1192, 1160, 15)

    # 29: rond venster met een sluitsteen, een bol en een onderrand met krullen.
    c = 718.4; O = Point(c, 1231).buffer(20.4, quad_segs=14); lijf = Polygon([(690, 1215), *cirkelboog(c, 1227.4, 30, 150, 30, stap=6), (747, 1215), (747, 1249), (742, 1248), (725, 1265), (c, 1268), (712, 1265), (695, 1248), (690, 1249)]).buffer(0); g.vlak(lijf, 0, 14, N, [O]); ruit(g, O, -8, 0); g.vlak((c-1.6, 1211, c+1.6, 1251.4), -5, 4, HOUT); kring(g, c, 1231, 20.4, 'r1.4+1.4 k2-1 r1+1 r1.4+.6', 0)
    a0 = 31.4; g.boog(c, 1227.4, 28.4, 'r1+1.4 r2.4+1 h2+2 r1.4+1', 0, 180-a0, a0)
    def zij(): g.kroon(687, 694.6, 1216.6, 'r1+1.4 r1.4+1 h2+2 r1.4+1', 0, links=2, rechts=0, diep=14); g.vlak((687, 1216, 691, 1230), 0, 12); g.kroon(687, 691, 1230, 'k2+1 r3+.4', 0, links=2, rechts=0, diep=12); krul_r(g, c-5.4, 1261.4, 3.4, -1, 0, 1.3, .36, uit=0)
    beide(g, c, zij); bloemblad_r(g, c, 1262, 10, 6, 180, 2.4, 0, .9); wigsteen(g, (c-6.4, c+6.4), (c-3, c+3), [(9, 1191), (9, 1195), (6, 1213.4)], 12); g.kroon(c-6.4, c+6.4, 1192, 'r1+1.4 r2.6+1', 8, links=2, rechts=2, diep=12); piron(g, c, 0, [(6, 1188.6), (6, 1186.6), (4, 1185.4), (2.6, 1183.6), (2.6, 1182)]); bal(g, c, 0, 1177.8, 5.8, N)


def fig_30(g):
    # 30: grote renaissance-dakkapel in twee verdiepingen, met kruisvenster, schelp en obelisken.
    c = 865.4; M = N; O = unary_union([box(817, 1384, 861, 1484), box(873, 1384, 917, 1484)]); g.vlak((791, 1330, 940, 1484), 0, 20, M, [box(817, 1384, 917, 1484)])
    for x0, x1 in ((817, 861), (873, 917)):
        for y0, y1 in ((1384, 1417), (1427, 1484)): R = box(x0, y0, x1, y1); ruit(g, R, -8, 1.6); ruitjes(g, box(x0+1.6, y0+1.6, x1-1.6, y1-1.6), 6, 9, -7, .6)
    g.vlak((861, 1383, 873, 1484), -3, 14); g.vlak((817, 1417, 917, 1427), -4, 14); g.kroon(817, 861, 1426.6, 'r1.6+1 h3+1 r1+.6 r2.6-1.6', -4, links=0, rechts=0, diep=1); g.kroon(873, 917, 1426.6, 'r1.6+1 h3+1 r1+.6 r2.6-1.6', -4, links=0, rechts=0, diep=1); piron(g, 867, 0, [(0, 1469), (1.8, 1467), (2.4, 1464), (2, 1440), (2.4, 1426), (3, 1424), (3, 1420), (2, 1418), (2, 1390), (2.8, 1386), (3.4, 1383)]); g.lijst([(817, 1484), (817, 1384), (917, 1384), (917, 1484)], 'r1.4+1.4 r1-1', 0, 0)
    def zij():
        g.vlak((799, 1393, 811.4, 1462), 6, 1); g.pijpen((800, 1395, 810.4, 1459), 4, 6, 1.6, .1); g.kroon(799, 811.4, 1395, 't2+1.2 r6-.6 r1+1 k3+2.4 r1.6+1', 6, links=2, rechts=2, diep=1); g.kroon(799, 811.4, 1469, 'r2+2.4 t2.6+.6 r1-1.4 h2-1', 6, links=2, rechts=2, diep=1); g.vlak((798, 1469, 812.6, 1484.4), 8, 1); g.vlak((791, 1394, 797, 1462), 2, 1); g.kroon(791, 797, 1395, 't2+1.2 r6-.6 r1+1 k3+2.4 r1.6+1', 2, links=2, rechts=2, diep=18); g.kroon(791, 797, 1469, 'r2+2 r3-1 r1-1', 2, links=2, rechts=2, diep=18)
        g.vlak((798.6, 1342, 811, 1360), 6, 1); g.knop(804.6, 1351, 4.6, 'r1+1.4 r.8-1 k1.6+1.4', 6); rand_r(g, (799.4, 1343, 810.2, 1359), 'r.8+1', 6)
        # de zijkant van de bovenste verdieping: pijler met een obelisk, een boogje met lobben en de krullen.
        g.vlak((790, 1290, 799, 1331), 0, 18); g.vlak((799, 1290, 811, 1331), 5, 16); [g.knop(805, y, r, 'r1+1.4 r.8-1 k1.4+1.2', 5) for y, r in ((1294.6, 3.6), (1310.6, 4.4), (1326, 3.6))]; [rand_r(g, (800.6, a, 809.4, b), 'r.8+1', 5) for a, b in ((1299.4, 1304.8), (1316.4, 1321.4))]; g.kroon(790, 811, 1291, 'r1+1 k2.4+2 r1+.6 r2+1.4', 5, links=2, rechts=2, diep=22)
        g.vlak((797.6, 1279, 809.6, 1285), 6, 6); piron(g, 803.6, 0, [(6.6, 1279.6), (6, 1277), (7, 1275), (6.6, 1272), (5, 1268), (6.6, 1265.6), (6.6, 1264), (4.6, 1262), (4.4, 1257.6), (6, 1256), (6, 1254.4), (4, 1253), (3, 1244), (2.6, 1241.6), (4.6, 1240.6), (4.6, 1239.2), (2.4, 1238), (2.6, 1235.6), (1.6, 1233), (0, 1231.6)]); [bloemblad_r(g, 803.6+x, 1278, 10, 4, a, 1.8, 4.4, .8) for x, a in ((-3, -8), (0, 0), (3, 8))]
        P = poort(817, 836.4, 1330.4, 1308, 1298.6); cs = [Point(826.7+9.7*math.cos(math.radians(a)), 1307.6-8.4*math.sin(math.radians(a))).buffer(1.7, quad_segs=4) for a in (-28, 12, 50, 90, 130, 168, 208)]; g.vlak(Polygon([(811, 1331), (811, 1290), (836, 1262), (838, 1262), (838, 1331)]), -3, 10, N, [P]); g.boog(826.7, 1308, 9.8, 'r1+1.4 r3.4 r1+.8', -3, 180, 0, onder=1330); [g.vlak(q.difference(P.exterior.buffer(.1)).intersection(P.buffer(.4)), -4, 5) for q in cs]; [bol(g, 826.7+12.4*math.cos(math.radians(a)), 1308-12.4*math.sin(math.radians(a)), .9, .9, hoog=1.4, uit=-1.6) for a in range(8, 180, 12)]
        for x0, y0, x1, y1, r in ((836, 1262, 829, 1277, 3.4), (828, 1277, 815, 1294, 3.6)): steel(g, f'{x0-1},{y0-1} B{x0},{y0+9},{x1-6},{y1-12},{x1-4},{y1-1}', 1.4, 1.4, 0, 1.3); krul_r(g, x0-3.4, y0-1, r, -1, 0, 1.3, .36, uit=0); krul_r(g, x1-.8, y1-1, r, -1, 180, 1.3, .36, uit=0)
        # de bovenste pijlertjes.
        x = 843.4; g.vlak((837.6, 1245, 849.4, 1307), 5, 1); g.kroon(837.6, 849.4, 1257.6, 'r1.6+1 r2-.6 r1.6+1', 5, links=2, rechts=2, diep=1); g.kroon(837.6, 849.4, 1307, 'r2+2 t2+.6 r1-1.4 h1.4-1', 5, links=2, rechts=2, diep=1); [g.knop(x, y, 3.4, 'r.8+1.2 r.8-.8 k1.4+1', 5) for y in (1267.6, 1283, 1298)]; [rand_r(g, (839.4, a, 847.4, b), 'r.8+1', 5) for a, b in ((1271.6, 1279), (1287, 1294))]
        g.vlak((837, 1229, 850, 1240), 5, 1); bloem_r(g, x, 1234.8, 3.6, 5, 5); rand_r(g, (838.4, 1230, 848.4, 1239.6), 'r.8+1', 5); x = 840; g.vlak((836, 1212.6, 844, 1219.6), 6, 6); piron(g, x, 0, [(4.6, 1213), (4.6, 1210.6), (3.6, 1208), (2.4, 1206.6), (2.6, 1205), (2, 1204), (2.8, 1198), (2, 1194.6), (3.8, 1193.4), (3.8, 1191.6), (2, 1190.4), (1.6, 1184), (3, 1182.6), (3, 1181), (1.6, 1179.6), (1.2, 1172.6), (1.6, 1171.4), (1, 1170), (0, 1169.6)])
        steel(g, pad('846,1200 B851,1195,858,1199,860,1192'), 1.1, 1.1, 2, 1.3); krul_r(g, 846.8, 1202, 2.8, -1, 100, 1.2, .4, uit=2); krul_r(g, 857.4, 1192.6, 3, -1, 0, 1.2, .4, uit=2)
    beide(g, c, zij); Q = box(851, 1249, 880, 1312.6); g.vlak((837, 1228, 893.6, 1331), 0, 18, N, [Q]); ruit(g, Q, -8, 1.6); ruitjes(g, box(852.6, 1250.6, 878.4, 1311), 6, 9, -7, .6); g.lijst([(851, 1312.6), (851, 1249), (880, 1249), (880, 1312.6)], 'r1.2+1.2 r1-1', 0, 0)
    g.kroon(837, 894, 1322, 'r2.4+1 r1.6+1.4 k2.4+2 r3+1', 3, links=2, rechts=2, diep=18); g.vlak((850.4, 1322, 880.4, 1330.4), 1, 1); rand_r(g, [(853, 1326.4), (865.4, 1323.2), (878, 1326.4), (865.4, 1329.6)], 'r.8+1.2', 1); bol(g, c, 1326.4, 2, 2, hoog=2, uit=1)
    g.kroon(837, 893.8, 1245, 'r2+1 r1+.6 r2.4+1 r1.4+.6', 5, links=2, rechts=2, diep=20); [bol(g, 838+2.72*i, 1241.8, 1, 1, hoog=1.6, uit=7.4) for i in range(21)]; g.vlak((850, 1229, 881, 1240), 2, 1); g.knop(c, 1234.8, 3.8, 'r1+1.4 r.8-1 k1.4+1.2', 2); [rand_r(g, (c+s*8.6-4, 1231, c+s*8.6+4, 1238.6), 'r.8+1.2', 2) for s in (1, -1)]
    g.kroon(837, 893.8, 1229.4, 'r2+1 r1+1 r4+1.6 r1+1.6 r2.4+1.4', 5, links=2, rechts=2, diep=22); g.tanden(836, 895, 1222.4, 1226, 17, 9.4, 2)
    f = Polygon([*cirkelboog(c, 1217.4, 17.4, 180, 0, stap=7.5), (c+17.4, 1220), (c-17.4, 1220)]); nis = Polygon([*cirkelboog(c, 1217.4, 14.4, 180, 0, stap=7.5), (c+14.4, 1220), (c-14.4, 1220)]); g.vlak(f, 2, 8, N, [nis]); g.vlak(nis.buffer(.4), -3, 10); g.boog(c, 1217.4, 14.6, 'r1+1 r1.6-.4 r1+1 r1+.4', 2, 180, 0, onder=1219.6); waaierblad(g, c, 1216.4, 12.6, 9, -3, 3.8, 2)
    piron(g, c, 0, [(4.6, 1200), (3, 1195), (1.6, 1191.4), (3, 1190), (3, 1188), (2.2, 1187), (3.4, 1185.6), (3.4, 1184), (2, 1183), (2.8, 1180), (2.4, 1177.4), (3.4, 1176), (3.4, 1174.6), (1.8, 1173), (2.4, 1167), (1.2, 1160.6), (2.4, 1158), (2.4, 1155.6), (1.2, 1153.6), (0, 1153)])
    # de drie grote lijsten met tanden, eieren en ranken.
    g.kroon(791, 940, 1342, 'r1.4+1 r5+1 r1+3.4 r2.4+1 r1.6+1', 5, links=2, rechts=2, diep=24); g.tanden(790, 941, 1335.6, 1340.4, 42, 9.4, 2.4); g.samen(lambda: rankwerk_r(g, 813, 918, 1343.6, 1358.6, 7, 0, bloemen=4)); rand_r(g, (811.6, 1342.6, 919.2, 1359.6), 'r.8+1', 0)
    g.kroon(791, 940, 1373, 'r1+1 r5+1 r1+1.6 k4.4+3.4 r1+.6 r1.6+1', 5, links=2, rechts=2, diep=24); g.tanden(790, 941, 1367.2, 1371.8, 42, 9.4, 2.4); [bol(g, 789+3.44*i, 1364, 1.3, 1.9, hoog=2, uit=9.6) for i in range(45)]; g.kroon(791, 940, 1384, 'k2+1.6 r1+1 r2+1', 5, links=2, rechts=2, diep=24); g.vlak((791, 1372, 940, 1382), 4, 18); g.kroon(781, 958, 1487.6, 'r1.4+1 r2', 9, links=0, rechts=0, diep=20)


@blad('044L', 'Dakvensters: dertig dakkapellen van hout, lood, baksteen en bergsteen, met zijaanzichten en doorsneden', (16, 6), 1490)
def _(b, H):
    g = Gevel(b, H); fig_1_7(g); fig_8_12(g); fig_13_17(g); fig_18_19(g); fig_20(g); fig_21_24(g); fig_25(g); fig_26(g); fig_27_29(g); fig_30(g)
