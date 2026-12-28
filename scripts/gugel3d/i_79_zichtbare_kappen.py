"""Gugel, plaat II.24: zichtbare kappen, vervolg. Zes hangwerken met een gebroken of verhoogde zoldering en de feestzaal Gurzenich te Keulen.
Elke kap staat met twee spanten achter elkaar; dakbeschot en pannen beginnen achter het voorste spant."""
from i_78_zichtbare_kappen import *

B_79 = '113L'


# ---- een kap uit lijsten: balken, zoldering, dak, muren en gotisch snijwerk ----
def beide_79(g, c, doe):
    """Teken de linkerhelft en haar spiegelbeeld om de as c: doe(P, s) krijgt een functie die een punt van de linkerhelft neerzet."""
    for s in (1, -1): doe(lambda x, y: (round(c-s*(c-x), 3), y), s)


def leden_79(g, c, L, d=4., mat=HOUT):
    """De balken van een spant: L = [(p, q, hoogte, snee), ...] met de maten van de linkerhelft. Balken die elkaar kruisen liggen iets voor of achter elkaar."""
    for i, (p, q, h, *r) in enumerate(L):
        e = r[0] if r else '..'
        for s in ((1,) if abs(p[0]+q[0]-2*c) < .02 and abs(p[1]-q[1]) < .02 or p[0] == q[0] == c else (1, -1)):
            a, b = ((c-s*(c-x), y) for x, y in (p, q)); k = d-.62*(i % 4)-(.31 if s < 0 else 0); a, b, f = (a, b, e) if a[0] <= b[0] else (b, a, e[::-1])
            if abs(a[0]-b[0]) < .02: g.vlak((a[0]-h/2, min(a[1], b[1]), a[0]+h/2, max(a[1], b[1])), k, k, mat)
            else: balk_78(g, a, b, h, k, -k, f, mat=mat)


def zolder_79(g, c, p, q, R, b, h, t, ub=-14., d=1.4, u0=4.):
    """De zoldering op de lijn van p naar q (de bovenkant van het spantbeen): ribben van b bij h op de plaatsen R en daarboven het beschot, dat bij ub begint."""
    a = math.degrees(math.atan2(q[1]-p[1], q[0]-p[0])); n = (math.sin(math.radians(a)), -math.cos(math.radians(a)))

    def helft(P, s):
        for x in R: y = p[1]+(q[1]-p[1])*(x-p[0])/(q[0]-p[0]); gording_78(g, *P(x+n[0]*h/2, y+n[1]*h/2), b, h, u0, t, s*a)
        dek_78(g, *sorted((P(*p), P(*q))), ub, t, d, 5.4, op=h+.05); dek_78(g, *sorted((P(*p), P(*q))), u0+.4, u0-1.4, d, 300, NOTEN, op=h+.05)
    beide_79(g, c, helft)


def dak_79(g, c, p, q, h, U, t, b=3.4, mat=PAN, dd=1.2, bd=9., snee='ll'):
    """Het dak op de lijn van p (de goot) naar q (de nok): sporen op de diepten U, daarop beschot en pannen of leien vanaf achter het voorste spant."""
    def helft(P, s): k = sorted((P(*p), P(*q))); sporen_78(g, *k, h, U, b, snee); dek_78(g, *k, t*.4, t, 1.1, 6); dek_78(g, *k, t*.68, t, dd, bd, mat, op=1.2)
    beide_79(g, c, helft)


def muren_79(g, c, V, t, onder=(), laag=4.4, kop=8.4, zij=(1, 1)):
    """De twee buitenmuren in doorsnede; V is de linkermuur, `onder` = (x0, x1, x2, y0, y1) het dunnere stuk eronder met de negge van het venster."""
    def helft(P, s):
        muur_78(g, [P(x, y) for x, y in (V if hasattr(V[0], '__len__') else [(V[0], V[1]), (V[2], V[1]), (V[2], V[3]), (V[0], V[3])])], 5, t, laag, kop, zij=zij)
        if onder: x0, x1, x2, y0, y1 = onder; muur_78(g, box(min(P(x0, 0)[0], P(x1, 0)[0]), y0, max(P(x0, 0)[0], P(x1, 0)[0]), y1), 5, t, laag, kop); w = sorted((P(x1, 0)[0], P(x2, 0)[0])); g.vlak((w[0], y0, w[1], y1), t*.3, -t, N); g.vlak((w[0], y0, w[1], y1), t*.86, -t+.4, WIT) if y1-y0 > 90 else None
    beide_79(g, c, helft)


def aan_79(g, P, v, u, d, mat=HOUT, klein=.1):
    """Een plat stuk met de omtrek v, in de maten van de linkerhelft."""
    g.vlak([P(*q) for q in v], u, d, mat, klein=klein)


def lancet_79(x0, x1, y0, y1, lob=True):
    """De opening tussen twee stijltjes: bovenaan een spitsboog, met `lob` een driepas."""
    c, w = (x0+x1)/2, x1-x0
    if lob: return unary_union([Point(c, y0+.36*w).buffer(.3*w, quad_segs=4), Polygon([(c-.2*w, y0+.24*w), (c, y0-.02*w), (c+.2*w, y0+.24*w)]), *[Point(c+s*.2*w, y0+.8*w).buffer(.3*w, quad_segs=4) for s in (-1, 1)], box(x0, y0+.86*w, x1, max(y1, y0+.9*w))])
    return Polygon([(x0, y1), (x0, y0+.9*w), (x0+.12*w, y0+.5*w), (c, y0), (x1-.12*w, y0+.5*w), (x1, y0+.9*w), (x1, y1)])


def opengewerkt_79(g, v, gaten, u, d, mat=HOUT, klein=.15):
    """Een plank met openingen; v en de gaten zijn vormen in plaatmaten."""
    q = v.difference(unary_union(gaten).buffer(0)) if gaten else v; [g.vlak(e, u, d, mat, klein=klein) for w in delen(q) for e in ([w] if not w.interiors else stukken_(w))]


def pas_79(x, y, r, n=4, a0=0.): return unary_union([Point(x+r*.5*math.cos(a0+2*math.pi*i/n), y+r*.5*math.sin(a0+2*math.pi*i/n)).buffer(r*.42, quad_segs=4) for i in range(n)]+[Point(x, y).buffer(r*.3, quad_segs=3)])


def rond_79(g, x, y, r, u, d, n=4, mat=HOUT):
    """Een ring met een vierpas (of met n = 0 alleen een ring)."""
    v = Point(x, y).buffer(r, quad_segs=8); opengewerkt_79(g, v, [pas_79(x, y, r*.8, n)] if n else [Point(x, y).buffer(r*.68, quad_segs=8)], u, d, mat); rand_78(g, v, r*.14, u, .8, NOTEN)


def boogbalk_79(g, P, bu, bi, u, d, naad=(), bies=1., mat=HOUT):
    """Een gebogen karbeel of boogschinkel tussen de lijnen bu en bi (in dezelfde richting), met een geschilderde bies langs de onderkant."""
    n = 9; a, b = vloei(bu, n), vloei(bi, n); v = Polygon([P(*q) for q in a+b[::-1]]).buffer(0); [g.vlak(e, u, d, mat) for e in delen(v)]
    w = LineString([P(*q) for q in b]).buffer(bies, cap_style=2).intersection(v); [g.vlak(e, u+.6, -u+.2, NOTEN, klein=.1) for e in delen(w)] if bies else None
    for x, y in naad: schijf(g, *P(x, y), [(1.2, 0), (1.1, .7), (.3, 1)], u, STAAL)


def hanger_79(g, x, y0, y1, r, uit=0., mat=HOUT):
    """Een gedraaide hangknop van y0 tot y1, op zijn dikst r."""
    h = y1-y0; gedraaid(g, x, uit, [(r*a, y0+h*b) for a, b in ((.62, 0), (.62, .05), (1, .1), (1, .15), (.55, .2), (.48, .32), (.9, .38), (1, .43), (.9, .48), (.5, .53), (.62, .62), (.8, .72), (.74, .8), (.36, .88), (.3, .92), (.05, 1))], mat=mat)


def pennen_79(g, P, u, r=.9):
    """Houten toognagels."""
    for x, y in P: schijf(g, x, y, [(r, 0), (r, .5), (.2, .8)], u, NOTEN)


def lijst_79(g, P, y, x0, x1, u, d=.7, b=1., mat=NOTEN): (lambda e: g.vlak((e[0], y, e[1], y+b), u+d, .2-u, mat, klein=.1))(sorted((P(x0, 0)[0], P(x1, 0)[0])))


