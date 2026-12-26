"""Gugel, plaat IV.37: tribunes. De publieke tribune van Longchamps in zijgevel, voorgevel, doorsnede en achtergevel.

De linkerhelft van een vak van tien meter met een trap in het midden staat een keer in het model (`tribune`): x langs de gevel, D de diepte zoals
in de zijgevel (180 is de achterkant, 427 de voorkant). De vier figuren zijn dat ene gebouw van opzij, van voren, doorgezaagd en van achteren."""
from i_59_verschillende_vloeren import *
from i_45_erkers import op_vlak as wandvlak
from i_161_tuinhuis import bk, paal, stenen_h, houtnet, hals
from i_169_kegelbaan import knip_x, leg_x, eigen, langs_x, laag_x

B_175 = '209L'
V0 = 427.                                                               # D van het voorvlak
XM, XA = 920., 587.                                                     # hart van de trap en hart van de kopse kant
K_175 = 1582/1089                                                       # schaal van het gebouw op de plaat
HK = 13.6/28                                                            # helling van de zitplaatsen


def L_(g, P, x0, x1, mat=HOUT): langs_x(g, P, x0, x1, mat, V0)
def R_(g, D0, y0, D1, y1, x0, x1, mat=HOUT): langs_x(g, box(min(D0, D1), min(y0, y1), max(D0, D1), max(y0, y1)), x0, x1, mat, V0)
def op_x(g, x, doe): wandvlak(g, (x, -V0), (x, 0), lambda h, l: doe(h))  # een vlak haaks op de gevel, met x = D en de kijker links
def trede(i): return 383-28*i, 307-13.6*i                               # achterkant en hoogte van zitplaats i


def zoom_dak(h, x0, x1, eind=0):
    """De gezaagde dakrand: een kam van spitse tanden, een open band van ingezaagde planken, een franje, en de lijsten ertussen."""
    n = round((x1-x0)/8.62); s = (x1-x0)/n
    def punt(P, u0, u1, G=()):
        for i in range(n): c = x0+(i+.5)*s; bk(h, Polygon([(c+x*s, y) for x, y in P]+[(c-x*s, y) for x, y in P[::-1]]), u0, u1, HOUT, [Point(c+a*s, y).buffer(r, quad_segs=3) for a, y, r in G])
    punt([(0, 81.4), (.12, 82.6), (.49, 88), (.49, 90)], .8, -.8, [(0, 86, .9)])
    punt([(.49, 91), (.49, 95.4), (.34, 95.6), (.3, 97.6), (.16, 101), (.14, 102.6), (.3, 106.6), (.34, 108), (.49, 108.4), (.49, 112)], .6, -.8)
    punt([(.49, 115), (.49, 116.6), (.4, 118.4), (.24, 120), (.2, 121.4), (.27, 122.4), (.15, 124), (.19, 125), (0, 126.8)], .8, -.8, [(0, 118.4, .8)])
    for y0, y1, u in ((87.8, 92.4, 1.6), (110.6, 116, 1.6)): bk(h, (x0-u*eind, y0, x1+u*eind, y1), u, -2); bk(h, (x0-2.6*eind, y0+1.2, x1+2.6*eind, y0+3), 2.8, 1.5)


def paneelwerk(h, L, y0=0., y1=22.):
    """Een borstwering van een latwerk met schijven op de kruisingen, van 0 tot L; y0 is de bovenkant."""
    n = max(1, round(L/10.6)); s = L/n; r = (y1-y0)/3; K = [(i*s/2, y0+j*r) for i in range(2*n+1) for j in range(4) if (i+j) % 2 == 0]
    for x, y in K:
        for k in (-1, 1):
            if y < y1-1 and 0 <= x+k*s/2 <= L+.1: paal(h, (x, y), (x+k*s/2, y+r), 1.9, .7-.25*(k > 0), -.7+.25*(k < 0))
        bk(h, Point(x, y).buffer(2.9, quad_segs=4).intersection(box(0, y0, L, y1)), 1.2, -1.2)


