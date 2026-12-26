"""Gugel, plaat III.1: onderdeelen. De grondvormen van de vertrekken: elf losse vormen (fig. 1-11), stukken plattegrond waarin zulke vormen gebruikt zijn (fig. 12-33),
doorgangen met hun vloer (fig. 34, 35) en de tekens voor gewelven, meubels en stookplaatsen (a-m). Alles ligt op de grond en is op borsthoogte doorgezaagd;
de gewelven a-e staan half opengesneden boven hun plattegrond."""
from i_59_verschillende_vloeren import *
from i_12_dakvensters import dakvlak
from i_96_doorsneden import plat
from plan import *

B_93 = '127L'
Z = 3; P_ = dict(dun=3, h=22, vloer=Z, lijn=0, overal=1)                    # vloerhoogte en de manier van lezen
LIJN_ = 31                                                              # randen in de vloer


# ---- Hulpen ----
def scheef(cx, cy, l, b, hoek):
    """Een vak van l bij b om (cx, cy), gedraaid over `hoek` graden (met de klok mee)."""
    c, s = math.cos(math.radians(hoek)), math.sin(math.radians(hoek)); return [(cx+x*c-y*s, cy+x*s+y*c) for x, y in ((-l/2, -b/2), (l/2, -b/2), (l/2, b/2), (-l/2, b/2))]


def zoom_(*v, dik=.9, z=Z):
    """Smalle randen in de vloer, waar de plaat een lijst van vloer of plafond aangeeft."""
    return [(vlak_(q).buffer(dik/2, join_style=2).difference(vlak_(q).buffer(-dik/2, join_style=2)), z, z+.35, LIJN_) for q in v]


def steek(q, z0, z1):
    """Een losse trap in delen: alleen de treden tussen de hoogten z0 en z1, voor in `extra`."""
    _, x0, y0, x1, y1, n, kant = q; uit = []
    for i in range(n):
        a, e = i/n, (i+1)/n; v = {'>': (x0+(x1-x0)*a, y0, x0+(x1-x0)*e, y1), '<': (x1-(x1-x0)*e, y0, x1-(x1-x0)*a, y1), 'v': (x0, y0+(y1-y0)*a, x1, y0+(y1-y0)*e), '^': (x0, y1-(y1-y0)*e, x1, y1-(y1-y0)*a)}[kant]; uit.append((v, 0, z0+(z1-z0)*(i+1)/n, N))
    return uit


def spiegel_(cx, l): return [*l, *([(2*cx-x, y) for x, y in vlak_(v).exterior.coords[:-1]] for v in l)]


# ---- De losse grondvormen ----
def vorm(g, q, lijnen=(), tegels=None, grond=VLOER_):
    """Een vertrek van een zuivere vorm: vloer, muur eromheen en hulplijnen of een ruitennet in de vloer."""
    q = vlak_(q); wand = q.buffer(5, 32, join_style=2 if len(q.exterior.coords) < 14 else 1); wand = wand.difference(q); zet_(g, q.buffer(.05), 0, Z, grond); een_(g, lambda: zet_(g, wand, 0, Z+22, WIT_)); een_(g, lambda: zet_(g, wand, Z+22, Z+22.5, LEI_))
    for l in lijnen: zet_(g, LineString(l).buffer(.55, cap_style=2).intersection(q), Z, Z+.4, LIJN_, .1)
    if tegels:
        x0, y0, x1, y1 = q.bounds; nx, ny = tegels
        for i in range(nx):
            for j in range(ny): zet_(g, box(x0+(x1-x0)*i/nx+.35, y0+(y1-y0)*j/ny+.35, x0+(x1-x0)*(i+1)/nx-.35, y0+(y1-y0)*(j+1)/ny-.35), Z, Z+.5, 39 if (i+j) % 2 else WIT_)


def boogje(cx, cy, r, a0, a1, n=24): return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)), cy+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]


def fig_1(g): vorm(g, (96, 126, 168, 198))
def fig_2(g): vorm(g, (202, 127, 274, 228.8), [[(202, 199), (274, 199)], boogje(274, 127, 101.8, 90, 135)])
def fig_3(g): vorm(g, (306, 128, 414, 235), tegels=(6, 6))
def fig_4(g): vorm(g, (442, 129, 532, 236), tegels=(5, 6))
def fig_5(g): vorm(g, (560, 129, 632, 236), tegels=(4, 6))
def fig_6(g): vorm(g, (662, 129, 716.5, 236), tegels=(3, 6))
def fig_7(g): vorm(g, Point(803, 182).buffer(53, 24))
def fig_8(g): vorm(g, [(947+54.4*math.cos(math.radians(22.5+45*i)), 181.5+54.4*math.sin(math.radians(22.5+45*i))) for i in range(8)], [boogje(947, 181.5, 49.6, 0, 360, 64)])
def fig_9(g): vorm(g, LineString([(133, 304), (133, 402)]).buffer(38, 24))


def fig_10(g):
    c, r, k, a = 245, 38.4, 33.2, (320.4, 358.8); m = sum(a)/2; top = [Point(c, y).buffer(r, 32) for y in a]; h = r*(a[1]-m)/r        # twee cirkels door elkaars middelpunt; de zijbogen slaan om hun snijpunten
    zij = Point(c-k, m).buffer(2*r, 64).intersection(Point(c+k, m).buffer(2*r, 64)).intersection(box(0, m-2*h, 999, m+2*h)); vorm(g, unary_union([*top, zij]).buffer(.3).buffer(-.3), [boogje(c, a[0], r, 30, 150), boogje(c, a[1], r, 210, 330)])


def fig_11(g): vorm(g, unary_union([box(325, 305, 395.5, 374.6), Point(360.2, 305).buffer(28.4, 24), Point(360.2, 374.6).buffer(28.4, 24)]))


