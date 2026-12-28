"""Gugel, plaat III.40: gevelordonnantiën, vervolg. Zes grote gebouwen: een concertgebouw, de universiteit van Straatsburg, twee raadhuizen, een Amerikaans woonhuis en het Rijksmuseum.

Elk gebouw is rondom gebouwd; de diepte staat niet op de plaat en is gekozen. De bouwstenen (lijsten om een plattegrond, balustrades, beelden) komen van plaat III.39."""
from i_135_gevelordonnantien import *

B_136 = '170L'


def rond(g, V, doe, welke=(0, 1, 2, 3)):
    """Elke zijde van een plattegrond: doe(h, lengte, nummer), van buiten gezien van links naar rechts."""
    for i in welke: wandvlak(g, V[i], V[(i+1) % len(V)], lambda h, l, i=i: doe(h, l, i))


def kussen(g, A, y0, E, y1, n=6, mat=LOOD, rib=9., r=1.):
    """Een gebogen dak op een rechthoek: van voet A = (x0, x1, uit voor, uit achter) steil omhoog en dan flauw naar E, met ribben om de `rib` mm."""
    def vak(t): a = math.radians(90*t); f, k = 1-math.cos(a), math.sin(a); return [p+(q-p)*f for p, q in zip(A, E)], y0-(y0-y1)*k
    T = [vak(i/n) for i in range(n+1)]; H_ = lambda q: [(q[0], q[2]), (q[1], q[2]), (q[1], q[3]), (q[0], q[3])]
    for (a, y), (b, z) in zip(T, T[1:]):
        P, Q = H_(a), H_(b)
        for i in range(4):
            j = (i+1) % 4; dakschild(g, [(*P[i], y), (*P[j], y), (*Q[j], z), (*Q[i], z)], 0, 5, mat, 'recht', 1.6); ligger(g, (P[i][0], -P[i][1], y-.4), (Q[i][0], -Q[i][1], z-.4), r*1.4, r*1.4, mat)
            L = math.dist(P[i], P[j]); m = max(1, round(L/rib)); d = [(q-p)/L for p, q in zip(P[i], P[j])]; o = (Q[i][0]-P[i][0])*d[0]+(Q[i][1]-P[i][1])*d[1]
            L0 = math.dist(H_(A)[i], H_(A)[j]); m = max(2, round(L0/rib))
            for k in range(1, m):
                s = L0*k/m-(P[i][0]-H_(A)[i][0])*d[0]-(P[i][1]-H_(A)[i][1])*d[1]                    # plaats langs deze zijde, vanaf de hoek
                if o+.4 < s < L-o-.4: p = (P[i][0]+d[0]*s, P[i][1]+d[1]*s); w = (Q[i][0]-P[i][0]-d[0]*o, Q[i][1]-P[i][1]-d[1]*o); ligger(g, (p[0], -p[1], y-.3), (p[0]+w[0], -p[1]-w[1], z-.3), r, r, mat)


def kam(g, V, y, h, steek=4., mat=LOOD, voet=1.2):
    """Een nokkam rondom een plat: een band met opgezette bladen."""
    def zijde(h_, l, i): n = max(1, round(l/steek)); bk(h_, (0, y-voet, l, y), .6, -.6, mat); [bk(h_, [(x-steek*.3, y-voet), (x-steek*.12, y-h*.45), (x-steek*.3, y-h*.6), (x, y-h), (x+steek*.3, y-h*.6), (x+steek*.12, y-h*.45), (x+steek*.3, y-voet)], .3, -.3, mat, klein=.1) for x in ((j+.5)*l/n for j in range(n))]
    rond(g, V, zijde)


def vlaggetje(g, x, y, u, kant=1, b=8., h=5.):
    """Een windvaan."""
    bk(g, [(x, y), (x+kant*b, y+.4), (x+kant*b*.8, y+h*.5), (x+kant*b, y+h-.4), (x, y+h)], u+.35, u-.35, STAAL); bol(g, x-kant*2, y+h*.5, .9, .9, uit=u, mat=STAAL)


def drielicht(h, m, w, onder, geb, u=0., regel=(), mat=N, raam=HOUT):
    """Een venster met een blinde boog als bovenlicht boven drie smalle lichten."""
    q = box(m-w, geb, m+w, onder); venster_h(h, q, [m-w*.34, m+w*.34], list(regel) or 2, u-1.4, 2, 1, .9, raam); t = Point(m, geb).buffer(w, 18).intersection(box(m-w, geb-w, m+w, geb)); bk(h, t, u-1, u-2.6, mat); h.knop(m, geb-w*.42, w*.24, 'k1+.8', u-1, mat); [bk(h, LineString([(m+w*.34*math.cos(math.radians(a)), geb-w*.42-w*.34*math.sin(math.radians(a))), (m+w*.9*math.cos(math.radians(a)), geb-.4-w*.9*math.sin(math.radians(a))*.95)]).buffer(.35), u-.5, u-1.2, mat) for a in (25, 60, 120, 155)]
    bk(h, (m-w, geb-.8, m+w, geb+.8), u-.2, u-2, mat); return t.union(q)


