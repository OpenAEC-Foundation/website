"""Gugel, plaat IV.29: open veranda's. Wandelgangen van hout met zuiltjes, pijlers, latwerk en liggers, en een zweedse portiek met zijn onderdelen."""
from i_156_veranda import *

B_167 = '201L'


def rijen(g, U, doe):
    """Hetzelfde stuk op elke diepte uit U."""
    zet_neer(g, g.H, [neer(g.H, g.H, 0, 0, u, 0, 0) for u in U], doe)


def spiegel_167(g, m, doe):
    """Een stuk en zijn spiegelbeeld om de lijn x = m."""
    zet_neer(g, g.H, [[1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0], [-1, 0, 0, 2*m, 0, 1, 0, 0, 0, 0, 1, 0]], doe)


def voor_achter(g, doe):
    """Hetzelfde aan de voorkant en, gespiegeld, aan de achterkant."""
    zet_neer(g, g.H, [[1, 0, 0, 0, 0, s, 0, 0, 0, 0, 1, 0] for s in (1, -1)], doe)


def liggers(g, X, b, y0, y1, u0, u1):
    """Dwarsliggers van achteren (u0) naar voren (u1)."""
    for x in X: hout_150(g, box(x-b/2, y0, x+b/2, y1), u0, u1)


def latten(g, vak, stap, b, helling, achter, voor, fase=0.):
    """Schuine latten in een vak: `helling` is de daling per eenheid naar rechts, `stap` de onderlinge afstand langs de bovenrand."""
    x0, y0, x1, y1 = vak; k = abs(helling); h = (y1-y0)/k; v = box(*vak); n = int((x1-x0+h)/stap)+3; d = b/2*math.hypot(1, k)/k
    for i in range(-1, n):
        a = x0+fase+(i*stap-h if helling > 0 else i*stap); e = a+(h if helling > 0 else -h); q = Polygon([(a-d, y0), (a+d, y0), (e+d, y1), (e-d, y1)]).intersection(v)
        for p in delen(q):
            if p.area > b*b: hout_150(g, p, achter, voor, heel=1)


def metselblok(g, x0, x1, ua, uv, y0, y1, laag, strek, mat=BAK):
    """Een blok metselwerk met rondom losse stenen; ua en uv zijn de diepte van de achterkant en van de voorkant."""
    H = g.H; n = max(1, round((y1-y0)/laag)); t = 5; g.zet(MORTEL, 2, round(H-y1+.3, 2), round(H-y0-.3, 2), [round(v, 1) for v in (x0+1.4, -uv+1.4, x1-1.4, -ua-1.4)])
    for a, b, M in ((x0, x1, neer(H, H, 0, 0, uv, 0, 0)), (x0, x1, neer(H, H, 0, x0+x1, ua, 0, 0, 1, 180)), (-uv+t, -ua-t, neer(H, H, 0, x1, 0, 0, 0, 1, 90)), (ua+t, uv-t, neer(H, H, 0, x0, 0, 0, 0, 1, -90))):
        def stenen(q):
            s = (y1-y0)/n
            for i in range(n):
                x = a-(strek/2 if i % 2 else 0)
                while x < b-.3:
                    e = b if x+strek > b-.3*strek else x+strek; l = max(x, a); q.vlak((l+(.4 if x > a else 0), y0+i*s+.4, e-(.4 if e < b else 0), y0+(i+1)*s-.4), 0, t, mat, klein=.5); x = e
        zet_neer(g, H, [M], stenen)


def sier_rechts(P, x1): return Polygon([*P, (x1, P[-1][1]), (x1, P[0][1])]).buffer(0)   # een ligger met een uitgezaagd linkereind


def bout(g, x, y, r, u):
    """Een ronde knop met een ster."""
    g.knop(x, y, r, [(0, 0), (.1*r, .16*r), (.9*r, .16*r)], u, NOTEN, .4); s = Polygon([(x+(r*.78 if i % 2 == 0 else r*.4)*math.sin(i*math.pi/6), y-(r*.78 if i % 2 == 0 else r*.4)*math.cos(i*math.pi/6)) for i in range(12)]); hout_150(g, s, u+.17*r, u+.34*r)


# ---- Fig. 1: wandelgang met gedraaide zuiltjes ----
C1, D1, M1 = 159., 150., 558.2                                           # hart van de voet in fig. 1a, diepte van de gang, midden van fig. 1
VOET_1 = [(13, 268), (15, 270), (21, 273), (21, 276), (15, 279), (13.4, 284), (13, 292), (11.6, 300), (9.4, 306), (5, 309), (4, 312), (4, 320), (6, 324), (10, 327), (16, 331), (18, 335), (20.6, 338), (18, 341), (15, 346), (9, 350), (6, 351.4), (10, 353), (16, 356), (20.6, 361), (15, 367), (7, 371), (4.4, 373), (7, 375),
          (11, 378), (12.4, 384), (13, 398), (15, 407), (18, 411), (21, 412), (21, 415), (15, 417.6), (13, 420), (14, 423), (20, 425), (24, 429), (24, 433), (21, 436.6)]


