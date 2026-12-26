"""Gugel, plaat IV.40: afsluithekken, poorten en barrieres. Parkpoorten met schoren en draaiwerk, een draaihek, twee hekken van staande latten en twee kleine poorten."""
from i_156_veranda import *
from i_167_open_verandas import latten, liggers, metselblok, sier_rechts, spiegel_167, ster, voor_achter
from i_177_schuttingen import blok_177, paalkop, ruit

B_178 = '212L'


def plaat_178(g, v, u0, u1=1.4, mat=STAAL): hout_150(g, v, u0+.05, u0+u1, mat)     # beslag of een dun stuk op een voorvlak


def band_(g, x0, x1, y, h, u, links=1, rechts=1):
    """Een ijzeren strop op een regel, met een lelievormige punt aan de vrije einden."""
    k = h/2; v = [box(x0, y-k, x1, y+k)]
    for aan, x, t in ((links, x0, -1), (rechts, x1, 1)):
        if aan: v += [Polygon([(x-t*.1, y-k*.6), (x+t*h*.5, y-k*1.5), (x+t*h*1.6, y), (x+t*h*.5, y+k*1.5), (x-t*.1, y+k*.6)]).buffer(0)]
    plaat_178(g, unary_union(v), u); [g.knop(x0+(x1-x0)*(i+.5)/4, y, h*.2, [(0, 0), (.2, h*.1), (h*.2, h*.16)], u+1.4, STAAL, .3) for i in range(4)]


def kromme(P, n=6):
    """Een vloeiende lijn door de punten P."""
    Q = [P[0], *P, P[-1]]; uit = []
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for i in range(n): t = i/n; uit.append(tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(3*b[k]-a[k]-3*c[k]+d[k])*t**3) for k in (0, 1)))
    return [*uit, P[-1]]


def bol_178(y, r, tot, n=8):
    """Het profiel van een gedraaide bol om (as, y) met straal r, tot de hoek `tot` in graden vanaf de top."""
    return [(r*math.sin(math.radians(tot*i/n)), y-r*math.cos(math.radians(tot*i/n))) for i in range(n+1)]


def draad(P, b): return LineString(kromme(P)).buffer(b/2, cap_style=2, quad_segs=3)


# ---- Fig. 1: dubbele poort met kwartcirkelschoren ----
M1 = 556.8


def vleugel_1(g):
    """De linkervleugel van de poort, tussen de draaistijl en het hart."""
    x0, x1 = 279.6, 528.4; L = [306, 337, 368, 439.4, 470.4, 501.4]; T = [221, 258, 277, 290, 290, 290]; O = [290.6, 321.6, 352.6, 383.4, 424.6, 455, 486.4, 517]; c = 404.4
    kop = Polygon([(252, 629), (252, 163), *[(266-14*math.cos(t), 163-14*math.sin(t)) for t in (i*math.pi/12 for i in range(1, 12))], (280, 163), (279, 170), (275.4, 176), (273, 182), (274, 188), (279.4, 192.4), (279.4, 629)]); hout_150(g, kop.difference(unary_union([rondje(264.6, 165.6, 3.4), Polygon([(262, 167), (267, 167), (268.4, 178), (273, 188), (266, 182), (262.4, 174)]).buffer(0)])), -13, 13); g.vlak((248, 629.2, 284, 637), 17, 17)
    for y0, y1 in ((313, 330.4), (354, 372)): hout_150(g, box(x0, y0, x1, y1-3), -9, 9); stang(g, x0, x1, [(-7, y1-2.95), (7, y1-2.95), (7, y1), (-7, y1)])
    for y0, y1 in ((520, 534), (594, 611)):
        for a, e in ((x0, c-8.3), (c+8.3, x1)): voor_achter(g, lambda q: lat_150(q, y0, y1, a, e, .02, 9, 3, [(a+14, e-14)], 3, 'l', 1))
    kantstijl(g, c, 16.4, [(372.1, 0), (384, 0), (387, 3), (508, 3), (511, 0), (537, 0), (540, 3), (584, 3), (587, 0), (624, 0)]); hout_150(g, box(x1+.05, 306, x1+3, 626), -9, 9)
    hout_150(g, Polygon(spie([(c-7, 294), (c-7, 303), (c-9, 306), (c-9, 312.9)], c)), -7, 7); gedraaid(g, c, 0, [(0, 257.6), (3, 259), (7, 264), (9, 270), (9, 273), (12.4, 274), (12.4, 277), (10, 282), (6, 285), (5, 286), (5, 290), (7, 292), (7, 294)], mat=HOUT)
    for x, t in zip(L, T):
        hout_150(g, unary_union([rondje(x, t+4.6, 4.8, 8), box(x-2.6, t+8, x+2.6, t+11), box(x-4.4, t+10.6, x+4.4, 312.9)]), -3, 3); hout_150(g, box(x-4, 330.5, x+4, 353.9), -1, 4)
        hout_150(g, box(x-4.2, 372.1, x+4.2, 519.9), -3, 3); hout_150(g, box(x-4.2, 534.1, x+4.2, 593.9), -1, 3)
    hout_150(g, box(c-7, 330.5, c+7, 353.9), -1, 6); hout_150(g, box(x0, 330.5, x1, 353.9).difference(unary_union([rondje(x, 342.6, 8, 10) for x in O])), -4, -1.05)
    ring = rondje(c, 503, 138, 30).difference(rondje(c, 503, 123.6, 30)).intersection(box(x0, 372.1, x1, 503)); [hout_150(g, d, 3.05, 8.4, heel=1) for k in (box(0, 0, c-8.3, 999), box(c+8.3, 0, 999, 999)) for d in delen(ring.intersection(k))]
    hout_150(g, Polygon([*kromme([(279.6, 208), (286, 216), (300, 243), (328, 276), (364, 297), (396.8, 304.4)]), (396.8, 312.9), *kromme([(352, 312.9), (328, 298), (300, 272), (279.6, 243)])]).buffer(0), 3.05, 8.4, heel=1)
    schot = unary_union([rondje(c, 508, 29.6, 16).intersection(box(0, 0, 999, 508)), box(c-29.6, 508, c+29.6, 519.9), box(x0, 504, x1, 519.9).difference(unary_union([rondje(x, 504, 8.6, 10) for x in O if abs(x-c) > 30]))]); hout_150(g, schot, -6, -3.05)
    for i in range(6): hout_150(g, box(x0, 534.1+10*i, x1, 543.9+10*i), -4, -1.05)
    hout_150(g, unary_union([box(x0, 611.05, x1, 614)]+[rondje(x, 611.05, 11.4, 10) for x in O]).intersection(box(x0, 611.05, x1, 900)), -4, -1.05); a = math.atan2(107, 106); hout_150(g, LineString([(281, 374), (281+160*math.cos(a), 374+160*math.sin(a))]).buffer(1.5, cap_style=2), 8.45, 10, STAAL, heel=1)
    plaat_178(g, unary_union([box(259, 288, 271, 598), Polygon([(259, 288), (256, 282), (260, 276), (265, 268), (270, 276), (274, 282), (271, 288)]), Polygon([(259, 598), (255, 604), (260, 610), (265, 618), (270, 610), (275, 604), (271, 598)])]), 13)
    plaat_178(g, box(248, 316.4, 258.9, 330.4), 13); plaat_178(g, box(271.1, 316.4, 279.5, 330.4), 13); band_(g, x0+.1, 408, 323.4, 11, 9, 0, 1); [g.knop(265, y, 2.6, [(0, 0), (.4, 1), (2.6, 1.8)], 14.4, STAAL, .3) for y in range(300, 600, 24)]


