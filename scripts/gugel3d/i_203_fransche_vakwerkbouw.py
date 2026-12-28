"""Gugel, plaat IV.65: oud-Fransche vakwerkbouw. Drie huizen met gesneden stijlen en twee vergrote details."""
from i_202_rijke_gevels import *
from i_158_woon_en_tuinhuis import planken_h

B_203 = '237L'


def rel(g, vak, u, h=1.4, **k):
    """Snijwerk dat van de plaat is overgetrokken, in een hoogte."""
    snij(g, vak, u, h, B_203, trap=0, marge=.5, **k)


def rond_boven(x0, y0, x1, y1, r):
    """Een opening met afgeronde bovenhoeken."""
    return box(x0, y0, x1, y1+3*r).buffer(-r).buffer(r).intersection(box(x0, y0, x1, y1))


def baluster(g, x, y0, y1, r, u, mat=HOUT):
    """Een gedraaide baluster met een voet, een buik, een ring en een hals."""
    h = y1-y0; hals(g, x, u, [(r, y1), (r, y1-h*.08), (r*.55, y1-h*.13), (r*1.05, y1-h*.3), (r*.95, y1-h*.42), (r*.42, y1-h*.62), (r*.75, y1-h*.66), (r*.42, y1-h*.7), (r*.6, y1-h*.86), (r, y1-h*.93), (r, y0)], mat)


def zuiltje(g, x, y0, y1, r, u, mat=HOUT, voet=6., top=7.):
    """Een dun zuiltje met een kapiteel en een voet."""
    hals(g, x, u, [(r*1.7, y1), (r*1.7, y1-voet*.4), (r*1.15, y1-voet*.7), (r, y1-voet), (r*.86, y0+top), (r*1.2, y0+top-1), (r*.95, y0+top-2.4), (r*1.8, y0+1), (r*1.8, y0)], mat, 1)


def kruis_(g, x0, y0, x1, y1, u, b=5., d=6.):
    """Een andreaskruis in een vak, met de ene schoor over de andere."""
    v = box(x0, y0, x1, y1); [g.vlak(lat(A, B, b).intersection(v), u+z, d, HOUT) for A, B, z in (((x0-2, y1+3), (x1+2, y0-3), 0), ((x0-2, y0-3), (x1+2, y1+3), .5))]


def ruitpaneel(g, x0, y0, x1, y1, u):
    """Een borstweringpaneel met een verhoogde ruit, een knop en bladeren in de hoeken."""
    g.vlak((x0, y0, x1, y1), u-2, 5, HOUT); c, m = (x0+x1)/2, (y0+y1)/2; a, b = (x1-x0)/2-1, (y1-y0)/2-1; R = lambda k: Polygon([(c-a*k, m), (c, m-b*k), (c+a*k, m), (c, m+b*k)])
    g.vlak(R(1).difference(R(.8)), u, 4, HOUT); g.vlak(R(.66), u-1, 4, HOUT); [bloemblad(g, c, m, b*.5, a*.36, d, 2.2, u-1, .7, HOUT) for d in (0, 180)]; [bloemblad(g, c, m, a*.46, a*.3, d, 2, u-1, .7, HOUT) for d in (90, 270)]; bol(g, c, m, 2, 2, hoog=2.6, uit=u-.6, mat=HOUT)
    for s in (1, -1):
        for t in (1, -1): x, y = c+s*a*.95, m+t*b*.95; d = math.degrees(math.atan2(-s, t)); [bloemblad(g, x, y, l, 3.2, d+e, 1.6, u-2, .7, HOUT) for e, l in ((0, 9), (36, 7), (-36, 7))]


def schelp(g, x, y, r0, r1, n, u, mat=HOUT):
    """Een waaier van bolle bladen in een halve cirkel."""
    for i in range(n): a = -90+180*(i+.5)/n; t = math.radians(a); bloemblad(g, x+r0*math.sin(t), y-r0*math.cos(t), r1-r0, math.pi*r1/n*.92, a, 2.6, u, 0, mat, .72)


def zijgevel(g, X, kant, D, L, nok=None, regels=1, u=0.):
    """Een eenvoudige zijgevel van vakwerk: L = [(y boven, y onder, stijlvakken), ...]; `nok` = (diepte, y) maakt er een puntgevel van."""
    def doe(h):
        for y0, y1, n in L: vakwand(h, u, D, y0, y1, n, 7, [y0+(y1-y0)*(i+1)/(regels+1) for i in range(regels)], 1, WIT, 0, 5)
        if nok:
            d, y = nok; e = L[0][0]; T = Polygon([(u, e), (d, y), (D, e)]); h.vlak(T, -1.2, 4, WIT); h.vlak(T.difference(T.buffer(-7, join_style=2)), .2, 5, HOUT); [h.vlak(box(d-3.5+q, y, d+3.5+q, e).intersection(T.buffer(-6, join_style=2)), 0, 5, HOUT) for q in (-(d-u)*.45, 0, (D-d)*.45)]; m = (e+y)/2; h.vlak(box(u, m, D, m+7).intersection(T.buffer(-6, join_style=2)), .1, 5, HOUT)
    zij_(g, X, kant, doe)


