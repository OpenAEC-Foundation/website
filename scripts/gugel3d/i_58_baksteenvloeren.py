"""Gugel, plaat II.3: baksteenvloeren. Gewone bakstenen op hun kant (rollagen), van boven gezien; 20 en 22 deels platte lagen, tegels en vormstenen.
Open vlakken zijn gele stenen, gearceerde rode en zwarte bijna zwarte. De figuren met één kleur (9, 12 tot en met 17 en 27 tot en met 31) zijn in rode steen gelegd."""
import random
from shapely.geometry import MultiPoint, Point
from shapely.ops import voronoi_diagram
from i_57_tegelvloeren import *

B_58 = '092L'
KLEUR = {'w': GEEL, 'r': BAK, 'z': ZWART}


# ---- Gereedschap: stenen en voegen ----
def vloer(g, vak, S, d=18, voeg=1.1, diep=.55):
    """Leg de stenen (vorm, kleur) op hun kant in de specie; de voegen liggen iets terug en langs de rand van het vak is de vloer recht afgesneden."""
    v = (box(*vak) if not hasattr(vak, 'area') else vak).buffer(-voeg/2, join_style=2); L = []
    for p, m in S:
        for q in delen(p.buffer(-voeg/2, join_style=2, mitre_limit=3).intersection(v)):
            if q.area > .6 and not q.buffer(-.15).is_empty: q = q.simplify(.01); L.append(q); plaatje(g, q, d, -d/2, m)
    s = v.difference(unary_union(L).buffer(.004, join_style=2))
    glad(g, lambda: [plaatje(g, q, d-diep, -diep-(d-diep)/2, MORTEL) for q in delen(s) if q.area > .05 and not q.buffer(-.03).is_empty])


def reeks(s): return [(float(t[1:]), KLEUR[t[0]]) for t in s.split()]


def rij(x0, y0, x1, y1, p, s):
    """Een laag stenen van x0 tot x1 met een voeg op p; s is het patroon dat zich herhaalt, bijvoorbeeld 'w36 z18'."""
    R = reeks(s) if isinstance(s, str) else s; T = sum(l for l, m in R); x = p+math.floor((x0-p)/T)*T; U = []
    while x < x1-.3:
        for l, m in R:
            a, b = max(x, x0), min(x+l, x1); x += l
            if b-a > .1: U.append([a, b, m])
    if len(U) > 1 and U[0][1]-U[0][0] < 2.6: U[1][0] = U[0][0]; U.pop(0)    # een splinter aan het begin of het eind hoort bij de buursteen
    if len(U) > 1 and U[-1][1]-U[-1][0] < 1.6: U[-2][1] = U[-1][1]; U.pop()
    return [(box(a, y0, b, y1), m) for a, b, m in U]


def kant(q): return Polygon([(y, x) for x, y in q.exterior.coords])


def kol(x0, y0, x1, y1, p, s): return [(kant(q), m) for q, m in rij(y0, x0, y1, x1, p, s)]


def lagen(x0, Y, rijen):
    """Lagen met opgegeven voegen: 'w218 r238' is geel tot 218 en rood tot 238."""
    U = []
    for y0, y1, s in zip(Y, Y[1:], rijen):
        a = x0
        for b, m in reeks(s): U.append((box(a, y0, b, y1), m)); a = b
    return U


class Zoom:
    """Randen om de linkerbovenhoek: X en Y zijn de lijnen van de randen, x1 en y1 het einde van het vak."""
    def __init__(s, X, Y, x1, y1): s.X, s.Y, s.x1, s.y1 = X, Y, x1, y1

    def band(s, i, hoek, pt, Rt, pl, Rl=None):
        """hoek: 't' de bovenste rand loopt door, 'l' de linker, 'v' verstek, 'L' één hoeksteen."""
        a, b, c, d = s.X[i], s.X[i+1], s.Y[i], s.Y[i+1]; Rl = Rl or Rt
        T = rij(b if hoek == 'l' else a, c, s.x1, d, pt, Rt); L = kol(a, d if hoek == 't' else c, b, s.y1, pl, Rl)
        if hoek == 'v':
            t, l = Polygon([(a, c), (s.x1, c), (s.x1, d), (b, d)]), Polygon([(a, c), (b, d), (b, s.y1), (a, s.y1)])
            T, L = [[(q.intersection(v), m) for q, m in R] for v, R in ((t, T), (l, L))]
            for R in (T, L):    # een restje in het verstek hoort bij de volgende steen
                if len(R) > 2 and R[0][0].area < .25*(b-a)*(b-a)+20 and R[0][1] == R[1][1]: R[1] = (R[0][0].union(R[1][0]), R[1][1]); R.pop(0)
            return T+L
        if hoek == 'L': return s.een(T, L)
        return T+L

    def een(s, T, L): return [(unary_union([T[0][0], L[0][0]]), T[0][1])]+T[1:]+L[1:]

    def voegen(s, i, T, L):
        """Een rand met opgegeven voegen en een hoeksteen uit één stuk."""
        return s.een([(q.intersection(box(0, 0, s.x1, 2e3)), m) for q, m in lagen(s.X[i], s.Y[i:i+2], [T])], [(kant(q).intersection(box(0, 0, 2e3, s.y1)), m) for q, m in lagen(s.Y[i], s.X[i:i+2], [L])])


