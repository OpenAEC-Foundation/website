"""Gugel, plaat III.3: onderdeelen en beginselen. Twee trappenhuizen in doorsnede en plattegrond, twintig bordessen, terrassen en buitentrappen, en zes plattegronden
die laten zien hoe een gebouw op een net van vierkanten wordt ingedeeld. De plattegronden zijn van boven gezien en op borsthoogte doorgesneden; vloeren en treden liggen
op hun eigen hoogte. Die hoogten staan niet op de plaat: een trede is ongeveer een millimeter hoog genomen, zodat elke trap te volgen is."""
from i_96_doorsneden import *
from plan import *
from shapely.ops import substring

B_95 = '129L'


# ---- Bordessen en buitentrappen ----
def spiegel_95(q, as_): return affinity.scale(vlak_(q), -1, 1, origin=(as_, 0))


def beide_95(as_, *L):
    """De vakken en hun spiegelbeeld om de as x = as_."""
    return [vlak_(v) for v in L]+[spiegel_95(v, as_) for v in L]


def muur_95(g, M, top, z0=0):
    """Gesneden muren tot hoogte `top`, met een rood snijvlak; geeft de muren terug."""
    W = unary_union([vlak_(v) for v in M]).buffer(.05, join_style=2).buffer(-.05, join_style=2); een_(g, lambda: zet_(g, W, z0, top, WIT)); een_(g, lambda: zet_(g, W, top, top+.5, BAK)); return W


def vloer_95(g, F, z, W=Polygon(), mat=N, z0=0): een_(g, lambda: zet_(g, unary_union([vlak_(v) for v in F]).difference(W), z0, z, mat))


def trap_95(g, T, z0, z1, onder=0):
    """Treden van onder naar boven tussen vloer z0 en vloer z1: een opgave van recht() of wentel(), of een lijst vlakken. Geeft de treden met hun hoogte."""
    T = steek(T, Point(T[1], T[2]).buffer(200)) if isinstance(T, tuple) else [vlak_(v) for v in T]; r = (z1-z0)/(len(T)+1); [zet_(g, q, onder, z0+r*(i+1), N) for i, q in enumerate(T)]; return [(q, z0+r*(i+1)) for i, q in enumerate(T)]


def opening_95(g, W, z, h, ramen=(), deuren=()):
    """Vensters met kozijn en borstwering, en deuren met een open doorgang op vloerhoogte."""
    for v in ramen: q = vlak_(v).difference(W); raam_(g, q, richting(q, W), z, z+h, h)
    for v in deuren: zet_(g, vlak_(v).difference(W), 0, z+.25, N)


def helling_95(g, vak, kant, z0, z1, mat=N, onder=0):
    """Een blok waarvan de bovenkant oploopt van z0 naar z1; `kant` is de richting omhoog: > < ^ v."""
    x0, y0, x1, y1 = vak; a, b = (z0, z1) if kant in '>v' else (z1, z0)
    if kant in '<>': plat(g, Polygon([(x0, -onder), (x1, -onder), (x1, -b), (x0, -a)]).buffer(0), y0, y1, mat)
    else: langs(g, Polygon([(-onder, y0), (-onder, y1), (-b, y1), (-a, y0)]).buffer(0), x0, x1, mat)


def blokken_95(g, x0, y0, x1, y1, n, kant, z0, z1):
    """Een trapwang die in n blokken met de trap mee omhoog gaat."""
    for i, q in enumerate(steek(recht(x0, y0, x1, y1, n, kant), None)): zet_(g, q.buffer(-.08, join_style=2), 0, z0+(z1-z0)*(i+1)/n, N)


def hek_95(g, P, z, dik=3.6, h=7., posten=(), r=0, dicht=0, los=3.6):
    """Een stenen balustrade langs de lijn P op vloerhoogte z: voet, balusters en dekregel, met blokken op de `posten`; met `dicht` een gesloten borstwering."""
    l = LineString(P); q = l.buffer(dik/2, cap_style=2, join_style=2)
    if dicht: een_(g, lambda: zet_(g, q, 0, z+h-1, WIT)); een_(g, lambda: zet_(g, q.buffer(.5, join_style=2), z+h-1, z+h, N))
    else:
        een_(g, lambda: zet_(g, q, z, z+1, N)); een_(g, lambda: zet_(g, q, z+h-1.2, z+h, N)); n = max(1, round(l.length/los))
        for i in range(n): p = l.interpolate((i+.5)/n, normalized=True); zet_(g, p.buffer(min(1, dik*.3), 1), z+1, z+h-1.2, N)
    r = r or dik/2+.6
    for x, y in posten: zet_(g, box(x-r, y-r, x+r, y+r), 0, z+h+.8, N); zet_(g, box(x-r-.4, y-r-.4, x+r+.4, y+r+.4), z+h+.8, z+h+1.6, N)


def kader_95(g, vak, z, dik=1., mat=ZWARTMARMER):
    """Een smalle rand in de vloer: de stippellijn van een zoldering of een verdiept veld."""
    q = vlak_(vak); zet_(g, q.buffer(dik/2, join_style=2).difference(q.buffer(-dik/2, join_style=2)), z, z+.35, mat, .1)


def boog_95(cx, cy, r, a0, a1, n=24): return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)), cy+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]


def bak_95(g, vak, z, h=3.4):
    """Een bloembak: een stenen rand met aarde."""
    q = vlak_(vak); zet_(g, q.difference(q.buffer(-1.6, join_style=2)), z, z+h, N); zet_(g, q.buffer(-1.6, join_style=2), z, z+h-.8, GROND)


def fig_3(g):
    z, h = 9, 14; W = muur_95(g, beide_95(801.7, (764, 155, 791, 164), (790, 159.5, 794, 164), (776, 182, 787.5, 192)), z+h); vloer_95(g, [(777, 164, 828, 183), (776, 164, 780, 183)], z, W); opening_95(g, W, z, h, deuren=[(791, 155, 812.4, 164)])
    trap_95(g, steek(recht(785.6, 192, 820.4, 226, 7, '^'), None)+[box(787.6, 183, 815.8, 192)], 0, z); [blokken_95(g, x, 192, x+7, 226, 3, '^', 1, z) for x in (778.4, 820.6)]


def fig_4(g):
    z, h = 7, 14; L = (858, 193, 889, 204), (877, 147, 888, 204), (888, 154, 912, 161.5), (898, 193, 909.6, 203.4); W = muur_95(g, [q.difference(unary_union([Point(888, 177).buffer(7.4, 8), Point(970.4, 177).buffer(7.4, 8)])) for q in beide_95(929.2, *L)], z+h)
    vloer_95(g, [(880, 161.5, 978.4, 203.4)], z, W); opening_95(g, W, z, h, ramen=[(889, 193.6, 898, 202.8), (960.4, 193.6, 969.4, 202.8)], deuren=[(912, 154, 946.4, 161.5)]); kader_95(g, (893, 165.4, 965.4, 187.4), z)
    trap_95(g, [box(898.6, 204.2, 959, 231).difference(box(901.4, 203, 956.2, 225)), *steek(recht(906.6, 203.6, 951, 225, 4, '^'), None)], 0, z); [zet_(g, box(x, 204.2, x+5, 225), 0, z-.6, N) for x in (901.5, 951.1)]
    # de kleinere variant ernaast, zonder eigen nummer
    z = 5; W = muur_95(g, beide_95(1008.4, (965, 224, 996, 232), (987, 231, 998, 236), (986, 251.5, 993.6, 258)), z+h); vloer_95(g, [(986.2, 232, 1030.6, 258)], z, W); opening_95(g, W, z, h, deuren=[(996, 224, 1020.8, 232)])
    trap_95(g, [box(986, 258.2, 1030.8, 272.6).difference(box(985, 257, 1032, 268)), (993, 263, 1023.8, 268), (993, 258.2, 1023.8, 263)], 0, z); [zet_(g, box(x, 258.2, x+6.6, 268), 0, z-.6, N) for x in (986.2, 1024)]
    for s in (0, 1): f = lambda v: spiegel_95(v, 1008.4) if s else vlak_(v); trap_95(g, [f(box(972.4, 232.2, 986, 258.6).difference(box(977.4, 230, 987, 252))), f((977.4, 232.2, 981.8, 252)), f((981.8, 232.2, 986, 252))], 0, z)


def fig_5(g):
    z, h = 7, 15; W = muur_95(g, beide_95(800.8, (727, 280, 744, 289.6), (744, 284.5, 746.4, 289.6), (760.6, 284.5, 763, 289.6), (763, 280, 789, 289.6), (788, 284.5, 791, 289.6)), z+h); opening_95(g, W, z, h, ramen=[(744, 280, 763, 289.6), (838.6, 280, 857.6, 289.6)], deuren=[(789, 280, 812.6, 289.6)])
    vloer_95(g, [(765, 289.6, 836.6, 328)], z); L = [[(733, 289.6), (734, 297), (738, 306), (744.6, 314), (753, 319.6)], [(739.6, 289.6), (741, 298), (745, 306), (749, 311), (752.6, 314)], [(746, 289.6), (747, 296), (749.6, 303), (752, 308), (755.4, 311.6)], [(752.6, 289.6), (753.4, 296), (755, 302), (757, 306.6), (759, 309.6)], [(760, 289.6), (760.4, 295), (761.4, 301), (762.4, 305), (763, 308)], [(765, 289.6), (765, 308)]]
    T = [Polygon(a+b[::-1]) for a, b in zip(L, L[1:])]; trap_95(g, T, 0, z); trap_95(g, [spiegel_95(q, 800.8) for q in T], 0, z)
    hek_95(g, [(766.4, 308), (766.4, 326.6), (835.2, 326.6), (835.2, 308)], z, 2.6, dicht=1)
    for s in (0, 1): q = unary_union([LineString([(765, 308.6), (759, 309.8), (756, 312.4), (754.6, 316)]).buffer(1.4, cap_style=2), Point(754.4, 316.6).buffer(3, 6)]); zet_(g, spiegel_95(q, 800.8) if s else q, 0, z+2, N)


def fig_7(g):
    z, h = 9, 14; W = muur_95(g, beide_95(120.4, (57, 597.5, 79, 606), (63.4, 589, 70.6, 598), (67.4, 605, 79, 610), (99, 598, 109.6, 610), (67.4, 630.6, 79, 641.4), (99, 630.6, 109.6, 641.4)), z+h); vloer_95(g, [(67.4, 609.9, 173.4, 641.4)], z, W); opening_95(g, W, z, h, deuren=[(79, 598, 99, 610), (109.6, 598, 131.2, 610), (141.8, 598, 162, 610)])
    [kader_95(g, v, z) for v in ((80, 611.6, 98, 629.4), (110.4, 611.6, 130.4, 629.4), (142.8, 611.6, 160.8, 629.4))]; trap_95(g, recht(79.6, 641.5, 161.2, 679, 8, '^'), 0, z); [blokken_95(g, x, 641.5, x+11.8, 679, 4, '^', 1, z) for x in (67.6, 161.4)]


def fig_8(g):
    c = (251.8, 629.6); R = lambda r0, r1, a, e: boogmuur(*c, r0, r1, a, e); z, h = 13, 10; t = z+h
    W = muur_95(g, beide_95(c[0], (181, 618, 196, 630), (188.4, 609, 194.4, 619), (215, 618, 224.6, 630), (218, 629, 222.4, 636), R(57, 63.6, 164, 180), R(57, 63.6, 117, 130)), t)
    vloer_95(g, [(196, 618, 307.6, 629.6), R(0, 33.6, 0, 180)], z, W); vloer_95(g, [R(33.6, 63.6, 63, 117)], 4, W); zet_(g, R(63.7, 72.4, 0, 180), 0, 2, N)
    for a0, a1 in ((117, 178.6), (63, 1.4)): trap_95(g, [R(33.7, 56.9, *sorted((a0+(a1-a0)*i/8, a0+(a1-a0)*(i+1)/8))) for i in range(8)], 4, z)
    for a, e, z0, z1 in ((130, 164, 5, 12), (50, 16, 5, 12)): [zet_(g, R(57.6, 63, *sorted((a+(e-a)*i/9, a+(e-a)*(i+1)/9))), 0, z0+(z1-z0)*(i+1)/9+5, WIT) for i in range(9)]
    for a, e in ((8, 50), (62, 118), (130, 172)): hek_95(g, boog_95(*c, 30.8, a, e, 14), z, 3.6)
    for a in (56, 124): zet_(g, R(27.6, 34, a-6, a+6), 0, z+8.4, N)


def fig_9(g):
    z, h = 7, 14; W = muur_95(g, beide_95(396.4, (334, 598, 357, 606), (344.4, 592, 350.6, 599), (343.4, 605, 350.6, 622), (344.6, 637, 350.6, 646), (331, 644.4, 350.6, 652.4), (342.6, 652, 352.6, 660), (374, 598, 388.6, 606), (376, 652, 384.4, 660)), z+h); vloer_95(g, [(350, 606, 442.8, 660)], z, W)
    opening_95(g, W, z, h, ramen=[(344.4, 622, 350.6, 637), (442.2, 622, 448.4, 637)], deuren=[(357, 598, 374, 606), (388.6, 598, 404.2, 606), (418.8, 598, 435.8, 606)]); trap_95(g, recht(352.8, 660.1, 440, 689.6, 6, '^'), 0, z); [zet_(g, box(x, 660.1, x+9.8, 690.6), 0, z-.4, N) for x in (342.8, 440.2)]


