"""Deel I, plaat 53: arcaden op zuilen en penanten in baksteen en natuursteen, met kapitelen, voeten en doorsneden."""
import re
from i_23_zuilarcaden import *


# ---- Hulpen ----
def op_maat(tekst, k):
    """Leden uit een groter getekend detail op de schaal van de figuur."""
    return re.sub(r'\d*\.?\d+', lambda m: f'{float(m[0])*k:.2f}', tekst)


def om_as(c, u, h, z=0):
    """De matrix die een stuk h graden om een staande as draait; de as staat `u` voor de muur."""
    a = math.radians(h); return [round(v, 5) for v in (math.cos(a), -math.sin(a), 0, c, math.sin(a), math.cos(a), 0, -u, 0, 0, 1, z)]


def achtkant(g, c, u, lagen_, mat=N, kant=0, vloei_=0):
    """Een blok om een staande as dat van vierkant naar achtkant verloopt: lagen_ = [(y, halve breedte, halve breedte van het voorvlak), ...]
    van boven naar beneden; met kant=-1 alleen de linkerhelft, met vloei_=1 zonder ribben tussen de lagen."""
    def stuk(h, ya, yb, da, db, wa, wb, twee=1, half=0, binnen=0):
        H = yb-ya; s = (da-db)/H; p = [(-wb, 0), (0 if half else wb, 0), (0 if half else wa, H), (-wa, H)]; p = [q for i, q in enumerate(p) if math.dist(q, p[i-1]) > .02]
        if max(wa, wb) > .05: g.b.d.append({'g': [[mat, 0, round(-db, 3), round(db, 3) if twee else round(-binnen, 3), [round(v, 2) for q in p for v in q], round(-s, 5), round(s, 5) if twee else 0, 1]], 'm': om_as(c, u, h, round(g.H-yb, 2))})

    def maak():
        for (ya, wa, fa), (yb, wb, fb) in zip(lagen_, lagen_[1:]):
            d = [(v+f)/math.sqrt(2) for v, f in ((wa, fa), (wb, fb))]; e = [(v-f)/math.sqrt(2) for v, f in ((wa, fa), (wb, fb))]
            if kant: stuk(0, ya, yb, wa, wb, fa, fb, 1, 1); stuk(-90, ya, yb, wa, wb, fa, fb, 0); [stuk(h, ya, yb, *d, *e, 0, 0, max(e)) for h in (-45, -135)]
            else: stuk(0, ya, yb, wa, wb, fa, fb); stuk(90, ya, yb, wa, wb, fa, fb); [stuk(h, ya, yb, *d, *e) for h in (45, -45)]
    glad(g, maak) if vloei_ else g.samen(maak)


def doos(g, x0, x1, d0, d1, onder, tekst, mat=N):
    """Een vrijstaand blok met leden rondom; d0 en d1 zijn de diepten van voor- en achterkant. Geeft de bovenkant."""
    q = leden(tekst); m = min(0, min(v for _, v in q)); top = onder-q[-1][0]; i = m-min(3, (x1-x0)/2+m-1, (d1-d0)/2+m-1); d = [(v, g.H-onder+z) for z, v in q]+[(i, g.H-top), (i, g.H-onder)]; d = [e for j, e in enumerate(d) if e != d[j-1]]
    g.zet(mat, 5, [round(v, 1) for p in ((x1, d1), (x1, d0), (x0, d0), (x0, d1)) for v in p], 1, [round(v, 1) for e in d for v in e]); k = -i-.5; g.vlak((x0+k, top, x1-k, onder), -d0-k, d1-k, mat); return top


def omheen(g, weg, onder, tekst, mat=N):
    """Leden om een gesloten plattegrond heen (van rechts achter via voor naar links), met de kern gevuld."""
    q = leden(tekst); i = min(0, min(v for _, v in q))-3; top = onder-q[-1][0]; d = [(v, g.H-onder+z) for z, v in q]+[(i, g.H-top), (i, g.H-onder)]; d = [e for j, e in enumerate(d) if e != d[j-1]]
    g.zet(mat, 5, [round(v, 1) for p in weg for v in p], 1, [round(v, 1) for e in d for v in e]); [plan(g, k, onder, top, mat) for k in delen(Polygon(weg).buffer(i+.5, join_style=2))]; return top


def afgekant(x0, x1, d0, d1, b, links=1, rechts=1):
    """Plattegrond van een pijler met schuine hoeken, in de volgorde voor omheen()."""
    a, e = b*links, b*rechts; p = [(x1, d1-e), (x1, d0+e), (x1-e, d0), (x0+a, d0), (x0, d0+a), (x0, d1-a), (x0+a, d1), (x1-e, d1)]; return [q for i, q in enumerate(p) if q != p[i-1]]


def rolpijler(x0, x1, d0, d1, r):
    """Plattegrond van een vierkante pijler met een rondstaf op elke hoek, met een smalle groef aan weerszijden."""
    m = 2*r+.6; q = box(x0, d0, x1, d1).buffer(-r).buffer(r, quad_segs=7); K = [(x, y, i, j) for x, i in ((x0, 1), (x1, -1)) for y, j in ((d0, 1), (d1, -1))]
    return q.difference(unary_union([Point(*w).buffer(1.9, quad_segs=3) for x, y, i, j in K for w in ((x+i*m, y), (x, y+j*m))]))


def viervlak(g, P, mat=N):
    """Een lichaam met vier driehoekige vlakken; P = vier punten (x, diepte, hoogte vanaf de onderkant van de plaat)."""
    a, b, c, d = P; u, w, v = [[(q[i]-p[i])/10 for i in range(3)] for p, q in ((a, b), (c, d), (a, c))]; k = u[0]*(w[1]*v[2]-w[2]*v[1])-w[0]*(u[1]*v[2]-u[2]*v[1])+v[0]*(u[1]*w[2]-u[2]*w[1])
    if k < 0: return viervlak(g, (b, a, c, d), mat)
    g.b.d.append({'g': [[mat, 0, 0, 0, [0, 0, 10, 0, 0, 10], 0, 1, 1]], 'm': [round(q, 5) for i in range(3) for q in (u[i], w[i], v[i], a[i])]})


def stopje(g, hoek, h, y, mat=N):
    """Een piramidevormige aanloop onder een schuine kant: `hoek` = drie punten (x, diepte) met de buitenhoek in het midden, staand op hoogte y."""
    a, b, c = hoek; z = g.H-y; viervlak(g, ((*a, z), (*c, z), (*b, z), ((a[0]+c[0])/2, (a[1]+c[1])/2, z+h)), mat)


def metselring(g, cx, cy, r0, r1, n, a, e, zone, diep, uit=0, voeg=.8, mat=BAK):
    """Een ring boogstenen van a naar e graden, gesneden op `zone`."""
    g.boogstenen(cx, cy, r0, r1, n, uit, a, e, voeg, mat, diep, buiten=zone)


def voegring(g, cx, cy, r0, r1, a, e, zone, diep, uit=-.9, mat=MORTEL): ringband(g, cx, cy, [(r0, r1, uit)], a, e, zone, .4-diep, mat)


DEKSEL = 'r.1+3.5 t6.9+3 r1.4+2.6 p.8-1 r6.8-.6 r.1+8 p4+3.4 r11.9'
AFLOOP = [(347, 36.5, 36.3), (349, 36.1, 28), (352, 35.4, 23.5), (357, 34.2, 19), (363, 33, 16.4), (370, 32.2, 14.6), (377, 31.6, 13.4)]


def blokkapiteel(g, c, u, top, k):
    """Kapiteel a: een vierkant dekstuk dat met uitgeholde hoeken naar de ronde schacht verloopt; k is de schaal ten opzichte van het detail."""
    y = lambda v: top+(v-315)*k; w = 36.5*k; doos(g, c-w, c+w, -u-w, -u+w, y(347), op_maat(DEKSEL, k)); achtkant(g, c, u, [(y(v), a*k, f*k) for v, a, f in AFLOOP], vloei_=1); g.draai(c, y(386.5), 31*k, op_maat('t9.5+5.6', k), u); return y(386.5)



