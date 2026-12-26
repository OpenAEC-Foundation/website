"""Gugel, plaat IV.45: feestzaal voor het zangersfeest te Dresden. De plattegrond en vijf vakken van de zijgevel met de middenpartij.

Het gebouw staat in onderdelen in deze module; plaat IV.46 (i_184) maakt er de doorsnede en de voorgevel van. Alles is getekend in eenheden van
1/K_183 plaateenheid: x langs de lange gevel, y zoals op plaat 45 (680 is de grond, 352 de nok) en V de afstand tot het hart van de zaal."""
from i_59_verschillende_vloeren import *
from i_45_erkers import op_vlak as wandvlak
from i_47_torendaken import romp, stok
from i_161_tuinhuis import bk, paal
from i_169_kegelbaan import knip_x, leg_x, eigen, langs_x
from loof import steel

B_183, K_183 = '217L', 1566/1107
DOEK_ = RO                                                              # de draperieën en wimpels
V0 = 390.                                                               # V van het vlak van de gaanderij, daar ligt uit = 0
STEEK = 43.3                                                            # afstand van de stijlen; elke derde is een mast
MAST = [364+3*STEEK*i for i in range(6)]
XC = 819.5                                                              # hart van de middenpartij
dak_y = lambda V: 352+.2085*V                                           # bovenkant van het dak


# ---- Klein gereedschap ----
def vlak_(g, V, doe):
    """Teken `doe(h)` op een staand vlak langs de gevel dat op V staat."""
    g.b.d.append({'g': eigen(g, doe), 'm': [1, 0, 0, 0, 0, 1, 0, round(V0-V, 2), 0, 0, 1, 0]})


def dwars_(g, x, doe):
    """Teken `doe(h)` op een vlak haaks op de gevel; de maat van links naar rechts is V."""
    wandvlak(g, (x, -V0), (x, 0), lambda h, l: doe(h))


def L_(g, P, x0, x1, mat=HOUT): langs_x(g, P, x0, x1, mat, V0)
def R_(g, Va, y0, Vb, y1, x0, x1, mat=HOUT): langs_x(g, box(min(Va, Vb), min(y0, y1), max(Va, Vb), max(y0, y1)), x0, x1, mat, V0)


def kruis_(h, v, b, u, d, mat=HOUT):
    """Een andreaskruis in het vak v, halfhouts over elkaar."""
    x0, y0, x1, y1 = v; q = box(*v); e = 3/math.dist((x0, y0), (x1, y1)); X, Y = (x1-x0)*e, (y1-y0)*e
    bk(h, LineString([(x0-X, y0-Y), (x1+X, y1+Y)]).buffer(b/2, cap_style=2).intersection(q), u, u-d*.55, mat); bk(h, LineString([(x0-X, y1+Y), (x1+X, y0-Y)]).buffer(b/2, cap_style=2).intersection(q), u-d*.45, u-d, mat)


def kruisband(h, x0, x1, y0, y1, n, b, u, d, stijl=0.):
    """Een rij kruisen, met `stijl` staan er stijltjes tussen."""
    s = (x1-x0)/n; w = stijl/2
    for i in range(n): kruis_(h, (x0+i*s+w*(i > 0), y0, x0+(i+1)*s-w*(i < n-1), y1), b, u, d)
    for i in range(1, n if stijl else 1): bk(h, (x0+i*s-w, y0, x0+i*s+w, y1), u+.3, u-d-.3)


def klossen(h, x0, x1, y0, y1, steek, b, u0, u1, mat=HOUT):
    n = max(1, round((x1-x0)/steek)); s = (x1-x0)/n
    for i in range(n): c = x0+(i+.5)*s; bk(h, (c-b/2, y0, c+b/2, y1), u0, u1, mat)


def rooster(h, v, u, s=3.4, b=.8, rand=1.6):
    """Een vak met gekruiste latten in een lijst, op een donkere grond."""
    x0, y0, x1, y1 = v; q = box(*v).buffer(-rand+.2, join_style=2); L = y1-y0; bk(h, v, u+.6, u-2.4, HOUT, [box(*v).buffer(-rand, join_style=2)]); bk(h, q, u-1.9, u-2.3, NOTEN)
    for k, a in ((1, 0), (-1, .7)):
        for i in range(int((x0-L)/s)-1, int((x1+L)/s)+2):
            for d in delen(LineString([(i*s, y0), (i*s+k*L, y1)]).buffer(b/2, cap_style=2).intersection(q)): d.area > .3 and bk(h, d, u-a, u-a-.8, HOUT)


def paneel_(h, v, u, rand=1.4, mat=WIT):
    """Een vlak paneel in een houten lijst."""
    bk(h, v, u+.6, u-1.6, HOUT, [box(*v).buffer(-rand, join_style=2)]); bk(h, box(*v).buffer(-rand+.2, join_style=2), u-.4, u-1.5, mat)


def golf(P, n=4):
    """Een vloeiende lijn door de punten."""
    P = [P[0], *P, P[-1]]; r = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]): r += [tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(3*b[k]-a[k]-3*c[k]+d[k])*t**3) for k in (0, 1)) for t in (i/n for i in range(n))]
    return r+[P[-1]]


def gordijn(h, x0, x1, y0, y1, u, n=4, mat=DOEK_):
    """Een gordijn dat naar beide kanten is opgenomen, met een geschulpte val erboven."""
    w = (x1-x0)/2; t = y1-y0; r = w/n
    for s, c in ((1, x0), (-1, x1)):
        for i in range(n):
            a = (i+.5)/n; k = c+s*(.9+a*w*.24); steel(h, golf([(c+s*w*a, y0), (c+s*w*a*.86, y0+.26*t), (k, y0+.62*t)]), r*.62, .9, u, 1, mat); steel(h, [(k, y0+.6*t), (c+s*(1+a*w*.36), y1)], .8, r*.4, u, 1, mat)
        bk(h, (min(c, c+s*w*.3), y0+.6*t, max(c, c+s*w*.3), y0+.6*t+1.4), u+1.7, u-1.5, GE)
    m = max(2, round(w/3)); bk(h, unary_union([box(x0, y0, x1, y0+t*.1)]+[Point(x0+(i+.5)*2*w/m, y0+t*.1).buffer(w/m*.94, quad_segs=4) for i in range(m)]), u+2.4, u+1.8, mat)


def wimpel(h, P, b0, b1, u, mat=DOEK_):
    """Een wapperend lint langs een lijn, van breedte b0 naar b1."""
    q = golf(P, 6); n = len(q); O = []
    for i, (x, y) in enumerate(q): (a, b), (c, d) = q[max(0, i-1)], q[min(n-1, i+1)]; l = math.dist((a, b), (c, d)) or 1; w = (b0+(b1-b0)*i/(n-1))/2; O.append(((x-(d-b)/l*w, y+(c-a)/l*w), (x+(d-b)/l*w, y-(c-a)/l*w)))
    bk(h, unary_union([Polygon([*O[i], *O[i+1][::-1]]).buffer(.05) for i in range(n-1)]), u, u-.8, mat)


WIMPELS = (((((0, 0), (-9, 20), (-12, 40), (-4, 55), (9, 66), (17, 80)), 9, 7), (((14, 74), (20, 92), (22, 104), (33, 112)), 4, 1.4), (((15, 74), (29, 88), (33, 100), (42, 107)), 4, 1.4)),
           ((((0, 0), (-13, 18), (-9, 34), (-3, 52), (-15, 68), (-24, 82)), 9, 6), (((-21, 76), (-30, 92), (-37, 104)), 4, 1.4), (((-20, 76), (-20, 96), (-27, 110), (-28, 122)), 4, 1.4)))


