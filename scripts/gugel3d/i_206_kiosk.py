"""Gugel, plaat IV.68: kiosk. Een achtkante toren met een omgang, een trap en een bolvormig dak, links van buiten en rechts doorgesneden,
met de plattegrond en vier details. De toren is rondom gebouwd; alleen het kwart rechtsvoor is weggenomen, zodat het binnenwerk te zien is."""
from shapely.geometry.polygon import orient
from i_59_verschillende_vloeren import *
from i_47_torendaken import wanden, stok, kromme_47, los_kopie, LEIVORM
from i_78_zichtbare_kappen import draai_78, dwars_78, stang_78
from i_85_schoorsteenen import kern_
from i_139_balkprofielen import trek_
from i_163_loges import st
from i_193_dakvoeten import V_, zg
from i_194_balkons import kap4, stijl4

B_206 = '240L'
C = 576.                                                                       # de as van de toren
T8_, C8_ = math.tan(math.pi/8), math.cos(math.pi/8)
sin_, cos_ = (lambda a: math.sin(math.radians(a))), (lambda a: math.cos(math.radians(a)))


# ---- hulp: hoeken lopen van 0 (voor) via 90 (rechts) en 180 (achter) ----
def zijden(a0, a1):
    """De zijden van de achthoek tussen twee zijmiddens: hele, alleen de rechterhelft en alleen de linkerhelft."""
    R = {f for f in range(0, 360, 45) if a0 <= f and f+22 <= a1}; L = {f % 360 for f in range(0, 361, 45) if f-22 >= a0 and f <= a1}; return [(sorted(R & L), -1, 1), (sorted(R-L), 0, 1), (sorted(L-R), -1, 0)]


def hoekpunten(a0, a1): return [k*45+22.5 for k in range(8) if a0 < k*45+22.5 < a1]


def vlakken(g, bereik, U, w, doe):
    """Teken doe(h, x0, x1) op elke zijde, met het nulvlak op afstand U voor de as; x0 en x1 zijn de grenzen."""
    for hoeken, p, q in zijden(*bereik):
        if hoeken: wanden(g, C, U, lambda h: doe(h, p*w, q*w), hoeken)


def baan(g, V, Q, mat, dicht=False):
    """Een gesloten doorsnede Q = [(uitsprong, y), ...] langs de plattegrond V = [(x, uit), ...]."""
    d = list(orient(Polygon([(v, g.H-y) for v, y in Q]), 1).exterior.coords)[:-1]; g.zet(mat, 5, [round(w, 2) for x, u in V[::-1] for w in (x, -u)], 1 if dicht else 0, [round(w, 2) for e in d for w in e])


def ring8(g, R, Q, bereik, mat=HOUT, begin=None):
    """Een lijst om de achthoek, met de doorsnede ten opzichte van de zijden op afstand R."""
    a0, a1 = bereik; dicht = a1-a0 == 360; W = [(a, R/C8_) for a in hoekpunten(a0, a1)]; W = W if dicht else [(a0, R), *W, (a1, R)]; baan(g, [*([begin] if begin else []), *[(C+r*sin_(a), r*cos_(a)) for a, r in W]], Q, mat, dicht)


def wig(g, b, R, y0, y1, mat): kern_(g, [(C, 0), *[(C+r*sin_(a), r*cos_(a)) for a, r in [(b[0], R), *[(a, R/C8_) for a in hoekpunten(*b)], (b[1], R)]]], y0, y1, mat)


def radiaal(g, hoeken, doe):
    """Teken een staand vlak dat vanuit de as naar buiten loopt: x is de afstand tot de as."""
    w = Bouw(); w.X = 9e3; doe(Gevel(w, g.H))
    for e in w.d: [g.b.d.append({'g': [los_kopie(e)], 'm': [round(v, 5) for v in (sin_(a), cos_(a), 0, C, -cos_(a), sin_(a), 0, 0, 0, 0, 1, 0)]}) for a in hoeken]


def detail(g, hoeken, k, X0, rho, Y0, y, doe):
    """Zet een detail dat naar links uitsteekt, verkleind met k, op de hoeken: X0 komt op afstand rho van de as en Y0 op hoogte y."""
    w = Bouw(); w.X = 9e3; doe(Gevel(w, g.H)); m = rho+k*X0; t = g.H-y-k*(g.H-Y0)
    for e in w.d: [g.b.d.append({'g': [los_kopie(e)], 'm': [round(v, 5) for v in (-k*sin_(a), -k*cos_(a), 0, C+m*sin_(a), k*cos_(a), -k*sin_(a), 0, -m*cos_(a), 0, 0, k, t)]}) for a in hoeken]


# ---- A: de leuning en de balkkop van de omgang ----
def pas4(x, y, r, groot=1):
    """Een opening met vier lobben."""
    d, q, b = (.6*r, .41*r, .66*r) if groot else (.5*r, .5*r, .46*r); return unary_union([box(x-b, y-b, x+b, y+b)]+[Point(x+s*d, y+t*d).buffer(q, 4) for s in (1, -1) for t in (1, -1)])


