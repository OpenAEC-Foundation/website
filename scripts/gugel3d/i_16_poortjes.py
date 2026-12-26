"""Deel I, plaat 45: poortjes uit de Hollandse renaissance."""
from i_15_deuren import *


# ---- Hulpen ----
def schrift(g, tekst, x0, x1, voet, h, uit, hoog=.7, mat=N, klein=.76):
    """Een opschrift in Romeinse kapitalen, passend tussen x0 en x1; kleine letters worden kleine kapitalen."""
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties
    f = FontProperties(family='DejaVu Serif'); x = 0; d = []
    for t in tekst:
        k = klein if t.islower() else 1; t = t.upper()
        if t == ' ': x += .42; continue
        q = Polygon()
        for r in TextPath((0, 0), t, size=100, prop=f).to_polygons(closed_only=True):
            if len(r) > 3: q = q.symmetric_difference(Polygon(r).buffer(0))
        a, _, e, _ = q.bounds; d.append((q, x-a/73*k, k)); x += (e-a)/73*k+.13
    s_ = (x1-x0)/(x-.13); g.samen(lambda: [g.vlak(Polygon([(x0+(o+u/73*k)*s_, voet-v/73*k*h) for u, v in p.exterior.coords], [[(x0+(o+u/73*k)*s_, voet-v/73*k*h) for u, v in r.coords] for r in p.interiors]).simplify(.09), uit+hoog, .4-uit, mat, klein=.05) for q, o, k in d for p in delen(q)])


def ringsteen(cx, cy, r0, r1, a0, a1, voeg=0): return Polygon([*cirkelboog(cx, cy, r1, a0, a1, stap=4), *cirkelboog(cx, cy, r0, a1, a0, stap=4)]).buffer(-voeg, join_style=2)


def wigvak(vak, cx, cy, r, hoeken, voeg, uit, diep=14, g=None):
    """De stenen van een boog die buitenom in een vlak vak past, gesneden langs stralen onder `hoeken`."""
    q = g.vorm(vak).difference(Point(cx, cy).buffer(r, quad_segs=24)); R = 400
    for a, e in zip(hoeken, hoeken[1:]):
        t = Polygon([(cx, cy), *[(cx+R*math.cos(math.radians(u)), cy-R*math.sin(math.radians(u))) for u in (a, (a+e)/2, e)]])
        for d in delen(q.intersection(t).buffer(-voeg/2, join_style=2)): d.area > 3 and g.vlak(d.simplify(.03), uit, diep)


def straalvorm(g, x, y, punten, uit, r0=.7, r1=2.2, mat=N):
    """Een platte schelp: ribben uit het hart (x, y) naar `punten`, naar buiten breder en eerst vlak uitwaaierend."""
    g.samen(lambda: [steel(g, [(x+(p-x)*t, y+(q-y)*t**1.35) for t in (0, .2, .4, .6, .8, 1)], r0, r1, uit, 1.1, mat) for p, q in punten]); bol(g, x, y-1, 2.4, 3, 1, hoog=2.4, uit=uit, mat=mat)


def kralen(g, x, y0, y1, stap, fase, w, uit):
    """Een staand snoer: bollen en gedraaide vaasjes om en om, met holle hoekjes ertussen."""
    n = round((y1-y0)/stap); d = (y1-y0)/n; steel(g, [(x, y0), (x, y1)], 1, 1, uit, 1.2)
    for i in range(n):
        y = y0+d*(i+.5)
        if (i+fase) % 2: bol(g, x, y, w*.24, w*.2, hoog=w*.24, uit=uit); [bol(g, x+s*w*.34, y, w*.12, w*.08, hoog=w*.1, uit=uit) for s in (1, -1)]
        else: [bol(g, x, y+u*w, v*w, .09*w, hoog=.2*w, uit=uit) for u, v in ((-.36, .3), (-.16, .2), (.08, .34), (.3, .22))]
        for s in (1, -1): steel(g, [(x+s*w*.44, y+d*(.5-k)) for k in (.24, .08)]+[(x+s*w*.3, y+d*.5), (x+s*w*.12, y+d*.42)], .7, .5, uit, 1.1)


def standleeuw(g, x, y, h, kant, uit, mat=N):
    """Een klimmende leeuw van opzij: (x, y) is de kop, h de hoogte; hij kijkt naar kant (1 rechts, -1 links)."""
    s = kant; X = lambda u, v: (x+s*u*h, y+v*h); r = .13*h

    def maak():
        steel(g, [X(-.03, .1), X(-.13, .3), X(-.24, .46), X(-.27, .53)], .115*h, .075*h, uit, 1.1, mat)                                     # romp
        for u in (-.02, .05): steel(g, [X(-.04+u, .22+u), X(.12+u, .16+u), X(.27, .02+u*1.6), X(.33, -.01+u*2)], .05*h, .03*h, uit+1+u*20, 1.3, mat)   # voorpoten
        steel(g, [X(-.25, .5), X(-.08, .47), X(-.02, .53), X(-.1, .66), X(-.03, .72)], .06*h, .03*h, uit+1.4, 1.3, mat); steel(g, [X(-.27, .52), X(-.36, .6), X(-.33, .72), X(-.22, .74)], .055*h, .03*h, uit+.6, 1.3, mat)  # achterpoten
        for u, v in ((.34, -.01), (-.01, .725), (-.2, .745)): [bol(g, *X(u+k*.018, v+abs(k)*.008), .016*h, .022*h, hoog=.03*h, uit=uit+1, mat=mat) for k in (-1, 0, 1)]
        steel(g, [X(-.28, .5), X(-.38, .48), X(-.4, .38), X(-.34, .3), X(-.38, .2)], .022*h, .016*h, uit, 1.2, mat); bol(g, *X(-.39, .15), .03*h, .06*h, .04*h, -s*14, hoog=.04*h, uit=uit, mat=mat)       # staart
        bol(g, *X(-.01, .02), r*1.05, r*1.15, r*1.3, hoog=r*.9, uit=uit+1, mat=mat)
        for i in range(16): a = 2*math.pi*i/16; bloemblad(g, *X(-.02+math.cos(a)*r/h*.62, .03+math.sin(a)*r/h*.72), r*.7, r*.42, 90+math.degrees(math.atan2(math.sin(a)*1.2, s*math.cos(a))), r*.4, uit+2.6, .5, mat)
    g.samen(maak); profielkop(g, x+s*r*.4, y, r*1.7, s, uit+5, .35, mat)


TOP = '774.6,835 606,835 B606,829,612,825,617.4,825.4 617.4,818 628.4,818 B628,808,634,798.6,645,798.6 B655,799,659,807,657,812 B655,815,651,813,652,811 B653,806,642,804,640.8,813 B640,821,652,823,662,822.6 B672,822,681,816,680.6,809 B679,806,675,810,675,807 675,804 692,804 B695,790,707,779.6,722,779.6 B738,780,747,792,746.6,803 B746,811,742,816,737,818 774.6,818'


