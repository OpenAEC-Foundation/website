"""Deel I, plaat 44: deuren en deuromlijstingen."""
from i_14_groepen import *


# ---- Hulpen ----
KOPS = 15                                                                                # hout op de kopse kant, voor de doorsneden


def spijker(g, x, y, r, uit, mat=STAAL): g.knop(x, y, r, f'k{r}+{r*.7}', uit, mat)


def nop(g, x, y, r, uit, mat=STAAL): g.knop(x, y, r, f'k{r*.3}+{r*.42} r{r*.12} r{r*.12}-{r*.34} k{r*.46}+{r*.46}', uit, mat)


def oog_(g, x, y, r, uit, mat=STAAL): g.knop(x, y, r, f'k{r*.24}+{r*.42} r{r*.1} r{r*.1}-{r*.3} r{r*.56}', uit, mat)


def inzet(g, p, uit, leden_, vloer, mat=HOUT, diep=8):
    """Een verdiept paneel: `leden_` gaan van de rand naar binnen, de vloer ligt op `vloer`. Het vlak eromheen moet een gat hebben."""
    g.vlak(p, vloer, diep, mat); rand_(g, p, leden_, uit, 1, mat)


def krimp(p, d): return p.buffer(-d, join_style=2)


def omlijst_(g, c, w, y0, y1, oor, hoog, leden_, uit, mat=N, onder=None):
    """Een deuromlijsting met oren; de leden gaan van de buitenkant naar de opening. Met `onder` keert de lijst onderaan om naar de opening (halve breedte `onder`)."""
    p = [(c+w-oor, y1), (c+w-oor, y0+hoog), (c+w, y0+hoog), (c+w, y0)] if oor else [(c+w, y1), (c+w, y0)]; p = ([(c+onder, y1)] if onder else [])+p; g.lijst(p+[(2*c-x, y) for x, y in p[::-1]], leden_, uit, 0, mat)


def vlechtband(g, p, q, n, r, uit, mat=N):
    """Twee stroken die om een rij ringen heen gevlochten zijn, van ring p tot ring q met n tussenruimten; de ene gaat om en om over de andere."""
    (ax, ay), (bx, by) = p, q; ex, ey = (bx-ax)/n, (by-ay)/n; l = math.hypot(ex, ey); fx, fy = -ey/l, ex/l; w = r*.24; R = r-w
    P = lambda t, f: (ax+ex*t+fx*f, ay+ey*t+fy*f)

    def maak():
        for i in range(n):
            for s in (1, -1): k = s*(-1)**i; steel(g, [P(i+j/8, k*R*math.cos(math.pi*j/8)) for j in range(9)], w, w, uit+(w*.55 if s > 0 else 0), 1.1, mat)
        for t, m in ((0, -1), (n, 1)): steel(g, [P(t+m*R/l*math.cos(a), R*math.sin(a)) for a in (math.pi*(j/10-.5) for j in range(11))], w, w, uit+w*.25, 1.1, mat)
    g.samen(maak); [g.knop(*P(i, 0), r*.55, f'k{r*.16}+{r*.24} r{r*.08} r{r*.06}-{r*.22} r{r*.25}', uit, mat) for i in range(n+1)]


def hartkrul(g, x, y, h, w, uit, mat=N):
    """Een hart van twee krullen met een knop ertussen en blaadjes aan de punt; y is de bovenkant."""
    r = w*.235
    for s in (1, -1):
        krul(g, x+s*w*.25, y+r+.4, r, -s, 0 if s > 0 else 180, 1.15, .32, aan=[(x, y+h*.84), (x+s*w*.24, y+h*.74), (x+s*w*.42, y+h*.56), (x+s*w*.49, y+h*.38)], uit=uit, mat=mat)
        bloemblad(g, x+s*w*.06, y+h*.88, w*.4, h*.16, s*68, None, uit, .7, mat); bloemblad(g, x+s*w*.04, y+h*.9, w*.34, h*.13, s*112, None, uit, .7, mat)
    bol(g, x, y+h*.62, w*.09, h*.12, h*.1, hoog=w*.1, uit=uit, mat=mat); bloemblad(g, x, y+h*1.06, h*.2, w*.16, 0, None, uit, .6, mat)


def loophond(g, x0, x1, y, h, n, uit, mat=N):
    """Een lopende rand van krullen die uit elkaar voortkomen, met een blaadje in elke oksel."""
    w = (x1-x0)/n; r = min(h*.36, w*.36)
    for i in range(n):
        m = x0+w*(i+.52); krul(g, m, y, r, 1, 180, 1.2, .34, aan=[(m-w*.62, y+h*.36), (m-w*.42, y+h*.3), (m-r*1.12, y+h*.12)], uit=uit, mat=mat); bloemblad(g, m-w*.44, y+h*.06, h*.42, h*.2, -24, None, uit, .7, mat); bloemblad(g, m+r*.5, y+h*.3, w*.42, h*.16, 76, None, uit, .7, mat)


def staand(g, x, y0, y1, h, n, uit, mat=N, om=0): m = (y0+y1)/2; l = (y1-y0)/2; rondom(g, x, m, 270 if om else 90, lambda: loophond(g, x-l, x+l, m, h, n, uit, mat))


def hoekblad(g, x, y, r, uit, mat=N): g.samen(lambda: [bloemblad(g, x, y, r, r*.7, 45+90*i, None, uit, .5, mat) for i in range(4)]); bol(g, x, y, r*.2, r*.2, hoog=r*.3, uit=uit, mat=mat)


def fig_1(g):
    # 1: deuromlijsting met oren en een beslagen deur, boven met een kruisverband van latten en onder een paneel.
    c = 229; g.vlak(Polygon([(c+100.6, 547), (c+100.6, 231), (c+110, 231), (c+110, 188), (c-110, 188), (c-110, 231), (c-100.6, 231), (c-100.6, 547)]), 3.4, 18, N, [box(c-76, 213, c+76, 548)])
    omlijst_(g, c, 110, 188, 547, 9.4, 43, 'r1.6+7 k1+1 h5-3.4 r8 r1-1', 0); g.vlak((108, 547, 350, 550.4), 12, 18)
    L, P, M = box(c-44.6, 243, c+44.6, 406), box(c-44.6, 430, c+44.6, 516), box(c-52, 236.6, c+52, 523.6)
    g.vlak((c-76, 213, c+76, 547), -5, 10, HOUT, [M]); g.vlak(M, -6, 10, HOUT, [L, P])
    g.vlak(L, -9.6, 10, GLAS); rand_(g, L, 'k1.4+1.2 r.4 h1.4-1.8', -6, 1, HOUT); V = []; Y = [246.2, 287.2, 324.5, 362.8, 402.8]
    for j, (a, b) in enumerate(zip(Y, Y[1:])):
        for s in (1, -1): x0, x1 = sorted((c, c+s*41.4)); lat = LineString([(x0, a if (s < 0) == (j % 2 == 0) else b), (x1, b if (s < 0) == (j % 2 == 0) else a)]).buffer(2.9, cap_style=2); V += [d.simplify(.05) for d in delen(box(x0, a, x1, b).buffer(-3.1, join_style=2).difference(lat)) if d.area > 20]
    vleugel_(g, krimp(L, 2.8), V, -7, HOUT, 2.4, 10, 0, 'k.7+1 r.5 h1.2+1.6')
    g.vlak(P, -10, 10, HOUT); rand_(g, P, 'k1.2+4.6 r.8 r.6-3.4 r.6 p6.2+3 r5.4 k1+1.2 r1 r.6-1.4 r.4', -10, 1, HOUT); g.vlak(krimp(P, 17.4), -6, 10, HOUT)
    for y in (225, 325, 418, 477, 535.6): [nop(g, c+s*63.4, y, 5.4, -5) for s in (1, -1)]
    for y in (258, 291.6, 356, 387.6, 447, 505.6): [spijker(g, c+s*63.4, y, 3.5, -5) for s in (1, -1)]
    for y in (225, 535.6): nop(g, c, y, 5.4, -5); [spijker(g, c+s*31.6, y, 3.5, -5) for s in (1, -1)]
    [oog_(g, c+s*22.2, 418, 4.6, -6) for s in (1, -1)]


