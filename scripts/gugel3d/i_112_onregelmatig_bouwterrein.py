"""Gugel, plaat III.17: gebouwen op onregelmatig bouwterrein. Zes plattegronden van huizen en paleizen op scheve hoeken, van boven gezien en op borsthoogte doorgesneden."""
import plan as _plan
from i_59_verschillende_vloeren import *
from plan import *

B_112 = '146L'


def arm(a, b, c, d, n):
    """Een scheve traparm van n treden, van de lijn a-b klimmend naar de lijn c-d: een lijst treden voor `trap` of `stoep`."""
    p = lambda u, v, t: (u[0]+(v[0]-u[0])*t, u[1]+(v[1]-u[1])*t); return [bordes(p(a, c, i/n), p(a, c, (i+1)/n), p(b, d, (i+1)/n), p(b, d, i/n)) for i in range(n)]


def kader(v, b, z, mat=NOTEN):
    """Een vlakke band van b breed langs de binnenkant van een vak of veelhoek, op vloerhoogte z: voor `extra`."""
    v = vlak_(v); return v.difference(v.buffer(-b, join_style=2)), z, z+.4, mat


def diep(g, naam, vak, laag=(), **k):
    """Als `plan`, met in `laag` [(vlak, hoogte, materiaal)] stukken vloer die lager liggen: een doorrit, een binnenplaats of een vestibule onder aan de trap."""
    z, grond, oud = k.get('vloer', 3), k.get('grond', VLOER_), _plan.zet_; al = unary_union([vlak_(v) for v, *_ in laag])

    def zet(g, q, z0, z1, mat, klein=.4):
        vloer = not z0 and (abs(z1-z) < .01 or abs(z1-z-.25) < .01) and mat in (grond, N); streep = abs(z0-z) < .01 and abs(z1-z-.35) < .01
        if streep or (q.area < 120 and klein > .3): q = q.buffer(-.3, join_style=2).buffer(.3, join_style=2).simplify(.3)  # geen flinters langs de muur
        if (vloer or streep) and q.intersects(al):
            for v, h, m in laag: oud(g, q.intersection(vlak_(v)), 0 if vloer else h, h if vloer else h+.35, m if vloer else mat, klein)
            q = q.difference(al)
        oud(g, q, z0, z1, mat, klein)
    _plan.zet_ = zet
    try: return plan(g, naam, vak, **k)
    finally: _plan.zet_ = oud


def oploop(delen_, z0, z1, mat=N):
    """Traptreden die van hoogte z0 naar z1 klimmen, voor `extra`: voor een tweede arm die op een bordes begint."""
    q = [t for d in (delen_ if isinstance(delen_, list) else [delen_]) for t in steek(d, box(d[1], d[2], d[3], d[4]))]; return [(v, 0, z0+(z1-z0)*(i+1)/len(q), mat) for i, v in enumerate(q)]


def banken(v, nx, ny, kant, z, m=17.8, mat=NOTEN):
    """Schoolbanken in een vak, nx naast en ny achter elkaar: tafel met schot en zitting, de tafel aan de kant `kant` (< > ^ v) waar de leerling naar kijkt; m is het aantal millimeters in een meter."""
    x0, y0, x1, y1 = v; uit = []; b, d = (x1-x0)/nx, (y1-y0)/ny; t, s, e = z+.74*m, z+.44*m, max(.45, .05*m)
    for i in range(nx):
        for j in range(ny):
            q = lambda f0, f1, r=.05: {'<': (f0, r, f1, 1-r), '>': (1-f1, r, 1-f0, 1-r), '^': (r, f0, 1-r, f1), 'v': (r, 1-f1, 1-r, 1-f0)}[kant]; w = lambda *c: tuple(round(o+k*n, 2) for o, k, n in zip((x0+b*i, y0+d*j)*2, q(*c), (b, d)*2))
            uit += [(w(.05, .5), t-e, t, mat), (w(.08, .17, .1), z, t-e, mat), (w(.62, .92), s-e, s, mat), (w(.74, .83, .12), z, s-e, mat)]
    return uit


def tafel(v, z, m=8, mat=HOUT):
    """Een tafel met blad en vier poten in een vak, op vloerhoogte z; m is het aantal millimeters in een meter."""
    x0, y0, x1, y1 = v; t, e, p = z+.75*m, max(.5, .06*m), max(.6, .07*m); return [(v, t-e, t, mat)]+[((x, y, x+p, y+p), z, t-e, mat) for x in (x0+.3, x1-p-.3) for y in (y0+.3, y1-p-.3)]


