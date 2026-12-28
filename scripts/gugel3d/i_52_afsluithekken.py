"""Gugel, plaat V.17: afsluithekken (koorhekken)."""
from i_51_lambriseeringen import *

B_52 = '085L'; KOPER, BRONS = 23, 24


def om_52(g, weg, P, kern=1, **k):
    """Een lijst om een vrijstaand hek heen: de looplijn aan de voorkant, om het rechter eind en aan de achterkant weer terug. Binnenin zit een volle kern."""
    achter = [(x, -u) for x, u in weg[::-1]]; q = omtreklijn(P); d = max(2.4, .6-min(u for u, _ in q)); lijst_51(g, weg+achter, P, d+.6, vol=0, **k)
    if kern: v = Polygon([(x, -u) for x, u in weg+achter]).buffer(-d, join_style=2); v = v.union(translate(v, -d, 0)).intersection(box(weg[0][0], -99, 9e3, 99)); [plan(g, d, q[-1][1], q[0][1]) for d in delen(v)]


def bloem_52(k, x, y, r, n=6, top=2.6, draai=0):
    """Een open bloem in een veld klei."""
    [k.blad([(x+.2*r*math.cos(a), y+.2*r*math.sin(a)), (x+r*math.cos(a), y+r*math.sin(a))], 1.02*r*math.sin(math.pi/n)*1.7, top, .5, .5, .62) for a in (math.radians(draai)+2*math.pi*i/n for i in range(n))]; k.bol(x, y, .24*r, .24*r, top*1.25)


def ranken_52(g, vak, C, U, op=1, b=2.2, cel=.42, top=2.8, r=None, spiegel=None, knip=None, slag=1.3, blad=1., vol=0):
    """Een doorlopende rank in een fries: om elk middelpunt uit C = [x, ...] draait een krul met een bloem in het hart, om en om van onderen en van boven, met bladen in de hoeken. Met `spiegel` staat hetzelfde nog eens aan de andere kant van die as."""
    x0, y0, x1, y1 = vak; m, h = (y0+y1)/2, (y1-y0)/2-.4; k = Klei(vak, cel); k.beperk((knip or box(*vak)).buffer(-.5)); R = r or .88*h

    def rank(X):
        for i, c in enumerate(C):
            e = op*(-1)**i; v = C[i-1] if i else 2*c-C[1] if len(C) > 1 else c-2.4*R; q = lambda a, f: (X(c-R*f*math.cos(math.radians(a))), m+e*R*f*math.sin(math.radians(a))); P = [(X(v+.75*R), m-e*.66*R), (X((v+c)/2), m-e*.05*R)] if c-v > 2.1*R else []
            P += [q(20+360*slag*t, 1-.62*t**1.1) for t in (j/20 for j in range(1, 21))]; k.streng(vloei(P, 5), b, top, .5, b*.5); n = q(20+360*slag, .38)
            w = 1.06*(c-v)/2/R
            for a0, f0, a1, f1, d in ((96, 1, 52, 1.42, .6), (64, 1, 30, 1.5, .56), (128, 1, 146, 1.42, .6), (176, 1, 158, 1.5, .56), (196, .98, 212, 1.46, .6), (232, .94, 216, 1.34, .46), (262, .9, 318, 1.44, .6), (292, .86, 334, 1.3, .5), (110, .96, 150, .62, .56), (142, .95, 182, .58, .52), (176, .94, 214, .6, .52), (210, .92, 248, .56, .5), (244, .9, 286, .52, .46), (76, .96, 112, .6, .52), (44, .94, 78, .58, .46)):
                P = [q(a0, f0), q(a0+(a1-a0)*.5, f0+(f1-f0)*.42), q(a1, f1)]; k.blad(vloei(P, 6), d*R*blad, top, .4, .9, .45, .36, 3)
            if w > 1.25:
                for s in (1, -1): z = lambda x, y: (X((v+c)/2+x*R), m-e*.05*R+s*y*R); [k.blad(vloei([z(x, 0), z(x+o*.16, .42), z(x+o*.42, .96)], 6), .5*R*blad, top, .4, .9, .45, .36, 3) for x, o in ((.1, 1), (-.1, -1), (.42, 1), (-.42, -1))]
            bloem_52(k, *n, .33*R, 6, top*1.1, 15*i)
    rank(lambda x: x); spiegel is not None and rank(lambda x: 2*spiegel-x); vol and k.vorm(box(*vak).buffer(-.6), .5, .4); k.klaar(g, U, N, .36, None, 1, 6, 1)


# --- Fig. 1: het hek van de St.-Salvatorkerk te Brugge, 1628 -------------------------------
X_1 = 70.2
BALUSTER_1 = [(9.8, 416.3), (9.8, 418.4), [(9, 418.6), (7, 420.6), (4.6, 422.6)], (4.1, 423), (4.1, 430.4), ('t', 430.8, 433.6, 6.6), (5.2, 434), [(5.2, 434), (6.4, 446), (8, 458), (9.3, 468.6)], ('t', 469, 472.6, 11.4), [(9.2, 473), (8.6, 476), (7, 479.4), (5.6, 481)], ('t', 481.6, 483.6, 6.9), (5.2, 484.4), (5.2, 488), (6, 488.6), [(6, 488.6), (9.2, 490.6), (9.6, 492.6), (8.4, 495), (5.8, 497)], (4.8, 498.4), [(5.6, 500), (9, 503), (11, 508.4)], ('t', 509, 510.4, 12), ('t', 512, 513.6, 12), [(10, 515), (7.6, 517.4)], (7, 518), (7, 521.6), ('t', 522.4, 525.2, 9.2),
              (7, 526), (6.2, 543.4), ('t', 544.2, 547.6, 8.2), (6.4, 548.4), (5.6, 566.6), ('t', 567.2, 570, 7.4), (5.6, 570.6), (4.4, 591), ('t', 592.2, 595, 5.8), [(4.6, 595.6), (4.8, 599), (6.2, 602)], ('t', 602.5, 605.5, 7), (5, 607), (5, 609), ('t', 609.4, 612.4, 6), (4.4, 613.6), [(4.4, 613.6), (7, 616), (9.8, 618.6), (11, 622), (11.2, 624.6)], ('t', 625, 627, 12.4), (11.4, 628.6), ('t', 629, 630.8, 12), [(11, 632), (9, 640), (6, 648), (3.8, 656)], ('t', 657, 659, 4.4), (3.4, 660), ('t', 661, 664, 5.2), [(5.4, 666), (7.6, 667), (9.6, 668)], ('t', 668.6, 670, 11), (10, 671), (10, 673)]
VOETSTUK_1 = [(15, 672.8), (15, 676), [(14.6, 676.4), (11.4, 677.4), (9.6, 679)], (9, 679.6), (9, 686), (11, 686.2), (11, 688.8), (9, 689), (9, 717.6), (10.6, 718), (10.6, 719.6), [(10.8, 719.8), (12.4, 721.4), (15, 722)], (16.4, 722), (16.4, 725.6), (14.6, 726), (14.6, 729)]
KAARS_1 = [(.6, 78), (3.5, 113.6), (3.5, 114.2), (22.9, 114.2), (22.9, 115.5), [(22.9, 115.5), (20, 116.6), (17, 118), (12, 122), (7, 124.4), (5.5, 125)], (4.4, 126.6), ('t', 127, 128.8, 5.7), (4.6, 129.4), (4.6, 131.4), [(4.8, 131.8), (5.6, 133), (9, 137), (11, 139.4)], (12.7, 139.5), (12.7, 143.5), [(10.8, 143.6), (10.6, 145), (10, 150), (7.4, 156), (4, 160.6)], ('t', 161, 163, 6), (4, 163.6), (4, 166.6), [(4.4, 167), (6.4, 168), (8.6, 170), (10.6, 171.4)], (10.6, 174), (17, 174), (17, 176.6), [(17, 176.6), (12, 179.5), (10, 181)]]


@van(HOUT)
def hout_1(g):
    X = 312.4; u = 11; om_52(g, [(X_1, u), (X, u)], [(48.6, 261), (48.6, 263.4), [(45, 265), (40.6, 268), (37.6, 271.4), (34, 275.4)], (33.6, 277.5), (32, 279), (32, 285), (23.6, 285.4), [(21.6, 287), (18, 289.4), (14.6, 291)], (13.2, 292.4), (13.2, 293.8), (5, 293.8), (5, 303.4), (4.6, 303.6), (4.6, 305.6), [(3.4, 306.6), (1, 309)], (0, 311), (0, 342)])
    for s in (1, -1):
        w = [(X_1+.3, u), (X, u)] if s > 0 else [(X, -u), (X_1+.3, -u)]; tanden_51(g, w, 294, 303, 9.06, 5.6, 5, .55)
    tanden_51(g, [(X, u), (X, -u)], 294, 303, 8.6, 5.6, 5, .55); g.vlak((X_1, 250, 313, 261.4), 14, 14)
    g.vlak((290, 367, 313.6, 382), 5, 5); om_52(g, [(X_1, u), (X, u)], [(1, 341), (1, 341.8), (4, 342), (4, 343.6), (6.6, 344.4), (6.6, 346.8), [(5, 347), (2, 347.6), (.6, 348.4)], (.6, 359), (0, 359.2), (0, 368), (-3, 368.2), (-3, 373.6), ('t', 374, 380, -3.4), (-5, 380.2), (-5, 382)])
    C = [101.2, 162.3, 223.4, 283.3]; y = 413.4; v = box(X_1, 380, 313.4, 416.4)
    for c in C: v = v.difference(poort(c-21.7, c+21.7, 420, y))
    v = v.difference(box(305, y, 313.4, 420))

    def helft():
        glad(g, lambda: [g.vlak(d, 5, -.2) for d in stukken_(v)])
        for c in C: weg = [(c+21.7, 416.4), *cirkelboog(c, y, 21.7, 0, 180, stap=4), (c-21.7, 416.4)]; g.lijst(weg[::-1], [(0, 0), (0, 1), (1.9, 1), (2.3, .3), (3.3, .3), (3.9, 1.9), (5.6, 1.9), (5.9, 0)], 5, 0, N, 3)
        for c in C: gedraaid_kn(g, c, 383.4, 2.1, 5)
        for c in (131.7, 192.8, 253.4): zwik_1(g, c, 1)
        zwik_1(g, 70.6, 0); zwik_1(g, 312.6, 2); ranken_52(g, (X_1, 312.4, 312, 340.6), [67+41*i for i in range(7)], u-.1, 1, 2.4, .4, 3.6)
    tweezijdig(g, 0, helft)
    # de console tegen de pijler en de onderregel
    g.vlak([(304.4, 416.2), (313.4, 416.2), (313.4, 424.6), (310.4, 424.6), [308.6, 422.6], [306, 420], [304.4, 418.4]], 6, 6); g.vlak((310.4, 424.6, 313.4, 729), 5, 5)
    om_52(g, [(X_1, 22), (323.6, 22)], [(-3.6, 728.8), (-3.6, 732.6), [(-3.4, 732.8), (-2.6, 734), (-.4, 736.4), (1, 738)], (1, 740.4)])


def gedraaid_kn(g, x, y, r, uit): g.knop(x, y, r, 'k1.4+1.4 r.7', uit)


def zwik_1(g, c, kant):
    """Het snijwerk in de zwik boven een baluster: een roos met bladen en een knopje eronder; kant 0 is alleen de rechter helft, 2 alleen de linker."""
    k = Klei((c-24, 380.8, c+24, 414), .4); v = box(c-23.4, 381.2, c+23.4, 412).difference(unary_union([Point(c+s*30.5, 413.4).buffer(28, quad_segs=24) for s in (1, -1)])).difference(unary_union([Point(c+s*30.5, 383.4).buffer(3) for s in (1, -1)])); v = v.intersection(box(c if kant == 0 else c-24, 0, c if kant == 2 else c+24, 999)); k.beperk(v.buffer(-.35))
    for s in (1, -1): k.blad([(c+s*5, 388.4), (c+s*11, 385), (c+s*22, 383.2)], 5.4, 2.6, .4, .6, .4, .34, 4); k.blad([(c+s*5.4, 391), (c+s*9.6, 391.4), (c+s*13.6, 389)], 4, 2.6, .4, .5, .45, .34, 3); k.blad([(c+s*2, 385.4), (c+s*6, 382.4)], 3.4, 2.4, .4, .5); k.blad([(c+s*3, 395), (c+s*5, 397.4), (c+s*4.4, 401)], 3.4, 2.6, .4, .5, .45, .34, 3); k.blad([(c, 399), (c+s*3, 402), (c+s*2.4, 406)], 3, 2.6, .4, .5, .45, .34, 3)
    bloem_52(k, c, 390.6, 5.4, 6, 2.8, 30); k.blad([(c, 397), (c, 411)], 3.2, 2.8, .4, .6); k.klaar(g, 4.9, N, .36, None, 1, 6, 1); 0 < kant < 2 and bol(g, c, 412, 1.7, 1.9, hoog=2.2, uit=5)


def stander_1(c, dy, soort):
    """De opengewerkte plaat onder een kandelaar, met de as op c: een middenstijl met een ring en aan elke kant grote en kleine krullen."""
    P = lambda *q: [(x-130.9, y) for x, y in q]; oog = lambda x, y, r: Point(x-130.9, y).buffer(r, quad_segs=12)
    D = [band_(P((82.6, 240.6), (80.4, 238), (77.4, 240.4), (79, 245.4), (84.6, 245.8), (89.8, 240), (91, 228), (88.4, 216), (86.4, 205), (88.8, 194), (94, 186.4), (104, 180.6), (113.6, 180.4), (119.6, 186), (119.4, 194), (113, 197.6), (107.4, 193.6), (108.4, 188), (112.4, 187.6)), (3, 4.4, 5.4, 5.6, 5.4, 5.6, 6, 8.4, 9.6, 11.6, 10.6, 8, 7.6, 6.6, 5.4, 5, 4, 3, 2.2)), oog(111.8, 189.4, 2.3), oog(81.6, 241.2, 2.6), oog(93, 196.6, 6),
         band_(P((89, 213), (94, 219.6), (102, 221.4), (108.8, 216), (109, 208.6), (103, 205.6), (98.2, 209.4), (99.2, 214), (103, 213.6)), (4, 5, 6, 6, 5, 4, 3.4, 2.6, 2.2)), oog(102, 211.6, 2.3), oog(108.4, 203, 3.4), oog(111.6, 201, 2)]
    if soort: D += [box(220.2-252.4, 222, 225.8-252.4, 249.4), band_([(x-252.4, y-1.6) for x, y in ((224, 236), (229, 232.4), (235, 232), (238.8, 236), (238, 241.4), (233.6, 242.6), (231.4, 239), (234, 236.6))], (4, 4.4, 5, 5.2, 5, 4.2, 3.2, 2.6)), Point(234.8-252.4, 237.8).buffer(2.4), box(232.6-252.4, 240, 237-252.4, 249.4)]
    else: D += [band_(P((104, 250), (111.4, 244.6), (114, 238), (111.6, 231.4), (105.4, 228.6), (100, 231.6), (100, 236.4), (103.6, 237.6)), (9, 8, 6.6, 6, 5, 4, 3.2, 2.6)), oog(102.8, 235, 2.2)]
    D += [box(-58, 248.4-dy, 58, 254), Polygon([(0, 180), (-4.8, 180), (-4.8, 198), (-7.5, 198), (-7.5, 232.5), (-4.8, 232.5), (-4.8, 243), (-7.5, 243), (-7.5, 249.4), (0, 249.4)]), Point(0, 215).buffer(13, quad_segs=20).intersection(box(-20, 190, 0, 240)), box(-21, 212.6, -11, 216.6)]
    h = unary_union([d.buffer(0) for d in D]); q = unary_union([h, schaal(h, -1, 1, origin=(0, 0))]).buffer(.3).buffer(-.8).buffer(.5); q = q.difference(unary_union([Point(0, 215).buffer(7.2, quad_segs=16), Point(0, 245.6).buffer(1.9), Point(0, 187).buffer(1.9), Point(-38.4, 196.4).buffer(2.2), Point(38.4, 196.4).buffer(2.2)])).intersection(box(-70, 100, 70, 249.4-dy)); return translate(max(delen(q), key=lambda d: d.area), c, dy)


