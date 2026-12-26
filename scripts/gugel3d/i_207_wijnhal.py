"""Gugel, plaat IV.69: een wijnhal. De voorgevel met zeven traveeën tussen twee vleugels en een torentje erachter, de plattegrond en de doorsnede.

Voorgevel en doorsnede zijn hetzelfde gebouw. Het is getekend in de maten van de voorgevel: x langs de gevel, y zoals op de plaat (950 is de vloer,
742 de nok) en D de afstand achter het vlak van de voorste stijlen, zoals de plattegrond die geeft (twee keer zo klein)."""
from i_59_verschillende_vloeren import *
from i_12_dakvensters import opvlak, omhoog
from i_45_erkers import op_vlak as wandvlak
from i_47_torendaken import romp, stok, leidak, dakrib
from i_161_tuinhuis import bk, paal
from i_169_kegelbaan import knip_x, leg_x, eigen, langs_x
from i_183_feestzaal import kruis_, klossen, ring_, golf, rondom_
from snede import piramide
from loof import steel

B_207, XC, VAK, K_207 = '241L', 741., 102., 1.65
NOK, VLOER_, GR_ = 745., 950., 990.
voor = lambda D: NOK+1.73*(38-D)                                        # het steile voorvlak van het grote dak
achter = lambda D: NOK+.411*(D-38)                                      # en het lange achtervlak
vleugel_y = lambda x: 742+1.43*abs(x)                                   # het dak van een vleugel, x vanaf de nok
DOEK, WAPEN = RO, GE


# ---- Klein gereedschap ----
def dw(g, x, doe):
    """Teken `doe(h)` op een vlak haaks op de gevel dat naar rechts kijkt; de maat van links naar rechts is D."""
    wandvlak(g, (x, 0.), (x, -100.), lambda h, l: doe(h))


def lig_(g, D0, y0, D1, y1, x0, x1, mat=HOUT): langs_x(g, box(-max(D0, D1), min(y0, y1), -min(D0, D1), max(y0, y1)), x0, x1, mat)


def plak(g, v, y0, y1, mat=HOUT):
    """Een liggende plaat met de vorm v in (x, D), van hoogte y0 tot y1."""
    for d in zonder_gaten(v if hasattr(v, 'geom_type') else box(*v)): d.area > .3 and g.zet(mat, 2, round(g.H-y1, 2), round(g.H-y0, 2), [round(w, 2) for p in list(d.exterior.coords)[:-1] for w in p])


def delen_(h, q, b, u, d, mat=HOUT, ligt=0, om=0.):
    """Losse planken van b breed in het vlak q, staand of liggend."""
    q = h.vorm(q); x0, y0, x1, y1 = q.bounds; a, e = (y0, y1) if ligt else (x0, x1); i = math.floor((a-om)/b)
    while om+i*b < e: s = om+i*b; bk(h, q.intersection(box(x0-1, s+.12, x1+1, s+b-.12) if ligt else box(s+.12, y0-1, s+b-.12, y1+1)), u, u-d, mat); i += 1


def schubdak(g, P, b, h, gaten=(), mat=LEI):
    """Een dakvlak met ruitvormige leien; elke rij is een strook met een getande onderrand die over de rij eronder ligt."""
    def doe(q, f):
        v = Polygon([f(p) for p in P]).buffer(0)
        for w in gaten: v = v.difference(Polygon([f(p) for p in w]).buffer(0))
        q.vlak(v, 0, 2, HOUT); x0, y0, x1, y1 = v.bounds; y, r = y1, 0
        while y > y0-h:
            a = x0-b*(1+(r % 2)/2); n = int((x1-a)/b)+2; s = Polygon([(a, y-1.9*h), *[(a+i*b/2, y-h*(i % 2 == 0)) for i in range(2*n+1)], (a+n*b, y-1.9*h)])
            for d in delen(s.intersection(v)):
                if d.area > .5: k = 1/(2*h); q.zet(mat, 0, round(-1.5-k*(q.H-y), 2), .2, omhoog(q, d), round(k, 5), 0, 1)
            y -= h; r += 1
    opvlak(g, P, doe)


def zuil(g, x, u, k=1.):
    """Een gedraaide zuil van de borstwering (921) tot het kapiteel (885), met een vierkant blokje erop."""
    g.draai(x, 921, 5.2*k, [(0, 0), (2, 0), (2.4, -1), (7, -.8), (8, -1.8), (11, -.6), (13.4, .2), (15.4, .8), (17, .6), (18.4, -.8), (33, -2), (33.6, -.8), (35, -.4), (36, -1.6)], u, mat=HOUT)
    for r, a, e in ((5.4, 882.4, 885), (4.4, 878.6, 882.2), (6, 876, 878.4)): r *= k; bk(g, (x-r, a, x+r, e), u+r, u-r)


def voetstuk(g, x, u, b=6., d=6.):
    """Het vierkante voetstuk onder een zuil, met een zeskantig sierstuk op de voorkant."""
    for r, a, e in ((1, 946.4, 949.8), (0, 929.4, 946.2), (1, 925.4, 929.2), (1.8, 921.2, 925.2)): bk(g, (x-b-r, a, x+b+r, e), u+d+r, u-d-r)
    q = [(x-2.6, 934.6), (x, 931.4), (x+2.6, 934.6), (x+2.6, 941), (x, 944.2), (x-2.6, 941)]; bk(g, q, u+d+.8, u+d-.4, HOUT, [Polygon(q).buffer(-.9, join_style=2)])


def borstwering(h, x0, x1, u=0., d=3.):
    """Een borstwering van gezaagde planken tussen twee regels, met ronde sleuven op de naden."""
    for a, e, v in ((921.4, 924.2, 1.8), (924.4, 928.4, .8), (946, 949.8, .8)): bk(h, (x0, a, x1, e), u+v, u-d-v)
    n = max(2, round((x1-x0)/5.8)); s = (x1-x0)/n; G = [unary_union([Point(x0+(i+.5)*s, 934.4).buffer(1.7, quad_segs=3), Point(x0+(i+.5)*s, 940.6).buffer(1.7, quad_segs=3), box(x0+(i+.5)*s-.9, 934, x0+(i+.5)*s+.9, 941)]) for i in range(n)]
    for i in range(n+1): a, e = max(x0, x0+(i-.5)*s), min(x1, x0+(i+.5)*s); bk(h, box(a+.1, 928.6, e-.1, 945.8).difference(unary_union(G[max(0, i-1):i+1])), u-.4, u-d+.4)


