"""Gugel, plaat V.20: ijzeren kolommen enz. Gietijzeren kolommen, gesmede venstervullingen en muurankers."""
from i_54_kandelaren import *
from smeed import rol_, vloei_

B_55 = '088L'
VIER_, DWARS_, ACHT_ = (0, 90, 180, 270), (45, 135, 225, 315), tuple(range(0, 360, 45))


# ---- Gereedschap: gietijzeren kolommen ----
def zuil(g, c, P): draai_54(g, c, 0, P, STAAL)


def wang_55(g, c, U0, X1, doe, hoeken=VIER_):
    """De twee schuine vlakken onder een holle dekplaat: doe(h, s) tekent in de maten van het vooraanzicht; in het midden ligt het vlak op U0 en op afstand X1 van de as op diepte X1."""
    t = math.atan((X1-U0)/X1); p, q = math.cos(t), math.tan(t)

    def kant(h):
        for s in (-1, 1): h.b.d.append({'g': stuk_54(h.H, lambda f: doe(f, s)), 'm': [round(v, 5) for v in (1, s*math.sin(t), 0, 0, -s*q, p, 0, s*q*c-U0, 0, 0, 1, 0)]})
    om_54(g, c, 0, hoeken, kant)


def dek_55(g, c, A, mid, ch, P):
    """Een dekplaat met vier holle zijden en afgesneden hoeken: A is de halve breedte op de hoeken, mid die in het midden; P = [(uitsprong, y), ...] van boven naar beneden."""
    k = [(-(A-ch)*(1-i/8), A-(A-mid)*(1-(1-i/8)**2)) for i in range(9)]; L = [(x, y) for x, y in k[::-1]]+[(-A, A-ch)]+[(-y, -x) for x, y in k[1:]]; L += [(x, -y) for x, y in L[::-1][1:]]; weg = [(x, -y) for x, y in L]+[(-x, -y) for x, y in L[::-1][1:-1]]
    q = omtreklijn(P)[::-1]; i = min(v for v, _ in q)-.4; g.zet(STAAL, 5, [round(v, 2) for x, y in weg for v in (c+x, y)], 1, [round(v, 2) for a, b in [*q, (i, q[-1][1]), (i, q[0][1])] for v in (a, g.H-b)])
    vol = Polygon(weg).buffer(i+.25, join_style=2); g.zet(STAAL, 2, round(g.H-q[0][1], 2), round(g.H-q[-1][1], 2), [round(v, 2) for x, y in list(vol.exterior.coords)[:-1] for v in (c+x, y)])


def bladrij(g, c, P, y0, y1, b, n, draai=0, top=1.6, lobben=3, dik=.9, cel=.5, tip=1):
    """Een rij acanthusbladen van voet y0 naar top y1 op het silhouet P, dat bij de top naar buiten mag zwaaien."""
    omkleed(g, c, 0, P, min(y0, y1), max(y0, y1), lambda k: akant(k, c, y0, y1, b, lobben, top, tip, tanden=4), n, cel, None, draai, 0, STAAL, 0, .25, dik=dik)


def rozetten(g, c, y, r, R, n, top=1.7):
    """Kleine rozetten met een rand om een ronde trommel."""
    def maak(k):
        k.vorm(Point(c, y).buffer(r*1.16), .5, .3, .3); k.streng([(c+r*1.08*math.cos(q), y+r*1.08*math.sin(q)) for q in (math.pi*i/16 for i in range(33))], r*.2+.3, top*.8, .3)
        for i in range(6): q = math.pi*i/3; k.bol(c+r*.56*math.sin(q), y-r*.56*math.cos(q), r*.3, r*.34, top*.9, math.degrees(q), .3)
        k.bol(c, y, r*.26, r*.26, top*1.3)
    omkleed(g, c, 0, [(R, y-r*1.5), (R, y+r*1.5)], y-r*1.3, y+r*1.3, maak, n, .3, R, 0, 0, STAAL, 0, .2)


def haak(g, c, hoeken, P, dik, half, eind=.6):
    """Een omkrullend blad in het staande vlak door de as: P = [(afstand tot de as, y), ...] van voet naar top, `half` de halve breedte."""
    Q = vloei(P, 6); xs, ys = [x for x, _ in Q], [y for _, y in Q]; m = dik+1
    def maak(k):
        D, T = k.langs(Q); b = dik/2*(1-.35*T); q = 1-(D/b)**2; w = half*(.72+.28*np.sin(math.pi*np.clip(T/.75, 0, 1)))*np.where(T > .72, 1-(1-eind)*((T-.72)/.28)**2, 1); k.op(np.where(q > 0, w*np.clip(q, 0, 1)**.35, 0))
    plastiek(g, c, 0, hoeken, (min(xs)-m, min(ys)-m, max(xs)+m, max(ys)+m), maak, .4, STAAL, .3, rond_=0)


def achthoek(g, c, lagen): romp(g, c, 8, lagen, STAAL)


def panelen(g, c, w, y0, y1, rand, dik=1., vul=None, onder=None, boven=None):
    """Achtkante schacht met op elke zijde een verdiept paneel; w is de halve breedte."""
    f = w*.4142; romp(g, c, 8, [(w-dik, y0), (w-dik, y1)], STAAL)

    def zijde(h):
        p = box(c-f, y0, c+f, y1).difference(box(c-f+rand, y0+(boven or rand), c+f-rand, y1-(onder or rand))); glad(h, lambda: plaatje(h, p, dik, w-dik/2)); vul and vul(h, f-rand, w-dik)
    om_54(g, c, 0, ACHT_, zijde)


def kapiteel_55(g, c, A, mid, ch, dek, bel, U0, vol, laag, hoek, b=1.5, midden=None):
    """Kapiteel met een holle dekplaat, hoekvoluten op S-vormige stengels en acanthusbladen.
    vol = (x, y, straal, y van het hartkrulletje); laag en hoek = (P, y0, y1, breedte, aantal, draai, lobben)."""
    dek_55(g, c, A, mid, ch, dek); zuil(g, c, bel); xv, yv, rv, ym = vol

    def stengel(h, s):
        q = rol_(c+s*xv, yv, rv, s, 90, 1.45, .2); w = [(c+s*4.4, ym-2.6), (c+s*2.6, ym-3.6), (c+s*1.6, ym-1.8), (c+s*3.2, ym), *([(c+s*(3.2+(xv-3.2)*t), ym+(yv-rv-ym)*(1-(1-t)**e)) for t, e in ((.25, .9), (.5, 1.25), (.75, 1.8))])]
        p = vloei([*w, q[0]], 7)+vloei(q, 2)[1:]; staaf_44(h, p, b, b*.72, 0, 1, 1.2); plaatje(h, LineString(p).buffer(b*.9, quad_segs=6), 2.4, -1.15); bol(h, c+s*xv, yv, rv*.3, rv*.3, hoog=b*1.5, uit=0, mat=STAAL)
    wang_55(g, c, U0, xv+rv*.8, stengel)
    for L in (laag, hoek): L and bladrij(g, c, L[0], *L[1:4], L[4], L[5], 2, L[6], .9, .4)
    midden and om_54(g, c, 0, VIER_, midden)


def waaier_55(h, c, y, l, u, n=5, wijd=62, b=.34):
    """Een staand palmetje voor de kelk."""
    h.samen(lambda: [bloemblad(h, c, y, l*(1-.24*abs(t)), l*b, t*wijd, l*.17, u, .6, STAAL, .62) for t in (2*i/(n-1)-1 for i in range(n))])


# ---- Figuur 1: venstervulling in een segmentboog ----
def rozet_1(g, x, y, r=9.6):
    """Een ronde rozet met een knoppenrand op een kruising."""
    def maak(k):
        k.vorm(Point(x, y).buffer(r), .8, .6, .4); k.streng([(x+r*.88*math.cos(q), y+r*.88*math.sin(q)) for q in (math.pi*i/16 for i in range(33))], 1.5, 1.7, .4); k.streng([(x+r*.42*math.cos(q), y+r*.42*math.sin(q)) for q in (math.pi*i/12 for i in range(25))], 1.4, 1.9, .4)
        [k.bol(x+r*.66*math.cos(q), y+r*.66*math.sin(q), 1.15, 1.15, 2) for q in (math.pi*i/5 for i in range(10))]; k.bol(x, y, 1.9, 1.9, 2.8)
    plaatje(g, Point(x, y).buffer(r, quad_segs=9), 4, 0); klei_b(g, (x-r-1, y-r-1, x+r+1, y+r+1), 1.95, maak, .42, STAAL)


def bladrozet(g, x, y, r=11, d=0, hol=1.2, dik=0., kort=.86, b=.52):
    """Een gekartelde rozet van vier grote en vier kleine bladen; tweezijdig."""
    def maak(k):
        for i in range(8):
            a = math.pi*i/4+math.radians(d); l = r if i % 2 == 0 else r*kort; w = lambda e, t: (x+t*math.sin(a+e), y-t*math.cos(a+e)); blaadje(k, [w(0, 1), w(0, l)], r*b, 1.6+dik, .5+dik, .5, .6)
            [k.bol(*w(s*.27, l*.74), r*.12, r*.12, 1.5+dik) for s in (-1, 1)]
        k.bol(x, y, r*.2, r*.2, 2.8+dik); hol and k.streng([(x+r*.3*math.cos(q), y+r*.3*math.sin(q)) for q in (math.pi*i/8 for i in range(17))], 1, 2+dik, .4)
    dubbel_54(g, (x-r-1.5, y-r-1.5, x+r+1.5, y+r+1.5), maak, .42)


def fig_1(g):
    c, X, Y = 312.7, (231, 312.7, 394.4), (168.4, 251, 334); L, R = 149.4, 476; M = 601.; r0 = 486.; f = lambda a, r=r0: (c+r*math.sin(math.radians(a)), M-r*math.cos(math.radians(a))); a0 = math.degrees(math.asin((c-149)/r0)); y0 = f(a0)[1]
    # De natuurstenen omlijsting, in blokken
    P = [(0, 1), (.6, 2.6), (3, 3), (3, 4.6), [(3, 4.6), (4.6, 5), (5.6, 7)], (7, 7), (7, 8.6), [(7, 8.6), (9, 5.6), (12, 6.6), (13, 9)], (13, 11), (17, 11)]; lid = [e for q in P for e in (vloei(q, 4) if isinstance(q, list) else [q])]; lid = [e for i, e in enumerate(lid) if not i or e != lid[i-1]]
    boog = lambda a, e, n=8: [f(a+(e-a)*i/n) for i in range(n+1)]; v = .06; blok = [[(149, 349), (149, 279.6)], [(149, 279), (149, 206.6)], [(149, 206), (149, y0+.2), *boog(-a0, -15.2)], boog(-15.2+v, -9.4), boog(-9.4+v, -3.2), boog(-3.2+v, 3.2-v)]
    for w in blok: g.lijst(w, lid, 0, 0, N, 30)
    for w in blok[:5]: g.lijst([(2*c-x, y) for x, y in w[::-1]], lid, 0, 0, N, 30)
    # Het raster; het ijzer ligt terug in de dagkant
    d = len(g.b.d); recht_ = lambda x, y, p, q, d_: g.vlak((x, y, p, q), d_/2, d_/2, STAAL); top = lambda x: M-math.sqrt(r0*r0-(x-c)**2)
    for y in Y: recht_(L, y-1.9, R, y+1.9, 5)
    for x in (L+1.4, R-1.4): recht_(x-1.6, y0+1, x+1.6, 349, 6)
    for x in X: recht_(x-1.7, 130, x+1.7, 334, 4.4)
    for x in (190.2, 271.8, 353.6, 435.2): recht_(x-.9, 142, x+.9, 334, 2.6); smeed_55(g, [(x-1, 143), (x-.7, top(x)+8), (x, top(x)+6.4), (x+.7, top(x)+8), (x+1, 143)], 2.4, .3, .6)
    for y in (209.7, 292.5): recht_(L, y-.9, R, y+.9, 2.6)
    knopen = [(x, y) for x in (190.2, 271.8, 353.6, 435.2) for y in (209.7, 292.5)]
    for x, y in knopen:
        for s in (-1, 1):
            for t in (-1, 1): plaatje(g, LineString([(x+s*7, y+t*7.2), (x+s*40, y+t*40.6)]).buffer(1.15, cap_style=2), 1.8, 0)
        bladrozet(g, x, y, 11.6, 45, 1.2, 1.2, .8)
    [rozet_1(g, x, y) for x in X for y in Y]
    # De krulparen langs de dunne staven

    def paar(x, y, k):
        """Twee krullen met een bandje en een gespleten blad; k is het aantal kwartslagen, 0 wijst omlaag."""
        q = lambda P: [[(x+a, y+b), (x-b, y+a), (x-a, y-b), (x+b, y-a)][k] for a, b in P]
        for s in (-1, 1): stang(g, q([(s*(9.5+e), 10.4+h) for e, h in rol_(0, 0, 8.3, 1, 196, 2.25, .1)]), [.7, .9, .9, .85, .8], 0, 1); stang(g, q([(s*.6, 12), (s*1.4, 16), (s*5.4, 22)]), [.8, 1, .7])
        a, b = q([(-3.4, 10), (3.4, 11.8)]); g.vlak((min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])), 1.9, 1.9, STAAL)
    for x in (190.2, 271.8, 353.6, 435.2): [paar(x, y+s*1.9, 0 if s > 0 else 2) for y in Y for s in (-1, 1) if (y, s) != (334, 1)]
    for y in (209.7, 292.5): [paar(x+s*1.7, y, 3 if s > 0 else 1) for x in (L+1.4, *X, R-1.4) for s in (-1, 1) if (x, s) not in ((L+1.4, -1), (R-1.4, 1))]
    # De bekroningen boven de zware stijlen
    for x in X:
        t = top(x)+1.2; smeed_55(g, [(x-1.7, 134), (x-2.4, t+7), *vloei([(x-6, t+4.4), (x-3, t+3.6), (x-1.4, t)], 3), *vloei([(x+1.4, t), (x+3, t+3.6), (x+6, t+4.4)], 3), (x+2.4, t+7), (x+1.7, 134)], 3, 1, 1.6)
        for s in (-1, 1): stang(g, [(x+s*1.6, 158), (x+s*3, 152), (x+s*7, 144.6), (x+s*10.4, 138.6), (x+s*11, 133.4), (x+s*8, 130), (x+s*4.4, 131), (x+s*3.6, 134.8), (x+s*6.4, 136.4), (x+s*7.4, 134)], [1, 1, 1, .9, .7]); stang(g, [(x+s*2, 149), *[(x+s*(9.8+a), 153+b) for a, b in rol_(0, 0, 7.4, 1, 140, 1.7, .12)]], [.8, 1, .9, .8]); stang(g, [(x+s*8, 165.4), *[(x+s*(12+a), 163.4+b) for a, b in rol_(0, 0, 2.6, 1, 220, .9, .3)]], [.8, .8]); knop_55(g, x+s*2.4, 158, 2, 2)
    def hoek_(h):
        stang(h, [(152, 160), (151.6, 154), (152.6, 147.4), (157, 143.6), (162, 145), (164, 149.4), (161.4, 153.4), (157, 152.4), (156.6, 148.8), (159.4, 148)], [.8, 1, 1, .8]); stang(h, [(152, 156), (153.6, 162.4), (157.6, 165.4), (161, 163.6), (160.4, 160.4), (158, 161)], [.8, 1, .8]); stang(h, [(152.4, 345), (151.8, 340), *rol_(157.8, 339.8, 5.2, 1, 190, 1.7, .12)], [.8, .9, .8]); stang(h, [(152, 341), (153.6, 345.4), (157.6, 348.2), (162, 347.6), (163, 344.6), (160.4, 344.4)], [.8, 1, .8])
    om_as(g, c, hoek_); w = g.b.d[d:]; del g.b.d[d:]; g.b.d.append({'g': w, 'm': [1, 0, 0, 0, 0, 1, 0, 10, 0, 0, 1, 0]})


