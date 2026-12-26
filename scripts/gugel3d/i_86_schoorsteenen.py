"""Gugel, plaat II.31: schoorsteenen der Italiaansche, Hollandsche en Duitsche Renaissance."""
from i_85_schoorsteenen import *

B_86 = '120L'
ROODBRUIN = BR                                                        # gebakken aarde en geverfd hout in de tint van rooden zandsteen


def beide_(g, c, doe):
    """Teken doe() en hetzelfde nog eens gespiegeld om de as c."""
    doe(); gespiegeld(g, c, doe)


def kralen(g, lijn, stap, w, h, uit, mat=N, dicht=0):
    """Langwerpige kralen op gelijke afstand langs een lijn."""
    L = LineString(lijn); n = max(1, round(L.length/stap)); D = L.length/n
    def maak():
        for i in range(n):
            a, b = L.interpolate(D*(i+.5)-.3), L.interpolate(D*(i+.5)+.3); bol(g, a.x, a.y, h, w, draai=math.degrees(math.atan2(b.x-a.x, a.y-b.y)), hoog=h*1.1, uit=uit, mat=mat)
    g.samen(maak)


def zacht(p, r, f=.12):
    """Een omtrek waarvan de hoeken minstens straal r hebben, zodat een lijst erlangs past."""
    return (p if hasattr(p, 'area') else Polygon(p).buffer(0)).buffer(-r).buffer(2*r).buffer(-r).simplify(f)


# ---- Rankwerk ----
def roset_(g, x, y, r, uit, m, n=6):
    g.samen(lambda: [bloemblad(g, x, y, r, r*3.3/n, 360/n*i, r*.34, uit, .4, m, .6) for i in range(n)]+[bol(g, x, y, r*.24, r*.24, hoog=r*.42, uit=uit, mat=m)])


def rol_(g, x, y, r, kant, begin, uit, m, aan=None, slag=1., n=6):
    """Een rank die om een roset heen krult; `aan` is de weg erheen."""
    p = voluut(x, y, r, kant, begin, slag, None, .62); p = vloei([*aan, p[0]], 5)[:-1]+p if aan else p; steel(g, p, r*.17, r*.09, uit, 1.3, m); roset_(g, x, y, r*.66, uit, m, n)


def waaier_(g, x, y, l, w, uit, m, hoeken, draai=0):
    """Een bosje bladen vanuit een punt."""
    top = max(abs(a) for a in hoeken) or 1; g.samen(lambda: [bloemblad(g, x, y, l*(1-.3*abs(a)/top), w, draai+a, w*.45, uit, .6, m) for a in hoeken])


def arabesk_(g, cx, cy, L, h, uit, m, n=6):
    """Liggend bladwerk uit een roset: naar beide zijden een steel met krullen, bladparen en een knop aan het eind."""
    a = L/2; roset_(g, cx, cy, h*.27, uit, m, n)
    def maak():
        for s in (-1, 1):
            X = lambda t: cx+s*a*t; steel(g, [(X(.12), cy), (X(.9), cy)], h*.045, h*.03, uit, 1.2, m); bloemblad(g, X(.84), cy, a*.16, h*.2, s*90, h*.1, uit, .8, m); bol(g, X(.56), cy, h*.1, h*.1, hoog=h*.13, uit=uit, mat=m)
            for t in (-1, 1):
                krul_om(g, X(.36), cy+t*h*.28, h*.17, -s*t, 90 if t < 0 else 270, 1.1, .34, vloei([(X(.2), cy), (X(.25), cy+t*h*.3), (X(.3), cy+t*h*.42)], 4), uit, m); krul_om(g, X(.68), cy+t*h*.3, h*.14, s*t, 90 if t < 0 else 270, 1.1, .36, vloei([(X(.84), cy), (X(.8), cy+t*h*.3), (X(.74), cy+t*h*.42)], 4), uit, m)
                [bloemblad(g, X(p), cy, l*h, h*.17, s*(90+t*b), h*.09, uit, .7, m) for p, l, b in ((.08, .46, 58), (.44, .44, 46), (.76, .42, 40))]
    g.samen(maak)


def golf_(g, X, y, r, uit, m, s=1, n=6):
    """Een golvende rank langs de punten X: om en om een krul met een roset, met bladen in de hoeken. s = 1 begint boven langs."""
    d = 1 if X[-1] > X[0] else -1
    for i, x in enumerate(X):
        k = s if i % 2 == 0 else -s; v = X[i-1] if i else x-d*r*2.4; f = min(.62, abs(x-v)/r*.26); a = [(v, y+k*r*(1 if i else .3)), (v+d*r*f, y+k*r*(.8 if i else .2)), ((v+x)/2, y), (x-d*r*f, y-k*r*.8)]
        rol_(g, x, y, r, k*d, 90*k, uit, m, a, 1., n); H = lambda b: b if d > 0 else -b; V = lambda b: b if k > 0 else 180-b
        [bloemblad(g, (v+x)/2+d*p*r, y+k*q*r, l*r, w*r, V(H(b)), r*.2, uit, .6, m) for p, q, l, w, b in ((.06, .1, 1., .4, 140), (.1, .2, .85, .38, 176), (.2, .1, .7, .34, 112), (-.06, -.1, 1., .4, -40), (-.1, -.2, .85, .38, -4), (-.2, -.1, .7, .34, -68))]
        [bloemblad(g, x+r*1.03*math.sin(b), y-r*1.03*math.cos(b), r*.5, r*.34, math.degrees(b)+c, r*.16, uit, .6, m) for b, c in ((math.radians(V(H(e))), V(H(e+z))-V(H(e))) for e, z in ((62, 40), (118, 40)))]


def kandelaber(g, c, y0, y1, b, uit, m, stap=None):
    """Een staand ornament in een paneel: vaasjes en bladparen op een steel."""
    h = stap or b*2.2; n = max(1, round((y1-y0)/h)); h = (y1-y0)/n; steel(g, [(c, y1), (c, y0+h*.2)], b*.05, b*.04, uit, 1.2, m)
    def maak():
        for i in range(n):
            y = y1-h*i
            if i % 2: krul_om(g, c-b*.24, y-h*.3, b*.17, -1, 270, 1.1, .4, None, uit, m); krul_om(g, c+b*.24, y-h*.3, b*.17, 1, 270, 1.1, .4, None, uit, m); bol(g, c, y-h*.3, b*.12, h*.12, hoog=b*.17, uit=uit, mat=m)
            else: bol(g, c, y-h*.2, b*.24, h*.13, hoog=b*.24, uit=uit, mat=m); g.vlak((c-b*.16, y-1.4, c+b*.16, y-.2), uit+b*.12, 1, m, klein=.1)
            for s in (-1, 1): bloemblad(g, c, y-h*.4, h*.5, b*.24, s*38, b*.13, uit, .6, m); bloemblad(g, c, y-h*.5, h*.36, b*.2, s*105, b*.1, uit, .6, m)
            bloemblad(g, c, y-h*.5, h*.42, b*.24, 0, b*.15, uit, .7, m)
    g.samen(maak)


# ---- Figuur 1: de schouw uit het dogenpaleis ----
KAP_1 = [(978, 290), (978, 317), (960, 318), (940, 321), (920, 328), (900, 338), (880, 351), (862, 367), (846, 387), (835, 404)]


def loof_1(g, m):
    """Het bladwerk op de console: een grote rank om een roset, een kleine ernaast en een steel die in den punt uitloopt."""
    S_ = lambda p, r0=1.1, r1=.8: steel(g, vloei(p, 5), r0, r1, 0, 1.2, m); B = lambda x, y, l, w, a: bloemblad(g, x, y, l, w, a, w*.42, 0, .6, m)
    rol_(g, 838, 336, 17, 1, 50, 0, m, [(814, 386), (807, 364), (806, 342), (813, 323), (827, 312), (842, 310.6)], 1., 9); rol_(g, 888, 312.6, 8.6, -1, 250, 0, m, [(848, 359), (859, 341), (870, 328), (879, 322)], 1., 7)
    S_([(897, 316), (912, 310), (934, 306), (965, 303)], 1., .6); S_([(804, 388), (800, 356), (801, 326), (806, 305)], .9, .7); S_([(818, 386), (827, 374), (842, 364)], 1.3, .8)
    g.samen(lambda: ([B(x, y, l*1.1, 7, a) for x, y, l, a in ((813, 323, 9, -10), (819, 316, 9, 6), (827, 311, 8.6, 24), (836, 309.6, 9, 44), (846, 311, 11, 66), (853, 316, 13, 84), (856, 326, 11, 112))], [B(814, 390, l, 6.6, a) for l, a in ((22, -34), (27, -14), (24, 8), (22, 30), (17, 52), (12, 78), (10, -70))], [B(x, y, 13, 6, a) for x, y, a in ((800.4, 372, 28), (800, 358, -8), (800, 346, 26), (800.6, 332, -4), (802, 320, 24), (843, 364, 20), (843, 364, 62), (836, 368, 96), (862, 338, 26), (864, 336, 84), (876, 324, -34), (875, 325, 120), (862, 306, 70), (870, 309, 40))], [B(x, y, l, 3.4, 90+s*46) for x, y, l in ((902, 313, 8), (911, 310.6, 8), (921, 308.4, 7), (931, 306.6, 6.4), (941, 305.4, 5.4), (950, 304.4, 4.6)) for s in (-1, 1)]))


