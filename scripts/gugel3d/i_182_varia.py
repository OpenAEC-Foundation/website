"""Gugel, plaat IV.44: varia. Drie houten pompkasten, een klokkast, een etagère, twee palen met opschriftborden, een kolom die ook kapstok is,
een console van een balkenzoldering en twee stukken van een bloemenstandaard."""
from i_59_verschillende_vloeren import *
from shapely.affinity import rotate, translate, scale
from i_06_bekleedingen import vloei
from i_11_kleine_vensters import kring
from i_30_borstweringen import balk
from i_36_poorten import schijf
from i_45_erkers import op_vlak
from i_47_torendaken import straal, wanden, romp, ringlijst, vloer_47, hals, stok
from i_78_zichtbare_kappen import rand_78
from i_159_geveltoppen import strook_dak, onder_dak, planken
from i_161_tuinhuis import bk, paal, band_h
from i_162_klokketorens import klok
from i_181_muziektenten import zaag, leg, sector, gewas, liggend

B_182 = '216L'
VIER_, ACHT_ = (0, 90, 180, 270), tuple(range(0, 360, 45))


def omtrek(v, x=0., y=0., k=1., dicht=.3):
    """De omtrek van nagetrokken lijnwerk als dicht vlak, op zijn plaats gezet; `dicht` overbrugt openingen in de lijn."""
    return leg(unary_union([Polygon(d.exterior) for d in delen(v.buffer(dicht))]).buffer(-dicht), x, y, k)


def staaf(g, c, r, y0, y1, e=None):
    """Een vierkante stijl met de draad van het hout overlangs, van halve dikte r boven naar e onder."""
    e = e or r; bk(g, Polygon([(c-r, y0), (c+r, y0), (c+e, y1), (c-e, y1)]), (r+e)/2, -(r+e)/2)


def vlakjes(v, x, y, klein=1.): return [leg(Polygon(i).buffer(-.05), x, y) for d in delen(v) for i in d.interiors if Polygon(i).area > klein]


def spiegel_(v, c): return scale(v, -1, 1, origin=(c, 0))


def ring_(x, y, a, b, n=16): return Point(x, y).buffer(b, n).difference(Point(x, y).buffer(a, n))


def zadeldak(g, c, L, u0, u1, dik=5., mat=HOUT, plank=13., nok=1):
    """Twee dakschilden van planken met de nok naar de kijker; L = [(0, y nok), (halve breedte, y voet)], van uitsprong u0 (voor) tot u1."""
    V = strook_dak(c, L, 0, dik); n = max(1, round((u0-u1)/plank)); s = (u0-u1)/n
    for i in range(n): [bk(g, d, u0-i*s-(.15 if i else 0), u0-(i+1)*s+.15, mat) for d in delen(V)]
    if nok: bk(g, Polygon([(c-5, L[0][1]+1.6), (c, L[0][1]-1.4), (c+5, L[0][1]+1.6), (c, L[0][1]+2.4)]), u0, u1, mat)


def kraan(g, x, y, u, r, L=20., mat=BRONS):
    """Een kraan met een rozet tegen het vlak u en een tuit die naar voren en naar beneden buigt."""
    kring(g, x, y, r, [(0, 0), (0, 1.6), (r*.1, 2.4), (r*.2, 2.4), (r*.3, 1.2), (r*.42, 1.6), (r*.55, .8), (r*.55, 0)], u, mat, 2-u); bk(g, Point(x, y).buffer(r*.6, 12), u+.8, u-1, mat)
    straal(g, x, lambda h: steel(h, vloei([(0, y), (L*.5, y-1), (L*.86, y+1), (L, y+r*.6), (L, y+r*1.1)], 4), r*.24, r*.19, 0, 1, mat), (0,), u); stok(g, (x, u+L*.42, y), (x, u+L*.42, y-r*.62), r*.13, r*.13, mat); stok(g, (x-r*.42, u+L*.42, y-r*.62), (x+r*.42, u+L*.42, y-r*.62), r*.12, r*.12, mat)


def klaver(g, x, y, r, a, H, u, b=1.3, mat=HOUT, hart=1):
    """Een drie- of vierpas: ringen met straal r op afstand a van het hart, met een lob en een blaadje erin."""
    P = [(x+a*math.sin(math.radians(h)), y-a*math.cos(math.radians(h))) for h in H]; V = unary_union([Point(*p).buffer(r, 12) for p in P]+[Point(x, y).buffer(a*.62, 10)]); bk(g, V, u+.5, u, NOTEN); bk(g, V.difference(V.buffer(-b)), u+2.4, u, mat)
    for h, p in zip(H, P): t = math.radians(h); bol(g, p[0]-r*.1*math.sin(t), p[1]+r*.1*math.cos(t), r*.42, r*.62, draai=h, hoog=2, uit=u+.4, punt=-1, mat=mat); [bol(g, p[0]+k*r*.58*math.cos(t), p[1]+k*r*.58*math.sin(t), r*.16, r*.3, draai=h, hoog=1.2, uit=u+.4, mat=mat) for k in (-1, 1)]
    if hart: schijf(g, x, y, [(a*.34, 0), (a*.34, 1.8), (a*.22, 2.6), (a*.14, 1.4), (0, 1.6)], u+.4, mat)