def fig_1(g):
    spiegel_167(g, M1, vleugel_1); c = M1; kantstijl(g, c, 50, [(269.9, 0), (280, 0), (286, 6), (600, 6), (606, 0), (633, 0)]); blokring(g, c, 50, [(.4, 248), (6.4, 250), (6.4, 267), (.4, 270)]); blok_177(g, c, 50, 204, 249)
    voor_achter(g, lambda q: hout_150(q, Polygon([(c-16, 209), (c, 197), (c+16, 209), (c+16, 252), (c+12, 260), (c-12, 260), (c-16, 252)]), 31.5, 34)); voor_achter(g, lambda q: hout_150(q, Polygon([(c-16, 209), (c, 197), (c+16, 209), (c+16, 249), (c-16, 249)]), 25.05, 31.4))
    for t in (1, -1):
        f = lambda d, h: (c+t*d, 178+.565*d+h); hout_150(g, Polygon([f(0, 0), f(64, 0), f(64, 8), f(0, 8)]), -40, 40, heel=1); hout_150(g, Polygon([f(0, 8.1), f(54, 8.1), f(54, 17), f(46, 19), f(0, 16)]), 34.1, 39, heel=1); hout_150(g, Polygon([f(0, 8.1), f(54, 8.1), f(54, 17), f(46, 19), f(0, 16)]), -39, -34.1, heel=1)
        hout_150(g, Polygon([(c+t*25.1, 209), (c+t*36, 209), (c+t*34, 214), (c+t*29, 216), (c+t*28, 221), (c+t*25.1, 221)]), -20, 20)
    for u in (1, -1):                                                   # gekruiste windveren aan de voorkant en de achterkant
        a, e = sorted((u*40.1, u*44)); hout_150(g, Polygon([(c-30, 168), (c-15, 159.4), (c+66, 205.6), (c+66, 214)]), a, e, heel=1); k = Polygon([(c+30, 168), (c+15, 159.4), (c-66, 205.6), (c-66, 214)]).difference(Polygon([(c-30, 167.8), (c-15, 159.2), (c+66, 205.4), (c+66, 214.2)])); [hout_150(g, d, a, e, heel=1) for d in delen(k)]
    lelie = unary_union([Polygon(spie([(c, 122.6), (c-4, 125), (c-7.6, 131), (c-6, 137), (c-4, 142), (c-4, 150), (c-8.4, 154), (c-8.4, 165), (c-3, 172)], c)), *[rondje(c+t*10.6, 143, 5.4, 8).difference(rondje(c+t*13, 143.6, 2.2)) for t in (1, -1)], box(c-7, 146, c+7, 150)]); hout_150(g, lelie, -4, 4)
    plaat_178(g, box(571, 436, 581, 466), 25); g.knop(576, 450, 2.6, [(0, 0), (0, 5), (1, 6), (2.6, 6)], 26.4, STAAL, .4); hout_150(g, box(574.6, 449, 600, 452), 32.5, 34.5, STAAL)


# ---- Fig. 2: hoofdpoort van een stadspark ----
M2, S2 = 558.2, [373 + 18.5*i for i in range(9)]


