"""Gugel, plaat IV.63: reservoirgebouw en paviljoen. Het achthoekige waterreservoir op een stenen onderbouw, van buiten en doorgesneden, en een open paviljoen met zijn plattegrond en twee binnenhoeken op grotere maat.

Het reservoir is een keer getekend om de as x = 0, in de hoogtematen van fig. 1; met D staat alleen de achterste helft er, voor de doorsnede van fig. 1a.
Het paviljoen staat in de maten van fig. 2, met de voorste stijlen op diepte 0. De binnenhoeken zijn in perspectief getekend en staan hier als echte hoek, een stuk gedraaid.
"""
from i_191_wachthuisje_en_paviljoen import *
from i_162_klokketorens import klok

B_201 = '235L'
T8, C8 = math.tan(math.pi/8), math.cos(math.pi/8)
VOL = [45*i for i in range(8)]


# ---- Het reservoirgebouw: hulpen voor de achthoek ----
def zijden_201(q, A, doe, D=0):
    """Teken doe(h, K) op elke zijde van de achthoek met de afstand A tot de as; bij de halve achthoek op drie hele en twee halve zijden."""
    if not D: return wanden(q, 0, A, lambda h: doe(h, ONEIND), VOL)
    wanden(q, 0, A, lambda h: doe(h, ONEIND), (135, 180, 225)); wanden(q, 0, A, lambda h: doe(h, box(0, -9e3, 9e3, 9e3)), (90,)); wanden(q, 0, A, lambda h: doe(h, box(-9e3, -9e3, 0, 9e3)), (270,))


def hoeken_201(D): return [112.5, 157.5, 202.5, 247.5] if D else [22.5+45*i for i in range(8)]


def veeg(q, weg, P, mat):
    """Een vorm P = [(afstand naar buiten, y), ...] langs de looplijn, in verstek op de hoeken."""
    w = [(x, -u) for x, u in weg]; n = [(-(b[1]-a[1])/math.dist(a, b), (b[0]-a[0])/math.dist(a, b)) for a, b in zip(w, w[1:])]; prof = [round(v, 2) for a, y in list(Polygon([(a, q.H-y) for a, y in P]).buffer(0).exterior.coords)[:-1] for v in (a, y)]
    M = [n[0], *[tuple((e+f)/(1+a[0]*b[0]+a[1]*b[1]) for e, f in zip(a, b)) for a, b in zip(n, n[1:])], n[-1]]
    for i, (a, b) in enumerate(zip(w, w[1:])): q.zet(mat, 3, [round(v, 3) for v in (*a, *M[i])], [round(v, 3) for v in (*b, *M[i+1])], prof)


def ring8(q, r, P, mat=HOUT, dik=6., D=0):
    """Een lijst rondom de achthoek, of om de achterste helft."""
    if not D: return romp(q, 0, 8, [(r+a, y) for a, y in P], mat, hol=dik)
    t = r*T8; veeg(q, [(-r, 0), (-r, -t), (-t, -r), (t, -r), (r, -t), (r, 0)], [*P, (min(a for a, _ in P)-dik, P[-1][1]), (min(a for a, _ in P)-dik, P[0][1])], mat)


def dak8(q, P, b, h, D=0, vorm='recht'):
    """Leien op de achthoek langs het silhouet P = [(afstand tot de as, y), ...]; bij de helft met het beschot aan de binnenkant in het zicht."""
    if not D: return leidak(q, 0, [(r, r*T8, y) for r, y in P], b, h, vorm, LEI, VOL, onder=2.)
    for hoek, w0, w1 in ((90, 0, 1), (135, -1, 1), (180, -1, 1), (225, -1, 1), (270, -1, 0)):
        s, c = math.sin(math.radians(hoek)), math.cos(math.radians(hoek)); pt = lambda r, y, w: (r*s+w*r*T8*c, r*c-w*r*T8*s, y)
        for (r0, y0), (r1, y1) in zip(P, P[1:]): dakschild(q, [pt(r0, y0, w0), pt(r0, y0, w1), pt(r1, y1, w1), pt(r1, y1, w0)], b, h, LEI, vorm, 2., beschot=HOUT, buiten=(s, c))


# ---- De stenen onderbouw ----
MUUR_1, HOUT_1, GOOT_1, TROMMEL = 133., 161., 200., 109.                       # afstanden van de zijden tot de as: muur, houten verdieping, goot en trommel
GROND_1 = 866.
KOEPEL = [(17, 285), (34, 290), (54, 299), (72, 312), (87, 328), (98, 346), (104, 362), (108, 380), (109, 398)]


def boogwand(h, K):
    """Een zijde van de onderbouw: de rondboog met om en om vlakke en gebosseerde stenen, de sluitsteen, lagen daarnaast en een strook metselwerk erboven."""
    b = zet_op(h, K); r = 32.6; sector = lambda a0, a1, r0, r1: Polygon([(r0*math.cos(t), 745-r0*math.sin(t)) for t in (math.radians(a0+(a1-a0)*i/8) for i in range(9))]+[(r1*math.cos(t), 745-r1*math.sin(t)) for t in (math.radians(a1-(a1-a0)*i/8) for i in range(9))])
    open_ = unary_union([sector(0, 180, .1, r), box(-r, 744.9, r, 760)]); W = box(-55, 680, 55, 758)
    for a0, a1, r1, u in ((0, 10, 49, 2), (10.6, 33, 47, 0), (33.6, 56, 53, 3), (56.6, 67, 48, 0)):
        for x0, x1 in ((a0, a1), (180-a1, 180-a0)):
            v = sector(x0, x1, r, r1).intersection(W); b(v, u, -24, N)
            if r1 == 47: b(sector(x0+4, x1-4, r+3, r1-3), .9, -.1, N)                # de cannelures op de vlakke stenen
    sluit = Polygon([(-23, 680.4), (23, 680.4), (12.4, 714.4), (-12.4, 714.4)]).difference(open_); b(sluit, 5, -24, N); b(sluit.buffer(-2.4, join_style=2), 6, 4.9, N)
    vol = unary_union([sector(0, 180, .1, 48.4), sector(33, 57, 0, 53.8), sector(123, 147, 0, 53.8), Polygon([(-24, 679), (24, 679), (13, 716), (-13, 716)])]); Y = [680, 695, 710.5, 726, 741.5, 758]
    for i, (y0, y1) in enumerate(zip(Y, Y[1:])):
        naad = [-55, *([-38, 38] if i % 2 else [-47, 47] if i < 4 else []), 55]
        for a, e in zip(naad, naad[1:]): b(box(a+.3, y0+.3, e-.3, y1-.3).difference(vol.union(open_)), -.4, -24, N)
    b(W.difference(unary_union([open_, vol.buffer(-.6)])), -1, -23, MORTEL); b(vol.difference(open_).buffer(-.4), -1.2, -23, MORTEL)
    stenen_h(h, box(-54.6, 632, 54.6, 664).intersection(K), 4.6, 12, -1, 3, BAK, .5, 632); b((-54.8, 632, 54.8, 666), -5, -24, BAK); [b((x, 648, x+w, 664.4), .6, -3, N) for x, w in ((-54.6, 13), (41.6, 13))]


def pijlerplan(g_=0.):
    """De plattegrond van een hoekpijler, met de steunbeer naar voren: (x, diepte), g_ rondom breder."""
    R = MUUR_1/C8; c, s = C8, math.sin(math.pi/8); arm = lambda t: Polygon([(0, -R), (t*c*22.4, -R+s*22.4), (t*(c*22.4-s*24), -R+s*22.4+c*24), (0, -R+24/c)]).buffer(.05)
    return unary_union([arm(1), arm(-1), box(-16.5, -170, 16.5, -R+14)]).buffer(g_, join_style=2)


