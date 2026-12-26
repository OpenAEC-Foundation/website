"""Gugel, plaat IV.28: een ingebouwde loggia onder een topgevel, een overdekt bordes van hetzelfde gebouw, twee balkons boven elkaar met een detail, en
een open loggia over twee verdiepingen met haar doorsnede. Elke figuur is een vrijstaand lichaam: stijlen en leuningen rondom, met de achterwand erachter."""
from i_163_loges import *
from smeed import lijnwerk

B_166 = '200L'
schuif, maat = affinity.translate, affinity.scale


def stijl_166(g, x, u, L, mat=HOUT):
    """Een stijl om de as (x, u): vierkante stukken ('v', halve breedte, y0, y1) en draaiwerk ('r', silhouet)."""
    for s in L:
        if s[0] == 'v': _, w, y0, y1 = s; st(g, (x-w, y0, x+w, y1), u-w, u+w, mat)
        else: gedraaid(g, x, u, s[1], mat=mat)


def lat_166(g, p, q, h, a, e, vak=None, mat=HOUT, rug=1.2):
    """Een schuin stuk hout van p naar q met een verhoogde rug; `vak` snijdt de einden af."""
    l = LineString([p, q])
    for b, u0, u1 in ((h/2, a, e), (h/2-1.8, e, e+rug)):
        v = l.buffer(b, cap_style=2); v = v if vak is None else v.intersection(vak); [st(g, d, u0, u1, mat) for d in delen(v)]


def ruit_166(x, y, r, k=1.): return Polygon([(x, y-r*k), (x+r, y), (x, y+r*k), (x-r, y)])


def bus_166(x, y, r):
    """Een kruisvormige opening: vier kleine lobben om een hart."""
    return unary_union([Point(x+a*r*.7, y+b*r*.7).buffer(r*.5, 5) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]+[Point(x, y).buffer(r*.5, 5)])


def naad_166(x, y, w, h, soort):
    """De opening op de naad van twee planken, en die in het midden van een plank."""
    P = lambda L: Polygon([(x+a*w, y+b*h) for a, b in L]+[(x-a*w, y+b*h) for a, b in L[::-1]])
    if soort == 'druppel': return bus_166(x, y+.09*h, .19*w).union(P([(.03, .13), (.1, .24), (.17, .34), (.09, .52), (.04, .7)])).union(bus_166(x, y+.8*h, .17*w))
    if soort == 'vaas': return P([(.12, .03), (.16, .07), (.07, .13), (.2, .3), (.25, .42), (.08, .5), (.24, .58), (.21, .74), (.08, .88), (.17, .93), (.12, .97)])
    return P([(.2, .04), (.24, .1), (.09, .18), (.13, .3), (.27, .52), (.22, .7), (.07, .84), (.2, .92), (.16, .97)])                         # peer


def midden_166(x, y, w, h, soort):
    if soort == 'druppel': return bus_166(x, y+.32*h, .19*w).union(Point(x, y+.7*h).buffer(.09*w, 6)).union(box(x-.05*w, y+.82*h, x+.05*w, y+h))
    return Point(x, y+(.5 if soort == 'vaas' else .16)*h).buffer(.09*w, 6)


def planken_166(g, x0, x1, y0, y1, n, a, e, soort='druppel'):
    """Een leuning van n uitgezaagde planken naast elkaar."""
    w = (x1-x0)/n; gat = unary_union([naad_166(x0+i*w, y0, w, y1-y0, soort) for i in range(n+1)]+[midden_166(x0+(i+.5)*w, y0, w, y1-y0, soort) for i in range(n)])
    [st(g, d, a, e) for i in range(n) for d in delen(box(x0+i*w+.12, y0, x0+(i+1)*w-.12, y1).difference(gat))]


def regel_166(g, x0, x1, y0, y1, a, e, neus=1.6):
    """Een liggend hout met een afgeronde bovenlijst."""
    k = (y1-y0)*.4; dwars_78(g, x0, x1, [(a, y0), (e+neus, y0), (e+neus, y0+k*.7), (e, y0+k), (e, y1-.8), (e-.8, y1), (a, y1)], HOUT, 1)


def tongen_166(g, x0, x1, y0, y1, n, a, e):
    """Een uitgezaagde strook met puntige tongen en sleutelgatvormige openingen."""
    w = (x1-x0)/n; h = y1-y0; P = []
    for i in range(n): x = x0+i*w; P += [(x+w*.1, y0+h*.62), (x+w*.3, y0+h*.95), (x+w*.5, y0+h*.82), (x+w*.7, y0+h*.95), (x+w*.9, y0+h*.62)]
    st(g, Polygon([(x0, y0), (x0, y0+h*.5), *P, (x1, y0+h*.5), (x1, y0)]).difference(unary_union([Point(x0+i*w, y0+h*.52).buffer(w*.13, 6) for i in range(1, n)])), a, e)


def deur_166(g, v, u, ruiten=2, onder=0.):
    """Een dubbele deur of raam in een kozijn, met glas boven een paneel."""
    x0, y0, x1, y1 = v; m = (x0+x1)/2; t = y1-(y1-y0)*onder; W = [box(a, y0+5, b, t-3) for a, b in ((x0+5, m-2.2), (m+2.2, x1-5))]; st(g, v, u-7, u, HOUT, W); rand_78(g, box(*v), 2.4, u, 2)
    for w in W:
        a, p, b, q = w.bounds; st(g, w.buffer(1), u-5, u-4.2, GLAS); [st(g, (a, p+(q-p)*i/ruiten-.8, b, p+(q-p)*i/ruiten+.8), u-4.2, u-1.4) for i in range(1, ruiten)]
        if onder: rand_78(g, box(a, t+1, b, y1-4), 2, u, 1.4); diamant_163(g, a+4, t+5, b-4, y1-8, u, 1.6)
    st(g, (m-1.4, y0+5, m+1.4, y1-3), u, u+1.8)


# ---- figuur 1: de ingebouwde loggia ----
C1_166 = 558.5
f_166 = lambda x, o=0.: 256-(x-400)*.4623+o


