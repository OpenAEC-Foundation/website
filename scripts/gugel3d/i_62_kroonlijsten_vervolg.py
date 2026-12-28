"""Gugel, plaat II.7: kroonlijsten, vervolg. Rijke lijsten met ranken, consolen en beschildering, en hoe ze worden gemaakt: op klossen met rinkellatten of uitgemetseld. De wand staat links,
de lijst is vooraan doorgesneden en loopt langs beide wanden door."""
from shapely.ops import nearest_points
from i_61_kroonlijsten import *

B_62 = '096L'
ROUW = BETON                                                            # het snijvlak van wat Gugel arceert, SNIJ is wat hij zwart maakt


def gearceerd(h, voor, rug, x1=None):
    """Een lijst waarvan de doorsnede is gearceerd: massief tot in de wand."""
    h.voor, h.rug = pad(voor), pad(rug); h.loop([*h.voor, *h.rug], WIT, ROUW, x1)


def fries_(h, naam, vak, top, u, grond, **k):
    """Gegoten ornament op een vlak lid van beide wanden; opzij loopt het tot de doorsnede."""
    h.beide(lambda G, van: gips(G, naam, vak, u-h.a, grond, top, .8, binnen=box(0, 0, van-.5, 9e3), blad_=B_62, **k))


def rij_langs(h, x, stap, doe):
    """Herhaal een los stuk `doe(G, x)` met een vaste steek langs beide wanden; x is het eerste hart, gerekend vanaf de doorsnede."""
    h.beide(lambda G, van: [doe(G, x+stap*i) for i in range(60) if x+stap*(i+.5) < van])


def parels(h, y, u, r, x, stap, L):
    """Een parellijst: L = [(plaats binnen de steek, halve lengte), ...]."""
    rij_langs(h, x, stap, lambda G, m: [bol(G, m+a, y, w, r, r, 0, r, u-h.a, 0, WIT) for a, w in L])


# ---- De lijst die met de perklijst versmelt ----
P_1 = ('476,112 475,118 474,123 465,124 463,121 B430,121,410,130,403,143 403,160 397,160 B396,153,385,153,384,160 378,160 376,156 B350,142,320,131,290,131 B250,131,215,145,204,163 202,168 197,168 B185,178,180,190,180,201 184,202 B185,212,187,217,190,219 179,222 175,222 '
       'B165,228,140,255,131,265 B128,270,135,268,137,283 B134,290,122,290,118,284 114,283 112,290 95,290')


def fig_1(g):
    """Van onderen gezien, zoals Gugel het tekent: de lijst loopt langs de plaat omlaag en is bovenaan schuin afgesneden, zodat het snijvlak recht van voren de doorsnede geeft."""
    p = pad(P_1); U = lambda y: y-290+VOOR; q = groot_(Polygon([(x, -U(y)) for x, y in p]+[(95, -U(95)), (476, -U(95))])); X = rond(q); b = g.H-290+VOOR; z = round(g.H-470, 1); g.zet(WIT, 2, z, round(b, 1), X, 0, 1, 1); g.zet(ROUW, 2, round(b, 2), round(b+.5, 2), X, 1, 1, 1)
    w = rond(box(74, -U(304), 94.8, -U(95))); g.zet(N, 2, z, round(b, 1), w, 0, 1, 1); g.zet(ROUW, 2, round(b, 2), round(b+.5, 2), w, 1, 1, 1); g.vlak(box(74, 304, 94.8, 470), U(304)+.6, .6, ROUW)      # de wand zelf
    c = rond(box(476.2, -U(112), 536, -U(95))); g.zet(WIT, 2, round(g.H-134, 1), round(b, 1), c, 0, 1, 1); g.zet(ROUW, 2, round(b, 2), round(b+.5, 2), c, 1, 1, 1)
    X_, Y_ = zip(*sorted((x, y) for x, y in p if x > 95)); u0 = U(112); x = np.arange(204, 377, .5); y = np.interp(x, X_, Y_); w = np.clip(np.minimum(x-204, 376-x)/8, 0, 1); y = y*(1-w)+nd.gaussian_filter1d(y, 7)*w-112; bod = lambda X, Y: np.where(X < 380, np.interp(X, x, y), np.interp(X, X_, Y_)-112)
    gips(g, '1a', (204, 187, 376, 472), u0, (1, 2, 3, 4, 5, 7, 9, 10, 11, 16, 17, 23, 26, 30, 46, 53, 55, 68), top=5, basis=1, binnen=box(204, 187, 376, 472).difference(box(335, 455, 376, 472)), bodem=bod, blad_=B_62, cel=.7); gips(g, '1b', (405, 246, 462.6, 470), u0, (1, 2, 3, 19, 22, 23, 28, 30, 48), top=3.6, basis=.8, bodem=bod, blad_=B_62)
    for y in (276, 317, 358.6, 400.6, 441.6):                            # de bladlijst: een glad blad tussen gegroefde stukken
        a, b_ = max(y-17, 292), y+17; v = Polygon([(138, a), *[(166+11*math.sin(t), (a+b_)/2-(b_-a)/2*math.cos(t)) for t in (math.pi*i/14 for i in range(15))], (138, b_)]); w = Bouw(); w.X = 9e3; G = Gevel(w, g.H); G.vlak(v, 3, 3.4, WIT); G.vlak(v.buffer(-3), 4.6, 2, WIT)
        for d in (17.6, 20.6, 23.6): d+y < 469 and G.vlak(box(138, y+d-.7, 168, y+d+.7), 2, 2.6, WIT)
        y+20.6 < 466 and bol(G, 164, y+20.6, 2.6, 2.6, 2.6, 0, 2, 2, 0, WIT)
        g.b.d += [{'g': [los_kopie(e)], 'm': [1, 0, 0, 0, .98, 1, 0, round(-U(258)-.98*138, 2), 0, 0, 1, 0]} for e in w.d]
    for i in range(16): bol(g, 469.6, 272+12.6*i, 5.4, 5.4, 5.4, 0, 5, U(124), 0, WIT)