def fig_2(g):
    # 2: omlijsting met vlechtbanden tussen ronde schilden, onder een vlakke fries en een kroonlijst.
    c = 543; O = box(c-78.8, 198, c+78.8, 546); m = c-102.3; V = []
    for s in (1, -1):
        X = lambda x: c+s*(c-x); q = unary_union([box(c-120, 158, c, 193.6), box(c-120, 158, c-84.4, 354)]).difference(Point(c, 175.4).buffer(23, quad_segs=14)).difference(Point(m, 354).buffer(22, quad_segs=14)); V.append(Polygon([(X(x), y) for x, y in q.exterior.coords]).buffer(0)); q = box(c-120, 354, c-84.4, 521).difference(Point(m, 354).buffer(22, quad_segs=14)); V.append(Polygon([(X(x), y) for x, y in q.exterior.coords]).buffer(0))
    V = [max(delen(q), key=lambda d: d.area).simplify(.05) for q in V]; g.vlak((c-124.4, 153, c+124.4, 531), 4, 18, N, [O, *V]); g.vlak((c-124.4, 98, c+124.4, 153), 3, 18); [(g.vlak(q, -.6, 16), treden_(g, q, [(4.6, 3.2), (5.4, 1.6)], onder=-.6)) for q in V]
    for s in (1, -1):
        X = lambda x: c+s*(c-x); vlechtband(g, (X(453), 175.4), (X(503), 175.4), 4, 9.2, -.6); vlechtband(g, (X(m), 187.6), (X(m), 317), 9, 9.8, -.6); vlechtband(g, (X(m), 393.4), (X(m), 508), 8, 9.8, -.6); g.knop(X(m), 175.4, 6.6, 'k1.4+2.6 r1', -.6); bloem(g, X(m), 175.4, 6.4, 8, 2.4)
        # het schild met twee gekruiste houwelen en een kwast
        x = X(m); kring(g, x, 354, 15.8, 'r1+1.2 r1.6 r.8-.7', 4)
        for k in (1, -1): steel(g, [(x-k*6, 365), (x, 356), (x+k*9, 343.6)], .7, .9, 4, 1.2); steel(g, [(x+k*2.4, 345.6), (x+k*6, 344.4), (x+k*9.4, 346.6), (x+k*11, 352.6)], 1.1, .5, 4.6, 1.2)
        g.samen(lambda: [bloemblad(g, x+d*1.5, 359, 9.6-abs(d)*.6, 2.6, 180-d*9, 1.4, 4, .3) for d in (-3, -2, -1, 0, 1, 2, 3)]); bol(g, x, 357.6, 2.6, 1.8, hoog=1.8, uit=4)
        a, b = sorted((c+s*76.4, c+s*125.8)); g.vlak((a, 531, b, 545.4), 6, 18)
    kring(g, c, 175.4, 16.6, 'r1+1.2 r1.6 r.8-.7', 4); klein_borst(g, c, 175, 26, -1, 4)
    for s in (1, -1): vleugel(g, c+s*3, 180, 11, 5, s, 4, 20, rijen=2)
    kap_(g, c-124.4, c+124.4, 124, 'r2+1.6 k4+5 r8+7 r1+1.6 z6.6+14 r5.4+3', 3, 18); g.vlak((388, 545.4, 703, 548.6), 12, 18)


def fig_3(g):
    # 3: rijke omlijsting: de lijsten keren onderaan om op twee gebeeldhouwde voetstukken; fries met ranken en consoles.
    c = 862.4; g.vlak((c-120, 104, c+120, 470.6), 1, 18, N, [box(c-82.4, 204.6, c+82.4, 472)]); g.vlak((c-82.4, 531, c+82.4, 541.6), 4, 18); g.vlak((712, 541.6, 1008, 545), 18, 18)
    omlijst_(g, c, 116, 171, 470, 0, 0, 'k2+7 r1.4 r1-1 r4.6 s4.2+1.8 r3.2-.6 s3+1.4 r2-.4 h2.6-2 r4 r1-1 r4.2', 1, onder=82.4)
    P = lambda d: [(c+82.4, 470-d), (c+116-d, 470-d), (c+116-d, 171+d), (c-116+d, 171+d), (c-116+d, 470-d), (c-82.4, 470-d)]; touw(g, P(11.1), 1.5, 5.2, 6.2); parels(g, P(17.8), 6.4, 1.2, 5.8)
    for s in (1, -1):
        a, b = sorted((c+s*120, c+s*135.6)); m = (a+b)/2; g.vlak((a, 104, b, 541.6), 2, 18); g.vlak((a, 112, b, 201), 4, 1); kap_(g, a, b, 119, 'r1.4+1 h2.6+1.6 r2+1', 6, 1)
        for x in (m-3.9, m+3.9): p = [(x-3.2, 119), (x+3.2, 119), *cirkelboog(x, 197.6, 3.2, 0, -180, stap=18)]; g.vlak(p, 7, 1); g.lijst(cirkelboog(x, 192, 3.2, 0, -180, stap=30), 'r.6+.6 r.4-.4', 7, 5)
        # het voetstuk met zijn snijwerk
        a, b = sorted((c+s*82.4, c+s*120)); m = (a+b)/2; g.vlak((a, 479, b, 531), 9, 18, N, [box(a+3, 484, b-3, 521.4)]); inzet(g, box(a+3, 484, b-3, 521.4), 9, 'h1.4-1.6', 7.4, N, 16); kap_(g, a, b, 480.6, 'r1+.8 h4+3.4 r1+.6 r2.4+1', 9, 18); kap_(g, a, b, 531.4, 'r1.6+4.6 r1-.6 h4-3 r1.4-.4', 9, 18); g.vlak((a-5.4, 531, b+5.4, 541.6), 14.6, 18); y = 502.6
        g.samen(lambda: [loofblad(g, [(m+math.cos(t)*7, y-math.sin(t)*7), (m+math.cos(t+.24)*15, y-math.sin(t+.24)*15), (m+math.cos(t+.1)*20, y-math.sin(t+.1)*20)], 3, 6.4, 7.4) for t in (math.radians(45+90*i) for i in range(4))]); g.samen(lambda: [bloemblad(g, m+12*math.cos(t), y-12*math.sin(t), 5.6, 5, 90-math.degrees(t), 1.6, 7.4, .4) for t in (math.pi*i/2 for i in range(4))])
        if s < 0: g.knop(m, y, 11.4, 'k1+2.6 r2.4 r1-1.4 r7', 7.4); bloem(g, m, y, 6.6, 6, 8.6)
        else: g.knop(m, y, 9.6, 'k4+2 r5.6', 7.4); kop(g, m, y+.6, 16, 9, 'krul')
    # de fries, de lijst erboven en de kroonlijst
    kap_(g, c-120, c+120, 125.4, 'r2+.8 h3+2 r1.4+.8 k3+2 r3+1', 1, 2, links=0, rechts=0); g.vlak((c-135.6, 103, c+135.6, 113.4), 9, 18); kap_(g, c-135.6, c+135.6, 107.4, 'r1+.8 k5.4+5 r.8+.8 z5+7.4 r3+1.4', 9, 18); n = 46; g.samen(lambda: [bol(g, c-138+276*(i+.5)/n, 103.4, 1.9, 1.9, 1.9, hoog=1.7, uit=12.4) for i in range(n)])
    kring(g, c, 146, 9.4, 'r1+1 k1.6+.6 r.8-.6', 1); g.samen(lambda: [bol(g, c+12.4*math.cos(math.pi*i/10), 146-12.4*math.sin(math.pi*i/10), 1.8, 1.5, hoog=1.5, uit=1) for i in range(20)])

    def half():
        steel(g, [(c+3, 131), (c+5, 127.6), (c+11, 127), (c+12, 130), (c+8, 132)], 1.2, .8, 1, 1.1)                         # de strik boven de krans
        p = [(c+10, 164), (c+24, 163.6), (c+36, 158), (c+41, 148), (c+39, 138), (c+31, 134), (c+24, 137.6)]; steel(g, p, 1.6, 3, 1, 1.1); krul(g, c+27, 141, 4.6, -1, 90, 1.1, .4, uit=1); loofblad(g, [(c+17, 140), (c+20, 150), (c+16, 162)], 4, 8, 1)
        p = [(c+40, 158), (c+49, 154), (c+53, 146), (c+50, 138)]; steel(g, p, 2.8, 2, 1, 1.1); krul(g, c+56, 134.6, 6.6, 1, 180, 1.2, .36, uit=1); [bloemblad(g, c+x, y, l, 5, d, None, 1, .8) for x, y, l, d in ((52, 156, 13, 84), (54, 160, 14, 108), (46, 160, 10, 140), (62, 138, 11, 40), (64, 142, 11, 70))]
        q = voluut(c+91, 147, 19, 1, 235, 1.25, 30, .22); steel(g, [(c+60, 162), (c+68, 164.6), (c+76, 164), *q], 2.2, 1.1, 1, 1.2); [bloemblad(g, x, y, l, 6.4, d, None, 1.4, .6) for x, y, l, d in [(c+91+19*math.cos(t), 147-19*math.sin(t), 9.6, 90-math.degrees(t)+38) for t in (math.radians(200-34*i) for i in range(8))]]
        bloem(g, c+91, 147, 7, 7, 1.4); [bloemblad(g, c+91+11*math.cos(t), 147-11*math.sin(t), 6.4, 4, 90-math.degrees(t)+60, None, 1.2, .6) for t in (math.radians(60*i) for i in range(6))]; [bloemblad(g, c+x, y, l, 6, d, None, 1, .7) for x, y, l, d in ((108, 160, 14, 60), (110, 154, 11, 84), (109, 136, 12, 96), (106, 132, 11, 72))]
    beide(g, c, lambda: g.samen(half))


