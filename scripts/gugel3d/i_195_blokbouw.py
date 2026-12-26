"""Gugel, plaat IV.57: blok- en vakwerkbouw in Zwitserland en Tirol. Een Zwitsers boerenhuis, een Tiroler huis met zijn onderdelen, een voorraadhuisje op stijlen en een draagblok onder een overstek.

De hulpfuncties bovenaan (kopeinden, kraagstukken, uitgezaagde borstweringen, kerfsnede, keien) zijn voor huizen van gestapelde balken."""
from i_161_tuinhuis import *
from i_158_woon_en_tuinhuis import planken_h, delen_h
from smeed import lijn

B_195 = '229L'


# ---- Hulpfuncties voor blokbouw ----
def stand_h(g, draai, kantel, om, naar, doe, schaal=1.):
    """Zet een bouwwerk gedraaid (graden naar rechts), gekanteld (graden, van onderen gezien) en zo nodig verkleind neer: het punt `om` = (x, uit, y) komt op `naar`."""
    w = Bouw(); w.X = 9e3; doe(Gevel(w, g.H)); t, k = math.radians(draai), math.radians(kantel); c, s, p, q = math.cos(t), math.sin(t), math.cos(k), math.sin(k)
    R = [[schaal*v for v in r] for r in ([c, s, 0], [-s*p, c*p, q], [s*q, -c*q, p])]; a, b = [om[0], -om[1], g.H-om[2]], [naar[0], -naar[1], g.H-naar[2]]
    m = [round(v, 5) for i in range(3) for v in (*R[i], b[i]-sum(R[i][j]*a[j] for j in range(3)))]
    for e in w.d: g.b.d.append({'g': [e], 'm': list(m)})


def gat_(c, P, r=.5):
    """Een uitgezaagde opening om de as x = c: P = [(halve breedte, y), ...] van boven naar beneden, met iets geronde hoeken."""
    q = Polygon([(c-w, y) for w, y in P]+[(c+w, y) for w, y in P[::-1]]).buffer(0); return q.buffer(r, quad_segs=3).buffer(-2*r, quad_segs=3).buffer(r, quad_segs=3).simplify(.05) if r else q


def zaagwerk(h, x0, x1, y0, y1, n, P, uit=0., dik=3., mat=HOUT, k=0., naad=.25, op_naad=1, rand=None):
    """Een borstwering van n losse planken met uitgezaagde openingen P op de naden (of in het hart van de plank), schuin mee omlaag met helling k. `rand` geeft punten aan de onderkant."""
    s = (x1-x0)/n; schuin = lambda q: Polygon([(x, y+k*(x-x0)) for x, y in q.exterior.coords]) if k else q; G = [gat_(x0+(i+(0 if op_naad else .5))*s, P, min(.5, s*.05)) for i in range(n+1)] if P else []
    for i in range(n):
        a, e = x0+i*s+naad/2, x0+(i+1)*s-naad/2; q = box(a, y0, e, y1) if not rand else Polygon([(a, y0), (e, y0), (e, y1), ((a+e)/2, y1+rand), (a, y1)])
        for w in G[max(0, i-1):i+2]: q = q.difference(w)
        for d in delen(q): d.area > .4 and bk(h, schuin(d), uit, uit-dik, mat, klein=.2)


GAT_1 = lambda y0, y1, w: [(w*.35, y0), (w, y0+(y1-y0)*.12), (w*.72, y0+(y1-y0)*.3), (w*.3, y0+(y1-y0)*.62), (w*.8, y0+(y1-y0)*.74), (w*.8, y0+(y1-y0)*.86), (w*.15, y1)]


def leuning(h, x0, y0, x1, y1, hoog, n, uit=0., w=1.5, dik=2.2, rail=3.):
    """Een borstwering met handregel en onderregel van (x0, y0) naar (x1, y1), de punten op de bovenkant van de handregel."""
    k = (y1-y0)/(x1-x0); zaagwerk(h, x0, x1, y0+rail-.2, y0+hoog-rail+.2, n, GAT_1(y0+rail+hoog*.08, y0+hoog-rail-hoog*.06, w), uit, dik, k=k)
    for a, u, d in ((0, 1.6, dik+1.2), (hoog-rail, 1.2, dik+.8)): bk(h, [(x0, y0+a), (x1, y1+a), (x1, y1+a+rail), (x0, y0+a+rail)], uit+u, uit-d)


def koppen(g, x, u, b, ver, y0, y1, laag, mat=HOUT, voeg=.7, om=0):
    """De uitstekende kopeinden van een dwarswand: blokken van b breed die `ver` voor het vlak u steken, van y0 tot y1; om de andere laag iets korter met `om`."""
    n = max(1, round((y1-y0)/laag)); s = (y1-y0)/n
    for i in range(n): lig(g, x-b/2, x+b/2, u+ver-(om if i % 2 else 0), u-2, y0+i*s+voeg/2, y0+(i+1)*s-voeg/2, mat)


def kraag(g, x, u, b, P, mat=HOUT, lagen=0):
    """Een kraagstuk van gestapelde balkeinden: P = [(uitsteek, y), ...] langs de voorkant van boven naar beneden; met `lagen` in losse balken gezaagd."""
    q = Polygon([(-1, P[0][1]), *P, (-1, P[-1][1])]).buffer(0); a, e = P[0][1], P[-1][1]; n = max(1, round((e-a)/lagen)) if lagen else 1; s = (e-a)/n
    for i in range(n):
        d = q.intersection(box(-2, a+i*s+(.35 if i else 0), 900, a+(i+1)*s-.35))
        dwars_h(g, x, lambda h: bk(h, schuif_(d, u, 0), b/2, -b/2, mat))


def kerf(h, x0, x1, y0, y1, steek, uit, dik=1.6, soort='tand', mat=HOUT):
    """Een rij kerfsnede: 'tand' (blokjes), 'boog' (halfronde lobben), 'punt' (driehoeken) of 'ruit'."""
    n = max(1, round((x1-x0)/steek)); s = (x1-x0)/n; m = y1-y0
    for i in range(n):
        c = x0+(i+.5)*s; q = box(c-s*.28, y0, c+s*.28, y1) if soort == 'tand' else Polygon([(c-s*.44, y0), (c+s*.44, y0), (c, y1)]) if soort == 'punt' else Polygon([(c-s*.44, (y0+y1)/2), (c, y0), (c+s*.44, (y0+y1)/2), (c, y1)]) if soort == 'ruit' else Polygon([(c-s*.44, y0), (c+s*.44, y0), *[(c+s*.44*math.cos(math.radians(a)), y0+m*.35+m*.65*math.sin(math.radians(a))) for a in range(0, 181, 30)]])
        bk(h, q, uit, uit-dik, mat, klein=.1)


ruw = lambda i: (math.sin(i*12.9898)*43758.5453) % 1                     # een vaste reeks onregelmatige getallen


def kei(g, x, u, y, r, a=0):
    """Een kei op het dak, met de voet op hoogte y."""
    z = .8+.35*ruw(a); romp(g, x, 5+a % 3, [(r*(.4+.2*ruw(a+5)), y-r*1.1*z), (r*(.75+.15*ruw(a+9)), y-r*.75*z), (r*1.02, y-r*.1), (r*.8, y+r*.5)], N, a*37 % 72, u)


def keien(g, f, X, U, r, a=0):
    """Rijen keien op beide schuinten: `f(x)` is de bovenkant van het dak."""
    for i, x in enumerate(X):
        for j, u in enumerate(U): kei(g, x+((i*7+j*5) % 5-2)*r*.22, u+((i*3+j*11) % 5-2)*r*.4, f(x)-r*.2, r*(.86+((i*5+j*3) % 4)*.09), i+3*j+a)


