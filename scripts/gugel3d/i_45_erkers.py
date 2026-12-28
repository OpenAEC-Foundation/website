"""Plaat V.10, erkers en balkons: twee gotische erkers met hun doorsnede en plattegrond, een veelhoekige
erker met koepel op een gebouwhoek, kraagstukken en balkons op consoles."""
from i_44_ijzeren_hekken import *

B_45 = '078L'
WAND = [(0, 0), (0, 1.4), (1, 2.2), (2.6, 2.2), (3.4, 1.2), (3.4, 0)]


def vl(*P):
    """Een omtrek uit losse punten en vloeiende stukken (lijsten)."""
    return [q for p in P for q in (vloei(p, 4) if isinstance(p, list) else [p])]


def loodnet(g, v, u, steek=8., recht=0, b=.8, om=None):
    """Glas in lood: een ruit met een net van schuine of rechte loodlijnen."""
    V = v if hasattr(v, 'bounds') else box(*v); x0, y0, x1, y1 = V.bounds; m = om or ((x0+x1)/2, (y0+y1)/2); n = max(1, round((x1-x0)/steek)); L = rooster_(x0, x1, y0, y1, [x0+(x1-x0)*i/n for i in range(1, n)], [y0+recht*i for i in range(1, int((y1-y0)/recht)+1)]) if recht else draden((x0, y0, x1, y1), steek, *m)
    net = unary_union([l.buffer(b/2, cap_style=2) for l in L]).intersection(V.buffer(-.1)); [glad(g, lambda e=e: [plaatje(g, q, 1.6, u+.8, LOOD) for q in stukken_(e)]) for e in delen(net) if e.area > .5]; [plaatje(g, p, 1.2, u-.2, GLAS) for p in delen(V)]


def lint_45(g, L, k=1, c=0):
    """Een banderol uit losse stukken: (punten, voorvlak); met k = -1 gespiegeld om c."""
    for V, u in L: e = Polygon(vloei([*V, V[0]], 3)[:-1]).buffer(0); e = e if k > 0 else schaal(e, -1, 1, origin=(c, 0)); [(g.vlak(w, u, -78), g.vlak(w.buffer(-1), u+.7, -78)) for w in delen(e)]


def rondgang(g, weg, P, mat=N, dik=None):
    """Leden om een veelhoekige plattegrond: weg = [(x, diepte), ...] van rechts achter via voor naar links achter, P = [(uitsprong, y), ...]
    van boven naar beneden. Met `dik` is het een holle ring van die dikte, anders is de kern gevuld."""
    q = omtreklijn(P)[::-1]; i = min(0, min(v for v, _ in q))-3 if dik is None else -dik; d = [(v, g.H-y) for v, y in q]+[(i, g.H-q[-1][1]), (i, g.H-q[0][1])]; d = [e for j, e in enumerate(d) if e != d[j-1]]
    g.zet(mat, 5, [round(v, 2) for p in weg for v in p], 0, [round(v, 2) for e in d for v in e]); t = weg[0][1]
    if dik is None: [plan(g, k, q[0][1], q[-1][1], mat) for k in delen(Polygon([(weg[0][0], t+400), *weg, (weg[-1][0], t+400)]).buffer(i+.5, join_style=2).intersection(box(-9e3, -9e3, 9e3, t))) if k.area > 1]


def op_vlak(g, p, q, doe):
    """Teken `doe(h, lengte)` op het gevelvlak van p naar q, twee punten (x, uit) van links naar rechts gezien van buiten."""
    L = math.dist(p, q); a, b = (q[0]-p[0])/L, -(q[1]-p[1])/L; w = Bouw(); w.X = 9e3; doe(Gevel(w, g.H), L); g.b.d.extend({'g': [e], 'm': [round(v, 5) for v in (a, -b, 0, p[0], b, a, 0, -p[1], 0, 0, 1, 0)]} for e in w.d)


def voorhelft(g, c, P, mat=N, u=0):
    """De voorste helft van een gedraaid lichaam tegen de muur."""
    rondom_as(g, c, u, -90, lambda: gedraaid(g, c, u, P, (0, 0, 2), 0, mat))


def lat(g, weg, b=3.4, h=2.4, uit=0, mat=N, dicht=0):
    """Een halfronde lat langs een lijn."""
    n = 8; g.lijst(weg, [(-b/2, -1), *[(-b/2*math.cos(math.pi*i/n), h*math.sin(math.pi*i/n)) for i in range(n+1)], (b/2, -1)], uit, dicht, mat, 3)


def rijen_45(g, c, V, b, mat=LEI, rond_=1, vast=0):
    """Rijen pannen of leien op een schuin dakvlak; V = [(halve breedte, uit, y), ...] van boven naar beneden, om en om verschoven. Rond (1) of spits (2) van onderen; de onderste `vast` rijen zijn recht."""
    for i, ((ha, ua, ya), (hb, ub, yb)) in enumerate(zip(V, V[1:])):
        P = [(c-hb, ub, yb), (c+hb, ub, yb), (c+ha, ua, ya), (c-ha, ua, ya)]

        def doe(q, f):
            W = [f(p) for p in P]; v = Polygon(W).buffer(0); x0, y0, x1, y1 = v.bounds; m = (W[0][0]+W[1][0])/2; q.vlak(v, 0, 3, mat); o = 1.4 if rond_ < 2 or i >= len(V)-1-vast else 3; ruim = v.buffer(o, join_style=2).intersection(box(x0, y0, x1, y1+o)); r = min(b*.3, 4) if rond_ and i < len(V)-1-vast else .1; z = y1+o-.2
            def rij():
                for k in range(-int((x1-x0)/b)-2, int((x1-x0)/b)+3):
                    X = m+(k+(.5 if i % 2 else 0))*b; t = Polygon([(X+.35, y0), (X+b-.35, y0), (X+b-.35, y1-1.6), (X+b/2, z), (X+.35, y1-1.6)]) if o > 2 else Polygon([(X+.35, y0), (X+b-.35, y0), (X+b-.35, z-r), (X+b-.35-r*.3, z-r*.3), (X+b-.35-r, z), (X+.35+r, z), (X+.35+r*.3, z-r*.3), (X+.35, z-r)])
                    for d in delen(t.intersection(ruim)): d.area > 1 and q.vlak(d, 1.5, 0, mat)
            q.samen(rij)
        opvlak(g, P, doe)


def maaswerk_45(g, veld, gaten, u, dik=5, rib=1.5, mat=N, lijnen=()):
    """Gotisch maaswerk: een plaat met openingen, ribben om elke opening en ribben langs de gegeven lijnen."""
    gat = unary_union(gaten); gat = unary_union([Polygon(p.exterior) for p in delen(gat)]); glad(g, lambda: [plaatje(g, q, dik, u, mat) for p in delen(veld.difference(gat)) for q in stukken_(p)]); r = unary_union([p.buffer(rib) for p in delen(gat)]+[LineString(w).buffer(rib*.8, cap_style=2) for w in lijnen]).difference(gat).intersection(veld)
    glad(g, lambda: [plaatje(g, q, 2, u+dik/2+.4, mat) for p in delen(r) if p.area > .5 for q in stukken_(p)])


def puntboog(x0, x1, onder, geb, top):
    """De lijn van een spitsboog, zonder de onderkant."""
    from shapely.ops import linemerge
    e = LineString(list(spits(x0, x1, onder, geb, top).exterior.coords)).difference(box(x0-9, onder-.3, x1+9, onder+9)); e = linemerge(e) if hasattr(e, 'geoms') else e; return list(e.coords)


def klaver_45(c, y, r, zij, yz, rz, onder):
    """Een driepas: een bovenlob om (c, y) en twee zijlobben, open tot `onder`."""
    p = unary_union([Point(c, y).buffer(r, quad_segs=14), *[Point(c+s*zij, yz).buffer(rz, quad_segs=14) for s in (1, -1)], box(c-zij-rz+.02, yz, c+zij+rz-.02, onder), Polygon([(c-r*.6, y+r*.7), (c+r*.6, y+r*.7), (c+zij*.7, yz+rz*.5), (c-zij*.7, yz+rz*.5)])]).buffer(-.05); return Polygon(p.exterior) if hasattr(p, 'exterior') else p


def raampje_45(g, v, u, b=3.4, glas=GLAS, mat=N, roede=None, lood=0):
    """Een raam met een geprofileerd kozijn op diepte u."""
    x0, y0, x1, y1 = v; q = box(*v); glad(g, lambda: g.vlak(q.difference(q.buffer(-b, join_style=2)), u, 4-u, mat)); rand_(g, v, [(0, 0), (.4, 1.2), (1.4, 1.2), (2, .4), (b-.2, 0)], u, 1, mat, 1); w = q.buffer(-b+.3, join_style=2)
    loodnet(g, w, u-2.6, lood) if lood else g.vlak(w, u-2.6, 6-u, glas)
    if roede: g.vlak((x0+b, roede[0], x1-b, roede[1]), u-.6, 5-u, mat)


def tweezijdig(g, u, doe):
    """Teken iets en hetzelfde nog eens gespiegeld in de diepte om u."""
    i = len(g.b.d); doe(); g.b.d.extend({'g': [w], 'm': [1, 0, 0, 0, 0, -1, 0, -2*u, 0, 0, 1, 0]} for w in json.loads(json.dumps(g.b.d[i:])))


C_1 = 265.7
BOOG_1 = lambda c, r, x: [p for p in cirkelboog(c, 377.8, r, 135, 45, stap=3) if abs(p[0]-c) <= x+.01]


def opening_1(c, r, x, onder):
    y = 377.8-math.sqrt(r*r-x*x); return [(c-x, onder), (c-x, y), *[p for p in BOOG_1(c, r, x-.6)], (c+x, y), (c+x, onder)]


def venster_1(g, c, soort, lood=8.):
    """Een tweelicht onder een gedrukte boog, met maaswerk, een kalf en twee ramen."""
    x = 68.4; w = opening_1(c, 94.3, x, 463); g.lijst(w[::-1], [(0, 0), (1.6, -.4), (3.6, -1.6), (4.4, -4), (6.4, -7.6), (9.6, -9), (9.8, -7.4), (11, -6), (12.4, -6), (13.4, -7.4), (13.6, -10), (15, -13), (15, -18)], 80, 0, N, -58)
    v = Polygon(opening_1(c, 79.6, x-14.6, 470)); hoofd = v.intersection(box(0, 0, 999, 362)); pas = v.buffer(-1.6); ruiten = []
    for s in (1, -1):
        m = c+s*27; f = lambda P: [(m+s*p, y) for p, y in P]
        if soort:
            ogief = vloei([(26, 346), (22, 337), (15, 330), (6, 324), (1.6, 318.6), (.4, 312)], 4); L = [f(ogief), f([(-a, b) for a, b in ogief]), f([(0, 301), (0, 313)]), f(vloei([(-26, 320), (-19.4, 312), (-10, 305.4), (0, 302)], 4))]
            G = [Polygon(f([(-1.6, 304), *vloei([(-1.6, 304), (-10, 307), (-18, 313), (-24.6, 321)], 4), (-24.6, 338), *vloei([(-24.6, 338), (-20, 331), (-12, 325), (-4, 319.4), (-1.8, 312)], 4)])), Polygon(f([(1.6, 303.6), (13, 306), (24, 314), (24.6, 338), *vloei([(24.6, 338), (20, 331), (12, 325), (4, 319.4), (1.8, 312)], 4)])).intersection(pas), klaver_45(m, 332, 7.4, 14.6, 349, 9, 361)]
        else:
            L = [f(vloei([(-26, 319), (-15, 310), (0, 303)], 4)), f(vloei([(26, 319), (15, 310), (0, 303)], 4))]; onder = Polygon(f([(-23.4, 361), *vloei([(-23.4, 346), (-22, 340), (-17, 335.6), (-9, 333.6)], 4), (9, 333.6), *vloei([(9, 333.6), (17, 335.6), (22, 340), (23.4, 346)], 4), (23.4, 361)]))
            G = [unary_union([Point(m, 314.4).buffer(7.8, quad_segs=12), *[Point(m+q*15.6, 326).buffer(8, quad_segs=12) for q in (1, -1)], Polygon(f([(-9, 326), (-4, 319), (4, 319), (9, 326), (9, 334), (-9, 334)])), onder.buffer(.02)]).intersection(pas), *[Polygon(f([(q*11, 311.4), (q*20, 317), (q*11, 318)])).buffer(-.3).intersection(pas) for q in (1, -1)]]
        G.append(Polygon(f([(-25.4, 303), (-25.4, 315), *vloei([(-25.4, 315), (-20, 309.6), (-9, 304)], 3)])).intersection(pas)); G = [p for q in G for p in delen(q) if p.area > 2]; ruiten += G; maaswerk_45(g, hoofd.intersection(box(m-27, 0, m+27, 999)), G, 66, 6, 1.3, N, L); raampje_45(g, (m-23.6, 370, m+23.6, 451), 64, 3.6, lood=lood)
    V = v.intersection(box(0, 361, 999, 473)); glad(g, lambda: g.vlak(box(*V.bounds).difference(unary_union([box(c+s*27-23.4, 370.2, c+s*27+23.4, 450.8) for s in (1, -1)])), 62, -56))
    loodnet(g, unary_union([p.buffer(.4) for p in ruiten]), 60, lood) if lood else g.vlak(hoofd.buffer(-.4), 60, -56, GLAS); plan(g, [(c+a, -b) for a, b in ((-3.6, 58), (-3.6, 64), (-2.6, 66), (-2.6, 68), (-1.6, 69), (-1.6, 72), (0, 73.6), (1.6, 72), (1.6, 69), (2.6, 68), (2.6, 66), (3.6, 64), (3.6, 58))], 300, 462)
    balk(g, c-54.4, c+54.4, [(56, 360), (66, 360), (73, 364.4), (73, 366.4), (70, 367.4), (66, 371), (56, 371)]); balk(g, c-68.4, c+68.4, [(56, 451), (66, 451), (67.4, 452), (67.4, 454), (80, 470.6), (80, 474.6), (56, 474.6)])


