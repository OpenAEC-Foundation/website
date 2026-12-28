"""Gugel, plaat III.28: concertzalen. Halve dwarsdoorsneden en vakken van de langsdoorsnede van zalen te Den Haag, Frankfurt, Düsseldorf, Wenen, München en Leipzig, met de twee
plattegronden van het gebouw te Leipzig. De zalen zijn opengesneden zoals op plaat III.23. In de langsdoorsneden ligt het snijvlak in de as van de zaal en staat de zijwand achteraan;
de diepte daarvan is kleiner genomen dan de halve breedte, zodat de wand niet te ver weg ligt."""
from i_120_musea import *
from plan import plan, recht, wentel, leuning, VLOER_
from shapely.affinity import scale

B_124 = '158L'


# ---- Hulpen voor wanden op diepte d ----
def vakken(g, d, *V, l='r1+.8 o1.4-.5', mat=WIT, vul=None):
    """Omlijste vakken (x0, y0, x1, y1) op de wand op diepte d, zo nodig met een gekleurde vulling."""
    for x0, y0, x1, y1 in V:
        g.lijst([(x0, y0), (x0, y1), (x1, y1), (x1, y0)], l, -d, 1, mat, .5)
        if vul: plak(g, (x0+1.6, y0+1.6, x1-1.6, y1-1.6), d-.35, d+.4, vul)


def banden(g, x0, x1, d, *L, mat=WIT):
    """Lijsten langs de wand: (y boven, y onder, leden)."""
    for y0, y1, l in L: wandlijst(g, x0, x1, y0, y1, d, l, mat)


def baluster_(h, k=1.): return [(0, .5), (h*.1, .5), (h*.12, -.3), (h*.34, .55*k), (h*.5, .1), (h*.78, -.45), (h*.86, .1), (h*.9, .4), (h, .4)]


def borstwering(g, x0, x1, y0, y1, d, n, mat=WIT, r=1., dik=2.):
    """Een balustrade met gedraaide spijlen tussen een voet en een regel."""
    h = y1-y0; t = h*.18; plak(g, (x0, y0, x1, y0+t), d-dik, d+dik, mat); plak(g, (x0, y1-t*.8, x1, y1), d-dik*.9, d+dik*.9, mat); g.balusters(x0, x1, n, y1-t*.8, y0+t, r, baluster_(h-1.8*t, r), -d, mat)


def lengteweer(g, x, d0, d1, y0, y1, n, mat=WIT, r=1., dik=2.):
    """Dezelfde balustrade in de richting van de diepte."""
    h = y1-y0; t = h*.18; langs(g, box(d0, y0, d1, y0+t), x-dik, x+dik, mat); langs(g, box(d0, y1-t*.8, d1, y1), x-dik*.9, x+dik*.9, mat); [g.draai(x, y1-t*.8, r, baluster_(h-1.8*t, r), -(d0+(d1-d0)*(i+.5)/n), mat=mat) for i in range(n)]


def boogvenster(g, d, x0, x1, onder, geb, nx=2, ny=3, stijl=1.6, lijst_='r1.4+1 o1.4+.6', mat=HOUT, omlijst=WIT):
    """Een rond gesloten venster in een wand op diepte d. Geeft het gat."""
    q = poort(x0, x1, onder, geb); g.raam(q, nx, ny, stijl, -d-1.4, mat, 1.); lijst_ and g.lijst([(x0, onder), *cirkelboog((x0+x1)/2, geb, (x1-x0)/2, 180, 0), (x1, onder)], lijst_, -d, 0, omlijst, .5); return q


def treden(g, x0, y0, x1, y1, n, T, mat=WIT, kop=BAK, d0=0, dik=4.):
    """Een getrapte vloer in doorsnede, van (x0, y0) naar (x1, y1)."""
    w, h = (x1-x0)/n, (y1-y0)/n; P = []
    for i in range(n): P += [(x0+i*w, y0+i*h), (x0+(i+1)*w, y0+i*h)]
    y = max(y0, y1)+dik; snij(g, Polygon([*P, (x1, y), (x0, y)]).buffer(0), T, mat, kop, d0)


def gording(g, p, q, T, n, dik=2.6, mat=HOUT, op=2.):
    """Gordingen in de lengte op een dakschild van p naar q, met de kopse kant in het snijvlak."""
    l = math.dist(p, q); ux, uy = (q[0]-p[0])/l, (q[1]-p[1])/l
    for i in range(n): t = (i+.5)/n*l; c = (p[0]+ux*t, p[1]+uy*t+op); snij(g, [(c[0]-ux*dik/2, c[1]-uy*dik/2), (c[0]+ux*dik/2, c[1]+uy*dik/2), (c[0]+ux*dik/2, c[1]+uy*dik/2+dik), (c[0]-ux*dik/2, c[1]-uy*dik/2+dik)], T, mat, KOPS if mat == HOUT else mat)


def langskap(g, x0, x1, y0, y1, T, xs, n, mat=LOOD, hout=HOUT, glas=None):
    """De kap boven een langsdoorsnede: het dakvlak daalt van de nok (y0, vooraan) naar de goot (y1, op diepte T), met gordingen, spantbenen op xs en zo nodig een glazen strook (x0, x1, d0, d1)."""
    f = lambda d: y0+(y1-y0)*d/T; veld = lambda a, e, d0, d1, m: vlak3(g, [(a, d0, f(d0)), (e, d0, f(d0)), (e, d1, f(d1)), (a, d1, f(d1))], 1.4, m, 1.4); a, e, p, q = glas or (x1, x1, 0, T); veld(x0, a, 0, T, mat)
    if glas: veld(e, x1, 0, T, mat); veld(a, e, 0, p, mat); veld(a, e, q, T, mat); veld(a, e, p, q, GLAS); [ligger(g, (a+(e-a)*i/6, p, f(p)), (a+(e-a)*i/6, q, f(q)), 1.2, 2.6, hout, 2.2) for i in range(7)]
    for i in range(n): d = 2+(T-4)*i/(n-1); ligger(g, (x0, d, f(d)), (x1, d, f(d)), 3, 3, hout, -.2)
    for x in xs: ligger(g, (x, .5, f(0)+3), (x, T, y1+3), 4, 4.4, hout)


def karyatide(g, x, d, onder, top, mat=KOPER):
    """Een gebeeldhouwde drager: een taps voetstuk met een vrouwenfiguur en een kapiteel, eenvoudig rond gedraaid."""
    h = onder-top; g.draai(x, onder, 2.6, [(0, 0), (h*.04, 0), (h*.06, -.9), (h*.3, -.7), (h*.42, .2), (h*.5, .5), (h*.56, -.8), (h*.64, .3), (h*.7, .5), (h*.74, -1.3), (h*.77, -1.5), (h*.8, -.8), (h*.86, -.6), (h*.9, -1.3), (h*.92, .4), (h*.97, 1.2), (h, 1.2)], -d, mat=mat)


