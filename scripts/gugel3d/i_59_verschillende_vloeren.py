"""Gugel, plaat II.4: verschillende vloeren. Twee baksteenvloeren op hun kant, twee zwart-witte tegelvloeren, zeven randen en acht middeleeuwse tegels, van boven gezien.
De kleuren van h en i (rood op geel) en van k, l en m (lichtgeel op bruingroen) staan in Gugels tekst; de kleuren van de randen a tot en met g zijn een eigen keuze."""
from i_58_baksteenvloeren import *

B_59 = '093L'
STEEN = 16.3


# ---- 1: baksteenvloer met een ster ----
def voegen_(a, b, soort=2, L=STEEN):
    """De voegen van een symmetrische laag van a tot b: 0 een voeg in het midden, 1 een steen in het midden, 2 hele stenen vanuit beide hoeken en het restje in het midden."""
    c, h = (a+b)/2, (b-a)/2
    if soort < 2: R = [(k+.5*soort)*L for k in range(int(h/L)+1) if (k+.5*soort)*L < h-3]; return sorted({a, b, *(c-r for r in R), *(c+r for r in R)})
    n = int(h/L+.08); r = 2*(h-n*L); V = [a+k*L for k in range(n+1)]+[b-k*L for k in range(n+1)]
    if r < 2.6: V = [a+(b-a)*k/(2*n) for k in range(2*n+1)]
    elif r > 1.55*L: V.append(c)
    elif r > 1.25*L: V += [c-r/2+L/2, c+r/2-L/2]
    return sorted(V)


def liggend(xa, xb, ya, yb, m, soort=2, L=STEEN): V = voegen_(xa, xb, soort, L); return [(box(p, ya, q, yb), m) for p, q in zip(V, V[1:]) if q-p > .05]


def staand(xa, xb, ya, yb, m, soort=2, L=STEEN): V = voegen_(ya, yb, soort, L); return [(box(xa, p, xb, q), m) for p, q in zip(V, V[1:]) if q-p > .05]


def vierling(Q, cx, cy, hoog=1):
    """Spiegel een kwart (of met hoog=0 een helft) om het midden; halve stenen op de as worden één steen."""
    U = []
    for q, m in Q:
        a, b, c, d = q.bounds; h = c > cx-.02 and 2*(cx-a) < 21; v = hoog and d > cy-.02 and 2*(cy-b) < 21
        V = [unary_union([q, scale(q, -1, 1, origin=(cx, cy))])] if h else [q, scale(q, -1, 1, origin=(cx, cy))]
        if hoog: V = [unary_union([p, scale(p, 1, -1, origin=(cx, cy))]) for p in V] if v else V+[scale(p, 1, -1, origin=(cx, cy)) for p in V]
        U += [(p, m) for p in V]
    return U


def wig(c, r0, r1, a0, a1, n=3):
    """Een steen in een cirkelvormige laag; hoeken in graden met de klok mee vanaf boven."""
    P = lambda r, a: (c[0]+r*math.sin(math.radians(a)), c[1]-r*math.cos(math.radians(a))); A = [a0+(a1-a0)*k/(n-1) for k in range(n)]; return Polygon([P(r1, a) for a in A]+[P(r0, a) for a in A[::-1]])


def meander_59(R, einde):
    """De stenen van de meander in hokjes: k langs de rand vanaf de hoek, r dwars erop."""
    w = '1,0,2,4 3,1,4,5 4,1,6,2 5,3,7,4'; r = '2,0,4,1 2,1,3,3 2,3,3,5 4,0,6,1 6,0,7,2 5,2,7,3 4,2,5,4 4,4,6,5 6,4,8,5'; U = []
    for n in range(einde+1):
        for s, m in ((w, GEEL), (r, BAK)): U += [(R(a+6+6*n, b, c+6+6*n, d), m) for a, b, c, d in (map(int, t.split(',')) for t in s.split())]
    return U


