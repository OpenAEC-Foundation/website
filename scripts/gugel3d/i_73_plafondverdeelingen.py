"""Gugel, plaat II.18: plafondverdelingen. Tweeentwintig plafonds van onderen gezien, van stucplafonds met perklijsten tot houten vakzolderingen, met bij 22 een zoldering die als een tentdak naar het midden oploopt.
Kleuren volgens Gugel: 11 heeft rode binten met een gouden meander, gele lijsten en donkerblauwe vakken, 16 verguld snijwerk op blauw. Fig. 3 komt volgens Gugel in stijl en uitvoering volkomen met 11 overeen en heeft daarom dezelfde kleuren, zonder het schilderwerk dat de plaat daar niet tekent. Wat als stuc te lezen is staat in wit, de overige in hout; de diepten zijn afgeleid."""
import copy
from i_59_verschillende_vloeren import *
from i_67_stuczolderingen import schilder, krimp, schijf, ronding, kom, bladen, sleutelrand, in_vlak
from i_71_vakzolderingen_renaissance import om_as, bocht, zolder, vakken, bodem, knopje, stippels, snijwerk, ster, bloem, raamlijst, daal, schuif, rustig

B_73 = '107L'
FIJN, STERK = 'r.4-1 k1.2-1.3', 'r.5-1.4 k1.6-1.7 o2.6-3 r.4-.5'                      # 1.6 breed en 2.3 diep; 5.1 breed en 6.6 diep
KROON_73 = 'r.4+1.6 k1.4+1.4 r.6+1 h4.6+3.6 r.6+1 r1.2'                                # 8.8 breed
BLAUW = 21
STAAF = 'k.9+1.4 r.8-1.4'                                                              # een smalle opgelegde lijst van 1.7 breed


def veelhoek(x, y, a, n=8):
    """Een regelmatige veelhoek met een zijde boven; a is de afstand van het midden tot een zijde."""
    R = a/math.cos(math.pi/n); return Polygon([(x+R*math.sin(math.pi/n*(2*i+1)), y-R*math.cos(math.pi/n*(2*i+1))) for i in range(n)])


def kader(g, p, u, L=STAAF, knip=None, mat=WIT): knip_rand(g, p, L, u, knip, mat)


def ring(g, x, y, r, U, b=2.2, h=1.8, hart=0, mat=WIT):
    """Een opgelegde ring; met `hart` staat er een gedraaide knop van die straal in het midden."""
    g.knop(x, y, r, [(0, .2), (0, h*.6), (b*.22, h*.92), (b*.5, h), (b*.78, h*.92), (b, h*.6), (b, .2)], U, mat); hart and knopje(g, x, y, hart, U+.1, h*1.2, mat)


def rozet_73(g, x, y, r, U, n=8, h=2.6, mat=WIT):
    """Een rozet met twee kransen bladeren binnen een ring."""
    ster(g, x, y, r, lambda q, a: np.maximum.reduce([kom(q, [(0, h), (r*.16, h*.94), (r*.22, .6), (r*.82, .5), (r*.86, h*.6), (r*.94, h*.7), (r, .4)]), bladen(q, a, n, r*.2, r*.82, h*.8, .84, 0, .5), bladen(q, a, n, r*.16, r*.5, h*1.05, .8, math.pi/n, .5)]), U, .42 if r < 14 else .5, mat)


def beschilderd(g, veld, ribben, b, U, L, eigen):
    """Een vakzoldering uit de hartlijnen van haar ribben, met rode binten, gele lijsten en donkerblauwe bodems. Geeft de bodems: [(vlak, hoogte, vak)]."""
    G = unary_union([w.buffer(b/2, join_style=2, cap_style=2, mitre_limit=4) for w in ribben]).buffer(.03, join_style=2).buffer(-.03, join_style=2); v = g.vorm(veld)
    cel = [rustig(Polygon(p.exterior), 3.).simplify(.03) for p in delen(v.difference(G)) if p.area > 20]; glad(g, lambda: g.vlak(v.difference(unary_union(cel)), U, 5, RO)); B = []
    for c in cel:
        for q, u in daal(g, c, eigen(c) or L, U, None, GE): bodem(g, q, u, None, BLAUW); B.append((q, u, c))
    return B


def om4(L, cx, cy): return om_as([Polygon(p) if isinstance(p, list) else box(*p) if isinstance(p, tuple) else p for p in L], cx, cy)


def om2(L, cx=None, cy=None): return om4(L, cx, cy)


def uniek(L):
    """Vlakken die bij het spiegelen op zichzelf vallen maar een keer."""
    uit = []
    for p in L:
        if all(p.centroid.distance(q.centroid) > .5 for q in uit): uit.append(p)
    return uit


def stuc(g, V, C, U=5., L=FIJN, eigen=None, K=None, mat=WIT, grond=WIT, kroon=KROON_73): B = vakken(g, V, uniek(C), U, L, K, mat, grond, eigen, 4); kroon and raamlijst(g, V, kroon, U, K, mat); return B


# ---- 1 tot en met 3: vierkante plafonds ----
def fig_1(g):
    X, Y, U = 244.4, 270.2, 6.; a, b, c, d = 131.2, 81.4, 15.8, 46.8; P = lambda x, y: (X+x, Y+y)
    R = [box(X-a, Y-132, X+a, Y+132).exterior]+om_as([[P(-b, -132), P(-b, 0)], [P(-a, -82), P(0, -82)], [P(-49, -82), P(-c, -46.4)], [P(-b, -50), P(-d, -c)], [P(0, -46.4), P(-c, -46.4), P(-c, -c), P(-d, -c), P(-d, 0)], [P(-c, -c), P(-10, -10)]], X, Y)
    V = box(X-a-2, Y-134, X+a+2, Y+134); lang = lambda q: min(abs(q.centroid.x-X), abs(q.centroid.y-Y)) < 1 and max(abs(q.centroid.x-X), abs(q.centroid.y-Y)) > 100; hoek = lambda q: abs(q.centroid.x-X) > 100 and abs(q.centroid.y-Y) > 100
    los = [(X+i*x, Y+j*y) for i in (-1, 1) for j in (-1, 1) for x, y in ((a, 132), (b, 132), (a, 82), (b, 82), (49, 82), (b, 50), (c, 46.4), (d, c))]
    B = zolder(g, V, [*R, Point(X, Y).buffer(14, 20).exterior], 4, U, 'r.3-1 k1-1 r.3-.6 r4.2 r.3-.8 k1-.8 r.3-.5', None, 0, eigen=lambda q: 'r.3-1 k1-1 r.3-.6 k1.2-1.2 r.4-.6' if hoek(q) or q.area < 1500 else 'r.3-1 k1-3.4' if lang(q) else None)
    for x, y in los: knopje(g, x, y, 2.6, U, 2)
    raamlijst(g, V, 'r.4+1.2 r3.2 r.4+1 r1.4 r.6-.6', U)
    for q, u, e in B:
        x, y = q.centroid.x, q.centroid.y
        if hoek(q):                                                    # in de hoekvakken een ronde schijf en vier driehoekjes op de verdiepte bodem
            g.knop(x, y, 16.6, 'r.3+1.6 k1.2+.8 r.3-.8 r1.6 r.3-.6 k1-.4', u, HOUT); w = q.bounds; h = krimp(q, 1.6).difference(schijf(x, y, 18.4)); [g.vlak(d, u+1, 0, HOUT) for d in delen(h) if d.area > 6]
        elif lang(q): vakken(g, q, [schijf(x, y, 18.6), *[d for d in delen(krimp(q, 2.4).difference(schijf(x, y, 23.4))) if d.area > 200]], u+2.2, 'r.3-.8 k1-1', None, HOUT, AHORN, None, 0)


