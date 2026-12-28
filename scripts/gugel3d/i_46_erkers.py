"""Plaat V.11, erkers: een houten erker met een gesneden topgevel en glas in lood, twee gemetselde erkers met hun
doorsnede en plattegrond, een houten erker boven een deur en een rijk bewerkte erker van twee verdiepingen."""
from i_45_erkers import *

B_46 = '079L'
STEEN_46 = NATUUR


def omlijnd(g, naam, vak, u, bron, veld=None, romp=None, top=2.4, diep=1.3, dik=2., niveau=.55, sluit=.5, cel=.4, gaten=(), mat=N, rand=1.4):
    """Ornament dat op de plaat alleen in omtrek staat: de buitenlijn en alles daarbinnen wordt een bol vlak, de getekende lijnen worden groeven. `romp` is een vlak waar het op rust en dat niet meetelt, `gaten` zijn punten in stukken die open blijven."""
    D = unary_union(lijnwerk(bron, naam, vak, niveau, .4, 0., .06, sluit)); D = D if veld is None else D.intersection(veld); A = D if romp is None else D.union(romp)
    S = unary_union([Polygon(p.exterior) for p in delen(A.buffer(.3))]).buffer(-.3); S = S if romp is None else S.difference(romp); wit = S.difference(D)
    for q in delen(wit):
        if any(q.contains(Point(*p)) for p in gaten): S = S.difference(q.buffer(.2))
    S = unary_union([p for p in delen(S.buffer(-.15).buffer(.15)) if p.area > 3]); plaatje(g, S, dik, u, mat); w = S.bounds; K = Klei((w[0]-cel, w[1]-cel, w[2]+cel, w[3]+cel), cel); K.vorm(S, top-diep, 1., .3, .3)
    for q in delen(wit.intersection(S).buffer(-.1)):
        if q.area > .6: K.vorm(q, top, rand, top-diep, .3)
    K.klaar(g, u+dik/2-.05, mat, .3, None, 1, 9)


def op_links(g, X, D, doe):
    """Teken op het vlak x = X dat naar links kijkt, in de maten van het zijaanzicht: plaatselijk x loopt van voren (klein) tot de muur op x = D."""
    w = Bouw(); w.X = 9e3; doe(Gevel(w, g.H)); g.b.d.extend({'g': [e], 'm': [0, 1, 0, X, 1, 0, 0, -D, 0, 0, 1, 0]} for e in w.d)


def van_opzij(g, D, X, u, doe):
    """Een linker helft, gezien van opzij: de muur komt op x = D, het vlak x = X op diepte u."""
    w = Bouw(); w.X = 9e3; doe(Gevel(w, g.H)); g.b.d.extend({'g': [e], 'm': [0, 1, 0, D, 1, 0, 0, -X-u, 0, 0, 1, 0]} for e in w.d)


def geef(g, X, u, doe):
    """Teken met het nulvlak op diepte u en x verschoven over X."""
    op_vlak(g, (X, u), (X+1000, u), lambda h, L: doe(h))


# ---- Fig. 1: houten erker met gesneden topgevel ----
C_1a = 283.
F_1 = 112.
ACHTK = lambda c, u, r: [(c+r/.9239*math.cos(math.radians(22.5+45*i)), -u+r/.9239*math.sin(math.radians(22.5+45*i))) for i in range(8)]


def kolom_46(g, c, u, kant=1):
    """Een stijl van de erker: een kolom met gecanneleerde voet, een gewonden schacht, een kapiteel en een post met paneeltjes."""
    vierkant_(g, c, u, [(9, 186), (9, 188), (8, 189), (8, 193.6), (9, 194.6), (9, 196.4), (7.4, 197.2), (7.4, 210.4), (9, 211), (9, 213), (8.4, 213.6), (9, 214.4), (9, 215.8), (7.4, 216.6), (7.4, 236), (8.8, 237), (9.2, 238.4), (9.2, 241.6), (8.6, 242.6)], 0, N)
    for a in (0, 90, 180, 270): rondom_as(g, c, u, a, lambda: [rand_(g, (c-7.4, y0, c+7.4, y1), [(0, 0), (0, 1.4), (1.8, 1.4), (2.4, .1)], u+7.4, 1, N, 1) for y0, y1 in ((197.2, 210.4), (216.6, 236))])
    gedraaid(g, c, u, [(8.4, 242), (8.4, 245), [(7.8, 249), (6.6, 252.6), (6.4, 255.4)], (7.4, 256), (7.4, 257.6), (6.6, 258)]); [rondom_as(g, c, u, a, lambda: (bloemblad(g, c, 256, 12.6, 6.4, 0, 2.8, u+6.6, .8), bol(g, c, 245, 2.6, 2.2, None, 0, 2.6, u+8.4))) for a in (45, 135, 225, 315)]
    gedraaid(g, c, u, [(7.6, 257.6), (7.6, 270)], (12, .12)); gedraaid(g, c, u, [(7.8, 269.4), (7.8, 271), (5.4, 272.4), (5.4, 274)]); gewonden(g, c, u, 5.4, 272, 434.6, 11.3, kant)
    gedraaid(g, c, u, [(5.4, 433), (6.4, 434), (6.4, 435.6), [(7.2, 437.6), (9.2, 439.4)], (9.2, 442)]); plan(g, ACHTK(c, u, 9.2), 451, 441.6); [rondom_as(g, c, u, a, lambda: schijf(g, c, 447, [(2.5, 0), (2.5, 1.2), (1.6, 1.2), (1.3, .3), (0, .3)], u+9.2, N, 1)) for a in range(0, 360, 45)]
    gedraaid(g, c, u, [(9.2, 450.6), (9, 452.6), [(8, 454), (6.8, 455.4)], (6.8, 457)]); gedraaid(g, c, u, [(6.4, 456.6), (6.2, 459), (6.2, 512), [(6.4, 516), (7.2, 519)]], (8, .17)); gedraaid(g, c, u, [(7.4, 518.6), (7.4, 520), [(8.6, 521), (8.8, 522), (8.6, 523.4)], (7.8, 524.6)]); plan(g, ACHTK(c, u, 8.4), 533.4, 524)
    vierkant_(g, c, u, [(9.2, 533), (9.2, 535.4), [(8.2, 537), (8.4, 541), (9.2, 543.6)], (9.2, 546)]); [rondom_as(g, c, u, a, lambda: plaatje(g, Polygon(vl((c-9.2, 545.6), [(c-9.2, 543.6), (c-6, 541.4), (c-4.4, 538.6)], (c-4.4, 535.4), (c+4.4, 535.4), [(c+4.4, 538.6), (c+6, 541.4), (c+9.2, 543.6)], (c+9.2, 545.6))), 1.6, u+9.3, N)) for a in (0, 90, 180, 270)]


BORDER = 11.6


def glas_46(h, x0, x1, y0, y1, soort):
    """Een glas-in-loodraam: een rand met witte noppen en bloemen op de hoeken, daarbinnen een ster in een ring of een ruit tussen lancetten."""
    b = BORDER; mx, my = (x0+x1)/2, (y0+y1)/2; X, Y = (x0+b, x1-b), (y0+b, y1-b); W = lambda P: LineString([(mx+x, my+y) for x, y in P]); L = [LineString([(X[0], y0), (X[0], y1)]), LineString([(X[1], y0), (X[1], y1)]), LineString([(x0, Y[0]), (x1, Y[0])]), LineString([(x0, Y[1]), (x1, Y[1])])]
    nx = max(1, round((X[1]-X[0])/10.9)); ny = round((Y[1]-Y[0])/11); R = [(X[0]+(X[1]-X[0])*(i+.5)/nx, y, 2.5, 'k') for y in (y0+b/2, y1-b/2) for i in range(nx)]+[(x, Y[0]+(Y[1]-Y[0])*(i+.5)/ny, 2.5, 'k') for x in (x0+b/2, x1-b/2) for i in range(ny)]
    T = [(X[0]+(X[1]-X[0])*(i+.5)/nx, y+o, BLAUW) for y in (y0+b/2, y1-b/2) for i in range(nx) for o in (4.6, -4.6)]+[(x+o, Y[0]+(Y[1]-Y[0])*(i+.5)/ny, BLAUW) for x in (x0+b/2, x1-b/2) for i in range(ny) for o in (4.6, -4.6)]
    for a in (x0+b/2, x1-b/2):
        for e in (y0+b/2, y1-b/2): B = unary_union([Point(a+3*math.cos(t), e+3*math.sin(t)).buffer(1.9, quad_segs=8) for t in (math.pi/4+math.pi/2*i for i in range(4))]+[Point(a, e).buffer(1.6)]); L += [LineString(B.exterior.coords)]; T += [(a, e, GEEL), (a, e-5, ROOD), (a, e+5, ROOD), (a-5, e, ROOD), (a+5, e, ROOD)]
    extra = []
    if soort:
        r = 37.2; ster = [(0, -22), (6.4, -17.4), (17.8, -17.4), (17.8, -7.6), (24, 0), (17.8, 7.6), (17.8, 17.4), (6.4, 17.4), (0, 22), (-6.4, 17.4), (-17.8, 17.4), (-17.8, 7.6), (-24, 0), (-17.8, -7.6), (-17.8, -17.4), (-6.4, -17.4), (0, -22)]
        L += [W([(r*math.cos(t), r*math.sin(t)) for t in (math.pi*2*i/72 for i in range(73))])]; extra += [W(ster).buffer(1, join_style=2), *[W([(p*a, q*a) for a in (k, r)]).buffer(1.3, cap_style=2) for p, q, k in ((0, -1, 21.6), (0, 1, 21.6), (-1, 0, 23.6), (1, 0, 23.6))]]
        S = Polygon([(mx+x, my+y) for x, y in ster]).buffer(1.6, join_style=2); ring_ = Point(mx, my).buffer(28.4, quad_segs=24); bl = unary_union([ring_, *[LineString([(mx+a*math.cos(t), my+a*math.sin(t)) for a in (26, 32.6)]).buffer(1.7, quad_segs=6) for t in (math.radians(90*q+8+(90-16)*(i+.5)/7) for q in range(4) for i in range(7))]]).difference(S).difference(unary_union([W([(-40, 0), (40, 0)]), W([(0, -40), (0, 40)])]).buffer(2.4)); L += [LineString(p.exterior.coords) for p in delen(bl)]
        T += [(mx+sx*24.6, my+sy*q, GLAS) for sx in (1, -1) for sy in (1, -1) for q in (12,)]+[(mx+35*math.cos(t), my+35*math.sin(t), BLAUW) for t in (math.radians(90*q+45+d) for q in range(4) for d in (-38, 0, 38))]+[(mx+20.4*sx, my+20*sy, GLAS) for sx in (1, -1) for sy in (1, -1)]
        blad = lambda t, l, w: Polygon([(mx+a*math.sin(t)+c*math.cos(t), my-a*math.cos(t)+c*math.sin(t)) for a, c in ((2.4, 0), (l*.45, w*.5), (l*.8, w), (l*.88, w*.55), (l, 0), (l*.88, -w*.55), (l*.8, -w), (l*.45, -w*.5))])
        L += [LineString(blad(math.pi/4*i, 14 if i % 2 == 0 else 13.4, 3.6).exterior.coords) for i in range(8)]; T += [(mx+9.6*math.sin(math.pi/4*i), my-9.6*math.cos(math.pi/4*i), ROOD) for i in range(8)]+[(mx+15.4, my+4, GEEL), (mx+15.4, my-14, GEEL)]; R += [(mx, my, 2.2, 'k')]
        for sx in (1, -1):
            for sy in (1, -1): a, e = mx+sx*32, my+sy*32; B = unary_union([Point(a+3.4*p, e+3.4*q).buffer(2.6, quad_segs=8) for p, q in ((1, 0), (-1, 0), (0, 1), (0, -1))]); L += [LineString(B.exterior.coords)]; T += [(a, e, GEEL), (mx+sx*37.2, my+sy*37.2, GROEN), (mx+sx*38, my+sy*23, GROEN), (mx+sx*23, my+sy*38, GROEN)]
    else:
        L += [W([(0, -13.6), (12.6, 0), (0, 13.6), (-12.6, 0), (0, -13.6)])]; extra += [W([(0, -13), (12, 0), (0, 13), (-12, 0), (0, -13)]).buffer(1, join_style=2)]; B = unary_union([Point(mx+3.4*p, my+3.4*q).buffer(2.8, quad_segs=8) for p, q in ((1, 0), (-1, 0), (0, 1), (0, -1))]); L += [LineString(B.exterior.coords)]; T += [(mx, my, GEEL), (mx, my-9, ROOD), (mx, my+9, ROOD), (mx-9, my, ROOD), (mx+9, my, ROOD)]
        for sy in (1, -1):
            for sx in (1, -1): a = lambda x, y: (sx*x, sy*y); L += [W([a(1.8, 14.6), a(1.8, 28), a(2.6, 30), *[a(5.8+4.2*math.cos(t), 33+4.2*math.sin(t)) for t in (math.radians(205-25*i) for i in range(10))], a(9.4, 30), a(9.8, 28), a(9.8, 6)]), W([a(1.8, 14.6), a(9.8, 6)])]; T += [(mx+sx*5.8, my+sy*24, GLAS), (mx, my+sy*26, GROEN), (mx+sx*11.6, my+sy*26, GROEN)]
    loodraam(h, (x0, y0, x1, y1), L, -5, .9, R, T, 1.2, 1.8, unary_union(extra))


