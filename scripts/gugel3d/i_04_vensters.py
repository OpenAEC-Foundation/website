"""Deel I, plaat 25 tot 29: vensteromlijstingen, vensterborstweringen en vensterbekroningen."""
from basis import *
from gevel import *
from i_03_friezen import lofwerk
from loof import *
from snede import *


class Raamhoek:
    """Een hoek van een vensteromlijsting: links gaat het werk de hoek om naar de muur, rechts is het afgesneden bij X.
    De profielen staan in de maten van het linker silhouet; `x0` is de buitenkant van de omlijsting, die U voor de muur staat."""
    def __init__(s, g, blad_, x0, X, U, onder, top=None, muur=26, wand=WIT):
        s.g, s.k, s.x0, s.X, s.U, s.o = g, blad_, x0, X, U, onder
        s.muur = (x0-muur, top, X, onder), wand

    def kroon(s, tekst, x0=None, U=None):
        p = volg(s.k, tekst, 9999, 1); y = p[-1][1]; x0 = s.x0 if x0 is None else x0; s.g.kroon(x0, s.X, y, [(y-b, x0-a) for a, b in reversed(p)], s.U if U is None else U, links=2, rechts=0, diep=1)

    def pad(s, *p):
        """Een hoeklijn van linksonder naar rechtsboven; met een oor zijn het vier punten in plaats van twee: (x, y) om en om."""
        q = [(p[0], s.o)]
        for i in range(0, len(p)-1, 2): q += [(p[i], p[i+1]), (p[i+2] if i+2 < len(p) else s.X, p[i+1])]
        return q

    def vlak(s, buiten, binnen, w=0, mat=N):
        """Een vlakke band tussen twee hoeklijnen, w achter de voorkant van de omlijsting."""
        a, e = s.pad(*buiten), s.pad(*binnen); s.g.vlak([*a, *reversed(e)], s.U+w, 1, mat)

    def rand(s, binnen, tekst, w):
        """Een geprofileerde band langs een hoeklijn; de leden lopen van de binnenkant naar buiten en beginnen op diepte w."""
        s.g.lijst(s.pad(*binnen), leden(tekst, w), s.U, 0, N, s.U+1)

    def donker(s, x, y, uit=-20):
        """De opening van het venster in de muur, met een donker vlak erachter."""
        s.g.vlak(s.muur[0], 0, 28, s.muur[1], [(x, y, s.X+1, s.o+1)]); s.g.vlak((x-4, y-4, s.X, s.o), uit, 27, LEI)


@blad('028L', 'Vensteromlijstingen: dertien typen en tien profielen op grote schaal', (-24, -7), 1527)
def _(b, H):
    B = '028L'; g = Gevel(b, H); b.X = 9e3
    def lijstwerk(bu, bi, uit=6, boog=0):
        """De omlijsting van een type met het raam; `boog` is de pijl van de gestippelde boog in de rechterhelft."""
        o = box(*bi); g.vlak(box(*bu).difference(o), uit, 2); g.raam(bi, 2, 3 if bi[3]-bi[1] > 90 else 2, 4, -12)
        if boog:
            m = (bi[0]+bi[2])/2; k = cirkelboog(m, bi[1]+boog, bi[2]-m, 90, 0, boog); g.vlak([*k, (bi[2], bi[1])], uit-3, 2); d = bi[1]-bu[1]; g.lint(cirkelboog(m, bu[1]+boog+d*.8, bu[2]-m, 88, 0, boog+d*.8), 1.1, uit, .8)
    def geveltop(x0, x1, cx, top, y, bx0, bx1, by, uit, half=0):
        """Schematisch fronton: een vlakke band langs de hellingen en een verdiept veld."""
        vak = box(cx if half > 0 else 0, 0, cx if half < 0 else 9e3, 9e3); g.vlak(Polygon([(x0, y), (cx, top), (x1, y)]).difference(Polygon([(bx0, y), (cx, by), (bx1, y)])).intersection(vak), uit+10, 0); g.vlak(Polygon([(bx0, y+.1), (cx, by), (bx1, y+.1)]).intersection(vak), uit, 0)
    # Typen 1 tot 3: gesloten omlijstingen.
    v1, v2, v3 = (105, 148, 177, 219), (106, 264, 178, 298), (266, 194, 337, 299)
    g.vlak((78, 122, 205, 240.5), 0, 26, WIT, [v1]); g.vlak((78, 241.5, 205, 313), 0, 26, WIT, [v2]); lijstwerk((93, 136, 189, 231), v1); lijstwerk((94, 251, 189, 310), v2); g.vlak((238, 166, 364, 313), 0, 26, WIT, [v3]); lijstwerk((254, 182, 348, 310), v3)
    # Typen 4 tot 7: op een doorgaande waterlijst.
    v = [(426, 180, 496, 303), (587, 163, 658, 303), (747, 161, 818, 303), (907, 158, 979, 303)]; g.vlak((382, 104, 1022, 311), 0, 26, WIT, v); g.kroon(382, 1022, 311, 'p2+8 r7', 0, links=0, rechts=0)
    lijstwerk((414, 168, 508, 303), v[0], 6, 26); lijstwerk((575, 151, 670, 303), v[1], 6, 26); lijstwerk((735, 150, 830, 303), v[2]); g.kroon(735, 830, 150, 'p10+9', 6, links=2, rechts=2); lijstwerk((895, 147, 992, 303), v[3], 6, 28); g.vlak((895, 134, 992, 147), 4, 1); g.kroon(895, 992, 134, 'p11+9', 6, links=2, rechts=2)
    # Typen 8 tot 13: met een kroonlijst, een geveltop, consoles of pilasters, op een plint.
    v = [(107, 411, 178, 551), (267, 412, 338, 551), (426, 412, 497, 551), (587, 412, 658, 552), (747, 412, 818, 551), (908, 412, 979, 551)]; g.vlak((66, 318, 1036, 611), 0, 26, WIT, v); g.kroon(66, 1036, 611, 'p2+6 r15', 0, links=0, rechts=0)
    lijstwerk((95, 400, 189, 551), v[0], 6, 27); g.vlak((95, 389, 189, 400), 4, 1); g.kroon(95, 189, 389, 'p11+11', 6, links=2, rechts=2); geveltop(84, 200, 142, 353, 378, 113, 172, 365, 7); g.vlak((88, 551, 198, 562), 12, 1); g.vlak((178, 562, 189, 574), 8, 1)
    lijstwerk((255, 400, 349, 551), v[1], 6, 27); g.vlak((255, 389, 349, 400), 4, 1); g.kroon(247, 356, 389, 'p10+11', 10, links=2, rechts=2); geveltop(236, 367, 302, 351, 379, 266, 338, 362, 11); [g.consool(x, x+8, 389, 419, 10, 5, krul=0) for x in (247, 348)]
    g.vlak((248, 551, 357, 562), 14, 1); g.vlak((255, 562, 267, 582), 6, 1); g.vlak((252, 582, 338, 594), 9, 1); g.vlak((338, 562, 349, 594), 6, 1)
    lijstwerk((414, 401, 509, 551), v[2], 6, 27); g.vlak((414, 390, 509, 401), 4, 1); g.kroon(406, 516, 390, 'p11+12', 10, links=2, rechts=2); geveltop(394, 528, 462, 351, 379, 425, 500, 362, 11)
    for x in (406, 508.5): g.vlak((x, 420, x+7.5, 551), 4, 1); g.consool(x, x+7.5, 390, 420, 10, 5, krul=0)
    g.vlak((401, 551, 523, 560), 14, 1); [g.vlak(q, 6, 1) for q in ((406, 560, 426, 583), (497, 560, 516, 583))]; g.vlak((404, 583, 518, 594), 9, 1)
    g.vlak(box(575, 401, 670, 594).difference(box(587, 412, 658, 594)), 6, 2); g.raam(v[3], 2, 3, 4, -12); g.vlak((575, 379, 587, 401), 6, 1); g.vlak((658, 379, 670, 401), 6, 1); g.vlak((587, 379, 658, 401), 3, 1); g.kroon(575, 670, 379, 'p12+12', 6, links=2, rechts=2); geveltop(563, 682, 622, 342, 367, 597, 648, 355, 7); g.vlak((587, 552, 658, 560), 5, 1); g.vlak((587, 583, 658, 594), 5, 1)
    k = cirkelboog(622, 439, 36, 90, 0, 27); g.vlak([*k, (658, 412)], 3, 2)
    for x0, x1 in ((731, 747), (818, 835)): g.pilaster(x0, x1, 551, 412, 8, 'r11+2 r.1-2', 'p12+5', diep=1); g.vlak((x0-5, 551, x1+5, 559), 14, 1); g.vlak((x0, 559, x1, 582), 9, 1); g.vlak((x0-3, 582, x1+3, 594), 12, 1)
    g.raam(v[4], 2, 3, 4, -12); [g.vlak(q, 7, 1) for q in ((702, 551, 852, 559),)]; g.vlak((704, 582, 838, 594), 7, 1); g.kroon(731, 835, 412, 'p11+4', 8, links=2, rechts=2); g.vlak((731, 388, 835, 401), 8, 1); g.kroon(731, 835, 388, 'p10+10', 8, links=2, rechts=2); geveltop(721, 845, 783, 353, 378, 750, 816, 365, 8, 1)
    for x0, x1 in ((875, 891), (996, 1012)): g.pilaster(x0, x1, 551, 396, 10, '', 'p16+5', diep=1); g.vlak((x0-5, 551, x1+5, 559), 16, 1); g.vlak((x0, 559, x1, 582), 11, 1); g.vlak((x0-3, 582, x1+3, 594), 14, 1)
    lijstwerk((895, 400, 991, 551), v[5], 5); g.vlak((858, 551, 1027, 559), 9, 1); g.vlak((862, 582, 1027, 594), 8, 1); g.kroon(875, 1012, 396, 'p15+5', 10, links=2, rechts=2); g.vlak((875, 366, 1012, 381), 10, 1); g.kroon(875, 1012, 366, 'p12+13', 10, links=2, rechts=2); geveltop(862, 1025, 943, 322, 354, 897, 989, 335, 10, -1)
    # 14. Architraaf met een kwartrond, vlak fries en kroonlijst.
    r = Raamhoek(g, B, 117, 259, 24, 912, 674); r.kroon('122,684 81,687 81,697 84,697 B88,700,90,714,98,716 98,719 104,719 B106,722,107,725,108,727 109,727 109,751 113,751 113,769 117,769'); r.vlak((117, 769), (155, 806)); r.rand((187, 838), 'r6 k26+15', -21); r.donker(187, 838)
    # 15. Dubbel geprofileerde architraaf onder een ojief.
    r = Raamhoek(g, B, 345, 526, 34, 912, 674); r.kroon('356,684 313,688 313,699 318,699 318,702 B330,704,333,716,337,728 B339,734,342,735,344,735 345,735 345,743'); r.vlak((345, 743), (354, 743.5)); r.rand((380, 770), 'r2+4 t6+2.5 r3-1 r.1+3 o15+13', -21); r.vlak((380, 770), (414, 803), -21); r.rand((449, 838), 'r6 r.1+2 o16+8 r6 r7+2', -27); r.donker(449, 838)
    # 16. Omlijsting met oren en rozetten.
    r = Raamhoek(g, B, 597, 758, 24, 912, 674); r.kroon('612,684 573,688 573,698 576,700 B586,706,590,716,590,727 592,727 592,731 596,736 597,736 597,738'); r.vlak((607, 820, 597, 738), (614, 815, 603, 742)); r.rand((624, 805, 613, 752), 'k10+9', -9); r.vlak((624, 805, 613, 752), (652, 805), -10); r.rand((668, 821), 'r6 k10-9', 0); r.donker(668, 821); [lofwerk(g, '028L', (621, 761, 657, 795), 14, 9, [(622, 762), (656, 762), (622, 794), (656, 794)], inkt=205, lek=.8, bol_=(3, 6, 2), cel=.6, naar=(dx, 0)) for dx in (0, 94)]
    # 17. Omlijsting met oren en een parelsnoer.
    r = Raamhoek(g, B, 828, 994, 30, 912, 674); r.kroon('779,684 779,693 B783,694,791,700,792,708 797,708 800,721 806,721 B807,718,816,718,820,721 B823,735,826,740,828,746 828,754'); r.vlak((850, 881, 828, 754), (858, 873, 836, 754.5)); r.vlak((858, 873, 836, 754.5), (871, 861, 849, 764), -7); r.vlak((871, 861, 849, 764), (889, 843, 867, 784), -10); r.vlak((889, 843, 867, 784), (949, 843.5), -17); r.donker(949, 843)
    def snoer(x0, y0, x1, y1, n):
        """Parels van gestrekte vorm met telkens twee schijfjes ertussen."""
        h = abs(x1-x0) > abs(y1-y0); L = (abs(x1-x0)+abs(y1-y0))/n
        for i in range(n):
            t = (i+.42)/n; x, y = x0+(x1-x0)*t, y0+(y1-y0)*t; bol(g, x, y, 4.6, L*.36, L*.36, 90 if h else 0, 6, 23)
            for d in (.44, .58): bol(g, x+(L*d if h else 0), y+(0 if h else L*d), 5.4, L*.06, L*.06, 90 if h else 0, 7, 23)
    snoer(845, 759, 994, 759, 8); snoer(842.5, 766, 842.5, 860, 5); snoer(846, 867, 862, 867, 1); snoer(864.5, 874, 864.5, 912, 2)
    # 18 tot 21. Omlijstingen met een kroonlijst die een waterhol heeft, zonder en met een fries.
    r = Raamhoek(g, B, 127, 259, 19, 1192, 922); r.kroon('125,932 82,936 82,942 84,942 B88,946,90,950,91,952 93,952 93,980 101,980 B101,975,104,975,108,975 108,986 110,986 B118,988,116,1006,121,1007 123,1007 123,1013 127,1013 127,1020'); r.vlak((127, 1020), (134, 1020.5)); r.rand((155, 1041), 'r4+3 r4+2 k13+11', -16); r.vlak((155, 1041), (189, 1075), -16); r.vlak((189, 1075), (196, 1081), -18); r.donker(196, 1081)
    r = Raamhoek(g, B, 345, 487, 19, 1192, 922); r.kroon('275,932 275,940 278,940 B283,948,289,948,290,953 292,953 292,983 300,983 B300,977,304,977,308,977 322,977 322,983 328,983 B332,994,336,996,341,997 342,997 342,1001 345,1001'); g.vlak((345, 1001, 487, 1070.6), 19, 1); r.vlak((345, 1071.2), (353, 1078)); r.rand((365, 1090), 'h12+12', -13); r.vlak((365, 1090), (418, 1141), -13); r.donker(418, 1141)
    r = Raamhoek(g, B, 597, 738, 19, 1192, 922); r.kroon('526,932 526,940 528,940 B533,942,539,948,541,953 543,953 543,983 551,983 B551,977,555,977,560,977 576,977 576,983 580,983 B583,990,592,994,594,1001 597,1001'); g.vlak((597, 1001, 738, 1071.6), 19, 1); r.vlak((597, 1072.2), (603, 1078)); r.rand((615, 1090), 'r.5+3 k11.5+9', -13); r.vlak((615, 1090), (668, 1141), -14); r.donker(668, 1141)
    r = Raamhoek(g, B, 829, 993, 22, 1192, 922); r.kroon('791,932 T3:791,939 793,939 793,947 795,947 B794,953,798,957,803,957 804,957 804,980 811,980 B811,974,815,973,819,973 823,973 823,981 826,981 B828,990,836,990,838,997 841,997', 841, 10); g.vlak((841, 997, 993, 1056), 10, 1); r.vlak((841, 1157, 829, 1055), (850, 1148, 837, 1064)); r.rand((861, 1138, 848, 1074), 'k10.5+8', -9); r.vlak((861, 1138, 848, 1074), (865, 1133, 852, 1079), -10); r.vlak((865, 1133, 852, 1079), (911, 1125), -12); r.donker(911, 1125)
    # 22. Fries met rankwerk op een gezwenkt vlak, omlijsting met oren.
    r = Raamhoek(g, B, 181, 457, 30, 1470, 1200); r.kroon('127,1209 127,1218 132,1218 B138,1224,139,1236,146,1236 146,1240 148,1240 148,1261 163,1261 B165,1266,172,1266,173,1273'); r.kroon('172,1273 B168,1290,182,1300,187,1312 B189,1325,185,1331,181,1332 181,1332.5'); r.vlak((194, 1420, 181, 1332), (208, 1408, 194, 1344)); r.rand((223, 1391, 210, 1361), 'o15+10', -10); r.vlak((223, 1391, 210, 1361), (240, 1391.5), -12); r.vlak((240, 1391.5), (266, 1416), -16); r.donker(266, 1416)
    i = len(b.d); lofwerk(g, '028L', (184, 1275.5, 424, 1331), 44, 9, [(240, 1301), (244, 1280), (305, 1290), (318, 1310), (261, 1301), (288, 1298), (298, 1326), (208, 1326), (333, 1326), (382, 1327), (404, 1326), (296, 1277), (415, 1305), (208, 1313), (190, 1311)], inkt=205, lek=.8, bol_=(3, 9, 2), cel=.7); hel(b, i, H-1300, -.4)
    # 23. Dekstuk op consoles: doorsnede en aanzicht.
    s = Snede(b, H, B); s.stuk(N, '528,1180 553,1180 553,1210 670,1220 670,1230 B662,1232,658,1244,657,1256 653,1257 653,1267 651,1267 B648,1270,648,1280,648,1286 641,1286 B640,1283,638,1280,630,1280 569,1280 569,1291 B565,1296,560,1299,552,1301 552,1358 577,1358 577,1366 B570,1372,565,1385,561,1392 558,1393 558,1470 528,1470'); kl = '558,1427 566,1427 B570,1390,600,1365,614,1348 B630,1335,626,1323,614,1321 615,1315 B606,1312,608,1303,617,1302 B618,1298,626,1297,629,1291 629,1280'; s.stuk(N, kl+' 569,1280 569,1291 B565,1296,560,1299,552,1301 552,1358 558,1358', 12, 50)
    r = Raamhoek(g, B, 828, 951, 24, 1470, 1200, 100); r.kroon('828,1211 709,1220 709,1230 713,1230 B722,1236,722,1256,729,1257 729,1261 728,1261 728,1269 732,1269 732,1287 744,1287 B744,1281,748,1281,752,1281 752,1280', 768, 58); g.kroon(828, 951, 1302, 'k9+10 r3+6 r10', 0, links=0, rechts=0)
    p = pad('752,1280 752,1291 756,1291 B757,1298,762,1300,765,1301 765,1304 768,1304'); g.kroon(768, 827, 1304, [(1304-y, 768-x) for x, y in reversed(p)], 60, links=2, rechts=2)
    vol = [(553-x, H-y) for x, y in pad(kl.replace('558,1427', '540,1427').replace(' 629,1280', ''))]+[(20, H-1300)]; q = Polygon(vol).buffer(0); kern = q.difference(LineString(vol).buffer(5)).union(box(-12, H-1427, 20, H-1303).intersection(q)).union(q.difference(box(-99, H-1417, 99, H-1332))); kern = max(delen(kern.buffer(0)), key=lambda d: d.area)
    for a, e, w in ((768, 779, q), (779, 791, kern), (791, 803, q), (803, 815, kern), (815, 827, q)): g.zet(N, 1, a, e, rond(w))
    r.vlak((828, 1360), (840, 1371)); r.rand((864, 1395), 'r1+2 o23+16', -18); r.vlak((864, 1395), (898, 1429), -19); r.donker(898, 1429, -14)


