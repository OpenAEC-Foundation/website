"""Gugel, plaat IV.19: details bij de veranda van plaat IV.18. De hoek van de veranda en die van het balkon op grotere maat: stijl, hoofdlijst, dakrand en leuning."""
from i_156_veranda import *

B_157 = '191L'
KANT_A = ([(490, 530), (290, 298)], 47.5, BOVEN_A, vak_a, (336, 328.4, 494, 500.4), (11, 17), (340, 490), RAND_A, gaten_a, 414.6)
KANT_B = ([(503, 545), (292, 300)], 47., BOVEN_B, vak_b, (328, 317.6, 503, 513), (23, 31), (327, 503), RAND_B, gaten_b, 415.6)


def hoeklijn(c): return [0, 1, 0, c, 1, 0, 0, -c, 0, 0, 1, 0]                   # de voorkant gespiegeld om de hoeklijn: de linkerzijde


def zijde(g, c, l, s, soort, los):
    """De hoofdlijst van de hoekstijl c tot het zaagvlak op afstand l: onderregel, bovenregel, tussenstijl, een heel vak en een doorgezaagd vak."""
    ((r0, r1), (t0, t1)), b, P, vak, (ya, yb, yc, yd), (e0, e1), (f0, f1), rand, gaten, cy = soort; x = c+l; h = (s-b-.6)/2
    lat_150(g, r0, r1, c+b/2+.2, x, -22, 22, 4, los, 4, 'r', 1); lat_150(g, t0, t1, c+b/2-.4, x, -23, 23, lig=1); P = [(y, t) for y, t in P if y <= r0-1]+[(r0, 0)]; kantstijl(g, c+s, b, P)
    if vak is vak_a: hout_150(g, vierpas_v(c+s, 414, 8.6), b/2, b/2+1.5, NOTEN)
    cx = c+s*1.5; x0 = cx-h; v = Polygon([(x0+e0, ya), (x0+e1, yb), (cx, yb), (cx, yd), (x0+e1, yd), (x0+e0, yc)]).intersection(box(0, 0, x, 9e3))
    for u in (1, -1):
        w = Bouw(); w.X = 9e3; q = Gevel(w, g.H); vak(q, c+s/2, 2*h, u > 0)
        if x-x0 > 25:
            G = unary_union(gaten(cx, cy)); hout_150(q, v.difference(G) if u > 0 else v, 23, 30); raamlijst(q, (x0, f0, cx+h, f1), rand, 30, HOUT, (3,)); z0, z1 = g.H-f0, g.H-f1; D = [*rand, (rand[-1][0], 0), (0, 0)]
            q.zet(HOUT, 1, round(x0+z0, 2), round(x, 2), [round(a, 2) for i, o in D for a in (-30-o, z0-i)], -1, 0, 1); q.zet(HOUT, 1, round(x0-z1, 2), round(x, 2), [round(a, 2) for i, o in D for a in (-30-o, z1+i)], 1, 0, 1)
        g.b.d += w.d if u > 0 else [{'g': [e], 'm': [1, 0, 0, 0, 0, -1, 0, 0, 0, 0, 1, 0]} for e in w.d]


def strook_157(g, c, x1, d, buiten, binnen, dik, y, mat, k=0.):
    """Een strook dak of vloer om de hoek, van `buiten` voor het hart van de stijlen tot `binnen` erachter, met een kil op de hoeklijn; k is de helling."""
    a, e = buiten, -binnen; o = c-a
    for P in ([(o, a), (x1, a), (x1, e), (c+binnen, e)], [(o, a), (c+binnen, e), (c+binnen, -d), (o, -d)]):
        if not k: g.zet(mat, 2, round(g.H-y-dik, 2), round(g.H-y, 2), [round(v, 2) for x, u in P for v in (x, -u)]); continue
        i = P[1][1] == a; dakvlak(g, [(x, u, y-k*((a-u) if i else (x-o))) for x, u in P], dik, mat)