# ---- Figuur 2: halfrond bovenlicht uit Toulouse ----
def fig_2(g):
    c, M, R = 798, 330., 204.; x_ = lambda y, r=R-5: math.sqrt(max(0, r*r-(M-y)**2)); recht_ = lambda x, y, p, q, d_: g.vlak((x, y, p, q), d_/2, d_/2, STAAL)
    cirk = lambda r, n=96: [(c-r*math.cos(math.pi*i/n), M-r*math.sin(math.pi*i/n)) for i in range(n+1)]; glad(g, lambda: [plaatje(g, Polygon([(c-R, 342), *cirk(R)[:49], *cirk(R-5.6)[:49][::-1], (c-R+5.6, 342)]), 9, 0), plaatje(g, Polygon([(c+R, 342), *cirk(R)[48:][::-1], *cirk(R-5.6)[48:], (c+R-5.6, 342)]), 9, 0)])
    g.vlak([(771.6, 115), (824.4, 115), (821.6, 139), (774.4, 139)], 14, 14, N); g.vlak((c-R+3, 330.8, c+R-3, 335.6), 4, 4, STAAL)
    for y, b in ((194.6, 2.2), (305.6, 2.3)): recht_(c-x_(y), y-b, c+x_(y), y+b, 5)
    for x in (716.6, 798, 879.4): recht_(x-2, 163 if x != 798 else 134, x+2, 333, 5)
    for x, y in ((676.4, 194.6), (757.2, 148), (838.8, 148), (919.6, 194.6)): recht_(x-1.3, y, x+1.3, 305, 3.4)

    def cel(x, s, t):
        """Een kwart cel: de grote krul naast een dunne staaf, met een rozet als hart."""
        q = lambda P: [(x+s*a, 250.6+t*b) for a, b in P]; stang(g, q([(-10.6, 0), (-20, -1.2), (-30, -6.6), (-37, -16.4), (-38.6, -27), (-37, -39), (-32, -47.6), (-24, -52.6), (-15, -53.4), (-7, -49.6), (-2.6, -42), (-2.6, -33), (-7, -25.6), (-15, -22), (-22.6, -24.4), (-26.6, -31), (-25.6, -38.6), (-20, -43.4), (-14, -43)]), [.5, 1.6, 1.9, 1.7, 1.6, 1.5]); rozet_1(g, *q([(-13.6, -35.8)])[0], 7)

    def boven(x, s):
        q = lambda P: [(x+s*a, b) for a, b in P]; stang(g, q([(-39, 160), (-36.4, 153), (-28, 144), (-17, 140.4), (-7, 143), (-1.8, 150)]), [1.6, 1.8, 1.6]); rozet_1(g, *q([(-13.4, 172.6)])[0], 7)
        stang(g, q([(-39, 165), (-38, 176), (-33.6, 185), (-26, 190.4), (-17, 191.4), (-8, 187.4), (-3, 179.4), (-3.4, 170), (-9, 162.4), (-16.6, 160), (-23.4, 163.4), (-26.8, 170.6), (-24.6, 177.4), (-19, 180.6), (-14, 180)]), [1.7, 1.8, 1.7, 1.6, 1.5])
    [cel(x, s, t) for x in (676.4, 757.2, 838.8, 919.6) for s in (-1, 1) for t in (-1, 1)]; [boven(x, s) for x in (757.2, 838.8) for s in (-1, 1)]

    def zij(h):
        stang(h, [(715, 165), (714.4, 175), (710, 184.6), (702, 190.6), (692.6, 191.4), (684, 187.6), (679.4, 180), (680.8, 171.6), (687, 167), (694, 168.6), (697, 175), (693.6, 182), (688, 183.4)], [1.7, 1.8, 1.7, 1.6, 1.4]); rozet_1(h, 688.2, 175, 6)
        stang(h, [(644, 260), (640, 265.6), (631, 268.6), (618, 271.6), (609, 278), (605.4, 288), (608.6, 297), (617, 302.4), (627, 302), (635, 296.4), (637, 288), (633.4, 281.6), (624.6, 279), (616, 282.4), (612.4, 289), (615.6, 295.4), (623, 296.6), (628, 292), (626, 287), (620.6, 288)], [1.8, 1.8, 1.7, 1.5, 1.2])
    om_as(g, c, zij); [bladrozet(g, x, y, 13, 0, 1.2, 2.4, .7, .46) for x in (716.6, 798, 879.4) for y in (194.6, 250.6)]; [bladrozet(g, x, 250.6, 13.4, 0, 1.2, .6, .7, .46) for x in (632.6, 963.4)]

    def lelie(x, t):
        q = lambda P: [(x+a, 250.6+t*b) for a, b in P]
        for s in (-1, 1): smeed_55(g, Polygon(vloei(q([(s*.4, -1), (s*3.6, -6), (s*8, -10.6), (s*14, -10.4), (s*14.6, -13), (s*9, -13.4), (s*4.6, -11), (s*2, -6.6), (s*.4, -4)]), 4)).buffer(0), 3, 1, 1.8)
        smeed_55(g, Polygon(vloei(q([(-1.6, -4), (-3.4, -10), (-5.6, -13), (-3, -15.6), (0, -18.6), (3, -15.6), (5.6, -13), (3.4, -10), (1.6, -4)]), 4)).buffer(0), 4, 1.4, 2.4)
    for x in (676.4, 757.2, 838.8, 919.6): [lelie(x, t) for t in (-1, 1)]; knop_55(g, x, 250.6, 2.6, 2.4); [omtrek(g, x-4, x+4, -3.4, 3.4, [(-.4, y-1.8), (0, y-1.4), (0, y+1.4), (-.4, y+1.8)], 1, 1, 0, STAAL) for y in (216, 285)]
    band = lambda x, y, b, h: omtrek(g, x-b, x+b, -4.4, 4.4, [(-.5, y-h), (0, y-h+.5), (0, y+h-.5), (-.5, y+h)], 1, 1, 0, STAAL)
    [band(x, y, 5, 2.8) for x in (716.6, 798, 879.4) for y in (165.4, 224, 277)]; [band(x+s*17, y, 2.6, 4) for x in (676.4, 757.2, 838.8, 919.6) for s in (-1, 1) for y in (194.6, 305.6) if x_(y) > abs(x+s*17-c)+3]; [band(c+s*160.6, 287, 4.6, 3) for s in (-1, 1)]


# ---- Figuur 3: halfrond bovenlicht met een lantaarn ----
def fig_3(g):
    c, M = 556.5, 540.; cirk = lambda r, y, n=72: [(c-r, y), *[(c-r*math.cos(math.pi*i/n), M-r*math.sin(math.pi*i/n)) for i in range(n+1)], (c+r, y)]
    helft_ = lambda r0, r1, y, d: glad(g, lambda: [plaatje(g, Polygon([*cirk(r1, y), *cirk(r0, y)[::-1]]).buffer(0).intersection(box(*b)), d, 0) for b in ((c-220, 300, c, 600), (c, 300, c+220, 600))])
    helft_(193.8, 198.6, 580, 12); helft_(176.2, 181, 573, 8); g.vlak((c-194, 550, c+194, 555.4), 5, 5, STAAL); g.vlak((c-194, 555.2, c+194, 565.6), 2, 2, STAAL)
    for a in (180, 135, 90, 45, 0): k = math.radians(a); y = lambda r: M-r*math.sin(k) if a % 180 else 552.6; rol(g, (c+176*math.cos(k), y(176)) if a % 180 else (c+176*math.cos(k), 552.6), (c+195*math.cos(k), y(195)) if a % 180 else (c+195*math.cos(k), 552.6), 3, 0, .4, [(3, 0), (3, .3), (3.8, .34), (3.8, .44), (1.9, .5), (1.9, .74), (3.8, .82), (3.8, .92), (3, 1)], mat=STAAL)
    klem = lambda h, x, y, a, l=15, b=6.4, d=11: h.b.d.append(({'g': stuk_54(h.H, lambda f: omtrek(f, -b/2, b/2, -d/2, d/2, [(-.8, f.H-l/2), (0, f.H-l/2+.8), (0, f.H+l/2-.8), (-.8, f.H+l/2)], 1, 1, 0, STAAL)), 'm': [round(math.cos(a), 5), 0, round(-math.sin(a), 5), x, 0, 1, 0, 0, round(math.sin(a), 5), 0, round(math.cos(a), 5), round(h.H-y, 2)]}))

    def rank(h):
        # De stengels, krullen en bladen
        for P, R in (([(400, 463), (409, 451), (424, 441), (443, 438), (459, 442), (472, 451), (483, 464), (491, 478)], [2, 2.4, 2.4, 2.2]), ([(397, 466), (391, 480), (390.6, 497), (396, 515), (406, 530), (420, 541), (437, 546.6), (453, 547)], [2, 2.4, 2.4, 2]), ([(452, 547), (468, 545.6), (483, 539), (497, 527), (508, 512), (513.6, 495), (513, 476), (508, 460)], [2, 2.4, 2.4, 2.2]),
                ([(494, 498), (491, 510), (482, 520), (468, 528), (452, 533), (436, 530.6), (421, 519), (411.6, 503), (410.6, 485), (417, 469), (430, 459.6), (446, 457), (461, 461), (471, 472), (474.6, 487), (470.6, 501.6), (460.6, 512.6), (446, 516), (433, 511), (427, 500), (430, 492)], [2.4, 2.6, 2.4, 2.2, 2, 1.7, 1.2]), ([(468, 386), (461.6, 396), (460.6, 409), (465, 423), (473, 438), (482, 451), (489, 465), (493, 478)], [2, 2.3, 2.3, 2.2]),
                ([(466, 390), (474, 384.4), (485, 383.6), (495, 388), (500.6, 397), (500, 407.6), (493, 415.6), (483, 417.4), (474, 412.6), (470, 403.6), (473, 394.6), (481, 390.6), (490, 393), (493.6, 401), (489.6, 408), (482, 408.6), (478.6, 402.6), (482.6, 398.6)], [1.6, 2.2, 2.2, 2, 1.7, 1.2]), ([(501, 432), (502, 424), (507, 416), (509, 406), (506, 397), (503.4, 391.6), (506.4, 388.6), (510.6, 391), (512.4, 398)], [2.6, 2.6, 2.3, 2, 1.6]),
                ([(508, 374.6), (518, 369), (529, 366), (538, 369), (541.6, 377), (538, 385.6), (530, 389.4), (523, 390.6), (522, 397), (521.6, 408), (516, 419), (511.6, 433), (512, 449), (518, 465), (528, 477), (540, 484)], [1.2, 2, 2.2, 2.2, 2, 2, 2.2, 2.2]), ([(538, 374), (534, 368.4), (527, 369.4), (522.6, 376), (525, 382.4), (531.6, 383.6), (536, 379), (533, 373.4), (528.6, 375), (530, 378.6)], [1.4, 1.6, 1.4, 1]), ([(511, 399.6), (522, 399.6)], [1.7, 1.7]),
                ([(515, 470), (517.6, 485), (516.4, 499), (518, 511), (522.6, 518.6), (528.6, 519), (530, 515)], [1.8, 2.2, 2.2, 1.8, 2]), ([(495, 500), (490, 512), (484, 523), (479.6, 534), (485, 542), (493, 547), (500, 546), (501, 542)], [2.4, 2.4, 2, 2.2, 2, 2])): stang(h, P, R, 0, 1, .9)
        for W, b, n, k in (([(402, 460), (412, 452), (430, 446.6), (446, 447.6), (456, 454)], 7, 4, (1,)), ([(404, 464), (416, 460), (428, 455)], 6, 3, (1,)), ([(474, 446), (462, 433), (446, 426), (424, 427.6)], 7, 6, (-1,)), ([(468, 432), (460, 421), (448, 412)], 7, 3, (-1, 1)), ([(470, 434), (466, 422), (466, 409)], 7, 3, (-1, 1)), ([(480, 450), (482, 438), (479, 424)], 7, 3, (-1, 1)), ([(503, 408), (494, 416), (488.6, 426), (490.6, 436)], 7, 3, (-1, 1)),
                ([(472, 474), (466, 464), (456, 459), (454, 463)], 7, 2, (-1, 1)), ([(438, 531), (430, 525), (426.6, 514)], 7, 3, (1,)), ([(436, 532), (422, 530), (406.6, 523)], 7, 3, (-1,)), ([(440, 534), (452, 527.6), (466, 526), (480, 521)], 6, 4, (-1,)), ([(450, 546.6), (430, 545), (405, 541), (391, 537.6), (384.6, 543)], 8, 4, (1,)), ([(396, 468), (397, 484), (401, 497), (406, 495)], 5, 3, (-1,)), ([(526, 369), (512, 376.6), (499, 379)], 7, 3, (-1,)), ([(513, 496), (507, 508), (495, 514)], 5.4, 3, (-1, 1))): blad_55(h, W, b, n, k, 1.7)
        bladrozet(h, 445, 490, 21, 22, 0); [stang(h, [(445+9*math.cos(q), 490+9*math.sin(q)), (445+23.4*math.cos(q), 490+23.4*math.sin(q))], [1.4, .5]) for q in (math.pi*i/4 for i in range(8))]; knop_55(h, 445, 490, 5, 4, 1.4)
        # De drakenkop met zijn oor, het masker en het kroontje
        smeed_55(h, Polygon(vloei([(514, 425.6), (516.4, 430), (513, 435), (508.6, 438), (508.4, 444), (508.6, 450), (505.6, 456), (501, 460), (499.6, 465), (496.4, 464), (497.6, 457), (493, 454.6), (489.6, 451), (492, 446.6), (495, 441), (497, 434), (504, 429), (506, 433.4), (510, 431.6)], 4)).buffer(0), 4, 2.6, 4, 0, 0, [(498.6, 443.6, 1.7, 4)], [([(492, 451.6), (499, 452)], .8)])
        smeed_55(h, Polygon(vloei([(476.6, 494), (481.6, 489), (488, 486.6), (491, 482), (497, 482), (500, 486), (503.6, 490), (507.4, 494), (501.6, 493.6), (498, 497.4), (493, 499.6), (487, 496.4), (482, 494.6)], 4)).buffer(0), 4, 2.6, 4, 0, 0, [(488.6, 490.6, 1.5, 3.8), (498, 489.6, 1.5, 3.8)]); omtrek(h, 486.6, 500.4, -3.6, 3.6, [(-.6, 477.6), (0, 478.2), (0, 483), (-.6, 483.6)], 1, 1, 0, STAAL); [stang(h, [(493.6+s*3, 478), (493.6+s*5, 473), (493.6+s*9, 471.6), (493.6+s*9.6, 475.6)], [1.6, 1.8, 1.6]) for s in (-1, 1)]
        klem(h, 471, 384.6, .42); klem(h, 398, 462, 1.03, 18); klem(h, 453, 550.6, 0, 18, 7, 13)
    om_as(g, c, rank)
    # De lantaarn in de as, met de gaskraan
    zuil(g, c, [(.3, 364), [(.8, 366), (3.6, 369), (6, 372.6)], (8.6, 373.6), (8.6, 375), (5.4, 376), [(5.4, 376), (5, 379), (3.6, 381.4)], [(3.6, 382), (6, 384), (9, 388), (20, 389)], (20, 391), (14.6, 391.6), (13.4, 394), (13, 402), (15.6, 403), (15.6, 405), (22, 405.6), (22, 408.6), (23.4, 409), [(23.4, 414), (29, 416), (32.4, 418.6)], (32.4, 420.4)]); om_54(g, c, 0, [30*i for i in range(12)], lambda h: h.vlak((c+13, 392.4, c+14.8, 402.6), .8, .8, STAAL))
    draai_54(g, c, 0, [(31, 420), [(31, 420), (36.4, 431), (38, 442), (35.4, 455), (28, 466), (22, 470)]], GLAS); zuil(g, c, [(20, 466), (22.6, 469.6), (23, 473), ('t', 473, 477, 22), (15, 477.6), (13.6, 480), (17, 482), ('t', 483, 487, 18), (4.6, 487.6), (4.6, 490), (3, 491), (2.6, 506)])
    om_54(g, c, 0, [45*i for i in range(8)], lambda h: h.b.d.append({'g': stuk_54(h.H, lambda f: [smeed_55(f, Polygon(vloei([(c-7, 470), (c-6, 464), (c-3, 463.6), (c, 458), (c+3, 463.6), (c+6, 464), (c+7, 470)], 4)).buffer(0), 1.4, 1, 1.6)]), 'm': [1, 0, 0, 0, 0, 1, -.85, round(-23.6+.85*(h.H-470), 2), 0, 0, 1, 0]}))
    stang(g, [(554, 490.6), (546, 490.6), (543.6, 493), (547, 500), (549, 511), (547, 525), (541, 538), (532, 546), (521, 547), (510, 544.6)], [2, 2, 2.2, 2.4, 2.4, 2.4, 2.2]); smeed_55(g, [(526.6, 497), (533, 494.6), (536, 491), (542, 490.6), (547, 500), (533, 500), (532, 498.6)], 6, 1, 1.6); stang(g, [(536, 549), (546, 540), (555, 531)], [1.2, 1.2])
    zuil(g, c, [('t', 524, 532, 4), (3, 532), (3, 554), [(3, 554.6), (5, 557), (7, 561)], (7, 566)])