def fig_1(g):
    x0, y0, cx, cy = 52.2, 107.3, 388.4, 285.6; G, W, Z = BAK, GEEL, ZWART; C = (cx, cy); Q, H = [], []; X, Y = lambda o: x0+o, lambda o: y0+o; x9, y9 = 2*cx-x0, 2*cy-y0
    knip = lambda S: [(q.intersection(box(x0, y0, cx, cy)), m) for q, m in S if q.intersection(box(x0, y0, cx, cy)).area > .3]
    # twee lagen langs de buitenkant, de meander met zijn hoekstuk en de lagen binnen de meander
    Q += knip(liggend(x0, x9, y0, Y(4.6), W, 1)+staand(x0, X(4.7), Y(4.6), y9-4.6, W, 1)+staand(X(4.7), X(9.3), Y(4.6), y9-4.6, W, 0)+liggend(X(9.3), x9-9.3, Y(4.6), Y(9.3), W, 0))
    K = [0, 4.88, 9.76, 14.64, 19.52, 24.4, 28.8, 33.9]; ex, ey = (cx-X(9.3)-33.9)/62.5, (cy-Y(9.3)-33.9)/28.5; px, py = [lambda k, e=e: K[k] if k < 8 else 33.9+(k-7)*e for e in (ex, ey)]
    T = lambda a, b, c, d: box(X(9.3)+px(a), Y(9.3)+K[b], X(9.3)+px(c), Y(9.3)+K[d]); L = lambda a, b, c, d: box(X(9.3)+K[b], Y(9.3)+py(a), X(9.3)+K[d], Y(9.3)+py(c))
    hoek_ = lambda s, m: [(T(*map(int, t.split(','))), m) for t in s.split()]
    Q += hoek_('1,1,5,2 5,1,6,5 2,5,6,6 1,2,2,6 3,3,4,4', W)+hoek_('0,0,2,1 2,0,4,1 4,0,6,1 0,1,1,3 0,3,1,5 0,5,1,7 2,2,4,3 4,2,5,4 3,4,5,5 2,3,3,5 6,0,7,2 6,2,7,4 6,4,8,5', G)
    Q += [(L(a, b, c, d), G) for a, b, c, d in ((6, 1, 7, 3), (6, 3, 7, 5), (7, 4, 8, 5))]
    Q += meander_59(T, 9)+[(T(67, 0, 68, 4), W)]+[(T(68, a, 71, a+1), m) for a, m in ((0, G), (1, W), (2, G))]+[(T(68, 3, 69, 5), G), (T(69, 3, 70, 5), W)]
    Q += meander_59(L, 3)+[(L(31, 0, 32, 4), W), (L(32, 0, 34, 1), G), (L(32, 1, 33, 3), G), (L(32, 3, 33, 5), G), (L(33, 1, 34, 5), W)]+[(L(34, a, 37, a+1), m) for a, m in ((2, G), (3, W), (4, G))]+[(L(34, 0, 35, 2), G), (L(35, 0, 36, 2), W)]
    Q = knip(Q); xa, xb = X(38.1), 231.3; xc = 248.1
    Q += knip(liggend(X(38.1), x9-38.1, Y(33.7), Y(38.1), W, 1)+staand(X(33.7), X(38.1), Y(38.1), y9-38.1, W, 1))
    schijf_ = cirkel(cx, cy, 130)
    for a, b in ((xa, xb), (xc, 2*cx-xc)):                               # om elk vak een rode en een gele laag en een smalle strook
        S = liggend(a, b, Y(38.1), Y(43.2), G, 0)+liggend(a+9.9, b-9.9, Y(43.2), Y(48.1), W, 0)+liggend(a+10.2, b-10.2, Y(48.4), Y(52), W, 0)
        for s, t in ((a, 1), (b, -1)):
            for u0, u1, v, m in ((0, 5.1, 43.2, G), (5.1, 9.9, 43.2, W), (10.2, 13.9, 52, W)): p, q = sorted((s+t*u0, s+t*u1)); S += staand(p, q, Y(v), y9-v, m, 1)
        Q += [(q, m) for q, m in knip(S) if a == xa or q.bounds[2] < 262.4 or q.difference(schijf_).area == q.area] if a == xa else [(q.difference(schijf_), m) for q, m in knip(S) if not q.difference(schijf_).buffer(-.7).is_empty]
    # de smalle strook ertussen: liggende stenen met een vierkant in het midden
    n = 27; h = (cy-11.9-Y(38.1))/n; Q += [(box(xb, Y(38.1)+k*h, xc, Y(38.1)+(k+1)*h), W) for k in range(n)]+[(box(xb, cy-11.9, xc, cy-6.9), G)]
    H += [(q, W) for q in kader(xb, cy-6.9, xc, cy+6.9, 2.5)]+[(q, Z) for q in kader(xb+2.5, cy-4.4, xc-2.5, cy+4.4, 2.3)]+[(box(xb+4.8, cy-2.1, xc-4.8, cy+2.1), W)]
    # het zijvak: ringen van stenen om drie vierkanten
    fx, YT = (xa+xb)/2, Y(52.2); YB = 2*cy-YT; XL, XR = xa+14.3, xb-14.3; S = 56.5; wx, wy = ((XR-XL)-S)/12, (cy-YT-1.5*S)/9; D = S+3*wy
    for i in range(5):
        a, b, c, d = XL+i*wx, YT+i*wy, XR-i*wx, YB-i*wy; H += staand(a, a+wx, b, d, W)+staand(c-wx, c, b, d, W)+liggend(a+wx, c-wx, b, b+wy, W)+liggend(a+wx, c-wx, d-wy, d, W)
    a, c, h = fx-S/2, fx+S/2, wy/2; Y5 = [YT+5*wy, cy-D/2-h, cy-D/2+h, cy+D/2-h, cy+D/2+h, YB-5*wy]
    for p, q in ((0, 1), (2, 3), (4, 5)): H += staand(a-wx, a, Y5[p], Y5[q], W)+staand(c, c+wx, Y5[p], Y5[q], W)
    H += liggend(a, c, Y5[0], Y5[0]+wy, W)+liggend(a, c, Y5[5]-wy, Y5[5], W)
    for p, q in ((1, 2), (3, 4)): H += liggend(a, c, Y5[p]-wy, Y5[p], W)+liggend(a-wx, c+wx, Y5[p], Y5[q], W)+liggend(a, c, Y5[q], Y5[q]+wy, W)
    for yc in (cy-D, cy, cy+D):
        H += [t for s in (-1, 1) for t in liggend(a, c, *sorted((yc+s*28.25, yc+s*23.55)), G)+staand(*sorted((fx+s*28.25, fx+s*23.55)), yc-23.55, yc+23.55, G)]
        for r in (23.55, 18.85, 14.15): H += [t for s in (-1, 1) for t in staand(*sorted((fx+s*r, fx+s*(r-4.7))), yc-r, yc+r, W)+liggend(fx-r+4.7, fx+r-4.7, *sorted((yc+s*r, yc+s*(r-4.7))), W)]
        H += [(q, W) for q in kader(fx-9.45, yc-9.45, fx+9.45, yc+9.45, 1.9)]+[(box(fx-7.55, yc-7.55+k*5.033, fx+7.55, yc-7.55+(k+1)*5.033), G) for k in range(3)]
    # de vier zwikken om de cirkel, elk met een kruisje
    u = 4.7; XL = xc+14.3; B = lambda a, b, c, d: box(XL+a*u, YT+b*u, XL+c*u, YT+d*u); zwik = box(XL, YT, cx, cy).difference(cirkel(cx, cy, 130.4)); V = []
    def loop(k, van, eerst, lig):                                         # een laag vanaf hokje `van`: eerst een steen van opgegeven lengte, dan hele
        a, l = van*u, eerst
        while a < 126: V.append((box(XL+a, YT+k*u, XL+a+l, YT+(k+1)*u) if lig else box(XL+k*u, YT+a, XL+(k+1)*u, YT+a+l), W)); a += l; l = STEEN
    for k, (rv, rl, kv, kl) in enumerate(((1, 12, 0, 4.7), (2, 16.3, 1, 16.3), (6, 14, 6, 14), (5, 16.3, 5, 9), (5, 4.7, 5, 16.3), (6, 9, 6, 16.3), (7, 16.3, 6, 9), (8, 12, 7, 12))): loop(k, rv, rl, 1); loop(k, kv, kl, 0)
    V += [(B(*map(int, t.split(','))), m) for s, m in (('2,2,3,3 5,2,6,3 2,5,3,6 5,5,6,6', Z), ('3,3,5,4 3,4,5,5', G), ('3,2,5,3 2,3,3,5', W)) for t in s.split()]
    Q += [(q.intersection(zwik), m) for q, m in V if q.intersection(zwik).area > 2.5]
    # de cirkel: koppen, staande stenen om en om geel en rood, koppen
    O = [(wig(C, 126.2, 130, 7.5*k, 7.5*(k+1), 5), W) for k in range(48)]+[(wig(C, 118.7, 124.6, 360*k/92, 360*(k+1)/92), W) for k in range(92)]+[(wig(C, 101.3, 106.9, 360*(k+.5)/80, 360*(k+1.5)/80), W) for k in range(80)]
    O += [(wig(C, 106.9, 118.7, 360*(k-.5)/152, 360*(k+.5)/152), G if k % 2 else W) for k in range(152)]
    # de ster: acht gelijke vliegers, elk een achtste slag gedraaid, met een hart van drie bij drie blokken
    R = 98.9; t = 4.68; a = R*math.tan(math.pi/8)/(1+math.tan(math.pi/8)); s = a*2**.5; p = R/2**.5; vl = Polygon([(0, 0), (s, 0), (p, p), (0, s)]).buffer(-.5, join_style=2); hart_ = translate(rotate(box(-14.4, -14.4, 14.4, 14.4), 45, (0, 0)), p, p); vl_ = vl.difference(hart_); E = []
    for i in range(15):
        for lig in (1, 0):
            b = i*t if lig else (i+1)*t; l = 15.7 if lig else 16.1
            while b < p+2: q = box(b, i*t, b+l, (i+1)*t) if lig else box(i*t, b, (i+1)*t, b+l); b += l; l = 16.2; E += [(w, G if i == 1 else W) for w in delen(q.intersection(vl_)) if w.area > 2.2]
    draai_ = lambda q, k: rotate(translate(q, cx-p, cy-p), 45*k, C)
    O += [(draai_(q, k), m) for k in range(8) for q, m in E]; e = 9.6; kr = lambda x, y, z, v, m: (rotate(box(cx+x*e, cy+y*e, cx+z*e, cy+v*e), 45, C), m)
    O += [kr(i-.5, j-.5+f/2, i+.5, j+f/2, G) for i in (-1, 0, 1) for j in (-1, 0, 1) if (i+j) % 2 == 0 for f in (0, 1)]+[kr(-.5, j-.5+f/2, .5, j+f/2, W) for j in (-1, 1) for f in (0, 1)]+[kr(i-.5+f/2, -.5, i+f/2, .5, W) for i in (-1, 1) for f in (0, 1)]
    ster = unary_union([draai_(Polygon([(0, 0), (s, 0), (p, p), (0, s)]).buffer(.5, join_style=2), k) for k in range(8)])
    for k in range(8):                                                    # tussen de punten boogvormige lagen met een rood kruisje
        h = 22.5+45*k; vak = wig(C, 40, R, h-22.4, h+22.4, 15).difference(ster)
        for j in range(8):
            r = R-j*4.7; b = math.degrees(7.75/(r-2.3))
            for n in range(-5, 6): O += [(w, G if (j, n) in ((1, 0), (2, 0), (2, -1)) else W) for w in delen(wig(C, r-4.7, r, h+b*(n-.5*(j % 2)), h+b*(n+1-.5*(j % 2))).intersection(vak)) if w.area > 2.2]
    vloer(g, (x0, y0, x9, y9), vierling(Q, cx, cy)+vierling(H, cx, cy, 0)+O, 18, .95)


