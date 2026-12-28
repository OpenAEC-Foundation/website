"""Gugel, plaat IV.38: schuilplaats en kiosk. De open schuilplaats met de plattegrond en de twee opstanden, en de achthoekige kiosk met de plattegrond en twee stukken op grotere maat.

De schuilplaats staat in de maten van fig. 2 (x langs het front) en fig. 3 (diepte); diepte 0 is het hart van de voorstijl. De kiosk is getekend op de maat
van fig. 6, om de as x = 0, en staat in fig. 4 verkleind.
"""
from i_156_veranda import *
from i_47_torendaken import leidak, romp as lichaam, vloer_47
from i_167_open_verandas import voor_achter
from i_177_schuttingen import planken
from i_178_hekken_en_poorten import bol_178

B_176 = '210L'
XE, ZR, RUG = 166., 696., 219.                                              # hart van de kopwand (fig. 2), nok en voorstijl (fig. 3), diepte van de achterwand
YL, YR = (lambda x: 115+.498*(ZR-x)), (lambda x: 115+.473*(x-ZR))           # de bovenlijn van het dak in fig. 3, links en rechts van de nok
ZIJ, ACHTER = [0, 1, 0, XE, 1, 0, 0, -ZR, 0, 0, 1, 0], [1, 0, 0, 0, 0, 1, 0, RUG, 0, 0, 1, 0]


# ---- De schuilplaats ----
def spil(y0, y1, r=5.4):
    """Het silhouet van een gedraaid spijltje van y0 tot y1."""
    return [(r*a, y0+(y1-y0)*t) for a, t in ((.92, 0), (.92, .03), (.55, .06), (.55, .1), (1, .28), (.85, .4), (.55, .44), (.92, .47), (.92, .52), (.55, .55), (.92, .62), (1, .7), (.62, .84), (.55, .92), (.92, .95), (.92, 1))]


def paal(q, y0, naar):
    """Een stijl om (0, 0) met twee blokken, knoppen, een klosje en een steunbeer aan elke kant uit `naar` (hoeken: 0 links, 90 voor, -90 achter)."""
    kantstijl(q, 0, 26, [(y0, 0), (y0+10, 0), (y0+14, 4), (328, 4), (332, 0), (342.9, 0)]); blokring(q, 0, 26, [(.3, 343), (1.6, 344), (1.6, 370), (.3, 371)]); kantstijl(q, 0, 26, [(371.1, 0), (424, 0), (428, 3.4), (712, 3.4), (716, 0), (741.9, 0)])
    omring(q, 0, 26, 0, [(.05, 379), (1.4, 380), (1.4, 391), (.05, 392)], HOUT); blokring(q, 0, 26, [(.3, 742), (1.8, 743), (1.8, 766), (.3, 767)]); kantstijl(q, 0, 26, [(767.1, 0), (784, 0), (788, 3.4), (842, 3.4), (846, 0), (979.9, 0)])
    om_54(q, 0, 0, (0, 90, 180, 270), lambda p: hout_150(p, box(-4, 430, 4, 710), 13.05, 14.4))
    om_54(q, 0, 0, [h-90 for h in naar], lambda p: (p.knop(0, 357, 10.5, [(0, 0), (0, 6), (2, 7.4), (5.5, 16), (10.5, 17.6)], 14.6, HOUT, .5), p.knop(0, 755, 9.4, [(0, 0), (.6, 1.6), (2, 2.4), (5, 4.4), (9.4, 5)], 14.8, HOUT, .5)))
    beer = Polygon([(-13.05, 880), (-18, 884), (-22, 898), (-28, 900), (-28, 925), (-30, 940), (-36, 950), (-41, 952), (-44, 958), (-51, 966), (-53, 979.9), (-13.05, 979.9)]); klos = Polygon([(-13.05, 371.4), (-23, 374), (-21, 380), (-18, 386), (-14.5, 392), (-13.05, 392)])
    om_54(q, 0, 0, naar, lambda p: (hout_150(p, beer, -6.5, 6.5), hout_150(p, klos, -5, 5)))


