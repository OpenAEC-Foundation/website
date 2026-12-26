"""Gugel, plaat IV.64: oud-Duitse vakwerkbouw. Een rijk gesneden gevel met een krullende top en zijn details, en een vakwerkhuis met een klokvormig dak."""
from i_188_overstekken import snij, zij_, vakwand, karbeel, dwarsklos, ligt_, lat, ell, boogband
from i_187_vakwerkhuis import *
from i_161_tuinhuis import dakschild
from shapely.affinity import scale as schaal_

B_202 = '236L'
relief = lambda g, vak, u, h=1.6, **k: snij(g, vak, u, h, B_202, **k)


def lagen_(g, x0, x1, u, d, L, links=1, rechts=1, mat=HOUT):
    """Een lijst van rechte lagen om een blok: L = [(y boven, y onder, uitsprong), ...]."""
    for y0, y1, e in L: g.vlak((x0-e*links, y0, x1+e*rechts, y1), u+e, d, mat)


def ruitjes(g, v, u, nx, ny, rand=1.6, dik=.7):
    """Een venster met een houten lijst en recht glas in lood."""
    x0, y0, x1, y1 = v; q = box(x0+rand, y0+rand, x1-rand, y1-rand); g.vlak(box(*v).difference(q), u, 4-u, HOUT); g.vlak(q.buffer(.3), u-2, 5-u, GLAS)
    for i in range(1, nx): x = x0+rand+(x1-x0-2*rand)*i/nx; g.vlak((x-dik/2, y0+rand, x+dik/2, y1-rand), u-1.2, 3-u, STAAL)
    for j in range(1, ny): y = y0+rand+(y1-y0-2*rand)*j/ny; g.vlak((x0+rand, y-dik/2, x1-rand, y+dik/2), u-1.3, 3-u, STAAL)


def rijvensters(g, u, y0, y1, V, S, nx=4, ny=7, h=1.4):
    """Een rij vensters V met daartussen gesneden stijlen S; alles is (van x, tot x)."""
    for a, e in S: g.vlak((a, y0, e, y1), u, 8-u, HOUT); relief(g, (a, y0, e, y1), u, h, marge=.6, trap=0)
    for a, e in V: ruitjes(g, (a, y0, e, y1), u-6, nx, ny)


def vleugel(g, c, s, u, xi, P, vol, k=1., krullen=(), hogels=1, d=8., beeld=None, bron=-1, trap=0):
    """De krullende zijkant van een topgevel: P = [(afstand tot de as, y), ...] is de buitenrand van boven naar beneden, xi de binnenkant en `vol` = (x, y, straal) de grote krul aan de voet."""
    X = lambda x: c+s*x; L = vloei_(P, 8); y0, y1 = L[0][1], L[-1][1]; v = Polygon([(X(xi), y0), *[(X(x), y) for x, y in L], (X(xi), y1)]).buffer(0); lijn = LineString([(X(x), y) for x, y in L]); g.vlak(v, u-3, d-u+3, HOUT)
    band = lambda a, b: [p for p in delen(lijn.buffer(b, cap_style=2).difference(lijn.buffer(a, cap_style=2) if a else Polygon()).intersection(v)) if p.area > 1]; [g.vlak(p, u+z, 3-u, HOUT) for a, b, z in ((0, 2.2*k, .6), (2.2*k, 7*k, -1.6), (7*k, 9*k, .4), (12*k, 13.4*k, -.6)) for p in band(a, b)]
    kant = 1 if v.buffer(1).contains(Point(lijn.parallel_offset(4.6*k, 'right').interpolate(.5, normalized=True))) else -1; m = lijn.parallel_offset(4.6*k, 'right' if kant > 0 else 'left'); n = int(m.length/(3.9*k)); [bol(g, *m.interpolate((i+.5)/n, normalized=True).coords[0], 1.5*k, 1.5*k, hoog=1.8*k, uit=u-1.6, mat=HOUT) for i in range(n)]
    # de krul aan de voet, die uit de rand voortkomt
    x, y, r = vol; g.vlak(Point(X(x), y).buffer(r+1.2*k, quad_segs=10).intersection(v.buffer(2*k)), u-1.6, 0-u+4, HOUT); steel(g, voluut(X(x), y, r, s, 0 if s > 0 else 180, 1.8, 40, .2), 1.5*k, 1.*k, u-1.6, 1.5, HOUT); bol(g, X(x), y, r*.2, r*.2, hoog=2*k, uit=u-1.6, mat=HOUT)
    if beeld:                                                          # het snijwerk ernaast volgt de plaat; de andere kant is het spiegelbeeld
        R = v.difference(lijn.buffer(13.8*k, cap_style=2)).difference(Point(X(x), y).buffer(r+1.6*k)); snij(g, beeld, u-3, 2.4*max(k, .9), B_202, binnen=R if s == bron else schaal_(R, -1, 1, origin=(c, 0)), om=None if s == bron else lambda q: (2*c-q[0], q[1]), marge=.4, klein=2, trap=trap)
    for x, y, r, w, b, t in krullen:                                   # losse krullen met een blad: midden, straal, draairichting, begin en slagen
        steel(g, voluut(X(x), y, r, w*s, b if s > 0 else 180-b, t, 30, .24), r*.17, r*.11, u-3, 1.5, HOUT); bol(g, X(x), y, r*.24, r*.24, hoog=r*.3, uit=u-3, mat=HOUT); a = math.radians(b); p, q = X(x+r*math.cos(a)), y-r*math.sin(a); t_ = 90-b-w*90
        for dr, l in ((180, 1.1), (142, .8), (218, .8)): bloemblad(g, p, q, r*l, r*.42, s*(t_+dr), r*.26, u-3, .7, HOUT)
    if hogels:
        n = max(3, int(lijn.length/(8.4*k)))
        for i in range(n):
            (px, py), (qx, qy) = (lijn.interpolate((i+.3+q*.02)/n, normalized=True).coords[0] for q in (0, 1)); l = math.hypot(qx-px, qy-py); nx, ny = (qy-py)/l, -(qx-px)/l; nx, ny = (nx, ny) if nx*s > 0 else (-nx, -ny); a = math.degrees(math.atan2(nx, -ny)); bloemblad(g, px-nx*k, py-ny*k, 6.4*k, 3.6*k, a, 1.7*k, u-2.4, .3, HOUT); bol(g, px+nx*4.8*k-ny*s*.9*k, py+ny*4.8*k+nx*s*.9*k, 1.4*k, 1.2*k, hoog=1.8*k, uit=u-1.6, mat=HOUT)


# --- Fig. 1: het rijk gesneden huis --------------------------------------------------------------
AS, DIEP, UG, U2, U1 = 342, 280, 38, 28, 15
TIER_1 = [(158, 753), (161, 772), (170, 790), (184, 804), (198, 819), (207, 836), (209, 857)]
TIER_2 = [(102, 620), (103, 638), (110, 656), (125, 673), (141, 692), (149, 712), (153, 728), (166, 738)]
TIER_3 = [(58, 511), (60, 530), (67, 548), (82, 564), (93, 581), (97, 596), (106, 608)]
TIER_4 = [(43, 461), (50, 472), (53, 484), (56, 492), (66, 499)]