# --- Fig. 1: het gevelhuis met de balusters ---------------------------------------------------------
def fig_1(g):
    c, D = 324.5, 230; P = ((203, 219), (320, 332), (433, 448)); x0, x1 = 203, 448
    # onderpui: twee open vakken met een gang erachter
    B = [(223, 316), (336, 428)]; W = box(x0, 742, x1, 867).difference(unary_union([rond_boven(a, 757, e, 869, 13) for a, e in B])); g.vlak(W, 0, 16, HOUT)
    for a, e in B: q = rond_boven(a-2.4, 754.6, e+2.4, 869, 15); g.vlak(q.difference(rond_boven(a, 757, e, 869, 13)).intersection(box(0, 0, 999, 845)), 2, 6, HOUT)
    g.vlak((219, 742, 433, 750), 2.4, 4, HOUT); g.vlak((219, 750, 433, 753.4), 1.2, 4, HOUT)
    for a, e in P: g.vlak((a, 753, e, 845), 4, 12, HOUT); rel(g, (a+1, 756, e-1, 796), 4); rel(g, (a+1, 803, e-1, 841), 4); lagen_(g, a, e, 4, 0, [(797, 799, 3), (799, 801, 1.6), (841, 843, 1.4), (843, 846, 3)]); lagen_(g, a, e, 4, 0, [(740, 743, 3.4), (743, 749, 1), (749, 753, 2.4)])
    for a, e in ((199, 222), (312, 335), (426, 451)): g.blokken((a, 846, e, 867), 2, 14, (), 8, .8, N, 24)
    g.vlak((x0, 742, x1, 867), -58, 62, WIT); ligt_(g, 172, 479, -D, 16, 867, 872, N)
    for a, e, d in ((236, 268, 1), (276, 304, 0), (350, 378, 0), (386, 418, 1)):
        if d: g.vlak((a, 778, e, 867), -55, 57, HOUT); [g.vlak((a+3+i*(e-a-4)/2, y, a+1+(i+1)*(e-a-4)/2, z), -53.6, 55, HOUT) for i in (0, 1) for y, z in ((783, 815), (820, 832), (837, 863))]
        else: ruitjes(g, (a, 782, e, 832), -54, 5, 8)
    for i in range(12): ligt_(g, x0+8+i*20, x0+15+i*20, -58, 0, 744, 752)
    # de voet van de zijmuren, die naar onderen breder wordt
    for s, X in ((-1, x0), (1, x1)): M_ = Polygon([(X, 690), *[(X+s*q, y) for q, y in vloei_([(1, 690), (6, 745), (13, 800), (21, 838), (31, 867)], 6)], (X, 867)]); [g.vlak(M_.intersection(box(0, y, 999, y+17)), -8-.6*(i % 2), D, N) for i, y in enumerate(range(690, 867, 18))]
    # twee balustrades onder de vensters
    for yr, y0, y1, yv in ((680, 690, 718, 722), (545, 555, 584, 587)):
        g.vlak((x0, y0, x1, yv+3), -8, 20, HOUT); lagen_(g, x0, x1, 4, 14, [(yr, yr+3, 9), (yr+3, yr+7, 6), (yr+7, y0, 2.4)]); tandrij(g, [x0+2+i*4.1 for i in range(60)], 2.2, yr+3.4, yr+6.6, 9.8, 1.4, HOUT, 0); lagen_(g, x0, x1, 4, 14, [(y1, yv, 1.4)])
        for a, e in P: g.vlak((a, y0, e, y1), 4, 14, HOUT); rel(g, (a+2.4, y0+1.6, e-2.4, y1-1.6), 4); g.vlak(box(a, y0, e, y1).difference(box(a+2, y0+1.4, e-2, y1-1.4)), 5, 0, HOUT)
        for a, e in ((219, 320), (332, 433)): n = 8; [baluster(g, a+(e-a)*(i+.5)/n, y0, y1, 4., -1.4) for i in range(n)]
    # de lijsten onder de balustrades
    lagen_(g, x0, x1, 4, 14, [(722, 725, 17), (725, 729, 13), (729, 731.4, 10), (731.4, 738, 4), (738, 742, 1.4)]); tandrij(g, [x0+2+i*5.2 for i in range(47)], 3, 732, 737, 8, 4, HOUT, 0); lagen_(g, x0, x1, 4, 14, [(587, 590, 7)])
    # eerste verdieping
    g.vlak((x0, 590, x1, 612), 0, 16, HOUT); tandrij(g, [221+i*4.3 for i in range(23)]+[335+i*4.3 for i in range(23)], 2.4, 591, 595.6, 0, 2.4, HOUT, 0); [g.vlak((a, 598, e, 604), 1.2, 4, HOUT) for a, e in ((219, 320), (332, 433))]; [g.vlak((a, 606, e, 611), 3, 4, HOUT) for a, e in ((219, 320), (332, 433))]
    for a, e in P: g.vlak((a, 590, e, 680), 4, 20, HOUT); rel(g, (a+1, 592, e-1, 645), 4); rel(g, (a+1, 651, e-1, 679), 4); lagen_(g, a, e, 4, 0, [(645, 647.4, 3.4), (647.4, 650, 1.6)])
    for a, e, z in ((219, 231, 235.6), (421, 433, 417)): g.vlak((min(a, z-3.4), 611, max(e, z+3.4), 680), 0, 16, HOUT); rel(g, (a+1, 612, e-1, 645), 0); rel(g, (a+1, 651, e-1, 679), 0); g.vlak((a, 645, e, 649), 2, 4, HOUT); zuiltje(g, z, 612, 680, 2.6, 1.6)
    for a, e in ((239, 320), (332, 413.6)): ruitjes(g, (a, 612, e, 680), -8, 14, 12, 2, .6)
    # tweede verdieping
    lagen_(g, x0, x1, 4, 14, [(450, 452, 2.4), (452, 456.4, 3.4), (456.4, 460, 7), (460, 462.6, 4.4), (462.6, 465, 2)])
    for a, e in P: g.vlak((a, 465, e, 545), 4, 20, HOUT); rel(g, (a+.6, 466, e-.6, 481), 4, 2.4); rel(g, (a+2, 484, e-2, 534), 4); g.vlak(box(a, 482.6, e, 535).difference(box(a+2, 484.6, e-2, 533)), 5, 0, HOUT); lagen_(g, a, e, 4, 0, [(481, 482.6, 1.6), (535, 538, 1.4), (538, 541, 2.4), (541, 545, 3.4)])
    for a, e, m, z in ((219, 268, 239.6, 264.4), (385, 433, 413, 388.4)):
        g.vlak((a, 465, e, 545), 0, 16, HOUT); g.vlak(Point(m, 490).buffer(17.4).difference(Point(m, 490).buffer(14.6)), 2.6, 0, HOUT); g.vlak(Point(m, 490).buffer(13).difference(Point(m, 490).buffer(11.6)), 1.4, 0, HOUT); [bol(g, m+13.8*math.sin(t), 490-13.8*math.cos(t), 1.2, 1.2, hoog=1.4, uit=.4, mat=HOUT) for t in (math.tau*i/20 for i in range(20))]; kop(g, m, 490, 15, 0, 'krul', HOUT, .3 if m > 300 else 0, 0 if m > 300 else 1)
        rel(g, ((222, 508, 259, 543) if m < 300 else (396, 508, 431, 543)), 0, 1.8); [rel(g, v, 0, 1.4) for v in (((221, 466, 259, 473),) if m < 300 else ((396, 466, 431, 473),))]; zuiltje(g, z, 465, 541, 2.8, 1.6, top=15)
    for a, e in ((268, 320), (332, 385)): ruitjes(g, (a, 465, e, 537), -8, 9, 13, 2, .6)
    g.vlak((219, 537, 433, 545), 2, 10, HOUT)
    # het gesneden fries en de kroonlijst
    g.vlak((x0, 429, x1, 450), 1, 18, HOUT); [rel(g, v, 1, 2) for v in ((219, 430, 270, 450), (270, 430, 320, 450), (332, 430, 382, 450), (382, 430, 433, 450))]
    for a, e in P: g.vlak((a, 429, e, 450), 4, 6, HOUT); rel(g, (a+1.4, 431, e-1.4, 449), 4)
    lagen_(g, x0, x1, 4, 16, [(407, 411, 17), (411, 415, 13), (415, 421.4, 8), (421.4, 426, 5), (426, 429.4, 2)]); tandrij(g, [x0-3+i*4.4 for i in range(58)], 2.4, 416, 420.6, 12, 2.6, HOUT, 0)
    # de topgevel
    T = Polygon([(202, 407), (c-1, 208), (447, 407)]); lijn = LineString([(184, 411), (201, 401), (c-1, 206.4), (448, 401), (467, 411)]); band = lambda a, b: [q for q in delen((lijn.buffer(b, cap_style=2, join_style=2).difference(lijn.buffer(a, cap_style=2, join_style=2)) if a else lijn.buffer(b, cap_style=2, join_style=2)).intersection(Polygon(lijn.coords)).intersection(box(0, 0, 999, 407))) if q.area > 3]
    for a, b, z in ((0, 3, 16), (3, 6, 13), (6, 9, 9), (9, 15, 5), (15, 18, 8), (18, 21, 5.6)): [g.vlak(q, z, 6-z, HOUT) for q in band(a, b)]
    for s in (1, -1): m = LineString([(c-1, 206.4), (c-1+s*125, 401)]).parallel_offset(12, 'left' if s > 0 else 'right'); n = 46; [bol(g, *m.interpolate(12+(m.length-14)*(i+.5)/n).coords[0], 1.9, 1.6, hoog=2.2, uit=5, mat=HOUT) for i in range(n)]
    V = box(284, 322, 367, 408).union(Point(c, 322).buffer(42)); B_ = Polygon([(202-36*122.5/199, 443), (c-1, 208), (447+36*122.5/199, 443)]).buffer(-15, join_style=2).intersection(box(0, 0, 999, 407)); planken_h(g, B_.difference(V), 10, 0, None, 4, .7, 1.4)
    g.vlak(B_.intersection(V).difference(unary_union([box(294, 352, 321, 404), box(329, 352, 357, 404)])), 0, 8, HOUT)
    for a, e in ((294, 321), (329, 357)): ruitjes(g, (a, 352, e, 404), -5, 6, 11, 1.4, .6)
    for a, e in ((286, 294), (321, 329), (357, 365)): g.vlak((a, 351, e, 404), 3, 4, HOUT); rel(g, (a+.6, 354, e-.6, 399), 3, 1.2); g.vlak((a-.8, 400, e+.8, 407), 4.6, 4, HOUT)
    lagen_(g, 286, 365, 3, 3, [(342, 345, 4), (345, 348, 2.6), (348, 351, 1.2)]); g.vlak((284, 331, 367, 342), 3, 3, HOUT); [rel(g, v, 3, 1.4) for v in ((285, 332, 326, 341), (326, 332, 366, 341))]; lagen_(g, 285, 366, 3, 3, [(322, 325, 5), (328.4, 331, 2)]); g.vlak((284, 325, 367, 328.4), 4.6, 3, HOUT); tandrij(g, [287+i*4.2 for i in range(19)], 2.2, 325, 328.4, 4.6, 2.4, HOUT, 0)
    for a, t, z in ((41, 2.6, 5), (38.4, 3.4, 3.4), (12, 2, 3)): g.vlak(boogband(c, 322, a, a, t), z, 2, HOUT)
    schelp(g, c, 322, 13, 34, 13, 0); schelp(g, c, 322, 2, 10, 7, 0); bol(g, c, 322, 3, 3, .1, hoog=2.4, uit=0, mat=HOUT); rel(g, (306, 240, 342, 281), 0, 2, binnen=T.buffer(-21, join_style=2).difference(Point(c, 322).buffer(41)))
    # het dak en de zijgevels
    zadel(g, c-1, [(0, 203), (124.6, 398), (142, 408)], 9, -D-5, 3, LEI, (9, 12, 'recht')); g.vlak([(c-6, 207), (c-1, 199.4), (c+4, 207)], 10, D+2, LOOD); g.vlak([(202, 407), (c-1, 209), (447, 407), (448, 867), (203, 867)], 6-D, D-1, WIT)
    for X, k in ((x0, -1), (x1, 1)): zijgevel(g, X, k, D, [(411, 545, 6), (545, 700, 6)], None, 2, 12)


