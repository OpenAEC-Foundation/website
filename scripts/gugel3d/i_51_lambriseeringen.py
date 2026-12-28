"""Gugel, plaat V.16: lambriseeringen en wandbetimmeringen."""
from i_50_perrondaken import *
from shapely.affinity import affine_transform

B_51 = '084L'


def vlakwerk_51(g, naam, vak, U, hoog=1.2, binnen=None, niveau=.62, dik=.1, helt=0., donker=0, klein=.5, bol_=0., bron=B_51):
    """Vlak bandwerk naar de plaat zelf: de lichte vormen liggen hoog, de donkere grond blijft diep. `helt` haalt de scheefstand van de afdruk eruit, met `bol_` krijgt het vlak nog een ronde rug."""
    q = unary_union(lijnwerk(bron, naam, vak, niveau, .4, 0., .08, .1)); q = q if donker else box(*vak).buffer(-.05).difference(q); q = q.buffer(dik) if dik else q
    if helt: q = affine_transform(q, [1, 0, helt, 1, 0, -helt*(vak[0]+vak[2])/2])
    if binnen is not None: q = q.intersection(binnen)
    q = unary_union([d for d in delen(q.buffer(-.18).buffer(.18)) if d.area > klein])
    if q.is_empty: return
    glad(g, lambda: [plaatje(g, d, hoog+.4, U+hoog/2-.2, N) for d in stukken_(q)])
    if bol_: w = q.bounds; K = Klei((w[0]-.4, w[1]-.4, w[2]+.4, w[3]+.4), .36); K.vorm(q.buffer(-.15), bol_, 1., 0, .2); K.klaar(g, U+hoog-.05, N, .3, None, 1, 9)


def buiten_51(weg, d):
    """De looplijn [(x, uit), ...] van links naar rechts, d mm naar buiten geschoven."""
    n = [(-(q[1]-p[1])/math.dist(p, q), (q[0]-p[0])/math.dist(p, q)) for p, q in zip(weg, weg[1:])]; r = []
    for i, p in enumerate(weg): a, b = n[max(i-1, 0)], n[min(i, len(n)-1)]; k = d/(1+a[0]*b[0]+a[1]*b[1]); r.append((p[0]+(a[0]+b[0])*k, p[1]+(a[1]+b[1])*k))
    return r


def lijst_51(g, weg, P, zak=3., begin=0, eind=0, vol=1):
    """Een houten lijst langs de looplijn, per recht stuk een deel met de nerf in de lengte en in verstek op de hoeken. P = [(uitsprong, y), ...] van boven naar beneden."""
    q = omtreklijn(P); y0, y1 = q[0][1], q[-1][1]; V = [round(v, 2) for c in list(Polygon([(-u, g.H-y) for u, y in [*q, (-zak, y1), (-zak, y0)]]).buffer(0).exterior.coords)[:-1] for v in c]; R = [math.atan2(b[1]-a[1], b[0]-a[0]) for a, b in zip(weg, weg[1:])]
    t = [begin, *[-math.tan((b-a)/2) for a, b in zip(R, R[1:])], eind]
    for i, (a, b) in enumerate(zip(weg, weg[1:])):
        op_vlak(g, a, b, lambda h, l: h.zet(N, 1, 0, round(l, 2), list(V), round(t[i], 4), round(-t[i+1], 4), 0))
        if vol and abs(a[1]-b[1]) < .01 and a[1] > zak: x0, x1 = a[0]+zak*t[i]-.2, b[0]-zak*t[i+1]+.2; x1-x0 > .5 and g.vlak((x0, y0, x1, y1), a[1]-zak+.3, 2)


def tanden_51(g, weg, y0, y1, steek, d=1.6, uit=0., vul=.58, rond_=0):
    """Tanden langs de looplijn, `uit` mm buiten die lijn; met rond_ is de bovenkant een boogje."""
    w = buiten_51(weg, uit)
    for a, b in zip(w, w[1:]):
        L = math.dist(a, b); n = round((L-steek*vul)/steek)+1
        if L < steek*vul: continue
        s = (L-steek*vul)/max(1, n-1); op_vlak(g, a, b, lambda h, l: [h.vlak((s*i, y0, s*i+steek*vul, y1), d, 1) for i in range(n)])


def eieren_51(g, weg, y0, y1, steek, uit=0., hoog=2., pijl=1):
    """Eieren met een schil en pijltjes langs de looplijn."""
    w = buiten_51(weg, uit); m, r = (y0+y1)/2, (y1-y0)/2

    def rij(h, L):
        n = max(1, round(L/steek)); s = L/n
        for i in range(n):
            x = s*(i+.5); bol(h, x, m-.1*r, .3*s, r*.62, r*.72, hoog=hoog, uit=-.2); steel(h, vloei([(x-.42*s, y0+.1*r), (x-.4*s, m), (x-.24*s, y1-.3*r), (x, y1-.12*r), (x+.24*s, y1-.3*r), (x+.4*s, m), (x+.42*s, y0+.1*r)], 4), .07*s, .07*s, -.1, 1.6)
            if pijl and i: bol(h, s*i, m+.1*r, .07*s, r*.8, hoog=hoog*.6, uit=-.2)
    for a, b in zip(w, w[1:]):
        if math.dist(a, b) > steek*.7: op_vlak(g, a, b, rij)


def werk_51(g, vak, rijen_, U=0., diep=12, tint=N):
    """Raamwerk van regels en stijlen rond openingen: rijen_ = [(y0, y1, [(x0, x1), ...]), ...] van boven naar beneden."""
    x0, y0, x1, y1 = vak; y = y0
    for a, b, V in rijen_:
        if a-y > .05: g.vlak((x0, y, x1, a), U, diep, tint)
        x = x0
        for p, q in V:
            if p-x > .05: g.vlak((x, a, p, b), U, diep, tint)
            x = q
        if x1-x > .05: g.vlak((x, a, x1, b), U, diep, tint)
        y = b
    if y1-y > .05: g.vlak((x0, y, x1, y1), U, diep, tint)


def paneel_51(g, v, U, L, knip=None, diep=12, over=0.):
    """Een paneel in zijn omlijsting; `knip` snijdt het af waar de plaat ophoudt. Het veld ligt op de laatste hoogte van L."""
    p = g.vorm(v); w, u = L[-1]; f = p.buffer(-w+.05+over, join_style=2)
    if knip is None: rand_(g, p, L, U, 1, N, max(2, diep-3))
    else: knip_rand(g, p, L, U, box(*knip), N, max(2, diep-3)); f = f.intersection(box(*knip))
    g.vlak(f, U+u, diep-2)


def groef_51(g, x0, x1, y0, y1, U, n, rand, ya, yb, d=1., vul=.66, w=None, w1=None, diep=2, bol_=0):
    """Een pilasterschacht met n groeven tussen ya en yb met ronde koppen; w en w1 zijn de breedten boven en onder als hij taps loopt."""
    c = (x0+x1)/2; w = w or x1-x0; w1 = w1 or w; b = lambda y: (w+(w1-w)*(y-y0)/(y1-y0))/2; X = lambda t, y: c+b(y)*t; k = 1-2*rand/w; s = 2*k/n; f = s*vul/2
    g.vlak([(X(-1, y0), y0), (X(1, y0), y0), (X(1, y1), y1), (X(-1, y1), y1)], U-d, diep); m = [-k+s*(i+.5) for i in range(n)]
    top, onder = [(X(-1, y0), y0), (X(1, y0), y0), (X(1, ya), ya)], [(X(1, y1), y1), (X(-1, y1), y1), (X(-1, yb), yb)]
    for t in m[::-1]: r = f*b(ya); top += [(X(t, ya)+r*math.cos(a), ya-r*math.sin(a)) for a in (math.pi*i/10 for i in range(11))]
    for t in m: r = f*b(yb); onder += [(X(t, yb)-r*math.cos(a), yb+r*math.sin(a)) for a in (math.pi*i/10 for i in range(11))]
    top.append((X(-1, ya), ya)); onder.append((X(1, yb), yb)); e = [-1, *[v for t in m for v in (t-f, t+f)], 1]

    def maak():
        plaatje(g, Polygon(top).buffer(0), d+.1, U-d/2, N); plaatje(g, Polygon(onder).buffer(0), d+.1, U-d/2, N)
        for a, z in zip(e[::2], e[1::2]): plaatje(g, Polygon([(X(a, ya), ya), (X(z, ya), ya), (X(z, yb), yb), (X(a, yb), yb)]), d+.1, U-d/2, N)
    glad(g, maak)


def kruis_51(g, c, y, k, U, L, b=17.5, h=8.3):
    """Een kruisvormige lijst om een vierkante diamantkop; k is de halve hoogte van het lijf en y de onderkanten van de armen."""
    a0, a1, e0, e1 = y; p = Polygon([(c-h, a0), (c+h, a0), (c+h, e0), (c+b, e0), (c+b, e1), (c+h, e1), (c+h, a1), (c-h, a1), (c-h, e1), (c-b, e1), (c-b, e0), (c-h, e0)]); rand_(g, p, L, U, 1, N, 2); m = (a0+a1)/2; g.vlak((c-6.5, m-6.5, c+6.5, m+6.5), U+1.6, 2); piramide(g, [(c-5, m-5), (c+5, m-5), (c+5, m+5), (c-5, m+5)], U+1.6, 3.4, N)


@recht(0, HOUT)
def fig_1(g):
    F = [(0, -.2), (0, 1.8), (1.2, 2.2), (2.4, 1.8), (2.8, .4), (3.6, -.8), (5, -1.6), (5.2, -3)]; G = [(0, -.2), (0, 2), (1.6, 2.6), (3.2, 2), (3.6, .4), (4.6, -1), (6.2, -1.8), (6.5, -3.4)]; X0, X1 = 90, 384
    f = [(131, 167.5), (173, 209.5), (215, 251.5), (257, 293), (299, 340.5)]; h = [(131, 232), (240, 341.5)]
    werk_51(g, (X0, 117, X1, 395.5), [(125, 144, [(X0, 100.5), *f, (373, X1)]), (174, 340.5, [(X0, 101.5), *h, (372, X1)])])
    for a, b in f: paneel_51(g, (a, 125, b, 144), 0, F)
    for v, L in (((40, 125, 100.5, 144), F), ((373, 125, 430, 144), F), ((20, 174, 101.5, 340.5), G), ((372, 174, 460, 340.5), G)): paneel_51(g, v, 0, L, (X0, 0, X1, 900))
    K = [(0, -.2), (0, 1.4), (.8, 2.2), (2, 2.4), (3, 1.4), (4.2, 1), (5, .8), (5, -.2)]
    for a, b in h:
        paneel_51(g, (a, 174, b, 340.5), 0, G); c = (a+b)/2
        for x in (c-20.75, c+20.75): kruis_51(g, x, (185.5, 254, 195, 244), 0, -3.4, K); kruis_51(g, x, (261, 329.5, 270, 319.5), 0, -3.4, K)
        g.vlak((c-7.5, 250, c+7.5, 265), -2, 2); piramide(g, [(c-6, 251.5), (c+6, 251.5), (c+6, 263.5), (c-6, 263.5)], -2, 4, N)
    P = [(110.4, 124.8), (349, 363.2)]; weg = lambda a, u, r=0: [(X0, r), *[q for p0, p1 in P for q in ((p0-a, r), (p0-a, r+u), (p1+a, r+u), (p1+a, r))], (X1, r)]
    lijst_51(g, weg(-1.4, 4), [(10, 103.6), (10, 106), (9.2, 106.4), [(9.2, 106.8), (8.8, 108.6), (7.2, 110), (6.2, 110.4)], (6.2, 112.8), (5.2, 113.2), (5.2, 115), [(4.8, 115.4), (3.4, 116), (2.2, 117.2), (1.4, 118.4)], (.8, 118.4), (.8, 119.6)])
    lijst_51(g, weg(1, 3.4), [(3.6, 150.6), (3.6, 152.4), [(3.4, 152.8), (2.8, 154.8), (1.6, 156.4), (1.2, 157.8)], (.8, 158), (.8, 161.8), (.3, 162), (.3, 166)])
    for a, b in P:
        c = (a+b)/2; g.vlak((c-7.4, 118, c+7.4, 152), 3.6, 2, N, [(c-3.4, 122, c+3.4, 146.6)]); inzet(g, (c-3.4, 122, c+3.4, 146.6), 3.6, [(0, 0), (0, .8), (.8, .8), (1.2, -.6), (1.4, -1.6)], 2, N, 2)
        g.vlak((c-6.6, 157, c+6.6, 166), 3.2, 2); groef_51(g, a, b, 165.4, 339.6, 4, 4, 1.8, 169.6, 335.6, 1.1); lijst_51(g, [(a, 0), (a, 4), (b, 4), (b, 0)], [(.6, 259), (.9, 259.6), (.9, 261), (.6, 261.6)], 1.5, vol=0)
        g.vlak((c-7.8, 339, c+7.8, 349.4), 4.8, 2)
    lijst_51(g, weg(1, 4.6), [(1.2, 347.8), (1.2, 349.4), [(1.4, 350), (3, 351), (3.6, 352.4), (3, 353.8)], (2.4, 354.2), (2.4, 356), [(2.2, 356.4), (1.6, 358), (.6, 359.4)], (.2, 360.6)])
    lijst_51(g, [(X0, 0), (X1, 0)], [(2, 379.4), (2, 382.8), [(2.2, 383.4), (3.4, 385), (5, 386), (5.4, 387.4)], (6, 387.8), (6, 391), (7, 391.4), (7, 395.5)])


@recht(0, HOUT)
def fig_2(g):
    X0, X1 = 456.5, 645; P = [(484.5, 524), (579, 617)]; B = [(X0, 471.4), (524, 579), (631, X1)]; y = 169.3
    weg = lambda a, u, r=0: [(X0, r), *[q for p0, p1 in P for q in ((p0-a, r), (p0-a, r+u), (p1+a, r+u), (p1+a, r))], (X1, r)]; M = [(496.5, 511), (590, 604.5)]; mid = lambda a, u, r=0: [(X0, r), *[q for p0, p1 in M for q in ((p0-a, r), (p0-a, r+u), (p1+a, r+u), (p1+a, r))], (X1, r)]
    lijst_51(g, mid(0, 3), [(12, 93), (12, 95), (11, 95.4), [(11, 95.8), (10, 97.6), (8.4, 98.8)], (7.6, 99.2), (7.6, 100.8), (5, 101), (5, 107.8), [(4.6, 108.4), (3.4, 109.4), (2.4, 110.6)], (1.4, 110.8), (1.4, 111.8)]); tanden_51(g, mid(0, 3), 102, 107, 3.95, 1.6, 5)
    boog = lambda c, r: [(c+r*math.cos(math.radians(t)), y-r*math.sin(math.radians(t))) for t in range(0, 181, 5)]; knip = box(X0, 0, X1, 900)
    g.vlak((X0, 111, X1, 122), 0, 12); lijst_51(g, mid(0, 3), [(3.6, 121), (3.6, 123), [(3.2, 123.4), (2.6, 125), (1.6, 126.4)], (1.2, 126.8), (1.2, 128.6), (.4, 129), (.4, 130.4)]); [g.vlak((a, 111, b, 130), 2.8, 2) for a, b in M]
    C = [(457.5, 1), (551.5, 0), (645, -1)]
    # boogvelden met zwikken
    zw = box(X0, 130, X1, 171).difference(unary_union([Polygon(boog(c, 39.2)+[(c-39.2, 175), (c+39.2, 175)]) for c, _ in C])); [g.vlak(d, -.6, 12) for d in delen(zw)]
    for c, s in C:
        for r0, r1, u in ((37.2, 39.4, 1.6), (33.4, 37.3, .4), (31.6, 33.5, 1.4), (29.5, 31.7, -.4)): glad(g, lambda: [g.vlak(d, u, 12) for d in delen(Polygon(boog(c, r1)+boog(c, r0)[::-1]).intersection(knip))])
        for i in range(24):
            t = math.radians(180*(i+.5)/24); x, z = c+35.3*math.cos(t), y-35.3*math.sin(t)
            if X0+1 < x < X1-1: bol(g, x, z, 1.5, 1.7, None, 90-math.degrees(t), 1.5, .2)
        for a, b in ((c-39, c-21), (c+21, c+39)):
            if a < X0 or b > X1: continue
            m = -1 if a < c else 1; k = Klei((min(c+m*24, c+m*42), 130.6, max(c+m*24, c+m*42), 162), .42); k.beperk(box(c-41.4, 131.6, c+41.4, 161).difference(Point(c, y).buffer(40.6, quad_segs=24)).buffer(-.4)); f = lambda *q: vloei([(c+m*x, z) for x, z in q], 5)
            k.streng(f((40, 156), (39.4, 146), (35, 139), (29, 135)), 1.8, 2, .3, 1.2); [k.blad(f(*q), 4.4, 2.4, .3, .7, .45, .3, 3) for q in (((39.4, 146), (36.6, 142.4), (35.8, 146)), ((35, 139), (38.6, 137), (40, 133)), ((35, 139), (33.6, 135.6), (35.6, 132.6)), ((31, 136), (28.6, 134.6), (26, 133.6)), ((39.8, 151), (38, 149.4), (38, 153.6)))]
            k.klaar(g, -.6, N, .4, None, 1, 6, 1)
        g.vlak(Polygon(boog(c, 29.8)+[(c-29.8, 321), (c+29.8, 321)]).intersection(knip), -4, 12)
        v = box(c-13.6, 185, c+13.6, 306); knip_rand(g, v, [(0, -.2), (0, .8), (1, .8), (1, -.2)], -4, knip, N, 2)
    # penanten: twee smalle pilasters met een breede er tusschen
    for (p0, p1), (m0, m1) in zip(P, M):
        for a, b in ((p0, m0), (m1, p1)): g.vlak((a, 169, b, 320), 0, 12, N, [(a+3.4, 174, b-3.4, 316)]); inzet(g, (a+3.4, 174, b-3.4, 316), 0, [(0, 0), (0, .7), (.7, .7), (1, -.5), (1.3, -1.6)], -1.6, N, 12)
        g.vlak((m0, 128, m1, 320), 2.8, 12, N, [(m0+3.4, 134, m1-3.4, 316)]); inzet(g, (m0+3.4, 134, m1-3.4, 316), 2.8, [(0, 0), (0, .8), (.9, .8), (1.3, -.6), (1.6, -1.8)], 1, N, 12)
        for a, b, l, r in ((p0, m0, 1, 0), (m1, p1, 0, 1)):
            w = ([(a, -3), (a, 0), (b, 0)] if l else [(a, 0), (b, 0), (b, -3)]); lijst_51(g, w, [(4, 160.4), (4, 162.6), [(3.8, 163), (2.8, 164.6), (1.6, 165.4)], (1.2, 165.8), (1.2, 167), (.4, 167.2), (.4, 169.4), [(.8, 169.6), (1.2, 170.2), (.8, 170.8)], (0, 171)], vol=0)
    lijst_51(g, weg(1.4, 1.4), [(2, 319.6), (2, 321.6), [(2.4, 322), (4, 323.4), (4.4, 325), (3.8, 326.6)], (3, 327), (3, 329.4), [(2.8, 330), (2, 331.8), (.8, 333.4)], (.2, 334.6)])
    werk_51(g, (X0, 326, X1, 396), [(337, 386, [(X0, 475), (484.5, 493), (496.5, 512.5), (515.5, 525), (533, 570), (578, 587.5), (590, 606), (609, 618), (626.5, X1)])]); L = [(0, -.2), (0, 1.4), (1, 1.6), (1.8, .8), (2.2, -.6), (2.6, -2.6)]
    for a, b in ((484.5, 493), (496.5, 512.5), (515.5, 525), (578, 587.5), (590, 606), (609, 618)): paneel_51(g, (a, 337, b, 386), 0, L)
    K = [(0, -.2), (0, 1.6), (1.6, 2), (3, 1.4), (3.4, 0), (4.6, -1.2), (5, -2.6)]
    for v in ((533, 343, 570, 382), (430, 343, 475, 382), (626.5, 343, 670, 382)):
        w = box(v[0], 337, v[2], 386).intersection(knip).difference(box(*v)); [g.vlak(d, 0, 12) for d in delen(w.intersection(box(0, 0, 9e3, 343)))+delen(w.intersection(box(0, 382, 9e3, 900)))]; paneel_51(g, v, 0, K, (X0, 0, X1, 900))
    lijst_51(g, weg(2, 1.2), [(1, 387.4), (1, 388.6), [(1.2, 389), (2.4, 389.8), (3, 391)], (3.6, 391.4), (3.6, 396)])