def spant(q):
    """Het bovenstuk van de kopwand: het zaagwerk onder het dak met de spijltjes, de schoor onder het voorste overstek en het korbeel achter."""
    gaten = unary_union([Polygon([(687, 141), (696, 136.2), (705, 141), (705, 170.9), (687, 170.9)]), Polygon([(479, 249.2), (497, 240.2), (497, 270), (479, 270)]), box(904.9, 230, 927.1, 274)]).buffer(.05, join_style=2)
    boog = lambda a, e, y: unary_union([rondje((a+e)/2, y+(e-a)/2, (e-a)/2, 10), box(a, y+(e-a)/2, e, 345)]); L = lambda x: 262+.4153*(x-500)
    rechts = Polygon([(709.05, YR(709.05)+12.3), (927, YR(927)+12.3), (927, 345), (709.05, 345)]).difference(unary_union([boog(*b) for b in ((714, 751, 195), (761, 800, 219), (810, 849, 241), (860, 897, 265))]+[box(a-.2, y, e+.2, 346) for a, e, y in ((709, 714, 215), (751, 761, 240), (800, 810, 262), (849, 860, 285), (897, 928, 305))]))
    links = Polygon([(682.95, YL(682.95)+12.3), (460, YL(460)+12.3), (470, 254), (500, 261.9), (682.95, L(682.95)-.1)]).buffer(0).difference(unary_union([boog(*b) for b in ((640, 678, 195), (591, 629, 219), (540, 581, 242))]+[box(a-.2, y, e+.2, 346) for a, e, y in ((678, 683.2, 215), (629, 640, 240), (581, 591, 262))]))
    for v in (rechts, links): hout_150(q, v.difference(gaten), -4, 4, klein=4)
    for x, y0, y1, r in ((714.6, 215.1, 332.9, 5), (756, 240.1, 332.9, 5.6), (805, 262.1, 332.9, 5.6), (854.5, 285.1, 332.9, 5.6), (896.6, 305.1, 332.9, 5), (677.4, 215.1, L(677.4), 5), (634.5, 240.1, L(634.5), 5.6), (586, 262.1, L(586), 5.6)): gedraaid(q, x, 0, spil(y0, y1, r), mat=HOUT)
    schoor = Polygon([(682.95, 338), (500, 262), (480, 252), (424, YL(424)+28.1), (432, 283), (452, 283), (464, 287), (487, 288), (500, 290), (515, 298), (530, 308), (540, 313), (556, 312.4), (568, 316), (573, 324), (590, 328), (606, 326), (622, 330), (640, 342), (655, 356), (663, 368), (668, 378), (676, 386), (678, 396), (675, 406), (671, 412), (673, 420), (682.95, 422)]).buffer(0)
    schoor = unary_union([schoor, rondje(441, 288, 7), rondje(474, 293, 8), rondje(578, 335, 8.6)]).difference(gaten); hout_150(q, schoor, -6, 6, heel=1); blad_ = Polygon(krom([(611, 334), (620, 333), (640, 342), (653, 354), (664, 372), (656, 366), (644, 357), (628, 352), (616, 347), (611, 341)])).buffer(0); voor_achter(q, lambda p: hout_150(p, blad_.intersection(schoor.buffer(-.4)), 6.05, 7.6, heel=1))
    achter = Polygon([(927.05, 262), (1012, YR(1012)+28.1), (1002, 297), (988, 300), (979, 303), (979, 312), (970, 320), (957, 325), (948, 328), (940, 338), (935, 352), (927.05, 354)]).buffer(0); hout_150(q, unary_union([achter, rondje(995, 303, 7), rondje(964, 333, 7.6)]).difference(Polygon([(938, 288), (962, 300), (956, 309), (944, 309), (938, 300)])).difference(gaten), -5, 5)


def krom(P, n=6):
    """Een vloeiende gesloten lijn door de punten P."""
    m = len(P); uit = []
    for i in range(m):
        a, b, c, d = (P[(i+j) % m] for j in (-1, 0, 1, 2)); uit += [tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(3*b[k]-a[k]-3*c[k]+d[k])*t**3) for k in (0, 1)) for t in (j/n for j in range(n))]
    return uit


def zijwand(q):
    """De kopwand tussen voorstijl en achterstijl, in de maten van fig. 3."""
    a, e = 709.05, 900.95; spant(q); S = [756, 805, 854.5]
    stang(q, a, e, dubbel([(5, 338), (7.4, 339), (7.4, 343), (5.6, 345), (5.6, 350), (3.4, 353), (3.4, 357), (5.6, 359), (5.6, 366), (4, 367), (4, 369.6), (6, 370.4), (6, 373.9)])); voor_achter(q, lambda p: [hout_150(p, box(x, 333, min(x+7.6, e), 337.95), .05, 5) for x in (a+11.2*i for i in range(18)) if x < e-2])
    vak = box(a, 374, e, 726.9); d = lambda k: unary_union([box(717-k, 440, 893+k, 727), box(717-k, 378-k, 893+k, 441).intersection(unary_union([rondje(777, 438, 60+k, 16), rondje(833, 438, 60+k, 16), box(777, 0, 833, 500)]))]); hout_150(q, vak.difference(d(0)), -4, 4)
    voor_achter(q, lambda p: (hout_150(p, d(5).difference(d(1.6)).intersection(box(a+2.4, 376.4, e-2.4, 726.9)), 4.05, 6), hout_150(p, Polygon(spie([(792, 374.6), (794, 382), (800, 384), (805, 390)], 805)), 4.05, 7.6)))
    stang(q, a, e, dubbel([(5, 727), (7, 728), (7, 731), (5, 732.4), (5, 742), (7.6, 743.4), (7.6, 751), (5, 752.4), (5, 757), (6.4, 758), (6.4, 762), (4, 767)]))
    hout_150(q, box(a, 767.05, e, 854.9), -1, 1); V = [(a+6, 750), (762, 799), (811, 848.5), (860.5, e-6)]
    def vulling(p):
        for x0, x1 in V:
            m = (x0+x1)/2; f = 6; k = Polygon([(x0+4, 770+f), (x0+4+f, 770), (x1-4-f, 770), (x1-4, 770+f), (x1-4, 796), (x0+4, 796)]); hout_150(p, k, 1.05, 2.6); p.knop(m, 782, 8.4, [(0, 0), (0, 2), (1, 2.6), (2.4, 2.4), (3.6, 1), (4.4, 1), (5, 3), (8.4, 4.4)], 2.6, HOUT, .4); hout_150(p, Polygon([(x0+4, 814), (m-6, 811.4), (m+6, 811.4), (x1-4, 814), (x1-4, 853), (x0+4, 853)]), 1.05, 2.4)
            hout_150(p, Polygon(spie([(m, 816), (m-5, 818.6), (m-10, 815.6), (m-14, 819), (m-12, 824), (m-13, 832), (m-11, 841), (m-6, 846), (m, 850)], m)), 2.45, 4.6)
        hout_150(p, Polygon([(a, 797.6), (e, 797.6), *[(x, y) for i in range(4, -1, -1) for c in [[a, *S, e][i]] for x, y in ((min(c+7, e), 809), (max(c-7, a), 809))][0:10], ]).buffer(0), 1.05, 3.2)
        for c in S: p.knop(c, 803, 4.4, [(0, 0), (.4, 1.4), (2, 2), (4.4, 2.6)], 3.2, HOUT, .4)
    voor_achter(q, vulling)
    for c in (a+3.4, *S, e-3.4): r = 3.4 if c in (a+3.4, e-3.4) else 4.8; [gedraaid(q, c, z*4.2, spil(y0, y1, r), mat=HOUT) for z in (1, -1) for y0, y1 in ((767.1, 797.5), (809.1, 854.9))]
    stang(q, a, e, dubbel([(6, 855), (6, 863), (7.6, 864.4), (7.6, 868), (5, 870), (5, 873), (6.4, 874), (6.4, 877.9)])); [hout_150(q, box(a, y0, e, y1), -u, u) for y0, y1, u in ((878, 890, 5), (890.2, 961.6, 4), (961.8, 979.9, 5.6))]
    schijf = lambda x0, y0, x1, y1, k: box(x0, y0, x1, y1).difference(unary_union([rondje(x, y, k, 8) for x in (x0, x1) for y in (y0, y1)])); buiten = schijf(722, 900, 890, 950.6, 7); veld = schijf(735, 911, 877, 942, 6)
    voor_achter(q, lambda p: (hout_150(p, buiten.difference(schijf(727, 905, 885, 945.6, 6.4)), 4.05, 6.4), hout_150(p, veld, 4.05, 7), hout_150(p, veld.buffer(-4, join_style=2), 7.05, 8.4)))


