"""Gugel, plaat IV.58: een jachtslot van vakwerk met hoektorentjes en een ronde trap in een toren, en een tuinmanswoning tegen een keermuur; met doorsneden en platte gronden."""
from i_161_tuinhuis import *
from i_158_woon_en_tuinhuis import delen_h
from i_170_vakwerkhuizen import dakkapel, deur_h, voet_h, pionnen, boog_h, balustrade
from i_195_blokbouw import kerf, gat_, zaagwerk
from plan import plan, recht, wentel

B_196 = '230L'


# ---- Hulpfuncties ----
def vlecht(h, v, steek, br, uit, dik=1.2, mat=HOUT, hoek=45., gaten=()):
    """Latwerk van twee lagen schuine latten binnen het vlak v."""
    q = h.vorm(v)
    for w in gaten: q = q.difference(h.vorm(w))
    x0, y0, x1, y1 = q.bounds; r = math.hypot(x1-x0, y1-y0)/2+steek; c = ((x0+x1)/2, (y0+y1)/2); n = int(r/steek)
    for j, a in enumerate((hoek, -hoek)):
        for i in range(-n, n+1):
            for d in delen(wentel_(box(c[0]-r, c[1]+i*steek-br/2, c[0]+r, c[1]+i*steek+br/2), a, origin=c).intersection(q)): d.area > br*1.2 and bk(h, d, uit-j*dik, uit-(j+1)*dik+.02, mat, klein=.1)


def vaantje(g, x, u, y0, y1, r=.7, b=11., mat=STAAL):
    """Een spil met knoppen en een vaantje, van de voet y0 tot de punt y1."""
    hals(g, x, u, [(r*3, y0), (r*3.4, y0-2), (r*1.4, y0-3.4), (r, y0-5), (r*.8, y1+3), (.1, y1)], mat, 1); bk(g, [(x+.4, y1+6), (x+b, y1+7.6), (x+b-4, y1+9.6), (x+b, y1+12), (x+.4, y1+13)], u+.4, u-.4, mat)


def loodraam(h, v, uit=0., st=2.4, ruit=5.2, diep=5., nx=1):
    venster_h(h, v, nx, 1, uit, diep, st, 1.8, lood=ruit)


# ---- Fig. 1: het jachtslot ----
CX, CU = 634.5, -152.5                                                  # het hart van het hoofdgebouw
BM, BB = 152.5, 172.                                                    # halve breedte van de begane grond en van de verdieping
dakh = lambda y: 26+(y-280)/1.075 if y < 410 else 146.9+(y-410)*1.62     # halve breedte van het dak op hoogte y
TX, TU, TR = 370.5, -152.5, 64.5                                        # de traptoren: hart en afstand van de zijden


def erker_1(h, c):
    """De achtkante erker op de begane grond, met zijn schilddak onder de overstekende verdieping."""
    V = [(c-62, 0), (c-62, 18), (c-26, 58), (c+26, 58), (c+62, 18), (c+62, 0)]
    for i, (a, e) in enumerate(zip(V, V[1:])):
        def wand(q, l):
            if l < 30: vakwand(q, [2.5, l-2.5], [573, 587, 673, 697], 0, 6, 5); return
            r = (6, 588, l-6, 671); vakwand(q, [3, l-3], [558, 573, 586, 673, 697], 0, 6, 6, 4, kruis={(0, 3): 'v'}, gaten=[r]); loodraam(q, r, -.6)
            for x in (2.5, l-2.5): bk(q, (x-3, 552, x+3, 586), 2.4, -1); [bk(q, (x-3.4, y, x+3.4, y+3), 3.4, -1) for y in (556, 564, 572, 580)]
            bk(q, (-1, 671, l+1, 675), 3, -4)
        wandvlak(h, a, e, wand)
    voet_h(h, V, 710, 740, 5, 10, 26); ommuring(h, V[::-1], [(8, 698), (8, 702), (6, 703), (6, 707), (7.5, 708), (7.5, 710.4), (4, 710.4)], N); ommuring(h, V[::-1], [(7, 552), (7, 556), (3, 560), (3, 562)], HOUT)
    for x in (c-13, c+13): bk(h, (x-11, 719, x+11, 734), 63.4, 60, N, [box(x-9, 721, x+9, 732)]); bk(h, (x-9.1, 720.9, x+9.1, 732.1), 62.4, 61.6, GROND)
    E = [(c-71, 14, 552), (c-71, 21, 552), (c-30, 67, 552), (c+30, 67, 552), (c+71, 21, 552), (c+71, 14, 552)]; T0, T1 = (c-30, 19.5, 517), (c+30, 19.5, 517); D = (c-71, 14, 552), (c+71, 14, 552)
    for P, bu in (([T0, D[0], E[1]], (-1, .1)), ([T0, E[1], E[2]], (-.7, .7)), ([T0, E[2], E[3], T1], (0, 1)), ([T1, E[3], E[4]], (.7, .7)), ([T1, E[4], D[1]], (1, .1))): dakschild(h, P, 9, 5, LEI, dik=1.6, buiten=bu)
    lig(h, c-61, c+61, 18, -2, 697, 700)


def zijde_1(h, l, erker=1):
    """Een zijde van het hoofdgebouw, gezien van buiten; de begane grond ligt in het vlak 0, de verdieping steekt 19,5 uit."""
    c = l/2; X = [c+d for d in (-149.5, -132, -93, -58, 58, 93, 132, 149.5)]; K = {(i, j): 'x' for i in (1, 2, 4, 5) for j in (0, 1, 2)}; K.update({(i, 3): 'v' for i in (1, 2, 4, 5)})
    vakwand(h, X, [552, 591, 635, 673, 697], 0, 7, 6.4, kruis=K, gaten=[(X[3]+3.2, 545, X[4]-3.2, 701)] if erker or erker is None else [])
    if erker: erker_1(h, c)
    # ---- de vooruitstekende verdieping ----
    def boven(q, m):
        c = m/2; X = [c+d for d in (-BB+2.8, -132, -93, -54, -18, 18, 54, 93, 132, BB-2.8)]; R = [(X[i]+2.8, 450, X[i+1]-2.8, 509) for i in (3, 5)]; K = {(i, j): 'x' for i in (0, 1, 2, 4, 6, 7, 8) for j in (0, 1)}; K.update({(i, 3): 'v' for i in range(9)})
        vakwand(q, X, [447, 481, 511.5, 517, 533], 0, 6, 5.6, kruis=K, gaten=R); [loodraam(q, v, -.6) for v in R]
        bk(q, (0, 510, m, 514), 2.2, -1); bk(q, (0, 531, m, 545), 1.6, -8); kerf(q, 1, m-1, 536, 540, 5, 3, 2, 'boog'); bk(q, (0, 436, m, 446), 1.6, -8)
        for x in X[1:-1]:
            bk(q, (x-3.8, 437, x+3.8, 474), 2, -.5); [bk(q, (x-4.4, y, x+4.4, y+3.4), 3.4, -.5) for y in (440, 448, 456, 464, 471)]
            dwars_h(q, x, lambda w: bk(w, [(1, 434.4), (11, 434.4), (11, 437), (3, 447), (1, 447)], 2.6, -2.6))
    wandvlak(h, (c-BB, 19.5), (c+BB, 19.5), boven); lig(h, c-BB+1, c+BB-1, 19, 0, 541, 545)
    for x in X[1:-1] if erker == 0 else [v for v in X[1:-1] if abs(v-c) > 60]:
        dwars_h(h, x, lambda w: bk(w, [(0, 545), (18.5, 545), (18.5, 550), *[(18.5-17*math.sin(math.radians(a)), 582-32*math.cos(math.radians(a))) for a in range(10, 81, 14)], (0, 584)], 3, -3)); [bk(h, (x-3.8, y, x+3.8, y+3), 2.4, -.5) for y in (556, 564, 572, 580)]


