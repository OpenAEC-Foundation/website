"""Gugel, plaat III.24a: musea. Doorsneden van het Oostenrijks museum te Wenen, het ontwerp voor een museum te Leiden, het museum te Bern, de Glyptotheek te München en een ontwerp
voor Berlijn, en drie oplossingen voor een gevel met hooggeplaatste vensters. De gebouwen zijn opengesneden zoals op plaat III.23; de diepte volgt uit de vakmaat van de bogen of is gekozen.
Bij het ontwerp voor Leiden sluit rechts een dwarsvleugel aan, waarvan de gevel iets achter het snijvlak ligt."""
from i_118_musea import *

B_120 = '154L'


# ---- Hulpen ----
def rijdak(g, A, E, F, D, n, mat=LEI, over=.9, dik=.9):
    """Een dakschild met n rijen leien of pannen: A en E zijn de hoeken aan de voet (links, rechts), D en F die aan de nok; elke rij ligt over de rij eronder."""
    a, e, f, d = (np.array(p, float) for p in (A, E, F, D)); u, v = e-a, d-a; k = np.array([-(u[1]*v[2]-u[2]*v[1]), -(u[2]*v[0]-u[0]*v[2]), -(u[0]*v[1]-u[1]*v[0])]); k /= np.linalg.norm(k); k = k if k[2] < 0 else -k
    vlak3(g, [A, E, F, D], 1.6, mat)
    for i in range(n): s, t = i/n, min(1, (i+1.12)/n); vlak3(g, [tuple(p) for p in (a+(d-a)*s+k*over, e+(f-e)*s+k*over, e+(f-e)*t+k*.1, a+(d-a)*t+k*.1)], dik, mat, dik)


def vul(x0, x1, top, geb, kruin):
    """De vulling boven een boog of gewelf, van `top` tot de geboorte."""
    return box(x0, top, x1, geb).difference(poort(x0, x1, geb+1, geb, kruin))


def kast_(g, x0, x1, y0, y1, d0, d1, n=5, mat=HOUT, dwars=0):
    """Een open kast langs een zijwand: zijkanten, planken en kroon, van diepte d0 tot d1; de planken liggen in de lengte van de zaal."""
    plak(g, (x0-1, y0, x1+1, y0+2.4), d0, d1, mat); plak(g, (x0-.6, y1-2.4, x1+.6, y1), d0, d1, mat); m = max(1, round((d1-d0)/26)); w = (d1-d0-1.4)/m
    for i in range(1, n): y = y0+(y1-y0)*(i/n)**.8; plak(g, (x0+.4, y-.6, x1-.4, y+.6), d0+.3, d1-.3, mat)
    for i in range(m+1): plak(g, (x0, y0+2, x1, y1-2), d0+i*w, d0+i*w+1.4, mat)
    if dwars: plak(g, ((x0+x1)/2-.7, y0+2, (x0+x1)/2+.7, y1-2), d0+.4, d1-.4, mat)


def goot(g, x, y, s, T, b=7, h=5, mat=LOOD):
    """Een goot op de rand van een muur, s = -1 links en 1 rechts."""
    snij(g, Polygon([(x, y), (x+s*b, y-h*.6), (x+s*(b+1.6), y-h*1.4), (x+s*(b+.4), y-h*1.5), (x+s*(b-1.2), y-h*.8), (x, y-h*.5)]), T, mat, mat)


