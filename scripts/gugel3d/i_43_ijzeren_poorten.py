"""Plaat V.8: IJzeren poorten en deuren. Drie natuurstenen omlijstingen met een ijzeren deur, een grote boogdeur met een
rijk rooster, twee bovenlichten, vijf siervakken en een hek met een stijl. Het smeedwerk is uit de plaat zelf
nagetrokken; herhalingen en spiegelbeelden zijn daarbij gemiddeld."""
from i_42_binnenpuien import *

B_43 = '076L'


def leg_(q, vak, cellen):
    """Zet een vak op al zijn plaatsen: (dx, dy, om de staande as, om de liggende as)."""
    m = ((vak[0]+vak[2])/2, (vak[1]+vak[3])/2); return unary_union([translate(schaal(q, -1 if (*c, 0, 0)[2] else 1, -1 if (*c, 0, 0)[3] else 1, origin=m), c[0], c[1]).buffer(.03) for c in cellen])


def vlechtijzer(g, naam, vak, M=None, u=C, d=2.6, cellen=((0, 0),), om=False, op=False, leg=None, kern=1.9, bol_=2.5, bron=B_43, gat=None, **k):
    """Gesmede krullen uit de plaat: plat bandijzer op zijn kant, met de banden, bladen en krulpunten dikker. Gelijke vakken (`cellen`) worden eerst gemiddeld en daarna op `leg` gezet."""
    q = unary_union(lijnwerk(bron, naam, vak, **{'niveau': .52, 'dik': 0., 'klein': 1.5, **k}, cellen=cellen, om=om, op=op)); q = q if len(cellen) == 1 and leg is None else leg_(q.intersection(box(*vak)), vak, leg or cellen); q = q if M is None else q.intersection(M); q = q if gat is None else q.difference(gat)
    q = q.buffer(.25).buffer(-.5).buffer(.25); dik = unary_union([e for e in delen(q.buffer(-kern).buffer(kern*.95)) if e.area > 13]); knop_ = [(e.centroid, math.sqrt(e.area/math.pi)+bol_*.8) for e in delen(q.buffer(-bol_)) if e.area > .8]
    for e in delen(q): e.area > .8 and glad(g, lambda e=e: [plaatje(g, w, d, u) for w in stukken_(e.simplify(.05), 60)])
    for e in delen(dik): glad(g, lambda e=e: [plaatje(g, w, d+1, u) for w in stukken_(e.simplify(.05), 60)])
    for c, r in knop_: bol(g, round(c.x, 1), round(c.y, 1), min(r, 5), min(r, 5)*.9, hoog=1., uit=u+d/2+.45, mat=STAAL)


def kruis_(X, Y): return [(x, y, a, b) for x, a in X for y, b in Y]


def banden_(g, P, b=6.4, h=5, d=5.4, u=C):
    """Banden om het raam of een staaf, met een bolle kop; P = [(x, y), ...]."""
    for x, y in P: plaatje(g, box(x-b/2, y-h/2, x+b/2, y+h/2).buffer(-.9).buffer(.9, quad_segs=3), d, u); bol(g, x, y, b*.42, h*.42, hoog=1.2, uit=u+d/2-.1, mat=STAAL)


def raam_(g, x0, y0, x1, y1, b, d=4.4, u=C):
    """Een raam van vierkant ijzer."""
    glad(g, lambda: plaatje(g, box(x0, y0, x1, y1).difference(box(x0+b, y0+b, x1-b, y1-b)), d, u))


def lunet(g, naam, c, R, y, ro, b, vak, **k):
    """Een half rond bovenlicht: een ring met een dorpel en daarbinnen het krulwerk."""
    s = Point(c, y).buffer(R, quad_segs=40).intersection(box(c-R, 0, c+R, y)); r = Point(c, y).buffer(R-ro, quad_segs=40).intersection(box(c-R, 0, c+R, y-b)); glad(g, lambda: [plaatje(g, e, 5, C) for e in stukken_(s.difference(r), 60)]); vlechtijzer(g, naam, vak, r.buffer(.3), om=True, **k)


@van(STAAL)
def fig_5(g): lunet(g, 'f5', 208.8, 119.6, 864, 3.6, 3.6, (88, 742, 329.6, 865))


@van(STAAL)
def fig_6(g):
    lunet(g, 'f6', 857.4, 103.8, 865.6, 2.8, 3, (752.6, 758, 962.2, 867))


@van(STAAL)
def fig_7(g):
    raam_(g, 72.4, 936, 181.8, 1125, 3); I = box(75.4, 939, 178.8, 1122); vlechtijzer(g, 'f7', (72, 936, 182.2, 1125.2), I.buffer(.2), om=True)
    for x in (92.3, 127.6, 162.5): spijl(g, x, 939, 1122, 2.2, 3.4)


@van(STAAL)
def fig_8(g):
    plaatje(g, Polygon([(210.4, 954), (214.4, 954), (214.4, 1121.4), (320.6, 1121.4), (320.6, 963), (324, 963), (324, 1125.4), (210.4, 1125.4)]), 4.4); vlechtijzer(g, 'f8', (214, 951, 241, 1122.4), box(214.2, 951, 320.8, 1121.6), cellen=kruis_(((0, 0), (27, 1), (53, 0), (80, 1)), ((0, 0),)))
    for x in (241, 267.6, 294): spijl(g, x, 951 if x == 267.6 else 968, 1121.4, 2, 3.4)


@van(STAAL)
def fig_9(g):
    raam_(g, 793.4, 909.4, 922.6, 1168.2, 3.2); M = unary_union([box(a, b, c, d) for a, c in ((796.4, 856.2), (859.8, 919.8)) for b, d in ((912.4, 1037.6), (1040.6, 1165.2))])
    vlechtijzer(g, 'f9', (789, 905, 825.4, 974.6), M, cellen=kruis_(((0, 0), (36.4, 1), (65.2, 0), (101.6, 1)), ((0, 0), (69.6, 1), (128.4, 0), (198, 1)))); plaatje(g, (796, 1037.4, 920, 1040.8), 4)
    for x, w in ((825.4, 2.8), (858, 3.8), (890.6, 2.8)): spijl(g, x, 912, 1166, w, 4)
    banden_(g, [(x, y) for x in (810, 842, 873.4, 905.4) for y in (911, 1039, 1166.6)], 5.4, 6.4); banden_(g, [(x, y) for x in (795, 858, 921) for y in (925.4, 975, 1026.8, 1054, 1103.4, 1154.6)], 8, 6.4); banden_(g, [(x, y) for x in (825.4, 890.6) for y in (930.4, 1019, 1059.4, 1148)], 9, 6)


@van(STAAL)
def fig_10(g):
    raam_(g, 57.4, 1196.6, 166.6, 1414.4, 3.4); vlechtijzer(g, 'f10', (57, 1196, 84.6, 1305.4), box(60.6, 1199.8, 163.4, 1411.2), cellen=kruis_(((0, 0), (27.6, 1), (54.4, 0), (82, 1)), ((0, 0), (109.4, 1))))
    for x in (84.6, 111.8, 139): spijl(g, x, 1200, 1411, 2.6, 4)
    banden_(g, [(x, y) for x in (84.6, 139) for y in (1212, 1253, 1305.4, 1358, 1398.8)], 8, 5); banden_(g, [(111.8, y) for y in (1208.6, 1252.6, 1284, 1327, 1358.6, 1402.4)], 7, 5)


