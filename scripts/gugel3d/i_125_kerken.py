"""Gugel, plaat III.29: kerken. Zeven plattegronden, vier doorsneden en gevels. De doorsneden zijn opengesneden gebouwen: het snijvlak vooraan, daarachter loopt de kerk door; wat op de plaat achter
het snijvlak uitsteekt (dwarsschip, toren) staat ook in het model verder naar achteren."""
from i_124_concertzalen import *
from i_47_torendaken import romp, wanden, VIER, ACHT_8
from snede import spits
from plan import boogmuur, plan, recht, wentel
from shapely.affinity import rotate, scale

B_125 = '159L'
P_159 = dict(h=15, dun=3.2, lijn=0, overal=1)


# ---- Hulpen voor de plattegronden ----
def bank(q, hoog=3.4, mat=NOTEN): return [(k, 3, 3+hoog, mat) for k in delen(q)]


def banken(x0, y0, x1, y1, n, staand=0, knip=None):
    """n kerkbanken in een vak, liggend of staand op de plaat: een zitting met een hogere rug; `knip` is het vlak waarbinnen ze blijven."""
    a, e = (x0, x1) if staand else (y0, y1); w = (e-a)/n; v = lambda p, q: box(p, y0, q, y1) if staand else box(x0, p, x1, q); E = []
    for i in range(n):
        for p, q, h in ((.12, .5, 1.9), (.5, .64, 4)): k = v(a+(i+p)*w, a+(i+q)*w); E += bank(k if knip is None else k.intersection(knip), h)
    return E


def ribben(c, P, b=.8): return [(unary_union([LineString([c, p]).buffer(b, cap_style=2) for p in P]), 3, 3.4, 31)]


def spil_(cx, cy, r0, r1, a0, a1, n, z0, z1):
    """Een spiltrap als losse treden (blokken) van hoogte z0 naar z1; hoeken in graden, 0 is rechts, met de klok mee."""
    w = (a1-a0)/n; return [(boogmuur(cx, cy, r0, r1, *sorted((a0+i*w, a0+(i+1)*w)), 8), 0, z0+(z1-z0)*(i+1)/n, N) for i in range(n)]


def om_x(E, m): return [*E, *[(scale(q if hasattr(q, 'geom_type') else box(*q), -1, 1, origin=(m, 0)), z0, z1, k) for q, z0, z1, k in E]]


# ---- Plattegronden ----
def fig_1a(g):
    c = (221, 245); H = [(182, 188), (259, 188), (284, 208), (284, 282), (259, 306), (184, 306), (162, 282), (162, 208)]; mid = [(221, 188), (284, 245), (221, 306), (162, 245)]; ring = Point(c).buffer(11).difference(Point(c).buffer(9)); K = [(p+(q-p)*.62, r+(s-r)*.62) for (p, r), (q, s) in ((c, m) for m in mid)]
    E = [(k, 3, 3.4, 31) for k in delen(unary_union([LineString([c, h]).buffer(2.2, cap_style=2).difference(LineString([c, h]).buffer(1, cap_style=2)) for h in H]+[ring]).difference(Point(c).buffer(9)))]
    for i, k in enumerate(K): a, e = ((0, 1), (2, 3), (4, 5), (6, 7))[i]; E += ribben(k, [H[a], H[e]], .45); E += [(LineString([k, (c[0]+(k[0]-c[0])*.3, c[1]+(k[1]-c[1])*.3)]).buffer(.45), 3, 3.4, 31)]
    E += ribben((141, 245), [(97, 228), (97, 262), (122, 208), (122, 284), (156, 212), (156, 280)], .5)+ribben((134, 178), [(118, 158), (150, 156), (116, 180), (124, 200), (152, 200), (152, 168)], .5)+ribben((136, 312), [(120, 332), (152, 332), (118, 310), (126, 290), (152, 290), (152, 322)], .5)
    V = [*[(x, y0, x+21, y1) for x in (185, 210, 235) for y0, y1 in ((140, 171), (318, 350))], *[(a, y0, e, y1) for a, e in ((287, 315), (321, 350)) for y0, y1 in ((183, 200), (290, 309))], (287, 209, 316, 282), *[(a, y0, e, y1) for a, e in ((327, 350), (357, 380)) for y0, y1 in ((209, 229), (235, 256), (262, 283))], (357, 290, 380, 309), (160, 144, 177, 156), (160, 160, 177, 174), (162, 318, 180, 330), (162, 334, 180, 346)]
    pijler = Polygon([(153, 284), (164, 284), (164, 290), (180, 304), (184, 306), (180, 315), (161, 316), (161, 349), (157, 360), (150, 353), (155, 349), (155, 340), (149, 340), (149, 333.4), (153, 333.4)]).difference(Point(166, 303).buffer(7.8))   # de pijler met de wenteltrap, linksonder
    plan(g, '1a', (80, 118, 405, 372), **P_159, bij=[pijler], wis=[(80, 330, 100, 372), (146, 361, 162, 372), (208, 232, 234, 258)], huis=[(160, 136, 288, 354), [(97, 228), (124, 204), (118, 178), (124, 152), (160, 150), (160, 342), (122, 338), (116, 310), (124, 286), (97, 262)], (284, 178, 384, 314), [(356, 172), (366, 165), (378, 165), (384, 175), (384, 315), (372, 327), (360, 327), (352, 315)]], extra=E, kruis=V, deur=[(224, 172), (247, 172), (301, 204), (336, 204), (336, 259), (324, 272), (301, 287), (221, 316), (209, 334)],
         trap=[wentel(366, 181, 3, 13.6, 150, 390, 14), wentel(164, 187, 1.6, 7.6, 0, 330, 14), wentel(166, 303, 1.6, 7.6, 0, 330, 14), recht(265, 152, 282, 178, 11, 'v'), recht(265, 314, 282, 345, 12, '^')], top=[13.5, 13.5, 13.5, 12, 12])


def fig_2a(g):
    E = banken(122, 771, 179, 860, 12)+banken(119, 871, 181, 900, 4)+banken(129, 900, 171, 907, 1)
    for y0, y1, n in ((736, 758, 3), (767, 793, 4), (800, 826, 4), (833, 859, 4)): E += banken(85, y0, 101, y1, n)+banken(198, y0, 213, y1, n)
    E += banken(52, 870, 90, 906, 7, 1)+banken(199, 870, 243, 906, 7, 1)+[((139, 970, 160, 978), 3, 9, N), ((137, 978, 162, 984), 3, 4.4, N), (Point(186, 919).buffer(5.6), 3, 10, NOTEN)]
    V = [*[(x0, y0, x1, y1) for x0, x1 in ((86, 114), (121, 179), (187, 214)) for y0, y1 in ((768, 793), (800, 826), (833, 859))], (121, 866, 179, 922), (54, 866, 114, 922), (186, 866, 246, 922), (136, 690, 163, 719), (121, 929, 179, 956)]
    plan(g, '2a', (30, 655, 275, 1024), **P_159, wis=[(140, 655, 165, 662), (232, 940, 275, 956), (30, 800, 60, 820), (137, 966, 164, 986)], huis=[(82, 730, 218, 864), (52, 864, 250, 926), [(84, 924), (84, 946), (100, 958), (118, 966), (118, 988), (134, 1003), (166, 1003), (182, 988), (182, 966), (201, 958), (216, 946), (216, 924)], (119, 688, 180, 730), (192, 962, 230, 1003)], extra=E, kruis=V, trap=[wentel(190, 718, 3, 8, 90, 400, 14)])


def fig_3b(g):
    m = 498.6; P = lambda X, Y: (300+X/2.2, 655+Y/2.2); E = []
    for X0, X1, n, Y in ((30, 94, 4, 278), (94, 192, 6, 304), (210, 294, 5, 304)): E += banken(*P(X0, 171), *P(X1, Y), n, 1)
    E += banken(*P(210, 345), *P(418, 498), 9); q = box(*P(152, 515), *P(355, 616)).difference(Polygon([P(236, 510), P(265, 510), P(222, 620), P(196, 620)])); E += banken(*P(152, 515), *P(355, 616), 6, 0, q)
    for i in range(6): x, y = 46+i*17, 492-i*17; E += bank(LineString([P(x, 374 if i < 3 else 348), P(x, y-24), P(x+24, y), P(192, y)]).buffer(1.3, cap_style=2, join_style=2), 3)
    E += banken(*P(312, 145), *P(348, 207), 3, 1); podium = box(*P(350, 98), *P(526, 208)); E = om_x(E, m)+[(podium.buffer(-6).buffer(6), 3, 5, HOUT), (Point(m, 715).buffer(6.4), 5, 11, NOTEN), (Point(m, 715).buffer(5.2), 11, 11.4, HOUT), ((m-7, 743, m+7, 748), 5, 9, NOTEN), *steek_(m+6, 712, m+16, 718, 5, '<', 5, 10)]
    plan(g, '3b', (300, 655, 700, 985), **P_159, extra=E, trap=[recht(429, 951, 452, 961, 9, '>')])


