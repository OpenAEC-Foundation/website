"""Gugel, plaat V.14: marquisen, glazen luifels op ijzeren consoles."""
from i_48_trapleuningen import *

B_49 = '082L'
W_49 = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0]


def strook_49(p, q, a, b):
    """De band langs de lijn p-q tussen a en b mm eronder (haaks gemeten)."""
    l = math.dist(p, q); n = (-(q[1]-p[1])/l, (q[0]-p[0])/l); n = n if n[1] > 0 else (-n[0], -n[1]); f = lambda r, d: (r[0]+n[0]*d, r[1]+n[1]*d); return [f(p, a), f(q, a), f(q, b), f(p, b)]


def lood_49(p, q, a, b):
    """Als `strook_49`, met lood- en waterpasse maten: de einden zijn te lood gesneden."""
    return [(p[0], p[1]+a), (q[0], q[1]+a), (q[0], q[1]+b), (p[0], p[1]+b)]


def door_49(g, v, voor, achter, mat=STAAL):
    """Een lichaam dat dwars op de tekening doorloopt, van `voor` tot `achter` (afstand voor het vlak)."""
    g.vlak(v, voor, -achter, mat)


def lijf_49(w, b):
    """Een dunne plaat langs een gebroken lijn, als vlak."""
    return LineString(w).buffer(b/2, cap_style=2, join_style=2)


def zet_49(g, m, doe):
    """Teken `doe` en zet elk onderdeel met de matrix m neer."""
    i = len(g.b.d); doe(); g.b.d[i:] = [{'g': [w], 'm': list(m)} for w in g.b.d[i:]]


def profiel_49(g, x0, x1, P, mat=STAAL):
    """Een staaf evenwijdig aan den gevel met de doorsnede P = [(uit, y)…]."""
    g.zet(mat, 1, x0, x1, [round(v, 2) for u, y in P for v in (-u, g.H-y)])


def nagels_49(g, P, u, r=1.1):
    """Klinknagels met een bolle kop."""
    for x, y in P: bol(g, x, y, r, r, hoog=r*.9, uit=u, mat=STAAL)


def op_49(p, q, n, d=0, a=.5):
    """n punten op gelijke afstand op de lijn p-q, d mm eronder."""
    (x0, y0), (x1, y1), *_ = strook_49(p, q, d, d+1); return [(x0+(x1-x0)*(i+a)/n, y0+(y1-y0)*(i+a)/n) for i in range(n)]


# figuur 1: de marquise met het gebogen glazen dak
KAM_1 = [(0, 44.5), (5.5, 37.5), (10.5, 33.5), (7, 31), (5, 27.5), (5.2, 22.6)]


def kam_1(g, f, reeks, s0, s1, onder, begin, eind, u, d=3):
    """De bekroning van gegoten ijzer: per steek een kruis, golvende bladen, bollen en een knop. `f(s, h)` legt de kam op zijn plaats."""
    golf = [(-39, 15.5), *vloei([(-30.5, 17.5), (-23, 22), (-15.5, 26.5), (-9.6, 26.2), (-5.2, 22.6)], 5)]; top = [*begin]
    for s in reeks:
        w = [*golf, *[(-x, h) for x, h in KAM_1[::-1]][1:-1], *KAM_1, *[(-x, h) for x, h in golf[::-1]][1:]]; top += [(s+x, h) for x, h in w]
    top += [*eind]; n = 40; rand = [(s1+(s0-s1)*i/n, onder) for i in range(n+1)]; g.vlak([f(*p) for p in top+rand], u, d-u, STAAL)
    for s in reeks:
        x, y = f(s, 11.5); bol(g, x, y, 5, 5, hoog=4.4, uit=u, mat=STAAL); [bol(g, *f(s+k*11, 17.6), 4, 3, hoog=2.2, uit=u, mat=STAAL) for k in (-1, 1)]
        for a, b, r in ((-4, 36, 1.7), (4, 36, 1.7), (0, 39.6, 1.7)): bol(g, *f(s+a, b), r, r, hoog=1, uit=u, mat=STAAL)
    for s in sorted({s+k*39 for s in reeks for k in (-1, 1)}):
        if not s0-2 <= s <= s1+2: continue
        g.vlak([f(s+a, b) for a, b in ((-12.4, 22.6), (-8, 24.6), (8, 24.6), (12.4, 22.6), (8, 20.4), (5.6, 16.4), (-5.6, 16.4), (-8, 20.4))], u+3, 1-u, STAAL); g.vlak([f(s+a, b) for a, b in ((-8, 24.6), (-7, 27.4), (7, 27.4), (8, 24.6))], u+4, 1-u, STAAL)
        nokkop(g, [f(s+a, b) for a, b in ((-5, 10), (0, 15.4), (5, 10), (0, 4.6))], f(s-.2, 10), f(s+.2, 10), u, 3.4, STAAL)


def hoek_1(g, m, y, r0, s=1):
    """De hoekpalmet van de kam: een opgericht blad met holle groeven, een bol en een ronde schijf eronder."""
    p = lambda x, h: (m+s*x, y-h); u = 16
    q = Klei((min(m-20, m+20), y-54, max(m-20, m+20), y+2), .5); w = Polygon([p(*e) for e in vloei([(-16, 0), (-15.6, 14), (-15, 26), (-14, 38), (-20, 50), (-8, 46), (4, 37), (11, 26), (15, 14), (16, 2)], 5)]).intersection(box(m-19.8, y-53.8, m+19.8, y+1.8))
    q.vorm(w, 4, 3, 1.2, .2)
    for a, b, c in (((-8, 13), (-7.6, 25), (-10, 37)), ((-1, 13), (1, 23), (-1, 33)), ((6, 11), (9, 17), (9, 24))): q.groef(vloei([p(*a), p(*b), p(*c)], 5), 3.6, 3, .8)
    q.klaar(g, u, STAAL, .5, None, 1, 4, 3); g.vlak(w.buffer(-.8), u+.3, 0, STAAL)


def koepel_1(g, x0, x1, e0, e1, mat):
    """Een strook van het gebogen dak tusschen x0 en x1, met de dikte van e0 tot e1 mm boven het glasvlak."""
    R = 180.6; T = [56.2*i/22 for i in range(23)]; f = lambda t, e: (4-150+(R+e)*math.sin(math.radians(t)), 120+R-(R+e)*math.cos(math.radians(t))); profiel_49(g, x0, x1, [f(t, e1) for t in T]+[f(t, e0) for t in T[::-1]], mat)


