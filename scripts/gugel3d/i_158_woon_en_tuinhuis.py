"""Gugel, plaat IV.20: woon- en tuinhuis. Een houten chalet met een pergola, en een tuinhuisje in voor- en zijgevel."""
from i_161_tuinhuis import *

B_158 = '192L'


# ---- Hulpfuncties voor beschotten en gezaagde randen ----
def planken_h(h, v, steek, uit, y0=None, dik=5., groef=2.4, diep=2.6, gaten=(), mat=HOUT):
    """Liggende planken met een open naad: steek is plank plus naad, y0 de onderkant van een naad."""
    q = h.vorm(v)
    for g in gaten: q = q.difference(h.vorm(g))
    a, b, c, e = q.bounds; y = (y0 if y0 is not None else b); y -= math.ceil((y-b)/steek)*steek
    while y < e: bk(h, q.intersection(box(a, y, c, y+steek-groef)), uit, uit-dik, mat); y += steek
    bk(h, q.buffer(-.2, join_style=2), uit-diep, uit-dik-.6, mat)


def delen_h(h, v, b, uit, dik=4., mat=HOUT, naad=.5, rond_=0.):
    """Staande delen in het vlak v; met rond_ eindigen ze van onderen in een halve cirkel."""
    q = h.vorm(v); x0, y0, x1, y1 = q.bounds; n = max(1, round((x1-x0)/b)); s = (x1-x0)/n
    for i in range(n):
        d = box(x0+i*s+naad/2, y0, x0+(i+1)*s-naad/2, y1)
        if rond_: d = box(x0+i*s+naad/2, y0, x0+(i+1)*s-naad/2, y1-s/2+naad).union(Point(x0+(i+.5)*s, y1-s/2+naad).buffer(s/2-naad/2, quad_segs=5))
        bk(h, d.intersection(q), uit, uit-dik, mat)


def schulprand(P, van, r, steek, hart, tot):
    """Een windveer met ronde uitsparingen langs een gevellijn P (voet, top, voet): vol tot `van` onder de lijn, daaronder lobben tot `tot`, met gaten r om de `steek`."""
    vol = Polygon(P+[(P[-1][0], 9e3), (P[0][0], 9e3)]); q = LineString(P).buffer(tot, join_style=2, cap_style=2).intersection(vol); G = []
    for a, e in zip(P, P[1:]):
        l = math.dist(a, e); ux, uy = (e[0]-a[0])/l, (e[1]-a[1])/l; n = int(l/steek); nx, ny = (-uy, ux) if ux > 0 else (uy, -ux)
        G += [Point(a[0]+ux*t+nx*hart, a[1]+uy*t+ny*hart).buffer(r, quad_segs=6) for t in (l/2+(i-(n-1)/2)*steek for i in range(n))]
    return q.difference(unary_union(G))


def gevuld(blad_, naam, vak, **k):
    """De omtrek van een getekend stuk zaagwerk, dicht gemaakt: alles binnen de buitenste lijn."""
    return unary_union([Polygon(d.exterior) for d in lijnwerk(blad_, naam, vak, **k)]).buffer(0)


def naald(g, x, u, y0, y1, w, mat=HOUT):
    """Een gedraaide houten naald op een vierkante nokstijl: y0 is de voet, y1 de punt, w de halve breedte van de dekplaat."""
    h = y0-y1; romp(g, x, 4, [(w*.78, y0-h*.12), (w, y0-h*.07), (w, y0-h*.02), (w*.7, y0)], mat, 0, u)
    hals(g, x, u, [(w*.6, y0-h*.1), (w*.62, y0-h*.16), (w*.5, y0-h*.24), (w*.24, y0-h*.28), (w*.42, y0-h*.33), (w*.2, y0-h*.39), (w*.22, y0-h*.43), (w*.09, y0-h*.8), (w*.09, y0-h*.84)], mat); hals(g, x, u, [(w*.06, y0-h*.84), (w*.55, y0-h*.855), (w*.55, y0-h*.875), (w*.12, y0-h*.89), (w*.14, y0-h*.95), (.1, y1)], mat)


# ---- Fig. 1: het chalet ----
K1, N1, E1 = 1.1, 303., 560.                                            # helling, nok en goot van het hoofddak
UG, UN = 48., 48.-(560.-303.)/1.1                                       # uitsprong van de goot en van de nok
A1, B1_, D1 = 304., 672., -372.                                         # zijwanden en achterwand