def dier_1(g, x, y, u):
    """Een waterspuwer in de vorm van een gedrongen beest dat met open bek schuin uit de hoek hangt."""
    P = lambda V: [(x+a, y+b) for a, b in V]
    def helft_():
        steel(g, vloei(P([(8, -4), (0, -8), (-9, -6), (-17, 1), (-22, 6)]), 6), 10.4, 7.4, u, 1); steel(g, P([(2, 0), (-8, 1), (-16, 6)]), 9, 7, u, 1)
        bol(g, x-25, y+5.4, 8.6, 7.6, None, -24, 7.4, u); bol(g, x-32.4, y+10, 7.6, 4.4, None, -34, 4.6, u); bol(g, x-29.4, y+16.4, 6.6, 2.4, None, -16, 4.4, u); bol(g, x-38.4, y+12, 1.7, 1.5, None, 0, 2.4, u); bol(g, x-29, y+4, 1.8, 1.5, None, 0, 1.6, u+6.4)
        bloemblad(g, x-23, y-.6, 10, 6, -24, 3, u+4, .8); [bloemblad(g, x-14+4*i, y-3-1.4*i, 11, 6, 118-8*i, 2.6, u+6.8, .7) for i in range(4)]
        for a, b, t in ((-9, 6, 22), (4, 6, 23)): steel(g, P([(a, b), (a-1.6, b+8), (a-1, t-2)]), 4.4, 3, u+4.6, 1); bol(g, x+a-2.6, y+t-1, 4, 2.4, None, 0, 3, u+4.6); [bol(g, x+a-5.4, y+t-.6, 1.5, 1.5, None, 0, 1.6, u+4.6+q) for q in (0, 2.4)]
    tweezijdig(g, u, helft_)


def flank_1(h):
    """De zijkant van de erker: x loopt van de muur naar voren."""
    W = Polygon([(0, 142), (34, 142), (34, 198), (76, 198), (76, 525), (0, 525)]); T = [box(4.6, 145, 28, 252), box(33, 202, 57.6, 252), box(60.4, 202, 69, 300)]; V = box(5, 262, 57, 461)
    glad(h, lambda: h.vlak(W, 0, 16, N, [*T, V])); [h.vlak(t, -5, 16) for t in T]
    for x0, x1, y0, y1 in ((4.6, 28, 145, 252), (33, 57.6, 202, 252)): m = (x0+x1)/2; w = x1-x0; maaswerk_45(h, box(x0, y0, x1, y1), [klaver_45(m, y0+6.6, 3.8, w*.24, y0+14.6, w*.17, y1-2)], -3, 4, 1)
    rand_(h, T[2], [(0, 0), (2.4, -4.6)], 0, 1, N, 6); h.lijst([(0, 142), (34, 142), (34, 198), (69, 198)], [(-.6, 0), (0, 1.4), (1.6, 2.6), (3, 2.6), (4, 5.4), (6.6, 6), (9.4, 1), (9.4, -12)], 0, 0, N, 16)
    k = [klaver_45(31, 276, 9.4, 13, 289, 8.4, 301), *[Polygon([(31+s*a, y) for a, y in ((24.6, 264), (9, 264), (17, 271), (24.6, 281))]) for s in (1, -1)]]; maaswerk_45(h, box(5, 262, 57, 303), k, -6, 5, 1.6, N, [puntboog(6, 56, 303, 292, 262.6)]); h.vlak((5, 262, 57, 303), -11, 16, GLAS)
    balk(h, 5, 57, [(-13, 300), (-5, 300), (-1.4, 303.6), (-1.4, 309), (-5, 312), (-13, 312)]); balk(h, 5, 57, [(-13, 360), (-5, 360), (-1.4, 363.6), (-1.4, 367), (-5, 371), (-13, 371)]); raampje_45(h, (5, 312, 57, 360), -6, 3.6, lood=8.6); raampje_45(h, (5, 371, 57, 454), -6, 3.6, lood=8.6); balk(h, 5, 57, [(-15, 453), (-6, 454), (0, 461.6), (-15, 461.6)])


def zijde_1(g):
    """De linker helft van de erker zonder venster: hoektoren, zijgevel, console en waterspuwer."""
    F = 86.4
    rondgang(g, [(129.4, -70), (129.4, -86.4), (118, -86.4), (107.6, -76.4), (107.6, -70)], [(0, 294), (0, 519), (-5.6, 525)]); g.vlak((117.6, 250.6, 129.4, 294), F, -70); g.vlak((107.6, 250.6, 118, 294), 76.4, -70)
    g.vlak((106.4, 142, 124.8, 250.6), F, -80, N, [(109.4, 145, 122.4, 248)]); g.vlak((106.4, 142, 124.8, 250.6), 83, -68); rand_(g, (109.4, 145, 122.4, 248), [(0, 0), (1, -.6), (2, -3)], F, 1, N, -80)
    omtrek(g, 106.4, 124.8, -86.4, -68, [(4.7, 128), (4.7, 130), (3.6, 131), (4.6, 132), (4.6, 133.6), [(3, 135), (1.6, 137), (1.2, 139)], (3, 139.6), (3.4, 141), (2.4, 142.4), (0, 143)]); omtrek(g, 101.7, 129.5, -91.1, -63.3, [(0, 115), (0, 128)])
    for a, b, li, re in ((101.7, 112, 1, 0), (118.6, 129.5, 0, 1)):
        for d0, d1 in ((-91.1, -81), (-73.6, -63.3)): omtrek(g, a, b, d0, d1, [(-1.6, 95), (.6, 95.4), (6, 100.6), (6, 102.4), (4, 103.4), (0, 104), (0, 115)], li, re)
    [plaatje(g, Polygon([(a, 112.6), (b, 108.6), (b, 116.6)]), 6, 77.2, N) for a, b in ((97, 101.9), (134, 129.3))]; plaatje(g, Polygon([(101.4, 192), (106.6, 187), (106.6, 194.6), (103, 194.4)]), 6, 77.2, N)
    rondom_as(g, 112, 79, 45, lambda: dier_1(g, 110, 268, 79)); op_vlak(g, (108.6, 0), (108.6, F), lambda h, L: flank_1(h)); rondgang(g, [(150, 0), (150, -70), (144.4, -79), (120, -79), (113, -71), (113, 0)], [(0, 525), (0, 558), (-6, 564.6)]); console_1(g, 119.8, 144.4); g.vlak((124.8, 485, 144.5, 526), 80, 0)


def console_1(g, x0, x1):
    """Een kraagsteen met een geprofileerde kop en een schuin veld met een staafmotief."""
    m = (x0+x1)/2; balk(g, x0, x1, vl((0, 564), (74.4, 564), (74.4, 571), [(74.4, 571), (71, 576), (67.4, 578.4), (64.4, 576.6)], [(62.6, 576.6), (61.4, 580), (57.6, 582), (53, 581.4)], (51, 580.4), [(50, 582), (47, 584.6), (43, 584)], (39, 585), (10, 613), (10, 625), (5, 628), (4, 632), (0, 633))); P = [(x0+1, 11, 613.6), (x1-1, 11, 613.6), (x1-1, 38.4, 586.2), (x0+1, 38.4, 586.2)]

    def doe(q, f):
        a, b = f(P[0]), f(P[2]); v = (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])); h = v[3]-v[1]; M = (v[0]+v[2])/2; y = lambda t: v[1]+h*t; w = (v[0]+1.6, y(.03), v[2]-1.6, y(.96)); q.vlak(v, 4.4, 1, N, [w]); rand_(q, w, [(0, 0), (1, -3)], 4.4, 1, N, 1)
        q.vlak((M-2.2, y(.1), M+2.2, y(.9)), 4, 1); stomp(q, (M-6.6, y(.03), M+6.6, y(.24)), .4, 5, 3); stomp(q, (M-8, y(.58), M+8, y(.96)), .4, 5.6, 4); [q.vlak((M+s*7.4-1.6, y(.28+.065*i), M+s*7.4+1.6, y(.28+.065*i+.045)), 2.4, 1) for s in (1, -1) for i in range(4)]
    opvlak(g, P, doe)


