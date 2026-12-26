"""Gugel, plaat IV.17: leuningen. Leuninghekken met stijlen, regels, kruisschoren, cirkels en rozetten, met uitgezaagde vullingen en met vullingen van zink."""
from i_154_leuningen import *

B_155 = '189L'
BLOK, ROOD, BLAUW = 16, 35, 38


# ---- Gereedschap ----
def balk_155(g, p, q, w, achter, voor, b=0., los=None, kleur=None, knip=None, weg=None, kanten=(1, -1)):
    """Een recht stuk hout van p naar q, `w` breed, in willekeurige richting. Over de stukken `los`, in de lengte gemeten, loopt een schuine kant van `b` breed; met `kleur` is die geschilderd. Kant 1 ligt rechts van de richting p-q, op een liggend stuk dus onder."""
    L = math.dist(p, q); u = ((q[0]-p[0])/L, (q[1]-p[1])/L); n = (-u[1], u[0]); P = lambda s, t: (p[0]+u[0]*s+n[0]*t, p[1]+u[1]*s+n[1]*t); los = [(-b-1, L+b+1)] if los is None else los

    def snij(v): v = v if knip is None else v.intersection(knip); v = v if weg is None else v.difference(weg); return [d for d in delen(v) if d.area > .3]
    K = [(VEEG([P(s, r*(w/2+.01)), P(e, r*(w/2+.01)), P(e-b, r*(w/2-b)), P(s+b, r*(w/2-b))]), r) for s, e in los for r in kanten] if b else []
    for d in snij(VEEG([P(0, -w/2), P(L, -w/2), P(L, w/2), P(0, w/2)]).difference(unary_union([k for k, _ in K]))): hout_150(g, d, achter, voor, heel=not d.interiors)
    for v, r in K:
        for d in snij(v.intersection(VEEG([P(0, -w/2), P(L, -w/2), P(L, w/2), P(0, w/2)]))): schuinkant_150(g, d, P(0, r*(w/2-b)), (n[0]*r, n[1]*r), achter, voor, 1., HOUT if kleur is None else kleur)


def regel_155(g, x0, x1, P, achter, banden=()):
    """Een liggende regel met de voorkant P = [(uit, y), ...]; de `banden` (y0, y1) zijn roodbruin geschilderd."""
    v = VEEG([(achter, P[0][1]), *P, (achter, P[-1][1])]); R = unary_union([box(-999, a, 999, b) for a, b in banden])
    for d in delen(v.difference(R)): liggend_150(g, list(d.exterior.coords)[:-1], x0, x1)
    for d in delen(v.intersection(R)) if banden else (): liggend_150(g, list(d.exterior.coords)[:-1], x0, x1, ROOD)


def kap_155(g, x, u, hx, hu, P, mat=HOUT):
    """Een kap of voet rondom een stijl met de halve maten hx en hu om de as (x, u); P = [(uitstek, y), ...] van onder naar boven."""
    a = [(x+hx, -u+hu), (x+hx, -u-hu), (x-hx, -u-hu), (x-hx, -u+hu)]; m = -min(hx, hu)+.1; d = [(max(o, m), g.H-y) for o, y in P]; d += [(m, d[-1][1])]*(d[-1][0] > m)+[(m, d[0][1])]
    g.zet(mat, 5, [round(v, 2) for c in a for v in c], 1, [round(v, 2) for c in d for v in c])


def kantel_155(g, p0, p1, doe):
    """Teken met `doe` een stuk langs een schuin naar voren lopende lijn van p0 naar p1, elk (uit, y): in `doe` loopt y vanaf 0 over de lengte en is uit de afstand tot het schuine voorvlak."""
    L = math.dist(p0, p1); s, c = (p1[0]-p0[0])/L, (p1[1]-p0[1])/L; b = type('Los', (), {'d': []})(); h = Gevel(b, 0); doe(h, L); g.b.d.append({'g': b.d, 'm': [round(v, 5) for v in (1, 0, 0, 0, 0, c, s, -p0[0], 0, -s, c, g.H-p0[1])]})


def bies_155(g, v, u, mat=ROOD, dik=.3):
    """Een geschilderde bies of vlak op het hout."""
    for d in delen(v): hout_150(g, d, u-.3, u+dik, mat, klein=.2)


def ring_155(x, y, r, R=0., n=16): return Point(x, y).buffer(r, n).difference(Point(x, y).buffer(R, n)) if R else Point(x, y).buffer(r, n)


def kader_155(x0, y0, x1, y1, d): return box(x0, y0, x1, y1).difference(box(x0+d, y0+d, x1-d, y1-d))


def streep_155(p, d, dicht=0): return LineString([*p, p[0]] if dicht else p).buffer(d, cap_style=2, join_style=2)


def pool_155(x, y, p, w=0.): return VEEG([(x+r*math.sin(math.radians(a+w)), y-r*math.cos(math.radians(a+w))) for a, r in p])


# ---- Figuren ----
def ster_155(g, cx, cy, vak, u):
    """Fig. 1: acht spaken met geschilderde schuine kanten om een naaf met een lichtblauwe rozet."""
    K = box(*vak)
    for i in range(8):
        w = math.pi/4*i; L = min((vak[2]-cx)/max(abs(math.cos(w)), 1e-6), (vak[3]-cy)/max(abs(math.sin(w)), 1e-6)); balk_155(g, (cx, cy), (cx+(L+14)*math.cos(w), cy+(L+14)*math.sin(w)), 11, u-8, u, 3.4, [(20, L-6-(i % 2)*4)], ROOD, K, ring_155(cx, cy, 14))
    g.knop(cx, cy, 15, [(0, -2), (.6, 1), (1.8, 1), (2, -1), (15, -1)], u, HOUT, 8.4-u); hout_150(g, ring_155(cx, cy, 13, 9), u-1.2, u-.2, ROOD); hout_150(g, ring_155(cx, cy, 9).difference(kruisgat_154(cx, cy, 4.2, 3.2, 3)), u-1.2, u+1.6, BLAUW); hout_150(g, kruisgat_154(cx, cy, 4.2, 3.2, 3), u-1.2, u+.2, ROOD)


