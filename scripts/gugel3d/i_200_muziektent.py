"""Gugel, plaat IV.62: muziektent en Trinkhalle. Een orkestschelp als halve koepel van ribben en beschot achter een open spant tussen twee torentjes,
en een open tent voor het schenken van bronwater met een steile topgevel, van voren, van opzij en in doorsnede, met de platte gronden.

De tent van figuur 2 staat een keer in het model (`tent`): x en y zoals in figuur 2, de uitsprong 0 op de voorkant van de stijlen."""
from i_161_tuinhuis import *
from i_186_buitenhuis import op_diepte, zacht_

B_200 = '234L'
C0, YS, YV = 554.5, 655., 750.                                          # as van de muziektent, geboorte van de bogen, podium
RH, RV, UM = 286., 258., -56.                                           # stralen van de schelp en de uitsprong van haar middelpunt


# ---- De muziektent ----
def boog_200(rx, ry, onder=YV, n=40): return [(C0-rx, onder), *[(C0-rx*math.cos(math.pi*i/n), YS-ry*math.sin(math.pi*i/n)) for i in range(n+1)], (C0+rx, onder)]


def ring_200(g, r0, y0, r1, y1, dik, mat=HOUT, n=44, kier=.35):
    """Een rij delen om de schelp, van straal r0 onder tot r1 boven, met het rechte stuk naar de voorkant."""
    W = [(C0-r0, -7), *[(C0-r0*math.cos(math.pi*i/n), UM-r0*math.sin(math.pi*i/n)) for i in range(n+1)], (C0+r0, -7)]; l = math.hypot(r0-r1, y0-y1); a, b = (y0-y1)/l, (r0-r1)/l; k = kier/2; H = g.H
    P = [(-k*b, H-y0+k*a), (r1-r0+k*b, H-y1-k*a), (r1-r0+k*b+dik*a, H-y1-k*a+dik*b), (-k*b+dik*a, H-y0+k*a+dik*b)]; g.zet(mat, 5, [round(v, 2) for x, u in W for v in (x, -u)], 0, [round(v, 2) for p in P[::-1] for v in p])


def mantel_200(g, dik, m=30, n=44):
    """Het beschot van de schelp aan een stuk: de rechte wand en de koepel, van binnen naar buiten `dik`."""
    M = lambda d: [(d, g.H-YV)]+[((RH+d)*math.cos(math.pi/2*i/m)-RH, g.H-YS+(RV+d)*math.sin(math.pi/2*i/m)) for i in range(m)]+[(.4-RH, g.H-YS+RV+d)]; W = [(C0-RH, -7), *[(C0-RH*math.cos(math.pi*i/n), UM-RH*math.sin(math.pi*i/n)) for i in range(n+1)], (C0+RH, -7)]
    g.zet(HOUT, 5, [round(v, 2) for x, u in W for v in (x, -u)], 0, [round(v, 2) for q in (M(0)+M(dik)[::-1])[::-1] for v in q])


def schelp(g):
    """De orkestschelp: een staande halve cilinder met een halve koepel erop, staande delen op gebogen ribben; buiten ligt zink op de koepel."""
    p = lambda i, d: ((RH+d)*math.cos(math.pi/24*i), YS-(RV+d)*math.sin(math.pi/24*i)); mantel_200(g, 5)
    for i in range(12): ring_200(g, *p(i, 5.6), max(p(i+1, 5.6)[0], .4), p(i+1, 5.6)[1], 1.4, LOOD, 44, .2)
    for y in (YS-17, 536):                                              # de gordingen binnen tegen het beschot
        r = RH*math.sqrt(1-((YS-y)/RV)**2); ring_200(g, r-1.6, y+4.5, r-3.4, y-4.5, 5.4)
    T = [90+180/11*i for i in range(1, 11)]; B_ = lambda d, a1=89: [(RH+d, YV)]+[((RH+d)*math.cos(math.radians(a)), YS-(RV+d)*math.sin(math.radians(a))) for a in range(0, a1, 4)]
    straal(g, C0, lambda h: bk(h, Polygon(B_(.4)+B_(-6)[::-1]), 2.6, -2.6), T, UM)
    # de naden tussen de staande delen: naar de kruin toe worden het er minder
    for k in range(1, 88):
        if k % 8: straal(g, C0, lambda h: bk(h, Polygon(B_(.2, (77, 33, 57, 33)[k % 4])+B_(-.35, (77, 33, 57, 33)[k % 4])[::-1]), .3, -.3, NOTEN, klein=.05), (90+180/88*k,), UM)
        if k % 8: straal(g, C0, lambda h: bk(h, (RH+4.6, YS+1, RH+5.3, YV-.5), .3, -.3, NOTEN, klein=.05), (90+180/88*k,), UM)
    for u in (-17, -27, -37, -47): L = Polygon(boog_200(RH+.2, RV+.2)).difference(Polygon(boog_200(RH-.35, RV-.35, YV+1))); bk(g, L, u+.3, u-.3, NOTEN, klein=.05)
    def rib(h):                                                         # een vakwerkrib aan de buitenkant, naar boven toe smaller
        w = lambda a: max(4.4, 30-a*.62); Q = [(RH+7+w(0), 758)]+[((RH+7+w(a))*math.cos(math.radians(a)), YS-(RV+7+w(a))*math.sin(math.radians(a))) for a in range(0, 85, 4)]; O = B_(10)[:22]; b = LineString(Q).buffer(3.6, cap_style=2, join_style=2); o = LineString([(RH+10, 758), *O[1:]]).buffer(3.2, cap_style=2, join_style=2)
        bk(h, b, 5, -5); bk(h, o, 3.6, -3.6); K = [(RH+10, 752), (RH+10, 700), (RH+10, 655)]+[((RH+10)*math.cos(math.radians(a)), YS-(RV+10)*math.sin(math.radians(a))) for a in range(10, 44, 10)]
        L = [(Q[0][0], 726), (Q[0][0], 678)]+[((RH+7+w(a))*math.cos(math.radians(a)), YS-(RV+7+w(a))*math.sin(math.radians(a))) for a in range(5, 40, 10)]; Z = [q for i in range(6) for q in (K[i], L[i])]
        for e in delen(LineString(Z).buffer(2.4, cap_style=2, join_style=2).difference(b.union(o).buffer(.1))): e.area > 3 and bk(h, e, 2.6, -2.6)
        bk(h, (RH+1, 757.8, RH+44, 790), 9, -9, BAK); bk(h, (RH, 752, RH+46, 757.8), 10, -10, N)
    straal(g, C0, rib, T, UM); romp(g, C0, 16, [(3, 384), [(9, 385), (18, 387), (27, 391)], (27, 395)], LOOD, 0, UM); hals(g, C0, UM, [(4, 385), (3, 380), (6, 376), (5, 372), (1.6, 369), (.4, 360)], LOOD)