def fig_2(g):
    U = 7.; K = box(427, 128, 678, 378); X, Y = 429.4, 377.; k = om4
    C = [Polygon(p) for p in ([(300, 159), (589, 159), (589, 173), (555, 173), (555, 208), (541, 208), (541, 173), (300, 173)], [(596, 159), (646, 159), (646, 208), (632, 208), (632, 173), (596, 173)], [(632, 215), (646, 215), (646, 460), (632, 460), (632, 264), (596, 264), (596, 250), (632, 250)])]
    zwik = Polygon([(300, 250), (541, 250), (541, 215), (555, 215), (555, 250), (589, 250), (589, 264), (555, 264), (555, 460), (300, 460)]).difference(schijf(X, Y, 105.4)); zwik = max(delen(zwik), key=lambda q: q.area); C += [zwik]
    zwaar = [box(300, 179.4, 534.6, 244.4), box(561, 179.4, 624.6, 245), box(561, 271, 624.6, 460)]; rond = schijf(X, Y, 98.4); V = box(200, 153, 654, 600)
    B = vakken(g, V, [*C, *zwaar, rond], U, FIJN, K, WIT, WIT, lambda q: STERK if q in zwaar else 'r.4-1 k1.4-1.4 r.4-.8 r10 r.4-1.6 k1.6-1.4 r.3-.6' if q is rond else None, 4)
    raamlijst(g, V, 'r.4+1.2 r1.6 r.4+1 k1.4+1.4 r3.2 r.4+1.4 h5+4.6 r.8+1 k3.6+3 r.4+.8 r3', U, K, WIT, 8)
    for a in np.arange(3, 91, 5.4):                                    # tandlijst in de rand van het ronde middenvak
        m, n = math.sin(math.radians(a)), -math.cos(math.radians(a)); q = Polygon([(X+m*r+n*h, Y+n*r-m*h) for r, h in ((86.4, -2.4), (94.6, -2.6), (94.6, 2.6), (86.4, 2.4))]); K.contains(q) and g.vlak(q, U-.9, 0, WIT)
    x, y = 592.8, 212.2; o = veelhoek(x, y, 26.4); u = U-6.6; rand_(g, o, 'r.3+1.6 k1.4+.9 r.4-1.1 r.5-.6', u, 1, WIT); g.vlak(krimp(o, 2.4), u+.8, 2, WIT); g.knop(x, y, 14.4, 'r.4+1.4 k1.4+.6 r.4-.8 k1.4-.6 r.6-.4', u+.8, WIT); rozet_73(g, x, y, 11, u+1, 14, 3.2)


def fig_3(g):
    """In de kleuren van fig. 11: rode binten, gele lijsten, donkerblauwe vakken en een gouden bladerkrans."""
    X, Y, U = 856, 268.2, 6.; O = lambda x, y, a=20.: veelhoek(x, y, a).exterior; P = lambda *v: box(X+v[0], Y+v[1], X+v[2], Y+v[3]).exterior; S = [((0, -121), (0, -103.6)), ((0, -63.6), (0, -48)), ((-84, -121), (-84, -103.6)), ((-64, -83.6), (-47, -83.6)), ((-84, -63.6), (-84, -47)), ((-121, -83.6), (-104, -83.6)), ((-121, 0), (-104, 0)), ((-64, 0), (-48, 0))]
    R = om_as([O(X-84, Y-83.6)]+[[(X+x, Y+y) for x, y in s] for s in S], X, Y)+om_as([P(-47, -103.6, 47, -63.6)], None, Y)+om_as([P(-104, -47, -64, 47)], X)+[P(-121, -121, 121, 121), Point(X, Y).buffer(48, 30).exterior]
    V = box(X-122.6, Y-122.6, X+122.6, Y+122.6); B = beschilderd(g, V, R, 3.2, U, 'r.4-1.4 k1.4-1.6 o2.4-3', lambda c: 'r.4-1.4 k1.4-1.6' if abs(c.centroid.x-X) > 97 and abs(c.centroid.y-Y) > 97 else None); raamlijst(g, V, 'r.4+1.4 k2.4+2 r.6+1 r2 r.4+1.2 o4+3.6 r.6+.8 k2+1.6 r3 r.6-.8', U, None, HOUT)
    for q, u, c in B:
        w, h = c.bounds[2]-c.bounds[0], c.bounds[3]-c.bounds[1]
        if abs(w-h) < 1 and w < 40 and abs(abs(c.centroid.x-X)-84) < 4: kader(g, veelhoek(c.centroid.x, c.centroid.y, 9.6), u-.4, 'k.9+1.8 r.8-1.8', mat=GE)
        elif c.area > 2900 and c.area < 3600: kader(g, krimp(c, 9), u-.4, 'k.9+1.8 r.8-1.8', mat=GE)
        elif abs(w-h) < 1 and w > 80 and c.distance(Point(X, Y)) < 1 and c.area < 8e3: f = lambda r, a: np.maximum.reduce([kom(r, [(0, .5), (14.6, .5), (15, 3), (16.4, 3.6), (17.6, 3), (18, 1.4), (20.4, 1.2), (20.6, 0)]), bladen(r, a, 20, 15.6, 25.4, 2.6, .92, 0, .55)]); ster(g, X, Y, 26, f, u, .5, KOPER)


# ---- 4 tot en met 10: kleine plafonds ----
def fig_4(g):
    Y, X, U = 500.8, 187.6, 4.; V = box(114, 451, 261.4, 550.6); w = Polygon([(144, 457), (184.2, 457), (184.2, 478), (163.4, 478), (163.4, 497.6), (144, 497.6)]); C = om4([w], X, Y)+[box(115.6, 452.6, 136, 549), box(172, 485.4, 203.2, 516.2), Polygon(ronding(250.6, Y, 5.8, n=30)[:-1])]+om4([(244.4, 456, 256.8, 469), (244.4, 473, 256.8, 490.4)], None, Y)
    B = stuc(g, V, C, U, eigen=lambda c: STERK if c.area < 1000 and abs(c.centroid.x-X) < 1 else None, kroon='r1.2+1.4 o3+2.8 r.8+1.2 r1'); g.vlak((137.4, 451, 138.8, 550.6), U+.8, 0, WIT); g.vlak((238.4, 451, 239.8, 550.6), U+.8, 0, WIT)
    u = next(u for q, u, c in B if abs(c.centroid.x-X) < 1); g.knop(X, Y, 10.2, 'r.3+2 k1.4+.8 r.4-.8 r1.4 k1-.8', u, WIT)
    for q, u, c in B: c.centroid.x > X and 700 < c.area < 1500 and kader(g, krimp(c, 5), u)


