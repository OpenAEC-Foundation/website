"""Gugel, plaat II.21: koepelgewelven. Acht koepels van binnen gezien, in doorsnede, in een los veld of van onderen: het schilderwerk ligt op de bolle vlakken zelf.
De kleuren donkerblauw en bruinrood van figuur 3, 4 en 8 staan in Gugels tekst; de overige kleuren zijn een eigen keuze."""
from i_75_kruisgewelven import *

B_76 = '110L'
BRUIN = 27


class Koepel:
    """Een omwentelingsvlak van binnen gezien. `prof` is een lijst (hoogte op de plaat, straal), van boven naar beneden. Je tekent in de maten van het aanzicht en alles komt op het bolle vlak te liggen."""
    def __init__(s, g, cx, prof, d0=0., rand=.12):
        s.g, s.cx, s.d0 = g, cx, d0; s.v, s.r = [np.array(q, float) for q in zip(*prof)]; s.R = float(s.r.max()); s.st = 2*math.acos(1-rand/s.R)*s.R
        k = np.diff(s.r)/np.diff(s.v); k = np.concatenate([k[:1], (k[1:]+k[:-1])/2, k[-1:]]); s.n = np.minimum(np.hypot(1, k), 2.5)

    def ry(s, v): return np.interp(v, s.v, s.r)

    def omtrek(s, hoek=88.5):
        """Wat er in het aanzicht van het vlak te zien is."""
        c = math.sin(math.radians(hoek)); return Polygon([(s.cx-r*c, v) for v, r in zip(s.v, s.r)]+[(s.cx+r*c, v) for v, r in zip(s.v[::-1], s.r[::-1])])

    def naar(s, P):
        P = np.asarray(P, float); X, Y = P[:, 0]-s.cx, P[:, 1]
        return np.stack([s.R*np.arcsin(np.clip(X/s.ry(Y), -.9998, .9998)), Y], 1)

    def rol(s, P, uit=0., diep=1., mat=WIT):
        """Vlakken in de uitslag: x is de booglengte op de grootste straal, y de hoogte. Het lichaam steekt `uit` naar binnen en is `diep` dik."""
        d = []; rf, rb = s.r-uit*s.n-s.R, s.r+(diep-uit)*s.n-s.R
        for p in (q for v in (P if isinstance(P, (list, tuple)) else [P]) for q in delen(v)):
            a, c, b, e = p.bounds
            for i in range(len(s.v)-1):
                v0, v1 = s.v[i], s.v[i+1]
                if v1 <= c or v0 >= e: continue
                q = p.intersection(box(a-1, v0, b+1, v1)); kf, kb = (rf[i]-rf[i+1])/(v1-v0), (rb[i]-rb[i+1])/(v1-v0); af, ab = rf[i]+kf*v0, rb[i]+kb*v0
                for w in delen(q):
                    x0, _, x1, _ = w.bounds
                    for j in range(math.floor(x0/s.st), math.ceil(x1/s.st)):
                        for t in zonder_gaten(w.intersection(box(j*s.st, v0-1, (j+1)*s.st, v1+1))):
                            if t.area > .04 and t.area > .05*t.length: d.append([mat, 0, round(float(af), 4), round(float(ab), 4), [round(float(z), 3) for x, y in list(t.exterior.coords)[:-1] for z in (x, -y)], round(float(kf), 7), round(float(kb), 7)])
        if not d: return
        g, H = s.g, s.g.H; m = [1, 0, 0, s.cx, 0, -1, 0, s.d0, 0, 0, 1, H]
        g.b.d.append({'g': [{'g': [{'g': d, 'n': 1}], 'm': [1, 0, 0, 0, 0, -1, 0, round(-s.R, 3), 0, 0, 1, 0], 'w': [0, round(s.R, 3), 3, 0]}], 'm': m})

    def vlak(s, P, uit=0., diep=1., mat=WIT):
        """Vlakken in de maten van de plaat."""
        U = []; o = s.omtrek()
        for p in (q for v in (P if isinstance(P, (list, tuple)) else [P]) for q in delen(v.intersection(o))):
            if p.area > .1: p = shapely.segmentize(p, 3.); U += delen(Polygon(s.naar(p.exterior.coords), [s.naar(i.coords) for i in p.interiors]).buffer(0).simplify(.03))
        s.rol(U, uit, diep, mat)

    def band(s, v0, v1, uit=0., diep=1., mat=WIT, h0=-90, h1=90):
        """Een strook rondom, tot net achter het snijvlak."""
        m = math.pi/2*s.R-3; s.rol(box(max(-m, math.radians(h0)*s.R), v0, min(m, math.radians(h1)*s.R), v1), uit, diep, mat)

    def banden(s, L, diep=4., mat=WIT, h0=-90, h1=90):
        """Lijstwerk rondom: [(van, tot, uitsteek)]."""
        for a, b, u in L: s.band(a, b, u, diep+u, mat, h0, h1)


    def snede(s, dik, v0=None, v1=None, mat=LEI):
        """Het doorgesneden metselwerk aan weerszijden, `dik` breed."""
        v0, v1 = s.v[0] if v0 is None else v0, s.v[-1] if v1 is None else v1; V = [v0, *(v for v in s.v if v0 < v < v1), v1]; P = [(float(s.ry(v)), v) for v in V]; n = np.gradient(np.array(P), axis=0); n = np.stack([n[:, 1], -n[:, 0]], 1); n /= np.linalg.norm(n, axis=1)[:, None]; Q = P+[(x+dik*a, y+dik*b) for (x, y), (a, b) in list(zip(P, n))[::-1]]
        for k in (-1, 1): q = Polygon([(s.cx+k*x, y) for x, y in Q]).buffer(0); s.g.vlak(q, 0, 9, WIT); s.g.vlak(q, .6, .6, mat)