# ---- figuur 1: hangwerk met een open schot onder de zoldering ----
def fig_1a(g):
    c, L = 250., 74.; t = -L-6; Z = lambda x, o=0.: 302.4-(x-76)*.3718+o; stijl = 10.75

    def spant():
        leden_79(g, c, [((51, 309.6), (c, 90), 8.6, 'w.'), ((76, 306), (c+4, 240), 8, 'l.'), ((147, 199.6), (240, 235.6), 7.4, '..'), ((192, 151.4), (2*c-192, 151.4), 7.4), ((c, 96), (c, 312), 9), ((74, 305.4), (2*c-74, 305.4), 8.2)])
        def helft(P, s):
            v = Polygon([P(100, 301.4), P(245.6, 301.4), P(245.6, 249.6), P(116, 297.8)]); gaten = [Polygon([P(*q) for q in lancet_79(x+1.4, x+stijl-1.4, Z(x+stijl/2, 14.4), 299.4).exterior.coords]) for x in (127.4+stijl*i for i in range(11))]; opengewerkt_79(g, v, gaten, 1.6, 1.6); lijst_79(g, P, 308.4, 84, 245, 3.4, .6, 1.2); lijst_79(g, P, 301.2, 84, 245, 3.4, .6, 1.2)
            for i, w in enumerate(([(75, 309.6), (100, 309.6), (99, 312), (95, 313.4), (93, 316), (75, 316)], [(75, 316), (92, 316), (90.6, 319.6), (86, 321), (84, 324), (75, 324)], [(75, 324), (83, 324), (81, 328), (79.4, 334), (77, 338), (75, 338)])): aan_79(g, P, w, 3.6-.5*i, 3.6-.5*i)
            pennen_79(g, [P(195, 151.4), P(154, 201.4)], 4.6)
        beide_79(g, c, helft); hanger_79(g, c, 311.6, 341, 5.4); pennen_79(g, [(c, 151.4), (c, 262)], 4.6); g.vlak((c-1.2, 125, c+1.2, 133), 5.2, -3, NOTEN, klein=.1); g.vlak((c-6, 240, c+6, 246), 4.8, 4.8, NOTEN)
    diep_78(g, (0, L), spant); dak_79(g, c, (47, 308.6), (c, 85), 6.6, [-L/4*i-1 for i in range(1, 5)], t, snee='wl')
    zolder_79(g, c, (72, 298.4), (c, 233), [102, 131, 160.6, 190, 219.6], 7.4, 4.6, t); gording_78(g, c, 98.6, 9.6, 10, 5, t); gording_78(g, c, 230.4, 10, 5.4, 5, t)
    beide_79(g, c, lambda P, s: (gording_78(g, *P(161.4, 197.6), 6.4, 9, 5, t), gording_78(g, *P(70.6, 298.6), 9, 9.6, 5, t, -s*40), aan_79(g, P, [(45, 308.8), (75, 308.8), (75, 310.6), (54, 317), (51, 318), (47, 312)], 5.6, -t, N)))
    muren_79(g, c, (51, 310.8, 74.6, 339), t, (51, 60, 74.6, 339.2, 363))


def fig_1b(g):
    """Het kraagstuk onder de trekbalk op grotere schaal: twee sleutelstukken met wiggen aan elkaar gewerkt."""
    A = [(59.4, 370.4), (182.4, 370.4), (180.4, 376), (183.4, 381), (180.4, 386), (183.4, 391), (181, 395), (184.4, 397), (184.4, 403.6), (59.4, 403.6)]
    B = [(59.4, 404.2), (166, 404.2), *vloei([(160, 404.4), (154.6, 406), (153, 411), (148.6, 415), (141, 411.8), (133, 414), (128.4, 421), (127.4, 431)], 5), (59.4, 431)]
    C = [(59.4, 431.6), (127.4, 431.6), (130, 440), (127, 449.4), *vloei([(122.6, 446), (118, 448), (111, 445), (104, 438), (95, 436), (87, 439), (82.4, 448), (84.4, 458), (91.4, 463)], 5), *vloei([(88.4, 468.6), (80.6, 472), (74, 484), (69.4, 500), (66.4, 511), (61.4, 513)], 5), (59.4, 513)]
    for i, w in enumerate((A, B, C)): v = Polygon(w).buffer(0); g.vlak(v, 12-i, 12-i, HOUT); [g.vlak(e, 13.6-i, 13.6-i, HOUT) for e in delen(v.buffer(-2.6, join_style=1)) if e.area > 4]
    for x, y in ((76, 404), (118, 404), (76, 431.3)): g.vlak((x-4, y-2.6, x+4, y+2.6), 14.4, 14.4, NOTEN); g.vlak([(x-4, y-2.6), (x+4, y-.6), (x+4, y+.4), (x-4, y-1.6)], 14.8, -13, HOUT, klein=.1)
    muur_78(g, (47, 402, 59, 527), 17, -17, 8, 12); g.vlak([(47, 370), (66, 370), (67, 375), (72.6, 379), (70, 384), (64.4, 387), (61.6, 393), (59, 401.6), (47, 401.6)], -14, 34, N); g.vlak([(47, 370), (59, 370), (59, 401.6), (47, 401.6)], 17, 30, N)


# ---- figuur 2: hangwerk met twee hangstijlen, karbeelen en gesneden zwikken ----
def spant_2_79(g):
    c = 279.7
    leden_79(g, c, [((56, 590), (c, 324.6), 6.6, 'w.'), ((86, 589), (170, 487), 7, 'w.'), ((112, 589.6), (c+26, 489.6), 7.6, 'w.'), ((170, 451), (219, 393.6), 7, 'w.'), ((212, 400), (2*c-212, 400), 8), ((166, 480.4), (2*c-166, 480.4), 9.2), ((168.4, 444), (168.4, 610), 10.4), ((c, 335), (c, 476), 10.4), ((80, 593.4), (2*c-80, 593.4), 11.2)], 4.4)

    def helft(P, s):
        for y in (588.2, 590.6, 595.2, 597.6): lijst_79(g, P, y, 88, c, 4.4)
        boogbalk_79(g, P, [(174, 588), (176, 575), (184, 561), (199, 549), (222, 536.4), (c, 506.6)], [(177.6, 588), (180.4, 576), (189, 563), (203, 552.4), (225, 540), (c, 511)], 3, 3); aan_79(g, P, [(173.6, 586), (173.6, 558.6), (208, 541), (190, 553), (179, 566), (175, 578)], 1.8, 1.8)
        v = Polygon([P(118, 587.4), P(163, 587.4), P(163, 563.4)]); opengewerkt_79(g, v, [Point(P(153, 577.4)).buffer(6.4)], 2, 2); rand_78(g, v, 1.4, 2, 1); rond_79(g, *P(153, 577.4), 8.4, 2.6, 2.6, 0)
        boogbalk_79(g, P, [(162, 601), (134, 606.4), (109, 621), (93, 645), (88, 676)], [(162, 606), (137, 611.4), (113.4, 625.4), (98.6, 648), (93.4, 676)], 3.4, 3.4, bies=1.2); v = Polygon([P(*q) for q in [(90, 599.2), (162, 599.2), (162, 602), *vloei([(162, 602), (134, 607.4), (109, 622), (94, 646)], 6), (90, 646)]]).buffer(0); opengewerkt_79(g, v, [Point(P(98, 611.4)).buffer(11)], 1.6, 1.6); rond_79(g, *P(98, 611.4), 12.6, 2.4, 2.4)
        aan_79(g, P, [(84.6, 599.2), (90, 599.2), (90, 668), (84.6, 668)], 4, 4); lijst_79(g, P, 668, 83.6, 95, 3.4, 1.6, 2.4); hanger_79(g, P(89, 0)[0], 670, 692, 4.6); hanger_79(g, P(168.4, 0)[0], 609.6, 633, 6); lijst_79(g, P, 607, 162, 175, 3.4, 2, 2.4)
        pennen_79(g, [P(168.4, 456), P(219, 400), P(168.4, 480)], 5); aan_79(g, P, [(167.2, 519), (169.6, 519), (169.6, 529), (167.2, 529)], 5, 5, NOTEN)
    beide_79(g, c, helft); pennen_79(g, [(c, 400)], 4.6); g.vlak((c-2.6, 344, c+2.6, 384), 3.4, 3.4, NOTEN)


def fig_2(g):
    c, L = 279.7, 64.; t = -L-6; diep_78(g, (0, L), lambda: spant_2_79(g)); dak_79(g, c, (52, 588), (c, 318), 5.4, [-L/4*i-1 for i in range(1, 5)], t, mat=LEI, snee='wl'); zolder_79(g, c, (92, 590), (c, 494), [98.6, 124, 150, 175.4, 202, 227, 253], 7.4, 5, t); gording_78(g, c, 338, 10.4, 9.6, 5.4, t); gording_78(g, c, 491, 9, 7, 5.4, t)
    beide_79(g, c, lambda P, s: (gording_78(g, *P(158.6, 478), 10, 10, 5, t, -s*50), gording_78(g, *P(69, 584), 12, 7.4, 5, t), gording_78(g, *P(66, 599.4), 5, 4, 5, t), gording_78(g, *P(82, 598.4), 5, 4, 5, t), aan_79(g, P, [(50, 588.4), (62, 588.4), (62, 600), (56, 600), (53, 594), (50, 591)], 5.6, -t, N)))
    muren_79(g, c, [(55, 601.6), (84, 601.6), (84, 636), (55, 636)], t, (55, 67, 84, 636.2, 692))