class Kader:
    """Een omlijsting die om de as cx gelijk is: een lijn is een rij punten (halve breedte, y) van onder naar boven."""
    def __init__(s, g, cx, uit=8): s.g, s.cx, s.U = g, cx, uit

    def lijn(s, *p): return [*[(s.cx-h, y) for h, y in p], *[(s.cx+h, y) for h, y in reversed(p)]]

    def band(s, a, e, w=0, mat=N): s.g.vlak(Polygon([*s.lijn(*a), *reversed(s.lijn(*e))]).buffer(0), s.U+w, 1, mat)

    def rand(s, a, tekst, w=0): s.g.lijst(s.lijn(*a), leden(tekst, w), s.U, 0, N, s.U+1)

    def dag(s, a): return Polygon(s.lijn(*a))

    def kroon(s, half, onder, tekst, uit=None, **k): return s.g.kroon(s.cx-half, s.cx+half, onder, tekst, s.U if uit is None else uit, links=2, rechts=2, diep=1, **k)

    def vlak(s, half, y0, y1, uit, mat=N): s.g.vlak((s.cx-half, y0, s.cx+half, y1), uit, 1, mat)


def archivolt(g, cx, cy, r, leden_, uit, onder=None, kant=0, zak=1):
    """Een booglijst vanaf de binnenstraal r; kant -1 is alleen de linkerhelft, 1 de rechterhelft; met `onder` loopt hij recht door tot de dorpel."""
    p = cirkelboog(cx, cy, r, 90 if kant > 0 else 180, 90 if kant < 0 else 0, stap=4)
    if onder: p = [*([(cx-r, onder)] if kant <= 0 else []), *p, *([(cx+r, onder)] if kant >= 0 else [])]
    g.lijst(p, leden_, uit, 0, N, uit+zak)


@blad('029L', 'Vensteromlijstingen: veertien vensters met rechte, schuine en gebogen omlijsting', (-22, -5), 1488)
def _(b, H):
    g = Gevel(b, H); b.X = 9e3; gat = []
    def raam_(k, a, ny=4, nx=2): q = k.dag(a); gat.append(q); g.raam(q, nx, ny, 5, -12)
    def muur(vak, plint=0): g.vlak(vak, 0, 26, WIT, gat); gat.clear(); plint and g.kroon(vak[0], vak[2], vak[3], 'r5+4 p2-4', 0, links=0, rechts=0)
    # 1. Gesloten omlijsting met een opstaande rand.
    k = Kader(g, 191); g.omlijst((124, 188, 257, 413), 'r2.5 r11.5+2 k4+4 r4.5', 5, 1, zak=6); raam_(k, ((66.5, 413), (66.5, 188)))
    # 2. Met oren, op een doorgaande waterlijst.
    k = Kader(g, 426); a2 = ((79, 427), (79, 177), (85, 177), (85, 161)); k.rand(a2, 'k3+3 r3.7', 0); k.band(a2, ((69, 427), (69, 171))); k.band(((69, 427), (69, 171)), ((63, 427), (63, 177)), -2.5); raam_(k, ((63, 427), (63, 177)))
    g.kroon(320, 537, 444, 'r10+6 k5+5 r2+1', 0, links=0, rechts=0)
    # 3. Met een kroonlijst direct op de omlijsting.
    k = Kader(g, 671); a3 = ((75, 427), (75, 162)); k.rand(a3, 'k3+3 r4', 0); k.band(a3, ((62, 427), (62, 177))); raam_(k, ((62, 427), (62, 177))); k.kroon(82, 157, 'r2+3 k7+6 r2+2 r3.5 p1.5-4', 11); g.kroon(558, 779, 451, 'r14+6 k5+5 r1.5+1 r3 p2-6', 0, links=0, rechts=0)
    # 4. Met oren, kroonlijst en een vlakke borstwering.
    k = Kader(g, 906); a4 = ((80, 427), (78, 176), (86, 176), (86, 160)); k.rand(a4, 'k3+3 r3.5', 0); k.band(a4, ((65, 427), (64, 175))); raam_(k, ((65, 427), (64, 175))); k.kroon(92, 156, 'r3+2 k8+5 r2+1 k7+5 r1+1 r5 p3-6', 11); g.vlak((812, 429, 1000, 456), 8, 1); g.paneel((818, 435, 994, 449), 'r.5+1.5 k3+2 r3', 8); k.kroon(94, 429, 'r2.5+3 p2-5', 8)
    muur((70, 104, 1034, 462))
    # 5. Licht toelopend, met driemaal gelede oren.
    k = Kader(g, 194); a = ((82, 846), (80, 598), (88, 598), (88, 571)); c = ((72, 846), (70, 588), (76, 588), (76, 580)); k.rand(a, 'k3+3 r3.5', 0); k.band(a, c); k.band(c, ((63, 846), (64, 588)), -2.5); raam_(k, ((63, 846), (64, 588)))
    k.kroon(94, 565.5, 'k9+6 r1+1 r6 p5-7', 11); k.kroon(92, 874, 'r9 k5+5 r.6+1 k5+4 r.6+1 r4 p4-9', 10)
    # 6. Sterk toelopend, op een lage borstwering.
    k = Kader(g, 428.5); a = ((99, 850), (90, 566), (101, 566), (101, 540)); k.rand(a, 'k3+3 r3.5', 0); k.band(a, ((69, 850), (64, 562))); raam_(k, ((69, 850), (64, 562))); k.kroon(107, 535, 'r2+3 k6+4 r.6+1 r8 k5+4 r.6+1 r4 p3-8', 11)
    k.vlak(104, 881, 920, 8); k.kroon(104, 881, 'r9+1 k5+5 r.6+1 r9 p4-3', 8); k.kroon(108, 947, 'r21 k3-2 r3-1 r2', 12)
    # 7. Met een fries en een borstwering met paneel.
    k = Kader(g, 671); a = ((92, 850), (90, 564), (99, 564), (99, 542)); c = ((80, 850), (78, 557), (88, 557), (88, 550)); k.rand(a, 'k3+3 r3.5', 0); k.band(a, c); k.band(c, ((70, 850), (68, 564)), -2.5); raam_(k, ((70, 850), (68, 564)))
    k.vlak(105, 518, 537, 6); k.kroon(105, 518, 'k5+4 r.6+1 r7+3 k5+5 r1 p3.5-9', 11); k.vlak(104, 870, 924, 8); k.kroon(104, 870, 'k5+4 r.6+1 r9 k3+2 r2 p3-8', 8); g.paneel((585, 884, 757, 908), 'r.5+1.5 k3+2 r2.5', 8); k.kroon(108, 947, 'r17 k3-2 r3-1 r1', 12)
    # 8. In een muur van blokken met een doorgaande voeg.
    k = Kader(g, 906); a = ((83, 827), (83, 567)); c = ((74, 827), (74, 576)); k.rand(a, 'k3+3 r6', 0); k.band(a, c); k.band(c, ((65, 827), (65, 582)), -2.5); raam_(k, ((65, 827), (65, 582))); k.vlak(92, 541, 561, 7); k.kroon(92, 541, 'k4+4 r.6+1 r6+5 k6+6 r1+1 r2 p1-4', 10)
    ys = [522, 560, 598.5, 636.5, 674.5, 712.5, 750.5, 788.5, 826]; g.blokken((790, 522, 1023, 826), ys, 240, [k.dag(((93, 830), (93, 541)))], 5, 4.5, diep=1); g.kroon(790, 1023, 846, 'k5+4 r1 r7+3 k7+5 r2', 0, links=0, rechts=0); k.vlak(90, 846, 907, 4); g.kroon(790, 1023, 946, 'r23+8 r8-2 k5-3 r3', 0, links=0, rechts=0)
    muur((70, 480, 1034, 947))
    # 9. Met een fries tussen consoles.
    k = Kader(g, 197); a = ((91, 1331), (91, 1071), (99, 1071), (99, 1042)); c = ((84, 1331), (84, 1062), (90, 1062), (90, 1051)); e = ((76, 1331), (76, 1058)); k.rand(a, 'k3+3 r3.5', 0); k.band(a, c); k.band(c, e, -2); k.band(e, ((70, 1331), (70, 1063)), -4); raam_(k, ((70, 1331), (70, 1063)))
    k.vlak(103, 1016, 1037, 5); k.kroon(103, 1016.5, 'k5+3 r1 k5+3', 5); k.kroon(120, 1006, 'k7+4 r1+1 k7+6 r2', 18); [g.consool(x, x+16, 1006, 1077, 17, 8) for x in (78, 300)]
    g.kroon(72, 322, 1346, 'r7+4 k4+4 r.6+1 r3.5+3', 0, links=0, rechts=0); k.vlak(98, 1346, 1413, 6); g.kroon(72, 322, 1441, 'r10+9 k7-2 r1 k5-2 r5', 0, links=0, rechts=0)
    muur((52, 974, 329, 1441))
    # 10. Halve omlijsting: rondboog op een impost, met een vlak penant.
    lb = lambda t: leden(t, 0); q = Polygon([(371, 1342), *cirkelboog(428, 1160, 57, 180, 90), (428, 1342)]); gat.append(q); g.raam(q, 1, [1160, 1222, 1282], 5, -12); archivolt(g, 428, 1160, 57, lb('r22 k3+3 r2 r3+1'), 5, None, -1)
    g.kroon(338, 371, 1177, 'r7+1 k3+3 r3 k2+2 r1', 5, links=2, rechts=2, diep=1); g.kroon(332, 428, 1364, 'k6+4 r14+2 p4-5', 5, links=0, rechts=0); muur((332, 1052, 428, 1441))
    # 11. Halve omlijsting: dezelfde boog op een pilaster met kapiteel en voet.
    q = Polygon([(439, 1342), *cirkelboog(439, 1160, 64, 90, 0), (503, 1342)]); gat.append(q); g.raam(q, 1, [1160, 1222, 1282], 5, -12); archivolt(g, 439, 1160, 64, lb('r16 k3+3 r2 r3+1'), 5, None, 1)
    g.kroon(500, 525, 1177, 'r7+1 k3+3 r3 k2+2 r1', 7, links=2, rechts=2, diep=1); g.vlak((501, 1177, 524, 1330), 6, 1); g.kroon(496.5, 528.5, 1342, 't6+2 r1.5-2 k4-2', 9, links=2, rechts=2, diep=1); g.kroon(439, 525, 1362, 'k5+7 r9+1 k4+4 r2 p3-6', 5, links=0, rechts=2)
    muur((439, 1052, 544, 1441))
    # 12. Halve omlijsting: rondboog tussen pilasters onder een hoofdgestel, op een voetstuk.
    q = Polygon([(599, 1342), *cirkelboog(661, 1157, 62, 180, 90), (661, 1342)]); gat.append(q); g.raam(q, 1, [1157, 1220, 1281], 5, -12); archivolt(g, 661, 1157, 62, lb('r10 r.1+2 r9 k3+3 r3'), 6, None, -1)
    z = Polygon([(576, 1070), (661, 1070), *reversed(cirkelboog(661, 1157, 86, 180, 90)), (575, 1157), (570, 1157), (570, 1070)]).buffer(0); g.vlak(z, 4, 1); g.lijst([(661, 1070.5), (571, 1070.5), (571, 1157)], leden_neg('k3+3 r2'), 4, 0, N, 5); g.knop(590, 1086, 9, 'k4+4 r5+1', 4)
    g.kroon(568, 661, 1070, 'k4+3 r1 k3+3 r1', 7, links=2, rechts=0, diep=1); g.vlak((568, 1047, 661, 1063), 6, 1); g.kroon(568, 661, 1047, 'k6+5 r.6+1 r5+6 k5+4 r1 p2.5-5', 9, links=2, rechts=0, diep=1)
    g.kroon(573, 600, 1178, 'r6 k3+3 r3+1 k4+2 r5', 9, links=2, rechts=2, diep=1); g.vlak(box(573, 1178, 600, 1329).difference(box(580, 1183, 594, 1325)), 9, 1); g.vlak((580, 1183, 594, 1325), 6, 1); g.paneel((580, 1183, 594, 1325), 'k2+1.4', 8); g.kroon(568, 605, 1341.5, 't5+2 r2-2 k5-3', 13, links=2, rechts=2, diep=1)
    def voetstuk(x0, x1, y0, y1, y2, onder, li, re, u=10):
        """Voetstuk met dekplaat (onderkant y0), voetlijst (y1 tot y2) en plint."""
        g.vlak((x0, y0, x1, y1), u, 1); g.kroon(x0, x1, y0, 'k5+4 r.6+1 r6 k4+3 r2 p3-8', u, links=li, rechts=re, diep=1); g.kroon(x0-(5 if li else 0), x1+(5 if re else 0), onder, [(0, 0), (onder-y2, 0), *[(onder-y2+(y2-y1)*t, -5*t*t) for t in (.25, .5, .75, 1)]], u+5, links=li, rechts=re, diep=1)
    voetstuk(568, 661, 1358, 1412, 1425, 1441, 2, 0); g.paneel((580, 1370, 596, 1400), 'k2+2 r2', 10); g.lijst([(661, 1400), (607, 1400), (607, 1370), (661, 1370)], 'k2+2 r2', 10)
    muur((552, 1008, 661, 1441))
    # 13. Halve omlijsting: rondboog met een sluitsteen, op een voetstuk met ingesnoerde pijler.
    q = Polygon([(688, 1342), *cirkelboog(688, 1162, 62, 90, 0), (750, 1342)]); gat.append(q); g.raam(q, 1, [1162, 1222, 1282], 5, -12); archivolt(g, 688, 1162, 62, lb('r10 r.1+2 r9 k3+3 r2'), 6, None, 1)
    ks = [(-14, 1063), (-20, 1064), (-20, 1069), (-17, 1078), (-14, 1088), (-13, 1097), (0, 1097), (0, 1063)]; g.zet(N, 1, 688, 698, [round(v, 1) for x, y in ks for v in (x, H-y)]); g.vlak([(698, 1063), (704, 1063), (699, 1097), (698, 1097)], 12, 1); g.kroon(688, 704, 1063, 'k3+3 r3+1', 20, links=0, rechts=2, diep=1)
    g.kroon(748, 774, 1181, 'r6 r1+2 k5+4 r3 k3+3 r1', 8, links=2, rechts=2, diep=1); g.vlak((748, 1181, 774, 1326), 8, 1); g.kroon(745, 779, 1342, 'r6 k5-2 r2-2 r4+1', 12, links=2, rechts=2, diep=1)
    g.vlak((688, 1360, 745, 1420), 5, 1); g.kroon(688, 779, 1360, 'k6+5 r1+1 r7 k5+4 r2 p2-6', 10, links=0, rechts=2, diep=1); g.lijst([(688, 1412), (730, 1412), (730, 1405), (737, 1405), (737, 1375), (730, 1375), (730, 1368), (688, 1368)], leden_neg('k2+2 r2'), 5, 0, N, 6)
    zij = [(0, 1362), (-12, 1362), (-12, 1368), (-9, 1374), (-8, 1386), (-9, 1398), (-12, 1405), (-12, 1419), (0, 1419)]; g.zet(N, 1, 748, 778, [round(v, 1) for x, y in zij for v in (x, H-y)]); [g.vlak((748, y0, 778, y1), 13.5, 1) for y0, y1 in ((1361, 1366), (1406, 1410), (1415, 1420))]; g.vlak((688, 1420, 742, 1441), 8, 1); g.vlak((742, 1420, 784, 1441), 16, 1)
    muur((688, 1036, 798, 1441))
    # 14. Rondboog in een rechthoekige omlijsting met verdiepte zwikken.
    k = Kader(g, 906); q = poort(845, 967, 1343, 1147); gat.append(q); g.raam(q, 2, [1147, 1212, 1277], 5, -12); archivolt(g, 906, 1147, 61, lb('r10 r.1+2 r9 k3+3 r1'), 5, 1343)
    z = box(816, 1064, 996, 1343).difference(poort(823.5, 988.5, 1344, 1147)); g.vlak(z, 4, 1); g.lijst([(816, 1343), (816, 1064), (996, 1064), (996, 1343)], leden_neg('r3 k3-3'), 9, 0, N, 10)
    k.kroon(90, 1064.5, 'k3+3 r1+1 r3', 9); k.vlak(91, 1036, 1058, 7); k.kroon(91, 1036, 'k6+5 r.6+1 r4+5 k4+4 r1 p2-6', 9); voetstuk(818, 995, 1360, 1415, 1427, 1441, 2, 2); g.paneel((829, 1373, 984, 1402), 'k2+2 r2.5', 10)
    muur((800, 1000, 1034, 1441))