class Plat:
    """Een plat vlak op diepte `d`, met dezelfde aanroep als een Koepel."""
    def __init__(s, g, d=0.): s.g, s.d = g, d

    def vlak(s, P, uit=0., diep=1., mat=WIT):
        for p in (q for v in (P if isinstance(P, (list, tuple)) else [P]) for q in delen(v)):
            if len(p.interiors) < 2: s.g.vlak(p, uit-s.d, s.d-uit+max(diep, 4) if s.d else diep, mat)
            else: s.g.b.d.append({'g': [[mat, 0, round(s.d-uit, 2), round(s.d-uit+diep, 2), [round(float(v), 2) for x, y in list(e.exterior.coords)[:-1] for v in (x, s.g.H-y)]] for e in (e for V in tegels(p, 14.).values() for e in V)], 'n': 1})


class Lijnen:
    """Het lijnwerk van een figuur, zo bewaard dat uitknippen snel gaat."""
    def __init__(s, naam, vak, blad_=B_76): s.p = np.array(delen(lijnen(blad_, naam, vak, None, .45, .4, dik=.08))); s.b = shapely.STRtree(s.p)

    def intersection(s, v):
        if v.is_empty: return v
        q = s.p[s.b.query(v, 'intersects')]; shapely.prepare(v); w = shapely.contains(v, q); return MultiPolygon([*q[w], *(e for r in shapely.intersection(q[~w], v) for e in delen(r))])


def tafereel(K, D, Z, grond=GOUD, lijf=WI, lijn=BRUIN, u=.4, klein=40., sluit=.9, vul=None):
    """Een geschilderde voorstelling: de getekende lijnen, de omsloten figuren licht en daarachter een effen grond. `vul` is een stuk figuur dat in de plaat niet rondom gesloten is."""
    d = D.intersection(Z.buffer(-.3)); S = unary_union([Polygon(p.exterior) for p in delen(d.buffer(sluit)) if p.area > klein]).buffer(-sluit) if not d.is_empty else d; S = S.union(vul) if vul else S
    K.vlak(Z, u, .6, grond); K.vlak([p for p in delen(S) if p.area > 3], u+.5, .6, lijf); K.vlak([p for p in delen(d) if p.area > .35], u+1., .6, lijn); return Z


def strook(L): return Polygon([(x, y) for y, x, _ in L]+[(x, y) for y, _, x in L[::-1]])


def om_x(p, cx): return scale(p, -1, 1, origin=(cx, 0))


