"""Gugel, plaat II.2: tegelvloeren. Gebakken tegels van Minton (1 tot en met 11) en Mettlach (12 tot en met 19), van boven gezien.
De arcering van de tekening geeft de kleuren aan: open lijnen geel, dichte lijnen blauw of rood, kruislijnen rood of bruin. Waar Gugel de arcering laat ophouden loopt de vloer hier in kleur door."""
from shapely.geometry import LineString, Point
from i_56_vloeren import *

B_57 = '091L'
WI, ZW, RO, GE, BR, BL, GR = range(33, 40)


# ---- Gereedschap: randen om een hoek ----
class Hoek:
    """Een vloer met randen om een hoek. (x, y) is de buitenhoek, sx en sy wijzen naar binnen, w en h zijn de maten van het vak; U en V zijn de dieptes van de lijnen van buiten naar binnen."""
    def __init__(s, x, y, sx, sy, w, h, U, V=None): s.x, s.y, s.sx, s.sy, s.w, s.h, s.U, s.V, s.S = x, y, sx, sy, w, h, U, V or U, []

    def p(s, P): return Polygon([(s.x+s.sx*u, s.y+s.sy*v) for u, v in P])

    def b(s, u0, v0, u1, v1):
        u0, u1, v0, v1 = max(0, u0), min(s.w, u1), max(0, v0), min(s.h, v1); return s.p([(u0, v0), (u1, v0), (u1, v1), (u0, v1)]) if u1 > u0 and v1 > v0 else Polygon()

    def leg(s, q, m): s.S.append((q, m))

    def el(s, i, j, m):
        """Een rand uit één stuk, in verstek om de hoek."""
        a, b, c, d = s.U[i], s.U[j], s.V[i], s.V[j]; s.leg([s.p([(a, c), (s.w, c), (s.w, d), (b, d)]), s.p([(a, c), (b, d), (b, s.h), (a, s.h)])], m)

    def rij(s, i, j, m, stap, u0=None, v0=None, hoek=None):
        """Een rand van losse tegels met de voegen op u0 + k stap; hoek None is een eigen hoektegel, 'u' of 'v' laat dat been de hoek nemen."""
        a, b, c, d = s.U[i], s.U[j], s.V[i], s.V[j]; u0 = b if u0 is None else u0; v0 = d if v0 is None else v0
        van, tot = (a if hoek == 'u' else b), (c if hoek == 'v' else d)
        if hoek is None: s.leg(s.b(a, c, b, d), m)
        s.leg([s.b(max(e, van), c, f, d) for e, f in vakken_(u0, stap, van, s.w)], m); s.leg([s.b(a, max(e, tot), b, f) for e, f in vakken_(v0, stap, tot, s.h)], m)

    def veld(s, i=-1): return s.b(s.U[i], s.V[i], s.w, s.h)

    def klaar(s, g, voeg=VOEG): v = s.b(0, 0, s.w, s.h); bed(g, v); inleg(g, v, None, [(q, m) for q, m in s.S], voeg=voeg)


def vakken_(p, stap, van, tot):
    """De tegels van een rij tussen van en tot, met voegen op p + k stap."""
    k = math.floor((van-p)/stap+.02); V = []
    while p+k*stap < tot-.2: V.append((max(van, p+k*stap), min(tot, p+(k+1)*stap))); k += 1
    return [v for v in V if v[1]-v[0] > .4]


def rijtje(x0, y0, x1, y1, p, stap): return [box(a, y0, b, y1) for a, b in vakken_(p, stap, x0, x1)] if x1-x0 >= y1-y0 else [box(x0, a, x1, b) for a, b in vakken_(p, stap, y0, y1)]


def staven(cel, plek):
    """Leg een verzameling hokjes met zo lang mogelijke staven; plek(i0, j0, i1, j1) geeft de rechthoek."""
    over, U = set(cel), []
    while over:
        beste = None
        for i, j in sorted(over):
            for di, dj in ((1, 0), (0, 1)):
                if (i-di, j-dj) in over: continue
                n = 1
                while (i+n*di, j+n*dj) in over: n += 1
                if beste is None or n > beste[0]: beste = (n, i, j, di, dj)
        n, i, j, di, dj = beste; over -= {(i+k*di, j+k*dj) for k in range(n)}; U.append(plek(i, j, i+(n-1)*di+1, j+(n-1)*dj+1))
    return U


def tegel(g, vorm, grond, S, t=0.):
    """Eén tegel met een ingeperste tekening: de stukken sluiten zonder voeg op elkaar."""
    v = vorm.buffer(-VOEG, join_style=2); glad(g, lambda: inleg(g, v, grond, [(q, m) for q, m in S], t, voeg=0))


def kwart4(q, c): return [rotate(q, 90*k, c) for k in range(4)]


def spiegels(q, c): return [scale(q, a, b, origin=c) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]


# ---- 1: achthoeken en gekruiste banden ----
def rozet_57(x, y, r, n=8, kern=.26, open_=5.):
    """Een rond bloempje: n blaadjes om een hart."""
    return [sec((x, y), r*kern, r, 360*k/n+open_, 360*(k+1)/n-open_) for k in range(n)]


def fig_1(g):
    h = Hoek(86.5, 419.4, 1, -1, 291.1, 292.8, [0, 21.6, 34.6, 41.2, 61.8, 72.2, 122.3, 133.2, 140.4]); s = 42.95
    h.el(0, 1, BR); h.rij(1, 2, GE, s); h.el(2, 3, RO); h.el(4, 5, RO); h.el(6, 7, RO); h.rij(7, 8, GE, s)
    # mozaïek van zeven hokjes breed
    c = 50.1/7; n = 32; wit = lambda a, e: e in (0, 6) or (a % 6 == 0 and e > 1) or (e == 2 and a % 6 < 3) or (e == 4 and a % 6 in (2, 3, 4)) or (a % 6 == 4 and e < 5)
    plek = lambda i0, j0, i1, j1: h.b(72.2+c*i0, 72.2+c*j0, 72.2+c*i1, 72.2+c*j1); W, Z = [], []
    for i in range(n):
        for j in range(n):
            if min(i, j) > 6: continue
            if i < 7 and j < 7: w = 0 in (i, j) or (6 in (i, j) and 5 not in (i, j)) or (i, j) in ((2, 2), (4, 2), (3, 3), (2, 4), (4, 4))
            else: w = wit(i-6, 6-j) if j < 7 else wit(j-6, 6-i)
            (W if w else Z).append((i, j))
    h.leg([plek(i, j, i+1, j+1) for i, j in W], WI); h.leg(staven(Z, plek), ZW)
    # veld: achthoeken en kruisende banden om en om
    f = h.veld(); d = 9.
    for i in range(4):
        for j in range(4):
            x0, y1 = 226.9+s*i, 279.-s*j; x1, y0 = x0+s, y1-s; cx, cy = (x0+x1)/2, (y0+y1)/2; hk = [(x0, y0, 1, 1), (x1, y0, -1, 1), (x1, y1, -1, -1), (x0, y1, 1, -1)]
            if (i+j) % 2 == 0:
                D = [Polygon([(x, y), (x+a*d, y), (x, y+b*d)]) for x, y, a, b in hk]; h.leg(sluit(D, f), ZW); h.leg(sluit([box(x0, y0, x1, y1).difference(unary_union(D))], f), GE)
            else:
                h.leg(sluit([ruit_(cx, cy, d)], f), BR); h.leg(sluit([Polygon([(x, y), (x+a*d, y), (cx, cy-b*d), (cx-a*d, cy), (x, y+b*d)]) for x, y, a, b in hk], f), BL)
                h.leg(sluit([Polygon(P) for P in ([(x0+d, y0), (x1-d, y0), (cx, cy-d)], [(x1, y0+d), (x1, y1-d), (cx+d, cy)], [(x1-d, y1), (x0+d, y1), (cx, cy+d)], [(x0, y1-d), (x0, y0+d), (cx-d, cy)])], f), ZW)
    h.klaar(g)
    # de zwarte rand met ingeperste bloempjes
    m = (41.2+61.8)/2; a = 14.52
    for been in (0, 1):
        for u0, u1 in vakken_(41.2+20.6, a, 61.8, h.w if been == 0 else h.h):
            v = h.b(u0, 41.2, u1, 61.8) if been == 0 else h.b(41.2, u0, 61.8, u1); u = 61.8+a*(math.floor((u0-61.8)/a+.02)+.5); q = h.p([(u, m), (u+1, m), (u, m+1)] if been == 0 else [(m, u), (m+1, u), (m, u+1)]).exterior.coords[0]; tegel(g, v, ZW, [(rozet_57(*q, 5.4), WI)])
    v = h.b(41.2, 41.2, 61.8, 61.8); q = v.centroid; tegel(g, v, ZW, [(rozet_57(q.x, q.y, 5.4), WI)])