def stijl_2(g):
    """Een poortstijl: vierkant onder, gedraaid in het midden, met een blok en korbelen onder de ligger, een schoor en een voet."""
    c = 319.5; kantstijl(g, c, 25, [(850, 0), (866, 0), (870, 4), (984, 4), (988, 0), (1008, 0), (1012, 4), (1080, 4), (1084, 0), (1100, 0)]); blokring(g, c, 25, [(.3, 1088), (2.4, 1091), (2.4, 1099.9)])
    blokring(g, c, 22, [(-1, 826), (0, 829), (4, 836), (7.6, 838.6), (7.6, 841), (5, 842), (5, 845), (3, 848), (1.4, 850)]); om_54(g, c, 0, (0, 90, 180, 270), lambda q: [hout_150(q, box(c-13.4+5.4*i, 842.2, c-10.6+5.4*i, 845), 16.05, 17.6) for i in range(5)])
    gedraaid(g, c, 0, [(9, 747.9), (9.4, 750), (7, 752), (6.6, 757), (9, 759), (9, 761), (7, 763), (8, 778), (10, 790), (13, 793), (13, 796), (10.4, 798), (9.6, 806), (6.4, 811), (6.4, 813), (9.4, 815), (9.4, 818), (6, 820), (6, 822), (10, 824), (10, 826)], mat=HOUT)
    blok_177(g, c, 21, 701.1, 744); blokring(g, c, 21, [(-.4, 743.9), (1.6, 745), (0, 747), (-3, 748)]); om_54(g, c, 0, (0, 90, 180, 270), lambda q: (raamlijst(q, (c-8, 704, c+8, 741), [(0, 1.6), (1.4, 1.6), (2.4, .4)], 10.5), hout_150(q, unary_union([ruit(c, 722.4, 4, 14), ruit(c, 722.4, 5, 4)]), 10.55, 11.8)))
    for t in (1, -1): hout_150(g, Polygon([(c+t*10.6, 701.1), *[(c+t*x, y) for x, y in kromme([(46, 701.1), (30, 706), (19, 716), (13, 728), (10.6, 738)])]]).buffer(0), -4, 4)
    hout_150(g, Polygon([(254, 1099.9), (266, 1099.9), (306.9, 1018), (306.9, 1000)]), -5, 5, heel=1); hout_150(g, box(245, 1100.05, 337, 1109), -9, 9); hout_150(g, box(c-9, 1100.05, c+9, 1109), 9.05, 40); hout_150(g, box(c-9, 1100.05, c+9, 1109), -40, -9.05)


def vleugel_2(g):
    """De linkervleugel: draaiwerk boven, planken met gebogen kruisen en een schild beneden, met ijzeren gehengen."""
    a, e = 358.05, 536.95
    for x0, x1 in ((339, 358), (537, 555.6)):
        c = (x0+x1)/2; h = (x1-x0)/2; hout_150(g, Polygon(spie([(x0, 919), (x0, 1092), (x0+3, 1098), (x0+5, 1100), (x0+3, 1106), (x0+3, 1109)], c)), -7, 7); gedraaid(g, c, 0, [(0, 895), (3, 897), (5, 901), (6.4, 902.4), (6.4, 904), (3.4, 905), (5.4, 909), (6.4, 912), (6.4, 914), (3.4, 916), (h-1.6, 917.6), (h-1.6, 919)], mat=HOUT)
    voor_achter(g, lambda q: lat_150(q, 931, 942, a, e, .02, 7, 2.4, [(a+8, e-8)], 2.4, 'lr', 1)); voor_achter(g, lambda q: lat_150(q, 991, 1006, a, e, .02, 7, 2.4, [(a+8, e-8)], 2.4, 'lr', 1)); voor_achter(g, lambda q: lat_150(q, 1078, 1095, a, e, .02, 7, 2.4, [(a+8, e-8)], 2.4, 'lr', 1))
    for c in S2:
        gedraaid(g, c, 0, [(0, 911), (1.6, 914), (1, 916), (2.4, 919), (1.4, 921), (3.4, 923.4), (1.4, 925), (3, 927.4), (3.6, 930.9)], mat=HOUT)
        gedraaid(g, c, 0, [(5, 942.1), (4.4, 944), (2, 946), (1.8, 948), (3, 950), (4.4, 960), (4.6, 963), (3, 967), (1.8, 969), (3.4, 970.4), (1.8, 971.4), (5, 973), (3, 975), (2.8, 984), (5, 986), (5, 990.9)], mat=HOUT)
    n = 18; b = (e-a)/n; m, my = 447.5, 1042.
    for i in range(n): hout_150(g, box(a+i*b+.1, 1006.1, a+(i+1)*b-.1, 1077.9), -2, 2)
    for x in (405, 480): hout_150(g, box(x, 1006.1, x+10, 1077.9), 2.05, 5.6); [g.knop(x+5, y, 1.5, [(0, 0), (.3, .5), (1.5, .8)], 5.6, NOTEN, .3) for y in (1037, 1047)]
    for c in (381.6, 513.4):
        S = [draad([(c+t*20.6, 1006.1), (c+t*15, 1022), (c+t*5, 1036), (c-t*5, 1048), (c-t*15, 1062), (c-t*20.6, 1077.9)], 8) for t in (1, -1)]; neus = [rondje(c+t*q, y, 3) for t in (1, -1) for q, y in ((8, 1022), (8, 1062))]
        hout_150(g, unary_union([*S, *neus]).intersection(box(c-23.4, 1006.1, c+23.4, 1077.9)).buffer(.2).buffer(-.2), 2.05, 5.6); g.knop(c, my, 1.6, [(0, 0), (.3, .6), (1.6, 1)], 5.6, NOTEN, .3)
    v = box(415.05, 1006.1, 479.95, 1077.9); gat = unary_union([rondje(m, my, 27.6, 14)]+[rondje(m+x*24, my+y*26, 9, 6) for x in (-1, 1) for y in (-1, 1)]).difference(unary_union([Polygon([(m+dx*40-dy*7, my+dy*44-dx*7), (m+dx*21-dy*4, my+dy*21-dx*4), (m+dx*21+dy*4, my+dy*21+dx*4), (m+dx*40+dy*7, my+dy*44+dx*7)]) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]))
    hout_150(g, v.difference(gat).difference(unary_union([rondje(m+dx*29, my+dy*30, 2.6) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))])), 2.05, 4.6); g.knop(m, my, 17.4, [(0, 0), (0, 3), (1, 4), (3, 4), (4, 2.4), (6, 2.6), (12, 4.4), (17.4, 5)], 2.05, HOUT, .5)
    for y, x1 in ((936.6, 372), (998, 446), (1086, 446)): band_(g, 338, x1, y, 6.4, 7, 0, 1); band_(g, 520, 554, y, 6.4, 7, 1, 0); hout_150(g, box(331, y-3, 337.9, y+3), 5, 8.4, STAAL)
    for y in (998, 1086): plaat_178(g, ruit(412, y, 5, 8), 8.4); plaat_178(g, ruit(484, y, 4, 7), 7)