def console_1(g, voor=1):
    """De zijkant van de console, van den muur (787) tot de voorkant (977); met voor=0 alleen het snijwerk op de andere zijde."""
    rand = vloei(KAP_1[1:], 4); vorm_ = Polygon([(787, 290), KAP_1[0], *rand, (787, 404)]); m = MARMER
    if voor: g.vlak(vorm_, 0, 43, m)
    rand_(g, vorm_, 'r1+1.4 r1+0 k1.4-1', 0, 1, m); binnen = vorm_.buffer(-3.4, join_style=2); veld_ = vorm_.buffer(-10, join_style=2); rand_(g, veld_, 'r1.2+1.4 k1.2-1.4', 0, 1, m); kralen(g, list(vorm_.buffer(-6.6, join_style=2).exterior.coords), 9, 2.8, 1.7, 0, m)
    loof_1(g, m)
    v2 = Polygon([(791, 405), (838, 405), (825, 443), (791, 443)])
    if voor: g.vlak(v2, -1, 41, m)
    rand_(g, v2, 'r1+1.4 r1+0 k1.2-1', -1, 1, m); rand_(g, v2.buffer(-7.6, join_style=2), 'r1+1.4 k1.2-1.4', -1, 1, m); kralen(g, list(v2.buffer(-5, join_style=2).exterior.coords), 4.6, 1.5, 1.3, -1, m)
    if voor:                                                           # het omgekrulde blad onder de console
        weg = vloei([(845, 402), (856, 402), (870, 392), (888, 372), (906, 352), (920, 341), (936, 334), (946, 335), (952, 343)], 6); w2 = vloei([(921, 338), (936, 326), (952, 322), (966, 324)], 5)
        for w, r in ((weg, 2.4), (w2, 1.8)): g.vlak(LineString(w).buffer(r), -5, 38, m)
        for u in (-6, -14, -21.5, -29, -37): steel(g, [(x+.8, y+1.6) for x, y in weg], 1.7, 1.2, u, mat=m)
        for x, y, r, k, b in ((966, 333, 10, 1, 90), (848, 394, 7.4, -1, 270), (843, 411, 8, 1, 0)): g.vlak(Point(x, y).buffer(r*.82, quad_segs=8), -5, 38, m); krul_om(g, x, y, r, k, b, 1.7, .3, None, -4.6, m)
        g.vlak(Point(932, 342).buffer(5, quad_segs=6), -5, 38, m); g.vlak(Polygon(vloei([(836, 406), (850, 410), (849, 420), (838, 430), (834, 442)], 4)+[(825, 443)]), -4, 38, m)


def zuil_1(g, c, u):
    """Het zuiltje als een kandelaar: een gewonden schacht op een baluster met bladeren."""
    m = MARMER; omtrek(g, c-20, c+20, -u-20, -u+20, [(3.4, 443.4), (3.4, 448), (2, 449), (2, 451), (0, 452.6)], mat=m); gedraaid(g, c, u, [(17, 452), [(17, 453), (15, 460), (13, 470)], ('t', 470, 475.6, 15.6), (13, 476), (13.4, 479)], mat=m)
    for a in range(0, 360, 45): rondom_as(g, c, u, a, lambda: (bloemblad(g, c, 471, 16, 8, 0, 3, u+12.6, mat=m), *([krul_om(g, c, 457, 3.4, 1, 90, 1.3, .34, None, u+17.4, m)] if a % 90 == 45 else [])))
    mantel(g, c, u, [(10.6, 478), (10.6, 567)], 478, 567, lambda k: setattr(k, 'h', .1+3.6*np.sqrt(np.clip(1-(2*((q := 8*(k.X-c)/(2*math.pi*10.6)-(k.Y-478)/17)-np.floor(q))-1)**2, 0, 1))), 4, .5, mat=m); gedraaid(g, c, u, [(19.6, 567), (19.6, 570.4), (17, 571), (17, 575.6), ('t', 576, 583.4, 24), (18, 583.8), (18, 587.6), (20, 588), (20, 591)], mat=m)
    for y, r, n, d in ((573.4, 16.6, 16, 1.7), (579.6, 23, 14, 2), (585.8, 17.6, 16, 1.7)): g.samen(lambda: [g.zet(m, 9, round(c+r*math.sin(t), 2), round(g.H-y, 1), [d, d, d, round(-u-r*math.cos(t)+d*.4, 2), d]) for t in (2*math.pi*i/n for i in range(n))])
    gedraaid(g, c, u, [(17, 591), [(17, 592), (16.4, 601), (18, 616), (21, 633), (22.6, 650), (21.4, 662), (17, 674), (12.6, 684), (13, 689.6)]], mat=m)
    for a in range(0, 360, 45): rondom_as(g, c, u, a, lambda: steel(g, [(c, 690), (c, 676)], 1.6, 1.4, u+12.6, mat=m))
    B = lambda y: float(np.interp(y, (591, 601, 616, 633, 650, 662, 674, 684, 690), (17, 16.4, 18, 21, 22.6, 21.4, 17, 12.6, 13)))
    for a in range(0, 360, 60):                                        # acanthusbladen onder, hangende trossen boven
        rondom_as(g, c, u, a, lambda: g.samen(lambda: [bloemblad(g, c+s*q, y, 12, 6.4, s*(30-3*q), 2.4, u+B(y-5)-1, .8, m) for y, q in ((688, 1), (678, 2.4), (668, 3.4)) for s in (-1, 1)]+[bloemblad(g, c, 676, 26, 7, 0, 3, u+20, .8, m)]))
        rondom_as(g, c, u, a+30, lambda: g.samen(lambda: [bol(g, c+dx, y, 2.4, 2.8, hoog=3, uit=u+B(y)-.8, mat=m) for dx, y in ((0, 616), (-2.4, 621), (2.4, 621), (-3.6, 626.6), (0, 627), (3.6, 626.6), (-2.4, 632), (2.4, 632), (0, 637))]+[bloemblad(g, c, 612, 18, 3, s*24, 1.6, u+16.4, .5, m) for s in (-1, 1)]))


def palm_1(g, x, U, m, waaier=1):
    """De palmet van het fries, met een bladpaar op den steel."""
    steel(g, [(x, 232), (x, 197)], 2.2, 1.2, U, 1.3, m); [bloemblad(g, x, 200, 16, 5, s*78, 2.4, U, .6, m) for s in (-1, 1)]
    if waaier: g.samen(lambda: [bloemblad(g, x, 194, 22-abs(i)*.8, 5.6, i*25, 2.8, U, .1, m, .7) for i in range(-4, 5)]+[bol(g, x, 192, 3, 4, hoog=4, uit=U, mat=m)])


def boom_1(g, x, U, m, zijden=(-1, 1)):
    """De bladstengel tusschen twee ranken."""
    steel(g, [(x, 232), (x, 173)], 1.9, 1., U, 1.3, m); bloemblad(g, x, 178, 9, 5, 0, 2, U, .6, m)
    g.samen(lambda: [(bloemblad(g, x, y, l, 6, s*62, 2.6, U, .4, m), bloemblad(g, x+s*l*.72, y-l*.36, l*.55, 5, s*142, 2.4, U, .6, m)) for s in zijden for y, l in ((206, 13), (198, 20), (187, 19), (178, 14))]+[bloemblad(g, x, 232, 11, 5, s*42, 2, U, .6, m) for s in zijden])


def rank_1(g, p, s, U, m):
    """Van de palmet op p naar de zijde s: de grooten rank, een kleine krul, een hoorn met bloemen en losse stengels."""
    X = lambda d: p+s*d; B = lambda d, y, l, w, a: bloemblad(g, X(d), y, l, w, s*a, w*.42, U, .6, m); S_ = lambda P, r0, r1: steel(g, vloei([(X(d), y) for d, y in P], 5), r0, r1, U, 1.2, m)
    rol_(g, X(13), 211, 9.6, s, 210 if s > 0 else -30, U, m, [(X(1), 231), (X(2.6), 222)], 1., 7); rol_(g, X(76), 222, 9.8, s, 90+20*s, U, m, [(X(2), 231), (X(15), 231), (X(29), 226), (X(42), 217), (X(57), 211)], 1., 7); krul_om(g, X(55), 226, 4.4, -s, 90, 1.2, .36, [(X(44), 218), (X(49), 220)], U, m)
    S_([(39, 222), (46, 212), (49.6, 193)], 1.5, 5.8); S_([(43.6, 215), (52, 211)], .8, .8); S_([(45.6, 206), (55, 203)], .8, .8); bol(g, X(50), 191.4, 7.4, 2.2, hoog=6.6, uit=U, mat=m); roset_(g, X(50), 180, 6, U+1, m, 7); [roset_(g, X(50+d), 186, 4, U, m, 5) for d in (-8, 8)]; g.samen(lambda: [B(50, 176, 8, 4, a) for a in (-28, 0, 28)]+[bol(g, X(50+d*q), y, 1.9, 1.9, hoog=2.4, uit=U, mat=m) for q in (-1, 1) for d, y in ((10, 192.6), (12, 195.6), (9.6, 196.4), (11, 199.4))])
    S_([(33, 219), (22, 206), (25, 190)], 1., .7); g.samen(lambda: [B(25, 192, l, 4.6, a) for l, a in ((14, -38), (18, 0), (14, 38), (9, -80), (9, 80))]+[B(23.6, 200, 11, 4.4, a) for a in (72, -60)]); roset_(g, X(25), 183, 3.4, U+1.4, m, 5)
    S_([(57, 216), (62, 202), (66, 185)], .9, .6); bol(g, X(66), 181, 2.6, 4, hoog=3, uit=U, mat=m); g.samen(lambda: [B(62, 202, 9, 4, a) for a in (-40, 66)]+[B(64, 193, 7, 3.4, a) for a in (-44, 60)]+[B(66, 212, 13, 5, 74), B(60, 212, 10, 4, 20)])


