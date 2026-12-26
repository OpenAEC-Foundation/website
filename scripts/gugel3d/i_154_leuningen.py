"""Gugel, plaat IV.16: leuningen. Uitgezaagde planken, een beschot van gekruiste planken en dichte leuningen die met lijsten in vakken zijn verdeeld, met hun doorsneden."""
from i_153_borstweringen import *

B_154 = '188L'


def snede_154(g, p, voor, diep=16., mat=HOUT):
    """Een doorgezaagd stuk: het gesneden vlak ligt op `voor`, erachter loopt het hout door."""
    hout_150(g, p, voor-diep, voor-1.2, mat); hout_150(g, p, voor-1.2, voor, KOPS)


def raam_154(g, buiten, vakken, achter, voor):
    """Een raamwerk van stijlen en regels: een plaat hout met vierkante vakken eruit."""
    hout_150(g, box(*buiten).difference(unary_union([box(*v) if isinstance(v, tuple) else v for v in vakken])), achter, voor)


def paneel_154(g, v, leden_, voor, achter, bodem, knip=None):
    """Een vak met een lijst rondom en een paneel van staand hout, dat boven en onder in het raam steekt."""
    p = box(*v) if isinstance(v, tuple) else v; b = leden_[-1][0]
    if knip is None: rand_(g, p, leden_, voor, 1, HOUT, voor-achter)
    else: knip_rand(g, p, leden_, voor, box(*knip), HOUT, voor-achter)
    q = p.buffer(-b+.4, join_style=2); q = q if knip is None else q.intersection(box(*knip)); a, c, b, d = q.bounds; hout_150(g, box(a, c-6, b, d+6), achter+.1, bodem)


def balk_154(g, x0, x1, P, achter): liggend_150(g, [(achter, P[0][1]), *P, (achter, P[-1][1])], x0, x1)


def kruisgat_154(x, y, a, r, h):
    """Een vierpas: vier ronde lobben op afstand a, verbonden door een kruis."""
    return unary_union([Point(x+p, y+q).buffer(r, 10) for p, q in ((a, 0), (-a, 0), (0, a), (0, -a))]+[box(x-a, y-h, x+a, y+h), box(x-h, y-a, x+h, y+a)])


def ruitje_154(x, y, a, n=5):
    """Een ruit met vier holle zijden."""
    p = []
    for i in range(4):
        w0 = math.pi/2*i; c = (x+a*math.sqrt(2)*math.cos(w0+math.pi/4), y+a*math.sqrt(2)*math.sin(w0+math.pi/4)); p += [(c[0]+a*math.cos(w0-math.pi/2-math.pi/2*j/n), c[1]+a*math.sin(w0-math.pi/2-math.pi/2*j/n)) for j in range(n)]
    return Polygon(p).buffer(0)


def fig_1(g):
    # de doorsnede met de hoekstijl erachter
    snede_154(g, VEEG([(160, 224.4), (178, 220.6), (202, 220.6), (209.6, 224), (209.6, 231), (206, 234.6), (202.4, 238), (202.4, 251.4), (197.4, 251.4), (197.4, 250), (193, 250), (193, 247.4), (188.4, 247.4), (188.4, 251), (166.4, 251), (166.4, 232), (160, 231)]), 14, 30)
    for y0, y1 in ((247.6, 346), (363, 461)): snede_154(g, box(188.6, y0, 197, y1), 14, 24)
    snede_154(g, VEEG([(186.4, 461.2), (197.2, 461.2), (197.2, 457), (204, 457), (208.8, 466), (208.8, 498), (186.4, 498)]), 14, 30); hout_150(g, box(167, 251.2, 202.6, 456.8), -26, -11); hout_150(g, box(165, 457, 186.2, 498), -26, -8); hout_150(g, box(197.2, 251.6, 202.6, 456.8), -10.9, -9)
    # het aanzicht
    N = [208.4, 264, 320, 377.4, 433.6, 490.6]; gaten = []
    for i, x in enumerate(N):
        if i % 2: gaten += [kruisgat_154(x, 355.8, 16.6, 8.2, 5), ruitje_154(x, 252.4, 8), ruitje_154(x, 457.6, 8)]
        else: gaten += [ruitje_154(x, 355.4, 8.4), kruisgat_154(x, 252.6, 16.6, 8.2, 5), kruisgat_154(x, 457.4, 16.6, 8.2, 5)]
    planken_153(g, [(a, b, 0) for a, b in zip(N, N[1:])], 252.4, 457.4, gaten, -8.4, 0); balk_154(g, 209.8, 491.6, [(4.6, 220.6), (13, 224.4), (13, 230.6), (9, 234.6), (5, 237.6), (5, 249), (4, 252.2)], -21); balk_154(g, 208.9, 491.6, [(-1, 457.6), (6.6, 457.6), (11.6, 466), (11.6, 498)], -14)