def fig_2(g):
    spiegel_167(g, M2, lambda q: (stijl_2(q), vleugel_2(q))); v = [(192.6, 684), (194, 689), (198, 692), (195, 696), (199, 699), (204, 698.4), (208, 701)]; hout_150(g, Polygon([*v, *[(2*M2-x, y) for x, y in v[::-1]]]), -6, 6); liggers(g, [M2+39.6*i for i in range(-9, 10)], 8, 674.6, 683.9, -30, 30)
    plaat_178(g, unary_union([box(M2-1.8, 940, M2+1.8, 1080), *[ruit(M2, y, 5, 9) for y in (946, 975, 1022, 1062)]]), 7.05)


# ---- Fig. 3: draaihek ----
def fig_3(g):
    k = .3725; b1 = lambda x: 1098+k*(x-155); b2 = lambda x: 1392-.3405*(x-155); balk = lambda f, x0, x1, d: Polygon([(x0, f(x0)-d), (x1, f(x1)-d), (x1, f(x1)+d), (x0, f(x0)+d)]); x0, x1 = 153.1, 964.9; S1 = balk(b1, x0, x1, 11); S2_ = balk(b2, x0, 575, 11)
    voor_achter(g, lambda q: (lat_150(q, 1238, 1261, x0, x1, .02, 5, 2, None, 2, 'l', 1), lat_150(q, 1400, 1427, x0, x1, .02, 5, 2, None, 2, 'l', 1)))
    for v in (S1, S2_.difference(balk(b1, 0, 999, 11.05)).intersection(box(0, 1245, 999, 9e3))): [hout_150(g, d, 5.05, 13, heel=1) for d in delen(v) if d.area > 60]
    for a, e, t in ((166, 234, 1), (485, 413, -1), (629, 706, 1), (955, 880, -1)):
        hout_150(g, Polygon([(a-9, 1399.9), (a+9, 1399.9), (e+9, 1261.1), (e-9, 1261.1)]), -3, 4.4, heel=1); hout_150(g, Polygon([(e+t*9.5, 1261.1), (e+t*31, 1261.1), (e+t*31, 1264), (e+t*22, 1267), (e+t*16, 1272), (e+t*14, 1278), (e+t*8, 1278), (e+t*6.6, 1274), (e+t*3.2, 1272)]).buffer(0).difference(Polygon([(a-9, 1399.9), (a+9, 1399.9), (e+9, 1261.1), (e-9, 1261.1)]).buffer(.05)), -2, 3.4)
    for c in (505.6, 608.6):
        for u0, u1 in ((13.05, 20), (-12, -5.05)): hout_150(g, Polygon(spie([(c-11.6, 1212.1), (c-11.6, 1428), (c-11.6, 1431), (c, 1446)], c)), u0, u1)
        for h, y0, y1, u0, u1 in ((11.6, 1180, 1212, -12, 20), (9.6, 1172.05, 1179.95, -9, 17), (8, 1137, 1172, -6, 14)): hout_150(g, box(c-h, y0, c+h, y1), u0, u1)
        plaat_178(g, unary_union([box(c-3.4, 1380, c+3.4, 1410), rondje(c, 1378, 5), box(c-30, 1409, c+30, 1418), rondje(c-31, 1413.5, 5.6), rondje(c+31, 1413.5, 5.6), Polygon([(c-4, 1417), (c+4, 1417), (c, 1427)])]), 20)
    hout_150(g, box(486, 1141.6, c-103-8.05, 1145.4), 2, 6, STAAL); hout_150(g, box(c+8.05, 1141.6, 628, 1145.4), 2, 6, STAAL); hout_150(g, box(513.7, 1141.6, 600.5, 1145.4), 2, 6, STAAL)
    for x, t in ((486, -1), (628, 1)): hout_150(g, Polygon([(x, 1139), (x+t*4, 1138.4), (x+t*9, 1143.5), (x+t*4, 1148.6), (x, 1148)]), 1, 7, STAAL)
    bord = Polygon([(518, 1145.6), (595, 1145.6), (595, 1189), (586, 1197), *[(556.5+x, 1190+6*(x/30)**2) for x in range(28, -29, -4)], (527, 1197), (518, 1189)]); hout_150(g, bord, 2.4, 5.6); raam_178(g, bord, 5.6)
    # de draaistijl met zijn ijzeren schoenen en de vaste palen
    c = 140.; kantstijl(g, c, 26, [(1090, 0), (1112, 0), (1116, 4), (1226, 4), (1230, 0), (1266, 0), (1270, 4), (1380, 4), (1384, 0), (1424, 0)]); omring(g, c, 26, 0, [(-9, 1044), (-4, 1050), (0, 1058), (1.6, 1066), (1.6, 1092), (3, 1094), (3, 1097), (.2, 1098)], STAAL, diep=12.9); gedraaid(g, c, 0, [(0, 1004), (3, 1006), (4, 1010), (4, 1022), (6, 1023), (6, 1036), (4, 1038), (4, 1044.4)], mat=STAAL)
    omring(g, c, 26, 0, [(.2, 1412), (2, 1414), (2, 1424), (4, 1430), (4, 1440), (0, 1448), (-6, 1454), (-8, 1458)], STAAL, diep=12.9); gedraaid(g, c, 0, [(5, 1456), (8, 1460), (9, 1466), (6, 1468), (6, 1473)], mat=STAAL); g.vlak((118, 1473.1, 170, 1480), 20, 20)
    hout_150(g, box(92, 985, 116, 1478), -13, 13); hout_150(g, box(116.05, 1026, 133.8, 1035), -4, 4, STAAL); g.knop(104, 1030, 7, [(0, 0), (.6, 2), (3, 3.4), (7, 4)], 13, STAAL, .4)
    c = 975.; kantstijl(g, c, 20, [(1183, 0), (1216, 0), (1220, 3), (1380, 3), (1384, 0), (1450, 0)]); paalkop(g, c, [(0, 1170), (10, 1183)]); hout_150(g, box(991, 1186, 1012, 1478), -13, 13); hout_150(g, box(985.05, 1232, 990.95, 1242), -3, 3, STAAL); hout_150(g, box(985.05, 1284, 990.95, 1292), -3, 3, STAAL); band_(g, 968, 1008, 1237, 7, 13.05, 1, 1)
    hoek = lambda f, x, l: rotate(box(x, f(x)-3.4, x+l, f(x)+3.4).union(rondje(x+(l if l > 0 else 0), f(x), 5.4)), math.degrees(math.atan(f(1)-f(0))), (x, f(x)))
    for f, x, l in ((b1, 156, 82), (b1, 880, 82), (b1, 470, 24.4), (b2, 470, 22)): plaat_178(g, hoek(f, x, l).intersection(box(x0, 0, x1, 9e3)), 13)
    band_(g, x0+.2, 214, 1249.6, 7.4, 5, 0, 1); hout_150(g, box(118, 1245.6, 126.9, 1253.6), -3, 3, STAAL)


