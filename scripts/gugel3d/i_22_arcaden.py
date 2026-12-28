"""Deel I, plaat 51: arcaden op penanten, van een gladde boog tot een bogenrij met ranken en wapenschilden."""
from i_21_romantisch import *


# ---- Hulpen ----
def stenen_(g, vak, lijnen, gat=None, uit=0, voeg=2.2, dik=1.6, mat=N):
    """Vlakke blokken met brede voegen op een lichaam van dezelfde steen; `dik` is hoe ver ze ervoor liggen."""
    [g.vlak(d, uit, dik-uit, mat) for q in stenen_uit(vak, lijnen, gat) for d in delen(q.buffer(-voeg/2, join_style=2))]


def ringband(g, cx, cy, banden, a0, a1, vak=None, onder=0, mat=N, voet=None):
    """Vlakke banden van een boog, gesneden op `vak`: banden = [(binnenstraal, buitenstraal, voorvlak), ...]."""
    for r0, r1, u in banden:
        q = Polygon([*cirkelboog(cx, cy, r1, a0, a1, stap=3), *cirkelboog(cx, cy, r0, a1, a0, stap=3)]).buffer(0); q = unary_union([q, *[box(cx+s*r0, cy-.1, cx+s*r1, voet) for s in (1, -1)]]) if voet else q; q = q.intersection(g.vorm(vak)) if vak is not None else q; [g.vlak(d, u, .4-onder, mat) for d in delen(q)]


def nokligt(g, x0, y0, x1, y1, uit, hoog, mat=N):
    """Een diamantkop met een liggende nok."""
    h = min((y1-y0)/2, (x1-x0)/2-.05); y = (y0+y1)/2; nokkop(g, [(x1, y0), (x1, y1), (x0, y1), (x0, y0)], (x1-h, y), (x0+h, y), uit, hoog, mat)


def triglief(g, x0, x1, y0, y1, uit, dik=2., vak=None):
    """Een triglief: twee hele en twee halve groeven; `vak` = (links, rechts) snijdt hem af."""
    b = (x1-x0)/6; p = [(x0, uit-.4), (x0, uit+dik*.4), (x0+b*.5, uit+dik), (x0+b*1.5, uit+dik), (x0+b*2, uit+dik*.3), (x0+b*2.5, uit+dik), (x0+b*3.5, uit+dik), (x0+b*4, uit+dik*.3), (x0+b*4.5, uit+dik), (x0+b*5.5, uit+dik), (x1, uit+dik*.4), (x1, uit-.4)]
    q = Polygon(p); q = q.intersection(box(vak[0], -99, vak[1], 99)) if vak else q; [staand(g, list(d.exterior.coords)[:-1], y0, y1) for d in delen(q)]


def druppels(g, x0, x1, y0, y1, n, uit, r=1.4):
    for i in range(n): g.draai(x0+(x1-x0)*(i+.5)/n, y1, r, f'p{y1-y0:.1f}-{r*.4:.2f}', uit)


def rankboog(g, cx, cy, r, h, a0, a1, n, uit, d=1., bloemen=5):
    """Rankwerk langs een cirkelboog van graden a0 naar a1 (0 is de top, met de klok mee): een golvende steel met n voluten."""
    b = r*math.radians(a1-a0); w = b/n; R = min(w*.46, h*.84); t0 = math.radians(a0); P = lambda u, v: (cx+(r-v)*math.sin(t0+u/r), cy-(r-v)*math.cos(t0+u/r)); q = lambda u: a0+math.degrees(u/r)

    def maak():
        steel(g, [P(w*n*i/(n*8), h*.8*math.cos(math.pi*i/8)) for i in range(n*8+1)], d, d, uit, 1.2)
        for i in range(n):
            s = 1 if i % 2 == 0 else -1; u = w*(i+.5); steel(g, [P(u+x, y) for x, y in voluut(0, 0, R, s, 180, 1.2, 18, .34)], d*.95, d*.6, uit, 1.2); bloem(g, *P(u, 0), R*.56, bloemen, uit, N, 1)
            for a, l in ((35, .8), (100, .7)): bloemblad(g, *P(u+w*.46, -s*h*.05), R*l, R*.42, (a if s > 0 else 180-a)+q(u+w*.46), None, uit, .8)
            t = math.radians(200); bloemblad(g, *P(u+R*math.cos(t), -s*R*math.sin(t)), R*.6, R*.34, (-40 if s > 0 else 220)+q(u), None, uit, .8)
    g.samen(maak)


def grond(g, x0, x1, y, uit=14, diep=60, dik=4): g.vlak((x0, y, x1, y+dik), uit, diep)


