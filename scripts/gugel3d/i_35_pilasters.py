"""Plaat I.64, Pilasters: negen hele pilasters, vier onderbroken, tien losse kapitelen en twee pilasterconsoles, met holle groeven, holle dekplaten en geboetseerd bladwerk."""
from i_34_topversieringen import *
from smeed import rol_

W_ = 8                                                                                       # zo ver steekt alles in de muur


def _diep(k):
    """Rek de diepte van een hele figuur k keer op vanuit de achterkant, zodat vlak snijwerk en ondiepe velden goed uitkomen."""
    def om(doe):
        def teken(g): i = len(g.b.d); doe(g); d = g.b.d[i:]; del g.b.d[i:]; g.b.d.append({'g': d, 'm': [1, 0, 0, 0, 0, k, 0, round(W_*(1-k), 3), 0, 0, 1, 0]})
        return teken
    return om


def st(g, c, b, u, P, links=1, rechts=1, dik=W_):
    """Leden rondom een pilaster met de as c: P geeft per hoogte de halve breedte; bij halve breedte b ligt het voorvlak op u. Geeft de voorkant terug als drager voor snijwerk."""
    f = lambda p: [f(q) for q in p] if isinstance(p, list) else (*p[:3], round(p[3]-b, 2)) if p[0] == 't' else (round(p[0]-b, 2), p[1])
    q = [f(p) for p in P]; omtrek(g, c-b, c+b, -u, dik, q, links, rechts); return [(u+a, y+i*1e-3) for i, (a, y) in enumerate(omtreklijn(q))]


def dek(g, c, r, u, hol, P, dik=W_):
    """Een dekplaat met een holgebogen voorkant: halve breedte r, op de hoeken u en in het midden u-hol voor de muur; P = [(halve breedte, y), ...]."""
    q = omtreklijn([[(a-r, y) for a, y in p] if isinstance(p, list) else (p[0]-r, p[1]) for p in P])[::-1]; o, t = q[0][1], q[-1][1]; e = r*.94
    voor = [(c+r, -u)]+[(c+e*math.cos(math.pi*i/20), -(u-hol*(1-abs(math.cos(math.pi*i/20))**2.4))) for i in range(21)]+[(c-r, -u)]; weg = [(c+r, dik), *voor, (c-r, dik)]; i = -4
    if not hol: weg = [(c+r, dik), (c+r, -u), (c-r, -u), (c-r, dik)]
    d = [(v, g.H-y) for v, y in q]+[(i, g.H-t), (i, g.H-o)]; d = [w for j, w in enumerate(d) if w != d[j-1]]; g.zet(N, 5, [round(v, 2) for p in weg for v in p], 1, [round(v, 2) for w in d for v in w])
    kern = Polygon(weg).buffer(i+.6, join_style=2); g.zet(N, 2, round(g.H-o, 2), round(g.H-t, 2), [round(v, 2) for p in list(kern.exterior.coords)[:-1] for v in p])


def groeven(g, c, b, u, y0, y1, n, w, kant, a, e, boven=1, onder=1, dik=W_):
    """Een schacht van y0 tot y1 met n holle groeven van a tot e; boven en onder: 1 is een ronde kop, 0 een rechte."""
    r, d = w/2, w*.4; X = [c-b+kant+r+(2*b-2*kant-w)*i/(n-1) for i in range(n)]; R = (r*r+d*d)/2/d; h = math.asin(min(1, r/R)); O = []
    for x in X:
        k = [(x-r*math.cos(math.pi*i/14), a+r-r*math.sin(math.pi*i/14)) for i in range(15)] if boven else [(x-r, a), (x+r, a)]
        O.append(Polygon(k+([(x+r*math.cos(math.pi*i/14), e-r+r*math.sin(math.pi*i/14)) for i in range(15)] if onder else [(x+r, e), (x-r, e)])))
        g.zet(N, 2, round(g.H-e-(.4 if onder else 0), 2), round(g.H-a+.4, 2), [round(v, 2) for q in [(x+R*math.sin(t), -(u-d-.05+R*(1-math.cos(t)))) for t in (-h+2*h*i/12 for i in range(13))]+[(x+r, dik-1), (x-r, dik-1)] for v in q])
    g.vlak((c-b, y0, c+b, y1), u, dik, N, O, klein=.2)


def krulband(g, P, B, u, d=8, rand=.8, mat=N):
    """Een vlakke band langs P met opstaande randen; B geeft de breedte van begin naar eind, het voorvlak ligt op u."""
    L = [0]
    for p, q in zip(P, P[1:]): L.append(L[-1]+math.dist(p, q))
    m = len(B)-1; b = [B[min(int(t), m-1)]+(B[min(int(t), m-1)+1]-B[min(int(t), m-1)])*(t-min(int(t), m-1)) for t in (m*l/L[-1] for l in L)]; A, E = [], []
    for i, (x, y) in enumerate(P):
        (x0, y0), (x1, y1) = P[max(i-1, 0)], P[min(i+1, len(P)-1)]; l = math.hypot(x1-x0, y1-y0) or 1; nx, ny = -(y1-y0)/l*b[i]/2, (x1-x0)/l*b[i]/2; A.append((x+nx, y+ny)); E.append((x-nx, y-ny))
    v = unary_union([Polygon([A[i], A[i+1], E[i+1], E[i]]).buffer(.03) for i in range(len(P)-1) if Polygon([A[i], A[i+1], E[i+1], E[i]]).area > .01]).buffer(.05).simplify(.02); plaatje(g, v, d, u-d/2, mat)
    for w in (A, E): steel(g, w, rand, rand*.7, u-.2, 1.2, mat)


def voluten(g, c, soort, v, B, u, d=8, rand=.8, schijf=.9):
    """Twee gespiegelde voluutbanden om de as c, met een volle rol tot in de muur achter de krul."""
    P = lijn(soort, v)
    for s in (1, -1): krulband(g, P if s > 0 else [(2*c-x, y) for x, y in P], B, u, d, rand); schijf and plaatje(g, Point(v[0] if s > 0 else 2*c-v[0], v[1]).buffer(v[2]*schijf, quad_segs=10), u-1.6+W_-2, (u-1.6-W_+2)/2, N)


def helft(c, P): return Polygon([(c-x, y) for x, y in P]+[(c+x, y) for x, y in P[::-1]]).buffer(0)


def om(c, P): return [[(c-x, y) for x, y in P], [(c+x, y) for x, y in P]]


def veld(g, vak, uit, maak, cel=.45, glad=.35, drager=None, steil=5):
    k = Klei(vak, cel); maak(k); k.klaar(g, uit, N, glad, drager, 1, steil)


def loof_(k, p, nerf=(), top=3.4, rand=3, basis=.7, b=1.1):
    """Een gebold blad met de omtrek p en ingesneden nerven."""
    k.vorm(p if hasattr(p, 'area') else Polygon(p).buffer(0), top, rand, basis); [k.groef(w, b, top*.5, .6, 1) for w in nerf]


def bloemknop(g, x, y, r, n, uit, tand=0):
    """Een open bloem met n holle bladen om een bol hart; met `tand` zijn de bladen gekarteld."""
    def maak(k):
        for i in range(n):
            a = 2*math.pi*i/n-math.pi/2; e = (math.cos(a), math.sin(a)); m = (-e[1], e[0]); f = lambda l, w: (x+r*(e[0]*l+m[0]*w), y+r*(e[1]*l+m[1]*w)); b = math.tan(math.pi/n)*.93; z = [(.12, .05), (.4, .4*b), (.62, .62*b), (.76, .74*b), (.88, .66*b), (.97, .4*b), (1, .16*b), (.95, 0)]
            if tand: z = [(.12, .05), (.42, .4*b), (.5, .6*b), (.62, .5*b), (.72, .82*b), (.8, .5*b), (.95, .42*b), (.88, .22*b), (1.06, 0)]
            k.vorm(Polygon([f(l, -w) for l, w in z]+[f(l, w) for l, w in z[::-1][1:]]).buffer(0), 3.6, r*.16, 1.2); k.bult(*f(.62, 0), r*.26, r*.26, -1.7); k.rug([f(.2, 0), f(.9, 0)], r*.14, .9)
        k.bol(x, y, r*.25, r*.25, 5, 0, 1.6)
    veld(g, (x-r*1.12, y-r*1.12, x+r*1.12, y+r*1.12), uit, maak, max(.33, r/42))


def pad_krul(a, P, b):
    """Een lijn van krul a door de punten P naar krul b; a en b zijn de getallen van rol_."""
    v, w = (rol_(*a)[::-1] if a else []), (rol_(*b) if b else []); return v[:-1]+vloei([*v[-1:], *P, *w[:1]], 7)+w[1:]


def banden(g, c, P, B, u, d=8, rand=.8, rol=None):
    """Dezelfde krulband links en rechts van de as c; `rol` = (x, y, r) is de rol achter de voluut."""
    for s in (1, -1): krulband(g, P if s > 0 else [(2*c-x, y) for x, y in P], B, u, d, rand); rol and plaatje(g, Point(rol[0] if s > 0 else 2*c-rol[0], rol[1]).buffer(rol[2], quad_segs=10), u-1.6+W_-2, (u-1.6-W_+2)/2, N)


def eieren(g, X, y0, y1, w, uit, hoog=3, pijl=1):
    """Een eierlijst: eieren in een schaal, met pijltjes ertussen."""
    for x in X: bol(g, x, (y0+y1)/2-.4, w*.32, (y1-y0)*.42, hoog=hoog, uit=uit); steel(g, [(x+w*.44*math.cos(math.radians(a)), y0+.6+(y1-y0)*.86*math.sin(math.radians(a))) for a in range(0, 181, 15)], w*.06+.2, w*.06+.2, uit, 1.2, N)
    for a, b in zip(X, X[1:]):
        if pijl: bloemblad(g, (a+b)/2, y0+.6, (y1-y0)*.94, w*.2+.6, 180, 1.4, uit, .6, N)


# ---- De hele pilasters ----
@_diep(1.5)
def fig_1(g):
    c, u = 143.4, 18; dek(g, c, 45, u+7, 0, [(64, 106.8), (64, 108.6), [(63, 109.6), (60, 111.4), (58, 112.4)], (58, 114.6), (56.6, 115.6), (55.4, 118.2), (55.4, 128.4), (52.4, 128.6), [(52, 132), (49.6, 136.6), (46, 139)], (45.4, 139.2), (45.4, 141.6)])
    st(g, c, 40, u, [(41.6, 141.4), [(41.6, 142), (40, 152), (40.2, 164), (41.6, 173.4)]]); D = [(u+2, 141), (u, 152), (u, 164), (u+2, 174)]
    voluten(g, c, 'K', (99.6, 150.4, 7.8, -1, 40, 1.35, 136.6, 166, 5, -1, 235, 1.1, .4), [1.4, 5, 5.6, 5, 1.4], u+8.4, 8, .6)

    def schelp_(k):
        k.vorm(Point(c, 159.6).buffer(18.6).intersection(box(0, 0, 999, 169)), 3.4, 2.4, 1)
        for i in range(9): a = math.radians(-82+164*i/8); k.streng([(c+3*math.sin(a), 167-3*math.cos(a)), (c+15*math.sin(a), 162-15.6*math.cos(a)*1.02)], 1.6, 5, 1, 5.4)
        k.bol(c, 167.6, 4.4, 3, 5.6)
    veld(g, (c-20, 140, c+20, 171), 0, schelp_, .42, .35, D)

    def hoeken(k):
        for s in (1, -1):
            f = lambda *P: [(c-s*x, y) for x, y in P]
            loof_(k, f((43, 157), (39, 154), (33, 155.4), (28, 158), (27, 163), (23.6, 165), (21.6, 169), (18, 173), (42, 173)), [f((39, 172), (38, 165), (37, 158)), f((34, 172), (33, 165), (32, 160)), f((29, 172), (28.4, 168), (28, 164))], 3.4, 2.4); [k.streng(vloei(f((25, 143), (22, 144.6), (20.6, 149), (23, 152), (25.4, 150)), 5), 2.4, 2.6, .4, 1.6)]
    veld(g, (c-46, 140, c+46, 174), 0, hoeken, .42, .35, D)
    for s in (1, -1): plaatje(g, rondom_v([(c-s*x, y) for x, y in ((50, 157), (49.6, 160.4), (45, 161.6), (40, 160), (40, 156), (45, 155))]), u+W_, (u+4-W_+4)/2, N)
    st(g, c, 41.4, u, [(42.6, 173), ('t', 173.4, 179.8, 47.4), (45, 180), (45, 182.4), (42.6, 182.6), (42.6, 184)]); groeven(g, c, 42.6, u+1.2, 183.6, 672, 7, 8.8, 2.8, 187, 671.9, 1, 0); st(g, c, 42.6, u+1.2, [(46.4, 672), (46.4, 707.2)])
    b, U = 44.8, u+3.4; V = box(c-37.4, 714, c+37.4, 926); g.vlak((c-b, 707, c+b, 933.4), U, W_, N, [V]); inzet(g, V, U, 'r1+.4 r3.4-.6 r1.4-2.6 r1.2-1.4', U-4.6, N, 4)

    def pelta(k):
        f = lambda s, P: [(c+s*x, y) for x, y in P]
        k.vorm(helft(c, [(0, 736.6), (4.4, 740.6), (6, 744), (9.4, 746), (13.8, 746), (18.2, 742.8), (21, 737.6), (22.4, 737.6), (22.6, 743.4), (21, 751.8), (17.2, 760), (10.6, 766), (0, 769.2)]), 3.4, 2, 1); k.vorm(helft(c, [(0, 742), (3, 745), (9, 748.6), (14.6, 748.6), (19, 745.6), (18.6, 751), (15, 758), (9, 763), (0, 765.8)]), 3.6, 1.2, 2)
        k.vorm(Point(c, 727).buffer(7).intersection(box(0, 700, 999, 730)), 4, 3, 1); [k.groef([(c+x, 721), (c+x*1.2, 729)], .8, 1.2) for x in (-3.6, 0, 3.6)]; k.vorm(box(c-7.6, 729.6, c+7.6, 732.6), 4.4, 1.4, 1); k.vorm(Polygon([(c-5, 732), (c+5, 732), (c+3, 740), (c-3, 740)]), 3, 1.6, 1)
        for s in (1, -1):
            k.bol(c+s*21, 728.6, 4.4, 4.4, 4); k.vorm(box(c+s*21-4.6, 731.6, c+s*21+4.6, 734), 3.6, 1, 1); k.vorm(box(c+s*21-2.4, 733, c+s*21+2.4, 740), 2.6, 1.2, .8); k.streng(f(s, [(25.6, 734), (27, 742)]), 1.2, 1.4); [k.blad(f(s, [(27.4, y), (27.4+t*1.6, y+7.4)]), 3.4, 2.4, .2, .4) for y in (741, 748.4, 755.8, 762) for t in (1, -1)]
            for i, (x0, y0, x1, y1, x2, y2) in enumerate(((3, 790, 8, 768, 23, 771), (4, 791, 11, 772, 25, 780), (4, 791, 12, 777, 24.6, 787.6), (5, 791, 13, 783, 22, 794.6), (1, 788, 3, 772, 11, 765.6))): k.blad(vloei(f(s, [(x0*.4, y0), (x1, y1), (x2, y2)]), 6), 5, 3, .4, .7, .45)
            for x0, y0, x1, y1, x2, y2 in ((3, 876, 7, 852, 22, 856), (4, 876, 10, 857, 25, 866), (5, 877, 12, 864, 23, 874), (1, 874, 2, 852, 12, 849.6)): k.blad(vloei(f(s, [(x0*.5, y0), (x1, y1), (x2, y2)]), 6), 5, 3, .4, .7, .45)
        k.bol(c, 790, 5, 3.6, 4); k.blad([(c, 876), (c, 851)], 6, 3.4, .5, .7)
    veld(g, (c-30, 718, c+30, 880), U-4.6, pelta, .55)
    g.knop(c, 820.4, 28, 'r4+2.2 r1.6-1.2 r2-.8', U-4.6); g.knop(c, 820.4, 19.6, 'r.6+.4', U-4.4)

    def tablet(k):
        k.vorm(helft(c, [(0, 877.6), (26.6, 877.6), (26.6, 881), (23, 883), (22, 889), (23, 896), (26.6, 898), (26.6, 902), (0, 902)]), 2.8, 1, 2.2)
        for s in (1, -1): f = lambda P: [(c+s*x, y) for x, y in P]; k.streng(vloei(f([(24.4, 906), (22, 902.8), (18.6, 905), (17, 910), (11, 911.6), (6, 908), (2, 904.6)]), 6), 2.4, 2.6, .4); k.streng(lijn('A', (c+s*5.4, 907, 4, s, 90, 1.1, c, 916, c+s*3, 911)), 2.2, 2.4, .4, 1.4)
        k.blad([(c, 904), (c, 916.4)], 5, 3, .5)
    veld(g, (c-29, 876, c+29, 918), U-4.6, tablet, .5); V = box(c-18.4, 881, c+18.4, 898.6); rand_(g, V, 'r1.2+.6 r1-1.6', U-1.6); g.vlak(V, U-3.4, 0, N)
    st(g, c, 44.8, U, [(44.8, 933), (46.4, 933.4), (46.4, 935.6), ('t', 936, 943.6, 49.8), (46.6, 944), (46.6, 946.4), [(45.4, 947), (44.8, 950), (46.4, 953.6)], (49, 953.8), (49, 956), [(55, 956.6), (60, 960), (61.4, 965.6)], (61.4, 966), (61.4, 978), (64.8, 978.4), (64.8, 996.4)]); plaatje(g, (c-74, 996.4, c+80, 998), 60, 14, N)