def hoek_a(g, vol=0):
    """De stijl met zijn schoor, de balkkop met de liggende pinakel en het hangende knopje. Zonder `vol` loopt de stijl ongebroken door."""
    o = 0 if vol else -22; f = lambda P: [(a, y+o) for a, y in P]
    kap4(g, 270, 0, f([(0, 207), (9.8, 226), (9, 229), (4, 230), (4.6, 233), (7, 238), (6.8, 243), (10, 244.4)])); kap4(g, 270, 0, f([(10.4, 244.4), (10.4, 247), (8.8, 250), (10, 255), (8.4, 261), (10.4, 265)]))
    if vol: st(g, V_((259.6, 265), (280.4, 265), (280.4, 360), (259.6, 360)), -10.4, 10.4); st(g, V_((259.6, 367), [(264, 369), (270, 367.6), (276, 367)], (280.4, 364), (280.4, 455), (259.6, 455)), -10.4, 10.4)
    else: stijl4(g, 270, 0, 20.8, 265+o, 455, 1.6)
    st(g, V_((259.4, 394), (257, 400), (251, 401), (251, 406), [(256, 409), (256, 415)], [(250, 424), (240, 436), (231, 445)], (231, 450), (234, 452), (232, 454.6), (227, 455), (227, 463), (259.4, 463)), -4, 4)
    st(g, V_((220.6, 463.4), (261.6, 463.4), (261.6, 488), (253, 488), [(247, 482), (240, 480), (233, 482), (227, 488)], (220.6, 488)), -9, 9)
    stang_78(g, (220.6, 0, 475), (180, 0, 475), 8, HOUT, [(0, 8), (3, 6.4), (6, 6.4), (8, 9.8), (10, 10.6), (14, 10.6), (15.6, 6), (18.6, 6), (20, 9.6), (24, 9.8), (27, 8.8), (40.6, .2)])
    gedraaid(g, 272, 0, [(6, 488), (5.4, 494), (8, 498), (8, 500), (6.6, 501), (13, 504), (15, 505), (15, 509.6), (13, 510)], mat=HOUT)


def fig_a(g):
    hoek_a(g, 1); u = 25.; D = 60.; kops = lambda *P: zg(g, V_(*P), D, u)
    kops((252.6, 455), (356, 455), (354, 459), (356.6, 463), (252.6, 463)); zg(g, box(262, 463.4, 281, 487.6), D, u, ring=(271, 475)); st(g, V_((281.4, 463.4), (356, 463.4), (350, 470), (355, 478), (354, 486), (356, 488), (281.4, 488)), -10, 8)
    st(g, V_((281.4, 488), (296, 488), (300, 482), (304, 488), (318, 488), (322, 484), (328, 484), (332, 488), (341, 488), (344, 482), (348, 488), (356, 488), (356, 496), (328, 496), [(326, 493.6), (324, 493.6)], (321, 496), (281.4, 496)), 8, 11)
    a = 10.4; loop = lambda v: zg(g, v, 0, u, a=a)                                # de leuning, voor de stijl afgezaagd
    loop(V_((261, 272.6), (280, 272.6), (280, 276), (277, 279.6), (264, 279.6), (261, 276))); loop(box(265, 279.6, 275.4, 290)); loop(V_((264.4, 434), (277.6, 434), (277.6, 450), (270, 450), (264.4, 445)))
    gaten = unary_union([pas4(x, y, 17, (i+j) % 2) for i, x in enumerate((-20, 25)) for j, y in enumerate((311, 351, 384, 422))]); plank = box(-60, 290, u, 434).difference(box(-60, 359.6, u, 367.6)).difference(gaten)
    draai_78(g, [0, -1, 0, 270.6, 1, 0, 0, 0, 0, 0, 1, 0], lambda: [st(g, p, -2.6, 2.6) for p in delen(plank.intersection(box(-u, 0, -a, 9e3)))])
    # het stuk leuning in aanzicht: twee planken onder de handregel
    dwars_78(g, 322, 423.6, [(271.6, -9), (271.6, 9), (275, 9), (277.4, 6.4), (283, 6.4), (284, 8), (288, 8), (289.6, 4), (292, 4), (292, -4), (289.6, -4), (288, -8), (284, -8), (283, -6.4), (277.4, -6.4), (275, -9)])
    W = V_((325, 291), (423, 291), (421.6, 303), (424.4, 312), (422, 330), (423, 350), (421.4, 372), (423, 396), (325, 396)); open_ = unary_union([pas4(355, 336, 19.6), pas4(355, 295, 10, 0), pas4(355, 385, 11.6, 0), box(344, 386, 366, 400), pas4(400.6, 336, 11, 0), pas4(400.6, 293, 18), pas4(400.6, 382, 18.6), box(384, 392, 417, 400)])
    [st(g, p, -2.6, 2.6) for v in (box(0, 0, 377.8, 9e3), box(378.4, 0, 9e3, 9e3)) for p in delen(W.intersection(v).difference(open_))]


# ---- B: de dakvoet met de pinakel en de console ----
def hoek_b(g):
    """De pinakel op de hoek van het dak, met de twee balken en de uitgezaagde console die hem dragen."""
    c = 710; gedraaid(g, c, 0, [[(0, 233), (4, 238), (9, 244)], (10, 247), (9, 251), (5.4, 254), (5.4, 255), (13.6, 256), (13.6, 259), (8, 261), (6.4, 265), (9, 268.6), (15.4, 270), (15.4, 275), (7, 277), (8, 282), (11, 284), (15.6, 288.6), (15.6, 290), (10, 292)], mat=HOUT); stijl4(g, c, 0, 20.8, 292, 396, 1.6)
    gedraaid(g, c, 0, [(8, 396), (6, 402), (8, 408), (17, 409), (17, 414), (8, 416), ('t', 418, 428, 11.6), (7, 431), (11.6, 433), (11.4, 437), (6, 440), (3.6, 448), (3.6, 452)], mat=HOUT)
    st(g, V_((720.6, 342), (899.4, 342), (899.4, 372), (767, 372), [(758, 365.6), (747, 363), (736, 365.6), (727, 372)], (720.6, 372)), -8, 8); st(g, V_((771, 372.4), (905.6, 372.4), (905.6, 395), (790, 395), (786, 391), (783, 395.4), (775, 395.4), (775, 391), (771, 391)), -7, 7); g.knop(778.6, 382, 6.4, 'k2.4+1.6 r2-1 k1+1.4 r.6', 7, HOUT, 1)
    st(g, (797, 366.6, 877, 372), -9.4, 9.4)
    v = V_((790, 395.4), (790, 404), (797, 409), (803, 406), [(810, 412), (815, 428), (822, 436)], (829, 434), (829, 428), (831, 439), (838, 439), [(850, 433), (862, 434), (871, 443), (873, 453), (870, 464)], (859, 475), [(857, 483), (860, 491), (867, 495), (875, 493)], (879, 490), (884, 497), (888, 498), (897, 510), [(895, 517), (898, 523)], (905.6, 525), (905.6, 395.4))
    holte = unary_union([V_((861, 397.4), (886, 397.4), (889, 404), [(886, 410), (878, 412), (871, 409)], (868, 402)).difference(Point(882.6, 402).buffer(5.4, 6)), V_((903.6, 421), [(897, 423), (893, 418)], (889, 424), [(892, 432), (899, 434)], (903.6, 441))]); [st(g, p, -5, 5) for p in delen(v.difference(holte))]
    for x, y, r in ((882.6, 402, 5), (900, 403, 4.4), (898, 416, 4)): g.knop(x, y, r, 'k1.6+1.4 r1.2-.6 r.6', 5, HOUT, 1)
    g.knop(866, 483.6, 6.4, 'k1.4+1.6 r1.6-1 k1+1 r1', 5, HOUT, 1)


