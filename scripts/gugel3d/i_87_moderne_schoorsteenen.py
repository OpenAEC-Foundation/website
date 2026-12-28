"""Gugel, plaat II.32: moderne schoorsteenen, in marmer, brons en gebakken aarde, en negen verdeelingen van een hoog schoorsteenpenant."""
from i_86_schoorsteenen import *

B_87 = '121L'


def om(c, V):
    """Een halve plattegrond of lijn V met zijn spiegelbeeld om de as c."""
    return [*V, *((2*c-x, u) for x, u in V[::-1])]


def plaat_(g, vorm, uit, dik, mat=N, gaten=None):
    """Een plaat met de voorkant op uit en een eigen dikte, die dus niet tot den muur doorloopt."""
    g.vlak(vorm, uit, dik-uit, mat, *([gaten] if gaten else []))


def lauwer_(g, P, stap, l, w, uit, m):
    """Laurierbladen twee aan twee langs een lijn, met een bes ertusschen."""
    L = LineString(P); n = round(L.length/stap)
    def maak():
        for i in range(n):
            p, q = L.interpolate(i/n, True), L.interpolate((i+1)/n, True); a = math.degrees(math.atan2(q.x-p.x, p.y-q.y)); [bloemblad(g, p.x, p.y, l, w, a+s*26, w*.5, uit, .6, m) for s in (-1, 1)]; bol(g, (p.x+q.x)/2, (p.y+q.y)/2, w*.36, w*.36, hoog=w*.5, uit=uit, mat=m)
    g.samen(maak)


def kring(cx, cy, r, a0=180., a1=0., n=28):
    """Punten op een cirkelboog; 0 graden is rechts, 90 boven."""
    return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)), cy-r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]


def nis_(g, x0, x1, y0, y1, D, U, lagen=None, dik=5, mat=N, half=0):
    """De vuurnis: een bakstenen achterwand op diepte D achter den muur, met wangen en een dek tot U; met half is zij bij x1 afgesneden."""
    r = 0 if half else 1; g.baksteen((x0-3, y0-3, x1+3*r, y1), lagen or round((y1-y0)/6.4), 15, uit=-D, voeg=.8, diep=8); [kern_(g, box(a, -D, b, U), y0-dik, y1, mat) for a, b in ((x0-dik, x0), (x1, x1+dik))[:1+r]]; [kern_(g, box(x0-dik, -D, x1+dik*r, U), a, b, mat) for a, b in ((y0-dik, y0), (y1-1.4, y1))]


def paneel(g, v, u, m, vul=None, p='r1+1 k1-1', op=.5):
    """Een omlijst paneel, met een ander materiaal in het veld."""
    rand_(g, v, p, u, 1, m)
    if vul: d = sum(float(w) for w in re.findall(r'[a-z]([\d.]+)', p)); plaat_(g, (v[0]+d, v[1]+d, v[2]-d, v[3]-d) if not hasattr(v, 'area') else v.buffer(-d, join_style=2), u+op, 1, vul)


def kapiteel_(g, x0, x1, u, y0, y1, m, diep=8, m2=None):
    """Een pilasterkapiteel met bladeren en twee krullen."""
    m2 = m2 or m; h, b, c = y1-y0, x1-x0, (x0+x1)/2; omtrek(g, x0, x1, -u, -u+diep, [(b*.16, y0), (b*.16, y0+h*.13), (b*.06, y0+h*.18), (b*.1, y0+h*.32), (0, y1-h*.12), (b*.07, y1-h*.1), (b*.07, y1)], mat=m)
    g.samen(lambda: [bloemblad(g, c+t*b*.42, y1-h*.12, h*(.62-.1*abs(t)), b*.24, t*14, b*.12, u, .8, m2) for t in (-1, -.5, 0, .5, 1)]); [krul_om(g, c+s*b*.42, y0+h*.32, h*.17, s, 90, 1.3, .38, None, u+b*.08, m2) for s in (-1, 1)]


def festoen(g, x0, y0, x1, y1, zak, r, uit, m):
    """Een hangende guirlande van bladen en vruchten."""
    P = [(x0+(x1-x0)*t, y0+(y1-y0)*t+zak*4*t*(1-t)) for t in (i/24 for i in range(25))]; L = LineString(P); n = max(3, round(L.length/(r*1.3)))
    def maak():
        for i in range(n):
            t = (i+.5)/n; p, q = L.interpolate(max(0, t-.01), True), L.interpolate(min(1, t+.01), True); a = math.degrees(math.atan2(q.x-p.x, p.y-q.y)); w = r*(.55+.45*math.sin(math.pi*t))
            for s in (-1, 1): bloemblad(g, p.x, p.y, w*1.9, w*.9, a+s*34, w*.7, uit, .7, m)
            bol(g, p.x, p.y, w*.5, w*.5, hoog=w*1.1, uit=uit, mat=m)
    g.samen(maak)


def tros(g, x, y0, y1, r, uit, m):
    """Een afhangende tros van bladen en vruchten, naar beneden smaller."""
    n = max(2, round((y1-y0)/(r*1.1)))
    def maak():
        for i in range(n):
            t = i/n; y = y0+(y1-y0)*t; w = r*(1-.55*t); [bloemblad(g, x, y, w*1.7, w*.9, 180+s*42, w*.6, uit, .7, m) for s in (-1, 1)]; [bol(g, x+s*w*.5, y+w*.5, w*.36, w*.36, hoog=w*.7, uit=uit, mat=m) for s in ((-1, 1) if i % 2 else (0,))]
        bloemblad(g, x, y1-r*.8, r*.9, r*.5, 180, r*.4, uit, .7, m)
    g.samen(maak)


# ---- Figuur 1: gebakken aarde ----
def fig_1(g):
    """Een schouw van gebakken aarde; de dagkant springt met vier smalle pilasters naar binnen."""
    C, F, m, o, gr = 297.6, 388, BR, GE, GR; V0 = om(C, [(109, 0), (109, 32)]); V = om(C, [(109, 0), (109, 32), (150, 32), (150, 26)])
    romp(g, V0, [(12, 147.4), ('t', 147.4, 154.8, 17.6), (9, 155.2), (9, 160), (5, 160.6), (5, 163), [(4, 164), (1, 166)], (0, 166.6)], m, 5); eieren_(g, V0, 15.4, 148.2, 154, 9.7, 2.4, o); tanden_(g, V0, 9, 155.6, 159.6, 4.2, 1.4, mat=o)
    kern_(g, V, 166, 201, m); romp(g, V, [(4, 192), (4, 194.4), (2.4, 195), (2.8, 199), (.6, 200), (0, 201)], m, 3, 0); koord_(g, V, 2.6, 197, 1.3, 4.4, o)
    plaat_(g, (151, 168, 2*C-151, 190.8), 26.8, 1, gr); beide_(g, C, lambda: golf_(g, (272, 245, 218, 191, 164.6), 179.4, 9.6, 26.8, o)); kern_(g, box(C-8, 20, C+8, 28), 168, 190.8, m); waaier_(g, C, 188, 16, 5, 28, o, (-40, -20, 0, 20, 40)); bol(g, C, 186, 5, 4, hoog=5, uit=28, mat=o)
    # de architraaflijst, die met kwartcirkels in de dagkanten overgaat
    weg = om(C, [(173, 248), *kring(194, 240, 21, 180, 90, 12)]); I = Polygon([*weg, (2*C-173, 260), (173, 260)]); plaat_(g, box(150, 201, 2*C-150, 248).difference(I), 14, 14, m); g.lijst(weg, [(0, -9), (0, 0), (9.4, 0), (10, 2), (11.4, 2), (12, 3), (17, 3), (17.6, 6), (19.6, 6), (20, -9)], 14, 0, m, 9)
    W = LineString(weg); a4, a14 = (list(W.parallel_offset(d, 'right', join_style=1).coords) for d in (4.7, 14.5)); L = LineString(a4); n = round(L.length/9)
    for i in range(n): p, q = L.interpolate((i+.4)/n, True), L.interpolate((i+.6)/n, True); krul_om(g, (p.x+q.x)/2, (p.y+q.y)/2, 3.4, 1, 90-math.degrees(math.atan2(q.y-p.y, q.x-p.x)), 1.4, .34, None, 14, o)
    kralen(g, a14, 5, 1.9, 1.5, 17, o); plaat_(g, I.intersection(box(150, 218, 2*C-150, 230)).difference(box(150, 226, 183, 231)).difference(box(2*C-183, 226, 2*C-150, 231)), 9, 9, m); balk(g, 194, 2*C-194, [(8.6, 222), (11, 222), (11, 224.6), (8.6, 224.6)], m); balk(g, 186, 2*C-186, [(8.6, 227), (12, 227), (12, 230), (8.6, 230)], m)
    def kant():
        for v in ((114, 168.6, 147, 190.6), (113.4, 203.4, 148, 219)): paneel(g, v, 32, m, gr, 'r1.4+1.6 k1.4-1.6')
        kern_(g, box(109, 0, 150, 32), 201, 230, m); rand_(g, Point(130.4, 179.6).buffer(9, quad_segs=14), 't2.4+2.4', 32.4, 1, o); roset_(g, 130.4, 179.6, 6, 32.4, o, 8); arabesk_(g, 130.7, 211.2, 30, 11, 32.6, o); romp(g, [(109, 0), (109, 32), (150, 32), (150, 14)], [(.6, 220.4), (2, 222), (2, 224), (4, 225), (4, 229.6)], m, 3, 0)
        g.knop(181, 228.6, 6, 'r1.4+2 k1.4-1.4', 9, mat=m); [kern_(g, box(a, 0, 183, b), 232 if b < 9 else 247, 378, m) for a, b in ((173.4, 7), (176.6, 9.6))]; kern_(g, box(124, 0, 139, 23), 230, 378, m); omtrek(g, 131, 138, -26, -10, [(1, 338), (1, 341), (0, 342), (0, 352), (1, 353), (1, 356), (0, 357), (0, 378)], mat=m)
        for x0, x1, u in ((112, 124.4, 30), (138.8, 151, 30), (152, 163, 21), (164, 173, 14)):
            c = (x0+x1)/2; kern_(g, box(x0, 0, x1, u), 246, 330, m); paneel(g, (x0+1, 249.6, x1-1, 328.4), u, m, gr, 'r1+1.2 k.8-1'); kandelaber(g, c, 253, 326, (x1-x0)-4.4, u+.5, o, 20); kapiteel_(g, x0, x1, u, 230, 247, m, 8, o)
            omtrek(g, x0, x1, -u, 0, [(0, 330), (0, 332), [(1, 333), (3, 336)], (4.2, 338), (4.2, 341), (2.4, 341.6), (2.4, 351.6), (4.2, 352.4), (4.2, 356), (2.4, 357), (2.4, 378), (4.2, 379), (4.2, 382)], mat=m)
            paneel(g, (x0-1, 343, x1+1, 350.4), u+2.4, m, gr, 'r1+1 k.6-1'); paneel(g, (x0-1, 359, x1+1, 376), u+2.4, m, gr, 'r1+1 k.6-1'); waaier_(g, c, 367.6, (x1-x0)*.5, (x1-x0)*.2, u+2.8, o, (0, 60, 120, 180, 240, 300)); g.knop(c, 367.6, 1.8, 'k1.4+2.4', u+2.8, o)
        kern_(g, box(104, 0, 183, 36), 382, F, m)
    beide_(g, C, kant); nis_(g, 183, 2*C-183, 230, 378, 30, 7, mat=m); kern_(g, box(178, -34, 2*C-178, 34), 378.4, F, m)


# ---- Figuur 2 ----
def fig_2(g):
    """De linkerhelft van een marmeren schouw, bij den dag afgebroken: een pilaster met een geribde trommel onderaan."""
    m, F, U = MARMER, 389, 18; V = [(571, 0), (571, U), (646, U)]
    romp(g, V, [(11, 172), (11, 176), [(10, 177), (6, 181)], (5, 181.6), (5, 185), (0, 186), (0, 211)], m, 4); romp(g, V, [(4, 203), (4, 206.4), (1.6, 207), (1.6, 209.4), (0, 210)], m, 2, 0); plaat_(g, (606, 189, 645.4, 201.4), U+.4, 1, GRIJSMARMER); [plaat_(g, d, U+1.6, 2, m) for d in ((604, 187, 646, 188.8), (604, 201.4, 646, 203), (604, 187, 605.8, 203))]
    kern_(g, box(571, 0, 607.4, U), 210, 377, m); weg = [(631.6, 377), (631.6, 243), (646, 243)]; g.lijst(weg, [(0, -10), (0, -8), (4, -8), (5, -5), (10, -5), (11, -2.4), (14, -2.4), (15, .4), (24.4, .4), (24.4, -10)], U, 0, m, 12); plaat_(g, (610, 211, 645.6, 219), U-3, U-3, m)
    c = 589.4; [kern_(g, box(c+a, U-2, c+b, U+7), y0, y1, m) for a, b, y0, y1 in ((-10.4, 10.4, 186.4, 203), (-9.6, 9.6, 230, 377))]; paneel(g, (c-6.6, 189.4, c+6.6, 200.6), U+7, m, ROODMARMER, 'r1.8+2.4 k1.6-2')
    omtrek(g, c-12, c+12, -U-9, -U+1, [(3, 210), (3, 213), (1, 214), (3, 218), (2, 222), (-1, 226), (-2, 227), (-1, 228), (-1, 230.6), (-2, 231)], mat=m); [krul_om(g, c+s*10, 218.6, 6, s, 90, 1.7, .32, None, U+11, m) for s in (-1, 1)]; waaier_(g, c, 225, 13, 6, U+11, m, (-40, 0, 40)); waaier_(g, c, 231, 7, 5, U+7, m, (140, 180, 220))
    g.knop(c, 243, 4, 'r1+1 k2+1.4', U+7, m); tros(g, c, 246, 275, 4.6, U+7, m)
    omtrek(g, c-9.8, c+9.8, -U-7, 0, [(1, 299.6), (1, 301), (2.4, 301.6), (2.4, 304), (1, 304.6), (2.4, 306), (2.4, 309.6), (0, 310.4)], mat=m); [steel(g, [(c-8.4+2.4*i, 338), (c-8.4+2.4*i, 313.6)], 1, 1, U+7.2, mat=m) for i in range(8)]
    omtrek(g, c-10, c+10, -U-7, 0, [(0, 339), ('t', 339.6, 343.6, 2), (1.4, 344), [(2, 346), (4.4, 350)], (4.4, 353)], mat=m); omtrek(g, 571, 608, -U-9, 0, [(3.4, 353), (3.4, 356), [(3, 357), (1, 359)], (0, 360), (0, 371.6), [(1, 373), (2, 376)], (2, 377), (3, 377.4), (3, F)], mat=m)
    kern_(g, box(606, 0, 631.6, U-4), 377, F, m); nis_(g, 631.6, 646, 240, 377, 24, 6, half=1)


