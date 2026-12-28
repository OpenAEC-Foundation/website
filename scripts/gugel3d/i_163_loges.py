"""Gugel, plaat IV.25: loges. Een houten loge met een balkon erboven, van voren en van opzij, en drie kleine houten uitbouwsels
met een plattegrond. De loge van figuur 1 en 2 is naar de doorsneden van de volgende plaat in de diepte uitgewerkt."""
from i_59_verschillende_vloeren import *
from i_78_zichtbare_kappen import balk_78, dwars_78, zijwand_78, draai_78, diep_78, dek_78, rand_78, stang_78, helvlak_78
from i_85_schoorsteenen import romp as romp_85, kern_ as kern_85
from i_12_dakvensters import dakvlak as dakvlak_12
from i_11_kleine_vensters import touw as touw_11

B_163 = '197L'


# ---- bouwstenen voor houten uitbouwsels ----
def st(g, v, a, e, mat=HOUT, gaten=(), klein=.3):
    """Een vol stuk van diepte a (achter) tot e (voor), gemeten vanaf het muurvlak naar de kijker."""
    g.vlak(v, e, -a, mat, gaten, klein)


def om_uit(g, V, P, mat=HOUT, vol=1, zak=3.):
    """Een lijst om de drie vrije zijden van een uitbouwsel; V = [(x, uit), ...] van links naar rechts, P = [(uitsprong, y), ...] van boven naar beneden."""
    romp_85(g, V, P, mat, zak, vol)


def drie(x0, x1, u, a=0.): return [(x0, a), (x0, u), (x1, u), (x1, a)]


def gat_rond(x0, y0, x1, y1, r):
    """Een opening met afgeronde bovenhoeken."""
    return box(x0, y0+r, x1, y1).union(box(x0+r, y0, x1-r, y1)).union(Point(x0+r, y0+r).buffer(r, 4)).union(Point(x1-r, y0+r).buffer(r, 4))


def kruis_163(g, x0, y0, x1, y1, d, a, e, mat=HOUT, vel=.8):
    """Een andreaskruis: de ene schoor loopt door, de andere is er halfhouts overheen gelaten; de kanten zijn afgeschuind."""
    dx, dy = x1-x0, y1-y0; vak = box(x0, y0, x1, y1)
    for k, (p, q) in enumerate((((x0, y0), (x1, y1)), ((x0, y1), (x1, y0)))):
        v = LineString([(p[0]-dx, p[1]-(q[1]-p[1])), (q[0]+dx, q[1]+(q[1]-p[1]))]).buffer(d/2, cap_style=2).intersection(vak); u = LineString([(p[0]-dx, p[1]-(q[1]-p[1])), (q[0]+dx, q[1]+(q[1]-p[1]))]).buffer(d/2-vel, cap_style=2).intersection(vak)
        st(g, v, a, e-vel-(0 if k else .3), mat); st(g, u, a+1, e-(0 if k else .3), mat)


def diamant_163(g, x0, y0, x1, y1, u, h, mat=HOUT): piramide(g, (x0, y0, x1, y1), u, h, mat)


def lood_163(g, v, u, X=(), Y=(), schuin=(), ronds=(), b=.9):
    """Glas in lood in een raam: staande en liggende loden, schuine loden in de band `schuin` = (y0, y1, steek) en ronde ruiten."""
    x0, y0, x1, y1 = v; L = []
    for x in X: L += [LineString([(x, y0), (x, schuin[0])]), LineString([(x, schuin[1]), (x, y1)])] if schuin else [LineString([(x, y0), (x, y1)])]
    L += [LineString([(x0, y), (x1, y)]) for y in (*Y, *(schuin[:2]))]
    if schuin:
        a, e, s = schuin; h = e-a; n = round((x1-x0)/s); s = (x1-x0)/n
        for i in range(-2, n+3): L += [l for k in (1, -1) for l in [LineString([(x0+i*s, a), (x0+i*s+k*h, e)]).intersection(box(x0, a, x1, e))] if l.length > 1]
    loodraam(g, box(*v), L, u, b, ronds, rand=.8, dik=1.2)


_dwars = dwars_78


def dwars_78(g, x0, x1, P, mat=HOUT, om=0):
    """Een doorsnede die langs de muur doorloopt: P = [(y, uit), ...], of met `om` [(uit, y), ...]."""
    _dwars(g, x0, x1, [(y, u) for u, y in P] if om else P, mat)


# ---- figuur 1: de loge met het balkon ----
SC = .402                                                                    # van de doorsneden op plaat 26 naar deze plaat
Y1_ = lambda y: 1110+(y-332)*.408                                            # borstwering
Y3_ = lambda y: 457+(y-717)*.413                                             # leuning van het balkon
C_1 = 498.5
POSTEN = [(262, 286), (486.5, 510.5), (711, 735)]


def pilaster_163(g, x0, x1):
    """Het opgelegde pilastertje op een stijl van de borstwering: kapiteel, blok met diamantkop, hangend blad en voetstuk."""
    w, c = x1-x0, (x0+x1)/2
    dwars_78(g, x0+1, x1-1, [(Y1_(362), 38), (Y1_(362), 46), (Y1_(379), 46), (Y1_(388), 43), (Y1_(393), 42), (Y1_(394), 46), (Y1_(402), 46), (Y1_(403), 42.5), (Y1_(415), 42.5), (Y1_(428), 46), (Y1_(468), 46), (Y1_(468), 38)]); diamant_163(g, x0+4, Y1_(431), x1-4, Y1_(465), 46, 3.4)
    dwars_78(g, x0+2.4, x1-2.4, [(Y1_(468), 37), (Y1_(468), 44.5), (Y1_(600), 41.6), (Y1_(600), 37)])
    g.b.d.append({'g': [[HOUT, 1, round(c-w*.26, 2), round(c+w*.26, 2), [round(v, 2) for y, u in ((Y1_(486), 43), (Y1_(500), 47.8), (Y1_(560), 43.8), (Y1_(572), 41.4)) for v in (-u, g.H-y)]]]}); bol(g, c, Y1_(516), 3.4, 6, 14, hoog=1.8, uit=46.4, punt=1, mat=HOUT)
    dwars_78(g, x0+.6, x1-.6, [(Y1_(600), 38), (Y1_(600), 42), (Y1_(611), 45.6), (Y1_(622), 45.6), (Y1_(623), 46), (Y1_(690), 46), (Y1_(690), 38)]); rand_78(g, box(x0+2.6, Y1_(630), x1-2.6, Y1_(686)), 1.6, 46, 1); diamant_163(g, x0+4.4, Y1_(634), x1-4.4, Y1_(682), 46, 5)


