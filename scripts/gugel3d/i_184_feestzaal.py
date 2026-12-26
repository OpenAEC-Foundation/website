"""Gugel, plaat IV.46: feestzaal voor het zangersfeest te Dresden, met de halve dwarsdoorsnede en de helft van de voorgevel.

De maten en de meeste onderdelen komen uit i_183: hier komen de hoektoren, het hoofdportaal met de beeldengroep en de topgevel erbij. In de voorgevel
is x de afstand tot het hart van de zaal en ligt het voorvlak van de hoektoren op 0."""
from i_183_feestzaal import *
from i_20_poorten import beeld_

B_184, OP_184 = '218L', (689.6, 32.5)                                   # de plaats van het hart van de zaal op de plaat
UG, UP = -91., 71.                                                      # het vlak van de topgevel en van het portaal


# ---- De hoektoren ----
def tropee(h, x):
    """Een zegeteken: twee schilden aan gekruiste staven, een wapenschild en loofwerk."""
    for s in (-1, 1): steel(h, golf([(x+s*7, 446), (x+s*1, 466), (x-s*5, 482)]), .7, .7, -.6, 1, HOUT); bk(h, ring_(x+s*5, 452, 3.8, 2.6), .8, -1.6); h.knop(x+s*5, 452, 2.7, [(0, 0), (1, .6), (2, 1)], -.6, GE); steel(h, golf([(x+s*2, 456), (x+s*6.4, 464), (x+s*6, 474)]), 1.3, .5, -.4, 1, DOEK_)
    bk(h, [(x-6, 468), (x-3, 469.4), (x, 468), (x+3, 469.4), (x+6, 468), (x+5, 476), (x, 480.4), (x-5, 476)], 1.4, -1.6, WIT); bk(h, [(x-3, 471.4), (x+3, 471.4), (x+2.4, 475), (x, 477), (x-2.4, 475)], 1.9, 1, GE)
    for i, (a, L) in enumerate(((-64, 8), (-32, 11), (0, 13), (32, 11), (64, 8))): t = math.radians(a); c, z = math.sin(t), math.cos(t); bk(h, golf([(x, 480), (x+c*L*.5-z*1.8, 481+z*L*.5+c*1.8), (x+c*L, 481+z*L), (x+c*L*.5+z*1.8, 481+z*L*.5-c*1.8), (x, 480)]), .4+(i % 2)*.4, -1.6, GR)


def wiel(h, x, y, r=8.4):
    bk(h, ring_(x, y, r, r-1.4), 1.2, -1.2); h.knop(x, y, 1.9, [(0, 0), (.6, .8), (1.4, 1)], .4, HOUT)
    for i in range(12): t = math.pi*i/6; steel(h, [(x+1.6*math.sin(t), y-1.6*math.cos(t)), (x+(r-1.2)*math.sin(t), y-(r-1.2)*math.cos(t))], .4, .9, 0, 1, HOUT)


def krans(h, x, y, r=7.):
    for i in range(16): t = math.pi*i/8; steel(h, [((x+(r-.8)*math.sin(t)), y-(r-.8)*math.cos(t)), (x+(r+.8)*math.sin(t+.34), y-(r+.8)*math.cos(t+.34))], .9, .3, 0, 1, GR)
    bk(h, ring_(x, y, r+.3, r-.5), .4, -1.2, GR)