@van(STAAL)
def fig_11(g):
    raam_(g, 172.6, 1227.4, 346.6, 1414, 3.8); M = unary_union([box(a, b, c, d) for a, c in ((176.2, 258.4), (260.8, 343)) for b, d in ((1231, 1317.8), (1321.8, 1410.4))]); vlechtijzer(g, 'f11', (173, 1228, 217, 1274.4), M, cellen=kruis_(((0, 0), (44, 1), (86, 0), (130, 1)), ((0, 0), (46.4, 1), (91.2, 0), (137.6, 1)))); plaatje(g, (176, 1317.6, 343, 1322), 4); spijl(g, 259.6, 1231, 1410, 3, 4)
    banden_(g, [(x, y) for x in (197, 237.6, 283, 323) for y in (1229.4, 1319.8, 1412)], 7, 5.6); banden_(g, [(x, y) for x in (174.6, 259.6, 344.6) for y in (1274.4, 1365.8)], 6.4, 8); banden_(g, [(x, y) for x in (217, 303) for y in (1246.8, 1303, 1337.6, 1394.6)], 8, 4.6)


STIJL_12 = [(.6, 1069.6), [(2, 1070.4), (2.7, 1072.4), (2, 1074.4)], (1.4, 1075.8), (2, 1076.6), [(3.4, 1077.6), (5.6, 1079)], (5.6, 1079.8), [(5, 1080.6), (4, 1084), (2.6, 1085.8)], (4.8, 1086.8), (4.8, 1088), (2.2, 1089.2), (2.8, 1131), (3.2, 1146), (4.8, 1147.2), (5, 1148.6), [(9, 1149.2), (12, 1150.8), (12.4, 1152.4)], (11, 1153), [(7.6, 1154.6), (5.4, 1157), (4.6, 1158.6)], (5.6, 1159.6), (5.6, 1161.4), (4, 1162.4), [(4.4, 1163), (7, 1165.4), (8.2, 1167.6), (7.4, 1169.2)], (5, 1170), (5, 1181.4), (7.6, 1182.2), (7.6, 1184), (6.2, 1184.6), (6.2, 1189), (7.6, 1189.6), (7.6, 1191.4), (5, 1192.2), (5, 1201), (7.4, 1201.6), (7.4, 1206.8), (5, 1207.6), (5, 1209), (6, 1209.4), (6, 1211), [(5.8, 1211.4), (7.6, 1215), (7.4, 1219), (5, 1221.6)], (6, 1222.4), (6, 1223.8), [(7, 1225), (7.6, 1228), (6.4, 1231.6), (5, 1232.6)], (6, 1233.4), (6, 1234.8), (5, 1235.4), (6.4, 1236.2), (6.4, 1241), (5, 1241.8), (5, 1373.4), (6.6, 1374.2), (6.6, 1379.4), (5, 1380.2), [(5.8, 1381), (7.6, 1384.6), (7.4, 1389), (5, 1392)], (6, 1392.8), (6, 1394), [(6.8, 1395), (7.6, 1398.6), (6.6, 1402.6), (5, 1404.6)], (6, 1405.4), (6, 1407), (5, 1407.8), (6.6, 1409.4), (6.6, 1414.6), (5, 1415.4), (5, 1431)]


@van(STAAL)
def fig_12(g):
    # het raam: staande en liggende staven, de lijst van het middenvak met klinknagels
    X = ((715, 719.2, 1191), (720, 724.2, 1132), (756.4, 760.6, 1196), (936, 940.2, 1196), (971.6, 976, 1158)); [plaatje(g, (a, y, b, 1417), 4.4) for a, b, y in X]; [plaatje(g, (a, y0, b, y1), 4.2) for y0, y1 in ((1202, 1206.2), (1236.2, 1240.4), (1375, 1379.2), (1411, 1415.2)) for a, b in ((724.2, 756.4), (760.6, 936), (940.2, 971.6), (976, 984))]
    q = (760.6, 1240.4, 936, 1375); rand_(g, q, [(0, C-2), (0, C+1.4), (1.4, C+2), (2.6, C+.8), (7.4, C+.8), (7.8, C+2), (9.6, C+2), (10, C+.2), (11.4, C), (11.4, C-2)], 0, 1, STAAL, 2-C)
    for x in range(8): [nop(g, 773+21.6*x, y, 1.3, C+.8, STAAL) for y in (1245.4, 1370)]
    for y in range(6): [nop(g, x, 1255.6+20.6*y, 1.3, C+.8, STAAL) for x in (765.8, 930.8)]
    # het krulwerk: vierpassen op de hoeken, golfranden en het middenstuk
    H = ((0, 0), (216.6, .6), (.6, 171.6), (216.6, 172)); V = lambda X, Y: unary_union([box(a, c_, b, d) for a, b in X for c_, d in Y]); R = ((1206, 1236.4), (1379, 1411.2)); Z = ((724, 756.6), (940, 971.8)); vlechtijzer(g, 'f12_vierpas', (724, 1205.4, 758, 1237), V(Z, R), cellen=H, om=True, op=True, leg=[(*h, 0, 0) for h in H])
    vlechtijzer(g, 'f12_rand', (760, 1205.6, 937, 1236.6), V(((760.4, 936.2),), R), cellen=((0, 0), (0, 173.4)), om=True, op=True, leg=((0, 0), (0, 173.4))); vlechtijzer(g, 'f12_zijde', (723.8, 1240, 757, 1375.4), V(Z, ((1240.2, 1375.2),)), cellen=((0, 0), (216, .6)), om=True, op=True, leg=((0, 0), (216, .4)))
    c, m = 848.8, 1306.6; vlechtijzer(g, 'f12_midden', (770.6, 1248.6, 927, 1364.6), box(771.6, 1249.6, 926, 1363.6).difference(Point(c, m).buffer(10)), om=True, op=True, kern=2.2, bol_=2.9); plaatje(g, Point(c, m).buffer(13.4), 4); bloemknop(g, c, m, 15, 8, C+2, 1); bloemknop(g, c, m, 8, 6, C+4.4)
    # de kleine pieken met twee krullen, boven en onder
    b = [0, 41.2, 78, 114.6, 152.4]; vlechtijzer(g, 'f12_piek', (757.6, 1183, 783, 1202.4), unary_union([box(761.4+d, 1180, 779.2+d, 1202.6) for d in b]), cellen=[(d, 0) for d in b], om=True, leg=[(d, 0) for d in b]); [gedraaid(g, 770.3+d, C, [(.3, 1184), (1.3, 1200), (1.3, 1203)], None, 0, STAAL) for d in b]
    b = [-29.8, 0, 41.2, 77.4, 114.6, 153, 186.4]; vlechtijzer(g, 'f12_punt', (757.6, 1414.8, 784, 1429.4), unary_union([box(761.4+d, 1414.6, 780.2+d, 1500) for d in b]), cellen=[(d, 0) for d in b], om=True, leg=[(d, 0) for d in b]); [gedraaid(g, 770.8+d, C, [(1.3, 1414), (1.3, 1417), (.3, 1428.6)], None, 0, STAAL) for d in b]
    # de grote krullen boven de zijvakken en de punt op de middenstaaf
    vlechtijzer(g, 'f12_krul', (724.4, 1147, 763, 1203), None, cellen=((0, 0), (210.8, 0, 1)), leg=((0, 0), (210.8, 0, 1)), kern=2.6, bol_=3, d=3.4); gedraaid(g, 722, C, [(1.5, 1131.4), (2.1, 1134), (2.1, 1140)], None, 0, STAAL); kogel(g, 722, 1129.8, 2.5); banden_(g, [(722, 1160.4), (973.8, 1160.4), (722, 1188), (973.8, 1188)], 6, 5)
    banden_(g, [(x, y) for x in (722, 758.4, 938.2, 973.8) for y in (1221.6, 1393)]+[(x, y) for x in (722, 758.4, 938.2, 973.8) for y in (1247.6, 1289.8, 1325.4, 1366)], 6.6, 5)
    # de stijl waar het hek aan hangt, met het anker naar de muur
    p = 988; gedraaid(g, p, C, STIJL_12, None, 0, STAAL)
    mantel(g, p, C, [(7, 1130.4), [(6.2, 1133), (7, 1138), (6.4, 1142)], (4.6, 1146.8)], 1130.4, 1146.6, lambda k: [k.blad([(p+i*5.4, 1147), (p+i*5.4, 1130)], 5, 1.8, .3, .5, .6) for i in range(-6, 7)], 4, .5, 0, STAAL)
    for y0, y1 in ((1209.6, 1221.6), (1223, 1233), (1380.6, 1392), (1394, 1405)): mantel(g, p, C, [(6.4, y0+1), [(6.8, y0+2), (7.6, (y0+y1)/2), (6.8, y1-2)], (6.4, y1-1)], y0+1, y1-1, lambda k, a=y0, b=y1: [k.blad([(p+i*8, b-1), (p+i*8, a+1)], 5.6, 1.6, .2, .5, .5) for i in range(-4, 5)], 4, .6, 0, STAAL)
    plaatje(g, [(995, 1184), (999, 1182.4), (1000.4, 1179), (999.6, 1175), (1001, 1171.4), (1003.6, 1170.6), (1003.6, 1181), (1008, 1181), (1008, 1192.4), (1003.6, 1192.4), (1003.6, 1202), (1001, 1201.4), (999.6, 1198), (1000.4, 1194), (999, 1191), (995, 1189.4)], 3); plaatje(g, (1005, 1170.6, 1008, 1202), 9); bol(g, 998, 1186.7, 2.4, 2.4, hoog=1.8, uit=C+1.4, mat=STAAL)


