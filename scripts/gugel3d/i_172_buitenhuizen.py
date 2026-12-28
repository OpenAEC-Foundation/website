"""Gugel, plaat IV.34: buitenhuizen. Een houtvesterswoning met een zware toren, een kleine villa in vakwerk en drie geveltoppen."""
from i_161_tuinhuis import *
from i_158_woon_en_tuinhuis import delen_h, planken_h, schulprand, naald
from i_170_vakwerkhuizen import muur, deur_h, voet_h, dwarskap, dakkapel, schoorsteen, pionnen, balustrade, staaf_h, boog_h, spitsraam
from i_171_vakwerkhuizen import veelhoek, vloer_h, schoorboog, balkkoppen

B_172 = '206L'
RUIT = dict(b=9., h=6., mat=LEI, vorm='ruit')


# ---- Hulpfuncties ----
def boogvlak(x0, y0, x1, y1, plat=1.):
    """Een opening met een halfronde bovenkant; `plat` kleiner dan 1 drukt de boog neer."""
    r = (x1-x0)/2; m = (x0+x1)/2; return Polygon([(x0, y1), *[(m-r*math.cos(math.radians(a)), y0+r*plat-r*plat*math.sin(math.radians(a))) for a in range(0, 181, 12)], (x1, y1)])


def ring_(x, y, r, br, a0=0., a1=360., n=40):
    """Een cirkelband met straal r (hart) en breedte br, van hoek a0 tot a1 in graden (90 is boven)."""
    if a1-a0 >= 360: return Point(x, y).buffer(r+br/2, quad_segs=12).difference(Point(x, y).buffer(r-br/2, quad_segs=12))
    return band_h([(x+r*math.cos(math.radians(a)), y-r*math.sin(math.radians(a))) for a in (a0+(a1-a0)*i/n for i in range(n+1))], br)


def spijl_h(g, x, u, y0, y1, r=1., knopen=(.5,), mat=HOUT):
    """Een gedraaide spijl van y0 (boven) tot y1 met knopen op delen van de hoogte."""
    P = [(r, y1)]
    for k in sorted(knopen, reverse=True): m = y0+(y1-y0)*k; P += [(r, m+r*2.6), (r*2.4, m+r*1.2), (r*2.4, m-r*.6), (r, m-r*2)]
    hals(g, x, u, P+[(r, y0)], mat)


def steenmuur(g, A, B, y0, y1, ramen=(), laag=4.8, strek=14., mat=BAK, deuren=(), wissel=None, boog=1, dik=9.):
    """Een gemetselde muur tussen twee punten (x, uit), met ramen (x0, y0, x1, y1) in natuurstenen omlijsting; `deuren` lopen tot de voet door."""
    def doe(h, l):
        q = box(0, y0, l, y1); O = [boogvlak(*v, .5) if boog else box(*v) for v in ramen]; rand = [o.buffer(3, join_style=2) for o in O]; D = [box(*v) for v in deuren]; w = q.difference(unary_union([*rand, *D]))
        stenen_h(h, w, laag, strek, 0, 2, mat, voeg=.6, y0=y0, wissel=wissel); bk(h, w.intersection(box(.5, y0, l-.5, y1)), -1.6, -dik, MORTEL)
        for o, v in zip(O, ramen): r = o.buffer(3, join_style=2); bk(h, r.difference(box(v[0]-9, v[3], v[2]+9, 9e3)), .8, -dik, N, [o]); venster_h(h, o, 2, 3, -2.4, 4, 1.8, .9); bk(h, (v[0]-5, v[3], v[2]+5, v[3]+3.4), 2.6, -dik, N)
        for v in deuren: deur_h(h, v, 2, -1.6, 5, 3, .6)
    wandvlak(g, A, B, doe)


def wolfskapel(h, c, u, y0, y1, nok, top, r, hoofd, bl=8., bh=5.4, vorm='ruit', over=2.):
    """Een dakkapel onder een hoge spits op de voorkant: voorvlak op uitsprong u, van y0 tot de goot y1, met een zadeldakje (nok) naar het hoofddak; r is de halve breedte van de dakvoet."""
    w = r-over-3; k = (y1-nok)/r; bk(h, (c-w, y1, c+w, y0+6), u, u-3, HOUT, [box(c-w+2.4, y1+2, c+w-2.4, y0-2)]); venster_h(h, (c-w+2.4, y1+2, c+w-2.4, y0-2), 2, 3, u-.6, 2.4, 1, .7)
    for s in (-1, 1): dwars_h(h, c+s*(w-.6), lambda q: opgelegd(q, [(u-2.8, y0+4), (u-2.8, y1), (hoofd(y1)-1, y1), (hoofd(y0)-1, y0+4)], bl, bh))
    lig(h, c-r+1, c+r-1, u+r-1, u-3, y1-1, y1+1.4); dwarskap(h, c, nok, k, r, u, hoofd, bl, bh, LEI, vorm, 1.6, 1.)
    spits_h(h, c, u+.5, 4, [(.4, top), (r*.38, top+(y1-top)*.62), (r*.62, top+(y1-top)*.84), (r, y1)], bl*.8, bh*.8, LEI, vorm, .6); hals(h, c, u+.5, [(1.2, top+3), (1.2, top-1), (2.2, top-2.4), (1, top-4), (.8, top-6)], LOOD)


def opgelegd(q, P, bl, bh):
    """Een wangetje, aan beide kanten met leien bekleed."""
    v = Polygon(P).buffer(0); bk(q, v, 1, -1, LEI)
    for i in range(int((max(y for _, y in P)-min(y for _, y in P))/bh)+1):
        y = min(y for _, y in P)+i*bh
        for d in delen(v.intersection(box(-9e3, y, 9e3, y+.7))): bk(q, d, 1.5, -1.5, LEI, klein=.05)


# ---- Fig. 1: de houtvesterswoning ----
C1, N1, U1 = 445., 578., -199.                                          # as en nok van de topgevel, plaats van de grote nok
f1 = lambda x, p=0.: (N1+abs(x-C1)*1.946+p*2.19) if abs(x-C1) < 92 else 757+(abs(x-C1)-92)*.98+p*1.4
h1 = lambda y: U1+(y-N1)/1.946                                          # het grote dak: uitsprong van het voorste schild
TX, TU = 707., -79.                                                     # as van de toren