def hoektoren(g, x, u, draai):
    """Een vierkant torentje, overhoeks op de hoek van de verdieping; `draai` is de richting van de vrije hoek (0 is voor)."""
    r = 31.1; m = r
    def kant(h):
        X = [-m+2.4, 0, m-2.4]; R = [(-m+5, 450, -2.4, 509), (2.4, 450, m-5, 509)]; vakwand(h, X, [447, 511.5, 517, 533], 0, 5, 4.8, kruis={(0, 2): 'v', (1, 2): 'v'}, gaten=R); [loodraam(h, v, -.5, 2, 4.8, 4) for v in R]
        bk(h, (-m-1, 510, m+1, 514), 1.8, -1); bk(h, (-m-1, 531, m+1, 541), 1.4, -5); bk(h, (-m-1, 436, m+1, 446), 1.4, -5); kerf(h, -m, m, 536, 539, 5, 2.6, 2, 'boog')
        for s in (-1, 1): [bk(h, (s*(m-2.6)-2.8, y, s*(m-2.6)+2.8, y+3), 2.4, -.5) for y in (440, 448, 456, 464)]
    wanden(g, x, r, kant, (draai+45, draai-45), u); wanden(g, x, r, lambda h: bk(h, (-m, 446, m, 541), 0, -5, WIT), (draai+135, draai-135), u)
    romp(g, x, 4, [(r+.6, 541), (r-3, 546), [(r-4, 547), (r-9, 556), (12, 572), (6, 588)], (3, 594)], HOUT, draai+45, u); lig(g, x-20, x+20, u+20, u-20, 442, 446)
    P = [(1.4, 297), (4.2, 318), (9.6, 338), (14.4, 360), (20.4, 385), (25.5, 405), (31, 420), (38.5, 434)]; spits_h(g, x, u, 4, P, 7, 5, LEI, rib=.9, draai=draai+45); vaantje(g, x, u, 298, 258)


def traptoren(g):
    def zijde(h, raam=1, schild=1):
        R = [box(-13, 478, 13, 538)] if raam else []; bk(h, (-26.8, 446, 26.8, 700), 0, -9, WIT, R)
        for v in R: bk(h, v.buffer(4, join_style=2), 1.6, -2, N, [v]); bk(h, (-18.4, 542, 18.4, 544), 3, -1, N); loodraam(h, v, -1.6, 2.6, 5.2)
        bk(h, (-26.8, 459, 26.8, 461.4), 1, -2, N)
        if schild: q = Point(0, 567).buffer(8.6, quad_segs=2); bk(h, q, 1.2, -1, N); bk(h, q.buffer(-1.8), 2, 0, WIT); bk(h, unary_union([wentel_(box(-.7, 561, .7, 573), a, origin=(0, 567)) for a in (0, 60, 120)]), 2.6, 1.6, STAAL)
    wanden(g, TX, TR, lambda h: zijde(h, 1, 1), (0, -45, 180, -135), TU); wanden(g, TX, TR, lambda h: zijde(h, 0, 0), (45, 90, 135), TU)
    def ingang(h):
        d = box(-13, 620, 13, 700); zijde(h, 1, 0); bk(h, box(-17, 616, 17, 700), 2.4, -.5, N, [d]); deur_h(h, (-13, 620, 13, 700), 1, 1.8, 4, 2, .4); bk(h, (-17, 598, 17, 602), 24, -3)
        for i in range(4): bk(h, (-17, 706+i*8.5, 17, 740), 12+i*8, 0, N)
    wanden(g, TX, TR, ingang, (-90,), TU)
    # het houten uitstekje boven de ingang
    def uitstek(h):
        bk(h, (-16, 596, 16, 600), 30, 0); bk(h, (-16, 641, 16, 648), 30, 0); [paal(h, (s*14, 600), (s*14, 641), 4, 30, 26, .6) for s in (-1, 1)]; vlecht(h, (-12, 600, 12, 641), 5, 1, 29); bk(h, (-16, 612, 16, 614), 30.4, 27)
        [dwars_h(h, s*13, lambda w: bk(w, [(0, 648), (29, 648), (20, 658), (8, 676), (0, 694)], 2, -2)) for s in (-1, 1)]; bk(h, [(-18, 596), (18, 596), (12, 584), (-12, 584)], 31, 0, LEI)
        for s in (-1, 1): dwars_h(h, s*14, lambda w: vlecht(w, (0, 600, 27, 641), 5, 1, .6))
    wanden(g, TX, TR, uitstek, (-90,), TU)
    romp(g, TX, 8, [(TR+1, 540), (TR+5, 541), (TR+5, 543.4), (TR+3, 545), (TR+3, 547), (TR+.6, 549)], N, 0, TU, 12); romp(g, TX, 8, [(TR+1, 438), (TR+6, 439), (TR+6, 443), (TR+2, 447), (TR+2, 449), (TR-1, 451)], HOUT, 0, TU, 12)
    romp(g, TX, 8, [(TR+1, 698), (TR+4, 699), (TR+4, 703), (TR+6, 704), (TR+6, 709), (TR+9, 711), (TR+9, 740), (TR+6, 740)], N, 0, TU, 16)
    P = [(6, 319), (16.5, 338), (27, 358), (40, 385), (50, 405), (62, 420), (79, 434)]; spits_h(g, TX, TU, 8, P, 8, 5.4, LEI, rib=1.1); rd = lambda y: float(np.interp(y, [e for _, e in P], [r for r, _ in P]))
    lig(g, TX-40, TX+40, TU+40, TU-40, 436, 440)
    for a in (0, 90, 180, 270): straal(g, TX, lambda h: dakkapel(h, 0, rd(407)+1, 15, 408, 392, 379, rd, 5, 4, over=2.4), (a,), TU)
    for a in (0, 90, 180, 270): t = math.radians(a); r = rd(407)-2; hals(g, TX+r*math.sin(t), TU+r*math.cos(t), [(1.8, 381), (1, 374), (.2, 362)], LEI)
    hals(g, TX, TU, [(7, 320), (6, 310), (3.4, 303), (4, 299), (6.6, 298), (7, 296), (3, 294), (8, 291.6), (8, 290), (2.6, 288), (4.4, 285), (4.4, 282), (1.6, 279), (1.1, 240), (.9, 182), (2, 180), (2, 178.6), (.7, 176), (.1, 156)], STAAL, 1)
    V = [(371.4, 181), (383, 187), (392, 190), (404, 191), (408, 201), (419, 203), (424, 215), (440, 215), (447, 208), (454, 196), (449, 214), (438, 220), (424, 223), (417, 212), (416, 222), (420, 238), (432, 245), (440, 238), (446, 231), (441, 243), (431, 250), (415, 246), (411, 230), (404, 217), (396, 212), (385, 212), (376, 196)]; q = Polygon(V).buffer(0)
    for i in range(9): a = 371+i*9.4; k = .34*(1 if i % 2 else -1); zet_om(g, [1, 0, 0, 0, k, 1, 0, round(-TU-k*(a if i % 2 else a+9.4), 3), 0, 0, 1, 0], lambda h: bk(h, q.intersection(box(a, 0, a+9.4, 999)), .3, -.3, WIT))