def raam_178(g, v, u):
    """Een smal lijstje langs de rand van een bord."""
    hout_150(g, v.difference(v.buffer(-3, join_style=2)), u+.05, u+1.4)


# ---- Fig. 4: hek van staande latten met ballen ----
def fig_4(g):
    x0, x1, c, s = 72., 203., 217.4, 28.8; A = [82.6+s*i for i in range(5)]; B = [a+s/2 for a in A[:4]]; X = box(x0, 0, x1, 999)
    stang(g, x0, x1, dubbel([(5, 290), (8, 291), (8, 294), (6, 296), (6, 299), (7.4, 300.6), (7.4, 303), (4.6, 306), (4.6, 310)]))
    for a in A: hout_150(g, box(a-4.4, 268, a+4.4, 289.9), -4, 4); hout_150(g, box(a-4.4, 310.1, a+4.4, 489.9).intersection(X), -4, 4); gedraaid(g, a, 0, [*bol_178(253, 5, 150), (2.4, 258.2), (6.6, 259.4), (6.6, 261.6), (3.6, 263), (3.6, 268)], mat=HOUT)
    for l in [A[0]-s, *A[:4]]:
        p, r, m = l+4.45, l+s-4.45, l+s/2; hout_150(g, Polygon([(p, 289.9), (p, 275), (p+4, 270), (m, 279), (r-4, 270), (r, 275), (r, 289.9)]).difference(Polygon([(m-4.4, 287.4), (m, 282.6), (m+4.4, 287.4)])).intersection(X), -1.6, 1.6)
        hout_150(g, Polygon([(p, 310.1), (r, 310.1), (r, 346), (r-2.4, 350), (r-4, 345), (r-3, 340), (r-3, 334), (m+4, 328), (m, 325), (m-4, 328), (p+3, 334), (p+3, 340), (p+4, 345), (p+2.4, 350), (p, 346)]).difference(ster(m, 317, 4.6, 2, 4)).intersection(X), -1.6, 1.6)
    for b in [B[0]-s, *B]:
        lat = Polygon([(b-4, 366), (b-6, 364), (b-4, 361), (b, 354.4), (b+4, 361), (b+6, 364), (b+4, 366), (b+4, 472), (b+6, 475), (b+4, 477), (b, 482.6), (b-4, 477), (b-6, 475), (b-4, 472)]).intersection(X)
        if lat.area > 40: hout_150(g, lat, -4, 4)
    R = sorted([a+t for a in A for t in (-4.45, 4.45)]+[b+t for b in B for t in (-4.05, 4.05)])
    for y0, y1 in ((367, 376), (463.6, 470)):
        for p, r in [(x0, R[0]), *zip(R[1::2], R[2::2])]: hout_150(g, box(p, y0, r, y1), -2.4, 2.4)
    for y0, y1 in ((490, 504.6), (504.8, 519.6)): hout_150(g, box(x0+4, y0, 199, y1), -5, 5)
    kantstijl(g, c, 28, [(303, 0), (324, 0), (328, 4), (470, 4), (474, 0), (492, 0)]); blokring(g, c, 28, [(-1, 289.6), (0, 291), (4, 294), (4, 298), (2, 300), (.4, 304)]); blokring(g, c, 28, [(.3, 488), (4.6, 494), (4.6, 519.6)]); g.vlak((196, 519.7, 243, 523), 23, 23)
    gedraaid(g, c, 0, [*bol_178(222.6, 10.4, 146), (6, 231.6), (13, 232.6), (13, 234), (9.6, 238), (8.4, 244), (9, 246), (12, 247), (12, 249), (9, 250.4), (9, 262), (13.4, 264.4), (13.4, 268), (11, 272), (8.6, 276), (8.6, 280), (12.6, 283), (12.6, 289.6)], mat=HOUT)