def vaan(g, x, V, y, soort, s=1, k=1., draai=0):
    """Een wimpel met twee slippen aan een spits, een eindje om de spits gedraaid."""
    d = eigen(g, lambda h: [wimpel(h, [(s*k*a, y+k*c) for a, c in P], b0*k, b1*k, 1-i*.9) for i, (P, b0, b1) in enumerate(WIMPELS[soort])]); leg_x(g, d, draai, (0, 0), (x, V-V0))


def spits(g, x, y0, top, r, uit, K=()):
    """Een ronde spits van y0 tot top, met kragen op de hoogten K."""
    h = y0-top; q = [(0, r*.5), (1.4, r*.5), (1.8, 0)]
    for k in sorted(K, reverse=True): t = y0-k; v = -r*.8*t/h; q += [(t-2.2, v), (t-1.6, v+1.4), (t-.6, v+1.4), (t-.2, v+2.6), (t+.8, v+2.6), (t+1.2, v)]
    g.draai(x, y0, r, [*q, (h-.4, -r*.86), (h, -r)], uit, mat=HOUT)


def kap_(g, c, u, r0, y0, r1, y1, mat=LEI): romp(g, c, 4, [(r1, y1), (r0, y0)], mat, 0, u)


def hoorns(g, u, r, y, h, dik=1.1):
    """Vier opgekrulde hoekstukken op een vierkant dak om de as (0, u)."""
    for a in (45, 135, 225, 315):
        s = r*math.sqrt(2); d = eigen(g, lambda q: steel(q, golf([(-4, y+1.4), (-.6, y), (.8, y-h*.4), (-.4, y-h*.7), (.4, y-h)]), dik, .3, 0, 1, HOUT)); leg_x(g, d, a, (0, 0), (s*math.cos(math.radians(a)), u+s*math.sin(math.radians(a))))


def rondom_(g, D, u, hoeken=(0, 90, 180, 270)):
    """Zet een getekende gevel op de zijden van een vierkante toren om de as (0, u); de gevel is getekend met zijn voorvlak op uit = 0."""
    for a in hoeken: leg_x(g, D, a, (0, u), (0, u))


def ring_(x, y, R, r, s=6): return Point(x, y).buffer(R, quad_segs=s).difference(Point(x, y).buffer(r, quad_segs=s))


# ---- De kleine torens naast de portalen ----
def torengevel(h):
    """Een kant van de kleine toren, van -30 tot 30, met het voorvlak van de stijlen op 0."""
    for s in (-1, 1): bk(h, (s*13.4-1.7, 583.4, s*13.4+1.7, 640), -1, -6); bk(h, (s*24-.7, 526, s*24+.7, 568), -1, -6)
    klossen(h, -30, 30, 512.4, 519.6, 6.6, 3, 2.6, -1.6); klossen(h, -30, 30, 571.2, 574, 4.6, 2, 1.4, -1.6)
    # de begane grond: een gordijn tussen twee witte panelen, daarboven een kruis en twee schildjes
    for s in (-1, 1): a, e = sorted((s*24.8, s*15.3)); paneel_(h, (a, 602, e, 639.6), -2); paneel_(h, (a, 584, e, 599), -2); bk(h, Polygon([(s*20+3.4*math.sin(t), 591.4-5*math.cos(t)*(1-.18*math.sin(t)**2)) for t in (math.pi*k/9 for k in range(18))]), -.8, -2.6)
    bk(h, (-24.8, 599, 24.8, 602), -1.2, -6); kruis_(h, (-11.5, 584, 11.5, 599), 1.8, -2, 2); bk(h, (-11.6, 584, 11.6, 599), -4.4, -6, WIT); bk(h, (-11.6, 602, 11.6, 640), -8.2, -8.8, NOTEN); gordijn(h, -11.4, 11.4, 602.4, 639.6, -5)
    # de verdieping: een krans in een vierkant tussen latwerk
    for s in (-1, 1): a, e = sorted((s*23.2, s*13.8)); rooster(h, (a, 535, e, 561), -2); paneel_(h, (a, 562, e, 567.6), -2)
    rooster(h, (-23.2, 526.4, 23.2, 534), -2); paneel_(h, (-13.4, 534.6, 13.4, 561.6), -2); bk(h, (-13.4, 562, 13.4, 567.6), -2, -4, WIT); bk(h, ring_(0, 548, 12.2, 9.6), .8, -2.8); bk(h, ring_(0, 548, 13, 12.4), 1.4, -2.8); bk(h, ring_(0, 548, 9.4, 8.8), 0, -2.8)
    for i in range(20): t = math.pi*i/10; steel(h, [(9.9*math.sin(t), 548-9.9*math.cos(t)), (11.8*math.sin(t+.22), 548-11.8*math.cos(t+.22))], .9, .3, .8, 1, GR)
    h.knop(0, 548, 5, [(0, 0), (.6, 1), (2, 1.2), (3, 2.2)], -2.4, GE)
    # het attiek
    paneel_(h, (-24, 492.6, 24, 502), -1.4); paneel_(h, (-10, 474, 10, 483.6), -1.4)
    for s in (-1, 1): bk(h, (s*11.6-1, 472.4, s*11.6+1, 484), -.8, -5); bk(h, (min(s*12.8, s*24.8), 472.4, max(s*12.8, s*24.8), 484), -3.4, -5, WIT); paal(h, (s*24.4, 482.8), (s*13.4, 473.4), 2, -1.2, -3.2)
    # de open verdieping met de balustrade
    for a, e in ((-25, -14.2), (-10.6, 10.6), (14.2, 25)): kruisband(h, a, e, 463, 469, 1 if e-a < 12 else 2, 1.2, -1.4, 1.6); m = (a+e)/2; paal(h, (a+.4, 419.4), (m+.3, 406.4), 1.7, -1.2, -2.6); paal(h, (e-.4, 419.4), (m-.3, 406.4), 1.7, -2.8, -4.2)
    bk(h, (-25, 460, 25, 462.4), -.6, -4); bk(h, (-25, 469, 25, 470.4), -.6, -4); klossen(h, -29, 29, 393, 399, 5.8, 2.6, 2.4, -2)