def voet_1(g, top, onder):
    """Een zuiltje op zijn voetstuk, op de maat van fig. 1a: gedraaid van de vierkante plint tot `top`, het voetstuk tot `onder`."""
    c = C1; gedraaid(g, c, 0, [(11 if top < 200 else 13, top), *([(11.4, 66), (14, 68), (14, 71), (11.4, 72), (11.4, 74), (14, 75), (14, 78), (11.6, 80)] if top < 60 else []), *VOET_1], mat=HOUT); b = 47
    g.zet(HOUT, 2, round(g.H-450, 2), round(g.H-436.6, 2), [c-23.4, -23.4, c+23.4, 23.4])
    blokring(g, c, 39, [(3, 450.1), (9.6, 451), (9.6, 454), (7.6, 455), (7.6, 457.4), (9, 458.4), (7, 462), (4, 465), (.4, 467)]); blokring(g, c, 39, [(.3, 471), (2, 472), (2, 475.4), (.3, 477)])
    g.zet(HOUT, 2, round(g.H-onder, 2), round(g.H-466, 2), [c-19.5, -19.5, c+19.5, 19.5])
    if onder > 560: blokring(g, c, 39, [(.4, onder-13), (4, onder-9), (7.6, onder-6), (7.6, onder-.2)])


TOP_1 = [(0, 258), (1, 260), (3.4, 270), (6.4, 281), (7.6, 282.4), (7.6, 284), (6, 285.4), (8.4, 300), (10.4, 317), (12, 319), (15, 322), (15, 324.6), (9, 327), (8, 331), (10.6, 333), (10.6, 336), (7, 338), (7, 340), (10, 342), (9, 345.6), (15, 348), (15, 350), (12, 352), (10, 353.4), (13, 358), (14, 362.6)]


def top_1(g, onder=478.):
    """De bekroning van de hoge stijlen, op de maat van fig. 1b."""
    c = 960.; gedraaid(g, c, 0, TOP_1, mat=HOUT); blokring(g, c, 42, [(9, 362.6), (10.4, 364), (10, 367), (7, 369), (4.6, 371), (4.6, 374.6), (8, 375.6), (8, 377.4), (4, 380), (-1, 382.4)])
    gedraaid(g, c, 0, [(18, 382.4), (17.6, 390), (15, 402), (12, 409), (15.4, 412), (15.4, 415), (11.5, 418), (11.5, 430.6), (15, 432.6), (15, 435.4), (11.5, 438), (11.5, onder)], mat=HOUT)
    om_54(g, c, 0, (0, 90, 180, 270), lambda q: hout_150(q, Polygon([(c-6, 382), (c+6, 382), (c+6.6, 392), (c+5, 402), (c, 408.4), (c-5, 402), (c-6.6, 392)]), 12, 20.4))


def fig_1a(g): voet_1(g, 242, 501)


def fig_1b(g): top_1(g)


def gordijn_1(g, x0, x1):
    """Een vak van de borstwering: regels met latwerk ertussen."""
    stang(g, x0, x1, dubbel([(3, 428.4), (4.4, 429.4), (4.4, 433), (3, 434.4), (2.4, 436), (2.4, 441)])); stang(g, x0, x1, dubbel([(2.4, 471), (2.4, 478.6), (3.6, 479.4), (3.6, 485)]))
    for a in (x0, x1-4.4): hout_150(g, box(a+.05, 441.1, a+4.35, 470.9), -2.4, 2.4)
    v = (x0+4.4, 441, x1-4.4, 471); latten(g, v, 21, 2.4, 30/42, .05, 1.4, 4); latten(g, v, 21, 2.4, -30/42, -1.4, -.05, 4)


def fig_1(g):
    f = .417; H = g.H; X = [255., 376.6, 497.6]; S = X+[2*M1-x for x in X[::-1]]; laag = [x for x in S if abs(x-M1) > 80]; hoog = [x for x in S if abs(x-M1) < 80]
    zet_neer(g, H, [neer(H, H, C1, x, u, 274, 348, f) for u in (0, -D1) for x in laag], lambda q: voet_1(q, 39, 611)); zet_neer(g, H, [neer(H, H, C1, x, u, 274, 348, f) for u in (0, -D1) for x in hoog], lambda q: voet_1(q, -98, 611))
    zet_neer(g, H, [neer(H, H, 960, x, u, 363, 160, .457) for u in (0, -D1) for x in hoog], lambda q: top_1(q, 436.4))

    def kap(q): blokring(q, 255, 12.4, [(4, 238.2), (4.6, 239), (4.6, 240.6), (3, 241.6), (1.8, 242), (1.8, 246.4), (.6, 247.6), (-1, 250)]); [om_54(q, 255, 0, (0, 90, 180, 270), lambda w: hout_150(w, rondje(255+a, 244.2, 1.7), 8.02, 8.8)) for a in (-4, 0, 4)]
    zet_neer(g, H, [neer(H, H, 255, x, u, 0, 0) for u in (0, -D1) for x in laag], kap); P = lambda y0, y1: dubbel([(4.6, y0), (4.6, y0+2.4), (3.6, y0+3), (3.6, y1-3.6), (4.6, y1-3), (4.6, y1)])

    def rij(q):
        spiegel_167(q, M1, lambda w: (stang(w, 241, 492, P(217.2, 238)), hout_150(w, sier_rechts([(211.6, 208.6), (212.4, 211), (215, 212.4), (216.6, 217)], 262), -3, 3), hout_150(w, sier_rechts([(471.6, 191), (472.4, 194), (475, 195.4), (476, 199)], 492), -3, 3), gordijn_1(w, 263.3, 368.3), gordijn_1(w, 384.9, 489.3)))
        stang(q, 503.2, 2*M1-503.2, P(199.2, 219.6))
    rijen(g, (0, -D1), rij); spiegel_167(g, M1, lambda q: (liggers(q, [278+20.3*i for i in range(11)], 5, 209, 217.1, -D1-14, 14), zet_neer(q, H, [neer(H, H, 0, 255, -D1, 0, 0, 1, 90)], lambda w: gordijn_1(w, 8.3, D1-8.3))))
    liggers(g, [M1+19.6*i for i in range(-2, 3)], 5, 191, 199.1, -D1-14, 14); a, e = 238., 2*M1-238.
    metselblok(g, a, e, -D1-17, 17, 492.4, 534, 5.9, 21); g.zet(N, 2, round(H-492.3, 1), round(H-489, 1), [a-2, -19.4, e+2, D1+19.4])
    for x0, y, u in ((461, 504, 34), (436, 519, 51)): g.vlak((x0, y, 2*M1-x0, y+3), u+1.6, -15.4); g.vlak((x0+1.6, y+3.1, 2*M1-x0-1.6, 534), u, -17.4 if u < 40 else -15.4)


