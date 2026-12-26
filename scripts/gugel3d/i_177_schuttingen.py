"""Gugel, plaat IV.39: afsluithekken en schuttingen. Staande planken met zaagwerk op regels tussen palen, met plinten, deklatten en paalkoppen."""
from i_156_veranda import *

B_177 = '211L'
V_, A_ = 2., -2.                                                         # voor- en achterkant van de planken


def ruit(x, y, a, b=None): b = b or a; return Polygon([(x-a, y), (x, y-b), (x+a, y), (x, y+b)])


def planken(g, v, naden, u0=A_, u1=V_):
    """Zaag de omtrek v op de naden in losse planken."""
    x0, _, x1, _ = v.bounds; N_ = [x0-9, *[n for n in naden if x0 < n < x1], x1+9]
    for a, e in zip(N_, N_[1:]): hout_150(g, v.intersection(box(a+.14, 0, e-.14, 9e3)), u0, u1)


def regels_achter(g, x0, x1, Y):
    """De regels achter de planken, waar ze op gespijkerd zijn."""
    for y0, y1 in Y: hout_150(g, box(x0, y0, x1, y1), A_-10, A_-.05)


def plint(g, x0, x1, y, naad, y1, uit=6.):
    """De plint onder de planken: een deklijst met liggende planken, aan beide kanten."""
    stang(g, x0, x1, [(-uit-2, y), (uit+2, y), (uit+2, y+2.4), (uit, y+4), (-uit, y+4), (-uit-2, y+2.4)])
    for a, e in zip([y+4.05, *naad], [*naad, y1]): hout_150(g, box(x0, a+.1, x1, e-.1), -uit, uit)


def paalkop(g, c, P, b=0):
    """Een afdekking op een paal: P = [(halve breedte, y), ...] van de punt naar beneden."""
    m = max(a for a, _ in P); omring(g, c, 2*m, 0, [(max(a, .3)-m, y) for a, y in P], HOUT, diep=m-.1)


def blok_177(g, c, b, y0, y1, mat=HOUT): g.zet(mat, 2, round(g.H-y1, 2), round(g.H-y0, 2), [round(v, 2) for v in (c-b/2, -b/2, c+b/2, b/2)])


def vakje(g, c, b, vak):
    """Een lijstje om een verdiept vak op de vier kanten van een paal; vak = (halve breedte, y0, y1)."""
    a, y0, y1 = vak; om_54(g, c, 0, (0, 90, 180, 270), lambda q: raamlijst(q, (c-a, y0, c+a, y1), [(0, 1.6), (1.6, 1.6), (3, .4)], b/2))


# ---- Fig. 1: planken van een breedte, van de kroon tot de plint ----
def fig_1(g):
    x0, x1, s = 157., 446.6, 29.56; C = [167+s*i for i in range(10)]; J = [c+s/2 for c in C[:-1]]
    v = unary_union([Polygon(spie([(c, 168.6), (c-6, 174.4), (c-4.6, 180), (c-7.4, 181.4), (c-9.6, 180.2), (c-s/2, 184.4), (c-s/2, 498)], c)) for c in C]).intersection(box(x0, 0, x1, 900)).buffer(.01)
    G = [q for j in [J[0]-s, *J, J[-1]+s] for q in (Polygon([(j-10.4, 193.4), (j-7, 189), (j-2, 188), (j, 189.4), (j+2, 188), (j+7, 189), (j+10.4, 193.4), (j, 201)]), ruit(j, 216.6, 3.6), box(j-1.2, 270, j+1.2, 410), ruit(j, 270, 5), ruit(j, 410, 5), ruit(j, 467, 4.6))]+[vierpas_v(c, 206.6, 8.6) for c in C]
    planken(g, v.difference(unary_union(G)), J)
    for y in (228., 432.):
        stang(g, x0, x1, [(V_+.05, y-2), (9, y-2), (9, y+1), (7, y+3), (V_+.05, y+3)]); lijf = unary_union([box(x0, y+3.05, x1, y+9.6)]+[Polygon(spie([(c-10.6, y+9), (c-10, y+11), (c-8, y+12.6), (c-8, y+15), (c-4, y+16), (c, y+22)], c)) for c in C]).intersection(box(x0, 0, x1, 900)); hout_150(g, lijf, V_+.05, 6)
    regels_achter(g, x0, x1, [(226, 242), (430, 446)]); plint(g, 159, 439.6, 496, [532.6], 566)
    c = 464.4; paalkop(g, c, [(0, 123.6), (30, 127), (30.4, 128.4), (30.4, 132), (28, 134), (23, 138), (20, 141), (18, 142.6)]); blok_177(g, c, 34, 142.6, 181); vakje(g, c, 34, (12, 147, 178)); blokring(g, c, 34, [(.4, 180), (2, 181.4), (2, 185), (.4, 186.4)])
    kantstijl(g, c, 34, [(181, 0), (212, 0), (216, 5), (438, 5), (442, 0), (460, 0)]); blokring(g, c, 34, [(.3, 459), (3, 467), (3, 499.6)]); blok_177(g, c, 48.6, 499.6, 566)