def vaandel(g, x, u, y, k, b=11.):
    """Een banier aan een dwarsstang op een staander: y is de voet van de staander, k de schaal en b de halve breedte van het doek."""
    Y = lambda t: y-t*k; w = b
    g.draai(x, y, 1.9*k, [(0, 0), (6*k, -.6*k), (7*k, 1.6*k), (9*k, 2*k), (11*k, .2*k), (14*k, -.8*k), (17*k, 1.8*k), (20*k, 2.6*k), (21.4*k, 1*k), (24*k, -.6*k), (36*k, -.9*k), (37*k, .2*k), (38*k, -.9*k), (92*k, -1.1*k), (93*k, 1.2*k), (95*k, 1.2*k), (96*k, -1.1*k), (108*k, -1.6*k)], u, mat=HOUT)
    bk(g, (x-w-2.4*k, Y(82), x+w+2.4*k, Y(79)), u+3.4*k, u+1.4*k); [h_ for s in (-1, 1) for h_ in (g.knop(x+s*(w+3.4*k), Y(80.5), 2.2*k, [(0, 0), (.6*k, .8*k), (1.4*k, 1.2*k)], u+2.2*k, WAPEN, 0), stok(g, (x+s*w, u+2.4*k, Y(82)), (x, u+1*k, Y(93)), .35*k, mat=STAAL))]
    t = [(-1, 79), (-1, 47), (-.72, 42), (-.6, 51), (-.38, 58), (0, 60), (.38, 58), (.6, 51), (.72, 42), (1, 47), (1, 79)]; q = Polygon([(x+a*w, Y(e)) for a, e in t]).buffer(0)
    bk(g, q, u+2.8*k, u+2*k, WAPEN, [q.buffer(-1*k, join_style=2)]); bk(g, q.buffer(-.8*k, join_style=2), u+2.6*k, u+2.1*k, DOEK); r = 3.4*k; Z = Y(69.6)
    bk(g, Polygon([(x-r, Z-r), (x+r, Z-r), (x+r, Z+r*.4), (x+r*.5, Z+r*1.2), (x, Z+r*1.5), (x-r*.5, Z+r*1.2), (x-r, Z+r*.4)]), u+3.4*k, u+2.2*k, WAPEN)
    for s in (-1, 1): bk(g, (x+s*w-.5*k, Y(47), x+s*w+.5*k, Y(38)), u+2.9*k, u+1.9*k, WAPEN); g.draai(x+s*w, Y(33), 1*k, [(0, 0), (4*k, .4*k), (5*k, -.6*k)], u+2.4*k, mat=WAPEN)


def topgevel_(h, b, y0, y1, u, n, r):
    """De windveren van een puntgevel met krulletjes erop, en het houtwerk eronder: makelaar, trekregel met lelies en een tweede regel; `r` is de helling."""
    for s in (-1, 1):
        L = [(0, y0), (s*b, y1), (s*b, y1+8), (0, y0+8)]; bk(h, L, u+1.6, u-1.4); bk(h, [(0, y0-2), (s*(b+.6), y1-1), (s*(b+.6), y1+1.4), (0, y0+.6)], u+3, u-2); bk(h, [(0, y0+9), (s*(b-3), y0+9+(b-3)*r), (s*(b-3), y0+11+(b-3)*r), (0, y0+11)], u+.6, u-1.4)
        for i in range(n): x = b*(i+.7)/n; h.krul(s*x+s*1.6, y0+r*x-3.4, 2.4, u-1, 1.8, s, 200 if s > 0 else 160, HOUT, 1.1, .3)
    bk(h, [(-4.4, y0+6), (-4.4, y0-3), (-2.4, y0-8), (2.4, y0-8), (4.4, y0-3), (4.4, y0+6), (0, y0+11)], u+3.4, u-2.4); h.knop(0, y0-1.4, 2.4, [(0, 0), (.6, .8), (1.6, 1)], u+3.4, HOUT, 0)
    c = (797-y0)/r; g_ = lambda y: (y-y0-10)/r; bk(h, (-g_(795.4), 795.4, g_(795.4), 799.4), u+1, u-1.4); h.draai(0, 795.4, 1.5, [(0, .8), (2, .8), (3, -.3), (12, -.2), (13, 1), (15, 1), (16, -.3), (795.4-y0-14, -.4)], u-.2, mat=HOUT)
    for x in (-c*.62, 0, c*.62): h.sier('lelie', 1, (x-3.6, 787.4, x+3.6, 795.4), u-.6, 1.2, HOUT)
    w = min(17., c*.7); bk(h, (-w-2, 816, w+2, 819), u+.6, u-1.4); bk(h, (-w-1, 806.6, w+1, 808.4), u+.2, u-1.2)
    for x in (-w, -w/2, w/2, w): bk(h, (x-.8, 799.4, x+.8, 816), u, u-1.4)
    h.draai(0, 816, 1.6, [(0, .4), (2, -.4), (6, .6), (8, -.4), (16.6, -.2)], u-.2, mat=HOUT); h.draai(0, 825, 1.2, [(0, -1), (2, .4), (4, .8), (6, 0)], u-.2, mat=HOUT)


def waaierwerk(h, q, m, u, stap=5.):
    """Planken in een zwik die als een waaier om het punt m staan."""
    for i in range(int(180/stap)):
        a, e = math.radians(180-i*stap-.25), math.radians(180-(i+1)*stap+.25); d = q.intersection(Polygon([m, (m[0]+200*math.cos(a), m[1]-200*math.sin(a)), (m[0]+200*math.cos(e), m[1]-200*math.sin(e))]).buffer(0)); bk(h, d, u, u-1.4, klein=1)


# ---- De hal ----
@lru_cache(maxsize=2)
def travee(H):
    """Een vak van de voorgevel, om x = 0: de boog tussen de stijlen, de zwikken, de puntgevel en het dakje erboven."""
    g = Gevel(Bouw(), H); g.b.X = 9e3; k = lambda a, e: ring_(0, 877, a, e, 16).intersection(box(-47.4, 800, 47.4, 877)); bk(g, k(50, 45.4), 1.6, -2.4); bk(g, k(51.4, 49.8), 2.8, -3); bk(g, k(46, 44.8), 2.4, -2.8)
    q = Polygon([(-47.4, 832), (-47.4, 860), (47.4, 860), (47.4, 832), (39, 818), (27, 800), (-27, 800), (-39, 818)]).difference(Point(0, 877).buffer(51.5, quad_segs=16)); waaierwerk(g, q, (0, 877), .4); bk(g, (-29, 797, 29, 799.8), 1.6, -2.4)
    topgevel_(g, 51, 749, 831, 24, 4, 1.608); w = lambda x: 749.6+1.608*x
    for s in (-1, 1): schubdak(g, [(0, 27, w(0)), (s*50.6, 27, w(50.6)), (s*46.6, 22, w(46.6)), (s*41, 3, w(41)), (0, -35, w(0))], 6, 4.6)
    bk(g, [(-1.6, 750.4), (0, 746.6), (1.6, 750.4)], 27.4, -33, LOOD); return g.b.d


def goothoek(h, x):
    """Wat er voor elke stijl tussen twee puntgevels zit: een driehoekig paneel met een ring en een schildje, een lijst en lelies erop."""
    v = Polygon([(x-21, 801), (x+21, 801), (x+2, 832), (x-2, 832)]); bk(h, v, 20, 17, HOUT, [v.buffer(-2, join_style=2)]); bk(h, v.buffer(-1.8, join_style=2), 18.6, 17, WIT); bk(h, ring_(x, 811, 7.4, 5.4), 20.8, 18); bk(h, [(x-3, 807.6), (x+3, 807.6), (x+3, 811.6), (x, 815), (x-3, 811.6)], 20.4, 18)
    for a, e, u in ((794.6, 796.8, 22), (797, 800.8, 20.6)): bk(h, (x-24, a, x+24, e), u, 14)
    for i in (-1, 0, 1): h.sier('lelie', 1, (x+i*15-4, 785, x+i*15+4, 794.6), 18, 1.4, HOUT)
    bk(h, [(x-3, 829), (x+3, 829), (x+1.6, 839), (x, 841), (x-1.6, 839)], 26, 18)


