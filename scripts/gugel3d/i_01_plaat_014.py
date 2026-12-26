"""Gugel, plaat I.11: kordonlijsten van baksteen, vormsteen en terracotta, in lagen en in rollagen."""
from basis import *
from lijstwerk import *
from i_06_bekleedingen import vloei

B_ = '014L'
STEEN_ = 7
rij = lambda x, y, w, h, stap, n, uit: [((x+stap*i, y, x+stap*i+w, y+h), uit) for i in range(n)]


def band(b, H, vak, n, tekst, werk, kop=()):
    """Een muurvlak van `n` lagen met een band van gebakken sierstenen (het profiel `tekst`) ertussen; `werk` = [(y0, y1, maak)] in terracotta; `kop` = diamantkoppen zoals bij `boss`."""
    x0, y0, x1, y1 = vak; p = profiel(B_, tekst, x1); a, e = p[0][1], p[-1][1]
    metsel(b, H, (x0, y0, x1, a), max(2, round((a-y0)/20)), diep=40); metsel(b, H, (x0, e, x1, y1), max(2, round((y1-e)/20)), diep=40)
    v = Bouw(); hoek(v, p, x1, H, 60, mat=STEEN_)
    for y, u, maak in werk: op_lijst(Gevel(v, H), p, x1, y, u, maak, om=58, mat=STEEN_)
    if kop: boss(v, p, H, *kop, mat=STEEN_)
    b.d.append({'g': v.d, 'm': [1, 0, 0, 0, 0, 1, 0, round(min(x for x, _ in p)-x0, 1), 0, 0, 1, 0]})


def wijnblad(k, x, y, r, draai=0, hoog=6):
    """Een wijnblad met vijf spitse lobben en nerven."""
    for a, l in ((180, .5), (-112, .8), (112, .8), (-55, .95), (55, .95), (0, 1.1)): t = math.radians(a+draai); e = (x+r*l*math.sin(t), y-r*l*math.cos(t)); k.blad([(x, y), ((x+e[0])/2, (y+e[1])/2), e], r*.62, hoog, 0, 1.8, .5)
    k.bol(x, y, r*.16, r*.16, hoog*1.15)


def doorsnee(b, H, om, voegen, diep=60):
    """De doorsnede over een gemetselde muur, links van het aanzicht: `om` is de omtrek, met lintvoegen op `voegen` en verspringende stootvoegen."""
    om = Polygon(om) if isinstance(om, list) else om; x0, y0, x1, y1 = om.bounds; v = [y0-1, *voegen, y1+1]; steen = lambda d, m, a, e: b.d.append([m, 0, a, e, rond(Polygon([(x, H-y) for x, y in d.exterior.coords]))])
    for i, (a, e) in enumerate(zip(v, v[1:])):
        l = om.intersection(box(x0-1, a+1, x1+1, e-1)).bounds[0]; r = [x1+9, *[x for x in (x1-(18 if i % 2 else 54)-72*j for j in range(3)) if x > l+10], x0-9]
        for h, g in zip(r, r[1:]): [steen(d, STEEN_, 0, diep) for d in delen(om.intersection(box(g+.9, a+.9, h-.9, e-.9))) if d.area > 5]
    [steen(d, MORTEL, 1.5, diep-1.5) for d in delen(om.buffer(-1.4, join_style=2))]


def muurtje(b, H, x, X, y0, *sprong):
    """Zo'n doorsnede voor de vlakke banden van fig. 1 tot 7: elf lagen, met `sprong` = (laag, laag, uitsprong)."""
    h = 133.6/11; p = [(X, y0), (x, y0)]
    for a, e, u in sprong: p += [(x, y0+a*h), (x-u, y0+a*h), (x-u, y0+e*h), (x, y0+e*h)]
    doorsnee(b, H, Polygon([*p, (x, y0+133.6), (X, y0+133.6)]).buffer(0), [y0+i*h for i in range(1, 11)])


def rol(b, H, t, X, voegen): lagen(b, profiel(B_, t, X), X, H, voegen, strek=36, voeg=1.8, diep=40)


def fig_1(b, H):
    metsel(b, H, (187, 155, 319, 288), 11, banden={3: 8, 6: 8}, los=[((187, 203.4, 319, 227.5), -9), *rij(189, 203.4, 11, 24.1, 23.8, 6, 5)])
    muurtje(b, H, 145, 173, 155, (3, 4, 3), (4, 6, -7), (6, 7, 3))


