"""Gugel, plaat IV.18: veranda met balkon van een villa te Delft. Het hele bouwwerk met schubbendak, stijlen, hoofdlijsten, borstweringen en deuren, en de doorsneden daarvan.

De onderdelen zijn getekend op de grotere maat van plaat IV.19 (de details) en worden hier verkleind neergezet. In die maat ligt het hart van
de stijlen op diepte 0.
"""
from i_59_verschillende_vloeren import *
from i_139_balkprofielen import facet
from i_141_stijlen import omring
from i_150_wandbekleedingen import hout_150, lat_150
import loof, numpy as np

B_156 = '190L'
HD, CA, CB = 1570, 277.5, 688.5                                          # hoogte van plaat IV.19, hart van de stijl van de veranda en van het balkon


# ---- Timmerwerk ----
def neer(H, H2, c, X, U, y, Y, f=1., r=0.):
    """De matrix die een stuk van een andere tekening (hoogte H) neerzet op een plaat met hoogte H2: het punt (c, y) op het hart komt op (X, Y) en diepte U, f keer zo groot en r graden gedraaid (90 kijkt naar rechts, -90 naar links)."""
    a = math.radians(r); p, s = f*math.cos(a), f*math.sin(a); return [round(v, 5) for v in (p, -s, 0, X-p*c, s, p, 0, -U-s*c, 0, 0, f, H2-Y-f*(H-y))]


def zet_neer(g, H, M, doe):
    """Teken een keer en zet het met elke matrix van M neer; elk stuk blijft een eigen onderdeel."""
    w = Bouw(); w.X = 9e3; doe(Gevel(w, H)); g.b.d += [{'g': [los_kopie(e)], 'm': list(m)} for m in M for e in w.d]


def naar_voren(b, i, u):
    """Schuif alles vanaf onderdeel i over u naar de kijker."""
    for k, e in enumerate(b.d[i:], i):
        if isinstance(e, dict) and 'm' in e: e['m'] = list(e['m']); e['m'][7] = round(e['m'][7]-u, 3)
        elif u: b.d[k] = {'g': [e], 'm': [1, 0, 0, 0, 0, 1, 0, -u, 0, 0, 1, 0]}


def rijtje_(g, X, doe):
    """Hetzelfde stuk op elke afstand uit X."""
    w = Bouw(); w.X = 9e3; doe(Gevel(w, g.H)); g.b.d += [{'g': los_kopie(w.d), 'm': [1, 0, 0, round(x, 2), 0, 1, 0, 0, 0, 0, 1, 0]} for x in X]


def stang(g, x0, x1, P, u=0., mat=HOUT, schuin=(0, 0)):
    """Een regel van x0 tot x1 met een doorsnede P = [(diepte naar voren, y), ...]."""
    d = [round(v, 2) for a, y in list(Polygon(P).buffer(0).exterior.coords)[:-1] for v in (-a-u, g.H-y)]; g.zet(mat, 1, round(x0, 2), round(x1, 2), d)


def dubbel(P):
    """Een halve doorsnede [(halve dikte, y), ...] van boven naar beneden, aan beide kanten gelijk."""
    return [*P, *[(-a, y) for a, y in P[::-1]]]


def kantstijl(g, c, b, P, u=0., mat=HOUT, kant=NOTEN, d=.6, koppen=0):
    """Een vierkante stijl van `b` dik met het hart op diepte u, waarvan de vier ribben over een wisselende breedte zijn afgeschuind: P = [(y, breedte), ...] van boven naar beneden."""
    h = b/2; P = [(y, min(t, h-.05)) for y, t in P]; m = max(t for _, t in P); y0, y1 = P[0][0], P[-1][0]
    vlak = lambda smal: Polygon([(c-h+max(t, smal), y) for y, t in P]+[(c+h-max(t, smal), y) for y, t in P[::-1]]).buffer(0)
    om_54(g, c, u, (0, 180), lambda q: hout_150(q, vlak(0), u+h-d, u+h, mat)); om_54(g, c, u, (90, 270), lambda q: hout_150(q, vlak(d), u+h-d, u+h, mat))
    if m:
        for i in (0, 90, 180, 270):
            def ribbe(q):
                for (ya, a), (yb, e) in zip(P, P[1:]):
                    if a+e > .05 and yb-ya > .05: facet(q, [p for k, p in enumerate([(c+h-a, ya, u+h), (c+h, ya, u+h-a), (c+h, yb, u+h-e), (c+h-e, yb, u+h)]) if not (k == 1 and a < .02 or k == 2 and e < .02)], d, kant)
            w = Bouw(); w.X = 9e3; ribbe(Gevel(w, g.H)); t = math.radians(i); p, z = round(math.cos(t)), round(math.sin(t)); g.b.d.append({'g': w.d, 'n': 1, 'm': [round(v, 3) for v in (p, -z, 0, c-p*c-z*u, z, p, 0, -u-z*c+p*u, 0, 0, 1, 0)]})
    k, a = h-d-.2, max(m-.2, .6); ring = lambda k, a: [(k-a, -k), (k, -k+a), (k, k-a), (k-a, k), (-k+a, k), (-k, k-a), (-k, -k+a), (-k+a, -k)]
    staaf = lambda y0, y1, q, m_: g.zet(m_, 2, round(g.H-y1, 2), round(g.H-y0, 2), [round(v, 2) for x, y in q for v in (c+x, y-u)])
    staaf(y0+.3, y1-.3, ring(k, min(a, k-.1)), mat)
    if koppen: staaf(y0-.05, y0+.4, ring(h-.05, max(P[0][1], .3)), KOPS); staaf(y1-.4, y1+.05, ring(h-.05, max(P[-1][1], .3)), KOPS)


def blokring(g, c, b, P, mat=HOUT):
    """Leden rondom een vierkante stijl, met een dicht blok erin."""
    omring(g, c, b, 0, P, mat, diep=4); h = b/2-3; y0, y1 = P[0][1], P[-1][1]; g.zet(mat, 2, round(g.H-y1+.05, 2), round(g.H-y0-.05, 2), [round(v, 2) for v in (c-h, -h, c+h, h)])


def lijst_v(g, weg, P, mat=HOUT, zak=1.):
    """Een houten lijst langs een looplijn in plattegrond [(x, diepte), ...], per recht stuk een deel, in verstek op de hoeken; P = [(uitsprong, y), ...] van boven naar beneden, links van de looplijn."""
    q = [(a, g.H-y) for a, y in P]; q = Polygon([*q, (-zak, q[-1][1]), (-zak, q[0][1])]).buffer(0); prof = [round(v, 2) for e in list(q.exterior.coords)[:-1] for v in e]
    w = [(x, -u) for x, u in weg]; n = [((b[1]-a[1])/math.dist(a, b)*-1, (b[0]-a[0])/math.dist(a, b)) for a, b in zip(w, w[1:])]
    M = [n[0], *[tuple((e+f)/(1+a[0]*b[0]+a[1]*b[1]) for e, f in zip(a, b)) for a, b in zip(n, n[1:])], n[-1]]
    for i, (a, b) in enumerate(zip(w, w[1:])): g.zet(mat, 3, [round(v, 3) for v in (*a, *M[i])], [round(v, 3) for v in (*b, *M[i+1])], prof)