@recht(0, HOUT)
def fig_3(g):
    X0, X1 = 734.6, 1027; P = [(742.5, 764.5), (978, 1002)]; S = [(774.5, 805), (815, 846), (856, 887), (897, 928), (938, 969)]
    weg = lambda a, u: [(X0, 0), *[q for p0, p1 in P for q in ((p0-a, 0), (p0-a, u), (p1+a, u), (p1+a, 0))], (X1, 0)]
    lijst_51(g, weg(-1, 3), [(7.4, 103), (7.4, 105), (6.8, 105.4), [(6.8, 105.8), (6.4, 107.6), (5.2, 109)], (4.6, 109.4), (4.6, 111), (2.8, 111.2), (2.8, 116.6), [(2.6, 117), (1.8, 117.8), (.8, 118.8)], (.4, 119)]); tanden_51(g, weg(-1, 3), 111.8, 116, 5, 1.4, 2.8, .5)
    lijst_51(g, weg(-.4, 3), [(2.4, 131), (2.4, 132.6), [(2.2, 133), (1.6, 134.8), (.8, 135.8)], (.8, 137.4), (.2, 137.8), (.2, 138.6)])
    werk_51(g, (X0, 117, X1, 379), [(147.5, 264.5, [*S, (1011, X1)]), (275.5, 306.5, [*S, (1011, X1)])]); K = [(0, -.2), (0, 1.8), (1.2, 2.4), (2.4, 2), (3, .6), (4, -.6), (5, -1.2), (5.4, -3)]
    for a, b in (*S, (1011, 1042)):
        k = (X0, 0, X1, 900) if b > X1 else None; paneel_51(g, (a, 147.5, b, 264.5), 0, K, k); g.vlak((a+5.3, 152.8, min(b-5.3, X1), 259.2), -2.8, 1, AHORN); paneel_51(g, (a, 275.5, b, 306.5), 0, K, k); c = (a+b)/2
        if k is None: g.vlak((c-8, 283, c+8, 299), -1.4, 2); piramide(g, [(c-6.6, 284.4), (c+6.6, 284.4), (c+6.6, 297.6), (c-6.6, 297.6)], -1.4, 3.6, N)
        else: g.vlak((c-8, 283, X1, 299), -1.4, 2); kopvlakken(g, (c-6.6, 284.4, c+6.6, 297.6), (c, 291), (c+.02, 291), -1.4, 3.6, (0, 0, X1, 900))
    # het fries met zijn omlijstingen
    F = [(0, -.2), (0, .9), (1, .9), (1.2, 0)]
    for a, b in ((768, 974.5),): rand_(g, (a, 121, b, 130.4), F, 0, 1)
    for a, b in P:
        c, h = (a+b)/2, (b-a)/2; g.vlak((a+1, 118, b-1, 132), 2.8, 2); rand_(g, (c-h+2.6, 120.6, c+h-2.6, 130.4), F, 2.8, 1)
        g.vlak((a, 138, b, 316), 3, 2, N, [(c-5.8, 146, c+5.8, 309)]); rand_(g, (a+2.4, 141, b-2.4, 314), [(0, -.2), (0, .8), (.8, .8), (.8, -.2)], 3, 1); inzet(g, (c-5.8, 146, c+5.8, 309), 3, [(0, 0), (0, .9), (1, .9), (1.4, -.4), (1.8, -1.6)], 1.4, N, 2)
        g.vlak((c-15, 322, c+15, 358), 4.4, 2)
    lijst_51(g, weg(.4, 4), [(1, 314.6), (1, 316), [(1.4, 316.4), (3, 317.6), (3.4, 319), (2.8, 320.4)], (2.2, 320.8), (2.2, 322), [(2, 322.4), (1.2, 323.4), (.4, 324)], (0, 324.6)])
    lijst_51(g, [(X0, 0), *[q for p0, p1 in P for q in ((p0-4, 0), (p0-4, 4.4), (p1+4, 4.4), (p1+4, 0))], (X1, 0)], [(0, 354.6), [(.6, 355), (2, 356.6), (2.6, 358.4)], (3.4, 358.8), (3.4, 361), (4, 361.4), (4, 377)])


@recht(0, HOUT)
def fig_4a(g):
    X0, X1 = 105, 551; C = [115.4, 239.1, 362.9, 486.5]; knip = (0, 0, X1, 900); D = [(c, c+123.7) for c in C]
    weg = lambda a, b, u, r=0., e=None: [(C[0]-a, -9), (C[0]-a, r+u), *[q for i, c in enumerate(C) for q in (((c-a, r), (c-a, r+u)) if i else ())+((c+b, r+u), (c+b, r))], (X1, r)]
    recht_ = [(X0, 1), (X1, 1)]
    # de kroonlijst
    lijst_51(g, recht_, [(16, 440.6), (16, 442.4), (15, 442.8), [(15, 443.4), (13.6, 445.6), (12.4, 446.4)], (11.6, 446.8), (11.6, 448.6), (8, 449), [(8, 450), (7.4, 452.6), (5.8, 454.6)], (5, 455), (5, 461), (3.6, 461.2), [(3, 462), (1.4, 463.4)], (.6, 463.8)]); eieren_51(g, recht_, 449.6, 455, 7.3, 6.6, 1.8); tanden_51(g, recht_, 455.8, 460.6, 4.87, 2, 5, .56)
    lijst_51(g, recht_, [(4, 497), (4, 498.8), [(3.8, 499.2), (3, 500.6), (1.8, 501.4)], (1.6, 501.8), (1.6, 504), (.8, 504.4), (.8, 507.6)]); g.vlak((X0, 507, X1, 510), 0, 12)
    # het fries: maskers op de stijlen, gesneden velden er tusschen
    L = [(0, -.2), (0, 1.4), (1.4, 1.4), (1.6, .4), (2.4, .4), (2.8, 1.2), (3.8, .4), (4.8, -.8), (5.6, -2.4)]; B = [(131, 220.5), (257, 347), (379, 471), (504, 551)]
    V = [(c+9.3, min(X1, c+112.8)) for c in C]; werk_51(g, (X0, 463, X1, 498), [(465.6, 495.6, V)])
    for i, (c, e) in enumerate(D): paneel_51(g, (c+9.3, 465.6, c+112.8, 495.6), 0, L, knip); vlakwerk_51(g, f'4 fries {i+1}', (B[i][0], 470.4, B[i][1], 489.4), -2.4, 1.3, None if i % 2 else box(0, 0, 9e3, 9e3).difference(Point((176.8, 0, 424)[i], 480).buffer(7)))
    for x in (B[0][0]+45.8, B[2][0]+45): kring(g, x, 480, 6.2, 't1.4+1.2', -2); g.vlak(Point(x, 480).buffer(6.3), -1.4, 2); kop(g, x, 480.4, 9.4, -1, 'krul', baard=.4, vrouw=0)
    for c in C: x = max(c-.6, X0+8.4); g.vlak((max(X0, c-9), 463, c+8.4, 498), .8, 2); kop(g, x, 479.6, 11, .8, 'golf', baard=.9, vrouw=0); g.vlak([(x-3.4, 465.4), (x+3.4, 465.4), (x+6.4, 475.6), (x-6.4, 475.6)], 1.8, 2); [bloemblad(g, x+s*4, 487, 9, 4.4, 180-s*26, 2, .8, .7) for s in (1, -1)]; bloemblad(g, x, 488, 8.4, 5, 180, 2.4, .8, .7)
    # de vakken
    for i, (c, e) in enumerate(D):
        m = c+61.4; a, b = m-42.6, m+42.6; snijd = i == 3; kn = box(*knip); H = [(0, 0), (0, 1.2), (1, 1.2), (1.2, .2), (2.2, .2), (2.6, -.6)]
        g.vlak((c+8, 509, a, 720), 0, 12); snijd or g.vlak((b, 509, e-8, 720), 0, 12); z = lambda v, *k: [g.vlak(d, *k) for d in delen(g.vorm(v).intersection(kn))]
        P = box(a, 509, b, 609); knip_rand(g, P, H, 0, kn, N, 9); Q = Point(m, 539).buffer(28.8, quad_segs=24).union(box(m-28.8, 539, m+28.8, 609)); z(P.buffer(-2.4, join_style=2).difference(Q), -1.6, 12)
        boog = Polygon([(m-29.2, 540), *cirkelboog(m, 539, 29.2, 180, 0, stap=5), (m+29.2, 540), (m+26, 540), *cirkelboog(m, 539, 26, 180, 0, stap=5)[::-1], (m-26, 540)]).buffer(0); glad(g, lambda: z(boog, -.4, 6)); glad(g, lambda: z(boog.buffer(-1, join_style=2), .3, 2)); z((m-29, 510, m+29, 608.6), -5, 12)
        # zwikken met een roos en krullen, naar de plaat
        W = ((136.8, 510.4, 217, 538.4), (261, 510.4, 341, 538.4), (384.6, 510.4, 465, 538.4), (508.4, 510.4, 551, 538.4))[i]; mm = (176.4, 300.6, 424.4, 547.9)[i]; vlakwerk_51(g, f'4 zwik {i+1}', W, -1.6, 1.2, box(0, 0, 9e3, 9e3).difference(Point(mm, 539).buffer(30, quad_segs=24)).difference(unary_union([Point(mm+s*32.6, 518.6).buffer(5.2) for s in (1, -1)])), bol_=.7)
        for s in (1, -1):
            if snijd and s > 0: continue
            x = m+s*32.6; schijf(g, x, 518.6, [(4.8, 0), (4.8, .8), (4, .8), (3.8, 0)], -1.6); [bloemblad(g, x, 518.6, 3.7, 2, 45*j, 1.2, -1.4, .4) for j in range(8)]; bol(g, x, 518.6, 1, 1, hoog=1.8, uit=-1.4)
        if not snijd or 1: krul_ = lambda s: krul(g, m+s*2.6, 516, 2.4, s, 90, 1.2, .3, None, 1.2); [krul_(s) for s in (1, -1) if not (snijd and s > 0)]; m < X1-4 and (bloemblad(g, m, 511, 10.6, 5.4, 180, 2.6, .8, .7), g.vlak((m-3.6, 509.6, m+3.6, 512), 1.6, 2))
        for j, s in enumerate((-1, 1)):
            if snijd and s > 0: continue
            x0, x1 = sorted((m+s*25.4, m+s*40.6)); O = {(0, -1): (138, 149), (0, 1): (204, 215.6), (1, -1): (262, 273), (1, 1): (329, 340.4), (2, -1): (386, 398), (2, 1): (452, 464), (3, -1): (509, 521)}[i, s]; g.vlak((x0, 549, x1, 600), -1.2, 12, N, [(x0+1.8, 551, x1-1.8, 598)]); rand_(g, (x0+1.8, 551, x1-1.8, 598), [(0, 0), (0, .6), (.6, .6), (.8, -1.4)], -1.2, 1); g.vlak((x0+2, 551.4, x1-2, 597.6), -2.6, 2); vlakwerk_51(g, f'4 stijl {i+1}{"lr"[j]}', (O[0], 551.6, O[1], 597.6), -2.6, 1.1)
            w = [(x0, -1.2), (x1, -1.2), (x1, -5)] if s < 0 else [(x0, -5), (x0, -1.2), (x1, -1.2)]
            lijst_51(g, w, [(3.6, 538.6), (3.6, 540), [(3.4, 540.4), (2.8, 542.6), (1.4, 543.6)], (1, 544), (1, 545.4), [(1.6, 545.8), (2, 546.6), (1.6, 547.4)], (.6, 547.8), (.6, 549.2)], vol=0); lijst_51(g, w, [(.4, 599), (.8, 599.4), [(1.6, 599.8), (2, 600.8), (1.6, 601.8)], (.8, 602.2), [(1, 603), (2.2, 603.6), (3, 605)], (3.6, 605.4), (3.6, 608.6)], vol=0)
        # de band met krullen onder de boog
        z((a, 609, b, 621), -.4, 12); knip_rand(g, box(a+3, 609.6, b-3, 619.8), [(0, -.2), (0, .8), (.8, .8), (1, -.2)], -.4, kn); vlakwerk_51(g, f'4 band {i+1}', ((138, 610.8, 215, 618.4), (263, 610.8, 339, 618.4), (386.4, 610.8, 460.6, 618.4), (512, 610.8, 551, 618.4))[i], -.4, 1.2, bol_=.7)
        T = [(0, -.2), (0, 1.8), (1.6, 1.8), (2, .8), (3, .8), (3.4, 1.8), (5, 1.4), (6.4, .4), (7.4, -.6), (8.4, -1), (10, -2.2), (11.4, -3.6), (11.6, -4)]; paneel_51(g, (a, 621, b, 715.2), 0, T, knip); z((a, 715, b, 720), 0, 12)
        werk = (c+16, 740, min(X1, e-16), 793); R = (c+20.6, 743.4, c+103.4, 788.4); werk_51(g, werk, [(R[1], R[3], [(R[0], min(X1, R[2]))])]); paneel_51(g, R, 0, [(0, -.2), (0, 1.6), (1.6, 1.6), (2, .6), (3, .6), (3.4, 1.4), (4.6, .8), (6, -.6), (7.6, -1.4), (8.4, -2.8)], knip)
    # de pilasters
    for i, c in enumerate(C):
        ionisch_vlak(g, c-9, c+9, 3.4, 2, 509.4, 515.6, 5, 518.6, 521, .3, 2, 5); g.vlak((c-11.6, 507.4, c+11.6, 510.6), 5, 2); lijst_51(g, [(c-10.4, 0), (c-10.4, 3), (c+10.4, 3), (c+10.4, 0)], [(.4, 520.6), [(.8, 521), (1.4, 521.8), (.8, 522.6)], (0, 523), (0, 524)], 2)
        groef_51(g, c-12, c+12, 523, 656, 3, 7, 1., 526.6, 652.6, 1., .62, 20.4, 24.4); lijst_51(g, [(c-12.4, 0), (c-12.4, 3), (c+12.4, 3), (c+12.4, 0)], [(0, 655.4), [(.6, 655.8), (1.6, 656.6), (2, 657.8), (1.6, 659), (.6, 659.8)], (0, 660.2)], 2)
        O = [(106.6, 125.4), (229.6, 249.4), (352.6, 373.6), (477, 497)][i]; g.vlak((c-12.2, 660, c+12.2, 720), 3, 2, N, [(c-10, 660.8, c+10, 718.4)]); rand_(g, (c-10, 660.8, c+10, 718.4), [(0, 0), (0, .6), (.6, .6), (.8, -1.6)], 3, 1, N, 1); g.vlak((c-9.8, 661, c+9.8, 718.2), 1.4, 2); vlakwerk_51(g, f'4 trommel {i+1}', (O[0], 661.6, O[1], 717.6), 1.4)
        O = [(102.4, 130), (225.8, 254.2), (349.8, 377.6), (473.4, 501.2)][i]; m = (O[0]+O[1])/2; g.vlak((c-16.4, 740, c+16.4, 793), 4, 2, N, [(c-14.4, 741.6, c+14.4, 790.4)]); rand_(g, (c-14.4, 741.6, c+14.4, 790.4), [(0, 0), (0, .6), (.6, .6), (.8, -1.6)], 4, 1, N, 1); g.vlak((c-14.2, 742, c+14.2, 790), 2.4, 2); q = Point(m, 765.6).buffer(7.8)
        vlakwerk_51(g, f'4 voet {i+1}', (O[0], 742.4, O[1], 789.6), 2.4, binnen=box(*(0, 0, 9e3, 9e3)).difference(q)); schijf(g, m, 765.6, [(7.4, 0), (7.2, 1.2), (6, 1.4), (5.8, .4), (0, .4)], 2.4); kop(g, m, 764.6, 11.4, 2.8, 'krul', baard=0, vrouw=0); bol(g, m, 770.4, 2.6, 1.6, 2.2, hoog=2.4, uit=2.8)
    P = [(0, 719.6), (1.4, 720.4), (1.4, 722.6), (2, 723), (2, 724.8), [(2.4, 725.2), (3.4, 726.4), (4, 728)], (4.6, 728.4), (4.6, 730.6), (6.6, 731), (6.6, 732.4), [(6.2, 733), (5, 735)], (4.4, 735.4), (4.4, 737), (2.4, 737.4), [(2, 738), (.6, 739.6)], (.2, 740.2)]
    lijst_51(g, weg(13, 13, 3.4), P); lijst_51(g, weg(16.4, 16.4, 4), [(.4, 791.4), (.6, 793.4), [(1, 794), (1.6, 795.2), (1.4, 796.6)], (1.2, 797), [(1.4, 797.6), (3, 798.8), (4, 801)], (4.6, 801.4), (4.6, 805.6)]); g.vlak((C[0]-16, 792, X1, 805.6), 0, 12)