def fig_1a(g):
    """De witmarmeren schouw uit de Camera degli Scarlatti, met een zwaar hoofdgestel op consoles en slanke zuiltjes."""
    D, U, C, m = -150, 40, 410.5, MARMER; V = [(136, D), (136, U), (2*C-136, U), (2*C-136, D)]
    romp(g, V, [(48, 112), (48, 116), [(47, 117), (39, 120), (35, 125)], (34, 126), (34, 130), (31, 131), (31, 139), (19, 139.6), [(18, 141), (16, 148), (12, 149)], (11, 150), (10, 157), (8, 158), [(7, 160), (2, 165), (0, 169)], (0, 233), (10, 233.6), (10, 238), (7, 238.6), [(6.6, 240), (5, 246)], (4, 247), (4, 277), (5.6, 278), (5.6, 284), (3, 285), (1, 288.6)], m, 5, lijf=V)
    rondom_(g, V, 34, lambda h, L: h.samen(lambda: [bloemblad(h, L/n*i+2, 129.6, 5, 4, 0, 1.4, 0, mat=m) for n in (round(L/7),) for i in range(n)])); eieren_(g, V, 17, 141, 148.6, 14.4, 3.4, m); tanden_(g, V, 10.4, 151, 156.4, 7.4, 1.8, mat=m); eieren_(g, V, 5.4, 239.6, 246, 14.6, 2.8, m)
    beide_(g, C, lambda: (boom_1(g, 140, U, m, (1,)), rank_1(g, 228, -1, U, m), palm_1(g, 228, U, m), rank_1(g, 228, 1, U, m), boom_1(g, 320, U, m), rank_1(g, C, -1, U, m))); palm_1(g, C, U, m)
    for p, q in ((V[0], V[1]), (V[2], V[3])): op_schuin(g, p, q, lambda h: (boom_1(h, 140, 0, m, (1,)), rank_1(h, 230.6, -1, 0, m), palm_1(h, 230.6, 0, m), rank_1(h, 230.6, 1, 0, m), boom_1(h, 321.4, 0, m, (-1,))), 135.6, 325.6)
    for x in (150, 280, C, 2*C-280, 2*C-150): rand_(g, Point(x, 262).buffer(14.6, quad_segs=14), 'r1+1.6 r1+0 k1.4-1', U+4, 1, m); g.knop(x, 262, 11.6, 'k3+2.6', U+4, mat=m)
    beide_(g, C, lambda: [arabesk_(g, x, 262, 96, 26, U+4, m, n) for x, n in ((215, 8), (345, 6))])
    for p, q in ((V[0], V[1]), (V[2], V[3])): op_schuin(g, p, q, lambda h: (arabesk_(h, 215, 262, 96, 26, 4, m, 8), [(rand_(h, Point(x, 262).buffer(14.6, quad_segs=14), 'r1+1.6 r1+0 k1.4-1', 4, 1, m), h.knop(x, 262, 11.6, 'k3+2.6', 4, mat=m)) for x in (150, 280)]), 120, 310)
    koord_(g, V, 5.6, 281, 1.4, 6)
    def kant():
        op_schuin(g, (135.4, D), (135.4, U), console_1, 787, 977); op_schuin(g, (178.4, U), (178.4, D), lambda h: console_1(h, 0), 977, 787)
        g.vlak((139, 294, 175, 334), U+1.6, 14, m); w = Polygon(vloei([(146, 304), (156.8, 306), (168, 304), (169, 318), (165, 331), (156.8, 341), (149, 331), (145, 318), (146, 304)], 5)).buffer(0); g.vlak(w, U+4, 10, m); rand_(g, zacht(w, 3.2), 'r1.4+1.4 r1.2-1', U+4, 1, m); g.vlak(w.buffer(-3).intersection(Polygon([(144, 306), (152, 306), (170, 330), (170, 338), (162, 338)])), U+5.6, 2, m)
        [krul_om(g, 157+s*8, 300, 4.6, s, 90, 1.3, .36, None, U+1.8, m) for s in (-1, 1)]; waaier_(g, 157, 303, 9, 5, U+1.8, m, (-40, 0, 40)); waaier_(g, 157, 350, 13, 6, U-3, m, (-60, -30, 30, 60)); krul_om(g, 140.6, 326, 4, -1, 90, 1.2, .4, None, U+1.8, m); krul_om(g, 173.4, 326, 4, 1, 90, 1.2, .4, None, U+1.8, m)
        op_schuin(g, (138, D+82), (176, D+82), lambda h: blad_op(h, 19, 343, 397, 33, 0, 5, m), y1=397, leun=(0, 1.1)); op_schuin(g, (138, D+50), (176, D+50), lambda h: blad_op(h, 19, 411, 441, 30, 0, 4, m), y1=441, leun=(0, .46))
        zuil_1(g, 157, D+21.5); omtrek(g, 137.4, 176.6, -D-42, -D+4, [(-1, 690), ('t', 691, 698.6, 4), (0, 699), (0, 703), (4, 704), ('t', 704, 710, 5.6), (5.6, 710.6), (6.6, 711), (6.6, 717)], mat=m)
        omtrek(g, 131, 183, -D-46, -D+4, [(0, 717), (6, 723.4), (6, 748)], mat=m); g.vlak((138, 289, 176, 717), D-.6, -D+32, m)
    beide_(g, C, kant); balk(g, 187, 2*C-187, [(D-30, 717.4), (D+46, 717.4), (D+51, 723.4), (D+51, 748), (D-30, 748)], m)


def fig_1b(g):
    """Dezelfde schouw van opzij, met een moot van het hoofdgestel."""
    m = MARMER; g.vlak([(787, 110), (1028, 110), (1026, 114), *vloei([(1024, 115), (1016, 117), (1012, 122)], 4), (1011, 123), (1010, 130), (999, 130.6), *vloei([(998, 132), (995, 139), (990, 143)], 4), (988, 144), (988, 148), (985, 149), *vloei([(984, 152), (980, 158), (977, 162)], 4), (977, 227.6), (989, 228), (989, 233), *vloei([(987, 234), (985, 239), (982, 242)], 4), (981, 262), (983, 270), (983, 283), (979, 289.6), (787, 289.6)], 0, 70, m)
    g.vlak((787, 266, 953.6, 281.4), .8, 60, m); console_1(g); op_schuin(g, (787, 0), (977, 0), lambda h: None, 787, 977)
    zuil_1(g, 808, -21.5); omtrek(g, 790, 829, .4, 43, [(-1, 690), ('t', 691, 698.6, 1.4), (0, 699), (0, 703), (1.6, 704), ('t', 704, 710, 2.6), (2, 710.6), (2, 717)], mat=m); g.vlak([(804, 717), (831, 717), (837, 723), (837, 748), (808, 748), (808, 723)], -1, 60, m)
    g.vlak([(789.6, 266), *vloei([(782, 266.6), (770, 270), (761, 279), (758, 292)], 5), (758, 717), (789.6, 717)], -.6, 43, m)