def fig_2(g):
    # de stijl links, met een ronde wang tegen de leuning
    hout_150(g, box(645.6, 192, 652, 498), -16, 9); fase_150(g, VEEG([(652, 231), (647, 233), (643.4, 239), (642, 247), (642, 417), (643.4, 425), (647, 431), (652, 433)]), 1.6, 1.6, -14, 13)
    kruis = lambda x, y: unary_union([box(x-17.2, y-8.2, x+17.2, y+8.2), box(x-9.2, y-17, x+9.2, y+17)]); K = [705.4, 758.6, 811, 864.6, 917.6, 971]; gaten = [kruis(x, y) for i, x in enumerate(K) for y in ((245, 314.4, 383.6, 452.4) if i % 2 else (279.4, 349, 417.6))]
    planken_153(g, [(a, b, 0) for a, b in zip([653, *K], K)], 243, 452, gaten, -9, 0); balk_154(g, 652.4, 966, [(1, 217.6), (18, 227.6), (18, 230), (13, 233), (10, 234.6), (10, 241), (2, 243.4)], -20); balk_154(g, 652.4, 971.6, [(-1, 452), (1, 452), (6, 460), (10, 465.4), (10, 498)], -18)
    snede_154(g, VEEG([(952, 226), (969, 215.6), (972.6, 215.6), (972.6, 243), (967.6, 243), (960.4, 241), (960.4, 232.4), (952, 229.6)]), 18.4, 30)


def fig_3(g):
    hout_150(g, VEEG([(141, 547), (152.6, 547), (152.6, 736), (149.4, 731), (147.4, 722), (145, 719), (141, 719)]), -16, 12); hout_150(g, box(146.6, 597, 152.6, 716), 12.02, 14); hout_150(g, box(152.7, 547, 158, 836), -16, 4)
    s = math.sqrt(.5); C = [(205, 685), (308.4, 685), (411.6, 685), *((x, y) for x in (153.4, 256.6, 360, 463) for y in (633, 737)), *((x, y) for x in (205, 308.4, 411.6) for y in (581, 789)), (153.4, 841), (153.4, 529)]; gaten = unary_union([Point(x+13.4*a, y+13.4*b).buffer(8.4, 9) for x, y in C for a in (-1, 1) for b in (-1, 1)])
    kern = [(205+103.3*i/2, 633+52*j, 1 if j % 2 == 0 else -1) for i in range(-1, 7) for j in range(-1, 5) if (i+j) % 2 == 0]; vak = (158.2, 580.4, 467, 789)
    # elke kruising: de doorgaande plank tot halverwege, de onderliggende stukken ertussen
    half = 18.; tak = 73.2
    for x, y, r in kern:
        d = (s, -s*r); n = (d[1], -d[0]); e = tak-half; p = VEEG([(x+d[0]*a+n[0]*b, y+d[1]*a+n[1]*b) for a, b in ((-e, -half), (e, -half), (e, half), (-e, half))]).buffer(-.08, join_style=2).intersection(box(*vak)).difference(gaten)
        for q in delen(p):
            if q.area > 4: hout_150(g, q, -10, 0, heel=1)
        if box(*vak).buffer(-2).contains(Point(x, y)): nagel_150(g, x, y, 5., 0)
    balk_154(g, 153, 466.6, [(3, 556), (14, 566.4), (14, 570.4), (9, 573), (7, 576.4), (7, 580.8)], -20); balk_154(g, 153, 468.4, [(1.6, 788.4), (7.6, 798), (7.6, 836)], -18)