def ramen_h(h, X, y0, y1, uit=0., ny=2, st=1.5, diep=5.):
    """Een rij ramen naast elkaar, met staande houten tussen de kozijnen; X zijn de harten van die stijlen."""
    b = 2.6; bk(h, (X[0]-b, y0-2.4, X[-1]+b, y0), uit+1.6, uit-diep); bk(h, (X[0]-b, y1, X[-1]+b, y1+2.4), uit+2.6, uit-diep)
    for x in X: bk(h, (x-b/2, y0, x+b/2, y1), uit+1, uit-diep)
    for a, e in zip(X, X[1:]): venster_h(h, (a+b/2, y0, e-b/2, y1), 2, ny, uit-1, diep-1, st, .7)


def trap_x(g, x0, y0, x1, y1, n, u0, u1, boom=6., dik=1.6):
    """Een houten steektrap langs de gevel van (x0, y0) naar (x1, y1): treden tussen twee bomen, op uitsprong u0 (voor) tot u1."""
    dx, dy = (x1-x0)/n, (y1-y0)/n
    for i in range(n): a, e = sorted((x0+i*dx, x0+(i+1)*dx)); lig(g, a-.6, e+.6, u0-1.6, u1+1.6, y0+(i+(1 if dy < 0 else 0))*dy, y0+(i+(1 if dy < 0 else 0))*dy+dik)
    for u in (u0, u1+2): bk(g, band_h([(x0, y0+1), (x1, y1+1)], boom), u, u-2)


def klein_raam(h, v, uit=0.): venster_h(h, v, 2, 2, uit, 5, 2, 1.1)


# ---- Fig. 1: het boerenhuis ----
C1, N1, K1 = 617., 374., .405
f1 = lambda x, p=0.: N1+abs(x-C1)*K1+p*math.hypot(1, K1)
L1, R1, D1 = 484., 750., -300.


def fries(h, x0, x1, u=0.):
    """De gesneden balken onder en tussen de ramen."""
    for a, e, v in ((556, 562, 3), (541, 543, 2.4), (546.4, 548.4, 1.6), (484, 487, 3), (498, 502.4, 2.6), (508.6, 510.6, 2), (451, 453.4, 2.2), (440, 442, 1.6)): bk(h, (x0, a, x1, e), u+v, u-3)
    for a, e, s, v in ((543, 546.4, 5, 'boog'), (487, 497.4, 7.4, 'boog'), (502.4, 508.2, 5, 'tand'), (442, 450.6, 6.2, 'punt'), (453.4, 456.4, 4.4, 'tand')): kerf(h, x0+1, x1-1, a, e, s, u+1.6, 2.6, v)