class Wand:
    """Een muur met vensters: de openingen worden verzameld en in de muur uitgespaard zodra die gezet wordt."""
    def __init__(s, g): s.g, s.gat = g, []

    def raam(s, q, nx=2, ny=4, stijl=4, uit=-12): q = s.g.vorm(q); s.gat.append(q); s.g.raam(q, nx, ny, stijl, uit, roede=2)

    def muur(s, vak, mat=WIT, uit=0): s.g.eind = len(s.g.b.d); s.g.vlak(vak, uit, 26, mat, s.gat); s.gat = []


def ring(k, a, e, w=0, mat=N):
    """Een vlakke band tussen twee gesloten kaderlijnen."""
    k.g.vlak(k.dag(a).buffer(0), k.U+w, 1, mat, [k.dag(e).buffer(0)])


def ribklos(g, x0, x1, y0, y1, boven, onder, uit, n=3, mat=N):
    """Een console met staande ribben op de voorkant."""
    w = (x1-x0)/(n*1.5-.5); g.consool(x0+.6, x1-.6, y0, y1, boven-2, max(1, onder-1.5), uit, mat, 0); [g.consool(x0+i*w*1.5, x0+i*w*1.5+w, y0, y1, boven, onder, uit, mat, 0) for i in range(n)]


@blad('030L', 'Vensteromlijstingen: achttien vensters met oren, frontons, zuiltjes en blokwerk', (-22, -5), 1605)
def _(b, H):
    g = Gevel(b, H); b.X = 9e3; m = Wand(g); L = lambda t, w=0: leden(t, w); strakke_einden(g)
    # 1. Tussen pilasters met geribde consoles; in het fries een plaat tussen krullen.
    k = Kader(g, 221, 6); a, c, e = ((64, 408), (64, 184)), ((58, 408), (58, 190)), ((52, 408), (52, 196)); k.rand(a, 'k3+3 r4'); k.band(a, c); k.band(c, e, -2); m.raam(k.dag(e)); beide(g, 221, lambda: g.kroon(153.5, 169, 388, 'r8+2 k3-1.5 r1.5', 6, links=2, rechts=2)); beide(g, 221, lambda: g.vlak((152, 388, 169, 408), 9, 1))
    def zij():
        g.vlak((127, 219, 150, 408), 8, 1); g.kroon(125, 151, 219, 'k3+2 r1+1 r7 k4+3 r1', 8, links=2, rechts=2); ribklos(g, 127, 145, 151, 204, 15, 9, 5); g.kroon(125, 150, 421, 'r9+3 k3-2 r1', 8, links=2, rechts=2)
        krul(g, 152, 167, 6, 1, 90, 1.2, .3, uit=5); steel(g, 'M153,161 B170,176,176,152,186,153'.replace('M', ''), 1.6, 1.6, 5); wijnblad(g, 172, 170, 11, -40, 3, 36, 5)
    beide(g, 221, zij); k.vlak(94, 150, 178, 5); g.paneel((190, 160, 252, 169), 'r1+1.5 k2+1.5 r1.5', 5); k.kroon(95, 151, 'k4+8 r1+1 r4+2 k3+3 r5+2 r1+1 k7+7 r1', 6); g.kroon(103, 339, 432, 'k6+5 r1+1 r4+2 p13-3', 0, links=0, rechts=0); g.kroon(103, 339, 461, 'r5+6 r.5+1 k4-4 p2-3', 0, links=0, rechts=0)
    # 2. Oren boven en onder, een golvend lint in het fries en een dorpel op consoles.
    k = Kader(g, 473, 6); a = ((76, 377), (76, 349), (63, 349), (63, 209), (76, 209), (76, 179)); c = ((66, 371), (66, 356), (57, 356), (57, 201), (66, 201), (66, 186)); e = ((54, 366), (54, 191)); g.lijst(k.lijn(*a), 'k2.5+2.5 r3.5', 6, 1, N, 7); ring(k, a, c); ring(k, c, e, -2.5); m.raam(k.dag(e))
    def zij():
        [g.vlak(q, 4, 1) for q in ([(391, 215), (404, 215), (404, 229), (398, 226), (395, 220)], [(391, 343), (404, 343), (404, 322), (398, 326), (394, 336)])]; [g.lint([(397, y), (418, y)], 2.4, 5, 3) for y in (160, 164.3, 168.6)]; steel(g, '420,162 B428,172,436,170,446,163 B454,157,458,156,465,156', 1.7, 1.7, 5); wijnblad(g, 440, 166, 9, 150, 3, 36, 5)
        g.kroon(396, 420, 420, 'r2 k3+3 r2 r.1+1 k5+3 r3', 9, links=2, rechts=2); g.consool(397, 419, 420, 447, 9, 5); acanthus(g, 408, 424, 444, 15, 9, 3, om=0)
    beide(g, 473, zij); k.vlak(79, 154, 174, 5); bloem(g, 473, 160, 7, 8, 5); palmet(g, 473, 173, 16, 9, 5, 5, krullen=0); k.kroon(79, 155, 'k8+11 r1+2 k8+6 r1+2 k8+9 r1+1 p5-14', 6); k.kroon(86, 401.5, 'k5+4 r.6+1 r5+2 k3+2 r2 p2-6', 9)
    # 3. Tussen twee doorgaande lijsten, met festoenen en een sluitklos.
    k = Kader(g, 695, 5); a = ((76, 383), (76, 174), (82, 174), (82, 153)); e = ((62, 370), (62, 165)); g.lijst(k.lijn(*a), 'k2.5+2.5 r3.5', 5, 1, N, 6); ring(k, a, e); m.raam(k.dag(e)); k.vlak(88, 124, 147, 3); g.kroon(597, 795, 125, 'k4+4 r3+1', 3, links=0, rechts=0)
    for x0, x1 in ((597, 604), (786, 795)): g.kroon(x0, x1, 158, 'k3+3 r1 r3+2', 0, links=0, rechts=0)
    [slinger(g, x, 127, x+66, 127, 13, 12, 4) for x in (619, 705)]; g.consool(684, 706, 137, 166, 12, 6, 3); acanthus(g, 695, 139, 163, 17, 12, 3); strik(g, 695, 129, 22, 10, 2.4, 4)
    # 4. Oren boven en onder, een fries met rankwerk en een hangend siervak onder de dorpel.
    k = Kader(g, 898, 6); a = ((64, 379), (64, 361), (60, 361), (60, 183), (64, 183), (64, 163)); c = ((56, 371), (56, 169)); e = ((51, 364), (51, 177)); g.lijst(k.lijn(*a), 'k2+2.5 r3', 6, 1, N, 7); ring(k, a, c); ring(k, c, e, -2.5); m.raam(k.dag(e))
    k.vlak(70, 139, 158, 5); [rankwerk(g, x0, x1, 141, 156, 4, 5) for x0, x1 in ((832, 895), (901, 964))]; k.kroon(71, 140, 'k4+6 r1+2 k6+3 r1+1 k7+7 r1+1 p6-14', 6); beide(g, 898, lambda: g.kroon(829, 857, 396, 'k3+2 r3 k3+2 r3', 5, links=2, rechts=2)); g.vlak([(857, 384), (939, 384), (926, 389), (911, 396), (898, 399.5), (885, 396), (870, 389)], 4, 1); palmet(g, 898, 397, 30, 11, 5, 4)
    m.muur([(92, 106), (1000, 106), (1000, 405), (572, 405), (572, 452), (350, 452), (350, 465), (92, 465)])
    # 5. Gesloten omlijsting tussen lisenen, met een cartouche in het fries.
    k = Kader(g, 187, 7); a, c, e = ((71, 779), (71, 541)), ((62, 767), (62, 549)), ((56, 761), (56, 555)); g.lijst(k.lijn(*a), 'k3+3 r4', 7, 1, N, 8); ring(k, a, c); ring(k, c, e, -2.5); m.raam(k.dag(e))
    beide(g, 187, lambda: (g.vlak((95, 509, 109, 786), 5, 1), g.kroon(94, 110, 577, 'k3+2 r3+1 r7-1.5 r1+2', 5, links=2, rechts=2), g.vlak((95, 786, 133, 810), 7, 1))); g.vlak((133, 786, 241, 799), 5, 1); k.vlak(91, 509, 534, 4); k.kroon(92, 510, 'k4+3 r1+1 k6+7 r1+1 r10+2 k5+6 r1+1', 6)
    g.paneel((159, 516, 215, 524), 'r1+2 k2+1.5 r2', 4); beide(g, 187, lambda: (krul(g, 151, 515, 5, 1, 0, 1.2, .32, uit=4), krul(g, 151, 525, 5, -1, 0, 1.2, .32, uit=4), wijnblad(g, 149, 520, 13, -90, 3, 34, 4))); m.muur((68, 474, 289, 816))
    # 6. Fronton op vrijstaande kandelaberzuilen, met een balustrade als borstwering.
    k = Kader(g, 420, 5); a, c, e = ((71, 828), (71, 583)), ((67, 828), (67, 587)), ((63, 828), (63, 591)); k.rand(a, 'k2+3 r2.5'); k.band(a, c); k.band(c, e, -2); g.vlak(k.dag(e), -13, 26, WIT, [(394, 646, 448, 757)]); m.gat.append(k.dag(e)); ar = 'r4+1 r3+1 k3+2 r1 r2+2'
    def kolom():
        u = 17; g.kroon(313, 349, 827, 'r4+2 k3-2 r1', 30, links=2, rechts=2); g.vlak((317, 799, 345, 820), 30, 1); g.paneel((322, 804, 340, 815), 'k2+1.5 r1', 30); g.kroon(316, 346, 799, 'k4+4 r1+1 r3', 30, links=2, rechts=2)
        g.draai(331, 791, 13, 'r3 t5+2 r1-1 s4+1 t3+1 r1-3', u); g.draai(331, 774, 11, 'k6-2 r6-1 k4+2 r1', u); g.draai(331, 757, 6.2, 'p107+5', u, groef=(12, .2)); g.draai(331, 650, 12, 't5+1.6', u); g.draai(331, 645, 10.8, 'r2 r15+.6 r2-.6', u, groef=(16, .16)); g.draai(331, 626, 14, 't4+1.5 r2-1 s3+1', u); g.draai(331, 617, 10.5, 'r9-.5', u); g.kapiteel('korinthisch', 331, 608, 578, 10, u)
        g.kroon(316, 346, 577, ar, 31, links=2, rechts=2); g.vlak((317, 549, 345, 564), 31, 1); g.paneel((322, 553, 340, 560), 'k2+1.5 r1', 31)
    beide(g, 420, kolom); k.kroon(94, 577, ar, 9); k.vlak(94, 549, 565, 9); k.kroon(105, 549, 'k3+3 r1+1 r9+1 k2+4 r8+7 r1+1', 30); g.tanden(312, 528, 536.5, 543.5, 31, 34, 3.5); g.geveltop(302, 538, 525, 480, 'k6+3 r1+1 r10+7 r1+1', 'z11+9 r1.5+.5', 30, 25)
    g.kroon(296, 548, 844, 'k5+4 r2+1 r4+3 k3+2 r1', 0, links=0, rechts=0); beide(g, 420, lambda: (g.vlak((317, 844, 345, 890), 8, 1), g.paneel((323, 859, 339, 881), 'k2+1.5 r1.5', 8), g.kroon(316, 346, 856, 'r4 k3+3 r3', 8, links=2, rechts=2))); g.vlak((345, 844, 495, 890), -11, 24); g.balusters(345, 495, 7, 889, 845, 5.6, uit=1); g.kroon(296, 548, 902, 'r6+10 k4-3 r3-1', 0, links=0, rechts=0); g.vlak((300, 902, 544, 918), 7, 1); m.gat.append(box(345, 844, 495, 890))
    # 9. Klein venster met een gebogen fronton, op de plaat in de opening van 6 getekend.
    k = Kader(g, 421, -9); g.raam((394, 646, 448, 757), 2, 3, 4, -20, roede=2, dikte=4); k.rand(((33, 757), (33, 641)), 'k2+2 r3'); k.band(((33, 757), (33, 641)), ((27, 757), (27, 646))); k.kroon(39, 637, 'k3+4 r2+1 r4+1', -8); g.geveltop(379, 463, 628, 610, 'k5+3 r1+1', 'k4+3 r1.5+1', -5, -7, True); g.kroon(371, 474, 764, 'k4+4 r2 p2-3', -13, links=2, rechts=2); g.vlak((386, 764, 456, 784), -11, 1); g.balusters(394, 448, 6, 783, 765, 2.9, uit=-6); g.kroon(383, 460, 791, 'k5+3 r3-1', -10, links=2, rechts=2); g.kroon(371, 474, 808, 'r5+7 k5-2 r7-1', -13, links=2, rechts=2)
    m.muur((290, 462, 553, 918))
    # 7. Gebogen fronton op hermen, met festoenen en een sluitklos; eronder een balustrade.
    k = Kader(g, 695, 6); a = ((68, 790), (68, 579), (76, 579), (76, 556)); c = ((61, 790), (61, 572), (67, 572), (67, 564)); e = ((55, 790), (55, 574)); k.rand(a, 'k2+3 r3'); k.band(a, c); k.band(c, e, -2.5); m.raam(k.dag(e)); beide(g, 695, lambda: g.kroon(619, 641, 790, 'r6+3 k3-1 r3 k3-1', 6, links=2, rechts=2))
    def herm(): g.vlak((600, 583, 616, 790), 5, 1); g.kroon(599, 617, 789, 'r6+4 t5+1 r1-2 s3+1 r2', 5, links=2, rechts=2); g.consool(600, 615, 545, 611, 13, 6, 4); acanthus(g, 607.5, 586, 610, 13, 8, 3, omlaag=1); g.kroon(598, 617, 545, 'k4+3 r1 r9 k4+3 r2', 15, links=2, rechts=2); bloem(g, 607.5, 535, 5, 6, 18)
    beide(g, 695, herm); k.vlak(95, 523, 552, 4); [slinger(g, x, 530, x+60, 530, 15, 13, 4) for x in (619, 711)]; g.consool(683, 707, 526, 577, 16, 8, 4); acanthus(g, 695, 529, 572, 21, 14, 4); k.kroon(93, 524, 'k3+3 r1+1 r9+1 k2+3 r9+6 r1+1', 18); g.tanden(610, 780, 511.5, 519, 27, 22, 3.5); g.geveltop(592, 798, 498, 457, 'k4+3 r1+1 k7+4 r1+1 r9+5 r1+1', 'z13+9 r2+1', 18, 12, True)
    g.kroon(580, 812, 813, 'r5+4 k5+4 r2+1 r5 r5-2', 0, links=0, rechts=0); beide(g, 695, lambda: (g.vlak((599, 813, 632, 883), 7, 1), g.paneel((605, 821, 626, 848), 'k2+1.5 r1.5', 7))); g.vlak((632, 813, 758, 862), -11, 24); g.balusters(632, 758, 6, 859, 813, 6.6, uit=1); m.gat.append(box(632, 813, 758, 862)); g.vlak((632, 860, 758, 882), 5, 1); g.kroon(580, 812, 917, 'r3+9 r4+1 h6-3 r7+1 k7-3 r4-1 k4-2', 0, links=0, rechts=0); m.muur((576, 433, 814, 917))
    # 8. Fronton op lisenen met consoles; in het fries rozetten, platen en een sluitklos.
    k = Kader(g, 917, 6); a, c, e = ((65, 793), (65, 564)), ((60, 793), (60, 569)), ((55, 793), (55, 574)); k.rand(a, 'k3+3 r2.5'); k.band(a, c); k.band(c, e, -2.5); m.raam(k.dag(e))
    beide(g, 917, lambda: (g.vlak((832, 600, 849, 793), 6, 1), g.paneel((836, 616, 845, 784), 'k1.5+1.2', 6), g.consool(832, 848, 540, 594, 12, 7, 4), g.kroon(831, 849, 601, 'r2 k3+3 r2+1', 6, links=2, rechts=2), g.sier('punt', 3, [833, 602, 848, 611], 6, 2), g.vlak((851, 541, 869, 557), 6, 1), bloem(g, 860, 549, 7, 8, 6), g.vlak((879, 546, 904, 557), 6, 1)))
    k.vlak(85, 538, 560, 4); g.consool(906, 928, 540, 577, 13, 7, 4); acanthus(g, 917, 542, 574, 18, 13, 3); k.kroon(86, 539, 'k4+4 r1+1 k4+7 r1+1 r9+5 r2+1', 13); g.geveltop(816, 1018, 517, 473, 'k4+3 r1+1 r8+5 r1+1', 'k8+8 r1.5+1', 13, 8); g.kroon(818, 1016, 805, 'r2+3 r4+3 k4+2 r3', 0, links=0, rechts=0); m.muur((816, 456, 1030, 808))
    # 10. Blokwerk: een latei van wisselende stenen en stijlen met diamantkoppen.
    m.gat.append(box(142, 885, 238, 976)); g.raam((142, 885, 238, 976), 2, [932], 5, -12); g.kroon(116, 262, 859, 'k5+4 r1+1 k7+6 r2+1', 8, links=2, rechts=2, diep=1)
    for x0, x1, u in ((120, 140, 5), (140, 153, 9), (153, 182, 5), (182, 197, 9), (197, 226, 5), (226, 239, 9), (239, 259, 5)):
        g.vlak((x0+.5, 859, x1-.5, 886.5 if u > 5 else 884.5), u, 1)
        if u < 9: g.vlak((x0+1.5, 867.5, x1-1.5, 873.5), u+2, 1)
    beide(g, 190, lambda: [(g.vlak((123, 884, 140, 976), 5, 1) if not i else None, g.vlak((117, y, 141, y+23), 9, 1), g.kroon(116, 142, y+3, 'r3+1', 9, links=2, rechts=2), g.kroon(116, 142, y+23, 'r3+1', 9, links=2, rechts=2), diamant(g, 119, 139, y+4, y+19, 9, 5)) for i, y in enumerate((891, 940))]); m.muur((98, 834, 280, 976))
    # 11. Klein fronton recht op de omlijsting.
    k = Kader(g, 423.5, 5); m.gat.append(box(394, 980.5, 453, 998)); g.raam((394, 980.5, 453, 998), 2, 1, 3, -12, roede=2); k.rand(((34, 998), (34, 977)), 'k2+2 r3'); k.band(((34, 998), (34, 977)), ((29.5, 998), (29.5, 980.5))); k.kroon(37, 972, 'k3+3 r1+1 k3+4 r2+1', 6); g.geveltop(380, 467, 963, 945, 'k4+3 r1+1', 'k3.5+3 r1+1', 9, 7); m.muur((366, 934, 482, 998))
    # 12. Klein venster met oren en een borstwering van bandwerk.
    k = Kader(g, 613, 5); a, e = ((29, 1054), (29, 976)), ((23.5, 1054), (23.5, 981)); k.rand(a, 'k2+2 r3'); k.band(a, e); m.raam(k.dag(e), 2, 3, 3); beide(g, 613, lambda: (g.vlak((574, 964, 584, 979), 6, 1), g.kroon(573, 585, 983, 'r4+2', 6, links=2, rechts=2), g.sier('punt', 2, [575, 983, 584, 988], 6, 2))); k.vlak(38, 963, 973, 4); k.kroon(39, 963.5, 'k3+4 r1+1 k3+3 r1', 6); g.kroon(569, 657, 1063, 'k3+3 r1+1 k3+1 r2', 3, links=2, rechts=2)
    g.vlak((582, 1063, 644, 1094), 4, 1); g.paneel((604, 1073, 622, 1085), 'r1+1.5 k2+1.5 r1', 4); g.lijst([(598, 1090.5), (598, 1067), (628, 1067), (628, 1090.5)], 'r1.8+2.4', 4, 1, N, 5); beide(g, 613, lambda: (g.lint([(598, 1079), (604, 1079)], 4, 4, 2.4), krul(g, 588.5, 1072.5, 4.5, 1, 0, 1.2, .34, uit=4), krul(g, 588.5, 1085.5, 4.5, -1, 0, 1.2, .34, uit=4), bol(g, 588.5, 1079, 3, 4, hoog=4, uit=4))); g.kroon(576, 650, 1106, 'r9+6 k3-4', 4, links=2, rechts=2); m.muur((560, 948, 666, 1106))
    # 13. Rondboog op pilastertjes, met palmtakken in de zwikken.
    q = poort(720, 764, 1103, 992); m.gat.append(q); g.raam(q, 2, [993, 1047], 3, -12, roede=2); archivolt(g, 742, 992, 22, L('r6 r.1+1 k3+2 r1.5'), 5); g.kroon(688, 798, 957.5, 'k3+3 r2 k4+3 r2+1 r3+1 r1.5', 0, links=0, rechts=0)
    def zij(): g.vlak((707, 1007, 720, 1093), 5, 1); g.kroon(707, 720.5, 1008, 'k3+2 r3-1 k4+2 r3', 5, links=2, rechts=2); g.kroon(707, 721, 1103, 'r7+3 k2-2 r2', 5, links=2, rechts=2); g.kroon(688, 707, 1008, 'r2+2 r9-1 r2+1', 0, links=0, rechts=0); g.kroon(688, 707, 1103, 'r9+3 r1-2', 0, links=0, rechts=0); takje(g, '703,990 B702,972,712,963,734,960', 6, 11, 5, 1.2, 0); bloem(g, 703, 985, 5, 6, 0)
    beide(g, 742, zij); g.kroon(688, 798, 1117, 'r4+4 k4+2 r3 p2-3', 0, links=0, rechts=0); m.muur((684, 938, 802, 1118))
    # 14. Dubbel venster met een open gebogen fronton en een vaas.
    k = Kader(g, 917.5, 6); a, c, e = ((38, 1037), (38, 898)), ((32, 1037), (32, 904)), ((26.5, 1037), (26.5, 909)); k.rand(a, 'k2+2 r3'); k.band(a, c); k.band(c, e, -2.5); q = k.dag(e); m.gat.append(q); g.raam(q, [917.5], [950, 992], 3, -12, roede=2); g.vlak((914.5, 909, 920.5, 1037), 3, 1)
    beide(g, 917.5, lambda: (g.vlak((866, 916, 877, 1037), 4, 1), g.consool(866, 877, 885, 914, 10, 6, 4), g.kroon(865.5, 877.5, 919, 'r2 r2+2', 4, links=2, rechts=2), g.kroon(840, 866, 1037, 'r6+3', 0, links=0, rechts=0))); k.vlak(52, 884, 895, 5); k.kroon(53, 885, 'k3+3 r1+1 r6+5 r2+1', 10); g.geveltop(857, 978, 873, 852, 'k5+3 r1+1 k5+3 r1+1', 'k6+4 r1.5+1', 10, 6, True, (899, 936))
    g.vlak((904, 866, 931, 873), 14, 1); g.draai(917.5, 866, 11, [(0, 0), (3, 0), (3, -3), (7, -7), (10, -7.5), (12, -6), (13, -6), (13, -7), (17, -2), (23, 3), (28, 5), (31, 5), (31, 6.5), (33, 6.5), (33, 3), (36, -4), (38, -7), (40, -6), (43, -5), (46, -7), (48, -8), (50, -6), (53, -8), (55, -11)], 14); beide(g, 917.5, lambda: krul(g, 900, 834, 5, -1, 0, 1.2, .34, uit=14))
    g.kroon(837, 998, 1046, 'k4+3 r1+1 r4+1', 0, links=0, rechts=0); g.kroon(837, 998, 1098, 'r3+8 k4-2 r5 r3-1 k3-2 r10 k3+2 r2', 0, links=0, rechts=0); m.muur((834, 808, 1002, 1100))
    # 15. Een strek met sluitsteen tussen langgerekte diamantkoppen; eronder een keldervenster tussen klossen.
    k = Kader(g, 185, 7); a, c, e = ((58, 1282), (58, 1085)), ((53, 1282), (53, 1090)), ((47, 1282), (47, 1095)); k.rand(a, 'k3+3 r3.5'); k.band(a, c); k.band(c, e, -2.5); m.raam(k.dag(e)); g.kroon(80, 292, 1031, 'k5+4 r1+1 r9+2 k6+4 r2+1', 0, links=0, rechts=0); g.kroon(80, 292, 1079, 'r2+2 r3+1', 0, links=0, rechts=0)
    st = [146, 171, 199, 224]; on = [146, 174, 196, 224]; g.vlak([(171, 1031), (199, 1031), (196, 1075), (174, 1075)], 12, 1); acanthus(g, 185, 1034, 1072, 20, 12, 4)
    for s_ in (1, -1):
        X = (lambda x: x) if s_ > 0 else (lambda x: 370-x); o = lambda *p: g.vlak(Polygon([(X(x), y) for x, y in p]).buffer(-.7, join_style=2), 7, 1); o((151, 1031), (171, 1031), (174, 1075), (160, 1075)); o((133, 1031), (151, 1031), (160, 1075), (146, 1075)); o((133, 1051), (138.4, 1051), (146, 1075), (133, 1075))
        blk = lambda x0, x1, y0, y1, l, r: diamantblok(g, min(X(x0), X(x1)), max(X(x0), X(x1)), y0, y1, 1, 5, l if s_ > 0 else r, r if s_ > 0 else l); blk(80, 109, 1032, 1050, 0, 1); blk(110, 133, 1032, 1050, 1, 0); blk(80, 133, 1056, 1073, 0, 1)
        for i in range(8): blk(98, 117, 1081+25.2*i, 1099+25.2*i, 0, 1)
        g.vlak((X(101), 1308, X(126), 1380), 4, 1); g.consool(min(X(103), X(124)), max(X(103), X(124)), 1308, 1376, 13, 8, 4); acanthus(g, X(113.5), 1330, 1370, 16, 9, 4, omlaag=1); g.vlak((X(80), 1337, X(101), 1353), 2, 1); g.vlak((X(80), 1360, X(101), 1380), 2, 1); g.vlak((X(80), 1310, X(101), 1330), 2, 1); g.kroon(min(X(80), X(134)), max(X(80), X(134)), 1396, 'r9+7 k3-3 r2-1', 0, links=0, rechts=2 if s_ > 0 else 0) if s_ > 0 else g.kroon(236, 290, 1396, 'r9+7 k3-3 r2-1', 0, links=2, rechts=0)
        g.vlak((X(80), 1396, X(134), 1440), 5, 1)
    g.kroon(80, 292, 1308, 'k6+5 r2+1 r8+4 k5+3 r3 p2-5', 0, links=0, rechts=0); m.gat.append(box(137, 1346, 233, 1428)); g.raam((137, 1346, 233, 1428), 4, 2, 4, -12); g.kroon(127, 243, 1340, 'r3+3 k4+2 r3+1', 0, links=2, rechts=2); g.omlijst((137, 1346, 233, 1428), 'k3+3 r2.5', 0, 1); g.vlak((134, 1434, 236, 1440), 5, 1); m.muur((76, 1002, 296, 1441))
    # 16. Rondboog met tussenblokken in baksteen, op een borstwering met rankwerk.
    q = poort(357.5, 493.5, 1348, 1182); vol = poort(327, 524, 1348, 1182); g.raam(q, 3, [1182, 1237, 1292], 5, -12)
    arch = lambda a0, a1: g.lijst(cirkelboog(425.5, 1182, 68, a0, a1, stap=4), L('r3 r.1+2 r6 k5+4 r3 r.1-2 r8 k4+3 r2'), 4, 0, N, 5); arch(180, 147); arch(131, 98); arch(82, 49); arch(33, 0); [g.lijst([(x0, y0), (x0, y1)] if s_ > 0 else [(x0, y1), (x0, y0)], L('r3 r.1+2 r6 k5+4 r3 r.1-2 r8 k4+3 r2'), 4, 0, N, 5) for s_, x0 in ((1, 357.5), (-1, 493.5)) for y0, y1 in ((1255, 1200), (1329, 1274))]
    for a0, a1 in ((147, 131), (49, 33)): g.vlak(Polygon([*cirkelboog(425.5, 1182, 65, a0, a1), *cirkelboog(425.5, 1182, 102, a1, a0)]), 14, 1)
    beide(g, 425.5, lambda: [g.vlak((323, y0, 361, y1), 14, 1) for y0, y1 in ((1182, 1200), (1255, 1274), (1329, 1348))]); g.vlak([(413, 1080), (438, 1080), (435, 1117), (416, 1117)], 17, 1); acanthus(g, 425.5, 1084, 1114, 18, 17, 4); g.kroon(412, 439, 1080, 'k3+2 r1 r3+1 r2-2', 15, links=2, rechts=2); g.vlak((413, 1050, 438, 1072), 15, 1); diamant(g, 416, 435, 1053, 1070, 15, 5); g.kroon(411, 440, 1051, 'k5+5 r2+1 r3+1', 15, links=2, rechts=2); [g.vlak((x0, 1041, x1, 1088), 5, 1) for x0, x1 in ((400, 413), (438, 451))]
    g.baksteen((310, 1041, 540, 1348), 68, 18, [vol, (400, 1041, 451, 1090), *[(x0, y0, x1, y1) for x0, x1 in ((322, 362), (489, 529)) for y0, y1 in ((1182, 1200), (1255, 1274), (1329, 1348))]], 0, .9, diep=26); g.vlak(vol.difference(q), 0, 26, N); g.kroon(310, 540, 1041, 'k7+6 r4+2 k5+3 r3', 0, links=0, rechts=0)
    g.kroon(310, 540, 1380, 'k6+4 r8+2 r5+1 p13-3', 0, links=0, rechts=0); g.vlak((310, 1380, 540, 1420), 0, 26, N); g.vlak((353, 1380, 499, 1420), 5, 1); beide(g, 426, lambda: [krul(g, x, y, 8.6, s, a, 1.4, .3, uit=5) for x, y, s, a in ((367, 1391, 1, 200), (386, 1391, -1, 340), (367, 1410, -1, 160), (386, 1410, 1, 20))]+[steel(g, '357,1402 B370,1396,384,1404,404,1400', 2.4, 1.6, 5)]+[bloem(g, x, y, 3.6, 6, 6) for x, y in ((367, 1391), (386, 1391), (367, 1410), (386, 1410))]+[bloemblad(g, 393, 1400.5, 13, 6, a, 4, 5) for a in (38, 142)]); g.vlak((406, 1381, 446, 1419), 8, 1); diamant(g, 411, 441, 1385, 1415, 8, 6); g.kroon(310, 540, 1440, 'r6+9 k9-3 r5-2', 0, links=0, rechts=0)
    # 17. Boog van getrapte rusticastenen tussen doorgaande banden.
    boog = [(679+53*math.cos(t), 1263-45*math.sin(t)) for t in (math.pi*i/30 for i in range(31))]; q = Polygon([(732, 1384), *boog, (626, 1384)]); m.gat.append(q); g.raam(q, 3, [1263, 1322], 5, -12); g.kroon(560, 796, 1181, 'r3+1 r15-1 k4+4 r5+3 k6+4 r8+2', 0, links=0, rechts=0)
    def zij():
        for y0, y1 in ((1183.5, 1197), (1224, 1237), (1263.5, 1278), (1305, 1319), (1345, 1357.5), (1385, 1398)): x1 = 643 if y0 < 1190 else 616 if y0 < 1230 else 626; g.vlak((560, y0, x1, y1), 4, 1)
        for y0, y1 in ((1281.5, 1302), (1322, 1341.5), (1360.5, 1382), (1401, 1420)): g.vlak((604, y0, 626, y1), 6, 1); g.vlak((607, y0+3.5, 623, y1-3.5), 9, 1)
        for p in ([(644, 1181), (663.5, 1181), (670.5, 1218.5), (653, 1222.5), (645, 1201)], [(632, 1201), (645, 1201), (653, 1222.5), (639.5, 1232), (632, 1221)], [(617, 1221), (632, 1221), (639.5, 1232), (629.5, 1246.5), (617, 1240)], [(604, 1241), (617, 1241), (629.5, 1246.5), (626, 1263), (604, 1260)]): s_ = Polygon(p).buffer(-.8, join_style=2); g.vlak(s_, 7, 1); g.vlak(s_.buffer(-3, join_style=2), 9.5, 1)
        g.vlak((627, 1384, 667, 1420), 2, 26); g.paneel((634, 1391.5, 663, 1406), 'k2+1.5 r1.5', 2)
    beide(g, 679, zij); g.vlak([(664.5, 1181), (693.5, 1181), (686.5, 1219.5), (671.5, 1219.5)], 12, 1); acanthus(g, 679, 1186, 1215, 15, 12, 3); g.vlak(box(667, 1384, 691, 1420), 2, 26); g.knop(679, 1399, 10.5, 'k2+3 r2 k2-2 r6', 2); g.kroon(627, 731, 1384.5, 'r5+4 k3+2 r1', 1, links=2, rechts=2); g.kroon(627, 731, 1420, 'r4+4 k3-2', 1, links=2, rechts=2); m.gat.append(box(627, 1383, 731, 1420)); g.kroon(560, 796, 1441, 'r11+8 k6-2 r4-1', 0, links=0, rechts=0); m.muur((560, 1134, 796, 1441), N)
    # 18. Rondboog van diamantkoppen in blokwerk.
    q = poort(866, 977, 1417, 1251); g.raam(q, 3, [1251, 1306, 1361], 5, -12); h = [180, 163, 144, 126.5, 100, 80, 53.5, 36, 17, 0]; vol = poort(841.5, 1001.5, 1251, 1251); lang = [(826, 864, 1298, 1315), (826, 864, 1344, 1361), (839, 864, 1275, 1292), (839, 864, 1321, 1338), (839, 864, 1368, 1385)]
    for i, (a0, a1) in enumerate(zip(h, h[1:])):
        r1, u = (90, 8) if i == 4 else (82, 7) if i % 2 == 0 else (80, 3); s_ = Polygon([*cirkelboog(921.5, 1251, 56 if i % 2 else 53.5, a0, a1, stap=3), *cirkelboog(921.5, 1251, r1, a1, a0, stap=3)]).buffer(-.6, join_style=2); g.vlak(s_, u, 26)
        if i % 2 == 0: piramide(g, s_.buffer(-1.5, join_style=2).simplify(1.2), u, 6)
    for x0, x1, y0, y1 in lang: [(g.vlak((min(X_(x0), X_(x1)), y0, max(X_(x0), X_(x1)), y1), 4, 1), diamantblok(g, min(X_(x0+1.5), X_(x1-1.5)), max(X_(x0+1.5), X_(x1-1.5)), y0+1.5, y1-1.5, 4, 5)) for X_ in (lambda x: x, lambda x: 1843-x)]
    g.blokken((820, 1158, 1023, 1417), [1158, 1168, 1180, 1191.5, 1203, 1215, 1227, 1239, 1250, 1271, 1282, 1294, 1305.5, 1317, 1328.5, 1340, 1352, 1364, 1376, 1388, 1402, 1417], 44, [q, vol], 0, 1.6, diep=26); beide(g, 921.5, lambda: g.kroon(820, 866, 1271, 'r2+2 r9-1 k3+3 r4+2 r3+1', 0, links=0, rechts=2, diep=1)); g.vlak((820, 1112, 1023, 1158), 0, 26); g.kroon(820, 1023, 1158, 'r3+2', 0, links=0, rechts=0); g.kroon(820, 1023, 1138, 'k5+4 r5+3 k6+5 r4+2', 0, links=0, rechts=0)
    for x0, x1, l, r in ((820, 835, 0, 1), (836, 903, 1, 1), (904, 938, 1, 1), (939, 1007, 1, 1), (1008, 1023, 1, 0)): diamantblok(g, x0+.4, x1-.4, 1140, 1154.5, .5, 5, l, r)
    g.kroon(820, 1023, 1431, 'k5+3 r2 r4+2 p3-3', 0, links=0, rechts=0); g.vlak((820, 1417, 1023, 1442), 0, 26)