@_diep(1.7)
def fig_2(g):
    c, u = 248.8, 13; st(g, c, 26.4, u, [(40.4, 107.4), (40.4, 109.6), [(39.4, 112), (36, 115.6)], (35.4, 116), (35.4, 123.8), (33, 124), [(32.4, 128), (28.6, 131.6)], (28.6, 132), (28.6, 135.4), (26.6, 135.8), (26.6, 147.4), (29.4, 147.8), (29.4, 150.6), (28, 151.4), (28, 153.4), (26.6, 153.6), (26.6, 156)])
    groeven(g, c, 26.8, u+.4, 155.8, 526, 6, 5.8, 2, 159.6, 521.2); st(g, c, 26.8, u+.4, [(28, 525.8), (28, 528), ('t', 528.4, 534, 32), (28, 534.4), (28, 632), (31.6, 632.4), (31.6, 635), (29.4, 636), (29.4, 639), (31.6, 640), (31.6, 643), (31.6, 644), [(34.6, 645), (36.4, 648), (36.2, 650.6)], (33.4, 650.8), (33.4, 706), (39, 706.2), (39, 797.4)]); U = u+1.6; F = box(c-13.4, 551.6, c+13.4, 616)
    for s in (1, -1):
        f = lambda P: [(c+s*x, y) for x, y in P]; plaatje(g, Polygon(f([(26, 553.4), (32, 553.4), (35.4, 557), (35.4, 611), (32, 614.6), (26, 614.6)])), 9, U-8.6, N)
        plaatje(g, unary_union([Polygon(f([(0, 544), (4, 543.4), (8, 539), (11, 535.6), (16, 535.4), (20, 538.6), (20, 543), (17, 546), (13.6, 546), (13.4, 552), (0, 552)])), Polygon(f([(0, 615), (13.4, 615), (13.4, 620), (17.4, 622), (17.4, 626), (13.4, 630.6), (8, 628), (4.6, 624), (0, 624)])), Polygon(f([(13, 552), (16, 550.6), (21, 550.4), (25, 553), (25, 558), (21, 561), (13, 560)])), Polygon(f([(13, 607), (21, 606), (25, 609), (25, 614), (20, 617), (13, 616)])), Polygon(f([(13, 577.6), (18, 577), (25.4, 575), (25.4, 591), (18, 589), (13, 588.6)]))]), 2, U+.8, N)
        for x, y, r, k in ((15.6, 540.6, 3.8, 1), (20.6, 556, 3.8, 1), (20.6, 611.4, 3.8, -1)): strip_n(g, rol_(c+s*x, y, r, s*k, 0 if s > 0 else 180, 1.3), 1, U+2.6)
        steel(g, f([(24.6, 560), (24.6, 572), (20, 577)]), .9, .9, U, 1.4, N); steel(g, f([(24.6, 606), (24.6, 595), (20, 590)]), .9, .9, U, 1.4, N); voeglijn(g, *f([(13.6, 583.2), (25, 583.2)]), U+1.8, .6); bloemblad(g, c+s*12, 621, 10, 5, 180-s*24, 2, U+1.6, .6, N)
    g.vlak(F, U+1.6, 1, N, [box(c-10, 555, c+10, 612.6)]); rand_(g, box(c-10, 555, c+10, 612.6), 'r1.4+.8 r.8-1.2', U+1.6); kopvlakken(g, (c-7.6, 557.4, c+7.6, 610.2), (c, 580), (c, 588), U, 4.6)
    V = box(c-28, 657.4, c+28, 699.4); W = u+7; rand_(g, V, 'r1.6+1.4 r1.4-.6', W, 1); kopvlakken(g, (c-25, 660.4, c+25, 696.4), (c-3, 678.4), (c+3, 678.4), W, 7)
    for s in (1, -1): plaatje(g, [(c+s*x, y) for x, y in ((33, 657.4), (37.6, 657.4), (37.6, 660.6), (44.4, 678.4), (37.6, 696.2), (37.6, 699.4), (33, 699.4))], W-2, (W-2)/2, N)


@_diep(1.6)
def fig_3(g):
    c, u = 369.6, 16; A = [(66.4-33.4, 107.6), [(66-33.4, 110), (63.4-33.4, 115), (61.6-33.4, 117.6)], (61.6-33.4, 118), (61.6-33.4, 120.8), (56-33.4, 121.2), (56-33.4, 131.4), [(42.4-33.4, 132), (41-33.4, 136), (37-33.4, 138.6)], (36-33.4, 138.8), (36-33.4, 141.6), (0, 142), (0, 179.6), (4.6, 180), (4.6, 184), (2, 184.4), (2, 187), (0, 187.4), (0, 211.4)]
    omtrek(g, c-73.6, c+73.6, 0, W_, A, 0, 0); omtrek(g, c-33.4, c+33.4, -u, W_, A); st(g, c, 33, u, [[(42, 211.6), (40.6, 214), (36.4, 217)], (35, 217.2), (35, 220), (33, 220.2), (33, 239.2), ('t', 239.4, 243.4, 38), (36, 243.6), (36, 246), (33.6, 246.2), (33.6, 250)])
    for i in range(5):
        x = c-23+11.5*i; V = Polygon([(x-4.4*math.cos(math.pi*j/12), 226.4-4.4*math.sin(math.pi*j/12)) for j in range(13)]+[(x+4.4, 239), (x-4.4, 239)]); g.lijst([(x-4.4, 239), *cirkelboog(x, 226.4, 4.4, 180, 0, stap=15), (x+4.4, 239)], [(0, 1.1), (1.2, 1.1), (1.2, 0)], u, 0, N, 2); bol(g, x, 232, 2.4, 6, hoog=1.2, uit=u)
    b, U = 34.4, u+1.4; r = 25.4; L = lambda y, s: Polygon([(c+24.4*math.cos(t), y+s*22.6*math.sin(t)) for t in (math.pi*i/28 for i in range(29))])
    boogveld = lambda y0, y1, a, e: Polygon([(c-23.6, y0+a), *[(c-23.6+47.2*i/20, y0+a+a*0-(-1 if a < 0 else 1)*0+(abs(a))*(1-(2*i/20-1)**2)*(1 if a > 0 else -1)) for i in range(1, 20)], (c+23.6, y0+a), (c+23.6, y1-e), *[(c+23.6-47.2*i/20, y1-e+(abs(e))*(1-(2*i/20-1)**2)*(-1 if e > 0 else 1)) for i in range(1, 20)], (c-23.6, y1-e)])
    P1 = veldboog(c, 23.6, 278, 366.6, 10, -12); P2 = veldboog(c, 23.6, 418, 505.6, 10, -12); ro = Point(c, 393.4).buffer(24.2, quad_segs=16); hl, ol = L(254.6, 1), L(531.6, -1); O = [P1, P2, ro, hl, ol]
    g.vlak((c-b, 249.8, c+b, 542), U, W_, N, O, klein=.2)
    for p in O: g.vlak(p, U-3.6, W_, N); treden_(g, p, [(1.3, U+.7), (2.4, U-.6), (3.4, U-2.2)], N, 1) if p in (P1, P2) else treden_(g, p, [(1.3, U+.7), (2.3, U-.6), (3.2, U-1.8)], N, 1) if p in (hl, ol) else rand_(g, p, 'r1.2+.7 r1-1.4 r1-1.4', U)
    veld(g, (c-22, 371, c+22, 416), U-3.6, lambda k: rozetveld(k, c, 393.4, 20), .45); veld(g, (c-23, 253, c+23, 276), U-3.6, lambda k: lunetloof(k, c, 255.4, 1, 21, 18), .45); veld(g, (c-23, 510, c+23, 533), U-3.6, lambda k: lunetloof(k, c, 530.8, -1, 21, 18), .45)
    st(g, c, 34.4, U, [(36.4, 541.6), (36.4, 544), [(38.6, 544.4), (41.4, 547), (42, 550.4)], (42, 550.6), (42, 560.8), (62, 561), (62, 569.2), (56.4, 569.4), [(55.6, 573), (50, 576), (46.4, 579), (46.4, 582)], ('t', 582.2, 588, 50.6), (47, 588.2), (47, 590.8), (43.4, 591)]); e = 43.4; W = U+9; V = box(c-31, 600.6, c+34.4-1, 680.4); g.vlak((c-e, 590.8, c+e, 690.6), W, W_, N, [V]); inzet(g, V, W, 'r1.4+.8 r1-.6 r1.2-1.6', W-4.6, N, 4); x = c+1.4
    n_ = len(g.b.d); kop(g, x, 640.6, 58, W-5, 'krul', N, 1, 0); d_ = g.b.d[n_:]; del g.b.d[n_:]; g.b.d.append({'g': d_, 'm': [1, 0, 0, 0, 0, .5, 0, round(-(W-5)*.5, 2), 0, 0, 1, 0]})      # als reliëf binnen het paneel

    def draperie(k):
        for s in (1, -1):
            f = lambda P: [(x+s*a, y) for a, y in P]; k.streng(lijn('A', (x+s*24, 623, 6, s, 100, 1.2, x+s*14, 606, x+s*19, 613)), 4, 5, 1, 2.4); [k.streng(vloei(f(P), 6), 4.4, 4, .6, 3) for P in ([(27, 630), (24, 642), (26, 656), (25, 668)], [(22, 634), (19.6, 648), (20, 660), (16, 676)], [(15, 660), (13, 668), (9, 678)])]; k.streng(lijn('A', (x+s*24, 672, 5, -s, 90, 1.2, x+s*20, 658)), 3.6, 4, .8, 2)
    veld(g, (x-31, 604, x+31, 679), W-4.6, draperie, .5); st(g, c, e, W, [(45, 690.6), (45, 693.4), [(46, 694), (49, 701), (54, 705.4), (59, 708)], (60, 708.2), (60, 719.8), (64.6, 720), (64.6, 797)]); plaatje(g, (c-70, 797, c+74, 798.6), 90, 22, N)


def veldboog(c, h, y0, y1, a, e, n=22):
    """Een veld met gebogen boven- en onderkant: a en e zijn de pijlen, omlaag is positief."""
    f = lambda y, p: [(c-h+2*h*i/n, y+p*(1-(2*i/n-1)**2)) for i in range(n+1)]; return Polygon(f(y0, a)+f(y1, e)[::-1])


def rozetveld(k, x, y, r, n=8):
    """Een rozet van n drielobbige bladen om een bol hart."""
    for i in range(n):
        a = 2*math.pi*i/n; f = lambda l, w: (x+r*(l*math.sin(a)+w*math.cos(a)), y-r*(l*math.cos(a)-w*math.sin(a))); k.vorm(Polygon([f(.16, -.05), f(.42, -.13), f(.6, -.3), f(.76, -.24), f(.8, -.12), f(1, 0), f(.8, .12), f(.76, .24), f(.6, .3), f(.42, .13), f(.16, .05)]), 3, r*.12, .8); k.groef([f(.2, 0), f(.9, 0)], r*.07, 1.4, .5)
    k.bol(x, y, r*.2, r*.2, 4.6, 0, 1); k.bult(x, y, r*.08, r*.08, -1.4)


def lunetloof(k, c, y, s, r, h):
    """Loof in een halfrond: een blad in het midden en twee krullende takken."""
    b = lambda *P: [(c+a, y+s*e) for a, e in P]; k.blad(b((0, 0), (0, h*.96)), r*.4, 3.4, .6, .9, .5, .3, 2)
    for t in (1, -1): f = lambda *P: [(c+t*a, y+s*e) for a, e in P]; k.streng(vloei(f((1, 1), (r*.3, h*.5), (r*.56, h*.62), (r*.74, h*.4), (r*.56, h*.24)), 6), 1.8, 2.4, .4, 1.4); [k.blad(f(p, q), w, 2.8, .4, .7) for p, q, w in (((r*.2, h*.2), (r*.5, h*.9), 4.4), ((r*.4, h*.5), (r*.78, h*.72), 4), ((r*.6, h*.2), (r*.96, h*.14), 3.6), ((r*.1, 1), (r*.5, 1.6), 3.4))]; k.bol(c+t*r*.56, y+s*h*.36, 2.4, 2.4, 3)


@_diep(1.4)
def fig_8(g):
    c, u = 838.2, 13; q = 26; A = [(66-q, 102.6), (66-q, 105.4), [(64.6-q, 106), (59-q, 111), (54-q, 114.6)], (53-q, 115), (53-q, 118), (50-q, 118.4), (50-q, 128.4), (3, 129)]
    omtrek(g, c-74, c+68, 0, W_, A+[(0, 129.4), (0, 150)], 0, 0); omtrek(g, c-q, c+q, -u, W_, A); g.vlak((c-q, 128.6, c+q, 221.6), u, W_, N)
    for s in (1, -1): plaatje(g, [(c+s*x, y) for x, y in [(20.6, 129), (38, 129), *vloei([(38, 131), (36.4, 135), (31, 138.6), (27, 143)], 5), (26, 150.4), (20.6, 150.4)]], u+9, (u+9)/2-1, N)
    g.vlak((c-10, 129, c+10, 150.4), u+7, 1, N); omtrek(g, c-74, c+74, 0, W_, [(0, 150), (0, 221.6)], 0, 0)
    V = box(c-19.4, 157, c+19, 215.6); rand_(g, V, 'r1+.8 r1-.8', u); kopvlakken(g, (c-18.4, 158, c+18, 214.6), (c-.2, 176), (c-.2, 195.6), u, 10)
    for s in (1, -1): plaatje(g, [(c+s*25.6, 157), (c+s*36, 185), (c+s*25.6, 214)], u-3, (u-3)/2, N)
    B = [(10, 221.8), [(9.6, 223), (6, 227), (3.4, 227.6)], (3.4, 228), (3.4, 233.6), (2.4, 234), (2.4, 246.6), (0, 247), (0, 258)]; omtrek(g, c-63, c+63, 0, W_, B, 0, 0); omtrek(g, c-q, c+q, -u, W_, B)
    st(g, c, 27.4, u+1, [(49.8, 258.2), (49.8, 259.6), [(48.6, 260.6), (46.6, 262.4)], (46.6, 265), (45.8, 265.2), (45.8, 274.4), [(40.6, 274.8), (40, 279), (36.6, 283), (30, 285.8)], (28.4, 286), (28.4, 289.4), (27.4, 289.8), (27.4, 306.8), ('t', 307, 311.4, 30.8), (29, 311.6), (29, 313.6), (27.4, 313.8), (27.4, 315)])
    for i, x in enumerate((-28, 0, 28)): bol(g, c+x, 280, 6.4, 5.4, hoog=4, uit=u+8.6); steel(g, [(c+x+8.4*math.cos(t), 275.4+9.6*math.sin(t)) for t in (math.pi*j/12 for j in range(13))], .8, .8, u+9.6, 1.2, N)
    for x in (-14, 14): [bloemblad(g, c+x+e, 275.6, 9.6, 3.4, 180, 2.4, u+9.6, .6, N) for e in (-3, 3, 0)]
    for i in range(5): x = c-20.8+10.4*i; bloemblad(g, x+1, 304, 10, 3.4, 8, 1.6, u+1, .5, N); bloemblad(g, x, 299.6, 5, 2.6, -62, 1.4, u+1, .5, N); bloemblad(g, x, 298, 5, 2.6, 62, 1.4, u+1, .5, N)
    groeven(g, c, 27.6, u+1.2, 314.8, 593.4, 7, 5, 1.8, 316.4, 589.4)
    for y in (440.6, 446.4, 455.6): plaatje(g, (c-26.8, y-.7, c+26.8, y+.7), 3, u+.9, N)
    [bol(g, c-23.4+7.8*i, 443.5, 2.4, 2, hoog=1.4, uit=u+1) for i in range(7)]; g.vlak((c-26.6, 441, c+26.6, 446), u+.8, 0, N); [bloemblad(g, c-23.4+7.8*i, 448, 6.4, 3, 180, 1.4, u+.6, .6, N) for i in range(7)]
    st(g, c, 27.6, u+1.2, [(29.4, 593), (29.4, 595.4), ('t', 595.6, 601, 34.2), (30.6, 601.2), (30.6, 603), [(29.6, 603.4), (29.4, 606), (32, 609.6)], (33.6, 610), (33.6, 612.4), [(35, 612.6), (38, 615.6), (38.6, 619.8)], (38.6, 620), (38.6, 633.6), (63, 633.8), (63, 636.8), [(61.4, 637), (56, 642.4), (52.4, 646)], (52, 646.4), (52, 649), (48.8, 649.4), (48.8, 660.6), (41, 661), [(40.6, 663.4), (37.4, 667), (36, 671)], (35.6, 671.4)]); b, W = 35.6, u+9.2
    g.vlak((c-b, 671.2, c+b, 746.4), W, W_, N); V = box(c-27, 680, c+26, 736.8); rand_(g, V, 'r1+.8 r1-.8', W); kopvlakken(g, (c-26, 681, c+25, 735.8), (c-.4, 700), (c-.4, 718), W, 13)
    for s in (1, -1): plaatje(g, [(c+s*35, 681), (c+s*48.6, 700), (c+s*48.6, 719), (c+s*35, 736)], W-3, (W-3)/2, N)
    st(g, c, b, W, [(38, 746.2), (38, 749.6), [(39, 750), (42.6, 754), (45, 761), (50.4, 766)], (51.4, 766.2), (51.4, 769), (54.4, 769.4), (54.4, 795)]); plaatje(g, (c-64, 795, c+72, 796.6), 70, 18, N)