def huis_1(g):
    # ---- de gemetselde voet ----
    deur = box(622, 570, 646, 613); bk(g, (L1, 562, R1, 612), 0, -12, WIT, [deur, box(690, 578, 712, 596)]); venster_h(g, (690, 578, 712, 596), 2, 1, -2, 6, 1.6)
    bk(g, (622, 570, 646, 612), -2, -8, HOUT, [box(625, 573, 643, 612)]); delen_h(g, (625, 573, 643, 611.8), 4.5, -4, 3); [bk(g, (625.4, y, 642.6, y+3), -3, -4.4) for y in (578, 603)]
    for a, e in (((L1, D1), (L1, 0)), ((R1, 0), (R1, D1)), ((R1, D1), (L1, D1))): wandvlak(g, a, e, lambda h, l: bk(h, (0, 562, l, 612), 0, -12, WIT))
    # ---- de blokwanden ----
    W1, W2 = [497+i*20 for i in range(6)], [628, 648, 668, 688]; V1, V2 = [507+i*19.8 for i in range(5)], [640+i*19.4 for i in range(5)]
    G = [box(X[0]-2, a-2, X[-1]+2, e+2) for X, a, e in ((W1, 513, 539), (W2, 513, 539), (V1, 461, 480), (V2, 461, 480))]
    wand = [(L1, 562), (L1, f1(L1, 9)), (C1, f1(C1, 9)), (R1, f1(R1, 9)), (R1, 562)]; planken_h(g, wand, 7.4, 0, 562, 9, .9, 1.4, G)
    for X, a, e in ((W1, 513, 539), (W2, 513, 539), (V1, 461, 480), (V2, 461, 480)): ramen_h(g, X, a, e)
    for a, e in ((489, 611), (621, 745)): fries(g, a, e)
    def zij(h, l):
        q = [box(60+i*80, 513, 100+i*80, 539) for i in range(3)]; planken_h(h, (0, f1(L1, 9), l, 562), 7.4, 0, 562, 9, .9, 1.4, q); [ramen_h(h, [v.bounds[0]+2, (v.bounds[0]+v.bounds[2])/2, v.bounds[2]-2], 515, 537) for v in q]; [bk(h, (4, y, l-4, y+3), 2.4, -2) for y in (484, 499, 556)]; kerf(h, 4, l-4, 487, 497.4, 9, 1.6, 2.4, 'boog')
    def deurzij(h, l):
        d = box(26, 463, 48, 503); planken_h(h, (0, f1(R1, 9), l, 562), 7.4, 0, 562, 9, .9, 1.4, [d]); bk(h, d, 1, -5, HOUT, [box(28.4, 465.4, 45.6, 503)]); delen_h(h, (28.6, 465.6, 45.4, 502.8), 4.3, -2, 2.4)
        for x in (90, 160, 230): klein_raam(h, (x, 465, x+24, 487), 1); klein_raam(h, (x, 516, x+24, 538), 1)
    wandvlak(g, (L1, D1), (L1, 0), zij); wandvlak(g, (R1, 0), (R1, D1), deurzij)
    def achter(h, l): planken_h(h, [(0, 562), (0, f1(R1, 9)), (l/2, f1(C1, 9)), (l, f1(L1, 9)), (l, 562)], 7.4, 0, 562, 9, .9, 1.4); [klein_raam(h, (x, y, x+26, y+22), 1.4) for x in (40, 120, 200) for y in (462, 516)]; bk(h, (0, 556, l, 562), 3, -2)
    wandvlak(g, (R1, D1), (L1, D1), achter)
    # ---- kopeinden en kraagstukken, voor en achter ----
    for x, top in ((L1+4, f1(L1+4, 12)), (R1-4, f1(R1-4, 12)), (C1, f1(C1, 14))):
        z = top+(38 if x != C1 else 44); koppen(g, x, 0, 8, 9, z, 562, 7.4, om=1.6); kraag(g, x, 0, 8, [(54, top), (54, top+6), (40, top+11), (38, top+17), (26, top+22), (24, top+29), (14, top+34), (9, z)], lagen=7.4)
        keer_h(g, 180, (x, 0), (x, D1), lambda h: kraag(h, x, 0, 8, [(30, top), (30, top+6), (18, top+12), (9, z)], lagen=7.4))
    for s, x in ((-1, L1), (1, R1)):
        for u in (-4, D1/2, D1+4): lig(g, min(x, x+s*8), max(x, x+s*8), u+4, u-4, f1(x, 9)+8, 562)
    # ---- de kap: doorgaande gordingen, sporen, spanen en keien ----
    for x in (C1, C1-68, C1+68, L1+4, R1-4, 392, 300, 802): bk(g, (x-4.5, f1(x, 3.4), x+4.5, f1(x, 12)), 60, D1-34)
    XL, XR = 240., 868.
    for x, s in ((XL, -1), (XR, 1)):
        dakschild(g, [(C1, 66, N1), (C1, D1-40, N1), (x, D1-40, f1(x)), (x, 66, f1(x))], 13, 9, HOUT, dik=3.2, buiten=(s*.4, .1))
    for P, u0, u1 in (([(XL, f1(XL, .3)), (C1, f1(C1, .3)), (XR, f1(XR, .3))], 69, 66.2), ([(XL, f1(XL, .3)), (C1, f1(C1, .3)), (XR, f1(XR, .3))], D1-40.2, D1-43)): veer_h(g, P, 7, u0, u1); veer_h(g, P, 2, u0+1.2, u1+.4)
    for x in (300, 370, 440, 510, 580, 654, 724, 794, 850):
        x += .3; bk(g, [(x-2.6, f1(x-2.6)-1.4), (x+2.6, f1(x+2.6)-1.4), (x+2.6, f1(x+2.6)-5), (x-2.6, f1(x-2.6)-5)], 64, D1-38); keien(g, lambda q: f1(q)-3, [x+(5 if x < C1 else -5)*0], [58, -20, -98, -176, -254, -326], 6.4, int(x))
    # de schoorsteen met een schuin deksel
    lig(g, 533, 566, -84, -112, 386, 408, WIT); lig(g, 531, 568, -82, -114, 383, 386.2, N); bk(g, band_h([(524, 380), (572, 368)], 3), -78, -118, HOUT); paal(g, (563, 384), (563, 370), 2, -92, -94)
    # ---- het lage zijhuis met de galerij ----
    A, U = 262., -46.
    G = [box(414, 520, 474, 541), box(340, 522, 362, 566)]; h_ = lambda h: planken_h(h, [(A+36, 604), (A+36, f1(A+36, 9)), (L1, f1(L1, 9)), (L1, 604)], 7.4, 0, 562, 8, .9, 1.4, G); zet_om(g, [1, 0, 0, 0, 0, 1, 0, -U, 0, 0, 1, 0], lambda h: (h_(h), ramen_h(h, [416, 434, 453, 472], 522, 539), bk(h, G[1], 1, -5, HOUT, [box(342.4, 524.4, 359.6, 566)]), delen_h(h, (342.6, 524.6, 359.4, 565.8), 4.2, -2, 2.4), bk(h, (400, 484, L1, 487), 3, -2), kerf(h, 400, L1, 487, 497, 7.4, 1.6, 2.4, 'boog'), bk(h, (400, 497.4, L1, 501), 3, -2)))
    wandvlak(g, (A+36, D1+30), (A+36, U), lambda h, l: planken_h(h, (0, f1(A+36, 9), l, 604), 7.4, 0, 562, 8, .9, 1.4)); wandvlak(g, (L1, D1+30), (A+36, D1+30), lambda h, l: planken_h(h, [(0, 604), (0, f1(L1, 9)), (l, f1(A+36, 9)), (l, 604)], 7.4, 0, 562, 8, .9, 1.4))
    bk(g, (A+30, 603.6, L1, 612), U+3, D1+27, N)
    lig(g, A-4, 396, 4, U, 567, 572); bk(g, (A-4, 565, 396, 568), 5, 1); leuning(g, A, 547, 392, 547, 21, 20, 2, 1.7); wandvlak(g, (A, U), (A, 2), lambda h, l: leuning(h, 0, 547, l, 547, 21, 7, 0, 1.7)); lig(g, A-4, A+36, U, D1+30, 567, 572); wandvlak(g, (A, D1+30), (A, U), lambda h, l: leuning(h, 0, 547, l, 547, 21, 34, 0, 1.7))
    for x in (A, 297, 332, 392):
        paal(g, (x, f1(x, 12)), (x, 547), 5, 3, -2, .8); lig(g, x-3.6, x+3.6, 4, -3, f1(x, 12)-.2, f1(x, 12)+4); paal(g, (x, 572), (x, 612), 6, 2, -4, .8); lig(g, x-2.5, x+2.5, 2, U, 572, 577)
    for u in (-120, -195, -266): paal(g, (A, f1(A, 12)), (A, 547), 5, u, u-5, .8); paal(g, (A, 572), (A, 612), 6, u, u-6, .8)
    trap_x(g, 440, 611, 394, 569, 8, 2, -24); leuning(g, 392.4, 545, 442, 590, 21, 8, 2, 1.7); leuning(g, 392.4, 545, 442, 590, 21, 8, -24, 1.7); paal(g, (442, 586), (442, 612), 5, 4.4, -1.6, .8)
    # ---- de dubbele buitentrap rechts ----
    trap_x(g, 776, 611, 706, 564, 9, 34, 12); leuning(g, 704, 541, 778, 590, 21, 12, 34, 1.7); lig(g, 662, 708, 35, 0, 562, 567); leuning(g, 662, 541, 704, 541, 21, 7, 34, 1.7); paal(g, (778, 584), (778, 612), 6, 37, 31, .8)
    wandvlak(g, (663, 2), (663, 34), lambda h, l: leuning(h, 0, 541, l, 541, 21, 5, 0, 1.7)); trap_x(g, 700, 562, 750, 504, 10, 12, 0); leuning(g, 700, 541, 748, 484, 21, 8, 13, 1.7)
    for x in (671, 690): paal(g, (x, 567), (x, 612), 7, 33, 26, 1); [bk(g, (x-4.6, y, x+4.6, y+3), 34, 25) for y in (567, 580, 594, 609)]
    lig(g, R1-2, 782, 14, D1+60, 503, 508); leuning(g, 750, 482, 780, 482, 21, 5, 12, 1.7); wandvlak(g, (780, 12), (780, D1+60), lambda h, l: leuning(h, 0, 482, l, 482, 21, 42, 0, 1.7))
    for u in (8, -50, -110, -170, -228): paal(g, (779, f1(779, 12)), (779, 484), 5, u, u-5, .8); dwars = [(R1, 508), (782, 508), (782, 512), (R1+4, 530), (R1, 530)]; bk(g, dwars, u, u-5)
    lig(g, 776.5, 781.5, 10, D1+60, f1(779, 9), f1(779, 9)+6)


# ---- Fig. 2: het Tiroler huis ----
C2, N2, K2 = 554., 750., .394
f2 = lambda x, p=0.: N2+abs(x-C2)*K2+p*math.hypot(1, K2)
L2, R2, D2 = 294., 812., -340.
DRAAK = [(498, 719), (504, 722), (515, 726), (514.6, 729), (505, 730), (504, 733), (507, 736), (520, 735), (531, 735.4), (540, 739), (550, 743), (552, 754), (538, 752), (528, 746.4), (511, 744), (501, 740), (497, 732), (496, 725)]


def hangblad(h, x, y0, y1, w, u):
    """Het uitgezaagde plankje voor de kop van een gording."""
    m = y1-y0; bk(h, gat_(x, [(w, y0), (w, y0+m*.3), (w*.5, y0+m*.42), (w, y0+m*.55), (w*.9, y0+m*.68), (w*.35, y0+m*.78), (w*.6, y0+m*.87), (.2, y1)], .4), u, u-2.4, HOUT, [gat_(x, [(.4, y0+m*.16), (w*.45, y0+m*.26), (.4, y0+m*.36)], 0), Point(x, y0+m*.6).buffer(w*.3, quad_segs=3)])


def touw(h, a, e, br, n, u, dik=1.6, mat=HOUT, hel=.55, bol=0):
    """Een gedraaid touw langs de lijn van a naar e: schuine ronde stukken naast elkaar; met `bol` in lagen gerond."""
    l = math.dist(a, e); t = math.degrees(math.atan2(e[1]-a[1], e[0]-a[0])); s = l/n
    for i in range(n):
        c = ((i+.5)*s, 0); q = LineString([(c[0]-br*hel/2, br*.36), (c[0]+br*hel/2, -br*.36)]).buffer(s*.36, quad_segs=3)
        for j, z in enumerate((0, *([s*.12, s*.22] if bol else []))): bk(h, schuif_(wentel_(q.buffer(-z) if z else q, t, origin=(0, 0)), *a), u+j*dik*.45, u-dik, mat, klein=.05)