# ---- Arcaden ----
def fig_1(g):
    # 1: gladde penanten met een imposte, een archivolt van twee banden en een cordonlijst met borstwering.
    m, r, Y, T = 283.4, 68, 289, 44; X = (108, 283.3); O = [poort(m-r, m+r, 300, Y), poort(78.5-r, 78.5+r, 300, Y)]; c = 180.3; w = 33.75; L = 'r6+2.4 r8.6+1.4 r1+.8 z4.6+3.4 r3.2+.8'
    g.vlak((X[0], 106, X[1], 294), 0, T, N, O); g.vlak((c-w, 293, c+w, 484), 0, T); g.lijst([(m-r, 293.6), (m-r, Y), *cirkelboog(m, Y, r, 180, 90, stap=4)[1:]], L, 0, 0)
    a = math.degrees(math.acos((X[0]-78.5)/r)); g.lijst([*cirkelboog(78.5, Y, r, a, 0, stap=4)[:-1], (78.5+r, Y), (78.5+r, 293.6)], L, 0, 6)
    kap_(g, c-w, c+w, 317, 'r12+1.2 r1.2+1 h5.6+5.6 r4.6+1.4', 0, T); kap_(g, c-w, c+w, 484, 'r17+5.4 z4.6-3.6 r2.6-.6', 0, T); k = dict(links=0, rechts=0)
    kap_(g, *X, 187, 'r12+2.4 r2.4+1 z5.2+3 r1.4+.8 k5.6+4.6 r4+1 r18+8 p2.4-9', 0, T, **k); g.vlak((X[0], 105, X[1], 142), 3, T); kap_(g, *X, 107, 'r.8+.8 h3.2+2.8 r7.6+1.2', 3, T, **k); grond(g, 104, 284, 484.4)


def fig_2(g):
    # 2: boog van blokken met knieën en een Dorisch hoofdgestel met trigliefen en metopen.
    m, r, Y, T = 283.4, 66.3, 289, 44; M = 480.8; X = (283.4, 482); c = 382.2; w = 32.4; K = r+4.3; k = dict(links=0, rechts=0)
    g.vlak((X[0], 188, X[1], 295), -4.2, T, N, [poort(m-r, m+r, 300, Y), poort(M-r, M+r, 300, Y)]); g.vlak((c-w, 294, c+w, 487), -4.2, T); g.vlak((X[0], 100, X[1], 189), 0, T); F = 'h4.3+4.2'
    g.lijst([*cirkelboog(m, Y, r, 90, 0, stap=4)[:-1], (m+r, Y), (m+r, 296)], F, -4.2, 0); g.lijst([(M-r, 296), (M-r, Y), *cirkelboog(M, Y, r, 180, 90, stap=4)[1:]], F, -4.2, 0)
    g.lijst([(c-w, 316), (c-w, 468)], F, -4.2, 0); g.lijst([(c+w, 468), (c+w, 316)], F, -4.2, 0); gat = unary_union([poort(q-K, q+K, 300, Y) for q in (m, M)]); lijnen = []
    knie = [(15, 277), (20, 260.5), (27, 243), (35, 225.5), (47.2, 207.5)]
    for i, (d, y) in enumerate(knie):
        a = math.radians(7+12.7*i); p = (m+K*math.cos(a), Y-K*math.sin(a)); lijnen.append([p, (c-d, y), (c+d, y), (2*c-p[0], p[1])])
    a = math.radians(70.5); p = (m+K*math.cos(a), Y-K*math.sin(a)); lijnen += [[p, (c-64.2, 188)], [(2*c-p[0], p[1]), (c+64.2, 188)]]
    for d, y0, y1 in ((37.5, 189, 207.5), (28.6, 207.5, 225.5), (18.8, 225.5, 243), (10.2, 243, 260.5), (0, 260.5, 277)): lijnen += [(c+s*d, y0, c+s*d, y1) for s in ((1, -1) if d else (1,))]
    voegwerk(g, (X[0], 189, X[1], 296), lijnen, gat); voegwerk(g, (c-w+4.3, 316, c+w-4.3, 468), [(330, y, 430, y) for y in (332.6, 350, 367.4, 384.5, 401.6, 418.6, 435.4, 452)])
    kap_(g, c-w, c+w, 317.4, 'r.6+.8 t3.2+1.8 r3.6-.2 r1.4+1.4 k4.6+3 r1.2+.8 z4+2.6 r3+1.2', 0, T); kap_(g, c-w, c+w, 487, 'r16.6+4.4 k2.6-3 r1.4-1', 0, T)
    for x0, x1, s in ((284, 296.6, 1), (469.8, 481.9, -1)): g.consool(x0, x1, 189.6, 222.6, 11, 6, 0); [bloemblad(g, x0+(x1-x0)*t, 214, 17, 5, 0, 3, 7, .6) for t in (.24, .74)]; bloemblad(g, (x0+x1)/2, 216, 24, 5.4, 0, 3.4, 7.4, .6)
    # het hoofdgestel
    kap_(g, *X, 189.5, 'r8.4+1.4 r11.6+1 r3.6+1.6 r27-2.6 r3+2 k3.6+2.4 r1.4+.8 r10.4+1 r1+1 k3.6+3 r5.6+5.4 r.8+.8 z8.4+5.4 r2.4+1', 0, T, **k); g.sier('hond', 14, (284, 119, 481.6, 126.4), 7.6, 1.2)
    for x in (283.4, 333.7, 383.5, 433.5, 483): a, b = max(x-11.3, X[0]), min(x+11.3, X[1]); triglief(g, x-11.3, x+11.3, 139.4, 166, 1.4, 2.2, X); g.vlak((a, 169.4, b, 171.2), 4.6, 2); n = round((b-a)/3.75); druppels(g, a, b, 171, 174.6, n, 3.4)
    for x in (359, 458.6): g.knop(x, 152.6, 11.6, 'r2.6+1.8 h1.8-1.2 r1.6 k1.6+1.4 h1.8-1.8 r.6 k1.4+1.8', 1.4)
    bol(g, 409, 154.6, 9, 1, 6.6, hoog=5, uit=1.4); steel(g, [(399, 151), (404, 152.6), (409, 153), (414, 152.6), (419, 151)], 1.1, 1.1, 2, 1.4); g.draai(409, 164, 3.4, 'r1.2 h2.4-1.8', 1.8)     # een schaal
    bol(g, 306, 151, 6.6, 8.6, 6, hoog=5, uit=1.4); steel(g, vloei([(299, 144), (304, 139.6), (312, 140.6), (316.6, 147), (317.6, 156)], 4), 1.8, 1.2, 1.4, 1.5); steel(g, [(298.6, 158.4), (308, 156.4), (321, 157.4)], 1.4, 1, 2.6, 1.4)   # een helm
    bloemblad(g, 300, 160, 9, 4, 100, 2, 1.4, .8); bloemblad(g, 312, 160, 8, 3.6, 120, 2, 1.4, .8); grond(g, 284, 486, 487.4)