def fig_1(g):
    c = C_1; k = 2*c; x0, x1 = 124.8, k-124.8; i = len(g.b.d); zijde_1(g); links_ = json.loads(json.dumps(g.b.d[i:])); g.b.d.extend({'g': [w], 'm': [-1, 0, 0, k, 0, 1, 0, 0, 0, 0, 1, 0]} for w in links_)
    for m, s in ((196.5, 0), (k-196.5, 1)): venster_1(g, m, s); [lat(g, vloei([(m+q*a, y) for a, y in ((67, 311), (57.4, 301.6), (46.4, 294.4), (33.4, 288.6), (20.4, 284.8), (10.4, 282), (5, 276.4), (2.6, 268))][::q], 4), 5, 3.4, 80) for q in (1, -1)]
    # de borstwering met kantelen en nissen
    gap = [(145, 177), (214.4, 245.8)]; gap += [(k-b, k-a) for a, b in gap]; W = box(x0, 202, x1, 260).difference(unary_union([box(a, 100, b, 241.6).difference(box(a+7.4, 224.6, b-7, 300)) for a, b in gap])); nis = [Polygon(spits(m-13.4, m+13.4, 254.4, 226, 208)) for m in (196.4, c, k-196.4)]; glad(g, lambda: g.vlak(W, 80, -67, N, nis)); [g.vlak(n, 75, -66) for n in nis]; [rand_(g, n, [(0, 0), (1, -.4), (2, -2.4), (2.8, -2.4), (3.6, -5)], 80, 1, N, -70) for n in nis]
    for a, b in gap: balk(g, a+7.4, b-7, [(67, 224.7), (75.6, 218.6), (81.4, 223), (81.4, 224.7)]); [balk(g, p, q, [(67, 246), (67, 238), (75, 235.6), (80, 241.7)]) for p, q in ((a-.2, a+7.6), (b-7.2, b+.2))]
    for a, b in ((x0, 145), (177, 214.4), (245.8, k-245.8), (k-214.4, k-177), (k-145, x1)): balk(g, a, b, [(67, 202.1), (67, 197), (81, 187), (86.4, 192.6), (86.4, 195), (84, 196), (82, 199), (80, 202.1)])
    # het dak met leien, de goot, de waterlijst en het muurvlak boven de vensters
    dakvlak(g, [(x0, 52, 246), (x1, 52, 246), (x1, 0, 142), (x0, 0, 142)], 2.4, LEI, (13, 8.4, 'recht')); balk(g, x0, x1, [(50, 244), (54, 252), (60, 255), (66, 250), (67, 243), (67, 258), (48, 258)], LOOD); balk(g, x0, x1, [(0, 257.6), (67, 257.6), (67, 261), (0, 261)], HOUT)
    balk(g, 127, k-127, [(66, 259.6), (80, 259.6), (86.4, 264.4), (86.4, 266), (83.4, 266.6), (81.4, 268), (80, 269.4), (66, 269.4)]); gat = [Polygon(opening_1(m, 94.3, 68.4, 474.6)) for m in (196.5, k-196.5)]; muur = box(x0, 260, x1, 474.6).difference(unary_union(gat)); glad(g, lambda: g.vlak(muur, 80, -60))
    balk(g, 129.4, k-129.4, [(60, 474.6), (80, 474.6), (86.4, 478.6), (86.4, 480), (83, 481.4), (81.4, 484), (80, 485), (60, 485)])
    # de ezelsrug loopt door in een pinakel met bladen
    for m in (196.5, k-196.5): plan(g, [(m-3.6, -78), (m-3.6, -83), (m, -88), (m+3.6, -83), (m+3.6, -78)], 236, 282); gedraaid(g, m, 79, [(.3, 219), (2.4, 225), (3.2, 229), (2.6, 231.4), (4.6, 233), (4.4, 235), (3.4, 236.6)]); [(bloemblad(g, m+s*1.4, 232.6, 9.6, 7.4, s*86, 4, 78.4, .6), bloemblad(g, m+s*1.4, 233, 7.4, 4.6, s*52, 3, 80.4, .7)) for s in (1, -1)]; bloemblad(g, m, 236, 7, 5, 0, 3.4, 82, .6); [steel(g, vloei([(m+s*13, 281), (m+s*7, 278.4), (m+s*4, 272), (m+s*3.4, 263)], 4), 2, 1.6, 80.6) for s in (1, -1)]
    plan(g, [(c-6.2, -62), (c-6.2, -79), (c, -88), (c+6.2, -79), (c+6.2, -62)], 236, 478.6); viervlak(g, ((c-6.2, -76, g.H-236), (c+6.2, -76, g.H-236), (c, -88, g.H-236), (c, -76, g.H-224.6)))
    # het fries, de korfbogen op consoles, de banderollen en het schild
    boog = lambda m, r, d: [(m-r, 570), *[p for p in cirkelboog(m, 524.4+d+(54.6**2+12.4**2)/24.8, (54.6**2+12.4**2)/24.8, 120, 60, stap=2) if abs(p[0]-m) <= r], (m+r, 570)]; m = 199
    onder = lambda r, d: box(144.4, 485, k-144.4, 558).difference(unary_union([Polygon(boog(e, r, d)) for e in (m, k-m)])); glad(g, lambda: g.vlak(onder(54.6, 0), 80, -74.6)); glad(g, lambda: g.vlak(onder(49, 5), 74.7, 0))
    for e in (m, k-m): g.lijst(boog(e, 54.6, 0)[1:-1][::-1], [(0, 0), (5, -5.2), (5, -9)], 80, 2, N, -60); [voeglijn(g, (e+a, 514.6), (e+b, y), 80, .8) for a, b, y in ((-41.6, -36.6, 529.6), (-21, -19, 526), (21, 19, 526), (41.6, 36.6, 529.6))]
    voeglijn(g, (144.4, 514.4), (k-144.4, 514.4), 80, .8); [voeglijn(g, (e, 485), (e, 514.4), 80, .8) for e in (177.6, 210, k-210, k-177.6)]
    rondgang(g, [(c+17.4, 0), (c+17.4, -72), (c+11.8, -79), (c-11.8, -79), (c-17.4, -72), (c-17.4, 0)], [(0, 526), (0, 558), (-5.2, 564.6)]); console_1(g, c-12.2, c+12.2)
    lint_45(g, [([(140, 501), (152, 505.6), (157, 502.6), (155, 508), (147, 512), (141, 512)], 81.6), ([(145, 510), (158, 508), (168, 510), (166, 514), (150, 514.4)], 81.6), ([(161.6, 505), (170, 503.6), (169, 509), (165, 513.4), (158, 513.8), (159, 509)], 81.6), ([(225.4, 504.6), (240, 507), (246, 494), (247.6, 494), (243, 512), (229, 512.6)], 81.6), ([(133.6, 488), (136, 485.4), (156, 497), (157, 503), (152, 506), (143, 501)], 85.4), ([(166.4, 489), (178, 489.4), (191, 492), (206, 496.4), (218, 499.6), (228, 500), (226, 512.6), (213, 512.8), (198, 510), (182, 505.4), (170, 503.6), (161.6, 505)], 85.4), ([(231.6, 488.4), (245.6, 492.6), (240, 507), (225.4, 504.6)], 88)])
    lint_45(g, [([(289, 506), (303, 504), (304, 508), (300, 513), (292, 512)], 81.6), ([(356, 512), (359, 505), (371, 508), (384, 512), (380, 514)], 81.6), ([(383, 508), (393, 504), (392, 512), (386, 514)], 81.6), ([(293, 489), (308, 487), (326, 488), (345, 492), (362, 497), (358, 506), (354, 512), (340, 511), (324, 507.4), (308, 504), (296, 504.4), (289, 506)], 85.4), ([(364, 494), (374, 494.6), (387, 499), (383, 512), (372, 509), (358, 506)], 88), ([(386, 491), (391, 489.6), (395, 491), (393, 506), (383, 508)], 91)])
    S = [(0, 485.6), (6, 490), (13, 496), (17, 502.6), (16, 509), (11, 513), (7.6, 515.6), (6.6, 520), (0, 523.4)]; S = Polygon(vloei([(c+x, y) for x, y in S]+[(c-x, y) for x, y in S[1:-1][::-1]]+[(c, 485.6)], 4)[:-1]).buffer(0); g.vlak(S, 84, -78); K = Klei((c-18, 484, c+18, 525), .6); K.vorm(S.buffer(-1), 3.4, 9, .4, 0); K.klaar(g, 84, N, .4, None, 4); rand_(g, S.buffer(-.4), [(0, 0), (0, 1.6), (1, 2.4), (2, 1.6), (2.2, 0)], 84, 1, N, 2)
    # figuur 1b: dezelfde erker van opzij, met het voorvlak op kant
    j = len(g.b.d); g.vlak((124.8, 203, 150, 485), 80, -60); links_ += g.b.d[j:]; del g.b.d[j:]; g.b.d.extend({'g': [w], 'm': [0, -1, 0, 469.6, 1, 0, 0, -112, 0, 0, 1, 0]} for w in json.loads(json.dumps(links_)))


def fig_1c(g):
    """De plattegrond op vensterhoogte (de helft) en de doorsnede over de borstwering."""
    D = lambda P: plaatje(g, Polygon(P).buffer(0), 12, 6, N); c = C_1
    D([(109.6, 648), (129, 648), (129, 653), (126, 653), (126, 656.6), (115, 656.6), (114, 654), (109.6, 653.4)]); D([(109.6, 703), (113.6, 702.4), (116, 700), (126, 700), (126, 703), (129, 703), (129, 709), (145, 709), (147.6, 712), (147.6, 717), (145, 720.6), (141.6, 721), (142.4, 724), (139.4, 726), (136, 724.4), (136, 728.4), (130.4, 734), (119.4, 734), (109.6, 725)])
    D([(194, 710), (200, 710), (202, 713), (202, 717), (199.6, 721), (195.6, 721), (193, 717), (193, 713)]); D([(251, 709), (c, 709), (c, 734), (259.6, 728.6), (259.6, 723), (256, 726), (252.6, 723.4), (252.6, 720.6), (250, 720.6), (248, 717), (248.6, 712)]); D([(176, 709.4), (181, 709.4), (183, 713), (183, 717), (180, 720.4), (176.4, 720.6), (178, 723.6), (175, 726), (171, 723), (169, 728.4), (166, 729), (166, 733), (163, 734), (160.6, 729), (157.6, 728.6), (163, 724), (168, 721), (172, 714)])
    for v, u in (((129, 709.4, c, 712), 2), ((145, 712, 251, 721), .4), ((136, 721, 260, 729), 3), ((130.4, 729, c, 734), 4.6), ((109.6, 653, 129, 703), 1.4), ((114.6, 653, 125.6, 703), 3), ((96, 647.2, c, 648.4), 3)): g.vlak(v, u, 2)
    g.vlak([(187, 729), (207.4, 729), (197.2, 740)], 7, 2); lat(g, [(197.2, 730), (197.2, 739)], 1.4, 1, 7)
    # 1d: muur, borstwering met kanteel, lijst, goot en spant
    D([(351, 701.8), (370.6, 701.8), (370.6, 734), (351, 734)]); D([(357, 677), (365.6, 669.6), (370.6, 674.6), (370.6, 691), (376.4, 697.4), (376.4, 700.4), (373.6, 699), (371.4, 701.8), (357, 701.8)]); plaatje(g, Polygon([(357, 661.6), (365.6, 654), (376.4, 665), (376.4, 666), (370.6, 666), (370.6, 692), (357, 692)]), 8, -4, N)
    plaatje(g, Polygon([(357, 632), (371, 622.4), (376.4, 628), (374, 630.6), (373.6, 633), (374.4, 636), (372, 637), (370.6, 634.6), (370.6, 692), (357, 692)]), 8, -14, N); plaatje(g, (370.6, 640, 376.6, 736), 6, -24, N); W = lambda P, u=4, m=HOUT, d=8: plaatje(g, Polygon(P), d, u, m)
    W([(290, 691.4), (351, 691.4), (351, 702), (290, 702)]); W([(290, 616), (290, 621), (330.4, 691.4), (334, 691.4)], 4); W([(297, 608), (300, 608), (345, 688), (343, 691.4)], 4); W([(300, 608), (303.4, 608), (344, 677), (344, 686)], 4, LEI, 12); [W([(301+7.4*i, 608+12.5*i), (305+7.4*i, 610.6+12.5*i), (310+7.4*i, 622+12.5*i), (307.4+7.4*i, 620+12.5*i)], 4, LEI, 12) for i in range(5)]
    strip(g, vloei([(344, 677), (344.4, 685), (347, 690), (351, 691), (355, 688.6), (357, 683)], 4), 1.6, 12, 4); plaatje(g, (288.6, 606, 290.6, 712), 6, 0, N); W([(322, 711), (351, 711), (351, 712.6), (322, 712.6)], 0); strip(g, [(372, 699), (391, 719)], 3, 5, -4)


C_2 = 899.6
ZES = lambda c, R, d=10: [(c+R, d), (c+R, 0), (c+R/2, -R*.86603), (c-R/2, -R*.86603), (c-R, 0), (c-R, d)]
PUNT = lambda c, w, d=10: [(c+w, d), (c+w, -w/1.73205), (c, -w*1.1547), (c-w, -w/1.73205), (c-w, d)]


def venster_2(h, L):
    """Een zijde van de zeskante erker: maaswerk boven, een houten raam onder."""
    c = L/2; b = lambda x0, y0, x1, y1: box(c+x0, y0, c+x1, y1); O = b(-36.6, 340, 37.4, 472).union(b(-25, 471, 25.2, 515)); glad(h, lambda: h.vlak(b(-L/2, 329, L/2, 519), 0, 18, N, [O])); h.lijst([(c+37.4, 470), (c+37.4, 340), (c-36.6, 340), (c-36.6, 470)], [(0, 0), (1, -1.4), (3.6, -7), (4.6, -7.6), (5, -5.4), (6.2, -4.6), (7.4, -5.4), (7.6, -9), (7.6, -13)], 0, 0, N, 18)
    veld_ = b(-30, 346, 30.4, 395.6); W = puntboog(c-29, c+29.4, 396, 390, 348.4); boog = Polygon([*W, (c+29.4, 399), (c-29, 399)]).buffer(0); gat = klaver_45(c+.2, 366.6, 13.4, 16.4, 388, 10.4, 394); G = [gat, *[p for p in delen(veld_.buffer(-1.4, join_style=2).difference(boog.buffer(2.2))) if p.area > 6], *[p for p in delen(boog.buffer(-2.4).difference(gat.buffer(2.4))) if p.area > 5]]; maaswerk_45(h, veld_, G, -10, 5, 1.6, N, [W]); loodnet(h, veld_, -14.6, 7.6)
    balk(h, c-31, c+31.4, [(-18, 394), (-14, 394), (-7.6, 399.4), (-7.6, 402.4), (-10, 403.4), (-14, 408.4), (-18, 408.4)]); raam = b(-25, 408, 25.4, 500); V = (b(-19.4, 411.6, 20.4, 450), b(-19.4, 454, 20.4, 494)); h.vlak(raam, -14, 20, HOUT, V); [rand_(h, q, [(0, 0), (.4, 1.2), (1.4, 1.2), (2, 0)], -14, 0, HOUT, 1) for q in V]; [loodnet(h, q.buffer(.4), -17.4, 6.6) for q in V]
    [h.vlak(q, -12, 18) for q in (b(-31, 403, -25, 472), b(25.2, 403, 31.6, 472))]; [balk(h, c+a, c+e, [(-18, 462), (-9, 463), (0, 472.2), (-18, 472.2)]) for a, e in ((-36.8, -25), (25.2, 37.6))]; balk(h, c-25, c+25.2, [(-20, 494), (-13, 494), (-11.6, 496), (-11.6, 499), (-10, 500.4), (-10, 503), (0, 515.2), (-20, 515.2)]); [h.lijst(w, [(0, 0), (4, -8), (4, -16)], 0, 0, N, 18) for w in ([(c+25.2, 514), (c+25.2, 472)], [(c-25, 472), (c-25, 514)])]