def fig_5(g):
    X, Y, U = 349.8, 500.6, 5.; V = box(304, 455, 395.6, 546.2); o = schijf(X, Y, 24.8); C = om4([max(delen(box(314.4, 465, 347, 497.6).difference(o)), key=lambda q: q.area)], X, Y); m = schijf(X, Y, 19.4); B = stuc(g, V, [*C, m], U, 'r.4-1.4 k1.3-1.4 h1.8-1.8', lambda c: STERK if c is m else None); rozet_73(g, X, Y, 8.4, U-6.6, 6)


def bloemvorm(X, Y, bx, by, rx, ry, dx, dy): return unary_union([box(X-bx, Y-by, X+bx, Y+by), *[schijf(X, Y+s*dy, ry) for s in (-1, 1)], *[schijf(X+s*dx, Y, rx) for s in (-1, 1)]]).buffer(.02, join_style=2)


def fig_6(g):
    X, Y, U = 550., 485.6, 5.; V = box(444, 419, 656, 552.2); m = unary_union([bloemvorm(X, Y, 24, 26, 10.6, 24, 36.4, 19.4), box(X-32, Y-19.4, X+32, Y+19.4)]); z = box(467, 466.6, 485.6, 504.6).union(schijf(487, Y, 10.6)); z2 = scale(z, -1, 1, origin=(X, Y))
    F = box(490.6, 442, 2*X-490.6, 2*Y-442).difference(unary_union([m, z, z2]).buffer(4, join_style=2)); C = [m, z, z2, *[q for q in delen(F) if q.area > 60]]; C += om4([[(447, 423), (468, 423), (486.6, 441.6), (486.6, 462), (467, 462), (447, 442)]], X, Y)+om2([[(477, 423), (2*X-477, 423), (2*X-491, 437.6), (491, 437.6)]], None, Y)+om2([[(447, 450), (463, 466), (463, 505.2), (447, 521.2)]], X)
    B = stuc(g, V, C, U, 'r.4-1.2 k1-1.2 h1.5-1.5', kroon='r1+1.4 o2.2+2 r.8+1')
    for q, u, c in B:
        x = c.centroid.x
        if x > 580 and c.bounds[3] < 490 and c.bounds[0] > 555 and c.bounds[2] < 612 or 612 < x < 630 and c.area < 1200 and abs(c.centroid.y-Y) < 2: snijwerk(g, f'6{round(x)}', [round(v) for v in c.bounds], u, krimp(q, .6), 1.6, 1.4, .8, .42, WIT)


def fig_7(g):
    X, Y, U = 726., 499.6, 4.; V = box(701, 449, 751, 550.2); o = veelhoek(X, Y, 20.4); C = om2([(705, 454, 747, 469.4)], X, Y)+[o]+om4([[(705, Y-21), (714.6, Y-21), (705, Y-11.4)]], X, Y); stuc(g, V, C, U, eigen=lambda c: STERK if c is o else None, kroon='r.9+1.4 o3+2.8 r.7+1 k1.6+1.2'); [g.vlak((701, y-1, 751, y+1), U+.9, 0, WIT) for y in (Y-26.4, Y+26.4)]


def fig_8(g):
    X, Y, U = 831.6, 532., 4.; V = box(806.6, 453.4, 856.6, 610.6); C = om4([(810.4, 457.4, 828, 478.4)], X, Y)+om2([(810.4, 484.4, 852.8, 504.4)], None, Y); r = [(X, Y-16), (X, Y+16), (X-16, Y), (X+16, Y)]; R = unary_union([schijf(X, Y, 19).difference(schijf(X, Y, 14.6)), *[schijf(*p, 6) for p in r]]); v = box(810.4, Y-21, 852.8, Y+21); C += delen(v.difference(R.buffer(.02)))+[schijf(*p, 3.4) for p in r]
    stuc(g, V, [c for c in C if c.area > 8], U, kroon='r4.4+1.2 o3+3 r.8+1.2 k1.8+1.2'); [g.vlak((806.6, y-.9, 856.6, y+.9), U+.8, 0, WIT) for s in (-1, 1) for y in (Y+s*50.6, Y+s*24.4)]


def pil(x, y, a, b, r):
    """Een langwerpig paneel met ronde einden die met een sprongetje aansluiten."""
    return unary_union([box(x-a, y-b, x+a, y+b), *[Point(x+s*a, y).buffer(b-r, 16).intersection(box(x+(0 if s > 0 else -99), y-99, x+(99 if s > 0 else 0), y+99)) for s in (-1, 1)]])


def fig_9(g):
    X, Y, U = 943.2, 532.6, 6.; V = box(911.6, 460, 974.8, 605.2); p = [pil(X, Y-s*58.6, 19, 11, 1.8) for s in (1, -1)]; o = schijf(X, Y, 28.6); h = om4([[(913, Y-32), (930, Y-32), (930, Y-31.4), (913, Y-16)]], X, Y); C = [*p, o]+delen(box(913.4, Y-30, 973, Y+30).difference(schijf(X, Y, 33)))
    B = stuc(g, V, [c for c in C if c.area > 8], U, eigen=lambda c: 'r.3-1 k1.2-1.4 r1.4 k1.6-2' if c in p else 'r.4-1.4 k1.6-1.7 o2.6-3 r.5-.8 k1.4-.9' if c is o else None, kroon='r1.1+1.4 k1.6+1.4 r3.8 o3.4+3.2 r.8+1.2 k2.2+1.6'); ring(g, X, Y, 9.4, U-8, 2.6, 2.2); [g.vlak((911.6, y-1.1, 974.8, y+1.1), U+1, 0, WIT) for y in (Y-37, Y+37)]


def fig_10(g):
    X, Y, U = 207.4, 664.6, 5.; V = box(119.4, 602, 2*X-119.4, 2*Y-602); m = bloemvorm(X, Y, 24.4, 24.4, 13, 13, 24, 24.6); s = m.buffer(6.4, join_style=2); q = max(delen(box(148.6, 606.4, X-2.6, Y-2.4).difference(s)), key=lambda c: c.area); C = [m]+om4([q, (124, 606.4, 144, 627)], X, Y)+om2([(124, 631.4, 144, 2*Y-631.4)], X)
    B = stuc(g, V, C, U, 'r.4-1.4 k1.2-1.4 h1.7-1.6', kroon='r1.2+1.4 o2.4+2.2 r3.2 k1.8+2 r.6'); [kader(g, krimp(c, 5), u) for q, u, c in B if c.centroid.x > 230]