def tussenwand(h, xa, xb, X, kr, zig, ster_, ruit_):
    """Het houten vlak tussen twee stijlen, van de kruispaneeltjes boven tot het snijwerk onder: X zijn de grenzen van het paneel."""
    a, b = X; gat = [box(k-7.4, 192.6, k+7.4, 208.2) for k in kr]; G = box(ruit_[0]-.6, 230.4, ruit_[1]+.6, 331.6), box(ruit_[0]-.6, 335.6, ruit_[1]+.6, 436.8); Z = box(a+6, 455, b-3.4, 468); S = [box(c-26.4, 475, c+26.4, 527.8) for c in ster_]; O = box(a+4.4, 537.4, b-1.6, 544.4)
    glad(h, lambda: h.vlak((xa, 186, xb, 546), 0, 10, N, [*gat, *G, Z, *S, O]))
    for k in kr: h.vlak((k-7.6, 192.4, k+7.6, 208.4), -4, 10, LOOD); rand_(h, (k-7.4, 192.6, k+7.4, 208.2), [(0, 0), (0, 1), (.9, 1), (1.2, -.2), (1.4, -4)], 0, 1, N, 5); [plaatje(h, LineString([(k-6, 200.4-s*5.4), (k+6, 200.4+s*5.4)]).buffer(1.35, cap_style=2), 3, -2.6+.02*s, N) for s in (1, -1)]
    h.vlak([(a, 188.4), (a, 184.6), (a+3, 181.6), (b-4.6, 181.6), (b-1.4, 185.4), (b-1.4, 188.4)], 3, 0); h.vlak([(a+3, 186), (a+4.6, 183.2), (b-6, 183.2), (b-3.4, 186)], 4.4, 0); D = [(k+q)/2 for k, q in zip(kr, kr[1:])]; onder = [(a, 211.6), (a, 217), (a+3, 217), (a+5.4, 213)]
    for k in D: onder += [(k-2, 213), (k, 217.4), (k+2, 213)]
    h.vlak(onder+[(b-5.4, 213), (b-3, 217), (b, 217), (b, 211.6)], 2.4, 0); h.vlak((a, 210.6, b, 212), 3.4, 0); balk(h, a, b, [(-2, 219), (1, 219), (1, 221.6), (3, 222.4), (3, 224.4), (1, 226.4), (-2, 226.4)])
    W = (ruit_[0], 231, ruit_[1], 331), (ruit_[0], 336, ruit_[1], 436.2); rand_(h, (ruit_[0], 231, ruit_[1], 436.2), [(-5, -3), (-5, .6), (-4, 1.8), (-2.8, 1.8), (-1.6, .8), (0, .4), (0, -7)], 0, 1, N, 9); [glas_46(h, w[0], w[2], w[1], w[3], len(ster_) > 1) for w in W]
    balk(h, a+1, b-1, [(-2, 440.6), (.6, 441), (1.4, 442), (1.4, 444.6), (3.6, 446.4), (3.6, 448), (2, 449), (2, 450.4), (4.4, 451.4), (4.4, 453), (0, 454), (-2, 454)]); h.vlak(Z.buffer(.2, join_style=2), -3, 10); rand_(h, Z, [(0, 0), (0, .8), (1, .8), (1.4, -3)], 0, 1, N, 4)
    x0, _, x1, _ = Z.buffer(-1.4).bounds; p = (x1-x0)/zig; T = [(x0+p*i/2, 456.6 if i % 2 == 0 else 466.6) for i in range(2*zig+1)]; V = Z.buffer(-1.3, join_style=2); [plaatje(h, q, 3, -1.6, N) for q in delen(LineString([(T[0][0]-p/2, 466.6), *T, (T[-1][0]+p/2, 466.6)]).buffer(1.5, join_style=2, cap_style=2).intersection(V))]
    for i in range(2*zig+1): c, s = T[i][0], 1 if i % 2 else -1; [piramide(h, q, -3, 1.6, N) for q in delen(Polygon([(c-3.6, 461.5-s*4.6), (c+3.6, 461.5-s*4.6), (c, 461.5-s*1)]).intersection(V)) if q.area > 6]
    balk(h, a+1, b-1, [(-2, 468.2), (2, 468.6), (2, 470.2), (3.4, 471), (3.4, 472.4), (0, 473.6), (-2, 473.6)])
    for c in ster_:
        y = 501.4; rand_(h, (c-26.4, 475, c+26.4, 527.8), [(-1, 0), (-1, 1), (.4, 1), (.8, -.8), (.8, -3)], 0, 1, N, 5); D = [Polygon([(c+s*u, y+t*v) for u, v in P]) for s in (1, -1) for t in (1, -1) for P in (((-19.8, -24.4), (-2.8, -24.4), (-2.8, -7.4)), ((-24.4, -20), (-7.2, -2.8), (-24.4, -2.8)))]; glad(h, lambda: [plaatje(h, q, 4, -2.8, N) for q in stukken_(box(c-26.2, y-26.2, c+26.2, y+26.2).difference(unary_union(D)))]); h.vlak((c-26.4, y-26.4, c+26.4, y+26.4), -4.6, 9)
        [rand_(h, q, [(0, 0), (0, .7), (.8, .7), (1.1, -.3), (1.3, -3)], -.8, 1, N, 3) for q in D]; plaatje(h, Polygon([(c+r*math.cos(t), y+r*math.sin(t)) for r, t in ((6.4 if i % 2 == 0 else 5, math.pi*i/8) for i in range(16))]), 3, .2, N); schijf(h, c, y, [(4.2, 0), (3.8, 1), (2.6, .6), (2.4, 1.6), (1.8, 2.4), (0, 2.8)], 1.6, N, 1)
    balk(h, a, b, [(-2, 529.6), (1.4, 530.6), (2.6, 532), (2.6, 533.6), (1.2, 534.6), (0, 535.6), (-2, 535.6)]); h.vlak(O.buffer(.2, join_style=2), -2, 9); rand_(h, O, [(0, 0), (1, -2)], 0, 1, N, 3); balk(h, xa, xb, [(-2, 545), (2, 545), (2, 547.6), (-2, 547.6)])


KRAAG_1 = vl((20.4, 547), (21, 549), (21, 554.6), (19, 556.4), [(17, 554), (13, 552.8), (9.4, 554.6), (7.8, 558), (8.6, 562)], (9, 565), (6.6, 566), (5.4, 565.2), (5.4, 567.6), [(3, 568), (.6, 570.4)])


def zij_1(h):
    """De zijgevel in de maten van fig. 1b."""
    tussenwand(h, 536, 648, (561, 627.4), (575.4, 594.6, 613.8), 3, (594.4,), (569.6, 619.4)); h.vlak((536, 545, 648, 572), 0, 10)
    snijwerk(h, 'f1 zij', (561.6, 547.4, 627, 569.8), 0, van=B_46, donker=1, niveau=.5, dik=.1, top=2.4, cel=.34); rand_(h, (561, 546.8, 627.4, 570.4), [(-.8, 0), (-.8, 1.4), (.8, 1.4), (1.2, 0)], 0, 1, N, 1)
    for a, b in ((539.4, 558.6), (628.2, 647.4)): balk(h, a, b, [(0, 547), *KRAAG_1, (0, 570.4)])


def lijst_1(h):
    """De bakgoot langs de dakvoet met zijn uitgezaagde rand en de speerpunten erboven, in de maten van fig. 1b."""
    n = 14; p = 137/n; X = [511+p*i for i in range(n+1)]; onder = [q for i in range(n) for q in ((X[i], 187.6), (X[i]+p/2, 183.4))]+[(648, 187.6)]; glad(h, lambda: h.vlak([(648, 177.6), (511, 177.6), *onder], 2.4, 0, N, [Point(x+p/2, 180.6).buffer(1.7, quad_segs=8) for x in X[:-1]])); h.vlak((511, 174.6, 648, 178), 3.4, 0)
    for x in X[:-1]: c = x+p/2+.6; plaatje(h, Polygon(vl((c-2, 175), (c-2, 171.6), [(c-2.8, 170), (c-2.4, 167.6), (c, 164)], [(c, 164), (c+2.4, 167.6), (c+2.8, 170)], (c+2, 171.6), (c+2, 175))), 1.8, 1.6, N)


SCHOOR = Polygon(vl((648, 571.6), (539, 571.6), (539.4, 582), (542.4, 583.6), [(542.4, 583.6), (547, 581.4), (552, 583.4), (557, 587)], (560.4, 586.4), (563.6, 590.6), (567, 595.4), (568, 598), (648, 598)))
EIND_1 = [(6.8, -1), (6.8, 3), (5.2, 4), (2.6, 5.2), (2.6, 8.2), (4.8, 8.8), (6.2, 9.8), (6.6, 11), (6.2, 12.2), (4.8, 13.2), (2.8, 13.6), (2.8, 14.4), (3.7, 15.6), (3.7, 16.6), (2.6, 19), (.3, 22.6)]


def schoor_1(h):
    """Een houten schoor onder de erker, van opzij: moerbalk, stijl met knoppen, schuine schoor, open vulling en een kraagsteen."""
    d = 15.4; S = lambda P, b=d: plaatje(h, Polygon(P) if not hasattr(P, 'area') else P, b, 0, N); S(SCHOOR); S(Point(561, 593).buffer(3.7, quad_segs=12), d+.4); h.vlak((539, 571.6, 648, 576), 8.6, 8.6); S([(633, 597.8), (648, 597.8), (648, 647), (633, 647)]); S([(582.6, 647, ), (648, 647), (648, 662.4), (582.6, 662.4)]); S([(633, 662), (648, 662), (648, 698), (633, 698)]); S([(584, 662.2), (599.8, 662.2), (633, 695.8), (625, 703.8)])
    plan(h, [(575+s*a, t*b) for s, t, Q in ((1, 1, ((7.4, 3), (4, 7.7))), (-1, 1, ((4, 7.7), (7.4, 3))), (-1, -1, ((7.4, 3), (4, 7.7))), (1, -1, ((4, 7.7), (7.4, 3)))) for a, b in Q], 643, 602); [h.vlak((567.6, y0, 582.4, y1), 7.7, 7.7) for y0, y1 in ((597.6, 602.2), (642.8, 647))]; h.vlak((567, 646.6, 583, 662.8), 9, 9)
    S(vl((633, 696), (625, 703.6), (625, 714.4), (627, 716.4), [(627, 716.4), (629.6, 714.6), (631.6, 715.4), (632.2, 718), (631.2, 721.4)], [(631.2, 721.4), (633.6, 722.8), (636, 722), (637, 724.6), (636.2, 727.4)], [(636.2, 727.4), (638.6, 728.8), (641, 727.4), (642, 730), (641.2, 733)], (648, 735.6), (648, 696)))
    N_ = Polygon([(584, 599), (632, 599), (632, 646), (584, 646)]); K = lambda *P: LineString(P).buffer(1.3, cap_style=2, join_style=2)
    net = unary_union([K((583, 612), (597, 598), (608, 609.4), (619, 598), (633, 612)), K((583, 633), (597, 647), (608, 635.6), (619, 647), (633, 633)), K((583, 610.6), (595.4, 622.5), (583, 634.4)), K((633, 610.6), (620.6, 622.5), (633, 634.4))]).intersection(N_); [plaatje(h, q, 4, 0, N) for w in delen(net) for q in stukken_(w)]; schijf_ = [(599.6, 613.8), (616.6, 613.8), (599.6, 631), (616.6, 631)]

    def kant():
        for x, y in schijf_: schijf(h, x, y, [(7.8, 0), (7.8, 3), (6.4, 3), (6, 1.4), (0, 1.4)], 0, N, .5); bloemknop(h, x, y, 5.2, 4, 1.4)
        schijf(h, 608.1, 622.4, [(4.6, 0), (4.6, 3.6), (3.2, 3.6), (2.8, 1.8), (0, 1.8)], 0, N, .5); schijf(h, 575, 654.7, [(7, 0), (7, 1.6), (5.6, 2), (4.8, 1), (3.6, 1), (3.4, 2.4), (0, 3)], 9, N, 2)
        for v in ((587, 590.6, 630, 596.4), (589, 648.4, 628, 652.4), (602, 657, 628, 661.2), (635.6, 602, 640.6, 640), (635.6, 667, 640.6, 692)): stomp(h, v, 7.6, 1.2, 1)
        plaatje(h, Polygon([(596, 667), (600, 667), (630, 697), (626, 697.6)]), 2.4, 7.7, N)
    tweezijdig(h, 0, kant); gedraaid(h, 575, 0, [(r, 662.8+a) for r, a in EIND_1])


def helft_1(g, half_=0):
    """De linker helft van de erker: gevel, stijlen, zijgevel, dak, windveer en schoor."""
    X0, F = 132, F_1; tussenwand_ = lambda h: tussenwand(h, X0, C_1a, (155.4, 272.6), [166.3+18.66*i for i in range(6)], 5, (187.8, 243.4), (163.4, 263.2)); geef(g, 0, F, tussenwand_); g.vlak((X0, 545, C_1a, 572), F, 10-F); op_links(g, X0, 648, zij_1)
    snijw = lambda h: (snijwerk(h, 'f1 voor', (158.6, 547.4, 272.4, 569.8), 0, van=B_46, donker=1, niveau=.5, dik=.1, top=2.4, cel=.34), rand_(h, (158, 546.8, 273, 570.4), [(-.8, 0), (-.8, 1.4), (.8, 1.4), (1.2, 0)], 0, 1, N, 1)); geef(g, 0, F, snijw)
    for c, u, k in ((126, 118, 1), (144.6, 118, -1), (126, 99, -1), (126, 10.4, 1)): kolom_46(g, c, u, k)
    balk(g, 135, 154.2, [(F, 547), *[(F+a, y) for a, y in KRAAG_1], (F, 570.4)]); omtrek(g, X0+1, 141, -F+1, -F+9, [(a+1, y) for a, y in KRAAG_1], 1, 0); plan(g, [(X0, 0), (X0, -F), (C_1a, -F), (C_1a, 0)], 572, 562); plan(g, [(X0, 0), (X0, -F), (C_1a, -F), (C_1a, 0)], 190, 186)
    gedraaid(g, 120, 121, [(3, 186), (6.4, 192), (6.4, 196), (7.4, 197.4), (7.4, 200.4), (6, 201.6), (6, 203.6), (3.8, 204.6), (3.8, 206), [(3.4, 207), (1.8, 209.4), (.3, 213.4)]]); [g.vlak((x-1.8, 188, x+1.8, 191.4), 130.4, -100) for x in (113.6, 120.4, 127.2)]; g.vlak((108.4, 186.4, 131.4, 193.4), 129, -90)
    # topgevel
    t = lambda x: 123+.2212*(281.6-x); w = [(C_1a, t(C_1a)), (69.8, t(69.8)), (69.8, 160), (66.6, 159.6), (66.6, 191.6), (69.6, 191.6), (70.2, 181), *vloei([(70.2, 181), (74, 179), (75.4, 176)], 3), (77.4, 181.6), *vloei([(77.4, 181.6), (81, 178), (86, 177.4), (89, 178.8)], 3), (92, 174.8), (95.4, 179.2), (98.6, 174.4), *vloei([(98.6, 174.4), (101, 176.8), (107, 177)], 3), (132, 169.8), (C_1a, 139.4)]
    glad(g, lambda: [plaatje(g, q, 4, 135, N) for q in stukken_(Polygon(w).buffer(0))]); g.lijst([(C_1a, t(C_1a)), (75, t(75))][::-1], [(0, 0), (0, 1.6), (-5.6, 1.6), (-6.4, .4), (-8, .2), (-8.2, 0)][::-1], 137, 0, N, 2)
    g.vlak([(107, 177), (113, 184), (113, 187), (C_1a, 187), (C_1a, 170), (132, 170)], 129, -100); V = Polygon([(136, 170), (274, 141.6), (274, 173), (136, 173)]); g.vlak(Polygon([(100, 176.6), (C_1a, 138), (C_1a, 176)]), 126, -110); rand_(g, [(132, 169.8), (276.4, 139.8), (276.4, 174.6), (132, 174.6)], [(0, 0), (0, 3), (1, 3.4), (2, 2.4), (2.6, 0)], 129, 1, N, 2); g.vlak([(276.4, 139.6), (C_1a, 138.6), (C_1a, 175), (276.4, 175)], 133, -110)
    snijwerk(g, 'f1 top', (140, 142.6, 273.6, 172.4), 128.4, van=B_46, donker=0, niveau=.62, dik=.05, binnen=Polygon([(142, 169.8), (273.4, 142.8), (273.4, 172.2), (142, 172.2)]), top=3, cel=.34); g.vlak([(132, 170), (276.4, 140), (276.4, 174.6), (132, 174.6)], 128.6, -110)
    romp = Polygon([(60, t(60)-.6), (C_1a, t(C_1a)-.6), (C_1a, 200), (60, 200)]); romp = romp.union(box(66.8, 159.4, 74, 200)); veld_ = Polygon([(60, 122), (84, 122), (96, 132), (230, 100), (256, 94), (262, 76), (C_1a, 76), (C_1a, 200), (60, 200)]); omlijnd(g, 'f1 kam', (61, 77, 290, 172), 135, B_46, veld_, romp, top=2., diep=1.1, dik=1.8, sluit=.7)
    # dak, bakgoot en schoor
    e = [(68.6, 137), (C_1a, 137), (C_1a, 0), (68.6, 0)]; P = [(x, u, t(x)+4.4) for x, u in e]; opvlak(g, P, lambda q, f: (q.vlak(Polygon([f(p) for p in P]).buffer(0), 0, 2.4, HOUT), q.samen(lambda: leien(q, Polygon([f(p) for p in P]).buffer(0), 9, 8, 'recht')))); op_links(g, 70, 648, lijst_1)
    op_links(g, 146.6, 648, schoor_1); op_vlak(g, (138, 0), (138, 100), lambda h, L: schijf(h, 73, 654.7, EIND_1, 0, N, 1)); op_vlak(g, (155.2, 100), (155.2, 0), lambda h, L: schijf(h, 27, 654.7, EIND_1, 0, N, 1)); schijf(g, 146.6, 654.7, EIND_1, 81, N, 1)


@van(HOUT)
def fig_1(g):
    spiegel_44(g, C_1a, lambda: helft_1(g)); kolom_46(g, C_1a, 118, 1); balk(g, C_1a-9.6, C_1a+9.6, [(F_1, 547), *[(F_1+a, y) for a, y in KRAAG_1], (F_1, 570.4)]); op_links(g, C_1a, 648, schoor_1); schijf(g, C_1a, 654.7, EIND_1, 81, N, 1)
    for s in (1, -1): op_vlak(g, (C_1a-8.6*s, 0 if s > 0 else 100), (C_1a-8.6*s, 100 if s > 0 else 0), lambda h, L: schijf(h, 73 if s > 0 else 27, 654.7, EIND_1, 0, N, 1))