def schuin(h, D0, D1, y, doe):
    """Teken `doe(q, lengte)` recht (x vanaf 0, y vanaf 0) en leg het onder de helling van de zitplaatsen, met het begin op (D0, y)."""
    d = eigen(h, lambda q: doe(q, D1-D0)); h.b.d.append({'g': d, 'm': [1, 0, 0, D0, 0, 1, 0, 0, round(-HK, 5), 0, 1, round(-y, 2)]})


def hek_schuin(g, x, D0, D1, dicht=None):
    """Een borstwering langs de helling in het vlak x; `dicht` = (van, tot) is met planken gesloten."""
    def doe(h):
        y = lambda D: 169.4+(D-195)*HK*1.06
        for a, e in ([(D0, D1)] if not dicht else [(D0, dicht[0]), dicht, (dicht[1], D1)]):
            if e-a < 2: continue
            if (a, e) == dicht: schuin(h, a, e, y(a)+3, lambda q, l: [bk(q, (i*l/9+.15, 0, (i+1)*l/9-.15, 25), .9, -.9) for i in range(9)])
            else: schuin(h, a, e, y(a)+4.4, lambda q, l: paneelwerk(q, l, 0, 21.6))
        for o, b, u in ((0, 3.6, 2.2), (26, 2.4, 1.6)): bk(h, [(D0, y(D0)+o), (D1, y(D0)+(D1-D0)*HK+o), (D1, y(D0)+(D1-D0)*HK+o+b), (D0, y(D0)+o+b)], u, -u)
    op_x(g, x, doe)


def kolom(g, x):
    """Een houten kolom onder het dak: vierkant boven het kapiteel, daaronder gedraaid, met gezaagde schoren naar links, rechts en naar voren."""
    u = 333.5-V0; bk(g, (x-2.6, 117, x+2.6, 160), u+2.6, u-2.6)
    g.draai(x, 334, 3.6, [(0, 0), (6, 0), (6.6, -.8), (72, -.9), (72.4, .2), (74, .2), (74.4, -.8), (80, -.8), (80.4, .2), (82, .2), (82.4, -.8), (150, -1.2), (160, -1), (160.4, .4), (162, .6), (163, -.6), (166, -.6), (168, 2.4), (172, 2.8), (172.4, 3.6), (174, 3.6)], u, mat=HOUT)
    v = pad('2.6,128.4 21,128.4 21,130.6 B21,137,15,138,13.4,134.6 B11,137.4,8.4,137.6,8,142 B10,146,11.6,150,8.6,153.6 B6,152,4.6,156,2.6,159.6'); q = Polygon(v).buffer(0).difference(unary_union([Point(16.6, 133).buffer(1.4), Point(6.4, 134).buffer(1.6), Point(6, 147).buffer(1.7)]))
    for s in (-1, 1): bk(g, Polygon([(x+s*a, y) for a, y in q.exterior.coords], [[(x+s*a, y) for a, y in i.coords] for i in q.interiors]), u+1.2, u-1.2)


def dak(g, x0, x1):
    """Het dak: een vlakke zoldering aan balken, daarboven een licht hellend zinken dak op gordingen, met de goot achteraan binnen de gezaagde rand."""
    R_(g, 150, 111.4, 426.6, 113.4, x0+.6, x1); y = lambda D: 103.4-(D-178)*.0588
    for i in range(int((x1-x0)/44)+1): x = min(x1-2.2, x0+10+i*44); R_(g, 152, 113.6, 425, 116.8, x-2, x+2); L_(g, [(180, y(180)+7.4), (424, y(424)+7.4), (424, y(424)+4.4), (180, y(180)+4.4)], x-1.6, x+1.6)
    for D in (205, 237, 268, 301, 332, 364, 394): L_(g, [(D-2.6, y(D)+1.2), (D+2.6, y(D)+.9), (D+2.6, y(D)+4.2), (D-2.6, y(D)+4.4)], x0+1, x1)
    L_(g, [(177, y(177)-1.4), (426, y(426)-1.4), (426, y(426)+.9), (177, y(177)+.9)], x0+.6, x1, LOOD); R_(g, 176, 101.4, 179.6, 111.3, x0+.6, x1); R_(g, 151, 110, 176, 111.2, x0+.6, x1, LOOD); R_(g, 421, 98, 425.4, 111.3, x0+1, x1); R_(g, 330.6, 101, 336.4, 111.3, x0+1, x1)
    for i in range(int((x1-x0)/43)): x = x0+22+i*43; L_(g, [(178, y(178)-3.6), (425, y(425)-3.6), (425, y(425)-1.2), (178, y(178)-1.2)], x-.8, x+.8, LOOD)
    zoom_dak(g, x0, x1); g.b.d.append({'g': eigen(g, lambda h: zoom_dak(h, x0, x1)), 'm': [1, 0, 0, 0, 0, -1, 0, V0-150, 0, 0, 1, 0]})
    wandvlak(g, (x0, -(V0-150)), (x0, 0), lambda h, l: zoom_dak(h, 0, l, 1))
    for D in (150, V0): bk(g, [(x0-1, 116), (x0+3.6, 116), (x0+3, 124), (x0+.6, 134), (x0-1, 134)], D-V0+1.2, D-V0-1.2)


