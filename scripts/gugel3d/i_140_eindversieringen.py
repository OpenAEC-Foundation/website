"""Gugel, plaat IV.2: eindigingsvormen. Gesneden en gedraaide ondereinden van hangstijlen, uitgezaagde schutplankjes en een houten erker onder een overstekend dak."""
from i_139_balkprofielen import *

B_140 = '174L'
VIER = (45, 135, 225, 315)


# --- Hulpen voor stijlen en gedraaide of gesneden einden ----------------------------------
def om_het_midden(cx, links, boven=()):
    """Een omtrek uit zijn linker rand (van boven naar beneden), gespiegeld om x = cx; `boven` is de afgebroken bovenkant van links naar rechts."""
    w = trek_(*links); return Polygon([*w, *[(2*cx-x, y) for x, y in w[::-1] if x < cx-.01], *boven[::-1]]).buffer(0)


def gespiegeld(Q, c):
    """Hetzelfde vlak aan de andere kant van de as x = c."""
    f = lambda r: [(2*c-x, y) for x, y in r.coords]; return unary_union([Polygon(f(e.exterior), [f(i) for i in e.interiors]).buffer(0) for e in delen(Q)])


def breuk(x0, x1, y, diep=5., n=9, zaad=0, rand=0.):
    """Een afgebroken kopse kant: een onregelmatige golflijn van x0 naar x1; over de breedte `rand` van een schuine kant blijft hij recht."""
    if rand: return [(x0, y), (x0+rand+.4, y), *[(x, h) for x, h in breuk(x0+rand+.4, x1-rand-.4, y, diep, n, zaad)[1:-1]], (x1-rand-.4, y), (x1, y)]
    return vloei([(x0+(x1-x0)*i/(n-1), y+diep*(.5+.5*math.sin(i*2.1+zaad)*math.cos(i*.9+zaad*.7))*(1 if 0 < i < n-1 else 0)-(diep*.7 if i in (0, n-1) else 0)) for i in range(n)], 3)


def stijl_(g, cx, b, boven, onder, bil=(), dik=None, afgebroken=1, **k):
    """Een staande stijl van `b` breed; `bil` = [(van y, tot y, breedte[, stopjes])] zijn de afgeschuinde ribben, voor en achter gelijk."""
    x0, x1 = cx-b/2, cx+b/2; Q = om_het_midden(cx, [(x0, boven), (x0, onder), (cx, onder)], breuk(x0, x1, boven, 5, 9, cx, max((v[2] for v in bil if v[0] <= boven), default=0))[1:-1] if afgebroken else ())
    L = [((x, v[0]), (x, v[1]), v[2], None, v[3] if len(v) > 3 else 1) for v in bil for x in (x0, x1)]; return hout(g, Q, dik or b, L, draad=90, **k)


def hoekrol(g, cx, b, f, y, r, u=0., mat=N):
    """Een rolletje dwars over elke afgeschuinde ribbe van een vierkante stijl van `b` breed met schuine kanten van `f`."""
    d = (b-f)/math.sqrt(2); om_54(g, cx, u, VIER, lambda h: h.zet(mat, 1, round(cx-f/math.sqrt(2)+r*.9, 2), round(cx+f/math.sqrt(2)-r*.9, 2), [round(v, 2) for i in range(12) for a in [math.pi*i/6] for v in (-u-d+r*math.cos(a), g.H-y+r*math.sin(a))]))


def nagel_(g, x, y, r, uit, n=4, mat=N):
    """Een houten nagel met een ronde kop waarin een roosje van n blaadjes staat."""
    schijf(g, x, y, [(r, 0), (r, r*.22), (r*.9, r*.32), (r*.78, r*.32), (r*.7, r*.12), (0, r*.12)], uit, mat); p = [Point(x+r*.36*math.cos(a), y+r*.36*math.sin(a)).buffer(r*.23, quad_segs=5) for i in range(n) for a in [2*math.pi*i/n]]; g.vlak(unary_union([*p, Point(x, y).buffer(r*.26, quad_segs=4)]), uit+r*.3, 1-uit, mat, klein=.2)


def kops_balk(g, x0, y0, x1, y1, voor, achter, mat=N):
    """Een balk die naar de kijker toe loopt: het hout met de nerf in de diepte en voorop het kopse zaagvlak."""
    m = (x0+x1)/2; rondom_as(g, m, 0, 90, lambda: houtstuk(g, [(box(m-voor+.5, y0, m+achter, y1), (x1-x0)/2, (x1-x0)/2)], x1-x0, None, 0, mat)); g.vlak((x0+.05, y0+.05, x1-.05, y1-.05), voor, .6-voor, KOPS)


def in_stand(g, cx, cy, draai, helling, doe):
    """Zet een stuk schuin voor de kijker: `draai` graden om de staande as door (cx, cy), daarna `helling` graden van onderen gezien."""
    i = len(g.b.d); doe(); s = g.b.d[i:]; del g.b.d[i:]; t, f = math.radians(draai), math.radians(helling); c, n, p, q = math.cos(t), math.sin(t), math.cos(f), math.sin(f); z = g.H-cy
    M = np.array([[c, -n, 0], [p*n, p*c, q], [-q*n, -q*c, p]]); o = np.array([cx, 0, z])-M@np.array([cx, 0, z]); g.b.d.append({'g': s, 'm': [round(float(v), 5) for r, w in zip(M, o) for v in (*r, w)]})


def blad_(g, cx, u, P, dik=2.4, mat=N):
    """Een omgebogen blad dat van de as naar voren wijst: P = [(afstand tot de as, y, halve breedte), ...]."""
    for (r0, y0, b0), (r1, y1, b1) in zip(P, P[1:]):
        k = (b1-b0)/(r0-r1); a = b0+k*(r0+u)                              # halve breedte op diepte d = -u-r is a+k*d
        g.zet(mat, 1, round(cx-a, 3), round(cx+a, 3), [round(v, 3) for v in (-u-r0, g.H-y0, -u-r1, g.H-y1, -u-r1, g.H-y1-dik, -u-r0, g.H-y0-dik)], round(-k, 5), round(k, 5), 0)


def op_welving(g, D, diepte, dik=1.2, stap=2.5, mat=N, zak=3.):
    """Leg een plat ornament op een vlak dat van boven naar beneden gebogen is: `diepte(y)` is de uitsprong van dat vlak."""
    for d in delen(D):
        x0, y0, x1, y1 = d.bounds; n = max(1, round((y1-y0)/stap))
        for i in range(n):
            a, b = y0+(y1-y0)*i/n, y0+(y1-y0)*(i+1)/n; u, v = diepte(a), diepte(b); k = (u-v)/(b-a); o = -(v+dik)+k*(g.H-b)      # voorkant op hoogte z: o-k*z
            for q in delen(d.intersection(box(x0-1, a, x1+1, b))):
                for w in halveer(q, 40):
                    if w.area > .05: g.zet(mat, 0, round(o, 2), round(o+dik+zak, 2), [round(c, 2) for x, y in list(w.exterior.coords)[:-1] for c in (x, g.H-y)], round(-k, 5), round(-k, 5), 1)


# --- Fig. 1 tot 5: hangstijlen met een gesneden einde -------------------------------------
@van(HOUT)
def fig_1(g):
    Q = om_het_midden(175, [(140, 181), (140, 266.4), (143.6, 266.4), (143.6, 278.6, -.95), (140, 278.6), (140, 285), (147, 292), (154.8, 291, -.55), (154.8, 334.6), (160, 340.4), (164, 336.6), (175, 350)], breuk(140, 210, 181, 5, 9, 1, 4)[1:-1])
    hout(g, Q, 40, [((140, 181), (175, 350), 4, None, 0), ((210, 181), (175, 350), 4, None, 0)], draad=90); nagel_(g, 174, 277, 8.4, 20)