def paneel_2(h, L):
    """Blind maaswerk op een zijde van het kraagstuk."""
    c = L/2; v = box(4.6, 651, L-4.6, 722); m = c-(L-9.2)/4-.6; h.vlak(box(0, 648, L, 727), 0, 12, N, [v]); lob = Polygon(vloei([(m, 663), (m+6.4, 666), (m+7.4, 673), (m+3, 680), (m-3, 684), (m-6, 678), (m-7, 670), (m-5, 665), (m, 663)], 5)[:-1]); om_ = lambda p: schaal(p, -1, 1, origin=(c, 0))
    onder = klaver_45(c, 687.4, 5.4, 7.4, 697, 6.2, 716).union(box(6.6, 700, L-6.6, 716)).intersection(box(6.4, 0, L-6.4, 999)); hoek = Polygon([(6.4, 653.6), (6.4, 662), (12, 656), (c-3, 653)]); w = vloei([(5.4, 690), (9, 685), (c-3, 678), (c, 670), (c-4, 660)], 5); h.vlak(v, -5, 12); maaswerk_45(h, v, [lob, om_(lob), onder, hoek, om_(hoek)], -3.4, 3.4, 1.2, N, [w, [(2*c-x, y) for x, y in w]]); balk(h, 5, L-5, [(-6, 714), (-4, 715), (0, 722.2), (-6, 722.2)])


def fig_2(g):
    c, R = C_2, 97.4
    # het klokvormige zeskante dak met rondgesneden leien en hoekkepers
    D = [(4, 163), (8, 175), (15.6, 190.6), (24, 206), (31, 217.6), (38.6, 229.4), (47.4, 241.6), (57, 255), (66, 266), (75.6, 275.4), (86, 285.4), (97, 295.6), (107, 304), (114.4, 310)]
    for a in (-60, 0, 60): rondom_as(g, c, 0, a, lambda: rijen_45(g, c, [(r/2, r*.866, y) for r, y in D], 18.4, PAN))
    for t in (-30, 30, -90, 90): rondom_as(g, c, 0, t-90, lambda: plaatje(g, Polygon([(c+r+1.6, y-1.6) for r, y in D]+[(c+r-3, y+2.6) for r, y in D[::-1]]), 5, 0, LOOD))
    voorhelft(g, c+.6, [(.3, 98), (1.2, 112), (2.4, 122), (5, 126.6), (4.6, 128.4), (2.4, 129), (3, 131.6), [(8, 134.6), (10.8, 139.6), (11, 142.6), (8.4, 147), (4, 150)], (5.2, 151.4), (5.6, 154), (3, 156), (3.4, 162), (6, 171), (10, 180), (15, 190.6), (14, 192), (3, 176)], LOOD)
    # de kroonlijst, de zijden met vensters en de waterlijst
    rondgang(g, ZES(c, R), [(8, 306), (12.8, 311), (12.8, 317.6), (9.6, 319), (7, 321), (6, 323), (7.4, 324.6), (7.4, 327), (5.4, 329), (0, 330)]); V = [(c-R, 0), (c-R/2, R*.866), (c+R/2, R*.866), (c+R, 0)]
    for p, q in zip(V, V[1:]): op_vlak(g, p, q, venster_2)
    rondgang(g, ZES(c, R), [(0, 519), (14, 530.4), (14.6, 532), (11, 535), (4, 535.6), (2.4, 538), (3.4, 540), (2.4, 542), (0, 543.4), (0, 607), (-3, 611), (-9, 612)]); steen = [[(-R, 543, 571.4), (39, 38), (110.6, 78)]]
    for p, q in zip(V, V[1:]): op_vlak(g, p, q, lambda h, L: ([voeglijn(h, (0, y), (L, y), 0, .8) for y in (571.4, 597.4)], [voeglijn(h, (L*x, a), (L*x, b), 0, .8) for x, a, b in ((.18, 543.4, 571.4), (.82, 543.4, 571.4), (.32, 571.4, 597.4), (.69, 571.4, 597.4))]))
    # het kraagstuk: afnemende leden, een zeskant lijf met blind maaswerk en een hangende punt
    rondgang(g, ZES(c, R), [(-9, 612), [(-16, 613), (-21, 617), (-22.6, 620)], (-15, 621), (-13.6, 624), (-14.6, 627), (-18, 629.6), [(-32, 630.6), (-40, 634), (-46, 640)], (-47, 643)]); W = PUNT(c-1, 37); rondgang(g, PUNT(c-1, 50), [(0, 642), (4, 643.4), (5, 646), (4, 649), (0, 650), [(-6, 651), (-10, 654), (-13, 660)], (-14, 661)])
    rondgang(g, W, [(-2, 659), (-2, 726)], dik=8); w = [(x, -d) for x, d in W[1:-1]][::-1]
    for p, q in zip(w, w[1:]): op_vlak(g, p, q, paneel_2)
    rondgang(g, W, [(0, 725), (6, 731.4), (6, 733), (3, 736), (-3, 736.6), (-4, 738.4), (-1.6, 740), (-1.4, 744), (-3, 746.6), (-9, 747)]); rondgang(g, PUNT(c-1, 26), [(0, 746.6), [(-7, 751), (-14, 759), (-17, 768), (-17.6, 773)], (-15.6, 774.6), (-14.4, 779), (-13, 780), (-13, 782), (-17, 784), (-19.4, 789), (-18, 800), (-20, 806), (-24, 815)], dik=25.4)
    for t in (-60, 0, 60, 120, 180): rondom_as(g, c-1, 0, t-90, lambda: steel(g, vloei([(c+4, 803), (c+10, 802.6), (c+14, 799), (c+13.6, 794), (c+11.6, 790.6), (c+14, 789.4)], 4), 2.8, 1.6, 0, 1))


def fig_2b(g):
    """De doorsnede over de zeskante erker: doorsneden delen vooraan, het binnenaanzicht daarachter."""
    D = lambda P, m=N, d=12, u=6: plaatje(g, Polygon(P).buffer(0), d, u, m)
    D([(733.6, 90), (748, 90), (748, 358), (739, 358), (733.6, 353)]); D(vl((634, 313.4), (665.4, 308), (665.4, 331), (661, 331), (661, 354), (655, 351), (648, 344), (643.4, 340), (643.4, 330), [(640, 329.6), (637.4, 327), (637.8, 324)], [(639, 322.6), (637.6, 320), (634, 317)])); D([(650, 395.4), (665.4, 395.4), (665.4, 408), (659, 408), (652, 402), (650, 400)])
    D(vl((664.6, 496), (665.4, 500), (665.4, 598.6), (643, 598.6), (643, 544.6), [(641, 543.4), (639.6, 541), (640.6, 538.4)], [(638.4, 538), (636.6, 535.6), (632, 535)], (629, 531), (643.4, 519)))
    D(vl((643, 598.6), (643, 606), (650, 611.4), [(652, 609), (656.4, 608), (660.6, 611), (662.6, 616), (662, 620)], (655, 622), (653.6, 625), (657, 628.4), [(664, 628.8), (674, 631.4), (681, 636.6), (685, 643.4)], [(681.6, 643.4), (679, 645.6), (678.6, 649), (680.6, 651.4)], (685, 651.6), (685, 727), (675, 733), (677, 737), [(682, 735.4), (685, 737.4), (684, 741)], [(682, 742), (681.6, 745), (684, 748)], [(692, 748), (701, 751), (709, 757.6), (715, 766), (719.6, 780)], (714.6, 782), (715, 785), [(720, 786), (724, 789.6), (723.6, 794), (720, 796)], [(717, 794), (715, 797), (716.6, 802), (721, 804.6), (726, 802.6), (727, 799)], (731, 808), (732, 832), (748, 832), (748, 598.6)))
    # dak: spant, beschot en pannen
    B = [(733.4-.955*r, y+1) for r, y in ((4, 163), (8, 175), (15.6, 190.6), (24, 206), (31, 217.6), (38.6, 229.4), (47.4, 241.6), (57, 255), (66, 266), (75.6, 275.4), (86, 285.4), (97, 295.6), (107, 304), (114.4, 310))]; q = LineString(vloei(B, 4)); D(q.buffer(1.3, cap_style=2).exterior.coords, HOUT, 11); r = max((q.parallel_offset(3.6, z) for z in ('left', 'right')), key=lambda e: e.centroid.x); D(r.buffer(2.2, cap_style=2).exterior.coords, HOUT, 8, 4)
    for i in range(14): a, b = q.interpolate(i/14, True), q.interpolate((i+1.25)/14, True); w = math.atan2(b.y-a.y, a.x-b.x); n = (-math.sin(w), -math.cos(w)); D([(a.x+n[0]*1.2, a.y+n[1]*1.2), (b.x+n[0]*1.6, b.y+n[1]*1.6), (b.x+n[0]*4, b.y+n[1]*4), (a.x+n[0]*2.6, a.y+n[1]*2.6)], PAN, 13)
    D([(671, 300.4), (733.6, 300.4), (733.6, 311), (671, 311)], HOUT, 9, 4); D([(665.4, 296), (681, 296), (681, 315), (665.4, 315)], HOUT, 9, 5); D([(722.6, 200), (725.4, 196), (725.4, 300.4), (722.6, 300.4)], HOUT, 8, 3); D([(722.6, 224), (722.6, 230), (684, 300.4), (680, 300.4)], HOUT, 8, 4); D([(665.4, 331), (733.6, 331), (733.6, 334), (665.4, 334)], HOUT, 10, 4); [bol(g, x, 334, 4, 3, 3, 0, 4, 9, 0, HOUT) for x in (686.6, 711.6)]
    gedraaid(g, 733.6, 0, [(.3, 98), (2, 122), (4.6, 127), (2.4, 129), [(7, 134), (9, 140), (8, 146), (4, 150)], (5, 153), (2.4, 156), (2.4, 162)], (0, 0, -1), 0, LOOD)
    # het raam in de snede en de zijwand van binnen
    D([(661.6, 408), (665.4, 408), (665.4, 496), (661.6, 496)], HOUT, 8, 3); D([(655.6, 354), (657.6, 354), (657.6, 395.4), (655.6, 395.4)], GLAS, 8, 3); T, K = box(671.6, 350, 725.6, 402), box(676, 406, 729.6, 508.6); glad(g, lambda: g.vlak((643.4, 331, 740, 598.6), -8, 18, N, [T, K])); W = puntboog(672.6, 724.6, 402, 396, 351.4); M = Polygon([*W, (724.6, 406), (672.6, 406)]).buffer(0); k = klaver_45(698.6, 369.6, 11.6, 14.6, 390, 9, 400); maaswerk_45(g, T, [k, *[p for p in delen(T.buffer(-1.2, join_style=2).difference(M.buffer(2))) if p.area > 5], *[p for p in delen(M.buffer(-2.2).difference(k.buffer(2.2))) if p.area > 5]], -12, 5, 1.5, N, [W]); loodnet(g, T, -16, 9)
    R_ = ((686, 417, 723, 453), (686, 456.6, 723, 494)); g.vlak(K, -11, 18, HOUT, R_); g.vlak(K, -13.4, 17, GLAS); [rand_(g, v, [(0, 0), (.6, 1.4), (2, 1.4), (2.6, 0)], -11, 0, HOUT, 1) for v in R_]; rand_(g, K, [(0, 0), (.6, 2.6), (3, 2.6), (4, 0)], -11, 1, HOUT, 1); [(plaatje(g, (715, y-1.4, 731, y+1.4), 3, -8), plaatje(g, (728, y-6, 732, y+6), 3, -8)) for y in (413.6, 487)]; [voeglijn(g, (665.4, y), (733.6, y), -8, .8) for y in (519.6, 544.4, 572)]