# --- Fig. 1: een pomp met een achtkanten bak ---------------------------------------------------
def fig_1(g):
    c = 202.; L = [(0, 142), (122, 178.5)]
    # de voet, de bak met een lijst en het water
    romp(g, c, 8, [(134, 591), (141, 600), (141, 611.6), (148, 612), (148, 622)], N); romp(g, c, 8, [(114, 541), [(108, 546), (98, 552), (90, 562), (84, 575), (82, 588)], (90, 588.4), (92, 591)], N)
    romp(g, c, 8, [(126, 519.6), (126, 530.6), (123, 531), (121, 534), (119, 534.6), (117, 538), (114, 539), (113, 541)], N, hol=24.); romp(g, c, 8, [(100, 526), (100, 540)], GLAS)
    leeuw(g, c, 563, 13, 94, N)
    def paneel(h):
        v = Polygon([(-20, 551), (20, 551), (18, 578), (-18, 578)]); w = v.buffer(-3.4, join_style=2); K = [box(x-4, y-4, x+4, y+4) for x, y in ((-20, 564), (20, 564), (0, 551), (0, 578))]; q = v.difference(unary_union(K)).union(unary_union([k.buffer(-2.4, join_style=2).intersection(v) for k in K])); bk(h, v.difference(w), 9, -4, N); bk(h, q.intersection(w).buffer(-1.4, join_style=2), 6.4, -4, N)
    wanden(g, c, 86, paneel, (45, 90, 135, 225, 270, 315))
    # de schacht met een kraan en een driepas
    romp(g, c, 4, [(27, 304.4), (27, 324), (24.6, 327), (24.6, 328)], HOUT); staaf(g, c, 24.6, 327.6, 449); romp(g, c, 4, [(24.6, 448), (26, 451), (26, 486), (31, 497), (31, 519.6)], HOUT); wanden(g, c, 24.6, lambda h: [bk(h, (x-.3, 328, x+.3, 447), .25, -.2, NOTEN, klein=.1) for x in (-8, 8)], VIER_); wanden(g, c, 27, lambda h: klaver(h, 0, 321, 8.6, 8.8, (300, 60, 180), 0, hart=0), (0, 180)); kraan(g, c+1, 461, 26, 17, 30)
    # de kast met een vierpas, op een lijst met een knop
    romp(g, c, 4, [(31, 291), (34, 292), (34, 302), (32, 303), (28, 304.6)], HOUT); romp(g, c, 4, [(29.4, 233), (29.4, 291.4)], HOUT); romp(g, c, 4, [(39, 220), (39, 227.6), (34, 229), (32, 233.4)], HOUT); wanden(g, c, 34, lambda h: schijf(h, 0, 297, [(4.4, 0), (4.4, 1.6), (3, 2.4), (2, 1.2), (0, 3)], 0, HOUT), VIER_)
    wanden(g, c, 29.4, lambda h: [rand_78(h, box(-32.4, 233.6, 32.4, 290.6), 5.4, 0, 3), rand_78(h, box(-27, 239, 27, 285.4), 1.6, 0, 1.6), klaver(h, 0, 260, 8.6, 13.4, VIER_, 0)], VIER_)
    # het open huisje onder het dak: vier stijltjes, latwerk en een band met tanden
    for sx in (-1, 1):
        for sy in (-1, 1): romp(g, c+sx*29, 4, [(3.2, 158), (3.2, 208), (4, 209), (4, 220)], HOUT, u=sy*29.)
    wanden(g, c, 29, lambda h: [bk(h, (-26, 208, 26, 220), 1.6, -1.6), *[bk(h, Polygon([(-22+11*i-4.6, 218.6), (-22+11*i+4.6, 218.6), (-22+11*i, 211)]), 2.8, 1.6, NOTEN) for i in range(5)], *[bk(h, LineString([(x, 208), (x+s*52, 178)]).buffer(1., cap_style=2).union(LineString([(x+s*52, 178), (x+s*104, 148)]).buffer(1., cap_style=2)).intersection(Polygon([(-25.6, 208), (-25.6, 155), (0, 148), (25.6, 155), (25.6, 208)])), .9 if s > 0 else -.2, -.1 if s > 0 else -1.2) for s in (-1, 1) for x in range(-78 if s > 0 else -26, 27 if s > 0 else 79, 13)]], VIER_)
    # de uitgezaagde schoren opzij, voor en achter
    V = Polygon([(228, 100), (228, 214), *vloei([(233, 208), (234, 203), (240, 206), (247, 200), (254, 201), (263, 196), (268, 188), (273, 194), (281, 194), (287, 188), (285, 180), (292, 174)], 4), (300, 100)]).buffer(0).intersection(onder_dak(200, [(0, 142), (120, 178)], 8.6, 0))
    def rank(h, x0, m):
        X = lambda x: x0+m*(x-200); krul(h, X(250), 181, 11, m, 20 if m > 0 else 160, 2., .2, None, 33, HOUT); krul(h, X(274), 184, 6.6, -m, 200 if m > 0 else -20, 1.6, .22, None, 33, HOUT); steel(h, vloei([(X(232), 206), (X(238), 199), (X(240), 190), (X(240), 182)], 3), 1.8, 1.4, 33, 1, HOUT)
        for x, y, l, w, a in ((262, 176, 13, 5, 60), (244, 198, 12, 5, 120), (258, 193, 11, 5, 95), (236, 178, 12, 5, 340)): bloemblad(h, X(x), y, l, w, m*a, 2, 33, 1, HOUT)
    wanden(g, c, 0, lambda h: [rank(h, 0, m) for m in (-1, 1)], (0, 180))
    for u in (31, -31):
        for m in (0, 1): f = lambda v: translate(spiegel_(v, 200) if m else v, 2, 0); [bk(g, f(d), u+2, u-2, NOTEN) for d in delen(V)]; [bk(g, f(d), u+3.2, u-3.2) for d in delen(V.difference(V.buffer(-2)))]
    # het dak van planken met windveren, een nokkam en drakenkoppen op de voet
    zadeldak(g, c, L, 47, -47, 4.4); ns = zaag(B_182, 'nok1', (200, 130), 42, 32, licht=0, s=.5, niveau=.4, om=1, effen=.15); dr = zaag(B_182, 'draak1', (314, 176), 26, 30, licht=0, s=.4, niveau=.4, effen=.15)
    for u in (47, -50):
        [bk(g, d, u+3, u) for d in delen(strook_dak(c, L, -1, 7))]; [bk(g, d, u+4.4, u+3) for d in delen(strook_dak(c, L, -1, 1.4))]; N_ = omtrek(ns, c, 130).difference(onder_dak(c, L, .5, 0)); bk(g, N_, u+2.4, u-.6); [bk(g, w, u+3.4, u+2.4, klein=.4) for w in vlakjes(ns, c, 130, .8) if w.within(N_)]
        Dr = omtrek(dr, 316, 176, 1, 1.); W = [w for w in vlakjes(dr, 316, 176, .8)]
        for m in (0, 1): f = lambda v: spiegel_(v, c) if m else v; bk(g, f(Dr), u+3.4, u-.4); [bk(g, f(w), u+4.4, u+3.4, klein=.4) for w in W]
    # de zwengel met een scharnier aan de kast
    stok(g, (c+30, 0, 239), (258, 0, 239), 2.4, 2.4, STAAL); hals(g, 257, 0, [(.2, 462), (3, 460), (3.4, 450), (2.6, 418), (2, 412), (1.7, 404), (1.7, 282), (2.4, 276), (3.4, 272), (3.4, 248), (2.2, 243), (3, 240), (5.6, 235), (4.4, 230), (.2, 228.6)], STAAL)
    # het hek achter de pomp
    U = -156.
    for x in (105, 368.6): romp(g, x, 4, [(17, 430), (17, 435), (12, 437.6), (11, 439), (11, 471), (7.6, 474), (7.6, 569), (12, 571), (12, 622)], HOUT, u=U)
    for x0, x1 in ((69, 94), (116, 357.6), (379.6, 410)):
        for y0, y1, d in ((449, 454.6, 3.4), (456, 461.6, 2.4), (512, 519, 2.4), (578, 585, 2.4)): bk(g, (x0, y0, x1, y1), U+d, U-d)
    for a, b in (((117, 461), (160, 497)), ((357, 461), (314, 497)), ((236, 461), (275, 498)), ((236, 461), (197, 498)), ((93, 461), (69, 480)), ((357, 578), (324, 545)), ((69, 555), (94, 577)), ((380, 578), (408, 550))): paal(g, a, b, 5.4, U+3.6, U-1.6)
    for x in (148, 180, 236, 296, 328): bk(g, (x-2.6, 462, x+2.6, 512), U+1.6, U-1.6)
    for x in (148, 236, 324): bk(g, (x-2.6, 519, x+2.6, 578), U+1.6, U-1.6)
    bk(g, (130, 481, 344, 487), U+1.4, U-1.4)


# --- Fig. 2: een pomp tegen een muur, onder een luifel -----------------------------------------
def fig_2(g):
    c = 540.5; L = [(0, 214.6), (166, 265)]; U = 74.; g.blokken((408, 150, 690, 622), [150, 181, 213, 243, 272, 301, 329, 357, 391, 426, 459, 498, 530, 559, 590, 622], 47, uit=0, voeg=1.4, diep=20); bk(g, (409, 151, 689, 621), -1.4, -18, MORTEL)
    # de treden en de stoep
    for i, (y0, y1, w, u) in enumerate(((589, 599.6, 101, 96), (600, 607.6, 107, 104), (608, 614.8, 112, 112), (615.2, 622, 116, 120))): g.blokken((c-w, y0, c+w, y1), 1, 58, uit=u, voeg=1., diep=0, verspring=.5+.2*i)
    balk(g, 449, 632, [(0, 520), (70, 520), (74, 524), (74, 556), [0, 0]][:-1]+[(82, 566), (84, 588.6), (0, 588.6)], N); bk(g, (492, 495, 590, 520), 30, 0, N); balk(g, 476, 605, [(74, 528), (100, 528), (100, 536), (97, 540), (74, 540)], N); [balk(g, x-6, x+6, [(74, 540), (95, 540), (95, 546), (88, 552), (82, 560), (74, 562)], N) for x in (498, 583)]
    # het houten schild met een lint in een ronde lijst, en de kraan
    planken(g, Polygon([(494, 495), (494, 286), (503, 283), (540.5, 279), (578, 283), (587, 286), (587, 495)]), 15.5, 13, -10, x=c-7.75); [bk(g, (x, 312, x+9, 520), 9, 0) for x in (482, 590)]; [bk(g, (x, 306, x+13, 312), 11, 0) for x in (480, 588)]
    kring(g, c, 321, 30.6, [(0, 0), (0, 3), (1.4, 4.4), (3.4, 4.4), (4.4, 2.4), (5.6, 2.4), (6.6, 4), (8.4, 4), (9.6, 1), (9.6, 0)], 13, HOUT, -10); bk(g, Point(c, 321).buffer(22, 16), 13.8, 12.6, NOTEN)
    for y in (307, 320, 333): w = [(x, y-(x-c)*.16+2.6*math.sin((x-c)*.17)) for x in np.linspace(c-20, c+20, 17)]; bk(g, Polygon([(x, v-3.4) for x, v in w]+[(x, v+3.4) for x, v in w[::-1]]).intersection(Point(c, 321).buffer(21, 16)), 16, 13.6)
    for sx in (-1, 1):
        for sy in (-1, 1): bk(g, Polygon([(c+sx*30, 321+sy*30), (c+sx*30, 321+sy*21), (c+sx*21, 321+sy*30)]), 14.6, 13, NOTEN)
    kraan(g, c+1, 446, 13, 13.6, 30)
    # de stijlen met kraalwerk, de korbeelen naar den muur
    for x in (465.6, 615.4):
        romp(g, x, 4, [(4.4, 236), (4.4, 288), (6.6, 290), (6.6, 311), (8.6, 313), (8.6, 329), (10, 331), (10, 334), (7, 336.6), (5.4, 340), (5.4, 362), (6.4, 363), (6.4, 367), (4.6, 369), (4.6, 470), (6, 472), (6, 492), (8.4, 495), (8.4, 520)], HOUT, u=U-14)
        [bk(g, Polygon([(x+s*7, 334), (x+s*12.6, 334), *[(x+s*a, y) for a, y in vloei([(12.6, 341), (10, 346), (11, 352), (7, 357)], 3)]]).buffer(0), U-12, U-16) for s in (-1, 1)]
        for y in (244, 300): balk(g, x-3, x+3, [(0, y), (U-18, y), (U-18, y+7), (0, y+7)], HOUT)
        balk(g, x-2.4, x+2.4, [(0, 300), (0, 291), *vloei([(20, 288), (38, 276), (50, 251)], 4), (56, 251), *vloei([(46, 280), (26, 298), (0, 312)], 4)], HOUT)
    # het spant met ranken tusschen de regels
    F = U-10.; [bk(g, d, F+6, F-6) for d in delen(strook_dak(c, L, 4.4, 10))]; paal(g, (c, 285), (c, 219), 8, F+6, F-6, 1); hals(g, c, F, [(.2, 294), (2.4, 291), (3.6, 287), (2.4, 285)], HOUT); r2 = zaag(B_182, 'rank2r', (608, 249), 114, 62, licht=1, s=.5, niveau=.55, effen=.2)
    A, B = Polygon([(546, 223.6), (609, 242.6), (609, 275), (546, 257)]), Polygon([(622, 246.6), (672, 262), (668, 270), (622, 274)])
    for m in (0, 1):
        f = lambda v: spiegel_(v, c) if m else v; [bk(g, f(d), F+2.4, F, klein=.8) for d in delen(leg(r2, 608, 249).intersection(A.union(B)))]; [bk(g, f(v), F, F-2, NOTEN) for v in (A, B)]
        for a, e in (((545, 260), (611, 279)),): paal(g, *[(x if not m else 2*c-x, y) for x, y in (a, e)], 6, F+6, F-6, 1)
        bk(g, f(Polygon([(622, 270), (670, 266), (676, 266), (672, 272), (622, 278)])), F+4, F-4)
    # het dak met geschulpte windveer, nokbekroning en drakenkoppen
    zadeldak(g, c, L, U, -1, 4.4); [bk(g, d, U+3.4, U) for d in delen(strook_dak(c, L, -1, 6.4))]; n2 = zaag(B_182, 'nok2', (540.5, 193), 48, 56, licht=0, s=.5, niveau=.4, om=1, effen=.15); d2 = zaag(B_182, 'draak2', (712, 247), 30, 48, licht=0, s=.5, niveau=.4, effen=.15)
    onder_ = onder_dak(c, L, .4, 0); N_ = omtrek(n2, c, 193).difference(onder_); bk(g, N_, U+2.4, U-1); [bk(g, w, U+3.6, U+2.4, klein=.4) for w in vlakjes(n2, c, 193, 1.) if w.within(N_)]; Dr = omtrek(d2, 712, 247, 1, 1.5).difference(onder_dak(c, L, 6, 0).intersection(box(0, 0, 704, 999))); W = [w for w in vlakjes(d2, 712, 247, 1.) if w.within(Dr)]
    for m in (0, 1):
        f = lambda v: spiegel_(v, c) if m else v; bk(g, f(Dr), U+3.6, U-1); [bk(g, f(w), U+4.8, U+3.6, klein=.4) for w in W]
        for i in range(8): x = 570+17.4*i; y = 214.6+(x-c)*.3036; bk(g, f(Polygon([(x-8.7, y-2.1), (x-5, y-4.6), (x-1, y-3.6), (x+1, y-6), (x+4.6, y-5.4), (x+5.6, y-1.6), (x+8.7, y+3), (x+8.7, y+4), (x-8.7, y)]).buffer(.4).buffer(-.3)), U+2, U-1)