@recht(0, HOUT)
def fig_4b(g):
    """De doorsnede over a-b: de regels zijn geprofileerd, de paneelen steken er met afgeschuinde randen in."""
    A, Z = 14, 14; v = lambda P, u=A, d=Z, m=KOPS: g.vlak(omtreklijn(P) if any(isinstance(q, list) for q in P) else P, u, d, m)
    g.vlak((590, 438, 598, 836), A+2, Z, MORTEL)
    v([(598, 440), (723, 440), (723, 443), [(722, 443.4), (714, 444.4), (709, 447.4), (707.6, 451)], (700, 451.6), (700, 453.4), [(699, 454), (697.6, 456.6), (696, 457)], (696, 460), (691, 460), (691, 457), (661, 460.6), (598, 460.6)])
    v([(598, 460.6), (614, 460.6), (614, 508.4), (598, 508.4)]); v([(614, 460.6), (637, 460.6), (637, 516), [(637, 518), (633, 524), (630, 531), (626.4, 533)], (626.4, 520.6), (621.6, 520.6), (620, 533), (614, 533)])
    v([(637, 460.6), (661, 460.6), [(660.6, 465), (657.6, 470), (652.6, 473.6), (648, 474.6)], (648, 477.4), (643, 477.8), (643, 480.6), (640.4, 480.6), (640.4, 496.4), (649, 496.4), [(649, 498), (648, 501), (644.4, 504)], (643, 504.4), (643, 510), (640.4, 512.6), (637, 512.6)]); g.vlak((640.4, 480.6, 643, 496.4), 6, Z)
    v([(637, 517.6), (641, 517.6), (640.6, 521), (637, 523), (637, 527), (633.6, 531), (630, 531), (637, 517.6)])
    v([(621.8, 520.6), (626.4, 520.6), (626.4, 587), (622.4, 587), (621, 578), [(620.4, 574), (617.6, 569.6), (614, 566)], (614, 541.4), [(616.6, 539.6), (619.6, 536), (620.6, 532)]], 10, 10, HOUT)
    v([(614, 575), (620, 575), (621.8, 587.6), (626.8, 587.6), (626.8, 575), (630, 575), (633.6, 578.4), (633.6, 582), (637, 584), [(637, 585), (640, 586), (640.8, 588.6), (640, 591)], (635, 591.4), (635, 598), (649, 598), [(649, 600), (647.6, 603.6), (644.6, 606)], (642.4, 608), (642.4, 621), (640, 621.6), (640, 628), (637, 632), (636, 635.6), (625.6, 635.6), (625.6, 622.6), (621, 622.6), (620, 635.6), (614, 635.6)])
    v([(621, 622.6), (625.4, 622.6), (625.4, 707), (620.6, 707), (619.4, 698), [(618.4, 694), (616, 690), (613.6, 687.6)], (613.6, 645), [(616, 641), (619, 638), (620, 634)]], 10, 10, HOUT); g.vlak((625.6, 635.6, 630, 696), 3, Z)
    v([(610.4, 696), (619, 696), (620.4, 707.4), (625.6, 707.4), (625.6, 696), (639.4, 696), [(639, 698.6), (636, 702), (633.4, 705), (631, 710), (627, 714), (624, 718)], [(622, 721), (620, 726), (621, 732), (625, 738)], (628, 740), (628, 742), (633.6, 745), (633.6, 750), (637.6, 753.6), [(638, 754.6), (640.4, 757.4), (640, 761), (636.6, 763)], (634, 765), (631.6, 769), (631, 775), (627, 777), (627, 782), (630, 783), (629.6, 787), (625, 788.6), (623, 791.4), (619.8, 791.4), (619.8, 781), (615.6, 781), (613, 791.4), (610.4, 791.4)]); g.vlak((620, 716, 625, 738), 4, Z)
    v([(615.8, 781), (619.6, 781), (619.6, 824), (616, 822), (613, 825), (610.4, 826), (610.4, 800), [(612, 796), (613.6, 790), (615, 785)]], 10, 10, HOUT)


def arabesk_51(g, c, U, b, y0, y1, M, cel=.36, top=2.6, hx=None, lx=None):
    """Een staand kandelaberornament: M = [(soort, y, hoogte, breedte), ...] van motieven op een steel, links en rechts gelijk."""
    k = Klei((c-b, y0, c+b, y1), cel); k.beperk(box(c-b if lx is None else lx, y0, c+b if hx is None else hx, y1)); k.streng([(c, y0+2), (c, y1-2)], .9, 1.4, .3)
    for m, y, h, w in M:
        for s in (1, -1):
            f = lambda *q: vloei([(c+s*w*x, y-h*t) for x, t in q], 6)
            if m == 'blad': k.blad(f((0, 0), (.5, .28), (.8, .7), (.72, 1)), .58*w, top, .3, .7, .45, .34, 3)
            if m == 'hang': k.blad(f((0, 1), (.55, .8), (.85, .35), (.7, 0)), .58*w, top, .3, .7, .45, .34, 3)
            if m == 'krul': k.streng([*f((0, 0), (.4, .1), (.95, .3)), *voluut(c+s*.62*w, y-.62*h, .36*w, -s, -20 if s > 0 else 200, 1.25)[3:]], .17*w, top, .3, .1*w); k.blad(f((.35, .1), (.5, -.12), (.85, -.2)), .24*w, top*.8, .3, .5)
            if m == 'peer': k.streng(f((0, 0), (.7, .2), (1, .5), (.6, .8), (0, 1)), .2*w, top*.9, .3); k.blad(f((0, .1), (.3, .3), (.36, .62)), .4*w, top, .3, .5)
            if m == 'doek': k.streng(f((0, 1), (.4, .35), (.8, .5), (1, .95)), .3*w, top*.8, .3, .16*w); k.streng(f((1, .95), (.95, .4), (.9, 0)), .18*w, top*.7, .3, .1*w)
            if m == 'dolfijn': k.streng(f((.1, .1), (.6, 0), (.95, .3), (.7, .62), (.4, .7), (.45, 1)), .42*w, top*1.15, .3, .12*w); k.bult(c+s*.62*w, y-.1*h, .1*w, .1*w, -1)
        if m == 'waaier': [k.blad([(c+.12*w*math.sin(a), y-.1*h), (c+w*math.sin(a), y-h*(.12+.88*math.cos(a)))], .42*w, top, .3, .6, .7) for a in (math.radians(d) for d in (-76, -48, -24, 0, 24, 48, 76))]
        if m == 'bal': k.bol(c, y-h/2, w, h/2, top*1.3)
        if m == 'kelk': k.vorm(Polygon([(c-w, y-h), (c+w, y-h), *vloei([(c+w, y-h), (c+.7*w, y-.5*h), (c+.2*w, y-.24*h), (c+.4*w, y)], 5), *vloei([(c-.4*w, y), (c-.2*w, y-.24*h), (c-.7*w, y-.5*h), (c-w, y-h)], 5)]).buffer(0), top*1.2, 1.6); [k.groef([(c+x*w, y-.9*h), (c+x*.4*w, y-.45*h)], .16*w, .9) for x in (-.55, 0, .55)]; k.streng([(c-1.1*w, y-h), (c+1.1*w, y-h)], .16*h+.8, top*1.3)
        if m == 'kroon': k.streng([(c-w, y), (c+w, y)], .34*h, top); k.streng([(c-w, y-.9*h), (c+w, y-.9*h)], .3*h, top); [k.bol(c+w*x/3, y-.45*h, .12*w, .24*h, top*.8) for x in (-3, -2, -1, 0, 1, 2, 3)]
        if m == 'kop': k.bol(c, y-.5*h, .5*w, .5*h, top*1.6); k.gezicht(c, y-.82*h, y, .4*w); [k.streng(vloei([(c+s*.1*w, y-h), (c+s*.55*w, y-.75*h), (c+s*.55*w, y-.3*h)], 5), .3*w, top*1.3, .3, .2*w) for s in (1, -1)]
    k.klaar(g, U, N, .32, None, 1, 6, 1)


def rank_51(k, P, b, top, tak=(), oog=2.4):
    """Een rank langs P met zijbladen: tak = [(plaats 0..1, lengte, kant, breedte), ...]."""
    W = vloei(P, 7); k.streng(W, b, top, .4, b*.55); L = LineString(W); oog and k.bol(*W[-1], oog, oog, top*1.2)
    for t, l, s, w in tak:
        a, e = L.interpolate(t, True), L.interpolate(min(1, t+.02), True); d = math.atan2(e.y-a.y, e.x-a.x); f = lambda q, z: (a.x+q*math.cos(d)-s*z*math.sin(d), a.y+q*math.sin(d)+s*z*math.cos(d)); k.blad(vloei([(a.x, a.y), f(.45*l, .42*l), f(.75*l, .95*l)], 5), w, top, .4, .8, .45, .34, 3)


def schelpen_51(g, x0, x1, X, y0, y1, drager, r, op=0, cel=.42):
    """Een rij schelpvormige bladen op een gebogen lijst: een halve boog met drie bladen erin; met `op` staan ze ondersteboven."""
    k = Klei((x0, y0-.6, x1, y1+.6), cel).beperk(box(x0, y0, x1, y1)); h = y1-y0; Y = lambda t: y1-h*t if op else y0+h*t
    for x in X:
        k.streng([(x+r*math.cos(a), Y(.12+.8*math.sin(a))) for a in (math.pi*i/16 for i in range(17))], 1.5, 1.7, .2)
        for a in (-38, 0, 38): b = math.radians(a); k.blad([(x+.12*r*math.sin(b), Y(.12)), (x+.66*r*math.sin(b), Y(.12+.58*math.cos(b)))], .42*r, 2., .3, .5, .6)
    for a, b in zip(X, X[1:]): m = (a+b)/2; k.blad([(m, Y(1)), (m, Y(.3))], .4*r, 1.5, .2, .4, .3)
    k.klaar(g, 0, N, .35, drager, 1, 6, 1)


def kapiteel_5(g, c, U, soort):
    """Een Vroeg-Renaissance kapiteel: dekplaat met een bloem, twee krullen en bladen op een smalle hals."""
    g.vlak([(c-9, 499), (c+9, 499), (c+8, 516.4), (c-8, 516.4)], U, 2); lijst_51(g, [(c-9.6, 0), (c-9.6, U), (c+9.6, U), (c+9.6, 0)], [(4.4, 487.4), (4.4, 489.4), [(4, 489.8), (3.2, 491), (1.6, 491.8)], (1, 492), (1, 493.4)], 2.4)
    g.vlak([(c-11, 493), (c+11, 493), (c+9, 500), (c-9, 500)], U+1, 2)
    for s in (1, -1):
        krul(g, c+s*10, 498, 4.2, s, 90, 1.5, .26, [(c+s*2.6, 496), (c+s*6, 493.6)], U+1.4); [bloemblad(g, c+s*x, 516, l, 5.4, s*a, 2.2, U, .6) for x, l, a in ((5.6, 14, 16), (2, 11, 4))]
        if soort: bloemblad(g, c+s*3, 497, 9, 4, s*150, 1.6, U+1, .7)
    roosje(g, c, 494, 4, 6, U+3) if not soort else (kop(g, c, 494.6, 8, U+2.4, 'blad'))
    bloemblad(g, c, 516, 13, 6, 0, 2.6, U+.4, .5); lijst_51(g, [(c-8, 0), (c-8, U), (c+8, U), (c+8, 0)], [(0, 515.6), [(1.4, 516), (3, 516.6), (3.4, 517.4), (3, 518.4)], (2, 518.6), [(1.8, 519), (.8, 520)], (.4, 520.6)], 2.2)


ARABESK_5 = [
    [('blad', 698, 13, 6.4), ('peer', 688, 20, 5.4), ('kelk', 668, 8, 4.4), ('krul', 660, 12, 6.6), ('hang', 648, 12, 6), ('peer', 648, 16, 6), ('bal', 632, 4, 2.4), ('krul', 628, 13, 6.6), ('blad', 616, 12, 6.2), ('kroon', 603, 5, 5), ('peer', 597, 26, 6), ('blad', 571, 13, 6.4), ('kelk', 558, 9, 4.6), ('dolfijn', 548, 14, 6.6), ('waaier', 535, 12, 6)],
    [('dolfijn', 698, 15, 6.6), ('bal', 684, 6, 3), ('blad', 677, 12, 6), ('kelk', 666, 9, 4.8), ('waaier', 656, 10, 6), ('hang', 646, 12, 6), ('peer', 634, 14, 5.4), ('krul', 620, 13, 6.8), ('kelk', 606, 10, 5), ('doek', 600, 14, 6.6), ('kop', 586, 11, 8), ('bal', 574, 5, 2.6), ('blad', 568, 12, 6.4), ('kroon', 554, 4.6, 5.4), ('krul', 549, 13, 6.8), ('waaier', 534, 11, 6)],
    [('peer', 698, 20, 6), ('blad', 678, 12, 6.4), ('krul', 666, 13, 6.8), ('hang', 652, 11, 6), ('peer', 640, 15, 5), ('kroon', 624, 4.6, 5.6), ('bal', 616, 10, 5), ('blad', 604, 13, 6.4), ('krul', 590, 12, 6.6), ('peer', 577, 24, 6.4), ('kelk', 551, 9, 4.6), ('blad', 542, 9, 6), ('bal', 533, 9, 4.4)]]


def borst_5(g, x):
    """Twee groote krullen met bladen uit een kopje in de borstwering."""
    k = Klei((x-51, 746, x+51, 779), .42); k.beperk(box(x-50.4, 747, x+50.4, 778.4))
    for s in (1, -1):
        f = lambda *q: [(x+s*a, b) for a, b in q]; rank_51(k, f((4, 763), (14, 772), (28, 776), (42, 771.6), (48.6, 761), (46.4, 751.4), (39.4, 749), (36.6, 754), (40, 757)), 4.6, 3.6, ((.3, 9, -s, 6), (.74, 5, -s, 4)), 2); k.groef(vloei(f((6, 765), (15, 772), (28, 775.6), (41, 771), (47.6, 761), (45.6, 752)), 6), 1.3, 1.6)
        rank_51(k, f((4, 762), (13, 763), (20, 756), (21.4, 750.4), (16.4, 748.4), (13, 751.6), (15, 755.6)), 3, 3.4, (), 1.9); k.blad(vloei(f((18, 761.6), (28, 753.6), (36, 757), (33, 764)), 6), 6, 3.6, .4, .9, .5, .3, 4); k.blad(vloei(f((16, 768), (24, 764), (34, 768)), 6), 6, 3.4, .4, .9, .5, .3, 3); k.blad(vloei(f((2, 766), (5, 772), (11, 778)), 5), 4.6, 3, .4, .7)
    k.blad([(x, 764), (x, 778.4)], 5, 3.4, .4, .8); k.bol(x, 762.4, 4.4, 3, 4); k.klaar(g, 0, N, .36, None, 1, 6, 1)


