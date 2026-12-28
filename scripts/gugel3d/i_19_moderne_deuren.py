"""Deel I, plaat 48: moderne deuren en poortdeuren, met bovenlichten van glas, snijwerk en smeedijzer."""
from i_18_poortdeuren import *


# ---- Hulpen ----
def spil(g, x0, x1, y, uit, r=1.7, r0=.8, staand=0, mat=STAAL):
    """Een smeedijzeren staaf met aan beide einden een spitse verdikking."""
    p = lambda a, b: (b, a) if staand else (a, b); l = min(6.6, (x1-x0)*.42); steel(g, [p(x0, y), p(x1, y)], r0, r0, uit, 1.2, mat)
    for x in (x0+l, x1-l): bol(g, *p(x, y), r, l, l, 0 if staand else 90, r*1.5, uit, 1, mat)


def krulpaar(g, x, y, d, r, uit, op=1, slag=1.45, dik=.24, kanten=(1, -1)):
    """Twee krullen aan weerszijden van een staaf op `x`; op=1: de rank komt van onder omhoog, op=0: van boven naar beneden."""
    for s in kanten: ijzerkrul(g, x+s*d, y, r, s if op else -s, 180 if s > 0 else 0, slag, uit, dik)


def bocht(g, p, uit, r=.75, n=4, mat=STAAL): steel(g, vloei(p, n), r, r*.9, uit, 1.2, mat)


def eikenblad(g, x, y, l, b, hoek, uit, mat=HOUT):
    """Een gelobd eikenblad met een nerf, de voet op (x, y)."""
    w = lambda k: b/2*math.sin(math.pi*min(1, k**.72*.97+.03))*(.62+.38*abs(math.cos(3.4*math.pi*k+.5))); r = [i/22 for i in range(23)]
    rondom(g, x, y, hoek, lambda: (g.vlak(Polygon([(x-w(k), y-l*k) for k in r]+[(x+w(k), y-l*k) for k in r[::-1]]).buffer(.3).simplify(.05), uit+1.6, -uit+1 if uit > 0 else 1, mat), steel(g, [(x, y), (x, y-l*.9)], .7, .3, uit+1.4, 1.2, mat)))


def klemmen(g, punten, b, h, uit, mat=STAAL): [g.vlak((x-b/2, y-h/2, x+b/2, y+h/2), uit, -(uit-1.4) if uit > 2 else 1, mat) for x, y in punten]


# ---- Deuren ----
def fig_1(g):
    # 1: deur in een natuurstenen omlijsting voor een bakstenen muur, met een archivolt, een sluitsteen, een kroonlijst en een trap.
    c = 312.5; Y = 383; S = 15; W = 206; R = 129; k = dict(links=0, rechts=0)
    g.baksteen((65, 93, c-W+8, 725), 70, 37.4, (), 0, .9, BAK, 14, rest=.05); g.baksteen((c+W-8, 93, 552.6, 725), 70, 37.4, (), 0, .9, BAK, 14, rest=.05); g.baksteen((c-W+8, 93, c+W-8, 138), 5, 37.4, [box(c-84, 90, c+84, 140)], 0, .9, BAK, 14, rest=.05)
    # gevelvlak in blokken met de boogstenen erin
    O = poort(c-R, c+R, 724, Y); A = [0, 16.6, 33.2, 49.9, 66.6, 83.6]; P = lambda r, a, s=1: (c+s*r*math.cos(math.radians(a)), Y-r*math.sin(math.radians(a)))
    L = [[(c-W, y), (c-R+9, y)] for y in (457, 493, 529, 565, 601, 637, 671.4, 706)]; L = L+[[(2*c-x, y) for x, y in l] for l in L]
    for s in (1, -1): L += [[(c+s*W, 248), (c+s*113, 248)], [(c+s*W, 287), (c+s*146, 287)], [(c+s*W, 333), (c+s*168, 333)], [(c+s*W, 402), (c+s*R, 402)], [(c+s*114, 200), (c+s*114, 248)], [(c+s*149.6, 248), (c+s*149.6, 287)], [(c+s*171, 287), (c+s*171, 333)]]
    voegwerk(g, (c-W, 200, c+W, 724), L, unary_union([Polygon(O), Point(c, Y).buffer(171, quad_segs=24).intersection(box(0, 0, 999, Y))]), S, 2.6, 14)
    # archivolt in elf boogstenen
    for a, b in zip(A, A[1:]):
        for s in (1, -1): p, q = (a, b) if s > 0 else (180-b, 180-a); g.vlak(ringsteen(c, Y, R, 174, q, p), S+.6, 18); g.lijst(cirkelboog(c, Y, R, q, p, stap=3), 'r1+2 r15 r.4+2 r14.4 r.4+1 k4.6+3.4 r1+.8 r4.2 h1.6+1.4 r2.4+.8', S, 0)
    # impost, kroonlijst en waterslag
    for s in (1, -1): a, b = sorted((c+s*W, c+s*R)); g.vlak((a, 383, b, 422), S+.4, 14); kap_(g, a, b, 420.6, 'r.6+1.4 t3.6+2 r.8-2.8 r12 h7+6 r1+2 r5+1.4 r1.6+.8 r3+1.4', S, 18)
    g.vlak((c-W, 135, c+W, 206), S, 14); kap_(g, c-W, c+W, 205.6, 'r1+1.6 k3+2.4 r4.6+1 z2-5 r25 h7+6 r1.6+2 r.4+21 r17.6 r.8+.8 h3.6+3 r1.8+.8 p4-29 r6 p5-18', S, 14)
    g.vlak((c-84, 109, c+84, 122), 12, 14); kap_(g, c-84, c+84, 109.4, 'p3-7', 12, 14); g.vlak((c-76, 93, c+76, 108), 3, 14)
    for s in (1, -1): [voeglijn(g, (c+s*x, 143), (c+s*x, 158), S+30.4, .7) for x in (15, 89, 164)]
    # sluitsteen
    g.vlak((c-20.4, 178, c+20.4, 206), S+12, 8); kap_(g, c-20.4, c+20.4, 205.6, 'r1+1.6 k3+2.4 r4.6+1 z2-5', S+12, 14); g.vlak((c-20.4, 160, c+20.4, 179), S+12, 8); wigsteen(g, (c-20, c+20), (c-14.6, c+14.6), [(S+18, 205.6), (S+4, 254)], -8); wigsteen(g, (c-15, c+15), (c-10.4, c+10.4), [(S+19, 210), (S+7, 250)], -8)
    # tweede dag, plint en treden
    g.vlak(poort(c-R-2, c+R+2, 724, Y), -3, 15, N, [poort(c-108.6, c+108.6, 726, Y)]); g.vlak((c-W-41, 723, c+W+38, 775), S+2, 14); kap_(g, c-W, c-R, 723.4, 'r15.4+1.2 h1.6-1', S, 14); kap_(g, c+R, c+W, 723.4, 'r15.4+1.2 h1.6-1', S, 14)
    for s in (1, -1): voeglijn(g, (c+s*204, 726), (c+s*204, 773), S+2, .8)
    for y, u, a, b, y1 in ((723, 22, c-123, c+130, 741), (741, 48, 148, 484, 758), (758, 74, 115, 519, 775), (775, 100, 60, 557, 791), (791, 126, 60, 561, 807)): g.vlak((a, y+3, b, y1), u, -(u-27) if u > 30 else 18); g.vlak((a-1, y, b+1, y+3.4), u+1.6, -(u-27) if u > 30 else 18)
    for x, y0, y1, u in ((164, 744, 757, 48), (149, 761, 774, 74), (134, 778, 790, 100), (120, 794, 806, 126)): voeglijn(g, (x, y0), (x, y1), u, .8)
    # bovenlicht: halve cirkel met spijlen en twee ringen
    u = -18; m = c+1; h = lambda r0, r1, y, uu, d=4: g.vlak(ringsteen(m, y, r0, r1, 180, 0), uu, d, HOUT); g.lijst(cirkelboog(m, Y, 108, 0, 180, stap=4), 'r3 k2+1.6 r1.4 z4-3 r.6', u, 0, HOUT); h(95, 108, Y, u-2); g.vlak(Polygon(cirkelboog(m, Y, 98, 180, 0, stap=4)), u-5, 1, GLAS); h(70.6, 73.6, 380, u-1); h(33, 36, 376, u-1); h(12.6, 15, 375, u-1); g.vlak((m-97, 375, m+97, 384), u, 4, HOUT); staaf(g, [[(m, 288), (m, 341)]], 2.6, u-1, 4, None, HOUT)
    for s in (1, -1): staaf(g, [[(m+s*44, 299), (m+s*36, 318)], [(m+s*79, 329), (m+s*62.6, 341.6)], [(m+s*23.6, 351), (m+s*10, 365)]], 2.6, u-1, 4, None, HOUT)
    kring(g, m, 375, 5.6, 'k2.6+2.2 r.6-.8', u, HOUT); g.vlak(Point(m, 375).buffer(6, quad_segs=8), u-1, 4, HOUT)
    # kalf en vleugels
    g.vlak((m-108, 383, m+108, 407), u, 6, HOUT); kap_(g, m-108, m+108, 407, 'h3+2 r1+1 h4.4+3 r1+1.4 r4.6 r1+.8 k2.4+1.6 r4-.4 r1-1', u, 6, HOUT, **k)
    g.vlak((m-108, 405, m+108, 724), u-4, 6, HOUT, [box(*sorted((m+s*12, m+s*92))[:1], 418, sorted((m+s*12, m+s*92))[1], 582) for s in (1, -1)]); g.lijst([(m-96, 717), (m-96, 407), (m+96, 407), (m+96, 717)], 'r2+2 k3+2 r1.6 r3-1', u-4, 0, HOUT); g.vlak((m-108, 716, m+108, 724), u+4, 6)
    for s in (1, -1):
        X = lambda a, b: sorted((m+s*a, m+s*b)); p, q = X(3.4, 96); f = u-1; G = box(X(12, 92)[0], 418, X(12, 92)[1], 582); V1 = box(X(11.4, 92)[0], 594, X(11.4, 92)[1], 622); V2 = [box(X(a, b)[0], 631, X(a, b)[1], 706) for a, b in ((11.4, 48.4), (53, 91.6))]; g.vlak((p, 407, q, 716), f, 5, HOUT, [G, V1, *V2]); rand_(g, G, 'r1 k1.4-1.2 r.6-1', f, 1, HOUT); g.vlak(G, f-4, 1, GLAS)
        for i in (1, 2, 3): staaf(g, [[(p+8.6+i*20, 418), (p+8.6+i*20, 582)] if s > 0 else [(q-8.6-i*20, 418), (q-8.6-i*20, 582)]], 2, f-1, 2, None, HOUT); staaf(g, [[(G.bounds[0], 418+41*i), (G.bounds[2], 418+41*i)]], 1.8, f-1.2, 2, None, HOUT)
        kap_(g, *X(11, 93), 585.6, 'r1+.6 h2+1.6 r1-.6', f, 4, HOUT); inzet(g, V1, f, 'r1 k1.6-2 r.6-1', f-3.4, HOUT, 1); g.vlak(krimp(V1, 7), f-1.4, 1, HOUT); rand_(g, krimp(V1, 3.6), 'p3.4+2 r.6', f-3.4, 1, HOUT)
        for v in V2: inzet(g, v, f, 'r1 k1.6-2 r.6-1', f-3.4, HOUT, 1); staaf(g, [[((v.bounds[0]+v.bounds[2])/2, 634), ((v.bounds[0]+v.bounds[2])/2, 704)]], 1.6, f-2.4, 1, None, HOUT)
    g.vlak((m-4, 407, m+4, 716), u+1, 5, HOUT); g.vlak((m-2, 407, m+2, 716), u+2.4, 1, HOUT)