# --- Fig. 2: de gevel met de dakkapellen, en de doorsnede ernaast ------------------------------------
def dakkapel(g, x0, x1, c, top, yk, ramen, fries, u=-4.):
    """Een houten dakkapel met een puntgevel: `ramen` zijn de lichten (van x, tot x); de wangen en het dakje lopen in het dakvlak."""
    g.vlak(box(x0, yk, x1, 389).difference(unary_union([box(a, 358, e, 385) for a, e in ramen])), u, 12, HOUT); [loodruit(g, box(a, 358, e, 385), u-3, 'r', 1.2, .5) for a, e in ramen]
    lagen_(g, x0, x1, u, 6, [(yk-4, yk-1.6, 4), (yk-1.6, yk, 2.4), (351, 353, 1), (353, 357, 2.4), (385, 389, 2)]); rel(g, (x0+1, yk+.6, x1-1, 350.6), u, 1.4) if fries else None
    g.vlak([(x0-2, yk-4), (c, top+4), (x1+2, yk-4)], u-1, 8, HOUT); zadel(g, c, [(0, top), (x1-c+5, yk-3)], u+5, -62, 2.4, LEI, (6, 8, 'recht')); L = LineString([(x0-5, yk-2), (c, top+1), (x1+5, yk-2)]); [g.vlak(L.buffer(b, cap_style=2, join_style=2).difference(L.buffer(a, cap_style=2, join_style=2) if a else Polygon()).intersection(Polygon(L.coords)), z, 2-z, HOUT) for a, b, z in ((0, 2.6, u+5.4), (2.6, 4.6, u+3))]
    if x1-x0 > 45: schelp(g, c, yk-5, 5, 17, 9, u-1); g.vlak(boogband(c, yk-5, 20, 20, 1.6), u+.6, 4, HOUT)
    else: [bloemblad(g, c, yk-5, 13, 6, a, 2.4, u-1, .5, HOUT) for a in (-60, 0, 60)]
    for X, k in ((x0, -1), (x1, 1)): zij_(g, X, k, lambda h: h.vlak([(-u+.5, yk-1), (42, yk-1), (3, 389), (-u+.5, 389)], 0, 4, HOUT))


def medaillon(g, x, y, r, u, man=1):
    """Een rond veld met een kop, tussen een dikke en een dunne ring."""
    g.vlak(Point(x, y).buffer(r).difference(Point(x, y).buffer(r-2.6)), u+2.6, 3, HOUT); g.vlak(Point(x, y).buffer(r-3.6).difference(Point(x, y).buffer(r-4.8)), u+1.2, 3, HOUT); g.vlak(Point(x, y).buffer(r-1), u-1, 3, HOUT); kop(g, x, y, r*.95, u-1, 'krul' if man else 'golf', HOUT, .3*man, 1-man)


def fig_2(g):
    x0, x1, D, e = 716, 948, 190, 961; P = ((716.6, 727.4), (815, 826), (935, 947.6)); V = [(729, 757), (757, 785), (785, 813), (827, 853), (853, 880), (880, 907), (907, 934)]
    vak_ = ((729, 813), (828, 933)); stl = lambda y0, y1, u=4: [g.vlak((a, y0, b, y1), u, 14, HOUT) for a, b in P]
    # onderpui: bogen met glas in lood, de deur en de stenen plint
    g.vlak(box(x0, 736, x1, 831).difference(unary_union([rond_boven(a, 739, b, 832, 13) for a, b in vak_])), 0, 16, HOUT)
    for a, b in vak_: q = rond_boven(a-1.6, 737.4, b+1.6, 832, 14.6).difference(rond_boven(a, 739, b, 832, 13)); g.vlak(q, 1.6, 6, HOUT)
    for a, b, X in ((729, 813, (757.4, 784)), (828, 933, (857, 903))):
        O = rond_boven(a, 739, b, 832, 13); K = [a, *X, b]; g.vlak(box(a, 759, b, 764), -3, 6, HOUT); [zuiltje(g, x, 764, 830, 2.2, -2, voet=5, top=6) for x in X]; [g.vlak((x-1.4, 739, x+1.4, 830), -4, 6, HOUT) for x in X]
        for i, (p, q) in enumerate(zip(K, K[1:])):
            for v in delen(box(p, 739, q, 759).intersection(O)): loodruit(g, v, -7, 'r', 1.2, .5)
            if (p, q) != (857, 903): loodruit(g, box(p, 764, q, 814), -7, 'r', 1.2, .5); g.vlak((p, 814, q, 831), -5, 6, HOUT); g.vlak((p+2, 814, q-2, 817), -3.4, 4, HOUT); g.vlak((p+2, 827, q-2, 830), -3.4, 4, HOUT); n = 4; [baluster(g, p+3+(q-p-6)*(j+.5)/n, 817, 827, 1.9, -4) for j in range(n)]
    g.vlak((859, 764, 901, 848), -9, 14, HOUT)
    for a, b in ((862, 879.4), (881, 898)): g.vlak((a, 768, b, 846), -6.6, 6, HOUT); [g.vlak(box(p, y, q, z).difference(box(p+1.6, y+1.8, q-1.6, z-1.8)), -5, 5, HOUT) for p, q in ((a+.8, (a+b)/2-.4), ((a+b)/2+.4, b-.8)) for y, z in ((770, 786), (789, 813), (821, 843))]; g.vlak((a, 814.6, b, 819.4), -5.2, 5, HOUT)
    for a, b in ((x0, 860), (900, x1)): g.blokken((a, 842, b, 853), 1, 24, (), 5, .8, N, 21); g.vlak((a, 834, b, 842), 4, 20, N); g.vlak((a, 831, b, 834), 6.4, 20, N)
    g.vlak((860, 848, 900, 853), 9, 24, N); g.vlak((x0, 760, x1, 853), 3-D, D-1, WIT); ligt_(g, 706, 962, -D, 22, 853, 857, N)
    stl(736, 831); [rel(g, (a+.8, y, b-.8, z), 4) for a, b in P for y, z in ((746, 788), (794, 829))]; [lagen_(g, a, b, 4, 0, [(738, 740, 3), (740, 744, 1.4), (789, 791, 2.6), (791, 793, 1.4)]) for a, b in P]
    # twee verdiepingen: fries, lijst, borstwering met ruiten en een rij vensters
    for yl, yb, ys, yr, yt, yf in ((717, 681, 672, 600, 624.6, 721), (574, 541, 533, 471, 496, 582)):
        lagen_(g, x0, x1, 4, 14, [(yl, yl+2, 9), (yl+2, yl+5, 7), (yl+5, yl+7.4, 3), (ys, ys+2.4, 7), (ys+2.4, ys+5.4, 4), (ys+5.4, yb, 2)]); g.vlak((x0, yb, x1, yl), 0, 14, HOUT)
        [ruitpaneel(g, a+.8, yb+.6, b-.8, yl-.6, 1.6) for a, b in V]; stl(yb, yl); [rel(g, (a+1, yb+1, b-1, yl-1), 4) for a, b in P]
        g.vlak((x0, yr, x1, ys), -9, 6, HOUT); [loodruit(g, box(a+1.4, p, b-1.4, q), -4, 'r', 1.2, .5) for a, b in V for p, q in ((yr+1, yt-1.6), (yt+1.6, ys-1))]
        for a, b in vak_: g.vlak((a-2, yt-1.8, b+2, yt+1.8), .6, 7, HOUT)
        for x in (757, 785, 853, 880, 907): zuiltje(g, x, yr, ys, 1.9, .6, voet=11, top=5); g.vlak((x-1.4, yr, x+1.4, ys), -1.4, 5, HOUT)
        stl(yr, ys); [rel(g, (a+.8, y, b-.8, z), 4) for a, b in P for y, z in ((yr+2, yt-2), (yt+4, ys-2))]; [lagen_(g, a, b, 4, 0, [(yt-1.4, yt+.6, 2.6), (yt+.6, yt+2.6, 1.4)]) for a, b in P]
    for y0, y1 in ((724.4, 731), (582, 592)): g.vlak((x0, y0, x1, y1), 2, 16, HOUT); [rel(g, (a, y0+.4, b, y1-.4), 2, 1.4) for a, b in ((728, 813), (827, 934))]; stl(y0, y1, 5)
    lagen_(g, x0, x1, 4, 14, [(731, 733, 6), (733, 736, 4), (592, 594.4, 7), (594.4, 597.4, 5), (597.4, 600, 2)])
    # het grote fries met de koppen, de kroonlijst en de gesneden gootrand
    lagen_(g, x0, x1, 4, 14, [(462, 464.6, 5), (464.6, 467.4, 3), (467.4, 471, 1.4), (445, 448, 9), (448, 451, 6), (451, 454, 2)]); g.vlak((x0, 454, x1, 462), 2, 16, HOUT); [rel(g, (a, 454.4, b, 461.6), 2, 1.4) for a, b in ((728, 813), (827, 934))]; stl(454, 462, 5)
    g.vlak((x0, 409, x1, 445), 0, 16, HOUT); stl(409, 445, 5); [rel(g, (a+.8, 411, b-.8, 443), 5) for a, b in P]
    for m, a, b, k in ((768, 728, 814, 1), (880, 827, 934, 0)): O = Point(m, 425).buffer(18.6); [rel(g, v, 0, 2.2, binnen=box(*v).difference(O)) for v in ((a, 410, m, 444.6), (m, 410, b, 444.6))]; medaillon(g, m, 426, 17.4, 1, k)
    lagen_(g, x0, x1, 4, 14, [(399, 402, 14), (402, 405, 11), (405, 409, 6)]); g.vlak((x0-9, 390.6, x1+9, 399), 15, 6-15, HOUT); [rel(g, (a, 391, b, 398.6), 15, 1.4) for a, b in ((727, 806), (828, 929))]; [kop(g, (a+b)/2, 399, 12, 15, 'golf', HOUT, .6, 0) for a, b in P]
    # de aanzet van het volgende vak
    for y0, y1, u in ((399, 405, 16), (446, 452, 11), (464, 470, 8), (533, 540, 9), (574, 580, 11), (593, 599, 9), (672, 679, 9), (717, 723, 11), (731, 736, 9)): g.vlak((x1, y0, e, y1), u-2, 12, HOUT)
    # het dak met de kapellen, de brandmuur links en de schoorsteen
    dakschild(g, [(712, 8, 392), (e, 8, 392), (e, -95, 258), (712, -95, 258)], 9, 7.4, LEI); dakschild(g, [(712, -95, 258), (e, -95, 258), (e, -D-8, 392), (712, -D-8, 392)], 9, 7.4, LEI, buiten=(0, -1)); g.vlak((712, 255.4, e, 260), -92, 98, LOOD)
    dakkapel(g, 752, 788, 770, 311, 340, [(758, 782)], 1); dakkapel(g, 849, 911, 880, 298, 336, [(854, 878), (882, 906)], 1)
    zij_(g, 712, -1, lambda h: (h.vlak([(-12, 399), (-12, 389), (95, 252), (D+10, 392), (D+10, 399)], 3, 3, N), h.vlak([(0, 399), (95, 262), (D, 399), (D, 853), (0, 853)], -.6, 4, WIT)))
    zijgevel(g, x0-4, -1, D, [(399, 580, 5), (580, 720, 5), (720, 853, 5)], None, 1); zijgevel(g, x1, 1, D, [(399, 580, 5), (580, 720, 5), (720, 853, 5)], (95, 268), 1)
    g.blokken((709, 262, 730, 297), 5, 8, (), -78, .7, BAK, 118); lagen_(g, 709, 730, -78, 118, [(297, 300, 3), (300, 303, 1.4)], mat=N); lagen_(g, 709, 730, -78, 118, [(258, 262, 2)], mat=N); g.vlak((711, 303, 728, 392), -79, 116, BAK)
    g.vlak(box(x0, 400, x1, 760), 3-D, D-1, WIT)
    doorsnede_2(g)


