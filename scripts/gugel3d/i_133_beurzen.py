"""Gugel, plaat III.37: doorsneden van beursgebouwen en kuurhuizen: Weenen (1), Berlijn (2), de Cursalon te Weenen (3), Brückenau (4) en Ischl (5). De zalen zijn opengesneden: het snijvlak
vooraan, de zijwanden lopen naar achteren en de versierde wand staat achteraan. De diepte van de zalen is kleiner genomen dan die van het gebouw, zodat de achterwand niet te ver weg ligt."""
from i_124_concertzalen import *

B_133 = '167L'


# ---- Hulpen ----
def ruitglas(g, q, d, stap=7., b=.7, mat=HOUT, recht_=0):
    """Glas met een net van schuine (of rechte) roeden in het vlak q op diepte d, met een smalle rand."""
    plak(g, q, d+.9, d+1.3, GLAS); plak(g, q.difference(q.buffer(-1.1, join_style=2)), d-.6, d+2, mat); x0, y0, x1, y1 = q.bounds; h = y1-y0; n = int((x1-x0+h)/stap)+1
    L = [[(x0+i*stap, y0), (x0+i*stap, y1)] for i in range(1, n)]+[[(x0, y0+i*stap), (x1, y0+i*stap)] for i in range(1, n)] if recht_ else [[(x0+i*stap-h*k, y0), (x0+i*stap-h*(1-k), y1)] for i in range(n+1) for k in (0, 1)]
    plak(g, unary_union([LineString(l).buffer(b/2, cap_style=2) for l in L]).intersection(q.buffer(-.8, join_style=2)), d, d+1.8, mat)


def boogrand(g, c, r, geb, onder, d, leden_='r1.4+1 o1.8+.8 r1+.4', mat=N, ry=None):
    """Archivolt met rechte stijlen tot `onder`, op de wand op diepte d."""
    g.lijst([*([(c-r, onder)] if onder > geb+.5 else []), *cirkelboog(c, geb, r, 180, 0, ry or r), *([(c+r, onder)] if onder > geb+.5 else [])], leden_, -d, 0, mat, .5)


def nisbeeld(g, c, d, y0, y1, s=1.):
    """Een nis met zuiltjes, een fronton en een beeld: van y0 (top van het fronton) tot y1 (onderkant van de plint). Geeft het gat in de wand."""
    h = y1-y0; q = poort(c-9*s, c+9*s, y0+h*.78, y0+h*.32); [plak(g, (c+k*13*s-2.4*s, y0+h*.22, c+k*13*s+2.4*s, y0+h*.8), d-3, d, N) for k in (-1, 1)]; plak(g, (c-18*s, y0+h*.78, c+18*s, y0+h*.83), d-5, d, N); plak(g, (c-16*s, y0+h*.83, c+16*s, y1), d-3.6, d, N)
    plak(g, (c-17*s, y0+h*.11, c+17*s, y0+h*.22), d-4.4, d, N); plak(g, Polygon([(c-20*s, y0+h*.12), (c, y0), (c+20*s, y0+h*.12)]), d-6, d, N); plak(g, box(c-14*s, y0+h*.2, c+14*s, y0+h*.79).difference(q), d-1, d, WIT); plak(g, q, d+5, d+6, BAK)
    t = y0+h*.78; k = h*.4; plak(g, (c-4*s, t-h*.06, c+4*s, t), d-2, d+4, N); g.draai(c, t-h*.06, 2.8*s, [(0, 0), (k*.3, -.5*s), (k*.48, .3*s), (k*.6, -.6*s), (k*.72, .5*s), (k*.8, -.4*s), (k*.83, -1.7*s), (k*.88, -.9*s), (k*.95, -1*s), (k, -2.6*s)], -d-1, mat=MARMER); return q


def pui(g, c, w, y0, y1, d, deel=(.5, .24), mat=NOTEN, top=0):
    """Een houten portaal in een boog: een brede deur in het midden met panelen onder en glas boven, en twee smalle zijden; met `top` een fronton."""
    m = w*deel[0]; plak(g, box(c-w, y0, c+w, y1).difference(unary_union([box(c-m+1, y0+3, c-.7, y1), box(c+.7, y0+3, c+m-1, y1), box(c-w+1.4, y0+3, c-m-1.4, y1), box(c+m+1.4, y0+3, c+w-1.4, y1)])), d-1.4, d+1.4, mat); h = y1-y0
    for a, e in ((c-m+1, c-.7), (c+.7, c+m-1), (c-w+1.4, c-m-1.4), (c+m+1.4, c+w-1.4)): plak(g, (a, y0+3, e, y1-h*.3), d-.2, d+.2, GLAS); plak(g, (a, y1-h*.3, e, y1), d-.6, d+.8, mat); g.lijst([(a+1, y1-h*.26), (a+1, y1-2), (e-1, y1-2), (e-1, y1-h*.26)], 'r.8+.6', -d+.6, 1, mat, .3)
    plak(g, (c-w-1, y0-2, c+w+1, y0), d-3, d+1.4, mat)
    if top: plak(g, (c-m-3, y0-6, c+m+3, y0-2), d-3.4, d+1, mat); plak(g, Polygon([(c-m-5, y0-6), (c, y0-6-top), (c+m+5, y0-6)]), d-4.4, d+1, mat)


def gordijn(g, vak, d, mat=RO, w=3.4):
    """Een geplooid gordijn, of twee opengeslagen banen."""
    x0, y0, x1, y1 = vak; n = max(2, round((x1-x0)/w)); k = (x1-x0)/n; [g.draai(x0+(i+.5)*k, y1, k*.52, [(0, 0), (y1-y0, 0)], -d, mat=mat) for i in range(n)]


def triglief(g, X, y0, y1, d, b=4., mat=N): [plak(g, (x-b, y0, x+b, y1), d-2.6, d, mat) for x in X]; [plak(g, (x-b*.7+i*b*.55, y0+1, x-b*.7+i*b*.55+b*.26, y1), d-3.4, d-2.4, mat) for x in X for i in range(3)]


def nokhek(g, x0, x1, y0, y1, d, stap=9.3, mat=STAAL): [plak(g, (x-.7, y0, x+.7, y1), d-.7, d+.7, mat) for x in np.arange(x0, x1+.1, stap)]; plak(g, (x0-1, y0, x1+1, y0+1.2), d-.8, d+.8, mat)


def dakweer(g, x0, x1, y0, y1, d, n, posten, mat=N):
    """Een balustrade op een kroonlijst, met posten."""
    [borstwering(g, a+4, e-4, y0, y1, d+3, n, mat, 1.2, 1.8) for a, e in zip(posten, posten[1:])]; [plak(g, (max(x0, x-4), y0-.4, min(x1, x+4), y1), d, d+6, mat) for x in posten]


def beeldje(g, x, d, onder, h, mat=MARMER): k = h; g.draai(x, onder, h*.15, [(0, 0), (k*.08, 0), (k*.1, -h*.03), (k*.45, -h*.02), (k*.62, h*.02), (k*.72, -h*.03), (k*.8, h*.01), (k*.84, -h*.09), (k*.9, -h*.05), (k*.96, -h*.06), (k, -h*.14)], -d, mat=mat)