# ---- Figuur 2: Leipzig ----
def fig_2(g):
    """De overladen schouw uit het stadhuis te Leipzig, op twee hermen met leeuwenkoppen."""
    U, C = 44, 411.6; V = [(296, 0), (296, U), (2*C-296, U), (2*C-296, 0)]
    g.baksteen((318, 518, 2*C-318, 681), 30, 15, uit=-14, voeg=.8, diep=9)
    romp(g, V, [(26, 451.6), (26, 455), [(25, 456), (20, 459), (17, 463)], (16, 463.6), (16, 465), (14, 465.6), (14, 472.6), (8, 473), [(7.6, 474), (6, 478), (2, 481)], (0, 481.6), (0, 502), (4, 502.6), (4, 505.6), [(3.6, 506), (2, 508)], (2, 511), (.6, 511.6), (.6, 517.6)], N, 6); eieren_(g, V, 5.4, 473.6, 480.4, 8.4, 2.6)
    def fries():
        kop(g, 311, 491.4, 13, U, 'blad'); [krul_om(g, x, y, r, s, b, 1.3, .36, None, U) for x, y, r, s, b in ((324.6, 487, 4.4, 1, 90), (331.6, 496, 4.4, -1, 270), (341, 487.4, 4.2, -1, 90), (342.6, 496.6, 3.8, 1, 270), (386, 487, 4.6, 1, 90), (388, 497, 3.8, -1, 270), (397.4, 488.6, 4.2, -1, 90))]
        waaier_(g, 359.6, 492, 10.6, 5, U, N, (-135, -90, -45, 0, 45, 90, 135)); bol(g, 359.6, 492, 2.4, 2.4, hoog=4, uit=U); bol(g, 376.6, 491.6, 2.2, 8.4, hoog=2.6, uit=U, punt=1); [bloemblad(g, x, y, l, 4, a, 2, U) for x, y, l, a in ((320, 498, 10, 60), (337, 500, 10, 20), (366, 500, 9, 70), (394, 499, 9, 70))]
    beide_(g, C, fries); kop(g, C, 491.6, 14, U, 'krul', baard=.3)
    for p, q in ((V[0], V[1]), (V[2], V[3])): op_vlak(g, p, q, lambda h, L: arabesk_(h, L/2, 491.6, L-4, 17, 0, N))
    omtrek(g, 296, 2*C-296, -U-3, 0, [(6, 681), (6, 684), [(5.6, 685), (2, 687)], (0, 688), (0, 698), (1.6, 699), (1.6, 702)])
    def herm(c, k):
        """Een herm: een borstbeeld in een mantel op een gebaarden kop met krullen, daaronder een schacht die naar beneden smaller wordt."""
        g.vlak((c-8, 518, c+8, 681), 14, 28); u = U-10; B = lambda y: float(np.interp(y, (540, 600, 640, 673), (13, 12, 9.4, 6.4)))
        omtrek(g, c-14, c+14, -U+3, -U+31, [(8, 517.8), (8, 520), (6, 520.6), [(5.6, 522), (4, 527), (2, 531)], (1, 531.6), (1, 534), (4.6, 535), (4.6, 537.4), (1, 540)]); [bloemblad(g, c-12+6*i, 533, 11, 5.4, 0, 2.4, U-1.6) for i in range(5)]
        g.vlak([(c-B(540), 540), (c+B(540), 540), (c+B(600), 600), (c+B(640), 640), (c+B(673), 673), (c-B(673), 673), (c-B(640), 640), (c-B(600), 600), (c-B(540), 540)], u, 18); rand_(g, [(c-8, 639), (c+8, 639), (c+5.4, 672), (c-5.4, 672)], 'r1+1.4 k1-1.4', u, 1); [rand_(g, (c+s*9-2.4, 541, c+s*9+2.4, 560), 'r.8+1 k.8-1', u, 1) for s in (-1, 1)]
        steel(g, vloei([(c-1, 641), (c+3, 647), (c-3, 654), (c+2, 661), (c, 670)], 5), 1.6, 1.2, u); steel(g, vloei([(c+2, 641), (c-2, 647), (c+3, 655), (c-1, 662)], 5), 1.2, .8, u); bloemblad(g, c, 660, 10, 5, 180, 2, u)
        omtrek(g, c-7, c+7, -U+12, -U+28, [(0, 672.6), ('t', 673, 677, 1.6), (1, 677.4), (3, 678), (3, 681)])
        P = lambda *p: vloei([(c+x, y) for x, y in p], 5)
        def borst(z):
            """De schouders met den mantel en de gebogen armen."""
            z.vorm(Polygon(P((-9, 563), (-4, 560), (4, 560), (11, 563), (17, 572), (19, 586), (16, 596), (-16, 596), (-19, 586), (-17, 572), (-9, 563))).buffer(0), 14, 10)
            if k:
                for v, w, h in ((P((-9, 562), (0, 573), (9, 562)), 4.4, 19), (P((-12, 564), (-2, 578), (7, 572)), 3.6, 17), (P((14, 568), (18, 580), (18, 590)), 8, 15), (P((18, 590), (8, 593), (-3, 588), (-6, 579)), 6, 20), (P((-14, 568), (-17, 580), (-13, 592)), 7, 14)): z.streng(v, w, h, 3, w*.6)
                z.streng(P((-6, 580), (-5, 574), (-1, 571)), 4.4, 20, 2, 3); [z.groef(P(*p), 2, 2) for p in (((-10, 574), (-12, 582), (-9, 590)), ((2, 580), (1, 588)), ((12, 572), (13, 582), (11, 589)))]
            else:
                for v, w, h in ((P((-16, 566), (-10, 567), (-3, 563)), 5, 16), (P((3, 562), (12, 565), (18, 576)), 7, 18), (P((-2, 563), (4, 571), (10, 580)), 4, 18), (P((-15, 570), (-17, 580), (-13, 588)), 8, 15), (P((-14, 589), (0, 586), (15, 589)), 7, 20), (P((16, 574), (18, 582), (16, 590)), 7, 16)): z.streng(v, w, h, 3, w*.6)
                [z.groef(P(*p), 1.8, 1.8) for p in (((-9, 566), (-10, 576), (-7, 583)), ((-3, 569), (-3, 582)), ((8, 569), (10, 578), (9, 584)))]
        beeld_48(g, (c-23, 552, c+23, 600), borst, .55, u-4, 1, N, 2, .5, 1, 0, None, B_86); kop(g, c+(2 if k else 0), 549, 17, u+1, 'golf' if k else 'blad', baard=0 if k else .4)
        kop(g, c, 621, 30, u-2, 'leeg'); g.samen(lambda: [f(s, *w) for f in (lambda s, x, y, r, b, h: bol(g, c+s*x, y, r, r, hoog=r*.9, uit=u+1+h), lambda s, x, y, r, b, h: krul_om(g, c+s*x, y, r*.8, s, b, 1.4, .4, None, u+2+h+r*.5)) for s in (-1, 1) for w in ((6.4, 603, 5.4, 90, 6), (14, 605, 5.6, 60, 2), (18.4, 614, 5.4, 30, 0), (18.6, 624, 5.2, 0, 0), (15.4, 633, 5, 300, 0))]+[bloemblad(g, c+s*.6, 628, 10, 4.4, s*108, 3, u+8) for s in (-1, 1)]+[bloemblad(g, c+x, 634, 7, 4.4, 180-x*3, 3, u+3) for x in (-5, 0, 5)]); g.vlak(affinity.scale(Point(c, 617).buffer(1, quad_segs=10), 20, 19), u+1, 6)
    herm(308.6, 0); herm(514.6, 1)
    # het bekroonende stuk: een geveltje met rolwerk, een schild en een beeld
    R = [(322.6, 451.6), *vloei([(320, 440), (324, 431), (332, 427.4), (339, 424), (340, 419)], 5), (337.6, 418.6), (337.6, 409.4), (351, 409.4), *vloei([(348, 402), (351.6, 395), (359, 393), (366, 397), (373, 398), (374, 388), (380, 392), (387, 385), (386, 377), (378, 370), (388, 364), (395, 367), (394, 357), (400, 348)], 5), (C-9, 346.6)]; g.vlak(Polygon(R+[(2*C-x, y) for x, y in R[::-1]]).buffer(0), 14, 6)
    omtrek(g, 338, 2*C-338, -20, -2, [(0, 410), (1, 410.4), (1, 412), (-1, 412.6), (-1, 416), (1, 416.6), (1, 418)])
    def rolwerk_():
        for x, y, r, s, aan in ((332.6, 440, 11.4, 1, [(354, 414), (352, 428), (342, 431)]), (358, 403, 8.4, 1, [(396, 396), (380, 399), (368, 396)]), (381, 438, 8, -1, [(357, 414), (366, 425)]), (344, 423, 5.6, -1, None), (397, 443, 6, 1, None), (389, 371, 5.6, 1, [(396, 392), (398, 380), (394, 370)])): krul_om(g, x, y, r, s, 90, 1.7, .36, vloei(aan, 5) if aan else None, 14)
        for x, y, l, w, a in ((352, 450, 22, 7, 8), (360, 450, 26, 8, -4), (366, 450, 24, 8, 10), (373, 450, 20, 7, -10), (392, 407, 24, 9, -40), (394, 400, 30, 9, -20), (384, 408, 20, 8, -62), (372, 408, 18, 7, 6), (393, 450, 15, 7, 6), (396, 384, 20, 7, -32)): bloemblad(g, x, y, l, w, a, 4, 14)
    beide_(g, C, rolwerk_); g.vlak(affinity.scale(Point(C, 415).buffer(1, quad_segs=14), 19, 32), 20, 8)
    schild = affinity.scale(Point(C, 415).buffer(1, quad_segs=16), 18, 31); rand_(g, schild, 't4+3.4', 20, 1)
    def figuur_(k): k.vorm(affinity.scale(schild, .78, .78), 4, 9).bol(C, 396, 5, 6, 8).vorm(Polygon(vloei([(C-6, 404), (C+6, 404), (C+9, 418), (C+5, 436), (C-6, 436), (C-9, 418)], 4)), 7, 6).streng([(C-6, 406), (C-10, 420)], 4, 6).streng([(C+6, 406), (C+11, 414)], 4, 6)
    beeld_48(g, (C-16, 386, C+16, 446), figuur_, .5, 20, 1, N, 2, .4, 1, 0, None, B_86)
    for a in range(-150, 181, 30): t = math.radians(a); krul_om(g, C+23*math.sin(t), 415-36*math.cos(t), 4, 1 if a > 0 else -1, 90, 1.2, .4, None, 17) if abs(a) not in (0, 180) else None
    masker_(g, C, 362, 19, 20, .5); [krul_om(g, C+s*15, 358, 7, s, 90, 1.5, .34, None, 18) for s in (-1, 1)]; [krul_om(g, C+s*10, 374, 5, -s, 90, 1.4, .34, None, 18) for s in (-1, 1)]
    omtrek(g, C-10, C+10, -27, -7, [(1.6, 340), (1.6, 342.6), (0, 343.4), (0, 345), (2.6, 345.6), (2.6, 348)])
    def beeld_(k): k.vorm(Polygon(vloei([(401, 292), (418, 292), (423, 306), (426, 328), (424, 340), (400, 340), (397, 328), (401, 308)], 4)), 9, 9).streng(vloei([(406, 294), (408, 312), (402, 336)], 5), 8, 10, 2, 7).streng(vloei([(415, 294), (414, 314), (421, 336)], 5), 8, 10, 2, 7)
    beeld_48(g, (396, 291, 429, 340.4), beeld_, .55, 17, 1.6, N, 2, .5, 1, 1, None, B_86)
    for x in (300.6, 2*C-300.6):
        vierkant_(g, x, 24, [(11, 430.6), (12.6, 431), (12.6, 434), (10.6, 435), (10.6, 448.6), (12.6, 449.4), (12.6, 452)]); vierkant_(g, x, 24, [(9.6, 414), (10.4, 414.6), (10.4, 417), (8, 418), [(8, 419), (12, 423), (11, 428), (8, 430)], (8, 431)]); vierkant_(g, x, 24, [(3.4, 341), (4, 342.6), (9.6, 414)])
        [krul_om(g, x+s*8.6, 423, 4.6, s, 90, 1.4, .36, None, 35) for s in (-1, 1)]; kop(g, x, 442, 10, 34.6, 'blad'); [(krul_om(g, x+s*3.6, 406.6, 3.4, s, 270, 1.2, .4, None, 33), steel(g, vloei([(x+s*7, 402), (x+s*4.6, 388), (x+s*5, 372), (x+s*2.6, 362)], 4), 1.4, .9, 30.4)) for s in (-1, 1)]; waaier_(g, x, 402, 13, 5, 32.4, N, (-34, 0, 34)); bloemblad(g, x, 386, 20, 5, 0, 2, 30.6); kop(g, x, 357, 7, 28.4, 'golf')


# ---- Figuur 3: Venlo ----
def spits(w, h, c=342.4, y=1004, n=26):
    """De halve lijn van een spitsboog: van den voet links (c-w, y) naar de kruin (c, y-h), als punten."""
    R = (w*w+h*h)/(2*w) if h > w else None
    if R is None: return [(c-w*math.cos(t), y-h*math.sin(t)) for t in (math.pi/2*i/n for i in range(n+1))]
    a = math.asin(min(1, h/R)); return [(c-w+R-R*math.cos(a*i/n), y-R*math.sin(a*i/n)) for i in range(n+1)]


def gordel(g, a, b, n, u, diep, mat=BAK, voeg=.8, knip=None, wissel=0):
    """Metselwerk tusschen twee bogen a en b (gelijk verdeelde punten): stralende steenen met om en om een voeg, of met `wissel` telkens een kop en dan twee strekken langs den boog."""
    A, B = LineString(a), LineString(b); M = [1, 2.2]*n if wissel else [1]*n; T = np.cumsum([0, *M])/sum(M)
    for i, (t0, t1) in enumerate(zip(T, T[1:])):
        P = lambda t, f: (lambda p, q: (p.x+(q.x-p.x)*f, p.y+(q.y-p.y)*f))(A.interpolate(t, True), B.interpolate(t, True)); tm = (t0+t1)/2
        for f0, f1 in ((0, .5), (.5, 1)) if i % 2 else ((0, 1),):
            v = Polygon([P(t, f) for t, f in ((t0, f0), (t0, f1), (tm, f1), (t1, f1), (t1, f0), (tm, f0))]).buffer(-voeg/2, join_style=2); v = v if knip is None else v.intersection(knip); [g.vlak(d, u, diep, mat, klein=.4) for d in delen(v)]


BAL_3 = lambda y: [(3.4, y), (3.4, y+1.6), (1.6, y+2), [(1.6, y+2.4), (3.6, y+5), (3.4, y+8), (1.4, y+10.6)], (1.4, y+11), (2.6, y+11.4), (2.6, y+13)]    # een balustertje in den hoek van den pijler