# ---- figuur 3: flauwer dak met een geschulpte rand langs de zoldering ----
def fig_3(g):
    c, L = 273.7, 60.; t = -L-6; k = .394; Z = lambda x, o=0.: 684+k*(c-x)+o

    def spant():
        leden_79(g, c, [((62, 749), (c, 614.4), 7, 'w.'), ((92, 750), (200, 678), 6, 'w.'), ((94, 751), (c+24, 678), 6.8, 'w.'), ((202.6, 654), (202.6, 756), 7.4), ((200, 668.4), (2*c-200, 668.4), 7), ((c, 613), (c, 676), 7.4), ((79, 755), (2*c-79, 755), 8.4)])
        def helft(P, s):
            lijst_79(g, P, 751.2, 82, c, 3.4); lijst_79(g, P, 757.6, 82, c, 3.4, .7, 1.4); n = math.hypot(1, k); a = [(118+11.9*i) for i in range(13)]; v = Polygon([P(114, Z(114, 3)), P(c, Z(c, 3)), P(c, Z(c, 6)), P(114, Z(114, 6))]).buffer(0)
            tand = unary_union([Polygon([P(x-3.4, Z(x-3.4, 5.6)), P(x+3.4, Z(x+3.4, 5.6)), P(x+1.4, Z(x, 9)), P(x+1.2, Z(x, 12)), P(x-1.2, Z(x, 12)), P(x-1.4, Z(x, 9))]) for x in a if abs(x-202.6) > 6]+[Point(P(x, Z(x, 13))).buffer(2.3, quad_segs=3) for x in a if abs(x-202.6) > 6]+[v]).difference(box(P(202.6, 0)[0]-3.7, 0, P(202.6, 0)[0]+3.7, 999)); [g.vlak(e, 2, 2, HOUT) for e in delen(tand.intersection(box(0, 0, 999, 750.8)))]
            hanger_79(g, P(202.6, 0)[0], 758, 783, 4.6); [schijf(g, *P(202.6, y), [(1.8, 0), (1.7, .8), (.4, 1.4)], 3.6, STAAL) for y in (711, 756.4)]
            for i, w in enumerate(([(79, 759.4), (111, 759.4), (108, 763), (101, 764.6), (99, 767), (79, 767)], [(79, 767), (98, 767), (95, 770.4), (90, 771.4), (87, 776), (82, 779), (79, 779)])): aan_79(g, P, w, 3.4-.5*i, 3.4-.5*i)
        beide_79(g, c, helft); hanger_79(g, c, 684, 697, 3)
    diep_78(g, (0, L), spant); dak_79(g, c, (56, 748.6), (c, 609), 5.4, [-L/4*i-1 for i in range(1, 5)], t, snee='wl'); zolder_79(g, c, (84, 755), (c, 680.2), [90, 113, 136.6, 160, 184, 208, 231, 252.6], 6.6, 4.6, t); gording_78(g, c, 617, 7, 9, 5, t); gording_78(g, c, 677.4, 7.4, 6, 5, t)
    beide_79(g, c, lambda P, s: (gording_78(g, *P(196, 666.4), 8, 7, 5, t, -s*33), gording_78(g, *P(131.6, 708.6), 6, 5, 5, t, -s*33), gording_78(g, *P(69, 749.6), 9, 4.6, 5, t), aan_79(g, P, [(50, 748), (60, 748), (60, 752.4), (79, 752.4), (79, 759), (56, 759), (53, 754)], 5.6, -t, N)))
    muren_79(g, c, (53.4, 759.4, 79, 786), t, laag=5)


# ---- figuur 4: verhoogd middenstuk met een ijzeren trekstang ----
def spant_4_79(g):
    c = 842.6
    leden_79(g, c, [((664, 268), (c, 86.6), 5.4, 'w.'), ((691, 261), (c, 107), 6.4, 'w.'), ((803, 140), (840, 181), 6, '..'), ((c, 84), (c, 196), 7), ((727, 202), (2*c-727, 202), 6.4), ((752.6, 206), (752.6, 268), 6.6), ((676, 261), (752, 261), 5.4), ((754, 214.4), (2*c-754, 214.4), 5.6)])

    def helft(P, s):
        boogbalk_79(g, P, [(755.4, 266), (757, 253), (765, 242), (781, 234.4), (c, 216.4)], [(759.4, 266), (761, 255), (768, 245.6), (783, 238.4), (c, 221)], 3, 3); v = Polygon([P(*q) for q in [(755.6, 217.2), (836, 217.2), (781, 234), (765, 241.6), (757, 252), (755.6, 252)]]); m = Polygon([P(*q) for q in [(778, 220), (818, 220), (786, 229.4), (775, 233)]]); opengewerkt_79(g, v, [Point(P(765.4, 226.6)).buffer(6.6), m], 1.4, 1.4); rond_79(g, *P(765.4, 226.6), 8, 2.2, 2.2)
        aan_79(g, P, [(747.4, 206), (749.2, 206), (749.2, 262), (747.4, 262)], 3, 3, NOTEN); lijst_79(g, P, 216.4, 756, c, 3); lijst_79(g, P, 263, 688, 749, 3); hanger_79(g, P(752.6, 0)[0], 267.6, 302, 5)
        boogbalk_79(g, P, [(681.6, 290), (684, 278), (690, 270), (704, 264)], [(684.4, 292), (687, 280), (693, 273), (708, 264)], 2.6, 2.6, bies=0); pennen_79(g, [P(806, 143), P(733, 202)], 4.6)
    beide_79(g, c, helft); g.vlak([(c-4, 188), (c+4, 188), (c+4.6, 193), (c, 199), (c-4.6, 193)], 4.6, 4.6, STAAL)
    stang_78(g, (c, 0, 198), (c, 0, 258), .9); stang_78(g, (755, 0, 260.6), (2*c-755, 0, 260.6), 1); gedraaid(g, c, 0, [(.9, 254), (2.6, 256), (1.4, 258), (3.4, 261), (1.4, 264), (2.4, 266), (.3, 269)], mat=STAAL)


def fig_4a(g):
    c, L = 842.6, 72.; t = -L-6; diep_78(g, (0, L), lambda: spant_4_79(g)); dak_79(g, c, (656, 267), (c, 78), 5, [-L/4*i-1 for i in range(1, 5)], t, 3, mat=LEI, snee='wl'); gording_78(g, c, 88, 7, 8, 5, t)
    g.vlak((749, 204, 936.2, 205.4), 5, -3.4, NOTEN, klein=.1); [g.vlak((749, 204, 936.2, 205.4), u, 5.8-u, HOUT, klein=.1) for u in np.arange(-12, t+5, -6)]
    for x in (*np.arange(772.6, 920, 23.3),): g.vlak((x-3, 205.4, x+3, 211.4), 5, -t, HOUT)

    def helft(P, s):
        gording_78(g, *P(785, 145), 7.4, 7, 5, t, -s*45); gording_78(g, *P(728, 203), 7, 7, 5, t, -s*45); gording_78(g, *P(686.6, 257), 6.4, 6.4, 5, t); a = sorted((P(683, 0)[0], P(748, 0)[0])); g.vlak((a[0], 251.6, a[1], 253), 5, -3.4, NOTEN, klein=.1); [g.vlak((a[0], 251.6, a[1], 253), u, 5.8-u, HOUT, klein=.1) for u in np.arange(-12, t+5, -6)]
        [g.vlak((P(x, 0)[0]-2.8, 253, P(x, 0)[0]+2.8, 258.4), 5, -t, HOUT) for x in (705, 729)]; w = sorted((P(745.6, 0)[0], P(747.4, 0)[0])); [g.vlak((w[0], 206, w[1], 258), u, 5.8-u, HOUT, klein=.1) for u in np.arange(-5, t+5, -6)]
        aan_79(g, P, [(655, 266.6), (681, 266.6), (681, 268.4), (662, 274), (658, 270)], 5.6, -t, N)
    beide_79(g, c, helft); muren_79(g, c, (659, 268.8, 681.4, 303), t, (661.6, 668, 681.4, 303.2, 338))