def fig_1(g):
    X0, X1 = 66., 440.; regel_155(g, X0, X1, [(-13, 167), (3, 175), (3, 178.6), (-1, 181), (-5, 183.4), (2, 187), (2, 194)], -28, [(174, 179), (181, 187)])
    # de stijlen en de spaakwielen ertussen
    for x, w in ((106, 28), (396.6, 27)): balk_155(g, (x, 194.02), (x, 357), w, -25, 0, 4.4, [(13, 154)], ROOD)
    balk_155(g, (250.5, 194.02), (250.5, 320.8), 17, -20, -7, 4, [(14, 116)], ROOD)
    ster_155(g, 180.5, 257, (120, 194.1, 242, 320.8), -9); ster_155(g, 321.5, 257, (259, 194.1, 383, 320.8), -9)
    # de balken, met roodbruine biezen
    regel_155(g, X0, X1, [(-7, 318), (-7, 356.8)], -20); hout_150(g, box(X0, 325, X1, 356.6), -52, -20.1); regel_155(g, X0, X1, [(0, 357), (0, 402.8)], -52); regel_155(g, X0, X1, [(1.4, 403), (1.4, 448.6)], -36); bies_155(g, box(X0, 320, X1, 321), -7)
    for a, b, i0, i1 in ((X0-9, 90, X0-9, 83), (129, 380, 132.6, 372), (414.6, X1+9, 422, X1+9)): K = box(X0, 0, X1, 999); bies_155(g, kader_155(a, 324.4, b, 354.6, 4.2).intersection(K), -7); bies_155(g, kader_155(i0, 331.4, i1, 347, .8).intersection(K), -7)
    for a, b in ((X0-9, 87), (130, 377.4), (417, X1+9)): bies_155(g, kader_155(a, 364.6, b, 391.8, 3.8).intersection(box(X0, 0, X1, 999)), 0)
    for a, b, u in ((358, 361.6, 0), (395.4, 399.4, 0), (403.4, 407, 1.4), (440, 444, 1.4)): bies_155(g, box(X0, a, X1, b), u)
    c = 252.; y = 424.; N = [(X0, y-14), (c-21, y-14), (c-8, y), (c-21, y+13), (X0, y+13)]; bies_155(g, streep_155(N, .5), 1.4); bies_155(g, streep_155([(2*c-a if a > X0 else X1, b) for a, b in N], .5), 1.4)
    bies_155(g, unary_union([streep_155([(c-s*17.4, y-17.4), (c+s*17, y+17)], 2.6) for s in (1, -1)]).intersection(box(0, y-17, 999, y+16.4)), 1.4); [bies_155(g, streep_155([(c-6, y+s*14), (c+6, y+s*14), (c, y+s*8.4)], .5, 1), 1.4) for s in (1, -1)]
    # de uitstekende balken met hun schoren, tegen de buitenkant van de stijlen
    krul = [*vloei([(112, 381), (110.4, 386), (104, 393.4), (97, 397)]), *vloei([(97, 397), (92, 392.4), (86, 391), (73, 396), (60, 401.8), (51, 399), (46, 393.2)]), *vloei([(46, 393.2), (43.4, 397), (38, 399.4), (35, 402.4)])]
    for x0, x1, s0, s1 in ((91, 123, 97, 115), (381.4, 413.6, 388, 404.4)):
        liggend_150(g, [(1.7, 357.02), (112, 357.02), *krul, (1.7, 402.4)], x0, x1); kantel_155(g, (0, 239), (84, 356.8), lambda h, L: balk_155(h, ((s0+s1)/2, 0), ((s0+s1)/2, L), s1-s0, -17.4, 0, 4, [(10, L-12)], ROOD)); bies_155(g, kader_155(x0+2.6, 360, x1-2.6, 381, 3.8), 112); bies_155(g, kader_155(x0+7.6, 365.4, x1-7.6, 375.6, .8), 112)
        band = LineString(krul).buffer(.35, cap_style=2).intersection(box(0, 385.4, 200, 402)); boven = LineString(krul).buffer(.35, cap_style=2).intersection(box(0, 385.4, 200, 389))
        for v, a, b in ((band, x0+2.6, x0+6.4), (band, x1-6.4, x1-2.6), (boven, x0+6.42, x1-6.42)): [liggend_150(g, list(d.exterior.coords)[:-1], a, b, ROOD) for d in delen(v) if d.area > .4]
    # de doorsnede rechts
    k = 12; snede_154(g, VEEG([(591, 167.6), (608, 177), (603, 182), (600.4, 184), (603, 187.4), (606.4, 187.6), (606.4, 195.6), (575.8, 195.6), (575.8, 187.6), (580, 187.2), (582.6, 184), (579, 182), (575, 177.4)]), k, 26); snede_154(g, box(587, 242, 595, 272), k, 18); snede_154(g, box(585, 319.4, 598, 356.4), k, 26); snede_154(g, VEEG([(598.2, 325), (630, 325), (629, 340), (630, 356.4), (598.2, 356.4)]), k, 26); snede_154(g, VEEG([(577.6, 356.6), (630, 356.6), (628, 376), (629.6, 397), (577.6, 397)]), k, 26); snede_154(g, VEEG([(576.4, 397.2), (611, 397.2), (611, 408), (616, 424), (609, 434), (607, 448), (576.4, 448)]), k, 26)
    balk_155(g, (591, 195.8), (591, 356.4), 26, -14, -4, 4, [(13, 152)], ROOD); balk_155(g, (591.4, 195.8), (591.4, 319.4), 13, -3.9, -1, 2.6, [(12, 112)], ROOD); [balk_155(g, (591, a), (591, b), 8, -.9, 6, 2.6, [(s, e)], ROOD) for a, b, s, e in ((195.8, 241.9, 2, 40), (272.1, 319.3, 5, 40))]
    balk_155(g, (578+36, 254-50.1), (578-90, 254+125.4), 17.4, -14, 1, 4, [(66, 178)], ROOD, box(460, 200, 577.8, 356.3)); romp = VEEG([(466, 356.4), (577.4, 356.4), (577.4, 402.4), *[(578-u, y) for u, y in krul[::-1]]]); hout_150(g, romp, -22, 5)
    lijn = [LineString(vloei(p)).buffer(2., cap_style=2) for p in ([(472.4, 379), (474, 388), (479, 392.4), (483.4, 388.4), (490, 386.2), (498, 387), (508, 392), (517, 396), (524.6, 395.4), (530.4, 390), (531.4, 382.4), (527, 375.4), (519, 372.6), (511.6, 375), (508.4, 381), (511.4, 387), (518, 389), (522.4, 385.6), (520.4, 381.6)], [(549, 398), (542.6, 396.4), (538.4, 391.4), (537.6, 385.4), (541, 383.6), (544, 386.4), (542.4, 390)])]
    bies_155(g, unary_union([*lijn, streep_155([(546, 398), (573.6, 398), (573.6, 360.4), (472.4, 360.4), (472.4, 381)], 2)]).intersection(romp.buffer(-1.4)), 5); bies_155(g, streep_155([(548, 393.8), (569.6, 393.8), (569.6, 364.4), (476, 364.4), (476, 374)], .4), 5)