def pijler(q, tot=GROND_1):
    """Een hoekpijler tot de aanzet van de bogen, met de gebosseerde banden, en daarboven de steunbeer met de krulconsole en de houten klos onder de overkraging."""
    for y0, y1, w in ((752, 754, 3), (754.1, 758, 5.6), (758.1, 760, 3), (760.1, 764, 0), (764.1, 766.4, 1.6), (766.5, 778, 0), (778.6, 794.6, 1.8), (795.2, 808.6, 0), (809.2, 824, 1.8), (824.6, 838, 0), (838.1, 842, 2.4), (842.1, 866, 4.4)):
        if y0 < tot: vloer_47(q, pijlerplan(w), y0, min(y1, tot), 0, N)
    R = MUUR_1/C8; krul_ = Polygon([(R-12, 684), (R+6, 684), (R+7, 696), (R+4, 708), (R+5, 719), (R+10, 728), (R+18, 731), (R+25, 736), (R+28, 743), (R+26, 751.9), (R-12, 751.9)])
    straal(q, 0, lambda h: (bk(h, krul_, 12, -12, N), bk(h, ringvlak(R+17.6, 742, 7, 4.6, 6), 13.4, -13.4, N), bk(h, rondje(R+17.6, 742, 2.4, 5), 13.6, -13.6, N), bk(h, ringvlak(R+1, 703, 4.6, 2.8, 5), 13, -13, N)), (0,)); [bk(q, (x-1.4, 700, x+1.4, 726), R+7, R, N) for x in (-6, 0, 6)]
    vloer_47(q, box(-10.6, -R-6, 10.6, -R+12), 632, 664, 0, N)
    straal(q, 0, lambda h: bk(h, [(R+6, 662), (R+9, 652), (R+15, 643), (R+24, 637), (R+31, 634), (R+31, 628), (R+6, 628)], 6, -6, HOUT), (0,)); straal(q, 0, lambda h: bk(h, [(R+5.9, 665), (R+12, 664), (R+12, 661), (R+5.9, 660)], 8, -8, N), (0,))
    x, u = 0, HOUT_1/C8+8; q.zet(HOUT, 9, x, round(q.H-624.6, 1), [5, 5, 5, -u, 5]); vloer_47(q, box(-4, -u, 4, -u+12), 621, 628, 0, HOUT)


def onderbouw(q, D=0):
    zijden_201(q, MUUR_1, boogwand, D); om_54(q, 0, 0, hoeken_201(D), lambda p: pijler(p, 792 if D else GROND_1))
    ring8(q, MUUR_1, [(0, 664), (12, 666), (14, 667.4), (14, 670), (9, 672), (9, 674.6), (6, 676), (6, 678.6), (3, 680), (0, 681)], N, 22, D)
    if D: return
    vloer_47(q, Point(0, 0).buffer(150/C8, quad_segs=2), 862, 866, 0, N)


# ---- De houten verdieping ----
def houtwand(h, K):
    """Een zijde van de houten verdieping: vijf vakken tussen stijlen, met een lucht in elk vak, kruisen onderaan en een groot kruis in het midden."""
    b = zet_op(h, K); S_ = [(-66.6, 6), (-44, 7), (-20, 4.6), (15.4, 4.6), (37, 7), (60.6, 6)]
    for x, w in S_: b((x, 463, x+w, 619), 2, -6); b((x+1.4, 466, x+w-1.4, 616), 2.8, 1.9)
    for i, ((x, w), (e, _)) in enumerate(zip(S_, S_[1:])):
        a = x+w; m = (a+e)/2; n = max(2, round((e-a)/7)); s = (e-a)/n; gat = box(m-1.4, 542, m+1.4, 578)
        for j in range(n): b(box(a+j*s+.3, 463, a+(j+1)*s-.3, 588).difference(gat if i != 2 else Polygon()), -1.6, -5)
        b(box(a, 463, e, 618).difference(gat if i != 2 else Polygon()), -4.4, -6)
        for y0, y1, u in ((509, 515.4, 1), (533, 537.6, .6), (586, 590.6, 1), (614.6, 619, 1)): b((a, y0, e, y1), u, -4.5)
        kruis = lambda y0, y1, d: unary_union([LineString([(a-9*(e-a)/(y1-y0), y0-9), (e+9*(e-a)/(y1-y0), y1+9)]).buffer(d), LineString([(a-9*(e-a)/(y1-y0), y1+9), (e+9*(e-a)/(y1-y0), y0-9)]).buffer(d)]).intersection(box(a, y0, e, y1))
        if i == 2:
            b(kruis(537.6, 586, 2.2), .2, -4.5)
            for t in (-1, 1): p = box(min(t*2, t*13.6)-2.3, 592, max(t*2, t*13.6)-2.3, 613); b(p, -.6, -4.5); b(p.buffer(-2.4, join_style=2), .4, -.7, NOTEN)
        else: b(kruis(590.6, 614.6, 1.5), .2, -4.5)
    n = 13; w = 2*66.4/n; rand = Polygon([(-66.6, 625), (66.6, 625), (66.6, 629)]+[p for i in range(n) for p in ((66.4-i*w-w*.18, 629), (66.4-i*w-w*.26, 631.6), (66.4-i*w-w*.5, 634), (66.4-i*w-w*.74, 631.6), (66.4-i*w-w*.82, 629))]+[(-66.6, 629)]); b(rand, 6.4, 4)


def goothek(h, K, voor=0):
    """De afhangende rand onder de goot: planken met half uitgezaagde balusters en een golvende onderkant; aan de voorkant vrij van de wijzerplaat."""
    b = zet_op(h, K); n = 16; w = 165.6/n; prof = [(1.2, 459), (1.2, 463), (2.2, 465), (2.2, 467), (1.1, 468.6), (1.1, 472), (2.4, 476), (2.6, 479), (1.4, 482), (1.1, 484), (1.1, 487), (1.8, 488.4), (1.1, 490)]
    for i in range(n):
        a, e = -82.8+i*w, -82.8+(i+1)*w
        if voor and a < 38 and e > -38: continue
        P = [(a+t, y) for t, y in prof]+[(a+.3, 490.6), (a+w*.2, 492.6), (a+w*.5, 494), (e-w*.2, 492.6), (e-.3, 490.6)]+[(e-t, y) for t, y in prof[::-1]]; b(Polygon(P), 1, -1.6)
    for d, e in ([(-82.8, -38), (38, 82.8)] if voor else [(-82.8, 82.8)]): b((d, 456, e, 460), 1.6, -2.4)


def dakrand(q, D=0):
    """De goot met de afhangende rand, de hoekstukken en de schoren onder het overstek."""
    ring8(q, GOOT_1, [(0, 450.4), (4, 451.4), (4, 454), (2, 455), (2, 457.6), (0, 458)], HOUT, 10, D); zijden_201(q, GOOT_1, goothek, D) if D else (wanden(q, 0, GOOT_1, lambda h: goothek(h, ONEIND), VOL[1:]), wanden(q, 0, GOOT_1, lambda h: goothek(h, ONEIND, 1), (0,)))
    R = GOOT_1/C8; oor = [schuif_(schaal_(d, -1, 1, origin=(368, 0)), R-368, 0) for d in lijnwerk(B_201, 'oor', (364, 424, 383, 452.4), dik=.5, klein=2)]; straal(q, 0, lambda h: [bk(h, d, 2.4, -2.4, HOUT) for d in oor], hoeken_201(D))
    straal(q, 0, lambda h: (bk(h, (HOUT_1/C8-6, 457, R-3, 463), 3, -3, HOUT), bk(h, LineString([(HOUT_1/C8, 493), (R-10, 460)]).buffer(2.2), 2, -2, HOUT)), hoeken_201(D))
    straal(q, 0, lambda h: (bk(h, (HOUT_1-6, 457, GOOT_1-2, 462), 2.6, -2.6, HOUT), bk(h, LineString([(HOUT_1, 488), (GOOT_1-10, 460)]).buffer(1.8), 1.8, -1.8, HOUT)), (135, 180, 225) if D else VOL[1:])