def podium(g):
    """Het gemetselde podium met een zandstenen deklijst, het uitgebouwde voorstuk en de zittrappen voor het orkest."""
    n = 30; achter = [(C0+302*math.cos(math.pi*i/n), UM-302*math.sin(math.pi*i/n)) for i in range(n+1)]; V = [(862, -80), (917, -80), (917, 13), (846, 13), (846, 0), (761, 0), (761, 53), (583, 53), (583, 74), (526, 74), (526, 53), (348, 53), (348, 0), (263, 0), (263, 13), (192, 13), (192, -80), (247, -80)]
    V += [p for p in achter[::-1] if p[1] < -84]; K = Polygon(V).buffer(0); vloer_ = lambda q, y0, y1, m: [g.zet(m, 2, round(g.H-y1, 2), round(g.H-y0, 2), [round(w, 2) for x, u in list(d.exterior.coords)[:-1] for w in (x, -u)]) for d in delen(q)]
    ommuring(g, V, [(2, 750), (4, 751), (4, 754), (2.6, 755), (2.6, 757), (0, 759.6)], N); vloer_(K.buffer(-5), 750.4, 759, HOUT); vloer_(K.buffer(-3, join_style=2), 759, 789.6, MORTEL)
    for a, e in zip(V, V[1:]+V[:1]):
        l = math.dist(a, e)
        if l > 40 or a[1] > -60:
            def kant(h, l):
                hoek = min(9, l/2); D = [((0 if j else 0), 760+i*5.9, hoek+(3 if i % 2 else 0), 760+(i+1)*5.9-.5) for i in range(5) for j in (0,)]; D += [(l-b, c, l-a, d) for a, c, b, d in D]
                for d in D: bk(h, d, .8, -5, N)
                l > 24 and stenen_h(h, box(0, 760, l, 789.5).difference(unary_union([box(*d) for d in D]).buffer(.25)), 2.95, 11., 0, 2.4, BAK, .45, 760)
            wandvlak(g, e, a, kant)
        else:
            for i in range(10): wandvlak(g, e, a, lambda h, l: bk(h, (0, 760+i*2.95, l, 760+(i+1)*2.95-.45), 0, -2.6, BAK))
    for i, r in enumerate((222, 167)):                                  # twee verhoogde zittrappen langs de wand
        q = Point(C0, UM).buffer(RH-6.5, quad_segs=24).difference(Point(C0, UM).buffer(r, quad_segs=24)).intersection(box(0, -999, 999, UM)); vloer_(q, 750-(2-i)*9, 750-(1-i)*9 if i == 0 else 750, HOUT)
    for i in range(4): bk(g, (761.4+i*8, 760+i*7.4, 769.2+i*8, 789.6), 44, 1, N)            # de trap naast het voorstuk
    # de borstwering van panelen met een beeldje op elk paaltje
    def paneel_(h, l):
        bk(h, (0, 731, l, 750), 0, -5, HOUT, [box(4, 735.4, l-4, 746.6)]); bk(h, (3.8, 735.2, l-3.8, 746.8), -1.8, -4); bk(h, (-1, 728.6, l+1, 731.4), 1.6, -6.6); bk(h, (0, 747.6, l, 750), 1.6, -6)
    P = [(275, 0), (304, 0)], [(313, 0), (347, 0)], [(351, 51), (527, 51)], [(527, 72), (582, 72)], [(582, 51), (758, 51)], [(796, 0), (804, 0)], [(805, 0), (834, 0)]
    for a, e in P: wandvlak(g, a, e, paneel_)
    wandvlak(g, (349, 2), (349, 49), paneel_)
    for x, u in ((350, 48.5), (527, 48.5), (582, 48.5), (759, 48.5), (527, 69.5), (582, 69.5)):
        bk(g, (x-3.4, 729, x+3.4, 750), u+4, u-4); u < 60 and hals(g, x, u, [(3, 729), (3, 727.4), (1.6, 726), (2.6, 722), (2.2, 719), (1.2, 717.4), (1.9, 715.4), (.6, 713)], HOUT)


STIJL = [((272.5, 652), (303, 653)), ((272.5, 687), (303, 687)), ((298, 541.5), (332.5, 560)), ((316.5, 509.5), (349, 532)), ((395, 432), (415.5, 465)), ((428.5, 412.5), (444, 447.5)), ((533.6, 385), (535, 421))]


def spant_200(g):
    """Het voorspant: twee bogen met gedraaide stijlen en trekstangen ertussen, schoren naar de torentjes en gezaagd werk in de zwikken."""
    for rx, ry, b in ((286.5, 272, 9.6), (246.5, 230, 8)):
        q = LineString(boog_200(rx, ry)).buffer(b/2, cap_style=2); bk(g, q, 0, -9); r = LineString(boog_200(rx+b/2-1.2, ry+b/2-1.2)).buffer(1.2, cap_style=2); bk(g, r, 1.4, -.1); r = LineString(boog_200(rx-b/2+1.2, ry-b/2+1.2)).buffer(1.2, cap_style=2); bk(g, r, 1.4, -.1)
    for s in (1, -1):
        m = lambda p: (p[0] if s > 0 else 2*C0-p[0], p[1]); S = [(m(a), m(e)) for a, e in STIJL]
        for (a, e), (a0, e0) in zip(S, STIJL):
            d = math.dist(a, e); t = lambda f: (a[0]+(e[0]-a[0])*f, a[1]+(e[1]-a[1])*f); w = math.degrees(math.atan2(e[1]-a[1], e[0]-a[0]))
            for f0, f1, r0, r1 in ((.12, .3, 1.1, 2.7), (.3, .4, 2.7, 1.2), (.6, .7, 1.2, 2.7), (.7, .88, 2.7, 1.1)): steel(g, [t(f0), t(f1)], r0, r1, -4.5, 1, HOUT)
            g.knop(*t(.5), 3.6, 'o1.4+1.6 r1.4 k1.4+.8', -4.6, HOUT); steel(g, [t(.38), t(.62)], 1.4, 1.4, -4.5, 1, HOUT)
            for c, k in ((a, 5.6), (e, 4.8)): bk(g, wentel_(box(c[0]-k, c[1]-k, c[0]+k, c[1]+k), w, origin=c), 2.6, -10); g.knop(*c, 2.2, 'o1+1', 2.6, STAAL)
            bk(g, wentel_(box(e[0]+4.6, e[1]-1.8, e[0]+9, e[1]+1.8), w, origin=e), 0, -5)
        V = [((m((272.5, 748)), m((303, 748))), S[1]), (S[1], S[0]), (S[0], S[2]), (S[2], S[3]), (S[3], S[4]), (S[4], S[5]), (S[5], S[6])]
        for (a, e), (c, d) in V:
            for p, q, u in ((a, d, -4), (e, c, -5.6)): steel(g, [p, q], .75, .75, u, 1, STAAL)
            den = (d[0]-a[0])*(c[1]-e[1])-(d[1]-a[1])*(c[0]-e[0]); f = ((e[0]-a[0])*(c[1]-e[1])-(e[1]-a[1])*(c[0]-e[0]))/den; g.knop(a[0]+f*(d[0]-a[0]), a[1]+f*(d[1]-a[1]), 2.6, 'o1+1.4 r.8', -3.6, STAAL)
    (a, e), k = STIJL[6], 2*C0; steel(g, [a, (k-e[0], e[1])], .75, .75, -4, 1, STAAL); steel(g, [e, (k-a[0], a[1])], .75, .75, -5.6, 1, STAAL); g.knop(C0, 403, 2.8, 'o1+1.4 r.8', -3.6, STAAL)


HD = lambda x: 333.5+abs(x-C0)*.526                                       # bovenkant van de grote daklijn


def gesneden(g, naam, vak, vlak, u, doe=None, mat=HOUT, diep=2.8):
    """Snijwerk zoals het getekend is: wat tussen de donkere lijnen ligt staat voor de grond; `doe` zet elk stuk nog op zijn plaats."""
    ink = unary_union(lijnwerk(B_200, naam, vak, klein=.8, sluit=.1))
    for d in delen(vlak.difference(ink).buffer(-.1).buffer(.28)):
        if d.area > 1.8: e = d.simplify(.06); bk(g, doe(e) if doe else e, u, u-diep, mat)