# ---- 1: Gebouw voor Kunsten en Wetenschappen, 's Gravenhage ----
def fig_1a(g):
    T, X1 = 96, 324; hol = lambda y0, y1: [(a, e, y0, y1) for a, e in ((-1, 12), (20, 38), (58, 76), (84, T+1))]
    snij(g, '94,187 110,185 110,218 102,218 102,200 99,196 94,194', T); goot(g, 97, 189, -1, T, 4, 4); zijmuur(g, 102, 110, 218, 270, T, [(-1, 9, 224, 271), (18, 35, 224, 271), (61, 78, 224, 271)]); [zijraam(g, 106, max(0, a), e, 224, 270, 1 if a < 0 else 2, 3, 1.6, 1) for a, e in ((-1, 9), (18, 35), (61, 78))]
    snij(g, '102,270 110,270 110,456 116,460 116,462 95,462 95,460 102,456 102,392 98,390 98,386 102,385', T); snij(g, (92, 462, 195, 467), T, N, BAK); snij(g, '174,462 174,390 184,390 184,456 191,460 191,462 168,462 168,460', T)
    zijmuur(g, 175, 183, 184, 390, T, [*hol(224, 283), *hol(303, 330), *hol(347, 374)]); snij(g, (109.6, 199, 175, 203), T, WIT, MORTEL)
    for y in (291, 338, 380): treden(g, 110, y, 175, y+7.5, 3, T, NOTEN, KOPS, 0, 2.6); snij(g, (110, y+10, 175, y+11.6), T, WIT, MORTEL)
    for y0, y1 in ((283, 297), (330, 345), (374, 388)): langs(g, box(0, y0-1.4, T, y0+1), 173.4, 185, ROODMARMER)
    plak(g, (110, 186, 175, 462), T, T+5, WIT)
    for y0, y1 in ((262, 291), (306, 338), (352, 380)): deur_96(g, (113, y0, 131, y1), T-1.6, 2, ((0, .32), (.38, 1)), 2, NOTEN, uit=1.2, stijl=1.8)
    vakken(g, T, (112, 226, 132, 250), (138, 226, 172, 281), (138, 308, 172, 338), (138, 353, 172, 380)); vakken(g, T, (134, 397, 157, 430), (111, 397, 130, 430), l='r1.6+1'); banden(g, 110, 175, T, (208, 218, 'r2+1 o3+2 r1.6+1'), (384, 390, 'r2+1 o2+1')); snij(g, (110, 430, 174, 434), T, N, BAK); snij(g, (88, 430, 102, 440), T, GROND, GROND)
    # zaalvloer op balken en ijzeren kolommen, de zoldering met vakken
    planken(g, 184, X1, 403.4, 405.6, T, 6, HOUT); kopbalken(g, range(189, 324, 11), 405.6, 410, 4, T); snij(g, (184, 410, X1, 412), T, WIT, MORTEL)
    for x in (219, 262, 305): [g.draai(x, 437, 2.4, [(0, -.4), (.8, .6), (1.6, -.6), (3, 0), (14, 0), (19, 1.6), (22, 3), (24.6, 3)], -d, mat=STAAL) for d in (6, 48, 90)]
    snij(g, (173, 182.6, X1, 185), T, HOUT, KOPS); kopbalken(g, range(182, 324, 14), 185, 189, 5, T); plak(g, (184, 189, X1, 191), 0, T, NOTEN); [plak(g, (184, 191, X1, 194), d, d+5, NOTEN) for d in (0, 22, 45, 68, T-6)]; [plak(g, (x-2, 191, x+2, 193.4), 0, T, NOTEN) for x in range(196, 324, 21)]
    g.kroon(183, X1, 206, 'r2+2 o3+3 r2+1 o3+2 r1.6+1', -T, 194, T+4, WIT, links=0, rechts=0); langs(g, [(0, 194), (T, 194), (T, 206), (T-1, 206), (0, 206)], 183, 185, WIT)
    # achterwand: beneden drie vakken met deuren onder bogen, boven een open galerij met pilaren
    plak(g, (183, 194, X1, 412), T+22, T+26, WIT); D = T; deuren = [box(a, 361, a+31, 403.4) for a in (225, 268)]+[box(311, 361, X1, 403.4)]; plak(g, (183, 298, X1, 412), D, D+4, WIT, deuren); plak(g, (183, 206, X1, 222), D, D+4, WIT); plak(g, (183, 222, 214, 298), D, D+4, WIT); plak(g, (183, 296, X1, 299), D, D+24, WIT)
    for q in deuren: x0, y0, x1, y1 = q.bounds; g.deur((x0, y0, x1, y1), 2 if x1-x0 > 20 else 1, ((0, .28), (.33, .66), (.71, 1)), -D-1.2, NOTEN, 2, 'o1+.6')
    for x in (219, 262, 304.6): g.pilaster(x-4.4, x+4.4, 403, 358, -D+3, 'r5+1.6 o2-1', 'r1+.8 o2+1.4 r1.4+.6', 0, D+2, WIT); plak(g, (x-3.6, 224, x+3.6, 283), D-1, D+5, ROODMARMER); g.kroon(x-3.6, x+3.6, 224, 'r1.4+1 o2+1.4 r1.4+.8', -D+1, None, D+5, WIT); plak(g, (x-4.4, 268, x+4.4, 283), D-1.8, D+5.6, WIT)
    for c in (240.4, 283.4, 326): E = 180, 0 if c < 300 else 95; [g.lijst(cirkelboog(c, 343, r, *E), l, -D, 0, WIT, .5) for r, l in ((19.4, 'r1.6+1.4 r1+.6'), (15.4, 'r1+.8'), (12, 'r1.6+1.2'), (7.6, 'r1+1'))]; c < 300 and g.knop(c, 333, 5.4, 't1.6+1.2 r1-.4 k2-.6', -D, WIT)
    vakken(g, D, (228, 346.6, 238, 354), (244, 346.6, 254, 354), (271, 346.6, 281, 354), (287, 346.6, 297, 354), (311, 346.6, 322, 354), (186, 346, 211, 355), (186, 361, 211, 381), (186, 245, 211, 282)); [g.knop(x, 350.4, 2, 't.8+.8 k1.2+.6', -D, KOPER) for x in (241, 284)]
    for x0, y0, x1, y1 in ((186, 224, 211, 241), (186, 312, 211, 336)): vakken(g, D, (x0, y0, x1, y1), vul=KOPER); [balk_(g, (x, y0+1.6), (x+s*(y1-y0-3.2), y1-1.6), .7, D-1.4-.3*(s > 0), D-.4, STAAL) for s in (-1, 1) for x in np.arange(x0+2+(y1-y0-3.2)*(s < 0), x1-1.8-(y1-y0-3.2)*(s > 0), 3.6).tolist()]
    banden(g, 183, X1, D, (207, 222, 'r3+1 r3+.8 o2+1 r4+.4 o2.4+1.6 r1.6+1'), (299, 311, 'r2+1 o3+2 r3+.6 r2+1.4 o2+1 r1.4+.6'), (342, 345.4, 'r1+.8 o1.4+.8 r1+.4'), (355.6, 360, 'r1+.8 o1.4+.8 r1+.4')); banden(g, 183, 214.4, D, (383, 388, 'r1+.6 o1+.5')); borstwering(g, 214, X1, 283, 296, D-1.4, 26, WIT, 1); plak(g, (312, 236, X1, 283), T+21, T+22.4, NOTEN); vakken(g, T+21, (314, 250, 322, 262), (314, 266, 322, 280), mat=NOTEN); g.kroon(309, X1, 237, 'r1+1 o2+2 r1+.6', -T-21, None, T+24, NOTEN, rechts=0)
    # kap
    dakvlak(g, (X1, 113.6), (94, 187), 1.6, 0, T+26, LOOD); gording(g, (X1, 114.4), (98, 186.6), T+26, 10, 2.8)
    for d in (.6, T/2-2, T-4):
        balk_(g, (X1, 121), (102, 192.6), 3.4, d, d+4); balk_(g, (X1, 130), (140, 184), 2.4, d+.5, d+3.5); plak(g, (240, 149.6, X1, 152.6), d+.4, d+3.6, HOUT); balk_(g, (292, 134), (205, 163), 2, d+.6, d+3.4)
        for x, y in ((203, 155), (246, 141), (294, 126)): plak(g, (x-2.2, y, x+2.2, 183), d-.2, d+4.2, HOUT)
        plak(g, (108, 190, 175, 194), d, d+4, HOUT)


def fig_1b(g):
    T, D, X0, X1 = 118, 176, 361, 533; plak(g, (X0, 186, X1, 440), D, D+6, WIT, [poort(c-6.6, c+6.6, 274, 234) for c in (374, 409, 427, 465, 483, 520)])
    planken(g, X0, X1, 403.4, 405.6, D, 6, HOUT); [plak(g, (X0, 405.6, X1, 410), d, d+4, HOUT) for d in range(4, D, 14)]; plak(g, (X0, 402.6, X1, 412), 0, .9, KOPS); snij(g, (X0, 410, X1, 412), D, WIT, MORTEL)
    for x in (381, 426, 470, 514): g.draai(x, 440, 2.4, [(0, -.4), (.8, .6), (1.6, -.6), (3, 0), (16, 0), (21, 1.6), (25, 3), (28, 3)], -5, mat=STAAL); g.draai(x, 440, 2.4, [(0, -.4), (.8, .6), (3, 0), (16, 0), (21, 1.6), (25, 3), (28, 3)], -60, mat=STAAL)
    # zoldering met vakken, kap en buitenwand met vensters
    snij(g, (X0, 182.6, X1, 185), D, HOUT, KOPS); plak(g, (X0, 185, X1, 189), 0, 5, KOPS); [plak(g, (X0, 185, X1, 189), d, d+5, HOUT) for d in range(19, D, 14)]; plak(g, (X0, 189, X1, 191), 0, T, NOTEN); [plak(g, (x-3, 191, x+3, 195), 0, T, NOTEN) for x in (391, 445.6, 501)]; [plak(g, (X0, 191, X1, 193.4), d, d+4, NOTEN) for d in range(0, T, 23)]
    langskap(g, X0, X1, 113, 187, D+4, (391, 446, 501), 10)
    for x in (391, 446, 501): [plak(g, (x-2, 113+d*.42, x+2, 183), d, d+4, HOUT) for d in (24, 60, 102)]; ligger(g, (x, 2, 152), (x, 100, 152), 3, 3, HOUT)
    for c in (374, 409, 427, 465, 483, 520): boogvenster(g, D, c-6.6, c+6.6, 274, 234, 1, 3, 1.6, 'r1.4+1 o1.4+.8 r1+.6')
    banden(g, X0, X1, D, (274, 278, 'r1.4+1 o1.6+1'), (208, 218, 'r2+1 o3+2 r1.6+1'))
    # loges: vloeren, kolommen, borstweringen, piëdestals met medaillons
    for y in (291, 338, 380): [snij(g, (X0, y+2.5*i, X1, y+12), T+(D-T)*(i+1)/3, NOTEN, WIT, T+(D-T)*i/3) for i in range(3)]
    [plak(g, (X0, a, X1, e), T-2, T+6, WIT) for a, e in ((207, 222), (293, 303), (330, 347), (374, 404))]
    for x in (424, 470): plak(g, (x-6, 303, x+6, 374), T, T+5, NOTEN); vakken(g, T, (x-4.4, 306, x+4.4, 313), (x-4.4, 316, x+4.4, 328), (x-4.4, 350, x+4.4, 357), (x-4.4, 360, x+4.4, 372), mat=NOTEN)
    for x in (X0+4, X1-4): plak(g, (x-4, 303, x+4, 374), T, T+5, NOTEN); vakken(g, T, (x-2.6, 306, x+2.6, 328), (x-2.6, 350, x+2.6, 372), mat=NOTEN)
    for y0, y1 in ((303, 330), (347, 374)): h = y1-y0; g.draai(447, y1, 1.4, [(0, .8), (2, .8), (3, 0), (h*.42, -.2), (h*.5, 1.2), (h*.58, -.2), (h-4, -.4), (h-2, .8), (h, .8)], -T-2, mat=STAAL)
    for x in (391, 501):
        plak(g, (x-11, 303, x+11, 404), T-4, T+4, WIT); vakken(g, T-4, (x-7.4, 308, x+7.4, 316), (x-7.4, 319, x+7.4, 372), (x-7.4, 376.6, x+7.4, 384)); g.knop(x, 348, 7, 't1.4+1 r1-.6 k2+.4', -T+4, WIT); plak(g, (x-12, 296, x+12, 304), T-6, T+4, WIT)
        for s in (-5, 5): plak(g, (x+s-3.6, 226, x+s+3.6, 270), T-1, T+6, ROODMARMER); g.kroon(x+s-3.6, x+s+3.6, 226, 'r1.4+.6 o2+.8 r1.4+.4', -T+1, None, T+5, WIT); plak(g, (x+s-4.4, 268, x+s+4.4, 283), T-2, T+6.6, WIT)
        plak(g, (x-10.6, 194, x+10.6, 222), T-4, T+5, WIT)
    for a, e in ((X0, 380), (402, 490), (512, X1)):
        borstwering(g, a, e, 283, 294, T+1, round((e-a)/4.4), WIT, 1); [vakken(g, T-2, *[(a+1+i*(e-a)/n, y0, a-1+(i+1)*(e-a)/n, y1) for i in range(n)], vul=KOPER) for y0, y1 in ((332, 338), (377, 383)) for n in (max(1, round((e-a)/22)),)]; banden(g, a, e, T-2, (339, 346.6, 'r1.4+1 o2+1.2 r2+.8 r1+.4'), (385, 390, 'r1.4+1 o2+1.2 r1+.4'), (295, 302, 'r1.4+1 o2+1.4 r2+1 r1+.6'))
    banden(g, X0, X1, T-2, (208, 221, 'r3+1 r3+.8 o2+1 r3+.6 o2.4+1.6 r1.6+1'), (398, 404, 'r4+1.6 o1.6-1'))