def fig_10(g):
    z, h = 14, 12; W = muur_95(g, beide_95(574.6, (528.6, 615, 535.6, 659), (535, 633, 538.4, 642), (557, 633, 566, 642), (490, 648.4, 529, 659), (459, 648.4, 468.6, 659), (468, 654, 471, 659), (487.4, 654, 490.4, 659)), z+h)
    vloer_95(g, [(535.6, 641.9, 613.6, 684)], z, W); opening_95(g, W, 6, h+8, ramen=[(468.6, 648.4, 490, 659), (659.2, 648.4, 680.6, 659)]); opening_95(g, W, z, h, deuren=[(538.4, 633, 557, 642), (566, 633, 583.2, 642), (592.2, 633, 610.8, 642)]); kader_95(g, (536.4, 657, 612.8, 658.4), z, .6)
    trap_95(g, recht(459.6, 659.2, 535.5, 684, 17, '>'), 0, z); trap_95(g, recht(613.7, 659.2, 689.6, 684, 17, '<'), 0, z); blokken_95(g, 454.6, 684.1, 535.4, 690.6, 6, '>', 2, z+4); blokken_95(g, 613.8, 684.1, 694.6, 690.6, 6, '<', 2, z+4); hek_95(g, [(535.6, 687.3), (613.6, 687.3)], z, 5, 6, los=4.4); vloer_95(g, [(535.5, 684, 613.7, 690.6)], z)


def fig_11(g):
    z, h = 8, 14; W = muur_95(g, beide_95(799.8, (734, 590, 753, 601), (752.6, 583, 757.6, 598), (750, 597, 760.6, 611), (760, 605, 764, 610), (776, 605, 780, 610), (779, 597, 786.6, 611.6), (786, 605, 790, 610), (752, 640, 760.4, 648), (779, 640, 786.4, 648)), z+h); vloer_95(g, [(750, 610, 849.6, 649)], z, W)
    opening_95(g, W, z, h, ramen=[(760.6, 597, 779, 610), (820.6, 597, 839, 610)], deuren=[(786.6, 597, 813, 610)]); [hek_95(g, P, z, 4) for P in ([(756.4, 611), (756.4, 640)], [(843.2, 611), (843.2, 640)], [(760.4, 644.6), (779, 644.6)], [(820.6, 644.6), (839.2, 644.6)])]
    trap_95(g, recht(786.2, 649.1, 813.4, 677, 7, '^'), 0, z); [zet_(g, box(x, 649.1, x+6.8, 681), 0, z-.4, N) for x in (779.2, 813.6)]


def fig_12(g):
    z, h = 11, 13; W = muur_95(g, beide_95(969, (890, 597, 908, 610), (907, 605.6, 912, 610), (939, 597, 953.4, 610), (934, 605.6, 957.6, 610), (940.6, 609, 948, 612), (900, 641.6, 905, 647), (940, 640, 948, 649.4)), z+h); vloer_95(g, [box(897, 610, 1041, 649.2).difference(box(949, 637.6, 989, 660))], z, W)
    opening_95(g, W, z, h, ramen=[(908, 597, 939, 610), (999, 597, 1030, 610)], deuren=[(953.4, 597, 984.6, 610)]); [hek_95(g, P, z, 4) for P in ([(901.4, 611), (901.4, 641.6)], [(1036.6, 611), (1036.6, 641.6)], [(905, 645), (940, 645)], [(998, 645), (1033, 645)])]
    trap_95(g, recht(949.1, 637.7, 988.9, 656, 4, '^'), 6, z); vloer_95(g, [(938.6, 656.1, 999.4, 680)], 6); trap_95(g, recht(910, 656.1, 938.5, 680, 6, '>'), 0, 6); trap_95(g, recht(999.5, 656.1, 1028, 680, 6, '<'), 0, 6)
    for y in (649.4, 680.1): blokken_95(g, 908, y, 938.5, y+6.6, 3, '>', 3, 9); blokken_95(g, 999.5, y, 1030, y+6.6, 3, '<', 3, 9)
    [zet_(g, box(x, 649.5, x+10.2, 656), 0, 9, N) for x in (938.7, 989.1)]; zet_(g, box(938.6, 680.1, 999.4, 686.8), 0, 7.4, N)


def fig_13(g):
    c = (145.6, 770.6); R = lambda r0, r1, a, e: boogmuur(*c, r0, r1, a, e); z, h = 12, 13; W = muur_95(g, beide_95(145.6, (64, 704, 91, 715.6), (90, 710, 94, 715.6), (113.6, 710, 117, 715.6), (116, 704, 129.6, 715.6), (128.6, 710, 132.4, 715.6)), z+h); opening_95(g, W, z, h, ramen=[(91, 704, 116, 715.6), (175.2, 704, 200.2, 715.6)], deuren=[(129.6, 704, 161.6, 715.6)])
    vloer_95(g, [(78, 715.7, 213.2, 770.6), R(0, 29, 0, 180)], z); kader_95(g, (93.4, 728, 197.8, 757.6), z); [bak_95(g, v, z) for v in ((90.4, 716.4, 126, 727.6), (165.2, 716.4, 200.8, 727.6))]; q = R(0, 14, 0, 180).union(box(131.6, 764, 159.6, 770.7)); zet_(g, q.difference(q.buffer(-1.8)), z, z+2.4, N); zet_(g, q.buffer(-1.8), z, z+1.2, GLAS)
    vloer_95(g, [R(29, 64.5, 68, 112)], 3); q = [Polygon([(c[0]-w, 824), (c[0]-w, 836), *[(c[0]+w*math.cos(math.radians(a)), 836+d*math.sin(math.radians(a))) for a in range(174, 5, -12)], (c[0]+w, 836), (c[0]+w, 824)]).difference(R(0, 64.6, 0, 180)) for w, d in ((32.6, 14), (26.6, 8))]; zet_(g, q[0], 0, 1, N); zet_(g, q[1], 1, 2, N)
    for a0, a1 in ((112, 180), (68, 0)):
        trap_95(g, [R(29.1, 57.4, *sorted((a0+(a1-a0)*i/10, a0+(a1-a0)*(i+1)/10))) for i in range(10)], 3, z); [zet_(g, R(57.5, 64.5, *sorted((a0+(a1-a0)*i/15, a0+(a1-a0)*(i+1)/15))), 0, 3+(z-3)*(i+1)/15+6, WIT) for i in range(15)]
        [zet_(g, R(64.6, 68, *sorted((a0+(a1-a0)*i/15, a0+(a1-a0)*(i+1)/15))), 0, 1+(z-3)*(i+1)/15, N) for i in range(15)]; zet_(g, R(56, 66, *sorted((a0, a0+(a1-a0)*.13))), 0, 12.6, N); b = (a0+a1)/2-(2 if a0 > 90 else -2); zet_(g, R(56.6, 65.4, b-3.4, b+3.4), 0, 16.4, N)
    hek_95(g, boog_95(*c, 24.4, 10, 170), z, 5, 6.4); [hek_95(g, [(x, 722), (x, 764)], z, 5, 6.4, [(x, 718.6), (x, 767.4)], 3.4) for x in (84.4, 206.8)]; hek_95(g, [(121.4, 770), (121.4, 770.6)], z, 5, 6.4, [(121.4, 767.4), (169.8, 767.4)], 3.4)


def fig_14(g):
    c = (323.8, 750.6); z, h = 5, 14; W = muur_95(g, beide_95(323.8, (231, 705, 270, 715.6), (269, 710.6, 273, 715.6), (300.4, 705, 311, 715.6), (296.6, 710.6, 314, 715.6)), z+h); opening_95(g, W, z, h, ramen=[(311, 705, 336.6, 715.6)], deuren=[(270, 705, 300.4, 715.6), (347.2, 705, 377.6, 715.6)])
    vloer_95(g, [(264, 715.7, 383.6, 750.6), boogmuur(*c, 0, 62.6, 0, 180)], z); bak_95(g, (300.6, 716.2, 347, 728), z, 4); q = Point(323.8, 772.4).buffer(14.8, 12); zet_(g, q.difference(q.buffer(-1.8)), z, z+2.6, N); zet_(g, q.buffer(-1.8), z, z+1.4, GLAS); zet_(g, Point(323.8, 772.4).buffer(1.6, 4), z+1.4, z+6, N)
    P = [(c[0]+57.4*math.cos(math.radians(a)), c[1]+57.4*math.sin(math.radians(a))) for a in (0, 35, 71, 109, 145, 180)]; hek_95(g, boog_95(*c, 57.4, 0, 180, 40), z, 6, 7, P, 3.4)
    for s in (0, 1): f = lambda v: spiegel_95(v, 323.8) if s else vlak_(v); trap_95(g, [f(unary_union([box(239.6, 715.8, 246, 752), Point(245.6, 752).buffer(6, 6)]).difference(box(245.4, 745, 270, 751.6))), *[f((a, 715.8, a+6, 744.9)) for a in (246, 252, 258)]], 0, z); zet_(g, f((245.4, 745, 263.2, 751.6)), 0, z+1.6, N)


def fig_15(g):
    m = 574.6; z, h = 8, 14; W = muur_95(g, beide_95(m, (457, 714, 461, 723), (482, 714, 506, 723), (529, 714, 559.6, 723), (540, 722, 555, 727), (540, 726, 549.4, 731), (547.4, 703, 552.6, 715), (540, 765, 549.4, 770), (537, 769, 554, 786), (553, 772.6, 560.4, 786)), z+h); vloer_95(g, [(540, 722.8, 609.2, 786)], z, W)
    opening_95(g, W, z, h, ramen=[(461, 714, 482, 723), (506, 714, 529, 723), (620.2, 714, 643.2, 723), (667.2, 714, 688.2, 723)], deuren=[(559.6, 714, 589.6, 723)]); [zet_(g, LineString(l).buffer(.6, cap_style=2), z, z+.35, ZWARTMARMER) for l in ([(552, 728), (597.2, 768)], [(552, 768), (597.2, 728)])]
    for k, x0, x1 in (('>', 463, 539.9), ('<', 609.3, 686.2)): helling_95(g, (x0, 730.7, x1, 764.6), k, .4, z, GROND); [helling_95(g, (x0, y, x1, y+5.6), k, 5, z+5) for y in (725, 764.8)]
    for x in (465.6, 683.6): [zet_(g, Point(x, y).buffer(4, 8), 0, 7, N) for y in (727.4, 767.8)]
    trap_95(g, [box(m-36.8, 786.1, m+36.8, 800.6).difference(box(m-31.8, 780, m+31.8, 795.6)), box(m-31.8, 786.1, m+31.8, 795.6).difference(box(m-27, 780, m+27, 791)), box(m-27, 786.1, m+27, 791)], 0, z)


def fig_16(g):
    z, h = 8, 14; W = muur_95(g, [(716, 704, 749, 714), (748, 709, 752, 714), (766.6, 709, 771, 714), (770, 704, 785.6, 714), (784, 709, 788, 714), (775, 713, 781.4, 716), (809, 709, 813, 714), (812.4, 704, 827, 714), (817, 713, 824.6, 716), (826, 709, 830, 714), (846, 709, 849, 714), (848, 704, 855, 714), (771, 744, 781, 753), (816.4, 744, 824.4, 753)], z+h); vloer_95(g, [(723.6, 714, 824.4, 752)], z, W)
    opening_95(g, W, z, h, ramen=[(749, 704, 770, 714), (827, 704, 848, 714)], deuren=[(785.6, 704, 812.4, 714)]); hek_95(g, [(727, 714), (727, 748.4), (771, 748.4)], z, 6.4, 7, dicht=1); hek_95(g, [(820.6, 716), (820.6, 744)], z, 4.4); trap_95(g, recht(781.4, 752.1, 816.2, 784, 7, '^'), 0, z); [zet_(g, box(x, 753.1, x+6, 788.6), 0, z-.4, N) for x in (775.2, 816.4)]


def fig_17(g):
    z, h = 12, 11; L = (857, 704, 889.4, 711), (867, 710, 874.6, 777), (852, 776, 880, 783), (865, 782, 880, 786.6); W = muur_95(g, [q.difference(unary_union([Point(x, 740).buffer(4, 6) for x in (875, 923)])) for q in beide_95(898.9, *L)], z+h); vloer_95(g, [(871, 711, 926.6, 720)], z, W); vloer_95(g, [(874.6, 760, 923.2, 781)], 3, W)
    opening_95(g, W, z, h, deuren=[(889.4, 704, 908.4, 711)]); trap_95(g, recht(880.6, 720.1, 917.2, 760, 8, '^'), 3, z); [blokken_95(g, a, 720.1, a+5.8, 760, 4, '^', 4, z) for a in (874.7, 917.3)]; [vloer_95(g, [(x, 736, x+4, 744)], 9, W) for x in (870.6, 923.2)]; trap_95(g, [(868, 786.7, 930, 790.6), (880.1, 781.1, 917.7, 786.6)], 0, 3)


def fig_18(g):
    m = 994.2; z, h = 11, 12; L = (954, 704, 968.6, 716), (944, 708, 955, 716), (954, 715, 967, 764), (940, 749, 955, 761.6); W = muur_95(g, [q.difference(unary_union([Point(x, 731.6).buffer(8, 8) for x in (966, 2*m-966)])) for q in beide_95(m, *L)], z+h); vloer_95(g, [(957, 704, 2*m-957, 732.5)], z, W); [vloer_95(g, [(x, 732.5, x+8.2, 740)], z, W) for x in (958, 2*m-966.2)]
    T = steek(recht(967.1, 732.6, 2*m-967.1, 763.6, 6, '^'), None); trap_95(g, [box(953.4, 764.2, 2*m-953.4, 784.2).difference(box(956.8, 763, 2*m-956.8, 778.6)), *steek(recht(964.8, 764.2, 2*m-964.8, 778.6, 3, '^'), None), *T], 0, z); [zet_(g, v, 0, 5.6, N) for v in beide_95(m, (956.9, 764.2, 964.7, 778.5))]