# --- Fig. 3: een achtkante pompkast ------------------------------------------------------------
def achtkant(b, k): return Polygon([(b, -b+k), (b-k, -b), (-b+k, -b), (-b, -b+k), (-b, b-k), (-b+k, b), (b-k, b), (b, b-k)])


def zijden_(g, c, b, k, doe):
    """Teken `doe(h, breedte)` met x = 0 in het midden op elk der acht zijden van een vierkant met afgeschuinde hoeken."""
    wanden(g, c, b, lambda h: doe(h, 2*(b-k)), VIER_); wanden(g, c, (2*b-k)/math.sqrt(2), lambda h: doe(h, k*math.sqrt(2)), (45, 135, 225, 315))


def fig_3(g):
    c = 874.; O = achtkant; lijst_ = lambda b, k, P, m=HOUT, dik=6.: ringlijst(g, O(b, k), P, m, dik, c)
    vloer_47(g, O(60, 30), 554, 622, c, N); lijst_(53.5, 27, [(0, 548), (6.5, 554)], N, 8.); vloer_47(g, O(53, 27), 262, 554, c, HOUT); lijst_(53.5, 27, [(0, 548), (0, 534), (-.4, 534)])
    lijst_(53.5, 27, [(8, 267), (10.6, 268.4), (10.6, 272), (8, 273), (6, 276), (4, 277.6), (0, 279)]); vloer_47(g, O(58.6, 29.4), 222, 268, c, HOUT)
    def schacht(h, b):
        w = b/2-3.6; rand_78(h, box(-w, 283, w, 538.4), 2, 0, 2.4); rand_78(h, box(-w+3.6, 286.6, w-3.6, 534.4), 1.6, 0, 1.4)
        for s in (-1, 1): bk(h, Polygon([(s*(w-5), 288), (s*(w-13), 288), *vloei([(s*(w-9), 290), (s*(w-7), 293), (s*(w-5), 299)], 3)]).buffer(0), 1.4, 0)
    zijden_(g, c, 53.5, 27, schacht)
    def fries(h, b):
        w = b/2-3.4; rand_78(h, box(-w, 224, w, 264), 1.8, 0, 2.4); rand_78(h, box(-w+3.4, 226, w-3.4, 261), 1.2, 0, 1.2); r = min(13.4, w-3); n = max(2, round(b/9)); s = b/n
        R = Polygon([(r*k*math.sin(a), 241.6-r*k*math.cos(a)) for i in range(48) for a in [math.radians(7.5*i)] for k in [(1, .9, .78, .72, .74, .84, .74, .72)[i % 8]]]); bk(h, R, 2.2, 0); bk(h, R.buffer(-1.6), 3.2, 2.2); schijf(h, 0, 241.6, [(2.6, 0), (2.6, 1.2), (1.4, 2), (0, 2)], 3.2, NOTEN)
        bk(h, unary_union([Polygon([(-b/2+i*s, 222), (-b/2+(i+1)*s, 222), (-b/2+(i+1)*s, 226), (-b/2+(i+.8)*s, 228.6), (-b/2+(i+.5)*s, 231.6), (-b/2+(i+.2)*s, 228.6), (-b/2+i*s, 226)]) for i in range(n)]).buffer(.1), 4.4, .2)
    zijden_(g, c, 58.6, 29.4, fries)
    # de gesneden consoles op de hoeken onder de lijst
    ho = [(x, y) for x, y in list(O(60, 30).exterior.coords)[:-1]]; P = Polygon([(-2, 222), (17, 222), (17, 230), *vloei([(17, 235), (12, 236), (11, 231), (8, 234), (9, 241), (13, 247), (10, 254), (5, 250), (4, 256), (5, 262), (1, 268)], 3), (-2, 268)]).buffer(0)
    for x, y in ho: a = math.degrees(math.atan2(x, -y)); R = math.hypot(x, y); straal(g, c, lambda h: [bk(h, translate(P, R, 0), 2.6, -2.6), schijf(h, R+13, 233, [(3, 0), (3, 1), (0, 1.6)], 2.6, HOUT)], (a,))
    # de kroonlijst met een kam van plankjes, het lage dak en de spits
    lijst_(64, 32, [(13, 215.6), (16, 216.4), (16, 219), (13, 220.4), (10, 221), (6, 222.4), (0, 224)], HOUT, 10.); vloer_47(g, O(74, 37), 214, 222, c, HOUT); knop = Polygon([(-3.4, 215), (-3.4, 206), (-2.4, 204), (-3.4, 201), (-2, 196), (0, 191), (2, 196), (3.4, 201), (2.4, 204), (3.4, 206), (3.4, 215)]); klein_ = unary_union([Polygon([(-5, 215), (-5, 211), (-3.4, 208), (-4.4, 204), (-2.4, 199.6), (0, 197), (2.4, 199.6), (4.4, 204), (3.4, 208), (5, 211), (5, 215)]).difference(Point(0, 204.6).buffer(1.2, 5))])
    def kam(h, b): [bk(h, translate(scale(klein_, 1.25, 1, origin=(0, 215)), s*b*.19, 0), .2, -2) for s in (-1, 1)]; bk(h, Polygon([(-b/2, 215.8), *vloei([(-b/2, 207), (-b*.36, 211), (-b*.24, 209), (-b*.12, 210), (0, 207), (b*.12, 210), (b*.24, 209), (b*.36, 211), (b/2, 207)], 3), (b/2, 215.8)]), 0, -1.8); [bk(h, (-b/2+(i+.5)*b/7-1, 214, -b/2+(i+.5)*b/7+1, 216.4), 1.6, .2) for i in range(7)]
    zijden_(g, c, 78, 39, kam); [straal(g, c, lambda h: bk(h, translate(rotate(knop, 0), math.hypot(x, y), 0), 1.6, -1.6), (math.degrees(math.atan2(x, -y)),)) for x, y in list(O(77, 38.6).exterior.coords)[:-1]]
    for i in range(8):
        a, e = list(O(75, 37.5).exterior.coords)[i], list(O(75, 37.5).exterior.coords)[(i+1) % 8]; A, B_ = (c+a[0], -a[1], 213.4), (c+e[0], -e[1], 213.4); dakvlak(g, [B_, A, (c+a[0]*.06, -a[1]*.06, 191), (c+e[0]*.06, -e[1]*.06, 191)], 1.6, LOOD)
    hals(g, c, 0, [(6, 194), (5, 192), (4.6, 188), (4, 186), (3.6, 178), (2.2, 174), (3.4, 170), (3.4, 163), (4.6, 161), (4, 159.6), (1.6, 158), (1.2, 140), (.2, 128)], LOOD)
    # de zwengel links en de kraan rechts
    steel(g, vloei([(822, 316), (810, 313), (800, 317), (795, 326), (800, 344), (808, 368), (811, 396), (808, 424), (799, 448), (786, 468)], 4), 4.4, 3, 0, 1, STAAL); liggend(g, 788, 466, 0, 238, [(3, 0), (4.4, 2), (7.4, 5), (7, 9), (3, 11), (.2, 11.6)], STAAL); liggend(g, 822, 316, 0, 270, [(8, 0), (8, 3), (5, 5), (4.6, 8)], STAAL)
    u = 40.; liggend(g, 912, 457, u, 90, [(8, -8), (8, 0), (6, 2), (3.6, 3), (3.6, 15), (6.6, 17), (6.6, 21), (4, 23), (4, 27)], BRONS); steel(g, vloei([(937, 455), (946, 454), (953, 458), (956, 464), (956, 473)], 4), 4, 3.2, u, 1, BRONS); stok(g, (942, u, 455), (942, u, 444), 1.4, 1.4, BRONS); stok(g, (935, u, 444), (949, u, 444), 1.5, 1.5, BRONS)