def tussenlid(g):
    """Het lage deel tussen de toren en het hoofdgebouw, met de smallere gang erboven."""
    Y = [590, 632, 672, 697]
    def wand(h, l): v = (45.4, 604, l-5.4, 670); vakwand(h, [3, 41, l-3], Y, 0, 7, 6.4, kruis={(0, 0): 'x', (0, 1): 'x'}, gaten=[v]); loodraam(h, v, -.6); bk(h, (0, 585, l, 592), 2, -7)
    U0, U1 = -92., -213.
    wandvlak(g, (399, U0), (483, U0), wand); wandvlak(g, (483, U1), (399, U1), wand)
    for u, s in ((U0, 1), (U1, -1)):
        P = [(399, u), (483, u)] if s > 0 else [(483, u), (399, u)]; voet_h(g, P, 710, 740, 4, 10, 26); lig(g, 397, 483, *((u+6, u-6) if s > 0 else (u+6, u-6)), 698, 710.4, N)
        w = u-s*34; dakschild(g, [(386, u+s*7, 587), (484, u+s*7, 587), (484, w, 541), (446, w, 541)], 9, 5, LEI, dik=1.6, buiten=(0, s)); dakschild(g, [(386, u+s*7, 587), (446, w, 541), (386, w, 587)], 9, 5, LEI, dik=1.6, buiten=(-1, .1))
        wandvlak(g, *(((418, w), (470, w)) if s > 0 else ((470, w), (418, w))), lambda h, l: bk(h, (0, 436, l, 600), 0, -7, WIT)); lig(g, 418, 470, w+1.6, w-1.6, 510, 514); lig(g, 418, 470, w+3, w-3, 436, 442)
        dakschild(g, [(418, TU, 407), (480, TU, 407), (480, w+s*8, 434), (418, w+s*8, 434)], 9, 5, LEI, dik=1.6, buiten=(0, s))
    lig(g, 418, 480, TU+2, TU-2, 405.4, 408, LOOD); lig(g, 399, 483, U0-7, U1+7, 694, 698)


def huis_1(g):
    A, B = CX-BM, CX+BM; Z = [((A, 0), (B, 0), 1), ((B, 0), (B, -305), 1), ((B, -305), (A, -305), 1), ((A, -305), (A, 0), 0)]
    for a, e, k in Z: wandvlak(g, a, e, lambda h, l: zijde_1(h, l, k))
    voet_h(g, [(A, -305), (A, 0), (B, 0), (B, -305), (A, -305)], 710, 740, 4, 10, 26)
    for a, e, k in Z: wandvlak(g, a, e, lambda h, l: [bk(h, v, u, -4, N) for v, u in (((-6, 698, l+6, 703), 6), ((-5, 703, l+5, 707), 5), ((-6, 707, l+6, 710.4), 6))])
    lig(g, A+2, B-2, -4, -301, 692, 698)
    for x, u, d in ((CX-149.5, CU+149.5, -45), (CX+149.5, CU+149.5, 45), (CX+149.5, CU-149.5, 135), (CX-149.5, CU-149.5, -135)): hoektoren(g, x, u, d)
    # ---- het tentdak met de vier dakkapellen en de schoorsteen ----
    P = [(dakh(280), 280), (dakh(410), 410), (dakh(434), 434)]; spits_h(g, CX, CU, 4, P, 10, 6, LEI, rib=1.4); lig(g, CX-BB-8, CX+BB+8, CU+BB+8, CU-BB-8, 434.4, 437)
    for a, (y0, y1, nok, br, r) in zip((90, 0, 270, 180), ((391, 342, 304, 44, 118), (360, 338, 326, 24, 95), (391, 342, 304, 44, 118), (360, 338, 326, 24, 95))):
        def kapel(h):
            if br > 30:
                v = (-14, 345, 14, 385); bk(h, [(-br/2, y0), (-br/2, y1-4), (0, nok+5), (br/2, y1-4), (br/2, y0)], r, r-4, HOUT, [box(*v)]); loodraam(h, v, r-.4, 2.6, 5.2); bk(h, box(-18.4, 341, 18.4, 389.6), r+1.4, r-.4, HOUT, [box(*v)]); bk(h, (-br/2-2, 387.6, br/2+2, 392), r+3, r-3)
                bk(h, unary_union([wentel_(box(-1.1, 320, 1.1, 337), t, origin=(0, 328.6)) for t in (45, -45)]), r+1, r-.4); veer_h(h, [(-28, 347), (0, 303.4), (28, 347)], 4, r+6, r+3)
                for s in (-1, 1): dwars_h(h, s*(br/2-1), lambda w: bk(w, [(r-2, y0), (r-2, y1), (dakh(y1), y1), (dakh(y0), y0)], 1, -1)); dakschild(h, [(0, r+6, 303), (s*28, r+6, 346.5), (s*28, dakh(346), 346.5), (0, dakh(303), 303)], 7, 5, LEI, dik=1.8, buiten=(s*.7, .1))
                hals(h, 0, r+4, [(2.6, 304), (1.4, 296), (.2, 274)], LEI)
            else: dakkapel(h, 0, r, br, y0, y1, nok, dakh, 6, 4.4, over=4); hals(h, 0, r-3, [(2.6, 328), (1.4, 318), (.2, 299)], LEI)
        straal(g, CX, kapel, (a,), CU)
    romp(g, CX, 4, [(20, 268), (24, 270), (24, 274), (26, 276), (28.4, 284), (27, 286)], LOOD, 0, CU)
    for a in (0, 90, 180, 270): straal(g, CX, lambda h: [bk(h, Point(-23+i*7.7, 283.6).buffer(3.4, quad_segs=4), 30, 25, LOOD) for i in range(7)], (a,), CU)
    romp(g, CX, 8, [(23, 250), (23, 253), (20.4, 256), (20.4, 262), (22, 266), (22, 269)], N, 0, CU); romp(g, CX, 8, [(15.4, 196), (15.4, 205), (18, 206), (18, 210), (15.6, 212), (18, 250)], N, 0, CU); romp(g, CX, 8, [(16, 185), (25, 190), (25, 192.4), (17, 196.4)], N, 0, CU)
    traptoren(g); tussenlid(g)


def fig_1(g): huis_1(g)