def afdak(g, x0, x1, xw, y0, y1, uit, xr=None, mat=N, tot=0):
    """De schuine bovenkant van een dorpel: vooraan op y0, bij de muur op y1; het einde loopt schuin van x0 naar xw (rechts van x1 naar xr).
    Met `tot` houdt de helling zover voor de muur al op."""
    z, d = g.H-y0, y0-y1; ka, kb = (xw-x0)/d, 0 if xr is None else (xr-x1)/d; g.zet(mat, 1, round(x0-ka*z, 2), round(x1-kb*z, 2), [-uit, z, -tot, z, -tot, z+d], round(ka, 5), round(kb, 5), 1)


def klos(g, wand, tekst, xa, xb, taps=None, krullen=(), kant=1, ribben=None, in_=3, mat=N, rib=.09, vol=(), lijnen=()):
    """Een console met het zijaanzicht `tekst` in de maten van de doorsnede (muurvlak op `wand`; kant -1 als die naar rechts uitsteekt).
    `taps` = (y0, y1, xa2, xb2) laat de console naar onderen smaller worden; `ribben` = [(xa, xb), ...] zijn de volle stroken, de rest ligt `in_` terug.
    `vol` = [(y0, y1), ...] zijn hoogten waar de console over de hele breedte vol is.
    `krullen` = [(x, y, straal, kant)] en `lijnen` = [(pad, dikte)] liggen op de wangen. Geeft een functie die zegt hoe ver de voorkant op hoogte y uitsteekt."""
    q = Polygon([(kant*(x-wand), g.H-y) for x, y in pad(tekst)]).buffer(0); q = max(delen(q), key=lambda d: d.area)
    y0, y1, a2, b2 = taps or (0, 1, xa, xb); z1 = g.H-y1; f = lambda x: x if not taps else a2+(x-xa)*(b2-a2)/(xb-xa); k = lambda x: (x-f(x))/(y1-y0)
    def stuk(p, a, e, da=0, de=0): g.zet(mat, 1, round(f(a)-k(a)*z1+da, 2), round(f(e)-k(e)*z1+de, 2), rond(p), *((round(k(a), 5), round(k(e), 5), 1) if taps else ()))
    def maak():
        if ribben: stuk(max(delen(unary_union([q.buffer(-in_, join_style=2), q.intersection(box(-in_-4, -9e3, 9e3, 9e3)), *[q.intersection(box(-9e3, g.H-e, 9e3, g.H-a)) for a, e in vol]])), key=lambda d: d.area), xa, xb); [stuk(q, a, e) for a, e in ribben]
        else: stuk(q, xa, xb)
        for w, dik in lijnen:
            for d in zonder_gaten(LineString([(kant*(x-wand), g.H-y) for x, y in pad(w)]).buffer(dik/2, quad_segs=2, cap_style=2)): stuk(d, xa, xa, -1.5, .6); stuk(d, xb, xb, -.6, 1.5)
        for cx, cy, r, w in krullen:
            c = (kant*(cx-wand), g.H-cy); s_ = LineString(spiraal_(*c, r*.93, w)).buffer(r*rib, quad_segs=2).union(Point(c).buffer(r*.18, quad_segs=4)); s_ = max(delen(s_), key=lambda d: d.area)
            for d in zonder_gaten(s_): stuk(d, xa, xa, -1.5, .6); stuk(d, xb, xb, -.6, 1.5)
    g.samen(maak); L = q.bounds
    def front(y): d = q.intersection(box(-9e3, g.H-y-.05, 9e3, g.H-y+.05)); return -d.bounds[0] if not d.is_empty else 0
    return front


