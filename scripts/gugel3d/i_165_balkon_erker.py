"""Gugel, plaat IV.27: een houten balkon onder de top van een sparrendak, met details van de windveer en de leuning, en een erker in renaissancestijl
op stenen consoles. De erker is één model: figuur 4 toont het van voren, figuur 6 dezelfde helft van opzij en figuur 5 de snede door het venster."""
from i_163_loges import *

B_165 = '199L'
schuif, maat = affinity.translate, affinity.scale


def zij_165(g, x0, x1, v, mat=HOUT):
    """Een plank haaks op de muur, van x0 tot x1; v = een vlak in (uit, y)."""
    zijwand_78(g, x0, 0, 1, lambda: st(g, maat(v, -1, 1, origin=(0, 0)), 0, x1-x0, mat))


def spiegel_165(P, c): return [*P, *[(2*c-x, y) for x, y in P[::-1]]]


def ring_165(g, x, y, R, r, a, e, mat=HOUT): st(g, Point(x, y).buffer(R, 12).difference(Point(x, y).buffer(r, 12)), a, e, mat)


# ---- de windveer met zijn uitgezaagde kam, in de maten van figuur 2 ----
STAP_165 = (38.5, -40.)


def kam_165(n0, n1):
    """De kam op de windveer: een rij trapsgewijze vaantjes op een doorlopende strook; vaantje 0 begint op (260, 291)."""
    e = Polygon([(0, 0), (7.5, 0), (7.5, 2), (10.5, 2), (10.5, 0), (17, 0), (17, 8), (40, 8), (40, 18), (37, 18), (30.5, 23), (25, 18), (17, 18), (17, 24), (23, 31), (17, 38), (17, 52), (7, 62), (7, 18), (0, 18)]).union(Polygon([(26, 28), (39, 28), (39, 40), (26, 52)]))
    s = Polygon([(-6, 68), (39*(n1-n0), 68-40.4*(n1-n0)), (39*(n1-n0), 92-40.4*(n1-n0)), (-6, 92)])
    return schuif(unary_union([schuif(e, i*STAP_165[0], i*STAP_165[1]) for i in range(n1-n0)]+[s]), 260+n0*STAP_165[0], 291+n0*STAP_165[1])


def band_165(x0, x1, o0, o1):
    """Een strook langs de windveer, van o0 tot o1 onder zijn onderkant (in de hoogte gemeten)."""
    f = lambda x: 367.5-(x-300)*1.0285
    return Polygon([(x0, f(x0)+o0), (x1, f(x1)+o0), (x1, f(x1)+o1), (x0, f(x0)+o1)])


def veer_165(g, x0, x1, knip):
    """De windveer voor de kam: een plank met een geschaafde onderkant en twee lijstjes erboven."""
    for o0, o1, a, e in ((-28, 0, 5, 9), (-26, -10, 9, 11), (-36, -29, 5, 13), (-46, -38, 5, 10), (-29, -28, 5, 7)): st(g, band_165(x0, x1, o0, o1).intersection(knip), a, e)


# ---- figuur 2: het voeteinde van de spar ----
def acroterie_165():
    """De uitgezaagde hoekversiering met de rozet; de openingen zijn doorgezaagd."""
    c = Point(158, 380); v = Polygon(omtreklijn([(98, 294), (112, 307), [(110, 311), (113, 315), (117, 317), (121, 315)], (132, 328), (158, 380), (98, 380), (98, 333), [(104, 331), (105, 326), (98, 321)]])).union(c.buffer(60, 24)).union(Polygon(omtreklijn([(180, 330), (199, 341), (207, 334), [(215, 343), (232, 348), (248, 343), (258, 333), (262, 327)], (268, 334), (290, 340), (205, 430), (160, 438)])))
    G = [Point(114, 339).buffer(6, 8).difference(LineString([(106, 345), (122, 333)]).buffer(1.6))]
    for i in range(8):
        r = lambda q: affinity.rotate(q, 45*i, origin=(158, 380)); G.append(r(Point(158, 347).buffer(11.2, 10).union(Polygon([(150, 353), (166, 353), (162, 361.5), (154, 361.5)])).difference(Polygon([(155, 364), (161, 364), (161, 355), (158, 350), (155, 355)]))))
    G += [unary_union([Point(p).buffer(6, 8) for p in ((229, 358), (243, 361), (235, 372))]), Polygon([(250, 353), (258, 346), (264, 350), (256, 357)])]
    return v.difference(unary_union(G))


def fig_2(g):
    knip = Polygon([(90, 200), (372, 200), (392, 262), (392, 300), (330, 380), (205, 444), (90, 444)]); st(g, unary_union([acroterie_165(), kam_165(0, 3).intersection(Polygon([(230, 200), (372, 218), (392, 262), (392, 420), (230, 420)]))]).buffer(.01), 0, 5)
    veer_165(g, 168, 392, knip); c = (158, 380); ring_165(g, *c, 60, 56.4, 5, 7.4); ring_165(g, *c, 19, 15.6, 5, 7.6); st(g, Point(c).buffer(12.4, 12), 5, 7); bol(g, *c, 6, 6, hoog=4, uit=7, mat=HOUT); [bol(g, 158+8.6*math.cos(k*math.pi/4), 380+8.6*math.sin(k*math.pi/4), 2, 2, hoog=1.4, uit=7, mat=HOUT) for k in range(8)]
    st(g, omtreklijn([(158, 444.4), (197, 444.4), (197, 482), (187, 475), [(190, 470), (189, 461), (182, 457), (174, 458), (169, 465)], (158, 452)]), 0, 5); st(g, Polygon(omtreklijn([(204.4, 453), (214, 453), (214, 443), (224, 443), (224, 434), (233, 434), [(229, 428), (230, 421), (238, 416), (246, 417)], (249, 421), (249, 400), (204.4, 436)])).difference(band_165(150, 300, -80, .2)), 0, 5)
    A = -92; st(g, (197.4, 439, 204, 511), A, 3); [st(g, (197, y0, 204.4, y1), 3, 4.4) for y0, y1 in ((446, 449), (454, 462), (481, 485), (491, 502), (506, 511))]
    st(g, band_165(252, 385, -36, -4), -18, -3); [st(g, band_165(252, 385, -36, -4), a, a+13) for a in (-88, -53)]                    # de sparren achter de windveer
    f = lambda x, o: 367.5-(x-300)*1.0285+o; dakvlak_12(g, [(186, A, f(186, -38)), (186, -.6, f(186, -38)), (384, -.6, f(384, -38)), (384, A, f(384, -38))], 3, HOUT, (24, 26, 'recht'))
    st(g, (108, 430, 196.6, 436), A, -1); st(g, (106, 356, 112, 430), A, -1); st(g, (112.4, 427, 196, 429.6), A, -1, LOOD); st(g, (112.4, 356, 114.4, 427), A, -1, LOOD); st(g, [(186, 429), (196, 429), (196, f(196, -38)), (190, f(190, -38)), (190, 424)], A, -1, LOOD)   # de goot die de versiering afsluit
    st(g, (315, 330, 343, 357), A, 2); [st(g, v, A, e) for *v, e in ((313.4, 357.3, 344.6, 361, 4), (313.4, 361.3, 344.6, 366, 3), (313.4, 366.3, 344.6, 375, 5))]; ring_165(g, 330, 347, 8, 6, 2, 3.4); ring_165(g, 330, 347, 4, 1.4, 2, 3)
    st(g, (318, 375.3, 338, 431), -26, 1); [st(g, (317.4, y0, 338.6, y1), 1, 3) for y0, y1 in ((389, 398), (413, 420), (425, 431))]