# ---- Fig. 2: planken van verschillende breedte ----
def fig_2(g):
    x0, x1, s, t = 653.8, 941., 35.8, 54.6; C = [672+s*i for i in range(8)]; J = [c+s/2 for c in C[:-1]]; K = [708+t*i for i in range(5)]; M = [k-t/2 for k in [*K, K[-1]+t]]
    v = unary_union([Polygon(spie([(c, 147), (c-6, 153), (c-4.8, 159.4), (c-8, 161), (c-11, 159.6), (c-s/2, 164.6), (c-s/2, 259)], c)) for c in [C[0]-s, *C, C[-1]+s]]).buffer(.01).intersection(box(x0, 0, x1, 258)); q = [C[0]-s/2, *J, C[-1]+s/2]
    G = [Polygon([(j-13, 176.4), (j-9, 171.4), (j-3, 170), (j, 172), (j+3, 170), (j+9, 171.4), (j+13, 176.4), (j, 184.6)]) for j in q]+[ruit(j, 238, 5) for j in q]+[vierpas_v(c, 212, 11.4) for c in C]; planken(g, v.difference(unary_union(G)), J)
    G = [z for k in [*K, K[0]-t] for z in (Polygon(spie([(k, 289), (k-5.6, 305), (k-3, 311), (k-1, 330)], k)).union(unary_union([rondje(k+a, 316, 4.8) for a in (-6.4, 6.4)]+[rondje(k, 325.4, 5), box(k-1.3, 320, k+1.3, 426), rondje(k, 396, 3.6), rondje(k-5.4, 415, 4.8), rondje(k+5.4, 415, 4.8), rondje(k, 424, 5), box(k-3, 410, k+3, 424)])), vierpas_v(k, 477, 10.6))]+[ruit(m, 489, 4.6) for m in M]
    planken(g, box(x0, 258.2, x1, 498).difference(unary_union(G)), K); X = box(x0+3, 0, x1, 900)
    stang(g, x0+3, x1, [(V_+.05, 250), (10, 250), (10, 253), (7.6, 255), (7.6, 257), (V_+.05, 257)]); hout_150(g, unary_union([box(x0, 257.05, x1, 272)]+[Polygon(spie([(m-17, 271), (m-15, 276), (m-12, 277.6), (m-11.6, 282), (m-8, 285), (m-5.4, 291), (m, 298)], m)) for m in M]).intersection(X).difference(unary_union([rondje(m, 273.4, 2.2) for m in M])), V_+.05, 6)
    stang(g, x0+3, x1, [(V_+.05, 436.6), (8, 436.6), (8, 438.6), (6, 440), (V_+.05, 440)]); hout_150(g, unary_union([box(x0, 440.05, x1, 447.4)]+[Polygon(spie([(m-15.4, 447), (m-14, 450), (m-9, 451.4), (m-10, 456), (m-8.4, 460), (m-4, 461.4), (m, 465.6)], m)) for m in M]).intersection(X).difference(unary_union([rondje(m, 447, 2) for m in M])), V_+.05, 6)
    regels_achter(g, x0, x1, [(252, 272), (436, 452)]); plint(g, 661.6, 943, 496, [533], 566); c = 638.5
    paalkop(g, c, [(0, 123.6), (29, 127), (29.6, 128.4), (29.6, 132), (27, 134), (21, 138), (17.6, 141), (15.6, 142.6)]); blok_177(g, c, 29, 142.6, 181); vakje(g, c, 29, (10.4, 146, 176)); blokring(g, c, 29, [(.4, 177.6), (1.8, 179), (1.8, 182), (.4, 183.4)])
    kantstijl(g, c, 29, [(181, 0), (214, 0), (217, 3), (434, 3), (437, 0), (462, 0)]); blokring(g, c, 29, [(.4, 459), (4.6, 461), (4.6, 464), (3, 465.6), (3, 498.8)]); vakje(g, c, 35, (14.4, 471, 493)); blok_177(g, c, 45, 498.8, 566); vakje(g, c, 45, (13, 507, 559))