def portaal_12(g):
    # 12: boogpoortje tussen vlakke pilasters, met doorgaande lijsten.
    c = 862.4; g.vlak((791, 276, 933.6, 483), 0, 14, N, [poort(c-32.6, c+32.6, 484, 351), box(790, 312, 808, 408), box(916.8, 312, 934, 408)]); [lagen_naast(g, *sorted((c+s*54.4, c+s*71.2)), [311.4, 314.4, 324.6, 335.4, 345.8, 356, 366.8, 377.2, 388, 398, 408.4], 0, 14) for s in (1, -1)]
    g.boog(c, 351, 32.6, 'r1.4+.8 r1.6+.6 r1.2+.6 k1.6+1 r1.6+.8', 0, onder=355); wigsteen(g, (c-4.4, c+4.4), (c-3.2, c+3.2), [(6.4, 311), (5.4, 320)], 1)
    for s in (1, -1):
        a, b = sorted((c+s*40, c+s*54)); g.vlak((a, 311, b, 440), 4, 14); kap_(g, a, b, 317.6, 'r1+.8 k2.4+2 r3+1.2', 4, 14); kap_(g, a, b, 323, 't1.4+.8', 4, 1); kap_(g, a, b, 447.6, 'r5+2.2 r1-.6 h2-1.2', 4, 14); g.vlak((a-1.8, 452, b+1.8, 474), 6, 14); kap_(g, a-1.8, b+1.8, 454, 'r1+.6 h2+1.2 r3.6+.8', 6, 14); kap_(g, a-1.8, b+1.8, 482.6, 'r7+1.8 h1.6-1', 6, 14)
        a, b = sorted((c+s*32.6, c+s*40)); g.vlak((a, 354, b, 482.6), 1.6, 14); kap_(g, a, b, 360.6, 'r1+.6 k2.6+2 r2.4+1', 1.6, 14); kap_(g, a, b, 366, 't1.2+.6', 1.6, 1); kap_(g, a, b, 454, 'r1+.6 h1.6+1 r4+.6', 1.6, 14); kap_(g, a, b, 482.6, 'r7+1.6 h1.4-.8', 1.6, 14)
        a, b = sorted((c+s*54, c+s*71.2)); k = dict(links=0, rechts=0); kap_(g, a, b, 414.6, 'r2.6+.8 r1-.4 k2+2', 0, 2, **k); kap_(g, a, b, 448, 'r4+.8 r3.4+.8', 0, 2, **k); kap_(g, a, b, 454, 'r2+.8 r4+.8', 0, 2, **k); kap_(g, a, b, 482.6, 'r6+1.6 r1-.6', 0, 2, **k)
        X = lambda x: c+s*(x-c); g.lijst([(X(x), y) for x, y in ((933.6, 416.6), (924, 416.6), (921.6, 419.6), (921, 426), (921.6, 432), (924, 435), (933.6, 435))], 'r.8+.8 r.4-.4', 0, 0)
    k = dict(links=0, rechts=0); kap_(g, 791, 933.6, 311, 'r2.6+.8 r4+.8', 0, 2, **k); kap_(g, c-54, c+54, 311, 'r2.6+.8 r4+.8 r1+.6 k3+2 r1.6+1', 4, 2); kap_(g, 791, 933.6, 304.4, 'r1+.6 k3+2 r1.6+1', 0, 2, **k); g.vlak((c-54, 277, c+54, 311), 4, 2)
    kap_(g, 791, 933.6, 290, 'r1.6+.8 h2.4+2 r1+.8 r2+3 r1+.6 o3.4+2.6 r2+1', 0, 2, **k); kap_(g, c-54, c+54, 290, 'r1.6+.8 h2.4+2 r1+.8 r2+3 r1+.6 o3.4+2.6 r2+1', 4, 2); g.vlak((793, 482.6, 931.4, 488.4), 14, 14); g.vlak((787, 488.4, 938, 491), 18, 14)


def portaal_11(g):
    # 11: poortje met pilasters op voetstukken, een laag venster met een deelzuiltje boven de deur.
    c = 542.8; k = dict(links=0, rechts=0); g.vlak((471.4, 280, 614.2, 486), 0, 14, N, [box(c-32.6, 322.6, c+32.6, 353), box(c-32.6, 371.4, c+32.6, 487), box(470, 311, 489, 411), box(596.6, 311, 616, 411)]); [lagen_naast(g, *sorted((c+s*53.8, c+s*71.4)), [310, 318.4, 328.6, 339.4, 349.6, 360, 370.2, 381, 391.6, 402, 411], 0, 14) for s in (1, -1)]
    for s in (1, -1):
        a, b = sorted((c+s*41, c+s*55)); m = (a+b)/2; g.vlak((a, 315, b, 441), 5, 14, N, [box(m-4.4, 332, m+4.4, 409)]); verdiept(g, box(m-4.4, 332, m+4.4, 409), 5, 1.2, 'r.8 h1+1', diep=12); kap_(g, a, b, 318.6, 'r1+.8 r2.4+.8', 5, 14); kap_(g, a, b, 331.6, 't1.6+.8', 5, 1)
        acanthus(g, m, 319.6, 330, 7.6, 5, 3, omlaag=0); [acanthus(g, m+e*5.2, 319.6, 330, 5.4, 5, 3) for e in (1, -1)]; [krul(g, m+e*6.2, 320.8, 1.9, e, 90, 1.1, .4, uit=6) for e in (1, -1)]
        kap_(g, a, b, 412.6, 'r2.4+1.2', 5, 14); kap_(g, a, b, 418.6, 'r2.2+1.2', 5, 14); bloem(g, m, 414.4, 2.6, 6, 5); [bol(g, m+e*4.4, 414.4, 1.6, 1.3, hoog=1.2, uit=5) for e in (1, -1)]; rand_(g, [(m, 418.8), (m+3.6, 422.6), (m+3.6, 435), (m, 438.8), (m-3.6, 435), (m-3.6, 422.6)], 'r.8+1 r.4-.4', 5, 1)
        kap_(g, a, b, 449.4, 'r4.6+3 r1-.8 h3-1.8 r1-.2', 5, 14); g.vlak((a-1.6, 449, b+1.6, 480), 8, 14); kap_(g, a-1.6, b+1.6, 457.4, 'r1+.6 h2.6+1.8 r3.4+1', 8, 14); kap_(g, a-1.6, b+1.6, 485.4, 'r6+2 h1.6-1.2', 8, 14)
        a, b = sorted((c+s*32.6, c+s*41)); g.vlak((a, 371, b, 485.4), 1.6, 14); kap_(g, a, b, 377, 'r1+.6 k2.6+2.6 r2+1', 1.6, 14); kap_(g, a, b, 382.6, 't1.4+.6', 1.6, 1); kap_(g, a, b, 485.4, 'r6+1.6 h1.6-1', 1.6, 14); a, b = sorted((c+s*36.8, c+s*41)); g.vlak((a, 319, b, 356), 1.4, 1)
        a, b = sorted((c+s*55, c+s*71.4)); kap_(g, a, b, 418.6, 'r1.6+.8 h1.6+1 r2.4+1', 0, 2, **k); kap_(g, a, b, 446, 'r2.4+1.4 r1-.6', 0, 2, **k); kap_(g, a, b, 457.4, 'r1+.6 h2.6+1.8 r3.4+1', 0, 2, **k); kap_(g, a, b, 485.4, 'r6+1.4 r1-.6', 0, 2, **k)
        X = lambda x: c+s*(x-c); g.lijst([(X(x), y) for x, y in ((614.2, 420.4), (604.6, 420.4), (604.6, 422.8), (601.8, 424.4), (601.8, 434.8), (604.6, 436.2), (604.6, 438.4), (614.2, 438.4))], 'r.8+.8 r.4-.4', 0, 0)
    rand_(g, box(c-32.6, 322.6, c+32.6, 353), 'k1.6+1.2 r1.4+.6 r1.2-.8', 0, 0); ruit(g, (c-32.6, 322.6, c+32.6, 353), -8); g.vlak((c-4, 322.6, c+4, 326), 0, 6); g.vlak((c-2.6, 326, c+2.6, 350), -1, 5); kap_(g, c-2.6, c+2.6, 330, 'h3+1.6 r1.4+.4', -1, 5); kap_(g, c-2.6, c+2.6, 353, 'r2.4+1.4 h1.4-.8', -1, 5)
    kap_(g, c-41, c+41, 371.4, 'r2.6+.8 r4+.8 h2+1.4 r2+1 r1.6-1 h2-1.4', 1.4, 2, **k); C = 'r1.4+.8 h1.6+1.4 r3+1 r2+2 o4+3 r2.4+1'
    for a, b, u in ((471.4, 614.2, 0), (c-55, c+55, 5)): kk = k if not u else {}; u and g.vlak((a, 281, b, 316), u, 2); kap_(g, a, b, 316, 'r3.4+.8 r3+.8 k1.6+1.2 r1.6+.8', u, 2, **kk); kap_(g, a, b, 294.6, C, u, 2, **kk)
    touw(g, [(c-56, 289), (c+56, 289)], 1.3, 3.4, 8.6)
    for x in (c-48, c, c+48): kring(g, x, 300, 2.7, 'k1.5+1.2 r.4-.4', 5)
    for s in (1, -1): a, b = sorted((c+s*6.6, c+s*41.6)); rand_(g, [(a+2, 296.6), (b-2, 296.6), (b-.6, 300), (b-2, 303.6), (a+2, 303.6), (a+.6, 300)], 'r.8+.9 r.4-.4', 5, 1)
    g.vlak((475.6, 485.4, 612, 491.6), 14, 14); g.vlak((469.6, 491.6, 618, 494), 18, 14)