# ---- Fig. 1a: de doorsnede over de toren en de zaal ----
def fig_1a(g):
    S, D = 0., -44.; vast = lambda v, m=N, d=D: bk(g, v, S, d, m); C = 846.5
    # ---- fundering, muren en vloeren in de snede ----
    for v in ((672, 1049, 690, 1089), (733, 1079, 746, 1089), (801, 1079, 810, 1089), (880, 1079, 889, 1089), (945, 1040, 959, 1089)): vast(v, N)
    vast([(681, 893), (690, 893), (690, 1049), (676, 1049), (681, 1018)], WIT); vast((740, 893, 746, 921), WIT); vast((948, 978, 953, 1040), KOPS); vast((929, 893, 934, 955), KOPS); vast((765, 893, 769, 955), KOPS)
    for x0, x1, y, m in ((690, 948, 1074, 5), (713, 953, 1033.6, 5.4), (765, 953, 955, 5), (681, 957, 905, 4.4)):
        vast((x0, y, x1, y+1.6), HOUT); n = round((x1-x0)/13); s = (x1-x0)/n; [vast((x0+i*s+s*.25, y+1.5, x0+i*s+s*.72, y+m), KOPS) for i in range(n)]; bk(g, (x0, y+m-.6, x1, y+m), S-1, D, WIT) if y < 1000 else None
    bk(g, (690, 972.4, 768, 976), S, D, HOUT); bk(g, (690, 1079, 948, 1081), S-2, D, N)
    # ---- achterwanden met deuren, ramen en vakken ----
    W = [box(747, 984, 769, 1019), box(929, 984, 946, 1017)]; Q = [box(696, 922, 706, 952), box(711, 922, 722, 952)]
    bk(g, (690, 1035, 948, 1074), D+1, D-5, WIT); bk(g, (738, 976, 948, 1034), D+1, D-5, WIT, W); bk(g, box(769, 960, 948, 977), D+1, D-5, WIT); bk(g, (690, 909, 740, 1034), D+1, D-5, WIT, Q); bk(g, (746, 921, 765, 973), D+1, D-5, WIT); bk(g, (769, 909, 929, 955), D+1, D-5, WIT)
    for v in W+Q: loodraam(g, v.bounds, D+2, 1.8, 4.2, 5); bk(g, v.buffer(2, join_style=2), D+2.4, D, HOUT, [v])
    for v in ((784, 920, 799, 955), (879, 920, 894, 955), (861, 924, 872, 955), (722, 1042, 734, 1074), (781, 1040, 794, 1074)):
        x0, y0, x1, y1 = v; bk(g, (x0-1.6, y0-1.8, x1+1.6, y1), D+2.6, D, HOUT, [box(*v)]); bk(g, v, D+1.8, D+.4, HOUT, [box(x0+2, y0+3, x1-2, (y0+y1)/2-2), box(x0+2, (y0+y1)/2+1, x1-2, y1-3)]); bk(g, (x0+1, y0+1, x1-1, y1-1), D+1, D+.2)
    for v in ((788, 970, 815, 1013), (880, 970, 911, 1013)): bk(g, v, D+2, D, HOUT, [g.vorm(v).buffer(-2, join_style=2)])
    for x in (786, 818, 877, 914): bk(g, (x-1.4, 962, x+1.4, 1034), D+2.4, D)
    bk(g, (747, 1040, 763, 1056), D+2, D, HOUT, [box(749, 1042, 761, 1054)]); bk(g, (749, 1042, 761, 1054), D+1.4, D+.2, GLAS)
    for y in (962, 1016.6): bk(g, (771, y, 947, y+2.2), D+3, D, HOUT)
    for x in (740, 805, 885, 919): paal(g, (x, 1040), (x, 1074), 4.4, -14, -19, .8); bk(g, [(x-8, 1039), (x+8, 1039), (x+2.4, 1047), (x-2.4, 1047)], -14.4, -18.6)
    for x, s in ((773, 1), (822, -1), (872, 1), (921, -1)): bk(g, band_h([(x, 976), (x+s*7, 961)], 2.6), -12, -16); paal(g, (x, 961), (x, 1034), 3.4, -12, -16, .5)
    # ---- de schoorsteen met de haarden ----
    bk(g, (834, 1040, 859, 1074), S-6, D, N, [box(840, 1050, 853, 1066)]); bk(g, [(831, 1046), (838, 1039), (855, 1039), (863, 1046), (863, 1048), (831, 1048)], S-2, D, N); bk(g, (840, 1050, 853, 1066), S-30, D, GROND)
    bk(g, (835, 984, 859, 1010), S-8, D, BAK); bk(g, [(828, 1010), (832, 1014), (862, 1014), (866, 1010), (866, 1007), (828, 1007)], S-3, D, N); bk(g, (834, 1014, 860, 1034), S-6, D, N, [box(838, 1018, 856, 1034)]); bk(g, (838, 1018, 856, 1034), S-30, D, GROND); [bk(g, (x, 1014, x+3, 1034), S-1, S-9, N) for x in (830, 861)]
    for s in (-1, 1): bk(g, [(C+s*11, 984), (C+s*13, 984), (C+s*18, 966), (C+s*18, 960), (C+s*11, 960)], S-6, D, N); [bk(g, LineString(vloei([(C+s*12, 989), (C+s*20, 988), (C+s*22, 994), (C+s*(20+i*3), 996)], 3)).buffer(.6), S-6+i, S-7.4+i, STAAL) for i in (0, 3)]
    bk(g, (836, 960, 857, 984), S-10, D, BAK); bk(g, (836, 909, 857, 955), S-8, D, BAK); bk(g, (835, 843, 858, 905), S-6, D, BAK); bk(g, (831, 834, 862, 843), S-4, D, N); romp(g, C, 8, [(9.4, 789), (9.4, 791), (7.6, 793), (9.6, 814), (11, 815), (11, 818), (9.6, 820), (11, 826), (13, 834)], N, 0, -22); romp(g, C, 8, [(8, 776), (11.6, 779), (11.6, 780.6), (8.4, 783), (8.4, 789)], N, 0, -22)
    # ---- de kap van het hoofdgebouw ----
    for s in (-1, 1):
        for u in (0, -38): bk(g, [(C+s*83, 905), (C+s*11, 829), (C+s*11, 823.6), (C+s*88, 905)], u, u-6, KOPS if not u else HOUT)
        dakschild(g, [(C+s*11.4, 0, 822.8), (C+s*89, 0, 905), (C+s*89, D, 905), (C+s*11.4, D, 822.8)], 6, 4, LEI, dik=1.4, buiten=(s*.7, .1))
        for x in (12.6, 28.6, 48.6): paal(g, (C+s*x, 829+(x-11)*1.05), (C+s*x, 905), 3.6, -1, -6); paal(g, (C+s*x, 829+(x-11)*1.05), (C+s*x, 905), 3.6, -38, -43)
        bk(g, (min(C+s*12, C+s*51), 868.4, max(C+s*12, C+s*51), 872), -.6, -6.4); bk(g, band_h([(C+s*50, 884), (C+s*37, 871)], 3), -1, -5)
        x = C+s*50.4; bk(g, [(x-s*3, 857), (x-s*3, 851), (x+s*6, 851), (x+s*3, 870), (x+s*3, 874)], S-8, S-34, LEI); hals(g, x+s*1.4, -21, [(4, 852), (1.6, 848), (.8, 844), (.1, 842)], LEI)
    # ---- de toren: kap, kruisverband en de trap ----
    T = 714.
    for s in (-1, 1):
        for u in (0, -38): bk(g, [(T+s*3, 843), (T+s*6, 843), (T+s*20, 872), (T+s*39, 902), (T+s*39, 906), (T+s*33, 906), (T+s*16, 874), (T+s*3, 850)], u, u-5, KOPS if not u else HOUT)
        dakschild(g, [(T+s*6.4, 0, 842.6), (T+s*20.6, 0, 871.6), (T+s*20.6, D, 871.6), (T+s*6.4, D, 842.6)], 6, 4, LEI, dik=1.4, buiten=(s*.7, .1)); dakschild(g, [(T+s*20.6, 0, 871.6), (T+s*40, 0, 902), (T+s*40, D, 902), (T+s*20.6, D, 871.6)], 6, 4, LEI, dik=1.4, buiten=(s*.7, .1))
        bk(g, band_h([(T+s*3, 851), (T+s*16, 905)], 2.6), -1, -5); bk(g, band_h([(T-s*8, 874), (T+s*9, 891)], 2.2), -2-s, -4-s); x = T+s*25; bk(g, [(x-s*4, 876), (x-s*4, 870), (x+s*4, 870), (x+s*3, 888), (x+s*2, 888)], S-10, S-32, LEI); hals(g, x, -21, [(3.6, 871), (1.2, 866), (.1, 863)], LEI)
    bk(g, (T-2, 844, T+2, 878), -.4, -5.4); bk(g, (T-17, 871, T+17, 874), 0, -6); bk(g, (T-22, 890, T+22, 893), 0, -6); hals(g, T, -22, [(5, 844), (3, 836), (4, 832), (5, 830.6), (2, 829), (2.6, 826), (1, 824), (.7, 790), (.1, 762)], STAAL, 1)
    U = -23.; hals(g, T, U, [(2.2, 1074), (2.2, 974)], HOUT, 1)
    for i in range(27): a = 100+i*27; straal(g, T, lambda h: [bk(h, (1.8, 1071-i*3.72, 21, 1074-i*3.72), 4.8, -4.8, HOUT), i % 2 or paal(h, (20, 1055-i*3.72), (20, 1071-i*3.72), 1., .5, -.5)], (a,), U)
    # ---- het uitstekje, de erker en het hoektorentje rechts ----
    bk(g, (663, 975, 681, 978), -8, -36, LEI); bk(g, (664, 1006, 681, 1009), -8, -36); [paal(g, (665.4, 978), (665.4, 1006), 2.4, u, u-2.4) for u in (-8, -33.6)]; bk(g, (664, 990, 681, 992), -8, -10); bk(g, [(681, 1009), (667, 1009), (674, 1020), (676, 1034), (681, 1036)], -10, -14); dwars_h(g, 665, lambda h: vlecht(h, (-34, 979, -10, 1006), 4, .8, .6))
    bk(g, [(934, 942), (961, 966), (961, 970), (953, 970), (934, 958)], S, D, KOPS); dakschild(g, [(934, 0, 941), (962, 0, 965), (962, D, 965), (934, D, 941)], 6, 4, LEI, dik=1.4, buiten=(.7, .1))
    bk(g, (934, 905, 947, 908), S-4, D, HOUT); bk(g, (944, 908, 947, 942), S-4, D, HOUT); loodraam(g, (935, 910, 943, 940), -20, 1.2, 3.6, 3); bk(g, [(934, 942), (947, 942), (940, 951), (934, 955)], S-4, D)
    for x in (771, 922): spits_h(g, x, -70, 4, [(.8, 828), (3.4, 842), (6, 858), (9.4, 880), (14, 896), (19, 905)], 6, 4, LEI, rib=.6, draai=45); vaantje(g, x, -70, 829, 812, .5, 7); lig(g, x-13, x+13, -57, -83, 905, 909)