# --- Fig. 4: de kast van een wandklok ----------------------------------------------------------
def fig_4(g):
    c = 232.5; L = [(0, 751), (126, 811)]; k = zaag(B_182, 'kast', (232.5, 880), 290, 356, licht=0, s=1.1, niveau=.26, om=1); V = omtrek(k, c, 880).union(box(162, 800, 303, 960)); V = max(delen(V.intersection(unary_union([box(80, 690, 385, 829), box(139, 800, 326, 1070)]))), key=lambda d: d.area)
    lijf = V.intersection(box(100, 801, 365, 1070)).difference(box(80, 790, 157, 845)).difference(box(308, 790, 390, 845)); D = [d.simplify(.1) for d in delen(lijf) if d.area > 60]; [bk(g, d, 4, 0) for d in D]
    kast_ = box(159.4, 740, 305.6, 986).intersection(onder_dak(c, L, 5.2, 0)); bk(g, kast_, 24, 4); voor = lijf.difference(unary_union([Polygon([(c+7*math.sin(math.radians(45*i))*(1 if i % 2 == 0 else .36), 972-9*math.cos(math.radians(45*i))*(1 if i % 2 == 0 else .36)) for i in range(8)])])); [bk(g, d.simplify(.1), 28, 24) for d in delen(voor) if d.area > 60]
    # stijlen op de hoeken, met tanden onder het dak
    for x in (164, 301): bk(g, (x-4, 800, x+4, 836), 33, 24); [bk(g, (x-5, y, x+5, y+2.6), 34.4, 32) for y in range(802, 830, 5)]; hals(g, x, 29, [(.2, 846), (2.4, 843), (4, 839), (2.6, 836)], HOUT)
    # het dak met windveren, uitgezaagde boogjes en een roosje in den top
    zadeldak(g, c, L, 52, 0, 5., plank=8.7); [bk(g, d, 56, 52) for d in delen(strook_dak(c, L, -.6, 9))]; [bk(g, d, 57.4, 56) for d in delen(strook_dak(c, L, 5.6, 9))]; [bk(g, d, 57.4, 56) for d in delen(strook_dak(c, L, -.6, 1.6))]
    boogje = lambda s: Polygon([(c, 740), (c+s*68, 740), (c+s*68, 822), *[(c+s*a, y) for a, y in vloei([(66, 815), (58, 806), (46, 801.6), (32, 801.6), (20, 804), (11, 810), (7, 818), (3, 826), (0, 829)], 4)]]).buffer(0)
    bk(g, unary_union([boogje(-1), boogje(1)]).buffer(.1).difference(unary_union([Point(c+s*5.4, 814).buffer(1.8, 5) for s in (-1, 1)])).intersection(onder_dak(c, L, 8, 0)), 36, 32.4); hex_ = Polygon([(c+11*math.sin(math.pi/3*i), 791-12*math.cos(math.pi/3*i)) for i in range(6)]); bk(g, hex_, 39, 36); rand_78(g, hex_, 1.8, 39, 1.6); bloem(g, c, 791, 6.4, 6, 39, HOUT)
    for s in (-1, 1):
        for a, y in ((40, 787), (56, 795)): bk(g, (c+s*a-1.4, y-7, c+s*a+1.4, y+8), 38, 32)
    # de nokbekroning en de krullen op den voet van het dak
    n4 = omtrek(zaag(B_182, 'kastnok', (232.5, 735), 78, 56, licht=0, s=.6, niveau=.35, om=1), c, 735).difference(onder_dak(c, L, .6, 0)); [bk(g, d, 55, 51) for d in delen(n4) if d.area > 20]
    for s in (-1, 1): krul(g, c+s*9.4, 733, 6.4, s, 180 if s > 0 else 0, 1.3, .2, None, 55, HOUT); krul(g, c+s*22, 755, 5, -s, 0 if s > 0 else 180, 1.2, .22, None, 55, HOUT)
    voetjes = V.difference(onder_dak(c, L, .6, 0)).intersection(box(80, 770, 150, 830)).union(V.intersection(onder_dak(c, L, 9.2, 0)).intersection(box(80, 790, 164, 832)))
    for d in delen(voetjes):
        if d.area > 12: bk(g, d.simplify(.1), 55, 51); bk(g, spiegel_(d, c).simplify(.1), 55, 51)
    for s in (-1, 1): schijf(g, c+s*121, 799, [(4.6, 0), (4.6, 1.4), (3, 2), (1.6, .8), (0, 1.6)], 55, HOUT)
    # de wijzerplaat en het snijwerk onder aan de kast
    klok(g, c, 893, 53, 47, (29.6, 43.6), [(43, 24), (180, 27)], 29, 5, 1); bk(g, ring_(c, 893, 27.6, 29.4, 24), 29.6, 28.9, ZWART)
    for s in (-1, 1): krul(g, c+s*18, 1006, 10, -s, 90, 1.6, .2, None, 28, HOUT); krul(g, c+s*13, 1038, 5.4, s, 90, 1.2, .24, None, 28, HOUT); krul(g, c+s*81, 958, 5, -s, 90, 1.2, .24, None, 28, HOUT); schijf(g, c+s*88, 982, [(2.6, 0), (2.6, 1.6), (0, 2.6)], 28, HOUT)


