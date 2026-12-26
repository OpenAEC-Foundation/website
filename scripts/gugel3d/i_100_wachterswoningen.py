"""Gugel, plaat III.5: wachterswoningen. Zeven woningen voor spoorwegwachters: de plattegronden liggen met lage muren in het vlak van de plaat, vier huizen zijn
opengesneden (fig. 1b, 2b, 4b, 5b) en twee staan er heel (fig. 3b, 6b). De diepte van de doorsneden en de huizen komt uit de plattegrond van dezelfde woning.
Gesneden metselwerk is baksteenrood, gesneden hout is kops."""
from i_59_verschillende_vloeren import *
from i_96_doorsneden import balk_, balkvloer, booglijn, boogopening, deur_96, langs, plak, planken, snij, zijmuur, zijraam
from plan import *

B_100 = '134L'

# ---- De plattegronden ----
def laag(g, naam, vak, uit_, bin_, muren, ramen, deuren, huis=(), hout=(), extra=(), **k):
    """Een plattegrond met lage muren uit nagemeten vakken: `uit_` en `bin_` zijn de buiten- en binnenkant van de buitenmuren, `hout` de wanden van een schuurtje."""
    (x0, y0, x1, y1), (a0, b0, a1, b1) = uit_, bin_; rond_om = [(x0, y0, x1, b0), (x0, b1, x1, y1), (x0, y0, a0, y1), (a1, y0, x1, y1)]; half = ((x0+a0)/2, (y0+b0)/2, (x1+a1)/2, (y1+b1)/2)
    open__ = unary_union([box(*v) for v in (*ramen, *deuren)]); dicht_ = [d for v in (*rond_om, *muren) for d in delen(box(*v).difference(open__))]
    plan(g, naam, vak, h=13, vloer=2, lijn=0, snede=BAK, wis=[vak], bij=dicht_, ramen=ramen, deuren=deuren, huis=[half, *huis], overal=1, extra=[*extra, *((d, 0, 15, HOUT) for v in hout for d in delen(box(*v).difference(open__)))], **k)


def wangen(*v): return [(q, 0, 3.4, N) for q in v]


def fig_1a(g):
    laag(g, '1a', (157, 546, 331, 756), (172, 597, 328, 751), (184.5, 609, 315, 740), [(184, 658, 316, 663), (243, 650, 247, 660), (254, 650, 258, 660), (243, 660, 258, 667)],
         [(187, 597, 205, 609), (297, 597, 314.5, 609), (172, 699, 184.5, 717), (315, 699, 328, 717), (315, 634.5, 328, 652), (234, 740, 267.5, 751)], [(172, 626, 184.5, 656), (240, 597, 262, 609), (207, 658, 230, 663)], hout=[(201, 550.5, 298, 555), (201, 555, 206, 596.8), (293.5, 555, 298, 596.8), (268.5, 555, 273.5, 573), (268.5, 592, 273.5, 596.8)],
         trap=[[recht(272, 609, 296, 630.5, 4, '>'), wentel(296, 634, 2, (296, 609, 315, 658), -90, 90, 9), recht(276, 638, 296, 658, 4, '<')]], stoep=[recht(160, 628, 171.6, 656, 2, '>')],
         extra=[*wangen((158, 622, 171.6, 628), (158, 656, 171.6, 662)), ((206.2, 555.2, 293.3, 596.8), 0, 2, HOUT), ((240, 667.4, 261, 679), 2, 6, LOOD), ((274, 556, 293, 568), 2, 5, HOUT)], bed=[(186, 717.5, 232, 739, 'l'), (268, 717.5, 314, 739, 'r')], fornuis=[(233.5, 639.5, 256.5, 649.6)], pot=[(284, 562, 3)])


def fig_2a(g):
    laag(g, '2a', (469, 538, 649, 756), (473, 542, 632.7, 752), (484, 554.4, 619.8, 740), [(537, 554, 542.4, 649), (484, 648.2, 620, 653.5), (590.8, 554, 595.6, 591), (595, 588.4, 620, 591)],
         [(473, 600, 484, 618.4), (473, 679, 484, 697), (619.8, 679, 632.7, 697), (535.6, 740, 567.4, 752), (547, 542, 560.6, 554.4), (603, 542, 613.6, 554.4)], [(619.8, 595, 632.7, 622), (501, 648.2, 524.4, 653.5), (582.3, 648.2, 605.4, 653.5), (598, 588.4, 617, 591)],
         trap=[[recht(570.5, 580, 590.6, 600, 3, '^'), wentel(567, 579, 1.5, (543, 555, 590.6, 580), 0, -180, 10), recht(543, 580, 564, 592, 2, 'v')]], stoep=[recht(633, 594.5, 645, 622.5, 2, '<')],
         extra=[*wangen((633, 589, 646, 594.5), (633, 622.5, 646, 629)), ((542.6, 654, 563, 664), 2, 6, LOOD), ((596, 555, 619.4, 568), 2, 5, HOUT)], bed=[(486, 556, 536, 581.5, 'l'), (485, 714, 535, 739.4, 'l'), (569, 714, 618.6, 739.4, 'r')], fornuis=[(543.4, 629, 563, 647)], pot=[(608, 562, 3)])


def fig_3a(g):
    laag(g, '3a', (745, 505, 937, 756), (749, 518.5, 932.8, 751.8), (761, 530.5, 919, 738.8), [(818.8, 530, 822, 632), (760, 555.4, 820, 558), (862, 530, 865.2, 582), (862, 578.6, 920, 583.8), (760, 630.4, 920, 635.2), (864, 606.2, 898, 608.6)],
         [(780.6, 518.5, 798, 530.5), (884.7, 518.5, 902, 530.5), (749, 586.4, 761, 609.6), (749, 662, 761, 686), (919, 586.4, 932.8, 609.6), (919, 662, 932.8, 686), (818, 738.8, 861.5, 751.8)], [(825, 518.5, 857.4, 530.5), (818.8, 534, 822, 553), (818.8, 592, 822, 610), (862, 537, 865.2, 561), (825, 630.4, 855, 635.2)],
         trap=[[recht(864, 584.4, 897, 606, 5, '>'), wentel(897, 607.4, 1.5, (897, 584, 918.6, 630), -90, 90, 7), recht(864, 608.8, 897, 630, 5, '<')]],
         extra=[((816, 507.5, 867, 518.2), 0, 1, N), ((822, 513.5, 861, 518.2), 1, 2, N), ((788.5, 610, 818.4, 630), 2, 8, LOOD), ((775.5, 618, 788, 630), 2, 13, BAK), ((775.5, 635.5, 788, 662.5), 2, 9, WIT), ((775.5, 531.5, 818.4, 540), 2, 7, HOUT), ((762, 531.5, 775, 543), 2, 5, HOUT)], pot=[(768.6, 543, 3)])