# ---- Fig. 5: hek met sterren en zeshoeken ----
def fig_5(g):
    c, x1, s = 898., 1042., 29.7; V = [917.6, 947.2, 976.9, 1006.6, 1036.3]; C = [v+s/2 for v in V[:-1]]; X = box(914.1, 0, x1, 999)
    stang(g, c+16, x1, dubbel([(7, 250), (9, 252), (9, 255), (6, 257), (6, 261), (4.6, 264.6)])); T = unary_union([Polygon(spie([(a, 222), (a-4, 228), (a-9, 230), (a-8, 235), (a-10.6, 238), (a-10.6, 249.9)], a)) for a in C]+[Polygon(spie([(a, 236.6), (a-3, 240), (a-5.4, 241), (a-5.4, 249.9)], a)) for a in V]).buffer(.05); hout_150(g, T.intersection(X), -2, 2)
    for i, v in enumerate(V):
        if i % 2 == 0: hout_150(g, box(max(v-3.8, 914.1), 264.7, v+3.8, 487.9), -4, 4); continue
        hout_150(g, Polygon([(v-3.8, 264.7), (v+3.8, 264.7), (v+3.8, 358), (v+5, 361), (v+3.8, 364), (v, 371), (v-3.8, 364), (v-5, 361), (v-3.8, 358)]), -4, 4); hout_150(g, Polygon([(v, 376), (v+3.8, 383), (v+5, 386), (v+3.8, 389), (v+3.8, 487.9), (v-3.8, 487.9), (v-3.8, 389), (v-5, 386), (v-3.8, 383)]), -4, 4)
    for m, l, r in zip(C, V, V[1:]):
        p, q = l+3.85, r-3.85; hout_150(g, box(p, 264.7, q, 288.4).difference(ster(m, 276.4, 10, 6.6, 4).union(rotate(ster(m, 276.4, 10, 6.6, 4), 45, (m, 276.4)))), -1.6, 1.6); hout_150(g, box(p, 463.6, q, 487.9).difference(ster(m, 475.6, 10, 6.6, 4).union(rotate(ster(m, 475.6, 10, 6.6, 4), 45, (m, 475.6)))), -1.6, 1.6)
        hout_150(g, box(p, 288.5, q, 294), -3, 3); hout_150(g, box(p, 457.6, q, 463.5), -3, 3)
        for y, t in ((294.1, 1), (457.5, -1)): hout_150(g, Polygon([(p, y), (q, y), (q, y+t*14), (q-3, y+t*10), (q-6, y+t*10), (m+4, y+t*6), (m, y+t*2.4), (m-4, y+t*6), (p+6, y+t*10), (p+3, y+t*10), (p, y+t*14)]), -1.6, 1.6)
    for i in (1, 3):
        for t in (1, -1):
            a, e = V[i]+t*3.85, V[i+t]-t*3.85
            for y0, y1 in ((343, 364), (404, 383)): hout_150(g, Polygon([(a, y0-5), (e, y1-5), (e, y1+5), (a, y0+5)]), -3, 3, heel=1)
            hout_150(g, Polygon([(e, 369.2), (e-t*5, 366), (e-t*5, 381), (e, 377.8)]), -1.6, 1.6)
    for y0, y1 in ((490.1, 504), (504.2, 517.6)): hout_150(g, box(c+20.1, y0, x1, y1), -5, 5)
    stang(g, c+16, x1, dubbel([(4, 487.95), (6.4, 488.6), (6.4, 490)])); kantstijl(g, c, 32, [(264, 0), (276, 0), (280, 4), (474, 4), (478, 0), (488, 0)]); blokring(g, c, 32, [(-1, 248), (4.4, 250), (4.4, 256), (2, 259), (.4, 264.6)]); blokring(g, c, 32, [(.3, 486), (4, 488), (4, 517.6)]); g.vlak((870, 517.7, 924, 521), 26, 26)
    blok_177(g, c, 28, 233, 248.4); blokring(g, c, 28, [(-1, 232), (1.6, 234), (1.6, 237), (.2, 239)]); blokring(g, c, 28, [(.2, 242), (1.6, 243), (1.6, 246), (.2, 247.6)]); hout_150(g, Polygon(spie([(c, 196), (c-19, 214.6), (c-19, 220), (c-16, 224), (c-15, 230), (c-11, 232.9)], c)).difference(vierpas_v(c, 205, 5)), -15, 15)
    for t in (1, -1): hout_150(g, Polygon([(c, 190), (c+t*28, 217), (c+t*25, 221), (c, 197)]), -19, 19, heel=1)
    hout_150(g, unary_union([Polygon(spie([(c, 176), (c-2, 180), (c-1.6, 185), (c-3, 193)], c)), rondje(c-3.8, 187.6, 2.8), rondje(c+3.8, 187.6, 2.8)]), -2, 2)