def toren_1(g):
    band = lambda i, x: LEI if i % 4 == 0 else BAK
    for a, e in veelhoek(TX, TU, 62, 24): wandvlak(g, a, e, lambda h, l: (stenen_h(h, box(0, 800, l, 930), 4.72, 16.4, 0, 2, BAK, voeg=.6, y0=800, wissel=band), bk(h, (0, 800, l, 930), -1.5, -5, MORTEL)))
    romp(g, TX, 24, [(60, 928), (65, 928), (66, 931), (66, 936), (64, 937)], N, 7.5, TU); P = [a for a, _ in veelhoek(TX, TU, 66, 24)]; voet_h(g, [*P, P[0]], 936, 973, 0, 12.4, 17.3, dik=6)
    for a, e in veelhoek(TX, TU, 62, 8):
        def schacht(h, l):
            m = l/2; v = box(m-9, 722, m+9, 762); r = v.buffer(3, join_style=2); w = box(0, 716, l, 792).difference(r); stenen_h(h, w, 4.72, 12.8, 0, 2, BAK, voeg=.6, y0=716); bk(h, w, -1.6, -6, MORTEL); bk(h, r, .6, -6, N, [v]); venster_h(h, v, 2, 3, -2, 3.4, 1.4, .8)
            bk(h, [(m-13, 769), (m-13, 765), (m+13, 765), (m+13, 769)], 3, -5, N)
            for x in (3, m-9, m+9): dwars_h(h, x, lambda q: houtnet(q, [box(-1, 688, 3, 714), band_h([(1, 713), (19, 690)], 4.4), box(-1, 685, 20, 690)], 2, -2))
            bk(h, (0, 710, l, 717), 2.4, -4); bk(h, (0, 690, l, 711), -3, -6, WIT); dwars_h(h, .6, lambda q: bk(q, pad('0,803 0,790 7,790 7,795 B6,798,3,803,0,804'), 2.4, -2.4, N))
        wandvlak(g, a, e, schacht)
    romp(g, TX, 8, [(60, 789), (65, 789), (67, 791), (67, 799), (63, 802), (60, 802)], N, 22.5, TU); romp(g, TX, 8, [(58, 683), (83, 683), (83, 690), (58, 690)], HOUT, 22.5, TU)
    for a, e in veelhoek(TX, TU, 81, 8):
        def klokkamer(h, l):
            m = l/2; w = (m-17, 612.5, m+17, 654); vakwand(h, [2.8, 14.4, l-14.4, l-2.8], [609.6, 657, 682], 0, 6, 5.2, gaten=[w], kruis={(0, 0): '-', (2, 0): '-'}, los=[box(m-13, 657, m-10, 682), box(m+10, 657, m+13, 682), schoorboog(6.4, 630, 22, 684, 4), schoorboog(l-6.4, 630, l-22, 684, 4)]); spitsraam(h, w, -.6, 2, ny=3, st=2)
            bk(h, (m-19, 653.6, m+19, 657.4), 3, -.1); r = unary_union([Point(m+4.6*math.cos(t), 670+4.6*math.sin(t)).buffer(3.6) for t in (0, 1.571, 3.142, 4.712)]); bk(h, box(m-9.6, 660, m+9.6, 679.4), -.4, -1.5, HOUT, [r]); bk(h, r, -1, -1.5, GROND)
            bk(h, (-1, 600, l+1, 607), 1, -5); [bk(h, (x-2.4, 599, x+2.4, 606.4), 5, .9) for x in (m-22, m, m+22)]
        wandvlak(g, a, e, klokkamer)
    romp(g, TX, 8, [(76, 600), (84, 600), (91, 597.4), (91, 595.6), (76, 595.6)], HOUT, 22.5, TU); spits_h(g, TX, TU, 8, [(45, 562), (53, 573), (68, 583.5), (83, 592), (92, 596.4)], **RUIT, rib=1.2)
    for a, e in veelhoek(TX, TU, 45, 8): wandvlak(g, a, e, lambda h, l: (bk(h, (0, 535, l, 564), 0, -4, HOUT, [box(l/2-7, 540, l/2+7, 560), *[box(x-2.6, y, x+2.6, y+7) for x in (6, l-6) for y in (541, 551)]]), bk(h, (.6, 538, l-.6, 562), -2.4, -3, GLAS), spitsraam(h, (l/2-7.2, 539.8, l/2+7.2, 560.2), -.6, 1, 1.4, .8, 3)))
    spits_h(g, TX, TU, 8, [(1.6, 374), (17, 430), (35, 500), (42, 520), (51, 536)], **RUIT, rib=1.2); romp(g, TX, 8, [(40, 535), (50, 535), (50, 538), (40, 538)], HOUT, 22.5, TU)
    hals(g, TX, TU, [(3, 384), (3.6, 378), (2.2, 374), (4.4, 370), (2, 366), (1, 362)], LOOD); pionnen(g, B_172, 'windvaan', (680, 250, 727, 368), 704.6, [(TX, TU, 0)], 1.4, 3)


def topgevel_1(g):
    """De topgevel van de vleugel: een boog tussen de windveren, met een balkon op een erker met drie zijden."""
    L_ = [(306, f1(306)), (353, 757), (C1, N1), (537, 757), (584, f1(584))]; onder = Polygon([(327, 790), (353, f1(353, 7)), (C1, f1(C1, 7)), (537, f1(537, 7)), (563, 790)])
    veer_h(g, [(x, y+.8) for x, y in L_], 6, 15, 10.4, rand=schulprand([(x, y+.8) for x, y in L_[1:4]], 8, 2.2, 8.4, 10, 10).difference(LineString(L_).buffer(5))); veer_h(g, [(x, y+.8) for x, y in L_], 2, 16.4, 14.8, zak=.2)
    V = [box(441, 585, 449, 672), box(400, 655, 490, 662), band_h([(445+86*math.cos(math.radians(a)), 750-84*math.sin(math.radians(a))) for a in range(-28, 209, 6)], 6), box(326, 786, 366, 791), box(524, 786, 564, 791), band_h([(338, 790), (360, 748)], 4), band_h([(350, 790), (361, 768)], 4), band_h([(552, 790), (530, 748)], 4), band_h([(540, 790), (529, 768)], 4)]; houtnet(g, V, 8, 1, binnen=onder)
    hals(g, C1, 4.5, [(.1, 681), (2, 678), (3, 675), (1.4, 673), (4, 671)], HOUT); bk(g, onder.difference(boogvlak(361, 666, 529, 792)).difference(box(400, 500, 490, 656)), 1.4, -1, HOUT)
    for x in (414, 423, 432.4, 457.6, 467, 476): spijl_h(g, x, 4.5, f1(x, 6), 656, .9, [k for k, y in ((1-(656-m)/(656-f1(x, 6)), m) for m in (650, 643, 632)) if .15 < k])
    # de wand achter de boog
    wand = Polygon([(355, 790), (355, f1(355, 5)), (C1, f1(C1, 5)), (535, f1(535, 5)), (535, 790)]);
    X = [364, 397, 427.5, 462.5, 493, 526]; G = [boogvlak(430.5, 694, 459.5, 788), (400, 723, 424.5, 762), (465.5, 723, 490, 762), (400, 696, 424.5, 717), (465.5, 696, 490, 717)]
    vakwand(g, X, [642, 692, 720, 765, 788], -26, 6, 6, gaten=G, wand=wand, kruis={(0, 2): '\\', (4, 2): '/', (0, 3): 'x', (1, 3): 'x', (3, 3): 'x', (4, 3): 'x'}); venster_h(g, G[0], 2, [712, 734, 758], -26.6, 5, 2.6, 1.2); [venster_h(g, v, 2, 2, -26.6, 5, 2, 1) for v in G[1:]]
    # vloer, balkon en erker
    bk(g, (318, 790, 572, 797), 10, -2); lig(g, 342, 552, -1, -27, 789, 796); Q = [(382, 0), (419.5, 38), (474.5, 38), (512, 0)]; vloer_h(g, [(q, w+(3 if w else 0)) for q, w in Q], 789, 797.4, HOUT)
    for a, e in zip(Q, Q[1:]): wandvlak(g, a, e, lambda h, l: (balustrade(h, 2, l-2, 763, 789, 0, 6, 2.4, 'rond'), [bk(h, (x-2.4, 759, x+2.4, 790), 1.6, -4) for x in (.4, l-.4)]))
    P = [(397, 0), (427, 29), (469, 29), (499, 0)]
    for a, e in zip(P, P[1:]):
        def erker(h, l):
            m = l/2; w = boogvlak(m-14, 828, m+14, 899); bk(h, (0, 812, l, 931), 0, -5, HOUT, [w]); venster_h(h, w, 2, [850, 875], -.8, 4, 2, 1); bk(h, (0, 797, l, 813), -2, -6, WIT); delen_h(h, (1, 812, l-1, 820), 4, 1.2, 1.4); bk(h, (0, 820.6, l, 826.4), 3, -.1); bk(h, (0, 898.6, l, 903.4), 3.4, -.1); bk(h, (0, 926, l, 931), 2.4, -.1)
            for s in (-1, 1): [bk(h, d, 1.4, -.1) for d in delen(ring_(m+s*16, 915, 10.4, 2.6).intersection(box(1, 904, l-1, 926)))]; bk(h, ring_(m, 903.6 if s < 0 else 926, 8, 2.4).intersection(box(1, 904, l-1, 926)), 1.8, -.1)
            h.knop(m, 915, 3, 'o1.4+2 r1', 0, HOUT)
        wandvlak(g, a, e, erker)
    for x, w in P[1:3]:
        romp(g, x, 8, [(3.4, 903), (3.4, 898), (2.2, 896), (2.2, 832), (3.4, 830), (4, 824), (4, 821)], HOUT, 0, w+1.6)
        for i in range(9): hals(g, x, w+1.6, [(2.2, 893-i*6.6), (3.2, 890.5-i*6.6), (2.2, 888-i*6.6)], HOUT)
    voet_h(g, P, 930, 973, 2, 12.4, 26, dik=9)
    for x, w, r in ((419, 34, 40), (475, 34, -40)): straal(g, x, lambda h: bk(h, pad('-6,797 3,797 3,800 B1,812,-5,813,-6,824'), 2, -2), (r,), w-2)
    # houten band en metselwerk onder de topgevel
    for a, e in ((340, 397), (499, 554)):
        X = [a+3, a+19.6, e-20, e-3]; vakwand(g, X, [800, 835], 0, 6, 5, gaten=[(X[0]+2.5, 802.5, X[1]-2.5, 832.5), (X[1]+2.5, 802.5, X[2]-2.5, 832.5)]); [venster_h(g, (X[i]+2.5, 802.5, X[i+1]-2.5, 832.5), 1, 2, -.6, 5, 1.4, .8) for i in (0, 1)]
        for x in (a+3, a+19.6) if a < C1 else (e-3, e-20): hals(g, x, 1.6, [(2, 833), (2, 826), (3.4, 824), (2, 821), (3, 816), (2, 811), (3.4, 808), (2, 805), (2, 802)], HOUT)
        steenmuur(g, (a, 0), (e, 0), 838, 930); bk(g, (a-1, 929, e+1, 934), 2.6, -8, N)
    for s in (-1, 1): bk(g, schoorboog(C1+s*107, 836, C1+s*134, 799, 4.4), 6, 0)