@recht(0, HOUT)
def fig_5(g):
    X0, X1 = 736, 1035; P = [(751, 736, 766), (883.6, 868.6, 898.8), (1019.4, 1004.4, 1035)]; M = [(817.5, 51), (951.6, 51)]
    def weg(a, u, r=0.):
        w = [(X0, r+u)]
        for i, (c, *_) in enumerate(P):
            if i: w += [(c-a, r), (c-a, r+u)]
            w += [(c+a, r+u), (c+a, r)] if i < 2 else [(X1, r+u)]
        return w
    # de kroonlijst: schelpen, boogjes en een golfband
    lijst_51(g, weg(10.6, 3), [(21, 391.4), (21, 394.8), (20, 395.2), [(19.4, 396), (18, 399), (14, 403), (12, 404.6)], (11.4, 405), (9, 405.2), (9, 413.8), (8.6, 414.2), (8.6, 416.6), (5, 417), (5, 425), [(4, 425.6), (1.6, 427), (.6, 428)]]); D = [(20, 395), (19.4, 396), (18, 399), (14, 403), (11.6, 405)]
    for a, b, u in ((X0, 782, 3), (782, 852, 0), (853, 914, 3), (916, 987, 0), (988, X1, 3)): n = max(1, round((b-a)/18.4)); s = (b-a)/n; schelpen_51(g, a, b, [a+s*(i+.5) for i in range(n)], 395.4, 404.6, [(v+u, y) for v, y in D], s*.43)
    tanden_51(g, weg(10.6, 3), 406, 413.4, 7.2, 2, 9, .62); [vlakwerk_51(g, f'5 golf {i}', (a, 417.6-(a-736)*.0085, b, 425-(a-736)*.0085), 5+u, 1.1, helt=.0085, bol_=.6) for i, (a, b, u) in enumerate(((736, 766.4, 3), (767, 867.6, 0), (868.6, 899.4, 3), (900, 1002.6, 0), (1003.4, 1034.6, 3)))]
    # het fries
    g.vlak((X0, 426, X1, 465), 0, 12)
    for i, (c, *_) in enumerate(P):
        g.vlak((c-8.8, 427, c+8.8, 463), 3, 2, N, [(c-6.6, 429, c+6.6, 461.4)]); inzet(g, (c-6.6, 429, c+6.6, 461.4), 3, [(0, 0), (0, .5), (.6, .5), (.8, -1.2)], 1.6, N, 2)
    for s in (1, -1):
        for y, r in ((436.6, 5.2), (453, 5.6)): kring(g, 751.6, y, r-1.5, [(0, -.2), (0, 1.1), (1.5, 1.1), (1.5, -.2)], 1.6) if s > 0 else None
        f = lambda *q: vloei([(1020+s*x, y) for x, y in q], 6); steel(g, f((-3.6, 432), (-5.4, 436), (-1, 443), (4.4, 451), (4, 457), (0, 459.6)), .9, .9, 1.8 if s > 0 else 2.2, 1.3); steel(g, f((3.4, 437), (1, 434), (4, 431.6), (5.4, 435)), .7, .6, 1.7, 1.3); bloemblad(g, 884.4+s*2.6, 460, 17, 4.6, s*12, 1.6, 1.6, .7); bloemblad(g, 884.4+s*2.8, 446, 16, 4.4, s*14, 1.6, 1.6, .7)
    bol(g, 751.6, 444.8, 2.4, 2, hoog=2.6, uit=1.8); steel(g, [(884.4, 461), (884.4, 430)], 1, .8, 1.8, 1.3)
    for c in (818.6, 954.4):
        k = Klei((c-55, 428, c+55, 462), .42); k.beperk(box(c-54.6, 428.6, c+54.6, 461.8))
        for s in (1, -1):
            f = lambda *q: [(c+s*x, y) for x, y in q]; rank_51(k, f((2, 451), (14, 452), (25, 446), (28, 437), (23, 430.6), (15, 432), (13.6, 437.6), (18, 440)), 3.4, 3.4, ((.16, 8, s, 5), (.34, 8, s, 5), (.5, 7, s, 4.6), (.3, 7, -s, 4.4), (.62, 6, s, 4.2)), 2.2)
            rank_51(k, f((3, 453), (16, 459), (30, 459), (37, 453), (34, 448.6), (30.6, 451)), 2.8, 3, ((.3, 7, -s, 4.4), (.55, 6.4, -s, 4), (.62, 7, s, 4.4)), 1.7)
            for q, w in (((27, 445), (34, 440), (40, 432)), 7), (((37, 453), (44, 456), (52, 460)), 6.4), (((36, 441), (44, 437), (52, 430)), 7), (((38, 446), (45, 445), (53, 443)), 7), (((38, 449), (46, 450), (53, 453)), 6): k.blad(vloei(f(*q), 6), w, 3.4, .4, .9, .5, .36, 4)
        for a in (-50, -25, 0, 25, 50): t = math.radians(a); k.blad([(c+2*math.sin(t), 448), (c+14*math.sin(t), 448-18*math.cos(t))], 5, 3.4, .4, .7, .6)
        k.bol(c, 449.6, 3.4, 3, 4.6); k.blad([(c, 451), (c, 461)], 5, 3, .4, .7); k.klaar(g, 0, N, .36, None, 1, 6, 1)
    # de lijst boven de bogen
    lijst_51(g, weg(14.4, 3), [(12, 463), (12, 465.4), (10, 465.8), [(9.4, 466.6), (8, 468.4), (7.4, 469.8)], (7.4, 472.8), (6, 473.2), (5, 479.4), (5, 482), [(4, 482.6), (3, 484.4)], (2.6, 484.8), (2.6, 487.4)]); [parels(g, [(a, 467.6), (b, 467.6)], 5.2, 1.3, u+8.2) for a, b, u in ((737, 773, 3), (775, 860, 0), (862, 905, 3), (909, 996, 0), (998, 1034, 3))]
    for a, b, u in ((736.6, 771, 3), (774, 863, 0), (865, 903, 3), (907, 999, 0), (1001, 1034.4, 3)):
        n = max(1, round((b-a)/8.6)); s = (b-a)/n; g.samen(lambda: [steel(g, vloei([(a+s*(i+x), y) for x, y in ((.04, 478.2), (.3, 478), (.62, 475.4), (.86, 474.6), (.96, 476), (.8, 477))], 5), 1, .7, 5.6+u, 1.2) for i in range(n)])
    # bogen met een schelp
    for c, R in M:
        boog = lambda r: Polygon([(c+r*math.cos(math.radians(t)), 540-r*math.sin(math.radians(t))) for t in range(0, 181, 4)]); V = box(c-51.4, 487, c+51.4, 540.4); g.vlak((c-51.4, 540, c+51.4, 722), -4, 12); g.vlak(boog(43), -5.6, 12)
        z = V.difference(boog(51)); [g.vlak(d, 0, 12) for d in delen(z)]
        for r0, r1, u in ((49, 51.2, 1.4), (47.2, 49.2, .4), (43.4, 47.4, -1), (41.4, 43.6, .6)): glad(g, lambda: plaatje(g, boog(r1).difference(boog(r0)), u+12, (u-12)/2, N))
        for i in range(26): t = math.radians(180*(i+.5)/26); bol(g, c+45.3*math.cos(t), 540-45.3*math.sin(t), 1.5, 1, None, 90-math.degrees(t), 1.4, -1)
        g.vlak((c-51.4, 539.6, c+51.4, 541.2), 1, 12)
        for s in (1, -1): p = Polygon([(c+s*48.6, 490.6), (c+s*30, 490.6), (c+s*48.6, 508)]); rand_(g, p, [(0, -.2), (0, .8), (.9, .8), (.9, -.2)], 0, 1); rand_(g, p.buffer(-3, join_style=2), [(0, -.2), (0, .8), (.8, .8), (.8, -.2)], 0, 1); bol(g, c+s*44.2, 497, 1.3, 1.3, hoog=1.6, uit=0)
        k = Klei((c-34, 495, c+34, 541), .5); m = 530.6
        for a, l, b in ((-96, 17, 8), (-75, 25, 9), (-54, 28, 9.4), (-33, 28.6, 9.6), (-11, 29, 9.8), (11, 29, 9.8), (33, 28.6, 9.6), (54, 28, 9.4), (75, 25, 9), (96, 17, 8)): t = math.radians(a); p = lambda q: (c+q*math.sin(t), m-q*math.cos(t)); k.streng([p(3), p(l)], 1.6, 5.4, .8, b); k.groef([p(6), p(l+3)], b*.5, 2.6, .8, 0)
        for s in (1, -1): k.streng(voluut(c+s*8, 535.6, 3.4, s, 180 if s > 0 else 0, 1.2), 2, 5, .8, 1.2)
        k.bol(c, 533.4, 3.4, 3.4, 6); k.klaar(g, -5.6, N, .4, None, 1, 6, 1)
    # de pilasters
    for i, (c, a, b) in enumerate(P):
        g.vlak((a, 487, b, 722), 0, 12); kapiteel_5(g, c, 3, i % 2); 
        g.vlak((c-9, 520, c+9, 701), 3, 2, N, [(c-7.4, 521, c+7.4, 699.4)]); inzet(g, (c-7.4, 521, c+7.4, 699.4), 3, [(0, 0), (0, .5), (.5, .5), (.7, -1.2)], 1.4, N, 2); arabesk_51(g, c, 1.4, 6.9, 521.4, 699, ARABESK_5[i])
        lijst_51(g, [(c-9, 0), (c-9, 3), (c+9, 3), (c+9, 0)], [(.2, 699.6), [(.8, 701), (2, 702.4), (2.6, 703.2)], [(3.4, 703.6), (3.8, 704.6), (3.4, 705.6)], (2.2, 706), [(1.6, 707.4), (2, 709)], (3, 709.6), (3, 710.4), [(4.4, 710.6), (6, 712), (6.4, 713.6), (6, 715.2), (5.4, 716)], (6.4, 716.4), (6.4, 721.6)], 2.4)
    # de borstwering
    L = weg(15, 1.4); lijst_51(g, L, [(1.6, 720.8), (1.6, 722.4), [(2, 723), (4, 726), (9, 730), (12, 732)], (12.4, 732.6), (12.4, 734.6), [(11.4, 735.4), (8, 738), (4, 741.4), (2.4, 744)], (1.6, 744.4), (1.6, 746.6)]); Z = [(736, 768, 1.4), (780, 856, 0), (858, 911, 1.4), (916, 987, 0), (1001, 1035, 1.4)]
    for a, b, u in Z:
        n = max(1, round((b-a)/15.6)); s = (b-a)/n; X = [a+s*(i+.5) for i in range(n)]; schelpen_51(g, a, b, X, 722.4, 732.4, [(v+u, y) for v, y in ((1.6, 722.4), (2, 723), (4, 726), (9, 730), (12, 732.4))], s*.43); schelpen_51(g, a, b, X, 735, 744.4, [(v+u, y) for v, y in ((11.6, 735), (8, 738), (4, 741.4), (2.2, 744.4))], s*.43, 1)
        n = max(1, round((b-a)/22)); s = (b-a)/n; schelpen_51(g, a, b, [a+s*(i+.5) for i in range(n)], 780.4, 792, [(v+u, y) for v, y in ((1.6, 780.4), (2.6, 783), (6, 788), (9, 792))], s*.4)
    g.vlak((X0, 746, X1, 803), 0, 12); lijst_51(g, L, [(.8, 778.4), (1.4, 780.2), [(1.6, 780.6), (2.6, 783), (6, 788), (9, 792)], (9.6, 792.4), (9.6, 794.6), (8, 795), (8, 803.4)])
    B = lambda v, w, u, h: rand_(g, v, [(0, -.2), (0, h), (w, h), (w, -.2)], u, 1)
    for c, *_ in P: c -= .2; g.vlak((c-15, 746, c+15, 779), 1.4, 2); B((c-12.6, 749, c+12.6, 776.6), 1.5, 1.4, 1.); B((c-9, 752.6, c+9, 773), 1.5, 1.4, 1.); B(Polygon([(c, 749), (c+12.6, 762.8), (c, 776.6), (c-12.6, 762.8)]), 1.5, 1.4, 1.5)
    for x in (817.4, 951.6): borst_5(g, x); kop(g, x, 753, 10.6, 1.4, 'golf')


def kandelaar_6(g, c, u, P, y0):
    """Een gedraaide zuil tegen een stijl; P = [(straal, hoogte onder y0), ...]."""
    gedraaid(g, c, u, [[(r, y0+y) for r, y in P]])


KAARS_6 = [(4.6, 0), (4.6, 1.6), (3, 2), (3, 3.6), (4.8, 4.4), (5, 5), (4.8, 5.6), (2.6, 6.4), (2.4, 7.4), (4.2, 8.6), (5.6, 11), (5.6, 13), (4.2, 15), (2.6, 16.4), (4.4, 17), (4.6, 18), (4.4, 19), (2.8, 19.6), (2.8, 21), (4.6, 21.6), (4.6, 22.8), (2.6, 23.6), (2.8, 26), (3.8, 33), (4, 35.4), (5, 36), (5, 37), (3, 37.8), (3, 39.4), (4.6, 41.6), (5.2, 45), (5, 48), (3.6, 51.6), (2.6, 53.6), (4.8, 54.2), (5, 55.2), (4.8, 56.2), (2.8, 56.8), (2.8, 60.6), (4.6, 61.2), (4.6, 62.4), (3, 63), (3, 64.6), (4.4, 67), (4.8, 70), (4, 73), (2.8, 74.8), (4.8, 75.4), (5, 76.4), (4.8, 77.4), (3, 78), (3, 79), (4.6, 80.6), (4.8, 83), (3.6, 85), (3.8, 87), (4.2, 104), (5, 104.6), (5, 106), (3, 106.6), (3.4, 108.6), (4.8, 112), (5, 116), (4.6, 119), (5.4, 119.6), (5.4, 121.4), (4.4, 122), (3.6, 125), (1.8, 128), (.1, 129)]


ARABESK_6 = [
    [('hang', 1111, 13, 9), ('waaier', 1099, 9, 8), ('dolfijn', 1092, 13, 10), ('kelk', 1078, 7, 5), ('krul', 1071, 12, 10.4), ('kroon', 1058, 5.6, 9.6), ('doek', 1051, 11, 10.6), ('peer', 1041, 13, 9), ('waaier', 1030, 11, 9), ('blad', 1018, 9, 10), ('hang', 1010, 6, 10)],
    [('waaier', 1111, 12, 10), ('dolfijn', 1100, 14, 10.4), ('doek', 1084, 13, 10.6), ('kelk', 1070, 8, 6), ('blad', 1062, 11, 10.4), ('krul', 1050, 12, 10.4), ('kroon', 1037, 7, 8.6), ('krul', 1029, 12, 10.4), ('bal', 1016, 5, 3), ('waaier', 1012, 8.4, 10)],
    [('blad', 1111, 14, 10.4), ('krul', 1096, 13, 10.6), ('peer', 1083, 14, 8), ('dolfijn', 1068, 13, 10.4), ('kelk', 1055, 8, 6), ('blad', 1047, 12, 10.4), ('krul', 1034, 13, 10.6), ('waaier', 1020, 13, 10)],
    [('hang', 1219, 12, 6), ('krul', 1208, 13, 10.4), ('waaier', 1196, 9, 9), ('hang', 1187, 11, 10.4), ('peer', 1177, 12, 8), ('dolfijn', 1165, 12, 10.4), ('kroon', 1152.6, 3, 9)],
    [('hang', 1207, 9, 4), ('doek', 1199, 20, 11), ('hang', 1190, 13, 9), ('kop', 1184, 24, 15), ('waaier', 1160, 9, 10)],
    [('hang', 1219, 12, 6), ('krul', 1208, 13, 10.4), ('blad', 1194, 12, 10), ('peer', 1181, 14, 9), ('krul', 1166, 13, 10.4)]]