def zwik(g):
    """De zwikken tussen boog, daklijn en toren: een donkere grond met uitgezaagde ranken, medaillons en griffioenen, en de lier in de top."""
    weg = unary_union([band_h([(262, 517), (298, 541.5)], 9), band_h([(280, 484), (316.5, 509.5)], 9)]); boven = Polygon([(263, HD(263)+10), (529, HD(529)+10), (529, 700), (263, 700)]); Q = boven.difference(Polygon(boog_200(290.5, 276))).intersection(box(263, 300, 529, 645)); L = Polygon([(538, HD(538)+10), (C0, HD(C0)+10), (571, HD(571)+10), (571, 377), (538, 377)])
    vakken = [(x, y) for x in range(262, 530, 45) for y in range(341, 646, 45) if Q.intersects(box(x, y, x+45, y+45))]      # in kleine vakken overtrekken gaat veel sneller
    ink = unary_union([d for x, y in vakken for d in lijnwerk(B_200, f'zwik{x}-{y}', (x-.5, y-.5, x+45.5, y+45.5), klein=.8, sluit=.1)]); W = [d for q in [Q.buffer(-1.4).difference(weg.buffer(.8))] for d in delen(q.difference(ink).buffer(-.12).buffer(.3)) if d.area > 2.2]
    for s in (1, -1):
        m = lambda q: q if s > 0 else schaal_(q, -1, 1, origin=(C0, 0))
        bk(g, m(Q), -6, -8, NOTEN)
        for d in W: bk(g, m(d.simplify(.08)), -3.4, -6.2)
        for q in delen(weg): bk(g, m(q), .6, -9); bk(g, m(q.buffer(-2.8, cap_style=2, join_style=2)), 2, .4)
    bk(g, L, -6, -8, NOTEN); gesneden(g, 'lier', (536, 342, 573, 378), L.buffer(-.8), -3.4)


def daken_200(g):
    """De grote daklijnen, die elkaar in de nok kruisen, met het zadeldak tot op de schelp."""
    for s in (1, -1):
        m = lambda x: C0+s*(x-C0); P = [(m(263), HD(263)), (m(C0+22), HD(C0-22)-23.2)]; dx = P[1][0]-P[0][0]; dy = P[1][1]-P[0][1]
        q = Polygon([P[0], P[1], (P[1][0], P[1][1]+10), (P[0][0], P[0][1]+10)]); bk(g, q, 2 if s > 0 else 1.4, -8); bk(g, Polygon([P[0], P[1], (P[1][0], P[1][1]+3.4), (P[0][0], P[0][1]+3.4)]), 5, 1.2)
        d = [(m(263), 8, HD(263)-.6), (C0, 8, HD(C0)-.6), (C0, -66, HD(C0)-.6), (m(263), -66, HD(263)-.6)]; dakschild(g, d, 11, 9, LEI, 'recht', 2.4, buiten=(-s*.4, 0)); opvlak(g, d, lambda k, f: k.vlak([f(p) for p in d], -2.5, 5, HOUT), (-s*.4, 0))
    top = Polygon([(263, HD(263)+6), (C0, HD(C0)+6), (846, HD(846)+6), (846, 646), (263, 646)]).difference(Polygon(boog_200(RH-1, RV-1))); [bk(g, d, -58, -62, HOUT) for d in delen(top)]


def dakje(g, c, top, goot, b, u0, u1, br=10.):
    """Een zadeldakje met de nok naar achteren, met windveren aan beide kanten en een beschot eronder."""
    k = (goot-top)/b
    for s in (-1, 1): d = [(c, u0, top), (c+s*b, u0, goot), (c+s*b, u1, goot), (c, u1, top)]; dakschild(g, d, 9, 8, LEI, 'recht', 2, buiten=(s*.4, 0)); opvlak(g, d, lambda q, f: q.vlak([f(p) for p in d], -2.1, 4.6, HOUT), (s*.4, 0))
    P = [(c-b, goot), (c, top), (c+b, goot)]
    for a, e in ((u0+1.6, u0-1.6), (u1+1.6, u1-1.6)): veer_h(g, P, br*.72, a, e)
    veer_h(g, P, 2.4, u0+3, u0+1.5); bk(g, [(c-5, top+5*k-1.6), (c, top-3), (c+5, top+5*k-1.6), (c+5, top+5*k), (c, top), (c-5, top+5*k)], u0+3.2, u1-2, LOOD)


def rozetraam(h, c, y, r, uit):
    """Een rond raam in een plank met een gedraaide lijst."""
    bk(h, Point(c, y).buffer(r+3.4, quad_segs=10).difference(Point(c, y).buffer(r, quad_segs=10)), uit+3, uit-3); bk(h, Point(c, y).buffer(r+1.2, quad_segs=10).difference(Point(c, y).buffer(r-1.6, quad_segs=10)), uit+4, uit-3); bk(h, Point(c, y).buffer(r, quad_segs=10), uit-2.4, uit-3.4, GLAS)


def torenvlak(h, rijk):
    """Een zijde van een torentje; het nulvlak is de voorkant van de hoekblokken, x = 0 het midden."""
    # voet met hoekpijlers, een nis en een middenband
    q = poort(-10.6, 10.6, 720, 681); bk(h, (-32, 650, 32, 750), -4, -12, N, [q]); bk(h, q.buffer(.3), -13, -16, N); bk(h, (-13.4, 719.6, 13.4, 723), 1, -13, N); h.lijst([(-12.4, 681), *cirkelboog(0, 681, 12.4), (12.4, 681)], 'o2+1.6 r.8', -4, 0, N, 1)
    for s in (-1, 1):
        for y0, y1 in ((692, 750), (650, 682)):
            v = box(min(s*16.4, s*31.8), y0, max(s*16.4, s*31.8), y1); g0 = v.buffer(-3.2, join_style=2); bk(h, v, 0, -10, N, [g0]); bk(h, g0.buffer(.2), -1.8, -9, N)
        bk(h, (min(s*12, s*33), 682, max(s*12, s*33), 692), 1.6, -10, N)
        # stijlen naast het beeld, met een zuiltje op een voetstuk ervoor
        bk(h, (min(s*11.6, s*32), 547, max(s*11.6, s*32), 638), -6, -14); bk(h, (min(s*12.4, s*17), 549, max(s*12.4, s*17), 637), -3.6, -6.2); x = s*25.2; bk(h, (x-6.4, 616, x+6.4, 634), 2, -8); bk(h, (x-8, 612, x+8, 616), 3.6, -8); bk(h, (x-7.6, 634, x+7.6, 638.4), 3.4, -8)
        h.draai(x, 612, 0, [(0, 4.4), (3, 4.4), (5, 2.6), (8, 4.2), (13, 4), (16, 2.4), (18, 3.2), (56, 2.6), (58, 3.6), (60, 2.7), (63, 4), (65, 4)], -2.6, mat=HOUT)
        paal(h, (x, 463), (x, 537), 10.4, 0, -10, 1.6); h.knop(x, 470, 2.6, 'o1+1.2', 0, HOUT); h.knop(x, 478, 2.6, 'o1+1.2', 0, HOUT); bk(h, (x-6.4, 489, x+6.4, 493), 1.6, -8); bk(h, (x-6.4, 529, x+6.4, 537), 1.6, -8)
    bk(h, (-12, 548, 12, 638), -10, -14, NOTEN)
    if not rijk:                                                        # opzij een spiegel met een ruit in plaats van een beeld
        rand_(h, box(-10, 551, 10, 635), leden('o2.4+2'), -9.6, 1, HOUT); bk(h, [(0, 566), (5.4, 593), (0, 620), (-5.4, 593)], -7.6, -10.2)
    ry, rr = (473, 15.6) if rijk else (481, 8.6); bk(h, (-19.6, 463, 19.6, 537), -5, -9, HOUT, [Point(0, ry).buffer(rr-1, quad_segs=10)]); rozetraam(h, 0, ry, rr, -5); bk(h, (-19.6, 515.4, 19.6, 518.4), -2, -5.2); bk(h, (-19.6, 494.4, 19.6, 497), -2, -5.2)
    for a, e, u in (((-19.6, 497), (19.6, 515.4), -1.8), ((-19.6, 515.4), (19.6, 497), -2.6)): bk(h, band_h([a, e], 4.4).intersection(box(-19.6, 497.1, 19.6, 515.3)), u, -5.2)
    for s in () if rijk else (-1, 1):
        steel(h, [(s*(9-5.4*(1-i/26)*math.cos(i*.42)), 526.6+5.4*(1-i/26)*math.sin(i*.42)) for i in range(22)], 1.3, .7, -4.6, 1, HOUT); steel(h, [(s*2, 533), (s*8, 533.6), (s*15, 531), (s*17.6, 523)], 1.2, .7, -4.6, 1, HOUT)