# ---- 1: een concertgebouw met lage vleugels en paviljoens ----
def fig_1(g):
    c, D, Dm, Um = 542., 104., 190., 22.; x0, x1 = 120.6, 963.4; L1, m0, m1 = 192., 385.4, 698.6; s2 = lambda x: (x, 2*c-x)

    def boogvak(h, m, u=0., r=14.6, zuil=0):
        """Een vak van de vleugel: een boogvenster boven een impostband met drie lichten en een borstwering eronder."""
        q = poort(m-r, m+r, 336, 298); venster_h(h, box(m-r, 303, m+r, 336), [m-r*.4, m+r*.4], [313, 324], u-2, 2.2, 1.1, .8, HOUT); t = Point(m, 296).buffer(r-1, 18).intersection(box(0, 0, 9e3, 296)); venster_h(h, t, 1, 1, u-2, 2, 1, .5, HOUT); [bk(h, d, u-2.3, u-3.6, HOUT, klein=.05) for d in [LineString([(m+4*math.cos(a), 296-4*math.sin(a)), (m+(r-1)*math.cos(a), 296-(r-1)*math.sin(a))]).buffer(.35).intersection(t) for a in (math.pi*k/6 for k in range(1, 6))]+[Point(m, 296).buffer(r*.56, 14).difference(Point(m, 296).buffer(r*.56-.7, 14)).intersection(t)]]
        h.boog(m, 296, r-1, 'r1.4+1 o1.6+.8 r1.6+.4', u, zak=.8); bk(h, (m-r, 296, m+r, 303), u-.4, u-3, N); return t.union(q.intersection(box(0, 296, 9e3, 336)))

    def wand(h, a, e, M, u=0., d=5., r=14.6):
        q = [boogvak(h, m, u, r) for m in M]; bk(h, (a, 274, e, 336), u, u-d, N, q); bk(h, (a, 334, e, 349), u-.6, u-d, N); X = sorted([a, *[v for m in M for v in (m-r, m+r)], e])
        for p, w in zip(X[::2], X[1::2]):
            if w-p > 1: bk(h, (p, 296, w, 303), u+1.8, u-1, N); bk(h, (p, 298.6, w, 300.4), u+2.4, u-1, N)
        balus(h, a, e, 334, 346.6, [(p, w) for p, w in zip(X[::2], X[1::2]) if w-p > 1], 3, u+2.6, 3)

    def gestel(P, dicht=1): return ring(g, P, 275, 'r1.6+.6 r2+.6 r1+.8'), ring(g, P, 264.6, 'r1.4+.8 o1.6+1.6 r1.4+.6 r2.8+3 z3.2+2')
    # de vleugels en de hoekpaviljoens
    for s in (-1, 1):
        a, e = sorted((x0 if s < 0 else x1, m0 if s < 0 else m1)); pa, pe = sorted((x0, L1)) if s < 0 else (2*c-L1, x1); M = [213, 250.4, 287.8, 325.2, 362.4]; M = M if s < 0 else [2*c-m for m in M[::-1]]; w0, w1 = (L1, m0) if s < 0 else (m1, 2*c-L1); mp = (pa+pe)/2; U = 8.
        wand(g, w0, w1, M); wand(g, pa, pe, (mp,), U, 13, 13.4); V = [(pa, U), (pe, U), (pe, -D), (pa, -D)]
        for x in [231.6, 269, 306.4, 343.8]: q = x if s < 0 else 2*c-x; zuiltje(g, q, 334, 303, 2.4, 2.2); bk(g, (q-3, 275, q+3, 296), 1, -1, N); g.knop(q, 279.6, 2.2, 'k.8+.8', 1, N)
        for x in (125.6, 134.6, 178, 187): q = x if s < 0 else 2*c-x; pil(g, q-2.4, q+2.4, 322, 274.6, U+2.4, 3, groef=2)
        for x in (130, 182.6): q = x if s < 0 else 2*c-x; bk(g, (q-8, 322, q+8, 349), U+4, U-1, N); bk(g, (q-9, 322, q+9, 325), U+5, U-1, N); g.paneel((q-5.6, 328, q+5.6, 339), 'o1.4+1', U+4); bk(g, (q-8.8, 340.6, q+8.8, 343), U+5, U-1, N)
        zij = (3, 2) if s < 0 else (1, 2); rond(g, V, lambda h, l, i: wand(h, .3, l-.3, [l*k for k in ((.2, .5, .8) if i != 2 else (.5,))], 0, 5, 13.4), zij); A_ = [(w0, 0), (w1, 0), (w1, -D+8), (w0, -D+8)]; rond(g, A_, lambda h, l, i: wand(h, .3, l-.3, M_ := [l*(k+.5)/5 for k in range(5)]), (2,))
        P = [(pa, U), (pe, U), (pe, 0), (w1, 0), (w1, -D+8), (pe, -D+8), (pe, -D), (pa, -D)] if s < 0 else [(w0, 0), (pa, 0), (pa, U), (pe, U), (pe, -D), (pa, -D), (pa, -D+8), (w0, -D+8)]
        [bk(h, (max(p, 0) if h is not g else p, 263, q, 271), u, u-4, N) for h, p, q, u in ((g, w0, w1, 0), (g, pa, pe, U))]; rond(g, V, lambda h, l, i: bk(h, (.3, 263, l-.3, 275), 0, -4, N), zij); rond(g, A_, lambda h, l, i: bk(h, (.3, 263, l-.3, 275), 0, -4, N), (2,)); gestel(P); lig(g, a, e, 0, -D+2, 253.4, 255, LOOD)
        # balustrade met vazen op de vleugel, dicht op het paviljoen
        J = [194.6, 231.6, 269, 306.4, 343.8, 380.4]; J = J if s < 0 else [2*c-x for x in J[::-1]]; balus(g, w0, w1, 241, 254, [(x-3, x+3) for x in J], 3.1, 1, 4); [vaas_(g, x, 241, 13.6, -1) for x in J]; rond(g, A_, lambda h, l, i: balus(h, 0, l, 241, 254, [(l*k/5-3 if k else 0, l*k/5+3 if k < 5 else l) for k in range(6)], 3.1, 1, 4), (2,))
        rond(g, V, lambda h, l, i: balus(h, 0, l, 241, 254, [(0, 6), (l*.24, l*.24+5), (l*.76-5, l*.76), (l-6, l)], 20, .6, 4, vak=1)); [beeldje(g, x, 241, 17, u, 1 if x < mp else -1) for x in (pa+4, pe-4) for u in (U-4, 4-D)]
        # het achtkante koepeltje met een lantaarn
        cu = (U-D)/2; boogje = [(23.4*math.cos(math.radians(a))+1, 236-27*math.sin(math.radians(a))) for a in range(0, 64, 9)]
        lig(g, mp-26, mp+26, cu+26, cu-26, 243, 254, N); draaisel(g, mp, cu, [(24.6, 235), (26, 236), (26, 240), (24.6, 243.4)], N, 8); draaisel(g, mp, cu, boogje[::-1], LEI, 8); [straal(g, mp, lambda h: steel(h, boogje, 1.2, .9, 0, 1, LOOD), [22.5+45*i for i in range(8)], cu)]
        for i in range(8): straal(g, mp, lambda h: (lig(h, 17, 25.6, 4, -4, 219, 236, N), lig(h, 25, 26.2, 2.4, -2.4, 222, 234, ZWART), bk(h, [(16, 219), (26.6, 219), (26.6, 217.6), (20, 212), (14, 212)], 5, -5, LOOD)), [45*i], cu) if i % 2 == 0 else None
        draaisel(g, mp, cu, [(3, 184), (4.4, 188), (3, 191), (6, 195), (10, 197.6), (10, 200), (7, 202), (7, 206), (13, 208), (13.4, 211), (11, 213.4)], LOOD, 8); spies(g, mp, 185, 157, cu, .8, [(181, 2.2), (176, 1.2)]); lig(g, mp-6, mp+6, cu+.4, cu-.4, 166.4, 167.4, STAAL)
        # onderbouw, lage zijtrap en de stoep in de vleugel
        Z = P; ring(g, Z, 349, 'r2+3.4 r2.4+1 z2+.6'); ring(g, Z, 361, 'r3+2.6'); rond(g, V, lambda h, l, i: (bk(h, (-.0, 343, l, 368), 1.6, -4, N, [box(l*k-9, 353, l*k+9, 364) for k in ((.5,) if i != 3 and i != 1 else (.25, .75))]), [rooster_(h, l*k, 0) for k in ((.5,) if i not in (1, 3) else (.25, .75))]), (0, *zij))
        X = [213, 250.4, 325.2, 362.4]; X = X if s < 0 else [2*c-x for x in X]; bk(g, (w0, 343, w1, 368), 1.6, -4, N, [box(x-9, 353, x+9, 364) for x in X]); [rooster_(g, x, 0) for x in X]; rond(g, A_, lambda h, l, i: bk(h, (.3, 343, l-.3, 368), 1.6, -4, N), (2,)); xm = 287.6 if s < 0 else 2*c-287.6; trap_h(g, xm-14, xm+14, 1.6, 347, 368, 7, 3.6, N); [lig(g, *sorted((xm+k*14, xm+k*17)), 26, 1, 352, 368, N) for k in (-1, 1)]
        b0, b1 = sorted((x0+s*0 if s < 0 else x1, 80 if s < 0 else 2*c-80)); lig(g, b0, b1, U-6, -40, 344, 363, N); lig(g, b0-1.4, b1+1.4, U-4.6, -41.4, 343, 347.6, N); [lig(g, b0-1, b1+1, u, u-4, y, y+3, N) for u, y in ((U-4, 358),)]; balus(g, b0, b1, 333, 343.6, [(80-1, 86) if s < 0 else (2*c-86, 2*c-79), (103, 109) if s < 0 else (2*c-109, 2*c-103)], 3, U-7, 3); [vaas_(g, x if s < 0 else 2*c-x, 333, 11, U-9) for x in (83, 106)]
        k = 80 if s < 0 else 2*c-80; [lig(g, *sorted((k+s*i*3.6, k+s*(i+1)*3.6)), U-10, -36, 346+i*2.9, 363, N) for i in range(6)]; bk(g, [(k, 345), (k+s*24, 358), (k+s*28, 358), (k+s*28, 363), (k, 363)], U-6, U-10, N); bk(g, [(k, 345), (k+s*24, 358), (k+s*28, 358), (k+s*28, 363), (k, 363)], -36, -40, N)
    # de middenbouw: een hoge zaal, met vijf bogen boven elkaar tussen twee dichte hoekvakken
    V = [(m0, Um), (m1, Um), (m1, -Dm), (m0, -Dm)]; h0, h1 = 447., 2*c-447; M = [c+37.6*i for i in range(-2, 3)]; Z4 = [c+37.6*(i+.5) for i in range(-2, 2)]
    def hoekvak(h, a, e, u=0., beeld=1):
        """Het hoekvak: gepaarde pilasters, boven een nis met een beeld, onder blokwerk op een voetstuk."""
        m = (a+e)/2; n = poort(m-8, m+8, 240, 218); rijen(h, a+16, e-16, 196, 241, 12, u, N, .5, [n], 6); bk(h, n.buffer(2.6).difference(n).intersection(box(0, 0, 9e3, 240)), u+1, u-1, N); bk(h, n.buffer(.4), u-5.4, u-7, N)
        beeld and beeldje(h, m, 238, 21, u-1.6, 1, sokkel=2); blokwerk(h, (a+16, 274, e-16, 329), 9, 11, u, d=6); bk(h, (a, 241, e, 254), u, u-6, N); h.paneel((a+17, 243.6, e-17, 251), 'o1.2+1', u)
        for p in (a+4, a+12, e-12, e-4): pil(h, p-2.8, p+2.8, 241, 196, u+2, 8, groef=2); zuiltje(h, p, 322, 274.6, 2.7, u+3); bk(h, (p-3.4, 274, p+3.4, 328), u, u-6, N)
        for p, q in ((a, a+16), (e-16, e)): bk(h, (p, 322, q, 349), u+6.4, u-6, N); bk(h, (p-1, 322, q+1, 325.4), u+7.4, u-1, N); bk(h, (p-1, 339, q+1, 342), u+7.4, u-1, N); bk(h, (p, 196, q, 242), u, u-6, N); bk(h, (p-.6, 239.6, q+.6, 243), u+3.4, u-1, N)
        balus(h, a+16, e-16, 334, 346.6, [], 3, u+3, 3); bk(h, (a+16, 328, e-16, 349), u-1, u-6, N)
    def zaal(h, a, e, X, u=0., deuren=1):
        """De bogenrij: boven halfronde vensters met een borstwering, onder hoge deuren tussen zuilen."""
        q = []
        for m in X:
            r = 14.6; q += [box(m-r, 227, m+r, 246), poort(m-13.4, m+13.4, 345, 296)]; venster_h(h, q[-2], [m-r*.36, m+r*.36], [236], u-2, 2, 1.1, .8, HOUT); t = Point(m, 220).buffer(r-1, 18).intersection(box(0, 0, 9e3, 220)); q.append(t); venster_h(h, t, 1, 1, u-2, 2, 1, .5, HOUT); [bk(h, d, u-2.3, u-3.6, HOUT, klein=.05) for d in [LineString([(m+5*math.cos(b), 220-5*math.sin(b)), (m+(r-1)*math.cos(b), 220-(r-1)*math.sin(b))]).buffer(.35).intersection(t) for b in (math.pi*k/6 for k in range(1, 6))]+[Point(m, 220).buffer(r*.56, 14).difference(Point(m, 220).buffer(r*.56-.7, 14)).intersection(t)]]
            h.boog(m, 220, r-1, 'r1.6+1 o1.6+.8 r1.8+.4', u, zak=.8); h.boog(m, 296, 13.4, 'r1.4+1 o1.4+.8', u, zak=.8); t = Point(m, 296).buffer(13.4, 18).intersection(box(0, 0, 9e3, 296)); venster_h(h, t, [m], 1, u-2, 2, 1, .7, HOUT); bk(h, (m-13.4, 296, m+13.4, 302.4), u-.6, u-3, N); v = box(m-13.4, 302.4, m+13.4, 345); h.deur(v, 2, ((0, .34), (.38, .72), (.77, 1.)), u-2, HOUT, 1.8, 'o1+.7', 1.8, (1, 2)) if deuren else venster_h(h, v, 2, 4, u-2, 2, 1.1, .8, HOUT)
        bk(h, (a, 196, e, 348), u, u-6, N, q); G = sorted([a, *[p for m in X for p in (m-14.6, m+14.6)], e])
        for p, w in zip(G[::2], G[1::2]):
            if w-p < 1: continue
            bk(h, (p, 220, w, 227), u+2, u-1, N); bk(h, (p, 296, w, 302.4), u+2, u-1, N); m = (p+w)/2
            if p > a and w < e: zuiltje(h, m, 254, 227, 2.6, u+3); zuiltje(h, m, 324, 274.4, 3.4, u+5); bk(h, (m-5, 324, m+5, 348), u+10, u-1, N); bk(h, (m-6, 324, m+6, 327.4), u+11, u-1, N); bk(h, (m-4, 255, m+4, 275), u+8.4, u-1, N); h.knop(m, 204.6, 3, 'r.8+.8 o1.2+.8', u, N)
        balus(h, a, e, 246, 256, [(p, w) for p, w in zip(G[::2], G[1::2]) if w-p > 1], 3, u+2, 3)
    hoekvak(g, m0, h0, Um); hoekvak(g, h1, m1, Um); zaal(g, h0, h1, M, Um-6); lig(g, h0-.2, h0+4, Um, Um-7, 196, 348, N); lig(g, h1-4, h1+.2, Um, Um-7, 196, 348, N)
    rond(g, V, lambda h, l, i: (hoekvak(h, .3, 62, 0), hoekvak(h, l-62, l-.3, 0), zaal(h, 62, l-62, [l/2+37.6*k for k in ((-1, 0, 1) if i != 2 else (-2, -1, 0, 1, 2))], -4, 0)), (1, 2, 3))
    lig(g, h0, h1, Um+4, Um-7, 254, 262, N); P = V; y = ring(g, P, 275, 'r1.6+.6 r2+.6 r1+.8'); [(bk(g, (a, 262.6, e, 271), Um, Um-6, N)) for a, e in ((m0, m1),)]; rond(g, V, lambda h, l, i: bk(h, (.3, 254, l-.3, 271), 0, -5, N), (1, 2, 3)); ring(g, P, 264.6, 'r1.4+.8 o1.6+1.6 r1.4+.6 r2.8+3 z3.2+2'); [(lig(g, x-5, x+5, Um+6, Um, 252, 272, N), lig(g, x-6.4, x+6.4, Um+8, Um, 252, 258, N)) for x in Z4]
    # hoofdgestel, attiek met beelden en de afgeknotte kap met schubben
    rond(g, V, lambda h, l, i: (bk(h, (.3 if i else 0, 172, l-.3, 197), 0, -6, N), [bk(h, (l*(j+.12)/n, 180.6, l*(j+.6)/n, 186.4), 2.2, -1, N) for n in (round(l/6.4),) for j in range(n)])); ring(g, V, 197, 'r1.6+.8 r2+.7 r1.2+.8'); ring(g, V, 189, 'r2.2+1.2 r6-.6 o2+2 r1.4+1.4 r3+4 z3.4+2.4')
    rond(g, V, lambda h, l, i: balus(h, 1, l-1, 156.4, 171.4, [(1, 18), (44, 62), (l-62, l-44), (l-18, l-1), *([(62+37.4*(j+1)-3.6, 62+37.4*(j+1)+3.6) for j in range(4)] if i in (0, 2) else [(l/2-3.6, l/2+3.6)])], 3.2, 0, 5)); lig(g, m0+3, m1-3, Um-4, -Dm+4, 169, 171, LOOD)
    for x in (394.4, 437, 442.4, *Z4, 2*c-442.4, 2*c-437, 2*c-394.4): beeldje(g, x, 156.4, 22, Um-3, 1 if x < c else -1)
    schilddak(g, (411, 2*c-411, Um-8, -Dm+8), 168, (488.4, 2*c-488.4, -44, -Dm+74), 110, 8, 7, LEI, 'spits', 2.2, LOOD, LOOD, 1.6); T = [(488.4, -44), (2*c-488.4, -44), (2*c-488.4, -Dm+74), (488.4, -Dm+74)]; ring(g, T, 110, 'r3+1.6 r2-.8 r1.4+.8', LOOD); kam(g, T, 103.6, 9, 4.4); [(draaisel(g, x, u, [(1.4, 92), (2.4, 95), (1.6, 98), (3.4, 106), (3.4, 110)], LOOD), spies(g, x, 93, 75, u, .8, [(88, 2)])) for x, u in T]
    # terras, bordestrap en vloeren
    rond(g, V, lambda h, l, i: bk(h, (-.0, 343, l, 368), 1.6, -4, N)); ring(g, V, 349, 'r2+3.4 r2.4+1 z2+.6'); ring(g, V, 361, 'r3+2.6'); lig(g, h0-2, h1+2, Um+14, Um, 344, 368, N); trap_h(g, 489, 2*c-489, Um+14, 344, 368, 8, 3.6, N); [bk(g, [(c+s*53, 345), (c+s*60, 345), (c+s*76, 357), (c+s*76, 368), (c+s*53, 368)], Um+40, Um+14, N) for s in (-1, 1)]; vloeren(g, m0, m1, Dm, (347, 262), Um); vloeren(g, x0, m0, D, (347,)); vloeren(g, m1, x1, D, (347,))


def rooster_(h, m, u, w=9., y0=353., y1=364.):
    """Een keldervenster met een smeedijzeren rooster."""
    bk(h, (m-w, y0, m+w, y1), u-1.4, u-2.4, ZWART); n = round(2*w/3)
    [bk(h, (m-w+2*w*i/n-.3, y0, m-w+2*w*i/n+.3, y1), u+.6, u-.2, STAAL) for i in range(1, n)]; [bk(h, (m-w, y, m+w, y+.7), u+.9, u-.3, STAAL) for y in (y0+(y1-y0)*.3, y0+(y1-y0)*.7)]