@_diep(1.6)
def fig_9(g):
    c, u = 979, 13; q = 24.6; e = c+64.6; A = [(65-q, 98.6), (65-q, 104.6), [(63-q, 105), (57-q, 111), (51-q, 115)], (50-q, 115.4), (50-q, 118), (46.6-q, 118.4), (46.6-q, 131.4), (43-q, 131.8), (43-q, 135), [(38-q, 135.4), (35-q, 141), (28-q, 146.4)], (25.4-q, 147), (0, 147.4)]
    omtrek(g, c-68, e, 0, W_, A+[(0, 278)], 0, 0); omtrek(g, c-q, c+q, -u, W_, A+[(0, 278)]); g.tanden(c-44, c+44, 119, 131, 13, u+22.4, 3.4, .5); g.tanden(c-68, c-47, 119, 131, 3, 22.4, 3, .5); g.tanden(c+47, e, 119, 131, 3, 22.4, 3, .5); g.vlak((c-q, 146, c+q, 278.4), u, W_, N)
    for sx in (1, -1):
        for sy in (1, -1):
            P = Polygon([(c-.6+sx*x, 181.6+sy*y) for x, y in ((4, 4), (16.6, 4), (17.6, 6), (17.6, 19), (15.6, 22), (12.4, 23), (12.4, 27.6), (9.6, 29), (7.6, 27.4), (7, 22.4), (3.4, 18), (4, 13), (2.4, 9))]); g.vlak(P, u+1.6, 0, N, [P.buffer(-1.3, join_style=2)]); g.vlak(P.buffer(-1.3, join_style=2), u+.5, 0, N)
    g.knop(c-.6, 181.4, 5.4, 'k1.6+1.6 r.6', u); kop(g, c-.6, 246.6, 21, u, 'golf', N, 0, 1); bol(g, c-.6, 231.6, 7, 3.4, hoog=6, uit=u)
    for s in (1, -1): steel(g, rol_(c-.6+s*11, 232.6, 4.6, s, 200 if s > 0 else -20, 1.2), 1.7, 1.2, u+1, 1.3, N); steel(g, vloei([(c-.6+s*x, y) for x, y in ((10, 238), (15, 244), (12, 252), (14.6, 257), (9.6, 261), (11, 266), (7, 270))], 6), 2.4, 1.2, u, 1.3, N)
    B = [(9.8, 278.2), (9.8, 282), [(9.6, 282.4), (8, 288), (3.4, 290)], (3.4, 290.4), (3.4, 292.6), (1.6, 293), (1.6, 300), (0, 300.4), (0, 311)]; omtrek(g, c-66, c+60, 0, W_, B, 0, 0); omtrek(g, c-q, c+q, -u, W_, B)
    ionisch_vlak(g, c-27.6, c+27.6, u+1, W_, 311.4, 320.6, 9.4, 314.4, 328.4, .1, 2, 5); st(g, c, 24, u, [(24.4, 328), (24.4, 339.4), ('t', 339.6, 343.6, 27.6), (26, 343.8), (26, 346.4), (24.4, 346.6), (24.4, 349)])
    for i in range(7): x = c-18.6+6.2*i; g.lijst([(x-2, 337.4), (x-2, 332), *cirkelboog(x, 331.6, 2, 180, 0, stap=20), (x+2, 332), (x+2, 337.4), *cirkelboog(x, 337.4, 2, 0, -180, stap=20)], [(0, .8), (.8, .8), (.8, 0)], u+.4, 1, N, 1.4)
    groeven(g, c, 24.8, u+.4, 348.8, 587.6, 5, 6, 2.4, 351, 582); st(g, c, 24.8, u+.4, [('t', 587.4, 592.6, 28.4), (26.4, 592.8), (26.4, 597), (25, 597.2), (25, 706.6), (25.8, 707), (25.8, 712.6), (27.4, 713), (27.4, 714.4), [(29, 715), (32.6, 717.6), (33.6, 721.8)], (33.6, 722), (33.6, 730), (58.6, 733.4), (58.6, 739.6), [(57.6, 740), (54, 744), (50.4, 746.6)], (50, 747), (50, 749), (47.6, 749.4), (47.6, 759.2), (40.6, 759.6), [(40, 762), (37, 765), (35.6, 768)], (34.4, 768.2)]); U = u+.6; x = c-.8
    F = helft(x, [(0, 605), (8, 605), (8, 600), (12, 599), (14, 603), (18.6, 606), (19.4, 612.6), (19, 690.6), (12, 692), (8, 696), (0, 697)]); I = helft(x, [(0, 612.4), (10, 612.4), (10, 616), (17.4, 616), (17.4, 670), (14, 676), (10, 680), (8, 686), (0, 688)]); g.vlak(F, U+1.8, 0, N, [box(x-14.4, 622, x+14.4, 670.6), Point(x, 678.8).buffer(4)]); rand_(g, box(x-14.4, 622, x+14.4, 670.6), 'r1+.6 r.8-1', U+1.8); treden_(g, I, [(.9, U+2.6)], N, 1)
    g.knop(x, 678.8, 4.6, 'r1+1 k2-.4 r.4', U+1); [strip_n(g, rol_(x+s*6, y, 4, s*t, 0 if s > 0 else 180, 1.2), 1.4, U+3.4) for s in (1, -1) for y, t in ((605.6, -1), (697, 1))]
    for s in (1, -1):
        for i, y in enumerate((608, 618, 628, 638, 650, 662, 676, 688)): bol(g, x+s*(24 if i % 2 else 22.4), y, 3, 4.4, hoog=3, uit=U-1); i in (3, 5) and g.knop(x+s*22.4, y, 3.6, 'r1+1 r1-.8', U+1)
    kop(g, x, 637, 23, U, 'krul', N, 0, 0); [vleugel(g, x+s*3, 652, 14, 15, s, U, -26) for s in (1, -1)]
    b, W = 34.4, u+9; V = box(c-25.4, 776, c+24.4, 926.6); g.vlak((c-b, 768, c+b, 938.4), W, W_, N, [V]); inzet(g, V, W, 'r1.2+.6 r1.4-1.4 r1.2-2', W-3.6, N, 4); J = box(c-21.4, 780.6, c+20.6, 922.6); g.vlak((c-19.6, 808, c+19.6, 896), W-3.4, 1, N); kopvlakken(g, (c-19.4, 808, c+19.4, 896), (c, 828.4), (c, 876), W-3.4, 9); rand_(g, J, 'r.8+.5', W-3.6)
    st(g, c, b, W, [(37, 938.2), (37, 943), (38.4, 943.4), (38.4, 946), [(39.6, 946.6), (43, 954), (47, 961), (52, 964)], (53.4, 964.2), (53.4, 996.4)]); plaatje(g, (c-76, 996.4, c+68, 998), 70, 18, N)


# ---- De onderbroken pilasters ----
def breuk(g, c, b, u, y0, y1, Y, doe=None):
    """Een schacht die Gugel onderbroken tekent: de stukken tussen de breuken Y = [(van, tot), ...]."""
    a = y0
    for p, q in [*Y, (y1, None)]: (doe or (lambda s, t: g.vlak((c-b, s, c+b, t), u, W_, N)))(a, p); a = q


@_diep(1.9)
def fig_10(g):
    c, u = 484.4, 10; st(g, c, 24, u, [(33, 560.6), (33, 563), [(32, 564), (31, 567), (30, 569)], (29.4, 569.2), [(28.6, 571), (26, 574), (24.6, 575)], (24.6, 575.6), (24.6, 577.6), (24, 577.8), (24, 584.6), ('t', 584.8, 588.4, 27), (24.6, 588.6), (24.6, 590)]); breuk(g, c, 24.4, u+.4, 589.8, 777, [(674.6, 683)]); st(g, c, 24.4, u+.4, [(26.6, 776.8), (26.6, 779.6), [(27.6, 780), (29, 782), (29.2, 783.6)], (29.2, 797)]); plaatje(g, (c-36, 797, c+38, 798.6), 44, 12, N)


@_diep(2.6)
def fig_11(g):
    c, u = 566.4, 10; st(g, c, 24.6, u, [(35, 560), (35, 563.6), [(34, 565), (31, 568), (30, 571)], (30, 573), [(29, 573.6), (27, 576), (26, 577)], (26, 578.4), (24.8, 578.8), (24.8, 586.6), ('t', 587, 590.6, 28), (25.4, 591), (25.4, 592)]); V = box(c-21.9, 592.6, c+21.9, 774.4)
    def stuk(a, b): k = box(0, a, 2000, b); g.vlak(box(c-25.2, a, c+25.2, b), u+.4, W_, N, [V.intersection(k)] if a < 640 or b > 700 else []); knip_rand(g, V, 'r1.2+.6 r1-1 r1.2-1.4', u+.4, k, N, 4); g.vlak(V.intersection(k), u-2.4, W_-1, N)
    breuk(g, c, 25.2, u, 591.8, 777, [(674.6, 683)], stuk); st(g, c, 25.2, u+.4, [(26.4, 776.8), (26.4, 778.6), (27.6, 779), ('t', 779.4, 782.6, 29), (28.4, 783), [(29.4, 783.4), (31, 784.8), (31.4, 786.6)], (31.4, 797)]); plaatje(g, (c-40, 797, c+38, 798.6), 46, 12, N)


@_diep(2.6)
def fig_12(g):
    c, u = 646.4, 10; b = 25.4; st(g, c, 25, u, [(33.6, 560), (33.6, 562.6), [(33, 564), (30, 567), (29, 568.6)], (29, 570), (27.6, 573), (27.6, 575.4), (25, 575.8), (25, 585), ('t', 585.4, 589, 28), (25.4, 589.4), (25.4, 591)])
    for i in range(7): x = c-20.4+6.8*i; g.lijst([(x-2.4, 583), (x-2.4, 579.6), *cirkelboog(x, 579.4, 2.4, 180, 0, stap=20), (x+2.4, 579.6), (x+2.4, 583), *cirkelboog(x, 583, 2.4, 0, -180, stap=20)], [(0, .9), (.9, .9), (.9, 0)], u, 1, N, 1.6)
    A = Polygon([(c-19, 596), (c+19, 596)]+[(c+19*math.cos(t), 597+19*math.sin(t)) for t in (math.pi*i/24 for i in range(25))]); E = Polygon([(c-19, 772), (c+19, 772)]+[(c+19*math.cos(t), 771-19*math.sin(t)) for t in (math.pi*i/24 for i in range(25))]); R = Point(c, 682.6).buffer(19.4, quad_segs=16); X = box(c-19, 500, c+19, 900)
    P1 = X.intersection(box(0, 597, 2000, 682)).difference(Point(c, 597).buffer(23.6)).difference(Point(c, 682.6).buffer(24)); P2 = X.intersection(box(0, 683, 2000, 771)).difference(Point(c, 771).buffer(23.6)).difference(Point(c, 682.6).buffer(24)); O = [A, E, R, P1, P2]
    def stuk(a, e):
        k = box(0, a, 2000, e); o = [q for p in O for q in delen(p.intersection(k)) if q.area > 3]; g.vlak(box(c-b, a, c+b, e), u+.4, W_, N, o, klein=.2)
        for p in O:
            if not p.intersects(k): continue
            for q in delen(p.intersection(k)): q.area > 3 and g.vlak(q, u-2.4, W_-1, N)
            for l, v in ((1.1, u+1), (2, u-.4), (2.9, u-1.4)): r = p.buffer(-(l-1.05), join_style=2, mitre_limit=6).difference(p.buffer(-l, join_style=2, mitre_limit=6)).intersection(k); [g.vlak(q.simplify(.03), v, 3, N) for q in delen(r) if q.area > .5]
    breuk(g, c, b, u, 590.8, 777, [(637, 643), (723, 730)], stuk); st(g, c, b, u+.4, [(26.6, 776.6), (26.6, 779), (25.8, 779.4), (25.8, 780.8), ('t', 781, 784, 28), (28, 784.2), [(29, 784.6), (30, 786), (30.2, 787.6)], (30.2, 797)]); plaatje(g, (c-37, 797, c+36, 798.6), 44, 12, N)


@_diep(2)
def fig_13(g):
    c, u = 726, 10; st(g, c, 24.8, u, [(35, 559), (35, 562.6), [(34.4, 563), (32, 566), (30, 569)], (30, 571), (28, 571.6), (26, 574), (25, 574.4), (25, 584.6), ('t', 585, 588.6, 28), (25.4, 588.8), (25.4, 590)]); [bol(g, c+x, 579.6, 4.4, 4.4, hoog=3.6, uit=u) for x in (-15.6, 0, 15.6)]
    groeven(g, c, 25, u+.4, 589.8, 673.4, 7, 4.8, 1.6, 591, 673.5, 1, 0); groeven(g, c, 25, u+.4, 681.6, 774, 7, 4.8, 1.6, 681.5, 771, 0, 1); st(g, c, 25, u+.4, [(27.4, 774), (27.4, 776.6), (26, 777), (26, 778.4), ('t', 778.6, 782, 28), (27.4, 782.4), (27.4, 784), [(28.4, 784.4), (31, 786.6), (31.4, 789)], (31.4, 796.6)]); plaatje(g, (c-38, 796.6, c+38, 798.2), 46, 12, N)


# ---- De kapitelen ----
def blaadje(P, B, b):
    """Een bladslip langs P met breedten B, met een gelobde top die aan beide kanten drie punten heeft."""
    (x, y), (p, q) = P[-1], P[-2]; a = math.atan2(q-y, x-p); f = lambda l, w: (x+b*(l*math.cos(a)+w*math.sin(a)), y-b*(l*math.sin(a)-w*math.cos(a))); R = [(-.95, .34), (-.72, .66), (-.5, .42), (-.2, .74), (0, .4), (.3, .5), (.34, .2), (.62, 0)]
    return unary_union([band_(P, B, 6), Polygon([f(l, -w) for l, w in R]+[f(l, w) for l, w in R[::-1][1:]]).buffer(.05)]).buffer(-.16).buffer(.2)


def hoekloof(k, F, y1, L, b, rand, top=3.8):
    """Acanthus tegen de hoek: L = [(voet, top, hoogte), ...] als afstanden tot de as, van de hoek naar binnen; F zet (afstand, y) om naar het vlak."""
    e = [rand+.4]+[(p[0]+q[0])/2 for p, q in zip(L, L[1:])]+[L[-1][0]-b*.42]
    for f in F:
        for i, (v, x, y) in enumerate(L):
            h = y1-y; m = (e[i]+e[i+1])/2; w = e[i]-e[i+1]+.9; P = [f(m, y1+.8), f(m+(x-m)*.1, y1-h*.42), f(m+(x-m)*.52, y1-h*.8), f(x, y+b*.44)]; t = top+.35*i; a, d = P[-1]; k.vorm(blaadje(P, [w, w, b*1.02, b*.8], b), t, b*.48, .8)
            W = vloei(P, 6); r = math.atan2(P[-2][1]-d, a-P[-2][0]); k.bult(a+b*.05*math.cos(r), d-b*.05*math.sin(r), b*.5, b*.42, 1.5); k.groef(W, b*.14, 1.7, .8); [k.groef([W[int(len(W)*.84)], (a+b*(l*math.cos(r)+s*w*math.sin(r)), d-b*(l*math.sin(r)-s*w*math.cos(r)))], b*.08, .9, .6) for s in (1, -1) for l, w in ((-.66, .5), (-.18, .56))]


def flank(g, c, b, u, doe, dik=W_):
    """Hetzelfde snijwerk op de linker en rechter zijkant: doe(vlak, f) met f(afstand tot de voorkant) -> plaatselijke x."""
    zij_(g, c+b, u, lambda h: doe(h, lambda d: d)); zijde(g, c-b, dik, lambda h: doe(h, lambda d: u+dik-d))