def balken_paar(h, x0, x1, y, m, u, kiel=60.):
    """Twee zware balken op elkaar met een gesneden naad ertussen: m is de hoogte van het paar."""
    a, e = y+m*.44, y+m*.56; bk(h, (x0, y, x1, a), u, -6); bk(h, (x0, e, x1, y+m), u, -6); bk(h, (x0, a-.1, x1, e+.1), u-m*.09, -5); n = max(1, round((x1-x0)/kiel)); s = (x1-x0)/n; w = (e-a)/2
    for i in range(n): c = x0+(i+.5)*s; bk(h, [(c-w*3, y+m/2), (c-w*1.2, a), (c, y+m/2-w*.3), (c+w*1.2, a), (c+w*3, y+m/2), (c+w*1.2, e), (c, y+m/2+w*.3), (c-w*1.2, e)], u-.3, u-m*.09-.2)


def raster_2(h, x0, x1, y0, y1, br, u, dik=2.):
    """Het raamwerk van gekruiste latten van fig. 2a: twee doorgaande schuine latten en vier korte."""
    m, n = (x0+x1)/2, (y0+y1)/2; vak = box(x0, y0, x1, y1); L = [[(x0, y1), (x1, y0)], [(x0, n-br*.3), (m, y0)], [(m, y1), (x1, n+br*.3)], [(x0, y0), (x1, y1)], [(m, y0), (x1, n-br*.3)], [(x0, n+br*.3), (m, y1)]]
    lat = lambda a, e: LineString([a, e]).buffer(br/2, cap_style=2).intersection(vak.buffer(br*.3))
    A, E = [lat(*l) for l in L[:3]], [lat(*l) for l in L[3:]]; [bk(h, q, u, u-dik) for q in A]
    for q in E:                                                         # onder de andere latten door gekeept
        for d in delen(q.difference(unary_union(A).buffer(.12))): d.area > .5 and bk(h, d, u-.3, u-dik)


def huis_2(g):
    GR = [(345, 372), (430, 458), (648, 677), (734, 763)]; boog = box(531, 1026, 577, 1090).union(Point(554, 1026).buffer(23, quad_segs=8)); V = [box(a, 1016, e, 1052) for a, e in GR]
    # ---- de witte onderbouw ----
    bk(g, (L2, 1006, R2, 1083), 0, -16, WIT, [*V, boog]); [venster_h(g, v, 2, 2, -4, 6, 2, 1.1, dorpel=0) for v in V]; [bk(g, (v.bounds[0]-2, 1052, v.bounds[2]+2, 1054.6), 2, -6, N) for v in V]
    bk(g, boog.buffer(4).intersection(box(0, 0, 999, 1083)), 1.4, -2, N, [boog]); leuning(g, 532, 1053, 576, 1053, 26, 9, -3, 1.7); bk(g, (531, 1079, 577, 1083), 3, -60, N)
    bk(g, box(533, 1012, 575, 1079).intersection(boog), -40, -44, HOUT, [box(552, 1010, 552.6, 1080)]); [lig(g, a, e, -2, -42, 1010, 1080, WIT) for a, e in ((527, 531), (577, 581))]
    def onder(h, l, X): q = [box(x, 1016, x+28, 1052) for x in X]; bk(h, (0, 1006, l, 1083), 0, -16, WIT, q); [venster_h(h, v, 2, 2, -4, 6, 2, 1.1) for v in q]
    wandvlak(g, (L2, D2), (L2, 0), lambda h, l: onder(h, l, (45, 156, 267))); wandvlak(g, (R2, 0), (R2, D2), lambda h, l: onder(h, l, (45, 156, 267))); wandvlak(g, (R2, D2), (L2, D2), lambda h, l: onder(h, l, (60, 160, 330, 430)))
    # ---- de houten verdieping ----
    VR = [box(a, 915, a+31, 953) for a in (339.5, 406.5, 473.5, 603.5, 670.5, 737.5)]; deur = box(539, 914, 569, 986)
    def staand(h, x0, x1, q):
        delen_h_ = Polygon([(x0, 900), (x1, 900), (x1, 1000), (x0, 1000)]).difference(unary_union([v.buffer(.1) for v in q]) if q else Polygon()); delen_h(h, delen_h_, 9.6, 0, 5, naad=.8); bk(h, delen_h_.buffer(-.2, join_style=2), -1.2, -6)
        for v in q: a, b, c, e = v.bounds; bk(h, (a-1.5, b-3, c+1.5, b), 2, -4); bk(h, (a-1.5, e, c+1.5, e+2.4), 2.6, -4) if e < 960 else None; venster_h(h, v, 2, 2, 1, 6, 2, 1.2) if e < 960 else None
        balken_paar(h, x0, x1, 873, 17, 4, 64); bk(h, (x0, 890, x1, 893), 5.4, -5); kerf(h, x0, x1, 893, 895.4, 4, 4.6, 5, 'tand'); bk(h, (x0, 895.4, x1, 900), 2.6, -5)
        n = round((x1-x0)/7); s = (x1-x0)/n; [bk(h, Polygon([(x0+i*s+.2, 990), (x0+(i+1)*s-.2, 990), (x0+(i+1)*s-.2, 1009), (x0+(i+.5)*s, 1014), (x0+i*s+.2, 1009)]), 2.4, .1) for i in range(n)]; bk(h, (x0, 998, x1, 1006.2), 0, -10)
    staand(g, L2, R2, [*VR, deur])
    bk(g, deur, 2, -5, HOUT, [box(542, 917, 566, 986)]); m = 554                          # de deur met planken in ruitvorm
    for i in range(-2, 14):
        for s in (-1, 1): bk(g, Polygon([(m, 917+i*6+.3), (m+s*12, 917+(i+2)*6+.3), (m+s*12, 917+(i+3)*6-.3), (m, 917+(i+1)*6-.3)]).intersection(box(542, 917, 566, 985.8)), -.6, -3)
    bk(g, (542, 917, 566, 985.8), -1.8, -4)
    zijde = lambda h, l: staand(h, 0, l, [box(x, 915, x+31, 953) for x in (40, 110, 200, 270)])
    wandvlak(g, (L2, D2), (L2, 0), zijde); wandvlak(g, (R2, 0), (R2, D2), zijde); wandvlak(g, (R2, D2), (L2, D2), lambda h, l: staand(h, 0, l, [box(x, 915, x+31, 953) for x in (45, 113, 180, 310, 377, 444)]))
    # ---- de topgevel met het rasterwerk, voor en achter ----
    def top(h, voor=1):
        q = Polygon([(L2, 873), (L2, f2(L2, 12)), (C2, f2(C2, 12)), (R2, f2(R2, 12)), (R2, 873)]); delen_h(h, q, 8.4, 0, 5, naad=.7); bk(h, q.buffer(-.2, join_style=2), -1.1, -6); bin_ = q.buffer(-.5)
        bk(h, box(L2, 816, R2, 824).intersection(bin_), 4, 0); [bk(h, box(x-3, 824, x+3, 873).intersection(bin_), 3.4, 0) for k in (-1, 1) for x in (C2+k*46, C2+k*62, C2+k*98, C2+k*138, C2+k*164, C2+k*200)]
        if voor:
            for k in (-1, 1):
                for a, e in ((66, 95), (101, 135), (167, 197)): x0, x1 = sorted((C2+k*a, C2+k*e)); raster_2(h, x0, x1, 826 if a < 160 else 836, 871, 3, 3, 2.6)
                S = LineString([(x if k > 0 else 2*C2-x, y) for x, y in lijn('K', [580, 848, 8, -1, 180, .9, 581, 862, 8, 1, 0, .9, .3])]); bk(h, S.buffer(1.5, quad_segs=3), 3, .1)
        else: [klein_raam(h, (x-14, 834, x+14, 866), 1.6) for x in (C2-80, C2+80)]
        bk(h, (C2-5, f2(C2, 12), C2+5, 816), 4, 0)
    top(g); keer_h(g, 180, (C2, 0), (C2, D2), lambda h: top(h, 0))
    # ---- de galerij rondom drie zijden ----
    X0, X1, U = 254., 854., 42.
    for v in ((X0, L2, U, D2), (R2, X1, U, D2), (L2, R2, U, 0)): lig(g, v[0], v[1], v[2], v[3], 985.6, 990)
    def hek(h, l):
        n = round(l/6.6); zaagwerk(h, 0, l, 959.4, 984, n, GAT_1(961, 982.6, 1.5), 0, 2.2); bk(h, (0, 955, l, 960), 1.8, -3.6); bk(h, (0, 983, l, 987), 1.6, -3)
        n = round(l/7); s = l/n; [bk(h, [(i*s+.2, 986.8), ((i+1)*s-.2, 986.8), ((i+.5)*s, 993.4)], 1, -1.4) for i in range(n)]
    for a, e in (((X0, D2), (X0, U)), ((X0, U), (X1, U)), ((X1, U), (X1, D2))): wandvlak(g, a, e, hek)
    def stijl(x, u):
        paal(g, (x, 896), (x, 955), 5.4, u+2.7, u-2.7, .8); [lig(g, x-4, x+4, u+4, u-4, y, y+m_) for y, m_ in ((896, 3), (904, 5), (920, 4), (936, 5), (950, 5))]
    for x in (258, 299, 455, 651, 807, 850): stijl(x, U-4)
    for x in (258, 850): [stijl(x, u) for u in (-60, -150, -240, D2+6)]
    lig(g, X0-4, X1+4, U, U-8, 888.6, 896); [lig(g, x-4, x+4, U-8, D2, 888.6, 896) for x in (258, 850)]
    for x in (258, 299, 455, 651, 807, 850): dwars_h(g, x, lambda h: bk(h, [(-4, 990), (U-1, 990), (U-1, 993), (6, 1002), (-4, 1002)], 3, -3)); lig(g, x-3, x+3, U-7, 0, 889, 895)
    for k, x in ((-1, L2), (1, R2)):
        for u in (-60, -150, -240, D2+6): bk(g, [(x, 990), (x+k*39, 990), (x+k*39, 993), (x+k*6, 1002), (x, 1002)], u+3, u-3); lig(g, *sorted((x, x+k*39)), u+3, u-3, 889, 895)
    # ---- de kap ----
    XL, XR, UV, UA = 190., 918., 62., D2-44.
    for x, y0, y1 in ((C2, 764, 0), (415, 0, 843), (693, 0, 843), (279.5, 0, 899), (828.5, 0, 899)):
        a = f2(x, 6); bk(g, (x-6, a, x+6, a+13), UV-4, UA+4); hangblad(g, x, a+(1 if y1 else 4), y1 or 792, 5, UV-1.2)
    for x, s in ((XL, -1), (XR, 1)): dakschild(g, [(C2, UV, N2), (C2, UA, N2), (x, UA, f2(x)), (x, UV, f2(x))], 13, 9, HOUT, dik=4, buiten=(s*.4, .1))
    for u in range(int(UA)+16, int(UV), 34):
        for s, x in ((-1, XL), (1, XR)): bk(g, band_h([(C2+s*.2, f2(C2, 6.8)), (x, f2(x, 6.8))], 5), u+2.5, u-2.5)
    for u0 in (UV+3, UA-.2): veer_h(g, [(XL, f2(XL, .3)), (C2, f2(C2, .3)), (XR, f2(XR, .3))], 13, u0, u0-2.8)
    for s, x in ((-1, XL), (1, XR)): touw(g, (x, f2(x, 5)), (C2+s*4, f2(C2+s*4, 5)), 7, 62, UV+4, 1.4); bk(g, band_h([(x, f2(x, 10.4)), (C2, f2(C2, 10.4))], 1.4), UV+4, UV+2.6)
    for x in (244, 302, 370, 438, 508, 614, 676, 736, 804, 870): keien(g, f2, [x], [44, -40, -124, -208, -292, -366], 7.4, x); bk(g, band_h([(x-3, f2(x-3)-3), (x+3, f2(x+3)-3)], 3.2), UV-2, UA+2)
    # het kruis en de drakenkoppen op de nok
    K = [box(551.6, 684, 556.4, 764), Polygon([(547, 757), (550, 751), (558, 751), (561, 757), (554, 768)])]
    for y, w in ((698, 11), (709.5, 15), (720.5, 10)): K += [box(C2-w, y-1.8, C2+w, y+1.8), *[Point(C2+s*(w+a), y+b).buffer(r, quad_segs=4) for s in (-1, 1) for a, b, r in ((0, -2, 1.9), (0, 2, 1.9), (2.4, 0, 1.9))]]
    K += [Polygon([(C2-3.4, 687), (C2, 681), (C2+3.4, 687), (C2, 691)])]; K += [Polygon([(C2+s*4.8, 750), (C2+s*4.8, 732), (C2+s*7, 727), (C2+s*9.4, 732), (C2+s*9.4, 750)]) for s in (-1, 1)]
    bk(g, unary_union(K), UV+5.4, UV+3.2)
    d = Polygon(vloei([*DRAAK, DRAAK[0]], 3)).buffer(0).buffer(.2)
    for s in (-1, 1):
        q = d if s < 0 else schaal_(d, -1, 1, origin=(C2, 0)); bk(g, q, UV+3, UV-.6); bk(g, q.buffer(-1.6), UV+4, UV+2.8); g.knop(C2+s*50.4, 725.6, 1.3, 'o.5+.8 r.4', UV+3.9, KOPS)