def torentje(g, c):
    """Een van de twee hoektorentjes: vierkant, op een stenen voet, met een beeld in de voorkant."""
    U = -31.
    for a in (0, 90, 180, 270): wanden(g, c, 38, lambda h: torenvlak(h, a == 0), (a,), U)
    for P, m in (([(35, 638), (38.6, 639), (39.6, 642), (37, 645), (35.4, 650), (30, 650.6)], N), ([(33, 537), (36.4, 538.4), (36.4, 543), (34, 547.4), (28, 547.6)], HOUT), ([(33.4, 746), (35.4, 747), (35.4, 750.4), (30, 750.6)], N)): romp(g, c, 4, P, m, 0, U)
    romp(g, c, 4, [(24, 456), (24, 750)], HOUT, 0, U, 3); romp(g, c, 4, [(32.6, 459), (32.6, 463.4)], HOUT, 0, U)
    for u in (4.4, -64): bk(g, [(c-31, 462), (c, 444.6), (c+31, 462)], u, u-4.4, NOTEN)
    dakje(g, c, 441, 471, 51, 17, -78)


def beeld_200(g, naam, x0, x1):
    """Het beeld in de nis van een torentje en het paneel met ranken erboven."""
    gesneden(g, 'beeld'+naam, (x0, 549, x1, 637.6), box(x0+.8, 549.6, x1-.8, 637), 0, diep=8); gesneden(g, 'rank'+naam, (x0-3, 518.6, x1+4, 535.6), box(x0-2, 519.4, x1+3, 535), 5.4, diep=3)


def toptoren(g):
    """Het open torentje op de nok: twee stijlen met een rond raam, voluten en een zadeldakje."""
    for u in (0, -40):
        for s in (-1, 1): x = C0+s*21; paal(g, (x, 283), (x, 384 if not u else 372), 9, u+1.6, u-8, 1.2); g.knop(x, 290, 2.4, 'o1+1.2', u+1.6, HOUT); g.knop(x, 300, 2.4, 'o1+1.2', u+1.6, HOUT)
        bk(g, (C0-16.5, 279, C0+16.5, 343 if u else 341), u-1, u-5, HOUT, [Point(C0, 295).buffer(14, quad_segs=10)]); rozetraam(g, C0, 295, 14.6, u-1); bk(g, (C0-30, 279, C0+30, 284), u+2, u-8); bk(g, [(C0-26, 279.4), (C0, 264), (C0+26, 279.4)], u-1, u-5, NOTEN)
        for s in (-1, 1): bk(g, zacht_(Polygon([(C0+s*26, 296), (C0+s*30, 304), (C0+s*29, 322), (C0+s*36, 336), (C0+s*48, 345), (C0+s*44, HD(C0+44)-1), (C0+s*26, HD(C0+26)-1)]), 1.2), u-1, u-5); [steel(g, [(C0+s*(x+r*(1-i/28)*math.cos(i*.42)), y+r*(1-i/28)*math.sin(i*.42)) for i in range(22)], 1.6, .9, u-.6, 1, HOUT) for x, y, r in ((37, 343, 6), (31, 304, 4))]
    for s in (-1, 1): x = C0+s*21; bk(g, (min(x-s*2, x+s*2), 284, max(x-s*2, x+s*2), 352), -8, -40, HOUT)
    dakje(g, C0, 258, 290, 60, 10, -58)


def fig_1(g):
    schelp(g); podium(g); spant_200(g); zwik(g); daken_200(g); toptoren(g); torentje(g, 230.); torentje(g, 2*C0-230); beeld_200(g, 'L', 217, 243); beeld_200(g, 'R', 868, 893.6)


# ---- De platte grond van de muziektent ----
def fig_1a(g):
    """Links de fundering met de vloerbalken, rechts het podium met de zittrappen, de schelp en de trappen."""
    c, m = 344.6, 954.; ring = lambda r0, r1, a0, a1: Polygon([(c-r0*math.cos(math.radians(a)), m-r0*math.sin(math.radians(a))) for a in np.arange(a0, a1+.1, 3)]+[(c-r1*math.cos(math.radians(a)), m-r1*math.sin(math.radians(a))) for a in np.arange(a1, a0-.1, -3)])
    L = Polygon([(c, m-111), *[(c-111*math.cos(math.radians(a)), m-111*math.sin(math.radians(a))) for a in range(90, -1, -3)], (233, 973), (273, 973), (273, 990), (c, 990)]); R = Polygon([(c, m-111), *[(c+111*math.cos(math.radians(a)), m-111*math.sin(math.radians(a))) for a in range(90, -1, -3)], (456, 976), (420, 976), (420, 992), (355, 992), (355, 999), (c, 999)])
    bk(g, L.buffer(-.2), 1.4, 0, MORTEL); bk(g, R.buffer(-.2), 6, 0, HOUT)
    # links: muurwerk en balken
    M = unary_union([box(210.6, 950, 240, 979.4), box(236, 973, 273, 979), box(267, 976, 273, 996), box(267, 990, 336, 996), box(332.6, 990, c-.2, 1002.6)]).difference(box(216.6, 958.6, 233.4, 971.4)); bk(g, M, 13, 0, BAK); bk(g, M.buffer(-.02), 13.5, 13, N); bk(g, ring(109, 111.6, 2, 90), 13, 0, HOUT)
    for i in range(1, 6):
        a = 180/11*i-.4; bk(g, wentel_(box(c-130, m-4, c-113, m+4), a, origin=(c, m)), 13, 0, BAK)
    for i in range(7):
        a = 8+i*11.4; q = wentel_(box(c-109, m-1.4, c-(67 if i < 6 else 62), m+1.4), a, origin=(c, m)); bk(g, q, 6.6, 1.4, HOUT)
    for y in (948.6, 970): bk(g, (233, y-1.4, 280, y+1.4), 6.6, 1.4, HOUT)
    bk(g, LineString([(278, 936), (282, 928), (316, 890), (324, 889), (c, 889)]).buffer(1.6, cap_style=2, join_style=2), 9, 6.6, HOUT)
    for x in (278, 297.6, 316.6, 336): bk(g, (x-1.6, {278: 938, 297.6: 912, 316.6: 891, 336: 888}[x], x+1.6, 990), 9, 6.7, HOUT)
    bk(g, (278, 933, c, 937), 11, 9.1, HOUT); bk(g, (c-.5, m-110, c+.5, 994), 6.8, 1, NOTEN)
    # rechts: zittrappen, wand, ribben, borstwering, toren en trappen
    for r, u in ((82, 9), (62, 7.6)): q = unary_union([ring(r, 109, 90, 180), box(c+r, m, c+109, 973.6)]); bk(g, q, u if r > 70 else 7.6, 5.9, HOUT)
    bk(g, ring(109, 111.6, 90, 176), 13, 0, HOUT)
    for i in range(1, 6):
        a = 180-180/11*i+.4; q = wentel_(box(c-127, m-3.4, c-112, m+3.4), a, origin=(c, m)); bk(g, q, 6, 0, BAK); bk(g, q.difference(q.buffer(-1, join_style=2)), 8, 5.9, N); bk(g, wentel_(box(c-122.6, m-2, c-118.6, m+2), a, origin=(c, m)), 13, 6, HOUT)
    T = unary_union([box(453, 955, 479.4, 960), box(475, 955, 479.4, 981), box(453, 974, 479.4, 981), box(453, 974, 458, 981)]); bk(g, T, 13, 0, HOUT); bk(g, (453.4, 960, 475, 974), 6, 0, HOUT); bk(g, (452, 951, 467, 955), 13, 0, HOUT)
    for v in ((c+10.6, 991.6, 420, 994.6), (c+10.6, 994.6, c+13.6, 1002), (c, 999.6, c+13.6, 1002.6), (417, 973.6, 453, 977.4)): bk(g, v, 10.6, 0, HOUT)
    for i in range(4): bk(g, (420.2+i*3.6, 977.4, 423.8+i*3.6-.2, 991), 5-i*1.3, 0, N); bk(g, wentel_(box(457.4, 935+i*4, 474, 938.8+i*4), 0), 2+i*1.3, 0, N)
    for i in range(4): bk(g, (217.6, 935+i*3.8, 233, 938.6+i*3.8), 2+i*1.3, 0, N)