@van(HOUT)
def fig_2(g):
    L = om_het_midden(316.5, [(263, 166), (263, 245), [(270, 246.6), (277, 253), (281, 262), (279.6, 270)], (275, 274.6), [(271.6, 283), (270.4, 292), (273, 304), (281, 317), (291, 330), (299, 342), (301.4, 351), (299, 357)], (294, 360), (294, 364.6), (302.6, 365), [(301, 371), (303.6, 378), (309, 384), (313, 390)], (313, 397), (316.5, 397)], breuk(263, 370, 166, 6, 11, 2, 4)[1:-1])
    gat = unary_union([Point(308.4, 288).buffer(8, quad_segs=9), Point(324.6, 288).buffer(8, quad_segs=9), om_het_midden(316.5, [(311.6, 284), (311.6, 295), (305.6, 303, .5), [(308.6, 311), (316.5, 322)]])]); L = L.difference(gat)
    for s in (0, 1):
        Q = max(delen(L.intersection(box(200, 0, 316.2, 999) if not s else box(316.8, 0, 420, 999))), key=lambda d: d.area); m = lambda x: 633-x if s else x; hout(g, Q, 44, [((m(263), 166), (m(313), 397), 4, None, 0), ((m(316.2), 283.8), (m(316.2), 321.6), 2.6)], draad=90)
    kops_balk(g, 290, 169, 342, 217, 44, 62)


@van(HOUT)
def fig_3(g):
    def maak():
        P = [(-13, 283.5), (-13.5, 279), (-19, 274), (-20, 268), (-25, 266), (-27, 259), (-27, 201)]; D = [*P, *[(-d, y) for d, y in P[::-1]]]; q = [round(v, 2) for d, y in D for v in (d, g.H-y)]
        g.zet(N, 1, 572-155.5, 572+184, q, -1.2, 0, 0); g.zet(KOPS, 1, 572-156.1, 572-155.4, [round(v, 2) for d, y in Polygon(D).buffer(-.05, join_style=2).exterior.coords[:-1] for v in (d, g.H-y)], -1.2, -1.2, 0); g.zet(KOPS, 1, 572+183.9, 572+184.5, q)       # het doorgesneden zolderbint
        S = [(-47, 288), [(-46, 298), (-37, 312), (-27, 326), (-21.6, 339)], (-22.4, 348), (-16, 356.6), (-16, 368), (-.4, 368), (-.4, 283.7), (-27.2, 283.7), (-27.2, 187)]
        for s in (1, -1):                                               # de twee stijlen klemmen het bint
            Q = Polygon([(572-s*x, y) for x, y in [(-47, 185), *trek_(*S)]]).buffer(0); e = 572+s*47; rondom_as(g, 572, 0, 90, lambda: hout(g, Q, 38, [((e, 246), (e, 284), 4.6)], draad=90))
        for y, d in ((244, 47), (347, 22)): nagel_(g, 572, y, 6.6, d)
        C = [(-65, 283.7), (-65, 292), (-60, 292), [(-55, 294), (-49, 301), (-44, 303)], (-41, 300), (-39, 305), [(-34, 312), (-30, 321), (-29.4, 330)], (-19.2, 341), (-19.2, 283.7)]
        for s in (1, -1): hout(g, Polygon([(572+s*x, y) for x, y in trek_(*C)]), 26, draad=0)
        gedraaid(g, 572, 0, [(19, 366), (20, 371), (21, 372), ('t', 373, 383, 22.6), (18, 385), (17.6, 390), (13, 392), [(10, 394), (9, 398)], (10, 402), (12.6, 403), (12.6, 406), (11, 408), (12.6, 409), (12.6, 412), (8, 414), (6, 416.6), [(7.6, 420), (8, 425), (5, 430), (2.4, 432)], (0, 435)])
    in_stand(g, 572, 300, 40, 17, maak)


@van(HOUT)
def fig_4(g):
    c = 827; stijl_(g, c, 60, 194, 304, [(268, 304, 16, 2)]); hoekrol(g, c, 60, 16, 274, 4.8)
    romp(g, c, 8, [(29.8, 304), [(28.6, 307), (25, 311)], (23.6, 311.6), (23.6, 314.6), [(21, 316), (20, 319)], (21.6, 320.6), ('t', 321.4, 333, 23.4), (18.6, 334), ('t', 335, 340, 19.4), (17, 341), [(13.6, 344), (12, 350), (11.6, 358), (12, 367)], (13.4, 369), ('t', 370, 382, 16), (11.8, 382.6), [(11, 387), (7, 392)], (0, 395)])


@van(HOUT)
def fig_5(g):
    c = 970.5; stijl_(g, c, 59, 182, 279, [(182, 279, 5.4, 0)])
    romp(g, c, 8, [(29.5, 279), [(27, 280.4), (24.6, 283)], (24.4, 285), (26, 285.6), ('t', 286, 294, 29.6), (25, 295), (24.6, 296.6), (25.4, 297), (25.4, 299), (22.6, 300), [(20, 304), (15, 312), (11, 322), (9.4, 335)], (10, 336), (13.6, 340), (0, 352.4)])


# --- Fig. 6 tot 8, 10 en 12: gedraaide en gesneden knoppen --------------------------------
@van(HOUT)
def fig_6(g):
    c = 175.3; stijl_(g, c, 58.6, 477, 602, [(477, 562, 3.6, 3), (580, 602, 15, 2)], afgebroken=0, groef=[LineString([(163.4, 581), (163.4, 598), (187.2, 598), (187.2, 581)]).buffer(.6, cap_style=2, join_style=2)], gd=1)
    om_54(g, c, 0, VIER, lambda h: h.vlak(box(c-7.4, 584, c+7.4, 598).difference(box(c-5.8, 585.6, c+5.8, 596.4)), 31.7, -29, N))
    romp(g, c, 8, [(29.2, 602), (29.2, 606), [(28, 608.6), (24, 609.6)], (20, 610), [(14.6, 612), (11, 616), (10, 621), (11, 626)], (12.6, 627), (12.6, 629.6), (8, 630)])
    gedraaid(g, c, 0, [(8, 629.6), (19, 631), (22.6, 632.6), (22.6, 635), (18.6, 638), (17.4, 640)]); gedraaid(g, c, 0, [(17.4, 640), [(18.4, 643), (22, 646.4), (27, 648.4)], (29.4, 648.6)], (16, .13)); gedraaid(g, c, 0, [(29.4, 648.6), ('t', 648.6, 654, 29.8), (14, 655), [(12.6, 657), (9.6, 662)], (11.6, 663.4), [(10, 666), (8, 672)], (9.6, 673.4), (7.4, 677), (0, 692)])