def fig_4a(g):
    laag(g, '4a', (156, 1188, 333, 1402), (169.5, 1193, 329, 1397.8), (180.4, 1203.8, 317.2, 1386), [(208, 1227, 270, 1231), (213, 1235.4, 271, 1238), (213, 1227, 216.4, 1296), (290.4, 1203, 294.4, 1238), (290, 1235, 318, 1238), (180, 1293.6, 318, 1298.6), (233, 1298, 241, 1309), (257, 1298, 264.6, 1309), (233, 1306, 264.6, 1309)],
         [(189.8, 1193, 197, 1203.8), (302.8, 1193, 310, 1203.8), (169.5, 1328, 180.4, 1350.8), (317.2, 1326, 329, 1350.8), (317.2, 1239.6, 329, 1262.4), (239.7, 1386, 257.4, 1397.8)], [(169.5, 1238, 180.4, 1266), (213, 1241, 216.4, 1261), (185, 1293.6, 210, 1298.6), (273.7, 1293.6, 299, 1298.6), (297, 1235, 315, 1238)],
         trap=[[wentel(270, 1229, 1, (270, 1204, 290.2, 1236), 90, -90, 7), recht(208, 1204, 270, 1226.8, 12, '<')]], stoep=[recht(159, 1238, 169, 1266, 2, '>')],
         extra=[*wangen((158, 1231, 169, 1238), (158, 1266, 169, 1273)), ((303, 1258.5, 316.8, 1273), 2, 7.5, N), ((217, 1272, 247, 1293), 2, 8, HOUT), ((296, 1205, 316.8, 1216), 2, 5, HOUT)], fornuis=[(304, 1274, 316.8, 1292)], pot=[(306.6, 1211, 3)])


def fig_5a(g):
    laag(g, '5a', (398, 1238, 607, 1385), (401.3, 1242, 604, 1369.4), (413, 1253.4, 591.4, 1357.6), [(486.4, 1253, 489.8, 1358), (514.8, 1253, 518.4, 1358), (486.4, 1265, 518.4, 1268.4), *[(x0, y0, x1, y1) for x0, x1 in ((473.4, 487), (518, 531)) for y0, y1 in ((1292.6, 1297.4), (1314, 1318.8))]],
         [(401.3, 1290, 413, 1318.8), (591.4, 1290, 604, 1318.8), (490.4, 1242, 514.6, 1253.4)], [(438.4, 1357.6, 464.4, 1369.4), (541.4, 1357.6, 569, 1369.4), *[(x0, y0, x1, y1) for x0, x1 in ((486.4, 489.8), (514.8, 518.4)) for y0, y1 in ((1334, 1356), (1271, 1290))]],
         trap=[recht(490, 1269, 514.6, 1332, 14, '^')], stoep=[recht(436.4, 1370, 465, 1381, 2, '^'), recht(541.4, 1370, 570, 1381, 2, '^')], fornuis=[(475, 1298.4, 485.8, 1313), (519, 1298.4, 529.6, 1313)], pot=[(508.6, 1256, 3)],
         extra=wangen((430, 1370, 436.4, 1382), (465, 1370, 472, 1382), (535, 1370, 541.4, 1382), (570, 1370, 576.4, 1382))+[((503.5, 1253.8, 514.4, 1264.6), 2, 5, HOUT)])


def fig_6a(g):
    laag(g, '6a', (670, 1077, 941, 1243), (674.8, 1109, 936.8, 1227.8), (687, 1119.6, 925, 1215.6), [(777.4, 1119, 783.4, 1230), (830, 1119, 834, 1230), (777.4, 1215.6, 834, 1230), (778, 1081, 832.6, 1085), (778, 1081, 782.6, 1110), (830, 1081, 832.6, 1110), (765.4, 1153, 778, 1158), (765.4, 1177.6, 778, 1182.6),
         *[(833, y0, 848, y1) for y0, y1 in ((1129.6, 1132), (1140.6, 1143), (1151, 1155), (1182, 1185.6))]], [(674.8, 1157.4, 687, 1180), (925, 1157.4, 936.8, 1180), (715, 1215.6, 738, 1227.8), (873, 1215.6, 896.6, 1227.8), (830, 1087, 832.6, 1099)],
         [(792.8, 1215.6, 819, 1230), (777.4, 1189, 783.4, 1213), (830, 1189, 834, 1213), (808.8, 1109, 829, 1119.6)], [(780, 1083, 831, 1114), (779, 1210, 832, 1228)],
         trap=[[recht(784, 1150, 806, 1180, 5, '^'), wentel(806, 1150, 1, (784, 1120, 829.6, 1150), 180, 360, 9)]], fornuis=[(835, 1156.4, 846, 1181)], extra=[((785, 1230.5, 828, 1239), 0, 1.4, N), ((783, 1086, 796, 1108), 2, 5, HOUT)], pot=[(789.6, 1096, 3)])


def fig_7(g):
    laag(g, '7', (683, 1288, 977, 1492), (686.4, 1300, 925.4, 1486.6), (699.8, 1311.6, 913.4, 1473), [(786.4, 1311, 791.4, 1474), (822.4, 1311, 826, 1394), (791, 1362, 823, 1365.4), (791, 1392.6, 914, 1398.4), (850.6, 1366, 854.4, 1394), (886.8, 1311, 890.2, 1394), (851, 1398, 853.8, 1425), (775.2, 1376.4, 787, 1382), (775.2, 1405.4, 787, 1411)], [(686.4, 1361, 699.8, 1386.6), (686.4, 1396.4, 699.8, 1421.4), (731, 1300, 757.4, 1311.6), (854.4, 1300, 883.6, 1311.6), (732, 1473, 758.8, 1486.6), (855.8, 1473, 883.6, 1486.6)],
         [(792.8, 1300, 820, 1311.6), (786.4, 1321, 791.4, 1344), (822.4, 1321, 826, 1344), (795, 1362, 818, 1365.4), (786.4, 1440, 791.4, 1467), (913.4, 1368, 925.4, 1390), (886.8, 1313, 890.2, 1336), (886.8, 1370, 890.2, 1391)],
         hout=[(925.6, 1337.6, 974, 1341), (971, 1341, 974, 1388), (971, 1414, 974, 1448), (925.6, 1448, 974, 1451), (955.6, 1341, 957.6, 1367), (957.6, 1364.6, 959, 1367), (970, 1364.6, 971, 1367)],
         trap=[[wentel(890.4, 1338, 1, (890.4, 1312, 913, 1338), -90, 0, 6), recht(890.4, 1338, 913, 1360, 5, 'v'), wentel(890.4, 1360, 1, (890.4, 1360, 913, 1392.4), 0, 90, 6)]], extra=[((925.6, 1341.2, 970.8, 1447.8), 0, 2, HOUT), ((787, 1292.5, 826.4, 1299.8), 0, 1.2, N), ((827, 1368, 850, 1392), 2, 8, BAK), ((958, 1342, 970.6, 1362), 2, 5, HOUT)], bed=[(794, 1399, 850, 1424, 'l'), (855, 1399, 911, 1424, 'r')], pot=[(964, 1353, 3)])