# ---- Figuur 4: kolom op een achtkant voetstuk, met krullen op de onderschacht ----
def ranken_4(k, c, s_=1):
    y0, y1 = 1139.4, 1194; m = 1167
    for s in (-1, 1):
        k.streng(rol_(c+s*4.6, 1143.6, 3.2, -s, 180 if s > 0 else 0, 1.15)[::-1]+vloei([(c+s*1.4, 1146), (c+s*3, 1156), (c+s*8, 1171), (c+s*12, 1183)], 5)[1:]+rol_(c+s*8, 1187, 4.4, s, 24 if s > 0 else 156, 1.3)[2:], 1.9, 1.7, .3)
        for y, x, l, a in ((1186, 1.2, 7, 40), (1179, 1, 7, 46), (1172, .9, 6, 48), (1165, .7, 5, 50)): blaadje(k, [(c+s*x, y), (c+s*(x+l*math.sin(math.radians(a))), y-l*math.cos(math.radians(a)))], 3.2, 1.5, .4, .3)
        for y, l, a in ((1150, 7, 150), (1157, 6.4, 150), (1164, 5.6, 150), (1146, 6, 60)): x = k.W; blaadje(k, [(c+s*x, y), (c+s*(x-l*math.sin(math.radians(a))), y-l*math.cos(math.radians(a)))], 3.4, 1.5, .4, .3)
        blaadje(k, [(c+s*k.W, 1190), (c+s*(k.W-2.6), 1183)], 3, 1.4, .4, .3)
    k.streng([(c, 1192), (c, 1158)], 1.3, 1.2, .3, .8); blaadje(k, [(c, 1163), (c, 1154)], 3.4, 1.7, .4, .3); k.streng([(c-k.W, 1141), (c-k.W, 1170)], 1.4, 1.1, .3); k.streng([(c+k.W, 1141), (c+k.W, 1170)], 1.4, 1.1, .3)


def rank_55(k, c, y0, y1, b, n, top=1.5):
    """Een slingerende rank met bladen in een staand paneel."""
    h = (y1-y0)/n; k.streng([(c+b*.34*math.sin(math.pi*i/8), y1+(y0-y1)*i/(8*n)) for i in range(8*n+1)], 1.2, top*.8, .3)
    for i in range(n):
        s = 1 if i % 2 == 0 else -1; y = y1-h*(i+.5)
        for a, l in ((-70, .62), (-22, .8), (26, .72)): t = math.radians(a); x0 = c+s*b*.26; blaadje(k, [(x0, y), (x0-s*b*l*math.cos(t), y-b*l*math.sin(t)*1.1)], b*.36, top, .4, top*.25)
        k.bol(x0, y, b*.13, b*.13, top*1.25)


def fig_4(g):
    c = 121; kapiteel_55(g, c, 31, 23.4, 5, [(0, 573), (0, 574.8), [(-.6, 575.2), (-2.6, 577.4), (-4, 580)], (-5, 580), (-5, 582)], [(19, 580), [(19, 582), (16.4, 588), (14.6, 598), (14, 612), (14, 628)]], 17.4, (18, 586.4, 6.6, 597), ([[(17.6, 603), (16, 610), (14.8, 618), (14.3, 628)]], 628, 603.6, 15, 4, 0, 3), ([[(19.6, 600), (17.6, 606), (16, 614), (14.6, 628)]], 628, 600.6, 17, 4, 45, 4), 1.5, lambda h: [bloem(h, c, 577.4, 4.6, 6, 22, STAAL, 2), waaier_55(h, c, 595, 11, 17.4)])
    haak(g, c, DWARS_, [(15.4, 612), (18, 604), (22.4, 598.6), (26, 599.4), (26, 602.4), (24, 603)], 3, 5)
    zuil(g, c, [(14, 627.6), ('t', 627.6, 632, 16.4), (14, 632), (14, 640.6), ('t', 640.6, 645.4, 17), (15, 645.4), (13.6, 647.4)]); rozetten(g, c, 636.4, 3.4, 14, 6)
    schacht_(g, c, 1112, 646, 17, 13.7, 0, 16, .11, 0, 1108.6, 650, 0, 0, STAAL)
    zuil(g, c, [(17, 1111), (18, 1113.4), ('t', 1113.4, 1121.4, 20.4), (17.4, 1121.4), (17.4, 1129.6), ('t', 1129.6, 1137, 20.6), (17.4, 1137), (17.4, 1256), (18.4, 1256), [(18.4, 1256), (19, 1259), (21, 1261)], (21, 1262.6), (20.4, 1262.6), (20.4, 1271)]); rozetten(g, c, 1125.6, 4, 17.4, 6)
    P = [(17.4, 1137), (17.4, 1256)]; omkleed(g, c, 0, P, 1138.6, 1195, lambda k: ranken_4(k, c), 4, .5, 17.4, 0, 0, STAAL, 1, .3); w = Bouw(); w.X = 9e3; f = Gevel(w, g.H); omkleed(f, c, 0, P, 1138.6, 1195, lambda k: ranken_4(k, c), 4, .5, 17.4, 45, 0, STAAL, 1, .3); g.b.d.append({'g': w.d, 'm': [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, -58]})
    achthoek(g, c, [(20.6, 1270), [(21.4, 1270), (25, 1272.4), (29.4, 1274.4)], (29.4, 1277.4), [(28, 1277.6), (24.4, 1280.4), (21.6, 1283.4)], (20.6, 1285)]); panelen(g, c, 20.6, 1285, 1425.6, 2.4, 1.1, lambda h, b, u: klei_b(h, (c-b, 1287.6, c+b, 1423), u, lambda k: rank_55(k, c, 1289, 1422, b*1.7, 12), .6, STAAL))
    achthoek(g, c, [(21, 1425), (21, 1427), (22.6, 1427.4), (22.6, 1430), (21.4, 1430.4), (21.4, 1431.4), ('t', 1431.4, 1435, 23), (22, 1435), (22, 1437), [(22, 1437), (24.6, 1438), (26.6, 1441.6)], (26.6, 1443.4)]); panelen(g, c, 26.4, 1443, 1475.6, 3, 1, None, 4, 4); achthoek(g, c, [(26.6, 1475.4), (28, 1476.4), (28, 1492)])


# ---- Figuur 5: kolom met maskers, een golfband en een getorste onderschacht ----
def masker_5(h, c, y, l, u): kop(h, c, y, l, u, 'blad', STAAL, .5, 0)