def zijloof(g, c, b, u, y0, y1, w, n=3):
    """Een half acanthusblad op beide zijkanten, tegen de voorhoek."""
    def maak(h, f):
        z = u+W_; x = f(0) < f(1); k = Klei((min(f(-1), f(z)), y0-2, max(f(-1), f(z)), y1), .5); hoekloof(k, [lambda d, y: (f(min(z, max(0, d))), y)], y1, [(3+(z-6)*.8*i/n, 2+(z-6)*i/n, y0+(y1-y0)*.62*i/n) for i in range(n+1)][::1], w, 0.4); k.klaar(h, 0, N, .35)
    flank(g, c, b, u, maak)


def lippen(g, c, P, u, d=12):
    """De omkrullende bladtop op de hoek, aan beide kanten: P als afstanden tot de as."""
    for v in om(c, P): p = Polygon(vloei([*v, v[0]], 5)).buffer(0); plaatje(g, p.buffer(-.5), d, u-d/2+.4, N); a, b, e, f = p.bounds; veld(g, (a-1, b-1, e+1, f+1), u, lambda k: (k.vorm(p, 4.4, 3.6, 1), k.groef([(p.centroid.x-(e-a)*.24, f-(f-b)*.2), (p.centroid.x+(e-a)*.1, b+(f-b)*.3)], 1.3, 1.6, 1)), .42)


def paren(g, c, P, u0, u1):
    """Een vlak stuk dat links en rechts terugkomt, van diepte u0 naar voren tot u1."""
    for v in om(c, P): plaatje(g, Polygon(v).buffer(0), u1-u0, (u0+u1)/2, N)


def astragaal(g, c, b, u, y0, y1, r, onder, fl, eind):
    """De ring onder een kapiteel met zijn bandje: rondstaf y0-y1 met halve breedte r, bandje tot `onder` met halve breedte fl, daarna de schacht tot `eind`."""
    st(g, c, b, u, [(fl, y0-.4), ('t', y0, y1, r), (fl, y1+.2), (fl, onder), [(fl, onder+.2), (b+(fl-b)*.3, onder+1.4), (b, onder+4)], (b, eind)])


def fig_4(g):
    c, b, u = 516, 53, 21; D = [(95, 146.6), (95, 148.8), [(94, 149.4), (91, 152), (89.6, 154.8)], (89.4, 155), (89.4, 157.2), (85.6, 157.6), (84.6, 166.2)]; dek(g, c, 85, u+10, 8, D)
    V = st(g, c, b, u, [(56, 166), (56, 168), [(55.6, 168.4), (55, 176), (54.6, 190)], [(54.6, 190), (54.2, 220), (54.6, 257)]])
    banden(g, c, pad_krul(None, [(516, 213.6), (506, 212.4), (495.6, 205), (485, 191.4), (474, 175.6)], (456, 182.4, 15.8, -1, 62, 1.8)), [6, 6.6, 7.6, 8.6, 8.6, 6, 4, 2], u+8, 9, .7, (456, 182, 15)); paren(g, c, [(79, 167), (81.4, 180), (79.6, 192), (76, 199), (71, 197), (73, 180), (69, 167)], u-12, u-1)
    lippen(g, c, [(76, 199), (70, 196), (63, 197), (61, 202), (64, 205), (70, 208), (75.6, 204)], u+3)

    def loof(k):
        hoekloof(k, om_(c), 257, [(51, 45, 194), (45, 36.4, 206), (39, 33, 215), (33, 25.6, 237.6)], 8, 55); k.blad([(c, 212.6), (c, 214)], 2, 2)
        k.vorm(helft(c, [(0, 214.4), (4, 217), (10, 224.6), (15, 233), (15.2, 241), (11, 247), (5, 248.8), (0, 250)]), 1.2, .8, .8)
        for s in (1, -1): f = lambda P: [(c+s*x, y) for x, y in P]; k.streng(vloei(f([(.6, 215), (6, 219.4), (12.4, 227.6), (14.6, 236), (12.6, 244.6), (6.6, 248), (1, 243.6)]), 6), 2.2, 3.4, .8); [k.blad(vloei(f(P), 5), 4, 3.4, .8, .6, .6) for P in ([(1, 243), (6, 241.4), (11.6, 239)], [(1, 241), (6, 235.4), (11, 232.6)], [(.8, 238), (4.6, 229.6), (8, 225.6)])]
        k.blad([(c, 243), (c, 219)], 4, 3.6, .8, .6); k.bol(c, 244.6, 3, 3, 4)
    veld(g, (c-57, 193, c+57, 257.4), u, loof, .42, .35, V); zijloof(g, c, 54.6, u, 199, 257, 8)

    def blad_4(k):
        loof_(k, helft(c, [(0, 146.8), (10.6, 146.8), (10.6, 151.4), (14.4, 156), (13.4, 163), (16, 168.4), (12, 172.4), (22.8, 177), (20, 183), (15, 188), (10, 191), (17.6, 191.6), (16, 197.6), (11, 200), (5, 203), (4, 211), (0, 213)]), [], 3.6, 2.6)
        k.streng([(c, 212), (c, 150)], 3.4, 4.8, 1, 2); [k.groef([(c+s*2.4, a), (c+s*x, y)], 1.4, 1.6, .9) for s in (1, -1) for a, x, y in ((201, 14.6, 194), (194, 13, 197.6), (184, 19.6, 178.6), (190, 16, 183.6), (172, 12.6, 166.6), (164, 11, 156), (156, 8, 149))]
        for s in (1, -1): k.streng(rol_(c+s*4.4, 208.6, 4, s, 180 if s > 0 else 0, 1), 1.4, 3, .6)
    veld(g, (c-24, 146, c+24, 214), 0, blad_4, .42, .35, [(u+12.6, 146), (u+11, 150), (u+7, 157), (u+4, 166), (u+2.4, 180), (u+2.4, 200), (u+6, 210), (u+8, 214)])
    astragaal(g, c, b, u, 257, 264, 59, 268.8, 56, 302); veld_4 = box(c-47.4, 274.6, c+47.4, 330); k = box(0, 0, 9999, 302)
    st(g, c, b, u+1.6, [(b, 270), (b, 274.8)]); g.vlak(Polygon([(c-b, 274.6), (c+b, 274.6), (c+b, 302), (c+47.4, 302), (c+47.4, 274.6), (c-47.4, 274.6), (c-47.4, 302), (c-b, 302)]), u+1.6, 0, N); knip_rand(g, veld_4, 'r1.4+.9 r1.6-.5 r6-1.6 r1.6+1 r1.6-1.8', u+1.6, k, N, 5)


def om_(c): return [lambda d, y: (c-d, y), lambda d, y: (c+d, y)]


@_diep(1.2)
def fig_5(g):
    c, b, u = 703, 61, 22; st(g, c, b, u, [(70.6, 143.8), (70.6, 146), [(70, 147), (68, 149.6), (65.4, 152)], (64.4, 152.2), (63.8, 160)]); ionisch_vlak(g, c-63, c+63, u, W_, 159, 187.4, 25, 172.6, 196, .08, 2.3, 3)
    for s in (1, -1):
        f = lambda P: [(c+s*x, y) for x, y in P]; [steel(g, vloei(f(P), 6), .9, .5, u+10.6, 1.3, N) for P in ([(2, 171), (4, 165), (10, 162.6), (17, 164), (22, 168), (20, 171)], [(22, 171), (25, 165), (32, 162.8), (39, 164), (43, 168.6)], [(44, 171), (48, 165), (55, 163)])]; [bloemblad(g, c+s*x, y, 7, 3.4, s*a, 1.6, u+10, .6, N) for x, y, a in ((6, 170, 50), (12, 171, 30), (28, 171, 44), (34, 171, 20), (50, 170, 36))]; parels(g, f([(6, 198), (13, 198)]), 3.2, 1.6, u+2, 1.6)
        for r in (12.4,): g.knop(c+s*63, 187.4, r, 'r1+.6 r1-.4', u+12)
    st(g, c, 61, u, [(62, 195.8), (62, 200), (63, 200.2), (63, 204), (61, 204.4), (61, 242)]); L = []
    for s in (1, -1):
        f = lambda P: [(c+s*x, y) for x, y in P]; strip_n(g, vloei(f([(12, 209), (14.4, 224), (18, 234.6), (24, 239), (30, 235), (32.6, 222), (36, 210.4), (43, 207.6), (49, 210.6), (52, 224), (54.4, 235), (58, 239), (61, 238)]), 6), 1.7, u+.6)
        for x, y0, y1, w in ((24, 206, 237, 9), (43, 213, 237, 6), (57.4, 214, 235, 4.6)): steel(g, [(c+s*x, y0), (c+s*x, y1-3)], .7, .7, u, 1.2, N); [bloemblad(g, c+s*x+t*w*.12, y0+(y1-y0)*q, w*.66, w*.46, t*a, 1.8, u, .6, N) for t in (1, -1) for q, a in ((.36, 62), (.62, 70), (.82, 108), (.2, 40))]; bol(g, c+s*x, y1-2.6, w*.24, 3.4, hoog=2.2, uit=u)
    kop(g, c, 226, 22, u, 'leeg', N, 0, 0); veld(g, (c-17, 205, c+17, 217), u+2, lambda k: (k.vorm(helft(c, [(0, 205.8), (5, 206.6), (10, 208), (12, 211), (15.6, 214), (11, 215.6), (4, 216), (0, 216)]), 4.6, 2, 1), [k.groef([(c+x, 206), (c+x*1.2, 216)], 1.2, 1.6) for x in (-7, -3, 1, 5, 9)]), .42)
    astragaal(g, c, b, u, 242, 250.6, 69, 257, 65, 300)


def fig_6(g):
    c, b, u = 516.4, 63, 23; D = [(95, 334.2), (95, 336.8), [(94, 337.4), (92, 340.8)], (91.6, 341), (91.6, 344.8), (88.4, 345.2), [(88, 346), (86.6, 351), (86, 357)]]; dek(g, c, 86, u+9, 7, D)
    V = st(g, c, b, u, [(66, 356.8), (66, 362.8), (62.6, 363.4), [(62.4, 364), (62.8, 385), (64, 400), (65.4, 430), (64.6, 460), (64, 477.4)]])
    banden(g, c, pad_krul(None, [(481, 380.4), (473, 384.6), (464, 388.4)], (452.6, 374.6, 15.4, 1, 262, 1.45)), [1.4, 6, 10, 12, 13, 13, 11, 7, 4, 2], u+8, 9, .8, (452.6, 375.6, 18)); voluten(g, c, 'A', (502, 382.4, 10.6, 1, 112, 1.6, 480, 380.6, 488, 376), [1, 3, 4, 4, 3, 2, 1.2], u+7, 7, .6, 0); plaatje(g, box(c-8, 378.6, c+8, 381.8), 5, u+5, N)
    [steel(g, vloei([(c+s*x, y) for x, y in P], 6), 1.6, .8, u+1, 1.3, N) for s in (1, -1) for P in ([(4, 377), (9, 368), (18, 368.4), (30, 373), (42, 377.6), (49, 376), (48.4, 370), (43, 369)],)]

    def tussen(k):
        for s in (1, -1):
            f = lambda P: [(c+s*x, y) for x, y in P]; loof_(k, f([(24, 377), (28, 379.6), (35.6, 379.4), (36, 386), (31, 387), (27.6, 389), (25, 384)]), [f([(26, 380), (33, 384)])], 3, 1.8); [k.blad(vloei(f(P), 5), 5.4, 3.6, .8, .8, .6) for P in ([(1, 406), (6, 398), (12.6, 393)], [(.6, 406), (3, 398), (5, 390)])]
            for P in ([(2, 408), (12, 410.4), (20, 416.4), (25.4, 419.4)], [(2, 409), (10, 415), (17, 425.6), (22.4, 429)], [(1.6, 410), (6.6, 422), (11, 435), (15.6, 440)]): k.streng(vloei(f(P), 6), 3, 3.6, .7, 7.6); k.groef(vloei(f(P), 6), 1.6, 1.4, 1)
        k.streng([(c, 409), (c, 444.4)], 3, 4, .8, 6.4); k.groef([(c, 410), (c, 443)], 1.2, 1.4, 1); k.blad([(c, 407), (c, 385)], 5, 4.4, .8, .8, .6); k.bol(c, 407.4, 6, 2, 4.6); k.bol(c, 366, 2.6, 5, 4); k.streng([(c, 366), (c, 378)], 3, 3)
    veld(g, (c-38, 360, c+38, 447), u+1, tussen, .45, .35, V); lippen(g, c, [(75, 432), (72.4, 420), (67, 415), (62, 413.6), (54, 416), (48.6, 421.6), (47.4, 428), (52, 423.4), (57, 423.6), (62, 428), (67, 430)], u+4)

    def loof(k): hoekloof(k, om_(c), 477.4, [(53, 38, 423.6), (45, 29, 432.6), (37, 23, 444.6), (29.6, 17, 457.6)], 9.6, 65); hart_loof(k, c, 477.4, 446.6, 16)
    veld(g, (c-66, 421, c+66, 478), u, loof, .42, .35, V); zijloof(g, c, 64.6, u, 432, 477, 9); bloemknop(g, c, 344, 14.4, 5, u+8); astragaal(g, c, b, u, 477.4, 487, 73, 496, 67.6, 522)


def hart_loof(k, c, y1, top, b):
    """Een klein recht acanthusblad in het midden: een nerf met drie lobben aan elke kant."""
    h = y1-top; k.vorm(helft(c, [(0, top), (b*.3, top+h*.08), (b*.42, top+h*.24), (b*.66, top+h*.3), (b*.74, top+h*.5), (b*.96, top+h*.6), (b, top+h*.86), (b*.66, y1), (0, y1)]), 3, 2.4, .9); k.streng([(c, y1), (c, top+1)], b*.34, 4.4, .9, b*.2)
    for s in (1, -1): [k.groef([(c+s*b*.16, y1-h*p), (c+s*b*q, y1-h*r)], 1.5, 1.7, .8) for p, q, r in ((.1, .8, .22), (.3, .62, .5), (.52, .38, .8))]


def fig_7(g):
    c, b, u = 703, 67, 25; D = [(86, 332.4), (86, 335), [(85, 336), (82.4, 341.6)], (82, 342), (82, 346), (78.6, 346.4), [(78, 348), (76, 353), (75, 357.4)]]; dek(g, c, 75, u+8, 6, D)
    V = st(g, c, b, u, [(70, 357), (70, 361.4), [(67, 362), (65, 372), (64.4, 390), (65, 412)], [(65, 412), (67.6, 440), (68, 465), (67.6, 487.4)]])
    banden(g, c, pad_krul((639.6, 374.8, 13.6, -1, 50, 1.6), [(655, 378), (660.6, 394), (668, 408), (678.6, 417)], (689.6, 405, 13.4, -1, 262, 1.55)), [1.4, 4, 7, 9.6, 10, 9.6, 7, 4, 1.4], u+9, 9, .8, (639.6, 374.8, 13)); paren(g, c, [(77, 358), (84, 366), (85.6, 376), (82, 387), (77, 389), (72, 384), (74, 370), (70, 358)], u-14, u-1)
    lippen(g, c, [(84, 396), (80, 390), (72, 388), (66, 389), (66, 396), (70, 400), (80, 404.6)], u+2); lippen(g, c, [(79.4, 431), (78, 424), (73, 419), (62, 416.6), (54, 415.4), (49.4, 419), (48.6, 430), (54, 424.6), (60, 426), (66, 430), (73, 432)], u+4, 14)

    def tussen(k):
        for s in (1, -1):
            f = lambda P: [(c+s*x, y) for x, y in P]; k.streng(vloei(f([(1, 380), (8, 387.4), (16, 385), (24, 389), (34, 387)]), 6), 3, 3.4, .8); k.streng(vloei(f([(2, 361), (10, 364.6), (24, 362.4), (34, 364), (40, 369), (37, 372)]), 6), 2.6, 3.2, .8); [k.blad(vloei(f(P), 5), 5, 3.8, .8, .8, .55) for P in ([(1, 384), (5, 374), (12, 367)], [(1, 384), (6, 378), (16, 371)], [(8, 366), (14, 368), (20, 374)])]; k.blad(vloei(f([(22, 387), (30, 390), (37, 386)]), 5), 4, 3.4, .8, .6)
            for P in ([(2, 426), (6, 436), (13, 440.6), (18, 438), (18.4, 433)], [(1.6, 428), (5, 442), (10, 450.6), (16.4, 450)]): k.streng(vloei(f(P), 6), 3, 3.8, .8, 5); k.groef(vloei(f(P), 6), 1.4, 1.4, 1)
            [k.streng(vloei(f(P), 6), 3, 3, .6, 2) for P in ([(58, 396), (46, 408), (34, 418)], [(52, 392), (42, 404), (32, 415)])]
        k.streng([(c, 427), (c, 459)], 3, 4.4, .8, 6); k.groef([(c, 430), (c, 456)], 1.2, 1.4, 1); k.blad([(c, 400), (c, 358)], 7, 4.6, .9, .8, .5); [k.bol(c, y, 3.4, 2.6, 4.6) for y in (387, 397, 409, 420, 427)]; k.streng([(c, 388), (c, 428)], 3.4, 3.4)
    veld(g, (c-61, 357, c+61, 462), u, tussen, .45, .35, V); [bloemknop(g, c+s*28.6, 378.6, 7.8, 5, u-1) for s in (1, -1)]; bloemknop(g, c, 345, 14.2, 6, u+9)

    def loof(k): hoekloof(k, om_(c), 487.4, [(60, 48, 418), (53, 37.6, 426.6), (45, 28, 441), (36, 22, 446.6), (28, 14.6, 456)], 10, 68); hart_loof(k, c, 487.4, 461, 14)
    veld(g, (c-69, 416, c+69, 488), u, loof, .42, .35, V); zijloof(g, c, 67.8, u, 430, 487, 9); astragaal(g, c, b, u, 487.4, 498, 81, 509.6, 74.6, 530)