def palmet_7(c):
    """Het gestoken ornament van fig. 7: een palmet in een ronde nis, met krullen en druppels eronder."""
    lob = lambda x, y, a, b, r: rotate(scale(Point(x, y).buffer(1, quad_segs=6), a, b), r, origin=(x, y)); lijn = lambda P, b: LineString(vloei(P)).buffer(b/2, quad_segs=3); oog = lambda x, y, r: Point(x, y).buffer(r, quad_segs=5)
    blad = unary_union([Polygon([(c, 508.6), (c+3.2, 515.6), (c+2.2, 521), (c+1.7, 541), (c-1.7, 541), (c-2.2, 521), (c-3.2, 515.6)]), *(lob(c+s*x, y, a, b, s*r) for s in (-1, 1) for x, y, a, b, r in ((6.6, 520.6, 6, 2.6, -24), (7.2, 529, 6.4, 2.7, 14)))])
    half = unary_union([oog(c-14.4, 537.6, 2.1), lijn([(c-15.4, 538.4), (c-14.6, 542), (c-9, 543), (c-4, 545), (c-2, 549)], 1.7), oog(c-13.4, 547.6, 1.7), lijn([(c-13, 548.4), (c-9, 548.6), (c-5, 549.4)], 1.4),
                        oog(c-14.6, 555.6, 1.9), lijn([(c-14.6, 555), (c-11, 552.6), (c-6.6, 553)], 1.4), oog(c-6.8, 557.4, 2.1), oog(c-4.6, 570, 2.1)])
    ruit = Polygon([(c, 551), (c+3.4, 556.8), (c+2.4, 560), (c, 566), (c-2.4, 560), (c-3.4, 556.8)])
    return [oog(c, 523.6, 16).difference(blad), half, scale(half, -1, 1, origin=(c, 0)), ruit.difference(ruit.buffer(-1.2, join_style=2)), Polygon([(c, 573), (c+1.8, 578), (c, 589), (c-1.8, 578)]), oog(c, 596.6, 2.1), Polygon([(c, 600.4), (c+2.8, 604), (c, 608.4), (c-2.8, 604)])]


@van(HOUT)
def fig_7(g):
    c = 402; hout(g, box(368, 478, 436, 610), 68, [((x, 553), (x, 583), 14, None, 2) for x in (368, 436)]+[((x, 583), (x, 610), 18, None, 0) for x in (368, 436)], draad=90, groef=palmet_7(c), gd=2.2)
    romp(g, c, 8, [(33.8, 610), [(32, 612.6), (27, 614)], (26, 614.6), (26, 619.4), (20, 620)])
    gedraaid(g, c, 0, [(20, 620), ('t', 620.4, 628.6, 24), (16, 629), [(13.4, 631), (12.6, 634), (14, 637)], [(16, 639), (21, 641.6), (23, 643)], ('t', 643, 650, 25), (22, 651), [(28, 652.4), (36, 656), (39.4, 662)], (39, 664), (20, 665)])
    kraag = [(39.4, 661, 16), (38.6, 667, 15.6), (35, 673, 9), (34.4, 680, .6)]                     # de kraag met neerhangende punten
    om_54(g, c, 0, [45*i for i in range(8)], lambda h: glad(h, lambda: [h.zet(N, 0, round(-r1-k*(h.H-y1), 2), round(-r1-k*(h.H-y1)+6, 2), [round(v, 2) for x, y in ((c-b1, y1), (c+b1, y1), (c+b0, y0), (c-b0, y0)) for v in (x, h.H-y)], round(k, 5), round(k, 5), 1) for (r0, y0, b0), (r1, y1, b1) in zip(kraag, kraag[1:]) for k in [-(r0-r1)/(y1-y0)]]))
    romp(g, c, 8, [(28, 664), (26, 676), [(22, 684), (14, 710), (8.4, 727)], (8.4, 729.6)]); gedraaid(g, c, 0, [(8.4, 729), (16.6, 729.6), (17, 732), [(16, 736), (12, 738.6)], (6, 739.4), (4, 741), (6.4, 743), [(6, 745), (2.4, 748)], (0, 748.4)]); steel(g, rol_(402, 753.6, 4.6, 1, 60, .72, .9)[::-1], 1.1, .9, 0, 1, STAAL); steel(g, [(402, 747), (402.6, 750)], 1.1, 1.1, 0, 1, STAAL)


@van(HOUT)
def fig_8(g):
    c = 742; x, y = 742, 548.6; ster_ = unary_union([Point(x, y).buffer(8, quad_segs=6)]+[LineString([(x, y), (x+14*math.cos(a), y+14*math.sin(a))]).buffer(2.4, cap_style=1).union(Point(x+13.6*math.cos(a), y+13.6*math.sin(a)).buffer(4.3, quad_segs=6)) for i in range(8) for a in [math.pi*i/4]])
    stijl_(g, c, 69, 476, 602, [(516.4, 517, 19), (581, 602, 19, 2)], afgebroken=0, groef=[kringlijn(x, y, 21.6, 1.6)], gd=1.4, lager=[(ster_, 4)])
    romp(g, c, 8, [(34.5, 602), [(31, 605), (23, 611)], (21.6, 611.6), (21.6, 617), (19, 618), ('t', 618, 623, 18.6), (14, 624)])
    gedraaid(g, c, 0, [(14, 623), [(11, 625), (9.6, 628), (12, 631)], (22, 632), (22, 634), [(32, 636.6), (41, 641), (42, 643.6)], [(38, 646), (30, 650)], (21, 654.6), (15, 656)])
    for i in range(8): rondom_as(g, c, 0, 45*i, lambda: glad(g, lambda: blad_(g, c, 0, [(20, 635, 9), (30, 636.6, 12), (38, 638.6, 10.4), (46, 641, 5.4), (51, 641.6, 1.2), (53, 640, .2)] if not i % 2 else [(20, 637, 9), (30, 640, 11), (38, 644, 8), (43, 646, 3), (46, 645, .2)], 3.)))
    romp(g, c, 8, [(15, 656), (17, 658), [(20, 661), (25.6, 667)], (25.6, 669), [(20, 672), (17, 675)], [(16, 680), (10, 706), (7, 722)], (7, 728.6)]); gedraaid(g, c, 0, [(7, 728), (12.6, 729), (12, 732), (9.4, 737), (5, 737.6), (4, 739), (7, 741.6), (0, 756)])


@van(HOUT)
def fig_9(g):
    c = 967.4; stijl_(g, c, 59, 526, 608, lager=[(om_het_midden(c, [(945.6, 526), (945.6, 601), (c, 601)], [(945.6, 500), (989.2, 500)]), 2)])
    P = [(29.5, 608), (30.2, 609.4), ('t', 609.4, 618, 30.6), (26, 620), (25.4, 623), (30.4, 625.6), [(30.6, 631), (28.6, 639), (22, 651), (13, 663), (8.8, 672), (8.4, 680)], (9, 682), (13, 683), ('t', 683, 691, 14.4), (8, 691.4), [(6.4, 694), (8, 697.6)], (11.6, 701), (0, 719.4)]
    romp(g, c, 4, P); q = omtreklijn(P); d = lambda y: float(np.interp(y, [b for _, b in q], [a for a, _ in q]))
    veld = om_het_midden(c, [[(942, 629), (946, 640), (955, 652.6), (963.4, 666)], (964, 676), (c, 676)], [(942, 629), (992.8, 629)]); rand = veld.difference(veld.buffer(-3, join_style=2)); hart = om_het_midden(c, [(c, 638), [(963, 633.8), (957, 634), (954.6, 638), (958, 645)], (c, 658)])
    om_54(g, c, 0, (0, 90, 180, 270), lambda h: [glad(h, lambda: op_welving(h, q, d, e)) for q, e in ((rand, 1.4), (hart, 1.8))])