def grote_gevel(h):
    """Een kant van de onderbouw van de hoektoren, 156 breed, met drie bogen onder en drie spitse openingen boven."""
    C = (-27.8, 0, 27.8)
    for s in (-1, 1):
        x = s*58.6; a, e = x-8.6, x+8.6
        rooster(h, (a, 598.4, e, 638), -1.6, 3.4, .9); paneel_(h, (a, 590, e, 597.6), -1.6); rooster(h, (a, 532.6, e, 577.6), -1.6, 3.4, .9); paneel_(h, (a, 510.6, e, 531.8), -1.6); bk(h, ring_(x, 521, 8.4, 6.6), 1.2, -2); bk(h, ring_(x, 521, 5.6, 4.6), .6, -2); h.knop(x, 521, 3.6, [(0, 0), (1, 1), (2.4, 1.6)], -1, GE)
        paneel_(h, (a, 443, e, 497), -2.6); tropee(h, x); paneel_(h, (a, 499.6, e, 507), .6); h.sier('lelie', 1, (x-5, 417, x+5, 427), -1, 1.4, HOUT)
        for p in (s*46.4, s*70.6): bk(h, (p-1.6, 583.6, p+1.6, 640), -.6, -6); bk(h, (p-1.6, 510.6, p+1.6, 577.6), -.6, -6); bk(h, (p-1.6, 443, p+1.6, 497.6), -.6, -6)
    for c in (-13.9, 13.9):
        for y0, y1 in ((443, 507.8), (510.6, 522), (544, 640)): bk(h, (c-1.9, y0, c+1.9, y1), -.8, -6)
        for y in (460, 492, 571, 628): bk(h, (c-2.7, y, c+2.7, y+2), 0, -5)
    B = [(-41.6, -15.9), (-11.9, 11.9), (15.9, 41.6)]
    for c, (a, e) in zip(C, B):
        c = (a+e)/2; r = (e-a)/2-1.4; o = unary_union([box(c-r, 570, c+r, 641), Point(c, 570).buffer(r, quad_segs=9)]); bk(h, (a, 557.6, e, 640), -2.4, -6, HOUT, [o]); bk(h, ring_(c, 570, r+1, r-.5, 9).intersection(box(a, 540, e, 570)), -1.4, -3); rooster(h, (a+.6, 558, e-.6, 639.8), -6.8, 3.4, .9, .4)
        paneel_(h, (a+.4, 545, e-.4, 557), -2); paneel_(h, (a+.4, 529.6, e-.4, 540), -1.6); kruisband(h, a, e, 511.4, 521.6, 2, 1.5, -1.4, 2)
        d = Polygon([(a+1, 508), (a+1, 459), (c, 445.4), (e-1, 459), (e-1, 508)]); bk(h, (a, 443, e, 508), -3, -6, HOUT, [d]); rooster(h, (a+.6, 443.4, e-.6, 507.6), -6.8, 3.4, .9, .4)
        for s, x in ((1, a), (-1, e)): paal(h, (x, 460.4), (c+s*.6, 444.6), 2, -1.2, -4); h.krul(x+s*4.4, 448.4, 2.6, -3, 1.2, s, 90, HOUT, 1.2)
        paneel_(h, (a+.4, 418.4, e-.4, 427.4), -4)
    for c in (-13.9, 13.9): h.sier('lelie', 1, (c-3.6, 416.4, c+3.6, 427.4), -2, 1.6, HOUT)
    klossen(h, -78, 78, 432, 438.8, 7.8, 3.4, 2.8, -2); klossen(h, -78, 78, 584.4, 587.6, 5.2, 2.2, 1.6, -2)


def hoge_gevel(h):
    """Een kant van de open bovenbouw van de hoektoren, 94 breed."""
    C = (-29.4, 0, 29.4)
    for c in C: paneel_(h, (c-13, 390.6, c+13, 409), -.8); wiel(h, c, 399.8); paneel_(h, (c-13, 239.4, c+13, 258.6), -.8); krans(h, c, 249); [h.knop(c+a*11, 249+b*7.6, 1, [(0, 0), (.5, .8)], -.4, HOUT) for a in (-1, 1) for b in (-1, 1)]
    for c in (-14.7, 14.7): bk(h, (c-1.5, 389.8, c+1.5, 409.8), 0, -5); bk(h, (c-1.5, 238.4, c+1.5, 259.4), 0, -5)
    kruisband(h, -41, 41, 376, 386.4, 8, 1.4, -1, 2, 1.4); klossen(h, -46, 46, 231, 234.4, 6.6, 3, 2.6, -2)
    for i, (a, e) in enumerate(((-41, -17), (-12.4, 12.4), (17, 41))):
        c = (a+e)/2; bk(h, (a, 262.6, e, 289), -1.6, -3.6, HOUT, [[(a, 289.4), (a, 288), (c, 268), (e, 288), (e, 289.4)]]+[Point(c+s*(e-a)*q, y).buffer(r) for s in (-1, 1) for q, y, r in ((.36, 268, 2.6), (.4, 275, 1.7), (.16, 265.4, 1.2))])
        for s, x in ((1, a), (-1, e)): paal(h, (x, 289.4), (c+s*.5, 268.6), 1.8, -.8, -4.2)
        h.balusters(a, e, 5, 225.8, 214, 1, [(0, .6), (1, .6), (1.6, -.2), (4, .8), (7, -.2), (8.4, .9), (10, 1), (11.8, .8)], -3, HOUT)
    for s in (-1, 1): bk(h, (s*46-3.8, 213.4, s*46+3.8, 226), 2.2, -.4, HOUT, [(s*46-2.6, 214.8, s*46+2.6, 224.6)]); kruis_(h, (s*46-2.6, 214.8, s*46+2.6, 224.6), 1, 1.8, 1.6); bk(h, ring_(s*46, 205.4, 4.6, 3.2), 5.6, 3); h.knop(s*46, 205.4, 3, [(0, 0), (1, .6), (2, .8)], 4, GE)