# ---- 1: beurszaal te Weenen ----
def wand_1(g, cs, zuilen, d, midden=None, x0=0, x1=0):
    """De twee verdiepingen van de zaalwand: bogen op `cs`, zuilen op `zuilen`. Geeft de gaten in de wand."""
    G = []
    for y, geb, r, top_, s in ((618, 541, 31, 555, 0), (458, 380, 31, 396, 1)):
        for c in cs:
            q = poort(c-r, c+r, y, geb).intersection(box(x0, 0, x1, 9e3)); G.append(q); boogrand(g, c, r, geb, geb, d, 'r1.6+1.2 o2+.8 r1.4+.4') if c-r > x0 and c+r < x1 else g.lijst([p for p in cirkelboog(c, geb, r, 180, 0, r) if x0 < p[0] < x1], 'r1.6+1.2 o2+.8 r1.4+.4', -d, 0, N, .5)
            [wandlijst(g, max(x0, a), min(x1, e), geb-1, geb+5, d, 'r1.2+.6 o2+1.2 r1.4+.6', N) for a, e in ((c-r-7, c-r), (c+r, c+r+7)) if min(x1, e)-max(x0, a) > 1]; plak(g, box(c-3.4, geb-r-8, c+3.4, geb-r+1).intersection(box(x0, 0, x1, 9e3)), d-3.4, d, N)
            if midden != c: ruitglas(g, poort(c-r, c+r, top_+16, geb).intersection(box(x0, 0, x1, 9e3)), d+5, 8.4); [pui(g, c, 26, top_+16, y, d+5, (.62, .3), NOTEN, 7)] if c-26 > x0 and c+26 < x1 else [plak(g, box(c-r, top_+16, c+r, y).intersection(box(x0, 0, x1, 9e3)), d+5, d+7, NOTEN)]
        for x in zuilen: g.zuil(x, y-1, y-115 if not s else 343, 5.8, 'dorisch' if not s else 'korinthisch', -d+4, 14, mat=ROODMARMER if s else MARMER); plak(g, (max(x0, x-10), y-1, min(x1, x+10), y+1.4), d-14, d, N)
    a, e = x0, x1; wandlijst(g, a, e, 496, 504, d-5, 'r2.4+.8 r3+.8 o1.4+1', N); plak(g, (a, 484, e, 504), d-5, d, WIT); triglief(g, [x for x in np.arange(cs[len(cs)//2]-14*17.1, cs[len(cs)//2]+14.2*17.1, 17.1) if a+4 < x < e-4], 485, 496, d-5, 3.4); wandlijst(g, a, e, 474, 485, d-7, 'r1.6+1 o2+1.6 r3.4+2.4 o2+1.6 r1.4+.6', N)
    plak(g, (a, 459, e, 474), d-9, d-6, N); vakken(g, d-9, (a+1, 460.4, e-1, 472.6), l='r1+.8', mat=N); [g.knop(x, 466.5, 3.2, 't1.2+.8 k2+.6', -d+9, N) for x in np.arange(a+6, e-4, 8.6)]
    wandlijst(g, a, e, 333, 343, d-6, 'r3+.6 r3+.8 o2+1.4', N); plak(g, (a, 319, e, 343), d-6, d, N); wandlijst(g, a, e, 308, 320, d-6, 'r1.6+.6 r2+1 o2+1.6 r3+2.2 o2.4+1.6 r1+.4', N); [g.knop(x, 326, 4, 't1.2+.8 k2+1', -d+6, KOPER) for x in [*zuilen]]; [slinger(g, x, x+14, 324, 4, d-6, 5, 1.5, KOPER) for z in zuilen for x in (z+8, z+26, z+46, z+62) if x+14 < e-3 and x > a+3]
    return G


def lunet(g, c, d, x0, x1):
    """Een halfrond bovenlicht in drieën, onder een steekgewelfje. Geeft het gat."""
    r, y = 32, 307; q = poort(c-r, c+r, y, y-.1).intersection(box(x0, 0, x1, 9e3)); s = unary_union([box(c+k*13-2.2, 200, c+k*13+2.2, 400) for k in (-1, 1)]); [ruitglas(g, k.buffer(-1, join_style=2), d+3, 5.4, .6, N) for k in delen(q.difference(s)) if k.area > 40]
    plak(g, q.difference(unary_union([k.buffer(-1, join_style=2) for k in delen(q.difference(s))])), d+.5, d+6, N); [g.draai(c+k*13, y, 2, [(0, .8), (3, .4), (4, 0), (24, -.3), (26, .8), (30, .8)], -d, mat=N) for k in (-1, 1) if x0+3 < c+k*13 < x1-3]; g.lijst([p for p in cirkelboog(c, y, r, 180, 0, r) if x0-.1 < p[0] < x1+.1], 'r2+1.4 o2+1 r1.4+.6', -d, 0, N, .5); return q


def fig_1a(g):
    c, T = 446.5, 129; Z = (318, 404, 489, 575)
    # de achterwand van de zaal
    B = (361, 446.5, 532); G = wand_1(g, B, Z, T, None, 238, 655); L = [lunet(g, x, T, 238, 655) for x in (280, 363, 446.5, 530, 613)]; N_ = [nisbeeld(g, x, T, y0, y1) for x in (280, 613) for y0, y1 in ((535, 618), (381, 458))]
    [vakken(g, T, (x-13, 517, x+13, 530), l='r1.4+1 o1+.6', mat=N) for x in (280, 613)]; plak(g, box(238, 258, 655, 620).difference(unary_union([*G, *L, *N_])), T, T+6, WIT); [g.pilaster(x-5.4, x+5.4, y-1, t, -T+3, 'r3+1.4 o2-1', 'r2+.8 o3+1.4 r2+.6', 3, T+3, N) for x in (247, 646) for y, t in ((618, 504), (458, 343))]
    wandlijst(g, 238, 655, 258, 268, T, 'r1.6+.8 r2+1 o2.4+1.8 r1.6+1', N); [plak(g, Polygon([(x-12, 271), (x+12, 271), (x+6, 281), (x-6, 281)]), T-1.6, T, KOPER) for x in (321.5, 404.7, 488.3, 571.5)]
    def helft():
        # gesneden zaalmuur met arcade eronder
        snij(g, '225,223 233,223 233,305 238,305 238,352 230,352 230,472 220,472 220,305 225,305', T, WIT); snij(g, '221,472 248,472 248,500 252,503 252,510 226,510 226,500 221,496', T, WIT); O = [poort(-31, 31, 621, 541), poort(55, 117, 621, 541)]; zijmuur(g, 230, 246, 510, 620, T, O, WIT); [[langs(g, unary_union([Point(m, 541).buffer(34.5, 16), box(m-34.5, 541, m+34.5, 546)]).difference(unary_union([Point(m, 541).buffer(31, 16), box(m-31, 541, m+31, 700)])).intersection(box(0, 480, T, 546)), x-.8, x+.8, N) for m in (0, 86)] for x in (229.4, 246.8)]
        [g.zuil(248, 617, 510, 5, 'dorisch', -d, 12, mat=MARMER) for d in (43,)]; [g.zuil(241, 457, 352, 5, 'korinthisch', -d, 12, mat=ROODMARMER) for d in (8, 43, 86)]; langs(g, box(0, 458, T, 474), 253, 256, N); langs(g, box(0, 474, T, 480), 248, 259, N); langs(g, box(0, 319, T, 343), 238, 246, N); langs(g, box(0, 308, T, 319), 238, 251, N); snij(g, (246, 474, 254, 484), T, N); [langs(g, box(d, 485, d+7, 496), 247.4, 250.6, N) for d in np.arange(4., T-8, 17)]
        # zijbeuk met kruisgewelf
        snij(g, vul(157, 226, 494, 510, 499), T, WIT); snij(g, '119,474 134,474 134,490 157,490 157,512 131,512 131,620 119,620', T, WIT); q = poort(163, 219, 541, 541); ruitglas(g, q, T+3, 6.4); boogrand(g, 191, 28, 541, 541, T, 'r2+1.4 o2+1 r2+.6'); boogrand(g, 191, 34, 541, 541, T, 'r1.4+.8 o1+.4'); deur_96(g, (179, 570, 203, 619), T-1.8, 3, ((0, .16), (.2, .32), (.38, 1)), 2, NOTEN, N, 1.6, 2); plak(g, Polygon([(171, 561), (191, 550), (211, 561)]), T-5, T, N); plak(g, (173, 561, 209, 567), T-3.4, T, N)
        plak(g, box(131, 498, 230, 620).difference(q), T, T+5, WIT); wandlijst(g, 131, 230, 541, 550, T, 'r1.6+.8 r2+1 o2+1.4 r1.4+.6', N); vakken(g, T, (145, 512, 153, 538), (227, 512, 230, 538), l='r1+.7', mat=N); [g.knop(149, y, 2.4, 't1+.7 k1+.4', -T, N) for y in (516, 525, 534)]; [g.pilaster(x-4, x+4, 619, 550, -T+2, 'r3+1.2 o2-.8', 'r1.4+.6 o1.4+.8', 0, T+2, N) for x in (148, 162, 221)]; langs(g, box(0, 541, T, 550), 131, 134, N)
        [langs(g, Polygon([(d, 512), (d, 620), (d+8, 620), (d+8, 512)]), 131, 135, N) for d in (0, 39, 82, 121)]
        # kap: gesneden dak met vakwerkspanten
        dakvlak(g, (c, 188), (226, 243), 2.4, 0, T, LOOD); f = lambda x: 188+55*(c-x)/220.5
        for d in (.8, 42, 84, T-3.8):
            balk_(g, (c, 194), (236, 246.5), 4.6, d, d+3, STAAL); balk_(g, (290, 257), (c, 257), 4, d, d+3, STAAL); balk_(g, (238, 270), (290, 257), 3, d, d+3, STAAL); balk_(g, (238, 247), (238, 270), 3, d, d+3, STAAL)
            K = [(280, 257), (325, 257), (373, 257), (421, 257)]; [balk_(g, (x, 256), (x+k, f(x+k)+7), 2, d+.5, d+2.5, STAAL) for x, _ in K for k in (-23, 23) if x+k < c+1]
        gording(g, (c-10, 196), (240, 247), T, 7, 3, HOUT, -3); snij(g, (238, 259, c, 261), T, WIT, MORTEL)
        # vloer en kelder
        snij(g, (134, 620, c, 624), T, N, BAK); [snij(g, (a, 624, e, 640), T, WIT, MORTEL) for a, e in ((246, 329), (329, c))]; snij(g, vul(157, 228, 624, 636, 627), T, WIT, BAK); snij(g, '119,620 134,620 134,630 157,630 157,646 139,646 139,667 119,667', T, WIT); snij(g, '226,620 246,620 246,667 236,667 236,650 228,650', T, WIT); snij(g, (246, 640, 329, 645), T, WIT); [snij(g, vul(a, e, 640, 656, 645).intersection(box(0, 0, c, 9e3)), T, WIT) for a, e in ((329, 396), (413, 480))]; [snij(g, box(a, 640, e, 656).intersection(box(0, 0, c, 9e3)), T, WIT) for a, e in ((311, 329), (396, 413))]; [plak(g, box(a, 656, e, 667).intersection(box(0, 0, c, 9e3)), d, d+12, WIT) for a, e in ((311, 329), (396, 413)) for d in (30, 100)]; plak(g, (134, 640, c, 667), T, T+5, WIT)
    beide(g, c, helft)
    [ligger(g, (232, d, 667.8), (c*2-232, d, 667.8), T, 1.6, GROND) for d in (T/2,)]
    # linkervleugel: twee kamers boven elkaar met een kolom
    D = 78; snij(g, (57, 385, 220, 398), D, WIT); snij(g, (57, 473, 220, 474), D, WIT, BAK); snij(g, (57, 474, 119, 485), D, WIT); snij(g, (57, 534, 119, 553), D, WIT); snij(g, (57, 620, 119, 628), D, WIT); snij(g, (118, 398, 128, 434), D, WIT); plak(g, (118, 434, 128, 473), 14, D, WIT); snij(g, box(57, 628, 119, 645).difference(Point(57, 667).buffer(33, 24)), D, WIT)
    q = [(179, 414, 202, 460), (57, 414, 69, 460), (57, 562, 69, 604), (57, 500, 68, 532)]; plak(g, box(57, 398, 220, 474).union(box(57, 474, 119, 667)), D, D+5, WIT, q); [g.raam(v, 2 if v[0] > 100 else 1, 2, 2, -D-1.4, HOUT, 1.2) for v in q]; g.lijst([(179, 460), (179, 414), (202, 414), (202, 460)], 'r2+1.4 o1.4+.8', -D, 0, N, .5); wandlijst(g, 175, 206, 459, 464, D, 'r1.4+.8 o2+1.4', N)
    [g.zuil(x, 472, 398, 3.6, 'dorisch', -d, 0) for x, d in ((142, 20), (175, D-4), (206, D-4), (88, 20), (73, D-4))]; [g.zuil(88, y, t, 3.6, 'dorisch', -20, 0) for y, t in ((533, 485), (619, 553))]
    dakvlak(g, (57, 353), (225, 353), 1.6, 0, D, LOOD); [balk_(g, (57, y), (220, y), 3, d, d+3, HOUT) for y in (358, 382) for d in (1, 38, D-5)]; [plak(g, (x, 358, x+3, 384), d, d+3, HOUT) for x in range(66, 215, 21) for d in (1, 38, D-5)]; nokhek(g, 57, 107, 340, 353, 40, 12.4)
    # rechterzijde: lage aanbouw, buitengevel van de vleugel en de schoorsteenzuil
    dakvlak(g, (669, 457), (777, 471), 2, 0, T-54, LOOD); [balk_(g, (672, 461), (764, 473.6), 3, d, d+3, HOUT) for d in (1, 36, T-60)]; [plak(g, (716, 466, 719, 490), d, d+3, HOUT) for d in (1, 36, T-60)]; langs(g, Polygon([(0, 471), (T-54, 471), (T-54, 620), (0, 620)]).difference(unary_union([poort(8, 32, 606, 566), poort(44, 68, 606, 566)])), 773.4, 777, WIT); snij(g, '757,604 777,604 777,667 757,667', T-54, WIT); snij(g, (777, 603, 836, 608), T-54, N, N)
    E = T-52; V = [(690, 414, 713, 456), (826, 414, 837, 456), (826, 500, 837, 526), (826, 562, 837, 603), *[(784, y, 793, y+22) for y in (425.6, 499, 576)]]; plak(g, box(672, 384, 836, 667).difference(unary_union([box(*v) for v in V]+[box(0, 474, 774, 9e3), Point(837, 667).buffer(20, 24)])), E, E+6, WIT); [g.raam(v, 2 if v[2]-v[0] > 15 else 1, 2, 1.8, -E-1.4, HOUT, 1.1) for v in V]; langs(g, box(E, 384, T, 474), 830, 836, WIT); plak(g, (672, 384, 836, 474), T-3, T, WIT)
    for v in V: g.lijst([(v[0], v[3]), (v[0], v[1]), (v[2], v[1])]+([(v[2], v[3])] if v[2] < 836 else []), 'r1.6+1 o1+.6', -E, 0, N, .5)
    [wandlijst(g, a, e, y-9, y-2, E, 'r2+1 o2+1.6 r2+1.2', N) for a, e, y in ((683, 720, 412), (818, 836, 412))]; wandlijst(g, 777, 836, 472, 482, E, 'r2+.8 r2+1 o2.4+1.6 r2+1', N); wandlijst(g, 672, 836, 362, 385, E, 'r3+1 r4+1 o3+1.8 r4+2.4 o3+2 r2+.8', N); nokhek(g, 677, 733, 352, 363, E+8, 9); nokhek(g, 783, 834, 340, 352, E+8, 10); plak(g, (780, 351, 836, 363), E+2, E+20, N); plak(g, (672, 361, 836, 364), E, T, LOOD); plak(g, (800, 537, 836, 545), E-16, E, N); plak(g, Polygon([(798, 537), (836, 530), (836, 537)]), E-18, E, N); [g.zuil(806, 603, 545, 3, 'dorisch', -E+11, 0)]
    plak(g, Point(837, 667).buffer(26, 24).difference(Point(837, 667).buffer(20, 24)).intersection(box(800, 600, 836, 667)), E-1.4, E, N); ruitglas(g, Point(837, 667).buffer(20, 24).intersection(box(800, 600, 836, 667)), E+2, 7)
    x, d = 758, E+18; plak(g, (738, 345, 777, 363), d-19, d+19, N); g.zuil(x, 345, 121, 13, 'dorisch', -d, 16, kap=26); [g.draai(x, y+13, 13, [(0, .4), (1.4, 1.2), (11.6, 1.2), (13, .4)], -d, mat=KOPER) for y in (205, 276)]; g.draai(x, 121, 9, [(0, 1), (3, 0), (28, -1), (31, 2), (36, 3.4), (38, 3)], -d, mat=N); g.draai(x, 83, 3, [(0, 0), (5, -2.4)], -d, mat=STAAL); g.lijst(ovaal(x, 76, 3, 3), 'r.8+.8', -d, 0, STAAL, .8)
    # de hogere bouwdelen achter de zaal
    F = T+8
    for s in (0, 1):
        m = (lambda a, e: (2*c-e, 2*c-a)) if s else (lambda a, e: (a, e)); a, e = m(116, 224); plak(g, (a, 250, e, 398), F, F+40, WIT); a_, e_ = m(131, 222); vakken(g, F, (a_+2, 262, e_-2, 282), l='r1.6+1.2 o1.4+.8', mat=N); a_, e_ = m(119, 127); vakken(g, F, (a_, 259, e_, 284), l='r1+.8', mat=N); [g.kroon(a-3, e+3, y1, l, -F, y0, F+30, N) for y0, y1, l in ((246, 255, 'r2+1 o2+1.6 r2+1.2'), (304, 318, 'r2+1 o3+2 r3+3 o3+2 r1.6+1'), (330, 341, 'r3+1 r3+1 o2+1'), (285, 291, 'r2+.8 o2+1'))]; g.tanden(a+2, e-2, 311, 316, 26, -F+3, 2, .6)
        P = [2*c-x if s else x for x in (122, 153, 187, 220)]; dakweer(g, a, e, 223, 246, F, 7, sorted(P)); plak(g, (a, 223, e, 226), F-1, F+7, N); beeldje(g, 2*c-123 if s else 123, F+4, 223, 27); vlak3(g, [(a, F+10, 226), (e, F+10, 226), (e, F+38, 214), (a, F+38, 214)], 1.4, LOOD)
    F = T+30; plak(g, (226, 186, 667, 262), F, F+44, WIT); g.kroon(223, 670, 188, 'r1.4+.8 o2+1.6 r2+1.4', -F, 181, F+44, N); [vakken(g, F, v, l='r1.6+1.2 o1+.6', mat=N) for v in ((267, 194, 290, 206), (602, 194, 625, 206))]; [plak(g, (x-5, y, x+5, y+5.4), F-1.4, F, N) for x in (232, 317, 403, 489, 574, 660) for y in np.arange(189, 214, 6.6)]
    dakweer(g, 226, 667, 160, 181, F, 14, (231, 317, 403, 489, 574, 661)); plak(g, (224, 160, 669, 163.4), F-1.4, F+8, N); [beeldje(g, x, F+4, 160, 28) for x in (231, 660)]; [vaas_167(g, x, F+4, 160, 12) for x in (317, 403, 489, 574)]; [(g.draai(x, 148, .8, [(0, 0), (34, -.3)], -F-4, mat=STAAL), plak(g, (x-5, 121, x, 123.4), F+3.8, F+4.2, STAAL)) for x in (316, 573.6)]
    q = [(226, F+10, 163), (667, F+10, 163), (578, F+30, 148), (314, F+30, 148)]; vlak3(g, q, 1.4, LOOD); [ligger(g, (226+441*i/28, F+10, 162), (314+264*i/28, F+30, 147), 1.2, 1.4, STAAL, .8) for i in range(29)]


def vaas_167(g, x, d, onder, h, r=5., mat=N): g.draai(x, onder, r*.6, [(0, .2), (h*.12, .2), (h*.2, -r*.35), (h*.34, -r*.4), (h*.5, r*.3), (h*.7, r*.4), (h*.82, -r*.05), (h*.9, r*.35), (h, r*.4), (h, -r*.2)], -d, mat=mat)


def fig_1b(g):
    x0, x1, T, m = 844, 1017, 62, 931; G = wand_1(g, (m-86, m, m+86), (888, 974), T, m, x0, x1); L = [lunet(g, c, T, x0, x1) for c in (m-86, m, m+86)]
    # het middenvak: een deur met fronton beneden en een portaal met zuilen boven
    q = poort(m-28, m+28, 541, 541); ruitglas(g, q, T+3, 6.6); boogrand(g, m, 28, 541, 541, T, 'r1.4+1 o1.4+.6'); W = [(m-10.6, 568, m+10.6, 619), (m-10.6, 412, m+10.6, 458)]; plak(g, box(m-31, 541, m+31, 619).difference(box(*W[0])), T+4, T+9, WIT); wandlijst(g, m-31, m+31, 541, 549, T+4, 'r1.6+.8 r2+1 o2+1.4 r1.4+.6', N); g.deur(W[0], 2, ((0, .16), (.2, .32), (.38, 1)), -T-5.4, NOTEN, 2, 'o1.2+.8'); g.lijst([(m-10.6, 619), (m-10.6, 568), (m+10.6, 568), (m+10.6, 619)], 'r2+1.6 o1.4+.8', -T-4, 0, N, .5); plak(g, (m-18, 560, m+18, 565), T, T+4.2, N); plak(g, Polygon([(m-21, 560), (m, 551), (m+21, 560)]), T-1.6, T+4.2, N)
    ruitglas(g, poort(m-31, m+31, 400, 380), T+5, 8.4); plak(g, box(m-31, 400, m+31, 458).difference(box(*W[1])), T+4, T+9, WIT); g.deur(W[1], 2, ((0, .14), (.2, .5), (.54, .72), (.76, 1)), -T-5.4, NOTEN, 2, 'o1.2+.8'); [g.zuil(m+s*15, 457, 400, 3, 'dorisch', -T+1, 0, mat=ROODMARMER) for s in (-1, 1)]; plak(g, (m-20, 390, m+20, 400), T-4, T+4, N); plak(g, Polygon([(m-23, 390), (m, 377), (m+23, 390)]), T-6, T+4, N); g.knop(m, 405, 4, 't1.4+1 k1.6+.8', -T-3, KOPER)
    plak(g, box(x0, 258, x1, 620).difference(unary_union([*G, *L])), T, T+5, WIT); wandlijst(g, x0, x1, 258, 268, T, 'r1.6+.8 r2+1 o2.4+1.8 r1.6+1', N); [plak(g, Polygon([(x-12, 271), (x+12, 271), (x+6, 281), (x-6, 281)]), T-1.6, T, KOPER) for x in (888, 974)]
    for y0, y1 in ((571, 619), (412, 459)):                              # de halve puien links en rechts
        plak(g, (x0, y0-3, x0+32, y0), T+2.4, T+7, NOTEN); plak(g, (x1-31, y0-3, x1, y0), T+2.4, T+7, NOTEN); [(plak(g, (a, y0+2, e, y1-15), T+4.6, T+5.4, GLAS), vakken(g, T+5, (a, y1-13, e, y1-2), l='r.8+.6', mat=NOTEN)) for a, e in ((x0+1.4, x0+12), (x0+15, x0+30), (x1-29, x1-14), (x1-11.6, x1-1.4))]
    # kap, vloer en kelder
    langskap(g, x0, x1, 188, 256, T, (888, 974), 8, LOOD, STAAL); snij(g, (x0, 256, x1, 259), T, WIT, BAK); snij(g, (x0, 620, x1, 624), T+9, N, BAK); snij(g, (x0, 624, x1, 641), T, WIT, MORTEL); [snij(g, vul(a, e, 641, 660, 646).intersection(box(x0, 0, x1, 9e3)), T, WIT) for a, e in ((m-119, m-52), (m-34, m+34), (m+52, m+119))]; [snij(g, (a, 641, e, 660), T, WIT) for a, e in ((m-52, m-34), (m+34, m+52))]; [plak(g, (a, 660, e, 717), T-14, T, WIT) for a, e in ((m-52, m-34), (m+34, m+52))]
    K = [(m-10, 676, m+10, 716), (990, 681, 1011, 716), (844, 681, 853, 716)]; H_ = (m-13, 660, m+13, 672); plak(g, box(x0, 641, x1, 718).difference(unary_union([box(*k) for k in [*K, H_]])), T, T+5, WIT); [g.deur(k, 2 if k[2]-k[0] > 12 else 1, ((0, .16), (.22, .36), (.42, 1)) if k is K[0] else ((0, .24), (.3, .66), (.72, 1)), -T-1.4, NOTEN, 1.8, 'o1+.7') for k in K]; ruitglas(g, box(*H_), T+1, 4); g.lijst([(m-14, 716), (m-14, 659), (m+14, 659), (m+14, 716)], 'r2+1.4 o1.4+.8', -T, 0, N, .5); [g.lijst([(k[0], 716), (k[0], 681), (k[2], 681)]+([(k[2], 716)] if k is K[1] else []), 'r1.6+1 o1+.6', -T, 0, N, .5) if k is K[1] else g.lijst([(844, 681), (853, 681), (853, 716)], 'r1.6+1 o1+.6', -T, 0, N, .5) for k in K[1:]]; snij(g, (x0, 717, x1, 720), T+5, N, BAK)



# ---- 2: beurszaal te Berlijn ----
def fig_2(g):
    c, T = 300.5, 132; C = [c+53.7*i for i in range(-3, 4)]; X = [c+53.7*(i+.5) for i in range(-3, 3)]
    # achterwand: arcade boven, pilasters beneden
    A = [poort(x-20.6, x+20.6, 1268, 1195) for x in C]; plak(g, box(118, 1135, 483, 1286).difference(unary_union(A)), T, T+6, WIT); [boogrand(g, x, 20.6, 1195, 1195, T, 'r1.8+1.2 o1.6+.8 r1.8+.8 r1.2+.5') for x in C]; [g.raam(poort(x-19, x+19, 1266, 1195), 2, [1231, 1196], 2, -T-14, HOUT, 1.2) for x in C]; plak(g, box(118, 1140, 483, 1286).difference(unary_union([poort(x-19, x+19, 1266, 1195) for x in C])), T+12, T+16, WIT); [langs(g, box(T+5.8, 1268, T+13, 1271), a, e, WIT) for a, e in ((119, 482),)]
    for x in X: g.zuil(x, 1272, 1192, 4.2, 'korinthisch', -T+1, 0, mat=ROODMARMER); g.knop(x, 1161, 5, 'r1+1 h1.4-.6 k2.4+1.4', -T, KOPER); plak(g, (x-6.4, 1190, x+6.4, 1194), T-6, T, N)
    banden(g, 118, 483, T, (1135, 1141, 'r1.4+.8 o2+1.4 r1.6+.8'), (1149, 1153, 'r1.4+.6 o1.4+.8'), (1286, 1296, 'r2+1 o2.4+1.8 r3+2.2 o2+1'), (1299, 1311, 'r3+.6 r3+.8 r3+.6 o2+1.4'), mat=N); [g.knop(x, 1145, 2, 'k2+1', -T, KOPER) for x in np.arange(122., 481, 6)]; F = T-6; plak(g, (118, 1271, 483, 1286), F, T, N); wandlijst(g, 118, 483, 1270.4, 1274, F, 'r1.2+.6 o1.4+1', N)
    [vakken(g, F, (x-19, 1275, x+19, 1284), l='r1+.7', mat=N) for x in C]; [g.knop(x+k*6.6, 1279.6, 2.4, 't1+.7 k1+.4', -F, KOPER) for x in C for k in (-2, -1, 0, 1, 2)]
    V = [(x-18, 1315, x+18, 1365) for x in C]; plak(g, (118, 1296, 483, 1392), T, T+6, WIT, V)
    for v in V: g.raam(v, 2, [1338], 2, -T-1.6, HOUT, 1.2); g.lijst([(v[0], 1366), (v[0], 1315), (v[2], 1315), (v[2], 1366)], 'r2+1.4 o1.4+.8', -T, 0, N, .5); wandlijst(g, v[0]-3, v[2]+3, 1365, 1369, T, 'r1.4+.8 o1.8+1.4', N); vakken(g, T, *[(v[0]+i*12.4, 1371, v[0]+11+i*12.4, 1380) for i in range(3)], l='r1+.7', mat=N)
    [g.pilaster(x-6, x+6, 1386, 1300, -T+3, 'r4+1.4 o2-1', 'r2+.8 o3+1.4 r2+.6', 0, T+3, MARMER) for x in X]; banden(g, 118, 483, T, (1381, 1388, 'r4+1.6 o1.6-1'), mat=N)
    def helft(rechts):
        # gesneden muren, de smalle galerijen en de kelder
        s = (lambda a, e: (2*c-e, 2*c-a)) if rechts else (lambda a, e: (a, e)); a, e = s(81, 92); O = [poort(d, d+22, 1266, 1200) for d in (14, 55, 96)]; P = [box(d, 1318, d+22, 1366) for d in (14, 55, 96)]; zijmuur(g, a, e, 1118, 1388, T, [*O, *P], WIT); [zijraam(g, (a+e)/2, d, d+22, y0, y1, 2, 3, 2, 1.1) for d in (14, 55, 96) for y0, y1 in ((1188, 1266), (1318, 1366))]
        a, e = s(110, 119); D_ = (8, 49, 90, 131); zijmuur(g, a, e, 1066, 1272, T, [poort(p+1, q-1, 1272, 1194) for p, q in zip(D_, D_[1:])]+[box(-1, 1172, 7, 1273)], WIT); [g.zuil((a+e)/2, 1272, 1192, 4.2, 'korinthisch', -d, 0, mat=ROODMARMER) for d in D_[:-1]]; a, e = s(108, 121); [snij(g, (a, 1272, e, 1311), T, N)]; [g.zuil((a+e)/2, 1386, 1311, 4.4, 'dorisch', -d, 0, mat=MARMER) for d in D_[:-1]]; a, e = s(119.5, 122); langs(g, box(0, 1286, T, 1296), a, e, N); langs(g, box(0, 1135, T, 1152), a, e, N)
        a, e = s(92, 110); snij(g, (a, 1282, e, 1286), T, N, BAK); snij(g, vul(a, e, 1286, 1300, 1293), T, WIT); snij(g, (a, 1118, e, 1122), T, WIT, BAK); q = poort(a+3, e-3, 1264, 1192); plak(g, (a, 1118, e, 1388), T, T+5, WIT, [q]); g.raam(q, 2, 3, 1.6, -T-1.4, HOUT, 1); vakken(g, T, (a+3, 1318, e-3, 1378), l='r1.4+1 o1+.6', mat=N); wandlijst(g, a, e, 1152, 1172, T, 'r2+1 h8+3 r2+1 o3+1.6 r3+1', N)
        a, e = s(80, 93); snij(g, (a, 1388, e, 1440), T, N); snij(g, (a-2, 1440, e+2, 1446), T, N); a, e = s(108, 117); snij(g, (a, 1392, e, 1440), T, N); snij(g, (a-2, 1440, e+2, 1446), T, N); a, e = s(93, 108); snij(g, vul(a, e, 1392, 1402, 1394), T, WIT); plak(g, box(a, 1392, e, 1433).difference(poort(a+2, e-2, 1434, 1424)), T-30, T-26, WIT)
        # karyatide onder de spant
        a, e = s(121, 133); [(karyatide(g, (a+e)/2, d+3, 1136, 1108, N), plak(g, (a-1, 1105, e+1, 1109), d-1, d+6, N)) for d in (1, 44, 87, T-8)]
    helft(0); helft(1); snij(g, (92, 1388, 510, 1392), T, N, BAK); snij(g, (80, 1433, 600, 1438), T, N, BAK)
    for x in C: snij(g, vul(x-23, x+23, 1392, 1402, 1395).intersection(box(117, 0, 484, 9e3)), T, WIT); [plak(g, vul(x-23, x+23, 1396, 1402, 1398).buffer(0), d, d+6, N) for d in (T-3,)]
    [snij(g, (x-3.9, 1392, x+3.9, 1402), T, WIT) for x in X]; [g.zuil(x, 1433, 1402, 2.6, 'dorisch', -d, 0, mat=STAAL) for x in X for d in (6, 48, 90)]; plak(g, (117, 1392, 484, 1433), T, T+5, WIT, [poort(x-13, x+13, 1433, 1412) for x in C]); plak(g, (117, 1392, 484, 1433), T+8, T+10, LEI)
    # het gewelf met de sikkelspanten
    R, cy = 472.7, 1545.7; b = lambda r, x: cy-math.sqrt(r*r-(x-c)**2); xs = np.linspace(121, 480, 37); rib = lambda r0, r1, xs=xs: Polygon([*[(x, b(r1, x)) for x in xs], *[(x, b(r0, x)) for x in xs[::-1]]]); D = (.6, 44, 87, T-5)
    W = np.linspace(121, 480, 15)
    for d in D:
        plak(g, rib(R, R+18.6), d, d+4.4, N); plak(g, rib(R, R+3), d-.6, d+5, N); plak(g, rib(R+15.4, R+18.8), d-.6, d+5, N)
        [balk_(g, (x, b(R+2.6, x)), (c+(x-c)*(R+16)/R, b(R+2.6, x)-13), 2, d-.5, d+.4, N) for x in W[1:-1]]
        for p, q in zip(W, W[1:]):
            m = (p+q)/2; y = b(R+9.4, m); [g.knop(m+k*6, y+k*6*(m-c)/R, 3.2, 't1+.8 k1.6+.8', -d, KOPER) for k in (-1, 1)]
    snij(g, rib(R+19, R+22), T, PAN, BAK); [plak(g, rib(R+22, R+27), d, d+4, PAN) for d in (22, 65, 108)]; k = lambda x: b(R+22, x)
    for p, q in zip(W, W[1:]): m = (p+q)/2; h = (q-p)*.36; plak(g, Polygon([(m-h, k(m-h)+1), (m-h*.9, k(m)-4), (m-h*.4, k(m)-7), (m+h*.4, k(m)-7), (m+h*.9, k(m)-4), (m+h, k(m+h)+1)]), .4, 3, PAN)
    top = lambda x: 1304-math.sqrt(285**2-(x-c)**2); X_ = np.linspace(121, 480, 13)
    for d in D:
        plak(g, Polygon([*[(x, top(x)-1.6) for x in xs], *[(x, top(x)+1.6) for x in xs[::-1]]]), d, d+4.4, STAAL); [balk_(g, (x, top(x)), (x, b(R+20, x)), 2, d+.6, d+3.8, STAAL) for x in X_[1:-1]]; [balk_(g, (X_[i], top(X_[i])), (X_[i+1 if X_[i] < c-1 else i-1], b(R+20, X_[i+1 if X_[i] < c-1 else i-1])), 1.7, d+1, d+3.4, STAAL) for i in range(1, 12) if abs(X_[i]-c) > 2]
        balk_(g, (c, 996), (c, 1020), 2.6, d+.4, d+4, STAAL); [plak(g, (x-1.5, y, x+1.5, top(x)), d+.4, d+4, STAAL) for x, y in ((247, 1016), (354, 1016), (191, 1036), (410, 1038), (141, 1053), (460, 1055))]; balk_(g, (262, 1007), (339, 1007), 2.4, d+.5, d+3.9, STAAL); P = [(60, 1080.5), (c, 996.5), (462, 1053.5), (512, 1104)]; [balk_(g, p, q, 3, d+.2, d+4.2, STAAL) for p, q in zip(P, P[1:])]; [balk_(g, *l, 2, d+.6, d+3.8, STAAL) for l in (((92, 1117), (114, 1092)), ((92, 1117), (112, 1117)), ((489, 1117), (510, 1117)), ((489, 1098), (508, 1115)))]
    P = [(60, 1078), (c, 993.6), (462.6, 1050.8), (514.6, 1103)]; [dakvlak(g, p, q, 1.6, 0, T, LOOD) for p, q in zip(P, P[1:])]; Q = lambda x: 1078+(993.6-1078)*(x-60)/(c-60) if x < c else 993.6+(1050.8-993.6)*(x-c)/(462.6-c); [snij(g, (x-1.4, Q(x)+2.6, x+1.4, Q(x)+5.2), T, STAAL, STAAL) for x in (100, 141, 191, 247, 354, 410, 455)]
    # borstwering en porticus rechts, aangrenzende kamer links
    snij(g, '520,1110 532,1114 528,1118 525,1124 525,1160 522,1172 520,1172', T, N); snij(g, (518, 1101, 525, 1112), T, N); snij(g, (520.2, 1272, 525, 1316), T, N); snij(g, (520.2, 1386, 526, 1440), T, N)
    snij(g, (522, 1286, 580, 1291), T, N); snij(g, (525, 1291, 565, 1299), T, WIT, BAK); snij(g, '565,1291 580,1291 582,1294 578,1300 578,1306 581,1309 578,1313 567,1313 565,1306', T, N); snij(g, (569, 1276, 578, 1286), T, N); snij(g, (567, 1272, 580, 1276), T, N); [g.zuil(572.6, 1388, 1313, 5.4, 'dorisch', -d, 14) for d in (9, 48, 87, 124)]; snij(g, (520, 1388, 580, 1393), T, N, BAK); snij(g, '565,1393 580,1393 594,1397 599,1400 594,1402 582,1413 580,1444 564,1444', T, N); snij(g, vul(525, 565, 1393, 1408, 1396), T, WIT); plak(g, (525, 1300, 566, 1386), T-1, T+3, N); plak(g, (526, 1393, 565, 1433), T, T+3, WIT); g.pilaster(545, 556, 1386, 1300, -T+4, 'r3+1.4 o2-1', 'r2+.8 o3+1.4 r2+.6', 0, T+3, N)
    E = 70; snij(g, (60, 1124, 81, 1129), E, WIT, BAK); snij(g, (60, 1388, 80, 1392), E, N, BAK); snij(g, (60, 1433, 80, 1438), E, N, BAK); q = [(60, 1152, 80, 1186)]; plak(g, (60, 1129, 81, 1433), E, E+5, WIT, q); g.raam(q[0], 2, [1161, 1177], 2, -E-1.4, HOUT, 1.2); wandlijst(g, 60, 81, 1190, 1198, E, 'r2+1 o2+1.4 r2+.8', N); g.lijst([(60, 1200), *[p for p in cirkelboog(60, 1220, 20, 90, 0)][1:]], 'r1.6+1.2 o1+.5', -E, 0, N, .5); vakken(g, E, (61, 1236, 70, 1280), (61, 1330, 76, 1376), l='r1.4+1 o1+.6', mat=N); g.pilaster(73, 80, 1386, 1300, -E+2, 'r3+1.4 o2-1', 'r2+.8 o3+1.4', 0, E+3, N); wandlijst(g, 60, 81, 1284, 1298, E, 'r2+1 o3+2 r3+1 o2+1', N)


# ---- 3: Cursalon te Weenen ----
def fig_3(g):
    c, T = 436, 112
    def helft():
        # onderste verdieping van de lange wand: schilderij, bogen, nis
        vakken(g, T, (238, 880, 287, 950), l='r2+1.6 o2+1 r1.4-.6', mat=NOTEN); landschap(g, (242, 884, 283, 946), T); vakken(g, T, (240, 961, 289, 976), (293, 961, 303, 976), (349, 961, 358, 975), (362, 961, 374, 975), (231, 961, 237, 976), l='r1.2+.8', mat=N)
        q = poort(309, 346, 978, 908); boogrand(g, 327.5, 18.5, 908, 908, T, 'r1.6+1.2 o2+.8 r2+.6'); [gordijn(g, (310+i*12, 922, 322+i*12, 977), T+5, RO) for i in range(3)]; ruitglas(g, poort(310, 345, 920, 908), T+4, 9, .8, NOTEN, 1); plak(g, (308, 917, 347, 922), T-1, T+7, N)
        [g.zuil(x, 958, 875, r, o, -T+k, 10, mat=ROODMARMER) for x, r, k, o in ((298, 4.6, 3, 'korinthisch'), (356.6, 4.6, 5, 'korinthisch'), (369, 2.4, 1, 'dorisch'))]; [plak(g, (x-7, 958, x+7, 978), T-4, T, N) for x in (298, 356.6)]
        # bovenste verdieping: medaillon, bogen met draperie, dubbele pilasters
        vakken(g, T, (240, 782, 287, 842), l='r2+1.4 o2+1 r1.4-.6', mat=N); vakken(g, T, (244, 787, 282, 837), l='r.8+.6', mat=KOPER); g.knop(261, 811, 9, 'r1.4+1.2 h1.6-.8 r1+.6 k3+1.6', -T, KOPER); G = [q]
        for x in (328, 382):
            p = poort(x-19, x+19, 850, 800); G.append(p); boogrand(g, x, 19, 800, 800, T, 'r1.4+1 o1.8+.8 r1.4+.5'); gordijn(g, (x-17, 806, x+17, 838), T+6, RO); plak(g, box(x-18.6, 780, x+18.6, 806).intersection(p), T+6, T+7, RO); [slinger(g, a, a+12, 793, 7, T+4, 5, 1.6, WIT) for a in (x-18, x-6, x+6)]; borstwering(g, x-19, x+19, 839, 850, T-1, 7, N, 1)
        [g.pilaster(x-2.6, x+2.6, 850, 775, -T+2, 'r6+1.2 o2-.8', 'r1.4+.6 o2+1.2 r1.4+.5', 0, T+2, N) for x in (294, 302, 351, 359.4, 405, 413)]; [g.knop(x, 750, 5, 'r1+.8 k3+1.6', -T+3, KOPER) for x in (300, 355, 409)]; [g.zuil(x, 838, 812, 2.6, 'dorisch', -T+5, 0, mat=KOPER) for x in (298, 355, 409)]
        # gesneden buitenmuur; dak met mansardeschild
        snij(g, '196,731 210,727 214,722 232,722 232,783 214,783 214,765 211,762 213,745 205,741', T, WIT); snij(g, '213,851 232,851 237,857 232,860 232,888 213,888', T, WIT); D = [(6, 34), (44, 72), (82, 106)]; zijmuur(g, 215, 230, 783, 851, T, [box(a, 790, e, 840) for a, e in D], WIT); [zijraam(g, 222, a, e, 790, 840, 2, 3, 2, 1.2) for a, e in D]; zijmuur(g, 215, 230, 888, 984, T, [box(6, 888, 106, 979)], WIT); [g.zuil(222, 978, 889, 4.4, 'dorisch', -d, 0, mat=ROODMARMER) for d in (39, 73)]
        [snij(g, v, T, N) for v in ((211, 701, 222, 704), (213, 718, 219, 722))]; [langs(g, box(d, 704, d+5, 718), 213.4, 218.6, N) for d in np.arange(0, T, 26.7)]; [g.draai(216, 718, 1.2, baluster_(14, 1.2), -d-8.2-k*5, mat=N) for d in np.arange(0, T-20, 26.7) for k in range(4)]; [beeldje(g, 217+k*5, d, 701, 30-abs(k)*6) for d in (4, T-4) for k in (-1, 0, 1)]
        dakvlak(g, (277, 686), (229, 720), 2, 0, T, LEI); [balk_(g, (277, 690), (234, 720), 3.4, d, d+3.4, HOUT) for d in (.6, 37, 74, T-4)]; snij(g, (230, 723, c, 727), T, HOUT, KOPS); [plak(g, (232, 716, c, 720), d, d+3.4, HOUT) for d in (.6, 37, 74, T-4)]; [plak(g, (x, 688, x+3.6, 716), d+.3, d+3, HOUT) for x in (292, 315, 335, 355, 377, 397, 416) for d in (.6, 37, 74, T-4)]
        snij(g, Polygon([(230, 727), (c, 727), (c, 731), (290, 731), (262, 738), (240, 756), (232, 758), (230, 760)]), T, WIT, MORTEL); [snij(g, (x-4.4, 731, x+4.4, 736), T, WIT) for x in (301, 355, 409)]
        langs(g, box(0, 852, T, 859), 232, 238, N); langs(g, box(0, 757, T, 772), 232, 235, N)
    beide(g, c, helft); plak(g, Polygon([(277, 685), (2*c-277, 685), (2*c-229, 719), (229, 719)]), T, T+2, LEI); nis = poort(377, 495, 960, 921, 877); B = [poort(x-r, x+r, 959, 902, 888 if x != c else 884) for x, r in ((400, 13), (c, 15), (472, 13))]
    G = [poort(309, 346, 978, 908), nis]+[poort(x-19, x+19, 850, 800) for x in (328, 382)]; H = [poort(2*c-346, 2*c-309, 978, 908)]+[poort(2*c-x-19, 2*c-x+19, 850, 800) for x in (328, 382)]+[poort(c-19, c+19, 850, 800)]; plak(g, (230, 727, 2*c-230, 984), T, T+6, WIT, [*G, *H]); boogrand(g, c, 19, 800, 800, T, 'r1.4+1 o1.8+.8 r1.4+.5'); gordijn(g, (c-17, 806, c+17, 838), T+6, RO); plak(g, poort(c-18.6, c+18.6, 806, 800), T+6, T+7, RO); [slinger(g, a, a+12, 793, 7, T+4, 5, 1.6, WIT) for a in (c-18, c-6, c+6)]; borstwering(g, c-19, c+19, 839, 850, T-1, 7, N, 1); plak(g, (300, 776, 2*c-300, 852), T+9, T+11, GEEL)
    banden(g, 232, 2*c-232, T, (741, 744, 'r1.4+.8 o1.4+1'), (757, 762, 'r1.6+1 o2+1.4 r1.4+.6'), (771, 776, 'r1.4+.6 r1.4+.8 o1.4+1'), (852, 861, 'r2+1.2 o2.6+2 r2.4+1.4 o2+1'), (870, 876, 'r1.6+.6 r1.6+.8 o2+1.2'), mat=N); g.tanden(234, 2*c-234, 744, 757, 58, -T+1.4, 2, .6, N); [g.knop(x, 767, 2.4, 't1+.7 k1+.6', -T, KOPER) for x in np.arange(238, 636, 7.2)]; [g.knop(x, 865.6, 2.6, 't1+.7 k1.2+.6', -T, KOPER) for x in np.arange(238, 636, 7.2)]; plak(g, (232, 950, 304, 958), T-1.4, T, N); plak(g, (2*c-304, 950, 2*c-232, 958), T-1.4, T, N); banden(g, 232, 2*c-232, T, (977, 984, 'r3+1.6 o1.6-1'), mat=N)
    # de grote nis met drie bogen en een balustrade
    g.lijst([(377, 921), *cirkelboog(c, 921, 59, 180, 0, 44), (495, 921)], 'r2.4+1.6 o2.4+1 r3+.8 o1.4+.6', -T, 0, N, .5); N2 = T+26; plak(g, box(370, 868, 2*c-370, 984).difference(unary_union(B)), N2, N2+4, WIT); plak(g, (370, 868, 2*c-370, 984), N2+16, N2+18, GROEN); [g.lijst([(x-r, 959), (x-r, 902), *cirkelboog(x, 902, r, 180, 0)[1:-1], (x+r, 902), (x+r, 959)], 'r1.2+1 o1.2+.6', -N2, 0, N, .4) for x, r in ((400, 13), (c, 15), (472, 13))]; plak(g, nis.buffer(4).difference(nis).intersection(box(0, 0, 9e3, 960)), T+6, N2, WIT); [balk_(g, (c+16*math.cos(a), 921-12*math.sin(a)), (c+56*math.cos(a), 921-42*math.sin(a)), 1.4, N2-1.4, N2, KOPER) for a in np.linspace(.3, math.pi-.3, 11)]; plak(g, (377, 917, 495, 921), N2-2, N2, N); borstwering(g, 376, 496, 960, 977, T-2, 25, N, 1.4)
    snij(g, (60, 984, 2*c-213, 988), T+6, N, BAK); snij(g, (232, 981, 2*c-232, 984), T, NOTEN)
    # lage zijzaal links
    F = 84; snij(g, (138, 832, 148, 912), F, WIT); O = [box(6, 914, 78, 979)]; zijmuur(g, 139, 146, 912, 984, F, O, WIT); dakvlak(g, (57, 815), (119, 815), 1.8, 0, F, LOOD); dakvlak(g, (118, 814.6), (206, 858), 1.8, 0, F, LOOD); [balk_(g, (120, 819), (202, 859.6), 3, d, d+3, HOUT) for d in (.6, 40, F-4)]; [plak(g, (60, 846, 140, 850), d, d+3, HOUT) for d in (.6, 40, F-4)]; [plak(g, (x, 818, x+3, 846), d+.3, d+2.7, HOUT) for x in (74, 95, 115) for d in (.6, 40, F-4)]; snij(g, (148, 860, 213, 864), F, HOUT, KOPS); snij(g, (60, 850, 138, 852.4), F, WIT, MORTEL)
    q = [poort(103, 131, 962, 907), poort(151, 195, 979, 908), poort(38, 74, 962, 907).intersection(box(60, 0, 99, 9e3))]; plak(g, (60, 852, 213, 984), F, F+5, WIT, [q[1]]); g.raam(q[1], 3, [935, 951, 967, 909], 2, -F-1.4, HOUT, 1.2); [balk_(g, (173, 908), (173+21*math.cos(a), 908-21*math.sin(a)), 1.4, F+.8, F+3, HOUT) for a in (.8, math.pi-.8)]; boogrand(g, 173, 22, 908, 908, F, 'r1.4+1 o1.6+.8 r1.4+.5')
    boogrand(g, 117, 14, 907, 907, F, 'r1.4+1 o1.6+.8 r1.4+.5 o1.4+.5'); vakken(g, F, (101, 922, 133, 963), l='r1.6+1.2 o1.4+.8', mat=N); g.lijst([p for p in cirkelboog(56, 907, 14, 90, 0) if p[0] > 60], 'r1.4+1 o1.6+.8 r1.4+.5', -F, 0, N, .5); vakken(g, F, (61, 922, 75, 963), l='r1.6+1.2 o1.4+.8', mat=N); slinger(g, 106, 128, 899, 4, F, 7, 1.6, KOPER)
    [g.pilaster(x-3, x+3, 978, 921, -F+2, 'r4+1.4 o2-1', 'r1.4+.6 o2+1.2 r1.4+.5', 0, F+2, N) for x in (83, 93, 136, 199, 209)]; banden(g, 60, 138, F, (862, 869, 'r1.6+1 o2.4+1.8 r2+1'), (874, 879, 'r1.4+.6 o1.4+1'), (908, 914, 'r1.6+1 o2+1.4 r1.4+.6'), mat=N); banden(g, 148, 213, F, (868, 876, 'r1.6+1 o2.4+1.8 r2+1'), mat=N); [wandlijst(g, a, e, 908, 914, F, 'r1.6+1 o2+1.4 r1.4+.6', N) for a, e in ((148, 151), (195, 213))]; [g.zuil(142, 978, 914, 3.4, 'dorisch', -d, 0, mat=ROODMARMER) for d in (42,)]
    borstwering(g, 153, 211, 834, 856, F+3, 11, N, 1.4); snij(g, (150, 856, 213, 860), 8, N, d0=F-1); [vaas_167(g, x, F+3, 834, 22, 7) for x in (147, 202)]; plak(g, (143, 834, 153, 858), F-1, F+7, N)


def landschap(g, vak, d):
    """Een geschilderd landschap: lucht, heuvels, een boom en een pad, in dunne lagen verf."""
    x0, y0, x1, y1 = vak; w, h = x1-x0, y1-y0; p = lambda *P: Polygon([(x0+a*w, y0+b*h) for a, b in P]); L = [(box(*vak), BLAUW), (p((0, .62), (.3, .5), (.62, .6), (1, .48), (1, 1), (0, 1)), GROEN), (p((0, .8), (.4, .7), (1, .78), (1, 1), (0, 1)), GEEL), (p((.3, .82), (.36, .4), (.42, .4), (.46, .82)), HOUT)]
    [plak(g, q, d-.5-i*.4, d+.3, m) for i, (q, m) in enumerate(L)]; [plak(g, Point(x0+a*w, y0+b*h).buffer(r*w, 5), d-2.3-i*.32, d-.4, GROEN) for i, (a, b, r) in enumerate(((.3, .3, .2), (.52, .22, .22), (.42, .12, .16)))]


# ---- 4: Kuurhuis te Brückenau ----
def fig_4(g):
    x0, T = 692, 104; knip = box(x0, 0, 9e3, 9e3); hal = lambda q: q.intersection(knip); boog = lambda x, r, geb, l, d=T: g.lijst([p for p in cirkelboog(x, geb, r, 180, 0, r) if p[0] >= x0], l, -d, 0, N, .5)
    # bovenste verdieping
    B = [hal(poort(x-20, x+20, 836, 782)) for x in (693, 757.5, 822)]; plak(g, box(x0, 738, 848, 876).difference(unary_union(B)), T, T+6, WIT)
    for x in (693, 757.5, 822): boog(x, 20, 782, 'r2+1.4 o2+1 r2+.6'); boog(x, 26, 782, 'r1.4+.8 o1+.4')
    for x in (693, 757.5): q = hal(poort(x-20, x+20, 836, 786)); plak(g, hal(box(x-20, 782, x+20, 787)), T, T+7, N); ruitglas(g, hal(box(x-20, 787, x+20, 836)), T+3, 9.4, 1.2, HOUT, 1); ruitwaaier(g, x, 782, 19.4, T+3, x0)
    plak(g, (802, 782, 842, 787), T, T+7, N); ruitwaaier(g, 822, 782, 19.4, T+3, x0); gordijn(g, (802.6, 788, 841.4, 835), T+4, WIT, 5.4); [plak(g, (802, 790+i*7, 842, 791), T+1, T+2, KOPER) for i in range(1)]
    [(plak(g, (x-6, 787, x+6, 834), T-2, T, N), vakken(g, T-2, (x-4.4, 790, x+4.4, 829), l='r1+.7', mat=N), [g.knop(x, y, 3, 't1+.7 k1.4+.7', -T+2, KOPER) for y in range(795, 828, 7)]) for x in (725, 789.6)]; [plak(g, Polygon([(x-9, 750), (x+9, 750), (x+3, 780), (x-3, 780)]), T-1, T, KOPER) for x in (725, 789.6)]; [plak(g, (x-9, 780, x+9, 787), T-3, T, N) for x in (725, 789.6)]
    banden(g, x0, 848, T, (736, 742, 'r1.6+1 o2+1.4 r1.4+.6'), (742, 747, 'r1.6+.8 o2+1'), (836, 842, 'r2+1 o2+1.4 r1.4+.6'), (852, 865, 'r2.4+1.2 o3+2 r3+2 o3+1.4 r1.4+.6'), (865, 876, 'r1.6+.6 r7+.6 o2+1'), mat=N); vakken(g, T, (x0+1, 843, 714, 850), (734, 843, 780, 850), (799, 843, 846, 850), l='r.8+.5', mat=N); [g.knop(x, 846.6, 2.4, 't1+.6 k1+.5', -T, KOPER) for x in [*np.arange(698., 712, 6), *np.arange(738, 779, 6.4), *np.arange(803, 845, 6.4)]]; [plak(g, (x-8, 841, x+8, 852), T-2.4, T, N) for x in (725, 789.6)]; g.tanden(x0+1, 846, 867, 873, 34, -T+1.6, 3, .55, N)
    # onderste verdieping in blokken, met rondboogvensters en een nis met opbouw
    O = [hal(poort(x-19.6, x+19.6, 968, 914)) for x in (693, 757.5)]; q = poort(812, 831, 966, 932); plak(g, box(x0, 870, 848, 986).difference(unary_union([*O, q])), T, T+6, N)
    blok = unary_union([box(x0, 876, 848, 985)]).difference(unary_union([*O, *[hal(poort(x-33, x+33, 914.1, 914)) for x in (693, 757.5)], box(806, 905, 837, 985), box(712, 914, 738, 986), box(x0, 912, 716, 986), box(738, 968, 778, 986)])); n = 14; h = 109/n
    for i in range(n): y = 876+i*h; R = box(x0, y+.4, 848, y+h-.4); [plak(g, k, T-1.4, T, N) for j in range(9) for k in delen(blok.intersection(R).intersection(box(x0-9+(i % 2)*9+j*18.6+.4, 0, x0-9+(i % 2)*9+(j+1)*18.6-.4, 9e3))) if k.area > 2]
    for x in (693, 757.5): boog(x, 20, 914, 'r2+1.4 o2+1 r3+.8 o2+.8 r3+.6'); ruitwaaier(g, x, 914, 19, T+3, x0); plak(g, hal(box(x-20, 913, x+20, 918)), T, T+7, N); ruitglas(g, hal(box(x-19.6, 918, x+19.6, 968)), T+3, 10, 1.2, HOUT, 1); wandlijst(g, max(x0, x-22), x+22, 967, 971, T, 'r1.4+.8 o2+1.4', N); vakken(g, T, (max(x0+.6, x-17), 973, x+17, 980), l='r1.2+.8', mat=N)
    [(g.pilaster(a, e, 985, 920, -T+2, 'r3+1.2 o1.6-.8', '', 0, T+2, N), wandlijst(g, a-2, e+2, 913, 920, T-2, 'r1.6+.8 o2+1.4 r1.4+.6', N), [plak(g, (a-.2, y, e+.2, y+.8), T-2.1, T-1.6, LEI) for y in np.arange(926, 980, 6.4)]) for a, e in ((717, 734), (782, 791))]
    ruitglas(g, q, T+3, 6, .9, HOUT, 1); g.lijst([(812, 966), (812, 932), *cirkelboog(821.5, 932, 9.5, 180, 0)[1:-1], (831, 932), (831, 966)], 'r2+1.4 o1.4+.8', -T, 0, ROODMARMER, .5); [g.zuil(x, 966, 920, 2, 'korinthisch', -T+4, 0, mat=ROODMARMER) for x in (808.6, 834.4)]; plak(g, (805, 914, 838, 920), T-6, T, N); plak(g, Polygon([(804, 914), (821.5, 906), (839, 914)]), T-7, T, N); g.draai(821.5, 907, 2, [(0, 0), (3, .6), (6, -1.2)], -T+3, mat=N); plak(g, (805, 966, 838, 970), T-6, T, N); plak(g, (808, 970, 835, 985), T-4, T, N); vakken(g, T-4, (812, 973, 831, 981), l='r1.2+.8', mat=N)
    # gesneden muur, plafond en kap
    snij(g, (850, 738, 862, 762), T, WIT); D = [(8, 42), (58, 92)]; zijmuur(g, 852, 862, 762, 834, T, [poort(a, e, 830, 786) for a, e in D], WIT); [zijraam(g, 857, a, e, 787, 830, 3, 4, 2, 1.2) for a, e in D]; snij(g, '852,834 862,834 862,888 865,888 865,914 848,914 848,866 846,860 846,838', T, WIT); zijmuur(g, 848, 863, 914, 986, T, [box(a, 914, e, 987) for a, e in D], WIT)
    snij(g, (x0, 733, 862, 738), T, HOUT, KOPS); g_ = [(692, 687.4), (872, 735.6)]; dakvlak(g, *g_, 2, 0, T, LEI); snij(g, '862,738 870,735 866,744 862,750', T, HOUT, KOPS); [(balk_(g, (692, 692.4), (860, 736), 4, d, d+3.6, HOUT), plak(g, (x0, 728, 838, 733), d+.2, d+3.4, HOUT), plak(g, (752, 706, 756, 728), d+.3, d+3.3, HOUT), plak(g, (x0, 708, 754, 711), d+.3, d+3.3, HOUT)) for d in (.6, 34, 68, T-4)]; gording(g, (700, 692), (850, 731), T, 6, 3, HOUT, .4)
    # zijgalerij met gewelven en open bogen
    dakvlak(g, (861, 814), (1014, 857), 2, 0, T, LEI); [balk_(g, (863, 818.6), (1000, 857), 4, d, d+3.6, HOUT) for d in (.6, 34, 68, T-4)]; [plak(g, (863, 855, 990, 859), d+.2, d+3.4, HOUT) for d in (.6, 34, 68, T-4)]; snij(g, (918, 842, 931, 866), T, WIT); snij(g, '989,858 1003,858 1014,856 1009,862 1005,868 1005,889 989,889', T, N, BAK); [snij(g, vul(a, e, y, 884, k), T, WIT, BAK) for a, e, y, k in ((863, 919, 866, 871), (931, 989, 866, 871))]; snij(g, (919, 866, 931, 897), T, WIT); zijmuur(g, 919, 931, 897, 986, T, [box(a, 897, e, 987) for a, e in D], N); zijmuur(g, 990, 1004, 889, 986, T, [box(a, 889, e, 987) for a, e in D], N)
    for a, e, x, r in ((863, 919, 891, 21), (931, 990, 960.6, 26)): k = poort(x-r, x+r, 985, 913); plak(g, box(a, 866, e, 986).difference(k if r > 22 else Polygon()), T, T+6, N if r > 22 else WIT); boogrand(g, x, r, 913, 913, T, 'r2+1.4 o2+1 r2+.6'); [wandlijst(g, p, q, 912, 919, T, 'r1.6+1 o2+1.4 r1.4+.6', N) for p, q in ((a, x-r), (x+r, e))]
    n = 9; [plak(g, k, T-1.2, T, N) for i in range(n) for j in range(5) for k in delen(box(871, 922+i*7+.4, 912, 922+(i+1)*7-.4).intersection(box(862+(i % 2)*8+j*16+.4, 0, 862+(i % 2)*8+(j+1)*16-.4, 9e3))) if k.area > 2]; banden(g, 863, 919, T, (878, 884, 'r1.4+.8 o2+1.2'), (912, 919, 'r1.6+1 o2+1.4 r1.4+.6'), mat=N); [g.pilaster(a, e, 985, 919, -T+2, 'r3+1.2 o1.6-.8', '', 0, T+2, N) for a, e in ((864, 870), (913, 919), (931.4, 934.6), (986.4, 989.6))]
    [langs(g, box(d-8, 912, d+8, 919), a-2, e+2, N) for d in (0, 50, T-6) for a, e in ((919, 931), (990, 1004))]
    # vloer en gewelfde kelder
    snij(g, '692,986 1013,986 1008,995 692,995', T, N, BAK); P = [(717, 732), (783, 797), (846, 865), (918, 934), (988, 1004)]; K = [(692, 717)]+[(a, e) for (_, a), (e, _) in zip(P, P[1:])]
    for i, (a, e) in enumerate(K): m = (a+e)/2 if i else 693; r = (e-a)/2 if i else 24; snij(g, hal(box(m-r, 995, m+r, 1022).difference(poort(m-r, m+r, 1023, 1022, 997))), T, WIT); [plak(g, hal(poort(m-r, m+r, 1066, 1022, 997).difference(poort(m-r+2.4, m+r-2.4, 1067, 1022, 999.6))), d, d+7, N) for d in (T-7,)]
    [snij(g, (a, 995, e, 1064), T, WIT) if a in (783, 846) else (snij(g, (a, 995, e, 1022), T, WIT), [plak(g, (a, 1022, e, 1064), d, d+14, WIT) for d in (18, 76)]) for a, e in P]; plak(g, (692, 995, 1004, 1064), T, T+5, WIT, [(810, 1004, 833, 1018)]); g.raam((810, 1004, 833, 1018), 2, 1, 2, -T-1.4, HOUT, 1.2); g.lijst([(809, 1019), (809, 1003), (834, 1003), (834, 1019)], 'r1.4+1', -T, 0, N, .5); snij(g, (692, 1064, 1004, 1071), T, N, BAK); snij(g, '1004,1016 1010,1022 1010,1034 1018,1036 1018,1073 989,1073 989,1071 1004,1071', T, GROND, GROND); snij(g, (1004, 995, 1007, 1016), T, N)


def ruitwaaier(g, x, y, r, d, x0=0., n=9):
    """Een halfrond bovenlicht met straalsgewijze roeden en een binnenboog; links van x0 afgesneden."""
    k = box(x0, 0, 9e3, y); s = Point(x, y); plak(g, s.buffer(r, 20).intersection(k), d+.9, d+1.3, GLAS); L = [s.buffer(r, 20).difference(s.buffer(r-1.4, 20)), s.buffer(r*.56, 16).difference(s.buffer(r*.56-1, 16)), box(x-r, y-1.4, x+r, y), *[LineString([(x+r*.2*math.cos(t), y-r*.2*math.sin(t)), (x+r*math.cos(t), y-r*math.sin(t))]).buffer(.5, cap_style=2) for t in np.linspace(0, math.pi, n)]]; plak(g, unary_union(L).intersection(k), d-.4, d+1.9, HOUT)


# ---- 5: Cursaal te Ischl ----
def fig_5(g):
    x0, T = 608, 106; X = (636, 691, 746, 804); Z = (608, 664, 718, 775)
    # onderste verdieping van de achterwand
    G = [poort(x-20, x+20, 1440, 1382) for x in X]; plak(g, box(x0, 1346, 835, 1445).difference(unary_union(G)), T, T+6, WIT)
    for i, x in enumerate(X):
        boogrand(g, x, 20, 1382, 1382, T, 'r1.4+1 o1.8+.8 r1.4+.6 o1.4+.4'); plak(g, (x-3, 1352, x+3, 1363), T-3, T, KOPER); plak(g, (x-20, 1383, x+20, 1388), T+1, T+7, N); [plak(g, box(x-19.6, 1362, x+19.6, 1383).intersection(poort(x-19.6, x+19.6, 1383, 1382)).intersection(Polygon([(x, 1360), (x+s*22, 1360), (x+s*22, 1384), (x+s*6, 1384)])), T+4+(s > 0)*.4, T+6, WIT) for s in (-1, 1)]; [slinger(g, a, a+16, 1368, 9, T+3, 5, 1.4, WIT) for a in (x-17, x+1)]
        if i < 3: g.deur((x-17, 1389, x+17, 1441), 2, ((0, .22), (.28, 1)), -T-5, NOTEN, 2.4, 'o1.2+.8', glas=(1,))
        else: gordijn(g, (x-17, 1389, x+17, 1441), T+5, RO, 3.8)
        vakken(g, T, (x-22, 1352, x-5, 1360), (x+5, 1352, x+22, 1360), l='r.8+.5', mat=N)
    [(g.zuil(x, 1414, 1349, 4.4, 'korinthisch', -T+4, 12, mat=ROODMARMER), plak(g, (x-8, 1416, x+8, 1441), T-5, T, N), plak(g, (x-10, 1414, x+10, 1418), T-7, T, N), vakken(g, T-5, (x-5, 1422, x+5, 1437), l='r1+.7', mat=N)) for x in Z[1:]]; g.zuil(613, 1414, 1349, 4.4, 'korinthisch', -T+4, 12, mat=ROODMARMER); plak(g, (608, 1416, 616, 1441), T-5, T, N); [g.pilaster(x-3, x+3, 1441, 1349, -T+2, 'r5+1.4 o2-1', 'r1.6+.6 o2+1.2 r1.4+.5', 0, T+2, N) for x in (830,)]
    banden(g, x0, 835, T, (1316, 1324, 'r1.6+1 o2+1.6 r2+1.4 o2+1'), (1329, 1338, 'r2+1 o2.4+1.8 r2.6+1.2 o2+1'), (1345, 1350, 'r1.4+.6 r1.4+.8 o2+1'), (1439, 1446, 'r4+1.6 o1.6-1'), mat=N); plak(g, (x0, 1316, 835, 1350), T-.4, T+6, WIT); [g.knop(x, 1342, 2.8, 't1+.7 k1.2+.8', -T+.4, KOPER) for x in np.arange(612, 834, 7.4)]; [g.knop(x, 1327, 2.6, 'k2.4+2', -T+.4, KOPER) for x in Z[1:]]
    # galerij: kleine bogen tussen vakken, balustrade
    U = [(x, 8) for x in X[:3]]+[(790, 8), (820, 8)]; H = [poort(x-r, x+r, 1313, 1276) for x, r in U]; plak(g, box(x0, 1256, 835, 1316).difference(unary_union(H)), T, T+5, WIT); plak(g, (x0, 1256, 835, 1316), T+24, T+26, GEEL)
    for x, r in U: boogrand(g, x, r, 1276, 1276, T, 'r1.4+1.2 o1.8+.8 r1.6+.6'); [g.pilaster(x+s*(r+2)-1.6, x+s*(r+2)+1.6, 1313, 1276, -T+1.6, 'r2+.8', 'r1.4+.6 o1.4+.8', 0, T+1, N) for s in (-1, 1)]
    for x in X[:3]: vakken(g, T, (x-24, 1262, x-12, 1273), (x+12, 1262, x+24, 1273), (x-22, 1284, x-12, 1304), (x+12, 1284, x+22, 1304), l='r1+.7', mat=N); borstwering(g, x-22, x+22, 1304, 1315, T-3, 12, N, 1); [wandlijst(g, x+a, x+e, 1276, 1280, T, 'r1.4+.8 o1.4+1', N) for a, e in ((-24, -10), (10, 24))]
    [(plak(g, (x-3, 1304, x+3, 1316), T-6, T, N), karyatide(g, x, T-4, 1304, 1272, MARMER), plak(g, (x-4, 1262, x+4, 1272), T-4, T, N)) for x in Z[1:]]; [g.pilaster(x-2.4, x+2.4, 1313, 1262, -T+2, 'r3+1 o1.4-.8', 'r1.4+.6 o1.4+1', 0, T+1, N) for x in (805,)]
    banden(g, x0, 835, T, (1220, 1226, 'r1.6+1 o2+1.4 r1.4+.6'), (1228, 1238, 'r2+1 o2.4+1.8 r3+1.2 o2+1'), (1249, 1257, 'r2+.6 r2+.8 o2+1.4 r1+.4'), mat=N); plak(g, (x0, 1218, 835, 1257), T-.4, T+5, WIT); [slinger(g, x, x+15, 1241, 5, T-.4, 7, 1.7, KOPER) for x in np.arange(612., 820, 18)]
    # gebogen kap met lantaarn
    P = [(608, 1124), (640, 1113), (742, 1113), (764, 1120), (785, 1131), (804, 1147), (822, 1169), (834, 1190), (842, 1206)]; [dakvlak(g, p, q, 2.2, 0, T, LOOD) for p, q in zip(P, P[1:]) if p[0] != 640]; [[balk_(g, (p[0]-2, p[1]+4.6), (q[0]-2, q[1]+4.6), 4, d, d+3.6, HOUT) for p, q in zip(P[2:], P[3:])] for d in (.6, 35, 70, T-4)]
    for d in (.6, 35, 70, T-4): balk_(g, (742, 1130), (826, 1206), 3.6, d+.3, d+3.3, HOUT); [plak(g, (x-3, 1096.4, x+3, 1206), d-.3, d+3.9, HOUT) for x in (646, 737)]; plak(g, (649, 1125, 734, 1129), d+.2, d+3.6, HOUT); plak(g, (608, 1206, 834, 1212), d-.2, d+3.8, HOUT); balk_(g, (608, 1156), (643, 1130), 3.6, d+.3, d+3.3, HOUT); balk_(g, (608, 1130), (643, 1118), 3.6, d+.1, d+3.5, HOUT); [balk_(g, (691, 1086.4), (x, 1099.6), 3, d, d+3.4, HOUT) for x in (645, 737)]; plak(g, (649, 1107, 734, 1110), d+.2, d+3.6, HOUT)
    [dakvlak(g, (691, 1081), (x, 1094.6), 2, 0, T, LOOD) for x in (640, 742)]; [langs(g, box(0, 1095, T, 1113), x-.8, x+.8, LOOD) for x in (643, 739)]; snij(g, (608, 1212, 835, 1218), T, HOUT, KOPS)
    # gesneden zaalmuur; galerij, terras en gewelfde gang
    snij(g, '833,1206 846,1206 846,1265 850,1268 834,1268 832,1240', T, WIT); D = [(6, 46), (58, 98)]; zijmuur(g, 835, 847, 1268, 1312, T, [box(a, 1268, e, 1313) for a, e in D], WIT); snij(g, '833,1312 855,1312 855,1326 858,1342 852,1364 834,1364 832,1340', T, WIT); zijmuur(g, 835, 849, 1364, 1445, T, [box(a, 1364, e, 1446) for a, e in D], WIT)
    snij(g, Polygon([(855, 1323), (925, 1332), (925, 1363), (911, 1363), (911, 1347), (855, 1347)]).difference(poort(857, 911, 1348, 1347, 1334)), T-30, WIT); zijmuur(g, 912, 925, 1363, 1445, T-30, [box(a, 1363, e, 1446) for a, e in ((8, 34), (44, 70))], N)
    K = T-30; q = poort(864, 902, 1441, 1386); plak(g, box(849, 1333, 912, 1445).difference(q), K, K+6, WIT); boogrand(g, 883, 19, 1386, 1386, K, 'r2+1.4 o2+1 r2+.6'); boogrand(g, 883, 25, 1386, 1386, K, 'r1.4+.8 o1+.4'); plak(g, (864, 1384, 902, 1389), K, K+7, N); plak(g, poort(865, 901, 1387, 1386), K+4, K+4.6, GLAS); [balk_(g, (883, 1385), (883+18*math.cos(t), 1385-18*math.sin(t)), 1.2, K+3.4, K+5, HOUT) for t in (.7, math.pi/2, math.pi-.7)]; g.deur((866, 1390, 900, 1441), 2, ((0, .22), (.28, 1)), -K-5, NOTEN, 2.4, 'o1.2+.8', glas=(1,)); banden(g, 849, 912, K, (1344, 1350, 'r1.6+1 o2+1.4 r1.4+.6'), (1439, 1446, 'r4+1.6 o1.6-1'), mat=N); [wandlijst(g, a, e, 1384, 1390, K, 'r1.6+1 o2+1.4', N) for a, e in ((849, 858), (908, 912))]
    snij(g, (608, 1445, 985, 1449), T+6, N, BAK)
    # het paviljoen van buiten: vensters, hoekblokken, balustrade en leien dak
    E = T-28; W = [poort(x-9, x+9, 1314, 1274) for x in (903, 935)]; plak(g, box(850, 1224, 984, 1334).difference(unary_union(W)), E, E+6, N); langs(g, box(E, 1224, E+110, 1446), 978, 984, N); plak(g, (850, 1224, 984, 1446), E+104, E+110, N)
    for x, q in zip((903, 935), W): boogrand(g, x, 9, 1274, 1274, E, 'r1.4+1.2 o1.8+.8 r1.4+.5'); gordijn(g, (x-7.4, 1282, x+7.4, 1313), E+4, RO); ruitglas(g, poort(x-9, x+9, 1284, 1274), E+3, 9, 1, HOUT, 1); [g.zuil(x+s*12, 1314, 1278, 1.8, 'dorisch', -E+2, 0) for s in (-1, 1)]; borstwering(g, x-9, x+9, 1317, 1330, E-2, 5, N, 1)
    [(plak(g, (a, y, e, y+8.4), E-1.4, E, N)) for a, e in ((862, 883), (956, 975)) for y in np.arange(1264, 1312, 9.6)]; [g.pilaster(x-4, x+4, 1314, 1260, -E+2.4, 'r3+1.2 o1.6-.8', 'r2+.8 o3+1.4 r1.4+.5', 0, E+2, N) for x in (856, 888, 951, 980)]; banden(g, 850, 984, E, (1313, 1320, 'r1.6+1 o2+1.6 r2+1.2'), mat=N)
    [g.kroon(a, 986, y1, l, -E, y0, 112, N, links=0) for a, y0, y1, l in ((850, 1226, 1241, 'r2+1 r3+1 o3+2.4 r3+3 o2.4+1.6'), (850, 1250, 1260, 'r3+.8 r3+.8 o2+1.4'))]; g.tanden(853, 984, 1235, 1239, 40, -E+2.4, 2.4, .55, N); dakweer(g, 852, 985, 1206, 1224, E, 9, (857, 887.6, 918.6, 950, 981)); [vaas_167(g, x, E+3, 1206, 19, 6) for x in (859, 887.6, 950, 979)]; lengteweer(g, 981, E+7, E+106, 1206, 1224, 24, N, 1.2, 1.8); snij(g, (850, 1224, 984, 1227), 108, LOOD, LOOD, E+1)
    v = lambda x, y, d: (x, d, y); a, b, p, q = 864, 975, E+16, E+94; a2, b2, p2, q2 = 874, 965, E+26, E+84; m = LEI; rijdak(g, v(a, 1224, p), v(b, 1224, p), v(b2, 1152, p2), v(a2, 1152, p2), 11, m); vlak3(g, [v(b, 1224, p), v(b, 1224, q), v(b2, 1152, q2), v(b2, 1152, p2)], 1.6, m); vlak3(g, [v(a, 1224, q), v(a, 1224, p), v(a2, 1152, p2), v(a2, 1152, q2)], 1.6, m); vlak3(g, [v(b, 1224, q), v(a, 1224, q), v(a2, 1152, q2), v(b2, 1152, q2)], 1.6, m)
    [plat(g, box(a2-k, p2-k, b2+k, q2+k), y0, y1, LOOD) for k, y0, y1 in ((0, 1150, 1154), (1.4, 1146, 1150), (3.4, 1142, 1146))]; o = v(919, 1135, (p2+q2)/2); k = [v(a2-3, 1142, p2-3), v(b2+3, 1142, p2-3), v(b2+3, 1142, q2+3), v(a2-3, 1142, q2+3)]; [vlak3(g, [r_, s_, o], 1.4, LOOD) for r_, s_ in zip(k, k[1:]+k[:1])]; [ligger(g, v(x, 1224, y_), v(x2, 1152, y2_), 2.4, 2, LOOD, 1) for x, y_, x2, y2_ in ((a, p, a2, p2), (b, p, b2, p2))]
    M = (p2+q2)/2; g.draai(919, 1137, 3, [(0, 0), (6, 1), (8, -.6), (10, 2), (14, 2), (17, -1.6), (19, -2), (62, -2.4)], -M, mat=LOOD); plak(g, Polygon([(919, 1084), (931, 1084), (928, 1087), (931, 1090), (919, 1090)]), M-.4, M+.4, STAAL)
    # onderverdieping van het paviljoen
    plak(g, (925, 1330, 984, 1446), E-6, E, N); L = E-6; [plak(g, (a, y, e, y+10), L-1.4, L, N) for a, e in ((930, 945), (958, 976)) for y in np.arange(1364, 1420, 11.6)]; [(g.zuil(x, 1428, 1356, 3.8, 'dorisch', -L+3, 0), plak(g, (x-5.4, 1432, x+5.4, 1446), L-9, L, N), plak(g, (x-7, 1428, x+7, 1433), L-10, L, N)) for x in (951, 980)]; g.kroon(925, 987, 1345, 'r2+1 r2+1 o3+2.4 r3+2 o2+1.2', -L, 1331, 60, N, links=0); g.kroon(925, 986, 1357, 'r3+.8 r3+.8 o2+1.4', -L, 1347, 60, N, links=0); plak(g, (925, 1428, 986, 1432), L-3, L, N); snij(g, (925, 1445, 992, 1452), 120, GROND, GROND, L-14)


@blad(B_133, 'Beursgebouwen en kuurhuizen', (-20, 10), 1548)
def _(b, H):
    g = Gevel(b, H, B_133)
    for f in (fig_1a, fig_1b, fig_2, fig_3, fig_4, fig_5): f(g)