# ---- 2: hoek van een baksteenvloer met trapvormige lijnen ----
HART_59 = '-1,-12,h3r -2,-11,h2r 0,-11,v2w 1,-11,h2r -3,-10,h2r -1,-10,v4w 1,-10,v4w 2,-10,h2r -4,-9,v2r -3,-9,v1r -2,-9,v5w 0,-9,h1r 2,-9,v4w 3,-9,h2r -7,-8,h3r -3,-8,v2w 0,-8,h1w 3,-8,v2w 4,-8,h2r 6,-8,h2w -9,-7,h3r -6,-7,v2r -5,-7,h1r -4,-7,h1w 0,-7,v1r 4,-7,h1w 5,-7,h2r 7,-7,v2r 8,-7,h1r -7,-6,v2r -5,-6,h2w -3,-6,h1r -1,-6,h3r 3,-6,v1r 4,-6,h2w 6,-6,h1r -8,-5,v2r -6,-5,h4w -1,-5,v3w 0,-5,v4r 1,-5,v3w 2,-5,h5w 7,-5,h2r -9,-4,v1r -7,-4,h3w -4,-4,v3r -3,-4,h2r 2,-4,h3r 5,-4,h3w 8,-4,h2r -10,-3,h2r -8,-3,h2w -6,-3,v1r -5,-3,h1w -3,-3,v2w -2,-3,h1w 2,-3,h2w 4,-3,v2r 5,-3,h1w 6,-3,h1r 7,-3,h2w 9,-3,h2r -11,-2,h2r -9,-2,h5w -2,-2,h2r 1,-2,v1r 2,-2,v4r 3,-2,v2w 5,-2,h5w 10,-2,h2r -10,-1,v3w -9,-1,h3w -6,-1,v3r -5,-1,h3w -2,-1,v3r -1,-1,h3w 4,-1,h2w 6,-1,v3r 7,-1,h4w -9,0,h1r -8,0,v4w -7,0,h1r -5,0,h3r -1,0,h3w 3,0,h3r 7,0,h1r 8,0,h1w 9,0,h1r -9,1,v2w -7,1,v4w -5,1,h2w -3,1,v2w -1,1,h3w 3,1,h3w 7,1,h4w -11,2,v1r -10,2,v2r -6,2,h1w -5,2,v4w -4,2,v2r -2,2,h4r 2,2,v1r 3,2,v2w 4,2,v2r 5,2,h5w 10,2,h2r -9,3,v2r -6,3,v1r -3,3,h2w -1,3,v2w 0,3,v3r 1,3,h2w 5,3,h1w 6,3,h1r 7,3,h2w 9,3,h2r -8,4,v2r -6,4,v2w -4,4,h3r 1,4,v2w 2,4,h3r 5,4,h3w 8,4,h2r -7,5,v1r -4,5,h4w 2,5,h5w 7,5,h2r -7,6,h2r -5,6,h2w -3,6,v1r -2,6,h1w -1,6,h3r 2,6,h1w 3,6,v1r 4,6,h2w 6,6,h2r -9,7,h2r -7,7,v2r -6,7,h2r -4,7,h4w 0,7,v1r 1,7,h4w 5,7,h2r 7,7,h2r -6,8,h3r -3,8,h6w 3,8,h1w 4,8,h2r 6,8,h2w -4,9,h2r -2,9,h2w 0,9,h1r 1,9,h2w 3,9,h2r -3,10,h2r -1,10,h1w 0,10,v2w 1,10,h1w 2,10,h2r -2,11,h2r 1,11,h2r -1,12,h3r'


def veld_59():
    """Het veld van figuur 2 in hokjes van een halve steen om het midden (i naar rechts, j naar beneden): (i, j, aantal, liggend, kleur)."""
    U, vol = [], set()
    def s_(i, j, n, lig, m):
        c = [(i+k*lig, j+k*(1-lig)) for k in range(n)]; c = [q for q in c if -33 <= q[0] <= 15 and -31 <= q[1] <= 16 and q not in vol]
        if c: vol.update(c); U.append((*c[0], len(c), lig, m))
    def loop(a, b, vast, lig, m, o):
        """Leg a tot en met b vol met stenen van vier hokjes; o is een voeg, een los hokje aan het eind hoort bij de vorige steen."""
        r = [k for k in range(a, b+1) if ((k, vast) if lig else (vast, k)) not in vol]
        while r:
            n = 1
            while n < len(r) and r[n] == r[0]+n and ((r[n]-o) % 4 or n+1 == len(r) and n > 1): n += 1
            s_(r[0], vast, n, 1, m) if lig else s_(vast, r[0], n, 0, m); r = r[n:]
    # de hoek
    for t in '-26,-31,4,0,r -24,-27,4,0,w -27,-22,4,1,w -33,-31,5,1,w -33,-30,5,1,w -28,-31,2,0,r -29,-29,2,1,r -29,-27,2,1,r -27,-29,2,0,r -27,-27,2,0,w -26,-27,2,0,w -29,-25,4,1,r -25,-25,2,0,w -27,-24,2,1,w -25,-23,2,1,r -23,-25,3,0,r -23,-22,2,1,r -22,-23,1,0,w'.split(): a = t.split(','); s_(*map(int, a[:4]), a[4])
    for j in range(-29, 17):                                             # tanden langs de linkerkant en de bovenkant
        k = j % 2; s_(-33, j, 4 if k else 2, 1, 'r' if abs(j) == 1 else 'w'); s_(-29 if k else -31, j, 4, 1, 'r')
    for i in range(-27, 16):
        if i % 2: s_(i, -31, 2, 0, 'r' if abs(i) == 1 else 'w'); s_(i, -29, 4, 0, 'r')
        else: s_(i, -31, 4, 0, 'r')
    for a in (1, -1):                                                    # trappen vanuit de hoeken en vier kruisjes
        for b in (1, -1):
            for k in range(8, 22):
                if k % 2: s_(a*k, min(b*k, b*(k+3)), 4, 0, 'r')
                else: s_(min(a*k, a*(k+3)), b*k, 4, 1, 'r')
        for j, i, n in ((9, -18, 2), (8, -19, 4), (7, -18, 2)): s_(i, a*j, n, 1, 'r')
        for i, j, n in ((9, -19, 2), (8, -20, 4), (7, -19, 2)): s_(a*i, j, n, 0, 'r')
    s_(12, 0, 2, 1, 'r'); grens = {0: 11, 1: 11, 2: 12, 3: 11, 4: 10, 5: 9, 6: 8, 7: 10, 8: 12}; top = {0: 13, 1: 13, 2: 12, 3: 11, 4: 10, 5: 9, 6: 9, 7: 9, 8: 9}
    for j in range(-23, 17):                                             # liggende stenen links en rechts, staande boven en onder
        q = abs(j); k = q % 2; m = 'r' if q == 1 else 'w'; e = grens.get(q, q+1 if k else q+4); kr = -16 if q in (7, 9) else -15 if q == 8 else 0
        if kr: loop(-25 if k else -27, kr-1, j, 1, m, -25 if k else -27); loop(kr, -e, j, 1, m, kr)
        else: loop(-25 if k else -27, -e, j, 1, m, -25 if k else -27)
        loop(10 if j == 0 else 9 if q == 7 else e, 15, j, 1, m, 12 if k else 10)
    for i in range(-24, 16):
        q = abs(i); k = q % 2; m = 'r' if q == 1 else 'w'; e = top.get(q, q+4 if k else q+1); kr = -17 if q in (7, 9) else -16 if q == 8 else 0; o = -25 if k else -27
        if kr: loop(o, kr-1, i, 0, m, o); loop(kr, -e, i, 0, m, kr)
        else: loop(o, -e, i, 0, m, o)
        loop(e, 16, i, 0, m, 10 if k else 12)
    for t in HART_59.split(): a = t.split(','); s_(int(a[0]), int(a[1]), int(a[2][1:-1]), int(a[2][0] == 'h'), a[2][-1])
    return U, vol