# ---- Fig. 2: dwarsdoorsnede van een veranda tegen een huis ----
def pijler_2(g):
    c = 249.5; b = 35.; blokring(g, c, b, [(12, 640.4), (12, 643), (10, 645), (9, 649), (6, 650), (4.4, 654), (4.4, 657), (2, 659.4), (.4, 661)]); om_54(g, c, 0, (0, 90, 180, 270), lambda q: [hout_150(q, box(c-20+5.2*i, 650.6, c-17+5.2*i, 655.4), 21.6, 24.6) for i in range(8)])
    g.zet(HOUT, 2, round(g.H-681, 2), round(g.H-660, 2), [c-b/2, -b/2, c+b/2, b/2]); om_54(g, c, 0, (0, 90, 180, 270), lambda q: raamlijst(q, (c-b/2+1.6, 662.4, c+b/2-1.6, 675), [(0, 1), (2, 1), (3, .3)], b/2)); blokring(g, c, b, [(.3, 676), (2, 677), (2, 679.6), (.3, 681)])
    kantstijl(g, c, b, [(681, 0), (690, 0), (697, 6), (810, 6), (817, 0), (827, 0)]); blokring(g, c, b, [(.3, 826), (1.6, 827), (1.6, 830), (.5, 831), (.5, 836), (2, 837), (2, 839.4), (.6, 841), (.6, 846), (2.6, 847.6), (2.6, 850), (1, 851), (1, 855), (3, 857), (6.2, 859.8)])
    g.zet(HOUT, 2, round(g.H-888, 2), round(g.H-859.9, 2), [c-24, -24, c+24, 24])


def fig_2(g):
    """Een stuk van drie steunpunten lang; op de plaat staat het bij wijze van doorsnede met breuken getekend."""
    H = g.H; T = 124.; U = (0, -T, -2*T); u0, u1 = -2*T-26, 26
    metselblok(g, 60, 81.6, u0, u1, 562, 888, 6.4, 21); g.zet(N, 2, round(H-901, 1), round(H-888.1, 1), [60, -u1-6, 303, -u0+6]); rijen(g, U, pijler_2)
    B = [(91, 104), (230, 242.4), (255.6, 268)]; [hout_150(g, box(a, 609.2, e, 640.2), u0+6, u1-6) for a, e in B]
    v = Polygon([(81.8, 598), (360.6, 598), (361, 602), (357, 607.4), (351, 606), (348, 610), (344, 613.4), (340, 611), (337.4, 610.6), (336, 613), (81.8, 613)]).difference(unary_union([box(a-.1, 609, e+.1, 620) for a, e in B]))
    for i in range(9): hout_150(g, v, u1-15-31*i, u1-6-31*i)

    def console(q):
        P = [(81.8, 647), (112, 647), (111.4, 650), (108, 653), (106.6, 661), (103.6, 669), (98.6, 675.4), (92, 677.8), (87.6, 676), (85, 681), (81.8, 683)]; q.vlak(P, 7, 7); q.vlak([(81.8, 640.4), (117, 640.4), (117, 643), (113.6, 644.4), (113, 647), (81.8, 647)], 10, 10)
        voor_achter(q, lambda w: w.vlak(rondje(93 if w else 93, 669.4, 6.4).difference(rondje(93.4, 669, 4.6)).union(rondje(92.6, 669.6, 2)), 8.2, -6.6, klein=.5))
    rijen(g, U, console)


# ---- Fig. 3: veranda met vullingen van latwerk ----
def ster(x, y, a, b, n=8): return Polygon([(x+(a if i % 2 == 0 else b)*math.sin(i*math.pi/n), y-(a if i % 2 == 0 else b)*math.cos(i*math.pi/n)) for i in range(2*n)])


def stijl_3(g, c=395.):
    gedraaid(g, c, 0, [(0, 567), (1.2, 574), (2, 584), (3.6, 585.6), (3.6, 588), (2.4, 589.4), (10, 592.6), (10, 594), (3.4, 597), (2.8, 600), (3.6, 607), (4.8, 614), (6.6, 620), (6.6, 621.4)], mat=HOUT)
    kantstijl(g, c, 11, [(621.4, 0), (668, 0), (672, 2.4), (784, 2.4), (788, 0), (858, 0)]); blokring(g, c, 11, [(.3, 641.6), (1.4, 643), (1.4, 646), (.3, 647.4)])
    kantstijl(g, c, 14, [(868, 0), (873, 0), (876, 2), (941, 2), (944, 0), (966, 0)]); blokring(g, c, 14, [(.4, 858), (2.4, 859.4), (2.4, 863), (1.4, 864.4), (1.4, 867), (.4, 868)]); voor_achter(g, lambda q: q.knop(c, 800.6, 3.6, [(0, 0), (.4, .9), (1.6, 1.1), (2, .6), (3.6, .6)], 5.5, HOUT, .4))