def fig_4(g):
    # 4: betimmering met pilasters vol hartkrullen, een beslagen kozijn en een deur met twee gegoten ijzeren roosters voor het glas; eronder de doorsnede.
    c = 232.4; W = HOUT; k = dict(links=0, rechts=0); g.vlak((c-116, 637, c+116, 1012), 0, 14, W, [box(c-62.6, 819, c+62.6, 1013), box(c-85, 643, c+85, 672), box(c-85.6, 681, c+85.6, 698.6), box(c-62.6, 729.6, c+62.6, 806)]); inzet(g, box(c-85, 643, c+85, 672), 0, 'h1-1 r.4', -1, W, 12); inzet(g, box(c-85.6, 681, c+85.6, 698.6), 0, 'h1-1.6 r.4', -1.6, W, 12)
    kap_(g, c-88, c+88, 680, 'r1+.6 k1.6+1.4', 0, 2, W, **k); kap_(g, c-88, c+88, 704, 'r1.6+.8 r1-.4 k1.6+1.4 r1-1', 0, 2, W, **k); bloem(g, c, 689.8, 9, 8, -1.2, W)
    for s in (1, -1): rondom(g, c+s*48, 689.8, 90 if s > 0 else 270, lambda: [hartkrul(g, c+s*48, 689.8-37+22*i, 21, 16, -1.6, W) for i in range(3)]); bloemblad(g, c+s*83, 689.8, 7, 7, -90*s, None, -1.6, .5, W)
    for s in (1, -1):
        a, b = sorted((c+s*89.6, c+s*116.6)); m = (a+b)/2; F = [box(m-9.4, 681, m+9.4, 698.6), box(m-9.6, 706, m+9.6, 984.6)]; g.vlak((a, 676, b, 988), 8, 1, W, F); g.vlak((a, 637, b, 988), 5, 14, W)
        [inzet(g, q, 8, 'h1-1.4 r.4', 6.4, W, 2) for q in F]; g.knop(m, 689.8, 9, 'k1.4+1.4 r7.6', 6.4, W); bloem(g, m, 689.8, 7.4, 8, 7.8, W); [hartkrul(g, m, 706.6+22.9*i, 21.6, 18.4, 6.4, W) for i in range(12)]; [kap_(g, a, b, y, 'k1.4+1.4 r1', 8, 1, W) for y in (680, 704)]
        # de console met twee gleuven, bovenaan breder
        q = lambda y: 9.8-(y-638)*.05; g.vlak([(m-13.2, 637.6), (m+13.2, 637.6), (m+13, 677), (m-13, 677)], 8, 1, W, [poort(m-8.6+.6, m-1.8, 675.4, 652), poort(m+1.8, m+8, 675.4, 652)]); g.vlak((m-9, 646, m+9, 676), 6, 1, W); acanthus(g, m, 637.8, 645.6, 17, 8, 4, W); [g.vlak((m+e*11-1.2, 638, m+e*11+1.2, 676), 9.4, 1, W) for e in (1, -1)]
        kap_(g, a, b, 1001.4, 'r5+3 r1.4-1 t2+.8 r1-.6 t2+.6 r1.6-.4', 8, 14, W); kap_(g, a, b, 1012.6, 'r11+4.6', 8, 14, W); g.vlak((a-4, 1012.4, b+4, 1059.6), 16, 14, N); u, w = sorted((c+s*62.6, c+s*86)); g.vlak((u, 1010.6, w, 1059.6), 6, 14, N)
        # het beslagen kozijn
        u, w = sorted((c+s*62.6, c+s*78)); g.vlak((u, 713, w, 1010.6), 3, 2, W); u, w = sorted((c+s*78, c+s*88)); g.vlak((u, 704, w, 1010.6), 1, 2, W); [spijker(g, c+s*70, y, 3.4, 3) for y in (722.4, 753, 783.4, 813, 845.6, 877.6, 908.6, 940, 971, 1002)]; [spijker(g, c+s*35, y, 3.4, 3) for y in (722.4, 813)]
    for y0, y1 in ((713, 729.6), (806, 819)): g.vlak((c-62.6, y0, c+62.6, y1), 3, 2, W)
    [spijker(g, c, y, 3.4, 3) for y in (722.4, 813)]; g.lijst([(c-78, 1010.6), (c-78, 713), (c+78, 713), (c+78, 1010.6)], 'k1.4+1.4 r1 r1.6-.6 r.6-.8', 3, 0, W)
    # het bovenpaneel: een rand van krullen om een liggend kruis
    P = box(c-62.6, 729.6, c+62.6, 806); T = box(c-57.6, 734.6, c+57.6, 801); g.vlak(P, -1.6, 12, W, [T]); g.vlak(T, -1.7, 12, GLAS); rand_(g, P, 'k1.4+1.4 r1 h2.2-3.4 r.6-.4', 1, 1, W); u = -1.6; I = box(c-46.6, 745.6, c+46.6, 790); rand_(g, I, 'k1+1 r.6 r.4-.6', u, 0, STAAL); rand_(g, T, 'r.8+.6', u, 1, STAAL)
    for y in (740, 795.8): loophond(g, c-46, c+46, y, 9.6, 7, u, STAAL); [hoekblad(g, c+s*52, y, 5, u, STAAL) for s in (1, -1)]
    for s in (1, -1): staand(g, c+s*52, 746, 789.6, 9.6, 3, u, STAAL, s > 0)
    y = 767.6; kring(g, c, y, 5, 'k1.6+1.6 r.8', u, STAAL); g.samen(lambda: [bol(g, c+8.4*math.cos(t), y-8.4*math.sin(t), 2.2, 2.2, hoog=1.8, uit=u, mat=STAAL) for t in (math.pi*i/4 for i in range(8))])
    for t in (45, 135, 225, 315): e, f = math.sin(math.radians(t)), -math.cos(math.radians(t)); steel(g, [(c+e*9, y+f*9), (c+e*25, y+f*25)], 1, .8, u, 1.2, STAAL); bloemblad(g, c+e*15, y+f*15, 12, 5, t, None, u, .8, STAAL); [bloemblad(g, c+e*13.6, y+f*13.6, 7, 3, t+d, None, u, .6, STAAL) for d in (52, -52)]
    for s in (1, -1):
        steel(g, [(c+s*9, y), (c+s*44, y)], 1.1, .9, u, 1.2, STAAL); [bol(g, c+s*x, y, 1.4, 2.6, 2.6, hoog=2, uit=u, mat=STAAL) for x in (13, 19, 22)]; bloemblad(g, c+s*38, y, 8.4, 4.4, 90*s, None, u, .8, STAAL); bloemblad(g, c, y+s*8, 13, 9, 90+90*s, None, u, .4, STAAL)
        for e in (1, -1): krul(g, c+s*30.6, y+e*6.6, 4.4, s*e, 270 if e > 0 else 90, 1.1, .34, aan=[(c+s*41, y+e*1), (c+s*38, y+e*7), (c+s*34.6, y+e*10.6)], uit=u, mat=STAAL); krul(g, c+s*38.4, y+e*12.6, 2.4, -s*e, 0 if s > 0 else 180, 1, .4, uit=u, mat=STAAL); bloemblad(g, c+s*31, y+e*11, 6, 3, 90-s*90+(-s*e*140 if s > 0 else -s*e*140), None, u, .6, STAAL)
    # de deur
    D = box(c-62.6, 819, c+62.6, 1060); K = box(c-49, 833.4, c+49, 999.6); g.vlak(D, -2, 10, W, [K, box(c-48, 1011, c+48, 1047.4)]); g.lijst([(c+62.6, 1010.6), (c+62.6, 819), (c-62.6, 819), (c-62.6, 1010.6)], 'k1.4+4 r1.6 h2-4', -2, 0, W); inzet(g, box(c-48, 1011, c+48, 1047.4), -2, 'h1-1 r.4', -3, W); v = -5.4; g.vlak(K, v, 10, GLAS); rand_(g, K, 'k1.4+4.8 r1 h2.4-3.6 r.6-1', v, 1, W)
    Y = [839, 852, 910.4, 924, 981.6, 994.6]; X = [c-43.6, c-31, c+31, c+43.6]; R = [krimp(box(X[i], Y[j], X[i+1], Y[j+1]), .7) for i in range(3) for j in range(5)]; g.vlak(box(X[0], Y[0], X[3], Y[5]), v+1.6, 8, STAAL, R)
    for j in (0, 2, 4): loophond(g, X[1]+1, X[2]-1, (Y[j]+Y[j+1])/2, 10.4, 4, v, STAAL); [hoekblad(g, c+s*37.3, (Y[j]+Y[j+1])/2, 6, v, STAAL) for s in (1, -1)]
    for j in (1, 3):
        [staand(g, c+s*37.3, Y[j]+1, Y[j+1]-1, 10.4, 4, v, STAAL, s > 0) for s in (1, -1)]; y = (Y[j]+Y[j+1])/2; g.knop(c, y, 15, 'k1+2 r1.6 k.8-1.6 r11.6', v, STAAL); bloem(g, c, y, 10.4, 8, v+.4, STAAL); [rondom(g, c, y, 22.5+45*i, lambda: hartkrul(g, c, y-28.4, 11.6, 14.6, v, STAAL)) for i in range(8)]
        for e in (1, -1): [bloemblad(g, c+s*21.6, y+e*20, 10.6, 5.4, {(1, -1): 45, (1, 1): 135, (-1, 1): 225, (-1, -1): 315}[(s, e)], None, v, .6, STAAL) for s in (1, -1)]
    # de kroonlijst breekt om boven de pilasters
    C = 'r1.2+1 k3+3 r8+6 r1+1 k4+3.4 r1+.8 r3+1.6'; kap_(g, c-90, c+90, 638, C, 1, 14, W, **k); [kap_(g, *sorted((c+s*89.6, c+s*116.6)), 638, C, 8, 14, W) for s in (1, -1)]; g.vlak((98, 1059.6, 372, 1063), 22, 18)
    # de doorsnede in plattegrond
    M = Polygon([(114, 1066), (141, 1066), (142, 1075), (142, 1095.6), (150, 1095.6), (150, 1117), (114, 1117)]); g.vlak(M.buffer(-.4), 18.4, 14, MORTEL); [g.vlak(d, 20, 14, BAK) for i in range(6) for x in ((114, 133, 152) if i % 2 else (114, 123.4, 142.4)) for d in delen(M.intersection(box(x, 1066+8.5*i, x+(19 if i % 2 or x > 114 else 9.4), 1074.5+8.5*i)).buffer(-.5, join_style=2)) if d.area > 3]; q = lambda t: Polygon([tuple(map(float, w.split(','))) for w in t.split()])
    for i, t in enumerate(('142.4,1075.6 160.6,1075.6 160.6,1086 168.6,1086 168.6,1095.4 142.4,1095.4', '161,1075.6 168,1075.6 168,1073 175.6,1073 175.6,1075.6 207.6,1075.6 207.6,1080 212.6,1080 215,1088 215,1090.4 169,1090.4 169,1085.6 161,1085.6', '175.6,1088.4 209.6,1088.4 209.6,1090.4 175.6,1090.4', '152.4,1090.8 216.6,1090.8 216.6,1098 152.4,1098', '208,1075.6 239,1075.6 246.4,1080 246.4,1084 239,1087.8 216.4,1087.8 213,1079.6 208,1079.6', '246.8,1080.4 252,1080.4 252,1079 278,1079 278,1080.4 283,1080.4 283,1079 295,1079 295,1084 246.8,1084', '239,1088.2 295,1088.2 295,1094.4 239,1094.4')): g.vlak(q(t), 20+(0, .4, 1, .8, .2, -.4, .6)[i], 14, KOPS)
    g.vlak((240, 1075.6, 295, 1078.4), -3, 14, W); g.vlak((240, 1085.4, 295, 1088), -3, 14, W)