# ---- Op klossen met rinkellatten ----
def tegen_(q, R):
    """Laat een lat tot tegen de klos komen."""
    q = Polygon(pad(q)); a, b = nearest_points(q, R); d = a.distance(b); return q if d < .01 else unary_union([q, translate(q, (b.x-a.x)*(1+.3/d), (b.y-a.y)*(1+.3/d))]).convex_hull


def betimmerd(h, klos, latten, voor, rug, x1=None, band=None, plaatsen=(0, 74, 148)):
    """Een lijst van pleister op rinkellatten: de latten lopen met de lijst mee, de klossen steken op afstand uit de muur."""
    h.voor = pad(voor); L = [tegen_(q, LineString(pad(rug))) for q in latten]; h.loop(Polygon([*h.voor, *pad(rug)]).buffer(0).difference(unary_union(L).buffer(.15, join_style=2)), WIT, SNIJ, x1); [h.loop(q, HOUT, KOPS, x1) for q in L]; k = Polygon(pad(klos)).buffer(-.3, join_style=2)
    for d in plaatsen: h.g.vlak(k, VOOR-1-d, 16, HOUT)
    if band: a, b, y0, y1 = band; q = box(a, y0, b, y1); h.g.vlak(q, VOOR, VOOR+h.c-a, WIT); h.g.vlak(q, VOOR+.6, .6, SNIJ)


def fig_2(g):
    h = Hoek(g, 792, 545, 121.7, 240); h.voor = []; h.loop('545,122 762,122 762,128 690,128.5 B640,132,603,145,603,165 B603,190,660,216,722,219.5 760,219.5 760,225.6 745,225.6 740,229.6 545,231.4', WIT, ROUW); q = box(762, 122, 792, 128); g.vlak(q, VOOR, VOOR+h.c-762, WIT); g.vlak(q, VOOR+.6, .6, ROUW)
    s = lambda a, b, c, d, n, w=3.3: [' '.join(f'{x:.1f},{y:.1f}' for x, y in LineString([(a+(c-a)*(i+.06)/n, b+(d-b)*(i+.06)/n), (a+(c-a)*(i+.94)/n, b+(d-b)*(i+.94)/n)]).buffer(w, cap_style=2).exterior.coords[:-1]) for i in range(n)]
    betimmerd(h, '545,232 741,230 709,268 700,282 700,304 605,306 547,392 545,392', [*s(556, 391, 609, 314, 3), *s(616, 311.6, 700, 311.6, 3), *s(705.4, 304, 705.4, 285, 1), *s(712, 276, 745, 234, 2)],
        '760,226 774,226 772,234 768,242 757,242 B749,249,745,262,738,265.6 731,265.6 731,267 733,267.4 ^-4.6:733,276.6 729,278 729,280 B721,282,718,287,718,295 718,328.6 709,328.6 B708,324,704,321.6,701,321.6 701,320 635,320 635,324.6 B627,326,624,331,622,338.6 612,339 B605,340,603,346,603,352.6 '
        '598,353 B597,370,578,380,574,391.6 545,391.6', '545,392 547,392 605,306.3 700,304.3 700,282 709,268 741,230.4 745,226', plaatsen=(0, 80, 160))
    h.loop('545,392 574,392 573,400.6 568,401 568,404.6 571,405.6 B575,410,571,416,569,419 565,420 B566,426,560,430,559,430 553,430 553,435.4 555,436 ^-5:555,445.6 553,446 553,449 555,449.6 B561,452,561,457,556,459.4 553,460 553,479 545,479', x0=718)
    h.loop('545,483 553,483 553,495.6 584,504 B582,509,581,519,575,519.4 574,520 574,535 565,535.4 B563,546,556,550,555.4,559 553,560 553,584 545,584', x0=718); h.kamer(584, [(792, 545, 122, 392), (718, 545, 390, 584)])