def stijl_(g, x):
    """Een stijl van de voorgevel: voetstuk, zuil en een dubbele stijl erboven, met de klos en de gezaagde schoor onder het dakoverstek."""
    voetstuk(g, x, 0); zuil(g, x, 0); [bk(g, (x+s*2.4-1.1, 820, x+s*2.4+1.1, 876), 2.4, -2.4) for s in (-1, 1)]; bk(g, (x-3.9, 850, x+3.9, 852.4), 3, -3); bk(g, (x-3.9, 866, x+3.9, 868.4), 3, -3); bk(g, (x-1.1, 853, x+1.1, 865.6), 1.6, -1.6)
    def schoor(h):
        q = Polygon(golf([(-3, 877), (-7, 862), (-13, 852), (-23, 844)])+golf([(-23, 840.6), (-10, 848), (-4, 856), (-2.6, 866)])); bk(h, q.buffer(0), 1.2, -1.2); h.krul(-13.4, 846.6, 2.8, -.9, 1.8, 1, 90, HOUT, 1.2, .3)
        for a in (-3, 1.2): bk(h, (-25, 838, 12, 843.6), a+1.8, a)
    dw(g, x, schoor)


def spant(g, x):
    """Een gebint: het kapbeen aan beide kanten van de nok, de stijlen van de achterwanden en de ronde dubbele boog met klossen ertussen."""
    m = (91., 875.5)
    def doe(h):
        k = lambda a, e: ring_(*m, a, e, 16).intersection(box(0, 700, 176.4, 875.5)); bk(h, k(91, 88.4), 2, -2); bk(h, k(85.8, 83.6), 2, -2)
        for i in range(9):
            t = math.radians(i*22.5); p = lambda r, w: (m[0]+r*math.cos(t)-w*math.sin(t), m[1]-r*math.sin(t)-w*math.cos(t)); 0 < i < 8 and bk(h, [p(84.4, -2.8), p(90.2, -2.8), p(90.2, 2.8), p(84.4, 2.8)], 2.8, -2.8)
            if 0 < i < 8: piramide(h, [p(85, -2.2), p(89.6, -2.2), p(89.6, 2.2), p(85, 2.2)], 2.8, 1.4, HOUT)
        bk(h, [(38, NOK+3), (300, achter(300)+3), (300, achter(300)+9.6), (38, NOK+9.6)], 2.4, -2.4); bk(h, [(38, NOK+4), (1.4, voor(1.4)+4), (1.4, voor(1.4)+14), (38, NOK+14)], 2.4, -2.4)
        for A, B in (((9, 808), (98, 777)), ((68, 767), (72, 785)), ((106, 784), (106, 787)), ((104, 782), (170, 838))): bk(h, LineString([A, B]).buffer(1.7, cap_style=2), 1.6, -1.6)
        bk(h, (176.6, achter(180)+9, 183.4, 949.8), 2.8, -2.8); bk(h, (277.4, achter(281)+9, 283.4, 949.8), 2.8, -2.8); bk(h, (182, 838, 254, 843), 2.2, .3)
    dw(g, x, doe)


def boogwand(g, x):
    """De wand tussen de hal en de vleugel: een grote en twee kleine getoogde openingen op gedraaide zuilen, met een medaillon erboven en een borstwering."""
    def doe(h):
        m = (91., 875.5); veld = unary_union([Point(*m).buffer(83, quad_segs=20).intersection(box(0, 700, 200, 878)), box(8, 874, 174, 878)]); O = [(89., 877., 51.), (21.4, 877., 15.4), (156.6, 877., 15.4)]
        def opening(c, y, r, n): return unary_union([Point(c, y).buffer(r-1.6, quad_segs=12), *[Point(c+(r-2)*math.cos(math.pi*(i+.5)/n), y-(r-2)*math.sin(math.pi*(i+.5)/n)).buffer(2.6*r/51+1.2, quad_segs=4) for i in range(n)]]).intersection(box(c-r-3, y-r-6, c+r+3, y+4))
        gat = unary_union([opening(*o, 13 if o[2] > 20 else 7) for o in O]); schijf = Point(91, 809).buffer(20.4, quad_segs=12)
        band = unary_union([Point(c, y).buffer(r+(9 if r > 20 else 4.6), quad_segs=12) for c, y, r in O]).intersection(box(0, 700, 200, 878)); bogen = band.difference(gat).intersection(veld)
        delen_(h, Polygon([(3, 812), (38, 749), (176, 805.4), (176, 877), (8, 877), (3, 840)]).difference(Point(*m).buffer(82.6, quad_segs=20)), 7, -1.4, 1.4); delen_(h, veld.difference(unary_union([band, schijf])), 5, -.6, 1.6); bk(h, bogen, .6, -2.4); rand = ring_(*m, 83.4, 77, 20).intersection(box(0, 700, 200, 877)).difference(unary_union([band, schijf])); bk(h, rand, .4, -2.6)
        for c, y, r in O: bk(h, ring_(c, y, r+(9.4 if r > 20 else 5), r+(8 if r > 20 else 3.8), 12).intersection(box(0, 700, 200, 877)).intersection(veld).difference(schijf), 1.6, -2.8); [h.knop(c+(r+4.6)*math.cos(math.pi*(i+.5)/15), y-(r+4.6)*math.sin(math.pi*(i+.5)/15), 1.5, [(0, 0), (.6, .8), (1.4, 1)], .6, HOUT, 0) for i in range(15 if r > 20 else 0)]
        h.knop(91, 809, 20.4, [(0, 0), (0, 1.8), (1, 2.6), (3, 2.6), (4, 1.4), (14, 1.2), (15, 2.6), (17, 3.4)], -.4, HOUT, 2)
        for i in range(12): t = math.pi*i/6; steel(h, [(91+7*math.sin(t), 809-7*math.cos(t)), (91+15.4*math.sin(t+.2), 809-15.4*math.cos(t+.2))], 1.3, .5, 1, 1, HOUT)
        for c in (37.8, 140.4): zuil(h, c, -1, .9); voetstuk(h, c, -1, 5, 5)
        voetstuk(h, 89, -1, 5, 5); [borstwering(h, a, e, -1) for a, e in ((4, 31), (44.6, 82.2), (95.8, 133.6), (147.2, 176))]
    dw(g, x, doe)