def trommelrand(h, K):
    """Het opengewerkte hekje aan de voet van de koepel: kruisen en ruiten om en om."""
    b = zet_op(h, K); n = 8; w = 90/n; b((-45.4, 398, 45.4, 401), 2.6, -1); b((-45.4, 414.6, 45.4, 418), 2.6, -1); b((-45.4, 401, 45.4, 414.6), -.6, -1.6, NOTEN)
    for i in range(n):
        x0, x1 = -45+i*w, -45+(i+1)*w; m = (x0+x1)/2; vak = box(x0+.7, 401, x1-.7, 414.6)
        v = unary_union([LineString([(x0, 401), (x1, 414.6)]).buffer(.9), LineString([(x0, 414.6), (x1, 401)]).buffer(.9)]) if i % 2 else Polygon([(m, 402), (x1-1, 407.8), (m, 413.6), (x0+1, 407.8)]).difference(Polygon([(m, 404.6), (x1-2.8, 407.8), (m, 411), (x0+2.8, 407.8)]))
        b(v.intersection(vak), 1.4, -.7)
    for x in [-45+i*w for i in range(n+1)]: b((x-.7, 401, x+.7, 414.6), 1.8, -.7)


def kapwerk(q, D=0):
    """Het lage dak, de trommel, de leien koepel en de ijzeren top."""
    ring8(q, HOUT_1, [(0, 617), (6, 618), (8, 619.6), (8, 624), (3, 625.4), (2, 627), (0, 628)], HOUT, 34, D); zijden_201(q, HOUT_1, houtwand, D); dakrand(q, D)
    dak8(q, [(TROMMEL+1, 417), (GOOT_1+1, 451.6)], 10.4, 6.4, D); dak8(q, KOEPEL, 10.4, 6.4, D); hoek = hoeken_201(D)
    for P, r in (([(TROMMEL+1, 417), (GOOT_1+1, 451.6)], 1.8), (KOEPEL, 1.7)): dakrib(q, 0, [(a, a*T8, y) for a, y in P], r, LOOD, hoek)
    zijden_201(q, TROMMEL, trommelrand, D); romp(q, 0, 8, [(10, 281), (12, 282), (12, 283.6), (16, 285), (19, 287), (19, 289.6), (15, 291)], LOOD)
    kruisblad(q, 0, 0, [schuif_(d, -569.4, 0) for d in lijnwerk(B_201, 'piron1', (545, 117, 594, 283), dik=.35, klein=1.5)], 1.6); gedraaid(q, 0, 0, [(.4, 117), (.8, 135), (1, 200), (1.4, 240), (3, 246), (3, 254), (6, 262), (6, 268), (3, 274), (5, 279), (8, 281), (8, 283)], mat=STAAL)


def wijzerkapel(q):
    """De dakkapel met de wijzerplaat boven de voorste goot."""
    v = GOOT_1+8.6; f = lambda x: 391+.5*abs(x); zadeldak_h(q, 0, 391, [(59, 420.5)], v+9, 104, 8, 6, LEI, 'recht', 2.4); K = box(-52, 380, 52, 511); b = lambda w, u0, u1, mat=HOUT, gaten=(): bk(q, q.vorm(w).intersection(K), v+u0, v+u1, mat, gaten)
    veer_h(q, [(-59, f(59)+3), (0, 394), (59, f(59)+3)], 6, v+9.6, v+5.6); veer_h(q, [(-59, f(59)+.4), (0, 391.4), (59, f(59)+.4)], 3, v+10.6, v+5)
    for s in (1, -1): b((s*40.4-4, f(40)+6, s*40.4+4, 498), 3, -4); b((s*40.4-2.2, 424, s*40.4+2.2, 494), 3.9, 2.9); gedraaid(q, s*40.4, v-.4, [(3.4, 498), (5, 499.4), (5, 502), (3, 505), (.4, 507)], mat=HOUT); b((min(s*53, s*21), 417, max(s*53, s*21), 421), 2, -3)
    wand = Polygon([(-36.4, f(36.4)+7), (0, 398), (36.4, f(36.4)+7), (36.4, 497), (-36.4, 497)]); b(wand, -4, -8, HOUT); [b(LineString([(x, 396), (x, 497)]).buffer(.5), -3.4, -4.1, NOTEN) for x in range(-32, 33, 8)]
    b((-2.6, 398, 2.6, 424), 3, -4); [b(ringvlak(0, 453, 40, 37, 16).intersection(box(min(0, s*40), 420, max(0, s*40), 453)), 1.4, -4) for s in (1, -1)]
    klok(q, 0, 453, 28.6, 24.4, (15, 23), [(68, 12), (300, 18)], v-1, 4, 0); b(Point(0, 453).buffer(28.4, 16), -1, -5, HOUT)
    paneel_ = Polygon([(-36.4, 480), (-22, 487), (0, 490), (22, 487), (36.4, 480), (36.4, 510), (-36.4, 510)]); b(paneel_, .6, -5); [b(d, 2, .5) for d in (schuif_(e, -569, 0) for e in lijnwerk(B_201, 'krulpaneel', (536, 491, 602, 509), klein=2.5)) if d.within(paneel_.buffer(1))]
    b((-37, 508, 37, 512), 2.4, -5); b((-33, 480, 33, 483.4), .2, -4)
    for s in (1, -1): wandvlak(q, *(((36, v-4), (36, 112)) if s > 0 else ((-36, 112), (-36, v-4))), lambda h, L: bk(h, Polygon([(0, 412), (L, 412), (L, 420), (0, 452)] if s > 0 else [(0, 412), (L, 412), (L, 452), (0, 420)]), 0, -3, HOUT))
    top = [(1.4, 357), (1.6, 362), (6, 363), (9, 367), (11, 373), (11, 378), (14, 381), (15, 386), (14, 393), (6, 390)]; bk(q, [*top, *[(-x, y) for x, y in top[::-1]]], v+10, v+6, HOUT); bk(q, ringvlak(0, 369.6, 5.6, 3.2, 8), v+11.4, v+9.9, HOUT)
    bk(q, (-1.4, 377, 1.4, 410), v+11.6, v+9.9, HOUT); bol(q, 0, 393.6, 2.8, 2.8, hoog=2.4, uit=v+11.4, mat=HOUT); [krul(q, s*8.4, 384, 5, s, 90, 1.2, .3, None, v+10, HOUT) for s in (1, -1)]


def reservoir(q): onderbouw(q); kapwerk(q); wijzerkapel(q)


def fig_1(g): zet_neer(g, g.H, [neer(g.H, g.H, 0, 569.4, -120, 0, 0)], reservoir)


# ---- De doorsnede van het reservoirgebouw ----
def spant_201(q):
    """Het spant in het snijvlak: de gebogen ribben, de makelaar met de schoren, de trekbalken en de stijlen; het snijvlak ligt op diepte 0."""
    b = lambda v, mat=HOUT, u0=0., u1=-7.: (bk(q, v, u0, u1, mat), bk(q, q.vorm(v).buffer(-.03), u0+.4, u0+.02, KOPS))
    lijn = LineString([(0, 283.4), *KOEPEL]); band_ = Polygon([*[(r-2.6, y+2.6) for r, y in KOEPEL], *[(r-10.4, y+7) for r, y in KOEPEL[::-1]]]).buffer(0).intersection(box(2.7, 0, 200, 396)); assert lijn.length > 0
    b((-2.6, 288, 2.6, 462)); b((-104, 394, -2.7, 402)); b((2.7, 394, 104, 402))
    for s in (1, -1):
        m = lambda P: Polygon([(s*x, y) for x, y in P]).buffer(0); schoor = m([(2.7, 300), (2.7, 307), (87, 393.9), (94, 393.9)])
        b(m(list(band_.exterior.coords))); b(schoor); b(LineString([(s*48.6, 340.6), (s*67.6, 320)]).buffer(2.8, cap_style=2).difference(unary_union([schoor.buffer(.05), m(list(band_.exterior.coords)).buffer(.05)])))
        b(m([(98, 394), (107, 394), (107, 453.9), (98, 453.9)])); b(m([(107.1, 421), (176, 449.4), (176, 453.9), (170, 453.9), (107.1, 428)])); b(m([(107.1, 434), (154, 453.9), (144, 453.9), (107.1, 441)]))
        b(m([(2.7 if s < 0 else 78, 454), (178, 454), (178, 463), (2.7 if s < 0 else 78, 463)])); b(m([(150, 463.1), (160.6, 463.1), (160.6, 616.9), (150, 616.9)])); b(m([(112, 617), (168, 617), (168, 628), (112, 628)])); q.zet(HOUT, 9, round(s*173.6, 1), round(q.H-623, 1), [5, 5, 5, 3.5, 5])
        b(m([(160.7, 470), (196, 470), (196, 464.6), (160.7, 464.6)])); b(LineString([(s*161, 494), (s*186, 470)]).buffer(2, cap_style=2).intersection(m([(160.7, 470.1), (200, 470.1), (200, 500), (160.7, 500)]))); b(m([(112, 628.1), (118, 628.1), (118, 638), (114, 642), (112, 640)]), STAAL)
    # de trekstang met de katrol
    staaf_ = lambda x0, x1, y, r: q.zet(STAAL, 1, x0, x1, [round(v, 2) for i in range(8) for v in (3.5+r*math.cos(math.pi*i/4), q.H-y+r*math.sin(math.pi*i/4))]); staaf_(8, 78, 458.6, 1.3); q.knop(9, 458.6, 11, [(0, 0), (0, 2.4), (2, 2.4), (3, .6), (8, .6), (8.4, 2), (11, 2)], .6, STAAL)
    bk(q, (13.4, 460, 14.6, 484), 0, -1.4, STAAL); bk(q, Polygon([(14, 481), (18, 487), (10, 487)]), .6, -2, STAAL)