# ---- 2: sterren in een ruit van zwarte banden ----
def ster_2(x, y, a, P):
    """Ster om (x, y): vier grote ruiten, een vierkant in een ruit en vier wieken van driehoeken; a is de halve ruit."""
    q = lambda *p: Polygon([(x+a*u, y+a*v) for u, v in p]); k = 11.2/a; S = []
    for r in range(4):
        w = lambda *p: rotate(q(*p), 90*r, (x, y)); S += [(w((0, -3), (1, -2), (0, -1), (-1, -2)), RO), (w((-1, -1), (0, -1), (-1, 0)), BR), (w((-1, -2), (0, -1), (-1, -1)), GE), (w((-2, -1), (-1, -1), (-1, 0)), GE), (w((-1, -2), (-1, -1), (-2, -1)), BR), (w((0, -1), (k, -k), (-k, -k)) if k < 1 else None, WI)]
    return [z for z in S if z[0] is not None]+[(q((-k, -k), (k, -k), (k, k), (-k, k)), ZW)]


def tongen(g, h, i, j, stap):
    """Een rand met een ingeperst tandlijstje, in tegels van stap lang."""
    a, b = h.U[i], h.U[j]; d = b-a; t = stap/4
    def stuk(u0, u1, been):
        P = (lambda *p: h.p(p)) if been == 0 else (lambda *p: h.p([(v, u) for u, v in p]))
        vak = P((u0, a), (u1, a), (u1, b), (u0, b)); W, D = [P((u0, a+.80*d), (u1, a+.80*d), (u1, a+.88*d), (u0, a+.88*d))], []; k = math.floor((u0-b)/t-.5)
        while b+(k+.5)*t < u1+t:
            c = b+(k+.5)*t; r = .32*t; W.append(P((c-r, a+.82*d), (c-r, a+.38*d), (c-.8*r, a+.30*d), (c-.35*r, a+.27*d), (c, a+.20*d), (c+.35*r, a+.27*d), (c+.8*r, a+.30*d), (c+r, a+.38*d), (c+r, a+.82*d)))
            D.append(P(*[(c+1.5*math.cos(q), a+.88*d-1.5*math.sin(q)) for q in (math.pi*e/8 for e in range(9))])); k += 1
        tegel(g, vak, BR, [(sluit(W, vak), GE), (sluit(D, vak), BR)])
    for been, L in ((0, h.w), (1, h.h)): [stuk(u0, u1, been) for u0, u1 in vakken_(b, stap, b, L)]
    v = h.b(a, a, b, b); c = lambda *p: h.p(p); e = a+.62*d; tegel(g, v, BR, [(c((b, a+.80*d), (b, a+.88*d), (a+.88*d, a+.88*d), (a+.88*d, b), (a+.80*d, b), (a+.80*d, a+.80*d)), GE), (c((a+.8*d, a+.66*d), (a+.5*d, a+.36*d), (a+.3*d, a+.3*d), (a+.36*d, a+.5*d), (a+.66*d, a+.8*d), (a+.82*d, a+.82*d)), GE)])


def fig_2(g):
    h = Hoek(406, 123.8, 1, 1, 362, 361.8, [0, 19.4, 34.4, 42.6, 53.6, 64, 85.5, 97, 118.4, 128.8]); s = 42.75
    h.rij(0, 1, GE, s); h.rij(1, 2, BL, s, hoek='u'); h.rij(3, 4, RO, s); h.rij(4, 5, ZW, s, hoek='u'); h.rij(6, 7, ZW, s, hoek='u'); h.rij(8, 9, ZW, s, hoek='u')
    for k in range(-1, 42):                                                                 # blokjes, om en om
        a = 42.6+8.06*k; q = [h.b(a, 34.4, a+8.06, 42.6), h.b(34.4, a, 42.6, a+8.06)]; h.leg(q if k >= 0 else [h.b(34.4, 34.4, 42.6, 42.6)], WI if k % 2 else BL)
    # driehoeken, ruiten en een vierkant op de hoek
    a, b = 64, 85.5; m = (a+b)/2; p = 43.95; r = (b-a)/2; zak = lambda P: [h.p(P), h.p([(v, u) for u, v in P])]; bak = h.b(0, 0, h.w, h.h)
    h.leg(h.p([(a, a), (b, a), (a, b)]), GE); h.leg(zak([(b, a), (97, a+11.5), (a+r, a+r)]), RO); h.leg(h.b(a+r-.2, a+r-.2, 97, 97), ZW); h.leg(zak([(97, a+11.5), (107.2, b), (97, b)]), RO)
    for k in range(7):
        u = 128.7+p*k; l = b if k == 0 else u-p; n = (l+u)/2
        h.leg([w for q in zak([(l, a), (u, a), (n, b)]) for w in sluit([q], bak)], GE); h.leg([w for q in zak([(u, a), (u+r, m), (u, b), (u-r, m)]) for w in sluit([q], bak)], ZW)
        h.leg([w for q in zak([(u, b), (n, b), (u-r, m)])+zak([(u, b), (u+p/2, b), (u+r, m)]) for w in sluit([q], bak)], RO)
    # veld
    f = h.veld(); X, Y, P, a = 611.4, 331., 76.75, 21.8; q = P-3*a
    for i in range(-1, 4):
        for j in range(-1, 4):
            x, y = X+P*i, Y+P*j
            if (i+j) % 2 == 0: h.S += [(sluit(z if isinstance(z, list) else [z], f), m) for z, m in ster_2(x, y, a, P)]
            else: h.leg(sluit([ruit_(x, y, q)], f), GE); h.leg(sluit([Polygon([(x+q, y), (x, y+t*q), (x+P-q, y+t*P), (x+P, y+t*(P-q))]) for t in (-1, 1)], f), ZW)
    h.klaar(g); tongen(g, h, 7, 8, s)


# ---- 3: gekruiste stroken met sterren op de kruisingen ----
def fig_3(g):
    h = Hoek(1029.3, 343.6, -1, -1, 229.6, 226.8, [0, 8.7, 28.4, 36.4, 57.4, 65.2, 82.6, 90.7], [0, 7.6, 26.6, 34.4, 54.6, 62.4, 79.8, 87.8]); s = 40.2
    for i, j, m in ((0, 1, GE), (1, 2, RO), (2, 3, GE), (4, 5, GE), (5, 6, RO), (6, 7, GE)): h.rij(i, j, m, s, hoek='u')
    # vierkanten van negen blokjes met een bruine tegel ertussen
    def negen(u0, v0, u1, v1):
        for i, r in enumerate(ruitjes(0, 0, 1, 1, 3, 3)):
            for j, q in enumerate(r): a, b, c, d = q.bounds; h.leg(h.b(u0+a*(u1-u0), v0+b*(v1-v0), u0+c*(u1-u0), v0+d*(v1-v0)), RO if i == j == 1 else ZW if (i+j) % 2 == 0 else WI)
    a, b, c, d = h.U[3], h.U[4], h.V[3], h.V[4]
    for k in range(6):
        u, v = a+s*k, c+s*k
        if u < h.w: negen(u, c, u+b-a, d); h.leg(h.b(u+b-a, c, u+s, d), BR)
        if v < h.h and k: negen(a, v, b, v+d-c)
        if v < h.h: h.leg(h.b(a, v+d-c, b, v+s), BR)
    # veld
    f = h.veld(); X, Y, p, w = 815.2, 133.9, 45.6, 15.6
    mee = lambda i, j: (i+j) % 2 == 1 and box(X+p*i, Y+p*j, X+p*i+w, Y+p*j+w).intersects(f)
    for i in range(-1, 4):
        for j in range(-1, 4):
            x0, y0 = X+p*i, Y+p*j; x1, y1 = x0+w, y0+w; cx, cy = (x0+x1)/2, (y0+y1)/2; r = w/2; L = lambda m, *q: h.leg(sluit(q, f), m)
            L(BL, box(x1, y1, x0+p, y0+p)); L(WI, box(x0, y0, x1, y1)); L(ZW if (i+j) % 2 else BR, ruit_(cx, cy, r))
            if mee(i, j):                                                                # ster: vier punten in de stroken eromheen
                for k in range(4): t = lambda *q: rotate(Polygon([(cx+u*r, cy+v*r) for u, v in q]), 90*k, (cx, cy)); L(ZW, t((-1, -1), (1, -1), (0, -2))); L(GE, t((-1, -1), (0, -2), (-1, -3)), t((1, -1), (0, -2), (1, -3)))
            a, b, c = (w if mee(*q) else 0 for q in ((i, j), (i+1, j), (i, j+1)))
            L(RO, Polygon([(x1+a, y0), (x1+a/2, cy), (x1+a, y1), (x0+p-b, y1), (x0+p-b/2, cy), (x0+p-b, y0)]).buffer(0), Polygon([(x0, y1+a), (cx, y1+a/2), (x1, y1+a), (x1, y0+p-c), (cx, y0+p-c/2), (x0, y0+p-c)]).buffer(0))
    h.klaar(g)