def fig_2(g):
    # de hoofdstijlen aan weerszijden, tot even naast de leuning
    L = [(656, 126), (667, 126), (667, 340), (669, 344), (669, 357), (673, 361), (673, 378), (678, 382), (678, 446), (656, 446)]; hout_150(g, VEEG(L), -26, 14); hout_150(g, VEEG([(2*828.3-x, y) for x, y in L]), -26, 14)
    for a, b in ((357, 361), (378, 382)): [hout_150(g, box(x0, a, x1, b), 14, 16) for x0, x1 in ((656, 668), (988.6, 1000.6))]
    regel_155(g, 667.2, 989.4, [(-6, 161), (9, 163.6), (13, 165.4), (13, 171), (6, 176.6), (4, 178), (8, 179.6), (8, 183), (2, 185), (0, 186), (0, 196)], -26)
    y0, y1, A, B, C, D = 196., 420., 209., 221.4, 378., 390.4; X = [(669.4, 683.4), (735, 751.4), (904.8, 920.4), (971.4, 987.4)]; vak = [(X[0][1], X[1][0]), (X[1][1], X[2][0]), (X[2][1], X[3][0])]
    for i, (a, b) in enumerate(X): balk_155(g, ((a+b)/2, y0+.02), ((a+b)/2, y1), b-a, -13, 0, 3, [(3, 11), (27, 180), (197, 208)], None, None, None, (1,) if i == 3 else (-1,) if i == 0 else (1, -1))
    for a, b in vak:
        for c, d in ((A, B), (C, D), (406, y1)): balk_155(g, (a+.02, (c+d)/2), (b-.02, (c+d)/2), d-c, -13, 0, 3, [(4, b-a-4)])
    for c in (709, 946):
        for a, b in ((y0+.02, A-.02), (D+.02, 405.98)): balk_155(g, (c, a), (c, b), 20, -13, 0, 3, [(-.5, 13.5)])
        v = box(c-25.8, B, c+25.8, C); M = (B+C)/2; Y = [M-51.6, M, M+51.6]; tus = [y+25.8 for y in Y[:2]]; ruit = lambda y, r: VEEG([(c, y-r), (c+r, y), (c, y+r), (c-r, y)])
        W = unary_union([VEEG([(c-14.4, Y[0]-20.8), (c+14.4, Y[0]-20.8), (c, Y[0]-6.6)]), VEEG([(c-14.4, Y[2]+20.8), (c+14.4, Y[2]+20.8), (c, Y[2]+6.6)]), *[VEEG([(c+s*20.8, y-14), (c+s*20.8, y+14), (c+s*6.8, y)]) for y in Y for s in (1, -1)], *[ruit(y, 18.6) for y in tus]])
        lijnen = unary_union([streep_155([(c-s*27, y-27), (c+s*27, y+27)], 1.1) for y in Y for s in (1, -1)]); hout_150(g, v.difference(W), -10, -7.4); hout_150(g, v.difference(W).difference(lijnen), -7.4, -6)
    # het middenvak met de spaken om een uitgesneden rozet
    cx, cy = 828., 299.7; K = box(vak[1][0], B, vak[1][1], C)
    for i in range(8): w = math.pi/4*i; L = (76.6, 100)[i % 2]; balk_155(g, (cx, cy), (cx+(L+16)*math.cos(w), cy+(L+16)*math.sin(w)), 16.4, -12, -1, 4, [(38, L-(3, 1)[i % 2])], None, K, ring_155(cx, cy, 35))
    g.knop(cx, cy, 36.4, [(0, -5), (3.6, 0), (10.4, 0), (11, -1), (12, -1), (12.4, -8), (36.4, -8)], 0, HOUT, 12.4)
    h = [(0, 21.4), (4.8, 18.8), (18.4, 19), (12.4, 15.8), (12.6, 13.8), (18.4, 13.4), (22.5, 13.6)]; n = [(0, 16), (7, 12), (14, 10.8), (22.5, 10.4)]; om = lambda p: VEEG([(cx+r*math.sin(w), cy-r*math.cos(w)) for i in range(8) for a, r in [*[(-a, r) for a, r in p[::-1]][1:], *p[1:-1]] for w in (math.radians(45*i+a),)])
    hout_150(g, om(h).difference(om(n)), -8, -4.4); g.knop(cx, cy, 6.6, [(0, 0), (.6, 2.4), (2.6, 3.4), (5, 3), (5.4, 1.8), (6.6, 1.8)], -8, HOUT, 1)
    regel_155(g, 678.2, 978.4, [(4, y1+.02), (6, 421.4), (6, 424), (9, 425), (9, 446)], -20)


def lelie_155(x, y):
    """Een gesneden lelie met twee krullen en een gespleten voet."""
    boog_ = lambda s: LineString([(x, y-1), (x+s*2, y-6), (x+s*5, y-8.6), (x+s*8.4, y-7), (x+s*9.4, y-3.6), (x+s*7.4, y-2)]).buffer(1.2, 4); return unary_union([box(x-1.2, y-9, x+1.2, y+9), Point(x, y-11).buffer(1.9, 6), boog_(1), boog_(-1), *[Point(x+s*2.6, y+9).buffer(2.5, 6) for s in (1, -1)]])