# ---- figuur 3: de leuning en de console ----
def balk_165():
    """De kop van een vloerbalk met zijn gezwaaide neus, van opzij."""
    return Polygon(omtreklijn([(817, 439.4), (986.6, 438.4), (986.6, 470), (868, 470), (861, 476), [(855, 464), (853, 465), (851, 471), (846, 476), (838, 477.6), (832, 473), (829.6, 465), (831, 459)], (828, 458), (830, 453), (830, 449), (821, 449)]))


def steun_165(rand=0):
    """De console onder de vloerbalk, met een vierpas; `rand` geeft het opliggende boordje om de opening."""
    v = Polygon(omtreklijn([(870, 470.4), (986.6, 470.4), (986.6, 541), (984, 535), (976, 529), [(979, 526), (977, 519), (971, 515), (965, 517)], (962, 520.5), (956, 517), [(945, 521), (930, 524), (917, 523), (903, 517), (890, 508)], (881, 500), [(883.6, 495), (881, 489), (875, 487)], (872.6, 490), (858, 471)]))
    gat = unary_union([Point(928, 497).buffer(13.4, 12), Point(910, 497).buffer(6, 8), Point(946, 497).buffer(6, 8)]); return gat.buffer(3).difference(gat) if rand else v.difference(gat)


def fig_3(g):
    D = 96.; sn = lambda v, a=0.: (st(g, Polygon(omtreklijn(v)), -D, -a-1), st(g, Polygon(omtreklijn(v)), -a-1.2, -a, KOPS))
    sn([(812, 290), (816, 286), (848, 286), (853, 290), (853, 295), (848, 298), (847, 309), (840, 310), (836, 316), (832, 310), (819, 309), (818, 298), (812, 296)]); sn([(819, 404), (832, 402), (835, 397), (841, 397), (843, 402), (847, 404), (847, 420), (819, 420)]); sn([(833.6, 316.4), (840.4, 311.4), (840.4, 396.6), (835.4, 396.6), (833.6, 399)])
    sn([(812, 427), (988, 424), (988, 438), (815, 439), [(813, 434), (810, 432), (808, 435), (806.6, 431), (808, 428)]]); sn([(837, 439.6), (843.4, 439.6), (843.4, 491), (837, 491)])
    a, b = 34., 62.; paal = [(819, 212), (847, 212), (847, 246), (843, 248.6), [(840, 250), (838, 255), (840, 260), (845, 263)], (847, 264), (847, 285.6), (819, 285.6), (819, 264), [(825, 262), (828, 256), (826, 250), (821, 248.6)], (819, 246)]
    st(g, Polygon(omtreklijn(paal)), -b, -a); st(g, box(819.6, 316.4, 833, 401.6).union(box(841, 312, 846.6, 401.6)), -b, -a)
    for y0, y1, x in ((264, 285.6, 812.4), (298.4, 312, 812.4), (312.4, 317, 811), (317.4, 322, 811.6), (322.4, 387, 812.4), (387.4, 392, 811.6), (392.4, 396, 811), (396.4, 425.6, 812.4)): st(g, (x, y0, 819, y1), -b+6, -a-6)
    st(g, (819, 420.4, 847, 425.6), -b, -a); j = balk_165().difference(box(836.6, 430, 843.8, 500)); st(g, j, -b-4, -a+4); st(g, (846, 446, 986, 451), -a+4, -a+6); st(g, steun_165(), -b, -a); st(g, steun_165(1), -a, -a+1.6); st(g, Polygon([(884, 503), (890, 508), (903, 517), (917, 523), (930, 524), (945, 521), (956, 517), (952, 515), (944, 518), (930, 520), (918, 519), (905, 514), (893, 505), (887, 500)]), -a, -a+1.6)
    g.baksteen((988.6, 300, 1022, 566), 19, 34, uit=-.3, diep=D-.3, voeg=1.6)


# ---- figuur 1: het balkon onder de topgevel ----
C_165, S_165, V_165 = 555.6, .4725, 706.                                      # de as, de verkleining van de doorsnede en de bovenkant van de vloer
u_165 = lambda x: (987-x)*S_165


def klein_165(v):
    """Een vlak uit figuur 3 op de maat van figuur 1, als (uit, y)."""
    return affinity.affine_transform(v, [-S_165, 0, 0, S_165, 987*S_165, V_165-425.6*S_165])


def paal_165(g, x, y0):
    """Een stijl met kralen, een getailleerde schacht en een voet, tot onder het dak."""
    w = omtreklijn([(6.4, y0), (6.4, 483), ('t', 484, 491, 6.6), (4, 492.6), ('t', 494, 501, 6.6), (4, 503), (3.6, 506), (4.8, 560), (5.6, 610), [(6.4, 616), (5.6, 621), (3, 624)], (6.4, 630), (6.4, 706)])
    st(g, [(x-a, y) for a, y in w]+[(x+a, y) for a, y in w[::-1]], 66, 79); st(g, (x-4.6, 631, x+4.6, 705.6), 79, 82.4); [st(g, (x-5.4, a, x+5.4, b), 79, 83.6) for a, b in ((636, 640), (651, 654), (688, 691), (700, 705.6))]


def ladder_165(g, v, stap, b, u):
    """Een ruitvormig latwerk in een veld: de ene richting ligt voor, de andere halfhouts erachter."""
    x0, y0, x1, y1 = v.bounds
    for k in (1, -1):
        L = [LineString([(x-400, 447+k*-400), (x+400, 447+k*400)]).buffer(b/2, cap_style=2) for x in np.arange(x0-200+9.5, x1+200, stap)]
        for q in delen(unary_union(L).intersection(v)): q.area > 1 and st(g, q, u+(0 if k > 0 else .5), u+(2.6 if k > 0 else 3.4))