# ---- Fig. 3: verspringende naden en een kroon van zaagwerk ----
def kroon_3(c, h):
    """Een groot of klein kroontje, staand op y 642."""
    if h: return Polygon(spie([(c, 608), (c-5, 618), (c-12, 619.4), (c-9.6, 625), (c-12.8, 629.4), (c-12.4, 632.4), (c-7.6, 633), (c-6.4, 636.6), (c-8.6, 640), (c-8.6, 642.4)], c))
    return Polygon(spie([(c, 626), (c-3, 631), (c-6.6, 633), (c-6.6, 636.6), (c-3, 638.6), (c-3, 642.4)], c))


def fig_3(g):
    x0, x1, s, c = 172., 475., 30.2, 249.; X = box(x0, 0, x1, 1100); H1 = [202+s*k for k in range(10)]; F = [202, 292.6, 353, 413.4, 473.8]
    G = [q for f in F for q in (unary_union([ruit(f, 756, 5), *(ruit(f+a, 756+b, 5.8) for a, b in ((-6.4, 0), (6.4, 0), (0, -6.4), (0, 6.4)))]), ruit(f, 726, 4), ruit(f, 786.4, 4))]+[ruit(f, 757, 4.4) for f in (171.8, 322.8, 383.2, 443.6)]; planken(g, box(x0, 660, x1, 860).difference(unary_union(G)), H1)
    L = [187.6+29.9*k for k in range(10)]; P = L[1::2]; pijl = lambda x: unary_union([ruit(x, 917.6, 4.4), box(x-1.4, 917, x+1.4, 934), Polygon(spie([(x, 931), (x-3, 933.4), (x-7.4, 933), (x-7, 937.6), (x-3, 939), (x, 944)], x))]); planken(g, box(x0, 860.2, x1, 981).difference(unary_union([pijl(p) for p in P]+[rondje(p, 928, 3.2) for p in L[::2]])), L)
    hout_150(g, box(x0, 642, x1, 662).difference(box(221, 0, 276, 999)), A_-6, V_+8); stang(g, 276.05, x1, [(V_+8.05, 649.6), (V_+9.6, 651), (V_+9.6, 653.4), (V_+8.05, 654.6)]); stang(g, x0, 220.95, [(V_+8.05, 649.6), (V_+9.6, 651), (V_+9.6, 653.4), (V_+8.05, 654.6)])
    z = [(276, 687.4), (293, 687.4)]+[(304.6+19.6*k+d, y) for k in range(9) for d, y in ((0, 678), (9.8, 688))]; rechts = Polygon([(276, 664.6), *z, (x1+30, 664.6)]).buffer(0).intersection(X); links = Polygon([(x0, 664.6), (221, 664.6), (221, 687.4), (201, 687.4), (192, 678), (182.6, 688), (173, 678), (x0, 679)])
    for v in (rechts, links): hout_150(g, v, V_+.05, V_+4)
    for a, e in ((x0, 220.95), (276.05, x1)): stang(g, a, e, [(A_-6, 662.05), (V_+6.6, 662.05), (V_+6.6, 664.55), (A_-6, 664.55)])
    kam = unary_union([kroon_3(a, 1) for a in (195, 304, 342.6, 381.4, 420, 458.6)]+[kroon_3(a, 0) for a in (173.6, 323.4, 362, 400.6, 439.4)]+[box(x0, 639.6, 221, 642), box(276, 639.6, x1, 642)]).intersection(X).difference(unary_union([rondje(a, 626, 1.7) for a in (195, 304, 342.6, 381.4, 420, 458.6)])); hout_150(g, kam.intersection(box(0, 0, 999, 641.95)), 0, 5)
    hout_150(g, Polygon(spie([(c, 592.6), (c-4.4, 602), (c-11, 602.6), (c-9.6, 607), (c-6.6, 609.6), (c-14.4, 611), (c-13.4, 616.6), (c-10, 619), (c-16.6, 626), (c-18, 631), (c-23, 634), (c-22, 638.6), (c-28, 641.9)], c)).difference(ruit(c, 615, 3.4)), 6, 12)
    a = 27.; v = Polygon(spie([(c-a, 642), (c-a, 688), (c-13, 698), (c-10.6, 702), (c-13, 706), (c-11, 709), (c-11, 838), (c-13, 846), (c-13, 890.6), (c-7.6, 892), (c-6.6, 898), (c-3, 900.6), (c, 908)], c)); hout_150(g, v.difference(vierpas_v(c, 873, 7)), V_+4.05, V_+11); hout_150(g, box(c-11, 688, c+11, 890), V_+.05, V_+4)
    hout_150(g, rondje(c, 667, 15.4, 12).difference(rondje(c, 667, 12.4, 12)), V_+11.05, V_+13); hout_150(g, rondje(c, 667, 12.3, 12).difference(vierpas_v(c, 667, 10)), V_+11.05, V_+12.2); hout_150(g, vierpas_v(c, 667, 9.6), V_+11.05, V_+11.4, NOTEN)
    hout_150(g, box(c-a, 642, c+a, 688), A_-6, V_+4); kantstijl(g, c, 26, [(642, 0), (700, 0), (704, 3), (960, 3), (964, 0), (1042, 0)], u=A_-20)
    for a, e in ((x0, c-13.2), (c+13.2, x1)): stang(g, a, e, [(V_+.05, 857), (7.6, 857), (7.6, 860), (6, 862.4), (V_+.05, 862.4)])
    T = [188.+29.75*k for k in range(10)]; schort = unary_union([Polygon(spie([(t-14.9, 862.5), (t-14.9, 872.6), (t-10, 878.6), (t-7.6, 878), (t-6.4, 883.6), (t, 889.6)], t)) for t in T]).buffer(.01).difference(unary_union([ruit(t, 873.4, 4.8) for t in T])); X_ = box(x0, 862.5, c-13.2, 900).union(box(c+13.2, 862.5, x1, 900)); planken(g, schort.intersection(X_), [t+14.9 for t in T], V_+.05, 5)
    regels_achter(g, x0, x1, [(664, 682), (854, 872)]); plint(g, x0, 477, 979, [1011.6], 1042)