def fig_2(g):
    cx, cy, u, h = 937.1, 287., 4.79, 4.78; XI, YI, x1, y1 = cx-33.5*u, cy-31.5*h, cx+15.5*u, cy+16.5*h; S = [(box(cx+(i-.5)*u, cy+(j-.5)*h, cx+(i-.5+(n if lig else 1))*u, cy+(j-.5+(1 if lig else n))*h), KLEUR[m]) for i, j, n, lig, m in veld_59()[0]]
    xb, yb = XI-5.8, YI-5.8; xa, ya = xb-23, yb-23; x0, y0 = xa-5, ya-5; z = Zoom([x0, xa, xb, XI], [y0, ya, yb, YI], x1, y1); S += z.band(0, 'v', x0+19, 'r19', y0+19, 'r19')+z.band(2, 'v', xb+19, 'r19', yb+19, 'r19')
    # de rand: blokken van drie stenen in keperverband, gespiegeld om de diagonaal
    e = 6.22; q_ = lambda p0, p1, q0, q1: Polygon([(xa+(p+q)/2, ya+(p-q)/2) for p, q in ((p0, q0), (p1, q0), (p1, q1), (p0, q1))]); t = 3*e; p0 = 27.05; R = []
    for k in range(-1, 16):
        a = p0+(k+1)*t                                                   # blok k: strepen naar rechtsonder eindigen op a-t, strepen naar linksonder beginnen daar
        if k < 0:
            R += [(q_(-60, a, (n-.5)*e, (n+.5)*e), GEEL if abs(n) == 2 else BAK) for n in range(-2, 3)]; R += [(q_(a+n*e, a+(n+1)*e, -2.5*e, 2.5*e), GEEL if n else BAK) for n in range(3)]
            continue
        for s in (1, -1): R += [(q_(-60, a, *sorted((s*(2.5+3*k+n)*e, s*(3.5+3*k+n)*e))), GEEL if n else BAK) for n in range(3)]
        R += [(q_(a+n*e, a+(n+1)*e, -(5.5+3*k)*e, (5.5+3*k)*e), GEEL if n else BAK) for n in range(3)]
    ring_ = [box(xa, ya, x1, yb), box(xa, yb, xb, y1)]; S += [(w, m) for q, m in R for w in delen(q.intersection(unary_union(ring_))) if w.area > 1.6]
    vloer(g, (x0, y0, x1, y1), S, 18, .95)


# ---- 3 en 4: zwart-witte tegelvloeren ----
def molen(cx, cy, hx, hy, b):
    """Een lijst van vier banden met breedte b, die elkaar om de beurt voorbijsteken."""
    x0, y0, x1, y1 = cx-hx, cy-hy, cx+hx, cy+hy; return [box(x0, y0, x0+b, y1-b), box(x0, y1-b, x1-b, y1), box(x1-b, y0+b, x1, y1), box(x0+b, y0, x1, y0+b)]


def ringstuk(O, I):
    """De stukken tussen twee veelhoeken met evenveel hoekpunten, met een voeg van hoek naar hoek."""
    n = len(O); return [Polygon([O[k], O[(k+1) % n], I[(k+1) % n], I[k]]) for k in range(n)]


def hoeken(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def ruittegels(g, x0, y0, nx, ny, dx, dy, r, grond=ZW, ruit=WI, waar=lambda i, j: True):
    """Vierkante tegels met een ingelegde ruit."""
    for i in range(nx):
        for j in range(ny):
            if waar(i, j): x, y = x0+i*dx, y0+j*dy; tegel(g, box(x, y, x+dx, y+dy), grond, [(ruit_(x+dx/2, y+dy/2, r), ruit)])


def fig_3(g):
    cx, cy = 513.5, 732.5; Q = lambda p: Polygon([(cx+x, cy+y) for x, y in p]); F = (104, 498, 922, 965); bed(g, box(*F)); L = lambda q, m, t=0.: leg(g, q, m, t)
    for q in ringstuk(hoeken(*F), hoeken(cx-391, cy-217.5, cx+391, cy+217.5)): L(q, WI)
    ruittegels(g, cx-391, cy-217.5, 28, 16, 391/14, 217.5/8, 12.6, waar=lambda i, j: i in (0, 27) or j in (0, 15))
    h = 173; dx, dy = 391*13/14, 217.5*7/8                              # witte stroken om het vierkant en de zijvakken
    for s in (-1, 1): L(box(cx-dx, min(cy+s*h, cy+s*dy), cx+dx, max(cy+s*h, cy+s*dy)), WI)
    for s in (-1, 1):
        for a, b in ((h, 195.5), (341.5, dx)): L(box(min(cx+s*a, cx+s*b), cy-h, max(cx+s*a, cx+s*b), cy+h), WI)
        ruittegels(g, cx+s*268.5-73, cy-h, 5, 12, 29.2, 2*h/12, 13.4)
    R = lambda a: [(0, -a), (a, 0), (0, a), (-a, 0)]; ruit = Q(R(173))
    for q in molen(cx, cy, 173, 173, 20):
        for w in delen(q.difference(ruit)): L(w, ZW)
    for q in ringstuk(R(173), R(145)): L(Q(q.exterior.coords[:-1]), ZW)
    for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1)):                    # hoeken: een driehoek met een dambord
        P = lambda p: Q([(a*x, b*y) for x, y in p]); O, I = [(-153, -153), (-20, -153), (-153, -20)], [(-140, -139.5), (-55, -139.5), (-140, -54.5)]; c = 21.25; hok = lambda k, l: P([(-140+x*c, -139.5+y*c) for x, y in ((k, l), (k+1, l), (k+1, l+1), (k, l+1))]).intersection(P(I))
        for q in ringstuk(O, I): L(P(q.exterior.coords[:-1]), WI)
        for k in range(4):
            for l in range(4-k):
                if k+l: L(hok(k, l), WI if k+l == 2 else ZW)
        tegel(g, hok(0, 0), ZW, [(P([(-137, -118.5), (-119, -118.5), (-119, -136.5)]), WI)])
    A = lambda a, b: [(a, -b), (b, -a), (b, a), (a, b), (-a, b), (-b, a), (-b, -a), (-a, -b)]
    for k in range(4):                                                    # de achthoek in de ruit
        T = lambda p: rotate(Q(p), 90*k, (cx, cy)); tegel(g, T([(0, -145), (46.5, -98.5), (36.5, -88.5), (-36.5, -88.5), (-46.5, -98.5)]), WI, [(T([(0, -126), (22.5, -103), (-22.5, -103)]), ZW)])
        L(T([(46.5, -98.5), (98.5, -46.5), (88.5, -36.5), (36.5, -88.5)]), WI); L(T([(-27.5, -69.5), (27.5, -69.5), (48.5, -48.5), (-48.5, -48.5)]), WI)
    for q in ringstuk(A(36.5, 88.5), A(27.5, 69.5)): L(Q(q.exterior.coords[:-1]), ZW)
    for q in molen(cx, cy, 48.5, 48.5, 19): L(q, ZW)
    L(box(cx-29.5, cy-29.5, cx+29.5, cy+29.5), WI)