def fig_1a(g):
    R = [82.5+121*i for i in range(6)]
    for a, b in zip(R, R[1:]): koepel_1(g, a+4, b-4, 0, 1.4, GLAS)
    for c in R:
        for w, a, b in ((6.5, -1.6, 3.6), (3.6, 3.6, 6.4), (2, 6.4, 9.2)): koepel_1(g, max(80, c-w), min(691, c+w), a, b, STAAL)
    door_49(g, (68, 92, 78, 530), 16, -60, N)
    # de lijst onder het glas en de goot met de kam
    profiel_49(g, 80, 690, [(9, 200), (9, 209), (-6, 209), (-6, 200)]); profiel_49(g, 461, 690, [(13, 226), (13, 252), (-10, 252), (-10, 205), (-7, 205), (-7, 248), (10, 248), (10, 226)])
    f = lambda s, h: (s, 234.5-h); kam_1(g, f, (505.5, 583.5), 461, 664, -17.6, [(461, -17.6), (461, 15.5)], [*[(x, 234.5-y) for x, y in vloei([(632, 216), (642, 210), (651, 208), (657, 211), (657, 216), (663, 219)], 5)], (664, -17.6)], 16)
    regel_(g, 461, 690, 16, 0, kr_(2.4, 231.8, 237.2, 0), 0, STAAL); g.vlak([(646, 252), (664, 252), (662, 257), (657, 258.6), (654, 255), (649, 255)], 16, -13, STAAL)
    hoek_1(g, 681, 230, 0, -1); bol(g, 681, 224, 5, 5, hoog=4.4, uit=19, mat=STAAL); g.vlak([(664, 252), *cirkelboog(678, 248, 12, 200, 340, stap=10)[::-1], (690, 252), (690, 233), (664, 233)][:1]+[(664, 233), (690, 233), (690, 248), *cirkelboog(678, 248, 12, 0, -180, stap=10)], 16, -13, STAAL)
    schijf(g, 678, 248.6, [(8.4, 0), (7.8, 1.6), (6, 1.6), (5.4, .5), (3.4, .5), (2.8, 2.4), (.3, 3)], 16, STAAL); gedraaid(g, 687.5, -146, [(.3, 88), (1.6, 90), (1.6, 94), (.9, 96), (.9, 101), (1.5, 102), (.9, 103), (.9, 116)], None, 0, STAAL)
    raam_1(g)


def raam_1(g):
    """De console: stijl, bovenregel, schoor en het siersmeedwerk, aan beide kanten van de diagonaal gelijk."""
    M = lambda P: [(90+(y-219), 219+(x-90)) for x, y in P]; u = C
    for v in (Polygon([(80, 209), (440, 209), (462, 209.6), (462, 212), (446, 216), (428, 219.6), (90, 219.6), (90, 519), (80, 519)]), Polygon(strook_49((352, 221), (97, 476), -4.6, 4.6)).intersection(box(90, 219.6, 380, 490)), Polygon([(80, 519), (80, 511), (90, 508), (94, 511), (104, 513.6), (104, 519.4)])):
        plaatje(g, v, 7, u); w = v.buffer(-2.2, join_style=2); w.is_empty or [plaatje(g, e, 9.6, u) for e in delen(w)]
    plaatje(g, [(90, 474), (102, 474), (99, 484), (98, 508), (90, 508)], 7, u); bol(g, 99, 490, 4, 5, hoog=4, uit=u, mat=STAAL)
    # de krul aan het vrije eind
    w = vloei([(346, 224), (364, 221.6), (384, 221.6), (401, 225), (411.6, 235), (412.6, 247), (404, 257), (393, 257), (387, 250), (391, 243.6)], 6); n = len(w); [staaf_44(g, w[i:i+7], 4.8*(1-i/n)+2.2*i/n, 4.8*(1-(i+6)/n)+2.2*(i+6)/n, u, 1) for i in range(0, n-1, 6)]; plaatje(g, [(352, 219), (420, 219), (404, 226), (380, 222.6), (360, 225)], 7, u); klem_44(g, 384, 226, 90, 9, 4)
    # de groote ring met vier kelken en acht krullen
    c = (168, 297); D = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
    for a in (0, 90, 180, 270): staaf_44(g, [(c[0]+75.6*math.cos(math.radians(a+t)), c[1]+75.6*math.sin(math.radians(a+t))) for t in range(-37, 38, 6)], 2.7, None, u, 2)
    for sx, sy in D:
        p = lambda a, b: (c[0]+sx*(a-b)*.7071, c[1]+sy*(a+b)*.7071); K = [(48, 2.2), (56, 3.4), (64, 6), (70, 9.4), (74.6, 11.6), (80, 8), (84, 9), (86, 5), (90, 4.4), (84, 0)]
        voor = 5.4 if sx == sy == 1 else 0; plaatje(g, [p(a, b) for a, b in K]+[p(a, -b) for a, b in K[::-1][1:]], 5+voor, u); [bloemblad(g, *p(56, t*1.4), 24, 5, 90-math.degrees(math.atan2(-sy, sx))+t*13, 2.4, u+2.4+voor/2, .5, STAAL) for t in (-1, 0, 1)]
        staaf_44(g, [p(14, 0), p(56, 0)], 3, 2.4, u, 2); [bol(g, *p(50, t*4), 3, 3, hoog=3.4, uit=u, mat=STAAL) for t in (-1, 1)]
        for k in (0, 1):
            q = lambda x, y: (c[0]+sx*(x if k else y), c[1]+sy*(y if k else x)); staaf_44(g, [q(*e) for e in ((34, 36), (37.4, 48), (36, 60), (29, 68.4), (21, 68.6), (16.4, 63), (19, 56.6), (24, 56))], 2.6, 2, u); bol(g, *q(23.6, 57), 3, 3, hoog=3, uit=u, mat=STAAL)
    # het vierblad met de roos
    vier = unary_union([Point(c[0]+dx*27, c[1]+dy*27).buffer(17, quad_segs=14) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]); hart = unary_union([vier, Point(*c).buffer(16)]); plaatje(g, hart, 3, u)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        x, y = c[0]+dx*27, c[1]+dy*27; a0 = math.degrees(math.atan2(dy, dx)); staaf_44(g, [(x+16*math.cos(math.radians(a0+t)), y+16*math.sin(math.radians(a0+t))) for t in range(-128, 129, 8)], 1.9, None, u, 1)
        for t in (0, 90, 180, 270): bloemblad(g, x, y, 9, 5.4, t, 2.2, u+1.4, 1, STAAL)
        for t in range(-10, 11, 4): t and staaf_44(g, [(x+t, y-math.sqrt(180-t*t)), (x+t, y+math.sqrt(180-t*t))], .5, None, u+1.1, 1)
    plaatje(g, Point(*c).buffer(12, quad_segs=10), 5.6, u); ijzer_48(g, lambda: bloemknop(g, *c, 11.4, 6, u+2.6))
    # de kelk tusschen de ringen, de kleine ring met de ster en de tak naar den schoor; daarna het spiegelbeeld
    for S in (lambda P: P, M):
        K = S([(243, 300), (242, 272), (240, 252), (236, 238), (226, 226), (238, 229), (246, 235), (254, 230), (250, 242), (248.4, 262), (247.4, 300)]); plaatje(g, Polygon(K), 6, u); staaf_44(g, S([(242, 254), (245, 278), (245, 300)]), 2.4, 2.2, u); staaf_44(g, S([(228, 227), (237, 233), (242, 244)]), 1.2, 2, u); staaf_44(g, S([(253, 231), (248.6, 240), (246, 250)]), 1.2, 2, u)
        staaf_44(g, S([(248, 262), (251, 245), (260, 231), (274, 223), (290, 222.6), (304, 230), (311.6, 244), (310.6, 259), (301, 270), (286, 276), (268, 280), (254, 288), (248, 298)]), 2.5, 2.2, u)
        staaf_44(g, S([(303, 228), (314, 232), (326, 234.4), (337, 232), (346, 224.4)]), 1.6, 2.4, u); bol(g, *S([(338, 227.4)])[0], 3, 3, hoog=2.6, uit=u, mat=STAAL)
        for e, a in (((248, 300), 0), ((283, 222.4), 90)): x, y = S([e])[0]; bol(g, x, y, 3.6, 3.6, hoog=4, uit=u, mat=STAAL)
        x, y = S([(283, 253)])[0]; t0 = 0 if S is not M else 90; ster = [(x+r*math.cos(math.radians(t0+36*i)), y+r*math.sin(math.radians(t0+36*i))) for i in range(10) for r in [18.6 if i % 2 == 0 else 11.4]]; plaatje(g, ster, 3, u)
        schijf(g, x, y, [(12, 0), (11.6, 1.6), (9.8, 1.6), (9.2, .6), (7.6, .6), (7, 2), (5.2, 2), (4.8, .8), (3.4, .8), (3, 3), (.3, 3.6)], u+1.4, STAAL); [bol(g, x+15*math.cos(math.radians(t0+72*i)), y+15*math.sin(math.radians(t0+72*i)), 2.4, 2.4, hoog=1.8, uit=u+1.4, mat=STAAL) for i in range(5)]
    loof_44(g, [(226, 350), (233, 354), (245, 352), (240, 360), (234, 364), (227, 374), (225, 364)], 3, 3, u)