# ---- 2: Saalbau, Frankfurt ----
def fig_2a(g):
    T, X0, X1 = 92, 589, 758; B = [(610, 12.4), (652, 11.6), (695, 11.6), (738, 12.4)]; O = [poort(c-r, c+r, 246, 206, 192) for c, r in B]; onder = [(600, 268, 622, 288), (641, 268, 662, 288), (665, 268, 685, 288), (689, 268, 711, 288), (725, 268, 747, 288)]
    snij(g, (X0, 357, X1, 370), T+34, N, BAK); snij(g, (X0, 118, X1, 126), T-20, WIT, BAK); plak(g, (X0, 118, X1, 122), T-20, T+36, WIT); plak(g, (X0, 126, X1, 357), T, T+5, WIT, [*O, *onder, (666, 312, 690, 358)]); plak(g, (X0, 122, X1, 357), T+32, T+36, WIT); plak(g, (X0, 246, X1, 258), T+5, T+32, WIT)
    for i, c in enumerate((610, 652, 695, 738)): r = B[i][1]; g.lijst([(c-r, 244), (c-r, 206), *cirkelboog(c, 206, r, 180, 0, 14), (c+r, 206), (c+r, 244)], 'r1.6+1 o1.6+.8 r1+.4', -T, 0, WIT, .5); vakken(g, T+32, (c-10, 200, c+10, 242), mat=NOTEN)
    # koof met lunetten en stijlen
    k = lambda t: (T-22+22*math.sin(t*math.pi/2), 150-24*math.cos(t*math.pi/2)); K = [k(i/6) for i in range(7)]
    for (d0, y0), (d1, y1) in zip(K, K[1:]): vlak3(g, [(X0, d0, y0), (X1, d0, y0), (X1, d1, y1), (X0, d1, y1)], 1.6, WIT)
    for x in (643, 656, 669, 682, 695, 708): langs(g, Polygon([*[(d, y-.2) for d, y in K], *[(d-1.6, y+1.4) for d, y in K[::-1]]]).buffer(.05), x-2.4, x+2.4, WIT)
    for c in (611, 739): plak(g, poort(c-17, c+17, 150, 148, 130), T-8, T+.4, WIT); g.lijst([(c-15, 148), *cirkelboog(c, 148, 15, 180, 0, 15)[1:-1], (c+15, 148)], 'r1.6+1.6 r1+.6', -T+8, 0, WIT, .5); vakken(g, T-8, (c-9, 138, c+9, 147))
    banden(g, X0, X1, T, (150, 168, 'r2+1 o3+2 r2+1 o3+3 r2.4+2 r3+1 o2+1.6 r1.4+.6'), (180, 183, 'r1+.6 o1.4+.8'), (257, 267, 'r2+1 r2+.6 o3+2.4 r1.6+1'), (289, 292, 'r1+.8 o1.4+.8')); [banden(g, a, e, T, (338, 341.4, 'r1+.8 o1.4+.8 r.8+.4'), (353, 357, 'r3+1.6 o1.4-.8')) for a, e in ((X0, 663), (693, X1))]; vakken(g, T, *[(a, 171, a+20, 178) for a in (600, 641, 664, 688, 726)], vul=KOPER)
    for x, w in ((594, 4), (633, 6), (719, 6), (755, 3)):
        for y0, y1, p in ((184, 243, 3), (268, 357, 3)): g.pilaster(x-w, min(X1, x+w), y1, y0, -T+p, 'r3+1.4 t1.6+.6 r1-1', 'r1+.6 o2+1.2 r1.4+.6', 0, T+2, WIT)
        vakken(g, T-3, (x-w+1.6, 194, min(X1, x+w)-1.6, 236), l='r.8+.6'); plak(g, (x-w-.6, 244, min(X1, x+w+.6), 257), T-5, T+4, WIT); vakken(g, T-3, (x-w+1.6, 276, min(X1, x+w)-1.6, 334), l='r.8+.6')
    for a, e in ((600, 626), (640, 712), (726, 751)): borstwering(g, a, e, 245, 256, T-2.4, round((e-a)/3.6), WIT, .9, 1.6)
    vakken(g, T, (667, 183.4, 682, 199), (667, 214, 682, 242), (644, 342.6, 660, 352), (697, 342.6, 710, 352), *[(a, 342.6, a+10, 352) for a in (600, 612, 727, 739)]); g.knop(674.6, 206.6, 5, 't1.4+1 r1-.4 k2+.8', -T, WIT)
    for x in (611, 736): vakken(g, T, (x-11, 296, x+11, 337), l='r1.4+1 o1.6+.6'); vakken(g, T, (x-6, 302, x+6, 331), l='r1.4+1 o1.6-.6', mat=NOTEN)
    deur_96(g, (667, 313, 689, 357), T, 3.6, ((0, .2), (.25, .45), (.5, .7), (.75, 1)), 2, NOTEN, uit=2, stijl=2.2); g.kroon(658, 698, 309, 'r1.4+.6 r3 o2+1.6 r1.4+1.2', -T, None, T+4, WIT); g.geveltop(657, 699, 300.6, 292.6, 'r1+.8 o1+.8', 'r.8+.4 o1.2+1 r.8+.4', -T, -T+.4, diep=T+2, mat=WIT); g.knop(678, 292, 3, 't1+1 k2+1', -T+2, KOPER)


def fig_2b(g):
    T, X0 = 92, 797; snij(g, (X0, 357, 990, 370), T, N, BAK); snij(g, (X0, 118, 860, 124), T, WIT, BAK); snij(g, '860,123 938,123 938,182 926,182 926,150 922,140 914,133 903,130 797,130 797,124 860,124', T)
    # de lagere zijgang met twee verdiepingen loges
    snij(g, '938,158 990,158 990,166 1002,166 1005,160 1007,161 1004,170 991,171 991,188 984,188 984,174 938,172', T); zijmuur(g, 984, 991, 188, 241, T, [(-1, 14, 187, 242), (38, 58, 190, 242), (82, T+1, 190, 242)]); [zijraam(g, 988, max(0, a), min(T, e), 190, 241, 2, 3, 1.6, 1) for a, e in ((-1, 14), (38, 58), (82, 93))]; snij(g, '938,244 984,244 984,241 993,241 993,246 991,250 991,275 986,275 986,254 938,254', T)
    zijmuur(g, 985, 991, 275, 332, T, [(-1, 14, 274, 333), (38, 58, 276, 333), (82, T+1, 276, 333)]); [zijraam(g, 988.4, max(0, a), min(T, e), 276, 332, 2, 3, 1.6, 1) for a, e in ((-1, 14), (38, 58), (82, 93))]; snij(g, (984, 332, 991, 357), T); snij(g, '922,300 985,300 985,307 930,307 922,304', T, WIT); treden(g, 933, 297, 960, 289, 3, T, NOTEN, KOPS, 0, 3); snij(g, (922, 286, 930, 304), T)
    plak(g, (938, 172, 985, 357), T, T+5, WIT)
    for y0, y1 in ((205, 243), (314, 356)): deur_96(g, (946, y0, 968, y1), T-1.6, 4, ((0, .2), (.26, 1)), 2, NOTEN, uit=2, stijl=2.4)
    deur_96(g, (961, 270, 975, 299), T-1.6, 2, ((0, .4), (.46, 1)), 1, NOTEN, uit=1, stijl=2); banden(g, 938, 984, T, (173, 179, 'r2+1 o3+2 r1.4+.6'), (194, 197, 'r1+.8 o1.4+.8')); g.kroon(941, 973, 200, 'r1+.6 o2+1.6 r1.4+1', -T+1, None, T+3, WIT)
    for d in (6, 44, 82):                                              # zuilen voor de loges, boven dubbel
        for x in (910, 932): zuil_96(g, x, d, 243, 182, 4, 5, 9, MARMER, 'korinthisch')
        zuil_96(g, 912, d, 334, 262, 5, 6, 8, MARMER, 'ionisch'); plak(g, (903, 334, 921, 357), d-7, d+7, WIT); plak(g, (902, 333, 922, 336.6), d-8, d+8, WIT)
    snij(g, '898,248 938,248 938,258 900,258 898,254', T); snij(g, (900, 173, 940, 182), T); lengteweer(g, 902, 0, T, 241, 248, 24, WIT, .8, 1.4)
    # achterwand met de orkestnis
    D = T; gaten = [poort(846, 888, 297, 297, 276), box(X0, 276, 817, 297).intersection(Polygon(cirkelboog(796, 297, 21, 90, 0)+[(796, 297)])), box(854, 306, 882, 351), box(X0, 306, 810, 351), box(845, 219, 888, 245), box(X0, 219, 821, 245)]
    plak(g, (X0, 130, 926, 357), D, D+4, WIT, gaten); plak(g, (X0, 200, 926, 357), D+24, D+28, WIT); plak(g, (X0, 245, 926, 250), D+4, D+24, WIT); plak(g, (X0, 298, 926, 303), D+4, D+24, WIT)
    g.lijst([(846, 297), *cirkelboog(867, 297, 21, 180, 0)[1:-1], (888, 297)], 'r2+1.4 o2+1 r1.4+.6', -D, 0, WIT, .5); g.lijst(cirkelboog(796, 297, 21, 86, 0), 'r2+1.4 o2+1 r1.4+.6', -D, 0, WIT, .5)
    for x0, x1, n in ((854, 882, 2), (X0, 810, 1)): g.deur((x0, 306, x1, 351), n, ((0, .2), (.25, .45), (.5, .7), (.75, 1)), -D-1, NOTEN, 2.2, 'o1.2+.7'); g.kroon(x0-3 if n > 1 else X0, x1+3, 306, 'r1.4+.8 o1.6+1 r1+.4', -D, None, D+3, WIT, links=n > 1)
    for x in (827.4, 838): g.pilaster(x-4, x+4, 334, 266, -D+3, 'r2+1 t1.6+.6 r1-1', 'r1+.6 o3+1.4 r1.6+.6', 0, D+2, WIT); zuil_96(g, x, D-5, 243, 219, 2.6, 3, 5, MARMER, 'ionisch')
    plak(g, (819, 333, 846, 357), D-9, D+2, WIT); plak(g, (818, 333, 847, 336.6), D-10, D+2, WIT)
    banden(g, X0, 926, D, (152, 180, 'r3+1 r3+.6 o3+2 r5+.4 o3+2.4 r2+2 r2+.6 o4+3 r2+1'), (253, 265, 'r2+1 r2+.6 o3+2.4 r1.6+1'), (352, 357, 'r3+1.6 o1.4-.8')); banden(g, X0, 898, D, (194, 212, 'r2+1 r2+.6 o3+2 r5+.6 o2.4+2 r1.4+1'), (299, 304, 'r1.4+.8 o2+1.4 r1.4+.6')); g.tanden(X0+1, 896, 198.6, 202.6, 34, -D+4.4, 1.6, .6)
    borstwering(g, X0, 896, 243.6, 254, D-1, 30, WIT, .9, 1.6)
    for i in range(5): c = 803+i*18; vakken(g, D, (c-5, 133, c+5, 150), l='r1.4+1')
    for a in (879, 889): g.lijst([(a+x, y) for x, y in cirkelboog(0, 150, 22, 90, 20, 20)], 'r2+1.4', -D, 0, WIT, .5)
    # daken
    dakvlak(g, (890, 92), (941, 119), 1.4, 0, T, LOOD); dakvlak(g, (938, 131), (992, 158), 1.4, 0, T, LOOD); [balk_(g, (939, 135), (988, 159), 2.4, d, d+3) for d in (2, 44, T-6)]; [balk_(g, (890, 95), (936, 120), 2.4, d, d+3) for d in (2, 44, T-6)]; [plak(g, (892, 97, 895, 123), d, d+3, HOUT) for d in (2.6, 44.6, T-5.4)]