def fig_4(g):
    m = 498.6; P = lambda X, Y: (298+(X-890)/2.2, 1025+Y/2.2); E = banken(*P(1188, 360), *P(1308, 611), 18)+banken(*P(1184, 628), *P(1297, 700), 5)
    for Y0, Y1 in ((294, 425), (456, 589)): E += banken(*P(1078, Y0), *P(1146, Y1), 5, 1)
    for i in range(5): E += banken(*P(990+i*14, 294), *P(1004+i*14, 332+i*13), 1, 1)
    E += banken(*P(992, 548), *P(1020, 588), 2, 1)+banken(*P(1186, 760), *P(1226, 783), 2)+banken(*P(1186, 712), *P(1226, 730), 1); E = om_x(E, m)+steek_(*P(1167, 274), *P(1496, 293), 4, '^', 3, 7)+[(Point(m, 1150).buffer(35, 32).intersection(box(0, 1112, 999, 1149.4)), 3, 7, N), ((m-14, 1134, m+14, 1142), 7, 12, MARMER), ((*P(1200, 297), *P(1230, 309)), 3, 11, NOTEN)]
    S_ = [(397, 1122, -42, 132), (397, 1326, 42, -132)]; T = om_x([k for x, y, a, e in S_ for k in spil_(x, y, 7.6, 18.4, a, e, 13, 3, 16)], m); ringen = [delen(unary_union([k[0] for k in T]).intersection(box(*v)))[0] for v in ((370, 1090, 430, 1150), (570, 1090, 630, 1150), (370, 1300, 430, 1360), (570, 1300, 630, 1360))]
    plan(g, '4', (298, 1025, 702, 1430), **P_159, extra=E+T, wis=ringen, huis=[[P(*q) for q in ((960, 275), (1045, 275), (1165, 150), (1165, 60), (1498, 60), (1498, 150), (1618, 275), (1705, 275), (1705, 600), (1640, 600), (1498, 750), (1498, 815), (1165, 815), (1165, 750), (1022, 600), (960, 600))]], deur=[P(*q) for q in ((1154, 383), (1154, 560), (1595, 383), (1507, 560), (1212, 620), (1382, 620), (1448, 620), (1212, 708), (1448, 708))], trap=[recht(*P(1186, 92), *P(1216, 184), 12, 'v'), recht(*P(1308, 98), *P(1354, 150), 6, '^')], top=[13, 5])


def fig_5(g):
    m = (749, 244); P = lambda X, Y: (560+(X-860)/2.6, 92+Y/2.6); E = []
    for a in (-90, -45, 0, 45, 90, 135, 180):
        if a == 90: continue
        for r in np.arange(77, 106, 6.):
            for s in (-1, 1):
                b = r*math.tan(math.radians(22.5))-5; z = [(s*6, .7, r, 1.9), (s*6, 2.7, r+2.4, 4)]
                for x, d, y, h in z: E += bank(rotate(box(*sorted((m[0]+x, m[0]+s*b))[:1], m[1]-y-d, sorted((m[0]+x, m[0]+s*b))[1], m[1]-y), a, origin=m), h)
    A = Polygon([P(1200, 381), P(1200, 322), P(1284, 238), P(1337, 238), P(1337, 381)]); C = Polygon([P(1368, 238), P(1416, 238), P(1483, 300), P(1483, 381), P(1368, 381)]); F = []
    for q in (A, C): F += banken(*q.bounds[:2], q.bounds[2], q.bounds[3], round((q.bounds[2]-q.bounds[0])/5.8), 1, q)
    E += om_y(F, m[1])+[(Point(812.7, 217.8).buffer(6), 3, 10, NOTEN), (Point(812.7, 217.8).buffer(4.8), 10, 10.4, HOUT), ((872, 231, 893, 258), 3, 4.6, N), ((876, 236, 889, 253), 4.6, 9, MARMER)]
    plan(g, '5', (560, 92, 942, 393), **P_159, extra=E, wis=[(835, 364, 876, 393), (802, 207, 824, 230)], huis=[[(m[0]+120*math.cos(math.radians(22.5+45*i)), m[1]+120*math.sin(math.radians(22.5+45*i))) for i in range(8)], (*P(938, 235), *P(1070, 560)), (*P(1610, 212), *P(1772, 570)), Point(P(1752, 392)).buffer(25), (*P(1328, 60), *P(1380, 112)), (*P(1328, 680), *P(1380, 732))], trap=[wentel(812.7, 217.8, 6, 11, -60, 200, 9)], top=6, stoep=[recht(740, 95, 761, 111, 5, 'v'), recht(740, 376, 761, 391, 5, '^'), recht(562, 230, 577, 260, 5, '>')])


def fig_6b(g):
    P = lambda X, Y: (742+X/2.2, 630+(Y-898)/2.2); m = 843; E = banken(*P(120, 1214), *P(220, 1570), 26)+banken(*P(170, 1186), *P(220, 1214), 2)+banken(*P(62, 1123), *P(130, 1184), 5, 1)
    for v in ((80, 1208, 92, 1385), (80, 1435, 92, 1588), (330, 1135, 339, 1270), (351, 1135, 360, 1270), (330, 1286, 339, 1465), (351, 1286, 360, 1465), (330, 1480, 339, 1605), (351, 1480, 360, 1605)): E += banken(*P(*v[:2]), *P(*v[2:]), 1, 1)
    E += banken(*P(82, 1606), *P(195, 1618), 1)+banken(*P(226, 1553), *P(313, 1606), 3)+[(k, 3, 9, HOUT) for k in delen(LineString([P(224, 1545), P(316, 1545), P(316, 1122)]).buffer(.7, join_style=2))]+[((*P(200, 1030), *P(247, 1066)), 3, 8, MARMER), (Point(P(163, 1120)).buffer(5.6), 3, 10, NOTEN), *steek_(*P(128, 1088), *P(152, 1112), 6, '>', 3, 9)]
    plan(g, '6b', (742, 630, 936, 1022), **P_159, extra=E, wis=[(*P(186, 1070), *P(256, 1094)), (*P(155, 1108), *P(180, 1135))], huis=[(*P(50, 1108), *P(400, 1720)), (*P(48, 1025), *P(302, 1110)), [P(*q) for q in ((158, 1030), (158, 955), (198, 916), (250, 916), (290, 955), (290, 1030))]], trap=[[wentel(*P(92, 1676), 1, (*P(62, 1650), *P(92, 1702)), 270, 90, 8), recht(*P(92, 1677), *P(150, 1702), 7, '>')], [wentel(*P(362, 1676), 1, (*P(362, 1650), *P(388, 1702)), -90, 90, 8), recht(*P(337, 1677), *P(362, 1702), 4, '<')]])


def fig_7(g):
    P = lambda X, Y: (704+(X-437)/2.2, 1040+(Y-898)/2.2); E = banken(*P(556, 1233), *P(718, 1432), 15)+banken(*P(622, 1452), *P(718, 1590), 10)+banken(*P(480, 1201), *P(527, 1411), 4, 1)+banken(*P(760, 1233), *P(872, 1415), 14)+banken(*P(746, 1456), *P(841, 1524), 5)+banken(*P(893, 1203), *P(993, 1413), 8, 1)
    E += banken(*P(616, 1026), *P(673, 1082), 4, 1)+banken(*P(809, 1026), *P(866, 1082), 4, 1)+banken(*P(660, 1111), *P(699, 1174), 3, 1)+banken(*P(781, 1111), *P(864, 1174), 6, 1)+[((*P(711, 996), *P(769, 1022)), 3, 9, MARMER), ((*P(700, 1022), *P(780, 1052)), 3, 4.4, N), (Point(P(651, 1198)).buffer(5), 3, 10, NOTEN), *steek_(*P(640, 1122), *P(658, 1182), 7, 'v', 3, 9), ((*P(745, 1555), *P(805, 1595)), 3, 14, NOTEN), *steek_(*P(632, 1183), *P(872, 1197), 2, '^', 3, 4.6)]
    plan(g, '7', (704, 1040, 986, 1412), **P_159, extra=E, wis=[(*P(735, 940), *P(744, 1600)), (*P(733, 1640), *P(748, 1712)), (*P(745, 1540), *P(810, 1600))], huis=[(*P(455, 1172), *P(1030, 1440)), (*P(605, 1015), *P(875, 1180)), Point(P(740, 1006)).buffer(37), (*P(502, 1068), *P(980, 1166)), (*P(607, 1430), *P(876, 1620)), (*P(502, 1440), *P(612, 1545)), (*P(866, 1440), *P(980, 1545))], trap=[wentel(*P(553, 1498), 4, 21, 150, -190, 16), wentel(*P(847, 1590), 3, 9, 0, 340, 12)])