def fig_19(g):
    m = 132.6; f = lambda *L: beide_95(m, *L); z1, z2, z3, h = 5, 8, 14, 13
    M = [[(53.4, 1376), (67, 1376), (71, 1383), (71, 1387), (62, 1387), (62, 1390), (53.4, 1390)], [(95, 1376), (118, 1376), (122, 1383), (122, 1387), (116, 1389), (97, 1389), (90, 1387), (90, 1383)]]; W = muur_95(g, f(*M), z3+h); opening_95(g, W, z3, h, ramen=f((71, 1382.6, 90, 1387)), deuren=[(122, 1382.6, 143.2, 1387)])
    vloer_95(g, [box(54, 1386.9, 211.2, 1421).difference(box(114.6, 1409.4, 150.6, 1422))], z3, W); vloer_95(g, [(97.2, 1438, 168, 1462)], z1); trap_95(g, recht(114.7, 1409.5, 150.5, 1438, 9, '^'), z1, z3)
    [vloer_95(g, [q], z2) for q in f((60, 1438, 84, 1459.4))]; [zet_(g, q, 0, z2+1, GROND) for q in f((86, 1422, 107.6, 1434))]
    for s in (0, 1): e = (lambda v: spiegel_95(v, m)) if s else vlak_; trap_95(g, [e((97.2-3.3*(i+1), 1438.1, 97.2-3.3*i, 1459.4)) for i in range(4)], z1, z2); trap_95(g, [e((60, 1438-2.84*(i+1), 81, 1438-2.84*i)) for i in range(6)], z2, z3)
    trap_95(g, [box(m-35.4+2.6*i, 1462.1, m+35.4-2.6*i, 1480-3.4*i).difference(box(m-32.8+2.6*i, 1450, m+32.8-2.6*i, 1476.6-3.4*i) if i < 4 else Polygon()) for i in range(5)], 0, z1)
    for q in f((108, 1422, 114.5, 1438)): zet_(g, q, 0, z3+1, N)
    for s in (0, 1):
        P = lambda *L: [(2*m-x if s else x, y) for x, y in L]; hek_95(g, P((57, 1390), (57, 1421)), z3, 5, 6, P((57, 1421)), 3); hek_95(g, P((86, 1420.2), (111, 1420.2)), z3, 3.6, 6, P((83.4, 1420.6), (113, 1412)), 3); hek_95(g, P((57, 1424), (57, 1462.6), (97, 1462.6)), z2, 5, 6, P((57, 1435.6), (57, 1462.6), (83.4, 1462.6)), 3); hek_95(g, P((84, 1436), (100, 1436)), z2, 3.4, 5, P((83.4, 1435.6)), 3)
        x, y = P((102, 1464.6))[0]; zet_(g, box(x-5, y-5, x+5, y+5), 0, 15, N); zet_(g, Point(x, y).buffer(3.4, 6), 15, 17, N)


def fig_20(g):
    m = 306.2; f = lambda *L: beide_95(m, *L); z1, z2, z3, h = 6, 12, 17, 12
    W = muur_95(g, f((215, 1420, 224, 1431.6), (236, 1420, 274, 1431.6), (286, 1420, 299, 1430), (224, 1427, 236, 1431.6), (273, 1427, 287, 1430), (298, 1427, 307, 1430)), z3+h); opening_95(g, W, z3, h, ramen=f((224, 1420, 236, 1427), (274, 1420, 286, 1427))+[box(299, 1420, 313.4, 1427)])
    vloer_95(g, [(268.6, 1429.9, 343.8, 1474)], z3, W); hek_95(g, [(272, 1471.4), (340.4, 1471.4)], z3, 5, 6)
    for s in (0, 1):
        e = (lambda v: spiegel_95(v, m)) if s else vlak_; P = lambda *L: [(2*m-x if s else x, y) for x, y in L]; k = '<' if s else '>'; X = lambda a, b: (2*m-b, 2*m-a) if s else (a, b)
        vloer_95(g, [e((218, 1431.6, 241, 1453))], z2, W); vloer_95(g, [e((218, 1478, 241, 1504))], z1); zet_(g, e((242.6, 1453, 266.6, 1477.6)), 0, 3, GROND); (a, b) = X(241, 268.6); trap_95(g, recht(a, 1431.7, b, 1447.4, 8, k), z2, z3); (a, b) = X(222.6, 237.8); trap_95(g, recht(a, 1453.1, b, 1477.9, 10, '^'), z1, z2)
        (a, b) = X(191, 217.9); trap_95(g, recht(a, 1482.9, b, 1498.4, 8, k), 0, z1); (a, b) = X(241.1, 268); trap_95(g, recht(a, 1482.9, b, 1498.4, 8, '>' if s else '<'), 0, z1)
        hek_95(g, P((220.2, 1431.6), (220.2, 1452)), z2, 4.4, 6, P((220.2, 1452)), 2.6); (a, b) = X(218, 222.5); helling_95(g, (a, 1454.6, b, 1477), '^', z1+6, z2+6); (a, b) = X(237.9, 242.5); helling_95(g, (a, 1453, b, 1478), '^', z1+6, z2+6)
        (a, b) = X(242.5, 267.4); helling_95(g, (a, 1447.5, b, 1452.9), k, z2+6, z3+6); (a, b) = X(238, 242.4); zet_(g, box(a, 1447.5, b, 1452.9), 0, z2+7, N); (a, b) = X(267.5, 272); zet_(g, box(a, 1447.5, b, 1483), 0, z3+6, N); (a, b) = X(238, 267.4); zet_(g, box(a, 1478.1, b, 1482.8), 0, z1+5, N)
        for y in (1477.6, 1498.5): (a, b) = X(190, 217.9); helling_95(g, (a, y, b, y+5.2), k, 5, z1+6)
        (a, b) = X(241.1, 269); helling_95(g, (a, 1498.5, b, 1503.7), '>' if s else '<', 5, z1+6); hek_95(g, P((219, 1501.2), (241, 1501.2)), z1, 4.6, 6); [zet_(g, box(x-2.8, y-2.8, x+2.8, y+2.8), 0, 8, N) for x, y in P((189.4, 1480.2), (189.4, 1501), (270, 1501))]


def fig_21(g):
    m = 779.2; f = lambda *L: beide_95(m, *L); z, h = 11, 13; W = muur_95(g, f((724, 1365, 742, 1373), (744, 1348, 748.4, 1366), (741.6, 1365, 750, 1376.6), (749, 1372, 753, 1376.6), (761, 1372, 764, 1376.6), (763.6, 1366, 770.4, 1376.6)), z+h); opening_95(g, W, z, h, ramen=f((750, 1366, 763.6, 1376.6)), deuren=[(770.4, 1366, 788, 1376.6)])
    vloer_95(g, [(760, 1376.6, 798.4, 1396), (765.4, 1396, 793, 1422)], z, W); trap_95(g, recht(718.6, 1396.4, 765.3, 1416, 13, '>'), 0, z); trap_95(g, recht(793.1, 1396.4, 839.8, 1416, 13, '<'), 0, z)
    for s in (0, 1):
        x = lambda v: 2*m-v if s else v; hek_95(g, [(x(763), 1377), (x(763), 1391)], z, 5, 6.4); zet_(g, box(min(x(760), x(766)), 1390, max(x(760), x(766)), 1396.3), 0, z+7.4, N)
        for y in (1390.4, 1416.1): helling_95(g, (min(x(718.6), x(759.9 if y < 1400 else 765.3)), y, max(x(718.6), x(759.9 if y < 1400 else 765.3)), y+5.9), '<' if s else '>', 6, z+6); zet_(g, box(x(720)-2.8, y-.2, x(720)+2.8, y+6.1), 0, 8, N)
    hek_95(g, [(765.4, 1419), (793, 1419)], z, 5, 6.4)


def fig_22(g):
    m = 963.6; f = lambda *L: beide_95(m, *L); z, h = 6, 13; W = muur_95(g, f((880, 1389, 894, 1397.6), (893, 1394, 897, 1397.6), (911, 1394, 915, 1397.6), (914, 1389, 922, 1397.6), (922, 1385, 928.6, 1392), (921, 1391, 938.6, 1400), (956, 1392, 964, 1400)), z+h); opening_95(g, W, z, h, ramen=f((894, 1389, 914, 1397.6)), deuren=f((938.6, 1391.4, 956, 1399.6)))
    vloer_95(g, [(883, 1397.5, 1044.2, 1422.6), (923, 1422.6, 1004.2, 1440)], z, W)
    for s in (0, 1): x = lambda v: 2*m-v if s else v; hek_95(g, [(x(886), 1397.6), (x(886), 1419.8), (x(926), 1419.8)], z, 5, 6, [(x(929), 1419.8)], 2.8); trap_95(g, recht(min(x(909), x(922.9)), 1422.7, max(x(909), x(922.9)), 1440, 4, '<' if s else '>'), 0, z); [zet_(g, box(min(x(a), x(a+13.2)), 1440.1, max(x(a), x(a+13.2)), 1446.4), 0, 2.4+b, N) for a, b in ((875.6, 0), (889.2, 0), (902.8, 2), (916.4, 7))]
    vloer_95(g, [(930, 1440, 997.2, 1446.4)], z); hek_95(g, [(930, 1443.4), (997.2, 1443.4)], z, 5, 6)


def fig_23(g):
    m = 779.2; f = lambda *L: beide_95(m, *L); z1, z2, z3, h = 2, 9, 16, 12; W = muur_95(g, [q.difference(unary_union([Point(x, 1463).buffer(4, 6) for x in (733, 2*m-733)])) for q in f([(689, 1451.6), (735, 1448.6), (742, 1446), (760, 1445), (760, 1463), (689, 1463)])], z3+h); opening_95(g, W, z3, h, deuren=[(760, 1446, 798.4, 1461)]); [vloer_95(g, [(x-4.6, 1458, x+4.6, 1463)], z3-2, W) for x in (733, 2*m-733)]
    vloer_95(g, [(756.6, 1461, 801.8, 1478)], z3, W); vloer_95(g, [(754, 1484, 804.4, 1500)], z1); zet_(g, box(754, 1500.1, 804.4, 1508), 0, 1, N); hek_95(g, [(759, 1481), (799.4, 1481)], z3, 5, 6); zet_(g, box(756.6, 1478, 801.8, 1483.9), 0, z3, N)
    for s in (0, 1):
        x = lambda v: 2*m-v if s else v; X = lambda a, b: (min(x(a), x(b)), max(x(a), x(b))); vloer_95(g, [(X(689, 716.4)[0], 1463, X(689, 716.4)[1], 1506)], z2, W); a, b = X(716.5, 756.5); trap_95(g, recht(a, 1463.1, b, 1478, 10, '<' if s else '>'), z2, z3); a, b = X(716.5, 753.9); trap_95(g, recht(a, 1484, b, 1499.6, 10, '>' if s else '<'), z1, z2)
        a, b = X(716.5, 756.5); helling_95(g, (a, 1478.1, b, 1483.9), '<' if s else '>', z2+6, z3+6); a, b = X(716.5, 753.9); helling_95(g, (a, 1499.7, b, 1505.8), '>' if s else '<', z1+6, z2+6); hek_95(g, [(x(692), 1463.2), (x(692), 1503), (x(713), 1503)], z2, 5, 6); [zet_(g, box(x(p)-3, y-3.2, x(p)+3, y+3.2), 0, t, N) for p, y, t in ((715, 1481, z2+7.4), (756.6, 1481, z3+7.4), (715, 1502.8, z2+7.4), (756.4, 1502.8, 10), (692, 1502.8, z2+7.4))]


def fig_24(g):
    m = 963.6; z1, z2, h = 4, 11, 13; W = muur_95(g, beide_95(m, (872, 1462, 888, 1470.6), (878, 1452, 888, 1463)), z2+h); vloer_95(g, [(888, 1455, 1039.2, 1466), (911, 1465.9, 1016.2, 1471)], z2, W); vloer_95(g, [(940, 1471.1, 987.2, 1493)], z1); hek_95(g, [(914, 1468.6), (1013.2, 1468.6)], z2, 4.4, 6)
    trap_95(g, [box(m-37+3*i, 1493.1, m+37-3*i, 1506-2.9*i).difference(box(m-34+3*i, 1480, m+34-3*i, 1503.1-2.9*i) if i < 3 else Polygon()) for i in range(4)], 0, z1)
    for s in (0, 1): x = lambda v: 2*m-v if s else v; X = lambda a, b: (min(x(a), x(b)), max(x(a), x(b))); a, b = X(887.4, 914); vloer_95(g, [(a, 1466, b, 1493)], z2, W.union(box(911, 1460, 1016.2, 1471))); a, b = X(914.1, 939.9); trap_95(g, recht(a, 1471.1, b, 1488, 10, '>' if s else '<'), z1, z2); helling_95(g, (a, 1488.1, b, 1493), '>' if s else '<', z1+6, z2+6); hek_95(g, [(x(889.8), 1471), (x(889.8), 1490.6), (x(911), 1490.6)], z2, 4.4, 6); [zet_(g, box(x(p)-2.8, y-2.6, x(p)+2.8, y+2.6), 0, t, N) for p, y, t in ((914, 1490.6, z2+7.4), (938.6, 1490.6, z1+7.4), (914, 1468.6, z2+7.4), (938.6, 1468.6, z2+7.4), (889.8, 1490.6, z2+7.4))]