BOOG_34 = 586, 885.5, 735.75, 108.75, 283, 58, 148                          # hart van beide penanten, van de boog, straal, geboorte, dikte, buitenstraal
KAP_34 = 'k5.4+3.4 r.6+.6 r6.8+3.6 r.8+.8 z4.6+3.6 r3.4+.8'


def penant_34(g, c, x0, x1):
    """Een zware penant met ronde banden, met de lijst erboven en de vloer eronder van x0 tot x1."""
    T = BOOG_34[5]; g.vlak((c-41, 280, c+41, 489), 0, T); [kap_(g, c-41, c+41, y, 'k3+5.4 r11.4 k3-5.4', 0, T) for y in (343, 377.8, 412.2)]; kap_(g, c-41, c+41, 489, 'r37+7.4 r11.6-2 h7.4-3.2 r3-.8', 0, T); kap_(g, c-41, c+41, 308.8, 't4.6+3', 0, T); kap_(g, c-41, c+41, 297.4, 'r.8+2.4 k7.4+7 r8+.8', 0, T)
    kap_(g, x0, x1, 120.5, KAP_34, 0, T, links=0, rechts=0); grond(g, x0-7 if c < 700 else x0, x1 if c < 700 else x1-2, 489.4, 16, 76)


def fig_3(g):
    # 3: een zware penant met ronde banden en een boog van bossage, tot aan de halve sluitsteen.
    p3, p4, m, r, Y, T, R = BOOG_34; x0 = 491; M0 = m-(p4-p3); O = lambda q: poort(q-r, q+r, 290, Y); g.vlak((x0, 100, m, 282), -2.4, T, N, [O(M0), O(m)]); hoek = [9.3*i for i in range(10)]; vak = box(x0, 120, m, 282)
    for q, s in ((m, 1), (M0, -1)):
        S = [ringsteen(q, Y, r, R, *((180-a, 180-e) if s > 0 else (e, a))).intersection(vak) for a, e in zip(hoek, hoek[1:])]; kussens(g, [d for v in S for d in delen(v) if d.area > 20], 2.6, 3.2, 1.1, diep=3)
    J = [120.5, 136.5, 155.5, 174.5, 192.5, 211, 228.5, 247.5, 265.5, 281.4]; weg = unary_union([Point(q, Y).buffer(R, quad_segs=24) for q in (M0, m)])
    kussens(g, [d for a, e in zip(J, J[1:]) for d in delen(box(x0, a, m-13, e).difference(weg)) if d.area > 24], 2.6, 3.2, 1.1, diep=3); wigsteen(g, (723.6, m), (726.8, m), [(9, 120.6), (7, 172.8)], T); penant_34(g, p3, x0, m)