def houtvesterswoning(g):
    topgevel_1(g); V, A = 15., -374.
    zadeldak_h(g, C1, N1, [(92, 757), (139, f1(584))], V, A, **RUIT, vorst=2)
    # het grote dak met de rechterschilden, tot over de ingang
    for s, nw in ((1, lambda u: u), (-1, lambda u: 2*U1-u)):
        dakschild(g, [(C1, nw(U1), N1), (764, nw(U1), N1), (764, nw(-107), 757), (537, nw(-107), 757)], buiten=(0, s), **RUIT); dakschild(g, [(537, nw(-107), 757), (764, nw(-107), 757), (764, nw(-45), 818), (570, nw(-45), 818), (570, nw(-74), 790)], buiten=(0, s), **RUIT)
        bk(g, (560 if s > 0 else 552, 816, 690 if s > 0 else 762, 822), nw(-45)+1.4, nw(-45)-1.6, HOUT)
    stok(g, (C1, U1, N1-.6), (764, U1, N1-.6), 2.6, mat=LOOD)
    # ---- de portiek ----
    steenmuur(g, (554, -118), (664, -118), 823, 934, deuren=[(36, 874, 78, 933)]); lig(g, 554, 664, -48, -117, 819.6, 823); lig(g, 554, 664, -50, -58, 823, 831)
    lig(g, 555, 662, -80, -117, 933, 973, N); lig(g, 555, 566.6, -49, -80, 933, 973, N); [lig(g, 583.4, 634, -50-i*5, -80, 939+(5-i)*5.8, 939+(6-i)*5.8-.3, N) for i in range(6)]
    for a, e in ((567, 583), (634.4, 662)):
        lig(g, a, e, -47, -80, 941, 973, N); lig(g, a-1, e+1, -45.6, -80, 937, 941.4, N); lig(g, a-1, e+1, -45.6, -80, 950, 952.4, N); balustrade(g, a, e, 908, 937, -51, 3 if a < 600 else 5, 2.4, 'punt')
        x = e-1 if a < 600 else a+1; dwars_h(g, x, lambda h: balustrade(h, -80, -54, 908, 937, 1, 4, 2.4, 'punt'))
        for x in (a+2.6, e-3.4): staaf_h(g, x, -54, 831, 908, 2.7, kop_=5)
        bk(g, (a+5, 834, e-6, 837), -52, -56); bk(g, (a+5, 849, e-6, 852), -52, -56); [spijl_h(g, a+7+i*(e-a-15)/max(1, n-1), -54, 837, 849, .9) for n in (2 if a < 600 else 4,) for i in range(n)]
    for a, b in ((580, 602), (636, 614)): bk(g, schoorboog(a, 858, b, 831, 3.6), -52, -56)
    # ---- zij- en achtergevels ----
    steenmuur(g, (340, -360), (340, 0), 800, 930, [(x, 838, x+30, 896) for x in (40, 110, 180, 250, 308)]); steenmuur(g, (554, 0), (554, -118), 800, 930, [(14, 838, 40, 896)]); steenmuur(g, (554, -330), (554, -360), 800, 930)
    steenmuur(g, (554, -360), (340, -360), 797, 930, [(x, 838, x+34, 896) for x in (24, 90, 156)]); steenmuur(g, (758, -330), (554, -330), 800, 930, [(x, 838, x+30, 896) for x in (20, 74, 150)], deuren=[(114, 846, 140, 929)])
    fr = lambda u: (N1+abs(u-U1)*1.946) if abs(u-U1) < 92 else 757+(abs(u-U1)-92)*1.
    steenmuur(g, (758, -118), (758, -330), 800, 930, [(x, 838, x+30, 896) for x in (56, 116, 170)])
    def zij(h, l): V = Polygon([(0, 800), (0, fr(-118)+6), (81, N1+6), (173, 764), (l, 799), (l, 800)]); X = [3, 40, 81, 122, 160, l-3]; G = [(43, 700, 78, 750), (84, 700, 119, 750)]; vakwand(h, X, [640, 697, 753, 797], wand=V, gaten=G, kruis={(0, 2): 'x', (1, 2): 'x', (2, 2): 'x', (3, 2): 'x', (4, 2): 'x', (3, 1): '\\', (0, 1): '/'}); [venster_h(h, v, 2, 3, -.8, 5) for v in G]
    wandvlak(g, (758, -118), (758, -330), zij)
    def achter(h, l):
        V = Polygon([(0, 797), (0, f1(554, 5)), (l/2+2, f1(C1, 5)), (l, f1(340, 5)), (l, 797)]); X = [3, 36, 72, 109, 146, 180, l-3]; G = [(75, 700, 106, 752), (112, 700, 143, 752)]; vakwand(h, X, [640, 697, 755, 794], wand=V, gaten=G, kruis={**{(i, 2): 'x' for i in range(6)}, (1, 1): '/', (4, 1): '\\', (2, 0): '/', (3, 0): '\\'}); [venster_h(h, v, 2, 3, -.8, 5) for v in G]
    wandvlak(g, (554, -360), (340, -360), achter); keer_h(g, 180, (C1, 0), (C1, A+15), lambda h: veer_h(h, [(C1-139, f1(306)), (C1-92, 757), (C1, N1), (C1+92, 757), (C1+139, f1(306))], 8, 15, 11))
    for x, u0, u1 in ((309, 13, A+2), (581, 13, -44), (581, -352, A+2)): lig(g, x-2, x+2, u0, u1, f1(x)+1, f1(x)+6)
    voet_h(g, [(554, -330), (554, -360), (340, -360), (340, 0), (397, 0)], 930, 973, 2.6, 12.4, 26); voet_h(g, [(499, 0), (554, 0), (554, -118)], 930, 973, 2.6, 12.4, 26); voet_h(g, [(758, -118), (758, -330), (554, -330)], 930, 973, 2.6, 12.4, 26)
    # ---- dakkapellen, schoorsteen en bekroningen ----
    wandvlak(g, (340, -374), (340, 0), lambda h, l: wolfskapel(h, l-64, -6, 762, 724, 709, 674, 18, lambda y: -105+(y-N1)/1.946))
    dakkapel(g, 566.5, h1(669)+1, 40, 669, 650, 643, h1, 7, 4.6, LEI, 'ruit', over=6, driehoek=1); lig(g, 541, 592, h1(669)+6, h1(669)-6, 668.6, 673.6); hals(g, 566.5, h1(669)+3, [(2.4, 646), (1.2, 638), (2.6, 635), (1, 632), (1.8, 625), (.7, 623), (.1, 596)], LOOD)
    schoorsteen(g, 546, U1, 14, 14, 610, 528, 4.6, kap=0, rand=2.6); lig(g, 439.6, 450, 14, 4, 565, 581); hals(g, C1, 9, [(3, 566), (2, 561), (4, 556), (2, 551)], LOOD)
    pionnen(g, B_172, 'vaan1', (434, 483, 455, 562), 444.7, [(C1, 9, 0)], 1.4, 3); pionnen(g, B_172, 'vaan2', (332, 619, 356, 670), 345, [(345, -64, 0)], 1.2, 3)
    toren_1(g)