def fig_1b(g):
    c, Y, R = 671, 1302, 934; f = lambda s, h: (c-(R+h)*math.sin(s/R), Y-(R+h)*math.cos(s/R)); boog = lambda h0, h1, s0=0, s1=496, n=44: [f(s0+(s1-s0)*i/n, h1) for i in range(n+1)]+[f(s1+(s0-s1)*i/n, h0) for i in range(n+1)]
    kam_1(g, f, (102, 180, 258, 336, 414), 0, 486, -8.6, [(0, -8.6), (0, 12), (22, 12), (24, 15), *vloei([(27, 22), (32, 26.4), (41, 25), (50, 20), (58, 16)], 4)], [*vloei([(462, 18), (473, 23), (482, 26), (486, 22), (483, 16), (487, 11)], 5), (486, -8.6)], 16)
    lijst = lambda h, r: steel(g, [f(488*i/60, h) for i in range(61)], r, r, 15.6, 1, STAAL); lijst(0, 2.3); g.vlak(boog(-9.4, -6.4, 0, 487), 18, -10, STAAL)
    # het glas en de ribben achter de kam
    g.vlak(boog(-2.4, -1, 0, 482), 8, 96, GLAS); [g.vlak(boog(-5.6, 1.6, 0, 482), u, 5-u, STAAL) for u in (-28, -60, -92)]; g.vlak(boog(-9.4, -7.4, 0, 482), 9, 6, STAAL)
    # de hoeken
    hoek_1(g, 194, 494, 0); bol(g, 188.6, 485.6, 5, 5, hoog=4.4, uit=17, mat=STAAL); bol(g, 178, 485.6, 3.4, 5, hoog=3, uit=15, mat=STAAL); steel(g, [(178, 496.6), (202, 496.6)], 2.6, 2.6, 16, 1, STAAL)
    g.vlak([(180, 499), (201, 499), (201, 510), *cirkelboog(190.5, 510, 10.5, 0, -180, stap=10)], 16, -9, STAAL); schijf(g, 190.5, 510, [(8.4, 0), (7.8, 1.6), (6, 1.6), (5.4, .5), (3.4, .5), (2.8, 2.4), (.3, 3)], 16, STAAL); g.vlak([(201, 499), (208, 498), (210, 503), (214, 504), (217, 497), (222, 494), (221, 489), (202, 498)], 15, -9, STAAL)
    g.vlak([(411, 409.6), (413, 414), (423, 415), (427, 409), (430, 413), (437, 409), (443, 402), (440, 400)], 19, -9, STAAL)
    q = Klei((648, 314, 673.4, 366), .5); w = Polygon(vloei([(672, 316), (661, 326), (652, 340), (649.6, 354), (652, 364)], 5)+[(673, 364)]); q.vorm(w, 4, 3, 1.2, .2); [q.groef(vloei(e, 5), 3.4, 3, .8) for e in (((656, 354), (659, 342), (667, 330)), ((666, 354), (667, 344), (671, 334)))]; q.klaar(g, 16, STAAL, .5, None, 1, 4, 3); g.vlak(w.buffer(-.8), 16.3, 0, STAAL)
    bol(g, 670, 357, 4.6, 5, hoog=4.4, uit=18, mat=STAAL); plaatje(g, [(656, 373), (674, 373), (674, 379), (668, 379), (660, 377)], 6, 12)
    # trekstang met spanschroef, hangstang en stijl
    steel(g, [(265, 471.6), (671, 471.6)], 1.5, 1.5, 6, 2, STAAL); [steel(g, [(454+4.2*i, 474.4), (457.6+4.2*i, 468.8)], 1.2, 1.2, 7, 1, STAAL) for i in range(7)]; steel(g, [(454, 471.6), (484, 471.6)], 2.4, 2.4, 6, 2, STAAL); g.vlak((669.6, 377, 673.4, 474), 8, -4, STAAL)
    g.vlak((260, 472, 271, 545), 8, 26, STAAL); g.vlak((262.4, 474, 268.6, 545), 9.4, 0, STAAL); g.vlak([(262, 463), (269, 460), (269, 473), (262, 473)], 7, 20, STAAL)
    for y in (490, 512, 526): g.vlak((259, y, 272, y+4), 10.4, 27, STAAL)


# figuur 2: de marquise met het opgaande glasvlak
def console_2(g):
    """De ligger met de sierrand en de gekrulde schoor."""
    k = -.1232; u = C; L = lambda x, y: y+(x-752)*k
    def ligger():
        plaatje(g, (752, 178.6, 1030, 198.6), 4, u); [regel_(g, 746 if y < 180 else 754, 1030, u, 0, [(5, y), (5, y+h)], 0, STAAL) for y, h in ((177.6, 4), (194.4, 4.6))]; rankwerk(g, 764, 1026, 182.4, 193.6, 22, u+2, STAAL)
    helling_48(g, 752, k, ligger); plaatje(g, [(740, 181), (752, 179), (764, 196), (753, 199), (746, 192)], 5, u); loof_44(g, [(745, 183), (754, 181), (762, 188), (764, 196), (755, 196), (749, 190)], 2.4, 2, u+2)
    plaatje(g, (1027.4, 160, 1031, 475), 8, u); rozet = Point(985, 217).buffer(23)
    rondijzer(g, '2 console', (740, 165, 1028, 480), Polygon([(752, 200.2), (1027.6, 166.6), (1027.6, 478), (990, 480), (986, 380), (935, 300), (840, 224), (752, 224)]).difference(box(775, 200.6, 794, 224)), u, gat=rozet, bron=B_49)
    for i in range(8): a = math.radians(45*i); bloemblad(g, 985+10*math.cos(a), 217+10*math.sin(a), 21, 9, 90+45*i, 3.4, u+.4, 1, STAAL)
    staaf_44(g, [(985+28*math.cos(math.radians(t)), 219+27*math.sin(math.radians(t))) for t in range(0, 361, 10)], 1.5, None, u-.6, 1); plaatje(g, Point(985, 217).buffer(15, quad_segs=9), 4, u); ijzer_48(g, lambda: bloemknop(g, 985, 217, 12.4, 8, u+2.4)); bol(g, 985, 217, 4, 4, hoog=4, uit=u+3.4, mat=STAAL)
    gedraaid(g, 784, u, [(2.4, 199), (2.4, 204), (6.8, 206), (6.8, 208.6), (4.4, 209.4), (2.4, 215), (.3, 220)], None, 0, STAAL)