def fig_5(g):
    c = 210
    kapiteel_55(g, c, 32.4, 24, 5.6, [(0, 641), (0, 642.6), [(-.4, 643), (-3, 645.6), (-4.6, 648.6)], (-5.6, 649), (-5.6, 651.4)], [(19.6, 648), [(19.6, 651), (16.8, 658), (14.4, 668), (13.8, 680), (13.8, 691)]], 17.6, (20, 657, 6, 668), ([[(18.6, 668.6), (16.2, 673), (14.6, 681), (14, 691)]], 691, 669, 15, 4, 0, 3), ([[(19, 668), (16.6, 674), (14.8, 682), (14.2, 691)]], 691, 668, 15, 4, 45, 3), 1.5, lambda h: masker_5(h, c, 655, 15, 17)); haak(g, c, DWARS_, [(15.6, 678), (18.4, 670), (24, 664.6), (28.4, 664), (30.6, 667)], 3, 5)
    zuil(g, c, [(14, 690), ('t', 690, 695.6, 16.4), (13.8, 695.6), (13.8, 705.4), ('t', 705.4, 711.4, 16.8), (14.6, 711.4), (13.6, 713.6)]); golfband(g, c, 696.4, 704.8, 13.8, 8)
    schacht_(g, c, 1104, 712, 17, 13.4, 0, 20, .1, 0, 1088, 715, 0, 0, STAAL)
    zuil(g, c, [(17.4, 1090), [(17.4, 1090), (19, 1097), (18.6, 1104)], (19.4, 1104), ('t', 1105, 1110, 19), ('t', 1110, 1115.6, 21), (17.4, 1115.6), (17.4, 1129), (18.6, 1129), [(18.6, 1131.6), (21, 1133.6), (23, 1137)], ('t', 1137.4, 1143, 25), (20, 1143.6), (17.6, 1146), (17.6, 1152), ('t', 1152, 1155.6, 19.6), (17.6, 1155.6), (17.6, 1161), (21, 1162), ('t', 1162.6, 1167.6, 25.4), [(22.6, 1167.8), (20, 1172), (18, 1174)], (17.6, 1176), (17.6, 1185.4), ('t', 1185.4, 1191, 20.6), (18, 1191), (18, 1288), (19.6, 1288), (19.6, 1291), (17.4, 1291.6), [(17.4, 1291.6), (19, 1298), (20.6, 1306)], (20.6, 1316), (24, 1316), ('t', 1316.4, 1322.6, 30), [(27, 1323), (24, 1326), (23, 1330)], (23, 1440.6), (24.6, 1441), [(24.6, 1441), (28.6, 1443), (30, 1448.4)], (30, 1492)])
    golfband(g, c, 1117, 1128, 17.4, 8); bladrij(g, c, [[(19, 1086), (18.8, 1094), (19, 1104)]], 1104, 1086.4, 13, 8, 0, 1.8, 2, .8, .4); haak(g, c, ACHT_, [(18.6, 1094), (19.4, 1088), (22, 1084.6), (24, 1086), (23.4, 1088.4)], 2.4, 3.4)
    omkleed(g, c, 0, [[(22.4, 1137), (24.6, 1140), (22.6, 1143.6), (20, 1146)]], 1137.6, 1146, lambda k: k.vorm(u_vorm(c, 1137.6, 1145.8, k.W*1.7), 1.3, 1.6, .3), 18, .45, 23, 0, 0, STAAL, 0, .25)
    omkleed(g, c, 0, [[(23.4, 1167), (21, 1171), (18.6, 1174.4)]], 1167, 1174.4, lambda k: k.vorm(u_vorm(c, 1167, 1174.2, k.W*1.7), 1.3, 1.6, .3), 16, .45, 21, 0, 0, STAAL, 0, .25)

    def spiraal(k):
        W = k.W; L = lambda x: vloei([(c+x+(1238-y)*.5, y) for y in (1180, 1210, 1240, 1270, 1300)], 3)
        for m in (-6, -4, -2, 0, 2, 4, 6):
            x = m*W; k.vorm(LineString(L(x)).buffer(2.9), 1.3, 1, .3); k.groef(L(x), 1.6, .9, .3, 0)
            for i in range(9):
                y = 1184+i*13; X = c+x+W+(1238-y)*.5; k.streng(vloei([(X+3.4*math.sin(math.pi*j/3+i*math.pi), y+13*j/3) for j in range(4)], 3), 1.1, .9, .3); s = 1 if i % 2 else -1
                for a in (-150, -100, -45): t = math.radians(a); blaadje(k, [(X, y+6), (X+s*7*math.cos(t), y+6+7*math.sin(t))], 3, 1.5, .4, .3)
                k.bol(X-s*3, y+3, 1.6, 1.6, 1.4)
    omkleed(g, c, 0, [(18, 1191), (18, 1288)], 1191.6, 1287.6, spiraal, 4, .55, 18, 0, 0, STAAL, 1, .3)
    omkleed(g, c, 0, [[(17.4, 1291.6), (19, 1298), (20.6, 1306)], (20.6, 1310)], 1295, 1307.6, lambda k: [blaadje(k, [(c+s*k.W, 1307.4), (c+s*k.W, 1295.6)], k.W*1.5, 1.6, .4, .5, .4) for s in (-1, 1)]+[blaadje(k, [(c, 1307.4), (c, 1296)], k.W*1.5, 1.8, .4, .5, .4)], 9, .45, 20, 0, 0, STAAL, 1, .25)
    omkleed(g, c, 0, [(23, 1328), (23, 1346)], 1331, 1343.6, lambda k: [k.vorm(box(c-k.W-1, 1331, c+k.W+1, 1332.8), 1.2, .6, .4), k.vorm(box(c-k.W-1, 1342.2, c+k.W+1, 1344), 1.2, .6, .4)]+[blaadje(k, [(c, 1342), (c+a*k.W, 1334-b)], k.W*.62, 1.4, .4, .3) for a, b in ((-.7, -2), (0, 0), (.7, -2))], 14, .45, 23, 0, 0, STAAL, 1, .25)


def golfband(g, c, y0, y1, R, n):
    """Een lopende hond om een ronde band."""
    h = y1-y0; m = (y0+y1)/2

    def maak(k):
        for j in (-1, 0, 1):
            x = c+2*k.W*j; k.streng(vloei([(x-k.W*1.5, y1-h*.1), (x-k.W*.8, y1-h*.16), (x-k.W*.3, m), (x+k.W*.15, y0+h*.14)], 4)+rol_(x+k.W*.25, m-h*.02, h*.34, 1, 90, 1.1)[1:], h*.2, h*.15, .3, h*.13)
    omkleed(g, c, 0, [(R, y0-1), (R, y1+1)], y0, y1, maak, n, .4, R, 0, 0, STAAL, 1, .25)


# ---- Figuur 6: gladde kolom met bladkelk, schijf en achtkante voet ----
def fig_6(g):
    c = 300
    kapiteel_55(g, c, 22, 17.4, 4, [(-3.4, 790), [(-3.4, 790), (-3, 792.4), (-1, 794)], ('t', 794, 797, 0), (-2.4, 797), [(-2.4, 797), (-4, 799.4), (-4.6, 801)]], [(12.6, 800), [(12.6, 800), (11.4, 810), (10, 822), (9.4, 838)]], 11.6, (14.6, 806.4, 6.4, 815), None, ([[(13.6, 819), (12.4, 824), (10.8, 830), (10, 838)]], 838, 819.6, 9.6, 8, 0, 3), 1.3, lambda h: waaier_55(h, c, 812, 9, 11.6)); haak(g, c, ACHT_, [(11.4, 828), (13.6, 820.6), (18, 817.4), (21, 819), (20.4, 822.6)], 2.2, 2.8); haak(g, c, [a+22.5 for a in ACHT_], [(10, 837), (11.4, 830.6), (14.6, 827.6), (17, 829), (16.4, 831.8)], 2, 2.4)
    zuil(g, c, [(9.4, 837.6), ('t', 837.6, 841.4, 11.6), (9.4, 841.4), (9.4, 849), ('t', 849, 853.6, 11.8), (9.6, 853.6), (10.2, 1058), ('t', 1058, 1062.4, 13), (11, 1062.4), (11, 1074.6), ('t', 1074.6, 1079.4, 13.2), (10.4, 1079.4), (10.8, 1162), [(10.8, 1162), (12, 1176), (13, 1186), (11, 1192)], (8.6, 1194), [(8.6, 1194), (9.6, 1198), (10.4, 1201)], (11, 1201), ('t', 1201.4, 1204, 12.4), [(13, 1204), (18, 1206.6), (24, 1208.6)], (27, 1209), (27, 1215.6), (24, 1216), [(24, 1216), (18, 1217.6), (13, 1221)], (12.6, 1224.6), (17, 1225), ('t', 1226, 1231, 18.8), [(17.4, 1231), (15, 1233), (14, 1236)], (14, 1249.6), ('t', 1249.6, 1255.6, 18), (14, 1255.6), (13.6, 1258), (13.6, 1402)])
    [rozetten(g, c, y, r, R, 6) for y, r, R in ((845.4, 2.6, 9.4), (1068.6, 3.2, 11))]; parelkrans(g, c, 0, 1212.3, 27, 40, 3.2, STAAL)
    bladrij(g, c, [[(17, 1160), (14.6, 1164), (13, 1174), (14, 1184), (11.4, 1192)]], 1191.6, 1160.6, 12, 6, 0, 1.6, 3); bladrij(g, c, [[(13.6, 1168), (12.4, 1174), (13.2, 1184), (11, 1192)]], 1191.6, 1168, 8, 6, 30, 1.2, 2)
    achthoek(g, c, [(14, 1400), [(16, 1400), (18.4, 1401.6), (19.6, 1404)], (19.6, 1406.4), [(18.6, 1407), (16, 1410), (15.4, 1411.6)], (15.4, 1426.6), (17, 1427), ('t', 1427, 1431.4, 19.6), (17.6, 1431.4), (17.6, 1433), ('t', 1433, 1438.6, 19.8), (17, 1439), (15.4, 1440.6), (15.4, 1465), (17, 1465), [(17, 1465.4), (18.6, 1469), (20.4, 1475)], (21, 1476), (21, 1492)])
    for a in ACHT_: om_54(g, c, 0, (a,), lambda h: h.b.d.append({'g': stuk_54(h.H, lambda f: [bloemblad(f, c+x, 1475.4, 9.6, 4.4, 0, 2.2, 0, .7, STAAL, .4) for x in (-5.6, 0, 5.6)]), 'm': [1, 0, 0, 0, 0, 1, .34, round(-20.4-.34*(h.H-1475.4), 3), 0, 0, 1, 0]}))


# ---- Figuur 7: kolom met een dubbele opengewerkte draagarm ----
def pendant_7(g, c):
    d = lambda P: gedraaid(g, c, 0, P, None, 0, STAAL)
    g.vlak((c-7, 693.6, c+7, 706), 7, 7, STAAL); [g.vlak((c+x-1.2, 696, c+x+1.2, 704), 8, 8, STAAL) for x in (-4, 0, 4)]; g.vlak((c-8, 704.6, c+8, 707), 8, 8, STAAL)
    d([(7.4, 706), [(7.4, 706), (5, 709), (3.8, 713)], (4, 714), ('t', 714, 721, 6.2), (3.2, 721), (3.4, 725), [(3.4, 725), (7, 727), (8.4, 729.6)], (5.6, 730), [(5.6, 730), (4.6, 733), (.6, 737)]]); omkleed(g, c, 0, [[(5.8, 729.6), (4.6, 733), (2, 736)]], 730, 736, lambda k: k.vorm(u_vorm(c, 730, 736, k.W*1.7), .9, .8, .3), 8, .35, 5, 0, 0, STAAL, 0, .2)


def arm_7(g, c, s):
    q = lambda x, y: (c+s*x, y); V = lambda *p: Polygon([q(*e) for e in p]).buffer(0); boog = lambda x0, y0, x1, y1, n=22: [q(x1-(x1-x0)*math.sin(t), y0+(y1-y0)*(1-math.cos(t))) for t in (math.pi/2*(1-i/n) for i in range(n+1))]
    # De boog loopt als een kwart ellips van de hanger naar de pijler.
    B = lambda d: [(c+s*(110-(82+d)*math.sin(t)), 796-(91+d)*math.cos(t)) for t in (math.pi/2*i/24 for i in range(25))]
    veldje = Polygon([q(110, 694), *B(0), q(17, 796), q(17, 694)]).buffer(0); R, M = 17, q(37, 717.4); gat = Point(M).buffer(14.6, quad_segs=14)
    glad(g, lambda: plaatje(g, veldje.difference(gat), 7, 0))
    for zij in (1, -1):
        w = Bouw(); w.X = 9e3; f = Gevel(w, g.H); u = 4.2
        rib = lambda a, e: glad(f, lambda: plaatje(f, Polygon([*B(a), *B(e)[::-1]]).buffer(0).intersection(box(*sorted((c+s*22.6, c+s*110))[:1], 699.4, max(c+s*22.6, c+s*110), 797)).difference(Point(M).buffer(18)), 3, u))
        rib(0, 3); rib(4.4, 6.4); rib(9, 11); glad(f, lambda: plaatje(f, V((17, 694), (22.6, 694), (22.6, 796), (17, 796)), 3, u)); glad(f, lambda: plaatje(f, V((22.6, 694), (108, 694), (108, 699.4), (22.6, 699.4)), 3, u))
        binnen = Polygon([*B(11), q(24, 796), q(24, 701), q(90, 701)]).buffer(0).intersection(box(min(c+s*24, c+s*92), 701, max(c+s*24, c+s*92), 790)).difference(Point(M).buffer(18.4))
        for d in delen(binnen):
            if d.area > 20: e = d.buffer(-1.4, join_style=2); glad(f, lambda: plaatje(f, d.difference(e), 1.6, u-.5))
        klei_b(f, (min(c+s*20, c+s*92), 700, max(c+s*20, c+s*92), 760), 3.4, lambda k: [k.beperk(binnen.buffer(-1.6))]+[blaadje(k, [q(x, y), q(x+l*math.cos(math.radians(a)), y-l*math.sin(math.radians(a)))], b, 1.8, .4, .4) for x, y, l, b, a in ((58, 707, 12, 4.4, 0), (58, 707, 8, 4, 48), (58, 707, 8, 4, -48), (64, 706.4, 11, 3.6, 4), (27, 739, 14, 4.4, -94), (27.4, 739, 7, 4, -30), (26, 741, 5, 3.4, -140), (27, 746, 6, 3.4, -36))], .45, STAAL)
        f.zet(STAAL, 7, round(M[0], 1), round(g.H-M[1], 1), [round(v, 2) for r, y in ((14.4, 3), (18, 3), (18, 5.4), (17, 6.2), (16, 5.4), (14.4, 5.4)) for v in (r, -y)]); g.b.d.append({'g': w.d, 'm': [1, 0, 0, 0, 0, zij, 0, 0, 0, 0, 1, 0]})
    # De rozet: een ster van acht punten in een ring, opengewerkt.
    ster = lambda a, b: Polygon([(M[0]+r*math.cos(t), M[1]+r*math.sin(t)) for i in range(16) for t, r in [(math.pi*i/8, a if i % 2 == 0 else b)]]); O = unary_union([ster(14.6, 8.4).difference(ster(12, 6.4)), Point(M).buffer(5.6).difference(Point(M).buffer(3.6))]+[LineString([(M[0]+5*math.cos(t), M[1]+5*math.sin(t)), (M[0]+8*math.cos(t), M[1]+8*math.sin(t))]).buffer(.8) for t in (math.pi*(2*i+1)/8 for i in range(8))]+[Point(M[0]+12.4*math.cos(t), M[1]+12.4*math.sin(t)).buffer(2.4).difference(Point(M[0]+12.4*math.cos(t), M[1]+12.4*math.sin(t)).buffer(1.2)) for t in (math.pi*(2*i+1)/8 for i in range(8))])
    glad(g, lambda: plaatje(g, O.intersection(Point(M).buffer(14.8)).simplify(.04), 5, 0)); g.zet(STAAL, 7, round(M[0], 1), round(g.H-M[1], 1), [round(v, 2) for r, y in ((0, -3.6), (3, -3), (4, -1), (4, 1), (3, 3), (0, 3.6)) for v in (r, -y)])


