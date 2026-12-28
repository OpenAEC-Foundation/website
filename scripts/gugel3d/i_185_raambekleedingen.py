"""Gugel, plaat IV.47: raambekleedingen van houten huizen. Hoeken van omlijstingen, een dakvenster, vier heele vensters, twee doorsneden en
drie bekroningen in de trant van een baldakijn."""
from i_59_verschillende_vloeren import *
from shapely.affinity import rotate, translate, scale
from loof import acanthus
from i_06_bekleedingen import vloei
from i_11_kleine_vensters import kring
from i_30_borstweringen import balk
from i_36_poorten import schijf
from i_47_torendaken import straal, wanden, romp, hals
from i_78_zichtbare_kappen import rand_78
from i_159_geveltoppen import strook_dak, onder_dak, planken
from i_161_tuinhuis import bk, paal
from i_181_muziektenten import zaag, leg
from i_182_varia import omtrek, ring_, zadeldak, spiegel_, ruit_, vlakjes

B_185 = '219L'


def delen_(g, v, u1, u0, mat=HOUT, klein=.6): [bk(g, d, u1, u0, mat, klein=klein) for d in delen(v) if d.area > klein]


def rabat(g, x0, x1, y0, y1, h, u=0., rafel=0):
    """Liggende rabatdelen, elk onder iets verder naar voren; met `rafel` breken ze aan de buitenkant (-1 links, 1 rechts) ongelijk af."""
    n = max(1, round((y1-y0)/h)); s = (y1-y0)/n
    for i in range(n): y = y0+i*s; k = (0, 5, 2, 7, 3, 6, 1)[i % 7]; balk(g, x0+(k if rafel < 0 else 0), x1-(k if rafel > 0 else 0), [(u+.2, y+.1), (u+2, y+s-.4), (u-4, y+s-.4), (u-4, y+.1)], HOUT)


def ruit_lood(g, v, b, h, u):
    """Glas met een net van loodstrooken in staande ruiten van b bij h."""
    x0, y0, x1, y1 = v.bounds; cx = (x0+x1)/2; n = int((x1-x0)/b+(y1-y0)/h)+3; bk(g, v, u, u-1, GLAS)
    L = [LineString([(cx+k*b+s*b*m, y0+h*m) for m in (-n, n)]).buffer(.55, cap_style=2).intersection(v) for s in (-1, 1) for k in range(-n, n+1)]; [delen_(g, l, u+(.9 if i > 2*n else .6), u, LOOD, .1) for i, l in enumerate(L)]


def raam(g, v, u, b=5., glas=GLAS, d=3.):
    """Een raamhout langs de binnenkant van v met een glasplaat erachter."""
    rand_78(g, v, b, u, d); rand_78(g, v.buffer(-b+.4, join_style=2), 1.6, u, d*.5); bk(g, v.buffer(-b+1, join_style=2), u-.6, u-1.8, glas)


# --- Fig. 1 en 3: hoeken van een omlijsting op liggende delen ----------------------------------
def fig_1(g):
    rabat(g, 158, 194, 210, 247, 6.4, 0, -1); rabat(g, 158, 194, 272, 432, 6.5, 0, -1); rabat(g, 230, 368, 205, 246, 6.5, 0, 1); rabat(g, 158, 196, 247, 272, 6.2, 0, -1); bk(g, (170, 214, 197, 428), -4, -12); bk(g, (196, 212, 360, 246), -4, -12)
    bk(g, Polygon([(194, 183), (230, 194), (230, 246), (194, 246)]), 1, -12); bk(g, Polygon([(198, 184.4), (222, 192), (222, 234), (227, 245), (198, 245), (198, 238)]), 3, 1)
    # de rand van schijfjes, met een krul op den hoek
    X = [(228+15.2*i, 253) for i in range(10)]; Y = [(203, 275+15.2*i) for i in range(12)]; B = unary_union([Point(*p).buffer(7.4, 14) for p in X+Y]+[box(203, 249, 372, 268), box(199, 262, 219, 448), Polygon([(198, 248), (207, 248), (214, 252), (221, 250), (221, 268), (198, 268)])]); gat = unary_union([Point(*p).buffer(2.3, 8) for p in X+Y]+[Point(204.6, 256).buffer(4.4, 10)])
    bk(g, B.difference(gat), 5, 1); bk(g, gat.buffer(.4), 1.4, .8, NOTEN); [kring(g, x, y, 4.8, [(0, 0), (0, .8), (.8, 1.4), (1.8, 1.4), (2.4, 0)], 5, HOUT, 2) for x, y in X+Y]; krul(g, 205, 256, 7, 1, 300, 1.2, .24, None, 5, HOUT); kring(g, 211, 261, 3.4, [(0, 0), (0, 1), (1, 1.6), (2.4, 1), (2.8, 0)], 5, HOUT, 2); [bk(g, Polygon([(x+7.6-2.2, 260), (x+7.6+2.2, 260), (x+7.6, 256)]), 5.8, 5, klein=.2) for x, _ in X[:-1]]
    # de binnenlijst met gleufjes, de dagkant en het raam
    bk(g, unary_union([box(217, 266, 374, 272), box(217, 266, 224.6, 448)]), 7, 1); [bk(g, (227+15.2*i, 267.4, 237.6+15.2*i, 270.4), 7.4, 6.9, NOTEN) for i in range(10)]; [bk(g, (219, 281+15.2*i, 222.4, 291+15.2*i), 7.4, 6.9, NOTEN) for i in range(11)]
    for a, u1, u0 in ((224.6, 4, -18), (228, 1, -18)): bk(g, unary_union([box(a, a+47.4, 372, a+51.4), box(a, a+47.4, a+4, 448)]), u1, u0)
    v = box(232, 279.4, 368, 440); rand = unary_union([box(232, 279.4, 368, 286), box(232, 279.4, 239, 446), box(311, 286, 328, 346)]); bk(g, rand, -9, -14); bk(g, unary_union([box(239, 286, 360, 288), box(239, 286, 241, 440), box(315, 288, 317, 344), box(322, 288, 324, 344)]), -8, -9.4); bk(g, Polygon([(238, 285), (362, 285), (362, 300), (346, 318), (330, 344), (300, 352), (268, 350), (254, 392), (241, 420), (238, 440)]), -11, -12, GLAS)