# ---- De stukken plattegrond ----
def fig_12(g):
    c = 545.6; naar = lambda x, y: scheef(x, y, 13, 9, math.degrees(math.atan2(y-306, x-c))+90)
    plan(g, '12', (400, 258, 675, 485), **P_, huis=[[(530, 268), (561, 268), (580, 292), (671, 438), (612, 452), (577, 452), (577, 476), (514, 476), (514, 452), (479, 452), (420, 438), (511, 292)]],
         ramen=[naar(572.4, 286.4), naar(2*c-572.4, 286.4), *spiegel_(c, [scheef(593.7, 320, 13, 7, 57), scheef(634.6, 389, 13, 7, 57)])], deuren=spiegel_(c, [(577, 314, 584, 331), (577, 339.5, 584, 356.5), (577, 361.5, 584, 379.5)]), dicht=[(648, 414), (481, 418)],
         deur=[(581.3, 392), (509.6, 392), (606.6, 393.6), (483.6, 393.6), (562.5, 436.8), (545.6, 436.8), (527.8, 436.8), (571.6, 461.8), (518, 461.8), (545.6, 475.5)], bij=spiegel_(c, [[(625, 436.4), (651, 419.6), (652.4, 422), (626.6, 438.8)], (576, 449.4, 596, 452), (612, 449.4, 621, 452)]),
         trap=[[recht(597.4, 423.4, 610.6, 449.4, 10, '^'), bordes(584.8, 412, 610.6, 423.4), recht(584.8, 423.4, 593, 449.4, 10, 'v')], [recht(480, 423.4, 493.6, 449.4, 10, '^'), bordes(480, 412, 506.2, 423.4), recht(498, 423.4, 506.2, 449.4, 10, 'v')]], stoep=[bordes(*boogje(c, 305, 44.6, 180, 360, 28), *boogje(c, 305, 35.4, 360, 180, 28))])


def fig_13(g):
    poot = [[(702.6, 338), (711, 370), (717, 372), (731, 433.4), (725.6, 435), (703.6, 345)], [(756.4, 370), (765, 370), (775, 432), (768, 433)], [(845, 362), (851.6, 364), (862.8, 423.6), (856.4, 425)], [(882.8, 336), (890.4, 336), (907.4, 427), (902, 428.4)], [(858.6, 405.6), (895.6, 396.4), (896.4, 400), (859.4, 409.2)]]
    plan(g, '13', (695, 262, 915, 440), **P_, wis=[(695, 377, 780, 442), [(843, 369), (880, 369), (881, 338), (914, 338), (914, 442), (843, 442)]], bij=[*poot, scheef(739, 376, 38, 3, -14), scheef(874.4, 341.4, 17, 3, -19)],
         ramen=[(780, 329.4, 814, 341.8), scheef(765.8, 401, 26, 8.4, 81), scheef(853.4, 391, 17, 8.4, 79.5)], deuren=[scheef(866.6, 405.4, 12, 6, -14)], deur=[(796.3, 285.4), (761.3, 319.8), (765, 359), (829, 345.7), (855.6, 340.7)], dicht=[(713.7, 326.7)],
         huis=[[(703, 265), (886, 265), (886, 337), (904, 426), (860, 424), (848, 364), (832, 346), (814, 336), (780, 336), (764, 362), (771, 432), (728, 433.6), (704, 345)]], pot=[(712, 326.6)], extra=[(scheef(886, 391, 13, 15, -16), Z, Z+11, LOOD), (scheef(866, 311.4, 28, 3, -45), Z, Z+22, WIT_)],
         trap=[[('vlak', scheef(848+i*2.1, 311.4-i*2.1+.6, 3.1, 13.4, -45)) for i in range(8)], [('vlak', scheef(872.8-i*2.1, 306-i*-2.1+.4, 3.1, 13.4, -45)) for i in range(8)]])


def fig_14(g):
    plan(g, '14', (910, 245, 1040, 440), **P_, huis=[(915, 250, 998, 431), (990, 340, 1010, 412), (990, 411, 1028, 431)], hof=[(932, 300)], deuren=[(959.6, 383, 965.8, 394), (1006.6, 353, 1013, 367), (980, 409.6, 989, 416), (927, 370.6, 942, 375.4)], bij=[(971, 410.4, 980, 415), (989, 410.4, 1028, 415)],
         deur=[(988, 300.6), (987.5, 331.9), (1005.6, 406), (984.4, 431)], raam=[(988, 258)], dicht=[(987.3, 270), (995, 275), (984.6, 295)], trap=[[recht(958, 284, 978, 299, 6, '<'), wentel(957.6, 280.4, 3.6, (936, 261, 957.8, 300), 90, 270, 11), recht(958, 261, 978, 276.6, 6, '>')]], extra=[leuning(952, 276.8, 978, 283.8, Z+22)], pot=[(958, 309, 3)])


def fig_15(g):
    plan(g, '15', (70, 440, 210, 635), **P_, huis=[[(140, 491), (186, 491), (186, 442), (201, 442), (201, 588), (142, 588), (131, 577), (131, 528), (118, 512), (137, 492)], (75, 576, 135, 602), [(130, 576), (145, 588), (130, 602)]], dicht=[(156.5, 496.5)], bij=[(143, 488.6, 186, 491.4), (183.6, 440, 186.4, 497)], ramen=[scheef(137.6, 594.6, 13, 5.4, -45)],
         deur=[(193.8, 504.4), (95, 576), (138, 581.6), (165.6, 588)], extra=[(scheef(136.6, 506.8, 1.2, 28, 45), Z, Z+.4, LIJN_), ((151, 493.4, 157.4, 502.6), Z, Z+7, HOUT)], pot=[(154.2, 498, 2.4)])