# ---- Fig. 2: de tuinmanswoning ----
G2 = 1083.
fm = lambda u: 843+abs(u+66)*1.4                                        # het dak van de lange vleugel, over de diepte
fw = lambda x: 825+abs(x-376)*1.567                                     # het dak van de dwarsvleugel, over de breedte


def blokwand(h, x0, x1, y0, y1, gaten=(), dik=10., luiken=()):
    """Een muur van gehouwen blokken met een geblokte strek boven elke opening."""
    G = [h.vorm(v) for v in gaten]; S = []
    for q in G:
        a, b, c, e = q.bounds
        if b-15 < y0-2: continue
        n = max(3, round((c-a)/9)); w = (c-a)/n; m = (a+c)/2
        for i in range(n): p = lambda x, y: (x+(x-m)*.32*(b-y)/14, y); d = Polygon([p(a+i*w+.3, b-.2), p(a+(i+1)*w-.3, b-.2), p(a+(i+1)*w-.3, b-14), p(a+i*w+.3, b-14)]); S.append(d); bk(h, d, 1.4, -4, N)
    vol = h.vorm((x0, y0, x1, y1)).difference(unary_union([*G, *[d.buffer(.4, join_style=2) for d in S]]) if G else Polygon()); stenen_h(h, vol, 10.4, 26, 0, 3, N, voeg=.8, y0=y1); bk(h, box(x0, y0, x1, y1).difference(unary_union(G) if G else Polygon()), -3.4, -dik, MORTEL)


def balkonhek(h, x0, x1, y0=955., y1=978., uit=0.):
    n = max(2, round((x1-x0)/6.2)); zaagwerk(h, x0, x1, y0+2.4, y1-2.4, n, [(.6, y0+4), (2, y0+8), (1, y0+11.4), (2, y1-8), (.6, y1-4)], uit, 1.8); bk(h, (x0, y0, x1, y0+2.8), uit+1.2, uit-3); bk(h, (x0, y1-3, x1, y1), uit+1, uit-2.6)


def prieel(g):
    """Het latwerk voor de gevel: rechte wanden en een spits gewelfde kap, links afgeschuind."""
    x0, x1, u1 = 104., 224., 73.; B = [(0, 1026), (6, 1012), (14, 1001), (24, 992), (36.5, 985)]
    for a, e in (((x0, 14), (x0, 57)), ((x0, 57), (x0+16, u1)), ((x0+16, u1), (x1, u1)), ((x1, u1), (x1, 0)), ((x0+16, -.4), (x0, 14))):
        def wand(h, l):
            d = [box(36, 1012, 72, 1083)] if l > 90 else []; vlecht(h, (1, 1027, l-1, 1080), 6.4, 1.3, -.4, gaten=d)
            for y0, y1 in ((1022, 1028), (1079, 1083)): bk(h, box(0, y0, l, y1).difference(unary_union(d) if d and y0 > 1050 else Polygon()), .8, -2.4)
            [bk(h, (x, 1027, x+2.6, 1080), .6, -2.2) for x in ([0, 33.4, 72, l-2.6] if d else [0, l-2.6])]
        wandvlak(g, a, e, wand)
    for (a, y), (e, z) in zip(B, B[1:]):                                # de kap in smalle vlakken: voor, achter en het afgeschuinde einde
        for P, bu in (([(x0+16+a*.6, u1-a, y), (x1, u1-a, y), (x1, u1-e, z), (x0+16+e*.6, u1-e, z)], (0, 1)), ([(x0+16+a*.6, a, y), (x1, a, y), (x1, e, z), (x0+16+e*.6, e, z)], (0, -1)), ([(x0+a, 57-a*.56, y), (x0+a, 14+a*.6, y), (x0+e, 14+e*.6, z), (x0+e, 57-e*.56, z)], (-1, .01)), ([(x0+a, 57-a*.56, y), (x0+16+a*.6, u1-a, y), (x0+16+e*.6, u1-e, z), (x0+e, 57-e*.56, z)], (-.7, .7)), ([(x0+a, 14+a*.6, y), (x0+16+a*.6, a, y), (x0+16+e*.6, e, z), (x0+e, 14+e*.6, z)], (-.7, -.7))):
            def vlak_(q, f): p = Polygon([f(v) for v in P]).buffer(0); vlecht(q, p, 6.4, 1.3, 0); bk(q, p.difference(p.buffer(-1.1, join_style=2)), .8, -2)
            opvlak(g, P, vlak_, bu)
    lig(g, x0+36, x1, 38, 35, 983, 986)


def schoorsteentje(g):
    """Het torentje op het dak, waarin de schoorsteen uitkomt: rok, schacht met open bogen, topgeveltjes en een spits."""
    x, u = 177., -12.; romp(g, x, 4, [(13, 905), [(13, 906), (16, 920), (24, 936), (34, 951)], (33, 952)], LEI, 0, u); romp(g, x, 4, [(12.4, 903), (16, 904), (16, 906.4), (13, 908)], N, 0, u); romp(g, x, 4, [(12.6, 861), (15.4, 862), (15.4, 864.6), (12.6, 866)], N, 0, u)
    def kant(h):
        O = [box(c-4, 876, c+4, 898).union(Polygon([(c-4, 876.2), (c-2.6, 871.6), (c, 868.6), (c+2.6, 871.6), (c+4, 876.2)])) for c in (-6, 6)]; bk(h, (-13, 865, 13, 904), 0, -3, N, O); [bk(h, q.buffer(.2), -2, -2.8, GROND) for q in O]; bk(h, (-13, 890, 13, 892), .8, -2.4, N)
        bk(h, [(-11, 862), (0, 838), (11, 862)], .6, -3, N, [Point(0, 854).buffer(3)]); veer_h(h, [(-13, 863), (0, 835), (13, 863)], 2.4, 2, -2, N); bk(h, Point(0, 854).buffer(3.1), -1, -2, GROND)
    wanden(g, x, 13, kant, VIER, u); spits_h(g, x, u, 8, [(1.6, 793), (4.6, 815), (8, 840), (11.4, 862)], 5, 4.4, LEI, rib=.6)
    for a, e in ((1, 1), (1, -1), (-1, 1), (-1, -1)): romp(g, x+a*12.6, 4, [(.2, 818), (1.7, 834), (2.4, 835.4), (1.8, 837), (1.8, 863)], N, 0, u+e*12.6)