def fig_b(g):
    hoek_b(g); u, D = 13., 44.
    zg(g, V_((716, 333), (920, 333), (920, 341), (716, 341)), D, u); zg(g, box(900, 341.4, 919.6, 372), D, u, ring=(909, 357)); zg(g, box(906, 372.4, 941, 395), D, u, ring=(922, 384)); st(g, V_((920, 338), (974, 338), (966, 350), (971, 357), (969, 364), (973, 371), (920, 371)), -8, 8)
    st(g, V_((724, 332), (970, 237), (976, 241), (973, 250), (980, 262), (803, 332)), -8, 8); d = 107/277; nok = lambda a, e, t0, t1: [(x, 333-(x-700)*d-t) for x, t in ((a, t0), (e, t0), (e, t1), (a, t1))]
    zg(g, nok(702, 976, .6, 5), D, u); [zg(g, nok(a, e, 5.2+i*.1, 8.4+i*.5), D, u+.3, LEI, LEI) for i, (a, e) in enumerate(((703, 748), (745, 787), (784, 830), (827, 872), (869, 914), (911, 978)))]
    # de hoekstijl met de regel en het traliewerk erachter
    st(g, V_((903, 395.4), (912, 395.4), (912, 612), (903, 612), (903, 565), (897, 564), (899, 559), (893, 554), (892, 549), [(898, 544), (903, 536)]), -9, 9); st(g, (912.4, 395.4, 919.6, 612), -7, 7); zg(g, V_((920, 395.4), (941, 395.4), (941, 495), (946, 497), (946, 500), (941, 504), (941, 540), (914, 540), (914, 497), (920, 495)), D, u); [st(g, (x, 540.4, x+4.6, 612), -30, -4+i) for i, x in enumerate((920, 925.6, 931.2, 936.4))]
    [st(g, (922+i*6.4, 405, 926+i*6.4, 490), u, u+1.4) for i in range(3)]