def fig_16(g):
    plan(g, '16', (220, 435, 392, 625), **P_, huis=[[(309, 442), (316, 487), (381, 487), (381, 602), (262, 602), (262, 524), (307, 487)]], deuren=[(304.6, 584, 311, 597.4)], deur=[(360, 506), (370, 529), (285, 581)], trap=[[recht(328, 561, 361, 579, 10, '<'), bordes(309, 533, 328, 579), recht(328, 533, 361, 551.6, 10, '>')]], extra=[leuning(328, 552.4, 361, 560.4, Z+22)])


def fig_17(g):
    acht = [(520, 583), (566, 583), (593, 604), (593, 647), (566, 671), (520, 671), (496, 647), (496, 604)]
    plan(g, '17', (455, 530, 630, 715), **P_, huis=[acht, (520, 533, 566, 585), (566, 533, 590, 600), (520, 671, 566, 705)], deur=[(509.3, 591.4), (576.4, 591.4), (509.3, 658.6), (576.4, 658.6), (542.5, 671), (589, 625.7), (496.8, 625.7)],
         trap=[recht(522.5, 534, 539.4, 563.4, 7, '^'), recht(547.4, 534, 564.4, 563.4, 7, '^')], extra=[leuning(539.8, 533.4, 547, 563.6, Z+16), ((481.6, 604, 493, 646.4), 0, Z, N), ((482.4, 610, 485, 640), Z, Z+11, N), *(((485.4, y, 492, y+6.6), Z, Z+14, N) for y in (604.6, 639.4)), *(((x, 674.4, x+8.2, 686.4), 0, 10, N) for x in (507.4, 571.2))])


def fig_18(g):
    plan(g, '18', (645, 432, 830, 630), **P_, huis=[[(656, 485), (684, 485), (684, 436), (749, 436), (749, 485), (777, 512), (777, 600), (656, 600)]], ramen=[scheef(745.8, 571.6, 41, 5.4, -44.6)], bij=[(661, 483.2, 683, 486.2)], deur=[(683.2, 459.5), (692, 494.5), (687.5, 514), (703.6, 601), (791, 568), (776.4, 580.6)])


def fig_19(g):
    plan(g, '19', (890, 452, 1030, 630), **P_, huis=[(894, 506, 970, 601), (925, 455, 963, 506), [(963, 492), (986, 527), (1019, 527), (1019, 582), (963, 582)]], weg=[[(880, 450), (900.4, 455), (890.2, 605.6), (890.2, 632), (880, 632)], [(908, 450), (916, 450), (913, 497), (904.8, 497)]], dicht=[(911.4, 509), (907.5, 503), (943, 486.6), (930, 486)],
         bij=[[(925, 477.4), (958.6, 479.2), (958.6, 481.8), (925, 480)], (924, 491.4, 944, 494), (923.8, 453, 926.4, 492), (1017.4, 530, 1020, 568)], ramen=[(923, 597.6, 943.6, 605.6)], deuren=[scheef(960.4, 592, 10, 7, -45)], deur=[(983.2, 581)], raam=[(975.7, 516.3)],
         extra=zoom_([(963.6, 480.4), (974, 482.4), (974, 498.4), (988, 518.6), (1017.4, 518.6), (1017.4, 527.6), (986, 527.6), (966, 500)], z=0), streep=[[(964, 480), (974, 482.4), (974, 498.4), (988, 518.6), (1018.6, 518.6), (1018.6, 529)]], pot=[(950.4, 499, 2.4)])


def fig_20(g):
    buiten = Polygon([(81, 722), (81, 786.6), (127.4, 832), (194.2, 832), (194.2, 796), (160, 796), (117, 757), (117, 722)]); binnen = LineString([(116, 727.6), (87, 727.6), (87, 784.6), (129.6, 826), (188.4, 826), (188.4, 800)])
    plan(g, '20', (78, 640, 325, 840), **P_, wis=[(319, 635, 345, 700)], huis=[(118, 669, 249, 790), Point(158, 757).buffer(44, 16)], deuren=[(154.4, 665, 176.6, 672.4), (243.6, 738.6, 254.4, 761.6)], raam=[(400/2.8+78, 785.5)],
         extra=[(buiten, 0, Z-.4, N), (binnen.buffer(1.3, join_style=2), Z-.4, Z+10, N), (binnen.buffer(1.9, join_style=2), Z+10, Z+11.4, N), *((box(x-3, y-3, x+3, y+3), 0, Z+13.4, N) for x, y in ((87, 727.8), (87, 785), (129.6, 826), (188.4, 826)))])


def fig_21(g):
    plan(g, '21', (296, 635, 465, 800), **P_, wis=[(286, 630, 319.6, 702)], huis=[(328, 655, 438, 766), [(345, 762), (418, 762), (400, 787), (362, 787)]], ramen=[(360.4, 779.6, 402.4, 788), scheef(350.6, 776.4, 10, 5, 48)], deur=[(327.5, 697.5), (437, 697.5), (382.5, 656.4)])


def fig_22(g):
    plan(g, '22', (620, 650, 780, 815), **P_, huis=[(661, 657, 744, 758), [(661, 754), (744, 754), (722, 780), (682, 780)]], deur=[(661.4, 677), (743.2, 677), (702, 657), (702.5, 778.6), (700.6, 776)], stoep=[recht(686.6, 794, 718.6, 808.4, 3, '^')],
         extra=[((679.4, 783, 725.6, 793.6), 0, Z, N), ((679.4, 793.6, 686, 809), 0, Z+1.4, N), ((719.2, 793.6, 725.6, 809), 0, Z+1.4, N)])