def raam_1(h, v, uit, nx=2, ruit=0):
    """Een dubbel raam met een ruit in het glas-in-lood."""
    x0, y0, x1, y1 = v; bk(h, v, uit, uit-10, HOUT, [box(x0+5, y0+5, x1-5, y1-5)]); m = (x0+x1)/2; bk(h, (m-3, y0+5, m+3, y1-5), uit, uit-10)
    for a, e in ((x0+5, m-3), (m+3, x1-5)):
        w = box(a, y0+5, e, y1-5); r = w.buffer(-3.6, join_style=2); bk(h, w, uit-2, uit-8, HOUT, [r]); bk(h, r.buffer(.2), uit-5, uit-6, GLAS); c = (a+e)/2; b0 = y0+(y1-y0)*ruit; t = 8.
        L = [LineString([(c-t, b0), (c, b0-t), (c+t, b0), (c, b0+t), (c-t, b0)]), LineString([(c, y0), (c, b0-t)]), LineString([(c, b0+t), (c, y1)]), LineString([(a, b0), (c-t, b0)]), LineString([(c+t, b0), (e, b0)]), LineString([(a, y0+(y1-y0)*.66), (e, y0+(y1-y0)*.66)])]
        bk(h, unary_union([l.buffer(.6) for l in L]).intersection(r.buffer(.1)), uit-4.4, uit-5.2, LOOD)


def chalet_wand(h, v, uit=0., gaten=()): planken_h(h, v, 16.25, uit, 645.8, 8, 3.6, 3.4, gaten)


def eindgevel(h, l, nok, goot, wand, u=0., raam=1, rij=0):
    """Een kopgevel van het chalet van opzij gezien: l breed, met de nok in het midden, planken, een raam en een spant op het overstek."""
    m = l/2; f = lambda x, p=0.: nok+abs(x-m)*K1+p*math.hypot(1, K1); top = Polygon([(0, 790), (0, f(0, 9)), (m, f(m, 9)), (l, f(0, 9)), (l, 790)]); W = [box(m-48, 640, m+48, 742)]+([box(m-34, 480, m+34, 560)] if raam > 1 else [])
    chalet_wand(h, top, 0, W)
    for w in W: raam_1(h, w.bounds, 2, ruit=.24); a, b, c, e = w.bounds; bk(h, (a-8, e, c+8, e+6), 8, -2); bk(h, (a-8, b-7, c+8, b), 9, -2)
    for a, e in ((0, 13), (l-13, l)): bk(h, (a, f(6, 14), e, 790), 3, -2)
    bk(h, (0, 604, l, 616), 4, -2)
    return f, m


def kilgoten(g, c, nok, k, b, hoofd, mat=LOOD, breed=5.):
    """De twee kilgoten waar een dwarskap het hoofddak ontmoet: langs elke kil een strook lood op beide dakvlakken. Maten als bij de dwarskap zelf."""
    y = nok+k*b
    for s in (-1, 1):
        A, B = (c, hoofd(nok), nok), (c+s*b, hoofd(y), y)
        for d, buiten in (((s*breed, 0, 0), (0, 1)), ((0, breed, 0), (s*.7, .05))):
            P = [A, B, *(tuple(a+e for a, e in zip(p, d)) for p in (B, A))]; opvlak(g, P, lambda q, f: q.vlak(Polygon([f(p) for p in P]).buffer(0), 3.4, .4, mat), buiten)


def kopspant(h, l, nok, voet, u, naald_):
    """Het open spant op de kop van een dak: windveren met schulprand, een nokstijl met naald en een korte trekbalk."""
    m = l/2; f = lambda x, p=0.: nok+abs(x-m)*K1+p*math.hypot(1, K1); s = (voet-nok)/K1; P = [(m-s, f(m-s, 3)), (m, f(m, 3)), (m+s, f(m-s, 3))]
    V = schulprand(P, 4, 6.4, 17.5, 11, 14)
    for q in (box(-9e3, 0, m-.1, 9e3), box(m+.1, 0, 9e3, 9e3)): bk(h, V.intersection(q), u, u-4)
    bk(h, (m-5, naald_, m+5, nok+44), u+3, u-8); h.draai(m, nok+58, 2, 'o5+3 k4-2 r2 k3+2', u-2.5, mat=HOUT); romp(h, m, 4, [(6.5, nok+34), (6.5, nok+38), (5, nok+41)], HOUT, 0, u-2.5); naald(h, m, u-2.5, naald_+.2, naald_-72, 9)
    bk(h, (m-70, nok+76, m+70, nok+86), u-4.4, u-10)