def fig_2a(g):
    zet_49(g, W_49, lambda: console_2(g)); a, b = 12, -76
    top = lambda x: 154-(x-736)*.1292; stang = lambda x: 161.4-(x-726)*.1306
    g.vlak([(734, stang(734)-2.6), (1031, stang(1031)-2.6), (1031, stang(1031)-1), (734, stang(734)-1)], a, -b, GLAS)
    for u in (a-2, -28, b+6): g.vlak([(726, stang(726)-1), (1031, stang(1031)-1), (1031, stang(1031)+2.2), (726, stang(726)+2.2)], u, 7-u, STAAL); g.vlak([(736, top(736)), (1031, top(1031)), (1031, stang(1031)), (736, stang(736))], u-2.8, 4.4-u, STAAL)
    # de gordingen in doorsnee, de goot en de muur
    door_49(g, unary_union([Polygon([(728, 161), (744, 160), (744, 164), (731, 165)]), Polygon([(740, 162), (743.6, 161), (746, 178), (742.4, 179)]), Polygon([(732.6, 178.6), (746, 176.6), (746.4, 180), (734, 183)])]), a, b); door_49(g, unary_union([Polygon([(833, 167.4), (846, 165.6), (846, 169), (833.4, 170.8)]), box(839, 168, 842.6, 186), Polygon([(836, 187), (848.6, 185), (848.6, 188.6), (836.4, 190)])]), a, b); door_49(g, unary_union([Polygon([(1017, 124), (1030, 121), (1030, 125.6), (1018, 127.6)]), Polygon([(1027.6, 124), (1030.4, 124), (1032, 141), (1029, 141)]), Polygon([(1018, 140.6), (1032, 139), (1032, 143), (1019, 145)])]), a, b)
    door_49(g, lijf_49(vloei([(710.6, 168), (711, 173), (716, 176.4), (723, 176), (728.6, 171), (730, 163.6), (737, 161)], 6), 1.8), a, b); door_49(g, (708, 166.6, 713, 176.4), a+.6, b); door_49(g, (1031, 104, 1044, 492), 16, b-6, N)


def spuwer_2(g):
    """Een spuwer van gesmeed blad aan het eind van de goot."""
    u = C; staaf_44(g, [(940, 403), (952, 404), (962, 406)], 3.4, 2.4, u, 3); klem_44(g, 946, 404, 90, 11, 4)
    for P in ([(945, 402), (942, 394), (944, 387), (947, 390), (951, 382), (951, 392), (949, 401)], [(954, 402), (956, 395), (962, 393), (966, 398), (963, 404), (957, 406)], [(960, 405), (964, 396), (971, 397), (976, 389), (976, 397), (971, 404), (964, 407)], [(958, 405), (966, 407), (974, 414), (971, 418), (965, 414), (958, 411)], [(958, 408), (957, 415), (962, 421), (966, 420), (962, 426), (955, 422), (952, 414), (954, 408)], [(945, 405), (950, 408), (949, 414), (944, 418), (942, 411)]): loof_44(g, P, 2.8, 2.4, u)
    bol(g, 959, 405, 3.4, 3.4, hoog=4, uit=u+1, mat=STAAL)


def fig_2b(g):
    # de muur met de omlijste deur
    deur = [(714, 543), (746.4, 543), (746.4, 712), (714, 712)]; g.vlak((721, 352, 942, 706), 0, 20, N, [box(700, 543, 746.4, 720)]); g.vlak((721, 543, 746.4, 706), -14, 20, HOUT); [g.vlak((721, 548+i*39.4, 742, 548+i*39.4+33), -12.4, 16, HOUT) for i in range(4)]
    om = lambda P, U, d: g.vlak(P, U, d, N)
    om([(721, 510), (780, 510), (780, 543), (763.6, 543), (763.6, 706), (746.4, 706), (746.4, 543), (721, 543)], 4.4, 6); om([(721, 494), (796, 494), (796, 558), (781, 558), (781, 706), (763.6, 706), (763.6, 543), (780, 543), (780, 510), (721, 510)], 9, 6); g.lijst([(721, 494), (796, 494), (796, 558), (781, 558), (781, 706)][::-1], [(0, 0), (0, 2), (-3, 2), (-4, 0)], 9, 0, N, 5)
    om([(796, 483), (831, 483), (831, 706), (790, 706), (790, 566), (796, 566)], 3, 6); om((804, 483, 829, 706), 6, 6)
    for a, b in ((804, 807.4), (825.6, 829)): om((a, 483, b, 706), 8.4, 6)
    for y0, y1, t in ((572, 586, 11), (586, 590, 13)): om((805, y0, 828, y1), t, 6)
    om((813, 483, 820, 572), 9, 6); [bloemblad(g, 816.6, 590, l, w, a, 3, 8, 1, N) for l, w, a in ((13, 7, 150), (13, 7, 210), (19, 9, 180))]; bol(g, 816.6, 594, 4, 4, hoog=4, uit=9, mat=N)
    kap_(g, 721, 831, 483, 'p5+5 p3+2 h8+4 r1+2 k9+6 r11+9 k3+3 h8+7 r7+3 h9+8', 6, 14, N, 0, 2); eierlijst(g, 10, 722, 838, 471, 461, 14, 18, 3)
    # de luifel zelf: glas op ribben, de voorligger, de goot en de spuwer
    d = .5; V = 147; dakvlak(g, [(721, V, 392), (942, V, 392), (942, 2, 352.6), (721, 2, 352.6)], 1.4, GLAS)
    for c in (771, 852.6, 935):
        for w, a, b in ((5.4, 0, -3), (2.2, -3, -7)): profiel_49(g, c-w, c+w, [(V+1, 392.6+a), (V+1, 392.6+b), (1, 353+b), (1, 353+a)][::-1])
    for y, w, h in ((392, 7, 2.6), (408.6, 7, 3.6)): profiel_49(g, 721, 942, [(V-4-w, y), (V-4-w, y+h), (V-4+w, y+h), (V-4+w, y)])
    profiel_49(g, 721, 942, [(V-5.2, 394), (V-5.2, 409), (V-2.8, 409), (V-2.8, 394)]); G = [(V+5+7*math.cos(math.radians(t)), 398+7*math.sin(math.radians(t))) for t in range(0, 181, 12)]; profiel_49(g, 721, 942, G+[(V+5+(u-V-5)*.8, 398+(y-398)*.8) for u, y in G[::-1]]); steel(g, [(721, 398), (942, 398)], 1.4, 1.4, V+11.6, 2, STAAL)
    profiel_49(g, 721, 942, [(90, 398), (90, 400.6), (97, 400.6), (97, 398)]); profiel_49(g, 721, 942, [(92.4, 400), (92.4, 418), (94.6, 418), (94.6, 400)]); profiel_49(g, 721, 942, [(90, 417), (90, 420), (97, 420), (97, 417)])
    zet_49(g, [1, 0, 0, 0, 0, 1, 0, -V+2, 0, 0, 1, 0], lambda: spuwer_2(g)); S = [(701, 6), (671, 6.4), (631, 9), (581, 16), (541, 26), (513, 39), (476, 56), (453, 76), (436, 98), (430, 122), (433, 140)]; P = vloei([(e, y) for y, e in S], 5)
    plat = LineString(P).buffer(1.3, cap_style=2); g.zet(STAAL, 1, 896, 906, [round(v, 2) for e, y in list(plat.exterior.coords)[:-1] for v in (-e, g.H-y)])
    for y0 in (437, 502, 565, 632): e = min(P, key=lambda r: abs(r[1]-y0))[0]; g.vlak((894.6, y0-3.4, 907.4, y0+3.4), e+4.4, 4.4-e, STAAL)
    zet_49(g, [0, 1, 0, 901+C, d, 0, 0, -1030*d, 0, 0, 1, -231], lambda: console_2(g))
    schijf(g, 901, 686, [(7, 0), (6.4, 2), (4.4, 2.6), (3.8, 1), (2, 1), (1.6, 3), (.3, 3.4)], 14, STAAL); g.vlak((892.6, 698, 909.6, 702), 9, 4, STAAL); g.vlak((896, 676, 906, 705), 7, 4, STAAL)