# ---- Twee trappenhuizen: doorsnede en plattegrond ----
def treden_95(x0, y0, x1, y1, n, onder):
    """Een gesneden trap in n treden van (x0, y0) naar (x1, y1), met de onderkant langs `onder` (van rechts naar links)."""
    P = [(x0, y0)]
    for i in range(n): a = x0+(x1-x0)*(i+1)/n; b = y0+(y1-y0)*(i+1)/n; P += [(a, y0+(y1-y0)*i/n), (a, b)] if (y1 > y0) == (x1 > x0) else [(x0+(x1-x0)*i/n, b), (a, b)]
    return Polygon(P+list(onder)).buffer(0)


def leuning_95(g, p, q, d, h, n, dik=3.4, breed=7.):
    """Een stenen balustrade die met de trap meeloopt, van p naar q op diepte d: dekregel, balusters en een voet."""
    a = lambda u, v: Polygon([(p[0], p[1]-u), (q[0], q[1]-u), (q[0], q[1]-v), (p[0], p[1]-v)]); plak(g, a(0, dik*.7), d-breed/2, d+breed/2, N); plak(g, a(h-dik, h), d-breed/2, d+breed/2, N)
    for i in range(n):
        t = (i+.5)/n; x, y = p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t; b = abs(q[0]-p[0])/n
        plak(g, [(x-b*.17, y-dik*.6), (x-b*.34, y-h*.34), (x-b*.17, y-h*.62), (x-b*.17, y-h+dik*.8), (x+b*.17, y-h+dik*.8), (x+b*.17, y-h*.62), (x+b*.34, y-h*.34), (x+b*.17, y-dik*.6)], d-b*.34, d+b*.34, N)


def steenwerk_95(g, veld, rijen, breed, d, dik=1.):
    """Metselwerk van gehouwen steen: blokken in verband op een muur met de voorkant op diepte d. `rijen` zijn de voegen van onder naar boven."""
    q = g.vorm(veld); x0, _, x1, _ = q.bounds
    for i, (a, b) in enumerate(zip(rijen, rijen[1:])):
        x = x0-(breed/2 if i % 2 else 0)
        while x < x1: v = box(x+.35, b+.35, x+breed-.35, a-.35).intersection(q.buffer(-.4)); [plak(g, w, d-dik, d, N) for w in delen(v) if w.area > 3]; x += breed


def pijler_95(g, x, d, onder, top, r, mat, kap=4.):
    """Een vierkante pijler met een voet en een kapiteel dat naar boven uitloopt."""
    plak(g, (x-r, top+kap, x+r, onder-3), d-r, d+r, mat); plak(g, (x-r-.8, onder-3, x+r+.8, onder), d-r-.8, d+r+.8, mat); n = 4
    for i in range(n): u = r+.6+(2.2 if kap > 5 else 1)*(n-i)/n; plak(g, (x-u, top+kap*i/n, x+u, top+kap*(i+1)/n), d-u, d+u, mat)


def fig_1a(g):
    T = 80; l = 'r2+2 o3+2.6 r1+1 o2.4+2 r1.6+1.4'
    # het dak met de balken, de linkermuur met zijn nis en de tussenmuur rechts
    snij(g, [(87, 156), (425, 156), (425, 168), (399, 168), (397.4, 173), (397.4, 294), (391.6, 294), (391.6, 190), (390, 183), (385, 177), (291, 177), (288.4, 184), (286.6, 193.4), (277.4, 193.4), (275.6, 184), (274, 172), (269, 166), (117.4, 166), (117.4, 193.4), (102, 193.4), (102, 160.4), (87, 160.4)], T)
    nis = Polygon([(102, 193.4), (117.4, 193.4), (109, 195), (103.4, 199.6), (99.6, 206), (98.8, 214), (98.8, 267), (94, 267), (94, 208), (97, 200)]); snij(g, nis, 18); plak(g, box(94, 193.4, 117.4, 267).union(nis), 18.1, T, WIT); [plak(g, (98.8, y, 119, y+3), 1, 18, WIT) for y in (211, 215.6)]
    snij(g, (94, 267, 118, 302), T); snij(g, (103, 353, 118.6, 436), T); zijmuur(g, 103, 118.6, 302, 353, T, [(46, 72, 308, 353)]); zijraam(g, 107, 46, 72, 308, 353, 2, 3)
    for v in ((87, 293, 94, 302), (87, 355.4, 103, 366), (87, 211, 94, 219)): snij(g, v, T, N)
    plak(g, (102, 254, 114, 266.9), 3, 15, WIT); plak(g, [(105.4, 253.9), (104, 236), (105.4, 233.6), (110.6, 233.6), (112, 236), (110.6, 253.9)], 5.6, 12.4, WIT); plak(g, Point(108, 229.4).buffer(3.6, 8), 5.6, 12.4, WIT)   # een borstbeeld op zijn voetstuk in de nis
    # verdiepingsvloer, achterwand met de deur, zuilen en pilasters
    snij(g, [(275, 295.6), (425, 295.6), (425, 312), (404, 312), (402.6, 322), (389.6, 322), (388, 313), (383.4, 307), (294, 307), (289.4, 313), (288, 322), (276.4, 322), (275, 312)], T)
    K = [(117.4, 160, 425, 436)]; V = deur_96(g, (322, 217, 357, 295), T, 4.8, vleugels=2, mat=NOTEN); plak(g, *K, T, T+6, WIT, [V]); wandlijst(g, 118, 277, 180, 188.6, T, l)
    for i in range(10): x = 123.4+16.2*i; plak(g, Point(x, 173.4).buffer(5, 8).difference(Point(x, 173.4).buffer(3.2, 8)), T-2, T, WIT); plak(g, Point(x, 173.4).buffer(1.9, 6), T-2.6, T, WIT); i < 9 and plak(g, (x+5.6, 167.4, x+10.6, 181), T-4, T, WIT)
    for a, e in ((118, 277), (287, 317), (362, 391.4), (397.6, 425)): wandlijst(g, a, e, 271, 276, T, 'o2+1.6 r3+1'); wandlijst(g, a, e, 289.6, 295, T, 'r2+1 r3.4+.8')
    wandlijst(g, 288, 391.4, 177.4, 188.6, T, l); wandlijst(g, 289, 388.4, 312.4, 322.4, T, l)
    pijler_95(g, 282, 28, 268, 193.6, 4.4, WIT); plak(g, [(271, 276), (274, 270), (277, 268), (288, 268), (288, 276)], 18, 38, N); plak(g, (277, 276.1, 287, 295.5), 19, 37, N)
    [plak(g, (278.4, y0, 286, y1), 1, 18.8, N) for y0, y1 in ((276, 279), (292, 295.5))]; [plak(g, (281, 279.1, 283.6, 291.9), d, d+2.6, N) for d in (3, 7.4, 11.8)]
    for x in (282.4, 397): pijler_95(g, x, 28, 427, 322.2, 6, N, 8); plak(g, (x-7.4, 427.1, x+7.4, 436), 20.6, 35.4, N)
    for a, e in ((305.6, 318), (361, 373)): plak(g, (a, 330, e, 427), T-2, T, N); plak(g, (a-1, 427, e+1, 436), T-3, T, N); plak(g, [(a-2.6, 322.4), (e+2.6, 322.4), (e, 330), (a, 330)], T-3, T, N)
    for a, e in ((276, 304.4), (374.2, 425)): wandlijst(g, a, e, 407.6, 412, T, 'o2+1.4 r2.2+.8')
    for a, e in ((276, 304.4), (319.2, 359.8), (374.2, 425)): plak(g, (a, 427, e, 436), T-1.4, T, N)
    # de middelste trap in doorsnede, met het bordes
    snij(g, treden_95(157, 365.6, 283, 436, 16, [(198, 436), (198, 397), (170, 380), (155.6, 380), (153.4, 371), (118.6, 371), (118.6, 365.6)]), 25, N)
    for y, d in ((361, 19), (356.6, 22.6), (352, 26)): plak(g, (118.6, y, 157, y+4.6), d, T, N)
    # de wang van gehouwen steen, en de trap erachter die naar de verdieping klimt
    M = Polygon([(157, 352), (275, 296), (275, 436), (157, 436)]); plak(g, M, 26.4, 34.4, N); r = [436, 427, 422.4, 414, 409.4, 401, 396.6, 388, 383.6, 375, 370.4, 361.6, 357, 348.4, 343.8, 335.4, 330.6, 322, 317.6, 309]
    steenwerk_95(g, [(157, 436), (157, 362), (275, 306), (275, 436)], r, 17, 26.4); plak(g, [(157, 352), (275, 296), (275, 305), (157, 361)], 25, 26.3, N)
    plak(g, treden_95(157, 352, 275, 295.6, 14, [(275, 303), (157, 361)]), 34.5, T, N); leuning_95(g, (160, 351), (275, 296.4), 30, 20, 15); plak(g, (156.6, 331, 163.6, 353), 25.6, 34.4, N)
    snij(g, (87, 436, 425, 440), T, N, MORTEL)


def fig_1b(g):
    z, b, t, h = 6, 14, 22, 24; c = (139, 518.5); L = [(133, 478, 141, 482), (133, 495, 141, 506.4), boogmuur(*c, 9, 13.6, 90, 270), (133, 530.6, 141, 540), (133, 552, 141, 559), (126, 468.6, 377, 477.4), (134, 458, 141, 469), (201, 454, 210, 469), (297, 455, 305, 469), (369, 457, 377, 480), (221, 468, 242, 480), (262, 467, 287, 481), (287, 477, 370, 477.6), (222, 478, 229, 482),
        (125, 558, 145, 567.4), (167, 558, 195, 567.4), (219, 554.6, 242.4, 567.4), (262, 554.6, 290, 567.4), (312, 558, 337, 567.4), (358, 555, 371, 567.4), (222, 550, 229, 556), (360, 500, 377, 538), (376, 503, 389, 516), (370, 547, 377, 567), (370, 557, 384, 563), (281, 481, 285, 499), (281, 536, 285, 555), (160, 501, 221, 505.4), (160, 529.6, 221, 534)]
    W = muur_95(g, [unary_union([vlak_(v) for v in L]).difference(box(242, 460, 262, 474))], z+h); Z = [(x, y) for x in (225.2, 283.6) for y in (504, 531)]; vloer_95(g, [box(160, 477, 371, 558), box(362, 480, 376, 548)], z, W); vloer_95(g, [box(139, 477, 160, 558), boogmuur(*c, 0, 9, 90, 270)], b, W)
    for x, y in Z: zet_(g, box(x-4.4, y-5, x+4.4, y+5), z, z+3, N); zet_(g, box(x-3.8, y-4.4, x+3.8, y+4.4), z+3, z+h, N); zet_(g, box(x-3.8, y-4.4, x+3.8, y+4.4), z+h, z+h+.5, BAK)
    opening_95(g, W, z, h, ramen=[(145, 558, 167, 567.4), (195, 558, 219, 567.4), (290, 558, 312, 567.4), (337, 558, 358, 567.4)], deuren=[(242.4, 558, 262, 567.4)]); opening_95(g, W, b, h-b+z, ramen=[(133, 482, 141, 495), (133, 540, 141, 552)])
    trap_95(g, recht(160.1, 505.5, 221, 529.5, 15, '<'), z, b)
    for y0, y1 in ((477.5, 500.9), (534.1, 557.9)): trap_95(g, recht(160.1, y0, 219, y1, 14, '>'), b+1.6, t, 0); zet_(g, box(144.6, y0, 160, y1).difference(W), b, b+1.6, N); vloer_95(g, [(219, y0, 281, y1)], t, W.buffer(.05).union(unary_union([box(x-4.5, y-5.1, x+4.5, y+5.1) for x, y in Z])), z0=t-3)
    zet_(g, box(131, 513, 137.6, 524).intersection(Point(*c).buffer(8.6)), b, b+6, WIT_); zet_(g, Point(134.4, 518.5).buffer(2.4, 8), b+6, b+13, WIT_); [zet_(g, box(153.6, y, 159.9, y+4.4), b, b+8, N) for y in (501, 529.6)]
    kader_95(g, (233, 503, 274, 532), z)
    vloer_95(g, [(229.1, 567.5, 276.9, 581)], z); trap_95(g, recht(231, 581.1, 274, 597, 4, '^'), 0, z); [zet_(g, box(*v), 0, z+4, N) for v in ((223.6, 567.5, 229, 597), (277, 567.5, 282.4, 597))]
    [zet_(g, box(226.4-3.2*i, 597.1, 279.6+3.2*i, 600.4+3.6*i).difference(box(226.4-3.2*(i-1), 590, 279.6+3.2*(i-1), 600.4+3.6*(i-1)) if i else Polygon()), 0, 1.2-.4*i, N) for i in range(3)]