def hek_3(g, x0, x1, cx):
    """De dichte onderkant en het opengewerkte vak daarboven, tussen twee stijlen of tot de rand van de tekening."""
    stang(g, x0, x1, dubbel([(3, 797.8), (4.4, 799), (4.4, 801.6), (3, 803), (2, 804.4)])); stang(g, x0, x1, dubbel([(2, 856.6), (3.4, 858), (4.6, 859.4), (4.6, 862.6), (3, 864), (3, 868)])); v = box(x0, 804.4, x1, 856.6); m = 830.4
    ruit = lambda r: Polygon([(cx, m-r), (cx+r, m), (cx, m+r), (cx-r, m)]); G = [ster(cx+s*(a+13.8*k), 809.4+7*j, 4.3, 3.1) for j in range(7) for k in range(5) for s in (1, -1) for a in ((10.4 if j % 2 == 0 else 3.5),)]
    G = unary_union([q for q in G if v.buffer(-.3).contains(q) and not ruit(24).contains(q.centroid)]); hout_150(g, v.difference(G.difference(ruit(25.4))).difference(ruit(23.6)), -1.4, 1.4); hout_150(g, ruit(25.6).difference(ruit(22.4)).intersection(v), 1.45, 2.6); hout_150(g, ruit(25.6).difference(ruit(22.4)).intersection(v), -2.6, -1.45); hout_150(g, ruit(23.5).intersection(v), -.6, .6, NOTEN)
    if x0+16 < cx < x1-16:
        voor_achter(g, lambda q: (hout_150(q, rondje(cx, m, 14.4, 12).difference(rondje(cx, m, 12.6, 12)), .6, 1.9), loof.bloem(q, cx, m, 11.4, 8, .6, HOUT, 1)))
    Y = [868.1, 888.6, 909, 929, 951]; [hout_150(g, box(x0, a+.15, x1, e-.15), -1.6, 1.6) for a, e in zip(Y, Y[1:])]
    voor_achter(g, lambda q: raamlijst(q, (x0+.1, 868.2, x1-.1, 950.8), [(0, 1.4), (2.6, 1.4), (3.6, .6), (4.4, .3)], 1.6))
    stang(g, x0, x1, dubbel([(3, 951.1), (4.2, 952.6), (4.2, 955), (5.4, 957), (5.4, 966)]))


def boog_3(g, cx, x0, x1):
    """De hoefijzerboog: twee ringen aan weerszijden van stralende latten."""
    m = 688.; vak = box(x0, 641.5, x1, 726); a0 = 38
    for i in range(-5, 30):
        a = math.radians(7.5*i); dx, dy = math.cos(a), -math.sin(a); q = LineString([(cx+36.4*dx, m+36.4*dy), (cx+90*dx, m+90*dy)]).buffer(1.05, cap_style=2).intersection(vak); q = max(delen(q), key=lambda p: p.area); hout_150(g, q, -.9, .9, heel=1)
    sector = Polygon([(cx, m), *[(cx+80*math.cos(math.radians(t)), m-80*math.sin(math.radians(t))) for t in range(-a0, 180+a0+1, 4)]]); ring = lambda a, b: rondje(cx, m, b, 24).difference(rondje(cx, m, a, 24)).intersection(sector); krul = unary_union([rondje(cx+s*37, 717.6, 5.2).difference(rondje(cx+s*37.4, 717.4, 3.2)).union(rondje(cx+s*37, 717.8, 1.7)) for s in (1, -1)])
    for a, e in ((.95, 2.6), (-2.6, -.95)): hout_150(g, ring(36.6, 38.6).buffer(0), a, e); hout_150(g, ring(41.4, 44.2).union(krul), a, e)


def fig_3(g):
    X = [395.+109*i for i in range(4)]; D = 118.; H = g.H; zet_neer(g, H, [neer(H, H, 395, x, u, 0, 0) for x in X for u in (0, -D)], stijl_3); P = dubbel([(4, 631.4), (4, 633.4), (3.2, 634), (3.2, 639), (4, 639.6), (4, 641.4)])
    for u in (0, -D): rijen(g, (u,), lambda q: ([stang(q, a+5.6, a+103.4, P) for a in X[:3]], hout_150(q, sier_rechts([(366, 631.4), (367, 634), (370, 635.4), (371.6, 641.4)], 389.4), -3.6, 3.6), hout_150(q, Polygon([(1117-x, y) for x, y in sier_rechts([(366, 631.4), (367, 634), (370, 635.4), (371.6, 641.4)], 389.4).exterior.coords]), -3.6, 3.6)))
    for a in X[:3]: liggers(g, [a+54.5+11*i for i in range(-4, 5)], 4, 625.4, 631.3, -D-9, 9); boog_3(g, a+54.5, a+5.6, a+103.4); hek_3(g, a+7.1, a+101.9, a+54.5)
    liggers(g, [377, 1117-377], 4, 625.4, 631.3, -D-9, 9); hek_3(g, 338, 387.9, 340.5); hek_3(g, 729.1, 779, 776.5)