# ---- 1: het Oostenrijks museum te Weenen ----
def fig_1a(g):
    c, T, A = 318.5, 155, 103; Z = [-2, -1, 0, 1, 2]; B = 42.7

    def helft():
        # gevelmuur van de hof met de aansluitende zaal, de vloeren van de galerij en de kelders
        for v in ('161,176 161,216 145,216 145,198 143,196 143,190 136,187 134,183 145,184 145,176', Polygon([(161, 248), (161, 300), (145, 300), *cirkelboog(113, 300, 32, 0, 90, 37), (113, 258), (120, 259), (131, 254), (138, 250), (145, 248)]), (145, 346, 161, 389)): snij(g, v, T)
        zijmuur(g, 145, 161, 216, 248, T, [(-9, 9, 215, 249), (34, 52, 220, 249), (77, 95, 220, 249), (120, 138, 220, 249)]); zijmuur(g, 145, 161, 300, 346, T, [(-9, 9, 299, 347)]); zijmuur(g, 145, 161, 389, 432, T, [(-9, 9, 388, 433)])
        [zijraam(g, 153, max(0, d), d+18, 216+4*(d > 0), 248, 2, 3, 1.4, .8) for d in (-9, 34, 77, 120)]
        snij(g, box(145, 432, 165, 510).difference(box(144, 466, 160, 490)).union(vul(165, 200, 432, 459, 441)).union(box(200, 432, 217, 510)).union(vul(76, 145, 432, 452, 440)).union(box(66, 432, 76, 510)).union(box(52, 432, 66, 438)).buffer(0), T)
        zijraam(g, 152, 0, T, 466, 490, 5, 1, 1.4, .8); snij(g, '76,486 100,486 146,492 146,510 76,510', T, GROND, GROND); snij(g, (165, 493, 200, 510), T, GROND, GROND); snij(g, (54, 462, 66, 510), 20, GROND, GROND)
        plak(g, (76, 436, 165, 500), T, T+4); plak(g, (164, 440, 201, 500), T, T+4)
        for x0 in (102, 134): deur_96(g, (x0+2, 468, x0+10, 489), T-2, 2, ((0, .45), (.5, 1)), 1, NOTEN, uit=1, stijl=1.4)
        for x in (112, ): plak(g, (x-.6, 440, x+.6, 488), 60, 61.2, STAAL)
        # galerij: vloeren, gordelbogen en de zijarcade
        for y0, geb, kr in ((340, 374, 351), (246, 279, 256), (195, 219, 198)):
            snij(g, (161, y0, 214, y0+7), T); [plak(g, vul(161, 206, y0+6.6, geb, kr), max(0, d), d+7, WIT) for d in (18, 60.7, 103.4)]; snij(g, vul(161, 206, y0+6.6, geb, kr), 3)
            zijmuur(g, 206, 214, y0+6.8, geb, A, [poort(d-18, d+18, geb+2, geb, max(kr, y0+8)) for d in (0, B, 2*B)])
        for y0, geb, onder in ((340, 374, 431), (246, 279, 333)):
            for d in (B/2, 1.5*B): zuil_96(g, 210, d, onder, geb, 3.4, 5, 7, MARMER, 'romeins', 0)
        for d in (B/2, 1.5*B): plak(g, (206.4, 332, 213.6, 341), d-3.6, d+3.6, MARMER); plak(g, (206.6, 218, 213.4, 247), d-3, d+3, WIT)
        for a, e in ((0, B/2-4), (B/2+4, 1.5*B-4), (1.5*B+4, A-4)):
            n = max(3, round((e-a)/4)); langs(g, box(a, 332, e, 333.4), 208, 212, MARMER); langs(g, box(a, 339, e, 340.4), 208, 212, MARMER); [g.draai(210, 339, 1.1, [(0, 0), (2, .5), (4, -.3), (6, 0)], -(a+(i+.5)*(e-a)/n), mat=MARMER) for i in range(n)]
        plak(g, (161, 180, 214, 432), T, T+6, WIT, [(175, 405, 191, 433)]); deur_96(g, (177, 406.4, 189, 431), T, 2.4, vleugels=2, mat=NOTEN, uit=1.4, stijl=1.6); wandlijst(g, 161, 214, 278, 283, T, 'r1.4+1 o2+1 r1.6+.6'); wandlijst(g, 161, 214, 373, 378.6, T, 'r1.4+1 o2.4+1.2 r1.8+.6')
        # hoekpijler van de arcade achteraan
        plak(g, (205, 203, 214, 432), A, A+9)
        # boven: vloer om de lichtopening, ijzeren spanten, daken
        snij(g, (161, 195, 247, 203), 80); snij(g, '161,176 164,182 170,190 176,195 161,195', T); langs(g, box(0, 183, 80, 184.6), 244, 247, STAAL); langs(g, box(0, 193.6, 80, 195), 244.4, 246.6, STAAL)
        for i in range(12): d = i*80/12; w = 80/12; [ligger(g, (245.5, d, a), (245.5, d+w, e), .9, .9, STAAL) for a, e in ((185, 194), (194, 185))]; plak(g, (245, 184, 246, 194), d, d+1, STAAL)
        glasdak(g, (c, 98.6), (206, 146), 0, T+6, 11, 1, 1.4, 2.6, STAAL); dakvlak(g, (212, 148.6), (147, 180), 2, 0, T+6, LOOD); snij(g, '204,146 214,144 214,150 204,152', T+6, STAAL, STAAL); goot(g, 146, 184, -1, T+6)
        boog_ = [(212, 196), (214, 187), (219, 176), (226, 163.6), (236, 150), (247, 138.6), (259, 129), (274, 120.6), (292, 114.4), (306, 112), (c, 111.4)]; zij = [(162, 196), (166, 186), (173, 176.6), (183, 169.4), (194, 165), (206, 163)]
        for d in (.4, 50, 101, T-4):
            plak(g, LineString(boog_).buffer(1.5, cap_style=2), d, d+3, STAAL); plak(g, LineString(zij).buffer(1.5, cap_style=2), d, d+3, STAAL); balk_(g, (206, 152), (c, 103.4), 2.6, d, d+3, STAAL); balk_(g, (149, 183), (206, 155), 2.2, d, d+3, STAAL); plak(g, (161, 180.4, 206, 182.6), d+.4, d+2.6, STAAL)
            for x in (206.8, 212.6): plak(g, (x-1.2, 150, x+1.2, 195), d+.2, d+2.8, STAAL)
            for p, q in (((214, 151), (227, 161)), ((227, 161), (232, 142)), ((232, 142), (243, 142)), ((243, 142), (252, 133)), ((252, 133), (262, 127.4)), ((214, 160), (224, 166))): balk_(g, p, q, 1.6, d+.5, d+2.5, STAAL)
        # de zaal ernaast: achterwand met koof, lijsten en paneelfries, plafondlicht en lessenaarsdak
        D = 62; plak(g, (52, 262, 145, 432), D, D+5); O = [(0, 292), (3, 281), (9, 272), (18, 265.6), (30, 262.6)]; [vlak3(g, [(52, D-a, y), (145-a, D-a, y), (145-e, D-e, z), (52, D-e, z)], 2, WIT) for (a, y), (e, z) in zip(O, O[1:])]; wandlijst(g, 52, 145, 292.6, 300, D, 'r2+1.4 o3+2 r2.4+1'); wandlijst(g, 52, 145, 334.6, 340, D, 'r2+1.4 o2+1 r1.4+.8'); wandlijst(g, 52, 145, 344.6, 348, D, 'r1.4+1 r2+1')
        for a, e in ((42, 69), (77, 104), (112, 137)): g.lijst([(max(52, a), 305), (max(52, a), 332), (e, 332), (e, 305)], 'r1+.8 o1.4-.5', -D, 0 if a < 52 else 1, WIT, .5)
        for x in (73, 108, 141): plak(g, (x-2.4, 300, x+2.4, 335), D-1.4, D+1)
        plak(g, (52, 247.4, 113, 249), .4, 32, GLAS); [plak(g, (x-.5, 246.6, x+.5, 250), 0, 32, HOUT) for x in range(54, 114, 8)]; plak(g, (52, 246.8, 113, 249.6), 31, 33, HOUT); snij(g, (112, 245, 118, 262), D, HOUT, KOPS); plak(g, (52, 251, 113, 257), 0, 2.6, HOUT); plak(g, (52, 258.4, 114, 262.6), 32, D+5); plak(g, (52, 262, 120, 264), 0, 1.6, HOUT)
        for d in (0, 40): [plak(g, (x-.9, 194, x+.9, 230), d, d+2, HOUT) for x in range(57, 145, 8)]; [plak(g, (52, y-1.1, 145, y+1.1), d+.4, d+1.8, HOUT) for y in (195, 207, 218.6)]; [balk_(g, p, q, 1.8, d+1.9, d+3.2, HOUT) for p, q in (((62, 197), (112, 228)), ((62, 228), (112, 197)))]; [plak(g, (x-1.4, 193, x+1.4, 247), d-.2+.4*(d > 0), d+2.2, HOUT) for x in (62, 112)]
        rijdak(g, (52, D+5, 216), (145, D+5, 216), (145, 0, 192), (52, 0, 192), 8, LEI)
        snij(g, (52, 429.6, 145, 432.4), D, NOTEN, KOPS)
    beide(g, c, helft)
    # de arcade achteraan, vijf vakken breed, met balustrade; de vloeren daarachter en de achterwand met deuren, vensters en trap
    for y0, geb, kr, onder in ((340, 374, 351.6, 433), (246, 279, 256.6, 341)):
        plak(g, (213, y0, 424, geb), A, A+9, WIT, [poort(c+i*B-18, c+i*B+18, geb+2, geb, kr) for i in Z]); [g.boog(c+i*B, geb, 18, 'r2+.8 r1.6+.5', -A, 180, 0, geb-kr, WIT) for i in Z]; plak(g, (213, y0, 424, y0+7), A+9, T)
        [zuil_96(g, c+(i+.5)*B, A+4.5, onder if onder > 400 else 333, geb, 3.4, 5, 7, MARMER, 'romeins') for i in Z[:-1]]
    for i in Z: a, e = c+(i-.5)*B, c+(i+.5)*B; plak(g, (a+4, 331.4, e-4, 333), A+2.4, A+6.6, MARMER); plak(g, (a+4, 338.6, e-4, 340.2), A+2.4, A+6.6, MARMER); g.balusters(a+4, e-4, 9, 338.6, 333, 1., [(0, 0), (2, .5), (4, -.3), (5.6, 0)], -A-4.5, MARMER)
    for i in Z[:-1]: x = c+(i+.5)*B; plak(g, (x-4, 331, x+4, 340.4), A+.6, A+8.4, MARMER)
    plak(g, (213, 203, 424, 247), A, A+9, WIT, [(c+i*B-10, 217, c+i*B+10, 237) for i in Z])
    for i in Z: x = c+i*B; g.raam((x-10, 217, x+10, 237), 3, 2, 1.6, -A-3, HOUT, 1); g.boog(x, 233, 17.6, 'r1.6+1 r1.4+.6', -A, ry=22, mat=WIT); g.lijst([(x-10, 237), (x-10, 217), (x+10, 217), (x+10, 237)], 'r1.4+1 o1.4+.6', -A, 0, WIT, .5)
    for i in range(6): x = c+(i-2.5)*B; plak(g, (max(214, x-2), 241, min(423, x+2), 248.6), A-2, A, WIT)
    wandlijst(g, 214, 423, 236.6, 241, A, 'r1.4+1 o1.6+1.2 r1.4+.8'); wandlijst(g, 214, 423, 248.6, 252.6, A, 'r1+.8 o1.6+1 r1.4+.6'); plak(g, (214, 195, 423, 203), 80, T); wandlijst(g, 247, 390, 203, 209, 80.4, 'r1.6+.6 r1.6+1 r1.6+1 r1.2+1'); hek_97(g, 246, 391, 183, 195, 81.4, 20, STAAL, 1, 1)
    trapgat = (301, 385, 336, 433); ramen = [poort(c+i*B-10, c+i*B+10, 329, 303, 293) for i in (-1, 0, 1)]; deuren = [(265, 390, 287, 433), (350, 390, 372, 433), (227, 314, 241, 341), (396, 314, 410, 341)]
    plak(g, (213, 195, 424, 432), T, T+6, WIT, [trapgat, *ramen, *deuren])
    for x in (265, 350): deur_96(g, (x, 390, x+22, 431), T, 3, ((0, .3), (.34, .64), (.68, 1)), 2, NOTEN, uit=2, stijl=2); g.kroon(x-4, x+26, 387, 'r3+.6 o2.4+2 r1.6+1.2', -T, None, T+6)
    for x in (227, 396): deur_96(g, (x, 314, x+14, 340), T, 2.4, vleugels=2, mat=NOTEN, uit=1.4, stijl=1.6)
    for q in ramen: g.raam(q, 2, 3, 2, -T-1.4, HOUT, 1.2); g.lijst([(q.bounds[0], 329), *cirkelboog((q.bounds[0]+q.bounds[2])/2, 303, 10, 180, 0), (q.bounds[2], 329)], 'r1.2+1 o1.4+.6', -T, 0, WIT, .5)
    for i in range(14): plak(g, (trapgat[0]-2, 432-(i+1)*3.2, trapgat[2]+2, 432-i*3.2+.1), T+i*4+.4, T+i*4+5, N)
    plak(g, (trapgat[0]-2, 375, trapgat[2]+2, 433), T+58, T+61); [plak(g, (x-2, 375, x, 433), T+6, T+60) for x in (trapgat[0], trapgat[2]+2)]; plak(g, (299, 380, 338, 384.6), T+6, T+60)
    for y in (278, 373): wandlijst(g, 214, 423, y, y+5, T, 'r1.4+1 o2+1 r1.6+.6')
    # hofvloer op de volle grond, en het glazen topvlak achteraan
    snij(g, (217, 441, 420, 510), T+6, GROND, GROND); snij(g, (217, 436, 420, 441), T+6, N, BAK); plak(g, (161, 432.4, 476, 436), 0, T+60, MARMER)
    plak(g, [(206, 196), (206, 148), (c, 102), (2*c-206, 148), (2*c-206, 196)], T+2, T+2.8, GLAS); [plak(g, (x-1, 104+abs(x-c)*.42, x+1, 196), T+.4, T+3.4, STAAL) for x in (256, 297.5, 339.5, 381)]; plak(g, (208, 144, 429, 146.4), T+.8, T+3.2, STAAL)
    g.draai(c, 98, 1.6, [(0, 0), (3, -.6), (6, .6), (9, -1)], -3, mat=STAAL)