def achterwand(g):
    """De achterwand boven de wandelgang: stijlen met kruisschoren, aan beide kanten in het zicht."""
    S = [597.5+i*43.9 for i in range(8)]+[XM]
    def doe(h):
        V = [box(XA, y-2.6, XM, y+2.6) for y in (119, 196, 225.4)]+[box(x-2.6, 117, x+2.6, 228) for x in S]
        for a, e in zip(S, S[1:]):
            for y0, y1 in ((121.6, 193.4), (198.6, 222.8)): V += [LineString([(a, y0), (e, y1)]).buffer(2.2, cap_style=2).intersection(box(a, y0, e, y1)), LineString([(a, y1), (e, y0)]).buffer(2.2, cap_style=2).intersection(box(a, y0, e, y1))]
        vol = houtnet(h, V, 0, -9, binnen=box(594, 117, XM, 228)); bk(h, box(594.4, 117.4, XM, 227.6), -1.4, -7.6, WIT)
    d = eigen(g, doe); g.b.d.append({'g': d, 'm': [1, 0, 0, 0, 0, 1, 0, V0-191, 0, 0, 1, 0]})


def wandelgang(g):
    """De gang achter en onder de bovenste zitplaatsen: vloer, zoldering, de binnenwand met deuren, en aan de achterkant kolommen met een borstwering."""
    R_(g, 180, 333, 249, 337, 596, XM, N); R_(g, 193, 228, 243, 230.4, 594, XM); R_(g, 180, 336.6, 186, 357, 594, 858, MORTEL)
    for i in range(8): x = 607+i*43.9; R_(g, 192, 230.6, 243, 232.6, x-2, x+2)
    def binnen(h):                                                      # gezien van de achterkant, x telt van rechts af
        z = lambda x: XM-x; D = [(641, 663, 246, 330), (774, 796, 246, 330), (905, 935, 250, 333)]
        Q = [box(z(b), y0, z(a), y1).intersection(box(0, 0, 400, 400)) for a, b, y0, y1 in D]; bk(h, (0, 241.4, z(594), 333), 0, -6, WIT, Q)
        for q in Q[:2]:
            x0, y0, x1, y1 = q.bounds; bk(h, box(x0-6, y0-7, x1+6, 333), 1.4, -.6, HOUT, [box(x0, y0, x1, 333)]); bk(h, (x0-8, y0-9, x1+8, y0-6.8), 2.6, -.6); bk(h, (x0, y1, x1, 333), .8, -5, N); bk(h, q, -2, -4.4, HOUT, [box(x0+3, y0+4, x1-3, y0+34), box(x0+3, y0+42, x1-3, y1-6)]); bk(h, q.buffer(-2), -3, -4, HOUT); h.knop(x1-1.6, y0+40, 1, 'o.6+1.4 r.4', -2, STAAL)
        x0, y0, x1, y1 = Q[2].bounds; bk(h, box(0, y0-7, x1+6, 333), 1.4, -7, HOUT, [Q[2]]); bk(h, (0, y0-9, x1+8, y0-6.8), 2.6, -.6)
    d = eigen(g, binnen); g.b.d.append({'g': d, 'm': [-1, 0, 0, XM, 0, -1, 0, V0-243.6, 0, 0, 1, 0]})
    # de achterkant: kolommen op een stenen voet, gebogen schoren, een gezaagde rand en de borstwering
    def rug(h):
        for x in (719.3, 852):
            h.kroon(x-4.6, x+4.6, 358, 'r26 r0+1 r3', 4, diep=5, mat=N); bk(h, (x-2.8, 226, x+2.8, 329), 3, -4); bk(h, (x-3.6, 322, x+3.6, 329), 4, -5); bk(h, (x-3.4, 240, x+3.4, 244), 3.8, -4.6); bk(h, (x-3.4, 252, x+3.4, 255), 3.8, -4.6)
        for x, k in ((595, 1), (719.3, -1), (719.3, 1), (852, -1), (852, 1)): bk(h, [(x+k*a, y) for a, y in pad('2.8,228 15,228 15,230 B9,231,6,236,5,241 3.4,247 2.8,247')], 1.4, -1.4)
        for a, e in ((595, 716), (722.6, 849), (855, XM)):
            n = round((e-a)/6); s = (e-a)/n; bk(h, unary_union([box(a, 227.4, e, 229)]+[Point(a+(i+.5)*s, 229).buffer(s*.46, quad_segs=3) for i in range(n)]).intersection(box(a, 227.4, e, 240)), 1, -.4)
        for a, e in ((595.4, 714.6), (724, 847.2)):
            h.b.d.append({'g': eigen(h, lambda q: paneelwerk(q, e-a, 0, 30)), 'm': [1, 0, 0, a, 0, 1, 0, 0, 0, 0, 1, -298]})
            for y0, y1, u in ((293.6, 298, 2.4), (328, 331.4, 2)): bk(h, (a, y0, e, y1), u, -u)
        bk(h, (594, 331.6, 858, 336.4), 2.4, -5, N); stenen_h(h, [box(595.4, 336.6, 714.4, 358), box(724.4, 336.6, 858, 358)], 3.05, 9.4, 0, 3, voeg=.5, y0=336.6)
        for i in range(4): y = 338.6+i*5; bk(h, (858-i*14, y, XM, 359), i*11.4+(0 if i else 1), -6, N)
    d = eigen(g, rug); g.b.d.append({'g': d, 'm': [1, 0, 0, 0, 0, -1, 0, V0-181, 0, 0, 1, 0]})


