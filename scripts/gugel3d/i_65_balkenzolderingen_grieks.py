"""Gugel, plaat II.10: balkenzolderingen in Griekse geest. Twee beschilderde houten zolderingen, twee van stuc en een houten met bandwerk.

De hoogte van balken en lijsten in het onderaanzicht volgt uit de doorsneden 1b, 2b en 5c. Het schilderwerk ligt als dunne laag op het hout of het stuc.
"""
import functools
from shapely.affinity import rotate, scale, translate
from i_64_balken_en_vakzolderingen import *

B_65 = '099L'


# ---- Hulpen ----
def motief_65(naam, cel, stap=(0, 0), n=1, klein=.4, niveau=.5, dik=0., sluit=.08):
    """Een herhaald motief uit de plaat: het gemiddelde van alle n herhalingen, telkens `stap` verder."""
    return unary_union(lijnwerk(B_65, naam, cel, niveau, klein, dik, .05, sluit, cellen=[(round(stap[0]*k, 2), round(stap[1]*k, 2)) for k in range(n)]))


def rij_65(D, stap, ks, vak=None):
    """Het motief op alle plaatsen `ks`, aaneengesloten en afgesneden op het vak."""
    v = unary_union([translate(D, stap[0]*k, stap[1]*k).buffer(.03) for k in ks]).buffer(-.02); return v if vak is None else v.intersection(vak if hasattr(vak, 'area') else box(*vak))


def net_65(e):
    """De omtrek van een stukje op honderdsten, zonder dubbele punten; te smalle stukjes vallen weg."""
    p = [(round(x, 2), round(y, 2)) for x, y in e.exterior.coords[:-1]]; p = [c for i, c in enumerate(p) if c != p[i-1]]; v = Polygon(p) if len(p) > 2 else None
    return p if v is not None and v.is_valid and v.area > .02 and v.buffer(-.02).area > 0 else None


def verf_65(g, v, uit, mat, helling=0., bij=0., as_=1, dik=.5):
    """Schilderwerk op het vlak `uit`. Loopt het vlak schuin, dan is `helling` de uitsprong per mm vanaf de plek `bij`: naar beneden (as_ 1) of naar rechts (as_ 0)."""
    a = -uit-.35-helling*(g.H-bij) if as_ else -uit-.35+helling*bij; s = [round(helling if as_ else -helling, 5)]*2+[as_] if helling else []
    for d in delen(v.simplify(.08)):
        if d.area > .4: glad(g, lambda: [g.zet(mat, 0, round(a, 3), round(a+dik, 3), [round(w, 2) for x, y in e for w in (x, g.H-y)], *s) for e in map(net_65, stukken_(d)) if e])


def terug_65(d):
    """Zet een hele figuur d mm naar achteren, zodat het laagste punt van de zoldering in het vlak van de plaat ligt."""
    def om(doe):
        @functools.wraps(doe)
        def nieuw(g):
            i = len(g.b.d); doe(g); e = g.b.d[i:]; del g.b.d[i:]
            for u in e:
                if isinstance(u, dict) and 'm' in u: g.b.d.append({**u, 'm': [*u['m'][:7], round(u['m'][7]+d, 3), *u['m'][8:]]})
                else: g.b.d.append({**(u if isinstance(u, dict) else {'g': [u]}), 'm': [1, 0, 0, 0, 0, 1, 0, d, 0, 0, 1, 0]})
        return nieuw
    return om


def strepen_65(g, X, y0, y1, uit, mat, b=1.2):
    for x in X: g.vlak((x-b/2, y0, x+b/2, y1), uit+.35, -uit+.15, mat, klein=.2)


def ring_65(x, y, r0, r1): return Point(x, y).buffer(r1, quad_segs=24).difference(Point(x, y).buffer(r0, quad_segs=24))


def planken_65(g, x0, x1, y0, y1, diep, n):
    """Planken evenwijdig aan de doorsnede, n achter elkaar."""
    h = diep/n; [g.zet(HOUT, 0, round(i*h+(.4 if i else 0), 2), round((i+1)*h, 2), [x0, g.H-y0, x1, g.H-y0, x1, g.H-y1, x0, g.H-y1]) for i in range(n)]


# ---- 1: beschilderde houten zoldering ----
LAT_1 = [(-54.4, 14), (-54, 15), (-53, 20), (-51.8, 26), (-51.6, 38), (-46.7, 38)]