def fig_1a(g):
    """De doorsnede over de as: de achterste helft van het gebouw, het spant, het ijzeren reservoir met de vlotter en de overloop, en het ribgewelf eronder."""
    def doe(q):
        onderbouw(q, 1); kapwerk(q, 1); spant_201(q); n = 14; half = lambda r: [(-r*math.cos(math.pi*i/n), -r*math.sin(math.pi*i/n)) for i in range(n+1)]
        kuip = [(0, 492), (0, 631), (-30, 634.4), (-70, 637), (-110.9, 638), (-110.9, 636), (-70, 635), (-30, 632.4), (-2, 629), (-2, 492)]; veeg(q, half(111.6), kuip, STAAL); veeg(q, half(111.6), [(0, 490.6), (2.4, 490.6), (2.4, 494), (0, 494)], STAAL)
        vloer_47(q, Polygon([(x, -u) for x, u in half(109)]), 506.6, 507.6, 0, GLAS); vloer_47(q, Polygon([(x, -u) for x, u in half(109)]), 632, 632.4, 0, STAAL)
        bal(q, -37, -9, 507.6, 8, KOPER); bk(q, (-37.7, 484, -36.3, 500), -8.4, -9.6, STAAL); steel(q, [(35, 499), (35, 492), (38, 488.4), (42, 488.4), (45, 492), (45, 640), (45, 770)], 2.6, 2.6, -14, 1, LOOD); steel(q, [(-38, 634), (-38, 726)], 2.6, 2.6, -14, 1, LOOD)
        # de ribben van het gewelf komen samen in een hangende sluitsteen
        rib = [(12+89*math.sin(t), 762-101*math.cos(t)) for t in (math.pi/2*i/12 for i in range(13))]; band_ = Polygon([*rib, *[(r+6, y-7) for r, y in rib[::-1]]]).buffer(0)
        straal(q, 0, lambda h: (bk(h, band_, 4, -4, N), bk(h, Polygon([(r-2.4 if r > 14 else r, y+2.4) for r, y in rib]+[(r+1, y-1) for r, y in rib[::-1]]).buffer(0), 2, -2, N)), hoeken_201(1)+[90, 270]); gedraaid(q, 0, 0, [(17, 638.6), (17, 653), (13, 661), (9, 664), (9, 667), (7, 669), (8, 672), (6, 677), (2, 679.6), (.3, 680)], mat=N)
        schil = [(r+5, y-6) for r, y in rib]; veeg(q, half(112), [(r-112, y) for r, y in schil]+[(r-112+3, y-5) for r, y in schil[::-1]], WIT)
    zet_neer(g, g.H, [neer(g.H, g.H, 0, 830, 0, 0, 708)], doe)


# ---- Het paviljoen ----
AS_X, AS_U = 308., -127.                                                       # de as van het torendak
P1, P2 = 178., 436.                                                          # de harten van de stijlen
TOREN_2 = [(7, 900), (14, 922), (55, 1027), (96, 1133), (136, 1174), (178, 1217)]
SCHUB = (11.6, 10.)
ZUIL_2 = [(12, 1243), (12, 1249), (19, 1250), (20, 1252), (20, 1256), (16.4, 1258), (15, 1262), (14, 1267), (11, 1270), (11, 1298), (13, 1299.4), (13, 1303), (11.4, 1304), (11.4, 1306), (13, 1307), (13.4, 1310), (13.4, 1334), (12.6, 1336), (12.6, 1339), (14.4, 1341), (14.4, 1344), (12.6, 1346), (12.6, 1349), (14, 1351),
          (13.6, 1372), (13, 1394), (15, 1396), (15, 1400), (12, 1403), (12, 1405), (16, 1408), (17, 1411), (14, 1414), (14.6, 1417), (20, 1419), (20, 1426)]


def zuil_2(q, x, u):
    """Een achtkante houten stijl met zijn kapiteel, gesneden trommel en gestapelde voet, op een stenen pedestal."""
    romp(q, x, 8, ZUIL_2, HOUT, 22.5, u); romp(q, x, 4, [(7, 1226), (7, 1244)], HOUT, u=u)
    for k in range(8): om_54(q, x, u, (45*k+22.5,), lambda p: (bk(p, Polygon([(x-3.6, 1322), (x, 1311), (x+3.6, 1322), (x, 1333)]), u+14.6, u+12), bol(p, x, 1322, 1.6, 4, hoog=1.2, uit=u+14.4, mat=HOUT)))
    for r, y0, y1 in ((23, 1426, 1428.6), (24.6, 1428.7, 1433), (22, 1433.1, 1436), (18.6, 1436.1, 1480), (20, 1480.1, 1483), (22, 1483.1, 1502)): vloer_47(q, box(x-r, -u-r, x+r, -u+r), y0, y1, 0, N)
    wanden(q, x, 18.6, lambda h: rand_(h, box(-13, 1441, 13, 1474), [(0, 0), (0, 1.4), (1.4, 1.4), (2.4, 0)], 0, 1, N, 1), u=u)


def borstwering_2(h, L, panelen):
    """De stenen borstwering van L lang met verdiepte panelen, een dekplaat en een plint."""
    bk(h, (0, 1436, L, 1480), 0, -14, N); stang(h, 0, L, [(3, 1426), (7, 1427.6), (7, 1432), (3, 1434), (0, 1436.4), (-14, 1436.4), (-17, 1434), (-17, 1426)], mat=N); stang(h, 0, L, [(0, 1479.6), (3, 1482), (4, 1484), (4, 1502), (-16, 1502), (-16, 1480)], mat=N)
    for a, e in panelen: rand_(h, box(a, 1441, e, 1473), [(0, 0), (0, 1.6), (1.4, 1.6), (2.6, 0)], 0, 1, N, 1)


def ruitraam(h, v, u=0., steek=6.6):
    """Glas in lood met een brede rand van rechte ruiten en een net van schuine ruitjes in het midden."""
    q = h.vorm(v); x0, y0, x1, y1 = q.bounds; bk(h, q, u-1.4, u-2, GLAS); kern = q.buffer(-4.6, join_style=2); L = [LineString([(x0+i*steek-s*(y1-y0)/2, y0), (x0+i*steek+s*(y1-y0)/2, y1)]) for i in range(-int((y1-y0)/steek), int((x1-x0+y1-y0)/steek)+2) for s in (1, -1)]
    net = [l.buffer(.42, cap_style=2).intersection(kern) for l in L]+[q.difference(q.buffer(-.9, join_style=2)), kern.buffer(.5, join_style=2).difference(kern.buffer(-.4, join_style=2))]+[box(x0, y-.4, x1, y+.4).intersection(q).difference(kern) for y in [y0+8*i for i in range(1, int((y1-y0)/8)+1)]]+[box(x-.4, y0, x+.4, y1).intersection(q).difference(kern) for x in (x0+(x1-x0)*i/3 for i in (1, 2))]
    for d in delen(unary_union(net)): bk(h, d, u-.6, u-1.5, LOOD, klein=.1)