# ---- 3: Tonhalle, Duesseldorf ----
KOLOM_3 = [(0, 1.4), (3, 1.4), (4, .2), (13, .4), (15, 2.4), (17, .4), (19, -.4), (64, -.9), (66, .6), (68, -.6), (72, 1.4), (75, 3), (76, 3)]


def fig_3a(g):
    T, X0, X1, F = 118, 574, 714, 52; plak(g, (X0, 484, X1, 786), T, T+6, WIT, [poort(630, 656, 610, 553), poort(636, 651, 728, 667, 662)]); boogvenster(g, T, 630, 656, 610, 553, 2, 4, 1.8); g.raam(poort(636, 651, 713, 667, 662), 2, 3, 1.5, -T-1.4, HOUT, 1.); g.deur((636, 713, 651, 728), 1, ((0, 1),), -T-1.4, NOTEN, 2); g.lijst([(636, 728), (636, 667), *cirkelboog(643.5, 670, 8.1, 160, 20, 10), (651, 667), (651, 728)], 'r1.4+1 o1.4+.6', -T, 0, WIT, .5)
    langskap(g, X0, X1, 407, 466, T+6, (611, 675), 5, LOOD, HOUT, (612, 674, 8, 112)); snij(g, (X0, 477, X1, 482), T+6, HOUT, KOPS); plak(g, (X0, 482, X1, 484), 0, T+6, WIT); K = [(T-22+22*math.sin(a), 508-24*math.cos(a)) for a in np.linspace(0, math.pi/2, 9)]; langs(g, Polygon([*K, (T+.4, 508), (T+.4, 483.6)]), X0, X1, WIT)
    for x in (611, 675): ligger(g, (x, 1, 476), (x, T, 476), 4, 4, HOUT); plak(g, (x-1.4, 420, x+1.4, 476), 24, 27, HOUT); plak(g, (x-1.4, 442, x+1.4, 476), 66, 69, HOUT)
    banden(g, X0, X1, T, (513, 527, 'r2+1 o3+2 r2.4+1.6 r1.4+1 o2+1.4 r1.4+.6'), (529, 539, 'r2+1 r3+.6 o2+1.4 r1.6+.8'))
    # de galerij langs de zijwand op ijzeren kolommen
    plak(g, (X0, 643, X1, 646), F, T, HOUT); plak(g, (X0, 646, X1, 650), F, F+4, HOUT); [plak(g, (x-2, 646, x+2, 650), F+4, T, HOUT) for x in (612, 643.5, 675)]; plak(g, (X0, 630, X1, 643), F, F+2, WIT); plak(g, (X0, 628, X1, 631), F-2, F+4, NOTEN); banden(g, X0, X1, F, (642, 653, 'r1.6+.8 o2+1.4 r3+.6 o2+1.4 r1.4+.6')); vakken(g, F, *[(a+2, 633, a+26, 640) for a in range(576, 710, 28)])
    for x in (612, 675): g.draai(x, 729, 2.4, KOLOM_3, -F-4, mat=STAAL); [steel(g, vloei([(x+s*2, 666), (x+s*5, 658), (x+s*9, 654)], 5), 1, .7, -F-4, 1, STAAL) for s in (-1, 1)]
    # vloer op gewelven
    planken(g, X0, X1, 728.6, 731, T, 7, HOUT); plak(g, (X0, 731, X1, 738), 0, .5, BAK); langs(g, vul(-50, 50, 731, 782, 738).intersection(box(.5, 0, 50, 900)), X0, X1, WIT); langs(g, box(50, 731, 60, 782), X0, X1, WIT); langs(g, vul(60, T, 731, 782, 738), X0, X1, WIT); snij(g, (X0, 782, X1, 786), T, N, BAK)


def fig_3b(g):
    T, X0 = 112, 758; R = [(-1, 14), (38, 66), (90, T+1)]; snij(g, '936,508 941,500 941,466 950,466 950,538 936,538', T); zijmuur(g, 936, 950, 538, 610, T, [Polygon(cirkelboog((a+e)/2, 538+(e-a)/2, (e-a)/2, 180, 0, 14)+[(e, 611), (a, 611)]) if 0 < a and e < T else box(a, 538, e, 611) for a, e in R]); snij(g, (936, 610, 950, 661), T); zijmuur(g, 936, 950, 661, 729, T, [(a, e, 660, 730) for a, e in R]); snij(g, (941, 729, 950, 786), T)
    for a, e in R: p, q = max(0, a), min(T, e); zijraam(g, 944, p, q, 540, 609, 1 if q-p < 20 else 2, 4, 1.8, 1.2); zijraam(g, 944, p, q, 662, 728, 1 if q-p < 20 else 2, 3, 1.8, 1.2)
    for v in ('950,470 960,470 962,476 966,477 966,481 950,484', '950,486 970,486 973,490 967,493 963,500 950,508', '950,609 965,609 965,613 960,617 950,618', '950,632 965,632 965,636 960,642 950,644', '950,722 962,722 962,745 950,745'): snij(g, v, T)
    for d0, d1 in ((14.5, 36), (68, 88)): langs(g, box(d0, 508, d1, 722), 950, 960, WIT)
    # plafond met holle rand en de kap
    snij(g, '758,478 917,478 917,483 758,483', T, WIT, KOPS); snij(g, Polygon([(917, 478), (941, 478), (941, 500), *[(916+20*math.cos(a), 505-22*math.sin(a)) for a in np.linspace(.1, math.pi/2, 9)]]).buffer(0), T); dakvlak(g, (X0, 406), (951, 466.4), 1.6, 0, T, LOOD); gording(g, (X0, 407), (946, 465.6), T, 8, 2.8)
    for d in (.6, T/2-2, T-4.6):
        balk_(g, (X0, 415), (944, 473), 3.4, d, d+4); plak(g, (X0, 474, 917, 478), d+.2, d+3.8, HOUT); balk_(g, (816, 438), (760, 470), 2.4, d+.5, d+3.5); balk_(g, (882, 456), (818, 474), 2.4, d+.5, d+3.5); [plak(g, (x-1.4, y, x+1.4, 474), d+.3, d+3.7, STAAL) for x, y in ((816, 432), (883, 454))]
    # achterwand met de zuilen en het oplopende podium van het orkest
    A = T+30; plak(g, (X0, 483, 941, 786), A, A+4, WIT); plak(g, (936, 483, 941, 786), T, A, WIT); plak(g, (X0, 515, 936, 538), T-12, T, WIT); plak(g, (X0, 483, 936, 516), T-2, T, WIT, [Polygon([(700, 487), *cirkelboog(868, 508, 21, 90, 0), (889, 520), (700, 520)])]); banden(g, X0, 936, T-12, (513, 522, 'r1.4+.8 o2+1.4 r2+1 r2+.8 o2+1.4 r1.4+.6'), (529, 539, 'r2+.6 r2+.4 o2+1 r1.4+.6'))
    g.lijst([(X0, 487), *cirkelboog(868, 508, 21, 88, 0)], 'r1.6+1.2 o1.4+.6', -T+2, 0, WIT, .5)
    for x, d in ((821, T-6), (896, T-6), (928, T-6), (874, A-10)): zuil_96(g, x, d, 676, 538, 7.4, 6, 18, MARMER, 'korinthisch'); plak(g, (x-10, 676, x+10, 696), d-10, d+9, WIT); plak(g, (x-10.8, 676, x+10.8, 679), d-10.8, d+9.4, WIT)
    for i in range(6): y, d = 729-7.4*(i+1), 34+i*11; plak(g, (X0, y, 936, 729), d, d+11 if i < 5 else A, HOUT); plak(g, (X0, y-1.4, 936, y), d-.8, d+11 if i < 5 else A, NOTEN)
    # galerij
    planken(g, 866, 936, 643, 645, 90, 7, HOUT); kopbalken(g, (872, 886, 900, 914, 928), 645, 649.6, 3, 90); langs(g, box(0, 649.6, 90, 653), 867, 872, HOUT); snij(g, '864,643 870,627 873,627 869,643', 90, NOTEN, KOPS); snij(g, '893,643 899,627 901,627 897,643', 90, NOTEN, KOPS); plak(g, (872, 638, 893, 640), 0, 90, NOTEN)
    for d in (6, 46, 82): g.draai(869.6, 729, 2.4, KOLOM_3, -d, mat=STAAL)
    # vloer op gewelven, kelder en de stoep
    planken(g, X0, 941, 729, 731.4, A, 8, HOUT); kopbalken(g, range(763, 936, 13), 731.4, 735, 3, A); W = unary_union([vul(766, 864, 735, 782, 740), box(X0, 735, 766, 782), box(864, 735, 876, 782), vul(876, 936, 735, 782, 740), box(936, 735, 941, 782)]); snij(g, W.intersection(box(700, 700, 1e3, 752)), A, WIT); plak(g, W.intersection(box(700, 752, 1e3, 782)), 7, A, WIT); snij(g, (X0, 782, 941, 786), A, N, BAK)
    for i in range(7): snij(g, (950, 729+i*1.7+.02, 989+i*4.4, 730.7+i*1.7), 66, N, N, 12)


# ---- 4: Musikverein, Weenen ----
def kandelaar(g, x, d, onder, h):
    """Een staande kandelaar met armen."""
    g.draai(x, onder, 1.3, [(0, 2.2), (h*.06, 2), (h*.1, 0), (h*.3, .5), (h*.36, -.4), (h*.7, -.4), (h*.74, .7), (h*.8, -.3), (h*.96, -.3), (h, .4)], -d, mat=KOPER)
    for s in (-1, 1): steel(g, vloei([(x, onder-h*.62), (x+s*h*.1, onder-h*.58), (x+s*h*.18, onder-h*.68), (x+s*h*.18, onder-h*.8)], 6), .7, .6, -d+.4, 1, KOPER); g.draai(x+s*h*.18, onder-h*.8, .8, [(0, 0), (.8, .8), (1.6, .8), (2, -.2), (6, -.2)], -d, mat=KOPER)


def borstvak(g, x0, x1, d, X, y0, y1, mat=WIT, vul=KOPER, dik=3.):
    """Een dichte borstwering met velden tussen de posten op X."""
    h = y1-y0; plak(g, (x0, y0+1, x1, y1), d, d+dik, mat); plak(g, (x0, y0, x1, y0+2), d-1.6, d+dik+1, mat); E = [x0-3.4, *X, x1+3.4]
    for a, e in zip(E, E[1:]):
        if e-a > 13: vakken(g, d, (a+5, y0+h*.24, e-5, y1-h*.2), vul=vul)
    for x in X: plak(g, (max(x0, x-3.6), y0+1.4, min(x1, x+3.6), y1), d-1.4, d+.5, mat); vakken(g, d-1.4, (max(x0, x-3.6)+1, y0+h*.24, min(x1, x+3.6)-1, y1-h*.2), l='r.8+.6')