@van(KOPER)
def koper_1(g):
    for c in (131.3, 192.8, 253): gedraaid(g, c, 0, BALUSTER_1); vierkant_(g, c, 0, VOETSTUK_1)
    gedraaid(g, 70.4, 0, BALUSTER_1, (0, 0, 2)); half = [(r, y) for r, y in omtreklijn(VOETSTUK_1)]; omtrek(g, X_1, 79.4, -9, 9, [(r-9, y) for r, y in half], 0, 1)
    for i, (c, dy, a, b) in enumerate(((130.5, 0, 72.5, 190), (252, 1.7, 193.5, 310))):
        gedraaid(g, c, 0, KAARS_1, None, dy); q = stander_1(c+.4, dy, i); glad(g, lambda: [plaatje(g, d, 4.4, 0, N) for d in stukken_(q)]); lijstje_5(g, q, .8, .5, 2.2); g.vlak((a, 248.4, b, 253.2), 6, 6)


@recht(0)
def fig_1(g):
    koper_1(g); hout_1(g); om_52(g, [(X_1, 22), (323.6, 22)], [(3.4, 740.4), (3.4, 748.6), (2.6, 750), (0, 750), (0, 752)]); R = [751, 767, 788, 803.6, 831, 849.6, 876]
    for i, (a, b) in enumerate(zip(R, R[1:])):
        X = [X_1, *((95.4, 145.4, 198, 250, 298.4) if i % 2 else (117.4, 168.6, 222.8, 277)), 323.6]; g.vlak((X_1, a, 323.2, b), 19.4, 19.4)
        for p, q in zip(X, X[1:]): g.vlak((p+(.7 if p > X_1 else 0), a+.7, q-(.7 if q < 323 else 0), b-.7), 22, 22)
    g.vlak((X_1, 876, 326.6, 927), 22.8, 22.8); [g.vlak((p+(.7 if p > X_1 else 0), 876.4, q-(.7 if q < 326 else 0), 927), 25.4, 25.4) for p, q in zip((X_1, 169, 276), (169, 276, 327))]
    # de pijler waar het hek tegenaan staat
    V = [(313.5, 46), (313.5, 11), (318, 11), (318, 7), (323, 7), *[(323+8.6*math.sin(t), 7-8.6*(1-math.cos(t))*.9) for t in (math.pi/2*i/9 for i in range(1, 10))], *[(337.7-6.1*math.cos(t), -.7-6.1*math.sin(t)) for t in (math.pi*i/20 for i in range(21))], (343.8, 2.6), (360.4, 2.6), (360.4, 46)]
    Y = [138, 228, 314, 380, 472.6, 561, 641, 720.6, 789, 876, 927]; plan(g, Polygon(V).buffer(-2.2, join_style=2), 927, 138); [plan(g, V, b-(.7 if b < 927 else 0), a+(.7 if a > 138 else 0)) for a, b in zip(Y, Y[1:])]


# --- Fig. 2: een hek in de hoofdkerk te Evreux -------------------------------------------
X_2 = 364.4


def strook_2(g, c, x0, x1):
    """De lange gesneden strook van een pilaster: om en om een gevleugeld blad, een ring, een vaasje en een kopje op een steel."""
    k = Klei((x0, 485, x1, 697), .36); Y = 487
    for i in range(12):
        y = Y+17.4*i; [k.blad(vloei([(c+s*x, y+t) for x, t in q], 6), w, 2.4, .4, .7, .45, .34, 3) for s in (1, -1) for q, w in ((((.6, 8), (3.4, 5.4), (4, 1)), 3.4), (((.6, 9), (3.6, 11), (3.8, 15)), 3.4))]; k.bol(c, y+8.4, 1.7, 1.7, 3); k.streng([(c, y), (c, y+16)], .9, 1.8, .3); k.streng(vloei([(c+3*math.sin(t), y+17.1-3*math.cos(t)) for t in (2*math.pi*j/12 for j in range(13))], 2), .9, 2, .3)
        if i % 3 == 1: k.vorm(Polygon([(c-3.4, y+1), (c+3.4, y+1), (c+1, y+5), (c+1.8, y+7), (c-1.8, y+7), (c-1, y+5)]), 3, 1.2)
        if i % 3 == 2: k.bol(c, y+3.4, 2.4, 3, 3.6); k.streng([(c-4, y+.6), (c+4, y+.6)], 1.2, 2.6, .4)
    k.klaar(g, 1.7, N, .34, None, 1, 6, 1)


def weg_2(a, u=3., r=0., x1=469):
    """De looplijn van fig. 2: naar voren om de pilasters; a is de breedte die een lijst er links en rechts naast uitsteekt."""
    return [(X_2, r+u), (372.8+a, r+u), (372.8+a, r), (447-a, r), (447-a, r+u), (x1, r+u), (x1, r-14)]


ZUIL_2 = [(6.9, 500), (6.9, 501.2), [(6.6, 501.4), (5.6, 502.6), (5, 504.6)], ('t', 505, 507.6, 5.8), (3.4, 508), (3.4, 512.6), ('t', 513, 515.6, 5), (4.6, 516), (4.6, 517.4)]
ZUILEN_2 = [('t', 551, 553.4, 7.5), [(5.6, 554), (6.4, 562), (6.6, 570), (6.2, 573), (5, 575.4)], ('t', 576, 580.6, 5.8), (3.6, 581.4), (3.6, 584), [(4, 584.4), (6, 585.8), (7, 587.6), (6.4, 589.6), (5, 591)], [(5.4, 592), (7.4, 595.6)], (7.4, 598.4), (6.2, 598.8), (6.2, 606.4), ('t', 607.6, 610.4, 7.2), ('t', 610.8, 613.6, 6.8), (5, 614), (5, 616), ('t', 616.6, 619.4, 6.4), (5.4, 620)]


def paneel_2(g, v, L, U, diep=1., vloer=1):
    """Een rand op het vlak U; bij het paneel van de rechter pilaster hoort ook het halve paneel van de linker, die op de plaat is afgesneden."""
    rand_(g, v, L, U, 1, N, 1.2+max(0, -L[-1][1])); k = 455.5-X_2
    if v[0] < 455 < v[2]: knip_rand(g, (v[0]-k, v[1], v[2]-k, v[3]), L, U, box(X_2, 0, 999, 2e3), N, 1.2+max(0, -L[-1][1]))


def arabesken_2(g, U, b, y0, y1, M):
    """Hetzelfde kandelaberornament op de rechter en op de halve linker pilaster."""
    arabesk_51(g, 456.3, U, b, y0, y1, M, .32, 3); arabesk_51(g, X_2+.8, U, b, y0, y1, M, .32, 3, None, X_2)


def vleugels_2(g, c, y, l, u):
    """Twee vleugels onder een kopje, elk van vier veren."""
    k = Klei((c-l-1, y-.5*l, c+l+1, y+.6*l), .32)
    for s in (1, -1): [k.blad(vloei([(c+s*.2*l, y+.06*l*i), (c+s*.55*l, y-.2*l+.16*l*i), (c+s*l*(1-.12*i), y-.16*l+.2*l*i)], 5), .22*l, 2.8, .4, .5, .6) for i in range(4)]
    k.klaar(g, u, N, .32, None, 1, 6, 1)


def bloem_2(g, c, y, u):
    """De bloem in de ruit van het voetpaneel, met takjes in de punten en in de hoeken van het paneel."""
    k = Klei((c-24.4, y-13.6, c+24.4, y+13.6), .38); bloem_52(k, c, y, 6.6, 8, 3.2)
    for s in (1, -1):
        k.blad([(c+s*7, y), (c+s*16.6, y)], 5, 2.6, .4, .7, .45, .34, 3)
        for e in (1, -1): f = lambda *q: vloei([(c+s*a, y+e*b) for a, b in q], 6); k.blad(f((22.6, 12), (17, 11.4), (11.6, 12.4)), 4, 2.4, .4, .7, .45, .34, 3); k.blad(f((23, 12), (22.8, 8), (23.4, 3.4)), 3, 2.2, .4, .6, .45, .34, 3)
    k.klaar(g, u, N, .34, None, 1, 6, 1)


def nis_2(g):
    """De nis met de schelp in het onderpaneel, met de roosjes in de hoeken en de gesneden pilaster ernaast."""
    c = 410; y = 784.6;
    v = box(377, 753, 443.4, 850.6).difference(Polygon(segment_2(c, 25.4, y, 850.6))); glad(g, lambda: [g.vlak(d, 2.4, 1) for d in stukken_(v)])
    [g.lijst([(c-r, y), *cirkelboog(c, y, r, 180, 0, stap=5)[1:-1], (c+r, y)], L, 2.3, 0, N, 1.6) for r, L in ((25.4, [(0, 0), (0, .8), (1.4, .8), (1.8, .2), (3.8, .2), (4.2, 1.2), (5.8, 1.2), (6.2, 0)]),)]
    for s in (1, -1):
        g.vlak(tuple(sorted((c+s*25.4, c+s*31.6)))[:1]+(800, tuple(sorted((c+s*25.4, c+s*31.6)))[1], 850.6), 3, 2); lijst_51(g, sorted([(c+s*24.6, 2.4), (c+s*32.6, 2.4)]), [(2.6, 784.4), (2.6, 787), [(2.2, 787.6), (1.4, 790), (.6, 791)], (.6, 797), ('t', 797.4, 800, 1.4), (.4, 800.4)], vol=0); a, b = sorted((c+s*27, c+s*30)); rand_(g, (a, 803, b, 848), [(0, 0), (0, .4), (.5, .4), (.7, -.6)], 3, 1, N, 1.2)
        k = Klei((min(c+s*14, c+s*33.4), 753.6, max(c+s*14, c+s*33.4), 782), .38); k.beperk(box(c-33, 754, c+33, 782).difference(Point(c, y).buffer(32.4, quad_segs=24))); X = c+s*27; bloem_52(k, X, 759.4, 5, 8, 2.8); k.streng([(X+5.4*math.cos(t), 759.4+5.4*math.sin(t)) for t in (2*math.pi*i/20 for i in range(21))], .9, 1.8, .3); k.blad(vloei([(c+s*21, 758), (c+s*17, 755.4), (c+s*12, 754.4)], 6), 3.4, 2, .4); k.blad(vloei([(c+s*30.6, 765.4), (c+s*32, 770), (c+s*32.2, 777)], 6), 3, 2, .4); k.klaar(g, 2.3, N, .34, None, 1, 6, 1)
    # de schelp en het gegroefde veld
    k = Klei((c-24.8, 759.4, c+24.8, 786), .4); m = 785.4
    for i in range(9):
        a = math.radians(-84+21*i); k.blad([(c+4*math.sin(a), m-4*math.cos(a)), (c+24.6*math.sin(a), m-24.6*math.cos(a))], 8.6, 3.4, .4, 0, .82); k.groef([(c+8*math.sin(a), m-8*math.cos(a)), (c+22*math.sin(a), m-22*math.cos(a))], 3, 1.6)
    k.klaar(g, -.1, N, .34, None, 1, 6, 1); kop(g, c, 783, 9.6, 1.2, 'krul'); vleugels_2(g, c, 788.4, 14, .6)
    g.vlak((c-17, 795.6, c+17, 797.4), 1.2, 1); groef_51(g, c-16.4, c+16.4, 797, 849.6, 1.4, 7, 1.2, 800, 851, 1.2, .72); g.vlak((c-25.4, 849, c+25.4, 851), 1.6, 1)
    # de pilaster
    paneel_2(g, (449.4, 757, 463.4, 845), [(0, 0), (0, .5), (1.2, .5), (1.6, -.4), (2.4, -1)], 3, 2.); arabesken_2(g, 2.9, 5, 759.6, 842.4, [('kelk', 842, 7, 3.4), ('blad', 836, 9, 5), ('krul', 830, 9, 4.8), ('hang', 823, 8, 5), ('peer', 817, 8, 3.8), ('blad', 812, 8, 5), ('bal', 803, 5, 2.6), ('waaier', 799, 9, 5), ('krul', 792, 9, 4.8), ('hang', 784, 8, 5), ('blad', 780, 8, 5), ('kop', 773, 9, 5), ('hang', 767, 7, 4.8)])


def segment_2(c, r, y, onder): return [(c+r, onder), *cirkelboog(c, y, r, 0, 180, stap=5), (c-r, onder)]


def zuiltje_2(g, c, half=0):
    h = (0, 0, half) if half else None; u = -5; kn = (lambda v: v) if not half else (lambda v: g.vorm(v).intersection(box(c, 0, c+99, 2e3) if half == 2 else box(c-99, 0, c, 2e3)))
    gedraaid(g, c, u, ZUIL_2, h); schacht_(g, c, 550.6, 517.4, 5.3, 4.6, u, 12, .12, .24, 548.6, 520, half, 0); gedraaid(g, c, u, ZUILEN_2, h)
    r = 5.6; p = 2.4; P = [(c-r, 5-p), (c-r, 5+p), (c-p, 5+r), (c+p, 5+r), (c+r, 5+p), (c+r, 5-p), (c+p, 5-r), (c-p, 5-r)]; plan(g, kn(P), 698.6, 619.6)
    def zij():
        for v in ([(c-2, 621.4), (c+2, 621.4), (c, 632)], [(c, 650), (c+2, 660), (c, 670), (c-2, 660)], [(c, 687), (c+2, 697.6), (c-2, 697.6)]): v = kn(v); v.area > 1 and rand_(g, v, [(0, 0), (0, .5), (.5, .5), (.5, 0)], u+r-.1, 1) if half else rand_(g, v, [(0, 0), (0, .5), (.5, .5), (.5, 0)], u+r-.1, 1)
    zij(); gedraaid(g, c, u, [(6, 698.6), ('t', 699, 703.6, 6.8), (6, 704), (7, 705), (7, 706)], h); g.vlak(kn((c-7.4, 705.8, c+7.4, 711)), u+7.4, 7.4-u)