def luiken(h, x0, x1, y0, y1, n, u=0.):
    """Een rij luiken met schuine delen, om en om naar links en naar rechts."""
    w = (x1-x0)/n
    for i in range(n):
        a, e = x0+i*w+.5, x0+(i+1)*w-.5; vak = box(a+3.6, y0+3.6, e-3.6, y1-3.6); bk(h, box(a, y0, e, y1).difference(vak), u, u-5); bk(h, vak, u-3.6, u-4.8, NOTEN); s = 1 if i % 2 else -1; k = 1.75
        for j in range(-14, int((y1-y0)/9)+16):
            t = y0+j*9.; v = Polygon([(a, t), (e, t+s*k*(e-a)), (e, t+s*k*(e-a)+8.4), (a, t+8.4)]).intersection(vak)
            for d in delen(v): d.area > 2 and bk(h, d, u-1.4, u-3.7)


def voorwand_2(h, L):
    """De wand tussen twee stijlen in de maten van fig. 2: een rij ruitjesramen, vier luiken met de grendel en de schoor."""
    d = L/6; bk(h, (0, 1240, L, 1244), 1, -7); bk(h, (0, 1288, L, 1300), 1, -7); bk(h, (0, 1290, L, 1293), 2.4, .9); bk(h, (0, 1414, L, 1426), 1, -7)
    for i in range(7): x = i*d; bk(h, (max(0, x-5.6), 1244, min(L, x+5.6), 1288), .4, -7); 0 < i < 6 and bk(h, (x-1.4, 1244, x+1.4, 1288), 1.6, .3)
    for i in range(6): ruitraam(h, box(i*d+5.6, 1244, (i+1)*d-5.6, 1288))
    m = L/2; bk(h, (m-6.6, 1300, m+6.6, 1414), 1.4, -7); bk(h, (m-2, 1303, m+2, 1411), 2.4, 1.3); h.knop(m, 1418, 4.4, [(0, 0), (0, 2), (1.4, 3), (2.4, 1.4), (4.4, 2)], 1, STAAL)
    for a, e in ((0, m-6.8), (m+6.8, L)): luiken(h, a, e, 1300, 1414, 2)
    bk(h, LineString([(L*.21, 1291), (L*.72, 1412)]).buffer(4, cap_style=2), 6, 2.5); bk(h, Polygon([(5, 1354), (32, 1354), (34, 1351), (38, 1354.6), (45, 1356), (38, 1357.4), (34, 1361), (32, 1358), (5, 1358)]), .8, 0, STAAL); [h.knop(x, 1356, 1.2, [(0, 0), (1.2, 1)], .8, STAAL) for x in (9, 18, 27)]


def geveltop_2(q):
    """De topgevel in het voorste dakvlak: de windveren, de makelaar en de vensters met ruitjes."""
    c, v = 311., 42.; nok, k = 1057., 1.75; zadeldak_h(q, c, nok, [(89, nok+89*k)], v+8, -62, *SCHUB, LEI, 'rond', 2.4, vorst=2.4); D_ = Polygon([(c, nok+9), (c-84, nok+9+84*k), (c+84, nok+9+84*k)]).intersection(box(0, 0, 999, 1217)); b = lambda w, u0, u1, mat=HOUT: bk(q, w, v+u0, v+u1, mat)
    veer_h(q, [(c-91, nok+91*k), (c, nok+1), (c+91, nok+91*k)], 9, v+8.6, v+5); veer_h(q, [(c-91, nok+91*k-1), (c, nok), (c+91, nok+91*k-1)], 3.4, v+10, v+4.6); veer_h(q, [(c-91, nok+91*k), (c, nok+1), (c+91, nok+91*k)], 4, v+3, v-3, zak=14)
    ramen = [Polygon([(x0, 1214), (x1, 1214), (x1, yb), (x0, ya)]).buffer(0) for x0, x1, ya, yb in ((c-32, c-7, 1140, 1122), (c+7, c+32, 1122, 1140), (c-66, c-44, 1213, 1165), (c+44, c+66, 1165, 1213))]; b(D_.difference(unary_union(ramen)), 0, -6)
    h = Bouw(); h.X = 9e3; [ruitraam(Gevel(h, q.H), r) for r in ramen]; q.b.d += [{'g': [e], 'm': [1, 0, 0, 0, 0, 1, 0, -v, 0, 0, 1, 0]} for e in h.d]
    b(box(c-5.4, 1070, c+5.4, 1217), 3, -6); b(box(c-3.6, 1082, c+3.6, 1160), 4.2, 2.9); [b(box(c-7, y, c+7, y+3.4), 5, -2) for y in (1078, 1086, 1160, 1201, 1207)]; [b(box(x-4.6, 1130, x+4.6, 1216).intersection(D_), 1.6, -6) for x in (c-38, c+38)]
    for y0, y1, u in ((1214, 1218, 5), (1218.1, 1224, 2), (1224.1, 1228, 7)): b(box(c-89, y0, c+89, y1), u, -10)
    gedraaid(q, c, v+2, [(.4, 1008), (2, 1010), (1.4, 1014), (4.4, 1016), (4.4, 1018), (1.6, 1022), (3, 1030), (3, 1040), (5, 1045), (8, 1050), (8, 1053), (3, 1056), (3, 1062)], mat=LOOD); straal(q, c, lambda h: steel(h, [(2, 1022), (5, 1018), (8, 1013), (10, 1010)], 1.3, .6, 0, 1, LOOD), (0, 90, 180, 270), v+2)


VLEUGEL = [(0, 1052), (60, 1108), (112, 1162), (174, 1217)]
APSIS = [(2, 1008), (32, 1062), (62, 1112), (92, 1150), (122, 1184), (154, 1217)]


def nokrol(q, x0, x1, y, u=AS_U):
    """Een nokrol met een rij bollen."""
    stang(q, x0, x1, [(3, y), (3, y+5), (5, y+8), (-5, y+8), (-3, y+5), (-3, y)], u=u, mat=LOOD); n = max(1, round((x1-x0)/21)); [bal(q, x0+(i+.5)*(x1-x0)/n, u, y-4, 4.4, LOOD) for i in range(n)]