def fig_23(g):
    plan(g, '23', (780, 630, 1010, 825), **P_, huis=[[(852, 678), (914, 672), (944, 780), (856, 794)]], deuren=[scheef(851.8, 738, 19, 8, 87), scheef(927.6, 725.4, 19.6, 8, 70)], deur=[(879.3, 676), (880, 678)], bij=[[(917, 672), (933.6, 653.4), (936.6, 656.4), (921, 674)]], extra=[([(857.9, 804), (952.5, 789.3), (954.3, 798.6), (854, 815.4)], 0, 1.6, N)])


def fig_24(g):
    plan(g, '24', (78, 850, 250, 1055), **P_, wis=[[(72, 928), (107.8, 928), (107.8, 943), (100.6, 976), (96, 1006), (92, 1036.6), (72, 1036.6)]], bij=[[(97.6, 933), (107.6, 933), (106.6, 943.6), (92.6, 1037), (82.8, 1037)], (104.8, 940, 107.4, 952.6), (104.8, 977.4, 107.4, 980), (104.8, 1003, 107.4, 1006), (104.8, 1036, 107.4, 1038)],
         deuren=[*(scheef(x, y, 23, 5, h) for x, y, h in ((111.2, 874.3, 31), (185.1, 874.3, -31), (111.2, 906.4, -31), (185.1, 906.4, 31))), (104.8, 952.6, 107.4, 977.4), (104.8, 1006, 107.4, 1036)], dicht=[(112, 879.6), (113.7, 881.4)], deur=[(201.6, 890.4), (156.6, 943)],
         huis=[(97, 866, 201, 916), [(98, 943), (205, 943), (205, 1042), (86, 1042)]], extra=[(LineString([(125, y), (170, y)]).buffer(.5), Z, Z+.4, LIJN_) for y in (881, 900)])


def fig_25(g):
    plan(g, '25', (265, 880, 445, 1050), **P_, wis=[(290, 880, 357.4, 929)], huis=[(270, 935, 400, 1031), (270, 884, 378, 936), (376, 884, 400, 936), (400, 935, 437, 1031)], dicht=[(351.4, 919), (353, 926)], deur=[(324, 933.6), (381.5, 933.6), (398.6, 917.5), (381.8, 898.6), (415.7, 935.4), (415.7, 982.9)],
         extra=[*zoom_((314.4, 945, 391, 1021.4), dik=2), *zoom_((319, 949.6, 386.6, 1016.8), (292.6, 882, 353.6, 925.6), (381, 905, 397, 929), (404.6, 940.6, 431, 979), (407, 990, 436, 1025)), *((LineString([(x, 941), (x, 1028)]).buffer(.4), Z, Z+.35, LIJN_) for x in (300, 305))])


def fig_26(g):
    zaal = unary_union([box(501.4, 931, 580.6, 1036.6), Point(541, 932.6).buffer(39.4, 24)]).difference(box(490, 963.6, 513.4, 1001.4))
    plan(g, '26', (430, 790, 615, 1060), **P_, wis=[(428, 922, 443, 1040)], huis=[(494, 800, 588, 1045), (444, 886, 494, 925)], deur=[(493.6, 937), (493.6, 1028), (587.9, 843.6), (587.9, 982.9), (479.6, 924.6), (542, 800.7)], raam=[(519.3, 1045), (562.9, 1042), (562.9, 1045), (519.3, 1050)],
         extra=[*zoom_(zaal, (505, 810, 580, 876.6), (508, 813, 577, 873.6)), ((462.4, 904.6, 481, 909), Z, Z+22, WIT_)], trap=[[recht(462.4, 909, 479, 922.4, 5, '<'), wentel(462.4, 906.8, 1.4, (445, 890, 462.4, 923), 90, 270, 10), recht(462.4, 891, 487, 904.6, 7, '>')]])


def fig_27(g):
    plan(g, '27', (620, 870, 805, 1045), **P_, wis=[(618, 950, 641.4, 976)], huis=[(643, 931, 757, 1035), [(757, 931), (793, 938), (768, 1035), (757, 1035)], [(693, 889), (732, 889), (734, 918), (757, 932), (693, 932)]], deur=[(657.5, 931.4), (643.2, 944.3)], raam=[(771.8, 1008.6), (780, 962)],
         ramen=[scheef(746.4, 923.4, 18, 4.6, 16)], trap=[wentel(694, 889, 15, 38, 0, 90, 11)], kruis=[(688, 936, 716.4, 953.4)], extra=[*(((x, 957, x+2.4, 959.4), Z, Z+16, HOUT) for x in (681.2, 720.6)), ((682, 935.4, 722.8, 936), Z, Z+18, HOUT), ((686.4, 936, 718, 955), Z-.1, Z+5, WIT_)])


def fig_28(g):
    bank = LineString([(836, 870.6), (878, 870.6), *boogje(878, 889, 18.4, -90, 90), (836, 907.4)])
    plan(g, '28', (830, 840, 990, 935), **P_, huis=[[(836, 867), (890, 867), (906, 889), (890, 911), (836, 911)]], wis=[[(890.4, 868.6), (895.6, 864), (907, 877), (902, 881.6)], [(890.4, 910.4), (895.6, 915), (907, 902), (902, 897.4)]], ramen=[scheef(897.6, 873.6, 17, 6, 48), scheef(897.6, 905.6, 17, 6, -48), (934.6, 886, 976, 892.4)],
         extra=[(bank.buffer(1.1, cap_style=2), Z, Z+.5, LIJN_), *((LineString([(x0, y), (x1, y)]).buffer(.6), 0, 1.6, N) for y in (882.4, 896.4) for x0, x1 in ((911, 972),))])