def fig_a(g):
    """Rand van effen Minton-tegeltjes met een meander."""
    x0, x1 = 799.4, 1026; Y = [362.3+v for v in (0, 12, 21.4, 29.6, 38.3, 82, 90.4, 98.4, 107.3, 119.4)]; v = box(x0, Y[0], x1, Y[-1]); S = []; s = 39.3
    for a, b, p, m in ((0, 1, 965.2, BR), (1, 2, 945.5, GE), (3, 4, 945.5, GE), (5, 6, 945.5, GE), (7, 8, 945.5, GE), (8, 9, 965.2, BR)): S.append((rijtje(x0, Y[a], x1, Y[b], p, s), m))
    t = 15.1
    for k in range(-11, 7):
        x = 945.5+t*k
        for a, b in ((Y[2], Y[3]), (Y[7], Y[6])): S += [(sluit([Polygon([(x-t/2, b), (x+t/2, b), (x, a)])], v), GE), (sluit([Polygon([(x, a), (x+t, a), (x+t/2, b)])], v), RO)]
    c, d = 49.05/8, (Y[5]-Y[4])/7; W, Z = [], []
    for k in range(-30, 10):
        q = k % 8; geel = {1: range(0, 7), 2: (0, 6), 3: (0, 1, 2, 4, 5, 6), 4: (2, 4), 5: (0, 1, 2, 4, 5, 6, 7)}; geel[5] = (0, 1, 2, 4, 5, 6, 7)
        for r in range(7): (W if r in geel and q in geel[r] else Z).append((k, r))
    plek = lambda i0, j0, i1, j1: box(971.2+c*i0, Y[4]+d*j0, 971.2+c*i1, Y[4]+d*j1); S += [(sluit([plek(i, j, i+1, j+1) for i, j in W], v), GE), (sluit(staven(Z, plek), v), ZW)]
    bed(g, v); inleg(g, v, None, S)



# ---- 4: achthoeken, zeshoeken en kleine ruiten ----
def fig_4(g):
    y0, y1 = 435.4, 511.4; v = box(104.1, y0, 254.8, y1); S = []; s = 12.32
    S += [(rijtje(104.1, y0, 111.5, y1, 438.6, s), BR), (rijtje(111.5, y0, 119.6, y1, 444.6, s), GE), (rijtje(149.5, y0, 157, y1, 438.6, s), GE)]
    for k in range(-1, 5):
        y = 451+20.2*k; h = 10.1
        for a, b in ((119.6, 129.8), (149.5, 139.2)): S += [(sluit([Polygon([(a, y-h), (b, y), (a, y+h)])], v), RO), (sluit([Polygon([(b, y), (a, y+h), (b, y+2*h)])], v), BL)]
    a, b, c, p = 129.8, 139.2, 134.5, 8.57
    for k in range(-1, 10):
        y = 443.4+p*k; S += [(sluit([Polygon([(a, y), (c, y-p/2), (b, y), (c, y+p/2)])], v), WI), (sluit([Polygon([(a, y), (c, y+p/2), (a, y+p)]), Polygon([(b, y), (c, y+p/2), (b, y+p)])], v), ZW)]
    f = box(157, y0, 254.8, y1); P, Q, q = 23., 22.8, 3.93
    for i in range(-1, 5):
        for j in range(-1, 4):
            x, y = 179.5+P*i, 451+Q*j; h, w = P/2-q, Q/2-q; X, Y = x+P/2, y+Q/2; L = lambda m, *u: S.append((sluit(u, f), m))
            L(GE, Polygon([(x-h, y-w+q), (x-h+q, y-w), (x+h-q, y-w), (x+h, y-w+q), (x+h, y+w-q), (x+h-q, y+w), (x-h+q, y+w), (x-h, y+w-q)])); L(ZW, ruit_(X, Y, q)); L(WI, *(ruit_(X+a*q, Y+b*q, q) for a, b in ((1, 1), (1, -1), (-1, 1), (-1, -1))))
            L(RO, Polygon([(x-h, Y), (x-h+q, Y-q), (x+h-q, Y-q), (x+h, Y), (x+h-q, Y+q), (x-h+q, Y+q)]), Polygon([(X, y-w), (X+q, y-w+q), (X+q, y+w-q), (X, y+w), (X-q, y+w-q), (X-q, y-w+q)]))
    bed(g, v); inleg(g, v, None, S)


# ---- 5: sterrenveld met een springende hoek ----
def sprong(h, k, B, m, m1=None, stap=None):
    """Een rand die om het hoekvak heen springt: k is de laag, B[k] en B[k+1] zijn de dieptes van de sprong."""
    a, b, c, d = h.U[k], h.U[k+1], h.V[k], h.V[k+1]; (p, q), (r, s) = B; T = [(a, s, b, h.h), (q, c, h.w, d)]
    h.leg([h.b(a, r, p, s), h.b(p, c, q, s)], m1 or m)
    for x0, y0, x1, y1 in T:
        if stap is None: h.leg(h.b(x0, y0, x1, y1), m)
        else: h.leg([h.b(x0, u, x1, w) for u, w in vakken_(y0, stap, y0, y1)] if x1-x0 < y1-y0 else [h.b(u, y0, w, y1) for u, w in vakken_(x0, stap, x0, x1)], m)


def fig_5(g):
    h = Hoek(403.4, 819.6, -1, -1, 299.4, 295.6, [0, 21.4, 31.4, 38, 87.4, 94.6, 101.4, 114.2, 121.4], [0, 20.6, 29.8, 38, 86.8, 93.4, 100.2, 112.6, 119.6]); s = 40.7
    h.el(0, 1, BR); h.rij(1, 2, GE, s); h.el(2, 3, RO)
    c, d = (87.4-38)/7, (86.8-38)/7; plek = lambda i0, j0, i1, j1: h.b(38+c*i0, 38+d*j0, 38+c*i1, 38+d*j1); W, D = [], []
    wit = lambda k, e: e in (0, 6) or (e in (1, 3) and k % 8 == 2) or (e in (3, 5) and k % 8 == 6) or (e == 2 and k % 8 not in (1, 3)) or (e == 4 and k % 8 not in (5, 7))
    for i in range(38):
        for j in range(38):
            if min(i, j) > 6: continue
            if i < 7 and j < 7:
                if 2 <= i <= 4 and 2 <= j <= 4: h.leg(plek(i, j, i+1, j+1), RO if i == j == 3 else GE if (i+j) % 2 == 0 else ZW); continue
                w = 0 in (i, j) or (6 in (i, j) and 5 not in (i, j))
            else: w = wit(i, 6-j) if j < 7 else wit(j, 6-i)
            (W if w else D).append((i, j))
    h.leg([plek(i, j, i+1, j+1) for i, j in W], WI); h.leg([plek(i, j, i+1, j+1) for i, j in D], BL)
    # hoekvak: blokjes om een zwarte tegel met een ruit
    a, b, A, B = 87.4, 86.8, 136.8, 135.; h.leg([plek(i, 13, i+1, 14) for i in range(7, 14)]+[plek(13, j, 14, j+1) for j in range(7, 13)], WI)
    q = plek(7, 7, 13, 13); r = plek(8, 8, 12, 12); x, y = r.centroid.coords[0]; u, v = c*2, d*2; h.leg(q, ZW); h.leg(r, GE); h.leg(ruit_(x, y, u, v), RO)
    R = [(136.8, 135.), (143.8, 141.8), (150.6, 148.2), (163.2, 160.8), (170.2, 167.4)]
    for k, m, st in ((4, RO, None), (5, GE, s), (6, BR, None), (7, GE, s)): sprong(h, k, ((R[k-4][0], R[k-3][0]), (R[k-4][1], R[k-3][1])), m, stap=st)
    # veld
    f = h.veld().difference(h.b(0, 0, *R[4])); X, Y, r, t = 193.2, 612.8, 14.86, 14.68; L = lambda m, *q: h.leg(sluit(q, f), m)
    for i in range(-3, 4):
        for j in range(-3, 4):
            x, y = X+3*r*i, Y+3*t*j; q = lambda *P: Polygon([(x+r*u, y+t*w) for u, w in P])
            if (i+j) % 2: L(BL, q((0, -2), (2, 0), (0, 2), (-2, 0))); continue
            L(WI, q((0, -1), (1, 0), (0, 1), (-1, 0))); L(BR, q((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)))
            for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                if j % 2: L(ZW, q((sx, 0), (0, sy), (sx, 2*sy), (2*sx, 2*sy), (2*sx, sy)))
                else: L(RO, q((sx, 0), (0, sy), (sx, sy))); L(GE, q((sx, sy), (0, sy), (sx, 2*sy)), q((sx, sy), (sx, 0), (2*sx, sy)))
    h.klaar(g)


# ---- 6 en 7: vakken van vier overhoekse tegels ----
def vier_6(x, y, r, vier=RO, rand_=GE, punt=WI, hart=ZW):
    """Vier overhoekse vierkanten om een ruit met een vierkant hart, in een vierkant met halve zijde r."""
    a = r/2; q = lambda *P: Polygon([(x+a*u, y+a*v) for u, v in P])
    return [(box(x-r, y-r, x+r, y+r), rand_), ([ruit_(x+a*u, y+a*v, a) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], vier), (q((0, -1), (1, 0), (0, 1), (-1, 0)), punt), (box(x-a/2, y-a/2, x+a/2, y+a/2), hart)]