def fig_2a(g):
    T = 52; l = 'r2+1.6 o2.4+2 r1+1 o2+1.4 r1.4+1'
    # gesneden: de linkermuur met de zoldervloer, de vloer boven de hal, de voorgevel en de kelderkap
    snij(g, (463, 184.6, 475.6, 435.1), T); snij(g, (461, 435.1, 476.4, 460), T); snij(g, Polygon([(475.6, 184.6), (547.4, 184.6), (547.4, 199), (530, 196.6), (512, 195.6)]+booglijn(512, 232, 36.4, 90, 180)), T)
    snij(g, [(577, 184.6), (605, 184.6), (605, 171), (634, 170), (634, 178), (627, 179), (618, 184.4), (613.4, 190), (611.4, 195), (577, 195)], T); snij(g, (605.6, 98.4, 613.4, 170.9), T); snij(g, (469.6, 92, 614, 98.3), T, N); snij(g, [(470, 98.4), (505, 98.4), (505, 100.4), (492, 104), (483, 110), (480.6, 122), (470, 122)], T)
    snij(g, [(664, 171), (678, 171.4), (684, 177), (690, 177), (690, 167.4), (703.4, 168), (700.6, 176), (700.6, 198), (709, 200), (703.6, 216), (701.6, 220), (704, 222), (704, 258), (704.4, 300), (708.6, 300), (706.6, 316), (712, 328), (706.6, 338), (706, 345), (701, 348), (690, 348), (686.4, 345), (688, 335), (686.4, 192), (684.4, 186), (680, 181), (672, 178), (664, 177)], T)
    snij(g, Polygon([(602, 306.6), (686.6, 306.6), (686.6, 340)]+booglijn(649.6, 340, 37, 0, 180, 23.4)+[(612.6, 348), (609, 353), (602, 353)]), T); snij(g, (598, 435, 711.4, 442), T, N, BAK); snij(g, (598, 442.1, 613, 454), T); snij(g, [(684, 442.1), (711, 442.1), (711, 458), (703.4, 458), (703.4, 464), (684, 464)], T)
    # achterwand over alle verdiepingen, met pilasters, lijsten, deuren en vensters
    V = [deur_96(g, (633.4, 241, 667.4, 306.6), T, 5.4, ((.0, .16), (.2, .74), (.78, 1.)), 2, NOTEN), deur_96(g, (632.4, 371, 665.6, 435), T, 7, vleugels=2, mat=NOTEN)]; r = Point(650.4, 215); plak(g, box(475.6, 184.6, 687, 442).union(box(481, 98.4, 605.6, 184.6)), T, T+6, WIT, [*V, r.buffer(10, 10)]); plak(g, r.buffer(10.2, 10), T+3, T+4, GLAS); plak(g, r.buffer(12.8, 12).difference(r.buffer(10, 10)), T-2, T, WIT)
    plak(g, [(619.6, 361), (619.6, 357.6), (650, 346), (677.4, 357.6), (677.4, 361)], T-5, T, WIT)
    for x0, x1, L in ((481, 605.4, ((112.6, 120), (170.4, 174.4))), (475.7, 686.6, ((232, 240.4),)), (475.7, 602, ((282.6, 288.6),)), (613, 627.6, ((282.6, 288.6),)), (673.2, 686.6, ((282.6, 288.6),)), (613, 686.4, ((190.4, 195.4), (340.6, 346))), (612.4, 624, ((369, 374),)), (674, 686.6, ((369, 374),))): [wandlijst(g, x0, x1, y0, y1, T, l if y1-y0 > 7 else 'o2+1.6 r2.4+1') for y0, y1 in L]
    for x0, x1 in ((512, 521), (541, 545.6), (580, 584.6)): plak(g, (x0, 100, x1, 184.5), T-2, T, WIT); plak(g, (x0-1, 164, x1+1, 168), T-3, T, WIT)
    for x0, x1 in ((511.6, 521), (603, 612)): plak(g, (x0, 196.4, x1, 306.5), T-2.4, T, WIT)
    [plak(g, (a, 303, e, 306.5), T-1.4, T, WIT) for a, e in ((475.7, 511), (613, 627), (673.8, 686.5))]; [g.paneel(v, 'o1.4+1', -T, WIT) for v in ((552, 122.4, 574.6, 165), (525, 203, 540.6, 214), (545.4, 203, 578.6, 214), (584.6, 203, 600.4, 214), (525, 217, 600.4, 230))]
    # het venster in de zolder, het glas in de vloer en de lantaarn boven de hal
    [plak(g, (468.6, 122.1, 481, 184.5), a, e, WIT) for a, e in ((1, 7), (T-7, T))]; plak(g, (468.6, 180, 481, 184.5), 7.1, T-7.1, N); zijraam(g, 474, 7, T-7, 122.2, 180, 2, 3)
    plak(g, (547.5, 185.4, 576.9, 186.4), .4, T, GLAS); [plak(g, (547.5, 184.8, 576.9, 187.6), d, d+1.6, STAAL) for d in (0, 12.6, 25.2, 37.8, T-1.6)]; plak(g, [(613.5, 160.4), (636.4, 163.4), (636.4, 165), (613.5, 162)], 2, T, LOOD)
    for x in (636.6, 661): snij(g, (x, 152, x+3.4, 175), T, HOUT, KOPS)
    snij(g, (634.1, 175.1, 663.9, 178), T, HOUT, KOPS); q = LineString([(635.6, 152), (650, 147), (665, 152)]).buffer(.9, cap_style=2, join_style=2); plak(g, q, .4, T, GLAS); [plak(g, LineString([(635.6, 152), (650, 147), (665, 152)]).buffer(1.5, cap_style=2, join_style=2), d, d+1.8, HOUT) for d in (0, 16.7, 33.4, T-1.8)]
    # het bordes en de onderste trap in doorsnede, de wang erachter en de bovenste trap
    L = box(475.7, 380, 511, 404.5).difference(Point(493.4, 404.5).buffer(17.5, 16)); snij(g, unary_union([L.intersection(Polygon([(470, 370), (511, 370), (511, 394), (500, 388), (470, 410)])), treden_95(511, 380, 601, 435, 11, [(598, 437), (510.6, 393.6)])]).buffer(.05).buffer(-.05), 14, N); plak(g, L, 14.1, T, N); plak(g, (475.7, 372, 511, 380), 23, T, N)
    M = Polygon([(511, 351), (602, 306.6), (602, 487), (511, 487)]); plak(g, M, 14.8, 23, N); s = [435, 427, 418.4, 409.6, 401, 392.6, 384, 375]; steenwerk_95(g, [(511, 374.6), (601.6, 374.6), (601.6, 434), (511, 379)], s, 10, 14.8, .8)
    steenwerk_95(g, (511, 358.6, 601.6, 369), [369, 358.6], 20, 14.8, .8); steenwerk_95(g, [(516, 352.4), (601.6, 317), (601.6, 352.4)], [352.4, 347, 341.6, 336.2, 330.8, 325.4, 320], 10.4, 14.8, .8); [plak(g, (511, a, 602.4, e), 13.4, 14.7, N) for a, e in ((353, 358), (369.6, 374))]; plak(g, [(511, 351), (602, 306.6), (602, 316), (511, 360)], 13.6, 14.7, N)
    steenwerk_95(g, (475.8, 316, 510.6, 351), [351, 346, 340.6, 335, 329.6, 324, 318.6], 9, T, .8); wandlijst(g, 475.7, 511, 353, 358, T, 'r5+1.2'); wandlijst(g, 475.7, 602, 308, 314.6, T, l)
    plak(g, treden_95(521, 351, 602, 306.6, 10, [(602, 314), (521, 358)]), 23.1, T-.6, N); leuning_95(g, (522, 350), (602, 311), 19, 25, 15); plak(g, (511, 326, 521.4, 351), 14.6, 23.4, N); plak(g, (509.6, 318, 523, 326), 13.4, 24.6, N); plak(g, (603, 353.1, 611.6, 427), 15, 23, N); plak(g, (601, 427, 613, 434.9), 13.6, 24.4, N)
    # de deuropening in de voorgevel, en de keldertrap met de gang
    plak(g, (686.6, 348.1, 704, 434.9), 31, T, WIT); plak(g, (692, 352, 697, 434.9), 29.6, 31, N); plak(g, (704.1, 348.1, 709, 434.9), 34, T, N); snij(g, (476.5, 454, 512, 459), T, N); snij(g, treden_95(511, 459, 571, 489, 6, [(558, 489), (522, 468.6), (522, 476), (511, 476)]), 14, N); plak(g, (511.1, 476.1, 521.9, 490), .4, 14, N)
    D = LineString([(513, 450), (522, 450), (522, 446), (530, 446), (530, 441), (538, 441), (538, 436), (598, 436)]); [plak(g, substring(D, a, a+2).buffer(.45, cap_style=2), 14.2, 14.7, ZWARTMARMER) for a in range(0, int(D.length)-1, 4)]
    v = boogopening(632, 664, 487, 478); plak(g, (598, 442.1, 703.4, 487), T, T+5, WIT, [v]); plak(g, (475.7, 442.1, 511, 454), T, T+6, WIT); plak(g, v.buffer(.3), T+9, T+12, WIT); plak(g, box(613.1, 442.1, 683.9, 487).difference(boogopening(613, 684, 488, 478)), 3, T, WIT); [plak(g, v, 3, T, WIT) for v in ((598, 454.1, 613, 487), (684, 464.1, 703.4, 487))]


def fig_2b(g):
    z, b, t, h = 4, 11.6, 25, 23; m = (537, 567.5); K = Point(*m).buffer(24.4, 16); L = [(500, 534, 617, 543.6), (500, 591.4, 616, 601), box(500, 534, 540, 601).difference(K).difference(box(537, 543.6, 545, 591.4)).difference(box(495, 559, 508.6, 577)), [(492, 523), (495, 522), (503, 541), (501, 546)], [(492, 612), (497, 612), (503, 592), (501, 588)], (540, 564.4, 604, 571), Point(537, 567.5).buffer(4), (598, 562, 604, 573),
        (635.4, 534, 651, 543.6), (636, 591.4, 651, 601), (650, 524, 662.6, 548), (655, 535, 666, 555), (650.6, 580, 663, 609), (660, 579, 666, 597), (598, 520, 604, 535)]
    W = muur_95(g, L, z+h); R = unary_union([box(540, 543.5, 651, 591.5), K, box(650, 548, 662, 580)]); vloer_95(g, [R.intersection(box(603.9, 530, 670, 610))], z, W); opening_95(g, W, z, h, deuren=[(617, 534, 635.4, 543.6), (616, 591.4, 636, 601), (651, 558, 661, 580)]); vloer_95(g, [(651, 548, 661, 558)], z, W)
    trap2_95(g, [recht(537, 571.1, 603.8, 591.3, 9, '<'), wentel(*m, 4.1, 24.3, 90, 270, 10), recht(537, 543.7, 603.8, 564.3, 9, '>')], z, t)
    x0, y0, x1, y1 = 620, 560.4, 634.6, 574.6; q = unary_union([LineString(l) for l in ([(605, 544.6), (x0, y0)], [(650, 544.6), (x1, y0)], [(605, 590.4), (x0, y1)], [(650, 590.4), (x1, y1)])]).buffer(.45, cap_style=2); zet_(g, q.difference(box(x0, y0, x1, y1)), z, z+.35, ZWARTMARMER, .1); kader_95(g, (x0, y0, x1, y1), z)
    for l in (boog_95(604, 533.6, 13, -90, 0, 10), boog_95(650, 534, 13.6, 180, 270, 10)): zet_(g, LineString(l).buffer(.6, cap_style=2), 0, z+2, N)


# ---- De dubbele oprit met het souterrein ----
def fig_6a(g):
    m = 874.6; z, h = 16, 12; f = lambda v, s: affinity.scale(vlak_(v), -1, 1, origin=(m, 0)) if s else vlak_(v); W = muur_95(g, beide_95(m, (774, 442.6, 801, 453), (825, 442.6, 861.4, 453), (843.6, 430, 852, 443), (848.6, 453, 858, 455), (848.6, 478, 858, 487)), z+h)
    opening_95(g, W, 0, z+h, ramen=beide_95(m, (801, 442.6, 825, 453))); zet_(g, box(858, 453, 891.2, 487).union(box(861.4, 442.6, 887.8, 453)).difference(W), z-3, z, N); hek_95(g, [(858.2, 485), (891, 485)], z, 3, 7); zet_(g, unary_union([box(836.1, 487.2, 913.1, 577), Point(836, 510.5).buffer(24.8, 16), Point(913.2, 510.5).buffer(24.8, 16)]).difference(unary_union([W, *beide_95(m, (830, 535, 849.4, 580), (800, 470, 848.7, 485.7))])), 0, .8, N)
    for s in (0, 1):
        c = (836, 510.5); R = lambda r0, r1, a, e: f(boogmuur(*c, r0, r1, a, e), s); n = 24; [zet_(g, R(32.1, 58, 90+180*i/n, 90+180*(i+1)/n), 0, .8+(z-5)*(i+1)/n, GROND) for i in range(n)]; zet_(g, f((836, 542.7, 848.8, 568.4), s), 0, .8, GROND); zet_(g, f((836, 453.1, 838.6, 478.4), s), 0, z-4.2, GROND)
        [zet_(g, R(25, 32, 90+180*i/12, 90+180*(i+1)/12), 0, 7+(z-1)*(i+1)/12, N) for i in range(12)]; zet_(g, f((836, 478.5, 848.5, 485.5), s), 0, z+7, N); zet_(g, f((836, 535.5, 849.2, 542.6), s), 0, 8, N); zet_(g, f((839.6, 535, 849.8, 543.1), s), 8, 9, N)
        trap_95(g, [f((838.7+4.9*i, 455.1 if i > 1 else 453.1, 838.7+4.9*(i+1), 477.9), s) for i in range(4)], z-5, z); zet_(g, R(15.5, 19.6, 90, 270), .8, 3.4, N)
        zet_(g, f((753, 569, 838.6, 577), s), 0, 7, N); zet_(g, f((753, 568.6, 838.6, 577.4), s), 7, 8.2, N); zet_(g, f((838.7, 568.5, 849.2, 577.5), s), 0, 9, N); zet_(g, f((837.8, 567.6, 850.1, 578.4), s), 9, 10.2, N); zet_(g, f((755, 477.2, 787, 478.6), s), 0, 1.4, N)