# figuur 3: de marquise met het doorbroken plaatwerk
GAT_3 = (11, 24, 38, 61, 107, 118, 121, 126, 127, 142, 143, 145, 160, 164, 166, 167, 190, 198, 203, 205, 207, 212, 218, 219, 241, 242, 258, 267, 271, 274, 311, 321, 322, 331, 334, 345, 366, 371, 373, 376, 379, 380, 381, 385, 387)


def fig_3(g):
    u = C; a, b = 20, -70
    for x0, x1 in ((84.4, 87.4), (89.4, 92.4), (106.4, 108.4), (110, 112.8), (115.4, 121.4)): g.vlak((x0, 588, x1, 970), 14, 10, STAAL)
    for x0, x1 in ((84.4, 92.4), (106.4, 121.4)): g.vlak((x0, 588, x1, 970), 8, 4, STAAL)
    # het dak: beschot met zink, naar achteren doorgaand
    P, Q = (76, 608), (519, 643); g.vlak(lood_49((90, 609), (519, 643), 1.4, 8.4), a, -b, HOUT); g.vlak(lood_49((88, 608.8), (519, 643), 0, 1.4), a+1, 1-b, LOOD); door_49(g, (506.4, 642, 519, 649.6), a+1, b, LOOD); door_49(g, (76, 614.4, 113, 617.6), a, b)
    for x0, x1, y0, y1 in ((81, 95, 617, 620.4), (84, 92, 620, 626), (103, 115, 617, 620.4), (106, 112, 620, 625)): door_49(g, (x0, y0, x1, y1), 17, b)
    plaatje(g, Polygon(vloei([(86, 586), (89.6, 588), (92, 595), (98, 597), (102, 602), (101, 604), (96.6, 601.4), (92.4, 602), (92.6, 609), (84.6, 609), (86, 601), (83, 597), (86, 593), (86, 586)], 4)), 5, u)
    # de geklonken ligger
    on = lambda x: 624.6+(x-112)*.0838; hk = lambda x: 632+(x-121)*.081; lijfplaat = Polygon([(121, on(121)), (508, on(508)), (508, 688), (121, 688)]); plaatje(g, lijfplaat, 2.4, u)
    for v in (Polygon([(112, on(112)), (508, on(508)), (508, hk(508)), (121, hk(121)), (112, hk(121))]), box(121, 682, 508, 688)): plaatje(g, v, 5.6, u)
    g.vlak([(112, on(112)), (508, on(508)), (508, on(508)+2.6), (112, on(112)+2.6)], u+9, 9-u, STAAL); g.vlak((121, 687, 519, 690), u+9, 9-u, STAAL); nagels_49(g, [(126+15.4*i, 684.6) for i in range(25)], u+2.8, 1.2); nagels_49(g, op_49((130, hk(130)), (505, hk(505)), 25, -3.2), u+2.8, 1)
    plaatje(g, (121, 635, 168, 658.6), 8, u); nagels_49(g, [(x, y) for x in (125.4, 139, 154, 165) for y in (638, 655)], u+4, 1.4); g.vlak(unary_union([box(76, 644.4, 168, 651), *[Point(x, 647.6).buffer(5.6, quad_segs=6) for x in (133, 159)]]).intersection(box(92.4, 640, 168, 656)), u+6, -u, STAAL); [bol(g, x, 647.6, 2.6, 2.6, hoog=3, uit=u+6, mat=STAAL) for x in (133, 159)]
    g.vlak(unary_union([box(74, 645, 86, 650.6), Point(78, 647.6).buffer(4.6)]).difference(Point(78, 647.6).buffer(2)), 5, -1, STAAL)
    # de console: hoekijzers, het doorbroken veld, de schulprand en de twee rozetten
    s = lambda t, w: Polygon([(t-694, 694), (w-694, 694), (121, w-121), (121, t-121)]); plaatje(g, (121, 690, 128, 936), 6, u); plaatje(g, [(121, 690), (380, 690), (366, 692), (360, 697), (330, 697), (121, 697)], 6, u); nagels_49(g, [(124.6, 700+11.6*i) for i in range(20)], u+3, 1.1); nagels_49(g, [(134+11.4*i, 693.4) for i in range(20)], u+3, 1.1)
    plaatje(g, s(1010, 1031), 5, u); plaatje(g, s(1017.6, 1022.6), 11, u); nagels_49(g, [(t-y, y) for t in (1013.6, 1027) for y in [700+11.4*i for i in range(16)]], u+2.5, 1.1); g.vlak([(121, 934), (128, 928), (130, 920), (126, 938), (124, 944), (121, 946)], 8, -4, STAAL)
    D = unary_union(lijnwerk(B_49, '3 zaagwerk', (124, 692, 330, 900), .5, .4, 0., .06, .45)); I = [Polygon(i) for d in delen(D) for i in d.interiors]; T = Polygon([(127, 696), (315.4, 696), (127, 884.4)])
    gat = unary_union([I[i].buffer(.7) for i in GAT_3]+[Polygon(vloei([(243, 752), (253, 751), (255, 757), (249, 763), (243, 765), (247, 758), (243, 752)], 4))]).intersection(T.buffer(-1.4)); glad(g, lambda: [plaatje(g, d, 2.4, u) for d in stukken_(T.difference(gat))])
    lijn = unary_union([e for e in delen(D.intersection(T.buffer(-1)).difference(gat.buffer(.9)).buffer(-.12).buffer(.12)) if e.area > 1.2]); glad(g, lambda: [g.vlak(d, u+2, -u-1, STAAL) for e in delen(lijn.simplify(.08)) for d in stukken_(e)])
    K = [(312-24.42*i, 733+23.75*i) for i in range(7)]; rand = [s(1024, 1033)]
    for i, (x, y) in enumerate(K):
        rand.append(Point(x, y).buffer(5.4, quad_segs=8)); rand.append(Polygon([(x+5.4, y-15.7), *vloei([(x+5.4, y-15.7), (x+2, y-11.4), (x-.4, y-4)], 4), *vloei([(x-4, y-.4), (x-11.4, y+1.4), (x-19, y+8)], 4), (x-23, y+4), (x+1.4, y-19.7)]).buffer(0))
    rand += [Polygon([(320, 696), (362, 696), *vloei([(356, 700), (350, 704), (347, 711)], 4), (338, 711), *vloei([(337, 707), (330, 706.6), (322, 713), (318, 722)], 4), (312, 716)]).buffer(0), Polygon([(127, 898), (138, 885), *vloei([(144, 886), (143, 894), (146, 901)], 4), (143, 909), *vloei([(137, 906.6), (132, 911), (130, 920), (128, 930)], 4), (121, 934), (121, 904)]).buffer(0)]
    for x, y in ((343.6, 717), (151, 907)): rand.append(Polygon([(x+r*math.cos(math.radians(t+7)), y+r*math.sin(math.radians(t+7))) for t in range(0, 360, 5) for r in [12.2+3.2*math.cos(math.radians(8*t))]]).difference(Polygon([(x+3.6*math.cos(math.radians(60*i)), y+3.6*math.sin(math.radians(60*i))) for i in range(6)])))
    v = unary_union(rand).buffer(.4).buffer(-.4); glad(g, lambda: [plaatje(g, d, 3, u) for d in stukken_(v)]); [bol(g, x, y, 2.6, 2.6, hoog=2.4, uit=u+1.4, mat=STAAL) for x, y in K]; [ring(g, x, y, 3.6, 5.2, 4.4, u) for x, y in K]; [plaatje(g, Polygon([(x+1.2, y-13), (x-9, y-2.4), (x-5.4, y-9.6)]).buffer(.4), 4, u) for x, y in K]
    # de goot aan het vrije eind
    door_49(g, unary_union([box(506.6, 649.6, 518.4, 657.6), box(510.8, 652, 515.2, 686), box(506.6, 680.6, 518.4, 688.4)]), a, b); door_49(g, lijf_49([(515, 669), (536.4, 669), (543, 652), (543, 640), (548, 631)], 2), a, b); plaatje(g, [(518, 670), (536, 670), (543, 653), (543, 676), (540, 688), (518, 688)], 4, u)
    door_49(g, unary_union([box(550.4, 630, 553.8, 690), box(545, 630, 563, 632.8), box(550, 634, 557, 641), box(550, 670, 557, 674)]), a, b); plaatje(g, Polygon([(542, 644), (551, 644), (551, 677), (542, 677)]).difference(unary_union([Point(546.8, y).buffer(1.8) for y in (654, 662)])), 6, u); [plaatje(g, (542, y, 551, y+4), 9, u) for y in (644, 673.6)]