def top_1(g):
    """De topgevel: vier lagen vensters en panelen tussen krullende vleugels, elk op een lijst, met een bol dakje en een naald."""
    c, u = AS, UG
    # onderste laag
    g.vlak((183, 752, 501, 857), u-9, 10-u+2, HOUT); V = [(217, 249), (260, 290), (302, 331), (344, 376), (387, 418), (428, 461)]; S = [(209, 217), (249, 260), (290, 302), (331, 344), (376, 387), (418, 428), (461, 471)]
    rijvensters(g, u, 756, 813, V, S, 4, 6); g.vlak((209, 752, 471, 756), u, 0, HOUT); lagen_(g, 211, 469, u, 0, [(813, 815.4, 3), (815.4, 817.6, 2), (820.6, 823, 1.4)]); tandrij(g, [213+i*4.03 for i in range(64)], 2.2, 817.6, 820.6, u, 1.8, HOUT, 0); g.vlak((209, 823, 471, 857), u-1.6, 0, HOUT); [relief(g, (a, 823, e, 857), u-1.6, 1.8, marge=.4, trap=0) for a, e in ((209, 254), (254, 298), (298, 341), (341, 384), (384, 424), (424, 471))]
    for s in (1, -1): vleugel(g, c, s, u, 129, TIER_1, (180, 845, 12), .8, beeld=(130, 752, 214, 858))
    # middelste laag
    lagen_(g, 182, 502, u, 0, [(737, 739.6, 12), (739.6, 743.4, 9), (743.4, 746, 6), (749.4, 752, 2)]); g.vlak((182, 746, 502, 749.4), u, 0, HOUT); tandrij(g, [184+i*4.2 for i in range(76)], 2.4, 746, 749.4, u, 2.4, HOUT, 0); [bol(g, 176+i*4.6, 742, 1.7, 1.5, hoog=1.8, uit=u+8.6, mat=HOUT) for i in range(73)]
    g.vlak((240, 620, 444, 737), u-9, 12-u, HOUT); V = [(281, 313), (324, 355), (367, 398)]; S = [(270, 281), (313, 324), (355, 367), (398, 410)]; rijvensters(g, u, 630, 682, V, S, 4, 6); g.vlak((270, 620, 410, 630), u, 0, HOUT); lagen_(g, 272, 408, u, 0, [(620, 623, 3), (623, 625.4, 2), (682, 684.6, 3), (684.6, 687, 1.6)]); tandrij(g, [274+i*4.1 for i in range(33)], 2.2, 625.4, 628.6, u, 1.8, HOUT, 0); tandrij(g, [274+i*4.1 for i in range(33)], 2.2, 687, 690, u, 1.6, HOUT, 0)
    g.vlak((270, 690, 410, 737), u-1.6, 0, HOUT); [relief(g, v, u-1.6, 2, marge=.4, trap=0) for v in ((270, 690, 341, 737), (341, 690, 410, 737))]
    for s in (1, -1): vleugel(g, c, s, u, 68, TIER_2, (131, 723, 11), .8, beeld=(190, 620, 275, 738))
    # bovenste vensters
    lagen_(g, 242, 442, u, 0, [(608, 610.6, 11), (610.6, 614, 8), (614, 616.6, 5), (616.6, 620, 2)]); [bol(g, 238+i*4.5, 612.4, 1.6, 1.4, hoog=1.7, uit=u+7.6, mat=HOUT) for i in range(47)]
    g.vlak((284, 511, 400, 608), u-9, 14-u, HOUT); rijvensters(g, u, 519, 567, [(310, 338), (346, 372)], [(302, 310), (338, 346), (372, 380)], 4, 6); g.vlak((302, 511, 380, 519), u, 0, HOUT); lagen_(g, 303, 379, u, 0, [(511, 514, 3), (514, 516, 1.6), (567, 569.6, 2.6), (569.6, 572, 1.4)]); tandrij(g, [305+i*3.8 for i in range(20)], 2.2, 572, 575, u, 1.6, HOUT, 0); g.vlak((302, 572, 380, 608), u-1.6, 0, HOUT); [relief(g, v, u-1.6, 2, marge=.4, trap=0) for v in ((302, 575, 341, 608), (341, 575, 380, 608))]
    for s in (1, -1): vleugel(g, c, s, u, 38, TIER_3, (80, 597, 9), .74, beeld=(236, 511, 305, 608))
    # het ronde venster en het bolle dakje met de naald
    lagen_(g, 280, 404, u, 0, [(499, 501.6, 7), (501.6, 505, 5), (505, 508, 3), (508, 511, 1)]); [bol(g, 279+i*4.4, 503.2, 1.5, 1.3, hoog=1.6, uit=u+4.6, mat=HOUT) for i in range(29)]; g.vlak((299, 460, 385, 499), u-3, 15-u, HOUT, [Point(c, 483.6).buffer(10.4)]); g.vlak(Point(c, 483.6).buffer(14.4).difference(Point(c, 483.6).buffer(10.4)), u+.4, 0, HOUT); g.vlak(Point(c, 483.6).buffer(10.6), u-9, 14-u, GLAS); [g.vlak(v, u-8, 12-u, STAAL) for v in ((c-.5, 473, c+.5, 494), (c-10.4, 483, c+10.4, 484))]
    for s in (1, -1): vleugel(g, c, s, u, 16, TIER_4, (37, 488, 8.6), .7, ((24, 470, 4.4, -1, 0, 1.2),))
    lagen_(g, 302, 382, u, 0, [(451, 453.6, 7), (453.6, 457, 5), (457, 460, 2.4)]); [bol(g, 299+i*4.4, 455.2, 1.4, 1.2, hoog=1.5, uit=u+4.6, mat=HOUT) for i in range(20)]
    for s in (1, -1): vleugel(g, c, s, u, 0, [(5, 405), (15, 411), (26, 422), (32, 434), (34, 451)], (17, 442, 6), .7, ((8, 428, 5, -1, 60, 1.3),))
    palmet_(g, c, 449, 15, u-3); hals(g, c, u-6, [(5, 408), (4.6, 400), (3, 386), (2.4, 374), (4.6, 369), (6.4, 363), (5.6, 357), (3, 353.4), (1.8, 349), (.9, 330), (.8, 320), (1.8, 317.6), (.5, 314)], STAAL)


def palmet_(g, x, y, h, u): [bloemblad(g, x, y, h*(1-abs(i)*.12), h*.28, i*26, h*.16, u, .7, HOUT) for i in range(-3, 4)]


def pijler(g, x0, x1, u, d, kol=2, y0=1351, y1=1466):
    """Een vierkante stijl op een stenen voet, met verhoogde vlakken in rijen boven elkaar."""
    g.vlak((x0, y0, x1, y1), u, d, HOUT); b = (x1-x0-2)/kol
    for i in range(kol):
        for a, e in ((1356, 1367), (1371, 1397), (1400, 1410), (1413, 1440), (1444, 1455)): v = (x0+1+b*i+1.4, a, x0+1+b*(i+1)-1.4, e); g.vlak(v, u+1.4, -u, HOUT); g.vlak((v[0]+2.4, a+2.4, v[2]-2.4, e-2.4), u+3, -u, HOUT)
    lagen_(g, x0, x1, u, d, [(1458, 1461, 2), (1461, 1466, 4)])