def bloem_154(g, x, y, r, n, diep, voor, k=1.3, achter=None):
    """Een rozet met n blaadjes, gescheiden door gleuven, om een knop."""
    v = Point(x, y).buffer(r, 16).difference(unary_union([rotate(box(x-k, y-r-1, x+k, y-r*.62), 360/n*i, origin=(x, y)) for i in range(n)])); hout_150(g, v, diep, voor); g.knop(x, y, r*.36, [(0, 0), (.4, 1), (r*.36, 1.4)], voor-.02, HOUT, 1)


def fig_4(g):
    hout_150(g, box(637, 562, 646, 786), -14, 7); fase_150(g, VEEG([(637.4, 595), (633, 597.6), (629.6, 603), (628, 610), (628, 762), (629.6, 769), (633, 774.6), (637.4, 777)]), 1.8, 1.8, -12, 11); hout_150(g, VEEG([(620, 555.4), (646, 555.4), (646, 562), (638, 561)]), -14, 12); hout_150(g, box(646.4, 794, 656, 836), -14, 5)
    X = [(647.6, 737.2), (740, 829.4), (832, 921.4), (924, 1013.4)]; Y = [(594.4, 684), (687, 775.6)]; R = 972.; raam_154(g, (645.8, 584, R, 786), [(a, c, b, d) for a, b in X for c, d in Y], -9, 0)
    for i, (a, b) in enumerate(X):
        for j, (c, d) in enumerate(Y):
            paneel_154(g, (a, c, b, d), [(0, -.4), (1, -.6), (6.6, -5.6), (7.2, -6)], 0, -9, -6, (600, 500, R, 900) if b > R else None); x, y = (692, 784.4, 876.8, 969)[i]+j*.4, (639, 730.6)[j]
            if b > R: ronde = lambda r: Point(x, y).buffer(r, 16).intersection(box(0, 0, 970, 2000)); hout_150(g, ronde(21.6).difference(ronde(17.4)), -6, -3.6); hout_150(g, ronde(14.4), -6, -3.4); continue
            g.lijst([(x+21.6*math.cos(-w), y+21.6*math.sin(-w)) for w in (math.pi/18*k for k in range(36))], [(0, 0), (.6, 2), (2.6, 2.4), (4.6, .2)], -6, 1, HOUT, 1); bloem_154(g, x, y, 14.6, 8, -6, -3.2)
    balk_154(g, 640, 966, [(9, 554.8), (13, 556), (13, 560.4), (10, 562.4), (7, 564.4), (4.4, 567.6), (4, 571.4), (3, 571.8), (3, 583), (1, 584.2)], -18); balk_154(g, 645.8, 966, [(0, 785.8), (2, 787), (6.4, 793), (6.4, 836)], -14)
    snede_154(g, VEEG([(956.6, 553.6), (990, 553.6), (984, 562), (981, 600), (984, 700), (980, 790), (981, 836), (962.6, 836), (962.6, 793), (968.6, 786), (968.6, 775.4), (974.4, 769), (974.4, 692), (968.6, 687), (968.6, 682), (974.4, 676), (974.4, 600), (968.6, 593), (968.6, 571.4), (966, 570), (963, 563.6), (956.6, 560)]), 14, 24)