def fig_3(g):
    rabat(g, 932, 984, 200, 446, 6.8, 0, 1); rabat(g, 770, 910, 204, 259, 6.8, 0, -1); bk(g, (944, 206, 968, 440), -4, -12); bk(g, (780, 208, 944, 246), -4, -12); bk(g, Polygon([(909, 192), (941, 191), (941, 246), (909, 246)]), 2.6, -12); bk(g, Polygon([(914, 193), (935, 193), (935, 232), (941, 240), (941, 245), (909.4, 245), (914, 236)]), 4.4, 2.6)
    T = vloei([(768, 250), (780, 245), (795, 243.6), (801, 249), (806, 253), (811, 248), (817, 244), (823, 249), (828, 252.6), (833, 246), (842, 243.6), (858, 248), (873, 252), (885, 250), (894, 245), (901, 247), (908, 250), (915, 245), (921, 248.6), (929, 244.4), (940.6, 243.6)], 3); R = vloei([(940.6, 243.6), (941, 254), (937, 262), (940, 268), (937, 279), (936.4, 292), (939, 310), (940.4, 328), (938, 343), (934.6, 350), (935, 357), (939.4, 362), (935.4, 368), (934, 375), (935, 384), (938.6, 394), (940, 406), (937, 424), (935, 442)], 3)
    B = Polygon([*T, *R, (913, 440), (913, 270), (768, 270)]).buffer(0); bk(g, B, 5, 1); [bk(g, d, 6.6, 5) for d in delen(B.difference(LineString([*T, *R]).buffer(6, join_style=1)))]; bk(g, LineString([*T, *R]).buffer(1.5).intersection(B), 6.2, 5)
    # de dagkant en het raam
    bk(g, unary_union([box(768, 270, 913, 274), box(909, 270, 913, 436)]), 8, -18); bk(g, unary_union([box(770, 274, 909, 277), box(906, 274, 909, 434)]), 3, -18); bk(g, unary_union([box(774, 277, 906, 284), box(899, 277, 906, 430), box(809, 284, 826, 348)]), -9, -14); bk(g, unary_union([box(812.6, 284, 815, 344), box(820, 284, 822.4, 344), box(780, 284, 899, 286), box(897, 284, 899, 424)]), -8, -9.4); bk(g, Polygon([(786, 283), (900, 283), (900, 420), (892, 392), (886, 350), (868, 316), (850, 326), (838, 314), (824, 345), (812, 344), (800, 300)]), -11, -12, GLAS)


# --- Fig. 2: een dakvenster met schuine delen --------------------------------------------------
def fig_2(g):
    c = 567.5; L = [(0, 257), (250, 364)]; D = 44.; A = -56.; mr = lambda v, m: spiegel_(v, c) if m else v
    # de beschieting van schuine delen, om de ramen heen
    ramen = [(524., 486, 562), (609.6, 573, 646.2)]; W = box(428, 250, 707, 432).intersection(onder_dak(c, L, 8, 0)).difference(unary_union([box(a, 356, e, 440) for _, a, e in ramen])).difference(box(562, 200, 573, 440))
    for m in (0, 1):
        H_ = W.intersection(box(400, 200, c, 440) if not m else box(c, 200, 740, 440))
        for i in range(-26, 27): l = LineString([(c+i*12.4-150, 400+165), (c+i*12.4+150, 400-165)]) if not m else LineString([(c+i*12.4+150, 400+165), (c+i*12.4-150, 400-165)]); delen_(g, l.buffer(4.5, cap_style=2).intersection(H_), .9 if i % 2 else .3, -3, HOUT, 3)
    bk(g, box(414, 340, 720, 432).union(onder_dak(c, L, 6, 0).intersection(box(414, 250, 720, 432))).difference(unary_union([box(a+10, 366, e-10, 440) for _, a, e in ramen])), -3, -7); bk(g, box(414, 250, 720, 432).intersection(onder_dak(c, L, 6, 0)), A+4, A); [bk(g, (x, 336, x+5, 432), -7, A+4) for x in (414, 715)]
    # het dak met een gesneden windveer
    zadeldak(g, c, L, D, A, 4., LEI, 12.5); [bk(g, d, D+3, D) for d in delen(strook_dak(c, L, -.8, 4.6))]; [bk(g, d, D+1.6, D-2) for d in delen(strook_dak(c, L, 4.8, 17).intersection(box(338, 200, 797, 400)))]; [bk(g, d, D+2.6, D+1.4) for d in delen(strook_dak(c, L, 14.6, 17).intersection(box(350, 200, 785, 400)))]
    for s in (-1, 1): krul(g, c+s*225, 364, 7, s, 180 if s < 0 else 0, 1.3, .24, None, D+1, HOUT); krul(g, c+s*205, 355, 6, -s, 180 if s < 0 else 0, 1.2, .24, None, D+1.6, HOUT); bk(g, mr(Polygon([(322, 365), (336, 359), (336, 366), (330, 367), (328, 372), (321, 372)]), s > 0), D+1, D-2); krul(g, c+s*18, 268, 5, s, 180 if s < 0 else 0, 1.2, .24, None, D+1.6, HOUT)
    t = zaag(B_185, 'top2', (567.5, 240), 96, 72, licht=0, s=.7, niveau=.3, om=1); V = omtrek(t, c, 240).difference(onder_dak(c, L, -.4, 0)); r = leg(zaag(B_185, 'top2l', (567.5, 240), 96, 72, licht=1, s=.4, niveau=.5, om=1, effen=.15, klein=1), c, 240); delen_(g, V, D+1, D-2, HOUT, 8); [bk(g, d, D+2.4, D+1, klein=.5) for d in delen(r.intersection(V.buffer(-1.2)))]; bk(g, Point(c, 207).buffer(2, 8), D+1, D-2); bk(g, (c-.8, 207, c+.8, 214), D, D-1.4)
    # de gordingen, de steunen en de gezaagde vullingen opzij
    vul = onder_dak(c, L, 4.4, 0).intersection(box(371, 300, 413, 370))
    for m in (0, 1):
        bk(g, mr(box(356, 357, 371, 370), m), D-1, A, HOUT); bk(g, mr(box(358, 359, 369, 368), m), D-.4, D-1.2, KOPS); [bk(g, d, 9, 5, NOTEN) for d in delen(mr(vul, m))]; bk(g, mr(box(371, 367, 413, 371), m), 10, 3)
        for x, y, r_ in ((404, 347, 5), (391, 352.6, 4), (380, 357.4, 3)): k = mr(Point(x, y), m); krul(g, k.x, k.y, r_, -1 if m else 1, 90, 1.2, .26, None, 9, HOUT)
        P = Polygon([(371, 371), (384, 371), *vloei([(392, 376), (400, 381), (408, 389), (414, 392)], 3), (414, 404), *vloei([(406, 397), (398, 388), (390, 384), (380, 381)], 3)]).buffer(0); bk(g, mr(P, m), 10, 2); bk(g, mr(P.buffer(-2.4), m), 11, 10)
    # de stijlen met kralen
    for x0, x1, u, top in ((413, 429, 9, 328), (706, 722, 9, 328)):
        bk(g, (x0, top, x1, 432), u, -4); [bk(g, (x0-1.4, y, x1+1.4, y+3.4), u+2.4, u-4) for y in (331, 337, 343, 349)]; rand_78(g, box(x0+1, 356, x1-1, 369), 2, u, 1.6); rand_78(g, box(x0+1, 371, x1-1, 398), 2, u, 1.6); bk(g, (x0-1.4, 399, x1+1.4, 403), u+2.4, u-4); parels(g, [((x0+x1)/2, 406), ((x0+x1)/2, 431)], 6, 2.6, u, mat=HOUT)
    bk(g, (562, 266, 573, 432), 9, -4); [bk(g, (561, y, 574, y+3), 12, 7) for y in (271, 276, 281, 304, 309, 331, 336, 341)]; rand_78(g, box(563, 286, 572, 302), 1.6, 9, 1.2); rand_78(g, box(563, 313, 572, 329), 1.6, 9, 1.2); parels(g, [(567.5, 361), (567.5, 431)], 7.4, 3, 9, mat=HOUT)
    # de ramen, elk met een gezwenkt hoofdje en een vierpas
    for x, a, e in ramen:
        v = box(a, 357, e, 432); o = box(a+10, 366, e-10, 440); bk(g, v.difference(o), 4, -4); bk(g, v.difference(box(a+4, 361, e-4, 440)), 6, 4); bk(g, (a-1, 354, e+1, 358), 8, -2); bk(g, o.intersection(box(0, 0, 999, 432)).difference(box(a+14, 370, e-14, 440)), -2, -8); bk(g, o.intersection(box(0, 0, 999, 431)), -5.6, -6.6, GLAS)
        S = [(39, 355), (39, 350), (42, 347), (40, 344), (36, 346), (34, 350), *vloei([(29, 352), (20, 351.6), (13, 351), (8, 353)], 3)]; bk(g, Polygon([*[(x-p, y) for p, y in S], *[(x+p, y) for p, y in S[::-1]]]).buffer(0), 7, 1); bk(g, unary_union([Point(x+5*math.sin(t_), 344-5*math.cos(t_)).buffer(3.4, 8) for t_ in (math.pi*i/2 for i in range(4))]+[Point(x, 344).buffer(4)]), 5, .6); [schijf(g, x+5*math.sin(t_), 344-5*math.cos(t_), [(1.6, 0), (1.6, .8), (0, 1.6)], 5, HOUT) for t_ in (math.pi*i/2 for i in range(4))]; schijf(g, x, 344, [(2, 0), (2, 1), (0, 2)], 5, NOTEN)