# figuren 4, 5 en 6: de kleinere luifels, met den muur in doorsnee
def muur_49(g, v, laag, strek, voor, achter):
    """Baksteen in doorsnee."""
    mets(g, v, (), laag, strek, voor, -achter)


def fig_4(g):
    u = C; a, b = 16, -70; f = lambda x: 878-(x-605)*.1892
    muur_49(g, box(974.6, 775, 1026, 915), 7.4, 25.6, 12, b-4); g.vlak(lood_49((605, f(605)-2.6), (976, f(976)-2.6), 1.4, 6.4), a, -b, HOUT); g.vlak(lood_49((605, f(605)-2.6), (976, f(976)-2.6), 0, 1.4), a+1, 1-b, LOOD); door_49(g, Point(975, 803).buffer(3.4), a+1, b, LOOD)
    for v in (lood_49((606, f(606)+4), (975, f(975)+4), 0, 7.4), (601, 880, 1024, 886.4), (805.4, 846, 811, 887.4), Polygon(strook_49((814, 844), (978, 879), 0, 5.4)).intersection(box(808, 830, 974.6, 881))): plaatje(g, v, 3 if v == (805.4, 846, 811, 887.4) else 4.4, u)
    nagels_49(g, [(x, f(x)+8) for x in (658, 693, 728, 762, 795, 830, 862, 896, 932, 964)]+[(604, 883), (609, 883), (616, 883), (621, 883), (628, 883), (965, 883), (971, 883), (808, 850), (808, 883)], u+2.2, 1.2)
    door_49(g, unary_union([box(604.6, 854, 608.6, 880), box(600, 853, 611, 856.4)]), a, b); door_49(g, (603.4, 886, 605, 915), a, b, LOOD)
    for v in ((974, 811.6, 1022, 817), (1020, 787, 1024.4, 842), (990.6, 853, 995, 912), (974, 880, 1024, 886.4)): g.vlak(v, 13.4, 0, STAAL)


def fig_5(g):
    u = C; a, b = 16, -70; f = lambda x: 1050.6-(x-566)*.1754; muur_49(g, Polygon([(972.6, 936), (1031, 936), (1031, 1114), (972.6, 1114)]).difference(box(972, 1063, 1007.6, 1103)), 7.4, 25.6, 12, b-4)
    g.vlak(lood_49((563, f(563)), (973, f(973)), 1.4, 6.2), a, -b, HOUT); g.vlak(lood_49((563, f(563)), (973, f(973)), 0, 1.4), a+1, 1-b, LOOD); door_49(g, (561, 1035, 564.6, 1052), a, b, LOOD)
    for v in (Polygon([(562, f(562)+6), (972.6, f(972)+6), (972.6, f(972)+12), (590, f(590)+11.6), (590, 1056)]).buffer(0), box(560, 1055.4, 972.6, 1060.4), box(966.4, 983, 972.6, 1058)): plaatje(g, v, 5, u)
    plaatje(g, (560, 1060.2, 998, 1062.8), 12, u); bol(g, 560, 1057, 2.4, 2.4, hoog=4, uit=u, mat=STAAL); nagels_49(g, [(x, f(x)+8.8) for x in range(600, 960, 26)]+[(x, 1057.8) for x in range(596, 962, 26)]+[(969.4, y) for y in range(990, 1056, 13)], u+2.5, .9)
    # de ranken: platte staven die in krullen uitloopen
    for w, d in ((vloei([(967, 1040), (967, 1026), (962, 1011), (951, 1000.6), (936, 996.4), (920, 999), (908, 1010), (904, 1026), (908, 1041), (920, 1051), (935, 1052.6), (947, 1046.6), (953.4, 1035), (951, 1024), (942, 1018), (931, 1018.6), (923.6, 1026), (925, 1034.6), (933, 1036.6), (937, 1031), (933, 1027.4)], 5), 5), ([(904, 1006), (898, 1022), (888, 1038), (876, 1049), *voluut(862, 1029, 25, 1, 292, 1.75, 50, .2)], 5), ([(843, 1043), (832, 1033), (818, 1024), (804, 1020), *voluut(791, 1038, 18, -1, 72, 1.75, 44, .2)], 4.4), ([(774, 1027), (764, 1037), (750, 1048), (738, 1053), *voluut(726, 1042, 11.6, 1, 285, 1.6, 36, .24)], 3.8), ([(718, 1053), (706, 1052), (694, 1046), (684, 1044), *voluut(676, 1050, 6, -1, 80, 1.1, 20, .3)], 3), ([(668, 1055), (660, 1049), (648, 1049), (640, 1053), (630, 1054)], 2.6)):
        strip(g, vloei(w[:5], 4)+w[5:] if len(w) < 12 or w[0][0] in (904, 843, 774, 718) else w, d, 5, u)
    for x, y, r in ((933, 1029, 3.6), (862, 1029, 3.6), (791, 1038, 3), (726, 1042, 2.2)): bol(g, x, y, r, r, hoog=3, uit=u+1, mat=STAAL)
    for x, y, l, w, t in ((903, 1008, 9, 5, -60), (903, 1008, 8, 5, 20), (951, 1024, 9, 5, 10), (952, 1052, 14, 7, 40), (958, 1053, 15, 7, 5), (964, 1054, 12, 6, -25), (946, 1053, 10, 5, 70), (772, 1034, 9, 6, 250), (768, 1040, 9, 6, 160), (766, 1034, 9, 6, 300), (712, 1046, 8, 5, 250), (708, 1048, 7, 5, 160), (706, 1043, 7, 5, 320), (840, 1040, 8, 5, 320), (660, 1052, 9, 4, 60), (640, 1053, 8, 4, 40)): bloemblad(g, x, y, l, w, t, 2.4, u+.4, .8, STAAL)
    door_49(g, [(973, 1063), (950, 1063), (950, 1066.4), (953, 1068), (953, 1071), (956, 1072), (956, 1077.6), (959.6, 1078.6), *vloei([(961, 1080), (963.6, 1085), (965, 1092), (968, 1099), (971, 1102.6)], 4), (973, 1103)], u+9, -18, N); door_49(g, (972.6, 1063, 1007.6, 1103), 13, -18, N)
    for v in ((973, 981, 1030, 986.4), (1026.6, 936, 1031, 1033), (988, 980, 994, 988)): g.vlak(v, 13.4, 0, STAAL)