LELIE_59 = '0,1189.7 2.2,1191.8 3.3,1196.8 7.8,1207.2 8.7,1211.2 8.4,1219.2 5.6,1230.8 4.4,1240.4 7.2,1230.8 11.7,1222.8 16,1219.2 21.8,1217.3 29.8,1217.4 32.4,1218.1 35.4,1220 37.8,1222.5 40.2,1226.2 41.4,1233.8 39.7,1238.2 37.3,1240.8 32.4,1242.9 28.4,1243.1 25.4,1242.4 23.4,1241.3 21.7,1238.8 22.1,1236.8 24.8,1237 26.4,1235.6 26.7,1233.2 24.8,1230.3 23.4,1229.6 19.8,1229.6 17.8,1230.2 15.7,1231.8 11.6,1238.8 9.7,1248.2 10.4,1249 12.8,1249.3 16.4,1252.4 17.1,1253.8 17.2,1256.2 16.4,1258.1 14.4,1259.5 13.4,1261.1 9.8,1261.3 9.2,1261.8 8.9,1262.8 9.4,1265.2 10.6,1267.2 14.2,1269.8 14.7,1270.8 13.8,1271.6 11.8,1272.2 5.8,1271.2 4,1274.2 0,1276.8'


def helft(t, cx, cy=0.):
    """Een symmetrische vorm uit haar rechterhelft: punten x,y met x vanaf de as."""
    P = [tuple(map(float, q.split(','))) for q in t.split()]; return Polygon([(cx+x, cy+y) for x, y in P]+[(cx-x, cy+y) for x, y in P[::-1] if x > .01]).buffer(0)


def fig_4(g):
    cx, cy = 512.7, 1235.; F = (104, 1000, 921, 1467); bed(g, box(*F)); L = lambda q, m, t=0.: leg(g, q, m, t); V = 212.5; B = lambda h: box(cx-h, cy-h, cx+h, cy+h)
    L(box(F[0], F[1], F[2], cy-V), WI); L(box(F[0], cy+V, F[2], F[3]), WI)
    for a, b in ((F[0], cx-382.4), (cx-239.4, cx-V), (cx+V, cx+239.4), (cx+382.4, F[2])): L(box(a, cy-V, b, cy+V), WI)
    for s in (-1, 1):                                                     # zijvakken: achtkanten met zwarte ruitjes
        x = cx+s*310.9; [L(q, ZW) for q in molen(x, cy, 71.5, V, 15.5)]; dx, dy = 28., (2*V-31)/14; P = lambda a, b: (x-56+a*dx, cy-V+15.5+b*dy); vak = box(*P(0, 0), *P(4, 14)); R = {(a, b): ruit_(*P(a, b), 13.9).intersection(vak) for a in range(5) for b in range(15) if (a+b) % 2 == 0}; zw = unary_union(list(R.values()))
        for q in R.values(): L(q, ZW)
        for a in range(4):
            for b in range(14): L(box(*P(a, b), *P(a+1, b+1)).difference(zw), WI)
    for h, b in ((V, 15.5), (171, 15.5), (116.5, 15.5), (65, 16)): [L(q, ZW) for q in molen(cx, cy, h, h, b)]
    for u, i, n in ((197, 171, 15), (155.5, 116.5, 8)):                   # ringen van zwarte ruiten
        t = 2*u/n; R = [ruit_(cx-u+t*(a+.5), cy-u+t*(b+.5), t/2) for a in range(n) for b in range(n) if a in (0, n-1) or b in (0, n-1)]; [L(q, ZW) for q in R]; ring = B(u).difference(B(i)).difference(unary_union(R).buffer(.01, join_style=2))
        for q in delen(ring): L(q, WI)
    t = 129.6/7; ring = B(101).difference(B(65)); W = []                  # ring van zwarte stenen met een punt aan beide einden
    for k in range(4):
        T = lambda p: rotate(Polygon([(cx+x, cy+y) for x, y in p]), 90*k, (cx, cy))
        W += [T([(x-t/2, -101), (x+t/2, -101), (x, -92)]) for x in ((j-5.5)*t for j in range(12))]+[T([(x-t/2, -65), (x+t/2, -65), (x, -74)]) for x in ((j-3.5)*t for j in range(8))]
    wit = unary_union(W).intersection(ring); [L(q, WI) for q in delen(wit)]
    for k in range(4):
        T = lambda p: rotate(Polygon([(cx+x, cy+y) for x, y in p]), 90*k, (cx, cy)); D = [T([((j-3.5)*t, -101), ((j-2.5)*t, -101), ((j-2.5)*t, -65), ((j-3.5)*t, -65)]) for j in range(7)]+[T([(65, -101), (101, -101), (65, -65)]), T([(-65, -101), (-101, -101), (-65, -65)])]
        for q in D:
            for w in delen(q.difference(wit.buffer(.01, join_style=2))): L(w, ZW)
    tegel(g, B(49), WI, [([ruit_(cx+a*39, cy+b*39, 9.6) for a in (-1, 1) for b in (-1, 1)], ZW), (helft(LELIE_59, cx, 2.), ZW)])


# ---- a tot en met g: randen ----
def rand_59(g, v, S, grond=WI):
    """Een staande rand; de tekening is één geheel op een bed van specie."""
    bed(g, box(*v)); tegel(g, box(*v), grond, S)


def fig_a(g):
    x0, y0, x1, y1 = v = 58.5, 495.5, 98, 613; S = []
    for k in range(-1, 3): d = 54*k; S += [(Polygon([(91, 505.5+d), (91, 522.5+d), (73, 540+d), (64, 532+d)]), GE), (Polygon([(64, 532+d), (91, 559+d), (82, 567+d), (64, 549+d)]), WI)]
    rand_59(g, v, [([box(x0, y0, 62, y1), box(94, y0, x1, y1)], BL)]+S, RO)


def fig_b(g):
    x0, y0, x1, y1 = v = 58, 624.5, 98.5, 733.5; t = (y1-y0)/5
    rand_59(g, v, [([box(x0, y0, 65, y1), box(91.5, y0, x1, y1)], RO), ([Polygon([(78.25, y0+k*t), (91.5, y0+(k+1)*t), (65, y0+(k+1)*t)]) for k in range(5)], ZW)])


def fig_c(g):
    x0, y0, x1, y1 = v = 60, 749.5, 99.5, 884.5; a, b = 69.5, 89.7; M = LineString([(a, y0-5), (a, 766.6), (b, 766.6), (b, 800.5), (a, 800.5), (a, 833.8), (b, 833.8), (b, 867.3), (a, 867.3), (a, y1+5)]).buffer(3.35, cap_style=2, join_style=2)
    rand_59(g, v, [([box(x0, y0, 63.4, y1), box(96.1, y0, x1, y1)], RO), (M, ZW), ([cirkel(x, y, 5.3) for x, y in ((73, 783.5), (86.4, 817), (73, 850.5), (86.4, y0), (86.4, y1))], RO)])