# ---- C: het schip op de nok ----
def vaan(g):
    """De windwijzer: een schip van plaatkoper op een spil, met ijzeren bloemen op een gedraaide, geribde bol."""
    c = 259; S_ = STAAL; gedraaid(g, c, 0, [(0, 1163), (3, 1165), (2.6, 1168), (1.4, 1169.4), (5, 1170), (5, 1172), (1.6, 1173), (1.6, 1201), (3.2, 1201.6), (3.2, 1206), (1.6, 1206.6), (1.6, 1289), (5, 1290), (5, 1293), (1.8, 1295), (1.8, 1376)], mat=S_)
    romp_ = V_((222, 1234), (236, 1233.6), [(240, 1237), (242, 1245), (245, 1255), (250, 1261), (258, 1264)], [(270, 1263), (283, 1259), (293, 1250), (299, 1240)], (316, 1240), (316, 1246), [(312, 1247), (312, 1251)], (316, 1252), (316, 1276), [(309, 1275), (300, 1279), (280, 1286), (258, 1288)], [(240, 1287), (228, 1281), (224, 1271), (226, 1263), (231, 1258)], (228, 1256), (230, 1251), (226, 1247), (222, 1245), (225, 1241), (222, 1238)); st(g, romp_, -4, 4, KOPER); st(g, LineString([(228, 1272), (240, 1279), (258, 1281), (280, 1278), (300, 1270), (314, 1267)]).buffer(1), -4.8, 4.8, KOPER)
    st(g, V_((261, 1203.4), (278, 1199.4), [(288, 1204), (296, 1215), (299, 1230), (298, 1241)], [(292, 1251), (280, 1259), (262, 1263)], [(270, 1254), (272, 1243), (268, 1231), (261, 1224)]), -.7, .7, KOPER); st(g, V_((257, 1263), (246, 1255), (257, 1224), [(262, 1226), (268, 1233), (270.6, 1243), (268, 1254), (262, 1262)]), 2, 3.2, KOPER)
    for A, B in (((257, 1222), (242, 1245)), ((257, 1224), (246, 1256)), ((260, 1204), (278, 1199.4)), ((260, 1219), (278, 1199.4)), ((299, 1240), (308.6, 1220)), ((309.4, 1240), (309.4, 1216))): stok(g, (A[0], 0, A[1]), (B[0], 0, B[1]), 1, 1, S_)
    st(g, V_((309.4, 1219), (338, 1219), (327, 1224), (337, 1229.6), (309.4, 1229.6)), -.6, .6, KOPER); [stang_78(g, (x, -5.6, y), (x, 5.6, y), 2.4, S_, [(0, 1.2), (1, 2.4), (10.2, 2.4), (11.2, 1.2)]) for x, y in ((241, 1260), (246, 1265), (252, 1267.4), (265, 1268), (271, 1266.6), (279, 1265), (285, 1262))]
    def steel_(P, hoeken): Q = vloei(P, 4); x, y = P[-1]; wanden(g, c, 0, lambda h: (kromme_47(h, [(a, 0, e) for a, e in Q], 1, S_), gedraaid(h, x, 0, [(1, y-1), (3.6, y+1), (3.8, y+3.4), (2, y+5), (4.6, y+9), (3, y+9.4)], mat=S_)), hoeken)
    steel_([(1, 1384), (4, 1364), (11, 1350), (22, 1344.4), (33, 1345), (43, 1350), (49.6, 1359)], (0, 90, 180, 270)); steel_([(.6, 1378), (4, 1358), (10, 1347), (17, 1346), (23, 1352), (25, 1359)], (0, 60, 120, 180, 240, 300))
    blad = V_((1, 1368), [(6, 1352), (13, 1338), (22, 1324)], [(17, 1339), (9, 1354)], (3, 1370)); wanden(g, c, 0, lambda h: st(h, blad, -.5, .5, S_), (0, 45, 90, 135, 180, 225, 270, 315))
    gedraaid(g, c, 0, [(1.6, 1376), [(2, 1384), (4, 1391), (9.6, 1395)], (9.6, 1397), (3, 1398.6), ('t', 1399.6, 1408.6, 8.6), (6, 1409), (8, 1411), [(13, 1415), (23.6, 1417)], (23.6, 1420), [(14, 1422), (8, 1428), (6.4, 1435)], (8, 1437.6), (11, 1438.6), (11, 1444), (9, 1445.4)], mat=HOUT)
    gedraaid(g, c, 0, [[(9, 1445.4), (14, 1450), (21, 1460), (26, 1471), (27, 1481), (25, 1489), (18, 1496)], (12, 1497)], (16, .1), mat=HOUT); ei = lambda a, b: affinity.scale(Point(0, 1479).buffer(1, 6), a, b); wanden(g, c, 26.4, lambda h: (st(h, ei(3.6, 8), -4, .5), st(h, ei(2.4, 6.4), .4, 1.5)), [22.5*i for i in range(16)])
    gedraaid(g, c, 0, [(12.6, 1497), [(12.8, 1503), (16, 1511), (21, 1515)], (27, 1516), (27, 1523), (22, 1524), [(21, 1532), (23, 1540), (31, 1547)]], mat=HOUT)


def fig_c(g): vaan(g)


# ---- D: de wand op de vloer, doorgesneden ----
STIJL_D = [(907, 1345), [(911, 1350), (911, 1357), (908, 1364)], [(904, 1370), (903, 1380), (901.6, 1385)], (898, 1387), (898, 1396.6), (902, 1398.6), (903.6, 1404), (904, 1478), [(901, 1484), (898.6, 1489)], (900.6, 1492), (898, 1494), (898, 1507)]


def fig_d(g):
    st(g, V_((943, 1164), (930, 1165), (918, 1167), (913.4, 1166), (913.4, 1345), *STIJL_D, (922, 1507), (943, 1507)), -34, -13); st(g, (905, 1167, 912.6, 1340), -27, -21); [st(g, (904.6, 1174+16.4*i, 912.6, 1187+16.4*i), -30, -18) for i in range(10)]
    D = 34.; kops = lambda *P: zg(g, V_(*P), D); [st(g, (x, 1166, x+w, 1286), -13, z) for x, w, z in ((919, 3.4, -9), (923.4, 4, -6), (928, 3, -4), (931.6, 3, -2), (935.2, 3, -4), (939, 3.6, -7))]
    kops((920, 1305), (923, 1299), (928, 1298.6), (928, 1290), (931, 1286), (934, 1284), (934, 1289), (938, 1289), (938, 1284), (942.6, 1290), (942.6, 1318), (938, 1318), (938, 1322), (930, 1318), (928, 1311), (923, 1311))
    [st(g, (x, 1322, x+w, 1483), -13, z) for x, w, z in ((928, 2.4, -3), (930.8, 2.2, -5), (940.6, 2.6, -5), (943.6, 2.6, -3))]; [zg(g, v, D) for v in (box(933.4, 1323, 940, 1388), box(933.6, 1420, 940.2, 1482))]
    kops((933, 1386), (935, 1386), (935, 1390), (938, 1390), (938, 1386), (940.2, 1386), (940.2, 1420), (938, 1420), (938, 1416), (935, 1416), (935, 1420), (932, 1416), (928.4, 1410), (928.4, 1394)); kops((930, 1488), (933, 1484), (935, 1481), (935, 1485), (938, 1485), (938, 1481), (944, 1488), (947, 1498), (947, 1506.6), (930, 1506.6))
    zg(g, V_((868, 1507), (971, 1507), (969, 1512), (970, 1517.4), (871, 1517.4)), 50); zg(g, box(898.6, 1518, 923.6, 1554), 50, ring=(911, 1533)); st(g, V_((871, 1518), (898, 1518), (898, 1554), (870, 1554), (870, 1535), (873, 1528)), -34, -10); st(g, V_((924, 1518), (969, 1518), (970, 1525), (965, 1530), (969, 1538), (970.6, 1554), (924, 1554)), -34, -10); zg(g, (911, 1554.4, 1003, 1560), 50); st(g, (862, 1554.4, 910.6, 1560), -50, -6)