# ---- 2: het universiteitsgebouw te Straatsburg ----
def fig_2(g):
    c, D, Dp, Dm, Up, Um = 542.5, 88., 104., 132., 10., 24.; x0, L1, m0 = 104.4, 209.4, 451.4; x1 = 2*c-x0

    def onder(h, a, e, M, u=0., d=4.):
        """Souterrain en begane grond in blokwerk, met getoogde vensters."""
        q = [boograam(h, m, 6, 591, 568, u, 2, [568, 578], 'r2.6+.6', zak=1.4, st=1, sluit=1.6) for m in M]; k = [box(m-3, 600, m+3, 608.6) for m in M]; blokwerk(h, (a, 554, e, 591.6), 9, 10.5, u, [v.buffer(2.4) for v in q], d=d); blokwerk(h, (a, 596, e, 610), 3, 10.5, u+1, k, d=d+1); [venster_h(h, v, 2, 1, u-.6, 2, .9, .6, HOUT) for v in k]; bk(h, (a, 609.6, e, 613), u+2, u-d, N)
        for m in M: bk(h, (m-7.6, 585.6, m+7.6, 588), u+1, u-1, N); bk(h, (m-7, 588, m+7, 591.4), u+.4, u-1, N)

    def boven(h, a, e, M, u=0., d=4., r=7.4, dicht=0.):
        """De hoofdverdieping: bogen op smalle pijlers met een zuil voor elke pijler."""
        q = [boograam(h, m, r, 545.4, 522, u, 2, [522, 534], 'r1.2+.8 r1.8+.5', imp=2.4, zak=1.6, st=1) for m in M]; bk(h, (a, 509, e, 548), u, u-d, N, q); s = (M[1]-M[0]) if len(M) > 1 else 24.; P = [M[0]-s/2, *[m+s/2 for m in M]]
        for p in P: zuiltje(h, p, 544, 510.4, 1.7, u+2.2); bk(h, (p-2.9, 543.6, p+2.9, 552), u+4.8, u-1, N)
        for m in M: bk(h, (m-r-1, 545, m+r+1, 547), u+1.6, u-1, N); h.paneel((m-7, 547.4, m+7, 551.4), 'o.8+.6', u)
        bk(h, (a, 546, e, 553), u, u-d, N)

    def fries(h, a, e, u=0., d=4., y=500., n=0):
        """Het fries van de kroonlijst met kleine vierkante vensters."""
        bk(h, (a, y, e, y+11), u, u-d, N); n = n or round((e-a)/5.9); w = (e-a)/n; [(bk(h, (a+i*w+w*.18, y+3, a+i*w+w*.82, y+7), u+.05, u-1, N), bk(h, (a+i*w+w*.82, y+1.4, a+(i+1)*w+w*.18, y+8.6), u+1.4, u-1, N)) for i in range(n-1)]

    def verdiep(h, l, M, u=0., d=4., a=.3, e=None):
        e = l-.3 if e is None else e; onder(h, a, e, M, u, d); fries(h, a, e, u, d)
    Mw = [226+23.62*i for i in range(10)]; Mp = [135.2, 159, 183]; V = [(m0, Um), (2*c-m0, Um), (2*c-m0, -Dm), (m0, -Dm)]
    for s in (-1, 1):
        z = (lambda v: v) if s < 0 else (lambda v: 2*c-v); w0, w1 = sorted((z(L1), z(m0))); p0, p1 = sorted((z(x0), z(L1))); W = sorted(map(z, Mw)); Q = sorted(map(z, Mp)); verdiep(g, 0, W, 0, 4, w0, w1); boven(g, w0, w1, W)
        A_ = [(w0, 0), (w1, 0), (w1, -D), (w0, -D)]; rond(g, A_, lambda h, l, i: (verdiep(h, l, M := [l-(m-w0) for m in W[::-1]]), boven(h, .3, l-.3, M)), (2,))
        # het hoekpaviljoen
        V2 = [(p0, Up), (p1, Up), (p1, -Dp), (p0, -Dp)]; verdiep(g, 0, Q, Up, 14, p0, p1); zij = (2, 3) if s < 0 else (1, 2)
        def paviljoen(h, a, e, M, u, d):
            boven(h, M[0]-12, M[-1]+12, M, u, d); [blokwerk(h, (p, 509, q, 548), 10, 9, u, d=d) for p, q in ((a, M[0]-12), (M[-1]+12, e))]; bk(h, (a, 547, e, 553), u, u-d, N); [pil(h, p-1.7, p+1.7, 548, 509, u+1.6, 2) for p in (a+3.4, e-3.4)]
        paviljoen(g, p0, p1, Q, Up, 14); rond(g, V2, lambda h, l, i: (verdiep(h, l, M := [l/2+24*k for k in (-1, 0, 1)]), paviljoen(h, .3, l-.3, M, 0, 4)), zij)
        P = [(p0, Up), (p1, Up), (p1, 0), (w1, 0), (w1, -D), (p1, -D), (p1, -Dp), (p0, -Dp)] if s < 0 else [(w0, 0), (p0, 0), (p0, Up), (p1, Up), (p1, -Dp), (p0, -Dp), (p0, -D), (w0, -D)]
        for y, l in ((597.4, 'r1.4+1 o1.6+1.4 r1.6+.4 z1.4+.4'), (557, 'r1.2+.8 o1.6+1.4 r1.4+.8 z1+.6'), (511.4, 'r1+.8 r1.2+.6'), (501, 'r1+1 r.8+2.4 z2+1.6')): ring(g, P, y, l, zak=3)
        # attiek en kussenkap op het paviljoen, het lage dak op de vleugel
        T = doos(p0+1.4, p1-1.4, Dp-1.4, Up-1.4); rond(g, T, lambda h, l, i: (bk(h, (.3 if i else 0, 484, l-.3, 498), 0, -4, N), [h.paneel((l/2+24*k-9.6, 486.6, l/2+24*k+9.6, 493.6), 'o1.2+1', 0) for k in (-1, 0, 1)], [bk(h, (x-2.2, 484, x+2.2, 497), 1, -1, N) for x in (l/2-36, l/2-12, l/2+12, l/2+36)], [bk(h, [(x-2.6, 484), (x, 479), (x+2.6, 484)], 1, -1.4, N) for x in (l/2-36, l/2-12, l/2+12, l/2+36, 3, l-3)])); ring(g, T, 485.6, 'r.8+.6 r1.4+1', zak=3)
        b = ((p0+p1)/2-24.6, (p0+p1)/2+24.6); R_ = (*b, -26, -Dp+36); kussen(g, (p0+7.6, p1-7.6, Up-7.6, -Dp+7.6), 484, R_, 461, 6, LOOD, 6); E = [(R_[0], R_[2]), (R_[1], R_[2]), (R_[1], R_[3]), (R_[0], R_[3])]; y = ring(g, E, 462, 'r2+.8 r2-.8 o1.6+1.4 r1.2+1', LOOD); schilddak(g, (R_[0]-1, R_[1]+1, R_[2]+1, R_[3]-1), y+.4, (sum(b)/2-1, sum(b)/2+1, -46, -Dp+56), 450.6, 0, 5, LOOD, leien_=0); kam(g, E, y, 4.4, 5); cu = (R_[2]+R_[3])/2; draaisel(g, sum(b)/2, cu, [(1, 440), (1.8, 442), (1.4, 445), (4.4, 449), (4.4, 452)], LOOD); spies(g, sum(b)/2, 441, 421, cu, .7, [(434, 1.6), (429, 1.2)]); vlaggetje(g, sum(b)/2+1, 426.6, cu, 1, 5, 4)
        for u0, u1, k in ((4, -D/2, 1), (-D-4, -D/2, -1)): dakschild(g, [(w0-3, u0, 496.6), (w1+3, u0, 496.6), (w1+3, u1, 483), (w0-3, u1, 483)], 6, 4.6, LEI, 'recht', 1.4)
        lig(g, w0, w1, -D/2+1, -D/2-1, 481.8, 484, LOOD); [draaisel(g, (W[i]+W[i+1])/2, 3, [(.4, 494), (1.7, 495), (1.9, 496.6), (1.2, 498)], N) for i in range(9)]
    # het middenrisaliet: vijf bogen op zuilen tussen twee vakken met nissen, de voorhal ligt terug
    Mc = [c+24.2*k for k in (-2, -1, 0, 1, 2)]; Zc = [c+24.2*(k-.5) for k in range(-2, 4)]; i0, i1 = 479., 2*c-479
    hal = [poort(m-9.6, m+9.6, 600.4, 570) for m in Mc]; bk(g, (i0, 554, i1, 601), Um, Um-6, N, hal); [g.boog(m, 570, 9.6, 'r1.4+1 r1.6+.6', Um, zak=.6) for m in Mc]
    for z in Zc: [zuiltje(g, z+k, 600, 569, 1.6, Um+1.4) for k in (-2, 2)] if i0+5 < z < i1-5 else zuiltje(g, z, 600, 569, 1.7, Um+1.4); bk(g, (z-4.4, 554, z+4.4, 569), Um+3.4, Um-1, N) if i0+5 < z < i1-5 else None
    Hd = [poort(m-7, m+7, 600, 570) for m in Mc]; bk(g, (i0, 554, i1, 601), Um-34, Um-37, WIT, Hd); [(boograam(g, m, 7, 572, 570, Um-34, 2, 1, None), g.deur((m-7, 572, m+7, 600), 2, ((0, .5), (.56, 1.)), Um-35, HOUT, 1.4, 'o.7+.6', 1.4, (1,))) for m in Mc]; [lig(g, a, e, Um, Um-37, 554, 601, N) for a, e in ((i0-4, i0), (i1, i1+4))]; lig(g, i0, i1, Um-6, Um-34, 554, 557, WIT); lig(g, i0, i1, Um, Um-37, 600, 603, N)
    boven(g, i0, i1, Mc, Um, 6); bk(g, (i0, 494, i1, 511), Um, Um-6, N)
    for z in Zc: bk(g, (z-3.4, 496, z+3.4, 512), Um+1.4, Um-1, N); bk(g, (z-3.8, 494.6, z+3.8, 498.6), Um+4.4, Um-1, N); pil(g, z-1.6, z+1.6, 512, 498.6, Um+3, 3)
    g_ = sierwerk(B_136, 'schild 2', (485, 495, 504, 510), klein=.5); [bk(g, schuif_(g_, 24.2*k), Um+1, Um-.4, N, klein=.15) for k in range(5)]
    for a, e, m in ((m0, i0, 467.4), (i1, 2*c-m0, 2*c-467.4)):
        n1, n2 = poort(m-4, m+4, 546, 530), poort(m-4.4, m+4.4, 594, 574); blokwerk(g, (a, 508, e, 548), 10, 9, Um, [n1.buffer(3)], d=6); blokwerk(g, (a, 554, e, 591.6), 9, 9, Um, [n2.buffer(3)], d=6); bk(g, (a, 494, e, 508.4), Um, Um-6, N); bk(g, (a, 547, e, 555), Um, Um-6, N); bk(g, (a, 591, e, 597), Um, Um-6, N); blokwerk(g, (a, 596, e, 610), 3, 9, Um+1, d=7); bk(g, (a, 609.6, e, 613), Um+2, Um-6, N)
        for n, v in ((n1, 541), (n2, 590)): bk(g, n.buffer(3).difference(n), Um+1.2, Um-6, N); bk(g, n.buffer(.4), Um-5, Um-6.2, N); beeldje(g, m, v, 17, Um-1.4, 1, sokkel=3); kapje(g, m-6, m+6, n.bounds[1]-1.6, 'r1.2+.8 o1.2+1.2 z1+.6', Um+1.2)
        for p in (a+3, e-3): pil(g, p-2, p+2, 548, 495, Um+1.8, 2)
        g.paneel((m-7, 601, m+7, 606), 'o1.2+1', Um+1)
    def zij(h, l, i):
        n = 5; M = [l*(k+.5)/n for k in range(n)] if i != 2 else [l/2+24.2*k for k in range(-3, 4)]; onder(h, .3, l-.3, M); boven(h, .3, l-.3, M); bk(h, (.3, 494, l-.3, 510), 0, -4, N)
    rond(g, V, zij, (1, 2, 3)); rond(g, V, lambda h, l, i: fries(h, .3 if i else 0, l-.3, 0, 5, 483.4, 31 if i in (0, 2) else 0))
    for y, l in ((597.4, 'r1.4+1 o1.6+1.4 r1.6+.4 z1.4+.4'), (557, 'r1.2+.8 o1.6+1.4 r1.4+.8 z1+.6')): [ring(g, w, y, l, dicht=0, zak=3) for w in ([(m0, -Dm), (m0, Um), (i0-.4, Um)], [(i1+.4, Um), (2*c-m0, Um), (2*c-m0, -Dm)])]
    ring(g, V, 495.4, 'r1+.8 r1.2+.6'); ring(g, V, 484.6, 'r1+1 r1+2.6 o1.6+1.2 z1.6+1.2'); balus(g, i0, i1, 545, 554, [(z-3, z+3) for z in Zc], 2.4, Um+3.4, 3)
    # attiek met groepen, de grote kussenkap en de vlaggenstok
    T = doos(m0+3, 2*c-m0-3, Dm-3, Um-3); rond(g, T, lambda h, l, i: (bk(h, (.3 if i else 0, 465, l-.3, 481), 0, -5, N), [h.paneel((l*k+3, 469, l*k+l/7-3, 476.4), 'o1.2+1', 0) for k in ((j/7) for j in range(7)) if i or not .3 < k < .7])); g.paneel((c-34, 468.6, c+34, 476.8), 'o1.4+1.2', Um-3); ring(g, T, 466.4, 'r1+.8 o1.2+1.4 z1.4+.8', zak=3); [bk(g, [(x-2.6, 463), (x, 457.4), (x+2.6, 463)], Um-2, Um-5, N) for x in (c+24.2*k for k in range(-3, 4))]
    for s in (-1, 1): x = c+s*75; [beeldje(g, x+dx, 480, h_, Um+1.4, k) for dx, h_, k in ((-6, 13, -1), (0, 19, 1), (6, 13, 1))]; lig(g, x-11, x+11, Um+5, Um-3, 478, 481, N)
    R_ = (c-47, c+47, -28, -Dm+52); kussen(g, (m0+9, 2*c-m0-9, Um-9, -Dm+9), 464, R_, 441, 7, LOOD, 6); E = [(R_[0], R_[2]), (R_[1], R_[2]), (R_[1], R_[3]), (R_[0], R_[3])]; y = ring(g, E, 442, 'r2+.6 r4-.8 o2+1.6 r1.6+1 r1.4-.6', LOOD); schilddak(g, (R_[0]-1, R_[1]+1, R_[2]+1, R_[3]-1), y+.4, (c-10, c+10, -52, -Dm+78), 425.6, 0, 5, LOOD, leien_=0); kam(g, E, y, 6, 7.4); [(draaisel(g, x, u, [(1.4, 420), (2.2, 423), (1.4, 426), (2.6, 430), (2.6, 434)], LOOD), spies(g, x, 421, 412, u, .6, [(418, 1.8)])) for x, u in E]
    cu = (R_[2]+R_[3])/2; draaisel(g, c, cu, [(1, 411), (2, 415), (1.4, 418), (5.6, 425), (5.6, 428)], LOOD); spies(g, c, 412, 380, cu, .7, [(408, 1.4)]); bk(g, [(c+.8, 386), (c+7, 388), (c+13, 385.6), (c+20.6, 387), (c+17.4, 392), (c+20.6, 397.6), (c+13, 396.4), (c+7, 399), (c+.8, 397)], cu+.35, cu-.35, PAN)
    trap_h(g, i0+1, i1-1, Um, 601, 613, 5, 3.6, N); vloeren(g, m0, 2*c-m0, Dm, (552,), Um)