# ---- Figuur 3 ----
def fig_3(g):
    """Een marmeren schouw met afgeschuinde pilasters, een saterkop en een festoen om een krans."""
    C, U, F, m = 868.6, 24, 389, MARMER; V = om(C, [(720, 0), (720, U)])
    romp(g, V, [(9, 158), (9, 160.6), [(8.6, 161), (6, 164)], (5, 164.6), (5, 167.4), [(4, 168), (0, 171)], (0, 212)], m, 5); romp(g, V, [(2.4, 203.4), (2.4, 206), (1, 206.6), (1, 209), (0, 210)], m, 2, 0); kern_(g, box(751, 2, 2*C-751, U+3), 193, 203.6, m); plaat_(g, (751, 172.4, 2*C-751, 192.6), U+.4, 1, GRIJSMARMER)
    g.lijst([(772, F-18), (772, 219), (2*C-772, 219), (2*C-772, F-18)], [(0, -12), (0, -5), (4, -5), (4.6, -2), (8, -2), (9, .6), (12, .6), (12, -12)], U-6, 0, m, 14)
    def kant():
        c = 739; kern_(g, box(720, 0, 760.6, U-5), 212, F-18, m); plaat_(g, (760, 206, C+1, 207.6), U-6, 4, m); omtrek(g, c-11, c+11, -U-6, -U+4, [(0, 172), (0, 203.4)], mat=m)
        kop(g, c, 190, 20, U+5, 'leeg', m, .5, 0); [bloemblad(g, c+s*x, 183, l, 6, s*a, 3, U+5, .7, m) for s in (-1, 1) for x, l, a in ((2, 12, 24), (6, 13, 58), (8, 13, 100), (8, 14, 150))]; [steel(g, vloei([(c+9, 180+3*i), (c+18, 177+3*i), (c+27, 179+2*i)], 4), 1.8, 1, U+1, mat=m) for i in range(3)]
        omtrek(g, c-13, c+13, -U-7, -U+8, [(6, 203), (6, 206), (3, 209), (3, 212), (2, 213), (4, 215), (4, 218), (0, 219.6), (2, 221), (2, 224), (-1, 225)], mat=m); plaat_(g, [(c-11, 224), (c+11, 224), (c+8.6, 341), (c-8.6, 341)], U+5, 16, m); omtrek(g, c-10, c+10, -U-5, -U+8, [(.6, 231.6), ('t', 232, 236, 2.6), (.4, 236.4)], mat=m)
        steel(g, [(c, 315), (c, 246)], 1.2, .7, U+5, mat=m); g.samen(lambda: [bloemblad(g, c, 312-7*i, 13, 4.4, s*(22+(i % 2)*6), 2.4, U+5, .6, m) for i in range(10) for s in (-1, 1)]+[bloemblad(g, c, 250, 12, 4, 0, 2.4, U+5, .6, m)]); waaier_(g, c, 334, 17, 5.6, U+5, m, (-74, -50, -25, 0, 25, 50, 74)); bol(g, c, 333, 3, 3.6, hoog=4, uit=U+5, mat=m)
        omtrek(g, c-8.8, c+8.8, -U-5, -U+10, [(0, 337.4), ('t', 338, 342, 1.6), (0, 342.4), (0, 346), ('t', 346.4, 350, 1.6), (1, 350.6), (1, 361), (0, 362)], mat=m); [steel(g, [(c-7.6+3*i, 360), (c-7.6+3*i, 352)], 1.1, 1.1, U+6, mat=m) for i in range(6)]
        omtrek(g, 721, 757, -U-5, 0, [(2, 361.6), (2, 365), [(3, 366), (5, 369)], (5, 371)], mat=m); omtrek(g, 716.6, 752, -U-9, 0, [(0, 371), (0, F)], mat=m); kern_(g, box(752, 0, 776, U-1), 371, F, m)
        for a, b in ((759, 767), (767, 794), (794, 820.6), (820.6, 846)): festoen(g, a, 180.6, b, 180.6, 9, 2.6, U+.4, m)
        for x in (767, 794, 820.6): g.knop(x, 179, 2.4, 'k2+2.4', U+.4, m); [bloemblad(g, x, 180, 11, 3, 180+s*18, 1.6, U+.4, .4, m) for s in (-1, 1)]; [krul_om(g, x+s*2.6, 177, 2, s, 90, 1, .4, None, U+.4, m) for s in (-1, 1)]
        krul_om(g, C-23.4, 180, 8, -1, 90, 1.8, .28, None, U+3, m); [bloemblad(g, C-10+2*i, 200, 20-2*i, 5, -54+18*i, 2.6, U+3, .6, m) for i in range(4)]
    beide_(g, C, kant); rand_(g, Point(C, 186).buffer(12.4, quad_segs=14), 't2+2 k1.4-1', U+3, 1, m); g.samen(lambda: [bloemblad(g, C+13*math.sin(t), 186-13*math.cos(t), 7, 3.6, math.degrees(t)+66, 2.6, U+4, .6, m) for t in (2*math.pi*i/16 for i in range(16))]); waaier_(g, C, 192, 14, 4.6, U+3, m, (-60, -30, 0, 30, 60)); kern_(g, box(C-24, U, C+24, U+3.2), 172.4, 203, m); [bloemblad(g, C+s*2, 198, 9, 3.4, 180-s*30, 2, U+3.2, .5, m) for s in (-1, 1)]
    nis_(g, 772, 2*C-772, 219, F, 26, U-14)


# ---- Figuur 8: de Arts-Club te Londen ----
def fig_8(g):
    """Een schouw in wit, geel en violet marmer."""
    C, F, m, gl, vi = 908.4, 1016, MARMER, GEELMARMER, ROODMARMER; U = 24; V0 = om(C, [(797, 0), (797, U+4)]); V = om(C, [(801, 0), (801, U), (824, U), (824, U-6)])
    romp(g, V0, [(19, 843), (19, 845), ('t', 845, 848.6, 20), (15, 849), (3, 849.4), [(2.6, 851), (0, 853)], (0, 853.4), (0, 857), (-3, 858)], m, 5); eieren_(g, V0, 0, 853.4, 857.4, 9, 2, m)
    kern_(g, V, 857, 889, m); plaat_(g, (826, 859, 2*C-826, 873.6), U-5.6, 1, vi); romp(g, V, [(5, 874.6), (5, 877), [(4, 878), (2, 880)], (1.6, 880.4), (1.6, 883.4), (0, 884)], m, 3, 0)
    G = Polygon(om(C, [(834, F-13), (834, 905.6), *[(834+8*math.sin(t), 905.6-8*(1-math.cos(t))) for t in (math.pi/2*i/6 for i in range(1, 7))]])).buffer(0); plaat_(g, box(823, 884, 2*C-823, F-13).difference(G), U-10, U-10, vi)
    def kant():
        paneel(g, (803, 860, 821.6, 871), U, m, gl, 'r1.4+1.4 k1.6-1.8'); omtrek(g, 801, 824, -U, 0, [(5, 889), (5, 891), [(4, 892), (3, 895)], (3, 896), (0, 898), (0, 903.4), ('t', 903.6, 906, 1), (0, 906.4)], mat=m)
        kern_(g, box(801, 0, 824, U-1.6), 906, 974, m); [plaat_(g, (a, 906, b, 974), U, 2, m) for a, b in ((801, 803.4), (821.6, 824))]; plaat_(g, (803, 952, 822, 974), U, 2, m); plaat_(g, (803.2, 906.4, 821.8, 952), U-1.4, 1, gl); [steel(g, [(805.4+3.55*i, 950), (805.4+3.55*i, 908.4)], 1.1, 1.1, U-.6, mat=m) for i in range(5)]
        omtrek(g, 801, 824, -U, 0, [(0, 972), ('t', 973, 975.6, 2), (2.6, 976), (3.6, 977), (3.6, 979), (1, 980.4), (0, 981), (0, 1002), (2.6, 1004), (2.6, F)], mat=m); paneel(g, (805, 984, 820.4, 998.6), U, m, vi, 'r1.4+1.4 k1.6-1.8'); kern_(g, box(824, 0, 837, U-8), 1002.6, F, m)
    beide_(g, C, kant); nis_(g, 834, 2*C-834, 897, F, 26, 1)


# ---- Figuur 9 ----
def deel_9(g, C):
    """De schouw met de kinderen, van x = 121 (de buitenkant) tot aan de as C."""
    m, z = MARMER, ZWARTMARMER; F = 1319.6; Um, Ub = 22, 26
    V = om(C, [(121, 0), (121, Um), (137, Um), (137, Ub), (164, Ub), (164, Um)]); romp(g, om(C, [(121, 0), (121, Um+4)]), [(20, 1058), (20, 1060.4), [(19, 1061.4), (14, 1066)], (13, 1066.6), (13, 1069), (8, 1069.6), (8, 1075), [(5, 1076), (1, 1078)], (0, 1078.4)], m, 5); tanden_(g, om(C, [(121, 0), (121, Um+4)]), 8, 1070.4, 1074.6, 5.4, 1.8, mat=m)
    kern_(g, V, 1077, 1127, m); romp(g, V, [(5, 1107), (5, 1109), [(4, 1110), (2.6, 1112)], (1.6, 1112.4), (1.6, 1121), (3, 1122), (3, 1126)], m, 2, 0); rondom_(g, V, 1.6, lambda h, L: [krul_om(h, L/n*(i+.5), 1116.4, 3, 1, 90, 1.4, .34, [(L/n*(i+.5)-L/n*.6, 1120), (L/n*(i+.5)-2.6, 1117)], 0, m) for n in (max(1, round(L/9)),) for i in range(n)], 6); koord_(g, V, 5, 1108.2, .8, 3.4, m)


def poot_9(g):
    """Een pilaster met een console met leeuwenmasker en een tros vruchten onder een saterkop."""
    m, z, F, Ub = MARMER, ZWARTMARMER, 1319.6, 26; c = 150.4
    kern_(g, box(127, 0, 176, 11.6), 1127, 1298, m); [kern_(g, box(a, 0, b, u), 1127 if a < 130 else 1138, 1298, z) for a, b, u in ((120.6, 127, 12.4), (174.6, 181, 12.4))]
    kern_(g, box(137, 0, 163.6, 17), 1127, 1298, m); paneel(g, (138, 1167, 162.6, 1296), 17, m, None, 'r1.6+1.4 k1.6-1.4'); [kern_(g, box(a, 0, b, u), 1298, F, m) for a, b, u in ((117, 134, 16), (133.6, 167, 21), (166.6, 183, 16))]
    b = [(16, 1127), (30, 1127), *vloei([(30, 1129), (31.4, 1134), (30, 1142), (25, 1149), (20.6, 1156), (19, 1164)], 4), (16, 1165)]; balk(g, 140, 161, b, m); [op_schuin(g, p, q, lambda h: krul_om(h, 0, 1135, 6.4, k, 90, 1.9, .28, None, 0, m), 0 if k > 0 else -10, 10 if k > 0 else 0) for k, p, q in ((-1, (139.8, 14.6), (139.8, 24.6)), (1, (161.2, 24.6), (161.2, 14.6)))]
    i = len(g.b.d); leeuwenkop(g, c, 1144, .36, 26); g.b.d[i:] = [[m, *e[1:]] for e in g.b.d[i:]]; waaier_(g, c, 1163, 18, 7, 20, m, (-30, 0, 30)); [bloemblad(g, c+s*5, 1138, 15, 6, s*26, 3, 29, .6, m) for s in (-1, 1)]; [bol(g, c+s*11, 1145, 4, 5, hoog=4, uit=24, mat=m) for s in (-1, 1)]
    kop(g, c, 1175, 14, 17, 'golf', m, .7, 0); tros(g, c, 1186, 1274, 10, 17, m)
    # de vaas in het fries
    u = Ub; vaas = [(c-3, 1080), (c+3, 1080), (c+2.4, 1084), (c+7, 1091), *vloei([(c+7, 1091), (c+6, 1096), (c+2, 1100)], 4), (c+1.6, 1102), (c+5, 1105.4), (c-5, 1105.4), (c-1.6, 1102), *vloei([(c-2, 1100), (c-6, 1096), (c-7, 1091)], 4), (c-2.4, 1084)]; plaat_(g, vaas, u+2, 3, m); bol(g, c, 1094, 6, 5, hoog=4, uit=u+1, mat=m); balk(g, c-7.4, c+7.4, [(u, 1089.6), (u+4, 1089.6), (u+4, 1091.4), (u, 1091.4)], m); [krul_om(g, c+s*5.6, 1086, 3.4, s, 90, 1.4, .34, None, u, m) for s in (-1, 1)]


def kind(z, x, y, h, s, hoog=5.):
    """Een kinderfiguurtje in reliëf: hoofd op (x, y), hoogte h, gewend naar s; de armen reiken naar voren."""
    k = h/40; P = lambda a, b: (x+s*a*k, y+b*k); S = lambda p, w, t=0: z.streng(vloei([P(*v) for v in p], 5), w*k, hoog+t, 2, w*k*.6)
    z.bol(x, y, 4.7*k, 5.4*k, hoog+2).vorm(Polygon(vloei([P(*v) for v in ((-5, 5), (5, 5), (7.4, 12), (6.4, 20), (-5, 21.4), (-7.4, 12), (-5, 5))], 5)).buffer(0), hoog+.6, 5*k); S([(-1, 18), (4, 26), (0, 36)], 7); S([(-2, 18), (-5, 27), (-9, 35)], 6.4); S([(2, 8), (9, 10), (14, 5)], 4.8, .6); S([(-3, 8), (-8, 13), (-12, 9)], 4.6)


def fig_9a(g):
    """Een marmeren schouw met een reliëf van spelende kinderen in het fries."""
    C, m, z = 278, MARMER, ZWARTMARMER; deel_9(g, C); beide_(g, C, lambda: poot_9(g)); kern_(g, box(176, 0, 2*C-176, 11.6), 1127, 1139, m); kern_(g, box(174.6, 0, 2*C-174.6, 12.4), 1137.4, 1142.6, z)
    def putto(b): kind(b, 172, 1086, 25, -1, 4); kind(b, 219, 1086, 25, 1, 4)
    def krans():
        beeld_48(g, (163, 1078, 228, 1108), putto, .5, 22, 1, m, 2, .5, 1, 0, None, B_87); festoen(g, 176, 1088, 196, 1096, 3, 5, 22, m); festoen(g, 215, 1088, 195, 1096, 3, 5, 22, m)
    beide_(g, C, krans); kern_(g, box(227.6, 10, 330, 30.4), 1074, 1126.4, m); rand_(g, (227.6, 1074, 330, 1126.4), 'r2+2 k2-2 r1-.6', 30.4, 1, m)
    def spel(b):
        for x, y, h, s in ((246, 1085, 40, 1), (268, 1088, 36, -1), (283, 1081, 44, 1), (295, 1085, 40, -1), (315, 1084, 42, -1)): kind(b, x, y, h, s, 5)
        b.streng(vloei([(236, 1096), (252, 1106), (266, 1100), (280, 1098)], 5), 6, 4, 1, 3).streng(vloei([(284, 1114), (298, 1110), (310, 1116), (322, 1112)], 5), 6, 4, 1, 3).streng(vloei([(240, 1118), (262, 1114), (282, 1120)], 5), 5, 3.4, 1, 3)
    beeld_48(g, (232, 1078, 326, 1123), spel, .5, 29.8, 1.3, m, 2, .5, 1, 0, None, B_87); nis_(g, 181, 2*C-181, 1142.4, 1319.6, 26, 10); kern_(g, box(181, -26, 2*C-181, 14), 1318, 1319.6, N)