# ---- Onderdelen van fig. 2 ----
def fig_2a(g):
    x0, x1 = 111., 252.; delen_h(g, (x0, 716, x1, 804), 16, -1, 6, naad=.8); bk(g, (x0+.3, 716, x1-.3, 804), -2.6, -8)
    bk(g, (x0, 682, x1, 717), 9, -10); bk(g, (x0, 803, x1, 819.4), 9, -10); bk(g, (x0, 826.4, x1, 843), 9, -10); bk(g, (x0+.3, 819, x1-.3, 827), 4, -9)
    lens = lambda c: Polygon([(c-9, 823), (c-3, 820.4), (c, 822), (c+4, 819.6), (c+9, 823), (c+4, 826.2), (c, 824), (c-3, 825.6)]); [bk(g, lens(c), 8.4, 3.8) for c in (174, 189)]; bk(g, (x0, 822, 166, 824), 6.6, 3.8); bk(g, (197, 822, x1, 824), 6.6, 3.8)
    for i in range(18): g.knop(x0+4+i*7.8, 699.6, 2.9, 'o1.2+1.4 r.8 k.6-.4', 9, HOUT); i < 17 and bk(g, (x0+6.5+i*7.8, 698.8, x0+9.3+i*7.8, 700.4), 10.2, 8.9)
    for c in (131, 233):                                                # de stijlen met zwaluwstaarten in de balken gelaten
        bk(g, (c-10, 717.2, c+10, 802.8), 6, -1.2)
        for y0, y1 in ((717.4, 707), (802.6, 812)): bk(g, [(c-4, y0), (c+4, y0), (c+6.4, y1), (c-6.4, y1)], 10.4, 8.8); g.knop(c, (y0+y1)/2, 1.6, 'o.6+.9 r.5', 10.4, KOPS)
    bk(g, (141, 717, 223, 720.4), 5, -1.2); raster_2(g, 141, 223, 709, 811, 8, 13, 4)
    for x, y in ((162, 735), (202, 735), (162, 785), (202, 785), (182, 760), (143.6, 711.4), (220, 711.4), (182, 712), (143.6, 808), (220, 808), (182, 808)): g.knop(x, y, 1.7, 'o.6+.9 r.5', 13, KOPS)