def cassetten(g, x0, x1, T, xs, n, y0, y1, mat=NOTEN):
    """Een houten vakkenzoldering: balken in de diepte op xs en dwarsbalken, met een rozet in elk vak."""
    [snij(g, (max(x0, x-2.4), y0, min(x1, x+2.4), y1), T, mat, KOPS) for x in xs]; w = T/n
    for i in range(1, n+1): plak(g, (x0, y0, x1, y1-1.4), i*w-3.6, i*w, mat)
    for a, e in zip(xs, xs[1:]):
        for i in range(n): plak(g, ((a+e)/2-(e-a)*.24, y0, (a+e)/2+(e-a)*.24, y0+1.6), i*w+w*.24, i*w+w*.68, KOPER)


def fig_4a(g):
    T, X0, X1, F = 112, 708, 820, 74; B = (745, 784.4); X = (726, 764.6, 803); ond = [(734, 1088, 757, 1130), (773, 1088, 796, 1130)]
    plak(g, (X0, 884, X1, 1178), T, T+6, WIT, [*[poort(c-9, c+9, 968, 930) for c in B], *ond]); langskap(g, X0, X1, 818, 864, T+4, (727, 803), 11, LOOD, STAAL)
    for x in (727, 803): ligger(g, (x, 1, 866), (x, T, 866), 3, 3, STAAL); [plak(g, (x-1.2, 818+46*d/T+4, x+1.2, 866), d, d+2.4, STAAL) for d in (4, 42, 80)]; [plak(g, (x-.8, 867, x+.8, 878), d, d+1.6, STAAL) for d in (8, 44, 82)]
    snij(g, (X0, 877, X1, 883), T+6, NOTEN, KOPS); cassetten(g, X0, X1, T, (727, 746, 765, 784, 803), 5, 883, 889)
    for c in B: boogvenster(g, T, c-9, c+9, 968, 930, 2, 4, 1.8, 'r2+1.4 o2+.8 r1.4+.4')
    for q in ond: g.raam(box(*q), 2, 2, 1.8, -T-1.4, HOUT, 1.); vakken(g, T, (q[0]-1.6, q[1]-1.6, q[2]+1.6, q[3]+1.6), l='r1+.8 o1-.4')
    for x in X: g.pilaster(x-4, x+4, 970, 917, -T+3, 'r3+1.4 t1.4+.6 r1-1', 'r1+.6 o3+1.4 r1.6+.6', 0, T+2, WIT); x == 764.6 or g.pilaster(x-4, x+4, 1052, 1003, -T+2.4, 'r3+1 o1.4-.8', 'r1+.6 o2+1.2 r1.4+.6', 0, T+2, ROODMARMER)
    banden(g, X0, X1, T, (889, 902, 'r2+1 o3+2 r2+1 r2+1 o2.4+1.6 r1.6+.8'), (907, 917, 'r2+1 r2.4+.6 o2+1.4 r1.6+.8'), (970, 981, 'r2+1 r2+.6 o3+2 r2+1 r1.6+.6'), (996, 1000, 'r1+.6 o1.6+1 r1+.4')); vakken(g, T, (733, 985, 757, 994), (773, 985, 796, 994), (712, 985, 719, 994), (732, 1006, 742, 1048), (786, 1006, 796, 1048), l='r1.2+.8 o1-.4'); [g.knop(x, 990, 5.4, 't1.4+1 r1-.4 k2.4+1', -T, KOPER) for x in (726, 803)]
    deur_96(g, (751, 1009, 778, 1052), T-1.6, 5, ((0, .3), (.37, 1)), 2, NOTEN, uit=2.4, stijl=2.4); g.kroon(746, 783, 1002, 'r1.4+.6 r2 o2+1.6 r1.4+1', -T, None, T+4, WIT); g.geveltop(744, 785, 996.6, 986, 'r1+.8 o1.4+.8', 'r1+.4 o1.4+1 r1+.4', -T, -T+.4, diep=T+2, mat=WIT); [g.knop(764.6+a, 985-b, r, 't1+.8 k2+.8', -T+3, KOPER) for a, b, r in ((0, 0, 3.4), (-6, -2, 2.2), (6, -2, 2.2))]; [plak(g, (a, 1002, a+3, 1052), T-3, T, WIT) for a in (744, 782)]
    # de galerij op vrouwenfiguren en het verhoogde zijpad
    plak(g, (X0, 1070, X1, 1080), F+3, T, WIT); borstvak(g, X0, X1, F, X, 1052, 1070); banden(g, X0, X1, F+2, (1070, 1084, 'r1.6+.6 o2+1.2 r3+.8 r1.4+1 o3+2 r2+.8')); snij(g, (X0, 1168, X1, 1178), T, N, BAK); planken(g, X0, X1, 1166.4, 1168, F-3, 7, HOUT); plak(g, (X0, 1152, X1, 1155), F-2, T, HOUT); W = [(X0+1+i*9.4, 1156.6, X0+7.6+i*9.4, 1165) for i in range(12)]; plak(g, (X0, 1155, X1, 1168), F-3, F, WIT, W); plak(g, (X0, 1155, X1, 1168), F+4, F+5, N); borstvak(g, X0, X1, F-2, X, 1134, 1152)
    for x in X: karyatide(g, x, F+2, 1134, 1084)
    for x in (726, 803): kandelaar(g, x, F+2, 1052, 34)


def fig_4b(g):
    T, X0 = 112, 839; R = [(0, 9), (25, 45), (62, 82), (99, T)]; ra = lambda y0, y1, n: [zijraam(g, 1005, a, e, y0, y1, 1 if e-a < 14 else 2, n, 1.8, 1.1) for a, e in R]
    snij(g, '990,864 1027,864 1024,870 1014,876 1012,882 1012,918 995,918 995,900 990,896', T); zijmuur(g, 995, 1012, 918, 970, T, [Polygon(cirkelboog((a+e)/2, 918+(e-a)/2, (e-a)/2, 180, 0, 12)+[(e, 971), (a, 971)]) if 0 < a and e < T else box(a-1, 917, e+1, 971) for a, e in R]); ra(919, 969, 4)
    snij(g, '995,970 1018,970 1016,976 1012,980 1012,1020 995,1020', T); snij(g, '957,1070 995,1070 995,1068 1012,1068 1012,1097 995,1097 995,1081 957,1081', T); snij(g, '995,1152 1013,1152 1013,1187 990,1187 990,1178 995,1178', T)
    for y0, y1 in ((1020, 1068), (1097, 1152)): zijmuur(g, 995, 1012, y0, y1, T, [(a-(a == 0), e+(e == T), y0-1, y1+1) for a, e in R]); ra(y0+1, y1-1, 2)
    planken(g, X0, 958, 1166.4, 1168, T, 7, HOUT); snij(g, (X0, 1168, 995, 1178), T, N, BAK); treden(g, 958, 1165, 984, 1152.6, 6, T, HOUT, KOPS, 0, 2); snij(g, (984, 1152.6, 995, 1167), T, HOUT, KOPS)
    # kap van ijzer met daaraan de houten zoldering
    dakvlak(g, (X0, 815), (1030, 864), 1.6, 0, T, LOOD); gording(g, (X0, 816), (1020, 862), T, 9, 2.4, STAAL); P = [(840, 823), (879, 833), (919, 843.6), (960, 854)]
    for d in (.6, T/2-1.4, T-3.4):
        balk_(g, (X0, 822), (1004, 865), 3, d, d+2.8, STAAL); plak(g, (X0, 863.4, 1004, 866.4), d+.2, d+2.6, STAAL); [plak(g, (x-1, y, x+1, 864), d+.3, d+2.5, STAAL) for x, y in P]; [plak(g, (x-.7, 866, x+.7, 877.4), d+.6, d+2, STAAL) for x, y in P]
        for (a, y), (e, z) in zip(P, P[1:]): balk_(g, (a, y+2), (e, 863), 1.4, d+.4, d+1.3, STAAL); balk_(g, (a, 863), (e, z+2), 1.4, d+1.5, d+2.4, STAAL)
    snij(g, (X0, 877, 990, 883), T, NOTEN, KOPS); cassetten(g, X0, 990, T, (841, 860, 880, 900, 919, 939, 959, 978), 5, 883, 889)
    # eindwand van de zaal
    B = (860, 900, 940); hoog = [(886, 1005, 912, 1049), (927, 1005, 954, 1049), (965, 1005, 993, 1049)]; laag = [(885, 1088, 912, 1130), (927, 1088, 954, 1130), (965, 1088, 993, 1130)]; plak(g, (X0, 884, 995, 1178), T, T+5, WIT, [*[poort(c-9, c+9, 968, 930) for c in B], *hoog, *laag, (866, 1005, 875, 1049)]); plak(g, (864, 1003, 877, 1051), T+8, T+9, WIT); [plak(g, v, T+5, T+8, WIT) for v in ((864, 1003, 866, 1051), (875, 1003, 877, 1051))]
    for c in B: boogvenster(g, T, c-9, c+9, 968, 930, 2, 4, 1.8, 'r2+1.4 o2+.8 r1.4+.4')
    g.lijst([(968, 968), (968, 930), *cirkelboog(977, 930, 9, 180, 0)[1:-1], (986, 930), (986, 968)], 'r2+1.4 o2+.8 r1.4+.4', -T, 0, WIT, .5)
    for q in (*hoog, *laag): g.raam(box(*q), 2, 2, 1.8, -T-1.4, HOUT, 1.); vakken(g, T, (q[0]-1.6, q[1]-1.6, q[2]+1.6, q[3]+1.6), l='r1+.8 o1-.4')
    for x in (843, 880, 920, 960, 991): g.pilaster(x-4, x+4, 970, 917, -T+3, 'r3+1.4 t1.4+.6 r1-1', 'r1+.6 o3+1.4 r1.6+.6', 0, T+2, WIT)
    banden(g, X0, 995, T, (889, 902, 'r2+1 o3+2 r2+1 r2+1 o2.4+1.6 r1.6+.8'), (907, 917, 'r2+1 r2.4+.6 o2+1.4 r1.6+.8')); banden(g, 884, 995, T, (970, 981, 'r2+1 r2+.6 o3+2 r2+1 r1.6+.6'), (996, 1000, 'r1+.6 o1.6+1 r1+.4')); vakken(g, T, (926, 984, 951, 994), (968, 984, 992, 994)); g.knop(960, 990, 5.4, 't1.4+1 r1-.4 k2.4+1', -T, KOPER)
    plak(g, (X0, 986, 884, 1002), T-12, T, WIT); banden(g, X0, 884, T-12, (984, 990, 'r1+.6 o2+1.6 r1.6+1')); balk_(g, (X0, 970), (887, 983), 4, T-14.6, T, WIT); plak(g, Polygon([(X0, 972), (882, 985), (X0, 985)]), T-11, T, WIT)
    for x in (858, 880, 919): karyatide(g, x, T-6, 1052, 1002)
    D = T-14; plak(g, (X0, 1070, 957, 1080), D+3, T, WIT); borstvak(g, X0, 957, D, (858, 880, 919), 1052, 1070); banden(g, X0, 957, D+2, (1070, 1084, 'r1.6+.6 o2+1.2 r3+.8 r1.4+1 o3+2 r2+.8')); borstvak(g, X0, 957, D-2, (858, 880, 919), 1134, 1152); plak(g, (X0, 1152, 957, 1155), D-2, T, HOUT); W = [(X0+1+i*9.8, 1156.6, X0+8+i*9.8, 1165) for i in range(12)]; plak(g, (X0, 1155, 957, 1168), D-3, D, WIT, W); plak(g, (X0, 1155, 957, 1168), D+4, D+5, N); [g.pilaster(x-4, x+4, 1134, 1084, -D-3, 'r3+1.4 t1.4+.6 r1-1', 'r1+.6 o3+1.4 r1.6+.6', 0, D+9, WIT) for x in (858, 880, 919)]
    # de galerij langs de zijwand
    for y0, y1 in ((1052, 1070), (1134, 1152)): langs(g, box(0, y0+2, D, y1), 957, 960, WIT); langs(g, box(0, y0, D, y0+2), 955.6, 961.4, WIT)
    for d in (7, 45, 84): karyatide(g, 960, d, 1134, 1081)
    for d in (7, 84): kandelaar(g, 958.6, d, 1052, 34)