def hart_1(c, y0, y1, b):
    """De omtrek van een hartvormig schild: boven twee bollingen, onder een punt."""
    h = y1-y0; r = vloei([(c, y0+h*.14), (c+b*.3, y0+h*.01), (c+b*.7, y0+h*.07), (c+b*.97, y0+h*.3), (c+b*.93, y0+h*.53), (c+b*.62, y0+h*.78), (c+b*.25, y0+h*.945), (c, y1)], 6); return Polygon([*r, *[(2*c-x, y) for x, y in r[::-1]]]).buffer(0)


@van(STAAL)
def ijzer_1(g):
    c, U = 195.5, -12; L = [(0, 0, 0, 0), (65.4, 0, 1, 0)]
    vlechtijzer(g, 'f1_boven', (129, 399.6, 195.5, 478.6), box(130, 400, 261.2, 478), U, 2, leg=L, niveau=.6, kern=1.9, bol_=2.7, gat=Point(c, 441).buffer(28.6)); vlechtijzer(g, 'f1_rond', (166, 411, 195.6, 471), Point(c, 441).buffer(28.8), U, 2.4, leg=[(0, 0, 0, 0), (29.6, 0, 1, 0)], niveau=.76, dik=.15, kern=9, bol_=9)
    for a, b, d in ((139, 2.4, 3.4), (252, 2.4, 3.4)): plaatje(g, (a-b/2, 400, a+b/2, 478.4), d, U)
    plaatje(g, (130, 409.6, 261.4, 411.8), 3.4, U); [plaatje(g, q, 4.4, U) for q in ((128.6, 398.6, 130.8, 680), (260.2, 398.6, 262.4, 680), (130.8, 398.6, 260.2, 400.8))]; ring(g, c, 441, 28.4, 30.8, 3.6, U)
    # de tussenregel en de twee vleugels
    regel_(g, 128.6, 262.4, U, 2, [(0, 478.4), (1.4, 478.4), (1.4, 480), (2.6, 480.8), (2.6, 483), (1.4, 483.6), (1.4, 485.2), (0, 485.2)], 0, STAAL)
    vlechtijzer(g, 'f1_vleugel', (130, 485, 192.6, 660), box(130, 485.2, 261.2, 660), U, 2, om=True, leg=[(0, 0, 0, 0), (68.6, 0, 1, 0)], niveau=.62, kern=1.9, bol_=2.7)
    for x in (139, 183, 208, 252): plaatje(g, (x-1.1, 485.2, x+1.1, 660), 3.4, U)
    for a, b in ((130.8, 192.6), (198.4, 260.2)):
        for y0, y1 in ((495.4, 497.2), (583.2, 585), (594, 596), (648.6, 650.4), (658.8, 661.2)): plaatje(g, (a, y0, b, y1), 3.4, U)
    plaatje(g, (192.4, 485.2, 194.8, 680), 4.6, U); plaatje(g, (196.2, 485.2, 198.6, 680), 4.6, U); plaatje(g, (193.4, 485.2, 197.6, 680), 1.6, U+3)
    # de geperforeerde schopplaat
    gat = unary_union(lijnwerk(B_43, 'f1_plaat', (133.8, 661.4, 142.4, 678.2), .5, .4, 0., .06, .1, cellen=[(8.46*k, 0) for k in range(7)])); gat = unary_union([translate(gat, 8.46*k-d, 0) for d in (0,) for k in range(-1, 7)]).intersection(box(131.4, 661.8, 192, 677.8)); s = box(130.8, 661, 192.6, 680).difference(gat.buffer(-.1))
    for q in (s, schaal(s, -1, 1, origin=(c, 0))): [glad(g, lambda e=e: [plaatje(g, w, 1.4, U) for w in stukken_(e.simplify(.04), 60)]) for e in delen(q) if e.area > .6]