# ---- De kandelaberpilasters ----
def medaillon(g, c, y, r, u, knip=None, half=0):
    """Een marmeren schijf in een lijst: r is de schijf, half 1 alleen de onderste, -1 alleen de bovenste helft."""
    k = box(c-r*2, y, c+r*2, y+r*2) if half > 0 else box(c-r*2, y-r*2, c+r*2, y) if half < 0 else box(0, 0, 9999, 9999); k = k if knip is None else k.intersection(knip); s = Point(c, y).buffer(r, quad_segs=24); g.vlak(s.intersection(k), u+1.2, 2, 25); w = Point(c, y).buffer(r+.2, quad_segs=24)
    for a, h in ((2, 3.4), (4.6, 2.2), (7.6, 4.2), (9, 2.4)): e = Point(c, y).buffer(r+a, quad_segs=24); g.vlak(e.difference(w).intersection(k), u+h, 0, N); w = e


def aders(g, c, y, r, u, zaad, half=0, tot=9999):
    """De aderen van het marmer: korte, schuin neerlopende strepen; half 1 alleen onder het hart, -1 alleen erboven."""
    q = Point(c, y).buffer(r-3).intersection(box(0, 0, 9999, tot-1)); q = q.intersection(box(0, y+1, 9999, 9999)) if half > 0 else q.intersection(box(0, 0, 9999, y-1)) if half < 0 else q
    for i in range(15):
        a = (zaad*37+i*61) % 100/100; e = (zaad*53+i*29) % 100/100; l = 9+((zaad+i)*17) % 14; x, z = c-r+2*r*a, y-r+2*r*e; p = LineString(vloei([(x, z), (x+l*.2, z+l*.4), (x+l*.62, z+l*.72), (x+l*.8, z+l*1.2)], 4)).intersection(q); p.geom_type == 'LineString' and p.length > 4 and steel(g, list(p.coords), .8, .3, u+1.1, 1, 30)


def boogpaneel(c, h, boven, onder):
    """Het veld tussen twee cirkels (hart x, y, straal), 2h breed."""
    return box(c-h, boven[1], c+h, onder[1]).difference(unary_union([Point(x, y).buffer(r, quad_segs=32) for x, y, r in (boven, onder)]))


def tak_(k, P, b, n=5, top=3.6):
    """Een tak met blaadjes om en om."""
    w = LineString(vloei(P, 6)); k.streng(list(w.coords), 1.6, 2.4, .5, 1); L = w.length
    for i in range(n):
        p, q = w.interpolate(L*(i+.4)/n), w.interpolate(L*(i+.6)/n); l = math.dist((p.x, p.y), (q.x, q.y)) or 1; tx, ty = (q.x-p.x)/l, (q.y-p.y)/l
        for s in (1, -1): k.blad([(p.x, p.y), (p.x+(tx*.7-s*ty*.72)*b, p.y+(ty*.7+s*tx*.72)*b)], b*.56, top, .4, .7)


@_diep(1.8)
def fig_14_links(g):
    c, b, u = 147, 60, 22; D = [(86.8, 1029.6), (86.8, 1031.2), [(86, 1032), (82, 1035.4)], (81.7, 1035.6), (81.7, 1038), (76.6, 1038.4), [(76, 1040), (75, 1044), (74.6, 1047)]]; dek(g, c, 74.6, u+9, 6, D)
    V = st(g, c, b, u, [(63.4, 1046.8), (63.4, 1049.8), [(62.6, 1050.4), (61.4, 1056), (60.6, 1070)], (60.4, 1090), (60.8, 1114.2)])
    banden(g, c, pad_krul(None, [(118.6, 1103), (112, 1085), (104, 1067), (95, 1054.4)], (82, 1057, 8.4, -1, 70, 1.6)), [3, 4, 4.6, 5, 5, 4.4, 3, 1.4], u+8, 9, .6, (82, 1057, 8)); paren(g, c, [(75, 1048), (76.4, 1056), (74, 1064), (68, 1064), (68, 1048)], u-12, u-1); lippen(g, c, [(75, 1064), (74, 1069), (69, 1072), (65.6, 1071), (64, 1063), (70, 1062)], u+2)
    [bloemknop(g, c+s*28.6, 1063, 7.4, 8, u+2) for s in (1, -1)]; [bloemknop(g, c+x, y, r, n, u+7) for x, y, r, n in ((0, 1035, 7, 5), (-8, 1037, 5, 5), (8, 1037, 5, 5))]

    def kap14(k):
        for s in (1, -1):
            f = lambda P: [(c+s*x, y) for x, y in P]; k.streng(vloei(f([(37.6, 1070), (38, 1060), (31, 1051.6), (22, 1052), (17.4, 1060), (18, 1074)]), 6), 3, 3.6, .8, 2); k.streng(vloei(f([(17, 1079), (22, 1076.4), (27, 1080), (30, 1090), (30.6, 1100)]), 6), 2.6, 3.4, .8, 3.6); k.streng(lijn('A', (c+s*18, 1102.6, 9.6, -s, 90 if s > 0 else 90, 1.3, c+s*30, 1112, c+s*30, 1099, c+s*26, 1093.6)), 3, 4, .8, 1.8)
            [k.blad(vloei(f(P), 5), w, 4, .8, 1, .6) for w, P in ((4.4, [(.6, 1074), (4, 1062), (6.4, 1051.6)]), (6, [(1, 1074), (7, 1063), (12.4, 1059.6)]), (4, [(6, 1062), (12, 1054), (15.6, 1051)]), (6, [(12, 1110), (18, 1112), (27, 1110)]), (5, [(26, 1092), (22, 1087), (16, 1087)]), (4, [(3, 1112), (8, 1110), (13, 1113)]))]
        k.blad([(c, 1074), (c, 1049)], 5, 4.4, .8, .9, .6)
        for i in range(13): a = math.radians(-96+192*i/12); k.blad([(c+9*math.sin(a), 1096-9*math.cos(a)), (c+(18.6 if i % 2 == 0 else 16)*math.sin(a), 1096-(18.6 if i % 2 == 0 else 16)*math.cos(a))], 3.6, 3.4, .6, .5)
        hoekloof(k, om_(c), 1114, [(57, 50, 1063.6), (51, 42, 1077), (45, 37, 1087), (39.6, 32.4, 1098)], 7.6, 61)
    veld(g, (c-62, 1048, c+62, 1115), u, kap14, .42, .35, V); kop(g, c, 1099, 25, u+1, 'leeg', N, 0, 0); zijloof(g, c, 60.6, u, 1072, 1114, 8); astragaal(g, c, b, u, 1114.2, 1120, 66.6, 1122.4, 62.6, 1127.4); st(g, c, b, u, [(60, 1127), (60, 1517)])
    F = box(c-56.4, 1127.6, c+56.4, 1517); g.vlak(box(c-60, 1127, c+60, 1517).difference(box(c-56.4, 1127.6, c+56.4, 1518)), u+1.8, 0, N); k = box(c-56.2, 1127.6, c+56.2, 1517); medaillon(g, c, 1136, 48, u, k, 1); g.vlak((c-56.4, 1127.6, c+56.4, 1136), u+2.4, 0, N); medaillon(g, c, 1500, 48, u, k)
    aders(g, c, 1136, 48, u, 1, 1); aders(g, c, 1500, 48, u, 2, 0, 1517)
    P = boogpaneel(c, 49.4, (c, 1136, 67.8), (c, 1500, 70.6)); treden_(g, P, [(1.3, u+2.8), (3, u+1.6), (4, u+.9)], N, 1); U = u; pl = lambda s, Q: [(c+s*x, y) for x, y in Q]

    def boven(k):
        for s in (1, -1):
            f = lambda P: pl(s, P); k.streng(lijn('A', (c+s*37.4, 1201, 4.6, -s, 80 if s > 0 else 100, 1.1, c+s*8, 1206, c+s*24, 1203.6)), 3, 3.6, .8, 2); k.blad(vloei(f([(42, 1196), (34, 1196.6), (26, 1201.6)]), 5), 5, 3.6, .8, .6); [k.blad(vloei(f(P), 5), w, 3.8, .6, .8, .55) for w, P in ((6, [(27, 1205), (23, 1212), (19.6, 1216)]), (5, [(29, 1206), (30, 1213), (25, 1220)]), (5, [(15, 1206), (15, 1213), (17, 1221)]), (4, [(9, 1206), (11, 1210), (8, 1213)]))]
            k.bol(c+s*39, 1211.6, 8, 5, 4.6); [k.groef(f([(32+4*i, 1208), (34+4*i, 1215)]), 1, 1.8) for i in range(4)]; [k.bol(c+s*x, y, 3.4, 2.6, 4) for x, y in ((45, 1222), (38, 1219.6), (45, 1226.6), (39, 1225), (31, 1221), (32, 1227.6), (43, 1231))]; k.streng(f([(35, 1228), (35, 1249)]), 4.6, 3, .8); k.groef(f([(35, 1230), (35, 1248)]), 1.4, 1.6); k.streng(lijn('A', (c+s*32.4, 1256, 4, s, 180 if s > 0 else 0, 1, c+s*20, 1258, c+s*26, 1259)), 2, 3, .6)
            for i in range(9): t = i/8; k.bol(c+s*(29-28*t), 1230+14*t-6*t*(1-t), 4.4, 3.2, 4.6); k.bol(c+s*(30-27*t), 1235+13*t, 2.4, 2.4, 3.4)
            [k.blad(vloei(f(P), 5), 4, 3.4, .5, .7) for P in ([(6, 1250), (14, 1251), (18, 1256)], [(12, 1252), (18, 1254), (24, 1252)])]
        k.vorm(Polygon(pl(1, [(-26.4, 1221), (26.4, 1221), (26, 1223), (20, 1228), (11, 1233), (3, 1236), (-3, 1236), (-11, 1233), (-20, 1228), (-26, 1223)])), 6.4, 9, 2); k.vorm(box(c-27.4, 1220.6, c+27.4, 1223.4), 6.6, 1.2, 3); [k.groef([(c+x, 1224), (c+x*.42, 1234.6)], 1.7, 1.8, 1) for x in range(-22, 23, 5)]; k.bol(c, 1238, 3, 4, 4)
        [k.blad([(c, 1245), (c+8.4*math.cos(a), 1245-7*math.sin(a))], 4.6, 5.4, 1, .8) for a in (math.pi*i/4+.3 for i in range(8))]; k.bol(c, 1245, 2.8, 2.8, 6.4)
    veld(g, (c-48, 1194, c+48, 1262), U, boven, .5); Q = Polygon([(c-35, 1265)]+[(c-35+70*i/16, 1265-11*(1-(i/8-1)**2)**.8) for i in range(17)]+[(c+35, 1265)]); g.vlak(Q, U+3.4, 0, N, [Polygon([(c-22, 1263.6)]+[(c-18+36*i/12, 1263.6-5*(1-(i/6-1)**2)) for i in range(13)]+[(c+22, 1263.6)])]); g.lijst([(c-36, 1265.4), *vloei([(c-22, 1259.6), (c-10, 1255), (c, 1253.8), (c+10, 1255), (c+22, 1259.6)], 5), (c+36, 1265.4)], [(0, 5), (1, 5), (2, 6), (2.6, 6), (2.6, 0)], U, 0, N, 1); g.vlak(Polygon([(c-22, 1263.6)]+[(c-18+36*i/12, 1263.6-5*(1-(i/6-1)**2)) for i in range(13)]+[(c+22, 1263.6)]), U+1.4, 0, N); g.kroon(c-28, c+28, 1271.6, 'r1.4+2.4 r1.2+1 r1-1 r1+1.6 r1.4+1.4', U, links=2, rechts=2, diep=1)
    R = box(c-23, 1274, c+23, 1341.6); g.vlak((c-27.4, 1271.4, c+27.4, 1343.4), U+3.4, 0, N, [R]); rand_(g, R, 'r1+.7 r1.4-.6 r.8-1.6', U+3.4); g.vlak(R, U+1, 0, WIT); rand_(g, box(c-27, 1271.8, c+27, 1343), 'r.9+.6', U+3.4)
    g.kroon(c-27, c+27, 1356, 'r1.4+5.4 r1.8-1 r3.4-1.4 r1.2+1.4 r4.4-1.6', U, links=2, rechts=2, diep=1); g.tanden(c-24, c+24, 1349.8, 1352.8, 13, U+3, 2.4, .55); g.vlak(helft(c, [(0, 1355), (36, 1355), (34, 1358), (24, 1363.4), (13, 1369), (4, 1373), (0, 1373)]), U+2.6, 0, N)
    for s in (1, -1):
        krul(g, c+s*34.4, 1361, 5, -s, 90, 1.2, .3, aan=pl(s, [(4, 1373), (14, 1368), (24, 1361), (31, 1356.4)]), uit=U+2); steel(g, vloei(pl(s, [(35, 1366), (30, 1364.6), (25, 1369), (18, 1374), (27, 1379)]), 6), 1.5, 1.2, U+.6, 1.2, N); steel(g, pl(s, [(35, 1364), (35, 1401)]), 1.5, 1.5, U+.4, 1.2, N); [lint(g, vloei(pl(s, P), 6), 2.6, U+1, 1.6) for P in ([(35, 1386), (30, 1379), (29, 1388), (35, 1389)], [(35, 1386), (41, 1378.6), (45, 1384), (36, 1389)], [(35, 1388), (30, 1392), (28.6, 1396)])]; bol(g, c+s*35, 1387, 2.4, 2.4, hoog=3, uit=U+1)
        veld(g, (*sorted((c+s*26, c+s*44))[:1], 1398, sorted((c+s*26, c+s*44))[1], 1434), U, lambda k: (k.vorm(Polygon(pl(s, [(30, 1401), (40, 1403.6), (38.6, 1412), (41.4, 1420), (41, 1428), (38, 1424), (36, 1433), (30.6, 1429), (30.6, 1416)])), 3.4, 2, .8), [k.groef(pl(s, [(x, 1404), (x+1, 1428)]), 1.2, 1.6) for x in (33, 36.4)]), .5)
        veld(g, (*sorted((c+s*28, c+s*47))[:1], 1267, sorted((c+s*28, c+s*47))[1], 1349), U, lambda k: [(k.bol(c+s*37.4, y, 4, 4, 5), [k.blad(pl(s, [(37.4, y), (37.4+r*math.cos(a), y-r*math.sin(a))]), 5, 4, .6, .8) for r, a in ((8.6, math.pi*i/4) for i in range(8))], k.streng(vloei(pl(s, [(37.4, y+6), (34.6, y+13), (39.4, y+19), (37, y+25)]), 5), 2, 2.4, .5) if y < 1330 else 0) for y in (1277, 1308, 1338)], .5)
        lint(g, vloei(pl(s, [(1, 1417), (9, 1424), (16, 1425), (17, 1418.6), (23, 1418), (26, 1425), (33, 1431.6)]), 6), 3.2, U+.6, 1.8); lint(g, vloei(pl(s, [(1, 1417), (8, 1413), (18, 1410), (18, 1415), (6, 1418.6)]), 6), 2.6, U+1, 1.6); lint(g, pl(s, [(17, 1405), (26, 1413), (22, 1404)]), 2, U+.4, 1.4)
    leeuwenkop(g, c, 1361.4, .16, U+2.6, 0, .35); W = helft(c, [(0, 1374), (16, 1376), (21, 1380), (24, 1391), (20, 1398), (17.6, 1405), (8, 1409), (0, 1414)]); g.vlak(W, U+2, 0, N); treden_(g, W, [(1.3, U+3), (2.2, U+2.4)], N, 1); strip_n(g, pl(1, [(-15, 1377), (-8, 1386), (0, 1395), (8, 1386), (16, 1377)]), 2.6, U+3); bloemblad(g, c+14, 1401, 9, 5, 14, 1.6, U+2, .4, N)