# --- Fig. 5: een etagere -----------------------------------------------------------------------
def fig_5(g):
    c = 541.; R = lambda n, P, m=HOUT, u=0.: romp(g, c, n, P, m, u=u); T = [((143, 974.4), 980, 1001, 138), ((108.6, 898.4), 904, 920, 105), ((77.6, 817), 822.6, 841.6, 75), ((47.6, 736.6), 741.6, 756.6, 44.4)]
    for (r, y0), y1, y2, b in T:
        h_ = (y1-y0)/2; R(8, [(r-1.4, y0), *[(r-1.6+1.6*math.sin(t), y0+h_-h_*math.cos(t)) for t in (math.pi*i/8 for i in range(1, 8))], (r-1.4, y1), (b, y1+.6), (b, y2)]); w = b*.4142-3
        if w > 6: wanden(g, c, b, lambda h: [rand_78(h, box(-w, y1+2.4, w, y2-2), 1.8, 0, 1.8), rand_78(h, box(-w+3.4, y1+5.4, w-3.4, y2-5), 1.2, 0, 1)], (45, 135, 225, 315))
        k = min(9, (y2-y1)/2-1); m = (y1+y2)/2+.4
        def kop(h):
            bk(h, (-18 if b > 60 else -13, y1+.8, 18 if b > 60 else 13, y2), 1.6, -2); bk(h, (-7.6, m-7.6, 7.6, m+7.6), 3, 1.6); piramide(h, box(-5.4, m-5.4, 5.4, m+5.4), 3, 4, HOUT); b > 60 and [rand_78(h, box(min(s*20, s*w), y1+2.4, max(s*20, s*w), y2-2), 1.6, 0, 1.8) for s in (-1, 1) if w > 26]
        wanden(g, c, b, kop, VIER_)
    # de middenstijl in verdiepingen
    R(4, [(16.6, 1001), (16.6, 1041), (18, 1043), [(19, 1048), (24, 1053), (26.4, 1054)], (26.4, 1057), (25, 1058), (26.4, 1059), (26.4, 1101)]); R(4, [(14, 920), (14, 974.6)]); R(4, [(13, 841.6), (13, 884), (17, 887), (17, 893), (20, 896), (20, 898.4)]); R(4, [(11, 756.6), (11, 799), (13.6, 800), (14.4, 803), (14.4, 817)]); R(4, [(10.4, 667.6), (10.4, 736.8)])
    [wanden(g, c, b, lambda h: rand_78(h, box(-b+3, y0+3, b-3, y1-3), 1.6, -.2, 1.4), VIER_) for b, y0, y1 in ((14, 921, 974), (13, 842, 884), (11, 757, 799), (10.4, 684, 735), (26.4, 1062, 1100))]
    # het bovenste blad met zijn klossen
    R(8, [(23.6, 659.6), (24.4, 660.6), (24.4, 663), (23, 665), (18, 665.4), (18, 668)]); R(8, [(27, 653.4), (28, 655), (28, 657.4), (26, 659.4)]); straal(g, c, lambda h: bk(h, Polygon([(8, 668), (19.6, 668), (19.6, 674), *vloei([(14, 674), (15.6, 679), (12, 685)], 3), (8, 685)]).buffer(0), 3.4, -3.4), VIER_)
    # de vier voetstukken met een stijl, een paneel met sterren en een schoor naar buiten
    ster = lambda x, y: Polygon([(x+(8.6 if i % 2 == 0 else 6)*math.sin(math.pi*i/8), y-(8.6 if i % 2 == 0 else 6)*math.cos(math.pi*i/8)) for i in range(16)])
    def voet(h):
        r = 77.; romp(h, r, 4, [(9, 1001), (9, 1028), (11, 1029), (11, 1032), (9, 1033), (9, 1041), [(10, 1046), (14, 1051), (16.4, 1053.6)], (16.4, 1056.4), (15.4, 1057), (16.4, 1058), (16.4, 1101)], HOUT); wanden(h, r, 9, lambda q: rand_78(q, box(-7, 1003, 7, 1027), 1.6, -.2, 1.4), VIER_); v = box(16, 1001, 68.4, 1041).difference(unary_union([ster(29, 1015.6), ster(54, 1015.6), box(36.6, 1002, 46.4, 1004.6), box(36.6, 1025.6, 46.4, 1028.4)])); bk(h, v, 2, -2); [bk(h, (16, y, 68.4, y+3), 3.6, -3.6) for y in (1029, 1040)]; bk(h, (24, 1054, 62, 1101), 6, -6); bk(h, (24, 1052, 62, 1056.4), 8, -8)
        bk(h, Polygon([(130.6, 1001), (130.6, 1008), (124, 1010.6), (100, 1036), (99, 1043), (92, 1052), (85, 1052), (85, 1040), (95, 1037), (119, 1012), (119.4, 1007.6), (124, 1001)]).buffer(0), 3, -3); bk(h, Polygon([(86, 1001), (108, 1001), (89, 1022), (86, 1022)]).difference(Polygon([(91, 1005), (99, 1005), (91, 1014)])), 1.6, -1.6)
    straal(g, c, voet, VIER_)
    # de balusters onder het tweede blad, en de schoren onder de bladen
    bal_ = [(9.4, 975), (9.4, 967), (6, 966), (6.4, 963.6), (4.6, 962), (6.4, 960), (9.4, 956), (9, 951), (6.6, 943), (5.6, 939.4)]
    straal(g, c, lambda h: [romp(h, 77, 4, [(9.4, 967), (9.4, 974.6)], HOUT), romp(h, 77, 4, [(9.4, 920), (9.4, 924), (8, 926), (8, 935), (6.4, 938.6), (6, 939)], HOUT), hals(h, 77, 0, bal_, HOUT), wanden(h, 77, 8, lambda q: schijf(q, 0, 930, [(3.2, 0), (3.2, 1), (1.4, 2), (0, 2)], 0, HOUT), VIER_)], VIER_)
    def schoor(x0, y0, x1, y1): return Polygon([(x1-7, y1), (x1, y1), (x1, y1+4), (x1-5, y1+8), (x0+6, y0-9), (x0+6, y0-4), (x0, y0), (x0, y0-7), (x0+3, y0-9), (x1-8, y1+6)]).buffer(.01)
    def gaatje(x, y, r, b): v = Polygon([(x, y), (x+r, y), (x, y+r)]); return v.difference(unary_union([Point(x+3, y+3).buffer(1.2, 5), Point(x+r-6, y+2.6).buffer(1.2, 5), Point(x+2.6, y+r-6).buffer(1.2, 5), Polygon([(x+6, y+5), (x+r-10, y+5), (x+r-13, y+9), (x+10, y+9), (x+10, y+r-14), (x+6, y+r-11)])]).buffer(.01))
    straal(g, c, lambda h: [bk(h, v, 3, -3) for v in (schoor(14, 974, 66, 920), schoor(17, 896, 69, 841.6), schoor(13, 785, 38, 756.6))]+[bk(h, v, 1.6, -1.6) for v in (gaatje(14, 920, 28, 0), gaatje(13, 841.6, 34, 0))], VIER_)


# --- Fig. 6: een paal met een opschriftbord in klassieke vormen --------------------------------
def fig_6(g):
    c = 873.5; L = [(0, 686.6), (123, 707.4)]; V = Polygon([(778, 782.4), (778, 708), (c, 692), (969, 708), (969, 782.4)]); bk(g, V.buffer(-4, join_style=2), 2, -2, WIT)
    for s in (0, 1):
        def kant_(h): rand_78(h, V, 3.4, 5, 1.6, HOUT, 0); rand_78(h, V.buffer(-3.4, join_style=2), 2.4, 3.4, 1.4, HOUT, 0); rand_78(h, V.buffer(-6.4, join_style=2), 1.8, 1.8, 1.4, HOUT, 0)
        wanden(g, c, 0, lambda h: zet_x(h, c, kant_), (180*s,))
    # het lage dak met een kam van krullen, een palmet in den top en palmetten op de hoeken
    [bk(g, d, 13, -13) for d in delen(strook_dak(c, L, 0, 3))]; [bk(g, d, 10, -10) for d in delen(strook_dak(c, L, 3.2, 5.6))]; [bk(g, d, 8, -8) for d in delen(strook_dak(c, L, 5.8, 8))]; n6 = zaag(B_182, 'nok6', (873.5, 672), 24, 28, licht=0, s=.4, niveau=.45, om=1, effen=.15); h6 = zaag(B_182, 'hoek6', (991, 698), 18, 24, licht=0, s=.4, niveau=.4, effen=.15)
    for u in (10, -13): N_ = omtrek(n6, c, 672).difference(onder_dak(c, L, .3, 0)); bk(g, N_, u+3, u); [bk(g, w, u+(3.8 if u > 0 else 0), u-(0 if u > 0 else .8), klein=.4) for w in vlakjes(n6, c, 672, .7) if w.within(N_)]
    for m in (0, 1):
        f = lambda v: spiegel_(v, c) if m else v; H_ = omtrek(h6, 991, 698).difference(onder_dak(c, L, .3, 0)).intersection(box(983, 680, 999, 706.6)); [bk(g, f(H_), u+3, u) for u in (10, -13)]; [bk(g, f(w), 13.8, 13, klein=.3) for w in vlakjes(h6, 991, 698, .6) if w.within(H_)]
        for i in range(10):
            x = 890+9.6*i; y = 686.6+(x-c)*.169; q = [(x-4.8, y+.2), (x-4.8, y-2), *vloei([(x-3.6, y-4.4), (x-.4, y-5.6), (x+2.6, y-4), (x+3, y-1.4), (x+4.8, y-.4)], 3), (x+4.8, y+1.8)]; bk(g, f(Polygon(q).buffer(0)), 12.4, 10.4); bk(g, f(Point(x-.2, y-2.6).buffer(1.5, 6)), 13.2, 12.4)
        # de uitgezaagde steunen met wielen
        T = leg(zaag(B_182, 'steun6', (822, 797), 82, 30, licht=1, s=.4, niveau=.5, effen=.15, klein=1), 822, 797); S_ = Polygon([(795, 783), (866, 783), (866, 811), (846, 809), (797, 793)]); lat_ = LineString([(794, 791.6), (848, 810.6)]).buffer(1.2, cap_style=2); tak = [d for d in delen(T.intersection(Polygon([(803, 787.6), (858, 787.6), (846, 806)]).difference(Point(854.6, 801).buffer(11)))) if d.area > .8]
        bk(g, f(S_.difference(Point(854.6, 801).buffer(10, 14))), .8, -.8, NOTEN); [bk(g, f(d), 2, -2) for d in tak]; bk(g, f(lat_), 3.4, -3.4); bk(g, f(box(790, 782.6, 868, 785.6)), 4.4, -4.4)
        for x, y, r in ((790.4, 788.6, 7.2), (854.6, 801, 10.4)):
            bk(g, f(Point(x, y).buffer(r-.4, 14)), .9, -.9, NOTEN); bk(g, f(ring_(x, y, r*.78, r, 14)), 4, -4); bk(g, f(ring_(x, y, r*.62, r*.7, 12)), 2.6, -2.6); B = unary_union([rotate(translate(scale(Point(0, 0).buffer(1, 5), r*.16, r*.2), x, y-r*.36), 45*i, origin=(x, y)) for i in range(8)]); bk(g, f(B.difference(Point(x, y).buffer(r*.14, 5))), 2.4, -2.4)
    # de achtkante paal met een kelk van bladeren, ringen en een voetstuk
    bk(g, (c-6, 780, c+6, 792), 6, -6); P = [(12, 790), [(14, 803), (12.4, 816), (10, 826), (8.6, 831)], (12, 832), (13, 833), (13, 838), (11, 840), [(10.4, 842), (8.4, 848), (7, 856)], (8.4, 857), (8.4, 859), (7, 860), (8, 861.4), (8, 863.4), (6.4, 864.4), (7.6, 1041), (9, 1042), (9, 1044.6), (7.8, 1045.4), (7.8, 1048), (9.4, 1051), (13, 1054), (15.4, 1056), (15.4, 1058.6), (13, 1060.4), (13, 1068.6), (15, 1069.6), (15, 1072), (13, 1073), (13, 1146), (14.4, 1147), (16.2, 1148), (16.2, 1170)]; romp(g, c, 8, P, HOUT)
    for a in ACHT_: straal(g, c, lambda h: [bk(h, Polygon([*vloei([(9.6, 831), (11, 822), (14, 811), (19, 803), (22, 801)], 3), *vloei([(20, 806), (16.6, 814), (13, 825), (11.6, 831)], 3)]).buffer(0), 3 if a % 90 == 0 else 2, -3 if a % 90 == 0 else -2)], (a,)) if a not in (90, 270) else None
    wanden(g, c, 9.6, lambda h: [bloemblad(h, 0, 832, 34, 11, 0, 3, 0, 1, HOUT), bloemblad(h, -5, 830, 24, 8, -14, 2.4, 0, 1, HOUT), bloemblad(h, 5, 830, 24, 8, 14, 2.4, 0, 1, HOUT)], (0, 180)); wanden(g, c, 7.4, lambda h: bloemblad(h, 0, 857, 16, 6, 0, 2, 0, 1, HOUT), ACHT_); romp(g, c, 8, [(24, 1170), (24, 1173)], N)