def fig_4(g):
    # 4: dezelfde penant met lagen die beurtelings vooruitsteken en om de hoek de boog in lopen; de sluitsteen heeft een kop.
    p3, p4, m, r, Y, T, _ = BOOG_34; x1 = 978; M2 = m+(p4-p3); O = lambda q: poort(q-r, q+r, 290, Y); g.vlak((m, 100, x1, 282), 0, T, N, [O(m), O(M2)])
    kn = [(41, 281.5), (42.4, 265), (47, 246.5), (48, 227.5), (55.5, 209), (64, 190.5), (75.5, 172.5), (90.5, 154), (108.5, 135)]; rand = box(m, 0, x1, 999)
    for i in (1, 3, 5, 7):
        (d0, y0), (d1, y1) = kn[i], kn[i+1]; a, e = 9.3*i, 9.3*(i+1); C = lambda s, f, h: ((m if s < 0 else M2)-s*(r-h)*math.cos(math.radians(f)), Y-(r-h)*math.sin(math.radians(f))); b = lambda s: [C(s, a, 0), C(s, a+.7, 3.6), C(s, a+2.4, 5.6), C(s, e-2.4, 5.6), C(s, e-.7, 3.6), C(s, e, 0)]
        q = Polygon([(p4-d0, y0), *b(-1), (p4-d1, y1), (p4+d1, y1), *b(1)[::-1], (p4+d0, y0)]).buffer(0).intersection(rand); [g.vlak(d.buffer(-u, join_style=2), v, T-u) for d in delen(q) for u, v in ((.2, 4), (1, 5.2), (2.2, 6))]
    wigsteen(g, (m, 755), (m, 750), [(9, 120.6), (8, 165), (8, 173), (5.6, 178.6), (1, 181)], T); u = 8.4
    for d, y, l, b, a in ((5, 143, 11, 5, -20), (9, 143, 10, 5, 8), (12, 146, 9, 4.6, 34)): bloemblad(g, m+d, y, l, b, a, 3, u, .4)
    bol(g, m+6, 151, 5.4, 6, 8, hoog=4.6, uit=u); bol(g, m+1.8, 150.6, 1.6, 5, 4, hoog=7.6, uit=u); steel(g, vloei([(m+3, 145), (m+7, 143.8), (m+11, 146.6)], 4), 1.1, .8, u+3.6, 1.2); bol(g, m+6.6, 147.6, 2, 1.2, hoog=2, uit=u+4)
    steel(g, vloei([(m+1, 156), (m+6, 155.4), (m+11, 158), (m+14, 154)], 4), 1.6, .8, u+3, 1.2); [bloemblad(g, m+d, 157, l, 4.2, a, 3, u, .7) for d, l, a in ((1.6, 21, 176), (5, 17, 172), (8.6, 13, 164))]; penant_34(g, p4, m, x1)


def fig_5(g):
    # 5: penanten en bogen van blokken in verband, met een sluitsteen door de architraaf en een kroonlijst op blokjes.
    p = (165.5, 394.5); r, Y, T = 82.5, 672, 50; X = (107.4, 468); A = [p[0]-114.5, p[0]+114.5, p[1]+114.5]; g.vlak((X[0], 528, X[1], 673.6), -3.2, T, N, [poort(q-r, q+r, 680, Y) for q in A]); L = []
    I = lambda q, a, s: (q+s*r*math.cos(math.radians(a)), Y-r*math.sin(math.radians(a))); kn = [(15, 655.5), (17.4, 639.5), (22, 624), (26.4, 607.4), (34.8, 591), (46.6, 573.6)]
    for c in p:
        for i, (d, y) in enumerate(kn): a = 9.4*(i+1); L.append([I(c-114.5, a, 1), (c-d, y), (c+d, y), I(c+114.5, a, -1)])
        for s in (1, -1): L += [[I(c+s*114.5, a, -s), (c+s*d, 557)] for a, d in ((65.8, 63.4), (75.2, 84), (84, 103.4))]
        for d, y0, y1 in ((23.2, 557, 573.6), (46.6, 557, 573.6), (34.8, 573.6, 591), (25.6, 591, 607.4), (21, 607.4, 624), (17.4, 624, 639.5), (15, 639.5, 655.5)): L += [(c+s*d, y0, c+s*d, y1) for s in (1, -1)]
        L += [(c, 557, c, 573.6), (c, 591, c, 607.4)]
    stenen_(g, (X[0], 557.4, X[1], 672.8), L, unary_union([poort(q-r, q+r, 680, Y) for q in A]), .6, 3.4, 4.2); wigsteen(g, (266, 298), (270.4, 293.6), [(6, 545.6), (5, 590.6)], T)
    for c in p:
        g.vlak((c-32, 672, c+32, 891), -3.2, T); stenen_(g, (c-30.8, 690.8, c+30.8, 870.2), [(c-40, 691+16.28*i, c+40, 691+16.28*i) for i in range(1, 11)]+[(c, 691+16.28*i, c, 691+16.28*(i+1)) for i in range(0, 11, 2)], None, .6, 3.4, 4.2)
        g.vlak((c-34, 673.6, c+34, 691), 2, T+2); g.vlak((c-35, 870.8, c+34.6, 891), 2.6, T+2)
    kap_(g, *X, 557.5, 'r6.4+1.6 r5+1 r.8+.8 r9.6-.4 r.8+6 r1.6+1 r5.6+2 r.6+.6 z6.8+6 r1.8+.8', 0, T, links=2, rechts=0)
    for i in range(14): x = 127.4+25.1*i; g.vlak((x, 535.8, x+8.2, 544.6), 8, -2)
    grond(g, 102, 466, 891.4)