# ---- Fig. 6: poortje met latwerk ----
M6 = 174.6


def ruitwerk(g, vak, stap=8.6): latten(g, vak, stap, 1.7, 1., .05, 1., 2); latten(g, vak, stap, 1.7, -1., -1., -.05, 2)


def helft_6(g):
    """De linkerhelft: hoofdstijl met kroontje, deurvleugel, en het lagere zijvak met zijn stijl."""
    c = 121.; kantstijl(g, c, 8, [(778, 0), (802, 0), (804, 1.2), (900, 1.2), (902, 0), (922, 0)]); blokring(g, c, 8, [(10, 764), (10, 767), (7, 769), (6, 773), (3, 776), (1.6, 781), (.2, 786)]); g.zet(HOUT, 2, round(g.H-764, 2), round(g.H-760.6, 2), [c-13, -13, c+13, 13])
    for x in (-11, 11):
        for u in (-11, 11): g.zet(HOUT, 2, round(g.H-760.55, 2), round(g.H-750, 2), [round(v, 2) for v in (c+x-1.8, u-1.8, c+x+1.8, u+1.8)])
    om_54(g, c, 0, (0, 90, 180, 270), lambda q: hout_150(q, Polygon(spie([(c, 750), (c-4, 755), (c-5, 760.5)], c)), 10, 11.6)); hout_150(g, Polygon(spie([(c-12.6, 933), (c-12, 926), (c-8, 922.1)], c)), -10, 10, N)
    d = box(125.05, 803, 174.5, 921.9); raam = box(131, 808, 168, 862).difference(box(131, 808, 139, 816).difference(rondje(139, 816, 8, 8))); paneel = box(131, 879, 167, 915); hout_150(g, d.difference(raam).difference(paneel), -3, 3); ruitwerk(g, (131, 808, 168, 862))
    for i in range(5): hout_150(g, box(131+7.2*i+.08, 879, 138.2+7.2*i-.08, 915), -1.4, 1.4)
    stang(g, 125.1, 174.5, [(3.05, 865.6), (4.6, 866.6), (4.6, 868.6), (3.4, 870), (4.6, 871), (4.6, 873), (3.05, 874)]); hout_150(g, box(125.1, 922, 174.5, 933), -4, 4)
    s = box(81.05, 836.05, 116.95, 921.9); r2 = box(87, 842, 111, 862); hout_150(g, s.difference(r2).difference(box(87, 879, 111, 915)), -2.6, 2.6); ruitwerk(g, (87, 842, 111, 862), 7.4); [hout_150(g, box(87+8*i+.08, 879, 95+8*i-.08, 915), -1.2, 1.2) for i in range(3)]
    stang(g, 74, 116.95, dubbel([(3, 826), (5, 827), (5, 830), (3.4, 832), (4, 834), (3, 836)])); stang(g, 81.05, 116.95, [(2.65, 865.6), (4, 866.6), (4, 868.6), (3, 870), (4, 871), (4, 873), (2.65, 874)]); hout_150(g, box(70, 922.1, 108.3, 933), -4, 4)
    hout_150(g, box(75, 836.05, 81, 922), -3, 3); hout_150(g, unary_union([box(75, 812, 81, 825.95), Polygon([(70, 806), (78, 796), (86, 806), (83, 811), (73, 811)]), rondje(78, 794.6, 2.6)]).difference(rondje(78, 805.6, 1.6)), -3, 3)
    krul = unary_union([draad([(82, 823), (87, 815.6), (92, 818), (98, 820), (103, 815), (105, 808), (111, 804), (116.9, 803)], 3), box(81.05, 823, 116.95, 825.95), rondje(107.4, 813, 5.4, 8).difference(rondje(107.8, 813.4, 2.8)), rondje(90, 820, 3).difference(rondje(90, 820, 1.2)), draad([(107, 818), (111, 822), (116.9, 823)], 2.6), box(114.4, 803, 116.95, 825)]); hout_150(g, krul.intersection(box(81.05, 0, 116.95, 999)), -1.6, 1.6)