def fig_6(g):
    h = Hoek(445.8, 521.8, 1, 1, 240.5, 307.7, [0, 9.8, 29.2, 34.4, 49.4, 53.3, 72.9, 80], [0, 9.6, 28.9, 34, 48.4, 52.3, 71.6, 78.5]); s = 27.4
    for i, m in ((0, BR), (1, GE), (2, ZW), (4, ZW), (5, BL), (6, GE)): h.rij(i, i+1, m, s)
    a, b, c, d = 34.4, 49.4, 34., 48.4; p, r = 14.27, 7.3; h.leg([h.b(a, c, h.w, d), h.b(a, d, b, h.h)], WI)
    for k in range(20): h.leg([w for q in ([(a+r+p*k-r, (c+d)/2), (a+r+p*k, c), (a+r+p*k+r, (c+d)/2), (a+r+p*k, d)],)+(([((a+b)/2-r-.2, d-r+p*k), ((a+b)/2, d-2*r+p*k), ((a+b)/2+r+.2, d-r+p*k), ((a+b)/2, d+p*k)],) if k else ()) for w in sluit([h.p(q)], h.b(a, c, h.w, d).union(h.b(a, d, b, h.h)))], RO)
    f = h.veld(); M = [(616.2, 690.8+138*k) for k in range(2)]; R = 49.8; vrij = f.difference(unary_union([box(x-R, y-R*.985, x+R, y+R*.985) for x, y in M])); a, b = 10.02, 10.
    h.S += geruit(vrij, 555.6, 611.2, a, b, lambda i, j, x, y: [(ruit_(x, y, a, b), GE if i % 2 == 0 else RO)])
    for x, y in M:
        L = lambda m, *q: h.leg(sluit(q, f), m); k = .985; Z = [R, 43., 28.7]
        for (r0, r1), m, e, D in zip(((R, 43.), (43., 28.7)), (ZW, BL), (WI, RO), ((-14.3, 14.3), (0,))):
            for t in range(4):
                q = lambda x0, y0, x1, y1: scale(rotate(box(x+x0, y+y0, x+x1, y+y1), 90*t, (x, y)), 1, k, origin=(x, y)); L(e, q(-r0, -r0, -r1, -r1)); K = [-r1, *D, r1]; L(m, *(q(u, -r0, w, -r1) for u, w in zip(K, K[1:])))
        h.S += [(sluit([scale(w, 1, k, origin=(x, y)) for w in (z if isinstance(z, list) else [z])], f), m) for z, m in vier_6(x, y, 28.7)]
    h.klaar(g)


def fig_7(g):
    x0, x1, y0, y1 = 730.6, 1017.2, 518.8, 785.4; v = box(x0, y0, x1, y1); S = []; f = box(x0, y0, x1, 727.8); P, Q, r, b = 66.2, 65.1, 28.6, 9.; X, Y = 769., 561.6
    for i in range(-1, 5):
        for j in range(-1, 3):
            x, y = X+P*i, Y+Q*j; k = (Q-b)/(P-b); S += [(sluit([scale(w, 1, k, origin=(x, y)) for w in (z if isinstance(z, list) else [z])], f), m) for z, m in vier_6(x, y, r, BL, WI, GE, ZW)]
            u, w = x+P/2, y+Q/2; S += [(sluit([box(u-b/2, w-b/2, u+b/2, w+b/2)], f), ZW), (sluit([box(x-r, w-b/2, x+r, w+b/2), box(u-b/2, y-r*k, u+b/2, y+r*k)], f), RO)]
    s = 29.35; S += [(rijtje(x0, 727.8, x1, 737.8, 759.6, s), GE), (rijtje(x0, 737.8, x1, 744.4, 745.4, s), ZW), (rijtje(x0, 764.4, x1, 770.2, 745.4, s), ZW), (rijtje(x0, 770.2, x1, y1, 759.6, s), BR), (box(x0, 744.4, x1, 764.4), GE)]
    S += [(sluit([ruit_(741+20.4*k, 754.4, 10.2, 10)], v), RO) for k in range(15)]; bed(g, v); inleg(g, v, None, S)


# ---- 8 tot en met 10 ----
def fig_8(g):
    h = Hoek(312.5, 869.8, -1, 1, 206.3, 213, [0, 14.3, 28.8, 56.8, 71.3, 81], [0, 14.1, 27.6, 55.7, 69.7, 78.8]); s = 27.7
    for i, m in ((0, BR), (1, BL), (3, BL), (4, GE)): h.rij(i, i+1, m, s)
    a, b, c, d = 28.8, 56.8, 27.6, 55.7; vak = h.b(a, c, h.w, d).union(h.b(a, d, b, h.h)); h.leg([h.b(a, c, h.w, d), h.b(a, d, b, h.h)], RO)
    for k in range(8):
        for u, w in {(a+14+27.55*k, c+14.05), (a+14, c+14.05+27.3*k)}: q = lambda r: h.p([(u-r, w), (u, w-r), (u+r, w), (u, w+r)]); h.leg(sluit([q(14)], vak), WI); h.leg(sluit([h.b(u-7, w-7, u+7, w+7)], vak), ZW)
    f = h.veld(); X, Y, L, M, r = 123.3, 975.8, 27.25, 27.2, 7.25
    for i in range(-2, 7):
        for j in range(-4, 6):
            x, y = X+L*i, Y+M*j
            if (i+j) % 2 == 0: h.leg(sluit([ruit_(x, y, r)], f), ZW); h.leg(sluit([Polygon([(x+r, y), (x, y+t*r), (x+L-r, y+t*M), (x+L, y+t*(M-r))]) for t in (-1, 1)], f), GE)
            else: h.leg(sluit([ruit_(x, y, L-r, M-r)], f), RO)
    h.klaar(g)


def lelie(x, y, r):
    """Franse lelie, rechtop, halve hoogte r."""
    P = lambda *p: Polygon([(x+r*u, y+r*v) for u, v in p]); blad = [(0, -1), (.2, -.62), (.24, -.25), (.12, .05), (.1, .22), (-.1, .22), (-.12, .05), (-.24, -.25), (-.2, -.62)]
    zij = lambda s: LineString([(x+r*u*s, y+r*v) for u, v in ((.12, .2), (.3, -.05), (.52, -.32), (.76, -.3), (.84, -.05), (.72, .14))]).buffer(r*.13)
    return unary_union([glad_lijn([p for p in P(*blad).exterior.coords[:-1]], 3), zij(1), zij(-1), P((-.42, .2), (.42, .2), (.42, .36), (-.42, .36)), P((-.1, .3), (.1, .3), (.24, .7), (0, .95), (-.24, .7))])


def fig_9(g):
    h = Hoek(361.9, 1114.2, 1, -1, 284.4, 246.8, [0, 14.8, 23, 28.2, 47.5, 52.5, 59.9, 70], [0, 14.8, 22.6, 27.9, 47.5, 52.6, 60.2, 70]); s = 27.7; U, V = h.U, h.V
    h.rij(0, 1, BL, s); h.rij(6, 7, ZW, s)
    h.leg([kader_57(h, 1, 6, 2, 5)], BR); h.leg([kader_57(h, 2, 5, 3, 4)], RO); h.leg(h.b(U[3], V[3], U[4], V[4]), WI); a = (U[3]+U[4])/2; b = (V[3]+V[4])/2; h.leg(h.p([(a, V[3]), (U[4], b), (a, V[4]), (U[3], b)]), ZW)
    for zak in (lambda u0, v0, u1, v1: h.b(u0, v0, u1, v1), lambda u0, v0, u1, v1: h.b(v0, u0, v1, u1)):
        e = 5.4
        for i, m, o in ((1, BR, 0), (5, BR, 0), (2, RO, e), (4, RO, e)): h.leg([zak(u0, U[i], u1, U[i+1]) for u0, u1 in vakken_(U[6]+o, s, U[6]+(o if o else 0), h.w)], m)
        h.leg(zak(U[6], U[2], U[6]+e, U[5]), RO); h.leg(zak(U[6]+e, U[3], h.w, U[4]), WI)
    m0 = (U[3]+U[4])/2; t = 10.15
    for k in range(24):
        u = U[6]+5.4+t*k; q = [(u, m0), (u+t, U[3]), (u+t, U[4])]; h.leg([w for z in (q, [(b, a) for a, b in q]) for w in sluit([h.p(z)], h.b(0, 0, h.w, h.h))], ZW)
    # veld: vakken van negen tegels tussen zwarte banden
    f = h.veld(); X, Y, L, M, r = 481.9, 995.1, 50.2, 49.2, 7.1; klein = []
    for i in range(-3, 5):
        for j in range(-4, 3):
            x, y = X+L*i, Y+M*j; A, B = (L-r)/3, (M-r)/3
            if (i+j) % 2: h.leg(sluit([ruit_(x, y, r)], f), WI); klein.append((x, y)); h.leg(sluit([Polygon([(x+r, y), (x, y+t*r), (x+L-r, y+t*M), (x+L, y+t*(M-r))]) for t in (-1, 1)], f), ZW); continue
            for p in (-1, 0, 1):
                for q in (-1, 0, 1): h.leg(sluit([ruit_(x+A*(p+q), y+B*(p-q), A, B)], f), WI if p == q == 0 else RO if p and q else GE)
    h.S = [z for z in h.S if z[0]]; h.klaar(g)
    glad(g, lambda: [leg(g, q, m, .12, .12, 0) for i in range(-3, 5) for j in range(-4, 3) if (i+j) % 2 == 0 for q, m in [(w, ZW) for w in sluit([lelie(X+L*i, Y+M*j, 10.4)], f)]]+[leg(g, w, m, .12, .12, 0) for x, y in klein for q, m in ((ring_57(x, y, 2.4, 3.7), ZW), (rozet_57(x, y, 1.9, 6, .3, 12), ZW)) for w in sluit(q if isinstance(q, list) else [q], f)])