# ---- 1: St. Pieter te Rome ----
def fig_1(g):
    cx = 342; K = Koepel(g, cx, [(146, 74), (152, 84), (160, 92), (170, 101), (180, 110), (190, 119.6), (200, 129), (220, 141), (240, 152), (260, 164.4), (280, 176), (300, 184.4), (320, 192), (340, 199), (360, 205), (380, 211), (400, 217), (420, 223.6), (440, 230), (460, 235), (480, 239.4), (500, 243), (530, 247.4), (560, 251), (590, 253.4), (620, 255), (660, 257), (700, 258), (729, 258.6), (835, 258.6)]); D = Lijnen('1', (76, 116, 608, 838)); K.band(146, 835, 0, 3, WIT); K.snede(8)
    rib = strook([(156, 378, 397), (220, 384.6, 416), (280, 390.4, 431), (340, 396, 443), (400, 401, 451.6), (460, 405, 458), (560, 409, 464), (706, 411, 467.6)]); ribben = [rib, om_x(rib, cx)]; K.vlak(ribben, 3, 3, WIT); rest = D.intersection(box(70, 157, 620, 728.6)); R_ = unary_union(ribben)
    V = [strook([(166, 323, 362), (200, 318, 367)]), Polygon([(326, 224), (360, 224), (368, 277), (355, 274.6), (342, 274), (329, 274.6), (316, 277)]), scale(Point(cx+1, 328).buffer(1), 31, 21), Polygon([(314, 381), (328, 383), (342, 383.6), (358, 383), (371, 380.6), (376, 420), (387, 480), (366, 475), (342, 473.6), (320, 475), (299, 481), (308, 420)]), Polygon([(294, 508), (342, 488), (392, 508), (405, 600), (407, 648), (386, 640), (342, 621), (300, 640), (278, 648), (284, 590)]), Polygon([(cx+62*math.cos(q), 718-64*math.sin(q)) for q in np.linspace(0, math.pi, 30)]+[(cx-62, 728), (cx+62, 728)]),
         Polygon([(405, 166), (435, 166), (459, 200), (416, 200)]), Polygon([(430, 224), (459, 224), (480, 255), (497, 287), (478, 278), (464, 275), (450, 277)]), affinity.rotate(scale(Point(487.6, 328).buffer(1), 29, 21), 14), Polygon([(473, 381), (500, 384), (528, 378), (548, 430), (562, 482), (540, 474), (516, 473), (482, 485), (479, 430)]), Polygon([(474, 510), (520, 488), (571, 512), (586, 590), (590, 645), (560, 632), (530, 621), (490, 636), (470, 660), (474, 590)]), Polygon([(531+56*math.cos(q), 718-64*math.sin(q)) for q in np.linspace(0, math.pi, 30)]+[(475, 728), (587, 728)])]
    for i, z in enumerate(V): tafereel(K, D, z.difference(R_), GOUD if i % 6 in (0, 1, 2, 3) else BL, vul={4: scale(Point(344, 552).buffer(1), 27, 42), 10: scale(Point(531, 566).buffer(1), 22, 36), 11: Polygon([(502, 728), (508, 703), (524, 686), (543, 690), (560, 728)])}.get(i))
    alle = unary_union(V); ster = strook([(562, 429, 451), (704, 430, 452)]); K.vlak(ster, 3.4, .8, BLAUW); K.vlak([p for p in delen(rest.intersection(ster)) if p.area > .5], 4, .8, GOUD); rest = rest.difference(alle).difference(ster)
    K.vlak([p for p in delen(rest.difference(R_)) if p.area > .5], 2, 2, GOUD); K.vlak([p for p in delen(rest.intersection(R_)) if p.area > .5], 5, 2, GOUD)
    K.banden([(729, 732, 3), (732, 735, 5), (735, 739, 8), (739, 742, 6), (742, 746, 10), (746, 749, 4), (804, 808, 5), (808, 814, 9), (814, 819, 12), (819, 823, 9), (823, 830, 13), (830, 835, 16)], 5, WIT); K.vlak([p for p in delen(D.intersection(box(70, 751, 620, 803))) if p.area > .5], 1.6, 1.6, GOUD); K.vlak(D.intersection(box(343, 145, 420, 157)), .8, .8, GOUD)
    for i in range(-14, 15): h = i*6; K.band(824, 829, 15, 3, WIT, h-1.4, h+1.4)
    for y0, y1, r0, r1 in ((118, 121, 87, 85), (121, 130, 80, 80), (130, 133, 83, 90), (133, 140, 90, 112), (140, 143, 114, 114), (143, 147, 104, 78)): Koepel(g, cx, [(y0, r0), (y1, r1)]).band(y0, y1, 0, 6, WIT)


def fig_1a(g):
    cx = 554.5; P = [(y, math.sqrt(280**2-(y-240)**2)) for y in (121, 130, 140, 150, 160, 170, 180, 190, 200, 212, 226)]; K = Koepel(g, cx, [(70, P[0][1]), (120.9, P[0][1])]+P+[(240, 280), (272, 280)], -268); D = Lijnen('1a', (434, 72, 674, 272))
    boog_ = lambda c, rx, ry, s: [(c+s*rx*math.sin(q), 226-ry*math.cos(q)) for q in np.linspace(0, math.pi/2, 24)]
    V = Polygon([(437, 121), (672, 121)]+boog_(672, 72, 93, -1)+boog_(437, 72, 93, 1)[::-1]).buffer(0); K.vlak(V, 0, 10, WIT); med = Point(554, 157).buffer(25.4)
    tafereel(K, D, med, GOUD, klein=20); pan = [Polygon([(521, 182), (588, 182), (586, 219), (522, 219)]).difference(Point(554, 157).buffer(35)), Polygon([(490, 124), (526, 124), (519, 160), (505, 140)]).difference(Point(554, 157).buffer(35)), Polygon([(618, 124), (583, 124), (590, 160), (604, 140)]).difference(Point(554, 157).buffer(35))]; K.vlak(pan, .4, .5, GOUD); alle = unary_union(pan)
    K.vlak([p for p in delen(D.intersection(alle)) if p.area > .4], 1, .6, BLAUW); K.vlak([p for p in delen(D.intersection(V).difference(alle).difference(med)) if p.area > .5], 2.4, 2.4, WIT)
    for x0, x1, L in ((437, 672, ((75, 79, 4), (79, 82, 7), (82, 91, 3), (91, 103, 0), (103, 108, 9), (108, 114, 6), (114, 118, 4), (118, 121, 2))), (497, 613, ((226, 230, 10), (230, 233, 8), (233, 238, 5), (238, 241, 3), (241, 254, 0))), (508, 602, ((254, 258, 6), (258, 263, 4), (263, 268, 2)))):
        for a, b, u in L: K.vlak(box(x0+(10-u if x0 > 480 else 0), a, x1-(10-u if x0 > 480 else 0), b), u, 10+u, WIT)
    for i in range(46): K.vlak(box(438.4+i*5.1, 84.4, 441.4+i*5.1, 89), 5.6, 3, WIT)