def fig_2(b, H):
    metsel(b, H, (408, 155, 537, 288), 11, banden={3: 8, 6: 8}, los=[((408, 203.4, 537, 227.5), -9), *rij(410, 203.4, 7, 24.1, 14.3, 9, 5)])
    muurtje(b, H, 364, 388, 155, (3, 4, 4), (4, 6, -7), (6, 7, 4))


def fig_3(b, H):
    metsel(b, H, (622, 155, 761, 288), 11, banden={3: 10}, los=[([(646+45*i, 237), (668+45*i, 215), (690+45*i, 237), (677+45*i, 250), (659+45*i, 250)], 9) for i in (0, 1)]+[([(622, 215), (645, 237), (632, 250), (622, 250)], 9), ([(761, 215), (736, 237), (749, 250), (761, 250)], 9)])
    muurtje(b, H, 583, 610, 155, (3, 4, 11), (4, 8, 6))


def fig_4(b, H):
    metsel(b, H, (848, 150, 979, 284), 11, banden={3: 13}, los=[*rij(860, 198.7, 10, 12.2, 49, 3, 13), *rij(848, 210.9, 33, 12.2, 49, 3, 7), *rij(860, 223.1, 10, 12.2, 49, 3, 7)])
    muurtje(b, H, 804, 829, 150, (3, 4, 13), (4, 7, 7))


def fig_5(b, H):
    # Twee lagen stenen op hun kant onder 45 graden (een muizentand), verspringend, met twee rijen blokjes eronder.
    metsel(b, H, (188, 350, 319, 484), 11, banden={3: 14, 6: 7}, los=[*rij(204.5, 435.3, 21, 12.2, 33.5, 3, 7), ((305, 435.3, 319, 447.5), 7), *rij(207.5, 447.5, 14, 12.2, 33.5, 4, 4)])
    for y, x, uit in ((398.7, 196, 14), (410.9, 212, 12)):
        for i in range(-1, 4):
            for d in delen(Polygon([(x+32*i-15.4, -.2), (x+32*i, -uit), (x+32*i+15.4, -.2)]).intersection(box(188, -99, 319, 0))): b.d.append([STEEN_, 2, H-y-11.4, H-y-.8, rond(d)])
    muurtje(b, H, 145, 172, 350, (3, 5, 14), (5, 8, 7), (8, 9, 4))


def fig_6(b, H):
    metsel(b, H, (407, 350, 537, 484), 11, banden={2: 6, 8: 6}, los=[((x+a, 398.7+12.2*n, x+e, 410.9+12.2*n), -12) for x in (412, 457, 502) for a, e, n in ((8, 22, 0), (-3, 8, 1), (22, 33, 1), (8, 22, 2))])
    muurtje(b, H, 363, 389, 350, (2, 3, 6), (4, 5, -11), (6, 7, -11), (8, 9, 6))


def fig_7(b, H):
    metsel(b, H, (621, 350, 760, 484), 11, banden={2: 6, 9: 6}, los=[q for x in (659, 724) for q in (((x-6, 410.9, x+8, 423.1), -10), ((x-8, 386.6, x+8, 398.7), -10), ((x-22, 398.7, x-8, 410.9), -10), ((x+8, 398.7, x+22, 410.9), -10), ((x-34, 410.9, x-20, 423.1), -10), ((x+20, 410.9, x+31, 423.1), -10), ((x-22, 423.1, x-8, 435.3), -10), ((x+8, 423.1, x+22, 435.3), -10), ((x-8, 435.3, x+8, 447.5), -10))]+[((685, 386.6, 697, 398.7), -10), ((685, 435.3, 697, 447.5), -10)])
    muurtje(b, H, 583, 610, 350, (2, 3, 5), (3, 4, -4), (4, 5, 5), (5, 6, -4), (6, 7, 5), (7, 8, -4), (8, 9, 5))


def fig_8(b, H):
    band(b, H, (815, 345, 980, 485), 7, '797,394 797,402 ~808,418 815,424', [(397, 420, lambda k, x: eier(k, [798+35*i for i in range(6)], 397, 420, 35, 5.4))])