# ---- Fig. 2: de kleine villa ----
TL, KL = lambda x: 1253-(x-306)*.222, .222                              # de bovenkant van het linker dak
CM = 587.                                                               # as van het middendeel


def kroonlijst(h, l, over):
    """De lijst onder het vlakke dak van het middendeel: velden, balkkoppen, schoren onder het overstek en een kam van palmetten."""
    n = max(2, round(l/33)); X = [2.4+(l-4.8)*i/n for i in range(n+1)]; bk(h, (-1, 1146, l+1, 1172), 0, -4, HOUT); bk(h, (-2, 1169, l+2, 1174), 3, -4); bk(h, (-1, 1182, l+1, 1186), 2, -8); bk(h, (0, 1174, l, 1182), -3, -8)
    for x in X: bk(h, (x-3.4, 1174, x+3.4, 1181.6), 4, -4); dwars_h(h, x, lambda q: houtnet(q, [box(0, 1146, over-3, 1150), schoorboog(1.6, 1168, over*.62, 1149, 3.4)], 1.8, -1.8))
    for a, e in zip(X, X[1:]): bk(h, box(a+3, 1159, e-3, 1168.4), .9, -.1, HOUT, [box(a+5, 1161, e-5, 1166.6)]); [h.krul((a+e)/2+s*(e-a)*.17, 1163.8, 2.2, 0, .8, s, 0, HOUT) for s in (-1, 1)]


def kam(h, l, y):
    """Een kam van palmetten met kleine lobben ertussen op de rand van het dak."""
    n = round(l/34.4); w = l/n; bk(h, (0, y-2.4, l, y+.2), 0, -1.6, LOOD)
    for i in range(n+1): x = i*w; q = unary_union([Point(x, y-5.6).buffer(3.4), *[Point(x+s*4.2, y-3.6).buffer(2.6) for s in (-1, 1)]]).intersection(box(0, 0, l, y)); bk(h, q, .7, -2, LOOD, [Point(x, y-5.6).buffer(1.4)]); bk(h, Point(x, y-5.6).buffer(1.3).intersection(q), 1.4, -.4, LOOD)
    bk(h, unary_union([Point((i+.5)*w/6, y-2.4).buffer(w/14) for i in range(n*6)]).intersection(box(0, y-6, l, y-2)), -.1, -1.5, LOOD)


def vensterpui(h, y0=1186):
    """De brede raampartij in het midden: boven twee paar smalle lichten met een roos, beneden een dubbele deurboog met een roos."""
    G = [boogvlak(a, 1220, a+11.4, 1261) for a in (559.4, 573, 590.6, 604.6)]+[unary_union([Point(c, 1204).buffer(3), *[Point(c+5*math.cos(t), 1204+5*math.sin(t)).buffer(4.6) for t in (0, 1.571, 3.142, 4.712)]]) for c in (571.6, 603)]; bk(h, (554.5, 1188, 618.5, 1264), -1, -6, HOUT, G); bk(h, (556, 1190, 617, 1262), -4, -4.8, GLAS)
    for c in (571.6, 603): bk(h, ring_(c, 1204, 12.6, 2.4), .2, -1.1)
    for a in (559.4, 573, 590.6, 604.6): bk(h, boogvlak(a-1.4, 1218.6, a+12.8, 1261).difference(boogvlak(a, 1220, a+11.4, 1262)), -.2, -1.1); [bk(h, (a, y, a+11.4, y+1), -2.2, -3.9) for y in (1231, 1246)]
    bk(h, (585.6, 1188, 588.8, 1264), .8, -1.1); bk(h, (554.5, 1264, 618.5, 1285), -1.4, -6); bk(h, (553, 1261.6, 620, 1265), 2.6, -4); L_ = [(558+i*1.5, 1275+4.6*math.sin(i*.55)) for i in range(39)]
    for s in (1, -1): bk(h, band_h([(x, 1275+s*(y-1275)) for x, y in L_], 1.6), 0+(.4 if s > 0 else 0), -1.5)
    for i in range(7): h.knop(562.3+i*8.57, 1275, 1.8, 'o1+1 r.4', -.8, HOUT)
    A = [boogvlak(a, 1331, a+25.4, 1387) for a in (558.6, 589.6)]; r = Point(586.8, 1318).buffer(9); bk(h, (554.5, 1296, 618.5, 1406), -1, -6, HOUT, [*A, r, *[Polygon([(586.8+s*14, 1323), (586.8+s*28, 1302), (586.8+s*28, 1327)]) for s in (-1, 1)]]); bk(h, (556, 1298, 617, 1389), -4, -4.8, GLAS); bk(h, ring_(586.8, 1318, 10.8, 2.6), .4, -1.1)
    for a in (558.6, 589.6): bk(h, boogvlak(a-1.6, 1329.4, a+27, 1387).difference(boogvlak(a, 1331, a+25.4, 1388)), 0, -1.1); bk(h, (a+11.6, 1331.4, a+13.8, 1387), -2, -3.9); [bk(h, (a, y, a+25.4, y+w), -2, -3.9) for y, w in ((1346.6, 2.6), (1366, 1.2))]; bk(h, box(a, 1391.4, a+25.4, 1401.4), .4, -1.1, HOUT, [box(a+2, 1393.4, a+23.4, 1399.4)])
    bk(h, (553, 1387, 620, 1390.4), 2.4, -4)