def console_3(g):
    """De console van opzij: een rol met een blad, van den pijler (120) tot 175."""
    v = Polygon([(108, 841), (172, 841), *vloei([(175, 846), (175, 856), (170, 863), (158, 867.6), (134, 868), (122, 872), (118, 880)], 4), (108, 880)]); g.vlak(v, 0, 19); rand_(g, zacht([(121, 843), (171, 843), *vloei([(172.6, 850), (170, 859), (158, 864), (136, 864), (124, 868)], 4)], 2.8), 'r1+1.4 k1.4-1.4', 0, 1)
    krul_om(g, 164, 851.6, 7.6, 1, 90, 1.8, .3, None, .4); krul_om(g, 127, 850, 6, -1, 90, 1.6, .3, None, .4); krul_om(g, 123.6, 873, 4.4, 1, 270, 1.4, .34, None, .4); steel(g, vloei([(124, 866), (134, 858), (146, 856), (156, 846)], 5), 1.6, 1, 0); [bloemblad(g, x, y, l, w, a, 2.6, 0) for x, y, l, w, a in ((133, 859, 11, 5, -4), (136, 858, 13, 5, 34), (142, 857, 13, 5, 6), (145, 856, 12, 5, 118), (150, 853, 9, 4, 10), (138, 858, 9, 4, 140))]; g.samen(lambda: [bol(g, 164+10*math.cos(a), 852+11*math.sin(a), 1.4, 1.4, hoog=1.6, uit=0) for a in (math.radians(20*i-60) for i in range(8))])


def fig_3a(g):
    """De Oud-Hollandsche schouw te Venlo: een fries met rolwerk op consoles, daaronder een spitse ontlastingsboog."""
    F, C, U = 1040, 342.4, 70; V = [(222, 0), (222, U), (2*C-222, U), (2*C-222, 0)]
    romp(g, V, [(11.4, 773), (11.4, 775), [(11, 776), (6, 778), (5, 780)], (5, 780.6), (5, 784.6), (2, 785), (2, 787.6), (0, 788), (0, 824.6), (.6, 825), (.6, 828), (-1, 828.6), (-1, 832)], N, 5); tanden_(g, V, 5, 780.8, 784.4, 5, 1.6)
    for x0, x1 in ((222, 240.6), (333, 352), (2*C-240.6, 2*C-222)):
        g.vlak((x0, 788.4, x1, 831.6 if x1 != 352 else 825), U+2, 4); [g.vlak((x0+w*(i+.18), 790, x0+w*(i+.82), 829 if x1 != 352 else 823), U+4, 3) for w in ((x1-x0)/3,) for i in range(3)]
    # links een ovaal, rechts een rechthoekig rolwerk
    ov = Polygon([(247, 798), (254, 790.4), (322, 790.4), (329, 798), (329, 815), (322, 823), (254, 823), (247, 815)]); vl = Polygon([(257, 802), (261, 798), (315, 798), (319, 802), (319, 811), (315, 815), (261, 815), (257, 811)]); g.vlak(ov.difference(vl), U+3.4, 4); rand_(g, ov, 't2.4+1.6', U+3.4, 1); rand_(g, vl, 'r1.4+1.6 h1.6-3', U+3.4, 0); rand_(g, vl.buffer(-2), 'k1+1 r1-1', U, 1)
    re = Polygon([(358, 792), (438, 792), (433, 806), (438, 822), (358, 822), (363, 806)]); vr = box(367, 797, 429, 816); g.vlak(re.difference(vr), U+3.4, 4); rand_(g, re, 't2.4+1.6', U+3.4, 1); rand_(g, vr, 'r1.4+1.6 h1.6-3', U+3.4, 0); rand_(g, vr.buffer(-2), 'k1+1 r1-1', U, 1)
    for c in (288, 398):
        for s in (-1, 1):
            [krul_om(g, c+s*x, y, 3.6, s*k, b, 1.4, .4, None, U+4.4) for x, y, k, b in ((24, 791, 1, 90), (10, 791, -1, 90), (24, 822, 1, 270), (10, 822, -1, 270), (41, 799, 1, 90), (41, 814, -1, 270))]; bol(g, c+s*42.6, 806.4, 2.6, 5, hoog=5, uit=U)
        [bloemblad(g, c+dx, y, 6, 4, a, 2, U+4.4) for y, r in ((791, 180), (822, 0)) for dx, a in ((-3, r-40), (0, r), (3, r+40))]
    def pijler():
        omtrek(g, 222, 241, -U, 0, [(1, 832.4), (4.6, 833), (4.6, 836), [(4, 837), (2, 839)], (1, 839.4), (1, 842)])
        op_schuin(g, (222.4, 0), (222.4, U-2), console_3, 108, 176); op_schuin(g, (240.6, U-2), (240.6, 0), console_3, 176, 108)
        g.vlak((222.4, 842, 240.6, 846), U-3, 60); g.vlak((222.4, 844, 240.6, 869), U-4.4, 20); X_ = lambda s: vloei([(231.4+s*6, 848), (231.4+s*4.6, 853), (231.4, 857), (231.4-s*4.6, 861), (231.4-s*6, 866)], 4); [(steel(g, X_(s), 1.2, 1.2, U-4.4), krul_om(g, 231.4+s*3.4, 850, 2, s, 90, 1.1, .4, None, U-4.4), krul_om(g, 231.4+s*3.4, 864.4, 2, -s, 270, 1.1, .4, None, U-4.4)) for s in (-1, 1)]; g.knop(231.4, 857, 2.6, 'k2+2', U-4.4); rand_(g, (222.6, 845.6, 240.4, 868.6), 'r1.4+1.4 k1-1', U-4.4, 1)
        omtrek(g, 221, 242, -13, 0, [(.6, 874), (.6, 876), (0, 876.6), (0, 883), (1, 883.4), (1, 884.6)])
        for i in range(17): a, b = 884.6+8.6*i, 884.6+8.6*(i+1); X = [220.6, 230, 242.4] if i % 2 else [220.6, 225.6, 236.6, 242.4]; [kern_(g, box(p+.35, 0, q-.35, 12), a+.35, b-.35, BAK) for p, q in zip(X, X[1:])]
        kern_(g, box(221.2, -3, 241.8, 11.4), 884, 1032, MORTEL); [gedraaid(g, x, 12, BAL_3(y)) for x in (224.4, 238.8) for y in (885, 987)]
        omtrek(g, 220, 243, -13, 0, [(0, 1030), (0, 1031.6), ('t', 1031.6, 1035, 2.4), [(1, 1035.4), (3, 1037)], (5, 1038), (5, F)])
    beide_(g, C, pijler)
    # de achterwand: drie banden om den spitsboog en blokken in het midden
    H_ = (lambda w, h: spits(w, h, C)); veld_ = box(242.6, 832, 2*C-242.6, 1004)
    def helft():
        k = veld_.intersection(box(0, 0, C, 9e3)); gordel(g, H_(65, 87), H_(93, 117), 23, 0, 9); gordel(g, H_(99, 124), H_(117, 137), 9, 0, 9, knip=k, wissel=1); boven_ = k.difference(Polygon(H_(121, 142)+[(C, 1004)]))
        for i in range(4): y = 832.4+17*i; w = boven_.intersection(box(0, y, 9e3, y+17)); g.samen(lambda: [g.vlak(d, 0, 9, BAK, klein=.4) for j in range(-3, 13) for d in delen(Polygon([(242+12*j+e, y+f) for e, f in ((0, 0), (12, 0), (12+s_*17, 17), (s_*17, 17))]).buffer(-.45, join_style=2).intersection(w))]) if (s_ := (1 if i % 2 == 0 else -1)) else 0
        g.baksteen((242.6, 900.4, C, 1004), 12, 24, uit=0, voeg=.8, diep=9, buiten=boven_.buffer(-.3)); g.vlak(k.difference(Polygon(H_(64, 86)+[(C, 1004)])), -.8, 9, MORTEL)
        for (w, h, r) in ((61, 83, 3.2), (96, 120.6, 3.), (119, 139.6, 2.2)): steel(g, [p for p in H_(w, h) if p[0] > 242], r, r, 0, mat=N)
        g.baksteen((242.6, 1004.4, C-58, F), 4, 27, uit=0, voeg=.8, diep=9)
    beide_(g, C, helft); g.blokken((C-60, 918, C+60, F), 9, 21, uit=-6, voeg=1, diep=9, buiten=Polygon(H_(60, 82)+[(2*C-x, y) for x, y in H_(60, 82)[::-1]]+[(C+58, F), (C-58, F)]).buffer(0), mat=N)


def fig_3b(g):
    """Dezelfde schouw van opzij."""
    g.vlak([(108, 773), (189, 773), (189, 775), *vloei([(188, 776), (184, 778), (183, 780)], 4), (183, 785), (179, 785.6), (179, 788), (177, 788.4), (177, 832), (182.6, 832.6), (182.6, 836), *vloei([(181, 837), (179, 839), (178, 841)], 4), (108, 841)], 0, 40); [g.vlak((108.6+5*i, 781, 111.6+5*i, 784.6), 1.4, 2) for i in range(15)]; console_3(g)
    omtrek(g, 100, 120, 0, 20, [(.6, 874), (.6, 876), (0, 876.6), (0, 883), (1, 884.6)], 0); n = 17
    for i in range(n): a, b = 884.6+8.6*i, 884.6+8.6*(i+1); X = [108, 114.6, 119.6] if i % 2 else [108, 119.6]; [g.vlak((p+.35, a+.35, q-.35, b-.35), 0, 20, BAK) for p, q in zip(X, X[1:])]
    g.vlak((108, 884, 119.4, 1032), -.7, 18, MORTEL); [gedraaid(g, 114, 0, BAL_3(y)) for y in (885, 987)]; omtrek(g, 100, 120, 0, 20, [(0, 1030), (0, 1031.6), ('t', 1031.6, 1035, 2.4), [(1, 1035.4), (3, 1037)], (5, 1038), (5, 1040)], 0); g.vlak((99, 773, 108, 1040), -4, 40)