def fig_1(g):
    """De loggia onder een topgevel met een ruim overstek; het front staat 8 mm voor de muur, de ruimte erachter is 96 mm diep."""
    c, T = C1_166, 96.; s = lambda x: 2*c-x
    muur = Polygon([(242, 862), (242, f_166(242, 20)), (c, f_166(c, 20)), (s(242), f_166(242, 20)), (s(242), 862)]); g.baksteen((242, 200, s(242), 862), 108, 17, gaten=[(326, 306, s(326), 792)], uit=0, diep=16, voeg=.8, mat=WIT, buiten=muur)
    st(g, (326, 306, s(326), 792), -T-10, -T, WIT, [box(505, 533, 613, 790.6)]); [st(g, (x, 306, x+10, 792), -T, -16, WIT) for x in (316, s(326))]; st(g, (326, 306, s(326), 312), -T, -6.4); st(g, (326, 791, s(326), 797), -T, -6)
    [st(g, (326.3+i*18.6, 312.2, 326.3+i*18.6+6, 316), -T, -16) for i in range(25)]                                                    # de zolderbalken
    deur_166(g, (505.4, 533.4, 612.6, 790), -T+1, 4, .24); [rand_78(g, box(*v), b, -T, 2.4, WIT) for v, b in (((501, 526, 617, 791), 4), ((484, 520, 497, 791), 2), ((621, 520, 634, 791), 2))]

    def wand():
        rand_78(g, box(355, 484, 433, 714), 3, -T, 2, WIT); rand_78(g, box(367, 496, 421, 703), 2, -T, 1.4, WIT); m = (395, 616); st(g, Point(m).buffer(16, 16).difference(Point(m).buffer(12, 16)), -T, -T+3, WIT); st(g, Point(m).buffer(12, 16), -T, -T+.8, LOOD)
        for d in range(0, 360, 90): r = math.radians(d); [bloemblad(g, m[0]+16*math.sin(r), m[1]-16*math.cos(r), l, 4, d+k, 1.6, -T, .6, WIT) for k, l in ((-36, 6), (0, 8), (36, 6))]
    beide(g, c, wand)
    # het front: stijlen, het hoge fries, de vakken met andreaskruisen en de leuning
    for x in (331.5, 457, s(457), s(331.5)):
        stijl_166(g, x, 1, [('v', 6.8, 308, 519.6), ('v', 10, 520, 523), ('v', 11.6, 523.3, 527), ('v', 9, 527.3, 530), ('r', [(8.4, 530.3), (8, 534), (5.4, 540), (5, 543), (4, 545), (3.6, 560), (4.6, 640), (5, 690), (5.6, 692), (6.6, 696.8)]), ('v', 6.8, 697, 790)]); st(g, (x-7.4, 791, x+7.4, 801), -8, 11); st(g, (x-6, 803.6, x+6, 809.6), -8, 10)
    st(g, (324.6, 296, s(324.6), 306), -6, 7.6)
    for x0, x1, n in ((338.6, 449.9, 8), (464.1, s(464.1), 14), (s(449.9), s(338.6), 8)): planken_166(g, x0, x1, 318, 398.6, n, -3, 0, 'druppel'); st(g, (x0, 307, x1, 318), -5, 3)
    beide(g, c, lambda: (vak_166(g), regel_166(g, 338.6, 449.9, 723, 732, -4, 5), planken_166(g, 339, 449.6, 739, 783, 8, -1.4, 1.2), regel_166(g, 338.6, 449.9, 783.4, 791, -4, 5)))
    regel_166(g, 464.1, s(464.1), 723, 732, -4, 5); regel_166(g, 464.1, s(464.1), 783.4, 791, -4, 5); planken_166(g, 464.4, s(464.4), 739, 783, 14, -1.4, 1.2)
    L = Polygon([(464, 300), (s(464), 300), (s(464), 520), (464, 520)]); lat_166(g, (430, 424), (700, 296), 13, -2, 3, L); lat_166(g, (s(430), 424), (s(700), 296), 13, -2.6, 3.4, L); drop = lambda x, y: Polygon(omtreklijn([(x-4.4, y-24), (x+4.4, y-24), (x+4.4, y-5), (x+2.4, y-4), [(x+3.4, y-2), (x, y+4)], [(x-3.4, y-2), (x-2.4, y-4)], (x-4.4, y-5)]))
    for i in range(6): x = 485+i*14.6; y = 428-i*8.2; [st(g, drop(X, y), 0, 2.6) for X in {round(x, 2), round(s(x), 2)}]
    st(g, drop(c, 387), 0, 2.6); beide(g, c, lambda: st(g, omtreklijn([(465, 412), (474, 414), (474, 470), [(474, 476), (471, 481), (465, 482)]]), -1, 2.6))
    # de balkkoppen, het touwlijstje en de geribde band onder de vloer
    for x in (395.5, 508, c, s(508), s(395.5)): st(g, (x-6, 791.4, x+6, 799), -8, 10); st(g, (x-6, 804, x+6, 809.6), -8, 9)
    st(g, (326, 797.4, s(326), 803), -T, 6); st(g, (326, 803.3, s(326), 810.4), -16, 4); st(g, (300, 811, s(300), 815), -1, 8); st(g, (300, 815.3, s(300), 834), -1, 3)
    X = [324, 337.5, 389.5, 401.5, 451, 463, 502, 514, c-6, c+6, s(514), s(502), s(463), s(451), s(401.5), s(389.5), s(337.5), s(324)]
    for a, b in zip(X[1::2], X[2::2]): n = max(3, round((b-a-10)/9)); [st(g, [(a+5+(b-a-10)*i/n+3, 803.8), (a+5+(b-a-10)*(i+1)/n, 803.8), (a+5+(b-a-10)*(i+1)/n-3, 810), (a+5+(b-a-10)*i/n, 810)], 4, 7) for i in range(n)]
    n = round((s(301)-301)/9.35); [st(g, (301.8+i*9.35, 817, 306.6+i*9.35, 833), 3, 6.6) for i in range(n)]; dwars_78(g, 290, s(290), [(834.4, 0), (834.4, 9), (838, 11), (842, 11), (862, 11), (862, 0)], N)
    top_166(g)


def vak_166(g):
    """Een zijvak boven: de geprofileerde regel, het andreaskruis, ronde sterren in de zijhoeken en een waaier in de bovenhoek."""
    regel_166(g, 338.6, 449.9, 399, 411, -5, 4); V = box(338.6, 411.4, 449.9, 500); lat_166(g, (330, 414), (460, 486), 12, -3, 2, V); lat_166(g, (330, 484), (460, 412), 12, -2.4, 3, V)
    for x, k in ((352, 1), (436.5, -1)):
        d = Polygon([(x-13*k, 424), (x-13*k, 471), (x+27*k, 448)]); st(g, d, -2.6, 0, HOUT, [Point(x, 447.5).buffer(9.6, 14)]); st(g, Point(x, 447.5).buffer(9.6, 14).difference(Point(x, 447.5).buffer(7, 14)), -2.6, 1.6); st(g, Polygon([(x+r*math.sin(i*math.pi/6), 447.5-r*math.cos(i*math.pi/6)) for i in range(12) for r in ((5.6 if i % 2 == 0 else 3),)]), -2, 1)
        for y in (431, 464): bol(g, x-7*k, y, 2.4, 2.4, hoog=2, uit=0, mat=HOUT)
        P = []
        for i in range(8): y = 414+i*11; P += [(y, 0), (y+2, 4.4), (y+8, 4.4), (y+10, 0)]
        X = 338.9 if k > 0 else 449.6; st(g, [(X, 412)]+[(X+k*a, y) for y, a in P if y < 500]+[(X, 502)], 0, 3)
    st(g, [(354, 411.6), (434.6, 411.6), (394.3, 434)], -2.6, -1); [bloemblad(g, 394.3, 431, 15 if abs(d) < 60 else 24, 6, d, 2.4, -1, .5, HOUT) for d in (-68, -40, -20, 0, 20, 40, 68)]; [st(g, Point(344+i*11.2, 411.4).buffer(4.4, 6).intersection(box(330, 411.4, 460, 420)), -1, 2) for i in range(10)]
    for k in (1, -1):                                                                                                                 # de geschulpte onderrand van het kruis
        X = lambda a: 394.3+k*a; st(g, omtreklijn([(X(0), 456), (X(55), 487), (X(55), 512), [(X(50.6), 508), (X(48), 500), (X(47), 492)], *[p for i in range(5) for p in ((X(43-i*9), 486-i*5), (X(39-i*9), 487.6-i*5), (X(36-i*9), 482-i*5))], (X(0), 462)]), -1.6, .4)