@van(HOUT)
def fig_1b(g): van_opzij(g, 648, 132, 30, helft_1)


# ---- Fig. 2: gemetselde erker met schuine zijden ----
F_2, W_2 = 51., 43.
WEG_2 = [(836, -F_2), (773, -F_2), (773, -46), (712, 15)]
MUUR_2 = [(727, 0), (698, 0)]
WEG_2B = [(836, -W_2), (803, -W_2), *WEG_2[1:]]
WEG_2A = [(836, -W_2), (803, -W_2), (803, -F_2+.02), *WEG_2[1:]]
BIN_2 = [(752, 62), (752, 20), (795, -23), (836, -23)]


def vormlaag(g, weg, P, steek=10.4, mat=BAK, dik=8, voeg=.8):
    """Een laag van geprofileerde stenen om de erker: het profiel P loopt om de plattegrond, met een voeg op elke steek."""
    rondgang(g, weg, P, mat, dik); q = omtreklijn(P)
    for (a, b), (c, d) in zip(weg, weg[1:]):
        L = math.dist((a, b), (c, d))
        if L < 12: continue
        n = max(1, round(L/steek)); op_vlak(g, (c, -d), (a, -b), lambda h, l: h.samen(lambda: [balk(h, L*i/n-voeg/2, L*i/n+voeg/2, [(w+.12, y) for w, y in q]+[(-3, q[-1][1]), (-3, q[0][1])], MORTEL) for i in range(1, n)]))


def tandlaag(g, x0, x1, y0, y1, uit, n, d=5, mat=BAK):
    """Een laag schuin gelegde stenen: een zaagtand in de plattegrond."""
    s = (x1-x0)/n; [plan(g, [(x0+s*i+.3, -uit+d), (x0+s*i+.3, -uit+d-1), (x0+s*(i+.25), -uit), (x0+s*(i+1)-.3, -uit+d-1), (x0+s*(i+1)-.3, -uit+d), (x0+s*(i+1)-.3, -uit+d+6), (x0+s*i+.3, -uit+d+6)], y1-.4, y0+.4, mat) for i in range(n)]


def raam_2(h, V, uit, zak=26):
    """Een venster in een gemetselde nis: een geprofileerde steenkant, een houten raam en glas."""
    rand_(h, V, [(-.2, -8), (3, -8), (3.4, -7), (4.6, -6.6), (5.6, -7.4), (6, -9), (6.2, -13), (8, -13), (8.2, -14)], uit, 1, BAK, zak); W = V.buffer(-7.6, join_style=2); rand_(h, W, [(0, -15), (0, -14), (1.6, -14), (2.4, -14.6), (3, -16), (3.2, -17)], uit, 1, HOUT, zak-1); h.vlak(W.buffer(-2.4, join_style=2), uit-18, 20-uit, GLAS)


def toog(x0, x1, y, top, onder):
    """Een opening met een segmentboog: aanzet op y, kruin op top."""
    return Polygon([(x0, onder), *segment(x0, x1, y, top, 2.5), (x1, onder)])


def kopblad_2(h, c, U, y0, y1, b=15.4):
    """Een natuurstenen kapiteel met omgeslagen hoekbladen en een bloem in het midden."""
    H = y1-y0; h.vlak((c-b, y0, c+b, y1), U, 12-U)
    for s in (1, -1): steel(h, vloei([(c+s*4.6, y1-1.4), (c+s*8.4, y0+H*.6), (c+s*(b-2.4), y0+H*.2)], 5), 2.6, 1.8, U, 1.2); krul(h, c+s*(b-3.4), y0+H*.27, 3.6, s, 90, 1.2, .42, None, U+1.6); bloemblad(h, c+s*(b-4.4), y1-1, H*.5, 5, s*14, 2.4, U, .8)
    bloemblad(h, c, y1-.8, H*.52, 7, 0, 2.6, U, .8); [bloemblad(h, c, y1-H*.45, H*.36, 4.4, a, 2.4, U+.6, .8) for a in (-38, 0, 38)]; bol(h, c, y1-H*.5, 2, 2, None, 0, 2.6, U+1.4)


def console_2(g, x0, x1):
    """De natuurstenen draagsteen onder een penant: een blok met een meander opzij en een hol verloop naar de muur."""
    ker = vl((51, 503.4), (51, 521), (50, 522.4), (31, 522.4), (31, 527), [(31, 527), (24, 528), (16, 531.6), (9.4, 537.6), (5, 545.4)], (7.4, 546), (10, 547.6), (10, 549), (8, 550.4), (7, 553.6), (2.6, 555), (2.6, 556), (0, 556)); balk(g, x0, x1, [(-10, 503.4), *ker, (-10, 556)]); n = 6; s = (x1-x0-3)/n
    [g.vlak((x0+1.5+s*i+.9, 506, x0+1.5+s*(i+1)-.9, 520), 52.6, -44) for i in range(n)]; [bol(g, x0+1.5+s*(i+.5), 506.4, s/2-.9, 1.6, None, 0, 1.6, 51) for i in range(n)]
    A = [(31, 527), (24, 528), (16, 531.6), (9.4, 537.6), (5, 545.4)]
    for i in range(3): m = x0+(x1-x0)*(i+.5)/3; steel(g, [(m, 544.6), (m, 541)], 1, 1, 7, 1); [bloemblad(g, m, 545.4, 12-abs(a)/8, 5, a, 3, 6.6, .7) for a in (-30, 0, 30)]
    g.draai((x0+x1)/2, 566, 1.6, [(0, 0), (2.4, 4.6), (6, 8), (10.4, 9.4)], 0)
    M = [(0, 2), (18.6, 2), (18.6, 8.4), (6.4, 8.4), (6.4, 11.4), (18.6, 11.4)]
    for p, q, f in (((x0, 0), (x0, 52), lambda u: u), ((x1, 52), (x1, 0), lambda u: 52-u)):
        def zij(h, L):
            h.samen(lambda: [plaatje(h, d, 1.4, .5, N) for d in stukken_(LineString([(f(50.2-w*1.06), 504.4+y*1.26) for w, y in ((0, 16), (0, 0), (20, 0), (20, 14), (4.6, 14), (4.6, 4.6), (16, 4.6), (16, 9.4), (8.4, 9.4))]).buffer(1, join_style=2, cap_style=2))])
            V = Polygon([(f(u), y) for u, y in ((25, 506.6), (6.6, 506.6), (6.6, 531), (12.4, 526.6), (18, 524), (25, 522.6))]); rand_(h, V, [(-1, 0), (-1, 1.2), (.6, 1.2), (1, 0)], 0, 1, N, 1); bloemknop(h, f(15.6), 513.6, 6, 4, .2); [bloemblad(h, f(11), 520, 7, 3.4, a, 1.8, .1) for a in (0, 60, -60)]
        op_vlak(g, p, q, zij)


def helft_2(g, binnen=0):
    """De halve erker, tot aan de as op x = 836: muur, metselwerk, vensters, lijsten, dak en draagstenen."""
    B = 6.19; laag = lambda y: 127+B*y; gat = box(746, 187, 860, 480); nis = box(806, 503.6, 860, 541)
    baksteen_(g, (698, 127, 836, 584.8), 698, B, 10.4, [gat, nis, box(733, 159, 860, 187), box(774, 503.6, 802, 556)]); g.vlak((806, 503.6, 836, 541), -13, 30, BAK); [tandlaag(g, 806.4, 836, y, y+5.6, -4+k*2, 5, 5) for k, y in enumerate((526, 532))]; g.vlak((806, 537.6, 836, 541.4), -3, 20, BAK)
    # muurlijsten links van de erker
    for P in ([(0, 545.6), (3, 547), (4.6, 549.4), (4.6, 551), (3, 552.6), (0, 554.4)],): [balk(g, a, b, [(-6, P[0][1]), *P, (-6, P[-1][1])], BAK) for a, b in ((698, 774), (802, 836))]
    vormlaag(g, [(735, 0), (698, 0)], [(0, 171), (3, 172.6), (3, 176), (5, 178), (5, 181), (3.4, 182), (3.4, 187), (0, 188)]); vormlaag(g, [(742, 0), (698, 0)], [(0, 477.8), (8, 478.6), (8, 482.4), (5, 484), (5, 495.6), (0, 497)])
    # metselwerk van penanten, borstwering en fries
    V = toog(803, 869, 256.4, 248, 411.6); s0 = math.sqrt(2); L = 46*s0; Vz = toog(14.2, 53.6, 256.4, 248, 411.6); ts = lambda y0, y1: round((y1-y0)/B); bak = lambda h, x0, x1, y0, y1, uit, gaten=(), k=0: baksteen_(h, (x0, y0, x1, y1), x0+(5.2 if k else 0), (y1-y0)/ts(y0, y1), 10.4, gaten, uit, .9, 24 if uit == 0 else -27)
    for y0, y1, k in ((195.4, 201.2, 0), (212, 218, 1), (223, 235, 0)): bak(g, 773, 836, y0, y1, F_2, (), k); op_vlak(g, (727, 0), (773, 46), lambda h, l: bak(h, 0, L, y0, y1, 0, (), k))
    def baard(h, l, U):
        n = round(l/11.7); d = l/n; [h.vlak((d*i+.1, 201.6, d*i+4.6, 211.6), U, 20 if U == 0 else -27, BAK) for i in range(n)]; h.vlak((0, 201, l, 212.2), U-6, 20 if U == 0 else -27, BAK); m = round(l/20); e = l/m; h.vlak((0, 186.6, l, 195.6), U+1, 20 if U == 0 else -27, BAK); [h.vlak((e*(i+.36), 187, e*(i+.36)+8.6, 194.6), U+8, 4-U, BAK) for i in range(m)]
    op_vlak(g, (773, 0), (836, 0), lambda h, l: baard(h, l, F_2)); op_vlak(g, (727, 0), (773, 46), lambda h, l: baard(h, l, 0)); g.vlak((773, 187, 780, 243), F_2-.05, -40, BAK)
    bak(g, 773, 803, 260, 271, F_2); bak(g, 773, 803, 278, 284, F_2, (), 1); bak(g, 773, 803, 284, 394.6, F_2, [box(782.8, 270, 796.4, 399)]); bak(g, 773, 803, 394.6, 399, F_2, (), 1); bak(g, 773, 803, 405, 412, F_2); [plan(g, [(c+4*math.cos(t), -F_2+5-4.4*math.sin(t)) for t in (math.pi*i/14 for i in range(15))]+[(c-4, -F_2+17), (c+4, -F_2+17)], 394.4, 284.2, BAK) for c in (786.1, 793.1)]; [g.vlak((782, a, 797.4, b), F_2-1, -32, BAK) for a, b in ((283.6, 285), (394, 395.4))]; g.vlak((782.4, 284, 796.8, 394.6), F_2-6, -32, BAK)
    bak(g, 803, 836, 243, 412, W_2, [V.buffer(0).union(Polygon([(802, 256), *segment(803, 869, 247, 238.6, 2.5), (870, 256)]))]); r = segment(803, 869, 256.4, 248); m, Y, R = 836, 248+(33**2+8.4**2)/16.8, (33**2+8.4**2)/16.8; g.boogstenen(m, Y, R, R+8, 14, W_2, 90+math.degrees(math.asin(33/R)), 90, .8, BAK, -27)
    for a, b, k in ((421, 430.6, 0), (436, 460.6, 0)):
        bak(g, 773, 803, a, b, F_2, (), k); op_vlak(g, (727, 0), (773, 46), lambda h, l: bak(h, 0, L, a, b, 0, (), k)); bak(g, 803, 836, a, b, W_2-(7 if a > 430 else 0), (), k)
    [tandlaag(g, 804, 836, y, y+6, W_2-2+k, 5, 5) for k, y in enumerate((441, 447.6))]; g.vlak((803, 453.8, 836, 460.8), W_2, -27, BAK)
    def schuin_(h, l):
        bak(h, 0, L, 243, 412, 0, [Vz.union(Polygon([(13.2, 256), *segment(14.2, 53.6, 247, 238.6, 2.5), (54.6, 256)]))]); q = (39.4/2)**2; R = (q+8.4**2)/16.8; a = math.degrees(math.asin(19.7/R)); h.boogstenen(33.9, 248+R, R, R+8, 9, 0, 90+a, 90-a, .8, BAK, 22); raam_2(h, Vz, 0); [h.vlak((x, 256.4, e, 260), 1.2, 6) for x, e in ((0, 14.2), (53.6, L))]
        if binnen: h.vlak((3.5, 173, 64.3, 480), -27.6, 30, WIT, [Vz.buffer(-3, join_style=2)])
    op_vlak(g, (727, 0), (773, 46), schuin_); g.vlak((772, 256.4, 804, 260), F_2+1.2, -40)
    op_vlak(g, (803, W_2), (869, W_2), lambda h, l: None); w = Bouw(); w.X = 9e3; q = Gevel(w, g.H); half_raam(q, V, W_2); g.b.d.extend(w.d)
    # lijsten
    vormlaag(g, WEG_2[:-1]+MUUR_2, [(0, 217.4), (3.6, 218.4), (4.4, 219.6), (4, 221), (1.6, 222), (0, 223.4)]); rondgang(g, WEG_2, [(0, 234.6), (6.2, 234.6), (6.8, 236), (6.2, 238), [(4, 239), (2.8, 240.6), (2.4, 242)], (0, 243)], N, 8)
    vormlaag(g, WEG_2A[:-1]+MUUR_2, [(0, 411.6), (2, 412), (5.4, 416.4), (5.4, 418.2), (3, 419.6), (3, 421), (0, 421.4)]); vormlaag(g, WEG_2A, [(0, 430.2), (1.8, 431), (2.4, 432.6), (1.8, 434.6), (0, 436)]); vormlaag(g, WEG_2A[:-1]+MUUR_2, [(0, 460), (2.4, 462.6), [(2.4, 462.6), (5, 464), (7, 466.4)], (7.6, 468.6), (7.6, 471.4), (0, 471.5)]); vormlaag(g, WEG_2A[:-1]+MUUR_2, [(7.6, 471.4), (7.6, 478), (0, 478)], 14)
    for y, P in ((271, [(0, 271), (2.4, 272.4), (2.4, 274), (1.2, 275), (1.2, 277.4), (0, 278.4)]), (399, [(0, 398.6), (1.8, 400), (2.6, 402), (1.4, 403.4), (0, 405.4)])): omtrek(g, 773, 803, -F_2, -30, P, 1, 1, 0, BAK)
    kopblad_2(g, 788, F_2+.6, 242.6, 257)
    # dek, dak en vloerplaat
    D = [(1.2, 169.4), (20.6, 172.4), (20.6, 175), (17.4, 176.4), [(16.4, 178), (14.6, 180.6)], (12, 181.6), (12, 186.6), (8.4, 187.4), (0, 187.6)]; rondgang(g, WEG_2, D, N, 8); kern = lambda y0, y1, d=0: plan(g, [(836, 60 if binnen else 10), (836, -F_2+d), (773, -F_2+d), (773, -46+d), (727+d, 0), (727+d, 60 if binnen else 10)], y1, y0)
    kern(172.6, 186.6, 1); rondgang(g, WEG_2, [(-4, 157.4), (1, 160.4), (2.4, 163), (2.4, 168), (0, 170)], N, 8); A, B_, C, E = (773, F_2-4, 157.4), (836, F_2-4, 157.4), (836, 0, 143), (790, 0, 143); Z = lambda p: (p[0], -p[1], g.H-p[2]); O = [(773, 0, 157.6), (836, 0, 157.6)]
    g.samen(lambda: [viervlak(g, [Z(p) for p in q]) for q in ((A, B_, C, O[1]), (A, C, E, O[1]), (A, E, O[0], O[1]), ((731, 0, 157.6), A, E, O[0]))]); g.vlak((733, 157.4, 836, 173), 0, 10)
    rondgang(g, WEG_2, [(0, 477.6), (17.6, 480), (17.6, 482.4), (13.4, 483.6), (13.4, 485), [(12, 487), (11.6, 489.4)], (13, 490.6), (13, 495.6), (6.6, 496), (6.6, 499.4), [(5.6, 501), (2.6, 502.4)], (0, 503.6)], N, 8); kern(478.4, 503.6, 1); console_2(g, 773.4, 802.6)
    g.vlak(Polygon(vl((731, 503.4), (773.6, 503.4), (773.6, 540), [(773.6, 540), (770.6, 531), (765, 522), (753, 512)], (731, 512))), 16, 4)
    if binnen: kamer_2(g)