@lru_cache(maxsize=2)
def torentje(H):
    """De kleine toren: 60 in het vierkant, het voorvlak op uit = 0 en het hart op x = 0."""
    g = Gevel(Bouw(), H); g.b.X = 9e3; c = -30.; d = lambda r, y0, y1, mat=HOUT: bk(g, (-r, y0, r, y1), c+r, c-r, mat)
    for r, y0, y1, m in ((31.4, 654, 680, N), (30.6, 642.6, 653.7, N), (32, 640, 642.4, HOUT), (31.6, 580.8, 583.2, HOUT), (30.4, 574.2, 580.6, HOUT), (28.2, 571, 574, HOUT), (32, 568.2, 570.8, HOUT), (30.6, 523, 526, HOUT), (31.8, 520, 522.8, HOUT), (28.2, 511.4, 519.8, WIT), (34, 508.2, 511.2, HOUT), (30, 502.8, 508, HOUT), (28.4, 492, 502.6, HOUT), (31, 488.4, 491.8, HOUT), (29.6, 484.2, 488.2, HOUT), (31, 470.6, 472.2, HOUT), (29.4, 399.2, 406, HOUT), (27.8, 392.8, 399, WIT), (33.6, 390, 392.6, HOUT), (13.4, 379.6, 383.4, HOUT), (12.4, 346.2, 349, HOUT), (16, 343.2, 346, HOUT)): d(r, y0, y1, m)
    d(21, 602.3, 639.8, NOTEN) ; d(23.4, 583.4, 599, WIT); d(24, 526.2, 568, WIT); d(24, 472.4, 484, WIT)
    for a in (-1, 1):
        for e in (-1, 1):
            X, U = a*27.4, c+e*27.4
            for y0, y1 in ((583.4, 640), (526.2, 568), (472.4, 484)): bk(g, (X-2.5, y0, X+2.5, y1), U+2.5, U-2.5)
            bk(g, (X-2, 422.4, X+2, 456), U+2, U-2); bk(g, (X-2, 406.2, X+2, 419.8), U+2, U-2); bk(g, (X-2.9, 420, X+2.9, 422.2), U+2.9, U-2.9); bk(g, (X-2.6, 456.2, X+2.6, 470.4), U+2.6, U-2.6)
            X, U = a*10.4, c+e*10.4; bk(g, (X-1.3, 349.2, X+1.3, 379.4), U+1.3, U-1.3); bk(g, (X-2, 356, X+2, 358), U+2, U-2)
        for e in (0, 1):
            for X, U in ((a*12.4, c+27.4*(2*e-1)), (27.4*(2*e-1), c+a*12.4)): bk(g, (X-1.6, 406.2, X+1.6, 470.4), U+1.6, U-1.6); bk(g, (X-2.4, 420, X+2.4, 422.2), U+2.4, U-2.4)
    rondom_(g, eigen(g, torengevel), c)
    def licht(h):
        for y0, y1 in ((375, 376.6), (378, 379.4)): bk(h, (-9, y0, 9, y1), -20.6, -21.6)
        bk(h, (-.7, 349.2, .7, 379.4), -20.2, -21.8)
        for s in (-1, 1): bk(h, [(s*x, y) for x, y in pad('9,349.4 .9,349.4 .9,350.6 B5,350.6,8,352.6,9,357.4')], -20.6, -21.6)
    rondom_(g, eigen(g, licht), c); kap_(g, 0, c, 33, 389.8, 13.6, 383.6); kap_(g, 0, c, 15.6, 343, 2.4, 338); hoorns(g, c, 32.4, 390, 11.4); hoorns(g, c, 15.4, 343.4, 5, .8); hoorns(g, c, 15.6, 386, 10, .9); spits(g, 0, 338.4, 220, 2, c, (318, 246)); return g.b.d


# ---- De portalen met rondbogen ----
def boogveld(h, cx, r=27., R=37., ys=567.6):
    """Een rondboog met een krans van spitse vakjes, met een krul in de zwikken."""
    k = lambda a, e: ring_(cx, ys, a, e, 14).intersection(box(cx-R-3, 500, cx+R+3, ys)); bk(h, k(R, r), 1.4, -5); bk(h, k(R+1.4, R-.4), 3, -5); bk(h, k(r+1, r-.8), 2.6, -5); n = 17
    P = lambda q, t: (cx-q*math.cos(t), ys-q*math.sin(t))
    for i in range(n): a = math.pi*(i+.5)/n; w = math.pi/n*.43; bk(h, [P(R-1.6, a-w), P(R-1.6, a+w), P(r+1.8, a)], 2.2, 1, WIT)
    for s in (-1, 1):
        q = box(min(cx, cx+s*(R+.8)), 528, max(cx, cx+s*(R+.8)), ys-13).difference(Point(cx, ys).buffer(R+2.4, quad_segs=14)); bk(h, q, .6, -4, HOUT, [q.buffer(-1.1, join_style=2)]); bk(h, q.buffer(-.9, join_style=2), -.8, -4, WIT); h.krul(cx+s*(R-6.4), 533.8, 3.6, -.6, 1.2, s, 90, HOUT, 1.4)


def nis_(h, cx, b=9., y0=587., y1=636.):
    """Een blind venster met een waaier in de ronde kop, op een vensterbank met klossen."""
    q = unary_union([box(cx-b, y0+b, cx+b, y1-6), Point(cx, y0+b).buffer(b, quad_segs=8)]); i = q.buffer(-2); bk(h, q, 1.6, -3, HOUT, [i]); bk(h, i.buffer(.2), -.6, -2.8, WIT); bk(h, (cx-b-2, y0+b+1, cx+b+2, y0+b+3), 2.4, -.8)
    for k in range(7): t = math.pi*(k+.5)/7; steel(h, [(cx-1.4*math.cos(t), y0+b-1.4*math.sin(t)), (cx-6.4*math.cos(t), y0+b-6.4*math.sin(t))], .4, .9, -.4)
    bk(h, (cx-b-2, y1-6, cx+b+2, y1-3.4), 3.4, -2); klossen(h, cx-b, cx+b, y1-3.2, y1, 5, 2.4, 2.4, -2)
    for s in (-1, 1): bk(h, (cx+s*(b+.4)-1, y0+b+3.2, cx+s*(b+.4)+1, y1-6.2), 1, -3)


def penant(h, x0, x1, nis=1):
    """De pijler tussen twee bogen: latwerk boven, daaronder een paar stijlen met een venster ertussen."""
    rooster(h, (x0+.4, 528, x1-.4, 566.8), 0, 3.6, .9)
    for a, e in ((x0-7, x0-2.4), (x1+2.4, x1+7), (x0, x0+4), (x1-4, x1)): bk(h, (a, 583.6, e, 640), 1, -5); bk(h, (a-.7, 629, e+.7, 631), 1.8, -4.6); bk(h, (a-.7, 587, e+.7, 589), 1.8, -4.6)
    bk(h, (x0+4, 583.6, x1-4, 640), -2, -5, WIT); nis and nis_(h, (x0+x1)/2)
    for y0, y1, u in ((568, 570.8, 4), (574.4, 580.4, 1), (580.6, 583.4, 3)): bk(h, (x0-10-u*.4, y0, x1+10+u*.4, y1), u, -5)
    bk(h, (x0-10, 570.8, x1+10, 574.4), 0, -5, WIT); klossen(h, x0-10, x1+10, 571, 574.2, 4.4, 2, 2, -.4); bk(h, (x0-9.6, 640.2, x1+9.6, 642.6), 2.6, -5); bk(h, (x0-8.6, 642.8, x1+8.6, 666.4), 1.6, -5, N)


def kroonlijst(h, x0, x1, u=0., diep=8.):
    """De doorgaande kroonlijst met klossen onder het attiek."""
    for y0, y1, v in ((508.2, 511.2, 4), (520, 522.8, 1.8), (523, 526.4, .6)): bk(h, (x0, y0, x1, y1), u+v, u-diep)
    bk(h, (x0, 511.4, x1, 519.8), u-1.8, u-diep, WIT); klossen(h, x0, x1, 512.4, 519.6, 6.6, 3, u+2.6, u-2.2)


def portaalwand(h, C, P, x0, x1, r=27., R=37.):
    """De voorwand van een portaal: bogen op de harten C, penanten P = (x0, x1), met portières in de openingen."""
    for c in C:
        boogveld(h, c, r, R); gordijn(h, c-r+.4, c+r-.4, 545, 666, -11, 6); bk(h, (c-r-4, 526.6, c+r+4, 545), -8.6, -9.4, HOUT, [Point(c, 567.6).buffer(r-.4, quad_segs=12)])
    for p in P: penant(h, *p[:2], p[2])
    kroonlijst(h, x0, x1)