# ---- 11: houten zoldering met geschilderde vakken ----
def fig_11(g):
    X, Y, U = 549., 798.8, 12.; x_, y_ = [172, 105.4, 38], [171.6, 105.6, 38]; b = 14.4; k = unary_union([box(X-31, Y-97.6, X+31, Y+97.6), box(X-97.8, Y-31.4, X+97.8, Y+31.4)]); V = box(X-179.4, Y-178.8, X+179.4, Y+178.8)
    acht = om4([(X-165, Y-164.6, X-45, Y-44.8)], X, Y); C = [k]+acht+om2([(X-31, Y-164.6, X+31, Y-112.8)], None, Y)+om2([(X-164.8, Y-31.4, X-112.6, Y+31.4)], X); geel = 'r.4-1.4 k2-2 r.4-1 o3.4-4 r.6-1'
    glad(g, lambda: g.vlak(V.difference(unary_union(C)), U, 6, RO)); vol = lambda q, u, m=BLAUW: g.vlak(q.buffer(.3, join_style=2), u, 6, m); B = []
    for c in C:
        if c in acht:                                                  # de achthoek ligt dieper dan de vier hoeken
            m = c.centroid; w = 'r.4-1.4 k1.6-1.6 r.3-.6'; q, u = daal(g, c, w, U, None, GE)[0]; o = veelhoek(m.x, m.y, 57.4); glad(g, lambda: g.vlak(q.buffer(.3, join_style=2).difference(o), u, 6, BLAUW)); (q2, v), = daal(g, o, 'r.4+1 k1.4+1 r.4-1 k2-2 r.4-1 o3.4-4 r.6-1', u, None, GE); vol(q2, v); B.append((q, u, q2, v, m))
            for d in delen(krimp(q, .2).difference(o.buffer(1.4, join_style=2))):
                if d.area > 40 and m.x > X: snijwerk(g, f'11h{round(d.centroid.x)}_{round(d.centroid.y)}', [round(e) for e in d.bounds], u, krimp(d, 1), 1.2, 1.2, .8, .42, WI)
            if m.x > X: snijwerk(g, f'11r{round(m.y)}', [round(m.x-46), round(m.y-46), round(m.x+46), round(m.y+46)], v, schijf(m.x, m.y, 46), 2, 1.6, .8, .45, WI, aan=.15)
            else: ring(g, m.x, m.y, 15.6, v, 2, 1.6, 4, KOPER)
        else:
            (q, u), = daal(g, c, geel, U, None, GE); vol(q, u); m = c.centroid
            if c is k: snijwerk(g, '11k', [round(e) for e in q.bounds], u, krimp(q, .8).difference(schijf(X, Y, 15)), 2, 1.6, .8, .45, WI, aan=.15); g.knop(X, Y, 14.4, 'r.4+2 k2+1.6 r.6-1.2 r5 r.4+1 k2+1.4 r1.6-.6', u, KOPER)
            else: ring(g, m.x, m.y, 9.4, u, 1.8, 1.6, 4.4, KOPER)
    # gouden meander en ringen op de binten
    kn = [(X+s*a, Y+t*c) for s in (-1, 1) for t in (-1, 1) for a, c in ((172, 171.6), (105.4, 171.6), (38, 171.6), (172, 105.6), (38, 105.6), (172, 38), (105.4, 38), (38, 38))]
    for x, y in kn: g.knop(x, y, 5.6, [(0, .3), (.3, 1.4), (1.2, 1.8), (2, 1.2), (2.4, .6), (3, .8), (3.6, 1.6), (5.6, 2)], U, KOPER)
    lijn = [((38, a), (38, c)) for a, c in ((-171.6, -105.6), (-105.6, -38), (38, 105.6), (105.6, 171.6))]+[((-38, a), (-38, c)) for a, c in ((-171.6, -105.6), (-105.6, -38), (38, 105.6), (105.6, 171.6))]+[((105.4, -38), (105.4, 38)), ((-105.4, -38), (-105.4, 38)), ((172, -171.6), (172, -105.6)), ((172, -105.6), (172, -38)), ((172, -38), (172, 38)), ((172, 38), (172, 105.6)), ((172, 105.6), (172, 171.6))]
    lijn += [((a, t*171.6), (c, t*171.6)) for t in (-1, 1) for a, c in ((-38, 38), (38, 105.4), (105.4, 172))]+[((-38, t*105.6), (38, t*105.6)) for t in (-1, 1)]+[((a, t*38), (c, t*38)) for t in (-1, 1) for a, c in ((-105.4, -38), (38, 105.4), (105.4, 172))]
    for p, q in lijn:
        l = math.dist(p, q); ex, ey = (q[0]-p[0])/l, (q[1]-p[1])/l; n = round((l-13)/8.6); m = sleutelrand(n, .28, lambda s, h: (X+p[0]+ex*(6.5+(l-13)*s)-ey*(3.8-7.6*h), Y+p[1]+ey*(6.5+(l-13)*s)+ex*(3.8-7.6*h)), 1.3); glad(g, lambda: [plaatje(g, e, 1.2, U+.4, KOPER) for d in delen(m) for e in stukken_(d)])
    raamlijst(g, V, 'r.4+1.4 r1 r.4+1.2 h9+9 r.6+1.4 r3 r.4+1.2 k3+2.6 r.6+1 r3 r.5-.8', U, None, HOUT)
    # eieren in de holle lijst, op de uitgewerkte helft
    ei = lambda h, x, y: (bol(h, x, y, 3.4, 4.2, hoog=2.6, uit=U+6.6, mat=GE), bol(h, x+5, y+.4, .8, 3.4, hoog=1.8, uit=U+6.6, mat=GE))
    for i in range(22): x = X-31+9.6*i; ei(g, x, Y-185.2); in_vlak(g, 0, 0, x, 2*Y-(Y-185.2), 180, lambda h: ei(h, 0, 0))
    for i in range(37): in_vlak(g, 0, 0, X+185.8, Y-174+9.66*i, 90, lambda h: ei(h, 0, 0))