# ---- Figuur 4: Gubbio ----
def fig_4(g):
    """De schouw te Gubbio: een architraaflijst om de nis, daarbuiten pilasters met een hoofdgestel."""
    U, F, C = 53, 1040, 746; V = [(617, 0), (617, U), (2*C-617, U), (2*C-617, 0)]; m = N
    romp(g, [(620, 0), (620, U-3), (2*C-620, U-3), (2*C-620, 0)], [(2, 750), (0, 767.4)], N, 4)
    romp(g, V, [(29, 767), (29, 769.6), [(28.4, 770), (22, 773), (20, 777)], (19.6, 777.4), (19.6, 780.4), (14, 781), [(13.6, 782), (12, 784), (9, 785)], (8.6, 785.4), (8.6, 787.4), [(7, 788), (2, 790)], (0, 791), (0, 825), (4, 826), (4, 828.4), (1, 829), (1, 833)], m, 5); eieren_(g, V, 10.6, 781.6, 785, 10.6, 1.8); tanden_(g, V, 8.6, 785.6, 787.4, 4, 1.2); koord_(g, V, 24, 773.4, 1.2, 5)
    beide_(g, C, lambda: golf_(g, (771, 799.6, 828, 857), 807.6, 11.6, U, m)); rand_(g, (619.6, 791.6, 2*C-619.6, 824.4), 'r1+1 k1-1', U, 1); rand_(g, Point(C, 807).buffer(12.4, quad_segs=12), 't2+2', U, 1); kop(g, C, 807, 15, U, 'golf')
    for p, q in ((V[0], V[1]), (V[2], V[3])): op_schuin(g, p, q, lambda h: (golf_(h, (799, 823.6), 807.6, 10.6, 0, m), rand_(h, (785, 791.6, 836.6, 824.4), 'r1+1 k1-1', 0, 1)), 784, 837)
    # de lijst om de nis
    g.lijst([(655, F), (655, 845), (2*C-655, 845), (2*C-655, F)], [(0, -10), (0, -8), (5, -8), (5.6, -5.4), (10.6, -5.4), (11.2, -2.4), (12, -1.6), (12.6, -.6), (17.4, .4), (18, .4), (18, -9)], U-4, 0, m, 12); kralen(g, [(639.6, F-4), (639.6, 829.6), (2*C-639.6, 829.6), (2*C-639.6, F-4)], 5.4, 1.5, 1.3, U-4.4, m)
    for s in (0, 1): X = (lambda x: x) if not s else (lambda x: 2*C-x); kern_(g, box(min(X(637), X(654.6)), -10, max(X(637), X(654.6)), U-12), 829, F); kern_(g, box(min(X(617.6), X(637)), 0, max(X(617.6), X(637)), U-5), 829, F); kern_(g, box(min(X(637.6), X(655)), U-13, max(X(637.6), X(655)), U-4.4), F-13, F)
    kern_(g, box(637, -10, 2*C-637, U-12), 829, 844.6); g.baksteen((655, 845, 2*C-655, F), 28, 14, uit=-10, voeg=.8, diep=9)
    def pilaster_(h, x0, x1):
        """Een pilaster met een arabesk; x0 tot x1 is de schacht."""
        c = (x0+x1)/2; omtrek(h, x0, x1, 0, 8, [(0, 847), (0, F-13)]); rand_(h, (x0+1.4, 849.6, x1-1.4, 1025), 'r1+1 k1-1', 0, 1); kandelaber(h, c, 852, 1023, 12.6, 0, m, 24)
        omtrek(h, x0, x1, 0, 8, [(3, 829), (3, 831.4), (1.6, 832), [(1.6, 833), (1, 838), (0, 843)], ('t', 843.4, 846.6, 2)]); [krul_om(h, c+s*6, 834.6, 3.4, s, 90, 1.3, .36, None, 2) for s in (-1, 1)]; [bloemblad(h, c+dx, 843, 9-abs(dx)*.4, 4.4, dx*3, 2, 1.6) for dx in (-5, 0, 5)]
        omtrek(h, x0, x1, 0, 8, [(0, 1026), ('t', 1026.4, 1029.4, 1.6), (.6, 1030), (1, 1032), ('t', 1032.4, 1036, 3), (3, 1036.4), (3, F)])
    op_vlak(g, (617, U), (2*C-617, U), lambda h, L: (pilaster_(h, 1, 16.6), pilaster_(h, L-16.6, L-1))); op_vlak(g, V[0], V[1], lambda h, L: (pilaster_(h, 1.6, 17.2), pilaster_(h, L-17.6, L-2))); op_vlak(g, V[2], V[3], lambda h, L: (pilaster_(h, 2, 17.6), pilaster_(h, L-17.2, L-1.6)))


# ---- Figuur 5: Delft ----
def pijler_5(g, x0, x1, uv, ua, blad_=1):
    """Een pilaar van gebakken aarde, van x0 tot x1 en met de voorkant op uv: consoleblok, Ionisch kapiteel, trommel, herm en postament."""
    c, m = (x0+x1)/2, ROODBRUIN; b = x1-x0; O = lambda P: omtrek(g, x0, x1, -uv, -ua, P, mat=m)
    O([(2, 1147.4), (2, 1150), (-1, 1153), (-1, 1159), (1, 1160), (1, 1161.6), (-.6, 1162), (-.6, 1180), (1.4, 1181), (1.4, 1184), (-3, 1185), (-3, 1192), (0, 1193), (0, 1196), (1.4, 1197), (1.4, 1199.6)])
    O([(-1, 1199), (-3, 1203), (-3, 1226), (-1.6, 1227), (-1.6, 1229), [(-3, 1230), (-3, 1234), (0, 1237)], ('t', 1238, 1244, 3.4), (-1, 1245), (-1, 1270), ('t', 1270.6, 1276.4, 3.4), (0, 1277)])
    O([(0, 1276.6), [(0, 1278), (-2.6, 1284), (-3, 1290)], (-3.6, 1398), (-2, 1399), (-2, 1402), (-3, 1403), (-1, 1408), (0, 1409), (0, 1412), (2, 1413), (2, 1416)]); O([(6, 1416), (6, 1421), ('t', 1421, 1428, 7.6), (3, 1429), (1, 1432), (1, 1458), (3, 1461), ('t', 1462, 1467, 6), (7, 1468), (7, 1480)])
    if blad_: waaier_(g, c, 1180, 16, 6, uv-1, m, (-50, -24, 0, 24, 50))
    for s in (-1, 1): krul_om(g, c+s*(b/2-1), 1205.4, 5.6, s, 90, 1.6, .34, [(c, 1200.6), (c+s*b*.3, 1200.4)], uv+.4, m)
    [bloemblad(g, c+dx, 1227, 19-abs(dx)*.5, 6, dx*2.4, 2.6, uv-3, mat=m) for dx in (-8, 0, 8)]
    for y, r in ((1257, 8.6), (1446.6, 11)): rand_(g, Point(c, y).buffer(r, quad_segs=12), 't2+2', uv-(1 if y < 1300 else -1), 1, m); [bloemblad(g, c, y, r*.8, r*.44, 45*i, 2, uv-(1 if y < 1300 else -1), mat=m) for i in range(8)]; bol(g, c, y, 2, 2, hoog=3, uit=uv, mat=m)
    # de herm: een gezicht met een doek, linten en een afhangende tros
    k = lambda x: c+x*b/29; u = uv-3; kop(g, c, 1294, 13, u, 'golf', m); g.samen(lambda: [bol(g, k(dx), y, 2.8, 2.8, hoog=3.4, uit=u, mat=m) for dx, y in ((-9, 1310), (-5, 1313), (0, 1315), (5, 1313), (9, 1310), (-3, 1319), (3, 1319), (0, 1323))])
    for s in (-1, 1): steel(g, vloei([(k(s*3), 1322), (k(s*4), 1336), (k(s*9), 1350), (k(s*8), 1361)], 5), 1.8, 1.4, u, mat=m); steel(g, vloei([(k(s*1.4), 1324), (k(s*2), 1340), (k(s*3.6), 1358)], 5), 1.4, 1., u, mat=m)
    g.samen(lambda: [bol(g, c, y, 1.3, 1.8, hoog=1.8, uit=u, mat=m) for y in range(1362, 1394, 5)]); [bloemblad(g, c, y, 6, 6, 180+a, 2, u, mat=m) for y in (1374, 1391) for a in (-40, 0, 40)]


def lijst_5(g, V, lijf=None):
    """Het houten hoofdgestel met zijn paneelen; V is de plattegrond van het fries."""
    romp(g, V, [(0, 1050), (0, 1064), (-1.6, 1064.4), (-1.6, 1083)], ROODBRUIN, 4, lijf=lijf)
    romp(g, V, [(1, 1083), (26, 1085), (26, 1087.4), [(25, 1088), (21, 1090), (19, 1093)], (19, 1097), (14, 1097.6), [(13.6, 1099), (11, 1102), (6, 1104)], (5, 1104.6), (5, 1106.6), (0, 1107), (0, 1127), (4, 1127.6), (4, 1130.6), (1, 1132), (1, 1141), (2, 1141.6), (2, 1147)], ROODBRUIN, 5, lijf=lijf)


def wang_5(g, uit=0, dik=9):
    """De tegelwand van een wang: tegels van 36,5 mm, onderaan twee smallere lagen."""
    X, Y = [619, 656, 693, 728.6, 765.4, 773], [1147.4, 1183, 1219.4, 1256, 1292.4, 1329, 1365.8, 1402, 1417, 1439.6, 1477.6]
    for i, (a, b) in enumerate(zip(X, X[1:])): [g.vlak((a+.8, c+.8, b-.8, d-.8), uit, dik, WI if i < 4 else ROODBRUIN) for c, d in (zip(Y, Y[1:]) if i < 4 else [(Y[0], Y[-1])])]
    g.vlak((619, 1147.4, 773, 1477.6), uit-1.6, dik, MORTEL)