# ---- de toren ----
def wand(h, x0, x1):
    """Een zijde van de toren: drie rijen panelen met houten traliewerk onder een puntgevel van latten, en een dichte borstwering."""
    f = lambda x: 594+.59*abs(x); w = 44.6; knip = box(x0, 0, x1, 9e3)
    def z(v, a, e): [st(h, p, a, e) for p in delen(v.intersection(knip)) if p.area > .4]
    z(box(-3, 594, 3, 858), -5, 2.2); z(box(-w, 612, -34.6, 858), -4, .8); z(box(34.6, 612, w, 858), -4, .8); z(Polygon([(-w, f(w)-10.6), (0, f(0)-10.6), (w, f(w)-10.6), (w, f(w)), (0, f(0)), (-w, f(w))]), -3.6, 3)
    top = Polygon([(-w, 561), (w, 561), (w, f(w)-10), (0, f(0)-10), (-w, f(w)-10)]); [z(top.intersection(box(-w+5.575*i+.2, 0, -w+5.575*(i+1)-.2, 9e3)), -2.6, -.4) for i in range(16)]
    for s in (1, -1):
        for y0, y1, e in ((f(3), 664, f(34.6)), (680, 733.4, 680), (739.6, 790.6, 739.6)):
            p = Polygon([(s*3, y0), (s*34.6, e), (s*34.6, y1), (s*3, y1)]); q = p.buffer(-1.7, join_style=2); z(p.difference(q), -3, .2); a, b = q.bounds[1], q.bounds[3]; n = int((b-a)/5.3); vol = q.buffer(-.5, join_style=2)
            G = [o for o in (affinity.scale(Point(s*(7.6+5.6*i), b-(j+.5)*(b-a)/n).buffer(1, 2), 2.1, 1.9) for i in range(5) for j in range(n)) if vol.contains(o)]; z(q.difference(unary_union(G)), -2.2, -.8)
        [z(Polygon([(s*a, 801), (s*(a+5.8), 801), (s*(a+5.8), 850), (s*a, 850)]), -3, -.6-.5*(i % 2)) for i, a in enumerate([3.2+6.28*k for k in range(5)])]


REGEL = [(-5, 0), (1.6, 0), (2.8, 1.6), (2.8, 4), (1.2, 6), (1.2, 11), (2.8, 13), (2.8, 15.4), (1.6, 17), (-5, 17)]


def romp_toren(g, b):
    """De wanden met de hoekstijlen en de doorgaande regels."""
    vlakken(g, b, 108, 44.7, wand)
    for y, k in ((663.6, 1), (790.4, .62)): ring8(g, 108, [(o, y+a*k) for o, a in REGEL], b)
    ring8(g, 108, [(-4, 733), (1, 733), (1.8, 735), (1.8, 738), (1, 740), (-4, 740)], b); ring8(g, 108, [(-5, 849.6), (1, 849.6), (3, 852), (3, 858), (-5, 858)], b); ring8(g, 108, [(-7, 555.4), (3, 555.4), (3, 560), (1, 562), (-7, 562)], b)
    onder = [(122-((x-905)*.304), 858-(1507-y)*.304) for x, y in trek_(*STIJL_D)]; stijl = Polygon([(105, 556), (122, 556), (122, onder[0][1]), *onder, (105, 858)]).buffer(0)
    radiaal(g, hoekpunten(*b), lambda h: (st(h, stijl, -4.8, 4.8), [st(h, (121.6, y, 124, y+4), -2.4, 2.4) for y in [612+4.98*i for i in range(39)]]))


KOEPEL = [(38, 385), (50, 390), (62, 399), (71, 410), (78, 421), (84.6, 432), (90, 443), (94, 454), (96.6, 465), (97, 474), (96, 485), (93.6, 496), (89.6, 507), (84.6, 517)]
schuin_ = lambda R: 517+.3976*(R-88)                                            # de hoogte van het onderste dakvlak op afstand R


def koepel(g, b):
    """De bol: gebogen ribben, een beschot en schubben in twee kleuren, die in banden om de bol draaien."""
    a0, a1 = b; Q = vloei(KOEPEL, 3)[::-1]; S = [0.]; [S.append(S[-1]+math.dist(p, q)) for p, q in zip(Q, Q[1:])]; op = lambda s, i: float(np.interp(s, S, [q[i] for q in Q])); rijen = int(S[-1]/5.2)
    for j in range(rijen):
        s0, s1 = j*S[-1]/rijen, (j+1)*S[-1]/rijen; r0, y0, r1, y1 = op(s0, 0), op(s0, 1), op(s1, 0), op(s1, 1); l = math.hypot(r0-r1, y0-y1); ty, tz = (r0-r1)/l, (y0-y1)/l; n = 72 if r0 > 60 else 48; hoog = l*1.5
        vorm = [round(v, 2) for q in LEIVORM['schub'](2*max(r0, r1)*math.tan(math.pi/n), hoog, .12) for v in q]
        for i in range(n):
            a = (i+(.5 if j % 2 == 0 else 0))*360/n or 360.
            if not a0 < a <= a1: continue
            p, s = cos_(a), sin_(a); mat = GEEL if (a-.57*(y0-384)) % 30 < 13 else LEI
            g.b.d.append({'g': [[mat, 0, -1.5, .2, vorm, round(1.1/hoog, 4), 0, 1]], 'm': [round(v, 5) for v in (p, -s*tz, -s*ty, C+s*r0, s, p*tz, p*ty, -p*r0, 0, -ty, tz, g.H-y0)]})
    n = round((a1-a0)/7.5); V = [(C+97*sin_(a0+7.5*i), 97*cos_(a0+7.5*i)) for i in range(n+1)]; baan(g, V, [*[(r-97.4, y) for r, y in KOEPEL], *[(r-100, y+(.9 if y < 460 else 0)) for r, y in KOEPEL[::-1]]], HOUT)
    rib = Polygon([*[(r-3.4, y+1.4) for r, y in KOEPEL], *[(r-11, y+5) for r, y in KOEPEL[::-1]]]).buffer(0); radiaal(g, [a for a in [22.5*i for i in range(1, 17)] if a0 < a <= a1], lambda h: st(h, rib, -2, 2))