def fries_6(g):
    """Het gesneden fries: een krans met een monogram, een gevleugeld figuurtje en twee ronde ranken."""
    k = Klei((126, 917, 267, 978), .5); k.beperk(box(126.6, 918, 266.2, 977)); W = lambda c, y, r, a, b, n=16: [(c+r*math.cos(math.radians(a+(b-a)*i/n)), y-r*math.sin(math.radians(a+(b-a)*i/n))) for i in range(n+1)]
    k.streng(W(131, 947, 27, 96, -96, 24), 5, 3.2, .4)
    for i in range(15): t = math.radians(84-12*i); [k.blad(vloei([(131+24*math.cos(t), 947-24*math.sin(t)), (131+27*math.cos(t-.12), 947-27*math.sin(t-.12)), (131+(27+m*4.4)*math.cos(t-.26), 947-(27+m*4.4)*math.sin(t-.26))], 4), 4, 4, .8, .7) for m in (1, -1)]
    [k.streng(q, 2, 3, .4) for q in ([(128, 941.6), (149, 941.6)], [(136, 929), (136, 940)], [(132, 933.6), (140, 933.6)], [(130, 945), (130, 960)], [(138, 945), (138, 960)], [(130, 952), (147, 952)], [(147, 945), (147, 952)])]
    # het figuurtje met een vleugel
    for i in range(6): k.blad(vloei([(178-.6*i, 934+.6*i), (166-i, 931+1.6*i), (152+2.4*i, 926+3.2*i)], 5), 5, 3.4, .5, .8, .5)
    k.vorm(Polygon(vloei([(174, 927), (170, 936), (164, 944), (160, 950), (168, 956), (176, 948), (181, 938), (180, 929), (174, 927)], 5)).buffer(0), 4.6, 4); k.bol(177, 922.6, 4.6, 5.4, 6); k.streng(vloei([(178, 931), (186, 927), (193, 921)], 5), 3.4, 4.6, .4, 2.2); k.streng(vloei([(166, 951), (160, 960), (153, 967)], 5), 4, 4, .4, 2.4)
    # de ranken
    rank_51(k, [(160, 971), (172, 966), (174, 950), (184, 934), (198, 930), (205, 940), (200, 952), (189, 953), (185, 945), (191, 941)], 4, 3.8, ((.12, 10, 1, 7), (.24, 10, -1, 7), (.36, 9, 1, 6), (.46, 10, 1, 7), (.56, 10, -1, 6), (.66, 8, 1, 5)), 3)
    rank_51(k, [(172, 972), (190, 972), (206, 966), (216, 954), (226, 936), (242, 924), (258, 928), (264, 944), (256, 960), (240, 961), (234, 948), (242, 940), (249, 946)], 4.4, 4, ((.08, 9, -1, 6), (.18, 11, -1, 7), (.28, 11, 1, 8), (.36, 10, -1, 7), (.45, 11, -1, 8), (.52, 9, 1, 6), (.6, 10, -1, 7), (.68, 9, 1, 6), (.76, 8, -1, 6), (.84, 8, 1, 5)), 3.4)
    rank_51(k, [(208, 964), (216, 971), (226, 968), (224, 961), (218, 963)], 2.8, 3.2, ((.3, 6, 1, 4),), 2); rank_51(k, [(203, 932), (212, 923), (224, 921), (228, 929), (221, 934), (217, 930)], 2.8, 3.2, ((.3, 7, 1, 5), (.5, 6, -1, 4)), 2)
    [k.blad(vloei(q, 5), w, 3.6, .4, .8, .5, .32, 4) for q, w in (([(222, 946), (212, 944), (204, 948)], 7), ([(230, 966), (240, 973), (256, 974)], 8), ([(181, 929), (190, 922), (202, 920)], 6), ([(250, 922), (258, 919.6), (266, 922)], 5), ([(172, 962), (180, 958), (188, 962)], 6))]
    k.klaar(g, 0, N, .4, None, 1, 6, 1)


@recht(0, HOUT)
def fig_6(g):
    X0, X1 = 105, 266.6; W = [(X0, -9), (X0, 3), (126, 3), (126, 0), (X1, 0)]; kn = (0, 0, X1, 2000); D = -12
    lijst_51(g, W, [(22, 884.4), (22, 888), (20, 888.4), [(19, 889.6), (17, 891.6)], (16.4, 892), (16.4, 893.6), (15, 894), (14, 896), (12, 896.4), (12, 901.4), [(11.4, 902.4), (8, 907), (5, 910)], (3.6, 910.6), (3.6, 912.6), [(2.6, 913.6), (1, 915)], (1, 917.4)]); tanden_51(g, W, 897, 900.8, 6.2, 2.2, 12, .56)
    for a, b, u in ((95, 136, 3), (137, X1, 0)): n = round((b-a)/5); s = (b-a)/n; bladlijst(g, a, b, 902.4, 908.4, [a+s*(i+.5) for i in range(n)], s, 'h6+4', 8+u, .4)
    # het fries
    g.vlak((X0, 917, X1, 979), 0, 9); g.vlak((X0, 917, 126, 979), 3, 2, N, [(108.6, 919.6, 122.6, 975.6)]); inzet(g, (108.6, 919.6, 122.6, 975.6), 3, [(0, 0), (0, .5), (.6, .5), (1.6, -1), (2.4, -1.6)], .8, N, 2); [plaatje(g, box(112+2*i, 924, 113.1+2*i, 972), 1.2, 1.2, N) for i in range(4)]
    fries_6(g)
    lijst_51(g, W, [(.6, 976.6), (1, 977.6), [(2, 978), (4.6, 979.4), (5, 980)], (6, 980.4), [(7, 981), (7.4, 982.4), (7, 983.6)], (5.6, 984), (5.6, 985.4), [(4.6, 986.4), (2, 989), (.6, 991.8)]]); [bol(g, 109+4.6*i, 988.4, 1, 1, hoog=2, uit=2.4+(3 if 4.6*i < 18 else 0)) for i in range(35) if not 17 < 4.6*i < 21]
    T = [(0, -.2), (0, 1.4), (1.2, 1.4), (1.6, .2), (3, -.8), (3.4, -1.6), (5.4, -3), (6.4, -3.4), (6.8, -4.6), (8, -5)]; V = [(130, 171), (188.6, 229.6), (246, 287)]
    werk_51(g, (X0, 991, X1, 1123), [(992.4, 1119, [(a, min(b, X1)) for a, b in V])], 0, 9)
    for i, (a, b) in enumerate(V):
        paneel_51(g, (a, 992.4, b, 1119), 0, T, kn if b > X1 else None, 9); arabesk_51(g, (a+b)/2+(.3 if i < 2 else 0), -5, 11.8, 1003.4, 1111.6, ARABESK_6[i], .4, 3, None if i < 2 else X1-.4)
    g.vlak((X0, 991, 126, 1123), 3, 2, N, [(108.4, 993, 119.8, 1120)]); inzet(g, (108.4, 993, 119.8, 1120), 3, [(0, 0), (0, .5), (.6, .5), (.8, -1.4)], .6, N, 2); [kandelaar_6(g, c, u, KAARS_6, 992) for c, u in ((114, .8), (179.8, .4), (237.4, .4))]
    # de middenlijst
    lijst_51(g, W, [(.4, 1121), [(1, 1121.6), (3.4, 1123.4), (4.6, 1124.6)], (5.6, 1125), (5.6, 1127), (4, 1127.4), (4, 1133.4), [(3, 1134.4), (1.6, 1136), (.4, 1138.4)]]); [bol(g, 108+4.7*i, 1130.8, 1.5, 1.2, hoog=1.6, uit=4+(3 if 4.7*i < 19 else 0)) for i in range(34) if not 18 < 4.7*i < 23]
    T = [(0, -.2), (0, 1.4), (1.4, 1.4), (1.8, .2), (3.4, -.8), (3.8, -1.8), (6, -3), (8, -5), (8.6, -5.4)]; V = [(127.4, 174.6), (183.4, 232), (241.4, 290)]
    werk_51(g, (X0, 1137, X1, 1351), [(1139, 1336.4, [(a, min(b, X1)) for a, b in V])], 0, 9)
    for i, (a, b) in enumerate(V):
        paneel_51(g, (a, 1139, b, 1336.4), 0, T, kn if b > X1 else None, 9); arabesk_51(g, (a+b)/2, -5.4, 11.6, 1149.6, 1220, ARABESK_6[3+i], .4, 3, None if i < 2 else X1-.4)
    g.vlak((X0, 1137, 125, 1348), 3, 2, N, [(108, 1140, 119.6, 1336)]); inzet(g, (108, 1140, 119.6, 1336), 3, [(0, 0), (0, .5), (.6, .5), (1.4, -1), (2, -1.6)], .8, N, 2); [plaatje(g, box(111+2*i, 1144, 112.1+2*i, 1332), 1.2, 1.2, N) for i in range(4)]
    # de onderbak
    W1 = [(X0-4, -9), (X0-4, 3), (126, 3), (126, 0), (X1, 0)]; lijst_51(g, W, [(1, 1346), [(4.6, 1346.4), (6, 1347.6), (6.4, 1349), (6, 1350.4)], (4, 1351), (3, 1352.4)]); g.vlak((X0-4, 1351, 126, 1443), 3, 9); g.vlak((126, 1351, X1, 1443), 0, 9); [g.vlak((a, 1358, a+3.6, 1434), 1.6, 1) for a in (177.8, 234.6)]
    W2 = [(X0-5, -9), (X0-5, 3.6), (X1, 3.6)]; lijst_51(g, W2, [(1.4, 1441), (1.4, 1445), [(1, 1445.4), (.2, 1446.4)], (0, 1446.6), (0, 1474)]); g.vlak((X0-4, 1441, X1, 1474), 1.6, 9)


def doolhof_7(g, v, U, arm=(15.6, 8, 8.6, 21.6), hart=(5.8, 11.4)):
    """Vier haakvormige lijsten in de hoeken en een rechthoek in het midden."""
    x0, y0, x1, y1 = v; b, h, w, l = arm; K = [(0, -.2), (0, 1.6), (.8, 2.2), (1.8, 1.8), (2.6, .6), (2.6, -.2)]
    for a, s in ((x0, 1), (x1, -1)):
        for e, t in ((y0, 1), (y1, -1)): rand_(g, Polygon([(a, e), (a+s*b, e), (a+s*b, e+t*h), (a+s*w, e+t*h), (a+s*w, e+t*l), (a, e+t*l)]).buffer(0), K, U, 1)
    c, m = (x0+x1)/2, (y0+y1)/2; rand_(g, (c-hart[0], m-hart[1], c+hart[0], m+hart[1]), [(0, -.2), (0, 1.4), (.8, 2), (1.8, 1.4), (2, -.2)], U, 1)


def leeuwtje_7(g, x, y, h, u): kop(g, x, y, h, u, 'krul', baard=0, vrouw=0); bol(g, x, y+h*.3, h*.24, h*.13, h*.16, hoog=h*.34, uit=u+h*.1)


def schild_7(g, c, U, y=861.4):
    """Een schildje van bandwerk in het fries, met een ruit in het midden."""
    R = [(0, 22.4), (2.4, 18.6), (4.6, 21), (7.4, 20), (6.6, 16.6), (5, 16), (7.4, 12.6), (8.6, 8), (11.2, 6), (10, 4), (11.6, 2.6), (10.4, .4), (7, .2), (6.4, 2), (4, 1.4), (2.6, .2)]; p = Polygon([(c+x, y+t) for x, t in R]+[(c-x, y+t) for x, t in R[::-1]]).buffer(0).buffer(.3); q = ruit4(c, y+10.6, 4.4, 3.4); glad(g, lambda: [plaatje(g, d, 1.8, U+.7, N) for d in stukken_(p.difference(q))]); rand_(g, p, [(0, 0), (0, .5), (.7, .5), (.7, 0)], U+1.6, 1); [krul(g, c+s*7.6, y+3.2, 2, s, 90, 1.1, .34, None, U+1.6) for s in (1, -1)]


@recht(0, HOUT)
def fig_7(g):
    X0, X1 = 375.4, 713; E = 20; A = 14; O = 8; kn = box(X0, 0, X1, 9e3); C = [483.7, 696.2]; z = lambda v, *k: [g.vlak(d, *k) for d in delen(g.vorm(v).intersection(kn))]
    # de bovenste kroonlijst en het fries met schilden
    W = [(X0, O), (X1, O), (X1, -A)]; lijst_51(g, W, [(9, 838.8), (9, 842.4), (8, 842.8), [(8, 843.4), (6.8, 846.4), (5, 847.4)], (4, 847.8), (4, 853.8), (3, 854.2), (3, 860.4), [(2.4, 860.8), (.6, 861.6)]], 3); H = [482.6, 695.4]; S = [391, 419.6, 447.8, 518, 546, 575, 604, 632, 660]; Q = [377, 405.4, 433.6, 461, 504.6, 531.6, 560.4, 589.6, 618, 646.4, 674]
    for c, n in [(s, 5) for s in S]+[(h, 11) for h in H]: w = 2.75*n/2; g.tanden(c-w+.4, c+w-.4, 856, 860.2, n, O+3, 1.4, .56) if c < 690 else g.tanden(682, 712, 856, 860.2, n, O+3, 1.4, .56)
    g.vlak((X0, 860, X1, 888), O, A)
    for s in S:
        g.vlak((s-4.4, 861, s+4.4, 865.4), O+4, 2); g.vlak([(s-4, 865), (s+4, 865), (s+5.4, 884), (s-5.4, 884)], O+1.6, 2); leeuwtje_7(g, s, 872.4, 9, O+1.6); [steel(g, [(s+m*4, 874), (s+m*5, 883.4)], .8, .8, O+1.6, 1.3) for m in (1, -1)]
    for q in Q: q > X0+11 and schild_7(g, q, O)
    for h in H: g.vlak((h-12, 860.6, h+12, 886.4), O+2.4, 2); kop(g, h, 873.4, 21, O+2.4, 'golf', baard=0 if h > 600 else .3, vrouw=int(h > 600)); [krul(g, h+s*9.6, y, 2.6, s*m, 90, 1.3, .3, None, O+2.4) for s in (1, -1) for y, m in ((865, 1), (881.6, -1))]
    w = [(X0, O), (470, O), (470, O+3), (496, O+3), (496, O), (583, O), (583, O+2), (596, O+2), (596, O), (682, O), (682, O+3), (X1-4, O+3), (X1-4, O), (X1, O), (X1, -A)]; lijst_51(g, w, [(5, 885.8), (5, 888.4), [(4.6, 888.8), (3.4, 891), (1.8, 892.6)], (1.4, 893), (1.4, 895.8), (.6, 896.2), (.6, 899.2)])
    # de galerij: twee bogen per opening, de middelste zuil is een hangende knop
    for a, b in ((384.2, 465), (501.4, 582), (598, 679)):
        c = (a+b)/2; r1, r0 = 20.2, 13.4; M = (a+20.4, b-20.4); gat = unary_union([Point(m, 919).buffer(r0, quad_segs=20) for m in M]+[box(a, 919, b, 971)]); v = box(a, 898, b, 920); [g.vlak(d, O-3, A-4) for d in delen(v.difference(gat))]
        for m in M:
            half = box(0, 0, 9e3, 919.4)
            for p, q, u in ((18.4, r1, -1), (15.4, 18.6, -2), (r0, 15.6, -.6)): glad(g, lambda: [plaatje(g, d, 3, O+u-1.4, N) for d in delen(Point(m, 919).buffer(q, quad_segs=24).difference(Point(m, 919).buffer(p, quad_segs=24)).intersection(half).intersection(box(a, 0, b, 9e3)))])
            for i in range(5): t = math.radians(20+35*i); bol(g, m+17*math.cos(t), 919-17*math.sin(t), 1.3, 1.3, hoog=1.4, uit=O-2)
        for x, s in ((a, 1), (c, 0), (b, -1)):
            h = (x-(0 if s > 0 else 8), x+(0 if s < 0 else 8)) if s else (x-10, x+10); Y = [(1.6, 919.4), (1.6, 921.4), [(1.2, 921.8), (0, 922.6), (-1.2, 924)], (-1.6, 924.4)]; omtrek(g, h[0], h[1], -O-3, A-4, [*Y, (-1.6, 929)], int(s <= 0), int(s >= 0))
            for m in ((1, -1) if not s else (s,)): krul(g, x+m*(4.4 if s else 5), 925.6, 3, -m, 90, 1.4, .3, None, O+1.6); krul(g, x+m*(8 if s else 9.6)-m*2.6, 928, 2.6, m, 90, 1.2, .3, None, O+1)
            if not s: gedraaid(g, x, O-3, [[(5, 928.6), (4.6, 930), (2.4, 931.6)], (1.8, 932), [(2.6, 932.6), (2.9, 934), (2.2, 936), (.8, 937.2), (.1, 937.4)]])
            else: bol(g, x+s*2.4, 933, 2.2, 4, hoog=4, uit=O-2)
            roosje(g, x+s*3.8, 901.8, 2.6, 5, O-2.4)
    for a, b, y in ((X0, 384.2, 971), (465, 501.4, 971), (582, 598, 971), (679, X1, 992)): g.vlak((a, 898, b, y), O-1, A)
    # het balusterhek onder de galerij
    lijst_51(g, [(X0, O), (465, O)], P7 := [(3.6, 969.4), (3.6, 971.6), (2, 972), (2, 980.4), (3.6, 980.8), [(3.2, 981.6), (1.8, 983.4)], (1.4, 983.8), (1.4, 988.4), (.8, 988.8), (.8, 990.4), (1.8, 990.8), (1.8, 992.6)]); lijst_51(g, [(501.4, O), (679, O)], P7)
    for a, b in ((X0, 464), (503, 678)):
        n = round((b-a)/8.35); s = (b-a)/n
        for i in range(n):
            x = a+s*(i+.5)
            if min(abs(x-v) for v in (395.8, 570, 612)) > 7: steel(g, [(x+3*math.cos(t), 976.2-3.4*math.sin(t)) for t in (math.pi*(j/12*1.6-.3) for j in range(13))], .7, .7, O+2, 1.3); bloemblad(g, x, 979.4, 5.4, 3.6, 0, 1.6, O+2, .8)
    g.vlak((X0, 990, 466, 1047), O-3, A-4); g.vlak((501, 990, X1, 1047), O-3, A-4); g.vlak((465, 970, 501.6, 1047), O-1, A)
    for c in (395.8, 570, 612):
        leeuwtje_7(g, c, 973.6, 10, O+2.6); g.vlak((c-5, 981, c+5, 992.6), O+2.6, -4); lijst_51(g, [(c-6, 0), (c-6, O), (c+6, O), (c+6, 0)], [(1.4, 992), (1.4, 993.4), [(1.2, 993.8), (1.4, 994.8), (.6, 996)], (.2, 996.4), (.2, 998)], 2); groef_51(g, c-6, c+6, 997.4, 1040, O, 4, 1, 999.6, 1037.6, 1, .6, diep=-O+4); lijst_51(g, [(c-6, 0), (c-6, O), (c+6, O), (c+6, 0)], [(.2, 1039.6), [(1, 1040), (1.4, 1041), (1, 1042)], (.4, 1042.4), (1.8, 1043.4), (1.8, 1046.6)], 2)
    rolwerk_7(g, O-3)
    # de nis met een beeldje
    c = 590.8; q = Point(c, 1008).buffer(13.4, quad_segs=16).union(box(c-13.4, 1008, c+13.4, 1046)); g.vlak(box(577.4, 993, 604.6, 1046).difference(Point(c, 1008).buffer(11.6, quad_segs=16).union(box(c-11.6, 1008, c+11.6, 1046))), O-1.4, 2); waaierblad(g, c, 1008, 10.6, 7, O-3, 0, 2); [g.vlak((c+s*12.6-2, 1006.6, c+s*12.6+2, 1010.4), O+.4, 2) for s in (1, -1)]
    gewaadbeeld(g, c, 1000.6, 1044, O-3); g.vlak((c-8, 1043, c+8, 1046.6), O+3, -2); naakt_7(g, 590, 899.6, 968.8, O-1)
    steel(g, vloei([(377, 903), (376.4, 915), (381.4, 922), (380.4, 940), (378, 955), (382, 968)], 6), 1.6, 1.2, O-1, 1.2); steel(g, vloei([(377, 996), (381, 1003), (380.6, 1020), (378.4, 1034), (380.6, 1044)], 6), 1.8, 1.4, O-3, 1.2)
    fig_7_hermen(g, O); fig_7_onder(g, X0, X1, E, A, C, O, z)


