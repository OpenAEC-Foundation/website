"""Gugel, plaat II.27: wandverdeelingen. Vierentwintig binnenwanden in marmer, stuc en bergsteen: portalen, gangen, vestibulen en de zalen van Schinkel, Klenze en het Nieuwe Museum."""
from i_81_wandverdeelingen import *

B_82 = '116L'
GR_, GL, RD, GN, ZW_ = GRIJSMARMER, GEELMARMER, ROODMARMER, GROENMARMER, ZWARTMARMER


# ---- Delen die op deze plaat telkens terugkomen ----
def steen_82(g, x0, x1, Y, V, U=0, mat=MARMER, hoog=.7, open_=None):
    """Blokwerk of platen met een smalle voeg: Y zijn de liggende voegen, V per laag de staande."""
    for i, (a, b) in enumerate(zip(Y, Y[1:])):
        X = [x0, *[v for v in V[i % len(V)] if x0 < v < x1], x1]
        for p, q in zip(X, X[1:]):
            d = box(p+(.22 if p > x0 else 0), a+.22, q-(.22 if q < x1 else 0), b-.22)
            for e in delen(d if open_ is None else d.difference(open_)): e.area > .6 and V_80(g, e, U+hoog, .3-U, mat)


def plafond_82(g, x0, x1, P, C, top, D=20, mat=WIT, links=0, rechts=0, d0=None, stap=2.4):
    """De zoldering met verdiepte vakken C = [(van, tot), ...] tot de hoogte `top`, op een kroonlijst P = [(uit, y), ...]."""
    y = P[-1][1]; h = y-top; T = [(0, y), (0, y-h*.3), (stap*.4, y-h*.36), (stap*.5, y-h*.6), (stap, y-h*.8), (stap, top)]
    zolder_80(g, x0, x1, P, D, [(max(a, x0), min(b, x1), T, d0 or P[-1][0]+2) for a, b in C], links, rechts, mat)


def dek_82(g, x0, x1, y0, y1, U=0, mat=MARMER, om=0, uit=3):
    """Een gewone deklijst: plaat, ojief en band, op de hoogte geschaald."""
    h = y1-y0; lijst_80(g, x0, x1, y0, y1, f'r{h*.2:.2f}+{uit*.25:.2f} o{h*.4:.2f}+{uit*.5:.2f} r{h*.25:.2f}+{uit*.25:.2f} r{h*.15:.2f}-{uit*.15:.2f}', U, mat, om)


def voet_82(g, x0, x1, y0, y1, U=0, mat=MARMER, om=0, uit=2):
    """Een plint met een ojief als kop."""
    h = y1-y0; k = min(2.4, h*.35); lijst_80(g, x0, x1, y0, y1, f'r{h-k-.8:.2f}+{uit} r.8-{uit*.3:.2f} o{k:.2f}-{uit*.6:.2f}', U, mat, om)


def spiegel_82(g, v, U=0, mat=MARMER, veld=GN, L='r1.2+.7 o1.8-1.2 r.8+.3 r.6-.5', diep=8):
    """Een verdiept vak met een marmeren spiegel in een lijst."""
    vak_80(g, v, U, L, mat, veld=veld, diep=diep)


def pil_82(g, x0, x1, y0, y1, U=2, kap=8, voet=6, groef=4, mat=MARMER, diep=0, ion_=0):
    """Een pilaster: de voet en het kapiteel meegerekend tussen y0 (boven) en y1 (onder)."""
    c = (x0+x1)/2; b = (x1-x0)/2
    if ion_: ion(g, c, y0, y0+kap, b, U, mat, -diep)
    else: bladkap(g, x0, x1, y0+kap, y0, U, mat)
    V_80(g, (x0, y0+kap, x1, y1-voet), U-1, diep, mat) if groef else V_80(g, (x0, y0+kap, x1, y1-voet), U, diep, mat)
    if groef: g.pilaster(x0, x1, y1-voet, y0+kap, U, groef=groef, diep=max(.8, 1.2-U), mat=mat)
    lijst_80(g, x0, x1, y1-voet, y1, f'r{voet*.4:.2f}+1.2 t{voet*.3:.2f}+.4 h{voet*.3:.2f}-1', U, mat, 1)


def ruitdeur_82(g, c, x, y, U=-6, mat=HOUT, kruis=(), n=2, regels=(), vak=None, post=2.4, dik=3):
    """Een dubbele glasdeur op hart c: x = (halve breedte, binnenkant en buitenkant van een ruit), y = (boven, ruit boven, ruit onder, vloer)."""
    w, p, q = x; a, b, e, f = y; R = [(c-q, b, c-p, e), (c+p, b, c+q, e)]; V = [(c-q, vak[0], c-p, vak[1]), (c+p, vak[0], c+q, vak[1])] if vak else []; deur_80(g, (c-w, a, c+w, f), [*R, *V], U, 'r1.2+.9 o1.8-1.6 r.6', mat, vleugels=2, naad=post, glas=(0, 1), op=(.8, .6))
    for x0, _, x1, _ in R:
        s = [box(x0+(x1-x0)*i/n-.45, b, x0+(x1-x0)*i/n+.45, e) for i in range(1, n)]+[box(x0, y0-.45, x1, y0+.45) for y0 in regels]
        for k0, k1 in kruis: s += [LineString([(x0+(x1-x0)*i/n, k0), (x0+(x1-x0)*(i+1)/n, k1)][::1]).buffer(.4) for i in range(n)]+[LineString([(x0+(x1-x0)*i/n, k1), (x0+(x1-x0)*(i+1)/n, k0)]).buffer(.4) for i in range(n)]
        for d in delen(unary_union(s).intersection(box(x0+.4, b+.4, x1-.4, e-.4))): glad(g, lambda: [plaatje(g, h, 1.6, U-.8, mat) for h in stukken_(d, 40)])


def waaier_82(g, c, Y, r, U=-6, mat=HOUT, post=4, rad=1, hek=()):
    """Een halfrond bovenlicht met een middenstijl en een roede in een halve cirkel of in ruiten."""
    veld = Polygon([(c-r, Y), *cirkelboog(c, Y, r, 180, 0, None, 14), (c+r, Y)]); V_80(g, veld, U-1.4, 1.2-U, GLAS); w = 3.4; q = [veld.difference(Polygon([(c-r+w, Y-w*.6), *cirkelboog(c, Y-w*.6, r-w, 180, 0, None, 14), (c+r-w, Y-w*.6)])), box(c-post, Y-r+1, c+post, Y)]; V_80(g, unary_union(q), U, 2.4-U, mat)
    s = [Point(c, Y).buffer(r*.5+.45, quad_segs=10).difference(Point(c, Y).buffer(r*.5-.45, quad_segs=10)), *[LineString([(c+k*r*.36, Y-r*.36), (c+k*r*.68, Y-r*.68)]).buffer(.45) for k in (-1, 1)]] if rad else [*[box(c+k*x-.45, Y-r, c+k*x+.45, Y) for x in hek[0] for k in (-1, 1)], *[box(c-r, y-.45, c+r, y+.45) for y in hek[1]]]
    for d in delen(unary_union(s).intersection(veld.buffer(-w+.6)).difference(box(c-post, 0, c+post, 9e3))): glad(g, lambda: [plaatje(g, h, 1.6, U-.6, mat) for h in stukken_(d, 40)])


def sluitsteen_82(g, x0, x1, y0, ym, y1, U=2, mat=MARMER):
    """Een blokje in de architraaf met een console eronder als sluitsteen."""
    V_80(g, (x0, y0, x1, ym), U+3, 0, mat); vak_80(g, (x0+1.2, y0+1.2, x1-1.2, ym-1.2), U+3, 'r.8+.9 r.8-.5', mat, diep=0); g.consool(x0+.6, x1-.6, ym, y1, U+4, U+1, 0, mat)


def krans_82(g, x, y, r, U=0, mat=GEELMARMER):
    """Een krans van bladeren."""
    g.knop(x, y, r, f'r.5+.4 k{r*.24:.2f}+.9 k{r*.24:.2f}-.9 r.4-.2', U, mat); g.samen(lambda: [bloemblad(g, x+r*.72*math.cos(t), y+r*.72*math.sin(t), r*.6, r*.36, math.degrees(t)+150, .7, U+.8, 1, mat) for t in (2*math.pi*i/12 for i in range(12))])


def rozetten_82(g, x0, x1, y, r, n, U=0, mat=MARMER, tussen=0):
    """Een fries van ronde schijfjes, met streepjes ertussen."""
    p = (x1-x0)/n; g.samen(lambda: [(g.knop(x0+p*(i+.5), y, r, f'r.4+.7 r.4-.4 k{r-.9:.2f}+.7', U, mat)) for i in range(n)])
    if tussen: [V_80(g, (x0+p*i+d-.3, y-r, x0+p*i+d+.3, y+r), U+.6, 0, mat) for i in range(1, n) for d in (-.6, .6)]


def eieren_82(g, x0, x1, y0, y1, n, U=0, mat=MARMER, hoog=1.4):
    """Een rij opstaande blaadjes of eieren."""
    p = (x1-x0)/n; g.samen(lambda: [bol(g, x0+p*(i+.5), (y0+y1)/2, p*.34, (y1-y0)*.46, hoog=hoog, uit=U-.1, mat=mat) for i in range(n)])


def wand_82(g, v, mat=MARMER, gaten=(), dik=12): V_80(g, v, 0, dik, mat, gaten)


def lijn_82(g, x0, x1, y, h=1, U=0, mat=GR_, uit=.6): V_80(g, (x0, y-h/2, x1, y+h/2), U+uit, .2-U, mat)


# ---- De figuren ----
def fig_1(g):
    A, B, F = 64, 193.5, 277.4; wand_82(g, (A, 130, B, F), N); vloer_80(g, 58, 200, F, mat=GR_); plafond_82(g, A, B, [(0, 136), (.8, 135), (.8, 133.4), (2.4, 131.4), (4, 130.4)], [(71, 185)], 120)
    for a, b, o in ((A, 122, 97), (135, B, 160)):
        steen_82(g, a, b, (136, 170, 183), ((), (97, 160)), 0, GL)
        [V_80(g, sorted_81(o+s*9, o+s*(16 if (a < 100) == (s > 0) else 30), 149.6, 153.4), 1.6, 0, N) for s in (-1, 1)]; g.knop(o, 151.4, 10, 'r1+1.6 k2.4+1 r.8-1 r2-.6 k3.4+1.6', .5, N)
        for s in (-1, 1): g.samen(lambda: [steel(g, vloei([(o+s*6, 159), (o+s*10, 162), (o+s*14, 160), (o+s*17, 163), (o+s*21, 168.6)], 4), 1.4, .8, .7, 1.6, N), steel(g, vloei([(o+s*14, 161), (o+s*10, 164), (o+s*8, 168.4)], 4), 1, .6, .7, 1.4, N)])
    [krul(g, A+4, 139.6, 3, 1, 90, 1.3, .34, uit=.6, mat=N), krul(g, B-4, 139.6, 3, -1, 90, 1.3, .34, uit=.6, mat=N)]
    V_80(g, (122, 131, 135, 183), 3, 0, N); dek_82(g, 122, 135, 137, 143, 3, N, 1, 1.6); [V_80(g, (x-.5, 147, x+.5, 179), 3.6, 0, N) for x in (125, 132)]
    dek_82(g, A, B, 182.6, 190, 0, N, uit=3); steen_82(g, A, B, (189.6, 195.6), ((72, 97, 128, 160, 185),), 0, N)
    steen_82(g, A, B, (195.6, 211.6, 227, 242.4, 253.6), ((71.5, 100, 129, 160.6, 187), (81, 113, 145.6, 178)), 0, GL); dek_82(g, A, B, 252.6, 260, 0, N, uit=2.4); steen_82(g, A, B, (259.6, 271.6), ((74, 98, 145.6, 186),), 0, GR_, .9); voet_82(g, A, B, 270.6, F, 0, GR_, uit=2.2)


def fig_2(g):
    A, B, F, c = 209, 430, 277.6, 333; gat = (271.4, 135, 396, 262); poort_ = boogweg_80(202, 26, 189, 252); wand_82(g, (A, 124, B, F), MARMER, [gat, g.vorm(poort_).intersection(box(A, 0, 300, 400))], 10); vloer_80(g, 203, 436, F, 28, GR_, diep=44); plafond_82(g, A, B, [(0, 136), (1, 135), (1, 132), (3, 130.4), (3, 126), (4.6, 124.4)], [(A, 248), (267.6, 397.4), (413.6, B)], 115.6, 26, MARMER, d0=8)
    # tussen de zuilen door kijkt men in een voorportaal met een boogdeur
    V_80(g, (264, 124, 404, 262), -40, 44, GL, [boogweg_80(c, 30, 186, 262)]); [V_80(g, (x-1.5, 124, x+1.5, F), -10, 44, GL) for x in (269.6, 397.8)]; V_80(g, (264, 130.4, 404, 133.4), -10, 44, MARMER)
    g.boog(c, 186, 30, 'r1.4+1.4 o2.4+1.2 r1+.4 r3.6-1 r1.4+1 r2.4-1', -40, onder=262, mat=MARMER); waaier_82(g, c, 186, 30, -44, HOUT, 3.4, 0, ((13,), ())); V_80(g, (c-30, 178.6, c+30, 183), -43, 45.6, HOUT); ruitdeur_82(g, c, (30, 3.6, 24.6), (183, 185, 244, 262), -44, HOUT, (), 1, (), (247, 258), 3, 47)
    g.lijst(segment_81(c, 46, 158, 139), 'r1.6+1.2 r2.4-.4 r1.6+.6', -40, 0, MARMER)
    for x in (285.6, 379.2): pil_82(g, x-5, x+5, 136, 247, -30, 20, 8, 4, MARMER, 41); V_80(g, (x-7.6, 247, x+7.6, 263), -28, 41, MARMER)
    for x, k in ((258.8, 1), (406.8, -1)):
        g.zuil(x, 248, 136, 7.9, 'korinthisch', 10, 16, kap=20, voet=8, rt=7.2, mat=MARMER); V_80(g, sorted_81(x+k*8.4, x+k*12.6, 136, 248), 3, 0, MARMER); V_80(g, (x-9, 247.6, x+13 if k > 0 else x+9, 252) if k > 0 else (x-13, 247.6, x+9, 252), 19, 0, GR_); V_80(g, (x-8.4, 251.6, x+8.4, F), 18, 0, MARMER); vak_80(g, (x-6.6, 253.6, x+6.6, 262), 18, 'r.8+.9 r.8-.5', MARMER, veld=GL, diep=0); V_80(g, (x-9, 123.6, x+9, 136.4), 18, 0, MARMER); [V_80(g, (x+d-1.6, 125, x+d+1.6, 130), 18.7, 0, MARMER) for d in (-5.4, 0, 5.4)]
    # links een halve deur met een gebogen fronton, rechts een glad vak
    lim = box(A, 0, B, 400); g.lijst([(228, 248), (228, 189), *[(x, y) for x, y in cirkelboog(202, 189, 26, 0, 74)]], 'r1.4+1 r1.4-.4 r1+.4', 0, 0, MARMER); V_80(g, (A, 160, 232, 252), -9, 14, HOUT); [vak_80(g, v, -8.8, 'r1.2+.8 o1.6-1.4 r.4', HOUT, diep=13, knip=lim) for v in ((190, 196, 223, 226), (190, 230, 223, 246))]
    pil_82(g, 234.4, 243.8, 178, 248, 2, 11, 5, 3, MARMER); g.consool(234.4, 240, 156, 177.6, 5, 2, 0, MARMER); krul(g, 244, 172.6, 4.4, 1, 90, 1.5, .3, uit=0, mat=MARMER); krul(g, 242.6, 157, 2.6, 1, 90, 1.3, .3, uit=0, mat=MARMER); lijst_80(g, A, 245, 147, 157, 'r2+1 o2.6+2 r2+1.6 r1.6+.6', 0, MARMER, 0); g.lijst([(214, 142), (222, 143.6), (230, 146.4), (238, 150)], 'r1.4+3 r1.6-.6 o2+1 r1.4+.6', 0, 0, MARMER); krul(g, 212, 142, 4, -1, 90, 1.4, .34, uit=0, mat=MARMER)
    for a, b in ((A, 250.4), (415.2, B)): dek_82(g, a, b, 246.6, 252.4, 0, GR_, uit=2.4)
    [vak_80(g, v, .1, 'r.8+.9 r.8-.5', MARMER, veld=GL, diep=8) for v in ((218, 254, 247.6, 262), (418, 254, 429, 262))]
    for a, b in ((A, 271.4), (396, B)): dek_82(g, a, b, 262.4, 268, 0, GR_, uit=1.6)
    voet_82(g, A, B, 269.4, F, 0, GR_, uit=3); V_80(g, (264, 261.6, 404, F), -8, 44, GR_)