# ---- 2: Pantheon ----
def fig_2(g):
    cx, cy, R = 823.5, 355, 212; f = lambda y: math.sqrt(max(R*R-(cy-y)**2, 1)); rijen = [350, 305.5, 263, 225, 197, 177.4]; Y = sorted({152, 156, 160, 166, 172, *rijen, *(a+(b-a)*t for a, b in zip(rijen, rijen[1:]) for t in (.11, .2, .3, .4, .5, .6, .7, .8, .89)), 355}); st = 360/28
    K = Koepel(g, cx, [(152, 58)]+[(y, f(y)) for y in Y if y > 153]+[(357, R), (382, R)]); rad = math.pi/180*K.R; vak = lambda k, y0, y1, a, b, c, d: box((k*st-st/2*a)*rad, y0+(y1-y0)*b, (k*st+st/2*a)*rad, y0+(y1-y0)*c)
    maat = ((.1, .07, .9), (.3, .17, .88), (.48, .28, .86), (.64, .4, .83)); hol = [unary_union([vak(k, y1, y0, 1-w, b, c, 0) for k in range(-7, 1) for y0, y1 in zip(rijen, rijen[1:])]) for w, b, c in maat]; heel = box(-90*rad+3, 152, 90*rad-3, 356); prev = heel
    for i, h in enumerate(hol): K.rol(prev.difference(h), -2.6*i, 3, WIT); prev = h.intersection(heel)
    K.rol(prev, -10.4, 2, BL)
    for p in delen(prev):
        x, y = p.centroid.x, p.centroid.y; b = p.bounds; u, v = (b[2]-b[0])*.46, (b[3]-b[1])*.46; K.rol(Polygon([(x+u*q*math.sin(i*math.pi/8), y+v*q*math.cos(i*math.pi/8)) for i in range(16) for q in (.66 if i % 2 else 1,)]), -8.8, 1.6, GOUD); K.rol(Point(x, y).buffer(min(u, v)*.4, 3), -7.8, 1, GOUD)
    for y in rijen: K.band(y-.7, y+.7, 1.2, 1.2, LEI, st/2, 90)
    for k in range(1, 8): h = (k-.5)*st; K.band(177.4, 350, 1.2, 1.2, LEI, h-.18, h+.18); K.rol([Point(h*rad, y).buffer(1.9, 3) for y in rijen], 2.2, 2.2, LEI)
    K.rol([Point((k-.5)*st*rad, y).buffer(1.7, 3) for k in range(-6, 1) for y in rijen[:-1]], .9, .9, GOUD)
    for k in range(-6, 1): h = (k-.5)*st; K.band(153, 177, 2, 2, WIT, h-1.6, h+1.6)
    K.banden([(357, 360, 3), (360, 363, 7), (363, 367, 5), (367, 371, 1), (371, 374, 4), (374, 378, 7), (378, 382, 3)], 6, WIT); O = Koepel(g, cx, [(134, 44.5), (152, 44.5)]); O.band(134, 152, 0, 5, WIT); O.banden([(134, 137, 3), (149, 152, 3)], 4)
    trap = [q for y1, y0 in zip(rijen, rijen[1:]) for i, (w, b, c) in enumerate(maat) for q in ((y1+(y0-y1)*b, 2.6*i), (y1+(y0-y1)*b, 2.6*(i+1)))]+[q for y1, y0 in zip(rijen, rijen[1:]) for i, (w, b, c) in list(enumerate(maat))[::-1] for q in ((y1+(y0-y1)*c, 2.6*(i+1)), (y1+(y0-y1)*c, 2.6*i))]; hoogten = sorted([(y, 0) for y in (352, *rijen, 170, 164, 158)]+trap, key=lambda q: -q[0]); nn = lambda y: ((f(y))/R, (cy-y)/R); bi = lambda s, k=1: [(cx+s*(f(y)+k*u*nn(y)[0]), y-k*u*nn(y)[1]) for y, u in hoogten]
    L = [(611.5, 388), (611.5, 355)]+bi(-1)+[(779, 152), (779, 137), (768, 139), (764, 143), (740, 147), (715, 156), (690, 171), (668, 189), (650, 200), (650, 210), (638, 210), (638, 218), (627, 218), (627, 225), (617, 225), (617, 234), (605, 234), (605, 242), (595, 242), (595, 249), (584, 249), (584, 253), (601, 253), (601, 268), (560, 268), (560, 308), (572, 308), (582, 314), (587, 325), (587, 360), (567, 360), (569, 388)]
    M = [(1035.5, 383), (1035.5, 355)]+bi(1)+[(868, 152), (868, 137), (878, 139), (885, 143), (906, 148), (935, 158), (965, 176), (992, 201), (1018, 228), (1037, 256), (1046, 280), (1050, 310), (1050, 383)]
    for q in (L, M): v = Polygon(q).buffer(0); g.vlak(v, 0, 8, N); g.vlak(v, .6, .6, LEI)
    for k in (-1, 1): g.vlak(Polygon(bi(k)+bi(k, 0)[::-1]).buffer(0), -1, 2.6, ZWART)
    g.vlak(box(567.6, 308, 587, 360), -7, 2, N)
    for s in (-1, 1): g.vlak(Polygon([(cx+s*x, y) for x, y in ((38.5, 133), (62, 135.4), (60, 140), (44.5, 138))]), 2, 9, N)