def fig_3(g):
    m = -15.5; Z = [(-.3, 573.4), (-.3, 580), (-5, 584)]; spie_ = lambda P: [*P, *[(2*m-u, y) for u, y in P[::-1]]]
    for P in ([(m, 570), *Z], [(-5, 584.02), (-5, 603)], [(-8, 790.4), (-3, 796), (-3, 807.4)]): liggend_150(g, spie_(P), 70, 493)
    for P in ([(-7, 773), (-8.6, 770.6), (-11.6, 770.6), (-11.6, 790), (-7, 790)], [(-24, 773), (-22.4, 770.6), (-19.4, 770.6), (-19.4, 790), (-24, 790)]): liggend_150(g, P, 70, 493)
    # de stijl vooraan, met het zijaanzicht van de plaat als omtrek
    zij = lambda: [(0, 565), (0, 604), (-2, 609), (-7, 614), (-7, 674), *[(m+15.5*math.cos(w), 687-15.5*math.sin(w)) for w in (math.radians(a) for a in range(56, -57, -14))], (-7, 700), (-7, 758), (-2, 762), (0, 767), (0, 790)]; liggend_150(g, spie_(zij()), 88, 108); kap_155(g, 98, m, 10, 15.5, [(4, 828), (4, 796), (0, 790.02)])
    kop = lambda x, h: VEEG([(x-h, 535), (x+h, 535), (x+h, 566), (x+h-1.2, 566), (x+h-1.4, 558), *[(x+(h-1.4)*math.cos(w), 555+11*math.sin(w)) for w in (math.radians(a) for a in range(20, 170, 20))], (x-h+1.4, 558), (x-h+1.2, 566), (x-h, 566)]); hout_150(g, kop(97.6, 11.6), -.02, 3.4); hout_150(g, box(86.6, 535, 108.6, 565.4), -33.6, 1.4); [liggend_150(g, [(m+a-98, b) for a, b in list(kop(98, 18.4).exterior.coords)[:-1]], x0, x1) for x0, x1 in ((86, 88), (108, 109.2))]
    hout_150(g, lelie_155(97.6, 549).intersection(box(87, 536, 108.4, 566)), 3.38, 4.8); dak = [(0, 535), (1, 534), (2.4, 531), (4, 529.8), (7.6, 529), (7.6, 526), (-11.5, 520)]; kap_155(g, 97.6, m, 11.6, 18.4, dak)
    # de tweede stijl staat achter de regels
    staand_150(g, [(456, -31), (456, -22), (459, -19.2), (472, -19.2), (475, -22), (475, -31)], 603.2, 827.9); [hout_150(g, box(456, a, 475, b), -31, -19) for a, b in ((604, 612), (678, 696), (762, 789.8), (807.6, 828))]
    # het vlechtwerk: de schoren zijn half in elkaar gelaten, de korte einden zijn afgerond
    F = box(108.2, 603.2, 493, 770.4); laag = [[], []]; rond_ = lambda x0, y0, x1, y1, e: unary_union([box(x0, y0, x1, y1), *[Point(p).buffer(5.6, 8) for p in e]])
    S = [[streep_155([(c-s*100, 687-100), (c+s*100, 687+100)], 5.2) for s in (1, -1)] for c in (192, 372)]; schoor = unary_union([q for p in S for q in p]).intersection(unary_union([box(108.2, 603.2, 277, 770.4), box(289, 603.2, 456, 770.4)]))
    for c in (192, 372):
        a, b = [q.intersection(box(c-(83.8 if c < 300 else 83), 603.2, c+(85 if c < 300 else 84), 770.4)) for q in S[c > 300]]; x = a.intersection(b); laag[0] += [a, b.difference(x)]; laag[1] += [b, a.difference(x)]
    midden = box(277, 603.2, 289, 770.4); H_ = [rond_(108.2, 681.4, 154, 692.6, [(154.4, 687)]), rond_(230, 681.4, 334, 692.6, [(229.6, 687), (334.4, 687)]), rond_(408, 681.4, 493, 692.6, [(407.6, 687)])]; V_ = [rond_(c-5.6, *(y0, c+5.6, y1), [(c, e)]) for c in (192, 371.6) for y0, y1, e in ((603.2, 650.4, 650.4), (723.6, 770.4, 723.6))]
    dwars = [d for c in (192, 372) for y in (641.6, 734) for d in delen(box(c-62, y-5.4, c+62, y+5.4).difference(schoor)) if d.contains(Point(c, y))]; staan = [d for c in (192, 372) for s in (1, -1) for x in (c+s*46,) for d in delen(box(x-5.4, 620, x+5.4, 754).difference(schoor)) if d.contains(Point(x, 687))]
    laag[0] += [*dwars, *[v.difference(unary_union(dwars)) for v in V_], *[h.difference(midden) for h in H_], *[v.difference(unary_union(H_)) for v in staan], midden]; laag[1] += [*V_, *[d.difference(unary_union(V_)) for d in dwars], *staan, *[h.difference(unary_union(staan)) for h in H_], midden.difference(H_[1])]
    for z, L in enumerate(laag): [hout_150(g, d, -15.5-3.5*z, -12-3.5*z, heel=not d.interiors) for v in L for d in delen(v.intersection(F).buffer(-.1, join_style=2).buffer(.1, join_style=2)) if d.area > 3]
    [nagel_150(g, x, y, 1.7, -12) for x, y in [(c, y) for c in (192, 372) for y in (641.6, 687, 734)]+[(c+s*46, 687) for c in (192, 372) for s in (1, -1)]+[(283, 687)]]; [nagel_150(g, x, y, 5, u) for x, y, u in ((98, 604, 0), (98, 687, 0), (98, 771, 0), (466, 603, -5), (466, 687, -12), (466, 772, -7))]
    # het zijaanzicht met de doorgesneden regels
    c = 553.5; Q = lambda P: VEEG([(c+u-m, y) for u, y in P]); hout_150(g, Q(spie_(zij())), -20, 0); kap_155(g, c, -10, 15.5, 10, [(4.6, 828), (4.6, 796), (0, 790.02)]); hout_150(g, kop(c, 18.4), 0, 3); hout_150(g, box(c-17.8, 535, c+17.8, 565.4), -21.6, 1); hout_150(g, lelie_155(c, 549.4), 2.98, 4.4); kap_155(g, c, -10, 18.4, 11.6, dak)
    for P in ([(m, 570), *Z], [(-5, 584.02), (-5, 603)], [(-8, 790.4), (-3, 796), (-3, 809)]): snede_154(g, Q(spie_(P)), 13, 13)
    for s in (1, -1): snede_154(g, VEEG([(c+s*3.4, 771), (c+s*7, 771), (c+s*9.2, 774), (c+s*9.2, 790.2), (c+s*3.4, 790.2)]), 13, 13)
    for x0, x1 in ((c-3.5, c-.05), (c+.05, c+3.5)): hout_150(g, box(x0, 598, x1, 778), 0, 9)