def dakvlak8(g, b, R0, R1, bb, hh, mat):
    """Ruitvormige leien op de zijden van het onderste dak, op een beschot."""
    y0, y1 = schuin_(R0), schuin_(R1); l = math.hypot(R1-R0, y1-y0); ty, tz = (R1-R0)/l, (y1-y0)/l
    for hoeken, p, q in zijden(*b):
        vak = Polygon([(-R1*T8_, 0), (R1*T8_, 0), (R0*T8_, l), (-R0*T8_, l)]).intersection(box(p*99, -9, q*99, 999)); L = [[HOUT, 0, 0, 1.6, [round(v, 2) for e in list(vak.exterior.coords)[:-1] for v in e]]]; m = int(R1*T8_/bb)+2; k = .7/(2*hh)
        for j in range(int(l/hh)+2):
            for x in range(-m, m+1):
                for d in delen(Polygon([((x+(.5 if j % 2 else 0))*bb+a, j*hh+e) for a, e in LEIVORM['ruit'](bb, hh, .2)]).intersection(vak).buffer(0)):
                    if d.area > .3: L.append([mat, 0, round(-.9-k*j*hh, 3), .2, [round(v, 2) for e in list(d.exterior.coords)[:-1] for v in e], round(k, 5), 0, 1])
        for a in hoeken: c, s = cos_(a), sin_(a); g.b.d.append({'g': los_kopie(L), 'm': [round(v, 5) for v in (c, -s*tz, -s*ty, C+s*R1, s, c*tz, c*ty, -c*R1, 0, -ty, tz, g.H-y1)]})


def dak_toren(g, b, midden):
    """Het onderste dak met zijn overstek, de geschulpte strook, de pinakels en consoles op de hoeken en de kepers naar de koningsstijl."""
    dakvlak8(g, b, 80, 173, 8.8, 5.6, LEI); hoeken = hoekpunten(*b)
    f = lambda k: Polygon([(3, schuin_(3*k)+2), (168/k, schuin_(168)+2), (168/k, 552), (140/k, 552), (3, schuin_(3*k)+12)]).buffer(0); radiaal(g, hoeken, lambda h: (st(h, f(C8_), -3, 3), st(h, (4, 552.4, 180, 556), -3, 3), stok(h, (80/C8_, 0, schuin_(80)-1.6), (174/C8_, 0, schuin_(174)-1.6), 1.7, 1.7, LOOD))); radiaal(g, midden, lambda h: st(h, f(1), -2.4, 2.4))
    ring8(g, 171, [(-4, 550), (2.4, 550), (2.4, 552.4), (.6, 554), (.6, 558.6), (-4, 558.6)], b)
    def strook(h, x0, x1): v = unary_union([box(-71, 557, 71, 562), Polygon([(-6, 560), (6, 560), (2.4, 566), (0, 571), (-2.4, 566)])]+[Point(x, 561.6).buffer(2.7, 5) for x in [6*i for i in range(-11, 12)]]); [st(h, p, -2, -.8) for p in delen(v.intersection(box(x0, 0, x1, 999)))]
    vlakken(g, b, 171, 70.4, strook); vlakken(g, b, 0, 1, lambda h, p, q: [kern_(h, [(p*k*T8_, k), (q*k*T8_, k), (q*e*T8_, e), (p*e*T8_, e)], 556.4, 558, HOUT) for k, e in ((104, 125.7), (126, 147.7), (148, 168))])
    detail(g, hoeken, .315, 906, 122, 333, 549.5, hoek_b)


def plafond(g, cx, cy, masker=None, u=0.):
    """De achtkante zoldering in vakken, van onderen gezien, met een roos in het midden."""
    punt = lambda r, a: (cx+r*sin_(a), cy-r*cos_(a)); acht = lambda R: Polygon([punt(R/C8_, 45*i+22.5) for i in range(8)]); ringen = lambda a, e: acht(a).difference(acht(e)); krimp = lambda v, d: v.buffer(d, join_style=2)
    def z(v, h, voet=-.2): v = v if masker is None else v.intersection(masker); [st(g, p, u+voet, u+h) for p in delen(v) if p.area > .3]
    z(acht(82), 0, -1.4)
    for a, e, h in ((82, 78, 10), (78, 75, 8.4), (75, 71, 6), (71, 67.4, 7.4), (67.4, 64.6, 4.4), (64.6, 62, 5.4), (22, 19.6, 4)): z(ringen(a, e), h)
    for i in range(8):
        a = 45*i; draai_ = lambda v: affinity.rotate(affinity.translate(v, cx, cy), a, origin=(cx, cy)); r = LineString([punt(21, a+22.5), punt(67, a+22.5)]); z(r.buffer(3.6, cap_style=2), 2.8); z(r.buffer(1.8, cap_style=2), 4.2)
        t = Polygon([(-18, -57.6), (18, -57.6), (6.4, -28), (-6.4, -28)]); z(draai_(krimp(t, 1.6).difference(krimp(t, -.8))), 3); z(draai_(krimp(t, -.8).difference(krimp(t, -2.4))), 1.6)
        ster = Polygon([(0, -51), (5.4, -45), (5.6, -38), (3, -31.4), (-3, -31.4), (-5.6, -38), (-5.4, -45)]); z(draai_(ster), 2); z(draai_(krimp(ster, -1.5)), 3.2); z(draai_(krimp(ster, -3)), 4.4)
        for s in (1, -1): d = Polygon([(s*2.4, -54.6), (s*14, -54.6), (s*8.4, -45)]); z(draai_(d), 1.6); z(draai_(krimp(d, -1.5)), 2.8)
    for i in range(24): a = 15*i; z(Polygon([punt(12, a-6), punt(16, a-5), punt(19.4, a), punt(16, a+5), punt(12, a+6)]), 1.6+.8*(i % 2))
    rond = lambda r: Point(cx, cy).buffer(r, 12); z(rond(12).difference(rond(8.6)), 5); z(rond(8.6), 1.6); z(rond(4.4), 3); z(rond(2.4), 4.4)


