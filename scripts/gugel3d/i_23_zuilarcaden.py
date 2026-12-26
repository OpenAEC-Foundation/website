"""Deel I, plaat 52: arcaden met pilasters of halfzuilen ervoor, hun plattegronden en een loggia met beelden in nissen."""
from i_22_arcaden import *


# ---- Hulpen ----
def bogen(g, vak, assen, r, Y, voet, diep, kern=None):
    """Een muur met boogopeningen. `kern` = (dikte van de voorste schil, inspringing): erachter ligt een smallere kern."""
    O = lambda q: [poort(a-q, a+q, voet+9, Y) for a in assen]
    if kern: g.vlak(vak, 0, kern[0], N, O(r)); g.vlak(vak, -kern[0], diep, N, O(r+kern[1]))
    else: g.vlak(vak, 0, diep, N, O(r))


def archi(g, a, Y, r, leden_, voet, X, uit=0):
    """Een archivolt met rechte einden tot `voet`, loodrecht afgesneden waar hij buiten X = (links, rechts) valt."""
    l, q = a-r < X[0], a+r > X[1]; a0 = math.degrees(math.acos((X[0]-a)/r)) if l else 180; a1 = math.degrees(math.acos((X[1]-a)/r)) if q else 0; recht = voet > Y+.2
    g.lijst([*([] if l or not recht else [(a-r, voet)]), *cirkelboog(a, Y, r, a0, a1, stap=4), *([] if q or not recht else [(a+r, voet)])], leden_, uit, 2 if l and q else 6 if l and abs(a-X[0]) > .5 else 7 if q and abs(a-X[1]) > .5 else 0)


def penant(g, c, w, y0, y1, diep, kern=None):
    if kern: g.vlak((c-w, y0, c+w, y1), 0, kern[0]); g.vlak((c-w+kern[1], y0, c+w-kern[1], y1), -kern[0], diep)
    else: g.vlak((c-w, y0, c+w, y1), 0, diep)


def grondplan(g, lagen_, uit=2.4):
    """Een plattegrond als staande plaat: elke laag van de tekening ligt iets hoger dan de vorige."""
    for i, p in enumerate(lagen_): [g.vlak(d, uit+4.4*i, 0) for d in delen(unary_union(p))]


def ossenkop(g, x, y, uit):
    """Een ossenschedel met linten, zoals in een Dorisch fries."""
    def maak():
        bol(g, x, y-6, 5.4, 4.6, 6, hoog=4.6, uit=uit); bol(g, x, y+2, 3.2, 6, 8, hoog=4, uit=uit); bol(g, x, y+9.6, 3.6, 2.4, hoog=3.4, uit=uit)
        for s in (1, -1):
            steel(g, vloei([(x+s*4, y-8.6), (x+s*8.6, y-8.4), (x+s*11, y-13)], 4), 1.6, .7, uit+.6, 1.3); bloemblad(g, x+s*4.6, y-6, 5.4, 3, s*108, 1.8, uit+.4, .5); bol(g, x+s*3.3, y-4, 1.3, 1.1, hoog=5, uit=uit)
            steel(g, vloei([(x+s*7, y-8), (x+s*10, y-2), (x+s*7.6, y+4), (x+s*9.4, y+9)], 4), .8, .8, uit, 1.4); bol(g, x+s*9.4, y+10.4, 1.6, 2, hoog=2, uit=uit)
    g.samen(maak)


def patera(g, x, y, r, uit): kring(g, x, y, r*.76, f'r{r*.05:.2f}+{r*.14:.2f} k{r*.12:.2f}+{r*.08:.2f} r{r*.07:.2f}', uit); g.knop(x, y, r*.8, f'r{r*.2:.2f}+.3 h{r*.2:.2f}-.2 r{r*.1:.2f} k{r*.2:.2f}+{r*.26:.2f} r.1', uit)