def fig_1b(g):
    c, T = 821.5, 84

    def helft():
        snij(g, box(730, 229, 744, 510), T, WIT, BAK)
        # buitenmuur met vensters, lijsten en attiek
        snij(g, '629,252 641,252 641,292 633,292 633,285 621,283 621,278 628,277 628,263 622,260 621,254 629,252', T, N); snij(g, (627, 243, 635, 252), T, N); snij(g, (625.6, 240.6, 636.4, 243.4), T, N)
        for y0, y1, O in ((292, 330, (0, 46)), (370, 420, (0, 46))): zijmuur(g, 629, 641, y0, y1, T, [(max(0, a-9), a+13+9*(a > 0), y0-1, y1+1) for a in O], N); [zijraam(g, 634, max(0, a-9), a+13+9*(a > 0), y0, y1, 2, 3, 1.6, .9) for a in O]
        snij(g, '629,330 641,330 641,370 629,370 629,345 620,342 620,338 629,336', T, N); snij(g, '629,420 641,420 641,460 626,460 626,434 629,432', T, N); zijmuur(g, 626, 641, 460, 480, T, [(0, 14, 459, 481), (44, 66, 459, 481)], N); [zijraam(g, 632, a, e, 460, 480, 2, 1, 1.4, .8) for a, e in ((0, 14), (44, 66))]; snij(g, (625, 480, 641, 510), T, N); snij(g, (610, 452, 617, 503), T, N); snij(g, (607, 448, 621, 452), T, N); snij(g, (603, 459, 610, 510), T, GROND, GROND); snij(g, (617, 503, 625, 510), T, GROND, GROND)
        # vloeren, gewelven en zoldering van de zijzalen
        snij(g, vul(641, 730, 341, 361, 348), T); snij(g, vul(641, 730, 436, 466, 442), T); plak(g, (641, 431.6, 730, 436), 0, T, NOTEN); plak(g, (641, 338.4, 730, 341), 0, T, NOTEN); snij(g, (641, 264, 730, 274), T, WIT, KOPS)
        plak(g, (641, 274, 730, 432), T, T+5, WIT, [(677, 390, 695, 433), (677, 300, 695, 341)]); plak(g, (641, 440, 730, 510), T, T+5)
        for y0, y1 in ((390, 431.4), (300, 338)): deur_96(g, (677, y0, 695, y1), T, 5, ((0, .3), (.34, .64), (.68, 1)), 2, NOTEN, uit=2, stijl=2); g.kroon(671.4, 700.6, y0-5, 'r1.6+.6 o2.6+2.4 r1.4+1.2', -T, None, T+4)
        for x in range(650, 724, 14): langs(g, [(T, 274), (T, 283), (T-3, 281), (T-7, 276), (T-7, 274)], x-1.6, x+1.6)
        wandlijst(g, 641, 730, 361, 368.6, T, 'r2+1.2 o3+2 r2.6+1'); wandlijst(g, 641, 730, 274, 277, T, 'r3+1.4'); wandlijst(g, 641, 730, 428, 431.6, T, 'r2.6+1.4 o1-.8', NOTEN); wandlijst(g, 641, 730, 335, 338.4, T, 'r2.6+1.4 o1-.8', NOTEN)
        # kap van de zijbeuk
        dakvlak(g, (729, 230.4), (636, 251), 2, 0, T+5, LOOD)
        for d in (1, T/2-2, T-5): balk_(g, (729, 235), (641, 254), 3, d, d+4); plak(g, (682, 246, 686, 264), d, d+4, HOUT); balk_(g, (684, 248), (650, 263), 2.4, d+.6, d+3.4); balk_(g, (684, 248), (720, 263), 2.4, d+.6, d+3.4)
        # middenzaal: koof, plafondlicht, glazen dak op ijzeren spanten
        snij(g, Polygon([(743, 297), *cirkelboog(775, 297, 32, 180, 90, 35.6), (775, 259), *cirkelboog(775, 297, 34.6, 90, 180, 38)]).intersection(box(743.4, 200, 900, 300)), T, WIT, MORTEL); holle(g, [(0, 292), (4, 280), (11, 270.6), (21, 264.4), (32, 261.6)], 743, 2*c-743, T); plak(g, (775, 260, c, 262), T-32, T+4)
        plak(g, (775, 260.4, c, 261.4), .3, T-32, GLAS); [plak(g, (775, 259.8, c, 262.4), d, d+1.2, HOUT) for d in range(0, 53, 13)]; snij(g, (757, 252, 791, 257.4), T, HOUT, KOPS); plak(g, (791, 252.6, c, 257), 0, 2, HOUT)
        b = [(772, 249.6), (784, 246.4), (797, 243.6), (809, 241.8), (c, 241.2)]; [balk_(g, p, q, 1, .3, T, GLAS) for p, q in zip(b, b[1:])]
        for d in (0, 27, 54, T-1.6): plak(g, LineString(b).buffer(1.1), d, d+1.6, STAAL); [plak(g, (x-.5, 242+((c-x)/50)**2*7, x+.5, 252), d+.2, d+1.2, STAAL) for x in range(778, 821, 6)]
        glasdak(g, (c, 194.4), (727, 229), 0, T+5, 7, 1, 1.4, 2.6, STAAL); snij(g, (728, 227, 745, 230), T, HOUT, KOPS)
        for d in (.6, T/2-1.5, T-4):
            balk_(g, (c, 197.6), (735, 230), 3, d, d+3, STAAL); balk_(g, (743, 228), (c, 221), 2, d, d+3, STAAL); plak(g, (788, 209, 790, 224), d+.3, d+2.7, STAAL); balk_(g, (789, 210), (c, 221), 1.8, d+.5, d+2.5, STAAL); balk_(g, (789, 223), (762, 217), 1.8, d+.5, d+2.5, STAAL); balk_(g, (762, 217), (773, 251), 2.4, d+.3, d+2.7, STAAL); balk_(g, (769, 243), (745, 286), 2, d+.5, d+2.5, STAAL); plak(g, (744, 230.4, 765, 234), d, d+3, HOUT)
        for a, e in ((752, 769), (779, 796)): g.lijst([(a, 303), (a, 330), (e, 330), (e, 303)], 'r1+1 o1.4-.6', -T, 1, NOTEN, .5)
        for x in (747, 774, 801): plak(g, (x-2, 300, x+2, 332), T-1.4, T+1)
        langs(g, [(T, 346), (T, 364), (T-3, 362), (T-9, 350), (T-14, 346)], 803.6, 808.4, WIT)
    beide(g, c, helft)
    plak(g, (c-1, 197, c+1, 222), .9, 3.3, STAAL); plak(g, (c-1, 197, c+1, 222), T-3.7, T-1.3, STAAL)
    plak(g, (743, 262, 900, 432), T, T+5, WIT, [(806, 390, 837, 433), (811, 302, 832, 334)]); wandlijst(g, 744, 899, 291, 299.6, T, 'r2+1 o3+2 r1.4+1 r2.2+1'); wandlijst(g, 744, 899, 331.6, 337, T, 'r2+1.4 o2+1.6 r1.4+.6'); wandlijst(g, 744, 899, 345, 349.6, T, 'r1.6+1 o1.6+1 r1.4+.6'); wandlijst(g, 744, 899, 428, 431.6, T, 'r2.6+1.4 o1-.8', NOTEN)
    # deuren in de achterwand: beneden recht gedekt, boven op een balkon met een rond fronton
    deur_96(g, (809, 391, 834, 431.4), T, 4, ((0, .3), (.34, .64), (.68, 1)), 2, NOTEN, uit=2, stijl=2.4); g.kroon(803, 840, 386, 'r1.6+.6 o2.6+2.4 r1.4+1.2', -T, None, T+4)
    deur_96(g, (812, 302, 831, 333), T, 5, ((0, .45), (.5, 1)), 2, NOTEN, uit=2.4, stijl=2); W = [(c+x, 286.6+(1-math.sqrt(1-(x/27)**2))*27/ .97*1.27) for x in (-21, -17, -12, -6, 0, 6, 12, 17, 21)]; g.lijst(W, 'r1.6+2 o2+2 r1.4+1', -T, 0, WIT, 1); plak(g, [*W, (c+21, 300), (c-21, 300)], T-.8, T+1); g.kroon(802, 841, 301, 'r1.6+2 o2+1.4', -T, None, T+3, WIT)
    plak(g, (799, 334, 844, 337), T-16, T, N); hek_97(g, 800, 843, 324, 334, T-15, 14, STAAL, .8)
    plak(g, (643, 319, 663, 338), T-12, T-.4, HOUT); g.kroon(642, 664, 319.4, 'r1+.8 o1.4+1 r.8+.6', -T+12, None, T-1, HOUT); [g.lijst([(x+1, 322), (x+1, 336), (x+8.4, 336), (x+8.4, 322)], 'r.8-.6', -T+12.4, 1, HOUT, .5) for x in (643.6, 653)]
    # kelders onder de middenzaal
    snij(g, box(744, 436, 899, 452).difference(unary_union([poort(744, 792, 453, 451, 441), poort(802, 844, 453, 451, 441), poort(854, 899, 453, 451, 441)])).union(box(792, 436, 802, 510)).union(box(844, 440, 854, 461)), T); plak(g, (744, 431.6, 899, 436), 0, T, NOTEN); plak(g, (744, 440, 899, 510), T, T+5); snij(g, (744, 486, 792, 510), T, GROND, GROND); snij(g, (802, 461, 899, 510), T, GROND, GROND); g.draai(777, 486, 1.6, [(0, 1), (2, 1), (3, 0), (42, 0), (45, 1.6)], -6, mat=STAAL)
    snij(g, (641, 494, 730, 510), T, GROND, GROND); plak(g, (913, 507.4, 1002, 510), 0, T, N); deur_96(g, (947, 470, 967, 507.2), T-2, 3, ((0, .3), (.34, .64), (.68, 1)), 2, HOUT, uit=1.4, stijl=2)