@terug_65(79.5)
def fig_1a(g):
    y0, y1, B = 250, 618, (275.4, 437, 597)
    for a, b in zip((y0, *B), (*B, y1)): g.vlak((61, a+.3, 627, b-.3), 0, 14, HOUT)                      # de planken lopen boven de balken door
    M = motief_65('meander', (84.4, 286.6, 104, 427.4), klein=.8); V = motief_65('vlecht', (123, 252, 190.4, 291.1), (.2, 39.1), 9, .8); K = motief_65('kraal', (103.6, 288, 110.4, 321.5), (.1, 33.5), 4, .8)
    N_ = motief_65('naad', (209.6, 266, 232.3, 285.4), (22.7, 0), 12, .8); Z = [motief_65(f'naad{i}', v, (0, 161.2), 3, .8) for i, v in enumerate(((66, 266, 104.6, 285.4), (584, 264.6, 626, 284)))]
    for c in (156.4, 534.2):
        balk_63(g, (c, y0), (c, y1), [(-46.6, 74.5), (-38.5, 74.5), (-37, 79.5), (37, 79.5), (38.5, 74.5), (46.6, 74.5)], zak=0)
        for s in (-1, 1):
            balk_63(g, (c, y0), (c, y1), LAT_1 if s < 0 else [(-d, u) for d, u in LAT_1[::-1]], zak=0); verf_65(g, translate(rij_65(K, (0, 33.5), range(-2, 11), (103.6, y0+.2, 110.4, y1-.2)), c+s*49.2-107), 38, BL)
            strepen_65(g, (c+s*43,), y0+.2, y1-.2, 74.5, RO); strepen_65(g, (c+s*34.4,), y0+.2, y1-.2, 79.5, RO)
            for a, b in ((74.8, 1.4), (79.8, 3), (85.4, 3)): strepen_65(g, (c+s*a,), y0+.2, y1-.2, 0, BL, b)
            for k in (-1, 0, 1, 2): verf_65(g, translate(M, (c-156.4)+(125.4 if s > 0 else 0), 161*k).intersection(box(0, y0+.2, 900, y1-.2)), 0, BL)
        verf_65(g, translate(rij_65(V, (0, 39.1), range(-1, 10), (123, y0+.2, 190.4, y1-.2)), c-156.6), 79.5, RO)
    for i, y in enumerate((275.4, 436.8, 596.8)):                                                    # de naden: een lat met parels over de plankvoeg
        for a, b in ((61, 101.9), (210.9, 479.7), (588.7, 627)): g.vlak((a, y-9.6, b, y+9.6), 1.8, 0, HOUT)
        verf_65(g, translate(rij_65(N_, (22.7, 0), range(12), (211.2, 260, 479.4, 290)), 0, y-275.4), 1.8, BL); [verf_65(g, translate(z, 0, y-275.4+(1.2 if j else 0)).intersection(box(61.2, 0, 101.7, 900) if not j else box(588.9, 0, 626.8, 900)), 1.8, BL) for j, z in enumerate(Z)]


def fig_1b(g):
    X0, X1, D = 61, 627, 132; planken_65(g, X0, X1, 101, 118.8, D, 4)
    L = [(-43, 161.2), (-52.6, 161.2), (-52.6, 176), (-51.4, 181), (-48.6, 186), (-46.8, 191), (-46.4, 194), *[(-45-4.6*math.sin(math.radians(a)), 198.6-4.6*math.cos(math.radians(a))) for a in range(20, 161, 20)], (-43, 203.4)]
    for c in (154, 534):
        kops_63(g, [(c-43, 119), (c+43, 119), (c+42.6, 229.6), (c+46.6, 230), (c+46.6, 235), (c+37, 235.4), (c+35, 240.4), (c-35, 240.4), (c-37, 235.4), (c-46.6, 235), (c-46.6, 230), (c-42.6, 229.6)], D)
        for s in (-1, 1): kops_63(g, [(c+s*-x, y) for x, y in L], D)
    for a, b in ((X0, 110.8), (197.2, 490.8), (577.2, X1)): planken_65(g, a, b, 147, 161, D, 4); g.vlak((a+(0 if a == X0 else 9.8), 161, b-(0 if b == X1 else 9.8), 163), -26, 44, HOUT)
    U = -62; loop_64(g, X0, X1, [(161.2, 9.6), (176, 9.6), (194, 3.6), (194.1, 5), (196, 6.4), (201.4, 6.4), (203.4, 5), (203.5, 0), (229, 0)], U, D)
    F = rij_65(motief_65('lijst1', (210, 175.4, 243.75, 203.8), (33.75, 0), 8, .8, .42), (33.75, 0), range(-5, 13)); koord = rij_65(motief_65('koord1', (349, 194.6, 371.9, 203), klein=.8), (22.9, 0), range(-13, 13)); vrij = unary_union([box(X0+.2, 0, 101.2, 900), box(206.8, 0, 481.2, 900), box(586.8, 0, X1-.2, 900)])
    verf_65(g, F.intersection(vrij).intersection(box(0, 176.2, 900, 193.6)), U+9.6, RO, -6/18, 176); verf_65(g, koord.intersection(vrij).intersection(box(0, 196.1, 900, 201.3)), U+6.4, BL)