@lru_cache(maxsize=2)
def hoektoren(H):
    """De grote hoektoren: 156 in het vierkant en 35 M. hoog, het voorvlak op uit = 0 en het hart op x = 0."""
    g = Gevel(Bouw(), H); g.b.X = 9e3; c = -78.; d = lambda r, y0, y1, mat=HOUT: bk(g, (-r, y0, r, y1), c+r, c-r, mat)
    for r, y0, y1, m in ((78.6, 653.4, 680, N), (78, 642.8, 653.2, HOUT), (80, 640.2, 642.6, HOUT), (78.6, 588, 590, HOUT), (76.4, 584, 587.8, WIT), (81, 580.6, 583.4, HOUT), (79, 578, 580.4, HOUT), (77.6, 541, 543.8, HOUT), (77.6, 523, 528.8, HOUT), (80.6, 508, 510.4, HOUT), (78.6, 440.2, 442.8, HOUT), (76.4, 431.8, 440, WIT), (81.4, 428.4, 431.6, HOUT), (49.4, 410, 416.2, HOUT), (52, 386.6, 389.6, HOUT), (50.6, 259.8, 262.4, HOUT), (52.8, 234.8, 238.2, HOUT), (45.6, 230.8, 234.6, WIT), (54.6, 226.2, 230.6, HOUT)): d(r, y0, y1, m)
    for r, y0, y1 in ((70, 590.2, 640), (70, 543.8, 577.8), (70, 529, 540.8), (70, 510.6, 522.8), (70, 443, 507.8), (70, 416.4, 428.2), (45, 389.8, 409.8), (45, 238.4, 259.6)): d(r, y0, y1, WIT if r < 50 else NOTEN)
    for a in (-1, 1):
        for e in (-1, 1):
            p = lambda q, r, y0, y1, mat=HOUT, a=a, e=e: bk(g, (a*q-r, y0, a*q+r, y1), c+e*q+r, c+e*q-r, mat)
            for y0, y1 in ((590.2, 640), (510.6, 577.8), (443, 508)): p(75, 3, y0, y1)
            p(74, 3.4, 416.4, 428.2)
            p(46, 3.4, 292, 356); p(46, 4.4, 356.4, 366); p(46, 3.6, 366.2, 386.4); p(46, 5, 288.8, 291.6); p(46, 3.4, 262.6, 288.6); p(46, 3, 389.8, 409.8); p(46, 3, 238.4, 259.6)
            p(46, 3.8, 211.6, 226); p(46, 8.4, 208.6, 211.4); p(46, 7, 200, 208.4) ; p(46, 8.2, 197.4, 199.8); spits(g, a*46, 197.4, 161, 2.2, c+e*46, (182,)); [bk(g, (a*46+k*7.4-.8, 193, a*46+k*7.4+.8, 197.2), c+e*46+m*7.4+.8, c+e*46+m*7.4-.8) for k in (-1, 1) for m in (-1, 1)]
        for e in (-1, 1):
            for X, U in ((a*14.7, c+e*46), (e*46, c+a*14.7)): bk(g, (X-2, 262.6, X+2, 356), U+2, U-2); bk(g, (X-2.8, 356.2, X+2.8, 366), U+2.8, U-2.8); bk(g, (X-2.2, 366.2, X+2.2, 386.4), U+2.2, U-2.2); bk(g, (X-3.2, 288.8, X+3.2, 291.6), U+3.2, U-3.2); bk(g, (X-2.3, 213.4, X+2.3, 226), U+1.9, U-1.9)
        for y0, y1, b in ((372.6, 375.8, 2.6), (211, 213.2, 2.4)): bk(g, (-41, y0, 41, y1), c+a*46+b, c+a*46-b); bk(g, (a*46-b, y0, a*46+b, y1), c+42.4, c-42.4)
    rondom_(g, eigen(g, grote_gevel), c)
    def boven(h):
        hoge_gevel(h); stok(h, (-41, -4.6, 372), (41, -4.6, 264), .5, mat=STAAL); stok(h, (41, -5.8, 372), (-41, -5.8, 264), .5, mat=STAAL)
    rondom_(g, eigen(g, lambda h: vlak_(h, V0+c+49, boven)), c); bk(g, (-5, 220, 5, 226), c+5, c-5); spits(g, 0, 220, 26, 3, c, (204, 150, 58)); vaan(g, 0, V0+c, 64, 1, 1, 1.3, 14); vaan(g, 0, V0+c, 66, 0, 1, 1.1, -26); return g.b.d