def schild_6(g, c):
    # het wapenvak boven de penant: een lijst met een kapje, een schild met rolwerk en een kleine slinger
    rand_(g, (c-34, 576, c+34, 656.4), 'k1.8+2.6 r1.6 h1.6-1.6 r.8-.6', 0, 1); kap_(g, c-36, c+36, 577, 'r.8+.8 h3.6+4.6 r2.8+1', 1, 4); g.vlak((c-23, 579, c+23, 646.6), 1, 1)
    q = Polygon([(c-16.4, 611), *vloei([(c-16.4, 611), (c-11, 612.6), (c-4, 611), (c, 607), (c+4, 611), (c+11, 612.6), (c+16.4, 611)], 4)[1:], (c+16.4, 627), (c, 639.4), (c-16.4, 627)]).buffer(0); g.vlak(q.buffer(3.6, join_style=2), 2.4, -.8); g.vlak(q, 4.4, -2); rand_(g, q, 'k1+.8 h1-.8 r.2', 4.4, 1)
    for s in (1, -1):
        krul(g, c+s*7.8, 603, 6.6, -s, 0 if s > 0 else 180, 1.3, .3, [(c+s*15.6, 611), (c+s*15, 606)], 1.8); lint(g, vloei([(c, 593.4), (c+s*10, 594.6), (c+s*19, 593), (c+s*24, 588.4)], 4), 3.6, 2, 1.4); krul(g, c+s*19.4, 588.6, 3.4, -s, 270, 1.1, .34, None, 2)
        steel(g, vloei([(c+s*20, 611), (c+s*18.6, 618), (c+s*21, 625), (c+s*20, 631), (c+s*13, 637)], 4), 1.6, 1, 1.8, 1.4); [bloemblad(g, c+s*x, y, 8, 4, s*a, 2, 1.4, .7) for x, y, a in ((14, 641, 120), (12, 640, 60), (18, 634, 20), (19, 607, 10), (18, 612, 170))]
        bloem(g, c+s*14.6, 582.6, 5.4, 5, 1.6, N, 1); bloemblad(g, c+s*8, 585, 8, 4, -s*70, 2, 1.4, .7); bloemblad(g, c+s*18, 586, 7, 3.6, s*130, 2, 1.4, .7)
    slinger(g, c-13, 583, c+13, 583, 5, 2.6, 2); bol(g, c, 582, 4.6, 5, hoog=4.4, uit=1.6); [bloemblad(g, c, 588, 9, 4.4, a, 2.2, 1.6, .6) for a in (-60, 0, 60)]


def fig_6(g):
    # 6: brede penanten met diamantkoppen op een voetstuk, een archivolt en vakken met een wapenschild tussen de bogen.
    p = (598.5, 860.5); r, Y, T = 68, 657, 62; X = (482, 970); A = [p[0]-131, p[0]+131, p[1]+131]; k = dict(links=0, rechts=0); L = 'r3.6+1 r.6+.8 r9.4+.8 r1+1 z4.4+2.4 r1.6+.6'; gat = [poort(q-r, q+r, 670, Y) for q in A]; Z = []
    for c in p:
        for s in (1, -1): q = box(*sorted((c+s*41.5, c+s*131))[:1], 576.6, sorted((c+s*41.5, c+s*131))[1], 657).difference(Point(c+s*131, Y).buffer(93, quad_segs=30)); q = next(d for d in delen(q) if d.distance(Point(c+s*43, 580)) < .1); q.area and Z.append(q.intersection(box(X[0], 0, X[1], 999)))
    g.vlak((X[0], 522, X[1], 657), 0, T, N, [*gat, *Z])
    for q in Z: g.vlak(q, -3, T-1); treden_(g, q, [(1.5, -.8), (3, -1.8)]); d = q.buffer(-5.4, join_style=2, mitre_limit=8); [g.vlak(e, -1, 4) for e in delen(d)]; [g.vlak(e, .2, 2) for e in delen(d.buffer(-2, join_style=2))]
    a0 = math.degrees(math.acos((X[0]-A[0])/r)); a1 = math.degrees(math.acos((X[1]-A[2])/r))
    g.lijst([*cirkelboog(A[0], Y, r, a0, 0, stap=4)], L, 0, 6); g.lijst(cirkelboog(A[1], Y, r, 180, 0, stap=4), L, 0, 0); g.lijst(cirkelboog(A[2], Y, r, 180, a1, stap=4), L, 0, 7)
    wigsteen(g, (722.4, 737.6), (724, 736), [(10, 569.6), (9, 586), (7, 591.6)], T); [g.vlak([(x0, 570.6), (x0+1.8, 570.6), (x1+1.8, 586), (x1, 586)], 11, -8) for x0, x1 in ((725.6, 726.4), (732.6, 731.8))]; [schild_6(g, c) for c in p]
    kap_(g, *X, 569.5, 'k4+2.6 r1+.8 r3+.6 r3.6+.8 r8.4-2.6 r1+.8 z3+2 r8.6+.6 r.8+4.4 r1.4+.6 r5.4+2.6 r.8+.8 z6.4+4.6 r3+.8', 0, T, **k); g.tanden(X[0], X[1], 537.4, 545, 106, 5.4, 3, .6)
    for c in p:
        g.vlak((c-63, 656, c+63, 830), 0, T); kap_(g, c-63, c+63, 682.4, 'r1+1.4 t3+1.6 r1 r10.2-1 r1+1.4 r.8+.6 z5.2+4.6 r3.2+1.2', 0, T); [bol(g, c+18.2*i, 672.2, 4.3, 4.3, hoog=2.6, uit=.4) for i in range(-3, 4)]
        for i, (y0, y1) in enumerate(((683.6, 701.6), (704.2, 722.4), (725.2, 743.2), (746, 764), (767, 784.8), (787.6, 805))):
            d = 23 if i % 2 else 33; g.vlak((c-d+2.6, y0, c+d-2.6, y1), 2, -.2)
            for s in (1, -1): x0, x1 = sorted((c+s*d, c+s*60.4)); g.vlak((x0, y0, x1, y1), 2, -.2); nokligt(g, x0+.5, y0+.5, x1-.5, y1-.5, 2, 4.6)
        V = [(c-61.5, c-20.5), (c-17.5, c+17.5), (c+20.5, c+61.5)]; g.vlak((c-65, 827, c+65, 896), 2, T+2); kap_(g, c-65, c+65, 828.4, 'r1.2+.8 r3+.8 h3.8+6 r.6+.6 k7.6-3.6 r1-1.4 h3.4-3 r2.4-.8', 2, T+2); kap_(g, c-65, c+65, 896, 'r18+7.7 z5.4-4.6 r3.4-.8', 2, T+2)
        for a, e in V: rand_(g, (a, 830.6, e, 865.4), 'k1.6+1.6 r1 h1.6-1.4 r.6-.4', 2, 1); nokligt(g, a+5, 835.6, e-5, 860.4, 2.2, 5)
    grond(g, 478, 966, 896.4, 20, 78)