def fig_9b(g):
    """Dezelfde schouw van opzij, met een moot van de halve breedte."""
    w = Bouw(); w.X = 9e3; h = Gevel(w, g.H); C = 196; deel_9(h, C); poot_9(h); kern_(h, box(176, 0, C, 11.6), 1127, 1139, MARMER); kern_(h, box(174.6, 0, C, 12.4), 1137.4, 1142.6, ZWARTMARMER); kern_(h, box(137, -4, 2*C-121, 0), 1058, 1319.6, N); kern_(h, box(178, 10, 2*C-178, 30.4), 1074, 1126.4, MARMER); rand_(h, (178, 1074, 2*C-178, 1126.4), 'r2+2 k2-2 r1-.6', 30.4, 1, MARMER); festoen(h, 184, 1086, 2*C-184, 1086, 16, 5, 30, MARMER); festoen(h, 184, 1086, 2*C-184, 1086, 26, 4, 30, MARMER)
    g.b.d.append({'g': w.d, 'm': [0, 1, 0, 518, -1, 0, 0, 121, 0, 0, 1, 0]})


# ---- Figuur 10: een haard van gebakken aarde ----
def fig_10(g):
    """Een kachel van gebakken aarde met open vuur: een haard met pilaren, daarboven een toren van tegels."""
    C, m, o, z = 629.5, GR, GE, BR
    def rond_(x, u, P, mat=m, zak=4): V = [(x, -u), (x, u), (2*C-x, u), (2*C-x, -u)]; romp(g, V, P, mat, zak, lijf=V)
    # de toren
    rond_(596, 26, [(9, 1063.6), (9, 1066), [(8, 1067), (4, 1070)], (0, 1070.6), (0, 1078), (1.4, 1078.4), (1.4, 1081)]); zijden = [((596, -26), (596, 26)), ((596, 26), (2*C-596, 26)), ((2*C-596, 26), (2*C-596, -26))]
    for p, q in [((587.6, -34.4), (587.6, 34.4)), ((587.6, 34.4), (2*C-587.6, 34.4)), ((2*C-587.6, 34.4), (2*C-587.6, -34.4))]: op_vlak(g, p, q, lambda h, L: h.samen(lambda: [bloemblad(h, L/n*i, 1064, 6, 4, 0, 1.6, -1, .7, o) for n in (round(L/7),) for i in range(n+1)]))
    def boven(h, L):
        """Een zijde van de bovenste verdieping: een boogveld tusschen hermen."""
        c = L/2; B = Polygon([(c-20.5, 1111.6), *kring(c, 1108, 20.5), (c+20.5, 1111.6)]); plaat_(h, box(4, 1081, L-4, 1112).difference(B), 0, 4, m); plaat_(h, B, -3.4, 3, o); h.lijst([(c-20.5, 1111.6), *kring(c, 1108, 20.5), (c+20.5, 1111.6)], [(0, -4), (0, .6), (2, 2), (3, .8), (5, .8), (5.4, -4)], 0, 0, m, 9); [h.knop(x, 1086.6, 2.8, 'k2.4+2.6', 0, o) for x in (c-21.6, c+21.6)]
        for x in (6, L-6): plaat_(h, [(x-4, 1082), (x+4, 1082), (x+2.8, 1112), (x-2.8, 1112)], 3, 4, m); kop(h, x, 1088, 8, 3, 'golf', o); tros(h, x, 1095, 1108, 3, 3, o)
    kern_(g, box(600, -22, 2*C-600, 21.6), 1080, 1113, m); [op_vlak(g, p, q, boven) for p, q in zijden]
    rond_(594, 28, [(1, 1112), (1, 1114.6), [(2, 1116), (4, 1118)], (5, 1118.4), (5, 1121), [(3, 1122), (1.4, 1125)], (1.4, 1126.6), (0, 1127), (0, 1199)]); zz = [((594, -28), (594, 28)), ((594, 28), (2*C-594, 28)), ((2*C-594, 28), (2*C-594, -28))]
    for y0, y1, y in ((1127, 1149, 1138), (1152, 1173, 1162.4), (1177, 1198, 1187)):
        if y1 < 1190: rond_(594, 28, [(0, y1-1.6), (2, y1-1), (3, y1), (3, y1+1.4), (0, y1+3)])
        for p, q in zz:
            def vak(h, L):
                n = 3 if L > 60 else 2; w = (L-20)/n
                for i in range(n): x = 10+w*(i+.5); rand_(h, (x-6.6, y-9.4, x+6.6, y+9.4), 'r1.6+2 k2-1.6', 0, 1, m); plaat_(h, (x-3, y-5.8, x+3, y+5.8), 2, 2, o); plaat_(h, (x-1.2, y-3.6, x+1.2, y+3.6), 3, 2, m)
                for x in (5, L-5): plaat_(h, (x-4, y0+.6, x+4, y1-2.4), 1.4, 2, z); h.knop(x, y, 4.2, 'k3.6+3.6', 1.4, o); [balk(h, x-3.6, x+3.6, [(1, t-1), (3, t-1), (3, t+1), (1, t+1)], m) for t in (y-7, y+7)]
            op_vlak(g, p, q, vak)
    rond_(592, 30, [(0, 1198), (0, 1200.6), [(.6, 1202), (2, 1206)], (2, 1208)]); D = 38
    rond_(582, D, [(11, 1208), (11, 1210.4), [(10, 1211.4), (5, 1216)], (1, 1217.6), ('t', 1218, 1224.6, 1), (0, 1225), (2, 1226), (2, 1228.4), (0, 1229), (0, 1231.6)])
    # de haard
    B = Polygon([(C-20.5, 1290), *kring(C, 1263, 20.5, 180, 0, 20), (C+20.5, 1290)]); voor = box(592, 1231, 2*C-592, 1303); plaat_(g, voor.difference(B.union(box(C-20.5, 1262, C+20.5, 1297))), D-6, 6, m); [kern_(g, box(a, -D, b, D-6), 1231, 1303, m) for a, b in ((582, 596), (2*C-596, 2*C-582))]; kern_(g, box(590, -D, 2*C-590, -D+6), 1231, 1303, m); kern_(g, box(594, -D+4, 2*C-594, D-7), 1231, 1238, m)
    rand_(g, (593, 1232.6, 2*C-593, 1303), 'r2+1.6 r2-1 k1.6-.6', D-6, 1, m); rand_(g, (599.6, 1237.6, 2*C-599.6, 1303), 'r1.4+1.6 k1.6-1.6', D-6, 1, o); g.lijst([(C-20.5, 1296), *kring(C, 1263, 20.5, 180, 0, 20), (C+20.5, 1296)], [(0, -6), (0, .8), (2, 2.4), (4, .8), (5, 2), (6.6, 2), (7, -6)], D-6, 0, m, 9); [g.knop(x, 1245, 3, 'k2.4+2.6', D-6, o) for x in (606, 2*C-606)]
    g.baksteen((C-24, 1240, C+24, 1300), 12, 12, uit=-D+10, voeg=.7, diep=4); [steel(g, [(C-20.6, y), (C+20.6, y)], 1.2, 1.2, D-10, mat=IJZER) for y in (1279, 1283, 1287, 1291)]; [steel(g, [(x, 1297), (x, 1278)], 1, 1, D-9.4, mat=IJZER) for x in (C-19, C, C+19)]; kern_(g, box(C-20.4, -D+10, C+20.4, D-9), 1297, 1303, m); [blok_hout(g, C-15+3*i, C+13-2*i, D-22+7*i, 1290-5*i, 3.4) for i in range(2)]
    for x in (588, 2*C-588):
        omtrek(g, x-5, x+5, -D-6, -D+8, [(1.4, 1231.4), (1.4, 1234), (0, 1235), (0, 1238)], mat=m); gedraaid(g, x, D+1, [(5, 1237), (4.4, 1239), (4.8, 1258), (5.6, 1259.6), (5.6, 1261), (4, 1261.4), ('t', 1262, 1266, 8), (6, 1267), (9, 1269), [(9.4, 1270), (8, 1275), (4.4, 1279.6)], ('t', 1280, 1283, 6), (5, 1284), (7, 1286)], mat=o)
        omtrek(g, x-7.6, x+7.6, -D-8, 0, [(1.6, 1285.6), (1.6, 1288), (0, 1289), (0, 1299), (1, 1300), (1, 1303)], mat=m); paneel(g, (x-6, 1290, x+6, 1298), D+8, m, o, 'r1+1 k1-1')
    rond_(577, D+9, [(0, 1302.6), (2, 1304), (2, 1307), [(3, 1308), (7, 1312)], (8, 1313), (8, 1316), (9, 1317), (9, 1319.6)], m, 5); [g.knop(x, 1310.6, 2, 'k1.6+3', D+13, o) for x in (587, C, 2*C-587)]


# ---- Figuur 11 ----
def fig_11(g):
    """Een schouw van gebakken aarde met afgeschuinde hoeken, een ijzeren hekje en een hellend dek."""
    C, m, o, gr, F = 884, WI, GE, BL, 1320; V = om(C, [(761, 0), (761, 12), (799, 50)])
    romp(g, V, [(17, 1090.4), (17, 1093), [(16, 1094), (12, 1098)], (11, 1098.6), (11, 1101), [(9, 1102), (4, 1105)], (3, 1106), (0, 1106.6), (0, 1125), (4, 1125.6), (4, 1128), (2, 1129), (2, 1131), (0, 1131.6)], m, 5); koord_(g, V, 12, 1100, 1, 4.4, o)
    # het dek
    W = om(C, [(792, 0), (792, 4), (812, 24)]); romp(g, W, [(4, 1059.4), (4, 1062), (6, 1063), (6, 1065), (9, 1066), (9, 1069), (5, 1070.4)], m, 4); romp(g, om(C, [(797, 0), (797, 6), (817, 26)]), [(0, 1069), (0, 1072), (20, 1090.4)], m, 4)
    def helling(h):
        """Het hellende voorvlak van het dek: een paneel met een ruit."""
        rand_(h, [(814, 1090), (828, 1073), (2*C-828, 1073), (2*C-814, 1090)], 'r1.6+1.4 k1.2-1', 0, 1, o); r = [(C-25, 1084.6), (C, 1073.6), (C+25, 1084.6), (C, 1090)]; plaat_(h, r, 1, 2, m); rand_(h, r, 'r1.4+1.6 k1.4-1', 1, 1, o)
    op_schuin(g, (0, 46), (2*C, 46), helling, 0, 2*C, 1090.4, (0, -1.087))
    def kant():
        op_schuin(g, (761, 12), (799, 50), lambda h: hoek_11(h, m, o, gr)); kern_(g, box(766, 0, 790, 12), 1131, 1260, m); op_vlak(g, (761, 0), (761, 12), lambda h, L: (plaat_(h, (1, 1131, 11, 1260), 1, 3, m), kapiteel_(h, 1.6, 10.4, 1.4, 1132.6, 1154, m, 3, o)))
        # de geribde pilaster op het voorvlak
        kapiteel_(g, 804.6, 826.6, 52, 1132.6, 1154.6, m, 10, o); kern_(g, box(805, 30, 826.4, 50), 1131, 1260, m); [steel(g, [(807.6+3.3*i, 1219.6), (807.6+3.3*i, 1157)], 1.3, 1.3, 50.4, mat=o) for i in range(6)]; omtrek(g, 805, 826.4, -50, -40, [(.6, 1220.6), ('t', 1221, 1225, 2.4), (.6, 1225.4)], mat=m); paneel(g, (806, 1227, 825.6, 1257.6), 50, m, gr, 'r1.2+1.2 k1-1'); roset_(g, 815.8, 1242.4, 6.4, 50.6, o, 8); [bloemblad(g, 815.8, 1242.4+s*7, 6, 4.4, 0 if s < 0 else 180, 2, 50.6, .6, o) for s in (-1, 1)]
        paneel(g, (806, 1108.6, 825, 1123.4), 50, m, gr, 'r1.2+1.2 k1-1'); roset_(g, 815.6, 1116, 5, 50.6, o, 8); golf_(g, (860, 841), 1116, 6.4, 50.6, o)
        festoen(g, C-2, 1138, 838, 1138, 12, 6, 47, o); g.knop(836, 1137, 3, 'k2.4+3', 47, o); tros(g, 836, 1140, 1152, 3.4, 47, o); [steel(g, vloei([(838, 1136), (850, 1134+2*i), (862, 1138+3*i)], 4), 1.2, .8, 47, mat=o) for i in range(2)]
    beide_(g, C, kant); g.knop(C, 1137, 3.4, 'k2.6+3.4', 47, o); tros(g, C, 1140, 1153, 3.6, 47, o); plaat_(g, (828, 1108.6, 2*C-828, 1123.4), 50.4, 1, gr); roset_(g, C, 1116, 6, 50.6, o, 8); kern_(g, box(826, 0, 2*C-826, 47), 1131, 1156, m); rand_(g, (827, 1155, 2*C-827, 1262), 'r2+2.4 r2-1.4 r1.6+1 k2-3', 47, 1, m); plaat_(g, box(826, 1154, 2*C-826, 1260).difference(box(835.6, 1162, 2*C-835.6, 1261)), 47, 12, m); kralen(g, [(831, 1258), (831, 1158.6), (2*C-831, 1158.6), (2*C-831, 1258)], 5, 1.6, 1.2, 48, o)
    nis_(g, 835.6, 2*C-835.6, 1162, 1260, 20, 36); romp(g, V, [(0, 1259), (3, 1260), (3, 1262.6), (1, 1263.4), (4, 1265), (4, 1267), (3, 1268), (3, 1284.6), (6, 1286), (6, 1289), (8, 1291), (8, F)], m, 5); paneel(g, (872, 1270, 897, 1282.4), 53, m, ZWARTMARMER, 'r1.2+1.2 k1-1')
    hek_11(g, C)