def fig_1(g):
    """Het balkon met zijn leuning en consoles, het houtwerk in de top en het overstekende dak."""
    c = C_165; f = lambda x, o=0.: 834.-x+o; gevel = Polygon([(352, 790), (352, f(352, 2)), (c, f(c, 2)), (2*c-352, f(352, 2)), (2*c-352, 790)]); G = [box(413, 466, 470, 706), box(487, 466, 2*c-487, 706), box(2*c-470, 466, 2*c-413, 706)]
    g.baksteen((352, 278, 2*c-352, 790), 128, 10, gaten=G, uit=0, diep=16, voeg=.7, buiten=gevel)
    for q in G:
        x0, y0, x1, y1 = q.bounds; W = [gat_rond(x0+7, y0+8, x1-7, 640, 9), box(x0+7, 646, x1-7, 700)] if x1-x0 < 80 else [w for a, b in ((x0+7, c-6), (c+6, x1-7)) for w in (gat_rond(a, y0+8, b, 612, 9), box(a, 618, b, 640), box(a, 646, b, 700))]
        st(g, q.buffer(-.4), -11, -2, HOUT, W); st(g, q.buffer(-3), -8, -7, GLAS); [rand_78(g, w.buffer(1.8), 1.8, -2, 1.4) for w in W]
    dwars_78(g, 389, 2*c-389, [(706, 0), (706, 82), (707, 84), (708.6, 84.6), (709.6, 83.4), (710.6, 81.6), (712.2, 81), (712.2, 0)])
    for x in (402.5, 479, c, 2*c-479, 2*c-402.5):
        zij_165(g, x-8.6, x+8.6, klein_165(balk_165())); zij_165(g, x-6.6, x+6.6, klein_165(steun_165()))
        for s in (-6.6, 6.6): zij_165(g, x+min(s, s*1.16), x+max(s, s*1.16), klein_165(steun_165(1)))
        st(g, (x-9, 716, x+9, 718), 0, 60)
    for a, b in ((411.4, 470), (487.8, c-8.8), (c+8.8, 2*c-487.8), (2*c-470, 2*c-411.4)):
        m, w = (a+b)/2, (b-a)/2; P = [(m-w, 712.6), (m-w, 725), (m-w+6, 725), (m-w+6, 728), [(m-w+4, 731), (m-w+7, 734)], (m-w+4, 736), (m-w+8, 739), (m-w+12, 736), [(m-w+13, 731), (m-w+16, 727), (m-w+20, 724.6)], [(m-w+24, 723), (m-8, 721.6)]]; st(g, omtreklijn(P)+[(2*m-x, y) for x, y in omtreklijn(P)[::-1]], 68, 71)
    for a, b in ((410, 472.6), (485.6, 549.4)):
        beide(g, c, lambda: leuning_165(g, a, b))
    beide(g, c, lambda: (paal_165(g, 404, f(404, 6)), paal_165(g, 479, f(479, 6)))); st(g, (c-6.2, 638, c+6.2, 706), 66, 79); st(g, (c-4.6, 640, c+4.6, 705.6), 79, 82.4); [st(g, (c-5.4, a, c+5.4, b), 79, 83.6) for a, b in ((640, 644), (651, 654), (688, 691), (700, 705.6))]
    for x, k in ((476.6, -1), (2*c-476.6, 1)): zijwand_78(g, x, 65.8, k, lambda: leuning_165(g, 0, 65.4))                  # de leuning langs de zijkanten
    beide(g, c, lambda: top_165(g, f)); dak_165(g, f); maker_165(g)


def leuning_165(g, a, b):
    """Een vak van de leuning: twee uitgezaagde panelen tussen een geprofileerde boven- en onderregel."""
    dwars_78(g, a, b, omtreklijn([(u_165(847), 651), (u_165(847), 648), (63.4, 646), (63.4, 643), (65, 640), (81, 640), [(82.6, 641.6), (82.6, 645), (80, 646.4)], (79, 651)]), HOUT, 1); dwars_78(g, a, b, [(66, 692.6), (79, 692.6), (80.6, 695), (80.6, 698), (79, 700), (79, 703.6), (66, 703.6)], HOUT, 1); m = (a+b)/2
    for x0, x1 in ((a, m-.6), (m+.6, b)):
        x = (x0+x1)/2; gat = unary_union([Polygon([(x-4.4, 662), (x+4.4, 662), (x+4.4, 667), (x+8, 672), (x+4.4, 677), (x+4.4, 682), (x-4.4, 682), (x-4.4, 677), (x-8, 672), (x-4.4, 667)]), *[Polygon([(x, y-2.6), (x+2.6, y), (x, y+2.6), (x-2.6, y)]) for y in (657.4, 687)]]); q = box(x0+.6, 651.4, x1-.6, 692.2)
        st(g, q, 69.6, 72.4, HOUT, [gat]); rand_78(g, q, 2.4, 72.4, 2.4)


def top_165(g, f):
    """De linkerhelft van het houtwerk in de top: de regel met zijn kop, het latwerk, het smalle paneel en de windveer."""
    c = C_165; st(g, box(372, 450, 500, 461).union(Point(500, 455.5).buffer(5.5, 8)).union(box(500, 450, 508, 461)), 67, 80.6); st(g, Point(479, 455.5).buffer(9.4, 12), 80.6, 82.6); st(g, (411, 461.4, 472, 464), 68, 78); [st(g, (x-5, 450.6, x+5, 461), 0, 66) for x in (404, 479)]
    v = Polygon([(411, 449.4), (411, f(411, 8)), (472, f(472, 8)), (472, 449.4)]); rand_78(g, v, 3.6, 70, 5); ladder_165(g, v.buffer(-3, join_style=2), 21, 3, 70.6)
    gaten = [Polygon(omtreklijn([(498, 389), (498, 370), [(499, 365), (501.4, 361), (504, 365)], (505, 370), (505, 389)])), Polygon([(501.5, 392), (506, 397), (501.5, 402), (497, 397)]), box(498, 405, 505, 427)]; st(g, (494, f(494, 8), 509, 431), 70, 76, HOUT, gaten); st(g, (486, f(486, 8), 493.6, 449.6), 70, 74)
    st(g, omtreklijn([(494, 431.4), (507, 431.4), [(512, 433), (517, 438), (517.6, 444), (513, 449.4)], (494, 449.4)]), 70, 77)
    st(g, LineString([(489, f(489, 14)), (548, f(548, 14))]).buffer(4.4, cap_style=2), 70, 76.4)                                    # de schoorplank onder de windveer
    st(g, omtreklijn([(504, 353), (546, 311), (546, 322), [(550, 327), (551, 333), (549, 337)], [(550, 342), (546, 346), (541, 344), (540, 339)], [(536, 338), (533, 333), (529, 331)], (508, 353)]), 70.4, 74.4)
    p = lambda n0, n1: affinity.affine_transform(kam_165(n0, n1), [.4909, 0, 0, .477, 437-260*.4909, 346-291*.477]).intersection(Polygon([(330, 455), (366, 491), (c, 300), (c, 230)]))
    w = lambda o0, o1: Polygon([(350+o0/2, 484+o0/2), (c, f(c, o0)), (c, f(c, o1)), (350+o1/2, 484+o1/2)])
    st(g, p(-5, 6), 84, 86.4); [st(g, w(o0, o1), a, e) for o0, o1, a, e in ((-13.4, 0, 84, 89), (-12, -4.6, 89, 90), (-17.2, -13.9, 86.4, 91), (-22, -18, 86.4, 89.4))]; st(g, w(-15, -2), 79.4, 83.6)