def console_10(s=1, hel=0.):
    """De omtrek van een krulconsole tegen de zijkant van de stijl en de lijnen erin; `hel` laat hem met een schuine schoor meelopen."""
    O = trek_((142.2, 791.6), (103, 791.6), (105.4, 796.4), (109.4, 796.8), [(109.4, 803), (113, 811), (122, 816.6), (133, 820.6), (138, 823.6)], (134, 823.4), [(129.6, 826), (129, 831), (133, 835), (137.6, 834.6)], (139, 839.6), (142.2, 841)); L = [krul_139(120.6, 799.6, 7.6, -1, 200, 1.5, 1.3), krul_139(134.4, 829, 4.2, 1, 20, 1.2, 1.1), veeg([(131, 798), (134, 805), (138, 812)], 1.6, .6, 1.6), veeg([(127, 806), (132, 812), (138, 818)], 1.4, .6, 1.2), veeg([(138, 796), (138.6, 802)], 1.4, .8, 1.4)]
    f = lambda x, y: ((x if s > 0 else 348.4-x), y+hel*(142.2-x)-(3.2 if hel else 0)); from_ = lambda q: Polygon([f(*p) for p in q.exterior.coords], [[f(*p) for p in i.coords] for i in q.interiors]).buffer(0); return from_(Polygon(O).buffer(0)), [from_(l) for l in L]


@van(HOUT)
def fig_10(g):
    c = 174.2; stijl_(g, c, 64, 716, 850, [(716, 799, 7, 3), (842, 850, 16, 2)]); hoekrol(g, c, 64, 7, 810, 5.6)
    kops_balk(g, 155, 750, 193, 791.6, 86, 60)
    hout(g, Polygon([(142.4, 749.6), (142.4, 791.4), (68, 791.4), (72, 785), (75, 772), (77.6, 762), (79, 749)]), 40, [((68, 791.4), (124, 791.4), 7, None, 0)], draad=0)
    hout(g, Polygon([(206, 750), (291, 790.4), (287, 800), (286.6, 812), (285, 829), (206, 789)]), 40, [((222, 797.1), (285, 829), 7, None, 0)], draad=-25)
    for s, hel in ((1, 0), (-1, .47)): Q, L = console_10(s, hel); hout(g, Q, 20, draad=0 if s > 0 else -25, groef=L, gd=1.6)
    Q, L = console_10(); rondom_as(g, c, 0, 90, lambda: hout(g, Q, 19, draad=0, groef=L, gd=1.6))
    gedraaid(g, c-.6, 0, [(31, 850), (27, 851.4), ('t', 852.6, 862, 31.4), (22, 863), (20.8, 865), (22, 867.6), ('t', 868, 877, 27.4), (24, 878), [(25, 880), (25.6, 886), (23, 898), (16, 912), (11, 922), (10.8, 927), (13, 931)], (18, 932), (15.6, 935), (19, 940), (14, 941), [(9.4, 944), (9.4, 948)], (13.6, 950), (13.4, 953), (11, 955), [(11.4, 957), (10, 963), (5, 968)], (4, 970), (7.6, 971.6), (7.4, 974), (2, 975.6), (0, 979.6)])


@van(HOUT)
def fig_12(g):
    c = 173; vak = (142, 1111, 204, 1171); Q = om_het_midden(c, [(144, 1040), (144, 1170.6), (c, 1170.6)], breuk(144, 202, 1040, 5, 9, 4, 7)[1:-1]); hart = groeven(B_140, 'hart 12', vak, Polygon([(150, 1113), (196, 1113), (199, 1130), (190, 1148), (178, 1160), (176, 1167), (169, 1167), (167, 1160), (155, 1148), (146, 1130)]), 1.6, 5)
    hoek = Polygon([(146.4, 1139), (152, 1149), (159.6, 1156), (162.4, 1167), (146.4, 1167)]).difference(Polygon([(149.6, 1164), (151, 1159), (149, 1153), (154, 1155), (157.6, 1160), (156, 1164)])); hout(g, Q, 58, [((x, 1040), (x, 1106), 7, None, 3) for x in (144, 202)], draad=90, lager=[(unary_union([*hart, hoek, gespiegeld(hoek, c)]), 3)])
    romp(g, c, 8, [(29, 1170.6), (30.4, 1172), (30.4, 1174), (26, 1179), (16, 1179.6), [(13.6, 1182), (13.4, 1187), (15, 1191.6)], (21, 1193.4), (21, 1195), (18, 1199.4), (17.6, 1201), (20, 1204), (28, 1207.4), (28, 1209), [(22, 1212.6), (18, 1216)], (4.6, 1262), (6, 1264.6), (0, 1269.6)])


# --- Fig. 11: de erker onder het overstekende dak -------------------------------------------
def gewrongen(g, c, u, P, n, slag, diep, cel=.9, mat=N):
    """Een gewrongen schacht: `n` ronde strengen om een kern met `slag` omwentelingen (negatief andersom); P = [(straal, y), ...] is de omtrek over de strengen, `diep` de groef ertussen."""
    k = [(r-diep, y) for r, y in P]; y0, y1 = P[0][1], P[-1][1]; R_ = max(r for r, _ in k); gedraaid(g, c, u, k, None, 0, mat)

    def maak(v): v.h = .15+diep*np.sqrt(np.abs(np.cos(n*((v.X-c)/R_-2*math.pi*slag*(v.Y-y0)/(y1-y0))/2)))
    omkleed(g, c, u, k, y0+.1, y1-.1, maak, n, cel, R_, 0, 0, mat, 1, .2)


def topstijl(g, c, u, vaan=1):
    """De gedraaide topstijl op de nok, met een windvaan op een ijzeren spil."""
    g.zet(STAAL, 6, round(c, 1), round(-u, 1), [round(v, 2) for v in (0, g.H-598, 1.8, g.H-598, .8, g.H-468, 0, g.H-467)])
    if vaan:
        V = Polygon(trek_((c+.6, 521.4), (c+61, 521.4), [(c+50, 524), (c+42, 529), (c+34, 531), (c+28, 528)], (c+27, 532), (c+28, 536), (c+25, 538), (c+29.4, 541), (c+29.4, 543), (c+.6, 543))); g.vlak(V.difference(LineString([(c+30, 526), (c+38, 525)]).buffer(1)), u+.7, .7-u, STAAL, klein=.3)
        for r in (rol_(c-10, 528.6, 6.6, -1, 60, 1.2, .25), rol_(c-21, 526, 3.8, -1, 80, 1.1, .25), rol_(c-29, 525, 2.4, -1, 80, 1, .3), rol_(c-5, 539.6, 3.2, 1, 300, 1.1, .3), rol_(c-32, 517.4, 2.4, 1, 300, 1, .3), [(c, 522), (c-34, 522)], [(c, 543), (c-5, 543)]): steel(g, [(round(a, 2), round(b, 2)) for a, b in r], .8, .7, u, 1, STAAL)
    else: [g.zet(STAAL, 1, c-13, c+13, [round(v, 2) for a in range(6) for v in (-u+.7*math.cos(a), g.H-y+.7*math.sin(a))]) for y in (521.4, 543)]
    gedraaid(g, c, u, [(1.6, 596), [(5, 597.4), (10.6, 600)], ('t', 600, 605, 11.8), (8, 605.6), [(5, 607), (4, 609)], (6, 610), ('t', 610, 612.6, 6.6), (5, 613.4)]); gewrongen(g, c, u, [(5, 613), (9, 682)], 3, 1.2, 2.6, .5)
    gedraaid(g, c, u, [(13.6, 682.6), (13.6, 684), [(12.6, 688), (8.6, 693)], (8, 694.4)], (12, .16)); gedraaid(g, c, u, [(5, 681.8), (12, 682), (13.2, 684)]); gedraaid(g, c, u, [(8, 694), (9, 696), [(12, 697.6), (19.6, 700.6)], (19.6, 701.8), [(12, 703), (8.4, 705.6), (7.4, 709)], ('t', 709, 712.8, 9)])
    romp(g, c, 8, [(6.4, 712), (7, 713.4), (12.4, 735), (12.6, 737), (13, 739.6), (10.6, 743), (9.4, 744), (9.4, 746.6)], u=u)
    for h in (0, 90, 180, 270): rondom_as(g, c, u, h, lambda: glad(g, lambda: op_welving(g, Polygon([(c, 716), (c+2.6, 733), (c-2.6, 733)]), lambda y: u+6.8+(y-713.4)*.25, .9)))