def hoek_11(h, m, o, gr):
    """De afgeschuinde hoek: een paneel met een kandelaberornament, een klein paneel in het fries en een voluut op het dek."""
    L = 53.7; c = L/2; plaat_(h, (0, 1131, L, 1260), 0, 6, m); rand_(h, (4, 1135.6, L-4, 1257), 'r2+1.4 k2-1.4', 0, 1, m); paneel(h, (9.6, 1140.6, L-9.6, 1252), 0, m, gr, 'r1.6+1.6 k1.4-1.6'); kandelaber(h, c, 1146, 1249, 26, .6, o, 34)
    paneel(h, (3, 1108.6, L-3, 1123.4), 0, m, gr, 'r1.2+1.2 k1-1'); arabesk_(h, c, 1116, L-12, 10.6, .6, o); P = [(-31, 1069.4), (-18, 1069.4), *vloei([(-16, 1071), (-13.6, 1077), (-8, 1083), (0, 1086.4)], 5), (2, 1088), (2, 1090.4), (-12, 1090.4)]; balk(h, c-9, c+9, P, m)
    op_schuin(h, (c-9, 1), (c+9, 1), lambda k: blad_op(k, 9, 1071, 1089, 17, 0, 5, o), 0, 18, 1090, (0, -1.02)); [op_schuin(h, p, q, lambda k: (krul_om(k, 11 if s < 0 else 25, 1076.6, 5.6, -s, 90, 1.8, .28, None, 0, o), krul_om(k, 27 if s < 0 else 9, 1086, 3, s, 90, 1.4, .32, None, 0, o)), 0, 36) for s, p, q in ((-1, (c-9.2, -33), (c-9.2, 3)), (1, (c+9.2, 3), (c+9.2, -33)))]


def hek_11(g, C):
    """Het gesmede hekje voor het vuur."""
    u, y = 44, IJZER; steel(g, [(836, 1223.4), (2*C-836, 1223.4)], 1.1, 1.1, u, mat=y); steel(g, [(836, 1257.6), (2*C-836, 1257.6)], 1.3, 1.3, u, mat=y); steel(g, [(836, 1241), (2*C-836, 1241)], .9, .9, u, mat=y); bol(g, C, 1221.6, 2.4, 3, hoog=2.4, uit=u, mat=y)
    [steel(g, [(x, 1257), (x, a)], .9, .9, u, mat=y) for x, a in ((836.6, 1223), (2*C-836.6, 1223), (C, 1221))]
    def helft():
        for x, s in ((844, -1), (C-8, 1)): krul_om(g, x, 1231, 6, s, 90, 1.8, .24, None, u, y); krul_om(g, x, 1236.4, 3, -s, 270, 1.2, .3, None, u, y); steel(g, vloei([(x+s*6, 1231), (x+s*7.4, 1236), (x+s*2, 1241)], 4), .8, .8, u, mat=y)
        for i in range(4):
            x = C-6-12*i; krul_om(g, x, 1247, 4, 1 if i % 2 else -1, 90, 1.5, .26, None, u, y); krul_om(g, x, 1253.4, 3, -1 if i % 2 else 1, 270, 1.3, .3, None, u, y); steel(g, vloei([(x+4, 1247), (x+5, 1251), (x+3, 1254)], 4), .7, .7, u, mat=y); steel(g, vloei([(x-4, 1247), (x-5, 1251), (x-3, 1254)], 4), .7, .7, u, mat=y); bloemblad(g, x, 1243, 5, 3, 0, 1.4, u, .7, y); steel(g, [(x-6, 1257), (x-6, 1242)], .7, .7, u, mat=y); bol(g, x-6, 1241, 1.6, 2, hoog=1.6, uit=u, mat=y)
    beide_(g, C, helft)


# ---- Figuur 4: het ontwerp van den schrijver ----
def fig_4a(g):
    """Een schouw van wit marmer en brons, met gele en groene steen ingelegd; de haard staat gebogen naar voren."""
    C, m, br, gl, gr = 214.5, MARMER, BRONS, GEELMARMER, GROENMARMER; U = 48; V = om(C, [(C-118, 0), (C-118, 71), (C-102, 83)])
    romp(g, V, [(0, 433), (0, 436), (-2, 436.6), (-2, 439.4), (-4, 440), (-5, 441.6)], m, 4, lijf=V); koord_(g, V, -2, 438, 1, 3.6, br); B = om(C, [(131, 0), (131, 40), (139, U)])
    kern_(g, Polygon(B).difference(box(145.4, -9, 2*C-145.4, U+9)), 441, 570, m); gat = Polygon([(C-52, 571), *kring(C, 541, 52), (C+52, 571)]); plaat_(g, box(144.6, 441, 2*C-144.6, 570).difference(gat), U, 14, m); [plaat_(g, (a, 443, a+3.6, 547.4), U+.5, 1, gr) for a in (143.2, 2*C-146.8)]; tanden_(g, B[1:-1], 0, 443, 446.6, 5.6, 3, mat=br)
    paneel(g, (143, 448, 2*C-143, 465), U, m, gr, 'r1.4+1.6 k1.4-1.6'); beide_(g, C, lambda: beeld_48(g, (144, 449, 212, 464), stoet_4, .4, U+.4, 1, br, 1.6, .4, 1, 0, None, B_87)); roset_(g, C, 456.6, 6, U+.5, br, 8)
    g.lijst([(C-52, 548), *kring(C, 541, 52), (C+52, 548)], [(0, -8), (0, 1), (2, 2.4), (3, 1), (9.6, 1), (10.6, 3), (12.6, 3), (13, -1)], U, 0, m, 9); plaat_(g, Point(C, 541).buffer(61.2, quad_segs=24).difference(Point(C, 541).buffer(55.4, quad_segs=24)).intersection(box(0, 0, 999, 547)), U+1.4, 1, gr); kralen(g, kring(C, 541, 58.4, 179, 1), 5.6, 1.9, 1.7, U+1.4, br); waaier_(g, C, 482, 18, 6, U+3, br, (-46, -23, 0, 23, 46)); [krul_om(g, C+s*5, 484, 4, s, 90, 1.4, .36, None, U+3, br) for s in (-1, 1)]
    # de bronzen haard
    ij = kring(C, 541, 36); plaat_(g, Polygon([(C-54, 571), *kring(C, 541, 54), (C+54, 571)]).difference(Polygon([*ij, (C+36, 571), (C-36, 571)])), U-9, 5, gl); g.lijst([(C-36, 570), *ij, (C+36, 570)], [(0, -6), (0, 1), (1.6, 2), (3.4, 1), (4, -2)], U-9, 0, br, 5); nis_(g, C-36, C+36, 505, 570, 14, U-14)
    [g.knop(C+s*x, y, 2.6, 'k2.2+2.6', U-9, br) for s in (-1, 1) for x, y in ((45, 531), (38, 515), (26, 502.6), (9.6, 496), (45, 560))]; rooster = lambda r0, r1: Polygon([(x, 35+(541-y)) for x, y in kring(C, 541, r1)]+[(x, 35+(541-y)) for x, y in kring(C, 541, r0)[::-1]])
    for r0, r1, y0, y1, k in ((37, 40, 531, 534, br), (37, 40, 538, 541, br), (36, 41, 545, 548.6, br), (36.6, 39, 549, 560, m), (36.6, 39.4, 560, 569.6, ZWARTMARMER), (0, 36.6, 562, 564, IJZER)): kern_(g, rooster(max(r0, .1), r1), y0, y1, k)
    for t in range(0, 181, 20): a = math.radians(t); gedraaid(g, C+38.4*math.cos(a), 35+38.4*math.sin(a), [(1.2, 531), (1.2, 546)], mat=br)
    [bol(g, C+x, y, 2.4, 2.4, hoog=2.4, uit=74, mat=br) for y in (532.4, 539.4) for x in (-6, 0, 6)]; gedraaid(g, C, 74.4, [(5, 549), (5, 551), [(4, 552), (1.6, 556), (1.4, 559)], (4, 561), (5, 566), (3, 569)], mat=br); [blok_hout(g, C-26+4*i, C+22-3*i, 38+9*i, 560-5*i, 4) for i in range(3)]
    kern_(g, om(C, [(116, 0), (116, 42), (138, 64)]), 570, 580, m)
    def kant():
        rand_(g, Point(161.4, 480).buffer(14.6, quad_segs=16), 'r2.4+2 r1.2-1 k1-1', U, 1, br); plaat_(g, Point(161.4, 480).buffer(10.4), U+.5, 1, gl); [steel(g, p, 1.4, 1.4, U+1.2, mat=br) for p in ([(156, 487), (156, 473)], [(156, 473), (167, 487)], [(167, 487), (167, 473)])]
        [g.knop(141, 446+10.9*i, 1.6, 'k1.4+1.6', U, br) for i in range(9)]; omtrek(g, 145, 163, -U-8, -U+4, [(2, 547), (2, 549.4), (0, 550), (0, 561), (1.6, 562), (3.4, 566), (3.4, 570)], mat=m); op_schuin(g, (122.6, 39.6), (141, 58), pijler_4, 0, 26)
    beide_(g, C, kant)


def stoet_4(k):
    """De halve stoet van kinderen tusschen ranken in het fries."""
    [kind(k, x, y, h, s, 2.4) for x, y, h, s in ((154, 453, 11, 1), (170, 452.4, 11.4, 1), (186, 453, 11, -1), (202, 452.4, 11.4, -1))]; [k.streng(vloei(p, 5), 2.2, 1.8, .8, 1) for p in ([(145, 460), (152, 455), (160, 460), (168, 463)], [(162, 452), (170, 458), (178, 454), (184, 460)], [(186, 460), (194, 454), (202, 460), (211, 455)])]


def pijler_4(h):
    """De pilaster op den afgeschuinden hoek: een voetstuk, een ingelegde schacht, een console en een gevleugeld beeld onder het dekblad."""
    m, br, c = MARMER, BRONS, 13; plaat_(h, (c-6.6, 498, c+6.6, 552), 0, 14, m); paneel(h, (c-5.6, 503, c+5.6, 549), 0, m, GROENMARMER, 'r1+1.2 k1-1.2'); kandelaber(h, c, 505, 547, 7.6, .5, br, 15)
    omtrek(h, c-11, c+11, -3, 14, [(2, 550), (2, 552.4), (0, 553), (0, 562), (1.6, 563), (4, 567), (4, 570)], mat=m); omtrek(h, c-9, c+9, -8, 12, [(3, 479.6), (3, 482), [(2, 483), (0, 485)], (-2, 486)], mat=m)
    balk(h, c-6.4, c+6.4, [(-12, 485), (8, 485), *vloei([(8, 487), (7, 492), (2, 497), (0, 502)], 4), (-12, 502)], m); [krul_om(h, c+s*4.4, 489, 3.4, s, 90, 1.5, .34, None, 8, br) for s in (-1, 1)]; waaier_(h, c, 501, 11, 5, 3, br, (-24, 0, 24))
    # de griffioen: borst, hals, kop met snavel en ooren, en twee vleugels
    balk(h, c-4.4, c+4.4, [(-12, 442), (14, 442), *vloei([(17, 446), (21, 452), (17, 458), (17, 466), (13, 474), (8, 480)], 4), (-12, 480)], m); bol(h, c, 467, 7.6, 9, hoog=9, uit=11, mat=m); [bol(h, c+s*4.4, 476, 3.4, 4.6, hoog=8, uit=8, mat=m) for s in (-1, 1)]; bol(h, c, 452, 6, 6.6, hoog=8, uit=17, mat=m); balk(h, c-1.6, c+1.6, [(22, 449.4), *vloei([(26, 450), (30, 453), (30.4, 458), (28.6, 460.4)], 4), *vloei([(27, 457), (24, 456.4), (22, 456)], 3)], br); [bol(h, c+s*4, 450.6, 1.3, 1.3, hoog=1.6, uit=22.6, mat=ZWARTMARMER) for s in (-1, 1)]
    [bloemblad(h, c+s*4.6, 448.6, 8, 3.4, s*24, 2, 16, .6, m) for s in (-1, 1)]; [bloemblad(h, c+s*k, 457+3*i, 6, 5, 180+s*k*4, 2, 19-1.6*i, .6, m) for i in range(5) for s, k in ((-1, 2.6), (1, 2.6))]; [bloemblad(h, c+s*(6+i), 474-1.8*i, 31-3.4*i, 6.6, s*(14+17*i), 2.8, 8-1.4*i, .5, m) for i in range(5) for s in (-1, 1)]; [bloemblad(h, c+s*(6+i), 472-1.8*i, 17-2*i, 5, s*(20+17*i), 2.4, 10.4-1.4*i, .5, m) for i in range(4) for s in (-1, 1)]


def grond_(g, P, uit=0, m=BAK):
    """Een doorgesneden muur in plattegrond P, als metselwerk van uit tot aan den vloer."""
    x0, a, x1, b = P.bounds; g.baksteen((x0, a, x1, b), round((b-a)/5), 12, uit=uit, voeg=.6, diep=uit, mat=m, buiten=P); plaat_(g, P.buffer(-.5, join_style=2), uit-.8, uit-1, MORTEL)


def fig_4b(g):
    """De plattegrond: afgeschuinde pijlers, de nis en de gebogen haard."""
    C, m = 215.5, MARMER; w = [(95, 612.6), (95, 608), (139.4, 608), (139.4, 645), (157, 645), (157, 597), (C+1, 597), (C+1, 602), (162, 602), (162, 652), (150, 652), (141, 661), (127, 649), (131.4, 643), (131.4, 612.6)]; W = unary_union([Polygon(w), Polygon([(2*C-x, y) for x, y in w])])
    plaat_(g, Polygon(om(C, [(97, 612.8), (97, 684), (113, 696)])), 0, 3, N); plaat_(g, box(160, 600, 2*C-160, 652), 0, 3, N); grond_(g, W, 16)
    voet = Polygon(om(C, [(125.6, 612.8), (125.6, 642), (118, 653), (140, 671), (151, 661), (168, 661), (168, 647.6), (160, 647.6)])).buffer(0); marmer = voet.intersection(box(0, 612.8, 169, 700)).union(voet.intersection(box(2*C-169, 612.8, 2*C, 700))); plaat_(g, marmer.difference(W.buffer(.2)).difference(unary_union([box(139.4, 600, 157, 645), box(2*C-157, 600, 2*C-139.4, 645)])), 11, 11, m); [plaat_(g, d, 13, 13, m) for d in delen(marmer.buffer(-3.4, join_style=2).difference(W.buffer(.2)).difference(unary_union([box(139, 600, 157.4, 645.4), box(2*C-157.4, 600, 2*C-139, 645.4)])))]
    kr = lambda r: [(x, 648+(648-y)) for x, y in kring(C, 648, r)]; plaat_(g, Polygon(kr(40)+kr(36.6)[::-1]), 9, 9, BRONS); plaat_(g, Polygon(kr(38.8)+kr(37.8)[::-1]), 11, 11, BRONS); [plaat_(g, (x, 602, x+1.6, 648), 9, 9, BRONS) for x in (178, 2*C-179.6)]; plaat_(g, (178, 602, 2*C-178, 604), 9, 9, BRONS); plaat_(g, Polygon(kr(36.4)), 2, 2, IJZER); plaat_(g, (180, 604.4, 2*C-180, 648), 2, 2, IJZER); [plaat_(g, (180, 611+7*i, 2*C-180, 613+7*i), 3.4, 2, IJZER) for i in range(6)]
    [plaat_(g, (C+t, 685.6, C+t+5, 689.6), 12, 12, BRONS) for t in (-9, -2.5, 4)]