def keper(vak, x0, y0, u, n, hoek=0):
    """Keperverband van stenen van n bij 1 (maal u): (vorm, 'h' of 'v', midden) binnen het vak."""
    v = box(*vak) if not hasattr(vak, 'area') else vak; c, s = math.cos(math.radians(hoek)), math.sin(math.radians(hoek)); X0, Y0, X1, Y1 = v.bounds; U = []
    P = lambda a, b: (x0+u*(a*c-b*s), y0+u*(a*s+b*c)); m = int(max(math.dist((x0, y0), q) for q in ((X0, Y0), (X1, Y0), (X0, Y1), (X1, Y1)))/u)+n+2
    for a in range(-m, m):
        for k in range(-m//(2*n)-1, m//(2*n)+2):
            for w, (i, j, e, f) in (('h', (a+2*n*k, a, n, 1)), ('v', (a, a+1-2*n+2*n*k, 1, n))):
                q = Polygon([P(i, j), P(i+e, j), P(i+e, j+f), P(i, j+f)])
                if q.intersects(v): U.append((q, w, P(i+e/2, j+f/2)))
    return U


def ruw(x0, y0, ux, uy, s, m):
    """Stenen op een maatraster, als 'i0,j0,i1,j1 …'."""
    return [(box(x0+a*ux, y0+b*uy, x0+c*ux, y0+d*uy), m) for a, b, c, d in (map(float, t.split(',')) for t in s.split())]


# ---- 1 tot en met 5: vloeren met randen ----
def fig_1(g):
    z = Zoom([97, 108.7, 119.1, 129.6, 140, 150], [147, 158.5, 168.8, 179.2, 189.5], 257.6, 341.2); a = 'w36.2'; S = z.band(0, 't', 130.5, 'z36.2', 181.5)
    S += z.band(1, 'v', 130.7, a, 181.2)+z.band(2, 'v', 148.8, a, 199)+z.band(3, 'v', 130.7, 'r36.2', 181.2)
    h = (341.2-189.5)/15; Y = [189.5+k*h for k in range(16)]; S += rij(140, Y[0], 150, Y[1], 140, a)+kol(140, Y[1], 150, 341.2, 199.6, a)
    for k in range(15): S += rij(150, Y[k], 257.6, Y[k+1], *((149, a) if k % 2 == 0 else (131.3, 'w36.2 r36.2') if k % 4 == 1 else (131.3, 'w36.2 w36.2 z36.2 w36.2')))
    vloer(g, (97, 147, 257.6, 341.2), S)


def fig_2(g):
    X = [289.2, 299.6, 309.8, 319.8, 330, 340, 350, 360.6, 370.8, 381, 391, 401, 411, 421.3, 431.6, 441.7, 452, 462.2, 472.5, 482.6, 512]; Y = [146.8, 158.3, 168.4, 178.7, 189, 199, 209.2, 219.3, 229.3, 239.6, 249.7, 259.7, 270, 280.1, 290.2, 300.7, 310.6, 320.4, 330.6, 340.2, 346.8]
    x1, y1 = 511.8, 346.8; z = Zoom(X, Y, x1, y1); a, r = 'w36.3', 'r36.3'; S = z.band(0, 'v', 313, r, 174.5)+z.band(1, 'v', 331.4, a, 190.8)
    # de rand met de zwarte kruisen, met een draaiende hoek
    S += [(box(X[4]-10.2, Y[2], X[6], Y[3]), ZWART), (box(X[2], Y[2], X[3], Y[5]), GEEL), (box(X[4], Y[4], X[5], Y[5]), ZWART), (box(X[5], Y[3], X[6], Y[5]), GEEL), (box(X[2], Y[5], X[5], Y[6]), ZWART)]
    S += [(Polygon([(X[3], Y[3]), (X[5], Y[3]), (X[5], Y[4]), (X[4], Y[4])]), GEEL), (Polygon([(X[3], Y[3]), (X[4], Y[4]), (X[4], Y[5]), (X[3], Y[5])]), GEEL)]
    p = 'z19.2 w17.9 w17.9 w17.9'
    for i in (2, 4): S += [(box(X[6], Y[i], 376.8, Y[i+1]), GEEL), (box(X[i], Y[6], X[i+1], 235.9), GEEL)]+rij(376.8, Y[i], x1, Y[i+1], 394.2, p)+kol(X[i], 235.9, X[i+1], y1, 253.3, p)
    S += rij(X[6], Y[3], x1, Y[4], 385.6, 'z36.4 w36.4')+kol(X[3], Y[6], X[4], y1, 245, 'z36.4 w36.4')
    S += z.band(5, 'v', 331.4, a, 190.8)+z.band(6, 'l', 350.2, r, 210.5)
    for i, (T, L) in enumerate((('w378.6 w403.6 w440 w476.2 w512', 'w236.6 w263.3 w299.6 w335.8 w372'), ('r386.4 r422.6 r458.6 r494.8 r531', 'r247.3 r283.5 r318.8 r355'), ('w400 w417.6 w447.6 w476.2 w512', 'w257.6 w274 w305.6 w336 w366'),
        ('w409.2 w427.6 w458.6 w494.8 w525', 'w266.8 w283.6 w318 w354'), ('w418.8 w448 w476.6 w512', 'w278.6 w307 w336 w366'), ('w430.6 w458.4 w494.8 w525', 'w288 w318 w354'), ('r440.2 r476.6 r512', 'r299.2 r335.8 r366'),
        ('w451.2 w468.4 w500 w525', 'w308 w325.6 w354'), ('r462.2 r476.8 r512', 'r318 r336 r366'), ('w470.4 w498.6 w525', 'w328 w354'), ('w480.2 w516', 'w337.2 w366'), ('w488.4 w507.6 w525', 'w350')), 7): S += z.voegen(i, T, L)
    S.append((box(X[19], Y[19], x1, y1), GEEL)); vloer(g, (X[0], Y[0], x1, y1), S)


def fig_3(g):
    X, Y = [544.6, 555.2, 565, 575, 585.3, 595.8], [143.6, 154.2, 164.2, 174.4, 184.6, 194.8]; x1, y1 = 721, 336; z = Zoom(X, Y, x1, y1); a, r, h = 'w36.2', 'r36.2', 36.2
    S = z.band(0, 'v', 594.8, r, 159.5)+z.band(1, 'v', 577, a, 178)+z.band(2, 'v', 594.8, 'w36.2 z36.2', 197)+z.band(3, 'v', 594.8, a, 214.2)
    S += [(box(X[4], Y[4], X[5], Y[5]), BAK)]+rij(X[5], Y[4], x1, Y[5], 594.8, r)+kol(X[4], Y[5], X[5], y1, 195.6, r); k = (y1-Y[5])/14
    for i in range(14): S += rij(X[5], Y[5]+i*k, x1, Y[5]+(i+1)*k, *((613, a) if i == 0 else (594.8, a) if i == 1 else (576.6, 'w36.2 r36.2') if i % 2 == 0 else (594.8, 'w36.2 r36.2')))
    vloer(g, (X[0], Y[0], x1, y1), S)


def fig_4(g):
    X, Y = [754.3, 765.4, 800.6, 811.6, 822], [138.4, 148.8, 184.6, 195.4, 205.6]; x1, y1 = 1005, 349.5; r = 'r36.4'; S = []; t = 10.42
    # rode banden met een eigen steen op elke kruising, de hoektegel en de randen van staande stenen met zwarte koppen
    for i in (0, 2):
        for j in (0, 2): S.append((box(X[i], Y[j], X[i+1], Y[j+1]), BAK))
        S += [(box(X[1], Y[i], X[2], Y[i+1]), BAK), (box(X[i], Y[1], X[i+1], Y[2]), BAK)]+rij(X[3], Y[i], x1, Y[i+1], 812.2, 'r36.9')+kol(X[i], Y[3], X[i+1], y1, 198, r)
    cx, cy = 783, (Y[1]+Y[2])/2; o = Polygon([(cx-14.3, cy), (cx, cy-14.3), (cx+14.3, cy), (cx, cy+14.3)]); S.append((o, BAK))
    S += [(box(*q).difference(o), GEEL) for q in ((X[1], Y[1], cx, cy), (cx, Y[1], X[2], cy), (X[1], cy, cx, Y[2]), (cx, cy, X[2], Y[2]))]
    for k in range(19):
        a, b = X[3]+k*t, min(X[3]+(k+1)*t, x1); S += [(box(a, Y[1], b, Y[2]), GEEL)] if k % 5 != 2 else [(box(a, e, b, f), m) for e, f, m in ((Y[1], Y[1]+11.5, GEEL), (Y[1]+11.5, Y[2]-12, ZWART), (Y[2]-12, Y[2], GEEL))]
    for k in range(15):
        a, b = Y[3]+k*t, min(Y[3]+(k+1)*t, y1); S += [(box(X[1], a, X[2], b), GEEL)] if k % 5 != 2 else [(box(e, a, f, b), m) for e, f, m in ((X[1], X[1]+11, GEEL), (X[1]+11, X[2]-11.4, ZWART), (X[2]-11.4, X[2], GEEL))]
    x0, y0 = X[4], Y[4]; h = Polygon([(X[3], Y[3]), (830.4, Y[3]), (830.4, y0), (x0, 214.4), (X[3], 214.4)]); S.append((h, GEEL))
    S += rij(830.4, Y[3], x1, y0, 830.4, 'w36.9')+kol(X[3], 214.4, x0, y1, 216, 'w36.6')
    # het veld: twee kepers van gele stenen met rode en zwarte koppen, gespiegeld om de diagonaal
    u = 10.25; L = 3.5*u; p0 = 66.4-6*u; w = 2**-.5; v = box(x0, y0, x1, y1).difference(h); F = []
    def q_(p, q, P, Q, m): F.append((Polygon([(x0+(a+b)*w, y0+(a-b)*w) for a, b in ((p, q), (P, q), (P, Q), (p, Q))]).intersection(v), m))
    for i in range(0, 15):
        p = p0+i*u; o = max(0, i-5)*u
        if i == 0: q_(p-u, -40, p+u, 40, BAK); continue
        for s in (1, -1):
            a, b = p-L, p; q_(p, s*b, p+u, s*(b+12), ZWART)
            if i == 1: s > 0 and q_(p, -b, p+u, b, GEEL)
            elif i == 2: q_(p, s*u/2, p+u, s*b, GEEL); s > 0 and q_(p, -u/2, p+u, u/2, GEEL)
            elif i == 3: q_(p, 0, p+u, s*b, GEEL)
            elif i == 4: q_(p, s*a, p+u, s*b, GEEL); s > 0 and q_(p, -a, p+u, a, BAK)
            else: q_(p, s*a, p+u, s*b, GEEL); q_(p, s*o, p+u, s*a, BAK)
    for i in range(15, 24): q_(p0+i*u, (i-16)*u, p0+(i+1)*u, (i-14)*u, BAK); q_(p0+i*u, -(i-16)*u, p0+(i+1)*u, -(i-14)*u, BAK)
    for j in range(0, 14):
        for s in (1, -1):
            for f in (0, 11*u):
                a = p0+6*u+j*u+f
                for e, l, m in ((0, 2*u, ZWART), (2*u, L, GEEL), (2*u+L, L, GEEL)): q_(a+e, s*j*u, a+e+l, s*(j+1)*u, m)
    dicht_ = Polygon()
    for q, m in F:                                                   # wat al ligt gaat voor
        q = q.difference(dicht_.buffer(.01)); q.area > .8 and S.extend((e, m) for e in delen(q)); dicht_ = unary_union([dicht_, q])
    vloer(g, (X[0], Y[0], x1, y1), S)


def fig_5(g):
    X, Y = [100.9, 109.8, 119.8, 130, 140.4, 150.4, 161.4, 171.2, 182], [388.4, 398.3, 408.5, 418.6, 428.6, 438.8, 449, 459.2, 469.8]; x1, y1 = 401.6, 597; S = []; o = (X[0], Y[0])
    B = lambda i, j, k, l: box(X[i], Y[j], X[k], Y[l])
    S += [(unary_union([B(0, 0, 2, 1), B(0, 0, 1, 2)]), GEEL), (B(2, 0, 6, 1), GEEL), (B(6, 0, 7, 4), GEEL), (B(0, 2, 1, 6), GEEL), (B(1, 1, 2, 5), BAK), (B(2, 1, 6, 2), BAK), (B(5, 2, 6, 6), BAK), (B(1, 5, 5, 6), BAK), (B(0, 6, 4, 7), GEEL)]
    S += [(Polygon([(X[6], Y[4]), (X[7], Y[4]), (X[7], Y[7]), (X[6], Y[6])]), GEEL), (Polygon([(X[4], Y[6]), (X[6], Y[6]), (X[7], Y[7]), (X[4], Y[7])]), GEEL)]
    a, b, c, d, e = X[2], Y[2], X[5], Y[5], 9.6; S += [(Polygon(q), GEEL) for q in ([(a, b), (c, b), (c-e, b+e), (a+e, b+e)], [(c, b), (c, d), (c-e, d-e), (c-e, b+e)], [(c, d), (a, d), (a+e, d-e), (c-e, d-e)], [(a, d), (a, b), (a+e, b+e), (a+e, d-e)])]+[(box(a+e, b+e, c-e, d-e), BAK)]
    # de meander, boven liggend en links staand
    M = [((0, 0, 4.06, 1), 'w'), ((4.06, 0, 5.03, 4), 'w'), ((0, 1, 4.06, 2), 'r'), ((0, 2, 1, 6), 'r'), ((1, 2, 3, 3), 'w'), ((3, 2, 4.06, 3), 'r'), ((1, 3, 2, 4), 'w'), ((2, 3, 4.06, 4), 'r'), ((1, 4, 5.03, 5), 'w'), ((1, 5, 5.03, 6), 'r')]; t = 50.4/5.03
    for k in range(-1, 5):
        for (i, j, m, n), f in M:
            S.append((box(X[7]+k*50.4+i*t, Y[j], X[7]+k*50.4+m*t, Y[n]).intersection(box(X[7], 0, x1, 2e3)), KLEUR[f])); S.append((box(X[j], Y[7]+k*50.3+i*t, X[n], Y[7]+k*50.3+m*t).intersection(box(0, Y[7], 2e3, y1)), KLEUR[f]))
    S += rij(X[7], Y[6], x1, Y[7], 171.7, 'w40.6')+kol(X[6], Y[7], X[7], y1, 459.4, 'w40.4'); z = Zoom(X, Y, x1, y1); S += z.band(7, 'L', 187.6, 'r40.5', 474.8)
    R = ['r198 w218.3 w243.3 w253 w279 w298 r318.6 r339 w359 w383.6 w394 w410', 'w188.6 r208.6 w248 w288.6 r310 w328.6 r349 w388.6 w410', 'w198.2 r218.3 w238.6 w258.6 w278.6 r298.2 w338.6 r358.6 w378.6 w398.6 w410', 'w208.3 r228.8 w268.6 r288.8 w308.6 w328.4 w348.5 r368.8 w410', 'w218.2 r238.8 w258 r278.8 w318 w358.5 r378.3 w398.3 w410', 'w208.6 w228 r248.4 r268.8 w288.6 w311.6 z323.6 w348 w368.4 r388.2 w410', 'z192.6 w218.3 w238.4 r258 w278 w302.8 z333 w358.5 w378.4 r398.3 w410']
    h = (y1+3.4-Y[8])/13; S += [(q, m) for q, m in lagen(X[8], [Y[8]+k*h for k in range(14)], R+R[-2::-1])]; vloer(g, (X[0], Y[0], x1, y1), S, 20)


# ---- 6 tot en met 11 ----
def fig_6(g):
    u, L = 10.2, 20.38; X, Y = [437+k*u for k in range(5)], [386.6+k*10.17 for k in range(5)]; x1, y1 = 590, 498.4; z = Zoom(X, Y, x1, y1); S = []
    for i, m, p, q in ((0, 'r', 437, 397), (1, 'w', 448, 407.6), (2, 'r', 457.6, 417.4), (3, 'w', 462.4, 422.2)): S += z.band(i, 't', p, f'{m}{L}', q)
    a, h = 51/5, (y1-Y[4])/7; A, B = f'z{a} r{a} w{2*a} r{a}', f'r{a} w{2*a} w{2*a}'
    for k, (p, s) in enumerate(((0, A), (0, B), (2.5, B), (2.5, A), (2.5, B), (0, B), (0, A))): S += rij(X[4], Y[4]+k*h, x1, Y[4]+(k+1)*h, X[4]+p*a, s)
    vloer(g, (X[0], Y[0], x1, y1), S, 10.2, .95)


def fig_7(g):
    L = 20.4; X, Y = [625.2, 635.6, 645.8, 656], [384.8, 395, 405.4, 415.8]; x1, y1 = 737.8, 497; z = Zoom(X, Y, x1, y1); S = []; h = (y1-Y[3])/8
    for i, m in enumerate('rww'): S += z.band(i, 't', X[i], f'{m}{L}', Y[i+1])
    for k in range(8): S += rij(X[3], Y[3]+k*h, x1, Y[3]+(k+1)*h, X[3]+k*L/2, f'r{L} w{L}')
    vloer(g, (X[0], Y[0], x1, y1), S, 10.2, .95)


def fig_8(g):
    X, Y = [772.4, 781.8, 790.8, 799.8], [382.6, 391.8, 400.8, 409.8]; x1, y1 = 882, 500.6; z = Zoom(X, Y, x1, y1); S = []
    for i, m, p, q in ((0, 'w', 800.2, 409.8), (1, 'r', 811, 420.4), (2, 'w', 800.2, 409.8)): S += z.band(i, 't', p, f'{m}20.55', q)
    # het veld: kepers van gele stenen, op elke keer een rode kop
    u = 10.22; x0, y0 = 816, 425; w = u*2**-.5; v = box(X[3], Y[3], x1, y1)
    def q_(p, q, m, a=1, b=1): S.append((Polygon([(x0+(c+d)*w, y0+(c-d)*w) for c, d in ((p-.5, q-.5), (p+a-.5, q-.5), (p+a-.5, q+b-.5), (p-.5, q+b-.5))]).intersection(v), m))
    q_(-2, 0, GEEL, 2); q_(-1, 1, GEEL); q_(-1, -1, GEEL); q_(3, -2, GEEL)
    for k in range(6): q_(k, k, BAK); q_(k, k+1, GEEL, 1, 2); q_(k, -k-3, GEEL, 1, 3); k and q_(k, -k, BAK)
    for j in range(-1, 5): q_(j+5, j, BAK); j >= 0 and q_(j+1, j, GEEL, 2); q_(j+3, j, GEEL, 2)
    for j in range(5, 7): q_(j+1, j, GEEL, 2)
    for i in range(4, 11): i > 4 and q_(i, i-7, GEEL, 1, 2); q_(i, i-9 if i > 4 else -3, GEEL, 1, 2); i > 5 and q_(i, i-10, BAK); i > 5 and q_(i, i-11, GEEL)
    vloer(g, (X[0], Y[0], x1, y1), S, 10.2, .95)


def fig_9(g):
    x0, y0, u, h = 910.3, 380.6, 10.42, 10.37; S = []
    for r in range(3):
        for i in range(9):
            f = (i+2*(r % 2)) % 4
            if f == 0: S.append((i, 3*r, i+1, 3*r+3))
            elif f == 1 or i == 0: S += [(i, 3*r+k, min(9, i+3 if f == 1 else i+(4-f)), 3*r+k+1) for k in range(3)]
    vloer(g, (x0, y0, x0+9*u, y0+9*h), [(box(x0+a*u, y0+b*h, x0+c*u, y0+d*h), BAK) for a, b, c, d in S], 15.6)


def fig_10(g):
    u, h, L = 10.17, 10.05, 20.34; X, Y = [447.8]+[458+k*u for k in range(13)], [518.8]+[529+k*h for k in range(11)]; x1, y1 = 579, 629.2; S = []
    S += rij(X[1], Y[0], x1, Y[1], X[1], f'w{L}')+kol(X[0], Y[0], X[1], y1, 539.4, f'w{2*h}'); S.append((box(X[1], Y[1], X[3], Y[3]), GEEL))
    S += [(box(X[k], Y[1], min(X[k+1], x1), Y[3]), BAK if k % 2 else GEEL) for k in range(3, 13)]+[(box(X[1], Y[k], X[3], min(Y[k+1], y1)), BAK if k % 2 else GEEL) for k in range(3, 11)]
    for i in range(3, 11): m = 'wr'[(i-3) % 2]; S += rij(X[i], Y[i], x1, Y[i+1], X[i], f'{m}{L}')+kol(X[i], Y[i+1], X[i+1], y1, Y[i+1], f'{m}{2*h}')
    vloer(g, (X[0], Y[0], x1, y1), S, 10.2, .95)


def fig_11(g):
    x0, y0, x1, y1, u, h = 635.4, 517.6, 727, 628, 10.17, 10.1; y = 528-2*h; S = []
    for r in range(6):
        for c in range(5):
            a, b = x0+2*c*u, y+2*r*h; S += [(box(a, b, a+u, b+2*h), BAK), (box(a+u, b, a+2*u, b+2*h), GEEL)] if (r+c) % 2 == 0 else [(box(a, b, a+2*u, b+h), GEEL), (box(a, b+h, a+2*u, b+2*h), BAK)]
    vloer(g, (x0, y0, x1, y1), S, 10.2, .95)


# ---- 12 tot en met 19 ----
def fig_12(g):
    X, Y = [760, 769.9, 779, 788, 797.6, 806.9, 815.2, 823.4, 832.4, 841.9, 851.3, 861], [525, 535.3, 545.4, 555.8, 565.9, 576.2, 586, 596.2, 606, 616.1, 625.6]
    S = [(box(*q), BAK) for q in ((X[0], Y[0], 781.9, Y[1]), (781.9, Y[0], 809.2, Y[1]), (809.2, Y[0], 837, Y[1]), (837, Y[0], X[11], Y[1]), (X[1], Y[1], 791.2, Y[2]), (791.2, Y[1], 827.4, Y[2]), (827.4, Y[1], X[10], Y[2]), (X[10], Y[1], X[11], Y[2]), (X[2], Y[2], 801.3, Y[3]), (801.3, Y[2], 821, Y[3]), (821, Y[2], X[9], Y[3]), (X[3], Y[3], 808.8, Y[4]), (808.8, Y[3], X[8], Y[4]), (808.8, Y[9], 808.8, Y[9]))]
    S += ruwe(X, Y, '0,1,1,5 1,2,2,6 2,3,3,7 3,4,4,8 4,5,5,9 5,6,6,10 6,5,7,9 7,4,8,8 8,3,9,7 9,2,10,6 10,2,11,5 4,4,7,5 5,5,6,6 0,5,1,6 0,6,2,7 0,7,3,8 0,8,4,9 0,9,1,10 1,9,5,10 10,5,11,6 9,6,11,7 8,7,11,8 7,8,11,9 6,9,10,10 10,9,11,10')
    vloer(g, (X[0], Y[0], X[11], Y[10]), S, 18)


def ruwe(X, Y, s, m=BAK): return [(box(X[a], Y[b], X[c], Y[d]), m) for a, b, c, d in (map(int, t.split(',')) for t in s.split())]


def fig_13(g): v = (901, 523.6, 1003, 624.2); vloer(g, v, [(q, BAK) for q, k, c in keper(v, 901-10.2, 523.6, 10.13, 3)], 15.2)


def fig_14(g): v = (126.4, 674.8, 218.8, 762.8); vloer(g, v, [(q, BAK) for q, k, c in keper(v, 161.38, 712.23, 10.15, 4, 45)], 20.6)


def fig_15(g): v = (272.6, 674.8, 360.8, 762.4); vloer(g, v, [(q, BAK) for q, k, c in keper(v, 310.25, 700.49, 10.18, 3, -45)], 15.4)


def fig_16(g):
    x0, y0, x1, y1 = 418.6, 672.8, 532, 763.2; a, b = 419.8, 530.8; S = []; u = 9.05; T = [446.7, 485.1, 523.5]
    P = [(a, 674.2), (b, 674.2), (b, 735.4-7.1), (T[2], 735.4), (T[2]-19.2, 716.4), (T[1], 735.4), (T[1]-19.2, 716.4), (T[0], 735.4), (T[0]-19.2, 716.4), (a, 724.4)]; v = Polygon(P)
    S += [(q.intersection(v), BAK) for q, k, c in keper(v, 472.28, 735.6, u, 3, 45)]
    o = box(a, 700, b, 735.4).difference(v)
    for e, f in ((716, 726.4), (726.4, 735.4)): S += [(q.intersection(box(c-(19.2 if s < 0 else 0) if f > 730 else c-19.2, 0, c+(19.2 if s > 0 else 0) if f > 730 else c+19.2, 2e3)), BAK) for q in delen(o.intersection(box(a, e, b, f))) for c in (427.9, 466.2, 504.6, 543) for s in ((1, -1) if f > 730 else (1,))]
    for k, (e, f, p) in enumerate(((735.4, 744.2, 447), (744.2, 753.1, 433.3), (753.1, 761.6, 447))): S += [(q, BAK) for q, m in rij(a, e, b, f, p, 'r28.2')]
    vloer(g, (x0, y0, x1, y1), [(q, m) for q, m in S if q.area > 1], 14)


def fig_17(g):
    x0, y0, x1, y1, u, h = 587, 672, 682.6, 771.2, 10.25, 10; S = []; y = y0-h
    for r in range(4):
        for k in range(-1, 3):
            a = x0+k*5*u+(0 if r % 2 == 0 else 2.45*u); b = y+3*r*h; S += [(a, b, a+u, b+3*h), (a+u, b, a+2*u, b+3*h)]+[(a+2*u, b+j*h, a+5*u, b+(j+1)*h) for j in range(3)]
    vloer(g, (x0, y0, x1, y1), [(box(*q), BAK) for q in S], 15.4)


def fig_18(g):
    x0, y0, x1, y1, u, h = 742, 671.4, 833.2, 761.2, 10.2, 9.98; S = []
    for r in range(3):
        for c in range(3):
            a, b = x0+(-.05+c*2.98)*u, y0+3*r*h; a, e = [(x0, 771.3), (771.3, 803), (803, x1)][c]
            for k, m in enumerate((GEEL, ZWART, GEEL) if (r+c) % 2 == 0 and c != 1 else (BAK, ZWART, BAK)):
                f = (e-a)/3; S.append((box(a+k*f, b, a+(k+1)*f, b+3*h), m) if (r+c) % 2 == 0 else (box(a, b+k*h, e, b+(k+1)*h), m))
    vloer(g, (x0, y0, x1, y1), S, 15.3)


def mand(vak, x0, y0, u, h, nx, ny, V, H, Q):
    """Matwerk: stenen van drie bij een rond een vierkante kop; V, H en Q geven de kleur van staand, liggend en kop."""
    S = []; B = lambda i, j, m, n, k: S.append((box(x0+i*u, y0+j*h, x0+m*u, y0+n*h), k)); v = box(*vak)
    for i in range(-3, nx+3):
        for j in range(-3, ny+3):
            if i % 2 and j % 2: B(i-1, j, i+2, j+1, H) if (i+j) % 4 == 0 else B(i, j-1, i+1, j+2, V)
            elif not i % 2 and not j % 2: B(i, j, i+1, j+1, Q(i))
    return [(q, m) for q, m in S if q.intersection(v).area > 1]


def fig_19(g): v = (887.4, 669.6, 979.8, 760.2); vloer(g, v, mand(v, v[0], v[1], 10.27, 10.07, 9, 9, BAK, GEEL, lambda i: ZWART), 15.2)


# ---- 20 tot en met 26: met platte lagen, tegels en vormstenen ----
def ruittegel(x0, y0, x1, y1, r, wit, S):
    """Vier hoekstukken rond een ruit; S zijn de ruiten van buiten naar binnen (halve diagonaal, kleur)."""
    x, y = (x0+x1)/2, (y0+y1)/2; R = [ruit_(x, y, a, a) for a, m in S]+[Polygon()]
    return [(box(*q).difference(R[0]), wit) for q in ((x0, y0, x, y), (x, y0, x1, y), (x0, y, x, y1), (x, y, x1, y1))]+[(R[k].difference(R[k+1]), S[k][1]) for k in range(len(S))]


def fig_20(g):
    x1, y1 = 349.8, 1013.6; S = Zoom([102.6, 113], [824.2, 834], x1, y1).band(0, 'L', 154.6, 'r36.1', 842); S += Zoom([113, 117.6], [834, 838.4], x1, y1).band(0, 'v', 173, 'z36.1', 860)
    S += [(box(119, 840, 136.2, 857.6), BAK)]+rij(138, 840, x1, 857.6, 138.6, 'w34.4 r11.9')+kol(119, 859.6, 136.2, y1, 859.4, 'w33.9 r12.4')
    S += Zoom([138, 142.4], [859.6, 863.4], x1, y1).band(0, 'v', 195, 'z36', 880)+Zoom([142.4, 150], [863.4, 871.4], x1, y1).band(0, 'v', 177.4, 'w35.8', 898)
    X, Y = [150, 161.5, 196.6, 208, 243, 254, 289.4, 300, 335, x1], [871.4, 883, 917, 928.6, 963, 974.4, 1008, y1]
    for i in range(9):
        for j in range(7):
            q = (X[i], Y[j], X[i+1], Y[j+1]); licht = i >= 5 and j >= 4
            if i % 2 == 0 or j % 2 == 0: S.append((box(*q), GEEL if licht or (i == 4 and j == 6) else ZWART if i % 2 == j % 2 else BAK))
            elif i == 7 and j == 5: c = box(*q); a, b = box(306.6, 980.4, 326.8, 1000.8), box(309.6, 983.4, 323.8, 997.8); S += [(c.difference(a), ZWART), (a.difference(b), GEEL), (b, BAK)]
            else: S += ruittegel(*q, 14, GEEL, [(14, ZWART), (8.8, GEEL), (4.6, ZWART)] if i == 7 else [(14, BAK)])
    vloer(g, (102.6, 824.2, x1, y1), S, 10, .95)


def fig_21(g):
    a, b, c, d = 407.6, 417.4, 437.4, 447.6; e, f, h, k = 823.9, 833.4, 853.6, 862.4; x1, y1 = 547.6, 962; mx, my = (a+d)/2, (e+k)/2; S = []
    for P in ([(a, e), (mx, e), (mx, f), (b, f)], [(mx, e), (d, e), (c, f), (mx, f)], [(a, k), (b, h), (mx, h), (mx, k)], [(mx, h), (c, h), (d, k), (mx, k)], [(a, e), (b, f), (b, my), (a, my)], [(a, my), (b, my), (b, h), (a, k)], [(d, e), (d, my), (c, my), (c, f)], [(c, my), (d, my), (d, k), (c, h)]): S.append((Polygon(P), GEEL))
    S += kol(b, f, c, h, f, 'r10.1'); L = 'w20.2'
    for p, q in ((e, f), (h, k)): S += rij(d, p, x1, q, 442.2, L)
    for p, q in ((a, b), (c, d)): S += kol(p, k, q, y1, 857.7, 'w20.1')
    S += rij(d, f, x1, h, d, 'r10.1')+kol(b, k, c, y1, k, 'r10'); t = (y1-k)/5
    for i in range(5):
        y = k+i*t
        for m in range(-1, 4):
            x = (d if i % 2 == 0 else 461.4)+m*30.2; V = ((x, y, x+10.1, y+t, BAK), (x+10.1, y, x+30.2, y+t/2, GEEL), (x+10.1, y+t/2, x+30.2, y+t, GEEL)); S += [(box(max(q[0], d), *q[1:4]), q[4]) for q in V if q[2] > d+1]
    vloer(g, (a, e, x1, y1), S, 10.1, .95)


def keitjes(vak, n, zaad):
    """Een vak met onregelmatige keitjes."""
    x0, y0, x1, y1 = vak; r = random.Random(zaad); v = box(*vak); P = [(r.uniform(x0, x1), r.uniform(y0, y1)) for k in range(n)]
    for k in range(6): C = [q.intersection(v) for q in voronoi_diagram(MultiPoint(P), v).geoms]; P = [((3*c.centroid.x+p[0])/4, (3*c.centroid.y+p[1])/4) for c in C for p in [min(P, key=lambda p: c.centroid.distance(Point(p)))]]
    return [q.buffer(-.75, join_style=2).buffer(.35, 3) for q in C if q.area > 3]


def fig_22(g):
    X, Y = [604.8, 615.4, 634.8, 645, 665, 675.2, 695, 705.4, 725.8, 736.2, 746.8], [822, 832.6, 852.2, 862.2, 882, 892, 911.6, 921.6, 941.2, 951.4, 961]; x1, y1 = X[-1], Y[-1]; S = []; K = []
    S += rij(X[1], Y[0], x1, Y[1], 614.6, 'r20.3')+kol(X[0], Y[0], X[1], y1, 832.4, 'r19.9')
    a, b, c, d = X[1], X[2], Y[1], Y[2]; e, f = 625, 842.4; S += [(Polygon(P), GEEL) for P in ([(a, c), (e, c), (e, f), (a, f)], [(e, c), (b, c), (b, d), (e, f)], [(a, f), (e, f), (b, d), (a, d)])]
    S += rij(b, c, x1, d, b, 'w10.2')+kol(a, d, b, y1, d, 'w9.9')
    for i in range(2, 10):
        for j in range(2, 10):
            q = (X[i], Y[j], X[i+1], Y[j+1])
            if i % 2 == 0 or j % 2 == 0: S.append((box(*q), BAK if i % 2 == j % 2 else GEEL))
            elif j < 6: S.append((box(*q), WI))
            else: K.append(q)
    v = box(X[0], Y[0], x1, y1); d = 10; k_ = [box(*q).buffer(-.5, join_style=2) for q in K]; vloer(g, v.difference(unary_union([q.buffer(.48, join_style=2) for q in k_])), S, d, .95)
    for n, (q, k) in enumerate(zip(K, k_)):
        T = [t.simplify(.05) for t in keitjes(q, 17 if q[3]-q[1] > 15 and q[2]-q[0] > 15 else 9 if max(q[3]-q[1], q[2]-q[0]) > 15 else 5, n)]; L = [t.intersection(k) for t in T]
        for t in L:
            for e in delen(t):
                if e.area > .5: plaatje(g, e, 5, -2.5, WI)
        glad(g, lambda: [plaatje(g, e, 9, -5.2, MORTEL) for e in delen(k)])


def fig_23(g): u, h = 10.1, 9.92; v = (805.6, 831.8, 936.9, 960.7); vloer(g, v, mand(v, v[0]-u, v[1]-h, u, h, 15, 15, GEEL, GEEL, lambda i: ZWART if i < 8 else GEEL), 14.8)


def fig_24(g):
    v = (406.8, 976.6, 547.8, 1038.8); S = []
    for q, k, (x, y) in keper(v, 440.22, 984.4, 7.39, 2, 45):
        if k == 'h': m = GEEL if x > 480 or round((y-992.6)/10.45) % 2 == 0 else BAK
        elif x > 480: m = BAK if x < 505 or x > 528 else ZWART
        else: r = round((y-987.4)/10.45); m = GEEL if r % 2 == 0 else ZWART if r > 2 else BAK
        S.append((q, m))
    vloer(g, v, S, 7.4, .85)


def fig_25(g):
    v = (605, 976.4, 747, 1038.8); w, D = 7.62, 22.86; c = 2**-.5; S = []; x0, y0 = 645, 1010.4
    P = lambda a, b: (x0+(a-b)*c, y0+(a+b)*c)
    def R(a, b, m, n, k): q = Polygon([P(a-m, b-n), P(a+m, b-n), P(a+m, b+n), P(a-m, b+n)]); q.intersection(box(*v)).area > .5 and S.append((q, k))
    for i in range(-8, 9):
        for j in range(-8, 9):
            a, b = i*D, j*D; x, y = P(a, b)
            for s in (-1, 1): R(a, b+s*w/2, 2*w, w/2, GEEL) if (i+j) % 2 == 0 else R(a+s*w/2, b, w/2, 2*w, GEEL if x < 677 else BAK)
            R(a+D/2, b+D/2, w/2, w/2, ZWART)
    vloer(g, v, S, 15, .9)


def fig_26(g):
    x0, x1 = 805.6, 1013.4; Y = [975.8, 991.6, 1007.4, 1023.2, 1039]; S = []
    for k in range(4):
        L = 'z815 r845 z854.8 r884 z894 r908.6' if k % 2 == 0 else 'w825.6 z835 w865 z873.6 w904 z908.6'; y0, y1 = Y[k:k+2]
        for q, m in lagen(x0, [y0, y1], [L]): S += [(q, m)] if m == ZWART else [(q.intersection(box(0, y0, 2e3, (y0+y1)/2)), m), (q.intersection(box(0, (y0+y1)/2, 2e3, y1)), m)]
        S += lagen(908.6, [y0, y1], ['w923.6 r933.2 w963.2 r973 w1003.2 r1013.4' if k % 2 == 0 else 'r913 w943 r953 w983.2 r993 w1013.4'])
    vloer(g, (x0, Y[0], x1, Y[-1]), S, 15, .95)


# ---- 27 tot en met 35: matten en patronen ----
def fig_27(g):
    x0, y0, c, h = 103.4, 1068.4, 40.3, 40.35; S = []
    for i in range(5):
        for j in range(5):
            a, b = x0+i*c, y0+j*h; S += [box(a, b+k*h/4, a+c, b+(k+1)*h/4) if (i+j) % 2 == 0 else box(a+k*c/4, b, a+(k+1)*c/4, b+h) for k in range(4)]
    vloer(g, (x0, y0, x0+5*c, y0+5*h), [(q, BAK) for q in S], 20)


def fig_28(g): v = (347.7, 1067.8, 529.6, 1248.4); vloer(g, v, [(q, BAK) for q, k, c in keper(v, 347.6, 1067.6, 10.04, 4)], 20)


ZAAL_29 = """0,0,1,1 1,0,2,2 2,0,3,3 3,0,4,4 4,0,7,1 7,0,11,1 11,0,15,1 15,0,16,4 16,0,17,3 17,0,18,2 18,0,19,1 0,1,1,2 4,1,5,5 5,1,8,2 8,1,10,2 10,1,14,2 14,1,15,5 18,1,19,2 0,2,2,3 5,2,6,6 6,2,9,3 9,2,13,3 13,2,14,6 17,2,19,3 0,3,3,4 6,3,7,7
7,3,10,4 10,3,12,4 12,3,13,7 16,3,19,4 0,4,4,5 7,4,8,8 8,4,11,5 11,4,12,8 15,4,19,5 0,5,1,6 1,5,5,6 8,5,9,9 9,5,10,6 10,5,11,9 14,5,18,6 18,5,19,6 0,6,2,7 2,6,6,7 9,6,10,9 13,6,17,7 17,6,19,7 0,7,3,8 3,7,7,8 12,7,16,8 16,7,19,8 0,8,4,9 4,8,8,9
11,8,15,9 15,8,19,9 0,9,5,10 5,9,9,10 10,9,14,10 14,9,19,10 0,10,4,11 4,10,8,11 8,10,9,14 9,9,10,13 10,10,11,14 11,10,15,11 15,10,19,11 0,11,3,12 3,11,7,12 7,11,8,15 11,11,12,15 12,11,16,12 16,11,19,12 0,12,2,13 2,12,6,13 6,12,7,16 12,12,13,16
13,12,17,13 17,12,19,13 0,13,1,14 1,13,5,14 5,13,6,17 9,13,10,14 13,13,14,17 14,13,18,14 18,13,19,14 0,14,4,15 4,14,5,18 8,14,11,15 14,14,15,18 15,14,19,15 0,15,3,16 3,15,4,19 7,15,9,16 9,15,12,16 15,15,16,19 16,15,19,16 0,16,2,17 2,16,3,19
6,16,10,17 10,16,13,17 16,16,17,19 17,16,19,17 0,17,1,18 1,17,2,19 5,17,9,18 9,17,11,18 11,17,14,18 17,17,18,19 18,17,19,18 0,18,1,19 4,18,8,19 8,18,12,19 12,18,15,19 18,18,19,19"""


def fig_29(g): v = (573, 1068, 765.5, 1259); vloer(g, v, ruw(573, 1068, 10.13, 10.05, ZAAL_29, BAK), 20)


ZAAL_30 = """0,0,4,1 4,0,8,1 8,0,11,1 11,0,15,1 15,0,19,1 0,1,1,3 1,1,5,2 5,1,9,2 9,1,10,5 10,1,14,2 14,1,18,2 18,1,19,3 1,2,2,6 2,2,6,3 6,2,9,3 10,2,13,3 13,2,17,3 17,2,18,6 0,3,1,7 2,3,3,7 3,3,7,4 7,3,9,4 10,3,12,4 12,3,16,4 16,3,17,7 18,3,19,7
3,4,4,8 4,4,8,5 8,4,9,5 10,4,11,5 11,4,15,5 15,4,16,8 4,5,5,9 14,5,15,9 1,6,2,9 17,6,18,9 0,7,1,11 2,7,3,9 16,7,17,9 18,7,19,11 3,8,4,9 15,8,16,9 1,9,5,10 14,9,18,10 1,10,2,13 2,10,3,12 3,10,4,11 4,10,5,14 14,10,15,14 15,10,16,11
16,10,17,12 17,10,18,13 0,11,1,15 3,11,4,15 15,11,16,15 18,11,19,15 2,12,3,16 16,12,17,16 1,13,2,17 17,13,18,17 4,14,8,15 8,14,9,15 9,14,10,18 10,14,11,15 11,14,15,15 0,15,1,18 3,15,7,16 7,15,9,16 10,15,12,16 12,15,16,16 18,15,19,18
2,16,6,17 6,16,9,17 10,16,13,17 13,16,17,17 1,17,5,18 5,17,9,18 10,17,14,18 14,17,18,18 0,18,4,19 4,18,8,19 8,18,11,19 11,18,15,19 15,18,19,19"""


def fig_30(g):
    x0, y0, a, b = 804.5, 1068, 10.27, 10.05; S = ruw(x0, y0, a, b, ZAAL_30, BAK); cx, cy, u = x0+9.5*a, y0+9.5*b, 10.3; c = 2**-.5; v = box(x0+5*a, y0+5*b, x0+14*a, y0+14*b)
    P = lambda p, q: (cx+u*c*(p-3.5+q-3.5), cy+u*c*(p-3.5-q+3.5)); R = Polygon([P(0, 0), P(7, 0), P(7, 7), P(0, 7)]); r = v.difference(R)
    # de hoeken naast het schuine vierkant
    for q, m in ruw(x0, y0, a, b, '5,5,9,6 5,6,6,9 6,6,8,7 6,7,7,8 10,5,14,6 13,6,14,9 11,6,13,7 12,7,13,8 5,13,9,14 5,10,6,13 6,12,8,13 6,11,7,12 10,13,14,14 13,10,14,13 11,12,13,13 12,11,13,12', BAK): S.append((q.intersection(r), m))
    # het schuine vierkant: vier matten om een wiel
    for p in ([(0, 3), (3, 3), (3, 4), (0, 4)], [(3, 3.5), (4, 3.5), (4, 7), (3, 7)], [(4, 3), (7, 3), (7, 4), (4, 4)], [(3, 0), (4, 0), (4, 3.5), (3, 3.5)], [(0, 4), (1, 4), (1, 6), (0, 7)], [(0, 7), (1, 6), (3, 6), (3, 7)], [(1, 5), (3, 5), (3, 6), (1, 6)], [(1, 4), (3, 4), (3, 5), (1, 5)],
              [(0, 0), (1, 1), (1, 3), (0, 3)], [(0, 0), (3, 0), (3, 1), (1, 1)], [(1, 1), (2, 1), (2, 3), (1, 3)], [(2, 1), (3, 1), (3, 3), (2, 3)], [(4, 6), (6, 6), (7, 7), (4, 7)], [(6, 4), (7, 4), (7, 7), (6, 6)], [(4, 4), (5, 4), (5, 6), (4, 6)], [(5, 4), (6, 4), (6, 6), (5, 6)],
              [(4, 0), (7, 0), (6, 1), (4, 1)], [(7, 0), (7, 3), (6, 3), (6, 1)], [(4, 1), (6, 1), (6, 2), (4, 2)], [(4, 2), (6, 2), (6, 3), (4, 3)]): S.append((Polygon([P(*q) for q in p]).intersection(v), BAK))
    vloer(g, (x0, y0, x0+19*a, y0+19*b), [(q, m) for q, m in S if q.area > 1], 20)


def fig_31(g):
    x0, y0, a, b = 119.7, 1324, 28.35, 28.5; v = (102.8, 1295.5, 304.2, 1467); S = []
    for i in range(-1, 5):
        for j in range(-1, 4):
            x, y = x0+2*i*a, y0+2*j*b
            for k in range(4): p, q = -1+k/2, -.5+k/2; S.append((Polygon([(x+a*(s+t)/2, y+b*(s-t)/2) for s, t in ((p, -1), (q, -1), (q, 1), (p, 1))]), BAK))
            r = ruit_(x+a, y+b, a, b); S += [(r.intersection(box(x, y+k*b/3, x+2*a, y+(k+1)*b/3)), BAK) for k in range(6)]
    vloer(g, v, [(q, m) for q, m in S if q.intersection(box(*v)).area > 2], 20)


def vullen(cel, m, L=4, eerst=((1, 0), (0, 1))):
    """Leg de overgebleven hokjes vol met zo lang mogelijke stenen van ten hoogste L hokjes."""
    over, U = set(cel), []
    while over:
        beste = (0,)
        for i, j in sorted(over):
            for di, dj in eerst:
                if (i-di, j-dj) in over and (i-di*L, j-dj*L) not in over: continue
                n = 1
                while n < L and (i+n*di, j+n*dj) in over: n += 1
                if n > beste[0]: beste = (n, i, j, di, dj)
        n, i, j, di, dj = beste; over -= {(i+k*di, j+k*dj) for k in range(n)}; U.append((i, j, i+(n-1)*di+1, j+(n-1)*dj+1))
    return U


def fig_32(g):
    x0, y0, u, h = 348.2, 1296, 10.04, 10.05
    W = [(k, 0, min(k+4, 18), 1) for k in (0, 4, 8, 12, 16)]+[(0, k, 1, min(k+4, 17)) for k in (1, 5, 9, 13)]+[(i, 1, i+1, 3) for i in range(3, 18)]+[(i, j, i+1, j+1) for i in (1, 2) for j in (1, 2)]+[(1, j, 3, j+1) for j in range(3, 17)]
    W += [tuple(map(int, t.split(','))) for t in '3,3,4,7 4,3,7,4 7,3,8,7 8,3,12,4 12,3,13,7 13,3,17,4 17,3,18,7 6,6,7,7 8,6,12,7 13,6,17,7 3,7,7,8 3,8,4,12 6,8,7,12 3,12,7,13 3,13,4,17 6,13,7,17 8,8,13,9 8,9,9,13 9,9,13,10 14,8,15,11 16,8,18,9 16,9,17,13 11,11,15,12 10,11,11,15 13,13,17,14 12,13,13,17 8,14,10,15 8,15,11,16 14,15,15,17 15,15,18,16'.split()]
    Z = '4,4,5,7 5,4,7,5 5,5,7,6 5,6,6,7 8,4,12,5 8,5,12,6 13,4,17,5 13,5,17,6 4,8,5,12 5,8,6,12 4,13,5,17 5,13,6,17 7,7,11,8 11,7,15,8 15,7,18,8 7,8,8,12 7,12,8,16'; Z = [tuple(map(int, t.split(','))) for t in Z.split()]
    vol = {(i, j) for a, b, c, d in W+Z for i in range(a, c) for j in range(b, d)}; Z += vullen({(i, j) for i in range(18) for j in range(17)}-vol, ZWART)
    vloer(g, (x0, y0, x0+18*u, y0+17*h), [(box(x0+a*u, y0+b*h, x0+c*u, y0+d*h), m) for L, m in ((W, GEEL), (Z, ZWART)) for a, b, c, d in L], 20)


def weefsel(x0, Y, u, rijen, L=4):
    """Halfsteensverband waarin de kleur per hokje is gegeven, zoals 'w6 z1 w6'."""
    S = []
    for r, (y0, y1, s) in enumerate(zip(Y, Y[1:], rijen)):
        c = 0
        for l, m in reeks(s):
            V = [c]+[k for k in range(int(c)+1, int(c+l)) if (k+2*(r % 2)) % L == 0]+[c+l]; S += [(box(x0+a*u, y0, x0+b*u, y1), m) for a, b in zip(V, V[1:])]; c += l
    return S


def fig_33(g):
    x0, x1, y0, y1 = 573.2, 675.6, 1296, 1467.6; a, b = 580.8, 667.8; u = (b-a)/13; h = 6.84; t = 1303; Y = [t+k*h for k in range(24)]; A, B, C, D, E, F, G_ = 'w1 z1 w9 z1 w1', 'z2 w9 z2', 'w13', 'w6 z1 w6', 'w5 z3 w5', 'w4 z2 w1 z2 w4', 'w3 z2 w3 z2 w3'
    S = weefsel(a, Y, u, [A, B, C, D, E, D, C, C, D, E, F, G_, F, E, D, C, C, D, E, D, C, B, A])+rij(x0, y0, x1, t, 587, 'z27')+rij(x0, Y[-1], x1, y1, 600.5, 'z27')+kol(x0, t, a, Y[-1], 1316, 'z27.4')+kol(b, t, x1, Y[-1], 1329.6, 'z27.4'); vloer(g, (x0, y0, x1, y1), S, 13.4, .8)


def fig_34(g):
    x0, u, h = 733.4, 6.93, 6.875; A, B, C, D, E, F = 'w1 z2 w5 z1 w5 z2 w1', 'z4 w9 z4', 'w6 z5 w6', 'w7 z3 w7', 'w5 z3 w1 z3 w5', 'w3 z4 w3 z4 w3'
    R = [C, A, B, A, C, D, E, F, E, D]; S = weefsel(x0, [1297.4+k*h for k in range(26)], u, [R[k % 10] for k in range(25)]); vloer(g, (x0, 1297.4, x0+17*u, 1297.4+25*h), S, 13.8, .8)


STAAF_35 = """-9,7,-8,8 -6,3,-4,4 -10,6,-7,7 -6,-4,-3,-3 -7,-3,-3,-2 -11,5,-6,6 -12,4,-6,5 -13,3,-7,4 -8,-2,-2,-1 -9,-1,-1,0 -11,1,-2,2 -10,0,-1,1 -12,2,-2,3 -7,7,-6,10 0,1,1,2 -1,1,0,2 3,3,4,6 -4,4,-3,6 -8,7,-7,9 -5,6,-4,12 -1,2,0,10
0,2,1,9 -4,7,-3,13 -3,3,-2,12 1,2,2,8 2,3,3,7 -6,6,-5,11 -2,2,-1,11 -4,-6,-3,-4 1,-11,2,-2 -1,-9,0,-1 3,-6,4,-4 0,-10,1,-1 -3,-7,-2,-2 4,-12,5,-7 6,-10,7,-7 5,-11,6,-7 -5,-5,-4,-4 -2,-8,-1,-2 7,-9,8,-7 2,-12,3,-2 3,-13,4,-7 4,-7,6,-6
4,4,5,5 8,-8,9,-7 4,-4,6,-3 4,3,6,4 7,-7,10,-6 2,2,7,3 6,-6,11,-5 2,1,8,2 6,-5,12,-4 7,-4,13,-3 1,0,9,1 1,-1,10,0 2,-2,11,-1 3,-3,12,-2"""


def fig_35(g):
    cx, cy, u = 961.6, 1384.8, 6.76; v = (909.4, 1298.6, 1014, 1471.4); c = 2**-.5; P = lambda p, q: (cx+u*c*(p+q), cy+u*c*(p-q)); S = []; W = [tuple(map(int, t.split(','))) for t in STAAF_35.split()]; vol = set(); b = box(*v)
    B = lambda p, q, r, s, m: S.append((Polygon([P(p, q), P(r, q), P(r, s), P(p, s)]), m))
    for p, q, r, s in W:
        vol |= {(i, j) for i in range(p, r) for j in range(q, s)}
        if r-p >= s-q: V = [p]+[k for k in range(p+1, r) if (k+2*(q % 2)) % 4 == 0]+[r]; [B(e, q, f, s, GEEL) for e, f in zip(V, V[1:])]
        else: V = [q]+[k for k in range(q+1, s) if (k+2*(p % 2)) % 4 == 0]+[s]; [B(p, e, r, f, GEEL) for e, f in zip(V, V[1:])]
    Z = {(1, 0): set(), (0, 1): set()}
    for i in range(-22, 23):
        for j in range(-22, 23):
            x, y = P(i+.5, j+.5)
            if (i, j) not in vol and Polygon([P(i, j), P(i+1, j), P(i+1, j+1), P(i, j+1)]).intersection(b).area > .3: Z[(1, 0) if (x < cx) == (y < cy) else (0, 1)].add((i, j))
    for d, C in Z.items():
        for p, q, r, s in vullen(C, ZWART, 4, (d,)): B(p, q, r, s, ZWART)
    vloer(g, v, S, 13.6, .8)


@blad(B_58, 'Baksteenvloeren', (12, 58), 1576, 1)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9, fig_10, fig_11, fig_12, fig_13, fig_14, fig_15, fig_16, fig_17, fig_18, fig_19, fig_20, fig_21, fig_22, fig_23, fig_24, fig_25, fig_26, fig_27, fig_28, fig_29, fig_30, fig_31, fig_32, fig_33, fig_34, fig_35): f(g)