def windveer():
    """De linker helft van de uitgezaagde windveer, met krullen op de bovenrand en een getande onderrand."""
    boven = trek_((292, 905.4), (303, 901.4), (303.6, 898), (308, 896.4), (309.4, 891.4), (314, 890.6), (350, 873.6), (500, 805.6), (506, 801), (511, 797), (570, 773)); onder = [(292, 905.4), *vloei([(292, 905.4), (296, 910), (301, 911.6)], 3)[1:], (302, 914.6), (311, 912.4), *vloei([(316, 910), (321, 909.4), (321.4, 912)], 3), *vloei([(315, 914), (313, 918), (317, 920.6), (326, 917.8), (332, 917)], 3), (337.4, 913.4), (331.6, 913.4), *vloei([(334, 909), (341, 906.4), (347, 903.4), (351, 905.6), (354, 911)], 3), *cirkelboog(357.8, 909, 3.4, 170, -20, stap=30), (361, 913), (366, 916), (369, 920), (374, 908), (396.6, 876)]
    n = 18; s = [(397.4+158*i/n, 873.4-71.6*i/n) for i in range(n+1)]; tand = [q for a, b in zip(s, s[1:]) for m in [(a[0]+(b[0]-a[0])*.72, a[1]+(b[1]-a[1])*.35)] for q in (boog_(a, m, -.5, 4)+boog_(m, b, .3, 3))]; onder += [*tand, s[-1], (556.4, 795.8), *vloei([(558, 793.6), (562.4, 797.6), (566, 804), (570, 809.8)], 3)]
    haak = lambda x, y: LineString(vloei([(x+6, y+8), (x+4.8, y+1), (x+2.6, y-3), (x-1, y-4.2), (x-4, y-2), (x-4, y+1.2), (x-1.6, y+2.6)], 4)).buffer(1.15, quad_segs=3); blad1 = [(336, 878), (334, 870), (328, 866), (335, 862), (331, 859), (332, 857), (339, 857), (343, 851.6), (345, 851), (348, 858), (355, 857), (356, 861), (353, 864), (359, 866), (357, 872)]
    blad2 = [(509, 802), (511, 792), (507, 787.6), (512, 785), (515, 783), (510, 780), (509.6, 776), (513, 777), (517, 777.6), (518, 773), (521, 770.6), (524, 772), (525, 776), (527, 780), (524, 784), (527, 796)]; s_ = trek_((516, 796), (522, 787), [(530, 785), (534, 777), (536, 768), (538, 760), (543, 754.6), (548, 753)], (549, 749), (552, 750.4), (556, 752), (556.4, 758), (558.4, 760), (560, 790))
    W = unary_union([Polygon([*boven, *onder[::-1]]).buffer(0), Point(322.6, 880).buffer(13, quad_segs=10), *[Polygon(q).buffer(0) for q in (blad1, blad2, s_)], *[haak(*p) for p in ((388.4, 852), (420.6, 837), (454.6, 821), (484, 807.6))]]); gaten = [Point(324, 878).buffer(4.2, quad_segs=6), *[Point(*p).buffer(1.8, quad_segs=4) for p in ((405, 862.6), (421, 854.6), (440, 846.4), (459, 838), (479, 829), (497, 821.4), (518, 811.6), (536, 803))]]
    Q = max(delen(W.buffer(.25).buffer(-.25)), key=lambda d: d.area); L = [LineString(rol_(323, 879, 10.4, 1, 330, .8, .55)).buffer(.6), krul_139(547.4, 766, 7.4, -1, 20, 1.3, 1.3), veeg([(550, 779), (546, 777), (544, 781)], 1.4, .6, 1.2), veeg([(521, 781.6), (520, 785), (524, 787)], 1.2, .8, 1.4), *[LineString([(a, 873.6-.453*(a-350)+7), (b, 873.6-.453*(b-350)+7)]).buffer(.45, cap_style=2) for a, b in ((362, 500),)]]
    return Polygon(Q.exterior), gaten, L


def tandlijst(x0, x1, y, steek=8.8):
    """Een uitgezaagde regel met kleine druppels eronder en een gaatje in elke druppel; geeft de omtrek en de gaatjes."""
    n = max(1, round((x1-x0)/steek)); s = (x1-x0)/n; X = [x0+s*(i+.5) for i in range(n)]; d = [Polygon(trek_((x-3, y+4), [(x-3.6, y+8), (x-2, y+10.6)], (x, y+14), (x+2, y+10.6), [(x+3.6, y+8), (x+3, y+4)])) for x in X]; return unary_union([box(x0, y, x1, y+5.4), *d]), [Point(x, y+8.6).buffer(1.3, quad_segs=3) for x in X]


def flessenruit(g, vak, X, Y, r, uit):
    """Glas in lood van ronde flessenbodems: X en Y zijn de beginharten van twee verspringende rijen, daarbuiten vlak glas."""
    x0, y0, x1, y1 = vak; B = box(*vak); heel, half = [], []
    for k, (bx, by) in enumerate(((X[0], Y[0]), (X[1], Y[1]))):
        for i in range(-8, 9):
            for j in range(0, 40):
                x, y = bx+i*X[2], by-j*Y[2]
                if x0+r-.2 <= x <= x1-r+.2 and y0+r <= y <= y1-r: heel.append((x, y))
                elif x0-r*.8 < x < x1+r*.8 and y0-r*.8 < y < y1+r*.8: half.append((x, y))
    g.vlak(vak, uit-2, 3.4-uit, GLAS); (a, b), i = heel[0], len(g.b.d); schijf(g, a, b, [(r-.7, 0), (r-.7, .8), (r*.55, 1.9), (r*.3, 1.5), (r*.2, 2.6), (0, 2.8)], uit-1.6, GLAS); g.zet(LOOD, 7, round(a, 2), round(g.H-b, 2), [round(v, 2) for v in (r-1, -uit+1.8, r-1, -uit-.2, r+.1, -uit-.2, r+.1, -uit+1.8)])
    d = g.b.d[i:]; del g.b.d[i:]; g.b.d += [{'g': los_kopie(d), 'm': [1, 0, 0, round(x-a, 2), 0, 1, 0, 0, 0, 0, 1, round(b-y, 2)]} for x, y in heel]
    for x, y in half: [g.vlak(q, uit, 1.8-uit, LOOD, klein=.3) for q in delen(kringlijn(x, y, r-.5, 1.1).intersection(B))]