def half_raam(g, V, uit):
    """De helft van het voorraam, op de as doorgesneden."""
    K = box(700, 0, 836, 900); knip_rand(g, V, [(-.2, -8), (3, -8), (3.4, -7), (4.6, -6.6), (5.6, -7.4), (6, -9), (6.2, -13), (8, -13), (8.2, -14)], uit, K, BAK, 18); W = V.buffer(-7.6, join_style=2); knip_rand(g, W, [(0, -15), (0, -14), (1.6, -14), (2.4, -14.6), (3, -16), (3.2, -17)], uit, K, HOUT, 17.4); g.vlak(W.buffer(-2.4, join_style=2).intersection(K), uit-15.6, 17-uit, GLAS)


def kamer_2(g):
    """De binnenkant: bepleisterde wanden met paneellijsten, een vensterbank, een plafondlijst en een pilaster met kapiteel."""
    B = lambda P, m=WIT: rondgang(g, BIN_2, P, m, 1.6); plan(g, [(752, 62), (752, 20), (727, -5), (727, 62)], 478, 187, WIT); g.vlak((795, 411, 836, 480), 26, -23, WIT); g.vlak((795, 187, 836, 246), 26, -23, WIT)
    B([(9, 187), (9, 188.4), [(8, 190), (4, 192.4), (1.6, 197)], (1, 198.4), (2.6, 199), (3.6, 201.4), (2.6, 203.8), (1.4, 204.2), (1.4, 207), (0, 207)]); B([(0, 234.6), (5, 235), (5, 238), [(4, 239.6), (2, 241)], (0, 243)]); B([(0, 415.6), (5, 416), (5.4, 418), (4, 420), [(3, 421.4), (1.4, 422.6)], (0, 423.6)]); B([(0, 426.6), (2, 427.4), (2, 430.4), (0, 431.6)]); B([(0, 463.6), (1.4, 464.4), (1.4, 466.4), (2.4, 467), (2.4, 478), (0, 478)])
    rm = lambda h, v: (rand_(h, v, [(0, 0), (0, 1.4), (1, 1.8), (2.4, 1.2), (3, 0)], 0, 1, WIT, 1))
    op_vlak(g, (795, 23), (752, -20), lambda h, l: [rm(h, v) for v in ((5, 208.6, 59.6, 232), (6, 432.8, 59.4, 463))]); op_vlak(g, (752, -20), (752, -62), lambda h, l: (rm(h, (3, 208.6, 21, 232)), rm(h, (3, 432.8, 39.4, 463)))); op_vlak(g, (752, -42), (752, -63), lambda h, l: (h.vlak((0, 205, l, 410), 1.4, 4, WIT), [h.vlak((a, 205, b, 234), 2.6, 1, WIT) for a, b in ((.4, 5), (15, 20))], kopblad_2(h, 10.4, 2.4, 240, 256.6, 11), balk(h, -3, 24, [(0, 233.6), (6, 233.8), (6.4, 235), (4.6, 237), (2, 240), (0, 240.4)]), balk(h, -1.4, 22.4, [(0, 256), (3.4, 256.4), (3.4, 258), (0, 259)]), balk(h, -3, 24, [(0, 409.6), (2, 410), (3, 412.4), (4.4, 416), (0, 416.4)], WIT)))
    plan(g, [(752, 74), (752, 20), (795, -23), (836, -23), (836, 74)], 482, 477.6, HOUT)


def fig_2a(g): helft_2(g)


SNEE_2 = [Polygon([(885.4, 186.8), (913, 186.8), (913, 247), (903.6, 247), (903.6, 243), (885.4, 243)]), Polygon([(893, 412), (913, 422), (913, 478), (885.4, 478), (885.4, 471), (893, 461)]), box(936, 496, 998, 584.6), box(940, 127, 970, 173), box(980, 186.8, 999.6, 205)]


def fig_2b(g):
    """De doorsnede: de helft gezien vanaf de as, met de doorgesneden stenen in het snijvlak."""
    w = Bouw(); w.X = 9e3; q = Gevel(w, g.H); helft_2(q, 1); q.vlak((727, 503.6, 836, 584.8), -29, 62, BAK); g.b.d.extend({'g': [e], 'm': [0, 1, 0, 936, -1, 0, 0, 836, 0, 0, 1, 0]} for e in w.d)
    for v in SNEE_2: a, y0, b, y1 = v.bounds; g.baksteen((a, y0, b, y1), max(1, round((y1-y0)/6.1)), 9.6 if b-a < 40 else 19.8, (), 4, .9, BAK, 6, v, None, .03)
    for v in ([(865, 173), (885, 168.4), (888, 163), (894, 157), (937, 143.4), (940, 143.4), (940, 173), (1000, 173), (1000, 186.6), (874, 186.6), (874, 181.6), (871, 180.4), (868.6, 176.4), (865, 175)], [(868.4, 480), (886, 477.8), (913, 477.8), (913, 482.4), (998, 482.4), (998, 495.6), (872.6, 495.6), (872.6, 484)]): g.vlak(v, 4, 6, BETON)
    g.vlak((970, 167.4, 1001, 170), 4, 40, LOOD); g.vlak((989.4, 125, 991, 168), 4, 40, HOUT); g.vlak((998.4, 482.4, 1010.4, 495.4), 4, 60, HOUT)


def steenplan(g, V, lijnen, uit=6, mat=BAK, voeg=.9, diep=6):
    """Een doorgesneden muur in plattegrond: het vlak V door de lijnen in stenen verdeeld."""
    J = unary_union([LineString(l) for l in lijnen]).buffer(voeg/2, cap_style=2); [g.vlak(d.buffer(-.15, join_style=2), uit, diep, mat, klein=1) for d in delen(V.difference(J)) if d.area > 2]; g.vlak(V.buffer(-.6, join_style=2), uit-1, diep-1, MORTEL)


def fig_2c(g):
    """De plattegrond op vensterhoogte: penanten met steenverband, houten kozijnen en de natuurstenen vloerplaat."""
    m = 834; sp = lambda P: [(2*m-x, y) for x, y in P]; half_ = lambda P: Polygon(P+sp(P)[::-1]).buffer(0)
    vloer = [(half_([(654, 610), (654, 675), (711, 675), (758, 719.6), (758, 737)]), 0), (half_([(654, 610), (654, 675), (725.6, 675), (767.6, 716.4), (767.6, 728)]), 2.2), (half_([(654, 610), (654, 671), (727, 671), (771, 714), (771, 724)]), 3.6)]
    for (v, u), t in zip(vloer, [*[b for b, _ in vloer[1:]], None]): g.vlak(v, u, 6, N, [t.buffer(-.4, join_style=2)] if t is not None else ())
    for s in (0, 1):
        f = sp if s else (lambda P: P); [plaatje(g, LineString(f(l)).buffer(.45, cap_style=2), 1, 3.8, MORTEL) for l in ([(654, 620), (668, 620)], [(654, 640), (658, 640)], [(654, 661), (668, 661)], [(750, 620.4), (834, 620.4)][:0] or [(750, 629), (834, 629)], [(756, 657), (787, 688)], [(750, 664), (780, 694)], [(743, 672), (773, 702)], [(802, 694), (834, 694)], [(802, 704), (834, 704)], [(802, 714), (834, 714)])]
        L = [(688, 610), (718, 610), (718, 620), (728, 620), (728, 610), (750, 610), (750, 629), (740, 629), (740, 639), (750, 639), (750, 651), (756.4, 657.4), (749.6, 664.2), (756, 671), (750, 678), (743, 671.6), (736, 679), (727, 671), (727, 661), (718.6, 661), (718.6, 671), (668, 671), (668, 661), (658, 661), (658, 640), (668, 640), (668, 620), (688, 620)]
        J = [[(660, 620.4), (750, 620.4)], [(650, 640), (740, 640)], [(660, 661), (736, 661)], *[[(x, 620), (x, 661)] for x in (683, 693, 703, 713, 723, 733)], [(703, 609), (703, 620)], *[[(x, 661), (x, 672)] for x in (682, 692, 703)], [(660, 630), (683, 630)], [(723, 630), (741, 630)], [(657, 650.6), (673, 650.6)], [(673, 640), (673, 661)], [(733, 650.6), (751, 650.6)], [(735, 651), (757, 673)], [(733, 661), (743, 672)], [(743, 659), (736, 666)], [(750, 664), (743, 671)]]; steenplan(g, Polygon(f(L)).buffer(0), [f(l) for l in J])
        K = [(787, 687), (794, 694), (802, 694), (802, 723.6), *[(792-10*i/16, 723.6-3.4+abs(3.2*math.sin(math.pi*i/8))) for i in range(17)], (782, 723.6), (771, 723.6), (771, 714), (766, 709), (773, 702), (780, 694)]; steenplan(g, Polygon(f(K)).buffer(0), [f(l) for l in ([(771, 714), (803, 714)], [(780, 694), (800, 714)], [(787, 704), (803, 704)], [(787, 704), (787, 725)], [(773, 702), (785, 714)], [(794, 694), (787, 701)], [(780, 708), (773, 715)])])
        for P in ([(802, 704.4), (813, 704.4), (813, 712), (806.4, 712), (806.4, 713.6), (802, 713.6)], [(773, 688), (780, 694.6), (773.6, 701.4), (770.6, 698.4), (769, 699), (766.4, 695)], [(749.8, 664.6), (756.6, 671.4), (750.4, 678.6), (747.6, 675.6), (748.6, 674), (743.4, 671.4)]): g.vlak(Polygon(f(P)).buffer(0), 6.6, 5, HOUT)
        g.vlak(Polygon(f([(813, 707), (834, 707), (834, 708.6), (813, 708.6)])), 5, 5, GLAS); plaatje(g, LineString(f([(752.6, 673), (770, 690.4)])).buffer(.9, cap_style=2), 6, 3, GLAS)


# ---- Fig. 3: driehoekige erker met een penant op de punt ----
F_3 = 96.
WEG_3 = lambda e=582: [(688, -F_3), (674, -F_3), (674, -87), (587, 0), (e, 0)]
IMPOST_3 = [(0, 920.6), (1.6, 924), (3.4, 926), (4.4, 928.4), (4.4, 931.4), [(4, 933), (2, 934.6), (.6, 938)], (0, 938.6)]
IMPOST_3B = [(0, 943), (1.4, 944), (2.4, 945.4), (2.4, 947.2), (1, 949), (0, 949.6)]
VIJVER_3 = [(2, 800), (1.6, 801), (3.4, 803.6), (1.6, 806.2), [(3.6, 806.6), (4.6, 809), (4.4, 811)], (1.6, 812.4), [(1.6, 813), (3, 815.4), (2.4, 818)], (1.8, 819), [(3.4, 820), (5.2, 823), (5.4, 826), (4.4, 829.6), (2, 832)], (1.4, 833), (2, 835), [(3.4, 838), (4.6, 841.6)], (4.6, 843.4)]
ZUILTJE_3 = [(3.6, 1115.6), (3.6, 1116.6), [(3.2, 1118), (1.7, 1120), (1.6, 1121.6), (2.4, 1123.4), (3.6, 1125)], (3.6, 1127)]


def scheef_46(h, L, P, mat=N, a=0, b=0):
    """Een doorgaand profiel op een vlak onder 45 graden, van voren afgesneden op de muur (links) en op het vlak x = as (rechts)."""
    h.zet(mat, 1, a, round(L, 1), rond(Polygon([(-u, h.H-y) for u, y in P]).buffer(0)), 1, -1, 0)