# ---- Onderdelen van de huizen ----
def schuin_(p, q):
    """De lijn van p naar q als eigen assenstelsel: lengte en een functie (langs, eruit) naar plaatmaten; `eruit` wijst naar boven."""
    (x0, y0), (x1, y1) = p, q; L = math.hypot(x1-x0, y1-y0); a, b = (x1-x0)/L, (y1-y0)/L; s = -1 if a > 0 else 1; return L, lambda t, n: (x0+a*t-s*b*n, y0+b*t+s*a*n)


def dakschild(g, p, q, d0, d1, mat=PAN, spoor=4.4, steek=16., rij=8.6, eerste=.6, klos=1):
    """Een dakschild in doorsnede van de nok p naar de voet q: rijen pannen, beschot en sporen, van diepte d0 tot d1."""
    L, f = schuin_(p, q); n = max(1, round(L/rij)); r = L/n
    for i in range(n): plak(g, [f(i*r, -1.4), f(i*r, -.4), f((i+1)*r+.9, .5), f((i+1)*r+.9, -.8)], d0+.3*(i % 2), d1-.3*(i % 2), mat)
    plak(g, [f(0, -2.5), f(0, -1.5), f(L-1, -1.5), f(L-1, -2.5)], d0+.2, d1-.2, HOUT); d = d0+eerste
    while d+4 <= d1:
        plak(g, [f(0, -2.6), f(L-2, -2.6), *([f(L-2, -2.6-spoor*.5), f(L-6, -2.6-spoor*.55), f(L-9, -2.6-spoor)] if klos else [f(L-2, -2.6-spoor)]), f(0, -2.6-spoor)], d, d+4, HOUT); d += steek


def raam_100(g, vak, d, nx=2, ny=3, rand=3.6, bank=1, lijst_=HOUT):
    """Een raam in de achterwand op diepte d met omlijsting en vensterbank; geeft het gat terug."""
    x0, y0, x1, y1 = vak; g.raam(vak, nx, ny, 1.8, -d-2, HOUT, 1.1); q = box(x0-rand, y0-rand, x1+rand, y1+(0 if bank else rand)).difference(box(*vak)); plak(g, q, d-1.2, d+.6, lijst_)
    if bank: plak(g, (x0-rand-1.6, y1, x1+rand+1.6, y1+2.4), d-3.4, d+.6, lijst_)
    return box(*vak)


def fundering(g, x0, x1, y0, y1, uit, T, top=None):
    """Een gesneden kelder- of funderingsmuur met een verbrede voet."""
    snij(g, [(x0, top or y0), (x1, top or y0), (x1, y1-9), (x1+uit, y1), (x0-uit, y1), (x0, y1-9)], T, BAK, BAK)


def gewelf(g, x0, x1, top, kruin, geb, dik, T):
    """Een getoogd keldergewelf tussen twee muren: ring van baksteen, met aanvulling tot de vloer."""
    b, h = (x1-x0)/2, geb-kruin; r = (b*b+h*h)/2/h; c = (x0+b, kruin+r); vak = box(x0, top, x1, geb+4); onder = Point(*c).buffer(r, 32); ring = Point(*c).buffer(r+dik, 32).difference(onder).intersection(vak)
    snij(g, ring, T, BAK, BAK); snij(g, vak.difference(Point(*c).buffer(r+dik+.05, 32)).intersection(box(x0, top, x1, c[1]-1)), T, MORTEL, MORTEL)


def grond(g, vakken, y, T):
    for x0, x1 in vakken: snij(g, (x0, y, x1, y+4), T, GROND, GROND)


def muurplaten(g, vakken):
    """De kopse kant van platen en regels in een gesneden wand."""
    for x, y, s in vakken: plak(g, (x-s/2, y-s/2, x+s/2, y+s/2), -.6, 2, KOPS)


def onder_kap(c, y, helt, b, voet):
    """Het vlak van een topgevel tot vlak onder het dakbeschot: nok (c, y), helling, halve breedte b en onderkant."""
    return Polygon([(c, y+3.6), (c+b, y+3.6+b*helt), (c+b, voet), (c-b, voet), (c-b, y+3.6+b*helt)])