def erker(g, half=0):
    """De erker met overstekend dak; met `half` alleen de linker helft, op x = 570 doorgesneden. Het vlak van de stijlen ligt op nul."""
    X = 570 if half else 1140; K = box(0, 0, X, 2000); kant = (0,) if half else (0, 1); m = lambda s, x: 1140-x if s else x; om = lambda s, Q: gespiegeld(Q, 570) if s else Q
    st = lambda Q, uit, dik, draad=0, **k: [hout(g, d, dik, uit=uit, draad=draad, vrij=0, **k) for d in delen(g.vorm(Q).intersection(K)) if d.area > 1]; dwars = lambda x0, x1, P, mat=N: balk(g, x0, min(x1, X), P, mat)
    W, gaten, L = windveer(); hel = 24.4; y_ = lambda x: 773+.453*abs(570-x)
    for s in kant:                                                      # dak: windveer, sparren, beschot en gording
        h = hel if not s else -hel; st(om(s, W.intersection(box(0, 0, 569.8, 2000))), 111, 5, h, gaten=[om(s, q) for q in gaten], groef=[om(s, q) for q in L], gd=1)
        band = lambda a, b, d0, d1: Polygon([(m(s, a), y_(a)+d0), (m(s, b), y_(b)+d0), (m(s, b), y_(b)+d1), (m(s, a), y_(a)+d1)]); [st(band(336, 569.8, 8, 27), u, 19, h) for u in (105, -1)]; n = 10
        for i in range(n): a, b = 316+253.8*i/n, 316+253.8*(i+1)/n; g.vlak(band(a+.3, b-.3, 0, 7.6), 105.8, 64, N); g.vlak(band(a+.3, b-.3, 27.4, 31), 84.5, 64, N) if i > 1 else None
        st((min(m(s, 369), m(s, 390)), 874, max(m(s, 369), m(s, 390)), 905), 105.6, 130)
        q = om_het_midden(379.5, [(379.5, 879), [(374, 885.6), (368, 887), (363.6, 893), (364, 901), (368, 910), (371.4, 919)], (371, 929.6), (367.6, 931.6), [(372, 934.4), (376.6, 934)], (376.6, 940), [(373, 942.6), (369, 945), (370, 950)], (374, 951), (375, 955), (379.5, 964)]); st(om(s, q), 116, 4.6, 90, gaten=[om(s, e) for e in (Point(379.5, 902).buffer(2.4), Point(379.5, 946).buffer(1.9), Polygon([(379.5, 920), (382.6, 927), (379.5, 933), (376.4, 927)]))], groef=[om(s, e) for e in (krul_139(370.6, 893.6, 4.6, 1, 60, 1.2, 1), krul_139(388.4, 893.6, 4.6, -1, 120, 1.2, 1), LineString([(377.4, 906), (377.4, 918)]).buffer(.5), LineString([(381.6, 906), (381.6, 918)]).buffer(.5))], gd=1)
    st((424, 841, 716, 862), 105, 21, bil=[((458, 862), (548, 862), 5)]+([] if half else [((592, 862), (682, 862), 5)]))       # hanebalk en hangstijl
    kruis = unary_union([box(563.6, 842, 576.4, 855.6), box(556, 845, 584, 852)]).buffer(.6, join_style=2); hout(g, Polygon([(558, 746), (582.4, 746), (582.4, 858), (587, 861), (553, 861), (558, 858)]), 22, [((x, 746), (x, 754), 7.6, None, 3) for x in (558, 582.4)]+[((x, 812), (x, 832), 4) for x in (558, 582.4)], draad=90, uit=106, groef=[kruis.difference(kruis.buffer(-1.2, join_style=2)), LineString([(562, 848.4), (578, 848.4)]).buffer(.8), LineString([(570, 842), (570, 855)]).buffer(.8)], gd=1); topstijl(g, 570.4, 95, not half)
    romp(g, 570, 8, [(11.6, 861), (11.6, 864), (6.6, 881), (8.6, 882), ('t', 882.4, 887, 8.4), (4.6, 889), (5, 893), ('t', 893.4, 897.4, 7), (4, 899), [(6, 901), (9.6, 905)], (9.6, 907), (0, 921.6)], u=95)
    for s in kant:                                                      # gevuld geveltje met een roos en ranken
        st(om(s, Polygon([(470, 840), (557.4, 840), (557.4, 800)])), 94, 5); [st(om(s, Polygon(q)), 97.4, 4, d) for q, d in (([(496, 836), (557, 836), (557, 839.4), (496, 839.4)], 0), ([(555.6, 804), (559, 804), (559, 836), (555.6, 836)], 90))]
        sier = [kringlijn(547.6, 820, 8, 1.4), *[Point(547.6+3.6*a, 820+3.6*b).buffer(2.6, quad_segs=5) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))], krul_139(528, 825, 6, 1, 0, 1.3, 1.5), krul_139(514, 830, 4, 1, 0, 1.2, 1.4), veeg([(552, 834), (538, 832), (524, 833), (510, 834)], 2.6, 1.2)]; [g.vlak(d, 95.6, -93, N, klein=.3) for d in delen(om(s, unary_union([Polygon(e.exterior, e.interiors) for q in sier for e in delen(q)]))) if not half or d.bounds[2] < 570]
    st(Polygon([(367, 873.4), (438, 841.2), (702, 841.2), (773, 873.4)]).intersection(box(0, 0, 1140, 863)), 0, 28)       # wandplaat, getande regel en de vier stijlen
    if not half: T, G = tandlijst(430, 710, 866.4)
    else: T, G = tandlijst(430, 570, 866.4)
    st(T, 3, 3.6, gaten=G); [st(om(s, Polygon([(430, 866.4), (430, 876), (424, 877.6), (424, 884), (415, 886), (410, 892), (403, 893), (400, 900), (392.4, 900), (392.4, 886)])), 3, 3.6, 24, gaten=[om(s, Point(*p).buffer(1.5)) for p in ((421, 880.6), (410, 887.4))]) for s in kant]
    for s in kant:
        for c, z in ((m(s, 379.5), -1), (m(s, 462.5), -1)):
            z = z if not s else 1; i = len(g.b.d); b = 24.8; x0, x1 = c-b/2, c+b/2; hout(g, box(x0, 863, x1, 930), b, [((x, 884), (x, 920), 4.6) for x in (x0, x1)], draad=90); hout(g, box(x0, 1042, x1, 1105), b, [((x, 1042), (x, 1105), 5, None, 0) for x in (x0, x1)], draad=90); hout(g, box(x0, 1109, x1, 1264), b, [((x, 1109), (x, 1117), 6.4, None, 3) for x in (x0, x1)], draad=90)
            [romp(g, c, 8, [(12.4, a), (12.4, a+1), (11, a+2), ('t', a+2, e, 12)]) for a, e in ((930, 934.6),)]; romp(g, c, 8, [('t', 1036, 1040, 12), (11, 1040), (12.4, 1042)]); romp(g, c, 8, [(11.6, 1105), ('t', 1105, 1109, 12.4)]); gewrongen(g, c, 0, [(12, 934.4), (12, 1036)], 4, -.45*z, 4.4); w = g.b.d[i:]; del g.b.d[i:]; g.b.d.append({'g': w, 'm': [1, 0, 0, 0, 0, 1, 0, b/2, 0, 0, 1, 0]})
    st((367, 1264.3, 773, 1291), 0, 59, bil=[((398, 1291), (443, 1291), 5), *([((484, 1291), (569, 1291), 5)] if half else [((484, 1291), (656, 1291), 5), ((697, 1291), (742, 1291), 5)])])       # sloof, borstregel en onderdorpel
    for a, b in ((392.2, 449.8), (475.2, 664.8), (690.2, 747.8)):
        if a > X: continue
        b = min(b, X); st((a, 1131.6, b, 1158), 0, 28, bil=[((a+7, 1158), (b-(7 if b < X else .5), 1158), 5)] if b-a < 70 else [((a+28, 1158), (b-(28 if b < X else .5), 1158), 5)]); dwars(a, b, [(-35, 1138), (-19, 1138), (-19, 1126), (-9, 1122), (-9, 1119), (-13, 1118), (-25, 1111), (-35, 1111)]); dwars(a, b, [(-14, 1131.6), (-14, 1127), (-20, 1124), (-28, 1124), (-28, 1131.6)])
    A = Polygon([(475.2, 1196-.545*94.8), (664.8, 1196+.545*94.8), (664.8, 1227+.545*94.8), (475.2, 1227-.545*94.8)]).intersection(box(475.2, 1158.2, 664.8, 1264.1)); B = om(1, A); lijn = lambda x, d, z=1: (x, d+z*.545*(x-570)); L = [(lijn(p, d), lijn(q, d), 3.6) for d, p, q in ((1196, 514, 562), (1196, 578, 640), (1227, 498, 562), (1227, 578, 626))]
    st(A, -.4, 29, -28.6, bil=[(p, (min(q[0], 569.4), min(q[0], 569.4)*.545+q[1]-.545*q[0]), w) if half and q[0] > 569 else (p, q, w) for p, q, w in L if not half or p[0] < 565]); [hout(g, d, 28, [((1140-q[0], q[1]), (1140-p[0], p[1]), w) for p, q, w in L if d.exterior.distance(Point(1140-p[0], p[1])) < .3 and d.exterior.distance(Point(1140-q[0], q[1])) < .3], uit=-.8, draad=28.6, vrij=0) for d in delen(B.intersection(K).difference(A.buffer(.25, join_style=2)))]
    rest = box(475.2, 1158, 664.8, 1264).intersection(K).difference(unary_union([A, B]).buffer(-.6)).buffer(-1).buffer(1.6, join_style=2); [hout(g, d, 9, uit=-13, draad=0 if abs(d.centroid.x-570) < 40 and abs(d.centroid.y-1211) > 20 else 90, vrij=0) for d in delen(rest)]
    for s in kant:                                                      # schuin beschot in de smalle vakken, vensters en de zijwang
        V = box(394, 1158, 448, 1264); r = 45 if not s else -45; e = (math.cos(math.radians(45)), -math.sin(math.radians(45)))
        for i in range(-5, 6): o = i*12.6; q = Polygon([(421+e[0]*a-e[1]*b, 1211+e[1]*a+e[0]*b) for a, b in ((-90, o-5.8), (90, o-5.8), (90, o+5.8), (-90, o+5.8))]).intersection(V); [st(om(s, d), -12-(i % 2)*.3, 9, r) for d in delen(q) if d.area > 3]
        g.vlak(om(s, box(391, 1157, 451, 1265)), -21, 25, N); st(om(s, box(369, 863, 375, 1264)), -25, 36, 90)
        for (a, b), ruiten in (((392.2, 449.8), [(401.6, 442.6, 411.6, 402)]), ((475.2, 565 if not half else 565), [(483.6, 520.6, 493, 502.2), (522.6, 559.6, 532, 541.2)])):
            kozijn = box(a-5, 863, b+(5 if b < 500 else 0), 1118).difference(unary_union([box(p, 872, q, 1110) for p, q, *_ in ruiten]))
            st(om(s, kozijn), -27, 9, 90); [flessenruit(g, (p, 872, q, 1110) if not s else (1140-q, 872, 1140-p, 1110), *(((m(s, x), m(s, x)-9.6, 19.2), (1094, 1110, 32.2))), 8.7, -31.5) for p, q, x, _ in ruiten]
    st((564.6, 863, 575.4, 1118), -18, 20, 90)
    P = [(-39, 1291.2), (0, 1291.2), *trek_((0, 1292), (6, 1300), [(3, 1306), (-2, 1311.6)], [(-4, 1307), (-8, 1302.4), (-12, 1305), (-16, 1313), (-20, 1323)], (-26, 1326), (-29.6, 1325), (-31, 1331), (-33, 1337)), (-39, 1337)]
    for s in kant:
        for c in (379.5, 462.5): c = m(s, c); Q = Polygon([(c-u, y) for u, y in P]).buffer(0); rondom_as(g, c, 0, 90, lambda: hout(g, Q, 24.8, draad=90))
    for a, b, C in ((392.2, 449.8, [421]), (475.2, 664.8, [491, 522.4, 553.8, 585.2, 616.6, 648]), (690.2, 747.8, [719])):
        C = [c for c in C if c < X]                                    # de schutplankjes onder de sloof
        for c in C:
            k = 15.6 if len(C) > 1 else 28.7; T = om_het_midden(c, [(c-k, 1291.2), (c-k, 1326), *([(c-15.6, 1326)] if k > 16 else []), [(c-13.6, 1329), (c-13, 1335), (c-9.4, 1342)], (c-7.4, 1341), (c-6, 1347), [(c-3.6, 1352), (c, 1362)]]); T = Polygon(T.exterior); st(T, -39, 9, 90, gaten=[unary_union([Point(c+2.6*a, 1332+2.6*b_).buffer(2.4, quad_segs=5) for a, b_ in ((1, 0), (-1, 0), (0, 1), (0, -1))])], groef=[kringlijn(c, 1332, 7.6, 1.4)], gd=1)


