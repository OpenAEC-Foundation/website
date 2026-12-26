"""Gugel, plaat IV.70: een chalet forestier, een houten zaal op palen met een veranda rondom en een hoge dwarskap.

De zaal staat een keer in haar eigen maten, met de hoogten van figuur 1: een voorgevel, een achtergevel en een kopgevel, elk met hun stuk veranda en dak.
Figuur 1a en 1b zijn dezelfde helft, van voren en van achteren gezien; figuur 2 en 3 zijn een kwart, doorgesneden en van opzij gezien."""
from i_162_klokketorens import *
from i_159_geveltoppen import planken
from i_12_dakvensters import hals, opvlak
from i_161_tuinhuis import bk, dwars_h
from i_179_wachthuisje_hangar import bak_213 as bak, rand_vak, spiraal

B_242, H_242 = '242L', 1148
DIEP, LANG, VL, VK = 132., 563., 69., 73.                               # halve diepte en halve lengte van de zaal, uitsprong van de veranda langs de lange en de korte zijde
RIJ = (110, 260, 408, 558)                                              # de hoofdstijlen langs de lange zijde, vanaf het midden
HELLING = 134/149                                                       # de dwarskap: daling per eenheid


def knip(h, K):
    """Een tekenfunctie die alles buiten K weglaat, zodat een gevel ook half kan staan."""
    def p(v, u, d, mat=HOUT, gaten=(), klein=.6):
        for q in delen(h.vorm(v).intersection(K)): pl(h, q, u, d, mat, gaten, klein)
    return p


def schot(p, v, b, u, d, liggend=0):
    """Beschieting van losse delen, staand of liggend, op een doorlopende achterplaat."""
    x0, y0, x1, y1 = v; n = max(1, round((y1-y0 if liggend else x1-x0)/b)); s = (y1-y0 if liggend else x1-x0)/n; p((x0+.2, y0+.2, x1-.2, y1-.2), u-.7, d-.5)
    for i in range(n): p((x0, y0+i*s+.3, x1, y0+(i+1)*s-.3) if liggend else (x0+i*s+.3, y0, x0+(i+1)*s-.3, y1), u, d)


def schroten(p, x0, x1):
    """Staande delen met ronde ondereinden en twee rijen schubben erboven."""
    n = max(1, round((x1-x0)/7.7)); s = (x1-x0)/n; p((x0, 437, x1, 527), .3, 2)
    for i in range(n):
        a, e = x0+i*s+.3, x0+(i+1)*s-.3; m = (a+e)/2; r = (e-a)/2
        for y0, y1, u in ((452, 528, 1.4), (443, 458.6, 2.2), (437, 449, 3)): p(box(a, y0, e, y1-r).union(Point(m, y1-r).buffer(r, 5)), u, 1.2)


def raamgroep(p, m):
    """Een luik met liggende latten en daarboven drie boogramen, tussen twee tussenstijlen."""
    p(rand_vak(m-29, 440, m+29, 526, 4), 2.6, 4.4); p(rand_vak(m-25.6, 443.4, m+25.6, 522.6, 1.4), 3.4, 3); schot(p, (m-25, 444, m+25, 522), 7.9, 1.2, 3, 1)
    for x in (m-24, m, m+24):
        op = poort(x-9, x+9, 428, 400, 392.4); p((x-11.8, 390, x+11.8, 431), 1.4, 4.4, HOUT, [op]); p(op.buffer(.3), -1.6, .8, GLAS); p(bak(x, 392.6, 428, 1.2), -.4, 1); [p(box(x-9, y-.6, x+9, y+.6).intersection(op), -.6, 1) for y in (402, 415)]
    for x, b in ((m-35, 6), (m+35, 6), (m-12, 3.2), (m+12, 3.2)): p(bak(x, 370, 534 if b > 4 else 431, b), 3.2+(b > 4)*.8, 5)
    schot(p, (m-32, 371, m+32, 385), 7, .8, 3, 1)


def rondeel(p, x0, x1, schijf=1):
    """Het bovenvak naast de ramen: liggende delen, met een rond paneel."""
    m = (x0+x1)/2; schot(p, (x0, 390, x1, 431), 8.2, .8, 3, 1); schot(p, (x0, 371, x1, 385), 7, .8, 3, 1)
    if schijf: p(Point(m, 415).buffer(10, 12), 2.6, 3, HOUT, [Point(m, 415).buffer(8, 12)]); p(Point(m, 415).buffer(8.2, 12), 1.6, 1.4, WIT)


def hoofdstijl(p, x):
    p(bak(x, 370, 566, 9), 5, 9)
    for y in (393, 402, 411, 420): p(box(x-5.6, y, x+5.6, y+4.4), 6.4, 2); p(bak(x, y+5.2, y+8, 6), 6, 2)


# --- De veranda -------------------------------------------------------------------------------------
def pijler(h, x, u, b=10., y0=580, y1=626):
    n = round((y1-y0)/5.1); s = (y1-y0)/n
    for i in range(n): k = b/2-(i % 2)*.4; bk(h, (x-k, y0+i*s+.2, x+k, y0+(i+1)*s-.2), u+k, u-k, BAK)


def schoorstuk(h, x, u, s, B=28.):
    """Een uitgezaagd schoorstuk onder de verandabalk, met een hangknop aan het eind."""
    v = Polygon([(2.6, 436), (B+3, 436), (B+3, 440), (B-4, 441), (12, 452), (9.4, 458), (6, 459), (2.6, 468)]).difference(Polygon([(5, 449), (5, 440), (15.6, 440)]).buffer(-.3)); bk(h, Polygon([(x+s*a, y) for a, y in v.exterior.coords], [[(x+s*a, y) for a, y in r.coords] for r in v.interiors]), u+1.4, u-1.4); bk(h, bak(x+s*B, 440, 444, 3.4), u+1.7, u-1.7); hals(h, x+s*B, u, [(1.4, 444), (2.2, 446), (1.2, 448), (.2, 450)], HOUT, 1)


def verandastijl(h, x, u, S=(-1, 1), top=1):
    """Een verandastijl: gebundelde kop met kruishouten, schoorstukken, een pinakel erboven en een gemetselde poer eronder."""
    for y0, y1, b in ((474, 531, 5.4), (436, 460, 7), (460.6, 463, 11), (463.2, 468, 8.6), (468.2, 470.4, 10), (470.6, 473.8, 7), (531.2, 535.8, 8), (536, 566, 8)): bk(h, bak(x, y0, y1, b), u+b/2, u-b/2)
    bk(h, box(x-9, 454, x+9, 458), u+2, u-2); bk(h, bak(x, 454.3, 457.7, 3.6), u+9, u-9); pijler(h, x, u); [schoorstuk(h, x, u, s) for s in S]
    if top: bk(h, bak(x, 420, 430, 5), u+2.5, u-2.5); hals(h, x, u, [(3, 420), (4.8, 418.6), (4.8, 417), (2.4, 415.6), (2, 413), (3, 412), (2.8, 410.6), (.2, 406)], HOUT, 1)


def balusters(h, X, u, y0=536, y1=566, diep=2.):
    """Een balustrade tussen de punten X = (van, tot) op uitsprong u."""
    a, e = min(X), max(X); bk(h, (a, y0, e, y0+3.4), u+3.4, u-3.4); bk(h, (a, y1-5, e, y1-1), u+2, u-2); n = max(1, round((e-a)/7.5)); s = (e-a)/n
    for i in range(n): x = a+s*(i+.5); bk(h, bak(x, y0+3.4, y1-5, 3.4), u+diep/2, u-diep/2); bk(h, bak(x, y0+7, y1-9, 4.6), u+diep/2+.5, u+diep/2-.2)


def vloerrand(h, X, u, d):
    """De verandavloer met klossen en een randbalk."""
    a, e = min(X), max(X); bk(h, (a, 566, e, 570), u+5, d); bk(h, (a, 576, e, 580), u+1, u-5); n = max(1, round((e-a)/10)); s = (e-a)/n
    for i in range(n): bk(h, bak(a+s*(i+.5), 570, 576, 4.4), u+4, u-6)