# ---- Het hoofdportaal en de topgevel ----
def lier(h, x, y, u):
    """Een lier."""
    for s in (-1, 1): steel(h, golf([(x, y+7), (x+s*3.4, y+4), (x+s*2, y-1), (x+s*3.8, y-7)]), .8, .6, u)
    steel(h, [(x-3.2, y-5), (x+3.2, y-5)], .5, .5, u); [steel(h, [(x+k*.9, y-5), (x+k*.9, y+5)], .2, .2, u) for k in (-1, 0, 1)]


def ros(h, x, y, s, u, k=1.):
    """Een steigerend paard, van opzij gezien, met het hoofd naar de kant s."""
    P = lambda a, b: (x+s*k*a, y-k*b); S = lambda W, r0, r1, v=0.: steel(h, golf([P(*q) for q in W], 4), r0*k, r1*k, u+v)
    S([(0, 9), (7, 11), (14, 14)], 5, 4.4); S([(13, 14), (17, 20), (19, 25)], 4, 2.3); S([(18.6, 25.6), (22, 24.4), (26, 21)], 2.4, 1.2); S([(17, 26), (17.4, 28.6)], .8, .2, .6); S([(17, 27), (13, 23), (10.6, 17)], 1.2, .8, .3)
    for v, W in ((2.4, [(14, 11), (22, 12), (27, 9), (31, 11)]), (-2.4, [(14, 10), (21, 8), (24, 3), (29, 3)]), (2.6, [(0, 8), (-2, 3), (3, 1), (1, -4.4)]), (-2.6, [(-1, 8), (-5, 3), (-1, 0), (-4, -4.4)])): S(W, 2.3, .8, v)
    S([(-4, 11), (-10, 12), (-14, 7), (-16, 2)], 1.2, .4)


def paneel_vlak(g, u):
    """De panelen op de linkerhelft van het voetstuk, dat voor de beeldengroep heel is gelaten."""
    [paneel_(g, (a, y0, e, y1), u) for a, e in ((-38.6, -20.4), (-18.6, -1.4)) for y0, y1 in ((469.4, 478.4), (482, 503))]


def apollo(g):
    """De Apollogroep boven de hoofdingang: de god met zijn lier in een wagen met steigerende paarden."""
    c = UP-14; bk(g, (-42, 460, 42, 463.6), c+13, c-13, N); bk(g, (-41, 464, -.2, 467.4), UP+5, UP-26); bk(g, (-40, 467.6, -.2, 508), UP+1, UP-26); paneel_vlak(g, UP+1.6); beeld_(g, 0, 387, 437, c, 1, 'krul', (((-.2, .36), (-.38, .66)), ((.19, .33), (.17, .4))), 0, 1); lier(g, 10, 408, c+3)
    bk(g, golf([(-9, 459.8), (-10, 446), (-7, 437), (7, 437), (10, 446), (9, 459.8)])+[(-9, 459.8)], c+5, c-8, N); bk(g, ring_(0, 447, 5.4, 4), c+6.4, c+4, N); g.knop(0, 447, 2.4, [(0, 0), (1, 1)], c+5, N)
    for s in (-1, 1): ros(g, s*12, 455.6, s, c+3); ros(g, s*8, 454.4, s, c-7, .94)