def fig_4b(g):
    """Langsdoorsnede: de spanten van voren gezien, met daarachter het zijvlak van het verhoogde middenstuk."""
    x0, x1 = 467, 650; S = [473, 493.4, 515.4, 536.6, 557.6, 579, 600.2, 621.4, 642.6]; K = (515.4, 600.2); D = lambda y: -(y-82)*1.02; U = -88.
    g.vlak((x0, 81.6, x1, 83.2), 2, 5, LEI, klein=.1); g.vlak((x0, 89, x1, 95), 3.4, 4, HOUT); [g.vlak((x-2.6, 83.2, x+2.6, 89), 4, 5, HOUT) for x in S]
    for x in S: dwars_78(g, x-2.2, x+2.2, [(90, D(90)+0), (90, D(90)+6), (204, D(204)+6), (204, D(204))])
    dwars_78(g, x0, x1, [(145, D(145)+6.2), (145, D(145)+13), (152, D(152)+13), (152, D(152)+6.2)]); dwars_78(g, x0, x1, [(203, -122), (203, -114), (207, -114), (207, -122)])
    for x in K:
        g.vlak((x-3.4, 95, x+3.4, 188), 3, 3, HOUT); [balk_78(g, *sorted(((x+m*2, 124), (x+m*30, 95.4))), 5, 2.4, -2.4, 'lw' if m > 0 else 'wl') for m in (-1, 1)]; g.vlak((x-3.8, 184, x+3.8, 212), 5, 120, HOUT); g.vlak((x-2.6, 186, x+2.6, 199), 5.6, -4, STAAL); g.vlak((x-4.4, 212, x+4.4, 217.4), 4, 92, HOUT); stang_78(g, (x, 0, 217), (x, 0, 262), .9); gedraaid(g, x, 0, [(.9, 254), (2.6, 256), (1.4, 258), (3.4, 261), (1.4, 264), (2.4, 266), (.3, 269)], mat=STAAL)
        g.vlak((x-4, 212, x+4, 278), U+8, 88, HOUT); [g.vlak((x+m*3-.6, 218, x+m*3+.6, 270), U+8.7, 80, NOTEN, klein=.1) for m in (-1, 1)]; hanger_79(g, x, 277.6, 304, 5.4, U+4)
    g.vlak((x0, 209.4, x1, 211.4), U+4, 104, HOUT); g.vlak((x0, 211.4, x1, 216.4), U+3, 92, NOTEN); g.vlak((x0, 253.4, x1, 262.4), U+5, 92, HOUT); [g.vlak((x0, y, x1, y+1.2), U+5.7, 92, NOTEN, klein=.1) for y in (253.6, 260.8)]
    v = box(x0, 216.4, x1, 253.4); L = [474, 488.4, 503, 527.4, 542, 556.8, 571.6, 586, 613.2, 628, 642.8]; opengewerkt_79(g, v, [lancet_79(x-4.4, x+4.4, 220.4, 250.6, False).intersection(v.buffer(-.4)) for x in L], U+2, 90); g.vlak(v, U-1.6, 91, WIT); [rand_78(g, lancet_79(x-5.6, x+5.6, 218.6, 251.6, False), 1.2, U+2, .7, NOTEN) for x in L]
    for x in (*K, K[0]-84.8, K[1]+84.8):
        for m in (-1, 1):
            f = lambda q: (x+m*q[0], q[1]); w = Polygon([f(q) for q in vloei([(3.8, 284), (7, 279), (11, 272.6), (19, 268.6), (42.4, 262.4)], 6)+vloei([(42.4, 267), (21, 273), (14, 277), (10, 283), (3.8, 292)], 6)]).buffer(0).intersection(box(x0, 0, x1, 999)); [g.vlak(e, U+4, 90, HOUT) for e in delen(w)]; w = Polygon([f(q) for q in [(3.8, 262.4), (42.4, 262.4), *vloei([(42.4, 262.4), (19, 268.6), (11, 272.6), (7, 279), (3.8, 284)], 6)]]).buffer(0).intersection(box(x0, 0, x1, 999)); [g.vlak(e, U+2, 90, HOUT) for e in delen(w)]; [rand_78(g, e.buffer(-1), .9, U+2, .8, NOTEN) for e in delen(w)]


# ---- figuur 5: zoldering op boogschinkels ----
def fig_5a(g):
    c, L = 840.7, 70.; t = -L-6; bu = [(679, 612), (683.4, 575), (697, 530), (726, 481), (769, 444), (808, 422.6), (c, 408)]; bi = [(686.4, 612), (691, 577), (704.4, 535), (733, 489), (774, 453.6), (811, 433), (c, 419.6)]

    def spant():
        leden_79(g, c, [((672, 492), (c, 298.6), 6.6, 'w.'), ((684, 499.4), (c+4, 401.6), 6.4, 'w.'), ((723, 477), (759.6, 396), 7, 'ww'), ((752, 392), (2*c-752, 392), 7.4), ((c, 300), (c, 400), 7.4), ((662, 500.6), (725, 500.6), 7)])

        def helft(P, s):
            boogbalk_79(g, P, bu, bi, 3, 3, [(691.6, 565), (704, 531), (730, 485), (771.6, 448.6), (810, 427.6)], 1.2); m = [((a+e)/2, (b+f)/2) for (a, b), (e, f) in zip(bu, bi)]; w = LineString([P(*q) for q in vloei(m, 9)]).buffer(.5, cap_style=2); [g.vlak(e, 3.6, -2.8, NOTEN, klein=.1) for e in delen(w)]
            g.vlak(Polygon([P(*q) for q in [(745, 460), (812, 418.6), (c, 402), (c, 408.4), *vloei([(808, 423), (769, 444.4), (745, 463)], 5)]]).buffer(0), 1.4, 1.4, HOUT)
            v = Polygon([P(*q) for q in [(680.4, 504.2), (712, 504.2), *vloei([(711, 506), (697, 531), (688, 556)], 5), (680.4, 590)]]).buffer(0); opengewerkt_79(g, v, [Point(P(689.4, 514.4)).buffer(6.4), Polygon([P(682.4, 529), P(689, 527), P(684.6, 552), P(682.4, 562)])], 1.6, 1.6); rond_79(g, *P(689.4, 514.4), 7.8, 2.4, 2.4); aan_79(g, P, [(678.2, 504.2), (681, 504.2), (681, 612), (678.2, 612)], 2.8, 2.8)
            pennen_79(g, [P(757, 392), P(720, 500), P(729, 463)], 4.6); aan_79(g, P, [(745.4, 420), (748, 421), (744, 430), (741.4, 429)], 4.6, 4.6, NOTEN)
            for i, w in enumerate(([(678, 611.6), (690.4, 611.6), (691.6, 614), (690, 616), (688, 617.6), (678, 617.6)], [(678, 617.6), (687, 617.6), (688, 620.4), (686.4, 622.4), (678, 622.4)], [(678, 622.4), (686, 622.4), (681, 636), (678, 641)])): aan_79(g, P, w, 5-1.1*i, 5-1.1*i, NOTEN if not i else HOUT)
        beide_79(g, c, helft); g.vlak((c-1.2, 326.6, c+1.2, 334.4), 4.6, -3, NOTEN, klein=.1); g.vlak((c-4.4, 398, c+4.4, 410), 3.4, 3.4, NOTEN)
    diep_78(g, (0, L), spant); dak_79(g, c, (668, 477.6), (c, 278), 5.4, [-L/4*i-1 for i in range(1, 5)], t, snee='wl'); zolder_79(g, c, (676, 501), (c, 398.6), [694, 718, 741, 755+10, 787, 811], 7.2, 5, t); gording_78(g, c, 302, 8, 9.4, 5, t); gording_78(g, c, 395.6, 9, 7, 5, t)
    beide_79(g, c, lambda P, s: (gording_78(g, *P(755, 399), 7.4, 7.4, 5, t), gording_78(g, *P(667, 495.6), 9, 8, 5, t), aan_79(g, P, [(647, 476.4), (669, 476.4), (669, 478.6), (661, 487), (661, 500.6), (655, 500.6), (653, 494), (648, 482)], 5.6, -t, N), g.vlak((min(P(650, 0)[0], P(663, 0)[0]), 477.4, max(P(650, 0)[0], P(663, 0)[0]), 478.4), 6, -t+.4, LOOD, klein=.1)))
    muren_79(g, c, (657, 501, 677.6, 538), t, (657, 663.6, 677.6, 538.2, 642))


def fig_5b(g):
    """Links de kraagsteen van opzij, rechts de doorsnede van de boogschinkel: vijf planken en een gesneden neus."""
    x = 548.4; plan = lambda a, b, n: [(0, -b), (a-n, -b), (a, -b*.36), (a, b*.36), (a-n, b), (0, b)]
    def ring(a, b, n, y0, y1, m=N): g.zet(m, 2, round(g.H-y1, 2), round(g.H-y0, 2), [round(v, 2) for p, q in plan(a, b, n) for v in (x+p, q)])
    for a, b, n, y0, y1 in ((36, 13, 12, 386.4, 388.4), (42, 16, 14, 388.4, 390.4), (44, 17, 14.6, 390.4, 393.4), (41, 15.6, 13.6, 393.4, 395.4), (38, 14.4, 12.6, 395.4, 397.4), (31.6, 12.4, 10.6, 397.4, 407.4), (32.6, 13, 11, 407.4, 409.4), (30, 11.8, 10, 409.4, 417)): ring(a, b, n, y0, y1)
    for d, f in ((11.8, .62), (8, .84), (4.2, 1)): g.vlak([(x, 417), (x+30*f, 417), (x+3.2, 417+53*f), (x, 417+54*f)], d, d, N)
    B = lambda x0, x1, d, m=HOUT: g.vlak((x0, 362, x1, 386.4), d, d, m)
    for i in range(5): u = -10.4+4.16*i; g.vlak((x, 362, x+24.6, 386.4), round(u+4.06, 2), round(-u, 2), HOUT)
    g.zet(HOUT, 2, round(g.H-386.4, 2), round(g.H-362, 2), [round(v, 2) for p, q in ((24.6, -6), (30, -5), (39, -1), (39, 1), (30, 5), (24.6, 6)) for v in (x+p, q)]); muur_78(g, (538, 362, 548, 472), 18, -18, 8, 9)
    # de doorsnede ligt plat voor de kijker: het snijvlak met de planken en eronder de omtrek van de lijst
    g.vlak([(607.6, 375), (632, 375), (651, 385.6), (651, 396.4), (632, 407), (607.6, 407)], -6, 12, N); g.vlak([(609, 377), (631.4, 377), (648.6, 386.6), (648.6, 395.4), (631.4, 405), (609, 405)], -4.6, 8, N)
    for i in range(5): y = 380.6+4.16*i; g.vlak((608.6, y, 633, y+4.06), 6, 10, HOUT)
    g.vlak([(633.2, 385), (638.6, 386), (647.6, 390), (647.6, 392), (638.6, 396), (633.2, 397)], 6, 10, HOUT); g.vlak((600, 364, 607.4, 418), 4, 14, N)