def fig_3(g):
    h = Hoek(g, 1021, 807, 120.7, 212); betimmerd(h, '807,126 972,122 958,150 888,151 807,238', ['820,228 838,209 852,212 827,243', '859,181 881,164 893,168 866,199', '917,152 943,152 950,168 909,168', '958,150 972,128 986,130 966,164'],
        '1008,121 1008,133 1003,133 999,136 1001,138.6 1003,139 ^-4.4:1003,149 998,149.4 B993,155,992,163,982,166.4 977,166.6 977,171 B970,173,968,182,970,190.6 955,190.6 955,185 904,185 904,192 B893,193,887,200,885,208 875,208 B874,218,870,222,858,226 B845,232,844,240,844,250 836,250.4 836,256.4 '
        '832,258.6 833,259.6 ^-4:833,271.6 824,272 822,268 822,349.5 807,349.5', '807,238 888,151 958,150 972,122 973,121', None, (1008, 1026, 121, 133), (0, 70)); h.kamer(349.5)


def fig_4(g):
    h = Hoek(g, 1020, 739, 396.7, 254); betimmerd(h, '739,400 955,398 936,421 804,422 741,508 739,508', ['751,500 764,482 780,483 757,514', '783,452 797,436 812,439 790,470', '840,423 862,423 870,439 832,439', '894,423 915,423 923,439 886,439', '938,421 951,402 967,405 943,432'],
        '982,397 982,408 978,409 976,412 978,416 B977,425,970,428,962,431 962,434 956,434.6 955,438.6 957,440 B958,448,947,448,944,452 B941,458,941,462,941,468 920,468 B920,461,915,458.6,909,458.6 908,450 825,450 825,459 B813,461,810,468,809,474.6 801,474.6 798,479 803,483 B803,492,796,493,795,497 '
        'B780,497,772,505,770,527 765,527 765,534 758,534.6 758,538 760,538.6 ^-4.6:760,549 756,549 B749,549,749,555.6,754,555.6 754,591 739,591', '739,509 804,422.4 936,421.4 955,398 956,397', None, (982, 1020, 397, 408), (0, 78, 156))
    h.loop('739,597 753,597 753,614 778,618 B778,624,772,626,770,627 B764,628,764,636,763,643 760,644.6 760,648 762,649 ^-4:762,658 757,658 754,656 754,693 739,694'); h.kamer(694)


# ---- Lijsten met een fries ----
def fig_5(g):
    h = Hoek(g, 243, 95, 477.7, 136); r = '110,701 110,776 113,777 B114,785,117,789,123,790'
    gearceerd(h, '168,478 B178,487,195,494,220,496 220,510 200,510 191,533 191,580 187,580 B186,575,177,573,175,580 171,580 B170,590,165,596,155,597 154,597 154,602 B144,603,141,610,141,617 138,617 138,632 135,633 135,635 139,636 B139,643,126,646,126,658 123,658 123,681 B116,683,114,690,113,700 '+r+' 123,819 B126,820,126,829,123,830 116,830 116,855 95,855', '95,478')
    h.beide(lambda G, van: [G.vlak(box(100, 681, 150, 790.4), 28-h.a, 20, WIT), G.vlak(box(150, 683, van, 792).difference(box(153, 686, 400, 789)), 29.4-h.a, 16, WIT), G.vlak(box(166, 701, van, 775.6), 20-h.a, 8, WIT)] if van > 166 else [G.vlak(box(100, 681, 150, 790.4), 28-h.a, 20, WIT)])
    schuin_(h, '5a', (205.4, 516.8, 224.6, 534.8), 19.2, 3, B_62); parels(h, 542, 97, 4.8, 206.4, 19.2, [(0, 6), (9.4, 1.6)]); h.kamer(855); bol(g, 118, 740, 8, 5, 5, 0, 6, VOOR-60, 0, WIT)