def fig_2b(g):
    A = [(1.6, 950), (4.2, 952), (4.6, 954.6), (8.6, 954.8), (8.4, 956.6), (6.6, 957), (5.6, 963), (3.2, 968.6), (3, 969.6), (4.8, 971.4), (4.4, 974), (2.2, 977), (1.8, 980), (2.6, 984), (7.4, 986.4), (7.6, 988.2)]; B = [(.6, 949), (3, 951.6), (2.6, 954.6), (1.7, 957), (3.6, 966), (1.6, 969), (3.6, 970.6), (4.3, 973), (3.4, 975.4), (1.5, 976.8), (3.9, 978.6), (3.6, 983), (2.6, 990), (3, 992), (.3, 995.4)]
    for x0, x1, c, P in ((109, 153, 131, A), (173, 214, 193.5, B)):
        q = Polygon([(x0, 921), (c, 922.4), (x1, 920.6), (x1+.6, 1022), (c+8, 1020.4), (c-9, 1023), (x0-.6, 1024)]); w = gat_(c, P, .35); bk(g, q, 9, 0, HOUT, [w.buffer(.7, join_style=1)]); bk(g, q, 8.4, .6, HOUT, [w])


def fig_2c(g):
    P = [(.5, 719), (2.4, 722), (1.6, 725), (3.6, 727.4), (6.4, 731.4), (6, 735.6), (3.8, 738.8), (5, 741), (4, 749), (2.8, 753.6), (1.4, 756), (3.6, 757.8), (4.8, 761), (3.8, 764.4), (1.8, 767.4), (.4, 770)]
    s = 16.75; x0 = 847.6-s; Q = [gat_(x0+i*s, P, .35) for i in range(12)]
    for i in range(10+1): bk(g, box(x0+i*s+.25, 711, x0+(i+1)*s-.25, 780).intersection(box(839, 0, 1007, 999)), 0, -6, HOUT, Q[i:i+2])
    for y0, y1, u in ((700, 709, 6), (708.8, 712.4, 3.4), (778.6, 783, 3.4), (782.8, 793, 6)): bk(g, (838, y0, 1008.5, y1), u, -u-6)


def fig_2d(g):
    s = 16.25; x0 = 883.6-s; Q = []
    for i in range(11): c = x0+i*s; Q += [Point(c, 938.6).buffer(2.7, quad_segs=5), gat_(c, [(2.4, 943.6), (4, 946), (3.8, 951), (.35, 967), (.35, 978), (1.9, 984.4), (.4, 989.6)], .15), Point(c, 994.4).buffer(3, quad_segs=5)]
    vol = unary_union(Q)
    for i in range(10): bk(g, box(x0+i*s+.25, 930, x0+(i+1)*s-.25, 1003).intersection(box(877, 0, 1017.6, 9999)), 0, -6, HOUT, [vol])
    for y0, y1, u in ((916, 920, 7), (919.8, 928, 4.6), (927.8, 932, 6.6), (1002, 1004.6, 4), (1004.4, 1010, 6)): bk(g, (876, y0, 1018.6, y1), u, -u-6)
    q = unary_union([box(876, 1009.8, 1018.6, 1014.4)]+[Polygon([(c-15, 1014), (c+15, 1014), (c+9, 1019), (c+4, 1021), (c, 1025.6), (c-4, 1021), (c-9, 1019)]) for c in (883.6+i*32.5 for i in range(5))]).intersection(box(876, 0, 1018.6, 9999)); bk(g, q, 2, -4)


def fig_2e(g):
    x0, x1 = 82., 300.; bk(g, (x0, 1130, x1, 1153), 9, -12); bk(g, (x0, 1161, x1, 1181), 9, -12); bk(g, (x0+.4, 1152.6, x1-.4, 1161.4), 3.4, -11)
    lens = lambda c: Polygon([(c-13, 1157), (c-5, 1153.6), (c, 1156.6), (c+5, 1153.6), (c+13, 1157), (c+5, 1160.4), (c, 1157.4), (c-5, 1160.4)]); [bk(g, lens(c).intersection(box(x0+.5, 0, x1-.5, 9999)), 8.2, 3.2) for c in (103, 189, 280)]; [bk(g, (a, 1156, e, 1158), 6, 3.2) for a, e in ((x0+.5, 91), (117, 175), (203, 266), (294, x1-.5))]
    bk(g, (x0-1, 1180.8, x1, 1189), 13, -10); bk(g, (x0-1, 1189, x1, 1192.2), 9, -9); kerf(g, x0-1, x1, 1192, 1197, 6, 8.4, 9, 'tand'); bk(g, (x0, 1192, x1, 1198), 3, -9)
    raam = box(150, 1241, 232, 1353); D = [(88, 95), (95, 119), (125, 147), (147, 175), (180, 204), (209, 232), (232, 258), (264, 289)]
    for i, (a, e) in enumerate(D):                                      # dikke planken met verdiepte naden
        for d in delen(box(a+.4, 1197.6, e-.4, 1388+(i*7 % 4)).difference(raam.buffer(.3))): bk(g, d, 0 if i != 0 else -4, -9)
    bk(g, box(88.4, 1197.6, 289, 1386).difference(raam), -4.4, -9)
    bk(g, raam, 2, -9, HOUT, [box(155, 1249, 228, 1348)]); bk(g, (149, 1238.6, 233, 1244), 5.4, -8); kerf(g, 151, 231, 1244, 1247, 5, 3.4, 3, 'tand'); bk(g, (148, 1348, 233, 1354), 7, -8); bk(g, (151, 1354, 230, 1356.6), 4, -8)
    bk(g, (188.4, 1249, 194.6, 1348), 1, -7); bk(g, (155, 1289, 228, 1294.6), 1.4, -7)
    for x0_, x1_ in ((155, 188.4), (194.6, 228)):
        for y0, y1 in ((1249, 1289), (1294.6, 1348)):
            v = box(x0_, y0, x1_, y1); r = v.buffer(-2.6, join_style=2); bk(g, v, -1, -6, HOUT, [r]); a, b, c, e = r.bounds; nx, ny = 3, 4 if y1 < 1300 else 5; sx, sy = (c-a)/nx, (e-b)/ny; bk(g, r.buffer(.2), -4.6, -5.4, GLAS)   # glas in lood met ronde schijven
            S = [Point(a+(i+.5)*sx, b+(j+.5)*sy).buffer(min(sx, sy)/2-.35, quad_segs=5) for i in range(nx) for j in range(ny)]; bk(g, r.buffer(.1).difference(unary_union([s.buffer(-.5) for s in S])).intersection(unary_union([s.buffer(.35) for s in S]+[box(a, b+(j+.5)*sy-.35, c, b+(j+.5)*sy+.35) for j in range(ny)]+[box(a+(i+.5)*sx-.35, b, a+(i+.5)*sx+.35, e) for i in range(nx)])).difference(unary_union([s.buffer(-.5) for s in S])), -3.8, -4.8, LOOD, klein=.05)
            for s in S: g.knop(s.centroid.x, s.centroid.y, 1.7, 'o.4+.5 r.4', -4.6, GLAS)


def kerfplank(g, v, naam, u, dik=4.):
    """Een gesneden plank: de getekende lijnen liggen verdiept in het hout."""
    q = g.vorm(v); L = unary_union(lijnwerk(B_195, naam, tuple(q.buffer(-1.6, join_style=2).bounds), dik=.1, klein=1.2)); bk(g, q, u, u-dik, HOUT, [L.intersection(q.buffer(-1.2, join_style=2))]); bk(g, q, u-1.4, u-dik-.4)