# ---- 1b: doorsnede met kelder, bovenverdieping en aangebouwd schuurtje ----
def fig_1b(g):
    T = 62; W = T+6
    zijmuur(g, 170, 182, 337, 429, W, [(0, 20, 352, 392)]); zijraam(g, 175, 0, 20, 352, 392, 1, 3, 1.8); langs(g, (0, 392, 22, 394.4), 181, 184.4, HOUT); fundering(g, 170, 182, 429, 462, 9, W)
    zijmuur(g, 315.4, 327, 337, 419, W, [(0, 18, 352, 415)]); langs(g, (1, 353, 17, 415), 320, 322, HOUT); fundering(g, 314, 329, 419, 506, 8, W); fundering(g, 252, 265, 419, 506, 9, W)
    snij(g, (260.4, 337, 265.6, 419), T+1, WIT, BAK); snij(g, (260.4, 260, 265.6, 325), T+1, HOUT, KOPS)
    for x0, x1, u in ((169.4, 179, (169.4, 171.4)), (318.4, 328, (326, 328))): snij(g, (x0, 251, x1, 337), W, WIT, BAK, huid=[((u[0], 251, u[1], 337), HOUT)])
    muurplaten(g, [(174.4, y, 5.4) for y in (255, 273, 307, 329)]+[(323, y, 5.4) for y in (255, 294, 330)])
    # vloeren, gewelf en kelder
    balkvloer(g, 179, 318.4, 247, 260, T, 2.4, 1.6, over=1); balkvloer(g, 179, 318.4, 325, 337, T, 2.4, 1.6, over=1); balkvloer(g, 182, 260.4, 411, 422, T, 2.4, over=0); snij(g, (265.6, 415, 315.4, 419), T, N, N)
    gewelf(g, 265, 314, 419, 427.4, 440, 6.4, W); snij(g, (265, 489, 314, 492.6), W, N, N); plak(g, (265, 420, 314, 497), W, W+4, BAK)
    # achterwand: beneden gepleisterd met raam en muurkast, boven een houten wand en een gepleisterde kamer
    kast = Polygon([(270, 415), (270, 356), *[(282+k*3, 356-4*(1-(k/4)**2)) for k in range(-3, 4)], (294, 356), (294, 415)]); a = raam_100(g, (209, 353, 222, 391), T, 1, 3); plak(g, box(182, 337, 315.4, 415).difference(box(260, 337, 266, 415)), T, W, WIT, [a, kast])
    plak(g, kast.buffer(4, join_style=2).intersection(box(200, 300, 330, 415)).difference(kast), T-1.4, T+.6, HOUT); plak(g, kast.buffer(.2), T+14, T+16, WIT); [plak(g, (270, y, 294, y+2.6), T+1, T+14, HOUT) for y in (366, 397)]; langs(g, box(T, 356, T+14, 415), 268.4, 270, HOUT); langs(g, box(T, 356, T+14, 415), 294, 295.6, HOUT)
    a = raam_100(g, (209, 273, 222, 308), T, 1, 4); b = raam_100(g, (275, 273, 287, 308), T, 1, 4); n = 10; w = (260.4-179)/n
    for i in range(n): plak(g, (179+i*w+.25, 260, 179+(i+1)*w-.25, 325), T, T+3, HOUT, [a]); i and plak(g, (179+i*w-.9, 260, 179+i*w+.9, 325), T-1, T+.5, HOUT, [a.buffer(4, join_style=2)])
    plak(g, (265.6, 260, 318.4, 325), T, W, WIT, [b])
    # kap: gordingloos sporendak met een beschoten topgevel op stijlen
    c, y = 248, 195; [dakschild(g, (c, y), (x, 261), 0, W) for x in (141, 355)]; top = onder_kap(c, y, 66/107, 80, 260).intersection(box(100, 0, 400, 247)); n = 20
    for i in range(n): plak(g, top.intersection(box(168+i*8+.2, 0, 176+i*8-.2, 300)), T+2, T+4, HOUT)
    for x, t in ((206, 230), (234, 212), (262, 212), (290, 230)): plak(g, (x-2, t, x+2, 247), T-3, T+2, HOUT)
    schoorsteen(g, [(243.4, 175), (252.6, 175), (254.6, 200), (241.4, 200)], 28, 40, 174)
    # het schuurtje achter het huis
    dakschild(g, (327, 340), (387, 373), 0, T, rij=8, klos=1); w = 38/6
    for i in range(6): x = 328+i*w; plak(g, [(x+.2, 352+(x-328)*.55), (x+w-.2, 352+(x+w-328)*.55), (x+w-.2, 421), (x+.2, 421)], T-3, T, HOUT)
    snij(g, (366, 370, 371.6, 421), T, HOUT, KOPS); snij(g, (328, 421, 373, 425), T, HOUT, KOPS); snij(g, [(367.6, 425), (374.4, 425), (374.4, 434), (379.4, 441), (360.4, 441), (367.6, 434)], T, BAK, BAK)
    plak(g, (157, 415, 169.8, 429), 8, 48, N); grond(g, [(131, 170), (374.6, 400)], 429, T)


def schoorsteen(g, v, d0, d1, top, mat=BAK, kap=None):
    """Een schoorsteen van diepte d0 tot d1 met een dekplaat."""
    plak(g, v, d0, d1, mat); q = g.vorm(v).bounds; k = kap or (q[0]-1, q[2]+1); plak(g, (k[0], top-1.4, k[1], top+1.6), d0-1.4, d1+1.4, N)


# ---- 2b: doorsnede met zolderkamer en gewelfde kelder ----
def fig_2b(g):
    T = 50; W = T+6
    zijmuur(g, 472, 483.6, 338, 420, W, [(0, 9, 352, 391)]); zijraam(g, 477, 0, 9, 352, 391, 1, 3, 1.8); fundering(g, 471, 485, 420, 507, 9, W); fundering(g, 537, 552, 418, 507, 8, W)
    zijmuur(g, 621, 633, 338, 418, W, [(0, 13, 352, 414.6)]); langs(g, (.4, 353, 12.6, 414.6), 626, 628, HOUT); fundering(g, 619, 634, 418, 462, 9, W); snij(g, [(634, 418), (637, 418), (637, 421), (646, 421), (646, 427), (648.4, 427), (648.4, 435), (634, 435)], 24, N, N)
    for x0, x1, u in ((472, 480.6, (472, 473.6)), (624.4, 633, (631.4, 633))): snij(g, (x0, 286, x1, 338), W, WIT, BAK, huid=[((u[0], 286, u[1], 338), HOUT)])
    muurplaten(g, [(476.4, y, 5) for y in (293, 328)]+[(628.6, y, 5) for y in (293, 328)])
    snij(g, (539.6, 338, 543, 418), T+1, WIT, BAK); balkvloer(g, 480.6, 624.4, 328, 338, T, 2.4, 1.4, over=1); balkvloer(g, 483.6, 539.6, 411, 420, T, 2.4, over=0); snij(g, (543, 415, 621, 419), T, N, N)
    gewelf(g, 485, 537, 420, 428, 446, 6, W); snij(g, (485, 489, 537, 492.6), W, N, N); plak(g, (485, 421, 537, 498), W, W+4, BAK)
    # achterwand met twee deuren; daartussen het fornuis met de schouwkap
    a, b = deur_96(g, (502.4, 355, 522.4, 411), T, 4.6), deur_96(g, (585, 355, 605.6, 415), T, 4.6); plak(g, box(483.6, 338, 621, 415).difference(box(539.6, 338, 543, 416)), T, W, WIT, [a, b])
    plak(g, [(543, 338), (558, 338), (559.4, 348), (562, 359), (543, 359)], T-26, T, WIT); plak(g, (543, 359, 563.4, 362), T-28, T, HOUT); plak(g, (543, 396, 561, 415), T-26, T, BAK); plak(g, (543, 393.6, 563, 396), T-28, T, STAAL); plak(g, (547, 401, 557, 408), T-26.8, T-26, ZWART); g.knop(534.4, 387, 2.2, 'k2.2+2', -T, STAAL)
    # zolder: nokstijl, trekbalken, schoren en de deur van de slaapkamer
    c, y = 552, 237; [dakschild(g, (c, y), (x, 297), 0, W, steek=15) for x in (448, 656)]; plak(g, (549.6, 250, 555, 328), 1.4, 6.4, HOUT); snij(g, (549.4, 245, 555.2, 250.4), W, HOUT, KOPS)
    for x0, x1, yy in ((513, 540, 262), (564, 591, 262), (481, 537, 290), (588, 624, 290)): plak(g, (x0, yy, x1, yy+4), 6.6, 10.6, HOUT)
    for p, q in (((484, 328), (506, 294)), ((620, 328), (598, 294))): balk_(g, p, q, 4, 1.4, 6.4)
    snij(g, (537, 252, 540.4, 328), T, WIT, KOPS); plak(g, (560, 252, 563.4, 328), T-5, T, HOUT); plak(g, (587.6, 262, 591, 328), T-5, T, HOUT)
    a = deur_96(g, (567, 275, 583.6, 328), T, 3.6); wand = onder_kap(c, y, 60/104, 76, 328).intersection(box(480.6, 0, 624.4, 328)); plak(g, wand, T, W, WIT, [a])
    schoorsteen(g, (540.4, 217, 559.6, 262), 14, 30, 216, kap=(537.6, 562.4)); plak(g, (540.6, 262, 549, 337), 14, 30, WIT); grond(g, [(441, 471), (648.6, 671)], 429, T)