def fig_d(g):
    x0, y0, x1, y1 = v = 57.5, 895.5, 103, 981; c, t = 80.3, 21.35; S = []
    b = vloei([(67, 906.5), (72.5, 910.4), (78.5, 912.4)], 5)+vloei([(81.8, 921.5), (88, 924), (93.4, 928.4), (96.4, 933), (97.4, 938.4), (96.4, 944), (93.4, 949.8)], 4); b = [(x, y-917) for x, y in b]; q = Polygon(b+[(2*c-x, t-y) for x, y in b])
    for k in range(-1, 5): S.append((translate(q, 0, 917+t*k), BL if k % 2 else GE))
    rand_59(g, v, [([box(x0, y0, 63.2, y1), box(97.4, y0, x1, y1)], RO)]+S+[([cirkel(c, 917+t*k, 4.7) for k in range(-1, 4)], RO)])


def fig_e(g):
    x0, y0, x1, y1 = v = 57, 997.5, 103.5, 1142; c = 80.5; Y = [1020.3, 1070.8, 1120.6]; S = [([box(x0, y0, 62.7, y1), box(98.7, y0, x1, y1)], RO), ([box(62.7, y0, 64.7, y1), box(96.7, y0, 98.7, y1)], ZW)]
    for k, (p, q) in enumerate(zip([y0-20, *Y], [*Y, y1+20])):            # elk raam loopt links om de onderste en rechts om de bovenste schijf door
        ra = [w for w in kader(64.7, p+4.4, 96.7, q-4.6, 5.4)]; ra += [ring_56(c, y, 4.9, 10.1).intersection(vak) for y, vak in ((q, box(c-12, q-12, c, q+4.4)), (p, box(c, p-4.6, c+12, p+12)))]; S += [(unary_union(ra), GE if k % 2 else WI), (box(70.1, p+9.8, 91.3, q-10), BL)]
    S.append(([cirkel(c, y, 4.9) for y in Y], RO))
    rand_59(g, v, S, GR)


def fig_f(g):
    x0, y0, x1, y1 = v = 57, 1159.5, 103, 1311; a, b = 69.6, 89.4; c = 79.5; Y = [1180.7, 1231, 1281.3]; S = [([box(x0, y0, 62, y1), box(98, y0, x1, y1)], RO)]
    P = [[(a if (k+z) % 2 else b, y+s*9.9) for k, y in enumerate(Y) for s in (-1, 1) for z in [(s > 0)+w]] for w in (0, 1)]; P = [[(p[0][0], y0-3), *p, (p[-1][0], y1+3)] for p in P]; band = [LineString(p).buffer(2.55, cap_style=2, join_style=2) for p in P]
    over = [LineString([(a-4, y+13.9), (b+4, y-13.9)]).buffer(2.55, cap_style=2) for y in Y]      # bij elke kruising ligt de band naar rechtsboven op de andere
    vlecht = [band[0].difference(over[1]), band[1].difference(unary_union([over[0], over[2]]))]; S += [(vlecht[0], WI), (vlecht[1], GE)]
    rand_59(g, v, S+[([cirkel(x, y, 3.8) for x in (67, 92) for y in Y], RO)], BL)


def fig_g(g):
    x0, y0, x1, y1 = v = 56, 1328, 102.5, 1469; c = 79.2; ym = 1398.5; bed(g, box(*v)); S = [([box(x0, y0, 61, y1), box(97.5, y0, x1, y1)], RO), ([box(61, y0, 63.5, y1), box(95, y0, 97.5, y1)], ZW)]
    S += [([ruit_(c, y, 13, 12.7) for y in (1345.2, 1380.4, 1416.2, 1451.4)], BL), ([cirkel(c, y, 4.9) for y in (y0, 1362.7, ym)]+[ruit_(c, 1433.8, 5), ruit_(c, y1, 5)], GE)]
    for a, b in ((y0, ym), (ym, y1)): tegel(g, box(x0, a, x1, b), WI, S)


# ---- h tot en met p: middeleeuwse tegels ----
def punten(t): return [tuple(map(float, q.split(','))) for q in t.split()]


def fig_h(g):
    """Tegel uit het kasteel van Blois: rood op geel."""
    x0, y0, x1, y1 = v = 735.5, 395, 824.5, 483.5; cx, cy = 780, 439.3; in_ = box(744.3, 403.6, 815.8, 475); bed(g, box(*v))
    leli = helft('0,408.9 2.6,412.8 4.4,417.2 5.2,421.8 4.6,431.8 2.6,448 2.4,452.6 3,452.6 4.8,445.2 6.4,441.8 8.8,438.2 12.1,435.2 16,433.9 20.5,434.1 23.6,436.2 24.8,438.8 25.2,441.8 24.3,444.6 21.7,447.4 18.6,447.3 18.2,444.4 15.8,443.2 13.5,443.7 10.5,446.4 8,450.8 7,454.6 9.6,455.7 9.8,458.4 9,459.1 2.9,459.3 3,461.8 6.2,464.8 5,466.7 2.2,468.8 .6,471.3 0,471.4', cx)
    roos = [Polygon([(x+(5.7+.7*math.cos(6*h))*math.cos(h), y+(5.7+.7*math.cos(6*h))*math.sin(h)) for h in (math.radians(6*k) for k in range(60))]) for x in (753.2, 807.2) for y in (412, 466.2)]
    tegel(g, box(*v), GE, [(rand(box(740, 399.2, 820.2, 479.4), 0, 4.4), RO), (ruit_(cx, cy, 43.1).difference(ruit_(cx, cy, 34.8)).intersection(in_), RO), (leli, RO), (roos, RO), ([cirkel(x, y, 1.4) for x in (753.2, 807.2) for y in (412, 466.2)], GE)])


def fig_i(g):
    """Tegel uit het kasteel van Blois: vier halve cirkels om de middens van de zijden, door elkaar gevlochten."""
    x0, y0, x1, y1 = v = 830, 394, 919, 483.5; cx, cy = c = 874.5, 438.75; h = 44.6; bed(g, box(*v)); S = []; M = [(cx, cy-h), (cx+h, cy), (cx, cy+h), (cx-h, cy)]; R = [ring_56(*m, 35.2, 40.9).intersection(box(*v)) for m in M]
    d = lambda k, t: (cx+t*(1 if k in (0, 1) else -1), cy+t*(1 if k in (1, 2) else -1))     # kruisingen op de diagonaal naar de hoek tussen cirkel k en k+1
    for k in range(4):                                                    # binnen ligt k+1 boven op k, buiten k op k+1; tussen k-1 en k andersom
        onder = [(d(k, 7.4), (k+1) % 4), (d((k-1) % 4, 37.4), (k-1) % 4)]; q = R[k]
        for p, j in onder: q = q.difference(R[j].buffer(.9).intersection(cirkel(*p, 11)))
        q = q.difference(cirkel(*onder[1][0], 14).difference(cirkel(*M[onder[1][1]], 34.4)))                    # voorbij de buitenste kruising houdt de band op
        S.append((q, RO))
    bloem = unary_union([cirkel(cx-4.6, cy-h+4.4, 4.7), cirkel(cx+4.6, cy-h+4.4, 4.7), box(cx-9.3, cy-h-2, cx+9.3, cy-h+4.4)]); S.append((kwart4(bloem, c), RO)); tegel(g, box(*v), GE, S)