@van(HOUT)
def fig_11a(g):
    i = len(g.b.d); erker(g); w = g.b.d[i:]; del g.b.d[i:]; g.b.d.append({'g': w, 'm': [1, 0, 0, 0, 0, 1, 0, 55, 0, 0, 1, 0]})


@van(HOUT)
def fig_11b(g):
    erker(g, 1); s = lambda x0, y0, x1, y1: [(981-x0, y0), (981-x1, y0), (981-x1, y1), (981-x0, y1)]; p = lambda *q: [(981-x, y) for x, y in q]
    for P in (s(991, 801, 1000, 840), s(1009, 801, 1028, 845), s(1005, 1128.4, 1043, 1137.6), s(1012, 1138, 1018, 1264), s(1028, 1138, 1036, 1264), s(1020, 1139, 1027.8, 1148), s(1018.2, 1256, 1027.8, 1264), s(1040.4, 1264, 1070, 1270), s(1040.4, 1270.6, 1070, 1277), s(1036.4, 1240, 1043, 1263.7)): balk(g, 400, 570, P)
    for P in (s(875, 773, 1045, 780.8), s(896, 795.4, 1045, 801), s(876, 781.4, 895.6, 800.6), s(982, 781.4, 1001, 795), s(876, 841, 897, 862), s(991, 801.6, 1000, 840), s(1009, 801.6, 1028, 845), s(982, 841, 1009, 863), s(887, 802, 892, 840), s(870, 773, 874.8, 809), p((990, 1122), (1006, 1111), (1016, 1111), (1016, 1128), (1000, 1128), (1000, 1126)), s(981, 1131.6, 1009, 1158), s(1005, 1128.4, 1043, 1137.6), s(994, 1158.4, 1003, 1196),
              s(994, 1228, 1003, 1264), s(981.4, 1196.4, 1010.4, 1227), s(1012, 1138, 1018, 1264), s(1028, 1138, 1036, 1264), s(1020, 1139, 1027.8, 1148), s(1018.2, 1256, 1027.8, 1264), s(981, 1264.4, 1040, 1291), s(1036.4, 1240, 1043, 1263.7), s(1040.4, 1264, 1070, 1270), s(1040.4, 1270.6, 1070, 1277), s(1020, 1291.2, 1029, 1337), s(1008, 1105, 1017, 1111)): balk(g, 570, 570.5, P, KOPS)
    w = g.b.d[:]; del g.b.d[:]; g.b.d.append({'g': w, 'm': [0, 1, 0, 981, -1, 0, 0, 510, 0, 0, 1, 0]}); i = len(g.b.d); muur_139(g, [(1029.4, 1291.4), (1040.4, 1291.4), (1040.4, 1277.4), (1067, 1277.4), (1067, 1392), (1029.4, 1372)], 90, y0=1277.4); w = g.b.d[i:]; del g.b.d[i:]; g.b.d.append({'g': w, 'm': [1, 0, 0, 0, 0, 1, 0, -14.6, 0, 0, 1, 0]})


# --- Fig. 13 tot 18: schutplankjes ---------------------------------------------------------
@van(HOUT)
def fig_13(g): plankje(g, 13)