def achterwand(g, x0, x1, deuren):
    """De houten achterwand van de hal: staande planken boven, panelen eronder, en getoogde deuren op de harten `deuren` = (x, halve breedte)."""
    G = unary_union([Polygon()]+[unary_union([box(c-r, 862, c+r, 950), Point(c, 862).buffer(r, quad_segs=10)]) for c, r in deuren])
    def doe(h):
        delen_(h, box(x0, achter(177)+2, x1, 870).difference(G), 5.5, 0, 1.6, om=XC); delen_(h, box(x0, 886, x1, 915).difference(G), 18, 0, 1.6, om=XC); delen_(h, box(x0, 920.4, x1, 949.8).difference(G), 18, 0, 1.6, om=XC); delen_(h, box(x0, 876, x1, 880.4).difference(G), 36, -.2, 1.4, om=XC)
        for a, e, u in ((870, 872.6, 1.2), (873, 875.8, 1.8), (880.6, 885.8, 1.2), (915.2, 917.4, 1), (917.6, 920.2, 1.6)): bk(h, box(x0, a, x1, e).difference(G), u, -1.6)
        n = math.ceil((x0-XC)/18)
        while XC+n*18 < x1: x = XC+n*18; bk(h, box(x-1, 886, x+1, 915).difference(G.buffer(1)), 1, -.4); n += 1
        for c, r in deuren:
            q = unary_union([box(c-r, 862, c+r, 949.8), Point(c, 862).buffer(r, quad_segs=10)]); bk(h, q.buffer(2, join_style=1).intersection(box(0, 800, 2000, 949.8)), 2, -1.8, HOUT, [q.buffer(-.4)]); bk(h, box(c-r, 861, c+r, 863.4), .6, -1.4); bk(h, Point(c, 861).buffer(r-1, quad_segs=10).intersection(box(c-r, 840, c+r, 861)), -.8, -1.4, GLAS)
            for s in (-1, 1): a, e = sorted((c+s*.3, c+s*(r-.6))); [bk(h, (a, p, e, q_), -.2, -1.4, HOUT, [box(a, p, e, q_).buffer(-1.6, join_style=2)]) for p, q_ in ((863.6, 905.8), (906, 949.4))]; bk(h, (a+1.2, 865, e-1.2, 948), -.8, -1.3)
    w = eigen(g, doe); g.b.d.append({'g': w, 'm': [1, 0, 0, 0, 0, 1, 0, 176.4, 0, 0, 1, 0]})


def aanbouw(g, x0, x1, deur=1):
    """De lage aanbouw achter de hal: buitenwand van liggende planken met ramen, een vlak plafond met schuine kanten, en de wanden naast de toren met een doorgang."""
    langs_x(g, [(-184, 851), (-204, 844), (-258, 844), (-277, 851), (-277, 852.4), (-258, 845.4), (-204, 845.4), (-184, 852.4)], x0+3, x1-3)
    R = [c for c in np.arange(XC-6.5*VAK/2, XC+7*VAK/2, VAK/2).tolist() if x0+16 < c < x1-16 and abs(c-XC) > 62]; G = unary_union([Polygon()]+[box(c-11, 872, c+11, 914) for c in R]+([box(XC-52, 800, XC+52, 960)] if deur else []))
    def buiten(h):
        delen_(h, box(-x1, 862, -x0, 949.8).difference(G_), 7, 0, 1.6, ligt=1); bk(h, box(-x1, 854.6, -x0, 861.8).difference(G_), 1, -2); bk(h, (-x1, 944, -x0, 949.8), 1.4, -1.8)
        for c in R:
            c = -c; bk(h, (c-13, 870, c+13, 916), 1.4, -1.8, HOUT, [box(c-10.4, 873, c+10.4, 913)]); bk(h, (c-10.6, 872.8, c+10.6, 913.2), -.4, -1, GLAS); bk(h, (c-.7, 873, c+.7, 913), .4, -1.4); bk(h, (c-10.4, 886, c+10.4, 887.4), .4, -1.4)
    from shapely.affinity import scale
    G_ = scale(G, -1, 1, origin=(0, 0)); wandvlak(g, (0., -284.), (-1., -284.), lambda h, l: buiten(h))
    for x, s in ((x0, -1), (x1, 1)): wandvlak(g, (x, -183.4) if s > 0 else (x, -284.), (x, -284.) if s > 0 else (x, -183.4), lambda h, l: delen_(h, box(0, 855, l, 949.8), 7, 0, 1.6, ligt=1))
    for s in (-1, 1):
        def wand(h):
            for a, e in ((183.6, 200), (262, 277.2)): delen_(h, (a, 854, e, 949.8), 14, 0, 2, ligt=1, om=949.8)
            for D in (204.6, 257.4): bk(h, (D-3.6, 936, D+3.6, 949.8), 2, -4); bk(h, (D-2.8, 868, D+2.8, 935.8), 1.4, -3.4); bk(h, (D-3.8, 921, D+3.8, 926), 2.6, -4.4); bk(h, (D-4.2, 860, D+4.2, 867.8), 2.4, -4.2); [bk(h, (D+a-.4, 872, D+a+.4, 918), 2, 1) for a in (-1.2, 1.2)]
            bk(h, (184, 854, 277, 859.8), 2, -4); bk(h, unary_union([box(208.6, 860, 253.4, 865)]+[Point(208.6+44.8*(i+.5)/7, 865).buffer(3.1, quad_segs=5) for i in range(7)]), -.6, -1.4, DOEK)
        x = XC+s*47; x0 < x < x1 and dw(g, x, wand)


def vloer_(g, v, D0, D1):
    """Een plankenvloer over het vlak v = (x0, x1), met de planken langs de gevel."""
    n = round((D1-D0)/7.6); s = (D1-D0)/n; [lig_(g, D0+i*s+.1, 950, D0+(i+1)*s-.1, 952.4, *v) for i in range(n)]


def onderbouw(g, T, n=8):
    """De gemetselde onderbouw met schuine kanten: `T` is de omtrek in (x, D) op vloerhoogte, elke laag springt iets verder uit."""
    s = (GR_-952.6)/n
    for i in range(n): q = T.buffer(i*1.35, join_style=2); plak(g, q.difference(T.buffer(-9, join_style=2)), 952.6+i*s+.35, 952.6+(i+1)*s-.35, N)
    plak(g, T.buffer(-1, join_style=2).difference(T.buffer(-8, join_style=2)), 953, GR_-.2, MORTEL)


def stoep(g, X):
    """De brede stoep in het midden, met treden aan drie kanten."""
    n = 7
    for i in range(n): b = 62+i*9.6; plak(g, box(X-b, -22-(i+1)*8.6, X+b, -10), 950.4+i*5.7, 950.2+(i+1)*5.7 if i < n-1 else GR_, N)


# ---- De toren ----
def blokwerk(g, c, r, y0, y1, laag, over):
    """Blokwerk om een vierkant: in elke laag loopt een paar balken door met spitse koppen, om en om in de ene en de andere richting."""
    n = round((y1-y0)/laag); s = (y1-y0)/n; b = 6.4
    for i in range(n):
        a, e = y1-(i+1)*s+.25, y1-i*s-.25; m = (a+e)/2; v = r+over; q = [(-v, a), (v, a), (v+2.8, m), (v, e), (-v, e), (-v-2.8, m)]; t = box(-r+b+.1, a, r-b-.1, e)
        for k in (-1, 1):
            u = c+k*(r-b/2); bk(g, q if i % 2 else t, u+b/2, u-b/2); dw(g, k*(r-b/2), lambda h: bk(h, [(x-c, y) for x, y in q] if not i % 2 else box(-c-r+b+.1, a, -c+r-b-.1, e), b/2, -b/2))