def fig_6(g):
    m = M6; spiegel_167(g, m, helft_6); stang(g, 112, 2*m-112, dubbel([(5, 789), (7.6, 790), (7.6, 793), (5.4, 795), (6.4, 797), (6.4, 799), (4.4, 800.4), (4.4, 802.9)]))
    half = [draad([(127, 787), (131, 780), (137, 777), (143, 778), (147, 784), (152, 786)], 2.8), rondje(139.6, 782.6, 4.2, 8).difference(rondje(140, 782.6, 1.9)), draad([(148, 786), (151, 778), (155, 771), (161, 772), (166, 778)], 2.8), rondje(157.6, 777.6, 4, 8).difference(rondje(157.6, 777.8, 1.8)), draad([(160, 786), (166, 780), (165, 771), (168, 765), (m+.1, 763.4)], 3), draad([(166, 780), (170, 784), (m+.1, 785)], 2.6), box(124, 785.6, m+.05, 788.9), rondje(170, 773, 4, 8).difference(rondje(170, 773, 2)).union(box(168, 776, m+.05, 779))]
    v = unary_union(half); v = v.union(scale(v, -1, 1, origin=(m, 0))).buffer(.05); hout_150(g, v, -1.8, 1.8); hout_150(g, box(m-.9, 803, m+.9, 921.9), 3.05, 4.4); g.vlak((68, 933.1, 2*m-68, 937), 13, 13)


# ---- Fig. 7: poort tussen gemetselde pijlers ----
def pijler_7(g, x0, x1, vol=1):
    metselblok(g, x0, x1, -13, 13, 764, 930, 16.6, 60, N); [g.zet(N, 2, round(g.H-y1, 2), round(g.H-y0, 2), [round(v, 2) for v in (x0-a, -13-a, x1+a*vol, 13+a)]) for a, y0, y1 in ((3, 760, 763.95), (6, 755, 759.95), (8, 750, 754.95))]; h = 8
    P = [(x0-h, -21), (x1+h*vol, -21), (x1+h*vol, 21), (x0-h, 21)]; t = ((x0+x1)/2 if vol else x1, 0)
    for i in range(4): a, b = P[i], P[(i+1) % 4]; dakvlak(g, [(a[0], -a[1], 749.9), (b[0], -b[1], 749.9), (t[0], 0, 744.6)], 1.2, N) if abs(a[0]-b[0])+abs(a[1]-b[1]) > .1 and not (not vol and a[0] == b[0] == x1) else None


def vleugel_7(g, a, e, wand):
    """Een vleugel: regels, kruisen boven en onder, een schoor in het midden en dunne spijltjes; `wand` is de stijl van het loopdeurtje."""
    R = [(785, 790.6), (825.6, 830.6), (884, 889.6), (922, 930)]; [hout_150(g, box(a, y0, e, y1), -4, 4) for y0, y1 in R]; l = a if wand is None else wand+4.05; m = 1 if wand is None else -1
    if wand is not None: hout_150(g, box(wand, 830.7, wand+4, 921.9), -4, 4)
    for y0, y1, x0 in ((790.7, 825.5, a), (889.7, 921.9, l)):
        S = [Polygon([(x0, y0), (x0+5, y0), (e, y1-3.4), (e, y1), (e-5, y1), (x0, y0+3.4)]), Polygon([(e, y0), (e-5, y0), (x0, y1-3.4), (x0, y1), (x0+5, y1), (e, y0+3.4)])]; hout_150(g, S[0], 1.6, 4, heel=1); [hout_150(g, d, 1.6, 4, heel=1) for d in delen(S[1].difference(S[0].buffer(.05)))]
    p, q = (l, e) if m > 0 else (e, l); hout_150(g, Polygon([(p, 830.7), (p+m*5, 830.7), (q, 879), (q, 883.9), (q-m*5, 883.9), (p, 835.6)]), 1.6, 4, heel=1); n = round((e-a)/4.9)
    for i in range(n):
        x = a+(e-a)*(i+.5)/n
        if wand is not None and abs(x-wand-2) < 3.4: continue
        for y0, y1 in ((790.7, 825.5), (830.7, 883.9), (889.7, 921.9)): K = [y0+4, y1-4]+([856.8] if y1-y0 > 40 else []); gedraaid(g, x, -.4, sum(([(1, y-2), (1.8, y), (1, y+2)] for y in sorted(K)), [(1, y0)])+[(1, y1)], mat=HOUT)


def fig_7(g):
    pijler_7(g, 871, 895); pijler_7(g, 1026, 1042, 0)
    for x0, x1, y in ((895.2, 899.6, 780), (1021.4, 1025.8, 780)): hout_150(g, Polygon([(x0, y+4), (x0+(3 if x0 < 950 else 1.4), y), (x1, y+4), (x1, 930), (x0, 930)]), -5, 5)
    vleugel_7(g, 899.7, 953.4, 919); vleugel_7(g, 966.6, 1021.3, None); hout_150(g, Polygon([(953.5, 930), (953.5, 785), (956, 779), (959.9, 776), (959.9, 930)]), -5, 5); hout_150(g, Polygon([(966.5, 930), (966.5, 785), (964, 779), (960.1, 776), (960.1, 930)]), -5, 5); hout_150(g, box(958.4, 790, 961.6, 926), 5.05, 7)
    metselblok(g, 860, 870.8, -8, 8, 830, 930, 16.6, 60, N); g.vlak((859, 826, 870.8, 829.9), 10, 10); g.vlak((859, 930.1, 1042, 934), 17, 17)


@blad(B_178, 'Hekken en poorten', (-26, 8), 1574)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7): f(g)