def links_2(g, doe):
    """Wat op de rechter pilaster staat, nog eens op de linker; die is op de plaat halverwege afgesneden, dus alles wat links van de snede valt vervalt."""
    i = len(g.b.d); doe(); d = g.b.d[i:]; del g.b.d[i:]; k = 455.5-X_2
    def rechts(e):
        if isinstance(e, dict): return None
        m, s = e[0], e[1]
        if s == 0 and isinstance(e[4], list):
            p = Polygon(list(zip(e[4][::2], e[4][1::2]))).buffer(0).intersection(box(455.5, -9e3, 9e3, 9e3)); return [[*e[:4], [round(v, 2) for c in list(q.exterior.coords)[:-1] for v in c], *e[5:]] for q in delen(p) if q.area > .3] if e[4] else None
        if s == 1: return [[m, 1, max(e[2], 455.5), *e[3:]]] if e[3] > 455.6 else None
        if s == 6: return [[*e[:5], 0, 0, 2]]
        if s == 9: return [e] if e[2] > 455.6 else None
        if s in (4, 11): return [e] if min(e[2][::2]) > 455.6 else None
        return None
    for e in d:
        for f in rechts(e) or []: g.b.d.append({'g': [f], 'm': [1, 0, 0, -k, 0, 1, 0, 0, 0, 0, 1, 0]})


@recht(0, HOUT)
def fig_2(g):
    kn = box(X_2, 0, 469, 2e3); D = 14; vol = lambda y0, y1, d=D: (g.vlak((X_2, y0, 469, y1), 0, d), g.vlak((X_2, y0, 372.8, y1), 3, 2), g.vlak((447, y0, 469, y1), 3, 2))
    vol(304.6, 482)
    lijst_51(g, weg_2(0), [(15, 304.6), (15, 307.8), [(14.6, 308), (13, 309), (11, 311.6)], (10, 312), (10, 313.6), [(9, 314), (7, 317.6), (6, 321)], (5.6, 321.4), (5.6, 323), [(5, 323.6), (3, 326), (0, 328)], (0, 329.4)]); eieren_51(g, weg_2(0), 314.2, 320.8, 5.2, 7.2, 1.8, 0)
    # het fries met de vruchtenschaal
    k = Klei((375, 329.6, 445, 355), .36); c = 409.9; [k.bol(c+x, y, r, r, 3.4) for x, y, r in ((-6, 338.6, 2.6), (-2, 337, 3), (2.6, 337.2, 2.8), (6.6, 339, 2.4), (0, 333.8, 2.4), (4, 334.4, 1.8), (-4, 334, 1.8))]
    k.vorm(Polygon([(c-12.6, 341.4), (c+12.6, 341.4), *vloei([(c+12, 343), (c+8, 348), (c+3, 350)], 5), (c+4, 353), (c-4, 353), *vloei([(c-3, 350), (c-8, 348), (c-12, 343)], 5)]).buffer(0), 3.4, 2); [k.groef([(c+x, 343.6), (c+.5*x, 349)], 1.2, 1) for x in (-8, -4, 0, 4, 8)]
    for s in (1, -1):
        f = lambda *q: vloei([(c+s*x, y) for x, y in q], 6); k.streng(f((11, 349), (17, 351.6), (23, 348), (24.6, 341), (20.6, 337), (16.6, 340), (18, 344)), 2, 2.8, .4, 1); k.bol(c+s*19.4, 341.6, 1.8, 1.8, 3.4)
        [k.blad(f(*q), w, 3, .4, .8, .45, .34, 3) for q, w in ((((23, 348), (29, 350), (33.6, 346)), 5), (((25, 342), (30, 340), (33, 334)), 5), (((22, 337.6), (24, 333.4), (29, 331.6)), 4.4), (((17, 351), (22, 353.6), (28, 353.4)), 4), (((12, 349), (13, 343), (15, 337), (13, 332)), 4), (((26, 345), (31, 344), (34, 341)), 3.6))]
    k.klaar(g, -.1, N, .34, None, 1, 6, 1)
    paneel_2(g, (447.8, 330, 463.7, 353.4), [(0, 0), (0, .5), (1.4, .5), (1.8, -.6), (2.8, -1.6)], 3); [gedraaid(g, x, 1.6, [(2, 332.6), (3.4, 334), (1.4, 336.6), (2, 338.6), (3.6, 342), (1.6, 345.6), (1.4, 346.4), (3.6, 349.6), (3.6, 351)], h) for x, h in ((455.7, None), (X_2, (0, 0, 2)))]
    lijst_51(g, weg_2(0), [(4.6, 355.8), (4.6, 358.6), [(4.4, 359), (4, 360), (2.6, 361.6), (1.5, 363)], (1, 363.6), (1, 364.8), (0, 365), (0, 366.2)])
    # kapitelen van de kleine pilasters
    def kap(c):
        g.vlak([(c-8.4, 371), (c+8.4, 371), (c+7.4, 391), (c-7.4, 391)], 3.6, 2); balk(g, c-10.6, c+10.6, [(6.6, 367), (6.6, 369), (5.6, 369.6), (4.8, 371.4), (2, 371.4), (2, 367)])
        for s in (1, -1): krul(g, c+s*7.6, 375.6, 3.4, s, 90, 1.5, .28, [(c+s*1.6, 377), (c+s*4, 372.8)], 3.8); bloemblad(g, c+s*6, 390, 11, 5.4, s*14, 2.4, 3.6, .6); bloemblad(g, c+s*3, 383, 7, 3.6, s*30, 1.6, 4, .6)
        bloemblad(g, c, 390, 12.6, 6, 0, 2.6, 4, .6); bloemknop(g, c, 370.6, 3, 6, 5.6)
    kap(455.5); links_2(g, lambda: kap(455.5)); [lijst_51(g, w, [(1, 390.4), ('t', 390.8, 393.6, 1.8), (.4, 394), (.4, 395)], vol=0) for w in ([(447, 0), (447, 3), (469, 3), (469, -12)], [(X_2, 3), (372.8, 3), (372.8, 0)])]
    # het bovenpaneel met de spitsboog
    c = 410.2; b = lambda R, m=78.8: [(c+s*(-m+R*math.cos(t)), 449-R*math.sin(t)) for s in (1, -1) for t in ([i/24*math.acos(m/R) for i in range(25)] if s > 0 else [i/24*math.acos(m/R) for i in range(24, -1, -1)])]; bu, bi = Polygon(b(113)).buffer(0), Polygon(b(105)).buffer(0); V = box(376, 368, 444.4, 449)
    glad(g, lambda: [g.vlak(d, 1.6, 1) for d in stukken_(bu.difference(bi).intersection(V))]); [lijstje_5(g, Polygon(b(R)).buffer(0).intersection(V), .9, h, 1.6) for R, h in ((113, 1.1), (109.4, .7), (106.4, 1))]
    for s in (1, -1):
        k = Klei((min(c+s*10, c+s*34.6), 367.6, max(c+s*10, c+s*34.6), 412), .4); k.beperk(box(c-34.2, 368, c+34.2, 412).difference(bu.buffer(1)).buffer(-.3)); X = c+s*25.4; bloem_52(k, X, 379, 8.6, 8, 3); k.streng([(X+8.8*math.cos(t), 379+8.8*math.sin(t)) for t in (2*math.pi*i/24 for i in range(25))], 1.2, 2, .4)
        [k.blad(vloei([(c+s*x, y) for x, y in q], 6), w, 2.4, .4, .7, .45, .34, 3) for q, w in ((((31, 389), (33, 395), (31.4, 403)), 4), (((26, 389), (28, 394), (30.6, 398)), 4), (((33, 397), (33.4, 404), (32.6, 411)), 2.6), (((17, 376), (13, 372.6), (8, 370)), 4), (((17, 383), (18.6, 388), (23, 391)), 3.4))]; k.klaar(g, -.1, N, .36, None, 1, 6, 1)
    k = Klei((c-28, 380, c+28, 449), .4); k.beperk(bi.buffer(-.8).intersection(box(0, 0, 999, 448.6))); k.streng([(c, 421), (c, 447)], 2.4, 3, .4)
    k.vorm(Polygon([(c-17, 411.4), (c+17, 411.4), (c+17, 413.4), *vloei([(c+15, 414), (c+11, 419), (c+3, 422)], 5), (c+3.4, 425), (c-3.4, 425), *vloei([(c-3, 422), (c-11, 419), (c-15, 414)], 5)]).buffer(0), 3.8, 2); [k.groef([(c+x, 414.4), (c+.5*x, 421)], 1.4, 1) for x in (-10, -5, 0, 5, 10)]; [k.bol(c+x, y, 2.6, 2.6, 3.4) for x, y in ((-9, 409.4), (-4.6, 408.4), (0, 407.6), (4.6, 408.4), (9, 409.4))]
    for s in (1, -1):
        f = lambda *q: vloei([(c+s*x, y) for x, y in q], 6); rank_51(k, [(c+s*x, y) for x, y in ((1, 446), (8, 446.4), (16, 443.4), (20.6, 436), (17, 429), (10.6, 429), (8.4, 435), (12.6, 438))], 2.4, 3, [(.12, 6, s, 5), (.3, 7, s, 6), (.45, 7, s, 6), (.6, 6, s, 5), (.4, 6, -s, 4.4), (.24, 6, -s, 4)], 2.4)
        [k.blad(f(*q), w, 3, .4, .8, .45, .34, 3) for q, w in ((((1.4, 440), (5, 433), (4.6, 427)), 5), (((20, 430), (22, 424), (18.6, 419)), 5), (((3, 405.6), (8, 404), (12, 399)), 4.4), (((14, 410), (17, 405), (14.6, 399.6)), 4.4), (((2.6, 397.6), (7, 398.6), (10, 394.6)), 4))]
    k.klaar(g, -.1, N, .36, None, 1, 6, 1); kop(g, c, 391, 9, .6, 'golf'); vleugels_2(g, c, 395.4, 13, -.1)
    # de kleine pilaster ernaast
    paneel_2(g, (447, 395, 463.6, 448), [(0, 0), (0, .5), (1.6, .5), (2, -.4), (3.2, -1.2)], 3); arabesken_2(g, 1.7, 5, 397.6, 445.6, [('kelk', 445, 6, 3.2), ('blad', 440, 8, 5), ('krul', 436, 8, 4.6), ('peer', 429, 7, 3.8), ('hang', 424, 8, 5), ('bal', 419, 4, 2), ('waaier', 415, 9, 5), ('blad', 407, 8, 5), ('hang', 405, 7, 4.6)])
    lijst_51(g, weg_2(0), [(4.5, 448.6), (4.5, 450.5), [(4, 452), (2.6, 454)], (2, 454.5), (2, 456.6), [(1.8, 457), (1.2, 458), (.6, 460)], (0, 460.2), (0, 461.4)]); g.vlak((447.6, 461.6, 464, 471.4), 4.4, 2, N, [(451, 463.8, 461, 468.8)]); g.vlak((451, 463.8, 461, 468.8), 3.4, 1); g.vlak((X_2, 461.6, 372.6, 471.4), 4.4, 2, N, [(X_2-1, 463.8, 370, 468.8)])
    lijst_51(g, weg_2(0), [(4, 472.2), (4, 474.4), [(3.6, 475.6), (1.4, 478)], (1, 478.6), (1, 482.2)])
    # de galerij
    for d in (0,):
        v = box(377, 482, 443.4, 500.4)
        for q in (388.4, 409.9, 431.4): v = v.difference(poort(q-7, q+7, 503, 494))
        glad(g, lambda: [g.vlak(e, 0, 10) for e in stukken_(v)]); [g.lijst([(q-7, 500.4), *cirkelboog(q, 494, 7, 180, 0, stap=9), (q+7, 500.4)], [(0, 0), (0, .9), (1.3, .9), (1.6, .3), (2.2, .3), (2.5, 1.1), (3.4, 1.1), (3.4, 0)], 0, 0, N, 2) for q in (388.4, 409.9, 431.4)]
    zuiltje_2(g, 398.9); zuiltje_2(g, 420.5); zuiltje_2(g, 378.2, 2); zuiltje_2(g, 442.2, -1)
    [g.vlak((a, 482, b, 711), 0, 12) for a, b in ((X_2, 377.2), (443.2, 469))]; g.vlak((X_2, 482, 372.8, 711), 3, 2); g.vlak((447, 482, 469, 711), 3, 2, N, [(449.6, 483.6, 462.6, 698)])
    paneel_2(g, (449.6, 483.6, 462.6, 698), [(0, 0), (0, .5), (1, .5), (1.3, -.6)], 3, 2.); [paneel_2(g, (a, 483.6, b, 698), [(0, 0), (0, .5), (.6, .5), (.8, -.3)], 3, 1.6, 0) for a, b in ((464.6, 467.8),)]
    strook_2(g, 455.9, 450.8, 461.4); strook_2(g, X_2+.3, X_2, 369.9)
    lijst_51(g, [(447, 0), (447, 3), (469, 3), (469, -12)], [(.4, 698.6), ('t', 699, 703, 1.6), (.6, 703.4), (1.6, 705), (1.6, 711)], vol=0); lijst_51(g, [(X_2, 3), (372.8, 3), (372.8, 0)], [(.4, 698.6), ('t', 699, 703, 1.6), (.6, 703.4), (1.6, 705), (1.6, 711)], vol=0)
    # de regel met de rozetten
    vol(711, 927); lijst_51(g, weg_2(0), [(6, 711), (6, 714), [(5, 716), (2, 718.6)], (.6, 719), (.6, 721.6)]); c = 410.6
    paneel_2(g, (380.6, 724, 440.6, 743), [(0, 0), (0, .8), (1, .8), (1.4, 0)], 0, 0); g.knop(409.8, 733.5, 8, 'r1.4 k1-1 r.8-3', -.2); bloemknop(g, 409.8, 733.5, 4.8, 6, .6); k = Klei((382, 725, 439.4, 742), .36)
    for s in (1, -1):
        f = lambda *q: vloei([(409.8+s*x, y) for x, y in q], 6)
        for e in (1, -1): z = lambda *q: f(*[(x, 733.5+e*y) for x, y in q]); k.streng(z((9.6, 1), (13, 5.4), (18, 6), (21.6, 2.6), (25.6, 1.4), (28, 4), (25.6, 6.4), (23.8, 4.4)), 1.7, 2.4, .4, 1); k.blad(z((13, 5), (12, 7), (15, 7.4)), 2.4, 2, .4); k.blad(z((21, 3), (20.6, 6), (22, 7.6)), 2.4, 2, .4)
        k.bol(409.8+s*13.6, 733.5, 1.8, 1.8, 2.6); k.bol(409.8+s*21.6, 733.5, 1.4, 1.4, 2.6)
    k.klaar(g, -.1, N, .34, None, 1, 6, 1)
    paneel_2(g, (445.6, 724, 466.8, 743), [(0, 0), (0, .7), (1, .7), (1.4, -.2)], 3, .6); g.knop(456.5, 733.5, 7, 'r1.4 k1-1 r.8-2', 2.6); bloemknop(g, 456.5, 733.5, 5, 8, 3); g.lijst([(X_2, 726.5), *cirkelboog(X_2, 733.5, 7, 90, -90, stap=6)[1:-1], (X_2, 740.5)], [(-1.8, .6), (-1.8, 1.4), (-1, 1.4), (0, .2)], 2.6, 0, N, 1)
    lijst_51(g, weg_2(0), [(5.6, 745), (5.6, 748), [(5, 748.6), (3, 751), (0, 753)], (0, 754)])
    nis_2(g)
    # lijst, voetpanelen en voet
    lijst_51(g, weg_2(0), [(3, 850.4), [(3, 850.6), (4.4, 854), (6, 855.4)], (6, 857), [(6.6, 857.4), (8, 859), (8, 860.6), (6.6, 864)], (5, 865.2), (5, 868), (3.4, 868.2), (3.4, 903.4)]); u = 3.4; c = 410
    paneel_2(g, (382.7, 870, 437.3, 902.4), [(0, 0), (0, .9), (1.2, .9), (1.6, -.4), (2.4, -.8)], u, 1.4); [lijstje_5(g, ruit4(c, 885.8, a, b), .9, 1.2, u-.9) for a, b in ((25, 14.6), (20.4, 11.6))]; bloem_2(g, c, 885.8, u-.7)
    paneel_2(g, (444.5, 872.6, 467.6, 899), [(0, 0), (0, .9), (1.2, .9), (1.6, -.6), (2.4, -1.6)], 3+u, 1.8); [gedraaid(g, x, u+2.6, [(4.4, 876), (5, 877), [(3.6, 878.4), (2.6, 880), (4, 882), (5.4, 885), (4.6, 889), (2, 892), (1.4, 893)], (3.6, 895.4), (4, 897)], h) for x, h in ((456.4, None), (X_2, (0, 0, 2)))]
    lijst_51(g, weg_2(0), [(5, 903), (6.4, 904), [(6.6, 905), (7.6, 907)], (6, 908), (5, 911), (6, 913), [(6.4, 913.6), (8, 915), (11, 916.4)], (11, 919), (10.4, 919.2), (10.4, 927)])