def fig_7(g):
    c = 387; [arm_7(g, c, s) for s in (-1, 1)]; [pendant_7(g, c+s*117.4) for s in (-1, 1)]
    P = [(15, 674), (15, 677.4), (13.6, 678.4), [(13.6, 678.4), (8, 681), (5.4, 686)], (6, 686.4), (6, 690), (4, 690.4), (4, 692), (2.6, 692.4), (2.6, 694.6)]
    omtrek(g, c-143, c+143, -8, 8, P, 1, 1, 0, STAAL); omtrek(g, c-10, c+10, -12, 12, P, 1, 1, 0, STAAL)
    for s in (-1, 1): plaatje(g, LineString(rol_(c+s*140.6, 697.6, 3, s, 90, 1.2)[::-1]+vloei([(c+s*137, 696.2), (c+s*133, 699), (c+s*129, 703.6), (c+s*125.6, 706)], 5)[1:]).buffer(1.1).union(Polygon([(c+s*139, 694), (c+s*124, 694), (c+s*124, 705.6), (c+s*129, 702.6), (c+s*133, 698)]).buffer(0)).simplify(.05), 9, 0)
    # De pijler tussen de armen
    g.vlak((c-17, 694, c+17, 816), 9, 9, STAAL); g.vlak((c-8.6, 694, c+8.6, 816), 12.6, 12.6, STAAL)
    for zij in (1, -1): w = Bouw(); w.X = 9e3; f = Gevel(w, g.H); glad(f, lambda: plaatje(f, box(c-8.6, 694, c+8.6, 816).difference(unary_union([box(c-5.4, 697.6, c+5.4, 707.6), box(c-5.4, 714.4, c+5.4, 795)])), 1.4, 13.2)); f.vlak((c-17, 709, c+17, 712), 14.4, 6, STAAL); g.b.d.append({'g': w.d, 'm': [1, 0, 0, 0, 0, zij, 0, 0, 0, 0, 1, 0]})
    for s in (-1, 1):
        x0, x1 = sorted((c+s*16, c+s*33)); omtrek(g, x0, x1, -9, 9, [(.6, 796), (.6, 797.6), (0, 798), (0, 799.6), (1, 800), (1, 802.6)], 1, 1, 0, STAAL)
        p = rol_(c+s*27, 806.6, 3.8, -s, 90, 1.2)[::-1]; p = rol_(c+s*27, 806.4, 3.8, s, 180 if s > 0 else 0, 1.1)[::-1]+vloei([(c+s*23, 808), (c+s*22.4, 812), (c+s*17, 816)], 5); plaatje(g, unary_union([LineString(p).buffer(1.3), Polygon([(c+s*16, 802), (c+s*24, 802), (c+s*23, 810), (c+s*20, 815.6), (c+s*16, 816)])]).simplify(.05), 14, 0); g.zet(STAAL, 7, round(c+s*27, 1), round(g.H-806.4, 1), [round(v, 2) for r, y in ((0, -8), (1.4, -7.4), (1.4, 7.4), (0, 8)) for v in (r, y)])
    vierkant_(g, c, 0, [(18, 815), ('t', 815.4, 819, 21), (18.4, 819), (17, 821), (15.6, 822), (15.6, 835), (17, 835), ('t', 835.4, 838.6, 17.6), (16, 838.6), (16, 840.4), (17.6, 841), ('t', 841.4, 846, 17.8), (16, 846.4), (16, 855)], 0, STAAL)
    om_54(g, c, 0, VIER_, lambda h: glad(h, lambda: [plaatje(h, box(c-5, 823.4, c+5, 833.4).difference(box(c-3.8, 824.6, c+3.8, 832.2)), 1, 16), *[plaatje(h, box(c+a-1.4, 828.4+b-1.4, c+a+1.4, 828.4+b+1.4), .8, 15.9) for a in (-1.9, 1.9) for b in (-1.9, 1.9)]]))
    achthoek(g, c, [(15, 854), [(15, 854), (22, 856.4), (30, 858.6)], (30, 860.4), [(29, 860.8), (27, 862.6), (25.6, 864.6)], (25, 866.6)])
    kapiteel_55(g, c, 25, 19.6, 4.6, [(0, 866), (0, 867.6)], [(18, 867), [(18, 868), (15.8, 876), (14.6, 886), (14.6, 900)]], 16.4, (18, 873.6, 7, 893), ([[(18, 890), (16.4, 892.6), (15, 896), (15, 900)]], 900, 890, 8, 8, 0, 2), ([[(25, 880), (20, 882), (16.4, 890), (15, 900)]], 900, 880, 13, 4, 45, 3), 1.6, lambda h: [waaier_55(h, c, 877, 10, 17), klei_b(h, (c-6, 874, c+6, 900), 15.4, lambda k: akant(k, c, 899, 876, 9, 3, 1.6, 1, tanden=3), .45, STAAL)])
    zuil(g, c, [(14.6, 899.6), ('t', 900, 904.6, 17), (14.6, 904.6), (14.6, 911.6), ('t', 911.6, 916.6, 17.2), (15, 917), (14.6, 918)]); schacht_(g, c, 1269, 917.6, 17.4, 14.6, 0, 14, .12, 0, 1265.4, 920, 0, 0, STAAL)
    zuil(g, c, [(17.6, 1268), ('t', 1268, 1274.6, 20.6), (17.6, 1274.6), (17.6, 1281.6), ('t', 1281.6, 1288, 20.6), (18, 1288), (18, 1436), ('t', 1436.4, 1444, 24.4), [(22, 1444), (20, 1449), (21.6, 1455)], (23, 1456), ('t', 1456, 1464.6, 28), (27.6, 1465), (27.6, 1492)])


# ---- Figuur 8: kolom met ruitpatroon, bladkelk en achtkant voetstuk ----
def fig_8(g):
    c = 754.6
    kapiteel_55(g, c, 25, 19.6, 4.6, [(-3, 741), [(-3, 741), (-2.4, 743), (-.6, 744)], ('t', 744, 746.6, 0), (-2.6, 746.6), [(-2.6, 746.6), (-4, 748), (-4.4, 749.6)]], [(14.6, 749), [(14.6, 749), (12.6, 758), (11, 770), (10.2, 790)]], 13.2, (16.4, 756, 6.8, 762), ([[(15, 779), (12.6, 780.6), (11.2, 785), (10.6, 790)]], 790, 779, 9.4, 6, 0, 2), ([[(15.6, 765), (13.4, 771), (11.6, 780), (10.6, 790)]], 790, 765.6, 13, 4, 45, 3), 1.4, lambda h: [waaier_55(h, c, 758, 9, 13), klei_b(h, (c-7, 763, c+7, 780), 11.4, lambda k: akant(k, c, 780, 764, 10, 3, 1.8, 1, tanden=3), .4, STAAL)]); haak(g, c, DWARS_, [(12.6, 776), (15, 767), (21, 761), (28, 761), (31.4, 764), (31, 767.6)], 2.6, 4.4)
    haak(g, c, [60*i for i in range(6)], [(11, 788), (12.4, 781.6), (14.6, 779), (15.6, 780.4)], 1.8, 2.4); haak(g, c, [60*i for i in range(6)], [(15.4, 1116), (16.4, 1108), (18.6, 1104.4), (20.4, 1105.6), (19.6, 1107.6)], 2.2, 2.6)
    zuil(g, c, [(10.2, 789.4), ('t', 789.4, 793, 12.6), (10.2, 793), (10.2, 804), ('t', 804, 808, 12.8), (10.4, 808), (13, 1007), ('t', 1007, 1012.4, 16.2), (13.4, 1012.4), (13.4, 1022.4), ('t', 1022.4, 1027, 16.4), (13.4, 1027), (13.8, 1108), [(13.8, 1108), (15.4, 1124), (16.6, 1136), (14, 1143)], (13, 1144), [(13, 1144), (16, 1148), (20, 1151)], ('t', 1151, 1155.4, 22), [(19, 1155.6), (15, 1158), (13, 1160)], (13, 1163), [(13, 1163), (16, 1164), (17.6, 1167)], ('t', 1167, 1170, 18), [(16, 1170), (15, 1172), (14.4, 1174)], (14.4, 1250), ('t', 1250, 1255.4, 17), [(15, 1255.6), (13.4, 1259), (14, 1262)], ('t', 1262, 1265.4, 16.6), [(16.4, 1266), (18.6, 1274), (20, 1289)]])
    rozetten(g, c, 798.6, 3, 10.2, 6); rozetten(g, c, 1017.6, 3.4, 13.4, 6); parelkrans(g, c, 0, 1153.2, 21.6, 34, 3, STAAL)
    bladrij(g, c, [[(16.4, 1105), (15.4, 1118), (16.8, 1134), (14.4, 1143)]], 1142.6, 1105.4, 9.6, 6, 0, 1.8, 4, .9, .4); bladrij(g, c, [[(15.4, 1114), (15.6, 1124), (16.8, 1136), (14.4, 1143)]], 1142.6, 1114, 8, 6, 30, 1.3, 3)

    def ruiten(k):
        W, h = k.W, 27.4; m = 1184
        for i in range(-2, 6):
            for s in (-1, 1): k.streng([(c-3*W, m+h*(i-s*1.5)*.8), (c+3*W, m+h*(i+s*1.5)*.8)], 1.5, 1.3, .3)
        for i in range(-1, 5):
            for x in (-1, 0, 1):
                y = m+h*.8*(i+(.5 if x == 0 else 0)); [k.bol(c+x*W+a*2.1, y+b*2.6, 1.9, 2.3, 1.3) for a, b in ((0, -1), (0, 1), (-1, 0), (1, 0))]; k.bol(c+x*W, y, 1.1, 1.1, 1.8)
    omkleed(g, c, 0, [(14.4, 1174), (14.4, 1250)], 1174, 1249.8, ruiten, 4, .45, 14.4, 0, 0, STAAL, 1, .25)
    omkleed(g, c, 0, [[(16.4, 1266), (18.6, 1274), (20, 1289)]], 1266, 1280, lambda k: [blaadje(k, [(c, 1266), (c, 1279.6)], k.W*1.7, 1.7, .5, .7, .5)], 11, .45, 18, 0, 0, STAAL, 0, .25)
    achthoek(g, c, [(20, 1288), (22, 1288), [(22, 1288.4), (27, 1291), (32, 1293)], (32.6, 1294), (32.6, 1298.4), (31, 1299), [(31, 1299), (25.6, 1302), (22.4, 1309)], (22, 1310), ('t', 1310.4, 1315, 23.6), (20.6, 1315.4), (20.6, 1317)]); panelen(g, c, 20.4, 1316, 1336.6, 3, 1.1, None, 3.4, 3.4); achthoek(g, c, [(20.6, 1336), ('t', 1336.4, 1341.6, 23.8), (21, 1342), (20.6, 1343)]); panelen(g, c, 20.6, 1342.4, 1458, 3, 1.1, None, 3.4, 3.4); achthoek(g, c, [(20.6, 1457.4), [(21, 1457.4), (22.4, 1460), (25, 1462)], (26.4, 1463), (26.4, 1466), (27, 1466.4), (27, 1492)])


# ---- Figuur 9: kolom met een kruisvormig uitgebouwd draagstuk ----
def fig_9(g):
    c = 862.8

    def arm(h):
        """Een opengewerkte console, getekend naar rechts."""
        buiten = rol_(c+50, 579.4, 4.6, 1, 100, 1.2)[::-1]+vloei([(c+47, 575.6), (c+41, 580), (c+35.4, 589), (c+31, 602), (c+26, 612.6), (c+21, 615.4)], 6)[1:]+rol_(c+20.6, 610.6, 4.8, 1, 270, 1.15)[1:]
        w = LineString(buiten).buffer(1.5, quad_segs=4).simplify(.05); [glad(h, lambda u=u: plaatje(h, w, 4, u)) for u in (-15.6, 0, 15.6)]; glad(h, lambda: plaatje(h, LineString(vloei([(c+44, 578.6), (c+38.6, 583), (c+33, 592), (c+28.6, 603), (c+23, 613)], 14)).buffer(1), 31, 0))
        L = Polygon([(c+18, 577.4), (c+38, 577.4), *vloei([(c+36.6, 582), (c+31.6, 591), (c+27, 603), (c+24, 608)], 4), (c+18, 603)]).buffer(0)
        for e in (1, -1):
            def loof(k):
                k.beperk(L.buffer(.8)); k.streng(rol_(c+26.6, 585.6, 5.4, -1, 250, 1.4), 1.8, 1.8, .3, 1.2); k.streng(vloei([(c+20.4, 607), (c+21.4, 599), (c+24, 591.6)], 5), 1.6, 1.6, .3)
                [blaadje(k, [(c+x, y), (c+x+l*math.cos(math.radians(a)), y-l*math.sin(math.radians(a)))], b, 1.9, .4, .4) for x, y, l, b, a in ((22, 598, 8, 3.6, -10), (21.6, 600, 7, 3.4, -50), (22, 594, 6, 3, 110), (28, 590, 7, 3.2, -30), (31, 581, 6, 3, 40), (21, 580, 5, 3, 0), (26.6, 585.6, 3, 3, 90))]; k.bol(c+26.6, 585.6, 2.4, 2.4, 2.6)
            h.b.d.append({'g': stuk_54(h.H, lambda f: [glad(f, lambda: plaatje(f, L, 1.2, 13)), klei_b(f, (c+17, 576, c+40, 612), 13.5, loof, .45, STAAL)]), 'm': [1, 0, 0, 0, 0, e, 0, 0, 0, 0, 1, 0]})
        omtrek(h, c-10, c+48, -14, 14, [(6, 569), (6, 571), (4.4, 571.6), [(4.4, 571.6), (3.6, 573.4), (3.4, 575)], (3.4, 576)], 1, 1, 0, STAAL)
    om_54(g, c, 0, VIER_, arm); g.vlak((c-18, 575, c+18, 617), 18, 18, STAAL)
    vierkant_(g, c, 0, [(22, 616), ('t', 616, 620, 27.6), (24, 620.4)], 0, STAAL); achthoek(g, c, [(24, 620), [(24, 620), (28, 623), (33, 627)], (34.6, 629), (34.6, 630.4), [(33.6, 631), (30.4, 634), (30, 637)], (29, 638)])
    kapiteel_55(g, c, 28.6, 23, 5, [(0, 637), (0, 639)], [(20, 638), [(20, 640), (18.4, 650), (17.4, 664), (17.4, 690)]], 19.6, (24, 648, 8.4, 662), ([[(20.6, 666), (18.6, 670), (18, 680), (18, 690)]], 690, 666, 15, 4, 0, 3), ([[(22.6, 662), (20, 668), (18.4, 678), (18, 690)]], 690, 662.4, 16, 4, 45, 4), 2.2, lambda h: masker_5(h, c, 648, 17, 19.6)); haak(g, c, DWARS_, [(19.4, 674), (22.6, 664), (29, 657.6), (35, 657.6), (37, 660.4)], 3.2, 5)
    zuil(g, c, [(17.4, 689), ('t', 689.6, 694.4, 20), (16.4, 694.4), (15.6, 696), (15.4, 700), (16.8, 1028), ('t', 1028, 1033.4, 20), (17, 1033.4), (17, 1053), ('t', 1053, 1058.6, 20), (17, 1059), (16.8, 1061)]); rozetten(g, c, 1043.4, 6, 17, 6); schacht_(g, c, 1247, 1060, 17.4, 17, 0, 14, .12, 0, 1243.6, 1062, 0, 0, STAAL)
    zuil(g, c, [(17.4, 1246), ('t', 1246, 1252, 19.6), [(18, 1252), (18.4, 1255), (19.8, 1258)], (20, 1260.6), (18.4, 1261), (18.4, 1269), (22, 1270), ('t', 1271, 1278, 30.6), [(27, 1278.4), (23.6, 1282), (22.6, 1286.4)], ('t', 1287, 1292.6, 23.6), (20.2, 1293), (20.2, 1309), ('t', 1309, 1315.6, 23.8), (20.4, 1316), (20.6, 1458), ('t', 1458, 1464, 24.6), [(22.6, 1464), (21.6, 1466.6), (24, 1470)], ('t', 1470, 1477.6, 28.6), (28, 1478), (28, 1494)])


