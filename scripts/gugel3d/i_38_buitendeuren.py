"""Plaat V.3, Buitendeuren: zes voordeuren met hun omlijsting, een cassettenpaneel, twee siernagels, drie gestoken panelen en een poortvulling met briefpanelen, kop en doorsnede."""
from i_37_houten_deuren import *
import numpy as np
from shapely.affinity import rotate as draaien

B_38 = '071L'


# ---- gedeelde delen ----
def groefpaneel(g, v, U, vloer=-6, spiegel=-3, rand=2., L=None, w=6.2):
    """Een paneel in een deurblad: profiel langs de opening, een donkere groef en een opliggende spiegel."""
    q = g.vorm(v); rand_(g, q, L or [(0, 0), (0, 1.4), (.8, 1.9), (2.4, 1.3), (3, -.2), (3.4, -.6), (w-.6, -2.6), (w, vloer)], U, 1, N, 8-vloer); g.vlak(q.buffer(-w+.6, join_style=2), U+vloer, 10)
    k = q.buffer(-w-rand, join_style=2); k.is_empty or g.vlak(k, U+spiegel, -vloer+4)


def segment(x0, x1, y, top, stap=2.5):
    """Een vlakke boog van links naar rechts door drie punten."""
    h, f = (x1-x0)/2, y-top; r = (h*h+f*f)/2/f; a = math.degrees(math.asin(h/r)); return cirkelboog((x0+x1)/2, top+r, r, 90+a, 90-a, stap=stap)


def korfpad(c, Y, a, b, r0, d=0., y=None, stap=4):
    """Een korfboog met halve breedte a en pijl b, zijstraal r0, op d mm buiten de dagkant; met `y` lopen de benen door naar beneden."""
    R = ((a-r0)**2+b*b-r0*r0)/2/(b-r0); m = R-b; t = math.degrees(math.atan2(a-r0, m)); w = [*cirkelboog(c-a+r0, Y, r0+d, 180, 90+t, stap=stap), *cirkelboog(c, Y+m, R+d, 90+t, 90-t, stap=stap)[1:], *cirkelboog(c+a-r0, Y, r0+d, 90-t, 0, stap=stap)[1:]]
    return w if y is None else [(c-a-d, y), *w, (c+a+d, y)]


def klopper(g, x, y, k, uit):
    """Een deurklopper: een schildje met een gekrulde beugel."""
    g.vlak(Polygon(vloei([(x, y-7.4*k), (x+3.4*k, y-5.6*k), (x+5.6*k, y-1*k), (x+3*k, y+1.2*k), (x+2*k, y+3*k), (x-2*k, y+3*k), (x-3*k, y+1.2*k), (x-5.6*k, y-1*k), (x-3.4*k, y-5.6*k), (x, y-7.4*k)], 5)).buffer(0), uit+1.6, 6, STAAL); bol(g, x, y-1.6*k, 1.9*k, 1.9*k, None, 0, 2.4*k, uit+1.4, mat=STAAL)
    for s in (1, -1): steel(g, vloei([(x+s*.6*k, y+3.6*k), (x+s*4.6*k, y+3.4*k), (x+s*6.2*k, y+7.4*k), (x+s*4*k, y+11*k), (x, y+12.4*k)], 7), 1.1*k, 1.7*k, uit+2, 1.2, STAAL); krul(g, x+s*3*k, y+5.8*k, 1.5*k, s, 90, 1, .34, None, uit+2, STAAL)
    bol(g, x, y+12.8*k, 1.7*k, 1.9*k, None, 0, 2.6*k, uit+1.8, mat=STAAL)


# ---- 1: vlakke deur met vijftien nagels onder een luifel op consoles ----
@recht()
def fig_1(g):
    c = 204.2; g.vlak((c-104, 106, c+104, 154), 0, 14, N, [(c-89.6, 114.6, c+89.6, 150.4)]); rand_(g, (c-90, 114.2, c+90, 150.8), [(0, 0), (.2, 1), (1, 1), (1.4, -2.4)], 0, 1, N, 12); g.vlak((c-89.4, 114.8, c+89.4, 150.2), -2.4, 14)
    omtrek(g, c-133, c+133, -20, 14, [(20.4, 91.4), (20.4, 93.2), [(19.6, 93.8), (18, 95.4), (17, 98.4)], (16.4, 98.8), (16.4, 105), (3.4, 105.4), (3.4, 107), (1.6, 107.4)])
    for s in (1, -1):
        x = c+s*117.6; omtrek(g, x-14, x+14, -30, 12, [(3.6, 105.4), (3.6, 106.8), [(3, 107.4), (1.4, 109), (.4, 110.6)], (0, 111)]); schuin(g, [(x-14, 110.6), (x+14, 110.6), (x+8.6, 184.6), (x-8.6, 184.6)], (110.6, 30), (184.6, 11), 12)
    E = Polygon([(c-102.4, 509), (c-102.4, 197), (c-105.8, 197), (c-105.8, 153), (c+105.8, 153), (c+105.8, 197), (c+102.4, 197), (c+102.4, 509)]); g.vlak(E.difference(box(c-88, 167.4, c+88, 512)), 1, 14)
    w = list(E.exterior.coords)[:-1]; g.lijst(w[::-1], [(0, 0), (0, 4.4), (.6, 5), (3, 5), (3.6, 4), (4, 1.6), (4.2, .6)], 0, 0, N, 3)
    kaderdeur(g, c-88.4, c+88.4, 167, 500, [(0, 1), (0, 3.4), (.6, 4), (1.8, 4), (2.4, 2.6), (3.2, 2.2), (3.8, 0), (5.2, -2), (5.6, -9)], 0, 14)
    for s in (1, -1): x0, x1 = sorted((c+s*83.4, c+s*103)); g.vlak((x0, 500, x1, 509.4), 7, 14)
    g.vlak((c-83.4, 494, c+83.4, 509.4), -5, 14); balk(g, c-83.4, c+83.4, [(-14, 488.6), (-3, 488.6), (-1.6, 489.4), (-1.4, 491.4), (-3, 492.8), (-4.6, 494.4), (-14, 494.4)])


@recht(0, HOUT)
def fig_1_deur(g):
    c, U = 204.6, -10; X = lambda s, a, b: sorted((c+s*a, c+s*b)); V, F = [], []
    for s in (1, -1):
        a, b = X(s, 4.8, 74); V += [(a, 183, b, 213), (a, 442, b, 472)]; a, b = X(s, 45.6, 74); V += [(a, 222, b, 322), (a, 332, b, 432)]
    V += [(c-34.8, 222, c+34.8, 252), (c-34.8, 402, c+34.8, 432)]; K = (c-34.8, 261, c+34.8, 393); g.vlak((c-83.2, 172.6, c+83.2, 482), U, 14, N, [*V, K]); [groefpaneel(g, v, U) for v in V]
    g.vlak((c-83.2, 482, c+83.2, 489), U+1.6, 14); [voeglijn(g, (c+s*74, a), (c+s*74, b), U, .6) for s in (1, -1) for a, b in ((173, 183), (213, 222), (322, 332), (432, 442), (472, 481.6))]
    # het middenpaneel met een dubbele lijst
    rand_(g, K, [(0, 0), (0, 2), (1, 2.8), (3.4, 2.8), (4.2, 1.6), (6.6, .4), (7, -7), (9, -7)], U, 1, N, 14); q = g.vorm(K); g.vlak(q.buffer(-7, join_style=2), U-7, 10); rand_(g, q.buffer(-9.4, join_style=2), [(0, -7), (0, -1), (.8, -.2), (2.6, -.2), (3.2, -1.2), (5, -2), (5.4, -6), (7.4, -6)], U, 1, N, 12); g.vlak(q.buffer(-17.2, join_style=2), U-3, 6)
    for x, y in [(s*78.6, y) for s in (1, -1) for y in (178.6, 217, 327, 437, 475.4)]+[(0, y) for y in (179, 217.4, 436.6, 475)]+[(s*40, y) for s in (1, -1) for y in (217, 256.6, 327, 397.6, 436.8)]: nop(g, c+x, y, 2.4, U)
    klopper(g, c, 325.4, 1, U-3)


# ---- 2: portaal met een gebroken fronton, bollen en kruisbanden ----
@recht()
def fig_2(g):
    c = 546.6; kl = [(0, 0), (0, 3.4), (.6, 4), (2.6, 4), (3.2, 3), (3.6, 0)]
    # de stijlen: een verdiept vlak met diamantblokken
    for s in (1, -1):
        X = lambda a, b: sorted((c+s*a, c+s*b)); a, b = X(67, 86.6); W = [(X(70.6, 83)[0], y0, X(70.6, 83)[1], y1) for y0, y1 in ((199, 236), (248.4, 394.4), (406, 421))]
        g.vlak((a, 181, b, 437), 0, 16, N, W); [(rand_(g, v, [(0, 0), (0, 1), (.8, 1), (1.2, -2.6)], 0, 1, N, 8), g.vlak((v[0]+1, v[1]+1, v[2]-1, v[3]-1), -2.6, 14)) for v in W]
        for y0, y1 in ((235.6, 248.4), (394.4, 406.2)): a_, b_ = X(66.6, 87); g.vlak((a_, y0, b_, y1), 1.6, 6); kopvlakken(g, (a_+.4, y0+.4, b_-.4, y1-.4), (a_+6.6, (y0+y1)/2), (b_-6.6, (y0+y1)/2), 1.6, 4)
        stijl_plan(g, c, s, [(86.8, 0), (86.8, 2.4), (86.2, 3), (84.6, 3), (84, 2), (83.8, 0)], 424, 181, 4); stijl_plan(g, c, s, [(70.4, 0), (70, 2), (69.4, 2.6), (67.6, 2.6), (67, 1.6), (67, -12)], 424, 196, 14)
        # het basement
        a, b = X(86, 111); balk(g, a, b, [(-16, 424), (1, 424), (1, 427), (2.2, 427.6), *[(2.4+4*(1-math.cos(math.pi*i/12)), 427.6+5.6*math.sin(math.pi*i/12)) for i in range(1, 7)], (7.6, 433.4), (7.6, 436.6), (-16, 436.6)])
        a, b = X(67, 111); g.vlak((a, 436.4, b, 480.2), 6, 16); balk(g, a, b, [(-16, 480), (6, 480), (6.4, 481), (9, 483.6), (9, 511), (-16, 511)]); a, b = X(67, 94); g.vlak((a, 436.4, b, 480.4), 9.6, 16); a, b = X(63.4, 96.8); balk(g, a, b, [(-16, 479.8), (9.8, 479.8), (12.8, 484), (12.8, 511), (-16, 511)]); a, b = X(67, 90); omtrek(g, a, b, -5, 14, [(.4, 423.6), (.4, 426.6), [(.6, 427), (1.4, 430), (4, 433)], (4, 436.6)], 0 if s > 0 else 1, 1 if s > 0 else 0)
    g.vlak((c-70, 181, c+70, 196.4), 0, 16); g.lijst([(c+86.8, 199), (c+86.8, 180.6), (c-86.8, 180.6), (c-86.8, 199)], [(0, 0), (0, 2.4), (.6, 3), (2.2, 3), (2.8, 2), (3, 0)], 0, 0, N, 4); g.lijst([(c+70.4, 200), (c+70.4, 195.8), (c-70.4, 195.8), (c-70.4, 200)], [(0, 0), (.4, 2), (1, 2.6), (2.8, 2.6), (3.4, 1.6), (3.4, -12)], 0, 0, N, 14)
    # het fries
    K = [(c+s*a-8.8, 159, c+s*a+8.8, 180.8) for s in (1, -1) for a in (75.6,)]; g.vlak((c-66, 158, c+66, 181), -1, 15)
    for v in K: g.vlak(v, 1, 16); q = (v[0]+2.4, 161.4, v[2]-2.4, 178); rand_(g, q, [(0, 0), (0, 1), (1.2, 1), (1.8, -1), (2.2, -1)], 1, 1, N, 3); kopvlakken(g, (q[0]+2, q[1]+2, q[2]-2, q[3]-2), ((v[0]+v[2])/2, 167), ((v[0]+v[2])/2, 172.4), .6, 3.4)
    F = Polygon([(c-55, 160.8), (c+55, 160.8), (c+59.4, 164.6), (c+59.4, 174), (c+55, 177.8), (c-55, 177.8), (c-59.4, 174), (c-59.4, 164.6)]); g.vlak(F, .4, 6); rand_(g, F, [(0, 0), (0, 1), (.8, 1), (1.1, 0)], .4, 1, N, 3)
    for s in (1, -1):
        G = Polygon([(c+s*60.6, 160.8), (c+s*56.6, 160.8), *cirkelboog(c+s*62, 169.3, 7.6, 118 if s > 0 else 62, 242 if s > 0 else -62, stap=12)[1:-1], (c+s*56.6, 177.8), (c+s*60.6, 177.8)]).buffer(0); g.vlak(G, 2, 6); bol(g, c+s*54.6, 169.3, 2, 2, None, 0, 1.8, .6)
    # de kroonlijst met het fronton
    omtrek(g, c-86, c+86, -2, 16, [(11.6, 140.6), (11.6, 142), [(11.2, 142.6), (10, 144), (9.6, 145.2)], (9.4, 145.4), (9.4, 152.6), (5.6, 153), [(5.2, 154), (3.6, 155.4), (2.6, 157)], (2, 157.4), (.8, 159.2)])
    g.vlak([(c-74, 141), (c, 114.6), (c+74, 141)], 3, 14); P = [(0, 3), (0, 4), (.6, 5.2), (3, 6), (3.4, 9.6), (11.8, 9.6), (12.2, 10.6), (13.2, 12.4), (14.2, 13)]; g.geveltop(c-92, c+92, 141, 104.6, 'r0+3 r2.4+2 r.4+4 r8.4 r.4', 'r.6+1 k2+2.4 r.6', 0, None, mat=N, diep=14)
    for s in (1, -1):
        x = c+s*75; y = 141-(97.6-75.6)*.386; g.vlak((x-8.8, 113, x+8.8, 137), 8, 14); omtrek(g, x-8.8, x+8.8, -8, 14, [(1, 112.4), (1, 113.6), (.4, 114), (.4, 116)]); vierkant_(g, x, -3, [(8, 111.4), (8.4, 112.6)]); gedraaid(g, x, -3, [(3.4, 103.4), (3.4, 104.4), [(4, 104.8), (4.4, 105.8), (4, 106.8)], (3, 107.2), [(3, 108), (3.6, 109.4), (6, 111)], (7.6, 111.6), (7.6, 112.4)]); bal(g, x, -3, 94.6, 8.9, N)
        # de losse krullen langs de helling en opzij
        w = vloei([(c+s*66.4, 116.8), (c+s*56, 112.4), (c+s*45, 108.6), (c+s*43.6, 105.4), (c+s*39.4, 103.4), (c+s*36.4, 99.6), (c+s*35.4, 95.6), (c+s*32.4, 95), (c+s*30.8, 91), (c+s*27.6, 87.6), (c+s*24, 86.8)], 6); g.vlak(Polygon([*w, (c+s*28.4, 98.6), (c+s*31.4, 104), (c+s*32.4, 111), (c+s*32, 118), (c+s*66.4, 129)]).buffer(0).buffer(-.2), 3, 12); steel(g, w, 1.5, 1.5, 3, 1.2); krul(g, c+s*24.4, 91.6, 5, -s, 90, 1.5, .24, None, 3.4, N)
        o = Polygon(vloei([(c+s*83.4, 124.6), (c+s*89, 123.6), (c+s*91.4, 119), (c+s*90.4, 115.4), (c+s*94.6, 117.8), (c+s*97.8, 124), (c+s*96.6, 131), (c+s*91, 136.8), (c+s*89.4, 139.6)], 6)+[(c+s*83.4, 139.6)]).buffer(0); g.vlak(o, 5, 12); rand_(g, o.buffer(-.1), [(0, 0), (.1, 1.4), (1.2, 1.4), (1.5, 0)], 5, 1, N, 3)