# --- Fig. 4: een venster met een gebroken fronton ----------------------------------------------
def zuil_4(g, x, u):
    """Een gedraaid zuiltje met een ringenhals, een geribde schacht en een gesneden voetstuk."""
    romp(g, x, 12, [(6.6, 697), (6.6, 827)], HOUT, u=u); hals(g, x, u, [(6.6, 699), (8.8, 696), (8.8, 690), (7, 687), (8.6, 683), (8.6, 677), (7, 674), (9.4, 670), (9.4, 664), (7.4, 661), (9.6, 657), (9.6, 653), (7, 651)], HOUT); hals(g, x, u, [(8, 847), (9.6, 844), (9.6, 839), (7.6, 836), (9, 832), (9, 828), (6.6, 825)], HOUT)
    bk(g, Polygon([(x-7, 652), (x-7, 640), (x-9.6, 622), (x-10, 613), (x+10, 613), (x+9.6, 622), (x+7, 640), (x+7, 652)]), u+7, u-7); bk(g, (x-11, 607, x+11, 613), u+10, u-9); [krul(g, x+s*5.6, 621, 5, s, 180 if s < 0 else 0, 1.4, .24, None, u+7, HOUT) for s in (-1, 1)]; acanthus(g, x, 628, 650, 12, u+7, 3, HOUT); [bk(g, (x-8+4*i, 615, x-6+4*i, 618), u+7.8, u+7, klein=.2) for i in range(5)]
    bk(g, (x-9, 847, x+9, 880), u+8, u-9); rand_78(g, box(x-8.4, 848, x+8.4, 879.4), 1.8, u+8, 1.4); [bk(g, ruit_(x, y, 3.6, 4.6), u+9.4, u+8) for y in (854.6, 863.6, 872.6)]; [bk(g, (x-w, y0, x+w, y1), u+d, u-9) for y0, y1, w, d in ((880, 883, 10.4, 10), (883, 889, 8.6, 8), (889, 893, 10.4, 10), (893, 897, 8.6, 8), (897, 902, 10.6, 10.6))]
    Z = [(9.6 if i % 2 else 5.6, 903+3.92*i) for i in range(15)]; bk(g, Polygon([*[(x-p, y) for p, y in Z], *[(x+p, y) for p, y in Z[::-1]]]), u+7, u-9); bk(g, (x-2.6, 907, x+2.6, 954), u+9, u+7); bol(g, x, 930, 2, 16, hoog=2.4, uit=u+8.6, mat=HOUT); bk(g, (x-10.4, 957, x+10.4, 962), u+10, u-9); bk(g, (x-9, 962, x+9, 1003), u+8, u-9); schijf(g, x, 987, [(5, 0), (5, 1.4), (3.4, 2.6), (2, 1.6), (0, 3.4)], u+8, HOUT)