def chalet(g):
    # ---- wanden ----
    deur = box(444, 640, 540, 790); venster_ = box(444, 466, 533, 549)
    chalet_wand(g, [(A1, 790), (A1, 552), (400, 552), (400, 487), (C1, 385+12), (584, 487), (584, 552), (B1_, 552), (B1_, 790)], 0, [deur, venster_])
    for k in (-1, 1): chalet_wand(g, [(C1+k*92, 552), (C1+k*92, 505), (C1+k*124, 541), (C1+k*124, 552)], -8); lig(g, min(C1+k*124, C1+k*127), max(C1+k*124, C1+k*127), 50, -8, 528, 562)
    for x0, x1 in ((A1, 330), (652, B1_)): bk(g, (x0, 552, x1, 790), 3, -2)
    for x0, x1 in ((400, 410), (574, 584)): bk(g, (x0, 498, x1, 580), 3, -2)
    raam_1(g, (444, 466, 533, 549), 3, ruit=.35); bk(g, (438, 459, 539, 466), 8, -1)
    # het bloembalkonnetje
    bk(g, (440, 575, 537, 580), 17, 0); bk(g, (441, 550, 536, 575), 16, 13.6, HOUT, [q for i in range(8) for q in (Point(447+i*11.86, 559).buffer(3.4, quad_segs=5), Polygon([(447+i*11.86, 564), (450+i*11.86, 569), (447+i*11.86, 573.4), (444+i*11.86, 569)]))]); bk(g, (439, 547, 538, 551), 17.4, 12)
    for x in (441, 533): bk(g, (x, 551, x+3, 575), 13.4, 0)
    for x in (456, 521): bk(g, [(x-3, 580), (x+3, 580), (x+3, 597), (x-3, 597)], 5, 0); bk(g, (x-3, 580, x+3, 585), 14, 0)
    # de deur
    bk(g, deur, 3, -8, HOUT, [box(451, 647, 533, 790)])
    for a, e in ((451, 491.6), (492.4, 533)):
        r = box(a+5, 653, e-5, 744); p = box(a+5, 753, e-5, 776); bk(g, (a, 647, e, 789.6), -1, -7, HOUT, [r, p]); bk(g, r.buffer(.2), -4, -5, GLAS); bk(g, unary_union([box(a, y-.9, e, y+.9) for y in (683, 714)]+[box((a+e)/2-.9, 650, (a+e)/2+.9, 745)]).intersection(r.buffer(.1)), -2.4, -4.6); bk(g, p.buffer(.2), -4, -6); bk(g, p.buffer(-3.4, join_style=2), -2.2, -5)
    bk(g, (489.4, 647, 494.6, 789.6), .6, -2); g.knop(497.6, 748, 2.2, 'o1.4+2 r.8', -1, STAAL)
    # de voet: vloer en sokkel
    for v, u0, u1 in (((A1-6, 803, B1_+6, 828), 6, D1-6), ((A1-3, 790, B1_+3, 803.4), 3, D1-3)): bk(g, v, u0, u1, N)
    bk(g, (296, 792, 676, 803.6), 74, 2.8, N); bk(g, (302, 803.4, 670, 828), 70, 5.8, N)
    for i in range(2): bk(g, (392, 803+i*12.6, 582, 828), 96+i*18 if not i else 114, 69.8+i*26, N)
    # ---- de luifel over de stoep ----
    dakschild(g, [(326, 0, 580), (656, 0, 580), (656, 66, 599), (326, 66, 599)], 40, 11, LOOD, dik=2)
    bk(g, (322, 598.4, 660, 604), 68, -.2)
    for u, n in ((66, 0),):
        X = [330+i*17.6 for i in range(19)]; q = box(330, 604, 652, 612).union(unary_union([box(x-3.4, 610, x+3.4, 619).union(Point(x, 619.4).buffer(5, quad_segs=5)) for x in X[:-1] for x in (x+8.8,)])); bk(g, q.difference(unary_union([Point(x, 612.6).buffer(4.6, quad_segs=5) for x in X])), u, u-3)
    bk(g, (322, 626, 660, 634), 63, 53)
    for x in (322, 650): bk(g, (x, 626, x+10, 634), 52.8, 0)
    for x in (324, 401, 577, 654):
        paal(g, (x, 648), (x, 780), 12, 64, 52, 1.6); bk(g, (x-7, 780, x+7, 792), 65, 51); bk(g, (x-6.6, 641, x+6.6, 648), 64.6, 51.4); romp(g, x, 4, [(8, 634), (8, 637), (6.6, 641)], HOUT, 0, 58)
        for s in (-1, 1):
            if 324 <= x+s*20 <= 654: bk(g, pad(f'{x+s*6},634 {x+s*24},634 B{x+s*14},637,{x+s*8},643,{x+s*6},656'), 60, 56)
    for x in (324, 654): dwars_h(g, x, lambda h: [paal(h, (3, 648), (3, 790), 6, 6, -6, 1)])
    # ---- hoofddak ----
    X0, X1 = 236., 748.; s = (UG-UN); insprong = (C1-126, C1+126)
    y_ = lambda u: N1+(u-UN)*K1; ug = lambda y: UN+(y-N1)/K1
    V = [(X0, UN, N1), (X1, UN, N1), (X1, UG, E1), (X0, UG, E1)]
    kil = [(C1, ug(388), 388), (C1+124, ug(525), 525), (C1+124, UG+2, E1+2), (C1-124, UG+2, E1+2), (C1-124, ug(525), 525)]
    dakschild(g, V, 21.5, 11.4, LEI, 'ruit', 5, gaten=[kil], buiten=(0, 1)); dakschild(g, [(X0, UN, N1), (X1, UN, N1), (X1, 2*UN-UG, E1), (X0, 2*UN-UG, E1)], 21.5, 11.4, LEI, 'ruit', 5, buiten=(0, -1))
    dwars_h(g, X1, lambda h: bk(h, [(UN-10, N1+6), (UN-2.4, N1-6.4), (UN+2.4, N1-6.4), (UN+10, N1+6), (UN, N1-3)], X1-X0, 0, LOOD))
    for u, w in ((UG, 1), (2*UN-UG, -1)):
        for a, e in (((X0, C1-125), (C1+125, X1)) if w > 0 else ((X0, X1),)): bk(g, (a, E1, e, E1+5), u+(1 if w > 0 else 6), u-(6 if w > 0 else 1))
    # ---- de dwarskap met het schulpwerk ----
    f = lambda x, p=0.: 385+abs(x-C1)*1.11+p*1.494
    for k in (-1, 1): dakschild(g, [(C1, 56, 385), (C1+k*127, 56, f(C1+127)), (C1+k*127, ug(f(C1+127)), f(C1+127)), (C1, ug(385), 385)], 21.5, 11.4, LEI, 'ruit', 4, buiten=(k*.5, .1))
    bk(g, [(C1-8, 390), (C1-2, 379.6), (C1+2, 379.6), (C1+8, 390), (C1, 382.4)], 56.4, ug(385)+2, LOOD); kilgoten(g, C1, 385, 1.11, 126, ug, breed=6)
    P = [(C1-126, f(C1-126, 3)), (C1, f(C1, 3)), (C1+126, f(C1+126, 3))]; V = schulprand(P, 4, 6.5, 17.4, 11, 15.5)
    for q in (box(0, 0, C1-.1, 999), box(C1+.1, 0, 999, 999)): bk(g, V.intersection(q), 52, 48)
    veer_h(g, P, 5, 55, 51.9)
    bk(g, (C1-5, 372, C1+5, 424), 57, 46); g.draai(C1, 438, 2, 'o5+3 k4-2 r2 k3+2', 51.5, mat=HOUT); naald(g, C1, 51.5, 372, 318, 7)
    for k in (-1, 1):
        x = C1+k*121; bk(g, [(x-5, 524), (x+5, 524), (x+3, 532), (x+6, 541), (x+3, 551), (x+4, 556), (x, 563), (x-4, 556), (x-3, 551), (x-6, 541), (x-3, 532)], 51, 47)
        dwars_h(g, C1+k*84, lambda h: bk(h, pad('0,489 47,489 47,495 B26,498,8,514,4,540 0,540'), 3.5, -3.5))
    # ---- lagere zijvleugel ----
    Z, ZE, ZN = -40., -4., -4.-(604-424)/K1; R1 = 918.; yv = lambda u: 424+(u-ZN)*K1
    raam_ = box(732, 640, 838, 742); chalet_vl = box(B1_-2, 598, R1, 790); i = len(g.b.d)
    def vleugel_(h):
        chalet_wand(h, chalet_vl, 0, [raam_]); raam_1(h, (732, 640, 838, 742), 3, ruit=.22); bk(h, (722, 741, 848, 748), 9, -1); bk(h, [(720, 633), (850, 633), (846, 640), (724, 640)], 11, -1)
        for x in (782, 836): bk(h, (x-3, 748, x+3, 755), 7, 0)
        bk(h, (896, 616, R1, 790), 3, -2); bk(h, (B1_, 610, R1, 618), 5, -1); X = [x for x in range(684, 918, 16)]
        for x in X: bk(h, (x-3.4, 608, x+3.4, 624), 13, 0)
    zet_om(g, [1, 0, 0, 0, 0, 1, 0, 40, 0, 0, 1, 0], vleugel_)
    for v, u0, u1 in (((B1_, 803, R1+6, 828), Z+6, -300), ((B1_, 790, R1+3, 803.4), Z+3, -297)): bk(g, v, u0, u1, N)
    for a, e, bu in ((ZE, 0, 1), (2*ZN-ZE, 0, -1)): dakschild(g, [(B1_+4, ZN, 424), (976, ZN, 424), (976, a, 604), (B1_+4, a, 604)], 21.5, 11.4, LEI, 'ruit', 5, buiten=(0, bu))
    dwars_h(g, 976, lambda h: bk(h, [(ZN-10, 430), (ZN-2.4, 417.6), (ZN+2.4, 417.6), (ZN+10, 430), (ZN, 421)], 976-B1_-4, 0, LOOD)); bk(g, (B1_+4, 604, 976, 609), ZE+1, ZE-6); bk(g, (B1_+4, 604, 976, 609), 2*ZN-ZE+6, 2*ZN-ZE-1)
    # ---- zij- en achtergevels ----
    def links(h, l): eindgevel(h, l, N1, E1, 0, raam=2)
    def rechts_boven(h, l):
        m = l/2; f_ = lambda x, p=0.: N1+abs(x-m)*K1+p*math.hypot(1, K1); chalet_wand(h, [(0, 790), (0, f_(0, 9)), (m, f_(m, 9)), (l, f_(0, 9)), (l, 790)]); bk(h, (0, f_(6, 14), 13, 790), 3, -2); bk(h, (l-13, f_(6, 14), l, 790), 3, -2)
    wandvlak(g, (A1, D1), (A1, 0), links); wandvlak(g, (B1_, 0), (B1_, D1), rechts_boven); wandvlak(g, (R1, Z), (R1, -300), lambda h, l: eindgevel(h, l, 424+0*l, 604, 0))
    def achter(h, l):
        W = [box(60, 640, 150, 742), box(220, 640, 310, 742)]; chalet_wand(h, (0, 552, l, 790), 0, W); [raam_1(h, w.bounds, 2, ruit=.24) for w in W]
        for a in (0, l-13): bk(h, (a, 552, a+13, 790), 3, -2)
    wandvlak(g, (B1_, D1), (A1, D1), achter); wandvlak(g, (R1, -300), (B1_, -300), lambda h, l: chalet_wand(h, (0, 598, l, 790)))
    # de overstekken aan de koppen, met naalden
    wandvlak(g, (X0, 2*UN-UG), (X0, UG), lambda h, l: kopspant(h, l, N1, E1, 0, 277)); wandvlak(g, (X1, UG), (X1, 2*UN-UG), lambda h, l: kopspant(h, l, N1, E1, 0, 277)); wandvlak(g, (976, ZE), (976, 2*ZN-ZE), lambda h, l: kopspant(h, l, 424, 604, 0, 402))
    for x, u, y1 in ((X0+6, 0, 0),):
        for u in (-10, -186, -362): lig(g, X0, A1, u+4, u-4, y_(u if u > UN else 2*UN-u)+8, y_(u if u > UN else 2*UN-u)+16); lig(g, B1_, X1, u+4, u-4, y_(u if u > UN else 2*UN-u)+8, y_(u if u > UN else 2*UN-u)+16)
    # ---- pergola ----
    for u in (54, -70, -194, -318):
        romp(g, 159.5, 4, [(9, 642), (9, 646), (7, 651), (7, 653.6)], HOUT, 0, u); paal(g, (159.5, 653), (159.5, 780), 13, u+6.5, u-6.5, 1.8); bk(g, (151, 780, 168, 792), u+8.5, u-8.5)
        bk(g, [(108, 634), (113, 627), (304, 627), (304, 634), (304, 641), (114, 641)], u+4, u-4)
    for x in (128, 159.5, 200, 245, 288): dwars_h(g, x, lambda h: bk(h, [(-332, 620), (68, 620), (72, 625), (68, 629), (-332, 629)], 3.4, -3.4))
    bk(g, (108, 792, 296, 803), 70, -330, N); bk(g, (124, 803.2, 168, 828), 66, -326, N); bk(g, (167.8, 803.2, 300, 815), 62, -326, N); bk(g, (167.8, 815, 300, 828), 66, -326, N)