@recht(0, HOUT)
def fig_2_deur(g):
    c, U, D = 546.8, -12, -20; g.vlak((c-66.8, 199, c+66.8, 511), U, 6, N, [(c-49, 218.4, c+49, 511)])
    for s in (1, -1):
        X = lambda a, b: sorted((c+s*a, c+s*b)); stijl_plan(g, c, s, [(48.4, D), (48.8, U-1), (49.6, U), (50.6, U+1.6), (52.4, U+1.6), (53, U)], 480, 217, 24); a, b = X(54.6, 63.2)
        for v in ((a, 217, b, 466.4), (a, 469, b, 479)): rand_(g, v, [(0, 0), (0, 1.2), (.9, 1.2), (1.4, 0)], U, 1, N, 3)
        bol(g, c+s*58.9, 474, 3, 3, None, 0, 3, U); a, b = X(48, 66.8); g.vlak((a, 480, b, 511), U+2, 14)
    balk(g, c-52, c+52, [(-28, 214.6), (U, 214.6), (U+1.6, 215.4), (U+1.6, 217), (U, 218), (D, 218.6), (-28, 218.6)]); g.vlak((c-66.8, 206.6, c+66.8, 209.4), U+1.4, 6); [g.vlak((c-66.8, y, c+66.8, y+1), U+.8, 6) for y in (202, 213)]
    # het blad: twee ruiten, vier velden om een vierkant, twee rozetten en vier diamanten
    x0, x1 = c-45.6, c+45.4; K = box(c-23, 311.4, c+23, 365.4); R = [box(x0, 221, c-2.4, 264), box(c+2.4, 221, x1, 264)]; V = [box(a, y0, b, y1).difference(K) for y0, y1 in ((270.6, 335), (341, 404)) for a, b in ((x0, c-2.4), (c+2.4, x1))]; Q = [box(a, 410, b, 453.6) for a, b in ((x0, c-2.4), (c+2.4, x1))]; T = [box(m-9.6, 457, m+9.6, 478) for m in (512, 535.2, 558.4, 581.8)]; k = box(c-19, 316, c+18.8, 361)
    g.vlak((c-49, 218, c+49, 480), D, 12, N, [*R, *V, *Q, *T, k]); g.vlak((c-48.8, 220, c+48.8, 266), D-9, 12, GLAS); L = [(0, 0), (0, 1.4), (.8, 2), (2, 1.6), (2.6, 0), (3.6, -1.6), (4, -5)]
    for v in R: rand_(g, v, [(0, 0), (0, 1.4), (.8, 2), (2, 1.6), (2.6, 0), (3.2, -8)], D, 1, N, 14)
    for v in V: rand_(g, v, L, D, 1, N, 10); g.vlak(v.buffer(-3.4, join_style=2), D-4.6, 8)
    rand_(g, k, [(-4.4, 0), (-4.2, 2), (-3, 2.4), (-1.2, 2.4), (-.4, 1.4), (.4, -1.6)], D, 1, N, 6); g.vlak(k, D-1.4, 12)
    for v in Q:
        m, y = v.centroid.x, 432; rand_(g, v, L, D, 1, N, 10); g.vlak(v.buffer(-3.4, join_style=2), D-4.6, 8); q = box(m-16.6, y-16, m+16.6, y+16); rand_(g, q, [(0, 0), (0, 3.4), (1, 4), (2.2, 4), (2.8, 2.4), (3.6, .6), (4, 0)], D-4.6, 1, N, 3)
        g.knop(m, y, 12.4, [(0, 0), (0, 1.6), (.8, 2.4), (1.8, 2.2), (2.2, 1)], D-4.6, N, 6-D); [bloemblad(g, m+1.6*math.sin(t), y-1.6*math.cos(t), 9.2, 3.7, math.degrees(t), 1.8, D-3.6, breedst=.72) for t in (2*math.pi*i/16 for i in range(16))]; bol(g, m, y, 2.4, 2.4, None, 0, 3.4, D-3.2); [bol(g, m+a*10.6, y+b*10.2, 2, 2, None, 0, 2, D-4.6) for a in (1, -1) for b in (1, -1)]
    for v in T: m = v.centroid.x; rand_(g, v, [(0, 0), (0, 1.4), (.8, 1.8), (1.8, 1.4), (2.2, -1), (2.6, -2)], D, 1, N, 8); kopvlakken(g, (m-8, 459, m+8, 476), (m-1, 467), (m+1, 468.4), D-2, 5); g.vlak((m-7.8, 459.2, m+7.8, 475.8), D-2, 8); bol(g, m, 467.7, 1.2, 1.2, None, 0, 1.6, D+2.4)
    g.vlak((c-48.4, 480, c+48.4, 511), D+1.4, 14)


# ---- 4: een cassettenpaneel, met twee siernagels ----
@recht(0, HOUT)
def fig_4(g):
    c, y = 383.8, 320; H_ = box(324.4, 228, 443.2, 415.4); q = lambda P: [Polygon([(c+s*a, y+t*b) for a, b in P]).buffer(0) for s in (1, -1) for t in (1, -1)]
    G = q([(4.6, -66.8), (49.8, -66.8), (49.8, -5.4), (28.8, -5.4), (28.8, -46.4), (4.6, -46.4)]); E = q([(4.6, -100), (49.8, -100), (49.8, -76.2), (4.6, -76.2)]); E = [e.intersection(H_) for e in E]
    K = Polygon([(c+a, y+b) for a, b in ((-23, -40), (-11, -40), (-11, -36.4), (11, -36.4), (11, -40), (23, -40), (23, -10), (19.4, -10), (19.4, 7), (23, 7), (23, 39.4), (11, 39.4), (11, 35.8), (-11, 35.8), (-11, 39.4), (-23, 39.4), (-23, 7), (-19.4, 7), (-19.4, -10), (-23, -10))])
    g.vlak(H_, 0, 14, N, [*G, *E, K]); L = [(0, 0), (0, 2), (.8, 2.6), (2.4, 2), (3, .4), (4.6, -1), (5.4, -5)]
    for v in G: rand_(g, v, L, 0, 1, N, 12); g.vlak(v.buffer(-4.8, join_style=2), -5, 14)
    for v in E:
        x0, y0, x1, y1 = v.bounds; b = y0 < y; w = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)] if b else [(x1, y1), (x1, y0), (x0, y0), (x0, y1)]; g.lijst(w, L, 0, 0, N, 12); g.vlak((x0+4.8, y0 if b else y0+4.8, x1-4.8, y1-4.8 if b else y1), -5, 14)
    rand_(g, K, [(0, 0), (0, 3), (.8, 3.6), (2.6, 3), (3.2, 1), (4.6, .4), (5.2, -3)], 0, 1, N, 12); g.vlak(K.buffer(-4.6, join_style=2), -3, 12); rand_(g, (c-12.4, y-29, c+13.8, y+29), [(-1.4, -3), (-1.2, .4), (0, .8), (1, .2), (1.4, -3)], 0, 1, N, 6)
    kopvlakken(g, (c-11, y-27.8, c+12.4, y+27.8), (c+.8, y-16.6), (c+.8, y+15.6), -3, 7); g.vlak((c-11, y-27.8, c+12.4, y+27.8), -3, 10)


@recht()
def fig_4_nagels(g):
    x, y = 706, 256.2                                                                          # a: een kruis van vier bolle bladen op getrapt loof
    T = [(0, -50), (5.4, -47), (9.6, -41), (11, -37.4), (17, -37), (22.6, -36.6), (22, -29.4), (28.4, -28.4), (30.6, -20.6), (38.6, -19.8), (39.4, -11.6), (45, -5.8), (50, 0)]; Q = [(a, b) for a, b in T]+[(-b, a) for a, b in T[1:]]+[(-a, -b) for a, b in T[1:]]+[(b, -a) for a, b in T[1:-1]]
    p = Polygon([(x+a, y+b) for a, b in Q]).buffer(0); plaatje(g, p, 2, -.4)

    def loof(k):
        k.vorm(p.buffer(-.9), 4.4, 9, 1.2)
        for i in range(4):
            f = lambda a, b, t=math.pi*i/2: (x+a*math.cos(t)-b*math.sin(t), y+a*math.sin(t)+b*math.cos(t)); k.rug([f(16, 0), f(46, 0)], 3, 1.6)
            for s in (1, -1): k.groef([f(17, s*13), f(26, s*20), f(35, s*21)], 2.6, 2.6, .8); k.groef([f(20, s*9), f(30, s*12.4), f(39.6, s*12.6)], 2.4, 2.6, .8); k.bult(*f(30, s*17), 6, 3.4, 1.6, 90*i+s*24); k.bult(*f(38, s*7), 6.4, 3.2, 1.6, 90*i+s*12)
        for i in range(4): t = math.radians(45+90*i); k.groef([(x+12*math.cos(t), y+12*math.sin(t)), (x+32*math.cos(t), y+32*math.sin(t))], 3, 3.4, .8)
    n0 = len(g.b.d); veld(g, (x-51, y-51, x+51, y+51), 0, loof, .62)
    for a, b, rx, ry in ((0, -22.6, 9.6, 14.4), (0, 30.6, 9.4, 13.6), (-23.6, 0, 11.4, 10.6), (24.8, 0, 11.6, 10.4)): bol(g, x+a, y+b, rx, ry, None, 0, 9, 2.4, mat=STAAL)
    bol(g, x-1.4, y, 8, 8, None, 0, 9.4, 5, mat=STAAL)
    x, y = 706, 370                                                                            # b: een ster met holle randen en een afgeknotte kop
    w = []
    for i in range(4):
        f = lambda a, b, t=math.pi*i/2: (x+a*math.cos(t)-b*math.sin(t), y+a*math.sin(t)+b*math.cos(t)); w += [*vloei([f(17.4, -19), f(27.4, -21.4), f(35, -11.4), f(50, 0)], 6)[1:-1], *vloei([f(50, 0), f(35, 11.4), f(27.4, 21.4), f(17.4, 19)], 6)[:-1]]
    p = Polygon(w).buffer(0); plaatje(g, p, 2, -.4); n1 = len(g.b.d)

    def ster(k):
        for i in range(4):
            f = lambda a, b, t=math.pi*i/2: (x+a*math.cos(t)-b*math.sin(t), y+a*math.sin(t)+b*math.cos(t)); q = p.buffer(-.9).intersection(Polygon([f(0, 0), f(60, -52), f(60, 52)])); k.vorm(q, 5, 12, 1); k.rug([f(16, 0), f(48, 0)], 5, 2.4)
    veld(g, (x-51, y-51, x+51, y+51), 0, ster, .62); g.vlak([(x-13, y-11.6), (x+13, y-11.6), (x+13, y+14.6), (x-13, y+14.6)], 5, 6, STAAL)
    stomp(g, box(x-12.6, y-11.2, x+12.6, y+14.2), 5, 7, 6, STAAL); [verf(g.b.d[a:b], STAAL) for a, b in ((n0, n1), (n1, len(g.b.d)))]


# ---- 3: een deur met twee hermen, een getoogd bovenlicht en gesmeed beslag ----
C_3 = 891.3


@recht()
def fig_3(g):
    c = C_3; b = lambda r, h, y: Polygon([(c-h, y), *cirkelboog(c, 348.9, r, 90+math.degrees(math.asin(h/r)), 90-math.degrees(math.asin(h/r)), stap=1.5), (c+h, y)])
    E = b(258.4, 115.2, 511); O = b(244.9, 101.4, 520); g.vlak(E.difference(O), 0, 16); M = E.buffer(-61, quad_segs=40).buffer(61, quad_segs=40); w = sorted([p for p in M.exterior.coords[:-1] if p[1] < 166], key=lambda p: math.atan2(p[0]-c, 400-p[1])); w = [(c-115.2, 511), *w, (c+115.2, 511)]
    g.lijst(w[::-1], [(0, 0), (0, 4), (2.2, 4.6), (2.8, 3.2), (3.4, 2.2), (5.2, 2.2), (5.8, 1), (6.2, 0)], 0, 0, N, 4); [g.vlak(e.buffer(-.2), 1.4, 6) for e in delen(E.intersection(box(0, 0, 2e3, 200)).difference(M)) if e.area > 20]
    q = [(c-101.4, 511), *cirkelboog(c, 348.9, 244.9, 114.46, 65.54, stap=1.5), (c+101.4, 511)]; g.lijst(q, [(0, -16), (0, 1), (.8, 1.8), (2.8, 1.8), (3.2, .4), (3.4, 0)], 0, 0, N, 16); g.vlak((c-101.6, 492, c+101.6, 511), -3, 14)