def achterwand(q, xc):
    """De achterwand: planken met een raamwerk van vakken eronder en een rij boogjes op spijltjes erboven, tot de snede xc."""
    boog = lambda c: unary_union([rondje(c, 305.4, 18.4, 10), box(c-18.4, 305.4, c+18.4, 345)])
    for i, (a, e) in enumerate(((179.05, 371.95), (398.05, xc))):
        X = box(a, 0, e, 999); d = 219*i; C = [251+d, 299+d, 347+d]; eerste = translate(Polygon([(183, 345), (184, 322), (190, 306), (198, 294), (206, 288), (214, 292), (219, 299), (221, 306), (221, 345)]), d); hoek = box(a, 305, a+9, 336.9)
        hout_150(q, unary_union([box(a, 274.05, e, 305.3), hoek]).difference(unary_union([eerste, *[boog(c) for c in C]])), -3, 3)
        for x in (226.8+d, 275+d, 323+d, 367.6+d):
            if x+5 < e or abs(x-367.6) < 1: gedraaid(q, x, 0, spil(305.4, 336.9, 4 if abs(x-367.6) < 1 else 6), mat=HOUT)
        stang(q, a, e, dubbel([(5, 337), (6.6, 338), (6.6, 344), (4, 346), (4, 371.9)])); planken(q, box(a, 372, e, 731.9), [x+d for x in (202, 227, 251.4, 276, 301, 326, 351)], -2, 2)
        stang(q, a, e, dubbel([(4, 732), (6.4, 733), (6.4, 736.6), (4, 738), (4, 757), (7, 758.4), (7, 761), (4, 763), (4, 767)]))
        def bord(p):
            for y0, y1 in ((350, 367), (739.6, 755)): lat_150(p, y0, y1, a+8, min(e+1, a+186), 4.05, 6, 2, None, 1.4, 'lr', 1) if i == 0 else hout_150(p, box(a+8, y0, e, y1), 4.05, 6)
        voor_achter(q, bord); vakken = unary_union([box(x0+d, y0, x1+d, y1) for x0, x1 in ((186, 221), (232, 268), (280, 317), (328, 365)) for y0, y1 in ((770, 797), (809, 855))]); hout_150(q, box(a, 767.05, e, 857).difference(vakken), -3.4, 3.4)
        for v in delen(vakken.intersection(X)): hout_150(q, v, -1, 1)
        for y0, y1, u in ((857.1, 890, 4.4), (890.2, 961.6, 3.4), (961.8, 979.9, 5)): hout_150(q, box(a, y0, e, y1), -u, u)


def rol(q, a, b, r, mat):
    """Een ronde staaf van punt a naar punt b, elk (x, uit, y)."""
    p, e = (np.array([x, -u, q.H-y]) for x, u, y in (a, b)); z = e-p; l = float(np.linalg.norm(z)); z = z/l; x = np.cross(z, [0, 0, 1.] if abs(z[2]) < .9 else [1., 0, 0]); x /= np.linalg.norm(x); y = np.cross(z, x)
    q.b.d.append({'g': [[mat, 6, 0, 0, [0, 0, r, 0, r, round(l, 2), 0, round(l, 2)]]], 'm': [round(float(v), 5) for i in range(3) for v in (x[i], y[i], z[i], p[i])]})