def voorportaal(g):
    """Het hoofdportaal: de middelste boog half, de zijboog heel, met de wangen van de stoep, het attiek en de beeldengroep."""
    d = lambda y0, y1, u, a=0., e=170.: bk(h_, (a, y0, e, y1), u, -8)
    def front(h): portaalwand(h, (0, 115.4), ((38.4, 77.2, 1), (153.8, 169.6, 0)), 0, 170)
    vlak_(g, V0+UP, front); h_ = Gevel(Bouw(), g.H); h_.b.X = 9e3
    for q in ((486.6, 489.4, 2.6), (503.8, 508, 1), (489.6, 503.6, .4, 0, 41), (489.6, 503.6, 1.4, 41.2, 77.8)): d(*q)
    kruisband(h_, 44, 75, 492, 501.6, 3, 1.4, 2.6, 1.2); [bk(h_, (a, 489.6, e, 503.6), 1, -5) for a, e in ((78, 82), (112, 120), (150, 154), (166, 170))]; [h_.balusters(a, e, n, 503.6, 489.6, 1.1, [(0, .7), (1.6, .7), (2, -.2), (5, .9), (8, -.1), (10, .8), (12, 1.2), (14, 1.2)], -2, HOUT) for a, e, n in ((82, 112, 7), (120, 150, 7), (154, 166, 3))]
    for q in ((464, 467.4, 5, 0, 42), (467.6, 480, 1, 0, 40), (480.2, 483, 3, 0, 41), (483.2, 486.4, 4, 0, 78)): bk(h_, (q[3], q[0], q[4], q[1]), q[2], -26)
    [paneel_(h_, (a, 469.4, e, 478.4), 1.6) for a, e in ((1.4, 18.6), (20.4, 38.6))]
    bk(h_, [(41, 483), (43, 476), (48, 467), (52, 463), (65, 463), (69, 467), (74, 476), (76, 483)], 1.4, -12); bk(h_, [(48, 480.4), (50, 472), (54, 467), (63, 467), (67, 472), (69, 480.4)], 2, 1, WIT); banier(h_, 58.5, 3); g.b.d.append({'g': h_.b.d, 'm': [1, 0, 0, 0, 0, 1, 0, -UP, 0, 0, 1, 0]})
    bk(g, (0, 504.4, 170, 507.6), UP-8.4, UG+2); bk(g, (170.2, 504.4, 291, 507.6), -17, UG+2); bk(g, (0, 653.2, 170, 656), UP-6, UG); bk(g, (170.2, 653.2, 291, 656), -14, UG)
    for a, e in ((0, 40.6), (77.8, 153.2)):
        for i in range(10): bk(g, (a, 653.4+i*2.66, e, 653.3+(i+1)*2.66), UP+3.6+(i+1)*5.4, UP-8, N)
    for a, e in ((41, 77.4), (153.6, 169.6)): bk(g, (a, 666.8, e, 676.6), UP+57, UP-5, N); bk(g, (a-.4, 653.4, e+.4, 656.4), UP+58.4, UP+3, N); bk(g, (a, 656.6, e, 666.6), UP+57, UP+3, N); bk(g, (a-.4, 676.8, e+.4, 680), UP+58.4, UP-5, N); bk(g, (a+3, 659.4, e-3, 674), UP+58, UP+56, N, [box(a+5, 661.4, e-5, 672)])