# ---- De Trinkhalle ----
C1, X0, XP = 551., 405., 368.                                           # as, buitenkant van de hoekstijl, rand van het dak
DP = -186.                                                              # achterkant
UN, KN = -93., (1277-1107)/112                                          # nok en helling van het dak
Y1, KT = 1128., 149/88                                                  # nok en helling van de topgevel


def dakpunt(u): return 1107+abs(u-UN)*KN


def stijl_200(g, x, u, y0=1290., b=13.):
    """Een hoekstijl met kapiteel, schuine kanten en een voetblok; het hart ligt op diepte u."""
    paal(g, (x, y0), (x, 1479), b, u+b/2, u-b/2, 2.2); romp(g, x, 4, [(b/2+.4, 1319), (b/2+2.4, 1320.6), (b/2+2.4, 1323), (b/2+.6, 1326)], HOUT, 0, u); romp(g, x, 4, [(b/2, 1460), (b/2+1.6, 1462), (b/2+1.6, 1472), (b/2+2.6, 1474), (b/2+2.6, 1479)], HOUT, 0, u)
    for a in (0, 90, 180, 270): wanden(g, x, b/2+1.6, lambda h: rand_(h, box(-4.6, 1463.6, 4.6, 1470.6), leden('o1+.8'), 0, 1, HOUT), (a,), u)


def beschot_200(h, l, X):
    """Een gesloten wand: regels, stijlen op de harten X en staande delen ertussen."""
    Y = [1276, 1346, 1417, 1474]
    for x in X[1:-1]: bk(h, (x-4.6, 1272, x+4.6, 1479), 0, -8)
    for y in Y: bk(h, (X[0]+(6 if X[0] < 9 else 0), y-4, X[-1]-6, y+4), -.8, -7.4)
    for a, e in zip(X, X[1:]):
        for y0, y1 in zip(Y, Y[1:]):
            n = 4; s = (e-a-9.2)/n
            for i in range(n): bk(h, (a+4.6+i*s+.5, y0+4, a+4.6+(i+1)*s-.5, y1-4), -3 if i % 2 else -4, -6.4)
            for z in (a+4.6, e-6.6): bk(h, (z, y0+4, z+2, y1-4), -2, -6.6)


def spits_boog(x0, x1, onder, r, voet=0.):
    """Een spitsboog tussen x0 en x1 met straal r; geeft het vlak."""
    c = (x0+x1)/2; top = math.sqrt(r*r-(c-x0-r)**2); n = 14; a1 = math.asin(top/r) if c < x0+r else math.pi-math.asin(top/r); L = [(x0+r-r*math.cos(a1*i/n), onder-r*math.sin(a1*i/n)) for i in range(n+1)]; return Polygon([(x0, onder+voet), *L, *[(2*c-x, y) for x, y in L[-2::-1]], (x1, onder+voet)])


def topgevel_200(g, half):
    """De steile topgevel op de voorkant: een plank met een spitsboog, maaswerk en ronde glasruitjes."""
    U = 41.; F = Polygon([(463, 1279), (474.6, 1259), (C1, 1128), (627.4, 1259), (639, 1279)]); O = spits_boog(500, 602, 1270, 87); w = [wentel_(schaal_(Point(C1+s*6.4, 1172.6).buffer(1, quad_segs=6), 3.6, 8.4), s*14, origin=(C1+s*6.4, 1172.6)).union(wentel_(schaal_(Point(C1+s*10.6, 1182).buffer(1, quad_segs=6), 3.4, 7), s*34, origin=(C1+s*10.6, 1182))) for s in (-1, 1)]
    knip = box(0, 0, C1-.02, 2e3) if half else box(0, 0, 2e3, 2e3); T = lambda q: q.intersection(knip)
    bk(g, T(F.difference(unary_union([O, *w, box(500, 1269.9, 602, 1290)]))), U, U-6); P = [(463, 1277), (474.6, 1257), (C1, 1127), (627.4, 1257), (639, 1277)]
    d = LineString(P).buffer(5, cap_style=2, join_style=2).intersection(Polygon([*P, (639, 2e3), (463, 2e3)])); bk(g, T(d), U+3, U-.1); bk(g, T(LineString(P).buffer(2, cap_style=2, join_style=2)), U+5, U-6)
    r = O.difference(O.buffer(-3, join_style=2)).intersection(box(0, 0, 999, 1266)); bk(g, T(r), U+1.6, U-5); A = O.buffer(-2.8, join_style=2)
    ribben = [Polygon([(C1+s*(87-(87+z)*math.cos(math.radians(a))), 1270-(87+z)*math.sin(math.radians(a))) for a in range(0, 50, 3)]+[(C1+s*(87-(87-z)*math.cos(math.radians(a))), 1270-(87-z)*math.sin(math.radians(a))) for a in range(48, -1, -3)]).buffer(0) for s in (1, -1) for z in (2.6,)]; M = unary_union(ribben).intersection(A)
    bk(g, T(M), U, U-5); bk(g, T(unary_union([q.buffer(-1.7) for q in ribben]).intersection(A)), U+1.4, U-.1); bk(g, T(A.buffer(.2)), U-3.4, U-4.2, GLAS)
    for i in range(10):
        for j in range(8):                                              # de ronde ruitjes in hun loden randen
            x, y = 505.6+i*10.1+(5 if j % 2 else 0), 1262-j*9.2; q = Point(x, y).buffer(4.6, quad_segs=4)
            e = T(q.difference(q.buffer(-.7)).intersection(A.difference(M)).buffer(-.15, join_style=2).buffer(.15, join_style=2))
            for d in delen(e): bk(g, d, U-2.6, U-3.6, LOOD, klein=.1)
    bk(g, T(box(494, 1268, 608, 1272)), U+3, U-6); bk(g, T(box(490, 1272, 612, 1279)), U+1, U-6)
    for s in ((-1,) if half else (-1, 1)):
        ink = [d if s < 0 else schaal_(d, -1, 1, origin=(C1, 0)) for d in lijnwerk(B_200, 'hoek2', (471, 1245, 500, 1276.6), klein=1.2)]; vol = F.buffer(-6).difference(O.buffer(4)).intersection(box(0, 1246, 999, 1277))
        for d in ink:
            for e in delen(d.intersection(vol)): e.area > .8 and bk(g, e.simplify(.12), U+.8, U-.2, NOTEN)
        g.knop(C1+s*39, 1224.4, 4.4, 'o1.4+1.6 r1.4 k1.4-1', U, HOUT)
    if not half: g.knop(C1, 1194, 4.4, 'o1.4+1.6 r1.4 k1.4-1', U+1.6, HOUT)
    bk(g, T(box(C1-3.4, 1139, C1+3.4, 1190)), U+1.4, U-.1)