# ---- 2: ontwerp voor het museum te Leiden ----
def fig_2(g):
    c, T, D = 248, 134, 14

    def helft():
        # buitenmuur met hooggeplaatste vensters; vloeren met beschilderde balken
        snij(g, '127,651 143,651 143,662 131,662 131,658 127,656', T); goot(g, 129, 652, -1, T, 5, 4); V = [(0, 13), (30, 56), (73, 99), (116, T)]
        for y0, y1 in ((662, 707), (776, 818), (884, 915)): zijmuur(g, 131, 143, y0, y1, T, [(a, e, y0-1, y1+1) for a, e in V]); [zijraam(g, 137, a, e, y0, y1, 3 if e-a > 20 else 2, [2, 2, 1][(y0 > 700)+(y0 > 800)], 2, 1.2, STAAL) for a, e in V]
        for y0, y1 in ((707, 776), (818, 884), (915, 938)): snij(g, (131, y0, 143, y1), T)
        snij(g, (128.6, 872, 131, 879), T, N); snij(g, (128.6, 818, 131, 822), T, N); snij(g, (128.6, 707, 131, 711), T, N); snij(g, (126.6, 915, 131, 938), T)
        for y0 in (651.6, 761): snij(g, (143, y0, c, y0+4.6), T, HOUT, KOPS)
        for y0 in (656.4, 765.8):
            for i in range(6): x = 146+i*17.4; plak(g, (x, y0, x+13.6, y0+6), .2, T, WIT)
        for d in (0, 43, 86, T-7):
            for y0 in (656, 765.4): plak(g, (143, y0, c, y0+9.6), d, d+6, HOUT)
            for y0 in (665, 774.6): plak(g, Polygon([(143, y0), (165, y0), (163, y0+4), (157, y0+5), (154, y0+10), (149, y0+12), (146, y0+18), (143, y0+20)]).difference(Point(150, y0+6).buffer(2.6)), d+.6, d+5.4, HOUT); plak(g, (143, y0, 146, y0+27), d+.4, d+5.6, HOUT); plak(g, (142.6, y0+13.6, 148, y0+16), d, d+6, N)
        # kasten langs de buitenmuur
        for y0, y1 in ((708, 760.6), (820, 873)): kast_(g, 144, 163, y0, y1, 1, T-1, 6)
        # benedenverdieping: tongewelven op een middenmuur
        snij(g, vul(143, 244, 873, 906, 880), T, WIT, BAK); snij(g, (143, 873, c, 876), .9, BAK); snij(g, (244, 876, c, 938), T); snij(g, (131, 934, c, 938.6), T, N, BAK)
        # ijzeren kap met leien
        for d in (.4, 44, 88, T-3.4): balk_(g, (c, 535.4), (136, 652), 3.4, d, d+3, STAAL); balk_(g, (c, 540.6), (146, 647), 1.6, d+.5, d+2.5, STAAL); plak(g, (196, 595, c, 598.6), d, d+3, STAAL); plak(g, (c-1.3, 535, c, 597), d+.2, d+2.8, STAAL)
        for x, y in ((225, 555.4), (180, 602), (152, 631)): snij(g, (x-1.6, y-2, x+1.6, y+1.6), T, HOUT, KOPS)
        hout_(g, (143, 648, 150, 651.6), T)
    beide(g, c, helft); W = D+118
    rijdak(g, (127, T, 657), (127, 0, 657), (c, 0, 531), (c, T, 531), 26); rijdak(g, (369, 0, 657), (369, D+2, 657), (c, W, 531), (c, 0, 531), 26); plak(g, (131, 652, 365, 938), T, T+4, WIT); plak(g, [(131, 652), (c, 533), (365, 652)], T, T+4, WIT)
    snij(g, (c-2, 528.6, c+2, 533), T, LOOD, LOOD)
    for y0, y1, kr in ((708, 760.6, 1), (820, 873, 0)): kast_(g, 229, 267, y0, y1, 1, T-20, 3 if kr else 1, dwars=1 if kr else 0); kr or plak(g, (232, 823, 264, 870.6), 3, T-22, GLAS)
    # kleine dakkapellen met een spits dak, links op het dakvlak en in het dak van de dwarsvleugel
    def kapel(x, y, d, s):
        if s: plak(g, (x-6, y, x+6, y+18), d, d+13, HOUT); g.raam((x-4, y+3, x+4, y+16), 1, 2, 1.4, -d+.6, HOUT, 1)
        else: plak(g, (x-8, y, x+16, y+2), d, d+12, HOUT); langs(g, box(d, y, d+12, y+16), x-6, x-4, HOUT); [plak(g, [(x-4, y+2), (x+15, y+2), (x-4, y+17)], d+q, d+q+1.4, HOUT) for q in (0, 10.6)]
        P = [(x-9, d-2.6, y+1), (x+9, d-2.6, y+1), (x+9, d+15, y+1), (x-9, d+15, y+1)] if s else [(x-10, d-3, y+1), (x+8, d-3, y+1), (x+8, d+15, y+1), (x-10, d+15, y+1)]; m = (P[0][0]+P[1][0])/2; t = (m, d+6, y-14)
        for a, e in zip(P, P[1:]+P[:1]): vlak3(g, [a, e, t], 1, LEI)
        g.draai(m, y-13, 1.5, [(0, 0), (2, .6), (3.4, -.6), (8, -1.1)], -d-6, mat=LOOD)
        if not s: vlak3(g, [(m, d+6, y-8), (x+22, d+6, y-8), (x+15, d-2, y+1), (m, d-2, y+1)], .8, LEI); vlak3(g, [(m, d+6, y-8), (x+22, d+6, y-8), (x+15, d+14, y+1), (m, d+14, y+1)], .8, LEI)
    kapel(188, 575, 50, 0); kapel(156, 607, 80, 0); op = lambda y: D+(657-y)*118/126-3; kapel(394, 607, op(625), 1); kapel(447, 574, op(592), 1)
    # de dwarsvleugel: een vak van de buitengevel in baksteen met banden, vensters en sgraffito
    x1 = 477; rijdak(g, (369, D, 657), (x1, D, 657), (x1, W, 531), (c, W, 531), 26); boven = [box(381.4+i*20, 662, 398+i*20, 706) for i in range(4)]; midden = [box(386+i*17.8, 776, 401.6+i*17.8, 818) for i in range(4)]; onder = [poort(398, 419, 915, 888, 885), poort(424, 445, 915, 888, 885)]
    snij(g, box(369, 655, x1, 938).difference(unary_union([*boven, *midden, *onder, poort(381, 459, 770, 767.6), box(386, 828, 457, 872)])), D+13, BAK, BAK, D); plak(g, (369, 657, x1, 938), D+13, D+15, WIT)
    lagen = 66; h = (936-662)/lagen; weg_ = unary_union([box(378, 658, 462, 713), poort(377, 463, 778, 768), box(382, 772, 461, 884), box(394, 878, 450, 928)])
    for i in range(lagen): y = 662+i*h; [plak(g, q, D-.5, D+1, BAK) for q in delen(box(369, y+.35, x1, y+h-.35).difference(weg_)) if q.area > 2]
    for y0, y1, u in ((652, 656.4, 5), (656.4, 660.6, 3), (709, 713, 1.6), (819, 824, 1.6), (873, 876.4, 2.4), (876.4, 880, 4), (927, 938, 3)): plak(g, (369, y0, x1, y1) if y0 not in (709, 819) else (377 if y0 < 800 else 383, y0, 463 if y0 < 800 else 460, y1), D-u, D+2, N)
    for q in boven+midden:
        a, y0, e, y1 = q.bounds; m = (a+e)/2; ym = y0+18; plak(g, q.difference(unary_union([poort(a+1.4, m-1, ym-1.6, y0+7), poort(m+1, e-1.4, ym-1.6, y0+7), box(a+1.4, ym+1.6, m-1, y1-1.4), box(m+1, ym+1.6, e-1.4, y1-1.4)])), D+3, D+7, N); plak(g, q, D+7, D+8, GLAS)
    for q in onder: a, y0, e, y1 = q.bounds; plak(g, q.difference(q.buffer(-1.6)), D+4, D+8, HOUT); plak(g, q, D+8, D+9, GLAS); [plak(g, (x-.5, y0+2, x+.5, y1), D+5, D+5.8, STAAL) for x in (a+5, a+10.5, a+16)]; g.boog((a+e)/2, 888+16, 19.4, 'r3.4+1.6', -D, 124, 56, mat=N); plak(g, (a-1.6, 915, e+1.6, 922), D-1.6, D+3, N)
    g.boog(420, 767.6, 39, 'r2+1 r3+2 r2.4+1', -D+.3, mat=N, zak=6); plak(g, poort(381, 459, 770, 767.6), D+4, D+13, GEEL); prent(g, B_120, (384, 733, 456, 767), D+4, LEI, .5, .5, .8, .15, [box(384, 700, 456, 767).difference(poort(384.4, 455.6, 768, 767.6))], niveau=.42)
    plak(g, (383, 770, 461, 775.6), D-1, D+4, N); g.lijst([(388, 829), (388, 870), (455, 870), (455, 829)], 'r1.4-1.4 r1.6+.8 r1+.6', -D, 1, N, 3); plak(g, (386, 828, 457, 872), D+2.6, D+13, GEEL); prent(g, B_120, (390, 831, 453, 868), D+2.6, LEI, .5, .5, .8, .15, niveau=.42)