def fig_6b(g):
    T = 60; snij(g, [(712, 421), (714, 415), (908, 415), (908, 410), (1006, 410), (1006, 421)], T, N, MORTEL)
    snij(g, [(904, 336), (1010, 336), (1010, 347), (998, 347), (998, 350), (988, 350), (988, 354), (979.4, 354), (979.4, 344), (927, 344), (927, 354), (910, 354), (910, 344), (904, 342)], T, N, BAK)
    plak(g, (910, 354.1, 926, 409.9), 13, 27, N); plak(g, (979.6, 354.1, 996, 409.9), 14, T, N); plak(g, (988, 354.1, 989, 409.9), 12.6, 14, N); g_ = Point(918, 20).buffer(7.4, 12); plat(g, g_.difference(unary_union([Point(918+7.6*math.cos(a), 20+7.6*math.sin(a)).buffer(.8, 3) for a in [math.tau*i/16 for i in range(16)]])), 299, 329, N); plat(g, Point(918, 20).buffer(8.6, 12), 329, 332.4, N); plat(g, box(909.4, 11.4, 926.6, 28.6), 332.4, 335.9, N); plak(g, (981, 286, 997, 335.9), 14, T, WIT); plak(g, (976, 300, 980.9, 335.9), 13, T, WIT); plak(g, (974, 329.6, 998, 335.9), 11.6, 13.9, WIT)
    B = [(742, 410), (747, 407.4), (753, 404.8), (760, 402.4), (768, 400), (780, 397), (792, 394.8), (806, 393), (822, 391.6), (836, 390.4), (850, 389)]; plak(g, B+[(870, 385.6), (888, 380.6), (907.9, 372), (907.9, 415), (742, 415)], 40.4, T, GROND); q = LineString(B[:-1]).buffer(1, cap_style=2, join_style=2); plak(g, q, 38, 40.3, N)
    P = [(809, 415), (809, 404), (818, 404), (818, 398.6), (833, 398.6), (833, 391.6), (850, 391.6), (850, 386), (870, 386), (870, 380), (887, 380), (887, 373), (903, 373), (903, 366), (907.9, 366), (907.9, 415)]; plak(g, P, 28, 38, N)
    for a, e in (((818, 402.6), (833.6, 398.6)), ((833, 392.6), (850.6, 391.6)), ((850, 387.4), (870.6, 386)), ((870, 381.4), (887.6, 380)), ((887, 374.4), (903.6, 373)), ((903, 367.4), (907.9, 366))): plak(g, (a[0]-1, e[1]-1.2, e[0], e[1]), 27, 39, N)
    for x0, x1 in ((723, 743), (789.6, 809)): plak(g, (x0, 410.6, x1, 415), 26, 40, N); plak(g, (x0+2.4, 403, x1-2.4, 410.5), 27.6, 38.4, N); plak(g, (x0-.8, 399, x1+.4, 402.9), 25.4, 40.6, N)
    plak(g, (743.1, 410.6, 789.5, 414.9), 30, 38, N)


# ---- Plattegronden op een net van assen ----
def huis_95(g, M, ramen, deuren, z, h, mat=32, anders=(), hof=(), uit=()):
    """Een plattegrond: uit de muren M worden de vensters en de deuren gesneden, en alles wat de muren omsluiten krijgt een vloer. Een venster is een vak, of een lijst van het vak aan
    de buitenkant en de wijdere nis erbinnen. `anders` = [(vak, materiaal)] geeft een kamer een andere vloer, `hof` ligt open, `uit` snijdt nissen en rookkanalen uit. Geeft muren en kamers."""
    V = unary_union([vlak_(v) for v in M]).buffer(.05, join_style=2).buffer(-.05, join_style=2); R = [vlak_(r[0] if isinstance(r, list) else r).intersection(V) for r in ramen]; D = [vlak_(d).intersection(V) for d in deuren]
    W = muur_95(g, [V.difference(unary_union([q.buffer(.02, join_style=2) for q in R+D]+[vlak_(r[1]) for r in ramen if isinstance(r, list)]+[vlak_(v) for v in uit]))], z+h); opening_95(g, W, z, h, R, D)
    K = unary_union([Polygon(d.exterior) for d in delen(V)]).difference(unary_union([W, *[q.buffer(.03) for q in R+D], *[vlak_(v) for v in hof]])); A = [(vlak_(v), m) for v, m in anders]
    for q, m in A: een_(g, lambda: zet_(g, K.intersection(q), 0, z, m))
    een_(g, lambda: zet_(g, K.difference(unary_union([q for q, _ in A]+[Polygon()])), 0, z, mat)); return W, K


def net_95(g, xs, ys, vak, W, K, z, weg=(), diep=.8):
    """Het net van assen: donkere lijnen in de vloer, buiten de muren doorgetrokken over de grond. `weg` is de plaats van trappen en meubels."""
    q = unary_union([LineString([(x, vak[1]), (x, vak[3])]) for x in xs]+[LineString([(vak[0], y), (vak[2], y)]) for y in ys]).buffer(.4, cap_style=2); romp = unary_union([Polygon(d.exterior) for d in delen(W.union(K).buffer(.1))])
    een_(g, lambda: zet_(g, q.intersection(K.buffer(-.1)).difference(unary_union([Polygon()]+[vlak_(v).buffer(.2) for v in weg])), z, z+.35, ZWARTMARMER, .1)); een_(g, lambda: zet_(g, q.difference(romp), 0, diep, ZWARTMARMER, .1))


def schuin_95(x, y, l, b, hoek): return affinity.rotate(box(x-l/2, y-b/2, x+l/2, y+b/2), hoek)


def kruis_95(g, V, z):
    """De stippellijnen van kruisgewelven: donkere stroken in de vloer."""
    for x0, y0, x1, y1 in V: zet_(g, unary_union([LineString([(x0+1.6, y0+1.6), (x1-1.6, y1-1.6)]), LineString([(x0+1.6, y1-1.6), (x1-1.6, y0+1.6)])]).buffer(.4, cap_style=2), z, z+.35, ZWARTMARMER, .1)


def puin_95(g, P, z, h):
    """Een glazen tussenwand langs P: houten onderpaneel, glas en een bovenregel."""
    l = LineString(P); [zet_(g, l.buffer(b, cap_style=2, join_style=2), a, e, m, .1) for b, a, e, m in ((.9, z, z+h*.42, HOUT), (.25, z+h*.42, z+h-1, GLAS), (.9, z+h-1, z+h, HOUT))]


def stal_95(g, x0, x1, ys, palen, bak, z):
    """Paardenstallen: schotten met een paal op het eind, en de voerbak langs de muur."""
    zet_(g, vlak_(bak), z, z+5, HOUT); [zet_(g, box(x0, y-.7, x1, y+.7), z, z+7, HOUT) for y in ys]; x = x1 if abs(x1-bak[0]) > abs(x0-bak[0]) else x0; [zet_(g, Point(x, y).buffer(1.6, 5), z, z+10, HOUT) for y in palen]


def koets_95(g, P, z):
    """De staanplaats van een rijtuig: een driehoek met de punt naar de disselboom."""
    q = Polygon(P); zet_(g, q.difference(q.buffer(-1.1, join_style=2)), z, z+2, HOUT)


def trap2_95(g, D, z0, z1, onder=0):
    """Een trap uit meer delen achter elkaar, van onder naar boven."""
    vrij = lambda d: None if d[0] == 'recht' else box(*d[4]) if hasattr(d[4], '__len__') else Point(d[1], d[2]).buffer(d[4]+1)
    return trap_95(g, [q for d in D for q in (steek(d, vrij(d)) if isinstance(d, tuple) and isinstance(d[0], str) else [vlak_(d)])], z0, z1, onder)


def fig_25a(g):
    z, h = 3, 17
    M = [(78.5, 860, 85.6, 1034.6), (302, 859, 309.4, 1034.6), (78.5, 870.6, 309.4, 877.6), (78.5, 1027, 309.4, 1034.6), (85, 932, 251, 939), (297.6, 932, 302.6, 939), (85, 963, 303, 970), (143, 877, 150, 1028), (176, 877, 180.4, 933), (208.4, 877, 212.6, 933), (176, 969, 180.4, 1028), (208.4, 969, 212.6, 1028), (239, 877, 246, 1028), (96.4, 938, 100, 964),
         (85, 989, 89, 993), (85, 1003, 89, 1007.4), (287, 969, 303, 982.6), (296, 988, 303, 993), (296, 1002, 303, 1007)]
    onder = [[(a, 1030.6, b, 1034.6), (c, 1026.9, d, 1030.6)] for a, b, c, d in ((95, 103, 91.6, 106), (123.6, 132, 120.6, 135), (159.6, 167.4, 156, 170), (221.6, 229.6, 218, 233), (256.4, 264.6, 253, 267), (284.6, 293, 281.4, 295.6))]
    W, K = huis_95(g, M, [[(95.4, 870.6, 103, 874.4), (91.4, 874.4, 107, 877.7)], [(284.4, 870.6, 292.4, 874.4), (281.6, 874.4, 296.4, 877.7)]]+onder, [(125, 870, 139.6, 878), (154, 870, 172.6, 878), (185, 870, 204.4, 878), (217.6, 870, 235, 878), (249, 870, 263.4, 878), (184, 931, 205, 940), (130, 962, 139, 971), (184, 962, 205, 971), (251, 962, 259.4, 971),
                 (142, 943, 151, 959.4), (238, 943, 247, 959.4), (142, 991, 151, 1005.4), (238, 991, 247, 1005.4), (184, 1026, 205, 1035), (95, 941, 101, 946)], z, h, N, [((85, 970, 303, 1027), 32)], uit=[Point(294.6, 974).buffer(4, 8)])
    T = (264.6, 877.6, 302, 963); net_95(g, (82, 114, 146.4, 178.2, 210.4, 242.2, 274.4, 306), (874, 905, 935.6, 966.6, 998.4, 1030.4), (72, 860, 316, 1042), W, K, z, [T, (85, 877, 126, 932), (85, 940, 127, 963), (152, 887, 174, 931), (215, 887, 237, 931), (285.6, 982, 303, 1014)])
    stal_95(g, 92, 125, (891, 918), (891, 905, 918), (85.7, 877.7, 91.8, 931.9), z); [koets_95(g, [(x, 888), (x-10.4, 929.4), (x+10.4, 929.4)], z) for x in (163.2, 225.2)]
    trap2_95(g, [recht(265, 939.1, 283.4, 962.9, 6, '>'), (283.4, 939.1, 301.9, 962.9), recht(283.4, 896, 301.9, 931.9, 13, '^'), (283.4, 877.7, 301.9, 896), recht(265, 877.7, 283.4, 896, 6, '<')], z, z+h-1); zet_(g, box(283.4, 931.9, 297.5, 939.1), 0, z+5.4, N)
    [helling_95(g, v, k, a, e, HOUT) for v, k, a, e in (((265, 937.6, 281.8, 939), '>', z+5, z+9), ((281.9, 897.4, 283.3, 939), '^', z+9, z+h+2), ((265, 896.1, 281.8, 897.5), '<', z+h, z+h+4))]
    trap_95(g, recht(100.4, 952, 126, 962.9, 11, '<'), z, z+9); zet_(g, box(100.4, 950.2, 126.4, 951.9), z, z+9, HOUT); zet_(g, Point(85.7, 952).buffer(5, 8).intersection(box(85.7, 940, 95, 962)), z, z+5, WIT_)
    zet_(g, box(287, 982.7, 295.9, 1013).union(box(287, 1007.1, 301.9, 1013)), z, z+1.6, N); zet_(g, box(296, 993.1, 301.9, 1001.9), z, z+1, ZWART)