@recht(0, HOUT)
def fig_3_deur(g):
    c, U = C_3, -12; b = lambda r, h, y: Polygon([(c-h, y), *cirkelboog(c, 348.9, r, 90+math.degrees(math.asin(h/r)), 90-math.degrees(math.asin(h/r)), stap=1.5), (c+h, y)])
    T = b(240.4, 98.2, 173.6); g.vlak(b(245.2, 101.6, 200).difference(T), U+1, 14); rand_(g, T, [(-.2, 1), (0, 2.2), (1, 2.2), (1.6, -6)], U, 1, N, 10); g.vlak(T.buffer(.4), U-10, 12, ZWART); bovenlicht_3(g, c, U-6.4)
    # het kalf met tandlijst, om de hermen verkropt
    K = [(U-6, 173.4), (U+9, 173.4), (U+9, 175.4), (U+8, 176), (U+6.6, 178.4), (U+5, 180), (U+3, 180.4), (U+3, 186.4), (U+.6, 186.8), (U+.6, 195.4), (U+3.4, 195.8), (U+3.4, 198), (U+2.4, 198.6), (U+2.4, 200.6), (U+1.4, 201), (U+1.4, 203.6), (U-6, 203.6)]; balk(g, c-101.6, c+101.6, K)
    for i in range(-22, 23): x = c+4.32*i+1.2; abs(abs(x-c)-74.8) > 15.4 and g.vlak((x-1.3, 181.6, x+1.3, 185.4), U+5, 6)
    g.vlak((c-101.6, 203, c+101.6, 488.6), U-2, 12, N, [(c-55.4, 259.6, c+54.6, 378), (c-55.4, 412.6, c+54.6, 478.6)]); balk(g, c-101.6, c+101.6, [(-26, 488), (U+3, 488), (U+4, 488.8), (U+4, 490.8), (U+2.6, 492.4), (-26, 492.4)])
    for s in (1, -1): stijl_plan(g, c, s, [(98.6, U-2), (98.6, U+.4), (99.4, U+1), (101.6, U+1)], 488, 203, 14); herm_3(g, c+s*74.8, U); schelp_3(g, c+s*74.8, 173.4, U+8)
    g.vlak((c-82, 412.6, c+82, 414.6), U-1, 8)
    kap_3(g, c-.6, U-2)
    for y0, y1, r in ((259.6, 378, 1), (412.6, 478.6, 0)):
        m, v = c-.4, (c-55.4, y0, c+54.6, y1); q = g.vorm(v); rand_(g, q, [(0, 0), (0, 2.4), (1, 3), (2.6, 3), (3.2, 1.8), (6.4, 1.2), (6.8, -3.4), (8.8, -3.4)], U-2, 1, N, 14); k = q.buffer(-8.6, join_style=2); g.vlak(k, U-5.4, 12); k = q.buffer(-15.8, join_style=2); d = 8.8 if r else 7.6; x0, z0, x1, z1 = k.bounds
        H_ = Polygon([(x0+d, z0), (x1-d, z0), (x1-d, z0+d), (x1, z0+d), (x1, z1-d), (x1-d, z1-d), (x1-d, z1), (x0+d, z1), (x0+d, z1-d), (x0, z1-d), (x0, z0+d), (x0+d, z0+d)]); g.vlak(k, U-4, 10); rand_(g, k, [(-.2, -2), (0, 1), (.8, 1.4), (2, 1), (2.4, 0)], U-4, 1, N, 4)
        if r: rand_(g, k.buffer(-7.8, join_style=2), [(0, 0), (0, 1.8), (1, 2.2), (2.2, 1.6), (2.6, -.6), (3, -1)], U-4, 1, N, 4)
        for a in (x0+5.2, x1-5.2):
            for e in (z0+5, z1-5): schijf(g, a, e, [(2.9, .2), (2.9, 1.2), (2, 1.6), (1.6, .8), (1.2, 1.6)], U-4)
    # het beslag: klopper, briefplaat en deurkruk
    x, y = c-.6, 286; trek(g, 'klopper 3', (x-14, 281.4, x, 306.4), box(x-15, 280, x+15, 308), 2.8, U-.4, van=B_38, spiegel=x, niveau=.5, sluit=.2); bol(g, x, y, 3.4, 3.4, None, 0, 4, U, mat=STAAL); bol(g, x, 301.6, 2.6, 2.8, None, 0, 3.4, U, mat=STAAL)
    for s in (1, -1): steel(g, vloei([(x+s*6, 288.4), (x+s*11, 291), (x+s*11.8, 297), (x+s*8, 301.4), (x+s*2, 302.4)], 7), 1.2, 1.8, U+1, 1.2, STAAL)
    x, y = 890.6, 395.2; trek(g, 'briefplaat 3', (849.6, 382, x, 408.4), box(840, 380, 940, 410), 2.6, U-.6, van=B_38, spiegel=x, niveau=.55, sluit=.2); schijf(g, x, y, [(10.6, 0), (10.6, 3), (9.2, 4), (8, 2.4), (6.6, 2.2), (5.8, 3.6), (4.6, 4), (3.4, 1.4), (1, 1.4)], U-2, STAAL); [bol(g, x, y+a*12.8, 1.8, 2.4, None, 0, 2.4, U-2, mat=STAAL) for a in (1, -1)]; [bol(g, x+a*32, y, 5.4, 3, None, 0, 2.8, U-1, mat=STAAL) for a in (1, -1)]
    x = 829.6; g.vlak(Polygon(vloei([(x, 354.6), (x+3.2, 359.4), (x+3.6, 366), (x+2.4, 369), (x+4, 374), (x+3.8, 383), (x+3.2, 392), (x+3.8, 398), (x+1.8, 403), (x+2.4, 407.6), (x, 412.6), (x-2.4, 407.6), (x-1.8, 403), (x-3.8, 398), (x-3.2, 392), (x-3.8, 383), (x-4, 374), (x-2.4, 369), (x-3.6, 366), (x-3.2, 359.4), (x, 354.6)], 4)).buffer(0), U+1, 6, STAAL)
    rand_(g, Polygon(vloei([(x, 357.6), (x+2, 362), (x, 367.4), (x-2, 362), (x, 357.6)], 5)).buffer(0), [(0, 0), (0, 1.2), (.8, 1.2)], U+1, 1, STAAL, 2); schijf(g, x, 382, [(3.6, 0), (3.6, 2), (2.6, 3), (1, 3)], U+1, STAAL); steel(g, vloei([(x, 382), (x+7, 382.2), (x+12.4, 382)], 6), 1.5, 2.1, U+4, 1.2, STAAL); krul(g, x+13, 382.8, 3, 1, 90, 1.1, .44, None, U+4, STAAL); bol(g, x, 372, 2, 2.6, None, 0, 1.8, U+1, mat=STAAL); g.vlak(Polygon([(x-.8, 391), (x+.8, 391), (x+1.2, 397), (x-1.2, 397)]), U+1.4, 2, ZWART)


def bovenlicht_3(g, c, u):
    """Het siersmeedwerk van het bovenlicht: een ovaal met vlechtwerk en vier paar krullen."""
    c += .2; Q = lambda P, a=.85, e=None: [steel(g, vloei([(c+s*x, y) for x, y in P], 7), a, e or a, u, 1.4, STAAL) for s in (1, -1)]
    steel(g, [(c+19.8*math.cos(t), 141+20.6*math.sin(t)) for t in (2*math.pi*i/60 for i in range(61))], 1, 1, u, 1.4, STAAL)
    for P in ([(-15.6, 118.6), (-7, 129), (0, 140), (-5, 151), (-11, 158), (-17, 164)], [(-27, 123.4), (-18, 131), (-10, 141), (-4, 151), (-1, 162), (0, 169.6)], [(-1, 120.4), (-4, 131), (-11, 141.6), (-18, 149), (-25, 158.6)]): Q(P)
    boven = [(21.6, 143), (25, 138.4), (30.4, 134), (30, 127.6), (33.8, 123), (40.4, 121.8), (46.2, 125.6), (47.9, 131), (45.4, 135.8), (40.6, 136.8), (37.2, 134), (37.6, 130.6), (40.4, 129.8)]; Q(boven); Q([(x, 287.6-y) for x, y in boven])
    Q([(25, 160.6), (30.4, 151.4), (35.4, 145.6), (41.5, 143), (48, 145.4), (53, 150.4), (55.6, 157.4), (52.4, 165), (46, 171)], .85, .5); Q([(31, 137.4), (36, 141.6), (41.5, 143), (48.6, 141.6), (54, 137.6)], .7, .6)
    ring_9 = [(0, 149.6), (0, 143), (2, 137), (8, 133.4), (14, 134.6), (17.5, 140), (17.5, 147), (14, 152.6), (9, 153.6), (5, 150.2), (5, 145), (8.6, 141.6), (12, 143.4), (11, 146.6)]
    for r in (1, -1): Q([(74.4+r*x, y) for x, y in ring_9], .85, .7)
    for s in (1, -1): bol(g, c+s*74.4, 143, 1.8, 2.4, None, 0, 2, u, mat=STAAL); [bol(g, c+s*x, y, 1.5, 1.5, None, 0, 1.8, u, mat=STAAL) for x, y in ((40.2, 130.4), (40.2, 157.2), (21.8, 143.6))]
    Q([(56, 121.4), (61.6, 125.6), (64, 127), (60, 132.6)], .8, .5); bol(g, c, 113.6, 1.4, 2.4, None, 0, 1.6, u, mat=STAAL); steel(g, [(c, 109.4), (c, 120.4)], .6, .6, u, 1.4, STAAL)


def schelp_3(g, x, y, u):
    """Een schelp van acht lobben als bekroning."""
    g.vlak(Polygon([(x+9.4*math.cos(a), y-10.4*math.sin(a)) for a in (math.pi*i/20 for i in range(21))]), u, 5); [bloemblad(g, x+1.6*math.sin(a), y-1.6*math.cos(a), 13.6-1.2*abs(a), 5, math.degrees(a), 2, u-.6, .4, breedst=.76) for a in (math.radians(-81+27*i) for i in range(7))]; g.vlak(Polygon([(x+3.8*math.cos(a), y-4*math.sin(a)) for a in (math.pi*i/12 for i in range(13))]), u+2.4, 5)


def herm_3(g, x, U):
    """Een smalle herme met een kop, een bloemsnoer en een voetstuk."""
    F = U+8; omtrek(g, x-9.4, x+9.4, -U-7, 26, [(7.4, 173.2), (7.4, 175.4), [(6.8, 176), (5, 178.4), (3.6, 180)], (3, 180.4), (3, 186.4), (-.6, 186.8), (-.6, 195.4), (1.4, 195.8), (1.4, 198), (.8, 198.6), (.8, 200.6), (0, 201), (0, 203.6)]); [g.vlak((x+3.9*i-1.2, 181.6, x+3.9*i+1.2, 185.4), U+12, 6) for i in (-2, -1, 0, 1, 2)]
    omtrek(g, x-8, x+8, -U-7, 26, [(4.4, 203.4), (4.2, 204.6), [(3.6, 206), (1.8, 208.4), (1, 211)]]); g.vlak((x-8.2, 210, x+8.2, 404), F, 24); omtrek(g, x-8.2, x+8.2, -F, 24, [(.8, 246), [(2, 246.6), (2.6, 248), (2, 249.4)], (.8, 250), (.8, 251.4)])
    # het voetstuk
    omtrek(g, x-8.2, x+8.2, -F, 24, [(.2, 401.6), [(1, 402), (1.6, 403), (1, 404)], (.6, 404.4), (1.4, 405.4), [(3, 406), (3.8, 407.6), (3, 409.2)], (2.6, 409.4), (2.6, 413)]); q = (x-5.4, 417.6, x+5.4, 476); g.vlak((x-8.8, 413, x+8.8, 479), F, 24, N, [q]); rand_(g, q, [(0, 0), (0, 1), (.8, 1), (1.2, -2)], F, 1, N, 6); g.vlak((x-5, 418, x+5, 475.6), F-2, 14); omtrek(g, x-8.8, x+8.8, -F, 24, [(0, 478), [(.4, 478.4), (1.6, 480), (2.4, 481.6)], (2.6, 482), (2.6, 488.4)])
    for s in (1, -1): steel(g, [(x+s*6.6, 252), (x+s*6.6, 401)], .8, .8, F, 1)
    # het hoofd
    kop(g, x, 222.6, 13.6, F, 'leeg')

    def haar(k):
        for s in (1, -1):
            k.streng(vloei([(x, 215.6), (x+s*4, 214.4), (x+s*7.4, 217.4), (x+s*7.8, 222)], 6), 3.2, 6, 1.4); k.streng(vloei([(x+s*5.6, 217), (x+s*8.4, 221), (x+s*7, 225.6), (x+s*8.8, 229.4), (x+s*7.4, 234)], 6), 2.8, 5, 1.2)
            for a, y in ((8.2, 219.6), (8.8, 224), (7.4, 227.6), (9, 231.6), (6.4, 232.6)): k.bol(x+s*a, y, 1.9, 2, 5.4)
            k.streng(vloei([(x+s*1, 212.4), (x+s*5, 211), (x+s*9.6, 213.4)], 5), 2.6, 4.6, 1)
            k.streng(vloei([(x+s*7.4, 236), (x+s*4, 241.6), (x, 244.6)], 5), 1.4, 2.4, .8)
        k.bol(x, 213.4, 2.4, 2, 6.4); k.vorm(Polygon(vloei([(x-3, 231), (x-7.4, 236), (x-7.6, 245), (x+7.6, 245), (x+7.4, 236), (x+3, 231), (x-3, 231)], 5)).buffer(0), 3, 5, 1); [k.bult(x+s*3.8, 239, 3.2, 3.2, 1.8) for s in (1, -1)]
    veld(g, (x-12, 209.6, x+12, 246), F-.2, haar, .42)

    def snoer(k):
        k.streng([(x, 252), (x, 378)], .9, 1.2, .6)
        for i, y in enumerate((256, 263.4, 272, 284, 293, 303, 313, 324, 334, 344, 356, 366)):
            w = 1-.42*i/12
            if i % 2:
                for a in (-28, 0, 28): e = math.radians(a); k.blad([(x, y-3), (x+7.4*w*math.sin(e), y-3+8.4*w*math.cos(e))], 4*w, 3, .6, .8)
            else: [k.bol(x+a*w, y+d*w, 2.1*w, 2.1*w, 3) for a, d in ((-2.6, 0), (2.6, 0), (0, -1.6), (0, 2.6))]
    veld(g, (x-5.6, 251.6, x+5.6, 380), F, snoer, .42)