@lru_cache(maxsize=4)
def toren(H, heel=1):
    """De toren achter de hal, om x = 0 en D = 257: blokwerk, een open omloop en een hol gebogen leien dak met dakkapellen en een banier."""
    g = Gevel(Bouw(), H); g.b.X = 9e3; c = -257.; d = lambda r, y0, y1, m=HOUT: bk(g, (-r, y0, r, y1), c+r, c-r, m)
    blokwerk(g, c, 47, 752, 849, 7.6, 4); d(52, 744.6, 751.8); d(43, 698, 744.4, NOTEN)
    def klos(h):
        for s in (-1, 1):
            q = Polygon(golf([(s*44, 716), (s*46, 724), (s*51, 730), (s*51.6, 744.4)])+[(s*44, 744.4)]).buffer(0); bk(h, q, 0, -5); h.krul(s*49, 738.6, 3, -.4, 1.4, s, 90, HOUT, 1.2, .3); bk(h, [(s*44, 714), (s*50, 714), (s*53, 717), (s*50, 720), (s*44, 720)], -.4, -5)
    rondom_(g, eigen(g, lambda h: h.b.d.append({'g': eigen(h, klos), 'm': [1, 0, 0, 0, 0, 1, 0, -c-43.8, 0, 0, 1, 0]})), c)
    if not heel: blokwerk(g, c, 44, 698, 744, 7.6, 2); return g.b.d
    blokwerk(g, c, 44, 636, 744, 7.7, 2)
    d(47, 632.6, 635.8); d(50, 622, 632.4); d(47, 619, 621.8)
    def omloop(h):
        for x in (-44.6, 44.6): bk(h, (x-4.4, 592, x+4.4, 619), 0, -8.8)
        for x in (-31, -13, 13, 31): bk(h, (x-1.6, 592, x+1.6, 619), -1.4, -4.6)
        for a, e in ((-40, -32.8), (-29.2, -14.8), (-11.2, 11.2), (14.8, 29.2), (32.8, 40)): bk(h, (a, 606.6, e, 608.4), -1.6, -4); e-a > 12 and kruis_(h, (a, 608.6, e, 618.8), 1.4, -1.8, 2); bk(h, box(a, 592, e, 600).difference(Point((a+e)/2, 602).buffer((e-a)/2-.6, quad_segs=6)), -1.8, -3.4)
        bk(h, (-40, 592, 40, 594.4), -1, -5); klossen(h, -46, 46, 623.6, 630.8, 6.6, 2.4, 4, 2)
        for s in (-1, 1): bk(h, [(s*50, 623), (s*56, 624), (s*59.4, 627.4), (s*56, 630.8), (s*50, 631.6)], -3, -8); paal(h, (s*47, 619), (s*70, 592), 3, -2.2, -5.4)
    rondom_(g, eigen(g, lambda h: h.b.d.append({'g': eigen(h, omloop), 'm': [1, 0, 0, 0, 0, 1, 0, -c-49, 0, 0, 1, 0]})), c); d(36, 592, 619, NOTEN)
    d(73, 588, 591.8); d(78, 585.6, 587.8); d(84, 580.4, 585.4); d(82, 577, 580.2)
    P = [(6.4, 405), (9, 420), (12.5, 440), (16.4, 460), (20, 480), (24, 501), (27, 514), (31.4, 526), (38, 538), (47, 549.6), (57, 560), (68, 569), (82, 578)]; leidak(g, 0, [(r, r, y) for r, y in P], 7.6, 5.4, 'ruit', u=c); dakrib(g, 0, [(r, r, y) for r, y in P], 1.3, u=c)
    # palmetten langs de goot
    def rand(h):
        for x in np.linspace(-84, 84, 8).tolist(): bk(h, Polygon([(x-2.6, 586), (x-3.2, 575), (x-1.6, 569.6), (x, 568.4), (x+1.6, 569.6), (x+3.2, 575), (x+2.6, 586)]), .8, -1.4, HOUT, [Point(x, 574).buffer(1.3, quad_segs=4)])
        bk(h, (-83, 578.6, 83, 580.4), .4, -1)
    rondom_(g, eigen(g, lambda h: h.b.d.append({'g': eigen(h, rand), 'm': [1, 0, 0, 0, 0, 1, 0, -c-85, 0, 0, 1, 0]})), c)
    # vier dakkapellen die naar voren overhellen
    def kapel(h):
        for s in (-1, 1): schubdak(h, [(0, 18, 472), (0, 41, 488), (s*11, 30, 510), (s*12, 24, 507)], 5, 3.8); stok(h, (s*10, 30.6, 510), (0, 41.4, 487.6), 1, mat=HOUT)
        opvlak(h, [(-10, 29.6, 510), (10, 29.6, 510), (0, 40.6, 488)], lambda q, f: [q.vlak([f((-9.4, 29.6, 510)), f((9.4, 29.6, 510)), f((0, 40.6, 488))], -.8, 1.4, NOTEN), *[q.vlak([f((-w, 29.6+t*11, 510-t*22)), f((w, 29.6+t*11, 510-t*22)), f((w-.7, 29.6+(t+.09)*11, 510-(t+.09)*22)), f((-w+.7, 29.6+(t+.09)*11, 510-(t+.09)*22))], .4, 1, HOUT) for t in (.1, .28, .46, .64) for w in (9*(1-t),)]])
        bk(h, (-12.6, 508.6, 12.6, 511), 32.4, 25); stok(h, (0, 29, 512), (0, 51.6, 461.6), 1.2, .8, mat=HOUT); h.draai(0, 463, 2.4, [(0, -1.6), (.8, -.4), (2.4, 0), (4, -.6), (4.8, -2)], 52, mat=HOUT)
    D = eigen(g, kapel); rondom_(g, [{'g': D, 'm': [1, 0, 0, 0, 0, 1, 0, -c, 0, 0, 1, 0]}], c)
    g.draai(0, 407, 7.6, [(0, 0), (2, .6), (3, -.6), (6, -1.6), (7, 2.4), (11, 2.4), (12, -2), (16, -3.4), (20, -1), (22, -1), (23, -3.4), (30, -4), (31, -1.6), (34, -1.6), (35, -4), (42, -4), (43, -1), (45, -1), (46, -4), (52, -3.6), (54, -1.4), (60, 2), (66, 3.4), (67, 3), (69, -4.4), (74, -5)], c, mat=HOUT)
    def kruisstang(h): bk(h, (-15, 396.6, 15, 399.4), 1.4, -1.4); [h.draai(k*17, 400.6, 1.4, [(0, 0), (1, 1), (2.6, 1.4), (4.2, 1), (5.2, 0)], 0, mat=HOUT) for k in (-1, 1)]
    leg_x(g, K := eigen(g, kruisstang), 0, (0, 0), (0, c)); leg_x(g, K, 90, (0, 0), (0, c))
    vaandel(g, 0, c, 345, 1.52, 26); return g.b.d