# ---- 3 en 4: S. Maria te Busto Arsizio ----
def veld_34(g, kant):
    cx = 820; K = Koepel(g, cx, [(464, 332), (490, 344), (520, 357), (550, 369), (580, 380), (610, 390), (640, 399), (670, 408), (700, 415), (730, 421), (760, 425), (781, 427), (795, 427), (832, 427)], -394); D = Lijnen('3', (632, 466, 1032, 834)); H_ = box(600, 464, cx, 840) if kant < 0 else box(cx, 464, 1040, 840); 
    vol = Polygon([(636, 467), (1022, 467), (1022, 795), (1027, 795), (1027, 831), (634, 831), (634, 795), (636, 795)]).intersection(H_); K.vlak(vol, 0, 8, WIT); d_ = lambda v: [p for p in delen(D.intersection(v.intersection(H_))) if p.area > .4]; veld = Polygon([(700, 467), (946, 467), (958, 520), (969, 600), (979, 700), (982, 781), (656, 781), (661, 700), (676, 600), (689, 520)]).intersection(H_); raam = box(766, 636, 874, 765).union(box(750, 634, 890, 653)).union(box(706, 765, 946, 781)); Z = Polygon([(705, 662), (735, 658), (747, 690), (757, 765), (735, 776), (700, 773), (690, 740), (683, 716), (683, 690)]) if kant < 0 else Polygon([(893, 668), (925, 660), (958, 676), (965, 692), (945, 718), (940, 740), (955, 765), (945, 778), (898, 772), (902, 730), (890, 706)])
    K.vlak(veld, .3, .5, GE); K.vlak(raam.intersection(H_), 3, 3.4, WIT); friezen = unary_union([box(634, 795, 1028, 806), box(634, 811, 1028, 831)]).intersection(H_); K.vlak(friezen, .3, .5, GE); K.vlak(d_(friezen), 1, .6, BRUIN); vv = veld.difference(raam).difference(Z)
    kolom = Polygon([(762, 467), (788, 467), (783, 560), (778, 622), (752, 622), (757, 560)]) if kant < 0 else Polygon([(858, 520), (892, 520), (896, 556), (858, 556)]); rijen = unary_union([box(640, a, 821, b) for a, b in ((524, 556), (626, 660), (738, 775))]) if kant < 0 else Polygon()
    K.vlak(d_(vv.intersection(kolom.union(rijen))), 1, .6, BRUIN if kant < 0 else BLAUW); K.vlak(d_(vv.difference(kolom.union(rijen))), 1, .6, BLAUW if kant < 0 else BRUIN); tafereel(K, D, Z, GE, WI, BRUIN, .9)
    ring_ = lambda a, b: ring_v(819.5, 694, a, b, 48).intersection(H_); K.vlak(Point(819.5, 694).buffer(38, 16).intersection(H_), 3.4, .6, GLAS); K.vlak(ring_(46, 38), 5.4, 2.6, WIT); K.vlak(d_(ring_(46.4, 37.6)), 6, .8, GOUD); K.vlak([box(750, 636, 890, 640).intersection(H_), box(754, 640, 886, 646).intersection(H_), box(766, 646, 874, 650).intersection(H_)], 6, 3.4, WIT); K.vlak(d_(box(748, 634, 892, 653)), 6.6, .8, GOUD); K.vlak(d_(raam.difference(Point(819.5, 694).buffer(47)).difference(box(740, 630, 900, 654))), 3.8, 1, GOUD)
    kr = box(752, 606, 888, 634).intersection(H_).union(box(873, 655, 893, 764) if kant > 0 else box(746, 690, 766, 764)).difference(Z); K.vlak(d_(kr), 1.8, .9, GROEN)
    if kant < 0: K.vlak(Polygon([(636, 467), (653, 467), (653, 778), (636, 778)]), 2.4, 2.4, WIT); K.vlak(box(653, 467, 656, 795), 1, 1, GOUD)
    else: s = Polygon([(988, 484), (1019, 484), (1020, 777), (985, 777)]); K.vlak(s, 1.4, 1.4, GE); K.vlak(d_(s), 2, .7, BLAUW); K.vlak([Polygon([(984, 467), (988, 467), (984.6, 795), (980.6, 795)]), box(1020.4, 467, 1023, 795)], 3, 3, GOUD)
    K.vlak([box(634, 781, 1028, 784).intersection(H_), box(634, 806, 1028, 811).intersection(H_)], 2.6, 2.6, WIT)


def fig_3(g): veld_34(g, -1)


def fig_4(g): veld_34(g, 1)