# ---- Fig. 1: bogen van natuursteen en baksteen ----
def fig_1(g):
    # 1: ronde bogen met afwisselend blokken en groepjes baksteen, op ronde zuilen; a is het kapiteel groter.
    p, C, r, R, Y, T, u = (69, 332.6), 200.8, 109.2, 132.6, 283.4, 46, -23; S = 263.6; X = (8, 373); A = (C-S, C, C+S); Z = [box(X[0], 0, p[0], Y), box(p[0], 0, p[1], Y), box(p[1], 0, X[1], Y)]; K = [Point(a, Y).buffer(138.4, quad_segs=45) for a in A]
    for a, z in zip(A, Z):
        voegring(g, a, Y, r+1.3, R, 180, 0, z, T-1); g.boogstenen(a, Y, r, R, 1, 0, 95, 85, .9, N, T, buiten=z)
        for s in (1, -1): t = lambda v: 90-s*v; [g.boogstenen(a, Y, r, R, 1, 0, max(t(i), t(j)), min(t(i), t(j)), .9, N, T, buiten=z) for i, j in ((16, 27), (38, 48.5), (59.5, 70), (80, 90))]; [metselring(g, a, Y, r, R, 3, max(t(i), t(j)), min(t(i), t(j)), z, T) for i, j in ((5, 16), (27, 38), (48.5, 59.5), (70, 80))]
        voegring(g, a, Y, R, 137.6, 180, 0, z, T-1); metselring(g, a, Y, R+.2, 138.2, 30, 180, 0, z, T)
    [baksteen_(g, (X[0], y0, X[1], y1), 19.6, (y1-y0)/2, 19.7, K, 0, .9, T) for y0, y1 in ((118, 131), (143.4, 155), (167, 179), (191, 203), (215, 226.6))]
    for y0, y1, xs in ((131, 143.4, (14.5, 32.5, 57, 87, 101, 131, 162, 192, 210.5, 245, 274, 298, 315, 341, 367)), (155, 167, (21, 47, 77, 101, 124, 286, 299, 328, 349)), (179, 191, (56, 67.5, 92, 317, 347)), (203, 215, (69, 331)), (226.6, 241, ())): voegwerk(g, (X[0], y0, X[1], y1), [(x, y0, x, y1) for x in xs], unary_union(K), 0, 2.2, T, 2.8, .7)
    for c in p:
        y = blokkapiteel(g, c, u, Y, .514); g.draai(c, 433, 17.2, [(0, 0), (433-y+1, -1)], u); g.draai(c, 451.5, 18.4, 't8.2+3.4 r1-.6 s2.6+.9 r.8 t5+1.8 r1.2-.6', u); doos(g, c-22.8, c+22.8, -u-22.8, -u+22.8, 459.6, 'r8.2')
    grond(g, 28, 373, 459.6, 14, 60); c = 201.5; blokkapiteel(g, c, 0, 315, 1); g.draai(c, 405, 31, 'r19', 0); g.vlak((156.6, 306, 246.4, 315.2), 45, 45)


# ---- Fig. 2: pijler met twee uitwerkingen ----
def fig_2(g):
    # 2: links een pijler met schuine kanten, rechts met ronde hoekstaven; boven de geboorte, in het midden de doorsnede.
    c, u, D = 497.5, -38.5, 77; L = [(c, 0), (478, 0), (460, 18), (460, 59), (478, D), (c, D)]; P = rolpijler(458, 537, 0, D, 6).intersection(box(c, -1, 600, 99)); V = lambda w: [(c, -w), (c-38.5-w, -w), (c-38.5-w, D+w), (c, D+w)]; W = lambda w: [(c, D+w), (c+38.5+w, D+w), (c+38.5+w, -w), (c, -w)]
    # links: kapiteel, schacht en voet
    plan(g, L, 264, 237.6); omloop(g, L, 247, 'k2+2.4 r4.6 h2.8-1.8'); lg = [(200.4, 41.5, 41.3), (207, 41.5, 40), (215, 41.5, 39), (222, 41.5, 37.4), (228, 41.3, 34.4), (233, 40.8, 29.5), (236, 40, 25), (238, 39, 20.6)]; achtkant(g, c, u, lg, N, -1, 1)
    F = Polygon([(c, 200.6), *[(c-f+.5, y) for y, _, f in lg], (c, 238)]); a = Polygon([(c, 206.6), (466, 206.6), (466.4, 217), (468.4, 224), (472, 230), (478, 234), (c, 234)]); b = Polygon([(c, 209.8), (469.4, 209.8), (469.6, 217), (471.4, 222.6), (474.6, 227.4), (479.4, 230.6), (c, 230.6)]); [g.vlak(d, 4.8, -2) for q in (F.difference(a), b) for d in delen(q)]
    omloop(g, V(3), 200.6, 'p11.6+8.6 r1+1.2 r5.6'); plan(g, V(1.4), 200.6, 182.4); i = len(g.b.d); g.sier('touw', 6, (455, 189.4, c, 200.2), 0, 2.4); scheef(g, i, 200.6, 3, 189, 11.6)
    plan(g, L, 384, 348); achtkant(g, c, u, [(383, 37.6, 19.6), (386, 39, 19.8), (389.6, 39.2, 20), (392, 41, 21.4), (395, 43.6, 23.8), (398.4, 45.6, 26), (401, 46, 26.6)], N, -1, 1); achtkant(g, c, u, [(401, 46, 26.6), (404, 48.6, 29), (426, 48.6, 29)], N, -1); plan(g, [(c, -10.1), (448.9, -10.1), (448.9, D+10.1), (c, D+10.1)], 457, 426); stopje(g, ((468.5, -10.1), (448.9, -10.1), (448.9, 9.5)), 9.4, 426)
    # rechts
    [plan(g, list(d.exterior.coords)[:-1], *y) for d in delen(P) for y in ((264, 228), (366, 350))]; plan(g, W(.6), 243, 236); plan(g, W(1.2), 236.4, 203.6)
    F = Polygon([(c, 204), (537.4, 204), (537.4, 228), (531.5, 229), (526.4, 232.4), (522.6, 237), (521, 243.6), (c, 243.6)]); a = Polygon([(c, 210.6), (528.6, 210.6), (528.6, 224.4), (522, 226.6), (517.4, 231), (515.4, 237.8), (c, 237.8)]); b = Polygon([(c, 213.8), (525.4, 213.8), (525.4, 222), (519.6, 224.4), (514.6, 229), (512.6, 234.6), (c, 234.6)]); [g.vlak(d, 3, 0) for q in (F.difference(a), b) for d in delen(q)]
    omloop(g, W(1.2), 204, 'k4+1.4 r5-1 r.6+7.6 p3.4+3.2 p9-12'); plan(g, W(0), 204, 182.4); plan(g, W(.5), 383.4, 365.6); plan(g, W(0), 457, 383); omloop(g, W(.5), 457, 'r32+12.5 p4-3 r25 r.2-5.4 h8.8-3 t4+1.8')
    # de geboorte van twee bogen
    M = Polygon([(399, 117), (455, 131), (455, 112), (524, 112), (524, 130.6), (532, 128), (576, 114.6), (585.4, 157.4), (560, 163.6), (541, 169), (537, 172), (537, 182.4), (455.6, 182.4), (454.6, 177), (450.6, 173), (445, 171.4), (398, 159.6)]); s = [(398.6, 151.6), (443, 163), (451.4, 166.4), (456, 174), (456, 182.4), (440, 190), (390, 165)]
    G = unary_union([LineString([(577, 144.6), (534, 159.2), (522.4, 162.4), (522.4, 177)]).buffer(1.9, cap_style=2, join_style=2)]); g.vlak(M, -7, D); [g.vlak(d, 0, 8) for d in delen(M.difference(unary_union([Polygon(s), G, LineString([(537, 171.6), (560, 163), (586, 156)]).buffer(2.6)])))]; g.vlak(G.buffer(.5), -3, 8)
    helling_(g, Polygon([(398.6, 151.6), (443, 163), (451, 166.4), (450.6, 173), (445, 171.4), (398, 159.6)]), (398.6, 151.6), (443, 163), 0, -.8, N, 8); krul(g, 451.4, 168.4, 3.6, -1, 180, 1.2, .3, None, -.6); steel(g, [(585.4, 156), (560, 162.6), (541, 168), (537.6, 171), (537, 181)], 2.4, 2.4, -2.6)
    voeglijn(g, (455, 131), (444, 162), 0); voeglijn(g, (532, 128), (541, 156), 0)
    for q in ([(425, 122.6), (436, 125.6), (430, 157.8), (427.4, 165), (421, 164), (417.6, 155.4)], [(567, 116.6), (576, 114.6), (585.4, 157), (582.6, 160), (576, 160.4), (574.6, 150), (572, 145.6)]): g.vlak(q, 1.6, -6)
    O = unary_union([Polygon([(x, y) for x, y in L]), P]); [g.vlak(d, 4, 4) for d in delen(Polygon([(x, 268+y) for x, y in O.exterior.coords]))]; grond(g, 426, 576, 457, 26, 92)


# ---- Fig. 3: korfbogen ----
def korf(c, a, o=0.):
    """Een punt van de korfboog van fig. 3 op a graden uit de top, o buiten de dagkant."""
    t = math.radians(abs(a)); s = 1 if a >= 0 else -1; x, y, r = (0, 331, 168) if abs(a) <= 37.8 else (76, 233, 44); return (c+s*(x+(r+o)*math.sin(t)), y-(r+o)*math.cos(t))


def korfweg(c, a, e, o=0., n=None): n = n or max(2, round(abs(e-a)/3)); return [korf(c, a+(e-a)*i/n, o) for i in range(n+1)]


KAP_3 = 'p3+2.6 t4+1 r9-2.2 p4+2 k7+7.5 r9 p.4+2 r4.6+.8'