def zet_x(h, c, doe):
    """Teken een voorkant die in plaatmaten is opgegeven op een vlak dat zijn nulpunt in de as x = c heeft."""
    w = Bouw(); w.X = 9e3; doe(Gevel(w, h.H)); h.b.d.append({'g': w.d, 'm': [1, 0, 0, -c, 0, 1, 0, 0, 0, 0, 1, 0]})


# --- Fig. 8: een kolom die ook kapstok is ------------------------------------------------------
def ramskop(h, y, k=1.):
    """Een bokkenkop die uit het vlak naar voren steekt, met gekrulde horens en een sik."""
    B = lambda a, b, r, s, m=HOUT: stok(h, (a[0]*k, a[1]*k, y+a[2]*k), (b[0]*k, b[1]*k, y+b[2]*k), r*k, s*k, m); B((0, -4, 17), (0, 6, 4), 9.4, 8.6); B((0, 4, 3), (0, 9, -1.4), 8.4, 7.8); B((0, 8, -2), (0, 16, 2.4), 7.8, 6.6); B((0, 15, 1.8), (0, 24, 8.6), 6.6, 4.8); B((0, 24, 8.6), (0, 26, 10), 4.8, 3.2); B((0, 17, 10), (0, 18, 21), 2.4, .5)
    for s in (-1, 1):
        B((s*5, 7, -5), (s*10, 5, -6), 1.6, 2.6); B((s*10, 5, -6), (s*16, 3, -4), 2.6, .4); B((s*4.6, 13.4, -2.6), (s*6.8, 14.6, -1.8), 1.7, 1.3, ZWART); B((s*1.8, 25, 8), (s*2, 26.4, 8.8), .9, .7, ZWART)
        P = [(s*3, 8, -8), (s*4, 8.6, -16), (s*5.6, 6, -23), (s*8.4, 1.4, -27.4), (s*11, -2, -26), (s*11.8, -2.6, -21)]; [B(p, q, 2.9-.44*i, 2.5-.44*i) for i, (p, q) in enumerate(zip(P, P[1:]))]


def fig_8(g):
    c = 366.6; staaf(g, c, 13, 826, 858); romp(g, c, 4, [(13, 857), (30, 865), (31, 866.6), (31, 869), (27, 870), (25, 873), (22.6, 875), (22.6, 878), (21, 880), (21, 959.6), (17, 960)], HOUT); romp(g, c, 8, [(17.6, 960), (17.6, 970), (18, 971), (18, 974), (14, 975.6), (13.4, 978), (13.4, 999), (14.6, 1000), (14.6, 1003)], HOUT)
    wanden(g, c, 21, lambda h: [kring(h, 0, 906, 16.6, [(0, 0), (0, 2.4), (1.4, 3.4), (3, 3.4), (4.4, 1.4), (4.4, 0)], 0, HOUT, 2), bk(h, Point(0, 906).buffer(12.4, 12), .8, -.4, NOTEN), ramskop(h, 904, .92), *[bk(h, Polygon([(s*21, 938), (s*18, 938), (s*18, 941), (s*13, 941), (s*13, 948), (s*10, 948), (s*10, 959.6), (s*21, 959.6)]), 1.6, 0) for s in (-1, 1)]], VIER_)
    # de schacht met een windende band
    hals(g, c, 0, [(13, 1300), (13, 1002)], HOUT, 1); n = 14; Q = [(c+13.1*math.sin(2*math.pi*i/n), 13.1*math.cos(2*math.pi*i/n), 1300-23.2*2*i/n) for i in range(int(297/46.4*n)+1)]
    for d in (0, math.pi): W = [(c+13.1*math.sin(2*math.pi*i/n+d), 13.1*math.cos(2*math.pi*i/n+d), 1299-46.4*i/n) for i in range(len(Q))]; [stok(g, a, b, .95, .95, NOTEN) for a, b in zip(W, W[1:])]
    # de ijzeren band met vier haken
    hals(g, c, 0, [(14.8, 1129), (15.2, 1127), (15.2, 1102), (14.8, 1100)], STAAL, 1); [hals(g, c, 0, [(15.8, y+1.4), (15.8, y-1.4)], STAAL, 1) for y in (1103, 1126)]
    straal(g, c, lambda h: [steel(h, vloei([(14, 1118), (15.6, 1108), (19, 1101), (25, 1099.6), (34, 1100), (40, 1096), (43, 1090), (45.6, 1088.6), (47.4, 1092), (46, 1094.4)], 4), 1.9, 1.5, 0, 1, STAAL), steel(h, vloei([(26, 1100), (32, 1103), (33.6, 1109), (29, 1112.4), (24.6, 1110), (25.6, 1106)], 4), 1.6, 1.2, 0, 1, STAAL)], VIER_)
    # de voet
    hals(g, c, 0, [(14, 1336), (12, 1332), (8.6, 1326), (8, 1320), (10, 1314), (14, 1311), (16.6, 1309), (17, 1306), (15, 1303), (13, 1300)], HOUT); hals(g, c, 0, [(20, 1350), (23, 1348), (24.4, 1344), (23, 1340), (19, 1337), (14, 1335)], HOUT)
    romp(g, c, 8, [(17, 1349), (17, 1358), (20, 1360), (20.6, 1361), (20.6, 1373.6), (18, 1375), (18, 1446), (20.6, 1449), (20.6, 1464), (17, 1466), (17, 1472), (24, 1477), (24, 1488), (35.6, 1499.4), (35.6, 1530)], HOUT); wanden(g, c, 18, lambda h: rand_78(h, box(-5.6, 1379, 5.6, 1443), 1.2, -.2, 1.1), ACHT_); romp(g, c, 8, [(50, 1530), (50, 1533)], N)