def bladruit(g, x, y, w, uit):
    """Een vulling van twee gekruiste krullen met kleine krullen boven en onder, w is de halve breedte."""
    for s in (1, -1):
        bocht(g, [(x, y), (x+s*w*.2, y+w*.3), (x+s*w*.46, y+w*.56), (x+s*w*.76, y+w*.56), (x+s*w*.95, y+w*.3), (x+s*w*.8, y+w*.04), (x+s*w*.58, y+w*.12), (x+s*w*.62, y+w*.3), (x+s*w*.74, y+w*.26)], uit, .8, 3)
        bocht(g, [(x, y), (x+s*w*.18, y-w*.26), (x+s*w*.5, y-w*.56), (x+s*w*.98, y-w*.72)], uit, .8, 3); krulpaar(g, x, y-w*.62, w*.26, w*.17, uit, 1, kanten=(s,)); krulpaar(g, x, y+w*.76, w*.24, w*.16, uit, 0, kanten=(s,))
    ijzer(g, [(x, y-w*.7), (x, y+w)], .8, uit); bol(g, x, y, 2, 3, hoog=2.4, uit=uit+.4, mat=STAAL)
    sectie_1(g)


def sectie_1(g):
    # de doorsnede over de as van fig. 1: natuursteen, metselwerk en hout in de snede, met de dagkant, de archivolt en de sluitsteen in aanzicht erachter.
    Z = lambda *p: [(x+2.5, y) for x, y in p]; V = lambda a, b, c, d: (a+2.5, b, c+2.5, d); st = lambda p, u=12, mat=N, d=6: g.vlak(p, u, d, mat)
    # de snede: dekstukken, kroonlijst, fries, sluitsteen, dorpel en trede van natuursteen
    st(Z((594, 111), (613, 107), (613, 103), (632, 103), (632, 118.6), (594, 118.6))); st(Z((553.6, 136), (584, 131.6), (584, 125.6), (600, 119.4), (626.6, 119.4), (626.6, 156.6), (577, 156.6), (573.4, 153.4), (556.6, 158.6), (556.6, 153), (553.6, 153)))
    st(Z((577, 157.4), (612, 157.4), (612, 202.6), (584, 202.6), (584, 168), (580, 164))); st(Z((584, 203.4), (621.6, 203.4), (621.6, 265), (604, 265), (604, 250), (584, 250))); st(Z((586.6, 726), (620, 720.6), (634, 720.6), (634, 738), (586.6, 738))); st(Z((573, 739), (597, 739), (597, 755), (573, 755)))
    # het metselwerk erachter en eronder, laag voor laag
    for a, b, c, d in ((632.8, 107, 645, 118.6), (627.4, 119.4, 645, 156.6), (612.8, 157.4, 645, 202.6), (622.4, 203.4, 645, 256), (634.8, 256, 645, 261), (634.8, 720.6, 645, 738), (597.8, 739, 645, 755), (575, 755.8, 645, 804)):
        n = max(1, round((d-b)/8.1)); h = (d-b)/n
        for i in range(n):
            x = a-(9 if i % 2 else 0)
            while x < c: q = (max(a, x)+.4, b+i*h+.4, min(c, x+18)-.4, b+(i+1)*h-.4); x += 18; q[2]-q[0] > 1.6 and st(V(*q), 11, BAK)
        st(V(a+.3, b+.3, c-.3, d-.3), 9.6, MORTEL, 5)
    # in aanzicht: de sluitsteen met zijn console, de archivolt, de imposten en de blokken van de dagkant
    st(Z((564, 158.6), (577, 158.6), (584, 169), (584, 202.6), (572, 202.6), (567, 200), (567, 194), (571, 193.4), (571, 167)), 4); st(Z((569.4, 207), (584, 204), (584, 250), (579, 250), (573.6, 236), (570.4, 220)), 4); steel(g, Z((571.4, 210), (572.4, 222), (576, 238), (580, 248)), .8, .6, 4, 1.2)
    for a, b, u in ((574, 577.4, 1), (577.4, 581, 2.4), (581, 584.6, 3.6)): st(V(a, 250, b, 384), u)
    voegwerk(g, V(584.6, 250.6, 604, 384), [Z((580, y), (610, y)) for y in (260, 280, 309.4, 344.6)], None, -1, 1.2, 6, 1.6, .4); voegwerk(g, V(604, 265.6, 618.4, 384), [Z((600, y), (622, y)) for y in (320, 350)], None, -4, 1.2, 8, 1.6, .4)
    for a, y0, y1, u in ((571.4, 384.6, 387, 5), (573, 387, 393, 4), (578, 393, 398, 2.6), (581, 398, 402.6, 1.4)): st(V(a, y0, 604, y1), u); st(V(604, y0, 618.4, y1), u-3)
    voegwerk(g, V(586.4, 402.6, 604, 704), [Z((580, y), (610, y)) for y in (454.6, 489.6, 525.4, 561.4, 597.6, 633.4, 668.8)], None, -1, 1.2, 6, 1.6, .4); voegwerk(g, V(604, 402.6, 618.4, 704), [Z((600, y), (622, y)) for y in (454.6, 489.6, 525.4, 561.4, 597.6, 633.4, 668.8)], None, -4, 1.2, 8, 1.6, .4)
    st(V(584.4, 704, 604, 720.4), 1); st(V(604, 704, 620, 720.4), -2, N, 8); st(Z((581, 724), (586, 720.6), (620, 720.6), (586.6, 726), (586.6, 738), (581, 738)), 3); st(V(634.4, 261.6, 645, 720.4), -7, WIT, 10)
    # het kozijn, het kalf en de deur in de snede, met het glas ertussen
    st(V(618.6, 265.6, 623, 720), 2, HOUT); st(V(630.6, 272, 634.2, 720), 0, HOUT); st(Z((622.4, 256.6), (634, 256.6), (634, 262), (631, 268), (627, 272), (622.4, 274)), 12, KOPS); st(V(624.4, 274.6, 629.6, 283), 11, KOPS); st(V(626, 283, 628, 359), 8, GLAS); st(V(624.4, 359, 629.6, 384.6), 11, KOPS); [st(V(624.6, y-1, 629.4, y+1), 10, KOPS) for y in (316,)]
    st(Z((614.6, 388), (622, 386), (626, 383.6), (630, 386), (634, 388.6), (634, 394), (631, 398), (627, 404), (623, 401), (623, 396), (614.6, 396)), 12, KOPS); st(V(625, 404.6, 630, 414), 11, KOPS); st(V(626.4, 414, 628.4, 581), 8, GLAS); [st(V(624.8, y-1.2, 630.4, y+1.2), 10, KOPS) for y in (456, 498.6, 539)]
    for a, b in ((582, 592), (599, 612.6), (618, 631), (701, 713)): st(V(624.4, a, 630.4, b), 11, KOPS)
    for a, b in ((592, 599), (612.6, 618), (631, 701)): st(V(626, a, 629, b), 10, KOPS)
    st(Z((620, 716.6), (623, 713.4), (629.4, 713.4), (629.4, 719.6), (622, 719.6)), 12, KOPS)