def fig_3(g):
    # 3: korfbogen van natuursteen onder een waterlijst, op zuilen; b is het kapiteel en c de voet van boven.
    p, C, S, T, u = (664, 928.4), 796.2, 264.4, 25, -12.5; X = (626, 969); A = (C-S, C, C+S); Z = [box(X[0], 0, p[0], 240), box(p[0], 0, p[1], 240), box(p[1], 0, X[1], 240)]; R = lambda a, i, j, o=21: Polygon([*korfweg(a, i, j), *korfweg(a, j, i, o)]).buffer(0)
    for a, z in zip(A, Z):
        [g.vlak(d, -.8, T-1, MORTEL) for d in delen(R(a, -89, 89, 20.6).buffer(-.4).intersection(z))]
        for i, j in [(-4.9, 4.9), *[(s*x, s*y) for s in (1, -1) for x, y in ((4.9, 14.4), (14.4, 23.8), (23.8, 33.2), (33.2, 52))]]: [g.vlak(d, 0, T) for d in delen(R(a, min(i, j), max(i, j)).buffer(-.4, join_style=2).intersection(z))]
    for c, a, e in ((p[0], A[0], A[1]), (p[1], A[1], A[2])): [g.vlak(d, 0, T) for d in delen(unary_union([R(a, 52, 90).intersection(box(0, 0, c+.1, 240)), R(e, -90, -52).intersection(box(c-.1, 0, 2e3, 240))]).buffer(-.4, join_style=2))]
    w = [(0, 3.4), (.8, 4.2), (1.6, 4.4), (5.2, .4)]; [g.lijst(korfweg(a, i, j, 21), w, 0, 2) for a, i, j in ((A[0], 29, 60.6), (A[1], -60.6, 60.6), (A[2], -60.6, -28.6))]
    baksteen_(g, (X[0], 109.6, X[1], 208), X[0], 4.1, 10.6, [Polygon(korfweg(a, -90, 90, 21.2, 60)) for a in A], 0, .7, T)
    for c in p:
        g.draai(c, 254, 11.3, op_maat(KAP_3, .5), u); g.draai(c, 418, 14.4, [(0, 0), (60, -.7), (165, -3.6)], u); g.draai(c, 428.4, 14.6, 'r.4+8 k5-4.6 r2.6-.8 h3.6-2.6', u); achtkant(g, c, u, [(428.2, 23.3, 9.65), (440.8, 23.3, 9.65)])
    g.vlak((601, 440.8, 986, 451.4), 16, 42); c = 796; g.draai(c, 274, 22.6, KAP_3, 0); g.draai(c, 304, 22.6, [(0, 0), (30.4, -.6)], 0); g.vlak([(769.6, 208), (772.4, 233.2), (820.6, 233.2), (825, 206)], 24.4, 24.4)
    c, y = 796.5, 359.5; w, f = 47, 19.5; grondplan(g, [[Polygon([(c+a*i, y+b*j) for a, b, i, j in ((f, w, 1, 1), (w, f, 1, 1), (w, f, 1, -1), (f, w, 1, -1), (f, w, -1, -1), (w, f, -1, -1), (w, f, -1, 1), (f, w, -1, 1))])], [Point(c, y).buffer(36, quad_segs=16)], [Point(c, y).buffer(30, quad_segs=16)]])


# ---- Fig. 4: gemetselde bogen ----
KAP_4 = 'r4.8 p.4+1.4 r1.6+.6 h2.4+.8 r.6 k4.2+2.6 r1'; VOET_4 = 't9.5+3.4 r3-.4 h7.5-4.2 r3.5+1 t8.5+4 r4.5'


def rondje(g, c, u, doe, n=4):
    """Voer doe() één keer uit en zet het resultaat n keer om een staande as."""
    i = len(g.b.d); g.samen(doe); s = g.b.d[i:]; del g.b.d[i:]
    for j in range(n):
        a = math.radians(360*j/n); k, z = math.cos(a), math.sin(a); g.b.d.append({'g': json.loads(json.dumps(s)), 'm': [round(v, 5) for v in (k, -z, 0, c-k*c-z*u, z, k, 0, -u-z*c+k*u, 0, 0, 1, 0)]})


def bladkapiteel(g, c, u, top, k, fijn=1):
    """Kapiteel e: hoekvoluten op bladstelen, een lelie in het midden en een vierkante dekplaat; k is de schaal ten opzichte van het detail."""
    y = lambda v: top+(v-890)*k; w = 43.7*k; doos(g, c-w, c+w, -u-w, -u+w, y(905), op_maat(KAP_4, k)); q = 26*k; g.draai(c, y(962), q, [(0, 0), (30*k, .6*k), (44*k, 4*k), (52*k, 9*k), (57.4*k, 14*k)], u); g.draai(c, y(976), q, op_maat('r4+2.6 r3-1 t6.6+6 r.6+.6', k), u)

    def zij():
        P = lambda d, v: (c+d*k, y(v)); U = u+26*k
        for s in (1, -1):
            krul(g, *P(s*34.6, 913.4), 9.4*k, s, 90, 1.7, .3, vloei([P(s*d, v) for d, v in ((9.4, 961), (10.4, 945), (13.6, 929), (19.4, 914.6), (27, 906))], 4), U+5*k); steel(g, vloei([P(s*d, v) for d, v in ((23.6, 961), (24.4, 945), (27, 933), (31, 926), (36.6, 924.4), (41, 929), (39, 934.6))], 4), 3.2*k, 2.2*k, U+3*k, 1.3)
            steel(g, vloei([P(s*d, v) for d, v in ((16, 961), (17.6, 945), (21.6, 931), (26, 921))], 4), 4.4*k, 2*k, U, 1.2); fijn and [bloemblad(g, *P(s*d, v), 9*k, 5*k, s*a, 2.4*k, U+3*k, .8) for d, v, a in ((15, 958, 38), (15.6, 951, 38), (16.4, 943, 40), (18, 935, 44), (20.4, 928, 48))]
            [bloemblad(g, *P(s*.6, 921), l*k, 5.6*k, s*a, 3*k, U+z*k, .74) for l, a, z in ((17, 20, 6.4), (18, 44, 7), (13, 68, 5.6))]; bol(g, *P(s*13.6, 907.6), 2.6*k, 2.2*k, hoog=4*k, uit=U+9*k); bloemblad(g, *P(0, 940), 18*k, 6.6*k, s*24, 3*k, U+2*k, .7); fijn and bloemblad(g, *P(0, 960), 16*k, 5*k, s*20, 2.4*k, U+1*k, .7)
        steel(g, [P(0, 961), P(0, 920)], 1.3*k, 1*k, U+1*k, 1.3); bloemblad(g, *P(0, 940), 17*k, 5.4*k, 0, 3.6*k, U+3*k, .7); fijn and (bloemblad(g, *P(0, 960), 18*k, 6*k, 0, 3*k, U+1*k, .7), bloem(g, *P(0, 897.4), 8*k, 6, u+48*k, N, 2))
    rondje(g, c, u, zij, 4 if fijn else 4); return y(976)


def voet_4(g, c, u, onder, k, lagen_, laag, naden=0):
    """Voet d: een ronde Attische voet op een achtkante plint van baksteen."""
    y = lambda v: onder-(991-v)*k; g.draai(c, y(903.5), 33*k, op_maat(VOET_4, k), u); achtkant(g, c, u, [(y(903.5), 35.8*k, 15.6*k), (y(917.4), 35.8*k, 15.6*k)], BAK); h = (onder-y(917.6))/lagen_; achtkant(g, c, u, [(y(917.4), 36.4*k, 16.9*k), (onder, 36.4*k, 16.9*k)], MORTEL)
    for i in range(lagen_): achtkant(g, c, u, [(y(917.6)+i*h+laag*.05, 37.5*k, 17.7*k), (y(917.6)+(i+1)*h-laag*.05, 37.5*k, 17.7*k)], BAK)
    if naden:
        for i in range(lagen_):
            a, e = g.H-(y(917.6)+(i+1)*h-.4), g.H-(y(917.6)+i*h+.4)
            for q, d in (((0,), 37.5*k) if i % 2 else ((-45, 45), 39*k),): [g.b.d.append({'g': [[MORTEL, 0, round(-d-.15, 2), 0, [-.5, round(a, 1), .5, round(e, 1)]]], 'm': om_as(c, u, v)}) for v in q]