# ---- 5: Odeon, Muenchen ----
def fig_5(g):
    c, T = 723, 158; Z = (17, 33.3, 49.5, 65.6, 81.6); ring = lambda r0, r1, a: Point(c, 0).buffer(r1, 48).difference(Point(c, 0).buffer(r0, 48)).intersection(box(c, a, c+400, 400)); laag = lambda r0, r1, y0, y1, mat=WIT, a=.8: plat(g, ring(r0, r1, a), y0, y1, mat)
    # buitenmuur van de zaal, half rond, met de galerij op zuilen ervoor
    for y0, y1, a in ((1249, 1276, .8), (1276, 1298, 9), (1298, 1413, .8), (1413, 1450, 9), (1450, 1464, .8)): laag(149, 157, y0, y1, WIT, a); a < 1 and plak(g, (872, y0, 880, y1), 0, .8, BAK)
    laag(.1, 126, 1243, 1249, HOUT); laag(126, 157, 1248.4, 1249.8, HOUT); plak(g, (c, 1243, 849, 1249), 0, .8, KOPS); laag(.1, 114, 1249, 1251, NOTEN); [laag(r, r+3, 1251, 1253, KOPER) for r in (30, 62, 94)]
    for r0, r1, y0, y1 in ((114, 149, 1249, 1252), (115, 134, 1252, 1255), (117, 132, 1255, 1260), (119, 131, 1260, 1262), (120, 130, 1262, 1266), (114, 149, 1347, 1351), (115.6, 149, 1351, 1356), (117, 128, 1356, 1362), (115, 128, 1362, 1365), (117.6, 128, 1365, 1371), (116.4, 128, 1371, 1375)): laag(r0, r1, y0, y1)
    for v in ((840, 1250, 851, 1266), (840, 1356, 851, 1375), (840, 1349, 872, 1356)): plak(g, v, 0, .8, BAK)
    for r0, y0, y1 in ((119, 1375, 1460), (118, 1436, 1440), (118, 1450, 1453), (117.6, 1455, 1460)): laag(r0, 126, y0, y1, WIT, 10)
    plak(g, (840, 1381, 851, 1450), 1, 10, WIT); plak(g, (838.6, 1450, 852.4, 1460), 0, 11.4, WIT); plak(g, (839, 1375, 852, 1381), 0, 10.6, WIT)
    om_as(g, c, lambda h: (zuil_96(h, c+125, 0, 1333, 1266, 4.4, 5, 8, MARMER, 'ionisch'), plak(h, (c+119, 1333, c+131, 1347), -6, 6, WIT)), Z); laag(120, 124, 1333.6, 1336); laag(119.6, 124.4, 1344.6, 1347); om_as(g, c, lambda h: h.draai(c+122, 1344.6, 1, baluster_(8.6, 1), 0, mat=WIT), [a for a in np.arange(2, 90, 2.05).tolist() if min(abs(a-z) for z in Z) > 3.4])
    om_as(g, c, lambda h: deur_96(h, (c-11, 1304, c+11, 1346), 148, 3, ((0, .28), (.36, 1)), 2, NOTEN, uit=1.4, stijl=2.4), (-33, -66)); om_as(g, c, lambda h: deur_96(h, (c-9, 1427, c+9, 1460), 148, 3, ((0, .4), (.48, 1)), 2, NOTEN, uit=1.4, stijl=2.2), (-67,))
    om_as(g, c, lambda h: medaillon(h, c, 1407, 7, 9.6, 118), (-17.6, -34, -52, -69)); deur_96(g, (c+.2, 1413, c+15, 1460), 114.6, 4, ((0, .24), (.32, .68), (.76, 1)), 1, NOTEN, uit=1.6, stijl=2.4); g.kroon(c, c+20, 1408, 'r2+.8 r3 o2+1.6 r1.4+1', -114.6, None, 121, NOTEN, links=0); [g.knop(x, 1398, r, 't1+.8 k2+.8', -113, KOPER) for x, r in ((c+3, 3), (c+16, 2.4))]
    # vloeren en kelder
    laag(.1, 157, 1460, 1463, HOUT); plak(g, (c, 1460, 880, 1463), 0, .8, KOPS); W = unary_union([box(759, 1464, 774, 1484), box(839, 1464, 851, 1484), box(868, 1464, 880, 1484), vul(774, 839, 1464, 1476, 1468), vul(694, 759, 1464, 1476, 1468).intersection(box(c, 0, 800, 2e3)), vul(851, 868, 1464, 1474, 1468)]); snij(g, W, 60, WIT); snij(g, (880, 1459, 980, 1464), T, HOUT, KOPS); snij(g, (880, 1474, 980, 1480), T, N, BAK)
    # zijvleugel met twee verdiepingen
    R = [(-1, 12), (34, 56), (78, 100), (122, 144)]
    for v in ('972,1306 990,1306 996,1312 990,1318 988,1324 988,1337 980,1337 980,1318 972,1318', '980,1377 988,1377 988,1390 991,1392 991,1400 988,1404 988,1415 980,1415', '980,1450 988,1450 988,1454 992,1456 992,1462 988,1464 988,1488 978,1488 978,1480 980,1480'): snij(g, v, T)
    for y0, y1 in ((1337, 1377), (1415, 1450)): zijmuur(g, 980, 988, y0, y1, T, [(a, e, y0-1, y1+1) for a, e in R]); [zijraam(g, 984.6, max(0, a), e, y0, y1, 1 if a < 0 else 2, 3, 1.6, 1) for a, e in R]
    snij(g, (880, 1391, 980, 1394), T, HOUT, KOPS); kopbalken(g, range(888, 980, 14), 1394, 1401, 4, T); snij(g, (880, 1401, 980, 1403.6), T, WIT, MORTEL); snij(g, (880, 1307, 980, 1310), T, HOUT, KOPS); kopbalken(g, range(888, 972, 14), 1310, 1315, 4, T); snij(g, (880, 1315, 980, 1317.4), T, WIT, MORTEL); plak(g, (872, 1249, 988, 1480), T, T+5, WIT, [Polygon([(881, 1200), (881, 1251), (992, 1309), (992, 1200)])])
    for y0, y1 in ((1348, 1391), (1419, 1459)): deur_96(g, (935, y0, 961, y1), T-1.6, 3, ((0, .2), (.28, .74), (.82, 1)), 2, NOTEN, uit=1.6, stijl=2.6)
    banden(g, 880, 980, T, (1318, 1331, 'r2+1 r3+.4 o3+2 r2+1.4 o2+1.6 r1.6+1'), (1403.6, 1407, 'r1+.8 o1.6+1'), (1454, 1459, 'r3+1 o1.4-.8'))
    # kappen: laag over de zaal, steiler over de zijvleugel
    dakvlak(g, (c, 1210), (881, 1248), 1.6, 0, T, LOOD); dakvlak(g, (878, 1247.6), (992, 1307), 1.6, 0, T, LOOD); gording(g, (c, 1211), (876, 1247), T, 7, 2.6); gording(g, (884, 1251), (986, 1305), T, 6, 2.6)
    for d in (.6, 52, 104, T-4.6): balk_(g, (c, 1218), (846, 1246), 3, d, d+4); plak(g, (c, 1239, 842, 1243), d+.2, d+3.8, HOUT); [plak(g, (x-2, y, x+2, 1240), d+.4, d+3.6, HOUT) for x, y in ((738, 1219), (753, 1223), (780, 1230))]; balk_(g, (881, 1256), (978, 1306), 3, d, d+4); balk_(g, (883, 1306), (930, 1281), 2.6, d+.4, d+3.6); balk_(g, (930, 1281), (972, 1306), 2.6, d+.6, d+3.4); plak(g, (927, 1278, 933, 1285), d-.2, d+4.2, HOUT)
    f = lambda x: 1210+(x-c)*.2405
    for a, m, e, d0, d1, y, top in ((780, 799, 818, 44, 84, 1220, 1209), (c, c, 740, 10, 128, 1209, 1198)): plak(g, Polygon([(a, y), (m, top), (e, y), (e, f(e)), (a, f(a))]).buffer(0), d0+1, d1-1, HOUT); [dakvlak(g, (m, top), (z, y), 1.2, d0-1.4, d1+1.4, LOOD) for z in (a, e) if z != m]


# ---- 6: het nieuwe concertgebouw te Leipzig ----
def slinger(g, x0, x1, y, zak, d, n=11, r=1.2, mat=KOPER):
    """Een guirlande van knoppen tussen twee punten."""
    for i in range(n): t = i/(n-1); g.knop(x0+(x1-x0)*t, y+zak*(1-(2*t-1)**2), r*(.7+.6*(1-abs(2*t-1))), 'k1+1', -d, mat)


def ovaal(cx, cy, rx, ry, a0=math.pi, a1=-math.pi, n=33):
    """Punten van een ellips met de klok mee vanaf links."""
    return [(cx+rx*math.cos(t), cy-ry*math.sin(t)) for t in np.linspace(a0, a1, n)]


def stoel(g, x, y, d, h=12., mat=ROODMARMER):
    """Een eenvoudige stoel, van opzij gezien, met de leuning links."""
    plak(g, (x, y-h*.46, x+h*.52, y-h*.34), d, d+6, mat); balk_(g, (x-h*.1, y-h), (x+h*.05, y-h*.36), 1.3, d, d+6, mat); [plak(g, (x+a, y-h*.36, x+a+1, y), d+b, d+b+1, NOTEN) for a in (.2, h*.42) for b in (.2, 4.8)]