def fig_1(g):
    D = DIEP
    # onderpui: twee bogen op stijlen, met een gang erachter
    P = ((124, 143, 1), (268, 310, 2), (432, 475, 2)); B = ((207, 62, 52), (371, 61, 52))
    for x0, x1, k in P: pijler(g, x0, x1, 4, 30, k); lagen_(g, x0, x1, 4, 30, [(1330, 1340, 1), (1340, 1343, 5), (1343, 1348, 3), (1348, 1351, 1)]); g.vlak((x0+3, 1332, x1-3, 1338), 6, -4, HOUT) if k == 1 else [g.vlak((x0+3+i*21, 1332, x0+18+i*21, 1338), 6.4, -4, HOUT) for i in (0, 1)]
    W = box(124, 1258, 480, 1330).difference(unary_union([Polygon([(c-a, 1331), *ell(c, 1330, a, b, 180, 0, 30), (c+a, 1331)]) for c, a, b in B])); g.vlak(W, 1, 26, HOUT); g.vlak((475, 1330, 480, 1466), 1, 26, HOUT)
    for c, a, b in B:
        for a0, t, z in ((a, 2.4, 4), (a+8, 2, 4), (a+16, 2.4, 4.6)): g.vlak(boogband(c, 1330, a0+t, b+a0+t-a, t, 0, 40).intersection(box(124, 0, 480, 1330)), z, 0, HOUT, klein=1)
        g.vlak(boogband(c, 1330, a+16, b+16, 14, 0, 40).intersection(box(124, 0, 480, 1330)), 2.2, 0, HOUT, klein=1)
        for i in range(27):
            t = math.radians(4+172*i/26); X, Y = c+(a+5.2)*math.cos(t), 1330-(b+5.2)*math.sin(t); 126 < X < 478 and bol(g, X, Y, 2.2, 2.2, hoog=2, uit=2.2, mat=HOUT)
            t = math.radians(4+172*i/26); X, Y = c+(a+13)*math.cos(t), 1330-(b+13)*math.sin(t); 127 < X < 477 and g.vlak(lat((X-3*math.cos(t), Y+3*math.sin(t)), (X+2.6*math.cos(t), Y-2.6*math.sin(t)), 4), 4.4, 0, HOUT, klein=.4)
    for x0, x1, y1 in ((125, 138, 1312), (283, 296, 1306), (450, 470, 1318)): g.vlak((x0, 1257, x1, y1), 6, 0, HOUT); lagen_(g, x0, x1, 6, 0, [(1252, 1257, 2.4), (1278, 1281, 2), (1284, 1286, 1.4)]); relief(g, (x0, 1258, x1, 1277), 6, 1.4, marge=.4, trap=0); g.vlak([(x0, y1), (x1, y1), ((x0+x1)/2+1.4, y1+12), ((x0+x1)/2-1.4, y1+12)], 5, 0, HOUT); g.vlak((x0+3, 1289, x1-3, y1-4), 7.4, 0, HOUT)
    g.vlak((122, 1341, 480, 1350), -2, 14, HOUT); g.vlak((124, 1250, 480, 1258), 3, 30, HOUT); tandrij(g, [127+i*5.9 for i in range(60)], 3.6, 1252, 1257.6, 3, 7, HOUT)
    for x0, x1, y, u in ((118, 144, 1466, 9), (264, 311, 1466, 9), (428, 476, 1466, 9)): g.blokken((x0, y, x1, 1512), 2, 26, (), u, 1, N, 30+u)
    g.blokken((144, 1470, 264, 1512), 3, 40, (), 5, 1, N, 30); g.vlak((142, 1468.6, 266, 1472), 7, 28, N)
    for y0, y1, u in ((1470, 1479, -4), (1479, 1488.6, 6), (1488.6, 1498, 16), (1498, 1512, 26)): g.vlak((311 if u < 10 else 298 if u < 20 else 286, y0, 428 if u < 10 else 440, y1), u, 30, N)
    g.vlak((112, 1512, 548, 1518), 60, D, N)
    g.vlak((124, 1466, 480, 1470), -25, D-1, N); g.vlak((134, 1258, 479, 1466), -96, 104, WIT); [g.vlak((a, 1300, a+46, 1466), -94.6, 100, HOUT) for a in (184, 348)]
    for i in range(0, 9, 2): ligt_(g, 126, 478, -34-i*7, -30-i*7, 1259, 1266)
    for a in (184, 348):
        for i in range(2): [g.vlak((a+4+i*20.4, y0, a+21.6+i*20.4, y1), -93, 95, HOUT) for y0, y1 in ((1306, 1350), (1356, 1400), (1406, 1460))]
    # eerste verdieping
    u = U1; g.vlak((137, 1064, 518, 1245), u-9, 12-u, HOUT); lagen_(g, 139, 516, u, 0, [(1228, 1231, 3), (1231, 1234.6, 1.4), (1234.6, 1243, .4), (1243, 1246, 2), (1246, 1250, 4)], 0); g.vlak((137, 1250, 516, 1258), u-6, 6, HOUT)
    V = [(190, 244), (268, 306), (315, 352), (371, 428), (452, 477)]; S = [(138, 190), (244, 268), (306, 315), (352, 371), (428, 452), (477, 516)]; rijvensters(g, u, 1064, 1162, V, S, 5, 9)
    lagen_(g, 139, 516, u, 0, [(1162, 1165, 3.4), (1165, 1168.6, 2), (1168.6, 1172, .8)], 0); g.vlak((138, 1172, 516, 1228), u-1.6, 0, HOUT); [relief(g, (a, 1172, e, 1228), u-1.6, 2, marge=.3, trap=0) for a, e in ((138, 197), (197, 260), (260, 330), (330, 387), (387, 443), (443, 516))]
    # tweede verdieping
    u = U2; g.vlak((133, 890, 536, 1062), u-9, 12-u, HOUT); V = [(172, 212), (222, 260), (270, 310), (365, 402), (413, 452), (463, 501)]; S = [(139, 172), (212, 222), (260, 270), (310, 338), (338, 365), (402, 413), (452, 463), (501, 534)]; rijvensters(g, u, 892, 979, V, S, 5, 8)
    lagen_(g, 141, 533, u, 0, [(979, 982, 3), (982, 984.6, 1.8), (988, 990, 1)], 0); g.vlak((139, 984.6, 533, 988), u, 0, HOUT); tandrij(g, [143+i*4.6 for i in range(85)], 2.6, 984.6, 988.2, u, 2, HOUT, 0); g.vlak((139, 990, 534, 1022), u-1.6, 0, HOUT); [relief(g, (a, 990, e, 1022.6), u-1.6, 1.9, marge=.3, trap=0) for a, e in ((139, 211), (211, 270), (270, 332), (332, 402), (402, 455), (455, 534))]
    for y0, y1, z in ((1022.6, 1035, 1), (1036.4, 1047.4, 2.6)): g.vlak((139, y0, 535+z, y1), u+z, 0, HOUT); [relief(g, (a, y0, a+79.4, y1), u+z, 1.4, marge=.5, trap=0) for a in (139, 218.4, 297.8, 377.2, 456.6)]
    tandrij(g, [141+i*4.4 for i in range(90)], 2.6, 1047.4, 1052.4, u-10, 9, HOUT, 0); lagen_(g, 139, 517, U1, 0, [(1047.4, 1055, 3), (1055, 1062, 1), (1062, 1064, 2.4)], 0)
    # de lijst onder de top
    u = UG; g.vlak((133, 857, 546, 869), u, 14-u, HOUT); [relief(g, (a, 857, a+82, 869), u, 1.5, marge=.5, trap=0) for a in (134, 216, 298, 380, 462)]; lagen_(g, 135, 536, u-10, 0, [(869, 872, 9), (872, 879, 7), (879, 882, 5), (882, 886, 3), (886, 892, 1.6)], 0); [bol(g, 138+i*5.2, 875.4, 2.2, 2.6, hoog=2.2, uit=u-3.2, mat=HOUT) for i in range(78)]; tandrij(g, [137+i*4.6 for i in range(87)], 2.6, 882, 886, u-7, 2.4, HOUT, 0)
    top_1(g)
    # de eindstijl van de bouwmuur links
    g.vlak((129, 870, 138, 1245), U2+5, 14, HOUT); lagen_(g, 127, 139, 6, 0, [(1245, 1248, 28), (1248, 1252, 4)], 0)
    # zijgevels: rechts steken de verdiepingen ook over, op consoles; links loopt het vakwerk van onder tot boven door
    N_ = lambda h, a, y0, y1, r, k: vakwand(h, a, D, y0, y1, k, 9, r, 1, WIT, 0, 5)
    zij_(g, 480, 1, lambda h: (N_(h, 0, 1258, 1466, (1340,), 5), h.blokken((0, 1466, D, 1512), 2, 34, (), 4, 1, N, 8), [kopklos(h, x, 11, 0, 36, 1250, 1262, 1264, 1326, 0) for x in range(8, D-10, 62)]))
    zij_(g, 517, 1, lambda h: (N_(h, -U1, 1064, 1250, (1168,), 6), [kopklos(h, x, 10, 0, 18, 1050, 1062, 1064, 1108, 0) for x in range(-U1+8, D-10, 60)], [ruitjes(h, (x, 1080, x+30, 1150), 2.4, 3, 6) for x in (54, 154)]))
    zij_(g, 535, 1, lambda h: (N_(h, -U2, 866, 1050, (984,), 6), h.vlak((-U2, 1022, D, 1048), 1.6, 6, HOUT), [ruitjes(h, (x, 900, x+30, 970), 2.4, 3, 6) for x in (40, 144)]))
    def links(h):
        for a, y0, y1, r, k in ((14, 866, 1050, 984, 5), (14, 1064, 1250, 1168, 5), (41, 1258, 1466, 1340, 5)): N_(h, a, y0, y1, (r,), k)
        for y0, y1, a in ((1050, 1064, 14), (1250, 1258, 14)): h.vlak((a, y0, D, y1), 1.4, 5, HOUT); h.vlak((a, y1-3, D, y1), 2.6, 1.3, HOUT)
        for x in (86, 192): ruitjes(h, (x, 896, x+30, 968), 2.4, 3, 6); ruitjes(h, (x, 1080, x+30, 1152), 2.4, 3, 6)
        h.blokken((40, 1466, D, 1512), 2, 12, (), 4, 1, N, 8)
    zij_(g, 133, -1, links)
    # het steile dak achter de top en de achterkant
    K = [(0, 398), (206, 862)]; zadel(g, AS, K, UG-10, -D-4, 3, LEI, (9, 13, 'recht')); g.vlak([(AS-5, 402), (AS, 392), (AS+5, 402)], UG-9, D+4, LOOD); g.vlak(unary_union([Polygon([(AS, 402), (AS+202, 862), (AS-202, 862)]), box(133, 861, 535, 1060), box(137, 1050, 517, 1256), box(129, 1250, 480, 1512)]), 4-D, D-.5, WIT); ligt_(g, 540, 549, -D-4, UG-11, 860, 866, LOOD); g.vlak((133, 860, 536, 866), UG-12, D-1, HOUT)