def fig_4(g):
    # 4: bogen van baksteen in twee ringen, op zuilen met bladkapitelen en een hoekpijler; d is de voet, e het kapiteel.
    C, r, Y, T, u, c, X = 160.5, 76, 597.7, 21, -10.5, 247, (39, 331); A = (C, 2*c-C); Z = (box(0, 0, c, Y), box(c, 0, X[1], Y)); kant = (74.5, c)
    baksteen_(g, (X[0], 477.4, X[1], Y), X[0], 3.88, 10.5, [Point(a, Y).buffer(97, quad_segs=45) for a in A], 0, .7, T); s = math.degrees(math.acos((c-C)/94.8)); e = math.degrees(math.acos((X[1]-A[1])/94.8))
    for a, z in zip(A, Z): voegring(g, a, Y, r+1.2, 95.4, 180, 0, z, T-1, -.8, MORTEL); voegring(g, a, Y, 86.8, 90, 180, 0, z, T-1, -.5, BAK); metselring(g, a, Y, r, 87.2, 64, 180, 0, z, T, 0, .7); metselring(g, a, Y, 89.6, 94.8, 33, 180, 0, z, T, .6, .8)
    g.lijst(cirkelboog(C, Y, 94.8, 180, s, stap=4), 'r1.4+2 k1.2-1.2', 0, 7, BAK); g.lijst(cirkelboog(A[1], Y, 94.8, 180-s, e, stap=4), 'r1.4+2 k1.2-1.2', 0, 2, BAK); y = Y+16*.4
    for i, d in enumerate(kant): bladkapiteel(g, d, u, Y, .4, 1); g.draai(d, 783, 11.8, [(0, 0), (60, -.3), (783-Y-34, -1.4)], u); voet_4(g, d, u, 828.4, .4, 7, 3.9)
    doos(g, 40, 77, 0, T, 603.7, op_maat(KAP_4, .4)); voegwerk(g, (40, 603.6, 74, 783), [(40, v, 74, v) for v in (626, 671.5, 709, 747)], None, 0, 2.2, T, 2.8, .7); doos(g, 40, 74, 0, T, 632, 'r1.4+.4 p1.4+1 t2.8+1.6 r.6'); doos(g, 40, 76, 0, T, 797.6, op_maat('t9.5+3.4 r3-.4 h7.5-3.2 r3.5+.6 t8.5+2 r4.5-1.4', .4)); baksteen_(g, (37.6, 797.4, 79.6, 828.4), 37.6, 3.88, 10.5, [], 2, .7, T+2)
    g.vlak((34.6, 828.6, 94, 839.2), 8, 29); g.vlak((229.4, 828.6, 268, 839.2), 8, 29); [g.vlak((x+.35, 828.8, x+3.75, 839), 8, 29, BAK) for a, n in ((94, 33), (268, 12)) for x in (a+4.1*i for i in range(n))]; g.vlak((94, 829, 316.6, 839.2), 7.2, 28, MORTEL); baksteen_(g, (34.6, 839.4, 316.6, 858.4), 34.6, 3.8, 10.5, [], 8, .7, 29)
    c = 76.5; voet_4(g, c, 0, 991, 1, 8, 9.2, 1); g.draai(c, 867.4, 28.4, 'r6', 0); g.vlak((27, 991, 126, 1000), 46, 46); c = 249; y = bladkapiteel(g, c, 0, 890, 1); g.draai(c, 990, 26.6, 'r14.4', 0)
    for s in (1, -1): [g.vlak(q, 31, 31, BAK) for q in ([(c+s*.4, b0+1.8*(s < 0)), (c+s*(31.4+.4*i), a0+1.8*(s < 0)), (c+s*(31+.4*i), a1+1.8*(s < 0)), (c+s*.4, b1+1.8*(s < 0))] for i, (b0, a0, b1, a1) in enumerate(((883, 883.4, 889.8, 889.8), (876, 876.6, 882.4, 882.8), (868, 869.6, 875.4, 876), (862, 863, 867.4, 869))))]
    g.vlak([(c-30, 863), (c+30, 863), (c+29.6, 890), (c-29.6, 890)], 30, 30, MORTEL)


# ---- Fig. 5: segmentbogen ----
def fig_5(g):
    # 5: segmentbogen in drie ringen van gele steen, met medaillons in de zwikken, een tandlijst en een borstwering met schijven.
    p, C, S, r, M, T, u, X = (429.4, 568.6), 499, 139.2, 111.3, 647.3, 26, -13, (343.5, 656); A = (C-S, C, C+S); Z = [box(X[0], 0, p[0], 560), box(p[0], 0, p[1], 560), box(p[1], 0, X[1], 560)]; K = lambda q: [Point(a, M).buffer(q, quad_segs=90) for a in A]
    zwik = [q for c in p for q in delen(box(c-56, 506.6, c+56, 531).difference(unary_union(K(141.2)))) if q.area > 9]; g.vlak((X[0], 469.6, X[1], 552.6), -3.2, T, BAK, K(r+1.4)); g.vlak((X[0], 506.4, X[1], 516), -.4, 6, N, [*K(141), *zwik])
    [baksteen_(g, (X[0], y0, X[1], y1), X[0]+5*(i % 2), y1-y0, 10.2, [], 0, .7, 5) for i, (y0, y1) in enumerate(((469.6, 473.6), (476.3, 479.6), (494.2, 497.7), (500.5, 504.8)))]; [voegwerk(g, (X[0], y0, X[1], y1), [(x, y0, x, y1) for x in range(X[0].__ceil__()+20+17*(i % 2), 656, 44)], None, .6, 1, 5, 1.6, .3) for i, (y0, y1) in enumerate(((473.6, 476.3), (479.6, 482.4), (491.8, 494.2), (497.7, 500.5), (504.8, 506.6)))]
    for i in range(67): x = 346+4.64*i; g.vlak([(x-1.9, 486.8), *[(x-1.9*math.cos(math.pi*j/8), 485.4-2.4*math.sin(math.pi*j/8)) for j in range(9)], (x+1.9, 486.8)], .4, 4, klein=.5)
    g.vlak((X[0], 487, X[1], 488), -.6, 4); [g.vlak((x-2, 487.8, x+2, 491.9), 2, 4) for x in (345+9.28*i for i in range(34))]; [g.vlak((x+d-.7, 488, x+d+.7, 491.9), -1.4, 4) for x in (349.6+9.28*i for i in range(33)) for d in (-1.2, 1.2)]
    for a, z in zip(A, Z):
        e = [v if not (X[0] > a+dx or X[1] < a+dx) else w for v, dx, w in ((121.6, -60, 90), (58.4, 60, 90))]; f = lambda q: (*[max(-1, min(1, (v-a)/q)) for v in z.bounds[::2]],)
        [ringband(g, a, M, [(q0, q1, w)], 121.6, 58.4, z, .4-T, BAK) for q0, q1, w in ((r, 113, -.8), (119.4, 121, -2.2), (127, 129.6, -2.4))]; [metselring(g, a, M, q0, q1, 30, 121.4, 58.6, z, T, 0, .9, GEEL) for q0, q1 in ((113, 119.4), (121, 127), (129.6, 134.2))]
        l, q = f(134.2); g.lijst(cirkelboog(a, M, 134.2, math.degrees(math.acos(l)), math.degrees(math.acos(q)), stap=3), 'r1.4+1 r2+.6 r2+.6 k1.4-1', 0, 2, BAK)
    for c in p:
        g.vlak([(c-12.6, 558.6), (c-12.6, 552.6), (c-7.6, 547.4), (c+7.6, 547.4), (c+12.6, 552.6), (c+12.6, 558.6)], .4, T); g.vlak([(c-7, 547), (c-3.8, 542.4), (c+3.8, 542.4), (c+7, 547)], .2, T, GEEL)
        doos(g, c-12.6, c+12.6, .4, T, 564, 'r.6+1 k2.6+2 r2.2+1.4'); g.kapiteel('korinthisch', c, 582, 564, 11.2, u); g.draai(c, 585.4, 11.4, 'r.4 t2.6+1.6 r.6', u); g.draai(c, 770, 12.8, [(0, 0), (60, -.3), (185, -1.7)], u); g.draai(c, 782.6, 14, 'k4+3 r.6-1.6 s2.4+.7 r.8 t2.8+1.4 r1.4-.6 r1-.4', u); achtkant(g, c, u, [(782.4, 17.2, 12.4), (812, 17.2, 12.4)])
        q = max((d for d in zwik if d.contains(Point(c, 515))), key=lambda d: d.area); g.vlak(q, -2.4, 4, BAK)
        for i in range(2): kring(g, c, 514.6, 5.2+1.2*i, 'r.4+1.2 t.8+.6' if i else 't1.2+1.6', -2.4)
        g.knop(c, 514.6, 5.4, 'r.5+1.6 r.7-.8 k2.4+1.8 r1.8+.2', -2.4)
        for s in (1, -1): krul(g, c+s*13.6, 512.6, 3.5, s, 270, 1.4, .34, vloei([(c+s*31, 509), (c+s*23, 510.4), (c+s*18, 514.4)], 4), -2.4); [bloemblad(g, c+s*x, y, l, 2.6, s*a, 1.2, -2.4, .6) for x, y, l, a in ((21, 512, 5, 20), (25, 510.6, 5, 60), (30, 509.4, 7, 84), (17.6, 510, 3.6, -30), (9, 519.4, 3.4, 140))]
    a, e = p; m = lambda x0, x1: ((x0, x1),); [doos(g, x0, x1, 5, 21, 791.6, 'r1.6 r1.4+1.4 h1.6-.8 r1+.8 r2.6+1 r.8-.6') for x0, x1 in ((X[0]+2, a-17), (a+17, e-17), (e+17, X[1]))]
    for x0, x1, n, s in ((347.4, 412, 11, 0), (452.6, 550, 17, 1), (590.8, 655, 11, 0)):
        w = 5.65; b = (x0+x1)/2-(n-1)*w/2 if s else x1-w/2 if x0 < 400 else x0+w/2; k = -1 if not s and x0 < 400 else 1; g.vlak((x0, 791.4, x1, 810), -10, 21, BAK); [g.vlak(Point(b+k*w*i, y).buffer(2.72, quad_segs=5), -5.6, 11) for i in range(n) for y in (795.4, 801.1, 806.8)]
    for x0, x1 in ((X[0]+2, a-17), (a+17, e-17), (e+17, X[1])): g.vlak((x0, 791.4, x1, 792.4), -5, 21); doos(g, x0, x1, 5, 21, 816, 'r2+2.4 h1.6-1.2 r1.4-.6 r1.4')
    [g.vlak((x0, 791.4, x1, 810.4), -5, 21) for x0, x1 in ((a+17, 452.6), (550, e-17), (e+17, 590.8), (412, a-17))]; g.vlak((X[0]+2, 811.8, X[1]+2, 825.6), 5, 31); grond(g, 345, 658, 825.6, 16, 42)