# ---- Fig. 4: veranda met pijlers van latwerk ----
def pijler_4(g):
    for c in (845., 899.):
        kantstijl(g, c, 13, [(628, 0), (650, 0), (653, 1.6), (878, 1.6), (881, 0), (909, 0)]); blokring(g, c, 13, [(.3, 642.4), (1.6, 643.4), (1.6, 646), (.3, 647)]); blokring(g, c, 13, [(.3, 882.6), (1.6, 884), (1.6, 895), (2.8, 896.6), (2.8, 908.9)])
    omlijst_4 = [(1, 628), (3, 626.4), (3, 625), (5, 623), (5, 621.6)][::-1]; lijst_v(g, [(906, -6.5), (906, 6.5), (838, 6.5), (838, -6.5), (906, -6.5)], omlijst_4, zak=4); g.zet(HOUT, 2, round(g.H-628, 2), round(g.H-621.7, 2), [841, -4, 903, 4])
    for x in (851.6, 888.4): hout_150(g, box(x, 628, x+4, 906), -2.6, 2.6)
    v = (855.6, 628, 888.4, 837.6); latten(g, v, 18.6, 2.8, 1., .05, 1.8, 6); latten(g, v, 18.6, 2.8, -1., -1.8, -.05, 6); w = (855.6, 851, 888.4, 893); latten(g, w, 11, 2.2, 1., .05, 1.8, 3); latten(g, w, 11, 2.2, -1., -1.8, -.05, 3)
    for y0, y1 in ((837.6, 841.6), (846.6, 851), (893, 897), (902.6, 906)): hout_150(g, box(855.65, y0, 888.35, y1), -2.6, 2.6)
    hout_150(g, box(855.7, 841.7, 888.3, 846.5), -1.2, 1.2); hout_150(g, box(855.7, 897.1, 888.3, 902.5), -1.2, 1.2)
    voor_achter(g, lambda q: (hout_150(q, rondje(872, 873, 8.6, 8).difference(rondje(872, 873, 6.4, 8)), 1.85, 3.2), loof.bloem(q, 872, 873, 5.8, 8, 1.85, HOUT, 1)))


def paneel_4(g, x0, knip=1e4):
    """Een vak van de borstwering, 86 breed vanaf x0, tot `knip`."""
    c, m, x1 = x0+43, 869., x0+86; rond_ = lambda x, y, b, h: box(x-b, y-h, x+b, y+h).buffer(-min(b, h)*.6).buffer(min(b, h)*.59); G = [rond_(c, y, 22.6, 1.9) for y in (840.4, 897.4)]+[rond_(c+s*a, y, 3.4, 2.1) for y in (840.4, 897.4) for s in (1, -1) for a in (30, 38.8)]
    veld = box(c-23.6, 845.4, c+23.6, 892.6); bar = unary_union([LineString([(c-33, m-33), (c+33, m+33)]).buffer(2.3), LineString([(c-33, m+33), (c+33, m-33)]).buffer(2.3), box(c-2.3, 840, c+2.3, 899), box(c-30, m-2.3, c+30, m+2.3), rondje(c, m, 10, 10)]); ruimte = unary_union([box(c+s*33.6-7.4, 845.4, c+s*33.6+7.4, 892.6) for s in (1, -1)])
    v = box(x0, 835, x1, 903).difference(unary_union([*G, ruimte, veld.difference(bar).buffer(-1).buffer(1)])); k = box(0, 0, knip, 9e3); hout_150(g, v, -1.8, 1.8, knip=k)
    for s in (-1, 1):
        w = (c+s*33.6-7.4, 845.4, min(c+s*33.6+7.4, knip), 892.6)
        if w[2]-w[0] > 5: latten(g, w, 11, 2, 1., .05, 1.4, 3); latten(g, w, 11, 2, -1., -1.4, -.05, 3)
    if c+10 < knip:
        voor_achter(g, lambda q: (hout_150(q, rondje(c, m, 9.4, 10).difference(rondje(c, m, 7.2, 10)), 1.85, 3.2), loof.bloem(q, c, m, 6.6, 8, 1.85, HOUT, 1)))
    e = min(x1, knip); stang(g, x0, e, dubbel([(3, 827.6), (4.6, 829), (4.6, 831), (3.2, 832.4), (3.2, 834.9)])); stang(g, x0, e, dubbel([(3, 903.1), (3, 909)]))


def fig_4(g):
    H = g.H; D = 122.; x1 = 1053.; rijen(g, (0, -D), pijler_4); v = sier_rechts([(782.6, 607.4), (783.6, 610), (787, 614), (791, 612.6), (795, 614), (799, 618.4), (804, 618), (808, 620.6), (811, 618.6), (815, 621.5)], x1)
    for u in (0, -D): hout_150(g, v, u-4.6, u+4.6)
    liggers(g, [790+33.05*i for i in range(8)], 7.6, 598.6, 607.3, -D-15, 15); paneel_4(g, 908.6); paneel_4(g, 1011.6, x1)
    c = 1003.; kantstijl(g, c, 13.6, [(818, 0), (832, 0), (835, 1.4), (878, 1.4), (881, 0), (909, 0)]); blokring(g, c, 13.6, [(4, 806.6), (4.6, 808), (4.6, 811), (2, 813), (1, 816), (.3, 818)]); blokring(g, c, 13.6, [(.3, 822), (1.4, 823), (1.4, 825.4), (.3, 826.4)]); blokring(g, c, 13.6, [(.3, 882.6), (1.4, 884), (1.4, 895), (2.4, 896.6), (2.4, 908.9)])
    gedraaid(g, c, 0, [(7.6, 779), (12, 776), (12.6, 777), (12.6, 779), (11, 781), (10.6, 785), (8, 791), (4, 795), (3, 797), (6, 798.4), (6, 800), (3.6, 801.6), (6, 804), (9, 805.4), (9, 806.6)], mat=N)