def balie(v, z, m=8, mat=HOUT):
    """Een dichte kast, toonbank of werktafel langs de muur: een romp met een overstekend blad."""
    q = vlak_(v); t = z+.85*m; return [(q.buffer(-.4, join_style=2), z, t-.5, mat), (q, t-.5, t, NOTEN)]


def nest(vakken, z, mat=N):
    """Een stoep van in elkaar liggende treden, van buiten naar binnen, samen tot hoogte z."""
    q = [vlak_(v) for v in vakken]+[Polygon()]; return [(q[i].difference(q[i+1]), 0, z*(i+1)/len(vakken), mat) for i in range(len(vakken))]


def tribune(cx, cy, r0, r1, vakken, n, z, dz, m=8, mat=NOTEN):
    """Een amfitheater van n oplopende rijen tussen de stralen r0 en r1; `vakken` zijn de stukken tussen de gangpaden als (begin, eind) in graden (0 is rechts, met de klok mee)."""
    d = (r1-r0)/n; uit = [(boogmuur(cx, cy, r0+i*d, r0+(i+1)*d, vakken[0][0], vakken[-1][1]), 0, z+i*dz, HOUT) for i in range(1, n)]
    for a, b in vakken:
        for i in range(n):
            r, y = r0+i*d, z+i*dz; uit += [(boogmuur(cx, cy, r+.05, r+.12*d+.2, a, b), y, y+.68*m, mat), (boogmuur(cx, cy, r+.05, r+.45*d, a, b), y+.68*m, y+.74*m, mat), (boogmuur(cx, cy, r+.6*d, r+.92*d, a, b), y, y+.42*m, mat)]
    return uit


def zaal(vakken, n, kant, z, dz=0., m=8, op=None, mat=NOTEN):
    """Rijen banken naast elkaar (`vakken`), n achter elkaar en kijkend naar `kant`; met dz loopt elke rij verder op, en `op` is het hele vak van die oplopende vloer."""
    uit = []
    for i in range(n):
        f = lambda v: {'^': (v[0], v[1]+(v[3]-v[1])*i/n, v[2], v[1]+(v[3]-v[1])*(i+1)/n), 'v': (v[0], v[3]-(v[3]-v[1])*(i+1)/n, v[2], v[3]-(v[3]-v[1])*i/n), '<': (v[0]+(v[2]-v[0])*i/n, v[1], v[0]+(v[2]-v[0])*(i+1)/n, v[3]), '>': (v[2]-(v[2]-v[0])*(i+1)/n, v[1], v[2]-(v[2]-v[0])*i/n, v[3])}[kant]
        if op and i and dz: uit.append((f(op), 0, z+i*dz, HOUT))
        for v in vakken: uit += banken(f(v), 1, 1, kant, z+i*dz, m, mat)
    return uit


def banden(v, xs, ys, b, z, mat=NOTEN):
    """Platte banden in een vloer, dwars door een vak: staande op de plaatsen xs en liggende op de plaatsen ys."""
    x0, y0, x1, y1 = v; q = unary_union([box(x-b/2, y0, x+b/2, y1) for x in xs]+[box(x0, y-b/2, x1, y+b/2) for y in ys]); return [(k, z, z+.4, mat) for k in delen(q)]


def gaten(p, q, dik, stukken):
    """Openingen in een scheve muur, voor `ramen` of `deuren`: de hartlijn loopt van p naar q, `stukken` zijn (begin, eind) in millimeters langs die lijn."""
    l = math.dist(p, q); f = lambda t: (p[0]+(q[0]-p[0])*t/l, p[1]+(q[1]-p[1])*t/l); return [list(LineString([f(a), f(b)]).buffer(dik/2, cap_style=2).exterior.coords)[:-1] for a, b in stukken]


def rijen(vakken, z, m=7.3, dz=0.):
    """Lokalen vol schoolbanken: per vak (x0, y0, x1, y1, aantal rijen, kijkrichting)."""
    return [t for *v, n, kant in vakken for t in zaal([tuple(v)], n, kant, z, dz, m)]