def blad_154(g, x, y, sx, sy, voor):
    """Een gesneden blaadje op de hoek van een vak."""
    v = unary_union([Point(x+a, y+b).buffer(3.3, 6) for a, b in ((3.1, 3.1), (9.4, 3.1), (3.1, 9.4), (9.4, 9.4))]+[box(x+2.4, y+2.4, x+10.2, y+10.2)]); v = affine_transform(v, [sx, 0, 0, sy, x-sx*x, y-sy*y]); hout_150(g, v, -9, voor); n = rotate(box(x+4, y+5.7, x+8.6, y+6.9), 45, origin=(x+6.3, y+6.3)); hout_150(g, affine_transform(n, [sx, 0, 0, sy, x-sx*x, y-sy*y]), voor-.02, voor+.9)


def fig_5(g):
    # de doorsnede links
    snede_154(g, VEEG([(151, 893), (168, 887.4), (199, 887.4), (209, 895), (209, 897), (200, 897), (195, 899), (192.6, 902.6), (195, 906), (195, 908), (157, 908), (157, 897.4), (152, 897.4)]), 12, 26); snede_154(g, box(165, 908.2, 170, 1080), 12, 22); snede_154(g, VEEG([(170.2, 917), (178.4, 917), (178.4, 984), (170.2, 984)]), 12, 22); snede_154(g, VEEG([(170.2, 1002), (178.4, 1002), (178.4, 1070), (170.2, 1070)]), 12, 22)
    for p in ([(170.2, 908.2), (186, 908.2), (184.6, 912), (180, 916.8), (170.2, 916.8)], [(170.2, 984.2), (180, 984.2), (184.8, 989), (186, 991), (186, 994.6), (184.8, 997), (180, 1001.8), (170.2, 1001.8)], [(170.2, 1070.2), (180, 1070.2), (184.6, 1075), (186, 1079.8), (170.2, 1079.8)]): snede_154(g, VEEG(p), 12.4, 23)
    snede_154(g, VEEG([(157, 1085), (165, 1085), (165, 1080.2), (192, 1080.2), (197.6, 1090), (197.6, 1119), (157, 1119)]), 12, 26); hout_150(g, box(186.2, 908.2, 202, 1080), -14, -1.4); hout_150(g, box(164.9, 908.2, 186.1, 1080), -14, -10.6); hout_150(g, box(181.4, 908.2, 186.1, 1080), -10.5, -5); hout_150(g, box(157, 908.2, 164.8, 1084.8), -14, -8); hout_150(g, box(197.8, 1090, 207.6, 1119), -14, 7)
    # het aanzicht
    X = [(241, 322.6), (326, 409.4), (413, 497)]; Y = [(910.4, 991), (994.4, 1078.4)]; raam_154(g, (202.2, 907, 500, 1081), [(a, c, b, d) for a, b in X for c, d in Y], -10, 0)
    for a, b in X:
        for j, (c, d) in enumerate(Y):
            paneel_154(g, (a, c, b, d), [(0, -.4), (1, -.5), (2, -1.8), (7.4, -6.6), (8.6, -7.4)], 0, -10, -7.4)
            for x, sx in ((a+.6, 1), (b-.6, -1)): blad_154(g, x, (d-.6 if j == 0 else c+.6), sx, -1 if j == 0 else 1, 1.2)
    balk_154(g, 209.2, 496, [(4, 887.4), (15, 894.6), (15, 897), (9, 898), (7, 899.6), (6.4, 901), (8, 901.8), (8.6, 903), (8, 904.4), (6, 905.2), (6, 907.6), (1, 908)], -20); balk_154(g, 202.2, 497, [(0, 1080.4), (1.6, 1081), (2.6, 1084), (6.6, 1089.6), (6.6, 1119)], -14)