def huis_2(g, XA=138., snede=0):
    """Het huis in zijn eigen maten: de gevel van de lange vleugel is het vlak 0, de grond ligt op y = 1083; met `snede` is de lange vleugel bij x = XA doorgezaagd."""
    M, WX0, WX1, WU = -132., 325., 438., 48.
    # ---- begane grond ----
    R = [box(229, 1000, 256, 1060)] if XA < 229 else []; D = box(283, 1000, 311, 1080); W = box(353, 1000, 394, 1062)
    def voor(h): blokwand(h, XA, WX0, 984, G2, [*R, D]); [venster_h(h, v.bounds, 2, 3, -1, 7, 2.4, 1.2, dorpel=2.6) for v in R]; deur_h(h, D.bounds, 1, -1, 6, 2.6, .62)
    voor(g)
    zet_om(g, [1, 0, 0, 0, 0, 1, 0, -WU, 0, 0, 1, 0], lambda h: (blokwand(h, WX0, 397, 984, G2, [W]), [venster_h(h, v, 2, 3, -1, 7, 2.4, 1.2) for v in ((353, 1000, 372.6, 1062), (374.4, 1000, 394, 1062))], bk(h, (372.4, 999, 374.6, 1062), 1, -6, N), bk(h, (347, 1062, 400, 1066), 3.4, -6, N)))
    wandvlak(g, (WX0, 0), (WX0, WU), lambda h, l: blokwand(h, 0, l, 984, G2)); wandvlak(g, (397, WU), (397, M), lambda h, l: blokwand(h, 0, l, 984, G2)); wandvlak(g, (397, M), (XA, M), lambda h, l: blokwand(h, 0, l, 984, G2))
    raam_l = box(41, 996, 93, 1060)                                     # de korte gevel links, van achter (0) naar voren (132)
    if not snede: wandvlak(g, (XA, M), (XA, 0), lambda h, l: (blokwand(h, 0, l, 984, G2, [raam_l]), [venster_h(h, v, 2, 4, -1, 7, 2.4, 1.2) for v in ((41, 996, 66, 1060), (68, 996, 93, 1060))], bk(h, (65.8, 995, 68.2, 1060), 1, -6, N), bk(h, (33, 1060, 101, 1064.6), 3.4, -6, N)))
    # ---- de balklaag en de lage houten verdieping ----
    ring = [((XA, 0), (WX0, 0))]+([((XA, M), (XA, 0))] if not snede else [])
    for a, e in ring:
        def band(h, l): bk(h, (-3, 976, l, 982), 3, -8); kerf(h, -2, l, 982, 985, 6, 2.4, 3, 'tand'); bk(h, (-2, 950, l, 954), 2, -8) if a[1] == 0 else None
        wandvlak(g, a, e, band)
    def laag(h, l):
        X = [l*i/9 for i in range(10)]; X[0] += 2.6; X[-1] -= 2.6; vakwand(h, X, [953, 977], 0, 6, 5)
        for i, (a, e) in enumerate(zip(X, X[1:])):                      # gezaagde vullingen: om de andere een roos en een paar gezwenkte schoren
            c, y = (a+e)/2, 965; r = min((e-a)/2-3, 8.6)
            if i % 2: bk(h, Point(c, y).buffer(r, quad_segs=5), .4, -3, HOUT, [Point(c+r*.48*math.cos(t), y+r*.48*math.sin(t)).buffer(r*.27, quad_segs=3) for t in (math.radians(45+90*j) for j in range(4))])
            else: [bk(h, LineString(vloei([(c+s*(e-a)*.36, 974), (c+s*(e-a)*.12, 970), (c+s*(e-a)*.24, 963), (c+s*(e-a)*.05, 956)], 3)).buffer(1.5), .3, -3) for s in (-1, 1)]
    wandvlak(g, (XA, 0), (WX0, 0), laag); wandvlak(g, (WX0, M), (XA, M), laag); lig(g, XA+1, WX0, -4, M+4, 976, 980)
    # ---- het dak van de lange vleugel ----
    xn, xv = (157., 120.) if not snede else (XA-4, XA-4); y9 = 948
    for s, U in ((1, 9.), (-1, -141.)):
        P = [(xn, -66, 843), (364.5, -66, 843), (310, -66+s*62.1, 930), (326, -66+s*62.1, 930), (326, U, y9), (xv, U, y9)]+([(xv, -66+s*33.6, 890)] if not snede else []); dakschild(g, P, 11, 8, PAN, dik=2.6, buiten=(0, s))
        lig(g, xv+1, 325, U-1 if s > 0 else U+5, U-6 if s > 0 else U, 947, 951)
        if s > 0:
            for x in (245, 297): dakkapel(g, x, -66+(886-843)/1.4+3, 13, 882, 876, 869, lambda y: -66+(y-843)/1.4, 4, 3, PAN, driehoek=1, over=1)
    if not snede: dakschild(g, [(157, -66, 843), (120, -32.4, 890), (120, -99.6, 890)], 11, 8, PAN, dik=2.6, buiten=(-1, .05))
    lig(g, xn, 366, -63, -69, 840.4, 845, PAN)
    if not snede:
        def top(h, l):                                                  # de geveltop van staande delen met gepunte einden en een dubbel raam
            m = l/2; v = box(m-22, 907, m+25, 946); q = Polygon([(-1, 951), (m-34, 891), (m+34, 891), (l+1, 951), (l+1, 976), (-1, 976)]).difference(v); n = 19; s = (l+2)/n
            for i in range(n): a = -1+i*s; d = box(a+.4, 880, a+s-.4, 976).intersection(q); [bk(h, e, 2, -3) for e in delen(d.difference(gat_(a+s, [(.3, 953), (1.4, 958), (.8, 962), (1.6, 966), (.3, 972)], .1)).difference(gat_(a, [(.3, 953), (1.4, 958), (.8, 962), (1.6, 966), (.3, 972)], .1)))]
            bk(h, q.buffer(-.3, join_style=2), .6, -5); R = unary_union([box(m-27, 903, m+30, 951)]+[Point(m-24+i*9, y).buffer(5, quad_segs=4) for i in range(7) for y in (904, 950)]); bk(h, R, 3.4, 1.6, WIT, [v]); [venster_h(h, w, 1, 2, 2.6, 6, 2.2, 1.1) for w in ((m-22, 907, m+.6, 946), (m+2, 907, m+25, 946))]; bk(h, (m+.4, 906, m+2.2, 947), 3, -3)
            bk(h, (m-29, 888, m+29, 893), 4, -4); [bk(h, [(m+k*33, 893), (m+k*74, 951), (m+k*74, 957), (m+k*65, 957), (m+k*30, 899)], 18, 15) for k in (-1, 1)]
        wandvlak(g, (XA, M), (XA, 0), top)
    schoorsteentje(g) if not snede else None
    # ---- de dwarsvleugel: verdieping, loggia en balkon ----
    UL = 22.; wandvlak(g, (WX0, M), (WX0, UL), lambda h, l: vakwand(h, [3, 50, 100, l-3], [912, 940, 977], 0, 6, 5.4)); lig(g, WX0, WX1, WU, M, 976.4, 981); lig(g, WX0-2, WX1+2, WU+2, WU-6, 976, 983); kerf(g, WX0, 397, 983, 985.6, 6, WU+1.4, 3, 'tand')
    def loggia(h, l): vakwand(h, [3, 13, 43, 59, 99, l-3], [908, 977], 0, 6, 5, wand=Polygon([(0, 980), (0, fw(WX0)+4), (3, 905), (376-WX0+53, 905), (l, fw(WX1)+4), (l, 980)]), gaten=[(13+2.5, 910.5, 43-2.5, 974.5), (59+2.5, 910.5, 99-2.5, 974.5)]); deur_h(h, (15.5, 910.5, 40.5, 974.5), 2, -.6, 5, 2, .7); venster_h(h, (61.5, 910.5, 96.5, 974.5), 3, 3, -.6, 5, 2.2, 1.1)
    wandvlak(g, (WX0, UL), (WX1, UL), loggia); wandvlak(g, (WX1, UL), (WX1, M), lambda h, l: vakwand(h, [3, 40, 78, 118, l-3], [931, 953, 977], 0, 6, 5.4, gaten=[box(42.7, 933.7, 75.3, 974.3)])); wandvlak(g, (WX1, UL), (WX1, M), lambda h, l: deur_h(h, (42.7, 933.7, 75.3, 974.3), 2, -.4, 5, 2, .6))
    def achterwand(h, l): c = WX1-376; q = Polygon([(0, 980), (0, fw(WX1)+4), (c, 829), (l, fw(WX0)+4), (l, 980)]); vakwand(h, [3, 28, c, 88, l-3], [875, 905, 940, 977], 0, 6, 5.4, wand=q, kruis={(0, 2): '/', (3, 2): '\\'}); venster_h(h, (c-14, 908, c-3, 937), 1, 2, -.4, 5); venster_h(h, (c+3, 908, c+14, 937), 1, 2, -.4, 5)
    wandvlak(g, (WX1, M), (WX0, M), achterwand)
    for x in (328, 376, 432):
        paal(g, (x, 912), (x, 977), 4.6, WU, WU-4.6, .7); [lig(g, x-3.2, x+3.2, WU+1, WU-5.6, y, y+3) for y in (914, 941, 952)]
        for s in (-1, 1):
            if WX0-2 < x+s*20 < WX1+2: bk(g, [(x+s*2, 912), (x+s*24, 912), (x+s*20, 915), (x+s*10, 920), (x+s*5, 930), (x+s*3.4, 942), (x+s*2, 942)], WU-1, WU-3.6)
    for a, e in ((330.4, 373.6), (378.4, 397)): balkonhek(g, a, e, uit=WU-1)
    wandvlak(g, (WX0, UL), (WX0, WU), lambda h, l: (balkonhek(h, 0, l-4), bk(h, (0, 908, l, 912), 0, -4))); wandvlak(g, (WX1, WU), (WX1, UL), lambda h, l: (balkonhek(h, 4, l), bk(h, (0, 908, l, 912), 0, -4)))
    # de geveltop van de dwarsvleugel
    v = box(359, 861, 393, 877); q = Polygon([(376-22, 863), (376+22, 863), (376+53.6, 912), (376-53.6, 912)]); n = 17; s = (WX1-WX0)/n
    for i in range(n): a = WX0+i*s; d = Polygon([(a+.4, 850), (a+s-.4, 850), (a+s-.4, 907), (a+s/2, 913), (a+.4, 907)]).intersection(q.buffer(3)).difference(v); [bk(g, e, WU+2, WU-2) for e in delen(d)]
    bk(g, q.difference(v), WU+.6, WU-4); bk(g, v.buffer(3.4, join_style=1), WU+3.2, WU+1.6, WIT, [v]); [venster_h(g, w, 1, 1, WU+2.4, 5, 1.8) for w in ((359, 861, 375.6, 877), (376.4, 861, 393, 877))]; lig(g, WX0, WX1, WU, WU-5, 907, 912)
    for k in (-1, 1): bk(g, [(376+k*21, 862.6), (376+k*66, 933), (376+k*66, 939), (376+k*60, 939), (376+k*18.6, 868)], WU+7, WU+3.6)
    lig(g, 354, 398, 77.6, 73, 860, 863.4); [lig(g, x-1.6, x+1.6, 77, WU, 861, 864) for x in (357, 395)]
    for s in (-1, 1): dakschild(g, [(376, -137, 825), (376, 53, 825), (376+s*22.3, 78, 860), (376+s*22.3, 54, 860), (376+s*67, 54, 930), (376+s*67, -139, 930), (376+s*22.3, -139, 860), (376+s*22.3, -162, 860)], 11, 8, PAN, dik=2.6, buiten=(s*.7, .05))
    dakschild(g, [(376, 53, 825), (353.7, 78, 860), (398.3, 78, 860)], 11, 8, PAN, dik=2.6, buiten=(0, 1)); dakschild(g, [(376, -137, 825), (353.7, -162, 860), (398.3, -162, 860)], 11, 8, PAN, dik=2.6, buiten=(0, -1)); lig(g, 373, 379, 53, -137, 822.4, 827, PAN)
    # het deurluifeltje naar het terras
    for s in (-1, 1): dakschild(g, [(414, -40, 888), (446, -40, 888), (446, -40+s*28, 931), (440, -40+s*28, 931)], 8, 6, PAN, dik=2, buiten=(.02, s))
    wandvlak(g, (446, -12), (446, -68), lambda h, l: (veer_h(h, [(-1, 932), (28, 888), (57, 932)], 4, 1.4, -1), bk(h, (4, 925, 52, 929), 0, -4))); [paal(g, (443, 928), (443, 1000), 4, u, u-4, .6) for u in (-15, -61)]; lig(g, 412, 446, -38.4, -41.6, 886, 889, PAN)
    hals(g, 445, -40, [(3, 888), (1.2, 884), (3.6, 880), (3.6, 877), (1, 874), (1.6, 871), (.4, 868), (.1, 860)], STAAL, 1); hals(g, 413, -40, [(3, 886), (1, 880), (.1, 861)], STAAL, 1)
    # ---- de trap, de keermuur en het hek langs het terras ----
    trap_h(g, 398, 424, WU+2, 978, G2, 14, 10.4, N); zij_ = lambda h: (bk(h, [(51, 950), (198, 1055), (198, 1057.4), (51, 952.4)], 1, -1, STAAL), [bk(h, (54+i*10.4, 953+i*7.4, 55.2+i*10.4, 984+i*7.5), .6, -.6, STAAL) for i in range(14)], bk(h, (192, 1050, 195.6, 1083), 2, -2, STAAL))
    dwars_h(g, 399.4, zij_)
    wandvlak(g, (425, M-12), (425, 205), lambda h, l: (blokwand(h, 0, l, 1004, G2, dik=22), bk(h, (-2, 999, l+2, 1004.4), 2.4, -26, N))); wandvlak(g, (425, 204), (425+34, 204), lambda h, l: blokwand(h, 0, l, 1004, G2, dik=12)); wandvlak(g, (459, 205), (459, M-12), lambda h, l: blokwand(h, 0, l, 1004, G2, dik=13))
    def hek(h, l):
        n = round(l/21); s = l/n; bk(h, (0, 970, l, 972), .8, -.8, STAAL); bk(h, (0, 996, l, 998), .8, -.8, STAAL)
        for i in range(n+1): bk(h, (i*s-.8, 968, i*s+.8, 1000), 1, -1, STAAL)
        for i in range(n): c, y = (i+.5)*s, 984; bk(h, unary_union([Point(c, y).buffer(4.4, quad_segs=5).difference(Point(c, y).buffer(3.2, quad_segs=5)), *[LineString([(c+4*a, y+4*b), (c+s/2*a, y+12*b)]).buffer(.45, cap_style=2) for a in (-1, 1) for b in (-1, 1)]]), .5, -.5, STAAL)
    wandvlak(g, (428, 64), (428, 202), hek); lig(g, 425, 459, 204, M-12, 1000, 1004, GROND)
    prieel(g)
    for x, u in ((376, 53), (376, -137)): pionnen(g, B_196, 'gevelvaan', (360, 772, 394, 826), 376.2, [(x, u, 0)], 1.1)
    snede or pionnen(g, B_196, 'torenvaan', (164, 738, 192, 794), 177.6, [(177, -12, 0)], 1.1)
    if snede:                                                           # binnenwanden, vloeren en deuren achter het snijvlak
        for v, u0, u1, m in (((XA, 978, WX0, 984.6), -10, M+10, HOUT), ((XA, 905, WX0, 909), -24, M+24, HOUT), ((XA, 1080, WX0, 1090), 0, M, N), ((XA, 1083, XA+40, 1108), 0, -14, N), ((XA, 1083, XA+40, 1108), M+14, M, N)): bk(g, v, u0, u1, m)
        def dwars_(h, l):
            T = Polygon([(0, 978), (0, 952), (33, 906), (99, 906), (132, 952), (132, 978)]); bk(h, T, 0, -6, WIT, [box(74, 914, 102, 975)]); bk(h, (0, 984, l, 1080), 0, -6, WIT, [box(48, 1012, 82, 1080)]); bk(h, [(38, 903), (66, 852), (94, 903)], 0, -6, WIT)
            for v in ((74, 914, 102, 976), (48, 1012, 82, 1080)):
                x0, y0, x1, y1 = v; bk(h, (x0-4, y0-4, x1+4, y1), 2, -5, HOUT, [box(*v)]); P = [box(x0+4, y0+5, x1-4, y0+(y1-y0)*.5), box(x0+4, y0+(y1-y0)*.56, x1-4, y0+(y1-y0)*.68), box(x0+4, y0+(y1-y0)*.74, x1-4, y1-5)]; bk(h, v, -1, -5, HOUT, P); [bk(h, p.buffer(.2), -3, -5) for p in P]; [bk(h, p.buffer(-2.4, join_style=2), -1.8, -3.4) for p in P]
            for a in (0, l-10): bk(h, (a, 980, a+10, 1080), 1, -4, WIT)
        wandvlak(g, (WX0-7, M), (WX0-7, 0), dwars_); bk(g, (XA, 984, WX0-8, 1080), -28, -32, WIT); [bk(g, (XA, y, WX0-8, y+2.4), -10, -28, HOUT) for y in (1007, 1036, 1058)]
        for s in (-1, 1): dwars_h(g, XA-3, lambda h: bk(h, [(-66, 846.6), (-66+s*75, 951.6), (-66+s*66, 951.6), (-66+s*60, 948), (-66, 853)], .8, -4, KOPS))
        kanaal(g)