# ---- 2: stuczoldering met sterren ----
KROON_2 = [(319, 109), (407, 109), (408, 92), (409, 73), (409.2, 54), (415, 54), (415.2, 46.6), (421, 39.4), (421.2, 37), (425, 37), (425.2, 35.4), (429.4, 35.4)]
HOL_2 = [(0, 11), (1.6, 8), (3, 5), (5.4, 4), (6.4, 3), (6.6, 1.4), (10.2, 1.4), (10.4, .2)]


@terug_65(109)
def fig_2a(g):
    X0, X1, Y1 = 642, 1040, 700; g.vlak((X0, 319, X1, Y1), -1.6, 14, WIT); balk_63(g, (X0, 0), (X1, 0), KROON_2, zak=0, mat=WIT); verf_65(g, box(X0+.2, 415.5, X1-.2, 420.8), 46.6, BL, -7.2/5.8, 415.2)
    g.vlak(Point(841, 361).buffer(43, quad_segs=16), 124, -108.6, N); C = (709, 840.6, 972.4); h = 21.5
    for c in C:
        balk_63(g, (c, 429.5), (c, Y1), spiegel_63([(-h, 33), (-18, 33), (-17, 34.6), (-16, 33), (-6.6, 33), (-5.8, 34.8), (-5, 33), (0, 33)]), zak=0, mat=WIT); g.vlak((c-4.8, 429.8, c+4.8, Y1-.2), 33.4, -33, BL)
        for i in range(20): g.knop(c, 434.2+13.36*i, 3, 'k1.4+1.4 k1.6+.6', 33.4, GE, -33)
    K = [(X0, C[0]-h), (C[0]+h, C[1]-h), (C[1]+h, C[2]-h), (C[2]+h, X1)]
    for i, (a, b) in enumerate(K):                                                                   # de lijst om elk vak
        weg = [(b, Y1), (b, 429.4), (a, 429.4), (a, Y1)]; g.lijst(weg[:3] if i == 0 else weg[1:] if i == 3 else weg, HOL_2, 0, 0, WIT, 1)
    for x in (645, 774.6, 906.5, 1038.5):
        for j in range(4):
            y = 471+65.2*j; f = lambda r: box(x-r, y-r, x+r, y+r).intersection(box(X0, 0, X1, Y1)); vak = box(x-32.3, y-32 if j else y-31, x+32.3, min(y+32, Y1)).intersection(box(X0, 0, X1, Y1)); g.vlak(vak.difference(f(23)), 0, 1, WIT); g.vlak(f(28).difference(f(26.6)), 1, .5, BL, klein=.2)
            g.vlak(f(23), -1, 1.4, BL); straal = []
            for k in range(-8, 8):                                                                   # zestien stralen: naar de hoeken, naar het midden van elke kant en ertussen
                t = [0, .5, 1, -.5][k % 4]; w = ((k+8)//4)*90; p = (23, 23*t); p = (23, 23*t if t != 1 else 23); co, si = math.cos(math.radians(w)), math.sin(math.radians(w)); q = (p[0]*co-p[1]*si, p[0]*si+p[1]*co); L = math.hypot(*q); u = (q[0]/L, q[1]/L); n = (-u[1], u[0])
                straal.append(Polygon([(x+u[0]*4+n[0]*1.7, y+u[1]*4+n[1]*1.7), (x+q[0]*1.02+n[0]*.5, y+q[1]*1.02+n[1]*.5), (x+q[0]*1.02-n[0]*.5, y+q[1]*1.02-n[1]*.5), (x+u[0]*4-n[0]*1.7, y+u[1]*4-n[1]*1.7)]))
            verf_65(g, unary_union([*straal, Point(x, y).buffer(5.6, quad_segs=6)]).intersection(f(22.8)), -1, GE, dik=.6)
            if X0+4 < x < X1-4: g.knop(x, y, 4, 'k1.6+1.8 r2.4', -.6, GE)


def fig_2b(g):
    X0, X1, D = 642, 1044, 132; planken_65(g, X0, X1, 94.4, 104.4, D, 3); g.vlak((X0, 104.6, X1, 109.8), 0, D, HOUT); C = (709.8, 842.4, 976); U = -44
    for c in C:
        kops_63(g, (c-17.6, 110, c+17.6, 157), D); v = [(-17.8, 126.4), (-29, 126.4), (-28.4, 129), (-26, 131), (-24.6, 134), (-22, 136), (-21.5, 137.6), (-21.5, 160), (-18, 160), (-17, 161.8), (-16, 160), (-5, 160), (-4.2, 162), (-3.4, 160)]
        g.vlak([*[(c+x, y) for x, y in v], *[(c-x, y) for x, y in v[::-1]], (c+17.8, 157.2), (c-17.8, 157.2)], 0, D, WIT)
    for a, b in ((X0, C[0]-17.8), (C[0]+17.8, C[1]-17.8), (C[1]+17.8, C[2]-17.8), (C[2]+17.8, X1)): planken_65(g, a, b, 117.4, 126.2, D, 4)
    P = [(126.4, 0), (126.5, 8), (131, 6), (136, 0), (158, 0), (158.1, 22), (162.6, 22), (162.8, 20), (165.6, 19), (165.8, 18), (173, 9), (173.2, 8), (180, 8), (180.2, 2), (200, 2), (200.2, 1), (218, 1), (218.2, 0), (235.4, 0)]
    balk_63(g, (X0, 0), (X1, 0), [(y, u+U) for y, u in P], zak=D, mat=WIT); F = rij_65(motief_65('lijst2', (646, 166.6, 655.2, 174.4), (9.2, -.14), 24, .6), (9.2, 0), range(-1, 44), (X0+.2, 166.2, X1-.2, 172.8)); verf_65(g, F, U+18, BL, -9/7.2, 165.8)
    # het kapiteel met het begin van de schacht
    c, d = 841, U-44; g.vlak((c-41.6, 235.6, c+41.6, 239.6), U-2, -d+42, N); g.vlak([(c-57.6, 239.8), (c+57.6, 239.8), (c+53, 243.6), (c+52, 245), (c+52, 254), (c-52, 254), (c-52, 245), (c-53, 243.6)], d+52, 52-d, N)
    g.draai(c, 312, 38, [(0, 0), (11, 0), (12, 3), (13.6, 4.2), (16, 4.4), (18.4, 4.2), (19.6, 3), (20, 2), (42, 2), (43, 4), (45, 5.4), (46, 7.4), (51, 11.6), (56, 13.4), (58, 13.6)], d)
    n = 20; g.zet(N, 2, round(g.H-318, 1), round(g.H-301, 1), [round(w, 2) for i in range(n*4) for r in ([41, 39.4, 38.2, 39.4][i % 4],) for w in (c+r*math.cos(math.tau*i/n/4), -d+r*math.sin(math.tau*i/n/4))])
    for i in range(-3, 4):                                                                           # bladeren en kelken om de hals
        t = math.radians(18*i); co, si = math.cos(t), math.sin(t); m = [co, -si, 0, c-c*co-d*si, si, co, 0, -d-c*si+d*co, 0, 0, 1, 0]; m[3] = c-(c*co-(-d)*si); m[7] = -d-(c*si+(-d)*co)
        blad_ = Polygon([(c+7.6*math.sin(math.radians(a))*(1 if 90 < a < 270 else .92), 281.6-10*math.cos(math.radians(a))) for a in range(0, 360, 20)]); kelk = Polygon([(c-1.2, 291.4), (c-1.6, 283), (c-4.4, 273), (c, 275.6), (c+4.4, 273), (c+1.6, 283), (c+1.2, 291.4)])
        zet_63(g, m, lambda h: (h.vlak(blad_ if i % 2 == 0 else kelk, d+41.2, -d-39.6, BL if i % 2 == 0 else GE, klein=1), i % 2 == 0 and h.vlak(scale(blad_, .4, .66), d+42, -d-40, N, klein=1)))


# ---- 3: beschilderde houten zoldering met vierkante vakken ----
@terug_65(63)
def fig_3(g):
    X0, X1, Y0, Y1 = 66, 626, 633, 983; kn = box(X0, Y0, X1, Y1); D = [(-180, 84), (214, 480), (609, 875)]; R = [(410, 660.6), (683, 935), (956.4, 1208)]; R_ = 'r.7-2 h1.6-3 r.6-1.4 k1.6-4 r.7-2.6'
    V = rij_65(motief_65('vlecht3', (112.8, 634, 186.4, 661.45), (.05, 27.45), 12, .8), (0, 27.45), range(-1, 14), (112.8, Y0+.2, 186.4, Y1-.2)); K = rij_65(motief_65('kraal3', (88.4, 634, 102.8, 656.8), (.05, 22.8), 15, .8), (0, 22.8), range(-1, 17), (88.4, Y0+.2, 102.8, Y1-.2)); L = motief_65('band3', (222, 664.6, 245, 679), (23, 0), 11, .8)
    for c, hart in ((148.8, 149), (544.4, 544.6)):
        balk_63(g, (c, Y0), (c, Y1), [(-44.8, 60), (-37, 60), (-35.6, 63), (35.6, 63), (37, 60), (44.8, 60)], zak=0); verf_65(g, translate(V, hart-149).intersection(box(c-35.4, 0, c+35.4, 9e3)), 63, RO)
        for s in (-1, 1): x = c+s*54.6; g.vlak((x-10, Y0, x+10, Y1), 14, 0, HOUT); g.vlak((x-7.2, Y0, x+7.2, Y1), 16, -13.8, HOUT); verf_65(g, translate(K, x-95.4+(.4 if s > 0 else 0)).intersection(box(x-7, 0, x+7, 9e3)), 16, BL)
    for (a, b) in ((X0, 84), (214, 479), (609.2, X1)):
        for y in (671.8, 945.6): g.vlak((a, y-11.2, b, y+10.8), 14, 0, HOUT); g.vlak((a, y-7.2, b, y+7.2), 16, -13.8, HOUT); verf_65(g, translate(rij_65(L, (23, 0), range(-8, 19)), 0, y-671.8).intersection(box(a+.2, y-7, b-.2, y+7)), 16, BL)
    for a, b in D:
        for p, q in R:
            v = box(a, p, b, q); g.vlak(v.intersection(kn), 0, 14, HOUT); knip_rand(g, v, R_, 14, kn, HOUT, 1)


# ---- 4: houten zoldering met bandwerk ----
RIB_4 = spiegel_63([(-13.6, 18.6), (-13, 21.6), (-11.4, 25), (-9, 26.4), (-6.6, 25.4), (-5, 23), (-4.4, 21.4), (0, 21.4)])


@terug_65(26.4)
def fig_4(g):
    S = [(642, 0), (661, 0), (663.6, .6), (666.6, 2.2), (668.4, 4.6), (667.4, 7), (665, 8.6), (663.4, 9.2)]
    for y in (734.6, 826.2, 916.8):
        balk_63(g, (676, y), (999.6, y), RIB_4, None, [(-13.6, 73), (-4.4, 80), (4.4, 80), (13.6, 73)], 26.4, 0); kops_63(g, [*[(x, y-13.6+d) for x, d in S], *[(x, y+13.6-d) for x, d in S[::-1]]], 30)
    g.vlak((637.6, 713, 641.8, 939), 0, 30, HOUT)
    for a, b in ((713, 734.4), (734.8, 826), (826.4, 916.6), (917, 939)): g.vlak((676, a, 1000, b), 0, 12, HOUT)
    for i, (naam, v) in enumerate((('band4a', (676.4, 748.4, 999, 812.6)), ('band4b', (676.4, 840, 999, 903.2)))):       # het bandwerk ligt als dunne latjes op het beschot
        verf_65(g, motief_65(naam, v, klein=1.5, sluit=.2), 1.6, NOTEN, dik=2)
    balk_63(g, (1020.4, 713), (1020.4, 939), spiegel_63([(-20.6, 27), (-20, 31), (-18, 34), (-15.4, 35), (-13, 33.6), (-11.6, 30.6), (-11, 29), (0, 29)]), zak=12)


# ---- 5: stuczoldering met medaillons ----
BALK_5 = [(-62.6, 2), (-61.6, 3), (-52.6, 17), (-52.4, 19), (-51, 19), (-50.9, 83), (-38, 83), (-35.2, 78.5)]
KROON_5 = [(998, 131), (1000, 131), (1000.1, 130), (1002.4, 130), (1002.5, 129), (1005.6, 129), (1006, 126), (1016, 115), (1016.2, 113.4), (1021.4, 113.4), (1021.6, 110), (1035.4, 91), (1036, 90)]


@terug_65(83)
def fig_5b(g):
    X0, X1 = 67, 627; stukken = ((1036, 1143.6), (1151.6, 1504)); vrij = unary_union([box(X0, a, X1, b) for a, b in stukken]); binnen = vrij.buffer(-.2, join_style=2)
    verf = lambda v, u, m: verf_65(g, v.intersection(binnen), u, m)
    g.vlak((X0, 998, X1, 1036.2), 0, 14, WIT); balk_63(g, (X0, 0), (X1, 0), KROON_5, zak=0, mat=WIT)
    F = rij_65(motief_65('fries5', (70, 1005.6, 89.1, 1036), (19.1, 0), 28, .5), (19.1, 0), range(-1, 30), (X0+.2, 998, X1-.2, 1036))
    for a, b, u0, u1, m in ((1006.2, 1015.8, 126, 115, RO), (1016.4, 1021.2, 113.4, 113.4, BL), (1021.8, 1035.2, 110, 91, RO)): verf_65(g, F.intersection(box(0, a, 900, b)), u0, m, (u1-u0)/(b-a), a)
    kruis = motief_65('kruis5', (454.8, 1192, 466.2, 1207), klein=.6, sluit=.05); hart = kruis.centroid; Y = [1050, 1087, 1124, *[1163+36.8*k for k in range(10)]]
    for a, b in stukken:
        g.vlak((X0, a, X1, b), 0, 14, WIT)
        for c in (175, 519.8): balk_63(g, (c, a), (c, b), spiegel_63(BALK_5+[(0, 78.5)]), zak=0, mat=WIT)
    for c in (175, 519.8):
        for s in (-1, 1):
            for y in Y: verf_65(g, translate(kruis, c+s*57.4-hart.x, y-hart.y).intersection(box(c+s*57.4-4.6, 0, c+s*57.4+4.6, 9e3)).intersection(binnen), 3.2 if s < 0 else 17, RO, 1.5556*-s, c+s*57.4-4.6, 0)
        verf(box(c-46.8, 1041, c+46.8, 1600).difference(box(c-45.6, 1042.2, c+45.6, 1600)), 83, BL)
    # de randen en ranken midden op de balken
    for c, soort in ((175, 0), (520, 1)):
        ruit = lambda d: box(c-35.4+d, 1052.6+d, c+35.4-d, 1600); band = ruit(0).difference(ruit(19)); weg = [ring for ring in (ruit(d).difference(ruit(d+.7)) for d in (2.2, 4.6, 14.4, 16.6))]
        pl = [(c+q*25.6, 1069.6+6.7*k, 90) for k in range(66) for q in (-1, 1)]+[(c-25.6+51.2/7*k, 1062.4, 0) for k in range(8)]
        for x, y, w in pl:
            if soort: weg.append(rotate(scale(Point(x, y).buffer(1, quad_segs=5), 3.3, 1.35), 32+(0 if w == 0 else 90), origin=(x, y)))
            else: weg.append(box(x-2.3, y-2.3, x+2.3, y+2.3).difference(box(x-.9, y-.9, x+.9, y+.9)))
        verf(band.difference(unary_union(weg)), 78.5, BL)
    for i, (c, y0, y1) in enumerate(((175, 1071, 1143.8), (175, 1151.4, 1504), (520, 1071.6, 1143.8), (520, 1151.4, 1504))):
        D = motief_65(f'rank_{i}', (c-15.6, y0, c+15.6, y1), klein=.6, niveau=.58 if i < 2 else .5, sluit=.04)
        for y in ((1086.6, 1328) if c == 175 else (1328,)):                                          # de rozetten
            R = 14.4 if c == 175 else 11; D = D.difference(Point(c, y).buffer(R+.5))
            if y0 < y < y1:
                g.vlak(Point(c, y).buffer(R, quad_segs=12), 79.6, -78.6, RO); g.knop(c, y, R*.34, 'k1.4+1.6 r.6 h1.2-.8', 79.6, GE, -79)
                for k in range(8 if c == 175 else 12): w = math.radians((k+.5)*360/(8 if c == 175 else 12)); q = R*.68; g.vlak(rotate(scale(Point(c+q*math.cos(w), y+q*math.sin(w)).buffer(1, quad_segs=4), 2.5 if c == 175 else 2.4, 1.8 if c == 175 else 1), math.degrees(w)), 80.2, -79.4, WIT, klein=.2)
        verf(D, 78.5, RO)
    # de lijsten om de vakken
    raam = unary_union([box(x, 1043, x+8.6, 1600) for x in (96.6, 245, 441.4, 590.2)]+[box(a, y, b, y+8.6) for y in (1043.4, 1225, 1421.6) for a, b in ((X0, 105.2), (245, 450), (590.2, X1))]).intersection(vrij)
    g.vlak(raam, 1.6, 0, BL); g.vlak(raam.buffer(-2.4, join_style=2).buffer(0), 2.8, -1.4, WIT)
    for i, v in enumerate(((258, 1055.6, 437.6, 1143.8), (258, 1151.4, 437.6, 1221.6), (258, 1434.6, 437.6, 1504))): verf(motief_65(f'veld5_{i}', v, klein=.7, dik=.1), 0, RO)
    for v in ((-60, 1057.6, 89.8, 1219.6), (-60, 1436.6, 89.8, 1700), (603.4, 1057.6, 760, 1219.6), (603.4, 1436.6, 760, 1700)): verf(box(*v).difference(box(*v).buffer(-1.2, join_style=2)), 0, RO)
    # de medaillons
    c = (347.9, 1327.4); g.vlak(ring_65(*c, 64, 85.6), 2, 0, WIT); krans = motief_65('krans5', (261.6, 1241.4, 434.4, 1413.4), klein=.7).difference(Point(c).buffer(63, quad_segs=24)); verf(krans, 2, BL); verf(motief_65('beeld5', (300, 1272, 396, 1373), klein=.7), 0, BR)
    for x in (1.6, 694.6): q = ring_65(x, c[1], 64, 85.6).intersection(box(X0, 0, X1, 9e3)); g.vlak(q, 2, 0, WIT); verf(ring_65(x, c[1], 82.6, 85.2).union(ring_65(x, c[1], 79.6, 80.8)).intersection(box(X0, 0, X1, 9e3)), 2, BL)


def fig_5c(g):
    X1, D = 1040, 40
    g.vlak([(635, 1224), (X1, 1224), (X1, 1232.4), (1006.6, 1232.4), (1006.4, 1236), (1005.6, 1240), (1003, 1243.6), (999, 1246), (996.6, 1250), (995.4, 1250.4), (995.4, 1314.4), (985, 1314.4), (982.6, 1311), (980, 1309.6), (906, 1309.6), (903.4, 1311), (901, 1314.4), (890.6, 1314.4), (890.6, 1250.4), (889.4, 1250), (887, 1246), (883, 1243.6), (880.4, 1240), (879.6, 1236), (879.4, 1232.4), (655.6, 1232.4), (655.4, 1236), (654.4, 1240), (652, 1243.6), (648, 1246), (645.6, 1250), (644.4, 1250.4), (644.4, 1321.4),
            (680.4, 1321.4), (680, 1326), (677, 1331.6), (671, 1334.4), (666, 1336.4), (663.6, 1341), (663.4, 1347), (658, 1349.4), (653.4, 1354.6), (651.6, 1359.6), (650.4, 1360), (650.4, 1409), (647.8, 1409), (647.8, 1459), (645.2, 1459), (645.2, 1505), (635, 1505)], 0, D, WIT)
    # erachter: de lijst om het vak, de lijst langs de muur en de muur met drie banden
    balk_63(g, (636, 0), (X1, 0), [(y, u-D-1) for y, u in ((1232.4, 0), (1232.5, 12), (1235, 12), (1235.2, 11), (1249, 1), (1250, 0), (1321.4, 0))], zak=D+16, mat=WIT)
    balk_63(g, (636, 0), (X1, 0), [(y, u-D-1) for y, u in ((1321.5, 30), (1325, 30), (1325.2, 29), (1340.4, 14), (1340.6, 13.4), (1347.4, 13.4), (1347.6, 11), (1360.4, 2), (1360.5, 0), (1409, 0), (1409.1, -2.6), (1459, -2.6), (1459.1, -5.2), (1505, -5.2))], zak=D+16, mat=WIT)
    kruis = motief_65('kruis5c', (674, 1235, 711.2, 1250.4), (37.2, .37), 5, .8); vak = unary_union([box(656, 0, 879, 9e3), box(1006.8, 0, X1-.2, 9e3)]); y = kruis.centroid.y-1242.4
    verf_65(g, rij_65(translate(kruis, 0, -y), (37.2, 0), range(-1, 11), vak).intersection(box(0, 1235.4, 9e3, 1248.8)), 11-D-1, RO, -10/13.8, 1235.2)
    F = translate(rij_65(motief_65('fries5c', (699, 1325, 718.45, 1362), (19.45, .23), 17, .5), (19.45, 0), range(-3, 19), (636.2, 0, X1-.2, 9e3)), 0, -.9); u = -D-1
    for a, b, p, q, m in ((1325.4, 1340.2, 29, 14, RO), (1340.8, 1347.2, 13.4, 13.4, BL), (1347.8, 1360.2, 11, 2, RO)): verf_65(g, F.intersection(box(0, a, 9e3, b)), u+p, m, (q-p)/(b-a), a)


@terug_65(37)
def fig_5a(g):
    X0, X1, Y0, Y1 = 643, 1040, 945, 1203; A, E = 651, 1030; g.vlak((X0, 957, X1, 1166), 0, 8, WIT)
    B = [682+44.95*k for k in range(8)]; M = [660+44.95*k for k in range(9)]
    for c in B: balk_63(g, (c, 961), (c, 1163), spiegel_63([(-11.8, .4), (-8, 2.4), (-7.8, 10.8), (-4.8, 10.8), (-4.4, 9.8), (0, 9.8)]), [(-9, 5), (9, 5)], [(-9, 5), (9, 5)], 10.8, 0, mat=WIT); [g.vlak(v, 10.2, -9.6, BL, klein=.2) for v in ((c-3.4, 967.4, c-1.8, 1156.6), (c+1.8, 967.4, c+3.4, 1156.6))]; [verf_65(g, box(c+min(q*11.4, q*8.4), 962, c+max(q*11.4, q*8.4), 1163), .4 if q < 0 else 2.4, BL, -q*2/3.8, c-11.8 if q < 0 else c+8, 0) for q in (-1, 1)]; [g.vlak((c+q*6.3-.5, 962, c+q*6.3+.5, 1163), 11.1, -10.6, BL, klein=.2) for q in (-1, 1)]
    # de lijst langs de wanden en de architraven, met de zuilen
    for y0, y1, r in ((Y0, 957, 0), (1166.6, 1194, 1)):
        g.vlak((646.4, y0, 1036.4, y1), 35, 8, WIT); binnen = y1 if not r else y0
        for i, (d, u) in enumerate(((1.6, 17.6), (3.2, 15.4), (5, 12.4))): a, b = sorted((binnen, binnen+(-d if r else d))); g.vlak((A, a, E, b), u, 8, WIT)
        if r: g.vlak((A, y1, E, y1+2), 17, 8, WIT)
    for x, s in ((X0, 1), (X1, -1)):
        for i, (d, u) in enumerate(((3, 35), (5.4, 17.6), (7, 15), (8.6, 12.4))): a, b = sorted((x, x+s*d)); g.vlak((a, 957, b, 1166.6), u, 8, WIT)
        a, b = sorted((x, x+s*3)); g.vlak((a, 1194, b, Y1), 35, 8, WIT); a, b = sorted((x+s*3.4, x+s*7)); [g.vlak((a, p, b, q), 33, 8, WIT) for p, q in ((1194.2, Y1),)]
    kn = box(X0, Y0, X1, Y1)
    for x in (771.4, 907):
        for y, y0, y1 in ((949, Y0, 961), (1180.2, 1164.4, 1196)):
            g.vlak((x-16, y0, x+16, y1), 37, -30, N); g.vlak(ring_65(x, y, 0, 14.8).intersection(kn), 39, -36.8, N); g.vlak(ring_65(x, y, 0, 12.6).intersection(kn), 50, -38.8, N)
    P = [translate(motief_65(f'palmet5a{i}', v, klein=.4, niveau=.55, sluit=.04), -44) for i, v in enumerate(((694.4, 962.6, 713.6, 972), (694.4, 1039, 713.6, 1048.8), (694.4, 1075.4, 713.6, 1085), (694.4, 1150.6, 713.6, 1161)))]
    for i, x in enumerate(M):
        g.vlak((x-10.4, 1049, x+10.4, 1075.4), 1.2, 0, WIT); [g.vlak((x-10.2, y-.8, x+10.2, y+.8), 1.8, -1, BL, klein=.2) for y in (1049.8, 1074.6)]; g.vlak(ring_65(x, 1062, 7.9, 9.7), 1.8, -1, BL); [verf_65(g, translate(q, x-660).intersection(box(x-10.2, 0, x+10.2, 9e3)), 0, RO) for q in P]


@blad(B_65, 'Balkenzolderingen', (-20, 18), 1571, -1)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1a, fig_1b, fig_2a, fig_2b, fig_3, fig_4, fig_5a, fig_5b, fig_5c): f(g)