# ---- Figuur 5 ----
def fig_5(g):
    """De hooge marmeren schouw met een portret in het penant, een uurwerk op het blad en vaasvormige zuilen."""
    C, F, m, r, z, br, gr = 562, 1013, MARMER, ROODMARMER, ZWARTMARMER, BRONS, GRIJSMARMER; Uw, Uo = 14, 40
    # het rugstuk met zijn omtrek, dan het vlak van het penant
    K = [(404, 460), *vloei([(406, 463), (400, 474), (398, 484), (404, 490), (408, 488)], 4), (408, 494), (398, 495), (399, 505), *vloei([(399, 505), (398, 512), (403, 517)], 4), (404, 520), (404, 684), (397, 691), *vloei([(397, 691), (404, 700), (401, 713), (394, 724), (396, 733), (404, 734)], 4), (404, 742), (394, 745), *vloei([(394, 746), (401, 754), (398, 764), (391, 772), (396, 781)], 4), (404, 782)]
    plaat_(g, Polygon(om(C, K)), Uw-6, Uw-6, m); [[krul_om(g, C+s*(x-C), y, q, -s if k else s, 90, 1.7, .28, None, Uw-6, m) for s in (-1, 1)] for x, y, q, k in ((407, 483, 5, 0), (402.6, 511, 3.6, 0), (403, 728, 6.6, 0), (399, 748, 4, 0), (398, 773, 6.4, 0))]; kern_(g, box(416, 0, 2*C-416, Uw), 464, 782, m)
    V = om(C, [(414, 0), (414, Uo+12), (436, Uo+12), (436, Uo)]); V0 = om(C, [(414, 0), (414, Uo+12)]); romp(g, V0, [(30, 434), (30, 437), [(29, 438), (24, 441)], (23, 441.6), (23, 444), (18, 444.6), (18, 449.6), (12, 450), (12, 457), (8, 457.6), (8, 459.4), [(7, 460), (1, 465)], (0, 465.4)], m, 6); tanden_(g, V0, 12, 450.8, 456.4, 5.8, 3, mat=m)
    kern_(g, V0, 465, 506, m); romp(g, V0, [(2, 489.4), (3, 491), (3, 494), (1.6, 495), (1.6, 500), (3, 501), (3, 504), (0, 506)], m, 2, 0); u = Uo+12; paneel(g, (497, 469, 2*C-497, 487.6), u, m, z, 'r1.6+2 k1.4-1.4'); [krul_om(g, C+s*x, y, 4, s*k, b, 1.4, .36, None, u+2, br) for s in (-1, 1) for x, y, k, b in ((8, 470, 1, 90), (8, 487, 1, 270), (63, 470, -1, 90), (63, 487, -1, 270))]; waaier_(g, C, 478, 9, 4, u+1, br, (0, 60, 120, 180, 240, 300))
    def boven():
        paneel(g, (438, 469, 452, 487.6), u, m, r, 'r1.4+1.6 k1.4-1.4'); paneel(g, (456, 469, 494, 487.6), u, m, r, 'r1.4+1.6 k1.4-1.4'); arabesk_(g, 475, 478.4, 32, 13, u+.5, br); g.knop(445, 478.4, 4, 'r1+1.4 k2.4+1', u+.4, br); zuil_5(g, 446, Uo-2, m, r, br)
        paneel(g, (456, 749.6, 526, 771.6), Uw, m, z, 'r1.6+1.6 k1.4-1.4'); [arabesk_(g, x, 760.6, 30, 15, Uw+.5, br) for x in (474.4, 508)]
        # losse slingers langs de lijst
        steel(g, [(468, 540), (468, 672)], .9, .9, Uw+1, mat=br); roset_(g, 468, 526, 7, Uw, br, 7); roset_(g, 474.6, 537, 6, Uw, br, 6); tros(g, 468, 562, 590, 6, Uw, br); [bloemblad(g, 468, 621, 13, 6, a, 3, Uw+1, .6, br) for a in (45, 135, 225, 315, 0, 90, 180, 270)]; tros(g, 468, 652, 680, 6, Uw, br)
        rand_(g, affinity.scale(Point(477, 712).buffer(1, quad_segs=16), 11, 15), 't3+3 k2-1', Uw, 1, m); plaat_(g, affinity.scale(Point(477, 712).buffer(1, quad_segs=16), 5.4, 9), Uw+.4, 1, r); golf_(g, (538, 522, 506), 714, 6, Uw, br)
        festoen(g, 540, 516, 487, 526, 10, 6, Uw+3, br); steel(g, vloei([(487, 524), (478, 527), (474, 536), (484, 534), (496, 535)], 4), 1.6, .8, Uw+2, mat=br); [bloemblad(g, C-14, 536, l, 6, a, 3, Uw+3, .6, br) for l, a in ((20, -60), (24, -84), (20, -112), (14, -140))]; krul_om(g, C-16, 515, 5, -1, 90, 1.5, .34, None, Uw+4, br)
    beide_(g, C, boven); kop(g, C, 527, 24, Uw+4, 'golf', br, .3)
    # het portret
    oor = lambda d, e: Polygon([(C-d, 621-d+e), (C-d+e, 621-d+e), (C-d+e, 621-d), (C+d-e, 621-d), (C+d-e, 621-d+e), (C+d, 621-d+e), (C+d, 621+d-e), (C+d-e, 621+d-e), (C+d-e, 621+d), (C-d+e, 621+d), (C-d+e, 621+d-e), (C-d, 621+d-e)]); plaat_(g, oor(83, 11).difference(Point(C, 621).buffer(68)), Uw+2.4, 3, m); rand_(g, oor(83, 11), 'r1.6+2 k1.6-1', Uw+2.4, 1, m); rand_(g, oor(74.6, 11).union(Point(C, 621).buffer(1)), 'r1+1 k1-1', Uw+2.4, 1, z); rand_(g, Point(C, 621).buffer(75.4, quad_segs=26), 'r1.4+3 k2.4+1.4 r1-1 k3-2.4', Uw+2.4, 1, br); plaat_(g, Point(C, 621).buffer(68.4, quad_segs=24), Uw+.6, 2, gr)
    [g.knop(C+s*60, 621+t*60, 3, 'k2.4+2.4', Uw+2.4, br) for s in (-1, 1) for t in (-1, 1)]; [plaat_(g, (a, b, c, d), Uw+6.4, 6, br) for a, b, c, d in ((C-5, 542, C+5, 555), (C-5, 687, C+5, 700), (482, 616, 495, 626), (2*C-495, 616, 2*C-482, 626))]; beeld_48(g, (494, 556, 630, 689), portret_5, .7, Uw+.6, 1.4, m, 2.4, .6, 1, 0, box(480, 540, 645, 700).difference(Point(C, 621).buffer(66.4, quad_segs=24)), B_87); kop(g, C, 588, 30, Uw+18, 'leeg', m, .4, 0); g.samen(lambda: [bloemblad(g, C+x, 600+abs(x)*-.5, l, 6.4, 180-x*.6, 5, Uw+17, .6, m) for x, l in ((-9, 40), (-6, 47), (-3, 44), (0, 36), (3, 44), (6, 47), (9, 40))]); kop(g, C, 706, 12, Uw+3, 'golf', br)
    # de band met het uurwerk
    P = om(C, [(416, 0), (416, Uw)]); romp(g, P, [(6, 736), (6, 738), (4, 739), (4, 742), (7, 743), (7, 745), (1, 747)], m, 3, 0); romp(g, P, [(1, 773), (3, 775), (3, 782)], m, 3, 0); uurwerk_5(g, C, Uw, m, z, br, r)
    # het schoorsteenblad met triglyphen
    V = om(C, [(412, 0), (412, Uo+6)]); romp(g, V, [(4, 781.4), (8, 782), (8, 784), [(6, 786), (6, 789), (12, 794)], (16, 795), (16, 798), (14, 799), (13, 802), (6, 802.6), (6, 809), (3, 809.6), (3, 811.6), (0, 812), (0, 833), (3, 833.6), (3, 837), (0, 838), (0, 843.6)], m, 6); u = Uo+6
    for i in range(4):
        x = 446+33.2*i
        def vak(): plaat_(g, (x-6.6, 803, x+6.6, 833), u+2, 3, m); [plaat_(g, (x-6+4.2*k, 812, x-2.8+4.2*k, 832), u+3.4, 2, m) for k in range(3)]; [bol(g, x-4.4+4.4*k, 806, 1.4, 1.4, hoog=1.4, uit=u+2, mat=br) for k in range(3)]; plaat_(g, (x-6.6, 838.6, x+6.6, 843), u+2, 2, m)
        beide_(g, C, vak)
        if i < 3: beide_(g, C, lambda: (paneel(g, (x+9.4, 813.4, x+23.8, 831.4), u, m, z, 'r1.4+1.4 k1.2-1.2'), g.knop(x+16.6, 822.4, 4.6, 'r1+1.4 k3+1', u+.4, br)))
    paneel(g, (C-7.2, 813.4, C+7.2, 831.4), u, m, z, 'r1.4+1.4 k1.2-1.2'); g.knop(C, 822.4, 4.6, 'r1+1.4 k3+1', u+.4, br)
    # de onderbouw
    kant_ = [(396, 843.6), *vloei([(395, 845), (387, 854), (387, 872), (395, 895), (401, 920), (399, 940)], 5), (394, 942), (394, 951), (396, 951.6), (396, 985), (420, 985), (420, 843.6)]; [plaat_(g, [(C+s*(x-C), y) for x, y in kant_], Uw-2, Uw-2, m) for s in (-1, 1)]; [krul_om(g, C+s*(401-C), 851, 6.6, -s, 90, 1.7, .28, None, Uw-2, m) for s in (-1, 1)]
    gat = Polygon([(C-54, 986), *kring(C, 941, 54), (C+54, 986)]); plaat_(g, box(410, 843, 2*C-410, 986).difference(gat), 26, 26, m); rand_(g, (480.6, 862, 2*C-480.6, 1000), 'r1.4+1.6 k1.6-1', 26, 1, m)
    g.lijst([(C-54, 984), *kring(C, 941, 54), (C+54, 984)], [(0, -8), (0, 1), (2, 2.4), (6, 2.4), (7, 1), (19, 1), (20, 3), (23, 3), (24, -2)], 26, 0, m, 9); hoek_ = Polygon([(485, 866), (C-8, 866), *[p for p in kring(C, 941, 78, 96, 163)], (485, 918)]).buffer(0)
    def onder():
        rand_(g, zacht(hoek_.buffer(-1), 2.6), 'r1.2+1.4 k1-1.4', 26, 1, m); plaat_(g, hoek_.buffer(-3), 26.4, 1, r); [bloemblad(g, 494, 874, l, 7, a, 3, 26.4, .6, br) for l, a in ((22, 100), (26, 128), (24, 160))]; roset_(g, 495, 875, 6, 27, br, 6)
        for t in range(172, 95, -15): a = math.radians(t); X, Y = C+67*math.cos(a), 941-67*math.sin(a); paneel(g, affinity.rotate(box(X-6.6, Y-5, X+6.6, Y+5), 90-t, (X, Y)), 27, m, r, 'r1+1.2 k.8-1'); roset_(g, X, Y, 3.6, 27.6, br, 6)
        term_5(g, 446, 26, m, r, br); balk(g, 410, 484, [(20, 942), (29, 942), (29, 951), (20, 951)], m); paneel(g, (465, 848, 478, 938), 26, m, gr, 'r1.4+1.4 k1.2-1.4'); paneel(g, (465, 954, 478, 982), 26, m, gr, 'r1.4+1.4 k1.2-1.4')
        kern_(g, box(410, 0, 500, 34), 984, 990, m); kern_(g, box(405, 0, 504, 44), 990, 998.4, m); [krul_om(g, 507+3.4, 936, 4, -1, 90, 1.4, .34, None, 20, br)]
    beide_(g, C, onder); kop(g, C, 854, 18, 28, 'blad', br); [bloemblad(g, C+s*6, 860, l, 6, s*a, 3, 28, .6, br) for s in (-1, 1) for l, a in ((18, 60), (16, 96), (12, 130))]; plaat_(g, [(C-6, 866), (C+6, 866), (C+4.6, 886), (C-4.6, 886)], 31, 8, m)
    romp(g, om(C, [(400, 0), (400, 50)]), [(1, 998), (1, 1001), (-1, 1002), (-1, 1006), (1, 1007), (3, 1009), (3, F)], m, 5)
    # de haard: een bronzen boogveld boven een bak met een spijltje
    nis_(g, C-54, C+54, 887, 998, 20, 12); g.lijst([(C-54, 941), *kring(C, 941, 54), (C+54, 941)][1:-1], [(-6, -3), (-6, 1), (-4, 2.4), (-2, 1), (0, 1), (0, -3)], 18, 0, br, 6); kern_(g, box(C-54, 12, C+54, 21), 943, 950, br); kern_(g, box(C-52, 12, C+52, 19), 951, 954.6, br)
    steel(g, [(C, 942), (C, 893)], 1.8, 1.6, 17, mat=br); rand_(g, Point(C, 918).buffer(8.4, quad_segs=14), 't2.4+2', 17, 2, br); [plaat_(g, Point(C+x, y).buffer(3), 19, 3, br) for x, y in ((-12, 918), (12, 918), (0, 906), (0, 930))]; roset_(g, C, 918, 5, 19, br, 6); [krul_om(g, C+s*x, y, q, k*s, 90, 1.7, .28, None, 17, br) for s in (-1, 1) for x, y, q, k in ((9, 936, 5.4, 1), (18, 938, 3.6, -1), (44, 936, 5, -1), (38, 939.6, 3, 1))]
    P = [(1.6, 498), (1.6, 503), (3, 505), (1.6, 508), (3.4, 512), (3.4, 516), (1.4, 520), (2, 526), (3.6, 545), (1.8, 552), (3, 555), (3, 558), (1.6, 559)]; w = Bouw(); w.X = 9e3; h = Gevel(w, g.H); gedraaid(h, 0, 0, [(a, g.H-(C-500)+(x-498)) for a, x in P], mat=br); [g.b.d.append({'g': json.loads(json.dumps(w.d)), 'm': [0, 0, s, C-s*62, 0, 1, 0, -18, 1, 0, 0, g.H-969]}) for s in (1, -1)]
    balk(g, C-52, C+52, [(-2, 984), (24, 984), (24, 998), (-2, 998)], m); [blok_hout(g, C-34+5*i, C+30-4*i, 2+7*i, 982-6*i, 5) for i in range(2)]