def fig_9(b, H):
    band(b, H, (142, 552, 340, 733), 9, '132,614 132,620 141,628 141,658 134,661 134,667 142,672', [(628, 658, lambda k, x: loop_(k, [155+34.6*i for i in range(7)], 628, 657, 34.6, 4.4, -1))])


def fig_10(b, H):
    def ster(k, x):                                                    # ruitjes tussen de diamantkoppen en driehoeken langs de randen
        for i in range(-1, 7):
            c = 404+34*i; d = c+17
            k.vorm(Polygon([(d, 633), (d+5, 639), (d, 645), (d-5, 639)]), 4, 5, 0, .2)
            for y, s in ((623, 1), (655, -1)): k.vorm(Polygon([(c-6, y-.5*s), (c+6, y-.5*s), (c, y+3*s)]), 2.4, 2, 0, .4)
    band(b, H, (394, 552, 594, 733), 9, '379,611 379,618 386,622 386,656 384,660 384,680 392,684 392,692 394,693', [(622, 656, ster), (681, 692, lambda k, x: kralen(k, 382, 594, 686.8, 4.8, 36))], ([(390+34*i, 625, 418+34*i, 653) for i in range(6)], 11, 1))


def fig_11(b, H):
    band(b, H, (781, 552, 984, 733), 9, '758,617 758,630 772,637 772,682 781,684', [
        (638, 662, lambda k, x: [k.vorm(box(786+17.05*i, 640, 797.4+17.05*i, 661), 4, 1.4, 0, .5) for i in range(-1, 12)]), (664, 681, lambda k, x: [waterblad(k, 775+17.05*i, 681, 664, 17, 4.4) for i in range(13)])])
    # De doorsnede: een holle tegel van gebakken aarde die in het metselwerk is ingelaten.
    tegel = Polygon([(657, 602), (691, 602), (691, 611), (662, 611), (651, 620), (657, 640), (657, 662), (662, 672), (691, 672), (691, 682), (657, 682), (650, 671), (650, 663), (645.5, 663), (645.5, 632), (639, 630), (638, 622), (636, 620), (636, 610)])
    b.d.append([STEEN_, 0, 0, 60, rond(Polygon([(x, H-y) for x, y in tegel.exterior.coords]))]); doorsnee(b, H, box(657, 552, 737, 733).difference(unary_union([tegel.buffer(1), Polygon([(640, 604), (662, 611), (651, 620), (657, 640), (657, 662), (662, 672), (640, 680)])])), [561, 581, 601.5, 621, 641, 662, 682.5, 702, 722])


def fig_12(b, H):
    p = profiel(B_, '315,800 315,838 287,847 287,853 ~300,868 304,884 !314,885 !314,900 !314,966 308,967 308,983 315,984 315,1022', 535); lagen(b, p, 535, H, [819, 838, 856, 884, 966, 984, 1003], strek=36, voeg=1.8, soort={4: (STEEN_, 1e4)})

    def ranken(k, x):
        k.vorm(box(315, 901, 328, 965), 5, 2).vorm(box(315, 899, 540, 903.5), 5, 2).vorm(box(315, 961.5, 540, 966), 5, 2)
        for d in (-3, 3): k.streng(vloei([(329, 960+d), (351, 938+d), (371, 909+d*.4), (394, 906+d*.6), (424, 910+d*.6), (450, 936+d), (476, 956+d*.4), (503, 957+d*.6), (530, 938+d), (545, 912+d)], 6), 3.6, 5)
        for c in (408, 508): k.streng([(c+25*math.cos(a), 932+23*math.sin(a)) for a in (i*math.pi/18 for i in range(37))], 3.6, 5.4)
        for u, v, r, a in ((344, 919, 14, -20), (375, 946, 14, 160), (408, 921, 13, 0), (408, 945, 13, 180), (443, 950, 11, 200), (459, 920, 15, 30), (486, 938, 9, 90), (508, 921, 13, 0), (508, 945, 13, 180), (432, 922, 7, 60), (536, 958, 10, 140)): wijnblad(k, u, v, r, a, 7)
    op_lijst(Gevel(b, H), p, 535, 899, 966, ranken, om=88, mat=STEEN_)
    # De doorsnede, met de ingezette tegel van het fries.
    doorsnee(b, H, [(241, 800), (155, 800), (155, 842), (127, 849), (127, 857), (134, 858), (140, 862), (142, 869), (138, 875), (138, 879), (142, 881), (150, 881), (150, 902), (169, 902), (169, 963), (150, 963), (150, 984), (153, 984), (153, 1022), (241, 1022)], [821, 842, 881, 902, 922, 942, 963, 983, 1003], 80)
    b.d.append([STEEN_, 0, 0, 80, rond(Polygon([(x, H-y) for x, y in [(168, 903), (152, 903), (152, 910), (160, 912), (160, 953), (152, 955), (152, 962), (168, 962)]]))]); b.d += [[STEEN_, 0, 0, 80, rond(Point(158, H-y).buffer(5, quad_segs=5).intersection(box(140, 0, 159.8, 9e3)))] for y in (921, 938)]