# --- Het dak ----------------------------------------------------------------------------------------
def patroon(k, r):
    """Welke leien licht zijn: onderaan een net van ruiten, daarboven een rij ruiten en een rij v-vormen; k telt in halve leien, r in rijen vanaf de goot."""
    if r < 9: return (k+r) % 8 == 0 or (k-r) % 8 == 0
    m = (k+11) % 22-11; v = k % 22-11
    return abs(m)+abs(r-12)*1.2 <= 3.4 if r < 15 else abs(abs(v)-(r-15)*1.1) <= 1.4


def leidak_(h, P, buiten, net=1, b=7., d=5.6):
    """Een leien dakvlak door de punten P = (x, uit, y) met ronde leien; de lichte leien vormen het patroon."""
    def doe(q, f):
        v = Polygon([f(p) for p in P]).buffer(0); x0, y0, x1, y1 = v.bounds; q.vlak(v, 0, 1, LEI); q.vlak(v.buffer(-.3), -1.3, 2.6, HOUT); r = 0; y = y1; X0 = f((0, P[0][1], P[0][2]))[0]
        while y > y0-d:
            for i in range(math.floor((x0-X0)/b)-1, math.ceil((x1-X0)/b)+2):
                X = X0+(i-(r % 2)/2)*b; s = Polygon([(X+.16, y-d+.1), (X+b-.16, y-d+.1), (X+b-.16, y-b*.36), (X+b*.8, y-b*.1), (X+b/2, y), (X+b*.2, y-b*.1), (X+.16, y-b*.36)])
                for w in delen(s.intersection(v)):
                    if w.area > .5: z = q.H-y; q.zet(LOOD if net and patroon(2*i-r % 2, r) else LEI, 0, round(-1.5-z/d, 2), .2, omhoog(q, w), round(1/d, 5), 0, 1)
            y -= d; r += 1
    opvlak(h, P, doe, buiten)


def zinkdak(h, P, buiten, L):
    """Een zinken dakvlak met roeven L = [(punt, punt), ...]."""
    opvlak(h, P, lambda q, f: q.vlak(Polygon([f(p) for p in P]).buffer(0), 0, 2, LOOD), buiten); [stok(h, a, e, 1, mat=LOOD) for a, e in L]