def zuil_5(g, c, u, m, r, br):
    """De gecanneleerde zuil op een vaas, die weer op een beker staat."""
    omtrek(g, c-13, c+13, -u-13, -u+13, [(2, 506), (2, 509), (0, 510)], mat=m); gedraaid(g, c, u, [(12, 509), [(12, 511), (9.6, 520), (8.6, 530)], ('t', 530.6, 534, 10), (8.6, 534.6), (8.6, 612), ('t', 612.6, 616, 11), (9, 617), [(9, 618), (11.4, 632), (10.4, 637)], (11.6, 638), (11.6, 640), (9, 641), (9, 642.6)], mat=m)
    for a in range(0, 360, 90): rondom_as(g, c, u, a+45, lambda: krul_om(g, c, 514, 4.6, 1, 90, 1.5, .34, None, u+13, br)); rondom_as(g, c, u, a, lambda: waaier_(g, c, 530, 15, 6.6, u+8.4, br, (-18, 0, 18)))
    for a in range(0, 360, 20): rondom_as(g, c, u, a, lambda: steel(g, [(c, 611), (c, 536)], 1.2, 1.2, u+8.2, mat=r))
    for a in range(0, 360, 45): rondom_as(g, c, u, a, lambda: bloemblad(g, c, 637, 19, 7, 0, 2, u+9.6, .6, br))
    gedraaid(g, c, u, [(6, 642), (12, 643), (12, 645), (10, 646), [(11, 648), (15, 653), (15.4, 657), (12, 667), (6.6, 674)], (7, 675), (7, 677), (5, 678), (5, 682), (7, 683), (7, 686), (9, 687), (16, 689), (16, 692), (11, 693.4), (11, 711)], mat=m)
    for a in range(0, 360, 45): rondom_as(g, c, u, a, lambda: g.knop(c, 654, 2.4, 'k2+2', u+14.6, br)); rondom_as(g, c, u, a+22.5, lambda: bloemblad(g, c, 674, 13, 5.4, 0, 2, u+7, .6, br)); a % 90 or rondom_as(g, c, u, a, lambda: festoen(g, c-7, 698, c+7, 698, 6, 2.4, u+10, br))
    gedraaid(g, c, u, [(11, 710.6), (12.6, 712), (12.6, 714), [(12.6, 715), (14, 720), (18, 726)], (19, 728), (19, 730.6), (17, 731.6), [(17, 733), (16, 742), (13.6, 750)], [(13.6, 750), (10, 758), (4.4, 762)], (4.4, 763), (8.4, 764), (8.4, 766), (4.4, 767), [(4.4, 768), (6, 771), (9, 773)], (9, 774)], mat=m)
    for a in range(0, 360, 60): rondom_as(g, c, u, a, lambda: (bloemblad(g, c, 726, 14, 7, 0, 3, u+11.4, .6, br), tros(g, c, 733, 746, 3.4, u+15.4, br))); rondom_as(g, c, u, a+30, lambda: steel(g, [(c, 757), (c, 749)], 2, 2.4, u+10, mat=m))
    omtrek(g, c-11, c+11, -u-11, -u+11, [(0, 773.6), (0, 775), (2.6, 776), (2.6, 782)], mat=m)


def term_5(g, c, u, m, r, br):
    """De naar beneden smaller wordende pilaster met een ionisch kapiteel, op een kan."""
    d = 22; omtrek(g, c-15, c+15, -u-d, -u+4, [(1, 843.6), (1, 846), (0, 847), (0, 850)], mat=m); omtrek(g, c-12, c+12, -u-d+2, -u+4, [(0, 849), (0, 860), (3, 862), (5, 866), (5, 870), (1, 873), (0, 877)], mat=m); [krul_om(g, c+s*13, 854.6, 5.4, s, 90, 1.8, .3, None, u+d-2, br) for s in (-1, 1)]; waaier_(g, c, 862, 13, 6, u+d-2, br, (-40, 0, 40)); tanden_(g, [(c-16.4, u+d+2.4), (c+16.4, u+d+2.4)], 0, 866, 869.6, 4, 1.2, mat=br)
    plaat_(g, [(c-11.6, 876), (c+11.6, 876), (c+7.4, 936), (c-7.4, 936)], u+d-3, d-1, m); rand_(g, [(c-9.6, 878.6), (c+9.6, 878.6), (c+6, 934), (c-6, 934)], 'r1.4+1.4 k1.2-1.4', u+d-3, 1, m); plaat_(g, [(c-6.8, 881.4), (c+6.8, 881.4), (c+3.4, 931.4), (c-3.4, 931.4)], u+d-2.6, 1, r); rand_(g, affinity.scale(Point(c, 897).buffer(1, quad_segs=12), 5, 6.6), 't1.6+1.8', u+d-2.4, 1, br); kandelaber(g, c, 884, 930, 9, u+d-2.4, br, 17)
    q = u+10; omtrek(g, c-9, c+9, -q-9, -q+9, [(1, 935.6), (1, 938), (-1, 939), (-1, 941)], mat=m); gedraaid(g, c, q, [(8, 940), ('t', 941, 946, 10.6), (7, 946.6), ('t', 947, 950.6, 9), (6, 951), [(7, 952), (13, 959), (13, 966), (7, 976)], (6, 977), ('t', 977.6, 981, 9), (7, 981.6), (8, 984)], mat=m)
    for a in range(0, 360, 45): rondom_as(g, c, q, a, lambda: bloemblad(g, c, 976, 21, 6, 0, 2, q+8.6, .6, br))
    omtrek(g, c-13, c+13, -q-13, -u+4, [(0, 983.6), (0, 986), (3, 988), (3, 991), (5, 992), (5, 998.4)], mat=m)


def portret_5(k):
    """De borst van den geleerde met baard en baret, de armen voor zich, rechts een globe."""
    C = 562; P = lambda *p: vloei(list(p), 6)
    k.vorm(Polygon(P((548, 600), (576, 600), (590, 604), (612, 612), (625, 628), (630, 660), (622, 690), (506, 690), (500, 664), (506, 636), (514, 612), (532, 604))), 12, 14); k.vorm(Polygon(P((541, 582), (538, 574), (550, 566), (562, 564), (575, 566), (587, 574), (583, 582), (571, 579), (552, 579))), 33, 6).bol(562, 567, 14, 9, 33).bol(562, 588, 14, 18, 17)
    k.streng(P((520, 616), (508, 640), (512, 664), (534, 676), (554, 672)), 21, 20, 4, 15).streng(P((608, 618), (622, 640), (614, 660), (590, 664), (572, 672)), 20, 19, 4, 14).bol(560, 674, 9, 6, 22).vorm(Polygon(P((548, 604), (577, 604), (572, 640), (562, 650), (552, 640))), 16, 6).streng(P((546, 606), (540, 636), (548, 668), (546, 688)), 9, 17, 4, 6).streng(P((578, 606), (584, 634), (572, 664), (578, 688)), 9, 17, 4, 6)
    k.bol(602, 682, 24, 20, 20); [k.groef(P(*p), 1.6, 1.8) for p in (((582, 676), (600, 668), (622, 674)), ((590, 664), (598, 682), (596, 690)), ((608, 663), (612, 678), (610, 690)))]; [k.groef(P(*p), 2.6, 2.2) for p in (((524, 622), (518, 640), (522, 656)), ((530, 612), (528, 632), (536, 652)), ((600, 620), (606, 636), (600, 650)), ((538, 660), (530, 668), (520, 666)), ((594, 612), (590, 634), (596, 648)))]


def uurwerk_5(g, C, u, m, z, br, r):
    """Het uurwerk tusschen twee pilastertjes onder een boogje."""
    kern_(g, box(C-27, u, C+27, u+18), 748, 782, m); plaat_(g, Point(C, 748).buffer(27, quad_segs=16), u+18, 18, m); g.lijst(kring(C, 748, 24), [(0, 0), (0, 2), (2, 3), (4, 2), (5, 0)], u+18, 0, m, 6); rand_(g, Point(C, 747).buffer(19, quad_segs=18), 'r1.4+3 k2.4-1 r1-1', u+18, 1, br); plaat_(g, Point(C, 747).buffer(15), u+18.6, 1, z); [plaat_(g, affinity.rotate(box(C-.8, 733.4, C+.8, 737.6), 30*i, (C, 747)), u+19.4, 2, m) for i in range(12)]; steel(g, [(C, 747), (C+1, 736)], .8, .6, u+19.4, mat=br); steel(g, [(C, 747), (C-7, 745)], .9, .6, u+19.4, mat=br)
    for s in (-1, 1): kapiteel_(g, C+s*23-4, C+s*23+4, u+20, 740, 750, m, 8, br); kern_(g, box(C+s*23-3.6, u, C+s*23+3.6, u+20), 749, 772, m); [steel(g, [(C+s*23-2+2*i, 771), (C+s*23-2+2*i, 751)], .7, .7, u+20, mat=r) for i in range(3)]; krul_om(g, C+s*33, 765, 6, s, 90, 1.8, .3, vloei([(C+s*28, 750), (C+s*29, 757)], 4), u+4, m); plaat_(g, Point(C+s*32, 765).buffer(6), u+4, 4, m)
    omtrek(g, C-28, C+28, -u-20, -u, [(1, 771.6), (1, 774), (3, 775), (3, 782)], mat=m); waaier_(g, C, 727, 9, 5, u+20, br, (-60, -30, 0, 30, 60))


# ---- Figuur 6: Boheemsch marmer in vier kleuren ----
def fig_6(g):
    """Een schouw in wit, blauwgrijs, rood en zwart marmer in een boognis, met een borstbeeld in een schelp."""
    C, F, m, gr, r, z = 908.6, 784, MARMER, GRIJSMARMER, ROODMARMER, ZWARTMARMER; Ua = 14
    # de wand met de bogen, die boven bij de plaat ophouden
    boven = box(792, 434, 2*C-792, 501); plaat_(g, (792, 434, 2*C-792, F), -14, 6, N, [box(869, 692, 2*C-869, F+1)]); plaat_(g, boven.difference(affinity.scale(Point(C, 501).buffer(1, quad_segs=30), 103, 112)), 0, 14, N); [plaat_(g, (a, 501, b, F), 0, 14, N) for a, b in ((792, 812), (2*C-812, 2*C-792))]
    ovaal = lambda a, b: [p for p in ((C-a*math.cos(t), 501-b*math.sin(t)) for t in (math.radians(2*i) for i in range(46)))]; zijde = lambda a, b: [p for p in ovaal(a, b) if p[1] > 434]
    def bogen():
        for a, b, w, q in ((104, 113, 3, 3), (97, 106, 2, 5), (90, 99, 2, 2)): P = zijde(a, b); plaat_(g, LineString(P).buffer(w, cap_style=2).intersection(boven), q, 12, N)
        [g.lijst(kring(838, 501, R), [(0, -2), (0, 1.4), (2, 2.4), (3, -2)], -13, 0, N, 3) for R in (13, 19)]
    beide_(g, C, bogen); plaat_(g, Point(C, 501).buffer(50).intersection(boven), -6, 9, N); [g.lijst(kring(C, 501, R), [(0, -2), (0, 1.6), (2, 3), (4, 1.6), (4.6, -2)], q, 0, m, 4) for R, q in ((31, 0), (39, -2), (46, -5))]
    k = Point(C, 501).buffer(31).intersection(boven); plaat_(g, k, -3, 3, gr); schelp_6(g, C, 501, 29, -3, 180, 0, 11, m); bol(g, C, 499, 8, 4.4, hoog=6, uit=-1, mat=m); [roset_(g, C+s*6, 455.6, 6, 1, m, 6) for s in (-1, 1)]; waaier_(g, C, 451, 15.6, 7, 0, m, (-44, -22, 0, 22, 44)); [waaier_(g, C+s*47.6, 499, 18, 7, -2, m, (-34, 0, 34)) for s in (-1, 1)]; [balk(g, a, b, P, N) for a, b in ((792, 812), (2*C-812, 2*C-792)) for P in ([(0, 655), (3, 655), (3, 658), *vloei([(4, 660), (9, 664)], 4), (9, 668), (5, 672), (5, 676), *vloei([(4, 680), (2, 686)], 4), (2, 692), (0, 692)], [(0, 756), (3, 756), (3, 760), *vloei([(4, 763), (8, 768)], 4), (8, 772), (10, 773), (10, F), (0, F)])]
    # de lijst en het middenstuk met de schelp
    V = om(C, [(792, 0), (792, 2), (852, 2), (852, Ua+4)]); plaat_(g, (812, 501, 2*C-812, 640), 0, 13, N, [Point(C, 562.6).buffer(29)]); romp(g, V, [(4, 501), (4, 505.6), (3, 506), (3, 508), (1, 510), (1, 514), (0, 514.6), (0, 520)], m, 3); plaat_(g, (866, 520, 2*C-866, 608), 3, 9, m, [Point(C, 562.6).buffer(26.6, quad_segs=20)]); plaat_(g, (868, 522, 2*C-868, 606), -5.8, 4, gr); oor = lambda a, b, c: Polygon(om(C, [(a, 604-c+4), (a, 594-c+4), (a+4, 594-c+4), (a+4, 536+c-4), (a, 536+c-4), (a, 524+c-4), (a+12, 524+c-4), (a+12, 528+c-4)])).union(Polygon(om(C, [(a+12, 604-c+4), (a+12, 524+c-4)])))
    rand_(g, oor(869, 0, 0).buffer(0), 'r1.6+2 k1.6-1.4 r1-1', 3, 1, gr); vier = box(880.4, 535, 2*C-880.4, 590.4); rond_ = Point(C, 562.6).buffer(27, quad_segs=20); plaat_(g, vier.difference(rond_), 3.6, 2, r); rand_(g, vier, 'r1.4+1.4 k1-1', 4, 1, m); schelp_6(g, C, 578, 41, -6, 212, -32, 13, m, rond_); rand_(g, rond_, 'r1.2+1.6 k1-1', 4, 1, m); borst_6(g, C, m)
    def kant():
        kapiteel_(g, 855.4, 865.6, Ua, 520, 540, m, 12, gr); kern_(g, box(856, 0, 865, Ua), 539, 601, r); omtrek(g, 855, 866, -Ua, 0, [(0, 600), (1, 601), (1, 604), (2.6, 605), (2.6, 609)], mat=m); rand_(g, (817.6, 526, 850, 641), 'r1.6+1.6 k1.6-1 r2.4+0 k1.6-1.4', 0, 1, m); plaat_(g, (824.6, 533, 843, 641), .3, 1, gr)
        # het gebroken fronton
        p = vloei([(846, 637), (858, 632), (872, 624), (886, 618.6), (897, 618)], 6); plaat_(g, LineString(p).buffer(2.6, cap_style=2), Ua+4, 14, m); kralen(g, p, 3.4, 1.2, 1.2, Ua+4, m); rand_(g, Point(840, 630.6).buffer(6.6, quad_segs=10), 't2+2', Ua+4, 14, m); roset_(g, 840, 630.6, 4.4, Ua+4, r, 6); krul_om(g, 893, 626, 5.4, -1, 90, 1.7, .3, None, Ua+4, m); [bloemblad(g, 899, 637, 13, 5, a, 3, Ua+4, .6, m) for a in (-88, -62, -36)]
    beide_(g, C, kant); [kern_(g, box(a, 0, 2*C-a, b), y0, y1, k_) for a, b, y0, y1, k_ in ((834, Ua+2, 637.6, 641.4, m), (852, Ua-2, 615, 638, gr))]; romp(g, om(C, [(850, 0), (850, Ua+2)]), [(4, 608.4), (4, 613), [(3, 614), (0, 616)]], m, 3); balk(g, C-8, C+8, [(0, 616), (Ua+9, 616), (Ua+8, 622), (Ua+4, 630), (Ua+2, 638.4), (0, 638.4)], m); [steel(g, [(C-4.4+4.4*i, 636), (C-4.4+4.4*i, 618)], 1.3, 1.3, Ua+6, mat=gr) for i in range(3)]
    # het schoorsteenblad, het fries en de zuilen
    U = 34; V0 = om(C, [(826, 0), (826, U)]); romp(g, V0, [(13, 641), (13, 644.6), [(12, 645.6), (9, 648)], (9, 649.4), (4, 650), (4, 654), (1.4, 655), (0, 656)], m, 5); V = om(C, [(826, 0), (826, U), (852, U), (852, U-10)]); kern_(g, V, 655, 679, m); plaat_(g, (853, 656.6, 2*C-853, 666), U-9.6, 1, gr); romp(g, V, [(3, 666.4), (3, 669), (1.4, 670), (1.4, 673), (.4, 674), (.4, 677), (0, 678)], m, 3, 0)
    beide_(g, C, lambda: golf_(g, (894, 880, 866), 661.2, 3.8, U-9, m)); roset_(g, C, 661.2, 4.4, U-9, m, 8)
    def zuil():
        c, u = 841, U-13; paneel(g, (829, 657.6, 850, 665.6), U, m, r, 'r1+1.2 k1-1'); kern_(g, box(826, 0, 852, 10), 678, 772, m); omtrek(g, c-10, c+10, -u-10, -u+10, [(1.6, 678), (1.6, 680.4), (0, 681)], mat=m); gedraaid(g, c, u, [(9, 680.6), [(9, 681), (7.6, 687), (7.2, 691)], ('t', 691.4, 694, 9), (7.2, 694.6), (8.4, 730), ('t', 731, 736, 10), (8.4, 736.4)], mat=m); gedraaid(g, c, u, [(7.6, 695), (8.9, 729.6)], mat=r)
        for a in range(0, 360, 45): rondom_as(g, c, u, a, lambda: bloemblad(g, c, 691, 12, 6, 0, 2.6, u+7.2, .8, gr)); a % 90 or rondom_as(g, c, u, a+45, lambda: krul_om(g, c, 684, 3.4, 1, 90, 1.3, .36, None, u+10, gr))
        gedraaid(g, c, u, [(8.6, 736), (8.6, 754)], mat=z); gedraaid(g, c, u, [(9, 753.6), (10.4, 754.4), (10.4, 756), [(10, 757), (9.4, 763), (5.6, 768)], (5.6, 769), (7.4, 770), (8.6, 772), (8.6, 773)], mat=m)
        for a in range(0, 360, 30): rondom_as(g, c, u, a, lambda: steel(g, [(c, 766), (c, 757.6)], 1.3, 2, u+7.4, mat=m)); a % 60 or rondom_as(g, c, u, a, lambda: roset_(g, c, 745, 4.4, u+8.4, m, 6))
        omtrek(g, 826, 852, -U, 0, [(0, 771.6), ('t', 772, 775, 1.4), (1, 775.4), (1, 777), (0, 777.6), (0, F)], mat=m); kern_(g, box(852, 0, 870, U-14), 772, F, m)
    beide_(g, C, zuil); kern_(g, box(852, 0, 866, U-15), 678, 772, m); kern_(g, box(2*C-866, 0, 2*C-852, U-15), 678, 772, m); kern_(g, box(864, 0, 2*C-864, U-15), 678, 698, m); g.lijst([(870, 772), (870, 697.4), (2*C-870, 697.4), (2*C-870, 772)], [(0, -8), (0, -1), (3, 0), (4, .6), (14, .6), (14.6, 2), (16, 2), (16.4, -4)], U-15, 0, z, 7)
    beide_(g, C, lambda: lauwer_(g, [(861, 768), (861, 688.4), (C, 688.4)], 6.4, 6.6, 3, U-14.4, m)); nis_(g, 870, 2*C-870, 697.4, F, 24, 6); kern_(g, box(852, 0, 2*C-852, U-16), 778, F, m)