def dak_165(g, f):
    """De dakschilden met leien, de nok, en de gordingen die het overstek dragen."""
    c = C_165; Q = [(350, -40, f(350, -16)), (350, 83.6, f(350, -16)), (c, 83.6, f(c, -16)), (c, -40, f(c, -16))]
    dakvlak_12(g, Q, 2.6, HOUT, (13, 12, 'recht')); dakvlak_12(g, [(2*c-x, u, y) for x, u, y in Q][::-1], 2.6, HOUT, (13, 12, 'recht')); stang_78(g, (c, -40, f(c, -19)), (c, 83, f(c, -19)), 2.4, LOOD)
    st(g, [(c, f(c, -12)), (c+8, f(c, -4)), (c+8, 294), (c-8, 294), (c-8, f(c, -4))], 0, 79)
    for a in (14, 46): beide(g, c, lambda: st(g, [(350, 471), (c, f(c, -13)), (c, f(c, -3)), (352, 482)], a, a+8))


def maker_165(g):
    """Het makelaarswerk op de top: gekruiste latten met ronde koppen, een ruit met een vierpas, en de knoop op de nok."""
    c = C_165; U = 91.4; r = lambda *P: LineString(P).buffer(4.2, cap_style=2).union(unary_union([Point(p).buffer(6, 9) for p in P if p[1] < 262]))
    for i, P in enumerate((((c-17, 184), (c+53.4, 254)), ((c+17, 184), (c-53.4, 254)), ((c-53, 219), (c-3, 270)), ((c+53, 219), (c+3, 270)))): st(g, r(*P), U-2.6-(i % 2)*.5, U+2-(i % 2)*.5); st(g, LineString(P).buffer(2.4, cap_style=1), U, U+3-(i % 2)*.5)
    for x, y in ((c, 201), (c-35, 236.6), (c+35, 236.6)): st(g, Point(x, y).buffer(7.6, 10), U, U+4); ring_165(g, x, y, 6, 3.6, U+4, U+5.4); bol(g, x, y, 2.6, 2.6, hoog=2, uit=U+4, mat=HOUT)
    d = Polygon([(c, 209), (c+27.6, 236.6), (c, 264), (c-27.6, 236.6)]); gat = unary_union([Point(c+a, 236.6+b).buffer(6.4, 8) for a, b in ((0, -12), (0, 12), (12, 0), (-12, 0))]+[Polygon([(c-6, 236.6), (c, 230.6), (c+6, 236.6), (c, 242.6)])]).difference(Point(c, 236.6).buffer(5, 8)); st(g, d, U-2.4, U+.4, HOUT, delen(gat)); rand_78(g, d, 2.6, U+.4, 1.4); ring_165(g, c, 236.6, 4.6, 2.6, U+.4, U+2)
    st(g, Point(c, 272).buffer(15.8, 16), 80, U+4); ring_165(g, c, 272, 15.8, 12.6, U+4, U+6.4); ring_165(g, c, 272, 9.4, 6.6, U+4, U+6.4); bol(g, c, 272, 5, 5, hoog=4, uit=U+4, mat=HOUT)
    ring_165(g, c, 311, 16, 11.6, 71, 78); st(g, unary_union([LineString([(c+a*12, 311+b*12), (c, 311)]).buffer(1.5, cap_style=2) for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0))]+[Point(c+a*6, 311+b*6).buffer(2.6, 6) for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0))]), 73, 76)
    st(g, spiegel_165([(c-3, 326), (c-2.4, 341), (c-6.4, 349), (c-3, 353), (c-1.4, 358), (c-4, 364), (c-1.6, 369)], c), 71.4, 76); st(g, (c-6, 292, c+6, 296), 71, 77)


# ---- figuur 4, 5 en 6: de erker ----
C4_165 = 555.


def bullen_165(g, v, u, midden=(), p=9.3, k=7.7, h=19.):
    """Glas in lood: een rand van ronde ruitjes om een veld van staande zeskanten, met grotere ronde ruiten in het midden."""
    x0, y0, x1, y1 = v; nx, ny = max(2, round((x1-x0)/p)), max(3, round((y1-y0)/p)); px, py = (x1-x0)/nx, (y1-y0)/ny; r = min(px, py)*.44; L = []
    P = [(x0+px*(i+.5), y) for i in range(nx) for y in (y0+py/2, y1-py/2)]+[(x, y0+py*(j+.5)) for j in range(1, ny-1) for x in (x0+px/2, x1-px/2)]; b = box(x0+px, y0+py, x1-px, y1-py)
    n, m = max(1, round((b.bounds[2]-b.bounds[0])/k)), max(1, round((b.bounds[3]-b.bounds[1])/h)); w, q = (b.bounds[2]-b.bounds[0])/n, (b.bounds[3]-b.bounds[1])/m; t = min(4., q*.24)
    for i in range(n):
        for j in range(m): a, e = b.bounds[0]+(i+.5)*w, b.bounds[1]+j*q; L.append(LineString([(a, e), (a+w/2, e+t), (a+w/2, e+q-t), (a, e+q), (a-w/2, e+q-t), (a-w/2, e+t), (a, e)]))
    weg = unary_union([Point(a, e).buffer(R, 12) for a, e, R in midden]) if midden else Polygon()
    vol = unary_union([l.buffer(.42, cap_style=2, join_style=2) for l in L]).difference(weg); rond = unary_union([Point(a, e).buffer(R+.5, 12).difference(Point(a, e).buffer(R-.5, 12)) for a, e, R in midden]+[Point(a, e).buffer(R-2.4, 12).difference(Point(a, e).buffer(R-3.2, 12)) for a, e, R in midden]) if midden else Polygon()
    st(g, box(*v).buffer(2.8, join_style=2), u-.8, u, GLAS); [st(g, d, u, u+.8, LOOD, (), .05) for d in delen(unary_union([vol, rond, b.exterior.buffer(.45)]))]; [st(g, Point(a).buffer(r+.3, 7).difference(Point(a).buffer(r-.5, 7)), u, u+.7, LOOD, (), .05) for a in P]