# ---- Figuur 10: kolom met een draagstuk naar twee zijden ----
def fig_10(g):
    c = 967; omtrek(g, c-66, c+66, -17, 17, [(7.4, 447), (7.4, 450), [(7, 450.6), (4.6, 452.4), (3.4, 454.4)], (3.4, 457.6), (1, 458)], 1, 1, 0, STAAL)

    def kant(h):
        p = rol_(c+66, 466.6, 9.2, 1, 96, 1.7, .22)[::-1]+vloei([(c+65, 457.4), (c+54, 461), (c+42, 467.4), (c+30, 475.6), (c+20, 480), (c+12, 481)], 6)[1:]+rol_(c+10.6, 471.4, 9.4, 1, 270, 1.6, .22)[1:]
        q = LineString(p).buffer(1.5, quad_segs=4).simplify(.05); [glad(h, lambda u=u: plaatje(h, q, 4.6, u)) for u in (-13.7, 13.7)]; glad(h, lambda: plaatje(h, LineString(p).buffer(1).simplify(.05), 24, 0))
        vol = Polygon([(c, 458), (c+62, 458), (c+54, 461), (c+42, 467.4), (c+30, 475.6), (c+20, 480), (c, 481)]); h.b.d.append(stuk_54(h.H, lambda f: glad(f, lambda: plaatje(f, vol, 14, 0)))[0])
        for x, y in ((c+66, 466.6), (c+10.6, 471.4)): h.zet(STAAL, 7, round(x, 1), round(h.H-y, 1), [round(v, 2) for r, u in ((0, -17.6), (2.2, -17), (3, -15.6), (3, 15.6), (2.2, 17), (0, 17.6)) for v in (r, u)])

        def loof(k):
            for x, y, l, b, a in ((34, 474, 17, 5, 62), (34, 474, 13, 4.4, 88), (36, 471, 13, 4.4, 34), (31, 476, 14, 4.4, 116), (28, 477, 11, 4, 146), (38, 468, 9, 3.6, 60)): blaadje(k, [(c+x, y), (c+x+l*math.cos(math.radians(a)), y-l*math.sin(math.radians(a)))], b, 2.2, .5, .5)
            for x, y, l, a in ((57, 463, 12, -58), (52, 465.4, 13, -66), (47, 468, 13, -76), (42, 471, 11, -88), (38, 474, 8, -98)): blaadje(k, vloei([(c+x, y), (c+x+l*.5*math.cos(math.radians(a+14)), y-l*.5*math.sin(math.radians(a+14))), (c+x+l*math.cos(math.radians(a)), y-l*math.sin(math.radians(a)))], 4), 5, 2.2, .5, .6)
        for e in (1, -1): h.b.d.append({'g': stuk_54(h.H, lambda f: klei_b(f, (c+16, 456, c+72, 484), 9, loof, .45, STAAL)), 'm': [1, 0, 0, 0, 0, e, 0, 0, 0, 0, 1, 0]})
    om_54(g, c, 0, (0, 180), kant)
    for e in (1, -1): g.b.d.append({'g': stuk_54(g.H, lambda f: f.samen(lambda: [bloemblad(f, c, 463, 11, 4.4, a, 2.6, 17+k, .8, STAAL, .5) for a, k in ((-34, 0), (34, 0), (0, 1))])), 'm': [1, 0, 0, 0, 0, e, 0, 0, 0, 0, 1, 0]})
    kapiteel_55(g, c, 38, 31, 5.6, [(0, 482), (0, 484.4), [(-.6, 485), (-4, 487), (-6, 490)], (-7, 491)], [(24, 490), [(24, 491), (20, 500), (17.4, 512), (16.8, 530)]], 22, (27.6, 497, 7.6, 510.6), ([[(21, 512), (18.4, 515), (17.4, 522), (17.2, 530)]], 530, 512, 15, 4, 0, 3), ([[(24.6, 506), (21, 512), (18, 521), (17.4, 530)]], 530, 506.4, 17, 4, 45, 4), 1.9, lambda h: [waaier_55(h, c, 506, 15, 22, 5, 70), bloemblad(h, c, 494, 9, 5, 0, 2.6, 27, .8, STAAL)]); haak(g, c, DWARS_, [(20, 518), (24, 510), (31, 504.4), (37.4, 504.6), (39.4, 508), (37.6, 510.6)], 3.2, 5.4)
    zuil(g, c, [(16.8, 529.6), ('t', 529.6, 533.4, 19.6), (17, 533.4), (17, 543.6), ('t', 543.6, 547.6, 20), (18, 548), (17, 549.6), (16.4, 551)]); rozetten(g, c, 538.6, 4.4, 17, 6); schacht_(g, c, 1033, 550, 18.4, 16.2, 0, 16, .11, 0, 1026.6, 554, 0, 0, STAAL)
    for y in (1032, 1061.4): zuil(g, c, [(18, y-.4), ('t', y, y+4.4, 21), (18.6, y+4.4), (18.6, y+7.4), ('t', y+7.4, y+11.6, 21.4), (18.4, y+12)]); touwkrans(g, c, 0, y+4, y+7.8, 20.4, 22, STAAL)
    zuil(g, c, [(18, 1043), (18, 1062)]); zuil(g, c, [(18.4, 1072.6), (19.4, 1331), ('t', 1331.4, 1335.4, 21.6), ('t', 1335.4, 1342.6, 24.2), [(22.4, 1342.6), (21.6, 1347), (23.4, 1351)], ('t', 1351, 1360, 26.4), (25.6, 1360.4), (25.8, 1496)])


# ---- Gereedschap: gesmeed ijzer ----
def stang(g, P, R, vast=0, rug=1, hoog=1.):
    """Een gesmede staaf door de punten P; R zijn de stralen, gelijk verdeeld over de lengte. `vast` 1 neemt P zoals hij is."""
    q = P if vast else vloei_(P, 7); w = [q[0]]
    for e in q[1:]: math.dist(e, w[-1]) > .5 and w.append(e)
    L = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(w, w[1:])])]; R = R if hasattr(R, '__len__') else [R, R]; r = [round(float(v), 2) for v in np.interp(L/L[-1], np.linspace(0, 1, len(R)), R)]
    e = [STAAL, 11, [round(v, 2) for x, y in w for v in (x, g.H-y)], 0, [max(r), max(r), hoog], r]; g.b.d.append(e); rug and g.b.d.append({'g': [los_kopie(e)], 'm': [1, 0, 0, 0, 0, -1, 0, 0, 0, 0, 1, 0]})


def smeed_55(g, P, d=4., hoog=1.6, rand=3., glad_=0, u=0., bol_=(), groef=(), vloeit=0):
    """Een gesmede plaat met een bolle voorkant; P is een omtrek of een lijst punten, `vloeit` maakt er een vloeiende omtrek van."""
    p = P if hasattr(P, 'area') else Polygon(vloei([*P, P[0]], 5)[:-1] if vloeit else P).buffer(0); p = p.buffer(glad_).buffer(-2*glad_).buffer(glad_) if glad_ else p; p = max(delen(p), key=lambda e: e.area).simplify(.04); x0, y0, x1, y1 = p.bounds; glad(g, lambda: plaatje(g, p, d, u))
    klei_b(g, (x0-1, y0-1, x1+1, y1+1), u+d/2-.05, lambda k: [k.beperk(p.buffer(.1)), k.vorm(p, hoog, rand, .3, .3), *[k.bol(x, y, r, r, h) for x, y, r, h in bol_], *[k.groef(w, b, hoog*.5, .3) for w, b in groef]], .45, STAAL)


def knop_55(g, x, y, r, h, u=0.):
    """Een ronde knop op een vlak, naar voren."""
    g.zet(STAAL, 7, round(x, 2), round(g.H-y, 2), [round(v, 2) for i in range(9) for a in [math.pi/2*(1-i/8)] for v in (max(0, r*math.cos(a)) if i else 0, -u-h*math.sin(a))]+[0, round(-u+.6, 2)])


def blad_55(g, weg, b, n=3, kant=(-1, 1), top=1.5):
    """Een gesmeed acanthusblad langs een lijn, met n lobben aan elke kant; tweezijdig."""
    w = vloei_(weg, 8); L = LineString(w); m = b*1.2+1; x0, y0, x1, y1 = L.bounds

    def maak(k):
        for i in range(n):
            t = (.12+.66*i/max(1, n-1))*L.length; p, q = L.interpolate(t), L.interpolate(t+1); a = math.atan2(q.y-p.y, q.x-p.x); l = b*(.95-.4*i/max(1, n-1))
            for s in kant: e = a+s*.95; blaadje(k, vloei([(p.x, p.y), (p.x+l*.6*math.cos(e), p.y+l*.6*math.sin(e)), (p.x+l*math.cos(e-s*.3), p.y+l*math.sin(e-s*.3))], 3), b*.62, top*.85, .5, .35)
        blaadje(k, w, b*.8, top, .5, .5, .35)
    dubbel_54(g, (x0-m, y0-m, x1+m, y1+m), maak, .42)


def spiegel_y(P, y): return [(a, 2*y-b) for a, b in P]


# ---- Figuur 11: anker met spiralen en een korf ----
def fig_11(g):
    c = 554.8; vierkant_(g, c, 0, [(3.4, 134), (3.4, 335), (2.6, 336)], 0, STAAL)
    om_as(g, c, lambda h: [stang(h, [(550.6, 160), (549.4, 153), (544.6, 148.2), (537, 146.8), (530, 149.6), (526.4, 156), (527, 163), (532, 167.6), (538, 166.6), (540.6, 161.6), (538.6, 157.4), (534.6, 158.4)], [2.2, 2.7, 2.6, 2.2]),
        stang(h, [(550.4, 152), (550.4, 164), (547, 175), (538, 186), (525, 195.6), (513, 205), (505, 216), (502.6, 228), (506, 239), (514, 246), (525, 246.6), (535, 241), (540.6, 231), (538.6, 220), (530, 213.4), (520, 214), (512.6, 220), (511, 229), (516, 236), (524, 236.6), (529, 231), (527, 224.6), (520.6, 225)], [2.6, 2.7, 2.6, 2.5, 2.1]),
        stang(h, [(550.4, 276), (550.4, 240), (548, 224), (540, 211), (528, 205), (516, 206.4), (509, 211)], [2.6, 2.7, 2.6, 2])])
    for y in (161, 263): omtrek(g, c-8.4, c+8.4, -5.6, 5.6, [(-.6, y-4), (0, y-3.4), (0, y+3.4), (-.6, y+4)], 1, 1, 0, STAAL)
    zuil(g, c, [('t', 95, 99.4, 6.8), (4, 99.4), (4, 101), (2.4, 101), (2.4, 113), ('t', 113, 117.4, 5.4), (2.4, 117.4), (3, 134)]); om_54(g, c, 0, [60*i for i in range(6)], lambda h: [stang(h, [(c+2.4, 100), (c+5, 104), (c+10, 110), (c+9, 114), (c+3, 116)], [1.1, 1.3, 1.1]), stang(h, [(c+3, 116.4), (c+9.6, 118), (c+11.4, 122), (c+8, 129), (c+3.4, 134.6), (c+5.6, 137.6), (c+8.4, 135.6)], [1.1, 1.5, 1.4, 1.6])])