def villa(g):
    # ---- het verhoogde middendeel ----
    A, W0, W1 = -170., 523., 653.; Y = [1187, 1210.6, 1235.6, 1260.4, 1291.5, 1322, 1350.5, 1380, 1408]; ladder = lambda j0=0: {(k, j): 'x' for k in (0, 2) for j in range(j0, 8)}
    vakwand(g, [525.6, 552, 621, 650.4], Y, 0, 6, 4.6, gaten=[(554.4, 1189.4, 618.6, 1285), (554.4, 1296, 618.6, 1405.6)], kruis=ladder(), bs=3); vensterpui(g); bk(g, (521, 1286, 655, 1297), 2.4, -5); [bk(g, (x-4, 1287, x+4, 1296), 4.6, 2) for x in (529, 648)]
    for a, e, vol in (((W1, 0), (W1, A), 0), ((W1, A), (W0, A), 0), ((W0, A), (W0, 0), 0)):
        def zijde(h, l): m = [2.6, 27, l/2, l-27, l-2.6]; G = [(m[i]+2.3, y, m[i+1]-2.3, z) for i in (1, 2) for y, z in ((1237.9, 1289), (1324.4, 1377.7))]; vakwand(h, m, Y, 0, 6, 4.6, gaten=G, kruis={**{(k, j): 'x' for k in (0, 3) for j in range(8)}, (1, 0): 'x', (2, 0): 'x', (1, 7): 'x', (2, 7): 'x'}, bs=3); [spitsraam(h, v, -.6, 2, ny=3) for v in G]
        wandvlak(g, a, e, zijde)
    P = [(517, 6), (658, 6), (658, A-6), (517, A-6)]; R = [(483, 41), (691, 41), (691, A-41), (483, A-41)]
    for a, e in zip(P, P[1:]+P[:1]): wandvlak(g, a, e, lambda h, l: kroonlijst(h, l, 34))
    vloer_h(g, R, 1142, 1146.4, HOUT); top = (CM, A/2, 1120)
    for a, e in zip(R, R[1:]+R[:1]): m = ((a[0]+e[0])/2-CM, (a[1]+e[1])/2-A/2); dakschild(g, [top, (*a, 1141), (*e, 1141)], 15, 40, LOOD, dik=1.6, buiten=m); wandvlak(g, a, e, lambda h, l: kam(h, l, 1141)); stok(g, (*a, 1140.6), top, 1.2)
    naald(g, CM, A/2, 1122, 1069, 8.4); schoorsteen(g, 534, -118, 19, 19, 1141, 1065, 5, rand=3.6)
    # ---- de linkervleugel onder een lessenaarsdak ----
    B, U = -156., -14.; wand = Polygon([(349, 1291), (349, TL(349)+8), (523, TL(523)+8), (523, 1291)]); X = [351.4, 399, 438.6, 478, 520.6]; G = [(401.4, 1317.6, 436.2, 1386.4), (441, 1317.6, 475.6, 1386.4)]
    vakwand(g, X, [1291, 1409], U, 6, 4.8, gaten=G, los=[box(351, 1347.6, 399, 1352.4), box(478, 1347.6, 521, 1352.4), box(399, 1312.4, 478, 1317.4), box(399, 1386.6, 478, 1391.4), *[band_h([(a, y), (e, z)], 3.4) for a, e in ((353.6, 396.8), (480.2, 518.4)) for y, z in ((1294, 1348), (1348, 1294), (1352, 1406), (1406, 1352))]])
    for v in G: w = boogvlak(v[0]+4, v[1]+3, v[2]-3, v[3]-2); bk(g, box(*v), U-.8, U-6, HOUT, [w]); venster_h(g, w.buffer(.2), 2, [1340, 1355, 1371], U-1.6, 4, 2, 1)
    L_ = [box(*v) for v in ((401.4, 1228, 436.2, 1257.6), (441, 1219, 475.6, 1257.6))]; open_ = [q.intersection(Polygon([(340, TL(340)+13), (523, TL(523)+13), (523, 1300), (340, 1300)])) for q in L_]; vakwand(g, X, [1200, 1260, 1289], U, 6, 4.8, gaten=open_, wand=wand)
    for q, D in zip(open_, ((411, 422.6), (453, 463.4))): bk(g, q.buffer(.2), U-3, U-4, GLAS); [bk(g, box(x-1.6, 1200, x+1.6, 1258).intersection(q), U-.2, U-5) for x in D]
    bk(g, (346, 1285.6, 524, 1296.6), U+3, U-4); dakschild(g, [(304, 22, TL(304)), (525, 22, TL(525)), (525, B-22, TL(525)), (304, B-22, TL(304))], 9.4, 7.6, PAN, 'rond', buiten=(-.3, 0)); r = lambda a, e, y0, y1: Polygon([(a, TL(a)+y0), (e, TL(e)+y0), (e, TL(e)+y1), (a, TL(a)+y1)])
    for u in (21, B-17): bk(g, r(306, 523, 1.6, 9), u, u-4); bk(g, r(306, 523, 1.6, 3.6), u+1.2, u-.2)
    for u in (-26, -60, -94, -128): bk(g, r(312, 350, 2.4, 9), u, u-5)
    lig(g, 303, 307, 22, B-22, TL(305)+1, TL(305)+8); lig(g, 343, 350, 20, U, TL(346)+9, TL(346)+15)
    x = 346; staaf_h(g, x, -8, 1262, 1289, 2.8, kop_=4); bk(g, (342, 1288, 350, 1296), -4, -13); dwars_h(g, x, lambda h: bk(h, [(-12, 1257), (16, 1254), (16, 1258), (-4, 1284), (-12, 1284)], 1.6, -1.6))
    muur(g, (349, B), (349, U), [1263, 1291, 1350, 1409], 'xrxrx', r=1, b=4.8, ny=3); muur(g, (523, B), (349, B), [1256, 1291, 1350, 1409], 'xrrrx', r=1, b=4.8, ny=3)
    # ---- de teruggelegen rechtervleugel met de veranda ----
    TR = lambda x: 1240+(x-653)*.34; muur(g, (653, -64), (700, -64), [1264, 1296, 1409], 'o', r=1, b=4.8); muur(g, (700, -64), (700, B), [1262, 1291, 1350, 1409], '\\r/', r=1, b=4.8); muur(g, (700, B), (653, B), [1262, 1291, 1350, 1409], 'x', r=1, b=4.8)
    wandvlak(g, (653, -64), (700, -64), lambda h, l: (bk(h, [(0, 1262), (0, 1248), (l, 1264)], 0, -6), deur_h(h, (5, 1299, l-5, 1408), 1, -.6, 5, 3, .6))); dakschild(g, [(652, -34, TR(652)), (738, -34, TR(738)), (738, B-22, TR(738)), (652, B-22, TR(652))], 9.4, 7.6, PAN, 'rond', buiten=(.3, 0))
    for u in (-35, B-18): bk(g, Polygon([(654, TR(654)+2), (738, TR(738)+2), (738, TR(738)+8), (654, TR(654)+8)]), u, u-4)
    vloer_h(g, [(653, -14), (766, -14), (766, B), (653, B)], 1409, 1416.6, HOUT); vloer_h(g, [(655, -16), (764, -16), (764, B+2), (655, B+2)], 1416.6, 1440, N)
    K = [(757, -20), (757, -86), (757, B+6)]; S_ = [(706.6, -20), *K]
    for x, u in S_:
        staaf_h(g, x, u, 1305, 1409, 2.8, kop_=6)
        if u == -20: [bk(g, boog_h(x+s*2, 1338, x+s*22, 1306, 1312, 3), u+1.6, u-1.6) for s in ((1,) if x < 720 else (-1,))]
        if x > 720: [dwars_h(g, x, lambda h: bk(h, boog_h(u+s*2, 1338, u+s*22, 1306, 1312, 3), 1.6, -1.6)) for s in ((1, -1) if u == -86 else (-1,) if u == -20 else (1,))]
    lig(g, 648, 768, -17, -23, 1299, 1305); lig(g, 754, 760, -14, B+2, 1299, 1305); lig(g, 648, 768, B+9, B+3, 1299, 1305); [lig(g, x-1.8, x+1.8, -10, B-2, 1294, 1299) for x in (664, 682, 700.6, 718, 736, 750)]
    ruitje = lambda h, x0, x1: (bk(h, (x0, 1385, x1, 1389), 1.4, -2.4), bk(h, (x0, 1404, x1, 1409), 1, -2), [bk(h, d, 0 if s > 0 else -.9, -.9 if s > 0 else -1.8, HOUT, klein=.1) for s in (1, -1) for i in range(-3, int((x1-x0)/6)+4) for d in delen(band_h([(x0+i*6-s*10, 1386), (x0+i*6+s*10, 1406)], 1.3).intersection(box(x0, 1388, x1, 1405)))])
    dwars_h(g, 757, lambda h: (ruitje(h, -83, -23), ruitje(h, B+9, -89))); wandvlak(g, (706.6, -20), (757, -20), lambda h, l: ruitje(h, 3, l-3)); wandvlak(g, (757, B+6), (700, B+6), lambda h, l: ruitje(h, 3, l-.3))
    for i, (a, e) in enumerate(((681, 711), (675, 718), (668, 725), (662, 732))): lig(g, a, e, -14+(i+1)*8, -14, 1416.8+i*5.8, 1416.8+(i+1)*5.8-.2, N)
    # ---- voet ----
    for a, e, u0, u1 in ((346, 524, U+4, B-4), (520, 656, 4, A-4)): lig(g, a, e, u0, u1, 1406, 1411.4); lig(g, a-1.4, e+1.4, u0+1.4, u1-1.4, 1411.4, 1416.6, N); lig(g, a+1, e-1, u0-1, u1+1, 1416.6, 1440, N)


# ---- Geveltoppen: fig. 3, 4 en 5 ----
def lijf(g, a, e, diep, Y, code, wand=None, uit=0.):
    """De romp achter een geveltop: twee zijwanden en een vlakke achterwand onder de kap."""
    muur(g, (a, -diep), (a, uit), Y, code, r=0, b=5); muur(g, (e, uit), (e, -diep), Y, code[::-1].replace('/', '!').replace('\\', '/').replace('!', '\\'), r=0, b=5)
    q = Polygon(wand); X = [a+3+(e-a-6)*i/6 for i in range(7)]; keer_h(g, 180, ((a+e)/2, 0), ((a+e)/2, -diep), lambda h: vakwand(h, X, [min(y for _, y in wand)+(Y[0]-min(y for _, y in wand))*.5, *Y], 0, 6, 5, wand=q, kruis={**{(i, 1): 'x' for i in (0, 5)}, (1, 1): '/', (4, 1): '\\', (2, 1): '|', (3, 1): '|'}))