def medaillon(g, cx, cy, rx, ry, d):
    """Een ovaal portretmedaillon: een schijf met een parelrand en een borstbeeld in vlak relief."""
    plak(g, Polygon(ovaal(cx, cy, rx, ry)[:-1]), d-1.6, d+3, N); g.lijst(ovaal(cx, cy, rx-.4, ry-.4), 't1.4+1', -d+1.6, 0, KOPER, .5); plak(g, Polygon([(cx-3.8, cy+5.6), (cx-3, cy+2.6), (cx-1.2, cy+1.4), (cx+1.2, cy+1.4), (cx+3, cy+2.6), (cx+3.8, cy+5.6), (cx, cy+7)]), d-3.4, d-1.4, MARMER); g.knop(cx, cy-1.4, 2.7, 'k2.7+1.8', -d+1.6, MARMER)


def fig_6a(g):
    T, X1 = 104, 377; R = [(-1, 10), (32, 54), (76, 98)]
    # de foyer links
    for v in ('74,591 84,588 100,588 100,620 91,620 90,608 84,602 79,598', '87,651 91,649 99,649 99,660 91,660 87,656', '91,711 99,711 99,757 85,757 91,744 88,730 88,714 91,713'): snij(g, v, T)
    for y0, y1, rond_ in ((620, 649, 1), (660, 711, 0)): zijmuur(g, 91, 99, y0, y1, T, [Polygon(cirkelboog((a+e)/2, y0+(e-a)/2, (e-a)/2, 180, 0, 12)+[(e, y1+1), (a, y1+1)]) if rond_ and a > 0 else box(a, y0-1, e, y1+1) for a, e in R]); [zijraam(g, 95, max(0, a), e, y0+.4, y1, 1 if a < 0 else 2, 2 if rond_ else 4, 1.6, 1) for a, e in R]
    dakvlak(g, (84, 587), (213, 567), 1.6, 0, T, LOOD); gording(g, (100, 585), (211, 568), T, 6, 2.6); snij(g, Polygon([(100, 612), (156, 610), (212, 612), *[(212-i*112/24, 622-5*abs(math.sin(i/12*math.pi))) for i in range(25)]]).buffer(0), T, WIT); [plak(g, (x-2, 573+(212-x)*.15, x+2, 612), d, d+4, HOUT) for x in (128, 187) for d in (.6, 50, T-4.6)]
    plak(g, (99, 612, 213, 760), T, T+4, WIT, [(176, 688, 197, 728)]); plak(g, (170, 680, 202, 730), T+16, T+17, WIT); plak(g, (170, 728, 202, 731), T, T+16, MARMER)
    for m in (128, 187): g.lijst([(m-23, 650), *cirkelboog(m, 650, 23, 180, 0)[1:-1], (m+23, 650)], 'r2+1.4 o2+1 r1.4+.6', -T, 0, WIT, .5)
    banden(g, 99, 213, T, (650, 658, 'r2+1 o2.4+1.6 r1.4+.8'), (662, 668, 'r1+.6 o2+1.4 r1.4+.6')); g.lijst([(104, 672), (104, 722), (148, 722), (148, 672)], 'r1.4+1 o2+1.2 r1-.8 r2+.4 o2-1.6', -T, 1, KOPER, .5); plak(g, (112, 680, 140, 714), T-.4, T+.4, GLAS); g.pilaster(152, 158, 728, 668, -T+3, 'r3+1.4 t1.4+.6 r1-1', 'r1+.6 o3+1.4 r1.6+.6', 0, T+2, ROODMARMER)
    vakken(g, T, (163, 671, 209, 681), vul=KOPER); g.lijst([(176, 728), (176, 688), (197, 688), (197, 728)], 'r2+1.4 o2+1 r1.4+.4', -T, 0, WIT, .5)
    for s in (-1, 1): [steel(g, vloei([(186.5+s*(1+i*1.5), 689), (186.5+s*(4+i*1.1), 702), (186.5+s*(7.4+i*.5), 712), (186.5+s*(7+i*.6), 728)], 5), 1.3, 1.1, -T-3, 1, ROODMARMER) for i in range(6)]
    snij(g, '150,728 212,728 212,740 156,740', T, WIT); [plak(g, (99, 757-3.6*(i+1), 150, 757), 8+i*8, 16+i*8 if i < 7 else T, MARMER) for i in range(8)]; snij(g, (85, 757, X1, 762), T, N, BAK); borstwering(g, 152, 211, 712, 728, 5, 14, WIT, 1.2); lengteweer(g, 151.6, 8, 70, 712, 728, 15, WIT, 1.1, 1.6)
    # de muur van de zaal en het gewelfde plafond
    snij(g, '203,475 207,473 212,475 212,460 219,464 219,512 212,512 212,484 206,482', T); zijmuur(g, 212, 219, 512, 556, T, [Polygon(ovaal((a+e)/2, 534, (e-a)/2, 20)) for a, e in R]); snij(g, (212, 556, 219, 757), T); dakvlak(g, (208, 462), (250, 447), 1.6, 0, T, LOOD); [balk_(g, (213, 464), (249, 451), 3, d, d+4) for d in (.6, 50, T-4.6)]
    P = [(219, 476), (224, 498), (240, 511), (262, 515), (300, 507), (346, 497), (362, 481), (X1, 474)]; Q = [(X1, 484), (366, 490), (353, 506), (346, 513), (310, 517), (262, 523), (244, 520), (219, 513)]; nis = ovaal(X1, 566, 52, 38, math.pi, math.pi/2, 18); snij(g, Polygon(P+Q).buffer(0), T, WIT); plak(g, Polygon([*Q, (219, 757), (X1, 757)]).buffer(0), T, T+4, WIT, [Polygon([*nis, (X1, 660), (340, 660), (340, 566)]).buffer(0), Point(287, 540).buffer(9, 24)])
    # orgel in een nis
    plak(g, (320, 505, X1, 740), T+26, T+28, WIT); g.lijst(nis, 'r2+1.6 o2+1 r1.4+.6', -T, 0, WIT, .5); plak(g, (340, 640, X1, 662), T+2, T+22, NOTEN); vakken(g, T+2, (343, 644, 353, 658), (356, 644, 366, 658), l='r1.4+1', mat=NOTEN); [g.draai(344+i*3.7, 640, 1.6, [(0, -.9), (6, 0), (52+5*math.sin(i*1.1)+i*.8, 0), (52.4+5*math.sin(i*1.1)+i*.8, -.6)], -T-8, mat=STAAL) for i in range(9)]; plak(g, (340, 612, X1, 615), T+4, T+20, NOTEN); [plak(g, (x-1.4, 574, x+1.4, 640), T+4, T+20, NOTEN) for x in (341.4, 359.6)]
    # zijwand: ronde vensters, pilasters, omlijste vakken, trofee
    g.lijst(ovaal(287, 540, 9, 9), 'r1.6+1.2 o1.6+.8 r1+.4', -T, 0, KOPER, .5); plak(g, Point(287, 540).buffer(9, 24), T+1.4, T+2, GLAS); g.lijst([(261, 558), *cirkelboog(285, 558, 24, 178, 2), (309, 558)], 'r1.6+1.2 o1.6+.8', -T, 0, WIT, .5); g.lijst(ovaal(248, 558, 24, 32, math.pi, math.pi*.58, 12), 'r1.6+1.2 o1.6+.8', -T, 0, WIT, .5)
    banden(g, 219, 322, T, (558, 566, 'r2+1 o2.4+1.6 r1.4+.8'), (571, 581, 'r1.4+.6 r2+.6 o3+2 r1.6+1'), (655, 661, 'r1.4+.8 o2+1.2 r1.4+.6')); [g.pilaster(x-w, x+w, 655, 582, -T+3, 'r3+1.4 t1.4+.6 r1-1', 'r1+.6 o3+1.4 r1.6+.6', 0, T+2, ROODMARMER) for x, w in ((249, 3.6), (310, 3.6), (321, 2.4))]; vakken(g, T, (224, 586, 243, 652), (257, 586, 303, 652), (326, 586, 337, 652), l='r1.4+1 o1.6+.6 r1-.6'); slinger(g, 259, 301, 589, 8, T); slinger(g, 226, 241, 589, 5, T, 7)
    prent(g, B_124, (262, 594, 304, 656), T, KOPER, 2.2)
    # orkestpodium, loge en vloer
    snij(g, (219, 727, X1, 737), T, HOUT, BAK); [plak(g, (252, 727-5.6*(i+1), X1, 727), 50+i*7, 57+i*7 if i < 7 else T, HOUT) for i in range(8)]; plak(g, (222, 712, X1, 727), 40, 43, NOTEN); plak(g, (222, 710.6, X1, 713), 38.6, 44, NOTEN); [g.knop(x, 720, 2.6, 't1+.8 k1.6+.4', -40, KOPER) for x in range(284, 376, 9)]; vakken(g, 40, *[(a, 715, a+5.4, 725) for a in range(256, 280, 8)], mat=NOTEN)
    snij(g, (219, 672, 250, 679), T-2, WIT); snij(g, (250, 660, 252, 680), T-2, WIT, WIT); banden(g, 252, 322, T, (678, 682, 'r1+.6 o1.4+1 r1+.4')); vakken(g, T, *[(a, 664, a+8, 676) for a in (263, 274.6, 286.2, 297.8)], (225, 688, 235, 708), (237, 688, 247, 708), l='r1.4+1 o1.4-.6'); borstwering(g, 326, 339, 666, 680, T-3, 5, WIT, .9, 1.4)
    for x, y in ((228, 672), (238, 672), (228, 727), (238, 727)): stoel(g, x, y, 14)
    plak(g, (219, 737, X1, 757), T-1, T, WIT); banden(g, 219, X1, T-1, (740, 747, 'r1.4+.8 o2+1.4 r1.4+.8'))