# ---- Poortjes ----
def fig_1(g):
    # 1: poortje van S. Salvators Hof: boogdeur met klinket, opzet met een tekststeen tussen rolwerk en een schelp in het fronton.
    c = 302.4; R = math.hypot(121, 142.5)+3; kap = Polygon([*cirkelboog(c, 324.5, R, 131.6, 48.4, stap=4), (c+122, 183), (c-122, 183)]); g.baksteen((97.6, 128.8, 502, 720), 80, 25.4, [kap, (c-108, 180, c+108, 325), (c-116, 322, c+116, 721)], 0, .9, BAK, 14, rest=.05)
    D = poort(c-85.6, c+85.6, 676, 444.5); A = cirkelboog(c, 444.5, 106.4, 108.6, 153.6, stap=5); Z = [Polygon([(c-101.4, 339.7), (c-33.8, 339.7), *A, (c-101.4, 397.4)])]; Z.append(Polygon([(2*c-x, y) for x, y in Z[0].exterior.coords])); g.vlak((c-116.6, 322, c+116.6, 676), 2, 16, N, [D, *Z]); [inzet(g, q, 2, 'k1.2+.8 r1 h1.4-2 r.3', .6, N, 14) for q in Z]
    g.lijst([(c-85.6, 676), (c-85.6, 444.5), *cirkelboog(c, 444.5, 85.6, 180, 0, stap=4)[1:-1], (c+85.6, 444.5), (c+85.6, 676)], 'k3.2+1.6 r.6 r.4-.6', 2)
    for s in (1, -1): a, b = sorted((c+s*82, c+s*120.4)); g.vlak((a, 443.2, b, 469.4), 5.6, 16); a, b = sorted((c+s*83.4, c+s*117)); kap_(g, a, b, 699.6, 'r23+3.4 p6-2.6 r.4', 2, 16)
    # de deur: brede delen met deklatten, een klinket, een schopplank en de klopper
    d = poort(c-85.4, c+85.4, 699, 444.5); d = g.vorm(d); K = Polygon([(271.6, 652), (271.6, 432), (283, 432), *cirkelboog(329.6, 437.5, 46.6, 173, 7, 22, stap=8)[1:-1], (376, 432), (387.6, 432), (387.6, 652)]).intersection(d); X = [c-86, 237, 271.6, 315.6, 357.6, c+86]
    for a, b in zip(X, X[1:]):
        for q, u in ((K, -8.6), (d.difference(K.buffer(.5, join_style=2)), -9.6)): [g.vlak(p, u, 10, HOUT) for p in delen(q.intersection(box(a+.25, 300, b-.25, 651.6))) if p.area > 2]
    for x in X[1:-1]: [g.vlak(p, -7.6, 1, HOUT, klein=1) for p in delen(d.intersection(box(x-1.6, 300, x+1.6, 652)).difference(LineString([(272, 432), (283, 432), *cirkelboog(329.6, 437.5, 46.6, 173, 7, 22, stap=8), (376, 432), (388, 432)]).buffer(.5)))]
    g.vlak((271.6, 595.4, 315.6, 597.6), -7.8, 1, HOUT); [g.vlak((a, 652, b, 699), -7, 12, HOUT) for a, b in ((c-84.4, 271.3), (271.9, c+84.4))]
    x, y = 368.4, 534; g.samen(lambda: [bloemblad(g, x, y-9, 14, 7, 0, 1.6, -8.6, .7, STAAL), *[bloemblad(g, x+s*3, y-9, 11, 5, s*50, 1.6, -8.6, .7, STAAL) for s in (1, -1)], *[bloemblad(g, x+s*4, y+11, 12, 6, s*d_, 1.6, -8.6, .7, STAAL) for s in (1, -1) for d_ in (72, 118)], bloemblad(g, x, y+14, 15, 8, 180, 1.6, -8.6, .7, STAAL)]); g.vlak(Point(x, y).buffer(12.4), -8, 2, STAAL); kring(g, x, y, 8.4, 'k1.6+3 r.4 k1.6-3', -8, STAAL); bol(g, x, y-11, 3.4, 3, hoog=5, uit=-8, mat=STAAL); [spijker(g, x+s*17, y+e, 1.4, -8.6) for s in (1, -1) for e in (-10, 21)]
    # de sluitsteen en de kroonlijst
    wigsteen(g, (c-14, c+14), (c-11.4, c+11.4), [(7, 327), (6, 363)], 14); q = [(c-10.4, 331), (c+10.4, 331), (c+8, 355), (c-8, 355)]; rand_(g, q, 'r1+.8 r.4-.5', 6.6, 1); g.vlak((c-.8, 336, c+.8, 349), 7.8, 1); [g.vlak((c-2.6, y, c+2.6, y+1), 7.8, 1) for y in (336, 348)]
    kap_(g, c-116.6, c+116.6, 323.4, 'r1+1 k4.6+5 r1+1 r5.4+6 r1+1 r4.4+2.4', 2, 16); kap_(g, c-14, c+14, 328.4, 'r1.4+.8 k3+3 r1+.8', 7, 16)
    # de opzet met de tekststeen, tussen twee vleugelstukken met voluten
    T = box(c-86.4, 204.4, c+86.4, 297.4); g.vlak((c-98.8, 193, c+98.8, 306.4), 2, 16, N, [T]); g.vlak((c-110, 181, c+110, 206), 2, 16, N, [T]); g.vlak((c-117, 295, c+117, 306.4), 2.4, 16, N, [T]); inzet(g, T, 2, 'k1.4+1.2 r1 h2.2-2.4 r.4', .8, N, 14)
    for t, a, b, v, h in (('S.Salvators hoff', 227, 376, 231, 15.6), ('Gesticht en doer bovwe', 227, 375, 246, 11.2), ('By H.Povwels Claeszoon', 227.6, 379.6, 261, 11.2), ('De goede A° 1636.', 252, 351, 275.4, 10.4)): schrift(g, t, a, b, v, h, .8, 1.4, STAAL)

    def zij():
        V = g.vorm('200,205 189,205 190,218 B196,220,190,226,190.6,232 B192,238,198,238,197,244 B195,254,187,260,184.8,272 B183,284,187,293,196,295.4 204,295.4 204,205'); g.vlak(V, 1, 15)
        krul(g, 196.4, 281, 10.4, -1, 180, 1.6, .24, aan='201,240 B198,250,191,258,187.6,268', uit=1); krul(g, 197.2, 228.4, 6, 1, 270, 1.4, .3, aan='202,238 B200,236,199,235,197.2,234.4', uit=1); krul(g, 198, 212, 5, 1, 270, 1.2, .32, aan='203,220 B201,219,200,218,198,217', uit=1); loofblad(g, '195,266 B197,258,201,252,201.6,244', 4, 7, 1.4)
    beide(g, c, zij); kap_(g, c-110, c+110, 195, 'r1+1 z5.4+4.6 r1+.8 h4.6+3.6 r1+1', 2, 16)
    rondkap(g, c-121, c+121, 182, 137.4, 'r1.4+1 h5+3 r1+.8 r4.6', 'r1+.8 z6+5 r1.9+1', 5, .6); g.vlak((c-121, 181, c+121, 183), 5, 16); straalvorm(g, c, 179, [(c+72*math.sin(math.radians(t))*(1 if abs(t) < 80 else 1.02), 180.6-28*math.cos(math.radians(t*.94))) for t in range(-91, 92, 14)], .8, .9, 4.2)
    kap_(g, c-133, c+133, 720, 'r10.2 h3.8+7.6 r1+.6 r6+2.6', 15, 16); g.vlak((85, 720, 528, 723.6), 34, 16)