def kap_3(g, m, U):
    """De kroon boven het paneel: krullen, een kroonlijst en een fries met een engelkop en doeken."""
    for s in (1, -1):
        w = vloei([(m+s*34, 203), (m+s*34.6, 207), (m+s*39, 210.8), (m+s*43.4, 211), (m+s*47, 208), (m+s*51.6, 205.2)], 6); g.vlak(Polygon([*w, (m+s*51.6, 214), (m+s*34, 214)]).buffer(0).buffer(-.2), U+1.2, 6); steel(g, w, 1, 1, U+1.4, 1.2); krul(g, m+s*53, 210, 4.8, s, 90, 1.5, .26, None, U+1.6, N)
    omtrek(g, m-55.6, m+55.6, -U-5, 14, [(3, 213.4), (3.4, 214.4), (6.6, 215.4), (6.8, 218), [(6.2, 218.4), (4.4, 220), (2.8, 222.4)], (2.4, 222.8), (2.4, 224)])
    g.vlak((m-55.6, 223, m+55.6, 243.4), U+2, 10); omtrek(g, m-55.6, m+55.6, -U-3, 14, [(.8, 242.6), (2.4, 243), (2.4, 245), [(2, 245.4), (.8, 246.6), (.2, 248)]])
    for s in (1, -1):
        x = m+s*47; g.vlak((x-7.6, 223, x+7.6, 242.8), U+4, 8); [plan(g, [(x+a+1.3*math.cos(t), -U-4-1.3*math.sin(t)) for t in (math.pi*i/8 for i in range(9))]+[(x+a-1.3, 8), (x+a+1.3, 8)], 242.4, 224.4) for a in (-5.6, -2.8, 0, 2.8, 5.6)]
        g.vlak((x-6.8, 247.6, x+6.8, 260), U+1.6, 8); [bloemblad(g, x, 248, 6.4, 2.9, 180+a, 1.8, U+2, breedst=.7) for a in (-76, -38, 0, 38, 76)]; bol(g, x, 248.4, 1.8, 1.8, None, 0, 2.6, U+2)

    def engel(k):
        for s in (1, -1):
            for a, b in ((0, 0), (2.4, 2.6), (5, 5.4)): k.streng(vloei([(m+s*(33-a*.5), 227+a*.4), (m+s*(27-a*.3), 234+b*.9), (m+s*(18-a*.1), 236+b*.6), (m+s*(10+a*.3), 230+b*.6)], 7), 2.4, 3.8, 1)
            for x, y in ((12.4, 233.6), (15.4, 230.4), (19, 229.6), (22.4, 231.6), (18.6, 233.4), (14.4, 237.2), (25, 228.4)): k.bol(m+s*x, y, 2.2, 2.2, 5)
            k.blad(vloei([(m+s*33, 226.6), (m+s*35.6, 233), (m+s*34, 241)], 5), 4.4, 3.6, .8, 1, .5, .3, 2); k.bol(m+s*33.4, 226.4, 1.8, 1.8, 4.6)
            for i in range(4): k.blad(vloei([(m+s*4, 229+i*1.6), (m+s*(9+i*.4), 226.6+i*2.4), (m+s*(13.6-i*1.6), 224.8+i*4)], 5), 2.8, 4, 1, .9)
            k.bol(m+s*3.6, 227.6, 2, 2.4, 5.6)
        k.streng(vloei([(m-3.6, 226.4), (m, 224.6), (m+3.6, 226.4)], 5), 3, 6, 1); k.vorm(Polygon([(m-3.4, 238), (m+3.4, 238), (m+3, 248), (m, 253.6), (m-3, 248)]), 3.4, 2, 1); [k.groef([(m+a, 240), (m+a*.4, 251)], .9, 1.4) for a in (-1.4, 1.4)]
    veld(g, (m-37.6, 223.6, m+37.6, 254), U+2, engel, .42); kop(g, m, 232.4, 11, U+3.4, 'leeg')


# ---- 5, 6 en 7: poortvullingen van gekruiste balken ----
def planken_(g, vak, uit, b=6.6, diep=5):
    """Staande planken achter een open vulling."""
    x0, y0, x1, y1 = vak; n = max(1, round((x1-x0)/b)); [g.vlak((x0+(x1-x0)*i/n+.25, y0, x0+(x1-x0)*(i+1)/n-.25, y1), uit, diep-uit) for i in range(n)]


@recht(0, HOUT)
def fig_5(g):
    X, Y = (142.2, 227.2), (605.4, 690.8, 776.2); L = [(x-21.4, y-21.4, x+21.4, y+21.4) for x in X for y in Y]
    # de lijst: een doorgaande stijl en de regels, met in elk vak de planken erachter
    for v in [(75, 540, 277, 584), *[(120.2, y0, 277, y1) for y0, y1 in ((627, 669.4), (712.4, 754.6), (797.8, 835))], (75, 584.2, 120, 835)]: g.vlak(v, 0, 12)
    for y0, y1 in ((584.2, 626.8), (669.6, 712.2), (754.8, 797.6)): [g.vlak((a, y0, b, y1), -1.6, 12) for a, b in ((163.8, 205.6), (248.8, 277))]; planken_(g, (120.2, y0, 163.6, y1), -9, 4.8, 14); planken_(g, (205.8, y0, 248.6, y1), -9, 4.8, 14)
    # op elke kruising een holle gedraaide ring met een vierpas
    V = unary_union([Point(a*12.4, b*12.4).buffer(15.7, quad_segs=14) for a in (1, -1) for b in (1, -1)]+[box(-13, -13, 13, 13)])
    for i in range(4):
        t = math.pi*i/2; f = lambda a, b: (a*math.cos(t)-b*math.sin(t), a*math.sin(t)+b*math.cos(t)); w = [(31, -6), *vloei([(26, -2.8), (23.6, -2.6), (21.4, -3.2), (18.6, 0), (21.4, 3.2), (23.6, 2.6), (26, 2.8)], 4), (31, 6)]; V = V.difference(Polygon([f(a, b) for a, b in w]).buffer(0))
    for x in X:
        for y in Y:
            q = translate(Point(0, 0).buffer(35.4, quad_segs=24).difference(V), x, y); [plaatje(g, e, 3.4, 1.9, N) for e in delen(q)]; kring(g, x, y, 34, [(0, 0), (0, 3.4), *[(4.6-4.4*math.cos(a), 3.6+7.4*math.sin(a)) for a in (math.pi/2*j/9 for j in range(1, 9))], (4.8, 11.2), (5.8, 11.8), (6.8, 11.2), (7.2, 9), (7.4, 0)], 0, N, 0)
            for a, b in ((0, -1), (1, 0), (0, 1), (-1, 0)): bol(g, x+a*21.8, y+b*21.8, 1.2, 2.4, None, 90 if a else 0, 2, 3.2)
    for x, y in ((94, 562), (103, 648), (184, 646), (183, 731)): g.vlak(Point(x, y).buffer(2.4, quad_segs=8), 1, 4)


def rooster(g, vak, X, Y, gat, G, wissel, nagel, f=1.):
    """Een vulling van gekruiste ribben met doorgezaagde openingen; bij `wissel` gaan ze om en om over elkaar."""
    V = box(*vak); H_ = unary_union([translate(gat, *p) for p in G]); s = 29.2; cx, cy = X, Y

    def rij(hoek, lijn):
        k = draaien(V, -hoek, origin=(cx, cy)); h = draaien(H_, -hoek, origin=(cx, cy))

        def doe():
            for i in range(-3, 4):
                y = cy+i*2*s
                for j in range(-4, 5) if wissel else (0,):
                    boven = lijn if not wissel else (i+j+lijn) % 2; x, l = cx+j*2*s, s-.15 if wissel else 400; q = box(x-l, y-15.7, x+l, y+15.7).intersection(k).difference(h); u = 5 if boven else -1
                    [g.vlak(e, u, 5-u if boven else 7) for e in delen(q) if e.area > 1]
        rondom(g, cx, cy, hoek, doe)
    rij(45, 1); rij(-45, 0)
    for x, y in nagel: schijf(g, x, y, [(5.6*f, 0), (5.6*f, .8), (5*f, 1.6), (4*f, 1.4), (3.4*f, 3.4), (2.2*f, 4.6), (.8*f, 5)], 5, STAAL)
    planken_(g, vak, -9, 6.3, 14)


BLOEM = unary_union([box(-12.6, -12.6, 12.6, 12.6)]+[Point(a*11.4, b*11.4).buffer(6.4, quad_segs=7) for a in (1, -1) for b in (1, -1)]+[Point(a*12, b*12).buffer(5.6, quad_segs=7) for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))])
STER = unary_union([box(-14.6, -14.6, 14.6, 14.6), Polygon([(0, -19), (19, 0), (0, 19), (-19, 0)])])


@recht(0, HOUT)
def fig_6(g): rooster(g, (286.4, 560, 413.4, 736), 308, 582.4, BLOEM, [(349.4, 583), (308, 624), (390.6, 624), (349.4, 665), (308, 706.4), (390.6, 706.4), (349.4, 747.4)], 1, [(308, 582.4), (390.8, 582.4), (349.4, 623.8), (308, 664.6), (390.8, 664.6), (349.4, 705.6)])


@recht(0, HOUT)
def fig_7(g): rooster(g, (286.4, 746.4, 413.4, 877.4), 348.8, 766, STER, [(306.4, 766), (390, 766), (348.8, 807.4), (306.4, 849), (390, 849), (348.8, 890)], 0, [(348.8, 766), (306.4, 807), (390, 807), (348.8, 848.6)], .72)


# ---- 8: een deur met twee getoogde lichten achter smeedwerk ----
def tralie_8(X, Y, vak):
    """Het tralievlak van fig. 8: staven met om en om een bol in een lijst en een knoop van vier krulletjes."""
    L = lambda P, b, n=5: LineString(vloei(P, n)).buffer(b, quad_segs=3); d = []; p = 13.3
    lijst_ = [L([(0, -9), (s*1, -7.4), (s*3.4, -5.9), (s*6.65, -5.6)], .5) for s in (1, -1)]; lijst_ = unary_union([*lijst_, *[schaal(e, 1, -1, origin=(0, 0)) for e in lijst_], *[box(s*6.65-.5, -6.1, s*6.65+.5, 6.1) for s in (1, -1)], Point(0, 0).buffer(2.5, quad_segs=6)])
    knoop_ = unary_union([Point(0, 0).buffer(1.5, quad_segs=5), *[L([(0, 0), (s*1.6, t*.7), (s*3.4, t*.9), (s*4.5, t*2.4), (s*3.8, t*4), (s*2.4, t*3.8), (s*2.2, t*2.8)], .55, 4) for s in (1, -1) for t in (1, -1)]]); M = box(*vak)
    for j in range(-3, 4):
        x = X+p*j; d.append(box(x-.55, vak[1], x+.55, vak[3]))
        for k in range(-1, 14): d.append(translate(lijst_ if (j+k) % 2 == 0 else knoop_, x, Y+p*k))
    return unary_union(d).intersection(M)


@recht(0, HOUT)
def fig_8(g):
    x0, x1, U = 472, 624.4, -8; kaderdeur(g, 456.6, 640.6, 539, 879, [(0, 0), (0, 3.6), (1, 4.4), (3.8, 4.4), (4.6, 3), (5.2, 1.6), (7.4, .8), (9.4, 1.8), (9.8, .2), (11.8, -1.6), (12.4, -4), (15.2, -5), (15.6, -8)], 0, 14)
    B = lambda c, d, y=717: Polygon([(c-32+d, y-d), *cirkelboog(c, 594.4, 32-d, 180, 0, stap=5), (c+32-d, y-d)]); C = (512.3, 584.6); P = [(c-32, 740.6, c+32, 857.4) for c in C]
    g.vlak((x0, 554, x1, 731), U, 14, N, [B(c, 0) for c in C]); g.vlak((x0, 731, x1, 879), U, 14, N, P)
    for c in C:
        w = [(c-32, 717), *cirkelboog(c, 594.4, 32, 180, 0, stap=5), (c+32, 717)]; q = B(c, 0); rand_(g, q, [(0, -8), (0, 1.8), (.8, 2.6), (2, 2.6), (2.6, 1.4), (3.4, 1), (4.2, -.6), (4.8, -8)], U, 1, N, 18); g.vlak(B(c, 1), U-11, 14, GLAS)
        glad(g, lambda c=c: [plaatje(g, e, 1.6, U-4) for e in delen(tralie_8(c-.6, 580.4, (c-28, 564, c+28, 718)).intersection(B(c, 4.2)))])
        for s in (1, -1):
            v = Polygon([(c+s*32, 562), (c+s*17, 562), *cirkelboog(c, 594.4, 35.4, 62, 26, stap=6)] if s > 0 else [(c-32, 562), (c-17, 562), *cirkelboog(c, 594.4, 35.4, 118, 154, stap=6)]).buffer(0); v = v.buffer(-.1); [plaatje(g, e, 1.4, U+.7, N) for e in delen(v.difference(v.buffer(-1.5, join_style=2)))]
        groefpaneel(g, (c-32, 740.6, c+32, 857.4), U, -7, -2, 1.6, [(0, 0), (0, 1.4), (1, 2), (2.4, 2), (3, .6), (4.8, 0), (5.4, -1.4), (7.6, -2.4), (8, -7)], 9); rand_(g, (c-16.4, 756, c+16.4, 841.6), [(-5.4, -2), (0, 0), (.6, .8), (1.4, 0)], U, 1, N, 6); g.vlak((c-15.4, 757, c+15.4, 840.6), U, 6)
    omtrek(g, 480, 617, -U-3, 14, [(7, 716.8), (7, 718.6), [(6.4, 719.2), (6, 720.4), (6.4, 721.6)], (6.6, 722), (6.6, 724), (4, 724.4), [(3.6, 725.4), (2, 727.8), (.4, 729)], (0, 729.4), (0, 731.4)]); g.vlak((x0, 867.6, x1, 879), U+2, 14); g.vlak((x0, 874.6, x1, 879), U+3.6, 14)


# ---- 9: een deur met briefpanelen, het einde van een vouw en de doorsnede ----
VOUW = [(0, 8.7), (2, 8.4), (4, 7.2), (5.6, 5.6), (6.7, 4.2), (7.4, 4.6), (8.6, 7), (9.7, 11), (10.6, 7.6), (12.3, 4.4), (15, 2.2), (19, .8), (24, .8), (28, 2), (31, 4.2), (33, 7), (34.5, 10.5)]


def spiegelpaar(P): return unary_union([Polygon(P).buffer(0), Polygon([(-x, y) for x, y in P]).buffer(0)]).buffer(.05)


def bloem_9(k):
    """De bloem op de steel aan het einde van een vouw (maten van 9a, as x=0)."""
    X, Y = np.abs(k.X), k.Y; k.op(np.where((X < 5.8) & (Y > 603) & (Y < 652), 15-X*1.5, 0)).bol(0, 655.4, 4.6, 5, 16)
    k.vorm(spiegelpaar([(0, 610), (3.6, 603), (6.4, 596.6), (11, 590.4), (11.6, 587.6), (5.2, 588), (4.6, 583.4), (0, 577.4)]), 14, 4, 8); Z = [(4.6, 607), (6.4, 601.4), (10, 596.8), (13.6, 594.6), (17, 595.2), (16.8, 599.6), (21.4, 600.2), (26, 604.6), (22.2, 609.4), (16.8, 609.4), (16, 614.4), (12, 618), (7.4, 618), (5, 620)]; k.vorm(spiegelpaar(Z), 11, 4, 6)
    for s in (1, -1): k.groef(vloei([(s*5.4, 611), (s*10, 606), (s*16, 604), (s*23, 604.6)], 5), 2.8, 4, 2); k.groef(vloei([(s*3.6, 607), (s*7, 598.6), (s*11.4, 593)], 5), 2.4, 5, 2); k.bult(s*9.6, 613.6, 4.4, 4.4, -14); k.groef([(s*2.6, 604), (s*5.6, 592)], 1.8, 3, 3)
    k.rug([(0, 579), (0, 606)], 3.4, 4)