def helft_3(g, e=1):
    """De halve erker boven de console: schuine wand met een boogvenster, penant op de punt, borstwering met balusters en een deklijst."""
    L = 87*math.sqrt(2); V = toog(18.4, 102, 920, 896, 1091.4); R = 48.4; B = 5.9; ringen = V.buffer(17.4, join_style=1); rij = lambda h, x0, x1, y0, y1, uit, gaten=(), s=18.6, d=30.4: g_rij(h, x0, x1, y0, y1, uit, gaten, s, d)
    def g_rij(h, x0, x1, y0, y1, uit, gaten, s, d): h.baksteen((x0, y0, x1, y1), max(1, round((y1-y0)/B)), s, gaten, uit, .9, BAK, 19.4 if d == 30.4 and x1 > 110 else d)
    niche = box(24, 1110, 102, 1133); hoek_ = 90-math.degrees(math.asin(41.8/R)); boogvak = Polygon([*cirkelboog(60.2, 944.3, R+17.6, 180-hoek_, hoek_, stap=3), *cirkelboog(60.2, 944.3, R-1, hoek_, 180-hoek_, stap=3)]).buffer(0)

    def schuin_(h, l):
        rij(h, 0, L, 879.4, 920.6, 0, [V, boogvak]); rij(h, 0, 18.4, 938.6, 1091.6, 0, [box(-1, 943, 19, 949.6)]); rij(h, 102, L, 938.6, 1091.6, 0, [box(101, 943, L+1, 949.6)], 19.4); rij(h, 0, L, 873, 879.4, 0, (), 10.4); rij(h, 0, L, 1108, 1137.4, 0, [niche], 10.4)
        a = 90-math.degrees(math.asin(41.8/R)); D = box(0, 879.4, L, 960); h.boogstenen(60.2, 944.3, R, R+8.7, 21, 0, 180-a, a, .8, BAK, 30.4, None, 1, D); h.boogstenen(60.2, 944.3, R+8.7, R+17.6, 21, 0, 180-a, a, .8, BAK, 30.4, None, 1, D); h.vlak(boogvak.buffer(-.4).intersection(D).difference(Point(60.2, 944.3).buffer(R+.7, quad_segs=24)), -1, 19, MORTEL)
        rand_(h, V, [(-.2, -10), (8.4, -10), (9.4, -11.4), (9.4, -13), (10.6, -13), (11, -14.4), (11, -20)], 0, 1, BAK, 27); K = V.buffer(-10.8, join_style=2); rand_(h, K, [(0, -21), (0, -20), (2, -20), (2.6, -21), (3.4, -22.4), (3.6, -23)], 0, 1, HOUT, 28); h.vlak(K.buffer(-2.6, join_style=2), -24, 26, GLAS)
        n = 9; [h.boogstenen(60.2, 944.3, R-8, R-.2, 19, -9.7, 180-a-1, a+1, .7, BAK, 16)]; h.vlak(V.buffer(20, join_style=2).intersection(box(30.4, 866, 112.4, 1156)).union(box(30.4, 866, 112.4, 1156)), -30.5, 32, WIT, [V.buffer(-6, join_style=2)])
        for x0, x1 in ((0, 18.4), (102, L)): [omtrek(h, x0, x1, 0, 30 if x0 == 0 else 18.6, P, int(x0 > 0), int(x0 == 0), 0, BAK) for P in (IMPOST_3, IMPOST_3B)]
        # borstwering onder het venster en balustrade boven de lijst
        h.vlak(niche, -9, 30.4, BAK); balk(h, 24, 102, [(-9, 1110), (-2, 1110), (-2, 1112.6), (-1, 1113), (-1, 1115.6), (-9, 1115.6)], BAK); balk(h, 24, 102, [(-9, 1127), (-1, 1127), (-1, 1128.6), (0, 1130), (0, 1133), (-9, 1133)], BAK); [gedraaid(h, 29.4+10.2*i, -4.4, ZUILTJE_3, None, 0, BAK) for i in range(7)]
        rij(h, 0, 18.4, 778.4, 846, 0, [box(-1, 787, 19, 799.6)]); rij(h, 102, L, 778.4, 846, 0, [box(101, 787, L+1, 799.6)], 19.4); rij(h, 18.4, 102, 782, 787.6, -5, (), 10.4, 25); omtrek(h, 0, 18.4, 0, 30.4, [(-8, 771.4), (1.8, 775), (1.8, 777), (.8, 778.4), (-8, 778.4)], 1, 1, 0, N); balk(h, 18, 102.4, [(-5, 787.4), (-4, 787.6), (-1.6, 789), (-1, 791), (-1, 794), (-3, 796), (-4.4, 799.8), (-25.4, 799.8), (-27, 796), (-29, 794), (-29, 790), (-26, 787.4)], BAK)
        omtrek(h, 0, 18.4, 0, 30.4, [(0, 787), (3, 788.4), (4.4, 790.4), (4.4, 794), (2, 796.4), (.4, 799.6)], 1, 1, 0, BAK); h.vlak((18.4, 843, 102, 847), 0, 30.4, BAK); [gedraaid(h, 60.2+15.2*i, -15, VIJVER_3, None, 0, BAK) for i in range(-2, 3)]
    op_vlak(g, (587, 0), (674, 87), schuin_); hoek = [(688, -F_3), (674, -F_3), (674, -87), (660, -73), (681, -52), (688, -59)]; plan(g, [(688, -F_3+1.8), (675, -F_3+1.8), (675, -86), (662.6, -73), (681, -54.4), (688, -61)], 846, 771.6, BAK)
    P2 = [(688, -F_3), (674, -F_3), (674, -87), (660, -73)]; rondgang(g, P2, [(-6, 771.2), (1.8, 775), (1.8, 777), (.8, 778.4), (0, 778.4)], N, 8); plan(g, [(688, -90), (680, -90), (680, -84), (668, -72.6), (681, -59.6), (688, -66)], 778, 771.2)
    vormlaag(g, P2, [(0, 787), (3, 788.4), (4.4, 790.4), (4.4, 794), (2, 796.4), (.4, 799.6), (0, 799.8)], 9.4)
    for y0, y1 in ((778.4, 787), (799.8, 846.4), (938.6, 943), (949.6, 1091.6), (1108, 1137.4)): g.baksteen((674, y0, 702, y1), max(1, round((y1-y0)/5.9)), 18.6, [box(682.6, 1115, 689, 1127)] if y0 > 1100 else (), F_3, .9, BAK, -66, box(674, y0, 688, y1)); plan(g, [(688, -F_3+1.4), (674.6, -F_3+1.4), (674.6, -86), (688, -73)], y1, y0, BAK)
    for P in (IMPOST_3, IMPOST_3B): vormlaag(g, P2, [*P], 9.4)
    knip = box(600, 1110, 688, 1130); gedraaid(g, 688, F_3-4.4, ZUILTJE_3, (0, 0, -1), 0, BAK); g.vlak((682.4, 1115, 688, 1127), F_3-9, -70, BAK)
    # sluitsteen op de punt: twee kussens met een kruis, staafjes en een meander
    g.vlak((674, 872, 688, 920.6), F_3+.4, -70); omtrek(g, 674, 688, -F_3-.4, -87, [(0, 872), (.8, 872), (.8, 888), (0, 889)], 1, 0); kopvlakken(g, (675.6, 874, 686.6, 885.4), (681.1, 879.7), (681.1, 879.7), F_3+1.2, 2.2); [g.vlak((675.6+3.2*i, 891, 677.6+3.2*i, 899.6), F_3+1.6, -80) for i in range(4)]; g.vlak((674, 900.6, 688, 903), F_3+1.2, -80); [plaatje(g, Polygon([(688, a), (677.4+k, a), (677.4+k, b), (688, b), (688, b-1.3), (678.7+k, b-1.3), (678.7+k, a+1.3), (688, a+1.3)]), 1.6, F_3+.6, N) for k, a, b in ((0, 906.4, 916.8), (2.7, 909, 914.4))]
    # lijsten rondom
    dek = [(0, 846), (2.4, 849), (23, 857.8), (23, 862.6), (20, 866), (13.6, 866), (12.4, 864), (10.8, 866.2), [(9.6, 867), (7, 869.4), (4.6, 870)], (4, 871), (1.4, 873), (0, 873)]; rondgang(g, WEG_3(571), dek, N, 8); plan(g, [(688, 0), (688, -92), (678, -92), (678, -84), (594, 0)], 866, 846)
    vormlaag(g, WEG_3(), [(0, 1091.4), (2.4, 1094), (2.8, 1096.6), (5, 1098.6), (6.2, 1100.4), (6.2, 1103.4), [(5, 1104.4), (2.4, 1106), (.8, 1108)], (0, 1108.4)]); vormlaag(g, WEG_3(), [(0, 1137.2), (2.4, 1138.6), (3, 1140.4), (2.4, 1142.4), (.8, 1143.4), (1.2, 1144.6), [(1.2, 1144.6), (1.6, 1146.4), (3.2, 1148)], (3.4, 1151.6), (5.8, 1152.4), (6.4, 1154), (6.4, 1156.4), (0, 1156.4)])


def console_3(g):
    """De vloerplaat en de console eronder: een getrapte kern die in de wand loopt en onder de punt een opengewerkte draagsteen met krullen."""
    rondgang(g, WEG_3(579.6), [(0, 1156), (7, 1156.4), (16.4, 1160.6), (17, 1162), (17, 1168), (14.4, 1171.6), (13.4, 1173.4), (9, 1173.4), (8, 1171.4), (6.4, 1173.4), (0, 1173.4)], N, 8); plan(g, [(688, 0), (688, -92), (678, -92), (678, -84), (594, 0)], 1173.4, 1156)
    K = vl((-19, 1173), [(-19, 1173), (-19.8, 1177), (-22.6, 1181.4)], (-22.6, 1184), (-24, 1186), (-26, 1190), (-26, 1197), [(-26, 1197), (-33, 1199.6), (-39, 1206), (-42, 1214), (-43, 1222)], (-48.6, 1222.6), [(-48.6, 1222.6), (-50, 1230), (-54, 1236.6), (-58, 1239.6)], (-58.6, 1242), (-60.8, 1244), (-60.8, 1247)); op_vlak(g, (587, 0), (680, 93), lambda h, l: scheef_46(h, l, [*K, (-66, 1247), (-66, 1173)]))
    U = vl((64, 1173), [(64, 1173), (62.6, 1177), (57, 1181)], (56, 1184), (52, 1188), (51, 1190), (51, 1196), [(51, 1196), (41, 1198.6), (32, 1206), (27, 1214), (24.6, 1222.6)], (18, 1222.6), [(18, 1222.6), (15.6, 1231), (9, 1239), (0, 1244.6)], (-1.6, 1247), (-1.6, 1252)); balk(g, 679, 688, [*U, (-20, 1252), (-20, 1173)])
    rand = vl((110, 1173), [(110, 1173), (108, 1177), (104, 1180.6)], (104, 1182.4), (100.4, 1185), (100, 1188.4), (98, 1189.6), (98, 1195.6), (96.4, 1196.6), [(96.4, 1196.6), (95.6, 1204), (92, 1213), (85, 1219.6), (75, 1222)], (73, 1227.6), (66, 1227.6), (64.4, 1223.6), (32, 1223.6), (30.4, 1228.6), (22, 1228.6), [(22, 1228.6), (19, 1235.6), (13, 1241.6), (5, 1245.6)], (1.6, 1247), (0, 1252)); vol = Polygon([(-u, y) for u, y in rand]+[(8, 1252), (8, 1173)]).buffer(0); vol = vol.intersection(box(-120, 1173, 8, 1189.9)).union(vol.intersection(box(-120, 1189, 0, 1252)))
    omtrek(g, 673.6, 688, -98, -40, [(u-98, y) for u, y in rand if y < 1190], 1, 0); wang = vol.intersection(box(-120, 1189.5, 8, 1252)); veld = Polygon([(-u, y) for u, y in vl((91.6, 1200), (31, 1200), [(31, 1200), (34, 1207), (33, 1213), (30.6, 1217)], (30.6, 1217), (82, 1217), [(82, 1217), (88, 1212), (91.6, 1204)])]).buffer(0)
    gat = veld.buffer(0).union(box(-92, 1189.4, -54, 1195.8)); spleet = lambda q: [plan_wang(g, d) for d in delen(q)]
    S = lambda P, b=2.6: LineString(vloei(P, 6)).buffer(b/2, cap_style=2, join_style=1); s1 = spiraal(-79, 1209.2, 6.6, -1, 90, 1.5); s2 = spiraal(-46, 1208, 6.8, -1, 270, 1.5); band = unary_union([LineString(s).buffer(1.2) for s in (s1, s2)]+[S([(-79, 1202.6), (-73, 1203), (-64, 1207.4), (-54, 1213), (-46, 1214.8)]), S([(-64, 1200), (-62.6, 1205), (-57, 1206.4), (-50.6, 1203)]), S([(-62, 1217), (-64, 1213), (-70, 1213.4)]), S([(-91, 1201), (-88, 1207), (-83, 1214)]), S([(-36, 1200), (-33.6, 1208), (-35, 1217)])]).intersection(veld.buffer(.6))
    spleet(wang.difference(gat)); spleet(band)
    vlak_ = [(u, y) for u, y in rand if y >= 1189.6]; lijn_ = LineString([(-u, y) for u, y in vlak_]); schil = lijn_.buffer(3.4, single_sided=True, join_style=2); schil = schil if schil.intersection(vol).area > schil.area*.6 else lijn_.buffer(-3.4, single_sided=True, join_style=2); [g.zet(N, 1, 677.6, 688, rond(Polygon([(x, g.H-y) for x, y in d.exterior.coords]))) for d in delen(schil.intersection(vol)) if d.area > 1]
    for a, l in ((-6, 17), (-26, 16), (-45, 13.6), (-64, 11)): bloemblad(g, 686.6, 1217, l, 4.6, a, 2.4, 95.6, .8)


def plan_wang(g, d):
    """Een plaat evenwijdig aan de zijkant, 4 dik, op de linker wang van de draagsteen; de maten zijn (diepte, y)."""
    for q in (stukken_(d) if d.interiors else [d]): g.zet(N, 1, 673.6, 677.8, [round(v, 2) for x, y in list(q.exterior.coords)[:-1] for v in (x, g.H-y)])


def fig_3a(g): helft_3(g); console_3(g)


def fig_3d(g):
    """De doorsnede over de as: vloerplaat en console, gezien vanaf het snijvlak."""
    w = Bouw(); w.X = 9e3; q = Gevel(w, g.H); console_3(q); g.b.d.extend({'g': [e], 'm': [0, 1, 0, 930, -1, 0, 0, 688, 0, 0, 1, -215.5]} for e in w.d)
    g.vlak(vl((821, 1369), (816, 1375), (815.4, 1383.6), (819, 1386), (820, 1388.4), (965.4, 1388.4), (965.4, 1370)), 3.4, 14, BETON); g.vlak(vl((866, 1388.4), [(866, 1388.4), (868, 1392.6), (873, 1396.4)], (874, 1399), (878, 1403.6), (879, 1405.4), (879, 1411.4), [(879, 1411.4), (889, 1414), (898, 1421.6), (903, 1429.6), (905.4, 1438)], (912, 1438), [(912, 1438), (914.4, 1446.6), (921, 1454.6), (930, 1460)], (932, 1462.4), (962.4, 1462.4), (962.4, 1388.4)), 3.4, 14, BETON)
    g.baksteen((962.4, 1393, 973, 1475.6), 13, 10.6, (), 3.4, .9, BAK, 40); g.baksteen((932, 1462.4, 962.4, 1475.6), 2, 10.2, (), 3.4, .9, BAK, 40); g.vlak((965, 1372, 972.6, 1373.6), 3, 40, HOUT); g.vlak((965, 1391.4, 972.6, 1393), 3, 40, HOUT)


def fig_3b(g):
    """De doorsnede loodrecht op de schuine wand: doorgesneden delen vooraan, penant, betimmering en kamer erachter."""
    ach = 34; steen = lambda v, uit=0: g.vlak(vl(*v), uit, ach, BETON); mets_ = lambda v, n, s=9.8, uit=0, d=ach: g.baksteen(Polygon(v).bounds if not isinstance(v, tuple) else v, n, s, (), uit, .9, BAK, d, Polygon(v) if not isinstance(v, tuple) else None, None, .04)
    steen([(700, 858), (721, 849), (723, 847), (796, 843.6), (816, 842.6), (819.6, 843.6), (819.6, 866.4), (796, 866.4), (796, 861), (759.4, 861), (758, 866.4), (714, 866.4), (712.4, 863.6), (710.4, 866.4), (703, 866.4), (700, 863)]); steen([(717, 1156), (707, 1160.6), (706, 1162), (706, 1168), (709, 1173), (714, 1173), (715.4, 1171), (717, 1173), (819.6, 1173), (819.6, 1156)])
    steen([(721.6, 1173), [(721.6, 1173), (723, 1178), (729, 1181.6)], (729, 1184), (731.6, 1186), (734.4, 1191), (734.4, 1196.6), [(734.4, 1196.6), (746, 1198.6), (755, 1206), (759, 1214), (760, 1222.4)], (766.4, 1222.4), [(766.4, 1222.4), (768.6, 1231), (774, 1237), (780, 1240)], (781, 1242.4), (783.4, 1244.6), (784, 1246), (816, 1246), (816, 1173)])
    mets_((816, 1177, 826.4, 1258), 13, 20); mets_((787, 1246, 816, 1258), 2, 19.6); mets_([(713.6, 866.4), (716, 868.6), (720, 871), (721.6, 875), (723, 878.6), (723, 896), (733.6, 896), (733.6, 906), (744, 906), (744, 896), (753, 896), (753, 866.4)], 6); mets_((796, 866.4, 826.4, 896), 3, 15.2)
    mets_([(723, 1092), (744, 1087), (744, 1100.6), (753, 1100.6), (753, 1156), (716.6, 1156), (717.6, 1152), (720, 1148), (722, 1144), (720.6, 1141), (721, 1139), (723, 1137.4), (723, 1130), (734, 1128.6), (734, 1112), (726, 1111), (723, 1107.6), (720, 1105.4), (717, 1104), (717, 1100), (720, 1096.6)], 11)
    # achter het snijvlak
    for a, b in ((723, 733.4), (733.4, 744)): mets_((a, 906.4 if a > 730 else 896.4, b, 1091), 32 if a > 730 else 33, 20, -9, 32)
    omtrek(g, 723, 733.4, 9, 32, [(0, 920.6), (1.6, 924), (3.4, 926), (4.8, 928.4), (4.8, 931.4), (3.6, 934), (.6, 938.6)], 1, 0, 0, BAK); omtrek(g, 723, 733.4, 9, 32, IMPOST_3B, 1, 0, 0, BAK); g.vlak((744, 896, 753, 1100), -9, 32, WIT); g.vlak((753, 866, 796, 1156), -24, 34, WIT); g.vlak((796, 896, 826.4, 1156), -16, 34, WIT); [balk(g, 796, 826.4, [(-16, 899+4*i), (-15.2, 899.4+4*i), (-15.2, 901.6+4*i), (-16, 902+4*i)], WIT) for i in range(4)]
    gedraaid(g, 728.6, -9, ZUILTJE_3, None, 0, BAK)
    for a, b, u in ((753, 796, -24), (796, 826.4, -16)):
        l, r = int(a > 790), int(a > 790); ob = lambda P: omtrek(g, a, b, -u, 33.8, P, l if a < 790 else 0, r, 0, WIT); ob([(0, 1092), (4, 1092.4), (4.6, 1096), (3, 1099), (1, 1100.6), (0, 1100.8)]); ob([(0, 1105), (1.2, 1105.4), (1.2, 1107.4), (0, 1108)]); ob([(0, 1144.4), (1.6, 1145), (1.6, 1155.8), (0, 1156)]); rand_(g, (a+(8 if a < 790 else 3), 1109.6, b-(2 if a < 790 else 4), 1141.6), [(0, 0), (0, 1.6), (1.6, 1.8), (3, 1), (3.6, 0)], u, 1, WIT, 1)
    # borstwering, links met een balustrade tussen twee penanten en rechts tegen het huis
    mets_((723, 778.4, 753, 846.6), 11, 30, -14, 32); [mets_((a, 800, b, 846.6), 8, 20, -12.4, 32) for a, b in ((723, 733), (744, 753))]; omtrek(g, 722.6, 753.4, 0, 33, [(-14, 771), (1.6, 775), (1.6, 777.4), (.6, 778.4)], 1, 1); omtrek(g, 723, 753, 0, 33, [(0, 782), (1, 786.4), (3, 788.4), (4.6, 790.4), (4.6, 794), (2, 796.4), (.4, 800)], 1, 1, 0, BAK); gedraaid(g, 738.4, -6, VIJVER_3, None, 0, BAK); g.vlak((733, 843, 744, 847), 0, 32, BAK)
    [mets_((a, 772, b, 843), 12, 20) for a, b in ((796, 806), (806, 816.4))]; omtrek(g, 796, 806, -.3, 32, [(0, 784), (2, 787), (3.6, 790), (3.6, 794), (1.6, 796.4), (.4, 800)], 1, 0, 0, BAK); g.vlak((816.4, 845, 826.6, 847.4), 0, 30, HOUT); g.vlak((819.6, 1156, 828, 1158.4), 0, 30, HOUT)