def doorsnede_2(g):
    """De doorsnede over de voormuur: kops hout in het snijvlak, met de balklagen, de kapvoet, de spuwer en het beeld dat in de kamer staat."""
    D = 60; H_ = lambda P, m=KOPS, u=0., d=D: g.vlak(P, u, d, m)
    # de muur van onder naar boven, met de lijsten als profiel
    H_([(658, 736), (662, 736), (662, 853), (658, 853)]); H_([(662, 846), (678, 846), (678, 853), (662, 853)], N); H_([(662, 830), (678, 830), (678, 846), (662, 846)], N, -.6); H_([(662, 736), (679, 736), (679, 742), (682, 760), (681, 776), (678, 780), (678, 783), (662, 783)]); H_([(662, 783), (677, 783), (677, 790), (662, 790)], KOPS, -.6); H_([(672, 790), (677.6, 790), (677.6, 830), (672, 830)])
    H_([(662, 708), (674, 708), (674, 722), (679, 722), (679, 730), (685, 730), (685, 733), (681, 736), (658, 736), (662, 722)])
    for y0, y1, y2, y3 in ((672, 708, 598, 717), (533, 565, 470, 574)):
        H_([(667, y2), (670, y2), (670, y0), (667, y0)], HOUT, -14, D-14); g.vlak((670.4, y2+2, 672, y0-1), -2, D, GLAS); H_([(674, y2+2), (681, y2+2), (684, (y2+y0)/2), (680, y0-1), (674, y0-1)], HOUT, -14, D-14)
        H_([(667, y0), (688, y0), (688, y0+3), (681, y0+6), (683, (y0+y1)/2), (685, y1-3), (678, y1), (667, y1)]); H_([(667, y1), (678, y1), (680, y1+4), (690, y1+7), (690, y1+11), (681, y1+14), (678, y1+17), (667, y1+17)])
    H_([(667, 582), (678, 582), (684, 594), (688, 596), (678, 600), (667, 600)]); H_([(667, 441), (675, 441), (678, 446), (684, 446), (682, 451), (677, 454), (677, 464), (682, 466), (679, 471), (667, 471)]); H_([(669, 408), (675, 402), (678, 408), (677, 441), (669, 441)])
    # balklagen en vloeren
    for y0, y1, yb in ((709, 721, 735), (565, 577, 590)): H_((617, y0, 667 if y0 < 700 else 662, y0+3), HOUT); [H_((a, y0+3, a+13, y1), KOPS) for a in (620, 642)]; H_((617, y1, 662 if y0 < 700 else 658, yb), HOUT, -3); g.vlak((617, y1+3, 660, y1+6), -1.6, 6, HOUT)
    H_((617, 440, 669, 464), HOUT); g.vlak((617, 441.6, 667, 445), 1, 4, HOUT); ligt_(g, 617, 696, -D, 4, 853, 857, N); H_((622, 846.6, 658, 853), HOUT)
    # de kapvoet, de dakkapel en de spuwer
    for A, B, b in (((616, 339), (671, 398), 6), ((616, 361), (658, 440), 9)): H_(lat(A, B, b).intersection(box(617, 300, 675, 441)), HOUT, -.6 if b > 6 else 0)
    H_([(656, 356), (668, 356), (668, 398), (672, 398), (672, 408), (650, 408), (650, 401), (656, 401)]); H_([(617, 351), (668, 351), (668, 356), (617, 356)], HOUT, -1); H_([(617, 310), (676, 310), (676, 332), (670, 340), (653, 340), (653, 334), (668, 334), (668, 316), (617, 316)]); g.vlak((658, 362, 660, 384), .6, D, GLAS)
    steel(g, vloei([(672, 401), (681, 392), (689, 395), (697, 397), (704, 397)], 5), 4.4, 2.6, -22, 1.3, HOUT); kop(g, 703, 397, 8, -18, 'golf', HOUT, .5, 0); g.vlak((672, 398, 684, 402), -8, 30, LOOD)
    # het beeld in de kamer
    k = .62; u = -24; hals(g, 636, u, [(13*k, 707), (12.6*k, 702), (11.4*k, 690), (10*k, 680), (7.4*k, 671)], N); beeld_(g, 636, 642, 707, u, -1, 'golf', (((-.16, .36), (-.05, .45)), ((.17, .35), (.07, .41))), .01, 1, 1, N); [stok(g, (636+12.6*k*math.sin(a), u+12.4*k*math.cos(a), 706), (636+8.2*k*math.sin(a), u+8*k*math.cos(a), 673), 1.3, .7, N) for a in (math.radians(-84+21*i) for i in range(9))]