# --- Fig. 1a, 1b en 1c: de details op dubbele grootte --------------------------------------------------
def fig_1a(g):
    e = 262; u, w = 24, 6                                              # voorkant van de eerste verdieping en van de onderpui
    g.vlak((124, 199, 138, 498), u+6, 20, HOUT); g.vlak((124, 197.4, 138, 199), u+5.4, 19, KOPS)
    lagen_(g, 138, 330, u, 10, [(221, 224.6, 6), (224.6, 227, 3.6), (227, 229, 1.6)], 0); g.vlak((138, 229, 218, 376), u, 10, HOUT, [box(152, 241, 202, 360)]); g.vlak((151, 240, 203, 361), u-8, 10, HOUT); g.lijst([(152, 360), (152, 241), (202, 241), (202, 360), (152, 360)][::-1], 'k1+1.4 r1.6 k1.4-1.4', u-3, 0, HOUT)
    for v in ((139, 230, 151.4, 374), (202.6, 230, 215.4, 374), (151.4, 230, 202.6, 241), (151.4, 360, 202.6, 374)): relief(g, v, u, 2.6, marge=.5)
    relief(g, (155, 243.6, 199.4, 358), u-8, 4.4, marge=.3); ruitjes(g, (218, 229, 299, 376), u-10, 6, 11, 3, 1.1); g.vlak((299, 229, 332, 376), u, 10, HOUT); relief(g, (300.6, 230, 331, 305), u, 2.6, marge=.5); relief(g, (300.6, 230, 331, 298), u, 2.6, marge=.5, om=lambda q: (q[0], q[1]+75))
    lagen_(g, 138, 330, u, 10, [(376, 379.6, 5), (379.6, 383, 3.4), (383, 389, 1), (389, 392, 3)], 0); g.vlak((138, 392, 330, 472), u-3, 10, HOUT); [relief(g, v, u-3, 3, marge=.4) for v in ((139, 392, 157, 472), (157, 392, 230, 472), (230, 392, 249, 472))]; g.vlak((252, 396, 330, 469), u-1.6, 0, HOUT, [box(258, 402, 324, 463)]); strapje(g, 291, 432.5, 62, 56, u-3)
    lagen_(g, 138, 330, u, 10, [(472, 476, 5), (476, 480, 3), (484, 488, 1), (488, 491, 3), (491, 498, 1.4)], 0); g.vlak((138, 480, 330, 484), u, 10, HOUT); tandrij(g, [141+i*5.2 for i in range(37)], 3, 480, 484.4, u, 3, HOUT, 0)
    # onderpui: pilaster en het begin van de boog met zijn sluitstuk
    g.vlak((138, 498, 330, 508), w+4, 10, HOUT); lagen_(g, 124, 149, w, 20, [(498, 502, 7), (502, 505, 5), (505, 509, 2)]); g.vlak((124, 509, 149, 621), w, 20, HOUT); [relief_vak(g, v, w, 2.4) for v in ((127, 511, 146, 529), (127, 537, 146, 612))]; lagen_(g, 124, 149, w, 10, [(530, 535.6, 1.6), (621, 625, 5), (625, 631, 2.6), (631, 637, 6)]); g.vlak((118, 637, 158, 641), w+9, 22, HOUT)
    c, Y, a, b = 262, 632, 111, 88; W = box(149, 508, 330, 632).difference(Polygon([(c-a, 640), *ell(c, Y, a, b, 180, 0, 40), (c+a, 640)])); W = W.intersection(box(149, 0, 330, Y)); g.vlak(W, -2, 16, HOUT)
    for t0, t1, z in ((0, 3, 4), (3, 9, 1.4), (9, 12, 3.6), (12, 20, 1.4), (20, 24.6, 4.6)): g.vlak(boogband(c, Y, a+t1, b+t1*.98, t1-t0, 0, 50).intersection(box(150, 508, 330, 630)), z, 4, HOUT, klein=1)
    for i in range(33):
        t = math.radians(180-2.6*(i+2.4)); X, Y_ = c+(a+16)*math.cos(t), Y-(b+15.6)*math.sin(t)
        if 153 < X < 326: g.vlak(lat((X-3*math.cos(t), Y_+3*math.sin(t)), (X+3*math.cos(t), Y_-3*math.sin(t)), 3.4), 3.8, 0, HOUT, klein=.4)
        X, Y_ = c+(a+6)*math.cos(t), Y-(b+5.9)*math.sin(t); 153 < X < 326 and bol(g, X, Y_, 1.9, 1.9, hoog=2.2, uit=1.4, mat=HOUT)
    dwarsklos(g, c-20, 18, [(-2, 506), (w+13, 506), (w+13, 512), (w+10, 516), (w+12, 524), (w+6, 534), (w+4, 546), (-2, 550)], HOUT); [bloemblad(g, c-20+s*4, 526, 13, 6.4, s*24, 3, w+9.6, .7, HOUT) for s in (1, -1)]; rozet_(g, c-20, 530, 4.4, 6, w+8, 2, cel=.4)


def relief_vak(g, v, u, h): g.vlak(v, u+h*.5, -u, HOUT); g.vlak((v[0]+3, v[1]+3, v[2]-3, v[3]-3), u+h, -u, HOUT)


def hang(g, x, y0, y1, r, u):
    """Een gesneden hanger: een rij bladeren en schijven onder elkaar."""
    n = max(2, round((y1-y0)/(r*1.5))); h = (y1-y0)/n
    for i in range(n): y = y0+h*(i+.5); rozet_(g, x, y, r*.42, 6, u, 2, cel=.45) if i % 2 else bol(g, x, y, r*.34, h*.4, hoog=2.6, uit=u, mat=HOUT); [bloemblad(g, x+s*r*.2, y+h*.2, h*.8, r*.44, s*(38 if i % 2 else 138), 2.4, u, .7, HOUT) for s in (1, -1)]