def fig_3(g):
    A, B, F, c = 451.4, 656, 211.4, 553.8; deur = (537, 121, 570.4, 191.6); V = [(462, 111, 488.6, 132.4), (506, 111, 528.6, 132.4), (579.6, 111, 601.8, 132.4), (620, 111, 646.4, 132.4), (462, 142, 488.6, 188.4), (506, 142, 534.4, 188.4), (573, 142, 602, 188.4), (620, 142, 646.4, 188.4)]
    wand_82(g, (A, 106, B, F), MARMER, [deur, *V], 9); vloer_80(g, 445, 662, F, mat=GR_, diep=34); [spiegel_82(g, v, 0, MARMER, GN) for v in V]; plafond_82(g, A, B, [(0, 110), (1, 109.4), (1, 108.4), (2.6, 107)], [(458, 490.4), (503, 604.6), (617, 649.4)], 101.6, mat=MARMER)
    for a, b in ((458.4, 490.6), (503.4, 531), (576.6, 604.4), (617.6, 649.6)): lijst_80(g, a, b, 134.6, 139.4, 'r1.4+.6 r1.6-.2 r1.8+.6', 0, GR_)
    for x in (497, 611): V_80(g, (x-6.2, 106, x+6.2, 191), 2.4, 0, MARMER, [(x-3.2, 120, x+3.2, 130.6), (x-3.2, 144.6, x+3.2, 187)]); [vak_80(g, v, 2.4, 'r.8+.9 r.8-.5', MARMER, veld=RD, diep=0) for v in ((x-3.2, 120, x+3.2, 130.6), (x-3.2, 144.6, x+3.2, 187))]; ring_80(g, x, 137, 6.8, 'r1+1.4 r1.2-.4 k2+.8 r.4-.6', 2.4, RD); bladkap(g, x-5.8, x+5.8, 117.6, 107, 2.4, MARMER); V_80(g, (x-6.8, 191, x+6.8, F), 2.8, 0, GR_)
    V_80(g, (649.6, 106, B, 191), 2.4, 0, MARMER); V_80(g, (652, 144.6, B, 187), 2.9, 0, RD); V_80(g, (652, 120, B, 130.6), 2.9, 0, RD); V_80(g, Point(B, 137).buffer(6.8).intersection(box(600, 0, B, 400)), 3.8, 0, RD); V_80(g, (648.6, 191, B, F), 2.8, 0, GR_)
    # de deuropening met oren en een zware bovendorpel, met de gang erachter
    q = Polygon([(529, 111.4), (579, 111.4), (579, 118.6), (577, 118.6), (577, 139), (574, 139), (574, 191.4), (533.6, 191.4), (533.6, 139), (530.8, 139), (530.8, 118.6), (529, 118.6)]).difference(box(537, 121, 570.4, 200)); V_80(g, q, 1.8, 0, GR_); lijst_80(g, 528.6, 579.4, 110.4, 119, 'r2+.6 o3.6+2.4 r2+.6 r1', 1.8, GR_, 1); g.omlijst(deur, 'r.8+.4 r1.2+.6', 1.6, 0, GR_)
    V_80(g, (530, 118, 578, 196), -30, 32, ZW_); [V_80(g, sorted_81(x, x+s*2, 118, F), -8.6, 32, WIT) for x, s in ((537, -1), (570.4, 1))]; V_80(g, (533, 118.6, 574, 121), -8.6, 32, WIT)
    lijst_80(g, A, B, 190.4, 195, 'r1.6+.8 o1.8+.8 r1.2+.4', 0, GR_); V_80(g, (A, 194.6, B, F), 1.4, 0, GR_)


def fig_4(g):
    A, B, F = 674.4, 895, 277.4; wand_82(g, (682, 128, B, F), MARMER); V_80(g, (A, 129.6, 682.4, F), -3, 12, WIT); vloer_80(g, 668, 901, F, 26, GR_); plafond_82(g, 682, B, [(0, 138.6), (1.4, 137.4), (1.4, 134.6), (3, 133.4), (3, 131), (4.4, 129.4)], [(683, 769.6), (801.6, 887.6)], 120.4, 22, MARMER)
    for x0, y0 in ((686.4, 143), (805, 142)):
        x1, y1 = x0+79.4, y0+68; V_80(g, (x0, y0, x1, y1), 1, 0, ZW_); rand_(g, box(x0, y0, x1, y1), 'r1+.8 r.8-.4', 1, 1, GL); m, n = (x0+x1)/2, (y0+y1)/2
        for s in (-1, 1):
            for t in (-1, 1): V_80(g, sorted_82(m+s*4, m+s*18, n+t*30.4-1.8, n+t*30.4+1.8), 1.7, 0, GL); V_80(g, sorted_82(n+t*4, n+t*14, m+s*36-1.6, m+s*36+1.6, 1), 1.7, 0, GL); q = (m+s*35.6, n+t*30.2); g.samen(lambda: [bloemblad(g, q[0], q[1], 5, 3, k*60, 1, 1.2, .8, GL) for k in range(6)]); [krul(g, q[0]-s*9, q[1], 2.6, s*t, 90, 1.3, .34, uit=1, mat=GL), krul(g, q[0], q[1]-t*8, 2.6, -s*t, 0, 1.3, .34, uit=1, mat=GL)]
            g.knop(m, n+s*30.4, 2.2, 'r.5+.8 k1.4+.8', 1, GL); g.knop(m+s*36, n, 2.2, 'r.5+.8 k1.4+.8', 1, GL)
        v = (x0+6.8, y0+7, x1-7.4, y1-7.4); vak_80(g, v, 1.2, 'r1.4+1.6 r2+.6 r1.4-.6 o2+.6 r1.4-1.4 r.6-.8', GL, veld=RD, diep=0)
    dek_82(g, 682, B, 213.4, 220.4, 0, GR_, uit=2.6)
    for X, Y in (((683.4, 712, 741.4, 769.6), (220.4, 231)), ((683.4, 697, 726, 755.4, 769.6), (231.6, 242.6)), ((683.4, 712, 741.4, 769.6), (243, 254.4)), ((801, 830, 859, 888.6), (220.4, 231)), ((801, 815, 844.4, 874, 888.6), (231.6, 242.6)), ((801, 830, 859, 888.6), (243, 254.4))):
        for a, b in zip(X, X[1:]): v = box(a+.6, Y[0]+.6, b-.6, Y[1]-.4); V_80(g, v, 1, 0, GL); rand_(g, v.buffer(-1, join_style=2), 'p.8+.7', 1, 0, GL); V_80(g, v.buffer(-1.7, join_style=2), 1.7, 0, GL)
    for x in (776, 794.6): pil_82(g, x-5.8, x+5.8, 138, 215, 5, 14, .6, 5, GL, 0, 1); V_80(g, (x-5.8, 214.6, x+5.8, 248), 6, 0, MARMER); vak_80(g, (x-4.4, 217, x+4.4, 246), 6, 'r.8+.9 r.8-.5', MARMER, veld=GN, diep=0)
    V_80(g, (781.8, 138, 788.8, 255), 2, 0, MARMER); [V_80(g, (782.4, y, 788.2, y+5), 2.6, 0, GN) for y in (223, 234.6, 245)]; lijst_80(g, 769, 801.6, 247, 256, 'r3+2 t2.4+.4 r1-.4 h2.6-1.4', 6, MARMER, 1); V_80(g, (766.4, 255.4, 803.6, 271), 9, 0, GR_)
    vaas_80(g, 785.6, 138, 14, 3, 6, GL, 0); V_80(g, (889, 214.6, B, 256), 5, 0, MARMER); V_80(g, (889, 152, B, 215), 4, 0, GL); [V_80(g, (x, 156, x+.8, 212), 4.6, 0, GL) for x in (890.6, 892.6)]; dek_82(g, 888, B, 138, 152, 4, GL, uit=2)
    steen_82(g, 682, B, (255.2, 271), ((),), 0, GR_, 1.6); voet_82(g, 682, 754, 270, F, 0, GR_, uit=2.4); lijst_80(g, 752, B, 270, F, 'r3+14 r.8+.8 t2.4+1 r.8-.8', 0, GR_)


def sorted_82(a, b, y0, y1, om=0):
    """Een rechthoek met geordende grenzen; met om=1 zijn de assen verwisseld."""
    return (y0, min(a, b), y1, max(a, b)) if om else (min(a, b), y0, max(a, b), y1)


def fig_5(g):
    A, B, F, c = 903.6, 1051, 275.6, 979.6; deur = (945.4, 136, 1014, F); wand_82(g, (912, 129, B, F), WIT, [deur]); vloer_80(g, 898, 1057, F, 26, GR_); plafond_82(g, 912, 1044, [(0, 134), (1.4, 133), (1.4, 131), (3, 129.6)], [(914, 1042)], 116, 24, WIT, d0=8)
    P = rijen_80([(947.6, 961), (965, 979), (982.4, 996), (1000, 1012.6)], [(138.4, 162.4), (170, 235), (241, 266.4)]); deur_80(g, deur, P, -4, 'r1.2+.9 o1.8-1.8 r.6+.3', HOUT, vleugels=2, naad=.6, op=(.9, .7)); V_80(g, (945.4, 164.4, 1014, 168), -2.2, 5, HOUT); V_80(g, (945.4, 236.6, 1014, 239.6), -2.4, 5, HOUT); lijst_80(g, 945.4, 1014, 268.6, F, 'r4.4+1 o1.8-.6 r.8', -4, HOUT); g.omlijst(deur, 'r1.4+.8 r1.2-.4', 0, 0, WIT)
    for x in (933, 1026.4): g.zuil(x, 257, 130, 8, 'romeins', 10, 16, kap=22, voet=11, rt=7.2, mat=GL); V_80(g, (x-9, 128.6, x+9, 131), 19, 0, WIT); V_80(g, (x-13 if x < 980 else x-12, 256.6, x+12.4, F), 20, 0, GR_)
    V_80(g, (1034, 255.6, B, F), 3, 0, GR_); V_80(g, (1040.6, 134, 1043.4, 256), 1.4, 0, WIT); V_80(g, (1048.4, 132, B, 256), 3, 0, WIT)
    V_80(g, (A, 134, 912.4, F), 5, 12, WIT); V_80(g, (909, 135, 912.4, 256), 6.4, 0, GL); [g.knop(906.4, y, 2.4, 'r.5+.7 k1.6+1', 5, GL) for y in (147, 172, 196.6, 221, 246)]; V_80(g, (A, 254, 918.6, F), 7, 0, GR_); V_80(g, (912, 130, 918.6, 257), 2, 0, WIT)


def fig_6(g):
    A, B, F, c = 445, 661.6, 381, 554; deur = (530, 270, 578, F); G = [(455, 265, 480.6, 345.4), (485.8, 265, 511.8, 345.4), (595.4, 265, 621, 345.4), (627, 265, 652.8, 345.4)]; wand_82(g, (A, 236, B, F), WIT, [deur, *G]); vloer_80(g, 439, 668, F, mat=GR_)
    lijst_80(g, A, B, 226, 238, 'r1.6+.8 r2.4+.4 r1.4+.8 o3+2.4 r2+.8 r1.6+.6', 0, GR_); g.tanden(A, B, 231, 234.6, 15, 3.4, 0, .22, GL)
    for v in ((453, 239, 512, 244.6), (517, 239, 525.4, 244.6), (528.4, 239, 549.6, 244.6), (558.4, 239, 579, 244.6), (583, 239, 590.6, 244.6), (594, 239, 653.4, 244.6)): vak_80(g, v, .1, 'r.8+.9 r.8-.5', WIT, veld=GL, diep=8)
    g.knop(c, 241.8, 3.2, 'r.6+.8 r.6-.4 k1.8+.8', 0, GL); [lijst_80(g, a, b, 246.6, 253, 'r1.6+.6 r1.6-.2 o2+1.4 r1.2+.4', 0, GR_) for a, b in ((A, 527), (580.6, B))]
    vak_80(g, (530.4, 247, 577, 254.4), .1, 'r.8+.9 r.8-.5', WIT, veld=GN, diep=8); dek_82(g, 527, 580.6, 256.6, 261.4, 0, GR_, 1, 2); lijst_80(g, 528, 580, 264.6, 270.6, 'r1.4+.6 o2.6+1.6 r2+.4', 0, GR_, 1)
    for v in G:
        spiegel_82(g, v, 0, WIT, GL, 'r1+.6 r1.2-.4 r.8-.6'); a, y0, b, y1 = v; q = box(a+4, y0+3.6, b-4, y1-3.6).difference(unary_union([Point(x, y).buffer(3.4) for x in (a+4, b-4) for y in (y0+3.6, y1-3.6)])); V_80(g, q, .5, 3, RD); rand_80(g, q, .9, .5, .8, GL); [g.knop(x, y, 2.4, 'r.5+.6 k1.6+.8', -.4, GL) for x in (a+4.6, b-4.6) for y in (y0+4.2, y1-4.2)]
    for x in (521.4, 586): bladkap(g, x-6, x+6, 271.4, 259, 2.4, WIT); pil_schacht_82(g, x-6, x+6, 271, 342, 2.4, 5); lijst_80(g, x-6.4, x+6.4, 341, 352, 'r6+1.6 t2.4+.4 h2-1', 2.4, WIT, 1); vaas_80(g, x, 259, 6, 2, 2, GL, 2)
    for a, b in ((A, 451), (654.8, B)): V_80(g, (a, 270, b, 342), 2.4, 0, WIT); [V_80(g, (a+(b-a)*k-.5, 273, a+(b-a)*k+.5, 340), 3, 0, WIT) for k in (.25, .5, .75)]; V_80(g, (a, 341.6, b+1.4 if a < 500 else b, 352), 3.8, 0, WIT) if a < 500 else V_80(g, (a-1.4, 341.6, b, 352), 3.8, 0, WIT); dek_82(g, a, b, 259, 271, 2.4, WIT, uit=2.4)
    P = [(532.4, 272.6, 551, 348), (557, 272.6, 575.6, 348), (532.8, 356.4, 550, 367.6), (558.4, 356.4, 575.6, 367.6)]; deur_80(g, deur, P, -5, 'r1.2+.8 o1.6-1.6 r.4', HOUT, vleugels=2, naad=1.8); V_80(g, (530, 350, 578, 354), -3.6, 6, HOUT); voet_82(g, 530, 578, 370, F, -5, HOUT, uit=1); g.omlijst(deur, 'r1.4+.8 r1.2-.4', 0, 0, GR_)
    for a, b in ((A, 529), (579.4, B)): dek_82(g, a, b, 351.4, 358, 0, GR_, uit=2.6); dek_82(g, a, b, 369, 375, 0, GR_, uit=1.6); voet_82(g, a, b, 374.4, F, 0, GR_, uit=1.8)
    for v in ((455, 359.4, 512, 369), (516, 359.4, 526.4, 369), (581.6, 359.4, 591.6, 369), (596, 359.4, 652, 369)): vak_80(g, v, .1, 'r.8+.9 r.8-.5', WIT, veld=RD, diep=8)