def fig_1(g):
    rand_1 = LineString([(234, 286.5), (262, 254.5)])
    plan(g, '1', (108, 128, 460, 480), dun=3.1, lijn=14, ramen=[(x0, 134, x1, 146.3) for x0, x1 in ((151, 178), (208.5, 235.5), (260.5, 287.5), (313, 340), (368, 395))]+[(113.7, y0, 126.3, y1) for y0, y1 in ((171.5, 199.5), (229, 256.5), (281.5, 307.5), (334, 360), (388.5, 413.5))],
        trap=[[wentel(234, 286.5, 7.6, 30, 228, 45, 10), *arm((239.6, 291.9), (258, 309), (267.4, 259.9), (287, 277), 7), wentel(262, 254.5, 7.6, 30, 45, -132, 10)]], bed=[(179.5, 297.5, 202, 339.5, 'r')], wis=[(178, 296, 201.5, 341), (100, 263, 110, 293)],
        extra=[(rand_1.buffer(8, 8).difference(rand_1.buffer(6.8, 8)), 0, 29.5, HOUT)])


def fig_2(g):
    hof_2 = Polygon([(362, 377), (412, 337), (463, 386), (440, 462), (362, 462)]).difference(Point(449, 427).buffer(44))
    diep(g, '2', (95, 185, 760, 588), dun=2.6, lijn=14, wis=[hof_2, (459, 192, 480, 212), (95, 185, 400, 235)], laag=[(hof_2.buffer(6), 1, HOF_)], raam=[(357.5, 430), (387, 468)], pot=[(365.5, 370)], trap=[wentel(449, 427, 17.3, 36.5, 160, 322, 16)], huis=[[(100, 575), (137, 545), (290, 392), (330, 384), (484, 232), (748, 515), (716, 575), (100, 575)]],
        ramen=[(625, 567.5, 657, 580), [(433, 347), (463, 379), (459, 383), (429, 351)], [(685, 442.2), (706, 464.8), (697.6, 472.6), (676.6, 450)], [(741, 537.5), (732.5, 555.5), (724.5, 551.7), (733, 533.7)]], extra=[(Point(449, 427).buffer(17, 10).difference(Point(449, 427).buffer(15.6, 10)), 0, 29.5, HOUT)])


def fig_3(g):
    plan(g, '3', (712, 112, 980, 445), dun=3.2, lijn=14, ramen=[[(725, 226), (739, 209.5), (746.5, 216), (732.5, 232.5)]], wis=[[(800.5, 258), (848, 239), (856.5, 253), (816, 269)], [(818, 276), (858.5, 259), (862.5, 280), (829, 294), (813, 296)]],
        trap=[[*arm((858.8, 257.6), (864, 281), (820, 274), (820, 299), 8), wentel(817, 272.5, 1, 34, 92, 218, 1), *arm((800, 259), (816, 270), (806, 253), (818, 268.5), 1), *arm((806, 253), (818, 268.5), (849, 237), (857.8, 254), 8)]],
        extra=[((787, 409, 904, 422), 0, 2, N), ([(850, 153), (914, 205), (973, 205), (973, 226), (905, 226), (840, 172)], 0, 2, N)])


J, K = [(93, 833.5), (99, 829.5), (107.5, 842), (101, 846)], [(115, 867.5), (121, 863.5), (130, 876.5), (123.5, 880.5)]
LICHT = [(195, 747), (201, 743), (211, 756), (205, 760)]
HUIS_4 = [(76, 800), (201, 729), (212, 757), (236, 741), (266, 741), (266, 723), (336, 723), (336, 717), (430, 717), (500, 717), (497, 735), (433, 945), (380, 948), (224, 947), (222, 940), (150, 905), (140, 902)]


def naast(v, dx=446.2): return [(x+dx, y) for x, y in v]


def fig_4a(g):
    i = Point(194.5, 900); a = [(380, 712), (425, 712), (425, 741), (434.2, 741), (434.2, 919), (425, 919), (419, 947), (378, 944), (378, 916), (366, 916), (366, 741), (380, 741)]
    diep(g, '4a', (62, 632, 562, 966), dun=3.2, lijn=14, overal=1, h=23, vloer=6, laag=[(a, 1, N)], huis=[HUIS_4, i.buffer(43)], ramen=[J, K, LICHT, boogmuur(194.5, 900, 38.5, 46.5, 102, 133)], deuren=[(360, 816.5, 366.2, 842.5), (434, 750, 440.5, 788), (434, 812.5, 440.5, 845)],
        wis=[i.buffer(38.2), (273.5, 804.5, 329.5, 853.5), (242.5, 866.5, 316.5, 936), (324, 866, 358.5, 936), (241.5, 804.5, 262.5, 857), (505, 780, 570, 960), (368, 806, 389, 854), (333, 806, 359.5, 854), [(442, 848), (455, 848), (452, 863), (444, 863)]],
        stoep=[[bordes((388, 812), (388, 847), (383, 853), (371, 853), (371, 806), (383, 806)), bordes((385, 814), (385, 845), (381, 850), (371, 850), (371, 809), (381, 809)), recht(341, 817, 382, 842, 11, '<')]],
        trap=[[recht(271, 750, 291, 778, 9, '^')], [recht(238.5, 758, 251, 781, 8, '^'), bordes(238.5, 740, 265.5, 758), recht(253, 758, 265.5, 781, 8, 'v')], [recht(339.5, 737.5, 349.5, 767, 11, '^'), bordes(339.5, 720, 361, 737.5), recht(351.5, 737.5, 361, 767, 11, 'v')],
              [recht(440.6, 846, 444.5, 853, 3, 'v'), wentel(447.7, 853, 2.6, (440.6, 853, 456, 864), 180, 0, 7), recht(451, 846, 455, 853, 3, '^')]], top=[13, 21.5, 21.5, 21.5],
        extra=[kader(i.buffer(36.5), 1.5, 6), kader(i.buffer(33.8), 3, 6), kader((275, 806, 328.5, 853), 4, 6), kader((244, 868, 316, 935), 3, 6), kader((326, 867.5, 357.5, 935), 2.5, 6), *(kader((242.5, y0, 261.5, y1), 1.5, 6) for y0, y1 in ((805.5, 818), (820.5, 838), (841, 856)))])