def fig_5a(g):
    """De Delftsche schouw: een geschilderd houten hoofdgestel op getegelde wangen met pilaren van gebakken aarde."""
    D, C = -170, 342.6; U = D+204; V = [(127, D), (127, U), (2*C-127, U), (2*C-127, D)]; lijst_5(g, V, Polygon(V).difference(box(150, D-9, 2*C-150, U-22))); m = ROODBRUIN
    for a, b in ((157, 231), (239, 314), (2*C-314, 2*C-239), (2*C-231, 2*C-157)): rand_(g, (a, 1111, b, 1123), 'r1+1.4 k1.4-1.4', U, 1, m); g.vlak((a+2, 1113, b-2, 1121), U+.6, 1, m)
    for x in (141.6, 2*C-141.6): rand_(g, Point(x, 1117).buffer(7, quad_segs=10), 't2+1.8', U, 1, m); g.knop(x, 1117, 4.6, 'k3+2', U, mat=m)
    e = affinity.scale(Point(C, 1116.6).buffer(1, quad_segs=16), 18, 7); rand_(g, e, 't2+1.8', U, 1, m); g.vlak(e.buffer(-2.4), U+.8, 1, m)
    for p, q in ((V[0], V[1]), (V[2], V[3])): op_vlak(g, p, q, lambda h, L: ([(rand_(h, (a, 1111, b, 1123), 'r1+1.4 k1.4-1.4', 0, 1, m), h.vlak((a+2, 1113, b-2, 1121), .6, 1, m)) for a, b in ((5, 88), (116, L-5))], rand_(h, Point(102, 1117).buffer(7, quad_segs=10), 't2+1.8', 0, 1, m)))
    def kant():
        pijler_5(g, 128, 157, D+172, D+155); op_schuin(g, (127, D), (127, D+154), lambda h: wang_5(h), 619, 773); op_schuin(g, (158, D+154), (158, D), lambda h: wang_5(h), 773, 619); kern_(g, box(136, D, 149, D+153), 1147.4, 1477, MORTEL)
        op_schuin(g, (128.6, D+154), (128.6, D+203), lambda h: krul_5(h, 27.6), 773, 822); op_schuin(g, (156.4, D+203), (156.4, D+154), lambda h: krul_5(h, 0), 822, 773)
        op_schuin(g, (129, D+178), (156, D+178), lambda h: (waaier_(h, 13.5, 1179, 20, 7, 0, m, (-52, -26, 0, 26, 52)), bloemblad(h, 13.5, 1180, 21, 8, 0, 4, 1, mat=m)), y1=1179, leun=(0, 1.1))
    beide_(g, C, kant)


def krul_5(h, dik):
    """De kleine console op den pilaar, die het hoofdgestel van voren steunt."""
    m = ROODBRUIN; P = vloei([(782, 1180), (794, 1178), (802, 1168), (808, 1158), (821, 1154), (821, 1162)], 5); dik and h.vlak(unary_union([LineString(P).buffer(2.6), Point(787, 1172).buffer(9.4, quad_segs=8), Polygon([(773, 1160), (800, 1160), (797, 1176), (786, 1181), (773, 1181)])]), 0, dik, m); steel(h, P, 1.4, 1.2, 0, 1, m); krul_om(h, 787, 1172, 9, 1, 90, 1.8, .28, None, .4, m); [bol(h, x, y, 1.6, 1.6, hoog=1.6, uit=0, mat=m) for x, y in ((776.4, 1163), (777, 1170), (778.6, 1177))]


def fig_5b(g):
    """Dezelfde schouw van opzij, met den tegelwand."""
    V = [(619, 0), (820.6, 0), (820.6, -60), (619, -60)]; lijst_5(g, V, V); m = ROODBRUIN; wang_5(g, -2, 27); pijler_5(g, 773.4, 791, 0, -31, 0)
    for a, b in ((623, 707.6), (736, 819)): rand_(g, (a, 1111, b, 1123), 'r1+1.4 k1.4-1.4', 0, 1, m); g.vlak((a+2, 1113, b-2, 1121), .6, 1, m)
    rand_(g, Point(721, 1117).buffer(7, quad_segs=10), 't2+1.8', 0, 1, m); g.knop(721, 1117, 4.6, 'k3+2', 0, mat=m); i = len(g.b.d); krul_5(g, 27); g.b.d[i:] = [{'g': g.b.d[i:], 'm': [1, 0, 0, 0, 0, 1, 0, 2, 0, 0, 1, 0]}]


# ---- Figuur 6: Baden-Baden ----
def fig_6(g):
    """De kleine schouw uit het nieuwe slot te Baden-Baden, op twee hermvormige pijlers en met een bekroning."""
    U, F, C = 38, 1460, 342; V = [(256, 0), (256, U), (2*C-256, U), (2*C-256, 0)]
    g.baksteen((284, 1336, 2*C-284, F), 22, 14, uit=-12, voeg=.8, diep=9)
    romp(g, V, [(18, 1288.6), (18, 1290.4), [(17, 1291), (12, 1293), (10.6, 1297)], (10, 1297.6), (10, 1303), [(6, 1303.6), (4, 1306), (1, 1308)], (0, 1308.6), (0, 1336)], N, 6)
    P = [(289, 1311.6), (2*C-289, 1311.6), (2*C-299, 1332), (299, 1332)]; rand_(g, P, 'r1.6+1.6 r1.6+0 k1.6-1.4', U, 1)
    def eind_():
        for p in ([(258.6, 1311.8), (266, 1311.8), (269.4, 1317), (269.4, 1327), (266, 1332), (258.6, 1332), (258.6, 1328), (262, 1327), (265, 1322), (262, 1317), (258.6, 1316)], [(278, 1311.8), (273.6, 1317), (273.6, 1327), (278, 1332), (293, 1332), (286, 1311.8)]): g.vlak(p, U+1.6, 2); rand_(g, p, 'r1+1 k.6-1', U+1.6, 1)
        [g.knop(x, y, 1.8, 'k1.6+1.6', U, ) for x, y in ((271.4, 1312.6), (259.8, 1322), (271.4, 1332))]; g.samen(lambda: [bloemblad(g, 281+1.6*i, 1314+3.4*i, 12-abs(i-2), 4.6, 150+4*i, 2, U+1.6) for i in range(5)])
    beide_(g, C, eind_)
    def poot():
        """De hermvormige pijler met een gezicht in een omgeslagen doek en een afhangenden tros."""
        c = 271.2; g.vlak((c-8, 1336, c+8, F), 14, 26); g.vlak([(c-12.4, 1352), (c+12.4, 1352), (c+7.4, 1434), (c-7.4, 1434)], U-6, 22); omtrek(g, c-14, c+14, -U+1, -U+28, [(2, 1336), (2, 1352.6)]); [g.vlak((c+s*13.6-2.4, 1352, c+s*13.6+2.4, 1362), U-4, 18) for s in (-1, 1)]
        for s in (-1, 1): p = [(c+s*x, y) for x, y in ((8, 1339), (11, 1337.6), (14.6, 1340), (14, 1344), (14.6, 1348), (11, 1350.6), (8, 1349))]; g.vlak(p, U+.4, 2); g.knop(c+s*11.4, 1344, 1.6, 'k1.4+1.4', U+.4)
        kop(g, c, 1347, 11, U, 'leeg'); steel(g, vloei([(c-6, 1358), (c-8.6, 1350), (c-7, 1341), (c, 1338), (c+7, 1341), (c+8.6, 1350), (c+6, 1358)], 5), 2, 2, U, 1.4)
        for s in (-1, 1): steel(g, vloei([(c+s*8, 1352), (c+s*6, 1360), (c+s*2, 1366)], 4), 1.6, 1, U-5, 2); [bol(g, c+s*x, y, 2.4, 2.4, hoog=3.4, uit=U-6) for x, y in ((5.4, 1361), (7.4, 1364), (4.4, 1365.6), (6, 1368))]; bloemblad(g, c+s*6, 1366, 8, 4.4, 180+s*14, 2.4, U-6)
        g.knop(c, 1372, 2.2, 'k1.4+2', U-6); g.samen(lambda: [bloemblad(g, c+dx, 1375+3.6*i, 9, 4.6, 180-dx*8, 2.6, U-6) for i in range(4) for dx in (-2.2, 0, 2.2)]); bloemblad(g, c, 1386, 10, 4, 180, 2.4, U-6); g.knop(c, 1396, 1.4, 'k1+1.4', U-6)
        v = Polygon([(c-4.2, 1399), *vloei([(c-3, 1399.6), (c, 1401), (c+3, 1399.6)], 4), (c+4.2, 1399), (c+3.4, 1427), *vloei([(c+3, 1428), (c, 1431), (c-3, 1428)], 4), (c-3.4, 1427)]); rand_(g, zacht(v, 2.6), 'r1.2+1.4 h1-1.6', U-6, 1)
        omtrek(g, c-7.4, c+7.4, -U+5, -U+25, [(0, 1433), ('t', 1433.4, 1436.4, 1.6), [(1, 1437), (3, 1440)], (3.4, 1440.6), (3.4, 1449), (5.4, 1449.4), (5.4, F)])
    beide_(g, C, poot)
    # de bekroning: een schild met rolwerk onder een geveltje, tusschen twee spitsen
    v = lambda *p: vloei(list(p), 5); Z = [(303, 1232), *v((301.4, 1237), (304, 1241.4), (308.6, 1243), (306.6, 1250), (300, 1253), (296.7, 1249)), *v((296.4, 1249.6), (289.6, 1260), (284.4, 1272), (285.4, 1283), (291, 1288.4))]; g.vlak(Polygon(Z+[(2*C-x, y) for x, y in Z[::-1]]).buffer(0), 12, 10)
    def zij():
        krul_om(g, 297.4, 1277, 10.6, 1, 160, 2, .26, None, 12); steel(g, v((297.4, 1250), (291, 1260), (286.4, 1271), (287.4, 1282), (294, 1287)), 1.4, 1.4, 12); steel(g, v((304.6, 1239), (310.4, 1240), (310, 1249), (304.6, 1255.6), (298, 1255.6)), 1.3, 1.3, 12); krul_om(g, 305.4, 1237.6, 3.6, -1, 0, 1.3, .36, None, 12)
        g.samen(lambda: [bloemblad(g, 291+4*i, 1266-3.4*math.sin(i*.7), 9, 5, -20+26*i, 2.6, 12) for i in range(6)]); g.knop(316, 1236.6, 2.6, 'r1+1.4 k1-.6', 12)
    beide_(g, C, zij)
    # het schild in uitgesneden rolwerk
    K = [(342.5, 1237.5), (339, 1233.6), (334.6, 1233.4), (337, 1240), (335, 1241.6), (333.4, 1239.2), (326.4, 1242), (323.6, 1244), (324, 1247.6), (325, 1252.4), (321.6, 1254), (314.6, 1248.4), (314.6, 1255.8), (318.4, 1256.6), (321.6, 1260.8), (314.6, 1265), (314.6, 1271.6), (323.4, 1267), (326, 1269.4), (324, 1275.8), (326.6, 1279.6), (332, 1281), (334.4, 1281.8), (335, 1286), (331, 1287.4), (342.5, 1287.4)]
    lob = Polygon(K+[(2*342.5-x, y) for x, y in K[::-1]]).buffer(0).buffer(-.5).buffer(1, quad_segs=4).buffer(-.5, quad_segs=4); g.vlak(lob, 15, 4); rand_(g, zacht(lob, .9, .06), 'r.5+1 k.4-1', 15, 1); [krul_om(g, 342.5+s*x, y, 2.6, s*k, b, 1.2, .4, None, 15) for s in (-1, 1) for x, y, k, b in ((17, 1243.6, 1, 90), (15.4, 1276.6, 1, 270))]
    c = 342.5; k = Polygon(v((c, 1243.4), (c+11, 1248), (c+15.6, 1259), (c+12, 1270), (c+5, 1275.6), (c, 1279), (c-5, 1275.6), (c-12, 1270), (c-15.6, 1259), (c-11, 1248), (c, 1243.4))).buffer(0); rand_(g, k, 'k1.6+3 k1-1.6', 15, 1); w = k.buffer(-2.4); g.vlak(w, 15.6, 1); band_ = LineString([(c-17, 1244), (c+17, 1275)])
    g.vlak(band_.buffer(2.4, cap_style=2).intersection(w), 17, 2); [g.vlak(d, 17.6, 3, klein=.3) for a in (0, 1) for i in range(5) for j in range(8) if (i+j) % 2 for d in delen(box(c+.4+3*i if a else c-3.4-3*i, 1244+4.4*j, c+3.4+3*i if a else c-.4-3*i, 1248.4+4.4*j).intersection(w).difference(band_.buffer(3.4, cap_style=2)).intersection(Polygon([(c-17, 1244), (c+17, 1275), (c+17, 1240)] if a else [(c-17, 1244), (c+17, 1275), (c-17, 1284)])))]
    W = [(302, 0), (302, 13), (2*C-302, 13), (2*C-302, 0)]; romp(g, W, [(12, 1217), (11.4, 1219), [(11, 1220), (7, 1222), (6, 1224)], (5.6, 1227), (2, 1227.6), (1, 1232)], N, 4); g.vlak([(290, 1217), (C, 1194.6), (2*C-290, 1217)], 19, 19); rand_(g, [(289, 1217), (C, 1194), (2*C-289, 1217)], 'r2+5 r1.4-1 k3-2.4 r1-1.6', 19, 1)
    for x in (269, 2*C-269):
        vierkant_(g, x, 16, [(9.6, 1267.6), (12, 1268), (12, 1270), (9, 1271), (9, 1279), [(10, 1280), (13, 1283)], (14, 1284), (14, 1288.6)]); vierkant_(g, x, 16, [(1, 1227.6), (3.4, 1231), (5.4, 1246.6), (8, 1247.6), (10, 1267.6)]); [krul_om(g, x+s*5, 1262.6, 3.4, s, 90, 1.4, .36, None, 25.4) for s in (-1, 1)]; rand_(g, (x-7, 1272.4, x+7, 1277.6), 'r1+1 k1-1', 25, 1)