def vouw(g, x, y0, y1, s, u, boven=1, onder=1, links=-34.5, rechts=34.5):
    """Een slag van het briefpaneel om de as x: ribben en hollen als schuine vlakken, met een geschulpt einde boven op y0 en gespiegeld onder op y1."""
    p = [(0, 632), *vloei([(7.4, 624), (8.6, 630), (13.6, 634.6), (21, 636)], 5), (25.4, 635), (28.6, 640.4), *vloei([(26, 642), (20.4, 647), (18.4, 655), (20.4, 663), (25, 668.6), (30, 671.6), (34.5, 676.4)], 5)]
    B_ = spiegelpaar([*p, (34.5, 1900), (0, 1900)]) if boven else box(-34.5, 577, 34.5, 1900); W = [(-a, h) for a, h in VOUW[:0:-1]]+VOUW; h_ = (y1-y0)/s
    q = B_.intersection(box(-40, 577, 40, 577+h_)); q = q.intersection(translate(schaal(B_, 1, -1, origin=(0, 0)), 0, 2*577+h_)) if onder else q

    def doe():
        for (a, ha), (b, hb) in zip(W, W[1:]):
            a_, b_ = max(a, links), min(b, rechts)
            if b_-a_ < .3: continue
            ha, hb = (ha+(hb-ha)*(v-a)/(b-a) for v in (a_, b_))
            for e in delen(q.intersection(box(a_, 0, b_, 2000))): e.area > .2 and schuin(g, [(y, -v) for v, y in e.exterior.coords[:-1]], (-b_, hb+3), (-a_, ha+3), 1, N)
    i = len(g.b.d); glad(g, doe); d = g.b.d[i:]; del g.b.d[i:]; H = g.H; g.b.d.append({'g': d, 'm': [round(v, 5) for v in (0, 0, s, x-s*H, 0, s, 0, -u, -s, 0, 0, H-y0+577*s)]})
    if links < -34:
        for y, z in ([(y0, 1)] if boven else [])+([(y1, -1)] if onder else []): zet_om(g, [s, 0, 0, x, 0, s, 0, -u, 0, 0, z*s, H-y-z*s*(H-577)], lambda h: veld(h, (-27, 576, 27, 661), 0, bloem_9, .6, .5, None, 7))


@recht(0, HOUT)
def fig_9(g):
    U, D = 0, -9; V = [(m-26, 578, m+26, 752) for m in (817.4, 893.2, 967)]; T = [(v[0], 540, v[2], 551) for v in V]
    g.vlak((767, 540, 785, 777.6), U, 12); g.vlak((1000, 540, 1017, 777.6), U, 12); g.vlak((785.2, 540, 999.8, 777.6), U-1, 12, N, [*V, *T]); L = [(-3.4, 0), (-3.2, 1.6), (-2, 2.4), (-.8, 2.2), (0, 1), (.4, -9)]
    for v in V: rand_(g, v, L, U-1, 1, N, 12); m = (v[0]+v[2])/2; g.vlak(v, D, 11); [vouw(g, m+a, 580, 750.4, .3125, D) for a in (-10.8, 10.8)]
    for v in T:
        x0, y0, x1, y1 = v; g.lijst([(x0, y0), (x0, y1), (x1, y1), (x1, y0)], L, U-1, 0, N, 12); g.vlak(v, D, 11); [vouw(g, (x0+x1)/2+a, y0, y1, .3125, D, 0, 0) for a in (-10.8, 10.8)]
    for x, y in ((771, 571), (781, 567), (771, 760), (781, 768), (1004, 571), (1013, 567), (1004, 760), (1013, 768), (856, 562), (928.4, 562), (856, 766), (928.4, 766)): g.vlak(Point(x, y).buffer(1.4, quad_segs=6), U+.8, 3)


@recht(0, HOUT)
def fig_9a(g):
    g.vlak((680, 575, 765.6, 745), 0, 8); vouw(g, 731, 577, 745, 1, 0, 1, 0); vouw(g, 662, 577, 745, 1, 0, 1, 0, 18)          # met een stuk van de slag ernaast


@recht(0, HOUT)
def fig_9b(g):
    """De doorsnede, rechtop gezet: stijl met profielen en twee panelen in hun groeven."""
    y = 817.5; S_ = lambda P: [*P, *[(x, 2*y-z) for x, z in P[::-1]]]
    stijl_ = S_([(827.6, 813.4), (812.6, 813.4), (812.6, 804.4), *[(816.6-4*math.cos(a), 804.4-4*math.sin(a)) for a in (math.pi*i/8 for i in range(1, 8))], (820.6, 804), *vloei([(821, 805), (825, 803.6), (827.4, 799.6), (828, 797.4)], 4), (829.6, 797), (831.4, 792.4), (902, 792.4), (903.8, 797), (906, 797.4), *vloei([(906.4, 799.6), (909, 803.4), (913.6, 805)], 4), (914, 804), *[(918-4*math.cos(a), 803.4-4*math.sin(a)) for a in (math.pi*i/8 for i in range(1, 8))], (922, 804.4), (922, 813.4), (905, 813.4)])
    rechts = S_([(907.4, 813.4), (936, 813.4), *vloei([(938, 813), (943, 810), (947, 805.4), (949.8, 798.8)], 5), *vloei([(950.2, 798.8), (953, 805.4), (957.6, 810.4), (964, 813), (971, 813), (978, 809.4), (984, 804), (987.4, 798.4)], 5), *vloei([(987.8, 798.4), (989.6, 802.6), (992, 806.6)], 4), *[(1002-10.4*math.cos(a), 811.4-10*math.sin(a)) for a in (math.pi*i/14 for i in range(2, 13))], *vloei([(1011.8, 806.6), (1014.4, 803), (1016.6, 798.4)], 4), (1016.8, 811)])
    links = S_([(825.2, 813.4), (784, 813.4), *vloei([(780, 812.8), (773, 809.6), (768.6, 805), (765.6, 799)], 5), (764.6, 804), (760.6, 807)])
    for p in (stijl_, rechts, links): g.vlak(Polygon(p).buffer(0), 0, 34, KOPS)
    g.vlak((760, 792.4, 1022, 842.6), -34.2, 46)


# ---- 10: een dubbele voordeur met bovenlichten en een triglievenfries ----
def haken(m, y, Q): return [Polygon([(m+s*a, y+t*b) for a, b in Q]).buffer(0) for s in (1, -1) for t in (1, -1)]


def verdiepveld(g, v, U, L, vloer, spiegel=None, rand=0., diep=10):
    """Een opening in een plaat: het profiel L langs de rand, een vloer en daarop zo nodig een opliggend veld."""
    q = g.vorm(v); w = L[-1][0]; rand_(g, q, L, U, 1, N, diep); g.vlak(q.buffer(-w+.4, join_style=2), U+vloer, diep-2)
    if spiegel is not None: k = q.buffer(-w-rand, join_style=2); g.vlak(k, U+spiegel, diep-4)


GROEF_ = [(0, 0), (0, .9), (.8, .9), (1.2, .2), (1.4, -3)]


def rank_(k, m, y, P, h=1.):
    """Een rank van twee krullen met bladeren aan weerszijden van m; P = [(afstand, dy, straal, kant), ...]."""
    for s in (1, -1):
        for x, d, r, kant in P:
            b = 0 if kant*s > 0 else 180; k.streng(spiraal(m+s*x, y+d, r, kant*s, b, 1.4), r*.36, 3.4*h, 1, r*.24); k.bol(m+s*x, y+d, r*.36, r*.36, 4*h)
            for a, l in ((25, 1.5), (80, 1.35), (-45, 1.4)): e = math.radians(a if kant > 0 else -a); k.blad([(m+s*x+s*r*.7*math.cos(e), y+d-r*.7*math.sin(e)), (m+s*x+s*r*l*math.cos(e+.3), y+d-r*l*math.sin(e+.3))], r*.62, 3.6*h, 1, .8)


@recht(0, HOUT)
def fig_10(g):
    c, U = 178.4, -8; x0, x1 = 81, 275.8; kaderdeur(g, 76.8, 280, 862, 1477, [(0, 0), (0, 3), (.8, 3.8), (2.6, 3.8), (3.2, 2.6), (3.4, .4), (4.2, -.2), (4.4, U)], 0, 16)
    # het bovenlicht
    v = (87, 874, 270.4, 1017.6); g.vlak((x0, 866, x1, 1022), U, 12, N, [v]); rand_(g, v, [(-1, 0), (-.8, 1.4), (0, 2), (1, 1.4), (1.6, 0), (3, -1.4), (3.4, -9)], U, 1, N, 18); g.vlak((v[0]+1, v[1]+1, v[2]-1, v[3]-1), U-8, 18, GLAS)
    balk(g, x0-.4, x1+.4, [(-18, 1021.4), (U+1.4, 1021.4), (U+1.4, 1025.6), (U+3, 1026), (U+3, 1027.4), *[(U+4+1.6*math.sin(math.pi*i/8), 1027.6+2.6*i/8) for i in range(9)], (U+4.4, 1030.6), (U+4.4, 1034.6), (U+2, 1035.4), (U-1, 1037.6), (U-1, 1040.6), (-18, 1040.6)])
    # twee lage lichten met een gegroefde stijl ertussen
    L = [(c-93.4, 1044.2, c-11.4, 1085), (c+11, 1044.2, c+94.4, 1085)]; g.vlak((x0, 1040, x1, 1090.4), U, 12, N, L)
    for v in L: rand_(g, v, [(-.6, 0), (-.4, 1.2), (.4, 1.4), (1.2, .6), (2, .2), (2.2, -2), (4.2, -2.6), (5.6, -3.6), (6, -9)], U, 1, N, 18); g.vlak((v[0]+2, v[1]+2, v[2]-2, v[3]-2), U-8, 18, GLAS)
    balk(g, x0-.4, x1+.4, [(-18, 1089.8), (U+3, 1089.8), (U+3.4, 1091.4), (U+5.6, 1092.6), (U+5.6, 1094.6), (U+4.4, 1095.2), (U+4.4, 1097.4), (U+3, 1098), (U+3, 1101.4), (U+4, 1101.8), (U+4, 1104.4), (U+1, 1104.8), (-18, 1104.8)])
    # het fries: vierkante velden en triglieven
    V = [(c+s*a-7.4, 1106.8, c+s*a+7.4, 1120.8) for s in (1, -1) for a in (17.4, 52.4, 87.4)]; g.vlak((x0, 1104, x1, 1126.4), U, 12, N, V)
    for v in V: verdiepveld(g, v, U, [(0, 0), (0, .8), (.8, .8), (1.2, -2.6), (2.6, -2.6)], -2.6, -.4)
    for a in (-70, -35, 0, 35, 70):
        x = c+a; plan(g, [(x-6.4, 8), (x-6.4, -U-1.6), *[(x+k*4.1+1.5*math.cos(e), -U-2+1.7*math.sin(e)) for k in (-1, 0, 1) for e in (math.pi-math.pi*i/8 for i in range(9))], (x+6.4, -U-1.6), (x+6.4, 8)], 1126.4, 1106.6); g.vlak((x-6.6, 1104, x+6.6, 1106.8), U+2.8, 6)
    balk(g, x0-.4, x1+.4, [(-18, 1126), (U+3.6, 1126), (U+3.6, 1127.6), (U+.6, 1129.6), (U+.6, 1130.4), (-18, 1130.4)])
    # de middenstijl
    for y0, y1, a, b in ((1040.4, 1090, 1043, 1086.4), (1130.2, 1353, 1133, 1352.6)): fl = [(c+1.8*math.cos(e), (b if math.sin(e) < 0 else a)-1.8*math.sin(e)+(1.8 if math.sin(e) >= 0 else -1.8)) for e in (2*math.pi*i/24 for i in range(24))]; g.vlak((c-7.4, y0, c+7.4, y1), U+1.6, 8); g.vlak((c-4.4, y0, c+4.4, y1), U+4.6, 8, N, [Polygon(fl)]); g.vlak(Polygon(fl).buffer(.2), U+2.8, 8)
    g.vlak((c-7.4, 1352, c+7.4, 1458), U+1.6, 8); omtrek(g, c-4.4, c+4.4, -U-4.6, 10, [(0, 1352.4), [(1, 1353), (1.4, 1354.4), (1, 1355.8)], (.4, 1356), (.4, 1357.4), [(1.6, 1358), (2.4, 1359.6), (1.6, 1361.2)], (1, 1361.6), (1.6, 1363.4), (2.4, 1364), (2.4, 1367)]); g.vlak((c-4.4, 1366.6, c+4.4, 1454), U+4.6, 8); omtrek(g, c-7, c+7, -U-2, 10, [(0, 1452.6), [(.6, 1454), (2, 1456), (3, 1457.4)], (3, 1457.8), (3, 1476.8)])
    for m in (c-52.4, c+52.4): vleugel_10(g, m, U, x0 if m < c else c+7.2, c-7.2 if m < c else x1)