# ---- Fig. 4: planken met halfronde koppen en deklatten ----
def fig_4(g):
    s, c = 38.7, 814.4; C = [627+s*i for i in range(5)]+[848.7+s*i for i in range(3)]; b = s/2; J = [C[0]-b]+[x+b for x in C[:4]]+[x+b for x in C[5:]]
    for x in C:
        v = rondje(x, 676.6, 27.6, 24).intersection(box(x-b+.12, 0, x+b-.12, 676.6)).union(box(x-b+.12, 676.5, x+b-.12, 948)); hout_150(g, v.difference(unary_union([vierpas_v(x, 673, 10.6), vierpas_v(x, 932, 11.6)])), A_, V_)
        hout_150(g, rondje(x, 673, 16, 12).difference(rondje(x, 673, 13.4, 12)), V_+.05, V_+2.4); hout_150(g, rondje(x, 673, 13.3, 12).difference(vierpas_v(x, 673, 10.4)), V_+.05, V_+1); [hout_150(g, rondje(x+p, 673+q, 1.9, 5), V_+1.05, V_+2) for p in (-7.4, 7.4) for q in (-7.4, 7.4)]
        for y0, y1, u in ((904.6, 907, 1.6), (907.1, 914, 3), (914.1, 917.4, 2)): hout_150(g, box(x-14.7, y0, x+14.7, y1), V_+.05, V_+u)
        raamlijst(g, (x-14.7, 918.4, x+14.7, 946), [(0, 2.4), (1.8, 2.4), (2.6, .4)], V_); [hout_150(g, Polygon([(x+p*11.4, 932+q*11), (x+p*4.6, 932+q*11), (x+p*11.4, 932+q*4.6)]), V_+.05, V_+1.2) for p in (-1, 1) for q in (-1, 1)]
    for j in J: hout_150(g, rondje(j, 665, 4.4, 8).union(box(j-4.4, 665, j+4.4, 946)), V_+.05, V_+4)
    for a, e in ((603, 800.6), (828.2, 950)):
        hout_150(g, box(a if a > 700 else a+3, 700, e, 712), A_-9, A_-.05); hout_150(g, box(a if a > 700 else a+3, 924, e, 940), A_-9, A_-.05); stang(g, a, e, [(-7, 946.05), (5, 946.05), (7, 948.6), (7, 952), (9, 955), (9, 959.6), (-7, 959.6)])
    for a, e in ((603, 782), (846.8, 950)): stang(g, a, e, [(-8, 959.7), (8, 959.7), (8, 966), (6, 969.4), (-6, 969.4), (-8, 966)]); hout_150(g, box(a, 969.5, e, 1029.6), -5, 5); stang(g, a, e, [(-6, 1029.7), (6, 1029.7), (8, 1032), (8, 1042), (-8, 1042), (-8, 1032)])
    kantstijl(g, c, 27.4, [(640, 0), (672, 0), (676, 6), (930, 6), (934, 0), (959.6, 0)]); blokring(g, c, 27.4, [(.3, 934), (2, 936), (2, 939), (.6, 941), (.6, 946), (3, 950), (3, 955), (5, 959.6)]); blok_177(g, c, 64, 959.7, 1042); vakje(g, c, 64, (11, 966, 1032)); om_54(g, c, 0, (0, 90, 180, 270), lambda q: loof.bloem(q, c, 943.6, 2.8, 6, 14.3, HOUT, 1))
    kop = Polygon(spie([(c, 602.4), (c-24, 618), (c-23, 624), (c-19, 625.6), (c-17.6, 631), (c-13.8, 634), (c-17.4, 637), (c-16, 641.6), (c-13.6, 644)], c)); hout_150(g, kop.difference(ster_177(c, 634, 7.4)), -12, 12); hout_150(g, rondje(c, 634, 10.4, 10).difference(rondje(c, 634, 8.2, 10)), 12.05, 14)
    for t in (1, -1): hout_150(g, Polygon([(c, 593), (c+t*30.6, 613), (c+t*30.6, 621), (c, 602)]), -19, 19, heel=1)