@_diep(2)
def fig_14_rechts(g):
    c, b, u = 307.6, 60, 18; st(g, c, b, u, [(60, 1026), (60, 1474.4)]); k = box(c-55.6, 1026, c+55.6, 1465); g.vlak(box(c-60, 1026, c+60, 1474.4).difference(box(c-55.6, 1025, c+55.6, 1464.6)), u+1.8, 0, N); medaillon(g, c, 1092, 45.8, u, k); medaillon(g, c+.6, 1455.6, 46.4, u, k, -1); g.vlak((c-55.6, 1455.6, c+55.6, 1464.6), u+2.4, 0, N)
    [treden_(g, q, [(1.3, u+2.8), (3, u+1.6), (4, u+.9)], N, 1) for q in delen(box(c-48, 1026, c+48, 1060).difference(Point(c-.3, 1092).buffer(66.6, quad_segs=32))) if q.area > 40]
    aders(g, c, 1092, 45.8, u, 3); aders(g, c, 1455.6, 46.4, u, 4, -1)
    P = boogpaneel(c, 48, (c-.3, 1092, 70.6), (c+1.2, 1455.6, 71.4)); treden_(g, P, [(1.3, u+2.8), (3, u+1.6), (4, u+.9)], N, 1); U = u; pl = lambda s, Q: [(c+s*x, y) for x, y in Q]

    def boven(k):
        for s in (1, -1):
            f = lambda P: pl(s, P); k.streng(f([(37, 1159), (37, 1186)]), 2.2, 2.8, .6); k.bol(c+s*37, 1160.6, 3, 3, 4); k.streng(vloei(f([(37, 1163), (30, 1163), (25, 1165), (29, 1171)]), 6), 3, 3, .6, 1.6); k.streng(vloei(f([(37, 1165), (31, 1177), (26, 1189), (24.6, 1192)]), 6), 1.8, 2.4, .6); [k.blad(vloei(f(P), 5), w, 3.6, .6, .8) for w, P in ((4, [(37, 1166), (42, 1168), (45, 1172)]), (4, [(38, 1174), (43, 1177), (41, 1181)]), (6, [(27, 1163), (18, 1168), (9, 1178)]), (5, [(20, 1163), (12, 1167), (6, 1174)]))]
            for i in range(16): t = i/15; r = 8.6*math.sin(math.pi*(.22+.72*(1-t)))**.8; q = ((i*7) % 5-2)/2; k.bol(c+s*(37-.6*t+q*r*.8), 1188+15*t, 2.8, 2.6, 4.6-abs(q))
            k.streng(vloei(f([(36, 1202), (35, 1210), (37, 1216), (32, 1222), (38, 1229), (41, 1238)]), 6), 2.4, 3, .6, 3.4); k.streng(lijn('A', (c+s*37, 1241.6, 5, s, 0 if s > 0 else 180, 1.2, c+s*32, 1224, c+s*40, 1231)), 2.4, 3.4, .6, 1.4); k.streng(lijn('A', (c+s*18, 1226.6, 5, -s, 0 if s > 0 else 180, 1.2, c+s*30, 1233, c+s*25, 1229)), 2.4, 3.2, .6, 1.4); [k.blad(vloei(f(P), 5), w, 3.6, .6, .8) for w, P in ((5, [(33, 1224), (28, 1226), (24, 1233)]), (4, [(36, 1230), (32, 1233), (27, 1237)]))]
            [k.blad(vloei(f(P), 5), w, h, 1, 1, .5, .2, 4) for w, h, P in ((6.4, 5, [(33, 1213), (24, 1206), (12, 1204)]), (5, 4.4, [(33, 1216), (26, 1211), (15, 1210)]), (4.6, 4, [(33, 1218), (24, 1218.6), (14.6, 1215.6)]))]; k.streng(vloei(f([(6, 1205), (10, 1212), (10.6, 1222), (13, 1231)]), 6), 3, 3, .6, 2)
            loof_(k, f([(14, 1178), (24.6, 1178), (26, 1184), (24.6, 1192), (12, 1191.6), (6, 1188), (9, 1182)]), [f([(15, 1180), (17, 1190)]), f([(20, 1180), (21.6, 1190)])], 3.6, 2.4); [k.blad(vloei(f(P), 5), 4, 3.6, .6, .8) for P in ([(1, 1190), (4, 1176), (9, 1167)], [(1, 1184), (3, 1172), (1.6, 1165)])]
        k.vorm(Polygon(vloei(pl(1, [(-15, 1206), (-16, 1196), (-10, 1190), (0, 1187.6), (10, 1190), (16, 1196), (15, 1206)]), 6)), 6, 5, 1.6); [k.groef([(c+x*.7, 1189), (c+x, 1206)], 1.4, 2) for x in (-12, -8, -4, 0, 4, 8, 12)]; [k.bol(c+10*math.sin(a), 1217-9*math.cos(a), 1.5, 1.5, 7) for a in (math.radians(-80+20*i) for i in range(9))]
    veld(g, (c-48, 1157, c+48, 1249), U, boven, .5); kop(g, c, 1220.6, 25, U+1, 'leeg', N, 0, 1); g.kroon(c-28, c+28, 1246, 'r1.4+7 r1.4-1.2 r1.2-1.4 r3.2-.6 r1.4+1 r1.4-1.6 r1.4', U, links=2, rechts=2, diep=1)
    R = box(c-16.6, 1254, c+17.8, 1307.6); O = box(c-27.6, 1246, c+27.8, 1317.4); g.vlak(O, U+3, 0, N, [R]); g.vlak(R, U+.8, 0, WIT); rand_(g, R, 'r.9+.6 r1-1.6', U+3); rand_(g, O, 'r.9+.6', U+3)
    for y in (1250, 1312.4): rankwerk(g, c-26, c+26, y-3, y+3, 6, U+3, N, 1, 5)
    for x in (c-22.2, c+22.8): [bol(g, x+t*2.4, 1257+4.3*i, 1.8, 1.7, hoog=1.5, uit=U+3) for i in range(12) for t in (1, -1)]; [bol(g, x, 1259+4.3*i, 1.2, 1.2, hoog=1.8, uit=U+3) for i in range(11)]
    g.vlak((c-30, 1317, c+30, 1323), U+2, 0, N); [wig_blok(g, c+x, 1317.6, 1323.4, 2.4, U+2) for x in (-17, -6.4, 6.4, 17)]; g.kroon(c-32, c+32, 1326, 'r1.2+5 r1.4-.8 r1.2-2', U, links=2, rechts=2, diep=1); g.vlak(helft(c, [(0, 1317), (27, 1317.4), (37, 1319.4), (37, 1322.6), (27, 1322), (0, 1322)]), U+1.4, 0, N); g.vlak((c-17, 1325.6, c+17, 1336), U+1.4, 0, N)
    ketting = [(37, 1249), (31, 1253), (43, 1259), (33, 1266), (42, 1273), (32, 1280), (42, 1287), (33, 1294), (42, 1301), (37, 1308), (39, 1317)]

    def zij(k, s):
        f = lambda P: pl(s, P); k.streng(vloei(f(ketting), 6), 2.6, 3.4, .7)
        for i, (x, y) in enumerate(ketting[1:-1]): t = 1 if x > 37 else -1; k.streng(rol_(c+s*(x-t*3.4), y+3.4, 3.4, s*t, 90, 1), 1.6, 3.4, .6); [k.blad(f([(x, y), (x+dx, y+dy)]), 3.6, 3.6, .6, .6) for dx, dy in ((t*4.4, -4), (t*4.6, 3.6), (-t*7, 1))]
        k.bol(c+s*37, 1249, 2.6, 2.6, 4)
    def onder(k):
        for i in range(9): a = math.radians(104+152*i/8); k.streng([(c+1.5*math.sin(a), 1334), (c+15*math.sin(a)*(1 if abs(math.cos(a)) > .4 else 1.1), 1335-14.6*math.cos(a))], 1.6, 4.6, 1, 4.6)
        k.bol(c, 1334, 4, 4, 5)
        for s in (1, -1):
            f = lambda P: pl(s, P); k.streng(rol_(c+s*9, 1334.6, 6, s, 180 if s > 0 else 0, 1.3), 2.4, 4.6, 1, 1.2); [k.blad(vloei(f(P), 5), 5, 3.6, .6, .8) for P in ([(16, 1338), (22, 1339), (25, 1335)], [(20, 1329), (27, 1334), (34, 1331)], [(22, 1329), (30, 1327.6), (36, 1330)])]; k.streng(vloei(f([(36.6, 1327), (32, 1339), (28.6, 1348), (20, 1346)]), 6), 1.8, 2.6, .6); k.streng(f([(37, 1326), (37, 1376)]), 1.6, 2.6, .6)
            for x0, y0, L in ((37, 1343, ((0, 12, 7), (-6, 11, 5), (6, 11, 5), (-8.4, 7, 4), (8.4, 7, 4))), (37, 1366, ((0, 18, 8), (-6, 12, 6), (6, 12, 6), (-7, 20, 6), (7, 20, 6))), (25, 1349, ((0, 11, 7), (-6, 7, 5), (6, 10, 5))), (19.4, 1351, ((0, 14, 6), (-4, 10, 4), (5, 12, 5)))): [k.blad([(c+s*x0, y0), (c+s*(x0+x), y0+y)], w, 4, .6, .8) for x, y, w in L]; k.bol(c+s*x0, y0+5, 2.4, 3.4, 4.6)
    [veld(g, (min(c+s*27, c+s*48), 1246, max(c+s*27, c+s*48), 1322), U, lambda k: zij(k, s), .45) for s in (1, -1)]; veld(g, (c-48, 1325, c+48, 1392), U, onder, .5); leeuwenkop(g, c, 1366, .42, U, 0, .42)
    st(g, c, b, u, [(61.6, 1474), ('t', 1474.4, 1481, 67.4), (62.4, 1481.2), (62.4, 1483), [(61.6, 1483.6), (62, 1487), (66, 1490.6)], (69, 1491), (69, 1493.6), ('t', 1494, 1503, 76.6), (76.6, 1503.4), (76.6, 1515)]); plaatje(g, (222, 1515, 391, 1516.8), 60, 18, N)


def wig_blok(g, x, y0, y1, w, uit): kopvlakken(g, (x-w, y0, x+w, y1), (x, (y0+y1)/2-.2), (x, (y0+y1)/2+.2), uit, 2)


# ---- De losse kapitelen onder aan de plaat ----
def kapiteel_15(g, eind):
    """Kapiteel 15: twee driehoekige velden, een peervormige band met een bloem erin en bladeren op de hoeken; de schacht loopt door tot `eind`."""
    c, b, u = 307, 73, 27; D = [(100.6, 838.6), (100.6, 840.6), [(99.6, 841.4), (95, 844.8)], (94, 845), (94, 847.4), (92.8, 847.8), (92.8, 858)]; dek(g, c, 92.8, u+9, 7, D)
    V = st(g, c, b, u, [(76.4, 857.8), (76.4, 860), [(76, 860.6), (75.4, 868), (75, 880)], [(75, 880), (74, 912), (77, 940), (78.4, 958), (75.4, 973.2)]])
    peer = [(9, 864), (20, 876), (31, 893), (38.6, 910), (41, 928), (38, 946), (30, 959), (19, 966.4), (8, 964), (1, 957)]; W = [(50, 864.6), (22.6, 864.6), (41.6, 888.6)]; g.vlak(helft(c, [(0, 859.6), (60, 859.6), (56, 868), (52, 880), (47, 900), (45, 920), (44.6, 940), (38, 957), (24, 970), (12, 972), (0, 960)]), u+6, -u-1, N, [Polygon(v) for v in om(c, W)]+[Polygon(vloei([(c+x, y) for x, y in [(0, 868), (14, 876), (26, 893), (34, 910), (36.6, 928), (33.6, 945), (26, 956), (17, 961), (6, 960), (0, 956)]], 5)+vloei([(c-x, y) for x, y in [(0, 956), (6, 960), (17, 961), (26, 956), (33.6, 945), (36.6, 928), (34, 910), (26, 893), (14, 876), (0, 868)]], 5)).buffer(0)])
    for v in om(c, W): rand_(g, Polygon(v), [(0, 0), (0, .8), (1, .8), (1, 0), (2.4, 0), (2.4, -3)], u+6, 1, N, 5)
    for s in (1, -1): krulband(g, vloei([(c+s*x, y) for x, y in peer], 6), [7, 8, 8.6, 8.6, 8.6, 8.4, 8, 7, 5], u+7.6, 4, .8)
    banden(g, c, pad_krul(None, [(264.6, 940), (262, 920), (258.6, 902), (253, 883)], (231.6, 873.6, 12, -1, 30, 1.6)), [1.4, 6, 8, 8.4, 8.4, 8.4, 7, 5, 3, 1.6], u+9.4, 9, .8, (231.6, 873.6, 11)); paren(g, c, [(86, 861), (91, 870), (91, 880), (85, 886), (80, 880), (80, 861)], u-14, u-1)
    lippen(g, c, [(91.6, 880), (86, 880.6), (80, 886), (78, 893), (81, 900), (89, 900), (90.4, 896.4), (85.6, 896), (86, 889)], u+2, 14)

    def hart(k):
        for s in (1, -1):
            f = lambda P: [(c+s*x, y) for x, y in P]; loof_(k, f([(1, 915), (6, 910), (12, 909), (18.6, 910), (24, 914.6), (28, 921), (33.6, 924), (27, 928), (29.6, 932.6), (23.6, 932), (21, 937), (16, 931), (10, 936.6), (9, 928), (12.6, 922), (7, 917), (3, 920)]), [f([(6, 913), (16, 914), (24, 922), (28, 925)]), f([(14, 915), (18, 922), (20, 932)])], 4.4, 3); loof_(k, f([(1, 886), (4, 888.6), (8, 887.4), (13.6, 889.6), (9.6, 890.6), (8.4, 896), (8.8, 912), (1, 912)]), [f([(5, 892), (5, 910)])], 4.6, 3); k.streng(lijn('A', (c+s*14, 951, 10.4, s, 90, 1.35, c+s*1, 948, c+s*5, 943)), 4.4, 5, 1, 2)
            k.blad(vloei(f([(1, 946), (5, 934), (10, 938)]), 5), 6, 4, .8, .8); k.streng(vloei(f([(5, 866), (6, 878), (3, 888)]), 5), 2.4, 3, .8)
        k.blad([(c, 944), (c, 918)], 7, 4.4, .8, .8); k.bol(c, 919, 3, 3, 5); k.blad([(c, 912), (c, 870)], 5, 5.4, 1, .8); k.vorm(box(c-7, 952.6, c+7, 958), 5, 1.4, 2); k.groef([(c-7, 955.4), (c+7, 955.4)], 1.2, 1.4, .6, 0)
    veld(g, (c-35, 864, c+35, 963), u, hart, .42, .35, V)

    def top(k):
        [loof_(k, [(c+s*x, y) for x, y in P], [[(c+s*x, y) for x, y in Q]], 4, 2.6) for s in (1, -1) for P, Q in (([(1, 862), (6, 852), (14, 849), (21, 846), (25.4, 848), (18.6, 853), (20.4, 857), (12, 858), (2, 874)], [(3, 864), (10, 855), (20, 849)]), ([(1, 874), (6, 865), (12, 859.6), (17, 858), (24, 860), (18, 864), (17, 868), (10, 868), (4, 876)], [(3, 872), (10, 864), (19, 861)]))]; k.blad([(c, 878), (c, 846)], 5, 4.8, 1, .8)
    veld(g, (c-28, 844, c+28, 880), 0, top, .42, .35, [(u+9, 844), (u+8, 852), (u+7, 860), (u+6.4, 868), (u+5, 880)]); bloemknop(g, c, 839.8, 14.6, 5, u+10, 1)

    def loof(k): hoekloof(k, om_(c), 973, [(70, 58, 885), (63, 52, 889), (57, 50, 907), (52, 45.6, 927.6), (48, 42.6, 943)], 9, 75)
    veld(g, (c-78, 882, c+78, 974), u, loof, .45, .35, V); zijloof(g, c, 77, u, 900, 973, 9); astragaal(g, c, b, u, 973, 982.6, 78.6, 986.4, 75, eind)


def fig_15a(g): kapiteel_15(g, 998)