# ---- figuur 6: een stelsel van vaste driehoeken; het spant is getekend op de maat van figuur 6c ----
C_6, Y_6, F_6 = 694., 747., 1/2.03


def helft_6(g, top, links):
    """De rechterhelft van het spant; `top` is de plaats waar het dakbeen ophoudt en `links` waar de kruisschoor begint."""
    R = lambda x, o=0.: 884-(1030-x)*1.027+o; B = lambda p, q, h, d, e='..': balk_78(g, p, q, h, d, -d, e)
    B((top, R(top, 37.4)), (978, R(978, 37.4)), 15.6, 6.4, 'lw'); B(links, (864, 718.6), 11, 8.4); B((C_6, 763.4), (856, 806), 10.4, 7, 'l.'); B((866, 816), (972, 843.6), 18, 7.6, 'll'); g.vlak((854, 716, 865.4, 905), 9, 9, HOUT); g.vlak((860, 870.6, 1026, 883.6), 7, 7, HOUT)
    [g.vlak((x, 742, x+1.6, 876), 9.8, -8, NOTEN, klein=.1) for x in (855.4, 862.6)]; pennen_79(g, [(859.6, 748), (859.6, 808), (834, 726), (945, 832)], 9.8, 1.8)
    P = lambda x, y: (x, y); boogbalk_79(g, P, [(C_6, 768), (760, 785), (800, 796), (826, 807), (844, 826), (852, 852)], [(C_6, 773), (758, 790), (797, 801), (820, 811), (837, 829), (844.4, 852)], 5.6, 5.6, bies=1.4); v = Polygon([(800, 796.4), (854, 811), (854, 852), (851.6, 851), *vloei([(844, 826), (826, 807), (800, 796.4)], 5)]).buffer(0); opengewerkt_79(g, v, [Polygon([(834, 809), (850.6, 813.6), (850.6, 830), (845, 820)])], 3, 3); g.vlak([(842, 852), (854, 852), (854, 860), (846, 858)], 7.4, 7.4, NOTEN)
    boogbalk_79(g, P, [(866, 884), (900, 888), (930, 903), (955, 932), (969, 970), (972, 994)], [(866, 890), (897, 894), (924, 908), (947, 936), (960, 972), (963, 994)], 6, 6, bies=1.4); v = Polygon([(905, 884), (975, 884), (975, 994), (972, 994), *vloei([(969, 970), (955, 932), (930, 903), (905, 890)], 5)]).buffer(0); gaten = [box(a, 887, b, y) for a, b, y in ((936, 943.4, 896), (946, 953, 908), (955.6, 962.4, 922), (965, 972, 945))]; opengewerkt_79(g, v, [e.intersection(v.buffer(-2)) for e in gaten], 3.4, 3.4)
    for i, w in enumerate(([(960, 993), (975, 993), (975, 998), (962, 998)], [(963, 998), (975, 998), (975, 1004), (965, 1004), (966, 1001)], [(966, 1004), (975, 1004), (975, 1016), (970, 1010)])): g.vlak(w, 9-1.4*i, 9-1.4*i, NOTEN if not i else HOUT)
    g.vlak((852, 872, 867.4, 876), 10.6, 10.6, NOTEN); g.vlak((852, 896, 867.4, 899), 10.6, 10.6, NOTEN); [g.vlak([(859.6, y-6), (863.4, y), (859.6, y+6), (855.8, y)], 10, -8, NOTEN, klein=.1) for y in (882, 890)]; hanger_79(g, 859.6, 904, 951, 9.4)


def huid_6(g, t, u0, top):
    """Wat in de diepte doorloopt aan de rechterkant: gordingen, zoldering, zijvlak en muur."""
    R = lambda x, o=0.: 884-(1030-x)*1.027+o; n = 45.8
    for x in (836, 988.6): gording_78(g, x, R(x, 27), 14, 14, u0, t, n)
    a = math.degrees(math.atan(.2642)); [gording_78(g, x, 757.6+.2642*(x-C_6)-5.6, 8.4, 11, u0, t, a) for x in (740, 783, 826)]; dek_78(g, (C_6, 755.6), (871, 802.4), -.3*abs(t)*.6, t, 2.8, 10, op=8); dek_78(g, (C_6, 755.6), (871, 802.4), u0+.6, u0-2.6, 2.8, 400, NOTEN, op=8)
    [g.vlak((x-4.4, 860.4, x+4.4, 870.4), u0, -t, HOUT) for x in (871, 917, 964.6)]; m = max(2, round(-t/11)); [g.vlak((868.4, 857.8, 968, 860.2), -10+(t+10)*i/m, (10+t)*-1/m-.5+10-(t+10)*i/m, HOUT, klein=.1) for i in range(m)]; g.vlak((868.4, 857.8, 968, 860.2), u0+.6, 2.6-u0, NOTEN, klein=.1); g.vlak([(968, 857.8), (973, 860), (976, 866), (976, 884), (972.6, 884), (972.6, 868), (968, 860.2)], u0+.6, -t, HOUT)
    [g.vlak((868.4, 797, 873.4, 857.6), -10+(t+10)*i/m, (10+t)*-1/m-.5+10-(t+10)*i/m, HOUT) for i in range(m)]; g.vlak((868.4, 797, 873.4, 857.6), u0+.6, 2.6-u0, NOTEN)
    g.vlak([(975.4, 884.2), (1034, 884.2), (1031, 889), (1026, 892), (1026, 898), (1022, 905), (1020, 905), (1020, 892), (975.4, 892)], u0+1, -t, N)


def fig_6c(g):
    t = -52.; helft_6(g, 826, (670, 771.4)); huid_6(g, t, 9.4, 832); g.vlak((C_6-4.6, 747, C_6+4.6, 757.6), 9.4, -t, HOUT)
    R = lambda x, o=0.: 884-(1030-x)*1.027+o; sporen_78(g, (832, R(832)), (1030, 884), 10, [-26, -46], 8, 'lw'); dek_78(g, (832, R(832)), (1030, 884), -24, t, 2, 12); dek_78(g, (832, R(832)), (1030, 884), -38, t, 2, 18, PAN, op=2.1); balk_78(g, (832, R(832, 7.2)), (1026, R(1026, 7.2)), 10, 6, -2, 'lw')
    muur_78(g, (975.4, 892.4, 1020, 1016), 10, t, 9, 17); g.vlak((1020.2, 905.2, 1024, 1016), 8, -t, WIT)
    dek_78(g, (670, 762), (C_6, 755.6), 10, 7.4, 2.8, 400, NOTEN, op=8); balk_78(g, (670, 769.8), (C_6+2, 763.4), 10.4, 5.8, -5.8, 'll')


def fig_6a(g):
    c, L = 839.7, 72.; y = lambda v: 596+(v-Y_6)*F_6; t = -L-6; f = F_6
    for s in (1, -1):
        m = [s*f, 0, 0, c-s*C_6*f, 0, f, 0, 0, 0, 0, f, (g.H-596)-f*(g.H-Y_6)]; diep_78(g, (0, L), lambda: draai_78(g, m, lambda: helft_6(g, C_6+2, (518, 808)))); draai_78(g, m, lambda: huid_6(g, t/f, 9.4+(.8 if s < 0 else 0), C_6))
    dak_79(g, c, (671, 664), (c, 500), 4.8, [-L/4*i-1 for i in range(1, 5)], t, 3.2, snee='wl'); beide_79(g, c, lambda P, s: balk_78(g, *sorted((P(674, 664.6), P(c, 503.6))), 4.8, 3.4-(.4 if s < 0 else 0), -1.6, 'wl' if s > 0 else 'lw')); gording_78(g, c, 509.6, 7.4, 8, 4.8, t); g.vlak((c-3, 596, c+3, 602), 5.2, -t, HOUT)
    muren_79(g, c, (678, 668.2, 700.4, 703), t, (678, 684, 700.4, 703.2, 736))