# --- Fig. 3: het hek van de Westerkerk te Enkhuizen, 1542 ---------------------------------
X_3, E_3, C_3 = 483.5, 1029, 754.5


def herhaal_52(g, DX, doe):
    """Teken `doe` één keer en zet het op elke verschuiving uit DX neer."""
    i = len(g.b.d); doe(); d = g.b.d[i:]; g.b.d[i:] = [{'g': [w], 'm': [1, 0, 0, round(dx, 2), 0, 1, 0, 0, 0, 0, 1, 0]} for dx in DX for w in json.loads(json.dumps(d))]


def weg_3(S, r=0.):
    """De looplijn van fig. 3 langs beide pilasters: S = [(halve breedte, uit), ...] van de buitenste sprong naar de binnenste."""
    P = [(X_3, r)]
    for c in (591.5, 2*C_3-591.5):
        u0 = r
        for b, u in S: P += [(c-b, u0), (c-b, r+u)]; u0 = r+u
        for i, (b, u) in list(enumerate(S))[::-1]: P += [(c+b, r+u), (c+b, r+(S[i-1][1] if i else 0))]
    return P+[(E_3, r)]


def patroon_52(k, c, P, soort, n=8, p=7., d=1.4, y0=0.):
    """Een doorgaand patroon rond een gedraaid lijf, uitgerekend op de hoek om de as: gewrongen pijpen of over elkaar liggende bladen."""
    q = omtreklijn(P); r = np.interp(k.Y, [b+i*1e-4 for i, (_, b) in enumerate(q)], [a for a, _ in q]); a = (k.X-c)/np.maximum(r, 1)
    if soort == 'draai': k.h = .3+d*np.sqrt(np.abs(np.cos((n*a+(k.Y-y0)*2*math.pi/p)/2)))
    else:
        v = (k.Y-y0)/p; i = np.floor(v); k.h = np.full(k.Y.shape, .3)
        for e in (1, 0):
            t = (v-i+e)/2; b = np.abs(((n*a/(2*math.pi)+((i-e) % 2)/2+.5) % 1)-.5)*2; w = np.clip(np.sin(math.pi*np.clip(t*.92, 0, 1))**.7, .02, 1); k.h = np.where(b < w, .3+d*(.35+.65*t)*np.sqrt(np.clip(1-(b/w)**2, 0, 1))+.3*(b < .12), k.h)
    k.h = k.h*np.clip((k.Y-k.Y.min())/1.2, 0, 1)*np.clip((k.Y.max()-k.Y)/1.2, 0, 1)


KOP_3 = [(10.4, 355.6), (10.4, 358.4), [(10, 358.8), (8, 361), (6.6, 364)], (6.2, 368.6)]
DELEN_3 = [('t', 371, 375, 7.2), (5.2, 375.4), (5.8, 422), ('t', 422.6, 424, 6.6), [(7, 424.4), (10.2, 425.6)], ('t', 425.8, 427.6, 10.6), [(9.6, 428), (7, 429.4), (5.2, 431)]]
VAAS_3 = [(5.2, 431), (5.2, 433), (5.6, 440), (7.4, 450), (8.6, 459), (8, 464), (6, 467.4)]
TUSSEN_3 = [('t', 468, 471, 8.2), (7.6, 471.6), (7.2, 475)]
VAAS_3B = [(7.4, 475.4), (8.4, 477), (9, 480), (8.4, 488), (6.6, 500), (5.2, 509.6)]
ONDER_3 = [(6.4, 510), (6.4, 512), [(7.4, 513), (9.8, 515)], ('t', 515.2, 517.4, 10.4), (8.6, 518), (6.4, 521.6), (5.6, 523)]
BLAD_3 = [(5.6, 523.4), (6.6, 534), (8.4, 543), (7.6, 547.6)]
BLAD_3B = [(7.4, 560.4), (8.6, 563.4), (9.3, 568), (8.6, 576), (6, 589), (5.2, 596)]
RING_3 = [('t', 548.4, 551.8, 9.6), ('t', 552.4, 556.6, 11.2), [(9.4, 557), (7.6, 559.6)]]
VOET_3 = [('t', 599.8, 603.4, 9.6), (5.7, 604), (5.7, 611), ('t', 611.8, 617, 10), (5.8, 617.6), (5.8, 625), ('t', 625.8, 629.8, 9.8)]


def baluster_3(g, c, rijk, half=None):
    u = -12; h = (0, 0, half) if half else None; gedraaid(g, c, u, [*KOP_3, *DELEN_3, VAAS_3, *TUSSEN_3, VAAS_3B, *ONDER_3, BLAD_3, *RING_3, BLAD_3B, *VOET_3], h)
    if rijk:
        for P, soort, n, p, d in ((VAAS_3, 'draai', 8, 9, 1.3), (VAAS_3B, 'draai', 8, 9, 1.3), (BLAD_3, 'blad', 8, 8, 1.5), (BLAD_3B, 'blad', 8, 7.2, 1.5)): mantel(g, c, u, [P], P[0][1]+.4, P[-1][1]-.4, lambda k: patroon_52(k, c, [P], soort, n, p, d, P[0][1]), 4, .46)
    [bloemblad(g, c+x, 368.4, 11, 5, a, 2, u+r, .7) for x, a, r in ((-3.6, -14, 5.6), (3.6, 14, 5.6), (0, 0, 7))]
    v = 7.6; P = [(c-v, 12-v), (c+v, 12-v), (c+v, 12+v), (c-v, 12+v)]; plan(g, P, 646, 630); a, b = 10.6, 5.4; O = [(c-a, 12-b), (c-b, 12-a), (c+b, 12-a), (c+a, 12-b), (c+a, 12+b), (c+b, 12+a), (c-b, 12+a), (c-a, 12+b)]; plan(g, O, 668.6, 645.4)


def kapiteel_3(g, c, soort):
    """De kapitelen van de grote pilasters: links een Ionische krul boven bladen, rechts groot bladwerk met zware krullen."""
    u = 6; g.vlak([(c-19.4, 199), (c+19.4, 199), (c+19, 241), (c-19, 241)], u+.6, 2)
    lijst_51(g, [(c-20, 0), (c-20, u), (c+20, u), (c+20, 0)], [(8.4, 192.8), (8.4, 194.6), [(8, 195), (6, 197), (4, 198.4)], (3.6, 199)]); lijst_51(g, [(c-20, 0), (c-20, u), (c+20, u), (c+20, 0)], [(3, 240), ('t', 240.2, 242, 4), (4, 242.4), (4, 243.4), [(3.4, 244), (1, 246)]])
    if soort == 0:
        lijst_51(g, [(c-20, 0), (c-20, u), (c+20, u), (c+20, 0)], [(1, 198.8), (1, 204.4), (2.6, 204.8), (2.6, 207), (1.4, 207.4), (1.4, 211)], 3); lijst_51(g, [(c-15, 0), (c-15, u), (c+15, u), (c+15, 0)], [[(1.4, 211), (3.4, 213), (3.4, 215), (1.4, 217)]], 3)
        k = Klei((c-19, 199.4, c+19, 204.4), .36); [k.blad([(c+3.6*i, 204.2), (c+3.6*i, 199.8)], 3, 1.8, .3, .5, .6) for i in range(-5, 6)]; k.klaar(g, u+1, N, .3, None, 1, 6, 1)
        for s in (1, -1): krul(g, c+s*20, 213.4, 5.8, s, 90, 1.7, .3, [(c+s*9, 208.6), (c+s*15, 207.6)], u+2.6)
        ya, yb, L = 218, 240.4, ((-13, 16, 9), (0, 20, 10.4), (13, 16, 9), (-6.4, 12, 7), (6.4, 12, 7), (-18, 19, 6), (18, 19, 6))
    else:
        for s in (1, -1): krul(g, c+s*21, 209, 8, s, 90, 1.8, .28, vloei([(c+s*3, 222), (c+s*6, 209), (c+s*13, 202)], 4), u+2.6); krul(g, c+s*5.4, 212, 4, -s, 90, 1.4, .3, vloei([(c+s*9, 224), (c+s*9.4, 215), (c+s*8, 209)], 4), u+2)
        bloemknop(g, c, 200, 6, 6, u+3.4); ya, yb, L = 211, 240.4, ((-14, 25, 10.6), (0, 27, 11.4), (14, 25, 10.6), (-7, 15, 8), (7, 15, 8))
    k = Klei((c-23, ya, c+23, yb), .42)
    for x, l, b in sorted(L, key=lambda v: -v[1]): k.blad(vloei([(c+x*.92, yb), (c+x*.96, yb-l*.6), (c+x*1.06, yb-l)], 6), b, 4.4, .6, 1.3, .5, .36, 4); k.bol(c+x*1.06, yb-l+1.4, b*.3, 1.8, 5)
    k.klaar(g, u+.4, N, .36, None, 1, 6, 1)


def rand_3(g, v, L, U): rand_(g, v, L, U, 1, N, 1.4+max(0, -L[-1][1]))


def loof_52(g, c, U, b, y0, y1, steek=15., cel=.46, top=3.2, over=()):
    """Dicht loofwerk op een smalle strook: aan een steel om en om grote omkrullende bladen, kleine bladen met bessen en een klokbloem; `over` zijn de hoogten [(ya, yb), ...] die vrij blijven."""
    k = Klei((c-b, y0, c+b, y1), cel); k.beperk(box(c-b+.3, y0, c+b-.3, y1)); k.streng([(c, y0+3), (c, y1-1)], 1.4, 2.4, .4); n = max(1, round((y1-y0)/steek)); d = (y1-y0)/n
    for i in range(n):
        y = y1-d*i
        if any(p-d*.4 < y-d*.5 < q+d*.4 for p, q in over): continue
        for s in (1, -1):
            f = lambda *q: vloei([(c+s*b*x, y-d*t) for x, t in q], 6)
            if i % 3 == 0: L = (((0, 0), (.5, .1), (.86, .42), (.7, .72)), .62*b), (((0, .3), (.34, .5), (.42, .92)), .46*b), (((.4, .06), (.72, .02), (.92, .14)), .3*b); B = ((.5, .72),)
            elif i % 3 == 1: L = (((0, .9), (.46, .82), (.88, .52), (.84, .16)), .62*b), (((0, .5), (.3, .36), (.44, .04)), .44*b), (((.5, .86), (.76, .94), (.92, .8)), .3*b); B = ((.5, .26),)
            else: L = (((0, .1), (.4, .3), (.9, .3)), .52*b), (((0, .4), (.4, .66), (.86, .84)), .52*b), (((0, .8), (.24, .9), (.4, 1.06)), .36*b); B = ((.72, .56), (.3, .1))
            for q, w in L: k.blad(f(*q), w, top, .5, 1., .45, .36, 3)
            for x, t in B: k.bol(c+s*b*x, y-d*t, .11*b, .11*b, top*.95)
        if i % 3 == 0: k.vorm(Polygon([(c-.3*b, y-.62*d), (c+.3*b, y-.62*d), (c+.12*b, y-.2*d), (c-.12*b, y-.2*d)]), top*1.15, 1.4)
        elif i % 3 == 2: bloem_52(k, c, y-.5*d, .3*b, 6, top*1.15)
    k.klaar(g, U, N, .36, None, 1, 6, 1)