# ---- De vleugels ----
def kruin(h, x0, x1, y, stap=16., u=0.):
    """De bekroning van de nok: een rij hoefijzers op een lijst."""
    n = max(1, round((x1-x0)/stap)); s = (x1-x0)/n; bk(h, (x0, y, x1, y+2), u+1.4, u-1.4, LOOD); bk(h, (x0, y+2.2, x1, y+8), u+.8, u-.8, LOOD)
    for i in range(n): c = x0+(i+.5)*s; q = unary_union([Point(c, y-5.4).buffer(4, quad_segs=6), Polygon([(c-3.7, y-4), (c+3.7, y-4), (c+4.6, y+.2), (c-4.6, y+.2)])]).difference(unary_union([Point(c, y-5.2).buffer(2.7, quad_segs=6), Polygon([(c-2.4, y-4), (c+2.4, y-4), (c+2.6, y+1), (c-2.6, y+1)])])); bk(h, q, u+.7, u-.7, STAAL)


def raamrij(h, x0, x1, n):
    """Een rij smalle ramen tussen kolommetjes, van de dorpel (920) tot de lateibalk (886), met de regels eronder en erboven."""
    s = (x1-x0)/n
    for i in range(n): a, e = x0+i*s, x0+(i+1)*s; bk(h, (a+2, 886.4, e-2, 918.6), -1.6, -5, HOUT, [box(a+4.4, 889, e-4.4, 916.4)]); bk(h, (a+4.2, 888.8, e-4.2, 916.6), -3, -3.6, GLAS)
    for i in range(n+1): x = x0+i*s; x0 < x < x1 and h.draai(x, 918.8, 1.5, [(0, .6), (2, .6), (2.6, -.2), (28, -.4), (29, .4), (31, .8), (32.4, .8)], -2, mat=HOUT)
    for a, e, u in ((868, 871, 3), (871.2, 873.6, 1.6), (873.8, 880.6, .4), (880.8, 886.2, 1.8), (918.8, 921, 1)): bk(h, (x0, a, x1, e), u, -5)
    klossen(h, x0, x1, 874.6, 880, 8.4, 4.6, 1.6, .3)


def hoekstijl(h, x, b=6., boven=1):
    """Een stijl van de vleugel: breed voetstuk met een ruit, een dubbele schacht en een zwaar kapiteel."""
    for r, a, e, u in ((5, 946.4, 949.8, 3), (4, 929.4, 946.2, 2), (5, 925.4, 929.2, 3), (6, 921.2, 925.2, 4), (2.6, 912.4, 921, 1.6), (1, 885.4, 912.2, 0), (4, 880.8, 885.2, 2.4), (6.4, 874.4, 880.6, 4), (7.4, 868, 874.2, 5)): bk(h, (x-b-r, a, x+b+r, e), u, -12)
    bk(h, (x-1.6, 887, x+1.6, 911), .8, -.4, NOTEN); q = [(x-6.4, 937.8), (x, 931.6), (x+6.4, 937.8), (x, 944)]; bk(h, q, 2.8, 1.4, HOUT, [Polygon(q).buffer(-1.6, join_style=2)])
    if boven:
        for s in (-1, 1): h.draai(x+s*3.6, 867.8, 1.9, [(0, .6), (2, .6), (3, -.4), (12, .3), (14, -.5), (22, -.4), (24, .6), (27.6, .6)], -2.4, mat=HOUT)
        bk(h, (x-7, 836, x+7, 840), 2, -8)


def vleugelfront(h):
    """De kopgevel van een vleugel om x = 0: vijf ramen tussen twee stijlen, een lunet met ranken onder een boog, en waaierende planken in de punt."""
    [hoekstijl(h, s*55.5) for s in (-1, 1)]; raamrij(h, -46, 46, 5); borstwering(h, -44.4, 44.4, 0, 4); y = 868.; k = lambda a, e: ring_(0, y, a, e, 14).intersection(box(-60, 790, 60, y-.1)); bin_ = Point(0, y).buffer(36, quad_segs=14).intersection(box(-60, 790, 60, y-.1))
    bk(h, bin_, -2.4, -4, WIT); bk(h, k(37.4, 35), .8, -4); bk(h, k(43, 37.6), -.4, -4); bk(h, k(47, 43.2), 1.8, -4); bk(h, k(49, 46.8), 3, -4)
    for s in (-1, 1):
        steel(h, golf([(0, 864), (s*6, 852), (s*15, 849), (s*21, 856), (s*16, 862), (s*11, 858)]), 1.5, .5, -2, 1, HOUT); steel(h, golf([(s*15, 849), (s*24, 851), (s*30, 860)]), 1.1, .4, -2, 1, HOUT); steel(h, golf([(s*4, 856), (s*4, 846), (s*10, 839), (s*13, 843)]), 1.1, .4, -2, 1, HOUT)
        for a, e, t in ((9, 846, 1), (20, 848, .9), (26, 857, .8), (6, 838, .8)): bk(h, Polygon([(s*a-2.6*t, e), (s*a, e-3.6*t), (s*a+2.6*t, e), (s*a, e+3.6*t)]).buffer(.6*t), -.8, -2.6)
    h.knop(0, 845, 4, [(0, 0), (1, 1), (2.6, 1.4), (3.4, 2.2)], -2.4, HOUT, 0)
    q = Polygon([(-62, 838), (-62, 867.6), (62, 867.6), (62, 838), (43.5, 812), (35, 800), (-35, 800), (-43.5, 812)]).difference(unary_union([Point(0, y).buffer(49.2, quad_segs=14), box(47.6, 835, 66, 868), box(-66, 835, -47.6, 868)])); waaierwerk(h, q, (0, y), 0); delen_(h, Polygon([(-34.6, 800), (34.6, 800), (0, 751.6)]), 6, -4, 1.4)
    delen_(h, box(47.7, 840.2, 62, 867.7), 7, -8, 1.4); delen_(h, box(-62, 840.2, -47.7, 867.7), 7, -8, 1.4)


def zijde(h, L):
    """De zijwand van een vleugel, L lang, in vakken van 61,6 met drie ramen."""
    n = max(1, round(L/61.6)); s = L/n
    for i in range(n): a, e = i*s+7.4, (i+1)*s-7.4; raamrij(h, a, e, 3); borstwering(h, a, e, 0, 4); delen_(h, (a, 829, e, 867.8), 6, -1, 2, ligt=1); bk(h, (a, 846, e, 849), .4, -1)
    for i in range(n+1): x = min(max(i*s, 6), L-6); hoekstijl(h, x, 4.4, 0); bk(h, box(x-7.3, 830, x+7.3, 867.8).intersection(box(0, 800, L, 900)), 0, -8)