# ---- 3: een raadhuis met een ingebouwde toren ----
def fig_3(g):
    c, D, Ut = 252.6, 140., 14.; x0, x1 = 102., 2*c-102; t0, t1 = c-30.6, c+30.6; Ml = [123., 150.8, 178.6, 206.2]; M = Ml+[2*c-m for m in Ml[::-1]]; V = doos(x0, x1, D)

    def bovenraam(h, m, u=0., mat=N):
        """Het verdiepingvenster: een steen met een driepas, een getoogde strek en zuiltjes in de dagkanten."""
        q = poort(m-5.6, m+5.6, 1048, 1031); venster_h(h, q, 2, [1031, 1040], u-2, 2, 1, .6, HOUT); bk(h, (m-9, 1020, m+9, 1048), u-.4, u-4, mat, [q]); [zuiltje(h, m+s*7.4, 1047, 1030, 1.2, u+.2) for s in (-1, 1)]; [h.knop(m+s*6, 1023.6, 1.4, 'k.6+.6', u-.4, mat) for s in (-1, 1)]
        b = Polygon([(m-9, 1020), (m-11.4, 1014.6), *[(m-11.4+22.8*i/10, 1014.6-3.2*math.sin(math.pi*i/10)) for i in range(1, 10)], (m+11.4, 1014.6), (m+9, 1020), *[(m+9-18*i/10, 1020-1.8*math.sin(math.pi*i/10)) for i in range(1, 10)]]); bk(h, b, u+1.6, u-1, mat); return box(m-9, 1020, m+9, 1048)

    def beneden(h, a, e, M, u=0., d=5.):
        """De begane grond in zware lagen die naar beneden uitlopen, met waaiers van gewelfstenen boven de bogen."""
        q = [boograam(h, m, 7, 1102, 1081, u, 2, [1081, 1091], None, st=1.1) for m in M]; [h.boogstenen(m, 1081, 7.4, 17, 7, 9, 170, 10, .5, N, u+1) for m in M]; rijen(h, a, e, 1064, 1103, 7, u, N, .9, [v.buffer(1) for v in q]+[Point(m, 1081).buffer(17.4).intersection(box(0, 0, 9e3, 1081)) for m in M], d, .8); bk(h, (a, 1064, e, 1103), u-1.4, u-d, MORTEL, q)
        X = [a, *[v for m in M for v in (m-9, m+9)], e]; bk(h, (a, 1103, e, 1120), u, u-d, N); [(h.paneel((m-7.4, 1107, m+7.4, 1116), 'o1.4+1.1', u+.6), bk(h, (m-10, 1103, m+10, 1119), u+.6, u-1, N), bk(h, (m-10.6, 1101.6, m+10.6, 1104.4), u+2, u-1, N)) for m in M]
        k = [box(m-6, 1123, m+6, 1129) for m in M]; rijen(h, a, e, 1119.6, 1136.4, 2, u+2.4, N, 1, k, d+2, .8); [venster_h(h, v, 3, 1, u+.8, 2, .8, .6, STAAL) for v in k]
    def muur(h, a, e, M, u=0., d=5.):
        q = [bovenraam(h, m, u) for m in M]; stenen_h(h, h.vorm((a, 1011, e, 1049)).difference(unary_union([v.buffer(.2) for v in q]+[Polygon([(m-11.6, 1014), (m+11.6, 1014), (m+9, 1020.4), (m-9, 1020.4)]) for m in M])), 2.4, 7.6, u, 3, BAK, voeg=.4, y0=1011); bk(h, (a, 1011, e, 1049), u-2.6, u-d, BAK, q); beneden(h, a, e, M, u, d)
        bk(h, (a, 998, e, 1012), u, u-d, N); n = round((e-a)/8.6); [h.knop(a+(e-a)*(i+.5)/n, 1005.4, 2.6, 'r.8+1 k1+.6', u, N) for i in range(n)]; [bk(h, (a+(e-a)*i/n-.7, 1001, a+(e-a)*i/n+.7, 1011), u+1.4, u-1, N) for i in range(1, n)]
    def hoekblok(h, a, e, s): [bk(h, (a if s > 0 else e-(12 if i % 2 else 9), 1012+i*4.1, a+(12 if i % 2 else 9) if s > 0 else e, 1015.7+i*4.1), .8, -3, N) for i in range(9)]
    muur(g, x0, t0, Ml); muur(g, t1, x1, [2*c-m for m in Ml[::-1]]); hoekblok(g, x0, t0, 1); hoekblok(g, t1, x1, -1); rond(g, V, lambda h, l, i: (muur(h, .3, l-.3, [l*k for k in ((.14, .38, .62, .86) if i != 2 else [(j+.5)/9 for j in range(9)])]), hoekblok(h, 0, l, 1), hoekblok(h, 0, l, -1)), (1, 2, 3))
    s0 = sierwerk(B_136, 'fries 3', (113, 1054.6, 216, 1062.6), klein=.7); [bk(g, w, .9, -.4, N, klein=.2) for w in (s0, schuif_(s0, 2*c-329))]
    O = [(t1, 0), (x1, 0), (x1, -D), (x0, -D), (x0, 0), (t0, 0)]; W_ = [(x0, -D), (x0, 0), (t0, 0)]; E_ = [(t1, 0), (x1, 0), (x1, -D)]; A_ = [(x1, -D), (x0, -D)]
    rond(g, V, lambda h, l, i: bk(h, (.3 if i else 0, 1048, l-.3, 1065), 0, -5, N))
    for y, l in ((1054.6, 'r1.2+1 o1.6+1.4 r1.2+.8'), (1065, 'r1+1 r1.2-.6'), (1002, 'r1+.8 o1.2+1.2 r.8+.6 r1.4+3 z2+1.6'), (1012, 'r1+.8 r1+.6'), (1121, 'r1.4+2.6 z1.2+.6')): ring(g, [*E_, *W_], y, l, dicht=0, zak=3)
    # het schilddak met loden kam, piramidale dakvensters en kleine luchtkapjes
    yv, yt = 998., 941.; B = (x0-6, x1+6, 6, -D-6); T = (141, 2*c-141, -46, -D+46); schilddak(g, B, yv, T, yt, 6, 5, LEI, 'recht', 2.); E = [(T[0], T[2]), (T[1], T[2]), (T[1], T[3]), (T[0], T[3])]; ring(g, E, yt+1, 'r3+1 r2+.6 r5-1', LOOD); kam(g, E, 932, 4.6, 9); [(spies(g, x, 934, 895, u, .8, [(922, 1.8), (912, 1.2)]), vlaggetje(g, x+1, 902, u, 1, 8, 4)) for x, u in E]
    def koekoek(h, m, y, f, b=5.4, hg=16., sp=17.):
        """Een dakvenster met een spitse helm; f(y) is de uitsprong van het dakvlak op die hoogte."""
        u = f(y)+1.4; q = box(m-b*.62, y-hg, m+b*.62, y-1); bk(h, (m-b, y-hg-1, m+b, y), u, u-3, HOUT, [q]); venster_h(h, q, 2, 2, u-.8, 1.6, .8, .5, HOUT); lig(h, m-b, m+b, u-3, f(y-hg)-3, y-hg-1, y, HOUT); bk(h, (m-b-1, y-1.4, m+b+1, y), u+1, u-3, HOUT); uk = u-b*.8
        schilddak(h, (m-b-2.4, m+b+2.4, u+2.4, u-b*2), y-hg-1, (m-.4, m+.4, uk, uk-.8), y-hg-sp, 4, 3.4, LEI, 'recht', 1.2, LOOD, 0, .7); spies(h, m, y-hg-sp+1, y-hg-sp-5, uk-.4, .5, [(y-hg-sp-1.4, 1)])
    fv = lambda y: 6-(yv-y)*(52/57); fz = lambda y: 6-(yv-y)*(45/57)
    for m in (150.8, 178.4, 205.6): [(koekoek(g, x, 992, fv), koekoek(g, x, 953, fv, 3, 5, 8)) for x in (m, 2*c-m)]
    rond(g, V, lambda h, l, i: [koekoek(h, l*k, 992, fz if i != 2 else fv) for k in ((.34, .66) if i != 2 else (.2, .4, .6, .8))], (1, 2, 3)); vloeren(g, x0, x1, D, (1100, 1050))
    # de toren: hoekpijlers in lagen, portaal, dubbel venster met een beeld, sierveld en een drielicht
    Tn = [(t0, Ut), (t1, Ut), (t1, -47.2), (t0, -47.2)]; q = [boograam(g, c+s*12.4, 6, 1047, 1031, Ut-3, 2, [1031], 'r1.2+.8 r1.2+.4', st=1) for s in (-1, 1)]+[boograam(g, c+k*12.4, 4.6, 992, 979, Ut-3, 2, [979], 'r1+.8 r1+.4', st=.9) for k in (-1, 0, 1)]
    for p, e in ((t0, t0+11), (t1-11, t1)): rijen(g, p, e, 968, 1050, 19, Ut, N, .7, d=8); rijen(g, p, e, 1050, 1120, 12, Ut+.8, N, .9, d=9, verloop=.6); rijen(g, p, e, 1119.6, 1136.4, 2, Ut+3, N, 1, d=11)
    deur = poort(c-10, c+10, 1118, 1088); bk(g, (t0+11, 968, t1-11, 1050), Ut-3, Ut-8, N, q); bk(g, (t0+11, 1050, t1-11, 1118.4), Ut-3, Ut-8, N, [deur]); bk(g, sierwerk(B_136, 'veld 3', (234.6, 994, 270.4, 1019.6), klein=.6), Ut-1.6, Ut-3.4, N, klein=.2); bk(g, box(t0+11, 993, t1-11, 1021).difference(box(t0+12.6, 994.6, t1-12.6, 1019.4)), Ut-1.2, Ut-4, N); beeldje(g, c, 1044, 20, Ut-1, 1, sokkel=3); [zuiltje(g, c+k*6.2, 992, 978, 1.1, Ut-2.2) for k in (-3, -1, 1, 3)]
    g.boog(c, 1088, 10, 'r1.4+1.2 o1.6+.8 r1+.4', Ut-3, zak=.6); venster_h(g, Point(c, 1088).buffer(10).intersection(box(0, 0, 9e3, 1088)), 1, 1, Ut-5, 2, 1.2, .5, HOUT, lood=2.4); g.deur((c-10, 1088, c+10, 1118), 2, ((0, .3), (.35, .64), (.69, 1.)), Ut-5, HOUT, 2, 'o1.2+.8', 1.8, (1, 2)); [(pil(g, c+s*14.6-2.6, c+s*14.6+2.6, 1108, 1069, Ut, 4, groef=2), bk(g, (c+s*14.6-4, 1108, c+s*14.6+4, 1120), Ut+1.6, Ut-4, N)) for s in (-1, 1)]; t = kapje(g, c-19.6, c+19.6, 1069.4, 'r1.6+.8 r3.4 o1.2+1.2 r1.2+1.6 z1.2+.8', Ut+1); fronton_(g, c-23, c+23, t, 1051, Ut+5, 2.6, d=7)
    trap_h(g, c-17, c+17, Ut+3, 1118, 1136, 6, 4, N); rond(g, Tn, lambda h, l, i: (rijen(h, .3, l-.3, 968, 1000, 7, 0, N, .7, d=5)), (1, 3))
    for y, l in ((968.6, 'r1.4+1 r2.4+.6'), (957, 'r3+.4 r2+.8'), (944.6, 'r1.6+1.6 o2+2.4 r2+1.2 z1.4+.8')): ring(g, Tn, y, l)
    [lig(g, t0-.3, t1+.3, Ut+.3, -47.4, y0, y1, N) for y0, y1 in ((951, 966), (937, 951))]; [bk(g, [(p, 942), (p+s*4, 942), (p+s*4, 948), (p+s*1.4, 956), (p+s*1.4, 966), (p, 968)], u, u-6, N) for p, s in ((t0, -1), (t1, 1)) for u in (Ut, -20)]; [g.paneel((c-24+16*k+1.4, 953, c-24+16*k+14.6, 963), 'o1.2+1', Ut+.3) for k in range(3)]
    cu = (Ut-47.2)/2; r = 27.6
    def acht(R, doe): 
        z = R*math.tan(math.pi/8)
        for i in range(8): t = math.radians(45*i); p, s = math.cos(t), math.sin(t); wandvlak(g, (c+R*s-z*p, cu+R*p+z*s), (c+R*s+z*p, cu+R*p-z*s), lambda h, l, i=i: doe(h, l, i))
    def klokkamer(h, l, i):
        if i % 2: q = boograam(h, l/2, 4.4, 930, 912, 0, 1, 7, 'r1.2+.8 r1.4+.4', st=.9); bk(h, (0, 897, l, 938), 0, -3, N, [q])
        else: bk(h, (0, 897, l, 938), 0, -3, N); bk(h, (l/2-9.6, 906, l/2+9.6, 927), 1, -1, N); uurwerk(h, l/2, 916.6, 7, 1)
        bk(h, (0, 884, l, 898), .4, -3, N); [h.knop(l*k, 891, 2.4, 'r.8+1 k1+.6', .4, N) for k in (.2, .5, .8)]
    acht(r, klokkamer); draaisel(g, c, cu, [(r+1, 881.6), (r+3.4, 883), (r+3.4, 885), (r+1, 886.4), (r, 887)], N, 8); draaisel(g, c, cu, [(r+.6, 896.4), (r+1.8, 897.4), (r+.4, 899)], N, 8); spits_h(g, c, cu, 8, [(17.4, 870), (21, 875), (r+4, 882.4)], 5, 4); lig(g, c-20, c+20, cu+20, cu-20, 926, 940, N)
    acht(17, lambda h, l, i: (bk(h, (0, 853, l, 871), 0, -2, HOUT, [box(2, 856, l-2, 868.6)]), [bk(h, (1.4, 856.4+k*2.1, l-1.4, 857.8+k*2.1), -.6, -1.8, HOUT) for k in range(6)])); spits_h(g, c, cu, 8, [(1.6, 757), (3.6, 777), (14.4, 844), (21, 852.6)], 5, 4.4); draaisel(g, c, cu, [(3, 772.6), (5.6, 774), (5.6, 776.6), (4, 779)], LOOD, 8)
    for i in range(8): t = math.radians(45*i); x, u = c+16.4*math.sin(t), cu+16.4*math.cos(t); i % 2 == 0 and (draaisel(g, x, u, [(.3, 833), (3.8, 842.6), (3.8, 844), (3, 846)], LEI, 4), spies(g, x, 834, 825, u, .4, [(828.6, 1)]))
    spies(g, c, 762, 706, cu, .9, [(752, 2.6), (744, 1.4), (728, 1.2)]); vlaggetje(g, c+1, 714.6, cu, 1, 13, 5); [steel(g, [(c, 740), (c+s*5, 737), (c+s*9.6, 740)], .7, .4, cu, 1, STAAL) for s in (-1, 1)]


def uurwerk(h, x, y, r, u):
    """Een wijzerplaat met een ring, uurstreepjes en wijzers."""
    bk(h, Point(x, y).buffer(r, 16), u+.4, u-.4, WIT); bk(h, Point(x, y).buffer(r+1.6, 16).difference(Point(x, y).buffer(r-.2, 16)), u+1.4, u-.4, N)
    [bk(h, LineString([(x+r*.72*math.cos(a), y+r*.72*math.sin(a)), (x+r*.9*math.cos(a), y+r*.9*math.sin(a))]).buffer(.28, cap_style=2), u+.8, u+.3, ZWART, klein=.05) for a in (math.pi*k/6 for k in range(12))]; [bk(h, LineString([(x, y), (x+r*k*math.cos(a), y-r*k*math.sin(a))]).buffer(w, cap_style=2), u+q, u+q-.4, ZWART, klein=.05) for k, a, w, q in ((.7, 1.57, .3, .8), (.48, .5, .4, 1.3))]