def strapje(g, x, y, b, h, u):
    """Een paneel met bandwerk: een schild met vier krullen, volgens fig. 1c."""
    bol(g, x, y, b*.16, h*.13, hoog=3, uit=u, mat=HOUT); g.vlak(Polygon(ell(x, y, b*.22, h*.19, 0, 360, 24)).difference(Polygon(ell(x, y, b*.17, h*.14, 0, 360, 24))), u+2, 0, HOUT)
    for s in (1, -1):
        for t in (1, -1): X, Y, r = x+s*b*.32, y+t*h*.27, min(b, h)*.17; steel(g, [(x+s*b*.06, y+t*h*.42), *voluut(X, Y, r, s*t, 90 if t < 0 else 270, 1.4, 26, .3)], r*.24, r*.16, u, 1.4, HOUT); bloemblad(g, x+s*b*.24, y+t*h*.06, b*.2, h*.09, s*(90-t*10), 2, u, .7, HOUT); s > 0 and bloemblad(g, x, y+t*h*.2, h*.24, b*.09, 90-t*90, 2, u, .7, HOUT)


def fig_1b(g):
    e, u2, u1, ug = 624, 24, 0, 40; a = 470
    # aanzet van de top met de krul
    g.vlak((a, 294, 646, 309), ug, 40, HOUT); relief(g, (a, 295, 644, 309), ug, 1.8, marge=.6, dun=.3); lagen_(g, a, 606, u2, 20, [(309, 312, 18), (312, 320, 14), (320, 323, 11), (323, 328, 9), (328, 332, 7), (332, 338, 5), (338, 347, 2)], 0); [bol(g, a+4+i*6.6, 316.6, 2.8, 3.2, hoog=2.6, uit=u2+13.6, mat=HOUT) for i in range(23)]; [bol(g, a+3+i*4.6, 335.4, 1.8, 1.6, hoog=1.8, uit=u2+4.6, mat=HOUT) for i in range(30)]; tandrij(g, [a+3+i*5 for i in range(29)], 3, 323.6, 327.6, u2+8.6, 2.6, HOUT, 0)
    g.vlak((a, 230, 526, 294), ug-12, 30-ug+20, HOUT); g.vlak((510, 201, 526, 294), ug-3, 0, HOUT); g.vlak((510, 199.4, 526, 201), ug-3.6, 0, KOPS); g.vlak((513, 246, 523, 291), ug-1.6, 0, HOUT); lagen_(g, a, 524, ug-3, 0, [(229, 234, 2), (234, 240, .6), (240, 244, 2.4)], 0); ruitjes(g, (a, 247, 508, 294), ug-8, 3, 5, 2, .8)
    zijvleugel = [(130, 217), (141, 226), (150, 238), (156, 252), (158, 270), (161, 284), (168, 294)]; vleugel(g, a, 1, ug, 56, zijvleugel, (128, 279, 16), 1.5, ((72, 270, 11, -1, 100, 1.5), (78, 238, 8, 1, 200, 1.3)), 0, 32); rozet_(g, 574, 256, 8, 4, ug-3, 2.6, cel=.5)
    # tweede verdieping: vensterrij, dorpel, panelen en twee friezen
    g.vlak((a, 347, 624, 578), u2-9, 26, HOUT); [ruitjes(g, v, u2-5, n, 9, 2, .9) for v, n in (((a, 347, 500, 477), 2), ((515, 347, 574, 477), 5))]
    for p, q in ((500, 515), (574, 584), (584, 605), (605, 622)): g.vlak((p, 347, q, 477), u2, 10, HOUT); relief(g, (p+.6, 349, q-.6, 476), u2, 2, marge=.5)
    lagen_(g, a, 621, u2, 10, [(477, 481, 5), (481, 485, 3.4), (491, 495, 1.6)], 0); g.vlak((a, 485, 621, 491), u2, 10, HOUT); tandrij(g, [a+4+i*5.7 for i in range(26)], 3.4, 485.4, 490.6, u2, 3.4, HOUT, 0); g.vlak((a, 495, 621, 542), u2-2, 10, HOUT); [relief(g, v, u2-2, 2.6, marge=.5) for v in ((480, 495, 499, 541), (500, 495, 515, 541), (517, 495, 604, 541), (606, 495, 621, 541))]; bol(g, 474, 518, 4.6, 12, hoog=3, uit=u2-2, mat=HOUT)
    for y0, y1, z in ((542, 560, 1.6), (561, 577, 3)): g.vlak((a, y0, e+z, y1), u2+z, 10, HOUT); relief(g, (480, y0+.6, 622, y1-.6), u2+z, 1.8, marge=.5); krul(g, a+5, (y0+y1)/2, 5, 1, 90, 1.4, .3, None, u2+z, HOUT)
    # onderkant van de overstek en de hoekconsole
    lagen_(g, a, 597, 0, 20, [(577, 581, 25), (581, 585, 21), (585, 592, 15), (592, 599, 4), (599, 606, 2)], 0); tandrij(g, [a+3+i*5 for i in range(24)], 3, 585.4, 591.6, 14.6, 4, HOUT, 0)
    g.vlak((a, 606, 592, 707), -9.6, 27, HOUT); g.vlak((592, 606, 600, 707), -2, 27, HOUT); g.vlak((a, 607, 539, 707), -9, 26, HOUT); ruitjes(g, (a, 608, 539, 707), -4, 5, 7, 3, 1); g.vlak((539, 606, 592, 707), 0, 10, HOUT, [box(552, 621, 581, 707)]); g.vlak((551, 620, 582, 707), -5, 10, HOUT); [relief(g, v, 0, 2, marge=.5) for v in ((540, 609, 552, 650), (582, 609, 592, 660), (552, 609, 581, 620))]; relief(g, (553, 623, 580, 664), -5, 3, marge=.4); hang(g, 566.5, 664, 704, 10, -5); [bol(g, x, 655+i*8, 3, 3, hoog=2.4, uit=0, mat=HOUT) for x in (546, 586.6) for i in range(7)]; g.vlak((592, 681, 600, 707), 3, 0, HOUT)
    zij_(g, 600, 1, lambda h: (h.vlak((-u1, 606, 26, 707), 0, 4, HOUT), kopfiguur(h, 6, 580, 681)))
    zij_(g, e, 1, lambda h: (h.vlak((-u2, 347, 26, 542), 0, 6, HOUT), [h.vlak(v, 1.4, 0, HOUT) for v in ((-u2+3, 352, 22, 474), (-u2+3, 498, 22, 538))])); zij_(g, 592, 1, lambda h: h.vlak((-1, 681, 9, 707), 8, 0, HOUT))


def kopfiguur(h, x, y0, y1):
    """Een console met een gebaarde kop onder een kapiteel, in de lengte van de zijgevel getekend."""
    H_ = y1-y0; dwarsklos(h, x, 18, [(-1, y0), (24, y0), (24, y0+5), (20, y0+9), (20, y0+13), (15, y0+16), (13, y0+22), (13, y0+H_*.6), (8, y0+H_*.76), (9, y0+H_*.8), (9, y0+H_*.9), (5, y0+H_*.94), (5, y1), (-1, y1)], HOUT); kop(h, x, y0+H_*.42, H_*.3, 9, 'blad', HOUT, .5, 0); [bloemblad(h, x+s*6, y0+16, 13, 7, s*150, 3, 13, .7, HOUT) for s in (1, -1)]