@lru_cache(maxsize=2)
def vleugel_(H):
    """De linkervleugel om x = 0: wanden, vloer en dak, van 70 voor tot 250 achter het vlak van de stijlen."""
    g = Gevel(Bouw(), H); g.b.X = 9e3; F = eigen(g, vleugelfront); leg_x(g, F, 0, (0, 0), (0, 70)); leg_x(g, F, 180, (0, 0), (0, -250))
    wandvlak(g, (-61.5, -244.), (-61.5, 64.), zijde); wandvlak(g, (61.5, 64.), (61.5, 4.), zijde); wandvlak(g, (61.5, -184.), (61.5, -244.), zijde); vloer_(g, (-60, 60), -69, 249)
    for a, u in ((0, 84), (180, -264)): leg_x(g, eigen(g, lambda h: topgevel_(h, 84, 744, 864, 0, 8, 1.43)), a, (0, 0), (0, u))
    y = vleugel_y; schubdak(g, [(0, 86, y(0)), (0, -266, y(0)), (-84.6, -266, y(84.6)), (-84.6, 86, y(84.6))], 6.4, 5); schubdak(g, [(0, 86, y(0)), (84.6, 86, y(84.6)), (84.6, 22, y(84.6)), (58, 22, y(58)), (51.7, 3, y(51.7)), (2.1, -38, y(2.1)), (67, -266, y(67)), (0, -266, y(0))], 6.4, 5)
    for s in (-1, 1):
        for u in (82, -262): g.draai(s*83, 868, 2, [(0, -1), (2, .6), (5, .2), (7, 1), (14, .4), (16, 1.2), (20, .8), (24, -1), (28, -1.6)], u, mat=HOUT)
        s < 0 and lig_(g, -78, 860, 258, 864, -80, -77)
    dw(g, 0, lambda h: kruin(h, 44, 262, 738)); return g.b.d


# ---- Het geheel ----
def hal(g, n=7, snee=0):
    """De hal met n vakken; bij een doorsnede zonder vleugels: het dak loopt links door tot de buitenwand en houdt rechts op bij de zaagsnede."""
    X = [XC+VAK*(i-n/2) for i in range(n+1)]; pc = XC-VAK*n/2-81; xa, xb = (pc-4, XC+VAK/2+3) if snee else (pc+84.6, 2*XC-pc-84.6); Xs = X[:-1] if snee else X; z = lambda x: 2*XC-x
    C = [(a+e)/2 for a, e in zip(Xs, Xs[1:])]
    for c in C: leg_x(g, travee(g.H), 0, (0, 0), (c, 0)); not snee and vaandel(g, c, 24, 742, .97)
    for x in Xs: stijl_(g, x); spant(g, x); goothoek(g, x)
    for c in C: abs(c-XC) > 1 and borstwering(g, c-44, c+44)
    # het grote dak, met gaten voor de puntgevels en de toren
    if snee: L, La, Lb, Lc, Ld = xa, xa, xa, xa, xa
    else: L, La, Lb, Lc, Ld = (pc+q for q in (2.1, 51.7, 58, 67, 67))
    r = (lambda x: xb) if snee else z; G = [[(c, -35, 750), (c-41, 3, 816), (c+41, 3, 816)] for c in C]
    schubdak(g, [(L, -38, NOK), (r(L), -38, NOK), (r(La), 3, voor(-3)), (La, 3, voor(-3))], 6.4, 5, G); a = [Lb, *[c+s*46.6 for c in C for s in (-1, 1)], r(Lb)]; b = [La, *[c+s*41 for c in C for s in (-1, 1)], r(La)]
    for i in range(0, len(a), 2): schubdak(g, [(b[i], 3, voor(-3)), (b[i+1], 3, voor(-3)), (a[i+1], 22, 825), (a[i], 22, 825)], 6.4, 5) if a[i+1]-a[i] > 3 else None
    schubdak(g, [(L, -38, NOK), (r(L), -38, NOK), (r(Lc), -266, achter(266)), (r(Lc), -300, achter(300)), (Lc, -300, achter(300)), (Lc, -266, achter(266))], 9, 7, [[(XC-47, -210, achter(210)), (XC+47, -210, achter(210)), (XC+47, -301, achter(301)), (XC-47, -301, achter(301))]])
    leg_x(g, eigen(g, lambda h: kruin(h, L+4, r(L)-(.2 if snee else 4), 740)), 0, (0, 0), (0, -38))
    x0, x1 = xa+(4 if snee else 12), xb-(0 if snee else 12); w = X[0]-24; boogwand(g, w)
    if not snee: leg_x(g, eigen(g, lambda h: boogwand(h, w-XC)), 0, (0, 0), (XC, 0), sx=-1)
    achterwand(g, w-(54 if snee else 1), xb if snee else z(w)+1, [(XC, 15)]+([] if snee else [(XC-VAK*3+13, 11), (XC+VAK*3-13, 11)])); aanbouw(g, *((xa+6, xb+30) if snee else (X[0]+12, z(X[0]+12))))
    for a, b_, c, d in ((176, 810, 184, 817), (277, 849, 284, 854)): lig_(g, a, b_, c, d, x0, x1)
    f0, f1 = (x0, x1) if snee else (pc+60.3, z(pc+60.3)); vloer_(g, (f0, f1), -12, 284); [lig_(g, D-3, 953, D+3, 960, x0, x1) for D in (0, 90, 180, 281)]
    # een lange tafel met banken in de hal, en banken langs de wanden van de aanbouw
    t0, t1 = (XC-150, XC-60) if snee else (XC-265, XC+275); lig_(g, 118, 921, 144, 923.6, t0, t1); [lig_(g, D-4, 934, D+4, 936, t0, t1) for D in (108, 154)]
    for x in np.arange(t0+8, t1-2, 40).tolist(): bk(g, (x-1.6, 923.8, x+1.6, 949.8), -122, -125); bk(g, (x-1.6, 923.8, x+1.6, 949.8), -137, -140); [bk(g, (x-1.4, 936.2, x+1.4, 949.8), -D+3, -D-3) for D in (108, 154)]
    for D in (190, 271): [lig_(g, D-5, 933, D+5, 935.4, p, q_) for p, q_ in ((max(x0+16, XC-241), XC-51), (XC+51, min(x1, XC+241))) if q_-p > 20]
    leg_x(g, toren(g.H, 0 if snee else 1), 0, (0, 0), (XC, 0)); portaal(g)
    return X, pc, xa, xb


def portaal(g):
    """De achteringang onder de toren: vier zware stijlen met planken ertussen, een luifel en een trap."""
    for s in (-1, 1):
        for D in (276, 302): bk(g, (XC+s*50-5, 852, XC+s*50+5, 949.8), -D+5, -D-5); bk(g, (XC+s*50-6.4, 920, XC+s*50+6.4, 926), -D+6.4, -D-6.4); bk(g, (XC+s*50-6.4, 872, XC+s*50+6.4, 877), -D+6.4, -D-6.4)
        dw(g, XC+s*50, lambda h: [delen_(h, (281.2, 878, 296.8, 949.6), 4, 1, 2), bk(h, (281.2, 852, 296.8, 871.8), 2, -2)]); b = XC+s*36; [bk(g, (b-9, a, b+9, e), -300, -303, HOUT, [box(b-9, a, b+9, e).buffer(-3, join_style=2)]) for a, e in ((872, 910), (911, 949.6))]; bk(g, (b-8, 873, b+8, 948), -301, -302, NOTEN)
    bk(g, (XC-58, 846, XC+58, 851.8), -262, -312); bk(g, (XC-45, 852, XC+45, 871.8), -300, -304); bk(g, (XC-60, 841.6, XC+60, 845.8), -300, -316)
    for i in range(7): plak(g, box(XC-32, 316, XC+32, 324+i*8.4), 950.4+i*5.7, 950.2+(i+1)*5.7 if i < 6 else GR_, N)
    [plak(g, unary_union([box(XC+s*37-4, 316, XC+s*37+4, 372), Point(XC+s*38, 374).buffer(7, quad_segs=5)]), 960, GR_, N) for s in (-1, 1)]