# ---- 4: een Amerikaans woonhuis tussen twee buren ----
def fig_4(g):
    c, D = 542.6, 150.; x0, x1 = 484., 601.4; Ub = 16.; Uk, Um = 17., 19.
    # de gemene muren in metselwerk, met een dekzerk
    rond(g, [(478.4, 1), (606.8, 1), (606.8, -D), (478.4, -D)], lambda h, l, i: stenen_h(h, [(0, 736.4, l, 1136)], 5, 14.6, .9, 1.6, BAK, .6, 1136), (1, 3)); [stenen_h(g, [(a, 736.4, e, 1136)], 5, 11.2, 1.8, 1.4, BAK, .6, 1136) for a, e in ((478.4, x0), (x1, 606.8))]
    [lig(g, a, e, 1, -D, 736, 1136, BAK) for a, e in ((478.4, x0), (x1, 606.8))]; [lig(g, a, e, 1.8, -D-.8, y, y+5, N) for a, e in ((477.6, x0+.6), (x1-.6, 607.6)) for y in (732,)]

    def smal(h, m, w, y0, y1, u, ny=2): q = box(m-w, y0, m+w, y1); venster_h(h, q, 1 if w < 8 else 2, ny, u-1.4, 2, 1.1, .7, HOUT); bk(h, box(m-w-2, y0-2.4, m+w+2, y1).difference(q), u+.8, u-1, N); return q
    # voorgevel: souterrein met boog, bordes, twee getoogde openingen, drie verdiepingen
    kb = poort(572, 588.4, 1136.4, 1117, 1111.4); blokwerk(g, (x0, 1108, x1, 1136.4), 5, 22, 0, [kb.buffer(1), box(488, 1100, 525, 1137)]); bk(g, (488, 1100, 525, 1137), -1, -4, N); g.boogstenen(580.2, 1123, 10, 17, 5, 13.6, 150, 30, .5, N, 1); boograam(g, 580.2, 8.2, 1136.4, 1117, 13, 2, [1117], None, top=1111.4)
    oL, oR = poort(492, 520, 1101, 1050.6, 1045), poort(566.4, 594.4, 1088, 1050.6, 1045); kl = box(537, 1072, 548, 1089); bk(g, (x0, 1031, x1, 1109), 0, -6, N, [oL, oR, kl]); venster_h(g, kl, 1, 2, -2, 2, 1.1, .7, HOUT); venster_h(g, oR, 2, [1056], -2.4, 2.4, 1.3, .9, HOUT); g.deur((495, 1058, 517, 1101), 2, ((0, .5), (.55, 1.)), -22, HOUT, 2, 'o1.2+.8', 1.8, (1,)); bk(g, (490, 1040, 522, 1101), -21, -24, WIT, [box(495, 1058, 517, 1101), box(495, 1048, 517, 1056)]); venster_h(g, box(495, 1048, 517, 1056), 2, 1, -22, 2, 1, .6, HOUT); [lig(g, a, e, -5, -24, 1040, 1101, N) for a, e in ((488, 491.8), (520.2, 524))]; lig(g, 491, 521, -1, -24, 1100, 1103, N)
    for o in (oL, oR): b = list(o.exterior.coords)[2:-1]; q = LineString(b); m = o.centroid.x; bk(g, q.buffer(4.2, cap_style=2).difference(o).intersection(box(m-17, 0, m+17, 1051)), 2, -1, N); bk(g, q.buffer(1.6, cap_style=2).difference(o).intersection(box(m-17, 0, m+17, 1051)), 2.8, -1, N); draaisel(g, m, 2, [(.3, 1036), (2.2, 1038), (2.8, 1041), (1.6, 1043)], N)
    for x in (486.8, 525.2, 561.6, 598.6): zuiltje(g, x, 1089, 1053, 2.2, 3); bk(g, (x-3.6, 1048.6, x+3.6, 1053), 6, -1, N); bk(g, (x-3.2, 1031, x+3.2, 1049), 2, -1, N); g.knop(x, 1037, 1.8, 'r.6+.6', 2, N)
    # de erker: twee verdiepingen op een kraagstuk, met een pannendak
    E_ = [(503, 0), (503, Ub), (582.4, Ub), (582.4, 0)]; q3 = [((512.4, 20), 5.6), ((542.8, 20), 9.6), ((573, 20), 5.6)]
    for y0, y1 in ((889, 935), (967, 1015)): q = [smal(g, m, w, y0, y1, Ub) for (m, _), w in q3]; bk(g, (503, y0-5, 582.4, y1+3), Ub, Ub-4, N, q); [zuiltje(g, x, y1-1, y0-4, 2.2, Ub+1.4) for x in (527.4, 558.6)]; [pil(g, x-1.6, x+1.6, y1, y0-4, Ub+1.4, 2) for x in (504.8, 580.6)]; [wandvlak(g, a, e, lambda h, l: bk(h, (.3, y0-5, l-.3, y1+3), 0, -4, N, [smal(h, l/2, 4, y0, y1, 0)])) for a, e in (((503, 0), (503, Ub)), ((582.4, Ub), (582.4, 0)))]
    [(bk(g, Polygon([(m-w, y), (m-w*.4, y-2.6), (m, y-5), (m+w*.4, y-2.6), (m+w, y)]), Ub+1.4, Ub-1, N)) for y in (965,) for m, w in ((512.4, 5), (542.8, 10), (573, 5))]
    [lig(g, 504, 581.4, Ub-1, 0, a, e, N) for a, e in ((868, 886), (937, 963), (1016, 1031))]; V3 = [(503, -1), (503, Ub), (582.4, Ub), (582.4, -1)]
    for y, l in ((888, 'r1.6+1 r1+.4'), (878, 'r1.4+.8 o1.6+1.4 r1.4+.8 r2+2.4 z2+1.4'), (939.6, 'r1.4+1.6 z1+.6'), (951, 'r1.4+1 o1.6+1.4 r2+1.4 z1.4+.8'), (963.6, 'r1.2+1 z1+.6')): ring(g, V3, y, l, dicht=0, zak=3); y > 940 and y < 960 and [ring(g, [(a, 0), (e, 0)], y, l, dicht=0, zak=3) for a, e in ((x0, 503), (582.4, x1))]
    for a, e in ((507, 523), (532, 554), (563, 579)): g.paneel((a, 954, e, 960), 'o1+.8', Ub)
    zy = 867.6; [dakschild(g, P, 7.2, 5, PAN, 'spits', 2) for P in ([(498, Ub+6, zy), (587.4, Ub+6, zy), (563.4, 1, 841), (522, 1, 841)], [(498, Ub+6, zy), (522, 1, 841), (498, 1, zy)], [(587.4, Ub+6, zy), (563.4, 1, 841), (587.4, 1, zy)])]; [ligger(g, (a, -Ub-6, zy-.4), (e, -1, 840.6), 1.6, 1.6, PAN) for a, e in ((498, 522), (587.4, 563.4))]
    # muurvlak achter de erker, het raam erboven in een opgaande omlijsting
    bv = smal(g, 543.4, 10.6, 830, 860, Um, 2); bk(g, (x0, 822, x1, 1032), 0, -6, N, [box(520, 822, 567, 862), box(507, 889, 580, 1015)]); bk(g, (521, 822, 566, 868), Um, Um-5, N, [bv]); [lig(g, a, e, Um-5, -6, 822, 868, N) for a, e in ((521, 525), (562, 566))]; [(pil(g, x-2.6, x+2.6, 858, 825.6, Um+1.6, 2, groef=2), g.knop(x, 861, 2, 'r.6+.6', Um, N)) for x in (526.8, 560)]; [bk(g, (x0+3 if s < 0 else 568, y, 518 if s < 0 else x1-3, y+.8), .5, -1, N) for s in (-1, 1) for y in (842, 878, 914)]
    # balkon op het bordes, consoles in het midden
    lig(g, x0-1, x1+1, 14, -4, 1031, 1034, N); ring(g, [(x0, -1), (x0, 11), (x1, 11), (x1, -1)], 1036, 'r1.4+1 o1.6+1.4 r1.6+1.4 z1.4+.8', dicht=0, zak=3); balus(g, x0, x1, 1017, 1031, [(x0, x0+5), (525, 530), (556, 561), (x1-5, x1)], 2.6, 11, 4); [wandvlak(g, a, e, lambda h, l: balus(h, 0, l, 1017, 1031, [], 2.6, 0, 4)) for a, e in (((x0, 0), (x0, 11)), ((x1, 11), (x1, 0)))]
    bk(g, [(528, 1040), (558, 1040), (552, 1052), (549, 1062), (546, 1070), (539, 1070), (536, 1062), (533, 1052)], 7, -1, N); draaisel(g, 542.6, 6, [(13, 1041), (11, 1050), (8, 1058), (7.4, 1063), (4, 1069), (.4, 1072)], N)
    lig(g, 526, x1, 14, 0, 1100, 1108, N); ring(g, [(526, 0), (526, 13), (x1, 13), (x1, 0)], 1108, 'r2+1 z2+.8', dicht=0, zak=3); bk(g, (526, 1108, x1, 1136.4), 13, 0, N, [kb]); blokwerk(g, (526, 1109, 570, 1136.4), 4, 20, 14.4, d=2); balus(g, 526, x1, 1088, 1101, [(526, 565), (x1-6, x1)], 3, 13, 4); g.paneel((529, 1091.6, 546, 1098), 'o1.2+1', 13.1); g.paneel((548, 1091.6, 562, 1098), 'o1.2+1', 13.1)
    # stoep met tien treden
    trap_h(g, 490, 522, 0, 1101, 1136.4, 9, 4, N); [(straal_plank(g, x, 0, 1, Polygon([(0, 1096), (4, 1096), (38, 1130), (38, 1136), (0, 1136)]), 4, N), bk(g, (x-3.6, 1102, x+3.6, 1136.4), 45, 38, N), draaisel(g, x, 41.5, [(.4, 1088), (2.4, 1092), (3.6, 1097), (2.8, 1100), (4.4, 1102)], N)) for x in (487, 525)]
    # kroonlijst, kap met gebogen voet en het dakvenster
    bk(g, (x0, 812, x1, 824), 0, -6, N); g.paneel((530, 814, 556, 819.6), 'o1+.8', Um); bk(g, (521, 806, 566, 822.4), Um, -1, N, [box(530, 814, 556, 819.6)]); lig(g, 530, 556, Um-3, -1, 814, 819.6, N); n = 26; [bk(g, (x0+(x1-x0)*(i+.2)/n, 813.4, x0+(x1-x0)*(i+.7)/n, 818), 3, -1, N) for i in range(n) if not 519 < x0+(x1-x0)*(i+.45)/n < 568]
    for y, l in ((824.6, 'r1.4+1 r1+.4'), (813.4, 'r1.4+.8 o2+2 r1.6+3.4 z2+1.4')): ring(g, [(x0-4, -2), (x0-4, 0), (521, 0), (521, Um), (566, Um), (566, 0), (x1+4, 0), (x1+4, -2)], y, l, dicht=0, zak=2)
    kr = [(500, -26, 742), (490, -12, 790), (482, 2, 805.6)]
    for (a, u, y), (b, w, z) in zip(kr, kr[1:]): dakschild(g, [(2*c-b, w, z), (b, w, z), (a, u, y), (2*c-a, u, y)], 6.4, 4.8, LEI, 'spits', 1.6)
    lig(g, x0+.2, x1-.2, -27, -D+2, 741, 744, LOOD); lig(g, x0, x1, -D+5, -D, 744, 1136, N); [ligger(g, (c+s*(c-a), -u, y-.5), (c+s*(c-b), -w, z-.5), 1.8, 1.8, LOOD) for s in (-1, 1) for (a, u, y), (b, w, z) in zip(kr, kr[1:])]
    V4 = [(499, -24.6), (2*c-499, -24.6), (2*c-499, -60), (499, -60)]; ring(g, V4, 742.6, 'r2+1.4 r3+.8 r2.4+1 z2+.6', LOOD); kam(g, V4, 733, 8, 6.4); [spies(g, x, 731, 700, u, .8, [(717, 1.6), (709, 1.3), (724, 1.4)]) for x, u in V4]
    q = box(532, 766, 554, 794); lig(g, 522.6, 563, Uk, -20, 795.6, 806, N); bk(g, (521.6, 794, 564.6, 797), Uk+1.4, -20, N); bk(g, (525, 759, 561, 795), Uk-1, Uk-5, N, [q]); venster_h(g, q, 2, 2, Uk-2.4, 2, 1.2, .8, HOUT); bk(g, q.buffer(2.4, join_style=2).difference(q).intersection(box(0, 0, 9e3, 794)), Uk, Uk-2, N); lig(g, 525.4, 560.6, Uk-5, -26, 758, 796, LOOD); [pil(g, x-2.4, x+2.4, 794, 760, Uk+1, 3) for x in (526.6, 559.6)]
    y = kapje(g, 522.6, 563.4, 760.6, 'r1.4+.8 o1.4+1 r1.4+.8', Uk+1); vm = Polygon([(521, y+.2), (522, 752), (528, 754), (534, 749.6), (538, 748), (540, 744), (543, 742.6), (546, 744), (548, 748), (552, 749.6), (558, 754), (564, 752), (565, y+.2)]); bk(g, vm, Uk+2, Uk-3, N, [Point(543, 751).buffer(2)]); zadeldak_h(g, 543, 750, [(21, 758.4)], Uk-3, -26, 5, 4, LEI, 'recht', 1.2, vorst=.6); [vloeren(g, x0, x1, D, (yv,)) for yv in (1102, 1032, 948, 866, 806)]
    # achtergevel
    wandvlak(g, (x1, -D), (x0, -D), lambda h, l: [raam_(h, (l*k-9, y, l*k+9, y+40), 0, 2, 3, 2.4) for k in (.22, .5, .78) for y in (760, 832, 900, 968, 1044)])