def vleugel_10(g, m, U, x0, x1):
    F = U+4; g.vlak((x0, 1130, x1, 1477), U, 12); g.vlak((m-34.6, 1143.8, m+34.6, 1176), U+1.8, 8)
    omtrek(g, m-34.4, m+34.4, -F, 14, [(7.6, 1163.4), (7.6, 1164.6), (7, 1165), (7, 1170), (5.2, 1170.4), [(4.6, 1171.6), (2.6, 1173), (1.6, 1174.6)], (1.2, 1175), (1.2, 1176.4)]); g.geveltop(m-40.4, m+40.4, 1163.8, 1147.6, 'r1+1.6 r2+2 r2.6 k2+1.6 r3+1.6 r2', 'r.4+1 k1.6+2 r.6', F+.4, F-1, True, diep=12)
    # het fries en de sponning
    v = (m-31.6, 1177.8, m+31.6, 1185.6); g.vlak((m-34.4, 1176, m+34.4, 1187), F, 12, N, [v]); verdiepveld(g, v, F, GROEF_, -3, -.6); omtrek(g, m-34.4, m+34.4, -F, 14, [(0, 1185.8), (1, 1186), (1, 1187), [(2, 1187.4), (2.6, 1188.6), (2, 1189.8)], (1, 1190), (1, 1191)])
    # het kruisvormige veld met de vier hoekblokken
    K = [(-21.8, -36.6), (-7.8, -36.6), (-7.8, -50), (10.2, -50), (10.2, -36.6), (23, -36.6), (23, 36.8), (10.2, 36.8), (10.2, 50), (-7.8, 50), (-7.8, 36.8), (-21.8, 36.8)]; P = Polygon([(m+a-.6, 1253.6+b) for a, b in K]); H_ = P.buffer(9.2, join_style=2); B = [(m+s*28-5.6, y-5.8, m+s*28+5.6, y+5.8) for s in (1, -1) for y in (1197.8, 1309.4)]
    g.vlak((m-34.4, 1190.6, m+34.4, 1317.4), F, 12, N, [H_, *B]); rand_(g, H_, [(0, 0), (0, 1.6), (.8, 2.2), (2.4, 1.4), (3, -.8), (4, -1), (4.4, -3.4), (5.6, -3.4), (6, -1.8), (8, -1.8), (8.4, -5), (9.6, -5)], F, 1, N, 12); g.vlak(H_.buffer(-9, join_style=2), F-5, 10); g.vlak(P.buffer(-.9, join_style=2), F-2, 6)
    for v in B: verdiepveld(g, v, F, [(0, 0), (0, .8), (.8, .8), (1.2, -3), (2.2, -3)], -3); w = (v[0]+2.2, v[1]+2.4, v[2]-2.2, v[3]-2.4); g.vlak(w, F-1, 6); piramide(g, w, F-1, 3.2, N)
    omtrek(g, m-34.4, m+34.4, -F, 14, [(.4, 1316.6), (.4, 1319), [(1, 1319.4), (1.6, 1321), (3, 1322.6)], (3.4, 1323), (3.4, 1324.2), (5.2, 1324.8), (5.2, 1329.6), [(4.4, 1330), (2, 1331.2), (1, 1332.4)], (.4, 1332.8), (.4, 1334)])
    # het fries met een langwerpig veld tussen twee rankjes
    v = (m-31, 1337.6, m+31, 1351.6); g.vlak((m-34.4, 1333.4, m+34.4, 1355), F, 12, N, [v]); verdiepveld(g, v, F, [(0, 0), (0, .8), (.7, .8), (1.1, -3)], -3); w = (m-13.4, 1339.6, m+14.4, 1349.6); g.vlak(w, F-.4, 6, N, [(w[0]+2, w[1]+2, w[2]-2, w[3]-2)]); g.vlak((w[0]+3.2, w[1]+3.2, w[2]-3.2, w[3]-3.2), F-.4, 6)
    for s in (1, -1): x = m+.4+s*17.4; [g.vlak((x+s*a-.9, 1340, x+s*a+.9, 1349.4), F-1, 6) for a in (0, 2.4)]
    veld(g, (m-30.4, 1338, m+31, 1351.4), F-3, lambda k: rank_(k, m+.4, 1344.6, [(25, 0, 3.4, 1)], .8), .4)
    omtrek(g, m-34.4, m+34.4, -F, 14, [(0, 1354.4), [(2, 1355), (3, 1356.8), (2, 1358.4)], (1, 1358.8), (1, 1361), [(1.4, 1362), (3.2, 1363.6), (4.4, 1364)], (5, 1364.4), (5, 1366), (5.4, 1366.4), (6, 1368.6)])
    # het onderpaneel met vier haken om een diamant
    y, G = 1408, F+5.6; Q = haken(m, y, [(3, 34), (34.6, 34), (34.6, 2.6), (21, 2.6), (21, 21), (3, 21)]); D = (m-18, y-17.6, m+17.6, y+17.6); g.vlak((m-40.4, 1368.4, m+40.4, 1448), G, 16, N, [*Q, D])
    for q in Q: verdiepveld(g, q, G, [(0, 0), (0, .9), (.8, 1.2), (1.8, .8), (2.2, -3), (3.6, -3)], -3, -.8)
    verdiepveld(g, D, G, [(0, 0), (0, .9), (.8, .9), (1.2, -3), (2.4, -3)], -3); g.vlak((D[0]+2.6, D[1]+2.6, D[2]-2.6, D[3]-2.6), G-1.4, 6); piramide(g, (D[0]+2.6, D[1]+2.6, D[2]-2.6, D[3]-2.6), G-1.4, 7, N)
    omtrek(g, m-39.4, m+39.4, -G, 14, [(1, 1447.4), (-.2, 1448), (-.2, 1453), (.8, 1453.4), [(1.4, 1454.6), (2.6, 1456.4), (3.8, 1457.6)], (4.2, 1458), (4.2, 1476.8)])


# ---- 12: een voordeur met een getoogd bovenlicht en een aedicula om het deurlicht ----
@recht(0, HOUT)
def fig_12(g):
    c, U = 920.4, -8; S_ = lambda h, y, top, b: [(c-h, b), *segment(c-h, c+h, y, top, 2), (c+h, b)]; E, O = Polygon(S_(97.4, 888.4, 869.4, 1479)), Polygon(S_(93.4, 891.4, 874, 1490)); g.vlak(E.difference(O), 1.4, 18); g.lijst(S_(93.4, 891.4, 874, 1479), [(0, -16), (0, 2), (.8, 2.8), (2, 2.8), (2.6, 1.6)], 0, 0, N, 16)
    g.vlak(O.intersection(box(0, 0, 2e3, 1031)).buffer(.4), U-8, 20, GLAS); rand_(g, O.intersection(box(0, 0, 2e3, 1030.4)).buffer(-.1), [(0, 0), (0, 1), (.8, 1), (1.6, -.4), (2, -9)], U, 1, N, 18)
    balk(g, c-93.4, c+93.4, [(-18, 1029.4), (U+1.6, 1029.4), (U+1.6, 1031), (U+3, 1031.4), (U+3, 1032.8), (U+4.4, 1033.4), (U+4.4, 1035.4), (U+6, 1036), (U+6, 1039.4), (U+3, 1040.4), (U, 1042.2), (-18, 1042.2)])
    # het liggende paneel en het kalf
    v = (839.8, 1053.4, 1000.4, 1120.4); g.vlak((c-93.4, 1042, c+93.4, 1131), U, 12, N, [v]); w = (861, 1075.4, 977.6, 1099.4); rand_(g, v, [(0, 0), (0, 1.6), (.8, 2.4), (2.4, 1.8), (3, -1), (4.8, -1), (6, -2.4), (6.6, -4.6), (8.4, -4.6), (9, -3.4), (10.2, -3.6), (10.6, -6)], U, 1, N, 12); g.vlak((v[0]+10, v[1]+10, v[2]-10, v[3]-10), U-6, 10, N, [w]); verdiepveld(g, w, U-6, [(0, 0), (0, 1), (.8, 1), (1.2, -2.8), (2.4, -2.8)], -2.8, 1, 0, 12)
    balk(g, c-93.4, c+93.4, [(-18, 1130.6), (U+2, 1130.6), (U+2, 1132.4), (U+3.6, 1133), (U+3.6, 1135), (U+5.4, 1135.8), (U+5.4, 1140), (U+2, 1140.6), (-18, 1140.6)]); m = 919.2; g.vlak((c-93.4, 1140, c+93.4, 1479), U, 12, N, [Polygon([(m-32, 1341.6), *cirkelboog(m, 1255.4, 32, 180, 0, stap=4), (m+32, 1341.6)])])
    # de zijpilasters
    for s in (1, -1):
        a, b = sorted((c+s*69.2, c+s*93.4)); F = U+5; l, r = (1, 0) if s > 0 else (0, 1); V = [(c+s*82.6-7.8, 1170.6, c+s*82.6+7.8, 1349.6), (c+s*82.6-7.8, 1372.4, c+s*82.6+7.8, 1439.6)]; g.vlak((a, 1153, b, 1444), F, 10, N, V); [verdiepveld(g, e, F, GROEF_, -3, -.4) for e in V]
        omtrek(g, a, b, -F, 12, [(6.4, 1140), (6.4, 1141.6), [(5.4, 1142.2), (4.6, 1144), (4.4, 1145)], (4, 1145.4), (4, 1147.6), (3.2, 1148), [(2.8, 1149), (1.6, 1150.6), (1, 1152)], (.8, 1152.2), (.8, 1153.6)], l, r); omtrek(g, a, b, -F, 12, [(0, 1162), [(1.8, 1162.4), (2.6, 1163.4), (1.8, 1164.4)], (.8, 1164.8), (.8, 1166.4)], l, r)
        for y in (1351.6, 1364): omtrek(g, a, b, -F, 12, [(0, y), [(2, y+.6), (3, y+2), (2, y+3.6)], (.6, y+4), (.6, y+5)], l, r)
        omtrek(g, a, b, -F, 12, [(0, 1441.4), (.8, 1442), (.8, 1443.4), [(1.6, 1444.4), (3.2, 1446.6), (4.8, 1448)], (5.2, 1448.4), (5.2, 1478.8)], l, r)
    aedicula_12(g, m, U)


def boogfronton(g, m, r, y, cy, L, u):
    """Een segmentvormig fronton in vlakke banden, plat afgesneden op de kroonlijst: straal r om (m, cy); L = [(van, tot, voorvlak), ...] vanaf de buitenrand."""
    schijf_ = lambda d: Polygon(cirkelboog(m, cy, r-d, 180, 0, stap=1.5)).buffer(0).intersection(box(0, 0, 2e3, y))
    for a, b, v in L: [plaatje(g, e, 12+v, u+(v-12)/2, N) for e in delen(schijf_(a).difference(schijf_(b)))]
    plaatje(g, schijf_(L[-1][1]-.2), 8, u-8, N)


def ranken_12(g, m, y, u):
    """Een fries met een rozet tussen twee krullende ranken met bladeren."""
    bloem(g, m, y, 5.8, 6, u, N, 1)
    for s in (1, -1):
        X = lambda *P: [(m+s*a, y+b) for a, b in P]; steel(g, vloei(X((4.6, 5), (9, 6.6), (14, 5.6), (18, 1.6), (21.4, -3), (26, -5.4), (30.6, -3), (31.4, 1.6), (28, 4.8), (24.4, 3.4), (24.2, .4), (26.4, -.8)), 6), 1.1, .7, u, 1.5, N); bol(g, m+s*27, y+.6, 1.5, 1.5, None, 0, 2, u, mat=N)
        for a, b, l, w, d in ((11, 5, 8, 3.6, -8), (13.6, 3.6, 7.4, 3.2, 28), (17, 1.6, 7, 3, -22), (19.6, 0, 6.4, 3, 74), (18, 5, 5.4, 2.6, 120), (30.4, 3.8, 5, 2.6, 150), (22, -4, 4.4, 2.4, -40)): bloemblad(g, m+s*a, y+b, l, w, s*d, 1.8, u, .8, N)
        for d in (-90, -52, -128, -20, -160): bloemblad(g, m+s*36.6, y, 6.4 if d == -90 else 7, 3, s*d, 1.8, u, .6, N)


def aedicula_12(g, m, U):
    F = U+6; V = F+3; X = lambda s, a, b: sorted((m+s*a, m+s*b)); boog = lambda r, y=1341.4, z=1255.4: Polygon([(m-r, y), *cirkelboog(m, z, r, 180, 0, stap=4), (m+r, y)])
    # het fronton, het fries met ranken en de architraaf
    omtrek(g, m-50.6, m+50.6, -F, 14, [(5.6, 1177.8), (5.6, 1179), (5, 1179.4), (5, 1183.6), (3.6, 1184), [(3, 1185), (1.6, 1186.4), (.6, 1187.6)], (.4, 1188), (.4, 1189)]); g.lijst(cirkelboog(m, 1254.2, 94.4, 180-53.2, 53.2, stap=3), [(0, 2.6), (.9, 3), (1.2, 3.2), (2.6, 3.6), (4.2, 4.8), (5.8, 6.8), (6.8, 8), (7, 8.8), (8.6, 9.2)], F, 0, N, 14); boogfronton(g, m, 94.5, 1178.4, 1254.2, [(0, 1.9, 2.4), (1.9, 3, .8), (3, 5.6, 1.4), (5.6, 7, .2)], F)
    g.vlak((m-50.6, 1188, m+50.6, 1206), F-1, 14); ranken_12(g, m, 1197, F-1)
    for s in (1, -1):
        a, b = X(s, 37.4, 50.6); g.vlak((a, 1188, b, 1206), F+1, 14); [g.vlak((a+x, 1191.6, a+x+2, 1206), F+2.4, 6) for x in (2.2, 5.6, 9)]; g.vlak((a+.8, 1189, b-.8, 1192), F+2.8, 6)
    omtrek(g, m-50.6, m+50.6, -F, 14, [(2.6, 1205.2), (2.6, 1206.6), (1.6, 1207), (1.6, 1208.6), (.8, 1209), (.8, 1210.4), (0, 1210.8), (0, 1212.4)])
    # het vlak om de boog
    L_ = boog(31.6); T = [Polygon([(m+s*33.2, 1216), (m+s*15, 1216), *cirkelboog(m, 1255.4, 40.4, *((68, 36) if s > 0 else (112, 144)), stap=6), (m+s*33.2, 1229.6)]).buffer(0) for s in (1, -1)]; g.vlak(box(m-38, 1212, m+38, 1341.4).difference(L_), F-3, 16, N, T)
    for t in T: t = t.buffer(-.1); g.vlak(t, F-5, 14); [plaatje(g, e, 1.6, F-3, N) for e in delen(t.difference(t.buffer(-1.2, join_style=2)))]; k = t.buffer(-2.6, join_style=2); k.area > 3 and piramide(g, max(delen(k), key=lambda e: e.area).simplify(.5), F-4.8, 2, N)
    g.lijst([(m-31.6, 1258.6), *cirkelboog(m, 1255.4, 31.6, 180, 0, stap=4), (m+31.6, 1258.6)], [(0, -12), (0, .6), (.8, 1.2), (2.4, 1.2), (2.8, 2.2), (4.2, 2.6), (4.6, 1.4), (5.8, 1), (6, 0)], F-3, 0, N, 14); wigsteen(g, (m-5, m+4.6), (m-3.8, m+3.6), [(F+2.6, 1212.4), (F+1.6, 1224.6)], 6)
    for s in (1, -1): a, b = X(s, 31.4, 38); g.vlak((a, 1258.4, b, 1264.4), F-1, 14); g.vlak((a, 1258.4, b, 1260.4), F-.2, 14)
    g.vlak(L_.buffer(.3), U-7, 16, GLAS); rand_(g, L_, [(0, 0), (.1, -2), (.9, -2), (1.2, -9)], F-3, 1, N, 16); trek(g, 'licht 12', (886, 1222, 951.6, 1341), L_.buffer(-.8), 2.2, F-7, van=B_38, niveau=.62, sluit=.25, klein=.6)
    # de pilasters
    for s in (1, -1):
        p = m+s*44; a, b = p-6.6, p+6.6; g.vlak((a, 1212, b, 1341), V-1.4, 14); omtrek(g, a, b, -V, 14, [(3.6, 1211.8), (3.6, 1213), [(2.8, 1213.4), (2, 1215)], (1.6, 1215.2), (1.6, 1216.4), (0, 1217), (0, 1224.2), [(1.2, 1224.6), (2, 1225.8), (1.2, 1227.2)], (.4, 1227.6), (.4, 1229)])
        plan(g, [(a, 14), (a, -V), *[(p+k*4.1+1.5*math.cos(e), -V+1.5*math.sin(e)) for k in (-1, 0, 1) for e in (math.pi-math.pi*i/8 for i in range(9))], (b, -V), (b, 14)], 1294, 1229.6); [g.vlak((a, y0, b, y1), V, 14) for y0, y1 in ((1228.6, 1229.8), (1293.8, 1297))]; omtrek(g, a, b, -V, 14, [(.6, 1296.4), [(1.8, 1297), (2.2, 1298.4), (1.8, 1299.6)], (1.4, 1300), (1.4, 1302), [(2, 1302.6), (2.2, 1304), (1.6, 1305.4)], (.4, 1305.8), (0, 1306.6)])
        v = (a+1.6, 1307, b-1.6, 1339.4); g.vlak((a, 1306, b, 1341), V, 14, N, [v]); verdiepveld(g, v, V, [(0, 0), (0, .6), (.6, .6), (.9, -2.4)], -2.4); w = (v[0]+1, v[1]+1, v[2]-1, v[3]-1); kopvlakken(g, w, (p, 1312.6), (p, 1333.8), V-2.4, 3)
        omtrek(g, a, b, -V, 14, [(0, 1340), [(1.4, 1340.4), (2, 1342), (1.4, 1343.4)], (.6, 1343.8), [(.8, 1345), (2.2, 1346)], (3, 1346.4), (3.4, 1347.4), (3.4, 1353)])
    balk(g, m-38, m+38, [(-18, 1340.6), (F-1, 1340.6), (F-1, 1345.6), (F, 1346), (F, 1348.6), (F+.8, 1349.4), (F+.8, 1353), (-18, 1353)])
    # de waterlijst met de brievenbus
    omtrek(g, m-50.6, m+50.6, -F, 14, [(10.4, 1352.6), [(11, 1353), (11.4, 1354.4), (10.4, 1355.8), (8, 1357.6)], (6.4, 1358), (6.4, 1360), (5.6, 1360.4), (5.6, 1363), [(5, 1363.6), (2.6, 1365.4), (.8, 1367.4)], (.4, 1367.8), (.4, 1369)])
    omtrek(g, m-14, m+15, -F-8, 14, [(3, 1352), [(3.4, 1353), (2.8, 1355), (.6, 1358)], (.2, 1358.4), (.2, 1367.4)]); g.vlak((m-11, 1360.4, m+12, 1366.6), F+8.8, 4); [bol(g, m+a, 1363.4, 2.6, 2.6, None, 0, 2.8, F+8.8) for a in (-8, 9)]; g.vlak((m-4.4, 1361.6, m+5.4, 1365.4), F+9.4, 4)
    # het onderpaneel
    v = (m-48.4, 1371, m+46.8, 1440); w = (m-43.4, 1376.4, m+42, 1435.4); g.vlak((m-50.6, 1368, m+50.6, 1444), F, 14, N, [v]); verdiepveld(g, v, F, [(0, 0), (0, 1.6), (.8, 2.2), (2, 1.4), (2.6, 0), (3.4, -.4), (3.8, -3), (5.4, -3), (5.8, -1.4)], -3, None, 0, 12); q = m-.4; y = 1406; Q = haken(q, y, [(2.8, 23.6), (36.6, 23.6), (36.6, 2.2), (23.8, 2.2), (23.8, 10.4), (2.8, 10.4)]); D = (q-19, y-6.4, q+19, y+6.4)
    g.vlak((w[0]+.6, w[1]+.4, w[2]-.6, w[3]-.4), F-1.4, 10, N, [*Q, D]); [verdiepveld(g, e, F-1.4, [(0, 0), (0, .8), (.7, .8), (1.1, -3), (2.2, -3)], -3, .4) for e in Q]; verdiepveld(g, D, F-1.4, [(0, 0), (0, .8), (.7, .8), (1.1, -3)], -3); z = (D[0]+1.8, D[1]+1.8, D[2]-1.8, D[3]-1.8); kopvlakken(g, z, (q-14, y), (q+14, y), F-3, 3.6); g.vlak(z, F-3, 6)
    omtrek(g, m-50.6, m+50.6, -F, 14, [(0, 1441.4), (.8, 1442), (.8, 1444), [(1.6, 1444.8), (3.4, 1446.8), (5, 1448)], (5.8, 1448.4), (5.8, 1478.8)])