# --- Fig. 3: het huis met de andreaskruisen en de overstekende topgevel ------------------------------
def op_vlak_(g, u, doe):
    """Teken op een plat vlak dat u voor het muurvlak ligt."""
    w = Bouw(); w.X = 9e3; doe(Gevel(w, g.H)); zet_om(g, (1, 0, 0, 0, 0, 1, 0, -u, 0, 0, 1, 0), lambda q: q.b.d.extend(w.d))


def lichtrij(g, V, y0, y1, u, r=5., soort='r'):
    """Een rij lichten met afgeronde bovenhoeken, verdiept in een houten vlak dat er al open voor is."""
    for a, e in V: loodruit(g, rond_boven(a, y0, e, y1, r), u, soort, 1.2, .5)


def fig_3(g):
    c, D, x0, x1 = 570, 210, 444, 698; V = [(460, 486), (490, 519), (523, 551), (555, 583), (587, 615), (619, 647), (651, 680)]; M = [488, 521, 553, 585, 617, 649]
    # stenen plint, deur en winkelpui
    for a, e in ((442, 461), (516, 700)): g.blokken((a, 1479, e, 1505), 1, 34, (), 6, .8, N, 24); g.vlak((a-.6, 1474, e+.6, 1479), 8, 24, N)
    g.vlak((461, 1501, 514, 1505), 8, 24, N); g.vlak((x0, 1340, x1, 1505), 4-D, D-1, WIT); ligt_(g, 430, 712, -D, 24, 1505, 1509, N)
    deur = Polygon([(461, 1501), *vloei([(461, 1394), (464, 1387), (474, 1383), (483, 1378), (487, 1370), (491, 1378), (500, 1383), (508, 1387), (512, 1394)], 5), (512, 1501)]).buffer(0); pui = rond_boven(528, 1380, 680, 1472, 13); boven = ((460, 484), (492, 516), (526, 550), (554, 576), (580, 600), (604, 625), (629, 649))
    g.vlak(box(x0, 1340, x1, 1474).difference(unary_union([deur, pui, *[rond_boven(a, 1343, e, 1373, 5) for a, e in boven]])), 0, 14, HOUT)
    lichtrij(g, boven, 1343, 1373, -5); [zuiltje(g, x, 1342, 1374, 1.8, .4, voet=4, top=4) for x in (552, 578, 602, 627)]; g.vlak((524, 1373.6, 682, 1378.6), 3.4, 6, HOUT)
    g.vlak((653, 1342.6, 680, 1372), .4, 4, WIT); kruis_(g, 653, 1342.6, 680, 1372, 2, 4.6); g.vlak(box(651, 1341, 682, 1374).difference(box(653, 1342.6, 680, 1372)), 2.4, 4, HOUT)
    [g.vlak(deur.buffer(b, join_style=2).difference(deur.buffer(a, join_style=2)).intersection(box(452, 1376, 519, 1474)), z, 4, HOUT) for a, b, z in ((0, 2, 4), (2, 4, 2.4))]
    hals(g, 487, 1, [(3, 1372), (4.6, 1368), (3, 1364), (5.6, 1360), (5.6, 1354), (3.4, 1352), (4.6, 1348), (2, 1344), (.6, 1341)], HOUT); [bloemblad(g, 487+s*4, 1379, 10, 4.6, s*58, 2, 4, .6, HOUT) for s in (1, -1)]
    g.vlak(deur.intersection(box(0, 0, 999, 1408)), -9, 14, HOUT); loodruit(g, deur.buffer(-3).intersection(box(463, 1390, 510, 1406)), -5, 'r', 1.4, .5); g.vlak((461, 1406.6, 512, 1412), -3.6, 8, HOUT)
    g.vlak((461, 1412, 512, 1501), -11, 14, HOUT); g.vlak((461, 1497, 512, 1501), -4, 8, N)
    for a, e in ((462, 486.6), (488, 511)): g.vlak((a, 1413, e, 1497), -8.4, 6, HOUT); [g.vlak(box(p, y, q, z).difference(box(p+1.6, y+1.8, q-1.6, z-1.8)), -6.8, 6, HOUT) for p, q in ((a+1, (a+e)/2-.5), ((a+e)/2+.5, e-1)) for y, z in ((1431, 1462), (1467, 1494))]; [zuiltje(g, a+4+i*5.6, 1414.6, 1428, 1.1, -7.4, voet=3, top=3) for i in range(4)]; g.vlak((a, 1428.4, e, 1430.4), -6, 6, HOUT)
    X = [528, 553, 578.6, 603, 628, 652, 680]; g.vlak((528, 1421, 680, 1427), -2, 8, HOUT); [g.vlak((x-1.6, 1380, x+1.6, 1472), -3, 8, HOUT) for x in X[1:-1]]
    for a, e in zip(X, X[1:]): [loodruit(g, d, -7, 'r', 1.3, .5) for d in delen(box(a+1, 1380, e-1, 1421).intersection(pui))]; loodruit(g, box(a+1, 1427, e-1, 1472), -7, 'r', 1.3, .5)
    for a, e in ((554.6, 577), (629.6, 650.6)): g.vlak((a, 1437, e, 1439.6), -4.6, 4, HOUT)
    g.vlak(pui.buffer(2, join_style=2).difference(pui).intersection(box(0, 0, 999, 1472)), 2, 6, HOUT)
    for a, e in ((445, 458), (516.6, 524), (684, 698)): g.vlak((a, 1340, e, 1474), 4, 16, HOUT); lagen_(g, a, e, 4, 0, [(1376, 1379, 2.4), (1379, 1382, 1.2), (1466, 1469, 1.2), (1469, 1474, 2.4)]); m = (a+e)/2; b = e-a; hoekzuil(g, m, b*.8, 1342, 1376, 5); [g.vlak((m-b*.32+i*b*.24, 1386, m-b*.2+i*b*.24, 1462), 5.2, 0, HOUT) for i in range(3)]
    # twee verdiepingen met zeven lichten en andreaskruisen
    for y0, yt, ys, yk, y1, u in ((1202, 1232, 1282, 1292, 1331, 7), (1081, 1102, 1146, 1153, 1195, 12)):
        g.vlak(box(x0, y0, x1, yk).difference(unary_union([q for a, e in V for q in (rond_boven(a, y0+2, e, yt-1.6, 5), rond_boven(a, yt+1.6, e, ys, 5))])), u-3, 12, HOUT); lichtrij(g, V, y0+2, yt-1.6, u-8); lichtrij(g, V, yt+1.6, ys, u-8)
        g.vlak((458, yt-1.6, 682, yt+1.6), u-1, 8, HOUT); lagen_(g, 459, 681, u-2, 8, [(ys, ys+3, 4), (ys+3, yk, 2)]); g.vlak((x0+4, yk, x1-4, y1), u-6, 6, WIT); g.vlak((458, y1-4, 682, y1), u-2.4, 8, HOUT)
        for a, e in V: kruis_(g, a, yk, e, y1-4, u-4, 5)
        for m in M: g.vlak((m-2, yk, m+2, y1), u-2.6, 8, HOUT); zuiltje(g, m, y0+2, ys-16, 1.6, u-2, voet=3, top=5); zuiltje(g, m, ys-16, y1-2, 2.8, u-1, voet=10, top=7)
        for a, e in ((445, 459), (681, 698)): g.vlak((a, y0, e, y1), u+1, 16, HOUT); hoekzuil(g, (a+e)/2-2.6, 8.6, y0+2, yk-4, u+2); hoekzuil(g, (a+e)/2+4, 5.4, y0+2, yk-4, u+1.6); g.vlak((a+2.4, yk+2, e-2.4, y1-6), u+2.6, 0, HOUT); g.vlak((a+4.6, yk+4.4, e-4.6, y1-8.4), u+4, 0, HOUT); lagen_(g, a, e, u+1, 0, [(yk-3, yk-1, 2.4), (yk-1, yk+1, 1.2), (y1-4, y1, 1.6)])
    for y0, y1, u in ((1331, 1341, 6), (1195, 1202.6, 12), (1073, 1081, 14)): h = (y1-y0)/3; lagen_(g, x0, x1, u, 14, [(y0, y0+h, 4), (y0+h, y0+2*h, 2.6), (y0+2*h, y1, .8)])
    # de zolderborstwering met de schoren onder de overstek
    g.vlak((x0+4, 1040, x1-4, 1073), 5, 14, WIT); lagen_(g, 492, 648, 8, 14, [(1040, 1043, 3), (1043, 1047, 1.4)]); g.vlak((x0, 1069, x1, 1073), 8.6, 14, HOUT); [g.vlak((x-2.2, 1047, x+2.2, 1069), 8, 14, HOUT) for x in (494, 505, 521, 537, 553, 570, 585, 601, 617, 634, 646)]
    for s in (1, -1):
        X_ = lambda p, q: sorted((c+1+s*p, c+1+s*q)); [g.vlak((X_(p, q)[0], 1030, X_(p, q)[1], 1073), 12, 18, HOUT) for p, q in ((77, 82), (113, 126))]; p, q = X_(83, 112); kruis_(g, p, 1048, q, 1069, 8, 4.6); ligt_(g, *X_(78, 126), 12, 34, 1031, 1038); [dwarsklos(g, c+1+s*q, 6, [(12, 1038), (33, 1038), (33, 1042), (14, 1068), (12, 1068)]) for q in (80, 122)]
    # de overstekende topgevel met de grote boog en het venster erachter
    top = 836; R = lambda y: (y-top)*128/(1021-top); boog = Polygon([(494, 1031), *vloei([(496, 1012), (502, 986), (514, 960), (530, 940), (548, 926), (570, 921), (592, 926), (610, 940), (626, 960), (638, 986), (644, 1012)], 5), (646, 1031)]).buffer(0); F = Polygon([(c, top+3), (c+R(1021), 1021), (c-R(1021), 1021)]).difference(boog)
    g.vlak(F, 32, -26, HOUT); op_vlak_(g, 33.8, lambda h: leien(h, F.buffer(-6, join_style=2).difference(boog.buffer(3)), 9, 8)); bak = box(0, 0, 999, 1022)
    [g.vlak(boog.buffer(b).difference(boog.buffer(a)).intersection(bak), z, -26, HOUT) for a, b, z in ((0, 1.6, 36), (1.6, 3.4, 34.6))]
    for a, e, k in ((437, 495, 0), (645, 703, 1)): [ligt_(g, a+q*(1-k), e-q*k, 4, 35+z, y0, y1) for y0, y1, q, z in ((1020, 1023, 0, 6), (1023, 1027, 4, 3), (1027, 1031, 7, 1))]
    nis = box(528, 966, 612, 1041); g.vlak(Polygon([(c, top+6), (c+R(1021)-6, 1040), (c-R(1021)+6, 1040)]).difference(nis), 4, 6, HOUT); op_vlak_(g, 5.8, lambda h: leien(h, boog.buffer(4).intersection(box(0, 0, 999, 1039)).difference(nis), 9, 8))
    g.vlak(box(528, 966, 612, 1040).difference(unary_union([rond_boven(a, 979, e, 1034, 6) for a, e in ((536, 565), (575, 604))])), 8, 12, HOUT); lichtrij(g, ((536, 565), (575, 604)), 979, 1034, 2, 6); lagen_(g, 530, 610, 8, 6, [(966, 969, 5), (969, 973, 3), (973, 976, 1), (1034, 1037, 3), (1037, 1040, 1.6)])
    for x in (532.6, 570, 607.4): zuiltje(g, x, 1008, 1034, 3, 9.4, voet=7, top=6); zuiltje(g, x, 976, 1008, 2, 9.4, voet=4, top=6)
    g.vlak((568, 918, 572, 966), 9, 6, HOUT)
    # dak, zijgevels en achterkant
    zadel(g, c, [(0, top-2), (128, 1019), (134, 1026)], 38, -D-6, 3, LEI, (9, 12, 'recht')); g.vlak([(c-6, top+3), (c, top-6), (c+6, top+3)], 39, D+4, LOOD); g.vlak(Polygon([(c, top+4), (c+R(1021), 1021), (x1, 1040), (x1, 1341), (x0, 1341), (x0, 1040), (c-R(1021), 1021)]), 4-D, D-1, WIT)
    for X, k in ((x0, -1), (x1, 1)): zijgevel(g, X, k, D, [(1024, 1195, 6), (1195, 1331, 6), (1331, 1479, 6)], None, 1, -10); zij_(g, X, k, lambda h: h.blokken((0, 1479, D, 1505), 1, 34, (), 2, .8, N, 6))