def zitplaatsen(g):
    """Acht zitplaatsen boven elkaar op schuine draagbalken, met de doorgang en de trappen naar de wandelgang in het midden."""
    for i in range(8):
        D, y = trede(i); D1 = D+28 if i else 412; D0 = max(D, 192); xe = 892.6 if i < 5 else XM
        for k in range(3): w = (D1-D0)/3; R_(g, D0+k*w+.15, y, D0+(k+1)*w-.15, y+1.8, 596, xe)
        R_(g, D-1.3, y-13.4, D, y, 596, xe) if i < 7 else None                                         # stootbord
        R_(g, D1-13, y-7.4, D1-1.4, y-5.4, 596, xe)                                                    # de bank op zijn klossen
        for x in [x for x in [598+m*43.9 for m in range(8)] if x < xe-6]+([890] if i < 5 else []): R_(g, D1-12, y-5.3, D1-2.4, y-.1, x-1.5, x+1.5)
    for x in [609+i*56 for i in range(6)]+[889.6]: L_(g, [(196, 218), (410, 218+214*HK), (398, 310), (370, 310), (196, 224.6)], x-2, x+2)
    for x in (628, 719.3, 805, 889.6): R_(g, 268, 256, 273, 333, x-2, x+2); R_(g, 330, 285, 336, 333, x-2, x+2)
    # de trap in het midden: van voren drie zitplaatsen als treden, daarna zeven treden naar beneden
    for D0, D1, y, yo in ((383, V0-.4, 307, 320), (355, 383, 293.4, 334), (322, 355, 279.8, 334)): R_(g, D0, y, D1, yo, 897.6, XM, N)
    for i, (a, e) in enumerate(((310, 322), (297, 310), (283, 297), (270, 283), (258, 270), (248, 258))): R_(g, a, 287+i*6.8, e, 334, 897.6, XM, N)
    def wang(h):                                                # de beschoten zijwand van de doorgang
        f = lambda D: 197.6+(D-195)*HK*1.06; q = Polygon([(250, 334), (250, 241.4), (271, 241.4), (271, f(271)), (411, f(411)), (411, 316), (322, 334)]); n = 18; s = 161/n
        for i in range(n): bk(h, q.intersection(box(250+i*s+.12, 200, 250+(i+1)*s-.12, 340)), .7, -.7)
    op_x(g, 896.8, wang); hek_schuin(g, 897, 271, 415, (272, 333))
    def dwars(h): [bk(h, (897+i*5.75+.12, 212, 897+(i+1)*5.75-.12, 256), .8, -.8) for i in range(4)]; bk(h, (895, 207, XM, 211), 2, -2); bk(h, (895, 205, 900, 256), 2.4, -2.4)
    d = eigen(g, dwars); g.b.d.append({'g': d, 'm': [1, 0, 0, 0, 0, 1, 0, V0-272.4, 0, 0, 1, 0]})