def daken_2(q):
    """Het torendak met zijn zwaai, de vleugel links met de kopgevel en het halfronde dak rechts."""
    c, u = AS_X, AS_U; leidak(q, c, [(r, r, y) for r, y in TOREN_2], *SCHUB, 'schub', LEI, u=u, onder=2.4); dakrib(q, c, [(r, r, y) for r, y in TOREN_2], 2.6, LOOD, u=u); dakrib(q, c, [(r+.6, r+.6, y-2.4) for r, y in TOREN_2], 1.2, LOOD, u=u)
    romp(q, c, 4, [(178, 1217), (181, 1217.6), (181, 1222), (176, 1224), (174, 1226)], HOUT, u=u, hol=10)
    for s, hoek in ((1, 0), (-1, 180)):                                           # de vleugel links en het rechte stuk rechts, voor en achter
        for P, x0, x1 in ((VLEUGEL, 132, 262), (APSIS, 330, P2)):
            for (r0, y0), (r1, y1) in zip(P, P[1:]): dakschild(q, [(x0, u+s*r0, y0), (x1, u+s*r0, y0), (x1, u+s*r1, y1), (x0, u+s*r1, y1)], *SCHUB, LEI, 'rond', 2.4, buiten=(0, s))
        wandvlak(q, *(((P2-20, u+154), (P2, u+154)) if s > 0 else ((P2, u-154), (P2-20, u-154))), lambda h, L: bk(h, (0, 1217, L, 1224), 1, -8))
    n = 10; k = math.tan(math.pi/2/n); H_ = [90/n+180/n*i for i in range(n)]; leidak(q, P2, [(r, r*k, y) for r, y in APSIS], *SCHUB, 'schub', LEI, H_, u, onder=2.4); lijst_v(q, [(P2+153*math.sin(t), u+153*math.cos(t)) for t in (math.pi*(1-i/n) for i in range(n+1))], [(0, 1216), (3, 1217.6), (3, 1222), (-2, 1224)], HOUT, 6)
    kop = Polygon([(0, 1056), *[(r-3, y) for r, y in VLEUGEL[1:]], *[(-r+3, y) for r, y in VLEUGEL[:0:-1]]])                    # de kopgevel van de vleugel
    wandvlak(q, (134, u-1), (134, u+1), lambda h, L: (bk(h, schuif_(kop, 1, 0), -4, -7), [bk(h, schuif_(kop.intersection(box(-174+i*9.2+.4, 0, -174+(i+1)*9.2-.4, 1217)), 1, 0), -2.4, -4.1) for i in range(38)], veer_h(h, [(1-r, y) for r, y in VLEUGEL[::-1]]+[(1+r, y) for r, y in VLEUGEL[1:]], 8, 2, -3)))
    nokrol(q, 133, 248, 1046); nokrol(q, 354, P2, 1002)
    slak = [d for d in lijnwerk(B_201, 'slak', (117, 1012, 160, 1048), dik=.3, klein=3)]; [bk(q, d, u+2.4, u-2.4, LOOD) for d in slak]
    # de toppen: de vaas met de vlam op de toren en de ijzeren bloem op het halfronde dak
    romp(q, c+2, 4, [(8, 888), (8, 892), (7, 893), (7, 901)], LOOD, u=u); romp(q, c+2, 8, [(12, 882), (14, 883), (14, 886), (8, 888.4)], LOOD, u=u); romp(q, c+2, 8, [(8.6, 865), (8.6, 882.4)], LOOD, u=u)
    gedraaid(q, c+2, u, [(.4, 754), (3, 762), (6, 772), (4, 778), (7, 786), (5, 794), (8, 802), (5, 808), (8, 812), (12, 817), (12, 824), (9, 834), (5, 846), (3.6, 851), (6, 853), (6, 856), (12.6, 858), (12.6, 862), (8, 864), (8, 866)], mat=LOOD); straal(q, c+2, lambda h: steel(h, [(6, 844), (12, 838), (15, 829), (13, 821), (10, 820)], 1.6, 1., 0, 1, LOOD), (0, 90, 180, 270), u)
    straal(q, c+2, lambda h: [steel(h, [(2, y+12), (6, y+6), (7.6, y), (6.4, y-5)], 2., .6, 0, 1, LOOD) for y in (766, 782, 798)], [45*i for i in range(8)], u)
    kruisblad(q, P2+2.6, u, [schuif_(d, 0, 0) for d in lijnwerk(B_201, 'piron2', (416, 887, 462, 975), dik=.3, klein=2)], 1.6); gedraaid(q, P2+2.6, u, [(.5, 887), (.9, 900), (1, 925), (2.6, 940), (1.4, 950), (3, 966), (3, 972), (8, 974), (8, 978), (4, 980), (4.6, 1000), (6, 1010), (10, 1017), (10, 1020)], mat=LOOD)


def kepers_2(q):
    """De kepers onder het overstek van het torendak en de uitstekende waterspuwers."""
    a = 178.; c, u = AS_X, AS_U; X = lambda L: [x for x in range(14, int(L), 22)]
    for p, r in (((c-a, u+a), (c+a, u+a)), ((c-a, u-a), (c-a, u+a)), ((c+a, u-a), (c-a, u-a))): kepers(q, p, r, 1.02, 40, X, 1219, (1, 1))
    for x0, x1, s in ((66, 131, -1), (590, 656, 1)):
        P = [(131, 1215.4), (90, 1216), (72, 1218.6), (67, 1222), (70, 1225), (76, 1224), (80, 1227), (88, 1226), (92, 1224), (131, 1222.6)]; v = Polygon([(x if s < 0 else 590+131-x, y) for x, y in P]); bk(q, v, AS_U+3.6, AS_U-3.6, HOUT)


def balken_2(q):
    """De hoofdbalken op de stijlen, met de gezaagde koppen en de korbelen."""
    kop = lambda s, x: [(x, 1226.6), (x+s*30, 1226.6), (x+s*30, 1230), (x+s*24, 1232), (x+s*22, 1236), (x+s*14, 1237), (x+s*12, 1242), (x, 1243)]
    for u in (0, 2*AS_U): bk(q, (P1-12, 1226.6, P2+14, 1243), u+7, u-7); bk(q, kop(-1, P1-12), u+7, u-7); bk(q, (P1-4, 1229, P2+4, 1232), u+8.4, u+6.9)
    for x in (P1, P2):
        straal(q, x, lambda h: (bk(h, (0, 1226.8, -2*AS_U, 1242.8), 6.8, -6.8), *[bk(h, [(s*7+p, 1243), (s*34+p, 1243), (s*31+p, 1248), (s*24+p, 1250), (s*19+p, 1256), (s*13+p, 1258), (s*7+p, 1262)], 4, -4) for p, s in ((0, 1), (-2*AS_U, -1))]), (180,))
        for u in (0, 2*AS_U): s = 1 if x == P1 else -1; bk(q, [(x-s*7, 1243), (x-s*36, 1243), (x-s*33, 1248), (x-s*24, 1250), (x-s*19, 1256), (x-s*13, 1258), (x-s*7, 1262)], u+4, u-4) if x == P1 else None


def rondwand(q):
    """De halfronde wand: rabatdelen met een latwerk van ruiten en een bloem in elke ruit, op een stenen plint."""
    n, r = 16, 127.; a = math.pi/n; w = 2*r*math.tan(a/2); H_ = [math.degrees(a*(i+.5)) for i in range(n)]; p = 50.; vak = box(-w/2, 1226, w/2, 1480)
    for i, hoek in enumerate(H_):
        def kant(h):
            bk(h, vak, -3, -9); [bk(h, (-w/2, 1226+j*6.35+.4, w/2, 1226+(j+1)*6.35-.3), -1.6, -3.1) for j in range(40)]; s0 = w*i; L = []
            for t in (1, -1): L += [LineString([(-w/2-2, y+t*(s0-w/2-2)*p/2/w), (w/2+2, y+t*(s0+w/2+2)*p/2/w)]).buffer(2.4, cap_style=2).intersection(vak) for y in (1305+p*m for m in range(-18, 20))]
            bk(h, unary_union([v for v in L if not v.is_empty]), 1.6, -2, NOTEN); y0 = 1305 if i % 2 else 1280
            for m in range(-1, 5):
                y = y0+p*m
                if 1236 < y < 1472: bk(h, unary_union([Polygon([(0, y-4.4), (2, y), (0, y+4.4), (-2, y)]), Polygon([(-6, y), (0, y-1.6), (6, y), (0, y+1.6)])]), .4, -2, NOTEN); h.knop(0, y, 1.8, [(0, 0), (1.8, 1)], .4, NOTEN, .3)
        wanden(q, P2, r, kant, (hoek,), AS_U)
    boog = [(P2+r*math.sin(t), AS_U+r*math.cos(t)) for t in (math.pi*(1-i/n) for i in range(n+1))]; lijst_v(q, boog, [(0, 1478), (4, 1480), (5, 1483), (5, 1502), (0, 1502)], N, 12); lijst_v(q, boog, [(0, 1224), (4, 1225), (4, 1240), (2, 1243)], HOUT, 8)


def paviljoen_2(q):
    """Het hele paviljoen."""
    daken_2(q); geveltop_2(q); kepers_2(q); balken_2(q); rondwand(q); [zuil_2(q, x, u) for x in (P1, P2) for u in (0, 2*AS_U)]
    for a, e in (((P1+18, 6), (P2-18, 6)), ((P2-18, 2*AS_U-6), (P1+18, 2*AS_U-6))): wandvlak(q, a, e, lambda h, L: (borstwering_2(h, L, ((4, L/2-14), (L/2+14, L-4))), bk(h, (L/2-10, 1436, L/2+10, 1481), 3, -14, N), bk(h, (L/2-11.6, 1426, L/2+11.6, 1435), 9, 0, N), bk(h, (L/2-11.6, 1481, L/2+11.6, 1502), 5.4, 0, N)))
    for a, e in (((P1+12, 2), (P2-12, 2)), ((P2-12, 2*AS_U-2), (P1+12, 2*AS_U-2))): wandvlak(q, a, e, voorwand_2)
    # de open linkerkant met de borstwering, en de vloer
    L = 2*abs(AS_U); wandvlak(q, (130, 2*AS_U-18), (130, 18), lambda h, l: (borstwering_2(h, l, ()), kringen(h, [18+(l-36)*(i+.5)/7 for i in range(7)], 1458, 17, .1, 1.6, N))); vloer_47(q, box(130, -18, P1-19, 4), 1427, 1502, 0, N); vloer_47(q, box(130, L-4, P1-19, L+18), 1427, 1502, 0, N)
    vloer_47(q, unary_union([box(134, -4, P2, L+4), Point(P2, -AS_U).buffer(124, quad_segs=8).intersection(box(P2-1, -99, 999, 999))]), 1484, 1500, 0, N)