def om_165(g, half, h, u, P, mat=HOUT, vol=1): om_uit(g, [(C4_165-h, 0), (C4_165-h, u), (C4_165, u)] if half else drie(C4_165-h, C4_165+h, u), P, mat, vol)


def om_beurt_165(g, half, doe):
    """Teken links en, als de hele erker gevraagd is, ook gespiegeld rechts."""
    doe() if half else beide(g, C4_165, doe)


RAND_165 = ((404, 1042, 472, 1241), (488, 1042, 549, 1241)), ((404, 936, 472, 1012), (488, 936, 555, 1012))


def zijkant_165(g, x, kant):
    """De zijwand: een gegroefd pilastertje, het smalle zijraam en de panelen van de borstwering; x van de tekening is hier de diepte."""
    def doe():
        X = lambda a: a-903.                                                                                                            # figuur 6 begint op de voorkant van het raamhout
        R = [box(X(931), 1041, X(978), 1243), box(X(931), 935, X(978), 1013)]; st(g, (10.4, 920.4, 81.6, 1243), -10, 0, HOUT, R)
        for q, M in zip(R, ([(X(954.6), 1142, 10)], ())): v = q.bounds; rand_78(g, q, 3, 0, 1.4); bullen_165(g, (v[0]+3, v[1]+3, v[2]-3, v[3]-3), -5, M)
        a, b = X(908), X(926); st(g, (a, 934, b, 1002), 0, 3); [st(g, (a+1.6+i*4.1, 936, a+4.1+i*4.1, 1000), 3, 4.4) for i in range(4)]; [st(g, (a-d, y0, b+d, y1), 0, e) for y0, y1, d, e in ((921, 926, 3, 6.4), (926.3, 930, 1.6, 5), (930.3, 933.7, .6, 4), (1002.3, 1007, 1.4, 5), (1007.3, 1012.6, 2.6, 6.4))]
        q = box(a, 1046, b, 1232); st(g, q, 0, 2); rand_78(g, q, 3, 2, 2.4); [st(g, (a-d, y0, b+d, y1), 0, e) for y0, y1, d, e in ((1041.4, 1045.7, 2.6, 6), (1232.3, 1237, 1.4, 5), (1237.3, 1242.6, 2.6, 6.4))]
    zijwand_78(g, x, 82, kant, doe)

    def onder():
        for a, b in ((-1.6, 15), (24, 64)):
            q = box(a, 1264, b, 1303); rand_78(g, q, 2.6, 0, 1.6); m = (a+b)/2; e = q.buffer(-5.4, join_style=2); rand_78(g, e, 1.4, 0, 1); d = min(10, (b-a)/2-6); st(g, (m-d, 1278, m+d, 1289), 0, 1.6); diamant_163(g, m-d+1.4, 1279.4, m+d-1.4, 1287.6, 1.6, 1.6)
        for m in (4, 60): dwars_165(g, m)
    zijwand_78(g, C4_165-203 if kant < 0 else C4_165+203, 82, kant, onder)

    def boven():
        for m in (67, 15): klosje_165(g, 82-m, 0)
        q = box(26, 885, 58, 901); rand_78(g, q, 2.2, 0, 1.6); st(g, (34, 889, 50, 897), 0, 1.4); diamant_163(g, 35.4, 890, 48.6, 896, 1.4, 1.4)
    zijwand_78(g, C4_165-195 if kant < 0 else C4_165+195, 82, kant, boven)


def dwars_165(g, m): st(g, (m-1.2, 1305.6, m+1.2, 1321.6), 3, 3.6)


def klosje_165(g, x, u):
    """Een kleine console onder de kroonlijst, met drie groeven."""
    dwars_78(g, x-6.4, x+6.4, omtreklijn([(u, 875), (u+21, 875), (u+21, 879), [(u+17, 881), (u+12, 884), (u+8, 889)], (u+6, 891), (u+6, 902.6), (u, 902.6)]), HOUT, 1); [st(g, (x+a-1.3, 892, x+a+1.3, 902), u+6, u+7.4) for a in (-4, 0, 4)]; st(g, (x-7.2, 878, x+7.2, 880), u, u+19)