def windveer_(g, a, e, u, S):
    """Een gelede windveer langs de lijn van a naar e: S = [(diepte onder de lijn, dikte, uitsprong), ...]."""
    l = math.dist(a, e); nx, ny = -(e[1]-a[1])/l, (e[0]-a[0])/l
    if ny < 0: nx, ny = -nx, -ny
    for t, d, z in S: bk(g, [(a[0], a[1]+t/ny), (e[0], e[1]+t/ny), (e[0], e[1]+(t+d)/ny), (a[0], a[1]+(t+d)/ny)], u+z, -30)
    return nx, ny


def fig_2f(g):
    a, e = (830., 1455.), (985., 1396.); ny = math.dist(a, e)/155.
    for i, (t, d, z, tot) in enumerate(((-2, 2.6, 9, 0), (.8, 2.6, 6.6, 0), (3.6, 10.4, 3, 0), (14.2, 2.4, 6.6, 0), (16.8, 7, 1.4, 14), (24, 2.2, 3.4, 20), (26.4, 3.4, -1, 28))):
        k = (e[1]-a[1])/155.; x1 = e[0]+tot; bk(g, [(a[0], a[1]+t*ny), (x1, a[1]+k*(x1-a[0])+t*ny), (x1, a[1]+k*(x1-a[0])+(t+d)*ny), (a[0]+i*.7, a[1]+(t+d)*ny)], 24+z, -26)
    touw(g, (a[0]+1, a[1]+8.8*ny), (e[0]-1, e[1]+8.8*ny), 9, 21, 27.2, 2.2, bol=1)
    planken_h(g, [(951, 1466), (951, 1438), (1016, 1413), (1016, 1466)], 8.6, 0, 1466, 14, 1, 1.6); bk(g, (951, 1466, 1016, 1540), -2, -14, WIT)
    lig(g, 935, 949, 22, -14, 1441, 1540); kerfplank(g, (933, 1440, 951, 1540), 'stijl2f', 26); kraag(g, 929.4, 0, 6, [(20, 1444), (20, 1450), (14, 1456), (12, 1462), (4, 1466)])
    bk(g, (922, 1444, 933, 1450), 22, 0); lig(g, 951, 1016, 2, -14, 1463.4, 1466.6)


def fig_2g(g):
    for k in (-1, 1):
        a, e = (186+k*110., 1448.), (186+k*8., 1410.); windveer_(g, a, e, 12, ((0, 2.4, 6), (2.6, 2.4, 4), (5.2, 10, 1.6), (15.4, 2.2, 5), (17.8, 6, 0), (24, 2, 2.4)))
        t = math.dist(a, e)/102.; touw(g, (a[0]-k, a[1]+27*t), (e[0]+k*2, e[1]+27*t+.4), 3.4, 34, 12.6, 1.4)
    lig(g, 178, 194, 14, -30, 1424, 1520); kerfplank(g, (174.6, 1408, 197.4, 1521), 'stijl2g', 21, 5)


def fig_1(g): huis_1(g)


def fig_2(g): huis_2(g)


# ---- Fig. 3: het voorraadhuisje op stijlen ----
C3, N3, K3 = 592., 1126., .56
f3 = lambda x, p=0.: N3+abs(x-C3)*K3+p*math.hypot(1, K3)
L3, R3, D3 = 500., 684., -170.


def huis_3(g):
    G = box(538, 1318, 636, 1408); luik = box(583, 1207, 601, 1238); wand = Polygon([(L3, 1408), (L3, f3(L3, 10)), (C3, f3(C3, 10)), (R3, f3(R3, 10)), (R3, 1408)])
    planken_h(g, wand, 10.6, 0, 1408, 10, 1.1, 1.6, [G, luik]); bk(g, luik.buffer(2.4, join_style=2), 2, -4, HOUT, [luik]); bk(g, luik.buffer(.2), -5, -6, GROND)
    for y0, y1, u in ((1240, 1247, 4), (1262, 1267, 3), (1280, 1285, 3), (1296, 1303, 6), (1312, 1318, 5)): bk(g, (L3+3, y0, R3-3, y1), u, -2)
    kerf(g, L3+4, R3-4, 1267, 1270, 6, 2.4, 2, 'tand'); kerf(g, L3+4, R3-4, 1285, 1288, 6, 2.4, 2, 'tand'); kerf(g, L3+4, R3-4, 1303, 1311, 15, 5, 5, 'boog')
    # de twee dubbele deurtjes met klampen
    for x in (541, 587, 633): paal(g, (x, 1318), (x, 1408), 8, 4, -6, 1.2); bk(g, (x-1.4, 1330, x+1.4, 1396), 4.8, 3.6)
    for a, e in ((545, 583), (591, 629)):
        bk(g, (a, 1318, e, 1325), 1, -6); m = (a+e)/2
        for p, q in ((a+.4, m-.3), (m+.3, e-.4)): delen_h(g, (p, 1325.4, q, 1407.6), 6, -1, 4, naad=.4)
        for y in (1341, 1385): bk(g, (a+3, y, e-3, y+4), .8, -1.2)
        for y in (1358, 1370): g.knop(m-3 if y < 1360 else m+3, y, 1.6, 'o.6+1 r.5', -1, STAAL)
    def zij(h, l): planken_h(h, (0, f3(L3, 10), l, 1408), 10.6, 0, 1408, 10, 1.1, 1.6); [bk(h, (0, y, l, y+6), 3, -2) for y in (1296, 1312)]; bk(h, (l/2-9, 1330, l/2+9, 1346), 1.6, -4, HOUT, [box(l/2-6, 1333, l/2+6, 1343)]); bk(h, (l/2-6.2, 1332.8, l/2+6.2, 1343.2), -5, -6, GROND)
    wandvlak(g, (L3, D3), (L3, 0), zij); wandvlak(g, (R3, 0), (R3, D3), zij); wandvlak(g, (R3, D3), (L3, D3), lambda h, l: planken_h(h, [(0, 1408), (0, f3(R3, 10)), (l/2, f3(C3, 10)), (l, f3(L3, 10)), (l, 1408)], 10.6, 0, 1408, 10, 1.1, 1.6))
    # ---- kopeinden op de hoeken, boven als kraagstuk en onder als gezwenkte voet ----
    def kop(h, x, ver, z=1.):
        t = f3(x, 13); koppen(h, x, 0, 11, 11, t+52, 1376, 10.6, om=0); kraag(h, x, 0, 11, [(ver, t), (ver, t+9), (ver*.72, t+14), (ver*.7, t+22), (ver*.5, t+27), (ver*.48, t+34), (18, t+40), (11, t+52)], lagen=10.4); kraag(h, x, 0, 11, [(11, 1376), (11, 1386), (13, 1394), (19, 1401), (22, 1408)])
    for x in (L3+5.5, R3-5.5): kop(g, x, 50); keer_h(g, 180, (x, 0), (x, D3), lambda h: kop(h, x, 30))
    for x in (C3,): t = f3(x, 14); kraag(g, x, 0, 11, [(50, t), (50, t+9), (34, t+16), (30, t+24), (14, t+34), (3, t+44)], lagen=10)
    for s, x in ((-1, L3), (1, R3)):                                    # de koppen van voor- en achterwand steken opzij uit
        for u in (-5.5, D3+5.5):
            n = 21
            for i in range(n): y = 1408-(i+1)*10.6; y > f3(x+s*11, 12) and lig(g, min(x, x+s*10), max(x, x+s*10), u+5, u-5, y+.5, y+10.1)
    # ---- vloerbalken, stijlen met afdekplaten en het onderraam ----
    for u0, u1 in ((24, 12), (D3-12, D3-24)): lig(g, L3-22, R3+20, u0, u1, 1408, 1420)
    for x in (L3-2, C3, R3-10): lig(g, x, x+12, 26, D3-26, 1409, 1419.6)
    lig(g, L3, R3, 0, D3, 1406, 1409)
    for x in (L3+6, C3, R3-8):
        for u in (18, D3/2, D3-18): romp(g, x, 4, [(11, 1420), (11, 1424), (6.4, 1430), (5, 1435), (7.4, 1441), (9, 1446)], HOUT, 0, u)
    for u in (18, D3/2, D3-18): lig(g, L3-20, R3+22, u+7, u-7, 1446, 1460)
    for x in (L3+6, R3-8): lig(g, x-7, x+7, 40, D3-40, 1451, 1464)
    for i in range(120):                                                # de stapel keien onder het raam
        a, z = ruw(i+.5), ruw(i+40.5); k = i % 6; x, u = (L3-20+a*(R3-L3+44), 6+z*26) if k < 2 else (L3-14+a*(R3-L3+30), D3-4-z*22) if k < 4 else (L3-14+z*26, 14+a*(D3-28)) if k == 4 else (R3-14+z*28, 14+a*(D3-28)); r = 5+9*ruw(i+80.5); kei(g, x, u, 1492-r*.5-(1 if r < 9 else 0)*11*ruw(i+7), r, i)
    lig(g, L3+4, R3-6, 8, D3-8, 1470, 1490, N)
    # ---- het dak ----
    XL, XR, UV, UA = 414., 770., 60., D3-40.
    for x in (C3, C3-46, C3+46, L3+5.5, R3-5.5, 438, 746): y = f3(x, 4); bk(g, (x-5.5, y+(1 if x == C3 else 0), x+5.5, y+12), UV-3, UA+3)
    for x, s in ((XL, -1), (XR, 1)):
        dakschild(g, [(C3, UV, N3), (C3, UA, N3), (x, UA, f3(x)), (x, UV, f3(x))], 11, 10, HOUT, dik=4, buiten=(s*.4, .1))
        for i in range(8): t = 12+i*24; x_ = C3+s*t; abs(x_-C3) < abs(x-C3) and bk(g, band_h([(x_-4*s, f3(x_-4*s, -1.2)), (x_+4*s, f3(x_+4*s, -1.2))], 3), UV+1, UA-1)
        for u in range(int(UA)+14, int(UV), 30): bk(g, band_h([(C3+s*.3, f3(C3, 6)), (x, f3(x, 6))], 4), u+2.4, u-2.4)
        keien(g, lambda q: f3(q)-2, [C3+s*a for a in (14, 60, 108, 156)], [48, -6, -60, -114, -168, -200], 9.5, 2+s)
    for u0 in (UV+3, UA-.2): veer_h(g, [(XL, f3(XL, 1)), (C3, f3(C3, 1)), (XR, f3(XR, 1))], 9, u0, u0-2.8)
    veer_h(g, [(XL, f3(XL, 1)), (C3, f3(C3, 1)), (XR, f3(XR, 1))], 2.4, UV+4.4, UV+2.8)