def fig_6(g):
    L, R = 638., 974.; knip = (L, 850, R, 1130); K = box(*knip); V = [(561, 720), (726.6, 886), (892.6, 1051.6)]; y0, y1 = 906.6, 1064.6; hout_150(g, box(L, 902, R, 1080).difference(unary_union([box(a, y0, b, y1) for a, b in V])), -14, 0); hout_150(g, box(L+.02, 902, R, 1080), -15, -13.9)
    for a, b in V:
        cx, cy = (a+b)/2-.6, 985.6; F = lambda d: box(a+d, y0+d, b-d, y1-d); w = lambda v, p, q: [hout_150(g, z, p, q) for z in delen(v.intersection(K)) if z.area > 1]
        w(F(7.4).difference(F(21)), -13.9, -.8); knip_rand(g, F(17.4), [(0, 0), (.4, 1.6), (2, 2), (3.6, 1.4), (3.9, -4), (6, -4.4), (13, -7.4), (13.4, -8)], -.8, K, HOUT, 9)
        w(F(30.4), -13.9, -10); q = F(30.8); kruis = unary_union([box(cx-5, 900, cx+5, 1090), box(a, cy-4.4, b, cy+4.4), Point(cx, cy).buffer(26, 18)])
        for z in delen(q.difference(kruis)): w(z.difference(z.buffer(-1.7, join_style=2)), -10, -6.6); w(z.buffer(-6.6, join_style=2), -10, -6)
        w(Point(cx, cy).buffer(6, 10), -10, -7); w(unary_union([rotate(VEEG([(cx-1.1, cy-5), (cx-2.6, cy-9), (cx-4.8, cy-12.4), (cx-3, cy-14.4), (cx, cy-16.4), (cx+3, cy-14.4), (cx+4.8, cy-12.4), (cx+2.6, cy-9), (cx+1.1, cy-5)]), 45*i, origin=(cx, cy)) for i in range(8)]), -10, -6)
        if L < cx-5 and cx+5 < R: g.knop(cx, cy, 4, [(0, 0), (.4, 1.6), (2, 2.4), (4, 2.6)], -7, HOUT, 1)
    balk_154(g, L, 962, [(9, 887.8), (14, 888.4), (14, 892), (9, 893.6), (6, 897.4), (5.4, 902), (3, 902.4), (2.6, 904)], -20); balk_154(g, L, 962, [(.6, 1068.8), (1, 1069), (1, 1078), (3, 1080.4), (6, 1085), (10, 1088), (10, 1119)], -18)
    snede_154(g, VEEG([(956.6, 887.8), (982, 887.8), (982, 897), (977, 902), (978, 960), (982, 1010), (976, 1076), (978, 1119), (959.6, 1119), (959.6, 1089), (957, 1086), (963, 1080), (965, 1078), (965, 1069), (966.6, 1064.6), (974, 1058), (974, 1049), (971, 1046), (971, 925), (974, 922), (974, 914), (966.6, 907), (962.6, 902), (962.6, 897.4), (956.6, 892.4)]), 14.4, 28)


def ster_154(x, y):
    """Een gesneden ster met vier bladpunten."""
    q = [(0, -4.4), (1.3, -5.4), (3.2, -8.4), (8, -10.6), (12, -14.8), (15, -16.4), (16.4, -15.2), (15.2, -12), (12.4, -9), (11, -4), (8.4, -1.8), (6, 0)]; return Polygon([(x+a, y+b) for a, b in q]+[(x+a, y-b) for a, b in q[-2::-1]]+[(x-a, y-b) for a, b in q[1:]]+[(x-a, y+b) for a, b in q[-2:0:-1]]).buffer(0)