def fig_6(g):
    h = Hoek(g, 445, 252, 477.7, 154); K = '296,572 292,578 B290,588,275,586,274,594 270,595'
    boven = '404,478 404,497 392,497 392,505 B388,510,385,512,377,513 376,521 B375,525,374,527,373,528 369,528 369,543 366,544 366,546 B364,553,360,555,355,556 355,559 350,560 350,580 343,580 B343,575,338,572,335,572 '+K+' 270,606 262,608 262,648'
    gearceerd(h, boven, '252,648 252,478'); h.loop('262,648 262,660 252,660 252,648', WIT, ROUW, 424)              # daaronder tot aan de lijst van Fig. 7
    onder = pad('262,660 270,661 270,675 300,676 299,690 B297,698,290,700,284,702 281,702 B280,708,278,715,277,717 277,735 270,735 270,790 252,790 252,660'); P = Polygon(onder).buffer(0)
    for a, b, x in ((660, 676, 346), (676, 690, 334), (690, 716.6, 312), (716.6, 735, 288), (735, 790, 284)): h.loop(P.intersection(box(0, a, 9e3, b)), WIT, ROUW, x)
    q = box(404, 478, 445, 497); g.vlak(q, VOOR, VOOR+h.c-404, WIT); g.vlak(q, VOOR+.6, .6, ROUW)
    vul = lambda G, a, b: G.vlak(box(a, 604, b, 648), 18-h.a, 10, WIT); h.beide(lambda G, van: [vul(G, 260, 306)]+([vul(G, 415, van), G.vlak(box(306, 606, 415, 661).difference(box(311, 611, 410, 656)).difference(box(343, 647.6, 420, 662)), 14-h.a, 6, WIT)] if van > 420 else []))
    S = pad('343,580 341,587 B335,590,330,590,329,594 326,594 B328,602,327,608,322,614 B314,630,289,636,288,655 B288,661,294,662,296,664 296,675 270,675 270,580'); kr = pad('343,580 341,587 B335,590,330,590,329,594 270,594 270,580')                    # de staande console, met een kroonlijstje dat eromheen gaat
    g.vlak(Polygon(S), VOOR-4, 34, WIT); g.vlak(Polygon(kr), VOOR-3.4, 35.2, WIT); m = [(round(h.k*(x-h.c), 2), round(g.H-y, 2)) for x, y in S]; g.zet(WIT, 1, 426, 445, rij_(m), 0, 0, 0)
    for a, u, y0, y1 in ((410, 72, 580.3, 584), (413, 69, 584, 588), (420, 61, 588, 594)): g.vlak(box(a, y0, 445, y1), 18+u-h.a, u, WIT)
    h.kamer(790, [(445, 252, 478, 648), (424, 252, 640, 662), (346, 252, 660, 676), (334, 252, 675, 690), (312, 252, 689, 717), (284, 252, 716, 790)])