def leeuw_52(g, x, y, r, U):
    """Een leeuwenkop van voren: lokken rondom, een brede snuit, ogen onder zware wenkbrauwen."""
    k = Klei((x-1.2*r, y-1.2*r, x+1.2*r, y+1.3*r), .34)
    for R, n, t in ((1.12, 15, 3.), (.86, 12, 4.4)):
        for i in range(n): a = 2*math.pi*(i+.5*(R < 1))/n; k.blad(vloei([(x+.36*r*math.cos(a), y+.36*r*math.sin(a)), (x+.75*R*r*math.cos(a+.16), y+.75*R*r*math.sin(a+.16)), (x+R*r*math.cos(a+.05), y+R*r*math.sin(a+.05))], 5), .36*r, t, .4, .7, .55)
    k.bol(x, y+.02*r, .56*r, .62*r, 7.4); k.streng([(x, y-.36*r), (x, y+.2*r)], .26*r, 8.8, 5); k.bol(x, y+.27*r, .32*r, .22*r, 9.8); k.bol(x, y+.18*r, .15*r, .09*r, 10.6)
    for q in (1, -1): k.bol(x+q*.24*r, y-.24*r, .19*r, .1*r, 8.4); k.bult(x+q*.24*r, y-.07*r, .13*r, .09*r, -1.6); k.bol(x+q*.24*r, y-.07*r, .06*r, .06*r, 7.6); k.bol(x+q*.46*r, y-.5*r, .15*r, .16*r, 7)
    k.groef([(x-.24*r, y+.42*r), (x, y+.36*r), (x+.24*r, y+.42*r)], .1*r, 2., 1); k.klaar(g, U, N, .4, None, 1, 6, 1)


def tablet_52(g, c, y, b, h, graad, U):
    """Een schuin hangend schrifttafeltje met een rand."""
    r = math.radians(graad); f = lambda x, z: (c+x*math.cos(r)-z*math.sin(r), y+x*math.sin(r)+z*math.cos(r)); p = Polygon([f(-b, -h), f(b, -h), f(b, h), f(-b, h)]); g.vlak(p, U+3, -U+1 if U < 0 else 1); rand_(g, p, [(0, 0), (0, .8), (.9, .8), (1.2, 0)], U+3, 1, N, 1)
    [streep_4(g, LineString([f(-.7*b, t*h), f(.7*b, t*h)]), .7, .7, U+3.1) for t in (-.4, 0, .4)]


def engel_3(g, c, y, h, u, l):
    """Een engelenkopje met vier vleugels in de zwik van de boog."""
    k = Klei((c-l-4, y-l-6, c+l+4, y+l+6), .46); k.beperk(box(612, 194.6, 2*C_3-612, 330).difference(Point(C_3, 335.4).buffer(144.8, quad_segs=32)))
    for a0, a1, r in ((20, 78, 1.2), (102, 160, 1.05), (196, 250, 1.15), (284, 330, .6)):
        for i in range(6): a = math.radians(a0+(a1-a0)*i/5); m = a+.22; k.blad(vloei([(c+.3*h*math.cos(a), y-.3*h*math.sin(a)), (c+.62*l*r*math.cos(m), y-.62*l*r*math.sin(m)), (c+l*r*math.cos(a), y-l*r*math.sin(a))], 5), .24*l, 3.4+.3*(i % 2), .4, .9, .6)
    k.klaar(g, u, N, .36, None, 1, 6, 1); kop(g, c, y, h, u+2.4, 'krul')


def wapen_3(g):
    """Het reliëf in de boog: de keizerskroon en het schild met de dubbele adelaar, de zuilen van Hercules met een lint en twee liggende leeuwen."""
    U = -8; c = C_3
    for x, y0 in ((717, 217), (791, 217)):
        gedraaid(g, x, U+1, [(10, y0), (10, y0+3), [(9.6, y0+3.4), (8, y0+7), (7.6, y0+11)], ('t', y0+12, y0+14, 8), (7.4, y0+15), (7.4, y0+21), ('t', y0+22, y0+24.4, 8), (6.6, y0+25), (7, 294), ('t', 295, 298, 8.4), [(7.6, 299), (8.4, 301)], ('t', 301.4, 305, 10), (11, 305.4), (11, 311)]); [bloemblad(g, x+4*i, y0+12, 9, 5, 8*i, 2, U+7, .7) for i in (-1, 0, 1)]
    s = Polygon([(c-24, 255.4), (c+24, 255.4), (c+24, 287), *vloei([(c+23.4, 291), (c+19, 298), (c+10, 306), (c, 313)], 5), *vloei([(c, 313), (c-10, 306), (c-19, 298), (c-23.4, 291)], 5)]).buffer(0); g.vlak(s, U+4, 1-U); rand_(g, s, [(0, 0), (0, 1), (1.4, 1), (1.8, 0)], U+4, 1, N, 1)
    k = Klei((c-22.6, 257, c+22.6, 311), .36); k.beperk(s.buffer(-2)); k.vorm(Polygon(vloei([(c, 262), (c+5, 268), (c+5.6, 279), (c+2.6, 288), (c-2.6, 288), (c-5.6, 279), (c-5, 268), (c, 262)], 5)), 4.4, 3)
    for q in (1, -1):
        f = lambda *v: vloei([(c+q*x, y) for x, y in v], 6); k.streng(f((2, 270), (3.4, 263), (6.4, 260.4)), 3.6, 4, .5); k.bol(c+q*7, 260.6, 2.6, 2, 4.4); k.blad(f((8.6, 260.4), (12, 262)), 1.6, 3.4, .5, 0); k.streng(f((4.6, 271), (10, 264), (17, 262.6), (19.6, 266)), 2.6, 3.8, .5)
        [k.blad(f((5+2.6*i, 269-.9*i), (8+2.7*i, 278), (9.4+2.6*i, 290-1.8*i)), 3.4, 3.4, .5, .7, .55) for i in range(5)]; k.streng(f((3, 286), (7, 291), (10, 295)), 2.2, 3, .5); [k.blad(f((10, 295), (10+3.4*math.sin(a), 295+3.4*math.cos(a))), 1.3, 2.6, .4, 0) for a in (-.6, .3, 1.2)]
    [k.blad(vloei([(c, 286), (c+3.4*i, 296), (c+5*i, 305-abs(i)*2.4)], 5), 4, 3.4, .5, .8, .6) for i in (-1.6, -.8, 0, .8, 1.6)]; k.klaar(g, U+3.9, N, .34, None, 1, 6, 1)
    # de kroon
    g.vlak((c-22, 249.6, c+22, 254.6), U+7, 1-U); [bol(g, c+4*i, 252, 1.3, 1.5, hoog=1.8, uit=U+7) for i in range(-5, 6)]
    for q in (1, -1): steel(g, vloei([(c+q*21, 249), (c+q*22, 238), (c+q*14, 226), (c, 220.6)], 6), 2.2, 1.8, U+3, 1.4); steel(g, vloei([(c+q*8, 249), (c+q*9.4, 238), (c+q*6.4, 228), (c, 221)], 6), 1.8, 1.4, U+4, 1.4); [bloemblad(g, c+q*x, 249.4, 11, 7, q*4, 2.4, U+4, .5) for x in (4.6, 14.4)]
    bloemblad(g, c, 249.4, 13, 8, 0, 2.8, U+4.6, .5); bol(g, c, 218, 2.6, 2.6, hoog=3, uit=U+3); streep_4(g, LineString([(c, 217), (c, 212.4)]), 1.2, 2.4, U+3.4); streep_4(g, LineString([(c-2, 214), (c+2, 214)]), 1.2, 2.4, U+3.4)
    for q in (1, -1):
        X = lambda *v: [(c+q*(x-c), y) for x, y in v]; vak = (639, 228, 733, 313.6) if q > 0 else (776, 228, 870, 313.6); d = 0 if q > 0 else 0

        def lijf(k):
            x, y = X((655, 297))[0]; k.bol(x, y, 14, 14, 8.4); k.streng(vloei(X((652, 290), (668, 288), (682, 284), (692, 284)), 6), 15, 7, 0, 7); x, y = X((694, 279))[0]; k.bol(x, y, 12.6, 17, 9); x, y = X((694.4, 273))[0]; k.bol(x, y, 7.6, 8.6, 12); k.bol(x+q*2, y+4.6, 4, 3.4, 13.4)
            k.streng(vloei(X((694, 290), (695, 299), (703, 303)), 6), 6, 8, 0, 3); k.streng(vloei(X((684, 292), (684, 302), (694, 306)), 6), 5.4, 7, 0, 3); k.streng(vloei(X((650, 307), (668, 309), (698, 309)), 6), 6, 6.4, 0, 3); k.streng(vloei(X((650, 288), (648, 276), (656, 272), (663, 278)), 6), 2.4, 4, 0, 1.4); x, y = X((661.6, 273))[0]; k.bol(x, y, 3, 5, 5)
            k.vorm(box(*sorted(v[0] for v in X((640, 0), (712, 0)))[:1], 308.6, sorted(v[0] for v in X((640, 0), (712, 0)))[1], 313.4), 3, 1.4)
        leeuw_52(g, X((693.6, 272.6))[0][0], 272.6, 12.5, U+5); beeld_48(g, vak, lijf, .5, U-.1, 1.8, N, 0, .4, 1, 0, None, B_52)
    pl = lambda P, B, u, w=.6: (glad(g, lambda: [plaatje(g, e, 1.6, u, N) for e in stukken_(band_(P, B))]), lijstje_5(g, band_(P, B), .7, w, u+.7))
    pl([(705, 224), (709, 231), (704, 236), (697, 233), (690, 233), (688, 246), (694, 256), (701, 262)], (4, 6, 7, 7, 8, 11, 11, 9), U+3.4); pl([(699, 262), (710, 260), (722, 267), (729, 276)], (9, 9, 9, 8), U+9); pl([(686, 250), (678, 251), (672, 246), (677, 241), (683, 240)], (5, 5, 5, 4, 3), U+2.8, .4)
    pl([(802, 222), (800, 230), (806, 237), (815, 235), (818, 242), (814, 251)], (4, 6, 7, 6, 8, 11), U+3.4); pl([(817, 250), (802, 259), (790, 266), (780, 277)], (10, 11, 12, 12), U+9); pl([(812, 257), (822, 249), (827, 254), (838, 253)], (6, 7, 7, 3), U+2.8, .4)
    for t, P in (('PLVS', ((702, 261.6), (708.6, 260.6), (715, 263.4), (721, 267.4))), ('VLTRA', ((784, 273), (790.4, 266.6), (797, 262.4), (804, 258.4), (810.6, 254.6)))):
        for i, (h, (x, y)) in enumerate(zip(t, P)): a, e = P[max(i-1, 0)], P[min(i+1, len(P)-1)]; b = math.degrees(math.atan2(e[1]-a[1], e[0]-a[0])); rondom(g, x, y, b, lambda: schrift(g, h, x-1.9, x+1.9, y+2.4, 4.8, U+9.8, .6))


def paneel_3(g, U):
    """Het grote paneel onder de balusters: dikke ranken die uit het midden naar buiten draaien, met een masker en een vaas in de as."""
    c = C_3; v = (637.6, 742.6, 2*c-637.6, 811.6); ranken_52(g, v, [666, 726], U, -1, 4.4, .5, 5.4, 27.4, c, None, 1.5, 1.2); kop(g, c, 757, 15, U+3, 'blad', baard=.3, vrouw=0); gedraaid(g, c, U, [(5.6, 774), (6.6, 776), [(5, 778), (3, 781), (5.6, 787), (6.6, 793), (4.6, 799), (2, 803)], (2, 805), (5, 808), (5, 811)])