def fig_2c(g):
    """De plattegrond: links de leden van het kraagstuk van onderen, rechts de penanten op vensterhoogte."""
    c, y = 898, 834.2; trap = [(97, 2), (91.4, 4), (81, 6), (73, 8.6), (54.6, 11), (48.6, 13)]
    for i, (r, u) in enumerate(trap): h = r*.866; g.vlak([(c-r, y), (c-r/2, y+h), (c, y+h), (c, y)], u, 2)
    g.vlak([(861, y), (861, 851), (859.6, 853), (c, 874.6), (c, y)], 15, 2); g.vlak([(863, y), (866, 838), (869, 841), (868.6, 845), (865, 849), (862, 851), (866, 855), (871, 853.6), (874, 851.4), (894, 862.6), (893.6, 867), (896, 871), (c, 873), (c, y)], 18, 2)
    g.vlak([(788, 825), (873, 825), (879, 830), (879, y), (788, y)], 18, 2); r = [(c, y), (995, y), (946.6, 917), (c, 917)]; g.vlak([(c, y), (971, y), (934.6, 895.6), (c, 895.6)], 1.2, 2); [g.vlak(d, 3, 2) for d in delen(Polygon(r).difference(Polygon([(c, y), (971, y), (934.6, 895.6), (c, 895.6)])))]
    plaatje(g, Polygon([(955, 822), (960, 834.2), (971, 834.2), (964.6, 845), (976, 849.6), (981, 849), (984, 846), (983, 843), (988.6, 843.6), (995, 834.2), (1012, 834.2), (1014, 825), (962, 825)]).buffer(0), 12, 6, N); plaatje(g, Polygon([(921, 895.6), (934.6, 895.6), (940.6, 885), (951, 892), (953, 899), (950.6, 903), (952.6, 906), (946.6, 917), (934, 917), (932, 912.6), (928.6, 914), (926, 909), (921.6, 906.6)]).buffer(0), 12, 6, N)


C_3 = 567.4
ACHT = [(107.5, 17), (107.5, -50), (47.5, -110), (-47.5, -110), (-107.5, -50), (-107.5, 17)]


def leeuw_3(k, x, y, s):
    """Een schrijdende heraldische leeuw naar links, met geheven klauw en de staart over de rug."""
    f = lambda P: [(x+a*s, y+b*s) for a, b in P]; S_ = lambda P, w, h: k.streng(vloei(f(P), 5), w*s, h, .5)
    S_([(26, -4), (32, -7), (30, -14), (20, -15.4), (10, -13), (2, -14), (-3, -13)], 2.2, 3.6); k.blad([f([(0, -13.6)])[0], f([(-9, -12.4)])[0]], 3.6*s, 4, .6)
    k.vorm(Polygon(vloei(f([(-17, -7), (-8, -7), (4, -5.6), (16, -6.4), (25, -5), (28, 2), (24, 7), (16, 3), (4, 1.6), (-6, 4), (-14, 6), (-20, 0), (-17, -7)]), 4)[:-1]).buffer(0), 5, 4*s, .6, .3); k.bol(*f([(21, 0)])[0], 7*s, 6.4*s, 5.6); k.bol(*f([(-14, 0)])[0], 6*s, 6.6*s, 5.8)
    for P in ([(-18, 0), (-24, 2.4), (-28, -2), (-31, -1.4)], [(-13, 4), (-13, 9), (-12, 12.4), (-16, 13)], [(-7, 3), (-5, 8), (-4, 12.4), (-8, 13)], [(18, 4), (15, 8), (17, 12.4), (13, 13)], [(24, 4), (27, 8), (28, 12.4), (24, 13)]): S_(P, 3.6, 4.6)
    for i in range(9): a = math.radians(-150+36*i); k.blad([f([(-19+2*math.cos(a), -9+2*math.sin(a))])[0], f([(-19+9.4*math.cos(a), -9+9*math.sin(a))])[0]], 4.4*s, 5.6, 1, .8, .5)
    k.bol(*f([(-20, -9.4)])[0], 5*s, 5.2*s, 8); k.bol(*f([(-24.6, -7.4)])[0], 3*s, 2.4*s, 8); k.groef(f([(-27, -6.6), (-22.6, -5.6)]), 1*s, 1.4); k.groef(f([(-23, -11), (-20.4, -11.2)]), 1.1*s, 1.4)


def zijde_3(h, L):
    """Een zijde van de achtkante erker: fries met medaillons, tweelicht en een paneel met een leeuw."""
    c = L/2; b = L/95; kl = lambda x0, y0, x1, y1: (c+x0*b, y0, c+x1*b, y1); r = 35.4*b; Y = 1028
    # het fries
    ring = [(0, -3), (.4, 1.4), (2.4, 2.4), (4, 1), (4, 0)]; h.vlak((0, 939, L, 961), 0, 16, N, [Point(c, 950).buffer(8.6)]); h.vlak(Point(c, 950).buffer(8.8), -3, 14); kring(h, c, 950, 8.4, ring, 0, N, 3); bloemknop(h, c, 950, 7, 8, -3)
    for s in (-1, 1): m = c+s*36*b; kring(h, m, 950, 6.6, [(0, 0), (0, 1.4), (2, 2.2), (3.6, 1), (3.6, 0)], 0, N, 1); bloemknop(h, m, 950, 5.4, 6, -.6)
    # het tweelicht met maaswerk
    O = Polygon([(c-r, 1118), *cirkelboog(c, Y, r, 180, 0, stap=6), (c+r, 1118)]); glad(h, lambda: h.vlak((0, 975, L, 1121), 0, 18, N, [O])); h.lijst([(c+r, 1117), *cirkelboog(c, Y, r, 180, 0, stap=5)[::-1], (c-r, 1117)], [(0, 0), (1.4, -.4), (2.4, -2.4), (3.4, -2.4), (3.8, -5), (5.4, -5), (5.8, -9)], 0, 0, N, 16); v = Polygon([(c-r+5.4, 1118), *cirkelboog(c, Y, r-5.4, 180, 0, stap=4), (c+r-5.4, 1118)]); q = (r-5.4)/2; G = [Polygon([(c+s*q-q+2.4, 1114), *cirkelboog(c+s*q, 1027, q-2.4, 180, 0, stap=6), (c+s*q+q-2.4, 1114)]) for s in (1, -1)]
    top = v.intersection(box(-99, 990, 999, 1027)); o = Point(c, 1007.4).buffer(min(10, q*.72), quad_segs=14); zw = [p for p in delen(top.buffer(-1.4).difference(unary_union([o.buffer(2), *[e.buffer(2.2) for e in G]]))) if p.area > 9]; maaswerk_45(h, v, [*G, o, *zw], -9, 5, 1.3); loodnet(h, v, -13.6, 6.8); balk(h, c-r, c+r, [(-14, 1112), (-7, 1114), (-1, 1118.4), (-14, 1118.4)])
    [voeglijn(h, (a, y), (e, y), 0, .7) for y in (1003, 1029, 1049.6, 1073, 1097) for a, e in ((4, c-r-.6), (c+r+.6, L-4))]
    # het paneel met de leeuw onder een kroon
    P = kl(-38.6, 1160, 38.4, 1213.4); glad(h, lambda: h.vlak((0, 1146, L, 1229), 0, 16, N, [P])); h.vlak(P, -5, 16); rand_(h, P, [(0, 0), (.6, -.4), (2, -3), (3.4, -3), (4, -1.6), (5.4, -1.6), (6, -5)], 0, 1, N, 8); f = min(b, 1)

    def beeld(k):
        leeuw_3(k, c+1*f, 1194.4, .94*f); K = lambda V: [(c+x*f, 1172.6+y*f) for x, y in V]; k.vorm(Polygon(K([(-9, 5.6), (-13, -4), (-7, -1), (-5, -5), (0, -1.6), (5, -5), (7, -1), (13, -4), (9, 5.6)])), 3, 2, .6); k.groef(K([(-8.6, 3.4), (8.6, 3.4)]), .9, 1)
        for x, y in ((-24, 1174), (-30, 1184), (17, 1175), (25, 1173), (30, 1184), (-29, 1200)): [k.blad([(c+x*f, y+3), (c+(x+a)*f, y+e)], 3.4, 3, .6) for a, e in ((0, -5), (-3.6, -2.6), (3.6, -2.6))]; k.streng([(c+x*f, y+2), (c+x*f, y+5)], 1.6, 2.6)
    veld(h, (P[0]+6, P[1]+6, P[2]-6, P[3]-6), -5, beeld, .4)


def spuwer_3(g, x):
    """Een liggende draak als waterspuwer, langs x naar rechts."""
    def h_():
        steel(g, vloei([(x-6, 927), (x+4, 922), (x+14, 919.4), (x+24, 917)], 5), 5, 3.4, 2.5, 1); bol(g, x+29, 917, 6, 4, None, 0, 4, 2.5); bol(g, x+34, 915, 4, 1.8, None, 0, 2.6, 2.5); bol(g, x+34, 920, 3.4, 1.6, None, 0, 2.4, 2.5); bloemblad(g, x+25, 915, 6, 3.6, -40, 2.4, 4.4, .8); [bloemblad(g, x+a, 919, 12, 6, -62, 2, 4.4, .6) for a in (4, 12)]
    tweezijdig(g, 2.5, h_)