# ---- Doorgaande delen van de lange gevel ----
def doekvlak(h, q, u, s=8.8, om=(0., 468.)):
    """Een doorschijnend beschilderd doek in de vorm q: ruiten in blauw en rood binnen een gele rand."""
    bk(h, q, u, u-1, WI); r = q.buffer(-2.6, join_style=2); bk(h, q.buffer(-.2, join_style=2), u+.3, u-.2, GE, [r]); q = r.buffer(-.8, join_style=2)
    if q.is_empty: return
    x0, y0, x1, y1 = q.bounds; L = y1-y0; n = int((x1-x0+L)/s)+4; W = [LineString([(om[0]+k*s+d*(y0-om[1]), y0), (om[0]+k*s+d*(y1-om[1]), y1)]).buffer(.45, cap_style=2) for d in (-1, 1) for k in range(int((x0-om[0]-L)/s)-6, int((x0-om[0]-L)/s)+2*n+8)]; bk(h, unary_union(W).intersection(q), u+.3, u-.2, BL)
    for a in range(int((x0-om[0])/s)-1, int((x1-om[0])/s)+2):
        for b in range(int((y0-om[1])/s)-1, int((y1-om[1])/s)+2): x, y = om[0]+a*s, om[1]+b*s; d = Polygon([(x-1.9, y), (x, y-1.9), (x+1.9, y), (x, y+1.9)]); q.contains(d) and bk(h, d, u+.6, u-.2, RO)


def doekraam(h):
    """Een venster van 34 bij 64 met een beschilderd doek in een houten raam."""
    v = box(-17, 436, 17, 500); i = v.buffer(-2, join_style=2); bk(h, v, 0, -4, HOUT, [i]); doekvlak(h, i.buffer(.2, join_style=2), -1.8)


def bovenwand(g, x0, x1):
    """De wand boven de gaanderijen met de vensters, en de open dakrand van kruisen op de stijlen."""
    D = eigen(g, doekraam); S = [364+STEEK*i for i in range(17)]
    def wand(h):
        for a in S: leg_x(h, D, 0, (0, 0), (a+STEEK/2, 0))
        G = [box(a+STEEK/2-17, 436, a+STEEK/2+17, 500) for a in S]; bk(h, (x0, 417, x1, 500.6), -1, -4, WIT, G)
        for a in S:
            for s in (-1, 1): bk(h, (a+s*2.7-1, 434.6, a+s*2.7+1, 500.6), 1.4, -4)
        bk(h, (x0, 431, x1, 434.4), 1.6, -4.4)
    vlak_(g, 302, wand)
    def rand(h):
        bk(h, (x0, 409, x1, 411.6), 2.2, -3); bk(h, (x0, 411.8, x1, 416.4), .8, -2); bk(h, (x0, 430.8, x1, 433.6), 1.4, -2)
        for a in S:
            [bk(h, (a+s*2.4-.9, 416.6, a+s*2.4+.9, 430.6), .8, -2) for s in (-1, 1)]; kruis_(h, (a+3.4, 416.6, a+STEEK-3.4, 430.6), 1.8, .4, 2); [bk(h, (a+STEEK*k+s*1.6-.8, 412.6, a+STEEK*k+s*1.6+.8, 415.6), 1.6, .6) for k in (.33, .67) for s in (-1, 1)]
            if a not in MAST: h.draai(a, 409, 1.4, [(0, .2), (1, .2), (1.4, -.4), (3, 1.8), (5, 1.6), (7, -.2), (8.4, -1.2)], .4, mat=HOUT)
    vlak_(g, 310, rand); R_(g, 300, 427, 309, 430.4, x0, x1)


def dak_(g, x0, x1):
    """De halve kap met zijn afdekking van asfaltpapier op planken, en het afdak boven de gaanderij."""
    y = dak_y; L_(g, [(312, y(312)), (0, y(0)), (0, y(0)+1.2), (312, y(312)+1.2)], x0, x1, LEI); L_(g, [(311, y(311)+1.4), (0, y(0)+1.4), (0, y(0)+3), (311, y(311)+3)], x0, x1)
    L_(g, [(301.4, 499.6), (387, 519), (387, 520.2), (301.4, 500.8)], x0, x1, LEI); L_(g, [(301.4, 501), (386, 520.2), (386, 521.8), (301.4, 502.6)], x0, x1)
    n = round((x1-x0)/21.65)
    for i in range(n):
        x = x0+10+i*21.65
        if x < x1-1: L_(g, [(312, y(312)-.9), (0, y(0)-.9), (0, y(0)+.1), (312, y(312)+.1)], x-.7, x+.7, LEI); L_(g, [(310, y(310)+3.2), (0, y(0)+3.2), (0, y(0)+5.6), (310, y(310)+5.6)], x-.9, x+.9); L_(g, [(301.4, 498.8), (386, 517.9), (386, 519), (301.4, 499.9)], x-.7, x+.7, LEI)


def gebint(g, x, anker=0):
    """Een mast met zijn bijmast, de stijlen, de dubbele balken, de schoren en het tralieligger-kapbeen, met de draagkabels."""
    def vier(V, y0, y1, d=3.1, b=2.6):
        for a in (-1, 1):
            for e in (-1, 1): u = V+e*d-V0; bk(g, (x+a*d-b/2, y0, x+a*d+b/2, y1), u+b/2, u-b/2)
        for y in range(int(y0)+14, int(y1)-8, 62): bk(g, (x-d+b/2-.2, y, x+d-b/2+.2, y+5), V-V0+d-b/2+.2, V-V0-d+b/2-.2)
    vier(297, 282, 654); vier(357, 415, 654); [bk(g, (x-r, y0, x+r, y1), 297-V0+r, 297-V0-r) for r, y0, y1 in ((6.6, 297.4, 300), (8.4, 295, 297.2), (6, 291.6, 294.8), (6.4, 281.2, 284), (8, 279, 281), (5, 275.6, 278.8))]
    spits(g, x, 275.8, 125, 2.6, 297-V0, (262, 168)); bk(g, (x-6.2, 402, x+6.2, 415), 357-V0+6.2, 357-V0-6.2); bk(g, (x-7, 400.6, x+7, 402), 357-V0+7, 357-V0-7); bk(g, (x-7, 415, x+7, 416.6), 357-V0+7, 357-V0-7); g.knop(x, 408.6, 4.4, [(0, 0), (1, .8), (2, .8), (3, 1.4)], 357-V0+6.2, GE); spits(g, x, 400.8, 327, 2, 357-V0, (391, 355))
    for y, V in ((476, 304), (364, 301.6)): bk(g, Polygon([(x-4.6, y-5), (x+4.6, y-5), (x+3.6, y+1), (x, y+5), (x-3.6, y+1)]), V-V0, V-V0-1.6, WIT)
    def snee(h):
        for V0_, y0, V1, y1 in ((226, 430, 365, 433.4), (288, 501.2, 366, 504.6), (272, 519.6, 389, 523.4), (234, 580, 391, 584), (250, 654.4, 391, 658.4)): bk(h, (V0_, y0, V1, y1), 6.2, 4.6); bk(h, (V0_, y0, V1, y1), -4.6, -6.2)
        for V, y0, y1 in ((252, 584, 654), (388, 504, 654)): bk(h, (V-2, y0, V+2, y1), 2, -2)
        k = lambda P, a, e: bk(h, LineString(P).buffer(1.3, cap_style=2), a, e); k([(242, 422), (297, 503), (389, 654)], 1.6, .1); k([(355, 432), (299, 501)], -.1, -1.6); k([(351, 503), (264, 654)], -.1, -1.6); k([(236, 582), (250, 600)], 1.6, .1)
        t = lambda V: dak_y(V)+7.4; o = lambda V: 371.8+.197*V; vol = Polygon([(0, t(0)), (309, t(309)), (299, o(299)), (0, o(0))])
        for d, (a, e) in ((1, (.9, .05)), (-1, (-.05, -.9))):
            for i in range(-6, 62):
                for q in delen(LineString([(i*5.4, 330), (i*5.4+d*110, 440)] if d > 0 else [(i*5.4, 330), (i*5.4-110, 440)]).buffer(.65, cap_style=2).intersection(vol)): q.area > 1 and bk(h, q, a, e)
        for f, b in ((t, 310), (o, 300)):
            for a, e in ((2.2, 1), (-1, -2.2)): bk(h, [(0, f(0)-1.4), (b, f(b)-1.4), (b, f(b)+1.4), (0, f(0)+1.4)], a, e)
        for V in (235, 176, 117, 58): [bk(h, (V+s*2.6-1, t(V)-1, V+s*2.6+1, o(V)+9), 3.6, 2.3) for s in (-1, 1)]
    dwars_(g, x, snee); P = lambda V, y, d=0: (x+d, V-V0, y); K = [(297, 301), (230, 332), (178, 355), (117, 371), (58, 383), (1, 387)]; C = [(243, 424), (176, 413), (113, 405), (55, 401), (1, 400)]
    for a, e in [*zip(K, K[1:]), *zip(C, C[1:]), ((297, 301), (356, 402)), ((297, 301), (246, 420)), *([((299, 301), (428, 432))] if anker else [])]: stok(g, P(*a, 3), P(*e, 3), .5, mat=STAAL)
    for V, a, e in ((230, 332, 401), (178, 355, 390), (176, 408, 413), (117, 371, 378), (113, 394, 405), (55, 383, 401)): stok(g, P(V, a, 3), P(V, e, 3), .4, mat=STAAL)