def zijvak(h):
    """De wand tussen de kleine toren en de hoektoren: twee vakken met gordijnen boven elkaar."""
    x0, x1 = 170., 291.; kroonlijst(h, x0, x1); X = (174, 232.6, 262, 288.4)
    for y0, y1, u in ((486.6, 489.4, 2.6), (503.8, 508, 1), (568, 570.8, 3), (574.4, 580.4, 1), (580.6, 583.4, 3), (599.4, 602, 1), (640.2, 642.6, 2.6)): bk(h, (x0, y0, x1, y1), u, -7)
    bk(h, (x0, 570.9, x1, 574.3), -.8, -7, WIT); klossen(h, x0, x1, 571.2, 574.2, 4.6, 2, 1.8, -1.4); bk(h, (x0, 642.8, x1, 653), .8, -7, HOUT); bk(h, (x0, 653.2, x1, 680), 1, -7, N); h.balusters(233, 290, 13, 503.6, 489.6, 1.1, [(0, .7), (1.6, .7), (2, -.2), (5, .9), (8, -.1), (10, .8), (12, 1.2), (14, 1.2)], -2, HOUT)
    for a in X: [bk(h, (a-2, y0, a+2, y1), .6, -5) for y0, y1 in ((526.6, 567.8), (583.6, 599.2), (602.2, 640))]; bk(h, (a-2, 489.6, a+2, 503.6), .8, -5)
    for a, e in zip(X, X[1:]):
        n = 2 if e-a > 40 else 1; s = (e-a-4)/n
        for i in range(n): p, q = a+2+i*s, a+2+(i+1)*s; kruis_(h, (p, 583.6, q, 599.2), 2, -.4, 2.2); bk(h, (p, 583.6, q, 599.2), -3, -4.6, WIT); gordijn(h, p+.6, q-.6, 526.8, 567.6, -2.6, 4); gordijn(h, p+.6, q-.6, 602.4, 639.8, -2.6, 4)
    bk(h, (x0, 526.6, x1, 567.8), -6, -6.8, NOTEN); bk(h, (x0, 602.2, x1, 640), -6, -6.8, NOTEN)


def topgevel(h):
    """De topgevel van de zaal: beschilderde doeken tussen stijlen onder een windveer met witte panelen."""
    Y = dak_y; S = [29.2*i for i in range(11)]; E = 297.
    bk(h, [(0, Y(0)-1.4), (E+14, Y(E+14)-1.4), (E+14, Y(E+14)+2.4), (0, Y(0)+2.4)], 3.4, -6); bk(h, [(0, Y(0)+17), (E, Y(E)+17), (E, Y(E)+20.4), (0, Y(0)+20.4)], 1.8, -5); bk(h, [(0, Y(0)+2.6), (E, Y(E)+2.6), (E, Y(E)+16.8), (0, Y(0)+16.8)], -1.6, -5, WIT)
    for a, e in zip(S, S[1:]):
        q = Polygon([(a+1.6, Y(a+1.6)+3.4), (e-1.6, Y(e-1.6)+3.4), (e-1.6, Y(e-1.6)+16), (a+1.6, Y(a+1.6)+16)]); bk(h, q, .6, -2, HOUT, [q.buffer(-1.8, join_style=2)]); bk(h, [(e-1.4, Y(e)+2.8), (e+1.4, Y(e)+2.8), (e+1.4, Y(e)+16.6), (e-1.4, Y(e)+16.6)], 1.2, -3) if e < E-6 else None
        o = lambda x: Y(x)+20.6; k = [2.6 if round(v/29.2) % 2 == 0 else 1.2 for v in (a, e)]; p, r = a+k[0], e-k[1]
        if o(r) < 420: doekvlak(h, Polygon([(p, o(p)), (r, o(r)), (r, 426.8), (p, 426.8)]).buffer(-.2, join_style=2), -2.4)
        elif o(p) < 426: bk(h, [(p, o(p)), (min(r, (426.8-20.6-352)/.2085), min(o(r), 426.8)), (p, 426.8)], -2.4, -3.4, WI)
        doekvlak(h, box(p+.2, 435.2, r-.2, 486), -2.4)
    for i, a in enumerate(S):
        for b in ((-1.7, 1.7) if i % 2 == 0 else (0,)):
            x = a+b; w = 1 if i % 2 == 0 else 1.2
            if i or b > 0: Y(x)+20.6 < 424 and bk(h, [(x-w, Y(x-w)+20.6), (x+w, Y(x+w)+20.6), (x+w, 426.8), (x-w, 426.8)], 0, -4); bk(h, (x-w, 435.2, x+w, 486), 0, -4)
    bk(h, (0, 427, E, 431), 1.4, -4.6); bk(h, (0, 431.2, E, 435), .4, -4.6); bk(h, (0, 486.2, E, 490), 1.4, -4.6); bk(h, (0, 490.2, E, 504), 0, -4.6, WIT)