def top_166(g):
    """De topgevel: het uitgezaagde schot (naar de foto nagetrokken), de makelaar, de windveren, het dak en de palmetten."""
    c, U = C1_166, 52.; s = lambda x: 2*c-x; T = Polygon([(364, 293.6), (549, f_166(549, 21)), (549, 293.6)]); D = lijnwerk(B_166, 'schotwerk', (352, 205, 552, 297), klein=3, sluit=0)
    gaten = [q.buffer(.4) for d in D for q in delen(d.buffer(-.55).buffer(.55)) if q.area > 1.4 and q.intersection(T.buffer(.5)).area > .8*q.area]; board = T.difference(unary_union(gaten)); beide(g, c, lambda: [st(g, d, U-2, U+2) for d in delen(board) if d.area > 3])
    st(g, (549.6, f_166(549, 21), s(549.6), 303), U-6, U+5); st(g, (552, 213, s(552), 294), U+5, U+6.4); st(g, (548, 200, s(548), 208), U-6, U+8); st(g, (548, 292, s(548), 309), U+4, U+9)
    x0 = 324; dwars_78(g, x0, s(x0), omtreklijn([(U-8, 294), (U+7, 294), (U+7, 296), (U+4, 298), (U+4, 306), (U-8, 306)]), HOUT, 1); tongen_166(g, 339.6, s(339.6), 306.3, 320.4, 31, U-1, U+1.4); [st(g, (x-7.4, 308.4, x+7.4, 325), -5, U) for x in (331.5, s(331.5))]; [st(g, (x-7.6, y0, x+7.6, y1), U, U+2.4) for x in (331.5, s(331.5)) for y0, y1 in ((308.4, 314), (320, 325))]
    # het dak: beschot met leien, sparren in het overstek, een nokplank en de windveer met zijn lijsten
    P = [(226, -40, f_166(226, 1)), (226, U+6, f_166(226, 1)), (c, U+6, f_166(c, 1)), (c, -40, f_166(c, 1))]; dakvlak_12(g, P, 2.4, HOUT, (17, 16, 'recht')); dakvlak_12(g, [(s(x), u, y) for x, u, y in P][::-1], 2.4, HOUT, (17, 16, 'recht')); stang_78(g, (c, -40, f_166(c, -2.4)), (c, U+10, f_166(c, -2.4)), 2.4, LOOD)

    def schild():
        L = lambda a, b, o0, o1: [(a, f_166(a, o0)), (b, f_166(b, o0)), (b, f_166(b, o1)), (a, f_166(a, o1))]
        for u in (0, 16, 32): st(g, L(250, c, 3, 13), u, u+7)
        for o0, o1, a, e in ((.6, 4, U+6, U+11), (4.4, 7, U+6, U+9), (7.4, 17, U+6, U+10.6), (17.4, 20.6, U+3, U+8)): st(g, L(232 if o1 < 17.1 else 246, c, o0, o1), a, e)
        for i in range(12): x = 247+i*26.6; x < 548 and st(g, [(x, f_166(x, .4)), (x, f_166(x, -5)), (x+3, f_166(x, -9)), (x+7, f_166(x, -8)), (x+26, f_166(x+26, -3)), (x+26, f_166(x+26, .4))], U+4, U+8.4)         # de getrapte rand van de dekking
        st(g, omtreklijn([(233, 330), (252, 322), (245, 338), (236, 343), [(234, 348), (229, 344)], [(226, 341), (223, 334), (226, 328)]]), U+3, U+9); g.krul(230, 333, 7.6, U+9, 2, 1, 60, HOUT, 1.5, .26); g.krul(220, 319, 4.8, U+5, 2, -1, 300, HOUT, 1.3, .3); bloemblad(g, 226, 328, 13, 7, -34, 3, U+5, .6, HOUT); bloemblad(g, 236, 327, 11, 7, 30, 3, U+5, .6, HOUT)
    beide(g, c, schild); st(g, omtreklijn([(c-20, f_166(c-20, 1)), [(c-20, 184), (c-17, 176), (c-13, 170)], (c-13, 160), [(c-17, 152), (c-15, 143), (c-8, 136), (c, 133), (c+8, 136), (c+15, 143), (c+17, 152)], (c+13, 160), (c+13, 170), [(c+17, 176), (c+20, 184)], (c+20, f_166(c-20, 1)), (c, 184)]), U+5, U+9)
    for d in range(-84, 85, 21): bloemblad(g, c, 166, 29-abs(d)*.06, 6.4, d, 3, U+9, .4, HOUT, .7)
    bol(g, c, 167, 5, 5, hoog=4, uit=U+9, mat=HOUT); [g.krul(c+k*15, 179, 5.4, U+9, 2, k, 90, HOUT, 1.3, .26) for k in (-1, 1)]