def pil_schacht_82(g, x0, x1, y0, y1, U, n, mat=WIT):
    """Alleen de gegroefde schacht van een pilaster."""
    V_80(g, (x0, y0, x1, y1), U-1, 0, mat); g.pilaster(x0, x1, y1, y0, U, groef=n, diep=.8, mat=mat)


def boogdeur_82(g, c, Y, y, b=33, mat=MARMER, U=0):
    """De boogdeur van fig. 7 en 9: archivolt, bovenlicht, kalf met paneel en een dubbele glasdeur; y = (kalf, paneel boven, paneel onder, deur boven, ruit boven, ruit onder, vak boven, vak onder, vloer)."""
    k, p0, p1, d, r0, r1, v0, v1, F = y; g.boog(c, Y, b, 'r1.6+1.2 r3+.8 r1.2-.6 r3.4+1 r1.2-.6 r2.4+.8 r1.6+.8', U, mat=mat); waaier_82(g, c, Y, b, -6, HOUT)
    V_80(g, (c-b, Y-.4, c+b, d), -6, 9, HOUT); lijst_80(g, c-b, c+b, Y-1, Y+9, 'r2.4+.8 r1.4-.2 o3+2 r2+1 r1.2', -6, HOUT); lijst_80(g, c-b, c+b, k-4, k, 'r1.4+.6 o1.4+.8 r1.2', -6, HOUT); V_80(g, (c-4, Y+8.4, c+4, k-3), -3.6, 6, HOUT); vak_80(g, (c-b+3.6, p0, c+b-3.6, p1), -5.9, 'r1.4+1 o1.8-1.6 r.6', HOUT, diep=8); lijst_80(g, c-b, c+b, p1+2, d, 'r1.4+.8 o2+1.4 r1.4+.6', -6, HOUT)
    ruitdeur_82(g, c, (b, 4.6, b-3.4), (d, r0, r1, F), -6, HOUT, ((r0, r0+13.6), (r1-13, r1)), 2, (r0+13.6, (r0+r1)/2, r1-13), (v0, v1)); voet_82(g, c-b, c+b, v1+4.4, F, -6, HOUT, uit=1); g.lijst([(c-b, F), (c-b, Y)], 'r1.4+1 r1.2-.4', U, 0, mat); g.lijst([(c+b, Y), (c+b, F)], 'r1.4+1 r1.2-.4', U, 0, mat)


def fig_7(g):
    A, B, F = 61, 425, 609; C = (124, 244, 365.6); Pc = (184, 305.2); O = [Polygon([(c-33, F), (c-33, 459.6), *cirkelboog(c, 459.6, 33, 180, 0, None, 14), (c+33, F)]) for c in C]; wand_82(g, (A, 318, B, F), N, O); vloer_80(g, 55, 431, F, 30, GR_)
    # kroonlijst met bladeren en parels, fries en architraaf
    lijst_80(g, A, B, 303, 320, 'r1.4+.8 h10+8 r2+1 r2+.6', 5, N); g.samen(lambda: [bloemblad(g, A+6.06*(i+.5), 316, 12, 6, 0, 2.2, 9, 1, N) for i in range(60)]); lijst_80(g, A, B, 324.6, 339.4, 'r2+.6 r1.4-.2 r1+.8 r5-.2 r2+1.6 r1.6+.8 r1.4+.6', 0, N); eieren_82(g, A, B, 327.6, 334, 66, 2.6, N, 1.2)
    lijst_80(g, A, B, 354, 361, 'r1.4+.6 o3+2 r2+.6', 0, N); lijst_80(g, A, B, 363.6, 373, 'r1.2+.6 r3.4 r1+.5 r3', 1, N); lijst_80(g, A, B, 373, 379, 'r1.4+.8 o2.6+1.8 r1.6+.6', 1, N); kralen_80(g, A, B, 381, 1.2, 130, 1, N, 1); V_80(g, (A, 378, B, 397), 1, 1, N); lijst_80(g, A, B, 391.4, 396.6, 'r1.2+.4 o2.4+1.2 r1.4+.4', 1, N); lijst_80(g, A, B, 396, 407, 'r3.2 r3.4+.6 r3+.5 r1.2+.5', 1, N)
    for a, b in ((78, 168), (199, 290), (320, 410)): rozetten_82(g, a, b, 387.4, 3, 16, 1, N, 1)
    for c, o in zip(C, O):
        boogdeur_82(g, c, 459.6, (477, 480, 492.6, 502, 505.4, 570, 573.6, 589.6, F), mat=N); sluitsteen_82(g, c-4.8, c+4.8, 396.4, 406.4, 427.4, 2, N)
        for s in (-1, 1):
            a, b = sorted((c+s*33.6, c+s*47.6)); lijst_80(g, a, b, 461.6, 469, 'r1.6+.8 r2.4+.8 o2.4+1.6 r1+.4', 0, N); g.tanden(a, b, 465, 467, 5, 2.4, .5, .5, N); lijst_80(g, a, b, 474.4, 478, 'r1.2+.6 r1.4+.4', 0, N); lijst_80(g, a, b, 568.4, 574, 'r1.2+.6 r2.4 r1.4+.4', 0, N)
            x = c+s*39; g.knop(x, 415.6, 5.2, 'r1+1.4 k2+.6 r.6-1 r.6-.4', 0, N); g.samen(lambda: [bloemblad(g, x+5.4*math.cos(t), 415.6+5.4*math.sin(t), 3.4, 2, math.degrees(t)+90, 1, 0, 1, N) for t in (math.pi*2*i/8 for i in range(8))]); slinger(g, c+s*34, 411, c+s*9, 409.4, 1.4, 1.8, 0, N, 0); slinger(g, c+s*46.4, 435, c+s*42, 421, .6, 1.8, 0, N, 0)
    for x in Pc:
        bladkap(g, x-12.4, x+12.4, 397, 373.6, 7, N); pil_schacht_82(g, x-12.4, x+12.4, 396.6, 562.4, 7, 6, N); voetstuk_82(g, x-12.4, x+12.4, x-14.6, x+14.6)
    for a, b in ((A, 75.4), (413, B)):
        dek_82(g, a, b, 373.6, 397, 7, N, uit=4); V_80(g, (a, 396.6, b, 562.4), 7, 0, N); [V_80(g, (a+(b-a)*k-1, 400, a+(b-a)*k+1, 559), 7.7, 0, N) for k in (.2, .5, .8)]; voetstuk_82(g, a, b, a, b+3 if a < 100 else b) if a < 100 else voetstuk_82(g, a, b, a-3, b)
    for a, b in ((79, 91), (157, 168), (200, 211), (277, 289), (321, 332.6), (398.6, 409)): voet_82(g, a, b, 594, F, 0, N, uit=1.4)


def voetstuk_82(g, x0, x1, p0, p1):
    """Voet en voetstuk van de grote pilaster."""
    lijst_80(g, x0, x1, 562, 573, 'r4+2.6 t3+.6 r1-.8 h3-1.6', 7, N, 1); lijst_80(g, p0-1, p1+1, 572, 580.4, 'r1.6+.6 o3+2 r2.4+1.4 r1.4-.6', 9, N, 1); V_80(g, (p0, 580, p1, 595), 10, 0, N); vak_80(g, (p0+2.6, 582.4, p1-2.6, 592.6), 10, 'r.8+.9 r.8-.5', N, diep=0); lijst_80(g, p0-1, p1+1, 594, 609, 'r8.4+3 r1.4-.4 t3+.2 r1.6-1.4', 9.6, N, 1)


def fig_8(g):
    A, B, F = 435, 671.6, 609; C = (436, 554, 671.4); lim = box(A, 0, B, 700); O = [Polygon([(c-30, F), (c-30, 490), *cirkelboog(c, 490, 30, 180, 0, None, 14), (c+30, F)]).intersection(lim) for c in C]; wand_82(g, (A, 416, B, F), WIT, O); vloer_80(g, 429, 678, F, 26, GR_)
    # de zoldering met diepe vakken tussen dwarsbalken en een rij schijven
    zolder_80(g, A, B, [(0, 432), (1.4, 431), (1.4, 429), (3, 428)], 24, [(max(A, a), min(B, b), [(0, 428), (0, 424), (.8, 423.4), (.8, 420), (1.8, 418.6), (1.8, 407), (3, 405.6), (3, 403), (6, 402), (6, 399.6), (8, 398)], 5) for a, b in ((A-14, 486), (504, 603.4), (622, B+14))], 0, 0, WIT)
    [g.knop(x, 412.4, 3, 'r.7+.9 r.6-.5 k1.6+.8', 23.6, GL) for x in (457.4, 477, 512.4, 533, 554, 575, 595.4, 631, 650)]; V_80(g, (A, 398, B, 417), -1, 6, WIT)
    lijst_80(g, A, B, 427.6, 434, 'r1.4+.6 o3+1.8 r1.8+.6', 0, WIT); V_80(g, (A, 433.6, B, 440), .6, 1, GN); n = 46; g.samen(lambda: [bloemblad(g, A+(B-A)*(i+.5)/n, 438.4, 4, 2.6, 0, .8, .5, 1, GL) for i in range(n)]); lijst_80(g, A, B, 438.4, 441, 'r1.2+.6 r1.4+.4', 0, WIT)
    for x in (495, 612.6): V_80(g, (x-9, 428, x+9, 482), 4, 0, WIT); vak_80(g, (x-6.8, 442, x+6.8, 478), 4, 'r.8+.9 r.8-.5', WIT, veld=RD, diep=0); V_80(g, (x-9.4, 417, x+9.4, 429), 6, 0, WIT); [V_80(g, (x+d-1.6, 418.6, x+d+1.6, 427), 7, 0, WIT) for d in (-6, 0, 6)]; lijst_80(g, x-9.4, x+9.4, 480, 492, 'r4.4+2 r1-.4 t3+.6 h3.4-1.4', 4, WIT, 1)
    for c in C:
        rechts = cirkelboog(c, 490, 30, 89.9 if c < 440 else 180, 0 if c < 660 else 90.1); g.lijst(rechts, 'r1.4+1.2 r3+.6 r1.4-.4 r3.4+.8 r1.6-.4 r2.8+1 r2.4+.8', 0, 0, WIT); mm = lambda v: g.vorm(v).intersection(lim)
        s_ = (1,) if c < 440 else (-1,) if c > 660 else (-1, 1); half = c < 440 or c > 660
        glas = mm(Polygon(cirkelboog(c, 490, 30, 180, 0, None, 14))); V_80(g, glas, -7.4, 8.6, GLAS); kz = [glas.difference(Polygon(cirkelboog(c, 487.6, 26, 180, 0, None, 14))), mm((c-3.6, 460, c+3.6, 490))]; V_80(g, unary_union(kz).intersection(lim), -6, 9, HOUT); roe = unary_union([box(c+s*x-.4, 460, c+s*x+.4, 490) for s in s_ for x in (11.4, 19.4)]+[box(c-30, y-.4, c+30, y+.4) for y in (470, 479.8)]).intersection(glas.buffer(-3)).difference(box(c-3.6, 0, c+3.6, 900)); [glad(g, lambda: [plaatje(g, h, 1.6, -6.6, HOUT) for h in stukken_(d, 40)]) for d in delen(roe)]
        a, b = max(A, c-30), min(B, c+30); V_80(g, (a, 489.6, b, 508), -4, 8, HOUT); lijst_80(g, a, b, 490.4, 500, 'r1.4+.6 r2.4-.2 o3+2 r2+.8 r1', -4, HOUT); lijst_80(g, a, b, 504.4, 508, 'r1.4+.6 r1.6+.6', -4, HOUT)
        for s in s_:
            x0, x1 = sorted((c+s*4.4, c+s*27)); P = [(x0, 510.4, x1, 575), (x0, 577.6, x1, 590)]; q = mm((c-30, 507.6, c+30, F)) if not half else mm(sorted_81(c, c+s*30, 507.6, F)); V_80(g, q, -6, 9, HOUT, [box(*p) for p in P]) if s == s_[0] and half else None
            if half: rand_(g, box(*P[0]), 'r1.2+.9 o1.4-1.2', -6, 1, HOUT); V_80(g, P[0], -7.6, 9, GLAS); vak_80(g, P[1], -6, 'r1.2+.9 o1.8-1.6 r.6', HOUT, diep=8, op=(.8, .6))
            for d in delen(rooster_82(x0, x1, 510.4, 575)): glad(g, lambda: [plaatje(g, h, 1.6, -6.8, HOUT) for h in stukken_(d, 40)])
            z = Polygon([(c+s*49, 441.6), (c+s*49, 472), *[(c+s*49*math.sin(t), 490-49*math.cos(t)) for t in (math.radians(68-i*4.4) for i in range(11))][::1], (c+s*16, 441.6)]).buffer(0).difference(Point(c, 490).buffer(49.4, quad_segs=24)); [rand_80(g, d, 1.4, 0, 1.2, WIT) for d in delen(z) if d.area > 8]; g.knop(c+s*40.4, 450.4, 4.2, 'r1+1.2 r.8-.6 k2+.8', 0, RD)
            y_ = (506.6, 518, 529.6, 542, 555, 567.8, 580.4, 594); lijst_80(g, *sorted((c+s*30.6, c+s*59)), 491, 500.4, 'r1.6+.8 r2.4 o2.6+1.8 r1.8+.6', 0, WIT); steen_82(g, *sorted((c+s*35, c+s*48)), y_, ((),), 0, GL); lijst_80(g, *sorted((c+s*35, c+s*59)), 504.6, 507, 'r1+.6 r1+.4', 0, WIT); voet_82(g, *sorted((c+s*30.8, c+s*59)), 593, F, 0, GR_, uit=2); g.lijst([(c+s*30, F), (c+s*30, 500)][::-s], 'r1.4+1 r1.6-.4 r1.4+.4', 0, 0, WIT)
        if not half: ruitdeur_82(g, c, (30, 4.4, 27), (507.6, 510.4, 575, F), -6, HOUT, (), 1, (), (577.6, 590), 1.8)
        voet_82(g, a, b, 594, F, -6, HOUT, uit=1); sluitsteen_82(g, c-4.4, c+4.4, 429.4, 438.6, 454.4, 2, WIT) if not half else V_80(g, mm((c-4.4, 429.4, c+4.4, 454)), 5, 0, WIT)
    for x in (494.6, 612.4): steen_82(g, x-11, x+11, (499.8, 506.6, 518, 529.6, 542, 555, 567.8, 580.4, 594), ((),), 1.4, GL); V_80(g, (x-11, 499.8, x+11, 594), 1.6, 0, WIT); voet_82(g, x-12.4, x+12.4, 593, F, 1.4, GR_, 1)


def rooster_82(x0, x1, y0, y1):
    """De roeden van de deur van fig. 8: twee staande, vier liggende en kruisen boven en onder."""
    w = (x1-x0)/3; q = [box(x0+w*i-.4, y0, x0+w*i+.4, y1) for i in (1, 2)]+[box(x0, y-.4, x1, y+.4) for y in (y0+8.6, 539, 546, y1-8.6)]
    for a, b in ((y0, y0+8.6), (y1-8.6, y1)): q += [LineString([(x0+w*i, p), (x0+w*(i+1), r)]).buffer(.36) for i in range(3) for p, r in ((a, b), (b, a))]
    return unary_union(q).intersection(box(x0+.6, y0+.6, x1-.6, y1-.6))