def fig_1c(g):
    c, u, k = 747, 10, 1.64; a = c
    g.vlak((a, 323, 862, 488), u-12, 24, HOUT); rij = [(a, 774), (787, 836)]; [ruitjes(g, (p, 323, q, 408), u-9, n, 7, 2, .9) for (p, q), n in zip(rij, (2, 4))]
    for p, q in ((774, 787), (836, 849)): g.vlak((p, 323, q, 408), u, 10, HOUT); relief(g, (p+.5, 324, q-.5, 407), u, 2, marge=.5)
    lagen_(g, a, 896, u, 10, [(294, 297, 14), (297, 304, 10), (304, 308, 7), (308, 313, 5), (313, 319, 3)], 0); [bol(g, a+4+i*6.4, 300.6, 2.7, 2.8, hoog=2.6, uit=u+9.6, mat=HOUT) for i in range(25)]; tandrij(g, [a+3+i*5.2 for i in range(27)], 3, 319, 323.4, u, 3, HOUT, 0); g.vlak((a, 319, 890, 324), u-.4, 10, HOUT)
    lagen_(g, a, 849, u, 10, [(408, 411, 4), (411, 417, 3), (417, 420, 1.6)], 0); g.vlak((a, 420, 849, 488), u-2, 10, HOUT); relief(g, (a+2.6, 422, 832, 487), u-2, 3.4, marge=.4); relief(g, (832, 422, 849, 487), u-2, 3, marge=.4)
    lagen_(g, a, 968, u, 14, [(487, 490, 26), (490, 497, 21), (497, 500, 15), (500, 504, 10)], 0); [bol(g, a+4+i*6.6, 493.6, 2.8, 2.8, hoog=2.6, uit=u+20.6, mat=HOUT) for i in range(37)]; g.vlak((a, 504, 966, 516), u, 14, HOUT)
    # de vleugel met zijn krullen
    P = [(151, 323), (152, 342), (158, 362), (174, 384), (194, 404), (207, 424), (213, 444), (217, 464), (224, 478), (238, 487)]; vleugel(g, c, 1, u, 102, P, (190, 472, 17), k, (), 1, 14, (848, 323, 970, 488), 1, 1)
    # aanzet van de volgende laag
    v = [(102, 212), (117, 226), (132, 242), (140, 258), (142, 274), (146, 285), (155, 294)]; vleugel(g, c, 1, u, 55, v, (119, 281, 12), 1.1, ((76, 247, 8, -1, 90, 1.4), (74, 276, 8, 1, 180, 1.4)), 0, 14); g.vlak((a, 238, 803, 294), u-10, 24, HOUT); g.vlak((790, 212, 803, 294), u, 10, HOUT); g.vlak((790, 210.4, 803, 212), u-.6, 9, KOPS); lagen_(g, a, 801, u, 10, [(237, 240, 4), (240, 246, 2.4), (246, 250, 1)], 0); g.vlak((a, 250, 790, 291), u-7, 8, HOUT); strapje(g, a+1+20, 270, 36, 34, u-7)


# --- Fig. 2: het vakwerkhuis met het klokvormige dak -------------------------------------------------
AS2 = 813
KLOK = [(0, 741), (9, 745), (18, 753), (28, 769), (36, 787), (44, 804), (55, 822), (68, 838), (78, 851), (85, 866), (92, 886), (102, 904), (118, 921), (132, 938), (141, 955), (147, 974), (152, 988), (160, 998)]


def knie(g, A, B, bol_, b, u, d, kant=1, mat=HOUT):
    """Een gebogen schoor met een getande binnenkant; `bol_` is de uitwijking naar de kant van de neuzen."""
    l = math.dist(A, B); t = ((B[0]-A[0])/l, (B[1]-A[1])/l); n = (-t[1]*kant, t[0]*kant); P = [(A[0]+t[0]*l*q+n[0]*bol_*4*q*(1-q), A[1]+t[1]*l*q+n[1]*bol_*4*q*(1-q)) for q in (i/12 for i in range(13))]; L = LineString(P); v = [L.buffer(b/2, cap_style=2)]
    for q in (.3, .5, .7): p = L.interpolate(q, normalized=True).coords[0]; v.append(Point(p[0]+n[0]*b*.42, p[1]+n[1]*b*.42).buffer(b*.3, quad_segs=5))
    [g.vlak(p, u, d, mat) for p in delen(unary_union(v).buffer(.01))]


def spiegel_(doe):
    """Links en rechts van de as hetzelfde: `doe(X, s)` met X(x) de afstand tot de as."""
    for s in (-1, 1): doe(lambda x, s=s: AS2+s*x, s)