# ---- Hulpen voor de kerken ----
def spitslijn_(c, w, geb, top): return sorted(p for p in list(spits(c-w, c+w, geb+1, geb, top).exterior.coords)[:-1] if p[1] <= geb+.01)


def boogvlak(c, w, onder, geb, top): return poort(c-w, c+w, onder, geb) if geb-top <= w*1.02 else spits(c-w, c+w, onder, geb, top)


def kerkraam(g, c, w, onder, geb, top, d, n=2, rij=5, roos=1, lijst_='r1+.8 o1.2+.6', rib=1.1, omlijst=N):
    """Een kerkvenster in een wand op diepte d: stenen stijlen en traceerwerk, glas in lood met liggende ijzers. Geeft het gat in de wand."""
    q = boogvlak(c, w, onder, geb, top); W = (2*w-(n+1)*rib)/n; h = geb-top; L = [boogvlak(c-w+rib+W/2+i*(W+rib), W/2, onder-rib, geb+(0 if n == 1 else h*.1), geb-(h-rib if n == 1 else W*.62 if h > w*1.02 else W/2)) for i in range(n)]; O = list(L)
    if roos and n > 1: O += [Point(c, geb-h*.56).buffer(min(w*.42, h*.3), 10)]
    plak(g, q.difference(unary_union(O)), d+1.4, d+3.4, N); plak(g, q.buffer(-.2), d+2.2, d+2.6, GLAS); [plak(g, box(c-w, y-.3, c+w, y+.3).intersection(unary_union(L)), d+1.8, d+3, STAAL) for y in np.linspace(onder, geb-h*.2, rij+1)[1:-1]]
    if lijst_: g.lijst([(c-w, onder), *[p for p in (cirkelboog(c, geb, w, 180, 0) if h <= w*1.02 else spitslijn_(c, w, geb, top)) if p[1] < onder-.1], (c+w, onder)], lijst_, -d, 0, omlijst, .5)
    return q


def naald(g, c, d, onder, top, r, n=8, mat=LEI, knop_=3.):
    """Een spits met n vlakken op diepte d, met een bol en een kruis."""
    romp(g, c, n, [(.3, top), (r, onder)], mat, 0, -d); romp(g, c, n, [(r+.8, onder-1.2), (r+.8, onder)], mat, 0, -d)
    if knop_: g.draai(c, top+1, .7, [(0, 0), (knop_*.4, .3), (knop_*.9, knop_*.34), (knop_*1.4, 0), (knop_*1.8, -.2), (knop_*3.4, -.3)], -d, mat=STAAL); plak(g, (c-knop_*.7, top-knop_*2.4-.4, c+knop_*.7, top-knop_*2.4+.4), d-.4, d+.4, STAAL)


def pinakel(g, c, d, onder, top, r=2.4, mat=N): h = onder-top; romp(g, c, 4, [(r, onder-h*.45), (r, onder)], mat, 0, -d); romp(g, c, 4, [(r+.7, onder-h*.5), (r+.7, onder-h*.42)], mat, 0, -d); romp(g, c, 4, [(.3, top+1.6), (r, onder-h*.49)], mat, 0, -d); g.draai(c, top+2.4, .5, [(0, .1), (.8, .8), (1.6, .2), (2.4, -.3)], -d, mat=mat)


def steunbeer(g, P, d0, d1, mat=N): plak(g, Polygon(P), d0, d1, mat)


def rozet4(g, x, y, r, d, mat=N):
    """Een vierpas."""
    [g.lijst([(x+dx+r*.52*math.cos(t), y+dy-r*.52*math.sin(t)) for t in np.linspace(math.pi, -math.pi, 17)], 'r.7+.7', -d, 0, mat, .4) for dx, dy in ((r*.48, 0), (-r*.48, 0), (0, r*.48), (0, -r*.48))]