def fig_4(g):
    c = 244.; Z = (176.6, 311.4); bk(g, box(128, 480, 360, 1003).difference(box(190, 600, 298, 975)), 0, -14, WIT); g.blokken((126, 1003, 362, 1066), [1003, 1047, 1066], 67, uit=4, voeg=1., diep=18)
    # het vakwerk
    balk(g, 128, 360, [(8, 478), (8, 486), (5, 489), (5, 493), (3, 495), (7, 499), (7, 507), (4, 510), (4, 514), (-10, 514), (-10, 478)], HOUT)
    for x0, x1 in ((128, 168), (320, 360)):
        for y0, y1, d in ((641, 657, 3), (711, 727, 3), (780, 797, 3), (850, 875, 4), (893, 901, 5), (960, 976, 4)): bk(g, (x0, y0, x1, y1), d, -10)
        bk(g, (x0, 875, x1, 893), 1.4, -10); [bk(g, LineString([(x0+20*i+a, 875.4), (x0+20*i+20-a, 892.6)]).buffer(2.2, cap_style=2), 3.4 if a else 3, 1.2) for i in range(2) for a in (0, 20)]; bk(g, (x0, 976, x1, 1003), 6, -10); kring(g, (155 if x0 < 200 else 333), 988, 5.6, [(0, 0), (0, 1.2), (1, 2), (2.6, 2), (3.4, 0)], 6, HOUT, 2)
    for m in (0, 1): f = lambda v: [(x if not m else 2*c-x, y) for x, y in v]; paal(g, *f([(132, 958), (164, 906)]), 11, 3, -10)
    # het kozijn met een gebogen bovendorpel vol blokjes
    boog = Polygon([(207, 851), *vloei([(207, 626), (219, 618), (232, 614), (c, 613), (256, 614), (269, 618), (281, 626)], 4), (281, 851)]); K = box(187, 586, 301, 862); bk(g, K.difference(boog), 6, -12); bk(g, boog.buffer(4).intersection(box(190, 590, 298, 851)).difference(boog), 8, 6); [bk(g, translate(rotate(box(-3, -3.6, 3, 3.6), (x-c)*.34, origin=(0, 0)), x, 601+((x-c)/50)**2*7), 9.4, 6) for x in (c+10.4*i for i in range(-4, 5))]; [bk(g, (x, 614+8.6*i, x+9, 619.6+8.6*i), 9.4, 6) for x in (190, 289) for i in range(5)]
    [bk(g, (x, 662, x+3, 850), 7.6, 6) for x in (190, 195, 290, 295)]; r = boog.buffer(-4, join_style=2); bk(g, boog.difference(r), -3, -9); ruit_lood(g, r, 25.4, 29.5, -6)
    [zuil_4(g, x, 12.) for x in Z]; [bk(g, (x-11, 607, x+11, 1003), 4, -10) for x in Z]
    # de kroonlijst en het gebroken fronton
    balk(g, 148, 340, [(24, 587), (24, 592), (20, 594.4), (0, 594.4), (0, 587)], HOUT); [balk(g, a, e, [(19, 594), (16, 600), (12, 603), (12, 607.4), (0, 607.4), (0, 594)], HOUT) for a, e in ((148, 190), (298, 340))]; bk(g, Polygon([(187, 587), (c-13, 540), (c+13, 540), (301, 587)]), 9, 0); bk(g, box(200, 572, 288, 586).intersection(Polygon([(190, 587), (c-30, 575), (c, 572), (c+30, 575), (298, 587)])), 11, 9)
    for s in (-1, 1):
        a, e = sorted((c+s*101, c+s*57)); balk(g, a, e, [(27, 572), (27, 577), (22, 580), (22, 585), (24, 587), (0, 587), (0, 572)], HOUT); R = [(c+s*56, 587), (c+s*60, 574), (c+s*14, 531), (c+s*12, 545)]; bk(g, Polygon([(c+s*58, 587), (c+s*62, 573), *vloei([(c+s*50, 567), (c+s*36, 553), (c+s*24, 535), (c+s*16, 521)], 4), (c+s*13, 521), (c+s*13, 546)]).buffer(0), 14, 0); bk(g, Polygon([(c+s*56, 584), (c+s*52, 573), (c+s*12, 535), (c+s*12, 545)]).buffer(0), 20, 14); bk(g, LineString([(c+s*52, 571.6), (c+s*13, 533.6)]).buffer(1.8, cap_style=2), 23, 14)
        schijf(g, c+s*70, 558, [(13.6, 0), (13.6, 2), (11.6, 4), (9.6, 2.4), (8, 2.4)], 12, HOUT); bk(g, Point(c+s*70, 558).buffer(12, 14), 12.4, 4); bloem(g, c+s*70, 558, 9, 7, 14, HOUT); bloemblad(g, c+s*82, 569, 32, 12, s*36, 4, 11, 1, HOUT); bloemblad(g, c+s*84, 571, 22, 8, s*62, 3, 11, 1, HOUT)
    bk(g, (c-13, 517, c+13, 552), 17, 0); rand_78(g, box(c-11, 528, c+11, 551), 2, 17, 1.6); bk(g, (c-15, 513, c+15, 518), 20, 0); hals(g, c, 10, [(11, 514), (12, 511), (8, 508), (9, 504), (12.4, 498), (12.4, 491), (9, 484), (6.6, 481), (7.6, 478), (4, 472), (.3, 467)], HOUT)
    # de vensterbank, het fries en de balusters
    balk(g, 189, 299, [(17, 851), (17, 856), (13, 859), (13, 864), (9, 867), (9, 872), (5, 875), (0, 875), (0, 851)], HOUT); bk(g, (187, 874, 301, 894), 4, -10); steel(g, vloei([(200+8.8*i, 884.6+(3.6 if i % 2 else -3.6)) for i in range(11)], 4), 1.5, 1.5, 4, 1, HOUT); [bloemblad(g, 200+8.8*i, 884.6+(1.6 if i % 2 else -1.6), 7, 4, 180 if i % 2 == 0 else 0, 1.6, 4, 1, HOUT) for i in range(1, 10)]
    balk(g, 189, 299, [(12, 893), (12, 898), (8, 901), (0, 901), (0, 893)], HOUT); bk(g, (198, 900, 290, 960), -4, -10, NOTEN); [bk(g, (x, 900, x+8, 960), 5, -10) for x in (189, 291)]; [hals(g, x, 3, [(4.4, 958), (4.4, 954.6), (2.4, 952), (4, 948), (4.4, 942), (2.4, 939), (3.6, 936.6), (3.6, 934.6), (2, 932), (4.4, 928), (3.8, 916), (2.4, 909), (4.2, 906), (4.2, 900.6)], HOUT) for x in (216, 234.6, 253.4, 272)]; balk(g, 189, 299, [(6, 957), (9, 961), (9, 966), (6, 969), (6, 976), (12, 979), (12, 986), (9, 989), (9, 1003), (0, 1003), (0, 957)], HOUT)


def fig_4a(g):
    P = Polygon([(840, 455), (829, 455), (829, 466), (821, 468), (819, 474), *vloei([(812, 478), (807, 486), (811, 491)], 3), (811, 498), *vloei([(811, 504), (815, 510), (820, 511)], 3), (820, 527), *vloei([(814, 531), (808, 539), (814, 544)], 3), (814, 583), (821, 585), (821, 612), *vloei([(817, 619), (817, 627), (822, 633)], 3), (820, 640), (820, 646), (823, 658), (823, 690), (840, 690)]).buffer(0); bk(g, P, 15, -15); bk(g, P.buffer(-1.4), 15.6, 15, KOPS); bk(g, (840, 447, 873, 696), 15, -15, WIT); bk(g, (841, 448, 872, 695), 15.6, 15, BAK)