def fig_2(g):
    # 2: de Munt te Dordrecht: pilasters met kandelabers, een boog met koppen en vlakke stenen, twee koppen in medaillons en een opschrift.
    c = 776; P = (c-164.5, c+164.5); g.vlak((c-184, 256, c+184, 703), 0, 18, N, [poort(c-114.6, c+114.6, 704, 402.6)]); g.vlak((c-184, 126, c+184, 258), 4, 18)
    kap_(g, c-184, c+184, 173, 'r1.6+1 h1+7 r8+1 k3.4+3 r1+.6 h6.4+8.4 r1+.6 r16+12 r1+.8 r8.6+2.6', 4, 18); kap_(g, c-184, c+184, 258.4, 'r5.6 r9+1.6 r1+.8 r8.6+1.4 r1+.8 h2+3 r1.6+1.4', 4, 18)
    schrift(g, 'Dit·is·die·mvinte·des·Rom·Keysers·', c-178, c+182, 195.4, 14.6, 4, 1.6, STAAL, .96); schrift(g, 'EN·GRAEFELICKHEYTS·VÂ·HOLLANDT.', c-179, c+183, 223, 14.6, 4, 1.6, STAAL)
    # de boog: om en om een kop en een vlakke steen met een rand
    g.vlak(Polygon([*cirkelboog(c, 402.6, 144.4, stap=4), *cirkelboog(c, 402.6, 115.4, 0, 180, stap=4)]), 1.4, 17, MORTEL)
    for i in range(-7, 8):
        a = 90-12*i; q = ringsteen(c, 402.6, 114.6, 145.4, a+6, a-6, .45); x, y = c+130*math.cos(math.radians(a)), 402.6-130*math.sin(math.radians(a)); u = 4.4 if i else 6
        if i % 2:
            g.vlak(q, u, 17); rand_(g, krimp(q, 2.4), 'k1.4+1.4 r1.2 r.8-.8 r.4', u, 1); continue
        g.vlak(q, u, 17, N, [krimp(q, 2.6)]); g.vlak(krimp(q, 2.6), u-2, 14); rondom(g, x, y, 12*i, lambda: kop(g, x, y-1, 17 if i else 20, u-1.6, ('krul', 'golf', 'blad')[abs(i)//2 % 3], baard=.7 if i % 4 == 0 else 0, vrouw=int(i % 4 != 0)))
    for s in (1, -1): penning(g, c+s*119, 283.5, 24, 0, lambda: klein_borst(g, c+s*119, 282, 40, -s, .6))
    for s, f in ((-1, 0), (1, 1)):
        # de binnenste stijl met zijn kraalsnoer
        a, b = sorted((c+s*114.6, c+s*145)); m = c+s*130.2; Q = box(m-11.8, 434.6, m+11.8, 699); g.vlak((a, 401, b, 703), 3, 18, N, [Q]); inzet(g, Q, 3, 'k1.2+1 r1 r.8-2 r.4', 1.4, N, 16); kap_(g, a, b, 415, 'r1+.8 k3+2.6 r1+.6 h3.4+2.6 r1+.6 r3+1.2', 3, 18); kap_(g, a, b, 432.8, 'r.6+.8 t2.6+.8 r.6-.8', 3, 18); kring(g, m, 422, 4.8, 'r.8+.8 r.4-.4', 3); bloem(g, m, 422, 4.2, 6, 3); kralen(g, m, 437, 698, 28.6, f, 19, 1.4)
        g.vlak((a-(s < 0)*0, 702, b, 720), 8, 18)

    def pijler():
        x = P[0]; Q = box(x-13.7, 326, x+13.7, 577); g.vlak((x-19, 256, x+19, 700), 7, 18, N, [Q]); inzet(g, Q, 7, 'k1.4+1 r1 r.8-2 r.4', 5.2, N, 16); g.kapiteel('korinthisch', x, 314, 260, 19, 6.4, N, .5); kap_(g, x-19, x+19, 319.4, 'r1+.8 t3.6+1.4 r1-.8', 7, 18)
        # de kandelaber op de schacht: schelp, vazen, een masker, een grote baluster en onderaan weer een vaas
        u = 5.2; steel(g, [(x, 576), (x, 328)], 1.4, 1.1, u, 1.2); waaierblad(g, x, 344, 13, 9, u); bol(g, x, 349, 6, 3, hoog=4, uit=u)
        for y, w in ((358, 11), (385, 11.6), (396, 9), (443, 10), (459, 11.6), (506, 11), (517, 8)): bol(g, x, y, w, 2, hoog=3.6, uit=u); [bol(g, x+s*w, y, 1.8, 1.8, hoog=2, uit=u) for s in (1, -1)]
        for y0, y1, w, k in ((362, 383, 8.4, 8), (400, 412, 7, 6)): acanthus(g, x, y0, y1, w*2, u, 4, omlaag=1); [krul(g, x+s*w*1.05, y0+4, 3, s, 90 if s > 0 else 90, 1.1, .3, aan=[(x+s*w*.3, y1), (x+s*w*.9, y1-4), (x+s*w*.9, y0+6), (x+s*w*1.0, y0+1)], uit=u) for s in (1, -1)]
        masker_(g, x, 428, 18, u, .6, 0, 'blad'); bol(g, x, 484, 8.6, 21, 9, hoog=7, uit=u, punt=-1); [steel(g, [(x+s*3, 463), (x+s*7, 476), (x+s*11, 488), (x+s*8, 494)], 1.2, .9, u, 1.2) for s in (1, -1)]; [bloemblad(g, x+s*3, 494, 11, 6, s*(180-34), None, u+1, .6) for s in (1, 0, -1)]
        masker_(g, x, 538, 17, u, 1, 0, 'krul', 1); [krul(g, x+s*9, 556, 3.6, -s, 0 if s > 0 else 180, 1.2, .3, aan=[(x+s*2, 572), (x+s*10, 568), (x+s*12.6, 560)], uit=u) for s in (1, -1)]; bol(g, x, 573, 10.6, 2, hoog=3, uit=u); bol(g, x, 563, 4, 8, 4, hoog=4, uit=u)
        # basement en voetstuk
        kap_(g, x-19, x+19, 597.6, 'r1+8 t5+2 r1-2.4 h3+-3 r1-.6 t3+1 r1-1.6 r1.6-.6'.replace('+-', '-'), 7, 18); kap_(g, x-27, x+27, 619.4, 'r1+.8 k3+2.6 r1+.8 r8.6+4.6 r1-1 h4.4-3.6 r3-1', 7, 18)
        Q = box(x-22.6, 621.6, x+22.6, 696.6); g.vlak((x-27, 598, x+27, 703), 7, 18, N, [Q]); inzet(g, Q, 7, 'k1.4+1 r1 r1-2.2 r.4', 5, N, 16); u = 5; y = 653; n_ = len(g.b.d)
        rand_(g, [(x-9, y-17), (x+9, y-17), (x+11, y-10), (x+8, y+6), (x, y+13), (x-8, y+6), (x-11, y-10)], 'r1.4+1.6 r.6-.8', u, 1); kop(g, x, y-4, 13, u+.6, 'golf'); bol(g, x, 628, 6, 3, hoog=4, uit=u)
        for s in (1, -1): krul(g, x+s*13, 630, 4, s, 180 if s > 0 else 0, 1.2, .3, aan=[(x+s*4, 634), (x+s*8.4, 633)], uit=u); krul(g, x+s*15.6, 652, 4, s, 90, 1.2, .3, aan=[(x+s*9, 640), (x+s*12, 646)], uit=u); krul(g, x+s*10.6, 688, 4.4, s, 270, 1.2, .3, aan=[(x+s*1, 671), (x+s*4, 684), (x+s*7, 691)], uit=u); loofblad(g, [(x+s*3, 676), (x+s*10, 676), (x+s*17, 671)], 4, 9, u); [bol(g, x+s*18, z, 1.7, 1.7, hoog=1.6, uit=u) for z in (628, 639, 664, 681)]
        steel(g, [(x-12, 669), (x+12, 669)], 1.4, 1.4, u, 1.2); dieper_vanaf(g, n_, 1.9, 5); g.vlak((x-32, 702, x+32, 720), 12, 18)
    beide(g, c, pijler); g.vlak((552, 719.6, 1000, 723.4), 26, 18)


def poort_5(g):
    # 5: klein boogpoortje op voetstukken, fronton met een schelp en een fries met stenen, ringen en een kop.
    c = 775.3; g.vlak((c-68.6, 437, c+68.6, 655), 0, 14, N, [poort(c-40.5, c+40.5, 656, 538)]); A = 'k2.4+1 r1 r3.6+1 r.8+.8 r4-.4 r.8+.8 k1.4+1 r1.4 r.4-.6'; g.lijst(cirkelboog(c, 538, 40.5, stap=5), A, 0)
    for s in (1, -1):
        a, b = sorted((c+s*52.2, c+s*67.8)); m = (a+b)/2; g.vlak((a, 470, b, 598), 3.4, 14); kap_(g, a, b, 486, 'r2+.8 r1-.4 r3+1 r1-.4 k2.4+1.6 r2+.8 r4+.4', 3.4, 14); kap_(g, a, b, 604.4, 'r1+3 t3.4+1.4 r1-1.6 r2+.6 r1.4-1.4', 3.4, 14)
        a, b = sorted((c+s*43.6, c+s*75.4)); m = (a+b)/2; cel = [box(*sorted((m+e*.7, m+e*11.6))[:1], y0, sorted((m+e*.7, m+e*11.6))[1], y1).difference(g.vorm(cirkelboog(m, 633, 6.6, 0, 360, 9, stap=15)[:-1])) for e in (1, -1) for y0, y1 in ((614.6, 632.4), (633.6, 650.4))]; cel = [max(delen(q.buffer(-1.6).buffer(1.6)), key=lambda d: d.area).simplify(.05) for q in cel]
        g.vlak((a, 603, b, 656), 5, 14, N, [box(a+3, 613.4, b-3, 651.4)]); g.vlak((a+3, 613.4, b-3, 651.4), 3.4, 12); [rand_(g, q, 'k1.2+1.4 r.6 r.4-.8', 3.4, 1) for q in cel]; rand_(g, cirkelboog(m, 633, 5, 0, 360, 7.4, stap=15)[:-1], 'k1.2+1.6 r.6 r.4-.8', 3.4, 1); kap_(g, a, b, 612.6, 'r1+.8 h2+1.4 r1+.6 r4.4+1.2 r1-.8', 5, 14); kap_(g, a, b, 658.4, 'r3+2.6 h3-1.8 r1-.4', 5, 14)
        # de aanzet van de boog en de hangende schildjes
        a, b = sorted((c+s*40.4, c+s*52.2)); kap_(g, a, b, 546, 'r2.4+.8 r1-.4 r2+1 h2.4+2.4 r1+.6 r2.6+1.4', 1, 14); x = c+s*30.3; rand_(g, [(x-12, 472.4), (x+12, 472.4), (x+13, 476), (x+9, 481), (x+6, 483.4), (x-6, 483.4), (x-9, 481), (x-13, 476)], 'k1.4+1.6 r.6 r1-.8 r.4', 0, 1); g.vlak((x-6, 474.6, x+6, 479.6), 1.8, 1)
        piramide(g, box(c+s*62-6, 445, c+s*62+6, 456.4), 3.4, 3); [kring(g, c+s*k, 450.4, 2.9, 'k1.6+1.3 r.4-.5', 3.4) for k in (45.6, 15.4)]; rand_(g, (c+s*30.6-9.4, 446, c+s*30.6+9.4, 455), 'k1.4+1.4 r.6 r.6-.8', 3.4, 1)
    g.vlak((c-9.6, 470, c+9.6, 486), 1, 14); kap_(g, c-9.6, c+9.6, 486, 'r2+.8 r1-.4 r3+1 r1-.4 k2.4+1.6 r2+.8 r4+.4', 0, 14); wigsteen(g, (c-5, c+5), (c-3.8, c+3.8), [(5, 485.6), (4.4, 501)], 4); kop(g, c, 493, 10, 4.4, 'krul')
    g.vlak((c-68.6, 437, c+68.6, 471.4), 3.4, 14); kap_(g, c-68.6, c+68.6, 471, 'r3.4+.8 r.8-.4 k2+1.4 r1-.4 r3+1.4 r1.6+1', 3.4, 14); kop(g, c, 450, 10, 3.8, 'krul'); kap_(g, c-68.6, c+68.6, 443, 'r1.4+1.2 k2.6+2.6 r1.6+1.4', 3.4, 14)
    g.geveltop(c-74.6, c+74.6, 437.8, 406, 'r1.2+.8 h3.4+2 r1+.6 r2.4', 'r.8+.6 k2+2.8 r1.2+.8', 5.8, 3.4, diep=14); straalvorm(g, c, 436.4, [(c+l*math.sin(math.radians(t)), 436.4-l*math.cos(math.radians(t))) for t in range(-78, 79, 13) for l in (17/(math.cos(math.radians(abs(t)))+.36*math.sin(math.radians(abs(t)))),)], 3.6, .5, 1.5)
    g.vlak((c-43.6, 652.4, c+43.6, 658.6), 4, 14); g.vlak((680, 658.4, 868, 661), 16, 14)


def fig_3(g):
    # 3: poort met zuilen op voetstukken, een boog met koppen, en in de opzet een wapen in rolwerk tussen liggende voluten.
    c = 303.8; K = 147.6; g.baksteen((79, 772, 527.6, 1247.6), 57, 26, [(c-180, 922, c+180, 1249)], 0, 1, BAK, 14, rest=.05); g.vlak((79, 768.6, 527.6, 772.4), 5, 16); g.vlak((79, 781.4, 527.6, 784), 2.4, 1)
    g.vlak((c-181, 948, c+181, 1382), 2, 18, N, [poort(c-84, c+84, 1356, 1101)]); k = 'r1.4+1 r8+2 r1+1 k5.6+5 r1+1 h7+8 r2.6+3'; L = 'r6+1 r1+.8 r5.4+1 r1+1 k3+3 r1.8+1.6'; kap_(g, c-181, c+181, 950, k, 2, 18); kap_(g, c-181, c+181, 987.4, L, 2, 18)
    # boog met een band vol lobben en vijf koppen
    g.lijst(cirkelboog(c, 1101, 84, stap=4), 'k2+1 r1.4 r1+.6 r4.4 r.8+.8 r.8-2.4 r17.2 r.8+2.6 r2.4+.6 r.8-.6', 2); r = 102.4; B = lambda t, q=r: (c+q*math.cos(math.radians(t)), 1101-q*math.sin(math.radians(t)))
    for t in (90, 45, 135): x, y = B(t); m = 20 if t == 90 else 18; masker_(g, x, y-1, m, 3 if t != 90 else 5, .5, 0, 'blad' if t != 90 else 'krul', int(t == 90)); [krul(g, *B(t+s*8.4, r+1), 4, s, 90-t, 1.1, .34, uit=3) for s in (1, -1)]
    n_ = len(g.b.d)
    for t0 in (0, 45, 90, 135): g.samen(lambda: [(bloemblad(g, *B(t0+45*(i+.5)/6+(3 if t0 < 90 else 3)*0, 94.6), 14, 8, 90-(t0+45*(i+.5)/6)+(24 if t0 < 90 else -24), 2.2, 2.2, .5), bol(g, *B(t0+45*(i+1)/6-.4, 107), 1.7, 1.7, hoog=1.8, uit=2.2)) for i in range(6) if (t0+45*(i+.5)/6) > 1 and abs((t0+45*(i+.5)/6-45) % 45-0) > 5.4 and abs((t0+45*(i+.5)/6) % 45-45) > 5.4])
    dieper_vanaf(g, n_, 1.7, 2)

    def half():
        x = c-K; u = 20; ion_ = 36                                                               # zuil, ressaut en voetstuk
        for y, l in ((950, k), (987.4, L)): kap_(g, x-19.6, x+19.6, y, l, ion_, 1)
        g.vlak((x-19.6, 948, x+19.6, 988), ion_, 1); kop(g, x, 959.4, 14, ion_, 'golf', baard=1, vrouw=0)
        g.kapiteel('romeins', x, 1024, 988, 15, u); g.draai(x, 1030, 15.2, 'r1.4+.6 t4+2.2 r1-1.6', u); g.schacht(x, 1163, 1029, 17.4, 15, u, 20); g.draai(x, 1174, 18.4, 'r1+1.4 t4.6+3 r1-3 r1.4 t3+1.4 r1-1.6', u); g.draai(x, 1244, 18.4, 'r71', u)
        for a in (-72, 0, 72):
            def lap(q):
                kop(q, 0, 1216, 15, 18.6, 'blad', baard=1, vrouw=0); [krul(q, s*7.6, 1184, 5, s, 180 if s > 0 else 0, 1.4, .3, aan=[(0, 1200), (s*2.4, 1192)], uit=18.4) for s in (1, -1)]; [krul(q, s*8.4, 1231, 4, -s, 0 if s > 0 else 180, 1.2, .3, aan=[(s*9, 1202), (s*13, 1212), (s*13, 1224)], uit=18.4) for s in (1, -1)]; palmet(q, 0, 1201, 9, 12, 5, 18.6)
            draai_om(g.b, g.H, x, -u, a, lap)
        g.draai(x, 1257, 19, 't5+3.6 r1-2 s2.4-1 r1+.6 t3.6+1.2 r1-1', u); g.vlak((x-26.4, 1256.6, x+26.4, 1360), 46, 1); kap_(g, x-26.4, x+26.4, 1277, 'r2+1 h2.6+2.4 r1+.8 r6+3 r1-1 k4-3 r3-1.6', 46, 1); kap_(g, x-26.4, x+26.4, 1288, 'r1+.6 t3+1.2 r1-1', 46, 1)
        for s in (1, -1): X = lambda d: x+s*d; g.vlak([(X(26), 1290), (X(27.6), 1294), (X(28.6), 1303), (X(32.4), 1314), (X(32.6), 1325), (X(29.4), 1338), (X(28.4), 1349), (X(26), 1356)], 42, 1)
        Q = box(x-21.4, 1293, x+21.4, 1352); rand_(g, Q, 'k1.2+1.4 r.6 r.6-1', 46, 1); y = 1317; kop(g, x, y, 33, 46.4, 'blad', baard=.62, vrouw=0); [loofblad(g, [(x+s*5, 1306), (x+s*11, 1300), (x+s*18, 1296)], 4, 9, 47) for s in (1, -1)]; [loofblad(g, [(x+s*4, 1341), (x+s*11, 1347), (x+s*18, 1343)], 4, 9, 47) for s in (1, -1)]; kap_(g, x-26.4, x+26.4, 1381.6, 'r9+9.4 r1-1 r7-1 r1-1 h4.6-4 r1.4-1', 46, 1)
        # de stijl van de boog met zijn hanger
        a, b = c-114, c-84; g.vlak((a, 1099, b, 1356), 4.4, 18); m = c-101.8; g.lijst([(c-88.6, 1342), (c-88.6, 1123)], 'k1.6+1.2 r1 r.4-.6', 4.4, 0); kap_(g, a, b, 1109.6, 'r2+.8 r1+.6 k2.6+2.4 r1+.6 r3+1.2', 4.4, 18); kap_(g, a, b, 1122.6, 'r1+.6 t2.6+1.2 r1-.8', 4.4, 18); kap_(g, a, b, 1356, 'r13.4+1.4', 4.4, 18)
        strik(g, m, 1131.6, 19, 6, 1.6, 4.4); kop(g, m, 1145, 12, 4.4, 'golf'); [krul(g, m+s*8.6, 1143, 3.4, -s, 0 if s > 0 else 180, 1.1, .34, aan=[(m+s*4, 1155), (m+s*10, 1152), (m+s*12, 1147)], uit=4.4) for s in (1, -1)]; [bol(g, m, y_, w, h_, hoog=4.4, uit=4.4) for y_, w, h_ in ((1155, 8, 1.6), (1163, 6, 6), (1171, 6.6, 1.6), (1175, 3, 2.4))]; bol(g, m, 1188, 3.6, 10, 21, hoog=3.6, uit=4.4, punt=1)
        # rolwerk in de boogzwik
        n_ = len(g.b.d); G = lambda p, a_, b_=None: steel(g, p, a_, b_ or a_, 2, 1.2); G('193,990 B200,1002,193,1016,193,1036 B193,1046,199,1050,197,1053', 2, 1.4); krul(g, 201.4, 995, 5, -1, 180, 1.2, .3, uit=2); G('206,993 B218,987,230,990,241,990', 1.6, 1.4); krul(g, 243, 994.6, 5, 1, 90, 1.3, .3, uit=2); G('196,1010 B206,1003,214,1014,223,1008 B232,1000,228,994,236,1001', 1.8, 1.2); krul(g, 206, 1014, 4.6, 1, 90, 1.2, .3, uit=2); G('197,1040 B204,1032,201,1022,206,1019', 1.6, 1.2); bloemblad(g, 214, 1002, 13, 6, 60, None, 2, .6); bloemblad(g, 199, 1024, 12, 5.4, 190, None, 2, .6)
        dieper_vanaf(g, n_, 1.8, 2)
        # de rank in het fries
        dieper(g, 2, lambda: rankwerk(g, c-76, c-7, 951.4, 968, 3, 2, begin=1), 2)
        # de liggende voluut op de hoek van de opzet
        X0 = c-156.4; Y0 = 909; g.vlak(Point(X0, 901).buffer(22.4, quad_segs=12), 30, 1); V = g.vorm('134,890 B150,884,162,874,164,866 B166,860,176,858,182,864 B188,872,178,880,177,890 B176,900,176,908,184,912 193,914 193,924 147,924 150,900'); g.vlak(V.difference(Point(X0, 901).buffer(22.2, quad_segs=12)), 26, 1)
        kring(g, X0, 901, 20.6, 'r1.6+1.4 r.4-.8', 30); krul(g, X0, 903, 15, 1, 150, 1.4, .2, uit=30); steel(g, '137,886 B133,892,139,902,146,905', 3, 1.6, 31, 1.2); bol(g, 137.6, 885, 5.4, 4, hoog=4, uit=30)
        for d in (0, 4.4, 8.6): steel(g, [(146+d*.5, 890+d*.5), (160+d*.8, 880+d*.6), (168+d*.7, 870+d*.7), (173+d*.4, 865+d*.8)], 1.3, 1.1, 26, 1.1)
        krul(g, 174, 867, 5.6, 1, 180, 1.1, .4, uit=26)
        # het rolwerk naast het wapen
        x = c-74.2; [bol(g, x, 849+3.9*i, 3.6-.06*i, 2, hoog=3, uit=2) for i in range(10)]; [bol(g, x, 809+3.7*i, 3.2, 1.9, hoog=2.8, uit=2) for i in range(7)]; bol(g, x, 838, 9.8, 4.6, hoog=4, uit=2); g.draai(x, 807, 3.4, 't2.4+2.4 r.6-1 t2.4+1 r1-3.6', 4); bol(g, x, 796, 4.4, 4.6, hoog=4.4, uit=4); g.draai(x, 791, 4.6, 'r1+.8 h9-3.4 p7-1.6 r.4-.2', 4)
        g.vlak('204,845 214,845 214,861 204,861', 3, 1); [bol(g, 207.4, y_, 7, 3.2, hoog=4.6, uit=3) for y_ in (844, 850, 856, 862)]; g.vlak((213, 845, 252, 860.4), 2.6, 1, N, [box(222, 847.6, 226, 858)]); bol(g, 248, 853, 6.6, 6.6, hoog=5.4, uit=4)
        G('231,828 B238,836,246,832,250,826', 2.4, 2); [bol(g, 251+i*3.1, 823-i*4.4, 3.8, 2.6, draai=-50, hoog=3.6, uit=3.4) for i in range(5)]; krul(g, 284, 793, 5.6, 1, 270, 1.4, .34, aan='266,806 B272,799,278,798,284,798.6', uit=3)
        krul(g, 212, 903, 18, -1, 30, 1.7, .2, aan='250,892 B243,896,236,892,232,889 B230,888,229,892,227.6,894', uit=3); bol(g, 212, 881.6, 5.4, 3.4, hoog=4, uit=3); steel(g, '242,888 B232,876,206,872,196,892', 2.6, 2.2, 3, 1.2); steel(g, '231,868 B236,884,246,890,256,892', 2.2, 2.6, 3, 1.2); bol(g, 256, 891, 5, 3.6, draai=30, hoog=4.6, uit=4); steel(g, '270,902 B262,900,256,896,250,892', 2, 2.4, 3, 1.2); bol(g, 273, 904, 4.4, 6, draai=40, hoog=4.6, uit=4)
        g.lijst('193,916.4 180,912 B172,908,176,904,172,898', 'r1.4+1.4 r.4-.6', 1, 0); g.vlak('238,901 278,901 283,911 280,916.4 236,916.4 B229,913,238,905,236,901', 3.4, 1)
    beide(g, c, half); g.vlak((c-110, 916, c+110, 924), 3, 1)
    # het wapen: twee schilden, een helm met pluimen en dekkleden, in een ovale lijst
    y = 854.4; g.vlak(cirkelboog(c, y, 54, 0, 360, 54.6, stap=6)[:-1], 2.4, 1); kring(g, c, y, 48.6, 'k1.6+1.8 r1.4 k1.6-.6 r.8-.8', 2.4); g.vlak([(c-30, 806), (c-22, 798), (c+22, 798), (c+30, 806), (c+20, 812), (c-20, 812)], 2.4, 1); kop(g, c, 791, 11, 4, 'golf'); [steel(g, [(c+s*9, 797), (c+s*17, 785), (c+s*24, 785), (c+s*26, 791)], 2, 1.6, 3, 1.2) for s in (1, -1)]
    S = lambda x0, w, y0, h: [(x0, y0), (x0+w, y0), (x0+w, y0+h*.56), *[(x0+w/2+w/2*math.cos(a), y0+h*.56+h*.44*math.sin(a)**.8) for a in (math.pi*i/10 for i in range(1, 10))], (x0, y0+h*.56)]; u = 3
    for x0, w, y0, h in ((c-23, 20, 864, 34), (c+1, 28, 861, 39)): q = S(x0, w, y0, h); g.vlak(q, u+6, 1); rand_(g, q, 'k1.2+1.2 r.6 r.4-.6', u+6, 1)
    g.vlak(Polygon(S(c+1, 28, 861, 39)).intersection(box(0, 880, 999, 999)).buffer(-1.8), u+6.8, 1); [bol(g, c-13+d, 874+e, 2.6, 5, draai=d*6, hoog=2.4, uit=u+6) for d, e in ((-4, 0), (4, 0), (0, 10), (-3, 17), (3, 17))]
    bol(g, c, 842, 9, 10, 11, hoog=9, uit=u); [steel(g, [(c-6, 838+i*3.4), (c, 839.6+i*3.4), (c+6, 838+i*3.4)], .8, .8, u+7.4-i*.6, 1.2) for i in range(4)]; bol(g, c, 829.6, 10, 2.6, hoog=5, uit=u); [bloemblad(g, c+d*.14, 828, 25-abs(d)*.1, 8.4, d, 4, u+1, .3) for d in (-52, 52, -26, 26, 0)]
    def kleed():
        for w, n, br in (([(c-6, 833), (c-15, 825), (c-26, 822), (c-36, 829), (c-34, 838)], 6, 15), ([(c-8, 839), (c-20, 839), (c-33, 844), (c-42, 854), (c-39, 862)], 6, 15), ([(c-9, 846), (c-23, 851), (c-33, 864), (c-35, 878), (c-28, 888)], 7, 15), ([(c-24, 862), (c-27, 878), (c-22, 893), (c-12, 901)], 5, 11)): loofblad(g, w, n, br, u, 0, N, 3.2, 1, .5)
    beide(g, c, kleed); palmet(g, c, 906, 12, 9, 5, u+1); g.vlak((c-5.4, 909, c+5.4, 918), 4, 1); [steel(g, [(c+d, 910), (c+d*1.3, 920)], 1.5, 1.1, 4, 1.2) for d in (-3.6, 0, 3.6)]
    # de kroon
    g.vlak((c-10.4, 772, c+10.4, 786), 3, 1); g.draai(c, 774, 10, 'r1+1.4 t3+2 r1-1.6 r1.4 t3.4+1.2 r1-1.6 h13+3.4 r1-5 k4.4-8 r.4-.6', 4); [steel(g, [(c+d*9.4, 762), (c+d*13, 754), (c+d*11.6, 748), (c+d*4, 746)], 1.3, 1, 4+13*math.sqrt(max(0, 1-d*d))-2, 1.1) for d in (-.96, -.6, 0, .6, .96)]; g.draai(c, 748, 1.8, 'r3 p10-1.2 r.6-.4', 4)
    # de treden
    g.vlak((c-110, 1354, c+110, 1382), 18, 18); kap_(g, c-120, c+120, 1361, 'r1+1 t3+1.6 r1-.6', 18, 1, links=0, rechts=0); kap_(g, c-190, c+190, 1407.4, 'r20.6 h1.4+2 r1+.6 t3.4+2', 58, 18); kap_(g, c-203, c+203, 1433.4, 'r20.6 h1.4+2 r1+.6 t3.4+2', 72, 18); g.vlak((77, 1433, 530, 1436.6), 90, 18); g.vlak((222, 1331.4, 385, 1334.6), 4, 16)


def poort_6(g):
    # 6: smal poortje in baksteen: een boogdeur in een nis, blokken om de boog en een rond fronton met een engelenkop.
    c = 304.4; g.baksteen((234, 1094, 376, 1331.4), 67, 12.8, [Polygon([*cirkelboog(c, 1177, 74, 138, 42, stap=6), (c+49, 1131), (c+48, 1331.6), (c-48, 1331.6), (c-49, 1131)])], 0, .6, BAK, 12, rest=.05)
    rondkap(g, c-59, c+59, 1131.6, 1105, 'r1.2+.8 h3+2 r.8+.6 r1.6', 'r.8+.6 k2.2+2.4 r1+.6', 3.4, 1.4); kop(g, c, 1120.4, 9, 1.8, 'krul'); [vleugel(g, c+s*4, 1121, 23, 11, s, 1.4, 6, rijen=2) for s in (1, -1)]
    kap_(g, c-51.4, c+51.4, 1137, 'r1+.8 k2.6+2 r2+1', 3, 12); g.vlak((c-50.4, 1131, c+50.4, 1151), 2, 12); [g.vlak(Polygon([(c+s*13.4, 1137.4), (c+s*52, 1137.4), (c+s*49, 1149.8), (c+s*6.8, 1149.8)]), 3.4, 1) for s in (1, -1)]; g.vlak([(c-12.6, 1137), (c+12.6, 1137), (c+6, 1150), (c-6, 1150)], 5, 1); kap_(g, c-47, c+47, 1159, 'r2.4+.6 r.6-.3 r2+.6 r.6-.3 k2+1.2 r1.6+.6', 2, 12)
    D = poort(c-32.4, c+32.4, 1298, 1205); O = poort(c-15, c+15, 1293, 1205); g.vlak((c-48.4, 1150, c+48.4, 1320), 0, 12, N, [D]); g.vlak(D, -5, 12, N, [O]); wigvak((c-47, 1159.4, c+47, 1203), c, 1205, 32.4, [178, 161, 141, 122.6, 98, 82, 57.4, 39, 19, 2], 1.8, 1.8, 1, g); bol(g, c, 1164, 3.6, 4.6, 8, hoog=4.6, uit=1.8, punt=-1); bol(g, c, 1160.6, 4, 2, hoog=4.4, uit=1.8)
    g.lijst([(c-15, 1293), (c-15, 1205), *cirkelboog(c, 1205, 15, stap=6)[1:-1], (c+15, 1205), (c+15, 1293)], 'h1.6+1.4 r3.4 k1.2+.8 r.4-.4', -5); x = [c-15+30*i/4 for i in range(5)]; ruit_v = Polygon([(c, 1221), (c+4.6, 1226), (c, 1231), (c-4.6, 1226)]); [g.vlak(p, -9, 12, HOUT) for a, b in zip(x, x[1:]) for p in delen(g.vorm(O).intersection(box(a+.15, 1100, b-.15, 1293)).difference(ruit_v)) if p.area > 2]; g.vlak(ruit_v.buffer(.4), -11, 12, ZWART); kap_(g, c-15, c+15, 1297.4, 'r2.4+1.4 r2-.6', -5, 12)
    g.vlak((c-33, 1297, c+33, 1320), -1, 12); g.vlak((c+27, 1247, c+29.4, 1254), -3.4, 5, STAAL); bol(g, c+28.2, 1255, 1.8, 1.8, hoog=2, uit=-4, mat=STAAL)
    for s in (1, -1):
        a, b = sorted((c+s*33.4, c+s*48.4)); m = (a+b)/2; g.vlak((a, 1200, b, 1304), 2.4, 12); kap_(g, a, b, 1219.6, 'r1+.6 k2+1.2 r1.4+.6 r1.4-1 r3 r1+.6 k3+2 r3.4+1', 2.4, 12); bloemblad(g, m, 1219.6, 13, 8, 180, 3, 2.4, .8); [bloemblad(g, m+e*3.4, 1219.8, 8, 4.4, 180-e*22, 2.4, 2.4, .7) for e in (1, -1)]
        kap_(g, a, b, 1307, 'r1.4+2 r2.4-.6 r1.4-.8', 2.4, 12); bol(g, m, 1297.6, 5, 7, 5, hoog=4.6, uit=2.4, punt=-1); g.vlak((a-.6, 1306.4, b+.6, 1320), 4, 12); rand_(g, (a+1.6, 1309, b-1.6, 1317), 'r.8+.7 r.4-.4', 4, 1)
    kap_(g, c-52, c+52, 1331.6, 'r7.8 h1+1.6 r3.4+1.4', 9, 12)


def fig_4(g):
    # 4: poort uit 1670: leeuwen houden een wapen met sleutels, gegroefde Ionische pilasters met diamantblokken en een gebroken top met een bol.
    c = 774.6; B = (c-110.4, c+110.4); F = box(c-117.6, 879.6, c+117.6, 980.4); g.vlak(unary_union([box(c-142.6, 853, c+142.6, 990), box(c-152, 968, c+152, 990), box(c-157.8, 985, c+157.8, 1012)]), 2, 18, N, [F]); g.vlak(F, -1.6, 14)
    g.lijst([(c+126.8, 968), (c+126.8, 871), (c-126.8, 871), (c-126.8, 968)], 'k2+1.8 r2.4 r1-.8 r2.6 h1.2-3', 2, 0); g.vlak((c-142.6, 981, c+142.6, 985), 3.4, 1)
    kap_(g, c-142.6, c+142.6, 860.4, 'r2.4+6 r2+2 h2.6+4 r8.4+13.4 r1.4+2 t8.4+7.4', 2, 18)
    # het reliëf: engelenkop, schild met twee sleutels, twee leeuwen en een tafeltje met het jaartal
    u = -1.6; kop(g, c, 869.4, 14, 5, 'krul'); [vleugel(g, c+s*6, 873, 41, 15, s, 3.6, 24, rijen=3) for s in (1, -1)]; q = g.vorm('774.6,938.6 B757,929,744.8,915,744.8,901.4 B744.8,889,757,882.6,774.6,882.6 B792.2,882.6,804.4,889,804.4,901.4 B804.4,915,792.2,929,774.6,938.6'); g.vlak(q, u+3, 6); rand_(g, q, 'k2.6+2.4 r2.4 h1.6-1.4 r1-.6', u+3, 1)
    for s in (1, -1):
        steel(g, [(c+s*10.4, 899.4), (c-s*10.4, 921)], 1.3, 1.3, u+3.4+(s > 0)*1.2, 1.4); [bol(g, c+s*(12+a), 897.6-b, 2.1, 2.1, hoog=2.4, uit=u+3) for a, b in ((0, 2.4), (2.6, -.4), (-1.6, -1.4))]; g.vlak([(c-s*8, 921.6), (c-s*14.4, 915), (c-s*17, 918), (c-s*10.6, 924.6)], u+6, 1)
        L = lambda *p: vloei([(c+s*a, y) for a, y in p], 4); kr = 180 if s > 0 else 0
        krul(g, c+s*36.4, 946.6, 10, s, kr, 1.7, .24, aan=L((15, 940), (20.4, 944.4), (24.4, 950), (26.4, 946.6)), uit=u); krul(g, c+s*14, 940.6, 3.6, s, kr, 1.4, .34, aan=L((3, 943), (7, 944.6), (10.4, 940.6)), uit=u+.6); krul(g, c+s*8.4, 948.6, 2.4, -s, 90, 1.2, .4, aan=L((2, 945.6), (8.4, 946.2)), uit=u+.6)
        steel(g, L((43, 886), (42.6, 899), (41.4, 911), (38.4, 920.4), (34.4, 924.2)), 2.3, .8, u, 1.2); steel(g, L((39.4, 918.6), (36, 918.4), (32.6, 916.6), (28.4, 918.4)), 1.2, 1.4, u, 1.2); steel(g, L((38, 881.6), (31, 882.4), (27, 888), (29.8, 893.4), (36, 894.4), (41, 894)), 1.4, 1.2, u, 1.2); g.vlak((*sorted((c+s*39.4, c+s*46.6))[:1], 884.6, sorted((c+s*39.4, c+s*46.6))[1], 892), u+3.4, -u)
        krul(g, c+s*44.8, 964, 9.8, -s, 270, 1.7, .24, aan=L((27, 952), (27.4, 963), (31.6, 971.6), (38, 975), (44.8, 973.8)), uit=u); krul(g, c+s*66.6, 973, 7.4, s, kr, 1.4, .26, aan=L((54.6, 969), (56.6, 974.6), (59.2, 973)), uit=u); steel(g, L((56, 973.4), (47.6, 979), (37, 980), (26, 976.8), (15.4, 978.6), (6, 980.4), (0, 980.4)), 1.5, 1.5, u, 1.2); krul(g, c+s*8.4, 974.6, 2.4, s, 270, 1.2, .4, aan=L((2, 977.6), (8.4, 977)), uit=u)
        standleeuw(g, c+s*74, 893, 98, -s, u)
    bol(g, c, 943.4, 3, 3.4, hoog=3.4, uit=u+1); bol(g, c, 949.4, 2, 2.6, hoog=2.6, uit=u+1); g.vlak((c-25, 953.4, c+25, 971.4), 3, 6); rand_(g, (c-25, 953.4, c+25, 971.4), 'k1.4+1.2 r.6 r.8-1', 3, 1); schrift(g, 'AN° 1670', c-21, c+21, 967.4, 10, 3, 1.4, STAAL)
    # rolwerk aan de zijkanten en de gebroken top
    def zij():
        X = lambda d: c-d; g.vlak([(X(142), 860), (X(152.6), 860), (X(152.6), 873.6), (X(155), 875), (X(150.6), 877), (X(152.6), 884), (X(150), 892), (X(147), 897), (X(149.4), 903), (X(147.6), 909), (X(142), 911)], 1, 16); krul(g, X(148.4), 884, 4.4, 1, 0, 1.3, .3, aan=[(X(145), 902), (X(146), 895), (X(144.4), 888)], uit=1); bol(g, X(146), 905, 3.4, 4.4, hoog=3, uit=1); rand_(g, (X(139.6), 862, X(133.6), 870), 'r.8+.8 r.4-.4', 2, 1)
        krul(g, 726, 803.4, 13, 1, 180, 1.7, .15, aan='699,817 B706,812,711,808,713,803.4', uit=3); steel(g, '693.6,804 B696,791.6,708,781.4,722,781.4 B736,781.8,745,792,744.8,803 B744.6,810,741,815,737,816.6', 1, 1, 3, 1.2)
        steel(g, '630,817 B630,808,635,800.4,645,800.4 B653,801,656.6,807,655.6,810.6', 1, 1, 3, 1.2); [g.vlak(cirkelboog(x, 818, 4.4, 0, -180, 3.6, stap=20), 4.4, 1) for x in (713, 745.6)]; steel(g, [(697, 817.6), (c-18, 817.6)], .7, .7, 3, 1)
    beide(g, c, zij); T = g.vorm(TOP); g.vlak(unary_union([T, Polygon([(2*c-x, y) for x, y in T.exterior.coords]), box(c-4, 818, c+4, 835)]).simplify(.03), 3, 10); g.vlak((c-18.4, 805.4, c+18.4, 819), 11, 27); kap_(g, c-18.4, c+18.4, 808, 'h2+-3 r1.4-1'.replace('+-', '-'), 11, 27); g.draai(c, 805, 15, 'h10-9 h7+2 k5.4+3 r1+.6', -8); bal(g, c, -8, 761, 28.2, N)
    [g.vlak((c+s*168.6-1.3, 789, c+s*168.6+1.3, 835), 2, 4) for s in (1, -1)]
    # hoofdgestel
    g.vlak((c-157, 1010, c+157, 1432), 0, 18, N, [box(c-85.6, 1112, c+85.6, 1433)]); g.vlak((c-157, 1010, c+157, 1088), 3, 18); C = 'k5+4 r1+1 r7.4+10.4 r1.4+1 h6+6 r3.6+3.2'; A = 'r8+.6 r1+.8 r7.4+1 r1+.6 h3+3.4 r2.8+2'; k = dict(links=0, rechts=0); kap_(g, B[0], B[1], 1036, C, 3, 18, **k); kap_(g, B[0], B[1], 1087.4, A, 3, 18, **k)
    for i in range(20): x = c-104.6+209.2*i/19; g.vlak([(x-3.4, 1041), (x+3.4, 1041), *cirkelboog(x, 1057.4, 3.4, 0, -180, stap=30)], 6, 1); [g.vlak((x+d-.6, 1043, x+d+.6, 1057), 6.8, 1) for d in (-2, 2)]; bol(g, x, 1038.4, 3, 1.4, hoog=1.8, uit=3); i < 19 and g.vlak((x+4.5, 1041, x+6.5, 1059.4), 4.4, 1)
    for s in (1, -1):
        x = c+s*135; a, b = sorted((c+s*110.4, c+s*157.2)); p, q = (2, 0) if s < 0 else (0, 2); g.vlak((a, 1010, b, 1088), 9, 2); kap_(g, a, b, 1036, C, 9, 18); kap_(g, a, b, 1087.4, A, 9, 18); m = (a+b)/2; rand_(g, (m-18.4, 1038.6, m+18.4, 1061), 'r1+.8 r.4-.4', 9, 1); diamantblok(g, m-16.6, m+16.6, 1040.4, 1059.2, 9, 6)
        # pilaster met groeven, blokken en banden
        ion(g, x, 1087.4, 1103, 21.6, 8, diep=2); J = [(1119.6, 1161), (1194, 1234), (1273.4, 1315.4), (1347, 1387)]; G = [poort(x-18.6+5.4*i, x-18.6+5.4*i+3.6, y1, y0+1.8) if j == 0 else box(x-18.6+5.4*i, y0, x-18.6+5.4*i+3.6, y1) for j, (y0, y1) in enumerate(J) for i in range(7)]; g.vlak((x-21.6, 1100, x+21.6, 1396), 8, 18, N, G); g.vlak((x-20, 1118, x+20, 1388), 5.6, 2); kap_(g, x-21.6, x+21.6, 1115, 'r1+.8 t3+1.8 r1-1.6', 8, 18); [bol(g, x-16.8+5.4*i, 1385.6, 1.9, 2, hoog=2, uit=6) for i in range(7)]
        for y0, y1 in ((1163.4, 1191.8), (1317.2, 1345)):
            y = (y0+y1)/2; g.vlak((x-24.2, y0, x+24.2, y1), 12, 18); rand_(g, (x-21.6, y0+2.4, x+21.6, y1-2.4), 'r1+.8 r.4-.4', 12, 1); diamantblok(g, x-20, x+20, y0+4, y1-4, 12, 7); [g.vlak([(x+e*24, y0+1.4), (x+e*27.4, y-4.6), (x+e*28.8, y), (x+e*27.4, y+4.6), (x+e*24, y1-1.4)], 7, 12) for e in (1, -1)]
        [kap_(g, x-21.6, x+21.6, y, 'r1+1 t6.4+3 r1-2', 8, 18) for y in (1244.6, 1272)]; g.vlak((x-21.6, 1244, x+21.6, 1264), 9.4, 18); [rand_(g, (*sorted((x+e*9.6, x+e*20))[:1], 1246, sorted((x+e*9.6, x+e*20))[1], 1262), 'k1.6+1.4 r.8 r.6-.8', 9.4, 1) for e in (1, -1)]; piramide(g, [(x, 1246.6), (x+6, 1254), (x, 1261.4), (x-6, 1254)], 9.4, 3.4); [bol(g, x+e*8, 1254, 1.6, 1.6, hoog=1.6, uit=9.4) for e in (1, -1)]
        kap_(g, x-21.6, x+21.6, 1415.6, 'r7+11 r1-.8 k3.6-1.2 r.8-2 h2.6-2 r.8+.4 t5.6+.6 r.8-3 h2-1.6', 8, 18); g.vlak((x-36.8, 1415.4, x+36.8, 1431.6), 23, 18); u, w = sorted((c+s*85.6, c+s*111)); g.vlak((u, 1396, w, 1431.6), 4, 18); g.vlak((u, 1415.4, w, 1431.6), 6, 18)
        # het hoekstuk in de deuropening
        X = lambda v: c-s*(774.6-v); g.vlak([(X(688.6), 1111.6), (X(704), 1111.6), (X(702.4), 1116), (X(709.4), 1120.4), (X(709.6), 1126), (X(704), 1131), (X(695), 1136), (X(691.6), 1142), (X(694), 1147), (X(688.6), 1151)], -4, 14); krul(g, X(704), 1123, 4, s, 90, 1.2, .3, aan=[(X(690), 1143), (X(693), 1134), (X(698), 1125), (X(702), 1119.6)], uit=-4)
    g.lijst([(c-85.6, 1396), (c-85.6, 1112), (c+85.6, 1112), (c+85.6, 1396)], 'k2+1.6 r2.6 r1-.8 r1.4+.6 r.4-.6', 0); g.vlak((568, 1431.4, 992, 1435), 40, 18)


def poort_7(g):
    # 7: boogpoortje in baksteen met een rond fronton, een wapen met twee leeuwen en ballen op de hoeken.
    c = 775.3; g.baksteen((701, 1175, 850, 1394), 77, 10.4, [(c-56, 1236, c+56, 1395), Polygon([*cirkelboog(c, 1258.7, 52, 138, 42, stap=6), (c+60, 1225), (c+58, 1237), (c-58, 1237), (c-60, 1225)])], 0, .5, BAK, 12, rest=.05)
    rondkap(g, c-38.6, c+38.6, 1224.4, 1208.4, 'r1+.8 h2.6+1.8 r.8+.6 r2', 'r.8+.6 k2+2.2 r.8+.6', 3.4, 1); kap_(g, c-57, c+57, 1236.4, 'r2+1 r.8+.6 k3.4+3 r1+.6 h2.4+2 r3.4+1.2', 2.6, 12); g.vlak((c-56, 1223.6, c+56, 1255), 2.6, 12); g.vlak((c-60, 1223.4, c+60, 1228), 2, 12); kap_(g, c-56, c+56, 1254.6, 'r2+.6 r.6-.3 r2+.7 r.6-.3 k2.2+1.4 r2+.8', 2.6, 12); [rand_(g, (*sorted((c+s*21, c+s*54.6))[:1], 1237.8, sorted((c+s*21, c+s*54.6))[1], 1243.8), 'r.8+.6 r.4-.4', 2.6, 1) for s in (1, -1)]
    [bal(g, c+s*48.4, 4, 1215.8, 7.8, N) for s in (1, -1)]
    # het wapen
    q = [(c-7, 1220), (c+7, 1220), (c+7, 1230), (c+4.6, 1235), (c, 1238), (c-4.6, 1235), (c-7, 1230)]; g.vlak(q, 9, 1); rand_(g, q, 'k1.2+1 r.4 r.4-.6', 9, 1); bol(g, c, 1217, 4.6, 3, hoog=4, uit=8); bol(g, c, 1229, 2.6, 4, hoog=2, uit=9)
    for s in (1, -1): standleeuw(g, c+s*12, 1225.4, 25, -s, 6.4); krul(g, c+s*13.6, 1240, 4.2, -s, 0 if s > 0 else 180, 1.3, .3, aan=[(c+s*2, 1243), (c+s*8, 1246), (c+s*16, 1245)], uit=6.4)
    g.vlak((c-17.6, 1236, c+17.6, 1246), 6, 1)
    g.vlak((c-56, 1254, c+56, 1394), 0, 12, N, [poort(c-31.2, c+31.2, 1395, 1297.6)]); wigvak((c-40, 1255, c+40, 1296.8), c, 1297.6, 31.2, [179, 165, 146, 130, 113, 96, 84, 67, 50, 34, 15, 1], .9, 1.6, 1, g)
    for s in (1, -1):
        a, b = sorted((c+s*40, c+s*56)); g.vlak((a, 1254, b, 1382), 2.4, 12); kap_(g, a, b, 1265.4, 'r1.6+1 r3-.8 r1+.6 k2+1.6 r3+1', 2.4, 12); kap_(g, a, b, 1385.4, 'r2+1.6 k1.6-.8 r.6-.6', 2.4, 12); g.vlak((a-1, 1385, b+1, 1394), 3.6, 12); a, b = sorted((c+s*30, c+s*41)); g.vlak((a, 1299, b, 1305.2), 2.4, 12); a, b = sorted((c+s*31.2, c+s*40)); g.vlak((a, 1305, b, 1394), .8, 12); g.vlak((a, 1381, b, 1394), 1.8, 12)
    g.vlak((696, 1393.4, 857, 1397), 12, 12)


@blad('048L', 'Poortjes uit de Hollandse renaissance: zeven poorten met frontons, rolwerk, wapens en opschriften', (16, 6), 1450)
def _(b, H):
    g = Gevel(b, H)
    for f, d in ((fig_1, 1.4), (fig_2, 1.8), (poort_5, 1.4), (fig_3, 1.25), (poort_6, 1.4), (fig_4, 1.7), (poort_7, 1.4)): dieper(g, d, lambda: f(g))