def fig_3c(g):
    """De plattegrond: twee schuine wanden met kozijnen, het penant op de punt en de geprofileerde vloerplaat."""
    m = 688; sp = lambda P: [(2*m-x, y) for x, y in P]; rand = lambda o: LineString([(500, 1308), (587, 1308), (674, 1395), (674, 1404), (702, 1404), (702, 1395), (789, 1308), (876, 1308)]).buffer(o, single_sided=False, join_style=2, cap_style=2)
    basis = Polygon([(546, 1269), (546, 1308), (587, 1308), (674, 1395), (674, 1404), (702, 1404), (702, 1395), (789, 1308), (830, 1308), (830, 1269)]); lagen = [(basis.union(rand(o).intersection(box(546, 1300, 830, 1500))).buffer(0), u) for o, u in ((17, 0), (10.4, 2), (7, 3.6), (4.6, 5), (2.4, 6.2))]; Q = [Polygon(max(delen(v), key=lambda d: d.area).exterior) for v, _ in lagen]
    for i, q in enumerate(Q): g.vlak(q, lagen[i][1], 6, N, [Q[i+1].buffer(-.4, join_style=2)] if i+1 < len(Q) else ())
    for s in (0, 1):
        f = sp if s else (lambda P: P); W = Polygon(f([(546, 1269), (616, 1269), (616, 1295), (622, 1300), (609, 1316), (602, 1323), (587, 1308), (577, 1308), (577, 1298), (568, 1298), (568, 1308), (546, 1308)])).buffer(0); J = [[(545, 1288), (597, 1288)], [(597, 1284), (617, 1284)], [(545, 1298), (568, 1298)], *[[(x, 1268), (x, 1288)] for x in (558, 568, 577, 587, 597, 607)], *[[(x, 1288), (x, 1309)] for x in (558, 568, 577, 587)], [(597, 1284), (597, 1304)], [(587, 1304), (609, 1304)], [(607, 1284), (607, 1304)], [(609, 1304), (596, 1317)], [(607, 1295), (618, 1295)]]; steenplan(g, W, [f(l) for l in J], 9); g.vlak(Polygon(f([(568, 1288.4), (577, 1288.4), (577, 1297.6), (568, 1297.6)])), 9.6, 4, ZWART)
        for P in ([(610, 1315.6), (617, 1308.4), (624.4, 1317), (617, 1324)], [(660, 1367), (667, 1360.4), (674, 1367), (667, 1374)]): g.vlak(Polygon(f(P)).buffer(0), 9.4, 5, HOUT)
        [plaatje(g, LineString(f(l)).buffer(.45, cap_style=2), 1.4, 6.6, MORTEL) for l in ([(622, 1300), (681, 1360)], [(624, 1317), (667, 1361)], [(617, 1324), (660, 1367)], [(602, 1323), (660, 1381)], [(622, 1299.4), (688, 1299.4)], [(616, 1269.6), (688, 1269.6)])]; plaatje(g, LineString(f([(620.4, 1320.4), (663.4, 1363.6)])).buffer(.9, cap_style=2), 5, 6, GLAS)
        [plaatje(g, LineString(f(l)).buffer(.4, cap_style=2), 1.6, u, MORTEL) for l, u in (([(580.6, 1324.4), (583.6, 1318.6)], .1), ([(658, 1401), (664, 1398)], .1), ([(657.6, 1420.4), (664, 1414)], .1))]
    P = Polygon([(660, 1381), (667, 1374), (674, 1367), (681, 1360), (688, 1367), (695, 1360), (702, 1367), (709, 1374), (716, 1381), (702, 1395), (702, 1404), (674, 1404), (674, 1395)]); steenplan(g, P, [[(674, 1367), (702, 1395)], [(702, 1367), (688, 1381)], [(681, 1374), (667, 1388)], [(695, 1388), (709, 1374)], [(688, 1381), (674, 1395)], [(673, 1395), (703, 1395)], [(684, 1395), (684, 1405)], [(693, 1395), (693, 1405)]], 9)


# ---- Fig. 4: houten erker op drie krulconsoles boven een fronton ----
AS_4 = 208
streep_4 = lambda g, w, b, d, u: plaatje(g, LineString(w).buffer(b/2, cap_style=1), d, u, N)


def rad_4(h, V, c, y, r, n, uit, diep=4, a0=0., b=1.2, naaf=2.2, hoeken=()):
    """Een plaat V met een open rad erin: velg, `n` spaken en naaf; `hoeken` zijn extra openingen."""
    P = Point(c, y); q = V.difference(P.buffer(r, quad_segs=14)); [q := q.difference(e) for e in hoeken]; spaak = unary_union([LineString([(c, y), (c+(r+.3)*math.cos(t), y+(r+.3)*math.sin(t))]).buffer(b/2, cap_style=2) for t in (a0+2*math.pi*i/n for i in range(n))]); q = q.union(spaak).union(P.buffer(naaf, quad_segs=8))
    glad(h, lambda: [plaatje(h, e, diep, uit-diep/2, N) for e in stukken_(q.buffer(0))]); h.knop(c, y, naaf*.62, f'r{naaf*.2}+.8 k{naaf*.42}+.3', uit, N)


def fries_4(h, x0, x1, K):
    """Het fries onder de goot: klossen met een krul en een bol, daaronder driegleuven, en open raderen ertussen."""
    h.vlak((x0, 890.4, x1, 931), -5, 12); grens = [x0, *[v for c in K for v in (c-4.9, c+4.9)], x1]
    for a, b in zip(grens[::2], grens[1::2]):
        if b-a < 12: h.vlak((a, 900, b, 922.4), 0, 8); continue
        m, r = (a+b)/2, 9.2; V = box(a, 900, b, 922.4); H = [box(*e).difference(Point(m, 911.2).buffer(r+2.2, quad_segs=14)) for e in ((m-12, 901.4, m-6, 907.4), (m+6, 901.4, m+12, 907.4), (m-12, 915, m-6, 921), (m+6, 915, m+12, 921))]; rad_4(h, V, m, 911.2, r-1, 4, 0, 5, math.pi/4, 1.5, 2.2, H); plaatje(h, Point(m, 911.2).buffer(r+.2, quad_segs=14).difference(Point(m, 911.2).buffer(r-1, quad_segs=14)), 1, .4, N)
    for c in K:
        balk(h, c-3.9, c+3.9, vl((25.4, 890.4), (25.4, 897), (19.4, 897), [(19.4, 897), (18.4, 895), (16.4, 893.8), (14, 894.4), (11.6, 897), (8.4, 899.8), (4, 900.8), (0, 900)], (-3, 900), (-3, 890.4))); schijf_4(h, c, 6, 896.4, 3); gedraaid(h, c, 22.4, [(1.5, 896.8), (1.4, 898.4), [(2, 899), (2.9, 900.6), (3, 901.8), (2.5, 903.4), (1.4, 904.5), (0, 904.8)]])
        h.vlak((c-4.9, 899.6, c+4.9, 924.6), -.6, 8); [h.vlak((c+a, 900.6, c+b, 922.4), 1.4, 1) for a, b in ((-4.9, -3), (-.9, .9), (3, 4.9))]; h.vlak((c-3.9, 924.4, c+3.9, 926.8), 2.6, 2)


def schijf_4(h, c, u, y, r):
    """Het oog van de krul aan weerskanten van een klos."""
    h.zet(N, 1, round(c-4.5, 1), round(c+4.5, 1), rond(Point(-u, h.H-y).buffer(r, quad_segs=9))); h.zet(N, 1, round(c-4.9, 1), round(c+4.9, 1), rond(Point(-u, h.H-y).buffer(r*.42, quad_segs=6)))


def ruiten_4(h, x0, x1, L):
    """De ramen tussen twee stijlen: L = [(links, rechts), ...] van de ruiten, met een paneelregel op halve hoogte."""
    R = [(a, y0, b, y1) for a, b in L for y0, y1 in ((934.2, 1016.6), (1033.2, 1203.6))]; h.vlak((x0, 930, x1, 1212), -2.6, 9, N, [box(*r) for r in R])
    for r in R: rand_(h, r, [(-1.4, -2.6), (-1.4, -1.8), (-.5, -1.6), (0, -2.6), (.8, -4.4), (1, -6)], 0, 1, N, 8); h.vlak(r, -6.6, 8, GLAS)
    for (_, a), (b, _) in zip(L, L[1:]): m = (a+b)/2; [h.vlak((m-2.2, y0, m+2.2, y1), -.8, 3) for y0, y1 in ((930, 1020), (1030.6, 1206))]
    h.vlak((x0, 1019.6, x1, 1031), -.2, 4, N, [box(x0+5, 1021.8, x1-5, 1028.8)]); h.vlak((x0+4, 1021, x1-4, 1029.6), -1.8, 4); balk(h, x0, x1, [(-4, 1205), (-1, 1205.2), (-1, 1206.8), (-2.2, 1207.4), (-2.2, 1209), (-.6, 1210.4), (-.6, 1212.6), (-4, 1212.6)])


def druip_4(c):
    """Het gedraaide ornament dat in het onderste stijlpaneel hangt, als silhouet en met de openingen van het rad."""
    P = Point(c, 1045.6); V = unary_union([Polygon([(c-6, 1033), (c+6, 1033), *vloei([(c+6, 1033.6), (c+3.6, 1035.4), (c+2, 1037.4), (c+2.4, 1039.6)], 5), *vloei([(c-2.4, 1039.6), (c-2, 1037.4), (c-3.6, 1035.4), (c-6, 1033.6)], 5)]), P.buffer(7, quad_segs=12), Polygon([(c-4.8, 1050), (c+4.8, 1050), *vloei([(c+4.6, 1050.6), (c+2.4, 1054.6), (c+1.1, 1059.6)], 5), *vloei([(c-1.1, 1059.6), (c-2.4, 1054.6), (c-4.6, 1050.6)], 5)]), box(c-2.8, 1059.4, c+2.8, 1062.6), box(c-2.2, 1062, c+2.2, 1073), box(c-1.3, 1072, c+1.3, 1075), box(c-2.7, 1074.6, c+2.7, 1077.2), Polygon([(c-2.2, 1077), (c+2.2, 1077), (c+.9, 1115), (c-.9, 1115)]), Point(c, 1118).buffer(2.3, quad_segs=8)])
    gat = P.buffer(5.4, quad_segs=12).difference(P.buffer(1.7, quad_segs=6)).difference(unary_union([LineString([(c-7*math.cos(t), 1045.6-7*math.sin(t)), (c+7*math.cos(t), 1045.6+7*math.sin(t))]).buffer(.5, cap_style=2) for t in (math.pi/8+math.pi/4*i for i in range(4))]))
    return V, delen(gat)


def stijl_4(g, x0, x1, u0, u1, zijden):
    """Een hoekstijl met kapiteel, middenblok en voet; `zijden` zijn de vlakken (tekenvlak, hangend ornament) die een paneel dragen."""
    om = lambda P: omtrek(g, x0, x1, -u1, -u0, P)
    for y0, y1 in ((930, 1020), (1030, 1213), (1228, 1271.4)): plan(g, [(x0+2.4, -u0), (x0+2.4, -u1+2.4), (x1-(2.4 if x1 > AS_4 else 0), -u1+2.4), (x1-(2.4 if x1 > AS_4 else 0), -u0)], y1, y0)
    om([(0, 930), (4.6, 930.4), (4.6, 932.4), [(4.6, 932.4), (3.6, 934), (1.8, 935.4), (1.4, 936.6)], (1.4, 939.8), (0, 940.4)]); om([(0, 942.8), (1.4, 943.4), (1.9, 944.6), (1.4, 946), (0, 946.6)]); om([(0, 1015.8), (1.2, 1016.4), (1.2, 1019), (2.4, 1019.8), (2.4, 1030.6), (1.2, 1031.6), (1.2, 1032.4), (0, 1034)]); om([(0, 1208), (1.4, 1208.6), (1.4, 1213), (0, 1213)])
    for h, a, b, hang in zijden:
        c = (a+b)/2; w = (b-a)/2-2.9; V, G = druip_4(c); rijk = box(c-w, 1036, c+w, 1206)
        glad(h, lambda: [h.vlak((a, y0, b, y1), 0, 2.4, N, q) for y0, y1, q in ((930, 1020, [box(c-w, 948.4, c+w, 1013.4)]), (1228, 1271.4, [box(c-w, 1233.8, c+w, 1267.8)]))])
        if hang: q = box(a, 1030, b, 1213).difference(rijk.difference(V)).difference(unary_union(G)).buffer(0); glad(h, lambda: [h.vlak(e, 0, 2.4, N, klein=.2) for e in stukken_(q)]); plaatje(h, Point(c, 1045.6).buffer(7, quad_segs=12).difference(Point(c, 1045.6).buffer(5.6, quad_segs=12)), 1, .3, N); h.vlak((c-2.6, 1059.8, c+2.6, 1062.2), .8, 1); h.vlak((c-2.6, 1074.8, c+2.6, 1077), .8, 1)
        else: glad(h, lambda: h.vlak((a, 1030, b, 1213), 0, 2.4, N, [box(c-w, 1037, c+w, 1204.4)]))
        kopvlakken(h, (c-w+1.8, 1235.6, c+w-1.8, 1266), (c, 1239.2), (c, 1262.4), -2.4, 2.4); kopvlakken(h, (a+.6, 1021.8, b-.6, 1028.6), (a+4, 1025.2), (b-4, 1025.2), 2.4, 1.8)


def beugel_4(h, D=25, dik=24):
    """Een krulconsole: een S-vormige band met een voluut, drie gleuven op de buitenkant en een dunnere plaat in de holte."""
    boven = vloei([(119.4, 1317.4), (119.6, 1324), (123, 1333), (130, 1341), (140, 1345), (153, 1346.4), (165, 1349), (174, 1355), (180, 1362), (183.4, 1368.6)], 5); onder = vloei([(175, 1368.6), (172, 1363.6), (165, 1357.4), (155, 1354.4), (140, 1353), (129, 1350), (121, 1343), (115.4, 1335.6)], 5)
    V = Polygon([(106.6, 1317.4), *boven, *onder, (106.6, 1328)]).buffer(0).union(Point(106.6, 1328).buffer(10.6, quad_segs=16)).buffer(0); lijn_ = LineString(onder); gleuf = LineString([p for p in onder if 1347 < p[1] < 1366.6]).buffer(1.7, cap_style=2); holte = V.difference(gleuf).buffer(0); holte = max(delen(holte), key=lambda q: q.area)
    glad(h, lambda: [h.vlak(holte if i % 2 else V, D-dik/7*i, dik/7*(i+1)-D, N) for i in range(7)]); W = Polygon([(119.4, 1317.4), *boven, (196, 1368.6), (196, 1317.4)]).buffer(0); h.vlak(W, D-dik/2+4, dik/2+4-D)
    for u in (D, D-dik-.9): streep_4(h, spiraal(106.6, 1328, 8.6, -1, 0, 1.3), 1.1, 1.2, u+.2)