# --- Fig. 5: het venster van een russische isba ------------------------------------------------
def fig_5(g):
    c = 567.5; S = (456., 679.); X = [401, 440, 476, 513, 549, 586, 622, 659, 696, 734]
    for a, e in zip(X, X[1:]): bk(g, box(a+.5, 472, e-.5, 1021).difference(box(474, 598, 661, 1022)), 1.4 if X.index(a) % 2 else 0, -8); bk(g, box(a-.6, 473, a+.6, 1020).difference(box(474, 598, 661, 1022)), -.6, -7, NOTEN, klein=.2) if a > 401 else None
    [bk(g, (393+k, y0, 744-k, y1), d, -10) for y0, y1, d, k in ((1021, 1047, 3, 0), (1047.6, 1076, 4, 4), (1076.6, 1104, 3, 1))]
    # de kroonlijst met een schulprand en een franje
    bk(g, (397, 570, 738, 574), 17, 0); balk(g, 432, 703, [(15, 574), (15, 577), (11, 580), (11, 598), (0, 598), (0, 574)], HOUT); [bk(g, Point(x, 588).buffer(5, 8).intersection(box(0, 0, 999, 588)), 13.4, 11) for x in (438.6+11.7*i for i in range(23))]; [bk(g, Point(x, 588).buffer(2, 6).intersection(box(0, 0, 999, 587)), 14, 13.3, NOTEN, klein=.2) for x in (438.6+11.7*i for i in range(23))]; [bk(g, Polygon([(x-4.4, 590), (x+4.4, 590), (x+4.4, 594), (x, 598.6), (x-4.4, 594)]), 13.4, 11) for x in (438.6+11.7*i for i in range(23))]; bk(g, (433, 588, 702, 590.4), 14.4, 11)
    # de uitgezaagde kroon en de twee kleine kronen op de hoeken
    R = [(6, 472), (6, 484), (13, 484), (13, 490), (22, 491), (21, 497), (15, 499), (18, 507), (24, 507), (24, 512), (18, 516), (18, 520), (24, 526), (34, 523), (34, 516), (44, 516), (45, 520), (53, 518), (60, 521), (60, 527), (69, 527), (72, 535), (80, 537), (78, 545), (83, 548), (80, 557), (87, 563), (92, 569), (0, 569)]
    K = Polygon([*[(c+p, y) for p, y in R], *[(c-p, y) for p, y in R[::-1]]]).buffer(0); z = leg(zaag(B_185, 'kroon5', (567.5, 525), 190, 86, licht=0, s=.5, niveau=.45, om=1), c, 525).intersection(K.buffer(-2.4)); z = unary_union([d for d in delen(z.buffer(.2)) if d.area > 2.4]); delen_(g, K.difference(z), 9, 5.4, HOUT, 2); bk(g, K.buffer(-1), 5.4, 3, NOTEN); bk(g, (c-18, 521, c+18, 524), 10.4, 9)
    h = zaag(B_185, 'hoek5', (456, 541), 50, 54, licht=0, s=.4, niveau=.45, om=1, klein=1, effen=.15); r = [(7, 515), (6, 522), (10, 531), (6, 537), (14, 535), (17, 541), (15, 546), (22, 546), (22, 553), (15, 554), (14, 560), (17, 569), (0, 569)]
    for x in S: V = Polygon([*[(x+p, y) for p, y in r], *[(x-p, y) for p, y in r[::-1]]]).buffer(0); q = leg(h, x, 541).intersection(V.buffer(-2.4)); delen_(g, V.difference(q), 9, 5.4, HOUT, 2); bk(g, V.buffer(-1), 5.4, 3, NOTEN)
    # de uitgezaagde stijlen met hun gedraaide voeten
    st = zaag(B_185, 'stijl5', (456, 697), 36, 196, licht=0, s=.4, niveau=.45, om=1, klein=1, effen=.15); vt = zaag(B_185, 'voet5', (456, 1028), 36, 112, licht=0, s=.4, niveau=.45, om=1, klein=1, effen=.15)
    for x in S:
        bk(g, (x-15, 598, x+15, 1021), 4, -6, NOTEN); B = box(x-12.6, 598.4, x+12.6, 972).difference(leg(st, x, 697).intersection(box(0, 601, 999, 794.6))); delen_(g, B, 8.6, 4, HOUT, 2); w = unary_union([Point(x, 698).buffer(13, 16)]); kr = w.difference(unary_union([rotate(Polygon([(x-1, 695.6), (x-5.4, 688.6), (x, 687), (x+5.4, 688.6), (x+1, 695.6)]), 90*i, origin=(x, 698)) for i in range(4)])); bk(g, w, 5, 4, NOTEN); bk(g, kr, 10, 5); bk(g, box(x-9, 800, x+9, 966), 9.6, 8.6)
        o = box(x-12.6, 973, x+12.6, 1021).difference(leg(vt, x, 1028)); delen_(g, o, 8.6, 4, HOUT, 2); bk(g, (x-13.6, 1021, x+13.6, 1048), 14, 2); piramide(g, box(x-11, 1024, x+11, 1046), 14, 5, HOUT); hals(g, x, 7, [(.3, 1082), (3, 1079), (4, 1076), (9, 1069), (10, 1064), (7, 1061), (9, 1057), (9.6, 1052), (11.6, 1050), (11.6, 1047)], HOUT)
    # het raam met een bovenlicht
    o = box(474, 598, 661, 1006); rand_78(g, o, 5, -2, 5); bk(g, o.difference(box(478.4, 602.4, 656.6, 1010)), -1.6, -7.6); v = [box(479, 603, 656, 686), box(479, 706, 557, 1004), box(577, 706, 656, 1004)]; [raam(g, q, -8, 7) for q in v]; bk(g, (476, 684, 659, 708), -2, -9); balk(g, 474, 661, [(3, 689), (3, 695), (0, 698), (0, 700), (-4, 700), (-4, 689)], HOUT); bk(g, (555, 706, 579, 1006), -3, -9); bk(g, (563, 706, 571, 1006), 0, -3)
    # de vensterbank met een franje
    balk(g, 470, 665, [(8, 1003), (8, 1008), (5, 1010), (5, 1019), (15, 1022), (15, 1029), (11, 1032), (11, 1040), (0, 1040), (0, 1003)], HOUT); [bk(g, Polygon([(x-7, 1040), (x+7, 1040), (x+4, 1044), (x+4, 1049), (x-4, 1049), (x-4, 1044)]), 10, 5) for x in (482+17.1*i for i in range(11))]; bk(g, (470, 1040, 665, 1062), 5, 1, NOTEN)


# --- Fig. 6: een raam tusschen gesneden kandelaberstijlen --------------------------------------
def kandelaber(g, x, u, anders):
    """Een gesneden stijl als een stapel vazen, ringen, bladkransen en gedraaide schachten, half uit het hout."""
    P = [(15, 1066), (15, 1052), (18, 1050), (18, 1047), (13, 1045), (16, 1041), (17, 1038), (12, 1036), (11, 1027), (15, 1024), (18, 1020), (18, 1016), (14, 1013), (16, 1008), (11, 1003), (15, 999), (17, 992), (15, 985), (12, 982), (10, 973), (14, 970), (14, 967), (9, 963), (13, 956), (15, 949), (15, 945), (11, 942), (10.6, 912), (14, 908), (15, 903), (12, 899), (13, 890), (11, 879), (14, 874), (14, 871), (11, 869), (13, 864), (11, 860), (15, 857), (15, 853), (11, 849), (10.4, 803), (14, 801), (14, 798), (12, 796), (13.4, 790), (11, 783), (15, 780), (15, 777), (9, 775), (8, 763), (12, 748), (14, 741), (17, 738), (17, 733)]; hals(g, x, u, P, HOUT, 2); bk(g, (x-19, 724, x+19, 733), u+16, u-6); bk(g, (x-17, 1064, x+17, 1068), u+17, u-6)
    vol = lambda y0, y1, r, n, s: [stok(g, (x+r*math.sin(a), u+r*math.cos(a), y), (x+r*math.sin(b), u+r*math.cos(b), y+d), 1.5, 1.5, HOUT) for k in range(n) for i in range(8) for d in [(y1-y0)/8] for y in [y0+i*d] for a in [s*(k*2*math.pi/n+i*.26)] for b in [a+s*.26] if math.cos(a) > -.1 and math.cos(b) > -.1]
    vol(805, 847, 10.6, 7, -anders); wanden(g, x, 11, lambda h: bk(h, (-1.2, 914, 1.2, 940), 1, -1, klein=.2), tuple(range(-80, 81, 20)), u) if anders > 0 else vol(912, 941, 10.8, 7, 1)
    for s in (-1, 1): krul(g, x+s*8.4, 748, 6.4, s, 180 if s < 0 else 0, 1.5, .24, None, u+11, HOUT); krul(g, x+s*8, 768, 6, -s, 180 if s < 0 else 0, 1.4, .24, None, u+9, HOUT); krul(g, x+s*9, 957, 5.4, s, 180 if s < 0 else 0, 1.4, .24, None, u+11, HOUT)
    krans = lambda y0, y1, r, n=7, w=9: wanden(g, x, r, lambda h: acanthus(h, 0, y0, y1, w, 0, 3, HOUT), tuple(range(-75, 76, 25)), u); krans(783, 797, 12); krans(876, 898, 12); acanthus(g, x, 744, 774, 13, u+9, 4, HOUT); acanthus(g, x, 948, 966, 12, u+12, 3, HOUT)
    knop = lambda y, r, n, w: [bol(h, 0, y, w, w*1.2, hoog=1.8, mat=HOUT) for h in ()] or wanden(g, x, r, lambda h: bol(h, 0, y, w, w*1.3, hoog=2., uit=0, mat=HOUT), tuple(np.linspace(-78, 78, n)), u)
    knop(864.6, 12.4, 7, 2.2); knop(1018, 17.6, 9, 2.2); knop(976, 10.4, 6, 2.); [wanden(g, x, 15.6, lambda h: schijf(h, 0, 992, [(5, 0), (5, 1.4), (3.4, 2.4), (2, 1), (0, 2.4)], 0, HOUT), (-50, 0, 50), u)]; wanden(g, x, 10.8, lambda h: bk(h, (-1.8, 1028, 1.8, 1035.6), 1.6, -1), tuple(range(-75, 76, 25)), u); wanden(g, x, 13, lambda h: acanthus(h, 0, 1002, 1013, 9, 0, 3, HOUT), (-60, -20, 20, 60), u)
    [bk(g, Polygon([(x+s*18, 1066), (x+s*18, 1052), (x+s*13, 1052), (x+s*14, 1058), (x+s*10, 1066)]), u+16, u) for s in (-1, 1)]; bk(g, Point(x, 1052).buffer(12, 12).intersection(box(0, 1052, 1999, 1066)), u+18, u)