# --- Fig. 4 en 5: gesneden stijlen, vergroot -----------------------------------------------------------
def kandelaber(g, x, E, b, u, mat=HOUT):
    """Een staand ornament op de as x: E = [(soort, y onder, hoogte), ...] met blad (l), hangend blad (h), vaas (v), knoop (k), aar (a), krullen (r), lint (x) en steel (s); b is de halve breedte."""
    B = lambda px, y, l, w, a, z=1.: bloemblad(g, px, y, l, w, a, w*.42, u, z, mat)
    for s_, y, h in E:
        if s_ == 'l': [B(x+s*b*.1, y, h*.82, b*.62, s*30) for s in (1, -1)]; B(x, y, h, b*.6, 0); [B(x+s*b*.1, y-h*.05, h*.5, b*.5, s*66) for s in (1, -1)]
        if s_ == 'h': [B(x+s*b*.12, y-h, h*.84, b*.62, 180-s*28) for s in (1, -1)]; B(x, y-h, h, b*.56, 180); [B(x+s*b*.12, y-h*.92, h*.5, b*.46, 180-s*62) for s in (1, -1)]
        if s_ == 'v': hals(g, x, u-.6, [(b*.42, y), (b*.42, y-h*.06), (b*.18, y-h*.14), (b*.5, y-h*.4), (b*.72, y-h*.66), (b*.5, y-h*.84), (b*.32, y-h*.9), (b*.6, y-h*.97), (b*.6, y-h)], mat); [bloemblad(g, x+s*b*.24, y-h*.18, h*.42, b*.34, s*14, 1.4, u+b*.42, .6, mat) for s in (1, -1)]
        if s_ == 'k': bol(g, x, y-h/2, b*.7, h*.26, hoog=b*.4, uit=u, mat=mat); [bol(g, x+s*b*.5, y-h/2, h*.36, h*.36, hoog=h*.3, uit=u, mat=mat) for s in (1, -1)]
        if s_ == 'r':
            for s in (1, -1): steel(g, voluut(x+s*b*.52, y-h*.55, min(b*.42, h*.42), s, 180 if s > 0 else 0, 1.5, 26, .24), b*.09, b*.06, u, 1.4, mat); bol(g, x+s*b*.52, y-h*.55, b*.12, b*.12, hoog=b*.14, uit=u, mat=mat); B(x, y, h*.7, b*.36, s*38)
        if s_ == 'x': [g.vlak(lat((x-s*b*.95, y), (x+s*b*.1, y-h), b*.2), u+(1.8 if s > 0 else 1.2), 0, mat) for s in (1, -1)]; B(x, y-h*.1, h*.7, b*.4, 0)
        if s_ == 's': steel(g, [(x, y), (x, y-h)], b*.1, b*.1, u, 1.3, mat)
        if s_ == 'a':
            for q, a in ((0, 0), (-1, -20), (1, 20)):
                t = math.radians(a); px, py = x+q*b*.42, y-h*(.42 if q == 0 else .3); steel(g, vloei([(x, y), (x+q*b*.12, y-h*.18), (px, py)], 4), b*.06, b*.05, u, 1.3, mat); L = h*(.55 if q == 0 else .46)
                for i in range(5): z = L*i/6; [bloemblad(g, px+z*math.sin(t), py-z*math.cos(t), L*.3, b*.2, a+e, 1.8, u, 1, mat) for e in (-26, 26)]
                bloemblad(g, px+L*.8*math.sin(t), py-L*.8*math.cos(t), L*.28, b*.18, a, 1.8, u, 1, mat)