def fig_7(g):
    # de doorsnede links
    snede_154(g, VEEG([(182, 1167.4), (198, 1167.4), (198, 1171.4), (216, 1171.4), (215.6, 1175), (210, 1178), (206.4, 1184), (203.4, 1187), (203.4, 1191), (198.4, 1193.4), (198.4, 1202), (166, 1202), (166, 1193.4), (177, 1189), (181, 1181)]), 14, 28); snede_154(g, box(176.6, 1202.2, 182, 1408), 14, 24)
    for a, b, f in ((1202.4, 1217.4, 0), (1269.4, 1283.6, 1), (1333.6, 1348.6, 1), (1399.4, 1407.8, 0)): m = (a+b)/2; [snede_154(g, VEEG(p), 14.4, 25) for p in ([(176.4, a), (173, a), (173, b), (176.4, b)], [(182.2, a), (189, a), (194.6, m-3), (194.6, m+3), (189, b), (182.2, b)])]
    snede_154(g, VEEG([(166, 1408.2), (194, 1408.2), (194, 1417), (198.4, 1418.4), (198.4, 1428), (186, 1428), (186, 1434), (177, 1434), (177, 1429), (166, 1429)]), 14, 28); snede_154(g, VEEG([(166, 1429.2), (176.8, 1429.2), (176.8, 1434.2), (186.2, 1434.2), (186.2, 1428.2), (199, 1428.2), (204, 1434), (204, 1456), (166, 1456)]), 13.9, 28); hout_150(g, box(166.4, 1202.4, 172.8, 1408), -14, -4); hout_150(g, box(182.4, 1202.4, 198.2, 1408), -14, -10); hout_150(g, box(172.9, 1202.4, 182.3, 1408), -14, -10.9); hout_150(g, box(194.8, 1202.4, 198.2, 1408), -9.9, 0)
    # het aanzicht
    x0, x1, y0, y1 = 222., 479.6, 1213., 1406.4; veld = box(x0, y0, x1, y1); N = [222, 286.4, 350.6, 414.6, 479]; M = [1212.6, 1277, 1341.4, 1406]; hout_150(g, box(x0, 1194, 500, 1426).difference(box(0, 1203, 489, 1416.4)), -20, 0); hout_150(g, box(x0, 1203, 489, 1416.4).difference(veld.buffer(.01)), -20, -2.4); hout_150(g, veld, -21, -16)
    C = [box(a+2, c+2, b-2, d-2).difference(unary_union([Point(x, y).buffer(12, 12) for x in (a, b) for y in (c, d)])) for a, b in zip(N, N[1:]) for c, d in zip(M, M[1:])]; hout_150(g, veld.difference(unary_union(C)), -15.9, -4)
    for c in C: rand_(g, gaaf_153(c.exterior, 8.4), [(0, -.4), (.9, -.6), (2.6, -4.6), (3.6, -4.8), (6.4, -9.6), (7.4, -9.8), (8.4, -12)], -4, 1, HOUT, 11.9)
    for a, b in zip(N, N[1:]):
        for c, d in zip(M, M[1:]): hout_150(g, ster_154((a+b)/2, (c+d)/2), -16, -12.6)
    for x in N:
        for y in M:
            if veld.buffer(-9).contains(Point(x, y)): g.knop(x, y, 7, [(0, 0), (.6, 1.6), (2, 2), (6.4, 2.4), (7, 2.4)], -4, HOUT, 1)
            else: [hout_150(g, z, -4, -2) for z in delen(Point(x, y).buffer(7, 12).intersection(veld)) if z.area > 6]
    balk_154(g, x0, 498, [(1, 1171), (18, 1171.4), (17.6, 1174.6), (12, 1177), (9, 1183), (6.4, 1186.4), (6.4, 1190.4), (2, 1193), (1, 1195)], -22); balk_154(g, x0, 498, [(.4, 1423.6), (2, 1427), (6, 1434), (6, 1456)], -20)