def langshout(g, x0, x1):
    """Wat er langs de zaal loopt: gordingen als tralieliggers, de vloeren van de gaanderijen met hun hekken, en de zaalvloer op ribben."""
    for V in (235, 176, 117, 58, 1.4):
        y = dak_y(V)+6.4
        def ligger(h):
            for a, e in ((y, y+2.4), (y+20, y+22.4)): bk(h, (x0, a, x1, e), 1.6, -1.6)
            kruisband(h, x0, x1, y+2.4, y+20, round((x1-x0)/14.4), 1.3, .7, 1.4)
        vlak_(g, V, ligger)
    L_(g, [(391, 566.6), (354, 566.6), (235, 577.4), (235, 579.6), (354, 568.8), (391, 568.8)], x0, x1); R_(g, 272, 517.2, 387, 519.2, x0, x1); R_(g, 250, 652, 387, 654, x0, x1); R_(g, 0, 665.4, 250, 667.2, x0, x1); R_(g, 247.6, 654.4, 250, 665.2, x0, x1)
    for i in range(17): R_(g, 7+i*14.6, 667.4, 9.4+i*14.6, 671.4, x0, x1)
    for V, a, e in ((274, 508, 517), (237, 566, 577)): vlak_(g, V, lambda h: [bk(h, (x0, a, x1, a+1.8), 1.4, -1.4), bk(h, (x0, e-1.4, x1, e+.1), 1, -1), kruisband(h, x0, x1, a+1.8, e-1.4, round((x1-x0)/10.8), 1, .6, 1.2, 1.4)])


def gaanderij(g, x0, x1, open_=()):
    """De buitenkant van de gaanderij: het hekje op het afdak, de open verdieping met gordijnen, de borstwering en de wand daaronder; `open_` = (van, tot) is een doorgang."""
    S = [364+STEEK*i/2 for i in range(33) if x0-3 < 364+STEEK*i/2 < x1+3]
    def doe(h):
        for y0, y1, u in ((509.6, 511.6, 1), (520.4, 522.6, 3.4), (522.8, 528.4, 1.4), (559.6, 562, 1), (570, 572, .8), (572.2, 575.6, 2), (583, 588, 1.4)): bk(h, (x0, y0, x1, y1), u, -4)
        kruisband(h, x0, x1, 511.6, 520.4, round((x1-x0)/10.8), 1.2, -.2, 1.6, 1.6); bk(h, (x0, 562, x1, 570), -2.4, -3.4, WIT); n = round((x1-x0)/10.8); s = (x1-x0)/n
        for i in range(n): c = x0+(i+.5)*s; bk(h, [(c-4.6, 566), (c, 562.6), (c+4.6, 566), (c, 569.4)], -.8, -2.6, HOUT, [[(c-2, 566), (c, 564.4), (c+2, 566), (c, 567.6)]])
        bk(h, (x0, 575.8, x1, 582.8), -1.4, -3, WIT)
        for i, a in enumerate(S):
            B = [(a+s*2.6-1, a+s*2.6+1) for s in (-1, 1)] if round((a-364)/STEEK*2) % 2 == 0 else [(a-1.3, a+1.3)]
            for p, q in B: bk(h, (p, 528.4, q, 559.6), .6, -3); any(o0 < a < o1 for o0, o1 in open_) or bk(h, (p, 588, q, 650), .4, -3)
            if a+20 < x1+3: gordijn(h, a+3.8, a+STEEK/2-3.8, 528.6, 559.4, -2, 3)
        w = [b for o in open_ for b in o]; R = [(a, e) for a, e in zip([x0, *w[1::2]], [*w[::2], x1]) if e-a > 1]
        for a, e in R: bk(h, (a, 588, e, 650), -1.4, -3, WIT); bk(h, (a, 650, e, 653), 2, -5); bk(h, (a, 653.2, e, 680), 1, -5, N)
    vlak_(g, V0, doe)