def stijl_163(g, x0, x1):
    """Een hoekstijl van de loge boven het kozijn: schacht met schuine kanten, blad, blok met ovaal en de aanzet van de console."""
    kern_85(g, [(x0, 21), (x0, 45.4), (x0+1.6, 47), (x1-1.6, 47), (x1, 45.4), (x1, 21)], 772, 1110, HOUT); st(g, (x0, 680, x1, 772), 21, 47); blad_163(g, x0, x1)


def blad_163(g, x0, x1):
    """Het snijwerk op een stijl: een blok met een ovaal en een hangend blad."""
    c = (x0+x1)/2; dwars_78(g, x0-2.4, x1+2.4, [(743, 46), (745, 50.4), (766, 50.4), (769, 46)]); schijf_163(g, c, 755.6, 7.4, 4.6, 50.4)
    dwars_78(g, c-9, c+9, [(769, 46), (769, 49.8), (772, 50.2), (774, 48.4), (798, 48.4), (801, 46)])
    for s in (-1, 1): bloemblad(g, c, 795, 19, 9, s*24, 1.8, 48.2, .6, HOUT)
    bloemblad(g, c, 797, 22, 8, 0, 2.4, 48.4, .6, HOUT); g.vlak([(c-8, 801), (c+8, 801), (c+1, 849), (c-1, 849)], 49, -46, HOUT); bloemblad(g, c, 847, 43, 11, 0, 2.2, 49, .5, HOUT, .8)


def schijf_163(g, x, y, rx, ry, u, mat=HOUT):
    e = lambda k: Polygon([(x+rx*k*math.cos(t), y+ry*k*math.sin(t)) for t in (i*math.pi/12 for i in range(24))]); st(g, e(1), u-.5, u+.9, mat); st(g, e(.66), u-.5, u+1.8, mat)


KLOS_163 = [(808, 287), (586, 287), (586, 305), [(592, 312), (601, 313), (604, 319)], (606, 325), (648, 325), [(652, 322), (662, 317), (676, 320), (694, 330), (708, 336)], (738, 336), (738, 372), [(750, 376), (768, 392), (782, 415), (786, 440), (788, 468)], (781, 468), (781, 508), (808, 508)]


def klos_163(g, x, w=20., kort=0):
    """Een console onder de goot: balk met een gezwaaide onderkant, hanger en karbeel; het profiel is dat van fig. 2 op plaat 26."""
    P = [(47-(a-808)*SC, 683+(b-287)*.505) for a, b in omtreklijn(KLOS_163 if not kort else KLOS_163[:7]+[(808, 336)])]; f = lambda a: 47-(a-808)*SC
    dwars_78(g, x-w/2, x+w/2, [(y, u) for u, y in P]); gedraaid(g, x, f(628), [(8, 702.4), (8.6, 703), (8.6, 705), (5, 706.4), (5, 709), (6.4, 710), (6.4, 712.4), [(5, 713), (5, 722), (3.4, 727), (1.6, 729.4)], [(2, 730), (2, 732), (.3, 733.4)]], mat=HOUT)
    return f