C1 = 492.


def fig_1(g): chalet(g)


# ---- Fig. 2 en 3: het tuinhuisje ----
C2, L2, R2, D2 = 315., 184., 446., 266.                                 # hart, wanden en diepte
K2 = .327; N2 = 1049.
dak2 = lambda x, p=0.: N2+abs(x-C2)*K2+p*math.hypot(1, K2)


def kruisveld(h, x0, x1, y0=1165, y1=1281):
    """Een vak met een kruis van schoren; in de driehoeken liggen verhoogde velden."""
    vak = box(x0, y0, x1, y1); d = .13*(x1-x0); A, E = LineString([(x0-d, y1+.13*(y1-y0)), (x1+d, y0-.13*(y1-y0))]), LineString([(x0-d, y0-.13*(y1-y0)), (x1+d, y1+.13*(y1-y0))])
    a = A.buffer(5).intersection(vak); e = E.buffer(5).intersection(vak); bk(h, a, -.6, -8); [bk(h, d_, -.6, -8) for d_ in delen(e.difference(a.buffer(.12)))]
    O = [d_ for d_ in delen(vak.difference(a.union(e))) if d_.area > 20]; bk(h, vak, -4.4, -8, WIT)
    for o in O:
        i = o.buffer(-4.6, join_style=2)
        for q in delen(i): q.area > 10 and bk(h, q, -2.6, -4.6, WIT)
    m = (x0+x1)/2; c = (y0+y1)/2
    for s in (-1, 1): bk(h, unary_union([Point(m+s*15, c-5).buffer(1.9), Point(m+s*16.4, c).buffer(2.4), Point(m+s*15, c+5).buffer(1.9)]), -2.4, -4.6)