def tent(g, half=0):
    """De tent. Met `half` alleen de linkerhelft tot aan de nok, met de zaagvlakken van de doorsnede in het midden."""
    XR = C1 if half else 2*C1-XP; UA = UN if half else DP-19; s_ = lambda x: 2*C1-x; twee = (lambda doe: doe()) if half else (lambda doe: beide(g, C1, doe)); XE = C1 if half else 2*C1-X0
    if half:                                                            # in de doorsnede loopt onder de vloer een goot met de leiding naar de toonbank
        V = Polygon([(UN, 1479), (4, 1479), (4, 1485.4), (9, 1485.4), (9, 1495), (0, 1495), (0, 1508), (-42, 1508), (-42, 1495), (UN, 1495)]).difference(box(-35, 1478, -7, 1505)); P = Point(-21, 1492).buffer(12.6, quad_segs=8)
        dwars_h(g, C1, lambda h: (bk(h, V, C1-X0+6, 0, N), bk(h, P.difference(P.buffer(-1.8)), C1-X0+10, .4, STAAL)))
    else:
        for y0, y1, o in ((1485.4, 1495, 9), (1479, 1485.6, 4)): lig(g, X0-o, 2*C1-X0+o, o, DP-o, y0, y1, N)
    lig(g, X0+1, XE-(0 if half else 1), -1, UN if half else DP+1, 1477.4, 1479.2, HOUT)
    # stijlen, schoren en balken
    UU = (-7.,) if half else (-7., DP+7)
    def zij():
        for u in UU:
            stijl_200(g, 412, u)
            for s in (-1, 1): bk(g, band_h([(412+s*3, 1319), (412+s*32, 1289)], 8).intersection(box(300, 1289.8, 600, 1400)).difference(box(405.4, 0, 418.6, 2e3)), u+3.4, u-3.4)
            lig(g, XP+2, 500, u+5, u-5, 1280, 1290)
        for s in (-1, 1): dwars_h(g, 412, lambda h: [bk(h, band_h([(u+t*3, 1319), (u+t*30, 1289)], 8).intersection(box(-300, 1289.8, 300, 1400)).difference(box(u-6.6, 0, u+6.6, 2e3)).intersection(box(UA if half else -999, 0, 99, 2e3)), 3.4, -3.4) for u in UU for t in (s,)])
        lig(g, 407, 417, 17, UA+(0 if half else 2), 1280.4, 1289.6); lig(g, XP+3, XP+11, 17, UA+(0 if half else 2), 1281, 1289.4)
        # de middenstijlen: een bundel van drie, met een kraagstuk onder de topgevel
        for x, u, b in ((485, -7, 12), (480.6, 1.4, 4), (489.4, 1.4, 4), (485, 3.4, 4.6)): paal(g, (x, 1290 if b > 9 else 1330), (x, 1479), b, u+b/2, u-b/2, b*.2)
        romp(g, 485, 4, [(7, 1317), (10, 1319), (10, 1323), (8, 1326), (8.6, 1334), (7, 1337)], HOUT, 0, -3); romp(g, 485, 4, [(7.4, 1398), (9, 1400), (9, 1404), (8, 1407)], HOUT, 0, -3); romp(g, 485, 4, [(8.4, 1462), (10, 1465), (10, 1479)], HOUT, 0, -3)
        bk(g, band_h([(482, 1319), (453, 1289)], 8).intersection(box(300, 1289.8, 479, 1400)), -3.6, -10.4); bk(g, pad('491,1290 520,1290 520,1294 B507,1296,497,1306,494,1319 491,1319'), -3.6, -10.4); g.krul(503, 1297, 4, -3.4, 2.4, 1, 90, HOUT)
        dwars_h(g, 485, lambda h: (bk(h, pad('3,1279 46,1279 46,1284 B32,1288,14,1300,9,1318 3,1318'), 4, -4), bk(h, zacht_(Polygon([(12, 1284), (32, 1284), (14, 1300)]), .8).buffer(-.6), 5.2, -5.2)))
        lig(g, 479.6, 490.4, 46, -14, 1270, 1279); hals(g, 485, 38, [(3.4, 1279), (3.4, 1283), (1, 1286)], HOUT)
        # de lage panelen tussen de stijlen
        bk(g, (418, 1411, 479, 1415.6), 0, -13); bk(g, (418, 1415.4, 479, 1419), -2, -11); bk(g, (418.4, 1418.8, 478.4, 1479), -4, -10, HOUT, [box(424, 1425, 471, 1473)]); K = box(429, 1430, 466, 1468); bk(g, (423.8, 1424.8, 471.2, 1473.2), -6, -9, HOUT, [K]); bk(g, K.buffer(.2), -8, -9, NOTEN)
        for i in range(4):
            x = 434.4+i*8.7; bk(g, zacht_(Polygon([(x-3.6, 1435), (x, 1431), (x+3.6, 1435), (x+3.6, 1463), (x, 1467), (x-3.6, 1463)]), 1), -6, -8.2); bk(g, (x-1.4, 1436, x+1.4, 1462), -5, -6.1)
    twee(zij)
    zijwand_200(g, half); half or beide(g, C1, lambda: zijwand_200(g, 0))
    if not half: wandvlak(g, (2*C1-X0, DP), (X0, DP), lambda h, l: beschot_200(h, l, [7+(l-14)*i/4 for i in range(5)]))
    lig(g, 490, C1 if half else 612, -2, -12, 1280, 1289); schenktafel(g, half); topgevel_200(g, half); daken_tent(g, half)


def zijwand_200(g, half):
    """De linker zijkant: de gesloten wand, de balusters erboven en de geveltop van uitgezaagd hout."""
    l0 = -UN if half else 0.
    def wand(h, l):
        X = [7, 46.5, 93, 139.5, 179]; X = [x for x in X if x >= l0-1]
        beschot_200(h, l, X); bk(h, (X[0], 1268, X[-1], 1272), 1.4, -9)
        for x in X[:-1] if half else X[1:-1]: bk(h, (x-4.4, 1150+abs(x-93)*1.3, x+4.4, 1272), -1, -8)
        for a, e in zip(X, X[1:]):
            for i in range(3):
                x = a+(e-a)*(i+1)/4; y = 1220 if 40 < x < 146 else 1238; h.draai(x, 1268, 0, [(0, 3), (4, 3.6), (9, 1.4), (13, 2.6), (16, 1.2), (1268-y-14, 1.6), (1268-y-11, 2.8), (1268-y-7, 1.3), (1268-y-3, 2.2), (1268-y, 2.4)], -4.5, mat=HOUT)
            m_ = 40 < a+9 < 139; bk(h, (a if a > 8 else 17, 1216.6 if m_ else 1234.6, e if e < 178 else 169, 1220 if m_ else 1238), -1.6, -7.6)
        for s in ((1,) if half else (1, -1)): bk(h, band_h([(93+s*52, 1408), (93+s*85, 1320)], 6).intersection(box(0, 1290, l, 1413)), .8, -.7)
    wandvlak(g, (X0, DP), (X0, 0), wand)
    t = lambda d: 1107+abs(d)*KN; Q = Polygon([(-112, 1279), (0, t(0)), (112, 1279)]); G = unary_union([spits_boog(-43, 43, 1270, 92, 12), *[Polygon([(s*50, 1279), (s*50, 1224), *[(s*(50+32*math.sin(math.radians(a))), 1270-46*math.cos(math.radians(a))) for a in range(0, 91, 9)], (s*82, 1279)]) for s in (-1, 1)]]); S = [wentel_(schaal_(Point(s*4.6, 1140).buffer(1, quad_segs=6), 2.6, 8), s*16, origin=(s*4.6, 1140)) for s in (-1, 1)]
    knip = box(0 if half else -999, 0, 999, 2e3)
    def spits(h):
        bk(h, Q.difference(unary_union([G, *S])).intersection(knip), 0, -5); P = [(-112, 1277), (0, 1107), (112, 1277)]; V = Polygon([*P, (112, 2e3), (-112, 2e3)])
        for b, a, e in ((9, 2.4, -.1), (3.4, 4, 2.3)): bk(h, LineString(P).buffer(b, join_style=2, cap_style=2).intersection(V).intersection(knip), a, e)
        for r in delen(G): bk(h, r.buffer(2.6, join_style=2).difference(r).intersection(Q.buffer(-9)).intersection(knip), 1.4, -.1)
        for s in ((1,) if half else (-1, 1)): h.knop(s*92, 1267, 3.6, 'o1.2+1.4 r1', 0, HOUT); h.knop(s*47, 1206, 3.4, 'o1.2+1.4 r1', 0, HOUT)
        half or bk(h, (-3.4, 1118, 3.4, 1150), 1.6, -.1)
    dwars_h(g, XP+2, lambda h: op_uit(h, UN, spits))