def raamlijst(g, vak, P, u=0., mat=HOUT, zijden=(0, 1, 2, 3)):
    """Een lijst om een vak uit vier delen in verstek: P = [(vanaf de buitenkant naar binnen, uitsprong), ...], de achterkant ligt op u."""
    x0, y0, x1, y1 = vak; cx, cy, b, h = (x0+x1)/2, (y0+y1)/2, (x1-x0)/2, (y1-y0)/2; z0 = min(0, min(w for _, w in P)-.5); q = [*P, (P[-1][0], z0), (P[0][0], z0)]; q = [e for i, e in enumerate(q) if e != q[i-1]]
    for i in zijden:
        l, r = (h, b) if i % 2 else (b, h); z = g.H-cy+r; rondom(g, cx, cy, 90*i, lambda: g.zet(mat, 1, round(cx-l+z, 2), round(cx+l-z, 2), [round(v, 2) for v_, w in q for v in (-u-w, z-v_)], -1, 1, 1))


def spie(q, c): return [*q, *[(2*c-x, y) for x, y in q[::-1]]]                 # een halve omtrek met zijn spiegelbeeld om x = c


def rondje(x, y, r, n=6): return Point(x, y).buffer(r, quad_segs=n)


def vierpas_v(x, y, r): return unary_union([rondje(x+a*r*.52, y+b*r*.52, r*.46, 4) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]).union(box(x-r*.4, y-r*.4, x+r*.4, y+r*.4))


# ---- De stijlen ----
OOG = [(0, 0), (2, 4), (10, 6), (16, 3), (21, 3), (22.5, 8)]                  # het begin van een schuine kant met een rond stopje
BOVEN_A = [(298, 0), *[(350+a, t) for a, t in OOG], *[(477-a, t) for a, t in OOG[::-1]], (541, 0), (546, 5), (619, 5), (624, 0)]
SCHACHT_A = [(757, 0), (759, 5), (766, 8), (773, 5), (777, 3), (780, 3), (781.5, 8), (788, 13), (880, 9.4), (990, 2.4), (998, .6), (1001, .6), (1002, 9), (1007, 11), (1008, 6), (1013, 6), (1014, 12), (1019, 12), (1020.5, 9), (1026, 7), (1030, 0), (1038, 0),
             (1044, 6), (1050, 0), (1057, 0), *[(1092.5+35.5*math.sin(t), 14*math.cos(t)**.8) for t in (i*math.pi/12 for i in range(-5, 6))], (1128, 0), (1136, 0), (1141, 7), (1146, 0)]
ONDER_A = [(1258, 0), (1264, 6), (1268, 8.4), (1387, 8.4), (1392, 5), (1395, 0), (1421, 0)]
BOVEN_B = [(300, 0), (344, 0), (354, 9), (406, 9), (415, 1), (425, 9), (478, 9), (488, 0), (740, 0), (744, 5), (750, 7.5), (757, 8), (765, 9), (767, 12), (772, 14), (800, 14), (900, 12.4), (1010, 13.6), (1017, 12), (1020, 5), (1027, 1.5), (1040, .4), (1064, .4), (1071, 3), (1075, 9), (1078, 12.5), (1118, 12.5), (1122, 8), (1126, 2.5), (1131, 0)]
ONDER_B = [(1206, 0), (1209, 8), (1214, 12), (1298, 12), (1303, 8), (1306, 1), (1310, 0), (1348, 0)]


def kapplanken(g, c, b, y0, P, r, roos=0):
    """Het kapiteel onder de deklijst: om elke stijl vier uitgezaagde plankjes met een roosje."""
    h = b/2; v = Polygon(spie([(c-h-3, y0), *[(c-x if x < h+2.9 else c-h-3, y) for x, y in P]], c)).buffer(0); y = y0+20
    om_54(g, c, 0, (0, 180), lambda q: hout_150(q, v, h+.05, h+3)); om_54(g, c, 0, (90, 270), lambda q: hout_150(q, v.intersection(box(c-h-.05, 0, c+h+.05, 9e3)), h+.05, h+3))
    om_54(g, c, 0, (0, 90, 180, 270), lambda q: loof.bloem(q, c, y, r, 8, h+2.6, HOUT, 1))


def stijl_a(g, onder=1):
    """Een stijl van de veranda, van de voet tot onder het dak."""
    c = CA; kantstijl(g, c, 47.5, BOVEN_A+SCHACHT_A+(ONDER_A if onder else [(1206, 0)]))
    omring(g, c, 47.5, 0, [(.4, 636), (18, 643.4), (18.8, 645), (18.8, 648), (18, 649.6), (11.6, 650.4), (11.6, 654.6), (8.6, 655.4), (8, 658), (5.6, 660.4), (5.4, 663), ('t', 663.4, 671, 7.6), (3, 672.4), (3, 674)], HOUT)
    kapplanken(g, c, 47.5, 672, [(26.7, 705), (22.6, 705.6), (21.6, 710), (19, 716), (14.6, 720), (10.4, 721.6), (9, 724), (8.6, 726.4), (5.6, 728), (4.6, 733), (3.4, 736.4), (0, 737.4)], 12)
    omring(g, c, 47.5, 0, [(1.4, 1158), (1.4, 1160), (.5, 1160.4), (.5, 1162.6), (1.4, 1163), (1.4, 1206)], HOUT); voet_a(g, c)
    om_54(g, c, 0, (0, 90, 180, 270), lambda q: hout_150(q, vierpas_v(c, 416, 9), 23.6, 25.2, NOTEN))


def voet_a(g, c):
    """De band ter hoogte van de leuning en het voetblok van een stijl van de veranda."""
    omring(g, c, 47.5, 0, [(1.4, 1205.4), (10.6, 1210.4), (11.6, 1212), (11.6, 1215.4), (10, 1217.6), (7.4, 1218), (7.4, 1227.6), (10.6, 1229), (11.4, 1231.6), (10, 1234.6), (5.6, 1236), (3.4, 1240), (.4, 1240.4)], HOUT)
    blokring(g, c, 47.5, [(.4, 1414.6), (6.4, 1421), (6.4, 1465.4)])


def paaltje_a(g):
    """De korte stijl naast de trap, tot de leuning."""
    c = CA; kantstijl(g, c, 47.5, [(1212, 0), *ONDER_A]); voet_a(g, c); blokring(g, c, 47.5, [(1, 1200), (1.4, 1205.4), (1.4, 1212)])


def stijl_b(g, boven=1):
    """Een stijl van het balkon; met boven=0 alleen het stuk in de borstwering."""
    c = CB; kantstijl(g, c, 47, (BOVEN_B if boven else [(1140, 0)])+ONDER_B)
    omring(g, c, 47, 0, [(.4, 1147.6), (7.6, 1148.4), (11.6, 1150.6), (11.6, 1154.6), (9.4, 1157.6), (8.2, 1160), (8.2, 1171.4), (11, 1173), (11, 1177), (8.4, 1180), (7, 1185), (2.4, 1189), (.4, 1190)], HOUT); blokring(g, c, 47, [(.4, 1343.6), (5.6, 1349), (5.6, 1390)])
    if boven:
        omring(g, c, 47, 0, [(.4, 629.4), (22, 636), (23, 638), (22.6, 640.6), (19, 641.4), (16, 645), (10.6, 649), (8.6, 653), (8.4, 657), (11, 658.6), (10.8, 663), (8, 665.4), (3.4, 666), (3.4, 669)], HOUT)
        kapplanken(g, c, 47, 666, [(26.5, 731), (23.4, 731), (23.4, 710), (20, 716), (15.4, 717), (12.6, 720), (12.4, 724), (8, 730), (2.6, 733.6), (0, 734)], 14)