def zijtrap(g):
    """De buitentrap naar de gaanderij langs de gevel, met een bordes waaronder een buffet is."""
    A, B, C, D = (452., 650.), (515., 617.4), (561., 617.4), (619., 582.4)
    def hek(h):
        for (xa, ya), (xb, yb), n in ((A, B, 11), (B, C, 8), (C, D, 11)):
            f = lambda x: ya+(yb-ya)*(x-xa)/(xb-xa); bk(h, [(xa, ya-1), (xb, yb-1), (xb, yb+4), (xa, ya+4)], 1, -1.6); bk(h, [(xa, ya-13.4), (xb, yb-13.4), (xb, yb-11), (xa, ya-11)], 1.6, -2.2)
            for i in range(n): x = xa+(i+.5)*(xb-xa)/n; h.draai(x, f(x)-.8, .9, [(0, .4), (1, .4), (1.4, -.2), (3.4, .7), (6, -.1), (8.4, -.2), (9, .4), (10.4, .4)], -.3, mat=HOUT)
        for x, y in (A, B, C): bk(h, (x-1.6, y-15.4, x+1.6, min(y+6, 652)), 2, -2.6); h.draai(x, y-15.4, 1.4, [(0, 0), (.6, .4), (2, .6), (3.4, -.6), (4, -1.4)], -.3, mat=HOUT)
    vlak_(g, 413, hek); vlak_(g, 393, lambda h: [bk(h, [(a[0], a[1]-1), (e[0], e[1]-1), (e[0], e[1]+4), (a[0], a[1]+4)], 1, -1) for a, e in ((A, B), (B, C), (C, D))])
    for (xa, ya), (xb, yb), n in ((A, B, 13), (C, D, 14)):
        for i in range(n): x = xa+i*(xb-xa)/n; y = ya+(i+1)*(yb-ya)/n; R_(g, 394.2, y-.4, 411.2, y+.9, x-.8, x+(xb-xa)/n)
    R_(g, 394.2, 617, 411.2, 618.6, B[0], C[0])
    def buffet(h):
        for x in (516, 537.4, 559, 580.4, 601.8, 617.4): bk(h, (x-1.4, 621.6 if x < 562 else max(588, 623-(x-561)*.603), x+1.4, 650), 0, -3)
        for a in (517.4, 538.8, 560.4, 581.8, 603.2): e = min(a+18.6, 616); gordijn(h, a+.4, e-.4, 622.4, 640, -1.6, 3); bk(h, (a, 640.2, e, 642.4), .4, -3); bk(h, (a, 642.6, e, 650), -.8, -2.4, WIT)
        bk(h, [(562.4, 621.4), (616, 589), (616, 621.4)], -1, -2.4, WIT); bk(h, [(456, 650), (514.4, 621.6), (514.4, 650)], -1, -2.4, WIT); bk(h, (450, 650, 619, 653), 1.6, -3); bk(h, (450, 653.2, 619, 680), .6, -22, N)
    vlak_(g, 413, buffet)


def zijingang(g):
    """De dubbele ingang onder de gaanderij, met een ronde bovenlichtboog boven elke opening en een brede stoep."""
    def doe(h):
        for a in (364., 407.3):
            c = a+STEEK/2; r = 18.6; z = 582.; q = Point(c, z).buffer(r, quad_segs=10).intersection(box(c-r, z-r, c+r, z)); bk(h, (a+2.4, 562.4, a+STEEK-2.4, z), 2.6, -1, HOUT, [q.buffer(-1.4)]); bk(h, q.buffer(-1.2), 1, -1, WIT)
            bk(h, ring_(c, z-8.6, 8.4, 6.6), 2.2, .6); h.knop(c, z-8.6, 4.4, [(0, 0), (1, 1), (2.6, 1.2), (3.4, 2)], 1, GE)
            for t in range(9): w = math.pi*(t+.5)/9; bk(h, LineString([(c-11*math.cos(w), z-11*math.sin(w)), (c-17*math.cos(w), z-17*math.sin(w))]).buffer(.7, cap_style=2).intersection(q.buffer(-1.3)).difference(Point(c, z-8.6).buffer(8.6)), 2, .6)
            bk(h, (a+2.4, 582.2, a+STEEK-2.4, 587.8), 3.4, -3); gordijn(h, a+5.4, a+STEEK-5.4, 588.4, 652, -4, 5)
        for a in (364., 407.3, 450.6): bk(h, (a-2.8, 562.2, a+2.8, 653), 3.6, -4); bk(h, (a-3.8, 604, a+3.8, 607), 4.6, -4); bk(h, (a-3.8, 646, a+3.8, 653), 4.6, -4)
        bk(h, pad('453.6,588 459,588 459,590 B459,597,455,599,455,606 453.6,606'), 2.4, -.4)
    vlak_(g, V0, doe); R_(g, 250, 652, 394, 655, 361, 450)
    for i in range(7): R_(g, 385, 655.2+i*3.55, 401+i*8, 655.1+(i+1)*3.55, 361, 446, N)
    L_(g, [(395, 655.2), (402, 655.2), (456, 679.6), (395, 679.6)], 446.3, 451, N)


# ---- De middenpartij ----
def vlaggen(h, x, y):
    """Een bundel vlaggen achter een schild."""
    for i, (a, L) in enumerate(((-52, 40), (-27, 52), (0, 58), (27, 52), (52, 40))):
        t = math.radians(a); X = lambda s, w: (x+s*math.sin(t)+w*math.cos(t), y-s*math.cos(t)+w*math.sin(t)); u = 2+(i % 2)*1.8; steel(h, [X(0, 0), X(L+6, 0)], .7, .5, u-1); bk(h, golf([X(12, 0), X(L*.42, 6), X(L*.68, 5), X(L, 0), X(L*.68, -5), X(L*.42, -6), X(12, 0)]), u, u-.7, (RO, WI)[i % 2])
    bk(h, Polygon([(x-6, y-9), (x+6, y-9), (x+5, y-2), (x, y+3), (x-5, y-2)]), 6, 0, GE)


def banier(h, x, u=0.):
    """Een banier aan een staak op een voet met krullen."""
    spits(h, x, 470, 376, 1.3, u, (448, 408)); steel(h, [(x-9, 412), (x+9, 412)], .7, .7, u+1.6); bk(h, [(x-8.4, 412), (x+8.4, 412), (x+8.4, 460), (x, 437), (x-8.4, 460)], u+2.8, u+2, DOEK_); bk(h, [(x-6.4, 414), (x+6.4, 414), (x+6.4, 452), (x, 433), (x-6.4, 452)], u+3.1, u+2.6, WI); bk(h, [(x-3, 420), (x, 416.6), (x+3, 420), (x, 424)], u+3.5, u+3, GE)
    bk(h, [(x-10, 487), (x-9, 483), (x-10, 476), (x-7, 470), (x+7, 470), (x+10, 476), (x+9, 483), (x+10, 487)], u+2, u-3); h.knop(x, 479, 5.4, [(0, 0), (1, 1), (2, 1), (3, 2)], u+2, GE)
    for s in (-1, 1): h.krul(x+s*8.6, 472.4, 3, u+1.6, 1.6, s, 90, HOUT, 1.4)


def rondeel(h, x):
    """De halfronde bekroning met de zon in het midden."""
    z = 487.6; k = lambda a, e: ring_(x, z, a, e, 16).intersection(box(x-50, 400, x+50, z)); bk(h, k(35, 0), 0, -5, WIT); n = 25
    for a, e, u in ((38, 35.6, 3), (35.8, 29.6, 1.4), (29.8, 28, 2.4)): bk(h, k(a, e), u, -5)
    for i in range(n): t = math.pi*(i+.5)/n; bk(h, LineString([(x-30.6*math.cos(t), z-30.6*math.sin(t)), (x-34.6*math.cos(t), z-34.6*math.sin(t))]).buffer(1, cap_style=1), 2.4, 1, GE)
    for r, u in ((14, 2), (11.6, 3)): bk(h, ring_(x, 470, r, r-1.8), u, -1)
    h.knop(x, 470, 9.8, [(0, 0), (1, .6), (8, 1.4)], .4, GE)
    for i in range(15): t = math.pi*(i+.5)/15; a, e = 15.4, 26.6-abs(math.cos(t))*1.4; p = (x-a*math.cos(t), 474-a*math.sin(t)); q = (x-e*math.cos(t), z-e*math.sin(t)); LineString([p, q]).length > 4 and steel(h, [p, q], .5, 1.5, .4)
    for i in range(11): c = x+(i-5)*3.7; t = z-math.sqrt(38**2-(c-x)**2); steel(h, [(c, t), (c, t-7-(5-abs(i-5))*.4)], .9, .4, -1)
    spits(h, x, 449.8, 398, 1.8, -1, (440, 424)); [h.krul(x+s*4.6, 444, 3.4, -2, 1.6, s, 90, HOUT, 1.4) for s in (-1, 1)]