# ---- Fig. 5: zweedse portiek ----
F5, A5 = .325, 193.5                                                      # verhouding tussen fig. 5 en de details; het midden van een stijlenpaar in fig. 5a
def bekroon_5(g, c):
    """De tulpvormige bekroning van een stijl."""
    gedraaid(g, c, 0, [(0, 911), (3.4, 913), (5.4, 919), (6, 923), (11, 924.6), (11, 927), (8, 929), (11.6, 938), (13.6, 950), (12.6, 962), (10, 972), (10, 985.6), (13, 987.6), (13.6, 991), (13, 994.4), (10, 996.6), (10.4, 1004), (13, 1014), (17.4, 1025), (18.4, 1026.4), (18.4, 1029), (16, 1031)], mat=HOUT)
    blad_ = Polygon(spie([(c, 966), (c-6, 958), (c-14, 948), (c-15.6, 950), (c-15, 962), (c-12, 976), (c-9.4, 984), (c, 985)], c)); om_54(g, c, 0, (0, 90, 180, 270), lambda q: hout_150(q, blad_.difference(rondje(c, 974, 2.8)), 10.6, 14.6))
    blokring(g, c, 36, [(-1.6, 1031), (.8, 1033), (.8, 1035.6), (-.1, 1036.4)])


def kruishout_5(y): return [(115, y+13), (127, y), (260, y), (272, y+13), (268, y+16), (271, y+20), (264, y+23), (257, y+22), (255, y+27), (259, y+31), (254, y+36), (133, y+36), (128, y+31), (132, y+27), (130, y+22), (123, y+23), (116, y+20), (119, y+16)]


def paar_5(g, onder=1476., breuk=1):
    """Een paar stijlen met hun kruishouten, vullingen en consoles."""
    X = (155., 232.); z = 18.; L = [(1036, 0), (1532, 0)] if not breuk else [(1036, 0), (onder, 0)]
    for c in X:
        bekroon_5(g, c); kantstijl(g, c, 36, L if breuk else [*L, (1575, 0), (1588, 9), (1608, 9), (1614, 2), (1620, 2), (1628, 9), (1832, 9), (1842, 0), (1946, 0), (1952, 7), (2192, 7), (2198, 0), (onder, 0)])
        if not breuk: [blokring(g, c, 36, [(.3, y), (2.4, y+1.6), (2.4, y+7), (.3, y+8.6)]) for y in (1533, 1546, 1559, 1866, 1876)]
    midden = lambda q, a: hout_150(q, Polygon(a), -5, 5); boog = lambda y, h: Polygon([(A5+t*h, y) for t in (-1, 1)]+[(A5+18*math.cos(t), y-35*math.sin(t)**.9) for t in (i*math.pi/14 for i in range(1, 14))])
    hout_150(g, box(173.3, 1121.4, 213.7, 1163).difference(unary_union([Polygon([(A5-12, 1163.4), (A5-12, 1160), (A5-16, 1154), (A5-15, 1144), (A5-9, 1133), (A5, 1126), (A5+9, 1133), (A5+15, 1144), (A5+16, 1154), (A5+12, 1160), (A5+12, 1163.4)]).buffer(0)])), -5, 5)
    hout_150(g, box(173.3, 1205, 213.7, 1240), -10, 10); hout_150(g, box(173.3, 1240.2, 213.7, 1284.8), -5, 5); hout_150(g, box(173.3, 1285, 213.7, 1312), -10, 10)
    voor_achter(g, lambda q: (raamlijst(q, (174, 1244, 213, 1281), [(0, 3), (3, 3), (5, 1.4), (7, .4)], 5), hout_150(q, box(182.4, 1252.4, 204.6, 1272.6), 5.05, 7)))
    ei = Polygon([(A5+17*math.sin(t)*(1 if math.cos(t) > 0 else 1), 1368-44*math.cos(t)) for t in (i*math.pi/16 for i in range(32))]).union(box(A5-20.3, 1364, A5+20.3, 1370)); ei = ei.difference(unary_union([rondje(A5+s*17, y, 5.4) for s in (1, -1) for y in (1355, 1379)])).buffer(-.4).buffer(.4)
    for q in delen(box(173.3, 1312.2, 213.7, 1420).difference(max(delen(ei), key=lambda p: p.area))): hout_150(g, q, -5, 5)
    for y in (1085, 1420): voor_achter(g, lambda q: (hout_150(q, Polygon(kruishout_5(y)).buffer(0), z+.2, z+8), [bout(q, c, y+18, 9.4, z+8) for c in X]))
    cons = Polygon([(136.8, 1319), (91, 1319), (90, 1328), (94, 1331), (90, 1336), (92, 1343), (97, 1346), (103, 1344), (106, 1350), (111, 1366), (114, 1384), (116, 1402), (111, 1406), (111, 1414), (117, 1419.6), (136.8, 1419.6)])
    spiegel_167(g, A5, lambda q: (hout_150(q, cons, -8, 8), voor_achter(q, lambda w: bout(w, 118, 1331, 9.4, 8))))