def fig_1(g):
    """De veranda: stijl, hoofdlijst, boeibord en leuning, naar rechts en naar achteren doorgezaagd."""
    c, x1, d, o = CA, 537., 236., 110.5; stijl_a(g); korbeel_a(g); m = hoeklijn(c); zet_neer(g, g.H, [m], korbeel_a)
    zijde(g, c, x1-c, 201., KANT_A, [(318, 437), (513, 900)]); zet_neer(g, g.H, [m], lambda q: zijde(q, c, d, 201., KANT_A, [(318, 437), (513, 900)]))
    leuning_a(g, c+24.2, x1, 329, 6); zet_neer(g, g.H, [m], lambda q: leuning_a(q, c+24.2, c+d, 329, 5))
    boeibord(g, c-o, c-o+33.7*11, o, [c-o+.05, 378.5]); zet_neer(g, g.H, [m], lambda q: boeibord(q, c-o+10.2, c-o+10.2+33.6*10, o, [c-o+10.3, 378.5]))
    lijst_v(g, [(x1, o), (c-o, o), (c-o, -d)], KROON_A, zak=.6); strook_157(g, c, x1, d, o-10.4, 70, 2, 238, LOOD, 1/12); strook_157(g, c, x1, d, o-10.4, 70, 7, 240.4, HOUT, 1/12)
    keper = lambda q, x: keper_(q, x, [(-u, y) for u, y in ((99.8, 250), (99.8, 268), (92, 273), (84, 279), (74, 284), (66, 279), (60, 276), (54, 280), (46, 289.6), (-70, 289.6), (-70, 236.4))], 36)
    for x in (c, c+201): keper(g, x)
    zet_neer(g, g.H, [m], lambda q: keper(q, c+201))


def fig_2(g):
    """Het balkon: stijl, hoofdlijst, zoom en borstwering op de plint, naar rechts en naar achteren doorgezaagd."""
    c, x1, d, o = CB, 966., 262., 78.5; stijl_b(g); korbeel_b(g); m = hoeklijn(c); zet_neer(g, g.H, [m], korbeel_b)
    zijde(g, c, x1-c, 226., KANT_B, [(955, 1200)]); zet_neer(g, g.H, [m], lambda q: zijde(q, c, d, 226., KANT_B, [(955, 1200)]))
    leuning_b(g, 716, x1, 6, 41.66, 3.8); zet_neer(g, g.H, [m], lambda q: leuning_b(q, 716, c+d, 6, 39, 3.8))
    zoom_b(g, c-o, c-o+49.5*7, o); zet_neer(g, g.H, [m], lambda q: zoom_b(q, c-o+10.2, c-o+10.2+49.5*6, o)); lijst_v(g, [(x1, o), (c-o, o), (c-o, -d)], KROON_B, zak=.4)
    strook_157(g, c, x1, d, o-10.4, 70, 2, 214, LOOD); strook_157(g, c, x1, d, o-10.4, 70, 7, 216.4, HOUT)
    keper = lambda q, x: keper_(q, x, [(-u, y) for u, y in ((67.8, 223.8), (67.8, 262), (60, 266), (54, 272), (46, 276), (38, 272), (32, 272), (26, 291.6), (-70, 291.6), (-70, 223.8))], 34)
    for x in (c, c+226): keper(g, x)
    zet_neer(g, g.H, [m], lambda q: keper(q, c+226))
    lijst_v(g, [(x1, 0), (c, 0), (c, -d)], [*PLINT_B[1:9], (54.4, 1463), (55.6, 1465), (55, 1468), (52, 1470)], zak=-30); strook_157(g, c, x1, d, 81.5, 70, 4.4, 1390.3, HOUT)
    klos = lambda q, x: hout_150(q, box(x-12, 1441, x+12, 1462.6), 44, 54.4)
    for i in range(6): klos(g, 673+50.6*i) if 673+50.6*i < x1-12 else None
    zet_neer(g, g.H, [m], lambda q: [klos(q, 673+50.6*i) for i in range(1, 6)])


@blad(B_157, 'Details van de veranda', (-30, 8), 1570)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2): f(g)