def strakke_einden(g):
    """Een gebogen fronton snijdt zijn lijsten plat af op de kroonlijst: laat het eerste en laatste stuk van zo'n boog recht lopen over de lengte van die schuine snede, zodat het einde helemaal dicht is."""
    def lijst(weg, q, uit=0, dicht=0, *rest, oud=g.lijst):
        p = g.weg(weg); b = [u for u, _ in (leden(q) if isinstance(q, str) else q)]; b = max(b)-min(b)
        for eind in [e for e, soorten in ((0, (3, 4)), (-1, (3, 5))) if dicht in soorten and len(p) > 4]:
            r = p if eind == 0 else p[::-1]; dx, dy = abs(r[1][0]-r[0][0]), abs(r[1][1]-r[0][1]); weg_ = b*dx/max(dy, .1)*1.08; r = [r[0], *[v for v in r[1:-1] if math.dist(v, r[0]) > weg_], r[-1]]; p = r if eind == 0 else r[::-1]
        oud(p, q, uit, dicht, *rest)
    g.lijst = lijst


def scheef(g, i, y0, u0, y1, u1):
    """Leg alles vanaf onderdeel `i` (gemaakt met uit=0) op een hellend vlak: u0 voor de muur op hoogte y0 en u1 op hoogte y1."""
    k = (u1-u0)/(y1-y0); g.b.d[i:] = [{'g': u['g'] if isinstance(u, dict) and 'm' not in u else [u], 'm': [1, 0, 0, 0, 0, 1, round(k, 4), round(-u0-k*(g.H-y0), 2), 0, 0, 1, 0]} for u in g.b.d[i:]]


def rol(g, x0, y, uit, prof, mat=N):
    """Draaiwerk om een liggende as langs de muur; `prof` = [(afstand vanaf x0, straal), ...]."""
    g.b.d.append({'g': [[mat, 6, 0, 0, [round(v, 1) for u, r in [(prof[0][0], 0), *prof, (prof[-1][0], 0)] for v in (r, u)]]], 'm': [0, 0, 1, x0, 0, 1, 0, -uit, -1, 0, 0, round(g.H-y, 1)]})


class Doorsnee:
    """De doorsnede naast een aanzicht: `wand` is het muurvlak, `achter` waar de muur is afgesneden (rechts daarvan met kant -1 links)."""
    def __init__(s, g, wand, achter, kant=1): s.g, s.w, s.k, s.a = g, wand, kant, abs(achter-wand)

    def massa(s, y0, y1, delen_=(), dak=None, weg=(), bij=(), D=60, mat=N):
        """De doorgesneden steen van y0 tot y1. `delen_` = [(onder, leden, uit[, begin])] zoals in het aanzicht, `dak` = (y voor, uitsprong, y achter),
        `weg` en `bij` zijn stukken eraf en eraan in de maten van de plaat."""
        q = [box(0, y0, s.a, y1)]; naar = lambda v: Polygon([(s.k*(x-s.w), y) for x, y in s.g.vorm(v).exterior.coords]).buffer(0)
        for on, t, u, *w in delen_: p = leden(t, w[0] if w else 0); q.append(Polygon([(4, on), *[(-u-v, on-l) for l, v in p], (4, on-p[-1][0])]).buffer(0))
        if dak: q.append(Polygon([(-dak[1], dak[0]), (s.a, dak[2]), (s.a, dak[0])]))
        q = unary_union([*q, *map(naar, bij)]).buffer(.05).buffer(-.05)
        for v in weg: q = q.difference(naar(v))
        for d in delen(q):
            for e in zonder_gaten(d): s.g.b.d.append([mat, 0, 0, D, rond(Polygon([(s.w+s.k*x, s.g.H-y) for x, y in e.simplify(.08).exterior.coords]))])

    def over(s, i, xa, d=12, tot=None):
        """Zet alles vanaf onderdeel `i` van het aanzicht ook achter de snede, van opzij gezien; xa ligt `d` achter de snede.
        Zonder `tot` is dat alles tot aan de muur van het aanzicht."""
        L = max(4, s.a-2)
        def kort(u):                                                             # niets steekt achter de afgesneden muur uit
            if isinstance(u, dict): [kort(v) for v in u['g'] if 'm' not in u]
            elif u[1] == 0 and len(u) < 6 and u[3] > L > u[2]: u[3] = L
            elif u[1] == 1: u[4][::2] = [min(v, L) for v in u[4][::2]]
            elif u[1] == 4: u[4][1::2] = [min(v, L) for v in u[4][1::2]]
            elif u[1] == 5: u[2][1::2] = [min(v, L) for v in u[2][1::2]]
            return u
        for u in map(kort, json.loads(json.dumps(s.g.b.d[i:s.g.eind if tot is None else tot]))): s.g.b.d.append({'g': u['g'] if isinstance(u, dict) and 'm' not in u else [u], 'm': [0, s.k, 0, s.w, 1, 0, 0, d-xa, 0, 0, 1, 0]})

    def los(s, doe, xa, d=12):
        """Teken iets alleen achter de snede, van opzij gezien."""
        i = len(s.g.b.d); doe(); e = len(s.g.b.d); s.over(i, xa, d, e); del s.g.b.d[i:e]

    def wand(s, y0, y1, D=60, d=12, mat=WIT): s.g.b.d.append([mat, 0, d, D, [min(s.w, s.w+s.k*s.a), s.g.H-y1, max(s.w, s.w+s.k*s.a), s.g.H-y0]])