# ---- Fig. 6: bogen op penanten met pilasters ----
def fig_6(g):
    # 6: halfronde bogen van baksteen op penanten, met een natuurstenen pilasterstrook en een borstwering met vakken van baksteen.
    p, C, S, r, R, Y, T, X = (749.3, 936.1), 842.7, 186.8, 60, 79.4, 592, 34, (675, 989); A = (C-S, C, C+S); K = [Point(a, Y).buffer(R+.2, quad_segs=45) for a in A]; k = dict(links=0, rechts=0); P = [(c-14.7, 500, c+14.7, 760) for c in p]
    kap_(g, *X, 471.2, 'r1.4+1 k2.2+2.4 r3.2+1', .6, T, **k); g.vlak((X[0], 471, X[1], 479.2), .6, T); baksteen_(g, (X[0], 479.2, X[1], 500.4), X[0], 3.53, 10.5, [], 0, .7, T); g.vlak((X[0], 500.4, X[1], 513.6), .6, T)
    baksteen_(g, (X[0], 513.6, X[1], Y), X[0]+3, 3.57, 10.5, [*K, *P], 0, .7, T); t = 8.6
    for a, z in zip(A, (box(X[0], 0, p[0], Y), box(p[0], 0, p[1], Y), box(p[1], 0, X[1], Y))):
        voegring(g, a, Y, r+1.2, R-.2, 180, 0, z, T-1, -.8); [metselring(g, a, Y, r, R, 22, *e, z, T, 0, .75) for e, q in (((180, 90+t), a > 700), ((90-t, 0), a < 1000)) if q]
    Q = Polygon([(829, 500.2), (856, 500.2), (851.6, 532.6), (833.6, 532.6)]); g.vlak(Q, 3.4, T); c = 842.4
    i_ = Polygon(vloei([(837.6, 509), (839.4, 507), (845.4, 507), (847.2, 509), (847, 520), (845.8, 523.2), (839, 523.2), (838, 520), (837.6, 509)], 4)).buffer(0); V = Polygon([(835.4, 501), (849.6, 501), (851.6, 504), (850.6, 512), (851.4, 519), (849, 523), (849.8, 527.6), (848, 529.6), (837, 529.6), (835, 527.6), (835.8, 523), (833.4, 519), (834.2, 512), (833.2, 504)])
    [g.vlak(d, 6.4, 0) for d in delen(V.difference(i_))]; bol(g, c, 515.2, 4.4, 7.4, hoog=3.4, uit=3.2); [krul(g, c+s*x, y, q, s*v, 90 if v > 0 else 270, 1.2, .34, None, 6.2) for s in (1, -1) for x, y, q, v in ((7, 503.4, 2.4, 1), (5.4, 527, 2, -1))]; bol(g, c, 503.4, 2.4, 1.6, hoog=2, uit=6)
    for c in p:
        voegwerk(g, (c-14.7, 526, c+14.7, 737), [(c-15, y, c+15, y) for y in (551.2, 572, 592, 603.2, 628.3, 652.2, 677.5, 701.5, 726.2)], None, 4, 2.2, 5, 2.8, .7); kap_(g, c-14.7, c+14.7, 531.5, 'r.8+1 t2.4+1 r1-1 r3 r1+1 h6.4+4.6 r2.8+1.2', 4, 2); kap_(g, c-14.7, c+14.7, 750.8, 'r6.6+4.4 k4-3 r2+.4 r2-1.8', 4, 2)
        [baksteen_(g, (min(c+s*33.4, c+s*14.7), 603.2, max(c+s*33.4, c+s*14.7), 750.8), c+s*14.7, 3.6, 10.5, [], 0, .7, T) for s in (1, -1)]; g.vlak((c-15, 500.6, c+15, 751), 1, T); g.vlak((c-36.2, 592, c+36.2, 603.2), 3, T+3); g.vlak((c-14.7, 592, c+14.7, 603.2), 6, 1)
        g.vlak((c-36.8, 750.8, c+36.8, 759.4), 8, T+4); voegwerk(g, (c-33.4, 759.4, c+33.4, 798), [(c-34, 778.6, c+34, 778.6)], None, 5, 2.2, T, 2.8, .7); g.vlak((c-35.2, 798, c+35.2, 821.6), 7, T)
    for a, e, u, v in ((X[0], p[0]-33.4, X[0], 710.4), (p[0]+33.4, p[1]-33.4, 789, 897.6), (p[1]+33.4, X[1], 975.6, X[1])):
        q = box(u, 764.6, v, 791.6); g.vlak((a, 750.8, e, 759.4), 4, T); g.vlak((a, 759.4, e, 798), 1, T, N, [q]); baksteen_(g, q.bounds, u, 3.38, 10.5, [], -.6, .7, T); g.vlak((a, 798, e, 812.4), 4, T); g.vlak((a, 812.4, e, 821.6), 0, T)
    grond(g, 676, 990, 821.6, 22, T+14)


# ---- Fig. 7 en 9: hoge zuilenboog en een arcade in natuursteen ----
def fig_7(g):
    # 7: wijde bogen op slanke zuilen, met een imposteblok boven het kapiteel en een voetstuk met bladkruis.
    p, C, S, Y, T, u = (88.9, 331.9), 210.4, 243, 1137, 17.5, -8.75; B = [(113, 117.4, .4), (117.4, 119, 1), (119, 120.6, 1.7), (120.6, 122, 2.5), (122, 123.4, 3.3), (123.4, 128.4, 4), (128.4, 130.6, 5.2), (130.6, 132, 4.4), (132, 133.2, 5.2), (133.2, 134.4, 6), (134.4, 136.5, 6.8)]
    z0 = Polygon([(C-S, Y), (p[0], Y-(p[0]-C+S)*math.tan(math.radians(53))), (p[0], Y)]); [ringband(g, a, Y, B, 180, 0, z, -T) for a, z in ((C-S, z0), (C, box(p[0], 0, p[1], Y)), (C+S, box(p[1], 0, 350, Y)))]
    for c in p:
        w = 9; doos(g, c-w, c+w, 0, T, 1159.5, 'r1 k2.6+3.4 r1+.8 h3+3 r1+.8 r4.8+3.4 r1+.8 h5+5.4 r3+1'); g.vlak((c-w, 1159, c+w, 1180), 0, T); doos(g, c-w, c+w, 0, T, 1196.6, 'r1.6+.6 p4.2+1.4 r1.6+.8 p3.6+1.2 h4+2.8 r2.2+.7'); w = 13.6; doos(g, c-w, c+w, -u-w, -u+w, 1199.4, 'k1.6+2 r1.2+.6')
        g.kapiteel('korinthisch', c, 1219.6, 1199, 9.4, u); g.draai(c, 1224, 9.6, 'r1.8+.8 t2.4+1.4 r.4-.4', u); g.draai(c, 1405, 10.6, [(0, 0), (60, -.2), (182, -1.5)], u); g.draai(c, 1422, 11, 'r4.4+3.8 k3.2-2.4 r.8-.8 s2-.1 r.8+.4 t4+1.4 r1.8-.8', u)
        w = 14.1; doos(g, c-w, c+w, -u-w, -u+w, 1457, 'r4.4+3.6 k3.6-2.4 r1-.8 r18.8-.4 r.8+.6 h3.6+3.4 r2.4+1'); U = w+u; y = 1438.6
        steel(g, vloei([(c-11.6, 1431.6), (c-6, 1435), (c, y), (c+6, 1435), (c+11.6, 1431.6)], 4), .9, .9, U, 1.3)
        for s in (1, -1): [krul(g, c+s*9.4, y+t*6.6, 2.2, s*t*-1, 180 if s > 0 else 0, 1, .5, None, U) for t in (1, -1)]; [bloemblad(g, c, y, l, 4, a, 1.7, U, .4) for l, a in ((10.6, s*90), (10, s*122), (10, s*58), (6, s*14))]
        bol(g, c, y, 1.7, 1.7, hoog=2.6, uit=U)
    grond(g, 34, 358, 1457, 18, 34)