def fig_29(g):
    plan(g, '29', (848, 921, 1012, 1055), **P_, wis=[(855, 900, 891.6, 936.6), (896, 915, 900.4, 938)], huis=[[(868, 943), (970, 943), (997, 1040), (868, 1040)]], deuren=[scheef(972, 1018, 26, 3.6, -70)], deur=[(868.4, 959.6), (868.4, 1012)])


def fig_30(g):
    plan(g, '30', (80, 1075, 230, 1208), **P_, deuren=[(128, 1099, 133, 1115), (128, 1174, 133, 1190)], dicht=[(108, 1177.7)], huis=[(93, 1084, 205, 1197)], kruis=[(98.6, 1122, 124.6, 1136), (98.6, 1151, 124.6, 1164)], extra=zoom_((141, 1098, 195, 1189)))


def fig_31(g):
    zaal = LineString([(661.6, 1121), (596, 1121), (596, 1228), (661.6, 1228)]); kamer = unary_union([box(591.6, 1246, 638.4, 1314), Point(592, 1280).buffer(20, 20)]); midden = recht(527.4, 1134.6, 555, 1178, 8, '^')
    plan(g, '31', (400, 1092, 680, 1355), **P_, dicht=[(484, 1220.6), (426.8, 1203.4), (484, 1215)], bij=[(411, 1200, 442, 1206.4)], deur=[(494.6, 1178.8), (587, 1178.8), (494.3, 1219.5), (464.3, 1238.4), (614.3, 1239), (570.7, 1132), (644.3, 1283), (434.6, 1283), (652.5, 1115), (512.5, 1314.5)],
         huis=[(412, 1100, 662, 1201), (412, 1200, 662, 1240), (434, 1240, 645, 1326)], trap=[[midden], [wentel(511.6, 1300, 1, (499, 1298, 512, 1320.4), 180, 90, 7)]], top=[10, 18],
         extra=[*steek(recht(499, 1134.6, 521.4, 1184, 9, 'v'), Z+7, Z+20), *steek(recht(560.4, 1134.6, 583, 1184, 9, 'v'), Z+7, Z+20), *(((x, 1134.6, x+2.6, 1176), Z, Z+18, N) for x in (524.4, 555.4)), *(((x-1, 1175, x+3.6, 1179.6), Z, Z+21, N) for x in (524.4, 555.4)),
                *((zaal.buffer(.5, cap_style=2), Z, Z+.35, LIJN_), (LineString([(412, 1114), (484, 1114), (484, 1195), (420, 1195)]).buffer(.5, cap_style=2), Z, Z+.35, LIJN_)), *zoom_(kamer, (441, 1247, 485, 1314), (501, 1207, 581, 1233)), *((q, 0, h, N) for q, h in (((504.6, 1331, 575, 1352), 1), ((511, 1331, 568.6, 1345.6), 2), ((517, 1331, 562.6, 1340), Z)))])


def fig_32(g):
    tafel = LineString([(899.4, 1146.6), (899.4, 1161)]).buffer(6.6, 12)
    plan(g, '32', (860, 1070, 1008, 1208), **P_, huis=[(868, 1083, 988, 1195)], deur=[(972.5, 1083)], bed=[(907, 1086, 952, 1106, 'l')], extra=[((875.6, 1131.6, 879, 1176), Z, Z+11, 19), ((879, 1131.6, 889.4, 1135), Z, Z+8, 19), ((879, 1172.6, 889.4, 1176), Z, Z+8, 19), ((879, 1135, 889.4, 1172.6), Z, Z+5.4, 19),
         (tafel, Z+7, Z+8.4, HOUT), (Point(899.4, 1153.8).buffer(2.6, 8), Z, Z+7, HOUT), ((916.4, 1178.4, 942, 1190.6), Z, Z+9, HOUT), ((916, 1178, 942.4, 1190.6), Z+9, Z+9.8, MARMER), *((Point(x, 1184.4).buffer(4, 12), Z+9.8, Z+11.4, WIT_) for x in (923, 935.4)), ((970.2, 1170, 987, 1190.6), Z, Z+20, HOUT)])


def fig_33a(g):
    c, y = 327, 1313
    plan(g, '33a', (34, 1200, 420, 1383), **P_, wis=[(400, 1190, 430, 1228)], huis=[(93, 1206, 355, 1367), (52, 1322, 95, 1367)], extra=[(Point(c, y).buffer(19.4, 24).difference(Point(c, y).buffer(18.2, 24)), Z, Z+.4, LIJN_), ((c-7, y-.5, c+7, y+.5), Z, Z+.4, LIJN_), ((c-.5, y-7, c+.5, y+7), Z, Z+.4, LIJN_), *zoom_((107, 1207, 200, 1279.4), (223, 1207, 285, 1278.6), (217, 1339, 296, 1361)), *steek(recht(166, 1320, 190, 1337, 4, '<'), Z, Z+5)],
         trap=[[recht(253, 1295, 304, 1330, 8, '<')], [recht(209, 1294, 248, 1310, 7, '<')], [recht(125, 1345.4, 190, 1363.6, 11, '<'), wentel(125, 1343, 2, (99.4, 1339, 125, 1364), 90, 180, 6)], [recht(308, 1268, 346, 1292, 4, '^')]], top=[12, 18, 20, 4], stoep=[recht(49, 1289, 84, 1321, 5, 'v')], pot=[(243, 1323, 3)])