def fig_25b(g):
    z, h = 3, 17; o = ((811.4, 3.6, 7), (841.2, 3.8, 7.2), (876.6, 3.6, 7.4), (938.6, 3.6, 7.4), (973.6, 3.8, 7.4), (1003, 3.8, 7)); u = ((810.2, 4, 7.6), (840, 4, 7.2), (876, 4, 7), (907.4, 3.6, 7.2), (938, 3.8, 7.2), (973, 4, 7.4), (1002.6, 4, 7))
    M = [(790.4, 870.4, 797.6, 1034.6), (1016, 870.4, 1023.6, 1034.6), (790.4, 870.4, 1023.6, 877.6), (790.4, 1027, 1023.6, 1034.6), (797, 932, 1017, 939), (824, 877, 828.4, 933), (854.6, 877, 861.6, 1028), (952, 877, 959, 1028), (849.6, 971.6, 855, 975.8), (849.6, 988, 855, 992.4), (946.6, 971.6, 964, 976), (946.6, 988, 964, 992.6), (797, 955.6, 855, 959.4), (810, 938, 814, 956), (839.6, 938, 843.6, 956),
         (959, 956, 1017, 960), (969, 938, 974, 957), (999.6, 938, 1004, 957), (897, 877, 902, 881), (912.6, 877, 918, 881)]
    W, K = huis_95(g, M, [[(x-a, 870.4, x+a, 874.2), (x-b, 874.2, x+b, 877.7)] for x, a, b in o]+[(903, 870.4, 911, 877.6)]+[[(x-a, 1030.6, x+a, 1034.6), (x-b, 1026.9, x+b, 1030.6)] for x, a, b in u], [(823, 900, 829, 908.6), (854, 890, 862, 902.4), (951, 900, 960, 911), (854, 1009, 862, 1021), (951, 1009.6, 960, 1021.4), (799.6, 931, 808, 940), (846, 931, 852, 940), (898.6, 931, 915, 940), (961.4, 931, 968, 940),
                 (799.6, 955, 808, 960), (817.6, 955, 837, 960), (845, 955, 852, 960), (961, 955, 968.6, 961), (978, 955, 993, 961), (1004.6, 955, 1013.6, 961)], z, h, uit=[(859.4, 943, 861.7, 952), (854.5, 976, 856, 988), (951.9, 976, 953.4, 988), (957.4, 976, 959.1, 988)])
    net_95(g, (791, 794.4, 798, 826, 858.4, 890.8, 922.8, 955, 987.8, 1017, 1020, 1023.4), (874, 905, 936, 966.6, 997.8, 1030.4), (784, 860, 1030, 870), W, K, z); net_95(g, (793, 826, 858.4, 890.8, 922.8, 955, 987.8, 1019.6), (874, 905, 936, 966.6, 997.8, 1030.4), (784, 870.5, 1030, 1042), W, K, z, [(976, 877, 1016, 932), (797, 942, 803, 954)])
    trap2_95(g, [recht(977, 915.4, 999.4, 931.9, 6, '>'), (999.4, 915.4, 1015.9, 931.9), recht(999.4, 897, 1015.9, 915.4, 5, '^'), wentel(999.4, 897, .2, (999.4, 877.7, 1015.9, 897), 0, -90, 5), recht(977, 877.7, 999.4, 894, 6, '<')], z, z+h-1)
    [helling_95(g, v, k, a, e, HOUT) for v, k, a, e in (((977, 913.9, 997.8, 915.3), '>', z+5, z+9), ((997.9, 895.6, 999.3, 915.3), '^', z+9, z+13), ((977, 894.1, 997.8, 895.5), '<', z+h, z+h+4))]; zet_(g, Point(797.7, 948).buffer(5, 8).intersection(box(797.7, 940, 805, 955)), z, z+5, WIT_)


def fig_26(g):
    p, z, h = 1, 5, 17; m = (519, 994.6), (629.6, 994.6); bij = lambda c: Polygon([(c[0]-22, 988), (c[0]+22, 988), (c[0]+22, 1004), (c[0]+11, 1017.4), (c[0]-11, 1017.4), (c[0]-22, 1004)]).difference(unary_union([Point(*c).buffer(14.6, 12), box(c[0]-14.6, 970, c[0]+14.6, c[1])]))
    M = [(356.4, 861.4, 363.6, 968), (353.4, 919, 367, 934), (356.4, 861.4, 541, 867.6), (363, 889, 504, 895.6), (393.4, 895, 400.6, 899), (427, 895, 434.4, 899), (393.4, 958.6, 400.6, 963), (427, 958.6, 434.4, 963), (356.4, 962, 504, 968), (461, 889, 468, 968), (497.4, 861.4, 504.4, 1003), (461, 984, 468, 995.6), (461, 990, 504, 995.6), (468, 925, 505, 930), (504, 924, 651, 930), (504, 962, 534.6, 965.4), (534.4, 930, 541, 1003), bij(m[0]), bij(m[1]),
         (534.6, 851.4, 541, 868), (534.6, 851.4, 614.4, 858), (607.4, 851.4, 614.4, 868), (607.4, 861.4, 727, 868), (645, 861.4, 652, 1003), (607.4, 930, 615, 1003), (719.4, 861.4, 727, 896), (652, 889, 742, 895.6), (735.4, 889, 742, 968), (718.4, 962, 742, 968), (718.4, 962, 726, 996), (644.6, 989.6, 726, 996), (684.4, 895, 687, 961), (645, 958.4, 687, 961), (615, 962, 645, 965.4), (541, 989.6, 607.4, 996)]
    glas = [(367, 861, 393.4, 868), (434.6, 861, 460, 868), (513, 861, 527.4, 868), (372.6, 888, 385.6, 896), (441.6, 888, 454.6, 896), (476, 888, 488.6, 896), (403.4, 961, 424, 969), (468.6, 989, 492, 996), (566, 851, 582, 859), (622, 861, 637, 869), (690, 861, 716, 869), (734.6, 917, 743, 938), (677, 989, 693, 997), (550, 989, 557.4, 997), (591, 989, 598.4, 997), *[schuin_95(c[0]+s*15.6, 1009, 6, 16, s*45) for c in m for s in (-1, 1)]]
    open_ = [(401, 861, 427, 868), (469, 861, 495, 868), (405.6, 888, 420.6, 896), (497, 868, 505, 884), (460, 920, 469, 924.8), (460, 940, 469, 952), (497, 908, 505, 915), (497, 930.2, 505, 958), (497, 974, 505, 985), (474.6, 961, 489.6, 969), (534, 930.2, 542, 958), (534, 970, 542, 988), (566, 923, 582, 931), (656, 861, 682, 868), (661, 888, 676, 896), (695, 888, 710, 896), (644, 930.2, 653, 958), (644, 968.2, 653, 989), (607, 936, 616, 954), (607, 970, 616, 988), (566, 989, 582, 997)]
    veld = unary_union([box(340.6, 851.6, 759, 1033.6), box(357, 835.6, 742, 860), box(535, 819, 614, 860), box(324, 889.4, 776, 968)])
    W, K = huis_95(g, M, glas, open_, z, h, 32, [((356, 861, 541, 889), N), ((541, 930, 607, 990), N), ((652, 861, 720, 889), N)]); romp = unary_union([Polygon(d.exterior) for d in delen(W.union(K).buffer(.1))]+[box(541, 990, 608, 1017.4), box(461, 968, 497, 984)]); perron = veld.intersection(box(320, 810, 780, 889.4)).difference(romp); een_(g, lambda: zet_(g, perron, 0, z, N)); laag = veld.difference(unary_union([romp, box(320, 810, 780, 889.4), box(557.6, 1018, 590.6, 1052), box(429, 968, 461, 984.6)])); een_(g, lambda: zet_(g, laag, 0, p, N))
    xs, ys = (324, 340.6, 357, 363.4, 396.6, 430, 463.6, 497.6, 535, 541, 574, 607.2, 614, 652, 685.6, 719, 726, 742, 759, 776), (819, 835.6, 851.6, 861.4, 889.4, 927.6, 968, 995.6, 1017.4, 1033.6); q = unary_union([LineString([(x, 800), (x, 1050)]) for x in xs]+[LineString([(320, y), (780, y)]) for y in ys]).buffer(.4, cap_style=2)
    for v, a in ((perron.buffer(-.1), z), (laag.buffer(-.1), p)): een_(g, lambda: zet_(g, q.intersection(v), a, a+.35, ZWARTMARMER, .1))
    een_(g, lambda: zet_(g, unary_union([LineString([(x, 868), (x, 989)]) for x in (396.6, 430, 574, 719, 726)]+[LineString([(363, 927.6), (461, 927.6)]), LineString([(504, 889.4), (645, 889.4)]), LineString([(652, 927.6), (735, 927.6)])]).buffer(.4, cap_style=2).intersection(K.buffer(-.1)).difference(unary_union([box(395, 890, 398.4, 962), box(428.6, 890, 432, 962), box(536, 888, 541, 890), box(607, 888, 611, 890)])), z, z+.35, ZWARTMARMER, .1))
    for P in ([(396.8, 899.1), (396.8, 958.5)], [(430.4, 899.1), (430.4, 958.5)], [(539.4, 868.1), (539.4, 923.9)], [(609, 868.1), (609, 923.9)], [(464, 867.7), (464, 888.9)]): puin_95(g, P, z, h-3)
    for x0, x1 in ((401, 427), (469, 495), (656, 682)):                                   # de openstaande deuren naar het perron
        for a, b in ((x0+.6, x0+11), (x1-.6, x1-11)): zet_(g, LineString([(a, 860.6), (b, 855.4)]).buffer(.6, cap_style=2), z, z+h-3, NOTEN)
    for i in range(9): a = 200+140*i/8; q = Polygon([(483+16*math.cos(math.radians(a+e)), 912+16*math.sin(math.radians(a+e))) for e in (-7.6, -2.5, 2.5, 7.6)]+[(483+6*math.cos(math.radians(a+e)), 912+6*math.sin(math.radians(a+e))) for e in (7.6, -7.6)]); zet_(g, q.intersection(box(468.4, 895.7, 497, 906)), z, z+10, NOTEN)   # de buffetkast
    zet_(g, box(468.2, 906.1, 497.2, 907.6), z, z+7, NOTEN)
    trap_95(g, recht(429, 968.1, 460.9, 979, 13, '>'), 0, z); hek_95(g, [(429, 981.6), (460.8, 981.6)], z, 3, 6, dicht=1); zet_(g, box(461, 968.1, 497.3, 983.9).difference(W), 0, z, N)
    trap2_95(g, [wentel(*m[0], 5.2, 14.4, 178, 520, 22)], z, z+h-1.5); vloer_95(g, [Polygon([(541.1, 996.1), (607.3, 996.1), (607.3, 1003), (618.6, 1017.4), (530, 1017.4), (541.1, 1003)])], z, W.buffer(.05), z0=0)
    trap_95(g, recht(563.4, 1018, 585, 1051, 12, '^'), 0, z); [zet_(g, box(x, 1018, x+5.2, 1051.6), 0, z+1.4, N) for x in (558, 585.2)]; [hek_95(g, [(a, 1015.4), (b, 1015.4)], z, 3, 7, [(c, 1015.4)]) for a, b, c in ((531, 561, 561), (617.6, 587.6, 587.6))]


def fig_27(g):
    z, h = 3, 17; u = ((142, 3.8, 7.4), (171.6, 3.6, 6.8), (203.4, 3.6, 7.2), (264.6, 4, 6.6), (298, 3.6, 6.8), (327.4, 3.6, 7))
    M = [(122.4, 1139, 129.8, 1364), (339.6, 1139, 347, 1364), (122.4, 1139, 347, 1146.6), (122.4, 1357, 347, 1364), (185, 1139, 193.6, 1357.4), (277, 1139, 286, 1246), (277, 1239, 284.4, 1357.4), (129, 1233, 340, 1239.6), (214, 1231, 223, 1241), (245, 1231, 254, 1241), (129, 1264.6, 340, 1271), (217.4, 1270, 220.2, 1358), (249.4, 1270, 252.2, 1358), (193, 1302.4, 218, 1305), (193, 1322.4, 218, 1325.4), (252, 1302.4, 278, 1305), (252, 1322.4, 278, 1325.4),
         (129, 1306, 133, 1310), (129, 1317, 133, 1321), (333, 1304, 340, 1308.6), (333, 1319, 340, 1323)]
    W, K = huis_95(g, M, [[(x-a, 1360.6, x+a, 1364), (x-b, 1356.9, x+b, 1360.6)] for x, a, b in u], [(184, 1149, 194, 1168.6), (184, 1179, 194, 1200), (184, 1211, 194, 1231), (276, 1149, 287, 1168.6), (276, 1179, 287, 1200), (276, 1211, 287, 1231), (193.6, 1230, 214, 1242), (223, 1230, 245, 1242), (254, 1230, 277, 1242), (184, 1245, 194, 1261), (276, 1246, 285, 1258), (174, 1264, 182, 1272), (197, 1264, 214, 1272), (227, 1264, 243, 1272), (260, 1264, 270, 1272),
                 (184, 1310, 194, 1319), (276, 1310, 285, 1319), (217, 1310, 221, 1319), (249, 1310, 253, 1319), (217, 1336, 221, 1346), (249, 1336, 253, 1346), (200, 1302, 209, 1306), (200, 1322, 209, 1326), (260, 1302, 270, 1306), (260, 1322, 270, 1326), (223, 1356, 247.6, 1365)], z, h, 32, [((129, 1146, 340, 1240), N), ((193.6, 1239, 277, 1265), N), ((220, 1271, 250, 1357), N), ((129, 1271, 185, 1357), N)])
    net_95(g, (126, 157.6, 188.6, 219, 250.6, 281, 312.6, 343.4), (1143, 1174, 1205, 1237, 1268, 1298.6, 1329.6, 1360.4), (115, 1131, 354, 1371), W, K, z, [(132, 1150, 179, 1231), (221, 1146, 249, 1162), (303, 1146, 340, 1233), (129, 1239, 172, 1265), (129, 1296, 145, 1334), (129, 1350, 152, 1358), (330, 1239, 340, 1265)])
    [koets_95(g, [(177, y), (136, y-8.2), (136, y+8.2)], z) for y in (1160, 1190, 1221)]; stal_95(g, 305, 331.4, (1160, 1189, 1220), (1160, 1174, 1189, 1205, 1220), (331.6, 1146.7, 339.5, 1232.9), z); zet_(g, box(333.4, 1148, 338.4, 1231), z+5, z+5.4, ZWART)
    q = unary_union([box(222.4, 1146.7, 248.4, 1153), Point(235.4, 1152).buffer(8.4, 10).intersection(box(220, 1152, 250, 1165))]); zet_(g, q.difference(q.buffer(-1.4)), z, z+5, N); zet_(g, q.buffer(-1.4), z, z+3.6, GLAS)
    kruis_95(g, ((193.6, 1241, 214, 1264), (221, 1241, 247, 1264), (254, 1241, 277, 1264)), z)
    trap2_95(g, [recht(141, 1239.7, 171, 1251, 10, '<'), wentel(141, 1252, .4, (129.9, 1239.7, 141, 1264.5), 270, 90, 7), recht(141, 1253, 171, 1264.5, 10, '>')], z, z+h-1); zet_(g, box(141.6, 1251.1, 171, 1252.9), 0, z+h+1, HOUT)
    q = box(331, 1239.7, 339.5, 1264.5); zet_(g, q.difference(Point(335, 1251.4).buffer(2.2, 6)), z, z+5, HOUT); zet_(g, Point(335, 1251.4).buffer(2.2, 6), z, z+1.4, ZWART)
    zet_(g, box(129.9, 1297, 144, 1333).difference(W), z, z+1.2, N); q = box(129.9, 1351, 150.6, 1356.8); zet_(g, q, z, z+6, 9); [zet_(g, Point(x, 1353.9).buffer(1.9, 6), z+6, z+6.5, ZWART) for x in (133.6, 139.6, 145.6)]