# ---- 5: een raadhuis met een open bogenhal ----
def fig_5(g):
    c, D, U = 838., 140., 5.; x0, x1 = 698., 2*c-698; a0, a1 = 737., 2*c-737; s_ = 39.8; M = [c+s_*k for k in range(-2, 3)]; Z = [c+s_*(k-.5) for k in range(-2, 4)]; V = doos(x0, x1, D)

    def attiek(h, X, P, a, e, u=0., d=5.):
        """De lage bovenverdieping: vensters tussen gladde velden, met beeldstijlen op de assen."""
        q = [raam_(h, (m-6, 928, m+6, 945), u, 2, 1, 2, .9, dorpel=0, onder=1) for m in X]; bk(h, (a, 915, e, 951), u, u-d, N, q)
        for p in P: pil(h, p-2, p+2, 948, 918, u+1.8, 3); bk(h, (p-3, 947, p+3, 951), u+3, u-1, N); [h.knop(p+s*7, 922.6, 2.6, 'r.8+1', u, N) for s in (-1, 1)]
        for m in X: [h.paneel((min(m+s*9.4, m+s*16.4), 929, max(m+s*9.4, m+s*16.4), 945), 'o1+.8', u) for s in (-1, 1)]

    def hoofd(h, X, P, a, e, u=0., d=5.):
        """De hoofdverdieping met kruisvensters tussen zuilen."""
        q = [box(m-9, 985, m+9, 1031) for m in X]; [(venster_h(h, v, 2, [996, 1006], u-1.6, 2.2, 1.2, 1.2, HOUT), bk(h, box(m-12, 981.4, m+12, 1031).difference(v), u+1, u-1, N), bk(h, (m-13, 978.6, m+13, 981.6), u+2, u-1, N)) for m, v in zip(X, q)]; bk(h, (a, 971, e, 1032), u, u-d, N, q)
        for p in P: zuiltje(h, p, 1030, 975, 3., u+2.4); bk(h, (p-4.6, 1029, p+4.6, 1040), u+6.4, u-1, N); bk(h, (p-4, 962, p+4, 975), u+5, u-1, N); h.knop(p, 966.4, 2.2, 'r.6+.8', u+5, N)
        bk(h, (a, 1031, e, 1041), u, u-d, N); [h.paneel((m-12, 1033, m+12, 1038.6), 'o1+.8', u) for m in X]
    def zijas(h, m, u=0.):
        """De smalle as naast de hal: vier vensters boven elkaar; geeft de openingen."""
        q = [raam_(h, (m-3.4, 978, m+3.4, 985), u, 1, 1, 2, 1, dorpel=0, onder=1), raam_(h, (m-6, 1002, m+6, 1031), u, 2, [1009], 2.4, 1), raam_(h, (m-6, 1056, m+6, 1074), u, 2, 1, 2.4, 1), raam_(h, (m-3.4, 1091, m+3.4, 1108), u, 2, 1, 2, .9)]; kapje(h, m-9.4, m+9.4, 998.6, 'r1.4+.8 o1.4+1.2 z1.2+.8', u); kapje(h, m-6, m+6, 1088.4, 'r1+.6 z1+.6', u); return q
    # zijpartijen en middenpartij van de voorgevel
    for s in (-1, 1):
        m = c+s*118.6; a, e = sorted((c+s*(c-x0), c+s*(c-a0))); q = zijas(g, m); bk(g, (a, 971, e, 1120), 0, -5, N, q); attiek(g, [m], [], a, e); [pil(g, p-3, p+3, 1031, 973, 1.8, 3) for p in (c+s*136.4,)]; [pil(g, p-2, p+2, 948, 918, 1.6, 3) for p in (c+s*136.4,)]; bk(g, (a, 1077, e, 1080.4), 1.8, -1, N); bk(g, (a-.8, 1110, e+.8, 1120), 1.6, -5, N)
    attiek(g, M, Z, a0, a1, U, 10); hoofd(g, M, Z, a0, a1, U, 10)
    O = [poort(m-15.6, m+15.6, 1118.4, 1078) for m in M]; bk(g, (a0, 1052, a1, 1118.4), U, U-8, N, O); [g.boog(m, 1078, 15.6, 'r1.6+1 o1.4+.8', U, zak=.8) for m in M]
    for z in Z[1:-1]: bk(g, (z-5.4, 1074.6, z+5.4, 1079), U+1.6, U-8.6, N); bk(g, (z-5.6, 1110, z+5.6, 1118.4), U+1.4, U-9, N); g.knop(z, 1061, 3.4, 'r.8+1.2 k1+.8', U, N)
    for s in (-1, 1): x = c+s*100.; draaisel(g, x, U+3, [(3.4, 1052), (4.4, 1054), (3, 1057), (3.4, 1066), (4.4, 1068), (3.4, 1070), (3, 1080), (4.4, 1084), (3, 1088), (3.4, 1096), (4.4, 1098), (3, 1101), (3.6, 1106), (4.6, 1108), (4.6, 1110)], N); bk(g, (x-6, 1110, x+6, 1119), U+7, U-1, N)
    # de bogenhal achter de open bogen
    H2 = [box(m-10, 1068, m+10, 1118) for m in M]; bk(g, (a0, 1052, a1, 1119), U-44, U-47, WIT, H2); [g.deur(v, 2, ((0, .26), (.31, .64), (.69, 1.)), U-45, HOUT, 2.2, 'o1.2+.8', 1.8, (1, 2)) for v in H2]; [lig(g, x-2, x+2, U, U-47, 1052, 1119, N) for x in (a0+.4, a1-.4)]; lig(g, a0, a1, U-8, U-44, 1052, 1055, WIT); lig(g, a0-9, a1+9, U+8, U-47, 1118.4, 1122, N)
    def zij(h, l, i):
        n = 4 if i != 2 else 7; X = [l*(k+.5)/n for k in range(n)]; P = [l*k/n for k in range(1, n)]; attiek(h, X, P, .3, l-.3); hoofd(h, X, P, .3, l-.3); q = [raam_(h, (m-8, 1062, m+8, 1106), 0, 2, 3, 2.6, 1) for m in X]; bk(h, (.3, 1040, l-.3, 1120), 0, -5, N, q); bk(h, (-.0, 1110, l, 1120), 1.6, -5, N)
    om(g, V, zij); B = [(x0, 0), (a0, 0), (a0, U), (a1, U), (a1, 0), (x1, 0), (x1, -D), (x0, -D)]
    for a, e, u in ((x0, a0, 0), (a0, a1, U), (a1, x1, 0)): bk(g, (a, 899, e, 917), u, u-6, N); bk(g, (a, 949, e, 974), u, u-6, N); bk(g, (a, 1039, e, 1055), u, u-6, N); n = round((e-a)/4.4); [bk(g, (a+(e-a)*(i+.2)/n, 951.6, a+(e-a)*(i+.7)/n, 955), u+2.6, u-1, N) for i in range(n)]
    om(g, V, lambda h, l, i: [bk(h, (.3, a, l-.3, e), 0, -6, N) for a, e in ((899, 917), (949, 974), (1039, 1055))])
    for y, l in ((917.4, 'r1.4+.8 o1.4+1.2 r1.6+1.6 z1.8+1.2'), (903.6, 'r1.4+1 z1.6+.8'), (973, 'r1.6+1 r2+.6'), (962.6, 'r1.6+.8 o2+2.2 r2+1.6 z2.4+1.4'), (1040.6, 'r1.4+1.4 z1.2+.6'), (1053, 'r1.4+.8 r1.6+.8 o2+1.8 r2+1.6 z2+1.2')): ring(g, B, y, l, zak=3)
    # onderbouw en bordestrap over de hele breedte van de hal
    Q = [(x0-2, 2), (a0-9, 2), (a0-9, U+8), (a1+9, U+8), (a1+9, 2), (x1+2, 2), (x1+2, -D-2), (x0-2, -D-2)]
    for a, e, u, d in ((x0-2, a0-9, 2, 8), (a0-9, 748, U+8, 8), (2*c-748, a1+9, U+8, 8), (a1+9, x1+2, 2, 8)): bk(g, (a, 1119, e, 1136), u, u-d, N)
    om(g, doos(x0-2, x1+2, D+2, 2), lambda h, l, i: bk(h, (.3, 1119, l-.3, 1136), 0, -6, N)); ring(g, Q, 1123.4, 'r1.4+2 z2.2+1.2', zak=3); ring(g, Q, 1136, 'r5+1.8 z1.4-1', zak=3); trap_h(g, 748, 2*c-748, U+8, 1118.4, 1136, 7, 3.6, N); vloeren(g, x0, x1, D, (1120, 1040, 950, 902)); lig(g, x0+2, x1-2, -2, -D+2, 900, 903, LOOD)
    # het dak met kam, zijdakvensters en schoorstenen
    T = (738, 2*c-738, -44, -D+44); schilddak(g, (712, 2*c-712, -8, -D+8), 901, T, 842, 6, 5, LEI, 'recht', 2.); E = [(T[0], T[2]), (T[1], T[2]), (T[1], T[3]), (T[0], T[3])]; ring(g, E, 845, 'r2+.6 r3+1.6 r2-.8 r3+1.2 r2-.6', LOOD); kam(g, E, 833, 13, 5.4); rond(g, E, lambda h, l, i: [bk(h, [(x-2.4, 844), (x+2.4, 844), (x, 849)], 2, 0, LOOD) for x in (l*(j+.5)/round(l/7) for j in range(round(l/7)))])
    for x, u in E: spies(g, x, 834, 780, u, .8, [(822, 2), (808, 1.6), (800, 1.2)]); vlaggetje(g, x, 786, u, -1 if x < c else 1, 9, 5)
    [(lig(g, x-4.6, x+4.6, -D/2+5, -D/2-5, 800, 844, N), ring(g, doos(x-4.6, x+4.6, D/2+5, -D/2+5), 802, 'r1.2+1 z1.4+.6', zak=2), bk(g, Point(x, 807.6).buffer(2.8), -D/2+5.6, -D/2-5.6, ZWART)) for x in (745, 2*c-745)]
    def dakraam(h, m, u, diep): q = box(m-7, 879, m+7, 901); bk(h, (m-13, 868, m+13, 901), u, u-4, N, [q]); venster_h(h, q, 2, 2, u-1.4, 2, 1.2, .8, HOUT); bk(h, q.buffer(2.4, join_style=2).difference(q).intersection(box(m-20, 0, m+20, 901)), u+1, u-1, N); [pil(h, m+s*11.4-1.8, m+s*11.4+1.8, 901, 874, u+1.8, 3) for s in (-1, 1)]; lig(h, m-12.4, m+12.4, u-4, u-diep, 868, 901, LOOD); y = kapje(h, m-13, m+13, 874, 'r1.6+.8 r3 o1.4+1.2 r1.4+1 z1+.6', u+1); R_ = 24.; sg = lambda k: Point(m, 857.6+R_).buffer(R_+k, 32).intersection(box(m-16, 0, m+16, y+.2)); bk(h, sg(0), u, u-diep, N); bk(h, sg(1.8).difference(sg(-.6)), u+3.4, u-1, N); h.knop(m, 862, 1.6, 'r.6+.6', u, N)
    [dakraam(g, c+s*79.6, -6, 34) for s in (-1, 1)]; [wandvlak(g, V[i], V[(i+1) % 4], lambda h, l: dakraam(h, l/2, -14 if i != 2 else -10, 26)) for i in (1, 3)]
    # de klokkengevel met liggende beelden en het torentje erachter
    uk = U-3; lig(g, c-43, c+43, uk+2, uk-10, 895.6, 902, N); bk(g, (c-23, 844, c+23, 897), uk, uk-9, N); balus(g, c-23, c+23, 886, 896.4, [(c-23, c-17), (c+17, c+23)], 3, uk+3, 3); uurwerk(g, c, 868, 8, uk+1); bk(g, box(c-13, 855, c+13, 881).difference(Point(c, 868).buffer(9.4)), uk+1, uk-1, N)
    for s in (-1, 1): pil(g, c+s*18-3.4, c+s*18+3.4, 886, 848, uk+3, 4); steel(g, [(c+s*22, 848), (c+s*27, 852), (c+s*24, 866), (c+s*27, 880), (c+s*22, 886)], 2.4, 1.4, uk-3, 1.6, N); draaisel(g, c+s*31, uk-2, [(.3, 877), (2.4, 879), (2.6, 882), (1, 884), (4, 887), (5.4, 896)], N); steel(g, [(c+s*30, 890), (c+s*36, 888), (c+s*41, 894)], 2.4, 1.6, uk-1, 1.2, N)
    y = kapje(g, c-20, c+20, 848.6, 'r1.4+.8 o1.4+1.2 z1.4+.8', uk+3); fronton_(g, c-23.6, c+23.6, y, 834, uk+6, 2.6, d=12); g.paneel((c-6, 847.4, c+6, 853.6), 'o1+.8', uk)
    cu = -46.
    def acht(R, doe):
        z = R*math.tan(math.pi/8)
        for i in range(8): t = math.radians(45*i); p, s = math.cos(t), math.sin(t); wandvlak(g, (c+R*s-z*p, cu+R*p+z*s), (c+R*s+z*p, cu+R*p-z*s), lambda h, l, i=i: doe(h, l, i))
    lig(g, c-20, c+20, cu+20, cu-20, 806, 844, N); ring(g, doos(c-20, c+20, 20-cu, cu+20), 809, 'r2+1.4 r1.4-.6 r2-1 z2.4-1', N); draaisel(g, c, cu, [(18, 787), (20, 789), (20, 798), (21.4, 800), (21.4, 804)], N, 8)
    acht(18, lambda h, l, i: (bk(h, (0, 741, l, 787), -1, -3.4, HOUT, [box(2.6, 762, l-2.6, 784)]), [bk(h, (2, 763+k*3.4, l-2, 765+k*3.4), -1.4, -3, HOUT) for k in range(7)], bk(h, (0, 758.6, l, 761.4), 1, -3, N), bk(h, (0, 784, l, 788), 1, -3, N), h.paneel((3, 745, l-3, 756.6), 'o1+.8', -1, HOUT)))
    for i in range(8): t = math.radians(22.5+45*i); x, u = c+18.8*math.sin(t), cu+18.8*math.cos(t); zuiltje(g, x, 786, 760, 1.4, u); zuiltje(g, x, 759, 742.6, 1.2, u)
    draaisel(g, c, cu, [(19, 735), (21.4, 736.4), (21.4, 738.6), (19.4, 740), (19.4, 743)], N, 8); spits_h(g, c, cu, 8, [(12, 727), (15, 730), (20.4, 735.6)], 4, 3.4); draaisel(g, c, cu, [(12, 724), (13, 725), (13, 727.6), (11, 729)], N, 8)
    for i in range(8): t = math.radians(22.5+45*i); zuiltje(g, c+10.6*math.sin(t), 724, 702, 1.3, cu+10.6*math.cos(t))
    draaisel(g, c, cu, [(12, 694), (13.6, 695), (13.6, 697), (12, 698.4), (12, 702.4)], N, 8); L = [(12*math.cos(math.radians(a))**.8, 694.6-22*math.sin(math.radians(a))) for a in range(0, 84, 9)]; draaisel(g, c, cu, L[::-1], LEI, 8); [straal(g, c, lambda h: steel(h, L, .7, .5, 0, 1, LOOD), [22.5+45*i for i in range(8)], cu)]; [draaisel(g, c+13.4*math.sin(t), cu+13.4*math.cos(t), [(.2, 688), (1.2, 691), (1.2, 695)], N) for t in (math.radians(22.5+45*i) for i in range(8))]
    draaisel(g, c, cu, [(1.4, 666), (3, 668.6), (2, 671), (4, 674)], LOOD); spies(g, c, 667, 619, cu, .7, [(661, 1.6), (654, 1.4), (642, 1.4), (632, 3)])