def kopkant(g):
    """De gesloten kopse kant: metselwerk achteraan, een driehoek van vakwerk onder de zitplaatsen en een schuine borstwering erboven."""
    y = lambda D: 207+(D-195)*HK
    a, e = 580, 595
    def pijler(h, l): stenen_h(h, box(0, 128, l, 310), 3.05, 9.4, 0, 3, voeg=.5, y0=128)
    for p, q in (((a, 180-V0), (a, 195-V0)), ((e, 195-V0), (e, 180-V0)), ((a, 195-V0), (e, 195-V0)), ((e, 180-V0), (a, 180-V0))): wandvlak(g, p, q, pijler)
    R_(g, 181, 116, 194, 310, a+1, e-1, MORTEL); L_(g, [(168, 117), (195.6, 117), (195.6, 128), (179, 128), (177, 124.6)], a-.6, e+.6)
    def doe(h):
        vol = Polygon([(199, y(199)), (407, y(407)), (407, 310), (199, 310)]); V = [box(197, 303, 412, 310), box(195.4, 200, 201.4, 310), box(261, 200, 267, 310), box(330.6, 200, 337, 310), Polygon([(195, y(195)-2), (412, y(412)-2), (412, y(412)+4.4), (195, y(195)+4.4)])]
        V += [LineString(l).buffer(2.2, cap_style=2).intersection(box(a, 150, e, 303)) for a, e, l in ((201.4, 261, [(199, 300), (262, 238)]), (201.4, 261, [(199, 208), (260, 304)]), (267, 330.6, [(266, 302), (334, 270)]), (267, 330.6, [(264, 240), (330, 304)]), (337, 380, [(336, 302), (366, 290)]))]
        houtnet(h, V, 0, -6, binnen=Polygon([(195.4, y(195.4)-2), (411, y(411)-2), (411, 310.4), (195.4, 310.4)])); bk(h, vol.buffer(-.4), -1.6, -5, WIT)
        bk(h, (414.4, 278, 419.2, 310), 2.4, -2.4)
    op_x(g, XA+3, doe); hek_schuin(g, XA, 196, 414.4); hals(g, XA, 416.8-V0, [(2, 278), (2.6, 277), (1.6, 275.6), (2.8, 274), (2.8, 272.4), (1.4, 270.8), (0.2, 270)], HOUT)
    # de regenpijp
    g.draai(586, 336, 1.5, [(0, 0), (0, 1), (20, 1), (20.4, 0), (56, 0), (56.4, 1), (58, 1), (58.4, 0), (94, 0), (94.4, 1), (96, 1), (96.4, 0), (133, 0), (133.4, 1), (135, 1), (135.4, 0), (170, 0), (171, .8), (172, .8)], 177.4-V0, mat=LOOD); R_(g, 176, 162, 178, 164.4, 584.4, 587.6, LOOD)