# ---- figuur 2: het overdekte bordes ----
def fig_2(g):
    """Het bordes voor de hoofdingang: vier stijlen voor, een zijvak naar de muur, een vlak dak met pinakels en een stenen voet."""
    c, D = 558.5, 104.; s = lambda x: 2*c-x; X = (405, 457, s(457), s(405)); g.baksteen((372, 930, 792, 1332), 66, 17, gaten=[(497, 1034, 621, 1284)], uit=0, diep=16, voeg=.8, mat=WIT, buiten=Polygon([(372, 930), (762, 930), (792, 962), (792, 1332), (372, 1332)]))
    deur_166(g, (497.4, 1034.4, 620.6, 1283.6), -4, 2, .36); [rand_78(g, box(490, 1027, 628, 1284), 6, 0, 3, WIT)]
    U = D-8.
    for x in X:
        L = [('v', 5.6, 957, 1064), ('v', 7, 1064.3, 1066.6), ('v', 9, 1067, 1071), ('r', [(8, 1071.3), (7.6, 1074), [(6, 1077), (4.8, 1081)], (4.8, 1084), (3.6, 1085), (3.4, 1100), (4.6, 1172), (5.4, 1174), ('t', 1174, 1178, 6), (4.4, 1179), ('t', 1180, 1184, 6), (5.4, 1186.8)]), ('v', 5.6, 1187, 1266.6)]
        stijl_166(g, x, U, L); gedraaid(g, x, U, [(1.6, 883), (2.4, 886), (3.2, 919), (4, 921), ('t', 922, 927, 5), (3.6, 929), ('t', 930, 934, 10.6), (4, 936), ('t', 937, 942, 5), (3.4, 943), (5.4, 947), (6, 954)], mat=HOUT)
    for x in (X[0], X[3]): stijl_166(g, x, 5.7, L)
    w = lambda y0, y1, n, x0, x1, a, e: planken_166(g, x0, x1, y0, y1, n, a, e, 'vaas')

    def veld(a, b, n, sterren, u, bocht=0):
        """Een vak tussen twee stijlen: fries met sterren, regel, tongen of een boogje eronder, en de leuning."""
        q = box(a, 962, b, 1012.6); S_ = [Point(x, 994.6).buffer(10.6, 14) for x in sterren]; tus = [(x+y)/2 for x, y in zip(sterren, sterren[1:])]; hart = [unary_union([Point(x-2.8, 1003).buffer(3.2, 6), Point(x+2.8, 1003).buffer(3.2, 6), Polygon([(x-5.4, 1004.6), (x+5.4, 1004.6), (x, 1010.6)])]).difference(Point(x, 1004.6).buffer(1.1, 4)) for x in tus]
        gat = unary_union(S_+hart+[Point(x, y).buffer(1.9, 6) for x in tus for y in (994.6, 982)]+[bus_166(x, 975, 3) for x in (*sterren, *tus)]); st(g, q, u-1.6, u+1.2, HOUT, delen(gat)); rand_78(g, q, 2, u+1.2, 1.2)
        for x in sterren: st(g, Polygon([(x+r*math.sin(i*math.pi/8), 994.6-r*math.cos(i*math.pi/8)) for i in range(16) for r in ((8 if i % 2 == 0 else 3.6),)]).difference(Point(x, 994.6).buffer(1.6, 6)), u-.8, u+.6); [st(g, LineString([(x+7*math.sin(k), 994.6-7*math.cos(k)), (x+11*math.sin(k), 994.6-11*math.cos(k))]).buffer(.5), u-.8, u+.2) for k in (0, math.pi/2, math.pi, 3*math.pi/2)]; st(g, Point(x, 994.6).buffer(12, 14).difference(Point(x, 994.6).buffer(10.8, 14)), u+1.2, u+2.2)
        regel_166(g, a, b, 1013.6, 1025, u-3.6, u+3.4, 2)
        if bocht:
            st(g, omtreklijn([(a, 1025.3), (b, 1025.3), (b, 1027), [(b-24, 1026.6), (b-34, 1023.9), (b-60, 1025), (c+30, 1027.6), (c, 1026), (c-30, 1027.6), (a+60, 1025), (a+34, 1023.9), (a+24, 1026.6)], (a, 1027)]).__class__([(a, 1025.3), (b, 1025.3), (b, 1027.4), (a, 1027.4)]), u-1.6, u+1.6)
            for k, x in ((1, a), (-1, b)): st(g, Polygon(omtreklijn([(x, 1027.7), (x+38*k, 1027.7), [(x+34*k, 1031), (x+30*k, 1036), (x+24*k, 1039)], [(x+18*k, 1040), (x+14*k, 1043)], (x+12*k, 1054), (x+8*k, 1058), (x+4*k, 1054), (x+3*k, 1046), (x, 1046)])).difference(unary_union([ruit_166(x+8*k, 1036, 2.2), ruit_166(x+8*k, 1047, 1.6, 2)])), u-1.4, u+1.4); g.krul(x+20*k, 1035, 4, u+1.4, 1, k, 90, HOUT, 1.3, .28)
        else:
            m = (a+b)/2; tong = lambda x: Polygon([(x-7, 1025.3), (x+7, 1025.3), (x+7, 1043), (x+4.4, 1047), (x+5.6, 1052), (x, 1060), (x-5.6, 1052), (x-4.4, 1047), (x-7, 1043)]).difference(unary_union([ruit_166(x, 1037, 2.6), ruit_166(x, 1050, 1.6, 2)]))
            [st(g, tong(x), u-1.4, u+1.4) for x in (a+7, b-7)]; st(g, omtreklijn([(m-9, 1025.3), (m+9, 1025.3), [(m+7, 1029), (m, 1031), (m-7, 1029)]]), u-1.4, u+1.4)
        regel_166(g, a, b, 1197.6, 1206.6, u-3.6, u+4); planken_166(g, a+.3, b-.3, 1211, 1266.6, n, u-1.2, u+1.4, 'vaas')
    veld(X[0]+5.6, X[1]-5.6, 3, [431], U); veld(X[2]+5.6, X[3]-5.6, 3, [s(431)], U); veld(X[1]+5.6, X[2]-5.6, 14, [485+i*36.75 for i in range(5)], U, 1)
    for k, x in ((-1, X[0]), (1, X[3])): zijwand_78(g, x-k*U, U-5.7, k, lambda: veld(0, U-17, 6, [(U-17)*(i+.5)/2 for i in range(2)], U))           # de zijkanten, van de hoekstijl naar de muur
    b0, b1 = 397., s(397); st(g, (b0, 1267, b1, 1281), 0, D-1); st(g, (b0-3, 1281.3, b1+3, 1287.4), 0, D+3); g.blokken((b0+1, 1287.7, b1-1, 1332), [1287.7, 1313.6, 1332], 72, uit=D-3, diep=-D+15, voeg=1.2); [g.blokken((b0+1, 1287.7, b1-1, 1332), [1287.7, 1313.6, 1332], 72, uit=0, diep=0) for k in ()]
    for x in (b0+1, b1-13): st(g, (x, 1287.7, x+12, 1332), 0, D-15.4, N)
    [st(g, (b0+2+i*13.1, 1265.6, b0+14.6+i*13.1, 1267), 0, D-4) for i in range(24)]
    # het vlakke dak: lood op beschot, sparren met gezwaaide koppen
    r0, r1 = 341., 776.; V = [(r0, 0), (r0, D+62), (r1, D+62), (r1, 0)]; om_uit(g, V, [(0, 952.6), (0, 957), (-3, 958.4)], HOUT, 1); om_uit(g, V, [(.6, 951.4), (.6, 952.4)], LOOD, 1)
    p, q = 463., 655.; h = 62.; Z = [(r0, 0, 951.4), (r0, D+62, 951.4), (r1, D+62, 951.4), (r1, 0, 951.4)]; dakvlak_12(g, [Z[1], Z[2], (q, h, 944.6), (p, h, 944.6)], 1.4, LOOD); dakvlak_12(g, [Z[0], Z[1], (p, h, 944.6), (p, 0, 944.6)], 1.4, LOOD); dakvlak_12(g, [(q, 0, 944.6), (q, h, 944.6), Z[2], Z[3]], 1.4, LOOD); st(g, (p, 943.2, q, 944.6), 0, h, LOOD)
    kop = omtreklijn([(0, 958.6), (62, 958.6), (62, 962), [(59, 961), (56, 962.6), (54, 965)], [(44, 964), (30, 968), (12, 971)], (0, 971)])
    for x in (*X, 508, c, s(508)): zijwand_78(g, x+4, D+58, 1, lambda: st(g, [(58-a+0., y) for a, y in kop]+[(150, 971), (150, 958.6)], -8, 0))
    for k, x in ((-1, X[0]), (1, X[3])):
        for u in (22, 60, U-4): st(g, [(x+k*(a+2), y) for a, y in kop], u, u+8)