def fig_9(g):
    # 9: bogen van natuursteen met geprofileerde kanten; links een pijler met schuine hoek, rechts een ronde zuil met achtkante voet, f van boven.
    C, r, Y, T = (211, 385), 72, 1286, 30; X = (110, 318); O = unary_union([Point(C[0], Y).buffer(88, quad_segs=45).intersection(box(131.5, 0, 298, 1287)), Point(C[1], Y).buffer(88, quad_segs=45).intersection(box(298, 0, X[1], 1287))]); D = unary_union([poort(a-r, a+r, 1290, Y) for a in C])
    J = lambda a, q: (C[0]+q*math.sin(math.radians(a)), Y-q*math.cos(math.radians(a))); h = [(X[0], 1188.5, X[1], 1188.5), (X[0], 1196.7, 195, 1196.7), (222, 1196.7, X[1], 1196.7), (X[0], 1211.5, 160, 1211.5), (257.6, 1211.5, X[1], 1211.5), (X[0], 1229.3, 139.8, 1229.3), (282, 1229.3, X[1], 1229.3), (X[0], 1242, 124.6, 1242)]
    v = [(130, 1178, 130, 1188.5), (209.6, 1178, 209.6, 1188.5), (297, 1178, 297, 1188.5), (192, 1188.5, 192, 1196.7), (224, 1188.5, 224, 1196.7), (130, 1196.7, 130, 1211.5), (297.4, 1196.7, 297.4, 1211.5), (166.4, 1196.7, 166.4, 1206), (251, 1196.7, 251, 1204), (124.6, 1229.3, 124.6, 1242), (297.6, 1229.3, 297.6, 1242)]
    s = [[J(-10.4, 93), J(-10.4, 80)], [J(10.4, 93), J(10.4, 80)], [(166.4, 1206), J(-29.4, 80)], [(251, 1204), J(26.4, 80)], [(139.8, 1229.3), J(-51.6, 80)], [(282, 1229.3), J(51.6, 80)], [(124.6, 1242), J(-64, 80)], [(297.6, 1242), J(63.6, 80)], [(297.6, 1242), (385-80*math.sin(math.radians(63.6)), Y-80*math.cos(math.radians(63.6)))], [(166.4, 1206), (139.8, 1229.3)], [(251, 1204), (282, 1229.3)], [(X[1]+3, 1226.6), (313.6, 1229.3)]]
    voegwerk(g, (X[0], 1179, X[1], 1287), [*h, *v, *s], O, 0, 1.7, T, 2.2, .5); [g.vlak(d, -9, T) for d in delen(box(X[0]+.4, 1179.4, X[1]-.4, 1287).difference(D))]; w = 'r3 r.5+.7 r3 h5+4.4 r.5+.8 r3.4+1.2 r.6+.9'
    g.lijst([(C[0]-r, 1287), *cirkelboog(C[0], Y, r, 180, 0, stap=4), (C[0]+r, 1287)], w, -8, 0); e = math.degrees(math.acos((X[1]-C[1])/r)); g.lijst([(C[1]-r, 1287), *cirkelboog(C[1], Y, r, 180, e, stap=4)], w, -8, 7)
    for a, y in ((-10.4, 0), (10.4, 0), (-29.4, 0), (26.4, 0), (-51.6, 0), (51.6, 0), (-64, 0), (63.6, 0)):
        for q0, q1, z in ((72.2, 75.2, -8), (75.5, 78.4, -7.3), (83.8, 87.2, -2.1)): voeglijn(g, J(a, q0), J(a, q1), z, .5)
    K = [(139, T), (139, 8), (131.4, 0), (110, 0), (110, T)]; plan(g, [(139, T), (139, 8), (131.4, 0), (110, 0), (110, T)], 1339, 1287.4); omheen(g, K, 1374.4, 'r30+5.8 p5.8-5.8'); doos(g, 110, 139, 0, T, 1390, 'r13.4+7.4 p2.6-1.8'); stopje(g, ((131, -5.7), (144.7, -5.7), (144.7, 8)), 7, 1374.2)
    c, u = 298, -15; g.vlak((c-15, 1286.6, c+15, 1288), 0, T); g.draai(c, 1337.4, 14.9, 'r50', u); g.draai(c, 1342, 16.2, 't2.2+.8 t2.2+.6 r.6-.8', u); w, f = 17.5, 7.25; achtkant(g, c, u, [(1341.6, w, f), (1371.6, w, f)]); doos(g, c-17.6, c+17.6, -2.6, 32.6, 1388.4, 'r13.4+2.9 h3.6-2.6')
    for q in (0, 45, -45, 90, -90):
        def vlakje():
            g.b.d.append({'g': [[N, 0, round(-w-.7, 2), 0, rond(Polygon([(-f*.94, 0), *[(-f*.94*math.cos(math.pi*i/10), -3.8*math.sin(math.pi*i/10)) for i in range(1, 10)], (f*.94, 0)]))], [N, 0, round(-w-1.6, 2), 0, rond(Polygon([(-f*.9, -31.6), (f*.9, -31.6), *[(f*.9*math.cos(math.pi*i/10), -31.6+3*math.sin(math.pi*i/10)) for i in range(1, 10)]]))]]+([[N, 0, round(-w-.7, 2), 0, rond(Polygon([(-3.5, -29.4), (3.5, -29.4), (3.5, -13.4), (0, -9.4), (-3.5, -13.4)]))]] if abs(q) == 45 else []), 'm': om_as(c, u, q, round(g.H-1341.8, 1))})
        vlakje()
    for i in range(8): a = math.radians(22.5+45*i); bol(g, c+19*math.sin(a), 1344, 1.9, 1.9, hoog=1.8, uit=u+19*math.cos(a)-.9)
    g.vlak((101, 1389.6, 321.6, 1392.6), 12, T+12); y = 1345.3; c = 211; q = 26.6; f = q*.414; O8 = Polygon([(c+a, y+b) for a, b in ((f, q), (q, f), (q, -f), (f, -q), (-f, -q), (-q, -f), (-q, f), (-f, q))])
    grondplan(g, [[box(c-31.4, y-31.4, c+31.4, y+31.4)], [Point(c, y).buffer(31, quad_segs=14)], [O8.difference(unary_union([Point(c+34*math.sin(math.radians(45*i)), y+34*math.cos(math.radians(45*i))).buffer(9.6, quad_segs=8) for i in range(8)]))], [Point(c, y).buffer(23, quad_segs=14)]])


# ---- Fig. 8: rijke bogenrij op gekoppelde zuilen ----
def paneel_8(g, c, kanten, v):
    """Het verdiepte veld in de zwik met een grotesk van linten, krullen en blad; `kanten` zijn de helften die erin passen."""
    g.vlak(v, -3.4, 34); treden_(g, v, [(3.4, .9), (4.4, -.1), (5.4, -.9), (6.6, -1.7), (8.6, -2.5)]); u = -3.2; P = lambda s, d, y: (c+s*d, y); y0 = 0

    def maak():
        for s in kanten:
            S = lambda p, a, b, z=0, k=1.3: steel(g, vloei([P(s, *q) for q in p], 4), a, b, u+z, k); B = lambda d, y, l, w, a, h=1.8: bloemblad(g, *P(s, d, y), l, w, s*a, h, u, .7)
            S([(1.4, 907), (8, 916.6), (14, 917.6), (20.4, 908)], 1.4, 1.4, .8); S([(2, 906), (9, 911), (14, 911.4), (20.4, 907)], 1.1, 1.1, .4); g.knop(*P(s, 20.6, 907.4), 2.6, 'k1.2+1.8 r1.4', u)
            krul(g, *P(s, 37, 908.4), 4.8, s, 270, 1.5, .28, vloei([P(s, *q) for q in ((56, 907.4), (50, 908.6), (45.6, 913.6), (40.6, 913.8))], 4), u); krul(g, *P(s, 38.6, 924.4), 4.2, -s, 90, 1.4, .3, vloei([P(s, *q) for q in ((25, 917), (30, 922), (35, 921))], 4), u); B(48, 911, 7, 3.4, 100); B(33, 928, 7, 3, 176); B(43, 920, 6, 3, 60)
            [bol(g, *P(s, d, y), 2.1, 2, hoog=2.6, uit=u) for d, y in ((27, 914), (30.6, 912.6), (29, 917.6), (25.4, 918.4), (31.6, 916.8))]; B(24, 912.6, 6, 3, 30); B(24, 920, 6, 3, 150)
            S([(6, 924.6), (14, 923), (19.4, 919), (19.6, 912)], .9, .9); krul(g, *P(s, 10, 932), 5.6, s, 90, 1.7, .26, vloei([P(s, *q) for q in ((5, 928), (6, 926.4), (8, 925.6))], 3), u); S([(10, 938.6), (5, 939), (1.4, 934.6)], .9, .7)
            S([(20, 921), (19, 927), (22, 933), (23, 938), (19, 940), (15.4, 946.6)], 1.5, 1, .2); [B(d, y, l, w, a) for d, y, l, w, a in ((20.6, 927, 5, 2.6, 70), (22, 933, 5, 2.8, 100), (20, 939.4, 5, 2.6, 130), (17.4, 943, 5, 2.4, 160), (11, 946, 6, 2.6, -40), (7, 943.4, 5, 2.4, -70))]
            krul(g, *P(s, 10.4, 956), 4.4, s, 90, 1.6, .28, vloei([P(s, *q) for q in ((15.6, 948), (14, 951), (12, 951.6))], 3), u); S([(10, 960.4), (5, 960), (.6, 957)], .9, .8); B(1, 981, 18, 5.6, 16, 2.4); B(1, 976, 11, 4, 44, 2); B(1, 984, 9, 3.6, 40, 2)
            S([(1, 899), (6, 894.6), (11, 893.8), (15.4, 896.6)], 2, .9, 4.6); B(3, 900, 9, 4, 64, 2.4)
        q = [(-2 if -1 in kanten else 0), 2]; [bol(g, c+(0 if len(kanten) == 2 else 1.2), y, w, h, hoog=o, uit=u) for y, w, h, o in ((914, 1.6, 7, 2.2), (956, 1.8, 1.8, 2.2), (944, 1.4, 3.6, 1.8), (902, 3, 4, 7), (979, 1.4, 4, 2.6))]
    g.samen(maak)
    kap_(g, c-10.6, c+10.6, 995, 'r3.4 r1+1 k1.8+1.6 r1.6+.8', 6, 2); [krul(g, c+s*9, 998.4, 3.8, s, 90, 1.5, .4, None, 3) for s in (1, -1)]; masker_(g, c, 1002.4, 13.4, 1.4, .7, 0, 'krul', 0); [bloemblad(g, c+s*3.2, 1007, 11, 4, s*-168, 2.4, .6, .5) for s in (1, -1)]; bol(g, c, 1019.4, 1.8, 2.6, hoog=3, uit=.4); bol(g, c, 1023.4, .9, 1.8, hoog=1.8, uit=.4)