def fig_2(g):
    # 2: deur met een breed geprofileerde boog, een boogveld met rad, eikenloof en linten, en vleugels met zes getraliede vakken.
    c = 838.5; Y = 356; k = dict(links=0, rechts=0); a, b = c-186, c+186; O = poort(c-103, c+103, 737, Y); G = [(119, 122), (137, 140), (217, 220), (235, 238), (315, 318), (333, 336), (411, 414), (429, 432), (506, 509), (524, 527)]
    g.vlak((a, 104, b, 736), -3, 16, N, [Polygon(O)]); y0 = 104; M = Polygon(O).union(Point(c, Y).buffer(130, quad_segs=24)).union(box(c-130, Y, c+130, 740))
    for p, q in [*G, (583, 720)]: [g.vlak(d, 0, 2) for d in delen(box(a, y0, b, p).difference(M))]; y0 = q
    # archivolt op twee voetstukken
    g.vlak(Polygon(poort(c-131, c+131, 578, Y)).difference(Polygon(O)), .4, 16); g.lijst([(c-103, 577), *cirkelboog(c, Y, 103, stap=4), (c+103, 577)], 'r3+2 r.6+1.6 r5 r.6+1.4 z4.6+2 r1+.6 h5+3 r.6+1 t4+1.4 r.6+.6 r4', .4, 0)
    for s in (1, -1):
        x = c+s*118; C = 'z8.6+5.6 r1.6+.4 p11.4-8.6 r14 r1-1'; g.vlak((x-17.6, 582, x+17.6, 736), 9, 16); kap_(g, x-17.6, x+17.6, 618, C, 9, 16); [voeglijn(g, (x-17, y), (x+17, y), 9, .8) for y in (689, 719)]; p, q = sorted((x+s*17.6, c+s*186)); kap_(g, p, q, 618, C, 0, 16, **k); kap_(g, p, q, 736, 'r9.4+7 p6-7', 0, 16, **k); g.vlak((p, 616, q, 722), 0, 16)
    # treden met de afgeronde schraapijzeropening
    g.vlak((c-101, 719, c+101, 736), 4, 16); g.vlak((c-164.5, 734, c+165, 750), 24, 16); q = lambda y0, y1: [(c-92, y1), *[(c-84-8*math.cos(math.radians(t)), y0+8-8*math.sin(math.radians(t))) for t in range(0, 91, 15)], *[(c+84+8*math.sin(math.radians(t)), y0+8-8*math.cos(math.radians(t))) for t in range(0, 91, 15)], (c+92, y1)]; g.vlak(q(725.6, 735), 6, 1); g.vlak(q(740, 750), 26, -20)
    # het houten boograam met snijwerk
    u = -10; F = Polygon([*cirkelboog(c, Y, 100.6, 180, 0, stap=4), (c+100.6, 400), (c-100.6, 400)]); g.vlak(Polygon(poort(c-104, c+104, 402, Y)), u-8, 6, HOUT); g.vlak((c-104, 400, c+104, 720), u-12, 6, HOUT); rand_(g, F, 'k2+1.8 r1.6 r3-.8 h4-1.6 r2.6 r.8+.8 k2.4+1.4 r1 h1.6-2 r.6', u, 1, HOUT); v = u-7; y = 328; kring(g, c, y, 13.6, 'k2+2.4 r1.6 h2-1.6 r.6', v, HOUT); kring(g, c, y, 5, 'k1+1.4 r.6', v, HOUT); bol(g, c, y, 3.4, 3.4, hoog=3.4, uit=v, mat=HOUT); [rondom(g, c, y, 36*i, lambda: bol(g, c, y-9.6, 1.5, 3.8, hoog=1.8, uit=v, mat=HOUT)) for i in range(10)]
    [rondom(g, c, y, 30*i+15, lambda: bol(g, c, y-20, 1.4, 1.6, hoog=1.8, uit=v, mat=HOUT)) for i in range(12)]
    for s in (1, -1):
        # linten aan een knop, gedrapeerd naar het midden
        x = c+s*63.6; kring(g, x, 328, 2.6, 'k2+2 r1.4 r.6-1', v, HOUT); lint(g, vloei([(x+s*3, 326), (x+s*4.6, 340), (x+s*2.6, 347), (x+s*8, 352), (x+s*3.6, 358), (x-s*1.6, 361), (x+s*3.6, 367), (x+s*6.4, 376)], 4), 3, v, 1.6, HOUT); lint(g, vloei([(x+s*2, 364), (x-s*4, 370), (x-s*10, 375)], 4), 2.6, v, 1.6, HOUT); bol(g, x+s*6.6, 376, 2, 2, hoog=2, uit=v, mat=HOUT); bol(g, x-s*10.6, 375.4, 2, 2, hoog=2, uit=v, mat=HOUT)
        for d, w in ((0, 7), (12, 9)): lint(g, vloei([(x-s*2, 330), (x-s*(7-d*.1), 344+d*.6), (x-s*(17-d*.4), 355+d), (x-s*32, 357.6+d), (x-s*45, 352+d), (x-s*(52-d*.2), 340+d*.4)], 5), w, v, 2, HOUT)
        [bol(g, x-s*t, yy, 1.5, 1.5, hoog=1.6, uit=v+1.4, mat=HOUT) for t, yy in ((12, 362), (20, 367.4), (30, 369.4), (40, 366.4), (47, 359))]; lint(g, vloei([(c+s*6, 344), (c+s*10, 356), (c+s*2, 366), (c-s*9, 371), (c-s*16, 376)], 4), 4, v+.6, 1.8, HOUT)
        # eikenloof
        for p, w in (([(c+s*14, 316), (c+s*26, 300), (c+s*30, 290)], 1.2), ([(c+s*18, 322), (c+s*36, 316), (c+s*50, 312)], 1.2), ([(c+s*4, 308), (c+s*3, 296), (c, 287)], 1.2), ([(c+s*17, 334), (c+s*32, 340), (c+s*46, 338)], 1.2)): steel(g, vloei(p, 3), w, .8, v, 1.2, HOUT)
        for dx, yy, l, bb, h in ((8, 300, 20, 13, 12), (20, 304, 21, 14, 30), (28, 303, 22, 14, 62), (34, 312, 22, 15, 48), (38, 320, 22, 14, 84), (22, 320, 15, 10, 66), (24, 336, 18, 12, 78), (34, 341, 20, 12, 74), (20, 342, 15, 10, 128), (38, 345, 17, 11, 104)): eikenblad(g, c+s*dx, yy, l, bb, s*h, v)
        [bol(g, c+s*dx, yy, 2.4, 3, hoog=2.8, uit=v+.6, mat=HOUT) for dx, yy in ((25, 314), (30, 330), (14, 304))]
    eikenblad(g, c, 304, 24, 15, 0, v); bol(g, c, 347, 5, 5, hoog=3, uit=v, mat=HOUT)
    # deurlijst en vleugels
    w = [(c-100.6, 577), (c-100.6, 404), (c+100.6, 404), (c+100.6, 577)]; g.lijst(w[::-1], 'k2+1.8 r1.4 r2-.8 h3-1.4 r1.6-1', u, 0, HOUT); kap_(g, c-91, c+91, 427, 'h2+1.4 r1+.8 k3+2 r4 r1-.6', u-4, 6, HOUT, **k); [g.vlak((*sorted((c+s*90, c+s*101))[:1], 576, sorted((c+s*90, c+s*101))[1], 720), -5, 14) for s in (1, -1)]; g.vlak((c-91, 709, c+91, 720), u-1, 6, HOUT)

    def vleugel(s):
        x = c+s*47; f = u-4; V = [box(x-34.6, y0, x+34.6, y0+68) for y0 in (434, 509, 583.6)]; B = box(x-34.6, 672, x+34.6, 700); p, q = sorted((c+s*6, c+s*91)); g.samen(lambda: g.vlak((p, 427, q, 710), f, 4, HOUT, [*V, B]))
        for v in V: y = (v.bounds[1]+v.bounds[3])/2; rand_(g, v, 'k2+1.8 r1.4 r1.6-1 h7-4 r1+.8 r1-1.6', f, 1, HOUT, 7); g.vlak(v, f-6.4, 1, ZWART); bladruit(g, x, y, 20, f-4.6)
        rand_(g, B, 'k2+1.8 r1.4-.8 r4-1.6 h1.6-1.4', f, 1, HOUT); g.vlak(B, f-4, 1, HOUT); piramide(g, box(x-26, 681, x+26, 691), f-4, 4, mat=HOUT)
        kap_(g, p, q, 664.4, 'r1+.8 k3+2 r1.4 h2-1.8', f, 4, HOUT, **k); kap_(g, p, q, 711, 'r3+1.6 h1.6-1', f, 4, HOUT, **k)
    for s in (1, -1): vleugel(s)
    g.vlak((c-6.6, 427, c+6.6, 716), u-2, 5, HOUT); g.schacht(c, 706, 428, 3.6, 3.6, u-2, 8, HOUT); bol(g, c, 424.6, 3, 3, hoog=4, uit=u+2, mat=HOUT)