# ---- 11: een poort met een korfboog, twee deuren en een medaillon; links rijk, rechts strak ----
M11, T11 = 547.5, -14
groot = lambda d, y=1470, stap=3: korfpad(M11, 1088, 169, 116, 102, d, y, stap)
klein_ = lambda c, d, y=None: korfpad(c, 1088, 35, 20, 14, d, y, 5)


def halve_boog(d, s, y=1470, stap=3):
    """De linker- (s=-1) of rechterhelft van de grote boog op afstand d, van de voet naar de kruin of omgekeerd."""
    p = [q for q in groot(d, y, stap) if (q[0]-M11)*s > .5]; k = (M11, 972-d); return [*p, k] if s < 0 else [k, *p]


def langs_boog(pad, d0, d1, steek, vul, begin=0.):
    """Blokjes langs een boog tussen de afstanden d0 en d1, met `steek` hart op hart en `vul` als breedte."""
    P, Q, m_ = (np.array(pad(d)) for d in (d0, d1, (d0+d1)/2)); l = np.r_[0, np.cumsum(np.hypot(*np.diff(m_, axis=0).T))]; op = lambda A, t: (float(np.interp(t, l, A[:, 0])), float(np.interp(t, l, A[:, 1]))); n = round((l[-1]-begin)/steek); w = (l[-1]-begin)/n
    return [Polygon([op(P, a), op(Q, a), op(Q, b), op(P, b)]) for a, b in ((begin+w*(i+.5)-vul/2, begin+w*(i+.5)+vul/2) for i in range(n))]


def schuin_vak(g, P, U, a, b, diep=3., mat=N, cel=.6):
    """Een verdiept veld met een schuine dagkant: een rand, een donkere groef, een vloeiende helling en een vlak midden."""
    treden_(g, P, [(a*.45, U-.6), (a, U-diep)], mat, 10); x0, y0, x1, y1 = P.bounds; k = Klei((x0-2, y0-2, x1+2, y1+2), cel); d = k.masker(P); k.h = np.where(d > a-.7, 1+np.clip((d-a)/(b-a), 0, 1)*(diep-1), 0.); k.klaar(g, U-diep-.9, mat, .2, None, 1, 20); g.vlak(P.buffer(-.4), U-diep-.6, 8, mat)
    [plaatje(g, e.simplify(.03), 2, U-1.4, mat) for e in delen(P.buffer(-b, join_style=2, mitre_limit=8)) if e.area > 2]


def koord_11(g, weg, r, steek, uit, helling=32, mat=N):
    """Een gedraaid koord met lange, schuine strengen."""
    def maak():
        l = LineString(g.weg(weg)); n = max(1, round(l.length/steek)); d = l.length/n
        for i in range(n): p, q = [l.interpolate(max(0, (i+.5)*d+e)) for e in (-.3, .3)]; bol(g, (p.x+q.x)/2, (p.y+q.y)/2, r/math.sin(math.radians(helling))*.92, steek*math.sin(math.radians(helling))*.52, None, richting((p.x, p.y), (q.x, q.y))+helling, r*.9, uit, mat=mat)
    g.samen(maak)


@recht()
def fig_11(g):
    m, T, S = M11, T11, -4; x0, x1, X0, X1 = 341.6, 754, 306, 790; W = Polygon(groot(.2, 1480)); B_ = Polygon(groot(37.3, 1480)); wand = box(x0, 916, x1, 1478); L, R = 460.2, 634.4
    zwik = [e for e in delen(box(351, 937.6, 745, 1100).difference(Polygon(groot(48.4, 1480)))) if e.area > 200]; g.vlak(wand.difference(B_), 0, 40, N, zwik); [schuin_vak(g, P, 0, 3, 8.4) for P in zwik]
    for a, b in ((X0, x0+.4), (x1-.4, X1)): g.vlak((a, 916, b, 1478), S, 30)
    # de kroonlijst
    K_ = [(8.4, 908.6), [(9.8, 910.6), (10.2, 913.2), (9.4, 915.4)], (8, 916.8), (5.6, 917.2), (5.6, 919.6), (2.4, 920), [(1.2, 921.8), (1, 923.6), (2, 925.2)], (2.6, 925.8), (2.6, 928.4)]; omtrek(g, x0, x1, 0, 20, K_); omtrek(g, X0, x0, -S, 20, K_, 0, 0); omtrek(g, x1, X1, -S, 20, K_, 0, 0); g.vlak((X0, 908.6, X1, 917), S, 30)
    # de archivolt, links met tanden en blokjes
    A0, A1 = [(0, T-8), (0, -8.6)], [(13, -8.6), (13, -6.8), (15, -6.6), (15, -5.9), (20, -4.6), (20, -3.4), (22.3, -3.4), (22.3, -2.8), (24, -2.7), (26, -2), (27.6, -.8), (28.5, -.4)]; A2 = [(35.5, 1.6), (37.5, 1.6), (37.5, -4)]
    for s, B, C_ in ((-1, [(1.2, -8.6), (1.2, -12), (11.8, -12), (11.8, -8.6)], [(28.5, -2.2), (35.5, -2.2)]), (1, [], [(28.5, -1.4), (35.5, -1.4)])):
        for e in stukken_11(halve_boog(0, s, 1470, .3), (430, 477, 524) if s < 0 else (569.6, 616)): g.lijst(e, [*A0, *B, *A1, *C_, *A2], 0, 0, N, 26); g.b.d[-1][2] = [round(v, 3) for x, y in e for v in (x, g.H-y)]
    for d0, d1, steek, vul, y, a, b in ((1.4, 11.6, 10.6, 7, 1407, -8.8, 5), (29.3, 34.8, 13.8, 7.6, 1470, .2, 4)): pad_ = lambda d, y=y: halve_boog(d, -1, y); [plaatje(g, e, b, a-b/2, N) for e in langs_boog(pad_, d0, d1, steek, vul)]
    # het boogveld met het medaillon en vier velden
    ring_ = Point(m, 1015.5).buffer(43.4, 40); k47 = [Polygon(klein_(c, 47, 1200)) for c in (L, R)]; vak = Polygon(groot(-7, 1200)).difference(unary_union([ring_, *k47])); V = [e for c in (box(300, 900, m-10, 1070), box(m+10, 900, 800, 1070)) for e in delen(vak.intersection(c)) if e.area > 900]; V = [max(delen(e.intersection(box(395, 975, 700, 1046.6))), key=lambda q: q.area) for e in V]
    wig_ = max(delen(box(520, 1052, 575, 1080.8).difference(unary_union([Point(m, 1015.5).buffer(43.4, 40), *k47]))), key=lambda e: e.area if e.contains(Point(m, 1070)) else 0); open_ = [Polygon(klein_(c, 27.4, 1480)) for c in (L, R)]; g.vlak(W, T, 26, N, [*open_, *V, wig_, Point(m, 1015.5).buffer(25.4, 30)])
    for P in V: schuin_vak(g, P, T, 3, 9.4)
    schuin_vak(g, wig_, T, 2.2, 6); [voeglijn(g, p, q, T, .5) for p, q in (((427.6, 1033.6), (424, 1024.6)), ((492, 1033.6), (495.4, 1024.8)), ((604.6, 1034), (601.4, 1025.4)), ((663.6, 1034), (666.6, 1025.4)))]
    medaillon_11(g, m, 1015.5, T)
    # de deuropeningen
    for c, rijk in ((L, 1), (R, 0)): deur_11(g, c, T, rijk)
    pijler_11(g, m, T); post_11(g, x0, x1, X0, X1, S)
    # de treden
    for y0, y1, u in ((1415, 1431, -10), (1431, 1446, 4), (1446, 1461.4, 18)): balk(g, x0+36.6, x1-37.2, [(-40, y0), (u+1, y0), *[(u+1+2.4*math.sin(math.pi*i/8), y0+5.2*i/8) for i in range(1, 8)], (u+1, y0+5.2), (u, y0+5.4), (u, y1), (-40, y1)])
    balk(g, 354.8, 740, [(-30, 1461.2), (47.6, 1461.2), (48.4, 1462), (48.4, 1465.2), (47.6, 1466), (46, 1466), (-30, 1466)]); g.vlak((357.4, 1465.6, 737.6, 1477.4), 45, 30)


def stukken_11(p, X):
    """Een boogpad in stukken geknipt bij de x-en X, zodat de voegen tussen de boogstenen zichtbaar zijn."""
    i = [0, *sorted(min(range(len(p)), key=lambda j: abs(p[j][0]-x)+(0 if p[j][1] < 1070 else 99)) for x in X), len(p)-1]; uit = []
    for a, b in zip(i, i[1:]): j = sorted({a, a+3, *range(a+10, b-9, 10), b-3, b}); uit.append([p[k] for k in j])
    return uit


def medaillon_11(g, x, y, T):
    """Een vrouwenkop met wapperend haar in een ronde lijst met een koord."""
    kring(g, x, y, 25.4, [(0, -8), (0, .8), (.8, 1.8), (2.8, 1.8), (3.4, .4), (4.4, -.4), (5.4, -1), (10.4, -1), (10.8, .8), (12.2, .8), (12.4, 0)], T, N, 8); koord_11(g, [(x+33.2*math.cos(e), y-33.2*math.sin(e)) for e in (2*math.pi*i/72 for i in range(73))], 2.5, 6.2, T-1, 34)
    g.vlak(Point(x, y).buffer(25.8, 30), T-6, 12)
    def maak(k):
        rand__ = [(0, -23.4), (8, -21.4), (13.6, -15), (15.6, -7), (19, -1), (20.4, 5), (23, 9), (20.6, 14), (14.6, 14.6), (9, 12), (0, 12), (-9, 13), (-14, 16.4), (-20.4, 13), (-22.4, 6), (-19, 2), (-17.4, -5), (-15.4, -13), (-8.6, -21), (0, -23.4)]; k.vorm(Polygon(vloei([(x+q, y+w) for q, w in rand__], 6)).buffer(0), 4, 5, 1.4, 1); k.vorm(Polygon(vloei([(x-20, y+19), (x-10, y+13.6), (x-5, y+9), (x-4.4, y+2), (x+4.6, y+2), (x+5, y+9), (x+10, y+13), (x+18, y+17), (x+15, y+24), (x, y+27), (x-14, y+25), (x-20, y+19)], 6)), 5.4, 4, 1.2, 1)
        for s in (1, -1):
            for j in range(5):
                r = 9.8+j*2.5; z = 1.1+.25*j; P = [(x+s*(1+j*.5), y-19.2-j*.7), (x+s*(r*.6), y-17.4-j*.5), (x+s*(r-1), y-11), (x+s*(r+z), y-6), (x+s*(r-z), y-1), (x+s*(r+z*1.5), y+4), (x+s*(r-z*.4), y+8.6), (x+s*(r+z*1.6), y+13.4-j*1.4)]; k.streng(vloei(P, 6), 3.1, 7-.3*j-(j % 2)*.9, .8, 1.2); k.groef(vloei([(q+s*1.5, w) for q, w in P], 6), 1.1, 3)
        for q, w, r in ((x-4, y+21, 60), (x+5, y+20, 118)): k.rug([(q-6*math.cos(math.radians(r)), w-6*math.sin(math.radians(r))), (q+6*math.cos(math.radians(r)), w+6*math.sin(math.radians(r)))], 2, .9)
    veld(g, (x-26, y-26, x+26, y+26), T-6.2, lambda k: (maak(k), setattr(k, 'h', np.where(k.masker(Point(x, y).buffer(25.6, 30)) > 0, k.h, 0))), .5); kop(g, x+.3, y-4.6, 19, T-3.4, 'leeg'); k_ = Klei((x-14, y-19, x+14, y+6), .45)
    for s in (1, -1): [k_.streng(vloei([(x+s*.3, y-16.6+j*1.5), (x+s*4.6, y-15+j*1.6), (x+s*(7.6+j*.4), y-9.4+j), (x+s*(8+j*.5), y-3+j), (x+s*(7.2+j*.6), y+2.4)], 6), 2, 5-j*.6, 1, 1) for j in range(2)]
    k_.klaar(g, T-.6, N, .3)