def links_4(g, vol=1):
    """De rechterhelft van de erker: stijlen, zijvlak en de helft van de console; de andere helft is gespiegeld."""
    def flank(h, L):
        fries_4(h, 402, 523, (410, 445.4, 480.4, 514.8)); ruiten_4(h, 418.6, 506.6, [(420.8, 504.6)]); stijl_4(g, 292.4, 309, 104.4, 121, [(h, 404.4, 418.6, 0)]); stijl_4(g, 292.4, 309, 0, 16.4, [(h, 506.6, 523, 0)])
        G = box(424.6, 1235, 500.6, 1264.2).union(Point(462.6, 1237).buffer(5, quad_segs=9)).union(Point(462.6, 1262.4).buffer(5, quad_segs=9)); B = box(427.2, 1237.6, 498, 1261.6); glad(h, lambda: h.vlak((418.6, 1228, 506.6, 1271.4), -1.4, 6, N, [G])); h.vlak(G.buffer(1), -4, 7); h.vlak(B, -1.8, 5); kopvlakken(h, (429.6, 1240, 495.6, 1259.4), (438.4, 1249.7), (487, 1249.7), -1.8, 3); [h.knop(462.6, y, 2, 'r.6+1.4 k2+.6', -4, N) for y in (1235.6, 1263.8)]
    op_vlak(g, (309, 523), (309, 0), flank)
    def front(h):
        a, b = 292.4, 309; c = (a+b)/2; w = (b-a)/2-2.9; V, G = druip_4(c); rijk = box(c-w, 1036, c+w, 1206)
        glad(h, lambda: [h.vlak((a, y0, b, y1), 0, 2.4, N, q) for y0, y1, q in ((930, 1020, [box(c-w, 948.4, c+w, 1013.4)]), (1228, 1271.4, [box(c-w, 1233.8, c+w, 1267.8)]))]); q = box(a, 1030, b, 1213).difference(rijk.difference(V)).difference(unary_union(G)).buffer(0); glad(h, lambda: [h.vlak(e, 0, 2.4, N, klein=.2) for e in stukken_(q)]); plaatje(h, Point(c, 1045.6).buffer(7, quad_segs=12).difference(Point(c, 1045.6).buffer(5.6, quad_segs=12)), 1, .3, N); h.vlak((c-2.6, 1059.8, c+2.6, 1062.2), .8, 1); h.vlak((c-2.6, 1074.8, c+2.6, 1077), .8, 1)
        kopvlakken(h, (c-w+1.8, 1235.6, c+w-1.8, 1266), (c, 1239.2), (c, 1262.4), -2.4, 2.4); kopvlakken(h, (a+.6, 1021.8, b-.6, 1028.6), (a+4, 1025.2), (b-4, 1025.2), 2.4, 1.8)
        # borstwering onder het zijraam: een raam met een rad van acht bladen
        B = box(251, 1234, 285.4, 1267.8); K = Point(268.2, 1250.6); glad(h, lambda: h.vlak((243.6, 1228, 292.4, 1271.4), -1.4, 6, N, [B])); h.vlak(B.buffer(1), -4.6, 7); glad(h, lambda: h.vlak(B.buffer(-2.2, join_style=2), -1.8, 5, N, [K.buffer(13.6, quad_segs=14)])); T = K.buffer(12, quad_segs=14).difference(K.buffer(2.9, quad_segs=8)).difference(unary_union([LineString([(268.2-14*math.cos(t), 1250.6-14*math.sin(t)), (268.2+14*math.cos(t), 1250.6+14*math.sin(t))]).buffer(.55) for t in (math.pi/4*i for i in range(4))])); [h.vlak(e, -1.8, 5, N, klein=.2) for e in delen(T)]; h.knop(268.2, 1250.6, 1.2, 'r.6+1.2 k1.2+.8', -4.6, N, 1)
        h.vlak((241.2, 1228, 245.6, 1271.4), -.8, 5)
    geef(g, 0, 121, front)


def ring_4(g, P, vol=1, zak=9):
    """Een houten lijst om de drie zijden, uit drie stukken die op de hoeken in verstek zitten, met de nerf in de lengte."""
    q = omtreklijn(P); V = rond(Polygon([(-u, g.H-y) for u, y in [*q, (-zak, q[-1][1]), (-zak, q[0][1])]]).buffer(0)); geef(g, 0, 121, lambda h: h.zet(N, 1, 107, 309, V, 1, -1, 0)); op_vlak(g, (107, 0), (107, 121), lambda h, l: h.zet(N, 1, 0, 121, V, 0, -1, 0)); op_vlak(g, (309, 121), (309, 0), lambda h, l: h.zet(N, 1, 0, 121, V, 1, 0, 0))
    if vol: plan(g, [(115.5, 0), (115.5, -112.5), (300.5, -112.5), (300.5, 0)], q[-1][1], q[0][1])


def dak_4(g):
    """Het schuine dak tegen de muur, met een knik boven de goot."""
    P = [(152, 0, 771), (264, 0, 771), (320, 134, 857), (348.8, 161, 873.6), (67.2, 161, 873.6), (96, 134, 857)]; dakvlak(g, P, 2.4, LOOD); [dakvlak(g, Q, 2.4, LOOD, None, (AS_4, 0, 860)) for s in (1, -1) for Q in ([(AS_4+s*56, 0, 771), (AS_4+s*112, 134, 857), (AS_4+s*112, 0, 857)], [(AS_4+s*112, 134, 857), (AS_4+s*140.8, 161, 873.6), (AS_4+s*140.8, 0, 873.6), (AS_4+s*112, 0, 857)])]


@van(HOUT)
def erker_4(g):
    """De erker zelf: goot, fries, ramen, borstwering, voet en drie consoles op een schotel."""
    om = lambda P, dik=None: ring_4(g, P, not dik)
    om([(39.8, 873), (39.8, 876.6), (37, 877.4), (36.6, 879.4), [(36.6, 879.4), (33.4, 881), (31, 884), (29, 884.6)], (28.6, 885.4), (28.6, 890.4), (0, 890.4)]); om([(0, 890.4), (2.8, 890.8), (2.8, 894.6), (1.9, 895.2), (1.9, 897.4), (1, 898), (1, 899.8), (0, 900.4)], 8); om([(0, 921.8), (2.8, 922.4), (2.8, 924.4), (0, 924.8), (0, 931)], 8)
    om([(0, 1211), (9.6, 1213), (9.6, 1215.4), (8.4, 1216.2), [(8.4, 1216.2), (5, 1217.4), (3, 1220)], (1.4, 1220.8), (1.4, 1223), (2.6, 1223.6), (2.6, 1227), (.8, 1228.6), (0, 1228.8)]); om([(0, 1271), (2, 1271), (2, 1288.4), (1, 1289), (1, 1290.8), (3.4, 1291.4), (4.4, 1293), (4.4, 1295.6), [(4.4, 1295.6), (8.4, 1297.4), (11.6, 1300.4), (13.8, 1304), (14.6, 1308)], (14.6, 1310), (6, 1310.4), [(6, 1310.4), (4.6, 1312.4), (2, 1313.6), (.4, 1315)], (0, 1317.4)])
    spiegel_44(g, AS_4, lambda: links_4(g))
    def front(h):
        fries_4(h, 107, 309, [AS_4+e for e in (-92.4, -55.6, -18.5, 18.5, 55.6, 92.4)]); ruiten_4(h, 123.6, 292.4, [(126.6, 170), (178.6, 237.4), (246, 289.4)])
        B = box(180, 1233.6, 236, 1267.4); glad(h, lambda: h.vlak((172, 1228, 244, 1271.4), -1.4, 6, N, [B])); h.vlak(B.buffer(1), -4.6, 7); h.vlak(B.buffer(-2.2, join_style=2), -1.8, 5); rand_(h, B.buffer(-4, join_style=2), [(0, 0), (0, .8), (1, .8), (1.4, 0)], -1.8, 1, N, 1); kopvlakken(h, (186, 1239.4, 230, 1261.8), (197, 1250.5), (219, 1250.5), -1.8, 4)
    geef(g, 0, 121, front)
    # drie consoles op een schotel
    spiegel_44(g, AS_4, lambda: beugel_4(g)); op_vlak(g, (220, 230), (220, 0), lambda h, L: beugel_4(h, 0)); g.vlak((196, 1317.4, 220, 1368.6), 40, 0); kruis_ = unary_union([box(181.6, -52, 234.4, 0), box(173, -25.6, 243, -.4), box(195, -59, 221, 0)]); plan(g, list(kruis_.exterior.coords)[:-1], 1376, 1368.4)
    omtrek(g, 201, 215, -55.4, -50.4, [(0, 1376), (.4, 1377.6), [(.4, 1377.6), (1.6, 1379.6), (3.8, 1380.8)], (4, 1381), (4, 1383), (2, 1383.4)]); g.vlak((176, 1376, 240, 1392), 24, 0); beide_ = lambda h, L: (rand_(h, (501, 1378.4, 522, 1389.8), [(0, 0), (0, .8), (1.2, .8), (1.6, 0)], 0, 1, N, 1), kopvlakken(h, (503, 1380.4, 520, 1387.8), (507, 1384.1), (516, 1384.1), 0, 1.6)); spiegel_44(g, AS_4, lambda: op_vlak(g, (240, 523), (240, 0), beide_))
    rondom_as(g, AS_4, 24, -90, lambda: gedraaid(g, AS_4, 24, [(25, 1375.6), [(25, 1376), (24.4, 1379.6), (22, 1384.6), (17.6, 1389), (11, 1392.2), (8, 1392.8)], (8, 1393.4), (9.6, 1394), [(9.6, 1394), (11.6, 1396), (12.6, 1399), (12.8, 1401)], (11.4, 1401.6), (7.4, 1400.8), [(7.4, 1401), (6.4, 1402.6), (3, 1405), (1, 1407)]], (0, 0, 2)))


def onder_4(g):
    """Het fronton onder de erker, met een kam, bollen op voetstukken en oren op de hoeken."""
    puntfronton(g, AS_4, 1467, 1407, .4194, [(0, 124, 35), (2.6, 122.4, 34), (4, 120, 31), (10.8, 113, 25), (13.6, 111.6, 23), (20.4, 110, 21.6), (24, 108, 18)]); omtrek(g, 107.6, 308.4, -10.4, 4, [(13, 1464), (15, 1465), (15, 1467), (10.8, 1467.6), (10.8, 1475), (9, 1476), (8.4, 1477.6), [(8.4, 1477.6), (5, 1478.6), (2, 1480.6)], (0, 1481.4)])
    def half():
        for V in (box(108, 1481, 130.6, 1491.6),): g.vlak(V, 10.4, 0, N, [Polygon([(111.4, 1484), (127.2, 1484), (127.2, 1492), (111.4, 1492)])]); g.vlak(V, 7, 0); g.vlak(Polygon(vloei([(112.6, 1485.4), (115.6, 1487), (119.4, 1486.4), (123, 1487), (126, 1485.4)], 4)+[(126, 1488), (119.4, 1491.6), (112.6, 1488)]), 9.4, 0)
        g.vlak((109.4, 1424.4, 131, 1450), 26, -4); vierkant_(g, 120.2, 15, [(4.6, 1410), (6.6, 1410.4), (6.6, 1412.8), (5.2, 1413.4), [(5.2, 1413.4), (5.8, 1416.4), (7.2, 1419)], (10.4, 1419.4), (10.4, 1421.4), (11.4, 1422), (11.4, 1424.6)]); gedraaid(g, 120.2, 15, [[(10.7*math.sin(math.pi*i/20), 1400-10.7*math.cos(math.pi*i/20)) for i in range(21)]])
        g.vlak(Polygon([*vloei([(96.4, 1425.4), (89, 1428), (84.4, 1433), (83.4, 1439.4), (86.6, 1445.4), (92, 1448.6), (96.8, 1449.8)], 5), (97.4, 1456), (110, 1452), (110, 1436.4), *vloei([(109.4, 1436.6), (103.6, 1438.4), (98, 1436.4), (94.6, 1431.6), (96.4, 1425.4)], 5)]).buffer(0), 21, -9)
        K = Polygon([(131, 1427.4), (160, 1413.6), *vloei([(160, 1413.6), (164.4, 1409.4), (166, 1403.8)], 4), (168.6, 1402.2), *vloei([(168.6, 1402.2), (169.6, 1397), (172.6, 1392.8), (176.6, 1391.4)], 4), (210, 1391.4), (210, 1412), (131, 1444)]); g.vlak(K, 16, 0); g.vlak(Point(176.4, 1396).buffer(4, quad_segs=10), 18, 0); streep_4(g, spiraal(176.4, 1396, 3.2, 1, 90, 1.2), .8, 1, 18.2); streep_4(g, [(131, 1428), (160.4, 1414)], 2.4, 20, 9.4)
    spiegel_44(g, AS_4, half)


def fig_4a(g): dak_4(g); erker_4(g); onder_4(g)


def fig_4b(g):
    """Hetzelfde van opzij, met de muur rechts."""
    w = Bouw(); w.X = 9e3; fig_4a(Gevel(w, g.H)); g.b.d.extend({'g': [e], 'm': [0, 1, 0, 523, -1, 0, 0, 309, 0, 0, 1, 0]} for e in w.d)


# ---- Fig. 5: stenen erker met drie zijden, twee verdiepingen en een schotel op een kop ----
AS_5, U_5 = 941, 31.5
Z_5 = lambda x: (x-879.5)*math.sqrt(2)


def ring_5(g, P, vol=1, zak=13):
    """Een lijst om de drie zijden, in verstek op de hoeken en vlak afgesneden op de muur."""
    q = omtreklijn(P); V = rond(Polygon([(-u, g.H-y) for u, y in [*q, (-zak, q[-1][1]), (-zak, q[0][1])]]).buffer(0)); L = U_5*math.sqrt(2); t = math.tan(math.pi/8)
    op_vlak(g, (879.5, 0), (911, U_5), lambda h, l: h.zet(N, 1, 0, round(L, 2), V, 1, -round(t, 4), 0)); op_vlak(g, (971, U_5), (1002.5, 0), lambda h, l: h.zet(N, 1, 0, round(L, 2), V, round(t, 4), -1, 0)); geef(g, 0, U_5, lambda h: h.zet(N, 1, 911, 971, V, round(t, 4), -round(t, 4), 0))
    if vol: plan(g, [(897.4, 0), (916.2, -18.8), (965.8, -18.8), (984.6, 0)], q[-1][1], q[0][1])


def riet_5(h, c, y0, y1, r=1.15, steek=2.5):
    """Drie rietstaven op een pilaster."""
    for o in (-steek, 0, steek): plan(h, [(c+o+r*math.cos(math.pi*i/10), -r*.8*math.sin(math.pi*i/10)) for i in range(11)]+[(c+o-r, 1), (c+o+r, 1)], y1, y0)


def pilaster_5(h, x0, x1, y0, y1, ringen, impost=None):
    """Een pilaster met twee ringen, riet op het onderste deel en een voet."""
    c = (x0+x1)/2; h.vlak((x0, y0, x1, y1), 0, 7); om = lambda P: omtrek(h, x0, x1, 0, 7, P); a, b = ringen; s = min(1, (x1-x0)/9.4)
    if impost: om([(0, y0), (1.6, y0+.8), (1.6, y0+2.2), (1, y0+2.8), (1, y0+5.4), (.2, y0+7)]); y0 += 9.6; om([(0, y0), (.8, y0+.4), (.8, y0+1.8), (0, y0+2.2)])
    else: om([(0, y0+1.6), (.7, y0+2), (.7, y0+4.6), (0, y0+5)])
    for y in ringen: om([(0, y-4), (.8, y-3.6), (.8, y-2.4), [(1, y-2.4), (1.9, y-1), (1.9, y+1), (1, y+2.4)], (.8, y+2.4), (.8, y+3.6), (0, y+4)])
    if s > .6: [riet_5(h, c, p, q, 1.15*s, 2.6*s) for p, q in ((a-13, a-4), (a+4, b-4), (b+4, y1-7))]; [bol(h, c+o*s, a-14.6, 1*s, 1*s, hoog=.8, uit=0) for o in (-2.6, 0, 2.6)]
    om([(0, y1-7.4), (.9, y1-7), (.9, y1-5.4), (.2, y1-5), (.2, y1-3.6), [(.4, y1-3.4), (1.6, y1-1.8), (2, y1-.6)], (2, y1)])