# ---- De hoofdlijsten ----
def gaten_a(cx, cy):
    """De openingen in het paneel van de veranda, om het hart (cx, cy); in vier richtingen gelijk."""
    los = [[(0, -27), (12, -18), (5, -10.4), (0, -14.4), (-5, -10.4), (-12, -18)], [(-13, -57), (13, -57), (0, -49)], *[[(s*x, y) for x, y in q] for s in (1, -1) for q in ([(21, -47), (28, -51.4), (24.6, -44)], [(36, -56), (43.6, -54), (39, -48)])]]
    V = [Polygon(q) for q in los]+[affine_transform(rondje(0, 0, 1, 5), [4.4*math.cos(s*.5), -8*math.sin(s*.5), 4.4*math.sin(s*.5), 8*math.cos(s*.5), s*13.6, -36.6]) for s in (1, -1)]+[rondje(0, -37, 2.8), rondje(31, -31, 3.2)]
    return [rondje(cx, cy, 3.8)]+[affine_transform(v, [c, -s, s, c, cx, cy]) for v in V for c, s in ((1, 0), (0, 1), (-1, 0), (0, -1))]


def gaten_b(cx, cy):
    """De openingen in het paneel van het balkon: vier ringen met een vijfpas en bladen in de hoeken."""
    vak = box(cx-49, cy-49, cx+49, cy+49); hout_ = []
    for a, b in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        x, y = cx+24.4*a, cy+24.4*b; pas = unary_union([rondje(x+10*math.cos(t), y+10*math.sin(t), 6.6, 5) for t in (math.radians(72*i-90) for i in range(5))]).union(rondje(x, y, 8)); hout_ += [rondje(x, y, 25, 12).difference(pas), rondje(x, y, 3.4), *[LineString([(x, y), (x+16*math.cos(t), y+16*math.sin(t))]).buffer(1.5, cap_style=2) for t in (math.radians(72*i-90) for i in range(5))]]
        hout_ += [LineString([(cx+38*a, cy+38*b), (cx+50*a, cy+50*b)]).buffer(3.4), LineString([(cx+40*a, cy+48*b), (cx+48*a, cy+40*b)]).buffer(1.6)]
    hout_ += [Polygon([(cx+p*50-q*8, cy+q*50-p*8), (cx+p*36, cy+q*36), (cx+p*50+q*8, cy+q*50+p*8)]) for p, q in ((1, 0), (-1, 0), (0, 1), (0, -1))]+[rondje(cx, cy, 7)]
    v = vak.difference(unary_union(hout_).buffer(.3)); return [d.buffer(-.1) for d in delen(v) if d.area > 3]+[rondje(cx, cy, 2.4)]


RAND_B = [(0, 5), (2, 6.6), (5, 6.6), (6, 4.4), (10, 4.4), (12, 2.4), (18, 1.6)]
RAND_A = [(0, 5), (1.6, 6.6), (4, 6.6), (5.4, 5), (7.4, 4.4), (9.4, 2.4), (13, 1.6)]


def vak_a(g, cx, b, open_=1):
    """Een vak van de hoofdlijst van de veranda: een plank met zaagwerk en een lijst eromheen."""
    h = b/2; v = Polygon(spie([(cx-h+11, 336), (cx-h+17, 328.4), ], cx)+spie([(cx-h+11, 494), (cx-h+17, 500.4)], cx)[::-1]).buffer(0); hout_150(g, v.difference(unary_union(gaten_a(cx, 414.6))) if open_ else v, 23, 30); raamlijst(g, (cx-h, 340, cx+h, 490), RAND_A, 30)


def vak_b(g, cx, b, open_=1):
    """Een vak van de hoofdlijst van het balkon: lijst, gestoken cirkel, een kader en een opengewerkt paneel."""
    h = b/2; cy = 415.6; v = Polygon(spie([(cx-h+23, 328), (cx-h+31, 317.6)], cx)+spie([(cx-h+23, 503), (cx-h+31, 513)], cx)[::-1]).buffer(0); G = unary_union(gaten_b(cx, cy)); kader = box(cx-61.6, cy-61.6, cx+61.6, cy+61.6); ring = rondje(cx, cy, 70, 14).difference(rondje(cx, cy, 68, 14)).difference(kader)
    hout_150(g, v.difference(G) if open_ else v, 23, 28.4); hout_150(g, v.difference(kader).difference(ring), 28.4, 30); hout_150(g, kader.difference(box(cx-52, cy-52, cx+52, cy+52)), 28.4, 33); raamlijst(g, (cx-h, 327, cx+h, 503), RAND_B, 30)


def hoofdlijst(g, c0, c1, n, soort='a', eind=1):
    """De hoofdlijst tussen twee stijlen met n vakken: onderregel, tussenstijltjes, planken aan de voor- en achterkant en de bovenregel."""
    a = soort == 'a'; b = 47.5 if a else 47; s = (c1-c0)/n; y0, y1, y2 = (298, 490, 530) if a else (300, 503, 545); P = [(y, t) for y, t in (BOVEN_A if a else BOVEN_B) if y <= y1-1]+[(y1, 0)]; w = s-b-.6; vak = vak_a if a else vak_b
    lat_150(g, y1, y2, c0+b/2+.1, c1-b/2-.1, -22, 22, 4, [(c0+s*(i+.5)-60, c0+s*(i+.5)+60) for i in range(n)], 4, 'r', 1); lat_150(g, y0-8, y0, c0, c1, -23, 23, lig=1)
    rijtje_(g, [c0+s*i for i in range(1, n)], lambda q: kantstijl(q, 0, b, P)); [om_54(g, c0+s*i, 0, (0,), lambda q, x=c0+s*i: hout_150(q, vierpas_v(x, 414, 8.6), b/2, b/2+1.5, NOTEN)) for i in range(1, n) if a]
    M = [c0+s*(i+.5) for i in range(n)]; rijtje_(g, M, lambda q: vak(q, 0, w)); m = [1, 0, 0, 0, 0, -1, 0, 0, 0, 0, 1, 0]; q = Bouw(); q.X = 9e3; rijtje_(Gevel(q, g.H), M, lambda k: vak(k, 0, w, 0)); g.b.d += [{'g': [e], 'm': list(m)} for e in q.d]


def korbeel_a(g, x=301.6):
    """Het hoekstuk onder de hoofdlijst van de veranda, met de stijl links op x."""
    f = lambda P: [(p+x-301.6, q) for p, q in P]; hout_150(g, Polygon(f([(301.7, 530.4), (418, 530.4), (417, 534), (412.4, 536), (410.4, 540), (409.4, 544.6), (314, 544.6), (301.7, 544.6)])), -11, 11); hout_150(g, Polygon(f([(301.7, 545), (313.4, 545), (313.4, 622), (309, 627), (304, 630), (301.7, 635)])), -11, 11)
    v = Polygon(pad('313.7,545 406,545 406,553.4 402,554 B395,556,391,563,389.6,570.4 383.6,571 B382.6,577,380,577.8,378,577.8 B374,577.4,373.4,573,373.2,569.6 B365,570,357,573,353,577.4 354.6,584 B352,586.4,349,586,346,585 B341,591,339,598,338.6,605 B346,606,347,613,336.6,615.4 B336.4,619,334,621.2,331.6,621.2 B328.6,621,327,618,327.6,614.6 320.6,614.6 B319.6,619,317,622,313.7,622.4'))
    G = [[(328.4, 553), (344, 553), (345.6, 558), (342.6, 560.6), (337.6, 556.6), (330.4, 556)], [(352, 553), (373, 553), (373, 560.6), (362, 562.4), (353, 566.4)], [(382, 553), (391, 553), (386, 559.6), (383.4, 562.4)], [(337, 569), (347, 569), (338, 578)], [(322, 561), (324.4, 569), (329.6, 573), (326, 577), (322, 575)], [(322, 584), (332.4, 583), (329.4, 594), (328.4, 605), (322, 605)]]
    hout_150(g, affine_transform(v.difference(unary_union([Polygon(q) for q in G])), [1, 0, 0, 1, x-301.6, 0]), -4, 4)