def oorlijst(h, c, onder, b=43.):
    """De brede omlijsting met oren om de deur en de ramen, naar de plaat uitgezaagd; `onder` is de voet."""
    H_ = [(b, 1191), (b, 1224), (b-1.6, 1226.4), (b-5, 1227), (b-7.4, 1229.4), (b-7.4, onder-26), (b-7, onder-22), (b-4, onder-16), (b-6, onder-13), (b-2.6, onder-9), (b, onder-6), (b, onder)]
    bk(h, [(c-x, y) for x, y in H_]+[(c+x, y) for x, y in H_[::-1]], .6, -7, HOUT, [box(c-33.4, 1200, c+33.4, onder+9)]); bk(h, (c-b, 1167.4, c+b, 1188.6), -.4, -7); bk(h, (c-b+2.6, 1170, c+b-2.6, 1186), .8, -.6, HOUT, [box(c-b+4, 1171.4, c+b-4, 1184.6)])
    for d in lijnwerk(B_158, 'krul', (277, 1172, 351, 1190), dik=.15): bk(h, schuif_(d, c-315, 0), 1.6, -.6, HOUT, klein=.4)


def lood_ramen(h, v, uit):
    """Twee smalle ramen met een net van lood boven en in het midden."""
    x0, y0, x1, y1 = v; m = (x0+x1)/2; bk(h, v, uit, uit-7, HOUT, [box(x0+3.4, y0+3.4, m-2, y1-3), box(m+2, y0+3.4, x1-3.4, y1-3)])
    for a, e in ((x0+3.4, m-2), (m+2, x1-3.4)):
        w = box(a, y0+3.4, e, y1-3); r = w.buffer(-3.4, join_style=2); bk(h, w, uit-1.4, uit-6, HOUT, [r]); bk(h, r.buffer(.2), uit-4, uit-5, GLAS); p, q, s, t = r.bounds; c = (p+s)/2; k = (s-p)/4; M = q+(t-q)*.5
        L = [LineString([(c+i*k, b0), (c+j*k, b0+2*k)]) for b0 in (q, M-k) for i, j in ((-2, 0), (0, -2), (0, 2), (2, 0))]+[LineString([(c+i*k, q+2*k), (c+i*k, M-k)]) for i in (-1, 1)]+[LineString([(c+i*k, M+k), (c+i*k, t)]) for i in (-1, 0, 1)]
        bk(h, unary_union([l.buffer(.45) for l in L]).intersection(r.buffer(.1)), uit-3.4, uit-4.1, LOOD)