def leuning(h, x0, x1, n):
    """Een vak leuning: handregel, n losse planken met om en om grote en kleine openingen, en een onderregel."""
    p = [(792.6, 3.4), (794, 4), (796, 2.8), (798, 2.8), (799.4, 1.7)]; q = [(852, 2), (853.6, 3.4), (858, 3.4)]; [dwars_78(h, x0, x1, [*r, *[(y, -u) for y, u in r[::-1]]]) for r in (p, q)]; b = (x1-x0)/n
    for i in range(n): st(h, box(x0+i*b+.12, 799, x0+(i+1)*b-.12, 852.4).difference(unary_union([pas4(x0+(i+.5)*b, 806.6+13*j, 5.7 if (i+j) % 2 else 3.5, (i+j) % 2) for j in range(4)])), -.9, .9)


def omgang(g, b, balken=1):
    """De omgang: vloerdelen, randbalk, leuningen, hoekstijlen met hun balkkoppen en de consoles eronder. Rechts is de leuning open voor de trap."""
    hoeken = hoekpunten(*b); half = b == (90, 180)
    def vloer(h, x0, x1): vak = Polygon([(-138*T8_, 138), (138*T8_, 138), (209*T8_, 209), (-209*T8_, 209)]).intersection(box(x0, 0, x1, 999)); [kern_(h, d, 858, 861.4, HOUT) for i in range(-7, 7) for d in delen(vak.intersection(box(14.4*i+.2, 0, 14.4*(i+1)-.2, 999)))]
    vlakken(g, b, 0, 90, vloer); vlakken(g, b, 0, 1, lambda h, p, q: [kern_(h, [(p*k*T8_, k), (q*k*T8_, k), (q*e*T8_, e), (p*e*T8_, e)], 858, 861.4, HOUT) for k, e in ((100, 118.7), (119, 137.6))])
    if half: wanden(g, C, 0, lambda h: ([kern_(h, box(-14.4*(i+1)+.2 if i < 3 else -49, 104, -14.4*i-.2, 209), 858, 861.4, HOUT) for i in range(4)], [kern_(h, box(x-3, 104, x+3, 207), 861.8, 870, HOUT) for x in (-45, -23)]), [90])
    ring8(g, 208, [(-8, 861.6), (4, 861.6), (6, 863), (6, 864.6), (3, 866), (3, 870.6), (-8, 870.6)], b, begin=(C+208, 49) if half else None)
    for f, p, q in zijden(*b):
        dicht_ = [a for a in f if a != 90]
        if dicht_: wanden(g, C, 208, lambda h: leuning(h, 81.4*p, 81.4*q, 6*(q-p)), dicht_)
        if 90 in f: wanden(g, C, 208, lambda h: [leuning(h, *sorted((s*50, s*81.4)), 2) for s in (1, -1) if s in (p, q)], [90])
    detail(g, hoeken, .304, 270, 225, 455, 858, hoek_a)
    if balken:
        wig(g, b, 99.6, 858, 861.4, HOUT); wig(g, b, 90, 871, 873, HOUT); half and radiaal(g, [90], lambda h: st(h, (4, 861.8, 119, 870.6), 0, 5))
        console = V_((112, 871), (214, 871), (214, 873), (209, 875), (204, 873), (174, 873), (172, 878), [(168, 880), (165, 884)], (160, 886), [(157, 892), (150, 894)], (147, 899), [(142, 901), (139, 906)], (130, 908), (126, 912), (112, 912)); radiaal(g, hoeken, lambda h: (st(h, (20, 861.8, 216, 870.6), -4, 4), st(h, console, -3.4, 3.4)))


def trap(g):
    """De trap: zeven treden tussen twee uitgezaagde bomen, met leuningen langs beide kanten."""
    n, b, r = 7, 19.2, 10.9; X, Y = 782., 859.; k = r/b
    for i in range(n): x, y = X+b*i, Y+r*(i+1); st(g, (x, y, x+b+2, y+2.6), -44.6, 44.6)
    lijn = lambda d: [(X-4, Y+1.6+d-4*k), (X+b*n+2, Y+1.6+d+(b*n+2)*k)]; a, e = lijn(0), lijn(15); boom = Polygon([*a, *e[::-1]]).difference(unary_union([Point(X+4+b*(i+.5)*.5, Y+16.8+(4+b*(i+.5)*.5)*k).buffer(2.7, 6) for i in range(14)]))
    for s in (1, -1):
        st(g, boom, s*47-2.4, s*47+2.4); draai_78(g, [1, 0, 0, 0, 0, 1, 0, -s*47, -k, 0, 1, k*(X-1)], lambda: leuning(g, X, X+b*n-1, 10))
        for x, y0, y1 in ((X-3, 777, 872), (X+b*n+1.6, 851, 950)): kap4(g, x, s*47, [(0, y0), (4, y0+5), (4, y0+6.6), (1.8, y0+7.4), (2.8, y0+10.6), (3.8, y0+11.4)]); stijl4(g, x, s*47, 7.6, y0+11.4, y1, .8)
        kap4(g, X-3, s*47, [(3.8, 872), (2, 874), (3.2, 876), (0, 879)])