def middenpartij(g):
    """Het zijportaal met drie bogen tussen twee torens, met een stoep ertussen."""
    x0, x1 = XC-137.6, XC+137.6; vlak_(g, 412, lambda h: portaalwand(h, (XC-100, XC, XC+100), ((x0-7, x0-.2, 0), (XC-63, XC-37.6, 1), (XC+37.6, XC+63, 1), (x1+.2, x1+7, 0)), x0, x1))
    def attiek(h):
        for y0, y1, u in ((487.8, 490.6, 2.4), (490.8, 503.4, -1), (503.6, 508, 1)): bk(h, (x0, y0, x1, y1), u, -7)
        for a, e in ((x0, XC-65), (XC-65, XC-36.6), (XC-36.6, XC+36.6), (XC+36.6, XC+65), (XC+65, x1)):
            bk(h, (a+1, 491, e-1, 503.2), .2, -1.2, HOUT, [box(a+2.4, 492.4, e-2.4, 501.8)]); bk(h, (a+2.2, 492.2, e-2.2, 502), -.7, -1.3, WIT); n = round((e-a-5)/9.6); s = (e-a-5)/n
            for i in range(n):
                c = a+2.5+(i+.5)*s; bk(h, ring_(c, 497.1, 4.3, 3.1), .1, -1); i and bk(h, (c-s/2-.5, 492.6, c-s/2+.5, 501.6), .1, -1)
        rondeel(h, XC); [banier(h, XC+s*50.4, 1) for s in (-1, 1)]; [vlaggen(h, XC+s*100, 497) for s in (-1, 1)]
    vlak_(g, 414, attiek); R_(g, 388, 505, 407, 507.6, x0, x1); R_(g, 300, 663.6, 412, 666.2, x0, x1)
    for i in range(5): R_(g, 408, 666.4+i*2.72, 421+i*11.4, 666.3+(i+1)*2.72, x0, x1, N)
    [leg_x(g, torentje(g.H), 0, (0, 0), (XC+s*168, 472-V0)) for s in (-1, 1)]


# ---- Het gebouw en de figuren ----
@lru_cache(maxsize=2)
def vleugel(H, anker=0):
    """Een stuk van de lange kant zonder de middenpartij: alles wat achter en boven de gaanderij doorloopt, van het eerste tot het derde gebint."""
    g = Gevel(Bouw(), H); g.b.X = 9e3; x0, x1 = 359., 630.; bovenwand(g, x0, x1); dak_(g, x0, x1); langshout(g, x0, x1); [gebint(g, x, anker) for x in MAST[:3]]
    for a, e in zip(MAST[:2], MAST[1:3]): [stok(g, (p, 297-V0, 301), (q, 357-V0, 404), .5, mat=STAAL) for p, q in ((a, e), (e, a))]
    return g.b.d


@lru_cache(maxsize=2)
def zijgevel(H):
    g = Gevel(Bouw(), H); g.b.X = 9e3; x0, x1 = 359., 1040.; bovenwand(g, x0, x1); dak_(g, x0, x1); langshout(g, x0, x1); [gebint(g, x) for x in MAST]; X = [*MAST, MAST[-1]+3*STEEK]
    for a, e in zip(X, X[1:]):
        for p, q in ((a, e), (e, a)):
            if q > 1100: m = 1036; stok(g, (p, 297-V0, 301), (m, 297-V0+60*(m-p)/(q-p), 301+103*(m-p)/(q-p)), .5, mat=STAAL)
            elif p < 1100: stok(g, (p, 297-V0, 301), (q, 357-V0, 404), .5, mat=STAAL)
    w = Gevel(Bouw(), H); w.b.X = 9e3; gaanderij(w, x0, 620, ((x0, 451),)); zijtrap(w); g.b.d += w.b.d; leg_x(g, knip_x(w.b.d, 599, 620), 0, (XC, 0), (XC, 0), sx=-1); zijingang(g); middenpartij(g)
    for i, x in enumerate(MAST[1:]): vaan(g, x, 299, 180, i % 2, (1, 1, -1, 1, -1)[i], 1, (-24, 18, 30, -20, 26)[i])
    for s in (-1, 1): vaan(g, XC+s*168, 442, 248, 1, -s, .62, 22*s)
    R_(g, 0, 680.2, 500, 688, x0, x1, GROND); return knip_x(g.b.d, x0, x1)


def fig_2(g): leg_x(g, zijgevel(g.H), 0, (0, 0), (0, 0), 0, K_183)


def fig_1(g):
    """De plattegrond met de vloeren op hun hoogte: de tribune van de zangers loopt naar achteren op, de stijlen en wanden zijn laag afgesneden."""
    p = eigen(g, plan_183); leg_x(g, p, 0, (0, 0), (0, 0), 0, K_183)


def treden(g, v, n, u0, u1, kant, mat=HOUT):
    """Een trap in de plattegrond die van u0 naar u1 klimt; `kant` is de zijde waar hij begint (w, o, n of z)."""
    x0, y0, x1, y1 = v
    for i in range(n):
        a, e = i/n, 1.; q = {'w': (x0+(x1-x0)*a, y0, x1, y1), 'o': (x0, y0, x1-(x1-x0)*a, y1), 'n': (x0, y0+(y1-y0)*a, x1, y1), 'z': (x0, y0, x1, y1-(y1-y0)*a)}[kant]; bk(g, q, u0+(u1-u0)*(i+1)/n, u0+(u1-u0)*i/n if i else u0-1, mat)