def fig_6(g):
    u = C; a, b = 14, -56; f = lambda x: 833-(x-428)*.2816; muur_49(g, box(428, 803, 447, 957), 2.9, 9.8, 10, b-4); g.vlak(lood_49((253, f(253)), (428, f(428)), 0, 3), a, -b, LOOD)
    for v in (Polygon(lood_49((274, f(274)+4.6), (426, f(426)+4.6), 0, 4.4)), box(270, 878.6, 428, 884.4), box(422.6, 846, 428, 930), Polygon(strook_49((332, 868), (425, 920), 0, 5.4)).intersection(box(300, 860, 428, 940)), Polygon([(306, 879), (326, 871), (340, 867), (344, 868), (352, 879)])): plaatje(g, v, 4, u)
    nagels_49(g, [(280, 881.6), (352, 881.6), (424.6, 881.6), (425, 912)], u+2, 1.5); door_49(g, (317, 870, 322, 880), a, b); door_49(g, unary_union([lijf_49([(246, 884), (249.4, 889), (254, 889), (257, 883)], 1.4), box(253.6, 888, 256, 896)]), a, b)
    g.vlak([(422, 930), (428, 930), (428, 951), (425, 948), (426, 942), (421.6, 938), (424, 934)], 9, -3, STAAL); g.vlak((416, 841.6, 445, 846), 11, 0, STAAL); g.vlak((439.6, 828, 442.6, 860), 11.4, 0, STAAL)
    # de voorrand in aanzicht: lijsten, vakken en een schulprand van tongen
    x0, x1 = 452, 580; g.vlak((x0, 853.4, x1, 891), 3, 4, STAAL)
    for y0, y1, t in ((852, 855, 9), (856.6, 859.6, 7.4), (860.6, 864, 6), (865, 867.4, 5), (876.4, 879, 5), (882.6, 885, 6), (888, 891.4, 7.4)): g.vlak((x0, y0, x1, y1), t, 4, STAAL)
    for m in (471.4, 566.6): g.vlak((m-2.8, 865, m+2.8, 879), 5.6, 4, STAAL)
    P = [(x0, 891), (x1, 891)]; Q = []
    for i in range(10): c = 456.4+12.7*i; Q += [(c-3.6, 898), (c-3.6, 911), (c, 914.6), (c+3.6, 911), (c+3.6, 898)]
    v = Polygon([*P, (x1, 898), *Q[::-1], (x0, 898)]).buffer(0).intersection(box(x0, 880, x1, 920)); g.vlak(v, 2.4, 0, STAAL)
    for i in range(10): c = 456.4+12.7*i; w = Polygon([(c-2.2, 894), (c-2.2, 910.4), (c, 912.6), (c+2.2, 910.4), (c+2.2, 894)]).intersection(box(x0, 880, x1, 920)); w.is_empty or g.vlak(w, 3.4, 0, STAAL)


# figuur 7: de luifel met het schilddak
TAND_7 = [(-23.5, 12.4), (-18, 5.6), (-19.4, 4.6), (-14, 4), (-11.6, 0), (-13, 4), (-13, 8), (-11, 11.4), (-8, 12.8), (-3.6, 13.2), (-1.6, 10), (-1.1, 6.8), (-2.6, 5.2), (-2.4, 3), (0, 1.6)]
TAND_7 = TAND_7+[(-x, y) for x, y in TAND_7[::-1][1:]]


def console_7(g):
    """Ligger, stijl, gebogen schoor en krullen van de console."""
    u = C
    for v, d in ((box(199, 1152, 484, 1182), 2.6), (box(199, 1149, 484, 1153), 14), (box(199, 1180, 484, 1183.4), 14), (box(199, 1183.4, 470, 1190), 6), (box(200, 1190, 206.4, 1352), 6)): plaatje(g, v, d, u)
    P = vloei([(207.6, 1340), (209, 1316), (215, 1292), (227, 1269), (244, 1249), (266, 1231), (294, 1213), (326, 1201), (360, 1195), (400, 1191.6), (440, 1190)], 6); strip(g, P, 5.4, 6, u); plaatje(g, [(200, 1340), (211, 1332), (210, 1344), (206, 1350), (207, 1357), (200, 1363)], 6, u); plaatje(g, [(410, 1189), (452, 1189), (440, 1194.6), (430, 1194), (426, 1200), (421, 1194)], 6, u)
    onder = Polygon([(207, 1190.6), *[(x, y) for x, y in P[::-1]], (207, 1340)]).buffer(0).difference(LineString(P).buffer(3.2)); rondijzer(g, '7 console', (205, 1186, 440, 1345), onder, u, bron=B_49, klein=2)
    for y, x1 in ((1236.6, 214), (1333.4, 216)): regel_(g, 206, x1, u, 0, [(6.4, y-4), (6.4, y+4)], 0, STAAL)


def fig_7a(g):
    u = C; a, b = 14, -80; muur_49(g, box(86, 1062, 199, 1408), 14.4, 49, 12, b-4); zet_49(g, W_49, lambda: console_7(g)); R = [(199, 1100.6), (270, 1100.6), (490, 1143)]; dal = lambda t: [(x, y+t) for x, y in R]
    g.vlak([*dal(1.6), *dal(3)[::-1]], a, -b, GLAS); [g.vlak([*dal(3), *dal(6.6)[::-1]], w, 6-w, STAAL) for w in (a-1, -34, b+7)]; [g.vlak([*dal(-.4), *dal(3.4)[::-1]], w-2, 4-w, STAAL) for w in (a-1, -34, b+7)]
    for x0, x1, y in ((226, 231.4, 1106), (309.6, 316, 1113), (391.6, 398, 1129)): plaatje(g, (x0, y, x1, 1150), 6, u); plaatje(g, (x0-1.4, 1146.6, x1+1.4, 1150), 9, u)
    staaf_44(g, [(211, 1148), (232, 1128), (256, 1106)], 1.9, None, u); staaf_44(g, [(226, 1118), (222, 1108), (212, 1106), (203, 1112), (203, 1122), (210, 1127.4), (217, 1123), (215, 1116), (210, 1117)], 1.6, 1.2, u); staaf_44(g, [(226, 1118), (223, 1130), (212, 1139)], 1.5, .9, u); bol(g, 264, 1109, 4, 2.4, hoog=3, uit=u, mat=STAAL)
    # de goot met den getanden rand, en de ankers in den muur
    door_49(g, unary_union([box(480, 1150, 484, 1183)]), a, b); door_49(g, Polygon([(484, 1150), (488, 1150), (488, 1167), (526.4, 1167), (526.4, 1149), (531, 1149), (531, 1170.6), (484, 1170.6)]), a, b)
    v = [(471, 1172), (531, 1172), (531, 1192), (528, 1190), (519, 1180), (514, 1183), (516, 1191), (507, 1191), (504, 1186), (506, 1183), (503, 1181), (500, 1183), (502, 1186), (499, 1191), (492, 1190), (495, 1178), (489, 1182), (481, 1191.6), (475, 1186)]; plaatje(g, v, 5, u); door_49(g, (527.6, 1170, 531, 1191), a, b)
    for v in ((97, 1149.6, 199, 1153), (97, 1180, 199, 1183.4), (90, 1140, 98, 1249), (90, 1158, 121, 1172), (90, 1233.6, 199, 1239.6), (160, 1330.6, 199, 1336.4)): g.vlak(v, 13.6, 0, STAAL)
    [bol(g, x, 1165, 3.4, 3.4, hoog=2.6, uit=13.6, mat=STAAL) for x in (107, 115.6)]