def fig_6b(g):
    T, X0, X1, F = 100, 397, 525, 64; P = [*vloei([(X0, 499), (405, 494), (414, 484), (428, 480), (443, 484), (455, 495), (470, 500)], 5), (X1, 501)]; K = ovaal(427, 508, 19, 19, 0, math.pi, 17); snij(g, Polygon([*P, (X1, 508), (468, 508), (466, 520), (456, 520), (452, 508), *K, (X0, 510)]).buffer(0), 4, WIT); plak(g, Polygon([*P, (X1, 508), *K, (X0, 508)]).buffer(0), 4, T, WIT)
    plak(g, Polygon([(X1, 508), *K, (X0, 508), (X0, 740), (X1, 740)]).buffer(0), T, T+5, WIT, [poort(m-22, m+22, 557, 557, 533) for m in (429, 493)]); plak(g, (458, 508, 464, 522), 4, T, WIT)
    for m in (429, 493): g.raam(poort(m-22, m+22, 557, 557, 533), 4, 1, 1.8, -T-1.4, HOUT, 1.); g.lijst(ovaal(m, 557, 24, 26, math.pi, 0, 24), 'r1.6+1.2 o1.6+.8 r1+.4', -T, 0, WIT, .5)
    banden(g, X0, X1, T, (558, 566, 'r2+1 o2.4+1.6 r1.4+.8'), (571, 583, 'r1.4+.6 r2+.6 o3+2 r2+1 r1.6+1')); [banden(g, a, e, T, (655, 662, 'r1.4+.8 o2+1.2 r1.4+.6')) for a, e in ((X0, 416), (443, X1))]; [g.pilaster(x-4, x+4, 655, 583, -T+3, 'r3+1.4 t1.4+.6 r1-1', 'r1+.6 o3+1.4 r1.6+.6', 0, T+2, ROODMARMER) for x in (401, 461, 521)]
    for a, e in ((407, 455), (468, 515)): m = (a+e)/2; vakken(g, T, (a, 586, e, 652), l='r1.4+1 o1.6+.6 r1-.6'); slinger(g, a+4, m-4, 589, 5, T, 9); slinger(g, m+4, e-4, 589, 5, T, 9); [g.knop(x, 592+i*3.4, 1.3, 'k1+1', -T, KOPER) for x in (a+4, e-4) for i in range(7)]; g.lijst(ovaal(m, 601, 4.4, 6, n=25), 'r1+.8 k1.2+.6', -T, 0, KOPER, .5); g.knop(m, 600, 3, 'k3+1.4', -T, MARMER)
    deur_96(g, (421, 637, 438, 668), T-1.8, 3, ((0, .4), (.48, 1)), 2, NOTEN, uit=1.6, stijl=2); g.kroon(417, 442, 634, 'r1+.6 o2+1.6 r1.4+.8', -T+1.6, None, T+3, NOTEN)
    # loge langs de zijwand en de zaalvloer
    plak(g, (X0, 668, X1, 676), F, T, WIT); plak(g, (X0, 662, X1, 682), F, F+3, WIT); banden(g, X0, X1, F, (660, 664, 'r1+.6 o1.6+1 r1+.4'), (680, 684, 'r1+.6 o1.4+1 r1+.4')); [g.knop(x, 672, 3, 't1+.8 k2+.6', -F, KOPER) for x in range(405, 525, 16)]; [plak(g, (x-3.4, 667, x+3.4, 677.4), F-.8, F+.4, NOTEN) for x in range(413, 522, 16)]
    vakken(g, T, *[(a, 693, a+13, 706) for a in (400, 417, 434, 451, 468, 505)], l='r1.4+1 o1.4-.6'); deur_96(g, (487, 692, 498, 726), T-1.8, 2, ((0, .4), (.48, 1)), 1, NOTEN, uit=1.2, stijl=2); banden(g, X0, X1, T, (685, 689, 'r1+.6 o1.4+1 r1+.4')); [banden(g, a, e, T, (709, 713, 'r1+.6 o1.4+1')) for a, e in ((X0, 483), (502, X1))]
    snij(g, (X0, 727, X1, 731), T+5, HOUT, KOPS); snij(g, (X0, 731, X1, 737), T+5, WIT, BAK); banden(g, X0, X1, T, (737, 745, 'r1.4+.8 o2+1.4 r2+.8 r1.4+.4')); [stoel(g, x, 727, d) for x in range(401, 518, 17) for d in (24, 40, 74)]; [plak(g, (x-2, 684, x+2, 727), F+1, F+5, WIT) for x in (399, 461, 523)]


def rijen(x0, x1, y0, y1, n, breed, z, langs_=0):
    """Rijen stoelen als lage banken: n rijen tussen x0 en x1 (of, met langs_, tussen y0 en y1)."""
    a, e = (y0, y1) if langs_ else (x0, x1); w = (e-a)/n
    return [((x0, a+i*w, x1, a+i*w+breed) if langs_ else (a+i*w, y0, a+i*w+breed, y1), z, z+2.4, ROODMARMER) for i in range(n)]


def steek_(x0, y0, x1, y1, n, kant, z0, z1):
    """Een trapsteek als losse blokken van hoogte z0 naar z1; `kant` is waar hij heen klimt."""
    w, h, r = (x1-x0)/n, (y1-y0)/n, (z1-z0)/n
    return [({'>': (x0+i*w, y0, x0+(i+1)*w, y1), '<': (x1-(i+1)*w, y0, x1-i*w, y1), 'v': (x0, y0+i*h, x1, y0+(i+1)*h), '^': (x0, y1-(i+1)*h, x1, y1-i*h)}[kant], 0, z0+r*(i+1), N) for i in range(n)]


def om_y(E, m):
    """Dezelfde stukken nog eens, gespiegeld om de lijn y = m."""
    return [*E, *[(scale(q if hasattr(q, 'geom_type') else box(*q), 1, -1, origin=(0, m)), z0, z1, k) for q, z0, z1, k in E]]


def fig_6c(g):
    c, V = 941.5, 11; zaal = Polygon([(230, 862), (536, 862), (548, 880), (548, 1003), (536, 1021), (230, 1021)]); trap_ = [box(324, 794, 486, 831), box(324, 1052, 486, 1089)]
    vloer = unary_union([box(146, 824, 664, 1059), box(118, 886, 147, 996), box(277, 794, 536, 826), box(277, 1057, 536, 1088)]).difference(unary_union(trap_)); E = [(vloer, 3, V, VLOER_)]
    # de grote trappen: van de gang omlaag naar het bordes in het midden
    T = [((390, 795, 418, 829), 0, 3.4, N), ((324, 795, 349, 815), 0, 8.4, N), ((459, 795, 486, 815), 0, 8.4, N), *steek_(324, 815, 349, 831, 6, 'v', 8.4, V), *steek_(459, 815, 486, 831, 6, 'v', 8.4, V), *steek_(349, 795, 390, 817, 13, '<', 3.4, 8.4), *steek_(418, 795, 459, 817, 13, '>', 3.4, 8.4), leuning(351, 817, 389, 830, V+6), leuning(419, 817, 458, 830, V+6)]; E += om_y(T, c)
    # stoelen in de zaal en het getrapte podium
    for r in (36, 42.4, 48.8, 55.2):
        for s in (-1, 1): m = Point(292, c+s*37); E += [(m.buffer(r+3, 16).difference(m.buffer(r, 16)).intersection(box(229, c+37, 292, 1019) if s > 0 else box(229, 864, 292, c-37)), V, V+2.4, ROODMARMER), (box(289-r, c+4*s, 292-r, c+37*s), V, V+2.4, ROODMARMER)]
    for y0, y1 in ((886, 937), (946, 996)): E += rijen(281, 455, y0, y1, 29, 3, V)
    for x0, x1 in ((292, 333), (342, 401), (411, 470)): E += rijen(x0, x1, 864.5, 878.5, 3, 2.6, V, 1)+rijen(x0, x1, 1005, 1019, 3, 2.6, V, 1)
    podium = box(462, 884, 500, 999).buffer(-12).buffer(12).union(zaal.intersection(box(484, 800, 600, 1100))); E += [(podium, V, V+2.4, HOUT)]+[(podium.difference(Point(436, c).buffer(r, 32)), V+2.4, V+2.4+2*(i+1), HOUT) for i, r in enumerate((62, 76, 90, 103))]
    # de glazen luifel voor de ingang
    luifel = box(59, 873, 97, 1010).buffer(-18).buffer(18, 12); E += [(luifel, 9, 10, GLAS), (luifel.difference(luifel.buffer(-1.6)), 8.4, 11, STAAL), ((77, 875, 79, 1008), 10, 11.4, STAAL), *[(box(59, y, 97, y+1).intersection(luifel), 10, 11, STAAL) for y in range(880, 1006, 9)]]
    plan(g, '6c', (57, 781, 684, 1101), dun=3.2, h=22, wis=[(57, 1077, 263, 1101), (545, 1074, 684, 1101), (57, 860, 99, 1020), zaal, *trap_], extra=E, trap=[wentel(297, 807, 8, (277, 793, 317, 823), 90, 420, 26), wentel(297, 1076, 8, (277, 1061, 317, 1087), 270, 600, 26), wentel(515, 807, 8, (494, 793, 535, 823), 90, 420, 26), wentel(515, 1076, 8, (494, 1061, 535, 1087), 270, 600, 26), recht(565, 871, 573, 893, 9, '^'), recht(565, 990, 573, 1012, 9, 'v')])


def fig_6d(g):
    c = 1276; W = [(324, 1131, 485, 1152), (392, 1150, 417, 1170), (380, 1153, 432, 1157), (380, 1167.6, 432, 1171), (360, 1191, 383, 1213), (391.6, 1191, 417, 1213), (425.4, 1191, 447.6, 1213), (383, 1195.6, 426, 1202)]; W = [(*q[:1], a, q[2], e) for q in W for a, e in ((q[1], q[3]), (2*c-q[3], 2*c-q[1]))]
    # van de garderobezaal omhoog, over het bordes en dan naar links en rechts
    T = [*steek_(359, 1190, 448, 1211, 8, '^', 3, 7), ((352, 1165, 454, 1190), 0, 7, N), *steek_(388, 1153, 424, 1167, 6, '^', 7, 10), ((390, 1131, 417, 1153), 0, 10, N), *steek_(349, 1131, 390, 1152, 14, '<', 10, 17), *steek_(417, 1131, 458, 1152, 14, '>', 10, 17), ((323, 1131, 349, 1152), 0, 17, N), ((458, 1131, 486, 1152), 0, 17, N)]; ring = box(280, 1201, 531, 1351).buffer(-30).buffer(30, 12)
    toog = ring.difference(ring.buffer(-5.4)).difference(unary_union([box(270, 1236, 300, 1316), box(349, 1190, 460, 1362)])); E = om_y(T, c)+[(toog, 3, 10, HOUT), (toog.buffer(.7), 10, 11, NOTEN)]
    plan(g, '6d', (62, 1115, 690, 1444), dun=3.2, h=16, wis=[(57, 1115, 263, 1134), (57, 1405, 160, 1444), (57, 1416, 263, 1444), (560, 1100, 700, 1140), (57, 1130, 90, 1420), *delen(ring.difference(ring.buffer(-7)).intersection(box(290, 1190, 522, 1365))), *W], extra=E, trap=[wentel(297, 1143, 8, (276, 1128, 317, 1159), 90, 420, 28), wentel(297, 1409, 8, (276, 1393, 317, 1424), 270, 600, 28), recht(565, 1205, 574, 1228, 9, '^'), recht(565, 1324, 574, 1347, 9, 'v')])


@blad(B_124, 'Concertzalen', (-22, 12), 1556)
def _(b, H):
    g = Gevel(b, H, B_124)
    for f in (fig_1a, fig_1b, fig_2a, fig_2b, fig_3a, fig_3b, fig_4a, fig_4b, fig_5, fig_6a, fig_6b, fig_6c, fig_6d): f(g)