# ---- 4b: doorsnede met open zolder en keldertrap ----
def fig_4b(g):
    T = 46; W = T+6
    zijmuur(g, 171, 180, 925, 983, W); zijmuur(g, 171, 183, 983, 1056, W, [(0, 14, 994, 1055)]); langs(g, (.4, 995, 13.6, 1055), 176, 178, HOUT); fundering(g, 168, 183, 1056, 1139, 8, W)
    zijmuur(g, 321.6, 330, 925, 983, W); zijmuur(g, 318.4, 330, 983, 1056, W, [(0, 12, 996, 1036)]); zijraam(g, 325, 0, 12, 996, 1036, 1, 3, 1.8); langs(g, (0, 1036, 14, 1038.4), 315.6, 319, HOUT); fundering(g, 318, 333, 1056, 1139, 8, W)
    muurplaten(g, [(176.6, 928, 5), (325, 928, 5)]); balkvloer(g, 180, 321.6, 974, 983.6, T, 2.2, 1.2, over=1); balkvloer(g, 183, 318.4, 1055, 1063, T, 2.2, over=1)
    snij(g, (213.6, 983.6, 217.2, 1055), T, WIT, KOPS); snij(g, (183, 1125, 318, 1130), W, N, N)
    # achterwanden: zolder met rondboograam, beneden drie deuren, kelder met twee schuine lichtgaten
    p = boogopening(240.6, 259.4, 950, 926); plak(g, p.buffer(3.6, join_style=1).intersection(box(200, 880, 300, 950)).difference(p), T-1.2, T+.6, WIT); plak(g, (235, 950, 265, 953), T-3, T+.6, N)
    plak(g, p.difference(p.buffer(-1.8, join_style=2)), T+2, T+5, HOUT); plak(g, unary_union([box(249.4, 916, 250.6, 950), box(240.6, 927, 259.4, 928.4), box(240.6, 938, 259.4, 939.2)]).intersection(p), T+2.4, T+4.6, HOUT); plak(g, p.buffer(-.2), T+3.2, T+3.8, GLAS)
    c, y = 250, 877; plak(g, onder_kap(c, y, 63/102, 72, 974).intersection(box(180, 0, 321.6, 974)), T, W, WIT, [p])
    D = [deur_96(g, v, T, 3.6) for v in ((187.6, 996, 207.4, 1055), (268.6, 998.6, 287.4, 1055), (295.6, 998.6, 313.6, 1055))]; plak(g, box(183, 983.6, 318.4, 1055).difference(box(213.6, 980, 217.2, 1056)), T, W, WIT, D)
    L = [Polygon([(190, 1064), (202, 1064), (207.4, 1077), (184.6, 1077)]), Polygon([(299, 1064), (312, 1064), (317, 1077), (293.6, 1077)])]; plak(g, (183, 1063, 318, 1130), T, W, BAK, L)
    for q in L: x0, y0, x1, y1 = q.bounds; plak(g, (x0+3, y0-.4, x1-3, y0+6), W+2, W+3, GLAS); plak(g, q.buffer(.2), W+3.2, W+5, WIT)
    snij(g, (267, 1063, 269.6, 1125), T, HOUT, KOPS, d0=30)
    # keldertrap met leuning en de borstwering om het trapgat
    for d in (6, 24): balk_(g, (222, 1121), (289, 1064.4), 7, d, d+2.4)
    n = 11; [plak(g, (221+i*6.1-3.4, 1124.4-(i+1)*5.2, 221+i*6.1+4, 1125.8-(i+1)*5.2), 8.2, 24, HOUT) for i in range(n)]; balk_(g, (217, 1101), (262, 1063.6), 2.4, 5, 7.4); [plak(g, (x-1.1, a, x+1.1, e), 5.2, 7.2, HOUT) for x, a, e in ((222, 1098, 1124.8), (236, 1086, 1110), (252, 1073, 1097))]
    for yy, h in ((950, 2.4), (964, 2.2), (971, 3)): plak(g, (180, yy, 292.6, yy+h), 18, 21, HOUT)
    [plak(g, (x-1.2, 951, x+1.2, 974), 17.6, 21.4, HOUT) for x in (202, 224, 246, 267, 291.4)]; balk_(g, (270, 971), (290.6, 953), 2, 18.4, 20.6)
    # kap met hanebalk en nokgording
    [dakschild(g, (c, y), (x, 940), 0, W, LEI, rij=7) for x in (148, 352)]; snij(g, (247, 883.4, 253, 889), W, HOUT, KOPS); [plak(g, (213+4, 900, 287-4, 904), d, d+4, HOUT) for d in (4.8, 20.8, 36.8)]
    plak(g, (157, 1056, 170.8, 1069), 2, 34, N); grond(g, [(135, 168), (333, 361)], 1069, T)