@blad('031L', 'Vensterborstweringen: vijftien dorpels en borstweringen in aanzicht en doorsnede', (-24, -4), 1524)
def _(b, H):
    g = Gevel(b, H); b.X = 9e3; m = Wand(g)
    def gat(x0, y0, x1, y1, links=1):
        """Het onderste stuk van een venster: kozijn en glas, afgesneden waar de tekening ophoudt."""
        m.gat.append(box(x0, y0, x1, y1)); s_ = box(x0+6, y0-9, x1+9, y1-6) if links else box(x0-9, y0-9, x1-6, y1-6); g.vlak((x0, y0, x1, y1), -12, 20, HOUT, [s_]); g.vlak(box(x0, y0, x1, y1).intersection(s_.buffer(.5)), -15, 19, GLAS)
    # 1 en 2. Dorpels: een rechte met een waterhol, en een met een kroonlijst.
    gat(120, 101, 200, 123); g.kroon(63, 200, 183.5, 'r56.5', 29, links=2, rechts=0); afdak(g, 63, 200, 120, 127, 122.5, 29); m.muur((48, 101, 200, 197)); d = Doorsnee(g, 279, 324); d.massa(117, 196, [(183.5, 'r56.5', 29)], (127, 29, 117), [Point(266, 184).buffer(5)], D=48); d.wand(101, 122, 48)
    T = 'o13+11 r29+27 r4+5 k17+15'; gat(122, 206, 200, 223); g.kroon(122, 200, 294, T, 0, links=2, rechts=0); afdak(g, 63, 200, 122, 231, 224, 58); m.muur((48, 206, 200, 308)); d = Doorsnee(g, 280, 324); d.massa(219, 308, [(294, T, 0)], (231, 58, 219), [Point(256, 282).buffer(6.5)], D=48); d.wand(206, 224, 48)
    # 3. Dorpel met een rondstaf en een fries van lopende golven.
    gat(479, 100, 548, 183); g.vlak(box(384, 100, 479, 184).difference(box(398, 90, 480, 170)), 14, 1); g.vlak((398, 100, 479, 171), 5, 1); g.lijst([(479, 159), (410, 159), (410, 100)], leden('h11+6 r.1+3', 5), 0); i = len(b.d); g.vlak((375, 220, 548, 268), 10, 1); T = 'h13+15 r11+1 k14-12'; g.kroon(375, 548, 221, T, 10, links=2, rechts=0)
    lofwerk(g, '031L', (384, 230, 547.6, 264), 10, 5, [(470, 234), (540, 234), (425, 233), (395, 232), (388, 247)], inkt=215, lek=.8, bol_=(2, 6, 2), cel=.6); m.muur((370, 100, 548, 285), N)
    d = Doorsnee(g, 612, 633); d.massa(183, 285, [(268, 'r47', 10), (221, T, 10)], None, [(601, 224, 607, 251)], D=60); d.wand(100, 183, 60, mat=N); d.over(i-3, 375, 12, i)
    # 4. Dorpel op een dubbele S-console.
    gat(808, 78, 877, 111); T, K = 'r34 k6+6 r5+3 r6+3', 'z13+10 r4+3'; i = len(b.d); g.lijst([(808, 127), (808, 78)], 'r16 r26+14 r5+8 k13+11 r10+3', 0); e = len(b.d); g.kroon(719, 877, 179, T, 74, links=2, rechts=0); afdak(g, 706, 877, 738, 128, 112, 86); g.kroon(738, 877, 196, 'z13+9 r4+3', 0, links=2, rechts=0); g.vlak((693, 196, 877, 213), 0, 1, WIT); j = len(b.d)
    g.kroon(738, 808, 196, K, 55, links=2, rechts=2, diep=6); klos(g, 997, '997,196 946,196 H938,204 V947,213 B962,213,958,240,983,240 B990,240,995,238,997,236', 738, 808, None, [(947, 204.5, 8, 1), (984, 224, 13, -1)], ribben=[(738, 744), (763, 773), (801, 808)], in_=4); [bol(g, x, 214, w, 4.5, uit=30, hoog=3) for x, w in ((753.5, 9), (787, 13))]
    m.muur((693, 78, 877, 252)); d = Doorsnee(g, 997, 1016); d.massa(106, 247, [(196, 'z13+9 r4+3', 0), (179, T, 74)], (128, 86, 106), D=90); d.wand(84, 110, 90); d.over(j, 738); d.over(i, 738, 12, e); lofwerk(g, '031L', (944.5, 197, 996.5, 241), -12, 4, [(975, 203), (950, 235)], inkt=215, lek=.8, bol_=(2, 7, 2.2), cel=.7)
    # 5. Dorpel op klossen met een ruitvormig vlak.
    gat(188, 324, 250, 358); T, K = 'r21 h9+4 r5+3', 'r6+5 z21+11'; i = len(b.d); g.lijst([(188, 364), (188, 324)], leden('r8+9 r45-6 h17+18 r9+5'), 0); g.vlak((109, 426, 188, 505), 14, 1); g.vlak((128, 446, 169, 487), 17, 1); g.lijst([(128, 487), (169, 487), (169, 446), (128, 446)][::-1], leden('p8-3', 3), 14, 1); g.kroon(109, 188, 426, K, 14, links=2, rechts=2, diep=6); j = len(b.d)
    g.kroon(109, 250, 426, K, 0, links=2, rechts=0); g.kroon(71, 250, 399, T, 38, links=2, rechts=0); afdak(g, 64, 250, 109, 364, 359, 45); m.muur((52, 324, 250, 512)); d = Doorsnee(g, 307, 326); d.massa(357, 512, [(426, K, 0), (399, T, 38)], (364, 45, 357), [Point(284, 400).buffer(4.5)], D=104); d.wand(324, 359, 104); d.over(i, 109, 12, j)
    # 6. Dorpel op een taps toelopende voluutconsole met een schelp.
    gat(489, 302, 548, 327); T = 'k12+8 r21+6 r4+5 k9+9 k9-9'; g.kroon(491, 548, 384, T, 0, links=0, rechts=0); i = len(b.d); g.kroon(384, 491, 384, T, 19, links=2, rechts=2, diep=6)
    f = klos(g, 611, '611,384 592,384 592,399 H567,421 B567,444,592,458,601,483 H586,494 V598,505 H611,493', 384, 491, (384, 488, 397, 478), [(591, 420, 18, 1), (598, 494, 10, -1)], ribben=[(384, 395), (480, 491)], in_=2.5); j = len(b.d)
    lofwerk(g, '031L', (394.5, 398, 481, 440), 0, 7, [(403, 438), (478, 438)], inkt=215, lek=.8, bol_=(4, 16, 2), cel=.6); scheef(g, j, 403, 33, 437, 43); [rol(g, x0, 494, 14, [(u, r) for u, r in (p if x0 < 430 else [(39-u, r) for u, r in p[::-1]])]) for x0, p in ((392, [(0, 5), (1, 9), (4, 10), (6, 8), (18, 9.5), (30, 9), (31, 12), (38, 12), (39, 8)]), (443, [(0, 5), (1, 9), (4, 10), (6, 8), (18, 9.5), (30, 9), (31, 12), (38, 12), (39, 8)]))]; g.vlak(box(424, 467, 452, 486).difference(box(431, 474, 445, 490)), 15, 1)
    m.muur((352, 302, 548, 514)); d = Doorsnee(g, 611, 634); d.massa(327, 514, [(384, T, 0)], D=130); d.over(i, 378); d.wand(302, 327, 130); lofwerk(g, '031L', (567, 399, 610.5, 505), -12, 5, [(601, 444), (570, 450), (568, 401), (572, 485)], inkt=215, lek=.8, bol_=(2, 7, 2.2), cel=.7)
    # 7. Rijke dorpel op een leeuwenconsole.
    gat(836, 240, 876, 277); T, K, V = 'r18 r5.5+4 r3+4 z17+14 r4+3 r6+2', 'k12+13', 'r3 k8+10 r3+3 r6+8'; g.vlak((706, 240, 836, 278), 58, 1); g.kroon(664, 876, 345, 'k14+15', 0, links=0, rechts=0); g.kroon(664, 876, 331.5, T, 44, links=0, rechts=0); g.kroon(664, 876, 506, V, 0, links=0, rechts=0); i = len(b.d); g.kroon(700, 841, 331.5, T, 86, links=2, rechts=2, diep=6); g.kroon(727, 813, 343, K, 45, links=2, rechts=2, diep=6)
    f = klos(g, 996, '996,343 951,343 B948,365,950,395,960,415 B968,430,980,448,984,463 B972,461,967,470,968,476 V978,486 996,486', 727, 813, None, [(973, 366, 19, 1), (979, 476, 9.5, -1)], ribben=[(727, 736), (804, 813)], in_=3); leeuw(g, 770, 374, 32, 40); j = len(b.d); lofwerk(g, '031L', (737, 405, 804, 470), 0, 13, [(742, 462), (798, 461), (739, 425), (803, 440), (803, 425)], inkt=215, lek=.8, bol_=(3, 16, 2.2), cel=.65); scheef(g, j, 408, 38, 462, 12)
    [steel(g, f'{770+s*46},362 B{770+s*46},385,{770+s*30},400,{770+s*6},404', 2.6, 1.6, 44) for s in (-1, 1)]; [rol(g, x0, 476, 18, [(0, 9), (w*.2, 10.5), (w*.5, 8.5), (w*.8, 10.5), (w, 9)]) for x0, w in ((735, 25), (781, 25))]; rol(g, 760, 476, 18, [(0, 10.5), (6, 11), (7, 8), (14, 8), (15, 11), (21, 10.5)])
    m.muur((664, 240, 876, 512)); d = Doorsnee(g, 996, 1016); d.massa(277, 512, [(345, 'k14+15', 0), (331.5, T, 44), (506, V, 0)], None, [Point(968, 332).buffer(8)], D=172); d.over(i, 672); lofwerk(g, '031L', (948, 342, 995.5, 487), -12, 5, [(988, 435), (951, 440), (955, 480), (950, 343), (993, 345)], inkt=215, lek=.8, bol_=(2, 7, 2.2), cel=.7)
    # 8. Dorpel op dubbele lisenen, met een verdiepte plaat met oren.
    gat(222, 528, 330, 588); T, K, V = 'r20 r1+2 z8+6 r1+2 r3+2', 'r5+4 k17+12', 'k12-9 r5 r.1-4'; i = len(b.d); g.lijst([(222, 600), (222, 536)], leden('r17+2 r22+3 r7+3 h15+14 r8+4', 2), 0); g.paneel((115, 536, 147, 586), 'r2.5+1.5 k3+2', 3); g.vlak((107, 528, 154, 600), 3, 1)
    for x0, x1, u, l, r in ((107, 155, 5, 2, 0), (155, 221, 18, 2, 2)): g.vlak((x0, 650, x1, 835), u, 1); g.kroon(x0, x1, 655, K, u, links=l, rechts=r); g.kroon(x0, x1, 847, V, u, links=l, rechts=r, w=13); g.vlak((x0-13 if l else x0, 847, x1+13 if r else x1, 915), u+13, 1)
    j = len(b.d); g.kroon(221, 330, 655, K, 0, links=0, rechts=0); g.kroon(221, 330, 847, V, 0, links=0, rechts=0, w=13); g.vlak((221, 847, 330, 915), 13, 1); g.kroon(81, 330, 633, T, 45, links=2, rechts=0); afdak(g, 69, 330, 107, 600, 594, 57)
    m.gat.append(box(243, 677, 331, 808)); g.vlak((243, 677, 330, 808), -17, 28); g.lijst([(330, 795), (256, 795), (256, 690), (330, 690)], leden('k9+10 r4+2', 3), -20); g.vlak([(330, 779), (285, 779), (285, 767), (273, 767), (273, 719), (285, 719), (285, 706), (330, 706)], -11, 20); g.lijst([(330, 779), (285, 779), (285, 767), (273, 767), (273, 719), (285, 719), (285, 706), (330, 706)], leden('p5.5-6', 9), -20)
    m.muur((94, 528, 330, 915), N); d = Doorsnee(g, 396, 443); d.massa(588, 915, [(655, K, 0), (633, T, 45), (847, V, 0, 13), (915, 'r68', 13)], (600, 57, 588), [Point(369, 633).buffer(5), [(390, 677), (401, 677), (413, 690), (413, 701), (407, 706), (407, 779), (413, 784), (413, 795), (401, 808), (390, 808)]], D=165); d.wand(528, 590, 165, mat=N); d.over(i, 90, 12, j)
    # 9. Zuilvoet op een taps toelopende S-console; de doorsnede steekt naar rechts uit.
    gat(578, 530, 668, 600, 0); T, K = 'r16 r3+2.5 k9+7 r4+1.5 p3-4', 'r3+1 k8+6'; g.kroon(578, 667, 646, K, 0, links=0, rechts=0); g.kroon(578, 667, 635, T, 13, links=0, rechts=0); g.vlak((578, 845, 795, 915), 7, 1); g.vlak((578, 690, 616, 845), -5, 20, WIT); m.gat.append(box(570, 690, 616, 845)); i = len(b.d)
    g.draai(719.5, 574, 45, 't8+4 r1-3 s6+2 r1 t7+2 r2-5 h9-3 r12', 0, 530); g.vlak((671, 574, 768, 587), 47, 1); g.vlak((668, 587, 773, 600), 52, 1); g.kroon(667, 772, 646, K, 52, links=2, rechts=2, diep=6); g.kroon(657, 782, 635, T, 63, links=2, rechts=2, diep=6)
    klos(g, 501, '501,646 553,646 B548,652,549,658,551,664 B555,680,553,695,546,708 B530,735,514,760,514,782 B514,795,519,800,521,807 501,807', 669, 770, (650, 806, 675, 764), [(515, 674, 15, 1), (508, 707, 6, -1), (508, 723, 5, 1)], -1, [(669, 717.5), (721.5, 770)], 3.5); g.vlak([(717, 650), (722, 650), (725, 806), (714, 806)], 3, 1)
    [g.vlak((x0, 806, x1, 812), 21, 1) for x0, x1 in ((670, 716), (722, 767))]; g.kroon(664, 772, 821, 't10+1.5', 25, links=2, rechts=2, diep=6); g.vlak((664, 821, 772, 846), 26, 1); g.vlak((659, 845, 778, 915), 32, 1)
    m.muur((578, 530, 795, 915)); d = Doorsnee(g, 501, 465, -1); d.massa(600, 915, [(646, K, 0), (635, T, 13), (915, 'r70', 7)], None, [(496, 690, 503, 845)], D=160); d.wand(530, 600, 160); d.over(i, 646); lofwerk(g, '031L', (501.5, 649, 553, 806), -12, 6, [(552, 740), (505, 715), (552, 651), (510, 800)], inkt=215, lek=.8, bol_=(2, 7, 2.2), cel=.7)
    # 10. Kraagsteen met liggende staafjes en een gedraaide rol.
    i = len(b.d); g.kroon(829, 912, 551, 'r4+1 z11+8 r9+5', 51, links=2, rechts=2, diep=6); f = klos(g, 995, '995,549 944,549 B944,570,958,580,976,588 B984,592,985,598,985,609 995,609', 829, 912); [steel(g, [(841, y), (900, y)], r, r, f(y)-.6) for y, r in ((567, 3.8), (579.5, 2.5), (585.5, 2.5), (595.5, 3.5))]
    rol(g, 815, 621, 15, [(0, 2), (2, 4), (7, 4), (7.5, 8), (10, 9), (11, 12), (16, 12), (17, 8), (28, 10), (38, 11.5), (47, 8.5), (48, 12.5), (58, 12.5), (59, 8.5), (68, 11.5), (78, 10), (92, 8), (93, 12), (98, 12), (99, 9), (101.5, 8), (102, 4), (107, 4), (109, 2)]); m.muur((808, 521, 926, 645)); d = Doorsnee(g, 995, 1012); d.massa(521, 645, D=132); d.over(i, 815)
    # 11. Kleine dorpel op een klosje met punten.
    gat(901, 657, 920, 692); T, K = 'r20 h4+4 r5+5', 'r1+5 k9+3 r4+2'; g.vlak((855, 657, 901, 679), 2, 1); i = len(b.d); g.lijst([(901, 678), (855, 678), (855, 657)], leden('r3+3 k9+7 r5+2', 2), 0); g.kroon(825, 920, 729, T, 25, links=2, rechts=0); afdak(g, 817, 920, 838, 700, 692, 34); g.vlak((839, 740, 901, 755), 14, 1); g.kroon(839, 901, 743, K, 14, links=2, rechts=2, diep=6); g.kroon(839, 901, 760, 't7+5', 14, links=2, rechts=2, diep=6); g.vlak((839, 759, 901, 781), 11, 1)
    [g.vlak([(x, 760.5), (x+15, 760.5), (x+7.5, 780.5)], 14, 1) for x in (840.5, 855.2, 870, 884.7)]; m.muur((808, 657, 920, 790)); d = Doorsnee(g, 967, 1012); d.massa(690, 790, [(729, T, 25)], (700, 34, 689), [Point(954, 730).buffer(4)], D=112); d.wand(657, 692, 112); d.over(i, 817, 12)
    # 12. Dorpel op een kleine S-console.
    gat(893, 799, 922, 815); T, K = 'r17 k9+7 r6+4', 'r3+2 k10+8 r7+4'; i = len(b.d); g.lijst([(893, 816), (893, 799)], leden('r9+4 r4+4 r15-3 r13+3 r7+4'), 0); g.kroon(845, 893, 867, K, 35, links=2, rechts=2, diep=6); klos(g, 993, '993,866 958,866 B958,888,970,890,976,897 B984,905,985,910,985,917 993,917', 845, 893); j = len(b.d); g.kroon(827, 922, 847, T, 51, links=2, rechts=0); g.vlak((822, 916, 922, 925), 13, 1)
    m.muur((808, 799, 922, 925)); d = Doorsnee(g, 993, 1012); d.massa(815, 925, [(847, T, 51), (925, 'r9', 13)], D=90); d.over(i, 831, 12, j); d.wand(799, 815, 90)
    # 13. De hoek van een borstwering met een voluutconsole op beide zijden, boven een stoep.
    gat(188, 937, 298, 1001); T, K, V = 'r25 h6+5 r9+1', 'r21 r4+4 r15-4 r4+4 r5+2 k11+9 r5+3', 'r18+3 r4+4 r5+2 k11+9 r5+3'; i = len(b.d); t = '373,1105 339,1105 H317,1129 B317,1150,330,1165,340,1182 B352,1200,364,1210,364,1224 B364,1234,357,1238,356,1238 355,1246 373,1246'
    g.kroon(128, 189, 1105, K, 34, links=2, rechts=2, diep=6); f = klos(g, 373, t, 128, 189, None, [(344, 1127, 19, 1)]); d13 = b.d.pop(); q = Polygon([(x-373, H-y) for x, y in pad(t)]).buffer(0); q2 = q.difference(q.difference(q.buffer(-5)).intersection(box(-99, H-1224, -9, H-1124))); q2 = max(delen(q2), key=lambda e: e.area)
    g.samen(lambda: [g.zet(N, 1, a, e, rond(p)) for a, e, p in ((128, 140, q), (140, 152, q2), (152, 165, q), (165, 176, q2), (176, 189, q))]+[b.d.append(u) for u in d13['g'][1:]]); j = len(b.d); g.kroon(128, 298, 1084, V, 0, links=2, rechts=0); g.kroon(104, 298, 1041, T, 58, links=2, rechts=0)
    omhoek(b, i, 128, 90); n = len(b.d); g.vlak((128, 1040, 298, 1246), 0, 88, N, [(215, 1105, 299, 1220)]); g.vlak((214, 1104, 298, 1221), -7, 40); g.vlak((128, 937, 188, 1002), 0, 60); [g.vlak((114, y0, 169, y1), 19, 40) for y0, y1 in ((937, 950), (957, 996))]; [g.vlak((128, y0, 159, y1), 11, 1) for y0, y1 in ((950, 957), (996, 1002))]
    g.vlak((124, 1246, 298, 1343), 21, 88); g.vlak((100, 1246, 124, 1293), 0, 88); g.vlak((67, 1293, 124, 1337), -8, 88); st = [(352, 1342), (250, 1342), *pad('246,1342 T5:246,1361')[1:], *pad('256,1361 B244,1368,245,1380,250,1387 B268,1396,287,1398,287,1408 B287,1418,280,1420,280,1430')]
    g.zet(N, 1, 67, 191, rond(Polygon([*[(x-373, H-y) for x, y in st], (-21, H-1430)]))); g.vlak((67, 1430, 191, 1441), 98, 1); g.vlak((67, 1440, 191, 1453), 140, 30, GROND)
    d = Doorsnee(g, 373, 396); d.massa(1002, 1453, [(1084, V, 0), (1041, T, 58), (1343, 'r97', 21)], None, [(371, 1105, 380, 1220)], [[(374, 1342), *st, (374, 1430)], (175, 1430, 374, 1453)], D=88); d.wand(937, 1002, 88, mat=N); d.over(i, 111, 12, j); lofwerk(g, '031L', (317, 1105, 372.5, 1245), -12, 5, [(319, 1175), (351, 1157), (371, 1108), (319, 1106)], inkt=215, lek=.8, bol_=(2, 7, 2.2), cel=.7); [b.d.append([N, 0, 14, 60, [354, H-y1, 374, H-y0]]) for y0, y1 in ((937, 950), (957, 996))]; b.d.append([N, 0, 26, 50, [362, H-1003, 374, H-938]])
    # 14. Zware dorpel op een taps toelopende voluutconsole met loofwerk op de wang.
    gat(524, 938, 576, 1002); T, K, V = 'r29 r4+5 r6+4 z17+11 r7+2', 'k13+7 r6+2', 't12+3 r.1-8 h11-7'; g.vlak((443, 938, 524, 1003), 22, 1, N, [(455, 930, 512, 991)]); g.vlak((454, 938, 513, 992), 18, 1); i = len(b.d); g.kroon(429, 576, 1066, T, 86, links=2, rechts=0); g.kroon(444, 523, 1085, K, 56, links=2, rechts=2, diep=6)
    klos(g, 659, '659,1084 612,1084 H593,1117 B593,1150,612,1178,626,1204 B642,1233,651,1262,651,1287 659,1287', 444, 523, (1088, 1287, 452, 515), [(628, 1118, 25, 1), (648, 1168, 7, -1), (649, 1184, 6, -1), (642, 1201, 8, -1)], ribben=[(444, 455), (512, 523)], in_=3); j = len(b.d); g.kroon(443, 576, 1085, 'k13+10 r6+2', 0, links=2, rechts=0)
    g.kroon(410, 576, 1310, V, 0, links=0, rechts=0, w=20); g.vlak((410, 1310, 576, 1397), 22, 1); g.vlak((410, 1397, 576, 1457), 47, 1); g.vlak((526, 1093, 576, 1263), -5, 30); m.gat.append(box(526, 1093, 577, 1263)); m.muur((410, 938, 576, 1457), N)
    d = Doorsnee(g, 659, 684); d.massa(1003, 1457, [(1085, 'k13+10 r6+2', 0), (1066, T, 86), (1310, V, 0, 20), (1397, 'r87', 22), (1457, 'r60', 47)], None, [(650, 1093, 664, 1263)], D=132); d.over(i+1, 430, 12, j); lofwerk(g, '031L', (592.5, 1086, 658.5, 1288), -12, 6, [(595, 1190), (594, 1088), (650, 1148), (650, 1214), (656, 1087)], inkt=215, lek=.8, bol_=(2, 7, 2.2), cel=.7); b.d.append([N, 0, 12, 100, [637, H-1003, 684, H-938]])
    # 15. Dorpel in een muur met diepe voegen, op een vlakke S-console en een zware plint.
    gat(705, 938, 791, 998, 0); T, K, V = 'r20 h11+9 r9+6', 'h6+9 r2+2', 'r2 k22-16 r7 r.1-4'; g.lijst([(792, 1008), (792, 938)][::-1], leden('r15+4 r24+6 r12+5 h8+9 r.1'), 0); g.kroon(705, 866, 1050, T, 72, links=0, rechts=2); afdak(g, 705, 882, 705, 1010, 1003, 87, 852); g.kroon(705, 792, 1058, K, 0, links=0, rechts=0); g.vlak((705, 1079, 769, 1152), -4, 30); m.gat.append(box(700, 1079, 769, 1152)); i = len(b.d)
    g.kroon(792, 851, 1058, K, 57, links=2, rechts=2, diep=6); klos(g, 994, '994,1057 938,1057 938,1066 B936,1085,948,1100,965,1114 B978,1125,984,1135,984,1143 B984,1152,976,1154,975,1156 975,1177 994,1177', 792, 851); j = len(b.d); g.vlak((705, 1177, 860, 1263), 35, 1); g.kroon(770, 896, 1276, 'h12-11 r1', 50, links=2, rechts=0); g.vlak((770, 1276, 896, 1355), 50, 1); g.kroon(770, 896, 1385, V, 50, links=2, rechts=0, w=20); g.vlak((705, 1385, 896, 1460), 74, 1)
    m.gat.append(box(700, 1263, 770, 1385)); g.vlak((705, 1263, 770, 1385), -14, 30, LEI); m.gat += [box(861, y0, 897, y1) for y0, y1 in ((993, 1003), (1081, 1092), (1166, 1177), (1255, 1264))]; g.vlak((855, 938, 896, 1270), -7, 26); m.muur((705, 938, 896, 1460), N)
    d = Doorsnee(g, 994, 1013); d.massa(1004, 1460, [(1058, K, 0), (1050, T, 72), (1263, 'r86', 35), (1276, 'h12-11 r1', 50), (1355, 'r79', 50), (1385, V, 50, 20), (1460, 'r75', 74)], (1010, 87, 1003), [(990, 1083, 1001, 1092), (990, 1166, 1001, 1174)], D=92); d.over(i, 781, 12, j); [b.d.append([N, 0, 12, 92, [994, H-y1, 1013, H-y0]]) for y0, y1 in ((938, 993),)]; b.d.append([N, 0, 13, 92, [1001, H-1005, 1013, H-990]])