def op_uit(h, x, doe):
    """Schuif een tekening om x = 0 naar het hart x."""
    w = Bouw(); w.X = 9e3; doe(Gevel(w, h.H)); h.b.d.append({'g': w.d, 'm': [1, 0, 0, x, 0, 1, 0, 0, 0, 0, 1, 0]})


def schenktafel(g, half):
    """De toonbank tussen de middenstijlen, met twee velden met gotisch snijwerk, een consolelijst en een urn."""
    P = [(470, -30), (470, 8), (482, 30), (620, 30), (632, 8), (632, -30), (572, -30), (566, -40), (551, -44), (536, -40), (530, -30)]; q = Polygon(P).difference(unary_union([box(478, -14, 492, 5.6), box(610, -14, 624, 5.6)])); q = q.intersection(box(0, -99, C1, 99)) if half else q
    for y0, y1, b in ((1411.4, 1415, 0), (1415, 1418.6, -2.4)):
        for d in delen(q.buffer(b, join_style=2)): g.zet(HOUT, 2, round(g.H-y1, 2), round(g.H-y0, 2), [round(w, 2) for x, u in list(d.exterior.coords)[:-1] for w in (x, -u)])
    XR = C1 if half else 612; bk(g, (490, 1418.4, XR, 1434), 2, -10); bk(g, (490, 1474, XR, 1479), 1, -10); bk(g, (491, 1433.8, XR, 1474.2), -5, -9)
    for a, e in ((492, 547), (555, 610)):
        if half and a > C1: continue
        v = box(a, 1435, e, 1473); ink = unary_union(lijnwerk(B_200, 'veld2', (493, 1435, 547, 1474), klein=.8, sluit=.1)); ink = ink if a < 500 else schaal_(ink, -1, 1, origin=(C1, 0)); bk(g, v.difference(v.buffer(-2.4, join_style=2)), -1.6, -5.2)
        for d in delen(v.buffer(-2.2, join_style=2).difference(ink).buffer(-.1).buffer(.26)): d.area > 2 and bk(g, d.simplify(.14), -2.8, -5.2)
    bk(g, (547, 1434, C1 if half else 555, 1474), 0, -9)
    for x in (494, 541) if half else (494, 541, 561, 608): dwars_h(g, x, lambda h: bk(h, pad('1,1418.6 26,1418.6 26,1421 B15,1423,8,1428,4,1440 1,1440'), 2.4, -2.4))
    for x in (505,) if half else (505, 597): hals(g, x, -26, [(5, 1479), (5, 1476), (3, 1474), (3.6, 1468), (3, 1446), (5, 1443), (3.2, 1440), (5.6, 1436), (3, 1432), (5, 1424), (5.6, 1418)], HOUT)
    if not half:
        hals(g, C1, 6, [(15, 1411.4), (15, 1409), (10, 1407), (5, 1404), (3.4, 1399), (6.6, 1394), (8, 1389), (6, 1384), (7.4, 1381.6), (4, 1380), (2, 1377), (.5, 1374)], BRONS)
        for s in (-1, 1): steel(g, [(C1+s*(12+4.6*(1-i/30)*math.cos(i*.4)), 1387-5.4*(1-i/30)*math.sin(i*.4)) for i in range(24)], 1.2, .6, 6, 1, BRONS); steel(g, [(C1+s*5, 1396), (C1+s*11, 1400), (C1+s*14, 1396), (C1+s*13, 1391)], 1.1, .9, 6, 1, BRONS)


def latten_(g, V, stap=11.6, dik=3., gaten=(), buiten=None, op=-4.):
    """Het open beschot onder een dakvlak: liggende delen met een kier."""
    def doe(q, f):
        v = Polygon([f(p) for p in V]).buffer(0).difference(unary_union([Polygon([f(p) for p in w]).buffer(0) for w in gaten]+[Polygon()])); a, b, c, e = v.bounds
        for i in range(int((e-b)/stap)+1): q.vlak(v.intersection(box(a, b+i*stap+.6, c, b+(i+1)*stap-.6)), op, dik, HOUT)
    opvlak(g, V, doe, buiten)