def fig_5(g):
    # 5: deuropening met een gesloten bovenpaneel in een brede omlijsting met een verdiept veld.
    c = 547.4; O = box(c-87.4, 797.6, c+87.4, 1060); B = box(c-88.6, 679, c+88.6, 765); V = unary_union([box(c-137, 630.6, c+137, 653.4), box(c-137, 630.6, c-113.4, 1031), box(c+113.4, 630.6, c+137, 1031)])
    g.vlak((c-141, 627, c+141, 1040), 4, 18, N, [box(c-109.4, 657.4, c+109.4, 1041), V]); g.vlak(V, 1, 16); rand_(g, V, 'h4-3', 4, 1)
    Q = box(c-109.4, 657.4, c+109.4, 1040); g.vlak(Q, -1, 18, N, [B, O]); g.lijst([(c+109.4, 1040), (c+109.4, 657.4), (c-109.4, 657.4), (c-109.4, 1040)], 'k2.6+4.4 r1 r1.4-2.6 r1.4-1.8', -1, 0)
    rand_(g, (c-101.6, 665.6, c+101.6, 777), 'k1.2+1 r1.4 r.8-.5', -1, 1); g.lijst([(c+101.6, 1040), (c+101.6, 784), (c-101.6, 784), (c-101.6, 1040)], 'k1.2+1 r1.4 r.8-.5', -1, 0); inzet(g, B, -1, 'k1.4+1 r.8 h2-3.4 r.4', -3.4, N, 16); g.lijst([(c-87.4, 1040), (c-87.4, 797.6), (c+87.4, 797.6), (c+87.4, 1040)], 'k1.4+1.2 r1 r.4-.4', -1, 0)
    for s in (1, -1): a, b = sorted((c+s*104.6, c+s*141)); kap_(g, a, b, 1040, 'r2.4+2 h2.4-1.6', 4, 18); g.vlak((a-1, 1039.4, b+1, 1058.6), 7, 18); a, b = sorted((c+s*85, c+s*104.6)); g.vlak((a, 1039.4, b, 1058.6), 1, 18)
    kap_(g, c-141, c+141, 627, 'r1.6+1 h5+4 r1+1 k3+3 r1+1 r7+4 r1+1 z5+5 r2.4+1', 4, 18); g.vlak((390, 1058.6, 708, 1062), 14, 18)


def portaal_13(g):
    # 13: poortje met ionische zuilen onder een fronton en een deuromlijsting met oren.
    c = 547; O = box(c-36, 894.6, c+36, 1035); g.vlak((c-67.4, 866, c+67.4, 1034), 0, 14, N, [O]); omlijst_(g, c, 49.4, 885, 1016, 3, 13, 'k2+3 r.8 r1.4-.8 r4.6 r.8-.8 r3.4', 0, onder=36)
    for s in (1, -1):
        x = c+s*60; a, b = sorted((c+s*36, c+s*47)); g.vlak((a, 1015.6, b, 1034), 2.4, 14); a, b = x-12, x+12; g.vlak((a, 1015.6, b, 1034), 12.4, 14); g.draai(x, 1015.6, 9.2, 't3.4+1.4 r1-.6 s2+.6 r.8 t2.4+.6', 3); g.schacht(x, 1006.8, 884, 8.4, 7.4, 3); ion(g, x, 877.4, 886.4, 7.4, 8.4, diep=2)
    A = 'r3+.6 r3.4+.8 r3.4+.8 r1+.6 k1.4+1.4'; g.vlak((c-67.4, 851, c+67.4, 877.6), 9.6, 14); kap_(g, c-67.4, c+67.4, 877.6, A, 9.6, 14); kap_(g, c-67.4, c+67.4, 859, 'r1.4+1 h2.4+2.6 r1+1 r3.6+3', 9.6, 14); g.geveltop(c-74, c+74, 851, 828.6, 'r1.2+1 h2.4+2 r1+.8 r2.6+3', 'r.8+.6 k2.4+3.4 r1.6+.8', 10, 8.6, diep=4); g.vlak((c-73, 848, c+73, 852), 9, 14)
    g.vlak((470.6, 1034, 625.6, 1038.6), 18, 14); g.vlak((464, 1038.6, 631.6, 1043.6), 24, 14)


def fig_6(g):
    # 6: deuromlijsting met een bladrand, fries en kroonlijst; daarboven een bovenlicht met smeedwerk en een monogram, in blokwerk.
    c = 862.8; Y = [598, 632.6, 667.6, 714.6, 754.4, 797, 835.6, 880.6, 924.6, 966, 991.6, 1059]; [lagen_naast(g, *sorted((c+s*96.6, c+s*138.4)), Y, 0, 18) for s in (1, -1)]; k = dict(links=0, rechts=0)
    O = box(c-75.6, 775.6, c+75.6, 1060); g.vlak((c-98.4, 700, c+98.4, 991.6), 1, 18, N, [O])
    for s in (1, -1):
        a, b = sorted((c+s*75.6, c+s*96.4)); g.vlak((a, 597, b, 702), 3, 18); g.vlak((a-(s < 0)*3.6, 686, b+(s > 0)*3.6, 702), 6, 18); kap_(g, a, b, 687, 'r1.4+2.4 h2.4-1.8', 3, 18, links=2 if s < 0 else 0, rechts=2 if s > 0 else 0); a, b = sorted((c+s*75.6, c+s*98.2)); g.vlak((a, 991.4, b, 1059), 7, 18)
        # de console naast de fries
        a, b = sorted((c+s*76, c+s*98)); m = (a+b)/2; stut(g, a, b, [(12, 726), (12, 730), (10, 738), (6.4, 746), (4, 754.6)], 2); acanthus(g, m, 727.4, 736.6, 18, 12, 4, omlaag=1); [steel(g, [(m+d*6.2, 738), (m+d*5.8, 744), (m+d*5.4, 749)], 2.9, 2.3, 7.4, 1.2) for d in (-1, 0, 1)]; [bol(g, m+d*5.4, 752, 1.9, 1.6, hoog=1.8, uit=4) for d in (-1, 0, 1)]
    # de bladrand om de deur
    g.lijst([(c+98.4, 991.6), (c+98.4, 754.6), (c-98.4, 754.6), (c-98.4, 991.6)], 'r2+4 r1-1 k1.6+2 r.6-3.4 r9.4 r.6+2.4 k2+1 r1.4-1 r1-1.2 r1.2-1 r2', 1, 0); L = LineString([(c-87.4, 990), (c-87.4, 763.6), (c+87.4, 763.6), (c+87.4, 990)]); n = 92

    def loof_():
        for i in range(n):
            q = L.interpolate((i+.5)/n, normalized=True); e = L.interpolate(min(1, (i+.6)/n), normalized=True); r = richting((q.x, q.y), (e.x, e.y))
            [bloemblad(g, q.x, q.y, 7.6, 4.4, r+d, 2, 1.8, .7) for d in (46, -46)]; i % 4 == 0 and bol(g, q.x, q.y, 1.6, 1.6, hoog=2.2, uit=2.2)
    g.samen(loof_)
    # fries en kroonlijst
    g.vlak((c-76, 726, c+76, 755), 3, 2); kap_(g, c-76, c+76, 729, 'r1+.6 k1.6+1', 3, 2, **k); kap_(g, c-76, c+76, 755, 'r1.4+.8 r.8-.4', 3, 2, **k); beide(g, c, lambda: rankwerk(g, c+7, c+74, 730.6, 752.6, 3, 3, begin=-1)); palmet(g, c, 752.4, 17, 20, 7, 3)
    kap_(g, c-98.4, c+98.4, 727, 'r1+.8 k3.6+3 r1+.8 r4.4+.8 r1+3.6 r5+6.6 r1+1 k4+2.4 r1+.8 r3+1', 6, 18); g.tanden(c-108.6, c+108.6, 716.4, 720.6, 52, 11, 2.4); n = 64; g.samen(lambda: [bol(g, c-108+216*(i+.5)/n, 723.4, 1.3, 1.3, hoog=1.2, uit=8.8) for i in range(n)]); n = 60; g.samen(lambda: [bol(g, c-116+232*(i+.5)/n, 706.4, 1.6, 1.6, hoog=1.4, uit=23) for i in range(n)]); g.vlak((c-119.6, 700.6, c+119.6, 726), 2, 18)
    # de lijst boven het bovenlicht
    E = 'r2+.8 r1.4+.8 k2.6+1.6 r2+1 r1+.8 h5+3.4 r1.4+1 r9.6+5 r1+1 k2+1.4 r1.6+.8'; g.vlak((719, 568, 1003, 599), 0, 18); kap_(g, 719, 1003, 598.6, E, 0, 2, **k); kap_(g, c-96.4, c+96.4, 598.6, E, 3, 2)
    # dorpel en treden
    g.vlak((c-75.6, 1026.6, c+75.6, 1033), 9, 18); g.vlak((c-75.6, 1033, c+75.6, 1043.6), 7.4, 18); g.vlak((c-97, 1043.6, c+97, 1048.6), 26, 18); kap_(g, c-92, c+92, 1050.6, 'h2+2', 22, 18); g.vlak((c-92, 1050, c+92, 1059), 22, 18); g.vlak((720, 1059, 1005, 1062), 32, 18)
    # het smeedwerk
    r, u = 1.15, -5; I = lambda p, a=r, b=None: ijzer(g, p, a, u, b)

    def kwart():
        for m, d in ((c-57, 1), (c-18.8, -1)):                                          # twee ringen met elk twee krullen naar elkaar toe; d is de kant van de knik
            X = lambda x: m+d*x
            I([(X(x), y) for x, y in ((-4, 598.8), (-13, 602), (-18.4, 608), (-18.8, 616), (-16.6, 621), (-14, 623), (-14, 628), (-8, 628.4), (-2, 632), (0, 637), (-1.4, 643), (-1.8, 649.6))])
            I([(X(x), y) for x, y in ((-4, 598.8), (3, 601.6), (5.6, 606.6))]+[(X(x-m), y) for x, y in voluut(m-1.6, 606.2, 7, 1, 0, 1.15, 26, .16)], r, .8); I([(X(-4), 598.8), (X(4), 598.4), (X(12), 602), (X(17.6), 608.6), (X(18.6), 616), (X(15), 624), (X(8), 629.6), (X(1), 629.4), (X(-5), 625), (X(-7.4), 619)]+[(X(x-m), y) for x, y in voluut(m+1.6, 618.8, 9, 1, 180, 1.2, 28, .16)], r, .8)
            bol(g, X(1), 612, 2.6, 1.8, hoog=1.6, uit=u, mat=STAAL)
        I([(c-39, 616), (c-42, 625), (c-50, 630.6), (c-56, 638), (c-57.6, 645), (c-56.6, 649.6)]); I([(c-37, 616), (c-34, 624), (c-26, 630.6), (c-20.6, 638), (c-19, 645), (c-20, 649.6)]); I([*voluut(c-68.6, 642.6, 6.8, -1, 300, 1.2, 26, .16)][::-1], .8, r); I([(c-65.4, 648.4), (c-61, 647), (c-58.4, 645)]); [bol(g, x, 615.6, 2, 3.6, hoog=2, uit=u, mat=STAAL) for x in (c-38, c-.4)]; bol(g, c-57.4, 643, 2, 2.6, hoog=2, uit=u, mat=STAAL)
        # de speerpunt
        I([(c-37.6, 650), (c-37.6, 634)], 1.5); g.vlak([(c-37.6, 627), (c-34.6, 633), (c-37.6, 639), (c-40.6, 633)], u+1, 1-u, STAAL); [bloemblad(g, c-37.6, 641, 6.6, 3, e*48, 1.2, u, .8, STAAL) for e in (1, -1)]; I(cirkelboog(c-48, 650, 6, 180, 0, 2.4, stap=20)); I(cirkelboog(c-27.6, 650, 6, 180, 0, 2.4, stap=20))

    def half(): i = len(g.b.d); kwart(); d = json.loads(json.dumps(g.b.d[i:])); z = g.H-649.6; g.b.d.append({'g': d, 'm': [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, -1, round(2*z, 2)]})
    beide(g, c, half); I([(c-19.6, 632), (c-19.6, 667.6)], 1.5); I([(c-25, 632), (c, 631.6), (c+10, 634), (c+17, 640), (c+19.6, 650), (c+16, 660), (c+8, 666), (c-2, 668), (c-24, 667.6)], 1.3); I([(c-20, 666.6), (c, 633.6), (c+17, 660)], 1.3); I([(c-10, 650.6), (c-4, 653), (c, 655), (c+8, 650)], 1.1); I([(c-14, 633), (c-5, 637), (c-1.6, 642), (c-4, 648), (c-12, 652)], 1)
    g.vlak((c-76, 597.6, c+76, 701), u-5, 1, GLAS); [g.vlak(q, u+1, 1-u, STAAL) for q in ((c-75.6, 598, c+75.6, 599), (c-75.6, 699.6, c+75.6, 700.6))]