def plan_183(g):
    X = 205.; z = lambda x: 2*X-x; bei = lambda f: [f(lambda a, b: (a, b)), f(lambda a, b: (z(b), z(a)))]; F = 4.
    voet = unary_union([box(58, 98, 352, 662), box(47, 316, 363, 443), box(126, 64, 284, 100), box(126, 660, 284, 688), box(69, 98, 341, 662)]); bk(g, voet, F, 0, N); bk(g, voet.buffer(-1.4, join_style=2), F+.5, F-.6, NOTEN)
    # wat is doorgezaagd laat zijn lichte kopse kant zien; daaronder ligt de vloer donkerder
    st = lambda x, y, r=1.7, h=13: (bk(g, (x-r, y-r, x+r, y+r), h, F-1), bk(g, (x-r+.15, y-r+.15, x+r-.15, y+r-.15), h+.3, h-.3, KOPS)); balk = lambda x0, y0, x1, y1, h=8: (bk(g, (x0, y0, x1, y1), h, F-1), bk(g, (x0+.15, y0+.15, x1-.15, y1-.15), h+.3, h-.3, KOPS))
    Y1, Y2 = [148, 189, 232, 274, 316], [443, 486, 528, 570, 612]
    for x in (108, 88, 303, 322): [st(x, y) for y in Y1+Y2]
    # de tribune van de zangers: vijftien rijen, elk een trede hoger, met de rijen stijlen erdoor
    for i in range(15): y = 302-i*14.2; bk(g, (109.7, max(99, y-14.2)+.15, 301.3, y-.15), F+8+i*1.72, F-.5)
    for i in range(3): bk(g, (109.7, 302+i*5+.15, 301.3, 307+i*5-.15), F+7-i*.8, F-.5)
    for x in (126, 146, 165, 185, 205, 224, 243, 264, 284): bk(g, (x-.8, 100, x+.8, 301), F+8.9, F-.5); [bk(g, (x-.8, max(100, 302-(i+1)*14.2)+.2, x+.8, 302-i*14.2-.4), F+8.9+i*1.72, F+4) for i in range(1, 15)]
    for i in range(6): bk(g, (109.7, 317+i*6.9+.15, 301.3, 317+(i+1)*6.9-.15), F+5.4-i*.8, F-.5)
    bk(g, (167, 353, 243, 358), F+8, F-.5); bk(g, Polygon([(X-7, 358.2), (X+7, 358.2), *[(X+7*math.cos(t), 358.2+7*math.sin(t)) for t in (math.pi*k/12 for k in range(1, 12))]]), F+4, F-.5); [bk(g, (x-.6, 346, x+.6, 353), F+9.4, F) for x in (189, 221)]
    # de zitplaatsen van het publiek: rijen banken in vier vakken, en banken langs de zijden
    for a, e in ((127, 197), (214, 284)):
        for y0, y1 in ((402, 523), (532, 610)):
            n = int((y1-y0)/5.2)
            for i in range(n): bk(g, (a, y0+i*5.2, e, y0+i*5.2+2.6), F+3, F+2.2); [bk(g, (x, y0+i*5.2+.3, x+1, y0+i*5.2+2.3), F+2.3, F) for x in (a+4, (a+e)/2, e-5)]
        for i in range(3): bk(g, (a, 616+i*8, e, 619+i*8), F+3, F+2.2); [bk(g, (x, 616.4+i*8, x+1, 618.6+i*8), F+2.3, F) for x in (a+4, (a+e)/2, e-5)]
    def zijde(f):
        for y0, y1 in ((402, 440), (446, 483), (489, 525), (531, 567), (573, 609)): a, e = f(111, 122); [balk(a+k*4.4, y0, a+k*4.4+2.2, y1, F+3) for k in range(3)]
        for a, e in zip(Y1[:-1]+Y2[:-1], Y1[1:]+Y2[1:]): p, q = f(87.4, 88.6); balk(p, a+1.8, q, e-1.8, 9)
        # de buitentrappen naar de gaanderijen, de zijstoepen en de hoektorens
        for y0, y1, k in ((149, 204, 'n'), (261, 316, 'z'), (443.6, 499, 'n'), (557, 611, 'z')): p, q = f(69, 78.6); treden(g, (p, y0, q, y1), 14, 1, 14, 'z' if k == 'n' else 'n')
        for y0, y1 in ((205, 260), (500, 556)): p, q = f(48, 68.6); treden(g, (p, y0, q, y1), 6, 0, F, 'w' if p < X else 'o', N)
        for y0 in (98, 612):
            p, q = f(58, 108); v = box(p, y0, q, y0+50); balk(p, y0, q, y0+1.6, 11); balk(p, y0+48.4, q, y0+50, 11); balk(p, y0+1.6, p+1.6, y0+48.4, 11); balk(q-1.6, y0+1.6, q, y0+48.4, 11); [st(x, y, 1.9, 15) for x in (p+1.4, q-1.4) for y in (y0+1.4, y0+48.6)]; [st(x, y, 1.7, 15) for x in f(69, 97) for y in (y0+11, y0+39)]; [balk(x-.5, y0+1.8, x+.5, y0+48.2, 6) for x in (*f(69, 97), *f(78, 88))]; a, e = f(48, 57.8); treden(g, (a, y0, e, y0+14), 5, 0, F, 'n', N); treden(g, (a, y0+36, e, y0+50), 5, 0, F, 'z', N); bk(g, (a, y0+14.2, e, y0+35.8), F, 0, N)
        # het zijportaal: twee torens, de stoep, drie rondbogen met draaideuren en de trappen ernaast
        for y0 in (316, 423): p, q = f(47, 67); balk(p, y0, q, y0+1.6, 11); balk(p, y0+18.4, q, y0+20, 11); balk(p, y0+1.6, p+1.6, y0+18.4, 11); balk(q-1.6, y0+1.6, q, y0+18.4, 11); [st(x, y, 1.9, 15) for x in (p+1.2, q-1.2) for y in (y0+1.2, y0+18.8)]
        p, q = f(49, 60); treden(g, (p, 336.4, q, 422.6), 7, 0, F+.4, 'w' if p < X else 'o', N)
        for y in (347, 380, 412): c = sum(f(77, 77))/2; bk(g, ring_(c, y, 8.6, 7.6, 10), 10, F-1); [bk(g, LineString([(c-7.8*math.cos(t), y-7.8*math.sin(t)), (c+7.8*math.cos(t), y+7.8*math.sin(t))]).buffer(.5, cap_style=2).difference(Point(c, y).buffer(1) if k else Polygon()), 9, F) for k, t in ((0, math.pi/4), (1, -math.pi/4))]
        c = sum(f(98, 98))/2; bk(g, ring_(c, 380, 8.6, 7.6, 10), 10, F-1)
        for y in (337, 362, 397, 422): p, q = f(68, 87); balk(p, y-.8, q, y+.8, 11); [st(x, y, 1.7, 15) for x in (p, q)]
        for y0, k in ((340, 'n'), (404, 'z')): p, q = f(90, 106); treden(g, (p, y0, q, y0+15), 6, F, F+6, k)
    bei(zijde)
    # de voorgevel met het hoofdportaal, en de grote trap van de zangers aan de andere kant
    for a, e in ((110, 125), (285, 300)): treden(g, (a, 628, e, 643), 6, F, F+5, 'w' if a < X else 'o')
    balk(109, 611.4, 301, 612.8, 7); [balk(109, y-.5, 301, y+.5, 6) for y in (628, 644)]
    for c in (166, X, 244):
        bk(g, ring_(c, 674, 9.4, 8.4, 10), 10, F-1); [bk(g, LineString([(c-8.4*math.cos(t), 674-8.4*math.sin(t)), (c+8.4*math.cos(t), 674+8.4*math.sin(t))]).buffer(.5, cap_style=2).difference(Point(c, 674).buffer(1) if k else Polygon()), 9, F) for k, t in ((0, math.pi/4), (1, -math.pi/4))]; treden(g, (c-14, 688.4, c+14, 707), 6, 0, F, 'z', N); [st(c+s*12.4, y, 1.7, 15) for s in (-1, 1) for y in (663, 686)]; [balk(c+s*12.4-.6, 664.8, c+s*12.4+.6, 684.2, 11) for s in (-1, 1)]
    for a in (126, 264): v = (a, 687, a+20, 707); bk(g, v, F, 0, N); balk(a, 687, a+20, 688.6, 11); balk(a, 705.4, a+20, 707, 11); balk(a, 688.6, a+1.6, 705.4, 11); balk(a+18.4, 688.6, a+20, 705.4, 11); [st(x, y, 1.9, 15) for x in (a+1.2, a+18.8) for y in (688.2, 705.8)]
    for x in (126, 146, 264, 284): [st(x, y, 1.9, 15) for y in (65, 84)]
    treden(g, (167, 48, 243, 84), 14, 0, F+32, 'n'); balk(126, 63.6, 164, 65, 8); balk(246, 63.6, 284, 65, 8)
    for x in (126, 146, 264, 284): balk(x-.6, 67, x+.6, 82, 8); balk(x-.6, 86, x+.6, 98, 8)


@blad(B_183, 'Feestzaal', (-24, 14), 1107)
def _(b, H):
    g = Gevel(b, H); fig_1(g); fig_2(g)