def fig_9(g):
    A, B, F = 692, 1034, 609; C = (744.4, 863.4, 982.6); O = [Polygon([(c-32.4, F), (c-32.4, 461.4), *cirkelboog(c, 461.4, 32.4, 180, 0, None, 14), (c+32.4, F)]) for c in C]; wand_82(g, (A, 378, B, F), WIT, O); vloer_80(g, 686, 1040, F, 30, GR_)
    # de koof met drie banden en drie verdiepte vakken in de zoldering
    P = [(0, 384), (1.4, 383), (1.4, 381), (2, 380), (2, 367), (4, 365.6), (4, 363), (9, 358.6), (9, 356.6), (12, 355), (12, 351), (14, 350), (18, 343), (18, 340)]; zolder_80(g, A, B, P, 34, [(713, 795, [(0, 340), (0, 338), (2.4, 335), (4, 332), (6, 330)], 21), (812, 915.6, [(0, 340), (0, 338), (2.4, 335), (4, 332), (6, 330)], 21), (931, 1015.6, [(0, 340), (0, 338), (2.4, 335), (4, 332), (6, 330)], 21)], 1, 1, WIT, k=.62)
    g.samen(lambda: [bloemblad(g, 712+6*(i+.5), 349.6, 7.4, 4.4, 0, 1.4, 11.2, 1, WIT) for i in range(50)]); eieren_82(g, 702, 1026, 358.4, 363, 60, 5, WIT, 1)
    lijst_80(g, A, B, 383, 396.6, 'r3+.4 r1+.6 r7-.2 r1.4+.5', 0, WIT); lijst_80(g, A, B, 396, 400, 'r1.4+.6 o1.8+1 r.8', .6, WIT); V_80(g, (A, 399, B, 410.4), .8, 1, GN); lijst_80(g, A, B, 407, 411, 'r1.2+.6 o1.8+1 r1', .4, WIT)
    for a, b in ((696, 740), (749.6, 790), (816, 858), (868, 909), (936, 978), (987.6, 1031)): rozetten_82(g, a, b, 403.6, 2.4, 7, .8, GL, 1)
    for x in (803, 922.6):
        bladkap(g, x-10, x+10, 409, 396, 6, WIT); pil_schacht_82(g, x-10, x+10, 408.6, 455, 6, 5); lijst_80(g, x-10, x+10, 454.6, 464, 'r3.6+2 t2.4+.4 r.8-.6 h2.6-1.4', 6, WIT, 1); V_80(g, (x-11.6, 470, x+11.6, 577), 2, 0, WIT); steen_82(g, x-11.6, x+11.6, (470, 478, 491, 504, 517, 529.4, 541.6, 555, 569.4, 576.6), ((),), 2, N); V_80(g, (x-13, 580, x+13, F), 3.4, 0, WIT); vak_80(g, (x-10, 583, x+10, 592.6), 3.4, 'r.8+.9 r.8-.5', WIT, veld=RD, diep=0)
    for c in C:
        boogdeur_82(g, c, 461.4, (478, 481, 495, 503, 506.4, 573.6, 582, 595, F), 32.4, WIT); sluitsteen_82(g, c-4.6, c+4.6, 397, 409.6, 427, 2, WIT); [krans_82(g, c+s*39.4, 420.6, 6.8, 0, GN) for s in (-1, 1)]
        for s in (-1, 1):
            x0, x1 = sorted((c+s*33, c+s*52)); x0, x1 = max(A, x0), min(B, x1); lijst_80(g, x0, x1, 463, 470.6, 'r1.4+.6 r2.6+.8 o2.4+1.8 r1.2+.4', 0, WIT); g.tanden(x0, x1, 466.4, 468.6, round((x1-x0)/2.6), 2.4, .5, .5, WIT); steen_82(g, x0+3 if s > 0 else x0, x1-3 if s < 0 else x1, (470, 478, 491, 504, 517, 529.4, 541.6, 555, 569.4, 576.6), ((),), 0, N); lijst_80(g, x0, x1, 575.6, 582, 'r1.6+.8 r1.4-.2 o2+1.2 r1.4+.4', 0, GR_); lijst_80(g, x0, x1, 592, F, 'r11+2 r1.4+.4 o2-1 r1.6-.4', 0, GR_)


def relief_82(g, naam, vak, U, hoog=3, mat=MARMER, sluit=1.8, buiten=None, niveau=.62):
    """Een figurenfries: het silhouet uit de plaat ligt als plaat op het vlak en elke lichte vorm welft daar bovenop, zodat de lijnen van de tekening groeven blijven."""
    v = g.vorm(vak if buiten is None else buiten); q = [d for d in delen(schaduw_80(g, naam, vak, sluit, .1).intersection(v)) if d.area > 14]; [V_80(g, d.simplify(.12), U+hoog*.3, 0, mat) for d in q]
    snij_80(g, naam, vak, U+hoog*.3-.1, hoog*.7, 1, mat, unary_union(q).buffer(-.2), niveau=niveau, dik=.1, rand=1.6)


def band_82(g, v, w, U=0, mat=ZW_, kraal=GL, n=None, zij='lrbo', hoog=1):
    """Een donkere rand met een rij pareltjes om een vak; zij = de zijden links, rechts, boven en onder."""
    x0, y0, x1, y1 = v; D = {'l': (x0, y0, x0+w, y1), 'r': (x1-w, y0, x1, y1), 'b': (x0, y0, x1, y0+w), 'o': (x0, y1-w, x1, y1)}; V_80(g, unary_union([box(*D[z]) for z in zij]), U+hoog, .4-U, mat)
    def rij():
        for z in zij:
            a, b, c, d = D[z]; staand = z in 'lr'; m = round(((d-b) if staand else (c-a))/(w*.62))
            for i in range(m): t = (i+.5)/m; bol(g, *(((a+c)/2, b+(d-b)*t) if staand else (a+(c-a)*t, (b+d)/2)), w*.2, w*.2, hoog=.6, uit=U+hoog-.1, mat=kraal)
    g.samen(rij)


def fig_10(g):
    A, B, F = 91.4, 312, 905.6; wand_82(g, (A, 672, B, F), MARMER); vloer_80(g, 76, 332, F, 26, GR_, diep=12); V_80(g, [(A, 635.6), (100, 635.6), (106, 639.4), (196, 639.4), (202, 635.6), (288, 635.6), (296, 636.4), (305, 640), (312, 645.6), (300, 647), (A, 647)], 22, 12, WIT); V_80(g, (112.4, 626, 190.4, 640), 20, 10, WIT); vak_80(g, (113.6, 628.6, 189.4, 637), 20, 'r.8+.9 r.8-.5', WIT, veld=BL, diep=-10); [g.knop(119.6+9.6*i, 632.8, 3.4, 'r.6+.7 r.6-.5 k1.8+1', 19.4, GL) for i in range(8)]
    lijst_80(g, A, 300, 646.6, 655, 'r1.6+4 r2.4+.6 r2+.6', 6, WIT); g.tanden(A, 300, 647.6, 650.4, 23, 12, .6, .6, GL); lijst_80(g, A, 308, 653.4, 660, 'r1.6+1 r4+2 r1', 3, WIT); g.tanden(A, 308, 654.6, 659, 54, 7, .6, .5, WIT)
    V_80(g, (A, 659.6, B-3, 669), 3, 0, BL); g.samen(lambda: [(palmet_82(g, A+6+12.1*i, 668.4, 8.6, 7.6, 3)) for i in range(18)]); kralen_80(g, A, B-3, 669.6, 1, 90, 3, GL, .9); lijst_80(g, A, B-1.6, 668.8, 690.6, 'r5.4+.4 r1+.5 r5+.2 r1+.5 r5+.2 r1.6+.6 r1.4+.6', 0, WIT)
    # het fries met ruiters in een donkere rand
    V_80(g, (A, 690, B, 780), .6, 1, WIT); band_82(g, (A, 691.4, 309, 778.6), 7.6, .6, RD, GL, zij='bo'); band_82(g, (300.8, 699, 309, 771), 7.6, .6, RD, GL, zij='r'); V_80(g, (A, 699, 301.4, 771), 1, 0, MARMER); relief_82(g, 'ruiters', (92, 699.6, 301, 770.8), 1, 4, MARMER)
    lijst_80(g, A, B, 779, 784, 'r1.4+.8 r1.2-.4 r1.4+.8', 0, GR_)
    steen_82(g, A, 211, (783.6, 798), ((122.4,),), 0, GL); steen_82(g, 214, B-1.6, (783.6, 798), ((),), 0, GL); V_80(g, (211, 783.6, 214, F), 1.4, 0, GR_); V_80(g, (B-1.8, 783.6, B, F), 1.4, 0, GR_); steen_82(g, A, 211, (889.6, 904.2), ((),), 0, GL); steen_82(g, 214, B-1.6, (889.6, 904.2), ((),), 0, GL); V_80(g, (A, 904, B, F), 1.6, 0, GR_)
    V_80(g, (A, 804, 190, 883.6), .8, 0, GN); band_82(g, (A, 798.4, 196.4, 889.4), 5.8, .2, ZW_, GL, zij='rbo'); V_80(g, (A, 804, 190.8, 805), 1.7, 0, GL); V_80(g, (A, 882.8, 190.8, 883.8), 1.7, 0, GL); V_80(g, (189.8, 804, 190.8, 883.6), 1.7, 0, GL); V_80(g, (196.6, 798.4, 211, 889.4), .7, 0, GL)
    V_80(g, (214, 798.4, 226.4, 889.4), .7, 0, GL); V_80(g, (297.2, 798.4, B-1.8, 889.4), .7, 0, GL); V_80(g, (226.6, 838.6, 297, 849.6), .7, 0, GL)
    for y0, y1 in ((798.4, 838.4), (849.8, 889.6)): V_80(g, (230, y0+3, 293.4, y1-3), .8, 0, GN); band_82(g, (226.6, y0, 297, y1), 3.8, .2, ZW_, GL)


def palmet_82(g, x, onder, b, h, U, mat=GL):
    """Een klein palmetje van vijf blaadjes."""
    [bloemblad(g, x+b*.16*k, onder, h*(1-.1*abs(k)), b*.24, 24*k, .7, U, .9, mat) for k in (-2, -1, 0, 1, 2)]; [krul(g, x+s*b*.52, onder-1.6, 1.5, s, 90, 1.1, .34, uit=U, mat=mat) for s in (-1, 1)]


def ionzuil_82(g, x, onder, top, r, rt, U, kap, voet, blok, mat=MARMER):
    """Een Ionische zuil van de Griekse soort: het kapiteel is een laag kussen met voluten aan de voor- en achterkant."""
    pl = voet*.34; v = voet-pl; V_80(g, (x-blok, onder-pl, x+blok, onder), U+blok, blok-U, mat); g.draai(x, onder-pl, r*1.1, f't{v*.4}+{r*.15} r{v*.07}-{r*.03} s{v*.22}+{r*.07} r{v*.06}-{r*.03} t{v*.25}+{r*.09}', U, mat=mat)
    g.schacht(x, onder-voet, top+kap, r, rt, U, 20, mat); ion(g, x, top, top+kap*.72, rt+1.6, U+rt+1, mat, rt-1-U); g.draai(x, top+kap+1, rt*1.04, f'r{kap*.12:.2f} t{kap*.18:.2f}+.8', U, mat=mat)


def fig_11(g):
    A, B, F, c = 331, 776.6, 1310, 553.6; O = (442.4, 1042, 664.8, F); wand_82(g, (A, 962, B, F), WIT, [(416.6, 1023, 690.4, F)], 10); vloer_80(g, 325, 783, F, 34, GR_, diep=60)
    # de zoldering met tien diepe vakken en palmetten, van voren op de doorsnede gezien
    V_80(g, (A, 952.6, B, 956), 24, 10, WIT)
    for i in range(10):
        x = 347.2+45.8*i; V_80(g, [(x-16.4, 953), (x-16.4, 943), (x-13.4, 939), (x+13.4, 939), (x+16.4, 943), (x+16.4, 953)], 22, 8, WIT); V_80(g, [(x-9.4, 939.4), (x-9.4, 934.4), (x-7, 931), (x+7, 931), (x+9.4, 934.4), (x+9.4, 939.4)], 20, 6, WIT); V_80(g, [(x-16, 943), (x-13.6, 939.8), (x+13.6, 939.8), (x+16, 943)], 22.7, 0, RD); g.samen(lambda: [bol(g, x-11.6+4.64*k, 941.6, 1.3, 1, hoog=.7, uit=22.6, mat=GL) for k in range(6)]); V_80(g, [(x-9, 934.4), (x-7, 931.6), (x+7, 931.6), (x+9, 934.4)], 20.7, 0, BL)
        g.samen(lambda: [krul(g, x+s*4, 928.8, 2.6, -s, 90, 1.3, .36, uit=14, mat=GL) for s in (-1, 1)]); V_80(g, (x-13, 945, x+13, 951), 22.6, 0, WIT); i < 9 and V_80(g, (x+18, 950, x+27.6, 953), 21, 0, WIT)
    lijst_80(g, A, B, 953, 963.4, 'r1.4+.6 r5+.2 r1+.6 o2+3 r1.4+1', 2, WIT); V_80(g, (A+4, 955.6, B-4, 961), 4, 0, RD); g.samen(lambda: [bol(g, 338+6.12*i, 958.4, 1.6, 1.8, hoog=1, uit=3.9, mat=GL) for i in range(72)])
    lijst_80(g, A, B, 962.6, 983.4, 'r5.4+.6 r1+.5 r5+.2 r1+.5 r5+.2 r1.4+.6', 0, WIT)
    # het hoofdgestel op twee Ionische zuilen en twee anten
    V_80(g, (416.6, 983, 690.4, 1042.4), 1.4, 30, WIT); lijst_80(g, 411, 696, 983, 993, 'r3.4+.4 r1+.4 r4+.4 r1.4+1.4', 1.4, WIT, 1); V_80(g, (413, 984, 694, 988), 3.6, 0, RD); g.samen(lambda: [bol(g, 416+6.1*i, 986, 1.6, 1.5, hoog=1, uit=3.5, mat=GL) for i in range(46)]); lijst_80(g, 414, 693, 992, 999.4, 'r1.4+.6 o3.4+2.4 r2.4+.8', 1.4, GR_, 1); lijst_80(g, 412.6, 694.4, 1015, 1023.4, 'r3.4+.8 r1+.6 o2.4+1.6 r1.6+.4', 1.4, WIT, 1); V_80(g, (415, 1019, 692, 1021.6), 3, 0, BL); kralen_80(g, 416, 691, 1020.4, .9, 80, 2.9, GL, .8); lijst_80(g, 416.6, 690.4, 1023, 1042, 'r5.6 r1+.5 r5.4 r1+.5 r5', 1.4, WIT)
    for x in (430, 511.6, 594.4, 677): g.knop(x, 1006.4, 11.6, 'r1.2+1.4 r1-.6 k2.6+1 r.8-1 r1.2+.8 r1-1', 1.6, GL); borstbeeld_81(g, x, 1005.6, 3.6, 4, 1.8, MARMER)
    for x in (430, 677.4):
        V_80(g, (x-12.6, 1062, x+12.6, 1294), 0, 26, WIT); V_80(g, (x-12.6, 1062, x+12.6, 1294), 1.4, 1, WIT); g.kroon(x-12.6, x+12.6, 1050, 'r1+.6 r3+.4 o5+3 r2+.6', 1.4, 1042, 28, WIT, 0, 2, 2); V_80(g, (x-13, 1050, x+13, 1060.6), 1.8, 26, RD); g.samen(lambda: [(bloemblad(g, x-10+5*k, 1059.6, 8, 3.4, 0, .9, 1.8, 1, GL)) for k in range(5)]); lijst_80(g, x-13, x+13, 1060, 1063, 'r1+.4 r1.2+.6 r.8', 1.4, GR_, 1); lijst_80(g, x-12.6, x+12.6, 1293, F, 'r5.6+3.4 r1-.4 t4+.6 r1-1 h3-1 r1.6+.4 r.8-1', 1.4, GR_, 1)
    for x in (511.8, 594.6): ionzuil_82(g, x, F, 1042, 14.4, 13, -13, 22, 17, 19)
    # achter de zuilen een vlakke zaalwand; aan de zijden de marmeren wandvakken
    V_80(g, (416, 1023, 691, F), -52, 58, GL); lijst_80(g, 416, 691, 1290, F, 'r15+2 r1.6-.4 o3-1.4', -52, GR_); [V_80(g, (x-1, 1062, x+1, F), -10, 58, WIT) for x in (416, 691)]
    for a, b, k in ((A, 416.6, 1), (690.4, B, -1)):
        p = (339.6, 409.6) if k > 0 else (697, 767.4); v = (p[0], 990.6, p[1], 1250.4); steen_82(g, a, b, (983.4, 1077, 1162, 1247.4, 1258), ((),), 0, WIT, .7, box(*v)); q = (v[0]+5.4, v[1]+5.4, v[2]-5.4, v[3]-5.4); steen_82(g, q[0], q[2], (q[1], 1077, 1162, q[3]), ((),), 0, GN, .8); band_82(g, v, 5.4, .2, ZW_, GL); lijst_80(g, a, b, 1257.6, 1266, 'r3.4+1.4 r1-.4 r1.4+.8 r1.6', 0, GR_); V_80(g, (a, 1265.6, b, F), .8, 0, GR_)