# ---- Figuur 7: de atlassen in de Sala dell' Anticollegio ----
def atlas_7(k):
    """Een staande man van opzij, met de armen boven het hoofd onder den last gebogen."""
    P = lambda *p: vloei(list(p), 6)
    k.vorm(Polygon(P((912, 1262), (930, 1256), (950, 1262), (957, 1276), (955, 1292), (947, 1306), (943, 1322), (941, 1338), (930, 1346), (912, 1348), (898, 1346), (894, 1334), (902, 1320), (908, 1300), (909, 1280))), 19, 17)
    k.vorm(Polygon(P((896, 1338), (912, 1336), (927, 1342), (928, 1362), (925, 1384), (920, 1396), (906, 1396), (903, 1380), (897, 1360))), 17, 12).vorm(Polygon(P((903, 1386), (922, 1386), (920, 1402), (914, 1420), (910, 1440), (912, 1452), (900, 1454), (898, 1430), (900, 1408))), 13, 9)
    k.vorm(Polygon(P((926, 1340), (940, 1340), (950, 1358), (956, 1380), (954, 1394), (938, 1398), (936, 1384), (929, 1366))), 14, 11).vorm(Polygon(P((936, 1386), (955, 1386), (950, 1404), (944, 1424), (937, 1444), (940, 1454), (926, 1456), (925, 1430), (926, 1406))), 12, 9)
    k.bol(908, 1457, 13, 5, 9).bol(938, 1457.6, 15, 4.6, 9).bol(952, 1459, 6, 2.6, 6)
    k.vorm(Polygon(P((904, 1246), (918, 1236), (936, 1240), (950, 1250), (956, 1264), (944, 1272), (920, 1270), (906, 1262))), 19, 13)
    k.bol(957, 1251, 12, 13.6, 17).vorm(Polygon(P((960, 1240), (968, 1246), (970.4, 1252), (974.6, 1257), (971, 1259), (971.6, 1263), (968.6, 1268), (962, 1271), (954, 1266), (952, 1252))), 13, 8).bult(966.6, 1251.6, 2.6, 1.8, -2).groef(P((966, 1262), (971, 1262.4)), 1.6, 2).groef(P((961, 1258), (964, 1264), (962, 1269)), 1.8, 1.4)
    for i in range(26): r, a = (.94, .6, .26)[i % 3], math.radians(196+7*i); k.bult(954+12.4*r*math.sin(a), 1252-13.6*r*math.cos(a), 2.6, 2.6, 2.4)
    k.streng(P((976, 1234), (958, 1229), (936, 1232), (920, 1238)), 10, 21, 3, 8).streng(P((908, 1259), (922, 1249), (942, 1241), (960, 1237), (974, 1235)), 21, 28, 4, 15).bol(975, 1234.6, 8, 8, 24).bol(916, 1257, 14, 13, 25)
    k.streng(P((890, 1232), (906, 1228), (930, 1228)), 12, 13, 1, 9).streng(P((891, 1240), (896, 1262), (901, 1290), (896, 1318)), 13, 9, 1, 8).streng(P((893, 1318), (892, 1350), (896, 1390), (894, 1454)), 11, 7, 1, 8)
    k.bult(944, 1278, 11, 11, 4).bult(934, 1302, 10, 12, 2).bult(920, 1290, 9, 16, 1.6).bult(912, 1340, 13, 13, 3).bult(914, 1362, 9, 18, 2.6).bult(906, 1420, 6, 16, 2.4).bult(948, 1386, 7, 8, 2.4).bult(934, 1420, 6, 16, 2.2)
    k.groef(P((928, 1346), (929, 1366), (936, 1384)), 3, 3).groef(P((922, 1272), (930, 1284), (944, 1290), (955, 1286)), 2.6, 1.6).groef(P((922, 1396), (914, 1416), (911, 1440)), 2.4, 2)


def fig_7(g):
    """De marmeren schouw uit de Sala dell' Anticollegio van opzij: twee atlassen torsen het hoofdgestel."""
    W, m = 395, MARMER; P = lambda d: [(884, 1141), (1003-d, 1141), (1002.6-d, 1143.6), *vloei([(1001-d, 1145), (997-d, 1148), (995-d, 1152)], 4), (995-d, 1156.6), (988-d, 1157), (988-d, 1167), *vloei([(984-d, 1168), (976-d, 1171), (970-d, 1175)], 4), *vloei([(969.6-d, 1176), (972-d, 1184), (968-d, 1195)], 5), (975-d, 1196), (974-d, 1199), *vloei([(973-d, 1200), (970-d, 1202), (969-d, 1204)], 4), (970-d, 1215.4), (968-d, 1216), (967-d, 1223.4), (884, 1223.4)]
    for a, b, d in ((0, 40, 0), (40.2, W-40.2, 9), (W-40, W, 0)): g.vlak(P(d), -a, b, m) if a == 0 else g.vlak(P(d), -a, b, m)
    for a, b, d in ((0, 40, 0), (41, W-41, 9), (W-40, W, 0)):          # modillons en het bewerkte fries aan de voorkant
        n = max(2, round((b-a)/13)); [kern_(g, box(985-d, -a-(b-a)/n*(i+.8), 994-d, -a-(b-a)/n*(i+.2)), 1158, 1165, m) for i in range(n)]
    for i in range(7): g.vlak((890+14*i, 1158.4, 898+14*i, 1165.6), 5, 6, m)
    omtrek(g, 884, 988, -4, 20, [(0, 1157), (0, 1167)], 0, 0, mat=m)
    for u in (-20, -W+20): beeld_48(g, (886, 1224, 984, 1463), atlas_7, .8, u, 1.6, m, 2.4, .6, 1, 1, None, B_86)
    for a, b in ((-10, 47), (W-47, W+10)): g.vlak((880, 1125, 888.6, 1481), -a, b-a, m)
    g.vlak((880, 1125, 888.6, 1262), -47, W-94, m); op_schuin(g, (886, -48), (886, -W+48), lambda h: h.baksteen((0, 1262, W-96, 1481), 20, 24, uit=0, voeg=.8, diep=9)); op_schuin(g, (888.6, 0), (888.6, -W), lambda h: rand_(h, Polygon([(46, 1481), (46, 1261), (W-46, 1261), (W-46, 1481), (W-60, 1481), (W-60, 1275), (60, 1275), (60, 1481)]), 'r2+2 k2-1.6', 0, 0, m))
    op_schuin(g, (971, 0), (971, -40), lambda h: arabesk_(h, 20, 1185, 36, 19, 0, m)); op_schuin(g, (971, -W+40), (971, -W), lambda h: arabesk_(h, 20, 1185, 36, 19, 0, m)); op_schuin(g, (962, -44), (962, -W+44), lambda h: beide_(h, W/2-44, lambda: golf_(h, (W/2-20, W/2+7, W/2+34, W/2+61, W/2+88, W/2+115), 1185, 9.6, 0, m)))
    for a in (2, W-46): omtrek(g, 880, 962, a, a+44, [(3, 1461.6), (4.6, 1462.6), (5, 1465), (4, 1468), (1, 1471), (0, 1472), (0, 1481)], 0, 1, mat=m)


@blad(B_86, 'Schoorsteenen', (-28, 12), 1561)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1a, fig_1b, fig_2, fig_3a, fig_3b, fig_4, fig_5a, fig_5b, fig_6, fig_7): f(g)