def ring_57(x, y, r0, r1): return cirkel(x, y, r1).difference(cirkel(x, y, r0))


def kader_57(h, i, j, k, l): return h.b(h.U[i], h.V[i], h.U[j], h.V[j]).difference(h.b(h.U[k], h.V[k], h.U[l], h.V[l]))


def fig_10(g):
    h = Hoek(891.8, 868.3, -1, 1, 205.6, 202, [0, 10, 15, 24.5, 39.2, 48.8, 53.6, 58.7], [0, 9.6, 14.1, 23.7, 38.2, 47.4, 52.4, 57.3]); s = 28.9; U, V = h.U, h.V
    h.el(0, 1, BR); h.el(6, 7, BR); a, b = U[6], V[6]; t = V[6]+9.2
    for i, m in ((1, ZW), (5, ZW)): h.leg([h.b(U[i], V[1], U[i+1], b), h.b(U[2], V[i], U[5], V[i+1])], m); h.leg([h.b(u0, V[i], u1, V[i+1]) for u0, u1 in vakken_(a+29, s, a, h.w)]+[h.b(U[i], v0, U[i+1], v1) for v0, v1 in vakken_(b+29.6, s, b, h.h)], m)
    # hoekvak van negen
    for i in (2, 3, 4):
        for j in (2, 3, 4): h.leg(h.b(U[i], V[j], U[i+1], V[j+1]), WI if i == j == 3 else RO if (i+j) % 2 == 0 else GE)
    q = lambda u, w, r, k=1.: h.p([(u-r, w), (u, w-r*k), (u+r, w), (u, w+r*k)]); mu, mv = (U[3]+U[4])/2, (V[3]+V[4])/2; h.leg(q(mu, mv, 7.35, .985), ZW)
    # armen
    h.leg([h.b(a, V[2], a+9.2, V[3]), h.b(a, V[4], a+9.2, V[5]), h.b(U[2], b, U[3], t), h.b(U[4], b, U[5], t)], RO); h.leg([h.b(a, V[3], a+9.2, V[4]), h.b(U[3], b, U[4], t)], GE)
    for i in (2, 4): h.leg([h.b(u0, V[i], u1, V[i+1]) for u0, u1 in vakken_(a+9.2, s, a+9.2, h.w)]+[h.b(U[i], v0, U[i+1], v1) for v0, v1 in vakken_(t, s, t, h.h)], GE)
    h.leg([h.b(a+9.2, V[3], h.w, V[4]), h.b(U[3], t, U[4], h.h)], WI)
    for k in range(11): h.leg(sluit([q(a+9.2+7.3+14.55*k, mv, 7.27, .99), q(mu, t+7.3+14.55*k, 7.27)], h.b(a, b*0+V[3], h.w, V[4]).union(h.b(U[3], t, U[4], h.h))), RO)
    f = h.veld(); X, Y, P, Q, r = 690.8, 925.6, 28.5, 28.1, 6.7
    for i in range(-1, 7):
        for j in range(-1, 7): x, y = X+P*i, Y+Q*j; h.leg(sluit([box(x, y, x+P, y+Q)], f), WI)
    h.leg([w for i in range(-1, 7) for j in range(-1, 7) for w in sluit([ruit_(X+P*i, Y+Q*j, r)], f)], BL); h.klaar(g)



# ---- 11: een tableau van stukken om een gesneden hart ----
def tongen_11(g, vak, been, u=14.14):
    """Rand met het ingeperste tandlijstje; been 0 ligt, 1 staat."""
    x0, y0, x1, y1 = vak; d, p0, p1 = (y1-y0, x0, x1) if been == 0 else (x1-x0, y0, y1); t = u/4
    for a, _ in vakken_(p0, u, p0, p1):
        P = lambda *z: Polygon([(a+p, y0+q) if been == 0 else (x0+q, a+p) for p, q in z]); W = [P((0, q*d), (u, q*d), (u, r*d), (0, r*d)) for q, r in ((.06, .14), (.84, .92))]
        for k in range(4): c = (k+.5)*t; r = .3*t; W.append(P((c-r, .24*d), (c+r, .24*d), (c+r, .6*d), (c+.6*r, .68*d), (c, .74*d), (c-.6*r, .68*d), (c-r, .6*d)))
        tegel(g, P((0, 0), (u, 0), (u, d), (0, d)), BR, [(W, GE)])