def fig_7(g):
    # 7: slanke penanten met een verdiept vak op een voetstuk; de archivolten lopen tegen elkaar aan.
    p = (141.3, 408.8); r, Y, T = 116.2, 1163, 38; X = (103, 455); A = [p[0]-133.75, p[0]+133.75, p[1]+133.75]; k = dict(links=0, rechts=0); g.vlak((X[0], 922, X[1], 1176.8), 0, T, N, [poort(q-r, q+r, 1190, Y) for q in A]); L = 'r9.6+1.4 r2+1.2'
    a0 = math.degrees(math.acos((X[0]-A[0])/r)); a1 = math.degrees(math.acos((X[1]-A[2])/r)); E = [(134.5, 135.6, 2.8), (135.6, 136.8, 3.6), (136.8, 138.2, 4.4)]
    g.lijst([*cirkelboog(A[0], Y, r, a0, 0, stap=4), (A[0]+r, 1176.6)], L, 0, 6); g.lijst([(A[1]-r, 1176.6), *cirkelboog(A[1], Y, r, 180, 0, stap=4), (A[1]+r, 1176.6)], L, 0, 0); g.lijst([(A[2]-r, 1176.6), *cirkelboog(A[2], Y, r, 180, a1, stap=4)], L, 0, 7)
    for q, v in zip(A, ((X[0], p[0]), p, (p[1], X[1]))): ringband(g, q, Y, [(127.7, 134.6, 1.6), *E], 180, 0, box(v[0], 0, v[1], 1200), voet=1176.6)
    kap_(g, *X, 1019.6, 'r5.6+1.4 r7.4+1 r6.6+1 r.4+.8 k3+2.2', 0, T, **k); kap_(g, *X, 949, 'h4.4+3 r4.8+.8 r1.6+1 k4.6+3.8 r1.8+.8 r8.4+7 r.6+.6 k3.4+1.6', 0, T, **k)
    for c in p:
        w = 17.5; P = box(c-13, 1221, c+13, 1406.4); g.vlak((c-w, 1175, c+w, 1422), 0, T, N, [P]); inzet(g, P, 0, 'k1.2+1.2 r.5-1.7 h3-3 r.4', -3.6, N, T); kap_(g, c-w, c+w, 1194.4, 'h4.2+6.4 r6.8+2.6 r.8+1 z2+1.6 r4+1.4', 0, T); kap_(g, c-w, c+w, 1216.4, 't3.4+2.6', 0, T); kap_(g, c-w, c+w, 1420.4, 'r.4+6 h4.4-3 r4.4-.6', 0, T)
        Q = box(c-21.6, 1434, c+21.6, 1454); g.vlak((c-24.5, 1428, c+24.5, 1483.4), 7, T+7, N, [Q]); inzet(g, Q, 7, 'k1+1 r.5-1.6 h2.4-2.4 r.4', 3.9, N, T+7); kap_(g, c-24.5, c+24.5, 1431.4, 'h4.4+3 r1.2+.8 k2.4+3 r.8 k2.2-1.6', 7, T+7); kap_(g, c-24.5, c+24.5, 1483.4, 'r15+9.6 h8-7 r3.2-.8', 7, T+7)
    grond(g, 95, 457, 1483.8, 24, 60)