def fig_4b(g):
    i = Point(640.7, 900)
    plan(g, '4b', (510, 632, 1016, 966), dun=3.2, lijn=14, overal=1, huis=[naast(HUIS_4)[:-7]+[(951, 735), (884, 945), *naast(HUIS_4)[-5:]], i.buffer(43)], ramen=[naast(v) for v in (J, K, LICHT)]+[boogmuur(640.7, 900, 38.5, 46.5, 102, 133)],
        wis=[i.buffer(38.2), (692, 803.5, 805.5, 856), (691, 866.5, 808, 937), (818.5, 813, 885, 919), (500, 640, 565, 780), [(908, 815), (922, 815), (918, 840), (904, 836)]],
        trap=[[recht(720, 747.5, 737.5, 772, 8, '^'), bordes(720, 724.5, 738, 747.5), recht(738, 724.5, 764, 747.5, 9, '>'), bordes(764, 724.5, 781, 747.5), recht(764, 747.5, 781, 772, 8, 'v')],
              [recht(688.5, 758, 701, 781, 8, '^'), bordes(688.5, 740, 714.5, 758), recht(703, 758, 714.5, 781, 8, 'v')], [recht(787.5, 733.5, 798, 767, 11, '^'), bordes(787.5, 720, 810, 733.5), recht(800, 733.5, 810, 767, 11, 'v')]],
        extra=[kader(i.buffer(36.5), 1.5, 3), kader(i.buffer(33), 4, 3), kader((694, 805.5, 804, 855), 1.5, 3), kader((700, 810, 799, 848), 4.5, 3), kader((692.5, 867.5, 806.5, 936), 1.5, 3), kader((699.5, 873, 798.5, 928), 3.5, 3), kader((820, 814, 884, 917), 1.5, 3), kader((827, 822, 876, 908), 3.5, 3), kader((833, 829, 869.5, 843), 1.5, 3), kader((833, 847, 869.5, 881.5), 1.5, 3), kader((833, 887, 869.5, 901), 1.5, 3),
               (boogmuur(640.7, 900, 44, 54, 55, 178), 0, 3, N), (leuning(738.5, 748, 763.5, 772, 27)[0], 0, 27, HOUT)])


BUREN = [[(236, 1013), (239, 1013), (262, 1118), (286, 1232), (235, 1245)], [(301, 1013), (430, 1013), (441, 1082), (396, 1092), (403, 1132), (375, 1140), (378, 1178), (374, 1186), (316, 1198), (297, 1109), (316, 1105)], [(475, 1013), (727, 1013), (739, 1086), (485, 1141), (463, 1083), (488, 1076)],
         [(774, 1013), (838, 1013), (838, 1171), (801, 1171), (782, 1060)], [(801, 1219), (838, 1219), (838, 1470), (714, 1470), (768, 1350), (784, 1270)], [(235, 1351), (336, 1402), (402, 1388), (408, 1417), (449, 1409), (500, 1345), (553, 1366), (546, 1390), (672, 1446), (662, 1470), (235, 1470)]]