def fig_4(g):
    L, R = 615., 1020.; regel_155(g, L, R, [(-8, 567.4), (12, 573), (14, 575), (14, 577), (9, 581), (6, 586), (6, 588), (9, 589), (9, 593.6)], -34); regel_155(g, L, R, [(-13, 593.8), (-9, 594), (-9, 603.6), (-11.6, 606.8)], -26); as_ = 681.
    for c in (722.6, 934.6):
        # de stijl met zijn puntig afgeschuinde voet, ervoor geplaatst
        w = 17; hout_150(g, VEEG([(c-w, 594), (c+w, 594), (c+w, 806), (c+5, 823), (c, 828), (c-5, 823), (c-w, 806)]), -28, 2); [schuinkant_150(g, VEEG([(c+s*w, 806), (c+s*5, 823), (c, 828), (c+s*w, 828)]), (c+s*w, 806), (s*.817, .577), -28, 2, .8) for s in (1, -1)]
        balk_155(g, (c, 606.9), (c, 754.8), 62, -23, -13, 2.4, [(3, 145)])
        # schuine latten: de voorste liggen over de achterste en eindigen in een punt
        for s in (1, -1):
            for t in (1, -1):
                X, Y = lambda d: c+s*d, lambda e: as_+t*e; K = box(min(X(31.02), X(107)), 606.9, max(X(31.02), X(107)), 754.8).intersection(box(L, 0, R, 999)); e = (X(81.4), Y(24)); balk_155(g, (X(103.6), Y(80.6)), (X(23), Y(0)), 13, -23, -18.05, knip=K)
                v = unary_union([VEEG([(X(25.6), Y(70.6)), (X(76.8), Y(19.4)), (X(86), Y(28.6)), (X(34.8), Y(79.8))]), box(e[0]-6, e[1]-6, e[0]+6, e[1]+6)]).intersection(K); punt = VEEG([(e[0]+s*6.02, e[1]+t*6.02), (e[0]+s*6.02, e[1]-t*6.02), (e[0]-s*6.02, e[1]-t*6.02)]).intersection(K)
                [hout_150(g, d, -18, -13, heel=1) for d in delen(v.difference(punt)) if d.area > 4]; schuinkant_150(g, punt, e, (s*math.sqrt(.5), -t*math.sqrt(.5)), -18, -13, .5)
    N = [L, 691.4, 753.8, 903.4, 965.8, R]
    for y, h, u in ((761.4, 13, -13), (792, 14, -13)): balk_155(g, (L, y), (R, y), h, -25, u, 3, [(-9, 76), (139, 288), (351, 430)] if y < 780 else [(-9, 80), (135, 292), (347, 430)], None, None, None, (1,))