def erker_165(g, half=0):
    """De houten erker op zijn stenen vloerplaat, met kroonlijst en laag schilddak."""
    c = C4_165; r = c if half else 750
    om_165(g, half, 195, 85, [(14, 1322), (38, 1328), (37, 1332), (33, 1335), (33, 1347), (24, 1349), [(21, 1351), (18, 1355), (12, 1358)], (0, 1358.6)], N)
    om_165(g, half, 203, 94, [(0, 1260), (0, 1321.8)]); om_165(g, half, 203, 94, [(1, 1305), (3, 1306), (3, 1321.8)], HOUT, 0); om_165(g, half, 203, 94, [(-2, 1242.4), (3, 1244), (8, 1248), (9, 1250), (9, 1253), (6, 1255), (6, 1258), (2, 1261), (0, 1262)])
    H4 = [box(x0, y0, x1, y1) for rij in RAND_165 for x0, y0, x1, y1 in rij]; F = box(360, 920.4, c, 1243).difference(unary_union(H4)); st(g, F, 72, 82); half or st(g, maat(F, -1, 1, origin=(c, 0)), 72, 82)
    M = [(438, 1080, 9), (438, 1141, 14.4), (438, 1203, 9)], [(518.5, 1080, 9), (518.5, 1141, 14.4), (518.5, 1203, 9)], [(438, 974.5, 14.4)]

    def ramen():
        for q, m in zip(H4[:3], M): v = q.bounds; rand_78(g, q, 3, 82, 1.2); bullen_165(g, (v[0]+3, v[1]+3, v[2]-3, v[3]-3), 77, m)
    om_beurt_165(g, half, ramen); [st(g, w, 80, 83.2) for w in ((488, 936, c if half else 622, 939), (488, 1009, c if half else 622, 1012), (488, 939, 491, 1009), *(() if half else ((619, 939, 622, 1009),)))]
    bullen_165(g, (491, 939, c if half else 619, 1009), 77, [(518, 974.5, 9)] if half else [(518, 974.5, 9), (c, 974.5, 14.4), (592, 974.5, 9)])                       # het brede raam midden boven
    st(g, (c-6, 1041, c if half else c+6, 1243), 82, 85); st(g, (c-2.6, 1044, c if half else c+2.6, 1240), 85, 87)
    om_165(g, half, 195, 82, [(4, 1013), (9, 1016), (9, 1019), (6, 1020.6), (5, 1022), (5, 1031), (8, 1033), (8, 1036.6), (3, 1039.6), (0, 1040.6)], HOUT, 0); n = 58; [st(g, (358.6+i*6.7, 1023.4, 362.8+i*6.7, 1030), 87, 89) for i in range(n+1) if 362.8+i*6.7 <= r+4]
    om_165(g, half, 195, 82, [(0, 902.4), (6, 904), (6, 908), (4, 909), (4, 917.6), (1.6, 920), (0, 920.4)]); om_165(g, half, 195, 85, [(0, 870), (0, 902.8)]); [st(g, (359.4+i*4.9, 873.6, 362.4+i*4.9, 877.4), 85, 100) for i in range(80) if 362.4+i*4.9 <= r+1.4]
    om_165(g, half, 195, 85, [(34, 850.6), (40, 853), (39.4, 856.6), [(36, 857.6), (32, 860), (30, 862.6)], (28, 863), (28, 868), (26, 869.6), (16, 870.4), (16, 873), (0, 873.4)]); om_165(g, half, 195, 85, [(37.6, 849.4), (37.6, 850.3)], LOOD)
    om_beurt_165(g, half, lambda: gevel_165(g)); z = (c-197, c-113.5)
    dakvlak_12(g, [(z[0], 85, 849.4), (c if half else c+197, 85, 849.4), (c if half else c+113.5, 0, 822), (z[1], 0, 822)], 2, LOOD)
    for s in (0, 1)[:2-half]: X = lambda x: 2*c-x if s else x; Q = [(X(z[0]), 0, 849.4), (X(z[0]), 85, 849.4), (X(z[1]), 0, 822)]; dakvlak_12(g, Q[::-1] if s else Q, 2, LOOD); stang_78(g, (X(z[0]), 85, 847.6), (X(z[1]), 0, 820.4), 1.6, LOOD)
    for i in range(1, 9): x = z[0]+i*197*2/9; t = max(0, (z[1]-x)/83.5, (x-(2*c-z[1]))/83.5); x <= r+48 and (not half or x < c) and stang_78(g, (x, 85, 847.8), (x, 85*t, 820.4+27.4*t), .9, LOOD)
    for k in (-1, 1)[:2-half]: zijkant_165(g, 360 if k < 0 else 750, k)
    om_beurt_165(g, half, lambda: console_165(g, 363, 1))