def fig_12(g):
    A, B, F = 349, 551, 906; deur = (520.6, 787, B, F); wand_82(g, (A, 676, B, F), WIT, [deur]); vloer_80(g, 343, 557, F, 26, GR_)
    trap_82(g, A, B, 676, 670, [(366, 444.4), (459, 497), (511, B)], 661.4, [(372, 400), (410, 438), (465, 490.4), (518, 547.4)], 655.4)
    lijst_80(g, A, B, 669.6, 683, 'r1.6+.6 r1.6+.8 o2.4+1.4 r1.6-.4 r4+.8 r1.4+.8', 0, WIT); kralen_80(g, A+10, B, 673.4, 1.4, 56, 3.4, GL, 1)
    V_80(g, (A, 682.6, B, 726), .4, 1, BL); relief_82(g, 'fries', (350, 681.8, 550.6, 725.4), .4, 3.6, MARMER, .2); lijst_80(g, A, B, 725.4, 740.4, 'r1.4+.6 r5+.2 r1.4+.6 r4+.2 r1.4+.6 r1.6+.4', 0, WIT); [(V_80(g, (A, y-1.8, B, y+1.8), 2.2, 0, RD), kralen_80(g, A, B, y, 1.2, 70, 2.1, GL, .9)) for y in (731, 736.6)]
    V_80(g, [(A, 740), (B, 740), (B, 775), (506.4, 775), (506.4, 789.6), (510, 789.6), (510, 871), (A, 871)], .6, 0, GN)
    lijst_80(g, A, 509, 870, 880.6, 'r1.6+.6 r2-.3 r1.4+.6 o2.6+1.6 r1.6+.6 r1.4+.4', 0, GR_); V_80(g, (A, 880, 509, 895), .4, 0, WIT); [vak_80(g, (a, 883, b, 892), .5, 'r.8+.9 r.8-.5', WIT, veld=RD, diep=0) for a, b in ((351.6, 379.4), (381.6, 390.4), (393.6, 421), (424, 433.4), (435.6, 463.6), (466, 475.6), (478.4, 506))]; lijst_80(g, A, 509, 894, 899, 'r1.6+.6 r1.4-.2 r1.4+.6', 0, GR_); V_80(g, (A, 898.6, 509, F), 1, 0, GR_)
    # de deur, tot het midden getekend
    V_80(g, Polygon([(509.4, F), (509.4, 790), (506, 790), (506, 774.6), (B, 774.6), (B, 787), (520.6, 787), (520.6, F)]), 1.4, 0, GR_); [V_80(g, Polygon([(x, F), (x, y), (B, y), (B, y+1), (x+1, y+1), (x+1, F)]), u, 0, GR_) for x, y, u in ((509.6, 777.6, 2.4), (513.4, 781, 2), (517, 784.4, 1.8))]
    P = [(524.4, y0, 545, y1) for y0, y1 in ((791, 811.4), (815.6, 830), (834.8, 855), (859, 873.6), (877.6, 898))]; V_80(g, deur, -5, 8, HOUT, P); [vak_80(g, v, -5, 'r1.4+1 o2-1.6 r.8', HOUT, diep=8, op=(1.2, .9)) for v in P]


def trap_82(g, x0, x1, y, y0, C, y1, K=(), y2=0, D=18, mat=WIT):
    """De doorgesneden zoldering met vakken C tot y1, en daarin nog een trap K tot y2; y is de onderkant."""
    q = [box(max(x0, a), y1, min(x1, b), y0+1) for a, b in C]+[box(max(x0, a), y2, min(x1, b), y1+1) for a, b in K]; bui = unary_union([box(x0, y0, x1, y), *q]); hol = unary_union([box(max(x0, a)+2, y1+2.4, min(x1, b)-2, y+1) for a, b in C]+[box(max(x0, a)+2, y2+2.4, min(x1, b)-2, y1+3) for a, b in K]); hol = hol.intersection(bui.buffer(-1.6, join_style=2).union(box(x0+2, y-3, x1-2, y+2))); V_80(g, bui.difference(hol), D, -3, mat); V_80(g, bui, 3, 8, mat)


def fig_13(g):
    A, B, F = 556.4, 817.6, 906; deur = (A, 787, 587.6, F); wand_82(g, (A, 676, B, F), WIT, [deur]); vloer_80(g, 550, 824, F, 26, GR_)
    trap_82(g, A, B, 677, 670.6, [(560.6, 588), (597, 624.8), (633.6, 661), (670, 697.4), (706, 734.4), (742.8, 771), (779.6, 807)], 663, [(565.6, 582.6), (602, 619), (638.4, 656), (711, 729), (784, 801.6)], 656.6)
    lijst_80(g, A, B, 671.6, 690.6, 'r1.6+.6 r5+.2 r1.4+.6 o3+2 r1.6-.2 r1.6+1 r1.6+.4 o2+1 r1.4+.4', 0, WIT); V_80(g, (A, 681, B-2, 687), 2.4, 0, RD); g.samen(lambda: [bloemblad(g, A+2+6.7*i, 686, 5.6, 2.6, 24, .9, 2.3, 1, GL) for i in range(39)])
    # het fries met ingelegde ruiten en ovalen
    V_80(g, (A, 690, B, 721), .6, 1, WIT); lim = box(A, 0, B, 900); lint = lambda q: rand_80(g, g.vorm(q).intersection(lim), 1.4, .6, .8, GR_)
    for m in (628, 773.4): lint([(m-36.4, 693.6), (m+36.4, 693.6), (m+36.4, 697), (m+31, 697), (m+31, 702.6), (m+26.6, 702.6), (m+26.6, 707.4), (m+31, 707.4), (m+31, 712), (m+36.4, 712), (m+36.4, 716), (m-36.4, 716), (m-36.4, 712), (m-31, 712), (m-31, 707.4), (m-26.6, 707.4), (m-26.6, 702.6), (m-31, 702.6), (m-31, 697), (m-36.4, 697)]); q = Polygon([(m-18, 704.8), (m, 694.6), (m+18, 704.8), (m, 715)]); V_80(g, q, 1.2, 0, RD); rand_80(g, q, 1.2, .6, 1.2, GR_)
    for m in (700.6, 556): v = unary_union([box(m-31.4, 696, m+31.4, 712.6), box(m-37, 702.4, m+37, 707.2)]); lint(v); q = Point(m, 704.4).buffer(8.6).union(box(m-10.6, 695.8, m+10.6, 713)); q = unary_union([Point(m-10.6, 704.4).buffer(8.6), Point(m+10.6, 704.4).buffer(8.6), box(m-10.6, 695.8, m+10.6, 713)]).intersection(lim); V_80(g, q, 1.2, 0, GN); rand_80(g, q, 1.2, .6, 1.2, GR_)
    lijst_80(g, A, B, 719.6, 731.4, 'r1.4+.6 r5.4+.2 r1.4+.8 o2.2+1.4 r1.4+.4', 0, WIT); V_80(g, (A, 723.4, B-1, 728), 2, 0, BL); g.samen(lambda: [bol(g, A+2.4+4.36*i, 725.7, 1.4, 1.4, hoog=.8, uit=1.9, mat=GL) for i in range(59)])
    # de halve deur met een ingelegd bovenvak
    for w, m, h in ((0, WIT, 1), (3, GL, 1.5), (6.4, WIT, 1.2), (9.4, GL, 1.7)): V_80(g, box(A, 740.6+w, 598.4-w, 766.4-w), h, 0, m)
    q = Polygon([(A, 746), (585, 746), (585, 750), (580, 750), (580, 757), (585, 757), (585, 761), (A, 761)]); rand_80(g, q, 1, 1.7, .6, RD)
    V_80(g, Polygon([(A, 774.6), (598.6, 774.6), (598.6, F), (587.6, F), (587.6, 787), (A, 787)]), 1.4, 0, GR_); [V_80(g, Polygon([(x, F), (x, y), (A, y), (A, y+1), (x-1, y+1), (x-1, F)]), u, 0, GR_) for x, y, u in ((598.4, 777.6, 2.4), (594.8, 781, 2), (591, 784.4, 1.8))]
    P = [(562, y0, 582.6, y1) for y0, y1 in ((791, 811.4), (815.6, 830), (834.8, 855), (859, 873.6), (877.6, 898))]; V_80(g, deur, -5, 8, HOUT, P); [vak_80(g, v, -5, 'r1.4+1 o2-1.6 r.8', HOUT, diep=8, op=(1.2, .9)) for v in P]
    # het schilderstuk met een geschilderd lijstje en palmetten
    V_80(g, (600, 731, B, 850), .4, 1, RD); rand_80(g, box(607.4, 740, 808, 841), 1.2, .4, .8, GL); vak_80(g, (612.6, 746, 803.6, 835), .5, 'r1.2+1 r1-.4 r.6-.4', GL, veld=AHORN, diep=1); prent_81(g, 'troon', (616, 748.6, 801, 833), .8, (615.6, 748.8, 800.6, 832.4))
    for x in (607.6, 657.6, 707.4, 757.4, 807.6):
        for y, t in ((741, 0), (840, 180)): g.samen(lambda: [bloemblad(g, x, y, 9.4-abs(k)*1.2, 2.8, t+24*k, 1, .4, 1, GL) for k in (-2, -1, 0, 1, 2)])
    for x, t in ((607.6, -90), (807.6, 90)): g.samen(lambda: [bloemblad(g, x, 790, 8.4-abs(k), 2.6, t+24*k, 1, .4, 1, GL) for k in (-1, 0, 1)])
    # borstwering: een fries met schijven, een lijst en blokken
    lijst_80(g, 598.6, B, 849, 853, 'r1.6+.6 r1.4+.4', 0, GR_); V_80(g, (598.6, 852.6, B, 871), .8, 0, WIT); [(g.knop(x, 860.4, 6.6, 'r1+1.2 r1-.6 k2.4+1 r1-.6', .8, ZW_)) for x in (607.6, 657.6, 707.4, 757.4, 807.6)]
    for a, b in ((614.6, 650.6), (664.8, 700.6), (714.6, 750.4), (764.4, 800.4)): q = box(a, 854, b, 867).difference(unary_union([Point(x, 860.4).buffer(9) for x in (a-6.8, b+7)])); V_80(g, q, 1.4, 0, ZW_); rand_80(g, q, 1, .8, 1.2, GL); g.samen(lambda: [krul(g, (a+b)/2+s*k, 860.4, 2.6, s, 90*(1 if k < 8 else -1), 1.3, .34, uit=1.4, mat=GL) for s in (-1, 1) for k in (4.4, 10.4)])
    lijst_80(g, 598.6, B, 869.6, 877.4, 'r2+.6 r2-.2 r1.4+.6 o2+1 r1.2+.4', 0, GR_); steen_82(g, 598.6, B, (877, 895.6), ((632.4, 682.4, 732.6, 783),), 0, GL); lijst_80(g, 598.6, B, 895, 899, 'r1.6+.6 r1.4+.4', 0, GR_); steen_82(g, 598.6, B, (898.6, F), ((607.6, 657.6, 707.4, 757.4, 807.6),), 0, GR_, 1.4)


def fig_14(g):
    A, B, F, c = 853, 1018.6, 906.6, 935.4; lim = box(A, 0, B, 1000); wand_82(g, (A, 676, B, F), WIT); vloer_80(g, 847, 1025, F, 26, GR_); trap_82(g, A, B, 680.6, 672.4, [(858, 880.6), (891.6, 979.6), (990.4, 1012.6)], 664, [(900.6, 971)], 656)
    lijst_80(g, A, B, 680, 695, 'r1.4+.6 r3+.2 r1.4+1 r1.4-.2 r4.6+.6 o2+1.6 r1.4+.4', 0, WIT); V_80(g, (A, 681.4, B, 685.6), 4, 0, RD); kralen_80(g, A, B, 683.6, 1.1, 52, 3.9, GL, .8)
    for a, b in ((824, 883.4), (905, 966), (987.6, 1047)):
        v = box(a, 701.6, b, 753); V_80(g, v.intersection(lim), .7, 0, ZW_); q = box(a+4, 705.6, b-4, 749); V_80(g, q.intersection(lim), 1.2, 0, GL); q = box(a+8, 709.6, b-8, 745); V_80(g, q.intersection(lim), 1.7, 0, ZW_); V_80(g, box(a+10, 711.6, b-10, 743).intersection(lim), 2.2, 0, GN)
    lijst_80(g, A, B, 759.6, 768, 'r1.4+.4 r2.4+.6 o2.4+1.8 r1.8+.4', 0, WIT); kralen_80(g, A, B, 765.2, .9, 60, .8, GL, .8); lijst_80(g, A, B, 777, 787, 'r1.4+.4 r2.4-.2 r1.4+.6 r2.6+1 r1.4+.4', 0, GR_)
    for x in (894.6, 976.8): g.consool(x-5, x+5, 766.6, 778, 5, 2.4, 0, WIT)
    steen_82(g, A, B, (786.6, 805, 814.6), ((870, 918, 952.4, 1000), (894, 935, 976)), 0, GL); steen_82(g, A, B, (814.6, 849), ((870, 918, 952.4, 1000),), 0, GN); steen_82(g, A, B, (849, 858.4, 878), ((894, 935, 976), (870, 918, 952.4, 1000)), 0, GL)
    for x in (A, c, B):
        d = Point(x, 831.6); q = d.buffer(15, quad_segs=16).difference(d.buffer(9.8, quad_segs=14)).intersection(lim); V_80(g, q, 1.6, 0, ZW_); V_80(g, d.buffer(10.2, quad_segs=14).intersection(lim), 1.1, 0, WIT)
        for s in (-1, 1):
            for t in (-1, 1): A < x+s*14 < B and g.samen(lambda: [bloemblad(g, x+s*10.4, 831.6+t*10.4, 8.6-abs(k)*2, 3.4, (45 if s*t < 0 else 135)+(0 if s > 0 else 180)+k*28, 1, .7, 1, ZW_) for k in (-1, 0, 1)])
        A < x < B and g.samen(lambda: [bol(g, x+12.4*math.cos(k), 831.6+12.4*math.sin(k), .8, .8, hoog=.6, uit=1.5, mat=GL) for k in (math.pi*2*i/20 for i in range(20))])
    lijst_80(g, A, B, 877.4, 883, 'r1.6+.8 r1.2-.4 r1.6+.6', 0, GR_); steen_82(g, A, B, (882.6, 897.6), ((894.6, 935.4, 976),), 0, GL); lijst_80(g, A, B, 897, 901, 'r1.6+1 r1.4-.4', 0, GR_); steen_82(g, A, B, (900.6, F), ((894.6, 935.4, 976),), 0, GR_, 1.4)