def schelp_6(g, x, y, R, u, a0, a1, n, m, knip=None):
    """Een schelp van n bolle ribben."""
    for i in range(n):
        a = math.radians(a0+(a1-a0)*(i+.5)/n); w = R*math.radians(abs(a1-a0))/n; L = R if not knip else LineString([(x, y), (x+80*math.cos(a), y-80*math.sin(a))]).intersection(knip).length
        bol(g, x+L*.8*math.cos(a), y-L*.8*math.sin(a), w*.45, L*.19, L*.66, 90-math.degrees(a), w*.3, u, 0, m)


def borst_6(g, C, m):
    """Het borstbeeld op een voetstuk voor de schelp."""
    def lijf(k): k.vorm(Polygon(vloei([(C-6, 566), (C+6, 566), (C+13, 573), (C+15, 582), (C+7, 591), (C-7, 591), (C-15, 582), (C-13, 573), (C-6, 566)], 5)), 13, 9).vorm(box(C-4, 560, C+4, 570), 12, 5).streng(vloei([(C-12, 574), (C, 582), (C+12, 572)], 5), 4, 15, 2, 3).streng(vloei([(C-10, 580), (C, 587), (C+9, 581)], 5), 3, 14, 2, 2).bol(C-6, 577, 5, 4, 14).bol(C+6, 577, 5, 4, 14)
    beeld_48(g, (C-18, 558, C+18, 593), lijf, .5, 3, 1, m, 2, .5, 1, 0, None, B_87); kop(g, C, 554, 15, 10, 'golf', m); plaat_(g, affinity.scale(Point(C, 554).buffer(1), 6, 8), 10, 8, m); gedraaid(g, C, 10, [(7, 590), (7, 592), (4, 593), (4, 597), (6, 599)], mat=m); omtrek(g, C-9, C+9, -18, 0, [(0, 598.4), (1, 599), (1, 606), (2, 607), (2, 609)], mat=m)


# ---- Figuur 7: Saverne ----
def fig_7a(g):
    """Een schouw van wit marmer en brons met zware voluten op de afgeschuinde hoeken."""
    C, F, m, br = 216.6, 871, MARMER, BRONS; V = om(C, [(116.6, 0), (116.6, 19), (101, 35), (120, 56), (131, 45)])
    romp(g, V, [(0, 727), (0, 733), (-1, 734), [(-2, 735), (-4, 740)], (-5, 741), (-6, 741.4), (-6, 754), (-3, 754.6), (-3, 757), (-5, 758), (-5, 761)], m, 4, lijf=V); koord_(g, V, -1, 736, 1, 4, br); kern_(g, Polygon(om(C, [(122, 0), (122, 18), (131, 31), (140, 37), (146, 37), (146, 0)])[:6]), 760, F, m); kern_(g, Polygon([(2*C-x, u) for x, u in ((122, 0), (122, 18), (131, 31), (140, 37), (146, 37), (146, 0))]), 760, F, m)
    G = box(149, 775, 2*C-149, F+1); plaat_(g, box(136, 760, 2*C-136, F).difference(G), 37, 12, m); g.lijst([(149, F), (149, 775), (2*C-149, 775), (2*C-149, F)], [(0, -8), (0, -2), (3, -2), (4, 1), (5, 1.6), (10.4, 1.6), (11, 3), (12.4, 3), (13, -2)], 37, 0, m, 7); kralen(g, [(141.6, F-10), (141.6, 767.6), (2*C-141.6, 767.6), (2*C-141.6, F-10)], 5.4, 2.6, 1.9, 38.6, br)
    u = 45-6; [paneel(g, v, u, m, None, 'r1+1.2 k1-1') for v in ((134, 742.6, C-8.6, 753), (C+8.6, 742.6, 2*C-134, 753))]; beide_(g, C, lambda: [(roset_(g, x, 747.8, 4.6, u, br, 8), krul_om(g, x-6.4, 747.8, 3, -1, 90, 1.2, .4, None, u, br)) for x in (200.6, 186.8, 173, 159.2, 145.4)]); rand_(g, Point(C, 747.4).buffer(8, quad_segs=14), 't2+2.4 k1.6-1', u, 1, br); [steel(g, p, 1, 1, u+1, mat=br) for p in ([(C-3, 751), (C-3, 744)], [(C-3, 751), (C+3, 744)], [(C+3, 751), (C+3, 744)])]
    waaier_(g, C, 775, 11, 5, 40, br, (-40, 0, 40)); nis_(g, 149, 2*C-149, 775, F, 24, 25)
    def kant():
        op_schuin(g, (101, 35), (120, 56), console_7, 0, 28.3); op_schuin(g, (116.6, 19), (101, 35), lambda h: paneel(h, (6, 742.6, 16.4, 753), -6, m, br, 'r1+1.2 k1-1')); kern_(g, box(138, 0, 149.4, 42), F-9, F, m)
    beide_(g, C, kant); kern_(g, box(146, -24, 2*C-146, 30), F-1.4, F, N)


def console_7(h):
    """De voluut op den hoek: een groote krul boven, een kleine onder, en een mannenkop met acanthus op de voorkant."""
    m, br, c = MARMER, BRONS, 14.1; paneel(h, (4.6, 742.6, 23.6, 753), -6, m, br, 'r1+1.2 k1-1'); roset_(h, c, 747.8, 4, -4.8, m, 8); weg = vloei([(-13, 767), (-5.6, 778), (-7, 792), (-13, 808), (-18, 822), (-18, 834)], 6)
    pr = unary_union([Point(-14, 776).buffer(9.6, quad_segs=10), Point(-13.6, 835).buffer(8.4, quad_segs=10), LineString(weg).buffer(4.4), Polygon([(-23, 760.6), (-12, 760.6), (-8, 780), (-14, 806), (-20, 834), (-24, 842)]), box(-22, 760.6, -6.6, 770)]).buffer(-.4).buffer(.4).simplify(.1); balk(h, c-7, c+7, list(pr.exterior.coords)[:-1], m)
    for k, x in ((1, c-7.2), (-1, c+7.2)): op_schuin(h, *(((x, -30), (x, 0)) if k > 0 else ((x, 0), (x, -30))), lambda q: (krul_om(q, 16 if k > 0 else 14, 776, 8.6, k, 90, 1.9, .26, None, 0, m), krul_om(q, 16.4 if k > 0 else 13.6, 835, 7.4, -k, 270, 1.8, .28, None, 0, m), steel(q, [(30+w if k > 0 else -w, y) for w, y in weg[6:]], 1.2, 1.2, 0, mat=m)))
    op_schuin(h, (c-7.6, -1), (c+7.6, -1), lambda k: blad_op(k, 7.6, 762.6, 791, 15, 0, 5, br, omlaag=1), 0, 15.2, 791, (0, -.12)); op_schuin(h, (c-6, -12.6), (c+6, -12.6), lambda k: blad_op(k, 6, 808, 827, 11.4, 0, 3, br, omlaag=1), 0, 12, 827, (0, .24)); [bloemblad(h, c+s*4, 768, 9, 5, s*70, 2.4, -6, .6, br) for s in (-1, 1)]
    omtrek(h, c-9, c+9, 6.6, 34, [(-1, 841.4), (-1, 843), ('t', 843, 846.6, 1), (1, 847), (1, 852), (2.4, 853), (2.4, 856), (3.4, 857), (3.4, 861), (5, 862), (5, 871)], mat=m)


def fig_7b(g):
    """De plattegrond, met den muur, de nis en de twee afgeschuinde pijlers."""
    C, m = 216.6, MARMER; Mu = [box(99.4, 891.6, 2*C-99.4, 897.4)]; W = unary_union([Polygon([(142, 925), (148.6, 925), (148.6, 982), (143, 984), (124, 1004), (110, 992), (123, 978), (123, 957), (99.4, 957), (99.4, 951), (129, 951), (129, 980), (116, 992.6), (122.6, 998), (142, 978)]), box(142, 925, C+1, 931.4)]).buffer(0); W2 = affinity.scale(W, -1, 1, origin=(C, 0))
    plaat_(g, Polygon(om(C, [(116.6, 957.4), (116.6, 976), (101, 992), (120, 1013), (131, 1002)])), 0, 3, N); plaat_(g, (148, 931, 2*C-148, 984), 0, 3, N)
    for P in (Mu[0], W.union(W2)): grond_(g, P, 16)
    rand = Polygon(om(C, [(119, 957.4), (119, 977), (105, 992), (120.6, 1008.6), (132, 998), (150, 998)])); plaat_(g, rand.difference(W.union(W2).buffer(.2)).difference(box(129, 940, 2*C-129, 982.6)).difference(Polygon(om(C, [(123, 940), (123, 975), (129, 981), (142, 978)]))), 11, 11, m); [balk_plat(g, (a, y0, 2*C-a, y1), h, k_) for a, y0, y1, h, k_ in ((146, 983.4, 985.6, 13, m), (150, 986, 990.4, 12.4, m), (142, 991.4, 993, 13.4, m), (138, 996.8, 998, 13.4, m))]
    g.samen(lambda: [bol(g, 150+5.6*i, 988.4, 1.6, 1.6, hoog=1.8, uit=12.4, mat=BRONS) for i in range(round((2*C-300)/5.6)+1)]+[bol(g, 141+9*i, 995, 2.4, 1.4, hoog=1.8, uit=11, mat=BRONS) for i in range(round((2*C-282)/9)+1)])


def balk_plat(g, v, h, m): plaat_(g, v, h, 3, m)


# ---- De verdeelingen van een hoog penant ----
def penant_(g, x0, x1, top, vloer, wand, gaten=(), D=14, mat=N):
    """Een stuk wand met het vooruitspringende penant van zolder tot vloer, met nissen erin."""
    plaat_(g, (wand[0], top, wand[1], vloer), 0, 5); plaat_(g, (x0, top, x1, vloer), D, D+.4, mat, list(gaten)); plaat_(g, (wand[0], vloer-.2, wand[1], vloer+1.4), D+14, D+19, HOUT)


def rondlijst(g, x0, x1, D, P, wand=None, mat=N):
    """Een lijst om het penant; met `wand` loopt zij ook langs den muur door."""
    romp(g, [(x0, 0), (x0, D), (x1, D), (x1, 0)], P, mat, 2, 0)
    if wand: q = omtreklijn(P); [balk(g, a, b, [(-.5, q[0][1]), *[(v+.1, y) for v, y in q], (-.5, q[-1][1])], mat) for a, b in ((wand[0], x0), (x1, wand[1]))]