def ster_177(x, y, r): return Polygon([(x+(r if i % 2 == 0 else r*.45)*math.sin(i*math.pi/6), y-(r if i % 2 == 0 else r*.45)*math.cos(i*math.pi/6)) for i in range(12)])


# ---- Fig. 5 en 6: planken met zware deklatten; getekend op de maat van fig. 6 ----
C6, S6 = 501.5, 101.
def paal_6(g, onder):
    c = C6; paalkop(g, c, [(0, 1194.6), (42, 1200), (43.4, 1201.6), (43.4, 1206), (40, 1208), (37, 1210), (36, 1213.6), (33, 1216), (33, 1220), (30, 1222)]); blok_177(g, c, 60, 1222, 1284)

    def punten(q):
        for x in (-10.6, 10.6):
            for y in (1240, 1261):
                P = [(c+x-10, y, 30), (c+x, y-10, 30), (c+x+10, y, 30), (c+x, y+10, 30)]
                for a, b in zip(P, P[1:]+P[:1]): facet(q, [a, b, (c+x, y, 36)], .5, HOUT)
    om_54(g, c, 0, (0, 90, 180, 270), punten); blokring(g, c, 60, [(.3, 1279), (2.6, 1281), (2.6, 1284), (.6, 1286), (.6, 1290)]); kantstijl(g, c, 60, [(1284, 0), (1318, 0), (1326, 7), (onder-24, 7), (onder-16, 0), (onder, 0)])