def huiswand(h, l, posten, soort):
    """Een wand van het tuinhuisje: gepotdekselde voet, stijlen, kruisvelden, een deur of raam in het midden en de band met klossen."""
    m = l/2
    for x, b in posten:
        bk(h, (x-b/2, 1161, x+b/2, 1177), 1, -9); bk(h, (x-b/2, 1266, x+b/2, 1282), 1, -9); paal(h, (x, 1177), (x, 1266), b, 1, -9, 2.4)
    X = [(x+b/2, y-c/2) for (x, b), (y, c) in zip(posten, posten[1:])]
    for i, (a, e) in enumerate(X):
        if i != len(X)//2 or soort == 'dicht': kruisveld(h, a, e)
        else:
            oorlijst(h, m, 1283 if soort == 'raam' else 1331); bk(h, box(a, 1165, e, 1283 if soort == 'raam' else 1331).difference(box(m-33, 1200, m+33, 1340)), -5, -8, WIT)
            if soort == 'raam': lood_ramen(h, (m-33.4, 1200, m+33.4, 1281), -1)
            else:
                lood_ramen(h, (m-33.4, 1200, m+33.4, 1291), -1); bk(h, (m-33.4, 1291, m+33.4, 1297), 1.4, -7)
                for s in (-1, 1): p = box(m+s*17-11, 1302, m+s*17+11, 1322); bk(h, box(min(m, m+s*33.4), 1297, max(m, m+s*33.4), 1331).buffer(-.1, join_style=2), -1, -7, HOUT, [p]); bk(h, p.buffer(.1), -4, -6); h.knop(m+s*17, 1312, 6.4, 'o1.4+1.6 r1 k1.4-1.2 r1 k1.6+1.4', -4, HOUT)
    voet = box(-3, 1291, l+3, 1331) if soort != 'deur' else box(-3, 1291, l+3, 1331).difference(box(m-47, 1200, m+47, 1340))
    for q in delen(voet): planken_h(h, q, 9.9, 3, 1299.6, 9, 2.6, 2.6)
    for q in delen(voet.buffer(.01).union(voet)): a, _, e, _ = q.bounds; bk(h, (a, 1282, e, 1286), 6, -4); bk(h, (a, 1286, e, 1291.2), 4, -4)
    bk(h, (-5, 1331, l+5, 1343), 6, -8, N)
    # de band met klossen boven de stijlen en de staande delen daarboven
    bk(h, (-1, 1157, l+1, 1163), 2, -9); bk(h, (-1, 1138, l+1, 1157), -1.6, -9); bk(h, (-4, 1134.6, l+4, 1139.6), 8, -9); n = round(l/37); s = l/n
    for i in range(n+1): x = min(max(i*s, 4), l-4); bk(h, (x-4, 1140, x+4, 1146), 8, -2); bk(h, (x-4, 1147.4, x+4, 1153), 6, -2); bk(h, (x-3, 1146, x+3, 1147.4), 5, -2)
    for i in range(n): bk(h, (i*s+8, 1149, (i+1)*s-8, 1155), .4, -2)