def fig_1(g):
    c = 195.2; x0, x1, y0 = 86, 304.4, 361; O = box(128.5, 400, 261.9, 660); r = lambda d: box(98.5+d, 370+d, 291.9-d, 700); onder = box(0, 0, 400, 660)
    # het vlak met verdiepte stroken, en daarbinnen de lijst die naar de deur toe steeds dieper ligt
    s = [box(a, 366, b, 656) for a, b in ((90.6, 97.4), (293, 299.8))]; g.vlak(box(x0, y0, x1, 660).difference(r(0)).difference(unary_union(s)), 0, 14); [inzet(g, q, 0, [(0, 0), (.9, -.2), (1.4, -1.6)], -1.8, N) for q in s]
    weg = lambda d, y=660: [(291.9-d, y), (291.9-d, 370+d), (98.5+d, 370+d), (98.5+d, y)]
    g.lijst(weg(0), [(0, 1.6), (1.4, 1.6), (1.9, .8), (2.8, -.6), (3.8, -1.2), (4, -.6), (4.9, -.6), (5, -1.4), (6.4, -2.8), (8.4, -3.4)], 0, 0, N, 14)
    lus = lambda a, b, y: r(a).difference(r(b)).intersection(box(0, 0, 400, y)); terug = lambda a, y, z: [box(98.5+a, y, 128.5, z), box(261.9, y, 291.9-a, z)]
    g.vlak(unary_union([r(8.4).difference(r(12.6)).intersection(onder)]), -5.4, 14); g.vlak(unary_union([lus(12.6, 19.4, 660), *terug(12.6, 655, 660), box(98.5+8.4, 655, 128.5, 660), box(261.9, 655, 291.9-8.4, 660)]).buffer(0), -3, 14)
    g.vlak(unary_union([lus(19.4, 25.6, 660)]).buffer(0), -4.6, 14); g.vlak(unary_union([lus(25.6, 28, 660)]), -6, 14); g.lijst(weg(28), [(0, -6), (.5, -5.6), (1.2, -6), (1.7, -7.4), (2, -9.4), (2, -16)], 0, 0, N, 22)
    for a, b, z in ((12.6, 28, 3), ): [g.vlak(e, -z, 2) for e in terug(a+6.8, 642.4, 651)]
    for x, a in ((98.5+10.5, 1), (291.9-10.5, -1)): parels(g, [(x, 650), (x, 381.6)], 4.9, 1.15, -5.4, .3)
    parels(g, [(111.4, 380.5), (279, 380.5)], 4.9, 1.15, -5.4, .3)
    # de plinten en de drempel
    for a, b, d in ((86, 128.5, 102.5), (261.9, 304.4, 290)): g.vlak((a, 660, b, 681), 1.6, 14); voeglijn(g, (d, 660.4), (d, 680.6), 1.6, .5)
    plan(g, [(84.5, -5), (308, -5), (308, 20), (84.5, 20)], 690, 680); plan(g, [(62, -16), (330, -16), (330, 22), (62, 22)], 692, 690, GROND)
    # architraaf, fries met een verdiept veld en de kroonlijst
    kap_(g, x0, x1, 361, 'r1.4+1.8 k1.2+.6 r1.2+.2', 0, 14); v = box(94, 335, 298, 351); g.vlak(box(85.6, 328, 304.8, 357.2).difference(v), .4, 14); inzet(g, v, .4, [(0, .4), (.7, .2), (1.2, -1)], -1.4, N)
    kap_(g, 85.6, 304.8, 328.4, 'r1.4+1.6 r1.4+.6 r5.6+1.4 r1.2+1.4 h1.2+1 r1+.4 r5.6+.8 r1.2+11.6 r4.4+1 h1.4+.9 z4.8+6.2 r2+1.2', .4, 14)
    n = 52; w = 214.4/n; eieren(g, [88+w*(k+.5) for k in range(n)], 319.6, 325.4, w, 3, 1.5)
    n = 13; w = 17.35; [g.vlak((c-6*w+k*w-5.4, 308.2, c-6*w+k*w+5.4, 313.8), 18.4, -4) for k in range(n)]
    # het hartvormige schild op de sluitsteen
    H = hart_1(c, 355, 399, 19.4); g.vlak(H, 7, 20); rand_(g, H, [(0, 7), (.4, 8.6), (1.2, 9.4), (2, 9.2), (2.6, 8.2), (3.2, 8), (3.6, 7)], 0, 1, N, -4)
    def loof(k):
        loof_(k, H.buffer(-4), top=.5, basis=.5); k.streng([(c, 394), (c, 374)], 1.6, 2.4, .5, .6); k.blad([(c, 380), (c, 367)], 5, 2.8, .5, .6, .5)
        for s in (1, -1):
            for w, b in (([(0, 392), (4, 389), (8, 383)], 3.4), ([(0, 387), (5, 384), (11, 376)], 3.8), ([(0, 381), (5, 377), (9, 369.6)], 3.8)): k.blad([(c+s*x, y) for x, y in w], b, 2.6, .5, .6, .5)
    veld(g, (c-20, 356, c+20, 400), 7, loof, .4); [krul(g, c+s*8, 363.4, 5.4, s, 90, 1.6, .24, [(c+s*1, 360.6)], 8.2, N) for s in (1, -1)]
    bloemblad(g, c, 362, 13, 9, 0, 3.4, 8.4); [bloemblad(g, c, 362, 10, 5, s*48, 2.6, 8.2) for s in (1, -1)]; bol(g, c, 361.6, 2.4, 2.4, hoog=2.6, uit=9)
    ijzer_1(g)


@van(STAAL)
def ijzer_2(g):
    c, U = 531.9, -6; vlechtijzer(g, 'f2_hek', (469, 456, 594.8, 670), None, U, 2, om=True, niveau=.6, kern=1.9, bol_=2.6)
    for s in (1, -1):
        for d, y0, w in ((61.2, 525, 2.4), (47.6, 521, 2.6), (31.4, 527, 2), (14.8, 527, 2.6), (1.9, 500, 1.9)): x = c-s*d; plaatje(g, (x-w/2, y0, x+w/2, 674 if d < 2 else 659), 3.6, U)
        a, b = sorted((c-s*62.2, c-s*1.2)); [plaatje(g, (a, y-1, b, y+1), 3.4, U) for y in (527.6, 541.6, 566.4, 619.4, 645.6, 658.4)]
        m = c-s*31.2; V = lambda q: [(m+x*q, 593+y*q*1.07) for x, y in [(math.sin(math.radians(k))*14.6, -math.cos(math.radians(k))*14.6) for k in range(0, 360, 10)]]; glad(g, lambda: rand_(g, Polygon(V(1)), [(0, U-1), (0, U+1.8), (.8, U+2.8), (1.6, U+2.4), (2.4, U+1.2), (3.4, U+1.6), (4, U+.6), (4, U-1)], 0, 1, STAAL, 1.6-U)); bol(g, m, 592.4, 5, 9.4, hoog=2.4, uit=U+.4, mat=STAAL)
        for x in (c-s*18.4, ): rozet_(g, x+s*4, 517.6, 6, 8, 2, U+1.4)
        for x, y in ((c-s*54.4, 534.6), (c-s*8.4, 534.6), (c-s*54.4, 652), (c-s*8.4, 652)): rozet_(g, x, y, 5.2, 8, 1.6, U+1.2)
    plaatje(g, (c-.9, 498, c+.9, 674), 2, U+2)