def fig_k(g):
    """Twee tegels uit de abdij van Fécamp: lichtgeel op bruingroen."""
    x0, x1 = 931, 1050.4; X = (x0+x1)/2; h = 59.2; t = 26.4
    leli = [helft('0,429.8 1.4,431.6 2.8,435.2 5.4,440 6.3,443.4 5.6,449 3.6,455.6 1.6,463.8 .7,470.8 0,471.2', X, -463.6), helft('0,474.8 9.2,474.8 9.2,479.2 0,479.2', X, -463.6), helft('0,482.9 3.8,483.4 6,486.6 8.8,486.8 10.6,485.4 12.3,486.8 10.4,490.4 4.4,491 2.4,496.4 .4,498.2 0,498.2', X, -463.6)]
    zij = Polygon([(x-990.5, y-463.6) for x, y in punten('993.7,471 995.4,461 997.6,456.4 1001.8,452 1005.8,450.4 1011.2,450.6 1016,453.2 1018.4,456.6 1019,461 1018,465 1015.4,468 1013.8,467.4 1014.3,464 1011.8,461 1008.2,460.2 1004.2,460.2 1000.6,462 998.4,465.6 997.2,471')])
    for y in (404.2+h, 404.2+3*h+.2):
        v = box(x0, y-h, x1, y+h); bed(g, v); c = (X, y); L = [translate(q, 0, y) for q in leli]+[translate(zij, X, y), translate(scale(zij, -1, 1, origin=(0, 0)), X, y)]; S = []; H = h+.5
        S.append((kwart4(Polygon([(X-H, y-H), (X-H+t, y-H), (X-H+t, y-H+t)]), c), GE)); S.append((kwart4(Polygon([(X-H, y-H+t), (X-H+t, y-H+t), (X-H, y-7)]), c), GE))
        S.append((kwart4(LineString([(X-H+t+.6, y-H+t-1.6), (X-8.6, y-H)]).buffer(.45, cap_style=2), c), GE)); S.append((ruit_(*c, 52.6).difference(ruit_(*c, 41.4)), GE)); S.append((L, GE)); tegel(g, v, GR, S)


def fig_l(g):
    """Twee tegels uit de abdij van Fécamp met gevlochten banden."""
    x0, x1 = 929, 1048.8; X = 988.9; h = 58.7; c = (989., 723.3); D = lambda t: Polygon(punten(t))
    lang = D('961.4,706.2 967.8,699.7 977.2,691.7 992.2,682.1 1003,676.6 1012.8,673.2 1026,670.1 1024.8,679.7 1008.5,685.2 992.2,693.6 980.2,702.3 974.2,707.6 966.2,715'); kort = D('1033,713.2 1037.2,705.2 1041.4,692.8 1043.6,683.8 1044.9,673.8 1045,668.2 1035.2,668.5 1034.6,677.2 1032.6,687.8 1029.7,697.2 1026.7,704.6')
    lens = Polygon([(1049.5, 700), *vloei([(1049, 700.5), (1044.8, 711.5), (1038.6, 723.3)], 3), *vloei([(1038.6, 723.3), (1044.8, 735.1), (1049, 746)], 3), (1049.5, 746.6)]); klein = D('955.6,689.8 963.8,692.2 957.8,698.2')
    for y in (664.6+h, 664.6+3*h): v = box(x0, y-h, x1, y+h); bed(g, v); T = lambda q: [translate(w, X-c[0], y-c[1]) for w in kwart4(q, c)]; tegel(g, v, GE, [(T(q), GR) for q in (lang, kort, klein, lens)]+[(ruit_(X, y, 16.9, 16.4), GR)])


def fig_m(g):
    """De rand bij k: een hoekige vlecht tussen twee stroken met staafjes en kralen."""
    x0, y0, x1, y1 = 928.5, 921.5, 1048.5, 1157.3; ym = 1039.4; bed(g, box(x0, y0, x1, y1)); V = [punten(t) for t in ('951.4,1006.8 962.4,996.6 966,1000.2 960,1006.8 980.3,1027 976.8,1030.9', '974.2,1013 990.8,997 994.8,1000.6 978.2,1016.8', '989.2,986.6 993,983.2 1018.8,1007 1007.2,1017 1002.9,1013.2 1009,1007')]; S = []
    S += [([translate(Polygon(p), 0, 28.45*k) for p in V], GE) for k in range(-4, 7)]
    for a, b in ((936, 944.3), (1025.5, 1035.1)):
        m = (a+b)/2; w = (b-a)/2; boog_ = lambda y: LineString([(m+w*.82*u, y+1.4*u*u) for u in (-1, -.6, -.2, .2, .6, 1)]).buffer(.42, cap_style=2)
        S += [([box(a, p, b, q) for p, q in ((926.4, 951), (984, 1016.4), (1049, 1074.4), (1104.4, 1134.4))], GE)]
        for p, q in ((951, 984), (1016.4, 1049), (1074.4, 1104.4), (1134.4, 1163)): S.append(([boog_(p+(q-p)*f) for f in (.26, .5, .73)]+[cirkel(m, p+(q-p)*f, .9) for f in (.11, .88)], GE))
    for a, b in ((y0, ym), (ym, y1)): tegel(g, box(x0, a, x1, b), GR, S)


def tegel_59(g, v, m, R, t=0.):
    """Effen tegel met een vlak reliëf: lijst van (vorm of vormen, hoogte). De hoogte is ruim drie keer aangezet, zodat de schaduw de tekening laat zien."""
    bed(g, box(*v)); vak = box(*v).buffer(-.6, join_style=2)
    def doe():
        leg(g, box(*v), m)
        for q, h in R:
            for w in (q if isinstance(q, (list, tuple)) else [q]):
                for p in delen(w.intersection(vak)):
                    if p.area > .25: plaatje(g, p.simplify(.01), 3.2*h+.3, 3.2*h-(3.2*h+.3)/2, m)
    glad(g, doe)