def kanaal(g):
    """De schoorsteen in de doorsnede: het rookkanaal van de stookplaats tot in het torentje."""
    x, u = 224., -12.; lig(g, x-9, x+9, u+14, u+8, 866, 980, N); lig(g, x-9, x+9, u-8, u-14, 866, 980, N); lig(g, x+3, x+9, u+8, u-8, 866, 980, N); lig(g, x-12, x+12, u+16, u-16, 861, 866, N)
    spits_h(g, x, u, 8, [(1.6, 793), (4.6, 815), (8, 840), (11.4, 862)], 5, 4.4, LEI, rib=.6); pionnen(g, B_196, 'torenvaan', (164, 738, 192, 794), 177.6, [(x, u, 0)], 1.1)
    for a, e in ((1, 1), (1, -1), (-1, 1), (-1, -1)): romp(g, x+a*11, 4, [(.2, 818), (1.7, 834), (2.4, 835.4), (1.8, 837), (1.8, 863)], N, 0, u+e*13)
    dwars_h(g, x-9, lambda h: [bk(h, box(u+c-3.6, 877, u+c+3.6, 897).union(Polygon([(u+c-3.6, 877), (u+c, 869), (u+c+3.6, 877)])), 0, -1, N) for c in (-4.2, 4.2)])