def kringen(h, X, y, r, u0, hoog, mat=HOUT, dik=3.):
    """In elkaar grijpende ringen, om en om iets hoger."""
    for i, x in enumerate(X):
        z = u0+(.5 if i % 2 else 0); bk(h, ringvlak(x, y, r, r-dik, 9), z+hoog, z-1, mat)


def fig_2(g): zet_neer(g, g.H, [neer(g.H, g.H, 0, 0, -60, 0, 0)], paviljoen_2)


def fig_2a(g):
    """De plattegrond: de borstwering, de stijlen op hun pedestal, de ronde wand en de gevlochten tegelvloer."""
    c = (604., 978.6); schijf_ = lambda r: Point(c).buffer(r, quad_segs=12).intersection(box(c[0], 0, 999, 9e3)); grond = unary_union([box(520, 941, 606, 1015), schijf_(37)]); bk(g, grond, 2, 0, N); binnen = unary_union([box(541, 954, 604, 1004), schijf_(27.6)]); bk(g, binnen, 3, 2.05, GROND)
    s = 17.; [bk(g, box(528.6, y, 540.6, y+9.4), 3.4, 2.05, N) for y in (952+10*i for i in range(6))]; [bk(g, box(541+12.6*i+.3, 1004.6, 541+12.6*(i+1)-.3, 1009), 3.4, 2.05, N) for i in range(5)]
    for i in range(-1, 6):
        for j in range(-1, 4):                                                     # tegels van drie bij een, om en om liggend en staand
            x, y = 549+i*s, 962+j*s; v = box(x-11.2, y-2.9, x+11.2, y+2.9) if (i+j) % 2 else box(x-2.9, y-11.2, x+2.9, y+11.2); [bk(g, d, 4, 2.9, N) for d in delen(v.intersection(binnen.buffer(-.4)))]
    wand = schijf_(33.6).difference(schijf_(28)); bk(g, wand, 20, 2.05, HOUT); bk(g, wand.buffer(-.02), 20.6, 20.05, KOPS); plint = schijf_(35.6).difference(schijf_(27.4)); bk(g, plint, 6, 2.05, N)
    par = box(522, 950, 528, 1007); bk(g, par, 5, 2.05, N); bk(g, par.difference(unary_union([box(523.6, y, 526.4, y+7) for y in (954+11*i for i in range(5))])), 11, 5.05, N); bk(g, box(519.6, 948.6, 530, 951.6), 12, 2.05, N); bk(g, box(519.6, 1005.6, 530, 1008.6), 12, 2.05, N)
    for y in (946.4, 1010.4):
        r = box(543, y-2.4, 597, y+2.4); bk(g, r, 9, 2.05, N); bk(g, box(566, y-4, 574, y+4), 11, 2.05, N); bk(g, box(543, y-1.3, 597, y+1.3), 17, 9.05, HOUT); bk(g, box(543, y-1.28, 597, y+1.28), 17.5, 17.05, KOPS)
        for x in (537, 602): bk(g, box(x-6, y-5.4, x+6, y+5.4), 11, 2.05, N); romp_ = Point(x, y).buffer(4.2, quad_segs=2); bk(g, romp_, 22, 11.05, HOUT); bk(g, romp_.buffer(-.02), 22.6, 22.05, KOPS)
    for i in range(6): bk(g, box(500+7*i, 1018, 506.6+7*i, 1046), 1.4+i*.5, 0, N)              # de trap naar het bordes


# ---- De binnenhoeken op grotere maat ----
def kapvoet(q, La, Lb, y, k, run, X, boven, plaat):
    """Een binnenhoek van de kap: de muurplaten langs x en langs de diepte vanaf de hoek (0, 0), de kepers die naar binnen oplopen, de hoekkeper en het beschot. X zijn de afstanden van de kepers; de plaat langs x loopt door tot `plaat`."""
    f = lambda t: y-k*t; n = int(run/9); m = 1/math.hypot(1, k)
    for i in range(n):                                                          # beschot uit losse delen
        a, e = run*i/n+.5, run*(i+1)/n-.1; dakschild(q, [(a, a, f(a)), (La, a, f(a)), (La, e, f(e)), (e, e, f(e))], 0, 0, HOUT, dik=1.6); dakschild(q, [(a, a, f(a)), (a, Lb, f(a)), (e, Lb, f(e)), (e, e, f(e))], 0, 0, HOUT, dik=1.6)
    h_ = 9/m
    for x in X:
        t = min(x-6, run)
        if t < 12: continue
        x < La and keper_(q, x, [(0, f(0)+2), (-t, f(t)+2), (-t, f(t)+2+h_), (0, f(0)+2+h_)], 8)
        x < Lb and bk(q, [(0, f(0)+2), (t, f(t)+2), (t, f(t)+2+h_), (0, f(0)+2+h_)], x+4, x-4)
    wandvlak(q, (0, 0), (run, run), lambda h, L: bk(h, [(0, f(0)+3), (L, f(run)+3), (L, f(run)+18), (0, f(0)+18)], 6, -6))
    for P in ([(9, y+2), (9, y+14), (12, y+16), (12, y+20), (9, y+22), (9, boven), (-9, boven), (-9, y+2)],): stang(q, -40, plaat, P); veeg(q, [(0, Lb), (0, -40)], P, HOUT)


def zuil_groot(q, P, ped, y1):
    """De achtkante stijl op grotere maat, met de gesneden trommel, op een vierkant pedestal: ped = [(halve breedte, y0, y1), ...]."""
    romp(q, 0, 8, P, HOUT, 22.5)
    for r, a, e in ped: vloer_47(q, box(-r, -r, r, r), a, e, 0, N)


def zadelhout(q, y0, y1, l=92, b=8):
    """De kruisende sleutelstukken onder de muurplaten, met gesneden koppen."""
    h = y1-y0; P = [(-l, y0), (l, y0), (l, y0+h*.24), (l-7, y0+h*.34), (l-9, y0+h*.52), (l-18, y0+h*.56), (l-22, y0+h*.76), (l-36, y0+h*.8), (l-42, y1), (-l+42, y1), (-l+36, y0+h*.8), (-l+22, y0+h*.76), (-l+18, y0+h*.56), (-l+9, y0+h*.52), (-l+7, y0+h*.34), (-l, y0+h*.24)]
    bk(q, P, b, -b); straal(q, 0, lambda h: (bk(h, Polygon(P).intersection(box(b+.05, 0, 999, 9e3)), b, -b), bk(h, Polygon(P).intersection(box(-999, 0, -b-.05, 9e3)), b, -b)), (0,))


def plavuizen(q, x0, x1, u0, u1, y, s=34.):
    """Een vloer van schuin gelegde platen."""
    vak = box(x0, -u1, x1, -u0); n = int((x1-x0+u1-u0)/s)+3; m = Point((x0+x1)/2, -(u0+u1)/2)
    for i in range(-n, n):
        for j in range(-n, n):
            v = wentel_(box(m.x+(i+(j % 2)/2)*2*s+.7, m.y+j*s+.7, m.x+(i+1+(j % 2)/2)*2*s-.7, m.y+(j+1)*s-.7), 45, origin=m).intersection(vak); [vloer_47(q, d, y, y+7, 0, N) for d in delen(v) if d.area > 12]
    vloer_47(q, vak, y+1.4, y+9, 0, MORTEL)