def fig_6b(g):
    """Langsdoorsnede door de nok: links en rechts een spant, daartussen de zoldering die van de kijker wegloopt en het open schot van het zijvlak."""
    x0, x1 = 518, 652; K = (535.4, 634.2); S = (535.4, 560, 584.6, 609.2, 634.2); D = lambda y: -(y-500)*1.02; U = -84.; Z = lambda y: -(y-597)*82/23
    g.vlak((x0, 506.6, x1, 514.6), 3.4, 4, HOUT); g.vlak((x0, 509, x1, 511.6), 4, -3, NOTEN); [g.vlak((x-2.4, 500.6, x+2.4, 506.6), 4, 5, HOUT) for x in S]
    for x in S: dwars_78(g, x-2.2, x+2.2, [(507, D(507)), (507, D(507)+6), (596, D(596)+6), (596, D(596))])
    dwars_78(g, x0, x1, [(574.6, D(574.6)+6.2), (574.6, D(574.6)+13), (582.4, D(582.4)+13), (582.4, D(582.4)+6.2)]); g.vlak((x0, 595, x1, 597), 2, 6, NOTEN)
    # het schuine zoldervlak met ribben: van de nok (vooraan) naar het zijvlak (achteraan)
    n = 11; [dwars_78(g, x0, x1, [(597+23*i/n, Z(597+23*i/n)-.3), (597+23*(i+1)/n, Z(597+23*(i+1)/n)+.3), (598.6+23*(i+1)/n, Z(597+23*(i+1)/n)+.3), (598.6+23*i/n, Z(597+23*i/n)-.3)]) for i in range(n)]
    for i in (1, 2, 3): y = 599+5.7*i; u = Z(y); dwars_78(g, x0, x1, [(y, u+4), (y+5.6, u+3), (y+4, u-5), (y-1, u-4)])
    for x in K:
        dwars_78(g, x-3, x+3, [(512, D(512)+7), (512, D(512)+14), (597, D(597)+14), (597, D(597)+7)]); dwars_78(g, x-3.6, x+3.6, [(600, 2), (607, 2), (630, U), (623, U)]); dwars_78(g, x-3.4, x+3.4, [(601, 0), (594, 0), (578, -78), (584, -78)])
        g.vlak((x-4.6, 583, x+4.6, 668), U+5, 86, HOUT); [g.vlak((x+m*3.4-.6, 630, x+m*3.4+.6, 666), U+5.7, 82, NOTEN, klein=.1) for m in (-1, 1)]; g.vlak((x-6, 656, x+6, 662), U+7, 86, HOUT); hanger_79(g, x, 667.6, 698, 5, U); g.vlak([(x-4, 662), (x+4, 662), (x, 668)], U+7.4, 80, NOTEN)
        dwars_78(g, x-3.4, x+3.4, [(652, U-4), (668, U-4), (674, -100), (690, -118), (716, -124), (716, -130), (652, -130)]); hanger_79(g, x, 716, 729, 5, -124)
    v = box(x0, 624, x1, 650); L = [522+11*i for i in range(13)]; L = [x for x in L if all(abs(x-k) > 8.6 for k in K)]; opengewerkt_79(g, v, [lancet_79(x-3.8, x+3.8, 628, 647.4, False).intersection(box(x0+.5, 0, x1-.5, 999)) for x in L], U+2, 86); g.vlak(v, U-1.4, 87, WIT)
    g.vlak((x0, 650, x1, 656), U+3.4, 88, HOUT); g.vlak((x0, 652, x1, 653.6), U+4, 88, NOTEN); g.vlak((x0, 656, x1, 661), U+1.4, 88, NOTEN); g.vlak((x0, 661, x1, 665.4), U+3, 88, HOUT); g.vlak((x0, 648, x1, 650), U-3, 130, HOUT)


# ---- figuur 7: de feest- en concertzaal Gurzenich te Keulen ----
def acht_7(g, x, u, r, y0, y1, mat=HOUT):
    """Een achtzijdig stuk pijler, r van het hart tot een zijde."""
    R = r/math.cos(math.pi/8); g.zet(mat, 2, round(g.H-y1, 2), round(g.H-y0, 2), [round(v, 2) for i in range(8) for v in (x+R*math.cos(math.pi/8+math.pi/4*i), -u+R*math.sin(math.pi/8+math.pi/4*i))])


def pijler_7(g, x, u, boven=1188.):
    """Een achtzijdige eikenhouten pijler met voetstuk, kapiteel en de bundel stijlen erboven."""
    for r, a, b in ((14.4, 1476, 1481), (13, 1462, 1476), (12.2, 1458.6, 1462), (11, 1450, 1458.6), (12.2, 1446.6, 1450), (11.4, 1443.4, 1446.6), (10.4, 1433, 1443.4), (11.4, 1429, 1433), (9.4, 1330, 1429), (10.4, 1327.4, 1330), (9.6, 1324, 1327.4), (11.4, 1320.6, 1324), (14, 1316.6, 1320.6)): acht_7(g, x, u, r, a, b)
    acht_7(g, x, u, 7, boven, 1316.6); [gedraaid(g, x+a, u+b, [(2, boven), (2, 1313), (2.8, 1314.6), (2.8, 1316.6)], mat=NOTEN) for a, b in ((-6.4, 4), (6.4, 4), (0, 7.4), (-6.4, -4), (6.4, -4))]


def boog_7(g, L, b, u, d, knip=None):
    """Een gebogen balk met het hart op de lijn L, met een bies in het midden."""
    w = LineString(vloei(L, 7)); [g.vlak(e, u+q, d+q, m, klein=.2) for h, q, m in ((b, 0, HOUT), (b*.3, .7, NOTEN)) for e in delen(w.buffer(h/2, cap_style=2) if knip is None else w.buffer(h/2, cap_style=2).intersection(knip))]


def tracering_7(g, veld, X, y0, y1, u, d, lob=True, rand=1.6):
    """Een veld met een rij openingen: X = [(links, rechts), ...], met koppen op y0 (een getal of een functie van x)."""
    q = veld.buffer(-rand, join_style=2); G = [lancet_79(a, b, y0 if not callable(y0) else y0((a+b)/2), y1, lob).intersection(q) for a, b in X]; opengewerkt_79(g, veld, [e for e in G if e.area > 5], u, d)


def leuning_7(g, x0, x1, u, posten=()):
    """De borstwering van de galerij: ringen met visblazen tussen twee regels."""
    g.vlak((x0, 1131, x1, 1133.4), u+4, 4-u, HOUT); g.vlak((x0, 1133.4, x1, 1137.4), u+2.6, 2.6-u, HOUT); g.vlak((x0, 1158, x1, 1161), u+3, 3-u, HOUT); g.vlak((x0, 1160.9, x1, 1163), u+4, 4-u, NOTEN); X = [x0, *posten, x1]
    for a, b in zip(X, X[1:]):
        n = max(1, round((b-a-8)/18.6)); s = (b-a-8)/n; v = box(a+4, 1137.4, b-4, 1158); R = [(a+4+s*(i+.5), 1147.8) for i in range(n)]; opengewerkt_79(g, v, [unary_union([Point(x+m*2.9, y+m*2.4).buffer(3.6, quad_segs=4), Polygon([(x+m*1, y+m*5.6), (x+m*6.4, y+m*1.6), (x+m*4, y-m*5.6)])]).intersection(Point(x, y).buffer(7, quad_segs=6)) for x, y in R for m in (-1, 1)], u+1.4, 1.4-u); [rand_78(g, Point(x, y).buffer(9.2, quad_segs=6).intersection(v), 1.3, u+1.4, .8, NOTEN) for x, y in R]


def spant_7(g):
    """Het hangwerk over het midden van de zaal, met de boog en het gotische snijwerk."""
    c = 573.; ZW = lambda x, o=0.: 954+.5166*(c-x)+o
    leden_79(g, c, [((331, 972.4), (c, 827), 9, 'w.'), ((302, ZW(302)), (c, 954), 9, 'l.'), ((312, 971.6), (470, 971.6), 8.6), ((440.5, 873), (440.5, 1100), 9.4), ((309.5, 956), (309.5, 1100), 9.4), ((c, 789), (c, 836), 9.4), ((c, 943), (c, 992), 9), ((308, 1090.6), (459, 1090.6), 10.4)], 5)
    ring = Point(c, 1087).buffer(116, quad_segs=20)

    def helft(P, s):
        boog_7(g, [P(c-110.4*math.cos(a), 1087-110.4*math.sin(a)) for a in (math.pi/2*i/8 for i in range(9))], 9, 3, 3); sp = lambda q: Polygon([P(*w) for w in q.exterior.coords])
        v = Polygon([(445.4, 1085.2), (445.4, ZW(445.4, 5.2)), (c-6, ZW(c-6, 5.2)), (c-6, 1085.2)]).difference(ring); v = max(delen(v), key=lambda e: e.area); opengewerkt_79(g, sp(v), [sp(e) for e in [pas_79(459, 1031, 9, 3, math.pi/2).intersection(v.buffer(-1.4))]+[lancet_79(a, b, y, 1080).intersection(v.buffer(-1.6)) for a, b, y in ((447.4, 453, 1047), (455, 460.6, 1047), (476, 483, 1016), (484.6, 491, 1012))] if e.area > 4], 1.8, 1.8)
        w = Polygon([(334, 1085.2), (435.6, 1085.2), (435.6, ZW(435.6, 5.2)), (334, ZW(334, 5.2))]); q = w.buffer(-1.8, join_style=2); G = [lancet_79(a, a+14.6, ZW(a+7.3, 13), 1082).intersection(q) for a in (362, 380.4, 398.8, 417.2)]; opengewerkt_79(g, sp(w), [sp(e) for e in G if e.area > 5], 1.8, 1.8)
        K = [(353, 1180), (356.6, 1158), (366.6, 1136), (384, 1117), (407, 1104.4), (436, 1099.4)]; boog_7(g, [P(*q) for q in K], 6.4, 3, 3); v = Polygon([(316, 1095.8), (436, 1095.8), *vloei(K, 7)[::-1], (316, 1180)]).buffer(0); q = v.buffer(-2.6); opengewerkt_79(g, sp(v), [sp(e) for e in [lancet_79(a, b, 1099, 1176).intersection(q) for a, b in ((319, 333.6), (336.4, 351), (353.8, 368.4), (371.2, 385))] if e.area > 5], 1.6, 1.6)
        g.vlak([P(*q) for q in ((455, 1096), (465, 1096), (468, 1090), (466, 1085.4), (455, 1085.4))], 5.8, 5.8, NOTEN); g.vlak([P(*q) for q in ((347, 1180), (359, 1180), (357, 1187), (347, 1187))], 4.4, 4.4, NOTEN); hanger_79(g, P(440.5, 0)[0], 1099.6, 1136, 6); [g.vlak((P(440.5, 0)[0]-5.8, y, P(440.5, 0)[0]+5.8, y+3.4), 5.8, 5.8, NOTEN) for y in (1010, 1036, 1062, 1096)]
        [g.vlak((min(P(x, 0)[0], P(x+2.4, 0)[0]), 967, max(P(x, 0)[0], P(x+2.4, 0)[0]), 976.2), 4.6, 4.6, STAAL) for x in (341, 392, 423)]; [g.vlak((P(x, 0)[0]-1.6, a, P(x, 0)[0]+1.6, b), 6, -4, NOTEN) for x, a, b in ((440.5, 885, 918), (309.5, 965, 1002))]
    beide_79(g, c, helft); g.vlak((c-1.6, 798, c+1.6, 832), 6, -4, NOTEN); hanger_79(g, c, 991, 1012, 4.6)