# ---- 5: Tribunal de Commerce te Parijs ----
def fig_5(g):
    cx = 341; K = Koepel(g, cx, [(926, 59), (930, 68), (936, 80), (942, 89), (950, 101), (958, 111), (968, 122), (980, 133.6), (992, 143), (1004, 150.6), (1018, 157.6), (1032, 163), (1048, 167.6), (1064, 170.6), (1080, 172.6), (1098, 174), (1116, 174.6), (1158, 174.6)]); D = Lijnen('5', (160, 820, 526, 1192)); d_ = lambda v: [p for p in delen(D.intersection(v)) if p.area > .4]
    ovaal = [scale(Point(340.6, 980).buffer(1, 16), 38, 27), affinity.rotate(scale(Point(244, 981).buffer(1, 16), 34, 20), -52), affinity.rotate(scale(Point(436.6, 981).buffer(1, 16), 34, 20), 52)]; acht = lambda c, b, y0, y1, k: Polygon([(c-b+k, y0), (c+b-k, y0), (c+b, y0+k*.6), (c+b, y1-k*.6), (c+b-k, y1), (c-b+k, y1), (c-b, y1-k*.6), (c-b, y0+k*.6)]); T = [acht(340.6, 57, 1044, 1088, 22), Polygon([(200, 1045), (242, 1045), (254, 1056), (253, 1072), (238, 1087), (194, 1087), (178, 1074), (180, 1060)])]
    ramen = unary_union(ovaal); K.snede(5, 946, 1012); K.vlak(K.omtrek().difference(ramen), 0, 6, WIT); K.vlak(ovaal, -4, 1.4, GLAS); veld = K.omtrek().intersection(box(100, 926, 600, 1116))
    for t in T: tafereel(K, D, t, BL, klein=25)
    links = veld.intersection(box(100, 900, 412, 1116)).difference(ramen).difference(unary_union(T)); K.vlak(d_(links), 1.8, 1.8, GOUD); K.vlak(d_(veld.difference(box(100, 900, 412, 1116)).difference(ramen)), 1.8, 1.8, WIT); K.vlak(d_(ramen), -2, 1.4, LEI)
    fries = box(164, 1117, 342, 1151); K.vlak(d_(fries.intersection(K.omtrek())), 1.8, 1.8, GOUD); K.vlak(D.intersection(box(342, 1117, 412.5, 1151)), 1, 1, WIT); K.banden([(1116, 1118, 1), (1151, 1154, 5), (1154, 1158, 8)], 6)
    B = Koepel(g, cx, [(1158, 181), (1190.6, 181)]); B.band(1158, 1190.6, 0, 6, WIT); B.banden([(1160, 1163, 6), (1163, 1168, 3), (1182, 1185, 3), (1185, 1190.6, 6)], 5)
    L = Koepel(g, cx, [(880, 56), (926, 56)]); L.band(880, 926, 0, 4, WIT); L.vlak(d_(box(284, 881, 398, 926)), 1.2, 1.2, GOUD); L.banden([(880, 883, 3), (922, 926, 3)], 3)
    li = Polygon([(160, 1190), (139, 1190), (139, 1163), (120, 1163), (109, 1144), (140, 1140), (143, 1092), (136, 1088), (130, 1080), (142, 1060), (143, 1030), (131, 1019), (143, 1010), (146, 995), (143, 965), (153, 958), (188, 1001), (180, 1024), (172, 1050), (167, 1090), (166, 1117), (166, 1158), (160, 1160)]); re = Polygon([(522, 1190), (541, 1190), (541, 1095), (543, 1088), (552, 1078), (549, 1068), (538, 1058), (538, 1030), (549, 1018), (540, 1006), (538, 965), (530, 958), (494, 1001), (502, 1024), (510, 1050), (515, 1090), (516, 1117), (516, 1158), (522, 1160)])
    kap = Polygon([(226, 948), (252, 929), (281, 916), (281, 880), (285, 880), (285, 926), (262, 938), (240, 951), (232, 956)])
    for v in (li, re, kap, om_x(kap, cx)): g.vlak(v, 0, 9, N); g.vlak(v, .6, .6, LEI)
    g.vlak(box(160, 874, 522, 880), 1, 9, HOUT)
    for s in (-1, 1): g.vlak(Polygon([(cx+s*x, y) for x, y in ((181, 880), (177, 880), (110, 948), (113, 951))]), 0, 6, HOUT); g.vlak(Polygon([(cx+s*x, y) for x, y in ((174, 880), (195, 880), (195, 876), (184, 866), (178, 870))]), 0, 8, HOUT)