def omlaag(g, dy, doe): zet_om(g, [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, -dy], doe)


def fig_2(g): huis_2(g)


def fig_2a(g): omlaag(g, 402, lambda h: keer_h(h, 90, (138, 0), (267, 0), huis_2))


def fig_2b(g): omlaag(g, 405, lambda h: keer_h(h, 90, (138, 0), (866, 0), lambda w: huis_2(w, 214, 1)))


# ---- De platte gronden ----
def fig_1b(g): plan(g, '1b', (495, 996, 612, 1147), dun=2.3, fijn=1, h=14, vloer=2, wis=[list(Point(553.4, 1121).buffer(11.4).exterior.coords)], deur=[(552, 1090.7)], deuren=[(546.4, 1139, 556.6, 1143)], trap=[wentel(553.4, 1121, 2.2, 12, 120, -200, 13)])


# ---- Fig. 1c: links van de as de begane grond, rechts de verdieping ----
def fig_1c(g):
    strook = lambda P, b: list(LineString(P).buffer(b, cap_style=2, join_style=2).exterior.coords); links = [(521, 1258), (521, 1269), (472, 1269), (472, 1318), (460.6, 1318), (441.6, 1337), (441.6, 1366), (460.6, 1384.6), (471.6, 1384.6), (471.6, 1434), (520, 1434), (520, 1468), (516, 1472), (516, 1503.6), (535, 1522.6)]
    zit = [(533.4, 1281), (533.4, 1262.6), (544, 1252), (553, 1252), (553, 1281)]; nis = [(496, 1327.6), (467, 1329.6), (454, 1342), (454, 1361), (468, 1374.6), (496, 1374.6)]; kap = [box(640.8, 1309, 676, 1396), box(554.4, 1230, 595, 1263.6), Polygon([(566.6, 1441), (589, 1441), (589, 1470.4), (584.6, 1470.4), (566.6, 1452)])]
    tafel = box(511, 1310, 553, 1322); stoel = [box(513+i*8.6, y, 519.4+i*8.6, y+7) for i in range(5) for y in (1301.6, 1323)]+[box(503, 1312.6, 510, 1319.6)]; kruis_ = [box(470, 1344, 485, 1359), [box(462, 1347, 469, 1356), box(486, 1347, 494, 1356), box(474, 1336, 482, 1343), box(474, 1360, 482, 1367)]]
    bank = Polygon([(476, 1330), (468, 1331), (455, 1344), (455, 1359), (469, 1373), (476, 1373), (476, 1369.6), (470, 1369.6), (458.4, 1358), (458.4, 1345), (470, 1333.4), (476, 1333.4)])
    plan(g, '1c', (438, 1230, 676, 1540), dun=2.6, fijn=1, h=16, vloer=2, wis=[strook(links, 1.7), zit, nis, *[list(q.exterior.coords) for q in kap], (500, 1299, 553.4, 1332), (553.6, 1439, 562.6, 1468.4), (564.5, 1233, 566, 1262), (538, 1522.4, 553, 1528)], vast=[(552, 1352)], huis=[[(478, 1275), (528, 1275), (528, 1261), (541, 1246), (553, 1246), (553, 1267), (565, 1267), (565, 1438), (553, 1438), (553, 1428), (478, 1428), (478, 1379), (464, 1379), (448, 1363), (448, 1340), (464, 1324), (478, 1324)], (562, 1267, 638, 1438), (530, 1428, 563, 1519)],
         ramen=[(635.2, 1326, 640.2, 1341), (635.2, 1364.6, 640.2, 1378)], trap=[wentel(553, 1487, 5, 23, -60, 270, 16), recht(553, 1438.6, 562.8, 1468, 7, '^')], extra=[(tafel, 7, 8.6, HOUT), (tafel.buffer(-3), 2, 7, HOUT), *((q, 2, 5.4, HOUT) for q in (*stoel, *kruis_[1])), (kruis_[0], 7, 8.6, HOUT), (kruis_[0].buffer(-4), 2, 7, HOUT), (bank, 2, 5.4, HOUT)])
    bk(g, LineString(links).buffer(.8, cap_style=2, join_style=2), 3, 0, N)                                                     # de plint om de onderbouw
    for P, bu in (([(640.4, 11, 1337), (640.4, 11, 1369), (671, 2, 1369), (671, 2, 1337)], (.3, 1)), ([(640.4, 11, 1337), (671, 2, 1337), (648, 2, 1313), (640.4, 2, 1313)], (.1, 1)), ([(640.4, 11, 1369), (671, 2, 1369), (648, 2, 1392), (640.4, 2, 1392)], (.1, 1)), ([(554.6, 11, 1263), (570, 11, 1263), (570, 2, 1234), (554.6, 2, 1234)], (.01, 1)), ([(570, 11, 1263), (592, 2, 1263), (592, 2, 1258), (570, 2, 1234)], (.1, 1)), ([(567, 9, 1441), (567, 9, 1452), (586, 2, 1470), (586, 2, 1441)], (.3, 1))): dakschild(g, P, 7, 5, LEI, dik=1.2, buiten=bu)


def fig_2c(g): plan(g, '2c', (498, 832, 608, 942), dun=1.8, soepel=1, h=14, vloer=2, wis=[(602, 830, 612, 960), (508, 828, 612, 838)], stoep=[recht(591, 900, 600, 938, 10, '^')])


@blad(B_196, 'Jachtslot en tuinmanswoning', (-26, 13), 1620)
def _(b, H):
    g = Gevel(b, H, B_196)
    for f in (fig_1, fig_1a, fig_1b, fig_1c, fig_2, fig_2a, fig_2b, fig_2c): f(g)