@_diep(2)
def fig_15b(g):
    k = .421; X, Y = 460.4, 838.4; w = Bouw(); w.X = 9e3; kapiteel_15(Gevel(w, g.H), 990); g.b.d.append({'g': [e for q in w.d for e in (q['g'] if isinstance(q, dict) and 'g' in q and 'm' not in q else [q])], 'm': [k, 0, 0, round(X-k*307, 3), 0, k, 0, 0, 0, 0, k, round(g.H-Y-k*(g.H-838.6), 3)]})
    c, b, u = 460.6, 31, 12.4; V = box(c-24.8, 906.6, c+24.8, 1316.6); g.vlak((c-b, 900.4, c+b, 1323.4), u, W_, N, [V]); inzet(g, V, u, 'r1.4+.8 r1-.8 r3-1.6 r1.2+.6 r1.4-1.6', u-3.2, N, 5)
    st(g, c, b, u, [(32, 1322.6), (32, 1324.6), ('t', 1325, 1328.4, 36.4), (32.6, 1328.8), [(32.6, 1329), (32.8, 1331), (35, 1332.8)], (39, 1333), (42.6, 1334), (43, 1338), (51.4, 1338.2), (51.4, 1343.6), [(50.4, 1344), (48.6, 1348), (45, 1352.6)], (42.4, 1353)]); e, U = 42.4, u+6; V = box(c-34, 1363, c+34, 1479.6); g.vlak((c-e, 1352.6, c+e, 1489), U, W_, N, [V]); inzet(g, V, U, 'r1+.4 r1-.4 r1.6-2.6 r1.2-1.4', U-4.4, N, 4); rand_(g, box(c-38.6, 1357.6, c+38.6, 1485), 'r1.2+.8', U); W = U-4.4

    def krans_(k):
        k.vorm(Point(c, 1420.6).buffer(29, quad_segs=16).difference(Point(c, 1420.6).buffer(20, quad_segs=16)), 3, 4, 1)
        for i in range(26):
            a = 2*math.pi*i/26; s = 1 if math.sin(a) > 0 else -1
            for r, d in ((21.6, -.34), (25, 0), (28.4, .34)): k.blad([(c+r*math.sin(a), 1420.6+r*math.cos(a)), (c+(r+d*9)*math.sin(a+s*.3), 1420.6+(r+d*9)*math.cos(a+s*.3))], 4.6, 5.4, 1.6, .8)
        for a in (0, 90, 180, 270): t = math.radians(a); k.vorm(LineString([(c+19*math.sin(t), 1420.6-19*math.cos(t)), (c+30.6*math.sin(t), 1420.6-30.6*math.cos(t))]).buffer(2, cap_style=2), 6.4, 1.4, 3)
    veld(g, (c-33, 1387, c+33, 1454), W, krans_, .45); schrift(g, 'AVE', c-14.6, c+16.4, 1428.6, 14.4, W, 2, 18)
    for s in (1, -1):
        f = lambda P: [(c+s*x, y) for x, y in P]; lint(g, vloei(f([(1, 1367), (6, 1379), (11, 1378), (10.4, 1368), (17, 1367), (25, 1372), (23, 1380), (17, 1387), (23, 1390), (28, 1392), (29, 1401)]), 6), 3.4, W, 2); lint(g, vloei(f([(2, 1452), (3, 1462), (9, 1466), (15, 1457), (23, 1453.6), (28, 1460), (25, 1470), (14, 1471), (7, 1477)]), 6), 3.4, W, 2); lint(g, vloei(f([(14, 1471), (20, 1475), (23, 1478)]), 5), 3, W, 1.8)
    steel(g, [(c, 1364), (c, 1390)], 1.2, 1.2, W, 1.2, N); bol(g, c, 1366, 3, 3, hoog=3, uit=W); st(g, c, e, U, [(42.4, 1488.6), (42.4, 1490), [(43, 1490.4), (46, 1494), (51, 1497)], (57.8, 1497.4), (57.8, 1514.6)]); plaatje(g, (392, 1514.6, 530, 1516.2), 60, 18, N)


@_diep(1.8)
def fig_16(g):
    c, b, u = 573.4, 28.6, 13; st(g, c, b, u, [(32.4, 870.8), (32.4, 873), [(32, 873.4), (30, 875.8)], (30, 876.4)]); ionisch_vlak(g, c-30.2, c+30.2, u, W_, 875.6, 889.2, 12.4, 884, 891.4, .1, 1.9, 0); st(g, c, b, u, [(28.8, 890), (28.8, 896), (28.6, 896.4), (28.6, 898)]); groeven(g, c, b, u, 897.6, 1044.8, 5, 8, 3.4, 899.4, 1041.4, 1, 0)

    def blokband(y0, y1):
        V = box(c-27, y0+4.4, c+27, y1-3.6); g.vlak((c-31, y0, c+31, y1), u+2.4, W_, N, [V]); inzet(g, V, u+2.4, 'r1+.6 r1.4-2', u-.6, N, 5); ym = (y0+y1)/2; k = Point(c, ym).buffer(8, quad_segs=10)
        for s in (1, -1): kopvlakken(g, (*sorted((c+s*4, c+s*24.6))[:1], y0+6.8, sorted((c+s*4, c+s*24.6))[1], y1-6), *[(c+s*x, ym) for x in (4.4, 17.4)], u-.6, 3)
        g.vlak(k, u+2.8, 0, N); g.knop(c, ym, 8, 'r1+.6 r1-.6', u+2.8)
    blokband(1044.6, 1072.6); groeven(g, c, b, u, 1072.4, 1206.8, 5, 8, 3.4, 1075, 1203, 1, 0); blokband(1206.6, 1234.6); g.vlak((c-b, 1234.4, c+b, 1361), u, W_, N); d = c+1; st(g, d, b, u, [(29, 1360.6), (29, 1363.2), ('t', 1363.6, 1367.8, 32.4), (29, 1368.2), (29, 1370.6), [(29.4, 1371), (31, 1373.4), (33, 1375.6)], [(36, 1376), (38.4, 1378.4), (39, 1382)], (39, 1395), (51, 1395.2), (51, 1398.4), (48.2, 1398.8), (48, 1408), [(47.4, 1408.4), (45.6, 1412), (41.4, 1415)], (41, 1415.4), (41, 1417.4), (39, 1417.8), (39, 1484), (41, 1484.4), (41, 1486.6), [(43, 1487), (45, 1489), (45.4, 1491.4)], (45.6, 1491.8), (45.6, 1514.6)]); plaatje(g, (526, 1514.6, 628, 1516.2), 44, 12, N)


def fig_17(g):
    c, b, u = 769, 85, 30; D = [(130, 838.4), (130, 841), [(129, 842), (125, 845)], (124, 845.2), (124, 847.2), (120, 847.6), [(119, 850), (118, 854), (118, 856.8)]]; dek(g, c, 118, u+14, 10, D); V = st(g, c, b, u, [(90.6, 856.6), (90.6, 865), (88.6, 865.4), [(88.4, 866), (87.6, 880), (87.4, 900)], (87.4, 951.8)])
    banden(g, c, pad_krul(None, [(764, 909.6), (753, 916.6), (741, 916.4), (727, 903), (714, 886), (700, 871)], (671.6, 874.8, 16.6, -1, 66, 1.9)), [2, 4, 6, 7.4, 8.6, 9, 9, 8, 6.4, 5, 3.4, 2], u+13, 11, .8, (671.6, 874.8, 16)); paren(g, c, [(108, 857), (117, 868), (117, 880), (110, 889), (100, 887), (104, 870), (98, 857)], u-10, u+3); lippen(g, c, [(105, 889), (103, 896), (97, 899.4), (90, 898), (88, 890), (94, 887)], u+4, 14)

    def rozas(k):
        for y, r, w in ((889, 31, 2.8), (931, 23.6, 2.4)): k.streng([(c+r*math.sin(a), y-r*math.cos(a)*(.98 if r > 30 else .8)) for a in (2*math.pi*i/48 for i in range(49))], w, 3, .8)
        for s in (1, -1):
            f = lambda P: [(c+s*x, y) for x, y in P]
            for P, w in (([(1, 908), (9, 892), (25, 872)], 10), ([(1, 908), (14, 897), (29, 894.6)], 9), ([(1, 948), (7, 932), (14, 921)], 8), ([(1, 948), (12, 938), (22, 932.6)], 8), ([(3, 948), (12, 950.4), (22, 947)], 4)): q = vloei(f(P), 6); k.blad(q, w, 4.6, 1, 1.2, .5, .3, 6); k.groef(q, 1.2, 1.4, 1)
            k.streng(lijn('A', (c+s*10, 905, 5, s, 200 if s > 0 else -20, 1.2, c+s*2, 909, c+s*4, 911)), 2.2, 4, .8, 1.2); k.streng(lijn('A', (c+s*5.4, 872, 4.6, -s, 180 if s > 0 else 0, 1.2, c, 886, c+s*.4, 878)), 2, 3.6, .8, 1.2)
            loof_(k, f([(9, 862), (16, 861.6), (24, 861.6), (26, 865), (30, 868), (34, 868), (36, 873), (44, 876), (41, 881), (45, 886), (40, 889), (38, 897), (34, 903), (37, 907), (29, 912), (27, 911), (32, 897), (31.6, 884), (27, 872), (18, 863.6)]), [], 3.2, 2); loof_(k, f([(24, 922), (28, 921), (30, 925), (33.6, 927), (30, 931), (31.6, 936), (28, 940), (29.6, 946), (26, 950.6), (12, 951), (20, 948), (24.6, 940), (25, 930)]), [], 3.4, 2)
            [k.blad(vloei(f(P), 5), 7, 3.6, .8, .9, .5, .25, 4) for P in ([(48, 901), (52, 893), (46, 886)], [(56, 894), (60, 886), (56, 878)], [(64, 886), (68, 876), (62, 871)], [(72, 878), (78, 871), (72, 867)], [(40, 911), (43, 904), (37, 900)])]
        k.blad([(c, 908), (c, 867)], 6, 5, 1, 1); k.blad([(c, 948), (c, 914)], 7, 5, 1, 1); k.vorm(box(c-7, 907, c+7, 911), 5.6, 1.4, 2); k.bol(c, 948, 3, 3, 5)
    veld(g, (c-82, 858, c+82, 952), u, rozas, .45, .35, V)

    def topblad(k):
        for s in (1, -1): f = lambda P: [(c+s*x, y) for x, y in P]; loof_(k, f([(1, 847), (5, 842.6), (8, 845), (13, 842.6), (14, 846), (21, 846.6), (17, 850), (20, 853), (13, 853.6), (12, 857.4), (5, 857), (1, 860)]), [f([(3, 853), (16, 848)]), f([(3, 855), (12, 854.6)])], 5, 3, 1.2)
        k.bol(c, 851, 5, 6.4, 7.6, 0, 3); [k.groef([(c+x, 846), (c+x*.6, 856.6)], 1, 1.6, 1) for x in (-2.4, 0, 2.4)]; k.streng([(c, 857), (c, 868)], 4, 5, 1.4, 2.6)
    veld(g, (c-23, 841, c+23, 869), u+6, topblad, .4)

    def loof(k): hoekloof(k, om_(c), 951.8, [(82, 71, 883), (74, 66, 895), (65, 52, 901), (57, 47, 912), (48, 36.6, 922), (42, 33.6, 938)], 9, 87)
    veld(g, (c-89, 880, c+89, 952), u, loof, .45, .35, V); zijloof(g, c, 87.6, u, 895, 951, 9)
    V = st(g, c, b, u, [(88, 951.4), ('t', 951.6, 968.4, 97.4), (88, 968.6), (87.6, 971), [(87.4, 971.4), (85.4, 986), (87, 1003.6)]]); R = u+97.4-b
    for i in range(15):
        x = c-89+178*i/14; bol(g, x, 957.8, 5.3, 4.9, hoog=6, uit=R-4); [bloemblad(g, x+t*2.8, 961.4, 6.4, 4.4, 180-t*34, 3.4, R-3.4, .6, N) for t in (1, -1)]; i < 14 and bloemblad(g, x+6.4, 955, 11, 3.6, 180, 3.4, R-2.4, .6, N); i < 14 and bloemblad(g, x+6.4, 963, 5, 4, 180, 3, R-4, .6, N)

    def nek(k):
        f = lambda P: [(c+x, y) for x, y in P]; k.streng([(696.6+8*math.cos(a), 991.4+7.4*math.sin(a)) for a in (2*math.pi*i/20 for i in range(21))], 3.6, 4, 1); [k.streng(vloei(P, 5), 4, 3.6, .8) for P in ([(690, 984), (684, 976), (683, 1000)], [(690, 983), (694, 978), (697, 973)], [(690, 996), (685, 1001)])]
        k.vorm(Polygon(vloei([(711, 981), (714, 974), (721, 970.6), (729, 973), (732, 980), (724, 981), (716, 980), (711, 981)], 4)).buffer(0), 8, 4, 3); k.groef(vloei([(712, 979.6), (721, 978), (731, 980)], 4), 1.4, 2); k.vorm(Polygon([(717, 992), (726, 992), (729, 999), (724, 1003), (709, 1003), (715, 998)]), 4.4, 3, 1.4); k.blad(vloei([(727, 976), (735, 974), (736.6, 983)], 4), 5.4, 5, 1); k.blad(vloei([(729, 981), (735, 984), (733, 990)], 4), 4.4, 4, 1); [k.streng(vloei(P, 5), 4, 3.6, .8, 2.4) for P in ([(740, 1001), (744, 994), (741, 988), (748, 987)], [(746, 990), (749, 1001)])]
        k.vorm(helft(c, [(0, 973), (4, 973), (7, 976), (9, 981), (14, 975), (17, 977), (17, 984), (13, 993), (7, 999), (0, 1003)]), 5.4, 3.4, 1.6); [k.streng(rol_(c+s*12, 978, 4, s, 180 if s > 0 else 0, 1), 1.6, 6, 2) for s in (1, -1)]; k.bol(c, 975, 5, 3, 6)
        [k.streng(vloei(P, 5), 4, 3.6, .8, 2.4) for P in ([(796, 1001), (799, 992), (794, 984), (799, 980), (806, 980)], [(786, 1001), (789, 994), (787, 986)])]; k.bol(814, 983, 12, 11.4, 4.4, 0, 2.4); k.streng([(814+10*math.cos(a), 983+9.6*math.sin(a)) for a in (2*math.pi*i/24 for i in range(25))], 2.6, 5, 2); k.bol(814, 983, 3.4, 3.4, 7); k.streng(vloei([(804, 992), (808, 1000), (820, 1000), (824, 992)], 5), 2, 2.6, .8)
        [k.streng(vloei(P, 5), 4.4, 4, .8, 3) for P in ([(826, 979), (834, 980), (842, 978), (848, 974)], [(842, 978), (842, 988), (832, 1000)], [(844, 984), (849, 994), (854, 1002)], [(834, 994), (842, 994), (850, 988), (855, 976)])]; k.bol(842, 980, 4, 4, 5)
    veld(g, (681, 969, 858, 1004), 0, nek, .42, .35, V); kop(g, 721, 986, 17, u+2, 'leeg', N, 0, 0); kop(g, c, 987, 18, u+4, 'leeg', N, 0, 0); st(g, c, b, u, [(88, 1003.4), ('t', 1003.8, 1015, 94), (88, 1015.2), (88, 1018), (85, 1018.4), (84.6, 1083)])


@_diep(1.2)
def fig_18(g):
    c, b, u = 950.4, 53.6, 20; D = [(80, 1028), (80, 1030), [(79, 1031), (74, 1035.4)], (73.4, 1036), (73.4, 1038), [(71, 1038.4), (69.6, 1042), (69.4, 1048.6)]]; dek(g, c, 69.4, u+10, 8, D); V = st(g, c, b, u, [(56.4, 1048.4), (56.4, 1051), [(56, 1051.4), (54.6, 1058), (54, 1070)], (54, 1105.8)])
    banden(g, c, pad_krul((897.8, 1058.8, 9.4, -1, 60, 1.6), [(910, 1056), (920, 1070), (929.6, 1082.6)], (943.6, 1082, 6.6, -1, 262, 1.3)), [1, 3, 5, 6, 6, 6, 5, 3, 1], u+8, 9, .6, (897.8, 1058.8, 9)); paren(g, c, [(66, 1050), (70, 1058), (69, 1070), (63, 1070), (62, 1050)], u-12, u-1); lippen(g, c, [(68, 1072), (64, 1069), (56, 1069), (53.6, 1074), (59, 1077), (60, 1083), (66, 1083), (69, 1078)], u+2)

    def loof(k):
        hoekloof(k, om_(c), 1105.8, [(51, 43, 1067), (44, 35, 1074), (38, 28, 1077.6), (31, 23, 1091)], 8, 54.4); hart_loof(k, c, 1105.8, 1092, 7)
        for s in (1, -1): k.streng(vloei([(c+s*x, y) for x, y in ((2, 1104), (7, 1094), (10, 1099), (15, 1100), (13, 1096))], 6), 3, 3.6, .8, 1.6); k.blad([(c+s*8, 1104), (c+s*18, 1100)], 4, 3, .6)
    veld(g, (c-56, 1064, c+56, 1106.4), u, loof, .4, .35, V); zijloof(g, c, 54, u, 1072, 1105, 7)

    def haar(k):
        k.vorm(Polygon(vloei([(c+x, y) for x, y in ((0, 1029.6), (10, 1029), (20, 1036), (25, 1048), (22, 1060), (17, 1072), (12, 1078), (0, 1078), (-12, 1078), (-17, 1072), (-22, 1060), (-25, 1048), (-20, 1036), (-10, 1029), (0, 1029.6))], 4)).buffer(0), 7, 8, 1.6)
        for r, n, a0 in ((21, 15, 150), (15.4, 11, 130)):
            for i in range(n): a = math.radians(-a0+2*a0*i/(n-1)); x, y = c+r*math.sin(a), 1053.6-(r+2)*math.cos(a)*(1.02 if math.cos(a) > 0 else 1.1); s = 1 if x > c else -1; k.bol(x, y, 4.8, 4.8, 11 if r > 20 else 13, 0, 5); k.groef(rol_(x, y, 3.6, s, 200, 1.2), 1.4, 3.4, 1, 0)
    veld(g, (c-29, 1027, c+29, 1080), u+3, haar, .42, .4, None, 6); kop(g, c-.6, 1058.6, 37, u+6, 'leeg', N, 0, 0); astragaal(g, c, b, u, 1105.8, 1112.4, 59.4, 1115.8, 55.6, 1126)