def korbeel_b(g, x=712):
    """Het hoekstuk onder de hoofdlijst van het balkon."""
    f = lambda P: [(p+x-712, q) for p, q in P]; hout_150(g, Polygon(f([(712.1, 545.4), (800, 545.4), (797, 550), (791, 552), (788.6, 557.6), (712.1, 557.6)])), -11, 11); hout_150(g, Polygon(f([(712.1, 558), (720.6, 558), (720.6, 614), (717, 619), (712.1, 625)])), -11, 11)
    v = Polygon(pad('720.8,558 787,558 785,564 B785,582,772,602,751,602.4 B745,602,739,601,735,598.6 B734,604,727,601,725.4,609 B725,613,722.4,615,720.8,616')).buffer(0); G = [[(730, 562), (742, 562), (734, 567), (730, 575)], [(756, 563), (774, 562), (774, 568), (770, 565.6), (762, 567)], [(737, 585), (737, 577), (741, 571), (747, 569), (752, 572), (751, 578), (746, 577), (743, 574), (740.4, 579), (740, 585)], [(748, 586), (753, 586), (758, 591), (754, 594), (748, 594)], [(774, 574), (771, 583), (764, 590), (761, 588), (764, 579)]]
    hout_150(g, affine_transform(v.difference(unary_union([Polygon(q).buffer(.2) for q in G])), [1, 0, 0, 1, x-712, 0]), -4, 4)


# ---- Boeiborden, zoomen en kroonlijsten ----
def boeibord(g, x0, x1, u, los=()):
    """Het boeibord van de veranda met zijn getande onderrand, van x0 tot x1 met de voorkant op u, en de bekroningen op de plaatsen `los`."""
    n = max(1, round((x1-x0)/33)); s = (x1-x0)/n; p = []
    for i in range(n): x = x0+i*s; m = x+s/2; p += [(x, 302), (m-5.6, 292), *[(m+5.4*math.cos(a), 290.6-5*math.sin(a)) for a in (math.pi*(1-k/6) for k in range(7))], (m+5.6, 292)]
    hout_150(g, Polygon([(x0, 220), *p, (x1, 302), (x1, 220)]).buffer(0), u-10, u)
    for x in los: hout_150(g, bekroning(x).intersection(box(x0-.1, 0, x1+.1, 999)), u+.05, u+8)


def bekroning(x):
    q = Polygon(spie([(x-28, 240.6), (x-28, 223), (x-22, 222), (x-19.4, 219), (x-20, 212), (x-15.6, 202), (x-8.6, 194), (x, 188.6)], x)); return q.difference(unary_union([rondje(x, 217, 3.6), rondje(x-15, 225.6, 3.4), rondje(x+15, 225.6, 3.4)]))


KROON_A = [(8.2, 240.8), (24, 244), (25, 247), (24, 251), (18.6, 255), (9, 258.4), (7, 262), (7, 265), (9.4, 267), (9.4, 271), (2, 275), (0, 278)]
KROON_B = [(.2, 213.6), (4, 214.4), (9, 220), (12, 223), (12.4, 227), (11, 230.6), (8, 232.6), (5, 236.4), (0, 236.6)]


def zoomplank(b=49.5):
    """Een plank van de zoom om het balkondak: boven een ster, onder een punt, met de halve gaten van de naden."""
    h = b/2; q = [(0, 157.6), (9, 168.4), (h-3.6, 169.4), (13.4, 185.6), (18, 188), (22, 194), (h-.15, 201), (h-.15, 241.6), (h-5.4, 245), (h-5.4, 249.6), (h-.15, 253), (h-2, 258), (h-5, 261.4), (h-8, 260.4), (h-11.4, 262.6), (h-11.4, 273), (h-8, 274.6), (h-8, 290), (h-9.4, 291.2), (0, 303)]
    return Polygon([*q, *[(-x, y) for x, y in q[::-1]]]).buffer(0).difference(unary_union([rondje(x, y, r, 4) for x, y, r in ((-12, 200.6, 2.6), (12, 200.6, 2.6), (0, 247.4, 2.4), (0, 281, 3))]))


def zoom_b(g, x0, x1, u):
    """De zoom van losse planken om het balkondak."""
    n = max(1, round((x1-x0)/49.5)); s = (x1-x0)/n; v = zoomplank(s); rijtje_(g, [x0+s*(i+.5) for i in range(n)], lambda q: hout_150(q, v, u-10, u))


# ---- De borstweringen ----
LEUN_A = [(0, 1205), (17, 1210), (18.4, 1212), (18.4, 1215), (16.4, 1217), (16.4, 1227), (18.4, 1229), (18, 1232), (13, 1235), (11.4, 1240), (0, 1240)]
SPIJL_A = [(1240, 0), (1257, 0), (1265.4, 7.8), (1308, 7.8), (1316.4, .2), (1325, 7.8), (1366, 7.8), (1374.4, 0), (1429, 0)]


def spijl_a(g, c=0.):
    """Een stijltje van de leuning, met een knop onder de plinten."""
    kantstijl(g, c, 15.8, SPIJL_A); omring(g, c, 15.8, 0, [(-3, 1428), (-3, 1433), (0, 1433.4), (0, 1440), (-1, 1441), (-6.6, 1449.4)], HOUT, diep=7)


def leuning_a(g, x0, x1, eerste=None, n=None):
    """De leuning van de veranda tussen x0 en x1: handregel, stijltjes en twee plinten waartussen ze zijn opgesloten."""
    stang(g, x0, x1, dubbel(LEUN_A)); [stang(g, x0, x1, [(s*8, 1398), (s*12, 1395), (s*15.4, 1398), (s*15.4, 1415), (s*8, 1415)]) for s in (-1, 1)]
    n = n or round((x1-x0)/40); X = [x0+(x1-x0)*(i+.5)/n for i in range(n)] if eerste is None else [eerste+39.7*i for i in range(n)]; rijtje_(g, X, spijl_a)


LEUN_B = [(0, 1147), (16, 1147.6), (18.6, 1150), (18.6, 1154), (15.4, 1157.6), (14, 1160.6), (14, 1171), (17.4, 1173), (17.4, 1177), (14, 1181), (12, 1186.6), (0, 1187)]


def plank_b(g, b=42.3, c=0.):
    """Een plank van de balkonleuning: een sleutelgat in het midden, halve sleuven langs de kanten, onder een ster en een punt."""
    h = b/2; q = [(h-.12, 1187), (h-.12, 1208), (h-3, 1213), (h-3, 1272), (h-.12, 1277), (h-.12, 1338), (h-5.4, 1347), (h-.12, 1356), (h-8, 1359.6), (0, 1369)]; v = Polygon([(c+x, y) for x, y in q]+[(c-x, y) for x, y in q[::-1]])
    gat = unary_union([Polygon(spie([(c-3.8, 1212), (c-9.6, 1210), (c-7, 1206), (c-3, 1207), (c, 1199.6)], c)[::1]+[(c+5.6, 1274), (c-5.6, 1274)]).buffer(0), rondje(c-7.4, 1279.4, 4.6), rondje(c+7.4, 1279.4, 4.6), rondje(c, 1286, 5), box(c-7, 1275, c+7, 1283)])
    ster = [Polygon([(c+r*math.cos(t+d), 1340+r*math.sin(t+d)) for r, d in ((5.4, -.3), (13, 0), (5.4, .3))]) for t in (i*math.pi/4 for i in range(8))]; hout_150(g, v.difference(unary_union([gat, rondje(c, 1340, 2.6)]+ster)), -5, 5)