def fig_1(g):
    X, pc, xa, xb = hal(g); T = unary_union([box(pc-68, -78, pc+68, 258), box(2*XC-pc-68, -78, 2*XC-pc+68, 258), box(pc, -13, 2*XC-pc, 285), box(XC-62, 270, XC+62, 316)])
    leg_x(g, vleugel_(g.H), 0, (0, 0), (pc, 0)); leg_x(g, vleugel_(g.H), 0, (0, 0), (2*XC-pc, 0), sx=-1); onderbouw(g, T); stoep(g, XC)
    for x in (pc, 2*XC-pc): vaandel(g, x, 84, 738, 1.44, 15)
    for s in (-1, 1):
        x = XC+s*359
        for i in range(6): plak(g, box(x-13, 285, x+13, 293+i*8), 950.4+i*6.6, 950.2+(i+1)*6.6 if i < 5 else GR_, N)
    plak(g, T.buffer(46, join_style=2), GR_+.2, GR_+6, GROND)


def fig_1b(g):
    h = Gevel(Bouw(), g.H); h.b.X = 9e3; X, pc, xa, xb = hal(h, 3, 1); T = unary_union([box(xa, -13, xb+40, 285), box(XC-62, 270, XC+62, 316)]); onderbouw(h, T)
    wandvlak(h, (xa+6, -178.), (xa+6, 0.), lambda q, l: (zijde(q, l), delen_(q, Polygon([(l, 814.4), (l-38, 748.6), (0, 806), (0, 829), (l, 829)]), 6, -1, 2)))
    for x in Xpaal(X, xb): [bk(h, (x-3, 960.4, x+3, 1000), -D+3, -D-3) for D in (0, 90, 180, 281)]
    # het kopse hout van alles wat bij de zaagsnede is afgezaagd
    n = 39; K = [(-12+296*i/n+.3, 950.2, -12+296*(i+1)/n-.3, 952.2) for i in range(n)]+[(D-2.8, 953.2, D+2.8, 959.8) for D in (0, 90, 180, 281)]+[(176.2, 810.2, 183.8, 816.8), (277.2, 849.2, 283.8, 853.8)]
    dw(h, xb-.25, lambda q: [bk(q, k, .4, 0, KOPS) for k in K]); plak(h, box(xa-10, -40, xb, 380), GR_+.2, GR_+6, GROND); leg_x(g, knip_x(h.b.d, xa-10, xb), -90, (xb, 0), (890, 0), 157-K_207*NOK, K_207)


def Xpaal(X, xb): return [x for x in X if x < xb]


def fig_1a(g):
    """De plattegrond als een laag opgetrokken bouwwerk: onderbouw, vloer, wanden, stijlen, de tafel, de banken en de trappen."""
    c = 392.5; m = lambda a, b: [(a, b), (2*c-b, 2*c-a)]; F = 4.; T = unary_union([box(p, 334, q, 508) for p, q in m(132, 216)]+[box(200, 324, 585, 476), box(363, 311, 422, 330)]); bk(g, T, F, 0, N); bk(g, T.buffer(-2, join_style=2), F+.5, F-.5, NOTEN)
    w = lambda x0, y0, x1, y1, h=14: (bk(g, (x0, y0, x1, y1), h, F-1), bk(g, (x0+.2, y0+.2, x1-.2, y1-.2), h+.3, h-.3, KOPS)); st = lambda x, y, r, h=14: (bk(g, Point(x, y).buffer(r, quad_segs=5), h, F-1), bk(g, Point(x, y).buffer(r-.2, quad_segs=5), h+.3, h-.3, KOPS)); r_ = lambda x0, y0, x1, y1, h=8: bk(g, (x0, y0, x1, y1), h, F-1)
    for d in (0, 1):
        f = lambda x0, x1: (x0, x1) if not d else (2*c-x1, 2*c-x0)
        def W(x0, y0, x1, y1, h=14): a, e = f(x0, x1); w(a, y0, e, y1, h)
        def R(x0, y0, x1, y1, h=8): a, e = f(x0, x1); r_(a, y0, e, y1, h)
        for y in (339, 373, 402, 431, 461): W(140, y, 146, y+8)
        W(140, 491, 152, 500); W(196, 491, 206, 500); W(140, 339, 152, 347); W(196, 339, 206, 377)
        for a, e in ((347, 373), (381, 402), (410, 431), (439, 461), (469, 491)): R(142, a, 145.4, e, 9); [W(142, a+(e-a)*t-.9, 145.4, a+(e-a)*t+.9, 12) for t in (.33, .67)]
        for y in (341, 494): R(152, y, 196, y+3.4, 9); [W(152+44*i/5-.9, y, 152+44*i/5+.9, y+3.4, 12) for i in range(1, 5)]
        R(202, 468, 205.4, 491, 9); W(202, 462, 220, 465, 9); W(214.6, 461, 221, 469)
        W(206, 374, 238, 378.4); W(250, 374, 378, 378.4); W(222, 326, 226, 374); W(267, 330, 271, 374); W(222, 324, 372, 330); W(366, 311, 372, 324); W(366, 311, 381, 316); W(372, 324, 381, 330); W(378, 376, 382, 381); R(206, 355, 222, 357)
        for y in (339, 366): W(367.4, y-2, 371.4, y+2)
        for y in (394.6, 447): a, _ = f(203.4, 203.4); st(a, y, 3.4)
        for x in (268, 319, 370): W(x-3.4, 461.6, x+3.4, 468.4, 9); a, _ = f(x, x); st(a, 465, 2.4)
        for a, e in ((221, 264.6), (271.4, 315.6), (322.4, 366.6)): R(a, 463.4, e, 466.6, 9)
        for y in (333, 340.4, 363, 370): R(273, y-1.8, 366, y+1.8, 7)
        for i in range(7): a, e = f(207, 220); bk(g, (a, 318+i*5.4, e, 355), F*(i+1)/7, 0, N)
    bk(g, (260, 393, 530, 406), 9, 8); [bk(g, (x, 394.4, x+1.4, 404.6), 8, F) for x in range(264, 528, 26)]
    q = 2*c; [bk(g, (x-2, 338, x+2, 371), 8, F-1) for x in (q-222-6,)]; [st(530, y, 3, 9) for y in (343, 350)]
    for i in range(6): bk(g, (381, 288+i*6.4, 411, 326), F*(i+1)/6, 0, N)
    bk(g, unary_union([box(377, 284, 415, 288), Point(377, 288).buffer(4, quad_segs=5), Point(415, 288).buffer(4, quad_segs=5)]), .6, 0, N)
    for i in range(6): b = 55-i*4.8; bk(g, (c-b, 470, c+b, 508-i*5), F*(i+1)/6+.1, 0, N)


@blad(B_207, 'Wijnhal', (-26, 14), 1117)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_1a, fig_1b): f(g)