# --- Fig. 9: een console van een balkenzoldering ------------------------------------------------
def fig_9(g):
    V = Polygon([(195, 1112), (195, 1136), *vloei([(202, 1141), (210, 1138), (217, 1140), (219, 1147), (219, 1156)], 3), (226, 1158), *vloei([(231, 1166), (240, 1170)], 3), (240, 1201), (246, 1201), (246, 1220), *vloei([(252, 1228), (258, 1229), (264, 1224), (270, 1226), (276, 1234), (284, 1240)], 3), (287, 1241), (287, 1258), *vloei([(292, 1263), (298, 1265), (302, 1268)], 3), (302, 1243), (310, 1234), (315, 1230), (315, 1140), (306, 1131), (302, 1124), (302, 1112)]).buffer(0)
    bk(g, V, 13, -13); R = V.difference(box(300, 1100, 330, 1270)); rand_78(g, R, 3.4, 13, 3); W = R.buffer(-3.4, join_style=2).intersection(box(190, 1100, 291, 1197)); bk(g, W, 13.6, 13, NOTEN); bk(g, (244, 1197, 291, 1201), 16, 13); bk(g, (287.6, 1115, 291.4, 1201), 16, 13); bk(g, R.buffer(-6, join_style=2).intersection(box(249, 1204, 288, 1240)), 14.6, 13)
    # de dubbele krul met bladen
    for x, y, r, k, b in ((258, 1138, 15, -1, 30), (266, 1183, 13, 1, 210)): krul(g, x, y, r, k, b, 1.7, .22, None, 13.6, HOUT)
    steel(g, vloei([(271, 1131), (272.6, 1142), (268, 1154), (258, 1166), (254, 1178), (255, 1189)], 4), 2.4, 1.8, 13.6, 1, HOUT); [bloemblad(g, x, y, l, w, a, 2.6, 13.6, 1, HOUT) for x, y, l, w, a in ((246, 1130, 26, 8, 285), (238, 1126, 16, 6, 250), (262, 1160, 16, 6, 200), (258, 1168, 13, 5, 320), (274, 1168, 13, 5, 10), (270, 1126, 14, 5, 60), (246, 1152, 13, 5, 230))]
    prof = Polygon([(165, 1099.6), (302, 1099.6), (302, 1112), (177, 1112), *vloei([(176, 1108.6), (171, 1107), (168, 1104)], 3), (165, 1103)]).buffer(0); bk(g, prof, 22, -22); [bk(g, translate(scale(prof, 1, 1), 4*i, 0).intersection(box(160, a, 302, b)), 22+3-1.4*i, 22) for i, (a, b) in enumerate(((1099.6, 1103), (1106.4, 1108.4)))]
    # de achterzijde krijgt dezelfde rand
    rand = R.difference(R.buffer(-3.4, join_style=2)); bk(g, rand, -13, -16)


# --- Fig. 10 en 10a: een wegwijzer van zaagwerk en de voet van den paal -------------------------
def ruit_(x, y, r, ry=None): ry = ry or r; return Polygon([(x-r, y), (x, y-ry), (x+r, y), (x, y+ry)])


def fig_10(g):
    c = 541.; m = lambda P: [(2*c-x, y) for x, y in P]
    # het bord met een getanden onderrand, naar den paal toe versmald
    onder = [(439, 1312), *[q for i in range(4) for q in ((444+13*i, 1312.6), (450+13*i, 1319.6))][:-1], (483, 1312), (503, 1335), (503, 1378), (509, 1378), (509, 1371), (513, 1371), (513, 1374), (518, 1374), (518, 1398), (536, 1384)]; bord = Polygon([(439, 1186), (439, 1312), *onder[1:], *m(onder)[::-1], (2*c-439, 1186)]).buffer(0)
    tand = [box(448+12.35*i, 1201, 451.6+12.35*i, 1211) for i in range(16)]; bk(g, bord.difference(unary_union(tand)), 5, -5); [bk(g, t, 4, -4, NOTEN) for t in tand]; bk(g, (439, 1186, 643, 1190.6), 7.4, -7.4); bk(g, (439, 1191, 643, 1192.4), 6, -6); [bk(g, (x, 1180.6, x+5.4, 1186), 6, -6) for x in (472, 604.6)]
    lijn_ = [box(454, 1217.6, 628, 1222), box(454, 1290, 628, 1294.4), box(446, 1227, 450.4, 1285), box(631.6, 1227, 636, 1285)]+[box(x, y, x+21, y+14).difference(box(x+8, y+4, x+14, y+10)) for x in (446, 615) for y in (1226, 1272)]+[box(454, 1218, 458.4, 1230), box(623.6, 1218, 628, 1230), box(454, 1282, 458.4, 1294), box(623.6, 1282, 628, 1294)]; v = unary_union(lijn_)
    for u, d in ((5, 1), (-5, -1)): bk(g, v, max(u, u+d*.8), min(u, u+d*.8), NOTEN)
    bk(g, leg(zaag(B_182, 'letters', (540, 1256), 140, 22, licht=0, s=.35, niveau=.78, klein=.6, effen=.1), 540, 1256), 5.7, 5, ZWART, klein=.4)
    # de zonnebloem van zaagsneden boven den paal
    ray = [rotate(box(538.4, 1334-31, 543.6, 1334-18), a, origin=(c, 1334)) for a in range(22, 339, 24) if not 40 < a < 0]; hart = [ruit_(c+(i-j)*5.6, 1334+(i+j)*5.6, 4) for i in range(-2, 3) for j in range(-2, 3) if math.hypot((i-j)*5.6, (i+j)*5.6) < 14]
    for u, d in ((5, 1), (-5, -1)): [bk(g, q, max(u, u+d*.7), min(u, u+d*.7), NOTEN) for q in ray+hart]
    # de twee stijlen met ruitvormige einden
    P = [(429, 1114.6), (438.4, 1124), (434, 1130), (444, 1141.6), (440, 1147), (445.4, 1147), (445.4, 1180), (442, 1184), (442, 1319), (438, 1321), (438, 1327), (436, 1329), (444, 1337), (438, 1343), (441, 1348), (441, 1354), (435, 1358), (438.6, 1362), (429, 1371.6)]; stijl = Polygon([*P, *[(858-x, y) for x, y in P[::-1]]]).buffer(0); O = [ruit_(429, 1125, 3.4), ruit_(429, 1137.4, 2.8), ruit_(422.6, 1143.6, 3), ruit_(435.4, 1143.6, 3), ruit_(429, 1150, 3), ruit_(422, 1155.6, 2.8), ruit_(436, 1155.6, 2.8), ruit_(429, 1163.6, 4.4), ruit_(429, 1175, 4.4), ruit_(429, 1334, 4.6), ruit_(421.4, 1341, 2.4), ruit_(436.6, 1341, 2.4), ruit_(429, 1348.6, 3.8), ruit_(429, 1361.6, 3.8)]
    for s in (0, 1): f = lambda v: spiegel_(v, c) if s else v; bk(g, f(stijl.difference(unary_union(O))), 8, -8); [bk(g, f(box(a, 1211, a+3.4, 1304)), 8.8, -8.8, NOTEN) for a in (418.4, 436)]
    # de opengewerkte topgevel
    T = Polygon([(490, 1186), (c, 1134), (592, 1186)]); lat = unary_union([LineString([(c+k*14-60, 1186+60), (c+k*14+90, 1186-90)]).buffer(1.7, cap_style=2) for k in range(-9, 10)]+[LineString([(c+k*14+60, 1186+60), (c+k*14-90, 1186-90)]).buffer(1.7, cap_style=2) for k in range(-9, 10)]).intersection(T); rand = T.difference(T.buffer(-3.4, join_style=2)); kr = unary_union([translate(ruit_(0, 0, 4.4), x, y) for s in (-1, 1) for x, y in ((c+s*15, 1146), (c+s*28.6, 1159))]); bk(g, unary_union([rand, lat, kr.difference(T.buffer(-1))]).buffer(.05), 3.4, -3.4)
    N_ = Polygon([(531.6, 1118), (536, 1123), (538.4, 1121), (537, 1112), (535.4, 1110), (c, 1104.6), (546.6, 1110), (545, 1112), (543.6, 1121), (546, 1123), (550.4, 1118), (550.4, 1138), (c, 1130), (531.6, 1138)]); bk(g, N_, 4.6, -4.6); bk(g, box(c-2.2, 1124, c+2.2, 1186), 4.4, -4.4)
    # de paal met banden en een blok met een geveltje
    romp(g, c-1, 4, [(19.6, 1407), (19.6, 1408), [(20, 1411), (24, 1415), (27, 1417)], (27, 1429), (23, 1433), (21, 1439), (19.6, 1440), (19.6, 1441)], HOUT); staaf(g, c-1, 19.6, 1384, 1408); staaf(g, c-1, 19.6, 1440.4, 1498); romp(g, c-1, 4, [(19.6, 1497), (21, 1499), (20, 1508), (17, 1512), (17, 1516), (19.6, 1519), (19.6, 1534)], HOUT)
    romp(g, c-1, 4, [(24.6, 1489), (24.6, 1497), (20, 1498)], HOUT); wanden(g, c-1, 19.6, lambda h: [bk(h, Polygon([(-24.6, 1489), (0, 1466), (24.6, 1489), (24.6, 1467), (19.6, 1467), (19.6, 1472), (0, 1455), (-19.6, 1472), (-19.6, 1467), (-24.6, 1467)]).difference(Polygon([(-30, 1455), (0, 1455), (0, 1456), (-19.6, 1467), (-30, 1467)])).intersection(box(-24.6, 1465, 24.6, 1489)), 5, 0), bk(h, Polygon([(-24.6, 1492), (-24.6, 1488), (0, 1466), (24.6, 1488), (24.6, 1492)]).difference(Polygon([(-15, 1489), (0, 1475), (15, 1489)])), 6.4, 0)], VIER_)