# ---- 12 tot en met 15: perklijsten ----
def fig_12(g):
    X, Y, U = 891.6, 798.2, 4.; V = box(803, 664.6, 980.2, 931.8); bg = lambda r, dy: [box(X-r, Y-dy, X+r, Y+dy), schijf(X, Y-dy, r), schijf(X, Y+dy, r)]; binnen = unary_union([*bg(59.6, 52), box(820.4, Y-50, 2*X-820.4, Y+50)]).buffer(.02, join_style=2); buiten = unary_union([*bg(68, 52.6), box(812.4, Y-58, 2*X-812.4, Y+58)]).buffer(.02, join_style=2); F = box(812.4, 676, 2*X-812.4, 2*Y-676)
    glad(g, lambda: g.vlak(V.difference(F), U, 4, WIT)); (q, u), = daal(g, F, FIJN, U, None, WIT); bodem(g, q, u, None, WIT, 4); raamlijst(g, V, 'k1.6+1.8 r3.2 r.3+1 o3+2.8 r1.7+1', U, None, WIT)
    g_ = buiten.intersection(krimp(F, 1.7)); g_ = max(delen(g_), key=lambda e: e.area); P = lambda p, L, b: rand_(g, p, L, u, b, WIT); P(binnen, 'r.4+3 k1.6+1 r.4-.8 r2.4 r.4-1 o2.6-1.4 r.3-.4', 0)
    # de hoeken: een drie hoekig vakje met een rozet
    for s in (-1, 1):
        for t in (-1, 1): h = krimp(F, 6.6).intersection(box(X, 0, 2e3, Y-60)).difference(schijf(X, Y-52.6, 75)); h = max(delen(h), key=lambda e: e.area); h = scale(h, s, t, origin=(X, Y)); kader(g, h, u); rozet_73(g, X+s*62.4, Y+t*107, 7.6, u, 8, 2.4)
    # de rand met ringetjes en smalle paneeltjes
    x0, y0 = 807.6, 670.2; kx, ky = [x0, 841, 876, 907.2, 942, 2*X-x0], [y0, 702, 734.4, 766.4, 798.2, 830.4, 861.8, 893.6, 2*Y-y0]
    for y in (y0, 2*Y-y0):
        for a, b in zip(kx, kx[1:]): g.vlak((a+4.6, y-2, b-4.6, y+2), U+1, 0, WIT, klein=1) if not a < X < b else 0
    for x in (x0, 2*X-x0):
        for a, b in zip(ky, ky[1:]): g.vlak((x-2, a+4.6, x+2, b-4.6), U+1, 0, WIT)
    for x, y in {(x, y) for x in kx for y in (y0, 2*Y-y0)} | {(x, y) for x in (x0, 2*X-x0) for y in ky}: ring(g, x, y, 3, U, 1.1, 1.4)
    for t in (-1, 1):                                                  # een schildje met krullen boven en onder
        y = Y+t*122.2; bol(g, X, y, 4.4, 5.6, hoog=5, uit=U+2, mat=WIT); g.vlak(unary_union([scale(schijf(X, y, 6.6), 1, 1.2), *[schijf(X+s*6.4, y+e*5.4, 2.2) for s in (-1, 1) for e in (-1, 1)], Polygon([(X-10.6, y), (X-5, y-3), (X+5, y-3), (X+10.6, y), (X+5, y+3), (X-5, y+3)])]), U+2.4, 0, WIT); [g.lint(f'{X+s*2},{y-t*8} B{X+s*6},{y-t*5},{X+s*12},{y-t*10},{X+s*15},{y-t*15} B{X+s*17},{y-t*19},{X+s*12},{y-t*20},{X+s*11},{y-t*16}', 1.8, 1, 1.4, WIT, u+.6) for s in (-1, 1)]; bloemblad(g, X, y-t*9, 12, 4, 0 if t > 0 else 180, 2, u, 1, WIT)


def fig_13(g):
    X, Y, U = 207., 838.8, 5.; V = box(117, 781.4, 2*X-117, 2*Y-781.4); K4 = [(X, Y-44.6), (X, Y+44.6), (X-44.6, Y), (X+44.6, Y)]; F = box(122.4, 787, 2*X-122.4, 2*Y-787); zij = om2([(122.4, 809, 149, 2*Y-809)], X); S = unary_union([veelhoek(X, Y, 34.4), *[schijf(*p, 12.8) for p in K4], *[z.buffer(5, join_style=2) for z in zij]]); m = veelhoek(X, Y, 30)
    C = [q for q in delen(F.difference(S)) if q.area > 60]+zij+[m]; B = stuc(g, V, C, U, eigen=lambda c: STERK if c is m else None, kroon='r1.2+1.4 o2.4+2.2 r2.6 k1.8+2 r.6'); u = U-6.6; kader(g, veelhoek(X, Y, 23.4), u, 'r.3+1.2 k1.2+.8 r.4-.8 r.6-1.2'); [kader(g, krimp(z, 4.4), U-2.3) for z in zij]
    for x, y in K4: ring(g, x, y, 7.6, U, 1.8, 1.6, 3.4)


def fig_14(g):
    X, Y, U = 207.8, 982.8, 4.; V = box(154, 945.4, 2*X-154, 2*Y-945.4); r = om_as([Point(162.2, 953.4)], X, Y); e = Polygon([(X+36.4*math.cos(a), Y+20.2*math.sin(a)) for a in np.linspace(0, 2*math.pi, 65)[:-1]]); C = om2([(170.4, 949, 2*X-170.4, 958.4)], None, Y)+om2([(157.4, 961.6, 167, 2*Y-961.6)], X); ro = unary_union([schijf(p.x, p.y, 8.6) for p in r]); C = [c.difference(ro) for c in C]+[e]
    C += [q for q in delen(box(170.4, 961.6, 2*X-170.4, 2*Y-961.6).difference(Polygon([(X+(x-X)*1.05, Y+(y-Y)*1.09) for x, y in e.exterior.coords]))) if q.area > 9]; stuc(g, V, C, U, eigen=lambda c: 'r.4-1.4 k1.2-1.4 h1.7-1.6' if c is e else 'r.3-.8 r.2-1.6' if c.area < 160 else None, kroon='r.9+1.4 o2.4+2.2 r.7+1 k1.6+1.2'); [ring(g, p.x, p.y, 5.8, U, 1.6, 1.6) for p in r]


def fig_15(g):
    X, Y, U = 147., 1132.4, 4.; V = box(95.4, 1073, 2*X-95.4, 2*Y-1073); trap = lambda a, b, d: unary_union([box(X-a, Y-b+d, X+a, Y+b-d), box(X-a+d, Y-b, X+a-d, Y+b)]); m = trap(33.6, 40, 9); C = om4([(99, 1077.6, 112, 1090.6)], X, Y)+om2([(123, 1079.6, 2*X-123, 1086.4)], None, Y)+om2([(100, 1102, 107.4, 2*Y-1102)], X)+[m]
    B = stuc(g, V, C, U, eigen=lambda c: 'r.3-.9 k1.2-1.4 r4.4 k1.4-1.8' if c is m else None, kroon='r1.1+1.4 o2.9+2.8 r.8+1 k2.2+1.6'); ring(g, X, Y, 13.4, U-4.2, 2.6, 2.4); [kader(g, q, U, 'r.2+.8 k.8+.5 r.2-1.3') for q in om4([(95.8, 1073.4, 117, 1094.6)], X, Y)]