def fig_2b(g):
    """De open hoek: de stijl op zijn pedestal, de borstwering met de ringen, de muurplaten op sleutelstukken en de kepers van de kap."""
    def doe(q):
        zuil_groot(q, [(13, 372), (13, 378), (30, 380), (33, 383), (33, 388), (28, 391), (28, 395), (24, 399), (19, 404), (16, 410), (16, 414), (18.6, 416), (18.6, 420), (16, 422), (15.4, 440), (17, 457), (20, 459), (20, 464), (17, 466), (17, 470), (19, 472), (19, 510), (17.6, 513), (21, 516), (21, 520), (18, 522), (18, 527), (21, 529), (21, 533), (19.6, 536), (20.4, 560),
                       (20, 590), (18, 598), (22, 601), (22, 606), (17, 609), (17, 612), (23, 616), (24, 620)], [(26, 620, 624), (31, 624.1, 640), (36, 640.1, 645), (38, 645.1, 650), (33, 650.1, 656), (29, 656.1, 726), (31, 726.1, 730), (34, 730.1, 768)], 768)
        for a in range(8): om_54(q, 0, 0, (45*a+22.5,), lambda p: (bk(p, Polygon([(-5, 491), (0, 474), (5, 491), (0, 508)]), 20.6, 18), bol(p, 0, 491, 2.6, 9, hoog=2, uit=20.4, mat=HOUT)))
        wanden(q, 0, 29, lambda h: rand_(h, box(-21, 664, 21, 718), [(0, 0), (0, 2.4), (2.4, 2.4), (4.4, 0)], 0, 1, N, 1), (0, 90, 270)); zadelhout(q, 350, 378); kapvoet(q, 226, 270, 316, 1.55, 112, [30*i for i in range(1, 9)], 350, 262)
        # het stijltje op de plaat, rechts
        x = 246; romp(q, x, 8, [(12, 128), (12, 246), (14, 250), (14, 256), (12, 260), (12, 268), (16, 274), (16, 282), (12.4, 286), (15, 292), (17, 306), (17, 319)], HOUT, 22.5)
        # de borstwering langs x met drie ringen
        wandvlak(q, (30, 0), (200, 0), lambda h, L: (stang(h, 0, L, [(10, 628), (14, 630), (14, 640), (10, 644), (10, 656), (-10, 656), (-10, 644), (-14, 640), (-14, 630), (-10, 628)], mat=N), bk(h, box(0, 656, L, 742).difference(unary_union([rondje(x, 700, 35, 10) for x in (42, 85, 128)])), 6, -6, N), stang(h, 0, L, [(9, 742), (12, 746), (12, 768), (-12, 768), (-12, 746), (-9, 742)], mat=N),
                                                              kringen(h, [42, 85, 128], 700, 36.6, -3, 7, N, 6.4)))
        plavuizen(q, -70, 214, -70, 120, 768); steel(q, [(40, 379), (52, 388), (66, 400), (82, 404), (90, 408), (92, 414)], 5, 3.4, 16, 1, HOUT)
    zet_neer(g, g.H, [neer(g.H, g.H, 0, 224, -190, 0, -26, 1, -30)], doe)


def fig_2c(g):
    """De gesloten hoek van binnen: de stijl, de wand met de luiken, het hekje van spijltjes onder de muurplaat, de borstwering met panelen en de kapvoet."""
    def doe(q):                                                                # gespiegeld getekend: de wand loopt langs x naar rechts
        zuil_groot(q, [(13, 384), (13, 392), (19, 394), (20, 397), (20, 402), (15, 405), (15, 411), (18, 414), (18, 420), (15, 423), (13.6, 440), (15, 558), (18, 560), (18, 567), (15, 570), (15, 578), (20, 580), (21, 584), (21, 589), (16, 592), (16, 598), (22, 602), (23, 606), (23, 610)], [(20, 610, 612), (18, 612.1, 660), (20, 660.1, 664), (23, 664.1, 692)], 692)
        zadelhout(q, 374, 386, 60, 5.4); kapvoet(q, 101, 200, 340, 1.75, 84, [23.5*i for i in range(1, 9)], 374, 236); W = lambda doe_: wandvlak(q, (18, 0), (236, 0), doe_)

        def wand(h, L):
            b = lambda v, u0, u1, mat=HOUT, gaten=(): bk(h, v, u0, u1, mat, gaten); m = 130.
            stang(h, 0, L, [(8, 374), (8, 384), (6, 386), (-6, 386), (-8, 384), (-8, 374)]); stang(h, 0, L, [(7, 432), (9, 434), (9, 440), (6, 444), (6, 452), (-6, 452), (-6, 432)])
            for i in range(7):                                                  # het hekje: spijltjes met een klaverblad ertussen
                x = 6+i*34; a, e = x+5, min(x+29, L)
                if x < L: b(Polygon([(x-5, 386), (x+5, 386), (x+5, 392), (x+3.4, 395), (x+3.4, 424), (x+5, 427), (x+5, 432), (x-5, 432), (x-5, 427), (x-3.4, 424), (x-3.4, 395), (x-5, 392)]), 4.6, -4.6); b((x-1.2, 398, x+1.2, 421), 5.4, 4.5)
                if e > a+6: c_ = (a+e)/2; b(box(a, 386, e, 396).difference(unary_union([rondje(c_-7, 396, 5), rondje(c_+7, 396, 5), rondje(c_, 393, 5)])), 2.4, -2.4)
            b((m-8, 452, m+8, 604.9), 8, -8); b((m-3, 456, m+3, 596), 9.4, 7.9); b((0, 452, 4, 604), 5, -5)
            b(box(4, 452, m-8, 604).difference(box(12, 460, m-15, 596)), 4, -4); luiken(h, 12, m-15, 460, 596, 2, 3); b((m+8, 452, m+13, 604), 4, -4)
            b(box(m+13, 455, m+19, 600), 22, -4); b(ringvlak(m+22, 474, 5, 3, 6), 12, 10, STAAL); steel(h, [(m+21, 480), (m+23, 500), (m+21, 560), (m+21, 580)], 1.2, 1.2, 11, 1, STAAL)      # het openstaande luik met de windhaak
            stang(h, 0, L, [(8, 600), (12, 602), (12, 607), (8, 610), (8, 622), (-8, 622), (-8, 600)], mat=N); b((0, 622, L, 672), 4, -6, N); stang(h, 0, L, [(6, 672), (10, 676), (12, 680), (12, 692), (-8, 692), (-8, 672)], mat=N)
            for a, e in ((8, m-14), (m+14, L-3)): rand_(h, box(a, 628, e, 666), [(0, 0), (0, 2.6), (2, 2.6), (4, 0)], 4, 1, N, 1)
            b((m-8, 610, m+8, 692), 9, -8.4, N); b((m-11, 605, m+11, 611), 14, -9, N); b((m-10, 611.1, m+10, 615), 12, -8.8, N); b((m-11, 668, m+11, 692.2), 14, -9, N)
            b([(m-9, 440), (m+9, 440), (m+9, 434), (m, 426), (m-9, 434)], 11, -8); q_ = m+30; gedraaid(h, q_, 0, [(.4, 402), (3, 405), (6, 411), (7, 418), (5, 424), (3, 426), (6, 428), (6, 432)], mat=HOUT)
            [h.knop(x, y, 1.8, [(0, 0), (1.8, 1.2)], 9 if y > 400 else 8.1, HOUT) for x in (40, 118, 188) for y in (379.6, 437)]
        W(wand); plavuizen(q, -40, 236, -40, 150, 692, 26); x = 148; romp(q, x, 8, [(9, 196), (9, 210), (11, 214), (11, 222), (9, 226), (8, 236), (8, 300), (10, 306), (10, 312), (8, 316), (11, 324), (12, 332), (12, 343)], HOUT, 22.5); romp(q, x-36, 8, [(6, 240), (6, 322), (8, 328), (8, 343)], HOUT, 22.5)
        bk(q, Polygon([(x-9, 210), (x-18, 217), (x-26, 228), (x-32, 241), (x-38, 241), (x-32, 224), (x-22, 211), (x-9, 202)]), 3.4, -3.4)
    zet_neer(g, g.H, [spiegel(neer(g.H, g.H, 0, 1030, -90, 0, 0, 1, -20))], doe)


@blad(B_201, 'Reservoirgebouw en paviljoen', (-28, 11), 1609)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_1a, fig_2, fig_2a, fig_2b, fig_2c): f(g)