def fig_13(b, H):
    lagen(b, profiel(B_, '668,800 668,838 622,848 622,853 ~633,876 633,897 652,899 652,912 ~668,925 ~662,938 669,942 669,1022', 760), 760, H, [800+222*i/12 for i in range(1, 12)], strek=36, hoekom=False, diep=120, voeg=1.8)


def fig_14(b, H):
    lagen(b, profiel(B_, '893,800 893,838 845,848 845,853 ~855,862 ~849,884 868,886 868,900 ~882,905 ~893,940 893,1022', 987), 987, H, [800+222*i/12 for i in range(1, 12)], strek=36, hoekom=False, diep=120, voeg=1.8)


def fig_15(b, H):
    p = profiel(B_, '319,1093 319,1133 274,1145 274,1152 ~288,1173 288,1196 304,1197 ~318,1215 ~315,1225 ~330,1250 333,1260 333,1325 ~318,1345 309,1353 309,1363 316,1364 316,1407', 499)
    lagen(b, p, 499, H, [1113, 1133, 1154, 1175, 1197, 1218, 1239, 1260, 1281, 1302, 1324, 1345, 1364, 1385], strek=38, voeg=1.8, soort={i: (STEEN_, 19) for i in (5, 6, 7)})
    doorsnee(b, H, [(239, 1093), (152, 1093), (152, 1135), (104, 1146), (104, 1155), (108, 1155), (110, 1163), (117, 1169), (117, 1176), (120, 1176), (120, 1197), (128, 1196), (133, 1192), (136, 1199), (139, 1210), (145, 1214), (145, 1219), (152, 1220), (155, 1227), (152, 1233), (146, 1233), (149, 1240), (149, 1248), (155, 1251), (160, 1254), (160, 1260), (164, 1260), (164, 1324), (158, 1330), (149, 1337), (149, 1344), (148, 1350), (138, 1350), (138, 1359), (146, 1360), (148, 1365), (147, 1407), (239, 1407)], [1114, 1135, 1155, 1176, 1197, 1218, 1239, 1260, 1282, 1303, 1324, 1344, 1365, 1386], 110)


def fig_16(b, H):
    y = [1113, 1133, 1154, 1176, 1199, 1222, 1243, 1264, 1285, 1305, 1328, 1348, 1368, 1389]; p = profiel(B_, '805,1093 805,1133 759,1142 759,1150 ~770,1172 770,1175 782,1176 782,1188 ~800,1190 ~808,1200 798,1208 798,1218 807,1222 807,1305 792,1308 792,1318 805,1328 805,1409', 992)
    lagen(b, p, 992, H, y, strek=38, voeg=1.8, soort={i: (STEEN_, 19) for i in (4, 5)})
    # De doorsnede van dezelfde lijst, met de diepe holle vormsteen onder de deklaag.
    lagen(b, profiel(B_, '635,1093 635,1134 589,1142 589,1146 599,1155 599,1176 612,1176 612,1190 620,1190 ^9:637,1196 632,1203 ^-6:629,1216 635,1218 635,1304 620,1304 620,1310 628,1317 635,1322 635,1409', 727), 727, H, [1114, 1134, 1155, 1177, 1218, 1240, 1262, 1283, 1304, 1325, 1346, 1367, 1388], strek=36, hoekom=False, diep=120, voeg=1.8)


def fig_17(b, H): rol(b, H, '578,790 578,800 555,820 ~568,830 ~578,850 578,880', 652, [799, 817, 835, 853, 868])


def fig_18(b, H): rol(b, H, '805,790 805,803 782,822 782,828 ~797,835 ~805,855 805,883', 880, [803, 820, 838, 856, 870])