# ---- 5b: doorsnede van de dubbele woning, twee verdiepingen ----
def fig_5b(g):
    T = 38; W = T+6
    zijmuur(g, 441, 450, 911, 980, W, [(0, 12, 925, 952)]); zijraam(g, 445, 0, 12, 925, 952, 1, 2, 1.8); langs(g, (0, 952, 14, 954.4), 438, 452, N); zijmuur(g, 441, 453, 980, 1055, W, [(0, 13, 996, 1054.6)]); langs(g, (.4, 997, 12.6, 1054.6), 446, 448, HOUT)
    zijmuur(g, 556, 565, 911, 980, W); zijmuur(g, 553, 566, 980, 1055, W, [(0, 12, 996, 1031)]); zijraam(g, 560, 0, 12, 996, 1031, 1, 3, 1.8); langs(g, (0, 1031, 14, 1033.4), 550, 568, N)
    fundering(g, 438, 452, 1055, 1130, 9, W); fundering(g, 553, 567, 1055, 1130, 9.6, W); muurplaten(g, [(446.4, 914, 5), (559.6, 914, 5)])
    balkvloer(g, 450, 556, 971, 980.6, T, 2.2, 1.2, over=1); balkvloer(g, 452, 553, 1055, 1063, T, 2.2, over=1); snij(g, (452, 1114, 553, 1118.6), W, N, N)
    # achterwanden met deuren, schouw en kachel
    c, y = 502, 870; a = deur_96(g, (533, 916.6, 551.4, 971), T, 3.6); top = onder_kap(c, y, 57/91, 54, 971).intersection(box(450, 0, 556, 971)); plak(g, top.intersection(box(0, 901, 999, 999)), T, W, WIT, [a]); plak(g, top.intersection(box(0, 0, 999, 899)), T, W, WIT)
    D = [deur_96(g, (457.6, 997.6, 475.6, 1055), T, 3.6), deur_96(g, (518.6, 997.6, 537.4, 1055), T, 3.6)]; plak(g, (453, 980.6, 553, 1055), T, W, WIT, D); a = deur_96(g, (457.6, 1066.6, 475.6, 1114), T, 3.4); plak(g, (452, 1063, 553, 1118), T, W, BAK, [a])
    plak(g, (480.6, 901, 500.6, 951), T-9, T, WIT); plak(g, (478.6, 903, 502.6, 906), T-10.4, T, WIT); plak(g, (476, 950.6, 505, 953), T-13, T, MARMER); plak(g, box(478.6, 953, 502, 971).difference(box(484, 957, 497, 971)), T-11, T, MARMER); plak(g, (484, 957, 497, 971), T-3, T, ZWART)
    plak(g, (494.8, 980.6, 498.4, 1033), T-11, T-7.4, STAAL)
    plak(g, (488, 1032, 519, 1035), T-22, T-1, STAAL); plak(g, (491, 1035, 516, 1052), T-21, T-2, ZWART); plak(g, (495, 1039, 512, 1047), T-21.8, T-21, STAAL); [plak(g, (x, 1052, x+2.4, 1055), T-20, T-3, STAAL) for x in (492, 512.4)]
    # kap met hanebalken en een plafond ertegen, schoorsteen met twee potten
    [dakschild(g, (c, y), (x, 927), 0, W, LEI, rij=7) for x in (411, 593)]; snij(g, (499, 876, 505, 881.4), W, HOUT, KOPS); [plak(g, (c-36, 895.4, c+36, 899), d, d+4, HOUT) for d in (4.8, 20.8)]; snij(g, (c-37, 899, c+37, 901), T, WIT, MORTEL)
    schoorsteen(g, (481, 863, 501, 891), 14, 28, 862.6, kap=(478.6, 503)); [plak(g, [(x-2, 853), (x+2, 853), (x+3.4, 861.4), (x-3.4, 861.4)], 17.6, 24.4, BAK) for x in (486, 495.6)]
    snij(g, [(590.6, 921), (591.2, 927.4), (595.4, 927.4), (597, 920.4), (596, 920.4), (594.6, 926.2), (592.2, 926.2), (591.6, 921)], W, LOOD, LOOD); plak(g, (427, 1055, 440.8, 1068.4), 2, 30, N); grond(g, [(417, 438), (567, 596)], 1068.4, T)


# ---- 3b: het Zwitserse huis, beneden gepleisterd en boven van hout ----
def fig_3b(g):
    D = 231; c = 843
    plank = lambda x0, x1, y0, y1, u: g.vlak([(x0, y0), (x1, y0), (x1, y1-7), ((x0+x1)/2, y1), (x0, y1-7)], u, 1, HOUT)
    ramen = [(784.6, 363, 797.6, 386), (888, 363, 901, 386)]; deur = (828, 352, 858.4, 406)
    g.vlak((752, 337, 935, 411), 0, 12, WIT, [*ramen, deur]); g.blokken((748, 411, 938, 428), 2, 25, uit=4, diep=12, voeg=.7); [g.vlak((a, y0, e, 428), u, 0, N) for a, e, y0, u in ((823, 862, 411.4, 12), (817, 868, 417, 18), (811, 874, 422.6, 24))]
    for v in ramen: x0, y0, x1, y1 = v; g.raam(v, 2, 3, 1.8, -5, HOUT, 1.1); g.vlak(box(x0-2.6, y0-2.6, x1+2.6, y1).difference(box(*v)), 1.4, .5, HOUT); g.vlak((x0-4, y1, x1+4, y1+2.6), 3, .5, HOUT)
    g.vlak(box(824, 348, 862.4, 411).difference(box(*deur)), 1.6, .5, HOUT); g.vlak(box(*deur), -5, 9, HOUT)      # deur met kruisende panelen en rozetten
    for m in (836, 850.4):
        for y0, y1 in ((355, 362.4), (370, 386), (394, 402)): g.paneel((m-4.8, y0, m+4.8, y1), 'o1.2+.9', -5, HOUT)
    for y in (366, 390): g.knop(843.2, y, 3, 'o1.4+1.2 r1.6+.4', -5, HOUT)
    # bovenverdieping: delen met een gepunt ondereind en uitgezaagde kruisjes, twee ramen met luiken
    n = 23; w = 188/n; hol = lambda x: [box(x-.5, 323.4, x+.5, 330), box(x-1.6, 326, x+1.6, 327.2)]; kap = lambda x: 223+abs(x-c)*.573
    v = box(824.6, 270, 862, 303.6)
    for i in range(n):
        x0, x1 = 749+i*w+.2, 749+(i+1)*w-.2; m = (x0+x1)/2; onder = Polygon([(x0, 200), (x1, 200), (x1, 333), (m, 340.6), (x0, 333)]); q = onder.difference(unary_union([v, *hol(m)])).intersection(Polygon([(c, 219), (c+130, 219+130*.573), (c+130, 360), (c-130, 360), (c-130, 219+130*.573)])); g.vlak(q, 5, .5, HOUT)
        t = max(kap(x0), kap(x1)); t < 316 and i and g.vlak((x0-1.1, t+2, x0+.7, 318), 6.2, -4.6, HOUT, [v.buffer(8, join_style=2), box(804, 260, 883, 312)])
    g.vlak(Polygon([(c, 219), (c+92, 219+92*.573), (c+92, 337), (c-92, 337), (c-92, 219+92*.573)]), .3, 10, HOUT, [v]); g.vlak((803, 245.6, 884, 249.6), 7.4, -4, HOUT); g.vlak((751, 336.6, 936, 339.6), 4, 2, HOUT)
    for a, e in ((825, 842.2), (844.6, 861.6)): g.raam((a, 270, e, 303.6), 2, 4, 1.8, 1, HOUT, 1.1)
    g.vlak((820, 264.6, 867, 268.4), 10, -4, HOUT); g.vlak((842, 268.4, 844.8, 304), 6.6, 3, HOUT); g.vlak((816, 304, 869, 309.6), 10, -4, HOUT); g.vlak((821.4, 268.4, 824.8, 304), 7, 0, HOUT); g.vlak((861.8, 268.4, 865.2, 304), 7, 0, HOUT)
    for a, e in ((806, 821), (866, 881)):                                # open luiken met drie uitgezaagde sleuven
        s = [box((a+e)/2+k*3-.6, 279+abs(k)*2, (a+e)/2+k*3+.6, 297-abs(k)*2) for k in (-1, 0, 1)]; g.vlak((a, 269.6, e, 305.6), 8, -5.4, HOUT, s); g.vlak((a, 273, e, 275), 8.8, -7.6, HOUT); g.vlak((a, 300, e, 302), 8.8, -7.6, HOUT)
    # zijgevels en achtergevel, ramen op de plaatsen van de plattegrond
    for x0, x1, xr, s in ((751.6, 763, 757, -1), (924, 935.4, 930, 1)):
        gat = [box(d-11, 356, d+11, 392) for d in (81, 157)]; langs(g, box(12, 337, D, 411).difference(unary_union(gat)), x0, x1, WIT)
        for q in gat: a, y0, e, y1 = q.bounds; zijraam(g, xr, a, e, y0, y1, 2, 3, 1.8, 1.1); buiten = (x0-1.4, x0+.4) if s < 0 else (x1-.4, x1+1.4); langs(g, q.buffer(3, join_style=2).difference(q), *buiten, HOUT)
        langs(g, box(12, 411, D+4, 428), *((748, 763) if s < 0 else (924, 938)), N); n2 = 28; w2 = (D+4)/n2
        for i in range(n2): a, e = -4+i*w2+.2, -4+(i+1)*w2-.2; langs(g, Polygon([(a, 280), (e, 280), (e, 333), ((a+e)/2, 340.6), (a, 333)]), *((747.6, 749.4) if s < 0 else (937.6, 939.4)), HOUT)
        langs(g, box(1, 274, D-1, 337), *((750, 756) if s < 0 else (931, 937)), HOUT)
    plak(g, (763, 425, 924, 428), 12, D-12, N); r = (825.6, 354, 860.4, 386); g.raam(r, 3, 2, 1.8, -D+3, HOUT, 1.1); plak(g, (763, 337, 924, 411), D-12, D, WIT, [box(*r)]); plak(g, (748, 411, 938, 428), D-12, D+4, N); plak(g, Polygon([(c, 219), (c+94, 219+94*.573), (c+94, 337), (c-94, 337), (c-94, 219+94*.573)]), D-10, D, HOUT)
    # dak met overstek, windveren en gootlijsten; schoorsteen met kapje
    for s in (-1, 1):
        dakschild(g, (c, 211.4), (c+s*122, 281.4), -18, D+18, LEI, rij=7.6, steek=19)
        L, f = schuin_((c, 211.4), (c+s*122, 281.4)); [plak(g, [f(0, -8.6), f(0, -2), f(L+.6, -2), f(L+.6, -8.6)], d, d+1.6, HOUT) for d in (-19.8, D+18.2)]
    plak(g, (840, 209.6, 846, 212.6), -18.4, D+18.4, LOOD); schoorsteen(g, (867, 188, 881, 232), 70, 84, 187.4, WIT, (864.6, 883.4)); [plak(g, (a, 176, a+2.4, 186.4), d, d+2.4, BAK) for a in (867, 878.6) for d in (70, 81.6)]
    plak(g, [(874, 168), (885, 178), (883, 180), (874, 171.6), (865, 180), (863, 178)], 67, 87, LEI)