def fig_3(g): huis_3(g)


# ---- Fig. 4: het draagblok onder het overstek ----
def overstek(g):
    """Recht gebouwd: de gevel is het vlak u = 0, de balken steken 186 naar voren; x loopt langs de gevel, het dak klimt naar rechts."""
    k = .32; d = lambda x: 1000-(x-960)*k                               # onderkant van het dakbeschot
    planken_h(g, [(836, 1168), (836, d(836)+2), (1016, d(1016)+2), (1016, 1168)], 22, 0, 1168, 12, 1.6, 2.4)
    for y in (1086, 1106): bk(g, (836, y, 1016, y+6), 3, -2)
    bk(g, (836, 1150, 1016, 1153), 6, -2); kerf(g, 837, 1015, 1153, 1166, 12, 4, 5, 'boog'); bk(g, (836, 1167, 1016, 1170), 6, -2); kerf(g, 837, 1015, 1170, 1178, 9, 4, 5, 'punt'); bk(g, (836, 1178, 1016, 1182), 7, -10); [delen_h(g, (x, 1182, x+22, 1192), 5.5, 0, 6) for x in (850, 912, 982)]
    # het draagblok: de verlengde balken van de zijwand, met kerfsnede, een getande rand en een rozet
    x, b, r_ = 960., 13., 24.; mx, my = 66., 1078.; P = [(-1, 1003), (186, 1003), (186, 1025), (152, 1025), (150, 1035), (139, 1042), (134, 1053), (120, 1053), (113, 1063), (100, 1066)]+[(mx+(r_+3)*math.cos(math.radians(a)), my+(r_+3)*math.sin(math.radians(a))) for a in range(-10, 111, 11)]+[(52, 1112), (40, 1126), (32, 1140), (18, 1144), (14, 1156), (0, 1160), (-1, 1160)]; q = Polygon(P).buffer(0)
    def blok(h):
        for y in range(1003, 1165, 26):
            for e in delen(q.intersection(box(-2, y+.4, 200, y+25.6))): bk(h, e, b, -b)
        for s in (-1, 1):
            z = lambda u: (max(s*(b+u), s*(b-.6)), min(s*(b+u), s*(b-.6))); bk(h, Point(mx, my).buffer(r_, quad_segs=9), *z(2))
            for r in (r_, r_-7, r_-14): bk(h, Point(mx, my).buffer(r, quad_segs=9), *z(4.4), HOUT, [Point(mx, my).buffer(r-3, quad_segs=9)])
            bk(h, Point(mx, my).buffer(3.6, quad_segs=5), *z(4.8))
            for y0, y1, u in ((1003.4, 1007, 3), (1023, 1027, 3)): bk(h, (0, y0, 186 if y0 < 1010 else 150, y1), *z(u))
            for i in range(13): bk(h, [(2+i*14, 1023), (15.4+i*14, 1023), (8.7+i*14, 1009)], *z(2.2))
            for i in range(23): bk(h, Point(4+i*6.2, 1029.6).buffer(1.5, quad_segs=3), *z(2.2))
            for v, w in zip(P[3:9], P[4:10]):                           # de getande kraal langs de holle rand
                m = max(1, round(math.dist(v, w)/4)); [bk(h, Point(v[0]+(w[0]-v[0])*(i+.5)/m-3, v[1]+(w[1]-v[1])*(i+.5)/m+1).buffer(1.5, quad_segs=3), *z(1.6)) for i in range(m)]
    dwars_h(g, x, blok)
    # sporen dwars over het blok, klimmend naar rechts, met beschot en spanen erop
    for i, u in enumerate((174, 122, 70, 14)): a, e = 874-(3-i)*3, 1036; bk(g, [(a, d(a)-1), (e, d(e)-1), (e, d(e)-14), (a, d(a)-14)], u+6, u-6); bk(g, [(a, d(a)-.8), (e, d(e)-.8), (e, d(e)+1.8), (a, d(a)+1.8)], u+3.4, u-3.4)
    n = 11; s = 170/n
    for i in range(n): a, e = 868+i*s+.5, 868+(i+1)*s-.5; bk(g, [(a, d(a)-14.2), (e, d(e)-14.2), (e, d(e)-18.6), (a, d(a)-18.6)], 182-(i*5 % 3), -14)
    for i in range(7): bk(g, [(866+i*3, d(866+i*3)-18.8-i*2.6), (1036, d(1036)-18.8-i*2.6), (1036, d(1036)-21-i*2.6), (866+i*3, d(866+i*3)-21-i*2.6)], 188-i*5, 150-i*4)


def fig_4(g): stand_h(g, 42, 20, (960, 0, 1003), (970, 0, 1223), overstek, .92)


@blad(B_195, 'Blok- en vakwerkbouw in Zwitserland en Tirol', (-24, 12), 1614)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_2a, fig_2b, fig_2c, fig_2d, fig_2e, fig_2f, fig_2g, fig_3, fig_4): f(g)