def fig_3(g):
    """Een topgevel met een balkon achter een grote boog, op een open galerij."""
    c, D = 339.5, -118.; f = lambda x, p=0.: 243+abs(x-c)*1.348+p*1.678 if abs(x-c) < 92 else 367+(abs(x-c)-92)*.75+p*1.25
    zadeldak_h(g, c, 243, [(92, 367), (143.5, f(483))], 14, D-14, 8, 6.4, LEI, 'recht', vorst=1.8); L_ = [(196, f(196)+.8), (247.5, 367.8), (c, 243.8), (431.5, 367.8), (483, f(483)+.8)]; veer_h(g, L_, 5, 14.6, 10.6, rand=schulprand(L_, 8, 1.9, 6.6, 8.6, 8.6).difference(LineString(L_).buffer(4))); veer_h(g, L_, 1.8, 16, 14.4, zak=.2)
    onder = Polygon([(212, 401), (247.5, f(247.5, 5)), (c, f(c, 5)), (431.5, f(431.5, 5)), (467, 401)]); boog = band_h([(c+78*math.cos(math.radians(a)), 388-80*math.sin(math.radians(a))) for a in range(-10, 191, 5)], 6)
    houtnet(g, [box(334.4, 250, 344.6, 322), box(300, 301, 379, 308), boog, box(318, 277.6, 361, 281.6), box(255.6, 366, 263.4, 402), box(415.6, 366, 423.4, 402), band_h([(230, 402), (262, 366)], 4), band_h([(449, 402), (417, 366)], 4), ring_(318.4, 303, 17.6, 3.4, 0, 90), ring_(360.6, 303, 17.6, 3.4, 90, 180)], 7, 1, binnen=onder)
    for x in (311, 316.4, 321.8, 327.2, 351.8, 357.2, 362.6, 368): bk(g, box(x-1.4, 286, x+1.4, 302).intersection(onder), 5.4, 2.4)
    for x in (326, 330.4, 348.6, 353): bk(g, box(x-1, 256, x+1, 278).intersection(onder), 5.4, 2.4)
    for y in (280, 305): g.knop(c, y, 4, 'o1.6+2.2 r1.4', 7, HOUT)
    hals(g, c, 4, [(.1, 331), (2.4, 328), (3.4, 325), (2, 323), (4.4, 321)], HOUT)
    for x in (249.4, 429.6): bk(g, ring_(x, 390, 8.6, 3), 6, 1.6); bk(g, Point(x, 390).buffer(9).difference(unary_union([Point(x+4*math.cos(t), 390+4*math.sin(t)).buffer(2.4) for t in (.785, 2.356, 3.927, 5.498)])), 3, 1.8)
    bk(g, (212, 400, 268, 406), 8, -3); bk(g, (411, 400, 467, 406), 8, -3)
    # de terugliggende wand boven, met deuren naar het balkon
    X = [272, 284, 306.6, 328, 351, 372.4, 395, 407]; w = Polygon([(262, 400), (262, f(262, 4)), (c, f(c, 4)), (417, f(417, 4)), (417, 400)]); G = [(X[i]+2.4, y0, X[i+1]-2.4, y1) for i in (2, 3, 4) for y0, y1 in ((342, 398),)]
    vakwand(g, X, [300, 326, 340, 399], -28, 6, 4.8, gaten=[*G, *[(X[i]+2.4, 328.4, X[i+1]-2.4, 337.6) for i in (2, 3, 4)]], wand=w, kruis={(1, 2): '\\', (5, 2): '/'}); [deur_h(g, v, 1, -28.8, 5, 2.4, .6) for v in G]; bk(g, (306, 328, 373, 338), -31, -32, GLAS)
    lig(g, 263, 416, 3, -28, 396, 401); bk(g, (262, 382, 417, 386.4), 5, -2); bk(g, (262, 395.6, 417, 401), 5, -2); bk(g, (262, 365.4, 417, 368.4), 5, -2)
    for i, x in enumerate((284, 306.6, 328, 351, 372.4, 395)): bk(g, (x-2.4, 366, x+2.4, 396), 5.6, -2); bk(g, (x-3, 386.4, x+3, 395.6), 7.4, 4)
    for i, (a, e) in enumerate(zip((265, 286.4, 309, 330.4, 353.4, 374.8, 397.4), (281.6, 304.2, 325.6, 348.6, 370, 392.6, 414))):
        m = (a+e)/2; v = box(a, 368.4, e, 382); q = Polygon([(m-5, 375.2), (m, 369.4), (m+5, 375.2), (m, 381)]) if i % 2 else unary_union([Point(m-3.4, 375.2).buffer(3), Point(m+3.4, 375.2).buffer(3), box(m-3, 373.6, m+3, 376.8)]); bk(g, v, 2.4, 0, HOUT, [q, *[Point(p).buffer(3.4) for p in ((a+.4, 368.8), (e-.4, 368.8), (a+.4, 381.6), (e-.4, 381.6))]])
    # de galerij eronder
    for s in (-1, 1):
        a, e = (230, 264.4) if s < 0 else (414.6, 449); a, e = (a, e) if s < 0 else (c*2-264.4, c*2-230); X = [a+2.6, e-2.6]; m = (a+e)/2
        vakwand(g, X, [407, 436.6, 450, 464], 0, 6, 5, gaten=[(X[0]+2.5, 409.5, X[1]-2.5, 434)], los=[band_h([(m+s*9, 438), (m-s*3, 462)], 3.6)]); venster_h(g, (X[0]+2.5, 409.5, X[1]-2.5, 434), 2, 2, -.6, 5, 2, 1); [hals(g, x, 1.4, [(2.2, 434), (2.2, 429), (3.4, 427), (2.2, 424), (3.2, 420), (2.2, 416), (3.4, 413), (2.2, 410)], HOUT) for x in X]
        dwars_h(g, e-.6 if s < 0 else a+.6, lambda h: vakwand(h, [-26, -3], [407, 436.6, 464], 1, 4, 4, kruis={(0, 1): '\\'}))
        bk(g, schoorboog(a if s < 0 else e, 432, (a if s < 0 else e)+s*20, 407, 3.6), 5, 1)
    X = [267, 283, 304, 328, 351, 375, 396, 412]; G = [(X[i]+2.4, 409.4, X[i+1]-2.4, 462) for i in (1, 3, 5)]; vakwand(g, X, [406, 418.6, 449.6, 464], -28, 6, 4.8, gaten=G); [deur_h(g, v, 1, -28.8, 5, 2.4, .65) for v in G]; lig(g, 264, 415, 0, -28, 464, 468); balustradespijlen(g, 266, 413, 449, 465, 0, 26)
    bk(g, (229, 463, 450, 468.6), 4, -4); bk(g, (232, 468.6, 447, 475.6), -2, -8); [bk(g, (x-4, 468.8, x+4, 475.4), 6, -3) for x in (229, 252, 268, 290, 306, 328, 351, 373, 389, 411, 427, 450)]
    lijf(g, 230, 449, -D, [410, 436.6, 464], '/|x|\\', [(230, 464), (230, f(230, 5)), (247.5, f(247.5, 5)), (c, f(c, 5)), (431.5, f(431.5, 5)), (449, f(449, 5)), (449, 464)]); lig(g, 230, 449, 0, D, 464, 475.4)
    voet_h(g, [(233, D+2), (233, -4), (273, -4), (306, 16), (375, 16), (408, -4), (446, -4), (446, D+2), (233, D+2)], 475.6, 494, 0, 9, 24, dik=8); lig(g, 236, 443, -7, D+5, 488, 493, MORTEL); vloer_h(g, [(271, -3), (305, 17.4), (376, 17.4), (410, -3)], 474.6, 480, N)
    for doe in (lambda d: wandvlak(g, (230, D), (230, 0), d), lambda d: wandvlak(g, (449, 0), (449, D), d)): doe(lambda h, l: wolfskapel(h, l/2, -29, 354, 330, 314, 286, 11, lambda y: 230-c+(y-243)/1.348, 5.4, 4.4, 'recht', 1))
    for x in (258.4, 420.6): pionnen(g, B_172, 'pion', (250, 261, 268, 291), 258.4, [(x, D/2, 0)], 1.1, 3, .4)
    lig(g, c-4.4, c+4.4, 13, 4, 232, 246); pionnen(g, B_172, 'pion3', (320, 143, 356, 241), 338.4, [(c, 8.5, 0)], 1.3, 3)