def fig_2(g):
    c = 531.8; X = (c-93, c+93); A = 14; O = Polygon([(466, 386), (599.6, 386), (599.6, 645), (595.8, 649), (595.8, 690), (469.8, 690), (469.8, 649), (466, 645)])
    # de muur met een schuine kant langs de opening
    g.vlak(box(428, 349, 635.6, 690).difference(O), 0, 16); g.lijst([(599.6, 645.4), (599.6, 386), (466, 386), (466, 645.4)], [(0, 0), (3.8, -3.8), (3.8, -14), (0, -14)], 0, 0, N, 16); [g.vlak(Polygon([(a, 645), (b, 645), (b, 649)]), -1.6, 16) for a, b in ((466, 469.8), (599.6, 595.8))]
    # hoofdgestel: boven de zuilen naar voren, met een doorlopende kroonlijst en een segmentfronton
    P = [(9, 309), (9, 310.4), [(8.6, 311.4), (6.4, 312.6), (4.6, 313.6)], (3.8, 313.8), (3.8, 315.2), [(3, 316.6), (1.2, 318.6)], (0, 319.4), (0, 333.4), (1.4, 333.8), ('t', 334.4, 338, 1.9), (1.4, 338.6), [(1, 340), (.3, 341.4)], (0, 341.6), (0, 349)]
    for x in X: omtrek(g, x-11.8, x+11.8, -A-11.4, 14, P)
    omtrek(g, X[0]+11.8, X[1]-11.8, -4, 14, P, 0, 0); omtrek(g, X[0]-11.8, X[1]+11.8, -A-11.4, 14, [(15, 298.6), (15, 299.6), [(14.4, 301.6), (12, 303.6), (11.2, 304.6)], (10.4, 304.8), (10.4, 309.2)])
    F = A+11.4; g.lijst(cirkelboog(c, 431, 177, 131.2, 48.8, stap=2), [(0, F-6), (0, F+11), (.8, F+11), (1.6, F+11.2), (3.4, F+12), (5, F+14), (6.6, F+16), (7.6, F+16.6), (8, F+16.8), (8, F+17.8), (12, F+17.8), (12, F-6)], 0, 0, N, 12-F)
    boogfronton(g, c, 177.2, 299, 431, [(0, 3.2, F+10.4), (3.2, 6.6, F+9.2), (6.6, 12.4, F+7.6), (12.4, 17.4, F+3.6), (17.4, 21.4, F+1.6), (21.4, 23.6, F+.2)], F-2)
    # sluitstenen en waterlijst
    wigsteen(g, (517.6, 549.6), (523, 545), [(7, 349.4), (7, 391.6)]); wigsteen(g, (496.6, 516), (505.4, 521.4), [(4.4, 358.4), (4.4, 391.6)]); wigsteen(g, (551.2, 570.6), (546.2, 562.2), [(4.4, 358.4), (4.4, 391.6)])
    for a, b in ((455, 499.6), (567.6, 608)): balk(g, a, b, [(0, 366), (2, 366.2), (3, 367), (3.2, 368.2), (2.6, 369.4), (1.4, 370), (1.4, 371.4), (0, 371.8), (-10, 371.8), (-10, 366)])
    # zuilen met banden, op een voetstuk
    for x in X:
        doos(g, x-16.4, x+16.4, -A-16.4, -A+16.4, 351.8, 'r2.4+2', N); gedraaid(g, x, A, [(16.6, 351.8), (16.6, 352.6), [(16, 353.8), (14.8, 356)], (14.6, 356.6), [(14.2, 358), (13, 359.4)], (12.4, 359.8), (12.4, 361), [(12.1, 362), (12.1, 365.4)], (13.4, 365.8), [(15, 366.6), (15.5, 367.6), (15, 368.8)], (13.6, 369.4), (13.6, 370.8), [(12.4, 372), (12.6, 420), (13.1, 480), (13.4, 526)], (13.6, 529), [(14.6, 529.6), (15, 530.8), (14.4, 532)], (14, 532.6), [(14.6, 534), (16.6, 535.8)], (18, 536.4), (18, 537.8), (15.4, 538.6), (14.2, 540.4), (14, 541), (14, 565.6), (14.8, 566), [(15.6, 566.8), (16, 568.2), (15.6, 569.6)], (14.8, 570.2), (14.8, 571.2), [(15.8, 571.8), (16.6, 573), (15.8, 574.4)]])
        omtrek(g, x-18, x+18, -A-18, 14, [[(-2.6, 574.2), (-1, 576), (-.4, 577.6)], (0, 578), (0, 584), (4.8, 584.2), (4.8, 586.4), [(4.4, 587.6), (2.6, 590)], (2, 590.6), (2, 592), [(1.2, 593), (1, 595.4)], (.6, 596.4), (0, 597), (0, 645.6), (.6, 646), [(1, 647.6), (2.6, 650.6)], (3.4, 651), (3.4, 653), (4, 653.4), (4, 690)])
    # stoep met een trede
    plan(g, [(469.8, -2), (595.8, -2), (595.8, 16), (469.8, 16)], 690, 678); plan(g, [(469.8, 1), (595.8, 1), (595.8, 16), (469.8, 16)], 678, 674.4); plan(g, [(412, -50), (656, -50), (656, 18), (412, 18)], 692, 690, GROND); ijzer_2(g)


def ring_3(d, y=700, y0=0):
    """De boogvormige opening van figuur 3, d buiten de binnenkant van het ijzeren raam."""
    c, m = 857.6, 435; return unary_union([Point(c, m).buffer(67.8+d, quad_segs=40).intersection(box(0, y0, 2e3, m)), box(c-67.8-d, m-.1, c+67.8+d, y)]).buffer(0)


@van(STAAL)
def ijzer_3(g):
    c, U = 857.6, -5; q = ring_3(3.2, 689).difference(ring_3(0)); glad(g, lambda: [plaatje(g, w, 5, U) for w in stukken_(q, 80)])
    M = ring_3(.4, 624); zij = [box(700, 435, 817.4, 624), box(898, 435, 990, 624)]; vlechtijzer(g, 'f3_boog', (786, 362, 929.2, 436), M.intersection(box(0, 0, 2e3, 435)), U, 2, cellen=((0, 0, 0), (0, -.8, 1)), leg=((0, 0),), niveau=.6, kern=1.9, bol_=2.7)
    vlechtijzer(g, 'f3_midden', (816.6, 434, 898.6, 624), M.intersection(box(817, 434.6, 898.2, 624)), U, 2, cellen=((0, 0, 0), (0, -.6, 1)), leg=((0, 0),), niveau=.6, kern=1.9, bol_=2.6); vlechtijzer(g, 'f3_zij', (788.8, 434, 816.8, 624), M.intersection(unary_union(zij)), U, 2, om=True, leg=[(0, 0), (109.6, -.6)], niveau=.6, kern=1.9, bol_=2.6)
    for x in (802.8, 912.4): [plaatje(g, (x+d-.8, a, x+d+.8, b), 2, U) for d in (-5.6, 5.6) for a, b in ((531, 556), (577, 600))]; [gedraaid(g, x, U, P, None, 0, STAAL) for P in ([(1, 530), (1, 536), [(1.6, 537), (3.4, 541), (1.2, 542)], (1, 542.6), [(2, 543.6), (2.2, 544.8), (.3, 546.4)]], [(.3, 588.6), [(2, 590), (2.2, 591.4), (1, 592.6)], (1.2, 593.2), [(3.2, 594), (1.8, 597.4)], (1, 598), (1, 604)])]
    for y, h in ((434.8, 2.4), (470.4, 2.2), (506, 2.4), (623, 2.4)): plaatje(g, (c-67.8, y-h/2, c+67.8, y+h/2), 3.6, U)
    for x in (817.6, 897.6): plaatje(g, (x-1.4, 435, x+1.4, 689), 4, U)
    for x in range(7): plaatje(g, (c-30+10*x-1.1, 522, c-30+10*x+1.1, 608), 3, U)
    # de klemmen aan de steen
    K = [(806.4, 380.4, 133), (857.6*2-806.4, 380.4, 47), *[(x, y, 0) for x in (783, 932.2) for y in (441, 530, 635.6)]]
    for x, y, a in K:
        e = Polygon([(6*q/8-6, -7.4+3*math.sin(math.pi*q/16)) for q in range(17)]+[(6-6*q/8, 7.4-3*math.sin(math.pi*q/16)) for q in range(17)]); plaatje(g, [(x+p*math.cos(math.radians(a))+q*math.sin(math.radians(a)), y-p*math.sin(math.radians(a))+q*math.cos(math.radians(a))) for p, q in e.exterior.coords], 6, U+3); bol(g, x, y, 1.6, 1.6, hoog=1.2, uit=U+5.8, mat=STAAL)
    # onder: drie vakken met een vlechtwerk van platte staven
    for a, b in ((789.8, 816.2), (819, 896.2), (899, 925.4)):
        q = box(a, 624, b, 689); w = box(a+2.6, 627, b-2.6, 684.6); glad(g, lambda: [plaatje(g, e, 3.4, U) for e in stukken_(q.difference(w))])
        for s in (1, -1):
            for k in range(-12, 12):
                m = (a+b)/2+(k+.5)*18.8; e = LineString([(m-s*24, 692), (m+s*24, 620)]).buffer(1.8, cap_style=2).intersection(w.buffer(.6, join_style=2)); [plaatje(g, r, 1.4, U+s*.75) for r in delen(e) if r.area > 1]