# ---- 3: museum te Bern ----
def fig_3(g):
    c, T = 648, 72; Y = [(616, 623.6, 672), (670, 676.6, 747), (745, 753, 828), (826, 832.6, 868)]

    def helft():
        snij(g, '545,601 559,601 559,624 550,624 550,606 547,604', T, WIT); goot(g, 549, 602, -1, T, 4, 3)
        for (_, y0, y1), h in zip(Y, (0, 0, 0, 12)): zijmuur(g, 550, 558, y0, y1+4, T, [(a, e, y0+5, y1-h) for a, e in ((0, 12), (27, 47), (62, T))]); [zijraam(g, 554, a, e, y0+5, y1-h, 2, 3, 1.4, .9) for a, e in ((0, 12), (27, 47), (62, T))]
        for y0, u in ((670, 4), (745, 2), (825, 3)): snij(g, Polygon([(550.4, y0), (550.4, y0+7), (550-u, y0+4.6), (550-u, y0)]), T, WIT)
        snij(g, '547,858 560,858 560,866 562,866 562,877 545,877 545,866 547,866', T); snij(g, '612,868 625,868 625,877 610,877 610,872 612,872', T)
        for i, (a, y0, y1) in enumerate(Y):                                    # vloeren op ijzeren balken, met een trekbalk en zuilen
            snij(g, (558, a, c, a+5), T, HOUT if i else WIT, KOPS if i else BAK); [snij(g, (x-1.2, a+5, x+1.2, y0+1), T, STAAL, STAAL) for x in range(566, 648, 12)]
            for d in (0, 34, T-5): plak(g, (558, a+5.2, c, y0), d+.3, d+4.6, HOUT)
            for d in (3, 36, T-3):
                b = y1 if i < 3 else 868; g.draai(618.4, b, 2.6, [(0, 1.6), (3, 1.6), (3.4, .4), (b-y0-6, -.3), (b-y0-5, .6), (b-y0, 2.6)], -d, mat=STAAL); plak(g, [(614, y0), (608, y0), (616, y0+8)], d-1, d+1, STAAL)
            plak(g, (558, y0, c, y1+1), T, T+4, WIT)
        snij(g, (558, 868, c, 871.6), T, N, BAK)
        # kasten tegen de achterwand; in het midden vensters
        for y0, y1, n, m in ((630, 670, 6, 5), (696, 744, 3, 1), (780, 826, 6, 6)):
            plak(g, (560, y0, 614, y1), T-9, T-.4, HOUT); g.kroon(559.4, 614.6, y0+.4, 'r1+.6 o1.4+1 r1+.6', -T+9, None, T-1, HOUT)
            for i in range(n): a, e = 561+i*52/n, 561+(i+1)*52/n; plak(g, (a+1, y0+3, e-1, y1-2), T-9.4, T-8.8, GLAS); [plak(g, (a+1, y0+3+(y1-y0-5)*k/m-.4, e-1, y0+3+(y1-y0-5)*k/m+.4), T-10, T-9.2, HOUT) for k in range(1, m)]; g.lijst([(a+1, y0+3), (a+1, y1-2), (e-1, y1-2), (e-1, y0+3)], 'r.8+.6', -T+9, 1, HOUT, .5)
        # dak met een glazen lantaarn
        dakvlak(g, (620, 584), (545, 601), 1.8, 0, T+4, LOOD)
        for d in (.4, 34, T-3.4): balk_(g, (619, 588), (556, 602), 2.4, d, d+3); plak(g, (587, 597, 589.4, 616), d, d+3, HOUT); balk_(g, (588, 599), (572, 615), 1.8, d+.4, d+2.6); balk_(g, (588, 599), (605, 615), 1.8, d+.4, d+2.6); balk_(g, (c, 586), (622, 614), 2, d+.4, d+2.6)
        for d in (.4, 34, T-3.4): plak(g, (617, 585, 621.4, 616), d, d+3, HOUT)
        hout_(g, (616, 580, 623, 585), T); glasdak(g, (621, 579), (627, 557), 0, T, 9, 1, 1.4, 2, STAAL); glasdak(g, (627, 557), (c, 551.4), 0, T, 9, 1, 1.4, 2, STAAL); hout_(g, (625, 555.4, 629, 559), T)
        plak(g, [(621, 580), (627, 557), (c, 551.4), (c, 586), (621, 585)], .3, 1, GLAS); [plak(g, (x-.7, y, x+.7, 583), 0, 1.6, STAAL) for x, y in ((630, 557), (639, 554))]; plak(g, (622, 574.6, c, 576.4), 0, 1.6, STAAL); balk_(g, (c, 586), (621, 585), 2, 0, T+1, LOOD)
        # omlijsting in de middenbeuk
        for y0, y1 in ((683, 745), (757, 826)):
            r = 19.6; g.lijst([(c-r, y1), (c-r, y0+r), *cirkelboog(c, y0+r, r, 180, 90)[1:]], 'r1.6+1 r2+.8', -T, 0, HOUT, .5)
    beide(g, c, helft); plak(g, (c-.6, 533, c+.6, 552), 1, 2.2, STAAL)
    for y0, y1 in ((683, 745), (757, 826)):
        q = poort(c-19, c+19, y1, y0+19.6); plak(g, q, T-.8, T-.2, GLAS); [plak(g, box(x-.6, y0, x+.6, y1).intersection(q), T-1.8, T-.4, HOUT) for x in (c-12, c-5.6, c+5.6, c+12)]; [plak(g, box(c-20, y-.6, c+20, y+.6).intersection(q), T-1.6, T-.3, HOUT) for y in (y0+18, y0+28, y0+38, y0+48)]
        plak(g, (640, y1-13, 656, y1-1), 26, 42, NOTEN); g.kroon(640, 656, y1-13, 'r1+.6 o1.4+1 r.8+.6', -26, None, 43, NOTEN); plak(g, [(c-7, y1-16), (c+7, y1-16), (c+1.6, y1-37), (c-1.6, y1-37)], 30, 38, N); g.kroon(c-20, c+20, y0+20, 'r1.6+1 r1+.6', -T, None, T+4, HOUT)
    plak(g, (626, 632, 670, 670), T-1, T-.3, GLAS); plak(g, (c-.8, 632, c+.8, 670), T-2, T-.4, HOUT); g.lijst([(626, 670), (626, 632), (670, 632), (670, 670)], 'r1.6+1.4 r1.8+.8', -T, 0, HOUT, .5); plak(g, (638, 661, 658, 669), 20, 40, NOTEN); g.kroon(638, 658, 661, 'r1+.8 o1.4+1 r1+.6', -20, None, 41, NOTEN); g.draai(c, 658, 8, [(0, 0), (2, 0), (3, -3), (5, -7.6)], -30, mat=N)
    q = poort(626, 670, 866, 846, 838); plak(g, q, T-1, T-.3, GLAS); [plak(g, box(x-.8, 830, x+.8, 866).intersection(q), T-2, T-.4, HOUT) for x in range(627, 671, 7)]; g.lijst([(626, 866), (626, 846), *cirkelboog(c, 866, 29.7, 137.8, 42.2), (670, 846), (670, 866)], 'r1.6+1', -T, 0, WIT, .5); g.kroon(626, 670, 851, 'r1.4+1.4', -T+1, None, T+4, HOUT)
    deur_96(g, (699, 840, 715, 866.6), T-2, 2.4, ((0, .3), (.34, .6), (.64, 1)), 1, NOTEN, uit=1.4, stijl=2)


# ---- 4: Glyptotheek te Muenchen, koepelzaal en gewelfde zaal ----
def om_as(g, c, doe, hoeken):
    """Wat `doe` in het snijvlak tekent, gedraaid om de staande as x = c (in graden, 90 = recht naar achteren)."""
    k = Bouw(); k.X = 9e3; doe(Gevel(k, g.H))
    for a in hoeken: p, q = math.cos(math.radians(a)), math.sin(math.radians(a)); g.b.d.append({'g': los_kopie(k.d), 'm': [round(v, 5) for v in (p, -q, 0, c-p*c, q, p, 0, -q*c, 0, 0, 1, 0)]})