def dak_176(q, xc):
    """Het zadeldak met schubben tot de snede xc, op delen, kepers en gordingen, met de windveer aan de kop."""
    a = 102.2; m, b = (a+xc)/2, (xc-a)/2
    for h, k, u in ((0, .498, 287), (180, .473, 335)):
        s = 1 if h == 0 else -1; y = lambda v, d: 115+k*v+d; leidak(q, m, [(0, b, 123), (u, b, y(u, 8))], 36, 22, 'schub', LEI, (h,), onder=1.4)
        q.zet(HOUT, 1, a, xc, [round(v, 2) for w, d in ((0, 9.8), (u-1, 9.8), (u-1, 12), (0, 12)) for v in (-s*w, q.H-y(w, d))])
        lang = 262 if h == 0 else 310; [keper_(q, x, [(-s*w, y(w, d)) for w, d in ((0, 12.1), (lang, 12.1), (lang, 25.9), (0, 25.9))], 9) for x in (124, 239, 312, 385) if x+5 < xc]
        zoom = [(262, 257.8), (284, 268.8), (288, 270), (288, 272), (285, 273), (285, 276), (281, 277), (281, 280), (262, 280)] if h == 0 else [(-310, 273.9), (-332, 284.3), (-336, 285.6), (-336, 288), (-333, 289), (-333, 292), (-310, 292)]; q.zet(HOUT, 1, a, xc, [round(v, 2) for w, t in zoom for v in (-w, q.H-t)])
        rol(q, (88.5, 0, 119.5), (88.5, s*(u-9), y(u-9, 4.5)), 8, HOUT); gedraaid(q, 88.5, s*(u-7), bol_178(y(u-7, 4.5), 9, 180), mat=HOUT)
    gedraaid(q, 88.5, 0, bol_178(119.5, 8, 180), mat=HOUT); rol(q, (a, 0, 127), (xc, 0, 127), 7, LOOD); [rol(q, (x-4, 0, 127), (x+4, 0, 127), 8.6, LOOD) for x in (151, 207.6, 265, 323, 380) if x+5 < xc]
    for P in ([(9, 141), (0, 136.2), (-9, 141), (-9, 170.9), (9, 170.9)], [(217, 249.2), (199, 240.2), (199, 270), (217, 270)], [(-209, 240), (-231, 250.4), (-231, 273.9), (-209, 273.9)]): q.zet(HOUT, 1, 157, xc, [round(v, 2) for w, t in P for v in (-w, q.H-t)])

    def veer(p):
        for d0, d1, w in ((11, 18, 104), (18.05, 23, 100), (23.05, 28, 96)):
            hout_150(p, Polygon([(412, YL(412)+d0), (696, 115+d0), (696, 115+d1), (412, YL(412)+d1)]), 64, w, heel=1); hout_150(p, Polygon([(1028, YR(1028)+d0), (696, 115+d0), (696, 115+d1), (1028, YR(1028)+d1)]), 64, w, heel=1)
    zet_neer(q, q.H, [ZIJ], veer)


def schuilplaats(q, xw=425., xd=405.):
    """Het linkerdeel van de schuilplaats: kopwand, achterwand tot xw en dak tot xd."""
    plek = lambda x, u: [1, 0, 0, x, 0, 1, 0, -u, 0, 0, 1, 0]; zet_neer(q, q.H, [plek(XE, 0)], lambda p: paal(p, 171, (0, 90))); zet_neer(q, q.H, [plek(XE, -RUG)], lambda p: paal(p, 274, (0, -90))); zet_neer(q, q.H, [plek(XE+219, -RUG)], lambda p: paal(p, 274, (-90,)))
    zet_neer(q, q.H, [ZIJ], zijwand); zet_neer(q, q.H, [ACHTER], lambda p: achterwand(p, xw)); dak_176(q, xd)
    schoor = Polygon([(152.95, 262), (88, 262), (88, 270), (104, 280), *[(106+37*math.sin(t), 341-61*math.cos(t)) for t in (i*math.pi/16 for i in range(1, 8))], (143, 341), (152.95, 344)]).buffer(0); zet_neer(q, q.H, [ACHTER], lambda p: hout_150(p, schoor, -4, 4))
    w = unary_union([box(153, -13, 179, 232), box(153, 206, xw, 232), box(113, -6.5, 154, 6.5), box(113, 212.5, 154, 225.5), box(159.5, -53, 172.5, -12), box(159.5, 231, 172.5, 272), box(378.5, 231, 391.5, 272)])
    for d, y0, y1 in ((2, 980, 985.8), (4.6, 986, 988.8), (7.4, 989, 994)): vloer_47(q, w.buffer(d, join_style=2).intersection(box(0, -999, xw, 999)), y0, y1, 0, N)


def fig_1(g):
    """De plattegrond: plint, wanden, stijlen en steunberen, met het snijvlak naar de kijker."""
    b = 14; hoeken = [(475, 481.4), (475, 861)]; tussen_ = [(475, 608), (475, 733.4)]; voor = [(600.6, 481.4), (600.6, 861)]; stijl = [*hoeken, *tussen_, *voor]; blok_ = lambda x, y, r: box(x-r, y-r, x+r, y+r)
    wand = unary_union([box(468, 474, 482, 868), box(468, 474.4, 608, 488.4), box(468, 854, 608, 868)]); beer = [box(448, y-6, 467.95, y+6) for _, y in (*hoeken, *tussen_)]+[box(607.65, y-6, 627, y+6) for _, y in voor]+[box(x-5, 454, x+5, 474.35) for x in (475, 600.6)]+[box(x-5, 868.05, x+5, 888) for x in (475, 600.6)]
    grond = unary_union([wand, *beer]).buffer(.2, join_style=2)
    for d, u0, u1 in ((9.4, 0, 3), (6, 3.05, 5.4), (3, 5.45, 7.4)): [hout_150(g, p, u0, u1, N, heel=1) for p in delen(grond.buffer(d, join_style=2))]
    for x, y in stijl: hout_150(g, blok_(x, y, 7), 7.45, 24, KOPS, heel=1)
    for p in beer: hout_150(g, p, 7.45, 13, heel=1); hout_150(g, p.buffer(-3, join_style=2), 13.05, 15.4, heel=1)
    lijn = [(475, a, e, 1) for a, e in ((488.45, 600.95), (615.05, 726.35), (740.45, 853.95))]+[(y, 482.05, 593.55, 0) for y in (481.4, 861)]
    for m, a, e, staand in lijn:
        P = unary_union([box(m-2.6, a, m+2.6, e), *[box(m-2.6-1.4, s, m+4, s+12) for s in (a, e-12)]]) if staand else unary_union([box(a, m-2.6, e, m+2.6), *[box(s, m-4, s+12, m+4) for s in (a, e-12)]]); hout_150(g, P, 7.45, 21, KOPS, heel=1)