def krulstuk_3(g, s):
    """Een helft van het gebroken fronton: drie banden die in een voluut oprollen, met een schelp eronder."""
    m = 857.6; X = lambda P: [(2*m-x if s > 0 else x, y) for x, y in P]; B = lambda P, w, u, r: krulband(g, vloei(X(P), 6), [w[min(int(k/6), len(w)-1)] for k in range(len(vloei(P, 6)))], u, u+8, r)
    om_ = [(821, 254), (800, 254.4), (780, 257.6), (765, 265), (753, 278), (747.8, 292), (748.4, 306), (754, 316), (766, 321.4), (778, 319), (784.6, 309), (783, 303.4), (815, 303.4), (808, 294), (803.4, 285), (804, 275), (813, 270)]; g.vlak(Polygon(X(om_)).buffer(-1.2), 3, 10)
    B([(819, 259), (800, 259.8), (780, 263), (765.4, 271), (755.4, 284.6), (752.2, 298), (755.2, 310), (765.6, 318), (775.6, 315.8), (781, 308), (779.4, 300.4), (772.4, 296.8), (765.6, 300.2), (764.4, 306.2), (768, 310.4), (773, 308.4), (773.6, 304)], [8.6, 8.8, 8.8, 9, 9, 8.6, 8, 7.4, 7, 6.6, 6, 5.6, 5, 4.4, 4, 3.4, 2.8], 14, 1.2)
    B([(814, 267.2), (797, 267.6), (781, 271.8), (768.6, 280.4), (761, 292.4), (759, 303), (762.4, 311)], [7, 7, 7, 6.8, 6.2, 5, 3.4], 11, .9); B([(809, 273), (794, 272.8), (780.4, 277.6), (771.2, 285.4), (766.4, 294.4)], [3.6, 3.6, 3.6, 3.4, 3], 8, .7); bol(g, *X([(770.6, 304.4)])[0], 2.4, 2.4, hoog=2, uit=13.4)
    for P, r in (([(774.4, 290), (782, 294.6), (791, 301)], 2.2), ([(781, 285.6), (789, 292.4), (800, 301.4)], 2.5), ([(788, 282.6), (794.6, 290.6), (805, 301)], 2.6), ([(795.4, 280.4), (799.4, 289), (808.4, 300.4)], 2.7), ([(802, 277), (803.8, 287), (811.4, 298.6)], 1.7)): steel(g, vloei(X(P), 6), r, .8, 3, 1.1, N); bol(g, *X(P[:1])[0], r, r, hoog=r*1.2, uit=3)
    x, y = X([(813.6, 299)])[0]; [g.vlak((x-1.4+d-.9, 295.4+abs(d)*.2, x-1.4+d+.9, 303), 8, 4) for d in (-2.2, 0, 2.2, 4.2)]


def fig_3(g):
    c = 857.6; O = ring_3(3.2, 700); half = lambda P: [*P, *[(2*c-x, y) for x, y in P[::-1]]]
    # het vlak met oren, omlijst, en de boog met een kraal
    rand = [(787, 656), (762, 656), (762, 401), (752.6, 401), (752.6, 355), (777.8, 355), (777.8, 329)]; V = Polygon(half(rand)).buffer(0); g.vlak(V.difference(ring_3(12.6, 641.4)).difference(box(786.4, 641, 928.8, 700)), 0, 14); g.vlak(ring_3(12.8, 641.6).union(box(786.4, 641.2, 928.8, 660)).difference(O), -2.4, 14)
    g.lijst(half(rand)[::-1], [(0, 3.6), (1.8, 3.6), (2.2, 2.8), (2.6, 2), (3.4, 1.4), (4.6, 1.2), (4.8, 2), (7.4, 1.8), (7.8, 1.2), (7.8, 0)], 0, 0, N, 10)
    g.lijst([(c+80.6, 641.4), (c+80.6, 435), *cirkelboog(c, 435, 80.6, 180, 0, stap=3)[::-1][1:-1], (c-80.6, 435), (c-80.6, 641.4)], [(0, 0), (.3, 1), (.9, 1.6), (1.6, 1.5), (2.2, .6), (2.4, -2.4)], 0, 0, N, 8)
    # kroonlijst met tanden, in het midden twee consoles om een bloem en een plat blok
    P = [(9, 302.6), (9, 304), [(8.7, 305), (8, 306.4)], (7.4, 306.8), (7.4, 312), (6.4, 312.4), (6.4, 314.2), (2.2, 314.6), (2.2, 321.6), (1, 322), (1, 327.2), (2.4, 327.6), (2.4, 329.4), (1.2, 330)]; omtrek(g, 780, 2*c-780, -3.6, 14, P); omtrek(g, 818, 2*c-818, -6.4, 14, P[:7], 0, 0)
    for a, b in ((780.6, 829), (2*c-829, 2*c-780.6)): g.tanden(a, b, 318, 321.6, 11, 5.8, 2.6, .52)
    g.vlak((834.6, 314.4, 2*c-834.6, 327.2), 8, 14); balk(g, 834, 2*c-834, [(9, 327), (12, 327), (12, 328.6), (11, 329.4), (11, 330.2), (-4, 330.2), (-4, 327)]); g.vlak((838, 330, 2*c-838, 337.8), 9.6, 14)
    for s in (1, -1):
        for a, b, u in ((7.6, 9.6, 1.6), (10.2, 16.4, 2.6), (17, 18.6, 1.6), (19.2, 20.8, .8)): x0, x1 = sorted((c+s*a, c+s*b)); balk(g, x0, x1, [(8+u, 314.4), (9+u, 317), (8.6+u, 321), (8+u*.7, 325), (8+u*.6, 327.2), (4, 327.2), (4, 314.4)])
        krul(g, c+s*25.2, 320, 4.6, s, 90, 1.3, .3, [(c+s*22, 326)], 5.4, N); bloemblad(g, c+s*22.6, 326.6, 11, 5, s*28, 2.6, 6.4)
    bloemknop(g, c, 320.6, 6, 6, 8.2)
    # het masker op de sluitsteen, tussen twee krullen
    g.vlak(Polygon(half([(848, 366.6), (845.4, 356), (842, 351), (838.4, 344), (840, 338)])).buffer(0), 3, 14)
    for s in (1, -1): krulband(g, vloei([(c+s*x, y) for x, y in ((9, 366), (10.6, 358.4), (15.4, 352.6), (19.8, 347.6), (18.6, 341), (12.8, 338.8), (8.8, 343), (10.4, 348), (14, 347.6), (14.4, 344.4))], 6), [2.4, 3, 3.6, 4, 4, 3.6, 3.2, 2.8, 2.2, 1.6], 8, 7, .7); bol(g, c+s*12.8, 344.8, 1.8, 1.8, hoog=1.6, uit=7.4)
    palmet(g, c, 349, 13, 11.6, 7, 6.4, N, 0, 0); masker_(g, c, 356.6, 15, 5.6, .4, 0, 'golf', 0)
    # bladeren en een knop op de oren
    for s in (1, -1):
        X = lambda x: c+s*(c-x); bol(g, X(769), 333, 6.6, 6.6, hoog=5, uit=2); [bloemblad(g, X(769)+s*d, 339.4, 12.6, 5, s*a, 2, 5.4, .6, breedst=.5) for d, a in ((0, 0), (-3.4, -16), (3.4, 16))]
        for x, y, l, w, a in ((776, 354.4, 26, 12, -70), (775, 354, 21, 12, -42), (776, 353, 16, 9, -14), (768, 354.6, 18, 9, -78)): bloemblad(g, X(x), y, l, w, -s*a, 3.6, 2, .6, breedst=.6)
        bol(g, X(756), 350, 3.2, 3.6, hoog=3, uit=3); g.vlak(Polygon([(X(778), 330), (X(778), 355), (X(757), 355), (X(762), 345), (X(768), 338), (X(764), 330)]), 1.8, 10); krulstuk_3(g, s)
        a, b = sorted((X(760.6), X(787.4))); g.vlak((a, 656, b, 690), 4.6, 14)
    plan(g, [(752, -16), (964, -16), (964, 18), (752, 18)], 692, 689.8, GROND); ijzer_3(g)