def leuning_b(g, x0, x1, n=None, b=None, begin=0.):
    """De borstwering van het balkon: planken tussen de handregel en twee plinten."""
    n = n or round((x1-x0)/42.3); b = b or (x1-x0)/n; stang(g, x0-begin, x1, dubbel(LEUN_B)); [stang(g, x0-begin, x1, [(s*5.1, 1301.6), (s*10, 1301.6), (s*12, 1304), (s*12, 1317.6), (s*10, 1320.4), (s*5.1, 1320.4)]) for s in (-1, 1)]; rijtje_(g, [x0+b*(i+.5) for i in range(n)], lambda q: plank_b(q, b))


# ---- Het hele bouwwerk ----
F_, XA, XB, WAND, UB = .4025, (142, 380, 728, 966), (380, 728), -333, -159        # verkleining, de harten van de stijlen, het gevelvlak en de diepte van de balkonstijlen
A_ = lambda H, X, U, r=0, c=CA: neer(HD, H, c, X, U, 1465, 1310, F_, r)
B_ = lambda H, X, U, r=0, c=CB: neer(HD, H, c, X, U, 1390, 742, F_, r)


def muur_1(g):
    """De gevel van het huis: baksteen met om de negen lagen een donkere laag, en de openingen van de deuren."""
    P = Polygon([(80, 1398), (80, 752), (340, 752), (340, 128), (768, 128), (768, 752), (1028, 752), (1028, 1398)]); boog_ = Polygon([(450, 742), (450, 285), *cirkelboog(554, 285, 104, 180, 0, stap=9), (658, 285), (658, 742)]); G = [box(447, 862, 661, 1310), boog_]
    y0 = 1310-8.89*133; n = 143; donker_ = {i: ZWART for i in range(n) if i % 9 == 4}; g.baksteen((80, y0, 1028, y0+8.89*n), n, 31.6, G, WAND, 1., BAK, -WAND+40, P, donker_)


def deur_1(g, x0, x1, y0, y1, kalf, top=None):
    """Een dubbele glasdeur in een kozijn, met een bovenlicht; `kalf` = (y boven, y onder) van de tussenregel."""
    u = WAND-10; m = (x0+x1)/2; v = Polygon([(x0, y1), (x0, y0), *(cirkelboog(m, y0, (x1-x0)/2, 180, 0, stap=9) if top else ()), (x1, y0), (x1, y1)]); k0, k1 = kalf; licht = v.buffer(-9, join_style=2).intersection(box(0, 0, 9e3, k0)); L = lambda q, a, b, mat=HOUT: hout_150(g, q, a, b, mat)
    L(v.difference(licht).difference(box(x0+6, k1, x1-6, y1+1)), u-14, u+4); g.vlak(licht.buffer(1), u-6, 9-u, GLAS); lijst_v(g, [(x1-6, u+4), (x0+6, u+4)], [(0, k0+1), (4, k0+2), (4, k0+6), (2, k0+8), (2, k1-7), (5, k1-6), (5, k1-1), (0, k1)])
    if top: [L(LineString([(m, y0), (m+95*math.cos(a), y0-95*math.sin(a))]).buffer(2, cap_style=2).intersection(licht), u-8, u) for a in (math.radians(45*i) for i in (1, 2, 3))]; L(box(x0+9, y0-3, x1-9, y0+3), u-8, u+1); L(rondje(m, y0, 16, 8).intersection(box(0, 0, 9e3, y0)), u-8, u+1)
    for s in (-1, 1):
        a, e = sorted((m+s*.3, m+s*((x1-x0)/2-6.3))); g0, g1 = (a+(10 if s < 0 else 13), e-(13 if s < 0 else 10)); r = y1-92; ruit = (g0, k1+11, g1, r); pan = (g0, r+13, g1, y1-22)
        L(box(a, k1+.4, e, y1-.4).difference(box(*ruit)).difference(box(*pan)), u-12, u); g.vlak((g0-1, k1+10, g1+1, r+1), u-6, 9-u, GLAS); L(box(g0-.5, r+12.5, g1+.5, y1-21.5), u-10, u-5); L(box(g0+9, r+22, g1-9, y1-31), u-5, u-2.6)
        for q in (ruit, pan): raamlijst(g, q, [(-2, 0), (-2, 2), (0, 2.6), (1.4, 1.4), (3, -1)], u)
    L(box(m-5.6, k1+.6, m+5.6, y1-.6), u+.1, u+2.4); L(box(m-1.6, k1+.6, m+1.6, y1-.6), u+2.4, u+4); g.zet(KOPER, 9, m+11, g.H-(y1-104), [2, 4, 4, round(-u, 1), 2.4])


def koepel_1(g, cx, y, R, rijen_=14):
    """Het halve koepeltje tegen de gevel, met schubben van lei op een houten schaal."""
    l = R*math.pi/2/rijen_
    for j in range(rijen_):
        t0 = j*l/R; r = R*math.cos(t0+.35*l/R); n = max(3, round(math.pi*r/15.4)); b = math.pi*r/n
        for i in range(n+(j % 2)):
            f = math.pi*(1+(i+(0 if j % 2 else .5))/n); d = np.array([math.cos(f), math.sin(f), 0]); t = t0+.8*l/R; nn = d*math.cos(t)+np.array([0, 0, math.sin(t)]); m = -d*math.sin(t)+np.array([0, 0, math.cos(t)]); x = np.cross(-nn, m); o = np.array([cx, -WAND, g.H-y])+nn*(R+.4)-m*.8*l
            k = 1.6/(1.7*l); w = [(-b/2+.2, 1.7*l), *[(-(b/2-.2)*math.cos(math.pi*a/6), l*.62-l*.6*math.sin(math.pi*a/6)) for a in range(7)], (b/2-.2, 1.7*l)]; v = Polygon(w).buffer(0)
            if f < math.pi+.01 or f > 2*math.pi-.01: v = v.intersection(box(0, -9, 99, 99) if f < math.pi+.01 else box(-99, -9, 0, 99))      # de schub tegen de gevel is half
            g.b.d.append({'g': [[LEI, 0, -2.1, .2, [round(e, 2) for c in list(v.exterior.coords)[:-1] for e in c], round(k, 4), 0, 1]], 'm': [round(float(e), 5) for a in range(3) for e in (x[a], -nn[a], m[a], o[a])]})
    for i in range(10):                                                        # houten schaal in ringen
        a, e = i*math.pi/20, (i+1)*math.pi/20; r0, r1, z0, z1 = (R-1)*math.cos(a), (R-1)*math.cos(e), (R-1)*math.sin(a), (R-1)*math.sin(e); k = 1-2.4/R
        g.b.d.append({'g': [[HOUT, 6, 0, 0, [round(v, 2) for v in (r0*k, z0*k, r0, z0, max(r1, 0), z1, max(r1*k, 0), z1*k)], 0, 0, -1]], 'm': [0, 1, 0, cx, -1, 0, 0, -WAND, 0, 0, 1, round(g.H-y, 2)]})