def fig_2(g): schuilplaats(g)


def fig_3(g): zet_neer(g, g.H, [[0, 1, 0, ZR, 1, 0, 0, -XE-78, 0, 0, 1, 0]], schuilplaats)


# ---- De kiosk, op de maat van fig. 6 ----
HK, FK, ACHT_K = 2600, 1/2.43, [45*i for i in range(8)]
T8, C8 = math.tan(math.pi/8), math.cos(math.pi/8)


def tussen(P, y0, y1):
    """Het deel van een silhouet [(r, y), ...] tussen de hoogten y0 en y1."""
    uit = []
    for (a, ya), (b, yb) in zip(P, P[1:]):
        if yb <= y0 or ya >= y1: continue
        f = lambda y: a+(b-a)*(y-ya)/(yb-ya) if yb > ya else b; uit += [(f(max(ya, y0)), max(ya, y0)), (f(min(yb, y1)), min(yb, y1))]
    return [p for i, p in enumerate(uit) if not i or math.dist(p, uit[i-1]) > .01]


def band(q, P, mat=HOUT, dik=8., hoek=0):
    """Leden rondom de achthoek, P = [(afstand van de zijde tot de as, y), ...]; met `hoek` alleen om de linkerhoek, over twee halve zijden."""
    if not hoek: return lichaam(q, 0, 8, P, mat, hol=dik)
    r = 160.; z = min(a for a, _ in P)-dik; w = [(-r*math.sqrt(.5), r*math.sqrt(.5)), (-r, r*T8), (-r, 0)]; lijst_v(q, w, [(a-r, y) for a, y in P], mat, r-z)


def zijden(q, doe, hoek=0):
    """Teken iets op elke zijde van de achthoek; doe(p, k) krijgt k = 0 voor een hele zijde, -1 voor de linker- en 1 voor de rechterhelft."""
    if not hoek: return om_54(q, 0, 0, ACHT_K, lambda p: doe(p, 0))
    om_54(q, 0, 0, (-45,), lambda p: doe(p, -1)); om_54(q, 0, 0, (-90,), lambda p: doe(p, 1))


def hoeken_(q, doe, hoek=0): om_54(q, 0, 0, (-67.5,) if hoek else [22.5+h for h in ACHT_K], doe)


def helft(k, y0, y1): return box(-200 if k <= 0 else 0, y0, 200 if k >= 0 else 0, y1)


def schuinte(q, boven, onder, doe, hoek=0):
    """Teken op een hellend vlak van de achthoek: `boven` en `onder` zijn (afstand tot de as, y); de hoogte op het tekenblad loopt vanaf `boven` langs het vlak."""
    (ra, ya), (rb, yb) = boven, onder; l = math.hypot(rb-ra, yb-ya); r, t = (rb-ra)/l, (yb-ya)/l

    def vlak(p, k):
        w = Bouw(); w.X = 9e3; doe(Gevel(w, p.H), k); z0 = p.H-ya                # (x, -uit, z) met s = z0-z langs het vlak naar beneden
        p.b.d += [{'g': [e], 'm': [round(v, 5) for v in (1, 0, 0, 0, 0, t, r, -ra-r*z0, 0, r, t, z0-t*z0)]} for e in w.d]
    zijden(q, vlak, hoek); return l


ZUIL = [(8, 1236), (11, 1240), (9, 1249), (14, 1251), (14, 1259), (10, 1262), (10, 1269), (18, 1270), (18, 1275), (11, 1277), (11, 1281), (12, 1283), (12, 1297), (9, 1299), (9, 1309), (7.6, 1312), (7.6, 1440), (10, 1444), (12, 1450), (10, 1456), (7.6, 1460), (7.6, 1600), (8.6, 1622), (9, 1640), (10.6, 1646), (10.6, 1650), (8, 1652), (10, 1656),
        (11, 1664), (10, 1672), (12, 1678), (17, 1681), (17, 1685), (12, 1688), (11, 1693), (8.6, 1695), (8.6, 1700), (10, 1706), (10, 1712), (8.6, 1716), (8.6, 1770), (10, 1778), (10, 1788), (12, 1791), (16, 1792), (16, 1797), (12, 1799), (17, 1805), (17, 1808), (20, 1809), (20, 1816.9)]