def fig_3(g):
    # 3: poortdeur met een beslagen boogomlijsting op stijltjes, een naambord, een kroonlijst en veel smeedwerk.
    c = 319.5; Y = 1112; W = 217.5; k = dict(links=0, rechts=0); O = poort(c-123.6, c+123.6, 1456, Y); M = unary_union([Polygon(O), Point(c, Y).buffer(163, quad_segs=24), box(c-163, Y, c+163, 1456)]); L = []
    for s in (1, -1): L += [[(c+s*x, y) for x, y in l] for l in ([(220, 965), (120, 965), (100, 988)], [(220, 1017), (147, 1017), (130, 1029)], [(220, 1069), (150, 1069)], [(220, 1120), (160, 1120)], [(220, 1171.4), (160, 1171.4)], [(220, 1223), (160, 1223)], [(125, 900), (125, 965)], [(163.6, 965), (163.6, 1017)], [(187, 1017), (187, 1069)], [(76.6, 900), (54, 966)])]
    g.vlak((c-W, 828, c+W, 908), 0, 16); voegwerk(g, (c-W, 906, c+W, 1292), L, M, 0, 2.6, 16); kap_(g, c-W, c+W, 873.4, 'r.6+1 h4.6+3.4 r1+1.4 t2.6+1.8 r.4+8 r8.4 r1+.8 z6.4+3.8 r1.6+.6 p4-19', 0, 16)
    B = box(c-215, 891, c+215, 901); g.vlak((c-W, 884, c+W, 907), 4.6, 14, N, [B]); g.vlak(B, 1, 1); rand_(g, (c-W-3, 884.4, c+W+3, 906.8), 'k1.4+1.2 r1.6 h1.4-1.2', 4.6, 1); rand_(g, B, 'r.8 h1.6-2.4 r.6', 4.6, 1)
    # naambord, stevig voor de muur uit
    def bord():
        g.vlak((c-47, 910, c+47, 945), 2, 1); rand_(g, (c-47, 910, c+47, 945), 'k1.6+1.6 r1.6 r1-1 h2-1.6 r.6', 3, 1); g.vlak((c-41, 916, c+41, 939), 2.4, 1)
        for s in (1, -1):
            x = c+s*47; g.vlak([(x-s*2, 911), (x+s*6, 912), (x+s*13, 919), (x+s*21, 927.6), (x+s*13, 936), (x+s*6, 944), (x-s*2, 944)], 2, 1); ijz = lambda p: steel(g, vloei(p, 4), 1.2, .9, 2, 1.3)
            for t in (1, -1): y = 927.6; krul(g, x+s*5, y-t*12.6, 4.4, s*t, 180 if s > 0 else 0, 1.5, .3, aan=[(x, y-t*5), (x+s*.4, y-t*10)], uit=2); ijz([(x+s*8, y-t*8.4), (x+s*13, y-t*8), (x+s*17, y-t*3), (x+s*21, y)]); ijz([(x+s*2, y-t*1), (x+s*7, y-t*5), (x+s*12, y-t*4), (x+s*9, y-t*1)])
            bloem(g, x+s*5.6, 927.6, 3.4, 6, 2.4)
    dieper(g, 2.2, bord, 0, 1.2)
    # boogomlijsting: twee profielen met een beslagen band ertussen
    E = [(c-123.6, 1262), *cirkelboog(c, Y, 123.6, 180, 0, stap=4), (c+123.6, 1262)]; g.vlak(Polygon(poort(c-164, c+164, 1262, Y)).difference(Polygon(O)), .6, 16); g.lijst(E, 'r2+2 k5.4+3 r1+.8 r5.6 r1+.6 h5+3.4 r1-4.4 r9 r1+5 r4+1 h3.4+2.6 r1+.6 r1.4', .6, 0)
    for s in (1, -1): p, q = sorted((c+s*124, c+s*132)); g.lijst([(c+s*123.6, 1262), (c+s*123.6, 1316)] if s > 0 else [(c+s*123.6, 1316), (c+s*123.6, 1262)], 'r2+2 k5.4+3 r1-5', .6, 0); g.vlak((*sorted((c+s*123.6, c+s*164))[:1], 1260, sorted((c+s*123.6, c+s*164))[1], 1340), .6, 16)
    noppen = [(s*a, None) for a in (32.4, 61.8) for s in (1, -1)]+[(s, y) for y in (1120, 1187.4, 1253) for s in (1, -1)]
    for a, y in noppen:
        def blokje(x=c, yy=Y-149): g.vlak((x-6, yy-5.4, x+6, yy+5.4), 8, -6); rand_(g, (x-5.6, yy-5, x+5.6, yy+5), 'r1+.8 r.4-.6', 8, 1); piramide(g, box(x-3.4, yy-3.4, x+3.4, yy+3.4), 8, 3)
        rondom(g, c, Y, a, blokje) if y is None else blokje(c+a*149, y)
    # sluitstuk: ovaal schildje in rolwerk
    g.vlak(Polygon(vloei([(c-15, 954), (c-8, 951), (c, 953), (c+8, 951), (c+15, 954), (c+13, 963), (c+16, 973), (c+8, 977), (c, 975), (c-8, 977), (c-16, 973), (c-13, 963), (c-15, 954)], 3)).buffer(0), 11, -8); q = [(c+9*math.cos(t), 963.6+7.4*math.sin(t)) for t in (2*math.pi*i/24 for i in range(24))]; rand_(g, q, 'k2+2 r1-.8 r.4', 11, 0); bol(g, c, 963.6, 8.4, 6.8, hoog=4, uit=11)
    for s in (1, -1): [krul(g, c+s*12, yy, 3.2, t*s, 270 if t > 0 else 90, 1.3, .3, uit=11) for yy, t in ((955.6, -1), (972.4, 1))]
    # stijltjes met basement en de plint van de muur
    F = 'r17+13.6 r1.4-3 h2.6-3.6 r1.4-.6 h4.4-3.4 r1.4+1.6 t7+2 r1.4-3.6'; V = 'r34+15 h4-4.4 r62'
    for s in (1, -1):
        x = c+s*147; g.vlak((x-13, 1262, x+13, 1340), 4, 14); kap_(g, x-13, x+13, 1282, 'r1+1.4 h4-1 k7+4.4 r1-1 h3+1.4 r3+.8', 4, 14); g.vlak((x-3, 1283, x+3, 1311), 6, 1); rand_(g, (x-11, 1283, x+11, 1312), 'r1+.8 r.4-.8', 4, 1); kap_(g, x-13, x+13, 1338, 'r1.4+7 h2.6-2 r1.4-.6 h4.4-2.4 r1.4+1 t7+1.6 r1.4-3 r1.6', 4, 14)
        g.vlak((*sorted((c+s*123.6, c+s*130))[:1], 1339, sorted((c+s*123.6, c+s*130))[1], 1456), .6, 16); g.vlak((x-18.6, 1337, x+18.6, 1456), 12, 14); kap_(g, x-18.6, x+18.6, 1455.4, 'r34+4.6 h4-4.6 r61 r17.6+2.6 r.6-1', 12, 14)
        p, q = sorted((c+s*W, c+s*166)); l = dict(links=2 if s < 0 else 0, rechts=2 if s > 0 else 0); g.vlak((p, 1288, q, 1456), 0, 16); kap_(g, p, q, 1455.4, 'r34+15 h4-4.4 r62 r17+3 r1.4-3.4 h2.6-3 r1.4-.6 h4.4-3.6 r1.4+1.4 t6.6+2.6 r1.6-4 r4+.4 k4.4+3 r4-3 r4.6 k4+2.4 r1.4-2.4', 0, 16, **l)
    # de deur: kalf, vleugels, middenstijl
    u = -10; g.vlak((c-124, 1108, c+124, 1456), u-6, 6, HOUT, [box(c+s*64-31, 1156, c+s*64+31, 1322) for s in (1, -1)]); g.vlak((c-124, 1108, c+124, 1134), u, 6, HOUT); kap_(g, c-124, c+124, 1133.4, 'h3+2 r1+.8 k3+2.4 r1+.8 r5 r1+.8 k2+1.4 r5.4 r1-1', u, 6, HOUT, **k); g.vlak((c-124, 1438, c+124, 1456), u+4, 6)
    for s in (1, -1): poortvleugel(g, c+s*64.4, s, u-2)
    g.vlak((c-7.4, 1130, c+7.4, 1440), u+1, 5, HOUT); g.lijst([(c-3.4, 1420), (c-3.4, 1146), (c+3.4, 1146), (c+3.4, 1420)], 'r.6+1 k1.6+.6 r.6-.8', u+1, 0, HOUT)
    for y in (1136, 1350, 1429): g.vlak((c-8, y-8, c+8, y+8), u+4, 2, HOUT); rand_(g, (c-7.4, y-7.4, c+7.4, y+7.4), 'k1+1 r.6-.6', u+4, 1, HOUT); bloem(g, c, y, 4.4, 6, u+4, STAAL)
    # het smeedijzeren bovenlicht
    v = u; g.vlak(ringsteen(c, Y, 119, 124, 180, 0), u+1, 6, HOUT); g.vlak(Polygon(cirkelboog(c, Y, 122, 180, 0, stap=4)), v-3, 1, GLAS); top = lambda x: Y-math.sqrt(119.6**2-(x-c)**2); g.vlak((c-119, 1106, c+119, 1109), v+1, 3, STAAL)
    X = [c+22.1*i for i in range(-5, 6)]
    for i, x in enumerate(X): ijzer(g, [(x, top(x)), (x, 1107)], 1.4 if i % 3 == 2 else 1.1, v); i in (2, 5, 8) and (g.vlak((x-4, top(x)+2, x+4, top(x)+5), v+2.4, 1, STAAL), bol(g, x, top(x)+7, 2, 2, hoog=2, uit=v+1, mat=STAAL))
    for i, x in enumerate(X):
        if i % 2: [bocht(g, [(x+s*2, 1094), (x+s*5, 1090), (x+s*13, 1097), (x+s*22, 1105)], v, .7) for s in (1, -1)]; krulpaar(g, x, 1097.4, 3.4, 2.4, v+.6, 0, 1.2)
        else: [bocht(g, [(x+s*22 if abs(x+s*22-c) < 114 else x+s*8, 1108), (x+s*12, 1106), (x+s*7, 1101), (x, 1096)][1:], v, .7) for s in (1, -1)]; krulpaar(g, x, 1092.6, 4, 2.4, v+.6, 1, 1.2); [bloemblad(g, x+s*3.4, 1098, 9, 4, s*132, 1.6, v+.4, 1, STAAL) for s in (1, -1)]
    y = 1050
    for x in (X[2], X[8]):
        spil(g, x-31, x-9, y, v+1); spil(g, x+9, x+31, y, v+1); bol(g, x, y, 3.6, 9, hoog=3, uit=v+1, mat=STAAL)
        for t in (1, -1):
            for s in (1, -1): bocht(g, [(x+s*13, y), (x+s*12, y-t*6), (x+s*8, y-t*10.4), (x+s*3, y-t*9), (x+s*3, y-t*4.6), (x+s*6.4, y-t*5.4)], v+.6, .9); ijzerkrul(g, x+s*11, y-t*12.6, 3.2, s*t, 180 if s > 0 else 0, 1.4, v+.6, .26)
    for x in (X[3]+11, X[7]-11): kring(g, x, y, 5.4, 'k1+1.2 r.6', v+.6, STAAL); spil(g, x-15, x+15, y, v+1); spil(g, y-10, y+14, x, v+1, 1.6, .7, 1)
    x = c; [bol(g, x, yy, 2.4, 4.4, hoog=2.6, uit=v+1, mat=STAAL) for yy in (1025, 1074)]; bol(g, x, y, 3, 5, hoog=3, uit=v+1, mat=STAAL)
    for t in (1, -1):
        for s in (1, -1): bocht(g, [(x+s*2, y-t*25), (x+s*5, y-t*19), (x+s*10, y-t*13), (x+s*14, y-t*5), (x+s*14, y)], v+.4, .9); bocht(g, [(x+s*11, y-t*8), (x+s*8, y-t*10.6), (x+s*3, y-t*9), (x+s*3, y-t*4.6), (x+s*6.4, y-t*5.4)], v+.6, .9); krulpaar(g, x, y-t*26, 6.4, 3, v+.6, t > 0, 1.3, .28, (s,)); krulpaar(g, x+s*7.4, y-t*15.6, 4.6, 3, v+.6, t > 0, 1.3, .28, (s,))
    for s in (1, -1): bocht(g, [(c+s*59, 1034), (c+s*46, 1035.4), (c+s*37, 1032.6), (c+s*33.6, 1026), (c+s*36.6, 1021), (c+s*41, 1023.4), (c+s*38.6, 1026.6)], v+.6, .8); bocht(g, [(c+s*73, 1067), (c+s*86, 1066), (c+s*94, 1069.6), (c+s*96.6, 1076), (c+s*93, 1080), (c+s*89.6, 1076.6), (c+s*92.6, 1074)], v+.6, .8); bocht(g, [(c+s*110, 1082), (c+s*114, 1078.6), (c+s*117, 1082), (c+s*113.6, 1085)], v+.6, .8)