def balustradespijlen(h, x0, x1, y0, y1, uit, n):
    """Een borstwering van gedraaide spijlen tussen twee regels."""
    bk(h, (x0, y0-1.6, x1, y0+1.6), uit+2, uit-2.4); bk(h, (x0, y1-2.4, x1, y1+.6), uit+1.6, uit-2)
    for i in range(n): spijl_h(h, x0+(i+.5)*(x1-x0)/n, uit-.2, y0+1.6, y1-2.4, .8, (.28, .72))


def fig_5(g):
    """Een topgevel met een radvenster boven een boog."""
    c, D = 189.5, -112.; f = lambda x, p=0.: 617+abs(x-c)*1.845+p*2.1 if abs(x-c) < 56.6 else 721.4+(abs(x-c)-56.6)*1.02+p*1.43
    zadeldak_h(g, c, 617, [(56.6, 721.4), (105, f(294.5))], 14, D-12, 8, 6.4, LEI, 'recht', vorst=1.8); L_ = [(84.5, f(84.5)+.8), (132.9, 722.2), (c, 617.8), (246.1, 722.2), (294.5, f(294.5)+.8)]; veer_h(g, L_, 6.4, 14.6, 10.6, zak=.2); veer_h(g, L_, 2, 16, 14.4, zak=.2)
    for a, e in zip(L_, L_[1:]):
        l = math.dist(a, e); n = int(l/6.4); s = 1 if a[0] < c else -1; nx, ny = (-(e[1]-a[1])/l, (e[0]-a[0])/l)
        for i in range(n): t = (i+.5)/n; q = Point(a[0]+(e[0]-a[0])*t+nx*7.4, a[1]+(e[1]-a[1])*t+ny*7.4).buffer(1.5, quad_segs=3); bk(g, q, 14, 11)
    onder = Polygon([(100, 770), (132.9, f(132.9, 6)), (c, f(c, 6)), (246.1, f(246.1, 6)), (279, 770)]); rad = ring_(c, 672, 19.6, 3.6)
    boog = boogvlak(139.6, 699.6, 239.4, 771).buffer(0); schoor = unary_union([Polygon([(177, 686), (181, 690), (136, 736), (136, 727)]), Polygon([(202, 686), (198, 690), (243, 736), (243, 727)])]); haunch = Polygon([(181, 690), (198, 690), (243, 736), (243, 771), (136, 771), (136, 736)]).difference(boog)
    houtnet(g, [rad, box(134.6, 728, 139.4, 771), box(239.6, 728, 244.4, 771), schoor, box(c-1.6, 630, c+1.6, 652), box(150, 693.6, 229, 698), box(105, 756, 109.4, 771), box(269.6, 756, 274, 771), box(158, 671, 171, 675), box(208, 671, 221, 675), band_h([(122, 741), (134.6, 753)], 4), band_h([(257, 741), (244.4, 753)], 4), haunch], 7, 1, binnen=onder)
    for d in delen(onder.difference(unary_union([Point(c, 672).buffer(18), boog, Polygon([(150, 698), (229, 698), (243, 736), (243, 771), (136, 771), (136, 736)])])).difference(unary_union([Point(x+6*math.cos(t), 757+5.4*math.sin(t)).buffer(3.2) for x in (121.4, 257.6) for t in (-1.571, .524, 2.618)]))): d.area > 4 and bk(g, d, 2.4, 1)
    for i in range(8): a = math.radians(45*i); q = Polygon([(c+5*math.cos(a), 672+5*math.sin(a)), (c+13*math.cos(a+.13), 672+13*math.sin(a+.13)), (c+17.8*math.cos(a+.04), 672+17.8*math.sin(a+.04)), (c+17.8*math.cos(a-.04), 672+17.8*math.sin(a-.04)), (c+13*math.cos(a-.13), 672+13*math.sin(a-.13))]); bk(g, q, 5.4, 2.6)
    bk(g, ring_(c, 672, 5, 2.4), 6.4, 2); g.knop(c, 672, 2.4, 'o1+1.4 r.6', 5, HOUT); bk(g, Point(c, 672).buffer(18.4), .6, -.6, HOUT); bk(g, (c-2, 694, c+2, 712), 7.6, 1); bk(g, (c-3, 709, c+3, 715), 8.2, 1)
    # de terugliggende wand met de ramen
    X = [143, 164.4, c, 219.4-.8, 237]; G = [(X[i]+2.6, 712.6, X[i+1]-2.6, 748.4) for i in (1, 2)]; w = Polygon([(136, 771), (136, f(136, 5)), (c, f(c, 5)), (243, f(243, 5)), (243, 771)]); vakwand(g, X, [688, 710, 751, 770], -24, 6, 5, gaten=G, wand=w, kruis={(1, 2): 'v', (2, 2): 'v', (0, 2): '\\', (3, 2): '/', (0, 1): '-', (3, 1): '-'}); [venster_h(g, v, 1, 1, -24.8, 5, 2.4, 1, lood=5) for v in G]
    for x in (166, 182, 197, 213): bk(g, ring_(x, 770, 7.6, 2.2, 0, 180), -20, -23.9); bk(g, ring_(x, 770, 3.6, 1.6, 0, 180), -20, -23.9)
    lig(g, 140, 239, 1, -24, 769, 773); bk(g, (86, 768.6, 293, 773), 10, -3); bk(g, (107, 773, 272, 779.4), 2, -5); bk(g, (104, 779.4, 275, 784), 4, -5); [bk(g, (x-3.4, 773.4, x+3.4, 779.2), 5.6, -2) for x in (107.4, 137, 164.4, c, 218.6, 242, 271.6)]
    # de verdieping eronder, afgebroken op de rand van de tekening
    X = [107.4, 137, 164.4, c, 218.6, 242, 271.6]; G = [(X[i]+2.6, 786.4, X[i+1]-2.6, 815) for i in (2, 3)]; vakwand(g, X, [784, 803, 817], 0, 6, 5, gaten=G); [venster_h(g, v, 1, [803], -.8, 5, 2.4, 2, lood=5) for v in G]
    for x, s in ((105, -1), (274, 1)):
        for u in (4, -52, D+6): bk(g, schoorboog(x, 806, x+s*17, 775, 4.4), u, u-5)
        lig(g, min(x, x+s*18), max(x, x+s*18), 13, D-11, 771.6, 775)
    lijf(g, 104.8, 274.2, -D, [784, 803, 817], '/|x|\\', [(104.8, 819.4), (104.8, f(104.8, 5)), (132.9, f(132.9, 5)), (c, f(c, 5)), (246.1, f(246.1, 5)), (274.2, f(274.2, 5)), (274.2, 819.4)]); lig(g, 105, 274, -1, D, 773, 779); lig(g, 107, 272, -3, D+4, 814, 818)
    P = [(5.4, 631), (4.6, 627), (2.8, 620), (1.8, 610), (1.5, 598), (1.6, 592), (3.4, 590), (5.6, 587), (5.6, 585), (3.4, 582), (1.6, 580.6), (1.2, 579), (.1, 577.6)]; hals(g, c, 8, P, LOOD); [hals(g, c+s*8, 8, [(.1, 588.4), (1.6, 587), (1.6, 585.4), (.1, 584)], LOOD) for s in (-1, 1)]; bk(g, (c-9, 585.6, c+9, 587), 8.6, 7.4, LOOD)