def kapiteel_(g, x, y0, y1, b0, b1, u, mat=HOUT):
    """Een gesneden kapiteel: een kelk die naar boven uitloopt, met bladeren en twee krullen."""
    h = y1-y0; g.vlak([(x-b1, y0), (x+b1, y0), (x+b1*.96, y0+h*.16), (x+b0, y1), (x-b0, y1), (x-b1*.96, y0+h*.16)], u, 4, mat); g.vlak((x-b1, y0, x+b1, y0+h*.1), u+3.4, 4, mat); g.vlak((x-b0-1, y1-h*.06, x+b0+1, y1), u+3, 4, mat)
    for s in (1, -1): steel(g, voluut(x+s*b1*.66, y0+h*.3, h*.17, s, 180 if s > 0 else 0, 1.6, 28, .2), h*.045, h*.03, u, 1.6, mat); bloemblad(g, x+s*b0*.55, y1-h*.08, h*.6, b0*.62, s*16, h*.09, u, .7, mat)
    bloemblad(g, x, y1-h*.08, h*.66, b0*.8, 0, h*.13, u, .6, mat); bol(g, x, y0+h*.24, h*.12, h*.12, hoog=h*.12, uit=u, mat=mat)


def eierlijst_(g, x0, x1, y0, y1, u, n, mat=HOUT):
    """Een rij eieren in schalen, met pijlen ertussen."""
    w = (x1-x0)/n; h = y1-y0
    for i in range(n): x = x0+w*(i+.5); v = Polygon([(x-w*.4, y0), *[(x-w*.4*math.cos(t), y0+h*.92*math.sin(t)) for t in (math.pi*k/12 for k in range(1, 12))], (x+w*.4, y0)]); g.vlak(v.difference(v.buffer(-w*.1)), u+1.6, 0, mat, klein=.3); bol(g, x, y0+h*.36, w*.23, h*.34, h*.44, hoog=w*.2, uit=u, mat=mat); bloemblad(g, x+w/2, y1, h*.9, w*.16, 0, 1.6, u, 1, mat)


def briefpaneel(g, x0, y0, x1, y1, u, n=3):
    """Een paneel met gevouwen linnen: staande plooien met een gegolfde boven- en onderkant."""
    g.vlak((x0, y0, x1, y1), u, 5, HOUT); w = (x1-x0-6)/n
    for i in range(n): a = x0+3+w*i; g.vlak([(a+.6, y0+8), (a+w*.3, y0+4), (a+w*.7, y0+4), (a+w-.6, y0+8), (a+w-.6, y1-8), (a+w*.7, y1-4), (a+w*.3, y1-4), (a+.6, y1-8)], u+1.8, 3, HOUT); [g.vlak((a+q-.7, y0+9, a+q+.7, y1-9), u+3, 2, HOUT) for q in (w*.22, w*.78)]; bol(g, a+w/2, (y0+y1)/2, w*.18, (y1-y0)/2-9, hoog=1.6, uit=u+1.8, mat=HOUT)


def beestje(g, x, y, k, u, mat=HOUT):
    """Een zittend diertje op een zuil, naar links kijkend; y is de bovenkant van de zuil en k de schaal."""
    B = lambda dx, dy, w, op, a=0., z=0., h=None: bol(g, x+dx*k, y+dy*k, w*k, op*k, None, a, (h or min(w, op))*k, u+z*k, 0, mat)
    B(4, -11, 11, 11, 0, 0, 9); B(-3, -19, 7, 13, -14, 0, 8); B(-9, -34, 6, 7, 0, 2, 7); B(-15, -32, 6, 3.6, -8, 3, 5); [B(-6+q*2, -41, 1.8, 4.6, 14*q, z, 2) for q, z in ((-1, 4), (1, 1))]; [B(-10+q, -7, 2.8, 9, 4, z, 3.4) for q, z in ((0, 5), (4, 1))]; B(7, -5, 8, 4.6, 0, 7, 4); B(-9, -1.6, 5, 2, 0, 6, 3); B(16, -5, 6, 2, -30, 0, 2); B(-13, -35, 1, 1, 0, 8, 1)


def fig_4(g):
    x0, x1, u = 112, 384, 10; P = (183.6, 329); bak = box(192, 1100, x1, 1166)
    lagen_(g, x0, x1, u, 24, [(953, 965, 8), (965, 968, 14), (968, 973, 12), (973, 977, 9), (977, 981, 7), (981, 990, 2)], 0, 0); [bol(g, x0+5+i*7.2, 985.6, 2.6, 2.6, hoog=2.6, uit=u+2, mat=HOUT) for i in range(37)]
    # de vlakke wand links, met staande planken en een tussenlijst
    for a, e, z in ((114, 119.4, 3), (119.8, 140.6, 2), (141, 166, 2)): g.vlak((a, 990, e, 1510), z, 14, HOUT)
    lagen_(g, 112, 166, 3, 0, [(1272, 1275, 3), (1275, 1281, 5), (1281, 1287, 3), (1287, 1292, 4.4), (1292, 1297, 2.6), (1297, 1301, 1.4)], 0, 0)
    # de lijst boven de boog met de briefpanelen
    boog = lambda c, a, b: Polygon([(c-a, 1386), (c-a, 1180), *ell(c, 1172, a, b, 180, 0, 30), (c+a, 1180), (c+a, 1386)]); c = 256.4; O = [boog(c, 56, 36), boog(c+145, 56, 36)]; vakken = [box(207, 999, 305, 1109), box(353, 999, x1, 1109)]
    g.vlak(box(166, 990, x1, 1386).difference(unary_union(O+vakken)), 0, 20, HOUT)
    for v, X in zip(vakken, ((216, 260), (361,))): g.vlak(v.difference(unary_union([box(a, y, a+38, y+44) for a in X for y in (1007, 1057)])), -3, 14, HOUT); [briefpaneel(g, a+.2, y+.2, min(a+37.8, x1), y+43.8, -8, 3 if a < 300 else 2) for a in X for y in (1007, 1057)]; a, _, z, _ = v.bounds; z = z if z < x1 else z+9; g.vlak(box(a, 999, z, 1109).difference(box(a+2.4, 1001.4, z-2.4, 1106.6)).intersection(box(0, 0, x1, 1200)), 1.4, 6, HOUT)
    for q in O:
        for a, b, z in ((0, 2.4, 3.4), (2.4, 9, 1.4), (9, 11, 3), (15.4, 17, 1.6)): g.vlak(q.buffer(b, quad_segs=24).difference(q.buffer(a, quad_segs=24)).intersection(bak).difference(box(P[1]-11, 0, P[1]+11, 1200)), z, 0, HOUT, klein=1)
    for k in (0, 145):
        for i in range(27): t = math.radians(12+156*i/26); X, Y = c+k-61.6*math.cos(t), 1172-41.6*math.sin(t); (194 < X < P[1]-13 or P[1]+13 < X < x1-2) and bol(g, X, Y, 2, 2, hoog=2, uit=1.4, mat=HOUT)
    # de gesneden stijlen, met hun kapiteel, kandelaber en voet
    for x in P:
        g.vlak((x-9.6, 990, x+9.6, 1386), 4, 24, HOUT); kapiteel_(g, x, 990, 1018, 8.4, 11.6, 6)
        kandelaber(g, x, [('h', 1046, 26), ('s', 1062, 18), ('l', 1078, 24), ('h', 1100, 22), ('h', 1118, 20), ('k', 1130, 9), ('r', 1148, 18), ('x', 1172, 26), ('v', 1198, 24), ('h', 1222, 24), ('h', 1240, 20), ('v', 1264, 24), ('l', 1290, 26), ('k', 1300, 9), ('r', 1318, 18), ('v', 1334, 16), ('l', 1350, 17)], 8.8, 4)
        for s in (1, -1): [g.vlak((min(x+s*a, x+s*e), y, max(x+s*a, x+s*e), 1386), z, 12, HOUT) for a, e, y, z in ((9.6, 11.4, 1000, 2.4), (14.4, 16, 990, 1.4))]
        lagen_(g, x-10, x+10, 6, 26, [(1350, 1352, 1.2), (1352, 1355, 2.6), (1355, 1373, 0), (1373, 1376, 2.4), (1376, 1386, 1.2)])
    # de vensterbank met de tandlijst en de borstwering met zuiltjes
    g.vlak((192, 1386, x1, 1402), 6, 24, HOUT); ligt_(g, 192, x1, 6, 9, 1386, 1389); lagen_(g, 188, x1, 4, 22, [(1402, 1406, 8), (1406, 1410, 6), (1410, 1416, 2)], 0, 0); tandrij(g, [193+i*6 for i in range(32)], 3, 1406, 1409.6, 10, 1.6, HOUT); [bol(g, 196+i*16.8, 1413.6, 5, 2.6, hoog=3, uit=6, mat=HOUT) for i in range(12)]
    g.vlak((166, 1386, 192, 1510), 5, 24, HOUT); g.vlak((169, 1386, 180, 1417), 8, 0, HOUT); kandelaber(g, 174.6, [('h', 1402, 15), ('l', 1416, 13)], 5, 8); kapiteel_(g, 180, 1417, 1440, 8.4, 10.6, 7); kandelaber(g, 180, [('h', 1462, 20), ('k', 1472, 9), ('v', 1488, 15), ('h', 1508, 20)], 8.4, 5)
    g.vlak((192, 1416, x1, 1431), 0, 20, HOUT); g.vlak((192, 1431, x1, 1510), -5, 14, WIT)
    for i, x in enumerate((231, 275, 326)):
        g.vlak((x-13, 1431, x+13, 1510), 0, 18, HOUT); hals(g, x, 3, [(6, 1510), (6, 1442), (7.6, 1440), (7.6, 1436), (6, 1434), (6.6, 1431)], HOUT, 1); beestje(g, x, 1431, .44, 5)
        for s in ((1, -1) if i == 1 else (1,)): [[stok(g, A, B, .8, .8, HOUT) for A, B in zip(W, W[1:])] for k in range(5) for W in ([(x+s*6*math.sin(t), 3+6*math.cos(t), 1444+k*13+13*q/6) for q in range(7) for t in (math.radians(-80+160*q/6),)],)]