def fig_2(g):
    D, u1, u2, ug = 260, 12, 22, 30
    rust = lambda x0, y0, x1, y1, u, gaten=(): g.vlak((x0, y0, x1, y1), u-1.6, 9-u, WIT, [box(*v) for v in gaten]); H_ = lambda v, u, z=0.: g.vlak(v, u+z, 6-u, HOUT)
    # begane grond
    rust(660, 1318, 958, 1460, 0, ((713, 1326, 759, 1388), (773, 1326, 819, 1388), (869, 1328, 938, 1459.6))); [H_(v, 0) for v in ((660, 1318, 680, 1478), (702, 1318, 712, 1390), (760, 1318, 772, 1443), (820, 1318, 835, 1390), (853, 1318, 868, 1478), (939, 1318, 958, 1478))]; [H_(v, 0, .4) for v in ((680, 1318, 853, 1325), (680, 1389, 853, 1400), (680, 1347, 702, 1358), (835, 1347, 853, 1358), (680, 1443, 853, 1460), (868, 1318, 939, 1327))]
    for P in ([(680, 1356), (692, 1356), (731, 1443), (716, 1443), (680, 1368)], [(853, 1356), (853, 1370), (820, 1443), (806, 1443), (843, 1356)]): H_(P, 0, .8)
    for x0, x1 in ((712, 760), (772, 820)): m = (x0+x1)/2; [ruitjes(g, v, -3, 4, 7) for v in ((x0, 1325, m-1, 1389), (m+1, 1325, x1, 1389))]; g.vlak((m-1.4, 1325, m+1.4, 1389), -1.6, 6, HOUT)
    lagen_(g, 704, 828, 0, 0, [(1389, 1392, 2.6)]); g.vlak((680, 1460, 853, 1476), -1, 8, MORTEL)
    for j, y in enumerate((1465, 1472)): [bol(g, 685+i*11.6+j*5, y, 5.2, 3.2, hoog=3, uit=-1, mat=N) for i in range(15 if not j else 14)]
    # deur met bovenlicht
    g.vlak((868, 1327, 939, 1478), -14, 20, HOUT); [ruitjes(g, v, -4, 4, 2) for v in ((869, 1327, 902, 1347), (906, 1327, 938, 1347))]; g.vlak((902, 1327, 906, 1347), -2, 8, HOUT); lagen_(g, 866, 943, 0, 8, [(1347, 1350, 7), (1350, 1354, 4.6), (1354, 1358, 2.6), (1358, 1364, .6)])
    for x0, x1 in ((872, 902.4), (906, 937)):
        g.vlak((x0, 1365, x1, 1476), -6, 16, HOUT, [box(x0+5, 1370, x1-5, 1399)]); g.vlak((x0, 1366, x1, 1400), -12, 18, HOUT); [hals(g, x0+7+i*(x1-x0-14)/4, -9, [(1.6, 1399), (1.6, 1395), (1, 1392), (1.9, 1386), (1, 1379), (1.7, 1375), (1.7, 1370)], HOUT) for i in range(5)]; g.vlak((x0+4, 1384, x1-4, 1387), -7, 12, HOUT); g.vlak((x0-.4, 1402, x1+.4, 1409), -4.6, 8, HOUT); g.vlak((x0+2, 1411, x1-2, 1422), -4.8, 8, HOUT); [g.vlak((x0+3+i*(x1-x0-6)/4+.4, 1428, x0+3+(i+1)*(x1-x0-6)/4-.4, 1458), -4.8, 8, HOUT) for i in range(4)]; g.vlak((x0, 1461, x1, 1474), -4.4, 8, HOUT)
    g.vlak((902.4, 1365, 906, 1476), -3.6, 10, HOUT); [g.vlak(v, -1, 12, HOUT) for v in ((868, 1364, 872.6, 1478), (936.6, 1364, 939, 1478), (868, 1474, 939, 1478))]; g.blokken((862, 1474, 945, 1479), 1, 40, (), 14, 1, N, 18)
    for x, s in ((670, 1), (670, -1), (948, 1), (948, -1)): H_(lat((x, 1434), (x+s*13, 1450), 3), 1.4)
    # eerste overstek: balkkoppen tussen twee dorpels
    zone = lambda y0, y1, ua, ub, L, x0, x1: (g.vlak((x0, y0, x1, y1), ua, D-4, HOUT), lagen_(g, x0, x1, ua, 0, L)); zone(1288, 1318, 1, u1, [(1303, 1307, 4), (1307, 1313, 2.6), (1313, 1318, 1.4)], 660, 958); g.vlak((659, 1286, 959, 1293), u1+1.4, 0, HOUT); g.vlak((660, 1291, 958, 1296), u1-3, 0, HOUT)
    for i in range(8): x = 668+i*40.2; dwarsklos(g, x, 11, [(0, 1293), (u1+.6, 1293), (u1+.6, 1299), (u1-3, 1303), (4, 1304), (0, 1304)], HOUT); i < 7 and [g.vlak(Polygon([(x+6, 1296), (x+34, 1296), *ell(x+20, 1297, 14, 5, 0, -180, 10)]).buffer(0), u1-4, -2, HOUT)]
    # eerste verdieping
    u = u1; rust(662, 1160, 958, 1288, u, ((731, 1170, 803, 1287), (817, 1170, 888, 1287))); HH = lambda v, z=0.: H_(v, u, z)
    for x0, x1 in ((662, 678), (943, 958)): HH((x0, 1160, x1, 1288)); hoekzuil(g, (x0+x1)/2, 13, 1162, 1287, u)
    for x0, x1 in ((718, 730), (804, 816), (889, 902)): HH((x0, 1160, x1, 1288), .3); hoekzuil(g, (x0+x1)/2, 9, 1163, 1229, u); karbeel_1(g, (x0+x1)/2, 13, u, 1230, 1270)
    HH((730, 1160, 889, 1169), .2)
    for x0, x1 in ((730, 804), (816, 889)):
        m = (x0+x1)/2; HH((m-4, 1169, m+4, 1231), .1); [ruitjes(g, v, u-5, 4, 7) for v in ((x0, 1169, m-4, 1230), (m+4, 1169, x1, 1230))]; lagen_(g, x0, x1, u, 0, [(1230, 1233, 3), (1233, 1238, 1.6), (1238, 1242, .6)], 0, 0); g.vlak((x0, 1242, x1, 1288), u-2, 0, HOUT); q = Polygon(ell(m, 1266, 34, 19, 0, 360, 40)); g.vlak(box(x0, 1243, x1, 1288).difference(q), u-.6, 0, HOUT); g.vlak(q.difference(q.buffer(-2.6)), u+1.4, 0, HOUT)
        for s in (1, -1): [krul(g, m+s*30, 1266+t*17, 4, s*t, 90, 1.2, .3, None, u-.6, HOUT) for t in (1, -1)]
        for i in range(4): y = 1255+i*7.2; [bol(g, m+s*(3+j*7), y, 3.4, 1.8, hoog=2, uit=u-2, mat=HOUT) for j in range(5) for s in (1, -1) if q.buffer(-4).contains(Point(m+s*(3+j*7), y))]
        rozet_(g, m, 1266, 6, 8, u-1, 2, cel=.4)
    zijde(g, u, 680, 718, 1160, 1288, (1184, 1192), (1230, 1240)); 
    # tweede overstek
    zone(1128, 1160, u1+1, u2, [(1144, 1148, 6), (1148, 1155, 4), (1155, 1160, 2)], 662, 958); lagen_(g, 664, 958, u2-2, 0, [(1127, 1131, 3.4), (1131, 1138, 1.4), (1138, 1144, -2)]); [bol(g, 668+i*7, 1157.6, 2, 1.6, hoog=1.6, uit=u1+3, mat=HOUT) for i in range(42)]
    # tweede verdieping
    u = u2; rust(663, 1010, 958, 1128, u, ((733, 1019, 803, 1069), (817, 1019, 888, 1069)))
    for x0, x1 in ((663, 678), (943, 958)): HH((x0, 1010, x1, 1128)); hoekzuil(g, (x0+x1)/2, 13, 1012, 1127, u)
    for x0, x1 in ((720, 732), (804, 816), (889, 901)): HH((x0, 1010, x1, 1128), .3)
    HH((732, 1010, 889, 1018), .2)
    for x0, x1 in ((732, 804), (816, 889)):
        m = (x0+x1)/2; HH((m-4, 1018, m+4, 1070), .1); [ruitjes(g, v, u-5, 4, 6) for v in ((x0, 1018, m-4, 1070), (m+4, 1018, x1, 1070))]; lagen_(g, x0, x1, u, 0, [(1070, 1073, 3), (1073, 1080, 1.4)], 0, 0); v = box(x0, 1080, x1, 1128); b = (x1-x0)/2; K = []
        for i in range(-2, 5): K += [lat((x0+b*i/2*1.0-24, 1080), (x0+b*i/2+24, 1128), 6.4), lat((x0+b*i/2+24, 1080), (x0+b*i/2-24, 1128), 6.4)]
        K = [k for i, k in enumerate(K) if (i//2) % 2 == 0]; net_ = [unary_union([k for k in K[z::2]]).intersection(v) for z in (0, 1)]; [H_(p, u, z*.4) for z, w in enumerate(net_) for p in delen(w)]; [g.vlak(Point(m+s*(b/2+t*9), 1104).buffer(3.4), u-.4, -u+4, HOUT) for s in (1, -1) for t in (1, -1)]
    zijde(g, u, 680, 720, 1010, 1128, (1038, 1046), (1070, 1079))
    # derde overstek en de topgevel
    zone(985, 1010, u2+1, ug, [(1000, 1004, 4), (1004, 1010, 2)], 663, 958); lagen_(g, 664, 958, ug-2, 0, [(984, 988, 3.6), (988, 995, 1.6), (995, 1000, -1.4)]); u = ug; binnen = Polygon([(AS2, 750), *[(AS2+s*x, y) for s, x, y in ((1, 142, 985), (-1, 142, 985))]]); romp_ = Polygon([(AS2-x, y) for x, y in KLOK if y < 986][::-1]+[(AS2+x, y) for x, y in KLOK[1:] if y < 986]).buffer(0)
    open_ = Polygon([(AS2, 768), (AS2+36, 845), (AS2-36, 845)]); g.vlak(romp_.intersection(box(0, 0, 9e3, 985)).difference(unary_union([open_, box(787, 862, 838, 930)])), u-3, 12-u, WIT); g.vlak(open_.buffer(4), u-24, 30-u, HOUT); g.vlak((783, 858, 842, 934), u-14, 20-u, HOUT); [g.vlak(v, u-1, 14-u, HOUT) for v in ((786, 861, 789.4, 931), (836, 861, 839, 931))]
    def helft(X, s):
        H_([(X(0), 752), (X(9), 752), (X(62), 846), (X(35), 846), (X(5), 779), (X(0), 768)], u, .6); H_([(X(51), 857), (X(68), 857), (X(141), 985), (X(126), 985)], u, .6); w = romp_.difference(Polygon([(X(-300), 700), (X(8), 751), (X(142), 986), (X(142), 1100), (X(-300), 1100)])); [leien_op(g, p, u-1) for p in delen(w.intersection(box(min(X(0), X(170)), 745, max(X(0), X(170)), 985))) if p.area > 4]
        H_((min(X(26), X(38)), 858, max(X(26), X(38)), 985), u, .2)
        for y0, y1, x in ((878, 888, 72), (931, 940, 103)): H_((min(X(38), X(x)), y0, max(X(38), X(x)), y1), u)
        H_([(X(42), 888), (X(51), 888), (X(80), 985), (X(67), 985)], u, .4); knie(g, (X(75), 893), (X(57), 931), 4, 7, u-.4, 6-u, s); knie(g, (X(107), 943), (X(77), 985), 6, 7, u-.4, 6-u, s); knie(g, (X(39), 826), (X(20), 846), 2, 6, u-.4, 6-u, s)
        knie(g, (X(0), 942), (X(25), 960), 3, 6, u-.4, 6-u, -s); knie(g, (X(25), 966), (X(0), 985), 3, 6, u-.4, 6-u, -s)
    spiegel_(helft); H_((808, 754, 819, 846), u, 1); lagen_(g, 754, 872, u, 0, [(845, 849, 3), (849, 855, 1.6), (855, 858, .4)]); [bol(g, 762+i*6, 859.6, 1.8, 1.5, hoog=1.6, uit=u, mat=HOUT) for i in range(18)]; H_((787, 931, 838, 940), u, .2); H_((787, 862, 838, 870), u, .2)
    [H_(p, u, .1) for s in (1, -1) for p in [Polygon([(AS2+s*25, 870), (AS2+s*14, 870), (AS2+s*25, 882)])]]; [g.vlak((788+i*8.4, 884, 795.8+i*8.4, 921), u-9, 14-u, HOUT) for i in range(6)]; g.vlak((788, 874, 838, 882), u-7, 12-u, HOUT); g.vlak((802, 893, 823, 913), u-6, 10-u, HOUT); g.vlak((805, 896, 820, 911), u-5.4, 10-u, GLAS); lagen_(g, 789, 836, u-6, 0, [(921, 925, 2), (925, 931, .6)]); hals(g, AS2, u-3, [(6.4, 745), (5, 742), (4.4, 721), (8.6, 717.6), (8.6, 714), (4, 711), (3.2, 690), (2.6, 670), (.6, 667)], LOOD)
    # het klokvormige dak
    for (x0, y0), (x1, y1) in zip(KLOK, KLOK[1:]):
        for s in (1, -1): dakschild(g, [(AS2+s*x0, ug+9, y0), (AS2+s*x1, ug+9, y1), (AS2+s*x1, -D-8, y1), (AS2+s*x0, -D-8, y0)], 7.6, 6.4, PAN, 'rond', 1.6, buiten=(s, 0, .4), beschot=HOUT)
    rand = [(AS2-x, y) for x, y in KLOK[::-1]]+[(AS2+x, y) for x, y in KLOK[1:]]; L = LineString(rand); [g.vlak(p, ug+9.6, 9.4-ug-1.6, HOUT, klein=.4) for p in delen(L.buffer(4.2, cap_style=2).intersection(Polygon([(500, 1100), *rand, (1100, 1100)]).buffer(.2)))]; g.vlak([(AS2-6, 743), (AS2, 738), (AS2+6, 743)], ug+10, D+8.6, LOOD)
    # zijgevels van eenvoudiger vakwerk, achterwand en stoep
    for X, k, a, y0, y1, r in ((958, 1, -u2, 1010, 1128, (1074,)), (663, -1, -u2, 1010, 1128, (1074,)), (958, 1, -u1, 1160, 1288, (1236,)), (662, -1, -u1, 1160, 1288, (1236,)), (958, 1, 0, 1318, 1460, (1394,)), (660, -1, 0, 1318, 1460, (1394,))): zij_(g, X, k, lambda h: (vakwand(h, a, D, y0, y1, 5, 10, r, 1, WIT, 0, 5), [ruitjes(h, (x, y0+14, x+28, r[0]-6), 2.4, 3, 5) for x in (64, 160)]))
    for X, k, a, y0, y1 in ((958, 1, -u1, 1286, 1320), (660, -1, -u1, 1286, 1320), (958, 1, -u2, 1126, 1162), (661, -1, -u2, 1126, 1162), (958, 1, -ug, 984, 1011), (662, -1, -ug, 984, 1011)): zij_(g, X, k, lambda h: (h.vlak((a, y0, D, y1), .8, 6, HOUT), h.vlak((a, y1-9, D, y1), 2.2, 6, HOUT), h.vlak((a, y0, D, y0+5), 2.2, 6, HOUT), [h.vlak((x, y0+7, x+11, y1-10), 2.6, 6, KOPS) for x in range(10, D-12, 40)]))
    for X, k in ((958, 1), (660, -1)): zij_(g, X, k, lambda h: h.blokken((0, 1460, D, 1478), 1, 30, (), 3, 1, N, 8))
    g.vlak(unary_union([Polygon([(AS2-x+2, y+3) for x, y in KLOK[:-1]][::-1]+[(AS2+x-2, y+3) for x, y in KLOK[1:-1]]).buffer(0), box(663, 985, 958, 1130), box(662, 1126, 958, 1290), box(660, 1286, 958, 1478)]), 5-D, D-.5, WIT); g.vlak((646, 1478, 982, 1484), 44, D, N)


def leien_op(g, p, u): q = len(g.b.d); g.vlak(p, u-1, 6-u, HOUT); opvlak(g, [(0, u, 1000), (1000, u, 1000), (1000, u, 700), (0, u, 700)], lambda h, f: leien(h, Polygon([f((x, u, y)) for x, y in p.exterior.coords]).buffer(0), 6.4, 6., 'rond', PAN), (0, 1, 0))


def hoekzuil(g, x, b, y0, y1, u):
    """Een gesneden zuiltje op een stijl: een schacht met ringen, en bladeren tussen de ringen."""
    n = max(2, round((y1-y0)/21)); h = (y1-y0)/n; hals(g, x, u-.4, [q for i in range(n) for y in (y1-h*i,) for q in ((b*.42, y), (b*.42, y-2), (b*.3, y-3.4), (b*.34, y-h*.45), (b*.26, y-h+3), (b*.4, y-h+1.6))], HOUT)
    for i in range(n): y = y1-h*i-4; [bloemblad(g, x+s*b*.12, y, h*.6, b*.4, s*22, 2, u+b*.2, .7, HOUT) for s in (1, -1)]


def karbeel_1(g, x, b, u, y0, y1):
    """Een kleine gesneden console met een krul onder een dekplaat."""
    dwarsklos(g, x, b+2, [(u-1, y0), (u+7, y0), (u+7, y0+3), (u+5, y0+6), (u-1, y0+6)], HOUT); dwarsklos(g, x, b-3, [(u-1, y0+6), (u+5.4, y0+6), (u+6, y0+12), (u+4.6, y0+20), (u+2, y0+30), (u+2.6, y1), (u-1, y1)], HOUT); bloemblad(g, x, y0+9, 22, 7, 180, 2.4, u+4, .7, HOUT); [krul(g, x+s*3, y0+10, 2.6, s, 90, 1.1, .34, None, u+5, HOUT) for s in (1, -1)]


def zijde(g, u, x0, x1, y0, y1, r1, r2):
    """Het zijvak naast de vensters, links en gespiegeld rechts: twee regels en schoren met een getande binnenkant."""
    a, b = AS2-2-x1, AS2-2-x0
    def doe(X, s):
        X = lambda x: AS2-2+s*x; R = lambda p, q, y, z, o=0.: g.vlak((min(X(p), X(q)), y, max(X(p), X(q)), z), u+o, 6-u, HOUT); R(a, b, *r1); R(a, b, *r2); g.vlak([(X(a+2), y0), (X(a+11), y0), (X(b-10), r2[0]), (X(b-19), r2[0])], u+.5, 6-u, HOUT); knie(g, (X(a+4), y0+4), (X(b-16), r2[0]-1), 2.6, 5, u+.2, 5-u, s); g.vlak([(X(b), r1[1]+2), (X(b), r1[1]+20), (X(a+12), y1), (X(a), y1)], u+.7, 6-u, HOUT); knie(g, (X(b), y0+17), (X(b-22), y0), 2, 6, u+.3, 6-u, -s)
    spiegel_(doe)


@blad(B_202, 'Rijk gesneden gevels', (-24, 9), 1643)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_1a, fig_1b, fig_1c, fig_2): f(g)