def fig_8(g):
    # de stijl met de gedraaide knop; de plaat geeft de helft rechts van de as
    c = 612.; P = lambda a, u, f: [(c-a, -16), (c-a, u-f), (c-a+f, u), (c+a-f, u), (c+a, u-f), (c+a, -16)]
    for y0, y1, a, f in ((1137, 1175.4, 25, 6), (1180.4, 1211.6, 27, 3), (1216.4, 1371, 25, 6), (1376, 1389, 27, 3)): staand_150(g, P(a, 16, f), y0, y1)
    for y0, y1 in ((1175.4, 1180.4), (1211.6, 1216.4), (1371, 1376)): staand_150(g, P(26, 16, 4.5), y0+.01, y1-.01)
    for y0, y1, a, u in ((1389.02, 1392, 29, 17.4), (1392.02, 1397, 30.4, 18.6), (1397.02, 1402, 35, 20.4), (1402.02, 1458, 39, 22)): hout_150(g, box(c-a, y0, c+a, y1), -18, u)
    g.knop(c, 1199.4, 18.2, [(0, 0), (.4, 3), (1.6, 3.8), (4.4, 3.4), (5.2, 6), (6.6, 7), (8.6, 6.4), (9.4, 8.6), (11, 10), (13, 9.4), (13.8, 11), (15, 12), (18.2, 12.6)], 16, HOUT, 2)
    # het aanzicht: handregel met rozetten
    L, R = 639.4, 979.; balk_154(g, L, R-3, [(6, 1174.6), (9, 1175.4), (9.6, 1177), (9, 1178.4), (11, 1179.4), (11, 1185.4), (6, 1187.6), (5, 1190.4), (5, 1193), (3, 1194), (3, 1205), (5, 1205.6), (5, 1208), (4, 1210), (.4, 1214.4)], -16); xs = [667, 700.6, 733.6, 765.6, 798, 830.6, 863, 895.6, 928, 960.6]
    for i, (a, b) in enumerate(zip([632, *xs], [*xs, 993])): hout_150(g, box(max(a, L), 1194.4, min(b, R-3), 1204.8).difference(unary_union([Point(x, 1199.4).buffer(8, 12) for x in (a, b)])), 3, 4.2)
    for x in xs: hout_150(g, Point(x, 1199.4).buffer(6.6, 12), 3, 4); bloem_154(g, x, 1199.4, 5.4, 8, 4, 5.4, .5)
    # het raam met de uitgezaagde planken
    knip = (600, 1200, R, 1400); hout_150(g, box(L, 1214, R, 1392).difference(box(655.4, 1228, 1100, 1374.6)), -14, 0); knip_rand(g, box(655.4, 1228, 1100, 1374.6), [(0, -2), (6.6, -2), (7, -1), (8.4, -.8), (10, -2.4), (10.6, -5), (13.4, -6.4), (14.4, -8)], 0, box(*knip), HOUT, 14)
    N = [685.2, 717.6, 750.4, 783, 815.6, 848, 880.6, 913, 946, 978.6]; gaten = []
    for x in N: gaten += [kruisgat_154(x, 1258, 7, 4.5, 2.5), ruitje_154(x, 1275.6, 4.6), spiegel_153(x, [(0, 1281.4), (1.6, 1283.4), (4.4, 1284.8), (8.6, 1283.8), (9.6, 1285.4), (10, 1291), (8.4, 1300), (4.2, 1313), (2.4, 1323), (3, 1330), (7.4, 1334.6), (6.6, 1336.4), (3.6, 1337), (1.4, 1339.4), (0, 1343)]), Point(x, 1351.2).buffer(4.6, 10)]
    planken_153(g, [(a, b, 0) for a, b in zip([669, *N], N)], 1241, 1361.6, gaten, -13, -7.4)
    balk_154(g, 641, R+1, [(.4, 1392), (2, 1393), (3, 1397), (5, 1398.4), (5, 1400), (8, 1402), (8, 1404.4)], -14); hout_150(g, VEEG([(651.2, 1404.4), (R+1, 1404.4), (R+1, 1428), (675, 1427), (674, 1423.4), (670, 1421), (665.4, 1422.4), (663, 1427), (664.4, 1430.6), (668.4, 1432), (670.4, 1434), (669.4, 1441), (663, 1448), (656.4, 1453.6), (654.4, 1458), (651.2, 1458)]), -14, 8)


@blad(B_154, 'Leuningen', (-26, 12), 1586)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8): f(g)