def gevel_165(g):
    """De linkerhelft van het voorfront: hoekpilaster, middenstijl, panelen en de consoles onder de kroonlijst."""
    c = 380.5; [klosje_165(g, C4_165-24.8*k, 85) for k in (1, 3, 5, 7)]; b = lambda v, a, e: st(g, v, a, e)
    for k in (0, 2, 4, 6):
        m = C4_165-24.8*k; q = box(m-17 if k else C4_165-17, 885, m+17 if k else C4_165-.05, 901); w = box(m-10, 889, m+10 if k else C4_165-.05, 897)
        [b(v, 85, 86.8) for v in ([q.difference(q.buffer(-2.2, join_style=2))] if k else [box(m-17, 885, m, 887.2), box(m-17, 898.8, m, 901), box(m-17, 887.2, m-14.8, 898.8)])]; b(w, 85, 86.6); diamant_163(g, m-8.6, 890, m+8.6 if k else m-.1, 896, 86.6, 1.4) if k else b(box(m-8, 891, m, 895), 86.6, 87.6)
    for x0, x1 in ((408, 470), (490, 553)): [(b(omtreklijn([(x, 929), [(x-3.6, 926), (x-2, 922.6), (x+2, 922), (x+4.4, 925)], (x+4.4, 929)]), 82, 84.6), bol(g, x+.4, 926, 2, 2, hoog=1.4, uit=84.6, mat=HOUT)) for x in [x0+(i+.5)*(x1-x0)/4 for i in range(4)]]
    # de hoekpilaster boven: kapiteel met voluten, schild met schubben en een voetje
    for x0, x1, y0, y1, u in ((c-13, c+13, 921, 924.4, 97), (c-9, c+9, 924.4, 933, 94), (c-10, c+10, 933.3, 937, 95), (c-14, c+14, 937.3, 941.4, 98), (c-12, c+12, 941.7, 945, 96), (c-10, c+10, 945.3, 951.4, 95), (c-8.4, c+8.4, 999, 1003, 93), (c-11, c+11, 1003.3, 1008, 96), (c-10, c+10, 1008.3, 1013, 95)): b((x0, y0, x1, y1), 82, u)
    for s in (-1, 1): g.krul(c+s*10, 928, 4.6, 94, 1, s, 90, HOUT, 1.3, .24)
    v = Polygon([(c-12, 951.7), (c+12, 951.7), (c+7.6, 998.7), (c-7.6, 998.7)]); b(v, 82, 92.6); rand_78(g, v, 2, 92.6, 2); bol(g, c, 957, 3.4, 3.4, hoog=2.4, uit=92.6, mat=HOUT)
    for i in range(5): y = 966+i*6.6; w = 7.4-i*.7; b(Polygon(omtreklijn([(c-w, y-4.4), (c+w, y-4.4), [(c+w-.4, y), (c+w*.5, y+3.6), (c, y+4.6), (c-w*.5, y+3.6), (c-w+.4, y)]])), 92.6, 94.4+i % 2*.4)
    # de hoekpilaster onder: blok met ronde spiegel, gebeeldhouwd kapiteel, getailleerde schacht en voet
    for x0, x1, y0, y1, u in ((c-13, c+13, 1041, 1045, 94), (c-10, c+10, 1045.3, 1071, 94), (c-12, c+12, 1071.3, 1074, 96), (c-15, c+15, 1075, 1078.6, 99), (c-19, c+19, 1078.9, 1081.6, 101), (c-9.6, c+9.6, 1220.3, 1224, 93), (c-8.4, c+8.4, 1224.3, 1230, 91), (c-10, c+10, 1230.3, 1233, 93), (c-13, c+13, 1233.3, 1237, 96), (c-13.6, c+13.6, 1237.3, 1242.6, 97)): b((x0, y0, x1, y1), 82, u)
    rand_78(g, box(c-10, 1048.6, c+10, 1069), 1.6, 94, 1.4); ring_165(g, c, 1058.8, 7.4, 5.6, 94, 96); bol(g, c, 1058.8, 5, 5, hoog=2, uit=94, mat=HOUT)
    b(omtreklijn([(c-14, 1081.9), (c+14, 1081.9), [(c+16, 1089), (c+15, 1096), (c+12, 1101)], (c+11.4, 1129), (c-11.4, 1129), [(c-12, 1101), (c-15, 1096), (c-16, 1089)]]), 82, 94)
    for s in (-1, 1): bloemblad(g, c+s*3, 1092, 14, 9, s*78, 3, 94, .6, HOUT); bloemblad(g, c+s*2, 1103, 13, 8, s*112, 2.6, 94, .6, HOUT); g.krul(c+s*6.6, 1117, 4.4, 94, 1, s, 90, HOUT, 1.4, .26); bloemblad(g, c+s*2, 1088, 9, 5, s*40, 2.4, 94, .6, HOUT)
    bol(g, c, 1103.6, 3.6, 3.6, hoog=3, uit=94, mat=HOUT); bloemblad(g, c, 1112, 18, 7, 180, 2.6, 94, .6, HOUT)

    def schacht():
        v = Polygon([(c-12, 1129.3), (c+12, 1129.3), (c+8, 1220), (c-8, 1220)]); st(g, v, -8, 0)
        for i in range(5): f = -.8+i*.4; st(g, [(c+f*12-1.3, 1133), (c+f*12+1.3, 1133), (c+f*8.2+.9, 1216), (c+f*8.2-.9, 1216)], 0, 1.4)
    schuin_165(g, 1129, 93, 1220, 88.4, schacht)
    # de middenstijl met een smal schildje en een ring om de schacht
    m = 480
    for x0, x1, y0, y1, u in ((m-6, m+6, 921, 929, 87), (m-4.6, m+4.6, 929.3, 933, 86), (m-6, m+6, 933.3, 943, 88), (m-7, m+7, 943.3, 946, 89), (m-5, m+5, 999, 1003, 86), (m-6.4, m+6.4, 1003.3, 1008, 88), (m-6, m+6, 1008.3, 1013, 87), (m-6.4, m+6.4, 1041, 1046, 87), (m-5, m+3, 1046.3, 1167, 86), (m-6, m+6, 1168, 1170.6, 88), (m-5.4, m+5.4, 1171, 1179, 87), (m-6, m+6, 1179.4, 1182, 88), (m-5, m+3, 1182.3, 1236, 86), (m-6.4, m+6.4, 1236.3, 1242.6, 88)): b((x0, y0, x1, y1), 82, u)
    b((m+3.3, 1046.3, m+5.4, 1167), 82, 84.4); b((m+3.3, 1182.3, m+5.4, 1236), 82, 84.4); diamant_163(g, m-3.6, 1172, m+3.6, 1178, 87, 1.6); b([(m-4.6, 946.3), (m+4.6, 946.3), (m+4.6, 975), (m, 980), (m-4.6, 975)], 82, 87); [b((m-3.4, 950+i*3.4, m+3.4, 951.8+i*3.4), 87, 88) for i in range(7)]; b([(m-3.4, 981), (m, 985), (m+3.4, 981), (m+3, 998.7), (m-3, 998.7)], 82, 86)
    # de panelen van de borstwering
    for x0, x1, soort in ((368, 392, 0), (400, 465, 1), (471, 488, 0), (494, 549, 1)):
        q = box(x0, 1263.4, x1, 1304); rand_78(g, q, 2.6, 94, 1.8); mx, w = (x0+x1)/2, (x1-x0)/2
        if soort: e = box(x0+9, 1273, x1-9, 1295); rand_78(g, e, 2, 94, 1.6); b((mx-w+16, 1280, mx+w-16, 1288), 94, 96); diamant_163(g, mx-w+17.4, 1281, mx+w-17.4, 1287, 96, 1.4); [b(box(mx+s*(w-14)-2, 1282.6, mx+s*(w-14)+2, 1285.4), 94, 95.4) for s in (-1, 1)]; [b((mx-1.4, y0, mx+1.4, y1), 94, 95.4) for y0, y1 in ((1275, 1280), (1288, 1293))]
        else: k = min(6.4, w-4.4); b((mx-k, 1274, mx+k, 1293), 94, 95.4); diamant_163(g, mx-k+1.6, 1276, mx+k-1.6, 1291, 95.4, 2); [bloemblad(g, mx, y, 7, 6, d, 1.8, 94, .6, HOUT) for y, d in ((1274, 0), (1293, 180))]
    [b((x-1, 1305.6, x+1, 1321.6), 97, 97.6) for x in (367, 394, 468, 490)]


def schuin_165(g, y0, u0, y1, u1, doe):
    k = (u1-u0)/(y1-y0); draai_78(g, [1, 0, 0, 0, 0, 1, k, -u0-k*(g.H-y0), 0, 0, 1, 0], doe)


def console_165(g, x, vol=1, w=18.):
    """Een console van bergsteen: blok met spiegel, grote voluut met groeven, hals, kleine voluut en een uitlopende voet. Hoogten als in figuur 6 plus 139."""
    Y = 139.; U = lambda a: 985.-a; P = lambda L: Polygon([(U(a), b+Y) for a, b in omtreklijn(L)])
    grote = Point(U(921), 1266+Y).buffer(26.6, 18).union(P([(921, 1246.6), (985, 1246.6), (985, 1306), (947, 1306), [(940, 1305), (934, 1301), (930, 1294)], (921, 1290)])); klein = P([(944, 1322.6), (985, 1322.6), (985, 1370), (973, 1370), [(966, 1362), (955, 1356), (946, 1349), (941, 1341), (940, 1333), (942, 1326)]])
    st(g, (x-w, 1358.8, x+w, 1238+Y), 0, U(886), N); rand_78(g, box(x-w, 1359.4, x+w, 1238+Y), 2.6, U(886), 1.8, N); diamant_163(g, x-w+5, 1363, x+w-5, 1373.4, U(886), 3.4, N)
    for s in (-1, 1): zijwand_78(g, x+s*w, U(886), s, lambda: (rand_78(g, box(1, 1360, 98, 1376), 2.2, 0, 1.4, N), st(g, (8, 1364.6, 90, 1371.4), 0, 1, N)))
    zij_165(g, x-w-3, x+w+3, P([(883, 1238.3), (985, 1238.3), (985, 1246.3), (887, 1246.3), (884, 1243)]), N)
    n = 7; b = 2*w/n
    for i in range(n): d = 0 if i % 2 == 0 else -1.8; zij_165(g, x-w+i*b+(.02 if i else 0), x-w+(i+1)*b, grote.buffer(d, join_style=1).intersection(box(0, 0, 200, 1600)), N); zij_165(g, x-w+i*b, x-w+(i+1)*b, klein.buffer(d).intersection(box(0, 0, 200, 1600)), N)
    for s in (-1, 1):
        X = lambda a, e: sorted((x+s*(w+a), x+s*(w+e)))
        for R, r in ((26.6, 23.4), (18, 15.4), (11.4, 9)): zij_165(g, *X(0, 2.2), Point(U(921), 1266+Y).buffer(R, 14).difference(Point(U(921), 1266+Y).buffer(r, 14)), N)
        zij_165(g, *X(0, 3), Point(U(921), 1266+Y).buffer(6.4, 10), N); zij_165(g, *X(0, 2.4), Point(U(951), 1334+Y).buffer(10, 10).difference(Point(U(951), 1334+Y).buffer(7.4, 10)), N); zij_165(g, *X(0, 3), Point(U(951), 1334+Y).buffer(4, 8), N); zij_165(g, *X(0, 1.8), P([[(958, 1252), (957, 1270), (951, 1284), (941, 1294)], [(945, 1296), (955, 1286), (961, 1270), (962, 1252)]]), N)
    for y0, y1, a, d in ((1306.3, 1310, 931, 2.4), (1310.3, 1318, 934, .6), (1318.3, 1322.3, 932, 1.6)): zij_165(g, x-w-d, x+w+d, P([(a, y0), (985, y0), (985, y1), (a, y1)]), N)
    [zij_165(g, x-w-d, x+w+d, P([(a, y0), (985, y0), (985, y1), (a, y1)]), N) for y0, y1, a, d in ((1370.3, 1376, 971, 2.6), (1376.3, 1388, 976, -.6))]; [zij_165(g, x+k*11-3, x+k*11+3, P([(973, 1377), (976, 1377), (976, 1386), (974, 1384)]), N) for k in (-1, 0, 1)]