# ---- 16: vergulde rozetten in ronde vakken ----
def fig_16(g):
    X, Y, d = [167.6, 285.2], [1293.2, 1410.4], 117.4; U = 6.; L = 'r.4-1.4 k2+1 k2-1 r.4-1.2 r3.4 r.4+1 k1.6+.8 k1.6-.8 r.4-1.6'; S = [(X[0]-58.7+d*i, 1351.8) for i in range(3)]+[(X[0]-58.7+d*i, 1351.8+d) for i in range(3)]; onder = box(0, 0, 2e3, 1470)
    zwik = lambda x, y, r=63.2: max(delen(box(x-58, y-58, x+58, y+58).difference(unary_union([schijf(x+i*58.7, y+j*58.7, r) for i in (-1, 1) for j in (-1, 1)]))), key=lambda q: q.area).intersection(onder)
    G = unary_union([schijf(x, y, 58.6) for x in X for y in Y]+[zwik(*s, 60).buffer(1.6) for s in S]).buffer(2).buffer(-2).intersection(onder); schijven = [schijf(x, y, 50.4) for x in X for y in Y]; Z = [zwik(*s) for s in S]; Z = [max(delen(z), key=lambda q: q.area) for z in Z]
    glad(g, lambda: g.vlak(G.difference(unary_union(schijven+Z)), U, 6, HOUT))
    for (x, y), z in zip(S, Z):
        for q, u in daal(g, z, 'r.4-1.2 k1.2-1.6', U, onder, KOPER): bodem(g, q, u, onder, BLAUW)
        r = lambda h, a: np.maximum.reduce([kom(h, [(0, 3), (2.6, 2.6), (3.4, 0)]), bladen(h, a, 4, 2.6, 19, 2.4, .5, 0, .6), bladen(h, a, 4, 2.6, 12, 2, .7, math.pi/4, .6)]); k = Klei((x-25, y-25, x+25, y+25), .5); h, a = np.hypot(k.X-x, k.Y-y), np.arctan2(k.X-x, y-k.Y); k.h = r(h, a); k.h[k.h < .3] = 0; k.beperk(krimp(z, 2).intersection(onder)); k.klaar(g, U-2.8, KOPER, .3, None, 1, 6)
    for i, x in enumerate(X):
        for j, y in enumerate(Y):
            c = schijf(x, y, 50.4); (q, u), = daal(g, c, L, U, None, KOPER); bodem(g, q, u, None, BLAUW)
            if j: vulling_16(g, x, y, u, U)
            else: ring(g, x, y, 15.4, u, 1.8, 1.6, 5.4, KOPER)
    def halve(x, y): k = Klei((x-8, y-8, x+8, y+8), .4); r = np.hypot(k.X-x, k.Y-y); k.h = kom(r, [(0, 4), (3, 3.6), (4, 1.4), (5.4, 1.4), (6, 2), (7.2, 1.4), (7.4, 0)]); k.h[k.h < .3] = 0; k.beperk(onder); k.klaar(g, U+.4, KOPER, .3, None, 1, 6)
    for x, y in [(X[0]-58.7+d*i, Y[j]) for i in range(3) for j in (0, 1)]+[(x, y) for x in X for y in (Y[0]-58.7, 1351.8, 1351.8+d)]: g.vlak(schijf(x, y, 8.4).intersection(onder), U+.4, 4, HOUT); knopje(g, x, y, 7.4, U+.4, 4, KOPER) if y < 1460 else halve(x, y)


def vulling_16(g, x, y, u, U):
    """Het snijwerk van een rond vak: een rozet binnen een parelrand, het krullende loofwerk van de plaat eromheen en een bladrand op de omlijsting."""
    ster(g, x, y, 15.4, lambda r, a: np.maximum.reduce([kom(r, [(0, 7), (2.4, 6.6), (3, 4), (11, 2.6), (12.4, 1), (12.8, 3), (15, 3), (15.4, 0)]), bladen(r, a, 12, 3, 12.4, 4.4, .84, 0, .5), bladen(r, a, 8, 2.6, 8, 5.4, .8, math.pi/8, .5)]), u, .5, KOPER)
    snijwerk(g, f'16{round(x)}', [round(x-38), round(y-38), round(x+38), round(y+38)], u, schijf(x, y, 37).difference(schijf(x, y, 16.2)), 3.4, 1.8, .8, .42, KOPER, aan=.2)
    for i in range(48): a = 7.5*i; bloemblad(g, x+43.6*math.sin(math.radians(a)), y-43.6*math.cos(math.radians(a)), 5.6, 4, a, 1.6, U-1.6, 1, KOPER)
    for i in range(72): a = math.radians(5*i); bol(g, x+54.4*math.sin(a), y-54.4*math.cos(a), 1.2, 1.2, hoog=1.2, uit=U, mat=KOPER)


# ---- 17: Duitse renaissance, met de draad van het hout om en om ----
def delen_17(g, v, u, staand, stap=7.4):
    """Losse zolderdelen in een vak, met een smalle naad ertussen; `staand` geeft de richting van de draad."""
    x0, y0, x1, y1 = v.bounds; a, b = (x0, x1) if staand else (y0, y1); n = max(1, round((b-a)/stap)); e = (b-a)/n
    for i in range(n):
        p, q = a+i*e+(.25 if i else -.2), a+(i+1)*e-(.25 if i < n-1 else -.2); s = box(p, y0-1, q, y1+1) if staand else box(x0-1, p, x1+1, q); [g.vlak(d, u, 3, AHORN, klein=.5) for d in delen(s.intersection(v.buffer(.2, join_style=2))) if d.area > 1]


def fig_17(g):
    X, Y, U = 549.8, 1169.4, 7.; L = 'r.3-1 k1.4-1.5 r.3-.6 o2-2.4 r.4-.6'; V = Polygon([(410.4, 1031.6), (2*X-410.4, 1031.6), (2*X-410.4, 1307.2), (508.8, 1307.2), (508.8, 1398.2), (410.4, 1398.2)]); C = []
    hoek = om4([(415, 1034.6, 473, 1091.4)], X, Y); L1 = [(477.4, 1034.6), (536.4, 1034.6), (536.4, 1063), (504.4, 1063), (504.4, 1091.4), (477.4, 1091.4)]; L2 = [(415, 1096.2), (473, 1096.2), (473, 1122), (445, 1122), (445, 1152), (415, 1152)]; L3 = [(477.4, 1096.2), (535.4, 1096.2), (535.4, 1122.6), (505.4, 1122.6), (505.4, 1152), (477.4, 1152)]; win = om4([L1, L2, L3], X, Y)
    kr = om2([unary_union([box(X-9.4, 1034.6, X+9.4, 1122.6), box(509.4, 1067.6, 2*X-509.4, 1091)]).buffer(.02, join_style=2)], None, Y)+om2([unary_union([box(415, 1156.4, 501.8, 2*Y-1156.4), box(449.6, 1126.6, 473.4, 2*Y-1126.6)]).buffer(.02, join_style=2)], X)
    S = [(X, Y, 41.6), (459.6, 1351.4, 43)]; ruit = []; tri = []
    for x, y, a in S: r = a-1.6; ruit.append(Polygon([(x, y-r), (x+r, y), (x, y+r), (x-r, y)])); tri += om_as([Polygon([(x-a, y-a), (x-6.4, y-a), (x-a, y-6.4)])], x, y)
    C = hoek+win+kr+ruit+tri; glad(g, lambda: g.vlak(V.difference(unary_union(C)), U, 5, HOUT)); raamlijst(g, V, 'r.4+1.2 r1 r.4+1 k1.6+1.4 r1.6', U, None, HOUT)
    for c in C:
        x, y = c.centroid.x, c.centroid.y; x0, y0, x1, y1 = c.bounds
        for q, u in daal(g, c, L, U, None, HOUT):
            if c in win:                                               # winkelhaken: de draad verspringt over de verstekhoek
                boven = y < Y; b = q.bounds; bx = b[0] if c.contains(Point(x0+4, (y0+y1)/2+(12 if boven else -12))) else b[2]; by = b[1] if boven else b[3]; s = 200 if bx == b[0] else -200; t = 200 if boven else -200; lig = Polygon([(bx-s*.01, by-t*.01), (bx+s, by+t), (bx+s, by-t*.01)]); delen_17(g, q.intersection(lig), u, 0); delen_17(g, q.difference(lig), u, 1)
            elif c in kr:
                m = box(-9e3, *((1067.6, 9e3, 1091) if abs(x-X) < 1 and y < Y else (2*Y-1091, 9e3, 2*Y-1067.6) if abs(x-X) < 1 else (1156.4, 9e3, 2*Y-1156.4))); delen_17(g, q.intersection(m), u, 0); delen_17(g, q.difference(m), u, 1)
            else: delen_17(g, q, u, c in hoek or c in ruit)
        if c in kr: xx, yy = (X, 1079.2 if y < Y else 2*Y-1079.2) if abs(x-X) < 1 else (461.6 if x < X else 2*X-461.6, Y); rozet_73(g, xx, yy, 6.4, U-6, 8, 3, HOUT)
        elif c in hoek and x > X: rozet_73(g, x, y, 6.4, U-6, 8, 3, HOUT)
    for (x, y, a), r in zip(S, (Polygon([(X, Y-19), (X+19, Y), (X, Y+19), (X-19, Y)]), box(443.6, 1335.4, 475.6, 1367.4))): u = U-6; rand_(g, r, 'r.3+1.6 k1.6+1.2 r.4-1 r1 r.4-1 k1.2-1 r.3-.4', u, 1, HOUT); rozet_73(g, x, y, 7, u-.4, 8, 3, HOUT)