def naakt_7(g, c, top, voet, u):
    """Een smal staand figuur met de armen op den rug."""
    s = (voet-top)/69; P = lambda *q: [(c+x*s, top+y*s) for x, y in q]; k = Klei((c-10*s, top, c+10*s, voet), .42)
    k.vorm(Polygon(vloei(P((-3, 10.6), (-6.4, 13), (-6, 21), (-4.4, 27), (-5.8, 35), (-4, 42), (4, 42), (5.8, 35), (4.4, 27), (6, 21), (6.4, 13), (3, 10.6), (-3, 10.6)), 5)).buffer(0), 6.4, 5*s); k.streng(P((0, 12), (0, 8)), 3.6*s, 6)
    for m in (1, -1): k.streng(vloei(P((m*3, 38), (m*2.6, 50), (m*1.4, 58), (m*4, 67.6)), 5), 5*s, 6.6, 0, 2.6*s); k.streng(vloei(P((m*6, 13), (m*8, 22), (m*6.4, 30)), 5), 3*s, 4.4, 0, 2.2*s); k.bult(*P((m*2.6, 18))[0], 2.4*s, 2.4*s, 1.8)
    k.bult(*P((0, 28))[0], .8*s, .8*s, -1); k.klaar(g, u, N, .4, None, 1, 5, 1); kop(g, c, top+5.4*s, 9.4*s, u+3, 'golf')


def rolwerk_7(g, U):
    """De drie vullingen van de galerij, elk met zijn eigen rolwerk om een masker, een medaillon en een tafereel."""
    pl = lambda p, h=1.4: glad(g, lambda: [plaatje(g, e, h+.4, U+h/2-.2, N) for d in delen(p) for e in (stukken_(d) if d.interiors else [d])])
    for c, soort in ((434, 0), (532.4, 1), (648.6, 2)):
        m = 1018.6; f = lambda s, *q: [(c+s*x, y) for x, y in q]; K = lambda s, x, y, r, k, a, t=1.2: krul(g, c+s*x, y, r, s*k, a if s > 0 else 180-a, t, .34, None, U+1.2)
        if soort == 0:
            for s in (1, -1):
                pl(Polygon(vloei(f(s, (0, 1004.6), (10, 1006), (20, 1003), (24, 997), (29, 998), (29, 1003), (24, 1004), (25, 1011), (28, 1015), (29, 1020), (25, 1024), (25, 1030), (22, 1030), (22, 1008), (12, 1010), (0, 1008.6)), 4)).buffer(0)); pl(box(*sorted((c+s*16.4, c+s*20.4))[:1], 1010.6, sorted((c+s*16.4, c+s*20.4))[1], 1028)); kop(g, c+s*17.6, 1036, 9, U+.6, 'leeg', baard=.4, vrouw=0); [bloemblad(g, c+s*(17.6+q*4.6), 1036, 7, 3.6, q*36, 1.6, U, .6) for q in (1, -1)]; bloemblad(g, c+s*10, 1000, 9, 4.4, s*68, 1.8, U, .7); K(s, 5, 997.4, 2.6, -1, 90); roosje(g, c+s*25, 996.6, 2.6, 5, U); K(s, 8, 1041, 2.6, 1, 270)
            o = lambda a, b: translate(schaal(Point(0, 0).buffer(1, quad_segs=16), a, b, origin=(0, 0)), c, m-1); pl(o(13.4, 11).difference(o(10, 8)), 1.8); kop(g, c, m-1.4, 13, U+.8, 'blad', baard=.3, vrouw=0); [K(s, 11.6, y, 2.8, q, 90) for s in (1, -1) for y, q in ((m-9, 1), (m+8, -1))]; kop(g, c, 1035, 7.4, U+.6, 'leeg'); bloemblad(g, c, 1039, 6, 5, 180, 1.8, U, .7); bloemblad(g, c, 998, 5, 5, 0, 1.8, U, .7)
        if soort == 1:
            o = lambda a, b: translate(schaal(Point(0, 0).buffer(1, quad_segs=18), a, b, origin=(0, 0)), c, m); pl(o(14.4, 11).difference(o(11.4, 8.4)), 1.8); [bol(g, c+12.9*math.cos(t), m-9.7*math.sin(t), 1, 1, hoog=1.2, uit=U+1.8) for t in (math.pi*i/9 for i in range(18))]
            k = Klei((c-11, m-8, c+11, m+8), .4); k.streng(vloei([(c-7, m+2), (c-1, m-1), (c+5, m)], 5), 4.6, 3, .3).bol(c-7.4, m-2.6, 2, 2.4, 3); [k.streng(vloei([(c+x, m+1), (c+x+1, m+4), (c+x-.6, m+6.4)], 4), 1.6, 2, .3, 1) for x in (-6, -3, 3, 5.6)]; k.streng(vloei([(c+5, m-1), (c+8.4, m-4), (c+5.4, m-6)], 5), 1.4, 2, .3, .8); k.klaar(g, U, N, .36, None, 1, 6, 1)
            for s in (1, -1):
                pl(Polygon(vloei(f(s, (2, 1003), (9, 1000), (17, 1001), (24, 996.6), (28.6, 999), (27, 1005), (22, 1007), (24.6, 1012), (28, 1014), (28, 1022), (23.4, 1024), (21.6, 1016), (19, 1007), (10, 1004.6), (2, 1006)), 4)).buffer(0)); kop(g, c+s*18.8, 1016, 7.4, U+.4, 'leeg', baard=.3, vrouw=0); [K(s, x, y, r, q, a) for x, y, r, q, a in ((26, 996.4, 2.4, 1, 90), (6, 996.6, 2.6, -1, 90), (24, 1030, 3.2, -1, 90), (16, 1039, 3, 1, 270), (25.6, 1040, 2.6, 1, 90))]; [bloemblad(g, c+s*x, y, l, 4.4, s*a, 1.8, U, .7) for x, y, l, a in ((14, 998, 8, 80), (20, 1033, 9, 150), (12, 1032, 9, 60), (6, 1034, 9, 140), (28, 1034, 8, 170))]
            bloemblad(g, c, 1003, 8, 6, 0, 2, U, .6); g.vlak((c-4, 1033, c+4, 1038), U+1.6, 2); bloemblad(g, c, 1037, 7, 6, 180, 2, U, .6)
        if soort == 2:
            rand_(g, (c-15, 1007.6, c+15, 1030), [(0, -.2), (0, 2), (1.2, 2.4), (2.4, 2), (2.8, 1), (4, 1), (4, -.2)], U, 1); k = Klei((c-10, 1011, c+10, 1027), .4)
            for x in (-6, 0, 6): k.streng([(c+x, 1015), (c+x+.6, 1021)], 3, 2.4, .3, 2.4).bol(c+x, 1013.4, 1.4, 1.7, 2.6); [k.streng([(c+x+.6, 1021), (c+x+q, 1026)], 1.4, 2, .3) for q in (-1.4, 2)]; k.streng(vloei([(c+x, 1016), (c+x+3, 1017), (c+x+3.4, 1014)], 4), 1.1, 1.8, .3)
            k.klaar(g, U, N, .36, None, 1, 6, 1)
            for s in (1, -1):
                pl(Polygon(f(s, (19.6, 1009), (24.6, 1010), (22.4, 1021), (17.4, 1020))).buffer(.6)); pl(Polygon(vloei(f(s, (2, 1001), (10, 998), (18, 999), (26, 994.6), (28.6, 997), (25, 1003), (18, 1004), (8, 1002), (2, 1005)), 4)).buffer(0)); [K(s, x, y, r, q, a) for x, y, r, q, a in ((5, 996.4, 2.8, -1, 90), (27, 1015, 2.4, 1, 180), (24.6, 1026, 2.8, 1, 90), (10, 1036, 3.4, -1, 90), (24, 1040, 3, 1, 270))]; [bloemblad(g, c+s*x, y, l, 4.6, s*a, 1.8, U, .7) for x, y, l, a in ((14, 997, 8, 80), (17, 1031, 10, 130), (16, 1040, 9, 70), (4, 1033, 9, 150), (27.4, 1036, 8, 200))]
            bloemblad(g, c, 1007, 8, 5, 0, 2, U, .6); bloemblad(g, c, 1032, 11, 6, 180, 2, U, .6)


def fig_7_hermen(g, O):
    """De twee groote hermen van de galerij: een man met een baard en een vrouw met een slang om den schacht."""
    for c, man in ((482.9, 1), (695.8, 0)):
        u = O; ionisch_vlak(g, c-9.6, c+9.6, u+4, 2, 899, 905.4, 5.6, 905, 908.4, .4, 2, 4); X = lambda *q: [(c+x, y) for x, y in q]
        k = Klei((c-20, 905, c+20, 1036), .55); k.vorm(Polygon(vloei(X((-5, 925), (-12, 929), (-16.4, 936), (-15, 949), (-11, 958), (-10.4, 966), (10.4, 966), (11, 958), (15, 949), (16.4, 936), (12, 929), (5, 925), (-5, 925)), 5)).buffer(0), 10, 8); k.streng(X((0, 928), (0, 920)), 7, 10)
        for s in (1, -1): k.bult(c+s*5.4, 938, 5 if man else 5.4, 4 if man else 5, 1.6 if man else 4); k.streng(vloei(X((s*13.6, 931), (s*16.6, 941), (s*14.4, 951)), 5), 7, 10, 0, 6)
        k.streng(vloei(X((-14.6, 952), (-6, 950), (4, 944), (10, 943)), 5), 5.6, 13, 0, 4.4).streng(vloei(X((14.6, 952), (6, 952), (-2, 947), (-9, 944)), 5), 5.6, 15, 0, 4.4); k.klaar(g, u, N, .45, None, 1, 5, 1); kop(g, c, 914.6, 15, u+5, 'golf', baard=.5 if man else 0, vrouw=1-man); [steel(g, vloei(X((s*6, 911), (s*9.4, 916), (s*8, 921), (s*9.6, 925)), 5), 1.8, 1.2, u+3, 1.3) for s in (1, -1)]
        if man:
            g.vlak(X((-10.4, 957), (10.4, 957), (10, 966), (-10, 966)), u+6, 2); roosje(g, c, 957.4, 5, 4, u+9); [bol(g, c+s*7, 961.6, 2.4, 2, hoog=2, uit=u+6) for s in (1, -1)]
            ionisch_vlak(g, c-10.4, c+10.4, u+5, 2, 964.6, 971.4, 6, 972, 976, .4, 2, 4); bol(g, c, 970.4, 5, 3, hoog=3, uit=u+6)
            g.vlak(X((-11.6, 976), (11.6, 976), (10.4, 992), (-10.4, 992)), u+4, 2); [plaatje(g, box(c+x-.9, 978, c+x+.9, 990.4), 1.4, u+4.4, N) for x in (-9, -6.4, 6.4, 9)]; leeuwtje_7(g, c, 982.6, 11, u+4)
            g.vlak(X((-10, 991), (10, 991), (6, 1034), (-6, 1034)), u+3, 2)
            for s in (1, -1): steel(g, vloei(X((s*8.4, 993), (s*7, 1002), (s*2, 1006.6), (s*.8, 999)), 6), 1.2, .8, u+3, 1.3); rand_(g, Polygon(sorted_7(X((s*1, 1011), (s*7, 1011), (s*5.6, 1024), (s*1, 1024)))), [(0, -.2), (0, .8), (.7, .8), (.7, -.2)], u+3, 1); steel(g, X((s*9, 994), (s*5.4, 1033)), .5, .5, u+3, 1.2)
            bol(g, c, 1009, 4, 1.4, hoog=1.8, uit=u+3); rand_(g, (c-4.6, 1026, c+4.6, 1033.4), [(0, -.2), (0, .8), (.7, .8), (.7, -.2)], u+3, 1); krulpaar_7(g, c, 1029.6, u+3)
        else:
            g.vlak(X((-9.6, 957), (9.6, 957), (6, 1034), (-6, 1034)), u+3, 2); [steel(g, X((s*8.6, 960), (s*5.2, 1033)), .5, .5, u+3, 1.2) for s in (1, -1)]
            for i in range(7): x = -9+3*i; bloemblad(g, c+x, 955-abs(x)*.3, 13-abs(x)*.5, 4.4, 180-x*1.4, 2.4, u+5.4, .6)
            steel(g, vloei(X((-7, 973), (-4, 965), (3, 966), (5, 974), (-1, 982), (-4, 990), (2, 996), (5.4, 1002), (0, 1008), (-3, 1014), (2, 1020)), 7), 1.9, .9, u+3, 1.3); bloemblad(g, c, 1032, 11, 5, 0, 1.8, u+3, .7); [bol(g, c+x, y, 1.1, 1.1, hoog=1.6, uit=u+3) for x, y in ((0, 996.6), (1, 1016))]
        lijst_51(g, [(c-6, 0), (c-6, u+3), (c+6, u+3), (c+6, 0)], [(2.2, 1033.6), (2.2, 1036.4), (0, 1036.8), (0, 1038)], 2); lijst_51(g, [(c-6, 0), (c-6, u+3), (c+6, u+3), (c+6, 0)], [(-.6, 1037.6), (-.6, 1039.6), [(0, 1041), (4, 1041.6), (8, 1043)], (9.4, 1043.6), (9.4, 1046.8)], 2); acanthus_7(g, c, u+3)


def sorted_7(q): return q if Polygon(q).exterior.is_ccw else q[::-1]
def krulpaar_7(g, c, y, u): [krul(g, c+s*2, y, 1.6, s, 90, 1.1, .34, None, u) for s in (1, -1)]
def acanthus_7(g, c, u): [bloemblad(g, c+s*1.6, 1045, 7, 3.6, s*10, 2, u, .7) for s in (1, -1)]