def muurstuk_163(g, kort=0):
    """Het muurwerk links van de loge: hoekblokken van witte steen om en om, met daartussen velden baksteen."""
    Z = [(293, 386), (456, 688), (712, 806), (842, 932), (1022, 1110), (1150, 1228)]; h = 13.32; rand = []
    for j in range(73):
        y = 280.4+j*h; e = min(y+h, 1250.4); rood = any(a <= y+h/2 <= b for a, b in Z); t = (j//3) % 2; b0 = 200 if t else 216; l = max(142+[6, 0, 9, 3][j % 4], kort if y < 336 else 0)
        if 386 < y+h/2 < 456 or y+h/2 > 1250: rand.append(box(137, y, 262, e)); continue
        X = [b0+(262-b0)*k/2 for k in range(3)] if (j % 2) else [b0, b0+(262-b0)*.72, 262]
        if not rood: X = [l]+[l+(b0-l)*k/2 for k in (1,)]+X
        for a, c in zip(X, X[1:]): g.vlak((a+.7, y+.7, c-(.7 if c < 262 else 0), e-.7), 0, 34)
        if rood: g.baksteen((l, y, b0, e), 2, 25, voeg=1., diep=34, uit=-.8)
        g.vlak((l+1, y, 261, e), -1.6, 33, MORTEL)
    dwars_78(g, 137, 262, [(386, -30), (386, 7), (398, 7), (400, 3), (403, 3), (404, -30)], N)
    for a, b, x0, x1 in ((404, 414.6, 137, 180), (416.4, 428, 137, 180), (404, 414.6, 180, 198), (415.6, 428, 180, 198), (404, 428, 198, 217), (404, 428, 217, 262), (429, 456, 137, 198), (429, 441.6, 198, 217), (429, 441.6, 217, 262), (442.6, 456, 198, 262)): g.vlak((x0+.6, a, x1-.6, b), 4 if x0 == 180 else 0, 34)
    g.vlak((138, 404, 261, 456), -2, 33, MORTEL)
    dwars_78(g, 137, 262, [(1250, -30), (1250, 2), (1256, 5), (1262, 5), (1266, 1), (1272, 0), (1272, -30)], N)
    for j, (a, b) in enumerate(((1272, 1284.5), (1284.5, 1298), (1298, 1311), (1311, 1324))): X = [137, 170, 214, 262] if j % 2 else [137, 190, 236, 262]; [g.vlak((p+.7, a+.7, q-.7, b-.7), 0, 34) for p, q in zip(X, X[1:])]
    dwars_78(g, 137, 262, [(1324, -30), (1324, 6), (1329, 6), (1329, -30)], N); g.tanden(140, 260, 1329, 1341, 6, 2, 3, .5); g.vlak((137, 1329, 262, 1345), 0, 34); dwars_78(g, 137, 262, [(1345, -30), (1345, 8), (1351, 8), (1366, 0), (1366, -30)], N)
    g.vlak((138, 1272, 261, 1326), -2, 33, MORTEL)


def balkon_163(g):
    """De terugliggende loggia achter het balkon: zijwang, achterwand met een venster en een stijl die het dak erboven draagt."""
    D = -118
    for j in range(1, 21): y = 280.4+j*13.32; X = [-34, -76, D-10] if j % 2 else [-34, -58, -98, D-10]; [st(g, (246, y+.6, 262, y+12.7), b+.6, a-.6, N) for a, b in zip(X, X[1:])]
    st(g, (247.4, 294.6, 260.8, 558.6), D-8.6, -35, MORTEL); st(g, (260.8, 294.6, 263.4, 546.6), D-8.6, D-1, MORTEL)
    g.blokken((262, 293.7, C_1, 547), 19, 48, gaten=[(438, 200, 560, 388)], uit=D, diep=130, voeg=1.2, buiten=(262, 293.7, C_1, 547)); st(g, (428, 293.7, 438, 388), D-6, D+3, N); st(g, (430, 388, C_1, 396), D-4, D+6, N)
    st(g, (262, 548, C_1, 553), D, 0, HOUT)


def balustrade_163(g):
    """De linker helft van de balustrade, naar de doorsnede van fig. 3 op plaat 26."""
    f = lambda a: 26-(a-541)*SC; a0, a1 = 262, C_1
    dwars_78(g, a0-3, a1, [(389, f(645)), (389, f(552)), (391, f(543)), (396, f(541)), (400, f(545)), (401, f(555)), (398, f(560)), (402, f(565)), (402, f(645))]); dwars_78(g, a0+22, a1, [(402, f(634)), (402, f(577)), (408, f(578)), (408, f(588)), (412, f(598)), (412, f(634))]); st(g, (a0+20, 412, a1, 422), f(627), f(606))
    st(g, (a0+20, 444, a1, 457), f(627), f(600)); st(g, (a0+20, 519, a1, 537), f(627), f(595)); dwars_78(g, a0-4, a1, [(547, f(653)), (547, f(560)), (548, f(542)), (552, f(535)), (558, f(537)), (561, f(545)), (561, f(653))])
    for x0, x1 in ((262, 286), (487, 510)):
        if x0 > a1: continue
        c = (x0+x1)/2; st(g, (x0+1, 402, x1-1, 547), f(635), f(590)); dwars_78(g, x0+1.4, x1-1.4, [(402, 5), (402, 15.4), (409, 15.4), (412, 12.6), (416, 12), (416, 14), (420, 14), (420, 12), (426, 15.4), (443, 15.4), (443, 5)]); diamant_163(g, x0+4, 427, x1-4, 441, 15.4, 3)
        dwars_78(g, x0+3, x1-3, [(443, 5), (443, 14), (510, 9.4), (512, 13), (518, 14), (519, 15.4), (547, 15.4), (547, 5)]); dwars_78(g, c-5.4, c+5.4, [(450, 12), (456, 17.6), (484, 12.6), (488, 10)]); rand_78(g, box(x0+2.4, 521, x1-2.4, 545), 1.8, 15.4, 1.2); diamant_163(g, x0+4.6, 523.4, x1-4.6, 542.6, 15.4, 5)
        doos(g, x0, x1, -11.4, 14, 389, 'r5+3 r1+1 h7-6 r4', HOUT); st(g, (x0+6, 367.9, x1-6, 372.6), -9, 7); piramide_163(g, x0+6, x1-6, 7, -9, 368, 361)
    for x in (304, 358, 412, 466):
        dwars_78(g, x-6, x+6, [(412, 2), (412, 10), (417, 10), (419, 7), (422, 7), (426, 9.6), (436, 7), (452, 3.4), (455, 2)]); bol(g, x, 432, 3.6, 12, 18, hoog=1.8, uit=7, mat=HOUT); st(g, (x-4.4, 422, x+4.4, 444), f(627), f(606))
        q = lambda r: r*SC*1.06; gedraaid(g, x, f(611), [(q(16), 457), (q(16), 460), (q(9), 462), (q(9), 466), [(q(12), 468.6), (q(16.6), 472), (q(16), 478)], (q(16), 479.6), (q(13), 481), [(q(13.6), 482), (q(12.6), 492), (q(9.6), 503)], (q(11), 504), ('t', 505, 511, q(16)), (q(12), 512), ('t', 513, 518.6, q(16))], mat=HOUT)
        gedraaid(g, x, f(611), [(6, 537), (5.4, 538.6), (3.2, 541), (2.6, 544.6)], mat=HOUT); st(g, (x-7, 519.6, x+7, 536.4), f(600), f(590))
    for x in (331, 385, 439): gedraaid(g, x, f(611), [(4.6, 457), (4.6, 460), (2.6, 462), (2.6, 465)], mat=HOUT); touw_11(g, [(x, 505), (x, 464)], 3., 7., f(611), HOUT); gedraaid(g, x, f(611), [(2.6, 504), (3, 508), (4.6, 512), (4.2, 516), (5, 519)], mat=HOUT)
    for x in (331, 385, 439): st(g, box(x-23, 422, x+23, 444), f(622), f(610), HOUT, [gat_rond(x-17, 424, x+17, 441, 6)]); [st(g, (x-20, y, x+20, y+2.6), f(600), f(590)) for y in (523, 531)]


def kleur_163(L, mat):
    """Zet wat van natuursteen is om in een ander materiaal."""
    for u in L:
        if isinstance(u, dict): kleur_163(u['g'], mat)
        elif u[0] == N: u[0] = mat


def piramide_163(g, x0, x1, u1, u0, y0, y1, mat=HOUT):
    """Een tentdakje op het vierkant x0..x1, u0..u1 van hoogte y0 tot de punt op y1."""
    i = len(g.b.d); dakje(g, x0, x1, -u1, -u0, y0, 'r.1', y0-y1); kleur_163(g.b.d[i:], mat)


def dak_163(g, half=0):
    """Het schilddak tegen de muur, met leien, goot en betimmerde onderkant; `half` houdt op bij het midden."""
    T, E = 16., 154.; X1, X2 = (C_1, C_1) if half else (790, 607)
    dakvlak_12(g, [(207, E, 655), (X1, E, 655), (X2, T, 561), (390, T, 561)], 2.2, HOUT, (21, 16.6, 'recht'))
    for s in (0, 1)[:2-half]: X = lambda x: x if not s else 997-x; Q = [(X(207), 0, 655), (X(207), E, 655), (X(390), T, 561), (X(390), 0, 561)]; dakvlak_12(g, Q if not s else Q[::-1], 2.2, HOUT, (21, 14.4, 'recht')); stang_78(g, (X(206), E+1, 654), (X(390), T, 559.6), 1.5, LOOD)
    om_uit(g, [(215, 0), (215, 146), (C_1, 146)] if half else drie(215, 782, 146), [(8, 655), (8.6, 658), (8, 661), [(6.4, 663), (4, 667), (1.6, 670)], (0, 670.6), (0, 679), (-4, 679)], HOUT, 0); st(g, (217, 672, C_1 if half else 780, 682), 0, 142)
    st(g, (300, 561, C_1 if half else 700, 566), 0, 18, LOOD)


def borstwering_163(g, X0, X1):
    """Een vak onder het kozijn: beschot met loofwerk, een middenstijltje en twee andreaskruisen."""
    m = (X0+X1)/2; st(g, (X0-2, 1118, X1+2, 1258), 21, 26.4); dwars_78(g, X0-1, X1+1, [(1118, 25), (1118, 44), (1124, 43), (1128, 38), (1134, 37), (1137, 33), (1140, 25)]); dwars_78(g, X0-1, X1+1, [(1250, 25), (1252, 40), (1257, 41), (1257, 25)])
    st(g, (m-8.6, 1138, m+8.6, 1251), 26, 38); st(g, (m-6.6, 1139, m+6.6, 1250.6), 37, 40); rand_78(g, box(m-4.4, 1181, m+4.4, 1197), 1.5, 40, 1.6); knoop = Point(m, 1241).buffer(4.6, 6); st(g, knoop.difference(Point(m, 1241).buffer(2.4, 5)), 39, 41.6)
    for a, b in ((X0, m-8.6), (m+8.6, X1)):
        kruis_163(g, a, 1139, b, 1251, 15, 26, 38.4); c, y = (a+b)/2, 1195
        for h, dx, dy in ((0, 0, -20), (180, 0, 20), (90, 20, 0), (-90, -20, 0)):
            for t, l in ((0, 27), (-38, 21), (38, 21)): bloemblad(g, c+dx*.8, y+dy*1.15, l*(1 if dy else .8), 10, h+t, 2.6, 26.4, .4, HOUT, .6)


def ramen_163(g, x0, x1):
    """Een vak van twee ramen met bovenlichten tussen twee stijlen."""
    m = (x0+x1)/2; A = 28.; c = [(x0+9, m-5.6), (m+5.6, x1-11)]
    dwars_78(g, x0-1, x1+1, [(682, 24), (682, 44), (699, 43), (700, 45.6), (703, 45.6), (704, 42), (712, 40), (714, 24)]); dwars_78(g, x0, x1, [(804, 22), (804, 40), (806, 42.4), (809, 42.4), (811, 39.4), (815, 39.4), (816, 36), (823, 36), (824, 38.6), (828, 38.6), (830, 36), (831, 22)])
    n = 18; [st(g, (a, 816.6, a+5.4, 822.4), 35, 38.8) for a in (x0+8+(x1-x0-17)*i/n for i in range(n))]
    dwars_78(g, x0, x1, [(1092, 22), (1092, 36), (1098, 40), (1100, 45), (1103, 46), (1108, 46.4), (1110, 46.4), (1110, 22)])
    kern_85(g, [(m-8, 22), (m-8, 34), (m-4, 38), (m+4, 38), (m+8, 34), (m+8, 22)], 831, 1092, HOUT); st(g, (m-5.6, 712, m+5.6, 805), 22, 35)
    for a, b in ((x0, c[0][0]), (c[1][1], x1)): st(g, (a, 712, b, 1092), 22, 34)
    for a, b in c:
        a2, b2 = a+(2 if a < m else 3), b-(3 if b < m else 0); w = b-a
        lood_163(g, (a, 714, b, 804), A, [a+w*.24, a+w*.5, a+w*.76], [738, 757, 777], ronds=[(a+w*.5, 757, 12.6, 'v')], schuin=(714, 734, 27))
        for y0, y1 in ((831, 951), (961, 1092)): lood_163(g, (a2, y0, b2, y1), A, [a2+w*.25, a2+w*.5, a2+w*.74], [y0+(y1-y0)*q for q in (.45, .62, .8)], (y0+9, y0+38, 28), [((a2+b2)/2, y0+(y1-y0)*.62, 12, 'v')])
        st(g, (a, 951, b, 961), 22, 34)


def onder_163(g, half=0):
    """De vloerbalken en het bakje onder de loge, met de natuurstenen consoles: naar fig. 1 op plaat 26."""
    x0, x1 = 262, C_1 if half else 735; r = 0 if half else 2; om_uit(g, [(x0, 0), (x0, 47), (x1, 47)] if half else drie(x0, x1, 47), [(26, 1257), (31, 1260), (31, 1264), (28, 1267), (23, 1268), (20, 1273), (15, 1281), (12, 1282), (0, 1282.4), (-4, 1282.6)], HOUT, 0, 6)
    st(g, (x0+2, 1260, x1-r, 1290), -26, 46); st(g, (x0+4, 1290, x1-2*r, 1310), 9, 15); st(g, (x0+4, 1306, x1-2*r, 1311), -26, 9); st(g, (x0-2, 1256, x1+r, 1260), -30, 60)
    for c in (274, 386.6, C_1, 610.4, 723)[:2 if half else 5]:
        dwars_78(g, c-11, c+11, [(1282, -26), (1282, 47), (1295, 47), (1310.6, 33), (1310.6, -26)]); st(g, (c-11.8, 1296, c-8, 1303), 28, 34)
        dwars_78(g, c-10, c+10, omtreklijn([(-26, 1311), (12, 1311), (12, 1322), [(10, 1323), (8, 1330), (1, 1336), (-4, 1337), (-8, 1334), (-10, 1331)], (-13, 1331), (-15, 1338), (-26, 1338)]), N, 1)
    g.blokken((262, 1298, x1, 1366), 5, 48, uit=-26, diep=40, buiten=(262, 1298, x1, 1366)); dwars_78(g, 262, x1, [(1346, -30), (1346, -20), (1351, -20), (1356, -26), (1356, -30)], N)
    [st(g, (x, 1272, x+6, 1366), -44, -1, N) for x in (256, 735)[:2-half]]


def zijde_163(g):
    """De linker zijkant van de loge: raam en borstwering tussen de hoekstijl en de muur."""
    def doe(h=g):
        for y0, y1 in ((714, 804), (831, 951), (961, 1092)): h.vlak((29, y0, 45, y1), -3, 4.4, GLAS); [h.vlak((29, y0+(y1-y0)*k/4-.4, 45, y0+(y1-y0)*k/4+.4), -2.4, 3.4, LOOD, klein=.1) for k in (1, 2, 3)]; h.vlak((36.6, y0, 37.4, y1), -2.4, 3.4, LOOD, klein=.1)
        h.vlak((26, 682, 47, 1110), 0, 5, HOUT, [(29, 714, 45, 804), (29, 831, 45, 951), (29, 961, 45, 1092)]); h.vlak((26, 1110, 47, 1257), -1, 5, HOUT); rand_78(h, box(27, 1142, 46, 1250), 2, -1, 2)
    zijwand_78(g, 263, 47, -1, doe); zijwand_78(g, 262+46.4, 47, -1, lambda: blad_163(g, 2, 24)); zijwand_78(g, 258+46, 39, -1, lambda: pilaster_163(g, 0, 18))


def helft_163(g):
    """De linker helft van de loge met het balkon; de andere helft is het spiegelbeeld."""
    balkon_163(g); balustrade_163(g); stijl_163(g, *POSTEN[0]); pilaster_163(g, *POSTEN[0]); st(g, (262, 1110, 286, 1257), 21, 38); zijde_163(g); borstwering_163(g, 286, 486.5); ramen_163(g, 286, 486.5)
    klos_163(g, 274); klos_163(g, 349, kort=1); klos_163(g, 424, kort=1); zij_klos_163(g)
    dwars_78(g, 262, 286, [(561, 0), (561, 15), (580, 15), (584, 10), (596, 9), (640, 9), (640, 0)]); g.krul(273, 571, 8.6, 15, 1.6, 1, 90, HOUT); g.krul(276, 588, 5, 11, 1.4, -1, 90, HOUT); st(g, (286, 561, C_1, 572), -4, 9)
    for x in (300, 326, 352): st(g, (x-3, 572, x+3, 640), -8, 2)
    st(g, (286, 572, C_1, 640), -12, -8, WIT)
    kern_85(g, [(264, -33), (264, -19.4), (267, -16.4), (281, -16.4), (284, -19.4), (284, -33)], 281, 547.6, HOUT); [st(g, (x, 284, x+1.4, 386), -16.8, -15.6) for x in (268.6, 273.3, 278)]


BANK_163 = [(16, 1109), (20, 1111), (20, 1116), (17, 1119), (14, 1117), (13, 1121), (4, 1122), (-4, 1122)]


def balk_mid_163(g):
    """De middenpost van de balustrade met zijn dekstuk."""
    f = lambda a: 26-(a-541)*SC; x0, x1 = 487, 510; st(g, (x0+1, 402, x1-1, 547), f(635), f(590)); c = C_1
    dwars_78(g, x0+1.4, x1-1.4, [(402, 5), (402, 15.4), (409, 15.4), (412, 12.6), (416, 12), (416, 14), (420, 14), (420, 12), (426, 15.4), (443, 15.4), (443, 5)]); diamant_163(g, x0+4, 427, x1-4, 441, 15.4, 3); dwars_78(g, x0+3, x1-3, [(443, 5), (443, 14), (510, 9.4), (512, 13), (518, 14), (519, 15.4), (547, 15.4), (547, 5)])
    dwars_78(g, c-5.4, c+5.4, [(450, 12), (456, 17.6), (484, 12.6), (488, 10)]); rand_78(g, box(x0+2.4, 521, x1-2.4, 545), 1.8, 15.4, 1.2); diamant_163(g, x0+4.6, 523.4, x1-4.6, 542.6, 15.4, 5); doos(g, x0, x1, -11.4, 14, 389, 'r5+3 r1+1 h7-6 r4', HOUT); st(g, (x0+6, 367.9, x1-6, 372.6), -9, 7); piramide_163(g, x0+6, x1-6, 7, -9, 368, 361)


def zij_klos_163(g):
    """De console op de zijkant, onder het korte overstek van het dak: zoals het silhouet links op de plaat."""
    P = [(262, 683), (222, 683), [(224, 688), (232, 694), (240, 700)], (242, 708), [(246, 710), (252, 720), (257, 733), (258, 744)], (262, 744)]; st(g, omtreklijn(P), 25, 43)


def fig_1(g):
    muurstuk_163(g); i = len(g.b.d); muurstuk_163(g, 184); s = g.b.d[i:]; del g.b.d[i:]; [g.b.d.append({'g': u['g'] if isinstance(u, dict) and 'm' not in u else [u], 'm': [-1, 0, 0, 997, 0, 1, 0, 0, 0, 0, 1, 0]}) for u in s]
    beide(g, C_1, lambda: helft_163(g)); stijl_163(g, *POSTEN[1]); pilaster_163(g, *POSTEN[1]); st(g, (POSTEN[1][0], 1110, POSTEN[1][1], 1257), 21, 38); klos_163(g, C_1); balk_mid_163(g); dak_163(g); onder_163(g)
    om_uit(g, drie(262, 735, 38), BANK_163, HOUT, 1, 6); lood_163(g, (438, 294, 559, 386), -120, [], [], (294, 385, 30))


def fig_2(g):
    """Het zijaanzicht: de halve loge van figuur 1, een kwartslag gedraaid en in het midden doorgesneden."""
    def doe():
        helft_163(g); dak_163(g, 1); onder_163(g, 1); om_uit(g, [(262, 0), (262, 38), (C_1, 38)], BANK_163, HOUT, 1, 6)
        for j in range(76): y = 293.6+j*13.32; X = (0, -13, -40) if j % 2 else (0, -26, -40); y < 1296 and [st(g, (248, y+.6, 262, y+12.7), b+.6, a-.4*(a < 0), N) for a, b in zip(X, X[1:])]
    draai_78(g, [0, 1, 0, 986, 1, 0, 0, -262, 0, 0, 1, 0], doe)


# ---- figuur 2a en 2b: de kleine loge met schuine hoeken ----
def fig_2a(g):
    """De plattegrond, als een laag model in het vlak van de plaat: links de ondervloer met zijn regels, rechts de ramen."""
    for x0, x1 in ((88, 122), (238, 260)): g.baksteen((x0, 112, x1, 130), 4, 9, uit=22, diep=0, voeg=.7)
    st(g, (107, 130, 253, 178), 0, 3); [st(g, (107, y, 253, y+.5), 2.6, 3.3, NOTEN, klein=.1) for y in range(136, 178, 6)]
    st(g, (111, 131, 118, 169), 3, 9); st(g, (241, 143, 247, 169), 3, 5); st(g, (111, 169, 247, 176), 3, 9)
    for s in (1, -1):
        X = lambda x: x if s > 0 else 361-x; w = LineString([(X(117), 134), (X(152), 170)]); st(g, w.buffer(2.8 if s > 0 else 2.4, cap_style=2), 3, 13); st(g, w.buffer(.6, cap_style=2), 13, 23, GLAS); [st(g, Point(*p).buffer(3.4, 2), 3, 25) for p in w.coords]
    st(g, (152, 169.6, 209, 175.4), 9, 13); st(g, (154, 171.8, 207, 173.2), 13, 23, GLAS); [st(g, (x-1.5, 170.4, x+1.5, 174.6), 13, 24) for x in (171, 190)]


def vlakjes_163(g, x0, x1, y0, y1, n, u, d=1.):
    """Een rij panelen met een verhoogd ruitje."""
    w = (x1-x0)/n
    for i in range(n): a = x0+i*w; rand_78(g, box(a+.8, y0, a+w-.8, y1), 1., u, d); diamant_163(g, a+2.8, y0+2.2, a+w-2.8, y1-2.2, u, 1.6)


def zijden_163(V):
    """De rechte stukken van een gebroken gevellijn: (x, uit) van begin en eind, de lengte en de matrix die er een vlak op zet."""
    for (a, u), (b, v) in zip(V, V[1:]): l = math.hypot(b-a, v-u); c, s = (b-a)/l, (v-u)/l; yield l, [c, s, 0, a, -s, c, 0, -u, 0, 0, 1, 0]


def fig_2b(g):
    """De kleine loge: vloer en dak zijn rechthoekig, de wand heeft twee schuine hoeken."""
    c, U = 338., 32.; V = [(292, 0), (317, 28), (359, 28), (384, 0)]; R = drie(290, 386, U)
    st(g, (270, 130, 406, 279), -10, 0, WIT); [dwars_78(g, 268, 409, [(a, -4), (a, 3), (b-1, 3), (b, 1), (b, -4)], N) for a, b in ((133, 139), (220, 225), (241, 249))]
    om_uit(g, R, [(0, 240), (2, 241), (2, 244), (0, 246), (-1, 249), (-1, 255)], HOUT); [st(g, (x-1.6, 249, x+1.6, 254.6), 31, 34) for x in range(294, 386, 8)]
    for x in (294.4, 318, 358, 383): dwars_78(g, x-3, x+3, [(255, 0), (255, 29), (260, 29), (262, 25), (270, 12), (276, 7), (279, 5), (279, 0)])
    om_uit(g, V, [(0, 225), (0, 240)], HOUT, 1, 2); om_uit(g, V, [(2, 219), (3, 220), (3, 224), (0, 226)], HOUT); om_uit(g, V, [(1, 156), (2, 157), (2, 160), (0, 162)], HOUT); om_uit(g, V, [(0, 139), (0, 157)], HOUT, 1, 2)
    for i, (l, m) in enumerate(zijden_163(V)):
        def zij(l=l, i=i):
            n = 3 if i == 1 else 2; vlakjes_163(g, 2, l-2, 228, 238.6, n, 0); vlakjes_163(g, 2, l-2, 142, 154, n, 0); X = [3, *[3+(l-6)*k/n for k in range(1, n)], l-3]
            st(g, (0, 160, l, 220), -4.4, 0, HOUT, [(a+1, b0, b-1, b1) for a, b in zip(X, X[1:]) for b0, b1 in ((162.6, 168), (171, 213))]); st(g, (1, 161, l-1, 214), -3.4, -2.4, GLAS)
        draai_78(g, m, zij)
    for x, u in V[1:3]: kern_85(g, Point(x, u-.6).buffer(3.6, 2), 139, 240, HOUT)
    for x in (292, 384): kern_85(g, [(x-2.6, 0), (x-2.6, 4), (x+2.6, 4), (x+2.6, 0)], 139, 240, HOUT); st(g, omtreklijn([(x-2, 156), (x+2, 156), (x+2, 139), (x-2, 139)]), 4, 25)
    om_uit(g, R, [(1, 133), (3, 134), (3, 137), (0, 139), (0, 141)], HOUT); D = lambda x, o=0.: 117.4+abs(x-c)*.155+o; st(g, [(290, 134), (290, D(290)+3), (c, 119), (386, D(386)+3), (386, 134)], 0, 28); [st(g, (x-1.3, D(x)+4, x+1.3, 133), 27, 30.4) for x in range(293, 385, 5)]
    for s in (-1, 1): P = [(c, 40, D(c)-3), (c+s*66, 40, D(c+66)-3), (c+s*66, 0, D(c+66)-3), (c, 0, D(c)-3)]; dakvlak_12(g, P if s < 0 else P[::-1], 3, HOUT, (6, 6, 'recht')); st(g, [(c, D(c)-3.4), (c+s*66, D(c+66)-3.4), (c+s*66, D(c+66)+2), (c, D(c)+2)], 36, 41); g.krul(c+s*66, D(c+66)-1.6, 5, 40, 1.6, -s, 90, HOUT)
    st(g, Polygon([(c-22, 113.6), (c-16, 108), (c-9, 107), (c-5, 101), (c, 96.6), (c+5, 101), (c+9, 107), (c+16, 108), (c+22, 113.6), (c, 111)]).buffer(.3), 37.6, 40.4); [bloemblad(g, c, 113, 14, 5, a, 1.6, 40.4, .4, HOUT) for a in (0, -50, 50)]; [g.krul(c+s*13, 110, 3.6, 40, 1.4, s, 90, HOUT) for s in (-1, 1)]


# ---- figuur 3 en 4: overdekte balkons ----
def muur_163(g, x0, x1, y0, y1, gaten, banden=(), laag=3.3):
    """Een stuk baksteenmuur met doorlopende lijsten van natuursteen."""
    v = box(x0, y0, x1, y1); L = [y0, *[y for b in banden for y in b], y1]
    for a, b in zip(L[::2], L[1::2]): b-a > 2 and g.baksteen((x0, a, x1, b), max(1, round((b-a)/laag)), 9.4, gaten=gaten, voeg=.6, diep=14)
    for a, b in banden:
        for d in delen(box(x0, a, x1, b).difference(unary_union([box(*q) for q in gaten]))): dwars_78(g, d.bounds[0], d.bounds[2], [(a, -14), (a, 2), (b-1.4, 2), (b, .6), (b, -14)], N)


def fig_3(g):
    """Een balkon onder een zadeldakje, op drie consoles."""
    c, U = 656., 44.; muur_163(g, 582, 732, 105, 246, [(634, 144, 676, 216)], [(143, 147), (178, 184), (215, 221), (239, 246)]); g.baksteen((608, 246, 704, 292), 14, 9.4, voeg=.6, diep=14)
    st(g, (634, 144, 676, 216), -8, 3, HOUT, [(638, 149, 672, 214)]); st(g, (638, 149, 672, 214), -6, -5, GLAS); [st(g, q, -5, -2) for q in ((654, 149, 656, 214), (638, 168, 672, 170))]
    om_uit(g, drie(611, 700, U), [(1, 239), (2, 240), (2, 243), (0, 245), (-1, 246), (-1, 251), (2, 253), (2, 255), (0, 256)], HOUT); [st(g, (x-2.4, 246.6, x+2.4, 250.6), U-1.4, U+1.6) for x in range(616, 700, 10)]
    for s in (-1, 1): st(g, [(c+s*44, 244), (c+s*62, 244), (c+s*62, 254), (c+s*50, 255), (c+s*46, 259), (c+s*44, 259)], 4, 12)
    for x in (616, c, 695): dwars_78(g, x-3.4, x+3.4, omtreklijn([(0, 255), (U-2, 255), (U-2, 261), [(U-6, 263), (U-18, 268), (U-28, 277), (U-32, 288)], (6, 289), (6, 293), (0, 293)]), HOUT, 1); st(g, (x-4, 286, x+4, 294), 0, 14)
    def hek(h, l, n):
        for a, b in ((0, 3.6), (22, 25)): st(g, (0, 215+a, l, 215+b), -3, .6)
        X = [3.4+(l-6.8)*k/n for k in range(n+1)]
        for a, b in zip(X, X[1:]): st(g, (a, 218, b, 238), -2, -1); kruis_163(g, a+1, 219, b-1, 237, 3, -1.2, .2, vel=.3)
    draai_78(g, [1, 0, 0, 612.6, 0, 1, 0, -U, 0, 0, 1, 0], lambda: hek(g, 86, 2)); st(g, (652.6, 214, 659.4, 240), U-4, U+1.4)
    for x, k in ((612.6, -1), (698.6, 1)): zijwand_78(g, x, U, k, lambda: hek(g, U, 1))
    for x in (616.2, 694.8): afgekant_(g, x-3.4, x+3.4, -U-.6, -U+6, 134, 240, 1.2, HOUT); [doos(g, x-3.6, x+3.6, -U-.8, -U+6.2, y, 'r1.6+1 r1.6', HOUT) for y in (172, 194, 215)]; st(g, (x-3, 134, x+3, 215), 0, 3)
    D = lambda x: 111.6+abs(x-c)*.29; st(g, (611, 134, 700, 139), U-6, U); [st(g, (x-3, 134, x+3, 139), 0, U) for x in (615, 696)]
    for s in (-1, 1): st(g, omtreklijn([(c+s*36, 139), (c+s*36, 156), [(c+s*32, 150), (c+s*24, 144), (c+s*8, 140), (c, 140)], (c, 139)]), U-4.4, U-1.6); balk_78(g, (c+s*40, 133), (c+s*4, 118), 4, U-1, U-5)
    st(g, [(c-3, 114), (c+3, 114), (c+3, 139), (c-3, 139)], U-5, U-.6)
    for s in (-1, 1): P = [(c, U+12, D(c)-2), (c+s*63, U+12, D(c+63)-2), (c+s*63, 0, D(c+63)-2), (c, 0, D(c)-2)]; dakvlak_12(g, P if s < 0 else P[::-1], 2.4, HOUT, (6, 6.6, 'recht')); st(g, [(c, D(c)-2.4), (c+s*63, D(c+63)-2.4), (c+s*63, D(c+63)+4), (c+s*58, D(c+58)+2.6), (c, D(c)+3)], U+9, U+13); [balk_78(g, (c, D(c)+3.6), (c+s*58, D(c+58)+3.6), 3, u, u-3) for u in (4, U)]
    st(g, omtreklijn([(c-8, 112), [(c-7, 107), (c-3, 104), (c, 97), (c+3, 104), (c+7, 107)], (c+8, 112)]), U+10, U+12.6); bloemblad(g, c, 112, 12, 5, 0, 1.6, U+12.6, .4, HOUT)


def fig_4(g):
    """Een balkon op vier stijlen onder een schilddakje, boven een venster."""
    c, U = 894.6, 40.; P4 = [830, 852.6, 936.6, 959.2]; muur_163(g, 797, 984, 132, 274, [(860, 140, 929, 262)], [(258, 262), (268, 274)]); g.baksteen((822, 274, 967, 333), 18, 9.4, gaten=[(860, 279, 927, 333)], voeg=.6, diep=14)
    st(g, (860, 140, 929, 262), -8, 2, HOUT, [(864, 146, 891, 209), (898, 146, 925, 209)]); st(g, (864, 214, 925, 258), 1, 2.6); [(st(g, (a, 146, a+27, 209), -6, -5, GLAS), st(g, (a, 180, a+27, 182), -5, -2)) for a in (864, 898)]
    st(g, (860, 278, 927, 294), -8, 4, N, [(864, 281, 923, 291)]); st(g, (863, 280, 924, 292), -7, 0, HOUT); dwars_78(g, 857, 930, [(294, -8), (294, 6), (298, 6), (301, 2), (301, -8)], N); st(g, (860, 301, 927, 333), -8, -2, HOUT, [(864, 304, 892, 333), (895, 304, 923, 333)]); st(g, (862, 303, 925, 333), -7, -6, GLAS)
    om_uit(g, drie(822, 967, U), [(0, 258), (2, 259), (3, 262), (1, 264), (0, 268), (0, 272), (-2, 274)], HOUT); T = (853, 936); E = (817, 973)
    for x in P4:
        kern_85(g, [(x-3.6, U-8), (x-3.6, U), (x+3.6, U), (x+3.6, U-8)], 136, 259, HOUT); [doos(g, x-3.6, x+3.6, -U, -U+8, y, 'r1+1.2 r6 r1-1.2', HOUT) for y in (160.6, 187, 207.6)]
        dwars_78(g, x-3.6, x+3.6, omtreklijn([(0, 273), (U-1, 273), (U-1, 279), [(U-4, 281), (U-12, 285), (U-17, 291)], (U-20, 292), [(U-21, 296), (U-26, 303), (9, 307)], (9, 315), (0, 315)]), HOUT, 1)
    def hek(l, n):
        for a, e in ((209.6, 213.4), (222.6, 226), (246, 249.4)): st(g, (0, a, l, e), -4, 0)
        w = l/n; m = max(1, n//2); [gedraaid(g, w*(i+.5), -2, [(1.8, 226), (1.8, 228), (1, 229), [(1.2, 230), (2.2, 236), (1.2, 243)], (1.8, 244), (1.8, 246)], mat=HOUT) for i in range(n)]; [st(g, (l*(i+.5)/m-2, 213, l*(i+.5)/m+2, 223), -3.4, -.6) for i in range(m)]
        st(g, (0, 250, l, 258), -3, -1.6); vlakjes_163(g, 1, l-1, 250.4, 257.6, m, -1.6, .8)
    for a, b, n in ((834, 849, 2), (856, 933, 7), (940.4, 955.4, 2)): draai_78(g, [1, 0, 0, a, 0, 1, 0, -U+2, 0, 0, 1, 0], lambda: hek(b-a, n))
    for x, k in ((827, -1), (962.4, 1)): zijwand_78(g, x, U-8, k, lambda: hek(U-8, 3))
    st(g, (824, 132, 965, 137), U-8, U); [dwars_78(g, x-3.6, x+3.6, [(132, 0), (132, U), (137, U), (137, 0)]) for x in (830, 959.2)]
    for a, b, h in ((834, 849, 8), (856, 933, 12), (940.4, 955.4, 8)): st(g, box(a, 137, b, 137+h+3).difference(Polygon([(a+(b-a)*(.5-.5*math.cos(t)), 137+h+3-(h)*math.sin(t)**(.5 if b-a > 40 else 1)) for t in (math.pi*k/16 for k in range(17))]).buffer(0)), U-5, U-2)
    dakvlak_12(g, [(E[0], U+11, 129), (E[1], U+11, 129), (T[1], 10, 109), (T[0], 10, 109)], 2, HOUT, (12, 7.4, 'recht'))
    for s in (0, 1): Q = [(E[s], 0, 129), (E[s], U+11, 129), (T[s], 10, 109), (T[s], 0, 109)]; dakvlak_12(g, Q if not s else Q[::-1], 2, HOUT, (12, 7.4, 'recht')); stang_78(g, (E[s], U+11, 128.6), (T[s], 10, 108), .9, LOOD)
    st(g, (T[0], 108, T[1], 111), 0, 11, LOOD); om_uit(g, drie(E[0]+4, E[1]-4, U+7), [(4, 129), (4, 131), (0, 133)], HOUT, 1)


@blad(B_163, 'Loges', (-28, 12), 1578)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_2a, fig_2b, fig_3, fig_4): f(g)