def boog_4(r, y=944):
    c, m = 531.5, 937.8; return unary_union([Point(c, m).buffer(r, quad_segs=48).intersection(box(0, 0, 2e3, m)), box(c-r, m-.1, c+r, y)]).buffer(0)


@van(STAAL)
def ijzer_4(g):
    c, U = 531.5, -10; D = lambda q, d, u=U: glad(g, lambda: [plaatje(g, w, d, u) for w in stukken_(q, 80)]); twee = lambda a, b: [(c-b, c-a), (c+a, c+b)]
    # het raam: een boog met getrapte leden en klinknagels
    D(boog_4(177.6).difference(boog_4(174.4)), 9, U); D(boog_4(174.6).difference(boog_4(170.8)), 6, U); D(boog_4(171).difference(boog_4(169.4)), 8, U)
    for k in range(1, 48): a = math.radians(180*k/48); nop(g, c-172.6*math.cos(a), 937.8-172.6*math.sin(a), 1, U+3, STAAL)
    for a, b in twee(168.6, 177.6): plaatje(g, (a, 975, b, 1397), 6, U); x0, x1 = (a, a+3) if a < c else (b-3, b); plaatje(g, (x0, 975, x1, 1397), 9, U)
    # het bovenlicht, getekend naar de rechterhelft en gespiegeld
    M = boog_4(170, 940).difference(box(c-29, 0, c+29, 779)).difference(box(c-10.4, 0, c+10.4, 1e3)); vlechtijzer(g, 'f4_licht', (541, 768, 703, 940), M, U, 2.6, leg=((0, 0), (-181, 0, 1)), niveau=.5, dik=.34, klein=1.6, kern=2.4, bol_=3)
    vlechtijzer(g, 'f4_as', (517, 778.6, 546, 939), box(c-14, 778.4, c+14, 939), U+1, 3, om=True, niveau=.66, kern=2.4, bol_=3.2); V = [(c+10.6*math.sin(math.radians(a)), 857.4-19*math.cos(math.radians(a))) for a in range(0, 360, 10)]; rand_(g, Polygon(V), [(0, U-1), (0, U+3), (.8, U+3.8), (1.8, U+3.8), (2.6, U+2.6), (2.6, U-1)], 0, 1, STAAL, 1-U); g.vlak(Polygon(V).buffer(-1.6), U+1, 2-U, STAAL); [strip(g, vloei([(c+a*x, 857.4+a*y) for x, y in ((-1.4, -9), (-4.4, -11), (-5.6, -6), (-2, -1), (-1.6, 4), (-4.6, 7), (-5, 3.4))], 4), 1.5, 1.6, U+1.6, eind=1) for a in (1, -1)]
    plaatje(g, (c-28, 770, c+28, 778), 4, U); [plaatje(g, (c-27.6+k*4.02, 771, c-25.4+k*4.02, 777.2), 5.4, U) for k in range(14)]
    for s in (1, -1):
        X = lambda x: c+s*(x-c)
        for x, y in ((593, 797), (565.6, 827), (565.4, 886.6), (592.4, 917), (651.6, 917), (682, 888.4), (622, 859)): plaatje(g, (X(x)-6.6, y-6.6, X(x)+6.6, y+6.6), 3.6, U); rozet_(g, X(x), y, 6.6, 8, 2, U+2.4)
        for x, y, a in ((622, 836, 0), (599, 859, 270), (645, 859, 90), (622, 882, 180)):
            h = s*a; f = math.radians(h); m = lambda p, q: (X(x)+p*math.cos(f)+q*math.sin(f), y+p*math.sin(f)-q*math.cos(f)); D(LineString([m(0, -11), m(0, 19)]).buffer(1), 3.4)
            for d, l, w in ((0, 13, 5.4), (-34, 11, 4.4), (34, 11, 4.4)): e = m(0, 0); blad_(g, bladvorm_4(*e, l, w, h+d), 1.4, 1.8, 1.6, U+1)
            bol(g, *m(0, -1.6), 2.4, 2.4, hoog=1.8, uit=U+2, mat=STAAL)
    # de tussenregel met een fries van rozetten
    regel_(g, c-177.6, c+177.6, U, 4.4, [(0, 938.6), (2, 938.8), (2, 940.4), (3.4, 941), (3.4, 943), (5, 943.6), (6.4, 944.2), (6.4, 946.8), (3, 947.4), (1.6, 948.2), (1.6, 958), (3.6, 958.4), (4.4, 960.2), (2.4, 961), (2.4, 966.6), (4, 967), (4.6, 968.6), (4, 970), (2, 970.6), (2, 972), (3, 972.4), (3, 975.4), (0, 975.6)], 0, STAAL)
    for k in range(-6, 6):
        x = c+30*k; bloemknop_4(g, x+15, 953, U+6) if abs(x+15-c) < 175 else None; plaatje(g, (x-2.2, 948.4, x+2.2, 957.8), 2, U+6.4)
    for k in range(-42, 43): nop(g, c+4*k, 973.9, .8, U+7.2, STAAL)
    # de vleugels: de bovenste vakken, de middenregels en de makelaar met een getorste staaf
    vlechtijzer(g, 'f4_vak', (541, 976, 701.4, 1063), unary_union([box(a, 976, b, 1063) for a, b in twee(9.6, 169)]), U, 2.6, om=True, op=True, leg=((0, 0), (-179.4, 0, 1)), niveau=.5, dik=.34, klein=1.6, kern=2.4, bol_=3)
    for s in (1, -1):
        for x, y, r in ((590, 996, 6), (652.4, 996, 6), (590, 1043.4, 6), (652.4, 1043.4, 6), (621.2, 1019.6, 7.6)): plaatje(g, (c+s*(x-c)-r, y-r, c+s*(x-c)+r, y+r), 3.6, U); rozet_(g, c+s*(x-c), y, r, 8, 2, U+2.4)
    for y0, y1 in ((1062.4, 1079.4), (1382.8, 1397)): h = y1-y0; regel_(g, c-168.6, c+168.6, U, 2.4, [(0, y0), (1.4, y0+.2), (1.4, y0+h*.14), (3.4, y0+h*.2), (4, y0+h*.3), (3.4, y0+h*.4), (2, y0+h*.46), (2, y0+h*.62), (3.4, y0+h*.66), (4, y0+h*.76), (3.4, y0+h*.84), (1.4, y0+h*.88), (1.4, y1-.2), (0, y1)], 0, STAAL); [nop(g, c+s*(12+k*4), y0+h*.54, .7, U+4.4, STAAL) for s in (1, -1) for k in range(39)]
    for a, b, d in ((3.8, 9.8, 6), (6.4, 9.8, 8)): [plaatje(g, (p, 975.6, q, 1397), d, U) for p, q in twee(a, b)]
    plaatje(g, (c-4, 975.6, c+4, 1397), 3, U); gewonden(g, c, U+2.6, 3.4, 976, 1396, 14, 2)
    # het rooster: getorste stijlen met ringen en kleine krullen ertussen
    Y = [1086+32.7*k for k in range(10)]
    for s in (1, -1):
        for k in range(7): gewonden(g, c+s*(29.8+20*k), U, 1.5, 1079.4, 1382.8, 9, 2)
        for k in range(8):
            x = c+s*(19.8+20*k)
            for i, y in enumerate(Y):
                q = Point(x, y).buffer(8.6, quad_segs=10).difference(Point(x, y).buffer(7, quad_segs=10)); D(q if 0 < i < 9 else q.intersection(box(0, 1079, 2e3, 1383.4)), 2.2); [plaatje(g, (x+e*9.1-1.2, y-1.4, x+e*9.1+1.2, y+1.4), 3.6, U) for e in (1, -1)]
                if i < 9: krul_4(g, x, y+16.35, U)