ORDE_8 = 'r6 r2+.6 r7+.9 k4+2.4 r1.5+1.6 r24.8-5.5 r4+1.5 t2.7+1.2 k3.8+4 r5.5+7 r1+.8 z4.7+4.2 r3+1'
VOETSTUK_8 = 'r8.5+9 r.4-.8 h3.6-4 r1+.5 p3-3.4 r.5-1.3 r19.6 k1.8+1.6 r4.2+4.4 r.5+.5 k1+1 r1+.8'
SPIJL = [(0, 1.2), (1.8, 1.2), (2.2, -.4), (3.4, -.8), (5, 1), (6.8, 1.6), (8.6, 1.3), (11, 0), (13.4, -1), (15, -1.3), (15.3, -.5), (16.2, -.5), (16.5, -1.1), (17.6, -.8), (18.4, 1), (20, 1)]


def zuil_8(g, c, u=-17):
    g.draai(c, 1400.2, 19.6, 't4.6+3.4 r1-.4 s2.8+.8 r.8 t3.8+1.4 r.8-.6', u); g.draai(c, 1386.6, 18.2, [(0, .7), (2.4, 0), (70, -.2), (150, -1), (221, -1.9)], u); g.draai(c, 1165, 16.4, 'r.4+.4 t3+1.4 r.4-.4 r7.4-.4 r1.6+1 k5.4+3.4', u)
    w = 21; doos(g, c-w, c+w, -u-w, -u+w, 1147, 'r3.6 r.6+.5 h1.4+1.2 r1.4+.6'); om_zuil(c, u, 19, 9, lambda x, z, a: bol(g, x, 1149.4, 1.7, 2.1, hoog=1.7, uit=z), 80)


def fig_8(g):
    # 8: bogenrij met een rijke kroonlijst, blokwerk op de hoek, zwikvelden, gekoppelde zuilen, een balustrade en een trap.
    C, r, Y, T, X = (604.7, 931.7), 122.5, 1047.5, 34, 991; m = 768.2; k = dict(links=2, rechts=0); D = [Point(a, Y).buffer(165.4, quad_segs=60) for a in C]; top, Q = 884.3, 1070
    V = [max(delen(box(a, 898.4, e, 987).difference(unary_union(D))), key=lambda d: d.area if d.bounds[2] < 900 else 0) for a, e in ((428.8, 580), (640, 900))]; O = [poort(a-r, a+r, 1080, Y) for a in C]; g.vlak((370.6, 836, X, Q), 0, T, N, [*O, *V])
    p = [(414.6, 1069), (C[0]-r, 1069), *cirkelboog(C[0], Y, r, 180, 0, stap=3), (C[0]+r, 1069), (C[1]-r, 1069), *cirkelboog(C[1], Y, r, 180, math.degrees(math.acos((X-C[1])/r)), stap=3)]; g.lijst(p, 'r1.6+.8 r5.6+1 r6.4+.9 r1+.5 h6+3 r1.2+.8 r2+.8 h1.4-1.6 k2.6+2 r1.6+.8', 0, 7)
    # kroonlijst
    kap_(g, 370.6, X, top, 'z4.4+3.8 r.9+.8 r1.2+.8 r5.8 r.8+2.6 k4+4 r.7+.6 r9.2+1.2 r6.3+19.7 r1.6+1 z9+7.6 r2.3+2.6', 2, T, **k); n = round((X-364)/2.55); g.tanden(364, X, 872.6, 877.8, n, 7.4, 1.6, .56); g.tanden(364, X, 867.4, 869.2, 110, 9, 1.2, .6)
    blok = [(30, 858.2), (30.4, 861.6), (28, 864), (24.6, 863), (21.4, 865.4), (15, 865.4)]; [wigsteen(g, (x-3.7, x+3.7), (x-3.7, x+3.7), blok, 0) for x in (361.6+19.4*i for i in range(33)) if x < X-4]
    for i in range(2): b0 = len(g.b.d); wigsteen(g, (-3.7, 3.7), (-3.7, 3.7), [(a-2, y) for a, y in blok], 0); s = g.b.d[b0:]; del g.b.d[b0:]; g.b.d.append({'g': s, 'm': [0, 1, 0, 370.6, -1, 0, 0, 8+19.4*i, 0, 0, 1, 0]})
    # hoekpijler boven
    g.vlak((370.6, 884, 414.6, 1041), 1, T); y = [884.6, *[895.6+15.9*i for i in range(10)]]; [g.vlak(q, 3.4, 0) for i, (a, e) in enumerate(zip(y, y[1:])) for q in ([(372, a+1.2, 414, e-1.2)] if i % 2 == 0 else [(372, a+1.2, 392.4, e-1.2), (395.2, a+1.2, 414, e-1.2)])]; g.vlak((370.6, 1039.6, 415, Q), 2, T); kap_(g, 370.6, 415, 1041.4, 'k1.4+1.2 r1', 2, T, links=2, rechts=2)
    # zwikvelden en sluitstenen
    dieper(g, 1.6, lambda: (paneel_8(g, 437.4, (1,), V[0]), paneel_8(g, m, (1, -1), V[1])))
    for c, y, leeuw_ in ((C[0]-.2, 887, 0), (C[1]+.6, 885.6, 1)):
        wigsteen(g, (c-9.4, c+9.4), (c-6.6, c+6.6), [(8, y+3), (9.6, y+14), (8.4, y+28), (6, y+38.6)], T); f = y+39
        for s in (1, -1): a = lambda t: s*(12.2-3.6*t); g.vlak([(c+a(0), y+1), (c+a(0)-s*2.8, y+1), (c+a(1)-s*2.6, f), (c+a(1), f)], 12, 1); g.vlak([(c+a(0), y+12), (c+a(0)+s*4.4, y+12), (c+a(.3)+s*3, y+17), (c+a(.4), y+20)], 7, 1); g.vlak((min(c+s*1.2, c+s*5.4), y+31, max(c+s*1.2, c+s*5.4), y+37.4), 8.4, 1)
        if leeuw_: kop(g, c, y+10.4, 18, 8.4, 'krul', baard=.2, vrouw=0); [bloemblad(g, c+d, y+17, l, 4, a, 2.6, 9, .7) for d, l, a in ((-4, 12, 184), (4, 12, 176), (-1.6, 14, 182), (1.6, 14, 178), (0, 14.6, 180))]; [krul(g, c+s*5.4, y+3.4, 2.8, s, 90, 1.2, .4, None, 10) for s in (1, -1)]
        else: palmet(g, c, y+11, 13, 13, 5, 9, N, 0, 0); masker_(g, c, y+15.6, 12, 9.4, .8, 0, 'blad', 0); [bloemblad(g, c, y+10.4, 8, 3.4, s*78, 2, 10, .6) for s in (1, -1)]; [bloemblad(g, c+s*2, y+21, 9, 4, s*150, 2.2, 9, .6) for s in (1, -1)]
    # hoekpijler onder, hoofdgestel, zuilen en voetstukken
    U = 14; a, e = 372.6, 417.6; doos(g, a, e, -U, T, 1140, ORDE_8); doos(g, 408, 482.6, 0, T, 1140, ORDE_8); doos(g, m-41.6, m+41.6, 0, T, 1140, ORDE_8)
    for x0, x1, z in ((a, e, U), (e+13, 482.6, 0), (m-41.6, m+41.6, 0)): n = round((x1-x0+10)/9.4); [bol(g, x0-3+(x1-x0+6)*(i+.5)/n, 1086, 2.6, 2.1, hoog=2.4, uit=z+4.4) for i in range(n)]; n *= 2; [bol(g, x0-1+(x1-x0+2)*(i+.5)/n, 1123, 1.5, 1.8, hoog=1.6, uit=z+2.6) for i in range(n)]
    g.vlak((a, 1140, e, 1386.6), U-2.4, T); kap_(g, a, e, 1145.6, 'k1.6+1.2 r3.4+1.2', U, T, links=2, rechts=2); y = [1145.6, *[1164.4+18.52*i for i in range(13)]]
    [g.vlak(q, U, 0) for i, (v, w) in enumerate(zip(y, y[1:])) for q in ([(a, v+1.2, e, w-1.2)] if i % 2 == 0 else [(a, v+1.2, 394, w-1.2), (396.4, v+1.2, e, w-1.2)])]; doos(g, a, e, -U, T, 1407.6, 'r17.6+3 r.6-.6 h2.8-2'); doos(g, a+1, e+3.4, -U-3, 44, 1453, VOETSTUK_8)
    for c in (417.8, 467.6, m-24.6+1, m+24.6+1.4): zuil_8(g, c)
    for x0, x1 in ((410, 492.6), (720.6, 820.2)): g.vlak((x0, 1400, x1, 1407.8), 10, 44); doos(g, x0, x1, -10, 44, 1453, VOETSTUK_8)
    # balustrade
    doos(g, 488, 725, 9, 25, 1453, 'r8.5+9 r.4-.8 h3.6-4 r1+.5 p3-3.4 r.5-1.3'); doos(g, 488, 725, 9, 25, 1416, 'k1.8+1.6 r4.2+4.4 r.5+.5 k1+1 r1+.8'); [g.vlak((x0, 1415.6, x1, 1436.4), -9, 25) for x0, x1 in ((564, 573), (643, 653))]
    for x in (493.6, 505.4, 516.9, 528.3, 539.8, 551.2, 562.8, 574.2, 585.2, 596.6, 608, 619.4, 631, 641.8, 654.2, 665.2, 676.6, 688, 699.4, 710.4, 720): g.draai(x, 1436.2, 3.5, SPIJL, -17)
    # onderbouw en trap
    g.vlak((362.6, 1453, 994, 1488.4), 28, 54); grond(g, 356, 996, 1488.4, 100, 60)
    for i, (a, e) in enumerate(((733, 827.6), (753, 833.6), (773, 839.2), (795, 845), (816.4, 851.6), (837, 857))):
        y = 1482.4-6.2*i; u = 71-7*i
        for x, q in ((a, u), (e, u+14)): g.vlak((x+1.6, y+1.4, 994, 1488.4), q-1.4, -20); g.vlak((x, y, 994, y+1.8), q, -20)