def portaal_14(g):
    # 14: poortje met fronton op consoles, een zware sluitsteen en blokwerk; het muurvlak erboven is van baksteen.
    c = 862.4; W = [(-23, 880), (23, 880)]; k = dict(links=0, rechts=0); y0 = 816.4; h = (888.6-y0)/22; m = Muur(g, (798, y0, 926.8, 888.6), 22, 10.4, BAK); m.gat += [box(c-44, 856, c+44, 889), Polygon([(c-62, 851), (c, 824), (c+62, 851), (c+58, 858), (c-58, 858)])]; m.klaar(14)
    J = [905.6, 921.4, 937.4, 953.4]; S = [c-64.4, c-54, c-43.6]; O = box(c-23, 881, c+23, 1002)
    for s in (1, -1):
        X = lambda x: c+s*x
        for i, (a, b) in enumerate(zip(J, J[1:])):
            for u, w in (((27.4, 43.6), (43.6, 64.4)) if i != 1 else ((27.4, 53.4), (53.4, 64.4))): x0, x1 = sorted((X(u), X(w))); g.vlak((x0+.35, a+.35, x1-.35, b-.35), 2 if u < 40 else 0, 14)
        x0, x1 = sorted((X(27.4), X(64.4))); g.vlak((x0+.2, 888.6, x1-.2, 977), -.8, 13, N); kap_(g, x0, x1, 905.6, 'r1.6+.8 r1-.4 h2.4+1.6 r2+1 k3+2 r6+1', 0, 14, **k); kap_(g, *sorted((X(27.4), X(46.4))), 905.6, 'r1.6+.8 r1-.4 h2.4+1.6 r2+1 k3+2 r6+1', 2, 14, links=0 if s > 0 else 2, rechts=2 if s > 0 else 0)
        kap_(g, x0, x1, 976.6, 'r10.4+2.4 r1-.6 t6+1.6 r1-.8 h3-1 r1-.4', 0, 14, **k); kap_(g, *sorted((X(27.4), X(46.4))), 976.6, 'r10.4+2.4 r1-.6 t6+1.6 r1-.8 h3-1 r1-.4', 2, 14, links=0 if s > 0 else 2, rechts=2 if s > 0 else 0); g.vlak((x0, 976.6, x1, 1001.6), 3, 14); kap_(g, x0, x1, 982, 'r2.4+1.2 r1-.6', 3, 2, **k); kap_(g, x0, x1, 1001.6, 'r2+3 r1.6-1.4 r1-1', 3, 2, **k); g.vlak((min(X(23), X(47.4)), 976.6, max(X(23), X(47.4)), 1001.6), 6.4, 14)
        # de console met zijn vleugelstuk
        x0, x1 = sorted((X(33), X(43.6))); mm = (x0+x1)/2; g.vlak((min(X(27), X(46)), 856, max(X(27), X(46)), 890), 1, 14); g.vlak((min(X(11), X(30)), 856, max(X(11), X(30)), 878), 1, 14); stut(g, x0, x1, [(10, 858.6), (10, 868), (8, 874), (5.6, 877), (5, 884), (3.6, 889.4)], 2); [steel(g, [(mm+e*2.4, 862.6), (mm+e*2.4, 871.4)], 1.7, 1.7, 8.6, 1.2) for e in (1, -1)]; [steel(g, [(mm+e*3, 877), (mm+e*2.8, 888)], 1.4, 1.1, 4.4, 1.3) for e in (-1, 0, 1)]; kap_(g, x0, x1, 875.6, 't1.4+.6', 8, 1); kap_(g, min(X(33), X(43.6)), max(X(33), X(43.6)), 860.4, 'r2+1', 10, 1)
        krul(g, X(52), 866.4, 5.2, -s, 0 if s > 0 else 180, 1.3, .26, aan=[(X(46.8), 889), (X(47.6), 880), (X(52), 875.4), (X(56), 871.6)], uit=1); g.vlak(Polygon([(X(43.6), 858), (X(52), 861), (X(57), 866), (X(56), 871.6), (X(52), 875.4), (X(47.6), 880), (X(46.8), 889.6), (X(43.6), 889.6)]), 1, 10)
    # de omlijsting van de deur, de sluitsteen en de deur
    g.vlak((c-27.4, 877, c+27.4, 1001.6), 2, 14, N, [O]); g.lijst([(c+27.4, 976.6), (c+27.4, 877), (c-27.4, 877), (c-27.4, 976.6)], 'r1+4 k1.6+1 r.4 h1.4-3', 0, 0); wigsteen(g, (c-19, c+19), (c-15.6, c+15.6), [(6, 856), (5.4, 881.6)], 2); wigsteen(g, (c-9.4, c+9.4), (c-7.4, c+7.4), [(9, 857), (8, 882.6)], 1); q = [(c-6.6, 860.6), (c+6.6, 860.6), (c+5, 880), (c-5, 880)]; rand_(g, q, 'p2.6+2.6 r.4', 8, 1); g.vlak(krimp(Polygon(q), 2.8), 10.6, 1)
    Yd = [881, 889, 905.6, 921.4, 937.4, 953.4, 976.6, 1001.6]; Xd = [c-23, c-12, c+12, c+23]; spleet = box(c-5, 896, c+5, 920); P = [krimp(box(Xd[i], Yd[j], Xd[i+1], Yd[j+1]), .5) for i in range(3) for j in range(7)]; g.vlak(O, -8.8, 12, HOUT, [spleet]); [g.vlak(d.difference(spleet), -8, 1, HOUT) for d in P]; rand_(g, spleet, 'r1+1.6 r.6-.8', -8, 0, HOUT); g.vlak(spleet, -11, 13, GLAS)
    # hoofdgestel en fronton
    g.vlak((c-57.6, 850, c+57.6, 857), 5, 14); kap_(g, c-55, c+55, 858.6, 'r1+1 k1.6+1.6 r6+3', 8, 14); g.geveltop(c-60, c+60, 850, 826, 'r1+1 h4.4+1 r3+1 r1+1.4', 'r.8+.6 k2.6+2.6 r1.4+.8', 9, 6, diep=4)