# ---- 1: kerk met een achtkant als middelpunt ----
def fig_1b(g):
    c, D, R = 150, 82, 32.6; T = D+R; W = wanden
    # linkerhelft, opengesneden: gevelmuur, galerij, pijler en gewelf
    snij(g, '47,398 55,398 55,614 59,622 44,622 47,614', 34, N); steunbeer(g, [(47, 480), (38, 497), (38, 548), (34, 570), (34, 602), (30, 606), (30, 614), (47, 614)], 24, 33); pinakel(g, 51, 5, 398, 379, 3.4); snij(g, (55, 610, 188, 614), T+6, N, BAK)
    snij(g, Polygon([(55, 512), (55, 466), (71.5, 466), (92, 470), (92, 512)]).difference(spits(55, 88, 513, 510, 471)), D, WIT)
    X = lambda a, t: (c+67*math.sin(t)*math.cos(math.radians(a)), max(.2, 67*math.sin(t)*math.sin(math.radians(a))), 494-52*math.cos(t)); t_ = [i*math.pi/16 for i in range(9)]
    for a in (180, 157.5, 112.5): [ligger(g, X(a, p), X(a, q), 2.4, 3, N, .6) for p, q in zip(t_, t_[1:])]
    for a, e in ((180, 157.5), (157.5, 112.5), (112.5, 90)): [vlak3(g, [X(a, p), X(e, p), X(e, q), X(a, q)], 1, WIT, 1.4) for p, q in zip([.04, *t_[1:]], t_[1:])]
    nis = poort(94, 110, 556, 496); plak(g, box(88, 476, 118, 610).difference(nis), D-14, D-11, WIT); plak(g, nis, D-6, D-5, WIT); g.lijst([(94, 556), (94, 496), *cirkelboog(102, 496, 8, 180, 0)[1:-1], (110, 496), (110, 556)], 'r1.2+1 o1.2+.6', -D+14, 0, N, .5); [plak(g, (88, y, 118, y+5.4), D-14.7, D-14, N) for y in np.arange(565, 604, 6.2)]; wandlijst(g, 88, 118, 557, 563, D-14, 'r1+.6 o2+1.2 r1.4+.6', N); g.draai(102, 556, 3.6, [(0, 0), (4, 0), (5, -.8), (16, -1.2), (28, -.8), (33, -2.6), (34, -1.6), (38, -1.2), (42, -2), (44, -3.4)], -D+9.4, mat=N); snij(g, (88, 476, 92, 610), D-14, WIT, d0=62)
    snij(g, vul(55, 86, 559, 592, 568), D, WIT); g.lijst([(56, 592), *cirkelboog(70.5, 592, 14.5, 180, 0, 23)[1:-1], (85, 592)], 'r1.2+.8 o1.2+.6', 0, 0, N, .5); snij(g, (55, 556, 86, 559), D, N, BAK); borstwering(g, 56, 86, 547, 556, 2, 9, N, .9, 1)
    kerkraam(g, 71.5, 11.5, 521, 501, 477, D-8, 2, 4); q = spits(60, 83, 521, 501, 477); plak(g, box(55, 466, 92, 610).difference(q), D-8, D-4, WIT); vakken(g, D-8, (63, 526, 80, 552), mat=N); vakken(g, D-8, (58, 588, 74, 608), mat=N); borstwering(g, 74, 86, 590, 609, 26, 4, NOTEN, .9, 1)
    for x, d in ((90, 5), (88, 30), (90, 58)): g.draai(x, 610, 2.4, [(0, 1.6), (3, 1.4), (4, 0), (88, 0), (90, 1), (92, .4), (98, 2.2), (100, 2.2)], -d, mat=N); d < 10 and g.draai(x+3.4, 610, 1.3, [(0, 1), (3, .8), (4, 0), (126, 0), (128, 1.4), (130, 1.4)], -d-1, mat=N)
    # het koor: vijf zijden van een achtkant, met vensters boven een muur in lagen
    def zijde(h, w, top):
        h.b.X = 9e3; q = kerkraam(h, 0, w, 556, 505, top, 0, 2, 6, 1, 'r1+.8 o1+.6'); plak(h, box(-13.5, 470, 13.5, 610).difference(q), 0, 4, WIT); [plak(h, (-13.5, y, 13.5, y+5.4), -.7, 0, N) for y in np.arange(565, 604, 6.2)]; wandlijst(h, -13.5, 13.5, 557, 563, 0, 'r1+.6 o2+1.2 r1.4+.6', N); wandlijst(h, -13.5, 13.5, 604, 610, 0, 'r3+1.6 o1.6-1', N)
        for x in (-12.6, 12.6): h.draai(x, 604, 1.5, [(0, 1), (3, .8), (4, 0), (96, 0), (98, 1.2), (100, 1.2)], .6, mat=N)
        h.lijst(spitslijn_(0, 12.4, 505, 474), 'r1.4+1.4 o1+.5', 0, 0, N, .5)
    W(g, c, -R, lambda h: zijde(h, 9, 480), (0, 45, 315), -D); W(g, c, -R, lambda h: (plak(h, (-13.5, 470, 13.5, 610), 0, 4, WIT), [plak(h, (-13.5, y, 13.5, y+5.4), -.7, 0, N) for y in np.arange(565, 604, 6.2)]), (90,), -D)
    # ribben naar de sluitsteen
    for a in (22.5, 67.5, 112.5, 157.5): r = R/math.cos(math.radians(22.5)); x, d = r*math.cos(math.radians(a)), r*math.sin(math.radians(a)); [ligger(g, (c+x*math.cos(p), D+d*math.cos(p), 505-57*math.sin(p)), (c+x*math.cos(q), D+d*math.cos(q), 505-57*math.sin(q)), 2.2, 2.4, N) for p, q in zip(np.linspace(0, math.pi/2, 9), np.linspace(0, math.pi/2, 9)[1:])]; [vlak3(g, [(c+x*math.cos(p), D+d*math.cos(p), 504-57*math.sin(p)), (c+X*math.cos(p), D+Y*math.cos(p), 504-57*math.sin(p)), (c+X*math.cos(q), D+Y*math.cos(q), 504-57*math.sin(q)), (c+x*math.cos(q), D+d*math.cos(q), 504-57*math.sin(q))], 1, WIT) for X, Y in ((r*math.cos(math.radians(a+45)), r*math.sin(math.radians(a+45))),) if a < 150 for p, q in zip(np.linspace(0, math.pi/2-.03, 7), np.linspace(0, math.pi/2-.03, 7)[1:])]
    g.draai(c, 451, 3.4, [(0, -1), (1, 0), (4, 0), (5, -1)], -D, mat=N)
    # altaar met gotische opbouw
    [plak(g, (c-w, 610-3*(i+1), c+w, 610-3*i), T-24+i*3, T-2, N) for i, w in enumerate((22, 19, 16))]; plak(g, (c-10, 589, c+10, 601), T-14, T-3, MARMER); plak(g, (c-13, 566, c+13, 589), T-6, T-3, N); [(plak(g, Polygon([(c+x-3.4, 566), (c+x, top), (c+x+3.4, 566)]), T-6, T-4, N), pinakel(g, c+x, T-6, 572, top-8, 1)) for x, top in ((-8, 556), (0, 546), (8, 556))]; [vakken(g, T-6, (c+x-3, 570, c+x+3, 586), l='r.8+.6', mat=N, vul=KOPER) for x in (-8, 0, 8)]
    # kap boven de linkerhelft en de afgebroken middentoren
    f = lambda d: 398+72*d/66; vlak3(g, [(55, 0, 398), (c-2, 0, 398), (c-2, 64, f(64)), (55, 64, f(64))], 1.4, LEI, 1.4); [ligger(g, (x, .5, 400), (x, 63.4, f(63.4)+2), 2.6, 3, HOUT) for x in range(60, 147, 11)]; [ligger(g, (55, d, f(d)), (c-2, d, f(d)), 2.4, 2.4, HOUT, -.2) for d in (3, 22, 41, 60)]
    q = lambda r: Polygon([(c+r/math.cos(math.pi/8)*math.cos(math.radians(22.5+45*i)), r/math.cos(math.pi/8)*math.sin(math.radians(22.5+45*i))) for i in range(8)]); plat(g, q(33).difference(q(29)).intersection(box(0, 0, 400, 200)), 380, 400, N); plat(g, q(35).difference(q(29)).intersection(box(0, 0, 400, 200)), 398, 403, N); plat(g, q(34.4).difference(q(29)).intersection(box(0, 0, 400, 200)), 388, 390, N); naald(g, 95, 5, 399, 344, 4.6, 8, LEI, 2.6)
    # rechterhelft: gesneden pijler en kap, de lage omgang
    snij(g, '188,470 194,474 194,562 188,562', D, WIT); snij(g, '188,562 194,562 194,610 188,610', 6, N); balk_(g, (152, 403), (190, 474), 3, .4, 5, HOUT); balk_(g, (166, 401), (196, 458), 2.6, .8, 4.6, HOUT); dakvlak(g, (152, 399), (192, 472), 1.4, 5, D, LEI); snij(g, '194,556 214,570 214,574 194,574', 16, HOUT, KOPS); dakvlak(g, (193, 553), (216, 570), 1.4, 0, 16, LEI); snij(g, '212,574 219,574 219,612 222,622 208,622 211,612', 16, N); snij(g, (188, 610, 212, 614), 16, N, BAK); snij(g, vul(194, 212, 574, 590, 577), 16, WIT)
    plak(g, box(194, 577, 212, 610).difference(spits(197, 209, 604, 588, 578)), 14, 17, WIT); kerkraam(g, 203, 6, 604, 588, 578, 14, 1, 4)
    # de dwarsarm van buiten
    M = 26; plak(g, (194, 476, 252, 612), M, M+5, N); langs(g, [(M, 612), (M, 470), (62, 398), (98, 470), (98, 612)], 250, 254, N); langs(g, Polygon([(M-1.6, 471), (62, 395.4), (99.6, 471), (97, 471), (62, 400), (M+1, 471)]), 249, 255.4, N); pinakel(g, 252, 62, 397, 382, 2.4); rijdak(g, (190, M-3, 472), (249, M-3, 472), (249, 62, 399), (180, 62, 399), 11, LEI); rijdak(g, (190, 101, 472), (249, 101, 472), (249, 62, 399), (180, 62, 399), 6, LEI); plak(g, (194, 476, 252, 612), 95, 98, N); balk_(g, (180, 398), (250, 398), 2, 61, 63, LOOD)
    wandlijst(g, 194, 252, 468, 479, M, 'r1.4+.8 o2+1.4 r2.4+1 o2.4+1.8 r1.6+.8', N); g.tanden(196, 251, 475, 478, 22, -M+4, 2, .6); wandlijst(g, 194, 252, 495, 498, M, 'r1+.6 o1.4+.8', N)
    for x in (202, 212): g.pilaster(x-1.4, x+1.4, 548, 480, -M+1.4, 'r2+.6', 'r1+.4', 0, M+2, N)
    romp(g, 206, 8, [(10, 456), (10, 474)], N, 0, -M-6); W(g, 206, 10, lambda h: plak(h, spits(-2.4, 2.4, 468, 462, 457.6), -.4, .3, LEI), (0, 45, 315), -M-6); romp(g, 206, 8, [(11.4, 453), (11.4, 456)], N, 0, -M-6); naald(g, 206, M+6, 453, 372, 10.4, 8, LEI, 0)
    P = 10; plak(g, box(219, 566, 254, 612).difference(spits(236.6, 245.4, 598, 582, 574)), P, P+4, N); kerkraam(g, 241, 4.4, 598, 582, 574, P, 1, 3); plak(g, (219, 566, 222, 612), P+4, M, N); langs(g, box(P, 566, M, 612), 251, 254, N); plak(g, (218, 566, 255, 569), P-1, M, LOOD); wandlijst(g, 219, 254, 567, 574, P, 'r1.4+.8 o2+1.4 r1.6+.8', N)
    for x in np.arange(222, 253, 5.2): plak(g, spits(x-1.8, x+1.8, 565, 556, 551).buffer(.7).difference(spits(x-1.8, x+1.8, 566, 556, 551)), P+1, P+2.6, N)
    plak(g, (219, 547, 254, 550), P, P+3.4, N); wandlijst(g, 219, 254, 540.6, 548, P, 'r1.4+.8 o2+1.4 r1.4+.6', N); wandlijst(g, 194, 254, 602, 612, M, 'r7+2 o2-1.4', N)
    for d0 in (M+1, 92): steunbeer(g, [(254, 478), (262, 496), (262, 546), (267, 570), (267, 602), (270, 606), (270, 612), (254, 612)], d0, d0+7)
    snij(g, (219, 612, 270, 616), 98, GROND, GROND, P-2)