@recht(0, HOUT)
def fig_3(g):
    c = C_3; D = 26; rol = 2*c; PIL = (591.5, rol-591.5); V0, V1 = X_3, E_3; blok = lambda y0, y1, b=(), u=0.: (g.vlak((V0, y0, V1, y1), u, D), [g.vlak((p-w, y0, p+w, y1), u+t, 2) for p in PIL for w, t in b])
    # kroonlijst, fries en architraaf
    blok(100.6, 194, ((19, 6),)); W = weg_3([(19, 6)])
    lijst_51(g, W, [(31, 100.6), (31, 104), [(29, 105), (24, 108.4), (18, 112)], (16, 113.4), (15.4, 116), (15, 116.6), (15, 121.4), (8, 121.8), [(6.6, 123), (3, 126.4)], (2.4, 127.4), (2.4, 133.8), [(2, 134.4), (.6, 137.4)], (0, 139.4), (0, 141)])
    ranken_52(g, (612, 141, rol-612, 174.6), [633, 682, 731], -.1, 1, 2.6, .46, 4, None, c); palmet(g, c, 173, 15, 27, 7, .2)
    for p in PIL:
        rand_3(g, (p-17, 143, p+17, 173), [(0, 0), (0, .8), (1.6, .8), (2, -.4), (2.8, -1)], 6); k = Klei((p-14, 146, p+14, 170), .4)
        for a in (45, 135, 225, 315): f = lambda r, t: (p+r*1.12*math.cos(math.radians(a+t)), 158+r*.92*math.sin(math.radians(a+t))); k.blad(vloei([f(1, 0), f(8, 6), f(14.6, 0)], 6), 8, 3, .4, .9, .5, .36, 4)
        bloem_52(k, p, 158, 5, 6, 3.4); [k.blad([(p+x, 158+y), (p+2.4*x, 158+2.2*y)], 4, 2.6, .4, .6) for x, y in ((5, 0), (-5, 0), (0, 5), (0, -5))]; k.klaar(g, 4.9, N, .36, None, 1, 6, 1)
    lijst_51(g, W, [(8, 175.4), (8, 178.4), (5.6, 178.8), (5.6, 183), [(5.4, 183.6), (4.4, 186), (3, 189)], (2.4, 189.4), (0, 192)])
    # de wand met de bogen
    y, R = 335.4, 143.9; bg = lambda x, r: Point(x, y).buffer(r, quad_segs=40); Q = [(c, 610.5, rol-610.5), (c-326.5, V0, 572.5), (c+326.5, rol-572.5, V1)]
    for x, a, b in Q:
        v = box(a, 192, b, 330); g.vlak(v, -8, D-2); w = v.difference(bg(x, 128)); glad(g, lambda: [g.vlak(d, -2, 9) for d in stukken_(w)])
        for r0, r1, u in ((143.9, 139.9, -.6), (139.9, 138, .6), (138, 132, 1.8), (132, 130, 0)):
            q = bg(x, r0).difference(bg(x, r1)).intersection(v).intersection(box(0, 0, 9e3, 318)); [g.vlak(e, u, 2.4) for e in delen(q)]
    engel_3(g, 645, 219, 18, -2.1, 24); engel_3(g, rol-645, 219, 18, -2.1, 24); wapen_3(g)
    for p, soort in zip(PIL, (0, 1)): g.vlak((p-19, 192, p+19, 670), 6, D, N, [(p-12.6, 248.6, p+12.6, 666)]); kapiteel_3(g, p, soort); inzet(g, (p-12.6, 248.6, p+12.6, 666), 6, [(0, 0), (0, .8), (1, .8), (1.3, -.8), (2.2, -1.6), (2.4, -3)], 2.6, N, 2); [rand_(g, (p-18.6, 246.6, p+18.6, 668.6), [(0, 0), (0, .8), (1.4, .8), (1.7, 0)], 6, 1, N, 2)]
    herhaal_52(g, (0, rol-2*591.5), lambda: (loof_52(g, 591.5, 2.5, 10.4, 251.6, 663.6, 14.6, .46, 3.4, ((363, 378), (553, 568))), [tablet_52(g, 591.5, t, 8.6, 5.6, -34, 2.6) for t in (370.5, 560.5)]))
    # de tussenregel met de kopjes
    for x, a, b in Q:
        ends = [(a, 0), (b, 0)]; g.vlak((a, 317, b, 357), -.6, D-1); lijst_51(g, ends, [(12, 317.6), (12, 320), [(11.4, 320.4), (9, 323), (5, 327)], (4.4, 327.6), (4.4, 330), (1.6, 330.4), (1.6, 332.8), (0, 333), (0, 334)], vol=0); lijst_51(g, ends, [(0, 347), (1, 347.4), (1, 349.4), (2.4, 349.8), (2.4, 352.6), [(3, 353), (4, 355.6)], (4, 356)], vol=0)
    DX = (0, 53.4, 106.4, 159.9); herhaal_52(g, DX, lambda: (vleugels_2(g, 671.6, 341, 13, -.6), kop(g, 671.6, 338.6, 10.4, 1, 'krul')))
    herhaal_52(g, DX, lambda: baluster_3(g, 671.6, 1)); [baluster_3(g, x, 0) for x in (511, 995.6)]
    P = [(610.5, 24), (610.5, 3.4), (612.4, 3.4), (612.8, 1.4), (614.6, 1.4), *[(616.8+2*math.sin(t), 2.4-2.2*math.cos(t)*0+(-2)*math.sin(t)+t*1.2) for t in (0, .4, .8, 1.2)], (619.4, 6), (619.4, 24)]; s = lambda f: [plan(g, [(f(x), d) for x, d in P], 670, 356)]
    s(lambda x: x); s(lambda x: rol-x); s(lambda x: 2*591.5-x); s(lambda x: rol-(2*591.5-x))
    # de borstwering in twee sprongen
    S2 = [(37.5, 4), (28.4, 9)]; Wb = weg_3(S2); blok(668.4, 927, ((37.5, 4), (28.4, 9)))
    lijst_51(g, Wb, [(9, 668.4), (9, 671), [(9.4, 673), (11, 677), (14, 683)], (14, 685.4), (13, 686), (8, 690.6), (8, 698.6), [(7, 699.4), (2, 703), (0, 705)], (0, 706)], 3)
    ranken_52(g, (629.6, 706, rol-629.6, 725.4), [646, 678, 710, 742], -.1, 1, 1.8, .42, 3, None, c)
    for p in PIL: ranken_52(g, (p-27.6, 706, p+27.6, 725.4), [p-14.6], 8.9, 1, 1.8, .42, 3, None, p)
    lijst_51(g, Wb, [(4, 725.4), (4, 727.6), [(3.6, 728), (0, 734)], (0, 735)], 3)
    rand_3(g, (632, 736.6, rol-632, 817.6), [(0, 0), (0, 1), (2.6, 1), (3, 0), (4.4, -.6), (5.6, -1.6)], 0); paneel_3(g, -.4)
    for a, b in ((V0-40, 551), (rol-551, V1+40)): knip_rand(g, (a, 735.6, b, 817.6), [(0, 0), (0, 1), (3, 1), (3.6, 0), (5.4, -.8), (6, -1.8)], 0, box(V0, 0, V1, 2e3), N, 3); q = box(max(a, V0), 735.6, min(b, V1), 817.6); (x0, _, x1, _) = q.bounds; g.vlak((x0+(6 if x0 > V0 else 0), 741.6, x1-(6 if x1 < V1 else 0), 811.6), .8, 2)
    for p in PIL:
        rand_3(g, (p-25.6, 737, p+25.6, 817), [(0, 0), (0, 1), (2, 1), (2.4, -.4), (3.6, -1.4)], 9); k = Klei((p-21.6, 741.6, p+21.6, 812), .44); k.streng([(p, 744), (p, 809)], 1.6, 2.4, .4)
        for q in (1, -1):
            f = lambda *z: vloei([(p+q*x, y) for x, y in z], 6); [rank_51(k, [(p+q*x, yy) for x, yy in L], 2.2, 3.2, [(.3, 7, q*o, 6), (.55, 6, q*o, 5), (.7, 6, -q*o, 5)], 2) for L, o in ((((1, 806), (9, 804), (16, 797), (13, 789), (8, 793)), 1), (((1, 750), (8, 747), (16, 753), (14, 762), (8, 759)), -1))]
            [k.blad(f(*z), w, 3, .4, .8, .45, .34, 3) for z, w in ((((1, 795), (6, 787), (4, 781)), 6), (((17, 790), (19, 783), (15, 778)), 5), (((1, 764), (6, 769), (12, 767)), 6), (((17, 765), (19.6, 771), (17, 777)), 5), (((2, 810), (10, 810.6), (18, 808)), 4), (((2, 743.6), (10, 743), (18, 745)), 4))]
        k.klaar(g, 7.6, N, .36, None, 1, 6, 1); tablet_52(g, p, 776.6, 14, 7.6, -30 if p < c else 30, 7.8)
    lijst_51(g, Wb, [(0, 816.8), [(.4, 817.4), (2, 820), (3, 822)], (3.4, 822.4), (3.4, 824.6), (0, 825), (0, 826.6)], 3)
    ranken_52(g, (629.6, 827, rol-629.6, 854.4), [650.6, 691, 731.6], -.1, -1, 2.4, .44, 3.6, None, c); palmet(g, c, 853, 17, 25, 7, .1)
    for p in PIL: ranken_52(g, (p-27.6, 827, p+27.6, 854.4), [p-14], 8.9, -1, 2.2, .42, 3.4, None, p)
    lijst_51(g, Wb, [(4, 854.6), (4, 856), [(4.6, 856.6), (7, 859.4), (12, 864.4)], (12, 865.4), (10, 868), (10, 881.4), [(11, 882), (14, 885.4)], (14, 886.4), [(14.6, 887), (16, 891), (21, 896.4), (26.5, 903.4)], (29, 905), (29, 927)], 3)


# --- Fig. 4: het eikenhouten hek van een kapel in de Groote kerk te Gouda ------------------
KROON_4A = [(30.6, 946.6), (30.6, 949.4), [(30, 950), (27, 951)], (26.6, 951.4), (26.6, 957.2)]
KROON_4B = [(21, 957), (21, 959), [(20.4, 959.4), (18, 961), (15.6, 963.4)], (14.4, 963.8), (14.4, 966.8), [(13.4, 967.2), (9.8, 969)], (7.4, 969.4), (7.4, 972), [(6.4, 972.4), (5, 974.2)], (2, 974.6), (2, 977.4), (0, 977.8), (0, 979.4)]
ARCH_4 = [(7.6, 997), (7.6, 999), [(7, 999.4), (4.6, 1001)], (4.4, 1001.4), (4.4, 1004.6), (3.2, 1005), (3.2, 1009), (1.4, 1009.4), (1.4, 1014.8)]
BAL_4 = [(9, 1014.8), (9, 1017.4), [(8.8, 1017.8), (6.6, 1020), (5, 1022)], ('t', 1022.4, 1025.4, 5.8), (4.2, 1026), (5.2, 1034.6), ('t', 1035.4, 1038, 7.8)]
BOL_4 = [(6, 1038.4), (6.6, 1040), (7.7, 1049), (7, 1054)]
BOL_4B = [(6.2, 1058), (8.6, 1063.6), (8, 1070), (7, 1073)]
STAM_4 = [('t', 1073.6, 1075.8, 7.8), (6.6, 1076.4), (4.4, 1086), ('t', 1086.8, 1089.6, 6.4), (5, 1090), [(5, 1090.8), (6, 1093.4), (8.6, 1095.6)], (9.6, 1096), (9.6, 1098.8)]
RAIL_4 = [(5.8, 1098.6), (5.8, 1100.6), [(5.2, 1101), (2.6, 1102.8)], (2.2, 1103), (2.2, 1105), (1, 1105.4), (1, 1107.6), (0, 1108), (0, 1114), [(1, 1114.6), (3, 1115.8)], ('t', 1116, 1118, 3.6), (1.4, 1118.4), (1.4, 1120.4), (2.6, 1120.8), (2.6, 1122.4)]
RAIL_4B = [(13.3, 1307.6), (13.3, 1310), [(12.6, 1310.4), (10, 1311.8)], (9.4, 1312.2), (9.4, 1316), [(8.6, 1316.4), (6.4, 1317.8), (5, 1319)], (3.6, 1319.4), (1, 1321.6)]
VOET_4 = [(1, 1461.6), [(1.6, 1462.2), (3, 1465), (6.4, 1467.4)], (7.6, 1467.8), (7.6, 1473.4), [(8.4, 1474), (10, 1476.4), (14, 1479.6)], (15.4, 1480), (15.4, 1482), [(16.4, 1482.4), (18.6, 1483.6)], (19, 1484), (19, 1488.4)]


def weg_4(x0, x1, C4, S, r, eind=None):
    """De looplijn van fig. 4: een rechte wand op r met bij elke stijl een blok in twee sprongen; met `eind` keert de lijn achter de laatste stijl naar achteren."""
    P = [(x0, r)]
    for c in C4:
        P += [(c-S[0][0], r), (c-S[0][0], S[0][1]), (c-S[1][0], S[0][1]), (c-S[1][0], S[1][1]), (c+S[1][0], S[1][1]), (c+S[1][0], S[0][1]), (c+S[0][0], S[0][1])]
        if c != C4[-1] or eind is None: P += [(c+S[0][0], r)]
    return P+([(x1, r)] if eind is None else [(C4[-1]+S[0][0], eind)])


def kap_4(g, c, u, y0, y1, r0, r1, half=None):
    """Een klein bladkapiteel op een houten kolom: vierkante dekplaat, klok, acht bladen en vier krullen."""
    h = y1-y0; gedraaid(g, c, u, [(r0*.86, y0+.18*h), [(r0*.8, y0+.2*h), (r1*1.04, y0+.5*h), (r1, y1-2.6)], ('t', y1-2.4, y1, r1+1.6)], (0, 0, half) if half else None)
    if half: g.vlak((c, y0, c+r0, y0+.16*h), u+r0, r0-u)
    else: vierkant_(g, c, u, [(r0, y0), (r0, y0+.1*h), (r0*.93, y0+.18*h)])
    H = [(a, 0) for a in range(0, 360, 90)]+[(a, 1) for a in range(45, 405, 90)]
    for a, k in H:
        if half and not -5 <= (a+180) % 360-180 <= 95: continue
        rondom_as(g, c, u, a, lambda: ([bloemblad(g, c+s*r1*.2, y1-2.6, .62*h, r1*.62, s*13, r1*.3, r1*.96, .8) for s in ((1,) if half and a == 0 else (1, -1))], half and a == 0 or bloemblad(g, c, y1-2.6, .7*h, r1*.5, 0, r1*.4, r1, .7)) if k == 0 else (krul(g, c, y0+.32*h, .15*h, 1, 90, 1.5, .4, [(c, y1-5), (c, y0+.5*h)], r0*.98), bloemblad(g, c, y1-2.6, .5*h, r1*.6, 0, r1*.3, r1, .7)))


def lage_4(g, c, half=None):
    """De korte kolom van het onderhek: bladkapiteel, gegroefde schacht, schijfbasis."""
    f = (0, 0, half) if half else None; kap_4(g, c, 0, 1122.4, 1143.6, 13.4, 9, half); g_ = dict(half=half) if half else {}
    schacht_(g, c, 1245, 1143.4, 9.2, 8.8, 0, 14, .06, 0, 1242, 1147, half or 0, 0); schacht_(g, c, 1294.6, 1246, 9.4, 9.2, 0, 14, .06, 0, 1291, 1249, half or 0, 0); gedraaid(g, c, 0, [('t', 1244.2, 1246.6, 9.9)], f)
    gedraaid(g, c, 0, [(9.6, 1293), ('t', 1294.4, 1299, 11.4), (10.2, 1299.4), [(10.2, 1300), (11, 1302), (12.6, 1303)], ('t', 1303.2, 1307.8, 13.6)], f)


def boven_4(g, c, half=None):
    """Een baluster van het bovenhek met twee bladknoppen."""
    gedraaid(g, c, 0, [*BAL_4, BOL_4, ('t', 1054.6, 1057.4, 7.8), BOL_4B, *STAM_4], (0, 0, half) if half else None)
    if not half:
        for P, d in ((BOL_4, 1.2), (BOL_4B, 1.3)): mantel(g, c, 0, [P], P[0][1]+.4, P[-1][1]-.3, lambda k: patroon_52(k, c, [P], 'blad', 8, 4.2, d, P[0][1]), 4, .42)