# ---- De lijst uit het Palazzo Vecchio te Mantua ----
def fig_7(g):
    h = Hoek(g, 600, 65, 648.7, 408); zak = '146,851 144,856 140,858 B136,866,133,869,130,871 115,871'
    h.lijst('460,661 455,663 452,667 446,669.6 B445,684,436,687,431,688 424,688 422,680 B418,677,410,680,405,676 370,676 370,683 347,699 345,700 344,717 333,717 318,731 316,735 306,737 306,810 330,810.6 B325,818,318,820,315,826 313,828 313,857 307,857 307,870 292,870 292,867 B285,858,284,855,280,853 280,851 '+zak+
        ' 115,882 B112,889,107,888,105,890 104,897 100,897 100,972 B104,980,110,980,115,982 115,997.7 65,997.7', '65,997 89,997 89,885 100,881 102,858 122,858 130,840 290,839 290,741 302,738 302,728 316,722 320,706 336,700 337,690 348,686 349,668 427,664 427,649.3 460,649.3')
    V = h.voor; h.voor = pad('125,998 125,1006 102,1026 102,1030 86,1031 86,1062 65,1062'); h.loop([*h.voor, *pad('65,1048 71,1042 72,1018 89,1012 89,998')], x0=518); h.x0 = 518
    schuin_(h, '7s', (223.2, 1005.6, 242.9, 1026.6), 19.7, 2.6, B_62); rij_langs(h, 111, 20, lambda G, m: G.vlak(box(m-7.3, 1031, m+7.3, 1049), 37-h.a, 17, WIT)); h.voor, h.x0 = V, 600                  # schubben en tanden
    q = box(460, 649.3, 621, 661); g.vlak(q, VOOR, VOOR+h.c-460, WIT); g.vlak(q, VOOR+.6, .6, SNIJ); r = Polygon(pad('545,661.3 548,663 551,668 560,671 B563,676,565,680,568,684 586,684 B589,680,591,676,594,672 601,668 604,661.3')); g.vlak(r, VOOR, 12, WIT); g.vlak(r, VOOR+.6, .6, SNIJ)
    z = g.H-722; g.zet(WIT, 6, 577, -VOOR+6, rij_([(0, z), (2, z), (3, z+6), (8, z+8), (8.4, z+10), (4, z+14), (7, z+26), (12, z+34), (13, z+38), (11, z+41), (0, z+41)]))                                              # de hangende knop onder de rib
    schuin_(h, '7o', (377.4, 683.6, 392.2, 699.6), 14.8, 3, B_62); schuin_(h, '7e', (363.6, 718.8, 386.2, 730.8), 22.6, 3, B_62); schuin_(h, '7l', (343, 811.4, 357.4, 826), 14.4, 2.6, B_62)
    rij_langs(h, 349, 5.9, lambda G, m: G.vlak(Polygon([(m-1.9, 714.4), (m-1.9, 705), (m-1, 703.6), (m+1, 703.6), (m+1.9, 705), (m+1.9, 714.4)]), 281.4-h.a, 2, WIT)); parels(h, 854, 248.4, 2.7, 316.4, 7.4, [(0, 2.7)])
    fries_(h, '7f', (307, 743, 552, 808.5), 5, 241, (1, 2, 3, 4, 5, 6, 7, 12, 17, 20, 30, 31, 76, 89), cel=.55)
    S = Polygon(pad('115,885.3 130,886 262,886 B275,887,281,897,279,907 B276,917,262,919,254,911 B240,912,224,933,212,950 B200,970,180,988,158,988.4 140,986 131,991 115,991')); K = Polygon(pad('115,870.3 294,870.3 B291,877,286,880,280,881 280,885.3 115,885.3'))     # de consolen onder het overstek
    D = VOOR-2; g.vlak(S, D, 54, WIT); g.vlak(K, D+1.4, 82, WIT); gips(g, '7c', (128, 884, 284, 993), D, top=3.4, basis=.8, binnen=S.buffer(-.4), blad_=B_62, cel=.6)
    P = lambda q: rij_((h.k*(x-h.c), g.H-y) for x, y in q.exterior.coords[:-1]); g.zet(WIT, 1, 360, 414, P(S), 0, 0, 0); g.zet(WIT, 1, 346, 428, P(K), 0, 0, 0);
    y = np.arange(904, 984); B = np.array([S.intersection(box(100, v-.05, 400, v+.05)).bounds[2]-65 for v in y]); s = (B[-1]-B[0])/79; R = B-B[0]-s*(y-904); r = B[0]+R.min(); w = Bouw(); w.X = 9e3                       # het acanthusblad volgt de voorkant van de console
    gips(Gevel(w, g.H), '7b', (359, 906, 415, 989), top=4, basis=.8, binnen=box(360.4, 906, 413.6, 983), bodem=lambda X, Y: np.interp(Y, y, R-R.min()), blad_=B_62, cel=.6); g.b.d += [{'g': [los_kopie(e)], 'm': [1, 0, 0, 0, 0, 1, round(s, 5), round(h.a-r-s*(g.H-904), 2), 0, 0, 1, 0]} for e in w.d]
    for a, b in ((184, 331), (443, 600)):                                # de vakken tussen de consolen
        q = box(a, 883, b, 982); g.vlak(q.difference(box(a+10, 893, b-10+(50 if b > 500 else 0), 972)), 53-h.a, 3.4, WIT)
    w = Bouw(); w.X = 9e3; V = Gevel(w, g.H); v = (457, 896, 601, 970); G_ = (1, 2, 3, 4, 5, 7, 8); gips(g, '7g', v, 50.2-h.a, G_, 4, .8, cel=.6, blad_=B_62); gips(V, '7g', v, 50.2-h.a, G_, 4, .8, cel=.6, blad_=B_62, binnen=box(457, 896, 515, 970))
    g.b.d += [{'g': [los_kopie(e)], 'm': [s, 0, 0, d, 0, 1, 0, 0, 0, 0, 1, 0]} for e in w.d for s, d in ((1, -258), (-1, 772))]                                       # links zit hetzelfde vak, half achter de console
    g.vlak(box(80, 1062.3, 104, 1066), VOOR-3, 26, WIT); g.vlak(box(66, 1066, 96, 1072), VOOR-4, 24, WIT); bol(g, 91, 1079, 8, 8, 8, 0, 5, VOOR-6, 0, WIT); g.vlak(box(66, 1072, 86, 1084), VOOR-6, 20, WIT); g.krul(91, 1079, 8, VOOR-3, 3, 1, 90, WIT)              # de pilaster met zijn kapiteel
    g.vlak(box(66, 1084, 79, 1104), VOOR-7, 18, WIT); g.vlak(box(66, 1104, 83, 1109), VOOR-5, 22, WIT); g.vlak(box(66, 1109, 78, 1131), VOOR-7, 18, WIT); g.vlak(box(427.4, 641.6, 600, 648.7), VOOR-.3, VOOR+h.a+7, WIT); g.vlak(box(58, 868, 64.7, 1131), VOOR-.3, VOOR+h.a+7, N); g.vlak(box(58, 868, 600, 997), -h.a-.3, 7, N); g.vlak(box(58, 996.8, 518, 1062), -h.a-.3, 7, N)