# ---- 2: basiliek met toren ----
def fig_2b(g):
    c, T = 150.5, 64
    def helft():
        snij(g, '78,1402 86,1405 86,1447 84,1452 84,1470 87,1478 74,1478 76,1470 78,1452', T, N, BAK); snij(g, '113,1368 121,1366 121,1386 123,1396 123,1431 116,1431 116,1399 113,1394', T, N); zijmuur(g, 116, 122, 1431, 1466, T, [spits(a, a+17, 1467, 1446, 1434) for a in (3, 23.5, 44)], N); snij(g, (86, 1466, c, 1470), T, N, BAK)
        snij(g, spits(c-32, c+32, 1412, 1412, 1355).difference(spits(c-27.4, c+27.4, 1413, 1412, 1360.6)).intersection(box(0, 0, c, 9e3)), T, WIT, BAK); [snij(g, spits(c-27.6, c+27.6, 1418, 1412, 1360.4).difference(spits(c-25, c+25, 1419, 1412, 1363.4)).intersection(box(0, 0, c, 9e3)), d+3, N, N, d) for d in (0, 20.5, 41, T-3)]
        snij(g, spits(86, 116, 1424, 1424, 1402).difference(spits(88.4, 113.6, 1425, 1424, 1405)), T, WIT, BAK); [g.draai(x, 1466, 1.3, [(0, 1), (2.4, .8), (3, 0), (36, 0), (38, 1), (40, 1)], -d, mat=N) for x in (112.6,) for d in (1.6, 21.8, 42.2, 62.4)]
        dakvlak(g, (c, 1320), (111, 1372), 1.6, 0, T, LEI); dakvlak(g, (117, 1373.4), (73, 1407), 1.6, 0, T, LEI); goot(g, 78, 1404, -1, T, 4, 3)
        for d in (.6, 20, 40, T-4.6): balk_(g, (c, 1325), (115, 1372), 3.4, d, d+4); balk_(g, (115, 1377.6), (81, 1403.6), 2.8, d, d+4); balk_(g, (111, 1401), (99, 1388), 2, d+.5, d+3.5); plak(g, (133, 1337, c, 1339.6), d+.4, d+3.6, HOUT); plak(g, (86, 1399.4, 114, 1402), d+.2, d+3.8, HOUT)
    beide(g, c, helft); [plak(g, (c-1.4, 1322, c+1.4, 1356), d+.8, d+3.2, HOUT) for d in (.6, 20, 40, T-4.6)]
    # achterwanden, orgelgalerij en deur
    k = spits(135.4, 165.6, 1420, 1410, 1377); plak(g, Polygon([(121, 1470), (121, 1364), (c, 1324), (180, 1364), (180, 1470)]), T, T+3, WIT, [k, (145, 1444, 156, 1466), poort(147, 154, 1357, 1346)]); [g.lijst([(c-w, 1420), *spitslijn_(c, w, 1410, top), (c+w, 1420)], 'r1.6+1.4 o1.4+.6', -T, 0, N, .5) for w, top in ((15.4, 1376.6), (21, 1369))]
    plak(g, (86, 1399, 116, 1470), T, T+3, WIT, [spits(92, 110, 1448, 1424, 1411)]); kerkraam(g, 101, 9, 1448, 1424, 1411, T, 2, 5); plak(g, (185, 1399, 215, 1470), T, T+3, WIT); g.lijst([(188, 1466), *spitslijn_(201, 13, 1424, 1406), (214, 1466)], 'r1.2+1 o1.2+.6', -T, 0, N, .5); plak(g, (190, 1449, 196, 1466), T-8, T-2, NOTEN); vakken(g, T-8, (190.6, 1450, 195.4, 1457), (190.6, 1458, 195.4, 1465), l='r.8+.5', mat=NOTEN)
    F = T-19; B = [spits(x-9, x+9, 1467, 1446, 1435) for x in (130.6, c, 170.4)]; plak(g, box(121, 1430, 180, 1466).difference(unary_union(B)), F, F+3, N); [g.lijst([(x-9, 1464), *spitslijn_(x, 9, 1446, 1435), (x+9, 1464)], 'r1+.8 o1+.5', -F, 0, N, .5) for x in (130.6, c, 170.4)]; plak(g, (121, 1430, 180, 1433), F, T, N); plak(g, (121, 1418, 180, 1431), F+.6, F+2.4, N, [Point(125+i*5.1, 1425).buffer(2, 8) for i in range(11)]); wandlijst(g, 121, 180, 1416.6, 1419.6, F+.6, 'r1+.6 o1+.6', N); wandlijst(g, 121, 180, 1430, 1433.4, F, 'r1.4+.8 o1.4+.8', N); g.deur((145, 1444, 156, 1466), 2, ((0, .46), (.52, 1)), -T-.8, NOTEN, 1.6, 'o.8+.5')
    # toren achter het schip
    D = T+31; U = 28
    def zijde(h):
        O = [spits(x-5, x+5, 1322, 1287, 1277) for x in (-6.6, 6.6)]; plak(h, box(-U, 1271, U, 1400).difference(unary_union(O)), 0, 4, N); plak(h, unary_union(O), 7, 8, N)
        for x, q in zip((-6.6, 6.6), O): h.lijst([(x-5, 1322), *spitslijn_(x, 5, 1287, 1277), (x+5, 1322)], 'r.9+.8 o.9+.5', 0, 0, N, .5); [plak(h, box(x-5, y, x+5, y+3.6).intersection(q), .8+(i % 2)*.01, 3, LEI) for i, y in enumerate(np.arange(1279, 1320, 5.4))]
        wandlijst(h, -U, U, 1269, 1275, 0, 'r1.4+.8 o2+1.4 r1.6+.8', N); wandlijst(h, -U, U, 1338, 1343, 0, 'r1.4+.8 o2+1.4 r1.4+.6', N); [plak(h, (s*U-(6 if s > 0 else 0), y0, s*U+(0 if s > 0 else 6), 1400), -u, 0, N) for s in (-1, 1) for y0, u in ((1300, 2.4), (1342, 4.6))]
        plak(h, Polygon([(-17, 1271), (0, 1243), (17, 1271)]).difference(Polygon([(-12, 1268.6), (0, 1249), (12, 1268.6)])), 6, 8.4, N); plak(h, Polygon([(-15, 1271), (0, 1246), (15, 1271)]), 8.4, 10, LEI)
    wanden(g, c, U, zijde, VIER, -D); romp(g, c, 8, [(18, 1242), (19.6, 1271)], N, 0, -D); naald(g, c, D, 1243, 1086, 18, 8, LEI, 0); romp(g, c, 8, [(19.4, 1240), (19.4, 1243.4)], N, 0, -D); romp(g, c, 8, [(12.4, 1138), (12.8, 1141)], STAAL, 0, -D)
    g.draai(c, 1088, 1, [(0, 0), (2, 1.6), (4, 1.2), (5, 0), (9, -.2), (10, 1), (11, 1), (12, -.2), (23, -.4)], -D, mat=STAAL); plak(g, (c-5, 1075, c+5, 1076.6), D-.7, D+.7, STAAL); [pinakel(g, c+a*(U-5), D+e*(U-5), 1271, 1219, 3.6) for a in (-1, 1) for e in (-1, 1)]
    # dwarsschip rechts, met puntgevel
    V, W, M = 22, 74, 48; O = spits(223, 243, 1450, 1400, 1386); plak(g, box(222, 1372, 252, 1470).difference(O), V, V+4, N); kerkraam(g, 233, 10, 1450, 1400, 1386, V, 2, 6); plak(g, Polygon([(186, 1372), (222, 1372), (222, 1404), (190, 1378)]), V, V+4, N); plak(g, (190, 1372, 252, 1470), W-3, W, N, [box(0, 1398, 222, 9e3)]); langs(g, [(V, 1470), (V, 1370), (M, 1317), (W, 1370), (W, 1470)], 250, 254, N); langs(g, Polygon([(V-2, 1372), (M, 1313.6), (W+2, 1372), (W-1, 1372), (M, 1319), (V+1, 1372)]), 249, 255.4, N); pinakel(g, 252.4, M, 1318, 1301, 2.4)
    rijdak(g, (188, V-3, 1373), (249, V-3, 1373), (249, M, 1319), (152, M, 1319), 9, LEI); rijdak(g, (188, W+3, 1373), (249, W+3, 1373), (249, M, 1319), (152, M, 1319), 5, LEI); wandlijst(g, 188, 250, 1369, 1375, V, 'r1.4+.8 o2+1.4 r1.6+.8', N); naald(g, 190, M, 1322, 1297, 4, 8, LEI, 1.6); wandlijst(g, 222, 254, 1451, 1455, V, 'r1.4+.8 o1.4+.8', N); wandlijst(g, 222, 254, 1464, 1470, V, 'r4+1.6 o1.6-1', N)
    for d0 in (V+1, W-8): steunbeer(g, [(254, 1376), (260, 1382), (260, 1400), (264, 1408), (264, 1438), (267, 1444), (267, 1470), (254, 1470)], d0, d0+7)
    [plak(g, (x, 1376, x+3, 1470), V-3, V, N) for x in (246, )]; snij(g, (223, 1470, 270, 1473), W+4, GROND, GROND, V-6); snij(g, (55, 1470, 76, 1473), 60, GROND, GROND); steunbeer(g, [(78, 1405), (70, 1420), (70, 1450), (62, 1456), (62, 1470), (78, 1470)], 25, 31); plak(g, Polygon([(76, 1408), (76, 1376), (112, 1376)]), T-4, T, N); pinakel(g, 77, T-2, 1376, 1361, 2)