def fig_6(g):
    bk(g, (789, 700, 1008, 723), 10, -24); bk(g, (791, 722, 1006, 727), 13, -24); bk(g, (789, 1068, 1008, 1104), 10, -24); bk(g, (789, 1066, 1008, 1072), 22, -24); [bk(g, (x, 723, x+6, 1068), 8, -24) for x in (789, 1002)]; [bk(g, (a, 727, e, 1068), -8, -24, NOTEN) for a, e in ((795, 838), (958, 1002))]; [kandelaber(g, x, -4., s) for x, s in ((816, 1), (980.5, -1))]
    [bk(g, (a, 727, e, 1068), 2, -24) for a, e in ((836, 842), (954.6, 960.6))]; bk(g, (842, 727, 954.6, 734), 1, -24); balk(g, 836, 961, [(6, 840), (6, 847), (3, 850), (3, 858), (7, 862), (7, 868), (1, 870), (1, 877), (-24, 877), (-24, 840)], HOUT); balk(g, 836, 961, [(3, 1048), (9, 1053), (9, 1059), (14, 1062), (14, 1068), (-24, 1068), (-24, 1048)], HOUT)
    # het glas in lood: ronde ruiten in een rand van rechthoekjes
    for y0, y1, r0, n in ((734, 840, 757.2, 5), (876, 1048, 901, 9)):
        o = box(842, y0, 954.6, y1); rand_78(g, o, 5, -8, 4); v = box(847, y0+5, 949.6, y1-5); bk(g, v, -9.6, -10.6, GLAS); C = [(864.6+16.9*i, r0+16.7*j) for i in range(5) for j in range(n)]; [bk(g, ring_(x, y, 7.2, 8.5, 12), -8.4, -9.8, LOOD, klein=.1) for x, y in C]; e = box(855.6, r0-9, 941.4, r0+16.7*(n-1)+9); bk(g, e.buffer(.8, join_style=2).difference(e.buffer(-.4, join_style=2)), -8.7, -9.8, LOOD); bk(g, v.difference(v.buffer(-1.2, join_style=2)), -8.7, -9.8, LOOD)
        [bk(g, (x-.6, a, x+.6, b_), -8.8, -9.8, LOOD, klein=.1) for x in (872.8, 889.8, 906.8, 923.8) for a, b_ in ((y0+5, r0-9), (r0+16.7*(n-1)+9, y1-5)) if b_-a > 1]; [bk(g, (a, y-.6, b_, y+.6), -8.8, -9.8, LOOD, klein=.1) for y in (r0-8.4+16.7*k for k in range(0, n+1, 2)) for a, b_ in ((847, 855.6), (941.4, 949.6))]


# --- Fig. 7: een venster met een segmentfronton ------------------------------------------------
def fig_7(g):
    c = 235.; S = lambda f, y: Polygon([*vloei([(c-90*f, y+30), (c-60*f, y+13), (c-30*f, y+3), (c, y), (c+30*f, y+3), (c+60*f, y+13), (c+90*f, y+30)], 5), (c+90*f, y+34), (c-90*f, y+34)]); V = S(1, 1196.4); bk(g, box(158, 1228, 312, 1468).difference(box(184, 1266, 286, 1440)), 0, -10, WIT); bk(g, S(1, 1200), 6, 0)
    fr = leg(zaag(B_185, 'fries7', (235, 1213), 140, 28, licht=1, s=.4, niveau=.5, om=1, klein=1, effen=.15), c, 1213).intersection(S(.82, 1204.6).buffer(-1)); bk(g, S(.86, 1204), 6.6, 6, NOTEN); [bk(g, d, 9, 6.6, klein=1) for d in delen(fr)]; kring(g, c, 1212.6, 10.4, [(0, 0), (0, 2), (1, 2.8), (2.4, 2)], 6.6, HOUT, 2)
    for a, b_, u in ((0, 3.6, 24), (3.6, 7, 19)): w = V.difference(translate(V, 0, b_)) if not a else translate(V, 0, a).difference(translate(V, 0, b_)); delen_(g, w.intersection(box(100, 1100, 400, 1230)), u, 0, HOUT, 4)
    balk(g, 154, 316, [(20, 1225), (20, 1229), (15, 1232), (15, 1235), (0, 1235), (0, 1225)], HOUT); bk(g, (172, 1235, 298, 1250), 5, 0); [bk(g, (177+6.2*i, 1237, 180.6+6.2*i, 1246), 9, 5) for i in range(19)]; bk(g, (228, 1236, 242, 1247), 10, 5); balk(g, 174, 296, [(12, 1247), (12, 1250), (7, 1253), (10, 1256), (10, 1260), (4, 1264), (0, 1264), (0, 1247)], HOUT)
    n_ = [(0, 1177), (3, 1182), (6, 1185), (3, 1189), (9, 1191), (13, 1195), (16, 1193), (17, 1198), (0, 1198)]; F = Polygon([*[(c+p, y) for p, y in n_], *[(c-p, y) for p, y in n_[::-1]]]).buffer(0).difference(V); bk(g, F, 22, 18); schijf(g, c, 1185, [(2, 0), (2, 1), (0, 1.8)], 22, HOUT)
    # de lijst om het raam, naar onder iets wijder, met hangende stukken onder de kroonlijst en krullen op de bank
    lijst_ = Polygon([(175, 1252), (295, 1252), (304, 1437), (166, 1437)]); o = box(184, 1268, 286, 1437); bk(g, lijst_.difference(o), 5, -7); bk(g, lijst_.difference(Polygon([(181, 1262), (289, 1262), (294, 1440), (176, 1440)])), 7.6, 5); rand_78(g, box(181, 1264, 289, 1441), 2.2, 5, 1.6)
    for s in (-1, 1): a, e = sorted((c+s*64, c+s*75)); bk(g, (a, 1234, e, 1270), 11, 0); [bk(g, (a+2+3*i, 1238, a+3.4+3*i, 1262), 12, 11, klein=.1) for i in range(3)]; bk(g, (a-2, 1234, e+2, 1238), 14, 0); hals(g, c+s*69.6, 6, [(.3, 1278), (2, 1275), (5, 1272), (5.6, 1268), (3, 1265)], HOUT); krul(g, c+s*62, 1424, 7, s, 180 if s < 0 else 0, 1.4, .24, None, 8, HOUT); bk(g, box(*sorted((c+s*57, c+s*70))[:1], 1431, sorted((c+s*57, c+s*70))[1], 1437), 12, 0)
    bk(g, (229.6, 1268, 240.4, 1437), 1, -8); balk(g, 184, 286, [(3, 1319), (3, 1325), (0, 1328), (0, 1331), (-8, 1331), (-8, 1319)], HOUT); [raam(g, box(a, y0, e, y1), -5, 4) for a, e in ((184, 230), (240, 286)) for y0, y1 in ((1268, 1320), (1330, 1437))]
    # de bank en de gesneden borstwering
    balk(g, 160, 310, [(16, 1437), (16, 1444), (12, 1447), (0, 1447), (0, 1437)], HOUT); zm = [(74, 1447), (74, 1457), (66, 1458), (62, 1463), (56, 1460), (30, 1461), (18, 1463), (12, 1467), (6, 1466), (3, 1471), (0, 1472), (0, 1447)]; Z = Polygon([*[(c+p, y) for p, y in zm], *[(c-p, y) for p, y in zm[::-1]]]).buffer(0); bk(g, Z, 5, 0); bk(g, Z.buffer(-1.6), 5.5, 5, NOTEN); zo = leg(zaag(B_185, 'zoom7', (235, 1457), 142, 28, licht=1, s=.4, niveau=.5, om=1, klein=1, effen=.15), c, 1457).intersection(Z.buffer(-1)); [bk(g, d, 7.6, 5.5, klein=1) for d in delen(zo)]