def vuur_(g, x0, x1, y0, vloer, D, rond=0, U=22, mat=MARMER, blad=None, breed=None, y=1450):
    """Een kleine schouw: een blad op twee pilasters om een zwarte vuurnis."""
    a, b = breed or (x0-8, x1+8); G = Polygon([(x0, vloer+1), *(kring((x0+x1)/2, y0+(x1-x0)/2, (x1-x0)/2, 180, 0, 16) if rond == 1 else [(x0, y0+3), (x0+3, y0), (x1-3, y0), (x1, y0+3)] if rond else [(x0, y0), (x1, y0)]), (x1, vloer+1)]); plaat_(g, box(a, y+4, b, vloer).difference(G), U, U-D+1, mat); plaat_(g, (x0-2, y0-2, x1+2, vloer), D+.4, 1, ZWARTMARMER); g.lijst(list(G.exterior.coords)[:-1], [(0, -2), (0, .8), (1.6, .8), (1.6, -2)], U, 0, mat, 2)
    romp(g, [(a, D), (a, U), (b, U), (b, D)], [(4, y), (4, y+2), (3, y+2.6), (1, y+4.4), (0, y+5)], mat, 2); [omtrek(g, p, q, -U-1.4, -U, [(0, y+6), (0, vloer-4), (1, vloer-3.6), (1, vloer)], mat=mat) for p, q in ((a+.6, x0-2), (x1+2, b-.6)) if q-p > 1.6]


def fig_a(g):
    """Een veel te rijzige nis van vijfmaal de breedte."""
    c = 122.2; N_ = Polygon([(111, 1477), (111, 1378), *[(c+11.2*t, 1373.6+4.4*t*t) for t in (i/8 for i in range(-8, 9))], (133.4, 1378), (133.4, 1477)]); penant_(g, 104, 140.4, 1341, 1481, (78, 158), [N_], 16); rondlijst(g, 104, 140.4, 16, [(5, 1341), (5, 1343), (2, 1345), (1, 1347)]); rondlijst(g, 104, 140.4, 16, [(.8, 1352.6), (.8, 1354)])
    boog_ = [(107.4, 1400), (107.4, 1376), *[(c+14.8*t, 1371.4+4.6*t*t) for t in (i/8 for i in range(-8, 9))], (137, 1376), (137, 1400)]; plaat_(g, LineString(boog_).buffer(2.6, cap_style=2, join_style=2), 17.6, 3, N); [omtrek(g, p, q, -17, -14, [(1.6, 1400), (1.6, 1402), (0, 1403.4), (0, 1407), (.8, 1407.4), (.8, 1408.6), (0, 1409), (0, 1475), (1.4, 1477), (1.4, 1481)]) for p, q in ((104.4, 110.6), (133.8, 140))]


def fig_b(g):
    w = (188, 272); penant_(g, 210.4, 250.6, 1341, 1481, w); rondlijst(g, 210.4, 250.6, 14, [(5.6, 1341), (5.6, 1345), (3, 1347), (1.6, 1350)]); rondlijst(g, 210.4, 250.6, 14, [(1.2, 1355), (1.2, 1358)]); rondlijst(g, 210.4, 250.6, 14, [(.8, 1447), (.8, 1449)]); vuur_(g, 219, 243, 1463, 1481, 14, 1, 24, breed=(208.6, 253), y=1451.6); [omtrek(g, p, p+2.6, -26.4, -24, [(.6, 1459.6), (0, 1461), (0, 1478), (.8, 1479), (.8, 1481)], mat=MARMER) for p in (209, 214.4, 244.4, 250)]


def fig_c(g):
    penant_(g, 320, 358.4, 1341, 1481, (296, 380)); rondlijst(g, 320, 358.4, 14, [(6, 1343), (6, 1346), (4, 1348), (1.4, 1351), (.8, 1352)]); rondlijst(g, 320, 358.4, 14, [(2, 1363.6), (2, 1366), (.8, 1367), (.8, 1368.6)]); vuur_(g, 323.4, 354.6, 1455.4, 1481, 14, 0, 24, breed=(316, 362.6), y=1446.6); [omtrek(g, p, q, -26, -24, [(1, 1454), (1, 1457), (0, 1458)], mat=MARMER) for p, q in ((316.4, 322.6), (355.4, 362))]


def fig_d(g):
    w = (420.6, 488); penant_(g, 437, 472.4, 1341, 1481, w)
    for P in ([(3, 1341), (3, 1344), (1, 1346.6)], [(2, 1359.6), (2, 1361.6), (.6, 1364)], [(1, 1390), (1, 1391.4)], [(2, 1402.6), (2, 1405), (1, 1406)], [(1, 1477), (1, 1481)]): rondlijst(g, 437, 472.4, 14, P, w)
    rand_(g, zacht(box(442, 1367, 467, 1380.4), 2.8), 'r1.4+1.4 k1-1', 14, 1); plaat_(g, box(444.6, 1369.4, 464.6, 1378), 14.4, 1, GRIJSMARMER); spiegel_87(g, 445, 464.6, 1407, 1449.4, 14, 3); [omtrek(g, p, q, -16.4, -13, [(.8, 1393.4), (.8, 1395), (0, 1396), (0, 1448), (.8, 1449), (.8, 1450)]) for p, q in ((440, 444), (466, 470))]; omtrek(g, 440, 470, -16.4, -13, [(6, 1388), (6, 1389.6), (2, 1392), (0, 1393.4)]); rand_(g, [(433, 1388.4), (455, 1380.6), (477, 1388.4)], 'r1.4+5 k1.2-3', 16, 0); plaat_(g, (444, 1396, 466, 1401), 15, 2, GRIJSMARMER); vuur_(g, 444.4, 465.6, 1462, 1481, 14, 2, 24, breed=(435.6, 474), y=1450)


def spiegel_87(g, x0, x1, y0, y1, u, r=2, boog_=0, mat=N):
    """Een spiegel in een lijst; met boog_ is de bovenkant rond."""
    P = Polygon([(x0, y1), *(kring((x0+x1)/2, y0+(x1-x0)/2, (x1-x0)/2, 180, 0, 16) if boog_ else [(x0, y0), (x1, y0)]), (x1, y1)]); rand_(g, P.buffer(r, join_style=2), f'r{r*.5}+1.6 k{r*.5}-1.2', u, 1, mat); plaat_(g, P, u+.4, 1, STAAL)


def fig_e(g):
    w = (529, 595.6); penant_(g, 542, 582.4, 1341, 1481, w)
    for P in ([(4, 1341), (4, 1344), (1, 1346.4)], [(1.4, 1351), (1.4, 1353.6)], [(1, 1379), (1, 1380.4)], [(.8, 1384.6), (.8, 1386)], [(1, 1476), (1, 1481)]): rondlijst(g, 542, 582.4, 14, P, w)
    c = 562.2; lob = zacht(unary_union([box(548.6, 1357.4, 575.8, 1366), box(555, 1355.4, 569.4, 1368), Point(548.6, 1361.7).buffer(3.4), Point(575.8, 1361.7).buffer(3.4)]), 2); rand_(g, (545.6, 1354.4, 578.8, 1369), 'r.8+1 k.6-1', 14, 1); rand_(g, lob, 'r1+1.4 k.8-1', 14, 1); plaat_(g, lob.buffer(-1.8), 14.4, 1, GRIJSMARMER); omtrek(g, 543, 581.4, -15.4, -13, [(5, 1374.4), (5, 1376.6), (2, 1379), (0, 1381), (0, 1388)])
    spiegel_87(g, 551, 573.4, 1393, 1446.6, 14, 2, 1); [omtrek(g, p, q, -16, -13, [(1, 1387.6), (0, 1389), (0, 1445), (1, 1446), (1, 1448)]) for p, q in ((543.6, 547.4), (577, 580.8))]; vuur_(g, 551.4, 573, 1463, 1481, 14, 1, 24, breed=(541.6, 583), y=1447); rondlijst(g, 542, 582.4, 14, [(2, 1454), (2, 1457.6)], w); [steel(g, [(x+1.7*i, 1475.6), (x+1.7*i, 1464)], .6, .6, 25.4, mat=MARMER) for x in (543.4, 576.6) for i in range(4)]


def fig_f(g):
    w = (630, 710.6); penant_(g, 650.4, 689.8, 1341, 1481, w); c = 670.1
    for P in ([(4, 1341), (4, 1344.6), (1, 1347.6)], [(1.4, 1351.4), (1.4, 1353.4)], [(1, 1475), (1, 1481)]): rondlijst(g, 650.4, 689.8, 14, P, w)
    omtrek(g, 651, 689.2, -17, -13, [(6, 1381), (6, 1382.6), (3, 1384), (1, 1386), (1, 1389), (0, 1390), (0, 1393), (1, 1393.6), (1, 1395)]); plaat_(g, [(645, 1381.4), (c, 1371.6), (695.2, 1381.4)], 16.4, 4, N); rand_(g, [(644, 1381.4), (c, 1371), (696.2, 1381.4)], 'r1.6+6 k1.4-4', 17, 0); spiegel_87(g, c-11, c+11, 1398, 1447, 14, 2.6, 1); [omtrek(g, p, q, -17, -13, [(1.6, 1410), (1.6, 1412), (0, 1413), (0, 1415), (.6, 1415.6), (0, 1416), (0, 1446), (1, 1447)]) for p, q in ((650.6, 657), (683.2, 689.6))]
    vuur_(g, 659, 682.4, 1462.4, 1481, 14, 0, 25, breed=(646, 694.4), y=1447); balk(g, c-2.6, c+2.6, [(20, 1457), (28, 1457), (27, 1461), (25, 1464), (20, 1464)], MARMER); [balk(g, p, q, [(20, 1457.6), (30, 1457.6), *vloei([(30, 1459), (30.4, 1463), (27, 1468), (26, 1475), (28, 1481)], 4), (20, 1481)], MARMER) for p, q in ((648, 655.6), (684.8, 692.4))]


def fig_g(g):
    w = (744, 811); penant_(g, 757.4, 797.4, 1341, 1482, w); rondlijst(g, 757.4, 797.4, 14, [(6, 1341), (5, 1342), [(4, 1342.6), (1, 1345), (0, 1350)]], w)
    for P in ([(3, 1350), (3, 1353), (1, 1356)], [(1.4, 1359.6), (1.4, 1362)], [(1.4, 1440), (1.4, 1443)], [(1, 1478), (1, 1482)]): rondlijst(g, 757.4, 797.4, 14, P, w)
    plaat_(g, (765.6, 1364, 789.2, 1378.6), 14.6, 1, GRIJSMARMER); rand_(g, (764.6, 1363, 790.2, 1379.6), 'r1+1.4 k.8-1', 14, 1); [omtrek(g, p, q, -16.4, -13, [(.8, 1362), (0, 1364), (0, 1379), (1, 1380.6)]) for p, q in ((758, 763.6), (791.2, 796.8))]; omtrek(g, 757.8, 797, -17, -13, [(5, 1383.4), (5, 1386), (2, 1388), (0, 1389), (0, 1392.6), (1.4, 1393), (1.4, 1396), (0, 1397)])
    spiegel_87(g, 767, 787.8, 1400, 1449, 14, 2)
    for c in (760.8, 794): plaat_(g, [(c-3.4, 1397), (c+3.4, 1397), (c+2.4, 1436), (c-2.4, 1436)], 17.4, 4, N); kop(g, c, 1403, 6.4, 17.4, 'golf'); tros(g, c, 1409, 1424, 2.6, 17.4, N); omtrek(g, c-3.4, c+3.4, -17.4, -13, [(0, 1435.6), (.8, 1437), (.8, 1443), (0, 1444), (0, 1450)])
    vuur_(g, 767.4, 787.4, 1461, 1482, 14, 2, 24, breed=(757, 797.8), y=1449.6)


def fig_h(g):
    penant_(g, 863, 906.8, 1343, 1484, (840, 930)); rondlijst(g, 863, 906.8, 14, [(7, 1343), (7, 1345), (4, 1348), (1, 1351)]); rondlijst(g, 863, 906.8, 14, [(1.4, 1362.6), (1.4, 1365), (.6, 1366), (.6, 1369)]); rand_(g, (867, 1373.4, 902.6, 1392.4), 'r1.6+1.8 k1.6-1.6', 14, 1); plaat_(g, (870.4, 1376.8, 899.2, 1389), 14.4, 1, GRIJSMARMER)
    rondlijst(g, 863, 906.8, 14, [(5, 1397.6), (5, 1400), (2, 1403), (0, 1404)]); rondlijst(g, 863, 906.8, 14, [(1, 1406.4), (1, 1409.6)]); spiegel_87(g, 867.4, 902.4, 1414, 1446, 14, 2.4); vuur_(g, 875.4, 894.4, 1466, 1484, 14, 0, 24, breed=(862, 907.8), y=1450.4); [omtrek(g, p, p+3.6, -26.4, -24, [(.8, 1460.6), (.8, 1463), (0, 1464), (0, 1479), (.8, 1480), (.8, 1484)], mat=MARMER) for p in (863, 869.4, 896.8, 903.2)]


def fig_i(g):
    w = (956, 1031.6); penant_(g, 967.4, 1018.4, 1343, 1485, w); c = 992.9
    for P in ([(4, 1343), (4, 1347), (1, 1351)], [(1.6, 1356), (1.6, 1358.6)], [(1, 1481), (1, 1485)]): rondlijst(g, 967.4, 1018.4, 14, P, w)
    rand_(g, (969.6, 1361, 1016.2, 1391), 'r1+1.4 k.8-1', 14, 1); [rand_(g, (x-2.4, y-2.4, x+2.4, y+2.4), 'r.8+1.2 k.6-1', 14, 1) for x in (973.6, 1012.2) for y in (1365, 1387)]; ster = zacht(Polygon([(975, 1375.6), (981, 1375.6), (984, 1368), (988, 1368), (c, 1363.4), (997.8, 1368), (1001.8, 1368), (1004.8, 1375.6), (1010.8, 1375.6)]+[(1004.8, 1377.6), (1001.8, 1384), (997.8, 1384), (c, 1388.6), (988, 1384), (984, 1384), (981, 1377.6)]), 1.6); rand_(g, ster, 'r.8+1.2 k.6-1', 14, 1); plaat_(g, (981, 1371.4, 1004.8, 1380), 15.4, 2, GRIJSMARMER); rand_(g, (980, 1370.4, 1005.8, 1381), 'r1+1.4 k.8-1', 15, 1)
    omtrek(g, 967.6, 1018.2, -16, -13, [(4.6, 1397), (4.6, 1400), (2, 1402), (0, 1403), (0, 1408)]); spiegel_87(g, 979, 1006.8, 1411, 1449.4, 14, 2); [(omtrek(g, p, q, -17, -13, [(1, 1408), (1, 1410), (0, 1411), (0, 1449), (1, 1450)]), plaat_(g, (p+1.6, 1413, q-1.6, 1447), 17.4, 1, ROODMARMER), roset_(g, (p+q)/2, 1417, 3, 17.4, N, 6)) for p, q in ((967.8, 975.8), (1010, 1018))]; vuur_(g, 977.6, 1008.2, 1463, 1485, 14, 1, 24, breed=(966, 1019.8), y=1450)


@blad(B_87, 'Moderne schoorsteenen', (-28, 12), 1555)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4a, fig_4b, fig_5, fig_6, fig_7a, fig_7b, fig_8, fig_9a, fig_9b, fig_10, fig_11, fig_a, fig_b, fig_c, fig_d, fig_e, fig_f, fig_g, fig_h, fig_i): f(g)