def fig_15(g):
    A, B, F = 65, 320.6, 1311; Z = (100.6, 193.4, 285.8); wand_82(g, (A, 1055, B, F), WIT); vloer_80(g, 59, 327, F, 34, GR_)
    # het hoofdgestel dat de zuilen dragen, voor de wand langs
    V_80(g, [(A, 983), (90, 983), (90, 979.6), (111, 979.6), (111, 983), (183, 983), (183, 979.6), (204, 979.6), (204, 983), (275, 983), (275, 979.6), (296, 979.6), (296, 983), (B, 983), (B, 988), (A, 988)], 34, 12, WIT); lijst_80(g, A, B, 987, 1007.6, 'r1.4+.6 r5 o3.4+2.4 r3+3 r1.4+.4 r1.4+.6 r2.4+.6', 26, WIT); V_80(g, (A, 987, B, 1055), 26, 12, WIT); V_80(g, (A, 1007.6, B, 1030), 26.6, 0, GL)
    for x in Z: V_80(g, (x-12, 1008, x+12, 1029.6), 27.6, 0, WIT); V_80(g, (x-.4, 1031, x+.4, 1055), 27, 0, GR_)
    lijst_80(g, A, B, 1029, 1055, 'r6 r1+.5 r5.4 r1+.5 r4.4 r1.6+.8 o2.6+1.6 r1.6+.6', 26, WIT)
    for x in Z: ionzuil_82(g, x, F, 1054.6, 13.8, 12.6, 13, 20, 17, 18.6)
    lijst_80(g, A, B, 1055, 1059.6, 'r1.4+.6 o2+1.2 r1', 0, WIT); V_80(g, (A, 1059, B, 1070.6), .6, 1, BL); g.samen(lambda: [palmet_82(g, A+5+10.2*i, 1069.6, 7, 7.4, .6) for i in range(25)]); lijst_80(g, A, B, 1070, 1077, 'r1.6+.6 r2.4-.2 o1.8+1 r1.2+.4', 0, GR_)
    vakken = ((A, 86.6), (114.4, 179), (207.4, 271.4), (300, B)); lim = box(A, 0, B, 2000)
    for i, (a, b) in enumerate(vakken): prent_81(g, f'doek15{i}', (a+.6, 1078, b-.6, 1146), .4, (a-6 if i else a, 1077, b+6 if i < 3 else b, 1147))
    lijst_80(g, A, B, 1146.6, 1155, 'r1.4+.6 r2.4-.2 r1.4+.6 r1.4-.2 r1.8+.6', 0, WIT); V_80(g, (A, 1154.6, B, 1163), .8, 0, RD)
    for i in range(29): x = A+8.8*i; q = LineString([(x, 1161), (x, 1156.4), (x+6.2, 1156.4), (x+6.2, 1161), (x+2.6, 1161), (x+2.6, 1158.8)]).buffer(.55, cap_style=2, join_style=2).intersection(lim); [verf_81(g, d, .8, GL) for d in delen(q)]
    lijst_80(g, A, B, 1162.6, 1190.6, 'r1.4+.6 r3.4-.2 r1.4+.6 r2+.2 r7+1.4 r1.4-.4 r2.4+1 r2+.4 r1.4-.6 r2.4-.4', 0, WIT); V_80(g, (A, 1171.6, B, 1178.4), 3.2, 0, GN)
    V_80(g, (A, 1190, B, 1238), .3, 1, WIT)
    for i, (k, xs) in enumerate(((125, 1), (217.6, 1))):
        v = (k+5, 1195.4, k+39, 1231.6); vak_80(g, v, .4, 'r1.2+1 r1-.6 r.6-.2', GL, veld=AHORN, diep=1); prent_81(g, f'luik15{i}', (k+8, 1198, k+36, 1229), .6, (k+7.8, 1198, k+36.2, 1229)); [V_80(g, (x-1.2, 1190, x+1.2, 1238), 1.6, 0, GR_) for x in (k, k+43.6)]
        for a, b in ((k-13, k-5), (k+48.6, k+60)): vak_80(g, (a, 1195.4, b, 1231.6), .4, 'r.8+.9 r.8-.5', WIT, veld=RD, diep=1)
    V_80(g, (74.6, 1190, 77, 1238), 1.6, 0, GR_); V_80(g, (309, 1190, 311.4, 1238), 1.6, 0, GR_); [V_80(g, v, 1, 0, RD) for v in ((A, 1196, 70.6, 1231), (80.6, 1196, 92, 1231), (294, 1196, 304.6, 1231), (315.4, 1196, B, 1231))]
    lijst_80(g, A, B, 1236.6, 1259, 'r1.6+.8 r3+.2 r1.4+.6 r2.4+.2 o4+1.8 r2.4+.6 r2.4-.4 r2-.4 r1.6+.4', 0, GR_)
    for a, b in ((44, 86.6), (107, 143.4), (151, 187), (200, 235.4), (242.8, 279), (300, 336)): v = box(a, 1260.6, b, 1291); w = v.intersection(lim); V_80(g, w, .7, 0, GR_); V_80(g, v.buffer(-2, join_style=2).intersection(lim), 1.3, 0, GN)
    [V_80(g, (x-1.6, 1259, x+1.6, 1295), 1.6, 0, GR_) for x in (147, 239)]; voet_82(g, A, B, 1294, F, 0, GR_, uit=3)


def fig_16(g):
    A, B, F = 785.4, 945, 1179; deur = (853.4, 1127, 878, F); nis = (822.6, 995, 909, 1029.6); wand_82(g, (A, 974, B, F), WIT, [deur, nis]); vloer_80(g, 779, 951, F, 30, GR_)
    V_80(g, (A, 942.6, B, 949), 20, 10, WIT); [V_80(g, (x-1.4, 943.6, x+1.4, 948), 20.7, 0, GR_) for x in (798, 813.4, 916.4, 932)]; lijst_80(g, A, B, 948, 965, 'r1.6+.6 r1.4+.6 r4+2 r1.6+1 o3.4+4 r2.6+1.6 r1.4+.6', 6, WIT); g.tanden(A, B, 957.6, 961, 60, 10.2, 2, .5, WIT); V_80(g, (A, 964, B, 975), 6, 10, GL); [V_80(g, (a, 965, b, 974.4), 6.8, 0, GL) for a, b in ((A, 796.6), (815, 915.6), (933.6, B))]; [V_80(g, (x-8.8, 965, x+8.8, 974.4), 8, 0, WIT) for x in (805.8, 924.4)]; lijst_80(g, A, B, 974, 988, 'r3.6 r1+.4 r3.4 r1+.4 r2.4+1.2 r1.4+.6', 6, WIT)
    ys = [988+6.42*i for i in range(28)]
    for x in (805.8, 924.4):
        lijst_80(g, x-8.4, x+8.4, 986.6, 995.6, 'r1.4+.6 r2.4-.2 o3+2.4 r1.8+.6', 4.4, WIT, 1); V_80(g, (x-8.6, 990.6, x+8.6, 993), 7, 0, GR_); V_80(g, (x-8.4, 995, x+8.4, 1163), 3.6, 0, WIT); steen_82(g, x-8.4, x+8.4, [995, *[y for y in ys if 998 < y < 1158], 1161.6], ((),), 3.6, N); lijst_80(g, x-8.4, x+8.4, 1160.6, 1171, 'r3+2 r1-.4 t2.6+.4 h2.4-1', 4, GR_, 1); V_80(g, (x-10.6, 1170.6, x+10.6, F), 6, 0, GR_)
    lat = [y for y in ys if 992 < y < 1040]; [steen_82(g, a, b, [988, *lat, 1040], ((),), 0, N) for a, b in ((A, 797.4), (814.2, 822.6), (909, 916), (932.8, B))]
    g.omlijst(nis, 'r1.4+1 r1.4-.4 r1.4+.6', 0, 0, WIT); V_80(g, (822, 994, 910, 1030), -3, 10, BL); relief_82(g, 'fries16', (823.4, 993, 908.6, 1029.4), -3, 4, MARMER, .4, (822.8, 992, 908.8, 1029.6)); V_80(g, (822.6, 1030, 909, 1038), 1.2, 0, BL); g.samen(lambda: [bloemblad(g, 825+4.2*i, 1036.6, 5.6, 2.4, 0, .9, 1.2, 1, GL) for i in range(20)])
    for a, b in ((A, 797.4), (814.2, 916), (932.8, B)): lijst_80(g, a, b, 1039, 1060, 'r2+.6 r2+.4 r2.4+.6 r5-.2 r1.6+1 r3+1.6 r1.6+.6 r1.6+.4', 0, WIT); lijst_80(g, a, b, 1131, 1142.6, 'r1.6+.6 r3-.2 r1.4+.6 o2.6+1.6 r1.6+.4', 0, WIT) if not (a < 850 < b) else [lijst_80(g, p, q, 1131, 1142.6, 'r1.6+.6 r3-.2 r1.4+.6 o2.6+1.6 r1.6+.4', 0, WIT) for p, q in ((a, 845.6), (885.6, b))]
    g.samen(lambda: [g.knop(x, 1049.6, 1.5, 'r.4+.6 k1+.6', 2.4, GL) for x in (831, 848, 865, 882, 899)])
    # drie marmeren tafels met namen
    for x in (832, 865, 897.6):
        y1 = 1131 if x != 865 else 1112; v = (x-12.4, 1059.8, x+12.4, y1); V_80(g, v, 1.6, 0, MARMER); rand_80(g, box(*v), 1, 1.6, .7, GR_); g.samen(lambda: [palmet_82(g, x, 1069.4, 6, 7, 1.6), *[bloemblad(g, x+s*7.4, 1069.4, 8, 3, 0, 1, 1.6, 1, GL) for s in (-1, 1)]]); V_80(g, (x-9.4, 1071.6, x+9.4, 1073.6), 2.1, 0, GR_)
        for i in range(16):
            y = 1080+3.05*i
            if y < y1-4: [V_80(g, sorted_81(x+s*.9, x+s*(9.6-(i*7 % 3)), y, y+1.2), 2, 0, GR_) for s in (-1, 1)]
        V_80(g, (x-.5, 1076, x+.5, y1-3), 2.2, 0, GL)
    for a, b in ((845.6, 851.4), (878.6, 884)): steen_82(g, a, b, [1060, *[y for y in ys if 1062 < y < 1108], 1112], ((),), 0, N)
    [steen_82(g, a, b, [1060, *[y for y in ys if 1062 < y < 1128], 1131], ((),), 0, N) for a, b in ((A, 797.4), (814.2, 819), (910.6, 916), (932.8, B))]
    for a, b in ((A, 795), (816.4, 845.6), (885.6, 913.8), (935, B)): steen_82(g, a, b, (1142.4, 1148.6, 1155, 1161), ((),), 0, N); voet_82(g, a, b, 1160.6, F, 0, GR_, uit=1.6)
    # het deurtje met een fronton
    P = rijen_80([(855.6, 863.6), (867.8, 875.8)], [(1133, 1159), (1163, 1173.6)]); deur_80(g, deur, P, -5, 'r1+.8 o1.2-1.4 r.4', HOUT, vleugels=2, naad=.8); g.omlijst(deur, 'r1.4+1 r1.4+.6 r1.6+.6 r1+.4', 0, 0, WIT); lijst_80(g, 848, 883.4, 1119, 1125.6, 'r1.4+.6 o2+1.6 r1.6+1 r1.2+.4', 1.6, WIT, 1); V_80(g, [(849, 1119.4), (865.6, 1113.4), (882.4, 1119.4)], 2.4, 0, WIT); [V_80(g, LineString([(865.6, 1112.4), (865.6+s*17.4, 1118.8)]).buffer(.9, cap_style=2), 4.4-.3*(s > 0), 0, WIT) for s in (-1, 1)]; g.samen(lambda: [palmet_82(g, 865.6, 1113, 6, 6, 2.4), *[palmet_82(g, 865.6+s*16.6, 1119, 5, 5, 2.4) for s in (-1, 1)]])


def fig_17(g):
    A, B, F, c = 952.4, 1046.8, 1180.8, 999.4; wand_82(g, (A, 935, B, F), WIT); vloer_80(g, 947, 1052, F, 26, GR_); lijst_80(g, A, B, 928.6, 949.6, 'r1.4+.4 r4-.2 r1.4+.6 r1.4+.8 r5.4+.2 o3+2.4 r2+1 r1.8+.6', 0, WIT)
    V_80(g, (A, 949, B, 976.6), .8, 1, GN); relief_82(g, 'fries17', (964.6, 948.8, 1034.6, 987.4), 2.2, 4, MARMER, .4); V_80(g, (964, 949, 1035, 988.4), 2.2, 0, GN)
    for a, b in ((A+.4, 963.6), (1035.4, B-.4)): x = (a+b)/2; vaas_80(g, x, 974.6, 13, 3.4, .8, GL, 0); g.samen(lambda: [krul(g, x+s*3.2, 957, 2.4, s, 90, 1.3, .36, uit=.8, mat=GL) for s in (-1, 1)]); g.samen(lambda: [bloemblad(g, x, 962, 9, 2.8, 24*k, 1, .8, 1, GL) for k in (-1, 0, 1)]); lijst_80(g, a-.4, b+.4, 974, 978, 'r1.4+.6 r1.4+.4', 0, WIT)
    lijst_80(g, 964, 1035, 987.6, 1023.6, 'r5.6 r1.2+.6 r5.4 r1.2+.6 r3.6 r1.6+.8 r1.6+.4 r1.6-.6 r3.4+1 r1.2-.4 r2+.8 r1.4+.6 r1.6+.4', .6, WIT); y_ = (978, 988.6, 1000, 1011.4, 1023, 1034.6, 1046, 1057, 1068.4, 1079.4, 1090.4, 1101.4, 1112.4, 1123.4, 1134.4, 1145.6); [steen_82(g, a, b, y_, ((),), 0, N) for a, b in ((A, 963.8), (1035.2, B))]; [steen_82(g, a, b, y_[4:], ((),), 0, N) for a, b in ((964.2, 971.6), (1027.4, 1034.8))]
    # de gedenktafel met vier knoppen; de letters staan als regels
    tafel = Polygon([(972.4, 1145), (972.4, 1131), (974, 1127), (974, 1041), (972.4, 1037), (972.4, 1023.4), (984, 1023.4), (986, 1025), (1013, 1025), (1015, 1023.4), (1026.8, 1023.4), (1026.8, 1037), (1025.2, 1041), (1025.2, 1127), (1026.8, 1131), (1026.8, 1145), (1015, 1145), (1013, 1143.4), (986, 1143.4), (984, 1145)]); V_80(g, tafel, 2.4, 0, MARMER); rand_80(g, tafel, 1.2, 2.4, .8, GR_); [g.knop(x, y, 2.7, 'r.6+.8 k2+1.4', 2.4, KOPER) for x in (977.8, 1021.2) for y in (1029, 1138)]
    for y, w in ((1041, 24), (1047.6, 9), (1054, 23), (1061.8, 22), (1069.4, 23.6), (1077, 17), (1085, 25), (1092.8, 17), (1100, 6), (1106.4, 24), (1115, 25), (1123, 21.6), (1129.6, 26)): V_80(g, (c-w/2, y-1, c+w/2, y+1), 2.8, 0, GR_)
    [voet_82(g, a, b, 1144.6, 1153, 0, GR_, uit=2) for a, b in ((A, 968), (1031, B))]; dek_82(g, 967, 1031.6, 1144.6, 1152, 2, GR_, 1, 3); lijst_80(g, 966, 1032.6, 1151, 1158, 'r1.6+1 r3-.4 r1.6+1', 2, WIT, 1); V_80(g, (968.4, 1157, 1030, 1172), 3, 0, WIT); vak_80(g, (971, 1159.6, 1027.4, 1169.6), 3, 'r.8+.9 r.8-.5', WIT, veld=GN, diep=0); [V_80(g, v, .8, 0, GL) for v in ((A, 1158.4, 968.4, 1171), (1030, 1158.4, B, 1171))]; [lijst_80(g, a, b, 1155.6, 1158.6, 'r1.4+.8 r1.4+.4', 0, GR_) for a, b in ((A, 968), (1031, B))]; lijst_80(g, A, B, 1170.4, F, 'r6.6+3 r1.4-.6 r1.6+.6', 1, GR_)