# ---- 6: het Rijksmuseum te Amsterdam ----
def fig_6(g):
    c, D, Uh, Ut, Um = 543.6, 150., 12., 20., 8.; z = lambda s, v: v if s < 0 else 2*c-v; bodem = 1474.
    def baksteen(h, v, u, d, gaten=(), laag=3.): stenen_h(h, h.vorm(v).difference(unary_union([h.vorm(q) for q in gaten])) if gaten else h.vorm(v), laag, 9.4, u, 2.4, BAK, voeg=.4, y0=1300); bk(h, v, u-2, u-d, BAK, gaten)
    def venstervak(h, m, w, onder, geb, u): return drielicht(h, m, w, onder, geb, u, (geb+(onder-geb)*.42,), N, HOUT)
    def vlakke_muur(h, a, e, u, d, y0, y1, gaten): baksteen(h, (a, y0, e, y1), u, d, gaten, 4.2)
    def banden(h, a, e, u, ys, gaten=()): [bk(h, (a, y, e, y+2.2), u+.8, u-1, N, gaten) for y in ys]
    def hoek(h, x, k, y0, y1, u): n = round((y1-y0)/7); [bk(h, (min(x, x+k*w), y0+i*(y1-y0)/n, max(x, x+k*w), y0+(i+.94)*(y1-y0)/n), u+1.2, u-1, N) for i in range(n) for w in ((9 if i % 2 else 6),)]

    def plint(h, a, e, u, d, gaten=()): baksteen(h, (a, 1444, e, 1459), u+2, d+2, gaten, 3); bk(h, (a, 1458, e, bodem), u+3, u-d, N, gaten); bk(h, (a, 1441, e, 1444.6), u+3.2, u-d, N, gaten); bk(h, (a, 1457, e, 1459.4), u+4, u-d, N, gaten)

    def verdiepingen(h, a, e, M, u=0., d=5., w=11.6, top=0):
        """Twee (of drie) vensterrijen met blinde bogen, natuurstenen banden en vaasjes op de penanten."""
        R_ = [(1440, 1407), (1385, 1351)]+([(1329, 1299)] if top else []); q = [venstervak(h, m, w, o, b, u) for m in M for o, b in R_]; vlakke_muur(h, a, e, u, d, 1284 if top else 1336, 1443, q); G = unary_union([v.buffer(.1) for v in q])
        banden(h, a, e, u, [v for o, b in R_ for v in (b+2, b+(o-b)*.46, o-1)], [G]); [h.boog(m, b, w, 'r1.4+.8 r1.2-.4', u, zak=.6, mat=N) for m in M for o, b in R_]; X = [(p+q_)/2 for p, q_ in zip(M, M[1:])]; [draaisel(h, x, u+.6, [(1.8, b-7.6), (2.4, b-6), (1.4, b-3), (.8, b), (1.6, b+2)], N) for x in X for o, b in R_[:2]]
        if top: [pil(h, x-2, x+2, 1330, 1296, u+1.8, 2) for x in X]
        for y in (1387,): bk(h, (a, y, e, y+4), u+2, u-d, N); bk(h, (a, y+1, e, y+2.6), u+3, u-1, N)
        bk(h, (a, 1330.6 if top else 1331, e, 1336), u, u-d, N); bk(h, (a, 1331, e, 1334), u+2.4, u-1, N); plint(h, a, e, u, d)
        for m in M: v = box(m-5, 1462, m+5, 1470); bk(h, v, u+3.6, u+2.6, ZWART); [bk(h, (m-5+10*i/4-.3, 1462, m-5+10*i/4+.3, 1470), u+4, u+3, STAAL) for i in range(5)]
    def dakkapel(h, m, y, u, diep, b=8.6, hg=22., top=22.):
        """Een stenen dakvenster met een topgeveltje en pinakels."""
        q = box(m-b*.6, y-hg*.8, m+b*.6, y-2); bk(h, (m-b, y-hg, m+b, y), u, u-3, N, [q]); venster_h(h, q, 2, [y-hg*.42], u-1, 1.8, 1, .8, HOUT); P = [(m-b-1.6, y-hg), (m-b*.7, y-hg-top*.3), (m-b*.34, y-hg-top*.36), (m, y-hg-top*.8), (m+b*.34, y-hg-top*.36), (m+b*.7, y-hg-top*.3), (m+b+1.6, y-hg)]; bk(h, P, u+.8, u-3, N); h.knop(m, y-hg-top*.26, b*.24, 'r.6+.6', u+.8, N); lig(h, m-b-1.4, m+b+1.4, u+1.8, u-3, y-hg-1, y-hg+1.6, N); draaisel(h, m, u-1, [(.3, y-hg-top), (1.2, y-hg-top*.86), (.8, y-hg-top*.7)], N); [draaisel(h, m+s*(b+.8), u-1, [(.2, y-hg-top*.42), (1.4, y-hg-top*.14), (1.4, y-hg)], N, 4) for s in (-1, 1)]
        lig(h, m-b+.8, m+b-.8, u-3, u-diep, y-hg, y, LOOD); zadeldak_h(h, m, y-hg-top*.5, [(b, y-hg+.6)], u-3, u-diep, 4.4, 3.6, LEI, 'recht', 1.2, vorst=.6)
    def kapelletje(h, m, y, f, b=3.4, hg=9., sp=12.): u = f(y)+1.; lig(h, m-b, m+b, u, f(y-hg)-3, y-hg, y, HOUT); bk(h, (m-b*.6, y-hg*.8, m+b*.6, y-1), u+.5, u-.5, ZWART); schilddak(h, (m-b-1.6, m+b+1.6, u+1.6, u-b*2-1), y-hg, (m-.3, m+.3, u-b, u-b-.6), y-hg-sp, 0, 4, LOOD, leien_=0, dik=1.2, r=.5)

    def groot(h, m, u, r=20.):
        """Het grote rondboogvenster van de voorzaal met maaswerk en glas in lood."""
        q = poort(m-r, m+r, 1386, 1327); h.boog(m, 1327, r, 'r1.6+1.2 o1.8+.8 r1.6+.6', u, zak=.8); lt = [box(m+(k-.5)*r*.56+1, 1334, m+(k+.5)*r*.56-1, 1385) for k in (-1, 0, 1)]; lt += [box(m+s*(r*.84+1), 1336, m+s*(r-1.4), 1385) if s > 0 else box(m-r+1.4, 1336, m-(r*.84+1), 1385) for s in (-1, 1)]; ci = [Point(m, 1315.6).buffer(5.6, 12), Point(m-r*.5, 1325.6).buffer(4.6, 12), Point(m+r*.5, 1325.6).buffer(4.6, 12)]
        bk(h, q, u-1.4, u-5, N, [*lt, *ci]); [bk(h, v.buffer(.3), u-3, u-3.8, GLAS) for v in (*lt, *ci)]; [bk(h, v.buffer(1).difference(v), u-.8, u-2, N) for v in ci]; bk(h, (m-r, 1330.6, m+r, 1333.4), u, u-3, N)
        for v in lt: a, t, e, b = v.bounds; [bk(h, (a, t+(b-t)*k/6-.6, e, t+(b-t)*k/6+.6), u-1.8, u-4, N) for k in range(1, 6)]; e-a > 5 and [bk(h, LineString([(a, y), (e, y+b_)]).buffer(.18), u-2.5, u-2.9, LOOD, klein=.05) for k in range(6) for y, b_ in ((t+(b-t)*k/6, (b-t)/6), (t+(b-t)*(k+1)/6, -(b-t)/6))]
        for v in ci: x, y = v.centroid.x, v.centroid.y; [bk(h, LineString([(x-5*math.cos(t), y-5*math.sin(t)), (x+5*math.cos(t), y+5*math.sin(t))]).buffer(.35).intersection(v), u-2, u-3.4, N, klein=.05) for t in (0, math.pi/3, 2*math.pi/3)]
        return q

    def reliefs(h, vak, u, naam): bk(h, vak, u-.4, u-3, N); bk(h, sierwerk(B_136, naam, vak, klein=.7), u+.9, u-.6, N, klein=.2)
    for s in (-1, 1):
        # hoekpaviljoen, vleugel
        p0, p1 = sorted((z(s, 58), z(s, 189.6))); w0, w1 = sorted((z(s, 189.6), z(s, 394))); Mp = sorted(z(s, v) for v in (88.4, 126.6, 164.8)); Mw = sorted(z(s, v) for v in (211, 251.6, 292, 332.4, 373)); V = [(p0, Uh), (p1, Uh), (p1, -D), (p0, -D)]; zij = (2, 3) if s < 0 else (1, 2)
        verdiepingen(g, p0, p1, Mp, Uh, 16, top=1); verdiepingen(g, w0, w1, Mw); [hoek(g, x, k, 1286, 1442, Uh) for x, k in ((p0, 1), (p1, -1))]
        rond(g, V, lambda h, l, i: (verdiepingen(h, .3, l-.3, [l*(k+.5)/(4 if i != 2 else 3) for k in range(4 if i != 2 else 3)], top=1), hoek(h, 0, 1, 1286, 1442, 0), hoek(h, l, -1, 1286, 1442, 0)), zij); W = [(w0, 0), (w1, 0), (w1, -D+18), (w0, -D+18)]; rond(g, W, lambda h, l, i: verdiepingen(h, .3, l-.3, [l*(k+.5)/5 for k in range(5)]), (2,)); wandvlak(g, (p1, Uh) if s < 0 else (p0, -D), (p1, -D) if s < 0 else (p0, Uh), lambda h, l: vlakke_muur(h, .3, l-.3, 0, 5, 1284, 1337, ()))
        y = ring(g, V, 1286, 'r1.4+.8 r3+.8 o1.4+1.4 r1.6+1.4 z1.6+1'); nt = (sorted((z(s, 106), z(s, 149)))); T = (*nt, Uh-58, -D+58); schilddak(g, (p0-1, p1+1, Uh+1, -D-1), y+.3, T, 1206.6, 6.4, 5.2, LEI, 'recht', 2.); E = [(T[0], T[2]), (T[1], T[2]), (T[1], T[3]), (T[0], T[3])]; ring(g, E, 1207.6, 'r2+1 r3+.8 r1.4-.6', LOOD); kam(g, E, 1202, 6, 5); spies(g, z(s, 147), 1202, 1163, T[2], .9, [(1194, 1.8), (1180, 1.8), (1170, 1.8)])
        # het grote dakvenster met trapgevel
        m = z(s, 126.6); ud = Uh-1; q = box(m-15, 1240, m+15, 1272); bk(g, (m-21, 1236, m+21, 1277), ud, ud-4, N, [q]); venster_h(g, q, [m-7.5, m, m+7.5], [1250, 1258, 1265], ud-1.4, 2, 1.2, 1, HOUT, lood=3); [(pil(g, m+k*18.6-2, m+k*18.6+2, 1275, 1238, ud+1.6, 3), draaisel(g, m+k*20, ud, [(.2, 1222), (1.8, 1230), (1.2, 1232), (2.2, 1236)], N)) for k in (-1, 1)]; t = kapje(g, m-21, m+21, 1238, 'r1.4+.8 r2+.4 z1.4+1', ud); tp = [(m-19, t)]+[(m-19+3.2*i+dx, t-4.6*i-dy) for i in range(5) for dx, dy in ((0, 0), (0, 4.6))]; tp += [(2*m-x, y_) for x, y_ in tp[::-1]]; bk(g, Polygon(tp).buffer(0), ud, ud-4, N); g.knop(m, 1224, 4.4, 'r1+1 o1.2+.8', ud, N); draaisel(g, m, ud-1, [(.3, 1203), (1.6, 1208), (1, 1210), (2, 1213)], N); lig(g, m-20, m+20, ud-4, ud-44, 1236, 1277, LOOD); zadeldak_h(g, m, 1214, [(21, 1236.6)], ud-4, ud-48, 5, 4.4, LEI, 'recht', 1.4, vorst=.8)
        # hoektorentjes en de hoge spits achter het paviljoen
        for x, u, y0 in ((z(s, 185.6), Uh-3.4, 1206), (z(s, 62), Uh-3.4, 1206), (z(s, 185.6), 3.4-D, 1206)): lig(g, x-3.4, x+3.4, u+3.4, u-3.4, y0, 1280, N); [ring(g, doos(x-3.4, x+3.4, 3.4-u, u+3.4), y_, 'r1.2+.8 z1.2+.6', N, zak=2) for y_ in (1256, 1236, y0+2)]; draaisel(g, x, u, [(.3, y0-9), (3.4, y0-1), (3.4, y0+.6)], N, 4)
        tx, tu = z(s, 83.4), -D/2-6; lig(g, tx-25, tx+25, tu+25, tu-25, 1200, 1290, BAK); O = doos(tx-25, tx+25, 25-tu, tu+25); rond(g, O, lambda h, l, i: ([boograam(h, l*k, 4.4, 1232, 1218, .4, 1, 1, 'r1.4+1', zak=.2, st=1) for k in (.2, .5, .8)], [h.boog(l*(j+.5)/8, 1208.6, 2.4, 'r.8+.8', .6, zak=.4) for j in range(8)], hoek(h, 0, 1, 1212, 1276, 0), hoek(h, l, -1, 1212, 1276, 0))); y = ring(g, O, 1206, 'r1.4+1 r2+1.4 z2.4+1.2'); schilddak(g, (tx-27, tx+27, tu+27, tu-27), y+.2, (tx-5.4, tx+5.4, tu+5.4, tu-5.4), 1137, 6, 5.2, LEI, 'recht', 2.)
        ft = lambda y: tu+27-(1200-y)*21.6/63; kapelletje(g, tx, 1172, ft); [wandvlak(g, O[i], O[(i+1) % 4], lambda h, l: kapelletje(h, l/2, 1168, lambda y: 2-(1200-y)*21.6/63)) for i in (1, 2, 3)]
        draaisel(g, tx, tu, [(6, 1129), (8, 1131), (6.4, 1134), (8, 1137), (8, 1139)], LOOD, 8); [zuiltje(g, tx+4.4*math.sin(t), 1130, 1112, .9, tu+4.4*math.cos(t), LOOD) for t in (math.radians(45*i) for i in range(8))]; draaisel(g, tx, tu, [(.6, 1094), (2.6, 1100), (4, 1107), (6.4, 1109), (6.4, 1112)], LOOD, 8); spies(g, tx, 1095, 1080, tu, .7, [(1091, 1.4)]); steel(g, [(tx-5.6, 1083), (tx, 1085), (tx+5.6, 1083)], .8, .6, tu, 1, STAAL)
        # dak en dakvensters van de vleugel
        ud0, ua0 = 5., -D+13; nk = -D/2+9; bk(g, (w0, 1331, w1, 1336), 0, -5, N); [ring(g, [(w0, u), (w1, u)] if u == 0 else [(w1, u), (w0, u)], 1336, 'r1.4+.8 r1.4+1.4 z1.6+1', dicht=0, zak=3) for u in (0, -D+18)]; [dakschild(g, [(w0-2, u, 1331), (w1+2, u, 1331), (w1+2, nk, 1282), (w0-2, nk, 1282)], 6.4, 5.2, LEI, 'recht', 2.) for u in (ud0, ua0)]; lig(g, w0, w1, nk+1.4, nk-1.4, 1279, 1283, LOOD); [bk(g, (w0, 1276.6, w1, 1277.6), nk+.4, nk-.4, LOOD)]; [bk(g, (x-.4, 1277, x+.4, 1280), nk+.3, nk-.3, LOOD) for x in (w0+3+i*6.6 for i in range(int((w1-w0)/6.6)))]; [dakkapel(g, x, 1331, 1, 26) for x in Mw]; wandvlak(g, W[2], W[3], lambda h, l: [dakkapel(h, l*(k+.5)/5, 1331, 1, 26) for k in range(5)])
        # de torens naast het midden
        m = z(s, 434); t0, t1 = m-41, m+41; Dt = 84.; N_ = doos(t0, t1, Dt-Ut, Ut); q = groot(g, m, Ut); dq = box(m-9, 1430, m+9, 1462); bel = [box(m+22*k-5.6, 1254, m+22*k+5.6, 1278) for k in (-1, 0, 1)]
        vlakke_muur(g, t0, t1, Ut, 24, 1300, bodem, [q, dq]); banden(g, t0+8, t1-8, Ut, (1316, 1332, 1352, 1369), [q.buffer(4)]); [hoek(g, x, k, 1232, 1442, Ut) for x, k in ((t0, 1), (t1, -1))]; bk(g, (t0, 1386.6, t1, 1391), Ut+2.4, Ut-3, N); [reliefs(g, (m+11*k-5, 1283, m+11*k+5, 1298), Ut, f'relief 6 {k+3}') if s < 0 else bk(g, schuif_(sierwerk(B_136, f'relief 6 {k+3}', (434+11*k-5, 1283, 434+11*k+5, 1298), klein=.7), 2*c-868), Ut+.9, Ut-.6, N, klein=.2) for k in range(-2, 3)]
        def klok(h, l, i): mm = l/2; r_ = [boograam(h, mm+22*k, 6.6, 1278, 1252, 0, 2, [1252, 1263], 'r1.6+1 r1.2+.4', st=1.1) for k in (-1, 0, 1)]; bk(h, (0 if i in (0, 2) else .3, 1230, l if i in (0, 2) else l-.3, 1301), 0, -5, BAK, r_); banden(h, 9, l-9, 0, (1258, 1266), r_); bk(h, (9, 1281, l-9, 1300), .3, -1, N); i and [hoek(h, x, k, 1232, 1442, 0) for x, k in ((0, 1), (l, -1))]; [h.boog(l*(j+.5)/11, 1242, 2.6, 'r.8+1', .4, zak=.4) for j in range(1, 10)]
        rond(g, N_, klok); rond(g, N_, lambda h, l, i: vlakke_muur(h, .3, l-.3, 0, 5, 1300, 1336 if i != 2 else bodem, ()), (1, 2, 3)); wandvlak(g, N_[1], N_[2], lambda h, l: vlakke_muur(h, .3, 24, 0, 5, 1336, bodem, ())); wandvlak(g, N_[3], N_[0], lambda h, l: vlakke_muur(h, l-24, l-.3, 0, 5, 1336, bodem, ()))
        ring(g, N_, 1301, 'r1.4+.8 z1.4+.8'); ring(g, N_, 1281, 'r1.4+.8 z1.4+.8'); y = ring(g, N_, 1238, 'r1.6+1 r2.4+1.4 o1.6+1.4 z2.6+1.4'); tu = Ut-41; spits_h(g, m, tu, 4, [(6, 1092), (30, 1199), (39, 1229.4)], 6.4, 5.2, LEI, 'recht', 1.2)
        for (x, u) in ((t0+3, Ut-3), (t1-3, Ut-3), (t1-3, 3-Dt+Ut), (t0+3, 3-Dt+Ut)): lig(g, x-3, x+3, u+3, u-3, 1192, 1230, N); [ring(g, doos(x-3, x+3, 3-u, u+3), y_, 'r1+.8 z1+.6', N, zak=2) for y_ in (1212, 1194)]; draaisel(g, x, u, [(.3, 1177), (1.6, 1182), (1, 1184), (3, 1191), (3, 1192.6)], N, 4)
        K_ = doos(m-37, m+37, 37-tu, tu+37); rond(g, K_, lambda h, l, i: (bk(h, (0, 1199, l, 1201), .6, -.6, LOOD), bk(h, (0, 1204, l, 1205.6), .6, -.6, LOOD), [bk(h, (x-.5, 1200, x+.5, 1206), .4, -.4, LOOD) for x in (l*(j+.5)/16 for j in range(16))]))
        fs = lambda y: tu+30-(1199-y)*24/107
        def spitsraam(h, l, i): dakkapel(h, l/2, 1229, -2.4, 18, 9, 24, 24); f0 = lambda y: -11-(1199-y)*24/107; [kapelletje(h, l/2+dx, y_, f0, 3.6, 10, 11) for dx, y_ in ((-10.6, 1179), (10.6, 1179), (0, 1146), (0, 1116))]
        rond(g, N_, spitsraam); draaisel(g, m, tu, [(6, 1084), (7.4, 1086), (7.4, 1090), (8.4, 1093)], LOOD, 8); draaisel(g, m, tu, [(1.2, 1056), (2, 1062), (1.4, 1064), (3.4, 1072), (5.4, 1075), (4, 1078), (5, 1086)], LOOD, 8); spies(g, m, 1057, 1026, tu, .8, [(1050, 1.6), (1043, 1.4)]); vlaggetje(g, m+1, 1034, tu, 1, 9, 4)
        # portaal met zuiltjes en een lantaarn erboven
        up = Ut+14; plint(g, t0, t1, Ut, 8, [box(m-27, 1400, m+27, 1480)]); bk(g, (m-26, 1428, m+26, 1462), up-4, Ut-.5, N, [dq]); lig(g, m-28, m+28, up+3, Ut, 1461, bodem, N); [zuiltje(g, m+k, 1461, 1429, 1.7, up) for k in (-24.6, -15, 15, 24.6)]; g.deur((m-9, 1430, m+9, 1462), 2, ((0, .4), (.46, 1.)), up-6, HOUT, 2, 'o1.2+.8', 1.8, (1,)); P_ = [(m-27, Ut), (m-27, up+1), (m+27, up+1), (m+27, Ut)]; lig(g, m-27, m+27, up+1, Ut, 1419, 1429.4, N); [ring(g, P_, y_, l, dicht=0, zak=3) for y_, l in ((1429, 'r1.6+.8 z1.2+.6'), (1419.6, 'r1.4+1 o1.4+1.2 z1.4+.8'))]; [draaisel(g, m+k, up-1, [(.2, 1406), (1.2, 1409), (.8, 1411), (2.2, 1416)], N) for k in (-26, 26)]
        lig(g, m-12, m+12, Ut+8, Ut, 1400, 1417, N); [zuiltje(g, m+k*7.4, 1416, 1402, 1.2, Ut+9.4) for k in (-1.5, -.5, .5, 1.5)]; lig(g, m-13.4, m+13.4, Ut+11, Ut, 1397.6, 1401.6, N); bk(g, [(m-10, 1397.8), (m-6, 1392), (m, 1386), (m+6, 1392), (m+10, 1397.8)], Ut+8, Ut-.5, N); [draaisel(g, m+k, Ut+9, [(.2, 1387), (1.2, 1392), (1.2, 1398)], N) for k in (-12, 12)]
    # het midden: de doorrit met vier bogen, het grote venster tussen steunberen en een trapgevel
    b0, b1 = 475., 2*c-475; By = [(490.4, 12.6, 1427), (528, 13.6, 1428), (2*c-528, 13.6, 1428), (2*c-490.4, 12.6, 1427)]; O = [poort(m-r, m+r, bodem, geb) for m, r, geb in By]; q = [groot(g, c, Um, 20.4)]; kz = [venstervak(g, m, 10.6, 1386, 1351, Um) for m in (490.4, 2*c-490.4)]
    vlakke_muur(g, b0, b1, Um, 10, 1300, bodem, [*O, *q, *kz]); banden(g, b0, b1, Um, (1316, 1332, 1352, 1369), [q[0].buffer(4), *kz, box(506, 0, 582, 9e3)]); [g.boog(m, geb, r, 'r1.6+1 r2+.4 r1.4+.6', Um, zak=.8) for m, r, geb in By]; [g.boog(m, 1351, 10.6, 'r1.4+.8', Um, zak=.6) for m in (490.4, 2*c-490.4)]
    for x in (476.6, 505, 510.6, c-1.8, c+1.8, 2*c-510.6, 2*c-505, 2*c-476.6): zuiltje(g, x, 1462, 1429, 1.7, Um+1.6)
    for y0, y1 in ((1386.6, 1391), (1408.6, 1411)): bk(g, (b0, y0, b1, y1), Um+2, Um-2, N)
    for a, e in ((506, 513.4), (2*c-513.4, 2*c-506)): bk(g, (a, 1310, e, 1412), Um+6, Um-1, N); [bk(g, (a-.8, y, e+.8, y+2.4), Um+7, Um-1, N) for y in (1322, 1342, 1362, 1386, 1409)]; draaisel(g, (a+e)/2, Um+2.6, [(.3, 1294), (2, 1300), (1.4, 1302), (3.7, 1309), (3.7, 1311)], N, 4)
    r1 = sierwerk(B_136, 'relief 6 a', (481, 1317, 501, 1331), klein=.7); r2 = sierwerk(B_136, 'relief 6 b', (480, 1396.6, 502, 1406), klein=.7)
    for d in (0, 2*c-982): [(bk(g, (a+d, y0, e+d, y1), Um+.8, Um-1, N), bk(g, schuif_(w, d), Um+1.8, Um+.2, N, klein=.2)) for (a, y0, e, y1), w in (((480, 1316, 502, 1332), r1), ((479.6, 1395.6, 502.4, 1407), r2))]
    reliefs(g, (516, 1393.4, 571, 1408), Um+.8, 'relief 6 c'); bk(g, (b0, 1280, b1, 1301), Um, Um-6, BAK); [reliefs(g, (a, 1283, e, 1298), Um+.6, f'relief 6 {n}') for n, (a, e) in enumerate(((478, 505), (521, 567), (581, 610)), 7)]; ring(g, [(b0, Um), (b1, Um)], 1302, 'r1.4+.8 z1.4+.8', dicht=0, zak=3); ring(g, [(b0, Um), (b1, Um)], 1281.4, 'r1.4+.8 r1.4+1 z1.4+.8', dicht=0, zak=3); [draaisel(g, x, Um-1, [(.2, 1272.6), (2, 1274.6), (2, 1277), (1, 1279)], N) for x in (b0+3+6*i for i in range(23)) if not c-34 < x < c+34]
    vk = box(c-6.4, 1250, c+6.4, 1277); tr = [(c-33, 1278)]+[(c-33+4.4*i+dx, 1278-7.4*i-dy) for i in range(6) for dx, dy in ((0, 0), (0, 7.4))]; tr += [(2*c-x, y) for x, y in tr[::-1]]; bk(g, Polygon(tr).buffer(0), Um, Um-5, BAK, [poort(c-7.6, c+7.6, 1277, 1254)]); boograam(g, c, 7.6, 1277, 1254, Um, 2, [1254, 1265], 'r1.6+1 r1.2+.4'); banden(g, c-24, c+24, Um, (1262,), [box(c-10, 0, c+10, 2e3)]); [bk(g, (min(c+s*(33-4.4*i)+s, c+s*(33-4.4*(i+1))), 1278-7.4*(i+1)-1.4, max(c+s*(33-4.4*i)+s, c+s*(33-4.4*(i+1))), 1278-7.4*(i+1)+.6), Um+1, Um-6, N) for s in (-1, 1) for i in range(6)]; draaisel(g, c, Um-2.4, [(.6, 1206), (2.4, 1212), (1.6, 1215), (4, 1220), (3, 1224), (5.4, 1233)], N, 8); spies(g, c, 1207, 1183, Um-2.4, .8, [(1200, 1.6)]); steel(g, [(c-5, 1192), (c+5, 1192)], .6, .6, Um-2.4, 1, STAAL)
    # doorrit: binnenmuren en gewelfde zoldering, dak en achtergevel van het midden
    [lig(g, x-2, x+2, Um-10, -D+22, 1412, bodem, BAK) for x in (b0+2, 508, c, 2*c-508, b1-2)]; lig(g, b0, b1, Um-10, -D+22, 1409, 1413, WIT); lig(g, b0, b1, Um-10, -D+22, bodem-2, bodem, N); wandvlak(g, (b1+82, -D+22), (b0-82, -D+22), lambda h, l: (vlakke_muur(h, 0, l, 0, 8, 1300, bodem, [*(Oa := [poort(l/2+x-13, l/2+x+13, bodem, 1428) for x in (-53, -15.6, 15.6, 53)]), *(Qa := [groot(h, l/2+x, 0) for x in (-60, 0, 60)])]), [h.boog(l/2+x, 1428, 13, 'r1.6+1 r2+.4', 0, zak=.8) for x in (-53, -15.6, 15.6, 53)], bk(h, (0, 1386.6, l, 1391), 2, -2, N), bk(h, (0, 1298, l, 1302), 3, -8, N)))
    [wandvlak(g, a, e, lambda h, l: vlakke_muur(h, .3, l-.3, 0, 6, 1300, 1337, ())) for a, e in (((b1+82, Ut-84), (b1+82, -D+22)), ((b0-82, -D+22), (b0-82, Ut-84)))]
    a, e = b0-82, b1+82; m0, m1 = Ut-84, -D+22; [dakschild(g, P, 6.4, 5.2, LEI, 'recht', 2.) for P in ([(a-3, m1-3, 1299), (e+3, m1-3, 1299), (e-30, (m0+m1)/2, 1262), (a+30, (m0+m1)/2, 1262)], [(a-3, m0, 1299), (e+3, m0, 1299), (e-30, (m0+m1)/2, 1262), (a+30, (m0+m1)/2, 1262)], [(a-3, m1-3, 1299), (a-3, m0, 1299), (a+30, (m0+m1)/2, 1262)], [(e+3, m1-3, 1299), (e+3, m0, 1299), (e-30, (m0+m1)/2, 1262)])]; zadeldak_h(g, c, 1240, [(38, 1280)], Um-5, (m0+m1)/2, 6.4, 5.2, LEI, 'recht', 2.); lig(g, b0, b1, Um-6, m0, 1278, 1282, LOOD)


@blad(B_136, 'Gevelordonnantiën (vervolg)', (-28, 14), 1552)
def _(b, H):
    g = Gevel(b, H, B_136)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6): f(g)