def nokbeeld(h):
    """De bekroning van de nok: twee gevleugelde dieren naast een schild met een spits."""
    bk(h, (-22, 345, 22, 348.4), 5, -5, N); bk(h, [(-19, 354), (-17, 348.6), (17, 348.6), (19, 354)], 3.4, -3.4, N); bk(h, golf([(-4, 344.8), (-5.4, 336), (0, 331), (5.4, 336), (4, 344.8)]), 3, -3, N); spits(h, 0, 333, 293, 1.6, 0, (322, 310))
    for s in (-1, 1):
        S = lambda W, a, b, u=0.: steel(h, golf([(s*x, y) for x, y in W], 4), a, b, u); S([(8, 341), (13, 339), (15, 334)], 2.6, 2.2); S([(14.6, 335), (14, 331), (17.4, 330.6)], 2, .8); [S([(14, 338), (17.6, 341), (17, 344.6)], 1.2, .8, u) for u in (-1.6, 1.6)]; S([(8, 341), (11, 343.4), (13, 344.4)], 1.5, 1); h.krul(s*14, 351, 3, 3.4, 1.2, s, 90, N, 1.4)
        for i in range(5): S([(9-i*.6, 339-i*.4), (10-i*1.4, 333-i), (8-i*1.1, 327.6-i*.2)], 1, .3, (i % 2)*.8)


# ---- De figuren ----
def palen(g, X):
    """De heipalen onder de stijlen, met een breuklijn afgekapt."""
    for x in X:
        for V in (252, 297, 357, 388): g.draai(x, 712, 3.4, [(0, 0), (30, 0), (54.2, 0)], V-V0, mat=HOUT); [bk(g, [(x-3.2+i*1.6, 712.1), (x-1.6+i*1.6, 712.1), (x-2.4+i*1.6, 714.6+(i % 2)*1.6)], V-V0+1.4, V-V0-1.4) for i in range(4)]


@lru_cache(maxsize=2)
def zaal_184(H):
    """Het achterste stuk van de zaal met de gaanderij, in de maten van de lange gevel."""
    g = Gevel(Bouw(), H); g.b.X = 9e3; gaanderij(g, 359., 630.); return [*vleugel(H, 1), *g.b.d]


def fig_1(g):
    D = eigen(g, lambda h: [palen(h, MAST[:2]), R_(h, 0, 680.2, 428, 686, 360.4, 497, GROND)]); leg_x(g, [*knip_x(zaal_184(g.H), 360, 497.4), *D], -90, (497.4, -V0), (OP_184[0]-2, 0), OP_184[1], K_183)


def fig_2(g):
    h = Gevel(Bouw(), g.H); h.b.X = 9e3; voorportaal(h); apollo_ = eigen(h, apollo); vlak_(h, V0-10, zijvak); vlak_(h, V0+UG, topgevel); w = knip_x(h.b.d, .2, 330); h.b.d = [*w, *apollo_]; vlak_(h, V0+UG, nokbeeld)
    leg_x(h, torentje(g.H), 0, (0, 0), (201, UP+58)); leg_x(h, hoektoren(g.H), 0, (0, 0), (368.4, 0)); leg_x(h, knip_x(zaal_184(g.H), 359.6, 500), 90, (359.6, -V0), (0, UG-6)); leg_x(h, torentje(g.H), 90, (0, 0), (472, UG-150))
    for i in range(9): bk(h, (447.2, 653.4+i*2.95, 477, 653.3+(i+1)*2.95), -26+i*4, -60, N)
    bk(h, (.2, 680.2, 486, 688), 142, UG-160, GROND); leg_x(g, h.b.d, 0, (0, 0), (OP_184[0], 0), OP_184[1], K_183)


@blad(B_184, 'Feestzaal, doorsnede en voorgevel', (-24, 14), 1115)
def _(b, H):
    g = Gevel(b, H); fig_1(g); fig_2(g)