# ---- 18 tot en met 21 ----
def fig_18(g):
    X, Y, U = 625., 1412.6, 5.; D = lambda x, y, r=13.4: Polygon([(x, y-r), (x+r, y), (x, y+r), (x-r, y)]).exterior; a, b = 53.4, 38.2
    R = [box(X-a, Y-54, X+a, Y+54).exterior, box(X-23, Y-23, X+23, Y+23).exterior, Point(X, Y).buffer(17, 24).exterior]+om_as([D(X-b, Y)], X)+om_as([D(X, Y-b)], None, Y)+om_as([[(X-b, Y-54), (X-b, Y-13.4)], [(X-a, Y-b), (X-13.4, Y-b)], [(X, Y-54), (X, Y-b-13.4)], [(X, Y-b+13.4), (X, Y-17)], [(X-a, Y), (X-b-13.4, Y)], [(X-b+13.4, Y), (X-17, Y)]], X, Y)
    V = box(X-a-1.2, Y-55.2, X+a+1.2, Y+55.2); zolder(g, V, R, 2.2, U, 'r.4-1.4 h1.6-2', None, klein=8); raamlijst(g, V, 'r.8+1.6 o3+2.8 r.8+1.2 r1.8', U, None, HOUT)
    for x, y in ((X-b, Y), (X+b, Y), (X, Y-b), (X, Y+b)): ring(g, x, y, 5, U-3.4, 1.2, 1.4, mat=HOUT)
    ring(g, X, Y, 8.4, U-3.4, 3.2, 2.6, mat=HOUT)


def fig_19(g):
    X, Y, U = 781.4, 1132., 4.; V = box(731, 1053.4, 2*X-731, 2*Y-1053.4); F = box(745, 1067.6, 2*X-745, 2*Y-1067.6); x0, y0 = 738.4, 1060.6; kn = [(X+s*15.6, y) for s in (-1, 1) for y in (y0, 2*Y-y0)]+[(x, y) for x in (x0, 2*X-x0) for y in (1088.4, 1132, 1175.6)]; band = V.difference(F); strook = krimp(V, 3.6).difference(F.buffer(3.6, join_style=2)).difference(unary_union([schijf(*p, 6.4) for p in kn]))
    C = [F]+[q for q in delen(strook) if q.area > 10]; B = stuc(g, V, C, U, 'r.2-.7 k.7-.7', lambda c: 'r.4-1.4 k1.4-1.5 h1.8-1.8' if c is F else None, kroon='r1+1.4 k1.4+1.4 r.4+1 r5.2'); [ring(g, *p, 5.2, U, 1.6, 1.8, 0 if p[1] < 1100 else 2) for p in kn]
    for q, u, c in B:
        if c is not F and c.bounds[3] > 1140: snijwerk(g, f'19{round(c.centroid.x)}_{round(c.centroid.y)}', [round(e) for e in c.bounds], u, krimp(q, .2), 1.4, .9, .2, .36, WIT, wit=1, aan=.1)
    ring(g, X, 1109.8, 9, U-4.7, 2.8, 2.2); rozet_73(g, X, 1154, 9, U-4.7, 8, 2.6)


def fig_20(g):
    X, U = 946.6, 5.; V = box(886.6, 978, 2*X-886.6, 1200); s = om_as([box(890.6, y, 899, y+7) for y in (983, 1034.6, 1135.6, 1188)]+[box(903.4, y, 944.4, y+7) for y in (983, 1034.6, 1135.6, 1188)]+[box(890.6, a, 899, b) for a, b in ((994, 1030.4), (1046, 1130.6), (1147, 1184))], X); P = [box(903.4, 994, 2*X-903.4, 1030.4), box(903.4, 1147, 2*X-903.4, 1184)]; o = schijf(X, 1088.2, 41.4); W = [q for q in delen(box(903.4, 1046, 2*X-903.4, 1130.6).difference(schijf(X, 1088.2, 45))) if q.area > 9]
    B = stuc(g, V, [*s, *P, o, *W], U, eigen=lambda c: 'r.4-1.4 k1.3-1.5 h2-2' if c in P else 'r.4-1.4 k1.6-1.5 r4 r.4-.6 k1.2-1.4' if c is o else None, kroon='k1.6+2 r1.4+1 h7.8+7.4 r.6+1 k2+1.6 r2')
    for q, u, c in B:
        if c in W and c.bounds[3] > 1100: snijwerk(g, f'20{round(c.centroid.x)}', [round(e) for e in c.bounds], u, krimp(q, .2), 1.4, .9, .2, .36, WIT, wit=1, aan=.1)
    ring(g, X, 1012.2, 10, U-4.9, 2.4, 2.2); rozet_73(g, X, 1088.2, 15, U-4.9, 8, 3.6); rozet_73(g, X, 1163.6, 10, U-4.9, 6, 2.8)
    for x in (888.6, 901.2, 974, 2*X-974, 2*X-901.2, 2*X-888.6, X):
        for y in (1133.2, 1145, 1186, 1197.8): knopje(g, x, y, 1.8, U, 1.4, WIT)
    # de klossen in de holle kroonlijst, linksonder uitgewerkt
    for i in range(12): g.vlak((876.4, 1092+8.8*i, 884, 1096.6+8.8*i), U+10.4, 0, WIT)
    for i in range(7): g.vlak((888+8.8*i, 1202.6, 892.6+8.8*i, 1210), U+10.4, 0, WIT)
    # de penanten van de muren tussen vensters en deuren, doorgesneden
    for a, b in ((961.4, 991), (1034, 1066.4), (1110, 1142), (1188, 1216.4)):
        for x0, x1 in ((863, 869), (2*X-869, 2*X-863)): g.vlak((x0, a, x1, b), U+19, 6, BAK)
    g.vlak(box(869, 961.4, 2*X-869, 1216.4).difference(box(870.4, 962.6, 2*X-870.4, 1215.2)), U+15.4, 4, WIT)