# ---- Beschilderde lijsten ----
def verf_plaat(h, naam, vak, mat, y0=None, y1=None, dik=.5, fout=.2):
    """Beschildering waarvan de lijnen uit de plaat zijn nagetrokken."""
    verf_(h, unary_union(lijnwerk(B_62, naam, vak, .5, .5, 0., .05, .35)), mat, y0 or vak[1], y1 or vak[3], dik, fout)


def fig_8(g):
    h = Hoek(g, 845.4, 630, 711.7, 118); gearceerd(h, '735,712 735,727 B680,733,648,752,648,780 B648,795,655,797,665,797 723,799 720,806 B713,808,711,812,711,825 707,825 706,832 698,832 698,875 669,870 668,875 B668,885,662,890,657,897 655,908 650,908 650,912 646,912 646,994 630,994', '630,712')
    q = box(735, 712, 845.4, 727); g.vlak(q, VOOR, VOOR+h.c-735, WIT); g.vlak(q, VOOR+.6, .6, ROUW)
    verf_plaat(h, '8p', (723, 754, 780, 797), RO, 755, 796.6); verf_plaat(h, '8l', (654, 875.5, 850, 907.6), BL); [band_(h, a, b, m) for a, b, m in ((806.4, 808.6, RO), (908.4, 911.6, RO), (961, 964, BL), (972, 975, RO))]
    boog = lambda x: Polygon([(x-4.4, 824.6), (x-4.4, 812), (x-2.6, 809.6), (x+2.6, 809.6), (x+4.4, 812), (x+4.4, 824.6), (x+2.2, 824.6), (x+2.2, 813), (x-2.2, 813), (x-2.2, 824.6)]); verf_(h, unary_union([boog(723.6+13.4*i) for i in range(10)]), BL, 809.6, 824.6)
    kr = lambda r0, r1: Point(751, 854).buffer(r1).difference(Point(751, 854).buffer(r0)); F = unary_union([kr(9, 10.6), kr(14, 15.6), kr(20, 21.6).intersection(box(700, 839, 800, 869)), *[box(a, y, b, y+1.4) for a, b in ((703, 736), (766, 850)) for y in (838, 867)], box(703, 838, 704.4, 868.4)])
    M = unary_union(lijnwerk(B_62, '8m', (652, 914.6, 846, 958.6), .5, .5, 0., .05, .35)); vlak = lambda Q, y0, y1, u, mat: h.beide(lambda G, van: [G.vlak(p, u+.5-h.a, .8, mat) for p in delen(Q.intersection(box(600, y0, van, y1))) if p.area > .8]); vlak(F, 836, 870, 68, RO); vlak(M, 914, 959, 16, BL); h.kamer(994)


def fig_9(g):
    h = Hoek(g, 1018, 853, 711.7, 110); gearceerd(h, '950,712 950,727 B905,733,865,760,865,780 B865,790,875,792,885,793 928,799 925,806 B918,807,914,815,913,823 911,824 911,832 905,832 905,861 893,859 890,862 B894,868,894,875,889,880 B880,886,877,892,875,898 873,901 871,911 863,912 863,996 853,996', '853,712')
    q = box(950, 712, 1018, 727); g.vlak(q, VOOR, VOOR+h.c-950, WIT); g.vlak(q, VOOR+.6, .6, ROUW); verf_plaat(h, '9a', (912, 805, 1019, 823), BL); verf_plaat(h, '9l', (874, 861, 1019, 898), BL); band_(h, 896.6, 899, RO)
    for y0, y1, x, a, b in ((824.4, 831.4, 938, 30.2, 8), (901, 910.4, 910.4, 30.4, 9)):                                 # witte parels op een rode band
        ei = lambda m, w: Polygon([(m+w*math.cos(t), (y0+y1)/2+(y1-y0)*.36*math.sin(t)) for t in (math.pi*i/12 for i in range(24))]); verf_(h, box(850, y0, 1018, y1).difference(unary_union([ei(x+a*i, b) for i in range(-2, 5)]+[ei(x+a*(i+.5)+s, 1.9) for i in range(-2, 5) for s in (-2.6, 2.6)])), RO, y0, y1)
    h.kamer(996)