def fig_5(g):
    L, R, m = 72., 514.4, 1016.4; spie_ = lambda P: [*P, *[(-u, y) for u, y in P[::-1]]]; hand = spie_([(12, 898.2), (17, 899.4), (20.4, 904.6), (17.4, 906), (14, 909), (12.6, 912), (10, 913.4)]); liggend_150(g, hand, L, R); liggend_150(g, spie_([(9.4, 913.42), (9.4, 920)]), L, R); liggend_150(g, spie_([(7.4, 1111), (9, 1113), (9, 1119), (7.4, 1121)]), L, 504.8); hout_150(g, box(505, 920.02, R, 1128), -9.4, 9.4); [hout_150(g, box(a, 1121.02, b, 1128), -9, 9) for a, b in ((81, 100), (239, 258), (400, 416.4))]
    N = [90+78.6*i for i in range(6)]; K = box(L, 920.02, 504.98, 1110.98); schoor = []
    for x in (*N[::2], N[5]+78.6): schoor += [streep_155([(x-s*92, m+t*78.6-92), (x+s*92, m+t*78.6+92)], 5.1) for s in (1, -1) for t in (1, -1)]
    knop = [(x, m+s*78.6) for x in N[::2] for s in (1, -1)]+[(x, m) for x in N[1::2]]; schijf = unary_union([Point(p).buffer(9.6, 12) for p in knop]); S = unary_union(schoor); [hout_150(g, d, -5, 5, heel=1) for d in delen(S.intersection(K).difference(schijf)) if d.area > 6]
    for d in delen(box(L, 956.6, 504.98, 966).union(box(L, 1066.8, 504.98, 1076.2)).difference(S.buffer(.04)).difference(schijf)):
        if d.area < 12: continue
        rand = box(L, 962.6, R, 966.1).union(box(L, 1066.7, R, 1070.2)); hout_150(g, d.difference(rand), -8.4, 8.4)
        for q in delen(d.intersection(rand)): t = 1 if q.centroid.y < m else -1; schuinkant_150(g, q, (L, m-t*53.8), (0, t), -8.4, 8.4)
    for x in (144, 192.6, 303, 351, 460):
        for d in delen(box(x-4.8, 966.04, x+4.8, 1066.76).difference(S.buffer(.04))):
            if d.area > 12: hout_150(g, d, -5, 5)
    for x, y in knop: g.knop(x, y, 10.6, [(0, 14), (.8, 15.4), (2.2, 15.2), (3.6, 12), (5, 10), (6.4, 10.4), (7.4, 13), (8.8, 14.4), (10.6, 14.8)], 0, HOUT, 5)
    # de achtkante vakken met een uitgezaagde plank om een gedraaide naaf
    klok = [(10, 23.4), (8.2, 35.2), (12, 37), (22.5, 37.8), (33, 37), (36.8, 35.2), (35, 23.4), (31, 24.4), (27.4, 26.6), (22.5, 27.2), (17.6, 26.6), (14, 24.4)]
    for x in N[::2]:
        A = [d for d in delen(box(x-49.6, 966.04, x+50.2, 1066.76).difference(S.buffer(.04))) if d.contains(Point(x, m+30))][0].simplify(.05); G = box(L, 0, 999, 9999); gat = unary_union([pool_155(x, m, klok, 45*i) for i in range(8)]); hout_150(g, A.buffer(.02).difference(gat).intersection(G), -2.6, 2.6)
        for z in (-1, 1): [hout_150(g, d, *sorted((z*2.58, z*u))) for a, b, u in ((0, 3.4, 5), (3.4, 6.2, 3.8)) for d in delen((A.buffer(-a, join_style=2) if a else A).difference(A.buffer(-b, join_style=2)).intersection(G))]
        [nagel_150(g, x+40*math.sin(math.pi/4*i), m-40*math.cos(math.pi/4*i), 1.5, 2.6) for i in range(8) if x+40*math.sin(math.pi/4*i) > L+2]; g.knop(x, m, 17.2, [(0, 7), (.6, 9.4), (2.6, 9.6), (3.4, 7.4), (4.6, 5.2), (6.4, 4.8), (7.4, 7.4), (9.4, 9.6), (11.4, 10.4), (12.4, 9.8), (13.4, 11), (17.2, 11.6)], 0, HOUT, 3)
    # de doorsnede rechts
    c = 561.; Q = lambda P: VEEG([(c+u, y) for u, y in P]); snede_154(g, Q(hand), 12, 26); snede_154(g, box(c-9.2, 913.5, c+9.4, 920), 12, 26); hout_150(g, box(c-9.4, 920.2, c+9.4, 1128), -14, -4)
    for y in (939, 1095.4): half = [(5.02, y-11), (15, y-11), (15.6, y-9.6), (12, y-7), (10, y-4.6), (13, y-3), (14.6, y), (13, y+3), (10, y+4.6), (12, y+7), (15.6, y+9.6), (15, y+11), (5.02, y+11)]; snede_154(g, box(c-5, y-11, c+5, y+11), 12, 24); [snede_154(g, Q([(s*u, b) for u, b in half]), 12, 24) for s in (1, -1)]
    for a, b in ((956, 966), (1077, 1067)): snede_154(g, Q(spie_([(8.4, a), (8.4, (a+b*2)/3), (5, b)])), 12, 24)
    for a, b in ((966.04, 998.9), (1034.1, 1066.9)): snede_154(g, box(c-2.6, a, c+2.6, b), 12, 14); [hout_150(g, box(x0, a, x1, b), -2, 6) for x0, x1 in ((c-5, c-2.62), (c+2.62, c+5))]
    snede_154(g, Q(spie_([(9.4, 999), (9.6, 1001.6), (7, 1003), (5, 1005.6), (8, 1008), (9.6, 1011), (11.4, 1016.4), (9.6, 1022), (8, 1025), (5, 1027.4), (7, 1030), (9.6, 1031.4), (9.4, 1034)])), 12, 24); snede_154(g, Q(spie_([(7.4, 1112), (9, 1114), (9, 1120), (7.4, 1122)])), 12, 24)


def schijf_155(g, x, y, K, u=0.):
    """Fig. 6: een schijf met een verdiept hart, twee parelranden en een vierpas die er doorheen gaat; K is de begrenzing."""
    for R, r, a in ((37, 35, -1.4), (35, 23, 0), (23, 19.6, -5), (19.6, 16, -4), (16, 12, -5.4)): [hout_150(g, d, u-11, u+a) for d in delen(ring_155(x, y, R, r).intersection(K))]
    [hout_150(g, d, u-11, u-6.4) for d in delen(ring_155(x, y, 12).difference(kruisgat_154(x, y, 4.6, 2.9, 2.2)).intersection(K))]
    for r, n, b in ((17.8, 26, -4), (14, 20, -5.4)): [hout_150(g, d, u+b-.02, u+b+1) for i in range(n) for d in [Point(x+r*math.cos(2*math.pi*i/n), y+r*math.sin(2*math.pi*i/n)).buffer(1., 2)] if K.contains(d)]


def fig_6(g):
    L, R, a, b = 747., 991., 941., 1102.; balk_155(g, (704.4, 862), (704.4, 1066), 48, -34, 14, 6.6, [(-9, 160)]); kap_155(g, 704.4, -10, 24, 24, [(8.4, 1075), (8.4, 1071.6), (6.6, 1070.6), (4.6, 1068), (4, 1066.02)], BLOK); g.vlak((670, 1075.02, 738, 1129), 24, 68, BLOK)
    regel_155(g, 728.6, R, [(-4, 908.6), (11, 912.4), (11, 917), (4, 920.4), (4, 924), (6, 925), (6, 938), (3, a)], -20); balk_155(g, (737.7, a+.02), (737.7, 1129), 18.4, -16, 0, 3, [(4, 156)], None, None, None, (-1,)); regel_155(g, L+.02, R, [(-1.4, b), (0, 1104), (0, 1119), (-2, 1121)], -14); [hout_150(g, box(*v), -13, -1) for v in ((747.02, 1121.02, 762, 1129), (893, 1121.02, 926, 1129))]
    K = box(L+.02, a+.02, R, b-.02); C = [(828.6, 1021.6), (747.6, 940.4), (909.8, 940.4), (747.6, 1102.6), (909.8, 1102.6), (991, 1021.6)]; D = unary_union([Point(p).buffer(36.4, 16) for p in C]); [schijf_155(g, x, y, K) for x, y in C]
    for i, j in ((0, 1), (0, 2), (0, 3), (0, 4), (5, 2), (5, 4)): p, q = C[i], C[j]; balk_155(g, p, q, 16.4, -10, -1.4, 3, None, None, K, D)