def fig_18(g):
    A, B, F, c = 824.4, 1005, 1337.4, 914.6; lim = box(A, 0, B, 2000); deur = (893, 1249, 936.4, F-6); V = [(862, 1222, 881.6, 1245.6), (947.4, 1222, 966.4, 1245.6), (862, 1256.6, 881.6, 1318), (947.4, 1256.6, 966.6, 1318)]; wand_82(g, (A, 1213, B, F), WIT, [deur, *V]); vloer_80(g, 818, 1011, F, 26, GR_)
    plafond_82(g, A, B, [(0, 1221), (1, 1220), (1, 1218.4), (2.4, 1217), (2.4, 1215), (4, 1213.6)], [(A, 846), (860.6, 969), (983, B)], 1206, 20, WIT); [spiegel_82(g, v, 0, WIT, GN, 'r1.4+.9 o2.4-1.6 r1+.3 r.6-.5') for v in V]
    for x in (853.2, 975.6): V_80(g, (x-6.2, 1219, x+6.2, 1322), 3, 0, WIT); vak_80(g, (x-4.4, 1235, x+4.4, 1318), 3, 'r.8+.9 r.8-.5', WIT, veld=RD, diep=0); bladkap(g, x-6, x+6, 1230, 1217.6, 3, WIT); lijst_80(g, x-6.2, x+6.2, 1229.6, 1233, 'r1.4+.6 r1.4+.4', 3, WIT, 1); lijst_80(g, x-6.2, x+6.2, 1320, 1330, 'r3+2 t2.4+.4 r1-.6 h2.4-1', 3, GR_, 1); V_80(g, (x-8.4, 1328.6, x+8.4, F), 5, 0, GR_)
    for a, b in ((A, 847), (859.4, 884.4), (944, 969.4), (981.8, B)): lijst_80(g, a, b, 1249, 1257, 'r1.6+.6 r1.6-.2 o2.6+1.6 r1.6+.4', 0, GR_) if a in (859.4, 944) else None; voet_82(g, a, b, 1320, F, 0, GR_, uit=2)
    # opzij een halve deur en een vak dat om een ronde schijf heen gaat
    for s, a, b in ((1, A, 847), (-1, 981.8, B)):
        o = A if s > 0 else B; p = lambda x0, y0, x1, y1: sorted_81(o+s*x0, o+s*x1, y0, y1); v = box(*p(3.4, 1257, 18.6, 1318)).difference(Point(o, 1256).buffer(12)); rand_80(g, v, 1.6, 0, 1.1, GR_); V_80(g, v.buffer(-2.6), .5, 0, GN); q = [(o, 1238), (o+s*17, 1238), (o+s*17, 1250), (o+s*22, 1250)]; g.lijst(q[::s], 'r1.4+.8 r1.4+.6 r1.4+.6', 0, 0, GR_); d = Point(o, 1254.6); V_80(g, d.buffer(10.4, quad_segs=12).difference(d.buffer(6.6, quad_segs=10)).intersection(lim), 2, 0, GR_); V_80(g, d.buffer(7, quad_segs=10).intersection(lim), 1, 0, RD); lijst_80(g, *sorted((o+s*10.6, o+s*22.4)), 1249.4, 1256, 'r1.4+.6 r1.4-.2 o2+1.4 r1.4', 0, GR_)
    # de deur met een segmentvormig fronton, een schild en festoenen
    P = [vorm_81(x, 13.4, 1251.6, 1296.6) for x in (902.8, 926.6)]+[vorm_81(x, 13.4, 1299, 1306) for x in (902.8, 926.6)]+[vorm_81(x, 13.4, 1309.6, 1327.6) for x in (902.8, 926.6)]; deur_80(g, deur, P, -5, 'r1+.8 o1.2-1.4 r.4', HOUT, vleugels=2, naad=2.2); [rand_80(g, unary_union([box(x-4, 1259, x+4, 1289), affinity.scale(Point(x, 1259).buffer(4), 1, 1.4), affinity.scale(Point(x, 1289).buffer(4), 1, 1.4)]), .9, -5.6, 1.2, HOUT) for x in (902.8, 926.6)]
    g.omlijst(deur, 'r1.6+1 r1.4+.6 o3+1.4 r1.6+.6 r1-.6', 0, 0, GR_); V_80(g, (882, 1230, 947.4, 1244), 1.4, 0, WIT); lijst_80(g, 879, 950.4, 1228.4, 1234, 'r1.4+.6 o2.4+1.8 r1.6+.6', 1.4, WIT, 1); V_80(g, [(878.6, 1229.6), *segment_81(c, 36, 1229, 1221.6), (950.6, 1229.6)], 1.4, 0, WIT); g.lijst(segment_81(c, 36.4, 1228.6, 1221.6), 'r1.4+2 r1.2-.6 r1.4+1', 1.4, 0, WIT)
    V_80(g, affinity.scale(Point(c, 1236).buffer(1, quad_segs=10), 5, 6.4), 3.4, 0, WIT); rand_80(g, affinity.scale(Point(c, 1236).buffer(1, quad_segs=10), 5, 6.4), 1, 3.4, 1, WIT); bol(g, c, 1236, 3.4, 4.6, hoog=2.4, uit=3.2, mat=GL); g.samen(lambda: [bloemblad(g, c, 1231, 8-abs(k)*1.6, 3.4, 34*k, 1.4, 4.4, 1, WIT) for k in (-1, 0, 1)]); [steel(g, vloei([(c+s*5, 1231), (c+s*12, 1234.6), (c+s*20, 1236), (c+s*28, 1242)], 5), 2.6, 1.4, 1.4, 2.4, WIT) for s in (-1, 1)]; [krul(g, c+s*7.4, 1229.4, 2.6, s, 90, 1.4, .36, uit=2, mat=WIT) for s in (-1, 1)]; [slinger(g, c+s*7, 1232, c+s*27, 1241.6, 2, 2, 1.6, WIT, 0) for s in (-1, 1)]


def fig_19(g):
    A, B, F = 76, 198.6, 1505; lim = box(A, 0, B, 2000); wand_82(g, (A, 1375, B, F), MARMER); vloer_80(g, 70, 204, F, mat=GR_); plafond_82(g, A, B, [(0, 1377), (1, 1376), (1, 1374.6), (2.6, 1373), (2.6, 1371), (4.4, 1369.6)], [(80, 100), (115.6, 158), (177.6, 196)], 1364.4, 18, WIT, stap=1.8)
    for a, b in ((A, 103), (112, 164), (173.6, B)): lijst_80(g, a, b, 1377, 1382.6, 'r1.6+.6 o2.4+1.6 r1.6+.4', 0, GR_)
    vorm = lambda c, w, k, y0, y1, h: unary_union([box(c-w, k, c+w, 2852-k), box(c-h, y0+h, c+h, y1-h), Point(c, y0+h).buffer(h, quad_segs=12), Point(c, y1-h).buffer(h, quad_segs=12)])
    for c in (77.4, 137.8, 198.6): bui, bin_ = vorm(c, 19.8, 1401, 1386, 1466, 15.6), vorm(c, 10.8, 1410.4, 1395, 1457, 6.2); V_80(g, bui.intersection(lim), 1.2, 0, ZW_); rand_80(g, bui.intersection(lim), 1, 1.2, .6, GL); V_80(g, bin_.intersection(lim), 1.8, 0, GN); rand_80(g, bin_.intersection(lim), 1, 1.8, .7, GL)
    for x in (107.6, 168.8): pil_82(g, x-5.4, x+5.4, 1381, 1470, 2.4, 13, 7.4, 5, MARMER); V_80(g, (x-5.4, 1375.4, x+5.4, 1381.4), 3, 0, MARMER); V_80(g, (x-8.6, 1469, x+8.6, F), 2, 0, GR_)
    dek_82(g, A, B, 1469, 1478, 0, GR_, uit=2.4); steen_82(g, A, B, (1477.6, 1502), ((98.4, 115.6, 159, 176),), 2.1, GR_, .8); lijst_80(g, A, B, 1501.6, F, 'r2+3 r1.4-.6', 0, GR_)


def fig_20(g):
    A, B, F, c = 220.6, 390.4, 1505, 305.4; deur = (290, 1420.6, 320.8, 1497); wand_82(g, (A, 1369, B, F), WIT, [deur, (231, 1376, 274.4, 1398), (288, 1376, 322.6, 1398), (337.6, 1376, 380.6, 1398)]); vloer_80(g, 214, 397, F, mat=GR_); plafond_82(g, A, B, [(0, 1373), (1.4, 1372), (1.4, 1369.6), (3, 1368)], [(228, 276.6), (285.6, 325.6), (334, 370)], 1359.6, 20, WIT)
    # boven: geschilderde vakken tussen kleine zuiltjes
    for i, (a, b) in enumerate(((231, 274.4), (288, 322.6), (337.6, 380.6))): v = (a, 1376, b, 1398); q = Polygon([(a-3, 1400), (a-3, 1377), (a, 1373.6), (b, 1373.6), (b+3, 1377), (b+3, 1400)]); rand_80(g, q, 1.2, 0, 1, WIT); vak_80(g, v, .1, 'r.8+.6 r.8-1.4', WIT, veld=RD, diep=8); snij_80(g, f'fries20{i}', (a+1.6, 1377.6, b-1.6, 1396.4), -.8, 1.2, 1, GL, box(a+2, 1378, b-2, 1396), niveau=.6)
    for x in (281, 330): g.zuil(x, 1400.6, 1373, 3.4, 'korinthisch', 4, 0, kap=7, voet=4, mat=MARMER)
    lijst_80(g, A, B, 1400, 1412, 'r1.4+.6 r1.4+.4 o2.6+1.4 r2.4+.4 r2.6-1.4 r1.4+.6', 0, WIT); V_80(g, (A, 1411.4, B, 1419), .6, 0, BL)
    for i, (a, b) in enumerate(((227, 281), (291, 319.6), (329, 383))): snij_80(g, f'rank20{i}', (a, 1411.8, b, 1418.4), .5, 1, 1, GL, niveau=.45)
    lijst_80(g, A, 282, 1418.6, 1422, 'r1.4+.6 r1.4+.4', 0, WIT); lijst_80(g, 328.6, B, 1418.6, 1422, 'r1.4+.6 r1.4+.4', 0, WIT)
    for a, b in ((A, 227), (384, B)): V_80(g, (a, 1384, b, 1470), 3, 0, WIT); [V_80(g, (a+(b-a)*k-.6, 1387, a+(b-a)*k+.6, 1467), 3.7, 0, WIT) for k in (.25, .5, .75)]; dek_82(g, a, b, 1373, 1384.6, 3, WIT, uit=2.6); V_80(g, (a, 1469.6, b, 1485), 4, 0, WIT); V_80(g, (a, 1484.6, b, F), 5, 0, GR_)
    for x in (285.6, 325.4): V_80(g, (x-3, 1412, x+3, 1485.6), 2.6, 0, WIT); g.knop(x, 1415.6, 2.4, 'r.6+.8 k1.4+.8', 2.6, GL); V_80(g, (x-1.4, 1421, x+1.4, 1482), 3.1, 0, GL)
    deur_80(g, deur, [(294, 1424, 316.8, 1464.6), (294, 1469, 316.8, 1495.6)], -4, 'r1.4+1 r1.2-.5 o2.2-1.4 r1+.5 r.6-.4', HOUT, op=(.8, .7)); g.omlijst(deur, 'r1.2+.6 r1-.3', 0, 0, WIT); V_80(g, (289, 1496.6, 321.8, F), 6, 0, GR_); V_80(g, (289, 1500.6, 321.8, F), 9, 0, GR_)
    for a, b in ((230.4, 245), (247.8, 262.4), (265, 280), (331, 346.6), (348.8, 363.4), (366, 381.6)): V_80(g, (a+.4, 1423.8, b-.4, 1467), .9, 0, GN); rand_80(g, (a+.4, 1423.8, b-.4, 1467), 1, .9, .7, WIT); V_80(g, (a+.4, 1470.4, b-.4, 1479), .9, 0, GL); rand_80(g, (a+.4, 1470.4, b-.4, 1479), .9, .9, .7, WIT)
    for a, b in ((227, 289), (322, 384)): dek_82(g, a, b, 1466.6, 1470.4, 0, GR_, uit=1.4); dek_82(g, a, b, 1479, 1485.6, 0, WIT, uit=2); V_80(g, (a, 1485, b, F), 1.4, 0, ZW_); V_80(g, (a, 1500, b, F), 2.4, 0, ZW_)