# ---- 6: vlakke hangkoepel ----
def fig_6(g):
    cx, cy, R = 817, 1062.4, 181.6; f = lambda y: math.sqrt(R*R-(cy-y)**2); rijen = ((914.6, 926), (901, 910), (892, 898.6), (885.4, 890)); Y = sorted({880.9, 881, 881.6, 883, *(v for a, b in rijen for v in (a, b, a+(b-a)*.25, a+(b-a)*.75)), 928, 930}); K = Koepel(g, cx, [(y, f(y)) for y in Y]); rad = math.pi/180*K.R; st = 360/28
    c1, c2 = [unary_union([box(((k+.5)*st-w)*rad, a+(b-a)*t, ((k+.5)*st+w)*rad, b-(b-a)*t) for k in range(-7, 7) for a, b in rijen]) for w, t in ((4.5, 0.), (3., .25))]; heel = box(-90*rad+3, 880.9, 90*rad-3, 930); K.rol(heel.difference(c1), 0, 4, WIT); K.rol(c1.difference(c2), -2, 3, GE); K.rol(c2, -3.6, 2, BLAUW)
    B = Koepel(g, cx, [(930, 125), (942, 125)]); B.band(930, 942, 0, 5, WIT); B.banden([(930, 932, 2), (932, 935, 5), (935, 938, 8)], 5); rp = 175.4; P = Koepel(g, cx, [(y, math.sqrt(rp**2-(y-1060)**2)) for y in (942, 950, 960, 975, 990, 1010, 1030, 1060)]); D = Lijnen('6', (655, 880, 982, 1100))
    hoek = box(693, 942, 941, 1060).difference(Point(cx, 1060).buffer(116.6, 32)); P.vlak(hoek, 0, 6, WIT); bin_ = hoek.intersection(box(699.6, 955, 936, 1050)).difference(Point(cx, 1060).buffer(133, 32)); pan = [bin_.intersection(box(690, 900, cx, 1060)), bin_.intersection(box(cx, 900, 950, 1060))]
    for p in pan: tafereel(P, D, p, BL, WI, BRUIN, .4, 6, .6)
    P.vlak([p for p in delen(D.intersection(hoek).difference(unary_union(pan))) if p.area > .5], 1.6, 1.6, GOUD); g.boog(cx, 1060, 116.6, 'r2+2 k3+2 r2.4-1 k2+1 r.6', -124, 0, 180); g.vlak(Point(cx, 1060).buffer(116.6, 32).difference(Point(cx, 1060).buffer(106.6, 32)).intersection(box(690, 900, 950, 1060)), -124, 8, WIT)
    for s in (-1, 1):
        q = lambda P_: Polygon([(cx+s*x, y) for x, y in P_]); v = q([(0, 873), (20, 873.4), (40, 875.6), (60, 880), (80, 886.6), (100, 895), (117, 904), (135, 915.4), (146, 922), (150, 922), (150, 954), (125, 954), (125, 930)]+[(f(y), y) for y in (928, 920, 910, 900, 892, 886, 882)]+[(0, 880.8)]); g.vlak(v, 0, 9, N); g.vlak(v, .6, .6, LEI)
        g.vlak(q([(119.6, 954), (150, 954), (150, 1061), (119.6, 1061)]), -2, 122, WIT); r = q([(125, 960), (146, 960), (146, 1054), (125, 1054)]); g.vlak(r, -1.2, 1, GE); rand_(g, r, 'r1.2+2 k1.4+1 r1', -2, 0, WIT)
        for y0, y1, a in ((1061, 1064, 8), (1064, 1067, 10), (1067, 1071, 7), (1071, 1075, 4), (1075, 1078, 1), (1078, 1089, 0)): g.vlak(q([(119.6-a*1.6, y0), (150+a*1.2, y0), (150+a*1.2, y1), (119.6-a*1.6, y1)]), a, 124+a, WIT)


# ---- 7: S. Maria del Popolo te Rome ----
def fig_7a(g):
    c = (cx, cy) = (340.6, 1253); k = 196/(232**2-47**2); K = Schol(g, cx, cy, (47**2*k+196, 0, 0, -k, -k)); D = Lijnen('7a', (104, 1180, 576, 1488)); half = Point(c).buffer(231.6, 40).intersection(box(0, cy, 999, 1600)); ring_ = lambda a, b: half.intersection(Point(c).buffer(a, 40)).difference(Point(c).buffer(b, 40)); K.vlak(ring_(231.6, 47.4), 0, 5, WIT); d_ = lambda v: [p for p in delen(D.intersection(v)) if p.area > .4]
    taart = lambda h0, h1: Polygon([c]+[(cx+300*math.sin(math.radians(h)), cy+300*math.cos(math.radians(h))) for h in np.linspace(h0, h1, 12)]); mooi = taart(-59, 11.6); T = [taart(-56, -34).intersection(ring_(208, 147)), taart(-8.6, 8.8).intersection(ring_(208, 148)), taart(-26.6, -18.4).intersection(ring_(207, 148)), taart(-52, -37).intersection(ring_(133, 118)), taart(-9, 9).intersection(ring_(134, 119))]
    for i, t in enumerate(T): tafereel(K, D, t, BL if i != 2 else GOUD, klein=25)
    V = unary_union(T); K.vlak([p for p in delen(mooi.intersection(ring_(231, 104)).difference(V))], .4, .5, GE); K.vlak(d_(mooi.intersection(ring_(231, 138)).difference(V)), 1.4, 1, ROOD); K.vlak(d_(mooi.intersection(ring_(138, 104)).difference(V)), 1.4, 1, BLAUW); K.vlak(d_(ring_(231, 104).difference(mooi)), 1.6, 1.6, GOUD); K.vlak(d_(ring_(104, 48)), 1.6, 1.6, GOUD); rand = Point(c).buffer(236, 40).difference(Point(c).buffer(231.6, 40)).intersection(box(0, cy, 999, 1600)); g.vlak(rand, 4, 12, WIT)
    m = Point(c).buffer(46.6, 24); W = Plat(g, 196); W.vlak(m, 0, 4, BL); tafereel(W, D, m.buffer(-1.6), BL, klein=30); W.vlak(ring_v(cx, cy, 49.6, 45.6, 48), 3, 7, GOUD)