def wapen_8(g, c):
    # de zwik van fig. 8: een schild met rolwerk, rozen aan een lint en ranken naar de zijkanten
    u = .2; q = Polygon([(c, 1038), *vloei([(c, 1038), (c+3.6, 1043.6), (c+10, 1045.6), (c+13, 1043)], 4)[1:], *vloei([(c+13, 1043), (c+13, 1056), (c+9, 1066), (c, 1075)], 4)[1:], *vloei([(c, 1075), (c-9, 1066), (c-13, 1056), (c-13, 1043)], 4)[1:], *vloei([(c-13, 1043), (c-10, 1045.6), (c-3.6, 1043.6), (c, 1038)], 4)[1:-1]]).buffer(0); g.vlak(q, 2.6, 0)
    [bol(g, c+d, 1054.8, 2.7, 2.7, hoog=2.2, uit=2.6) for d in (-8, 0, 8)]; [g.vlak((c-b, y, c+b, y+1.2), 3.4, -2) for b, y in ((10.6, 1060.6), (9.6, 1063), (7.6, 1065.4), (5.4, 1067.8))]
    for s in (1, -1):
        krul(g, c+s*10, 1042, 3.4, s, 180 if s > 0 else 0, 1.1, .4, vloei([(c, 1036.6), (c+s*2.6, 1041), (c+s*6, 1043.4)], 4), 2); steel(g, vloei([(c+s*13, 1040), (c+s*14.4, 1048), (c+s*13.6, 1058), (c+s*9, 1067), (c, 1076)], 5), 1.4, 1.2, 1.4, 1.4)
        steel(g, vloei([(c+s*11.6, 1028), (c+s*20.6, 1036), (c+s*24, 1046), (c+s*22.6, 1057), (c+s*20, 1063)], 4), .7, .7, u, 1.4); [bloem(g, c+s*x, y, f, 5, u+.6, N, 2) for x, y, f in ((11.8, 1027.6, 5), (20.8, 1036.2, 4.8), (24.4, 1046.4, 5.4), (22.8, 1057.4, 5))]
        steel(g, vloei([(c+s*29, 1065.4), (c+s*22, 1063.6), (c+s*17.6, 1068), (c+s*13, 1077), (c+s*6, 1081), (c, 1080)], 4), 1.3, 2.4, u, 1.5); krul(g, c+s*44.4, 1035.6, 8.8, -s, 0 if s < 0 else 180, 1.3, .24, vloei([(c+s*22, 1036), (c+s*28.6, 1031), (c+s*33, 1026)], 3), u, N, 0); bloem(g, c+s*44.4, 1035.6, 5, 5, u, N, 2)
        steel(g, vloei([(c+s*30, 1031), (c+s*38, 1023), (c+s*49, 1022.6), (c+s*58, 1028), (c+s*66, 1029)], 4), 1.5, 1, u, 1.4); bloem(g, c+s*64.4, 1025.6, 5, 5, u+.4, N, 2); steel(g, vloei([(c+s*66, 1029), (c+s*72, 1026), (c+s*77, 1023)], 4), 1, .6, u, 1.4); bol(g, c+s*76.4, 1023.6, 3, 3, hoog=2.4, uit=u)
        [bloemblad(g, c+s*x, y, l, 4.4, s*a, 2.2, u, .7) for x, y, l, a in ((52, 1029, 9, 120), (34, 1030, 9, 20), (55, 1024, 7, 40), (36, 1041, 9, 150), (68, 1025, 6, 60))]; steel(g, vloei([(c+s*33, 1044), (c+s*37, 1048), (c+s*32.4, 1052), (c+s*31, 1057)], 4), .9, .5, u, 1.3)
        bloemblad(g, c+s*1, 1083, 12, 6, s*78, 2.6, u, .7); bloemblad(g, c+s*1.4, 1092, 9, 5.4, s*150, 2.6, u, .7); bol(g, c+s*4.2, 1097.6, 4, 4, hoog=3, uit=u); bloemblad(g, c+s*1, 1103, 6, 3.6, s*120, 2, u, .7)
    bol(g, c, 1033.8, 6.6, 3, hoog=3.6, uit=1); steel(g, vloei([(c-8, 1031), (c-4, 1024.6), (c+4, 1024.6), (c+8, 1031)], 4), 1.2, 1.2, u, 1.5); bloemblad(g, c, 1098, 14, 5, 180, 2.6, u, .8)