def fig_21(g):
    A, B, F, c = 410, 530, 1505, 470; wand_82(g, (A, 1350, B, F), WIT); vloer_80(g, 404, 536, F, mat=GR_); lijst_80(g, A, 519, 1337, 1351.6, 'r1.4+.4 r1.4+.8 r4+.4 r1.4+1.6 o3+2.6 r2+.8 r1.4+.4', 0, WIT, 0); g.tanden(A, 519, 1342.4, 1346, 36, 3.6, .5, .5, WIT)
    V_80(g, (420, 1351, 520.6, 1369.6), .5, 0, WIT); [V_80(g, box(a, 1355.4, b, 1365.6).difference(Point(c, 1360.4).buffer(6.6)), 1.2, 0, RD) for a, b in ((424, c), (c, 517.4))]; ring_80(g, c, 1360.4, 5.4, 'r1+1.2 r.8-.6 k2+.8', .5, GL)
    for x in (414.8, 526): V_80(g, (x-4, 1351, x+4, 1369), 2.6, 0, WIT); acanthus_80(g, x, 1352.4, 1367, 7, 2.6, GL)
    lijst_80(g, 418.6, 521.6, 1368.6, 1380.4, 'r1.2+.6 r2-.2 r1.4+.6 r3-.2 o2.4+1.6 r1.6+.6', 0, GR_); g.samen(lambda: [g.knop(x, 1378, 1.6, 'r.5+.5 k1+.6', 1.2, GL) for x in (430, 456, 484, 510.6)])
    # het marmeren vak met een ovale spiegel
    V_80(g, (419.4, 1383, 520, 1452), .5, 0, GL); band = box(425, 1386, 517, 1449).difference(box(435.4, 1397.4, 505.6, 1437.6)); V_80(g, band, 1.2, 0, WIT); V_80(g, (437.4, 1399, 503.6, 1436), 1, 0, GN)
    for x in (430.6, 510): [(V_80(g, (x-4.8, y-5, x+4.8, y+5), 2, 0, ZW_), rand_80(g, (x-4.8, y-5, x+4.8, y+5), .9, 2, .7, GL), g.knop(x, y, 2, 'r.5+.6 k1.4+.7', 2, GL)) for y in (1391.4, 1443.8)]; [V_80(g, (x+d-.6, 1398.6, x+d+.6, 1436.4), 1.9, 0, ZW_) for d in (-3, 3)]
    for y0, y1, y2, y3 in ((1387, 1389.4, 1394.4, 1396.8), (1438, 1440.4, 1445.4, 1447.8)): [V_80(g, (a, p, b, q), 1.9, 0, ZW_) for a, b in ((437, 455), (485.4, 504)) for p, q in ((y0, y1), (y2, y3))]
    o = affinity.scale(Point(c, 1420).buffer(1, quad_segs=24), 18, 24.4); V_80(g, o, 2.6, 0, WIT); rand_80(g, o, 2, 2.6, 1.4, WIT); V_80(g, o.buffer(-3), 3.2, 0, RD); V_80(g, [(455, 1385.6), (485, 1385.6), (482, 1392), (474, 1398), (466, 1398), (458, 1392)], 3, 0, ZW_); [krul(g, c+s*11.6, 1390.6, 3.4, s, 90, 1.5, .34, uit=3, mat=GL) for s in (-1, 1)]; [krul(g, c+s*17.6, 1402, 2.8, s, 0, 1.4, .34, uit=1.6, mat=ZW_) for s in (-1, 1)]; g.samen(lambda: [bloemblad(g, c, 1398, 11, 4, 28*k, 1.2, 3, 1, GL) for k in (-1, 0, 1)]); V_80(g, (450.6, 1443.8, 489.4, 1448.4), 3, 0, WIT)
    lijst_80(g, 418.6, 521.6, 1451, 1460.6, 'r1.6+.6 r3-.2 r1.6+.8 o2.6+1.6 r1.6+.6', 0, ZW_)
    V_80(g, (419, 1460, 521, 1495), .5, 0, ZW_)
    for y0, y1, X in ((1463, 1471.4, [(420.6, 437.4), (441, 458), (461.6, 478.4), (482, 498.6), (502.4, 519)]), (1474.4, 1482.6, [(420.6, 428), (431, 447.6), (451.4, 468), (471.8, 488.4), (492, 508.8), (512.4, 519)]), (1485, 1492, [(420.6, 437.4), (441, 458), (461.6, 478.4), (482, 498.6), (502.4, 519)])): [(V_80(g, (a, y0, b, y1), 1.2, 0, WIT), V_80(g, (a+1.4, y0+1.4, b-1.4, y1-1.4), 1.8, 0, GL)) for a, b in X]
    pil_82(g, 411, 418.6, 1368.6, 1494, 3, 11, 6, 3, WIT); pil_82(g, 521.8, B, 1376, 1454, 3, 22, .6, 3, WIT); V_80(g, (521.4, 1453, B, 1495), 4, 0, WIT); vak_80(g, (523, 1457, 528.6, 1491), 4, 'r.8+.9 r.8-.5', WIT, veld=GN, diep=0); lijst_80(g, A, B, 1493.6, F, 'r5+4 r1.4-.6 r2+.6 r1.6-1.2 r1.4-.6', 0, GR_)


def fig_22(g):
    A, B, F, c = 551, 733.4, 1505, 641.6; wand_82(g, (A, 1350, B, F), MARMER); vloer_80(g, 545, 740, F, mat=GR_); lijst_80(g, A, B, 1325, 1350.4, 'r1.4+.6 r1.6-.2 r1.4+.6 r2.4+.2 r1.6+.8 r5+.6 o4+3 r1.4+.6 r3+.4 r1.6+.6', 0, WIT); g.tanden(A, B, 1334, 1338.6, 36, 5.4, 1, .55, WIT); lijst_80(g, A, B, 1363, 1375, 'r1.4+.6 r1.6-.2 r1.4+.6 o3.4+2 r2.6+.6 r1.4+.4', 0, WIT)
    # het vierkante vak met een ronde spiegel
    v = box(604, 1380, 680, 1455.4); V_80(g, v, .8, 0, GL); rand_80(g, v, 1.2, .8, .8, GR_); g.knop(c, 1417.6, 37.4, 'r1.4+1.2 r2-.4 r1.4+.8 o3+1.4 r2-.4 r1.4+.6 r1.4-1.6', .8, GR_); V_80(g, Point(c, 1417.6).buffer(24, quad_segs=24), 2.8, 0, GN); [g.knop(x, y, 3.4, 'r.8+.8 r.6-.4 k2+.7', .8, RD) for x in (607.8, 676.4) for y in (1383.4, 1452)]
    V_80(g, [(630, 1383), (636, 1376), (c, 1373), (647.2, 1376), (653, 1383), (646, 1387), (c, 1392), (637, 1387)], 4.4, 0, GR_); g.samen(lambda: [bloemblad(g, c, 1391, 16-abs(k)*3, 4, 30*k, 1.4, 4.4, 1, GL) for k in (-1, 0, 1)]); [krul(g, c+s*9, 1380, 3, s, 90, 1.4, .34, uit=4.4, mat=GL) for s in (-1, 1)]
    for x in (592.4, 691): q = vorm_81(x, 13.6, 1380, 1456, 'schuin', 3); V_80(g, q, .8, 0, RD); rand_80(g, q, 1.4, .8, .8, GR_)
    for x in (567.6, 717):
        v = box(x-14, 1380, x+14, 1455.4); rand_(g, v, 'r1.4+1 r1.4-.4 r1.4+.4 r1-1', 0, 1, GR_); V_80(g, v.buffer(-4.6, join_style=2), .6, 0, GL); o = affinity.scale(Point(x, 1395).buffer(1, quad_segs=12), 5, 8.4); V_80(g, [(x-9, 1384), (x+9, 1384), (x+6, 1388), (x-6, 1388)], 1.8, 0, ZW_); V_80(g, o, 1.6, 0, WIT); rand_80(g, o, 1.2, 1.6, 1, ZW_); borstbeeld_81(g, x, 1395, 2.6, 4.4, 1.4, MARMER); g.samen(lambda: [bloemblad(g, x, 1403+i*4, 6, 3.4, 180+t, 1, .6, 1, ZW_) for i in range(2) for t in (-24, 0, 24)])
    lijst_80(g, A, B, 1460.4, 1471, 'r1.6+.6 r2-.2 r1.4+.8 o3+1.8 r1.8+.6', 0, GR_); steen_82(g, A, B, (1470.6, 1480.4), ((),), 0, GL); lijst_80(g, A, B, 1480, 1486, 'r1.6+1 r1.4-.4 r1.4+.6 r1.4-.2', 0, GR_); V_80(g, (A, 1485.6, B, F), 1.6, 0, GR_)


def fig_23(g):
    A, B, F = 779.4, 882.4, 1506; lim = box(A, 0, B, 2000); wand_82(g, (768.6, 1368, B, F), WIT, [box(m-9.4, 1382.4, min(m+9.4, B), 1417.4) for m in (795.6, 824, 852.4, 881)]); vloer_80(g, 750, 889, F, 26, GR_); trap_82(g, A, B, 1370.4, 1366, [(783, 806.6), (811.6, 835), (840, 863.6), (868, B)], 1361, (), 0, 16)
    lijst_80(g, A, B, 1368, 1381, 'r1.6+.6 r2-.2 r1.4+.8 o3+2.4 r2.4+.8 r1.8+.4', 0, WIT)
    for m in (795.6, 824, 852.4, 881): q = box(m-10.6, 1380.6, m+10.6, 1420); rand_80(g, q.intersection(lim), 1.2, 0, .9, WIT); v = box(m-9.4, 1382.4, m+9.4, 1417.4); vak_80(g, v, .1, 'r1.4+1 o1.6-.8 r.8-.8', GR_, veld=GN, diep=8, knip=lim)
    for x in (809.8, 838.2, 866.6): g.consool(x-3.4, x+3.4, 1379.6, 1390, 4, 1.6, 0, WIT); V_80(g, (x-3, 1389, x+3, 1420.6), 1.2, 0, WIT); V_80(g, (x-1.4, 1392, x+1.4, 1418), 1.7, 0, RD); lijst_80(g, x-3.4, x+3.4, 1417, 1424.6, 'r2+.8 r1.4+.4 o2-.6', .8, WIT, 1)
    lijst_80(g, A, B, 1419.6, 1425, 'r1.4+.6 r1.4-.2 r1.6+.6', 0, GR_)
    for a, b in ((783.4, 806), (813, 834.6), (841.6, 863), (870, B)): V_80(g, (a, 1427, b, 1433.6), 1, 0, ZW_)
    V_80(g, (A, 1433.4, B, 1489), .4, 0, GR_)
    L_ = [(1434.4, 1440.4, ((788, 802.4), (816.8, 830.6), (845, 859), (873.4, B))), (1442.4, 1449, ((A, 789.4), (792, 797), (799.4, 820), (822, 826.6), (828.4, 849), (851.4, 856), (857.6, 877), (879.4, B)))]+[(y, y+5.6, X) for y, X in ((1450.8, 0), (1458.8, 1), (1466.4, 0), (1474.2, 1), (1481.8, 0))]
    for y0, y1, X in L_: X = X if isinstance(X, tuple) else L_[1][2] if X else ((A, 786), (788.6, 802.4), (804.6, 815), (817, 830.8), (833, 844), (846, 859), (861.4, 872.4), (874.6, B)); [V_80(g, (a, y0, b, y1), 1.2, 0, GL if b-a > 6 else RD) for a, b in X]
    V_80(g, (A, 1488.4, B, F), 1.8, 0, GR_); V_80(g, [(868.6, 1499), (870, 1495), (876, 1493), (B, 1492.4), (B, F), (870, F), (870, 1501), (868.6, 1500.4)], 9, 0, GR_); lijst_80(g, 869.6, B, 1498.6, 1501.6, 'r1.4+1 r1.4+.4', 9, GR_)
    # links de pijler van het portaal, met zijn kapiteel en voet
    V_80(g, (757.6, 1384, 769, 1478), 16, 12, WIT); lijst_80(g, 757.6, 769, 1369.6, 1385.6, 'r1.4+.6 r2.4-.2 r1.6+.8 o4+2.6 r1.6+.4 r2.4-.4 r2.4-1.6', 16, WIT, 1); lijst_80(g, 757.6, 769, 1476, 1494, 'r8+1 r1.6-.4 t3+.8 r1.4-.4 h3-1', 16, WIT, 1); V_80(g, (755, 1493, 769, F), 18, 12, GR_); V_80(g, (760, 1390, 766.6, 1472), 16.7, 0, GN)


def fig_24(g):
    A, B, F, c = 906, 1031.6, 1508, 968.6; wand_82(g, (A, 1379, B, F), WIT, [(921.6, 1400.8, 943.6, 1444), (993.4, 1400.8, 1018.6, 1444)]); vloer_80(g, 900, 1038, F, mat=GR_); plafond_82(g, A, B, [(0, 1381), (1, 1380.4), (1, 1379.6), (2.4, 1379)], [(913.6, 1024)], 1370, 20, WIT)
    for a, b in ((915.4, 944.6), (946.4, 953.6), (956, 981), (983.4, 989.6), (992, 1021.6)): vak_80(g, (a, 1381.4, b, 1389.6), .1, 'r1.2+.9 r1-.4', GR_, veld=RD, diep=8)
    for x, s in ((A, 1), (B, -1)): V_80(g, sorted_81(x, x+s*7, 1381, 1391), 2, 0, WIT); d = Point(x, 1386.4); V_80(g, d.buffer(4.6, quad_segs=10).difference(d.buffer(2.4)).intersection(box(A, 0, B, 2000)), 2.8, 0, GR_)
    lijst_80(g, A, B, 1390.6, 1400, 'r1.4+.6 r2-.2 r1.4+.6 o3+2 r1.8+.4', 0, GR_)
    for a, b in ((921.6, 943.6), (993.4, 1018.6)): q = vorm_81((a+b)/2, b-a+5.4, 1398.6, 1446.4, 'schuin', 3); rand_80(g, q, 1.2, 0, .9, WIT); vak_80(g, (a, 1400.8, b, 1444), .1, 'r1.6+1 r1.4-.4 o1.8-.8 r.8-.6', GR_, veld=GN, diep=8)
    for x in (916.4, 950.2, 987, 1022): pil_82(g, x-3.4, x+3.4, 1399, 1448.6, 1.8, 12, 7, 2, WIT)
    for x, s in ((A, 1), (B, -1)): V_80(g, sorted_81(x, x+s*5.6, 1399, 1488), 3, 0, WIT); V_80(g, sorted_81(x+s*1.4, x+s*4, 1402, 1485), 3.6, 0, GL)
    # de ronde schijf met een palmet, loof en krullen
    q = Polygon([(956, 1448), (954.6, 1400), (982, 1400), (981, 1448)]); rand_80(g, vorm_81(c, 27, 1399, 1448, 'schuin', 3), 1.2, 0, .9, WIT); g.knop(c, 1424.6, 14, 'r1.4+1.6 k3.4+1 r1.2-1 r1.6+.6 r1-.8', .6, GR_); V_80(g, Point(c, 1424.6).buffer(6.6, quad_segs=12), 1.4, 0, RD); g.knop(c, 1424.6, 2.8, 'r.8+.8 k1.8+1', 1.4, GL); g.samen(lambda: [bloemblad(g, c+2.6*k, 1412, 11-abs(k)*2, 4, 22*k, 1.4, 1.4, 1, GR_) for k in (-2, -1, 0, 1, 2)]); [krul(g, c+s*11.6, 1414, 2.4, s, 90, 1.4, .36, uit=1, mat=GR_) for s in (-1, 1)]
    for s in (-1, 1): loofblad(g, vloei([(c, 1439), (c+s*5, 1444), (c+s*10, 1443), (c+s*13, 1437)], 4), 5, 5, .4, s, GR_, 1.6)
    lijst_80(g, 911.6, 1026, 1447.6, 1456, 'r1.6+.8 r1.6-.2 o2.6+1.6 r1.6+.4', 0, GR_)
    for y0, y1, X in ((1455, 1465, (914, 951, 987.4, 1024)), (1466, 1475.6, (911.8, 931.6, 969, 1006, 1026)), (1476.6, 1487, (914, 951, 987.4, 1024))):
        for a, b in zip(X, X[1:]): V_80(g, (a+.7, y0+.3, b-.7, y1-.3), 1, 0, GR_); V_80(g, (a+2.4, y0+2, b-2.4, y1-2), 1.6, 0, GL)
    lijst_80(g, A, B, 1486.6, F, 'r14+3 r1.4+.6 r1.4-.6 r2.4-1', 0, GR_); [V_80(g, (x-.3, 1493, x+.3, F), 3.6, 0, ZW_) for x in (915.4, 1022)]


@blad(B_82, 'Wandverdeelingen', (-26, 8), 1572)
def _(b, H):
    g = Gevel(b, H, B_82)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9, fig_10, fig_11, fig_12, fig_13, fig_14, fig_15, fig_16, fig_17, fig_18, fig_19, fig_20, fig_21, fig_22, fig_23, fig_24): f(g)