def lijf_5(g, x0, x1, bogen, links=1, rechts=1):
    """De hoofdligger tussen twee stijlenparen: regels, fries en kam; `bogen` zijn de middens van de bogen in de kam."""
    los = [(x0+(30 if links else -99), x1-(30 if rechts else -99))]
    for y0, y1 in ((1205, 1235), (1290, 1319)): voor_achter(g, lambda q: lat_150(q, y0, y1, x0, x1, .02, 11, 6, los, 4, 'r', 1))
    stang(g, x0, x1, dubbel([(12, 1200.4), (12, 1204.9)])); hout_150(g, box(x0, 1235.1, x1, 1289.9), -4, 4)
    voor_achter(g, lambda q: (raamlijst(q, (x0+.2, 1240, x1-.2, 1284), [(0, 3.4), (4, 3.4), (7, 1.6), (9, .4)], 4), hout_150(q, box(x0+14, 1254, x1-14, 1270), 4.05, 5.6)))
    k = box(x0, 1100, x1, 1200.3); r = 46.4; m = 1200.; kam = unary_union([rondje(c, m, r, 14) for c in bogen]+[rondje(c+s*46.5, 1158, 9) for c in bogen for s in (1, -1)]+[box(c-46.5, 1166, c+46.5, 1201) for c in bogen]).intersection(k); hout_150(g, kam, -4, 4)
    for c in bogen:
        ring = rondje(c, m, r, 14).difference(rondje(c, m, 36.6, 14)).intersection(k); w = m-20
        blad_ = unary_union([rotate(scale(rondje(c, w-10, 1, 5), 6, 10.4), t, (c, w+2)) for t in (0, -58, 58)]+[rotate(scale(rondje(c+t*21, m-15, 1, 5), 9.4, 4.4), -t*24) for t in (1, -1)]+[rondje(c+t*14, m-6.8, 6.4).difference(rondje(c+t*14.6, m-7, 3)) for t in (1, -1)]+[box(c-2.4, m-20, c+2.4, m-.3), box(c-14, m-3, c+14, m-.3)]).intersection(k)
        voor_achter(g, lambda q: (hout_150(q, ring, 4.05, 6.4), hout_150(q, blad_.buffer(0), 4.05, 6)) if x0 < c < x1 else hout_150(q, ring, 4.05, 6.4))


def fig_5a(g):
    paar_5(g); lijf_5(g, 60, 136.8, [90.], 0); lijf_5(g, 250.2, 321, [297.], 1, 0)


# Het hek van de portiek, op de maat van fig. 5b: hart van de paal op 882, vakken van 199 breed.
P5, V5 = 882., 199.
MIDDEN_5 = [(1204, 0), (1226, 0), (1235, 8), (1239, 3), (1244, 0), (1248, 3), (1251, 7.5), (1338, 7.5), (1341, 3), (1345, 0), (1350, 3), (1354, 8), (1361, 0), (1459, 0)]


def paal_5(g, hoog=1):
    """Een paal met spitse kop; de hoge palen staan naast het verhoogde vak."""
    c, d = P5, 0 if hoog else 95; omring(g, c, 32, 0, [(-15.4, 980+d), (-10.6, 984.6+d), (-6, 991+d), (-2.6, 1000+d), (-.7, 1009+d), (0, 1018+d)], HOUT, diep=15.9); blokring(g, c, 32, [(0, 1018+d), (1.6, 1019+d), (1.6, 1023+d), (.3, 1024+d), (.3, 1027+d), (1.6, 1028+d), (1.6, 1032+d), (.3, 1033+d)])
    om_54(g, c, 0, (0, 90, 180, 270), lambda q: [hout_150(q, box(c+a-3, 1033+d, c+a+3, 1041+d), 16.05, 17.4) for a in (-10, 0, 10)])
    kantstijl(g, c, 32, [(1033+d, 0), *([(1104, 0), (1112, 7), (1115, 3), (1121, 0), (1126, 3), (1129, 7), (1147, 7), (1150, 3), (1155, 0), (1161, 3), (1165, 7), (1171, 0)] if hoog else []), *MIDDEN_5])


def regel_5(g, y0, y1, x0, x1, los, kant):
    """Een regel aan de voorkant en aan de achterkant van de palen, tussen de palen met schuine kanten."""
    voor_achter(g, lambda q: lat_150(q, y0, y1, x0, x1, 16.2, 25, 5, [v for v in los if v[1] > x0+9 and v[0] < x1-9], 5, kant, 1))


def ruitje(x, y, a=4., b=5.): return Polygon([(x-a, y), (x, y-b), (x+a, y), (x, y+b)])


def vak_5(g, c, hoog, x0, x1, kruis=1):
    """Een vak naast de paal op c: gepunte planken, planken met sleuven en een kruis van schoren aan beide kanten; x0 en x1 zijn de randen van wat getekend is."""
    a, e = c+16.1, c+V5-16.1; k = box(max(a, x0), 0, min(e, x1), 9e3); m, my = c+V5/2, 1294.; t0 = 1027 if hoog else 1129; b = V5/7
    for i in range(1, 7):
        x = c+b*i; hout_150(g, Polygon([(x-b/2+.2, t0+27), (x, t0), (x+b/2-.2, t0+27), (x+b/2-.2, 1203.8), (x-b/2+.2, 1203.8)]), -3, 3, knip=k); hout_150(g, Polygon([(x-b/2+.2, 1384.2), (x+b/2-.2, 1384.2), (x+b/2-.2, 1440), (x, 1452.6), (x-b/2+.2, 1440)]), -3, 3, knip=k)
        sleuf = unary_union([Polygon([(m-2.6, y+4), (m, y), (m+2.6, y+4), (m+2.6, y+27), (m, y+31), (m-2.6, y+27)]) for y in (1223, 1334)]+[ruitje(m, y) for y in (1260, 1327)]+[ruitje(m+s*27, y) for s in (1, -1) for y in (1222, 1232, 1356, 1366)])
        for q in ([(a, 1204), (e, 1204), (m, my)], [(a, 1384), (e, 1384), (m, my)]):
            p = Polygon(q).intersection(box(x-b/2+.15 if i > 1 else a, 0, x+b/2-.15 if i < 6 else e, 9e3)).difference(sleuf); hout_150(g, p, -3, 3, knip=k)
    for i in range(6):
        y = 1204+30*i; s_ = unary_union([Polygon([(m+s*37, 1294), (m+s*41, 1291), (m+s*64, 1291), (m+s*68, 1294), (m+s*64, 1297), (m+s*41, 1297)]) for s in (1, -1)]+[ruitje(m+s*x, y_) for s in (1, -1) for x, y_ in ((54, 1264), (63, 1264), (54, 1322), (63, 1322), (28, 1294))])
        for q in ([(a, 1204), (a, 1384), (m, my)], [(e, 1204), (e, 1384), (m, my)]): hout_150(g, Polygon(q).intersection(box(0, y+.15, 9e3, y+29.85)).difference(s_), -3, 3, knip=k)
    if not kruis: return
    w = math.degrees(math.atan2(180, V5-32)); l = math.hypot(145, 156)
    A, E = max(a, x0), min(e, x1); k0, k1 = ((v-m)/math.cos(math.radians(w)) for v in (A, E))

    def schoren(q):
        for s, stukken in ((1, [(-l/2, l/2)]), (-1, [(-l/2, -15.6), (15.6, l/2)])):
            for p, r in stukken:
                p, r = max(p, k0), min(r, k1); los = [v for v in ((m-l/2+20, m-30), (m+30, m+l/2-20)) if v[1] > m+p+9 and v[0] < m+r-9]
                if r-p > 6: rondom(q, m, my, s*w, lambda: lat_150(q, my-15, my+15, m+p, m+r, 3.1, 14.4, 5, los, 5, 'lr', 1) if los else hout_150(q, box(m+p, my-15, m+r, my+15), 3.1, 14.4))
        if A < m < E: rondom(q, m, my, 45, lambda: hout_150(q, ster(m, my, 11, 4.6, 4), 14.45, 15.6, NOTEN))
    voor_achter(g, schoren)