def fig_8(g):
    # 8: rijke bogenrij: ranken op de archivolten, wapens in de zwikken, pilasters met kralen langs de vakken en een fries met blokjes.
    p = (579.5, 868.5); r, Y, T = 120.5, 1165, 42; X = (478, 968); A = [p[0]-144.5, p[0]+144.5, p[1]+144.5]; k = dict(links=0, rechts=0); g.vlak((X[0], 926, X[1], 1166), 0, T, N, [poort(q-r, q+r, 1190, Y) for q in A]); L = 'r4.6+1.2 r.4+.4 k1.6+1 r.6'
    a0 = math.degrees(math.acos((X[0]-A[0])/r)); a1 = math.degrees(math.acos((X[1]-A[2])/r)); g.lijst(cirkelboog(A[0], Y, r, a0, 0, stap=4), L, 0, 6); g.lijst(cirkelboog(A[1], Y, r, 180, 0, stap=4), L, 0, 0); g.lijst(cirkelboog(A[2], Y, r, 180, a1, stap=4), L, 0, 7)
    for q, v, t in zip(A, ((X[0], p[0]), p, (p[1], X[1])), ((90-a0+2, 88.6, 9), (-88.6, 88.6, 30), (-88.6, 90-a1-2, 9))):
        ringband(g, q, Y, [(127, 143, .7), (142.4, 144.6, 2.4), (144.6, 149, 1.6), (149, 150.2, 2.4), (150.2, 151.6, 3)], 180, 0, box(v[0], 0, v[1], 1200)); dieper(g, 1.2, lambda: rankboog(g, q, Y, 135, 6.4, *t, .7, 1.1), .7)
    dieper(g, 1.2, lambda: [wapen_8(g, c) for c in p])
    # architraaf, fries en kroonlijst
    kap_(g, *X, 1020.8, 'r2.2+1.2 r9.6-.8 r3.6+3 r11-.8 r4.2+.8 r1.4+1 k3.4+2.4 r1.2+.8 r3+1', 0, T, **k); parels(g, [(X[0]+1, 992.2), (X[1]-1, 992.2)], 9, 1.7, 3.2)
    for i in range(13): x = 509.4+36.1*i; g.vlak((x-6.8, 1009, x+6.8, 1018.6), 2, -.2); [bloemblad(g, x+d, 1018, 8.6, 4, a, 1.8, 2, .5) for d, a in ((-3, -14), (0, 0), (3, 14))]
    kap_(g, *X, 953.4, 'r3.6+1 h4.4+2.6 r4.6+1 r1.6+.6 r4.4+.4 r1.2+2.6 r.8+2.4 r5.4+2 r.4+.6 k3+1.6', 0, T, **k); eirij(g, (X[0]+3.4, 937, X[1]-3.4, 937, 61), 2.2, 5.6, 2.2)
    for c in p:
        w = 24; V = [(1203, 1294.6), (1299, 1337), (1342, 1432.6)]; Q = [box(c-19, a, c+19, e) for a, e in V]; g.vlak((c-w, 1164, c+w, 1474), 0, T, N, Q)
        for q in Q: inzet(g, q, 0, 'r.6-.6 r3.6-.6 k1+.8 r.4-.6', -2.2, N, T); x0, y0, x1, y1 = q.buffer(-2.4, join_style=2).bounds; parels(g, [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], 6.3, 1.4, -1)
        for s in (1, -1): g.vlak((*sorted((c+s*20.8, c+s*24))[:1], 1204, sorted((c+s*20.8, c+s*24))[1], 1434), .8, -.2)
        # het kapiteel
        kap_(g, c-w, c+w, 1200.6, 't3+1.8', 0, T); kap_(g, c-w, c+w, 1197.6, 'r13+.4 h5.6+2.4 r1.4+1', 0, T); kap_(g, c-w, c+w, 1178, 'r2.4+4.4 r1+.8 k5.6+2 r1+.6 r1.4+.4 r2.4+.8', 0, T); g.sier('blad', 9, (c-29, 1169.6, c+29, 1174.4), 6.4, 1.2)
        for x in (-15.6, 15.6): acanthus(g, c+x, 1180, 1197.4, 13, .8)
        for s in (1, -1): krul(g, c+s*25, 1183.6, 4.4, s, 180 if s > 0 else 0, 1.3, .3, vloei([(c+s*8, 1195), (c+s*14, 1184), (c+s*19, 1180)], 4), 3); bloemblad(g, c+s*22, 1196.6, 13, 6, s*12, 3, .6, .7)
        palmet(g, c, 1197, 15, 12, 7, .8, N, 0); bloem(g, c, 1181.6, 3.8, 5, 3, N, 1); kap_(g, c-w, c+w, 1473.8, 'r3.6+7.6 r8-.6 t4.6+1.2 r1.2-1.4 z6-2.6 r2+.4 h4-1.4 t4+1.6 r3.4-.6', 0, T)
    grond(g, 470, 966, 1474.2, 20, 60)


@blad('054L', 'Arcaden: acht bogenrijen op penanten, van gladde boog en bossage tot pilasters met kralen, ranken en wapenschilden', (18, 5), 1535)
def _(b, H): g = Gevel(b, H); [dieper(g, 1.6, lambda: f(g)) for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8)]