def fig_7(g):
    # de hoofdstijl met kap en voet
    balk_155(g, (95.8, 1216), (95.8, 1412.4), 51.4, -38, 12, 6, [(4, 184)]); lijst = [(0, 1216), (2.6, 1215), (2.6, 1211), (0, 1210), (0, 1197), (2, 1196), (2, 1193), (4, 1190), (8.6, 1187.6), (9, 1180), (12.6, 1177.4), (12.4, 1175), (0, 1172.6)]; kap_155(g, 96, -13, 25.6, 25, [(o, y) for o, y in lijst]); kap_155(g, 93.6, -13, 23.6, 25, [(6.8, 1456), (6.8, 1417.6), (4, 1413), (1, 1412)]); hout_150(g, box(71, 1168, 122.4, 1172.8), -38, 12)
    regel_155(g, 121.8, 541, [(-12, 1172.4), *[(u, y) for u, y in lijst[::-1]]], -24); X = [(241.4, 259.6), (379, 397.6), (518, 534.6)]; V = [(121.8, 241.4), (259.6, 379), (397.6, 518)]
    for a, b in X:
        c, h = (a+b)/2, (b-a)/2; balk_155(g, (c, 1216.02), (c, 1436), b-a, -24, 0, 3, [(3, 43), (62, 180), (198, 217)]); hout_150(g, VEEG([(c-h, 1436.02), (c+h, 1436.02), (c+h, 1440), (c+h-1, 1444), (c+h-2.6, 1446.6), (c+h-1.6, 1449), (c+h-3.4, 1452), (c+h-4, 1456), (c-h+4, 1456), (c-h+3.4, 1452), (c-h+1.6, 1449), (c-h+2.6, 1446.6), (c-h+1, 1444), (c-h, 1440)]), -24, 0)
    bits = [[(157, 1305), (160, 1302.5), (167, 1302), (165, 1307), (162, 1309.5), (158.5, 1308.5)], [(136, 1301.6), (139, 1303.6), (143, 1306), (141, 1309), (137.6, 1310), (136.4, 1306)], [(149, 1312), (152, 1311.6), (153.6, 1314), (153.4, 1318), (150.6, 1320.4), (149.6, 1318)], [(148.6, 1290.6), (159, 1290.6), (156, 1293.4), (153, 1296.6), (151, 1293)], [(160, 1316), (165.6, 1315.6), (164, 1318.4), (161.4, 1320.8), (159.6, 1319)], [(135.6, 1290.6), (143.6, 1290.6), (141, 1293), (138.6, 1294), (138, 1298), (136, 1297)], [(136, 1315), (138, 1319), (142, 1319.8), (147, 1320), (145, 1322.4), (137, 1322)], [(161.4, 1290.6), (171, 1290.6), (168.6, 1293), (167.6, 1299), (165, 1296), (164, 1293)]]
    schuin = [(0, -1), (1, -1), (1.6, -2.4), (8.4, -7.6), (9.4, -8), (10, -9)]
    for x0, x1 in V:
        a, b, c = x0+.02, x1-.02, (x0+x1)/2-.4
        for y0, y1 in ((1262, 1275.4), (1398.6, 1411)): balk_155(g, (a, (y0+y1)/2), (b, (y0+y1)/2), y1-y0, -24, 0, 1.6, [(2, b-a-2)])
        rand_(g, box(a, 1216.02, b, 1261.98), schuin, 0, 1, HOUT, 16); gat = unary_union([*[Point(c+s*37.6, 1238.4).buffer(10.6, 14) for s in (1, -1)], box(c-23, 1228.4, c+23, 1248.4), box(c-29, 1234.4, c+29, 1242.6)]); hout_150(g, box(a+9.6, 1225.6, b-9.6, 1252.4).difference(gat), -15.98, -9)
        # vier kleine uitgezaagde planken om een gedraaide naaf
        m = 1337.; hout_150(g, unary_union([box(c-3, 1275.42, c+3, 1398.58), box(a, m-3, b, m+3)]).difference(ring_155(c, m, 16)), -22, -1.4)
        for s in (1, -1):
            for t in (1, -1):
                q = box(*((c+3.02, m+3.02, b, 1398.58) if s > 0 and t > 0 else (c+3.02, 1275.42, b, m-3.02) if s > 0 else (a, m+3.02, c-3.02, 1398.58) if t > 0 else (a, 1275.42, c-3.02, m-3.02))); q = q.difference(ring_155(c, m, 16)); rand_(g, gaaf_153(q.exterior, 7.2), [(0, -1.4), (1.6, -1.2), (2.4, -3), (6, -7), (7, -9)], 0, 1, HOUT, 16)
                O = lambda x, y: (c-s*(x-181), m-t*(y-1336.4)); blad_ = Polygon(unary_union([Point(O(x, y)).buffer(8.4, 8) for x in (144.2, 159.2) for y in (1299.2, 1313)]).exterior); groef = blad_.difference(blad_.buffer(-1)).difference(unary_union([box(O(x, 0)[0]-2, 1262, O(x, 0)[0]+2, 1411) for x in (144.2, 159.2)])); plank = q.buffer(-6.6, join_style=2).difference(unary_union([VEEG([O(*e) for e in p]) for p in bits])); hout_150(g, plank, -15.98, -10.4); hout_150(g, plank.difference(groef), -10.4, -9)
        g.knop(c, m, 16.4, [(0, -2), (.5, .4), (2.8, 1), (3.6, -1.4), (4.8, -1.6), (5.6, .6), (7.4, .8), (8.2, -1.6), (9.4, -1.8), (10.2, .4), (11.6, .6), (12.2, 2), (16.4, 2.6)], 0, HOUT, 22)
        # de hangende plank tussen de poten
        o = box(a, 1411.02, b, 1450).difference(unary_union([*[v for s in (1, -1) for v in (Point(c+s*37.4, 1436).buffer(11, 14), VEEG([(c+s*48.4, 1436), (c+s*50, 1444), (c+s*54, 1446), (c+s*56, 1451), (c+s*26.4, 1451), (c+s*26.4, 1436)]), VEEG([(c+s*27.6, 1432), (c+s*24.6, 1434.6), (c+s*21, 1429.8), (c+s*20, 1451), (c+s*30, 1451)]))], box(c-21.4, 1429.8, c+21.4, 1451)])); [hout_150(g, d, -15.98, -9) for d in delen(o) if d.area > 4]
        for p, n, v in (((c, 1411), (0, 1), VEEG([(a, 1411.02), (b, 1411.02), (b-9, 1420), (a+9, 1420)])), ((a, m), (1, 0), VEEG([(a, 1411.02), (a+9, 1420), (a+9, 1444), (a, 1449)])), ((b, m), (-1, 0), VEEG([(b, 1411.02), (b-9, 1420), (b-9, 1444), (b, 1449)]))): schuinkant_150(g, v, p, n, -9.02, -1, .85)
    # de doorsnede rechts
    c = 563.; k = 10; s_ = lambda P, d=14: snede_154(g, VEEG([*[(c+u, y) for u, y in P], *[(c-u, y) for u, y in P[::-1]]]), k, d); hout_150(g, VEEG([(c-11.8, 1216.2), (c+11.8, 1216.2), (c+11.8, 1440), (c+10, 1446), (c+10, 1449), (c+8, 1456), (c-8, 1456), (c-10, 1449), (c-10, 1446), (c-11.8, 1440)]), -20, -6)
    s_([(1, 1172.4), *[(11.6+u*.8, y) for u, y in lijst[::-1]]], 24); s_([(11.6, 1262), (11.6, 1277.4)]); s_([(11.6, 1399), (11.6, 1412)])
    for y, t in ((1216.2, 1), (1261.9, -1), (1277.5, 1), (1398.9, -1), (1412.1, 1)): s_([(10, y), (9, y+t*2), (4, y+t*8), (3, y+t*9)] if t > 0 else [(3, y-9), (4, y-8), (9, y-2), (10, y)])
    for y0, y1 in ((1225.3, 1229), (1248, 1252.8), (1286.6, 1293), (1297, 1313), (1321, 1326.9), (1347.1, 1353), (1360, 1377), (1381, 1389.8), (1421.2, 1429.6)): s_([(3, y0), (3, y1)])
    s_([(3.2, 1327), (9, 1329), (10.6, 1337), (9, 1345), (3.2, 1347)])