# ---- Deuren ----
def fig_7(g):
    # 7: beslagen deur: latten vormen zeshoeken en kruisen over liggende delen; links de doorsnede. De spijkers staan zoals getekend alleen rechts.
    c = 236.4; H_ = []; q = lambda *p: Polygon(p)
    for y in (1184.6, 1301.6, 1419.6): H_ += [q((c-s*59, y-29), (c-s*38.8, y-8.4), (c-s*38.8, y+8.6), (c-s*59, y+29), (c-s*78.8, y+8.6), (c-s*78.8, y-8.4)) for s in (1, -1)]
    for y in (1242.6, 1361): H_.append(q((c-9.4, y-20), (c+9.4, y-20), (c+28.6, y), (c+9.4, y+20), (c-9.4, y+20), (c-28.6, y)))
    for y0, y1, y in ((1154, 1215.4, 1185), (1271.4, 1333, 1302), (1388.8, 1450, 1419)): H_.append(unary_union([box(c-8.6, y0, c+8.6, y1), box(c-30.6, y-8.2, c+30.6, y+8.2)]))
    for s in (1, -1):
        X = lambda *p: q(*[(c-s*(c-x), y) for x, y in p])
        H_ += [X((188.4, 1154), (201.8, 1168.8), (219.6, 1168.8), (219.6, 1154)), X((201.8, 1435.4), (219.6, 1435.4), (219.6, 1450), (188.4, 1450))]
        for y in (1242.6, 1361): H_ += [X((201.6, y-42.4), (219.8, y-42.4), (219.8, y-23.6), (200.4, y-4), (181.6, y-4), (181.6, y-22.4)), X((201.6, y+42.4), (219.8, y+42.4), (219.8, y+23.6), (200.4, y+4), (181.6, y+4), (181.6, y+22.4)), X((157.6, y-38.4), (173.4, y-22.6), (173.4, y-4), (157.6, y-4)), X((157.6, y+38.4), (173.4, y+22.6), (173.4, y+4), (157.6, y+4))]
        H_ += [X((157.6, 1154), (168.4, 1154), (157.6, 1165)), X((157.6, 1450), (168.4, 1450), (157.6, 1439))]
    g.vlak((c-91, 1141.6, c+91, 1462.4), 6, -2.4, HOUT, [box(c-78.8, 1154, c+78.8, 1450)]); g.vlak((c-78.8, 1154, c+78.8, 1450), 5.4, -2.4, HOUT, H_)
    for p in H_:
        if p.area > 80: rand_(g, p, 'r.7-.8 h2.4-2.4' if p.area > 200 else 'h1.6-2', 5.4, 1, HOUT)
    Y = [1141.6, 1189, 1236, 1299, 1356, 1417, 1462.4]; [g.vlak((c-91, a+.35, c+91, b-.35), 2.4, 0, HOUT) for a, b in zip(Y, Y[1:])]; x = [c-91+182*i/6 for i in range(7)]; [g.vlak((a+.3, 1141.6, b-.3, 1462.4), 0, 9, HOUT) for a, b in zip(x, x[1:])]
    N_ = [(236.4, y, 6) for y in (1147.6,)]+[(x, 1147.4, 6) for x in (256, 275.6, 293.4, 319.4)]+[(320.4, y, 6) for y in (1161.6, 1176, 1192, 1209, 1226, 1242, 1261.6, 1280, 1295, 1307, 1324, 1342, 1360, 1379.6, 1398.6, 1416.4, 1432.6)]+[(x, 1455.6, 6) for x in (237.4, 255.6, 274.6, 294.6, 320.6)]
    N_ += [(248.4, y, 5.4) for y in (1156.4, 1167, 1202, 1214.6, 1273.6, 1283, 1301, 1320.4, 1332, 1391, 1401.4, 1438, 1449)]+[(236.6, y, 2.4) for y in (1165, 1175.4, 1185, 1195.6, 1205, 1242, 1281, 1291, 1301.4, 1314, 1324.6, 1360.6, 1396.6, 1408, 1419, 1430.4, 1440)]+[(x, y, 5.4) for x, y in ((236.8, 1384),)]
    N_ += [(x, y, 2.4) for x, y in ((263.4, 1161.6), (294, 1167.6), (282.4, 1178.4), (306.4, 1179.4), (294, 1184.6), (282.4, 1191), (306.6, 1190.4), (294, 1202), (245.6, 1184.8), (256.2, 1184.6), (243, 1229.6), (254.2, 1242.6), (243, 1256), (270, 1209.4), (260.6, 1218.8), (272, 1219.4), (283.2, 1223.6), (274.4, 1231.4), (274, 1253), (283.6, 1262.4), (271, 1265.6), (260.6, 1267.6), (268, 1277.6), (306.4, 1226), (305.6, 1259), (294.4, 1284.8), (282.4, 1294.4), (307, 1294.6), (294.4, 1301.4), (282.4, 1308.4), (307, 1308), (294.4, 1318), (258.6, 1301.4), (268.4, 1325.6), (259.6, 1334), (271, 1336), (284, 1340.6), (275, 1350), (244, 1349.4), (254.6, 1360.6), (243.6, 1371), (274, 1372), (283, 1381), (272, 1382), (261, 1384.6), (269.6, 1394), (306.4, 1344.4), (306.4, 1376), (294.8, 1402.4), (284.4, 1411.6), (308, 1413), (294.8, 1417.6), (284.6, 1425), (307.6, 1425), (294.8, 1435), (248.8, 1419), (259.4, 1419))]
    N_ += [(x, y, 5.4) for x, y in ((286.4, 1158), (300.4, 1156.4), (311, 1167), (276, 1169), (265.4, 1172.4), (254, 1172), (270.6, 1180), (270.6, 1190.6), (253.6, 1196.4), (265, 1196.4), (277, 1201), (311, 1201.6), (288.6, 1213), (300.4, 1213), (252, 1224.6), (294.6, 1224.6), (266.4, 1239), (278.6, 1242), (294.6, 1241.6), (306, 1242), (264, 1249.6), (251.4, 1262.4), (294.4, 1262.4), (289, 1272), (299.6, 1272), (310.4, 1282.4), (274.6, 1286.4), (254, 1289), (265.6, 1289.4), (270.8, 1296.6), (271, 1307.4), (254.2, 1313.4), (266, 1313.4), (276, 1317.6), (312, 1317.4), (288.6, 1329.6), (300.4, 1329.6), (294.6, 1340), (252, 1342), (265.2, 1356), (280, 1360.6), (294.6, 1360.4), (305.6, 1360.4), (265, 1365.4), (252.8, 1377.4), (294.6, 1385), (287.4, 1392), (304, 1394.2), (312, 1401.6), (276.4, 1403), (254, 1406.4), (266, 1406.4), (272, 1413), (272, 1426), (254, 1431.4), (264.6, 1431.4), (276.6, 1434), (313.6, 1434), (288.6, 1446.6), (301.6, 1446.4))]; [spijker(g, x, y, 1.9, u) for x, y, u in N_]
    # de doorsnede, van links (buiten) naar rechts (binnen)
    k = lambda y, s: [(100.4, y), (99.2, y+s*3.4), (97.4, y+s*5), (97, y+s*6.4), (97, y+s*10), (93.6, y+s*10)]
    for a, b in ((1209, 1250.6), (1272, 1309.6), (1349, 1390), (1417.4, None)): v = k(a, 1)+(k(b, -1)[::-1] if b else [(93.6, 1462.6), (100.4, 1462.6)]); g.vlak(v, 0, 16, HOUT)
    g.vlak((93.6, 1190, 100.4, 1462.6), -5, 16, HOUT); Y = [1190, 1209, 1250.6, 1314.6, 1349, 1417.4, 1462.6]; [g.vlak((100.4, a+.3, 107.4, b-.3), 0, 16, HOUT) for a, b in zip(Y, Y[1:])]; r = [(107.8, 1322.6), (110.4, 1322.6), *cirkelboog(114.4, 1322.6, 3.8, 180, 0, stap=20), (118.6, 1322.6), (121.4, 1322.6)]; g.vlak([(107.8, 1190), (121.4, 1190), *r[::-1]], 0, 16, HOUT); g.vlak([*[(x, y+.6) for x, y in r], (121.4, 1462.6), (107.8, 1462.6)], 0, 16, HOUT)
    for y in (1229.6, 1446.4): g.vlak([(94, y-3), (107, y-1.6), (117.6, y), (107, y+1.6), (94, y+3)], 1, 1, STAAL); g.vlak([(94, y-5), *[(94-4*math.cos(t), y+5*math.sin(t)) for t in (math.pi*(i/12-.5) for i in range(1, 12))], (94, y+5)], 2, 1, STAAL)