def lijf(q, y0, y1, hoek=0):
    """De wanden met hun lijsten, panelen en gedraaide hoekzuiltjes tussen de hoogten y0 en y1."""
    band(q, [(168, max(y0, 1217)), (168, min(y1, 1816.9))], hoek=hoek)
    for P in ([(168.05, 1268), (178, 1269), (180, 1270), (180, 1275), (176, 1277), (176, 1281), (168.05, 1283)], [(168.05, 1632), (178, 1634), (178, 1638), (174, 1640), (174, 1644), (168.05, 1646)], [(168.05, 1674), (174, 1677), (186, 1680), (186, 1685), (180, 1688), (176, 1692), (176, 1695), (168.05, 1697)], [(168.05, 1791), (178, 1793), (178, 1797), (182, 1802), (188, 1806), (188, 1809), (196, 1809), (196, 1816.9)]):
        if P[0][1] >= y0 and P[-1][1] <= y1: band(q, P, dik=.01 if hoek else 1.5, hoek=hoek)
    hoeken_(q, lambda p: gedraaid(p, 0, 170/C8+10, tussen(ZUIL, y0, y1), mat=HOUT), hoek)

    def zijde(p, k):
        K = helft(k, y0, y1); doe = lambda v, a, e, mat=HOUT, **o: hout_150(p, v, a, e, mat, K, **o); hoekig = lambda x, a, e, h: Polygon([(-x+h, a), (x-h, a), (x, a+h), (x, e-h), (x-h, e), (-x+h, e), (-x, e-h), (-x, a+h)])
        if y0 < 1268:                                                       # latwerk onder de lijst
            v = box(-62, 1222, 62, 1264); doe(v, 168.05, 168.6, NOTEN); [doe(LineString([(x-t*3, 1219), (x+t*45, 1267)]).buffer(1.1, cap_style=2).intersection(v), 168.65+.9*i, 169.5+.9*i, heel=1, klein=4) for i, t in enumerate((1, -1)) for x in range(-104, 105, 7)]; doe(box(-66, 1217.5, 66, 1267.9).difference(v), 168.05, 172)
        G = [(1294, 1455), (1469, 1626)]; doe(box(-66, 1283.1, 66, 1631.9).difference(unary_union([box(-52, a, 52, e) for a, e in G])), 168.05, 172); doe(unary_union([box(-54, a-2, 54, e+2) for a, e in G]).difference(unary_union([box(-50, a+2, 50, e-2) for a, e in G])).intersection(box(-54, 1285, 54, 1630)), 172.05, 173.6)
        for a, e in G: doe(hoekig(46, a+6, e-6, 7), 168.05, 169.4, WIT)
        for a, e, r in ((1652, 1669, 57), (1704, 1784, 55)):
            doe(box(-66, 1646.1 if a < 1700 else 1697.1, 66, 1673.9 if a < 1700 else 1790.9).difference(box(-r, a, r, e)), 168.05, 172); doe(box(-r, a, r, e).difference(box(-r+3, a+3, r-3, e-3)), 168.05, 170.4); doe(box(-r+7, a+5, r-7, e-5), 168.05, 169.6)
            if a > 1700: doe(box(-r+12, a+10, r-12, e-10), 169.65, 171.4)
    zijden(q, zijde, hoek)


VOET, KAP = (215., 1159.), (64., 1013.)


def goot(q, hoek=0):
    """De kroonlijst met het gezaagde zoomwerk, de hangende pijnappels en de korbelen op de hoeken."""
    band(q, [(212, 1159.2), (212, 1171.9)], dik=10, hoek=hoek); band(q, [(220, 1172), (229, 1173), (229, 1176), (225, 1178), (225, 1181.9)], dik=52, hoek=hoek); n = 5; s = 187.2/n; M = [s*(i-(n-1)/2) for i in range(n)]; h = 93.4

    def zijde(p, k):
        K = helft(k, 1159, 1220); rand = [(-h, 1182.05), (h, 1182.05), (h, 1208)]
        for m in M[::-1]: rand += [(m+s/2-3, 1208), (m+s/2-9, 1212), (m+6, 1212.6), (m+4, 1217), (m, 1219), (m-4, 1217), (m-6, 1212.6), (m-s/2+9, 1212), (m-s/2+3, 1208)]
        tulp = lambda m: unary_union([Polygon(spie([(m-1.4, 1194), (m-7, 1196), (m-10.6, 1201), (m-9, 1207), (m-4, 1210), (m-1.4, 1210)], m)).difference(Polygon(spie([(m, 1192), (m-4, 1199), (m-3, 1205), (m, 1208)], m)))]); gaatjes = [*[tulp(m+s/2) for m in M[:-1]], *[rondje(m, 1199, 2.6) for m in M], *[rondje(m+a, 1206, 1.8) for m in M for a in (-5, 5)]]
        hout_150(p, Polygon([*rand, (-h, 1208)]).buffer(0).difference(unary_union(gaatjes)), 221, 225, HOUT, K, klein=2); z = 2*h/22; tand = Polygon([(-h, 1182.6), (h, 1182.6), *[(h-z*(i+a), y) for i in range(22) for a, y in ((0, 1183.4), (.5, 1191))], (-h, 1183.4)]).buffer(0); hout_150(p, tand, 225.05, 226.6, HOUT, K)
        hout_150(p, unary_union([box(-212*T8+6, 1161.4, 212*T8-6, 1163), box(-212*T8+6, 1168.6, 212*T8-6, 1170)]+[rondje(m*.92, 1171, 9, 8).difference(rondje(m*.92, 1171, 7.2, 8)).intersection(box(-99, 1163, 99, 1168.6)) for m in M]).buffer(.02), 212.05, 213.4, HOUT, K)
    zijden(q, zijde, hoek)
    top = [*[(8*math.sin(t*math.pi/2)**.8, 1101+17*t) for t in (0, .15, .3, .5, .75, 1)], (8, 1130), (5, 1134), (9.6, 1137), (9.6, 1140), (6, 1143), (9, 1148), (9, 1153), (12.6, 1155), (12.6, 1161), (8, 1163), (7.4, 1175), (7.4, 1225), (8, 1229), (12, 1230), (12, 1237), (8, 1240), (9, 1245), (14.6, 1247), (14.6, 1255), (8, 1257), (6, 1262), (4.4, 1267), (0, 1270)]
    kor = Polygon([(195, 1213), (231, 1213), (224, 1224), (229.4, 1229), (229.4, 1234), (225, 1237), (213, 1237), (206.7, 1243), (204, 1250), (195, 1250)]); hoeken_(q, lambda p: gedraaid(p, 0, 255.4, top, mat=HOUT), hoek); om_54(q, 0, 0, (22.5,) if hoek else [22.5+h for h in ACHT_K], lambda p: hout_150(p, scale(kor, -1, 1, origin=(0, 0)), -4, 4))