def fig_8(g):
    kap_155(g, 706, -14, 14, 14, [(0, 1177), (2, 1176.6), (2, 1173.4), (.6, 1173), (5, 1169), (7, 1166.4), (9.4, 1166), (9.4, 1158.6), (11.6, 1158), (11.6, 1154.6), (-14, 1150)]); hout_150(g, box(692, 1177.02, 720, 1406.6), -28, 0); kap_155(g, 707.6, -14, 15.4, 15.4, [(4, 1411.4), (.4, 1406.62)]); hout_150(g, box(688.2, 1411.42, 727, 1492), -33.4, 5.4); bies_155(g, box(689.6, 1472, 725.6, 1473), 5.4, HOUT, .5)
    R = 1018.; regel_155(g, 720.02, R, [(-2, 1192), (0, 1192.6), (0, 1200), (-2, 1201), (-5, 1203), (-6, 1205.4), (-4, 1206), (-4, 1208), (-7, 1208.4), (-7, 1216)], -24); regel_155(g, 720.02, R, [(-7, 1399.6), (-7, 1406.6), (-4, 1411.4), (-4, 1412.4)], -24)
    X = [(720.02, 729.4), (782.4, 794.6), (847.2, 859.4), (912, 924.6), (978, 990)]; Y = [(1269.6, 1279.8), (1333.8, 1344.4)]; W = [(a[1], b[0]) for a, b in zip(X, [*X[1:], (R, 0)])]; Z = [(1216.02, 1269.6), (1279.8, 1333.8), (1344.4, 1399.58)]
    for i, (a, b) in enumerate(X): balk_155(g, ((a+b)/2, 1216.02), ((a+b)/2, 1399.58), b-a, -20, -7, 3, [(c-1216+6, d-1216-6) for c, d in Z], None, None, None, (-1,) if i == 0 else (1, -1))
    for a, b in W:
        for c, d in Y: balk_155(g, (a+.02, (c+d)/2), (b-(.02 if b < R else 0), (c+d)/2), d-c, -20, -7, 2.6, [(4, b-a-4 if b < R else 60)])
    # de vullingen van zink: rankwerk in een cirkel en vierkante rozetten
    rank = lijnwerk(B_155, 'rank', (729.6, 1216.6, 781.6, 1269.4), niveau=.5, klein=1.2, sluit=.12, steun=.04); roos = lijnwerk(B_155, 'roos', (795, 1280.4, 846.8, 1333.4), niveau=.5, klein=1.2, sluit=.12, steun=.04)
    K = box(0, 0, R, 9999); nul = lambda D, x, y, dx, dy: [affine_transform(d, [1, 0, 0, 1, dx-x, dy-y]) for d in D]
    for x, y in [(755.6, 1242.8), (885.8, 1242.8), (1016, 1242.8), (756, 1372), (886, 1372), (1016.2, 1372)]:
        v = unary_union([*[d.buffer(0) for d in nul(rank, 755.6, 1243, x, y)], ring_155(x, y, 26.2, 24.4, 20), kader_155(x-26.4, y-27.2, x+26.4, y+27.2, .9)]).intersection(K); [hout_150(g, d, -14.4, -12.6, LOOD) for d in delen(v) if d.area > 1]; [hout_150(g, d, -12.62, -11.4, LOOD) for d in delen(ring_155(x, y, 26, 24.8, 20).intersection(K))]; [hout_150(g, d, -12.62, -11.6, LOOD) for d in delen(v.intersection(ring_155(x, y, 24.4)).buffer(-.8).simplify(.05)) if d.area > 1]
    for x, y in ((820.9, 1306.8), (951.3, 1306.8)):
        v = unary_union([*[d.buffer(0) for d in nul(roos, 820.9, 1306.9, x, y)], kader_155(x-26.6, y-27.2, x+26.6, y+27.2, .9)]); [hout_150(g, d, -14.4, -12.6, LOOD) for d in delen(v) if d.area > 1]; [hout_150(g, d, -12.62, -11.6, LOOD) for d in delen(v.buffer(-.8).simplify(.05)) if d.area > 1]
    # de koppen van de vloerbalken en de vloer
    for a, b in ((811.6, 848.6), (935.4, 972.6)): hout_150(g, box(a, 1453.6, b, 1492), -40, 5); bies_155(g, box(a, 1472, b, 1473), 5, HOUT, .5)
    for a, b in ((662, 689), (726.8, 811.5), (848.7, 935.3), (972.7, 1020)): hout_150(g, box(a, 1456.6, b, 1461.6), -44, -8)


@blad(B_155, 'Leuningen', (-26, 12), 1573)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8): f(g)