# ---- Uitgemetselde lijsten ----
def metselwerk(h, lagen_, y1, lengte=70):
    """De lagen steen achter het pleister: (y0, y1, kop boven, kop onder); ze steken naar boven steeds verder uit."""
    g = h.g; e = h.a+7
    for i, (a, b, p, q) in enumerate(lagen_):
        v = Polygon([(h.xw, a), (p-.3, a), (q-.3, b), (h.xw, b)]); d = -VOOR-(lengte/2 if i % 2 else 0)
        while d < e: s, t = max(d, -VOOR), min(d+lengte-2, e); t-s > 3 and g.vlak(v, -s, t-s, BAK); d += lengte
        if i+1 < len(lagen_): n = lagen_[i+1]; r = min(q, n[2])-.4; g.vlak(box(h.xw, b, r, n[0]), VOOR-1, e+VOOR-1, MORTEL)


def fig_10(g):
    h = Hoek(g, 769, 552, 1002.7, 151); h.lijst('700,1003 700,1011 B665,1015,640,1030,638,1043 B640,1050,643,1051,650,1052 648,1060 646,1063 B638,1065,634,1070,633,1077 628,1077 628,1120 620,1121 B610,1116,598,1117,586,1117 579,1142 579,1145 582,1147 582,1155 578,1156 578,1183 565,1183 561,1200 560,1206 563,1211 '
        '559,1216 559,1251 552,1251', '552,1179 571,1179 571,1109.4 620,1109.4 620,1041 650,1010 650,1003', (700, 1003, 1011)); metselwerk(h, [(1010, 1041, 649, 620), (1045, 1073.6, 620, 620), (1078, 1106.6, 620, 620), (1111, 1141.6, 571, 571), (1146, 1177, 571, 571)], 1251)
    schuin_(h, '10a', (628.6, 1122.2, 663.4, 1143.6), 34.8, 3.6, B_62); schuin_(h, '10b', (603.4, 1187.8, 630.4, 1200.4), 27, 2.4, B_62); parels(h, 1086, 76, 4.4, 638, 43.4, [(0, 4), (11, 4), (27.4, 9.6)]); h.kamer(1251)


def fig_11(g):
    h = Hoek(g, 1017, 814, 1003.7, 140); h.lijst('945,1004 945,1014 850,1014 B820,1018,820,1055,846,1056 941,1067 938,1075 930,1082 930,1087 B920,1092,915,1105,910,1112 902,1114 902,1118 909,1120 908,1126 898,1128 892,1145 886,1147 886,1166 870,1163 870,1169 877,1170 B876,1180,862,1183,861,1187 861,1192 840,1192 '
        'B837,1210,825,1225,823,1236 820,1237 820,1252 814,1252', '814,1217.4 822,1217.4 837,1181 850,1180 867,1146 880,1145 886,1110 900,1109 919,1071 814,1071 814,1004', (945, 1004, 1014)); metselwerk(h, [(1072, 1107, 918, 901), (1112, 1143, 885, 880), (1148, 1178, 866, 850), (1183, 1216, 836, 822)], 1252)
    schuin_(h, '11a', (941, 1128.4, 963.7, 1145), 22.7, 2.8, B_62); schuin_(h, '11b', (920.4, 1193, 942.7, 1227), 22.3, 3.4, B_62); parels(h, 1232.6, 9.6, 3.8, 833, 10.5, [(0, 3.8)]); h.kamer(1252)