def lantaarnwand(p, a, e, u, X):
    """De open strook onder het bovendak: stijlen op X en kruislings latwerk voor het donker."""
    p((a, 256.4, e, 259.4), u+1.6, 4); p((a, 276.4, e, 280.6), u+1.6, 4); p((a, 257, e, 280), u-5, 1.4, NOTEN); [p(bak(x, 258, 278, 3.6), u+1.4, 4) for x in X]; [p((x0+1.8, 268.6, x1-1.8, 270), u+.8, 1.6) for x0, x1 in zip(X, X[1:])]
    for x0, x1 in zip(X, X[1:]):
        V = box(x0+1.7, 259, x1-1.7, 277); n = round((x1-x0)/6.2); s = (x1-x0)/n; L = [lat((x0+s*i, 259), (x0+s*i+t*10, 269), 1) for i in range(-2, n+3) for t in (-1, 1)]+[lat((x0+s*2*i, 269.4), (x0+s*2*i+t*13, 277), 1.2) for i in range(-1, n//2+2) for t in (-1, 1)]
        p(unary_union(L).intersection(V), u, 1, klein=.1); [p(Point(x0+(x1-x0)*q, 273).buffer(1.8, 5), u+.4, 1, WIT) for q in (.18, .5, .82)]


def goot(p, h, a, e, u):
    """De gootbak: een voorbord met een rij ruitjes, lijsten, een uitgezaagde kam erop en de bodem tot aan de muur."""
    a, e = min(a, e), max(a, e); p((a, 356, e, 370), u, 2.4); p((a, 354.6, e, 357.4), u+1.6, 4); p((a, 367, e, 371), u+2, 5); n = max(1, round((e-a)/5.6)); s = (e-a)/n; bk(h, (a, 368, e, 370), u-2.4, 0)
    for i in range(n): x = a+s*(i+.5); p(Point(x, 362.2).buffer(2.4, 1), u+.9, 1, klein=.1); i % 2 or p(Polygon([(x-3.6, 355), (x-2.4, 352), (x, 349.6), (x+2.4, 352), (x+3.6, 355)]), u+.4, 1.2)


def gootschoor(h, x, u):
    dwars_h(h, x, lambda k: pl(k, lat((3, 398), (u-6, 370), 4).intersection(box(4, 360, 99, 400)), 2, 4))


# --- Het schild met de palmet: detail A, en klein aan de goot ------------------------------------------
def schildkop(h, x, y, k, u, fijn=0, palmet=1):
    """Een schild met een kroonlijst en een palmet; y is de bovenkant van de goot, k de schaal ten opzichte van detail A."""
    B = lambda b, y0, y1, o, mat=HOUT: pl(h, box(x-b*k, y+(y0-172)*k, x+b*k, y+(y1-172)*k), u+o*k, max(1.2, o*k*.9), mat, klein=.1); Q = lambda P: Polygon([(x+a*k, y+(b-172)*k) for a, b in P])
    for b, y0, y1, o in ((23, 137, 212, 8), (28, 127, 131, 15), (26, 131.2, 137, 12), (18.5, 118, 127, 8), (23.5, 110, 118, 12.6), (27, 199, 205, 10.6), (28, 205.2, 212, 13), (12.5, 222, 244, 7), (10, 244.2, 250, 8.4)): B(b, y0, y1, o)
    if fijn: [B(*v) for v in ((25, 124, 126.8, 11), (21, 118.2, 120.4, 10), (22, 107.6, 109.8, 10.6), (24.4, 113, 115.4, 14), (24.6, 137.2, 139.6, 10), (23.6, 148, 151, 9.6))]
    V = Q([(-19.6, 153), (19.6, 153), (19.6, 183), (5.4, 198), (-5.4, 198), (-19.6, 183)]); pl(h, V, u+11*k, max(1.2, 4*k), HOUT, [V.buffer(-3.2*k, join_style=2)]); pl(h, V.buffer(-3*k, join_style=2), u+9*k, 1, WIT, klein=.1)
    pl(h, Q([(-22, 212.4), (22, 212.4), (12.6, 221.8), (-12.6, 221.8)]), u+9*k, max(1.2, 6*k)); pl(h, Q([(-9.4, 250.2), (9.4, 250.2), (0, 260)]), u+6*k, max(1.2, 5*k), klein=.1); pl(h, box(x-8.6*k, y+51*k, x+8.6*k, y+68*k), u+9.2*k, max(1, 2.4*k), HOUT, [box(x-5.6*k, y+54*k, x+5.6*k, y+65*k)], klein=.1)
    if not palmet: hals(h, x, u+4*k, [(18*k, y-62*k), (15*k, y-66*k), (8*k, y-70*k), (6*k, y-76*k), (9*k, y-80*k), (7*k, y-84*k), (.3, y-92*k)], HOUT, 1); return
    for a, l in ((0, 33), (-26, 30), (26, 30), (-52, 25), (52, 25), *(((-76, 20), (76, 20)) if fijn else ())): w = math.radians(a); bol(h, x+l*.56*k*math.sin(w), y+(107-l*.56*math.cos(w)-172)*k, 4.6*k, l*.5*k, draai=a, hoog=3.4*k, uit=u+5*k, mat=HOUT)
    if fijn: h.knop(x, y-65*k, 5*k, [(0, 0), (0, 2), (1.4, 3.2), (4, 3.6)], u+8*k, HOUT); [bol(h, x+s*11*k, y-66*k, 3.4, 5, draai=s*70, hoog=2.6, uit=u+7*k, mat=HOUT) for s in (-1, 1)]


# --- De dwarskap ------------------------------------------------------------------------------------
def rake(t): return 185+HELLING*t


def dwarskap(h, s, u, top):
    """Een halve dwarskap aan de zijde s, van de nok van de zaal tot uitsprong u: leien, windveer, hogels, kam en pinakel."""
    leidak_(h, [(s*.3, -DIEP, 185), (s*.3, u, 185), (s*150, u, 320), (s*150, -17, 320), (s*105.6, -75, 280), (s*79, -75, 256), (s*40, -DIEP, 221)], (s, 0), 0)
    m = lambda P: Polygon([(s*x, y) for x, y in P]).buffer(0)
    pl(h, m([(-28, rake(-28)), (150, rake(150)), (150, rake(150)+9), (-28, rake(-28)+9)]), u+3+(s > 0)*.8, 4); pl(h, m([(-28.6, rake(-28.6)-1.2), (151, rake(151)-1.2), (151, rake(151)+2.4), (-28.6, rake(-28.6)+2.4)]), u+5+(s > 0)*.8, 7)
    for t in range(20, 100, 11): x, y = s*t, rake(t); pl(h, unary_union([lat((x, y), (x-s*1.6, y-6), 3), Point(x-s*2, y-7).buffer(3, 6), Point(x+s*2.4, y-5).buffer(2, 5)]), u+3.6, 2.4)
    voet = m([(150, rake(150)), (152, 306), (149, 298), (152, 289), (148, 279), (144, 283), (146, 291), (141, 296), (142, 303), (134, 302), (128, rake(128))]); pl(h, voet.union(unary_union([Point(s*x, y).buffer(r, 6) for x, y, r in ((141, 291, 3.4), (134, 299, 3), (147, 278, 2.8))])), u+4, 2.6, HOUT, [Point(s*x, y).buffer(r, 5) for x, y, r in ((146, 307, 2.6), (147.6, 286, 1.6), (141, 291, 1.2))])
    def kam(k):
        n = round((u+DIEP-4)/12); L = [-DIEP+12*(i+.5) for i in range(n)]; pl(k, unary_union([box(-DIEP+.2, 182, u-1, 187)]+[Point(x, 178.6).buffer(4.6, 7) for x in L]+[Polygon([(x-2.6, 175.6), (x-3, 171.4), (x, 173.4), (x+3, 171.4), (x+2.6, 175.6)]) for x in L]), .7, 1.4, HOUT, [Point(x, 178.6).buffer(2, 5) for x in L])
    dwars_h(h, s*1, kam); bk(h, (min(s*.3, s*4), 188, max(s*.3, s*4), 197), u-1, -DIEP+1)
    krul = [LineString(vloei([(s*x, y) for x, y in P], 6)).buffer(b, 6) for P, b in (([(1, 178), (9, 174), (18, 169), (21, 162), (17, 157), (12.6, 159), (13.4, 162.6)], 1.7), ([(1, 166), (6, 164), (9.4, 158), (7, 152), (3.6, 153)], 1.5))]+[lat((s*.4, 170.6), (s*17, 170.6), 2.6)]
    pl(h, unary_union(krul).intersection(box(min(s*.3, s*40), 0, max(s*.3, s*40), 999)), u+2, 2)
    if not top: hals(h, 0, u+6, [(3, 190), (3, 160.4), (2.6, 160)], HOUT, 1)
    else: hals(h, 0, u+6, [(3, 190), (3, 160), (4.4, 157), (4.4, 154), (2.6, 151), (2.2, 147), (4.6, 144), (4.6, 141), (2.4, 139), (2, 133), (3, 130), (.3, 125)], HOUT, 1)


def franje(h, a, e, y0, y1, u, n):
    """Een rij hangende plankjes met ronde ondereinden."""
    a, e = min(a, e), max(a, e); s = (e-a)/n; r = s/2-.4
    for i in range(n): x = a+s*(i+.5); pl(h, box(x-r, y0, x+r, y1-r).union(Point(x, y1-r).buffer(r, 5)), u, 1.6)


def dakvoetvak(h, s, u):
    """Het vlak onder de voet van de dwarskap: een balk met franje; het vak erboven blijft voor de gevel zelf."""
    X = sorted((s*84, s*150)); pl(h, (X[0], 325, X[1], 330), u+2.4, 5); franje(h, *X, 330, 343, u+.6, 13); bk(h, (min(s*144, s*149), 320, max(s*144, s*149), 330), u-4, -10)


def schubstijl(p, x, y0=350, y1=530):
    """Een stijl die met gekruiste klampen is bekleed."""
    n = round((y1-y0)/14.2); s = (y1-y0)/n; p(bak(x, y0, y1, 12), 5, 9)
    for i in range(n): y = y0+s*i; p(box(x-11, y+1, x+11, y+7).buffer(-1.4).buffer(1.4, 3), 7, 3); p(box(x-7.4, y+8.4, x+7.4, y+s-.6), 6.4, 2)


def voorbouw(h, s):
    """De entree aan de voorzijde: de uitgebouwde topgevel, het portaal en de trap (halve breedte)."""
    W = 71.; K = box(min(s*.3, s*160), 0, max(s*.3, s*160), 9e3); q = knip(h, K); p = lambda v, u, d, mat=HOUT, gaten=(), klein=.6: q(v, W+u, d, mat, gaten, klein); X = lambda a, y0, e, y1: box(min(s*a, s*e), y0, max(s*a, s*e), y1)
    # beneden: twee beklede stijlen, het portaal met een boog en een borstwering met een kruis
    for t in (99, 47): schubstijl(p, s*t); p(bak(s*t, 530.4, 566, 21), 6, 14); p(rand_vak(s*t-8, 535, s*t+8, 561, 2), 7.4, 3); pijler(h, s*t, W, 12)
    b = poort(s*73-12, s*73+12, 530, 452, 441); p(X(59, 437, 87, 530), 1, 5, HOUT, [b]); p(b.buffer(1.6).difference(b).intersection(box(-99, 440, 99, 530)), 2.2, 2)
    p(X(59, 530.4, 87, 534), 3, 6); p(X(59, 562, 87, 566), 3, 6); schot(p, (s*73-13.6, 534.4, s*73+13.6, 561.6), 6.8, .4, 3); [p(lat((s*73-13, 535+(0 if j > 0 else 26)), (s*73+13, 561-(0 if j > 0 else 26)), 4), 2+j*.3, 2) for j in (-1, 1)]; p(X(58, 430, 88, 437), 3, 6)
    # het middenvak: liggende delen met een vierkant paneel, het naambord en de ronde boog boven de deur
    schot(p, (min(s*59, s*87), 302, max(s*59, s*87), 430), 8.5, .6, 3, 1); p(rand_vak(s*73-9.6, 404.4, s*73+9.6, 423.6, 2.4), 2.6, 3); p(box(s*73-7.4, 406.6, s*73+7.4, 421.4), 1.8, 2, WIT)
    boog = lambda r: Point(s*.3, 345).buffer(r, 16).intersection(X(0, 300, 40, 345)); schot(p, (min(s*.3, s*36), 302, max(s*.3, s*36), 368), 8.2, .3, 3, 1); p(boog(38).difference(boog(33)), 5, 4); p(boog(22).difference(boog(18.6)), 5, 4); p(boog(33.2).difference(boog(21.8)), 2.4, 2); p(boog(18.8), 2, 1, GLAS)
    for i in range(6): w = math.radians(7.5+15*i); p(lat((s*22*math.cos(w), 345-22*math.sin(w)), (s*33*math.cos(w), 345-33*math.sin(w)), 1.4), 3.4, 1.4)
    p(X(0, 345, 37, 349), 3.4, 5); p(X(0, 369, 36, 385), 5, 5); p(X(0, 371.4, 33.6, 382.6), 6, 1.4, WIT); p(Point(s*28, 377).buffer(3, 1), 7, 1.4)
    p(X(0, 385.4, 36, 392), 3, 6); p(X(34, 392, 37, 530), 2, 6); p(Polygon([(s*34, 392), (s*20, 392), (s*25, 399), (s*31, 404), (s*34, 418)]), 1.6, 3)
    schildkop(h, s*47, 355, .6, W+7, 0, 0)
    # boven: staande delen met een uitgezaagde rand, een balk en een franje, en de hangende rand langs de windveer
    V = X(0, 180, 112, 282).intersection(Polygon([(0, 190), (s*200, 190+200*HELLING), (s*200, 500), (0, 500)]))
    for i in range(14): x = s*8*(i+.5); [p(d, .8, 3) for d in delen(V.intersection(box(x-3.7, 0, x+3.7, 999)))]
    p(V.buffer(-.3), .1, 2); p(X(0, 282.4, 87, 289), 4, 7); franje(h, s*1, s*87, 289, 300.6, W+2.6, 12); [p(Point(s*8*(i+.5), y).buffer(1.7, 1), 1.4, 1, ZWART, klein=.1) for i in range(6) for y in (246, 256, 266, 276) if rake(8*i+12) < y-12]
    [p(bak(s*t, rake(t)+6, 282, 6), 3, 3) for t in (47, 87)]
    U = 111.; E = Polygon([(s*88, rake(88)+7), (s*147.8, 325), (s*88, 325)]).buffer(0); dakvoetvak(h, s, U-5); n = 8
    for i in range(n): [pl(h, d, U-3, 2.4) for d in delen(E.intersection(X(88+61*i/n+.3, 0, 88+61*(i+1)/n-.3, 999)))]
    for i in range(17): t = 4+8.4*(i+.5); y = rake(t)+8; pl(h, box(s*t-3.6, y-3, s*t+3.6, y+10).union(Point(s*t, y+10).buffer(3.6, 5)), U-.6, 1.6)
    # de zijkant van het portaal
    def zij(k):
        for x, b in ((5, 9), (66, 9)): pl(k, bak(x, 330, 566, b), 4, 8)
        r = knip(k, box(0, 0, 71, 999)); schot(r, (9, 330, 62, 430), 8.4, .6, 3, 1); pl(k, (9, 386, 62, 391), 2.4, 5); pl(k, (9, 430, 62, 440), 2.4, 6); balusters(k, (9.6, 61.4), 0)
        for x, t in ((10, 1), (61, -1)): pl(k, Polygon([(x, 440), (x+t*14, 440), (x, 474)]), 1.4, 2.8, HOUT, [Polygon([(x+t*2.4, 443), (x+t*9, 443), (x+t*2.4, 459)])])
    dwars_h(h, s*110, zij); bk(h, X(0, 566, 112, 570), W+2, 0); bk(h, X(0, 322, 110, 326), W-4, 2)
    # de muur van de zaal achter het portaal, met de dubbele deur
    b = poort(-34, 34, 566, 440, 420); M = X(0, 330, 111, 566); [q(d, .6, 3) for i in range(14) for d in delen(M.intersection(X(8*i+.3, 0, 8*i+7.7, 999)).difference(b))]; q(M, -.1, 2, HOUT, [b]); q(b.buffer(4).difference(b).intersection(X(0, 0, 60, 566)), 2.4, 5); q(X(0, 431, 111, 437), 3, 6, HOUT, [b])
    D = b.buffer(-1); R_ = [box(s*17-10, 445, s*17+10, 508), box(s*17-10, 516, s*17+10, 558)]; q(D, -1, 3, HOUT, R_); q(R_[0].buffer(.3), -3, 1, GLAS); q(R_[1].buffer(.3), -2.8, 2); [q(box(s*17-10, y-.6, s*17+10, y+.6), -1.6, 1.4) for y in (461, 477, 493)]
    # de trap: een bordes, zes treden, een tussenbordes en weer zes treden, tussen zware wangen
    bk(h, X(0, 566, 86, 626), 118, W+2.4, N)
    for i in range(5): bk(h, X(0, 571+5*i, 86, 626), 131+13*i, 118+13*i, N)
    bk(h, X(0, 596, 86, 626), 226, 183, N); [bk(h, X(0, 601+5*i, 86, 626), 237+11*i, 226+11*i, N) for i in range(5)]
    P = [(77, 626), (77, 553), (122, 553), (122, 562), (184, 591), (228, 591), (228, 599), (284, 621), (284, 626)]; dwars_h(h, s*98, lambda k: (pl(k, Polygon(P), 9, 18, N), pl(k, (75, 549, 125, 553.4), 11, 22, N), pl(k, (181, 588, 231, 592), 11, 22, N), pl(k, Polygon([(125, 559), (182, 586), (182, 590), (125, 563.4)]), 10.4, 20.8, N), pl(k, Polygon([(231, 596), (286, 618), (286, 622), (231, 600.4)]), 10.4, 20.8, N)))


def achterbouw(h, s):
    """De topgevel aan de achterzijde: latwerk achter een grote boog, en een muur met een luik en ramen (halve breedte)."""
    W = 10.; K = box(min(s*.3, s*160), 0, max(s*.3, s*160), 9e3); q = knip(h, K); p = lambda v, u, d, mat=HOUT, gaten=(), klein=.6: q(v, W+u, d, mat, gaten, klein); X = lambda a, y0, e, y1: box(min(s*a, s*e), y0, max(s*a, s*e), y1)
    p(X(0, 440, 29, 526), 2.6, 4.4, HOUT, [X(-1, 444, 25, 522)]); schot(p, (min(0, s*25), 444, max(0, s*25), 522), 7.9, 1.2, 3, 1)
    for x in (0, s*24): op = poort(x-9.6, x+9.6, 428, 400, 392.4); p((x-12, 388, x+12, 431), 1.4, 4.4, HOUT, [op]); p(op.buffer(.3), -1.6, .8, GLAS); p(bak(x, 392.6, 428, 1.2), -.4, 1); [p(box(x-9, y-.6, x+9, y+.6).intersection(op), -.6, 1) for y in (402, 415)]
    schot(p, (min(s*42, s*84), 350, max(s*42, s*84), 431), 8.2, .6, 3, 1); schot(p, (min(s*62, s*84), 440, max(s*62, s*84), 526), 8.2, .6, 3, 1); schot(p, (min(s*31, s*54), 440, max(s*31, s*54), 526), 7.7, .6, 3); schot(p, (min(s*94, s*104), 350, max(s*94, s*104), 530), 8.6, .6, 3, 1)
    for t in (39, 57): p(bak(s*t, 350, 534, 6), 3.6, 6)
    for t in (90, 108): p(bak(s*t, 350, 566, 7), 4, 8, NOTEN); [p(Point(s*t, 354+7.4*i).buffer(2, 1), 5, 1.2, klein=.1) for i in range(28)]
    p(X(0, 431, 112, 437), 4, 7); p(X(0, 527, 112, 534), 4.4, 8); schot(p, (min(0, s*112), 534, max(0, s*112), 566), 7.6, .8, 3); p(X(0, 355, 34, 371), 5, 6); p(X(0, 357.4, 31.6, 368.6), 6, 1.4, WIT); p(Point(s*26, 363).buffer(3, 1), 7, 1.4); schot(p, (min(0, s*42), 371, max(0, s*42), 388), 8, .8, 3, 1); schildkop(h, s*47, 355, .5, W+4, 0, 0)
    p(X(0, 350, 112, 566), -1.8, 1.6, HOUT, [box(min(s*a, s*e), 389, max(s*a, s*e), 430) for a, e in ((-12, 11), (13, 35))])
    # boven: staande delen in twee verdiepingen, elk met ronde ondereinden
    for y0, y1, u in ((180, 284, 2.6), (280, 350, .8)):
        for i in range(14):
            x = s*8*(i+.5); a = max(y0, rake(8*(i+.5))+4)
            if a < y1-6: p(box(x-3.6, a, x+3.6, y1-3.6).union(Point(x, y1-3.6).buffer(3.6, 5)), u, 1.8)
    p(Polygon([(0, 190), (s*112, 190+112*HELLING), (s*112, 350), (0, 350)]), -.4, 2)
    # het overstek: een boog, met kruislings latwerk tussen boog en windveer
    U = 48.; R = lambda r: Point(0, 320).buffer(r, 24); V = Polygon([(0, rake(0)+7), (s*147.8, 325), (0, 325)]).intersection(X(.3, 0, 149, 325)).buffer(0); veld = V.difference(R(87)); q((R(93).difference(R(87))).intersection(X(0, 0, 160, 325)).intersection(V), U, 4); q((R(84).difference(R(82))).intersection(X(0, 0, 160, 325)).intersection(V), U-.6, 3)
    L = unary_union([lat((-40+9.4*i, 180), (-40+9.4*i+t*150, 330), 3.4) for i in range(-16, 40) for t in (-1, 1)]); q(L.intersection(veld), U-1, 1.6, klein=.2); q(veld.buffer(-.2), U-2.8, 1, ZWART)
    [q(bak(s*t, rake(t)+7, 325, 5), U+.6, 3) for t in (91, 116)]; q(lat((s*54, 276), (s*76, 252), 4), U+1.4, 3); dakvoetvak(h, s, U-4)
    bk(h, X(0, 566, 112, 570), W, 0); [bk(h, bak(s*t, 340, 346, 6), U-4, 0) for t in (108,)]; dwars_h(h, s*108, lambda k: pl(k, lat((10, 372), (40, 332), 5), 2.5, 5))


# --- De drie gevels ------------------------------------------------------------------------------------
def lange_zijde(h, kant, s, nok=1, top=1):
    """De lange zijde van de zaal aan de kant s, met de halve voor- of achterbouw."""
    p = knip(h, box(min(s*111, s*700), 0, max(s*111, s*700), 9e3)); X = lambda a, y0, e, y1: box(min(s*a, s*e), y0, max(s*a, s*e), y1); voor = kant == 'voor'
    for a, e in zip(RIJ, RIJ[1:]):
        m = (a+e)/2; raamgroep(p, s*m)
        for x0, x1 in ((a+4.5, m-38), (m+38, e-4.5)): Z = sorted((s*x0, s*x1)); schroten(p, *Z); rondeel(p, *Z)
    for t in RIJ[1:]: hoofdstijl(p, s*t); schildkop(h, s*t, 357, .286, 49); gootschoor(h, s*t, 47)
    p(X(112, 385, 562, 390), 4.2, 7); p(X(112, 528, 562, 534), 5.6, 9); p(X(112, 431, 562, 437), 5.6, 9); p(X(112, 364, 562, 370.6), 4.4, 8); schot(p, (min(s*112, s*562), 534, max(s*112, s*562), 566), 7.6, .8, 3); bk(h, X(112, 570, 562, 579), 3, -5); [pijler(h, s*t, -3) for t in (*RIJ, 185, 334, 482)]
    # de veranda
    T = ((), RIJ[1:]) if voor else ((39, 110), RIJ[1:]); trap = None if voor else (153, 217)
    for t in (*T[0], *T[1], 636): verandastijl(h, s*t, VL, top=1); t < 600 and bk(h, bak(s*t, 430.6, 435.4, 4), VL+14, 4)
    a = 112 if voor else .3; bk(h, X(a, 430, 652, 436), VL+2.4, VL-2.4)
    for m in (185, 334, 482): bk(h, bak(s*m, 436, 446, 3), VL+1.6, VL-1.6); hals(h, s*m, VL, [(2, 446), (2.6, 448), (.2, 452)], HOUT, 1); [bk(h, lat((s*m, 445), (s*m+t*12, 436), 2).intersection(box(-999, 436, 999, 460)), VL+1, VL-1) for t in (-1, 1)]; bk(h, bak(s*m, 420, 430, 3), VL+1.5, VL-1.5); hals(h, s*m, VL, [(2.4, 420), (2.6, 418), (1.4, 416), (.2, 411)], HOUT, 1)
    N_ = [a, *(t for t in (*T[0], *T[1], 636))]
    for x0, x1 in zip(N_, N_[1:]):
        if trap and x0 == 110: [balusters(h, (s*b, s*c), VL) for b, c in ((114, 149), (221, 256))]; continue
        balusters(h, (s*(x0+4 if x0 > a else x0), s*(x1-4)), VL)
    vloerrand(h, (s*a, s*640), VL, .4)
    if trap:
        x0, x1 = trap; [bk(h, bak(s*t, 531, 580, 7), VL+3.5, VL-3.5) for t in (149, 221)]; q = knip(h, box(-999, 0, 999, 999)); schot(q, (min(s*x0, s*x1), 537, max(s*x0, s*x1), 563), 8, VL, 2)
        for i in range(11): bk(h, X(x0, 571+5*i, x1, 573.4+5*i), VL+6+9*(i+1), VL+5+9*i)
        def wang(k):
            pl(k, Polygon([(VL+5, 568), (VL+104, 624), (VL+104, 626), (VL+90, 626), (VL+5, 578)]), 1.5, 3); pl(k, Polygon([(VL+4, 536), (VL+97, 584), (VL+97, 587.6), (VL+4, 539.6)]), 3, 6)
            for i in range(12): x = VL+8+7.6*i; pl(k, bak(x, 540+(x-VL-4)*.516, 570+(x-VL-5)*.566, 3.4), 1, 2)
            pl(k, bak(VL+98, 578, 626, 6), 3, 6)
        [dwars_h(h, s*t, wang) for t in (150, 220)]
    # het dak: het grote dak, de lantaarn en het zinken bovendak
    leidak_(h, [(s*105.6, -75, 280), (s*489, -75, 280), (s*587, 25, 350), (s*112, 25, 350), (s*112, -17, 320), (s*150, -17, 320)], (0, 1)); stok(h, (s*489, -75, 280), (s*587, 25, 350), 1.6, mat=LOOD)
    goot(p, h, s*113, s*611, 47); pl(h, X(113, 350, 587, 351.4), 25, 24, LOOD); bk(h, X(113, 355.6, 609, 356.4), 45, 20, LOOD)
    bk(h, bak(s*611, 338, 380, 5), 49.5, 44.5); hals(h, s*611, 47, [(2.6, 338), (3.8, 336), (2, 333), (3, 330), (1.6, 327), (.3, 318)], HOUT, 1); hals(h, s*611, 47, [(2.6, 380), (3.6, 382), (2, 384.6), (.3, 390)], HOUT, 1)
    P = [s*t for t in (81, 118, 155, 192, 229, 266, 303, 340, 377, 414, 451, 486.6)]; lantaarnwand(knip(h, Polygon([(s*82, 256), (s*109, 281), (s*489, 281), (s*489, 256)])), *sorted((s*82, s*489)), -75, sorted(P)); zinkdak(h, [(s*40, -DIEP+.3, 221), (s*449, -DIEP+.3, 221), (s*499, -63, 256), (s*79, -63, 256)], (0, 1), [((s*t, -DIEP+.3+max(0, t-449)*1.38, 220.4+max(0, t-449)*.7), (s*t, -63, 255.4)) for t in range(84, 496, 12)]+[((s*449, -DIEP, 220.6), (s*499, -63, 255.6))]); pl(h, X(80, 255, 498, 258), -63.4, 6)
    if nok:
        bk(h, X(42, 218.6, 450, 222), -DIEP+1.6, -DIEP-1.6, LOOD); [bk(h, Point(s*t, 218.6).buffer(2.4, 4).intersection(box(-999, 210, 999, 218.8)), -DIEP+.8, -DIEP-.8, LOOD) for t in range(50, 446, 12)]; hals(h, s*448, -DIEP, [(3, 219), (3.6, 214), (1.8, 212), (2.6, 209), (1.6, 206), (2, 203), (.3, 199)], LOOD, 1)
    if voor: voorbouw(h, s); dwarskap(h, s, 111., top)
    else: achterbouw(h, s); dwarskap(h, s, 48., top)


def korte_zijde(h, S, trap=0):
    """De kopgevel van de zaal, aan de zijden S (links -1, rechts 1)."""
    a_, e_ = (-300 if -1 in S else .2), (300 if 1 in S else -.2); p = knip(h, box(a_, 0, e_, 9e3)); raamgroep(p, 0)
    for s in S:
        X = lambda a, y0, e, y1: box(min(s*a, s*e), y0, max(s*a, s*e), y1); Z = sorted((s*38, s*72.5)); schroten(p, *Z); rondeel(p, *Z, 0); Z = sorted((s*81.5, s*124.5)); schroten(p, *Z); rondeel(p, *Z); hoofdstijl(p, s*77); hoofdstijl(p, s*128); schildkop(h, s*103, 357, .286, 50); [gootschoor(h, s*t, 48) for t in (77, 128)]
        for t in (77, 129): verandastijl(h, s*t, VK); bk(h, bak(s*t, 430.6, 435.4, 4), VK+14, 4)
        bk(h, X(.3, 430.4, 216, 435.6), VK+2.4, VK-2.4); hals(h, s*179, 48, [(1, 372), (.4, 376)], HOUT, 1)
        [balusters(h, (s*b, s*c), VK) for b, c in ((.3 if not trap else 70, 73), (81, 125), (133, 197)) if c-b > 5]; vloerrand(h, (s*.3, s*131.6), VK, .4); vloerrand(h, (s*132, s*200), VK, VK-6)
        stok(h, (s*57, -74, 280), (s*157, 24, 350), 1, mat=LOOD)
        if trap: [bk(h, X(.3, 572+10.8*i, 58+6*i, 626), VK+13+8*i, VK+5+8*i, N) for i in range(5)]
    b, c = max(-1, min(S)), max(S); l = lambda t: (-t if b < 0 else .2, t if c > 0 else -.2); W = lambda y0, y1, u, d, mat=HOUT, t=131: p((-t, y0, t, y1), u, d, mat)
    W(385, 390, 4.2, 7); W(528, 534, 5.6, 9); W(431, 437, 5.6, 9); W(364, 370.6, 4.4, 8); p((-124, 570, 124, 579), 3, 8); [pijler(h, x, -3) for x in (-77, 0, 77) if a_ < x < e_]; schot(p, (-131, 534, 131, 566), 7.6, .8, 3)
    (x0, x1), (y0, y1), (z0, z1) = l(57), l(157), l(177); leidak_(h, [(x0, -74, 280), (x1, -74, 280), (y1, 24, 350), (y0, 24, 350)], (0, 1)); goot(p, h, z0, z1, 48); bk(h, (z0, 355.6, z1, 356.4), 46, 20, LOOD)
    lantaarnwand(p, *l(57), -74, [x for x in (-54, -18, 18, 54) if a_-40 < x < e_+40]); (x0, x1) = l(69); zinkdak(h, [(x0, -64, 256), (x1, -64, 256), (0, -114, 221)] if b < 0 and c > 0 else [(x0, -64, 256), (x1, -64, 256), (0, -114, 221)], (0, 1), [((t, -114+abs(t)*.725, 220.6+abs(t)*.507), (t, -64, 255.4)) for t in range(-60, 61, 12) if a_ < t < e_]); p((-68, 255, 68, 258), -64.4, 6)


def zetten(g, c, u, zij):
    """Zet gevels om de as (c, u): `zij` = {hoek: (soort, doe)} met 0 voor, 90 rechts, 180 achter en 270 links."""
    for hoek, (U, doe) in zij.items(): wanden(g, c, U, doe, (hoek,), u)


def fig_1a(g): zetten(g, 817, -175, {0: (DIEP, lambda h: lange_zijde(h, 'voor', -1)), 180: (DIEP, lambda h: lange_zijde(h, 'achter', 1, 0)), 270: (LANG, lambda h: korte_zijde(h, (-1, 1)))}); vloer_47(g, box(-LANG+4, 175-DIEP+.3, -.4, 175+DIEP-.3), 566, 570, 817, HOUT)


def fig_1b(g): zetten(g, 817, -175, {0: (DIEP, lambda h: lange_zijde(h, 'achter', 1)), 180: (DIEP, lambda h: lange_zijde(h, 'voor', -1, 0)), 90: (LANG, lambda h: korte_zijde(h, (-1, 1), 1))}); vloer_47(g, box(.4, 175-DIEP+.3, LANG-4, 175+DIEP-.3), 566, 570, 817, HOUT)


def lager(g): return Gevel(g.b, g.H-470, B_242)


def fig_3(g):
    g = lager(g); zetten(g, 483, -600, {0: (LANG, lambda h: korte_zijde(h, (1,), 1)), 90: (DIEP, lambda h: lange_zijde(h, 'achter', -1, 1, 0))}); vloer_47(g, box(.4, 600-LANG+4, DIEP-4, 600), 566, 570, 483, HOUT)


def fig_2(g):
    """De halve dwarsdoorsnede over de ingang: het portaal en de trap links, de zaal met de zoldering, en de kapconstructie."""
    g = lager(g); c = 483; zetten(g, c, 0, {270: (DIEP, lambda h: lange_zijde(h, 'voor', -1, 1, 0)), 180: (LANG, lambda h: korte_zijde(h, (1,)))}); vloer_47(g, box(-DIEP+3, .6, -.4, LANG-4), 566, 570, c, HOUT)
    X = lambda a, y0, e, y1: box(c-max(a, e), y0, c-min(a, e), y1); L = lambda a, y0, e, y1, b: lat((c-a, y0), (c-e, y1), b)
    # de kap van de dwarsbouw, gesneden langs de nok: nokbalk, stijlen, twee regels en gekruiste schoren
    for v, u, d in ((X(1, 188, 240, 197), 3, 7), (X(1, 241, 236, 246), .6, 5), (X(1, 282, 236, 287), .6, 5)): pl(g, v, u, d)
    for t in (235, 200, 130, 48): pl(g, X(t-3.4, 197, t+3.4, 341 if t > 199 else 300), 1.8, 7)
    for a, e in ((198, 229), (133, 162), (197, 168), (51, 80), (126, 98), (4, 44)): pl(g, L(a, 243, e, 198, 5).intersection(X(0, 197, 260, 243)), -.4, 4)
    # de muur van het portaal en van de zaal, met kopse vlakken op de doorsnede
    for v in (X(199, 330, 206, 436), X(126, 290, 133, 436), X(1, 338, 126, 343)): pl(g, v, .8, 8)
    for v in (X(233.6, 188, 239, 197), X(199, 420, 206, 430), X(126, 386, 133, 396), X(126, 431, 133, 440), X(199, 566, 206, 580), X(126, 566, 133, 580)): pl(g, v, 4, 3, KOPS)
    # de zoldering van de zaal: een schuine rand en een vlak midden, met lijsten in vakken
    bk(g, Polygon([(c, 298), (c-90, 298), (c-120, 335), (c-126, 335), (c-126, 331), (c-93, 294), (c, 294)]), 0, -330)
    for u in (0, -108, -216, -324): bk(g, Polygon([(c, 298), (c-90, 298), (c-120, 335), (c-120, 342), (c-114, 338), (c-88, 304), (c, 304)]), u, u-5)
    # de tussenwand met kolommen: boven open, onder een schot met een kruis en een lambrisering
    M = -108.; Z = lambda v, u, d, mat=HOUT, gaten=(): pl(g, v, M+u, d, mat, gaten)
    V = Polygon([(c-.4, 302), (c-88, 302), (c-116, 335), (c-.4, 335)]); Z(V, 0, 2)
    for v in (Polygon([(c-54, 309), (c-85, 309), (c-103, 331), (c-54, 331)]), X(3, 309, 42, 331)): Z(v.buffer(1.8, join_style=2), 1.6, 2, HOUT, [v]); Z(v, .8, 1, WIT)
    Z(bak(c-48, 300, 340, 6), 2.4, 4)
    for t in (86, 122): Z(bak(c-t, 340, 566, 7), 3, 7); Z(box(c-t-5.4, 340, c-t+5.4, 346), 5, 9); Z(box(c-t-5, 446, c-t+5, 452), 4.6, 9); Z(box(c-t-5, 536, c-t+5, 566), 5, 9)
    Z(X(.4, 390, 127, 396), 2.4, 6); Z(X(.4, 335, 127, 341), 2, 6); Z(X(86, 436, 127, 442), 2.4, 6); Z(bak(c-50, 396, 412, 4), 2, 4); q = lambda v, u, d, mat=HOUT, gaten=(), klein=.6: pl(g, v, M+u, d, mat, gaten, klein); schot(q, (c-118.4, 396, c-89.6, 436), 7.2, -1, 3); schot(q, (c-118.4, 442, c-89.6, 530), 7.2, -1, 3); schot(q, (c-118.4, 534, c-89.6, 562), 7.2, -1, 3)
    for j in (-1, 1): Z(lat((c-118, 397 if j > 0 else 435), (c-90, 435 if j > 0 else 397), 4), 1+j*.3, 2)
    Z(X(89.6, 530, 118.4, 534), 2, 4); Z(X(89.6, 562, 118.4, 566), 2, 4); [Z(Point(c-104+t*8.6, 548).buffer(5, 1), 1, 2.4) for t in (-1, 0, 1)]; Z(L(83, 430, 56, 397, 4).intersection(X(50, 396, 83, 440)), 1, 4)
    # de binnenbekleding van de kopgevel, en de fundering onder de vloer
    A = -LANG+8; q = lambda v, u, d, mat=HOUT, gaten=(), klein=.6: pl(g, v, A+u, d, mat, gaten, klein); schot(q, (c-126, 437, c-.4, 566), 7.6, 0, 2); schot(q, (c-126, 336, c-37, 437), 7.6, 0, 2); q(X(.4, 336, 37, 390), 0, 2)
    pl(g, X(.4, 570, 253, 576), 0, 60, HOUT)
    for t in (250, 206, 138, 122): pl(g, X(t-4, 576, t+4, 614), 1, 14, BAK)
    pl(g, X(.4, 592, 253, 614), -3, 60, GROND)


# --- Fig. 4: de plattegrond --------------------------------------------------------------------------
def fig_4(g):
    c, m = 1152, 815; V, W = 9., 24.; muur = lambda v, z=W: [(pl(g, d, z-.8, z), pl(g, d, z, .8, NOTEN)) for d in delen(v)]; X = lambda s, a, y0, e, y1: box(min(c+s*a, c+s*e), y0, max(c+s*a, c+s*e), y1)
    planken(g, box(857, 722, 1446, 908), 9, V, V, AHORN, .4, liggend=1); M = [X(-1, 48, 752, 263, 757), X(1, 0, 751, 263, 757), X(-1, 17, 752, 51, 757), X(-1, 18, 873, 263, 878), X(1, 20, 873, 263, 878)]
    for s in (-1, 1): M += [X(s, 258, 752, 263.6, 878), X(s, 47.6, 757, 51.4, 776), X(s, 47.6, 853, 51.4, 873), box(c+s*49.5-3, 772, c+s*49.5+3, 778), box(c+s*49.5-3, 850, c+s*49.5+3, 856)]+[box(c+s*t-3.6, y-3.6, c+s*t+3.6, y+3.6) for t in (51, 121, 190, 260) for y in (754.5, 875.5)]+[box(c+s*261-3.6, y-3.6, c+s*261+3.6, y+3.6) for y in (778, 850)]
    # het portaal: vier penanten en open zijkanten met een borstwering
    M += [box(c+s*t-4.6, 904.6, c+s*t+4.6, 911.4) for s in (-1, 1) for t in (46, 23.6)]; gat = unary_union([X(-1, t-13, 750, t+13, 759) for t in (86, 155, 224)]+[X(-1, t-13, 871, t+13, 880) for t in (86, 155, 224)]+[box(1134.6, 745, 1151, 760), box(887, 802, 895, 828)]); muur(unary_union(M).difference(gat))
    for v in delen(gat.intersection(unary_union([X(-1, 50, 753.4, 262, 755.6), X(-1, 50, 874.4, 262, 876.6), box(890, 802, 892.4, 828)]))): pl(g, v, W-7, W-7, HOUT); pl(g, v.buffer(-.4), W-1.6, 6, GLAS)
    for s in (-1, 1): muur(X(s, 48, 879, 51, 904), V+7); muur(X(s, 28.4, 906, 41.4, 910), V+7)
    # de balustrade langs de veranda, onderbroken bij de trappen, en de balken erboven als lage strepen
    R = unary_union([box(857, 721, 860, 909), box(857, 721, 1048, 724), box(1080, 721, 1223, 724), box(1256, 721, 1447, 724), box(857, 906.4, 1101, 909.4), box(1206, 906.4, 1447, 909.4), box(1444, 721, 1447, 797), box(1444, 853, 1447, 909)]); muur(R, V+7)
    for t in (51, 121, 190, 260): [pl(g, box(c-t-1, y0, c-t+1, y1), V+1.2, 1.4, HOUT) for y0, y1 in ((724, 751), (879, 906))]
    for y in (754.5, 778, 850, 875.5): pl(g, box(857.4, y-1, 886, y+1), V+1.2, 1.4, HOUT)
    # de trappen: twee rechte achter, de brede voor met een tussenbordes, en ronde treden rechts
    for x0, x1 in ((1048, 1080.6), (1223, 1256)):
        for i in range(10): pl(g, (x0+2, 717.4-4.4*i, x1-2, 721.6-4.4*i), V-.85*(i+1), V-.85*(i+1), AHORN)
        pl(g, (x0-1.4, 674, x1+1.4, 677.6), 3, 3); [pl(g, (x-1.4, 677.8, x+1.4, 721), V, V) for x in (x0, x1)]
    Y = [930+5*i for i in range(7)]+[980+4.6*i for i in range(7)]; pl(g, (1111, 911.6, 1196, 930), V, V, N)
    for i, (a, e) in enumerate(zip(Y, Y[1:])): z = V-.66*(i+1); pl(g, (1111, a+.1, 1196, e-.1), z, z, N)
    for x in (1106, 1201):
        pl(g, (x-4.6, 912, x+4.6, 1015), 6, 6, N); [pl(g, (x-5.4, y0, x+5.4, y1), 11, 11, N) for y0, y1 in ((911.8, 932), (960, 982), (1007, 1016))]
    for i, (b, d) in enumerate(((39, 17), (35, 12), (28, 6))): z = 2.4*(i+1); pl(g, box(1447.4, 825-b, 1447.4+d-6, 825+b).buffer(5, 8).intersection(box(1447.4, 700, 1500, 900)), z, z if i == 0 else 2.4, N)


# --- De details ------------------------------------------------------------------------------------
def fig_a(g):
    x = 181.5; schildkop(g, x, 172, 1, 6, 1)
    for s in (-1, 1):
        X = lambda a, y0, e, y1: box(min(x+s*a, x+s*e), y0, max(x+s*a, x+s*e), y1); E = 96 if s < 0 else 184
        for y0, y1, u in ((171.4, 176.4, 7), (176.6, 181, 5), (199.6, 205, 5), (205.2, 211.4, 7.6)): pl(g, X(22, y0, E, y1), u, u+3)
        pl(g, X(22, 181, 68, 199.6), 2, 5); F = X(28, 184, 65, 197); pl(g, F, 4, 3, HOUT, [F.buffer(-2.4, join_style=2)]); pl(g, F.buffer(-2.2, join_style=2), 2.8, 1.4, WIT)
        # de posten met hun kap en hangknop
        t = x+s*72.6; pl(g, bak(t, 158, 220, 8), 11, 14); pl(g, bak(t, 160, 218, 3), 12, 2)
        for y0, y1, b in ((153.6, 157.8, 11), (149.6, 153.4, 14.6)): pl(g, bak(t, y0, y1, b), 11+b/4, 14+b/2)
        pl(g, Polygon([(t-6.6, 149.4), (t+6.6, 149.4), (t, 146)]), 13, 14); hals(g, t, 5, [(4.4, 220), (5, 222.6), (3, 224.6), (4.6, 228), (3.4, 232), (.2, 233.6)], HOUT, 2)
        # de krullen op het bord en de schoor onder het schild
        kr = [LineString(vloei([(x+s*a, y) for a, y in P], 6)).buffer(b) for P, b in (([(27, 169.6), (34, 168), (40, 161), (48, 159), (56, 163), (62, 169)], 1.5), ([(26, 158), (31, 154), (31, 147), (36, 143)], 1.8), ([(40, 169), (46, 164), (54, 167)], 1.4))]+[spiraal(x+s*63, 165, 5, s, 200 if s > 0 else -20, 1.2, 2.2), spiraal(x+s*27.6, 145.4, 6, -s, 90, 1.2, 2.4), spiraal(x+s*30, 165, 4.4, -s, 90, 1, 2), box(x+min(s*24, s*68), 168.6, x+max(s*24, s*68), 171.4)]
        pl(g, unary_union(kr).buffer(.2), 4.4, 3.4); S_ = Polygon([(x+s*a, y) for a, y in ((12, 244), (16, 240), (18, 236), (46, 221), (52, 223), (56, 219), (63, 218), (68, 218), (68, 211.6), (44, 211.6), (22, 225), (15, 224), (12, 220))]).buffer(0); pl(g, S_, 5, 5, HOUT, [Polygon([(x+s*a, y) for a, y in ((24, 221.6), (30, 214), (39, 214))]), Point(x+s*17.6, 232).buffer(2.4, 1), box(x+min(s*50, s*63), 213.6, x+max(s*50, s*63), 216)])
    # het fries rechts: stijltjes met om en om een ster en een vierpas, en de kam erboven
    pl(g, (258, 181, 365.4, 199.6), -1, 4); [pl(g, bak(v, 181, 199.6, 4.6), 3.4, 5) for v in (283, 309.4, 335.6, 362.6)]
    for i, v in enumerate((271, 297, 323, 349)): f = vierpas(v, 191.4, 10) if i % 2 else unary_union([Point(v, 191.4).buffer(7.4, 1), box(v-4.6, 186.8, v+4.6, 196), Point(v, 191.4).buffer(9, 1).intersection(box(v-9, 189.6, v+9, 193.2).union(box(v-1.8, 182, v+1.8, 201)))]); pl(g, f, 1.4, 3); pl(g, f.buffer(-1.6), 2.4, 1.4); g.knop(v, 191.4, 3, [(0, 0), (0, 1), (1, 1.8), (2, 2)], 2.4, HOUT)
    K = [box(258, 168.4, 365, 171.4)]
    for v in (285, 335): K += [Polygon([(v-1.4, 151), (v+1.4, 151), (v+3, 154.6), (v+6.6, 154), (v+3.6, 158), (v+3.6, 163), (v+1.6, 164.6), (v+16, 169), (v-16, 169), (v-1.6, 164.6), (v-3.6, 163), (v-3.6, 158), (v-6.6, 154), (v-3, 154.6)])]
    for v in (260, 310, 360): K += [LineString(vloei([(v+j*a, y) for a, y in ((9, 169), (4, 168), (2.6, 163), (5, 160), (3, 157.6))], 5)).buffer(1.2) for j in (-1, 1)]+[Point(v, 166).buffer(2.4, 6)]
    pl(g, unary_union(K).intersection(box(257.6, 140, 365, 172)), 4, 3, HOUT, [Point(v, 158).buffer(1.6, 1) for v in (285, 335)])


def fig_b(g):
    M = lambda x, P: Polygon([(x+a, y) for a, y in P]+[(x-a, y) for a, y in P[::-1]]).buffer(0)
    # links: het midden van een vak, met een makelaar boven en onder de balk
    pl(g, (1260, 155, 1392, 166), 4, 8); [pl(g, (1260, y0, 1392, y1), 5, 10) for y0, y1 in ((154, 156.6), (163.8, 166.6))]; x = 1330.5
    pl(g, bak(x, 127, 154, 9.4), 5, 10); pl(g, bak(x, 130, 152, 3.4), 6, 2); pl(g, bak(x, 166.6, 192, 9.4), 5, 10); pl(g, bak(x, 168, 190, 3.4), 6, 2)
    hals(g, x, 0, [(5, 127), (5, 124), (6.6, 122.6), (8, 120), (6.6, 117.4), (5, 116), (5, 112), (3.8, 111), (5.4, 108.6), (3.6, 106), (4, 102.6), (2.6, 99), (.3, 98)], HOUT, 1); hals(g, x, 0, [(5.6, 192), (5.6, 195), (4.6, 196), (5, 201), (3.6, 202.6), (5.4, 206), (2.6, 211), (.3, 214)], HOUT, 1)
    pl(g, M(x, [(4.8, 130), (8, 132), (9.4, 136), (12, 136), (11, 141), (8, 144), (9, 149.6), (13, 151.6), (17, 150), (19, 146), (25, 146), (26, 150), (29.6, 154)]), 2, 4, HOUT, [bak(x, 126, 155, 9.2)]); [pl(g, Point(x+s*13, 151).buffer(1.2, 5), 2.6, 2) for s in (-1, 1)]
    pl(g, M(x, [(4.8, 190), (9, 187), (14, 183), (24, 175), (30, 171.6), (35, 172), (35, 166.6), (4.8, 166.6)]), 2, 4, HOUT, [Polygon([(x+s*a, y) for a, y in ((8, 178), (12, 178), (24, 168.6), (12, 168.6))]) for s in (-1, 1)]+[bak(x, 160, 193, 9.2)])
    for s in (-1, 1): t = x+s*39; pl(g, bak(t, 166.6, 176, 7.6), 4, 8, HOUT, [Point(t, 171).buffer(1.6, 1)]); hals(g, t, 0, [(3.8, 176), (2.6, 177.4), (4.2, 179), (.3, 183)], HOUT, 1); pl(g, bak(t, 151, 154, 8), 4, 8); hals(g, t, 0, [(4, 151), (3, 149.6), (.3, 146.6)], HOUT, 1)
    # rechts: de stijl met schoren, kruishouten en een pinakel
    x = 1512.5; pl(g, (1398, 155, 1550, 166), 4, 8); [pl(g, (1398, y0, 1550, y1), 5, 10) for y0, y1 in ((154, 156.4), (163.8, 166.4))]
    pl(g, box(x-7, 153, x+7, 168), 8, 16); [pl(g, lat((x-6.4, 154 if j > 0 else 166), (x+6.4, 166 if j > 0 else 154), 1.2), 8.6, 1) for j in (-1, 1)]
    for a in (x-5, x+5): pl(g, bak(a, 168, 245, 4), 7, 14)
    pl(g, bak(x, 168, 245, 6.2), 4, 8); [pl(g, bak(x, y0, y1, 6), 7.4, 14) for y0, y1 in ((168, 180), (216, 222), (236, 245))]; pl(g, Polygon([(x-3, 222), (x+3, 222), (x+3, 228), (x, 224.6), (x-3, 228)]), 7, 4)
    pl(g, bak(x, 137, 153, 13.6), 7, 14); [pl(g, bak(x, y, y+2, 15), 8, 16) for y in (137, 142, 147)]; pl(g, M(x, [(6.8, 140), (10, 141), (9, 146), (11, 149), (14, 151), (18, 148), (20, 152), (26, 154), (6.8, 154)]), 2, 4, HOUT, [bak(x, 130, 155, 13.4)])
    pl(g, bak(x, 122, 137, 13), 6.5, 13); pl(g, bak(x, 119, 122.6, 17), 8.5, 17); pl(g, bak(x, 113, 118.8, 23), 11.5, 23); pl(g, bak(x, 101, 112.8, 13), 6.5, 13); hals(g, x, 0, [(6.6, 101), (5.4, 99), (5, 96), (7, 93), (7, 88.6), (4.6, 87), (5, 83), (2.6, 79), (.3, 77.6)], HOUT, 1)
    # de schoren: links heel, rechts afgebroken bij de rand van de tekening
    SCH = [(7, 243), (8.4, 234), (12, 224), (18, 216), (21, 212.6), (27, 212.6), (30, 205), (42, 192), (58, 178), (66, 173.6), (74, 173), (74, 166.4), (33, 166.4), (36, 170), (46, 172), (42, 182), (22, 201), (16, 203), (12, 199), (9, 196), (10, 190), (7, 190)]
    for s in (-1, 1): v = Polygon([(x+s*a, y) for a, y in SCH]).buffer(0).intersection(box(1420, 0, 1550, 999)); pl(g, v, 3, 6); pl(g, Polygon([(x+s*7, 176), (x+s*11, 178), (x+s*9, 173), (x+s*14, 172), (x+s*16, 168), (x+s*22, 166.4), (x+s*7, 166.4)]), 3, 6)
    t = x-78.6; pl(g, bak(t, 166.4, 178, 9), 5, 10, HOUT, [Point(t, 172).buffer(2.4, 1)]); hals(g, t, 0, [(4.6, 178), (4, 180), (5.8, 182), (5.8, 185), (.3, 190.6)], HOUT, 1)
    pl(g, box(x-7, 245, x+7, 259), 8, 16); [pl(g, lat((x-6.4, 246 if j > 0 else 258), (x+6.4, 258 if j > 0 else 246), 1.2), 8.6, 1) for j in (-1, 1)]
    for s in (-1, 1): [pl(g, box(min(x+s*a, x+s*e), 252-k, max(x+s*a, x+s*e), 252+k), k, 2*k) for a, e, k in ((7, 11, 6.6), (11, 16, 4.6), (16, 20.4, 6.6))]; pl(g, Polygon([(x+s*20.4, 246), (x+s*27, 252), (x+s*20.4, 258)]), 5, 10)
    for y0, y1, b in ((259, 265, 14), (265.2, 268, 26), (268.2, 272, 27), (272.2, 275, 21), (275.2, 284, 15), (284.2, 286.6, 18), (286.8, 291, 14), (291.2, 294.6, 16.6)): pl(g, bak(x, y0, y1, b), b/2, b)
    pl(g, bak(x, 294.6, 330, 13), 6.5, 13); [pl(g, bak(x+s*8.6, 275, 283, 4), 3, 6) for s in (-1, 1)]


@blad(B_242, 'Chalet forestier', (-26, 14), H_242)
def _(b, H):
    g = Gevel(b, H, B_242)
    for f in (fig_a, fig_b, fig_1a, fig_1b, fig_2, fig_3, fig_4): f(g)