def fig_7_onder(g, X0, X1, E, A, C, O, z):
    """Het hoofdgestel, de boog, de zuilen en de paneelen van het onderste deel."""
    R = [(389.4, 402.4), (563.6, 576.6), (605.8, 618.4)]; K = [(466.4, 499.4), (680.4, 711)]; F = O+1
    w = lambda a, u, r=F: [(X0, r), *[q for p0, p1 in sorted(R+K) for q in ((p0-a, r), (p0-a, r+u), (p1+a, r+u), (p1+a, r))], (X1, r), (X1, -A)]
    lijst_51(g, w(1, 2), [(3.4, 1045.6), (3.4, 1048.6), (2.4, 1049), (1.4, 1051.4), (1, 1051.8), (1, 1054), (0, 1054.4), (0, 1056)]); g.vlak((X0, 1054, X1, 1070), F, A)
    for i, (a, b) in enumerate(((X0, 387), (391.2, 401), (404.8, 463.4), (470.6, 494.6), (502.4, 560.8), (564.6, 575.6), (579.8, 603), (606.8, 617.4), (621.2, 677.2), (684.2, 708))):
        u = F+2 if i in (1, 3, 5, 7, 9) else F; u > F and g.vlak((a-2.4, 1055, b+2.4, 1069), u, -4); rand_(g, (a, 1057.6, b, 1067.4), [(0, -.2), (0, .8), (.9, .8), (.9, -.2)], u, 1)
        if i in (1, 5, 7): leeuwtje_7(g, (a+b)/2, 1062, 6.4, u)
        else: vlakwerk_51(g, f'7 plint {i}', (a+1.4, 1058.8, b-1.4, 1066.4), u, 1.)
    lijst_51(g, w(1, 2), [(.6, 1068), (.6, 1070.4), [(1, 1070.8), (2, 1072.4), (1.8, 1073.6)], (3, 1074), (3, 1076), (4.4, 1076.4), (4.4, 1079.6)])
    # het hoofdgestel met trigliefen
    G = [(X0, E), (461.6, E), (461.6, E+6), (504.4, E+6), (504.4, E), (674.4, E), (674.4, E+6), (X1, E+6), (X1, -A)]; lijst_51(g, G, [(17, 1079), (17, 1081.6), (16, 1082), [(15.6, 1083), (13, 1086), (10, 1087.6)], (8, 1088), (8, 1090.4), (2.6, 1090.8), (2.6, 1095.6), (1, 1096)], 3);
    e = [(X0, E), (X1, E), (X1, -A)]; g.vlak((X0, 1095, X1, 1149), E, A); T = [397.6, 440, 482.8, 525.6, 568.4, 611.4, 653.6, 696]; lijst_51(g, e, [(1.4, 1096), (1.4, 1099.4), (.8, 1099.8), (.8, 1104), (0, 1104.4), (0, 1105)], 2, vol=0)
    for t in T:
        g.vlak((t-10, 1096.4, t+10, 1099.6), E+3.4, 4-E); g.vlak((t-9.4, 1099.4, t+9.4, 1105), E+2.4, 4-E)
        if t in (482.8, 696): g.vlak((t-9.4, 1104, t+9.4, 1127), E+1.6, 4-E); masker_(g, t, 1110, 9, E+1.6, 1.2, 0, 'blad'); [bloemblad(g, t+s*3, 1126, 11, 5, s*24, 1.8, E+1.6, .8) for s in (1, -1)]
        else: triglief(g, t-9.4, t+9.4, 1104.6, 1127, E, 2)
        g.vlak((t-9.6, 1129, t+9.6, 1132.4), E+1.6, 4-E); druppels(g, t-8.4, t+8.4, 1131.6, 1133.6, 6, E+.8, 1.1)
    lijst_51(g, e, [(1.2, 1126.4), (2, 1126.8), (2, 1129)], 2, vol=0)
    for x in (375.4, 418.8, 461.2, 504, 546.6, 590, 632.4, 675):
        if x > X0+1: schijf(g, x, 1116.8, [(8.5, 0), (8.4, 1.4), (7.4, 2), (6.2, 1.4), (5.8, .4), (5.4, .4), (5, 1.2), (4.4, 1.2), (4.2, .3), (0, .3)], E); [bloemblad(g, x, 1116.8, 3.8, 1.9, 45*i, 1.2, E+.2, .3) for i in range(8)]; bol(g, x, 1116.8, 1, 1, hoog=1.8, uit=E)
        else: z(Polygon(Point(x, 1116.8).buffer(8.5, quad_segs=12).exterior).difference(Point(x, 1116.8).buffer(6)), E+1.6, 2); z(Point(x, 1116.8).buffer(4.8, quad_segs=10), E+.8, 2)
    lijst_51(g, e, [(2.6, 1136.6), (2.6, 1139.4), [(2.2, 1140), (1.6, 1140.6)], (.8, 1141), (.8, 1147), (0, 1147.6), (0, 1148.6)], 2, vol=0); [bol(g, X0+2.4+4.2*i, y, .9, .9, hoog=1.2, uit=E+.8) for i in range(80) for y in (1142.4, 1145.4)]
    # de band met ringen boven de zuilen
    r0 = 466; B = E-1.6; g.vlak((r0, 1148, X1, 1167), B, A); X = [473.6, 500, 526.6, 552.8, 626, 652.4, 679, 705.4];
    for x in X:
        kring(g, x, 1154.4, 5, [(0, -.2), (0, 1.2), (1.8, 1.2), (1.8, -.2)], B); bloemknop(g, x, 1154.4, 4, 5, B)
        for s in (1, -1):
            if (x in (552.8, 705.4) and s > 0) or (x in (473.6, 626) and s < 0): continue
            steel(g, [(x+s*7, 1154.4), (x+s*13.2, 1154.4)], .8, .8, B, 1.2); steel(g, vloei([(x+s*4.4, 1161), (x+s*8.6, 1158.6), (x+s*13.2, 1153)], 5), .9, .9, B, 1.2); steel(g, vloei([(x+s*5.6, 1149), (x+s*9, 1151.4), (x+s*13.2, 1156)], 5), .9, .9, B, 1.2)
    x = 590.4; ring_o = Point(0, 0).buffer(1, quad_segs=16); o = translate(schaal(ring_o, 9.2, 5.2, origin=(0, 0)), x, 1155.4); rand_(g, o, [(0, -.2), (0, 1.6), (1.6, 1.6), (1.8, -.2)], B, 1); bol(g, x, 1155.4, 6.4, 2.8, hoog=1.6, uit=B); [krul(g, x+s*q, y, r, s*m, 90, 1.4, .3, [(x+s*8, 1155.4+(y-1155.4)*.6)], B) for s in (1, -1) for q, y, r, m in ((15.6, 1151.6, 2.8, 1), (15.6, 1161, 2.6, -1))]
    n = [(X0+91, E-4), (X1, E-4), (X1, -A)]; lijst_51(g, [(470.6, F-2), (470.6, E-6), (X1, E-6), (X1, -A)], [(3, 1165.6), (3, 1167.4), [(2.6, 1167.8), (1.4, 1169)], (1, 1169.4), (1, 1173.8), (2, 1174.2), (2, 1175.6), [(1.6, 1176), (.4, 1178)], (0, 1179.4)], 3, vol=0); g.vlak((470.6, 1165, X1, 1180), E-6, A); g.vlak((465, 1165, 471, 1180), F-1, A)
    fig_7_boog(g, X0, X1, F, A, E, z); fig_7_vakken(g, X0, X1, E, A, C, F, z)


def fig_7_boog(g, X0, X1, F, A, E, z):
    """De halve doorgang met den engel in de zwik."""
    c, y = X0, 1267; b = lambda r: Point(c, y).buffer(r, quad_segs=32); half = box(X0, 0, 9e3, y); U = F-1; z(box(X0, 1148, 466.4, y).difference(b(88)), U, A)
    for r0, r1, u in ((87, 90, 3), (84.6, 87.2, 1.8), (79, 84.8, .6), (76.4, 79.2, 1.8), (74.4, 76.6, .8)): glad(g, lambda: [plaatje(g, d, U+u+A, (U+u-A)/2, N) for d in delen(b(r1).difference(b(r0)).intersection(half))])
    for i in range(8):
        t = math.radians(3+11.9*i); p = lambda r, a=0: (c+r*math.cos(t+a), y-r*math.sin(t+a)); schijf(g, *p(81.8), [(1.9, 0), (1.8, .8), (1.2, 1), (1, .4), (0, .8)], U+.6)
        if i < 7: [steel(g, [p(80, math.radians(5.95+d)), p(83.8, math.radians(5.95+d))], .4, .4, U+.6, 1.4) for d in (-1.1, 0, 1.1)]
    # de sluitsteen, half
    g.vlak((X0, 1148, 386, 1177.4), U+6, A); knip_rand(g, box(X0-9, 1149.4, 384.6, 1176), [(0, -.2), (0, .8), (1, .8), (1, -.2)], U+6, box(X0, 0, 9e3, 9e3)); [bloemblad(g, 379.4, q, 9, 5, a, 2, U+6, .7) for q, a in ((1159, 0), (1160, 180), (1174, 14))]; bol(g, 379, 1160, 2.4, 2.4, hoog=2.6, uit=U+6)
    # de engel
    k = Klei((384, 1146, 466, 1240), .55)
    for i in range(6): t = i/5; k.blad(vloei([(421-3*t, 1165-1.6*i), (404-3*t, 1166-3.1*i), (388+i*.6, 1166-3.4*i)], 5), 4.6, 3.6+.3*i, .6, .8, .5)
    for i in range(4): k.blad(vloei([(434+2*i, 1161-2.6*i), (444+i, 1158-2.8*i), (455-1.6*i, 1156.6-2.6*i)], 5), 4.4, 3+.3*i, .6, .8, .5)
    k.streng(vloei([(441, 1167), (425, 1168.6), (404, 1168), (388, 1166.6)], 5), 3.4, 4, .6, 2); k.streng(vloei([(434, 1165), (446, 1161), (458, 1154.6)], 5), 4.6, 6, 0, 3); k.bol(459, 1154, 2, 2, 5)
    k.vorm(Polygon(vloei([(424, 1163), (420, 1168), (423, 1178), (430, 1186), (440, 1190), (449, 1184), (446, 1174), (438, 1166), (430, 1162), (424, 1163)], 5)).buffer(0), 8, 6)
    k.vorm(Polygon(vloei([(432, 1180), (440, 1176), (452, 1180), (460, 1190), (461, 1206), (456, 1210), (450, 1204), (446, 1206), (442, 1196), (434, 1190), (432, 1180)], 5)).buffer(0), 8, 6); [k.groef(vloei(q, 5), 1.8, 1.8) for q in ([(446, 1186), (452, 1194), (451, 1204)], [(451, 1182), (457, 1192), (457, 1206)], [(441, 1184), (446, 1192), (446.6, 1202)], [(424, 1170), (431, 1176), (440, 1176)])]
    k.streng(vloei([(456, 1206), (459, 1212), (462, 1218)], 5), 4, 5, 0, 2.4); k.streng(vloei([(449, 1204), (452, 1212), (458, 1222), (460, 1232)], 5), 4, 5, 0, 2.4); kop(g, 426.6, 1155.6, 10, U+3, 'golf'); k.klaar(g, U, N, .45, None, 1, 5, 1); rand_(g, translate(schaal(Point(0, 0).buffer(1, quad_segs=14), 3.8, 7.6, origin=(0, 0)), 460, 1157.4), [(0, -.2), (0, 1.8), (1.4, 1.8), (1.4, -.2)], U, 1)


def fig_7_vakken(g, X0, X1, E, A, C, F, z):
    """Zuilen op voetstukken, twee vakken met doolhoflijsten en hermen er tusschen."""
    U = 0; c0, c1 = C; Au = 13.4; V = [(500.6, 579.4), (601, 680)]
    for x0, x1 in ((466, 500.6), (579.4, 601), (680, X1)): g.vlak((x0, 1178, x1, 1470), U+(1.6 if x0 == 579.4 else 0), A)
    g.vlak((450, 1267, 466, 1470), U, A); T = [(0, -.2), (0, 2.4), (1.4, 2.4), (1.8, 1), (3, 1), (3.4, 2), (4.6, 2), (5, .4), (6, -.6)]; I = [(0, -.2), (0, 1.8), (1.2, 1.8), (1.6, .8), (2.6, .8), (2.6, -.2)]
    for i, (a, b) in enumerate(V):
        rand_(g, (a, 1177, b, 1267.4), T, U, 1, N, 10); g.vlak((a+5.6, 1182.6, b-5.6, 1261.8), U-.6, A); c = (a+b)/2
        if not i: rand_(g, (c-30.6, 1183.6, c+30.6, 1259), I, U-.6, 1); rand_(g, (c-24, 1191, c+24, 1252.4), [(0, -.2), (0, 2.2), (1, 2.6), (2.4, 2), (3.4, .4), (3.4, -.2)], U-.6, 1); doolhof_7(g, (c-19, 1197, c+19, 1246), U-.6)
        else:
            for m in (1, -1): [bol(g, c+m*(35.4 if q else 0)+(0 if q else -32+4*j), (1184+4.1*j) if q else (1183.4 if m > 0 else 1260.4), 1, 1.3, hoog=1.2, uit=U-.4, punt=.6) for q in (0, 1) for j in range(17 if not q else 18)]
            rand_(g, (c-31, 1185, c+31, 1258.4), [(0, -.2), (0, 1.4), (.8, 1.4), (.8, -.2)], U-.6, 1)
            for j in range(11): [g.vlak((c-29.2+5.4*j-.0, y-2.2, c-29.2+5.4*j+4.4, y+2.2), U+1.2, 2) for y in (1189.4, 1254.6)]
            for j in range(11): [g.vlak((x-2.2, 1192.8+5.45*j, x+2.2, 1192.8+5.45*j+4.4), U+1.2, 2) for x in (c-27, c+27)]
            rand_(g, (c-23.4, 1193, c+23.4, 1251), [(0, -.2), (0, 2), (1, 2.4), (2.2, 1.8), (2.8, .4), (2.8, -.2)], U-.6, 1); doolhof_7(g, (c-19, 1197.6, c+19, 1246), U-.6)
        rand_(g, (a, 1280.6, b, 1391), T, U, 1, N, 10); g.vlak((a+5.6, 1286, b-5.6, 1385.6), U-.6, A); rand_(g, (c-32.4, 1287, c+32.4, 1384), I, U-.6, 1); rand_(g, (c-24.4, 1294.4, c+24.4, 1377.4), [(0, -.2), (0, 2.2), (1, 2.6), (2.4, 2), (3.4, .4), (3.4, -.2)], U-.6, 1); doolhof_7(g, (c-19, 1300.4, c+19, 1370.6), U-.6, (15.6, 8.6, 8.6, 31.4), (5.8, 22))
        rand_(g, (a, 1403, b, 1457), T, U, 1, N, 10); g.vlak((a+5.6, 1408.6, b-5.6, 1451.4), U-.6, A); rand_(g, (c-32, 1410, c+32, 1450), I, U-.6, 1); rand_(g, (c-28, 1414.6, c+28, 1446), [(0, -.2), (0, 1.6), (1.2, 2), (2.4, 1.4), (3.2, .2), (4.6, .6), (5.6, .6), (5.8, -.2)], U-.6, 1)
    # de tusschenlijsten
    W = [(450, -A), (450, 2), (466, 2), (466, 0), (579, 0), (579, 2), (601.4, 2), (601.4, 0), (X1, 0), (X1, -A)]
    lijst_51(g, W, [(0, 1264.6), [(1.4, 1265.4), (4, 1266.4)], (4.6, 1266.8), (4.6, 1269), [(4.2, 1269.4), (2.6, 1271.6)], (1.6, 1272), (1.6, 1273.4), (.6, 1273.8), (.6, 1278), [(1.6, 1278.4), (2.2, 1279.6), (1.6, 1280.8)], (.4, 1281.2), (.4, 1283)])
    Y = [(450, -A), (450, 2), (466.6, 2), (466.6, 27), (500, 27), (500, 0), (579, 0), (579, 4), (601.4, 4), (601.4, 0), (682, 0), (682, 27), (X1, 27), (X1, -A)]
    lijst_51(g, Y, [(.4, 1390.4), (.4, 1394.6), (1.6, 1395), [(3.6, 1395.6), (5, 1397.2), (5, 1398.8), (4, 1400.2)], (3, 1400.6), [(2.6, 1401.4), (1.4, 1403)], (.4, 1403.6), (.4, 1405)]); lijst_51(g, Y, [(.4, 1454.6), (1, 1456.4), [(2, 1457), (4, 1459.6), (5, 1460.6)], (6, 1461), (7, 1463.6), (8.4, 1464), [(9, 1465), (11, 1467.4)], (12, 1467.8), (12, 1474.6)])
    for a, b, u in ((466.6, 500, 27), (682, X1, 27), (579, 601.4, 4)): g.vlak((a, 1404, b, 1456), u, 2); rand_(g, (a+3, 1407, b-3, 1452.6), [(0, -.2), (0, .9), (1, .9), (1.4, 0)], u, 1)
    g.vlak((450, 1404, 466.6, 1456), 2, 2)
    # de zuilen
    for c in C:
        r = 12.7; gedraaid(g, c, Au, [(14.6, 1379.6), [(15.4, 1380), (16, 1381.4), (15.4, 1382.8)], (14.4, 1383.2), [(13.8, 1384.4), (14.4, 1385.8)], (15, 1386.2), [(16, 1386.6), (16.6, 1388.2), (16, 1389.8)], (15.6, 1390), (15.6, 1390.6)]); schacht_(g, c, 1380, 1194.6, r, 11.9, Au, 20, .1, .2, 1377.6, 1197.4)
        gedraaid(g, c, Au, [(12, 1187), (12, 1190.4), [(12.6, 1190.8), (13.6, 1191.6), (13.2, 1192.8)], (12, 1193.2), (12, 1195)]); gedraaid(g, c, Au, [(15.4, 1181.4), [(15, 1183), (13.6, 1185), (12.6, 1186)], (12.4, 1187.4)]); d = 16.4; doos(g, c-d, c+d, -Au-d, -Au+d, 1181.6, 'r1.6 h1.6+1 r2.4'); g.vlak((c-16, 1389.6, c+16, 1391), Au+16, A)
    fig_7_dragers(g)