def fig_33b(g):
    leun = [(832, 1301, 934, 1307), (832, 1339.4, 934, 1345.4)]
    plan(g, '33b', (690, 1225, 1000, 1378), **P_, wis=[(826, 1297, 941, 1352)], dicht=[(935, 1354.6)], huis=[(706, 1232, 974, 1369)], deur=[(811.8, 1273.2)], trap=[[recht(743, 1320, 787, 1339, 8, '<'), wentel(741, 1342.4, 2.4, (711.6, 1319, 743, 1366.4), 270, 90, 11), recht(743, 1346, 762, 1366, 4, '>'), wentel(762, 1343.4, 2.4, (762, 1345, 787, 1366.4), 90, 14, 6)]],
         extra=[*steek(recht(835, 1307, 930, 1339.4, 15, '>'), Z, Z+17), *((q, Z, Z+4, N) for q in leun), *((q, Z+15, Z+17.4, N) for q in leun), *((Point(836+i*4.8, y).buffer(1.3, 6), Z+4, Z+15, N) for i in range(20) for y in (1304, 1342.4)), *((box(x-3.6, y-3.6, x+3.6, y+3.6), Z, Z+20, N) for x in (831, 935) for y in (1304, 1342.4)), *zoom_((717, 1280, 782, 1311))])


def fig_34(g):
    """Een gang met een vloer van drie velden: twee met een vierkant net, het middelste met een ruitennet."""
    muur = unary_union([box(88, 1400, 282, 1411), box(88, 1474, 282, 1485.4), box(88, 1388, 100, 1494), *(box(x, y, x+22, y+3) for x in (159.6, 230.4) for y in (1410, 1472))]); een_(g, lambda: zet_(g, muur, 0, Z+22, WIT_)); een_(g, lambda: zet_(g, muur, Z+22, Z+22.5, LEI_)); zet_(g, box(100, 1411, 282, 1474).difference(muur), 0, Z-.4, WIT_)
    for x in (161, 176, 232, 246): zet_(g, box(x, 1413, x+4.6, 1472), Z-.4, Z, N)
    for x0, x1, rond__ in ((104, 156, 0), (184, 228, 1), (255, 281.6, 0)):
        for q, m in ((box(x0, 1414, x1, 1471), N), (box(x0+3, 1417, x1-(3 if x1 < 280 else 0), 1468), 14)): zet_(g, q, Z-.4, Z-.2+(m == 14)*.2, m)
        v = box(x0+5, 1419, x1-(5 if x1 < 280 else 0), 1466)
        if rond__: ruiten(g, v, 6.6, Z+.4)
        else:
            nx, ny = round((v.bounds[2]-v.bounds[0])/5.9), 8
            for i in range(nx):
                for j in range(ny): a, b, c, d = v.bounds; zet_(g, box(a+(c-a)*i/nx+.3, b+(d-b)*j/ny+.3, a+(c-a)*(i+1)/nx-.3, b+(d-b)*(j+1)/ny-.3), Z, Z+.5, 39 if (i+j) % 2 else WIT_)


def fig_35(g):
    plan(g, '35', (463, 1365, 628, 1492), **P_, wis=[(455, 1360, 467.6, 1500), (480, 1360, 603, 1399)], huis=[(472, 1405, 608, 1471)], extra=[*zoom_((482.4, 1420.6, 500.4, 1461), (519.6, 1420.6, 560.6, 1461), (579.4, 1420.6, 598, 1461)), *((LineString([(x, 1416), (x, 1462)]).buffer(.4), Z, Z+.35, LIJN_) for x in (504, 514.4, 565, 575))])
    zet_(g, box(468, 1369, 612, 1398), 0, .8, MORTEL); zet_(g, box(477, 1398, 603, 1403.6), 0, Z-.6, N); r = 2.35                                          # de bestrating van de doorrit
    for j in range(6):
        for i in range(25-(j % 2)): zet_(g, Point(480.4+i*5+(j % 2)*2.5, 1372.4+j*4.5).buffer(r, 2), .6, 2, GRIJS_[(i*7+j*3) % 2])


GRIJS_ = (N, 30)