# ---- 3: kerk met een koepeltoren op de kruising ----
def fig_3a(g):
    c, M, T = 498, 62, 124; W = BAK; lisene = lambda x, d, y0, y1, w=4: (plak(g, (x-w, y0, x+w, y1), d-2.4, d, W), [plak(g, (x-w-.5, y, x+w+.5, y+4.4), d-3.2, d-.2, N) for y in np.arange(y0+1, y1-3, 9.6)])
    # voorgevel links van de as
    B = (336, 390, 444); G = [poort(x-15, x+15, 572, 529) for x in B]; plak(g, box(305, 505, c, 612).difference(unary_union([*G, poort(484, c+1, 572, 529).intersection(box(0, 0, c, 9e3)), box(485, 583, c, 612)])), 0, 6, W); langs(g, box(6, 505, T, 612), 305, 311, W); plak(g, (305, 505, 365, 612), T-6, T, W)
    for x in B: kerkraam(g, x, 15, 572, 529, 514, 0, 3, 5, 0, 'r1.4+1 o1.4+.6'); [g.knop(x+a, 522, 2.8, 't1+.8 k1-.6', -1.4, N) for a in (-5, 5)]
    k = poort(484, 512, 572, 529).intersection(box(0, 0, c, 9e3)); plak(g, k.difference(unary_union([poort(486, 490.4, 571, 531), poort(492, 496.4, 571, 531), Point(493, 522).buffer(2.6)])), 1.4, 3.4, N); plak(g, k.buffer(-.2), 2.2, 2.6, GLAS)
    for x in (308, 362, 418, 470): lisene(x, 0, 505, 612)
    for y0, y1 in ((579, 585), (590, 594), (598, 602), (606, 612)):
        for a, e in ((304, 366), (412, 484)): plak(g, (a, y0, e, y1), -2.8, 0, N)
    [banden(g, a, e, 0, (572, 577, 'r1.2+.8 o1.6+1.2 r1+.4'), mat=N) for a, e in ((304, 484),)]; wandlijst(g, 303, c, 496, 508, 0, 'r2+1 r3+.4 o3+2.4 r2+1.6 o2+1.4', N); g.tanden(306, c-1, 503, 506.4, 40, 3, 2.4, .5)
    # laag voorportaal links en de ingang in de toren
    P = -26; plak(g, box(366, 577, 412, 612).difference(poort(373, 407, 598, 596, 581)), P, P+4, W); g.raam(poort(373, 407, 598, 596, 581), 5, 1, 1.6, -P-1.4, HOUT, 1.1); g.lijst([(373, 598), (373, 596), *cirkelboog(390, 596, 17, 180, 0, 15)[1:-1], (407, 596), (407, 598)], 'r1.4+1 o1+.5', -P, 0, N, .5)
    langs(g, box(P+4, 577, -.1, 612), 366, 370, W); langs(g, box(P+4, 577, -.1, 612), 408, 412, W); plak(g, Polygon([(374, 572), (390, 541), (406, 572)]), P-1, P+3, W); plak(g, Polygon([(371, 574), (390, 537), (409, 574), (405, 574), (390, 545), (375, 574)]), P-2.4, P+3.4, N); plak(g, Polygon([(384, 566), (390, 554), (396, 566)]), P-1.6, P-.9, GLAS); [dakvlak(g, (390, 540), (x, 575), 1.4, P+2, -.4, LEI) for x in (373, 407)]; dakvlak(g, (389, 566), (366, 577), 1.2, P-2, -.4, LEI); dakvlak(g, (391, 566), (412, 577), 1.2, P-2, -.4, LEI); wandlijst(g, 365, 413, 572, 579, P, 'r1.4+.8 o2+1.4 r1.6+.8', N); plak(g, (366, 600, 412, 612), P-1.4, P, N)
    Q = -14; plak(g, (474, 566, c, 612), Q, -.1, W, [(486, 584, c+1, 613)]); g.deur((486, 584, c, 612), 1, ((0, .3), (.36, .64), (.7, 1)), -Q-1.4, NOTEN, 2); g.lijst([(486, 612), (486, 584), (c, 584)], 'r1.6+1.2 o1.2+.6', -Q, 0, N, .5); g.kroon(470, c, 578, 'r1.4+.6 r3 o2+1.8 r1.4+1.4', -Q, None, 14, N, rechts=0); [plak(g, (x-2, 580, x+2, 612), Q-2.4, Q, N) for x in (478, )]; plak(g, Polygon([(476, 570), (486, 558), (c, 554), (c, 570)]), Q, Q+3, N); [pinakel(g, x, Q+2, 571, 553, 1.8) for x in (476, 486)]
    # kruisgevel met roosvenster
    F = -9; q = Polygon([(420, 500), (420, 486), (466, 402), (c, 402), (c, 500)]); ros = Point(c, 450).buffer(13.4, 24); plak(g, q.difference(ros), F, F+4, W); balk_(g, (416, 490), (468, 397), 4, F-1.6, F+5, N); [plak(g, box(400, y, c, y+2).intersection(q).difference(Point(c, 450).buffer(17)), F-.8, F, N) for y in (411, 437, 463, 484)]; [(plak(g, box(x-3, 402, x+3, 500).intersection(q), F-1.6, F, W), [plak(g, (x-3.4, y, x+3.4, y+4), F-2.2, F-.2, N) for y in np.arange(404 if x > 460 else 494, 497, 9.6)]) for x in (470,)]
    g.lijst([(c+13.4*math.cos(t), 450-13.4*math.sin(t)) for t in np.linspace(-math.pi/2, -3*math.pi/2, 25)], 'r2+1.6 o1.4+.8', -F, 0, N, .5); plak(g, ros.intersection(box(0, 0, c, 9e3)), F+2.6, F+3, GLAS); [balk_(g, (c, 450), (c-13.2*math.cos(a), 450-13.2*math.sin(a)), 1.4, F+1, F+3.4, N) for a in np.linspace(-1.35, 1.35, 5)]; plak(g, Point(c, 450).buffer(3.4).intersection(box(0, 0, c, 9e3)), F+.6, F+3.4, N); g.balusters(424, 496, 17, 496, 486, 1.3, None, -F+1.6, N); plak(g, (420, 496, c, 499), F-3, F, N); plak(g, (446, 471, 456, 477), F-.6, F+.4, LEI)
    vlak3(g, [(419, F, 487), (466, F, 401), (466, M-34, 401), (419, 4, 487)], 1.6, LEI, 1.6); plak(g, (420, 486, c, 500), F+4, .1, W)
    langs(g, [(6, 611), (6, 508), (F+4, 500), (F+4, 404), (M, 404), (T, 498), (T, 611)], c-5, c-.3, WIT)
    # hoofddak met schilden, links van leien en rechts van binnen gezien
    y0, y1 = 497, 403; rijdak(g, (318, -4, y0), (424, -4, y0), (c, M, y1), (362, M, y1), 15, LEI); vlak3(g, [(318, -4, y0), (318, T+4, y0), (362, M, y1)], 1.8, LEI, 1.8); balk_(g, (362, y1-1), (468, y1-1), 3, M-1.5, M+1.5, LOOD); g.draai(362, 403, 1, [(0, .6), (3, .2), (11, -.6)], -M, mat=STAAL)
    vlak3(g, [(318, T+4, y0), (686, T+4, y0), (636, M, y1), (362, M, y1)], 1.8, LEI, 1.8); vlak3(g, [(686, T+4, y0), (686, M, y0), (636, M, y1)], 1.8, LEI, 1.8); vlak3(g, [(c, M-14, 424), (642, M-14, 424), (636, M, y1), (c, M, y1)], 1.6, LEI, 1.6); g.draai(636, 403, 1, [(0, .6), (3, .2), (11, -.6)], -M, mat=STAAL)
    langs(g, [(M-34, 495), (M-34, 455), (M, 449), (M+34, 455), (M+34, 495)], 304, 310, W); plak(g, (303, 449, 311, 498), M-36, M-30, W); [vlak3(g, [(311, M+s*30, 494), (324, M+s*30, 494), (344, M, 449), (311, M, 449)], 1.4, LEI, 1.4) for s in (-1, 1)]; pinakel(g, 308, M, 450, 430, 3); [balk_(g, (311, 440), (320, 449), 3, M-2, M+2, N)]
    # rechterhelft, opengesneden in de nok
    snij(g, (c, 611, 692, 618), T, N, BAK, M); snij(g, '690,498 697,498 697,612 700,622 686,622 689,612', T, W, BAK, M); snij(g, '689,436 697,430 697,498 689,498', M+34, W, BAK, M)
    E = [boogvlak(x, 14, 572, 529, 514) for x in (556, 611, 664)]; plak(g, box(c, 498, 690, 611).difference(unary_union([*E, box(c, 516, 512, 572), box(600, 582, 621, 599)])), T, T+6, WIT); [kerkraam(g, x, 14, 572, 529, 514, T, 3, 5, 0, 'r1.4+1 o1.4+.6') for x in (556, 611, 664)]; g.raam((c, 516, 512, 572), 2, 4, 1.6, -T-1.4, HOUT, 1.1); g.raam((600, 582, 621, 599), 4, 1, 1.6, -T-1.4, HOUT, 1.1); deur_96(g, (671, 583, 684, 611), T-1.8, 2, ((0, .3), (.38, 1)), 1, NOTEN, uit=1.2, stijl=2)
    plak(g, (c, 577, 690, 581), T-26, T, HOUT); wandlijst(g, c, 690, 576, 582, T-26, 'r1.4+.8 o2+1.2 r1.6+.8', HOUT); [g.draai(x, 611, 1.6, [(0, 1), (2, .6), (3, 0), (26, -.2), (28, 1), (30, 1.4)], -T+23, mat=HOUT) for x in (526, 586, 634)]; wandlijst(g, c, 690, 496, 505, T, 'r1.6+.8 o2+1.4 r2.4+.8 o1.4+1', HOUT)
    for i in range(24): x = 520+i*6; [plak(g, (x, 600, x+1.2, 611), d, d+18, NOTEN) for d in (M+6, M+30)]; [plak(g, (x-3.4, 605.4, x, 606.6), d, d+18, NOTEN) for d in (M+6, M+30)]
    f = lambda d: y0+(y1-y0)*(T+4-d)/(T+4-M)
    for y in (428, 453, 474, 492): d = T+4-(T+4-M)*(y0-y)/(y0-y1); ligger(g, (c, d, y+3), (636+50*(y-y1)/(y0-y1), d, y+3), 3, 3.4, HOUT, .5)
    for x in (526, 554, 581, 608, 634): ligger(g, (x, M+1, 408), (x, T+1, 499), 3.6, 4, HOUT); x not in (554, 608) and g.draai(x, 533, 1, [(0, 0), (2, 1), (4, .4), (34, .6)], -T+3, mat=HOUT)
    ligger(g, (636, M+1, 407), (684, M+1, 498), 4, 4.4, HOUT)
    for x0, y, x1, z in ((574, 512, 540, 428), (687, 520, 642, 428)): steel(g, vloei([(x0, y), (x0-9, y-34), (x1+14, z+14), (x1-8, z)], 7), 2.6, 2.2, -M-8, 1, HOUT)
    b = [(c+62*math.cos(t), 500-70*math.sin(t)) for t in np.linspace(math.pi/2, 0, 15)]; o = [(c+58.6*math.cos(t), 500-66.6*math.sin(t)) for t in np.linspace(0, math.pi/2, 15)]; [plak(g, Polygon([*b, *o]), d, d+4, HOUT) for d in (M+12, M+36, T-8)]
    # toren op de kruising
    n = -M; romp(g, c, 4, [(32, 383), (32, 403)], N, 0, n); romp(g, c, 4, [(35, 378), (35, 380), (33, 383), (32, 385)], N, 0, n); wanden(g, c, 32, lambda h: [plak(h, Polygon(ovaal(x, 393, 4, 1.8)[:-1]), -.6, .4, LEI) for x in (-22, 0, 22)], VIER, n)
    wanden(g, c, 29, lambda h: (h.balusters(-25, 25, 11, 377, 368, 1.3, None, 0, N), plak(h, (-28, 366, 28, 368.4), -1.6, 1.6, N), plak(h, (-28, 377, 28, 379), -1.6, 1.6, N)), VIER, n); [pinakel(g, c+a*28, M+e*28, 378, 340, 3, N) for a in (-1, 1) for e in (-1, 1)]
    romp(g, c, 8, [(17, 347), (18, 356), (24, 372), (26, 379)], LOOD, 0, n); romp(g, c, 8, [(14.6, 296), (14.6, 348)], LOOD, 0, n); romp(g, c, 8, [(20, 345), (20, 348)], N, 0, n); romp(g, c, 8, [(20.6, 294), (20.6, 297), (18.6, 299), (18.6, 303)], N, 0, n); om = [(c+20.4*math.sin(math.radians(22.5+45*i)), M-20.4*math.cos(math.radians(22.5+45*i))) for i in range(8)]; [g.draai(x, 346, 1.7, [(0, .8), (3, .6), (4, 0), (38, -.2), (40, .8), (43, 1)], -d, mat=N) for x, d in om]
    wanden(g, c, 14.6, lambda h: ([plak(h, (-4.4, y, 4.4, y+2.2), -.8, .2, N) for y in np.arange(320, 344, 4)], h.knop(0, 313, 3.4, 't1+.8 k1.6+.4', 0, N), h.lijst([(-4.8, 344), (-4.8, 318), (4.8, 318), (4.8, 344)], 'r1+.8', 0, 0, N, .4)), ACHT_8, n)
    romp(g, c, 8, [(9.4, 246), (10.4, 258), (13, 270), (18, 281), (25.6, 291), (26, 293)], LOOD, 0, n); [g.draai(c+27*math.sin(math.radians(a)), 291, 1.2, [(0, 0), (4, -.4), (12, -.2), (14, .8), (16, .3), (22, -1)], -M+27*math.cos(math.radians(a)), mat=KOPER) for a in (45, 135, 225, 315, 0, 90, 270)]
    romp(g, c, 8, [(12.6, 241), (12.6, 243), (10.6, 246)], N, 0, n); romp(g, c, 8, [(6.4, 212), (6.4, 242)], LOOD, 0, n); [g.draai(c+9.6*math.sin(math.radians(22.5+45*i)), 241, 1.1, [(0, .6), (2, 0), (25, -.1), (27, .7), (30, .7)], -M+9.6*math.cos(math.radians(22.5+45*i)), mat=N) for i in range(8)]; romp(g, c, 8, [(12, 208), (12, 210), (10.4, 212)], N, 0, n)
    g.draai(c, 208, 11, [(0, 0), (4, -1), (9, -2.6), (13, -6), (15, -9), (17, -7.8), (20, -7.4), (24, -9), (32, -9.6), (37, -8.8), (41, -9.8), (54, -10), (57, -8.6), (60, -10), (82, -10.6)], -M, mat=LOOD); [plak(g, Polygon([(c+r*math.cos(math.radians(a+b)), 143-r*math.sin(math.radians(a+b))) for a in range(0, 360, 60) for r, b in ((6, 0), (2.4, 30))]), M-.6, M+.6, KOPER)]
    snij(g, (300, 612, c, 616), T, GROND, GROND, P-6); snij(g, (697, 612, 716, 616), T, GROND, GROND, M)