def tentdak(q, hoek=0, tot=None):
    """Het steile tentdak: leien velden met ringen en krullen van zink, en ronde roeven op de hoeken; met `tot` afgesneden op die hoogte."""
    boven = KAP if tot is None else (VOET[0]-(VOET[1]-tot)*(VOET[0]-KAP[0])/(VOET[1]-KAP[1]), tot); L = math.dist(boven, VOET); a, e = boven[0]*T8, VOET[0]*T8; V = Polygon([(-a, boven[1]), (a, boven[1]), (e, boven[1]+L), (-e, boven[1]+L)]); s0 = boven[1]-(math.dist(KAP, VOET)-L)

    def veld(p, k):
        K = helft(k, 0, 9e3); K = V.intersection(K); hout_150(p, K, -3, 0, LEI, heel=1); m = s0+112; bin = V.buffer(-7, join_style=2)
        v = [scale(rondje(0, m, 1, 14), 33, 46).difference(scale(rondje(0, m, 1, 14), 28, 41)), V.buffer(-3, join_style=2).difference(V.buffer(-6, join_style=2))]
        v += [Polygon(spie([(0, m-32), (-6, m-20), (-3, m-10), (-16, m-14), (-20, m-4), (-10, m), (-5, m+4), (-9, m+16), (-4, m+26), (0, m+34)], 0)).difference(rondje(0, m-2, 3))]
        for t in (1, -1): v += [rondje(t*50, s0+172, 13, 10).difference(rondje(t*50, s0+172, 8.6, 10)), rondje(t*50, s0+172, 4), LineString(krom_open([(t*62, s0+176), (t*66, s0+192), (t*46, s0+199), (t*20, s0+190), (t*8, s0+166), (0, s0+157)])).buffer(2.6, quad_segs=2), LineString(krom_open([(t*20, s0+190), (t*30, s0+180), (t*37, s0+174)])).buffer(2, quad_segs=2), LineString(krom_open([(0, s0+66), (t*10, s0+52), (t*20, s0+44), (t*17, s0+32), (t*9, s0+36)])).buffer(2.2, quad_segs=2)]
        hout_150(p, unary_union(v).intersection(V.buffer(-2.6, join_style=2)), .05, 2.6, LOOD, K)
    schuinte(q, boven, VOET, veld, hoek); hoeken_(q, lambda p: rol(p, (0, boven[0]/C8, boven[1]), (0, VOET[0]/C8-1, VOET[1]-1), 3.6, LOOD), hoek)


def krom_open(P, n=5):
    """Een vloeiende open lijn door de punten P."""
    Q = [P[0], *P, P[-1]]; uit = []
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]): uit += [tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(3*b[k]-a[k]-3*c[k]+d[k])*t**3) for k in (0, 1)) for t in (j/n for j in range(n))]
    return [*uit, P[-1]]


def koepel(q):
    """De kleine zinken uikoepel met ribben, velden, een gedraaide spits en de halve maan."""
    y = lambda v: 1100+2.43*(v-1118); f = 2.43; P = [(5, 996), (9, 1000.4), (15, 1006), (24, 1011.6), (33, 1018), (40, 1026.4), (44.4, 1036), (45.4, 1044), (44, 1051), (40.6, 1057), (36, 1061.4)]; Q = [(a*f, y(v)) for a, v in P]; lichaam(q, 0, 8, Q, LOOD)
    lichaam(q, 0, 8, [(r*f, y(v)) for r, v in ((22, 1061.5), (21, 1066), (22.6, 1070.6), (27, 1074), (29, 1076), (29, 1079), (26.4, 1080.4), (26.4, 1083))], LOOD)
    lijn = [(a/C8, v) for a, v in Q]; om_54(q, 0, 0, [22.5+h for h in ACHT_K], lambda p: hout_150(p, Polygon([*[(-r-3.4, v) for r, v in lijn], *[(-r+4, v) for r, v in lijn[::-1]]]).buffer(0), -3, 3, LOOD, heel=1))

    def veld(p):
        B = [0, .3, .5, .66, .74, .74, .66, .5, .3]
        def doe():
            for (ra, ya), (rb, yb), a, e in zip(Q[1:], Q[2:], B, B[1:]): a, e = a*ra*T8, e*rb*T8; facet(p, [(-a, ya, ra+2.4), (a, ya, ra+2.4), (e, yb, rb+2.4), (-e, yb, rb+2.4)] if a > .1 else [(0, ya, ra+2.4), (e, yb, rb+2.4), (-e, yb, rb+2.4)], 3, LOOD)
        glad(p, doe)
        # op elk veld een gelobd blad met een nerf, dat met de welving meeloopt
        def blad_():
            N_ = 60; Y_, R_ = [v for _, v in Q[2:]], [r for r, _ in Q[2:]]; h = [Y_[0]+(Y_[-1]-Y_[0])*(.04+.9*i/N_) for i in range(N_+1)]
            for z, half in ((3.7, lambda t, r: .56*r*T8*math.sin(math.pi*min(1, .1+.9*t))**.7*(.55+.45*abs(math.sin(math.pi*t*6)))), (4.9, lambda t, r: .045*r*T8)):
                B_ = [max(.4, half(i/N_, np.interp(v, Y_, R_))) for i, v in enumerate(h)]; vorm = Polygon([(-b, v) for b, v in zip(B_, h)]+[(b, v) for b, v in zip(B_[::-1], h[::-1])]).buffer(0)
                for (ra, ya), (rb, yb) in zip(Q[2:], Q[3:]):
                    for d in delen(vorm.intersection(box(-99, ya, 99, yb))): d.area > .3 and facet(p, [(x, v, ra+(rb-ra)*(v-ya)/(yb-ya)+z) for x, v in list(d.exterior.coords)[:-1]], 1.6, LOOD)
        glad(p, blad_)
    om_54(q, 0, 0, ACHT_K, veld)
    spits = [(2, 919), (4.2, 921), (4.2, 925), (2.2, 927), (2, 935), (4.4, 944), (3, 947), (3.6, 952), (5, 957), (5.6, 960), (15.6, 961.6), (15.6, 965.6), (5, 967), (3.4, 970), (7, 973), (4, 975), (7.6, 976.4), (7.6, 980), (4, 982), (4.6, 989), (8.4, 992), (8.4, 994), (6, 996.5)]; gedraaid(q, 0, 0, [(r*f, y(v)) for r, v in spits], mat=LOOD)
    for i in range(12): a = math.radians(30*i); r = 15.6*f; gedraaid(q, round(r*math.sin(a), 2), round(r*math.cos(a), 2), bol_178(y(963.6), 4.4, 180, 6), mat=LOOD)
    maan = rondje(0, y(906), 12.6*f, 16).difference(rondje(0, y(903), 9.4*f, 16)).difference(box(-99, 0, 99, y(899.6))); punt = [box(min(t*8*f, t*16*f), y(898.4), max(t*8*f, t*16*f), y(901.4)) for t in (1, -1)]+[rondje(t*16*f, y(899.9), 2.1*f) for t in (1, -1)]; hout_150(q, unary_union([maan, *punt]), -4, 4, LOOD, heel=1)