# ---- De gewelven ----
def boog__(k, r, z, a0=0, a1=180, n=16, pijl=1.): return [(k-r*math.cos(math.radians(a0+(a1-a0)*i/n)), z+pijl*r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]


def tong(g, p, dik, a, e, mat=WIT_, as_='x'):
    """Een schil met het profiel p = [(dwars, hoogte)] die van a tot e doorloopt langs de as x of y."""
    for (u0, h0), (u1, h1) in zip(p, p[1:]): dakvlak(g, [(a, h0, u0), (e, h0, u0), (e, h1, u1), (a, h1, u1)] if as_ == 'x' else [(u0, h0, a), (u1, h1, a), (u1, h1, e), (u0, h0, e)], dik, mat, buiten=BOVEN_)


BOVEN_ = (0, 1)
ST = 29                                                                 # aanzet van de gewelven


def pijlers(g, *v):
    q = unary_union([vlak_(k) for k in v]); een_(g, lambda: zet_(g, q, 0, ST, WIT_)); return q


def liggers(g, *v, z=22.6, mat=N):
    for q in v: zet_(g, vlak_(q), z, ST-.3, mat)


def fig_a(g):
    """Tongewelf met gordelbogen op pijlers."""
    zet_(g, box(303, 1405, 418, 1477), 0, Z-1, VLOER_); pijlers(g, (330, 1402, 349, 1418), (331.4, 1463, 345.6, 1476), (406, 1402, 418.4, 1418), (406, 1463, 418.4, 1476)); liggers(g, (303, 1407, 330.4, 1415.6), (348.6, 1407, 406.4, 1415.6), (303, 1465.4, 331.8, 1474.6), (345.2, 1465.4, 406.4, 1474.6))
    tong(g, boog__(1440.5, 26, ST, 5, 90), 2, 303, 409, BAK)
    for x0, x1 in ((334, 344), (409, 418)): tong(g, boog__(1440.5, 23.9, ST, 5, 175), 3, x0, x1, N)


def fig_b(g):
    """Kruisgewelf: de kappen snijden elkaar in de graten; de voorste kap is weggelaten."""
    zet_(g, box(418.4, 1405, 467.4, 1477), 0, Z-1, VLOER_); pijlers(g, (418.6, 1402, 430.4, 1418), (418.6, 1463, 429.6, 1476), (457, 1403, 467.4, 1418), (456, 1463, 467.4, 1476)); liggers(g, (430, 1407, 457.4, 1415.6), (429.2, 1465.4, 456.4, 1474.6)); cx, cy, r = 443.2, 1440.5, 24.4; p = boog__(0, r, ST, 0, 180, 18)
    for x, y in ((x, y) for x in (cx-r, cx+r) for y in (cy-r, cy+r)): zet_(g, box(x-2.2, y-2.2, x+2.2, y+2.2), ST-.3, ST+6.4, N)      # aanzetstenen
    for (u0, h0), (u1, h1) in zip(p, p[1:]):
        a, e = r-abs(u0), r-abs(u1); dakvlak(g, [(cx+u0, h0, cy-r), (cx+u1, h1, cy-r), (cx+u1, h1, cy-r+e), (cx+u0, h0, cy-r+a)], 2, BAK, buiten=BOVEN_)
        for s in (-1, 1): dakvlak(g, [(cx+s*r, h0, cy+u0), (cx+s*r, h1, cy+u1), (cx+s*(r-e), h1, cy+u1), (cx+s*(r-a), h0, cy+u0)], 2, BAK, buiten=BOVEN_)


def fig_c(g):
    """Koepel op hangbogen; de voorste helft van de koepel is weggelaten."""
    cx, cy, r = 676, 1442, 25.4; R = r*math.sqrt(2); zet_(g, box(637, 1403, 711, 1475), 0, Z-1, VLOER_); pijlers(g, (637, 1403, 652, 1418), (699, 1403, 711, 1418), (637, 1466, 711, 1475)); liggers(g, (651.6, 1406.6, 699.4, 1415.6))
    P = lambda f, q: (cx+q*math.cos(f), cy+q*math.sin(f))
    for k in range(4):                                                  # hangbogen: stukken van een bol door de vier hoeken, tot aan de ring
        def op(j, u): z = r*j/6; q = math.sqrt(R*R-z*z); f = math.radians(90*k+45+u*(45-math.degrees(math.acos(min(1, r/q))))); x, y = P(f, q); return x, ST+z, y
        b = (math.cos(math.radians(90*k+45)), .6); dakvlak(g, [op(0, 0), op(2, 1), op(2, -1)], 1.2, BAK, buiten=b)
        for j in range(2, 6):
            for u, w in ((-1, -.33), (-.33, .33), (.33, 1)):
                for d in ((op(j, u), op(j, w), op(j+1, w)), (op(j, u), op(j+1, w), op(j+1, u))):
                    if min(math.dist(d[m], d[m-1]) for m in range(3)) > .2: dakvlak(g, list(d), 1.2, BAK, buiten=b)
    top = ST+r; ring = Point(cx, cy).buffer(r+2.4, 24).difference(Point(cx, cy).buffer(r-.6, 24)); zet_(g, ring, top, top+3, N); T = [math.radians(v) for v in range(0, 91, 15)]; F = [math.radians(180+15*i) for i in range(13)]
    for a, e in zip(F, F[1:]):
        for s, u in zip(T, T[1:]):
            v = [(*P(f, r*math.cos(h)), top+3+r*math.sin(h)) for f, h in ((a, s), (e, s), (e, u), (a, u))][:3 if u > 1.5 else 4]; dakvlak(g, [(x, z, y) for x, y, z in v], 1.6, BAK, buiten=BOVEN_)


def fig_d(g):
    """Kapgewelf: een flauw gewelf dat in beide richtingen gebogen is, tussen vier bogen; de voorste helft is weggelaten."""
    x0, x1, y0, y1 = 720, 771.6, 1417, 1467; zet_(g, box(714, 1403, 783, 1475), 0, Z-1, VLOER_); pijlers(g, (714, 1403, 726, 1418), (769, 1403, 783, 1420), (711, 1466, 783, 1475)); liggers(g, (725.6, 1406.6, 769.4, 1415.6)); n = 12; k = lambda i: 9*(1-(2*i/n-1)**2); X, Y = [x0+(x1-x0)*i/n for i in range(n+1)], [y0+(y1-y0)*i/n for i in range(n+1)]
    for i in range(n):
        for j in range(n//2): dakvlak(g, [(X[a], ST+k(a)+k(e), Y[e]) for a, e in ((i, j), (i+1, j), (i+1, j+1), (i, j+1))], 1.6, BAK, buiten=BOVEN_)
    plat(g, [(X[0], -ST+.4), *[(X[i], -ST-k(i)-.2) for i in range(n+1)], (X[-1], -ST+.4)], 1409, 1416.8, N)
    for a, e in ((x0-6, x0), (x1, x1+6)): tong(g, [(Y[i], ST+k(i)+.6) for i in range(n+1)], 3, a, e, N)


def fig_e(g):
    """Troggewelven tussen de balken, half weggelaten."""
    zet_(g, box(791, 1403, 860, 1478), 0, Z-1, VLOER_); pijlers(g, (787, 1396, 791, 1482), (860, 1398, 864, 1482), (791, 1478, 860, 1482)); Y = (1404, 1429.6, 1454, 1477)
    for y in Y: zet_(g, box(791, y-1.7, 860, y+(1.7 if y < 1470 else .8)), 21, ST+1, HOUT)
    for a, e in zip(Y, Y[1:]):
        a, e = a+1.7, e-1.7; tong(g, [(a+(e-a)*i/8, ST-3+5*(1-(i/4-1)**2)) for i in range(9)], 2, 791, 828, BAK)


# ---- De tekens voor meubels, stal en keuken ----
def fig_f(g): bed_(g, 1004, 1318, 1030, 1377, 'b', 0, 9); [zet_(g, box(x, y, x+2, y+2), 0, 24, HOUT) for x in (1002.6, 1029.4) for y in (1316.6, 1376.4)]


def fig_g(g):
    zet_(g, Polygon([(880, 1398), (948, 1421), (880, 1440)]), 0, .8, VLOER_); wiel = lambda x, r, y: (plat(g, Point(x, -r-.8).buffer(r, 12).difference(Point(x, -r-.8).buffer(r-1.3, 12)), y, y+1.6, HOUT), plat(g, unary_union([LineString([(x-(r-1)*math.cos(a), -r-.8-(r-1)*math.sin(a)), (x+(r-1)*math.cos(a), -r-.8+(r-1)*math.sin(a))]).buffer(.45) for a in (0, .785, 1.571, 2.356)]+[Point(x, -r-.8).buffer(1.4, 6)]), y+.2, y+1.4, HOUT))
    for y in (1405.6, 1430.4): wiel(888, 6.6, y); wiel(908, 5.2, y)
    for x, r in ((888, 6.6), (908, 5.2)): zet_(g, box(x-.7, 1407, x+.7, 1431), r+.1, r+1.5, STAAL)
    zet_(g, box(884, 1410, 913, 1428), 9, 11, HOUT); zet_(g, box(884, 1410, 900, 1428).difference(box(885.4, 1411.4, 899, 1426.6)), 11, 19, 19); zet_(g, box(885.4, 1411.4, 890, 1426.6), 11, 15, HOUT); zet_(g, box(904, 1410, 909, 1428), 11, 16, HOUT); zet_(g, box(913, 1418.4, 944, 1420), 9.4, 10.8, HOUT); zet_(g, box(913.6, 1411, 915, 1427), 9.4, 10.8, HOUT)


def fig_h(g):
    zet_(g, box(881.6, 1452, 936, 1486), 0, .8, N); een_(g, lambda: zet_(g, box(877, 1450, 881.6, 1486), 0, 25, WIT_)); zet_(g, box(877, 1450, 881.6, 1486), 25, 25.5, LEI_); krib = Point(881.6, 1467.6).buffer(6.6, 12).intersection(box(881.6, 1400, 999, 1500)); zet_(g, krib, 7, 9, N); zet_(g, krib.difference(krib.buffer(-1.3)), 9, 13, N)
    for y in (1454.6, 1482.6): zet_(g, box(881.6, y-1, 933, y+1), 10, 12, HOUT); zet_(g, Point(934, y).buffer(1.9, 8), 0, 17, HOUT)


def fig_i(g):
    kuip = Point(960, 1453).buffer(12.4, 24).union(Point(960, 1479).buffer(7, 24)).convex_hull; zet_(g, kuip.buffer(-1.6), .8, 2.4, WIT_); zet_(g, kuip.difference(kuip.buffer(-1.6)), .8, 13, WIT_); zet_(g, kuip.buffer(.8).difference(kuip.buffer(-1.8)), 13, 14, MARMER); zet_(g, kuip.buffer(-1.7), 9, 9.4, GLAS)


def nis(g, *v):
    q = unary_union([box(*k) for k in v]); een_(g, lambda: zet_(g, q, 0, 25, WIT_)); een_(g, lambda: zet_(g, q, 25, 25.5, LEI_))


def fig_k(g):
    nis(g, (980, 1398, 1029, 1403), (1025, 1403, 1029, 1427)); zet_(g, box(986, 1403, 1025, 1423), 0, .8, N); zet_(g, box(990, 1403, 1025, 1419), .8, 11, 18); zet_(g, box(989.4, 1403, 1025, 1419.6), 11, 12, STAAL)
    for x in (1000, 1015): zet_(g, Point(x, 1411).buffer(4.6, 12), 12, 12.4, 18)


def fig_l(g):
    nis(g, (978, 1430.6, 1030, 1435.6), (1026, 1435.6, 1030, 1458)); zet_(g, box(986, 1435.6, 1026, 1455), 0, 10, BAK); zet_(g, box(985.4, 1435.6, 1026, 1455.6), 10, 11.4, N); zet_(g, LineString([(987, 1454), (1025, 1437)]).buffer(.6).intersection(box(985.4, 1435.8, 1025.8, 1455.6)), 11.4, 11.9, 18)


def fig_m(g):
    nis(g, (978, 1460.6, 1031, 1465.6)); zet_(g, box(986, 1465.6, 1027, 1486), 0, 10, BAK); zet_(g, box(985.4, 1465.6, 1027.6, 1486.6), 10, 11.4, N); zet_(g, LineString([(986.6, 1485), (1006.4, 1466.4), (1026.4, 1485)]).buffer(.6).intersection(box(985.4, 1465.8, 1027.6, 1486.6)), 11.4, 11.9, 18)


@blad(B_93, 'Onderdeelen', (-20, 38), 1564, 1)
def _(b, H):
    g = Gevel(b, H, B_93)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9, fig_10, fig_11, fig_12, fig_13, fig_14, fig_15, fig_16, fig_17, fig_18, fig_19, fig_20, fig_21, fig_22, fig_23, fig_24, fig_25, fig_26, fig_27, fig_28, fig_29, fig_30, fig_31, fig_32, fig_33a, fig_33b, fig_34, fig_35, fig_a, fig_b, fig_c, fig_d, fig_e, fig_f, fig_g, fig_h, fig_i, fig_k, fig_l, fig_m): f(g)