def fig_21(g):
    X, Y, U = 868.8, 1423.4, 9.; K = box(741, 1262.6, 999.6, 1463); stad = lambda x, y, r, h: unary_union([Point(x, y-h).buffer(r, 24), Point(x, y+h).buffer(r, 24), box(x-r, y-h, x+r, y+h)]).exterior; x0 = 754.4
    R = om_as([stad(795, 1330.4, 22, 11.4), [(795, 1276), (795, 1297)], [(x0, 1330.4), (773, 1330.4)], [(817, 1330.4), (836.4, 1330.4)], [(795, 1363.8), (795, 1390.6)], box(774.6, 1390.6, 815.4, 2*Y-1390.6).exterior, [(x0, Y), (774.6, Y)], [(815.4, Y), (833.4, Y)]], X)+[box(836.4, 1297.4, 2*X-836.4, 1363.4).exterior, veelhoek(X, Y, 35.4).exterior, [(X, 1276), (X, 1297.4)], [(X, 1363.4), (X, 1388)], [(x0, 1900), (x0, 1276), (2*X-x0, 1276), (2*X-x0, 1900)]]
    V = box(x0-3.4, 1272.6, 2*X-x0+3.4, 1800); vier = [Point(p) for p in ((795, 1330), (2*X-795, 1330), (X, 1330), (X, Y), (795, Y), (2*X-795, Y))]; L = 'r.3-1.2 k1.6-1.7 r.3-.8 o2.4-3 r.4-.6'; los = [(795, 1457), (2*X-795, 1457)]; B = zolder(g, V, [w for w in R], 7, U, L, K, 2.6, 2, eigen=lambda c: L+' r.6 r.3-1.4 k1.4-1.4 r.4-1' if any(c.contains(p) for p in vier) else None)
    raamlijst(g, V, 'r.4+1.2 k1.4+1.2 r.4+.8 r7.6 r.4+1', U, K, HOUT)
    for q, u, c in B:
        if any(c.contains(p) for p in vier): schilder(g, f'21{round(c.centroid.x)}_{round(c.bounds[1])}', [round(v) for v in q.intersection(K).bounds], u, krimp(q, 1.4), BR, g.k, niveau=.7, klein=.4)
        else:                                                          # de tussenvakken zijn met sterren bezet
            for x, y in ((765, 1304), (825, 1304), (825, 1376), (765, 1376), (854, 1290), (912.6, 1304), (912.6, 1376), (972.6, 1304), (972.6, 1376), (883.6, 1290), (854, 1376), (883.6, 1376)):
                if krimp(q, 1).contains(Point(x, y)): ster(g, x, y, 4.6, lambda r, a: np.maximum(bladen(r, a, 8, .2, 4.4, 1.6, .7, 0, .8), kom(r, [(0, 2), (1, 1.6), (1.4, 0)])), u, .36, KOPER)
    for i in range(25): bloemblad(g, 746+10*i-1, 1267, 7, 4, 90, 1.6, U+4.4, 1, HOUT)
    for i in range(19): [bloemblad(g, x, 1274+10*i, 7, 4, 180, 1.6, U+4.4, 1, HOUT) for x in (745.4, 2*X-745.4)]


# ---- 22: een zoldering als een tentdak, met acht schilden ----
def fig_22(g):
    X, Y, U, k = 307., 1128.2, 6., .34; a0, R0 = 55.4, 60.; z = lambda r: k*(a0-r)                                    # zoveel hoger ligt het schild op r van het midden
    # een schild, met de voet onder: v loopt van het midden naar buiten
    t = math.tan(math.pi/8); r0, r1 = 20., a0; w = Bouw(); w.X = 9e3; h = Gevel(w, 0); P = lambda r, d=0: (r*t+d, -r); c = Polygon([P(r0, 0), P(r1, 0), (-P(r1)[0], -r1), (-P(r0)[0], -r0)]); vak = Polygon([(r0*t-1.4+.6, -r0-1.8), (r1*t-1.9, -r1+2), (-r1*t+1.9, -r1+2), (-r0*t+.8, -r0-1.8)]); h.vlak(c.difference(vak), U, 4, WIT)
    (q, u), = daal(h, vak, 'r.3-1 k1-1 r.3-.6 h1-1 r.3-.4', U, None, WIT); bodem(h, q, u, None, WIT, 4); rand_(h, krimp(q, 2), 'r.2+.8 k.8+.5 r.2-1.3', u, 1, WIT); ring(h, 0, -40.6, 7.6, u, 1.4, 1.6, 3); h.vlak(LineString([(r0*t, -r0), (r1*t, -r1)]).buffer(1.1, cap_style=2), U+1.2, 2, WIT)
    for i in range(8):                                                 # kantelen om de voet en daarna om het midden draaien
        a = math.radians(45*i); s, co = math.sin(a), math.cos(a); g.b.d.append({'g': copy.deepcopy(w.d), 'm': [round(co, 5), 0, round(s, 5), X, 0, 1, round(-k, 5), round(k*a0, 2), round(-s, 5), 0, round(co, 5), round(g.H-Y, 2)]}); b = math.radians(45*i+22.5)
        for R, m in ((R0-.6, 2.4), (r0/math.cos(math.pi/8), 1.8)): knopje(g, X+R*math.sin(b), Y-R*math.cos(b), m, U-z(R*math.cos(math.pi/8))+1.2, 1.8, WIT)
    # het midden: een achtkant met ringen, zo hoog als de schilden daar zijn
    m = veelhoek(X, Y, r0+.4); v = U-z(r0); g.vlak(m, v, 4, WIT); ring(g, X, Y, 16.6, v, 2, 2); ring(g, X, Y, 12, v, 1.6, 1.8); ring(g, X, Y, 6.6, v, 2, 2.4, 3)
    # de lijst op zware klossen, en de muur doorgesneden
    A = lambda r: veelhoek(X, Y, r); rand_(g, A(a0), 'k1.6+2 r2.2+1 o3.4+3.4 r.6+1.2', U, 0, WIT, 9); u = U+7.6; g.vlak(A(70.4).difference(A(63.2)), u, 9, WIT)
    for i in range(8):
        for j in range(-4, 5): in_vlak(g, 0, 0, X, Y, 45*i, lambda h, j=j: h.vlak((5.7*j-1.7+0, -70.6, 5.7*j+1.7, -65.4), u+5, -1, WIT))
    muur = A(78); glad(g, lambda: g.vlak(muur.difference(A(70.2)), u+8, 9, BAK))


@blad(B_73, 'Plafondverdeelingen', (12, -58), 1568, ligt=-1)
def _(b, H):
    g = Gevel(b, H, B_73)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9, fig_10, fig_11, fig_12, fig_13, fig_14, fig_15, fig_16, fig_17, fig_18, fig_19, fig_20, fig_21, fig_22): f(g)