# ---- figuur 3: twee balkons boven elkaar ----
def fig_3(g):
    """Het onderste balkon met vier vakken en het bovenste met twee, onder een topgevel; het bovenste steekt weer voor het onderste uit."""
    c, U, W = 201., 58., 96.; f = lambda x, o=0.: 920+(c-x)*1.0+o; s = lambda x: 2*c-x; X = [c-160.4+i*80.2 for i in range(5)]
    muur = Polygon([(34, 1432), (34, f(66, 16)), (66, f(66, 16)), (c, f(c, 16)), (s(66), f(66, 16)), (s(34), f(66, 16)), (s(34), 1432)]); P = lambda x: (x-20, 1381, x+20, 1432.2); R = lambda x: (x-31, 1192, x+31, 1304); Q = lambda x: (x-35, 1000, x+35, 1112); M = [(a+b)/2 for a, b in zip(X, X[1:])]
    g.baksteen((34, 920, s(34), 1432), 94, 14, gaten=[P(M[1]), P(M[2]), *[R(m) for m in M], Q(M[1]), Q(M[2])], uit=0, diep=14, voeg=.8, mat=WIT, buiten=muur)
    for m in M:
        x0, y0, x1, y1 = R(m); deur_166(g, (x0+.4, y0+.4, x1-.4, y1-.4), -3, 1, 0)
        for a, b in ((x0+5.4, m-2.6), (m+2.6, x1-5.4)): V = box(a, y0+5.4, b, y1-3.4); st(g, unary_union([LineString([(m+k, y0-200), (m+k+400*t, y0+200)]).buffer(.5) for k in range(-300, 320, 11) for t in (1, -1)]).intersection(V), -7, -6.2, LOOD)
    for m in M[1:3]:
        x0, y0, x1, y1 = Q(m); v = box(x0+.4, y0+.4, x1-.4, y1-.4); st(g, v, -8, -2, HOUT, [bus_166(x0+11.7+(i+(j % 2)*.5)*15.6, y0+11+j*15.4, 6.6) for j in range(4) for i in range(4-j % 2)]); st(g, v.buffer(-3), -9.4, -8.6, GLAS); rand_78(g, v, 3, -2, 2.4); rand_78(g, box(x0+4, 1068, x1-4, 1110), 3, -2, 1.6); x0, y0, x1, y1 = P(m); deur_166(g, (x0+.4, y0+.4, x1-.4, y1-.4), -3, 1, .5); rand_78(g, box(x0-6, y0-6, x1+6, 1432), 5, 0, 2, WIT)
    # het onderste balkon
    st(g, (X[0]-8, 1344.4, X[4]+8, 1352), 0, U+9); st(g, (X[0]-6, 1352.3, X[4]+6, 1359.6), U-2, U+6); [st(g, (X[0]-6+k*(X[4]-X[0]+4), 1352.3, X[0]-2+k*(X[4]-X[0]+4), 1359.6), 0, U-2) for k in (0, 1)]; [st(g, (x-4, 1352.3, x+4, 1358), 0, U-2) for x in np.arange(X[0]+13.4, X[4], 13.37)]
    for x in X:
        stijl_166(g, x, U, [('v', 4.6, 1146, 1223.6), ('v', 6, 1224, 1226), ('v', 7, 1226.3, 1231), ('r', [(6, 1231.3), (4.6, 1235), (2.8, 1238), ('t', 1242, 1246, 3.8), (2.6, 1247), (3.2, 1260), ('t', 1261, 1264, 4), (2.6, 1265), (3.4, 1281), ('t', 1282, 1285, 4), (3, 1287), [(3.4, 1290), (5.4, 1294), (6, 1297.6)]]), ('v', 5.4, 1298, 1344)]); stijl_166(g, x, U, [('v', 6.4, 1352.3, 1362), ('r', [(5.6, 1362.3), (4, 1366), ('t', 1368, 1372, 4.6), (3.2, 1374), ('t', 1384, 1389, 4.2), (3, 1391), ('t', 1404, 1408, 4.4), (3, 1410), ('t', 1418, 1422, 4.4), (3.4, 1424), (5, 1427.6)]), ('v', 6, 1428, 1440), ('r', [(6.6, 1440.3), (6.6, 1442), [(5, 1445), (2, 1449), (.4, 1450.6)]])])
        zijwand_78(g, x+4, U-6, 1, lambda: st(g, Polygon(omtreklijn([(0, 1359.9), (U-6, 1359.9), (U-6, 1432), (U-12, 1430), [(U-14, 1410), (U-24, 1384), (6, 1370)], (0, 1368)])).difference(Point(U-20, 1376).buffer(5, 8)), -8, 0))                        # het karbeel naar de muur
    st(g, (X[0]-6, 1136, X[4]+6, 1145.6), U-5, U+5)

    def vak(a, b, u):
        kruis_163(g, a, 1142, b, 1213, 7, u-2.4, u+2.4); m = (a+b)/2; v = box(a, 1146, b, 1200)
        for k, x in ((1, a), (-1, b)): st(g, Polygon([(x, 1150), (x, 1206), (x+27*k, 1178)]).difference(unary_union([Point(x+7.4*k, 1173).buffer(4.6, 7), Point(x+7.4*k, 1181).buffer(4.6, 7), ruit_166(x+15*k, 1177.6, 5)])), u-1.4, u+.8); g.krul(x+7*k, 1177, 6, u+.8, 1, k, 90, HOUT, 1.2, .22)
        st(g, Polygon([(m-26, 1146), (m+26, 1146), (m, 1172)]).difference(bus_166(m, 1154, 8)), u-1.4, u+.8)
        regel_166(g, a, b, 1299.6, 1305.4, u-3, u+3.4, 1.4); planken_166(g, a+.2, b-.2, 1307.6, 1344, max(3, round((b-a)/10)), u-1, u+1.2, 'peer')
    for a, b in zip(X, X[1:]): vak(a+5.4, b-5.4, U)
    for k, x in ((-1, X[0]), (1, X[4])): zijwand_78(g, x-k*U, U-5.4, k, lambda: vak(0, U-5.8, U))
    # het afdak van het onderste balkon, links en rechts van het bovenste
    for k in (-1, 1):
        x0, x1 = sorted((c+k*170, c+k*86)); dakvlak_12(g, [(x0, U+14, 1138), (x1, U+14, 1138), (x1, 0, 1098), (x0, 0, 1098)], 2.2, HOUT, (9, 9, 'recht')); st(g, (x0+3, 1133, x1, 1138), U-5, U+8); st(g, (x0, 1134, x1, 1140), U+11, U+15, LOOD); [zijwand_78(g, x, U+8, 1, lambda: st(g, [(0, 1137), (0, 1141), (U+8, 1105), (U+8, 1101)], -5, 0)) for x in np.arange(x0+9, x1, 18)]
    # het bovenste balkon
    Y = [c-81.4, c, c+81.4]; st(g, (Y[0]-7, 1112.6, Y[2]+7, 1120), 0, W+7); st(g, (Y[0]-5, 1120.3, Y[2]+5, 1127), W-4, W+4); [st(g, (x-4.4, 1120.3, x+4.4, 1136), 0, W+9) for x in (*Y, (Y[0]+c)/2, (Y[2]+c)/2)]; [st(g, (x-5.6, 1112.2, x+5.6, 1119.6), W+7, W+10) for x in Y]
    for x in Y: top = f(x, 14) if x != c else 906; stijl_166(g, x, W, [('v', 4.6, top if x < c else (f(s(x), 14) if x > c else 906), 1026), ('v', 3, 1026.3, 1062.6), ('v', 4.2, 1063, 1112.4)])
    L = [(66, 1), (s(66), -1)]

    def boven(a, b, u, zij=0):
        regel_166(g, a, b, 1068, 1074.4, u-3, u+3.4, 1.4); planken_166(g, a+.2, b-.2, 1077, 1112.4, max(3, round((b-a)/13)), u-1, u+1.2, 'peer')
        if zij: regel_166(g, a, b, 1006, 1012, u-3, u+3); n = 3; [st(g, Point(a+(b-a)*(i+.5)/n, 1012).buffer((b-a)/n/2-1, 8).intersection(box(a, 1012.3, b, 1040)), u-1, u+1) for i in range(n)]
    for a, b in ((Y[0]+4.2, c-4.2), (c+4.2, Y[2]-4.2)): boven(a, b, W)
    for k, x in ((-1, Y[0]), (1, Y[2])): zijwand_78(g, x-k*W, W-4.4, k, lambda: boven(0, W-4.8, W, 1))
    beide(g, c, lambda: spant_166(g, c, f, W)); st(g, (c-8, 890, c+8, 922), W-8, W+8); [st(g, (c-w, y0, c+w, y1), W-w, W+w) for w, y0, y1 in ((11, 885.6, 889.7), (9.4, 903, 905))]; rand_78(g, box(c-7.4, 891, c+7.4, 902), 1.4, W+8, 1); gedraaid(g, c, W, [(.4, 843), (1.4, 850), (2.8, 862), (3, 866), ('t', 867, 870, 4), (2.6, 871), ('t', 872, 881, 6.4), (3, 882), (4.4, 884), (5, 885.4)], mat=HOUT)
    E = [(70, -30, f(70)), (70, W+8, f(70)), (c, W+8, f(c)), (c, -30, f(c))]; dakvlak_12(g, E, 2.2, HOUT, (10, 10, 'recht')); dakvlak_12(g, [(s(x), u, y) for x, u, y in E][::-1], 2.2, HOUT, (10, 10, 'recht')); stang_78(g, (c, -30, f(c, -2)), (c, W-9, f(c, -2)), 2, LOOD); st(g, [(c, f(c, 5)), (c+5, f(c, 9)), (c+5, f(c, 22)), (c-5, f(c, 22)), (c-5, f(c, 9))], 0, W-5)