@van(HOUT)
def fig_14(g): plankje(g, 14)


@van(HOUT)
def fig_15(g): plankje(g, 15)


@van(HOUT)
def fig_16(g): plankje(g, 16)


@van(HOUT)
def fig_17(g): plankje(g, 17)


@van(HOUT)
def fig_18(g): plankje(g, 18)


# figuur: (vak, bovenkant links en rechts, onderrand van het rechte deel)
PLANKJES = {
    13: ((834, 1056, 914, 1280), (841, 908.6, 1066), 1160), 14: ((106, 1340, 232, 1576), (113.6, 223.6, 1354), 1404), 15: ((310, 1374, 426, 1572), (318.6, 417, 1386), 1418),
    16: ((508, 1378, 628, 1572), (519.4, 618, 1390), 1412), 17: ((714, 1378, 822, 1572), (724.6, 814.6, 1390), 1436), 18: ((912, 1354, 1032, 1576), (922.6, 1023.6, 1364), 1456)}


def gaten_(n):
    """De open gaten en de gestoken lijnen van een plankje: het hart, de gaten op de as (halve omtrek), de gaten opzij (ook gespiegeld) en de lijnen."""
    V = lambda *p: Polygon(trek_(*p)).buffer(0); ster = lambda x, y, r: Point(x, y).buffer(r, quad_segs=12).difference(unary_union([Polygon([(x+r*1.12*math.sin(a+b), y-r*1.12*math.cos(a+b)) for b in (0, 2*math.pi/3, 4*math.pi/3)]) for a in (0, math.pi)]))
    if n == 13: return 875, [], [V([(875, 1235), (866, 1225.6), (859.6, 1215), (857.6, 1207), (860, 1202), (864.6, 1202), (866.4, 1206), (864, 1209)], [(861.6, 1209.6), (863, 1215), (869, 1222), (875, 1228.6)])], [kringlijn(875, 1178, 11.6, 1.2), *[LineString(vloei([(875+a, 1167), (875+b, 1178), (875+a, 1189)], 4)).buffer(.5) for a, b in ((-3, -6), (3, 6))], Polygon([(857, 1190), (861, 1194), (857.6, 1197)]), Polygon([(893, 1190), (889, 1194), (892.4, 1197)]), Polygon([(873, 1201.6), (877, 1201.6), (875, 1206)])]
    if n == 14: return 167.4, [((167.4, 1408), [(164.4, 1416), (160.2, 1422.6)], [(164, 1426), (167.4, 1430)]), ((167.4, 1475), (163.6, 1477.4), (167.4, 1488)), ((167.4, 1547.6), (167.4, 1554.4, 1))], [*delen(ster(149, 1445, 13)), Point(149, 1445).buffer(2.4), V((156.4, 1468.6), (160.6, 1465), (162, 1472)), Point(151.8, 1482).buffer(2.2), V([(156, 1484), (158.8, 1487), (157.6, 1490.6), (154.8, 1488)], (156, 1484)), V([(160.4, 1491), (161.4, 1495), (159.6, 1499.6), (158, 1496)], (160.4, 1491)), veeg([(159.4, 1503), (158.4, 1508.6), (153, 1512.6), (148, 1510.6), (147.6, 1506.6)], 4, 1.8), V((159.8, 1519), [(160, 1525), (157, 1531), (154, 1531.6)], [(153.6, 1528), (156.4, 1524)])], []
    if n == 15: return 367.4, [((367.4, 1532.8), (367.4, 1541.2, 1))], [V([(346, 1457.6), (341, 1452.6), (339, 1444), (341, 1437), (346.4, 1434.8), (351.6, 1438), (351.6, 1444), (347, 1447)], [(343.4, 1447), (343.4, 1452)], (346, 1457.6)), V((361.8, 1448), (361.8, 1470), [(357, 1465), (348.4, 1460)], [(355, 1458.6), (360, 1455)]), V([(339.6, 1466.4), (343, 1467), (344, 1470.6), (341, 1470)], (339.6, 1466.4)), V([(346.6, 1474.4), (350, 1475.6), (351.6, 1479), (348.4, 1478.4)], (346.6, 1474.4)), V([(356, 1480.4), (357.2, 1485), (355, 1489), (353.4, 1485)], (356, 1480.4)), veeg([(357.4, 1491), (356, 1498), (350.6, 1501.6), (344.6, 1499.6), (343.4, 1496)], 2.4, 5)], []
    if n == 16: return 568.8, [((568.8, 1437), (565, 1431.6), (561.6, 1428.4), [(563.4, 1434), (561, 1441.4), (554, 1447), (546, 1448.4), (541.6, 1446.6)], [(547, 1451.6), (557, 1453), (564, 1449.4)], (568.8, 1453)), ((568.8, 1456), (563.6, 1462.6), (568.8, 1470))], [V([(541.4, 1444.6), (538.4, 1439), (538, 1432), (542, 1427.8), (547, 1428.4), (549, 1432.6), (546.4, 1437), (541.6, 1437.6)], (541.4, 1444.6)), V((542, 1463.6), (554, 1473), (549.4, 1474.4), (546, 1478)), V([(556.4, 1475.6), (559, 1481), (559.4, 1488), (556.6, 1495)], (551.4, 1495.8), [(555.4, 1490.6), (555, 1482)], (556.4, 1475.6)), V((564, 1501), (564, 1518), (559.6, 1511.4), (560.6, 1507.6), (556.6, 1505.6))], []
    if n == 17: return 770, [((770, 1503.6), [(763, 1492), (758.6, 1481), (757.6, 1470)], (759.6, 1469), (770, 1489)), ((770, 1516), (770, 1524.4, 1))], [V([(757.6, 1466.6), (750.6, 1462.6), (748, 1456), (750, 1450.4), (755.4, 1448), (761, 1450.4), (762, 1455)], (758, 1457.4), (757.6, 1466.6))], []
    return 973, [((973, 1471), (965.6, 1477.6), [(968, 1484), (973, 1494)]), ((973, 1509), [(970.6, 1517), (966.8, 1525.6)], (968.6, 1529.4), (973, 1532)), ((973, 1535.4), (967.8, 1532.4), (973, 1545))], [V((943.6, 1458.4), (954.8, 1465), (948.8, 1469.4), (946.8, 1465)), V((958.6, 1489), [(960.8, 1497), (960.6, 1505)], [(958.4, 1501), (957.6, 1495)], (958.6, 1489))], [LineString(vloei(p, 5)).buffer(.6) for p in ([(965, 1479), (958, 1487.6), (956, 1498), (958.6, 1510), (957.6, 1519)], [(981, 1479), (988, 1487.6), (990, 1498), (987.4, 1510), (988.4, 1519)])]


def plankje(g, n):
    """Een uitgezaagd schutplankje, met de open gaten door het hout heen."""
    vak, (x0, x1, y), z = PLANKJES[n]; Q = max(silhouet(B_140, f'plank {n}', vak, [('v', [(x0, y), (x1, y), (x1, z), (x0, z)]), *([('v', [(160, 1518), (174, 1518), (175, 1545), (166, 1562), (159, 1545)])] if n == 14 else [])], (), (x0, y, x1, 9999)), key=lambda q: q.area); c, L, D, G = gaten_(n)
    hout(g, Q, 14, draad=90, groef=G, gd=1.2, gaten=[*[om_het_midden(c, h) for h in L], *D, *[gespiegeld(d, c) for d in D]])


@blad(B_140, 'Eindversieringen', (-26, 12), 1642)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9, fig_10, fig_11a, fig_11b, fig_12, fig_13, fig_14, fig_15, fig_16, fig_17, fig_18): f(g)