def fig_3(g):
    c = C_3; W = [(c+x, d) for x, d in ACHT]; m = 2.5
    # de koepel met schubben en ribben
    T = [math.radians(v) for v in np.linspace(80, 0, 17)]; K = [(97.4*math.cos(t), 911.6-79.4*math.sin(t)) for t in T]
    for a in (-90, -45, 0, 45, 90): rondom_as(g, c, m, a, lambda: rijen_45(g, c, [(r*.4142, r+m, y) for r, y in K], 9.4, LEI, 2, 2))
    B = [(97.4*math.cos(t), 911.6-79.4*math.sin(t)) for t in np.linspace(math.pi/2, 0, 24)]; rib = lambda o: Polygon([(c+(r+o*1)*1.0824, y-o*.8) for r, y in B]+[(c+(max(r-6, 0))*1.0824, y+3) for r, y in B[::-1]]).buffer(0)
    for t in (-22.5, 22.5, -67.5, 67.5): rondom_as(g, c, m, t-90, lambda: [plaatje(g, rib(o), d, m, N) for o, d in ((1.4, 9), (3, 4))])
    gedraaid(g, c, m, [(1.2, 757), (1.6, 758.6), (4.6, 760), (4.6, 761.6), (1.6, 764), (1.4, 779), (2.4, 780), (1.4, 785), (2, 788), (6.6, 788.6), (6.6, 790.6), (3, 793), (3, 797), [(5.6, 799), (8.6, 804), (6, 808.6), (3, 810.6)], (6.6, 813.4), (6.6, 815), (4, 818), (4, 826), (6, 830), (9, 834), (12, 838)], None, 0, LOOD); steel(g, [(c, 760), (c, 722)], 1.2, .9, m, 1, STAAL)
    for a in (0, 90): rondom_as(g, c, m, a, lambda: [(steel(g, vloei([(c, 756), (c+s*2, 744), (c+s*5, 737), (c+s*8, 732)], 4), 1.1, .8, m, 1, STAAL), steel(g, vloei([(c, 757), (c+s*4, 748.6), (c+s*10, 745), (c+s*16, 745.4)], 4), 1.1, .8, m, 1, STAAL), [bloemblad(g, c+s*(7+q), 737, 11, 4.4, s*(8+18*q/3), 2.4, m, .7, STAAL) for q in (-3, 0, 3)], [bloemblad(g, c+s*13, 745, 11, 4.4, s*(90+q), 2.4, m, .7, STAAL) for q in (-14, 12, 32)]) for s in (1, -1)])
    [bloemblad(g, c, 725, 13, 5.4, a, 3, m, .7, STAAL) for a in (-16, 0, 16)]
    # kroonlijst met tandlijst en spuwers, fries, vensters
    rondgang(g, W, [(3, 909), (4.6, 911), (4.6, 913), (3.4, 914), (3.4, 916.6), (0, 918), (0, 924), (-1, 925), (-1, 932), (2, 934), (2, 936), (0, 939)]); V = [(x, -d) for x, d in W][::-1]
    for p, q in zip(V, V[1:]):
        L = math.dist(p, q); n = round(L/7); op_vlak(g, p, q, lambda h, L: [h.vlak((L*(i+.25)/n, 924.4, L*(i+.75)/n, 931), 1.6, 3) for i in range(n)]); op_vlak(g, p, q, zijde_3) if L > 80 else op_vlak(g, p, q, lambda h, L: (h.vlak((0, 939, L, 961), 0, 14), h.vlak((0, 975, L, 1121), 0, 14), h.vlak((0, 1146, L, 1229), 0, 14)))
    for t, r in ((-23.4, 117), (23.4, 117), (-63, 117), (63, 117)): rondom_as(g, c, m, t-90, lambda: spuwer_3(g, c+r))
    rondgang(g, W, [(1, 960.6), (3, 962), (3, 965), (1, 966), (1, 970), (2.6, 971.4), (2.6, 973), (1, 975)])
    for x, u in ((-107.5, 50), (-47.5, 110), (47.5, 110), (107.5, 50)): t = math.copysign(22.5 if abs(x) < 60 else 67.5, x); gedraaid(g, c+x, u, [(6.4, 975), (6.4, 977), (4.6, 979), (5.6, 981), (3.6, 984), (4.4, 985.4), (3.6, 987), (3.4, 1107), (4.4, 1108.6), (3.8, 1110), (5.4, 1112), (5.4, 1114), (7, 1115), (7, 1121)]); gedraaid(g, c+x, u, [(3.4, 938), (3.4, 962)]); [rondom_as(g, c+x, u, w, lambda: bloemblad(g, c+x, 986.6, 7.4, 4.4, 0, 1.8, u+3.4, .4)) for w in range(0, 360, 60)]
    # onderdorpel, borstwering en de sterk geprofileerde onderkant
    rondgang(g, W, [(4, 1120.4), (13, 1121), [(14.6, 1122.6), (14.6, 1126), (13, 1128)], (10, 1129), (9.4, 1132), (6, 1136), (4.6, 1137), (4.6, 1142), (2, 1145), (0, 1146.4)]); rondgang(g, W, [(0, 1228), (2.4, 1229), (2.4, 1231.6), [(3, 1235), (5, 1237.6), (8, 1238.6)], (8, 1240.4), [(11, 1241.6), (13.2, 1244.4), (13.8, 1247.6), (13.2, 1250.6), (11.4, 1253)], (10, 1253.4), (10, 1255), [(9, 1258), (6, 1260.6), (2.6, 1261.6)], (2.6, 1263.6), (0, 1264.4), (0, 1276), (-3, 1276.6), [(-3.6, 1280), (-6, 1283.6), (-9.4, 1285)], (-9.4, 1286.6), (-12, 1287), (-12, 1290.6), (-14, 1291), [(-14.6, 1295), (-17, 1298.6), (-21, 1300.4)], (-21, 1302.4), (-23.4, 1303), (-23.4, 1306), [(-24, 1309), (-26, 1311.6), (-28.6, 1312.6)], (-28.6, 1314.6), (-31, 1315), (-31, 1317.4), [(-32, 1321), (-34, 1324), (-37, 1326)], (-37, 1327.6), [(-39.4, 1328.4), (-43, 1331), (-48, 1335), (-54, 1338)]])
    # de gebouwhoek met een lijst en twee kraagstenen met blad
    H_ = [(c+64.4, 30), (c+64.4, -25.6), (c, -90), (c-64.4, -25.6), (c-64.4, 30)]; rondgang(g, H_, [(0, 1292), (0, 1342), [(-1, 1345), (-5.4, 1348)], (-5.4, 1357), (-7, 1360), (-8, 1361.4), (-8, 1400)])
    for p, q in (((c-64.4, 25.6), (c, 90)), ((c, 90), (c+64.4, 25.6))):
        def steen(h, L, li=p[0] < c):
            x = 38 if li else L-38; B = [(26, 1371), (25.6, 1376), (22, 1383), (14, 1388.6), (4, 1390.4)]; voorhelft(h, x, [(29, 1366.6), (29, 1369.4), (26, 1371), B[1:], (0, 1390.6)], N, -8); ys, rs = [y for _, y in B], [r for r, _ in B]

            def loof(k):
                n = 7
                for i in range(-2, 3):
                    X = x+i*math.pi*26/n; k.blad([(X, 1391), (X, 1372.6)], 10.4, 4.4, .6, 1., .55, .3, 5); k.bol(X, 1374, 3, 2, 5)
            i = len(h.b.d); mantel(h, x, -8, B, 1371.4, 1390, loof, 4, .6, 0, N, 45); s = h.b.d[i:]; del h.b.d[i:]; h.b.d.extend(s[j] for j in (0, 3))
        op_vlak(g, p, q, steen)


def delen_l(l):
    """De losse stukken van een lijn."""
    return list(l.geoms) if hasattr(l, 'geoms') else [l]


def fig_4(g):
    c = 265.6; Z = .72; i = len(g.b.d)
    # rechte plaat met kroonlijst en de aanzet van de pilasters
    omtrek(g, 86, 445, -165, 0, [(24.6, 809.6), (24.6, 814), [(21, 816), (14, 820), (11.6, 826), (9.4, 832), (6.4, 836)], (3, 837), (3, 839), (1.4, 841), (0, 841.4), (0, 861.4)]); g.vlak((123, 783, 408, 809.8), 152, 0)
    for a, b in ((86, 123.4), (408, 445)): v = (a+4, 770, b-4, 806); g.vlak([(a, 809.8), (a, 779), (a+9, 777), (a+20, 780), (b, 776), (b, 809.8)], 159, 0); g.vlak(Polygon([(a, 809.8), (a, 779), (a+9, 777), (a+20, 780), (b, 776), (b, 809.8)]).difference(box(*v)), 163, 0); g.lijst([(a+4, 779), (a+4, 806), (b-4, 806), (b-4, 778)], [(0, 0), (1, -.6), (2.4, -4)], 163, 0, N, -158)
    # de schaal met cannelures, een ring met druppels en een beker met schubben
    voorhelft(g, c, [(158.4, 861.4), (157.8, 868.6), (150, 870)]); S = [(158.6, 868.4), (155.6, 878), (150, 888), (141, 898), (129, 907), (116, 913), (102, 918)]
    rondom_as(g, c, 0, -90, lambda: gedraaid(g, c, 0, [S], (48, .05, 2))); [rondom_as(g, c, 0, 7.5*k, lambda: glad(g, lambda: g.vlak(box(c-10.36, 868, c+10.36, 877).difference(Polygon([(c-8, 880), *cirkelboog(c, 877.6, 8, 180, 0, stap=12), (c+8, 880)])), 157.4, -152))) for k in range(-12, 13) if abs(k) < 12]
    voorhelft(g, c, [(101.6, 917.6), (103.6, 919), (103.6, 921), (101.6, 922), (101.6, 931), (98.6, 931.6), (98.6, 942), (84, 942.4)])
    for k in range(-8, 8): rondom_as(g, c, 0, k*11.6+5.8, lambda: g.lijst([(c-7, 931), (c+7, 931), (c+7, 932.6), (c+2.4, 941.8), (c-2.4, 941.8), (c-7, 932.6)][::-1], 'p1.6+1.6', 102.6, 1, N, -96) or g.vlak([(c-7, 931), (c+7, 931), (c+7, 932.6), (c+2.4, 941.8), (c-2.4, 941.8), (c-7, 932.6)], 102.6, -96)) if abs(k*11.6+5.8) < 90 else None
    T = [(83.4, 942.4), (82.6, 950), (79, 961), (71, 970.6), (60, 977.6), (46, 983.6), (34, 991), (27.4, 999), (25, 1005)]; voorhelft(g, c, [(83.4, 942.4), T[1:], (25, 1014.4)]); yt, rt = [y for _, y in T], [r for r, _ in T]

    def schub(k):
        r = np.interp(k.Y, yt, rt); rij = np.floor((k.Y-944)/7.4); n = 36; a = (k.X-c)/r*n/(2*math.pi)+.5*(rij % 2); t = 2*(a % 1)-1; v = (k.Y-944)/7.4 % 1; rand__ = 1-(np.abs(t)**2.2+np.clip(v-.35, 0, 1)**2*2.1); k.h[:] = np.where((k.Y > 944) & (k.Y < 1003), .5+2.2*np.clip(rand__*3, 0, 1)*(.4+.6*v)*np.clip(r/60, .4, 1), 0)
    halve_mantel(g, c, T, 943, 1004, schub, .8)
    for k in range(-3, 4): rondom_as(g, c, 0, k*25.7, lambda: (g.vlak((c-3.4, 1003.4, c+3.4, 1007), 26.4, -20), g.vlak((c-2, 1007, c+2, 1009.6), 26.4, -20)))
    voorhelft(g, c, [(25, 1014), (34.6, 1014), (34.6, 1016.4), [(33, 1019), (28, 1021)], (25.4, 1025)])
    s = g.b.d[i:]; del g.b.d[i:]; g.b.d.extend({'g': [w], 'm': [1, 0, 0, 0, 0, Z, 0, 0, 0, 0, 1, 0]} for w in s)
    # het Ionische sluitstuk met een masker, slippen en een kwast
    g.vlak((c-33, 1025, c+33, 1061), 14, 0)
    for s in (1, -1): x = c+s*32.6; f = lambda V: V if s < 0 else V[::-1]; schijf(g, x, 1044.4, [(19.4, 0), (19.4, 9)], 6, N, 5); krul(g, x, 1044.4, 18.4, s, 90, 2.2, .2, None, 15.4, N, 1); lat(g, f([(x, 1026.6), (c, 1026.6)]), 3.4, 2.4, 15); lat(g, f([(x, 1033), (c, 1033)]), 2, 1.6, 15)
    kapsel(g, c, 1049.6, 25, 15); bol(g, c, 1034.6, 3.4, 4, None, 0, 5, 20)
    def slip(k):
        k.vorm(Polygon(vloei([(c-11, 1058), (c-10.4, 1070), (c-7.4, 1075.6), (c-3.6, 1076.4), (c, 1074), (c+3.6, 1076.4), (c+7.4, 1075.6), (c+10.4, 1070), (c+11, 1058)], 4)), 3, 2, .6); [k.groef(vloei([(c+q*.55, 1059), (c+q*.6, 1068), (c+q*.42, 1075)], 4), 1.2, 1.6) for q in (-13, -6.6, 0, 6.6, 13)]
        for q in (1, -1):
            k.blad(vloei([(c+q*13, 1055), (c+q*18, 1062), (c+q*18.6, 1070), (c+q*16, 1077), (c+q*13, 1083), (c+q*15.6, 1090)], 6), 7.6, 5, .8, 1.2, .5, .25, 5); k.streng(vloei([(c+q*12, 1058), (c+q*13.4, 1066), (c+q*12, 1074)], 5), 2.6, 4, .8); k.streng([(q*x+c, y) for x, y in spiraal(12.4, 1056, 4.6, 1, 90, 1.4)], 2, 5, 1.6)
    veld(g, (c-24, 1050, c+24, 1092), 13, slip, .45); gedraaid(g, c+.6, 15, [(1.4, 1074), (1.4, 1079), [(2.4, 1081), (3.4, 1084), (2.4, 1087)], (1.2, 1089), [(3.6, 1092), (5.6, 1097), (4.4, 1102), (1.4, 1106.4)]])


def halve_mantel(g, c, P, y0, y1, maak, cel):
    """Reliëf op de voorste helft van een gedraaid lichaam, in twee kwarten."""
    i = len(g.b.d); mantel(g, c, 0, P, y0, y1, maak, 4, cel, 0, N, 45); s = g.b.d[i:]; del g.b.d[i:]; g.b.d.extend(s[j] for j in (0, 3))


def fig_5(g):
    c = 265.4; voorhelft(g, c, [(152.6, 1124), (152.6, 1178), (174, 1185.4), (176, 1186.4), (176, 1194), [(169, 1196), (165.4, 1202), (162, 1208), (157, 1211.6)], (156.4, 1213), [(159, 1214.6), (160, 1217), (158, 1220)], (155, 1222), (155, 1233), (152.6, 1235), (150, 1240), (149, 1241), (114, 1241.4), (113, 1262), (120, 1262.6), [(119, 1267), (115, 1272), (111, 1275)], (110.4, 1277), [(113.4, 1278.6), (113.4, 1281), (110.4, 1282.6)], (110, 1294), [(113.4, 1295.6), (113.4, 1297.6), (110.4, 1299)], (110, 1305.6), (80, 1306), (80, 1309), (91.6, 1309.6), [(90, 1314), (86, 1318), (82, 1320)], (82, 1324.6), (78, 1326), [(70, 1328), (65, 1333), (65, 1338), (69, 1342)], [(73, 1343.4), (74.6, 1346), (73, 1349)], (71, 1350), (71, 1360.6), (64, 1362), (62, 1367), (41, 1367.6), (41, 1378), (34.4, 1379), [(33, 1384), (27, 1390)], (25, 1392), (25.6, 1394), (25.6, 1423), (24, 1424), (24, 1427), [(30, 1428), (31.4, 1430.4), (29, 1433.4)], (27, 1434.6), (26, 1438), [(20, 1441), (17, 1446), (14.6, 1452), (11, 1456)], (8, 1457.6), (5.8, 1459), (5.8, 1472), [(5, 1475), (2, 1477.6)]])
    for k in range(-5, 5): rondom_as(g, c, 0, 16.4*k+8.2, lambda: (balk(g, c-11.6, c+11.6, [(108, 1240.8), (151, 1240.8), (151, 1246.4), (147, 1246.8), (140, 1249), (133, 1254), (127, 1258), (118, 1260.4), (108, 1260.6)]), balk(g, c-8, c+8, [(130, 1247), (146.6, 1249), (134, 1257), (125, 1260)])))
    for a in (-39, -13.4, 13.6, 41, 64): rondom_as(g, c, 0, a, lambda: g.vlak((c-.5, 1138, c+.5, 1177.6), 153, -150, MORTEL))
    voorhelft(g, c, [(152.9, 1137.6), (152.9, 1138.6)], MORTEL)