def fig_11(g):
    x0, y0, B = 107.3, 1267.9, 208.2; S = []; u = 6.786; c = 14.14; K = 47.5; M = (x0+B/2, y0+B/2)
    R = lambda a, b, p, q: box(x0+a, y0+b, x0+p, y0+q); D = [u*k for k in range(8)]; V = lambda i, j, w=1, h=1: R(D[i], D[j], D[i+w], D[j+h])
    for hk in range(4):
        zet = lambda L, m: S.append(([rotate(q, 90*hk, M) for q in L], m))
        # rand, grote vierkanten en de twee rijen eronder
        zet([V(0, 0)], ZW); zet([V(1, 0, 2), V(3, 0, 2), V(5, 0, 2)]+[R(K+c*k, 0, K+c*(k+1), u) for k in range(8)]+[R(B-D[7]+D[k], 0, B-D[7]+D[k+2], u) for k in (0, 2, 4)], RO)
        n = (B-2*D[6])/9; Q = [R(D[6]+n*k, D[1], D[6]+n*(k+1), D[3]) for k in range(9)]; zet(Q[::2], BL); zet(Q[1::2], WI)
        zet([R(K+c*k, D[3], K+c*(k+1), D[4]) for k in range(8)], GE); zet([R(K+c*k, D[6], K+c*(k+1), K) for k in range(8)], GE)
        # hoek van zeven hokjes
        zet([V(i, j) for i, j in ((1, 1), (3, 1), (5, 1), (1, 3), (5, 3), (1, 5), (5, 5), (6, 4), (6, 6), (2, 5), (3, 6))], WI); zet([V(i, j) for i, j in ((2, 1), (4, 1), (1, 2), (5, 2), (1, 4), (5, 4), (6, 3), (6, 5))], ZW); zet([V(3, 5, 2), V(4, 6, 2)], RO)
        v = V(2, 2, 3, 3); m = v.centroid.coords[0]; zet([v], GE); zet([rotate(box(m[0]-1.03*u, m[1]-1.03*u, m[0]+.5*u, m[1]-.5*u), 45+90*k, m) for k in range(4)], RO); zet([ruit_(*m, u*.707)], ZW)
    # het veld van zestien bij zestien hokjes, per kwart
    e = (B-2*K)/16; kw = ['HHHHHHaa', 'HWWWHHaa', 'HWRWHWWz', 'HWWWWWzz', 'HHHWzzzz', 'HHWWzzzz', 'aaWzzzzz', 'aazzzzzz']; q = lambda *p: Polygon([(M[0]+e*a, M[1]+e*b) for a, b in p])
    for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        T = lambda L: [scale(w, a, b, origin=M) for w in L]
        for k, m in (('H', BL), ('W', WI), ('R', RO), ('a', BL)): S.append((T([q((i-8, j-8), (i-7, j-8), (i-7, j-7), (i-8, j-7)) for j, r in enumerate(kw) for i, z in enumerate(r) if z == k]), m))
        S.append((T([q((-3.8, -2.12), (-2.12, -3.8), (-2.12, -2.12))]), WI))
    for k in range(4):
        w = lambda *p: rotate(q(*p), 90*k, M); boog = lambda r: w(*[(r*math.cos(t), -6-r*math.sin(t)) for t in (math.pi*n/24 for n in range(25))])
        S += [([boog(2).intersection(w((-3, -9), (0, -9), (0, -5), (-3, -5))), boog(2).intersection(w((0, -9), (3, -9), (3, -5), (0, -5)))], WI), (boog(1.06), ZW), (w((0, -5.78), (.22, -5.12), (.88, -4.9), (.22, -4.68), (0, -4.02), (-.22, -4.68), (-.88, -4.9), (-.22, -5.12)), GE), (w((-.42, -5.32), (.42, -5.32), (.42, -4.48), (-.42, -4.48)), WI)]
        S += [(w((0, -3.9), (.95, -3), (-.95, -3)), GE), (w((.95, -3), (-.95, -3), (0, -2)), RO), ([w((-2, -2), (0, -2), (-1, -3)), w((2, -2), (0, -2), (1, -3))], BL), (w((-1, -1), (1, -1), (0, -2)), WI), ([w((-1, -2), (0, -2), (-1, -1)), w((0, -2), (1, -2), (1, -1))], RO), (w((-2, -2), (-1, -2), (-2, -1)), GE), (w((-1, -2), (-1, -1), (-2, -1)), WI)]
    S.append((ruit_(*M, .88*e), WI)); v = R(0, 0, B, B); f = R(K, K, B-K, B-K); T = [R(K, D[4], B-K, D[6]), R(K, B-D[6], B-K, B-D[4]), R(D[4], K, D[6], B-K), R(B-D[6], K, B-D[4], B-K)]
    bed(g, v); inleg(g, v.difference(unary_union([f, *T])), None, S); inleg(g, f, ZW, S)
    for k, t in enumerate(T): tongen_11(g, t.bounds, k//2, c)


# ---- 12: ruiten en een gevlochten band ----
def vlecht_12(P, L, f):
    """Gevlochten band van stroken in drie kleuren; P(a, b) zet (dwars, langs) om, a = 0 is het midden."""
    S = []
    for k in range(-2, math.ceil(L/17.95)+2):
        for s, d, kl in ((1, 14.6, (WI, GE, RO)), (-1, 23.55, (RO, WI, GE))):
            c = d+17.95*k; S.append((sluit([Polygon([P(s*a, c-b) for a, b in ((-14.2, -12.5), (3.2, 4.6), (-4.5, 12.3), (-21.9, -4.8))])], f), kl[k % 3]))
    return S


def fig_12(g):
    x0, y0, x1, y1 = 362.1, 1259.6, 614.8, 1475.6; t = 71.8; X, Y = 434.8, 1403.2; U = [0, 5.9, 8.4, 12.9, 59.9, 64.8, 67.4, 72.7]; mid = (U[3]+U[4])/2; bed(g, box(x0, y0, x1, y1))
    for i in range(3):
        for j in range(2):                                                               # tegels met zandlopers
            v = box(X+t*i, Y-t*(j+1), min(x1, X+t*(i+1)), Y-t*j); cx, cy = X+t*(i+.5), Y-t*(j+.5); h = t/2; tegel(g, v, WI, [([Polygon([(cx-h, cy+s*h), (cx+h, cy+s*h), (cx, cy)]) for s in (1, -1)], GE)])
    for L, P in ((x1-X, lambda a, b: (X+b, y1-mid-a)), (Y-y0, lambda a, b: (x0+mid+a, Y-b))):
        Q = lambda u0, u1, b0, b1: Polygon([P(u0-mid, b0), P(u1-mid, b0), P(u1-mid, b1), P(u0-mid, b1)]); f = Q(U[3], U[4], .9, L); B = [([Q(U[1], U[2], 0, L), Q(U[5], U[6], 0, L)], RO), (f, ZW)]+vlecht_12(P, L, f)
        for k in range(math.ceil(L/t)): tegel(g, Q(0, U[7], t*k, min(L, t*(k+1))), WI, B)
    # hoektegel: twee vervlochten ramen
    h = lambda a, b: box(x0+a, y1-b, x0+b, y1-a); cx, cy = x0+mid+.05, y1-mid; q = lambda p, r: rotate(box(cx-p, cy-r, cx+p, cy+r), 45, (cx, cy)); w = math.sqrt(.5)/14; a = 150/14
    A = q(415*w, 200*w).difference(q(318*w, 103*w)); C = q(200*w, 415*w).difference(q(103*w, 318*w))
    if A.intersection(Point(cx+212/14, cy-212/14).buffer(1.5)).is_empty: A, C = C, A
    onder = lambda D, E, p: D.difference(unary_union([E.buffer(.55, join_style=2).intersection(ruit_(*c, 1.5*a)) for c in p]))
    tegel(g, h(0, U[7]), WI, [(h(U[1], U[6]).difference(h(U[2], U[5])), RO), (h(U[3], U[4]), ZW), (onder(A, C, ((cx-a, cy), (cx+a, cy))), GE), (onder(C, A, ((cx, cy-a), (cx, cy+a))), WI)])


# ---- 13: bloemtegels met een meanderrand ----
def bloem_13(x, y):
    P = []
    for k in range(8):
        for r, a in ((22.6, -22), (25.2, -16), (26.3, -8), (29.4, 0), (26.3, 8), (25.2, 16)): h = math.radians(45*k+a); P.append((x+r*math.sin(h), y-r*math.cos(h)))
    return Polygon(P).difference(unary_union([rotate(box(x-1.15, y-40, x+1.15, y-11.6), 45*k+22.5, (x, y)) for k in range(8)]+[cirkel(x, y, 7.2)]))


def fig_13(g):
    x0, y0, x1, y1 = 689.6, 1261.5, 945.2, 1478.4; t = 72.6; X, Y = x0+t, y1-t; v = box(x0, y0, x1, y1); bed(g, v); h = lambda u0, v0, u1, v1: box(x0+u0, y1-v1, x0+u1, y1-v0); W, H = x1-x0, y1-y0
    for i in range(3):
        for j in range(2): x, y = X+t*(i+.5), Y-t*(j+.5); tegel(g, box(x-t/2, y-t/2, x+t/2, y+t/2).intersection(v), BL, [(bloem_13(x, y), WI)])
    D = d0, d1, d2, d3 = 19.8, 28.2, 36.4, 44.6; hk = lambda a, b: h(a, a, W, b).union(h(a, a, b, H)); S = [(hk(12.8, 18.4), BR), (hk(18.4, 52), ZW), (hk(52, 56), BR), (hk(56, 59.6), GE)]
    m = [(-4.8, d3), (-4.8, d2), (-28, d2), (-28, d1)]                                   # de meander: (langs vanaf de voeg, diepte)
    for k in range(4): m += [(a+t*k, b) for a, b in ((32, d1), (32, d2), (4.8, d2), (4.8, d3), (68.4, d3), (68.4, d2), (41, d2), (41, d1))]
    arm = [(d3, d3)]+[(t+a, b) for a, b in m]; lijn = lambda P: LineString([(x0+a, y1-b) for a, b in P]).buffer(1.1, cap_style=2, join_style=2)
    S.append(([lijn(arm), lijn([(b, a) for a, b in arm]), lijn([(d0, H), (d0, d2), (d1, d2), (d1, d0), (d0, d0), (d0, d1), (d2, d1), (d2, d0), (W, d0)])], GE))
    for i in range(4): tegel(g, h(t*i, 0, min(W, t*(i+1)), t), WI, S)
    for j in (1, 2): tegel(g, h(0, t*j, t, min(H, t*(j+1))), WI, S)


# ---- a tot en met f: randen ----
def fig_b(g):
    """Rand met een krullende tak; de middelste tegel ligt omgekeerd."""
    x0, y0, x1, y1 = 719.4, 805.2, 869.2, 854.4; t = (x1-x0)/3; ym = (y0+y1)/2; bed(g, box(x0, y0, x1, y1)); P = lambda *p: [(a/9-7.4, b/9+800-ym) for a, b in p]
    blad_ = [P((325, 350), (312, 262), (262, 200), (185, 178), (193, 230), (228, 272), (285, 282)), P((336, 352), (326, 262), (292, 200), (304, 153), (342, 152), (380, 192), (384, 262)), P((352, 353), (392, 272), (396, 202), (432, 142), (502, 114), (503, 182), (470, 242)), P((362, 366), (430, 320), (480, 345), (513, 408), (470, 412), (418, 394))]
    knop = P((292, 412), (338, 380), (384, 386), (386, 424), (350, 438), (312, 424)); c = P((235, 268))[0]
    krul = LineString(glad_lijn(P((322, 345), (296, 296), (240, 284), (200, 312), (200, 352), (232, 380), (262, 366), (256, 344)), 5).exterior.coords[:36]).buffer(1.5); steel = [LineString(P(*p)).buffer(1.6) for p in (((488, 232), (520, 282)), ((67, 300), (92, 252)))]
    for k in range(3):
        T = lambda *L: [scale(translate(q, x0+t*k, ym), 1, 1 if k % 2 == 0 else -1, origin=(0, ym)) for q in L]
        tegel(g, box(x0+t*k, y0, x0+t*(k+1), y1), BL, [(T(unary_union([*steel, sec(c, 15.6, 18.7, 40, -200)])), WI), (T(sec(c, 13.7, 14.8, 38, -196)), ZW), (T(krul), GE), (T(glad_lijn(knop, 4)), RO), (T(*(glad_lijn(q, 4) for q in blad_)), GE), ([box(x0, y0, x1, y0+5.1), box(x0, y1-5.1, x1, y1)], BR)])


def fig_c(g):
    x0, y0, x1, y1 = 107.8, 1147., 362., 1231.4; v = box(x0, y0, x1, y1); t = 84.5; ym = y0+42.4; X = [150.1+t*k for k in range(3)]; bed(g, v)
    vak = [(x, ym) for x in X]+[(X[2], ym+t)]; rond = [(X[0]-t/2, ym, 1)]+[(x+t/2, ym, 1) for x in X[:2]]+[(X[2], ym+t/2, 0)]
    laag = lambda h, r, n=0, d=0: unary_union([box(x-h, y-h, x+h, y+h) for x, y in vak]+([cirkel(x, y, r) for x, y, _ in rond] if r else [box(x-n, y-d, x+n, y+d) if s else box(x-d, y-n, x+d, y+n) for x, y, s in rond]))
    S = [(laag(38.1, 0, 5, 30.4), GE), (laag(33.4, 26.7), BL), (laag(28.4, 22), WI)]+[(cirkel(x, y, r), m) for x, y, _ in rond for r, m in ((14.3, ZW), (8.9, RO))]
    for x, y in vak: S += [(box(x-r, y-r, x+r, y+r), m) for r, m in ((19.5, ZW), (15.5, GE))]+[(ruit_(x, y, 12.9), RO)]
    tegel(g, v, BR, S)


def fig_d(g):
    x0, y0, x1, y1 = 398.8, 1147., 653., 1231.2; J = [x0, 483.2, 569.3, x1]; Y = [y0, y0+7.6, y0+15.2, y0+22.8, 1207.7, 1215.4, 1222.9, y1]; e = (Y[4]-Y[3])/5; a = 7.57; S = []; bed(g, box(x0, y0, x1, y1))
    for k in range(-1, 6): x = 407.2+45.5*k; q = lambda i, j, w, h: box(x+a*i, Y[3]+e*j, x+a*(i+w), Y[3]+e*(j+h)); S += [(q(0, -.01, 1, 4.01).union(q(0, 3, 3, 1)), GE), (q(4, 1, 1, 4.01).union(q(2, 1, 3, 1)), BL)]
    S += [(box(x0, Y[i], x1, Y[i+1]), m) for i, m in ((0, ZW), (1, RO), (2, GE), (4, BL), (5, RO), (6, ZW))]
    for a0, a1 in zip(J, J[1:]): tegel(g, box(a0, y0, a1, y1), WI, S)


def fig_e(g):
    x0, y0, x1, y1 = 702.5, 1091.9, 876.9, 1178.6; ym = (y0+y1)/2; J = [x0, 789.9, x1]; bed(g, box(x0, y0, x1, y1)); S = [([box(x0, a, x1, b) for a, b in ((y0, y0+3.7), (y1-3.7, y1))], ZW), ([box(x0, a, x1, b) for a, b in ((y0+3.7, y0+6.6), (y1-6.6, y1-3.7))], GE)]
    for x in J:                                                                          # zwikken met een tulp
        S.append((box(x-32, y0+6.6, x+32, y1-6.6).difference(unary_union([cirkel(x+s*43.5, ym, 39) for s in (1, -1)])).difference(box(x-40, ym-6.4, x+40, ym+6.4)), ZW))
        S.append(([glad_lijn([(x+a, ym+s*b) for a, b in ((0, -32.5), (2.6, -26.5), (8.6, -27.8), (6.2, -19), (4.4, -9), (0, -8), (-4.4, -9), (-6.2, -19), (-8.6, -27.8), (-2.6, -26.5))], 3) for s in (1, -1)], GE)); S += [(cirkel(x, ym, 3.3), WI), (cirkel(x, ym, 1.5), ZW)]
    for x in (746.6, 833.4):
        kr = lambda q: [rotate(q, 45*k, (x, ym)) for k in range(8)]; blad_ = glad_lijn([(x+a, ym-b) for a, b in ((0, 30), (4.2, 27.4), (8.4, 24.8), (7, 17), (3, 9.6), (0, 8.8), (-3, 9.6), (-7, 17), (-8.4, 24.8), (-4.2, 27.4))], 4)
        S += [(cirkel(x, ym, 36), WI), (cirkel(x, ym, 32.6), RO), (kr(blad_), WI), (kr(scale(cirkel(x, ym-6, 1.6), .7, 1.1)), GE), (cirkel(x, ym, 2.6), WI)]
    for a, b in zip(J, J[1:]): tegel(g, box(a, y0, b, y1), BL, S)


def fig_f(g):
    x0, y0, x1, y1 = 689.4, 1195.6, 950.1, 1254.2; ym = 1224.9; t = 43.45; J = [x0+86.9*k for k in range(4)]; bed(g, box(x0, y0, x1, y1))
    S = [([box(x0, a, x1, b) for a, b in ((y0, y0+3), (y1-3, y1))], BR), ([box(x0, a, x1, b) for a, b in ((y0+3, y0+6.6), (y1-6.6, y1-3))], GE)]
    spruit = [(-19, -20), (-16.2, -19.6), (-14, -16.9), (-11.4, -19.4), (-7.4, -19.4), (-11, -16), (-13.6, -11.2), (-16.6, -10), (-19.4, -11.6), (-16.6, -13.4), (-15.4, -15.2), (-16.6, -17.4)]
    for k in range(-1, 7):
        x = 711.1+t*k; e = t/2; golf = unary_union([sec((x, ym), 12.3, 15.2, -68, 90.5), sec((x+e, ym), 5.7, 9., 270, 125)]); S.append(([golf, rotate(golf, 180, (x, ym))], WI))
        S += [([glad_lijn([(x+a*p, ym+b*q) for p, q in spruit], 3) for a in (1, -1) for b in (1, -1)], GE), (Polygon([(x+(8.1+.75*math.cos(9*h))*math.sin(h), ym-(8.1+.75*math.cos(9*h))*math.cos(h)) for h in (math.radians(4*n) for n in range(90))]), GE), (cirkel(x, ym, 4), ZW), (cirkel(x, ym, 2.6), WI), (cirkel(x+e, ym, 3.2), GE)]
    for a, b in zip(J, J[1:]): tegel(g, box(a, y0, b, y1), RO, S)


# ---- 15 tot en met 20: vier tegels vormen een motief ----
def vier(g, X, Y, grond, S):
    """Leg tegels met de voegen op de lijnen X en Y."""
    bed(g, box(X[0], Y[0], X[-1], Y[-1])); [tegel(g, box(a, c, b, d), grond, S) for a, b in zip(X, X[1:]) for c, d in zip(Y, Y[1:])]


class Motief:
    """Tekent een motief om een hart: punten in tekenmaat, vier keer rondgezet; schuin draait een kwartslag half."""
    def __init__(s, cx, cy, e): s.c, s.e, s.S = (cx, cy), e, []

    def pt(s, p): return [(s.c[0]+a*s.e, s.c[1]+b*s.e) for a, b in p]

    def k(s, *p, n=3): return glad_lijn(s.pt(p), n)

    def lijn(s, b, *p): return LineString(s.pt(p)).buffer(b*s.e)

    def paar(s, *p, n=3): return [s.k(*[(d*a, b) for a, b in p], n=n) for d in (1, -1)]

    def om(s, *p, n=3, heel=0):
        """Blad in plaatmaat rechts van de diagonaal, met zijn spiegelbeeld; heel=1 maakt er een vorm van."""
        m = [(-b, -a) for a, b in p[::-1]]; f = lambda q: glad_lijn([(s.c[0]+a, s.c[1]+b) for a, b in q], n)
        return [f([*p, *m])] if heel else [f(p), f(m)]

    def ringen(s, *rm): s.S += [(cirkel(*s.c, r*s.e), m) for r, m in rm]

    def vier(s, m, *q, schuin=0): s.S.append(([w for z in q for w in kwart4(rotate(z, 45*schuin, s.c), s.c)], m))


def fig_15(g):
    S = []
    for cx in (953.1, 1055.6):
        z = Motief(cx, 863.6, 1/6.2); e = z.e; c = z.c; z.ringen((311, GE), (299, ZW), (277, GE), (212, ZW), (204, GE), (192, ZW))
        z.S.append(([rotate(ruit_(cx, c[1]-244*e, (6.5 if n % 2 else 11)*e, (13 if n % 2 else 7)*e), 360*n/64, c) for n in range(64)], ZW)); z.S.append(([rotate(ruit_(cx, c[1]-244*e, 3.4*e, 7.5*e), 360*n/64, c) for n in range(1, 64, 2)], WI))
        # balken overhoeks met een lelie op de hoek
        balk_ = lambda w, r, l=402: unary_union(kwart4(rotate(box(cx-w, c[1]-l*e, cx+w, c[1]), 45, c), c)+[cirkel(*c, r)])
        z.S += [(balk_(w, r), m) for w, r, m in ((4.2, 12.2, ZW), (3.5, 11.6, GE), (2.5, 10.6, ZW), (1.8, 9.9, GE))]
        z.vier(ZW, *z.om((50.6, -50.6), (50.4, -36), (42.5, -37), (38.6, -38.6), heel=1, n=1)); z.vier(GE, *z.om((49.2, -49.2), (48.9, -46), (46.9, -43), (48.9, -40), (48.2, -37.4), (46, -39.4), (43, -39.9), (39.6, -38), (37.6, -36), heel=1))
        z.vier(GE, *z.om((40.3, -36.1), (43, -36.4), (46.3, -35.4), (48.8, -32.5), (49.3, -29), (47.8, -26), (45.3, -25.2), (46.8, -27.6), (45.6, -29.8), (44.7, -32.8), (42.9, -34.6), (40.3, -34.9)))
        z.vier(WI, *(scale(unary_union([glad_lijn([(cx+a, c[1]+b) for a, b in ((.6, -16.9), (2, -19.4), (5, -21), (9, -23), (13, -26.3), (14.8, -23.5), (14, -21), (11.5, -20.3), (11, -18.2), (8.7, -17.4), (8.2, -15.2), (6.3, -14.4), (4.4, -15.6), (2.5, -15))], 3), LineString([(cx+a, c[1]+b) for a, b in ((7.2, -15), (7.3, -13.4), (6.3, -12.3), (4.9, -11.9), (3.5, -12.5), (3, -13.7))]).buffer(.6)]), d, 1, origin=c) for d in (1, -1)), Polygon(z.pt([(0, -186), (18, -160), (0, -136), (-18, -160)]))); z.vier(ZW, Polygon(z.pt([(0, -172), (7, -160), (0, -149), (-7, -160)])))
        z.ringen((36, ZW), (28, WI), (16, ZW), (8, GE)); S += z.S
    vier(g, [902, 953.1, 1004.3, 1055.6], [812.9, 863.6, 914.3], ZW, S)


def fig_16(g):
    S = []
    for cx in (953.4, 1055.8):
        z = Motief(cx, 991.3, 1/6.2); z.ringen((311, GE), (283, ZW), (271, WI), (262, ZW), (253, BL))
        # per kwart een lelie: twee bladen langs de ring, twee krullen en het middenblad
        z.vier(GE, *z.om((16, -14), (20, -14.4), (22.8, -14.9), (26, -13.6), (28.5, -11.6), (29.6, -9), (28.1, -6.2), (30.2, -5.4), (31.5, -3.4), (33.5, -2), (35.4, -2.9), (36.5, -1.8), (39.6, -2.6), (38, -5), (37.2, -9), (36.3, -12.6), (34.4, -16), (31.5, -18.1), (28, -19.1), (25, -19.3), (21, -17.5)))
        z.vier(WI, *z.om((26.9, -8.8), (26.6, -5.9), (24.8, -3.7), (22.2, -2.7), (19.8, -3.1), (18.4, -4.6), (20.4, -5), (20.8, -6.9), (19.6, -9), (17.5, -10), (15.3, -9.6), (15.9, -7.6), (15.2, -6), (13.3, -5.4), (11.6, -6), (10.6, -7.6), (10, -6.2), (8.8, -8.8), (11, -11), (14.5, -12.6), (18, -13.4), (22, -13), (25, -11.6)))
        lob = z.om((10.4, -10.4), (14, -12.4), (16.6, -14.9), (21, -17.6), (25.4, -19.6), (27.6, -22), (28.4, -24.6), (28.3, -28.3), heel=1)[0]; z.vier(ZW, lob.buffer(.5)); z.vier(WI, lob); z.vier(RO, *z.om((12.6, -11.6), (15.5, -14.2), (13.2, -13.2), heel=1))
        z.ringen((58, GE), (48, ZW), (38, WI), (19, RO))
        # hoeken: een kleine lelie naar het midden
        z.vier(GE, *z.om((37, -35.7), (38.6, -37), (41, -37.9), (43, -37.1), (43.7, -35), (42.3, -33.4), (40.2, -33), (41.6, -31.2), (43.6, -31), (43.6, -29.2), (44.4, -27.6), (46.3, -26.8), (46, -25), (49, -24.2), (49.7, -30), (49.6, -36.6), (47.6, -38.8), (45, -39.9), (41.8, -39.2), (39, -38.4))); hl = z.om((37.6, -37.6), (42.5, -40), (45.5, -41.6), (47.6, -43.2), (48.8, -45.6), (49.2, -49.2), heel=1)[0]; z.vier(ZW, hl.buffer(.5)); z.vier(WI, hl); S += z.S
    vier(g, [902.5, 953.4, 1004.6, 1055.8], [941.2, 991.3, 1041.5], RO, S)


def fig_17(g):
    S = []; y0, y1 = 1068.7, 1170.
    for cx, b in ((953.8, 51.5), (1056.7, 51.4)):
        z = Motief(cx, 1119.3, 1/4.3); c = z.c; z.S.append((box(cx-b, y0, cx+b, y1).difference(box(cx-b+2.6, y0+2.6, cx+b-2.6, y1-2.6)), WI)); z.vier(WI, cirkel(cx+24.2, c[1]-24.2, 24.1)); z.vier(RO, cirkel(cx+24.2, c[1]-24.2, 21))
        z.vier(WI, unary_union([*z.om((0, 0), (8, -6.4), (16, -14.4), (20, -18.9), (24, -21.8), (27.5, -23.8), (30, -24.4), (34.3, -22.8), (31, -26.6), (32.4, -28.6), (32.7, -32.7), heel=1, n=2), *z.om((14, -13), (17, -14.2), (19, -15), (22, -16), (24, -15), (25.3, -13), (25, -10.5), (27.2, -11.8), (29.5, -10.6), (31.6, -11.4), (30, -14.8), (30.5, -17.2), (28, -18.2), (25, -18.6), (21.5, -18.2), (18, -16.6))]))
        z.vier(WI, *(glad_lijn([(cx+d*x, c[1]+y) for d in (1, -1) for x, y in P[::d]], 3) for P in (((.1, -38), (2, -41), (5.6, -43.4), (5, -45.4), (3, -46.2), (.1, -46.4)), ((.1, -13.6), (2, -17.4), (5, -17.8), (6.6, -20), (4.4, -19.8), (2.2, -21.4), (1.3, -24), (.1, -26)))))
        z.ringen((14, WI)); z.vier(WI, cirkel(cx, c[1]-29*z.e, 17*z.e)); z.vier(ZW, cirkel(cx, c[1]-29*z.e, 8*z.e)); z.ringen((6, RO)); S += z.S
    vier(g, [903., 953.8, 1005.3, 1056.7], [y0, 1119.3, y1], ZW, S)


def fig_18(g):
    x0, y0, x1, y1 = 956.5, 1200.3, 1058., 1301.5; c = (1007.2, 1250.9); a, b = 50.75, 50.6; S = []; p = .268
    for k in range(4):
        T = lambda *P: Polygon([(c[0]+a*u, c[1]+b*w) for u, w in rotate(Polygon([(q-1, r-1) for q, r in P]), 90*k, (0, 0)).exterior.coords]); S += [([T((0, 0), (1, 0), (1-p, p)), T((0, 1), (1, 1), (p, 1-p))], WI), ([T((1, 0), (1, 1), (1-p, p)), T((0, 0), (0, 1), (p, 1-p))], GE), (T((0, 0), (1-p, p), (1, 1), (p, 1-p)), RO)]
    vier(g, [x0, c[0], x1], [y0, c[1], y1], ZW, S)


def fig_19(g):
    x0, y0, x1, y1 = 957.5, 1372.8, 1061., 1474.7; c = (1009.2, 1423.8); e = 1/5.4; schijf = cirkel(*c, 226*e); hk = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    S = [(ring_57(*c, r0*e, r1*e), m) for r0, r1, m in ((252, 270, WI), (226, 252, ZW), (221, 226, WI))]
    for a in (45, 225, 135, 315): S += [(rotate(box(c[0]-w*e, c[1]-395*e, c[0]+w*e, c[1]), a, c), m) for w, m in ((27, WI), (15, RO))]
    S += [([ring_57(x, y, r0*e, r1*e).intersection(schijf) for x, y in hk], m) for r0, r1, m in ((250, 276, WI), (229, 250, ZW), (222, 229, WI))]
    vier(g, [x0, c[0], x1], [y0, c[1], y1], BR, S)


def fig_20(g):
    z = Motief(339.8, 473.05, 1/12); c, e = z.c, z.e; vk = lambda r: box(c[0]-r*e, c[1]-r*e*1.005, c[0]+r*e, c[1]+r*e*1.005); bed(g, vk(452)); om = lambda P: [(-b, -a) for a, b in P[::-1]]
    half = [(0, -272), (60, -318), (120, -346), (180, -357), (240, -361), (300, -356), (344, -344)]; lob = unary_union(kwart4(Polygon(z.pt([(0, 0), *half, *om(half)])), c)).buffer(.01); blad_ = [(a*12, b*12) for a, b in ((6.2, -4.6), (8.6, -7.2), (5, -9.1), (2.2, -10.6), (.9, -13), (2.6, -15.6), (4.9, -16.2), (5.6, -19.3), (7.5, -21.2), (9.6, -20.6), (11.4, -19.8), (14, -20.9), (18, -22), (21.2, -22.9), (22.4, -22.4))]
    z.S += [(vk(412), ZW), (vk(400), GE), (vk(380), ZW), (lob, GE), (lob.buffer(-26*e), BL)]; z.vier(WI, Polygon(z.pt(om(blad_)[:0:-1][::-1]+blad_)).buffer(0), cirkel(c[0], c[1]-343*e, 36*e)); z.ringen((98, ZW), (92, WI), (66, RO), (38, WI), (22, ZW)); tegel(g, vk(452), WI, z.S)


@blad(B_57, 'Tegelvloeren', (12, 58), 1575, 1)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_a, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9, fig_10, fig_11, fig_12, fig_13, fig_b, fig_c, fig_d, fig_e, fig_f, fig_15, fig_16, fig_17, fig_18, fig_19, fig_20): f(g)