def poortvleugel(g, x, s, f):
    """Een vleugel van fig. 3: bovenpaneel met roset, achthoekig venster met smeedwerk, greep en een onderpaneel. `s` is de kant, `f` het voorvlak."""
    X = lambda a, b: sorted((x+s*a, x+s*b)); p, q = X(-56, 57); V = box(x-43, 1144, x+43, 1334); B = box(x-41.6, 1369, x+41.6, 1419); g.samen(lambda: g.vlak((p, 1134, q, 1440), f, 4, HOUT, [V, B])); rand_(g, V, 'k2.4+2 r1.6 r3-1 h2-1.6 r.8', f, 1, HOUT)
    a = 36; T, H, K = box(x-30, 1158, x+30, 1172), Polygon([(x-32, 1197), (x-16, 1179), (x+16, 1179), (x+32, 1197), (x+32, 1282), (x+16, 1300), (x-16, 1300), (x-32, 1282)]), box(x-30, 1306, x+30, 1321); d = f-1; g.samen(lambda: g.vlak((x-36, 1151, x+36, 1327), d, 3, HOUT, [T, H, K])); rand_(g, (x-36, 1151, x+36, 1327), 'r1+.8 h2-1.4', d, 1, HOUT)
    inzet(g, T, d, 'k1+.8 r.6 h1-1.8 r.4', d-1.6, HOUT, 1); inzet(g, K, d, 'k1+.8 r.6 h1-1.8 r.4', d-1.6, HOUT, 1); kap_(g, x-34, x+34, 1177.6, 'r1+.8 r1.6 r.6-.8', d, 3, HOUT); kap_(g, x-34, x+34, 1304.4, 'r1+.8 r1.6 r.6-.8', d, 3, HOUT); rand_(g, H, 'k1.4+1.2 r1 h1.4-2.4 r.6', d, 1, HOUT); g.vlak(H, d-3.6, 1, GLAS)
    [(g.vlak(Point(x+a_*28, y).buffer(2.6, quad_segs=6), d+.6, 1, WIT), kring(g, x+a_*28, y, 2.4, 'k.8+1 r.4-.4', d, HOUT)) for a_ in (1, -1) for y in (1183, 1296)]
    kring(g, x, 1165, 3.6, 'k1.6+1.8 r1-1', d-1.6, HOUT); bol(g, x, 1165, 2.6, 2.6, hoog=2, uit=d-1.6, mat=HOUT); [loofblad(g, vloei([(x+t*7, 1167), (x+t*16, 1163.6), (x+t*28, 1165.6)], 3), 5, 8, d-1.6, 0, HOUT, 1.8) for t in (1, -1)]
    # greep
    y = 1313.6; steel(g, [(x-19, y), (x+19, y)], 1.6, 1.6, d, 1.4, STAAL); [bol(g, x+t*16, y, 5.2, 5, hoog=5, uit=d-1, mat=STAAL) for t in (1, -1)]; [bol(g, x+t*5.4, y, 2.6, 4, 4, 90, 3, d-.4, 1, STAAL) for t in (1, -1)]; [bol(g, x+t*22, y, 1.8, 3, 3, 90, 2, d-.4, 1, STAAL) for t in (1, -1)]
    # smeedwerk in het venster
    v = d-2; ijzer(g, [(x, 1181), (x, 1298)], 1.1, v); [ijzer(g, [(x-30, y), (x+30, y)], .7, v) for y in (1200, 1278.4)]; [spil(g, 1196, 1283, x+t*15.4, v+.6, 1.6, 1.1, 1) for t in (1, -1)]
    for t in (1, -1):
        [staaf(g, [[(x, y1), (x+t*15, y0)]], .9, v+1, 1) for y0, y1 in ((1184, 1198), (1295, 1280))]; [krulpaar(g, x+t*14, yy, 2.6, 2.2, v+.4, o, 1.2, .3, (t,)) for yy, o in ((1187.4, 0), (1291.6, 1))]; [krulpaar(g, x+t*27, yy, 0, 2.4, v+.4, o, 1.2, .3, (t,)) for yy, o in ((1203.6, 0), (1275, 1))]; kring(g, x+t*22.6, 1239, 4.6, 'k.9+1.1 r.5', v+.6, STAAL); spil(g, *sorted((x+t*8, x+t*30)), 1239, v+1, 1.7, .8)
        for r in (1, -1): y = 1239; bocht(g, [(x+t*1.4, y-r*23), (x+t*7, y-r*15), (x+t*13, y-r*7), (x+t*14, y)], v+.4, .85); bocht(g, [(x+t*12, y-r*4), (x+t*9, y-r*9), (x+t*3.4, y-r*9), (x+t*3, y-r*5), (x+t*6, y-r*5)], v+.6, .85); krulpaar(g, x, y-r*26, 6, 3, v+.6, r > 0, 1.3, .28, (t,)); krulpaar(g, x+t*7, y-r*16, 4.6, 3, v+.6, r > 0, 1.3, .28, (t,))
    [bol(g, x, yy, 2.4, 4, hoog=2.6, uit=v+1, mat=STAAL) for yy in (1216, 1262)]; bol(g, x, 1239, 3, 5, hoog=3.4, uit=v+1, mat=STAAL)
    # onderpaneel en regels
    rand_(g, B, 'k2+1.8 r1.4 r2-1 h5-4 r1.4+.8 r.8-.6', f, 1, HOUT, 5); g.vlak(B, f-3.4, 1, HOUT); rand_(g, krimp(B, 14), 'p4+2.4 r.6', f-3.4, 1, HOUT); g.vlak(krimp(B, 18), f-1.2, 1, HOUT); kap_(g, p, q, 1356, 'h2.4+1.6 r1+.8 k3+2 r2 r1-1', f, 4, HOUT, links=0, rechts=0); kap_(g, p, q, 1440, 'r4+2.4 r1-.8 h2.6-1.4', f, 4, HOUT, links=0, rechts=0)