def fig_7a(g):
    st = lambda v, m=HOUT, u=15., k=1: (bk(g, v, u, -u, m), k and bk(g, v.buffer(-1.2, join_style=2), u+.6, u, KOPS)); st(box(933, 487, 943, 516)); st(Polygon([(930, 516), (980, 514), (980, 521), (930, 523)]), LOOD, 16, 0); st(box(933, 523, 943, 580)); st(box(943.4, 523, 951, 565.6), HOUT, 13); st(Polygon([(943.4, 566), (978, 566), (978, 586), (946, 586), (943.4, 580)]))
    bk(g, (951, 523, 978, 566), 9, -15); rand_78(g, box(953, 526, 977, 564), 2.4, 9, 1.6); st(Polygon([(965, 586), (978, 586), (985, 624), (968, 624), (966, 612), (970, 604)]).buffer(0)); st(box(951, 588, 957, 663), HOUT, 11); [bk(g, (949, y, 959, y+4), 13, -13) for y in (590, 606, 646, 656)]; bk(g, (957, 590, 966, 660), 7, -11); st(box(965, 652, 972, 688)); st(box(979, 626, 1006, 652)); [bk(g, (x, 652, x+7, 684), 13, -13) for x in (979, 1000)]; bk(g, (988, 652, 992, 684), 12, -12, GLAS); bk(g, Polygon([(980, 487), (1006, 487), (1006, 626), (985, 626), (980, 588)]), 15, -15, WIT); bk(g, Polygon([(981.4, 488), (1005, 488), (1005, 625), (986.4, 625), (981.4, 588)]), 15.6, 15, BAK)


# --- Fig. 8: een halve omlijsting met een golvenden rand ----------------------------------------
def fig_8(g):
    c = 401.; T = [(0, 1157), (5, 1167), (13, 1170), (15, 1176), (10, 1183), (7, 1188), (9, 1193)]; W = vloei([(9, 1193), (15, 1196.6), (22, 1199), (29, 1201), (36, 1206), (43, 1207), (49, 1202), (54, 1204), (61, 1201), (67, 1196), (75, 1192), (84, 1191), (92, 1196), (98, 1205), (99, 1214), (96, 1222), (90, 1227), (92, 1233), (89, 1240), (91, 1252), (95, 1268), (96, 1284), (93, 1294), (97, 1298), (104, 1302), (107, 1306), (103, 1309), (97, 1312), (95, 1319), (96, 1331), (93, 1345), (89, 1360), (89, 1372), (92, 1380), (93, 1395), (92, 1410), (94, 1418), (100, 1424), (101, 1429), (96, 1433), (91, 1441), (86, 1448), (77, 1450), (65, 1446), (57, 1442), (45, 1447), (34, 1445), (27, 1441), (19, 1439.6), (12, 1441)], 3); N_ = [(12, 1449), (6, 1453), (3, 1461), (0, 1468)]
    h = [*T, *W, *N_]; V = Polygon([*[(c+p, y) for p, y in h], *[(c-p, y) for p, y in h[::-1]]]).buffer(0).difference(box(c-72, 1221, c+72, 1422)).intersection(box(357, 1100, 520, 1500)); [bk(g, d, 6, 0) for d in delen(V)]; O = Polygon([*[(c+p, y) for p, y in h], *[(c-p, y) for p, y in h[::-1]]]).buffer(0)
    delen_(g, O.difference(O.buffer(-2)).intersection(box(357, 1100, 520, 1500)), 7.6, 6); z = leg(zaag(B_185, 'zwart8', (445, 1300), 130, 330, licht=0, s=.4, niveau=.4, klein=1, effen=.15), 445, 1300); q = O.buffer(-6.6).difference(box(c-74, 1218, c+74, 1425)).intersection(box(358, 1100, 520, 1500)).difference(box(400, 1184, 402, 1200)); [bk(g, d, 6.7, 5.9, NOTEN, klein=1.4) for d in delen(z.intersection(q)) if d.area > 1.4]
    # de binnenlijst en de dagkant
    for a, u1, u0 in ((72, 9, 0), (69.4, 6, -14), (66.6, 3, -14)): bk(g, box(c-a, 1293-a, c+a, 1350+a).difference(box(c-a+2.8, 1295.8-a, c+a-2.8, 1347.2+a)).intersection(box(357, 1100, 520, 1500)), u1, u0)
    raam(g, box(357, 1229.2, c+63.8, 1413.8), -9, 6)


# --- Fig. 9a, 9b en 9c: bekroningen als een baldakijn --------------------------------------------
def spijl(g, x, u, P, voet): hals(g, x, u, P, HOUT); bk(g, (x-7, voet[0], x+7, voet[1]), u+7, u-7)


ZIJ_9 = [(960, 1437), (1020, 1437), (1021, 1518), (1016, 1505), (1013, 1500), (1005, 1501), (1001, 1494), (1003, 1487), (1005, 1480), (1000, 1470), (990, 1469), (985, 1463), (970, 1457), (961, 1448)]
KOM_9 = [(975, 1441), (1000, 1442), (1010, 1447), (1008, 1452), (998, 1448), (988, 1448), (982, 1452), (977, 1447)]


def zijstuk(h, f, dy, d=3., boven=1374):
    """De zijkant van een bekroning: een bord met lijsten en een gezaagde console tegen den muur; `f` zet een x van fig. 9c om in de plaatselijke x."""
    v = lambda P: Polygon([(f(x), y+dy) for x, y in P]).buffer(0); b_ = lambda x0, y0, x1, y1: v([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]); bk(h, b_(960, boven, 1020, 1412), d-1, 1-d); bk(h, b_(960, 1411, 1020, 1414), d+3, -d-3); bk(h, b_(960, 1414, 1020, 1424), d+1, -d-1); bk(h, b_(960, 1424, 1020, 1433), d+2.4, -d-2.4)
    k = v(ZIJ_9).difference(v(KOM_9)); [bk(h, e, d, -d) for e in delen(k)]; p = Point(f(1009), 1495+dy); schijf(h, p.x, p.y, [(4, 0), (4, 1.4), (2, 2.2), (0, 2)], d, HOUT)