# ---- 6: kerk met de toren boven het koor ----
def fig_6a(g):
    c, T = 844, 112
    def helft():
        snij(g, '757,490 770,490 770,511 759,511 759,494 757,494', T, WIT); zijmuur(g, 759, 770, 511, 554, T, [box(a, 510, e, 555) for a, e in ((-1, 14), (36, 58), (80, 102))]); [zijraam(g, 764, max(0, a), e, 512, 553, 1 if a < 0 else 2, 4, 1.8, 1.1) for a, e in ((-1, 14), (36, 58), (80, 102))]; snij(g, '759,554 771,554 771,608 773,620 758,620 760,608', T, WIT); snij(g, (755, 608, 760, 614), T, N, N)
        # galerij met oplopende banken
        for x0, x1, y in ((770, 781, 566), (781, 791, 570), (791, 803, 574)): snij(g, (x0, y, x1, 578), T, HOUT, KOPS); balk_(g, (x1-3.4, y), (x1-2, y-9), 1.4, .2, T, NOTEN); plak(g, (x1-9.4, y-5, x1-3, y-3.8), 0, T, NOTEN); [plak(g, (x1-8.6, y-3.8, x1-7.4, y), d, d+1.4, NOTEN) for d in (0, 34, 68, T-2)]
        snij(g, (770, 578, 803, 580), T, WIT, MORTEL); langs(g, box(0, 562, T, 575), 802, 804, HOUT); langs(g, box(0, 560.6, T, 563), 800.8, 805, NOTEN); [g.draai(802, 608, 1.8, [(0, 1), (2, .6), (3, 0), (25, -.2), (27, 1), (28.4, 1.4)], -d, mat=HOUT) for d in (6, 42, 78)]; plak(g, (771, 604, 802, 608), T-3, T, N); [plak(g, (x, 598, x+1.4, 608), 6, T-20, NOTEN) for x in (778, 788)]; [plak(g, (x-6, 602.6, x, 603.8), 6, T-20, NOTEN) for x in (778, 788)]
        # kap: dubbele spantbenen, hanenbalk en stijlen op de trekbalk
        dakvlak(g, (c, 426), (755, 489), 1.8, 0, T, LEI); gording(g, (c-6, 433.4), (764, 487.6), T, 6, 2.6)
        for d in (.6, 36, 72, T-4.6): balk_(g, (c, 433.4), (764, 489.6), 4, d, d+4); balk_(g, (806, 452), (806, 487), 3, d+.4, d+3.6); balk_(g, (806, 470), (784, 487), 2.2, d+.6, d+3.4); plak(g, (806, 461.6, c, 465), d+.2, d+3.8, HOUT); plak(g, (762, 487, c, 491), d-.2 if d > 1 else d-.5, d+4.2, HOUT)
        planken(g, 770, c, 484.6, 486.8, T, 8, HOUT, 6); snij(g, (770, 492.4, c, 494.6), T, HOUT, KOPS); [plak(g, (770, 494.6, c, 498), d, d+3.4, HOUT) for d in (0, 36, 72, T-3.4)]
        # achterwand: omlijst vak, vierpas en de koorboog
        wandlijst(g, 770, 806, 495, 501, T, 'r1.4+.8 o2+1.4 r1.6+.8', N); vakken(g, T, (773, 502, 800, 556), l='r2+1.2 o2+.8 r1.4-.6', mat=N); rozet4(g, 812, 509, 5, T); g.pilaster(804.6, 808.4, 608, 499, -T+2, 'r3+1 o1.4-.8', 'r1+.6 o2+1 r1.4+.6', 0, T+2, N)
        plak(g, (816.6, 568, 830, 596), T+22, T+24, WIT); vakken(g, T+22, (818, 570, 829, 592), mat=N)
    beide(g, c, helft); [plak(g, (c-2, 430, c+2, 503), d-.4 if d > 1 else d-.6, d+4.4, HOUT) for d in (.6, 36, 72, T-4.6)]; [g.draai(c, 508, 1, [(0, 0), (2, 1.4), (5, 1.6)], -d-2, mat=HOUT) for d in (.6, 36, 72, T-4.6)]
    k = poort(c-28, c+28, 612, 543); plak(g, box(770, 484, 918, 608).union(Polygon([(757, 488), (c, 428), (931, 488)])).difference(k), T, T+4, WIT); [g.lijst([(c-w, 608), (c-w, 543), *cirkelboog(c, 543, w, 180, 0)[1:-1], (c+w, 543), (c+w, 608)], l, -T, 0, N, .5) for w, l in ((28, 'r2.4+1.2 o1.6+.6'), (33, 'r1.6+1 o1.4+.5'), (36.4, 'r1.2+.8'))]
    # koornis met kleine vensters, de ribben, altaar en preekstoel
    A = T+24; V = [boogvlak(x, 3.6, 560, 541, 537.4) for x in (c-19, c, c+19)]; plak(g, box(c-29, 500, c+29, 608).difference(unary_union(V)), A, A+3, WIT); [kerkraam(g, x, 3.6, 560, 541, 537.4, A, 1, 3, 0, 'r1+.8') for x in (c-19, c, c+19)]; plak(g, k.buffer(2).difference(k).difference(box(0, 608, 9e3, 9e3)), T+4, A, WIT); [steel(g, vloei([(c+s*16, 562), (c+s*15.4, 542), (c+s*11, 526), (c+s*3, 516)], 6), 1, .8, -A+1, 1, N) for s in (-1, 1)]; wandlijst(g, c-28, c+28, 561, 568, A, 'r1.4+.8 o2+1.4 r1.6+.8', N)
    for i, d in enumerate((T-26, T-20, T-14)): plak(g, (c-44+i*6, 608-3*(i+1), c+44-i*6, 608-3*i), d, A, N)
    plak(g, (836, 590, 852, 599), T+8, T+18, MARMER); plak(g, (834.6, 588.4, 853.4, 590.4), T+7, T+19, MARMER); plak(g, (843.2, 566, 844.8, 588.4), T+12, T+13.4, KOPER); plak(g, (838, 572, 850, 573.4), T+12, T+13.4, KOPER); [borstwering(g, a, e, 593, 599, T-10, 6, N, .8, 1) for a, e in ((818, 833), (855, 870))]
    romp(g, 811, 8, [(6.4, 561), (6.4, 563), (5.4, 565), (5.4, 575), (6, 577), (2, 583), (.5, 586)], NOTEN, 0, -T+9); wandlijst(g, 806, 882, 540, 543.6, T-1, 'r1.4+1 o1.4+.8', HOUT); planken(g, 771, 917, 608, 610, T, 8, HOUT); snij(g, (771, 610, 917, 613), T+26, N, BAK)
    # de toren achter het dak; op de plaat aan de bovenkant afgebroken
    F = T+6; q = Polygon([(807, 386), (829, 386), (829, 398), (859, 398), (859, 386), (881, 386), (881, 484), (807, 484)]); plak(g, q.difference(Point(c, 415).buffer(9.4, 24)), F, F+6, WIT); [langs(g, box(F+6, 386, F+66, 484), a, a+6, WIT) for a in (807, 875)]; plak(g, (807, 386, 881, 484), F+66, F+72, WIT); [plak(g, (a, 386, a+5, 486), F-3, F, N) for a in (805, 878)]; [wandlijst(g, a, e, 394, 401, F, 'r1.4+.8 o2+1.4 r1.6+.8', N) for a, e in ((805, 829), (859, 883))]
    g.lijst(ovaal(c, 415, 9.4, 9.4), 'r3+1.6 o2+1 r1.4+.6', -F, 0, N, .5); plak(g, Point(c, 415).buffer(9.4, 24), F+2.6, F+3, GLAS); [balk_(g, (c-9.2*math.cos(a), 415-9.2*math.sin(a)), (c+9.2*math.cos(a), 415+9.2*math.sin(a)), 1, F+1.6, F+3.6, N) for a in (0, math.pi/2)]
    for s in (0, 1): P = [(757, 480), (757, 474.6), (771, 474.6), (812, 446), (812, 450.6), (773, 479), (771, 480)]; plak(g, Polygon([(2*c-x if s else x, y) for x, y in P]), T+4.2, T+9, N); R = [(759, 490), (759, 480), (771, 480), (812, 451), (812, 490)]; plak(g, Polygon([(2*c-x if s else x, y) for x, y in R]), T+4.4, T+8, WIT)


@blad(B_125, 'Kerken', (-20, 16), 1570)
def _(b, H):
    g = Gevel(b, H, B_125)
    for f in (fig_1a, fig_1b, fig_2a, fig_2b, fig_3a, fig_3b, fig_4, fig_5, fig_6a, fig_6b, fig_7): f(g)