def fig_6(g):
    """Een balkon in doorsnede op een console met een gebeeldhouwde kop."""
    D = lambda P, m=N, d=14, u=7: plaatje(g, Polygon(P).buffer(0), d, u, m)
    D([(966.6, 1080), (1004, 1080), (1004, 1066), (1020, 1066), (1018, 1100), (1020, 1140), (1017, 1180), (1019, 1226), (966.6, 1228)], N, 50, -11); D([(861.6, 1060), (1005, 1060), (1005, 1079.6), (842.6, 1079.6), (842.6, 1048.6), (851, 1043.6), (861.6, 1043.6)]); D([(842.6, 1004.4), (851, 1000), (861.6, 1000), (861.6, 1024), (851, 1024), (842.6, 1019)], N, 46, -9); D(vl((828.6, 953), (846, 939.4), (849, 939.4), (861.6, 951), (861.6, 980), (851, 980), (842.6, 975.6), (842.6, 968.6), [(840, 968.4), (837.4, 966), (837.6, 962.6), (840, 960.4)], [(840.4, 958.6), (837.6, 955.8), (832.6, 956.6)]), N, 46, -9); D([(842.6, 1060), (1005, 1060), (1005, 1079.6), (842.6, 1079.6)], N, 52, -26)
    # de borstwering in het verlengde en de zijkant met openingen
    D([(842.6, 968.6), (861.6, 968.6), (861.6, 1060), (842.6, 1060)], N, 10, -34); G = [Point(x, y).buffer(10.6, quad_segs=12) for x, y in ((913.6, 990.6), (891, 1012.6), (936, 1012.6), (913.6, 1034))]; H_ = [Polygon([(913.6+s*a, 1012.4+t*b) for a, b in P]) for s in (1, -1) for t in (1, -1) for P in (((18.4, 31.4), (24.4, 31.4), (21, 26.6)), ((32.6, 24.6), (32.6, 18), (28, 20.4)))]
    glad(g, lambda: g.vlak((861.6, 951, 966.4, 1060), -39, 53, N, [*G, *H_])); [rand_(g, q, [(0, 0), (.6, 1), (2, 1), (2.4, 0)], -39, 0, N, 1) for q in G]; balk(g, 846, 966.4, [(-54, 951), (-54, 946), (-46, 939.4), (-38, 948), (-38, 951)]); balk(g, 861.6, 966.4, [(-39, 951), (-37, 953), (-37, 966), (-39, 968.6)]); g.vlak((960, 969, 966.4, 1056), -36, 44); g.vlak((861.6, 1056, 966.4, 1060), -36, 44); g.vlak([(966.6, 926), (980.4, 926), (980.4, 997), (966.6, 1009.4)], -20, 44); g.vlak((966.6, 926, 993.6, 1060), -30, 46); gedraaid(g, 990.4, -14, [(1, 1056), (3, 1057), (3.6, 1060)])
    # de console met holle leden, een oogvormig veld en een kop
    bv, bo = [(866, 1112), (870, 1124), (877, 1136), (887, 1145), (898, 1150), (906, 1151.4)], [(908, 1153.6), (921, 1157.6), (932, 1166.6), (940, 1179), (944, 1193), (944.6, 1205)]; K = vl((842.6, 1079.6), (966.6, 1079.6), (966.6, 1221.6), [(966.6, 1221.6), (962.6, 1218), (960, 1218.6), (958, 1221)], [(957, 1221), (953.4, 1218.6), (954, 1214.6), (957, 1211)], [(956, 1208), (952, 1206.6), (948, 1209)], (944.6, 1205), bo[::-1], (906, 1151.4), bv[::-1], (866, 1100), (846, 1092), (842.6, 1089)); K = Polygon(K).buffer(0)
    oog_ = Polygon(vl([(885.4, 1116.6), (894, 1118.6), (900, 1124), (903.4, 1129.4), (904, 1134.6)], [(904, 1134.6), (897, 1133), (890.6, 1128), (887, 1122.6), (885.4, 1116.6)])); D(K.exterior.coords, N, 22, -14); glad(g, lambda: plaatje(g, K.buffer(-1.4, join_style=2).difference(oog_), 4, -1.4, N)); rand_(g, oog_, [(0, 0), (1, 1.2), (2.4, 0)], .6, 0, N, 1); lat(g, [(888, 1119.6), (901.4, 1132)], 2, 1.6, -3)
    KANT_6 = 'right'; af = lambda V, d: list(max(delen_l(LineString(vloei(V, 6)).parallel_offset(d, KANT_6)), key=lambda e: e.length).coords); L_ = lambda V, d: sorted(af(V, d), key=lambda p: p[0])
    for V in (bv, bo): lat(g, L_(V, 2.8), 4.6, 3, .4); lat(g, L_(V, 9.4), 6, 3.6, .4); lat(g, L_(V, 15.4), 2.4, 2.4, .4); lat(g, L_(V, 18.4), 2, 2, .4)
    g.vlak((904.6, 1136, 908.4, 1153), 4.6, 3); g.vlak(Polygon([(944.4, 1205.4), (966.6, 1184), (966.6, 1220), (962.6, 1217), (957.6, 1218), (954.6, 1216), (957, 1210), (952, 1206.4), (948, 1208.6)]).buffer(0), 7.4, 3); g.vlak([(843.6, 1080.6), (884, 1080.6), (884, 1088.6), (843.6, 1088.6)], 2, 3)

    def haar(k):
        k.vorm(Polygon(vl((849, 1089), (882, 1089), (882, 1110), [(876, 1110), (868, 1112), (864, 1119)], (850, 1108), (848.6, 1098))).buffer(0), 4, 4, .6)
        for V in ([(851, 1096), (857, 1094.6), (863, 1098), (868, 1105), (874, 1109), (881, 1108.6)], [(850, 1100), (857, 1099), (861, 1103), (864, 1110), (869, 1114)]): k.streng(vloei(V, 5), 4, 7, 2)
        k.streng(spiraal(870.6, 1099, 5.4, 1, 200, 1.4), 2.4, 7.4, 3); k.streng(spiraal(878.4, 1093, 3.8, -1, 0, 1.2), 2, 7, 3); [k.blad([(864, 1095), (864+a, 1095+b)], 3.4, 6, 2) for a, b in ((-8, -5), (-2, -6), (5, -5))]
    veld(g, (847, 1087.6, 883.6, 1121), .6, haar, .45); profielkop(g, 858.6, 1108, 22, -1, 1.4, 0)


def fig_7(g):
    """Een half balkon van voren met zijn doorsnede ernaast."""
    U = 108; W = [(845, 0), (845, -U), (711, -U)]; rondgang(g, W, [(-1, 1242), (13.4, 1256.6), (10, 1261), [(5, 1261.4), (1, 1264)], (0, 1267.6)], dik=18); rondgang(g, W, [(0, 1364), (0, 1383), [(-2, 1384), (-6, 1388)], (-7, 1391), (-7, 1393.4)], dik=18); g.vlak((711, 1364.1, 836, 1393.4), U-10, 0)
    P = [Point(x, y).buffer(17.8, quad_segs=12) for x in (737.6, 775.8) for y in (1293, 1331)]; F = box(719.6, 1275, 793.4, 1349); zw = [p for p in delen(F.difference(unary_union([q.buffer(1.6) for q in P])).buffer(-.6)) if p.area > 5]; S = [box(797, 1275, 807, 1349), box(711, 1275, 716.4, 1349)]; V = box(711, 1267.4, 845, 1364)
    glad(g, lambda: [plaatje(g, q, 5, U-2.5, N) for q in stukken_(V.difference(unary_union([*P, *zw, *S])))]); g.vlak((711, 1267.4, 845, 1364), U-5, -(U-18)); op_vlak(g, (845, U-5), (845, 0), lambda h, L: h.vlak((0, 1267.4, L, 1364), 0, 18))
    [rand_(g, q, [(0, 0), (1, -.6), (4.2, -4.6)], U, 1, N, 5-U) for q in P]; kopvlakken(g, (797, 1275, 807, 1349), (802, 1280), (802, 1344), U-4.8, 3); rand_(g, S[1], [(0, 0), (1.4, -4)], U, 1, N, 5-U); piramide(g, [(756.8, 1304.6), (764, 1312), (756.8, 1319.4), (749.6, 1312)], U-5.1, 4); g.vlak((711, 1363.2, 845, 1364), U+.4, 4-U)
    b1, b2 = [(96, 1400), (94, 1411), (88, 1423), (79, 1434), (67, 1441), (52, 1444)], [(51, 1444.6), (50.6, 1452), (47, 1463), (40, 1473), (31, 1481), (20, 1486), (6, 1488)]; Q = Polygon(vl((0, 1393), (96, 1393), [(96, 1393), *b1][1:], b2, (0, 1488))); hol = Q.difference(LineString(vloei(b1, 6)).buffer(4.6, cap_style=2)).difference(LineString(vloei(b2, 6)[3:]).buffer(4.6, cap_style=2)); hol = max(delen(hol), key=lambda w: w.area); half = Q.difference(LineString(vloei(b1, 6)).buffer(2, cap_style=2)).difference(LineString(vloei(b2, 6)[3:]).buffer(2, cap_style=2)); half = max(delen(half), key=lambda w: w.area)
    for a, b, q in ((800.4, 804.4, half), (804.3, 808.6, Q), (808.5, 811.6, half), (811.5, 826.4, hol), (826.3, 829.4, half), (829.3, 833.6, Q), (833.5, 837.4, half)): balk(g, a, b, list(q.exterior.coords)[:-1])
    g.vlak((800.4, 1393, 837.4, 1399), 96, 0)
    # de doorsnede
    D = lambda V, m=N, d=14, u=7: plaatje(g, Polygon(V).buffer(0), d, u, m); D(vl((868.6, 1257), (883, 1243), (902, 1257.6), (902, 1370), (909.6, 1370), (909.6, 1389), (907, 1393.6), (894, 1393.6), [(893.6, 1391), (890, 1386.4), (884.6, 1384)], (884.6, 1349), (889.6, 1344), (889.6, 1318), (884.6, 1313), (884.6, 1311), (889.6, 1306), (889.6, 1281), (884.6, 1276), [(884.6, 1267), (882.6, 1263), (878, 1261.2)], (872, 1260.6))); D([(913.4, 1370), (1007, 1368.6), (1005, 1380), (1008, 1393.6), (916.4, 1393.6), (913.4, 1389)]); D([(884.6, 1370), (1005, 1370), (1005, 1383), (884.6, 1383)], N, 50, -26); D([(893.6, 1382.9), (1005, 1382.9), (1005, 1393.6), (893.6, 1393.6)], N, 50, -26); D([(993, 1393.6), (1008, 1393.6), (1006, 1420), (1010, 1450), (1008, 1490), (993, 1492)], N, 50, -11)
    B1, B2 = vloei([(897, 1400), (899, 1411), (905, 1423), (914, 1434), (926, 1441), (941, 1444)], 6), vloei([(941, 1444), (942, 1452), (946, 1463), (953, 1473), (962, 1481), (973, 1486), (986.4, 1488)], 6); B = Polygon([(897, 1393.6), *B1, *B2[1:], (993, 1488), (993, 1393.6)]); plaatje(g, B, 20, -13, N); band = unary_union([LineString(w).buffer(5.4, cap_style=2) for w in (B1, B2)]); plaatje(g, max(delen(B.difference(band)), key=lambda w: w.area), 6, -1, N); glad(g, lambda: [plaatje(g, q, 6, -4.4, N) for p in delen(B.intersection(band)) for q in stukken_(p)]); [lat(g, list(max(delen_l(LineString(w).parallel_offset(1.4, 'left')), key=lambda e: e.length).coords), 2.6, 2, -2) for w in (B1, B2)]
    g.vlak((902, 1258, 992.6, 1370), -38, 50); balk(g, 883, 992.6, [(-52, 1258), (-52, 1253), (-46, 1243), (-36, 1254), (-36, 1258)]); g.vlak((902, 1364, 992.6, 1370), -34, 44)