def vak_6(g, x1, onder, n, breuk=0):
    """De planken rechts van de paal, tot x1 en tot `onder`; met breuk=1 is het onderste stuk niet getekend."""
    x0 = 532.; C = [579.5+S6*i for i in range(n)]; J = [c+S6/2 for c in C]; X = box(x0, 0, x1, 9e3); kruis = lambda c: unary_union([box(c-20, 1397.4, c+20, 1400.6), box(c-1.6, 1379, c+1.6, 1419), *[rondje(c+a, 1399+b, 5.4, 8) for a, b in ((-20, 0), (20, 0), (0, -20), (0, 20))]])
    v = box(x0, 1300, x1, onder) if breuk else unary_union([box(x0, 1300, x1, onder-22)]+[Polygon([(c-25, onder-22.1), (c+25, onder-22.1), (c, onder)]) for c in [*C, C[-1]+S6]]+[box(j-26, onder-22.1, j+26, onder-18) for j in J]).intersection(X); G = [kruis(c) for c in C]+([] if breuk else [rondje(j, onder-24, 9, 8) for j in J]); planken(g, v.difference(unary_union(G)), J, -4, 4)
    for j in J:
        if j-7 < x1: hout_150(g, (box(j-9, 1340.1, j+9, 1449) if breuk else box(j-9, 1340.1, j+9, onder-34)).intersection(X), 4.05, 13)
    stang(g, x0, x1, [(-9, 1284), (18, 1284), (18, 1290), (15, 1292), (15, 1298), (12, 1300), (12, 1305.6), (-9, 1305.6)]); hout_150(g, unary_union([box(x0, 1305.7, x1, 1340)]+[Polygon(spie([(c-17, 1339.9), (c-12, 1346), (c-7, 1348), (c-5, 1353), (c, 1358)], c)) for c in C]).intersection(X).difference(unary_union([rondje(c, 1337.6, 4) for c in C])), 4.05, 10)
    hout_150(g, box(x0, 1305.7, x1, 1345), -18, -4.05)
    if not breuk: hout_150(g, box(x0, onder-110, x1, onder-70), -18, -4.05)


def fig_6(g): paal_6(g, 1468); vak_6(g, 643, 1466, 1, 1)


def fig_5(g):
    f = 37/S6; y = 1306+(1468-1211)/f; zet_neer(g, g.H, [neer(g.H, g.H, C6, 173.5, 0, 1306, 1211, f)], lambda q: (paal_6(q, y), vak_6(q, C6+(424-173.5)/f, y-6, 7)))