def fig_4(g):
    c, R, RY, Y0 = 230, 86, 78, 1121; E = lambda a, r=0.: (c+(R-r)*math.cos(math.radians(a)), Y0-(RY-r)*math.sin(math.radians(a))); TOP = 69.4; boven = [E(a) for a in np.linspace(0, TOP, 15)]
    # gesneden metselwerk links en tussen de zalen, met het dak erop
    links = Polygon([(2*c-x, y) for x, y in boven]+[(199, 1044), (199, 1037), (120, 1060), (116, 1060), (110, 1062), (104, 1059), (103, 1066), (112, 1072), (116, 1072), (116, 1088), (130, 1088), (130, 1104), (116, 1104), (116, 1112), (116, 1182), (113, 1182), (113, 1188), (116, 1188), (116, 1212), (144, 1212)]).buffer(0)
    snij(g, links, 100, N, BAK, -.6); plak(g, (116, 1089, 129, 1103), 60, 100, N); recht = Polygon([*boven, (260, 1044), (260, 1027), (342, 1027), (342, 1146), (316, 1146), (316, 1121)]).buffer(0); snij(g, recht, 96, WIT, BAK, -.6)
    zijmuur(g, 316.4, 341, 1145.6, 1212, 96, [(-9, 13, 1144, 1210)], WIT)
    # halfronde zaal: wand, hoofdgestel, koepelschaal met cassetten, lantaarn
    Q = [(c+R, 1143), (c+R, 1212), (c+R+4, 1212), (c+R+4, 1118), (c+R, 1118), (c+R-1, 1127), (c+R-5, 1127), (c+R-5, 1130), (c+R-3, 1132), (c+R-3, 1136), (c+R-1.6, 1136), (c+R-1.6, 1140), (c+R-3, 1140), (c+R-3, 1143)]
    ring_96(g, c, R, Q, WIT, 36); ring_96(g, c, R, [*boven, *[E(a, -4) for a in np.linspace(TOP, 0, 15)]], WIT, 36); ring_96(g, c, R, [(c+R-2.6, 1190), (c+R-2.6, 1193), (c+R, 1193), (c+R+1, 1190)], WIT, 36); ring_96(g, c, R, [(c+R-2, 1204), (c+R-2, 1212), (c+R+1, 1212), (c+R+1, 1204)], N, 36)
    rij = [(0, 13.4), (16.4, 28.4), (31, 41.6), (44, 53.4), (55.6, 63.6)]; band = [0, *[(a+e)/2 for (_, a), (e, _) in zip(rij, rij[1:])], TOP-3]
    for i, m in enumerate(band[1:-1]): w = (rij[i+1][0]-rij[i][1])/2; ring_96(g, c, R, [E(m-w), E(m-w, 2.6), E(m+w, 2.6), E(m+w), E(m, -1)], WIT, 36)
    ring_96(g, c, R, [E(TOP-5.4), E(TOP-5.4, 2.6), E(TOP, 2.6), E(TOP, -1)], WIT, 36); n = 15
    om_as(g, c, lambda k: [k.vlak([E(a+.6, -1), E(a+.6, 2.4), E((a+e)/2, 2.4), E(e-.6, 2.4), E(e-.6, -1), E((a+e)/2, -1)], 1.9*math.cos(math.radians(a)), 1.9*math.cos(math.radians(a)), WIT, klein=.2) for a, e in rij], [180*i/n for i in range(1, n)])
    for a, e in rij:                                                              # een verhoogd vierkant midden in elke cassette
        w = R*math.cos(math.radians((a+e)/2))*math.pi/n/2-3.4; q = (e-a)*.22
        om_as(g, c, lambda k: k.vlak([E(a+q, -1), E(a+q, 1.3), E(e-q, 1.3), E(e-q, -1)], w, w, WIT, klein=.2), [180*(i+.5)/n for i in range(n)])
    ring_96(g, c, 31, [(c+30, 1026), (c+34, 1026), (c+34, 1047), (c+30, 1047)], WIT, 24)
    for a, e in ((198, 201.4), (258.6, 262)): snij(g, (a, 1021, e, 1046), 1.4, WIT)
    om_as(g, c, lambda k: [k.vlak((c+30.6, 1019, c+33.4, 1030), 1.4, 1.4, WIT), k.vlak((c+29.4, 1030, c+31, 1044), 1, 1, HOUT)], [180*i/8 for i in range(9)]); ring_96(g, c, 31, [(c+30, 1016.6), (c+35, 1016.6), (c+35, 1020), (c+30, 1020)], WIT, 24); ring_96(g, c, 31, [(c+31.6, 1019), (c+32.2, 1019), (c+32.2, 1031), (c+31.6, 1031)], GLAS, 24)
    ring_96(g, c, 32, [(c+.5, 1011), (c+36, 1018.4), (c+36, 1020), (c+.5, 1013)], LOOD, 24); om_as(g, c, lambda k: k.vlak([(c, 1013), (c+34, 1020), (c+30, 1020.4), (c, 1016)], .8, .8, HOUT), [180*i/8 for i in range(9)])
    vlak3(g, [(104, 0, 1064), (198, 0, 1036), (198, 100, 1036), (104, 100, 1064)], 1.4, LOOD, 1.5); plak(g, (261, 1025.4, 343, 1027), 0, 100, LOOD); plak(g, (116, 1072, 344, 1212), 97, 101, N, [(211, 1144, 249, 1212)])
    # deur, beelden in omlijste vakken, borstbeelden op hermen
    def deurkant(d): plak(g, (207, 1140, 253, 1212), d, d+4, WIT, [(214, 1149, 246, 1213)]); g.lijst([(214, 1212), (214, 1149), (246, 1149), (246, 1212)], 'r1.6+1 o2.4+1.4 r1.6+.8', -d, 0, MARMER, .5); g.kroon(209, 251, 1144.4, 'r1+.6 o1.6+1.4 r1+.8', -d, None, d+4, MARMER)
    deurkant(R-4.4); diep_ = lambda x, r=0: math.sqrt(max(1, (R-r)**2-(x-c)**2))
    for x, v in ((166, (158, 1151, 176, 1190)), (290, (281, 1150, 299, 1190))): d = diep_(x)-3; plak(g, (x-10, 1150, x+10, 1192), d-1, d+7, WIT); g.lijst([(x-8, 1152), (x-8, 1190), (x+8, 1190), (x+8, 1152)], 'r1.2+1.4 o1.2-.5', -d+1, 1, MARMER, .5); plak(g, (x-10, 1190, x+10, 1210), d-8, d+8, MARMER); beeld_96(g, B_120, str(x), v, d-5, hoog=4.4, cel=.6, top=2.2, dik=3)
    for x in (156, 194, 266, 304): d = diep_(x, 9)-2; herm(g, x, 1210, 38, d)
    # tweede zaal: vierkant, met een platte koepel op bogen
    e, T = 404, 63; muur = '467,994 485,994 485,1008 488,1010 488,1014 485,1016 485,1064 488,1066 488,1070 485,1074 485,1080 467,1080'; snij(g, muur, 100, N); snij(g, '449,980 452,974 485,966 485,994 467,994 462,990 458,986 450,984', 100, N); goot(g, 452, 978, -1, 100, 3, 4)
    zijmuur(g, 467, 485, 1080, 1138, 100, [(0, 11, 1080, 1139), (42, 84, 1080, 1139)], N); [zijraam(g, 478, a, b, 1080, 1138, 2, 3, 1.6, 1) for a, b in ((0, 11), (42, 84))]; snij(g, '467,1138 488,1138 488,1142 485,1146 485,1212 467,1212', 100, N)
    snij(g, Polygon([(341, 1068), *[(e+63*t, 1068-28*(1-t*t)) for t in np.linspace(-1, 1, 21)], (467, 1068), (467, 1064), *[(e+63*t, 1064-28*(1-t*t)) for t in np.linspace(1, -1, 21)], (341, 1064)]).buffer(0), .5, BAK, BAK, -.6)
    K = lambda t, r=0.: (e+63*t, 1068-28*(1-t*t)+r); ring_96(g, e, T, [*[K(t) for t in np.linspace(.02, 1, 11)], *[K(t, -4) for t in np.linspace(1, .02, 11)]], WIT, 32)
    om_as(g, e, lambda k: [k.vlak([*[K(t, -.6) for t in (.3, .5, .7, .94)], *[K(t, 1.6) for t in (.94, .7, .5, .3)]], .7, .7, WIT, klein=.2)], [180*i/12 for i in range(1, 12)]); [ring_96(g, e, T, [K(t, -1), K(t, 1.6), K(t+.04, 1.6), K(t+.04, -1)], WIT, 32) for t in (.26, .92)]; om_as(g, e, lambda k: k.knop(e+63*.62, 1050.6, 3.4, 't1.4+.8 r.6 k1.4+1', .4, WIT), [180*(i+.5)/12 for i in range(12)])
    g.knop(e, 1048, 7, 't2+1.4 r1-.6 k4+1.4', -14, WIT)
    plak(g, (341, 1068, 467, 1144), T, T+5, WIT, [poort(e-49, e+49, 1137, 1137, 1090)]); q = poort(e-49, e+49, 1137, 1137, 1090); plak(g, q, T+3, T+4, GLAS); [balk_(g, (e, 1137), (e+48*math.cos(math.radians(a)), 1137-46*math.sin(math.radians(a))), 1.6, T+1, T+3.4, HOUT) for a in (36, 90, 144)]; [g.lijst(cirkelboog(e, 1137, r, 180, 0, r*.96), 'r1.6+1', -T-1.6, 0, HOUT, 1) for r in (17, 32)]; g.lijst(cirkelboog(e, 1137, 46.4, 180, 0, 44.6), 'r3+1', -T-1.6, 0, HOUT, 1)
    g.boog(e, 1137, 50, 'r2+1 t2.4+1 r3+.6 o3+1.6 r1.6+.6', -T, 180, 0, 48, WIT); plak(g, (341, 1070, 467, 1212), T+5, T+7, WIT); g.kroon(341, 467, 1076, 'r2+1 o2.6+2 r1.4+1', -T, None, T+4, WIT, links=0, rechts=0); g.kroon(341, 467, 1145, 'r2+1 r2+.6 o2.4+2 r1.6+1', -T, None, T+4, WIT, links=0, rechts=0)
    for s in (-1, 1): g.krul(e+s*50, 1088, 8, -T, 1.2, s, 90, WIT); g.krul(e+s*56, 1100, 4, -T, 1.2, -s, 90, WIT)
    plak(g, (341, 1145, 467, 1212), T, T+5, WIT); wandlijst(g, 341, 467, 1190, 1193, T, 'r1.4+1 r1.6+1.2'); wandlijst(g, 341, 467, 1204, 1210, T, 'r4+2 o2-1.4', N); g.lijst([(355, 1152), (355, 1188), (456, 1188), (456, 1152)], 'r1.4+.8', -T, 1, MARMER, .5)
    plak(g, (396, 1148, 412, 1178), T-3, T, MARMER); g.kroon(396, 412, 1150, 'r1+.8 o1.6+1.2 r1+.6', -T+3, None, T+1, MARMER); plak(g, (394, 1175, 414, 1178), T-6, T, MARMER); beeld_96(g, B_120, 'stele', (398, 1152, 411, 1174), T-3, hoog=3, cel=.5, top=2, dik=1)
    for x, h, d in ((346, 38, T-12), (377, 34, T-8), (434, 34, T-8), (456, 40, T-12)): herm(g, x, 1210, h, d)
    snij(g, (116, 1210, 486, 1215), 100, N, BAK); [snij(g, (116-10*(i+1), 1215+i*5, 486, 1220+i*5), 100, N, BAK) for i in range(3)]


def herm(g, x, onder, h, d):
    """Een borstbeeld op een vierkante zuil; h is de hele hoogte."""
    k = h*.58; plak(g, (x-3.6, onder-2, x+3.6, onder), d-3.6, d+3.6, MARMER); plak(g, (x-2.8, onder-k, x+2.8, onder-2), d-2.8, d+2.8, MARMER); plak(g, (x-3.4, onder-k-1.4, x+3.4, onder-k), d-3.4, d+3.4, MARMER); buste_96(g, x, onder-k-1.4, h*.42, d)


# ---- 5: ontwerp voor een museum te Berlijn ----
def fig_5(g):
    c, T = 653.5, 86; V = [(0, 11), (30, 56), (75, T)]

    def helft():
        b = [(553, 1021), (562, 1008), (573, 996), (586, 985.6), (600, 977)]; w = [(562, 1022), (569, 1012), (579, 1001), (591, 991), (604, 983)]
        snij(g, Polygon([*b, *w[::-1]]), T, LOOD, HOUT); snij(g, Polygon([(597, 983), (597, 964), (602, 961.6), (c, 950), (c, 962), (636, 964), (618, 969), (606, 975)]), T, LOOD, KOPS); kr = [(604, 983), (620, 975.6), (636, 971), (c, 969.4)]
        [balk_(g, p, q, 1.4, .3, T, WIT) for p, q in zip([(562, 1022), *w[1:], *kr[1:]], [*w[1:], *kr[1:]])]; snij(g, '597,972 597,978 592,975 590,962 592,962 594,970', T, LOOD, LOOD)
        for d in (.4, 28, 56, T-3): plak(g, (561, 1021, c, 1023), d, d+2, STAAL)
        # buitenmuur, vloeren op ijzeren balken, kasten, zuilen
        snij(g, '559,1024 559,1096 550,1096 550,1072 547,1071 547,1068 550,1066 550,1042 541,1040 535,1035 536,1032 545,1031 550,1026 553,1021 561,1021', T, WIT); goot(g, 548, 1031, -1, T, 7, 4)
        for y0, y1, y2 in ((1096, 1147, 1212), (1212, 1262, 1330)): zijmuur(g, 548, 558, y0, y1, T, [(a, e, y0-1, y1+1) for a, e in V]); [zijraam(g, 554, a, e, y0, y1, 2, 2, 1.8, 1) for a, e in V]; snij(g, (548, y1, 559, y2), T); snij(g, Polygon([(548, y1), (545, y1), (545, y1+4), (548, y1+6)]), T, N); snij(g, Polygon([(548, y2-16), (540, y2-13), (539, y2-10), (546, y2-6), (548, y2-6)]), T, N)
        zijmuur(g, 543, 558, 1330, 1350, T, [(a, e, 1329, 1351) for a, e in V]); [zijraam(g, 551, a, e, 1330, 1350, 2, 1, 1.6, 1) for a, e in V]; snij(g, '558,1350 558,1396 537,1396 537,1384 540,1382 540,1356 543,1350', T); snij(g, (520, 1358, 540, 1362), T, GROND, GROND); snij(g, (520, 1362, 537, 1396), T, GROND, GROND)
        for y in (1084, 1200.6, 1319):
            snij(g, (559, y, c, y+3.4), T, HOUT, KOPS); plak(g, (559, y+8.6, c, y+10), .5, T, WIT); [snij(g, v, T, STAAL, STAAL) for x in range(566, 654, 15) for v in ((x-.7, y+3.4, x+.7, y+8.8), (x-2.4, y+3.4, x+2.4, y+4.4))]
            [snij(g, (max(559, x+.9), y+4.6, min(c, x+14), y+8.4), .9, WIT, MORTEL) for x in range(551, 654, 15)]
        for y0, y1, x0 in ((1033, 1083, 558), (1151, 1200, 558), (1268, 1318.6, 558)): kast_(g, x0+1, x0+13, y0, y1, 1, T-1, 6)
        snij(g, vul(562, 637, 1328.4, 1341, 1334), T)
        snij(g, (558, 1341, 562, 1396), T); snij(g, (637, 1334, c, 1390), T); snij(g, (634, 1390, c, 1396), T); snij(g, (558, 1390, 637, 1394), T, N, BAK)
        L = [((562, 1022), (731, 1083)), ((597, 984), (732, 1083)), ((562, 1102), (c, 1153)), ((c, 1153), (575, 1200)), ((560, 1218), (c, 1270)), ((c, 1270), (574, 1318)), ((c-10, 1032), (574, 1084))]; straal_licht(g, L, -.8)
        plak(g, (558, 1096, c, 1394), T, T+4); plak(g, Polygon([(558, 1096), (558, 1024), *w, *kr[1:], (c, 1096)]), T, T+4)
    beide(g, c, helft)
    for d in (.6, 28.2, 56.2, T-2.8): plak(g, (c-.7, 970, c+.7, 1022), d, d+1.4, STAAL)
    for y0, y1, x in ((1033, 1083, 11.4), (1151, 1200, 11), (1268, 1318.6, 12.4)): kast_(g, c-x, c+x, y0, y1, 9, T-9, 6, dwars=1)
    for y0, y1, k in ((1094, 1200, 1140), (1210.6, 1319, 1257)):
        for d in (3.4, T/2, T-3.4): h = y1-y0; g.draai(c, y1, 2.4, [(0, 1.6), (3, 1.6), (4, 0), (y1-k-3, -.2), (y1-k-1, 1.2), (y1-k+1, 1.2), (y1-k+3, -.4), (h-9, -.7), (h-8, .8), (h-6, .4), (h-2, 3), (h, 3)], -d, mat=STAAL); snij(g, (c-7, y0, c+7, y0+1.6), 4, STAAL, STAAL, d-2)