def fig_1(g):
    H = g.H; c = 554; muur_1(g); deur_1(g, 447, 661, 862, 1310, (948, 971)); deur_1(g, 450, 658, 285, 742, (285, 306), 1)
    # stoep, trap en vloer
    for s in (0, 1):
        S = lambda x0, y0, x1, y1, uit, achter, mat=N: g.vlak((x0, y0, x1, y1) if not s else (2*c-x1, y0, 2*c-x0, y1), uit, achter, mat)
        for a, b in ((132, 210), (210.8, 312), (312.8, 414)): S(a, 1322, b, 1375, 12, -WAND)
        S(124, 1375.3, 414, 1398, 20, -WAND); S(414.4, 1322, 450, 1375.6, 78, -WAND); S(115, 1310, 452, 1321.7, 28, -WAND)
    g.vlak((452.4, 1310, 655.6, 1319), 28, -WAND); g.vlak((450.4, 1319.3, 657.6, 1345), 22, -WAND)
    for y, u, y1, x in ((1345.3, 68, 1376, 450.4), (1376.3, 116, 1398, 394)): g.vlak((x, y, 2*c-x, y+6), u, 60, N); g.vlak((x+(2 if x < 400 else 0), y+6.3, 2*c-x-(2 if x < 400 else 0), y1), u-4, 60, N)
    # stijlen, hoofdlijsten en leuningen van de veranda
    zet_neer(g, HD, [A_(H, X, 0) for X in XA], stijl_a); zet_neer(g, HD, [A_(H, X, 0) for X in (440, 668)], paaltje_a); wandstijl = [A_(H, X, WAND+9, 0) for X in (142, 966)]; zet_neer(g, HD, wandstijl, stijl_a)
    L = (380-142)/F_; D = -WAND/F_; vrij = 23.9
    zet_neer(g, HD, [A_(H, 142, 0), A_(H, 728, 0)], lambda q: (hoofdlijst(q, CA, CA+L, 3), leuning_a(q, CA+vrij, CA+L-vrij, n=13))); zet_neer(g, HD, [A_(H, 142, WAND, -90), A_(H, 966, 0, 90)], lambda q: (hoofdlijst(q, CA, CA+D, 4), leuning_a(q, CA+vrij, CA+D-vrij, n=19)))
    zet_neer(g, HD, [A_(H, 380, 0), A_(H, 668, 0)], lambda q: leuning_a(q, CA+vrij, CA+60/F_-vrij, n=3))
    K = lambda q: korbeel_a(q); terug = lambda m: [-m[0], *m[1:4], -m[4], *m[5:]]                    # gespiegeld om het hart van de stijl
    keer = lambda X, U, r: [round(v, 5) for v in (lambda m: (-m[0], m[1], m[2], m[3]+2*CA*m[0], -m[4], m[5], m[6], m[7]+2*CA*m[4], *m[8:]))(A_(H, X, U, r))]
    zet_neer(g, HD, [A_(H, 142, 0), A_(H, 728, 0), A_(H, 966, 0, 90), A_(H, 142, WAND, -90), keer(380, 0, 0), keer(966, 0, 0), keer(142, 0, -90), keer(966, WAND, 90)], K)
    grote = pad('397.2,861 462,861 459,867 455,870.6 451,871 B449.6,875.6,445,876,443.4,871 B431,872.6,424,877,421,885 418,886.4 415.4,885.4 B409.6,893,407.4,903,406.6,915 408.4,929 B405,929.4,404.6,936,401.6,936 398.6,935.4 397.2,932'); G = [[(411, 862.4), (421, 862.4), (421, 870), (414, 873), (411, 868)], [(426, 862.4), (443, 862.4), (441, 866), (432, 867.6), (427, 870)], [(399, 893), (406, 891), (402.4, 900), (400.6, 908), (399, 908)], [(399, 914), (402, 914), (402, 926), (399, 925)], [(411, 874), (419, 875), (413, 882)]]; v = Polygon(grote).buffer(0).difference(unary_union([Polygon(q) for q in G]+[rondje(403, 880, 3.2), rondje(404, 866.6, 2.4)]))

    def groot_korbeel():
        hout_150(g, v, -2, 2); hout_150(g, Polygon([(389.7, 850.5), (470, 850.5), (468, 855), (462, 857), (460, 860.8), (397, 860.8), (389.7, 860.8)]), -5, 5); hout_150(g, Polygon([(389.7, 861), (397, 861), (397, 934), (393, 938), (389.7, 942)]), -5, 5)
    beide(g, c, groot_korbeel); lat_150(g, 838.6, 850.2, 389.7, 718.3, -9, 9, 2, [(478, 630)], 2, 'r', 1)
    gedraaid(g, c, 0, [(5, 850), (5, 853), (2.6, 854), (7, 858), (8.6, 862), (4, 865), (5.4, 868), (2, 871), (.3, 876)], mat=HOUT)
    # dak van de veranda: boeibord, kroonlijst, kepers en zink
    o = 110.5*F_; x0, x1 = 142-o, 966+o; M0 = neer(HD, H, 0, 0, 0, 1465, 1310, F_); om = [(x1, WAND), (x1, o), (x0, o), (x0, WAND)]; lang, kort = (x1-x0)/F_, (o-WAND)/F_
    zet_neer(g, HD, [neer(HD, H, 0, x0, o, 1465, 1310, F_)], lambda q: boeibord(q, 0, lang, 0, [0, *[(142+238*(i-.5)/3-x0)/F_ for i in (1, 2, 3)], *[(380+(728-380)*(i+.5)/4-x0)/F_ for i in range(4)], *[(728+238*(i-.5)/3-x0)/F_ for i in (1, 2, 3)], lang]))
    zij = lambda q: boeibord(q, 0, kort-10.2, 0, [0, *[110.5+D*(i+.5)/4 for i in range(4)]]); Z = neer(HD, H, 0, x1, o, 1465, 1310, F_, 90); zet_neer(g, HD, [Z, spiegel_om(Z, c)], lambda q: zij_om(q, zij, 10.2)); f = lambda P: [(a*F_, 1310-F_*(1465-y)) for a, y in P]; lijst_v(g, om, f(KROON_A), zak=.6)
    dak_1(g, x0, x1, o); balkon_1(g)


def spiegel_om(m, c): return [round(v, 5) for v in (-m[0], -m[1], -m[2], 2*c-m[3], *m[4:])]


def zij_om(q, doe, d):
    """Een bord om de hoek: het begint d achter het voorste bord."""
    w = Bouw(); w.X = 9e3; doe(Gevel(w, q.H)); q.b.d += [{'g': [e], 'm': [1, 0, 0, d, 0, 1, 0, 0, 0, 0, 1, 0]} for e in w.d]