# ---- Arcaden met een orde ----
def fig_1(g):
    # 1: toscaanse pilaster, een boog van blokken met knieën en een imposteblok.
    c, m, r, Y, T, u = 192, 305.5, 77, 299.5, 36, 11; X = (85.5, 304.4); A = (2*c-m, m); w = m-r-c; k = dict(links=0, rechts=0); I = lambda s, a, e=0: (A[(s+1)//2]-s*(r-e)*math.cos(math.radians(a)), Y-(r-e)*math.sin(math.radians(a)))
    O = [poort(a-r, a+r, 310, Y) for a in A]; g.vlak((X[0], 196, X[1], Y), -4.2, T, N, O); L = [[I(-1, a, 6), (c-d, y), (c+d, y), I(1, a, 6)] for a, d, y in ((16.5, 21, 270.5), (33, 30, 244.5), (49, 46, 221.5))]
    for s in (1, -1): L += [[I(s, 65.4, 6), (c+s*69.8, 194)], [I(s, 81.5, 6), (c+s*99.4, 194)], (c+s*30, 221.5, c+s*30, 244.5), (c+s*46, 194, c+s*46, 221.5)]
    voegwerk(g, (X[0], 196.4, X[1], Y), L, unary_union(O)); penant(g, c, w, 299, 531, T); kap_(g, c-w, c+w, 325, 'r25.5+5.6', 0, T)
    g.vlak([(c-23.5, 505), (c-23.5, 420), (c-20.5, 225), (c+20.5, 225), (c+23.5, 420), (c+23.5, 505)], u, 2); kap_(g, c-23.5, c+23.5, 531, 'r11.6+8 k9.4-6 r5-.4', u, 6); kap_(g, c-20.5, c+20.5, 225.4, 't4.4+2 r8.4 r1.6+1 k12+6 r2.6+.6', u, 6)
    kap_(g, *X, 196.5, 'r20 r6+2 r27.4-1.6 k8.6+6.4 r1.6+.8 r11.6+6 r1.4+.8 z12.6+9 r2.8+.8', u, T, **k); grond(g, 82, 304.4, 531, 34, 48)


def fig_2(g):
    # 2: toscaanse pilaster op een voetstuk, met een archivolt.
    c, m, r, Y, V, T, u = 426.5, 305, 88.5, 285.5, 288.6, 36, 11; X = (304.6, 523); A = (m, 2*c-m); w = c-m-r; k = dict(links=0, rechts=0)
    bogen(g, (X[0], 176, X[1], V), A, r, Y, V, T); [archi(g, a, Y, r, 'r8.6+1.2 r.6+.4 r5.6+.6 h2.2+1.4 r1.5+.6', V, X) for a in A]; penant(g, c, w, V-.4, 531, T); kap_(g, c-w, c+w, 305, 'r1+.7 r5-.4 k6+4.2 r1+.6 r3.4+.4', 0, T); kap_(g, c-w, c+w, 531, 'r8+1.6', 0, T)
    g.vlak((c-17, 195, c+17, 423), u, 2); kap_(g, c-17, c+17, 199.4, 't4+1.6 r8.6 r1+.8 k6.6+4.6 r2.2+.8', u, 6); kap_(g, c-17, c+17, 442, 'r10+7.4 h5.4-5 r4.2-.8', u, 6)
    P = u+7.6; g.vlak((c-24.4, 441.6, c+24.4, 531), P, 2); kap_(g, c-24.4, c+24.4, 449, 'h5.6+5.4 r1.6+1.4', P, 6); kap_(g, c-24.4, c+24.4, 531, 'r2+6.4 h8-5 r2-.4', P, 6)
    kap_(g, *X, 177, 'r15.4 r3.4+2 r24-1.6 r2.4+1.4 k5.6+4.4 r8.4+6 r3+1 z7+5 r2.6+.8', u, T, **k); grond(g, 304.6, 526, 531, 34, 48)
    grondplan(g, [[box(306.5, 439, 336, 462)], [box(306.5, 397, 322, 405), box(306.5, 403.5, 340, 439.5), box(306.5, 438, 326, 451)]])


def fig_3(g):
    # 3: dorische pilaster, een fries met ossenkoppen en schotels.
    c, m, r, Y, V, T, u, K = 662, 783.7, 85, 294.5, 300, 40, 9, (19, 7); X = (563.5, 783.6); A = (2*c-m, m); w = m-r-c; k = dict(links=0, rechts=0)
    bogen(g, (X[0], 185, X[1], V), A, r, Y, V, T, K); [archi(g, a, Y, r, 'r8.4+1.2 r.6+.5 k4+2.4 r2+.8', V, X) for a in A]; penant(g, c, w, V-.4, 530, T, K); kap_(g, c-w, c+w, 328, 't3+1.4 r6.4 t3+1.6 r3.2 k7+4.4 r1+.6 r4.4+.8', 0, K[0]); kap_(g, c-w, c+w, 530, 'r20+4.4 k3.6-2.6 r2.4-.8', 0, K[0])
    g.vlak([(c-20.3, 506), (c-20.3, 430), (c-18.8, 213), (c+18.8, 213), (c+20.3, 430), (c+20.3, 506)], u, 2); kap_(g, c-18.8, c+18.8, 214, 't4+1.6 r8 r1+.8 r2.6+.6 k9+6 r3.4+.8', u, 6); kap_(g, c-20.3, c+20.3, 530, 'r14+8 r.2-4 t5+3 r1.6-1 h3.6-2.4 r1-.2', u, 6)
    kap_(g, *X, 186, 'r9 r6.8+1.4 r1.2+1.6 k4+2 r2.6+.8 r29-4.4 r1+.6 k3+2.2 r.8+.6 r3.6 h3.6+3 r.6+.6 r5.6+5 r1.6+.8 z8.2+6 r2.4+.8', u, T, **k); f = u+1.4
    dieper(g, 1.2, lambda: ([patera(g, x, 147.4, 11.4, f) for x in (589, 637.6, 686, 734.5)], [ossenkop(g, x, 149, f) for x in (613.3, 661.8, 710.3, 758.9)]), f); grond(g, 560, 783.6, 530, 28, 52)


def fig_4(g):
    # 4: dorische pilaster op een voetstuk, met trigliefen en schotels.
    c, m, r, Y, V, T, u, K = 901, 783.7, 87, 275, 281.6, 40, 9, (19, 7); X = (783.8, 1003); A = (m, 2*c-m); w = c-m-r; k = dict(links=0, rechts=0)
    bogen(g, (X[0], 169, X[1], V), A, r, Y, V, T, K); [archi(g, a, Y, r, 'r8.6+1.2 r.6+.5 k3.4+2.2 r1.6+.8', V, X) for a in A]; penant(g, c, w, V-.4, 527, T, K); kap_(g, c-w, c+w, 297.6, 'r1+.6 r6-.2 h5+4.6 r1+.6 r3+.6', 0, K[0]); kap_(g, c-w, c+w, 527, 'r17+6 k4-3.6 r2-.6', 0, K[0])
    g.vlak((c-15.7, 188, c+15.7, 421), u, 2); kap_(g, c-15.7, c+15.7, 191.5, 't3.6+1.5 r4 r.8+.6 k9.4+4.6 r3.7+1', u, 6); kap_(g, c-15.7, c+15.7, 436, 'r6+6.4 h5-4.4 r4.6-.6', u, 6); wigsteen(g, (783.8, 791.6), (783.8, 790.2), [(8, 170), (7.4, 186), (5, 189.6)], T)
    P = u+6.6; g.vlak((c-22, 435.6, c+22, 527), P, 2); kap_(g, c-22, c+22, 449, 'r2.6+.6 r1+.6 h4.4+4.6 r5+1.4', P, 6); kap_(g, c-22, c+22, 527, 'r13+5 k5-3.6 r3.6-.4', P, 6)
    kap_(g, *X, 170, 'r11.6 r3.6+2 r24.8-1.2 r1+.8 k4+2.4 r1+.6 r4+1.4 r9.6+5 r1.2+.8 z6.4+5 r2.4+.8', u, T, **k); f = u+.8
    for x in (781, 821, 861, 902, 941.6, 981.6): a, e = max(x-9, X[0]), x+9; triglief(g, x-9, x+9, 130.6, 155, f, 1.8, X); g.vlak((a, 158.6, e, 160.2), u+1.8, 2); druppels(g, a, e, 160, 162.8, max(2, round((e-a)/3)), u+1, 1.2)
    dieper(g, 1.4, lambda: [patera(g, x, 143, 7.6, f) for x in (801, 841, 881, 921.4, 961.4)], f); grond(g, 783.8, 1006, 527.4, 28, 52)
    grondplan(g, [[box(782, 438, 810, 457), box(806, 419, 818.6, 443)], [box(782, 400.5, 808.5, 439), box(800, 420, 815, 438.5), box(782, 438, 800, 448.5)]])


def fig_5(g):
    # 5: ionische halfzuilen op voetstukken, een tandlijst en consoles als sluitsteen.
    p, r, Y, T, u, b, t = (194, 430), 83, 735.5, 43, 4, 16, 14.6; X = (93.5, 526.5); A = [p[0]-118, p[0]+118, p[1]+118]; w = 35; k = dict(links=0, rechts=0)
    bogen(g, (X[0], 628, X[1], Y), A, r, Y, Y, T); [archi(g, a, Y, r, 'r4+.8 r8+.8 r.8+.6 k3.2+2 r1.5+.8', Y, X) for a in A]; g.consool(302.6, 321.4, 630, 651.8, 12, 7.4, 0); g.vlak((305.6, 634, 318.4, 649), 9, 0)
    kap_(g, *X, 629.5, 'r8.8 r3.4+1 k2.2+1.8 r1.8+.8 r18-3.2 r3+1.4 r3.2+.8 r10.4+.4 k4+4.6 r5.4+6.4 r1+.8 z6+4.4 r1.4+.6', u+t, T, **k); g.tanden(*X, 580, 588.6, 73, u+t+3, 4.4, .58)
    for c in p:
        penant(g, c, w, Y-.4, 981, T); kap_(g, c-w, c+w, 760, 'r1+.6 r4-.2 t2.6+1.4 r3.6 r4.6+1 k5+4.6 r3.6+.8', 0, T); kap_(g, c-w, c+w, 981, 'r15+5.6 k4.6-3 r3.4-1.4', 0, T); kolom(g, c, 895, 629.5, b, 'ionisch', u, 22, 18, t)
        P = u+b*1.34; g.vlak((c-20.5, 894.6, c+20.5, 981), P, 2); kap_(g, c-20.5, c+20.5, 906, 'r1.4+.8 r1.4 k5+4.6 r.8+.8 r2.6+.8', P, 8); kap_(g, c-20.5, c+20.5, 981, 'r15+6.4 k4.6-3.6 r3.4-1.4', P, 8)
    m = 312; grond(g, 88, 528, 981.4, 42, 58); grondplan(g, [[box(m-41, 851.5, m+40, 898), box(m-21, 845, m+21, 852), box(m-28, 896, m+28, 926)], [box(m-34.5, 857, m+34, 892.5), box(m-15.5, 851, m+16, 858), box(m-16, 892, m+16, 897), Point(m, 897).buffer(16, quad_segs=12)]])


def fig_6(g):
    # 6: korinthische halfzuilen op voetstukken, verdiepte zwikken en een kroonlijst op klossen.
    p, r, Y, T, u, b, t, K = (668.5, 902.5), 83.5, 733, 43, 5, 13.2, 12.4, (20, 7); X = (566, 1003); A = [p[0]-117, p[0]+117, p[1]+117]; w = 33.5; k = dict(links=0, rechts=0); Z = []
    for i, c in enumerate(p):
        for s in (1, -1):
            a = c+s*117; q = box(*sorted((c+s*20, a))[:1], 633.6, sorted((c+s*20, a))[1], Y).difference(Point(a, Y).buffer(104.6, quad_segs=32)); q = max((d for d in delen(q)), key=lambda d: d.area).intersection(box(X[0], 0, X[1], 999)); Z.append(q.buffer(-.5).buffer(.5))
    O = lambda q: [poort(a-q, a+q, Y+9, Y) for a in A]; V = (X[0], 628, X[1], Y); g.vlak(V, 0, K[0], N, [*O(r), *Z]); g.vlak(V, -K[0], T, N, O(r+K[1]))
    for q in Z: g.vlak(q, -2.6, K[0]-1); treden_(g, q, [(1.2, -.7), (2.4, -1.6)])
    [archi(g, a, Y, r, 'r4.6+.8 r1.4+1 r5-.2 r.8+.6 k3.4+2 r1.6+.8', Y, X) for a in A]; m = 785.5; wigsteen(g, (m-9.6, m+9.6), (m-8, m+8), [(9, 629.6), (8.4, 645), (6, 650.4)], T); [g.vlak([(m+s*6.4, 632), (m+s*8.4, 632), (m+s*7.2, 648), (m+s*5.4, 648)], 10, -6) for s in (1, -1)]; [bloemblad(g, m+d, 648, l, 4, a_, 2.4, 8, .6) for d, l, a_ in ((-2.6, 10, -14), (2.6, 10, 14), (0, 14, 0))]
    kap_(g, *X, 629.5, 'r3.4 r4.4+.8 r4.6+.8 k2.4+1.8 r1.8+.8 r21.4-4 r1.4+.8 k3.6+2.6 r1+.6 r2+.4 r11.2+.4 r4.4+9 r.8+.8 z5.4+4.4 r1.8+.6', u+t, T, **k); [g.vlak((x-5.2, 573.4, x+5.2, 582.8), u+t+12.4, -u-t-3) for x in (582+21.35*i for i in range(20))]
    for c in p:
        penant(g, c, w, Y-.4, 980, T, K); kap_(g, c-w, c+w, 756, 't3.4+1.4 r8.4 k4+2.6 r.8+.6 h4+3 r2.4+.8', 0, K[0]); kap_(g, c-w, c+w, 980, 'r17+5 k3.4-3 r1.8-1', 0, K[0]); kolom(g, c, 893, 629.5, b, 'korinthisch', u, 27, 16, t)
        P = u+b*1.34; g.vlak((c-18.3, 892.6, c+18.3, 980), P, 2); kap_(g, c-18.3, c+18.3, 911, 't3.6+1.2 r5.6 k5.6+4.4 r.8+.6 r3.2+.8', P, 8); kap_(g, c-18.3, c+18.3, 980, 'r19+7.8 k3.6-2.6 r1 h3.4-3.4 r1.6-.6', P, 8)
    grond(g, 562, 1006, 980.4, 40, 58); grondplan(g, [[box(m-38, 870, m+37.5, 896), box(m-24.5, 890, m+24.5, 920.5)], [box(m-28, 849.5, m+26, 890), box(m-34.5, 870, m+33.5, 890), box(m-17, 888, m+17, 893), Point(m, 893).buffer(17, quad_segs=12)]])


# ---- Fig. 7: loggia met beelden ----
PEER = [(0, 0), (1.6, 0), (4, -3.6), (5.6, -4), (7, -6.2), (8.6, -6.2), (9.4, -3.4), (10.4, -3.4), (12, -.8), (15, .4), (18, .4), (21, -1), (23, -3.6), (24, -3.6), (25.6, -3.8), (27, -6.4), (28.6, -6.4), (29.6, -3), (32, -2.8), (33, -1.6), (36, .2), (39, .6), (43, -.6), (48, -3.4), (54, -6), (59.6, -6.4), (60.4, -5), (61.6, -4), (63.6, -.4), (65, 0)]
ORDE = 'r7.6 r1+.6 r6+.2 r1+.8 k3+1.8 r1+.6 r4.4+.4 r.2-3 t15.6+2.8 r.2 r1.4+1 k3.6+2.6 r1+.6 r5+.8 r6.6+5 r1+.8 z6+4.4 r2+.8'
STOEL = 't2.6+1.2 r3.6 r1+1 k3+2 r5+3.6 r.8+.6 h2+1.6 r1.2+.6'; VOET = 'r12.4+8.6 r6.6-.4 k3-2.4 r1-.6 h3.6-3.2 r.8-.4 t2.4+.8 r.8-.6'


def zwikfiguur(g, c, s, uit=1):
    """Een gevleugelde vrouw in een boogzwik, met de voeten naar de zuil; `s` is de kant van het midden c."""
    P = lambda d, y: (c+s*d, y); S = lambda p, r0, r1, u=0, k=1.3: steel(g, vloei([P(*q) for q in p], 4), r0, r1, uit+u, k); B = lambda d, y, w, op, neer=None, a=0, hoog=5, u=0: bol(g, *P(d, y), w, op, neer, s*a, hoog, uit+u)

    def maak():
        vleugel(g, *P(124, 1101), 34, 17, s, uit, 14, rijen=2); kop(g, *P(121.4, 1086.6), 13.4, uit+3, 'golf', vrouw=1); B(119.6, 1096, 2.8, 4, a=14, hoog=5)
        B(117, 1106, 7.2, 7.4, 9, 16, 7); B(113.6, 1117, 5.6, 7, 6, 18, 6.6); B(110, 1127, 7.4, 6.6, 8, 20, 7.4); [B(117.4+d, 1104.6, 2.7, 2.6, a=16, hoog=3, u=5.4) for d in (-3.2, 3.2)]
        S([(112, 1129), (103.6, 1149), (97.4, 1168), (94.8, 1181)], 4.6, 2, 1.4); S([(107.4, 1128), (100.4, 1146), (95.6, 1164), (94.2, 1176)], 4.4, 2, 2.6); B(94.4, 1184, 1.8, 3, hoog=4)
        S([(112, 1100), (105, 1106), (100, 1116)], 2.4, 1.7, 2); B(99.4, 1117.6, 2, 2, hoog=4, u=2); S([(122.6, 1101.4), (131, 1101), (139, 1095.6)], 2.4, 1.6, 2); B(140.4, 1094.6, 2, 2, hoog=4, u=2)
        for i in range(4): S([(114-2.2*i, 1122+2*i), (110-3*i, 1139+2*i), (103-2.4*i, 1156+2*i), (97.6-.8*i, 1172+2*i)], 1.5, .9, 4.4-.6*i, 1.2)
        S([(116, 1124), (124, 1118), (133, 1112), (140, 1105)], 2.6, 1.2); S([(141, 1094), (152, 1091), (163, 1088.6), (176, 1083)], 1.6, .7); S([(144, 1097), (156, 1093.4), (168, 1088)], 1, .6)
        [bloemblad(g, *P(d, y), 8, 4, s*a, 2, uit, .7) for d, y, a in ((158, 1090, 60), (166, 1088, 110), (176, 1083, 80))]
    g.samen(maak)


def beeld_1(g, c):
    # een jonge man met een mantel over de schouders, steunend op een boomstam
    beeld_(g, c-.6, 1201.4, 1345, -5, -1, 'krul', (((-.115, .37), (-.12, .5)), ((.135, .33), (-.0, .275))), .02, 0); S = lambda p, r0, r1, u=-6: steel(g, vloei([(c+x, y) for x, y in p], 5), r0, r1, u, 1.2)
    for i in range(4): S([(-14+2.6*i, 1231), (-19+4*i, 1250), (-20+4.6*i, 1266), (-15+2*i, 1281-3*i)], 2.6, 1.6, 3-i); S([(13+1.6*i, 1240), (13+2.4*i, 1262), (12+2.6*i, 1284), (12+2.4*i, 1306+4*i)], 2.6, 1.8, -8+i)
    S([(-15, 1300), (-15.6, 1318), (-13.6, 1345)], 4.6, 5.4, -10); [bol(g, c-15+d, y, 1.4, 1, hoog=8, uit=-9) for d, y in ((-2, 1308), (2, 1315), (-1, 1323), (2, 1331))]; S([(-14, 1231), (0, 1237), (10, 1232)], 1.8, 1.8, 6)


def beeld_2(g, c):
    # een krijgsman in een korte tunica, de rechterarm geheven en een voet op een bol
    beeld_(g, c-1, 1204, 1345, -5, -1, 'krul', (((-.17, .27), (-.185, .15)), ((.13, .35), (.155, .52))), .03, 0); S = lambda p, r0, r1, u=-6: steel(g, vloei([(c+x, y) for x, y in p], 5), r0, r1, u, 1.2)
    n = 9
    for i in range(n): t = i/(n-1)*2-1; S([(12*t, 1256), (14.4*t, 1274), (16.4*t, 1291+2*t)], 2.3, 2.6, 3+5.4*math.sqrt(max(0, 1-t*t*.9)))
    S([(-12, 1255), (0, 1258.4), (12, 1255.4)], 1.5, 1.5, 9.6); S([(-13, 1229), (0, 1240), (11, 1252)], 1.4, 1.4, 7); [S([(13+1.4*i, 1236), (15+1.8*i, 1262), (15+2*i, 1290), (14+2*i, 1322+4*i)], 2.6, 1.8, -8+i) for i in range(3)]
    bol(g, c-9, 1337, 8, 8, hoog=9, uit=-4); S([(17.6, 1279), (22, 1279.6)], .9, .9, 2)


def nis_7(g, c, beeld):
    # de nis met schelp, omlijsting, pilasterstijlen en een driezijdig voetstuk
    r, Y, V = 28.5, 1216, 1346; O = poort(c-r, c+r, V+4, Y); g.vlak((c-44, 1169.6, c+44, 1364), 3, 2, N, [O]); nisvak(g, c, r, 1364, Y); schelp(g, c, Y, r-.6, 9, -1.4, -24)
    g.lijst(cirkelboog(c, Y, r, 180, 0, stap=6), 'r5.6 r.8+.8 r2.4 r.8+.6 k3+1.8 r1.6+.8', 3, 0); g.consool(c-5, c+5, 1168.4, 1183, 9.6, 6.6, 3); L = 't2.4+1 r3.4 r.8+.6 k3+2 r1+.6 r3.2+.6'
    for s in (1, -1):
        a, e = sorted((c+s*r, c+s*63)); kap_(g, a, e, 1230, L, 0, 2, links=0, rechts=0); a, e = sorted((c+s*r, c+s*44)); kap_(g, a, e, 1230, L, 3, 2, links=2 if s < 0 else 0, rechts=2 if s > 0 else 0)
        a, e = sorted((c+s*34, c+s*43)); g.vlak((a, 1229.6, e, V), 5.4, -2); kap_(g, a, e, 1350.6, 'r1.2+2 h2-1.2 r1.4', 5.4, 0); a, e = sorted((c+s*31, c+s*46)); Q = box(a+3, 1353.4, e-3, 1360); g.vlak((a, 1350.4, e, 1364), 8, -2, N, [Q]); g.vlak(Q, 7, -2)
    q = leden(L); m = min(v for _, v in q)-2; d = [(v, g.H-1230+t) for t, v in q]; d += [(m, d[-1][1]), (m, d[0][1])]; g.zet(N, 5, [round(v, 1) for i in range(13) for v in (c+r*math.cos(math.pi*i/12), r*math.sin(math.pi*i/12))], 0, [round(v, 1) for e in d for v in e])
    K = [(c+20, 16), (c+20, -3), (c+12, -14), (c-12, -14), (c-20, -3), (c-20, 16)]; plan(g, K, 1364, 1345.2); omloop(g, K, 1350, 'r1+.6 h2.6+1.4 r1.2+.6'); omloop(g, K, 1364, 'r2+1.6 h1.6-1.2 r.6'); g.vlak((c-9.6, 1352, c+9.6, 1358.4), 14.8, -12)
    q = [(c+x, y) for x, y in vloei([(21, 1364), (13, 1368), (6, 1372.6), (1.6, 1378.4)], 4)]; q = Polygon([*q, *[(2*c-x, y) for x, y in q[::-1]]]).buffer(0)
    for i in range(4): [g.vlak(d, 15.4-1.4*i, -8) for d in delen(q.buffer(-2.1+.7*i))]
    for s in (1, -1): steel(g, [(c+s*x, y) for x, y in vloei([(20, 1364.6), (13, 1368.4), (6, 1373), (1, 1378)], 3)], 1.2, .9, 11.6, 1.2)
    bol(g, c, 1378.4, 2, 1.8, hoog=3.4, uit=11); beeld(g, c)


def vak_7(g, c):
    # het vak boven de nis: een geoorde lijst met een reliëf en kleine hangers
    g.vlak((c-55, 1121.4, c+55, 1128.6), 3, 2); g.vlak((c-55, 1159.6, c+55, 1167.4), 3, 2); kap_(g, c-55, c+55, 1170, 'r1+1.4 r1.6+.6', 3, 2); W = 37.3
    for s in (1, -1):
        a, e = sorted((c+s*W, c+s*43)); g.vlak((a, 1128.4, e, 1159.8), 3, 2); x = c+s*48.6; bloem(g, x, 1134, 7, 6, .2, N, 2); [bloemblad(g, x, y, 9, 5.4, 180, 2.4, .2, .4) for y in (1138, 1144.6, 1151)]; bol(g, x, 1157, 1.8, 1.8, hoog=2, uit=.2)
    rand_(g, (c-W, 1128.6, c+W, 1159.6), 'k1.4+1.2 r.6', .2, 1); g.vlak((c-W, 1128.6, c+W, 1159.6), .4, 2); u = .4

    def fig(x, y, a, h, kant):     # een klein liggend of zittend figuur
        P = lambda d, v: (x+kant*d*h, y+v*h); S = lambda p, r0, r1: steel(g, [P(*q) for q in p], r0*h, r1*h, u, 1.3)
        bol(g, *P(.02, -.46), .11*h, .13*h, hoog=.2*h, uit=u); bol(g, *P(0, -.16), .15*h, .2*h, draai=kant*a, hoog=.24*h, uit=u); S([(.02, 0), (.3, .02), (.36, .38)], .1, .06); S([(0, .04), (.2, .16), (.22, .42)], .1, .06); S([(.06, -.26), (.26, -.18), (.36, -.34)], .06, .04); S([(-.08, -.24), (-.2, -.04), (-.1, .08)], .06, .04); bloemblad(g, *P(-.08, .1), .4*h, .2*h, kant*-160, .1*h, u, .6)
    [fig(c+x, y, a, h, k) for x, y, a, h, k in ((-27, 1146, 8, 25, 1), (-10, 1144, -6, 27, -1), (4, 1147, 20, 24, 1), (19, 1144, -8, 27, -1), (29, 1147, 6, 23, -1))]; steel(g, vloei([(c-35, 1157), (c-20, 1156), (c-4, 1157.6), (c+14, 1156), (c+35, 1157)], 4), 1.2, 1.2, u, 1.2)


def tooi_7(g, c):
    # tussen de kapitelen: een baardmasker met linten en een zware vruchtenslinger
    slinger(g, c-46, 1085, c+46, 1085, 27, 11.6, .6); masker_(g, c, 1088, 23, 3, .5, 0, 'krul', 0)
    for s in (1, -1):
        steel(g, vloei([(c+s*10, 1080), (c+s*15.6, 1084), (c+s*16.4, 1093), (c+s*13, 1101), (c+s*8, 1104)], 4), 1.8, 1, 1.4, 1.4); lint(g, vloei([(c+s*15, 1083), (c+s*25, 1088), (c+s*36, 1084.6), (c+s*46, 1083)], 4), 5, .4, 1.6); bloem(g, c+s*46.4, 1083.6, 7.6, 6, 2, N, 2)
        tros(g, c+s*49, 1090, 1112, 9, .4); lint(g, vloei([(c+s*46, 1086), (c+s*41, 1098), (c+s*44, 1108), (c+s*37, 1115)], 4), 3, .4, 1.4)


def fig_7(g):
    # 7: loggia met gekoppelde ionische halfzuilen, zwikfiguren, beelden in nissen en een balustrade.
    C, r, Y, T, W = (323, 775.6), 107.6, 1209, 46, 118.7; X = (78.5, 1021); A = [C[0]-226.3, C[0]+226.3, C[1]+226.4]; k = dict(links=0, rechts=0); b, t, u = 15.8, 14.3, 4; P, M = 25.4, 17; H0 = 1492
    v = unary_union([box(X[0], 1076, X[1], Y), *[box(c-W, Y-1, c+W, H0) for c in C]]).difference(unary_union([g.vorm(poort(a-r, a+r, Y+.01, Y)) for a in A]+[g.vorm(poort(c-28.5, c+28.5, 1350, 1216)) for c in C]))
    for d in delen(v): g.vlak(d, 0, T)
    [archi(g, a, Y, r, 'r4+1 r.8+.8 r6.8+.2 r.8+.8 r4.2+.2 r.6+.6 k2.6+1.6 r1+.6', Y, X) for a in A]; kap_(g, *X, 1077.3, ORDE, 1, T, **k)
    for a in A: wigsteen(g, (a-8.4, a+8.4), (a-7, a+7), [(9, 1079), (8.4, 1098), (6.4, 1104)], T); masker_(g, a, 1088, 15, 8.4, .4, 0, 'krul', 0)
    for c, beeld in zip(C, (beeld_1, beeld_2)):
        kap_(g, c-W, c+W, 1233, 't3+1.4 r5.6 r.8+.6 k3.6+2.4 r1+.6 r4.6+2.6 r.8+.6 h2.6+1.6 r2+.6', 0, T); kap_(g, c-W, c+W, H0, VOET, 0, T); kap_(g, c-63, c+63, 1121, 't4+2.4', 0, 2, **k); [zwikfiguur(g, c, s) for s in (1, -1)]; tooi_7(g, c); vak_7(g, c); nis_7(g, c, beeld)
        for x in (c-76.8, c+76.8):
            kap_(g, x-17, x+17, 1077.3, ORDE, u+t, 2); g.vlak((x-21.2, 1358, x+21.2, 1364), u+21.2, 14); g.draai(x, 1358, b*1.16, f't4.4+{b*.16:.2f} r1-.6 s2.4+.9 r1-.6 t3.2+1.2', u); g.schacht(x, 1346, 1117, b, t, u)
            g.draai(x, 1117.4, t, 'r9-.4 t1.6+1 r7', u, None, (14, .11)); ion(g, x, 1077.3, 1101, t, u+t*.7, N, max(1, t*1.2-u)); [bol(g, x+t*.98*math.sin(a), 1100.6, 1.5, 2.2, hoog=2.4, uit=u+t*.98*math.cos(a)-.8) for a in (math.radians(-75+15*i) for i in range(11))]
            g.vlak((x-23.5, 1363.8, x+23.5, 1379), P, 2); Q = box(x-18.7, 1402, x+18.7, 1459); g.vlak((x-23.5, 1378.6, x+23.5, H0), P, 2, N, [Q]); inzet(g, Q, P, 'r.5-.5 h2.8-1.6 r.5', P-2.6, N, 2); g.vlak((x-11, 1410, x+11, 1451), P-.6, -P+4); rand_(g, (x-11, 1410, x+11, 1451), 'h2+1.4 r.4', P-2.6, 0)
            kap_(g, x-23.5, x+23.5, 1398, STOEL, P, 4); kap_(g, x-23.5, x+23.5, H0, VOET, P, 4)
        a, e = c-53.4, c+53.4; g.vlak((a, 1363.8, e, 1380), 10, 2); g.vlak((a, 1378.8, e, 1398), M, 2); kap_(g, a, e, 1398, STOEL, M, 2, **k); g.vlak((a, 1462.6, e, H0), M, 2); kap_(g, a, e, H0, VOET, M, 2, **k)
    c = C[0]; g.vlak((c-53.4, 1397, c+53.4, 1463), M, 2); [g.draai(x, 1463, 10, PEER, 10.6) for x in (741.4, 776.4, 811, 897.4, 929, 960.2, 991.6)]
    a, e = C[1]+100.2, X[1]; g.vlak((a, 1378.8, e, 1398), M, 0); kap_(g, a, e, 1398, STOEL, M, 0, **k); g.vlak((a, 1462.6, e, H0), M, 0); kap_(g, a, e, H0, VOET, M, 0, **k); x = X[1]; q = [(9.6+v_, g.H-1463+z_) for z_, v_ in PEER]; g.zet(N, 5, [round(v_, 1) for w_ in halfom(x, 10.6, -1) for v_ in w_], 0, [round(v_, 1) for w_ in [(0, g.H-1463), *q, (0, g.H-1398)] for v_ in w_])
    grond(g, 74, 1023, H0+.4, 52, 64)


@blad('055L', 'Arcaden met een orde ervoor: pilasters en halfzuilen, hun plattegronden en een loggia met zwikfiguren, beelden in nissen en een balustrade', (18, 5), 1559)
def _(b, H): g = Gevel(b, H); [dieper(g, h, lambda: f(g)) for f, h in ((fig_1, 1.5), (fig_2, 1.5), (fig_3, 1.5), (fig_4, 1.5), (fig_5, 1.25), (fig_6, 1.25), (fig_7, 1.2))]