def bladvorm_4(x, y, l, w, a):
    """De omtrek van een smeedijzeren blad met drie lobben, voet op (x, y), a graden rechtsom vanaf boven."""
    f = math.radians(a); c, s = math.cos(f), math.sin(f); P = [(.12, 0), (.3, .16), (.62, .3), (.5, .42), (1, .5), (.74, .66), (.5, .78), (0, 1)]; Q = [(w*p/1.6, l*q) for p, q in P]; Q = Q+[(-p, q) for p, q in Q[-2::-1]]; return Polygon([(x+p*c+q*s, y+p*s-q*c) for p, q in Q]).buffer(0)


def bloemknop_4(g, x, y, u):
    """Een rozet tussen twee liggende bladen, in het fries van de tussenregel."""
    rozet_(g, x, y, 4.2, 6, 1.6, u); [bloemblad(g, x+s*4, y, 8.4, 6.4, s*90, 1.8, u-.4, .8, STAAL) for s in (1, -1)]


def krul_4(g, x, y, u):
    """Vier kleine krullen met een band, tussen twee ringen."""
    for s in (1, -1):
        P = vloei([(x+s*3.4, y-8.4), (x+s*3, y-5), (x+s*1, y), (x+s*3, y+5), (x+s*3.4, y+8.4)], 4); strip(g, P, 1.1, 1.8, u)
        for t in (1, -1): strip(g, vloei([(x+s*1.1, y+t*.6), (x+s*2.6, y+t*3), (x+s*5, y+t*3.6), (x+s*5.6, y+t*1.6), (x+s*4.2, y+t*1.2)], 3), 1, 1.8, u, eind=.9)
    plaatje(g, (x-2, y-1, x+2, y+1), 3, u)


def fig_4(g):
    c, m = 531.5, 937.8; boog = lambda r: [(c-r, 944), *cirkelboog(c, m, r, 180, 0, stap=2), (c+r, 944)]
    g.lijst(boog(177.6), [(0, -16), (0, 0), (20.6, 0), (20.8, .9), (21.6, 1.6), (22.6, 1.6), (23.2, .9), (23.4, .4), (24.6, .5), (27, 1.4), (29.4, 3.2), (30.8, 4.6), (31, 5.4), (34, 5.4), (34, -16)], 0, 0, N, 16)
    # imposten en penanten, met een basis, een plint en een ronde schampsteen
    for s in (1, -1):
        a, b = sorted((c+s*177.6, c+s*206.5)); omtrek(g, a, b, 0, 16, [(12, 944), (12, 947), (10.4, 947.6), (10.4, 952.6), [(10, 954), (8.8, 956.6), (8.4, 958)], (8, 958.4), (8, 960), (6.6, 960.6), (6.6, 966.6), (7.6, 967), (7.6, 970.6), [(6, 971.4), (3, 974), (.8, 979), (.2, 982.4)], (0, 983), (0, 984)], 0 if s > 0 else 1, 1 if s > 0 else 0); X = lambda d: c+s*d; g.vlak(Polygon([(X(177.6), 984), (X(206.5), 984), (X(206.5), 1031), (X(201), 1036), (X(203), 1041), (X(194), 1047), (X(196), 1052), (X(187), 1058), (X(188.4), 1063), (X(182.6), 1069), (X(182.6), 1386), (X(177.6), 1386)]), 0, 16)
        a, b = sorted((c+s*177.6, c+s*182.6)); omtrek(g, a, b, 0, 16, [(1.4, 1385.6), ('t', 1386, 1391.4, 6), (6, 1391.6), [(6.4, 1393), (8, 1397), (11, 1400.4)], (12, 1401), (12, 1404.4), (16.4, 1404.6), (16.4, 1428.6)], 1 if s > 0 else 0, 0 if s > 0 else 1); x = c+s*161.2; q = Point(x, 1428.6).buffer(24.6, quad_segs=14).intersection(box(*(x-30, 0, x, 1428.6) if s > 0 else (x, 0, x+30, 1428.6))); g.vlak(q, 6, 15); bol(g, x, 1428.6, 24.6, 24.6, .1, hoog=14, uit=6)
    omtrek(g, c-176, c+176, 0, 16, [(0, 1397), (0, 1411), (3, 1411.4), ('t', 1412, 1417.6, 5), (3, 1418.4), (1.6, 1419), (1.6, 1428.6)], 0, 0); plan(g, [(346, -40), (717, -40), (717, 18), (346, 18)], 1431, 1428.6, GROND); ijzer_4(g)


@blad(B_43, 'IJzeren poorten en deuren', (18, 5), 1545)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9, fig_10, fig_11, fig_12): f(g)