def spant_166(g, c, f, W):
    """De linkerhelft van het open spant: windveer, schoren, drie uitgezaagde vullingen en de geschulpte boogjes."""
    P = lambda a, b, o0, o1: [(a, f(a, o0)), (b, f(b, o0)), (b, f(b, o1)), (a, f(a, o1))]
    for o0, o1, a, e in ((1, 5, W+6, W+12), (5.4, 9, W+6, W+9), (9.4, 21, W+4, W+10.6), (21.4, 25, W+4, W+8)): st(g, P(70, c, o0, o1), a, e)
    for u in (18, 58): st(g, P(76, c, 3, 11), u, u+7)
    vak = Polygon([(c-77, f(c-77, 6)), (c-4.6, f(c-4.6, 6)), (c-4.6, 1100), (c-77, 1100)]); lat_166(g, (c-44, 960), (c+6, 1010), 8, W-3, W+2, vak); lat_166(g, (c-34, 974), (c-86, 1026), 7, W-3, W+1, vak); lat_166(g, (c-44, 974), (c+8, 1026), 7, W-3.6, W+1.4, vak); st(g, (c-42.4, 966, c-37.6, 994), W-3, W+3.4); gedraaid(g, c-40, W, [(2.6, 994.3), ('t', 995, 999, 3.4), (1.4, 1001), (2.4, 1004), (.6, 1010)], mat=HOUT)
    d = Polygon([(c-4.8, f(c, 26)), (c-4.8, 1000), (c-32, 973), (c-32, f(c-32, 26))]).buffer(-.4); st(g, d, W-1.6, W+.8, HOUT, delen(bus_166(c-17, 963, 10).union(Point(c-10, 947).buffer(2.4, 6)).union(Point(c-9.6, 982).buffer(2.2, 6)))); st(g, Point(c-17, 963).buffer(12.4, 14).difference(Point(c-17, 963).buffer(10.6, 14)), W+.8, W+2)
    for x, k in ((c-57, 1), (c-24, -1)): q = Polygon([(c-41, 976), (c-41, 986), (c-41-34*k, 1020), (c-41-34*k, 1006)]) if k > 0 else Polygon([(c-39, 978), (c-39, 986), (c-8, 1016), (c-8, 1006)]); st(g, q, W-1.2, W+.4); g.krul(x, 993, 5, W+.4, 1, k, 90, HOUT, 1.3, .22)
    for l, k in ((LineString([(c-42, 989), (c-77, 1024)]), 1), (LineString([(c-38, 989), (c-5, 1022)]), -1)):                        # de geschulpte onderkant van de twee boogjes
        st(g, unary_union([l.buffer(3.4, cap_style=2)]+[schuif(l.interpolate((i+.5)/5, normalized=True), 1.6*k, 1.6).buffer(4.6, 7) for i in range(5)]).intersection(box(c-77.2, 980, c-4.8, 1040)), W-1, W+.2)
    q = Polygon([(c-86, f(c-86, 27)), (c-86, f(c-86, 44)), (c-124, f(c-124, 40)), (c-124, f(c-124, 27))]); st(g, q, W-2, W+1.4, HOUT, [bus_166(c-98, f(c-98, 35), 4), bus_166(c-112, f(c-112, 33), 3)]); lat_166(g, (c-86, 1078), (c-128, 1116), 7, W-2, W+2, box(c-126, 1060, c-86, 1112)); lat_166(g, (c-100, 1092), (c-84, 1108), 6, W-2.6, W+1.6, box(c-104, 1060, c-86, 1112))


# ---- figuur 3a: een stijl van het onderste balkon, met leuning en vloerrand ----
def fig_3a(g):
    c = 182.6; Q = [(4.8, 183), (4.8, 196), ('t', 197, 204, 6.4), (4.4, 206), (4.4, 252), ('t', 254, 261, 6.4), (4.4, 262), ('t', 264, 272, 7.8), (4.6, 273), ('t', 274, 280, 6.2), (4.8, 281), (4.8, 332), ('t', 333, 338, 5.8), ('t', 339, 346, 7.2), (4.8, 347), (4.8, 353), ('t', 354, 360, 6.4), (5.2, 361), (5.2, 388)]
    [gedraaid(g, c+a*11.6, b*11.6, Q, mat=HOUT) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]; st(g, (c-10, 183, c+10, 388), -10, 10)
    st(g, (160, 130, 203, 153), -21, 21); rand_78(g, Polygon([(163, 130), (202, 130), (202, 150), (190, 150), (182.6, 140), (175, 150), (163, 150)]), 2.4, 21, 1.4); st(g, (158.6, 153.3, 204.4, 161), -23, 23); st(g, ruit_166(182, 153, 8), 23, 24.6); st(g, omtreklijn([(160, 161.3), (203, 161.3), (203, 175), [(201, 180), (196, 182.6)], [(169, 182.6), (164, 180)], (160, 175)]), -21, 21)
    for x in (170, 194): [bloemblad(g, x, 176, 12, 6.4, d, 2, 21, .7, HOUT) for d in (-24, 24)]; bol(g, x, 177, 1.6, 2.4, hoog=1.6, uit=21, mat=HOUT)
    st(g, (178.6, 164, 186.6, 167), 21, 22.4); st(g, ruit_166(182.6, 171, 3.6), 21, 23); st(g, omtreklijn([(180, 176), (185, 176), [(186.6, 178), (185, 180), (180, 180), (178.6, 178)]]), 21, 22.6); [st(g, (c+a*11.6-2.6, 186, c+a*11.6+2.6, 195), 16.4, 17.6) for a in (-1, 0, 1)]
    dwars_78(g, 163, 204.4, [(388.3, -16), (388.3, 16), (404, 21), (404, -21)]); st(g, (163, 404.3, 204.4, 583), -21, 21); rand_78(g, box(163, 404.3, 204.4, 583), 2.6, 21, 1); [st(g, (x-2.4, 388.4, x+2.4, 397), 15, 18.6) for x in (171, 196)]
    A, E = 78., 254.6

    def helft(a, b):
        dwars_78(g, a, b, omtreklijn([(-9, 414), (10, 414), (11, 423), [(13, 424), (13, 427)], (10, 428), (10, 431), (8, 431.4), (8, 437), (11, 438), (11, 441), (-9, 441)]), HOUT, 1); [st(g, (x, 431.8, x+5, 436.8), 8, 9.8) for x in np.arange(a+2, b-5, 11.6)]
        st(g, zaag_166(a, b), -3, 3);
    helft(A, 162.7); helft(204.7, E); dwars_78(g, A, E, omtreklijn([(-22, 583.2), (22, 583.2), (22, 586), [(24.6, 588), (24.6, 590)], (21, 591), (21, 600.6), (24.6, 601), (24.6, 603), (-22, 603)]), HOUT, 1); [st(g, (x, 592, x+3.2, 600), 21, 23.4) for x in np.arange(A+1.6, E-4, 6)]
    st(g, (A, 603.3, E+3, 608), -22, 22); [st(g, (a, 608.3, b, 614), -13, 13) for a, b in ((A, 134), (232, E+3))]; st(g, (163, 608.3, 204.4, 638), -21, 21); st(g, (A, 638.3, E+10, 641), -22, 14)
    for k in (-1, 1):
        X = lambda a: 183.6+k*a; st(g, omtreklijn([(X(21.4), 608.3), (X(50), 608.3), (X(50), 613), [(X(40), 614), (X(30), 621), (X(24), 638)], (X(21.4), 638)]), -8, 8); g.krul(X(46), 626, 11.6, -8, 16, -k, 90, HOUT, 1.6, .2); st(g, Point(X(46), 626).buffer(11.4, 16), -6, 5)
    # onder de vloer: de hangende stijl met kolonnetten om een getordeerde kern
    for x0 in (-1, 1):
        for i in range(3): [gedraaid(g, c+1+x0*(12+i*3.8), u, [(1.5, 641.3), (1.5, 647), ('t', 648, 654, 2.2), (1.6, 655), (1.6, 685)], mat=HOUT) for u in (-15, 15)]
    st(g, (163, 641.3, 204.4, 648), -19, 19); st(g, [(166, 648.3), (201, 648.3), (193.4, 660), (174, 660)], -14, 14); gedraaid(g, c+1, 0, [(8.4, 660), (8.4, 686)], mat=HOUT); [stang_78(g, (c+1+9*math.cos(t+k*.5), 9*math.sin(t+k*.5), 661+k*4), (c+1+9*math.cos(t+(k+1)*.5), 9*math.sin(t+(k+1)*.5), 665+k*4), 2, HOUT) for t in np.arange(0, 6.2, 1.047) for k in range(6)]
    st(g, (163, 686.3, 204.4, 695), -20, 20); gedraaid(g, c+1, 0, [(17, 695.3), [(16, 700), (12.4, 704)]], mat=HOUT); st(g, (173, 704, 194, 760), -10, 10); [st(g, (x-3, 695.3, x+3, 760), a, a+6) for x in (166.4, 200.8) for a in (-20, 14)]; [st(g, (172, y, 195, y+2), -11.4, 11.4) for y in (717, 738, 744.6)]