def fig_n(g):
    """Effen tegel: een gevlochten vierpas met wijnbladen."""
    v = 929.2, 1160.6, 1047.4, 1278; c = X, Y = 988.3, 1219.3; b = 3.05; boog_ = lambda x, y, r, a0, a1: [(x+r*math.sin(math.radians(a)), y-r*math.cos(math.radians(a))) for a in [a0+(a1-a0)*k/10 for k in range(11)]]
    links = [(X-62, 1166.3), *boog_(X-28.4, 1190, 23.7, 0, 90), *boog_(X, 1197.6, 4.4, 270, 180)]; streng = LineString(links+[(2*X-x, y) for x, y in links[-2::-1]]).buffer(b, cap_style=2, join_style=1)
    B = [rotate(streng, 90*k, c) for k in range(4)]; ring = ring_56(*c, 22.6, 28.9); hoek_ = [ring_56(X+a*59.1, Y+d*58.7, 13.6, 19.2) for a, d in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; om = lambda q, p, r: q.buffer(.45).intersection(cirkel(*p, r)); R = []; dr = lambda p, k: rotate(Point(p), 90*k, c).coords[0]
    been = lambda k, p, q: rotate(box(X+p, 1184, X+q, 1200), 90*k, c)
    for k in range(4):                                                    # onder: het rechterbeen onder de ring, het linkeruiteinde onder de hoekboog, het rechteruiteinde onder de volgende streng
        q = B[k].difference(ring.buffer(.45).intersection(been(k, .9, 9))).difference(om(hoek_[k], dr((945.5, 1166.3), k), 9)).difference(om(B[(k+1) % 4], dr((X+53, 1166.3), k), 6)); R.append((q, .7))
        hoek_[k] = hoek_[k].difference(om(B[(k-1) % 4], dr((X-53, 1178), k), 9)); ring = ring.difference(been(k, -7.9, -.9))
    R += [(ring, .7), (hoek_, .7)]; vol = unary_union([*B, ring_56(*c, 22.6, 28.9)]).buffer(.45)
    R += [([cirkel(X+a*9.6, Y+d*9.4, 9.1).difference(vol).difference(cirkel(*c, 5.3)).difference(box(X-.25, Y-30, X+.25, Y+30)).difference(box(X-30, Y-.25, X+30, Y+.25)) for a in (-1, 1) for d in (-1, 1)], .6), (cirkel(*c, 4.8), 1.2)]
    blad_ = Polygon(punten('945,1174 948,1175.6 951.4,1177 954,1175.4 957,1178 958.5,1183 960,1186 962,1181 965,1177 969,1178.2 973,1176 972,1180 973.8,1184 970,1188 964,1189.2 969,1191 967,1194 963,1194.4 967,1197 963,1199 960,1200 959.6,1194 957.2,1198 956.6,1203 954,1204.4 950,1202 946,1203.2 946.2,1199 944.6,1196 948,1192 955,1190.2 950,1187.4 945,1184 946.2,1180')); nerf = unary_union([LineString([p, (959.6, 1189.6)]).buffer(.3) for p in ((949.5, 1179), (969, 1180.5), (949, 1200))])
    spruit = helft('0,1164.4 3.2,1163.4 4,1161 16.5,1161.4 11.4,1164.4 9.6,1167 4.4,1165.6 3.4,1169 5.6,1172.6 3,1174 0,1181', X); R += [(kwart4(blad_.difference(nerf), c), .7), (kwart4(spruit, c), .6), (kwart4(cirkel(X, 1160.8, 2.6), c), .6)]
    tegel_59(g, v, BAK, R)


def kralen_59(c, r, n, d, a0=0.): return [Point(c[0]+r*math.sin(math.radians(a0+360*k/n)), c[1]-r*math.cos(math.radians(a0+360*k/n))).buffer(d, 4) for k in range(n)]


def roos_59(c, r0, r1, n, open_=4., a0=0.):
    """Bloemblaadjes tussen twee cirkels, van buiten rond."""
    U = []
    for k in range(n):
        h = 360/n*(k+.5)+a0; b = math.tan(math.radians(180/n-open_/2)); rr = r1*b/(1+b); m = r1-rr; q = unary_union([Polygon([(-r0*b, -r0), (r0*b, -r0), (m*b, -m), (-m*b, -m)]), cirkel(0, -m, rr)]); U.append(translate(rotate(q, h, (0, 0)), *c))
    return U


def fig_o(g):
    """Effen tegel: een kralenring om een roos, met bladeren op de diagonalen."""
    v = 929.2, 1279, 1047.6, 1397.4; c = X, Y = 988.4, 1338.2; R = [(ring_56(*c, 55.2, 57.4), .7), (ring_56(*c, 48.2, 50.2), .7), (kralen_59(c, 52.7, 48, 1.55), .8), (ring_56(*c, 18.9, 21), .7), (ring_56(*c, 12.6, 14.6), .7), (kralen_59(c, 16.8, 16, 1.5), .8), (roos_59(c, 5, 12, 8), .7), (cirkel(*c, 4.2), 1.1)]
    for k in range(4): p = rotate(Point(X, Y-29.4), 90*k, c).coords[0]; R += [(ring_56(*p, 6.1, 7.8), .7), (roos_59(p, 1.4, 5.4, 4, 9., 45*(k % 2)*0), .7)]
    half = lambda P: [(x-X, y-Y) for x, y in P]; om = lambda P: glad_lijn([(X+x, Y+y) for x, y in P]+[(X+y, Y+x) for x, y in P[::-1]], 4)
    blad_ = om(half(punten('975.2,1321.6 967.6,1314 967,1310.6 970,1309.4 971.6,1312.6 974.2,1311 973,1307.8 977,1307.2 978.4,1303.4 984,1301 986.5,1298 985.5,1294.4 981,1296 970,1296.4 964,1300 961.4,1304 962,1308 956.6,1303'))); lijn_ = unary_union([LineString(P).buffer(.3) for p in (punten('968.4,1302.2 973,1301.8 978.8,1303'), punten('968.6,1305.6 971,1306 973.4,1308')) for P in (p, [(X+y-Y, Y+x-X) for x, y in p])]); schijf_ = cirkel(*c, 47.8).difference(cirkel(*c, 21.4))
    hoek_ = om(half(punten('947.6,1297.6 949.6,1293.6 946,1292 944.4,1289 949,1286.4 950.6,1284 949,1280.6 943,1283 940,1285.2 938,1281.6 931.2,1280.4'))).difference(cirkel(*c, 57.8)); R += [(kwart4(blad_.difference(lijn_).intersection(schijf_), c), .7), (kwart4(hoek_, c), .6)]
    tegel_59(g, v, GEEL, R)


def krul_59(p, q, r, s, b=1.25, n=1.35):
    """Een S-vormige krul tussen de harten p en q: `n` slagen om elk hart, s de draairichting bij p."""
    d = math.hypot(q[0]-p[0], q[1]-p[1]); w = math.atan2(q[1]-p[1], q[0]-p[0]); a = math.acos(min(1, 2*r/d)); U = []; m = 26
    for c, e, h in ((p, 1, w-s*a), (q, -1, w+math.pi-s*a)):
        D = [(c[0]+r*(.16+.84*min(1, 1.25*k/m))*math.cos(h-s*2*math.pi*n*(1-k/m)), c[1]+r*(.16+.84*min(1, 1.25*k/m))*math.sin(h-s*2*math.pi*n*(1-k/m))) for k in range(m+1)]; U += D[::e]
    return LineString(U).buffer(b, 3, cap_style=1)


def fig_p(g):
    """Effen tegel: een roos met kralen en tanden, daaromheen acht S-krullen; in de hoeken kwart rozen."""
    v = 929.6, 1399.2, 1048.8, 1517.6; c = X, Y = 989.2, 1458.4; R = [(ring_56(*c, a, b), .7) for a, b in ((55.4, 57.6), (37.6, 39.8), (28.8, 30.4), (22.4, 24))]; po = lambda r, a: (X+r*math.sin(math.radians(a)), Y-r*math.cos(math.radians(a)))
    R += [(kralen_59(c, 26.4, 36, 1.2), .8), (roos_59(c, 5.6, 21.8, 16, 3.), .7), (ring_56(*c, 3.4, 5.2), 1.)]; R.append(([Polygon([po(37.3, 10*k-3.6), po(37.3, 10*k+3.6), po(31, 10*k)]) for k in range(36)], .7))
    kr = krul_59(po(48.6, 7.9), po(46.4, 36.4), 5.2, -1); bl = [glad_lijn([po(*p) for p in P], 3) for P in (((54.4, 15.4), (51, 16.6), (49.4, 20), (52, 22), (53, 29), (54.5, 24), (54.8, 19)), ((40.6, 14), (42.6, 19.4), (43.2, 23), (45, 26.4), (42.4, 27.6), (40.8, 25), (40.5, 20)))]; spieg = lambda q: scale(q, -1, 1, origin=c)
    for q, h in ((kr, .8), *((w.difference(kr.buffer(.3)), .6) for w in bl)): R.append((kwart4(q, c)+kwart4(spieg(q), c), h))
    for a, d in ((v[0], v[1]), (v[2], v[1]), (v[2], v[3]), (v[0], v[3])): R += [(ring_56(a, d, 23.2, 25.3), .7), (ring_56(a, d, 13, 15), .7), (kralen_59((a, d), 19.2, 16, 1.6, 11.25), .8), (roos_59((a, d), 4.6, 12.4, 8), .7), (cirkel(a, d, 3.6), 1.)]
    tegel_59(g, v, BAK, R)


@blad(B_59, 'Verschillende vloeren', (12, 58), 1573, 1)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_a, fig_b, fig_c, fig_d, fig_e, fig_f, fig_g, fig_h, fig_i, fig_k, fig_l, fig_m, fig_n, fig_o, fig_p): f(g)