def fig_7b(g):
    cx = 563.4; K = Koepel(g, cx, [(1101, 13), (1105, 26), (1110, 40), (1115, 51), (1120, 61), (1126, 70), (1134, 79), (1144, 88), (1156, 96), (1168, 102), (1180, 106.6), (1192, 109.6), (1206, 111), (1212, 111), (1241, 111)]); D = Lijnen('7b', (560, 1098, 712, 1242)); r = box(cx+.2, 1100, 700, 1240); K.vlak(r, 0, 5, WIT); K.vlak([p for p in delen(D.intersection(r).intersection(box(560, 1100, 700, 1211))) if p.area > .4], 1.8, 1.8, GOUD)
    K.banden([(1212, 1215, 2), (1215, 1219, 5), (1219, 1223, 3), (1231, 1233, 2), (1233, 1236, 4)], 5, WIT, 0, 90); v = Polygon([(cx+.4, 1086), (cx+16, 1086), (708, 1147), (706, 1158), (694, 1163), (694, 1188), (703, 1190), (694, 1200), (693, 1240), (674.6, 1240), (674.6, 1206), (673, 1192), (670, 1180), (665.6, 1168), (659.6, 1156), (651.6, 1144), (642.6, 1134), (633.6, 1126), (624.6, 1120), (614.6, 1115), (603.6, 1110), (589.6, 1105), (576.6, 1101), (cx+.4, 1100)]); g.vlak(v, 0, 8, N); g.vlak(v, .6, .6, LEI)


# ---- 8: S. Magno te Legnano ----
def fig_8(g):
    cx = 816.6; prof = [(1206, 27), (1210, 36), (1215, 47), (1220, 57), (1228, 71), (1238, 87), (1250, 102), (1265, 117), (1278, 128), (1292, 138), (1306, 147), (1322, 154), (1338, 159.6), (1354, 163), (1370, 164.6), (1384, 165)]; K = Koepel(g, cx, prof); K.snede(7); D = Lijnen('8', (630, 1060, 1004, 1474)); d_ = lambda v: [p for p in delen(D.intersection(v)) if p.area > .4]; raam = Point(816, 1360).buffer(13.4, 12); raam2 = scale(Point(701, 1360).buffer(1, 12), 7.6, 12); K.vlak(K.omtrek().difference(raam).difference(raam2), 0, 3, WIT); K.vlak([raam, raam2], -4, 1.4, GLAS)
    sier_ = Polygon([(800, 1215), (820, 1212), (822, 1338), (834, 1338), (834, 1380), (767, 1380), (770, 1320), (776, 1280), (786, 1245)]).union(Polygon([(790, 1212), (780, 1240), (762, 1278), (746, 1330), (739, 1380), (668, 1380), (672, 1340), (685, 1296), (706, 1264), (738, 1236), (770, 1216)])).difference(raam.buffer(1)).difference(raam2.buffer(1)); K.vlak(sier_, .4, .5, GE); K.vlak(d_(sier_), 1.1, .6, BLAUW); K.vlak(d_(K.omtrek().difference(sier_).difference(raam).difference(raam2).intersection(box(600, 1207, 1010, 1381))), 2.2, 2.2, GOUD)
    G_ = Koepel(g, cx, [(1384, 160), (1473, 160)]); G_.snede(6, 1384, 1412); op = [(c, b) for c, b in ((645.6, 0), (675, 8), (700, 8.6), (727, 8.6), (780, 12.6), (816.6, 13), (853, 12.6), (908, 7.6), (932, 8), (957.6, 7.6)) if b]; nis = [Polygon([(c-b, 1457), (c-b, 1424)]+[(c-b*math.cos(q), 1424-12*math.sin(q)) for q in np.linspace(0, math.pi, 12)]+[(c+b, 1424), (c+b, 1457)]) for c, b in op]; N_ = unary_union(nis)
    G_.vlak(G_.omtrek().difference(N_), 0, 5, WIT); G_.vlak([n.buffer(1) for n in nis], -9, 3, WIT); G_.vlak(d_(N_.intersection(box(600, 1400, 1100, 1430))), -7.6, 1.6, GOUD); G_.vlak(d_(N_.intersection(box(600, 1430, 1100, 1458))), -1, 2, BRUIN); G_.vlak(d_(box(640, 1401, 1000, 1458).difference(N_).intersection(G_.omtrek())), 1.4, 1.4, GOUD); G_.banden([(1384, 1387, 7), (1387, 1391, 4), (1391, 1395, 8), (1395, 1399, 5), (1399, 1401, 2), (1459, 1462, 2), (1462, 1467, 5), (1467, 1473, 8)], 5)
    LA = Koepel(g, cx, [(1062.6, 3), (1065, 10), (1069, 16), (1075, 21), (1082, 24), (1089, 25), (1207, 25)]); LA.band(1062.6, 1207, 0, 2, WIT); LA.snede(3, 1066, 1207); LA.vlak(d_(box(791, 1089, 842, 1170)), 1.2, 1.2, GOUD); LA.banden([(1088, 1091, 2), (1172, 1175, 2), (1175, 1180, 4), (1194, 1198, 4), (1198, 1207, 2)], 3)
    for s in (-1, 1): x = lambda a: cx+s*a; g.vlak(Polygon([(x(a), y) for a, y in ((161.6, 1347), (179, 1347), (179, 1371), (164.6, 1371))]).difference(Polygon([(x(a), y) for a, y in ((160, 1349.6), (176.6, 1349.6), (176.6, 1368.6), (160, 1368.6))])), 0, 9, N); nis_ = Polygon([(x(a), y) for a, y in ((160, 1412), (170, 1416), (177, 1426), (178, 1459), (160, 1459))]); g.vlak(nis_, 0, 9, N); g.vlak(nis_, .6, .6, LEI)


@blad(B_76, 'Koepelgewelven', (-16, -8), 1556)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_1a, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7a, fig_7b, fig_8): f(g)