# ---- Fig. 10: pijler met rondstaven ----
def fig_10(g):
    # 10: vierkante pijler met rondstaven op de hoeken, waarop de profielen van twee bogen doodlopen.
    x0, x1, D, u = 866.7, 946.7, 80, -40; c = 906.7; lw = vloei([(860, 1056), (862, 1068), (865, 1082), (866.7, 1095), (866.7, 1116.4)], 4); rw = vloei([(954, 1039), (950.6, 1058), (948, 1076), (946.7, 1094), (946.7, 1116.4)], 4); M = Polygon([*lw, *rw[::-1], (941, 1036), (907, 1044), (875, 1051.4)])
    gl = vloei([(873.4, 1050), (877.4, 1068), (880.4, 1084), (881.6, 1096), (879.6, 1104), (874, 1108.4), (866, 1108.6)], 4); gr = vloei([(942.6, 1034), (936.6, 1056), (933.6, 1078), (932.4, 1096), (934.6, 1104), (940, 1108), (948, 1108)], 4)
    F = [LineString(q).buffer(1.6, cap_style=2) for q in (gl, gr)]; H = [Polygon([*gl, (850, 1108.6), (850, 1040)]).buffer(0), Polygon([*gr, (965, 1108), (965, 1030)]).buffer(0)]; [g.vlak(d, -7, D) for d in delen(M)]; [g.vlak(d, 0, 8) for d in delen(M.difference(unary_union([*F, *H])))]
    for w, b, s in ((lw, gl, 1), (rw, gr, -1)):
        p = vloei([(867.2, 1053), (870, 1068), (872.6, 1082), (873.8, 1096)] if s > 0 else [(947.8, 1036.6), (943.6, 1058), (940.6, 1078), (939.4, 1096)], 4); steel(g, p, 6.2, 6.2, -6, 1); x = 873.6 if s > 0 else 939.8
        [bloemblad(g, x+s*d, 1106.6, l, 5.4, s*a, 3, -1.6, .7) for d, l, a in ((3, 13, -14), (0, 14.6, -6), (-3, 13.6, -14), (4.6, 9, 14))]; bol(g, x, 1104.6, 7, 3.6, hoog=4, uit=-2.6)
    [g.vlak(d, 2.4, -6) for d in delen(unary_union([Polygon([(866, 1058), (874.6, 1051.6), (909, 1043), (905.4, 1027), (873.6, 1037.6)]), Point(866.4, 1046).buffer(6.8, quad_segs=6)]))]
    doos(g, x0, x1, 0, D, 1145, 'r1.6+1.4 t4.4+2.2 r3+2.2 r4-1.2 r.1+8.6 p2.9+2.5 r7 p6-13.4'); g.vlak((x0, 1115, x1, 1117), 0, D); P = rolpijler(x0, x1, 0, D, 7.4); g.vlak((x0, 1144.6, x1, 1161.6), 0, D); [plan(g, list(d.exterior.coords)[:-1], *y) for d in delen(P) for y in ((1196, 1161), (1297, 1283))]
    A = Polygon([(x0, 1144.8), (x1, 1144.8), (x1, 1161), *vloei([(941, 1161.6), (935.4, 1165.6), (931.6, 1172), (930.4, 1181)], 4), *vloei([(883, 1181), (881.8, 1172), (878, 1165.6), (872.4, 1161.6)], 4), (x0, 1161)]); r = lambda d: Polygon([(872+d, 1148.4+d), (941.4-d, 1148.4+d), (941.4-d, 1157.6-d*.6), *vloei([(935.4-d, 1160.4-d*.6), (930-d, 1165-d*.6), (926.8-d, 1170.6-d*.4), (925.6-d, 1177.4-d)], 4), *vloei([(887.8+d, 1177.4-d), (886.6+d, 1170.6-d*.4), (883.4+d, 1165-d*.6), (878+d, 1160.4-d*.6)], 4), (872+d, 1157.6-d*.6)]).buffer(0); [g.vlak(d, 2, -1) for q in (A.difference(r(0)), r(2.4)) for d in delen(q)]
    for s, x in ((1, x0+7.6), (-1, x1-7.6)):
        [bloemblad(g, x+s*d, 1180, l, 6, s*a, 3.4, -.6, .7) for d, l, a in ((4, 14, 8), (0, 17, 0), (-4, 17.6, -4), (5.6, 9, 24))]
        for y in (1184.6, 1297): g.draai(x, y, 8, 'k.8+.8 r2.6+.2 k.8-.8', -7.6)
    [g.vlak(d, 3.6, 4) for d in delen(Polygon([(x, 1200.4+y) for x, y in P.exterior.coords]))]
    W = afgekant(x0, x1, 0, D, 4.6); plan(g, W, 1330, 1296.6); omheen(g, W, 1365.6, 'r14.6+13.6 h10.4-6.4 r2.8+.8 k8-7.4'); omheen(g, W, 1387, 'r18.6+17.4 p3-3.8'); doos(g, x0, x1, 0, D, 1407, 'r20+17.4'); q = 17.4
    for s, x in ((1, x0-q), (-1, x1+q)): stopje(g, ((x+s*12.6, -q), (x, -q), (x, -q+12.6)), 6, 1387)
    grond(g, 838, 984, 1407, 32, D+32)


@blad('056L', 'Arcaden: bogen van baksteen en natuursteen op zuilen en pijlers, met kapitelen, voeten en doorsneden en een rijke bogenrij op gekoppelde zuilen', (18, 5), 1568)
def _(b, H):
    g = Gevel(b, H)
    for f, d in ((fig_1, 1.3), (fig_2, 1), (fig_3, 1.35), (fig_4, 1.3), (fig_5, 1.35), (fig_6, 1.4), (fig_7, 1.3), (fig_9, 1.4), (fig_8, 1.35), (fig_10, 1)): dieper(g, d, lambda: f(g))