def fig_8(g):
    # 8: deur met acht diepe panelen en een ring op elke kruising van stijl en regel.
    c = 459.6; g.vlak((c-71.6, 1172.6, c+71.6, 1444), 0, 12, HOUT, P := [box(*sorted((c+s*6, c+s*59))[:1], a, sorted((c+s*6, c+s*59))[1], b) for s in (1, -1) for a, b in ((1184.6, 1238.4), (1249.4, 1302.8), (1313.6, 1367.2), (1378.6, 1432.8))])
    for p in P: inzet(g, p, 0, 'p2.4-1.4 r.6-1 h2.8-3 r1-1 r.8-.6', -7, HOUT, 12)
    for x in (c-65.8, c, c+65.8): [oog_(g, x, y, 5.6, 0) for y in (1178.6, 1243.8, 1308, 1373, 1438)]
    kap_(g, c-71.6, c+71.6, 1446, 'h2-1.6', 2.6, 12, HOUT); g.vlak((c-71.6, 1445.6, c+71.6, 1461.6), 2.6, 12, HOUT)


def fig_9(g):
    # 9: deur met boven een opgelegd paneel in een rand met oren en onder een kruis met een roos.
    c = 639; g.vlak((c-67, 1175.6, c+67, 1458), -1, 12, HOUT, [box(c-49.4, 1193.6, c+49.4, 1330)]); g.lijst([(c+67, 1458), (c+67, 1175.6), (c-67, 1175.6), (c-67, 1458)], 'k3+2.4 r1 r1-1.6 r.4', -1, 0, HOUT); g.vlak((c-67.4, 1458, c+67.4, 1462.4), 3, 12, HOUT); kap_(g, c-67, c+67, 1459, 'k3+1 r.6', 1, 12, HOUT)
    B = box(c-49.4, 1193.6, c+49.4, 1330); g.vlak(B, -5, 12, HOUT); rand_(g, B, 'k1.4+5 r2.4 h2-3 r1-2', -5, 1, HOUT); E = oren(c, 45.6, 1201.6, 1327, 4, 4, 16, 17); rand_(g, E, 'k1.4+2 r1 r1.2-1 r.4', -5, 1, HOUT); K = box(c-29.6, 1218, c+29.6, 1310); g.vlak(krimp(Polygon(E), 3.6).difference(K), -3.8, 2, HOUT); rand_(g, K, 'r1+1 r1.4 r1-1.4 p6.4+3 r.6', -4, 1, HOUT); g.vlak(krimp(K, 10), .6, 6, HOUT); rand_(g, krimp(K, 10), 'k1.4+1 r.8 r.4-.6', .4, 1, HOUT)
    [spijker(g, c+s*36.4, y, 3, -3.8) for s in (1, -1) for y in (1211, 1317.4)]; r = Point(c, 1392).buffer(21.4, quad_segs=14); P = [Polygon(p).difference(r) for p in ([(c-41.6, 1343.6), (c+44, 1343.6), (c, 1387)], [(c-49, 1351), (c-49, 1434), (c-6, 1392.6)], [(c+50, 1351), (c+50, 1434), (c+6, 1392.6)], [(c-41.6, 1441.6), (c+43, 1441.6), (c, 1398)])]
    for p in P: p = max(delen(p), key=lambda d: d.area).simplify(.05); rand_(g, p, 'k1+1.4 r.8 h1.6-1.8 k1.2+1 r.6 r.4-.6', -1, 1, HOUT)
    kring(g, c, 1392, 11.8, 'r.6+.8 k1.8+1.4 r1 r.8-1', -1, HOUT); g.knop(c, 1392, 11.8, 'r11.8+.2', -1, HOUT); bloem(g, c, 1392, 8.6, 8, -.8, HOUT)
    for s in (1, -1): [nop(g, c+s*56, y, 4.6, -1) for y in (1186, 1391.6, 1447)]
    nop(g, c, 1447.4, 4.6, -1); nop(g, c+56, 1337.6, 4.6, -1); g.knop(c-56, 1336, 4.8, 'k1.4+1.8 r3.4', -1, STAAL); steel(g, [(c-56, 1336), (c-49, 1335.4)], 1.4, 1.2, 2, 1, STAAL); bol(g, c-47.4, 1335.2, 2.8, 2.8, hoog=2.6, uit=1.4, mat=STAAL); steel(g, [(c-56, 1340), (c-56, 1343.6)], .9, .9, -1, 1, STAAL); g.knop(c-56, 1346, 2.4, 'k.8+.8 r1.6', -1, STAAL)


def fig_10(g):
    # 10: dubbele glasdeur met stervormige roosters van gietijzer, een omlijsting met oren en een strek van vijf stenen in blokwerk.
    c = 864.4; O = box(c-85.8, 1133, c+85.8, 1467); Y = [1133, 1176, 1219.4, 1260.6, 1306.4, 1350, 1380.6, 1423, 1465]; U = [(c+115, 1380.6), (c+115, 1159), (c+124.4, 1159), (c+124.4, 1104), (c-124.4, 1104), (c-124.4, 1159), (c-115, 1159), (c-115, 1380.6)]
    for s in (1, -1): [g.vlak(box(*sorted((c+s*85.8, c+s*139))[:1], a+.45, sorted((c+s*85.8, c+s*139))[1], b-.45), 0, 18) for a, b in zip(Y, Y[1:])]; g.vlak(box(sorted((c+s*86.2, c+s*138.6))[0], 1134, sorted((c+s*86.2, c+s*138.6))[1], 1464), -.8, 17, MORTEL)
    X = [(c-139, c-139), (c-94.6, c-85.8), (c-35, c-29.6), (c+33, c+28), (c+93, c+85.8), (c+139, c+139)]
    for (a, a1), (b, b1) in zip(X, X[1:]): g.vlak(Polygon([(a+.4, 1088.4), (b-.4, 1088.4), (b1-.4, 1132.6), (a1+.4, 1132.6)]), 0, 18)
    g.vlak((c-138.6, 1089, c+138.6, 1132), -.8, 17, MORTEL); L = 'r1+4.4 k1.4+1.2 r.4 h5-2.4 r1.4-1.2 r4 r1.4-1 r7'; g.lijst(U, L, 0, 0); g.vlak(Polygon([*U, (c-85.8, 1380.6), (c-85.8, 1133), (c+85.8, 1133), (c+85.8, 1380.6)]), .6, 2)
    for s in (1, -1):
        for a, b, u in ((82, 86.4, 3), (86, 95.6, 4), (95.4, 103.6, 5.2), (103.4, 111.8, 6.4)): g.vlak((*sorted((c+s*a, c+s*b))[:1], 1380.6, sorted((c+s*a, c+s*b))[1], 1465), u, 10)
    # de deur: bovenlicht, twee vleugels en de sterren
    V = []; w = 68
    for s in (1, -1): a, b = sorted((c+s*9, c+s*77)); V += [(a, 1140.6, b, 1207), (a, 1214.6, b, 1406), (a, 1414.6, b, 1458.6)]
    g.vlak(O, -7, 12, HOUT, [box(*v) for v in V]); g.vlak((c-85.8, 1209, c+85.8, 1213), -5.6, 2, HOUT); g.vlak((c-1.6, 1213, c+1.6, 1466), -5.4, 2, HOUT)
    for a, y0, b, y1 in V:
        p = box(a, y0, b, y1)
        if y0 > 1400: inzet(g, p, -7, 'k1.4+1 r.8 h2.6-3.2 r.6-.6', -10, HOUT, 12); g.vlak(krimp(p, 8.6), -8.4, 2, HOUT); rand_(g, krimp(p, 5.4), 'p3.2+1.6 r.4', -10, 1, HOUT); continue
        rand_(g, p, 'k1.6+1.2 r.8 h2.4-3 r.6-.8', -7, 1, HOUT); g.vlak(p, -13, 14.4, GLAS); z = krimp(p, 4.6); m = (a+b)/2; rij = [(y0, y1)] if y0 < 1200 else [(y0, 1278.6), (1278.6, 1341.6), (1341.6, y1)]
        for i, (u, v) in enumerate(rij):
            if i: g.vlak((a+4.4, u-3, b-4.4, u+3), -9.6, 12, HOUT); g.vlak((a+4.4, u-1, b-4.4, u+1), -8.6, 2, HOUT)
            u, v = u+(3 if i else 4.6), v-(3 if v < y1 else 4.6); y = (u+v)/2; x0, x1 = a+4.6, b-4.6; ster = unary_union([LineString(l).buffer(1.5, cap_style=2) for l in ([(x0, u), (x1, v)], [(x0, v), (x1, u)], [(m, u-.4), (m, v+.4)], [(x0-.4, y), (x1+.4, y)])]).intersection(box(x0-.4, u-.4, x1+.4, v+.4)).difference(Point(m, y).buffer(4)); g.vlak(ster, -10, 12.6, STAAL, klein=.5); g.knop(m, y, 5.6, 'k1.4+1.4 r1.2 r.8-1.2 r2.2', -10, STAAL, zak=2)
    g.vlak((724, 1465, 1008, 1468.6), 14, 18)


@blad('047L', 'Deuren: veertien deuren, deuromlijstingen en poortjes, met de doorsnede van twee beslagen deuren', (16, 6), 1480)
def _(b, H):
    g = Gevel(b, H)
    for f, d in ((fig_1, 1.6), (fig_2, 1.7), (portaal_11, 1.5), (fig_3, 1.7), (portaal_12, 1.5), (fig_4, 1.6), (fig_5, 1.7), (portaal_13, 1.4), (fig_6, 1.6), (portaal_14, 1.4), (fig_7, 1.5), (fig_8, 1.6), (fig_9, 1.6), (fig_10, 1.6)): dieper(g, d, lambda: f(g))