def zaag_166(a, b):
    """De uitgezaagde planken van de leuning in ware vorm: sterren, sleutelgaten en vliegervormige openingen op de naden."""
    G = []
    for x in (93, 139, 227): G += [Polygon([(x, 470), (x+8.6, 485), (x, 546), (x-8.6, 485)]), Point(x, 581).buffer(10, 12).intersection(box(x-12, 560, x+12, 580)), *[Polygon([(x+k*3, 441.6), (x+k*8, 441.6), (x+k*4.6, 454)]) for k in (-1, 1)], box(x-.4, 441, x+.4, 471), box(x-.4, 545, x+.4, 572)]
    for x in (116, 162.6, 204.8): G += [Polygon([(x+r*math.sin(i*math.pi/6), 463.6-r*math.cos(i*math.pi/6)) for i in range(12) for r in ((13 if i % 2 == 0 else 7),)]).buffer(-1.2), Polygon([(x-1, 477), (x+1, 477), (x+8, 533), (x-8, 533)]).difference(unary_union([Point(x+k*9, 538).buffer(5.4, 8) for k in (-1, 1)])), Polygon(omtreklijn([(x-4, 532), (x+4, 532), (x+3.6, 543), [(x+7.6, 545), (x+7, 551), (x, 556)], [(x-7, 551), (x-7.6, 545), (x-3.6, 543)]])), Point(x, 569).buffer(4.4, 8), box(x-.4, 555, x+.4, 582)]
    return box(a, 441.2, b, 582.8).difference(unary_union(G))


# ---- figuur 4: de open loggia over twee verdiepingen ----
def fig_4(g):
    c, D = 984., 66.; X = (871, 924, 1044); R = 1056; WIT_ = WIT; g.baksteen((826, 958, R, 1358), 58, 15, gaten=[(950, 1008, 1018, 1086), (946, 1186, 1022, 1304)], uit=0, diep=14, voeg=.8, mat=WIT_); deur_166(g, (950.4, 1008.4, 1017.6, 1086), -3, 3, .2); deur_166(g, (946.4, 1186.4, 1021.6, 1304), -3, 3, .2); [rand_78(g, box(a, b, d, e), 4, 0, 2.4) for a, b, d, e in ((946, 1004, 1022, 1086), (942, 1182, 1026, 1304))]
    # de vloeren, de gordingen en de vakken
    st(g, (866, 1357.4, R, 1363), 0, D+9); st(g, (866, 1146, R, 1155), D-6, D+5); st(g, (866, 1134, R, 1145.7), D-3, D+1); st(g, (862, 1125, R, 1133.6), 0, D+6); [(st(g, (x-4, 1134, x+4, 1144), D+1, D+7), piramide(g, (x-4, 1134, x+4, 1144), D+7, 4, HOUT)) for x in (858, 902, 934, 966, 1000, 1034)]; [st(g, (x-4, 1134, x+4, 1144), 0, D-3) for x in (902, 934, 966, 1000, 1034)]
    [g.krul(x, 1140, 4, D+1, 1, k, 90, HOUT, 1.2, .24) for x, k in ((882, 1), (892, -1), (912, 1), (944, 1), (956, -1), (976, 1), (990, -1), (1010, 1), (1024, -1))]
    V = [(860, 940), (860, D+4), (R, D+4)]
    for x in X:
        stijl_166(g, x, D, [('v', 5.4, 962, 1043), ('v', 6.6, 1043.3, 1047), ('v', 5.4, 1047.3, 1050), ('r', [(5, 1050.3), (3.6, 1054), (3.2, 1056), (3.2, 1074), (3.8, 1077), (5.2, 1081.6)]), ('v', 5.4, 1082, 1124.6), ('v', 5.4, 1155.4, 1222), ('v', 6.8, 1222.3, 1226), ('r', [(5.4, 1226.3), ('t', 1229, 1233, 4.6), (3.2, 1234), (3.2, 1286), (3.6, 1290), (5.4, 1296), (6, 1298.6)]), ('v', 6.2, 1299, 1357)])
        rand_78(g, box(x-4.4, 1084, x+4.4, 1123), 1.6, D+5.4, 1); rand_78(g, box(x-4.4, 1158, x+4.4, 1220), 1.6, D+5.4, 1); rand_78(g, box(x-5.2, 1301, x+5.2, 1355), 1.8, D+6.2, 1); st(g, (x-5.4, 1124.9, x+5.4, 1155.1), D-5.4, D+6.6)

    def leuning(a, b, u, n1, n2):
        regel_166(g, a, b, 1085.6, 1090.6, u-3, u+3.4, 1.4); planken_166(g, a+.2, b-.2, 1092, 1124.6, n1, u-1, u+1.2, 'vaas'); regel_166(g, a, b, 1303.6, 1309.4, u-3, u+3.4, 1.4); planken_166(g, a+.2, b-.2, 1312, 1346, n2, u-1, u+1.2, 'peer'); regel_166(g, a, b, 1346.4, 1357, u-3.4, u+3.6, 1.4)
    leuning(X[0]+6.2, X[1]-6.2, D, 4, 4); leuning(X[1]+6.2, X[2]-6.2, D, 9, 10); zijwand_78(g, X[0]+D, D-6.4, -1, lambda: leuning(0, D-6.8, D, 5, 5))

    def kap(a, b, u, n):
        """De gevlochten friesstrook onder het dak."""
        q = box(a, 964, b, 1002); L = [LineString([(a+(b-a)*(i-1)/n, 1002), (a+(b-a)*(i+1)/n, 964)]) for i in range(n+1)]+[LineString([(a+(b-a)*(i-1)/n, 964), (a+(b-a)*(i+1)/n, 1002)]) for i in range(n+1)]; st(g, unary_union([l.buffer(2.6, cap_style=2) for l in L]).intersection(q), u-1, u+2); rand_78(g, q, 3, u-1, 3.6); [st(g, bus_166(a+(b-a)*(i+.5)/n, 983, 6), u, u+3) for i in range(n)]
        st(g, (a, 958, b, 963.6), u-5, u+5)
    kap(X[0]+5.4, X[1]-5.4, D, 1); kap(X[1]+5.4, X[2]-5.4, D, 3); zijwand_78(g, X[0]+D, D-5.6, -1, lambda: kap(0, D-6, D, 2))
    for p, q, h in (((880, 1030), (896, 1003), 7), ((915, 1030), (899, 1003), 7), ((930, 1030), (984, 1002), 8), ((1038, 1030), (984, 1002), 8), ((930, 1212), (984, 1157), 9), ((1038, 1212), (984, 1157), 9), ((930, 1156), (953, 1182), 7), ((1038, 1156), (1015, 1182), 7)):
        a, b = (X[0]+5.4, X[1]-5.4) if p[0] < 923 else (X[1]+5.4, X[2]-5.4); lat_166(g, p, q, h, D-3-(q[0] < p[0])*.4, D+2-(q[0] < p[0])*.4, box(a, 1002.4 if p[1] < 1100 else 1155.4, b, 1240))
    a, b = X[0]+5.4, X[1]-5.4; m = (a+b)/2; q = box(a, 1155.4, b, 1196); r = Point(m, 1176).buffer(15.6, 16); st(g, q, D-2, D+.6, HOUT, [r]); rand_78(g, q, 2.4, D+.6, 1.6); st(g, r.difference(Point(m, 1176).buffer(13.6, 16)), D-2, D+2.4); st(g, Point(m, 1176).buffer(13.6, 16).difference(unary_union([Point(m+k*7.4, 1176+l*7.4).buffer(5.4, 8) for k, l in ((1, 0), (-1, 0), (0, 1), (0, -1))]+[box(m-5, 1171, m+5, 1181)])), D-2, D+1); regel_166(g, a, b, 1196.4, 1203, D-3, D+3, 1.4)
    st(g, omtreklijn([(a, 1203.3), (b, 1203.3), (b, 1214), [(b-3, 1210), (b-8, 1207), (m, 1206), (a+8, 1207), (a+3, 1210)], (a, 1214)]), D-1.4, D+1.4)
    for y0, y1, o in ((1212, 1158, 34), (1032, 1004, 30)): lat_166(g, (X[0]-5, y0), (X[0]-o-4, y0-o-(12 if y0 > 1100 else 0)), 8, D-3, D+2, box(X[0]-o-8, 900, X[0]-5.4, 1300))
    lat_166(g, (X[0]-32, 1180), (X[0]-5, 1156), 7, D-3.4, D+1.6, box(830, 1100, X[0]-5.4, 1300)); st(g, (838, 1146, 866, 1155), D-6, D+5)
    # het dak met houten spanen op sparren
    e, k = D+42., .5; P = [(836, e, 953), (R, e, 953), (R, -12, 953-(e+12)*k), (836, -12, 953-(e+12)*k)]; dakvlak_12(g, P, 2.6, HOUT, (9, 13, 'recht', HOUT)); [zijwand_78(g, x+4.4, e-2, 1, lambda: st(g, [(0, 955.6), (0, 961.4), (12, 961.4), (e+8, 961.4-(e-4)*k), (e+8, 954.6-(e+8)*k)], -8.8, 0)) for x in (858, 905, 952, 1000, 1045)]
    # de stenen onderbouw met de getoogde doorgang, en de trap ernaast
    g.blokken((867, 1363.3, R, 1424), [1363.3, 1374, 1388, 1401, 1414, 1424], 32, gaten=[(932, 1374, 1042, 1424)], uit=D+2, diep=14-D, voeg=1.2); n = 13
    for i in range(n): t0, t1 = (i+.03)/n, (i+.97)/n; st(g, [(935+t0*100, 1374.3), (935+t1*100, 1374.3), (957+t1*58, 1391), (957+t0*58, 1391)], 6, D-24, N)
    for x0, x1, y0, y1 in ((932.4, 957, 1391.3, 1406), (932.4, 957, 1406.4, 1424), (1015, 1041.6, 1391.3, 1401), (1015, 1041.6, 1401.4, 1413), (1015, 1041.6, 1413.4, 1424)): st(g, (x0, y0, x1, y1), 6, D-24-(x0+y0) % 1.7, N)
    st(g, (867, 1363.3, 879, 1424), 0, D-14.4, N); st(g, (R-12, 1363.3, R, 1424), 0, D-14.4, N); st(g, (879.4, 1363.3, R-12.4, 1424), -2, 5.6, N); deur_166(g, (957.4, 1391.4, 1014.6, 1424), D-32, 1, .5)
    for i in range(6): st(g, (816, 1358+i*10.6, 866.4, 1358+(i+1)*10.6-.4), 0, 18+i*13, N); st(g, (814.6, 1357+i*10.6, 866.4, 1359.6+i*10.6), 0, 20+i*13, N)