# ---- 6b: langgevelhuis met een middenpartij onder een eigen kapje ----
def fig_6b(g):
    D = 120; c = 806; helt = 60/72; zij = [(716.6, 1008, 736.4, 1037), (874.6, 1008, 894.4, 1037)]; mid = (782, 829)
    g.vlak((675, 994, 937, 1060), 0, 12, WIT, [*zij, (778, 994, 833, 1060)]); g.vlak((673, 1060, 938.6, 1069), 3, 12, N, [(778, 1060, 833, 1069)])
    deur = box(793, 1013, 819, 1060); g.vlak((778, 983, 833, 1060), 4, 12, WIT, [deur]); g.vlak((776, 1060, 835, 1069), 7, 12, N, [box(793, 1050, 819, 1060)])
    for v in zij:                                                        # ramen met een getoogde strek en een dorpel
        x0, y0, x1, y1 = v; g.raam(v, 2, 3, 1.8, -5, HOUT, 1.1); m = (x0+x1)/2; g.vlak([(x0-2, 1008), (x0-3.4, 1002.6), *[(m+k*3.4, 1001-1.4*(1-(k/4)**2)) for k in range(-4, 5)], (x1+3.4, 1002.6), (x1+2, 1008)], 1.6, .5, BAK); g.vlak((x0-3, y1, x1+3, y1+3), 3, .5, N)
    # de lijst boven de begane grond en de lage zolderverdieping met zes raampjes
    g.vlak((673.6, 983, 938.4, 994), 2.4, 12, N, [(778, 983, 833, 994)]); [g.paneel(v, 'o1.4+1', u, N) for v, u in (((676.4, 985.4, 773, 991.6), 2.4), ((838, 985.4, 935.6, 991.6), 2.4), ((782.4, 985.4, 828.6, 991.6), 5.6))]; g.vlak((778, 983, 833, 994), 5.6, 0, N)
    klein = [(x, 964.6, x+16.6, 975) for x in (689.6, 717.6, 745.4, 847.4, 875.4, 903.4)]; g.vlak((671, 950, 940.6, 983), 1, 12, WIT, klein)
    for v in klein: x0, y0, x1, y1 = v; g.raam(v, 2, 1, 1.4, -3, HOUT, 1); g.vlak(box(x0-2, y0, x1+2, y1+2).difference(box(*v)), 2.2, 0, HOUT)
    # middenpartij: topgevel met boograam, kapje met uitgezaagde windveren en een kruisbloem
    boog = boogopening(799, 813, 975, 957); top = Polygon([(c, 937), (c+36, 960), (c+34, 983), (c-34, 983), (c-36, 960)]); g.vlak(top, 4, 12, WIT, [boog]); g.vlak(boog.buffer(3.4, join_style=1).intersection(box(700, 900, 900, 958)).difference(boog.buffer(.1)), 5.4, -3.6, N); g.vlak((795.6, 975, 816.6, 978), 7, -3, N)
    g.vlak(boog.difference(boog.buffer(-1.5, join_style=2)), 1, 3, HOUT); g.vlak(unary_union([box(805.4, 945, 806.6, 975), box(799, 957, 813, 958.4), box(799, 966, 813, 967)]).intersection(boog), .6, 2.6, HOUT); g.vlak(boog.buffer(-.2), -.4, 1, GLAS)
    diep = lambda y: (960-y)/helt-12                                     # diepte waarop het voorste dakvlak op hoogte y ligt
    for s in (-1, 1):
        dakvlak(g, [(c, 14, 934), (c+s*45, 14, 960), (c+s*45, -diep(960)-1, 960), (c, -diep(934)-3, 934)][::s], 2, HOUT, (8, 7, 'recht', PAN))
        L, f = schuin_((c, 934), (c+s*46, 960.6)); n = 9; veer = Polygon([f(0, 1), f(L, 1), f(L, -4), *[f(L-(i+k)*L/n, -4-2.2*math.sin(math.pi*k)) for i in range(n) for k in (.25, .5, .75, 1)]]).buffer(0).difference(unary_union([Point(*f((i+.5)*L/n, -2)).buffer(1, 4) for i in range(n)])); g.vlak(veer, 16, -14, HOUT); g.vlak([f(L-5, 1), f(L-1, 7), f(L+1, 7), f(L+1, -5), f(L-5, -3)], 16.4, -13.8, HOUT)
    kruis = unary_union([box(c-1.4, 917.6, c+1.4, 940), box(c-6, 925, c+6, 928), *[Point(c+x, y).buffer(2.4, 5) for x, y in ((0, 919.6), (-6, 926.5), (6, 926.5))]]); g.vlak(kruis, 17.4, -13, HOUT)
    # voordeur onder een luifellijst op klossen
    g.vlak((781, 1005, 830.6, 1012), 12, 0, HOUT); g.kroon(781, 830.6, 1005, 'r1.4+1.4 r1.4+.6', 12, 1002, 2, HOUT); [g.vlak([(x, 1012), (x+4, 1012), (x+4, 1021), (x, 1019)], 9, 0, HOUT) for x in (785, 823)]; g.vlak(box(788, 1012, 824, 1060).difference(deur), 5.4, -3, HOUT)
    g.vlak(deur.buffer(-.1), -3, 8, HOUT); [g.vlak((797+i*2.9, 1015, 799+i*2.9, 1038), -1.4, 3.4, HOUT) for i in range(7)]; g.vlak(box(796.6, 1040, 815.4, 1056).difference(box(798.4, 1041.8, 813.6, 1054.2)), -1.2, 3.4, HOUT); [plak(g, LineString(l).buffer(.9, cap_style=2), 1.4, 3.4, HOUT) for l in ([(798, 1041.6), (814, 1054.4)], [(814, 1041.6), (798, 1054.4)])]; g.knop(806, 1048, 2.4, 'o2.4+1.6', 3, HOUT)
    [g.vlak((a, y0, e, 1069), u, -4, N) for a, e, y0, u in ((790, 822, 1060, 14), (784, 828, 1064.4, 21))]
    # zijgevels, achtergevel en het lage aanbouwtje achter
    for x0, x1, xr, s in ((674.6, 686, 680, -1), (926, 937.4, 932, 1)):
        q = box(51, 1008, 73, 1037); langs(g, Polygon([(12, 1060), (12, 960), (60, 912), (D-12, 960), (D-12, 1060)]).difference(q), x0, x1, WIT); zijraam(g, xr, 51, 73, 1008, 1037, 2, 3, 1.8, 1.1); langs(g, box(12, 1060, D, 1069), *((672.4, 686) if s < 0 else (926, 939.6)), N)
        langs(g, box(12, 983, D, 994), *((673, 675) if s < 0 else (937, 939)), N)
    plak(g, (686, 1066, 926, 1069), 12, D-12, N); plak(g, (675, 960, 937, 1060), D-12, D, WIT); plak(g, (673, 1060, 939, 1069), D-12, D+3, N); plak(g, (780, 1000, 832, 1069), D, D+26, WIT); L = [(D-2, 988), (D+31, 1001), (D+31, 1003), (D-2, 990)]; langs(g, Polygon(L), 776, 836, PAN); langs(g, Polygon([(D, 989), (D+26, 999.6), (D+26, 1001), (D, 1001)]), 780, 832, WIT)
    # het grote dak: twee schilden met pannen, de kapjes langs de goot en de windveren aan de kopgevels
    n = 11
    for s, o in ((1, 0), (-1, 1)):                                       # voorste en achterste schild, in rijen langs de goot
        for i in range(n):
            y0, y1 = 900+60*i/n, 900+60*(i+1)/n; a, e = (y0-900)/helt, (y1-900)/helt+1; X = [(660, 951)] if o or y1 <= 934 else [(660, c-45*max(0, y0-934)/26), (c+45*max(0, y0-934)/26, 951)]
            for x0, x1 in X: langs(g, Polygon([(60-s*a, y0-.2), (60-s*a, y0+1.4), (60-s*e, y1+.9), (60-s*e, y1-1.3)]), x0, x1, PAN)
        langs(g, Polygon([(60, 902), (60-s*72, 962), (60-s*72, 963.6), (60, 903.6)]), 661, 686, HOUT); langs(g, Polygon([(60, 902), (60-s*72, 962), (60-s*72, 963.6), (60, 903.6)]), 926, 950, HOUT)
        for x in (657.6, 951): langs(g, Polygon([(60, 896), (60-s*75, 958.5), (60-s*75, 965), (60, 902.5)]), x, x+2.4, HOUT)
    langs(g, Point(60, 900).buffer(2, 5), 659, 952, PAN)
    for x in (658.8, 952.2): plak(g, (x-1.2, 888, x+1.2, 912), 58.8, 61.2, HOUT); g.vlak((x-1.2, 952, x+1.2, 988), 16, -13.6, HOUT)
    lob = lambda x0, x1, n: Polygon([(x0, 957), (x1, 957), (x1, 961.6), *[(x1-(i+k)*(x1-x0)/n, 961.6+3*math.sin(math.pi*k)) for i in range(n) for k in (.25, .5, .75, 1)]])
    for x0, x1 in ((660, 763), (849, 951)): g.vlak(lob(x0, x1, 20).difference(unary_union([Point(x0+(i+.5)*(x1-x0)/20, 961).buffer(.9, 4) for i in range(20)])), 14.6, -13, HOUT); g.vlak((x0, 956.6, x1, 958.4), 16, -12, LOOD)
    # schoorsteen met een huisje als kap
    plak(g, (801, 889, 811.6, 908), 54.6, 65.4, WIT); plak(g, (797, 886, 816, 889), 50.6, 69.4, N); p = boogopening(803, 809.6, 881, 873); plak(g, (797.6, 871, 815, 886), 51.2, 54, WIT, [p]); plak(g, (797.6, 871, 815, 886), 66, 68.8, WIT, [p]); [plak(g, (a, 871, a+2.6, 886), 54, 66, WIT) for a in (797.6, 812.4)]
    plak(g, [(806.3, 866), (815, 872.4), (797.6, 872.4)], 51.2, 68.8, WIT); plak(g, [(806.3, 858), (818, 871), (816, 873), (806.3, 862.4), (796.6, 873), (794.6, 871)], 49, 71, LEI)


@blad(B_100, 'Wachterswoningen', (-24, 16), 1570)
def _(b, H):
    g = Gevel(b, H, B_100)
    for f in (fig_1b, fig_2b, fig_3b, fig_1a, fig_2a, fig_3a, fig_4b, fig_5b, fig_6b, fig_4a, fig_5a, fig_6a, fig_7): f(g)