def fig_19(b, H): rol(b, H, '567,948 567,982 549,999 ~560,1010 ~567,1030 567,1046', 665, [965, 982, 1002, 1022, 1034])


def fig_20(b, H):
    metsel(b, H, (803, 955, 892, 1052), 6, strek=32, diep=40, banden={0: 18, 1: 18}, los=[*rij(804, 987.3, 15, 32, 31, 3, 16), ((803, 1019.6, 892, 1043), -3)]); boss(b, [(803, 955), (803, 1052)], H, [(804+22*i, 1021, 825+22*i, 1042) for i in range(4)], 9, 0, mat=STEEN_)
    # Links de doorsnede: twee lagen steken over op een klos, met daaronder de punt van de diamantkop.
    for q in ([(768, 956), (800, 956), (800, 971.5), (768, 971.5)], [(768, 973), (800, 973), (800, 988.5), (768, 988.5)], [(768, 990), (800, 990), (800, 1021), (784, 1021), (768, 1006)], [(789, 1022.6), (800, 1022.6), (800, 1041.6), (789, 1041.6), (780, 1032)], [(789, 1043), (800, 1043), (800, 1055), (789, 1055)]): b.d.append([STEEN_, 0, -19, 40, rond(Polygon([(x, H-y) for x, y in q]))])
    b.d.append([MORTEL, 0, -18, 39, rond(Polygon([(x, H-y) for x, y in ((790, 957), (799, 957), (799, 1054), (790, 1054))]))])


def fig_21(b, H): rol(b, H, '764,1175 764,1198 743,1220 ~758,1232 764,1240 764,1268', 791, [1198, 1219, 1240, 1255])


def fig_22(b, H): rol(b, H, '546,1275 546,1304 526,1325 526,1340 ~540,1345 ~530,1360 ~546,1380 546,1412', 603, [1284, 1303, 1322, 1341, 1361, 1381, 1399])


def fig_23(b, H): rol(b, H, '766,1300 766,1322 745,1335 745,1342 ~755,1350 ~752,1370 ~757,1382 766,1384 766,1407', 793, [1322, 1352, 1370, 1385])


def banden(b, H, vlak, stenen):
    """Een vlakke band van losse stenen in een patroon, met mortel erachter."""
    b.d.append([MORTEL, 0, 1.5, 24, rond(Polygon([(x, H-y) for x, y in vlak.exterior.coords]))])
    for q in stenen:
        for d in delen(q.intersection(vlak).buffer(-.8, join_style=2)): b.d.append([STEEN_, 0, 0, 25, rond(Polygon([(x, H-y) for x, y in d.exterior.coords]))])


def fig_24(b, H):
    g = []                                                              # staande en liggende stenen
    for i in range(5):
        x = 365+37.5*i; g += [box(x, 1430+12.5*k, x+25, 1442.5+12.5*k) for k in range(2)]+[box(x+25, 1430, x+37.5, 1455), box(x, 1455, x+12.5, 1480)]+[box(x+12.5, 1455+12.5*k, x+37.5, 1467.5+12.5*k) for k in range(2)]
    banden(b, H, box(365, 1430, 543, 1480), g)


def fig_25(b, H):
    w = []                                                              # links wijst de graat naar links, rechts naar rechts, met een ruit in het midden
    for i in range(7):
        for k in (1, -1): a = 661-11.5*i; f = lambda x: x if k > 0 else 2*684-x; w += [Polygon([(f(a), 1459), (f(a-11.5), 1459), (f(a+11.5), e), (f(a+23), e)]) for e in (1436, 1482)]
    w += [Polygon([(684+dx, 1459+dy-11.5), (684+dx+11.5, 1459+dy), (684+dx, 1459+dy+11.5), (684+dx-11.5, 1459+dy)]) for dx, dy in ((0, -11.5), (11.5, 0), (0, 11.5), (-11.5, 0))]
    banden(b, H, box(592, 1436, 776, 1482), w)


@blad(B_, 'Kordonlijsten van baksteen, met tegels en vormstenen', hoogte=1545)
def _(b, H):
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9, fig_10, fig_11, fig_12, fig_13, fig_14, fig_15, fig_16, fig_17, fig_18, fig_19, fig_20, fig_21, fig_22, fig_23, fig_24, fig_25): f(b, H)