def fig_4(g):
    """Een topgevel met een dubbele boog onder een wolfseind."""
    c, D = 899., -118.; f = lambda x, p=0.: 303+abs(x-c)*1.78+p*2.04 if abs(x-c) < 91 else 465+(abs(x-c)-91)*1.17+p*1.54; W = dict(b=6.4, h=5.4, mat=LEI, vorm='rond')
    for s in (-1, 1): x = lambda d: c+s*d; dakschild(g, [(c, -30, 303), (c, D-12, 303), (x(91), D-12, 465), (x(91), 12, 465), (x(52.4), 12, 396.3)], buiten=(s, 0), **W); dakschild(g, [(x(91), 12, 465), (x(91), D-12, 465), (x(139), D-12, f(x(139))), (x(139), 12, f(x(139)))], buiten=(s, 0), **W); stok(g, (c, -30, 303), (x(52.4), 13, 396.3), 1.2)
    dakschild(g, [(c, -30, 303), (846.6, 14, 396.3), (951.4, 14, 396.3)], buiten=(0, 1), **W); stok(g, (c, -30, 302.6), (c, D-12, 302.6), 1.8); lig(g, 845, 953, 15, 5, 395.6, 401)
    for a, e in (((846.6, 397), (808, 465.8)), ((808, 465.8), (760, f(760)+.8)), ((951.4, 397), (990, 465.8)), ((990, 465.8), (1038, f(1038)+.8))): q = LineString([a, e]).buffer(6, cap_style=2).intersection(Polygon([a, e, (e[0], 999), (a[0], 999)])); bk(g, q, 12.6, 8.4); bk(g, LineString([a, e]).buffer(2, cap_style=2).intersection(Polygon([a, e, (e[0], 999), (a[0], 999)])), 14, 12.4)
    onder = Polygon([(779, 505), (808, f(808, 6)), (849, f(849, 6)), (949, f(949, 6)), (990, f(990, 6)), (1019, 505)]); m = 486; binnen = boogvlak(c-65, m-65, c+65, 505); buiten = boogvlak(c-86, m-86, c+86, 505)
    rand = lambda r, br: boogvlak(c-r, m-r, c+r, 505).difference(boogvlak(c-r+br, m-r+br, c+r-br, 506)); straal_ = [band_h([(c+63*math.cos(math.radians(a)), m-63*math.sin(math.radians(a))), (c+100*math.cos(math.radians(a)), m-100*math.sin(math.radians(a)))], 4) for a in (12, 37, 64, 90, 116, 143, 168)]
    houtnet(g, [rand(69, 4.4), rand(88, 3.6), *straal_, box(807.4, 466, 811.6, 505), box(986.4, 466, 990.6, 505)], 7, 0, binnen=onder)
    for i in range(41):                                                 # platte spijlen tussen de twee bogen, met een rond gat
        a = math.radians(180*(i+.5)/41); u = (math.cos(a), -math.sin(a)); d = LineString([(c+70*u[0], m+70*u[1]), (c+80.6*u[0], m+80.6*u[1])]).buffer(1.9, cap_style=2); any(abs(math.degrees(a)-s) < 2.6 for s in (12, 37, 64, 90, 116, 143, 168)) or bk(g, d.intersection(onder), 5.6, 3, HOUT, [Point(c+78*u[0], m+78*u[1]).buffer(.8, quad_segs=2)])
    for y in (489.4, 494.4, 499.4): [bk(g, (c+s*70 if s > 0 else c-80.6, y-1.7, c+80.6 if s > 0 else c-70, y+1.7), 5.6, 3) for s in (-1, 1)]
    bk(g, onder.difference(binnen), 2.4, .2)
    for s in (-1, 1):
        for i in range(6): bk(g, band_h([(c+s*(92+i*4.6), 504), (c+s*(108+i*4.6-22), 482)], 3.2).intersection(onder).intersection(box(c+s*92 if s > 0 else 700, 400, 1100 if s > 0 else c-92, 504)), 4.4, 2.4)
        for a in range(40, 65, 4): r = math.radians(a); bk(g, LineString([(c+s*89*math.cos(r), m-89*math.sin(r)), (c+s*104*math.cos(r), m-104*math.sin(r))]).buffer(1.5, cap_style=2).intersection(onder), 4.4, 2.4)
    for a in (12, 37, 64, 90, 116, 143, 168): g.knop(c+63*math.cos(math.radians(a)), m-63*math.sin(math.radians(a)), 1.8, 'o1+1.2 r.4', 4, HOUT)
    # de terugliggende wand met de ramen
    X = [836, 854, 871, 889, 907, 925, 943, 962]; w = Polygon([(828, 546), (828, f(828, 4)), (849, f(849, 5)), (c, 396), (949, f(949, 5)), (970, f(970, 4)), (970, 546)]); G = [(X[i]+2.2, y0, X[i+1]-2.2, y1) for i in (2, 3, 4) for y0, y1 in ((444.4, 462.8), (467.2, 502))]
    vakwand(g, X, [420, 442, 465, 504, 546], -26, 6, 4.4, gaten=G, wand=w, kruis={(0, 2): '-', (1, 2): '-', (5, 2): '-', (6, 2): '-', (1, 1): '-', (5, 1): '-'}); [spitsraam(g, v, -26.6, 1, ny=1 if v[3] < 465 else 2) for v in G]
    # de borstwering met gevlochten bogen, de balkkoppen en het gesneden veld
    a0, a1 = 848, 950; bk(g, (a0, 486.6, a1, 489.4), 10, 6); bk(g, (a0, 502, a1, 508.4), 11, -26); n = 11; w = (a1-a0)/n
    for i in range(-1, n): [bk(g, d, 9 if i % 2 else 8.2, 7) for d in delen(ring_(a0+(i+1)*w, 502.4, w, 1.7, 0, 180, 18).intersection(box(a0, 489, a1, 502.4)))]
    for x in (a0, a0+(a1-a0)/2, a1): bk(g, (x-2, 484, x+2, 503), 11, 5)
    for x in (854, 871, 889, 907, 925, 943): bk(g, (x-3, 508.6, x+3, 519), 12, -2)
    bk(g, (a0, 508.6, a1, 519), 6, 0); bk(g, (a0-1, 519, a1+1, 523), 12, 0); bk(g, (a0, 523, a1, 543), 7, 0); bk(g, (a0, 540, a1, 546), 10, 0); bk(g, box(a0+3, 526, a1-3, 539), 8.4, 6.9, HOUT, [box(a0+6, 528.4, c-2, 536.6), box(c+2, 528.4, a1-6, 536.6)])
    for x in (860, 899, 938): bk(g, Point(x, 532.6).buffer(5.6), 9.4, 6.9); g.knop(x, 532.6, 3.4, 'o1.4+2.2 r1', 9, HOUT)
    for x0, x1 in ((868, 891), (907, 930)): [g.krul((x0+x1)/2+s*5, 532.6, 3.2, 6.8, 1.6, s, 0 if s > 0 else 180, HOUT) for s in (-1, 1)]
    # de verdieping eronder, afgebroken op de rand van de tekening
    bk(g, (779, 503, 838, 509), 9, -5); bk(g, (960, 503, 1019, 509), 9, -5)
    for x0, x1 in ((787.4, 832), (966, 1010.6)): x = [x0+.6, (x0+x1)/2, x1]; G = [(x[i]+2.3, 513, x[i+1]-2.3, 541) for i in (0, 1)]; vakwand(g, x, [511, 543], 0, 6, 4.6, gaten=G); [venster_h(g, v, 1, 2, -.8, 5, 2, 1) for v in G]; [paal(g, (q, 517), (q, 520), 6, 1.6, -.1, .4) for q in x]
    bk(g, (785, 544.6, 1013, 552), 6, -5); planken_h(g, (789, 552, 1009, 566), 4.8, 0, 552, 5, .8, 1); [bk(g, (x-2.4, 552, x+2.4, 568), 1, -5) for x in (790, 832, 899, 966, 1008)]
    lijf(g, 786, 1012, -D, [511, 543, 565], 'x|x|x', [(786, 567), (786, f(786, 5)), (808, f(808, 5)), (c, f(c, 5)), (990, f(990, 5)), (1012, f(1012, 5)), (1012, 567)]); lig(g, 787, 1011, -1, D, 544, 550); lig(g, 788, 1010, -3, D+4, 562, 566)
    for x in (841, 951.6): spits_h(g, x, 6, 4, [(.4, 362), (3.6, 377), (7, 387), (14.5, 394.6)], 4.6, 4, LEI, 'recht', .5); lig(g, x-13, x+13, 19, -7, 394.4, 396.6); lig(g, x-6, x+6, 12, 0, 396.6, 404); pionnen(g, B_172, 'pionnetje', (834, 345, 848, 366), 840.4, [(x, 6, 0)], 1., 3, .4)
    hals(g, c, -28, [(7, 317), (5, 312), (3, 306), (3.6, 300), (2, 294)], LOOD); pionnen(g, B_172, 'pion4', (876, 166, 920, 294), 897.4, [(c, -28, 0)], 1.4, 3)


def fig_1(g): houtvesterswoning(g)


def fig_2(g): villa(g)


@blad(B_172, 'Buitenhuizen', (-24, 10), 1585)
def _(b, H):
    g = Gevel(b, H, B_172)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5): f(g)