def fig_28(g):
    z, h, mx, my = 3, 14, 550, 1229.5; X = (421, 438.6, 456, 473.6, 490, 507.2, 524.6, 541.6); Y = (1099.6, 1117.4, 1135.4, 1152.4, 1169.4, 1187, 1204, 1221.4); xs, ys = X+tuple(2*mx-x for x in X[::-1]), Y+tuple(2*my-y for y in Y[::-1])
    def vier(*L): return [q for v in L for x in (0, 1) for y in (0, 1) for q in [affinity.scale(vlak_(v), -1 if x else 1, -1 if y else 1, origin=(mx, my))]]
    M = vier((417.6, 1096, 424.2, my+1), (417.6, 1096, mx+1, 1103), (471, 1096, 476, my+1), (424, 1150, mx+1, 1154.6), (424, 1167.4, 473, 1171.6), (424, 1219, 473, 1223.6), (487.6, 1103, 492, 1151), (522.4, 1103, 527, 1151), *[(x-2.6, 1154, x+2.6, 1156.6) for x in X[4:]], *[(475, y-2.6, 477.8, y+2.6) for y in Y[4:]], *[(526, y-2, 528.6, y+2) for y in Y[1:3]], *[(x-2, 1102, x+2, 1104.6) for x in X[7:]], *[(x-2, 1148.4, x+2, 1151) for x in X[7:]])
    in_x = (431, 447.4, 464.6, 481.6, 499, 516.4, 533, 550); in_y = (1109.6, 1126.4, 1144, 1160.8, 1178.4, 1195.6, 1212.4, my)
    R = vier(*[(x-2.7, 1095, x+2.7, 1104) for x in in_x], *[(417, y-3, 425, y+3) for y in in_y]); D = vier((470, 1123, 477, 1129), (487, 1123, 493, 1129), (522, 1123, 528, 1129), *[(x-3, 1149, x+3, 1155) for x in (447.4, 481.6, 499, 515.8, 533, 550)], *[(470, y-3, 477, y+3) for y in in_y[3:]], (444.4, 1167, 450.4, 1172), (444.4, 1218, 450.4, 1224))
    V = lambda L: [q for i, q in enumerate(L) if not any(q.equals(p) for p in L[:i])]; hof = box(490, 1169.4, 2*mx-490, 2*my-1169.4); T = vier((428, 1154, 466, 1168)); W, K = huis_95(g, M, V(R), V(D), z, h, 32, [((476, 1154, 624, 1305), N), ((527, 1103, 573, 1150), N), ((527, 1309, 573, 1356), N)], [hof])
    net_95(g, xs, ys, (410, 1088, 690, 1371), W, K.union(hof.buffer(-.2)).difference(hof.buffer(-.2)), z, T); zet_(g, hof, 0, 1, GROND); q = unary_union([LineString([(x, 1169), (x, 1290)]) for x in xs]+[LineString([(490, y), (610, y)]) for y in ys]).buffer(.4, cap_style=2).intersection(hof.buffer(-.4)); een_(g, lambda: zet_(g, q, 1, 1.4, N, .1))
    Z = [(x, y) for x in xs[4:12] for y in (ys[4], ys[11])]+[(x, y) for x in (xs[4], xs[11]) for y in ys[5:11]]+[(x, y) for x in xs[7:9] for y in (*ys[1:3], *ys[13:15])]
    for x, y in Z: q = affinity.rotate(box(x-1.8, y-1.8, x+1.8, y+1.8), 45 if ys[3] < y < ys[12] else 0); zet_(g, q, 0, z+h, WIT); zet_(g, q, z+h, z+h+.5, BAK)
    a = [(xs[i], xs[i+1]) for i in range(3, 12)]; b = [(ys[i], ys[i+1]) for i in range(4, 11)]; kruis_95(g, [(max(p, 476), y0, min(q, 624), y1) for p, q in a for y0, y1 in ((1156, 1168.6), (1290.4, 1303))]+[(x0, p, x1, q) for p, q in b for x0, x1 in ((477, 489), (611, 623))]+[(p, c, q, e) for p, q in ((528, 541.6), (541.6, 558.4), (558.4, 572)) for c, e in ((1103.6, 1117.4), (1117.4, 1135.4), (1135.4, 1149), (1310, 1323.6), (1323.6, 1341.6), (1341.6, 1355.4))], z)
    for sx in (0, 1):
        for sy in (0, 1): f = lambda v: affinity.scale(vlak_(v), -1 if sx else 1, -1 if sy else 1, origin=(mx, my)); w = 36/13; trap_95(g, [f((465-w*(i+1), 1161.6, 465-w*i, 1167.3)) for i in range(13)]+[f((424.3, 1154.7, 429, 1167.3))]+[f((429+w*i, 1154.7, 429+w*(i+1), 1160.4)) for i in range(13)], z, z+h-1.5); zet_(g, f((429.2, 1160.5, 465, 1161.5)), 0, z+h, HOUT)


def fig_29(g):
    z, h = 4, 20; C = [(834, 1111), (872, 1111), (892, 1129), (892, 1213), (872, 1229), (872, 1236), (843, 1236), (843, 1227), (816, 1210), (816, 1129)]; A = [(846, 1246), (872, 1246), (872, 1271), (916, 1271), (930, 1286), (930, 1310), (915, 1321), (846, 1321), (846, 1288), (850, 1284), (850, 1254), (846, 1250)]
    E = [(747, 1227), (776, 1227), (776, 1219), (801, 1219), (801, 1227), (828, 1227), (833, 1231), (833, 1254), (842, 1262), (842, 1275), (833, 1283), (833, 1304), (829, 1309), (746, 1309), (739, 1302), (739, 1290), (730, 1282), (730, 1255), (739, 1247), (739, 1235)]; D = [(966, 1217), (1000, 1217), (1026, 1243), (1026, 1279), (1000, 1305), (962, 1305), (938.6, 1279), (938.6, 1244)]
    I = [(902, 1137), (938, 1137), (950.6, 1150), (950.6, 1205), (931, 1205), (924, 1212), (918, 1212.6), (913, 1207), (913, 1157), (902, 1157)]; G = [(917, 1328), (939, 1310), (939, 1297), (955, 1313), (955, 1368), (930, 1368), (924, 1356), (917, 1350)]; c = (908.4, 1242.6)
    binnen = [C, A, E, D, I, G, (964, 1317, 996, 1368), (901.4, 1186, 909.6, 1212), Point(*c).buffer(23.4, 14), [(930, 1205.6), (956.6, 1229), (949.6, 1236), (923, 1212.8)], [(939.6, 1253), (939.6, 1271.6), (925.6, 1283), (916, 1271)], [(905, 1331), (911.6, 1331), (911.6, 1350), (918, 1354), (924, 1362), (925, 1369), (905, 1369)]]
    M = [[(830, 1099), (877, 1099), (902, 1123), (902, 1246), (805, 1246), (805, 1122)], [(742, 1219), (767, 1219), (767, 1211), (850, 1211), (850, 1318), (812, 1318), (811, 1320), (766, 1320), (765, 1317), (742, 1317), (730.6, 1306), (730.6, 1295), (722, 1295), (722, 1241), (730.6, 1241), (730.6, 1230)], [(835.6, 1240), (940, 1240), (940, 1310), (917, 1331), (835.6, 1331)], [(872, 1229), (892, 1213), (925, 1213), (931, 1205), (962, 1205), (938, 1245), (938, 1271), (872, 1271)],
         [(901, 1127), (943, 1127), (962, 1146), (962, 1207), (901, 1214)], [(955, 1206), (1003, 1206), (1037, 1240), (1037, 1283), (1004, 1315), (955, 1315), (930, 1285), (930, 1240)], [(897.6, 1322), (917, 1322), (938, 1300), (1004.6, 1310), (1004.6, 1376.4), (897.6, 1376.4)]]
    R = [schuin_95(821.6, 1116.6, 17, 15, -42), schuin_95(884.8, 1117, 17, 15, 42), [(804, 1147, 810.6, 1158), (810.6, 1144, 816.2, 1162)], [(804, 1185, 810.6, 1196), (810.6, 1182, 816.2, 1200)], [(783, 1210, 794.4, 1214.4), (780, 1214.4, 798, 1219.2)], schuin_95(739, 1227, 9, 16, -42), schuin_95(739, 1308, 10, 16, 42), [(780, 1315, 796, 1321), (776, 1308.8, 801, 1315)], schuin_95(1014.6, 1228, 18, 18, 45), schuin_95(1014.6, 1295, 18, 18, -45),
         [(917.6, 1126, 925, 1131.6), (914, 1131.6, 928, 1137.2)], schuin_95(948, 1140, 12, 17, 45), (950, 1152.6, 963, 1183), (950, 1193.6, 963, 1204), (916, 1367, 921.6, 1377), (930.4, 1367, 937, 1377), (944.4, 1367, 951, 1377), (970, 1367, 977, 1377), (986, 1367, 992, 1377), (995, 1323, 1005, 1336), (995, 1351.6, 1005, 1365)]
    O = [(842.6, 1098, 864, 1112), (848.4, 1235, 867, 1247), (721, 1256, 731, 1281), (841, 1262, 851, 1274), (850, 1320, 865.4, 1332), (876.6, 1320, 892, 1332), (905, 1320, 911.6, 1331.6), (904, 1264, 913, 1272), schuin_95(923, 1319.6, 7, 13, -40), schuin_95(949.6, 1295.6, 13, 15, 46), (972, 1304, 993, 1318), (911, 1211.6, 921, 1222)]
    W, K = huis_95(g, [unary_union([vlak_(v) for v in M]).difference(unary_union([vlak_(v) for v in binnen]))], R, O, z, h, 32, [(A, WIT_), (I, N), (Point(*c).buffer(23.5, 14), N)], uit=[(891.9, 1165, 899, 1180), (1025.9, 1253, 1032, 1269), (907.4, 1165, 911.6, 1169.4), (907.4, 1175.6, 911.6, 1180), (871.9, 1259, 878, 1267), [(818, 1211.2), (826.6, 1216.6), (824, 1220.4), (819.6, 1218)], schuin_95(881.4, 1222, 9, 3, -39)])
    trap2_95(g, [recht(901.5, 1186.1, 909.5, 1209, 9, '^')], z, z+9); trap2_95(g, [wentel(*c, 7.6, (880, 1218, 934, 1268), 74, -254, 21)], z, z+h-1.5); zet_(g, boogmuur(*c, 6.6, 7.5, -254, 74), 0, z+h, HOUT)
    n = lambda V, b=1.2: zet_(g, unary_union([vlak_(v) for v in V]).difference(W.buffer(.05)), 0, z-b, N)
    # de glazen erker, de veranda, het balkon en de voorhal met zuilen
    P = [(834, 1098.6), (834, 1077), (853.6, 1064.4), (873.6, 1077), (873.6, 1098.6)]; n([P]); hek_95(g, P, z-1.2, 1.8, 6, los=3); [zet_(g, Point(*p).buffer(1.5, 6), 0, z+h-4, HOUT) for p in P]
    n([(772, 1122, 805, 1211)]); hek_95(g, [(804.6, 1124), (774.4, 1124), (774.4, 1210.6)], z-1.2, 2.6, 6, los=3); [zet_(g, Point(775.4, y).buffer(1.9, 6), 0, z+h-4, HOUT) for y in (1126, 1145.4, 1165, 1191.6)]
    n([(704, 1240.6, 722, 1295)]); hek_95(g, [(707, 1250), (707, 1286)], z-1.2, 2.6, 6)
    n([(835.6, 1331, 897.6, 1358)])
    for x, y in ((708.6, 1245.6), (708.6, 1290.6), (840, 1353.4), (881, 1353.4)): zet_(g, box(x-4.4, y-4.4, x+4.4, y+4.4), 0, z+3, N); zet_(g, Point(x, y).buffer(2.8, 8), z+3, z+h-1, N)
    zet_(g, Point(905.1, 1368.9).buffer(12, 10).intersection(box(905.1, 1350, 922, 1368.9)).difference(Point(909.6, 1364.4).buffer(2.4, 6)), z, z+5, HOUT); zet_(g, Point(909.6, 1364.4).buffer(2.4, 6), z, z+1, ZWART)


@blad(B_95, 'Onderdeelen en beginselen: trappen, bordessen en plattegronden', (-26, 12), 1581)
def _(b, H):
    g = Gevel(b, H, B_95)
    for f in (fig_1a, fig_1b, fig_2a, fig_2b, fig_3, fig_4, fig_5, fig_6a, fig_6b, fig_7, fig_8, fig_9, fig_10, fig_11, fig_12, fig_13, fig_14, fig_15, fig_16, fig_17, fig_18, fig_19, fig_20, fig_21, fig_22, fig_23, fig_24,
              fig_25a, fig_25b, fig_26, fig_27, fig_28, fig_29): f(g)