def fig_5(g):
    # de bovendorpel met zijn lijst, en de linkerstijl
    d = 26; lagen_(g, 731, 812, 10, d+10, [(952, 970, 6), (970, 973, 14), (973, 978, 12), (978, 982, 9), (982, 987, 7), (987, 1000, 4), (1000, 1003, 9), (1003, 1008, 7), (1008, 1012, 5), (1012, 1022, 1), (1022, 1029, 3)], 0, 0); eierlijst_(g, 732, 811, 1012, 1022, 11, 9)
    g.vlak((737, 1029, 803, 1462), 0, d, HOUT); [g.vlak((a, 1029, e, 1462), z, 2, HOUT) for a, e, z in ((737, 742, 2), (746, 752, 4), (788, 793, 4), (797, 803, 2))]; g.vlak((752, 1029, 788, 1462), 3, 2, HOUT)
    kapiteel_(g, 770, 1030, 1070, 15, 20, 5); lagen_(g, 753, 787, 5, 2, [(1069, 1072, 4), (1072, 1075, 2)])
    kandelaber(g, 770, [('a', 1150, 72), ('s', 1190, 40), ('l', 1190, 40), ('k', 1200, 11), ('l', 1236, 36), ('h', 1262, 28), ('s', 1300, 40), ('l', 1290, 26), ('l', 1396, 26), ('k', 1404, 8), ('v', 1456, 50)], 16, 3)
    for s in (1, -1): rozet_(g, 770+s*8.4, 1306, 6, 8, 3, 2.4); [g.vlak(lat((770, 1312), (770+s*17, 1392), b), z+.4*s, -3, HOUT) for b, z in ((5, 7), (1.4, 8.6))]; [bloemblad(g, 770+s*14, 1322+q*18, 14, 6, s*(12+q*8), 2.4, 3, .8, HOUT) for q in (0, 1, 2)]
    # de regel en de schoor links onder
    g.vlak((716, 1268, 737, 1308), 0, d-3, HOUT); S = Polygon([(712, 1300), (722, 1306), (735, 1318), (752, 1342), (752, 1394), (742, 1366), (728, 1338), (712, 1322)]); g.vlak(S.intersection(box(700, 1290, 737, 1400)), 2, d-4, HOUT); [bol(g, *q, 3, 3, hoog=2.6, uit=2, mat=HOUT) for q in ((718, 1314), (725, 1321), (731, 1330))]
    # het gestucte vlak, de regel met de eierlijst en het zuiltje met het diertje
    g.vlak((803, 1172, 951, 1456), -7, 20, WIT); g.vlak((803, 1082, 1000, 1112), 5, d+5, HOUT); ligt_(g, 803, 960, 4, 8, 1082, 1088); lagen_(g, 803, 983, 4, d, [(1112, 1115, 8), (1115, 1119, 6)], 0, 0); g.vlak((803, 1119, 983, 1140), 2, d, HOUT); eierlijst_(g, 811, 982, 1119, 1133, 2, 6); tandrij(g, [813+i*6.1 for i in range(28)], 3, 1134, 1139.6, 2, 2, HOUT); g.vlak((803, 1140, 951, 1172), 0, d-2, HOUT)
    g.vlak((857, 1172, 908, 1456), 0, d, HOUT); [g.vlak((a, 1172, e, 1456), 1.6, 2, HOUT) for a, e in ((857, 860), (905, 908))]
    hals(g, 882, 4, [(12.6, 1346), (11.4, 1343), (11.4, 1202), (13, 1199), (13, 1196), (11, 1194), (11.6, 1190), (14.6, 1187), (14.6, 1181)], HOUT, 1); beestje(g, 883, 1181, .98, 5)
    for i in range(6):
        y = 1204+i*23.2; [bol(g, 882+s*7, y+11.6, 1.6, 2.4, hoog=1.6, uit=12.6, mat=HOUT) for s in (1, -1)]; i < 5 and bol(g, 882, y+23.2, 1.8, 2.6, hoog=1.8, uit=15, mat=HOUT)
        for s in (1, -1): W = [(882+s*11.6*math.sin(t), 4+11.6*math.cos(t), y+23.2*k/8) for k in range(9) for t in (math.radians(-80+160*k/8),)]; [stok(g, a, e, 1, 1, HOUT) for a, e in zip(W, W[1:])]
    lagen_(g, 871, 893, 12, 14, [(1346, 1349, 3), (1349, 1370, 0), (1370, 1373, 2), (1373, 1376, 4.4), (1376, 1380, 2.4)]); g.vlak((872, 1380, 892, 1432), 12, 14, HOUT); g.vlak((858, 1425, 907, 1432), 14, 14, HOUT); [g.vlak([(882+s*10, 1425), (882+s*24, 1425), (882+s*17, 1414)], 8, 8, HOUT) for s in (1, -1)]; g.vlak((858, 1432, 907, 1456), 5, 14, HOUT)
    # de rechterstijl met de kop, het kapiteel, het snijwerk en de voet
    g.vlak((951, 980, 1018, 1466), 0, d, HOUT); [g.vlak((a, 1172, e, 1380), z, 2, HOUT) for a, e, z in ((952, 957, 2), (961, 966, 4), (1002, 1006, 4), (1012, 1018, 2))]
    g.vlak((951, 980, 957, 1036), 3, 2, HOUT); g.vlak((960, 980, 965, 1050), 4, 2, HOUT); g.vlak((965, 980, 1000, 1050), 9, 6, HOUT); g.vlak((1005, 980, 1018, 1082), 4, 2, HOUT); lagen_(g, 962, 1002, 9, 6, [(1050, 1054, 2), (1054, 1061, .6), (1061, 1066, 4), (1066, 1082, 1.6)])
    g.vlak((983, 1082, 1006, 1148), 6, 4, HOUT); kop(g, 994, 1108, 36, 9, 'krul', HOUT, .8, 0); [bloemblad(g, 994+q*5, 1132, 20, 7, 180-q*8, 3, 8, .7, HOUT) for q in (-1, 0, 1)]
    kapiteel_(g, 984, 1148, 1194, 15, 20, 5); lagen_(g, 967, 1001, 5, 2, [(1193, 1196, 4), (1196, 1200, 2)]); g.vlak((966, 1200, 1002, 1380), 3, 2, HOUT)
    kandelaber(g, 984, [('k', 1212, 10), ('r', 1232, 24), ('v', 1250, 26), ('h', 1284, 32), ('r', 1272, 22), ('l', 1314, 34), ('k', 1318, 9), ('h', 1340, 22), ('k', 1352, 9), ('l', 1378, 26)], 16, 3)
    lagen_(g, 966, 1002, 5, d, [(1378, 1381, 2), (1381, 1386, 3.4), (1386, 1390, 5), (1390, 1404, 2.4), (1404, 1408, 4), (1408, 1412, 7), (1412, 1422, 5), (1422, 1432, 12), (1432, 1435, 9.6)]); g.vlak((955, 1435, 1014, 1466), 8, d, HOUT)


@blad(B_203, 'Oud-Fransche vakwerkbouw', (-24, 9), 1635)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5): f(g)