def fig_7b(g):
    d = .5; x1 = 1015; A = (869, 34, 1100.6); L = (655, 141, 1148); f = lambda x: tuple(p+(q-p)*(1-abs(x-869)/214) for p, q in zip((x, 141, 1148), (x, 34, 1100.6))); B = f(x1)
    for P in ([L, A, B, (x1, 141, 1148)], [(655, 0, 1148), (869, 0, 1100.6), A, L], [A, (869, 0, 1100.6), (x1, 0, B[2]), B]): dakvlak(g, P, 1.2, GLAS)
    for p, q, r in ((L, A, 2.8), (A, B, 2.8), (A, (869, 0, 1100.6), 2.4), (L, (655, 0, 1148), 1.8)): stok(g, p, q, r, None, STAAL)
    for x in (740.4, 825, 912, 996): p, q = (x, 141, 1148), f(x); stok(g, p, q, 2.6, None, STAAL)
    for x in (740.4, 825): q = f(x); stok(g, (655, q[1], 1148), q, 1.8, None, STAAL)
    # de voorlijst met rozetten en getanden rand; links gaat hij den hoek om
    V = 166; T = [(c+x, 1178.6+y) for c in [632.5+47*i for i in range(9)] for x, y in TAND_7[:-1]]; blad_7 = Polygon([(610, 1155), (x1, 1155), (x1, 1191), *[p for p in T if p[0] < x1][::-1], (610, 1191)]).buffer(0); glad(g, lambda: [g.vlak(q, V, 3-V, STAAL) for q in stukken_(blad_7)])
    g.vlak((610, 1155, 613, 1178), V-3, 0, STAAL); profiel_49(g, 606, x1, [(V+3+3.4*math.cos(math.radians(t)), 1151.6+3.4*math.sin(math.radians(t))) for t in range(0, 360, 20)]); bol(g, 606.6, 1151.6, 3.4, 3.4, hoog=3.4, uit=V+3, mat=STAAL); steel(g, [(608, 1167), (x1, 1167)], 1.7, 1.7, V, 1.4, STAAL); profiel_49(g, 610, x1, [(V, 1171), (V, 1174), (V-24, 1174), (V-24, 1150), (V-21, 1150), (V-21, 1171)][::-1])
    for x in (656, 773.6, 868.6, 963): schijf(g, x, 1167.4, [(6.4, 0), (6, 2.6), (4.8, 3), (4.2, 1.6), (2.4, 1.6), (2, 4), (.3, 4.6)], V, STAAL)
    zet_49(g, [0, 1, 0, 657+C, -d, 0, 0, 199*d, 0, 0, 1, 0], lambda: console_7(g)); [schijf(g, 657, y, [(6.4, 0), (6, 2.4), (4.4, 3), (3.8, 1.4), (2, 1.4), (1.6, 3.4), (.3, 4)], 8, STAAL) for y in (1234, 1332)]


def fig_7c(g):
    """De luifel van boven gezien; wat hooger ligt steekt hier naar voren."""
    z0, z1 = 12, 37; g.vlak(Polygon([(740, 1250), (999, 1250), (999, 1419.6), (740, 1419.6)]).difference(box(743.6, 1240, 995.4, 1416)), 14, 0, STAAL); g.vlak((742, 1250, 997, 1418), 2, 2, STAAL)
    for v in [(742, y, 764, y+4) for y in (1253, 1316, 1379)]+[(974, y, 997, y+4) for y in (1253, 1316, 1379)]+[(x, 1394, x+4, 1418) for x in (773, 835, 898, 960)]: g.vlak(v, 10, 0, STAAL)
    s = lambda p, q, n, h: [(p[0]+(q[0]-p[0])*(i+j/8)/n+(h*4*(j/8)*(1-j/8) if p[0] == q[0] else 0), p[1]+(q[1]-p[1])*(i+j/8)/n+(h*4*(j/8)*(1-j/8) if p[1] == q[1] else 0)) for i in range(n) for j in range(9)]
    rand = Polygon([(978, 1250), *s((978, 1250), (978, 1397), 3, 4.4), *s((978, 1397), (760, 1397), 5, 4.4), *s((760, 1397), (760, 1250), 3, -4.4), (760, 1250)]).buffer(0); g.vlak(rand, z0+1, -z0+.4, GLAS)
    H = [(760, z0, 1396), (978, z0, 1396)]; A, B = (869, z1, 1290), (869, z1, 1250)
    for P in ([(760, z0, 1250), H[0], A, B], [B, A, H[1], (978, z0, 1250)], [H[0], H[1], A]): dakvlak(g, P, 1, GLAS)
    op = lambda p: (p[0], p[1]+1.8, p[2]); f = lambda x: (x, z0+(z1-z0)*(1-abs(x-869)/109), 1396-106*(1-abs(x-869)/109))
    for p, q, r in ((H[0], A, 2.7), (H[1], A, 2.7), (A, B, 2.7)): stok(g, op(p), op(q), r, None, STAAL)
    for x in (803.6, 847, 891, 933.6): stok(g, op((x, z0, 1397)), op(f(x)), 2.2, None, STAAL)
    for y, x in ((1268, 869), (1311, 847.6), (1354, 803.6)):
        for k in (0, 1): m = lambda e: 1738-e if k else e; p = f(m(x)); stok(g, op((m(760), z0, y)), op((m(x), p[1], y)), 2.2, None, STAAL)
    door_49(g, (714, 1246, 1035, 1252), 46, 0, BAK); g.vlak((722, 1231, 1015, 1247), 40, 0, N); g.vlak(Polygon([(722, 1231), (1015, 1231), (1015, 1247), (722, 1247)]).difference(box(726.4, 1235.4, 1010.6, 1250)), 46, 0, N)


def fig_7d(g):
    a, b = 22, -30; u = C
    I = Polygon([(394.6, 1275), (422, 1275), (423, 1277.6), *vloei([(420, 1280), (414.6, 1282), (412.4, 1288)], 4), *vloei([(412.4, 1346), (414, 1351), (420, 1354), (423, 1357)], 4), (423, 1358.6), (393.6, 1358.6), *vloei([(394, 1356), (400, 1353), (406, 1350), (407.4, 1345)], 4), *vloei([(407.4, 1288), (405, 1283), (398, 1280), (394.6, 1277.6)], 4)]).buffer(0); door_49(g, I, a, b)
    door_49(g, [(418, 1281), (426, 1281), (426, 1314), (432.6, 1321), (523.4, 1321), (530.4, 1314), (530.4, 1279.6), (537.6, 1279.6), (537.6, 1328), (534, 1331), (421, 1331), (418, 1328)], a-2, b, HOUT)
    door_49(g, lijf_49([(418, 1280.4), (426.6, 1280.4), (426.6, 1313.8), (433, 1320.2), (523, 1320.2), (529.8, 1313.8), (529.8, 1279), (538, 1279)], 1), a-1, b, LOOD)
    plaatje(g, Polygon([(412.4, 1281), (418, 1281), (418, 1328), (421, 1331), (534, 1331), (537.6, 1328), (537.6, 1280), (539, 1280), (542.4, 1284), (542.4, 1333), (538, 1338), (431, 1338), (431, 1343), *vloei([(425, 1343.4), (419, 1347), (415, 1353)], 4), (412.4, 1351)]), 9, a-4)
    for y in (1291.4, 1317.4):
        regel_(g, 402, 407.6, a-4, 0, [(4.6, y-4.4), (4.6, y+4.4)], 0, STAAL); regel_(g, 400.6, 418, a-4, 0, [(2, y-1.8), (2, y+1.8)], 0, STAAL); bol(g, 422, y, 2.4, 2.4, hoog=1.6, uit=a-2, mat=STAAL); bol(g, 534, y, 2.4, 2.4, hoog=1.6, uit=a-2, mat=STAAL)


@blad(B_49, 'Marquisen', (14, 6), 1549)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1a, fig_1b, fig_2a, fig_2b, fig_3, fig_4, fig_5, fig_6, fig_7a, fig_7b, fig_7c, fig_7d): f(g)