def daken_tent(g, half):
    """Het zinken dak met roeven, het dakje van de topgevel dat erin loopt, en de ijzeren kammen op de nokken."""
    XR = C1 if half else 2*C1-XP; ND = UN+(Y1-1107)/KN; gat = [[(C1, ND, Y1), (463, 19, 1277), (639, 19, 1277)]]
    for s in ((1,) if half else (1, -1)):
        e = UN+s*112; V = [(XP, UN, 1107), (XR, UN, 1107), (XR, e, 1277), (XP, e, 1277)]; w = ([[(C1, ND, Y1), (463, 19, 1277), (C1, 19, 1277)]] if half else gat) if s > 0 else (); dakschild(g, V, 0, 0, LOOD, 'recht', 1.6, w, (0, s)); latten_(g, [(XP+9, UN+s*8, 1107+8*KN), (XR-(0 if half else 9), UN+s*8, 1107+8*KN), (XR-(0 if half else 9), e, 1277), (XP+9, e, 1277)], gaten=w, buiten=(0, s))
        n = 8 if not half else 4
        for i in range(n+1):
            x = XP+1.6+i*(2*(C1-XP)-3.2)/8; y = 1276.
            if s > 0 and abs(x-C1) < 88: y = Y1+abs(x-C1)*KT
            if not (half and i == n) and y-1107 > 4: stok(g, (x, UN+s*2, 1109), (x, UN+s*(y-1107)/KN, y-.6), 1.7, 1.7, LOOD)
        for a, b in (((XP, 464), (638, XR)) if s > 0 and not half else ((XP, 464),) if s > 0 else ((XP, XR),)): lig(g, a, b, e+s*2.6, e-s*3, 1274, 1280, LOOD); lig(g, a+1, b-1, e-s*1, e-s*4.4, 1279.6, 1286)
        for x in (XP,) if half else (XP, XR):                           # de spuwers op de hoeken
            t = -1 if x < C1 else 1; g.zet(LOOD, 6, x+t*2, round(-e, 1), [0, g.H-1290, 1.6, g.H-1290, 4, g.H-1284, 3, g.H-1278, 4.4, g.H-1272, 1, g.H-1267, 0, g.H-1267])
    for s in ((-1,) if half else (-1, 1)):
        b = lambda x: Y1+abs(x-C1)*KT; V = [(C1, 45, Y1), (C1+s*88, 45, 1277), (C1+s*88, 19, 1277), (C1, ND, Y1)]; dakschild(g, V, 0, 0, LOOD, 'recht', 1.6, (), (s*.5, .1)); latten_(g, [(C1+s*8, 33, Y1+8*KT), (C1+s*88, 33, 1277), (C1+s*88, 19, 1277), (C1+s*8, ND+8*KT/KN, Y1+8*KT)], buiten=(s*.5, .1))
        for u in (22, -12, -46):
            t = (u-ND)/(19-ND); stok(g, (C1+s*1.5, u, Y1+2), (C1+s*88*min(1, t if u < 19 else 1), u, Y1+149*min(1, t if u < 19 else 1)-.6), 1.5, 1.5, LOOD)
    bk(g, [(C1-6, Y1+8), (C1, Y1-3.4), (C1 if half else C1+6, Y1-3.4 if half else Y1+8), (C1, Y1)], 46, ND+2, LOOD); dwars_h(g, XP, lambda h: bk(h, [(UN-6, 1113.6), (UN-1.6, 1104), (UN+1.6, 1104), (UN+6, 1113.6), (UN, 1107)], 0, XP-XR, LOOD))
    lig(g, C1-4, C1 if half else C1+4, 44, ND+6, Y1+7, Y1+17); lig(g, XP+4, XR-(0 if half else 4), UN+4, UN-(0 if half else 4), 1117, 1129)
    # de kammen
    D = lijnwerk(B_200, 'kam2', (382.7, 1074, 405.4, 1106), klein=.6, dik=.1, sluit=.1, cellen=[(22.64*i, 0) for i in range(14)]); KR = [d for d in lijnwerk(B_200, 'kruis2', (358.6, 1052, 385, 1093), klein=.6, dik=.1, sluit=.1) if d.distance(box(371, 1053, 372.2, 1092)) < 1]+[box(370.7, 1092.6, 372.5, 1104)]; m = 382.7+11.32
    def kam_(h, x0, n, y):
        for i in range(n):
            for d in D: bk(h, schuif_(d, x0+i*22.64-m, y-1105.4), .8, -.8, STAAL, klein=.3)
    n = 7 if half else 15; op_diepte(g, UN, lambda h: kam_(h, C1-7*22.64, n, 1105)); dwars_h(g, C1, lambda h: kam_(h, 30-22.64*4, 5, Y1-2.4))
    for x, u, y in ([(XP+3, UN, 1106)]+([] if half else [(2*C1-XP-3, UN, 1106)])+[(C1, 42, Y1-1)]):
        kruisblad(g, x, u, [schuif_(d, x-371.6, y-1103) for d in KR], 1.3)


def zet_m(g, doe, m):
    """Bouw iets in zijn eigen stand en zet het met de matrix m neer."""
    w = Bouw(); w.X = 9e3; doe(Gevel(w, g.H, B_200))
    for e in w.d: g.b.d.append({'g': [e], 'm': list(m)})


def fig_2(g): tent(g)
def fig_2b(g): zet_m(g, tent, [0, -1, 0, 247, 1, 0, 0, -XP, 0, 0, 1, 2])


def fig_2c(g):
    """De doorsnede door het midden, gezien naar de zijwand; het gesneden hout heeft kopse vlakken."""
    def doe(h):
        tent(h, 1); ND = UN+(Y1-1107)/KN; paal(h, (C1-3.2, Y1+17), (C1-3.2, 1280), 6.2, 6.4, -6.4, .8); lig(h, C1-30, C1, -41, -49, Y1+17, 1158)      # de makelaar boven de voorwand en een gording
        def vlak_(k):
            for q in (box(ND+8, Y1+6.6, 44.4, Y1+17.4), box(UN, 1116.6, UN+4.4, 1129.4), box(-12.4, 1279.6, -1.6, 1289.4), box(-10.4, 1418, 2.4, 1434.4), box(-10.4, 1473.6, 1.4, 1479), box(-6.5, Y1+17, 6.5, 1171), box(-6.5, 1217, 6.5, 1254), box(-6.5, 1258, 6.5, 1279.6), box(-49, Y1+17, -41, 1158), box(35, Y1+17, 41, 1164), box(35, 1174, 41, 1190)): bk(k, q, .1, -.5, KOPS)
            for a, e in ((Polygon([(ND+2, Y1+1.7), (45, Y1+1.7), (45, Y1+7), (ND+6, Y1+7)]), KOPS), (Polygon([(-44, 1411.2), (30.2, 1411.2), (30.2, 1415.2), (27.8, 1415.2), (27.8, 1418.8), (-41, 1418.8)]), KOPS)): bk(k, a, .1, -.5, e)
        wandvlak(h, (C1+.1, 0), (C1+.1, -99), lambda k, l: k.b.d.append({'g': (lambda w: (vlak_(Gevel(w, k.H)), w.d)[1])(Bouw()), 'm': [-1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0]}))
    s = 1.03; zet_m(g, doe, [0, s, 0, 859, -s, 0, 0, s*C1, 0, 0, s, (1-s)*(g.H-1107)])      # deze figuur is iets groter getekend


def fig_2a(g):
    """De platte grond van de tent: stijlen, gesloten wanden, de open voorkant en de toonbank."""
    x0, x1, y0, y1 = 652.6, 869.6, 858.6, 998.; af = lambda v, h, o: (bk(g, v, h, o, HOUT), bk(g, g.vorm(v).buffer(-.12), h+.4, h-.2, KOPS)); bk(g, (x0-2, y0-2, x1+2, y1+3), 1.6, 0, N); bk(g, (x0+3, y0+3, x1-3, y1-3), 3, 1.5, NOTEN)
    X = [656.4, 709, 761, 813, 865.8]; Y = [862.4, 895, 930, 963, 994]
    for x in X[1:-1]: af((x-3.6, y0, x+3.6, y0+7.6), 17, 1.5)
    for x in (X[0], X[-1]):
        for y in Y: k = 3.8 if y in (Y[0], Y[-1]) else 3.4; af((x-k, y-k, x+k, y+k), 17, 1.5)
    for a, e in zip(X, X[1:]): af((a+3.4, y0+3, e-3.4, y0+6.4), 13, 2.9); bk(g, (a+3.4, y0+.8, e-3.4, y0+2.4), 9, 1.5, HOUT)
    for a, e in zip(Y, Y[1:]): [af(v, h, 1.5) for v, h in (((x0+3, a+3.4, x0+6.4, e-3.4), 13), ((x0+.8, a+3.4, x0+2.4, e-3.4), 9), ((x1-6.4, a+3.4, x1-3, e-3.4), 13), ((x1-2.4, a+3.4, x1-.8, e-3.4), 9))]
    for a, e in ((660, 703), (819, 862)): bk(g, (a, 991, e, 994), 9.4, 2.9, HOUT); bk(g, (a, 989.6, e, 995.6), 10.8, 9.3, HOUT)
    T = Polygon([(703, 984), (703, 1006), (711, 1016), (811, 1016), (819, 1006), (819, 984), (774.6, 984), *[(761+13.6*math.cos(math.radians(a)), 984-13.6*math.sin(math.radians(a))) for a in range(0, 181, 12)], (747.4, 984)]); Z = [Point(x, y).buffer(r, quad_segs=5) for x in (711, 811) for y, r in ((1001, 4),)]+[box(x-6, 987, x+6, 998) for x in (711, 811)]
    bk(g, T.difference(unary_union(Z).buffer(.2)), 11.4, 9.6, HOUT); bk(g, (717, 990, 805, 995), 9.6, 2.9, HOUT)
    for q in Z: af(q, 17, 1.5)


@blad(B_200, 'Muziektent en Trinkhalle', (-24, 14), 1599)
def _(b, H):
    g = Gevel(b, H, B_200)
    for f in (fig_1, fig_1a, fig_2, fig_2a, fig_2b, fig_2c): f(g)