def fig_9a(g):
    c = 787.5; U = 56.; R = [(0, 1107), (5, 1119), (15, 1120), (10, 1131), *vloei([(24, 1134), (38, 1143), (49, 1158), (53, 1169)], 4), (59, 1169), (56, 1177), (60, 1182), (65, 1187), (127, 1198), (130, 1193), (133, 1201), (140, 1213), (144, 1208), (147, 1216), (203, 1216), (207, 1208), (211, 1213), (209, 1225), (213, 1235)]
    B = [(57, 1235), *vloei([(48, 1246), (36, 1255), (22, 1260), (10, 1261)], 3), (10, 1277), (15, 1281), (8, 1280), (0, 1292)]; h = [*R, *B]; V = Polygon([*[(c+p, y) for p, y in h], *[(c-p, y) for p, y in h[::-1]]]).buffer(0); z = leg(zaag(B_185, 'gat9a', (787.5, 1200), 110, 190, licht=0, s=.9, niveau=.72, om=1), c, 1200).intersection(Point(c, 1187).buffer(48)); bk(g, V.difference(z), U+3, U-2); bk(g, ring_(c, 1187, 47, 50, 28).difference(z), U+4.4, U+3); schijf(g, c, 1184, [(9, 0), (9, 2), (7, 3.4), (5.4, 2)], U+3, HOUT)
    [bk(g, Polygon([(c+s*66, 1193), (c+s*128, 1203), (c+s*137, 1216), (c+s*122, 1213), (c+s*66, 1200)]).buffer(0), U+3.6, U+2.9, NOTEN) for s in (-1, 1)]; [bk(g, LineString([(c+s*65, 1190), (c+s*129, 1200.6), (c+s*139, 1215)]).buffer(1.8), U+6, U+3) for s in (-1, 1)]
    # de lijsten onder het bord, de spijlen op de hoeken en de zijstukken naar den muur
    for a, e in ((c-213, c-56), (c+56, c+213)): balk(g, a, e, [(U+7, 1234), (U+7, 1237), (U+2, 1240), (U+2, 1246), (U+5, 1248), (U+5, 1251), (U-3, 1251), (U-3, 1234)], HOUT)
    P = [(7, 1306), (7, 1302), (9, 1296), (9, 1289), (6.6, 1282), (6, 1278), (10, 1274), (10, 1271), (6, 1268), (6.4, 1252), (10, 1249), (10, 1246), (14.6, 1242), (14.6, 1236), (11, 1233), (15.6, 1229), (15.6, 1225), (9, 1219), (6, 1212), (11, 1208), (11, 1204), (5, 1201), (9, 1197), (10.4, 1190), (8, 1183), (3, 1180), (.3, 1179.6)]
    for s in (-1, 1): x = c+s*222.6; spijl(g, x, U, P, (1305, 1321)); bk(g, Polygon([(x-s*7, 1251), (x-s*24, 1251), (x-s*21, 1257), (x-s*14, 1260), (x-s*12, 1267), (x-s*7, 1267)]), U+3, U-3); straal(g, x, lambda h: zijstuk(h, lambda q: (1020-q)*(U-6)/60, -182, boven=1398), (0,), 0)
    bk(g, (c-220, 1236, c+220, 1240), U-3, 0, LOOD); bk(g, (c-222, 1240, c+222, 1254), 4, 0)


def fig_9b(g):
    c = 790.; U = 56.; R = [(0, 1309), (4, 1311), (6, 1318), (13, 1322), (13, 1326), *vloei([(19, 1328), (21, 1335), (17, 1343), (10, 1349)], 3), (12, 1354), (9, 1360), (13, 1365), (30, 1368), (31, 1377), (38, 1378), *vloei([(42, 1372), (48, 1369.4), (58, 1369)], 3), (147, 1391)]; K = [(147, 1433), (88, 1433), *vloei([(90, 1440), (87, 1448), (79, 1451), (70, 1448), (62, 1441), (54, 1440), (40, 1442), (25, 1442)], 3), (26, 1449), (20, 1448), (17, 1458), (11, 1455), (10, 1462), (4, 1466), (0, 1475)]
    links = [(212, 1433), (212, 1399), (208, 1396), (203, 1398), (201, 1401)]; r_ = [*R, *K]; l_ = [*R[:-1], *links[::-1], (212, 1433), *K[1:]]; V = Polygon([*[(c+p, y) for p, y in r_], *[(c-p, y) for p, y in l_[::-1]]]).buffer(0); z = leg(zaag(B_185, 'gat9b', (790, 1395), 180, 176, licht=0, s=.9, niveau=.74, om=1), c, 1395); z = unary_union([d for d in delen(z) if d.area > 60 and 1376 < d.centroid.y < 1436]+[Point(c+s*9.4, 1333.6).buffer(2.4, 8) for s in (-1, 1)]); bk(g, V.difference(z), U+3, U-2)
    [krul(g, c+s*48, 1387, 9.4, s, 180 if s > 0 else 0, 1.2, .3, None, U+2.6, HOUT) for s in (-1, 1)]; [krul(g, c+s*79, 1441, 7, -s, 90, 1.2, .26, None, U+3, HOUT) for s in (-1, 1)]; bk(g, (937, 1391.4, 938, 1433), U+2.6, U-1.6, KOPS); [bk(g, (c-w, y, c+w, y+2.4), U+4.6, U+3) for w, y in ((12, 1323), (11, 1354), (27, 1369))]
    # de lijsten, de spijl links, het zijstuk en de dekplank
    for y0, y1, d in ((1410, 1413, 5), (1417, 1419, 4.4)): bk(g, (c-212, y0, c+147, y1), U+d, U+2.9)
    for a, e in ((c-212, c-88), (c+88, c+147)): balk(g, a, e, [(U+3, 1420), (U+3, 1427), (U+7, 1429), (U+7, 1433), (U-3, 1433), (U-3, 1420)], HOUT)
    P = [(8, 1470), (8, 1467), (6, 1464), (11, 1460), (11.6, 1455), (9, 1450), (11, 1447), (11, 1444), (7, 1440), (8, 1434), (12, 1431), (12, 1424), (15, 1421), (15, 1414), (18.6, 1411), (18, 1408), (10, 1401), (8, 1397), (10, 1394), (8, 1390), (8, 1378), (10, 1374), (6, 1370), (11.6, 1365), (11.6, 1361), (6, 1357), (9, 1352), (7, 1345), (3, 1340), (.3, 1338)]; x = 565.; spijl(g, x, U, P, (1469, 1510)); rand_78(g, box(x-6, 1472, x+6, 1482), 1.4, U+7, 1.2); straal(g, x, lambda h: zijstuk(h, lambda q: (1020-q)*(U-6)/60, 0), (0,), 0); bk(g, (567, 1412, 936, 1416), U-2, 0, LOOD); bk(g, (567, 1416, 936, 1433), 4, 0)


def fig_9c(g):
    zijstuk(g, lambda q: q, 0); x = 951.6; hals(g, x, 0, [(.4, 1486), (3, 1482), (4, 1477), (9, 1470), (10, 1466), (7, 1462), (10.6, 1456), (10.6, 1452), (7, 1449), (8, 1434), (12, 1431), (12, 1424), (15, 1421), (15, 1414), (18, 1411), (10, 1401), (11, 1397), (8, 1393), (8, 1378), (11, 1374), (6, 1370), (11.6, 1365), (11.6, 1361), (6, 1357), (9, 1352), (7, 1345), (3, 1341), (.3, 1339)], HOUT); bk(g, (1021, 1338, 1029, 1521), 14, -14, WIT)


@blad(B_185, 'Raambekleedingen', (-24, 12), 1590)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_4a, fig_5, fig_6, fig_7, fig_7a, fig_8, fig_9a, fig_9b, fig_9c): f(g)