def fig_7_dragers(g):
    """De twee hermen tusschen de vakken en de halve herm aan de dagkant van de doorgang."""
    c, u = 590, 1.6; X = lambda *q: [(c+x, y) for x, y in q]
    for y0, y1 in ((1176.4, 1186), (1282.4, 1293)):
        gedraaid(g, c, u+4, [(10, y0), (10, y0+1.8), [(9.6, y0+2.4), (6.4, y0+4.6), (4.6, y0+7), (4.4, y1)]]); [bol(g, c+x, y0+3, 1.5, 1.7, hoog=2, uit=u+13-abs(x)*.5) for x in (-8, -4.8, -1.6, 1.6, 4.8, 8)]
    k = Klei((c-14, 1183, c+14, 1262), .5); k.vorm(Polygon(vloei(X((-3, 1198), (-7.6, 1201), (-9.6, 1208), (-8, 1218), (-9, 1228), (-6, 1240), (-5, 1258), (5, 1258), (6, 1240), (9, 1228), (8, 1218), (9.6, 1208), (7.6, 1201), (3, 1198), (-3, 1198)), 5)).buffer(0), 7, 6); k.streng(X((0, 1200), (0, 1195)), 4.6, 7); [k.bult(c+s*3.6, 1207, 3.4, 3.4, 3) for s in (1, -1)]
    k.streng(vloei(X((-8, 1202), (-9, 1212), (-4, 1217), (4, 1219)), 5), 4, 9, 0, 3).streng(vloei(X((8, 1202), (9.4, 1211), (4, 1213), (-3, 1210)), 5), 4, 10, 0, 3); kop(g, c, 1191.4, 9.6, u+4, 'golf'); [k.groef(vloei(X((s*2, 1222), (s*3, 1240), (s*2, 1256)), 5), 1.4, 1.6) for s in (1, -1)]; [k.streng(vloei(X((s*8, 1222), (s*5, 1227), (0, 1229)), 5), 3, 8.4, 0, 2.4) for s in (1, -1)]; k.streng(vloei(X((0, 1229), (3, 1236), (-1, 1243), (2, 1250)), 5), 2.4, 8.6, 0, 1.4); k.klaar(g, u, N, .45, None, 1, 5, 1)
    gedraaid(g, c, u, [(4.6, 1257), (5, 1258), (5, 1260), [(6, 1262), (7, 1264)], (7.4, 1264.6), (7.4, 1267)])
    k = Klei((c-14, 1290, c+14, 1390), .5); k.vorm(Polygon(vloei(X((-3, 1303), (-8, 1307), (-10, 1314), (-8, 1323), (-7, 1330), (-10, 1337), (-8, 1346), (-5.4, 1349), (5.4, 1349), (8, 1346), (10, 1337), (7, 1330), (8, 1323), (10, 1314), (8, 1307), (3, 1303), (-3, 1303)), 5)).buffer(0), 8, 6); k.streng(X((0, 1306), (0, 1299)), 4.8, 8); [k.bult(c+s*3.8, 1313, 3.6, 3.6, 3) for s in (1, -1)]
    k.streng(vloei(X((-8.6, 1308), (-10, 1319), (-3, 1322), (5, 1318)), 5), 4.4, 10, 0, 3).streng(vloei(X((8.6, 1308), (10, 1320), (3, 1324), (-6, 1320)), 5), 4.4, 11, 0, 3); kop(g, c, 1297.4, 9.6, u+5, 'golf'); k.bult(c, 1326.6, 1, 1, -1.6); [k.streng([(c, 1336), (c+9*math.sin(math.radians(a)), 1336+11.4*math.cos(math.radians(a)))], 1.6, 10, 0, 2.6) for a in (-75, -50, -25, 0, 25, 50, 75)]; k.klaar(g, u, N, .45, None, 1, 5, 1)
    g.vlak(X((-6.6, 1346), (6.6, 1346), (4, 1385), (-4, 1385)), u+4, 2); [steel(g, X((s*5.6, 1349), (s*3.4, 1384)), .5, .5, u+4, 1.2) for s in (1, -1)]; [bol(g, c, 1353+6*i, 1.8-.14*i, 1.8-.14*i, hoog=1.4, uit=u+4) for i in range(6)]; lijst_51(g, [(c-4.4, 0), (c-4.4, u+4), (c+4.4, u+4), (c+4.4, 0)], [(.4, 1384.6), (.4, 1387), (1, 1387.4), (1, 1390)], 2)
    # half: de herm in de dag
    c, u = 459.4, 2; k = Klei((444, 1284, 466, 1386), .5).beperk(box(444, 1284, 465.8, 1386)); k.vorm(Polygon(vloei(X((-1, 1303), (-3, 1310), (-5, 1322), (-6, 1328), (-3, 1342), (-1, 1344), (6.6, 1344), (6.6, 1300), (2, 1300), (-1, 1303)), 5)).buffer(0), 8, 6); k.streng(vloei(X((3, 1302), (-7, 1303), (-12, 1296), (-8, 1288), (0, 1286)), 6), 4, 9, 0, 3); kop(g, c+.4, 1294.4, 9.6, u+4, 'krul')
    [k.groef(vloei(X(*q), 5), 1.6, 2) for q in (((-6, 1324), (0, 1330), (6, 1328)), ((-5, 1329), (0, 1336), (6, 1334)), ((-4, 1335), (1, 1341), (6, 1339)))]; k.klaar(g, u, N, .45, None, 1, 5, 1); g.vlak([(456, 1343), (465.8, 1343), (465.8, 1382), (459, 1382)], u+3, 2); [bol(g, 462.4, 1349+8*i, 1.8, 2.2, hoog=1.6, uit=u+3) for i in range(4)]
    lijst_51(g, [(457, 0), (457, u+3), (466, u+3)], [(0, 1381.6), (.8, 1382), (.8, 1386), (3, 1386.6), (3, 1390.4)], 2)


@recht(0, HOUT)
def fig_8(g):
    X0, X1 = 768, 1006; kn = (X0, 0, X1, 9e3); k_ = box(*kn); P = [767.2, 925.4]; z = lambda v, *k: [g.vlak(d, *k) for d in delen(g.vorm(v).intersection(k_))]
    weg = lambda a, u: [(X0, u), (P[0]+a, u), (P[0]+a, 0), (P[1]-a, 0), (P[1]-a, u), (P[1]+a, u), (P[1]+a, 0), (X1, 0)]
    lijst_51(g, [(X0, 0), (X1, 0)], [(20, 886.6), (20, 890), (18, 890.4), [(17.6, 891), (17, 893)], (16.4, 893.4), (16.4, 896), [(15.6, 896.6), (13, 899)], (12, 899.4), (12, 901.6), (10, 902), (10, 908.6), [(9, 909.2), (7, 911)], (5.6, 912), (5.6, 912.8)])
    lijst_51(g, weg(12, 3), [(5, 911.6), (5, 917), [(4.4, 917.4), (2.4, 919.6), (.6, 921.4)]]); F = [(0, -.2), (0, 1.6), (1.6, 1.6), (2, .6), (3.6, .2), (4, -.8), (6, -2), (7.4, -2.4), (7.8, -3.8)]
    werk_51(g, (X0, 919, X1, 976), [(921.6, 957.4, [(780.4, 841.4), (855.4, 912.4), (938.6, 999)])])
    for a, b in ((780.4, 841.4), (855.4, 912.4), (938.6, 999)): paneel_51(g, (a, 921.6, b, 957.4), 0, F)
    g.vlak((P[1]-11, 920, P[1]+11, 958), 3, 2, N, [(P[1]-8, 923.6, P[1]+8, 954.6)]); inzet(g, (P[1]-8, 923.6, P[1]+8, 954.6), 3, [(0, 0), (0, .8), (1.4, .8), (1.8, -.4), (3.4, -1), (4, -2)], 1, N, 2); g.vlak((X0, 920, P[0]+11, 958), 3, 2, N, [(X0-1, 923.6, P[0]+8, 954.6)]); knip_rand(g, box(P[0]-8, 923.6, P[0]+8, 954.6), [(0, 0), (0, .8), (1.4, .8), (1.8, -.4), (3.4, -1), (4, -2)], 3, k_, N, 2); g.vlak((X0, 923.6, P[0]+8, 954.6), 1, 2)
    lijst_51(g, weg(12.4, 3), [(4, 957.4), (4, 958.8), [(3.8, 959.4), (3, 961)], (2.6, 961.4), (2.6, 965), [(2, 965.6), (1.2, 967)], (.8, 967.4), (.8, 970), [(1.2, 970.6), (.8, 972.4)], (.4, 972.8), (.4, 975.6)])
    # het tweede fries met rustieke stijlen en koppen
    G = [(0, -.2), (0, 2), (2, 2.4), (4, 2), (4.6, .8), (6, .6), (6.4, 1.8), (8.6, 1.8), (9, .4), (9.4, 1.2), (12, 1.2), (12.4, 2), (14.4, 1.6), (16.4, -.6), (19, -1.6), (19.4, -3)]
    werk_51(g, (X0, 975, X1, 1041), [(976.4, 1039, [(780.4, 911.8), (939, X1)])]); paneel_51(g, (780.4, 976.4, 911.8, 1039), 0, G); paneel_51(g, (939, 976.4, 1070, 1039), 0, G, kn)
    for c in P:
        z((c-10.8, 975, c+10.8, 1040.4), 3, 2)
        for y0, y1, w in ((979, 982, 9), (982.8, 986.8, 8.4), (988, 990.4, 9), (1020, 1023, 8), (1024.4, 1028.8, 7.6), (1030.4, 1033, 7.6), (1034.4, 1040, 9.6)): z((c-w, y0, c+w, y1), 4.6, 2)
        if c > X0+5: kop(g, c, 1005, 20, 3, 'golf'); bloemblad(g, c, 1015, 7, 9, 180, 2, 3, .3); [krul(g, c+s*7.6, 1015.4, 2.4, s, 270, 1.2, .3, None, 3) for s in (1, -1)]
        else:
            k = Klei((X0, 988, 779, 1020), .5).beperk(box(X0, 988, 779, 1020)); hoofd_(k, c, 1004.6, 7, 9.6, 9, 0, 0, LOK, 0); k.klaar(g, 3, N, .45, None, 1, 5, 1)
    lijst_51(g, [(X0, 0), (X1, 0)], [(3, 1039.8), (3, 1041.6), (4, 1042), (4, 1044.4), [(5, 1045), (6.6, 1047)], (8, 1047.4), (8, 1050), [(7.4, 1050.6), (6, 1052.6)], (5, 1053), (5, 1058.4), (4, 1058.8), (4, 1060.4), [(3.4, 1061), (1.4, 1063)], (.6, 1063.4), (.6, 1064)])
    # de bogen
    B = [(846.4, 0), (1005.6, 1)]; Y = 1130
    g.vlak((X0, 1063, X1, 1132), -1.4, 12, N, [Polygon([(c-55, 1133), *cirkelboog(c, Y, 55, 180, 0, stap=4), (c+55, 1133)]).intersection(box(X0-1, 0, X1+1, 9e3)) for c, _ in B])
    for c, half in B:
        r = lambda q: Point(c, Y).buffer(q, quad_segs=32); hoog = box(X0, 0, X1, Y+.6)
        for r0, r1, u in ((64.6, 67.4, 2), (62.8, 64.8, 1), (56, 63, 0)): glad(g, lambda: [plaatje(g, d, u+12, (u-12)/2, N) for d in delen(r(r1).difference(r(r0)).intersection(hoog))])
        n = 38; golf = unary_union([Point(c+55*math.cos(math.pi*(i+.5)/n), Y-55*math.sin(math.pi*(i+.5)/n)).buffer(1.9, quad_segs=5) for i in range(n)]); ring_ = r(56.4).difference(r(54.6)).union(golf.difference(r(53))).intersection(hoog); glad(g, lambda: [plaatje(g, d, 6, -3.6, N) for d in delen(ring_)])
        for i in range(11):
            t0 = 180*(i+.5)/11; w = 5 if i % 2 else 3.6; q = Polygon([(c+x*math.cos(math.radians(t)), Y-x*math.sin(math.radians(t))) for x, ts in ((62, (-w, -w/2, 0, w/2, w)), (57.2, (w, w/2, 0, -w/2, -w))) for t in (t0+d for d in ts)]).intersection(hoog)
            for d in delen(q): d.area > 4 and (plaatje(g, d, 1.4, .5, N), i % 2 == 0 and rand_(g, d, [(0, 0), (0, .6), (1, .6), (1.2, 0)], 1.2, 1))
        z(r(57).intersection(box(0, 0, 9e3, 1131)).union(box(c-57, 1130, c+57, 1312)), -6, 12)
        # zwikken met krullen en schelpen
        for s in (1, -1):
            if half and s > 0: continue
            f = lambda *q: vloei([(c+s*x, y) for x, y in q], 6); steel(g, [*f((30, 1066.6), (38, 1069), (45, 1069.6)), *voluut(c+s*49, 1068.4, 3, -s, 200 if s > 0 else -20, 1.2)[4:]], 1.7, 1., -1.4, 1.1); krul(g, c+s*27, 1067.4, 2.6, -s, 90, 1.3, .4, None, -1.4)
            steel(g, f((57, 1074), (60.6, 1080), (59, 1087), (62.4, 1094)), 1.8, 1.5, -1.4, 1.1); krul(g, c+s*61.6, 1097.6, 2.8, s, 90, 1.3, .4, None, -1.4); krul(g, c+s*60.6, 1074.6, 2.6, -s, 180, 1.3, .4, None, -1.4); steel(g, f((55, 1070), (58, 1075), (56, 1083)), 1.1, 1.1, -1.4, 1.2)
            x, y = c+s*49.4, 1081; g.samen(lambda: [bloemblad(g, x, y, 7.4, 3, a, 1.6, -1.4, .2, N, .7) for a in range(-90, 91, 30)]); steel(g, [(x+8.4*math.cos(a), y-8.4*math.sin(a)) for a in (math.pi*i/14 for i in range(15))], 1.1, 1.1, -1.4, 1.2); bol(g, c+s*53.6, 1088.6, 1.6, 1.6, hoog=1.8, uit=-1.4)
    # penanten en pilasters
    for c in P:
        for s in (1, -1):
            x0, x1 = sorted((c+s*12.4, c+s*24.4))
            if x1 < X0+2: continue
            g.vlak((x0, 1130, x1, 1312), 0, 12, N, [(x0+2.6, 1150, x1-2.6, 1309)]); inzet(g, (x0+2.6, 1150, x1-2.6, 1309), 0, [(0, 0), (0, .7), (1, .7), (1.6, -1.4)], -1.4, N, 12); w = [(x0, 0), (x1, 0), (x1, -6)] if s > 0 else [(x0, -6), (x0, 0), (x1, 0)]
            lijst_51(g, w, [(1, 1130), (1.4, 1131.6), (2.4, 1132), (2.4, 1134), [(2, 1134.4), (.8, 1136)], (.4, 1136.4), (.4, 1140), (2, 1140.4), (3.4, 1141), (3.4, 1143), [(3, 1143.4), (1.4, 1146), (.4, 1147.6)]], vol=0)
        L_ = c < X0
        if not L_:
            groef_51(g, c-11.6, c+11.6, 1090, 1317, 3, 6, 1, 1093, 1314, 1.2, .66); g.vlak((c-11.6, 1063, c+11.6, 1091), 3, 2); [plaatje(g, box(c-10.6+21.2/6*(i+.5)-.8, 1239, c-10.6+21.2/6*(i+.5)+.8, 1314), 1, 2.4, N) for i in range(6)]
        else: g.vlak((X0, 1063, c+11.6, 1317), 3, 2); [plaatje(g, box(x-.7, 1092, x+.7, 1316), 1, 3.4, N) for x in (771, 774.4, 777.4)]
        # het kapiteel: krullen, pijpen en een rij kralen
        z((c-13, 1063.6, c+13, 1066), 6.4, 2); z((c-10.6, 1066, c+10.6, 1072.4), 5, 2)
        for s in (1, -1):
            if L_ and s < 0: continue
            krul(g, c+s*13, 1070, 3.8, s, 90, 1.5, .26, [(c+s*2, 1066.6)], 4.6)
        for i in range(6):
            x = c-9+3.6*i
            if x > X0+1.4: steel(g, [(x-1.2, 1081), (x-1.2, 1077), (x, 1075.6), (x+1.2, 1077), (x+1.2, 1081)], .5, .5, 3, 1.3); bol(g, x, 1088.2, 1.2, 1.2, hoog=1.4, uit=3); bol(g, x, 1069.2, 1.3, 1.6, hoog=1.4, uit=5)
        lijst_51(g, [(c-11.6, 0), (c-11.6, 3), (c+11.6, 3), (c+11.6, 0)] if not L_ else [(X0, 3), (c+11.6, 3), (c+11.6, 0)], [(.4, 1080.8), [(1.4, 1081.2), (2, 1082.2), (1.4, 1083.4)], (.4, 1083.8)], 2, vol=0)
    # de borstwering
    lijst_51(g, [(X0, 0), (X1, 0)], [(3.4, 1311.4), (3.4, 1312.8), (4.4, 1313.2), (4.4, 1317), (5.4, 1317.4), (5.4, 1319.6), [(6.4, 1320.4), (7.4, 1322.4), (6.4, 1324.4)], (5.4, 1324.8), (5.4, 1327.4), (4.4, 1327.8), (4.4, 1331.4), [(3.4, 1332), (2, 1335)], (1.4, 1335.4), (1.4, 1340)])
    werk_51(g, (X0, 1338, X1, 1504), [(1354.4, 1442.4, [(778, 848.8), (855.4, 929.4), (939.4, X1)])]); H = [(0, -.2), (0, 1.8), (1.8, 1.8), (2.2, .4), (3.6, .4), (4, -.8), (6, -2), (6.4, -3.6)]
    for v, k in (((778, 1354.4, 848.8, 1442.4), None), ((855.4, 1354.4, 929.4, 1442.4), None), ((939.4, 1354.4, 1014, 1442.4), kn)): paneel_51(g, v, 0, H, k)
    lijst_51(g, [(X0, 0), (X1, 0)], [(.6, 1456), [(1.2, 1456.4), (2.6, 1458), (3.4, 1460)], (4, 1460.4), (4, 1462.6), (5, 1463), (5, 1504)])


@blad(B_51, 'Lambriseeringen en wandbetimmeringen', (14, 4), 1559)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4a, fig_4b, fig_5, fig_6, fig_7, fig_8): f(g)