def glas_(g, m, vak, hout, uit=-12, stijl=7):
    """Een stuk van een venster dat door de rand van de tekening is afgesneden; `hout` zegt waar het kozijn zit (l, r, b, o)."""
    x0, y0, x1, y1 = vak; m.gat.append(box(*vak)); q = box(x0+(stijl if 'l' in hout else -1), y0+(stijl if 'b' in hout else -1), x1-(stijl if 'r' in hout else -1), y1-(stijl if 'o' in hout else -1))
    g.vlak(vak, uit, 20, HOUT, [q]); g.vlak(box(*vak).intersection(q.buffer(.5)), uit-3, 19, GLAS)


@blad('032L', 'Vensterbekroningen: zeven kroonlijsten en frontons op consoles, in aanzicht en doorsnede', (20, -5), 1537)
def _(b, H):
    g = Gevel(b, H); b.X = 9e3; m = Wand(g)
    # 1. Kroonlijst op voluutconsoles met palmet, kralen en een hangend blad.
    T, V = 'r31 h4+6 r5 o22+10 r8+6 r7+2', 'o25+13 r3+1'; g.vlak((203, 96, 505, 123), 66, 1); g.kroon(203, 506, 199, T, 68, links=0, rechts=2); g.kroon(203, 524, 227, V, 3, links=0, rechts=0); g.vlak((422, 226, 480, 470), 1, 1)
    glas_(g, m, (203, 394, 339, 470), 'br'); g.vlak([(203, 338), (395, 338), (395, 470), (339, 470), (339, 394), (203, 394)], -6, 26); g.lijst([(203, 339), (394, 339), (394, 470)], leden('h14+13 r3+3 r12'  , 14), -20); m.gat.append(box(200, 320, 413, 471))
    for x0, x1 in ((203, 338), (352, 408)): m.gat.append(box(x0-(5 if x0 < 210 else 0), 241, x1, 297)); g.vlak((x0, 241, x1, 297), -5, 26); g.lijst([(x0, 292), (x1-5, 292), (x1-5, 246), (x0, 246)][::-1] if x0 < 210 else [(x0+5, 292), (x0+5, 246), (x1-5, 246), (x1-5, 292)], leden('h5+4', 15), -20, 0 if x0 < 210 else 1)
    i = len(b.d); g.kroon(421, 478, 227, V, 43, links=2, rechts=2, diep=6); f = klos(g, 102, '102,227 130,227 H163,262 B163,290,140,310,127,338 B122,350,122,357,130,357 H149,373 V130,394 102,394', 420, 479, (228, 394, 428, 474), [(128, 255, 26, 1), (131, 374, 14, -1)], -1, [(420, 430.5), (468.5, 479)], 2.5, lijnen=[('151,238 B160,258,158,280,146,298 B130,322,117,345,113,366', 1.6), ('108,300 B112,285,122,282,134,287', 2.4), ('108,316 B114,298,122,294,132,294', 2.4)])
    j = len(b.d); lofwerk(g, '032L', (430, 229.5, 469, 283), 0, 9, [(437, 285), (459, 280), (436, 280), (462, 276)], inkt=205, lek=.8, bol_=(3, 8, 2), cel=.55); scheef(g, j, 232, 47, 268, 57)
    [bol(g, 450, y, 4, 4, uit=f(y)-2.7, hoog=4) for y in range(284, 384, 8)]; z0 = H-441; k = 20/49; g.zet(N, 0, round(-2+k*z0, 2), 2, rond(Polygon([(x, H-y) for x, y in pad('428,390 B428,415,440,430,451,441 B462,430,474,415,474,390')])), round(-k, 5), 0, 1); j = len(b.d); lofwerk(g, '032L', (431, 381, 472, 434), 0, 9, [(434.5, 402), (466.5, 400), (460, 415), (440, 428)], inkt=205, lek=.8, bol_=(3, 10, 2.2), cel=.55); scheef(g, j, 392, 22, 441, 2)
    m.muur((203, 199, 524, 470)); d = Doorsnee(g, 102, 70, -1); d.massa(96, 394, [(199, T, 68), (227, V, 3)], None, [(97, 241, 104, 297), (96, 340, 104, 396)], [(101, 96, 168, 124), '95,310 112,310 112,322 109,325 B106,335,98,338,96,340'], D=84); d.over(i, 414); lofwerk(g, '032L', (103, 268, 153, 344), -12, 7, [(106, 275), (108, 337), (105, 300)], binnen=Polygon([(103, 268), (118, 278), (134, 282), (143, 272), (149, 268), (146, 290), (122, 330), (106, 330), (103, 310)]), inkt=205, lek=.8, bol_=(3, 10, 2.2), cel=.55); b.d.append([WIT, 0, 14, 84, [78, H-470, 96, H-394]])
    # 2. Kroonlijst met een schuin dak op pilasters met een voluut en groeven, in een muur met voegen.
    T, V, W = 'r31+0 r.1+4 z19+14 r10+1', 'h12+7 r4+1 k13+14', 'r6+6 t12+5'
    def kroon2(X):
        g.kroon(564, X, 182, T, 82, links=2, rechts=0); afdak(g, 545, X, 692, 122, 92, 101, tot=20); z, k = H-122, (692-545)/30; g.zet(N, 1, round(545-k*z, 2), X, [-20, z, 0, z, 0, z+30], round(k, 5), 0, 1); g.kroon(628, 696, 211, V, 50, links=2, rechts=2, diep=6)
        klos(g, 1007, '1007,210 980,210 H944,243 B944,262,958,276,974,279 974,290 B984,291,991,300,991,308 991,388 1007,388', 628, 696, None, [(981, 243, 20, 1)], ribben=[(628, 638), (656.5, 667.5), (686, 696)], in_=3, vol=[(280, 302)])
        for x in (648.5, 675.5): g.vlak(Point(x, 302).buffer(9.5).union(box(x-9.5, 280, x+9.5, 302)).intersection(box(0, 280, 9e3, 302)).difference(poort(x-7.5, x+7.5, 330, 309)), 16, 1)
        g.kroon(628, 696, 407, W, 16, links=2, rechts=2, diep=6); g.vlak((630, 406, 697, 470), 16, 1, N, [(642, 419, 686, 471)]); g.vlak((641, 418, 687, 470), 12, 1); g.lijst([(646, 470), (646, 423), (682, 423), (682, 470)], 'h4+3', 12)
        if X > 700: g.kroon(696, X, 211, V, 4, links=0, rechts=0); g.kroon(696, X, 407, W, 0, links=0, rechts=0)
    kroon2(895); glas_(g, m, (720, 450, 895, 470), 'bl'); m.gat.append(box(717, 230, 896, 360)); g.vlak((716, 229, 895, 361), -5, 26); m.gat += [box(520, y-3.5, 629, y+3.5) for y in (155, 262, 367, 465)]; g.vlak((545, 140, 630, 470), -5, 26); m.muur([(545, 122), (692, 92), (895, 92), (895, 470), (545, 470)], N)
    d = Doorsnee(g, 1007, 1030); d.massa(84, 515, (), None, [(1000, y-3.5, 1012, y+3.5) for y in (155, 262, 367, 465)], D=150); d.los(lambda: kroon2(690), 545)
    # 3. Fronton op consoles met drie groeven; de schuine lijst loopt dood op de kroonlijst.
    T, V = 'r30 r.1+3 o13+12 r9+3', 'h8+8 r2+3 t10+3 o25+22 r7+4'; g.kroon(290, 537, 827, T, 153, links=0, rechts=2); g.kroon(290, 498, 880, V, 0, links=0, rechts=0); q = leden('h6+6 t8+5 r.1+2 o30+27 r9+7 r31+109 h15+8 r8+5'); L, w = q[-1]; p = [(290, 662.5), (555, 775)]; g.lijst(p, [(u-L, v) for u, v in q], 0, 5); g.lijst(p, leden('z26+14 r10+2', w+2), 0, 6)
    i = len(b.d); g.kroon(362, 452, 880, V, 83, links=2, rechts=2, diep=6); f = klos(g, 102, '102,879 185,879 B188,920,180,945,165,968 119,1030 119,1060 102,1060', 362, 452, None, (), -1, [(362, 375), (389, 401), (414, 426), (440, 452)], 5, vol=[(879, 919), (1019, 1062)]); [g.knop(x, y, 6.5, 'k2+2 r1 k3-1', u) for x in (382, 407.5, 433) for y, u in ((898, 83.5), (1041, 17))]
    for x in (382, 407.5, 433): g.vlak(box(x-7, 912, x+7, 920).difference(poort(x-6.8, x+6.8, 930, 919)), f(916), 1, klein=.3)
    g.kroon(362, 452, 1071, 'r4+3 t8+4', 17, links=2, rechts=2, diep=6); g.vlak((363, 1070, 452, 1112), 17, 1, N, [(374, 1083, 442, 1113)]); g.vlak((373, 1082, 443, 1112), 6, 1); g.lijst([(385, 1112), (385, 1094), (431, 1094), (431, 1112)], leden('h11+9', 1), 6); j = len(b.d)
    glas_(g, m, (205, 1062, 261, 1112), 'br'); g.lijst([(205, 1062), (261, 1062), (261, 1112)], 'r29+2 r8+8 r30+6 h17+15 r10+3', 0); m.muur([(290, 700), (498, 700), (498, 1112), (205, 1112), (205, 892), (290, 892)])
    d = Doorsnee(g, 102, 80, -1); d.massa(484, 1064, [(827, T, 153), (880, V, 0)], None, (), ['101,777 101,645 V107,638 T-5:110,624 B116,612,130,606,137,592 144,589 144,577 236,577 241,587 253,587 253,553 V260,537 266,535 266,528 270,526 B275,512,278,500,286,497 286,484 81,484 81,777', '101,970 136,970 136,980 B132,983,124,988,122,996 118,1000 118,1027 112,1028 112,1033 104,1034 104,1064 90,1064 90,970'], D=126); d.over(i, 352, 12, j)
    # 4. Kroonlijst op smalle voluutconsoles met een omlijsting met oren.
    T, V = 'r15 r7+3 o13+10 r5+3', 'h6+6 r3+1 k8+10'; g.kroon(490, 560, 514, T, 20, links=0, rechts=0); g.kroon(490, 690, 531, V, 3, links=0, rechts=0); i = len(b.d); g.kroon(545, 690, 514, T, 43, links=2, rechts=0); j = len(b.d); g.kroon(580, 627, 531, V, 22, links=2, rechts=2, diep=6)
    klos(g, 757, '757,530 737,530 H715,546 B715,566,740,585,741,602 737,601 H725,609 V733,618 757,618', 580, 627, None, [(738, 545, 12, 1), (734, 609.5, 6.5, -1)], ribben=[(580, 587), (601, 607), (620, 627)], in_=2.5); p = [(604, 735), (604, 702), (592, 702), (592, 640), (690, 640)]; g.lijst(p, 'r3+2 r3-1 h8+4 r8+2', 5); e = len(b.d)
    g.vlak([*p, (690, 664), (628, 664), (628, 735)], 5, 1); g.vlak([(628, 664), (690, 664), (690, 680), (644, 680), (644, 735), (628, 735)], 2, 1); glas_(g, m, (644, 680, 690, 735), 'bl'); m.gat.append(box(642, 546, 691, 601)); g.vlak((641, 545, 690, 602), -4, 26); m.muur([(490, 474), (690, 474), (690, 735), (562, 735), (562, 640), (490, 640)])
    d = Doorsnee(g, 757, 780); d.massa(474, 688, [(514, T, 20), (531, V, 3)], None, (), [(744, 618, 760, 688)], D=92); d.over(j, 563, 12, e); d.los(lambda: g.kroon(545, 625, 514, T, 43, links=2, rechts=0), 545)
    # 5. De hoek van een fronton boven een rondboog, met een grote voluutconsole aan twee kanten.
    T, V, W = 'r28 h7+6 r3+3 t7+4', 'r4 r3+3 o8+14 r3+4', 'h20+17 r4+2 r5+2'; i = len(b.d); g.kroon(744, 784, 833, V, 74, links=2, rechts=2)
    f = klos(g, 740, '740,829 697,829 H646,880 B646,915,662,940,672,962 716,1060 B704,1068,698,1080,701,1092 H686,1113 V710,1137 B728,1137,738,1125,740,1112', 744, 784, None, [(697, 877, 29, 1), (708, 1113, 15, -1)], ribben=[(744, 752.5), (775.5, 784)], in_=3, rib=.06, lijnen=[('679,905 B692,917,718,915,735,904 735,1040 679,905 682,906', 2), ('655,880 B655,912,672,940,681,961 727,1062 B734,1080,734,1100,728,1115', 1.4), ('720,1066 B707,1070,703,1080,704,1090', 1.6), ('722,1076 B712,1078,708,1086,708,1094', 1.6)])
    j = len(b.d); palmet(g, 764, 862, 24, 28, 5, f(850)-2.5, krullen=1); g.kroon(683, 830, 815, T, 108, links=2, rechts=0); g.kroon(672, 830, 770, W, 121, links=2, rechts=0); e = len(b.d); omhoek(b, i, 740); del b.d[e-1]; del b.d[e-2]
    g.kroon(683, 1030, 815, T, 108, links=2, rechts=0); g.kroon(672, 676, 770, W, 121, links=2, rechts=0); q = leden('o10+14 r4+4 r26+88 h7+6 r2.5+3 r7.5+4'); L, w = q[-1]; p = [(672, 770), (1030, 637)]; g.lijst(p, [(u-L, v) for u, v in q], 0, 4); g.lijst(p, leden('h19+17 r4+2 r5+2', w+2), 0, 7); n = L/math.cos(math.atan((770-637)/358)); g.vlak([(672+n/((770-637)/358), 771), (1030, 637+n-1), (1030, 771)], 0, 26)
    g.kroon(786, 1030, 833, V, 0, links=0, rechts=0); g.kroon(784, 1030, 912, 'r3+2 r4+3 r3+2', 0, links=0, rechts=0); [g.vlak((x0, 829, x1, 1200), 8, 1) for x0, x1 in ((740, 752.5), (775.5, 786))]; g.vlak((750, 829, 778, 1200), 4, 1)
    B = lambda r: Polygon([(1030-r, 1200), *cirkelboog(1030, 1161, r, 180, 90), (1030, 1200)]); archivolt(g, 1030, 1161, 201, leden('r26+3 r3+3 h9+6 r6+2'), 0, 1200, -1); g.vlak(B(245.5).difference(B(201)), 0, 86)
    g.vlak(B(201).difference(B(193)), -12, 20, HOUT); g.vlak(B(193.5), -15, 19, GLAS); P = lambda x, y, r: max(delen(box(x, y, 1010, 1100).difference(B(r))), key=lambda d: d.area); q, q2 = P(794, 923, 245), P(803, 931, 252)
    g.vlak(P(793.5, 922.5, 247), -3, 80, N, [q2]); g.vlak(q2.buffer(.5), -7, 80); g.vlak(box(740, 769, 1030, 907), 0, 86); g.vlak(box(740, 907, 1030, 1200).difference(B(245)), 0, 86, N, [q])
    # 6. Fronton van bergsteen met urnen en voluten.
    T = 'r.1+3 h12+9 r8+8 h9+6 r16+15'; g.vlak((68, 1420, 454, 1460), 0, 40); g.vlak((68, 1460, 454, 1476), 2, 40); g.kroon(68, 454, 1420, T, 0, links=0, rechts=2, diep=40); q = leden('r.1+3 h8+9 r7+8 h8+6 r15+15'); L, w = q[-1]; p = [(68, 1312), (218, 1240), (497, 1374)]; g.lijst(p, [(u-L, v) for u, v in q], 0, 5, zak=40); g.lijst(p, leden('r4+2 z11+11 r5+2', w), 0, 6, zak=40)
    veld = Polygon([(68, 1375), (68, 1350), (218, 1278), (424, 1375)]); voeg = unary_union([LineString(v).buffer(.9, cap_style=2) for v in ([(161, 1314), (161, 1361)], [(276, 1314), (276, 1361)], [(143, 1314), (293, 1314)], [(68, 1361), (395, 1361)])])
    g.vlak(veld.difference(voeg), 0, 40); g.vlak(voeg.intersection(veld), -1.8, 38, MORTEL); [g.lint([(x, 1420), (x, 1460)], 1, 0, .4, MORTEL) for x in (77, 357)]
    def urn(cx, y0, y1, dx, voet):
        """Een urn op een voetstuk; `y0` is de onderkant van het voetstuk en `y1` de onderkant van de dekplaat."""
        g.vlak((cx-20.5, y1, cx+20.5, y0), 28, 13); g.kroon(cx-20.5, cx+20.5, y1, 'h5+5 r5+4.5', 28, links=2, rechts=2, diep=13); g.vlak((cx-20.5, y1-20, cx+20.5, y1-9), 28, 13); g.kroon(cx-20.5, cx+20.5, y0, voet, 28, links=2, rechts=2, diep=13)
        g.draai(cx, y1-20, 17, [(0, 0), (4, 0), (5, -2), (12, -4), (18, -4), (22, -2), (22, -1), (26, -1), (26, -4), (32, 0), (40, 3), (48, 4), (55, 3), (62, -2), (63, -4), (66, -4), (66, -2.5), (69, -2.5), (69, -5), (73, -9), (78, -14), (81, -13.5), (83, -16)], 8)
    urn(217.5, 1236, 1175, 0, 'r10+6 h5-6'); urn(432, 1345, 1272, 0, 'r9+7 h5-7')
    k = unary_union([Polygon(pad('262,1177 B290,1172,312,1195,330,1228 B345,1256,360,1278,390,1300 368,1290 B350,1272,340,1258,328,1240 B312,1210,295,1194,277,1194 B262,1194,252,1202,251,1212 247,1205 237,1200 B243,1185,250,1178,262,1177')).buffer(0), Point(264, 1218).buffer(17), Polygon(pad('237,1200 B252,1172,258,1160,254,1146 244,1127 B262,1127,272,1145,262,1177')).buffer(0), Point(243, 1141).buffer(14)])
    def voluten(s_):
        X = lambda x: x if s_ > 0 else 435-x; g.vlak(Polygon([(X(x), y) for x, y in k.exterior.coords]).buffer(0).intersection(box(68, 0, 999, 9e3)), 22, 6); krul(g, X(243), 1141, 11.5, s_, 90, 1.4, .22, uit=22); krul(g, X(264), 1218, 14.5, -s_, 90, 1.4, .22, uit=22)
        r = LineString(pad('262,1183 B287,1178,306,1200,325,1233 B338,1256,350,1272,372,1288')); r = LineString([(X(x), y) for x, y in r.coords]).intersection(box(70, 0, 999, 9e3)); steel(g, list(r.coords), 1.4, 1.4, 22); steel(g, [(X(x), y) for x, y in pad('241,1194 B256,1170,268,1150,252,1133')], 1.4, 1.4, 22)
    voluten(1); voluten(-1); k2 = unary_union([Point(405, 1243).buffer(11), Point(393, 1278).buffer(12), LineString(pad('404,1238 B392,1246,395,1262,394,1276')).buffer(6), Polygon([(384, 1284), (412, 1262), (412, 1300), (402, 1301)])]); g.vlak(k2, 22, 6); krul(g, 405, 1243, 8.5, 1, 90, 1.3, .25, uit=22); krul(g, 393, 1278, 9.5, -1, 90, 1.3, .25, uit=22)
    # 7. Kroonlijst op pilasters met een schuin aflopend blok met drie groeven.
    T, V, A = 'r24 h5+6 r5+2 o14+21 r5+2', 'h12+11 r4+1 k14+11', 'r21+4 r21+5 r5+5 h8+10 r7+4'
    def kroon7(X):
        g.kroon(578, X, 1275, T, 66, links=2, rechts=0); afdak(g, 547, X, 627, 1222, 1215, 97); g.kroon(636, X, 1306, V, 8, links=2, rechts=0); g.kroon(687, 751, 1306, V, 29, links=2, rechts=2, diep=6); g.vlak((636, 1305, 687, 1386), 8, 1); g.vlak((650, 1324, 671, 1367), 8+2.5, 1); g.lijst([(650, 1367), (650, 1324), (671, 1324), (671, 1367)], leden('p7-2.5', 2.5), 8, 1)
        klos(g, 1010, '1010,1305 981,1305 1002,1386 1010,1386', 687, 751, None, (), 1, [(687, 694), (706, 713), (725, 732), (744, 751)], 4, vol=[(1305, 1321), (1375, 1387)]); f = lambda y: 29-(y-1306)*21/80
        for x in (700, 719, 738): i = len(b.d); g.vlak(box(x-6.5, 1314, x+6.5, 1322).difference(poort(x-6, x+6, 1330, 1322)), 0, 4, klein=.3); scheef(g, i, 1306, 29, 1386, 8)
        g.kroon(636, 687, 1447, A, 6, links=2, rechts=0); g.vlak((636, 1446, 687, 1475), 6, 1); g.lijst([(646, 1475), (646, 1459), (675, 1459), (675, 1475)], 'h4+2.5', 6)
    kroon7(890); g.vlak((751, 1305, 890, 1386), 7, 1); g.vlak((768, 1324, 890, 1368), 9.5, 1); g.lijst([(890, 1368), (768, 1368), (768, 1324), (890, 1324)], leden('p7-2.5', 2.5), 7); glas_(g, m, (753, 1447, 890, 1475), 'bl'); g.lijst([(753, 1475), (753, 1447), (890, 1447)], A, 6); m.muur((608, 1215, 890, 1475)); m.gat = []
    d = Doorsnee(g, 1010, 1035); d.massa(1200, 1475, D=234); d.los(lambda: (kroon7(752), g.lijst([(753, 1475), (753, 1447), (760, 1447)], A, 6)), 547)