# ---- Casa Taberna te Milaan ----
def fig_12(g):
    h = Hoek(g, 520, 88, 1124.7, 208); gearceerd(h, '284,1125 284,1160 283,1166 B280,1174,272,1174,270,1174 262,1180 261,1185 261,1202 B200,1206,130,1250,115,1311 125,1312.4 122,1316 B120,1325,115,1330,113,1336 112,1337 112,1405 B118,1402,130,1408,126,1418 125,1430 112,1430 112,1470 88,1470', '88,1125')
    q = box(284, 1125, 520, 1160); g.vlak(q, VOOR, VOOR+h.c-284, WIT); g.vlak(q, VOOR+.6, .6, ROUW); r = lambda x, a, b, y=1311: Polygon([(x-a, y), *[(x-a*math.cos(t), y-b*math.sin(t)) for t in (math.pi*i/28 for i in range(29))], (x+a, y)])
    verf_(h, unary_union([r(x, 56, 74) for x in (180, 328, 477)]), GE, 1236, 1310.8, .3, .02); verf_plaat(h, '12p', (114, 1203, 507, 1311), LOOD, 1206, 1310, .8, .04); verf_plaat(h, '12o', (262, 1189.6, 427, 1201), RO, 1190, 1200.6)
    parels(h, 1179.6, 170, 3.4, 272, 9.9, [(0, 3.4)]); fries_(h, '12f', (154, 1338, 456, 1403), 4.4, 24, (3, 4, 5, 8, 9, 10, 11, 13, 16, 18, 25, 31, 39, 45, 46, 56), cel=.6); schuin_(h, '12b', (135.6, 1313, 157, 1335.6), 21.4, 2.4, B_62)
    F = lambda a, d, u: g.vlak(box(a, 1430+d, 605-a, 1505).difference(box(a+5, 1435+d, 600-a, 1506)), u-h.a, u, WIT)                      # de omlijsting van de deur eronder
    g.vlak(box(165, 1430.3, 440, 1505).difference(box(206, 1470, 399, 1506)), 30-h.a, 6, WIT); [F(a, d, u) for a, d, u in ((165, .3, 36), (178, 11, 34), (190, 23, 32))]; g.vlak(box(206, 1470, 399, 1505), 26-h.a, 2, HOUT); g.vlak(box(152, 1408, 455, 1430), 42-h.a, 18, WIT); g.vlak(box(146, 1404.6, 461, 1410), 45-h.a, 21, WIT)
    h.loop(box(88, 1470, 112, 1505), N, ROUW); h.kamer(1505)


# ---- De schoorsteenpenant ----
def fig_13(g):
    q = [(547, 1276), (613, 1276), (613, 1291), (676, 1291), (676, 1276), (743, 1276), (743, 1487), (547, 1487)]; plafond(g, q, 6, 22)
    langs_60(g, [(613, 1276.2), (547, 1276.2), (547, 1487), (743, 1487), (743, 1276.2), (676, 1276.2)], '0,0 0,20 2,20 2,17 5,17 B7,17,8,14,8,12 13,9 15,9 15,6 19,6 19,3 20.6,3 20.6,0', 0, WIT, 0, 5)
    langs_60(g, [(676, 1276.2), (676, 1291), (613, 1291), (613, 1276.2)], '0,0 0,20 2,20 2,17 4,17 B5,16,5.6,14,5.6,12 6.4,9 8,9 8,0', 0, WIT, 0, 5); langs_60(g, [(585, 1314), (585, 1450), (703, 1450), (703, 1314)], '0,0 0,2.4 2.4,3.6 3,5 6,5 7,3 9,3 9,0', 0, WIT, 1, 5)


def fig_14(g):
    h = Hoek(g, 1017, 766, 1292.7, 280); o = '821,1397 821,1406 813,1406 B812,1420,806,1425,800,1432 B790,1440,791,1445,790,1449 776,1450 776,1461 767,1462 770,1464 B776,1467,776,1475,771,1479 768,1480 771,1484 771,1500 766,1500'
    v = Polygon(pad('766,1293 854,1293 858,1300 858,1312 856,1316 843,1316 B838,1322,838,1330,836,1334 832,1335 838,1340 837,1346 828,1348 831,1350 831,1396 '+o)).buffer(0); g.vlak(v, VOOR, 34, WIT); g.vlak(v, VOOR+.6, .6, ROUW)                                       # voor de penant is de lijst verminderd
    w = Polygon(pad('998,1296 1000,1306 995,1319 983,1318 B975,1322,972,1332,970,1337 971,1343 970,1350 961,1351 961,1368 941,1368 941,1357 861,1357 861,1366 852,1366 B852,1385,843,1394,832,1397 '+o+' 766,1392 830,1392 B836,1375,842,1355,852,1347 950,1347 958,1330 968,1318 986,1304 987,1296')).buffer(0)
    for p in delen(w):
        P = [(x, g.H-y) for x, y in p.exterior.coords[:-1]]; g.zet(WIT, 0, -VOOR+36, round(h.c, 2), rij_(P), 0, -1, 0); g.zet(ROUW, 0, -VOOR+35.4, -VOOR+36, rij_(P), 0, 0, 0); g.zet(WIT, 1, round(h.c, 2), h.x0, rij_((h.c-x, z) for x, z in P), -1, 0, 0)
    h.kamer(1500)


@blad(B_62, 'Kroonlijsten, vervolg', (-20, -14), 1570)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9, fig_10, fig_11, fig_12, fig_13, fig_14): f(g)