def lijstje_5(h, V, b=1.3, hoog=.9, uit=0):
    """Een smalle verheven rand binnen de omtrek V."""
    glad(h, lambda: [plaatje(h, e, hoog+1, uit+(hoog-1)/2, N) for e in stukken_(V.difference(V.buffer(-b, join_style=2)))])


def ruit_5(h, r, zak=-3.):
    """Een ruit in een geprofileerd raamhout."""
    rand_(h, r, [(-2.4, zak), (-2.4, zak+1), (-1.6, zak+1.2), (-1.2, zak+.4), (-.4, zak+.4), (0, zak-.6), (0, zak-2)], 0, 1, N, 3-zak); h.vlak(r, zak-2.6, 4-zak, GLAS)


def console_5(h, c, w=3.):
    """Een kleine console met een rol en drie ribben."""
    P = lambda d: vl((-1, 826.6), (4-d, 827.2), [(4-d, 827.2), (4.4-d, 829.4), (3.4-d, 832), (2-d, 833.4)], [(2-d, 833.4), (2.4-d, 836), (1.4-d, 841), (1.2-d, 845.6)], (-1, 845.6)); balk(h, c-w, c+w, P(.8)); [balk(h, c+a*w, c+b*w, P(0)) for a, b in ((-1, -.5), (-.2, .2), (.5, 1))]


def knoppen_5(h, K, T):
    """Het fries onder de voet: ronde knoppen in vierkante velden en driegleuven ertussen."""
    for c in K: lijstje_5(h, box(c-4.8, 1242.4, c+4.8, 1251.4), .8, .7); bol(h, c, 1246.9, 2.9, 2.9, hoog=2.4, uit=0)
    for c in T: [h.vlak((c+a-.7, 1242.4, c+a+.7, 1251.4), .8, 1) for a in (-2, 0, 2)]


def zijde_5(h, L):
    """Een schuine zijde; de maten zijn langs het vlak gemeten."""
    for a, b in ((0, 7.6), (38, L)): h.vlak((a, 778, b, 799), 0, 5)
    [gedraaid(h, 12.6+5.1*i, -2.6, [(1.9, 778), (1.9, 780.6), (1.1, 781.6), (1, 783.4), (1.7, 784.2), (1.7, 785.6), (1, 786.4), [(1.2, 787.4), (2.2, 789.4), (2.5, 791.4), (2, 793.4), (1.1, 795)], (1.7, 795.6), (2, 796.6), (2, 799)]) for i in range(5)]
    [console_5(h, c) for c in (4.4, 36)]; K = Point(21, 836.4); schijf(h, 21, 836.4, [(7, 0), (7, 1.3), (6, 1.5), (5.4, .8), (4.8, 1.4), (4, 1.2), (3.7, .2)]); bloemknop(h, 21, 836.4, 3.2, 6, .2); lijstje_5(h, box(9.4, 828.4, 31, 844), 1); [lijstje_5(h, V, 1.1, .8) for V in (box(3, 852.6, 41.6, 872), box(6.4, 855.4, 38.4, 869.4))]; palmen_5(h, 9.6, 35.2, 6)
    h.vlak((0, 878, L, 991), -3, 6, N, [box(25, 880.6, 38.6, 903), box(25, 919, 38.6, 985.6)]); [ruit_5(h, r) for r in ((25, 880.6, 38.6, 903), (25, 919, 38.6, 985.6))]; h.vlak((14.3, 879, 20, 990), -1.4, 5); regel_5(h, 11.6, 40, 906); [pilaster_5(h, a, b, 879, 990, (947.8, 966.4)) for a, b in ((0, 11.6), (40, L))]
    h.vlak((0, 996.6, 8.4, 1015), .9, 1); h.vlak((38.4, 996.6, L, 1015), .9, 1); lijstje_5(h, box(14, 999, 34, 1013.6), 1.5); h.vlak((18, 1002.6, 30, 1010.4), .9, 1); V = box(2.8, 1040.6, 41.4, 1048); lijstje_5(h, V, 1.1, .8); h.vlak(V.buffer(-2.2, join_style=2), .7, 1)
    R = [Polygon([(13.4, 1104), (13.4, 1079), *cirkelboog(24.2, 1079, 10.8, 180, 0, stap=6), (35, 1079), (35, 1104)]), box(25, 1116.4, 38.6, 1194)]; h.vlak((0, 1056, L, 1199), -3, 6, N, R); ruit_5(h, R[0]); ruit_5(h, R[1].bounds); h.vlak((14.3, 1113, 20, 1199), -1.4, 5); boogje_5(h, 24.2, 1079, 13.4, 7, L); regel_5(h, 11.6, 40, 1105.4); [pilaster_5(h, a, b, 1089.8, 1199, (1156.8, 1175.2), 1) for a, b in ((0, 11.6), (40, L))]
    h.vlak((0, 1204, 8.4, 1222), .9, 1); h.vlak((38.4, 1204, L, 1222), .9, 1); lijstje_5(h, box(14, 1205.6, 34, 1220.6), 1.5); bloemknop(h, 24, 1213.1, 5, 8, .1); [bloemblad(h, 24+5*s, 1213.1+4*t, 3.4, 1.8, d, 1.2) for s, t, d in ((1, -1, 50), (1, 1, 130), (-1, 1, 230), (-1, -1, 310))]; knoppen_5(h, (7.4, 23.4, 39), (15.4, 31.2))


def palmen_5(h, x0, x1, n):
    """Een rij palmbladen in een fries."""
    for i in range(n): c = x0+(x1-x0)*(i+.5)/n; [bloemblad(h, c, 867, l, w, a, 1.2, 0, 1) for l, w, a in ((8.6, 1.9, 0), (6.6, 1.6, 30), (6.6, 1.6, -30))]; bol(h, c, 867.2, 1.2, 1, hoog=1, uit=0)


def regel_5(h, x0, x1, y): balk(h, x0, x1, [(-8, y-.4), (-1, y), (-1, y+1.4), (-2, y+2.2), (-2, y+6.8), (-.8, y+7.6), (-.8, y+8.8), (-3, y+9.6), (-8, y+9.6)])


def boogje_5(h, c, Y, r, b, L, x0=0):
    """Een archivolt op stijltjes, met een sluitsteen en driehoeken in de hoeken."""
    h.lijst([(c-r, 1091), *cirkelboog(c, Y, r, 180, 0, stap=5), (c+r, 1091)], [(0, -3), (0, -.8), (.9, -.3), (1.5, -.3), (1.7, -.8), (b-2, -.8), (b-1.7, .1), (b-.4, .2), (b, -.5), (b, -3)], 0, 0, N, 6); h.sluitsteen(c, 1056.8, 1067.4, 7 if r > 15 else 6.4, 4.6, 1.4, N, 4); B = Point(c, Y).buffer(r+b+1.2, quad_segs=20).union(box(c-r-b-1.2, Y, c+r+b+1.2, 1100))
    for V in delen(box(x0+1, 1058.4, x0+L-1, 1088).difference(B).buffer(-.4)):
        if V.area > 12: lijstje_5(h, V, .9, .9, -3+1.4); h.vlak(V.buffer(-1.9), -1.4, 4)


def voor_5(h):
    """De voorzijde van de erker."""
    c = AS_5; [h.vlak(v, 0, 5) for v in ((911, 778, 919.4, 799), (962.6, 778, 971, 799))]; [gedraaid(h, c+9.2*k, -2.6, [(2.6, 778), (2.6, 780.4), (1.5, 781.4), (1.4, 783.4), (2.4, 784.2), (2.4, 785.6), (1.4, 786.4), [(1.8, 787.4), (3.4, 789.4), (4, 791.4), (3, 793.4), (1.5, 795)], (2.4, 795.6), (2.8, 796.6), (2.8, 799)]) for k in range(-2, 3)]
    [console_5(h, c+s*22.4, 3.2) for s in (-1, 1)]; schijf(h, c, 836, [(8, 0), (8, 1.4), (6.8, 1.6), (6.2, .8), (5.4, 1.5), (4.5, 1.3), (4.2, .2)]); bloemknop(h, c, 836, 3.8, 6, .2); V = box(c-17.4, 828, c+17.4, 844); k = Point(c, 836).buffer(8.6, quad_segs=12); [plaatje(h, e, 2, -.1, N) for e in delen(V.difference(V.buffer(-1.3, join_style=2)).difference(k))]; [lijstje_5(h, box(c+s*12-2.8, 830.6, c+s*12+2.8, 841.4), 1, .8) for s in (-1, 1)]
    [lijstje_5(h, V, b, .8) for V, b in ((box(912.8, 852.6, 969.2, 872), 1.2), (box(915.4, 855, 966.6, 869.6), 1.2))]; palmen_5(h, 919.4, 962.6, 8)
    R = [(925.6, 880.6, 956.4, 903), (925.6, 919, 956.4, 985.6)]; h.vlak((911, 878, 971, 991), -3, 6, N, [box(*r) for r in R]); [ruit_5(h, r) for r in R]; regel_5(h, 920.4, 961.6, 906); [pilaster_5(h, a, b, 879, 990, (947.8, 966.4)) for a, b in ((911, 920.4), (961.6, 971))]
    [h.vlak((a, y0, b, y1), .9, 1) for a, b in ((911, 921.4), (960.6, 971)) for y0, y1 in ((996.6, 1015), (1204, 1222))]; lijstje_5(h, box(922.8, 999, 959.2, 1013.8), 1.4); h.vlak((c-7, 1002.8, c+7, 1010), 1.2, 1); [h.vlak(Polygon([(c+s*9.6, 1002.8), *[(c+s*(9.6+4.4*math.sin(math.pi*i/14)), 1006.4-3.6*math.cos(math.pi*i/14)) for i in range(15)]]), 1.2, 1) for s in (-1, 1)]
    V = box(912.6, 1040.6, 969.4, 1048).buffer(-1.4).buffer(1.4); lijstje_5(h, V, 1.1, .8); h.vlak(V.buffer(-2.2, join_style=2), .7, 1); h.tanden(912, 970, 1032.6, 1036.4, 15, 3.6, 2)
    R = [Polygon([(925, 1104), (925, 1088), *cirkelboog(c, 1088, 16, 180, 0, stap=5), (957, 1088), (957, 1104)]), box(926, 1116.4, 956, 1194)]; h.vlak((911, 1056, 971, 1199), -3, 6, N, R); ruit_5(h, R[0]); ruit_5(h, R[1].bounds); boogje_5(h, c, 1088, 21.4, 7.4, 60, 911); regel_5(h, 920.4, 961.6, 1105.4); [pilaster_5(h, a, b, 1089.8, 1199, (1156.8, 1175.2), 1) for a, b in ((911, 920.4), (961.6, 971))]
    V = unary_union([box(925.4, 1207, 956.6, 1219), box(923, 1210, 959, 1216), Point(c, 1207).buffer(2.6), Point(c, 1219).buffer(2.6)]); lijstje_5(h, V, 1.1, 1); h.vlak((c-7, 1210.4, c+7, 1215.8), 1.3, 1); [h.vlak((c+s*12-1.8, 1209.8, c+s*12+1.8, 1216.4), 1, 1) for s in (-1, 1)]
    knoppen_5(h, [c+e for e in (-24.8, -8.3, 8.3, 24.8)], [c+e for e in (-16.5, 0, 16.5)])


def fig_5(g):
    """De renaissance-erker: borstwering, kroonlijst, twee verdiepingen, voetlijst en een geribde schotel op een gebaarde kop."""
    ring_5(g, [(-.6, 771.2), (3.4, 771.6), (3.4, 773.4), (2, 774.6), (1.8, 777), (.2, 779), (-.6, 779)], 0, 5)
    for P in ([(0, 798.4), (.7, 798.8), (.7, 800.6), (.3, 801), (.3, 811)], [(.3, 811), (7.4, 811.4), (7.4, 813), (6.6, 813.6), [(6.6, 813.6), (6, 815.8), (4.2, 817.4)], (4, 818.2), (4, 822.4), (2.8, 823.2), (2.6, 826), (1, 826.6), (0, 827.2)], [(0, 827.2), (0, 845.2), (.5, 845.6), (.5, 850.2), (0, 850.8), (0, 872.6), (1.4, 873), (1.4, 875), (.6, 875.6), (.6, 876.6), (1.2, 877), (1.2, 878.6), (0, 879)], [(0, 989), (4.2, 989.8), (4.2, 991.8), (3, 992.8), (2.6, 994.4), (.8, 995.8), (0, 996.6)], [(0, 996.6), (0, 1014.8), (.4, 1015.2), (.4, 1024.6), (7, 1025.4), (7, 1027.4), (5.6, 1028.4), [(5.6, 1028.4), (5, 1030.4), (3.8, 1031.8)], (2.4, 1032.4), (2.4, 1036.4), (1.4, 1037), (1.4, 1038.8), (0, 1039.4), (0, 1048.2), (1.2, 1048.8), (1.2, 1050.6), (.3, 1051.2), (.3, 1055), (1, 1055.4), (1, 1056.6), (0, 1057)],
              [(0, 1197.8), (3, 1198.6), (3, 1200.6), (2.2, 1201.4), (1.4, 1203), (0, 1204.2)], [(0, 1204.2), (0, 1221.6), (.4, 1222), (.4, 1229.6), (6.4, 1230.4), (6.4, 1231.8), (5.2, 1232.4), [(5.2, 1232.4), (4.6, 1234), (3, 1235.4)], (2, 1236), (2, 1239.4), (.6, 1240.4), (0, 1241), (0, 1251.8), (.9, 1252.2), (.9, 1254), (-2, 1254.8)]): ring_5(g, P)
    spiegel_44(g, AS_5, lambda: op_vlak(g, (879.5, 0), (911, U_5), zijde_5)); geef(g, 0, U_5, voor_5); w = Bouw(); w.X = 9e3; q = Gevel(w, g.H); half = lambda P, n=0, d=0: rondom_as(q, AS_5, 0, -90, lambda: gedraaid(q, AS_5, 0, P, (n, d, 2)))
    half([(56, 1254.4), [(57, 1254.6), (59.4, 1256.4), (59.4, 1259), (56, 1262.4), (48.6, 1266), (40, 1269), (34, 1270.8)], (32.4, 1271.4)], 52, .05); half([(32, 1271), (33, 1271.6), (33, 1273.4), (31, 1273.8)]); half([(30, 1273.4), [(32, 1273.8), (34, 1276), (33.4, 1279), (28, 1282.6), (20, 1285.6), (15, 1288.6), (13.2, 1292.4)], (12.4, 1293)], 20, .09)
    half([(12.6, 1292.6), (14.8, 1293.4), (14.8, 1296), (13.4, 1296.8), (13.4, 1297.6), [(13.4, 1297.6), (14.6, 1299), (14.4, 1301), (13, 1302.4)], (11, 1303), [(11, 1303), (10.4, 1312), (8.6, 1322), (5, 1328)]]); g.b.d.extend({'g': [e], 'm': [1, 0, 0, 0, 0, .54, 0, 0, 0, 0, 1, 0]} for e in w.d); masker_(g, AS_5, 1313.6, 23, 4.6, .34, 0, 'golf')


@blad(B_46, 'Erkers', (22, 6), 1554)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_1b, fig_2a, fig_2b, fig_2c, fig_3a, fig_3b, fig_3c, fig_3d, fig_4a, fig_4b, fig_5): f(g)