def dak_1(g, x0, x1, o):
    """Het flauw hellende zinken dak van de veranda met zijn drie schilden, op delen en kepers."""
    k, y0 = 1/12, 812.; D = o-WAND; top = lambda x, u: y0-k*min(x-x0, x1-x, o-u); L = x0+D, x1-D; a, b, e, f = (x0+2, o-2), (x1-2, o-2), (x1-D, WAND), (x0+D, WAND)
    for P, n in (([a, b, e, f], 0), ([b, (x1-2, WAND), e], 1), ([(x0+2, WAND), a, f], 1)): Q = [(x, u, top(x, u)) for x, u in P]; dakvlak(g, Q, 1.6, LOOD); dakvlak(g, [(x, u, y+2) for x, u, y in Q], 3, HOUT)
    for x in range(1, 12):                                                     # staande naden in het zink
        X = x0+(x1-x0)*x/12; u1 = max(WAND, o-min(X-x0, x1-X)); buis_(g, [(X, o-3, top(X, o-3)), (X, u1, top(X, u1))], 1.1)
    for s in (0, 1):
        for i in range(1, 5): U = o-D*i/5; X = x0+min(D, o-U); q = [(x0+3, U, top(x0+3, U)), (X, U, top(X, U))]; buis_(g, [(2*554-x, u, y) for x, u, y in q] if s else q, 1.1)
        q = [(x0+3, o-3, top(x0+3, o-3)), (x0+D, WAND, top(x0+D, WAND))]; buis_(g, [(2*554-x, u, y) for x, u, y in q] if s else q, 1.5)
    X = [142+238*i/3 for i in range(4)]+[380+348*i/4 for i in (1, 2, 3)]+[728+238*i/3 for i in range(4)]; kop = [(o-5, 822), (o-6, 830), (o-12, 834), (o-20, 829), (o-28, 835), (o-36, 838)]
    for x in X: P = [(-u, y) for u, y in [*kop, (WAND, 838), (WAND, max(top(x, WAND)+7, 800)), (o-5, 819)]]; keper_(g, x, P, 14)
    for s in (-1, 1):
        for i in range(5): U = -D*0-(-WAND)*i/4.2-6; P = [(554+s*(554-x0-(o-u)), y) for u, y in [*kop, (0, 838), (0, 820), (o-5, 819)]]; hout_150(g, Polygon(P).buffer(0), U-7, U+7)


def buis_(g, P, r):
    """Een ronde roef over het zink, van punt naar punt (x, diepte, y)."""
    for (x0, u0, y0), (x1, u1, y1) in zip(P, P[1:]):
        a, b = np.array([x0, -u0, g.H-y0]), np.array([x1, -u1, g.H-y1]); z = b-a; l = float(np.linalg.norm(z)); z = z/l; x = np.cross(z, [0, 0, 1.] if abs(z[2]) < .9 else [1., 0, 0]); x /= np.linalg.norm(x); y = np.cross(z, x)
        g.b.d.append({'g': [[LOOD, 6, 0, 0, [0, 0, r, 0, r, round(l, 2), 0, round(l, 2)]]], 'm': [round(float(e), 5) for i in range(3) for e in (x[i], y[i], z[i], a[i])]})


def keper_(g, x, P, b, mat=HOUT):
    """Een keper dwars op de gevel: P = [(-diepte, y), ...], b breed op het hart x."""
    q = Polygon([(a, g.H-y) for a, y in P]).buffer(0); [g.zet(mat, 1, round(x-b/2, 2), round(x+b/2, 2), [round(v, 2) for e in list(d.exterior.coords)[:-1] for v in e]) for d in delen(q)]


PLINT_B = [(81, 1390), (81.6, 1395), (77, 1400), (66, 1404), (61, 1409), (58, 1414), (56.5, 1414.4), (56.5, 1440), (45, 1440.4), (45, 1462.6), (55, 1463), (55.6, 1468), (52, 1476), (47, 1478), (45, 1480), (45, 1512)]


def balkon_1(g):
    H = g.H; c = 554; f = lambda P: [(a*F_, 742-F_*(1390-y)) for a, y in P]; om = [(728, WAND), (728, UB), (380, UB), (380, WAND)]; lijst_v(g, om, f(PLINT_B), zak=-6)
    g.zet(LOOD, 0, round(-UB-32, 1), round(-WAND, 1), [349, H-741.4, 759, H-740.4]); [hout_150(g, box(a, 738.4, b, 741.2), WAND, UB+30) for a, b in ((352+i*31.1, 352+(i+1)*31.1-.5) for i in range(13))]; g.vlak((375, 742, 733, 768), UB, -WAND, HOUT)
    n = 19; [g.vlak((x-5, 762.6, x+5, 770.6), UB+56*F_, -UB, HOUT) for x in (380-14+(348+28)*(i+.5)/n for i in range(n))]                    # klosjes onder de plint, en om de hoek
    for i in range(9): u = UB+16-174*(i+.5)/9; [g.zet(HOUT, 0, round(-u-5, 1), round(-u+5, 1), [round(v, 1) for v in (min(a, b), H-770.6, max(a, b), H-762.6)]) for a, b in ((360, 357.6), (748, 750.4))]
    zet_neer(g, HD, [B_(H, X, UB) for X in XB]+[B_(H, X, WAND+9.4) for X in XB], stijl_b); L = 348/F_; D = 174/F_; vrij = 23.7
    zet_neer(g, HD, [B_(H, 380, UB)], lambda q: (hoofdlijst(q, CB, CB+L, 4, 'b'), leuning_b(q, CB+vrij, CB+L-vrij, 19))); zet_neer(g, HD, [B_(H, 380, WAND, -90), B_(H, 728, UB, 90)], lambda q: (hoofdlijst(q, CB, CB+D, 2, 'b'), leuning_b(q, CB+vrij, CB+D-vrij, 9)))
    keer = lambda X, U, r: [round(v, 5) for v in (lambda m: (-m[0], m[1], m[2], m[3]+2*CB*m[0], -m[4], m[5], m[6], m[7]+2*CB*m[4], *m[8:]))(B_(H, X, U, r))]
    zet_neer(g, HD, [B_(H, 380, UB), B_(H, 728, UB, 90), B_(H, 380, WAND, -90), keer(728, UB, 0), keer(380, UB, -90), keer(728, WAND, 90)], korbeel_b)
    gedraaid(g, c, UB, [(5.4, 408), (5.4, 411), (2.6, 412), (6.4, 415), (7, 418), (3, 421), (4, 424), (.3, 430)], mat=HOUT)
    o = 78.5*F_; x0, x1, uo = 380-o, 728+o, UB+o; y = lambda v: 742-F_*(1390-v); zet_neer(g, HD, [neer(HD, H, 0, x0, uo, 1390, 742, F_)], lambda q: zoom_b(q, 0, (x1-x0)/F_, 0)); D = (uo-WAND)/F_-10.2; Z = neer(HD, H, 0, x1, uo-10.2*F_, 1390, 742, F_, 90); zet_neer(g, HD, [Z, spiegel_om(Z, c)], lambda q: zoom_b(q, 0, D, 0))
    lijst_v(g, [(x1, WAND), (x1, uo), (x0, uo), (x0, WAND)], [(a*F_, y(v)) for a, v in KROON_B], zak=.4)
    v = Polygon([(x0+5, -uo+5), (x1-5, -uo+5), (x1-5, -WAND), (x0+5, -WAND)]).difference(Polygon([(c+131*math.cos(a), -WAND-131*math.sin(a)) for a in (i*math.pi/24 for i in range(25))]).buffer(0)); q = [round(e, 2) for p in list(v.exterior.coords)[:-1] for e in p]; g.zet(LOOD, 2, round(H-y(219), 2), round(H-y(215), 2), q); g.zet(HOUT, 2, round(H-y(236), 2), round(H-y(219.4), 2), q)
    for i in range(5): x = 380+87*i; r = math.sqrt(max(0, 131**2-(x-c)**2)); a = WAND+r+2 if abs(x-c) < 131 else WAND; P = [(-u, y(v)) for u, v in ((uo-5, 238), (uo-7, 268), (uo-14, 278), (uo-20, 272), (uo-26, 280), (UB+6, 284), (a, 284), (a, 238))]; keper_(g, x, P, 12)
    koepel_1(g, c, 274, 131)