def fig_7a(g):
    c, U = 573., -116.; t = U-14; D = (0, 58); diep_78(g, D, lambda: spant_7(g)); W = [309.5, 440.5, 705.5, 836.5]; gx = 836.5
    # dak: sporen, beschot en leien; links is de kap afgebroken zoals op de plaat
    for p, q in (((296, 961), (c, 782)), ((c, 782), (1003, 1060))): sporen_78(g, p, q, 6, [2-14.5*i for i in range(9)], 4, 'll'); dek_78(g, p, q, -46, t, 1.4, 8); dek_78(g, p, q, -84, t, 1, 10, LEI, op=1.5)
    for x, y, b, h in ((c, 794, 10, 8), (440.5, 878, 10, 9), (705.5, 878, 10, 9), (309.5, 960, 10, 8), (gx, 960, 10, 8), (998.6, 1066.4, 9, 10)): g.vlak((x-b/2, y-h/2, x+b/2, y+h/2), 6.4, -t, HOUT)
    zolder_79(g, c, (302, 1089), (c, 949), [318+19.4*i for i in range(13)], 7, 6, t, -30, 2); g.vlak((c-5, 941, c+5, 949), 6.4, -t, HOUT)
    beide_79(g, c, lambda P, s: [g.vlak(pas_79(*P(327.7+19.4*i, 1089-.5166*(25.7+19.4*i)-4), 3.2), 1.4, 3, AHORN, klein=.05) for i in range(12)])
    # het schild aan het einde van de zaal: sporen die van de nok naar achteren aflopen
    for i in range(20):
        x = 478+10*i; y0 = 782+.6475*abs(x-c)+9; y1 = 940+.5166*abs(x-c)-3; f = (y1-y0)/160*52; abs(x-c) > 6 and dwars_78(g, x-1.5, x+1.5, [(y0, -62), (y0, -57), (y1, -57-f), (y1, -62-f)])
    # de pijlers onder het spant en de galerij aan het einde van de zaal
    for u in (0, -58): [pijler_7(g, x, u, 1100) for x in (309.5, gx)]
    for x in W: pijler_7(g, x, U)
    x0, x1 = 300, 846; [g.vlak((x0, a, x1, b), U+d, 6, m) for a, b, d, m in ((1163, 1166, 5, HOUT), (1166, 1169, 6.4, NOTEN), (1169, 1177, 3, HOUT), (1177, 1180, 6, HOUT), (1180, 1183, 5, NOTEN), (1183, 1188, 4, HOUT))]; g.tanden(318, 828, 1170.6, 1176, 84, U+3, 1.6, .5, NOTEN); leuning_7(g, x0, x1, U, (309.5, 440.5, c, 705.5, gx))
    for x, y in ((309.5, 1126), (440.5, 1126), (c, 1126), (705.5, 1126), (gx, 1126)): g.vlak((x-4.4, y, x+4.4, 1163), U+4.6, 4.6-U, HOUT); gedraaid(g, x, U, [(3, 1121), (4, 1122), (4, 1124), (3, 1126.4)], mat=HOUT)
    g.vlak((c-5, 1163, c+5, 1190), U+7, 6, HOUT)
    A = [(320.6, 1317), (323, 1288), (331, 1255), (346, 1222), (375, 1190)]; M = [(451.8, 1317), (456, 1284), (468, 1250), (491, 1218), (528, 1197.6), (c, 1190.4)]
    for s in (1, -1):
        X = lambda x: c-s*(c-x)
        for L, sp in ((A, 0), ([(750-x, y) for x, y in A], 1), (M, 0)):
            Q = [(X(x), y) for x, y in L]; boog_7(g, Q, 7, U+3, 4); r0 = X(319 if L is A else 431.4 if sp else 450); K = vloei(Q, 7); v = Polygon([(r0, 1188), (Q[-1][0], 1188), *K[::-1], (r0, 1317)]).buffer(0); a, b = sorted((r0, Q[-1][0])); n = round((b-a)/17); m = 1 if Q[-1][0] > r0 else -1; tracering_7(g, v, [tuple(sorted((r0+m*(2+17*i), r0+m*(16.6+17*i)))) for i in range(n)], 1191, 1310, U+1, 2, True, 3.6)
    # de zijgalerij in doorsnede: vloer, kraagstukken, gewelfde zoldering, muur en venster
    e = 917.5; V = [(847, 1086), (853, 1064), (867, 1043), (889, 1024), (e, 1013)]; dak = lambda x, y, o: max(y, 782+.6475*(x-c)+o)
    for u in (0, -58):
        for s in (1, -1): X = lambda x: e-s*(e-x); i = len(g.b.d); boog_7(g, [(X(x), dak(X(x), y, 10.6)) for x, y in V], 6, 3-(.4 if s < 0 else 0), 3); balk_78(g, *sorted(((X(843), 1055), (X(e), 1012))), 5.4, 2-(.4 if s < 0 else 0), -2, 'l.' if s > 0 else '.l'); q = Polygon([(X(x), y) for x, y in ((846, 1188.4), (888, 1188.4), (888, 1191), (873, 1193.6), (863, 1200), (858, 1212), (856, 1214), (852, 1236), (846, 1246))]); opengewerkt_79(g, q, [Point(X(859), 1196).buffer(4.6), Point(X(851.6), 1213).buffer(3)], 2.6, 2.6); g.vlak([(X(x), y) for x, y in ((846, 1094.6), (878, 1094.6), (872, 1098), (856, 1099), (850, 1104), (849, 1116), (846, 1118))], 2.4, 2.4, HOUT); diep_78(g, (0,), lambda: None); [w['m'].__setitem__(7, w['m'][7]-u) for w in g.b.d[i:] if isinstance(w, dict) and 'm' in w and u]; g.b.d[i:] = [w if isinstance(w, dict) and 'm' in w or not u else {'g': [w], 'm': [1, 0, 0, 0, 0, 1, 0, -u, 0, 0, 1, 0]} for w in g.b.d[i:]]
        g.vlak((842, 1085, 993, 1094.4), u+3.4, 3.4-u, HOUT); g.vlak((842, 1178.6, 993, 1188), u+4, 4-u, HOUT); g.vlak((842, 1186, 993, 1187.4), u+4.6, 3-u, NOTEN, klein=.1)
    for s in (1, -1):
        X = lambda x: e-s*(e-x); L = [(X(x), dak(X(x), y-3, 9)) for x, y in vloei(V, 4)]
        for (xa, ya), (xb, yb) in zip(L, L[1:]): l = math.hypot(xb-xa, yb-ya); nx, ny = (yb-ya)/l*s, -(xb-xa)/l*s; w = [(xa, ya), (xb, yb), (xb+nx*1.6, yb+ny*1.6), (xa+nx*1.6, ya+ny*1.6)]; g.vlak(w, -12, -t, HOUT, klein=.1); g.vlak(w, 4, -1.6, NOTEN, klein=.1)
    [g.vlak((x-3.6, 1170, x+3.6, 1178.4), 5.4, -t, HOUT) for x in (847, 883, 918, 954, 989)]; [g.vlak((845, 1167.6, 993, 1169.9), -10-6.2*i, 16+6.2*i, HOUT, klein=.1) for i in range(19)]; g.vlak((845, 1167.6, 993, 1169.9), 6, -3, NOTEN); g.vlak((831, 1166, 842, 1188), -7.6, -t, HOUT); g.vlak((304, 1166, 315, 1188), -7.6, -t, HOUT)
    zijwand_78(g, gx-5.6, -9, -1, lambda: leuning_7(g, 0, 107, 0)); zijwand_78(g, 309.5+5.6, -9, 1, lambda: leuning_7(g, 0, 107, 0))
    muur_78(g, (995, 1168, 1027.4, 1310), 5, t, 6, 11); g.vlak([(985, 1311), (1033, 1311), (1030, 1316), (1027, 1319.6), (989, 1319.6), (988, 1315)], 6, -t, N); muur_78(g, (1012, 1320, 1027.4, 1481), 5, t, 6, 11); g.vlak((991, 1320, 1012, 1481), -34, -t, N); g.vlak([(1003, 1071.6), (1027.4, 1071.6), (1035, 1060), (1030, 1056), (1011, 1068)], 6, -t, N); g.vlak((1003, 1071.7, 1027.4, 1087), 5, -t, N)
    g.vlak((994, 1087.2, 1027.4, 1090.4), 5.4, -t, HOUT); g.vlak((994, 1124, 1027.4, 1127.4), 5.4, -t, HOUT); g.vlak((994, 1161, 1027.4, 1167.8), 5.6, -t, N)
    for a, b in ((1090.4, 1124), (1127.4, 1161)): [g.vlak((x, a, x+3.4, b), 5-u, u, HOUT) for x in (997, 1005, 1013, 1021) for u in (0, 58, 116)]; g.vlak((1011, a, 1012, b), 3, -t, GLAS)
    n = 60; [g.vlak((292+738*i/n+.1, 1481.2, 292+738*(i+1)/n-.1, 1485), 20, -t, HOUT) for i in range(n)]