OPEN_5 = [[(351, 1051), (383, 1043), (391, 1086), (358, 1095)], [(506, 1063), (555, 1048), (554, 1040), (576, 1035), (579, 1052), (597, 1050), (602, 1094), (528, 1107), (525, 1090), (510, 1094)]]
HUIS_5 = [(334, 1196), (379, 1184), (376, 1142), (405, 1131), (399, 1092), (445, 1080), (433, 1013), (471, 1013), (484, 1072), (466, 1080), (482, 1138), (738, 1088), (756, 1160), (756, 1230), (744, 1280), (718, 1350), (670, 1441), (552, 1387), (562, 1366), (500, 1341), (446, 1406), (411, 1413), (404, 1388), (375, 1393), (369, 1362), (363, 1337)]


def fig_5(g):
    hoven = [[(537, 1147), (608, 1141), (612, 1203), (539, 1208)], [(380, 1188), (436, 1175), (444, 1221), (390, 1231)], [(424, 1277), (471, 1266), (481, 1307), (434, 1317)], [(538, 1259), (632, 1300), (606, 1356), (512, 1317)]]
    trappen = [[*arm((439.8, 1114), (440.9, 1122.9), (413, 1120.7), (414.2, 1127.3), 9), bordes((404.2, 1121.8), (413, 1120.7), (414.2, 1127.3), (405.5, 1129)), *arm((404.2, 1121.8), (413, 1120.7), (399.8, 1101.8), (409.8, 1100.7), 7), bordes((398.5, 1093), (407.6, 1090.7), (409.8, 1100.7), (399.8, 1101.8)), *arm((407.6, 1090.7), (409.8, 1097.3), (445.3, 1084.5), (446.4, 1091.8), 12)],
               [wentel(606, 1131.5, 3, 18, 172, 300, 11)], arm((617, 1141), (632.5, 1141), (617.5, 1125.5), (631, 1125.5), 6), [*arm((631.8, 1108.9), (631.8, 1117.8), (665, 1103.3), (666.2, 1113.3), 11), bordes((665, 1103.3), (676, 1101), (680, 1123), (669.5, 1126.6)), *arm((669.5, 1115.5), (669.5, 1126.6), (634, 1121), (634, 1130), 11)],
               [*arm((646.2, 1303), (656, 1306.7), (651.8, 1286.7), (661.8, 1291), 6), bordes((655, 1272.2), (668, 1278), (662, 1291), (649, 1285.5)), *arm((655, 1272.2), (651.8, 1281), (622.9, 1257.8), (619.7, 1266.7), 11), bordes((607, 1254), (622.9, 1257.8), (614, 1281), (600, 1284)), *arm((615.5, 1273), (613, 1281), (646, 1285.5), (641.8, 1296.7), 11)],
               [*arm((374, 1382), (384.5, 1379.5), (370, 1360), (381, 1357.5), 9)], [*arm((384.5, 1357), (396, 1354.5), (388, 1378.5), (398, 1376), 9)], [recht(494, 1152, 498.7, 1173, 11, 'v')], [wentel(498, 1322, 1.5, 7.5, 60, 300, 12)], [wentel(525, 1223, 1.5, 6, 0, 330, 10)]]
    treden_5 = [Polygon(q[1]).buffer(-1.2) for t in trappen for q in t if q[0] == 'vlak']; kern = vlak_(HUIS_5)
    d = diep(g, '5', (232, 1010, 840, 1472), dun=2.8, lijn=14, h=20, huis=[HUIS_5], laag=[(v, 1, HOF_) for v in hoven], top=[18.5, 18.5, 3, 18.5, 18.5, 18.5, 18.5, 18.5, 18.5, 18.5], trap=trappen,
        deuren=[(748.5, 1180, 757.5, 1195)], wis=[*(vlak_(v).buffer(-7) for v in BUREN), *(vlak_(v).buffer(4) for v in OPEN_5), *treden_5, [(722.9, 1144.4), (731.8, 1140), (741.8, 1144.4), (748.4, 1171), (749.5, 1197.8), (747.3, 1226.7), (734, 1237.8), (724, 1231), (727.3, 1197.8)], [(617.5, 1142), (633.5, 1141), (637, 1201), (620, 1203)], [(506, 1149), (523, 1147), (526, 1208), (510, 1210)]])
    romp = unary_union([Polygon(k.exterior) for k in delen(d['muur'].union(kern))]).buffer(.4)
    for v in BUREN: zet_(g, vlak_(v).difference(unary_union([romp, *(vlak_(o) for o in OPEN_5)])), 0, 7, BETON)       # de belendende gebouwen als lage blokken


@blad(B_112, 'Gebouwen op onregelmatig bouwterrein', (-20, 38), 1562, 1)
def _(b, H):
    g = Gevel(b, H, B_112)
    for f in (fig_1, fig_2, fig_3, fig_4a, fig_4b, fig_5): f(g)