# ---- Figuur 12: kruisanker met drakenkoppen, uit Emden ----
def fig_12(g):
    c, m = 210.4, 488.6; B = lambda *b: box(c+b[0], b[1], c+b[2], b[3]); K = lambda x, y, r: Point(x, y).buffer(r, quad_segs=10); sym = lambda P: [(c+x, y) for x, y in P]+[(c-x, y) for x, y in P[::-1]]
    kruis = unary_union([B(-4.8, 400, 4.8, 616), box(c-108, m-4.6, c+108, m+4.6), B(-8.4, 466.6, 8.4, 510.6), box(c-21.6, m-8.6, c+21.6, m+8.6), Point(c, m).buffer(18.6), B(-8, 527, 8, 547.4), K(c-9, 537.4, 5.4), K(c+9, 537.4, 5.4), B(-6.4, 417.6, 6.4, 440), B(-7, 593.6, 7, 616), B(-5, 610, 5, 622)]
        +[Polygon(sym([*vloei([(5, 422), (7.4, 427), (11.6, 427), (15.4, 423.4), (17.6, 428), (16, 433), (11, 435.4), (5, 434.4)], 4)])), Polygon(sym(vloei([(5, 602), (8, 606.4), (12, 605.6), (15.4, 602), (19, 606.4), (17.6, 611), (12, 613.4), (5, 611)], 4)))]
        +[e for s in (-1, 1) for e in (box(c+s*45.4-9.4, m-8.4, c+s*45.4+9.4, m+8.4), K(c+s*45.4, m-7.4, 5.6), K(c+s*45.4, m+7.4, 5.6), box(c+s*102-8.6, m-8, c+s*102+8.6, m+8), K(c+s*102, m-7.6, 5.4), K(c+s*102, m+7.6, 5.4), Polygon([(c+s*108, m-4.6), (c+s*112, m-3.4), (c+s*122, m), (c+s*112, m+3.4), (c+s*108, m+4.6)]))])
    lelie = Polygon(vloei([(c+x, y) for x, y in ((0, 369.4), (3.6, 377), (5.6, 384), (4.6, 390), (8.6, 388.4), (14.6, 387.6), (21, 391), (23.4, 397.6), (21.6, 404), (17, 407), (17, 401.6), (13, 397.6), (8.4, 398.6), (5.4, 403), (4.8, 410))]+[(c-x, y) for x, y in ((0, 369.4), (3.6, 377), (5.6, 384), (4.6, 390), (8.6, 388.4), (14.6, 387.6), (21, 391), (23.4, 397.6), (21.6, 404), (17, 407), (17, 401.6), (13, 397.6), (8.4, 398.6), (5.4, 403), (4.8, 410))][::-1], 4)).buffer(0)
    smeed_55(g, unary_union([kruis, lelie]), 5, 1.8, 3.6, .3, 0, [(c, 537.4, 4, 4.4), (c, 606.6, 4, 4.4), *[(c+s*x, m, 3.4, 4) for s in (-1, 1) for x in (45.4, 102)]])
    g.zet(STAAL, 0, 3.6, 5.2, [round(v, 2) for x, y in ((c, m-10.6), (c+10.6, m), (c, m+10.6), (c-10.6, m)) for v in (x, g.H-y)]); g.b.d[-1][2:4] = [-6.4, 0]; knop_55(g, c, m, 4.8, 4.4, 6.3); omtrek(g, c-14.4, c+14.4, -5, 5, [(-.6, 567.6), (0, 568.2), (0, 577.4), (-.6, 578)], 1, 1, 0, STAAL)

    def arm(h):
        stang(h, [(184, 449.4), (176, 446.4), (166, 445), (154, 446.8), (144, 453), (136, 463), (132, 475), (131.4, 488), (133.6, 500), (140, 511.4), (150, 519.8), (162, 523.4), (173, 521.6), (180, 515.4), (180.4, 507), (175, 503)], [6, 6, 5, 4.4, 4.2, 4.2, 4, 3.6, 3], 0, 1, .8)
        smeed_55(h, unary_union([Polygon(vloei([(171, 440.4), (179, 440), (182, 443.4), (187, 446), (190, 453), (195, 456.6), (202, 460), (199, 462), (193, 461), (187, 459), (182, 453), (174, 450.6), (170, 446)], 4)).buffer(0), LineString(rol_(186.4, 445, 3.4, -1, 220, 1.1)).buffer(1.2)]), 5, 1.8, 2.4, 0, 0, [(179, 445.4, 1.5, 2.6)])
        for P, r in ((rol_(158.6, 434.6, 7, 1, 200, 1.3, .3)[::-1]+[(152.6, 440), (156, 446)], [1.2, 2, 2.6, 3]), (rol_(161, 460, 6, -1, 170, 1.15, .3)[::-1]+[(154.6, 455), (155, 448)], [1.8, 2.6, 3, 3.2]), (rol_(127.6, 456, 4.8, -1, 330, .9, .4)[::-1]+[(132.4, 459.6), (137, 463)], [1.3, 2, 2.6, 3])): stang(h, P, r, 0, 1, .8)
        roos_54(h, 173.6, 510.6, 6.4, 6, 3.4, .34); smeed_55(h, box(127.4, m-7.4, 139.4, m+7.4).buffer(-2).buffer(2), 11, 1, 2, 0, 0, [(133, m, 2.4, 2.6)]); h.vlak((165, 522, 172.6, 542), 2.4, 2.4, STAAL)
        stang(h, [(168.6, 557.4), (164.4, 561.6), (158.4, 560.6), (154.6, 554.6), (156, 547.6), (161.6, 542.8), (169, 540.8), (178, 543), (187, 549.6), (193.6, 559), (197.4, 569), (198.4, 578), (196, 586), (190.4, 591.4), (184.4, 591)], [3, 4.6, 4, 3.8, 3.4, 3.4, 3.4, 3.4], 0, 1, .8); knop_55(h, 185.4, 587.4, 4.8, 4.8); knop_55(h, 164.6, 558.8, 4, 4.4)
    om_as(g, c, arm)


# ---- Figuur 13: kruisanker met vier krullen, uit Emden ----
def fig_13(g):
    c, m = 819.2, 443.8; Q = [(5.4, -23), (9, -26), (14.6, -27.6), (20.4, -25), (23.4, -18.4), (22.4, -15), (19.4, -16.4), (16, -15), (14.4, -11), (16.4, -7.6), (19, -7), (23, -8.4), (23, -5)]
    Q = Q[:1]+vloei(Q[1:], 4); hart = Polygon([(c+x, m+y) for x, y in Q]+[(c+x, m-y) for x, y in Q[::-1]]+[(c-x, m-y) for x, y in Q]+[(c-x, m+y) for x, y in Q[::-1]]).buffer(0); W = lambda y0, y1, x: box(c-x, y0, c+x, y1); K = lambda x, y, r: Point(x, y).buffer(r, quad_segs=10)
    blad = lambda P: Polygon(vloei([(c+x, y) for x, y in P]+[(c-x, y) for x, y in P[::-1]], 3)).buffer(0)
    p = unary_union([hart, W(368, 518, 4.2), W(389.4, 498, 5.8), box(c-60, m-5, c+60, m+5), Polygon([(c-2, 363.6), (c, 355.4), (c+2, 363.6), (c+3, 366), (c+7.6, 363.6), (c+6.6, 371), (c-6.6, 371), (c-7.6, 363.6), (c-3, 366)]), blad([(5, 370), (10, 371), (14, 374.4), (15, 380), (12.6, 382), (9.6, 379), (5.6, 380.6), (4, 384)]), blad([(4, 500), (5, 507), (8.6, 507.6), (11.6, 503.6), (14.6, 506), (13, 512), (8, 515), (4, 515)]), Polygon([(c-6.6, 514), (c+6.6, 514), (c+7, 520.6), (c+2.6, 518.6), (c, 531.4), (c-2.6, 518.6), (c-7, 520.6)])]
        +[e for s in (-1, 1) for e in (box(c+s*52-8, m-6, c+s*52+8, m+6), Polygon([(c+s*52+a*9.6, m+b*9) for a, b in ((-1, -1), (-.7, -.6), (.7, -.6), (1, -1), (1, 1), (.7, .6), (-.7, .6), (-1, 1))]), K(c+s*52, m-7, 5.8), K(c+s*52, m+7, 5.8), Polygon([(c+s*58, m-4.8), (c+s*63, m-3.4), (c+s*71.4, m), (c+s*63, m+3.4), (c+s*58, m+4.8)]))])
    smeed_55(g, p, 5, 1.8, 3.6, .3, 0, [(c+s*52, m, 4, 4.4) for s in (-1, 1)]); g.vlak([(c, m-9.4), (c+8.6, m), (c, m+9.4), (c-8.6, m)], 6.4, 0, STAAL); knop_55(g, c, m, 4.6, 4.4, 6.3)

    def krul_(h, f):
        stang(h, f([(804.8, 412), (804.8, 400), (804.4, 390), (801, 380.6), (794, 375), (785.6, 374), (778.4, 377.6), (775, 385), (777, 392.4), (783, 396.4), (789.6, 395.4), (793, 390.6)]), [3.2, 3.3, 3.2, 3, 2.8], 0, 1, .8); knop_55(h, *f([(788.4, 389)])[0], 5, 5); smeed_55(h, f([(801.6, 402), (801.6, 415.6), (808.4, 411), (814.4, 407.4), (814.4, 400), (808.4, 404), (808, 402)]), 5, 1.2, 2.4)
    om_as(g, c, lambda h: [krul_(h, lambda P: P), krul_(h, lambda P: spiegel_y(P, m-.2))])


# ---- Figuur 14: klein anker met een spits ----
def fig_14(g):
    c = 468.5; zuil(g, c, [(.4, 754), (1.4, 768), (2.4, 784), (3.4, 785), [(3.4, 785), (7, 787), (9.8, 791.4)], (9.2, 792.4), [(9.2, 792.4), (5, 791.6), (3, 794)], (3, 804), [(3, 804), (4, 806.4), (6.8, 808.6)], (6.8, 809.6), [(6.8, 809.6), (4.4, 811), (3.4, 814)], (3.2, 816), (3.2, 908)])
    om_as(g, c, lambda h: [stang(h, [(463.4, 846), (463, 836), (460, 825), (453.6, 815), (445, 809.6), (437, 809), (432.6, 812.4), (433.4, 817.6), (439, 819), (446, 818.4), (452.6, 821.4)], [2.3, 2.6, 2.6, 2.4, 1.7]), stang(h, [(463.4, 846), (462, 857), (457.4, 867), (450, 876), (441, 883.6)], [2.3, 2.4, 2.6, .7]), stang(h, [(453, 873), (450, 871), (450, 868.4)], [1.6, 1.4, .9])])
    omtrek(g, c-9.2, c+9.2, -5.4, 5.4, [(-.6, 842.6), (0, 843.2), (0, 849.2), (-.6, 849.8)], 1, 1, 0, STAAL)
    glad(g, lambda: plaatje(g, Polygon([(c+x, y) for x, y in ((0, 905.4), (3.4, 905.4), (5.4, 907.4), (7.4, 910.6), (4, 912), (1.6, 915.6), (0, 922))]+[(c-x, y) for x, y in ((1.6, 915.6), (4, 912), (7.4, 910.6), (5.4, 907.4), (3.4, 905.4))]), 3.4, 0)); zuil(g, c, [(3.2, 900), [(3.2, 905), (3.8, 908), (2.4, 914)], (.4, 921.6)])


# ---- Figuur 15: groot anker met een open bek en spiralen ----
def fig_15(g):
    c = 644.8; vierkant_(g, c, 0, [(3.4, 698), (3.4, 921), (2.6, 922)], 0, STAAL)
    om_as(g, c, lambda h: [stang(h, [(645.4, 699.6), (639.6, 698), (636.6, 691.6), (638.6, 685.6), (642.6, 680.6), (643.4, 676.6), (640.6, 674.8), (638, 677)], [3, 2.9, 2.7, 2.2, 1.6, 1.3]), h.vlak((638.4, 726, 641.8, 816), 2.4, 2.4, STAAL),
        stang(h, [(637, 738), (633.6, 731.6), (627, 728), (619.6, 729.6), (615.6, 736), (616, 743), (621, 748), (628, 747.4), (631.6, 742), (629, 737), (624, 738)], [2.2, 2.6, 2.6, 2.1]),
        stang(h, [(637, 742), (632.6, 754), (624, 764.6), (614, 775), (606, 787), (603.6, 799), (607, 810), (615, 817), (625, 817.4), (633.6, 811), (636, 800), (631, 791.6), (623, 789.6), (615.6, 794), (614, 802), (619, 808), (626, 806.6), (629, 801), (625.6, 797.6), (621.6, 800)], [2.4, 2.6, 2.6, 2.5, 2]),
        stang(h, [(640.6, 808), (637.4, 820), (630, 832), (619, 842), (605, 848.6), (591, 851), (577, 847), (567.4, 837.6), (565.6, 826), (571, 816.6), (580, 813), (589.6, 815.6), (594, 823), (591, 831), (583.6, 833), (578.4, 828.6), (581, 823.6)], [2.6, 2.7, 2.6, 2.5, 2])])
    for y, w in ((740.2, 9.8), (845, 6.6)): omtrek(g, c-w, c+w, -5.4, 5.4, [(-.6, y-3.6), (0, y-3), (0, y+3), (-.6, y+3.6)], 1, 1, 0, STAAL)