def kiosk(q):
    """De hele kiosk boven het trottoir."""
    koepel(q); tentdak(q); goot(q); lijf(q, 1217, 1816.9); lichaam(q, 0, 8, [(205, 1817), (211, 1819), (211, 1842)], BAK); lichaam(q, 0, 8, [(203, 1842.1), (208, 1911.5)], BAK)


def fig_4(g):
    c = 547.5; zet_neer(g, HK, [neer(HK, g.H, 0, c, 0, 1100, 1118, FK)], kiosk)
    for (r0, y0), (r1, y1), y2 in (((86, 1452), (142, 1456.7), 1463.9), ((151, 1464), (259, 1472.4), 1480)):          # het achthoekige trottoir: twee treden met een band
        lichaam(g, c, 8, [(r0, y0), (r1, y1), (r1, y2)], N); lichaam(g, c, 8, [(r1+.4, y1-.6), (r1+8, y1+.1), (r1+8, y2)], NATUUR, hol=6)


def fig_5(g):
    """De plattegrond: de banden en lijsten als lage lagen, de wanden en stijlen afgesneden, met het blad rondom de open plek in het midden."""
    c, m = 852.4, 1246.4; acht = lambda r: Polygon([(c+r/C8*math.sin(math.radians(22.5+45*i)), m+r/C8*math.cos(math.radians(22.5+45*i))) for i in range(8)])
    for r, u0, u1, mat in ((106.4, 0, 3, BAK), (102.6, 3.05, 6, BAK), (90, 6.05, 8, HOUT), (86.4, 8.05, 9.4, HOUT)): hout_150(g, acht(r), u0, u1, mat, heel=1)
    for r, d, u1 in ((84, 3, 13), (79.6, 3, 18), (75.4, 2, 16)): hout_150(g, acht(r).difference(acht(r-d)), 9.45, u1)
    for i in range(8):
        a = 22.5+45*i; r = 80/C8; x, y = c+r*math.sin(math.radians(a)), m-r*math.cos(math.radians(a)); rondom(g, x, y, a, lambda: (hout_150(g, box(x-4, y-3, x+4, y+9), 18.05, 24, KOPS, heel=1), g.knop(x, y-6, 4.2, [(0, 0), (0, 14.6)], 9.45, HOUT, .4)))
    blad_ = acht(73.2).difference(unary_union([rondje(c, m, 49, 20), Polygon([(c-90, m-24.4), (c-47, m-24.4), (c-34, m-37), (c-34, m+37), (c-47, m+22.6), (c-90, m+22.6)])])); hout_150(g, blad_, 9.45, 15.4, NOTEN, heel=1)


def fig_6(g):
    """A: de goot met de hangende knop en de kop van een hoekzuiltje; B: de voet met de lijsten op de hardstenen plaat. Beide om de linkerhoek van de achthoek."""
    zet_neer(g, HK, [neer(HK, g.H, 0, 387, 0, 1100, 1100)], lambda q: (tentdak(q, 1, 1101), goot(q, 1), lijf(q, 1217, 1338, 1)))

    def voet(q): lijf(q, 1612, 1816.9, 1); band(q, [(211, 1817), (211, 1842)], BAK, 60, 1); band(q, [(203, 1842.1), (205, 1870)], BAK, 50, 1)
    zet_neer(g, HK, [neer(HK, g.H, 0, 487, 0, 1610, 1124)], voet)


@blad(B_176, 'Schuilplaats en kiosk', (-28, 9), 1561)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6): f(g)