def onderbouw(g, b):
    """De stenen onderbouw: een muur met banden van lichte steen in de baksteen, een plint en een vloer."""
    w = 122*T8_; hh = 73/17
    def steen(h, x0, x1):
        for j in range(17):
            for i in range(-7, 8):
                x = (i+(.5 if j % 2 else 0))*w/6; p = box(x+.25, 905.4+hh*j, x+w/6-.25, 905.4+hh*(j+1)-.5).intersection(box(x0, 0, x1, 9e3))
                if p.area > .6: st(h, p, -6, 0, GEEL if (x+w/12-3.4*j) % (2*w/3) < 13 else BAK)
    vlakken(g, b, 122, w, steen); ring8(g, 122, [(-7.4, 905), (-.6, 905), (-.6, 978), (-7.4, 978)], b, MORTEL); ring8(g, 122, [(-32, 893.4), (4, 893.4), (4, 897), (1.4, 900), (1.4, 905), (-32, 905)], b, N); ring8(g, 122, [(-32, 885), (3, 885), (3, 893), (-32, 893)], b); ring8(g, 122, [(-32, 871), (-1, 871), (-1, 884.7), (-32, 884.7)], b); ring8(g, 122, [(-4, 861.7), (-1, 861.7), (-1, 870.8), (-4, 870.8)], b)
    [ring8(g, 122, [(-32, y0+.3), (-8, y0+.3), (-8, y1-.3), (-32, y1-.3)], b, N) for y0, y1 in ((905, 912), (912, 927), (927, 942), (942, 958), (958, 973), (973, 990), (990, 1006), (1006, 1022))]; ring8(g, 90, [(-6, 885), (0, 885), (0, 904), (-1.6, 904), (-1.6, 899), (-3, 897), (-3, 892), (-6, 890)], b)
    ring8(g, 122, [(-7.6, 978.4), *trek_((0, 978.4), [(2.6, 984), (7, 989), (13, 992)], (39, 992), (40.6, 998), (33, 999.6), [(31.6, 1003), (32, 1009), (36, 1015)], (41, 1018), (41, 1038)), (-7.6, 1038)], b, N); wig(g, b, 114, 1022, 1028, N)


def zolder(g, masker): k = 1.32; draai_78(g, [k, 0, 0, C-577*k, 0, 0, -k, k*(g.H-1320), 0, k, 0, g.H-564], lambda: plafond(g, 577, 1320, masker))


def fig_1a(g):
    b = (180, 360); romp_toren(g, b); koepel(g, b); dak_toren(g, b, [225, 270, 315]); omgang(g, b); onderbouw(g, b); zolder(g, box(300, 0, 577, 1629))
    k = .3385; draai_78(g, [k, 0, 0, C-259*k, 0, k, 0, 0, 0, 0, k, g.H-230-k*(g.H-1163)], lambda: vaan(g)); gedraaid(g, C, 0, [(5, 359), (9, 364), (17, 370), (19.6, 373), (19.6, 376), (16, 378), (17, 380), (26, 382), (39, 386)], mat=LOOD)


def fig_1b(g):
    b = (90, 180); romp_toren(g, b); koepel(g, b); dak_toren(g, b, [90, 135]); omgang(g, b); onderbouw(g, b); zolder(g, box(577, 1320, 900, 1500)); trap(g); stijl4(g, C, -4, 8, 386, 562); wig(g, b, 176, 1028.4, 1089, BETON)
    st(g, V_((752.6, 1028), (780, 1024), (880, 1022), (893, 992), (914, 960), (926, 948), (944, 945), (960, 950), (960, 1112), (C, 1112), (C, 1089.6), (752.6, 1089.6)), -176, 0, GROND); st(g, V_((868, 1022), (893, 992), (910, 958), (926, 950), (944, 948), (956, 954), (956, 1022)), 0, 62, GROND)
    for v, a, e in (([(783, 1022), (786, 1012), (801, 1003), (822, 992), (830, 1001), (839, 1010), (832, 1022)], -40, 30), ([(826, 996), (836, 984), (852, 982), (866, 988), (880, 986), (884, 1002), (868, 1012), (846, 1012), (834, 1006)], -52, 46), ([(836, 1022), (846, 1011), (872, 1010), (888, 1002), (896, 1022)], -30, 54), ([(842, 980), (846, 966), (858, 960), (872, 963), (888, 962), (894, 972), (884, 984), (862, 984)], -56, 40), ([(868, 962), (872, 950), (884, 941), (897, 940), (899, 958), (890, 966)], -60, 54), ([(890, 964), (902, 951), (922, 950), (926, 964), (906, 980), (892, 980)], -58, 64)):
        p = Polygon(v); st(g, p, a+5, e-5, N); st(g, p.buffer(-2.6, join_style=2), a, e, N)


def fig_2(g):
    k, h = .758, 861.4
    def doe():
        b = (0, 360); omgang(g, b, 0); trap(g); ring8(g, 108, [(-4, 812), (0, 812), (0, 858), (-4, 858)], b); ring8(g, 108, [(-3, 808), (-1, 808), (-1, 812), (-3, 812)], b); radiaal(g, hoekpunten(*b), lambda q: (st(q, (105, 811, 124, 858), -4.8, 4.8), st(q, (105, 809.4, 124, 811), -4.8, 4.8, KOPS)))
        vlakken(g, b, 108, 44.7, lambda q, x0, x1: st(q, (-4, 806, 4, 858), -5, 1.6))
    draai_78(g, [k, 0, 0, 577-C*k, 0, 0, -k, -k*(h-g.H), 0, k, 0, g.H-1320], doe); plafond(g, 577, 1320, u=20)


@blad(B_206, 'Kiosk', (-26, 12), 1629)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_a, fig_b, fig_c, fig_d, fig_1a, fig_1b, fig_2): f(g)