def fig_4(g):
    erker_165(g); g.baksteen((300, 812, 810, 1532), 150, 14, gaten=[box(402, 925, 708, 1320)], uit=0, diep=18, voeg=.8)


def fig_6(g):
    """Het zijaanzicht: de linkerhelft van de erker, een kwartslag gedraaid en in het midden doorgesneden."""
    def doe(): erker_165(g, 1); g.baksteen((320, 830, C4_165, 1532), 146, 14, gaten=[box(402, 925, 708, 1320)], uit=-.4, diep=18, voeg=.8)
    draai_78(g, [0, 1, 0, 985, 1, 0, 0, -360, 0, 0, 1, 139], doe)


def fig_5(g):
    """De snede door het middelste venster, met het zijraam erachter en de console van voren."""
    D = 74.; sn = lambda v, mat=HOUT, kop=KOPS: (st(g, Polygon(omtreklijn(v)) if isinstance(v, list) else v, -D, -1, mat), st(g, Polygon(omtreklijn(v)) if isinstance(v, list) else v, -1.2, 0, kop))
    sn([(153, 712), (240.6, 681), (240.6, 686), (153, 717)]); st(g, [(151, 711), (240.6, 679.4), (240.6, 681), (153, 712)], -D, .4, LOOD); [st(g, [(164, 717), (240.6, 688), (240.6, 698), (190, 717), (190, 725), (164, 725)], a, a+9) for a in (-70, -40)]
    sn([(117, 714.6), (153, 714.6), (153, 733), (141, 733), (134, 731), (130, 730), (129, 725), (122, 721), (118, 718)]); st(g, (116, 713, 154, 714.5), -D, .4, LOOD); st(g, (116, 713, 118, 716), -D, .5, LOOD)
    sn(box(153.4, 717.6, 158.6, 765)); sn(box(159.4, 726, 164, 765)); sn([(147, 768), (152, 765.4), (240.6, 765.4), (240.6, 770), (166, 770), (166, 790), (154, 790), (154, 774), (148, 773)]); st(g, (166, 771, 240.6, 777), -D, -56)
    st(g, omtreklijn([(153, 733.4), (134, 733.4), (136, 737), [(140, 741), (143, 746), (145, 749)], (148, 750), (148, 764.6), (153, 764.6)]), -44, -32)                                                       # een consoletje onder de kroonlijst
    for y0, y1, w in ((790, 879, 3), (896, 1108, 3)): sn(box(158, y0+.3, 165.6, y0+5)); sn(box(158, y1-5, 165.6, y1-.3)); st(g, (161, y0+5, 162.4, y1-5), -D, -.6, GLAS); st(g, (154, y0, 166, y1), -62, -52)
    sn([(144, 879.4), (166, 879.4), (166, 895.6), (153, 895.6), (147, 893), (144, 890), (147, 887), (147, 883)]); sn([(137, 1112), (145, 1109), (166, 1109), (166, 1122), (142, 1122), (142, 1118), (137, 1117)]); sn(box(152, 1122.4, 157.6, 1180.6)); sn(box(158.4, 1122.4, 164, 1180.6)); sn(box(142.4, 1166, 151.6, 1180.6))
    st(g, omtreklijn([(154, 791), (147, 791), (147, 796), (151, 799), (150, 803), (150.6, 812), (153, 846), (149, 858), (149, 864), (145, 868), (145, 879), (154, 879)]), -48, -34)
    st(g, omtreklijn([(154, 896), (146, 896), (146, 900), (149, 903), (149, 924), (144, 930), (141, 935), [(138, 943), (140, 950), (144, 958), (145, 968)], (151, 1076), (147, 1082), (147, 1090), (143, 1096), (143, 1108.6), (154, 1108.6)]), -48, -34); st(g, (143, 1122.4, 151.6, 1165.6), -D, -4)
    sn([(117, 1189), (127, 1183), (152, 1181), (240.6, 1181), (240.6, 1214), (140, 1214), (135, 1211), (133, 1207), (122, 1207), (122, 1196), (118, 1193)], N, N)
    # de zijwand met zijn twee ramen, van binnen gezien
    W = box(166.4, 777.4, 240.6, 1180.6); R = [box(182, 793, 235, 880), box(182, 896, 233, 1110)]; st(g, W, -D-8, -D, HOUT, R)
    for q, M in zip(R, ((), [(207.5, 1002, 9)])): v = q.bounds; rand_78(g, q, 3, -D, 2.4); rand_78(g, q.buffer(-3, join_style=2), 2, -D-3, 1.4); bullen_165(g, (v[0]+6, v[1]+6, v[2]-6, v[3]-6), -D-5, M)
    st(g, (166.4, 1110.4, 240.6, 1121), -D, -D+6); st(g, (166.4, 1166, 240.6, 1180.6), -D, -D+4); g.baksteen((241.2, 640, 259, 1388), 146, 24, uit=-.4, diep=D+8, voeg=1.)
    draai_78(g, [1, 0, 0, -205, 0, 1, 0, 62, 0, 0, 1, 139.6], lambda: console_165(g, 363, 1))


@blad(B_165, 'Balkon en erker', (-30, 12), 1579)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6): f(g)