def fig_4(g):
    # 4: ijzeren poort in een stenen boog, met een console als sluitsteen en een bovenlicht vol krullen.
    c = 838.5; Y = 1094; W = 188.5; k = dict(links=0, rechts=0); O = poort(c-117, c+117, 1457, Y); M = unary_union([Polygon(O), Point(c, Y).buffer(134, quad_segs=24), box(c-134, Y, c+134, 1457)]); L = []
    for s in (1, -1): L += [[(c+s*x, y) for x, y in l] for l in ([(97.4, 910), (97.4, 933), (66, 985)], [(200, 1002.4), (140, 1002.4), (111, 1019.6)], [(200, 1067), (141, 1069), (128, 1077)], [(200, 1131), (130, 1131)], [(141.6, 930), (141.6, 1002.4)], [(181, 1002.4), (181, 1068)], [(179, 1131), (179, 1197)], [(200, 1366.6), (130, 1366.6)])]
    g.vlak((c-W, 806, c+W, 914), 0, 16); kap_(g, c-W, c+W, 867, 'r1+1 h4+3 r1+.8 r3.6 r1+.8 r8+.6 r.6+5 r7.4 r1+.8 h3+2.4 r2+.8 r10-3 r1+1 k3+2 r2.6+.8 r1-3 p6-13.6', 0, 16, **k)
    voegwerk(g, (c-W, 912, c+W, 1457), L, unary_union([M, *[box(*sorted((c+s*98, c+s*W+s))[:1], 912, sorted((c+s*98, c+s*W+s))[1], 935.4) for s in (1, -1)]]), 0, 2.6, 16)
    for s in (1, -1):
        # verdiepte band, borstwering met een spiegel en de plint
        p, q = sorted((c+s*98, c+s*W)); w = [(c+s*W, 935.3), (c+s*98, 935.3), (c+s*98, 914), (c+s*W, 914)]; g.vlak((p, 912, q, 935.6), -5, 16); g.lijst(w[::-1] if s > 0 else w, 'r2+5 k2+1 r1-.6 h2.4-2 r2.4-3', -5, 0)
        p, q = sorted((c+s*134, c+s*W)); kap_(g, p, q, 1206.4, 'r1+.8 h2.6+2 r1+.8 r1.4+.6 k2+1.4 r1.6', 0, 16, **k); w = [(c+s*W, 1267), (c+s*143, 1267), (c+s*143, 1225), (c+s*W, 1225)]; (g.vlak([(c+s*W, 1219.4), (c+s*135.6, 1219.4), (c+s*135.6, 1272), (c+s*W, 1272)], 1.6, 14), g.vlak((*sorted((c+s*143, c+s*W))[:1], 1227, sorted((c+s*143, c+s*W))[1], 1265), 4.4, 1), g.lijst([(c+s*W, 1265), (c+s*143, 1265), (c+s*143, 1227), (c+s*W, 1227)][::s], 'r.2+4 p7.4-3.8', .4, 0))
        kap_(g, p, q, 1306.6, 'r1.4+5 h3-1.4 r10-.6 r1.4+1.2 k2.6+1.6 r1.6-.6 r3+.8 r1+.8 k3+2 r3+.8 r1-3', 0, 16, **k); g.vlak((p, 1300, q, 1414), 2.4, 16); g.vlak((p, 1412, q, 1457), 5, 16); kap_(g, p, q, 1421, 'r3+1.4 h5.6-4', 5, 16, **k)
        p, q = sorted((c+s*116.6, c+s*136)); g.vlak((p, 1272, q, 1457), 6, 16)
    # archivolt met teruglopende voet
    g.vlak(Polygon(poort(c-134, c+134, 1272, Y)).difference(Polygon(O)), .4, 16); g.lijst([(c-117, 1271), (c-117, Y), *cirkelboog(c, Y, 117, 180, 0, stap=4)[1:-1], (c+117, Y), (c+117, 1271)], 'r1.4+1.4 r.6+1.4 r5.4 r1+1 r.6+.6 h3+2 r.8+.8 k2.4+1.4 r1.6 r.6+.8 r.8', .4, 0)
    # de console als sluitsteen
    g.vlak((c-22, 912.6, c+22, 926), 17, -1); rand_(g, (c-22, 912.6, c+22, 926), 'r1+.8 h1.4-1 r.6', 17, 1); [g.vlak((*sorted((c+s*20.6, c+s*23.4))[:1], 915.6, sorted((c+s*20.6, c+s*23.4))[1], 926), 14, -1) for s in (1, -1)]; wigsteen(g, (c-17, c+17), (c-14, c+14), [(15, 924), (13, 936), (6.6, 960)], -1); [g.vlak((c+x-2.6, 925, c+x+2.6, 934), 16, -8) for x in (-10, 0, 10)]
    q = [(c+9.6*math.cos(t), 944+6.4*math.sin(t)) for t in (2*math.pi*i/24 for i in range(24))]; rand_(g, q, 'k1.8+1.8 r1-.6 r.4', 12, 0); bol(g, c, 944, 9.4, 6.2, hoog=4, uit=11)
    for s in (1, -1): krul(g, c+s*5, 936.6, 3, -s, 270, 1.4, .3, aan=[(c+s*14, 934), (c+s*10, 938.6)], uit=13); krul(g, c+s*13, 957, 3, s, 180 if s > 0 else 0, 1.4, .3, aan=[(c+s*14.6, 944), (c+s*14, 950)], uit=9); bol(g, c+s*14, 944, 2, 6, hoog=3, uit=10); steel(g, vloei([(c, 958), (c+s*5, 954), (c+s*10, 957), (c+s*17, 952)], 3), 1.2, .8, 9, 1.2)
    # de poort van ijzer
    u = -8; f = u; top = lambda x: Y-math.sqrt(113.6**2-(x-c)**2); g.lijst(cirkelboog(c, Y, 117, 0, 180, stap=4), 'r1.4 k1.4+1.4 r1-1', u, 0, STAAL); g.vlak(ringsteen(c, Y, 113.4, 117, 180, 0), u-1, 4, STAAL); g.vlak(Polygon(cirkelboog(c, Y, 115, 180, 0, stap=4)), u-4, 1, GLAS); g.vlak((c-117, 1088, c+117, 1114), u, 5, STAAL); kap_(g, c-117, c+117, 1113, 'r1.4+.8 k2+1.4 r1-.6 r7 r1+1 h3+2 r2+.8 k2+1.4 r3 r1-1.4', u, 5, STAAL, **k); g.vlak((c-117, 1441, c+117, 1457), u+4, 6)
    v = u-1; X = [c+30.9*i for i in range(-3, 4)]
    for i, x in enumerate(X):
        d = i % 2; ijzer(g, [(x, top(x)), (x, 1088)], 2 if d else 1.1, v); d and (g.vlak((x-4, top(x)+2, x+4, top(x)+4.6), v+2.6, 1, STAAL), bol(g, x, 1085.6, 3.2, 2.4, hoog=2.4, uit=v+1, mat=STAAL))
        kn = [s for s in (1, -1) if abs(x+s*24-c) < 104]
        if d:
            for s in kn:
                bocht(g, [(x+s*3.4, 1061.4), (x+s*7.4, 1063.6), (x+s*8.6, 1060), (x+s*4.4, 1056.6), (x+s*10, 1055.6), (x+s*17, 1060), (x+s*19, 1068), (x+s*17, 1076), (x+s*10, 1080.6), (x+s*4, 1079), (x+s*3.6, 1074), (x+s*8, 1073.4), (x+s*7.6, 1076)], v+.6, .85); krulpaar(g, x, 1044.6, 6.4, 3.8, v+.6, 1, 1.4, .24, (s,)); bocht(g, [(x+s*2.4, 1047), (x+s*3, 1052), (x+s*8, 1055.6), (x+s*17, 1055)], v+.6, .8); bloemblad(g, x+s*6, 1055.6, 7, 3, s*90, 1.4, v+1, 1, STAAL)
                bocht(g, [(x+s*15.6, 1079), (x+s*15.6, 1086), (x+s*20.6, 1088), (x+s*25, 1084.6), (x+s*22.4, 1081), (x+s*19.6, 1083.6)], v+.6, .8)
        else:
            [kring(g, x, 1068, 11.6, 'k1+1.2 r.7', v+.6, STAAL)] if i in (2, 4) else [bocht(g, [(x+s*1, 1056), (x+s*8, 1058.6), (x+s*12, 1068), (x+s*8, 1077.6), (x+s*1, 1080)], v+.6, .85) for s in kn]
            for s in kn: spil(g, *sorted((x+s*2, x+s*20)), 1068, v+1, 1.9, .9)
            i in (2, 4) and [bloemblad(g, x, 1068+o*2, 6, 3.4, h, 1.4, v+1, 1, STAAL) for o, hs in ((-1, (-35, 0, 35)), (1, (145, 180, 215))) for h in hs]
    x = c; krulpaar(g, x, 998, 6, 3.6, v+.6, 1, 1.4, .26); krulpaar(g, x, 1010.6, 6.4, 3.6, v+.6, 1, 1.4, .26); krulpaar(g, x, 1029.4, 8, 3.4, v+.6, 0, 1.4, .26); krulpaar(g, x, 1033.6, 4.4, 2.6, v+.6, 0, 1.3, .26); [steel(g, [(x+s*1.4, 1010), (x+s*7.6, 1001)], .8, .8, v+.4, 1.2, STAAL) for s in (1, -1)]; bol(g, x, 1013, 4, 1.8, hoog=2.4, uit=v+1, mat=STAAL)
    for s in (1, -1):
        bocht(g, [(x+s*1, 1013), (x+s*7, 1021), (x+s*16, 1024.4), (x+s*25, 1021.6), (x+s*30.6, 1013), (x+s*34, 1006), (x+s*42, 1002.6), (x+s*50, 1002.6), (x+s*56, 1006), (x+s*60.6, 1012)], v+.6, .9); spil(g, 1016.6, 1031, x+s*14.6, v+1.4, 1.5, .8, 1); spil(g, 995.6, 1009, x+s*46, v+1.4, 1.5, .8, 1); w = x+s*30.9; b = x+s*61.8
        ijzerkrul(g, w-s*6.6, 1010.6, 3.6, -s, 0 if s > 0 else 180, 1.4, v+.6, .26); ijzerkrul(g, w+s*7, 1015, 3.6, -s, 180 if s > 0 else 0, 1.4, v+.6, .26); ijzerkrul(g, b-s*7, 1015, 3.6, s, 0 if s > 0 else 180, 1.4, v+.6, .26); ijzerkrul(g, b+s*6.4, 1010.4, 3.4, s, 180 if s > 0 else 0, 1.4, v+.6, .26)
        # de hoekkrullen
        bocht(g, [(c+s*92, 1068), (c+s*99, 1072), (c+s*107, 1076), (c+s*111, 1082), (c+s*106, 1087), (c+s*100, 1084), (c+s*101, 1078.6), (c+s*105, 1080)], v+.6, .85); bocht(g, [(c+s*92.6, 1064), (c+s*96, 1056), (c+s*101, 1053), (c+s*105.4, 1057), (c+s*102, 1061), (c+s*99.6, 1058)], v+.6, .85); bocht(g, [(c+s*98, 1053), (c+s*101.6, 1046), (c+s*98, 1041), (c+s*94, 1044), (c+s*97, 1047)], v+.6, .8)

    def vleugel4():
        # een vleugel uit platte staven met klampen en vier getraliede vakken; de linkervleugel staat in de afbeelding op x 723-833
        a, b = c-115.6, c-5.6; H = [box(c-91.6, 1138+74.4*i, c-30.4, 1191.6+74.4*i) for i in range(4)]; g.samen(lambda: g.vlak((a, 1113, b, 1441), f-2, 3, STAAL, H)); w = (a, 1113.4, b, 1440.6); rand_(g, w, 'r2+1 r1-.6 r5 r1+1 k1.6+1.2 r1.4-.6 h1.4-1', f-2, 1, STAAL)
        klemmen(g, [(x, 1127+37.3*i) for x in (a+5, b-5) for i in range(9)]+[(x, y) for y in (1117.6, 1436.6) for x in (c-102, c-61, c-20)], 6, 5, f+1.6); g.vlak((c-106.6, 1124, c-15.4, 1431), f-1, 1, STAAL, [box(c-99.6, 1131+74.4*i, c-22.4, 1198.6+74.4*i) for i in range(4)])
        klemmen(g, [(x, y+74.4*i) for i in range(4) for x in (c-102.6, c-19.4) for y in (1127, 1148, 1180)]+[(x, 1127+74.4*i) for i in range(5) for x in (c-81, c-41.6)], 5, 4, f+1.2)
        for i, h in enumerate(H):
            rand_(g, h.buffer(6.6, join_style=2), 'k1.6+2 r1.4 r1-.8 h2-1.2 r.6', f-2, 1, STAAL); g.vlak(h, f-6, 1, GLAS); x, y = c-61, 1164.8+74.4*i; ijzer(g, [(x, y-26), (x, y+26)], 1.7, f-3); bol(g, x, y, 3.2, 3.6, hoog=3.4, uit=f-2, mat=STAAL); [bol(g, x, y+t*25, 2.6, 1.8, hoog=2, uit=f-2, mat=STAAL) for t in (1, -1)]
            for s in (1, -1):
                spil(g, *sorted((x+s*9, x+s*30)), y, f-2.4, 1.6, .8)
                for t in (1, -1): bocht(g, [(x+s*17, y), (x+s*14, y-t*7), (x+s*8, y-t*11.6), (x+s*2.6, y-t*9), (x+s*3.6, y-t*4.6), (x+s*8, y-t*5.4), (x+s*6.4, y-t*7.6)], f-3, .85); bocht(g, [(x+s*17, y), (x+s*22, y-t*8), (x+s*30, y-t*11.6)], f-3, .85); bocht(g, [(x+s*14.6, y-t*7), (x+s*11, y-t*15), (x+s*12.4, y-t*22), (x+s*18, y-t*25), (x+s*22.6, y-t*21), (x+s*19.6, y-t*17), (x+s*16.4, y-t*20)], f-3, .85); bocht(g, [(x+s*30, y-t*3.6), (x+s*25.6, y-t*6.6), (x+s*30, y-t*9)], f-3, .6)
        spil(g, c-33, c-6, 1314, f+2, 2.6, 1.2)
    beide(g, c, vleugel4); g.vlak((c-6.4, 1113, c+6.4, 1441), f-1, 4, STAAL); g.lijst([(c-4, 1440), (c-4, 1114), (c+4, 1114), (c+4, 1440)], 'r.8+1.2 r1.2 r.4-.6', f-1, 0, STAAL); [bol(g, c, 1118+6.2*i, 2.8, 2.8, hoog=2.8, uit=f-1, mat=STAAL) for i in range(53)]


@blad('051L', 'Moderne deuren en poortdeuren: een deur met trap en kroonlijst, een boogdeur met snijwerk en twee poorten met smeedijzer', (16, 6), 1470)
def _(b, H):
    g = Gevel(b, H)
    for f, d in ((fig_1, 1.3), (fig_2, 1.5), (fig_3, 1.4), (fig_4, 1.4)): dieper(g, d, lambda: f(g))