def fig_10a(g):
    c = 157.6; staaf(g, c, 26.6, 1129, 1217); bk(g, box(c-26.6, 1125, c+26.6, 1129.4).intersection(Polygon([(c-30, 1130), (c-30, 1127), *vloei([(c-18, 1125), (c-6, 1128), (c+8, 1125.4), (c+20, 1127.6)], 3), (c+30, 1126), (c+30, 1130)])), 26, -26, KOPS)
    romp(g, c, 4, [(26.6, 1210), (34, 1211), (34, 1217), (30, 1219), (28.6, 1222), (28.6, 1225), (31, 1226), (31, 1229.6), (28.6, 1231), (28.6, 1234), (33.6, 1237), (33.6, 1249), (31, 1249.4)], HOUT); staaf(g, c, 31, 1249, 1271); staaf(g, c, 30, 1271, 1441, 32); romp(g, c, 4, [(32, 1440), (43.6, 1449), (43.6, 1450)], HOUT); staaf(g, c, 43.6, 1449.4, 1517)
    def kant(h):
        A = [LineString([(s*36, 1217), (-s*10, 1165)]).buffer(4.6, cap_style=2) for s in (-1, 1)]; X = unary_union([*A, box(-34, 1207, 34, 1217)]).intersection(box(-34, 1165, 34, 1217)); bk(h, A[0].intersection(box(-34, 1165, 34, 1217)), 10, 0); [bk(h, d, 9, 0) for d in delen(X.difference(A[0].buffer(.1)))]; bk(h, Polygon([(-22, 1207), (0, 1184), (22, 1207)]).difference(unary_union([box(-8, 1197, 8, 1208), box(-4, 1191, 4, 1198)])), 6, 0)
        [bk(h, (min(s*27, s*34), 1167, max(s*27, s*34), 1210), 7.4, .2) for s in (-1, 1)]
    wanden(g, c, 26.6, kant, VIER_); wanden(g, c, 31, lambda h: [bk(h, (a, 1249, e, 1271), 2.6, 0) for a, e in ((-33.6, -17.6), (-12.6, -2.6), (2.6, 12.6), (17.6, 33.6))], VIER_); vloer_47(g, box(-52, -52, 52, 52), 1517, 1520, c, N)


# --- Fig. 11a en 11b: stukken van een bloemenstandaard ------------------------------------------
def struik(g, x, y, u, k):
    """Een heel eenvoudige bos planten: hangende bladen in twee kransen en enkele lange sprieten."""
    gewas(g, x, y, u, k, 11); gewas(g, x, y+3*k, u, k*1.4, 9); straal(g, x, lambda h: steel(h, vloei([(1*k, y), (5*k, y-20*k), (12*k, y-38*k)], 3), .9*k, .15*k, 0, 1, GR), tuple(range(15, 375, 60)), u); straal(g, x, lambda h: steel(h, vloei([(1*k, y), (2*k, y-24*k), (5*k, y-46*k)], 3), .9*k, .15*k, 0, 1, GR), (50, 170, 290), u)


def fig_11a(g):
    c = 776.; romp(g, c, 4, [(50, 1257), (51.4, 1258.4), (51.4, 1262), (47, 1264)], HOUT, hol=8.); romp(g, c, 4, [(46, 1263), (46, 1287), (51, 1289), (51, 1294), (46, 1297), (42, 1297.4)], HOUT, hol=None); romp(g, c, 4, [(42, 1259.6), (42, 1263)], GROND); wanden(g, c, 46, lambda h: [bk(h, (-46, 1264, 46, 1287), .6, -.2, NOTEN), *[bk(h, ring_(x, 1275.5, 7, 9.4, 8), 2.4, .5) for x in (-36, -18, 0, 18, 36)], *[bk(h, ruit_(x, 1275.5, 4.4), 2, .5) for x in (-36, -18, 0, 18, 36)], *[bk(h, ruit_(x, y, 3), 2, .5) for x in (-27, -9, 9, 27) for y in (1268, 1283)], *[bk(h, (-46, y, 46, y+1.6), 2.6, .4) for y in (1264, 1285.4)]], VIER_)
    # de stijl met afgeschuinde punten, en vier uitgezaagde consoleborden
    romp(g, c, 4, [(13, 1297), (13, 1446), (5, 1455), (.3, 1459)], HOUT); wanden(g, c, 13, lambda h: [bk(h, Polygon([(-11.6, a), (0, a-9 if a > 1310 else a), (11.6, a), (11.6, e), (0, e+9), (-11.6, e)]).buffer(-1.6, join_style=2), 1.8, 0) for a, e in ((1299, 1327), (1366, 1436))]+[bk(h, ruit_(0, 1347, 6, 11), 1.8, 0)], VIER_)
    B = Polygon([(12.6, 1297), (43, 1297), (43, 1302), *vloei([(39, 1306), (41, 1312), (37, 1318), (38, 1325), (33, 1329), (28, 1325), (25, 1330)], 3), (25, 1356), *vloei([(23, 1361), (18, 1365), (18.6, 1371)], 3), (18.6, 1455), (12.6, 1455)]).buffer(0).difference(unary_union([Point(29, 1310).buffer(4.4, 8), Point(21, 1303).buffer(2.4, 6), Polygon([(17, 1322), (21, 1326), (21, 1350), (17, 1346)])])); straal(g, c, lambda h: [bk(h, B, 3, -3), kring(h, 29, 1310, 6.4, [(0, 0), (0, 1.2), (1.6, 1.2), (2, 0)], 3, HOUT, 2)], VIER_); struik(g, c, 1258, 0, 2.2)


def fig_11b(g):
    A = 32.; t = math.radians(A); h0 = (886., 40.); r = lambda l: (h0[0]+l*math.cos(t), h0[1]-l*math.sin(t)); s_ = lambda l: (h0[0]-l*math.sin(t), h0[1]-l*math.cos(t)); a, b = r(124), s_(128); d = (a[0]+b[0]-h0[0], a[1]+b[1]-h0[1]); V = Polygon([(x, -u) for x, u in (h0, a, d, b)]); lijst_ = lambda P, m=HOUT, dik=8.: ringlijst(g, V, P, m, dik)
    vol = lambda e, y0, y1, m=HOUT: vloer_47(g, V.buffer(e, join_style=2), y0, y1, 0, m); vol(4, 1480, 1492, N); vol(0, 1456, 1480, N); lijst_([(4, 1480), (2, 1477), (0, 1476)], N); lijst_([(14, 1445), (16, 1447), (16, 1450), (12, 1452), (9, 1455), (3, 1457), (0, 1458)], N, 40.); vol(-3, 1444.6, 1457, N)
    vol(-2, 1372, 1411); lijst_([(5, 1361), (6, 1362.6), (6, 1367), (3, 1369), (1, 1372), (-1, 1373)], HOUT, 9.); lijst_([(0, 1407), (3, 1409), (7, 1411), (8, 1413), (8, 1417), (4, 1419), (0, 1420)], HOUT, 30.); vol(-9, 1366, 1372, GROND)
    kr = zaag(B_182, 'bak1', (861, 1388.5), 30, 20, licht=1, s=.35, niveau=.5, klein=.6, effen=.12)
    def paneel(h, L):
        n = round(L/31); w = L/n; rand_78(h, box(1, 1374, L-1, 1407.6), 2.4, -2, 4)
        for i in range(n): x = (i+.5)*w; bk(h, (i*w+3.4, 1377, (i+1)*w-3.4, 1404.6), -.4, -2, NOTEN); [bk(h, q, 1.4, -.5) for q in delen(leg(kr, x, 1391, .92, 0, 1.24)) if q.area > .8]; bk(h, (i*w-1.6, 1376, i*w+1.6, 1405), 2, -2) if i else None
    op_vlak(g, h0, a, paneel); op_vlak(g, b, h0, paneel)
    # de pootjes: een kop met een krul en een klauw
    P = Polygon([(-8, 1420), (8, 1420), *vloei([(11, 1424), (12, 1429), (8, 1433), (5, 1434), (6, 1438), (10, 1441), (11, 1444.6)], 3), (-6, 1444.6), *vloei([(-4, 1438), (-7, 1432), (-9, 1426)], 3)]).buffer(0)
    for q, w in ((h0, -A/1+13), (a, 90-A+13), (b, 270-A+13)): straal(g, q[0], lambda h: [bk(h, translate(P, -12, 0), 7, -7), *[schijf(h, -5, 1427, [(4, 0), (4, 1.4), (2.4, 2.4), (0, 2.6)], 7, HOUT)]], (w,), q[1])
    m = ((a[0]+b[0])/2, (a[1]+b[1])/2); struik(g, m[0]-20, 1366, m[1]+22, 1.7); struik(g, m[0]+34, 1366, m[1]-6, 1.5)


@blad(B_182, 'Varia', (-28, 14), 1595)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_8, fig_9, fig_10, fig_10a, fig_11a, fig_11b): f(g)