# ---- Figuur 16: anker met drakenkoppen ----
def fig_16(g):
    c = 468.7; vierkant_(g, c, 0, [(2.6, 972), (3.4, 976), (3.4, 1102)], 0, STAAL); S = lambda P: [(c+x, y) for x, y in P]+[(c-x, y) for x, y in P[::-1] if x > .1]
    smeed_55(g, S([(0, 951.4), (2, 955.6), (4.6, 961.4), (7, 967.6), (6.8, 971.6), (4, 974), (2.6, 975)]), 4, 2, 4, 0, 0, (), [([(c, 957), (c, 973)], 1)]); smeed_55(g, Point(c, 1010.4).buffer(8.4), 8.4, 1.4, 2.4); smeed_55(g, [(c, 1004.6), (c+5.6, 1010.4), (c, 1016.2), (c-5.6, 1010.4)], 3, 2.6, 5, 0, 5.2)
    oor = [(464.6, 1000), (458, 990.4), (454, 987.4), (451, 989), (448, 988.4), (447, 985), (449.4, 981.8), (446, 977), (441.6, 972.6), (447, 973.2), (453, 976.6), (460, 984), (466, 992.6), (468.6, 996), (468.6, 1002)]
    kop_ = [*vloei([(429, 990.4), (431.6, 995.4), (437, 998.2), (443.4, 997.4), (447, 999.4), (451, 1000.4), (452.6, 1004), (451.6, 1008), (454, 1014.4)], 4), *vloei([(450, 1011.4), (446.4, 1008), (441, 1007), (437, 1008.6), (435.4, 1012), (437, 1016), (441, 1016.8), (445.4, 1015)], 4), *vloei([(444, 1019.4), (440.6, 1021), (447, 1025), (455, 1030), (461, 1037), (465, 1048)], 4), *vloei([(460.6, 1050), (456, 1041), (450.6, 1035), (446.4, 1031.6)], 4), (444.4, 1037.6), *vloei([(442.4, 1033), (440, 1027.6), (435, 1021.6), (431, 1015), (430.4, 1008), (432, 1003), (434.4, 1001)], 4), (430.6, 997)]
    pijl = [*vloei([(459.6, 1091.6), (453, 1098), (447.6, 1103.2), (443.6, 1102.8), (440, 1105), (439, 1108.4), (437, 1114), (433, 1122)], 4), *vloei([(433.4, 1121.8), (442, 1117), (449.6, 1111), (456, 1104), (461, 1097.6)], 4), (464, 1101), (466, 1099)]
    om_as(g, c, lambda h: [smeed_55(h, oor, 4, 1.6, 2.4), smeed_55(h, kop_, 4, 1.8, 2.4, 0, 0, [(447.4, 1003.2, 1.5, 2.8)]), smeed_55(h, pijl, 4, 1.6, 2.4), knop_55(h, 443.4, 1106.6, 3.2, 1.8, 2.6),
        stang(h, [(463.4, 1056), (463, 1068), (459, 1079), (451, 1087.6), (440, 1091), (429.6, 1087.6), (423, 1078.6), (423.6, 1068), (430, 1060), (439.6, 1059), (446.4, 1065), (445.6, 1073), (439, 1076), (434, 1072.4), (437.4, 1067.4), (434.6, 1064.6)], [2.4, 2.6, 2.6, 2.5, 2])])
    vierkant_(g, c, 0, [(9.4, 1048.6), (9.4, 1052), [(9.4, 1052), (11, 1053), (12.4, 1055)], [(12.4, 1056), (11, 1058), (9, 1058.6)], (9, 1061)], 0, STAAL)
    smeed_55(g, Polygon(vloei(S([(3.2, 1096), (3.6, 1104), (6, 1111), (8.8, 1119), (6.8, 1130), (3, 1141), (1.2, 1155.6)]), 4)).buffer(0).difference(Polygon(vloei([(c, 1136), (c-2.6, 1127), (c-4, 1120), (c-3, 1116), (c, 1114.6), (c+3, 1116), (c+4, 1120), (c+2.6, 1127), (c, 1136)], 4)[:-1])), 4, 1.6, 2.6)


# ---- Figuur 17: anker met spiralen en een gespleten voet ----
def fig_17(g):
    c = 644.8; vierkant_(g, c, 0, [(3.2, 978), (3.2, 1138)], 0, STAAL); S = lambda P: [(c+x, y) for x, y in P]+[(c-x, y) for x, y in P[::-1]]
    smeed_55(g, Polygon(vloei(S([(.8, 950), (1.6, 957), (4.6, 964), (7.6, 971), (7, 977), (3.4, 981)]), 4)).buffer(0).difference(Polygon(vloei([(c, 967), (c+2.4, 973), (c+1.8, 977), (c, 978), (c-1.8, 977), (c-2.4, 973), (c, 967)], 4)[:-1])), 4, 1.8, 3)
    om_as(g, c, lambda h: [stang(h, [(638.4, 1016), (637.6, 1006), (632, 998), (624, 995.6), (616, 999.6), (613.6, 1007.6), (617, 1014.6), (624, 1016.6), (630, 1012), (629.4, 1005.4), (623.6, 1004.6)], [2.2, 2.6, 2.6, 2.1]),
        stang(h, [(638.4, 1016), (637.6, 1028), (631, 1040.6), (621, 1052), (612, 1064), (607.6, 1076), (610, 1088), (619, 1095), (629.6, 1095.6), (637, 1090), (638.4, 1081), (634, 1072.6), (625.6, 1069), (617.6, 1073), (616, 1080.6), (620, 1086.4), (627, 1085.6), (629.4, 1080), (625, 1077.4)], [2.4, 2.7, 2.7, 2.6, 2.4, 2]), stang(h, [(637, 1031), (630, 1041), (620, 1047), (610, 1049.6), (601.6, 1050.4)], [2, 2.2, 1.8, .7]),
        stang(h, [(622, 1096), (629.6, 1099), (635, 1105), (634.6, 1112.6), (629.4, 1115.6), (625.6, 1111)], [1.8, 2.2, 2.6, 3.2, 2.8]), stang(h, [(643.4, 1130), (642.8, 1140), (640, 1148), (635, 1152.6), (629, 1149.8)], [1.9, 2.4, 2.8, 2.4, 1.2])])
    for y, w in ((1015.6, 9.4), (1084, 9.6)): omtrek(g, c-w, c+w, -5.4, 5.4, [(-.6, y-3.8), (0, y-3.2), (0, y+3.2), (-.6, y+3.8)], 1, 1, 0, STAAL)


# ---- Figuur 18: rijk anker van architect Voigt te München ----
def veer_18(g, xs, y, rs, th, b, dik):
    """Bandijzer als een kegelveer om een liggende as: xs en rs zijn plaats en straal bij de hoeken th (0 is voor, 90 boven)."""
    n = int(abs(th[-1]-th[0])/15); T = np.linspace(th[0], th[-1], n+1); X, R = np.interp(T, th, xs), np.interp(T, th, rs); d = []
    for i in range(n):
        S = [T[i]+(T[i+1]-T[i])*j/3 for j in range(4)]; r = np.interp(S, th, rs); P = [(e*math.cos(math.radians(a)), e*math.sin(math.radians(a))) for a, e in zip(S, r+dik/2)]+[(e*math.cos(math.radians(a)), e*math.sin(math.radians(a))) for a, e in list(zip(S, r-dik/2))[::-1]]
        a = math.radians((T[i]+T[i+1])/2); s = 1 if T[1] > T[0] else -1; t = (-math.sin(a)*s, math.cos(a)*s); L = math.dist(P[0], P[3]); k = (X[i+1]-X[i])/L; m = sum(np.interp([T[i], T[i+1]], th, rs))/2; mid = (m*math.cos(a), m*math.sin(a)); o = (X[i]+X[i+1])/2-k*(mid[0]*t[0]+mid[1]*t[1])
        d.append({'g': [[STAAL, 1, round(-b/2, 2), round(b/2, 2), [round(v, 2) for q in P for v in (-q[0], q[1])]]], 'm': [1, round(-k*t[0], 5), round(k*t[1], 5), round(o, 2), 0, 1, 0, 0, 0, 0, 1, round(g.H-y, 2)]})
    g.b.d.append({'g': d, 'n': 1})


def fig_18(g):
    c = 556; S = lambda P: [(c+x, y) for x, y in P]+[(c-x, y) for x, y in P[::-1]]
    smeed_55(g, S([(4, 1166), (6.6, 1172), (7.2, 1190), (7.2, 1203), (13, 1208), (19.4, 1214.6), (16.4, 1218.6), (13, 1216.2), (9.4, 1217), (8, 1220), (10.4, 1224.4), (8, 1228), (7.6, 1233.6), (13.4, 1239), (8.4, 1244), (8, 1250), (8, 1275)]), 8, 1.4, 2.6); g.vlak([(c, 1206.6), (c+4, 1211), (c+4, 1276), (c-4, 1276), (c-4, 1211)], 8.4, 0, STAAL)
    vierkant_(g, c, 0, [(5, 1270), (5.4, 1318), (12.6, 1318), (12.6, 1341), (6, 1341.6), (5, 1343), (6.6, 1400), (6.6, 1431), (6.4, 1436), (4.2, 1482)], 0, STAAL)

    def helft(h):
        stang(h, [(551, 1196), (551, 1184), (548.4, 1171), (541.6, 1158.6), (531.6, 1149), (520, 1144), (509, 1145.4), (501, 1151.6), (498.6, 1161), (502.6, 1168.6), (510, 1171.4), (517, 1168), (523, 1163), (529, 1162.4), (533.6, 1168)], [4, 4.4, 4.6, 4.4, 4, 3.6, 2.6, 1.6], 0, 1, .8)
        # De armen met hun krullen
        smeed_55(h, Polygon([(536, 1284), (533, 1280), (524, 1275), (512, 1271), (500, 1269.4), (488, 1269), (476, 1268.4), (474, 1270), (476, 1273.6), (490, 1275.6), (500, 1279), (512, 1284), (522, 1288.6), (530, 1294), (536, 1300)]), 6, 1.6, 4)
        for P, R in (([(500, 1273), (488, 1271.6), (475, 1270.6), (463, 1267), (453, 1260.6), (446.6, 1251), (445, 1242), (447.4, 1234.4), (453, 1231)], [3.4, 2.8, 2.7, 2.8, 2.9]), ([(500, 1275), (488, 1276.4), (476, 1280.6), (467, 1289), (463, 1301), (464.6, 1313), (471, 1324.6), (481, 1333), (490, 1339.6), (496, 1348), (496, 1357), (490, 1361), (484, 1356.6), (480, 1347.6), (476.6, 1342), (472, 1343.4)], [3.6, 3, 3.2, 3.4, 3.4, 3.6, 3.4, 3.2, 2.6]),
                ([(512, 1282), (502, 1283), (494.6, 1288), (492, 1295), (496, 1300.6), (501, 1299), (501.4, 1296)], [3.4, 3, 2.8, 2.4, 1.6]), ([(474, 1330), (484, 1334.6), (496, 1335), (506, 1332), (510, 1326.6), (506.4, 1321.4), (497, 1321.6), (488, 1324), (482, 1323), (481.6, 1319)], [2.6, 3.2, 3, 4, 4.4, 2.8, 2.2, 2.4]),
                ([(547, 1338), (545.6, 1352), (539, 1363), (527, 1372.6), (511, 1381.6), (497, 1390), (489, 1401), (487.6, 1412), (492.6, 1421), (501, 1424.6), (509, 1421), (512, 1413.6), (508.6, 1407.6), (502, 1410)], [3, 3.2, 3.2, 3.2, 2.8, 2]), ([(550, 1340), (549.6, 1356), (546, 1367), (538.6, 1379.6)], [1.6, 2, 1.6, .5]), ([(550, 1432), (548, 1444), (541, 1455), (530, 1461.6), (519, 1461), (512.6, 1454), (513, 1445.6), (522.6, 1441)], [3.4, 3.4, 3.4, 3, 2.6, 1.5])): stang(h, P, R, 0, 1, .85)
        smeed_55(h, [*vloei([(449, 1231), (453, 1228), (460, 1227.8), (465.4, 1233), (469, 1245)], 5), *vloei([(464, 1245.8), (460, 1242.4), (455, 1241.4), (453.4, 1239), (456, 1237), (454.6, 1234), (451.6, 1233)], 4)], 5, 2, 3, 0, 0, (), [([(456, 1231), (462, 1235), (466, 1243)], 1)]); smeed_55(h, [*vloei([(486, 1335), (496, 1339.4), (507, 1340.8), (511, 1338)], 4), *vloei([(512.4, 1342.8), (518, 1346.6), (524, 1353.6)], 4), *vloei([(516, 1351), (509, 1350.4), (505, 1353.6)], 4), *vloei([(501, 1349), (495, 1344), (489, 1341)], 4)], 5, 1.8, 3, 0, 0, (), [([(494, 1340), (508, 1345), (519, 1350)], .8)])
        veer_18(h, [530, 536, 546, 546], 1306, [37, 35, 33, 31], [-90, 0, 150, 200], 7, 3); veer_18(h, [516, 520, 526, 530], 1306, [12, 14, 22, 37], [-90, 0, 150, 270], 6, 2.6)
        rol(h, (502.4, 1310), (c, 1310), 4, 0, .8, [(.4, 0), (4, .085), (8, .087), (8, .13), (4, .135), (4, .15), (6.4, .152), (6.4, .24), (4, .245), (4, 1)], mat=STAAL); rol(h, (516.6, 1413.4), (c, 1413.4), 3.6, 0, .8, [(.4, 0), (1.8, .14), (2.6, .27), (5.6, .34), (5.6, .43), (3.4, .46), (3.4, 1)], mat=STAAL)
        gedraaid(h, c-9, 0, [('t', 1481, 1499, 9), (.2, 1499)], None, 0, STAAL)
    om_as(g, c, helft); gedraaid(g, c, 0, [(5, 1400.6), (21, 1400.6), [(21.6, 1401.4), (21.4, 1408), (18, 1420), (15, 1430)], (14, 1431), (5, 1431)], None, 0, STAAL); zuil(g, c, [(4, 1478), (4.6, 1492), [(8, 1494), (8.8, 1501), (6.6, 1507.6), (.6, 1510.4)]])


@blad(B_55, 'IJzeren kolommen, enz.', (18, 8), 1571)
def _(b, H):
    g = Gevel(b, H)
    for f, grof in (*[(f, (1, 1)) for f in (fig_1, fig_2, fig_3)], (fig_4, (1, 1)), (fig_5, (1, 1)), (fig_6, (1, 1)), (fig_7, (1, 1)), (fig_8, (1, 1)), (fig_9, (1, 1)), (fig_10, (1, 1)), *[(f, (1, 1)) for f in (fig_11, fig_12, fig_13, fig_14, fig_15, fig_16, fig_17, fig_18)]): ROOSTER[:] = grof; f(g)