def huisje2(g):
    X = [(6.5, 13), (73.5, 11), (l2-73.5, 11), (l2-6.5, 13)]; Z = [(7, 14), (77.5, 12), (D2-77.5, 12), (D2-7, 14)]
    wandvlak(g, (L2, 0), (R2, 0), lambda h, l: huiswand(h, l, X, 'deur')); wandvlak(g, (R2, 0), (R2, -D2), lambda h, l: huiswand(h, l, Z, 'raam')); wandvlak(g, (L2, -D2), (L2, 0), lambda h, l: huiswand(h, l, Z, 'raam')); wandvlak(g, (R2, -D2), (L2, -D2), lambda h, l: huiswand(h, l, X, 'raam'))
    # de topgevels met staande delen
    def top(h, l):
        m = l/2; f = lambda x, p=0.: N2+abs(x-m)*K2+p*math.hypot(1, K2); v = Polygon([(0, f(0, 7)), (m, f(m, 7)), (l, f(0, 7)), (l, 1135), (0, 1135)]); delen_h(h, v, 7.4, -1, 4, rond_=1); bk(h, v, -4.8, -8)
        for x in (4, l-4): bk(h, (x-4, f(8, 8), x+4, 1135), 2, -6)
    wandvlak(g, (L2, 0), (R2, 0), top); wandvlak(g, (R2, -D2), (L2, -D2), top)
    # de zijwanden boven de band: velden tussen de klossen
    def boven(h, l):
        n = 7; s = l/n; y0 = dak2(R2, 6); bk(h, (0, y0, l, 1135), -3, -8); bk(h, (0, y0, l, y0+5), 0, -8)
        for i in range(n+1):
            x = min(max(i*s, 4), l-4); bk(h, (x-4, y0, x+4, 1135), 1.4, -4); dwars_h(h, x, lambda w: bk(w, pad(f'0,{y0} 40,{y0+13} B30,{y0+16},14,{y0+20},8,1134 0,1134'), 3, -3))
        for i in range(n): bk(h, (i*s+7, y0+7, (i+1)*s-7, 1131), -1.4, -4, HOUT, [box(i*s+10, y0+10, (i+1)*s-10, 1128)])
    wandvlak(g, (R2, 0), (R2, -D2), boven); wandvlak(g, (L2, -D2), (L2, 0), boven)
    # ---- dak: lange planken over elkaar ----
    U0, U1 = 49, -D2-49
    for s in (-1, 1):
        b = (186, dak2(C2+186)); dakschild(g, [(C2, U0, N2), (C2+s*b[0], U0, b[1]), (C2+s*b[0], U1, b[1]), (C2, U1, N2)], 92, 10.4, HOUT, dik=4)
        for x in (132, 60): lig(g, C2+s*x-4, C2+s*x+4, U0-3, U1+3, dak2(C2+x, 4.4), dak2(C2+x, 4.4)+9)
    bk(g, [(C2-9, N2+2), (C2-2, N2-2.4), (C2+2, N2-2.4), (C2+9, N2+2), (C2, N2-.6)], U0+.4, U1-.4, LOOD)
    kam = gevuld(B_158, 'kam', (124, 1016, 310.5, 1120), sluit=1.2, klein=6).intersection(Polygon([(100, dak2(100)+1.5), (C2-4, N2+2), (C2-4, 900), (100, 900)])).buffer(.3).buffer(-.3); kam = unary_union([kam, schaal_(kam, -1, 1, origin=(C2, 0))])
    spandrel = [d for d in lijnwerk(B_158, 'spandrel', (262, 1056, 308, 1078), dik=.2) if d.area > 3]
    def spant(h, u, s):
        P = [(C2-186, dak2(C2-186, .5)), (C2, dak2(C2, .5)), (C2+186, dak2(C2-186, .5))]; veer_h(h, P, 7, u, u-4); veer_h(h, P, 2.4, u+1.6, u-.1, zak=.2); bk(h, kam, u-1, u-3)
        V = Polygon([(C2-131, dak2(C2-131, 8)), (C2, dak2(C2, 8)), (C2+131, dak2(C2-131, 8)), (C2+131, 1110), (C2-131, 1110)]); H_ = [box(C2-5, 1010, C2+5, 1100), *[LineString([(C2, dak2(C2, 11)), (C2+k*140, dak2(C2+140, 11))]).buffer(4.4, cap_style=2) for k in (-1, 1)], box(C2-90, 1073, C2+90, 1080)]
        houtnet(h, H_, u-4.2, u-12, binnen=V); bk(h, (C2-5, 1022, C2+5, 1053), u+1, u-9); h.draai(C2, 1117, .6, 'k4+2.6 r1 k3-1.6 r2 o4+2.6 r4', u-7, mat=HOUT); h.knop(C2, 1078, 2, 'k1.6+1.4', u-4, HOUT)
        for d in spandrel: bk(h, d, u-6, u-8.4); bk(h, schaal_(d, -1, 1, origin=(C2, 0)), u-6, u-8.4)
        naald(h, C2, u-4, 1022, 976, 8.6)
        for k in (-1, 1): h.krul(C2+k*178, 1099, 7, u-2, 4, k, 90, HOUT)
    spant(g, U0, 1); keer_h(g, 180, (C2, -D2/2), (C2, -D2/2), lambda h: spant(h, U0, 1))
    for x in (L2+8, R2-8):                                              # de gezwenkte klossen onder het overstek
        for a, b in ((0, 1), (-D2, -1)): dwars_h(g, x, lambda h: bk(h, [(a+b*q, y) for q, y in pad(f'0,{dak2(L2+8, 14)} 44,{dak2(L2+8, 14)} B26,{dak2(L2+8, 14)+3},6,1118,0,1139')], 4, -4))
    # ---- de stoep met twee hekjes en vazen ----
    bk(g, (C2-62, 1331, C2+64, 1343), 90, 6, N)
    for k in (-1, 1):
        x = C2+k*56; paal(g, (x, 1292), (x, 1321), 10, 85, 75, 2); bk(g, (x-6, 1321, x+6, 1331), 86, 74); bk(g, (x-6.6, 1287, x+6.6, 1292), 86.6, 73.4); bk(g, (x-9, 1283, x+9, 1287), 89, 71)
        hals(g, x, 80, [(5, 1283), (5, 1281), (2.6, 1278), (3.4, 1275), (6.6, 1271), (6.8, 1266), (5.8, 1263), (7.8, 1259), (8, 1257.6), (6.6, 1257), (6, 1260)], N); hals(g, x, 80, [(.1, 1258.6), (6.4, 1258.4)], GROND)
        for i in range(9): straal(g, x, lambda h: bk(h, pad('0,1259 B6,1246,12,1242,19,1250 B12,1246,7,1251,2,1259') if i % 2 else pad('0,1259 B2,1244,5,1238,11,1233 B7,1242,4,1249,2,1259'), .5, -.5, 25), (i*40,), 80)
        def hek(h):
            v = box(4, 1291, 75, 1331); G = [unary_union([Point(10.4+i*11.8, y).buffer(3.9, quad_segs=5) for y in (1298.6, 1325)]).convex_hull.difference(Point(10.4+i*11.8, 1311.6).buffer(2.4).union(box(10.4+i*11.8-4, 1310.6, 10.4+i*11.8+4, 1312.6))) for i in range(6)]; bk(h, v, 1.6, -1.6, HOUT, G); bk(h, (0, 1286.6, 78, 1291), 4, -4); bk(h, (0, 1283, 80, 1286.6), 5.6, -5.6)
        dwars_h(g, x, hek)


l2 = R2-L2


def fig_2(g): huisje2(g)


def fig_3(g): keer_h(g, -90, (R2, 0), (612, 0), huisje2)


@blad(B_158, 'Woon- en tuinhuis', (-28, 14), 1555)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3): f(g)