def onderbouw(g, grond):
    """De gemetselde voet met hoekblokken en een deklijst, de stoep voor de middentrap en de fundering."""
    y = lambda D: 347+max(0, 427-D)*.0445
    def zij(h):
        stenen_h(h, Polygon([(196, 316.6), (408, 316.6), (408, y(408)+1), (196, y(196)+1)]), 3.05, 9.4, 0, 3, voeg=.5, y0=316.6)
        for a, e in ((180, 195.4), (408.6, 424)): [bk(h, (a, 316.4+i*10.6+.2, e, 316.4+(i+1)*10.6-.2), .6, -9, N) for i in range(4)]
    op_x(g, 580, zij); L_(g, [(183, 317), (424, 317), (424, y(424)+4), (183, y(183)+2)], 583.4, 592, MORTEL)
    def voor(h):
        stenen_h(h, box(595.4, 316.6, 897, 348), 3.05, 9.4, 0, 3, voeg=.5, y0=316.6); [bk(h, (580, 316.4+i*10.6+.2, 595.2, 316.4+(i+1)*10.6-.2), .6, -12, N) for i in range(3)]
    d = eigen(g, voor); g.b.d.append({'g': d, 'm': [1, 0, 0, 0, 0, 1, 0, V0-424, 0, 0, 1, 0]}); R_(g, 412, 317, 420.6, 350, 592, XM, MORTEL)
    m = 7                                                               # deklijst
    for i in range(m): a = 577+i*(320/m); R_(g, 408, 310.2, V0, 316.3, a+.15, a+320/m-.15, N)
    for i in range(5): a = 174+i*46.8; R_(g, a+.15, 310.2, a+46.8-.15, 316.3, 577, 596, N)
    for i in range(4): R_(g, 412, 322+i*6.3, 438+i*12.6, 348.4, 893-i*14.4, XM, N)
    R_(g, 412, 307.2, V0-.5, 316.2, 897.4, XM, N)
    for a, e, y0 in ((173.4, 195, 357), (319, 348, 350), (408, 428, 350)): R_(g, a, y0 if a > 180 else 359.2, e, 376, 580, XM, N)
    R_(g, 322, 334.2, 345, 350, 592, XM, N); R_(g, 249.4, 334.2, 321.6, 346, 592, XM, MORTEL); R_(g, 345.4, 316.6, 411.6, 348, 592, XM, MORTEL)
    if grond: L_(g, [(120, 359.4), (180, 359.4), (250, 357.6), (V0, 348.6), (500, 348.6), (500, 357), (V0, 357), (250, 366), (120, 368)], 545, XM, GROND)


def voorhek(g):
    """De borstwering voor de onderste zitplaats."""
    def doe(h):
        h.b.d.append({'g': eigen(h, lambda q: paneelwerk(q, 296, 0, 22)), 'm': [1, 0, 0, 590, 0, 1, 0, 0, 0, 0, 1, -283.4]})
        for y0, y1, u in ((279.6, 283.4, 2.4), (305.4, 310, 2)): bk(h, (589.4, y0, 888, y1), u, -u)
        bk(h, (888, 277, 895.4, 310), 3, -3); bk(h, (887, 274.6, 896.4, 277), 4, -4)
        for x in (720, 852): bk(h, (x-1.6, 283.4, x+1.6, 305.4), 1.8, -1.8)
    d = eigen(g, doe); g.b.d.append({'g': d, 'm': [1, 0, 0, 0, 0, 1, 0, V0-416.8, 0, 0, 1, 0]})


@lru_cache(maxsize=4)
def bouw_175(H, grond=1):
    g = Gevel(Bouw(), H); g.b.X = 9e3
    dak(g, 533, XM); [kolom(g, x) for x in (XA, 719.3, 852)]; achterwand(g); wandelgang(g); zitplaatsen(g); kopkant(g); onderbouw(g, grond); voorhek(g); return knip_x(g.b.d, 500, XM)


def zet(g, D, graden=0., x=0., naar=0., dy=0., sx=1):
    """Zet de tribune op de plaat; het gebouw is getekend in eenheden van 1/K_175 plaateenheid."""
    leg_x(g, D, graden, (x, 0), (naar*K_175, 0), dy*K_175, K_175, sx)


def fig_1(g): zet(g, bouw_175(g.H), 90, 533, V0)


def fig_2(g): zet(g, bouw_175(g.H))


def fig_3(g): zet(g, bouw_175(g.H, 0), 90, XM, V0, 314.5, -1)


def fig_4(g): zet(g, bouw_175(g.H), 180, XM, XM, 314.5, -1)


@blad(B_175, 'Tribunes', (-26, 14), 1089)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4): f(g)