def console_4(g, c):
    """De toelopende console onder de vrije kolom: gebogen voorkant met snijwerk, aan de zijkant een rol met banden."""
    K = [(49, 1321.4), (49, 1349), *vloei([(49, 1349), (47.4, 1362), (43.4, 1384), (37, 1412), (31, 1438), (28, 1462)], 6)[1:]]; zy = [(-u, g.H-y) for u, y in K]+[(-14, g.H-1462), (-14, g.H-1321.4)]; b0, b1 = 15.4, 11; s = (b0-b1)/140.6; z1 = g.H-1462
    g.zet(N, 1, round(c-b1+s*z1, 3), round(c+b1-s*z1, 3), [round(v, 2) for p in zy for v in p], round(-s, 5), round(s, 5), 1)
    w = lambda y: b0-(y-1321.4)*s; k = Klei((c-15, 1323, c+15, 1460), .44); T = Polygon([(c-w(1323)+.8, 1323), (c+w(1323)-.8, 1323), (c+w(1460)-.8, 1460), (c-w(1460)+.8, 1460)]); k.beperk(T.buffer(-.6))
    peer = Polygon(vloei([(c, 1331.4), (c+7.4, 1334.4), (c+9.4, 1342), (c+7.4, 1350), (c+4.4, 1357), (c, 1360), (c-4.4, 1357), (c-7.4, 1350), (c-9.4, 1342), (c-7.4, 1334.4), (c, 1331.4)], 6)).buffer(0); k.vorm(peer.buffer(1.2).difference(peer.buffer(-.8)), 2.8, .8)
    for q in (1, -1):
        f = lambda *z: vloei([(c+q*x, y) for x, y in z], 6); [k.streng(f(*z), b*1.15, t*1.35, .5) for z, b, t in ((((1, 1324), (1, 1331)), 1.6, 2.4), (((9, 1339), (13.6, 1339)), 1.6, 2.4), (((9, 1344), (13.6, 1344)), 1.6, 2.4), (((4, 1328), (8, 1326.6), (11, 1329), (9.4, 1331.6)), 1.6, 2.2), (((9.4, 1350), (11.6, 1356), (11.8, 1363), (8, 1367), (4.6, 1363.6), (6.6, 1360.6), (8.6, 1362.4)), 2, 3), (((1.4, 1360), (4, 1364)), 2.4, 2.8), (((3, 1370), (6.4, 1376), (6.4, 1390), (3, 1397)), 1.8, 2.4), (((6.4, 1379.6), (12, 1379.6)), 1.6, 2.4), (((6.4, 1387), (12, 1387)), 1.6, 2.4), (((8, 1392), (9.6, 1398), (6, 1401.6)), 1.7, 2.2), (((0, 1405), (12, 1405)), 1.8, 2.8), (((3, 1406), (3, 1411)), 1.4, 2.2), (((8.4, 1409), (10, 1416), (7.4, 1424), (4, 1430)), 1.6, 2.2), (((3, 1430), (8, 1432), (9.6, 1440)), 1.7, 2.4), (((6, 1436), (6, 1447)), 1.5, 2.2), (((0, 1448.6), (11, 1448.6)), 1.6, 2.6))]
        k.blad(f((1.6, 1366), (3.4, 1371), (2.6, 1377)), 3.4, 2.8, .5, .8); k.blad(f((1.8, 1390), (3, 1396), (2, 1402)), 2.8, 2.4, .5, .7); [k.blad(f((x*.4, 1458.4), (x, 1454), (x*1.3, 1450.6)), 3.4, 2.8, .5, .8, .6) for x in (0, 3.2, 6.4)]
    k.vorm(Point(c, 1383.4).buffer(5.2), 2.8, .8); k.bult(c, 1383.4, 3.4, 3.4, -1.6); k.bol(c, 1383.4, 1.6, 1.6, 3); k.vorm(Polygon(vloei([(c, 1428.6), (c-4.6, 1421.6), (c-5.6, 1415.4), (c-3, 1412.4), (c, 1414.6), (c+3, 1412.4), (c+5.6, 1415.4), (c+4.6, 1421.6), (c, 1428.6)], 6)).buffer(0), 3, 2.4); k.streng([(c, 1430), (c, 1446)], 3, 2.6, .5, 1)
    k.klaar(g, 0, N, .34, [(u+.02, y) for u, y in K], 1, 6, 1); kop(g, c, 1343.4, 13.4, 49, 'leeg', baard=.3, vrouw=0)
    # de zijkant: bladen, een slak en banden naar beneden
    for q in (1, -1):
        def zijde_4():
            v = Polygon([(49-u, y) for u, y in K]+[(28, 1462), (28, 1321.4)]).buffer(0); k = Klei((0, 1322, 28.6, 1461.4), .44); k.beperk(v.buffer(-1.6))
            [k.blad(vloei(P, 6), b, 2.8, .5, 1, .5, .36, 3) for P, b in ((((5, 1326), (9, 1332), (6, 1340)), 6), (((13, 1325), (14, 1332), (19, 1338)), 7), (((23, 1326), (19, 1331), (24, 1339)), 6), (((13, 1343), (9, 1340), (5, 1343)), 4))]
            k.streng(spiraal(15, 1356, 9.6, 1, 90, 2.2), 2.6, 2.8, .5, 1.2); k.bol(15, 1356, 2, 2, 3); [k.streng(vloei(P, 6), b, 2.6, .5) for P, b in ((((24.4, 1352), (25.4, 1362), (21, 1368), (12, 1367), (6, 1362)), 2.2), (((7, 1370), (15, 1374), (19, 1383)), 2.2), (((19, 1383), (9, 1385)), 2), (((10, 1390), (16, 1393), (15, 1402)), 2), (((23.6, 1370), (24.4, 1386), (23.4, 1402), (24.4, 1412)), 2), (((13, 1404), (23.4, 1404)), 2), (((14.4, 1412), (20, 1416), (18, 1428)), 2), (((24.6, 1412), (24, 1430)), 2), (((17, 1431), (25, 1431)), 2), (((20, 1436), (24.6, 1441), (21.4, 1450)), 2), (((21, 1454), (26, 1454)), 2))]
            k.klaar(g, .02, N, .34, None, 1, 6, 3)
        i = len(g.b.d); zijde_4(); g.b.d[i:] = [{'g': [e], 'm': [0, -q, round(q*s, 5), round(c+q*(b1-s*z1), 3), 1, 0, 0, -49, 0, 0, 1, 0]} for e in g.b.d[i:]]


def vak_4(g, c, knip):
    """Een paneelvak van de borstwering: vier verdiepte panelen om een vierkant blok, met de nerf van de delen staand."""
    U = 10; B = box(c-14.6, 1378.6, c+14.6, 1407.8); D = 20; vl_ = lambda *v, **k: [g.vlak(d, U, D) for d in delen(box(*v).difference(B).intersection(knip))]
    vl_(c-69, 1321, c+69, 1332.6); vl_(c-69, 1453, c+69, 1462.6); [vl_(a, 1332.6, b, 1453) for a, b in ((c-69, c-58.8), (c+58.8, c+69))]; [vl_(c-3.4, a, c+3.4, b) for a, b in ((1332.6, 1378.6), (1407.8, 1453))]; [vl_(a, 1388, b, 1395) for a, b in ((c-58.8, c-14.6), (c+14.6, c+58.8))]
    for d in delen(B.intersection(knip)): g.vlak(d, U+.6, D, N, [(c-5.2, 1386, c+5.2, 1400)] if d.area > 700 else ())
    if knip.covers(B): g.vlak((c-5.4, 1385.8, c+5.4, 1400.2), U-3.4, 2); g.vlak((c-2.6, 1388.6, c+2.6, 1397.4), U-1, 4)
    elif B.intersects(knip) and B.intersection(knip).area > 5: x0 = knip.bounds[0]; g.vlak((x0, 1386, c+5.2, 1400), U+.7, 0)
    for x0, x1 in ((c-58.8, c-3.4), (c+3.4, c+58.8)):
        for y0, y1 in ((1332.6, 1388), (1395, 1453)):
            v = box(x0, y0, x1, y1).difference(B)
            if v.intersection(knip).area < 5: continue
            L = [(0, -.02), (.8, -.02), (1.4, -1.6), (3, -1.6), (3.6, -3.4), (5.6, -4.4), (6, -6), (7.6, -6.6), (8, -7.4)]
            for s in (1, -1):
                def lijst_4(): (rand_ if knip.covers(v) else lambda g, v, L, u, b, m, z: knip_rand(g, v, L, u, knip, m, z, b))(g, v, L, U if s > 0 else 10, 1, N, 9)
                if s > 0: lijst_4()
                else: i = len(g.b.d); lijst_4(); g.b.d[i:] = [{'g': [e], 'm': [1, 0, 0, 0, 0, -1, 0, 0, 0, 0, 1, 0]} for e in json.loads(json.dumps(g.b.d[i:]))]
            p = v.buffer(-7.4, join_style=2).intersection(knip); a, _, b, _ = p.bounds; n = 3
            for i in range(n): [g.vlak(d, 2.6, 2.6) for d in delen(p.intersection(box(a+(b-a)*i/n+.15*(i > 0), 0, a+(b-a)*(i+1)/n-.15*(i < n-1), 2e3))) if d.area > 1]


def hek_4(g, x0, x1, C4, bal, laag, vakken, eind=None, dicht=1):
    """Een stuk van het hek van Gouda tussen x0 en x1, met de stijlen op C4."""
    XE = C4[-1]+14.4 if eind is not None else x1; g.vlak((x0, 946.8, XE, 1014.8), 8.7, 41)
    g.vlak((x0, 946.6, XE, 957), 47.6, 41); lijst_51(g, [(x0, 47.6), (XE, 47.6)]+([(XE, eind)] if eind is not None else []), KROON_4A)
    S = ((14.4, 13.7), (9, 47.6)); W = weg_4(x0, x1, C4, S, 8.7, eind); lijst_51(g, W, KROON_4B); lijst_51(g, W, ARCH_4)
    for c in C4: g.vlak((c-14.4, 957, c+14.4, 1014.8), 13.7, 41); g.vlak((c-9, 957, c+9, 1014.8), 47.6, 41)
    for c in C4:
        # de stijl met de vrije kolom ervoor
        vierkant_(g, c, 0, [(15, 1046), (15, 1296)]); vierkant_(g, c, 0, [(22, 1014.8), (22, 1017), [(21.6, 1017.4), (18, 1021)], (15.4, 1022), [(15.2, 1024), (14.6, 1042)], ('t', 1042.8, 1045.4, 17.6), (16, 1045.8), (15, 1047.4)])
        for a in (0, 90, 180, -90): rondom_as(g, c, 0, a, lambda: [bloemblad(g, c+x, 1042.4, l, 8, 0, 2.6, 15, .8) for x, l in ((-10.4, 15), (0, 17), (10.4, 15), (-5.2, 10), (5.2, 10))])
        g.vlak((c-15, 1048, c-11.4, 1292), 16, 0); parels(g, [(c+12.6, 1050), (c+12.6, 1291)], 3.7, 1.6, 15, 1.5); [g.vlak((c+a, 1048, c+b, 1292), 15.8, 0) for a, b in ((9.6, 10.6), (14.4, 15))]
        vierkant_(g, c, 0, [(15, 1292), ('t', 1293.8, 1297.4, 17.6), (16, 1297.8), [(16, 1298.6), (17.4, 1301), (20.4, 1302.4)], ('t', 1302.6, 1307.8, 21.8)])
        u = 37; bladkapiteel(g, c, u, 1014.8, .42); gedraaid(g, c, u, [(10.6, 1044), ('t', 1044.4, 1047.4, 13), (10.7, 1048), (11.5, 1170), (11.5, 1209.6), ('t', 1210, 1212.4, 12.2), (11.5, 1212.8), (11.4, 1292), ('t', 1293.6, 1297.4, 13.8), (12, 1297.8), [(12, 1298.6), (13, 1301), (16, 1302.4)], ('t', 1302.6, 1307.8, 17.6)]); console_4(g, c)
    for c in bal: c > x0+2 and boven_4(g, c) or c <= x0+2 and boven_4(g, x0, 2)
    for c in laag: c > x0+2 and lage_4(g, c) or c <= x0+2 and lage_4(g, x0, 2)
    R = [(x0, C4[0]-15)]+[(a+15, b-15) for a, b in zip(C4, C4[1:])]+([(C4[-1]+15, x1)] if eind is None else []); [regel_(g, a, b, 0, 9, RAIL_4) for a, b in R if b-a > 2]
    S = ((19.6, 19), (15.4, 49)); W = weg_4(x0, x1, C4, S, 9, eind); XB = C4[-1]+19.6 if eind is not None else x1; g.vlak((x0, 1307.8, XB, 1321.8), 9, 21); lijst_51(g, W, RAIL_4B, 3); [(g.vlak((c-19.6, 1307.8, c+19.6, 1462), 19, 23), g.vlak((c-15.4, 1307.8, c+15.4, 1321.8), 49, 9)) for c in C4]
    lijst_51(g, [(XB, -23), (x0, -23)] if eind is None else [(XB, -23), (x0, -23)], RAIL_4B, 3); [vak_4(g, c, box(a, 0, b, 3e3)) for c, a, b in vakken]
    S = ((19.6, 19), (11.4, 28)); lijst_51(g, weg_4(x0, x1, C4, S, 10, eind), VOET_4, 3); g.vlak((x0, 1461.6, XB, 1488.4), 10, 20); [(g.vlak((c-19.6, 1461.6, c+19.6, 1488.4), 19, 23), g.vlak((c-11.4, 1461.6, c+11.4, 1488.4), 28, 9)) for c in C4]; lijst_51(g, [(XB, -20), (x0, -20)], VOET_4, 3)


@recht(0, HOUT)
def fig_4a(g): hek_4(g, 79.5, 361.4, (167.4, 347), (79, 122.2, 213.8, 256.8, 300.3), (79, 122.2, 213.8, 256.8, 300.3), [(76.6, 79.5, 147.8), (257, 187, 327.4)], -41)


@recht(0, HOUT)
def fig_4b(g):
    """Het hek op de doorsnede, van opzij gezien: links de voorkant."""
    i = len(g.b.d); XC = 235.4; D = 509; hek_4(g, 112, XC, (167.4,), (213.8,), (213.8,), [(257, 187, XC)]); g.b.d[i:] = [{'g': [e], 'm': [0, 1, 0, D, -1, 0, 0, XC, 0, 0, 1, 0]} for e in g.b.d[i:]]
    K = lambda *p: [(D+q*x, y) for q, P in ((-1, p), (1, p[::-1])) for x, y in P]
    for v in ([(431, 946.8), (550, 946.8), (550, 1014.8), (500.3, 1014.8), (500.3, 979.4), (498.4, 975), (493, 969), (488, 965), (479.6, 958), (479.6, 957), (435, 957), (435, 951.4), (431, 949.4)],
              K((14.8, 1098.8), (14.8, 1100.6), (11.2, 1103), (11, 1105), (9, 1108), (9, 1114), (12, 1115.8), (12, 1118), (10.4, 1120), (11.6, 1122.2)), K((21.6, 1308), (21.6, 1310), (18, 1312), (18, 1316), (10.4, 1321.6), (10, 1332.4), (2.8, 1339.6), (2.8, 1382), (10, 1388), (10, 1395), (2.8, 1402), (2.8, 1446), (10, 1453), (11, 1461.6), (17.4, 1467.6), (17.4, 1473.6), (25, 1480), (28.8, 1484), (28.8, 1488.2))):
        p = Polygon(v).buffer(0).buffer(-.3, join_style=2); [plaatje(g, d, .8, .5, KOPS) for d in delen(p)]


# --- Fig. 5: het stenen koorhek van de St. Jacobskerk te Leuven ----------------------------
X_5 = 676.5


def stoel_5(g, W, P, dik=44.):
    """Een doorlopende lijst om de afgeschuinde hoek van fig. 5, met volle kern."""
    rondgang(g, W, P, N, 8); q = omtreklijn(P); m = min(0, min(u for u, _ in q))-1.4; v = Polygon([(W[0][0], dik+60), *W, (W[-1][0], dik+60)]).buffer(m, join_style=2); v = v.union(translate(v, -3, 0)).intersection(box(X_5, -99, 2e3, dik)); [plan(g, d, q[-1][1], q[0][1]) for d in delen(v)]