# ---- figuur 4a: de doorsnede over de dubbele loggia ----
def fig_4a(g):
    """De doorsnede over stijl, leuningen en vloeren; het vulwerk staat in het snijvlak, de stijl erachter."""
    D = 78.; sn = lambda v, mat=HOUT, kop=KOPS: (st(g, Polygon(v) if isinstance(v, list) else box(*v), -D, -1, mat), st(g, Polygon(v) if isinstance(v, list) else box(*v), -1.2, 0, kop))
    sn([(826, 160), (976, 99.6), (979, 103.6), (828, 165)]); spar = omtreklijn([(831, 164.4), (984, 102), (1003, 109), (952, 132), (934, 139), (925, 140), (905, 146.4), (903, 152), (893, 155), (887, 152.6), [(882, 160), (868, 164), (848, 167)], (842, 170), (840, 175.4), (831, 175.4)]); [st(g, spar, -a-10, -a) for a in (12, 58)]; dakvlak_12(g, [(826, 0, 159.4), (826, -D, 159.4), (976, -D, 99), (976, 0, 99)], 1.4, HOUT, (16, 13, 'recht', HOUT))
    sn((933, 130, 952, 148)); [st(g, (926, 142.6, 1010, 175.4), -a-12, -a) for a in (10, 56)]; [sn((932.6, y0, 957.6, y1)) for y0, y1 in ((172, 193.4), (537.6, 562))]; [ringen_166(g, x, y, r) for x, y, r in ((946, 183, 8), (945, 550, 10), (945, 256, 7))]
    # het ingezaagde vulwerk in het snijvlak, met zijn regels
    sn((937, 247, 953, 265)); 
    for y0, y1 in ((193.8, 246.6), (265.4, 347)): plank_166(g, 942.6, 948.4, y0, y1, D)
    plank_166(g, 940, 946, 562.4, 690, D)
    # de stijl in zicht achter de snede, van boven naar beneden
    a, b = 26., 50.
    for y0, y1, x0, x1 in ((193.8, 350, 932, 958.4), (350.3, 356, 933.6, 957), (425, 510.6, 932, 957.6), (562.4, 694, 931, 957), (694.3, 699.6, 933, 955.6), (734, 738, 934, 954), (760, 870, 931, 956.6)): st(g, (x0, y0, x1, y1), -b, -a)
    gedraaid(g, 945, -(a+b)/2, [(11.6, 356.3), (10, 358), (8, 364), (8, 404), (9, 411), (12.4, 419), (12.4, 424.6)], mat=HOUT); gedraaid(g, 944.4, -(a+b)/2, [(10, 700), (9.4, 704), (9.4, 733.7)], mat=HOUT); gedraaid(g, 944.4, -(a+b)/2, [(9, 738.3), (9, 750), (11, 755), (12.6, 759.7)], mat=HOUT)
    [st(g, (x, y0+4, x+1.6, y1-4), -a, -a+1.4) for x in (934, 955) for y0, y1 in ((194, 350), (562, 694))]
    for y0, y1, o in ((425, 510.4, 0), (768, 870, -1)):
        sn(omtreklijn([(936+o, y0+3), [(938+o, y0+.6), (944+o, y0), (950+o, y0+.6)], (952+o, y0+3), (951+o, y0+6), (947.6+o, y0+8), (940.4+o, y0+8), (937+o, y0+6)])); plank_166(g, 942+o, 946.6+o, y0+8.4, y1-(0 if o == 0 else 18), D, 3)
    sn([(935, 856), (940, 852.4), (948, 852.4), (948, 861), (940, 861)]); plank_166(g, 941, 945.6, 861.4, 870.4, D, 1)
    sn((933, 511, 996, 516.6)); [st(g, [(926, 517), (1000, 517), (1000, 542), (926, 542), (920.6, 529.6)], -k-12, -k) for k in (10, 56)]; sn((938, 517, 950, 537.2)); sn((889, 871, 1003, 879.4)); sn((896, 879.8, 968, 899), N, N)


def ringen_166(g, x, y, r): [st(g, Point(x, y).buffer(q, 12).difference(Point(x, y).buffer(q-.7, 12)), 0, .4) for q in (r, r*.66, r*.33)]


def plank_166(g, x0, x1, y0, y1, D, n=0):
    """Een uitgezaagde plank in doorsnede: waar de zaag door de openingen gaat ontbreekt het hout."""
    n = n or max(2, round((y1-y0)/20)); h = (y1-y0)/n
    for i in range(n): a, b = y0+i*h, y0+(i+1)*h; st(g, (x0, a+(h*.16 if i else 0), x1, b-(h*.16 if i < n-1 else 0)), -1.2, 0, KOPS); st(g, (x0, a+(h*.16 if i else 0), x1, b-(h*.16 if i < n-1 else 0)), -D, -1)
    [st(g, (x0+.3, y0+i*h-h*.16, x1-.3, y0+i*h+h*.16), -D+k*18-6, -D+k*18) for i in range(1, n) for k in range(1, 4)]


@blad(B_166, 'Loges en balkons', (-30, 12), 1595)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_3a, fig_4, fig_4a): f(g)