def fig_8(g):
    P = vl((363.6, 1337.6), (483.6, 1337.6), (483.6, 1454.6), (460, 1454.6), (460, 1443), (449.6, 1432), [(449.4, 1431), (447.6, 1423), (442, 1414), (434, 1408), (426, 1405.6)], (425, 1402.6), [(404, 1402.6), (396, 1400), (390, 1394), (387.2, 1386), (387, 1378)], (387, 1369), [(383.4, 1368.6), (381.8, 1365), (383.6, 1361.4)], [(382, 1360), (380.4, 1356.4), (377.6, 1356), (375.4, 1358.8), (372.6, 1358.6), (371.4, 1355.6), (372, 1351.4), (370.4, 1348), (367.6, 1348.4), (366, 1350)], (363.6, 1348)); q = Polygon(P).buffer(0); V = Polygon(vl((394, 1370), (460, 1370), (460, 1418), (454.6, 1424), [(454, 1424), (451, 1415), (445, 1407), (437, 1402), (430, 1400)], (430, 1396.4), [(406, 1396.4), (399.6, 1394), (395, 1388.6), (394, 1382)])).buffer(0)
    glad(g, lambda: [plaatje(g, w, 26, 0, N) for w in stukken_(q.difference(V), 24)]); plaatje(g, V, 18, 0, N); g.vlak((483.6, 1330, 486.6, 1490), 16, 16); kwart = Polygon(vl((460, 1454), [(460, 1445), (464, 1446), (467, 1449), (468.4, 1454)]))

    def zij():
        lat(g, [(383.6, 1364.8), (463.6, 1364.8), (463.6, 1416)], 7, 2.6, 13); lat(g, vloei([(390.4, 1370), (390.4, 1382), (392.6, 1391), (398.6, 1397.4), (406, 1399.4)], 5)+[(428, 1399.6)], 5.6, 2.4, 13); lat(g, vloei([(428, 1403), (436, 1405), (444, 1410.6), (449.6, 1419), (452, 1429)], 5), 4.6, 2.4, 13); g.vlak(kwart, 14.6, 1); g.vlak(kwart.buffer(-1.2), 15.6, 1)
    tweezijdig(g, 0, zij); gedraaid(g, 474.6, 0, [(13, 1454), [(9.6, 1459), (6.4, 1465), (5.4, 1471)], (7.6, 1471.6), [(8.6, 1473.6), (7.6, 1476)], (6, 1477), [(5.6, 1480), (2.6, 1485), (.3, 1488)]]); [rondom_as(g, 474.6, 0, a, lambda: steel(g, vloei([(474.6+r, y) for r, y in ((12.6, 1455), (9.8, 1459), (6.6, 1465), (5.6, 1470.6))], 4), 1.2, .9, 0, 1)) for a in (45, 135, 225, 315)]


def fig_9(g):
    """Een rijk gesneden balkonconsole van opzij."""
    omtrek(g, 62.6, 160, -18, 18, vl((-2, 1000), (-1, 1002), (-3.6, 1004), [(-3.4, 1005), (-1.6, 1007.6), (0, 1009.6)], (.6, 1013), (10.6, 1013.6), [(8, 1015.4), (4.6, 1017), (3, 1021)], (1, 1021.6), (1, 1026.6), (2.6, 1027.6), (2.6, 1030), (-2, 1031.4)), 0, 1); omtrek(g, 132, 160.6, -21, 21, vl((-2, 1000), (-1, 1002), (-3.6, 1004), [(-3.4, 1005), (-1.6, 1007.6), (0, 1009.6)], (.6, 1013)), 1, 0); [g.vlak((a, 977, b, 1000.4), u, 12) for a, b, u in ((135, 156.6, 14), (62.6, 69.6, 14))]; rand_(g, (135, 976, 156.6, 1000.2), [(0, 0), (0, 1.4), (2.4, 1.4), (3, 0)], 14, 1, N, 2)
    opvlak(g, [(62.6, 21.4, 1021), (161, 21.4, 1021), (161, 27, 1014.4), (62.6, 27, 1014.4)], lambda q, f: [(bloemblad(q, f((66+7.4*i, 27, 1014.4))[0], f((66, 27, 1014.4))[1], 8, 7, 180, 2, 0, .6), [bol(q, f((66+7.4*i+3.7, 21.4, 1021))[0], f((66, 21.4, 1020))[1], 1.2, 1.6, None, 0, 1.4)]) for i in range(13)]); [g.vlak((64+4.02*i, 1021.8, 66.4+4.02*i, 1026.4), 20.4, 0) for i in range(24)]
    A = Polygon(vl((62.6, 1031), (72, 1031), (72, 1109), [(69.6, 1111), (69.6, 1114), (66.6, 1118)], (62.6, 1121))); B = Polygon([(72, 1031), (110.6, 1031), (113, 1034), (113, 1066), (110, 1070), (72, 1070)]); E = Polygon(vl((110.6, 1031.2), (158, 1031.2), (155, 1036), [(155, 1036), (157, 1040), (156.4, 1046), (154, 1051.4)], [(153.4, 1051), (152, 1047.6), (148, 1046.8), (143, 1050), (136, 1056.6), (129, 1063), (122, 1066)], (112, 1066))); F = Polygon(vl((72, 1070), (109, 1070), [(110, 1072), (110.8, 1077), (109, 1082.6), (101, 1087.4), (92, 1090.4), (85, 1095.4), (83, 1099.6)], (82, 1105), (75, 1108), (72, 1109)))
    velden_ = [(box(77.4, 1035.4, 105.8, 1064.4), 'f9a', (78.6, 1036, 104.4, 1063.4)), (Polygon([(115, 1035.4), (143, 1035.4), (126, 1058), (122, 1064), (115, 1064)]), 'f9b', (115.4, 1035.6, 141, 1055)), (Polygon([(77, 1073), (106, 1073), (107, 1080), (96, 1084.6), (85, 1088), (79, 1094), (77, 1097)]), 'f9c', (77.4, 1073, 99, 1089))]; lijf = unary_union([A, B, E, F]).buffer(.05).buffer(-.05); gat = unary_union([v for v, _, _ in velden_]); glad(g, lambda: [plaatje(g, q, 24, 0, N) for p in delen(lijf.difference(gat)) for q in stukken_(p, 24)]); [plaatje(g, p.buffer(.6), 14, 0, N) for p in delen(gat)]
    W_ = {'f9a': ([(83.4, 1043.4, 5.2, -1, 0, [(91.4, 1058), (90, 1051)]), (99.6, 1043.4, 5.2, 1, 180, [(91.6, 1058), (93, 1051)])], [(91.5, 1044, 91.5, 1036.4, 4), (90, 1061.6, 81, 1052, 5), (90, 1062.6, 78.6, 1060.4, 5), (93, 1061.6, 102, 1052, 5), (93, 1062.6, 104.4, 1060.4, 5), (91.5, 1063, 91.5, 1050, 5), (88.6, 1049, 82, 1050.6, 3), (94.4, 1049, 101, 1050.6, 3), (85, 1037.6, 79, 1036.4, 3), (98, 1037.6, 104, 1036.4, 3)]),
          'f9b': ([(120.6, 1048, 4.2, 1, 180, [(121, 1055)]), (125, 1040.4, 4.2, 1, 200, [(118.4, 1046)]), (135, 1039.4, 3.4, 1, 180, [(128, 1044)])], [(125, 1050, 131.4, 1045.4, 4), (125, 1050, 126.6, 1055, 3), (124, 1048, 127, 1043.6, 3), (118, 1041, 116, 1036.6, 3)]),
          'f9c': ([(83, 1081.4, 4, -1, 0, [(79, 1090), (86, 1088)]), (94, 1077.6, 3.8, 1, 180, [(86.4, 1085)])], [(88, 1078, 86, 1073.6, 3), (79.4, 1077, 78, 1073.6, 3), (89, 1083, 98, 1083, 3.4), (80, 1089, 79, 1094, 3)])}
    for v, naam, _ in velden_:
        rand_(g, v, [(0, 0), (.4, 1), (1.4, 1), (2, 0), (2.4, -4.4)], 12, 1, N, 4); x0, y0, x1, y1 = v.bounds; K, L_ = W_[naam]
        veld(g, (x0+1.6, y0+1.6, x1-1.6, y1-1.6), 7, lambda k: ([k.streng([*vloei([*aan_, (q := spiraal(x, y, r_, s, h, 1.5))[0]], 5)[:-1], *q], 2, 4.4, .8) for x, y, r_, s, h, aan_ in K], [k.bol(x, y, 1.5, 1.5, 5) for x, y, *_ in K], [k.blad([(a, b_), (c_, d)], w, 4.6, .8, .9, .55, .2, 3) for a, b_, c_, d, w in L_], k.beperk(v.buffer(-1.7)) if naam != 'f9a' else None), .3)
    lat(g, [(72, 1031.6), (72, 1108)], 3, 2, 12); lat(g, [(74, 1069), (108, 1069), (111.6, 1065), (111.6, 1032)], 2.6, 1.8, 12); steel(g, vloei([(126, 1062.6), (134, 1055), (142, 1046), (150, 1041), (155, 1043), (153, 1049)], 5), 3.4, 2, 12); [bol(g, 126+4.6*i, 1061.6-4.3*i, 1.7, 1.7, None, 0, 1.6, 15) for i in range(5)]; steel(g, vloei([(106, 1083), (95, 1087), (86, 1090.6), (81, 1096), (80, 1101)], 5), 3, 2.6, 12); [bol(g, x, y, 1.4, 1.4, None, 0, 1.4, 14.6) for x, y in ((101, 1085), (95.6, 1087), (90, 1089), (85.4, 1091.4), (82, 1095))]
    for x, y in ((119.6, 1060), (103, 1077.6)): schijf(g, x, y, [(5.2, 0), (5, 1.4), (4.2, 1.6), (4, .6), (0, .6)], 11.4, N, 3); bloemknop(g, x, y, 3.8, 8, 12)
    schijf(g, 80.4, 1101.6, [(4, 0), (3.6, 2), (2, 2.6), (1.4, 1.4)], 12, N, 2); krul(g, 66, 1113, 3.6, 1, 0, 1.4, .3, None, 12)


def fig_10(g):
    x0, x1 = 710, 794.6; d = 34; omtrek(g, x0, x1, -d, d, [(9.4, 986), (9, 988.4), (4.6, 990.6), (4, 993.6), (0, 997.4), (0, 1000), (1.4, 1001.4), (0, 1003.6)], 0, 1); V = [(713, 1006, 728, 1068), (777, 1006, 792, 1068)]; M = (730.6, 1004, 775, 1070); g.vlak((x0, 1003, x1, 1071), d, d, N, [*V, (734.4, 1007.6, 771.4, 1067)]); g.vlak((x0, 1003, x1, 1071), d-4, d-4); [rand_(g, v, [(0, 0), (.6, -.6), (2, -2.6), (4, -2.6), (4.4, -4)], d, 1, N, 4-d) for v in V]; rand_(g, M, [(0, 0), (0, 2.4), (3, 2.4), (3.8, 0)], d, 1, N, 2); [kopvlakken(g, (a+4.6, 1010.6, b-4.6, 1063.6), ((a+b)/2, 1014), ((a+b)/2, 1060), d-4, 1.6) for a, _, b, _ in V]
    omtrek(g, x0, x1, -d, d, [(0, 1070), (1, 1073), (4.4, 1075), (4.4, 1079), (8.4, 1081), (14, 1083), (14, 1084.6), (9.4, 1088), (8, 1091.4), (3, 1092.6), (1.4, 1095), [(5, 1097.6), (7, 1102), (6, 1106), (1, 1110.6), (-6, 1113)]], 0, 1); b = [(710, 1112.6), (748, 1112.6), (742, 1116), (739, 1120), (738, 1124), (734, 1124), (733.6, 1128), (729, 1128), (729, 1131), (724, 1132), (720, 1139), (716, 1145), (715.6, 1148), (713, 1152), (711, 1158), (710.6, 1176), (710, 1176)]; plaatje(g, Polygon(b), 44, 0, N); [voeglijn(g, (710.4, y), (x, y), 22, .7) for x, y in ((733, 1127.6), (728, 1131.4))]


@blad(B_45, 'Erkers en balkons', (22, 6), 1555)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_1c, fig_2, fig_2b, fig_2c, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9, fig_10): f(g)