def fig_7b(g):
    """Een travee van de langsdoorsnede, vanuit het midden van de zaal gezien; de diepte is ingekort."""
    x0, x1 = 48, 304; knip = box(x0, 700, x1, 1490); K = (77.6, 272); U = -96.; D = lambda y: -(y-782)*.6; Z = lambda y: -(y-950)*.7; S = [55+24.2*i for i in range(11)]; m = 175.
    g.vlak((x0, 781, x1, 783), 3, 5, LEI, klein=.1); [g.vlak((x-2.6, 783, x+2.6, 790), 5, 5, HOUT) for x in S]; g.vlak((x0, 790, x1, 797.4), 4, 4, HOUT); [dwars_78(g, x-2.4, x+2.4, [(790, D(790)), (790, D(790)+6), (944, D(944)+6), (944, D(944))]) for x in S]
    dwars_78(g, x0, x1, [(873, D(873)+6.3), (873, D(873)+15), (881.4, D(881.4)+15), (881.4, D(881.4)+6.3)]); g.vlak((x0, 941, x1, 950), 5, 6, HOUT)
    # het zoldervlak: beschot, ribben en latten, met de lijst op de hoogte van de hangstijlen
    n = 22; [dwars_78(g, x0, x1, [(a, Z(a)), (b-.2, Z(b-.2)), (b-1.6, Z(b)-2.4), (a-1.4, Z(a)-2.4)]) for a, b in ((950+136*i/n, 950+136*(i+1)/n) for i in range(n))]
    for y in (957, 973, 989, 1004, 1027, 1042, 1057, 1073): dwars_78(g, x0, x1, [(y, Z(y)-.6), (y, Z(y)+5), (y+4.6, Z(y+4.6)+5), (y+4.6, Z(y+4.6)-.6)], NOTEN)
    [dwars_78(g, x-.8, x+.8, [(950, Z(950)), (950, Z(950)+2), (1086, Z(1086)+2), (1086, Z(1086))]) for x in np.arange(54, 303, 12.1)]; dwars_78(g, x0, x1, [(1010, Z(1010)-.6), (1010, Z(1010)+9), (1017.6, Z(1017.6)+9), (1017.6, Z(1017.6)-.6)])
    for x in K:
        for s in (-1, 1):
            f = lambda q: (x+s*q[0], q[1]); g.vlak((min(x+s*.3, x+s*9.6), 797.4, max(x+s*.3, x+s*9.6), 1000), 3.4, 3.4, HOUT)
            for ya, yb, u in ((836, 797.4, 2.6), (920, 881.4, D(881)+12)): w = Polygon([f(q) for q in ((9.7, ya-9), (9.7, ya), (47, yb), (38, yb))]).intersection(knip); [g.vlak(e, u, 3-u, HOUT) for e in delen(w)]
            for dy, u in ((0, 2), (70, -46)): w = Polygon([f(q) for q in [(9.7, 950.4+dy), (28, 950.4+dy), *vloei([(26, 955+dy), (20, 962+dy), (18.6, 972+dy), (14, 980+dy), (13, 990+dy), (9.7, 1000+dy)], 4)]]).buffer(0).intersection(knip); opengewerkt_79(g, w, [Point(f((16.4, 957.6+dy))).buffer(3)], u, 3.4-u)
        [g.vlak((x-4.4, a, x+4.4, b), 4.4, -2, NOTEN) for a, b in ((825, 834), (951, 960))]; hanger_79(g, x, 960, 984, 5, 5); hanger_79(g, x, 1000, 1012, 6); dwars_78(g, x-9.6, x+9.6, [(955, 3), (962, 3), (1097, U+4), (1090, U-4)]); g.vlak((x-7, 1012, x+7, 1086), -46, 56, HOUT); [g.vlak((x+a-.8, 1018, x+a+.8, 1084), -45.4, 50, NOTEN) for a in (-4.4, 0, 4.4)]; g.vlak((x-8, 1086, x+8, 1092), -44.6, 56, NOTEN); hanger_79(g, x, 1092, 1136, 7.6, -50)
        pijler_7(g, x, U, 1097)
    # de galerij met haar opening, de borstwering en de boog tussen de pijlers
    for a, b, d, w in ((1086, 1093.6, 6, HOUT), (1093.6, 1096.6, 7.4, NOTEN), (1165, 1167, 5, NOTEN), (1167, 1172, 3, HOUT), (1172, 1174.6, 6, HOUT), (1174.6, 1177.6, 7.4, NOTEN), (1177.6, 1183, 4, HOUT), (1183, 1188, 5.4, HOUT)): g.vlak((x0, a, x1, b), U+d, 100, w)
    [g.vlak(pas_79(x, 1169.5, 2.6), U+3.6, 90, AHORN, klein=.05) for x in np.arange(54, 302, 7.4) if min(abs(x-k) for k in K) > 11]
    P = [x for x in np.arange(52.4, 302, 8.62) if min(abs(x-k) for k in K) > 13]; v = box(x0, 1131, x1, 1165); opengewerkt_79(g, v, [lancet_79(x-2.9, x+2.9, 1135.4, 1162.4, False) for x in P], U+2, 94); g.vlak((x0, 1129.6, x1, 1132.4), U+4.4, 92, HOUT)
    B = [(12, 1317), (16, 1286), (26, 1255), (43, 1228), (67, 1206), (97.2, 1191)]
    for x in K:
        for s in (-1, 1):
            f = lambda q: (x+s*q[0], q[1]); boog_7(g, [f(q) for q in B], 7, U+3, 92, knip); v = Polygon([f(q) for q in [(9, 1188), (97, 1188), *vloei(B, 7)[::-1], (9, 1317)]]).buffer(0).intersection(knip); [tracering_7(g, e, [tuple(sorted((x+s*(12+17*i), x+s*(26.6+17*i)))) for i in range(5)], 1191, 1310, U+1, 94, True, 3.6) for e in delen(v)]
            v = Polygon([f(q) for q in [(9, 1096.6), (52, 1096.6), (50, 1100), (44, 1101.6), (38, 1108), (37, 1122), (33, 1122), (33, 1130), (9, 1130)]]).buffer(0).intersection(knip); tracering_7(g, max(delen(v), key=lambda e: e.area), [tuple(sorted((x+s*12, x+s*32)))], 1099.4, 1135, U+1.4, 94, True, .4); w = sorted((x+s*33, x+s*37)); w[0] > x0 and w[1] < x1 and (g.vlak((w[0], 1122, w[1], 1130), U+1.4, 94, HOUT), g.vlak((w[0]-1, 1118, w[1]+1, 1122), U+2.4, 93, NOTEN))
    g.vlak((x0, 1100, x1, 1165), U-44, 144, WIT); dwars_78(g, x0, x1, [(1166, U-5), (1168, U-5), (1168, U-44), (1166, U-44)]); dwars_78(g, x0, x1, [(1097, U-5), (1099, U-5), (1099, U-44), (1097, U-44)]); n = 28; [g.vlak((x0+256*i/n+.1, 1481.2, x0+256*(i+1)/n-.1, 1486), 14, 140, HOUT) for i in range(n)]


@blad(B_79, 'Zichtbare kappen', (-24, 8), 1549)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1a, fig_1b, fig_2, fig_3, fig_4a, fig_4b, fig_5a, fig_5b, fig_6a, fig_6b, fig_6c, fig_7a, fig_7b): f(g)