# ---- Fig. 7: planken met een sponning en smalle deklatten ----
def fig_7(g):
    s, c = 35.7, 743.6; b = s/2; C = [709.8, *[776.4+s*i for i in range(5)]]; X = box(680, 0, 948.6, 1500).difference(box(c-13.1, 0, c+13.1, 1500)); alle = [*C, 674.1, 776.4+5*s]
    for x in alle:
        k = box(x-b+.12, 0, x+b-.12, 1500).intersection(X); g4 = [rondje(x+p*9.4, 1177+q*9.6, 1.9, 5) for p in (-1, 1) for q in (-1, 1)]; hout_150(g, box(x-b, 1158, x+b, 1196).intersection(k).difference(unary_union([vierpas_v(x, 1177, 10.4), *g4])), A_, V_)
        gleuf = unary_union([Polygon([(x-3, 1214), (x, 1209), (x+3, 1214), (x+3, 1424), (x, 1429), (x-3, 1424)])]).difference(unary_union([ruit(x+t*4.4, y, 4.2, 6) for t in (-1, 1) for y in (1281, 1355)])); hout_150(g, box(x-b, 1196.1, x+b, 1446).intersection(k).difference(unary_union([gleuf, rondje(x-8, 1204.6, 2.8), rondje(x+8, 1204.6, 2.8)])), .3, V_); hout_150(g, box(x-b, 1196.1, x+b, 1446).intersection(k), A_, .25, NOTEN)
        m = box(x-14.4, 1192.6, x+14.4, 1198).intersection(X); [stang(g, q.bounds[0], q.bounds[2], [(V_+.05, 1192.6), (6, 1192.6), (6, 1195), (4, 1198), (V_+.05, 1198)]) for q in delen(m)]
        v = (max(x-14.4, 680), 1162.6, min(x+14.4, 948.6), 1191.6)
        if v[2]-v[0] > 28: raamlijst(g, v, [(0, 1.8), (1.4, 1.8), (2.2, .4)], V_)
    for j in [x+b for x in alle if abs(x+b-c) > 18 and x+b < 948]: hout_150(g, Polygon([(j-2.6, 1160.6), (j+2.6, 1160.6), (j+2.6, 1441), (j, 1447), (j-2.6, 1441)]).intersection(X), V_+.05, 7)
    for a, e in ((680, c-13.6), (c+13.6, 948.6)):
        stang(g, a, e, [(-6, 1146.6), (11, 1146.6), (11, 1149.6), (8.6, 1151), (8.6, 1160.5), (-6, 1160.5)]); hout_150(g, box(a, 1196, e, 1212), A_-9, A_-.05); hout_150(g, box(a, 1408, e, 1424), A_-9, A_-.05)
    for a, e in ((680, c-20.6), (c+20.6, 949)): stang(g, a, e, [(-7, 1441), (V_+1, 1441), (9, 1447), (-7, 1447)]); hout_150(g, box(a, 1447.1, e, 1468), -7, 9)
    paalkop(g, c, [(0, 1095), (22, 1098.6), (23.4, 1100), (23.4, 1103.6), (21, 1105.6), (18.6, 1108.6), (16, 1110.6)]); blok_177(g, c, 29, 1110.6, 1150); om_54(g, c, 0, (0, 90, 180, 270), lambda q: q.knop(c, 1133, 11, [(0, 0), (0, 2), (2, 3), (4, 2), (5.4, 1.6), (7, 3.4), (9.4, 4.6), (11, 5)], 14.5, HOUT, .5))
    for t in (90, 270): om_54(g, c, 0, (t,), lambda q: q.knop(c, 1133, 4.4, [(0, 0), (.4, 3), (2, 4.6), (.6, 6), (0, 7), (2, 9), (3.4, 12), (4.4, 13)], 19.6, HOUT, .4))
    blokring(g, c, 26, [(1.5, 1150), (3, 1151), (3, 1153), (.4, 1155)]); kantstijl(g, c, 26, [(1150, 0), (1208, 0), (1212, 4), (1420, 4), (1424, 0), (1448, 0)]); blokring(g, c, 26, [(.4, 1424), (3.4, 1430), (3.4, 1441), (5, 1444), (5, 1447)]); blok_177(g, c, 41, 1447, 1468)


@blad(B_177, 'Schuttingen', (-28, 8), 1580)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7): f(g)