def fig_2(g):
    """De balkonvloer en de borstwering in doorsnede, met een breuk in het midden."""
    H = g.H; zet_neer(g, HD, [neer(HD, H, CB, x, 0, 1147, 551, F_, -90) for x in (800.5, 911.4)], lambda q: stijl_b(q, 0)); zet_neer(g, HD, [neer(HD, H, 0, 0, 0, 1147, 551, F_)], lambda q: (leuning_b(q, 810.6/F_, 847/F_, 2), leuning_b(q, 861/F_, 901.4/F_, 2)))
    for a, n in ((811.6, 4), (861, 4)):
        b = 8.9 if a < 850 else 9.8; [g.zet(HOUT, 0, -9, 60, [round(v, 1) for v in (a+i*b, H-641, a+(i+1)*b-.5, H-634.4)]) for i in range(n)]
    for u in (0, -40): hout_150(g, Polygon([(788, 649.2), (847, 649.2), (845.6, 658), (847.6, 667), (846, 677.4), (788, 677.4)]), u-14, u); hout_150(g, Polygon([(861, 649.2), (920.6, 649.2), (920.6, 677.4), (861.6, 677.4), (860, 668), (862.4, 659)]), u-14, u)
    f = lambda P: [(a*F_, 648.8-F_*(1390-y)) for a, y in P]; lijst_v(g, [(800.5, 14), (800.5, -60)], f(PLINT_B)[:-1]+[(45*F_, 712)], zak=-10.6); g.zet(LOOD, 0, -14, 60, [round(v, 1) for x, y in ((757, 714.4), (757, 712.8), (782.4, 706), (782.4, 707.6)) for v in (x, H-y)]); g.zet(HOUT, 0, -14, 60, [round(v, 1) for x, y in ((757, 718.4), (757, 714.8), (782.4, 708), (782.4, 711.6)) for v in (x, H-y)])
    g.baksteen((921, 634.6, 978, 737), 11, 28.6, (), 14, 1., BAK, 60); g.vlak([(921, 634), (921, 623.4), (958, 619), (960, 616), (970, 612.6), (978, 612.6), (978, 634)], 15, 60)
    hout_150(g, Polygon([(978.4, 634), (1025, 634), (1022, 645), (1026, 656), (1023, 666), (1025, 675.4), (978.4, 675.4)]), -14, 0); [g.zet(HOUT, 0, -9, 60, [round(v, 1) for v in (978.6+i*11.5, H-633.6, 978.6+(i+1)*11.5-.5, H-628)]) for i in range(4)]


# ---- De doorsneden ----
def dwars(H, X, y, Y, U=30.): return neer(HD, H, 0, X, U, y, Y, 1., -90)          # een stuk van opzij gezien: de voorkant kijkt naar links, de lengte loopt van achteren naar voren


def kapvoet(g, X, balk_, planken_, keper, delen_, zink, stijl_, hol=()):
    """Een doorsnede over de hoofdlijst: onderregel, planken met de keper ertussen, dakdelen met zink en de stijl eronder; alles in plaatmaten."""
    H = g.H; S = lambda P: [(X-x, y) for x, y in P]; M = [neer(H, H, 0, X, 30, 0, 0, 1., -90)]
    def lang(q):
        stang(q, -99, 0, S(balk_)); [stang(q, -99, 0, S(P)) for P in delen_]; [stang(q, -99, 0, S(P), mat=LOOD) for P in zink]
        for P in (*planken_, *hol): stang(q, -44.6, 0, S(P)); stang(q, -99, -75.4, S(P))
    zet_neer(g, H, M, lang); hout_150(g, Polygon(keper), -45, -15); hout_150(g, Polygon(stijl_), -52, -8)


def fig_3(g):
    H = g.H; X = 244; zet_neer(g, HD, [dwars(H, X, 0, 64)], lambda q: (zoom_b(q, -99, 0, 78), lijst_v(q, [(0, 78), (-99, 78)], KROON_B, zak=.4)))
    links = [(215, 288.4), (222, 288.4), (222, 365), (219, 365), (217, 361), (215, 360)]; cove = [(214.8, 288.4), (200, 288.4), (202, 292), (208, 295), (213, 300), (214.8, 306)]; om = lambda P: [(2*X-x, y) for x, y in P]
    kapvoet(g, X, [(222, 358), (266, 358), (266, 399.4), (222, 399.4)], [links, om(links)], [(176.4, 288.4), (322, 288.4), (318, 299), (324, 312), (320, 327.6), (218, 327.6), (216, 325), (210, 331), (203, 333), (197, 330), (190, 325.6), (186, 322), (176.4, 322)],
            [[(176.4+i*20, 281), (176.4+(i+1)*20-.4, 281), (176.4+(i+1)*20-.4, 288), (176.4+i*20, 288)] for i in range(6)], [[(181, 278.6), (299, 278.6), (299, 280.6), (181, 280.6)], [(178.4, 252), (180.6, 252), (180.6, 280.6), (178.4, 280.6)]],
            [(222.2, 399.8), (265.8, 399.8), (265.4, 446), (258, 443), (252, 450), (246, 458), (241, 447), (234, 451), (228, 444), (222.6, 449)], [cove, om(cove)])
    hout_150(g, box(222.4, 328, 265.6, 357.6), -46, -14)


def fig_4(g):
    zet_neer(g, HD, [dwars(g.H, 868.5, 1205, 217.4)], lambda q: leuning_a(q, -79.4, 0, n=2))


def fig_5(g):
    H = g.H; X = 244; zet_neer(g, HD, [dwars(H, X, 0, 301)], lambda q: (boeibord(q, -99, 0, 102, [-49.5]), lijst_v(q, [(0, 102), (-99, 102)], KROON_A, zak=.6))); y = lambda x: 563.6-.121*(x-152)
    links = [(215, y(215)+9), (222, y(222)+9), (222, 607), (215, 604)]; rechts = [(266.4, y(266)+9), (273.4, y(273)+9), (273.4, 602), (271, 607), (266.4, 607)]
    kapvoet(g, X, [(222, 598.4), (266, 598.4), (266, 641), (222, 641)], [links, rechts], [(152.4, y(152)+9), (304, y(304)+9), (307, 568), (315, 588), (306, 590.4), (266, 597.8), (222, 598), (216, 600), (212, 604), (208, 600), (203, 604), (196, 604), (186, 597), (178, 590), (170, 586), (166, 590), (160, 592), (152.4, 587)],
            [[(a, y(a)+2.4), (a+18.6, y(a+18.6)+2.4), (a+18.6, y(a+18.6)+8.6), (a, y(a)+8.6)] for a in (152.4+i*19 for i in range(8))], [[(152.4, y(152)), (306, y(306)), (306, y(306)+2), (152.4, y(152)+2)]], [(222.2, 641.4), (265.8, 641.4), (265.4, 680), (258, 678), (252, 682), (246, 688), (241, 680), (234, 683), (228, 679), (222.6, 681)])


@blad(B_156, 'Veranda', (-32, 8), 1541)
def _(b, H):
    g = Gevel(b, H)
    for f, u in ((fig_1, 100), (fig_2, -120), (fig_3, 0), (fig_4, -120), (fig_5, 0)): i = len(b.d); f(g); naar_voren(b, i, u)