# ---- 6 en 7: gevels met hooggeplaatste vensters ----
def bossage(g, vak, h, gaten, uit=0., voeg=1., mat=N, d=24):
    """Vlakke lagen natuursteen met doorgaande liggende voegen."""
    x0, y0, x1, y1 = vak; weg = unary_union([g.vorm(q) for q in gaten]) if gaten else Polygon(); n = max(1, round((y1-y0)/h)); k = (y1-y0)/n
    for i in range(n): [g.vlak(q, uit, 3, mat, klein=1) for q in delen(box(x0, y0+i*k+voeg/2, x1, y0+(i+1)*k-voeg/2).difference(weg))]
    [g.vlak(q, uit-1, d, mat, klein=1) for q in delen(box(*vak).difference(weg))]


def venster_120(g, c, r, geb, onder, stijlen, u=-13, ry=None):
    q = poort(c-r, c+r, onder, geb, geb-(ry or r)); g.vlak(q, u, 6-u, HOUT, [q.buffer(-2.4, join_style=2)]); g.vlak(q.buffer(-2), u-3.4, 4.6-u, GLAS)
    for x in stijlen: g.vlak(box(x-1.9, 0, x+1.9, 9e3).intersection(q.buffer(-1)), u+1.4, 4-u, HOUT); g.vlak(box(x-.6, 0, x+.6, 9e3).intersection(q.buffer(-1)), u+2.4, 0-u, HOUT)
    return q


def fig_6(g):
    c, x0, x1 = 887.6, 817, 958; q = poort(850.6, 924.6, 712, 677, 640); g.vlak((x0, 620, x1, 803), 0, 26, N, [q, (850.6, 711, 924.6, 756)]); venster_120(g, c, 37, 677, 712, (874.6, 899.6), ry=37)
    # omlijsting met archivolt en ronde knoppen
    g.lijst([(850.6, 756), (850.6, 677), *cirkelboog(c, 677, 37, 180, 0)[1:-1], (924.6, 677), (924.6, 756)], 'r1.6+1.6 o2+1.4 r8+.4 r1.4+.8 r1.4+.8', 0, 0, N, 3)
    for x, y in ((843, 673), (856, 642), (c, 630), (919, 642), (932, 673), (843, 707), (932, 707), (843, 741), (932, 741)): g.knop(x, y, 3.6, 't1.4+1.2 r.8-.4 k1.4+1.4', 3.4, GRIJSMARMER)
    for x in (847.4, 927.6): g.knop(x, 631.6, 6.6, 't1.8+1.4 r1.8-.6 k2+1.6', .2, GRIJSMARMER)
    g.kroon(850.6, 924.6, 718, 'r1.4+1 o2+2 r1.8+.8', -6, None, 14); g.vlak((850.6, 718, 924.6, 756), -5, 26, N); beeldwerk(g.b, g.H, B_120, (853, 719, 923, 754), -5, 4.4, .55, 110, 2.4, N)
    g.draai(c, 712, 4, [(0, 0), (2, 1), (5, -2.4), (6, -1), (10, 0), (14, -2), (18, -3.8)], 0, mat=N)
    # voetstuk, pilasters met groeven, hoofdgestel
    g.kroon(x0, x1, 763, 'r2+1 o2.4+1.6 r2.4+1', 0, None, 20, links=0, rechts=0); g.lijst([(853, 765), (853, 787), (922, 787), (922, 765)], 'r1.4+1 o1.6-.6', 0, 1, N, 2); [g.knop(x, 775.6, r, k, .2, m) for x, r, k, m in ((864, 5, 't1.6+1.2 r1.4-.6 k1.6+1', GRIJSMARMER), (c, 7, 't1.6+1.2 r1.2-.8 t2+1 k2+1.4', N), (910, 5, 't1.6+1.2 r1.4-.6 k1.6+1', GRIJSMARMER))]
    g.vlak((x0, 790, x1, 804), 3, 20, N)
    for x in (831.4, 944.6):
        g.vlak((x-13, 763, x+13, 790), 5, 20, N); g.lijst([(x-9.6, 765), (x-9.6, 787.6), (x+9.6, 787.6), (x+9.6, 765)], 'r1+.8 o1.4-.5', 5, 1, N, 2); g.kroon(x-13, x+13, 763, 'r2+1 o2.4+1.6 r2.4+1', 5, None, 20); g.kroon(x-13, x+13, 804, 'r7+3 o4-2 r3-1', 5, None, 20)
        g.pilaster(x-8, x+8, 756, 621, 5, 'r3+2.4 t2.6+1.2 r1-.8 t2+.8 r1-1.2', '', 6, 20, N); g.vlak((x-8, 621, x+8, 629), 5, 20, N); g.vlak((x-11, 621, x+11, 624), 8, 20, N); [g.krul(x+s*8.4, 627.6, 4.2, 5.2, 2.4, s, 90, N) for s in (-1, 1)]; g.vlak((x-6, 624, x+6, 626.6), 6.6, 20, N)
        g.vlak((x-5, 563, x+5, 581), 8, 18, N); g.lijst([(x-3, 567), (x-3, 577), (x+3, 577), (x+3, 567)], 'r1+.8', 8, 1, N, 2); g.kroon(x-5, x+5, 588, 'r4+3 o3-2 r1-.6', 8, None, 18); g.kroon(x-6, x+6, 563, 'r1.4+1 o1.6+1.4 r1+.6', 8, None, 18); g.draai(x, 558.6, 5.4, [(0, 0), (2, 0), (3, -3), (5, -3.4), (6, -1), (8, -1.4), (9, -3.6), (13, -3), (17, -2.6), (20, -3.8), (21, -2.6), (23, -2.2), (26, -3.6), (28.6, -5.2)], 2, mat=N)
    g.kroon(x0, x1, 621, 'r4 r4+.8 r4+.8 o2+1.4 r1+.6', 6, None, 20, links=0, rechts=0); g.vlak((x0, 596, x1, 606), 5, 20, N); g.tanden(x0+1, x1-1, 599, 603.6, 30, 5, 3, .55); g.kroon(x0, x1, 598, 'r1.4+1 o2+1.6 r4+5 r1+.8 o2.6+2 r1.4+.8', 5, None, 20, links=0, rechts=0); g.vlak((x0, 578, x1, 588), 4, 20, N); g.kroon(x0, x1, 580.6, 'r2+1 o1.6-.6', 4, None, 20, links=0, rechts=0)
    g.kroon(x0, x1, 564, 'r1.2+1 r1.4+1 r1.2+.6', 4, None, 12, links=0, rechts=0); g.balusters(840, 936, 17, 578, 564, 2.2, None, 1); g.vlak((x0, 576.8, x1, 579), 4, 12, N)