def scheef_52(g, x0, t, doe):
    """Teken iets recht van voren en laat het vlak daarna naar rechts wegdraaien; van voren blijft de tekening gelijk."""
    i = len(g.b.d); doe(); g.b.d[i:] = [{'g': [e], 'm': [1, 0, 0, 0, t, 1, 0, round(-t*x0, 3), 0, 0, 1, 0]} for e in g.b.d[i:]]


def herm_5(g):
    """De herme tegen de afgeschuinde hoek: een vrouw met over elkaar geslagen armen op een overhoeks geplaatste, taps toelopende schacht."""
    A, UA = 911.6, -16.; sch = lambda P: rondom_as(g, A, UA, 45, lambda: vierkant_(g, A, UA, P)); sch([(17.4, 1146), (14.8, 1184), (14.8, 1187), (15.6, 1187.4), (15.6, 1189.6), (14.2, 1190), (13.9, 1193), (14.7, 1193.4), (14.7, 1195.6), (13.3, 1196), (9.2, 1268)])
    sch([[(9.2, 1268), (10.6, 1269.4), (11.6, 1271.4)], ('t', 1271.6, 1276.4, 12.4), [(11, 1277), (9.6, 1279), (10, 1281), (14, 1282.4), (15.8, 1285), (16, 1289)], (16, 1294), (23.4, 1294.4), (23.4, 1297.4), [(22.6, 1298), (20.4, 1300)], (19.8, 1300.4), (19.8, 1303), (16.8, 1303.4), (16.8, 1370)])
    for a in (45, -45):
        rondom_as(g, A, UA, a, lambda: (rand_(g, (A-11.6, 1308.6, A+11.6, 1366), [(0, 0), (0, .9), (1.6, .9), (2.2, 0)], UA+16.8, 1, N, 1)))
    def stuk():
        U = -9.4
        # kapiteel met twee krullen boven het hoofd
        g.vlak((895, 1045.4, 939, 1049), U+13, 12); g.vlak((901, 1049, 935, 1060), U+8, 12); [krul(g, x, 1052, 6.6, q, 90, 1.6, .3, [(x-q*14, 1046.8), (x-q*5, 1045.8)], U+12) for x, q in ((899.6, -1), (936, 1))]; eieren(g, [907+5.4*i for i in range(5)], 1049, 1054.6, 4.6, U+8, 2.4)
        vak = (888, 1058, 958, 1146); k = Klei(vak, .5); k.streng([(921.6, 1094), (921.6, 1078)], 11, 13, 6); k.vorm(Polygon(vloei([(903, 1090), (914, 1085), (928, 1084), (939, 1087), (944, 1096), (940, 1112), (937, 1128), (940, 1144), (898, 1144), (903, 1130), (904, 1114), (900, 1100), (903, 1090)], 5)).buffer(0), 13, 8)
        [k.bol(x, 1104, 7, 7.4, 18.4) for x in (914.4, 930.6)]; k.groef([(921.6, 1112), (922, 1128), (922, 1138)], 3, 2.4); k.bult(922, 1133, 1.8, 1.8, -3)
        k.streng(vloei([(903, 1093), (899.6, 1104), (898.6, 1116)], 6), 10.6, 15.4, 7, 9.6); k.streng(vloei([(898.6, 1117), (902, 1124), (911, 1121), (921, 1112), (930, 1105.4)], 6), 11, 20, 12, 5.4); k.streng(vloei([(940, 1092), (946, 1101), (950, 1110)], 6), 10, 15, 7, 9); k.streng(vloei([(950, 1111), (945.4, 1123), (937, 1118), (930, 1110), (925, 1104.6)], 6), 9.6, 18.4, 11, 5)
        for x, y, a in ((931, 1104.6, -30), (924.4, 1104, 220)): [k.streng([(x, y+1.2*j), (x+5*math.cos(math.radians(a+10*j)), y+1.2*j+4*math.sin(math.radians(a+10*j)))], 1.8, 20-abs(j)*.4, 12, 1.2) for j in (-1, 0, 1, 2)]
        k.streng(vloei([(898, 1096), (906, 1092), (916, 1097), (928, 1098), (941, 1093)], 6), 10, 19.4, 12, 9); [k.groef(vloei([(898+i, 1093+2.4*i), (907+i*.4, 1090.6+2.4*i), (916, 1094+2.2*i), (928, 1095.6+2*i), (941-i, 1090.6+2.4*i)], 6), 1.7, 3.4, 8) for i in range(3)]
        for q, L in ((-1, ((914.6, 1062), (908, 1068), (911, 1076), (904.6, 1084))), (-1, ((912, 1060), (904.6, 1066), (906.6, 1074), (901.6, 1080))), (1, ((929, 1062), (934.6, 1068), (931.6, 1075), (936, 1081)))): k.streng(vloei(L, 6), 6, 13, 7, 3)
        for i in range(6): k.groef(vloei([(911-i*1.7, 1061+1.4*i), (906-i*1.2, 1069), (908.6-i*1.2, 1077), (903-i*.5, 1085)], 5), 1.3, 2.6, 6)
        doe = lambda: k.klaar(g, U, N, .55, None, 1, 4, 3); tweezijdig(g, U, doe); kop(g, 922, 1071, 19, U+8, 'golf')
        # de gordel met krullen, het masker en de afhangende doek
        [krul(g, x, 1147, 6.4, q, 90, 1.6, .3, vloei([(x-q*16, 1143), (x-q*8, 1141), (x, 1140.6)], 4), U+15) for x, q in ((903, -1), (939.6, 1))]; g.vlak((900, 1141, 942, 1152), U+15, 12); g.vlak((919.6, 1140, 931, 1160), U+17.6, 10); inzet(g, (921.4, 1147, 929.2, 1156), U+17.6, [(0, 0), (0, .8), (1, .8), (1.2, 0)], .4, N, 1); krul(g, 925, 1143.4, 3, 1, 90, 1.4, .3, None, U+18)
        k = Klei((889, 1151, 946, 1198), .46)
        for P, b, t in ((((897.6, 1152), (896, 1164), (895.6, 1177)), 7, 8), (((900.4, 1152), (900.6, 1166), (899.4, 1178)), 5, 9.4), (((938.6, 1152), (938, 1160), (941, 1166)), 5, 8), (((936, 1156), (938, 1170), (941.4, 1183)), 5.4, 9), (((914, 1158), (917, 1170), (921.4, 1181)), 5, 9), (((912, 1158), (906, 1166), (905, 1178)), 5, 8)): k.streng(vloei(P, 6), b, t, 2, b*1.25); k.groef(vloei(P, 6), 1.2, 2.6, 2)
        k.bol(913, 1160, 5.6, 5, 11); [k.groef([(908, 1158+3*i), (918, 1157+3*i)], 1.2, 2, 4) for i in range(3)]
        for x, y in ((896, 1186), (940, 1190)): k.bol(x, y-5, 3.4, 3, 8); [k.streng([(x, y-4), (x+1.8*j, y+8)], 1.8, 6.6, 2) for j in (-1.6, -.6, .4, 1.4)]
        k.klaar(g, U+7, N, .45, None, 1, 6, 1); kop(g, 925.6, 1168.4, 12, U+15, 'blad', baard=.6, vrouw=0)
        roosje(g, 921.6, 1204.6, 4.6, 6, U+10)
        for P, Q in ((((927, 1202), (934, 1201.6), (939, 1208), (938.4, 1216), (931.6, 1229), (926, 1241)), ((930, 1208.6), (932.4, 1212), (931, 1220), (928, 1226))), (((907, 1202), (897, 1200.6), (890.4, 1206), (891.4, 1216), (898, 1230), (905, 1244)), ((902.6, 1207.6), (899, 1212), (901, 1219), (905.4, 1225)))):
            v = Polygon(vloei(P, 6)).buffer(0).difference(Polygon(vloei([*Q, Q[0]], 5)).buffer(0)); [plaatje(g, d, 6, U+3, N) for d in delen(v)]
    scheef_52(g, 911.6, .75, stuk)


@recht(0)
def fig_5(g):
    D = 44.; hoek = lambda a, b, e, f, c0, c1: [(c1, D), (c1, round(c1-c0-f, 2)), (c0, -f), (b, -f), (b, -e), (a, -e), (a, 0), (X_5, 0)]
    W5 = hoek(889.7, 900, 3, 6, 907, 932)
    # borstwering, kroonlijst, fries en architraaf
    g.vlak((X_5, 989, 900, 997.4), 0, D); g.lijst([(X_5, 991.4), (900, 991.4), (900, 989)], [(0, 0), (0, 3.4), (2.4, 3.4), (2.4, 0)], 0, 0, N, 1)
    v = lambda a: [(907-a, D), (907-a, -8-a*.4), (907+a*.2, -8-a), (932+a, 17-a), (932+a, D)]; plan(g, [(900, D), (900, -8), (907, -8), (932, 17), (932, D)], 997, 970); rondgang(g, [(932, D), (932, 17), (907, -8), (900, -8), (900, D)], [(9, 961), (9, 964), [(8.4, 964.4), (6, 966), (1.6, 968.4)], (1, 968.8), (1, 970.4)])
    stoel_5(g, W5, [(20.8, 997), (20.8, 999.6), [(20.2, 1000), (17, 1002), (12, 1006.4)], (10.6, 1006.8), (8.4, 1007.2), (8.4, 1010), [(7.6, 1010.4), (6, 1012), (1.6, 1015)], (0, 1015.4), (0, 1016.4)]); stoel_5(g, W5, [(0, 1016), (0, 1036.6)]); stoel_5(g, W5, [(9.6, 1036.4), (9.6, 1037.8), [(9, 1038.2), (6, 1040.6)], (5, 1041), (5, 1045.8)])
    # de bogen met de getande rand
    C5 = [702.3, 755.8, 808.7, 863.3]; Y = 1072.8; g.vlak((X_5, 1045.6, 893, 1049), -1, 26); kn = box(X_5, 1045.6, 892, Y)
    for c in C5:
        lob = unary_union([Point(c, Y).buffer(14.6, quad_segs=24)]+[Point(c+14.9*math.cos(math.radians(a)), Y-14.9*math.sin(math.radians(a))).buffer(2.75, quad_segs=14) for a in [10+20*i for i in range(9)]]); bg = lambda r: Point(c, Y).buffer(r, quad_segs=40); [plaatje(g, d, 6, -9, N) for d in delen(bg(18.6).difference(lob).intersection(box(0, 0, 2e3, Y)))]
        for r0, r1, u in ((24.4, 20.4, 2.4), (20.6, 18, -1.4)): [g.vlak(d, u, 20) for d in delen(bg(r0).difference(bg(r1)).intersection(box(c-26.6, 0, c+26.6, Y)).intersection(kn))]
    zw = kn.difference(unary_union([Point(c, Y).buffer(22, quad_segs=40) for c in C5])); [g.vlak(d, -3, 20) for d in delen(zw) if d.area > 4]
    for c in (X_5, 729.1, 782.3, 836, 890.5):
        k = Klei((c-17, 1046, c+17, 1073), .42); k.beperk(zw.buffer(-.4).intersection(box(X_5, 0, 891.6, 2e3)))
        for x, y, b in ((-12, 1050.6, 5), (12, 1050.6, 5), (-7.6, 1055, 5), (7.6, 1055, 5), (-4, 1049.4, 5), (4, 1049.4, 5), (0, 1050, 5.4)): k.blad(vloei([(c+x*.1, 1066), (c+x*.5, 1059), (c+x, y)], 6), b, 3.4, .5, .9, .5, .36, 3)
        k.bol(c, 1063, 2.4, 2.6, 4); k.klaar(g, -3, N, .36, None, 1, 6, 1)
    # de gecanneleerde kolommen
    for c, half in ((X_5, 2), (729.8, None), (782.8, None), (836.7, None), (890.6, -1)):
        u = -11; f = (0, 0, half) if half else None; h = half or 0; a, b = (c if half == 2 else c-15, c if half == -1 else c+15); omtrek(g, a, b, -u-12, -u+12, [(0, 1072.8), (0, 1075.4), [(-.2, 1075.8), (-2.6, 1077.8)], (-2.8, 1078.2), (-2.8, 1079.6), (-4, 1080)], 0 if half == 2 else 1, 0 if half == -1 else 1)
        gedraaid(g, c, u, [(11, 1080), (11, 1082.4), [(10.6, 1083), (9, 1085.4), (7.6, 1087)], (7.5, 1091.6), ('t', 1092, 1095, 9.2), (8, 1095.4), (8, 1100)], f); schacht_(g, c, 1351.6, 1100, 11.6, 8.3, u, 16, .09, 0, 1346, 1104, h, 0)
        gedraaid(g, c, u, [(12, 1350.6), ('t', 1352, 1357, 14.3), (11.6, 1357.4), [(11.4, 1358), (11.4, 1359.4), (13, 1361)], ('t', 1361.2, 1366, 15.4)], f); g.vlak((a-(half != 2)*1.4, 1366, b+(half != -1)*1.4, 1369), u+16.6, 28)
    plan(g, [(891.4, D), (891.4, 0), (901, 0), (918, 17), (918, D)], 1369, 1045.6); g.vlak((892, 1048, 896, 1365), 1.8, 0)
    # dorpel, borstwering en plint
    Wd = [(943.5, D), (943.5, 33.9), (906.6, -3), (896.6, -3), (896.6, 0), (X_5, 0)]
    stoel_5(g, Wd, [(-8, 1368.6), [(-7.4, 1369), (-3, 1370.8)], (-1, 1371.2), (-1, 1377.4), [(0, 1377.8), (5, 1382), (10, 1385)], (12, 1385.4), (23, 1385.8), (23, 1388.4), [(22, 1389), (19.6, 1392), (16.8, 1394.6)], (14.8, 1395), (14.8, 1403.6), (8.4, 1404), [(8.2, 1404.6), (7, 1407), (2, 1410.4)], (0, 1410.8), (0, 1411.6)])
    stoel_5(g, Wd, [(0, 1411.4), (0, 1452.4)]); g.vlak((846.4, 1412, 847.2, 1452), .5, 0)
    stoel_5(g, Wd, [(0, 1452), [(1.4, 1453), (4.4, 1456), (4.6, 1458.6), (1.6, 1462)], (.4, 1462.6), (.4, 1467), (7, 1467.4), [(9, 1468.4), (12.4, 1472), (18, 1475.6)], (20.6, 1476), [(23, 1477), (27, 1480.4)], (28.4, 1481), (28.4, 1490.8)]); herm_5(g)


@blad(B_52, 'Afsluithekken (koorhekken)', (14, 4), 1559)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4a, fig_4b, fig_5): f(g)