def fig_19(g):
    c, b, u = 714.6, 46, 18; dek(g, c, 56, u-2, 4, [(56, 1150), (56, 1150.3), (81.7, 1158.8), (81.7, 1167.6), [(81.4, 1168), (80, 1173), (75, 1176.6), (70.6, 1179)], (70, 1183)]); V = st(g, c, b, u, [(53, 1182.8), (53, 1185), [(52.8, 1185.6), (52, 1194), (51.4, 1210)], [(51.4, 1210), (51, 1230), (52.4, 1250), (52.8, 1266)]])
    banden(g, c, pad_krul((661.6, 1197.6, 5.6, -1, 100, 1.1), [(668, 1187), (677, 1185), (690, 1187.6), (702, 1199.6), (709.6, 1215), (713, 1231)], (698, 1247, 14.4, 1, 0, 1.4)), [1, 2.6, 3.4, 3.8, 3.8, 3.8, 3.8, 3.6, 3, 1.4], u+6, 7, .6); paren(g, c, [(68, 1184), (74, 1190), (76, 1199), (70, 1208), (62, 1206), (64, 1194), (62, 1184)], u-14, u-1); lippen(g, c, [(70, 1185), (75.6, 1191), (75.6, 1199), (70, 1206), (65, 1200), (66, 1190)], u-6, 10)

    def loof(k):
        for s in (1, -1):
            f = lambda P: [(c-s*x, y) for x, y in P]; loof_(k, f([(33, 1258), (32, 1240), (35.6, 1222), (43, 1206), (50, 1197), (46, 1190), (38, 1187.6), (27, 1190), (17, 1198.6), (9, 1210), (4.6, 1224), (2.6, 1238), (3, 1229), (7, 1222), (12, 1221.6), (15, 1211), (20, 1209), (23.4, 1219), (25, 1206), (26, 1197), (32, 1200), (34, 1192.6), (39, 1190.6), (42, 1192.6), (39, 1200), (31, 1216), (27.6, 1236), (29, 1258)]), [], 3.4, 2.4); [k.groef(vloei(f(P), 5), 1.4, 1.8, .8) for P in ([(45, 1192), (30, 1193), (14, 1207)], [(28, 1240), (25, 1226), (22.6, 1210)], [(30, 1222), (34, 1208), (40, 1196)])]
            [k.streng(vloei(f([(d, 1266), (d+1, 1246), (d+7, 1224), (d+15, 1206)]), 6), 2.2, 4.4, .8) for d in (34, 37)]; k.streng(lijn('A', (c-s*46, 1249.6, 6.6, -s, 0 if s > 0 else 180, 1.2, c-s*41, 1266, c-s*40, 1257)), 2.2, 3.6, .8, 1.4); [k.blad(vloei(f(P), 5), 4, 3.4, .6, .8) for P in ([(51, 1240), (49, 1230), (51.6, 1222)], [(50, 1228), (48.6, 1218), (51, 1211)])]
    veld(g, (c-53, 1184, c+53, 1266.6), u, loof, .45, .35, V); zijloof(g, c, 52, u, 1212, 1266, 7); bloemknop(g, c, 1190, 14, 6, u+11); st(g, c, b, u, [(53, 1265.4), ('t', 1265.6, 1277, 59.4), (53, 1277.2), (53, 1283), (46, 1283.4), (46, 1317)])


@_diep(1.2)
def fig_20(g):
    c, b, u = 919.4, 62, 23; dek(g, c, 80, u+12, 0, [(93.6, 1149.8), (93.6, 1152), [(93, 1153), (88, 1157.6), (86.4, 1160)], (86, 1160.4), (86, 1164.8), (82, 1165.2), [(81.6, 1168), (80, 1173), (80, 1176.4)]]); st(g, c, b, u, [(74, 1176), (74, 1180), (62.4, 1184), (62, 1209), (62, 1267.2)]); U = u+13
    g.vlak(unary_union([Polygon([(c-90, 1184), (c-70, 1176), (c+70, 1176), (c+90, 1184), (c+60, 1210), (c-60, 1210)]), *[Point(c+s*59.6, 1222).buffer(38, quad_segs=14) for s in (1, -1)]]).buffer(0), U-5, W_-2, N); W = vloei([(c, 1176.4), (c-34, 1177.6), (c-62, 1184), (c-80, 1196), (c-91, 1211), (c-93, 1227), (c-87.6, 1241.4), (c-75, 1251.6), (c-60, 1254)], 6)+rol_(c-58.4, 1227.6, 26, -1, 268, 2.2, .1)[1:]; B = [11, 12.6, 15, 18, 19, 15, 10, 7.6, 6, 5, 4, 3, 1.6]
    for s in (1, -1):
        P = W if s < 0 else [(2*c-x, y) for x, y in W]; krulband(g, P, B, U, 8, .8); m = [0]
        for p, q in zip(P, P[1:]): m.append(m[-1]+math.dist(p, q))
        for z in (.34, -.02):
            Q = []
            for i in range(1, len(P)-1): l = m[i]/m[-1]*12; w = (B[min(int(l), 11)]+(B[min(int(l), 11)+1]-B[min(int(l), 11)])*(l-int(l)))/2*z; dx, dy = P[i+1][0]-P[i-1][0], P[i+1][1]-P[i-1][1]; h = math.hypot(dx, dy) or 1; Q.append((P[i][0]-dy/h*w*s, P[i][1]+dx/h*w*s))
            steel(g, Q[:int(len(Q)*.62)], .7, .5, U, 1.2, N)
        strip_n(g, vloei([(c+s*x, y) for x, y in ((58, 1204.6), (44, 1205.4), (32, 1210), (14, 1211.6), (6, 1208))], 6), 3.2, U-1); [steel(g, vloei([(c+s*x, y) for x, y in P], 6), 1.2, .6, U-3.6, 1.3, N) for P in ([(14, 1211), (28, 1212), (36, 1218), (39, 1224)], [(16, 1210), (32, 1210), (42, 1213), (46, 1220)], [(18, 1209), (34, 1207), (48, 1206)])]; g.knop(c+s*58.4, 1227.6, 3.6, 'k2+2 r.1', U)

    def palmet_(k):
        for a, l, w in ((0, 38, 8), (24, 35, 6.4), (43, 32, 6), (62, 27, 5.6), (84, 23, 5)):
            for s in ((1, -1) if a else (1,)): t = math.radians(a)*s; e = math.radians(a*.72)*s; k.blad(vloei([(c, 1191), (c+l*.55*math.sin(t), 1190-l*.55*math.cos(t)), (c+l*math.sin(e)*1.02, 1190-l*math.cos(e))], 5), w, 4.6, .9, 1.2, .62)
        for s in (1, -1): k.streng(rol_(c+s*12.4, 1199, 8, s, 180 if s > 0 else 0, 1.6), 3, 4.6, 1, 1.2); k.blad(vloei([(c+s*18, 1196), (c+s*24, 1190), (c+s*29, 1191)], 5), 5, 3.6, .8, .8); k.streng(vloei([(c+s*2, 1212), (c+s*5, 1204), (c+s*4.4, 1198)], 5), 2.4, 4, .8)
        k.blad([(c, 1213), (c, 1192)], 5, 4.6, .9, .8, .5)
    veld(g, (c-31, 1149, c+31, 1214), 0, palmet_, .42, .35, [(u+25, 1149), (u+20, 1160), (U+1.6, 1168), (U+1, 1186), (U-2, 1200), (U-3, 1214)]); omtrek(g, c-36, c+36, -u, 1, [(2, 1210), (5, 1213), (4.4, 1221), (2, 1228), (2, 1228.6), ('t', 1229, 1234.6, 3.4), (2.4, 1235), (2.4, 1238), (0, 1238.6)], 0, 0)
    eieren(g, [c-22, c, c+22], 1213, 1228, 21, u+5, 6); [bol(g, c-28.8+9.6*i, 1231.6, 2.7, 2.7, hoog=2, uit=u+2) for i in range(7)]; st(g, c, b, u, [(62.6, 1266.8), ('t', 1267, 1274, 69.6), (64, 1274.2), (64, 1276.8), (62, 1277), (62, 1318)])


# ---- De consoles onder een pilaster ----
@_diep(1.2)
def fig_21(g):
    c, b, u = 715.8, 47.6, 20; st(g, c, b, u, [[(59.4, 1346), (56.4, 1352), (54.4, 1360), (53.6, 1369.4)], (60, 1369.6), (60, 1372.6), [(59.4, 1373), (58, 1377), (54, 1380)], (53, 1380.4)]); r = 24; X = (c-50.6, c+50.6); Y = 1404; U = u+10; band = LineString([(X[0], Y), (X[1], Y)]).buffer(r, quad_segs=16)
    g.vlak(unary_union([Point(x, Y).buffer(r-1, quad_segs=16) for x in X]+[box(X[0], 1380.4, X[1], 1391)]), U-3, W_-2, N); st(g, c, b, u, [(47.6, 1390), (47.6, 1440.6)])
    for a, e, h in ((r, r-2, 1.2), (r-8, r-9.6, 0), (r-10.4, r-12, -.6)): w = unary_union([Point(x, Y).buffer(a, quad_segs=18) for x in X]+[box(X[0], Y-a, X[1], Y-2)]); i = unary_union([Point(x, Y).buffer(e, quad_segs=18) for x in X]+[box(X[0]+(0), Y-e, X[1], Y+99)]); g.vlak(w.difference(i).intersection(unary_union([box(0, 0, X[0], 9999), box(X[1], 0, 9999, 9999), box(0, 0, 9999, Y)])) if a == r else unary_union([Point(x, Y).buffer(a, quad_segs=18).difference(Point(x, Y).buffer(e, quad_segs=18)) for x in X]), U+h, W_-2, N)
    g.vlak((X[0]+13, 1389, X[1]-13, 1391.4), U, 0, N); L = [(X[0]+19*math.cos(math.radians(a)), Y-19*math.sin(math.radians(a))) for a in range(330, 89, -12)]+[(X[0]+5.4*i, Y-19) for i in range(1, 19)]+[(X[1]+19*math.cos(math.radians(a)), Y-19*math.sin(math.radians(a))) for a in range(90, -151, -12)]
    for x, y in L[::1]: (X[0]+12 < x < X[1]-12 and y > Y) or bol(g, x, y, 1.9, 1.9, hoog=1.8, uit=U-3.2)
    for x in X: None; roosje(g, x, Y, 9, 8, U-3); [bol(g, x+13.8*math.cos(a), Y+13.8*math.sin(a), 1.2, 1.2, hoog=1.4, uit=U-3) for a in (2*math.pi*i/20 for i in range(20))]
    balk(g, c-36, c+36, [(0, 1390), (u+7, 1391), (u+7, 1392), (u+5.6, 1398), (u+3.4, 1402.4), (u+3.4, 1403), (u+5, 1404), (u+5, 1411.4), (u, 1412.4), (0, 1412.4)]); eieren(g, [c-24, c, c+24], 1390.4, 1403, 22, u+6, 6)
    for a, e in ((-18, -7), (6, 17)): bol(g, c+(a+e)/2, 1406.2, 5.6, 1.4, hoog=1.2, uit=u+5)
    for x in (-34, -30, -26, -22, -2.4, 1.4, 21, 25, 29, 33): bol(g, c+x, 1406.2, 1.4, 1.4, hoog=1.2, uit=u+5); 
    [bol(g, c-34+4*i, 1402.6, 1.2, 1, hoog=1, uit=u+4) for i in range(18)]

    def rank21(k):
        for s in (1, -1):
            f = lambda P: [(c+s*x, y) for x, y in P]; k.streng(lijn('K', (c+s*39, 1427, 7, -s, 250 if s > 0 else 290, 1.2, c+s*11.6, 1425, 7.4, -s, 30 if s > 0 else 150, 1.3, .4)), 2.8, 3.8, .8); [k.blad(vloei(f(P), 5), w, 3.8, .7, .9, .55, .2, 3) for w, P in ((6, [(2, 1420), (7, 1414), (16, 1413)]), (7, [(17, 1418), (24, 1415), (32, 1416)]), (5, [(22, 1421), (27, 1423), (29, 1418)]), (6, [(24, 1428), (28, 1434), (34, 1437)]), (5, [(22, 1428), (22, 1435), (16, 1436.6)]), (4, [(1, 1432), (4, 1436), (9, 1437)]))]
        k.streng([(c, 1412), (c, 1434)], 2.4, 3.6, .8); k.vorm(box(c-5, 1419.6, c+5, 1423), 4.4, 1, 2); k.blad([(c, 1430), (c, 1439.6)], 5, 4, .8)
    veld(g, (c-47, 1412, c+47, 1440), u, rank21, .42); st(g, c, b, u, [(48, 1440.2), ('t', 1440.6, 1448.4, 55.4), (48.4, 1448.8), (48.4, 1451.6), (45, 1452)])
    A = unary_union([helft(c, [(0, 1451.6), (45, 1451.6), (44.6, 1466), (40, 1467.6), (36.4, 1471), (34, 1475), (33.6, 1481), (0, 1481)]), Point(c, 1481).buffer(24.2, quad_segs=16)]); g.vlak(A, u-2, W_, N); I = helft(c, [(0, 1458.4), (35.4, 1458.4), (35, 1462), (30, 1467), (28, 1473.8), (0, 1473.8)]).difference(Point(c, 1481).buffer(18)); treden_(g, I, [(1.2, u-1.2)], N, 1.4); g.knop(c, 1481, 17, 'r1.2+.8 r1-.8', u-2); g.knop(c, 1481, 9.6, 'r1+1.4 r.8-.8', u-2); roosje(g, c, 1481, 8.4, 9, u-2)


def fig_22(g):
    c, b, u = 922, 66.6, 24; st(g, c, b, u, [[(85.6, 1337), (82, 1346), (79.6, 1358), (78.6, 1370.6)], (104, 1371), (104, 1377), [(103, 1377.4), (100, 1382), (95, 1386.4)], (94, 1387), (89.8, 1387.4), (89.8, 1404), [(80, 1404.2), (79, 1410), (76, 1416), (72, 1420.6)], (72, 1421.6), (74, 1422), (74, 1423.4), (75, 1423.6), (75, 1430), (74, 1430.4), (74, 1433), [(70, 1433.4), (67.4, 1436), (66.6, 1440)], (66.6, 1452.4), ('t', 1452.6, 1459.4, 73.8), (66.8, 1459.8), (66.8, 1467.4), (61, 1467.8)])
    [g.samen(lambda: [bol(g, x+t*2.6*w/4, 1405, 17.6 if not t else 13.6, 1, 16.6, hoog=h, uit=u+10) for t, w, h in ((0, 0, 10),)]) for x in (c-60, c, c+60)]
    for x in (c-60, c, c+60): [steel(g, [(x+w*math.cos(math.radians(a)), 1405+15.4*math.sin(math.radians(a))) for a in range(0, 181, 15)], .7, .7, u+20-w*.34, 1.2, N) for w in (3.4, 7.4, 11.6)]
    for x in (c-30.4, c+30.4): bol(g, x, 1406, 5.4, 5.6, hoog=4.4, uit=u+15); bloemblad(g, x, 1411, 10, 4, 180, 2.4, u+11, .6, N); [bloemblad(g, x, 1420.6, 11, 5, t*66, 3, u+8, .6, N) for t in (1, -1)]
    for i in range(6): x = c-73.6+29.6*i; bol(g, x if 0 < i < 5 else x+(2 if i == 0 else -2), 1426.8, 7, 2.7, hoog=2, uit=u+8.4)
    for i in range(5): [bol(g, c-59+29.6*i+4*t, 1426.8, 1.9, 2.1, hoog=1.8, uit=u+8.4) for t in (-1, 0, 1)]
    [bloemknop(g, x, 1443, 9.2, 6, u) for x in (c-53.4, c, c+52.6)]; [bol(g, x, 1443.4, 4, 4, hoog=4, uit=u) for x in (c-27, c+26)]
    A = unary_union([helft(c, [(0, 1467), (62.6, 1467), (61, 1472), (60.4, 1485), (54, 1485.4), (52, 1489), (48, 1492), (43, 1492.6), (38, 1489), (36, 1485.4), (30.6, 1486.4), (28, 1492.4), (19, 1492.8), (0, 1493)]), Point(c, 1489).buffer(19.4, quad_segs=16), *[Point(c+s*44.6, 1485.6).buffer(8) for s in (1, -1)]]); g.vlak(A, u-4, W_, N); [krul(g, c+s*44, 1485, 7, s, 0 if s > 0 else 180, 1.4, .2, uit=u-4) for s in (1, -1)]; kring(g, c, 1488.6, 11, 'r1.4+1.4 r1.2-1.4', u-4)


@blad('067L', 'Pilasters', (18, 5), 1580)
def _(b, H):
    g = Gevel(b, H)
    for doe in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9, fig_10, fig_11, fig_12, fig_13, fig_14_links, fig_14_rechts, fig_15a, fig_15b, fig_16, fig_17, fig_18, fig_19, fig_20, fig_21, fig_22): doe(g)