def fig_7a(g):
    c, x0, x1 = 886.4, 818, 954; q = poort(853, 920, 978, 942, 908.6); d_ = [poort(847, 926, 942, 942, 895)]; bossage(g, (x0, 890, x1, 1022), 8.7, [q, *d_, (850, 978, 923, 1020)]); venster_120(g, c, 33.4, 942, 978, (876, 897), ry=33.4)
    g.boogstenen(c, 942, 34, 41, 13, 1.4, voeg=.9, diep=24); g.boog(c, 942, 41, 'r2.6+3 r1.8+.8', 0, mat=N, zak=24); g.lijst([(853, 978), (853, 942), *cirkelboog(c, 942, 33.4, 180, 0)[1:-1], (920, 942), (920, 978)], 'r1.4-1 r1+.4', -2, 0, N, 20)
    g.vlak([(c-6.6, 891), (c+6.6, 891), (c+4, 907), (c-4, 907)], 6, 20, N); [g.vlak((c+s-.8, 893, c+s+.8, 905), 7, 0, N) for s in (-2.6, 0, 2.6)]
    for a, e in ((840, 853), (920, 933)): g.kroon(a, e, 956, 'r2+1 r5 r2+.8 o3+1.8 r2.4+1', 1, None, 20)
    # borstwering met reliëf
    g.vlak((850, 978, 923, 1021), -1, 24, N); g.kroon(850, 923, 990, 'r2+.8 r3 o2.4+1.6 r2.6+1.4', -1, None, 20); g.lijst([(852.6, 994), (852.6, 1019), (920.4, 1019), (920.4, 994)], 'r1.4+1.2 o1-.4', -1, 1, N, 2); g.vlak((853, 994, 920, 1019), -.6, 10, N); beeldwerk(g.b, g.H, B_120, (854, 995, 919, 1018), -.6, 4, .55, 110, 2.2, N)
    for x in (832, 939.6):
        g.vlak((x-7.4, 890, x+7.4, 1034), 4, 20, N); [g.vlak((x-7.4, y, x+7.4, y+7.6), 5, 0, N) for y in np.arange(909, 1015, 8.7).tolist()]; g.kapiteel('korinthisch', x, 908, 890, 7.2, 2); g.kroon(x-7.4, x+7.4, 1040, 'r5+3.4 o3-1 t3+.8 r1.4-1.6 r2-.6', 5, None, 20)
    for a, e in ((843, 850), (923, 930)): g.kroon(a-1, e+3, 1040, 'r5+2.4 o3-1 t3+.6 r1.4-1.2', 1, None, 20)
    g.vlak((x0, 1022, x1, 1040), 0, 20, N); [g.kroon(x0, x1, y, l, u, None, 20, links=0, rechts=0) for y, l, u in ((1052, 'r5 r2.4+1 o3+1.6 r1.6+.8', 6), (1066, 'r2+3 r1.6-1 o2.4-1.4 r8-.6', 6), (890, 'r4 r3+.8 r3+.8', 6), (880, 'r12', 5), (868, 'r1.4+1 o3+2 r1.6+1 r4+4 r2+1 o2.6+1.4 r1.4+.6', 5), (852, 'r6', 4), (846, 'r1.4+1 o2+1.4 r2+.6', 4))]
    [g.kroon(x-7.4, x+7.4, 852, 'r6+2 o3-1.4 r5-.6', 5, None, 20) for x in (832, 939.6)]


def fig_7b(g):
    c, x0, x1 = 884, 777, 991; q = poort(838, 930, 1314, 1268, 1213); boogvak = poort(819, 949, 1268, 1268, 1196); gat = [q, boogvak]
    bossage(g, (x0, 1181, x1, 1380), 11.6, gat, 0, 1.2); venster_120(g, c, 46, 1268, 1314, (863, 906), ry=55)
    g.boogstenen(c, 1268, 47, 53, 17, 1, voeg=1, ry=55.6/47, diep=24); g.boog(c, 1268, 53, 'r1.6+2 r1.6+.6', 0, ry=61, mat=N, zak=24); g.boogstenen(c, 1268, 56.4, 61.6, 17, 2, voeg=1, ry=64.6/56.4, diep=24); g.boog(c, 1268, 61.6, 'r1.8+3.4 r1.8+1', 0, ry=69, mat=N, zak=24)
    g.lijst([(838, 1290), (838, 1268), *cirkelboog(c, 1268, 46, 180, 0, 55)[1:-1], (930, 1268), (930, 1290)], 'r1.6-1 r1+.4', -2, 0, N, 20)
    g.vlak([(c-9, 1182), (c+9, 1182), (c+5, 1209), (c-5, 1209)], 7, 20, N); g.kroon(c-9, c+9, 1185, 'r1.6+1 o1.6+1 r1+.6', 7, None, 20); [g.vlak((c+s-1, 1186, c+s+1, 1207), 8.2, 0, N) for s in (-3.6, 0, 3.6)]
    # wigvormige voegen boven de boog
    [balk_(g, (c+s*a, 1182), (c+s*b, 1197+abs(b)*.09), 1.1, -.3, 1.4, MORTEL) for s in (-1, 1) for a, b in ((32, 23), (19, 14))]
    for a, e in ((813, 837), (931, 955)):
        g.kroon(a, e, 1277, 'r3+1 r2 o2.4+1.6 r1.8+1', 2, None, 20); m = (a+e)/2+(1 if a < c else -1); g.vlak((m-6.6, 1297, m+6.6, 1372), 3, 20, N); g.kroon(m-6.6, m+6.6, 1297, 'r1.4+1 r3-.4 o3+2 r1.6+1 r2+.6', 3, None, 20); g.kroon(m-6.6, m+6.6, 1381, 'r4+3 t3+.8 r1-1.6 o2.4-1', 3, None, 20); [g.vlak((m-6.6, y, m+6.6, y+10.4), 3.8, 0, N) for y in np.arange(1298.6, 1368, 11.6).tolist()]
    for x in (802, 966):
        g.vlak((x-10, 1181, x+10, 1366), 7, 20, N); [g.vlak((x-10, y, x+10, y+10.4), 7.8, 0, N) for y in np.arange(1205, 1355, 11.6).tolist()]; g.kapiteel('korinthisch', x, 1204, 1181, 9.6, 5); g.kroon(x-10, x+10, 1381, 'r5+4 t4+1 r1.2-1.6 o2-.6 t2.4+.6 r1-1.4', 7, None, 20)
    # borstwering: fronton met krans en een sarcofaag eronder
    g.vlak((838, 1288, 930, 1314), -4, 24, N); g.kroon(838, 930, 1314, 'r2+1 o2+1.4 r1.4+1', -4, None, 20, links=0, rechts=0); g.geveltop(844, 924, 1308, 1293.6, 'r1.4+1 o1.4+1.2', 'r1+.6 o1.6+1.6 r1+.4', -3, -4.4, diep=14); g.knop(c, 1284, 7.4, 't3+3 r1.8-1.6 k2+1.4', -2, N); [g.krul(c+s*12, 1287.6, 4.6, -4, 2.6, s, 90, N) for s in (-1, 1)]; [g.krul(c+s*36, 1288, 4.6, -4, 2.6, -s, 90, N) for s in (-1, 1)]
    g.vlak((853, 1314, 915, 1330), 3, 20, N); g.lijst([(856, 1316.4), (856, 1328), (912, 1328), (912, 1316.4)], 'r1+.8 o1.4-.6', 3, 1, N, 2); beeldwerk(g.b, g.H, B_120, (858, 1317.6, 910, 1327), 3, 2.6, .5, 110, 1.8, N); g.kroon(851, 917, 1334.6, 'r1.6-1.4 o3+1.4', 5, None, 20); g.kroon(853, 915, 1316, 'r1+.6 o1.4+1 r.8+.5', 3, None, 20); [g.vlak((x-6.6, 1334.6, x+6.6, 1339), 2.6, 20, N, [(x-4.6, 1336, x+4.6, 1340)]) for x in (863, 884, 905)]
    # voet met lagen, banden en diamantkoppen
    for y0, y1, u in ((1381, 1390, 2), (1390, 1400, 3), (1401, 1409, 3), (1410, 1418, 3), (1419, 1428, 4)): g.vlak((x0, y0+.5, x1, y1-.5), u, 20, N)
    g.vlak((x0, 1380, x1, 1430), 1.6, 22, N); g.kroon(x0, x1, 1440, 'r3+1 o3+2 r2+1 r2.4+1', 4, None, 20, links=0, rechts=0); g.vlak((x0, 1440, x1, 1470), 4, 22, N); g.kroon(x0, x1, 1469, 'r5+5 o3.4-1.6 r1.6-.6 o3-1.6 r2-.8', 4, None, 20, links=0, rechts=0)
    for x in (802, 966): g.vlak([(x-13, 1381), (x+13, 1381), (x+13, 1412), (x+16, 1424), (x+16, 1431), (x-16, 1431), (x-16, 1424), (x-13, 1412)], 8, 20, N); g.kroon(x-13, x+13, 1391, 'r2+.8 o3+1.6 r2+.8', 8, None, 20); g.kroon(x-16, x+16, 1440, 'r3+1 o3+2 r2+1 r2.4+1', 8, None, 20); g.vlak([(x-18, 1440), (x+18, 1440), (x+22, 1456), (x-22, 1456)], 8, 20, N); g.kroon(x-22, x+22, 1469, 'r5+3 o3.4-1 r1.6-.6 o3-1', 8, None, 20)
    for a, e, u in ((786, 819, 8), (950, 983, 8), (826, 851, 4), (855, 881, 4), (886, 911, 4), (915, 941, 4)): diamant(g, a, 1441.6, e, 1451.4, u, 3)
    [g.kroon(x0, x1, y, l, u, None, 20, links=0, rechts=0) for y, l, u in ((1181, 'r4 r4+1 r4+1 r1.6+1', 8), (1166, 'r14', 7), (1152, 'r1.4+1 o2+1.4 r6+.6 r1.4+1 o2+2 r3+5 r1.6+1 o2.4+2 r1.4+.6', 7), (1130, 'r5', 6), (1125, 'r1.4+1 o2+1 r1.6+.6', 6))]; g.tanden(x0+1, x1-1, 1143.4, 1147.6, 26, 9.6, 2.6, .7)
    g.vlak((x0, 1091, x1, 1121), 3, 22, N); [g.lijst([(948-k, 1091), (948-k, 1114-k*.95), (820+k, 1114-k*.95), (820+k, 1091)], 'r1.6+1.6 r1.2-.7', 3, 0, N, 3) for k in (0, 4.4, 8.8)]
    for x in (802, 966): g.vlak((x-7, 1091, x+7, 1116), 6, 20, N); g.kroon(x-7, x+7, 1120.4, 'r2.6+2 t2+.8 r1-1.4', 6, None, 20)


def diamant(g, x0, y0, x1, y1, uit, h, mat=N):
    """Een diamantkop met vier facetten op een vlak."""
    m = (y1-y0)/2; ym = (y0+y1)/2; u = -uit; g.vlak((x0-1, y0-1, x1+1, y1+1), uit+.4, 2, mat)
    for P in ([(x0, u, y0), (x1, u, y0), (x1-m, u-h, ym), (x0+m, u-h, ym)], [(x0, u, y1), (x1, u, y1), (x1-m, u-h, ym), (x0+m, u-h, ym)], [(x0, u, y0), (x0, u, y1), (x0+m, u-h, ym)], [(x1, u, y0), (x1, u, y1), (x1-m, u-h, ym)]): vlak3(g, P, 1.2, mat)


@blad(B_120, 'Musea', (-24, 12), 1535)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1a, fig_1b, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7a, fig_7b): f(g)