def fig_5b(g):
    x0, x1 = 835., 1017.; paal_5(g); vak_5(g, P5, 1, x0, x1); vak_5(g, P5-V5, 0, x0, x1); U = [(P5+38, 1e4), (0, P5-38)]
    v = Polygon([(848, 1072), (x1, 1072), (x1, 1101), (862, 1101), (857, 1097), (861, 1092), (856, 1088), (848, 1084)])
    voor_achter(g, lambda q: (hout_150(q, v, 16.2, 25), [bout(q, P5, y, 8, 25) for y in (1086, 1188, 1398)]))
    regel_5(g, 1174, 1204, x0, x1, U, 'lr'); regel_5(g, 1384, 1413, x0, x1, U, 'lr')


def fig_5(g):
    H = g.H; m = 557.5; f = F5; nr = lambda x, X, y, Y: neer(H, H, x, X, 0, y, Y, f); bm = A5+(m-375)/f; R = lambda M: [M, [-M[0], *M[1:3], 2*m-M[3], *M[4:]]]
    zet_neer(g, H, R(nr(A5, 375, 912, 1006)), lambda q: (paar_5(q, 2232, 0), lijf_5(q, 21, 136.8, [97., 4.], 0)))
    zet_neer(g, H, [nr(bm, m, 912, 1006)], lambda q: lijf_5(q, 250.2, 2*bm-250.2, [bm+93*i for i in range(-5, 6)])); hv = lambda X: nr(P5, X, 1459, 1435); X = [m-162.5+65*i for i in range(6)]; X = [396., 460.6, 525.2, 589.8, 654.4, 719.]
    zet_neer(g, H, [hv(x) for x in (352, 396, 460.6, 654.4, 719, 763)], lambda q: paal_5(q, 0)); zet_neer(g, H, [hv(x) for x in X[2:4]], paal_5); zet_neer(g, H, [hv(x) for x in (396, 460.6, 589.8, 654.4)], lambda q: vak_5(q, P5, 0, 0, 1e4)); zet_neer(g, H, [hv(X[2])], lambda q: vak_5(q, P5, 1, 0, 1e4))
    zet_neer(g, H, R(hv(352)), lambda q: vak_5(q, P5-V5, 0, P5-101, 1e4)); n = 5*V5

    def regels(q, x0, x1, P):
        U = [(p+38, p+V5-38) for p in P]
        for y0, y1 in ((1174, 1204), (1384, 1413)): regel_5(q, y0, y1, x0, x1, U, 'lr')
    zet_neer(g, H, [hv(396)], lambda q: regels(q, P5-16, P5+n+16, [P5+V5*i for i in range(5)])); zet_neer(g, H, R(hv(352)), lambda q: regels(q, P5-101, P5+16, [P5-V5]))
    zet_neer(g, H, [hv(x) for x in (352, *X, 763)], lambda q: voor_achter(q, lambda w: [bout(w, P5, y, 8, 25) for y in (1188, 1398)]))
    v = Polygon([(848, 1072), (1114+P5-P5+1, 1072), (1115, 1084), (1107, 1088), (1102, 1092), (1106, 1097), (1101, 1101), (862, 1101), (857, 1097), (861, 1092), (856, 1088), (848, 1084)])
    zet_neer(g, H, [hv(X[2])], lambda q: voor_achter(q, lambda w: (hout_150(w, v, 16.2, 25), [bout(w, c, 1086, 8, 25) for c in (P5, P5+V5)])))
    spiegel_167(g, m, lambda q: (hout_150(q, box(369.2, 1335, 380.8, 1345), -2.4, 2.4), hout_150(q, box(369.2, 1345.2, 380.8, 1426), -1.2, 1.2), voor_achter(q, lambda w: raamlijst(w, (369.4, 1357, 380.6, 1414), [(0, 1), (1.4, 1), (2.2, .3)], 1.2))))


@blad(B_167, "Open veranda's", (-28, 10), 1562)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_1a, fig_1b, fig_2, fig_3, fig_4, fig_5, fig_5a, fig_5b): f(g)