def deur_11(g, c, T, rijk):
    """Een deur met een getoogd licht, een middenpaneel met een schubbenrooster en een onderpaneel; `rijk` geeft kralen, koorden en vierpassen."""
    D = T-7; X = lambda h: (c-h, c+h); h_ = lambda d, y=None: klein_(c, d, y); b = c+.3
    g.lijst(h_(27.2, 1415.4), [(0, -14), (0, 1.4), (4.6, 2.4), (4.8, 3.6), (7, 3.6), (7.2, 5), (9, 5.6), (11.3, 6.6), (11.3, -14)], D, 0, N, 14)
    van(HOUT)(lambda k: deurhout(k, c, D, rijk, h_, b))(g)


def deurhout(g, c, D, rijk, h_, b):
    k0, k1 = ((c-42.6, c+43.6) if rijk else (c-42.6, c+43)); w = [(k0, 1393.8), *h_(19, 1393.8), (k1, 1393.8)]
    g.lijst(w, [(0, -8), (0, 1.2), (1.4, 1.2), (1.6, -1.6), (6.2, -1.6), (6.4, 1.6), (8.2, 1.6), (8.2, -8)] if rijk else [(0, -8), (0, 1.2), (1.6, 1.2), (1.8, -.4), (6, .2), (6.2, 1.8), (8.2, 1.8), (8.2, -8)], D, 0, N, 10); G, P = Polygon(h_(11.7, 1182.6)), (c-(45.4 if rijk else 47), 1187.4, c+(45.8 if rijk else 45.6), 1341.4)
    if rijk:
        q = LineString([(k0, 1397.8), *h_(22.9, 1397.8), (k1, 1397.8)]); n = round(q.length/6.2); [bol(g, *q.interpolate(q.length*(i+.5)/n).coords[0], 1.9, 1.9, None, 0, 2.4, D-1.6, mat=N) for i in range(n)]
    O = (c-37, 1357.8, c+37.4, 1398.6); goot = [(P[0], 1341, P[0]+4.6, 1384), (P[2]-4.6, 1341, P[2], 1384)]; blad_ = Polygon(h_(19.4, 1394.2)).union(box(c-62.4, 1401.8, c+62.4, 1415.4)).union(box(k0, 1393, k1, 1402)); g.vlak(blad_, D, 10, N, [G, P, O, *goot]); [g.vlak(e, D-3.4, 6) for e in goot]
    # het licht
    rand_(g, G, [(0, 0), (0, -2.6), (4.8, -2.6), (4.8, -.4), (8, -1.4), (8.2, -4.4), (10.4, -4.6), (10.6, -3.6), (11.7, -4), (11.7, -9)] if rijk else [(0, 0), (0, 1), (1.4, 1), (2, -1.4), (4, -1.4), (4.2, -.2), (8, -1.4), (8.2, -4.4), (10.4, -4.6), (10.6, -3.6), (11.7, -4), (11.7, -9)], D, 1, N, 12); g.vlak(G.buffer(-11.4, join_style=2), D-8, 14, GLAS)
    # het middenpaneel
    rand_(g, P, [(0, 0), (0, -2.8), (5.2, -2.8), (5.2, -1), (8.4, -3.2), (9.2, -3.2), (9.4, -1.8), (11, -1.8), (11.4, -2.8), (13.4, -3.2), (13.6, -5.6), (15.8, -5.6), (16, -4.4), (19.4, -4.8), (19.4, -10)] if rijk else [(0, 0), (0, 1), (1.6, 1), (2, -1.6), (4, -1.6), (4.4, -.2), (8.6, -.6), (8.8, -3.2), (11, -3.2), (11.4, -1.8), (14, -2.4), (14.4, -5), (16.6, -5), (17, -3.8), (19.4, -4.2), (19.4, -10)], D, 1, N, 12); g.vlak((P[0]+19, P[1]+19, P[2]-19, P[3]-19), D-9, 14, GLAS); schubben_11(g, (P[0]+19.4, P[1]+19.4, P[2]-19.4, P[3]-19.4), D-6.4, rijk)
    if rijk: koord_11(g, list(G.buffer(-2.4, join_style=2).exterior.coords), 1.9, 2.9, D-2.6, 38); koord_11(g, [(P[0]+2.4, 1383), (P[0]+2.4, P[1]+2.4), (P[2]-2.4, P[1]+2.4), (P[2]-2.4, 1383)], 1.9, 2.9, D-2.8, 38); koord_11(g, [(P[0]+5, P[3]-2.6), (P[2]-5, P[3]-2.6)], 1.9, 2.9, D-2.8, 38)
    # de tussenregel en het onderpaneel
    balk(g, P[0]+4.7, P[2]-4.7, [(D-9, 1341), (D+1.6, 1341), (D+1.6, 1344.6), (D+.8, 1345), (D+.8, 1352.2), (D+2, 1352.8), (D+2, 1354.6), (D-9, 1354.6)]); verdiepveld(g, O, D, [(0, 0), (0, 1.2), (1.4, 1.2), (2.2, -.4), (3, -.4), (3.2, -1.6), (4.8, -1.8), (5, -4.4), (7.2, -4.4), (7.4, -2.2), (9.4, -2.4), (9.8, -3), (13, -3.4), (13.2, -6), (15.2, -6), (15.4, -4), (16, -4)], -4)


def schubben_11(g, v, U, rijk):
    """Een rooster van schubben, om en om verschoven; `rijk` vult elke schub met een vierpas."""
    x0, y0, x1, y1 = v; b, h, r = 16.35, 18.3, 8.2; m = (x0+x1)/2; vak = box(*v); C_ = [(m+(j+(.5 if i % 2 else 0))*b, y0+2+h/2*i+r) for i in range(14) for j in range(-3, 4)]; boven = lambda x, y, q: Polygon([(x-q, y+3.4), *cirkelboog(x, y, q, 180, 0, stap=9), (x+q, y+3.4)]); R_ = unary_union([boven(x, y, r+.55).difference(boven(x, y+.01, r-1.15)) for x, y in C_])
    if rijk:
        ster = lambda x, y: unary_union([Point(x+3*math.cos(e), y+3*math.sin(e)).buffer(2.1, 6) for e in (math.pi*i/2+math.pi/4 for i in range(4))]+[Polygon([(x+(6 if i % 2 == 0 else 2.4)*math.cos(math.pi*i/4), y+(6 if i % 2 == 0 else 2.4)*math.sin(math.pi*i/4)) for i in range(8)])]); S_ = unary_union([ster(x, y-.4) for x, y in C_]); glad(g, lambda: [plaatje(g, e, 1.4, U-1.4, STAAL) for e in delen(vak.difference(S_)) if e.area > .6])
        for x, y in C_: q = Point(x, y+.8).buffer(1.1, 6).union(Polygon([(x-.7, y+.4), (x, y-3), (x+.7, y+.4)])).intersection(vak); q.area > 1 and [plaatje(g, e, 1.4, U-1.4, STAAL) for e in delen(q)]
    glad(g, lambda: [plaatje(g, e, 2.2, U, STAAL) for e in delen(R_.intersection(vak)) if e.area > .6]); rand_(g, v, [(0, -3), (0, 1.4), (1.6, 1.4), (1.6, -3)], U, 1, STAAL, 4)
    for x in ((x0+x1)/2-b/2, (x0+x1)/2+b/2): rijk and [plaatje(g, (x-.8, y, x+.8, y+3), 2, U+.6, STAAL) for y in (y0-.6, y1-2.4)]


def pijler_11(g, m, T):
    """De middenpijler met een kapiteel van twee voluten, een schacht met een schijf en een voetstuk."""
    F = T+4; P = velden_11(m); g.vlak((m-13, 1127, m+13, 1319), F, 20, N, P); [verdiepveld(g, p, F, [(0, 0), (0, .6), (.8, .6), (1.2, -.6), (2.4, -.8), (2.6, -3)], -3) for p in P]; kring(g, m, 1225.4, 5.8, [(0, -4), (0, .6), (1, 1.4), (1.8, .4), (2.4, .4), (3, 1.6), (4, 1), (4, 0)], F, N, 4); bol(g, m, 1225.4, 5.6, 5.6, None, 0, 1.8, F, mat=N)
    omtrek(g, m-14, m+14, -F, 14, [(7.4, 1086.6), (7.8, 1087), (7.8, 1090), (5, 1090.4), (5, 1092.4), (2.4, 1092.8), (2.4, 1101), (.4, 1101.4), (.4, 1106), (4, 1106.4), (4, 1108.4), (3.4, 1108.8), (3.4, 1111)]); g.vlak((m-13.4, 1110, m+13.4, 1126), F, 14); omtrek(g, m-13, m+13, -F, 14, [(.4, 1124.6), [(1.4, 1125), (2, 1126.4), (1.4, 1127.8)], (.4, 1128.2), (.4, 1129)])
    for s in (1, -1):
        X = lambda *P: [(m+s*a, y) for a, y in P]; steel(g, vloei(X((3.4, 1119.6), (2, 1121.6), (3, 1123.4), (5.4, 1122), (8, 1117.4), (10.4, 1113), (13.4, 1111.4), (16, 1113), (16, 1116), (13.6, 1117), (12.4, 1115), (13.8, 1114.2)), 6), 1.1, .7, F, 1.8, N)
        for a, y, l, w, d in ((8.6, 1123.8, 6.6, 3, 62), (10, 1124, 7.6, 3, 88), (9.4, 1121.4, 6, 2.6, 34)): bloemblad(g, m+s*a, y, l, w, s*d, 2, F, .6, N)
    for a in (-72, 0, 72, 144, -144): bloemblad(g, m, 1114.4, 4.8, 4, a, 1.8, F, 0, N)
    bol(g, m, 1114.4, 1.6, 1.6, None, 0, 3, F, mat=N)
    omtrek(g, m-13, m+13, -F, 14, [(.4, 1317.4), (.4, 1318.8), [(2, 1319.2), (3.2, 1321.4), (2, 1323.8)], (1.2, 1324.2), (1.2, 1325), [(.4, 1326), (.8, 1328)], (1.8, 1328.8), (1.8, 1329.6), [(4, 1330), (5.2, 1332.2), (4.6, 1334.4)], (5.6, 1334.8), (5.6, 1343.8)]); omtrek(g, m-19.4, m+19.4, -F-1, 14, [(2, 1343.6), (2, 1351.8), (1, 1352.4), [(.6, 1353.6)], (0, 1354.4)])
    v = (m-12.4, 1360.4, m+12.2, 1393.2); g.vlak((m-19.4, 1354, m+19.4, 1399), F+1, 14, N, [v]); verdiepveld(g, v, F+1, [(0, 0), (0, .8), (1, .8), (1.4, -2.6), (3, -2.6)], -2.6, -.4); omtrek(g, m-19.4, m+19.4, -F-1, 14, [(.6, 1398), (.6, 1399.4), (2, 1400), (2, 1430.6)])


def velden_11(m):
    """De twee schachtvelden die om de ronde schijf lopen."""
    d = Point(m, 1225.4).buffer(14.6, 30); return [box(m-9.8, 1130.8, m+9.6, 1225).difference(d), box(m-9.8, 1225, m+9.6, 1316.4).difference(d)]


def post_11(g, x0, x1, X0, X1, S):
    """De zijposten met een geboorteprofiel met tanden en een getrapt voetstuk."""
    I = [(14.8, 1086.2), (15.4, 1086.6), (15.4, 1089), (14, 1089.4), (14, 1091.8), (13.2, 1092.2), (12.6, 1096.8), (10, 1097.2), (10, 1099.4), (6, 1099.8), (6, 1104.6), [(5.6, 1105), (4.6, 1106.4), (3, 1108.4)], (2.4, 1108.8), (2.4, 1110), (0, 1110.4), (0, 1119), [(2.6, 1119.6), (4, 1122), (2.6, 1124.6)], (1.4, 1125), (1.4, 1126.8)]
    B = [(2.4, 1321.4), [(5.4, 1322), (7.6, 1324.2), (8.6, 1328)], (9, 1331.4), [(9.6, 1333.4), (11, 1337.4), (14, 1341)], (15, 1342), (20, 1342.6), (20, 1345), (24, 1345.4), (24, 1359.8), (22.4, 1361.2), (19.6, 1361.6), [(16.6, 1363.4), (15, 1366), (14.4, 1368.6)], (14.4, 1412.8), (16, 1413.2), (16.4, 1415.6), [(17.4, 1418.8), (19.4, 1421.4)], (22, 1422), (24, 1422.4), (24, 1424), [(29, 1424.4), (33.6, 1427.4), (36, 1432.6)], (36.2, 1436), (36.2, 1451), (38, 1451.4), (38, 1477.4)]
    for a, b, l, r, s in ((X0, x0, 0, 1, 1), (x1, X1, 1, 0, -1)):
        for Q in (I, B): omtrek(g, a, b, -S, 14, Q, l, r)
        e = b if s > 0 else a; [g.vlak((e+s*q-1.7, 1100.4, e+s*q+1.7, 1104.4), S+8.6, 4) for q in (6.6-5.1*i for i in range(9)) if X0 < e+s*q-2 and e+s*q+2 < X1]


@blad('071L', 'Buitendeuren', (18, 5), 1550)
def _(b, H):
    g = Gevel(b, H); [f(g) for f in (fig_1, fig_1_deur, fig_2, fig_2_deur, fig_3, fig_3_deur, fig_4, fig_4_nagels, fig_5, fig_6, fig_7, fig_8, fig_9, fig_9a, fig_9b, fig_10, fig_11, fig_12)]
