"""Gugel, plaat IV.48: buitenhuis. Een houten landhuis van gestapelde blokken met twee galerijen, een portiek en een klokkenstoel, van voren en van opzij, met de platte gronden.

Het huis staat een keer in het model, in de maten van figuur 2: x langs de lange gevel, de uitsprong 0 op de voorkant van het lange deel en y zoals op de
plaat. Figuur 1 is hetzelfde huis een kwartslag gedraaid; de diepten zijn daar en in de platte gronden gemeten."""
from i_158_woon_en_tuinhuis import *
from plan import plan as platte_grond, recht as steek, wentel

B_186 = '220L'
XN, XL, XM, XS = 172., 272., 682., 931.                                 # noordgevel, uitbouw aan de achterkant, noord- en zuidkant van de dwarsvleugel
MO, LO, WW, WO = -277., -368., 21., -385.                               # achterkant van het lange deel en van de uitbouw, voor- en achterkant van de vleugel
MID_, NK, K1_ = -140., 995., .53                                        # nok van het lange dak: plaats, hoogte en helling
CV, NV, K2_ = 805.5, 932., .545                                         # hetzelfde voor het dak van de vleugel
LG = 12.85                                                              # hoogte van een blok


def hoofd(u, p=0.): return NK+abs(u-MID_)*K1_+p*math.hypot(1, K1_)
def dwars_y(x, p=0.): return NV+abs(x-CV)*K2_+p*math.hypot(1, K2_)


def op_diepte(g, u, doe):
    """Teken met het nulvlak op uitsprong u."""
    w = Bouw(); w.X = 9e3; doe(Gevel(w, g.H)); g.b.d.append({'g': w.d, 'm': [1, 0, 0, 0, 0, 1, 0, -u, 0, 0, 1, 0]})


def spits_naald(g, x, u, y0, h, r):
    """Een gedraaide spits op een nokstijl: ringen, een korte schacht en een lange punt."""
    hals(g, x, u, [(v*r, y0-t*h) for t, v in ((0, .7), (.06, 1), (.1, 1), (.13, .6), (.33, .62), (.36, 1), (.4, 1), (.44, .55), (.48, 1), (.52, .95), (.56, .5), (.98, .16), (1, .05))], HOUT)


def schild_(g, P, b, h, dik=5., gaten=(), buiten=None):
    """Een dakvlak met ronde leien op leien, en daaronder het houten beschot."""
    dakschild(g, P, b, h, LEI, 'rond', 1.8, gaten, buiten)
    opvlak(g, P, lambda q, f: q.vlak(Polygon([f(p) for p in P]).buffer(0).difference(unary_union([Polygon([f(p) for p in w]).buffer(0) for w in gaten])), -1.9, dik, HOUT), buiten)


def zacht_(q, r=1.4): return q.buffer(-r).buffer(2*r).buffer(-r)


def golf(x0, y0, x1, y1, a, p, kant='lrbo'):
    """Een plank waarvan de aangegeven kanten (links, rechts, boven, onder) in golven zijn uitgezaagd."""
    q = box(x0, y0, x1, y1); nx, ny = max(1, round((x1-x0)/p)), max(1, round((y1-y0)/p)); D = []
    for i in range(ny):
        y = y0+(i+.5)*(y1-y0)/ny; D += [schaal_(Point(x, y).buffer(1, quad_segs=5), a, (y1-y0)/ny/2.1) for x, k in ((x0, 'l'), (x1, 'r')) if k in kant]
    for i in range(nx):
        x = x0+(i+.5)*(x1-x0)/nx; D += [schaal_(Point(x, y).buffer(1, quad_segs=5), (x1-x0)/nx/2.1, a) for y, k in ((y0, 'b'), (y1, 'o')) if k in kant]
    return unary_union([q, *D])


def punt(h, x0, y0, x1, y1, u, d):
    """Een kruislings afgeschuinde blokkop op het vak."""
    h.zet(HOUT, 3, [round(x0, 2), round(-u, 2), round((x1-x0)/2/d, 3), -1], [round(x1, 2), round(-u, 2), round(-(x1-x0)/2/d, 3), -1], [0, round(h.H-y1, 2), d, round(h.H-(y0+y1)/2, 2), 0, round(h.H-y0, 2)])


def blokwand(h, x0, x1, lijn, kruis=(), gaten=(), eind=(1, 1)):
    """Een wand van gestapelde blokken onder de daklijn `lijn` = [(x, y), ...]. De blokken steken aan een vrij einde door de hoek; `kruis` zijn de harten van de
    wanden die er dwars op staan en waarvan de koppen naar buiten komen, boven met een diamantkop en beneden als een kraal."""
    vol = Polygon([(x0-12, 1417), (x0-12, lijn[0][1]), *lijn, (x1+12, lijn[-1][1]), (x1+12, 1417)]).buffer(0); G = unary_union([h.vorm(v) for v in gaten]) if gaten else Polygon(); top = min(y for _, y in lijn)
    R = [1417-i*LG for i in range(10)]+[1283-i*LG for i in range(int((1283-top)/LG)+1)]
    for y in R:
        a, e = max(y-LG+.4, 1291.5 if y > 1290 else 0), y-.4; q = [(x0, a), (x1, a)]
        if e-a < 1: continue
        q = [(x0, e), (x0, a)] if not eind[0] else [(x0-5.5, e), (x0-8.4, e-3), (x0-8.4, a+3), (x0-5.5, a)]
        q += [(x1, a), (x1, e)] if not eind[1] else [(x1+5.5, a), (x1+8.4, a+3), (x1+8.4, e-3), (x1+5.5, e)]
        bk(h, Polygon(q).buffer(0).intersection(vol).difference(G), 0, -11)
        for c in kruis:
            if not vol.buffer(-1).contains(Point(c, a)): continue
            if y < 1290: bk(h, (c-5.5, a, c+5.5, e), 6, -3); punt(h, c-5.5, a, c+5.5, e, 6, 2.6)
            else: bk(h, [(c-3.4, a), (c+3.4, a), (c+5, a+2), (c+5.6, (a+e)/2), (c+5, e-2), (c+3.4, e), (c-3.4, e), (c-5, e-2), (c-5.6, (a+e)/2), (c-5, a+2)], 8, -3)
    bk(h, vol.intersection(box(x0+.3, 0, x1-.3, 1416.7)).difference(G.buffer(.2)).buffer(-.1), -1.4, -10.4)


def plint(h, x0, x1, kruis=(), weg=()):
    """De voet: staande planken op een stenen rand, met een blokje onder elke stapel koppen."""
    n = max(1, round((x1-x0)/16.6)); s = (x1-x0)/n; W = [box(a, 1400, e, 1470) for a, e in weg]
    for i in range(n): bk(h, box(x0+i*s+.4, 1424, x0+(i+1)*s-.4, 1448.4).difference(unary_union(W)), 4.4, 0)
    bk(h, box(x0+.5, 1423, x1-.5, 1449).difference(unary_union(W)), 2.8, -8)
    for c in kruis: bk(h, [(c-6.4, 1424), (c+6.4, 1424), (c+4.4, 1429), (c+4.4, 1441), (c+6.4, 1448.4), (c-6.4, 1448.4), (c-4.4, 1441), (c-4.4, 1429)], 9, 3)


def boogjes(h, x0, x1):
    """Het fries van boogjes met hangende knoppen onder de vloerlijst."""
    n = max(1, round((x1-x0)/21.2)); s = (x1-x0)/n; X = [x0+i*s for i in range(n+1)]
    for r, y, u in ((s/2-1.6, 1313, 3.), (s/2-3.4, 1307, 5.)):
        q = box(x0, 1291, x1, y-3).difference(unary_union([poort(a+s/2-r, a+s/2+r, 1320, 1304.5) for a in X[:-1]])); bk(h, q, u, u-3.2)
    for x in X[1:-1]: h.draai(x, 1314.5, 0, [(0, .4), (1.6, 2.2), (3.4, 1.4), (5, 3.4), (8, 3.6), (9.6, 1.8)], 2.6, mat=HOUT)


def franje(h, x0, x1, onder, lijn, uit=4., b=9.4):
    """Staande planken met ronde, doorboorde einden in de geveltop; `lijn` is de daklijn erboven."""
    n = max(1, round((x1-x0)/b)); s = (x1-x0)/n; vol = Polygon([*lijn, (lijn[-1][0], 2000), (lijn[0][0], 2000)])
    for i in range(n):
        c = x0+(i+.5)*s; q = box(c-s/2+.35, 0, c+s/2-.35, onder-s/2).union(Point(c, onder-s/2).buffer(s/2-.35, quad_segs=5)).difference(unary_union([Point(c, onder-s*.5).buffer(1.3, quad_segs=3), box(c-s/2, onder-s*1.5, c-s/2+1.7, onder-s*.85), box(c+s/2-1.7, onder-s*1.5, c+s/2, onder-s*.85)]))
        bk(h, q.intersection(vol), uit, .3)


def kraagstuk(h, x, y, d, l=46., b=10.):
    """Een stapel uitstekende balkkoppen met een gezwaaide onderkant, onder een gording: d diep en l hoog."""
    q = zacht_(Polygon([(0, y), (d, y), (d, y+l*.12), (d*.74, y+l*.18), (d*.66, y+l*.34), (d*.78, y+l*.5), (d*.76, y+l*.66), (d*.46, y+l*.78), (d*.34, y+l*.9), (0, y+l)]))
    dwars_h(h, x, lambda k: bk(k, q.intersection(box(-.1, 0, 99, 9e3)), b/2, -b/2))


def klos_v(h, x, y, d, l, b=9.):
    """Een gezwenkte console: recht van boven, hol naar de wand."""
    dwars_h(h, x, lambda k: bk(k, pad(f'0,{y} {d},{y} {d},{y+5} B{d*.55},{y+7},{d*.3},{y+l*.45},{d*.34},{y+l*.62} B{d*.36},{y+l*.8},{d*.1},{y+l*.8},0,{y+l}'), b/2, -b/2))


SPIJL = [(0, 5.6), (.06, 5.6), (.12, 3.2), (.2, 4.6), (.3, 4.6), (.38, 2.4), (.5, 5), (.6, 5), (.7, 3), (.8, 2.6), (.9, 4.6), (1, 5.6)]


def spijltjes(h, x0, x1, y0, y1, uit, b=13., vorm_=SPIJL, dik=2.6):
    """Een borstwering van uitgezaagde plankjes die elkaar boven en onder raken."""
    n = max(1, round((x1-x0)/b)); s = (x1-x0)/n; m = max(v for _, v in vorm_)
    for i in range(n):
        c = x0+(i+.5)*s; P = [(v/m*(s/2-.1), y0+t*(y1-y0)) for t, v in vorm_]; q = zacht_(Polygon([(c-a, y) for a, y in P]+[(c+a, y) for a, y in P[::-1]]), .5)
        h.zet(HOUT, 0, round(-uit, 2), round(dik-uit, 2), [round(v, 2) for x, y in list(q.simplify(.08).exterior.coords)[:-1] for v in (x, h.H-y)])
        if i % 2 == 0 and y1-y0 < 30: h.knop(c, (y0+y1)/2+.5, 1.7, 'o1+1', uit, HOUT)


def raam_m(h, v, uit=5., nx=2, dwars=(), luik=0., half=0):
    """Een raam met een kapje en een dorpel, zo nodig met luiken; met `half` staat het rechter luik nog voor de helft van het raam."""
    x0, y0, x1, y1 = v; venster_h(h, (x0-1.4, y0-1.4, x1+1.4, y1+1.4), nx, list(dwars), uit, uit+9, 5.4, 2.4); bk(h, (x0-7, y0-8, x1+7, y0-3.6), uit+5, 0); bk(h, (x0-4, y0-3.7, x1+4, y0-.6), uit+2, 0); bk(h, (x0-8, y1+.8, x1+8, y1+5), uit+6, 0)
    if luik:
        for a in ((x0-luik-3, x1+3) if not half else (x0-luik-3, (x0+x1)/2+1.6)):
            u = 3. if a < x0 or not half else uit+2.4; V = [box(a+3, y0+(y1-y0)*p, a+luik-3, y0+(y1-y0)*q) for p, q in ((.05, .47), (.53, .95))]; bk(h, (a, y0, a+luik, y1), u, u-2.6, HOUT, V)
            for w in V: bk(h, w.buffer(.1), u-1.2, u-2.4); a0, b0, c0, d0 = w.bounds; [bk(h, (a0+(c0-a0)*t-1.2, b0+2, a0+(c0-a0)*t+1.2, d0-2), u-.2, u-1.4) for t in (.28, .72)]


def lijstraampje(h, x, y, b, l, B=6.):
    """Een klein raam in een gegolfde, uitgezaagde omlijsting."""
    q = golf(x-b/2-B, y-l/2-B, x+b/2+B, y+l/2+B, 2.2, 10); bk(h, q, 3.4, -.5, HOUT, [box(x-b/2, y-l/2, x+b/2, y+l/2)]); venster_h(h, (x-b/2-.1, y-l/2-.1, x+b/2+.1, y+l/2+.1), 2, 1, 1.4, 9, 2, 1.2)


def zijlijst(h, x0, x1, y0, y1, uit=4.):
    """De gegolfde planken naast een raam of deur."""
    bk(h, golf(x0-5, y0, x0+.5, y1, 2., 16, 'l'), uit, -.2); bk(h, golf(x1-.5, y0, x1+5, y1, 2., 16, 'r'), uit, -.2)


def drielicht(h, x0, x1, y0, y1, kalf, uit=9.):
    """Het grote raam van de verdieping: drie lichten tussen gesneden stijltjes, met een dorpel en een borstwering van plankjes."""
    bk(h, (x0-6, y0-7, x1+6, y1+1), uit, -9, HOUT, [box(x0, y0, x1, y1)]); zijlijst(h, x0-6, x1+6, y0-6, y1+1, uit-2); s = (x1-x0)/3
    for i in range(3): venster_h(h, (x0+i*s+(3 if i else 0), y0, x0+(i+1)*s-(3 if i < 2 else 0), y1), 1, [kalf], uit-4, 6, 3.4, 3)
    for i in (1, 2):
        c = x0+i*s; bk(h, (c-3, y0, c+3, y1), uit-3, uit-11); h.draai(c, y1-1, 0, [(0, 3.4), (4, 3.4), (6, 2), (24, 3.4), (26, 2), (30, 3.2), (y1-kalf-6, 2.2), (y1-kalf-3, 3.6), (y1-kalf+3, 3.6), (y1-kalf+6, 2.2), (y1-y0-8, 2.8), (y1-y0-2, 3.6)], uit-3, mat=HOUT)
    bk(h, (x0-6, y0-10, x1+6, y0-6.5), uit+3, 0); bk(h, (x0-13, y1+1, x1+13, y1+5), uit+6, 0); bk(h, (x0-10, y1+4.8, x1+10, y1+10.4), uit+3, 0); bk(h, (x0-7, y1+10, x1+7, y1+35), uit-3.4, 0); spijltjes(h, x0-6, x1+6, y1+11, y1+34.6, uit, 14)


def kam(h, P, uit, stap=19.):
    """De uitgezaagde kam op een windveer: een strook met krullen, aan beide kanten naar de top gericht."""
    for a, e in ((P[1], P[0]), (P[1], P[2])):
        l = math.dist(a, e); n = int((l-12)/stap); t = math.degrees(math.atan2(e[1]-a[1], e[0]-a[0])); s = 1 if e[0] > a[0] else -1; D = []
        for i in range(n):
            x = 14+i*stap; D += [LineString([(x+2, 0), (x+3.4, -6), (x+7, -10)]).buffer(2.4, quad_segs=3), Point(x+7, -12).buffer(4.2, quad_segs=5).difference(Point(x+6, -11.6).buffer(1.3, quad_segs=3)), Point(x-1.4, -3.6).buffer(2.7, quad_segs=4), Point(x+11, -4).buffer(3, quad_segs=4)]
        q = unary_union([box(6, -2.4, l, 1), *D]); q = q if s > 0 else schaal_(q, 1, -1, origin=(0, 0)); bk(h, schuif_(wentel_(q, t, origin=(0, 0)), *a), uit, uit-2.4)


def top_spant(h, P, uit, trek=None, nok_=0., krullen=0, rand=1):
    """De windveren van een geveltop met een lijst erop, de trekbalk (x0, x1, y) en de hanger in het midden."""
    c, y = P[1]; veer_h(h, P, 12, uit, uit-4); veer_h(h, P, 4, uit+2.4, uit-.1, rand=None); rand and kam(h, P, uit-1)
    if trek:
        a, e, t = trek; bk(h, (a, t, e, t+9), uit-3, uit-10); bk(h, zacht_(Polygon([(c-5.5, y+8), (c+5.5, y+8), (c+5.5, nok_-4), (c, nok_+3), (c-5.5, nok_-4)]), 1), uit+1.6, uit-12); k = (P[2][1]-y)/(P[2][0]-c); D = Polygon([(c, y+16), (c+(t-y-16)/k, t+.5), (c-(t-y-16)/k, t+.5)])
        if krullen:
            for s in (-1, 1):
                for r, dx, dy in ((8, 17, 10), (5.4, 34, 6.4), (3.2, 47, 4)):
                    if t-dy-r > y+dx*k+12: steel(h, [(c+s*dx+r*(1-i/34)*math.cos(i*.42)*s, t-dy+r*(1-i/34)*math.sin(i*.42)) for i in range(26)], 1.5, .9, uit-6, 1, HOUT)
                steel(h, [(c+s*6, t-3), (c+s*24, t-2.2), (c+s*52, t-1.4)], 1.4, .8, uit-6, 1, HOUT)
            bk(h, D, uit-8, uit-9.4)
        else: delen_h(h, D, 8.4, uit-6, 2.4)


def stijl_g(h, c, u):
    """Een stijl van de galerij: gesneden boven, met een blok in de borstwering."""
    paal(h, (c, 1118), (c, 1170), 11, u+5.5, u-5.5, 1.2); q = [(0, 5.6), (3, 6.8), (6, 6.8), (8, 5), (24, 4.2), (43, 5.6), (46, 7), (49, 5.6), (52, 6.6), (58, 6.6), (60, 7.4), (63, 7.4)]
    romp(h, c, 4, [(r, 1170+t) for t, r in q], HOUT, 0, u); bk(h, (c-6, 1232.8, c+6, 1249), u+6, u-6); bk(h, golf(c-5, 1257, c+5, 1283.5, 1.4, 9, 'lr'), u+6, u-5)


def galerij(g):
    """De galerij langs de voorgevel, op uitgekraagde balken, met vier stijlen onder het overstekende dak."""
    X = (269, 394, 519, 643); U = 80.
    bk(g, (258, 1283.6, 655, 1291.6), U+7, .2); bk(g, (260, 1291.4, 653, 1294), U+4, U-6); lig(g, 258, 655, U+9, U+6, 1285, 1288.6)
    for x in X:
        stijl_g(g, x, U); bk(g, golf(x-5.4, 1294, x+5.4, 1339, 1.3, 9, 'lr'), 9, 0); bk(g, (x-5.5, 1293.6, x+5.5, 1303), U+2, 0); dwars_h(g, x, lambda h: (bk(h, band_h([(4, 1334), (48, 1299)], 8).intersection(box(0, 1300, 99, 1340)), 4, -4), bk(h, pad('80,1303 80,1310 B70,1312,62,1306,56,1303'), 3, -3)))
        if x != 643: spijltjes(g, x+5.4, (X+(0,))[X.index(x)+1]-5.4, 1258.5, 1283.4, U+1.4, 16)
        dwars_h(g, x, lambda h: bk(h, pad(f'{U-6},1121 {U-6},1150 B{U-10},1138,{U-24},1128,{U-34},1121'), 3.4, -3.4))
    bk(g, (260, 1248.6, 652, 1252.4), U+7.4, U-7); bk(g, (263, 1252.2, 649, 1258.6), U+5, U-5); lig(g, 240, 676, U+6, U-6, 1117, 1129)
    for a in (264, 638):
        lig(g, a, a+10, U-7, .2, 1249, 1258.6); wandvlak(g, (a+5 if a < 300 else a+7.6, .3) if a < 300 else (a+9.6, U-6), (a+5, U-6) if a < 300 else (a+9.6, .3), lambda h, l: spijltjes(h, 0, l, 1258.5, 1283.4, 0, 15)); lig(g, a+.5, a+9.5, U-6, 0, 1118, 1127)
    for x0, x1 in ((305, 361), (551, 607)):
        bk(g, (x0-3, 1143, x1+3, 1249), 5, -9, HOUT, [(x0+2, 1149, x1-2, 1246)]); zijlijst(g, x0-3, x1+3, 1146, 1249, 4); bk(g, (x0-7, 1139, x1+7, 1143.6), 8, 0); bk(g, (x0, 1163, x1, 1168.4), 4, -6); m = (x0+x1)/2
        for a, e in ((x0+2, m-.3), (m+.3, x1-2)): venster_h(g, (a, 1149, e, 1163.2), 1, 1, 1, 4, 3); venster_h(g, (a, 1168.2, e, 1224), 1, 1, 1, 4, 3.6); bk(g, (a, 1223.6, e, 1246), 1, -3); bk(g, (a+5, 1228, e-5, 1241.6), 2.2, .8)
    for x0, x1 in ((303, 358), (554, 609)): raam_m(g, (x0, 1331, x1, 1413), 5, 2, (1361,), 20)


def portiek(h):
    """Het portiek voor de voordeur, met de deur zelf; het nulvlak is de voorkant van de vleugel."""
    c, u = 805., 34.; f = lambda x, p=0.: 1291+abs(x-c)*.63+p*1.18; P = [(c-70, f(c-70)), (c, 1291), (c+70, f(c+70))]
    for s in (-1, 1): schild_(h, [(c, 47, 1291), (c+s*70, 47, f(c+70)), (c+s*70, 2, f(c+70)), (c, 2, 1291)], 10, 7, 3, buiten=(s*.5, .1))
    veer_h(h, P, 8, 49, 45.5); veer_h(h, P, 2.8, 50.6, 48.8); bk(h, (c-42, 1318.6, c+42, 1326), 46, 39); bk(h, (c-3.5, 1300, c+3.5, 1319), 46, 40); h.knop(c, 1288, 4.6, 'o1.6+2 r1.6 k1.6+1', 47.5, HOUT)
    for s in (-1, 1):
        steel(h, [(c+s*(78-r*math.cos(i*.4)), 1329-r*math.sin(i*.4)) for i in range(20) for r in (5.4*(1-i/28),)], 1.5, .9, 47.6, 1, HOUT); bk(h, wentel_(box(c+s*60-14, 1316, c+s*60+14, 1319).union(unary_union([Point(c+s*60+d, 1316.6).buffer(2.6, quad_segs=4) for d in (-10, -3, 4, 11)])), s*32, origin=(c+s*60, 1322)), 48.4, 46.4)
        x = c+s*46.5; bk(h, (x-7, 1337, x+7, 1343), u+7, u-7); dwars_h(h, x, lambda k: bk(k, (1, 1329, 45, 1337.2), 5, -5)); bk(h, (x-5, 1327, x+5, 1337.2), 44, 24)
        h.draai(x, 1417, 0, [(0, 6), (3, 6), (5, 4.4), (9, 5.6), (13, 4.2), (15, 4.8), (40, 4.6), (62, 3.6), (65, 5), (68, 3.8), (72, 5.6), (74.4, 6.4)], u, mat=HOUT); bk(h, (x-8, 1416.6, x+8, 1421), u+8, u-8, N); bk(h, (x-6.6, 1420.8, x+6.6, 1447.4), u+6.6, u-6.6, N); bk(h, (x-9, 1447.2, x+9, 1459), u+9, u-9, N)
        x = c+s*36; bk(h, golf(x-6, 1331, x+6, 1448, 1.4, 13, 'l' if s < 0 else 'r'), 5, 0)
    bk(h, (c-37.4, 1449, c+37.4, 1459), 40, 0, N); bk(h, (c-34, 1453.8, c+34, 1459), 54, 39.8, N)
    # de deur: bovenlicht met drie boogjes, een spiegel met een diamantkop en een ruit eronder
    bk(h, (c-31, 1331, c+31, 1449), 3, -10, HOUT, [(c-25, 1338, c+25, 1449)]); bk(h, (c-27, 1362, c+27, 1369.4), 5, -8); bk(h, (c-34, 1326, c+34, 1331.4), 8, 0); T = [poort(c-22+i*15.3, c-22+i*15.3+13.4, 1360, 1348) for i in range(3)]; bk(h, (c-25.1, 1337.9, c+25.1, 1362.2), -1, -8, HOUT, T); bk(h, (c-24, 1339, c+24, 1361), -4, -5, GLAS)
    bk(h, (c-25.1, 1369.2, c+25.1, 1448.8), -1, -8); rand_(h, box(c-16, 1375, c+16, 1409), leden('o3+2.4 r1.4 k2+1 o2'), -1, 1, HOUT); punt(h, c-7.6, 1383.4, c+7.6, 1400.6, 1.4, 3); bk(h, (c-20, 1412, c+20, 1417), 1, -2); rand_(h, box(c-18, 1421, c+18, 1445), leden('o2.4+2'), -1, 1, HOUT); bk(h, [(c-13, 1433), (c, 1424.6), (c+13, 1433), (c, 1441.4)], .8, -2); bk(h, [(c-7, 1433), (c, 1428.6), (c+7, 1433), (c, 1437.4)], 2, .6); h.knop(c+20.6, 1410, 1.8, 'o1.2+2 r.7', -.8, KOPER)


def vleugelbalkon(h):
    """Het balkon in de geveltop, met de deur erachter."""
    x0, x1, u = 742., 875., 43.; V = [(0, 5), (.08, 5), (.13, 3.4), (.2, 4.4), (.28, 2.8), (.4, 4.6), (.48, 2.8), (.56, 4.2), (.62, 3.4), (.7, 5), (.78, 5), (.93, 2.4), (1, .8)]
    bk(h, (x0+2, 1108, x1-2, 1113), u-3, .2); bk(h, (x0-2, 1078, x1+2, 1083), u+2.4, u-5.6)
    for a in (x0+4.6, x1-4.6): bk(h, golf(a-4.4, 1083, a+4.4, 1125, 1.2, 9, 'lr'), u+1, u-7); klos_v(h, a+(3 if a < 800 else -3), 1113, 38, 40, 8); lig(h, a-3.4, a+3.4, u-7, .2, 1078, 1083)
    spijltjes(h, x0+9.4, x1-9.4, 1082.6, 1125, u, 10, V)
    for A, B in (((x0+1.4, 0), (x0+1.4, u-8)), ((x1-1.4, u-8), (x1-1.4, 0))): wandvlak(h, A, B, lambda k, l: spijltjes(k, 0, l, 1082.6, 1125, 0, 9, V))
    bk(h, (775, 988, 836, 1108), 4, -9, HOUT, [(779, 994, 832, 1107)]); zijlijst(h, 775, 836, 992, 1108, 3.4); bk(h, (771, 984, 840, 988.4), 7, 0); bk(h, (779, 1024, 832, 1030), 3, -6)
    for a, e in ((779, 805.2), (805.8, 832)): venster_h(h, (a, 994, e, 1024.2), 1, 1, 0, 5, 3.4); venster_h(h, (a, 1029.8, e, 1080), 1, 1, 0, 5, 3.4); bk(h, (a, 1079.8, e, 1107), 0, -5)


def noordkant(g):
    """De topgevel aan de smalle kant met het uitgebouwde raam, en de achteruit staande wand van de uitbouw; in h is x de uitsprong."""
    def kop_(h):
        L = [(MO-12, hoofd(MO-12, 6)), (MID_, hoofd(MID_, 6)), (12, hoofd(12, 6))]; R = (-194., -83., 1127., 1247.); W = [(-229, 1329, -174, 1413), (-103, 1329, -48, 1413)]; K = (MO+5.5, -5.5)
        blokwand(h, MO, 0, L, K, [box(R[0]-1, R[2]-1, R[1]+1, R[3]+1), *[(a, b, c, d) for a, b, c, d in W]]); plint(h, MO, 0, K); drielicht(h, *R, 1169)
        raam_m(h, W[0], 5, 2, (1361,), 20); raam_m(h, W[1], 5, 2, (1361,), 20, 1); boogjes(h, MO+11, -11); f = lambda a, e: [(a, hoofd(a, 6)), *([(MID_, hoofd(MID_, 6))] if a < MID_ < e else []), (e, hoofd(e, 6))]
        for a, e, y in ((MO+12, -227, 1138), (-51, -12, 1138), (-216, -62, 1082)): franje(h, a, e, y, f(a, e))
        for a, e in ((MO+11, R[0]-14), (R[1]+14, -11)): bk(h, golf(a, 1249, e, 1255, 2.4, 20, 'o'), 3.4, 0)
        x0, x1 = R[0]-16, R[1]+16
        schild_(h, [(x0+14, 0, 1080), (x1-14, 0, 1080), (x1, 22, 1109), (x0, 22, 1109)], 12, 8, 2.8); bk(h, (x0, 1109, x1, 1113), 21, 0); bk(h, (x0+4, 1112.8, x1-4, 1117), 17, 0)
        for s in ((x0, 0, 1109), (x0, 22, 1109), (x0+14, 0, 1080)), ((x1, 0, 1109), (x1, 22, 1109), (x1-14, 0, 1080)): dakvlak(h, s, 2, LEI, None, (1 if s[0][0] > MID_ else -1, .1))
        for i in range(11): bk(h, (x0+8+i*(x1-x0-16)/10-3, 1116.8, x0+8+i*(x1-x0-16)/10+3, 1121), 13, 0)
        for x in (MO+5.5, -221, MID_, -57, -5.5):
            y = hoofd(x, 6)+1.5; bk(h, (x-5, y, x+5, y+11), 31, -4); kraagstuk(h, x, y+11, 26, 42) if x != MID_ else None
            if x in (-221, -57): bk(h, golf(x-5, y+11, x+5, 1122, 1.1, LG, 'lr'), 6, 0)
    dwars_h(g, XN, kop_); P = [(-311, hoofd(-311)), (MID_, NK), (31, hoofd(31))]; dwars_h(g, 139, lambda h: top_spant(h, P, 2, (-205, -75, 1044), 1054, 1)); bk(g, (133.5, 990, 142.5, 1040), MID_+4.5, MID_-4.5); spits_naald(g, 138, MID_, 991, 76, 8.4)
    def uit_(h):
        blokwand(h, LO, MO, [(LO-12, hoofd(LO-12, 6)), (MO, hoofd(MO, 6))], (LO+5.5,), [(-326, 1160, -314, 1186), (-328, 1332, -309, 1362)], (1, 0)); plint(h, LO, MO, (LO+5.5,)); boogjes(h, LO+11, MO); lijstraampje(h, -320, 1173, 12, 26); lijstraampje(h, -318.5, 1347, 19, 30)
        bk(h, golf(LO+11, 1249, MO, 1255, 2.4, 20, 'o'), 3.4, 0); franje(h, LO+12, MO, 1138, [(LO, hoofd(LO, 6)), (MO, hoofd(MO, 6))]); y = hoofd(LO+5.5, 6)+1.5; bk(h, (LO+.5, y, LO+10.5, y+9), 39, -4); kraagstuk(h, LO+5.5, y+9, 34, 36)
    dwars_h(g, XL, uit_)
    for a, e in ((-388, -311), (31, 116)):                               # de windveer langs het bredere deel van het dak
        L = [(a, hoofd(a)), (e, hoofd(e))]; q = Polygon([*L, (e, hoofd(e)+13.6), (a, hoofd(a)+13.6)]); r = Polygon([*L, (e, hoofd(e)+4.6), (a, hoofd(a)+4.6)]); dwars_h(g, 232, lambda h: (bk(h, q, 2, -2), bk(h, r, 4.4, 1.9)))


def west(g):
    """De lange gevel, met de galerij."""
    G = [(302, 1140, 364, 1249), (548, 1140, 610, 1249), (303, 1331, 358, 1413), (554, 1331, 609, 1413)]; K = (XN+5.5, 456.5)
    blokwand(g, XN, XM, [(XN-12, hoofd(0, 6)), (XM, hoofd(0, 6))], K, G, (1, 0)); plint(g, XN, XM, K); galerij(g)
    for a, e in ((XN+11, 262), (650, XM)): bk(g, golf(a, 1249, e, 1255, 2.4, 20, 'o'), 3.4, 0)
    boogjes(g, XN+11, 262); boogjes(g, 276, 636); franje(g, XN+12, 262, 1100, [(XN, 1077), (262, 1077)]); kraagstuk(g, XN+5.5, hoofd(0, 6)+10, 24, 34)


def vleugelvoor(h):
    """De topgevel van de dwarsvleugel met portiek, drielicht en balkon; het nulvlak is de voorkant van de vleugel."""
    K = (XM+5.5, XS-5.5); R = (748, 865, 1151, 1247); G = [box(R[0]-1, R[2]-1, R[1]+1, R[3]+1), (774, 985, 837, 1108), (712, 1356, 731, 1388), (880, 1356, 899, 1388), (773, 1330, 837, 1449)]; L = [(XM-12, dwars_y(XM-12, 6)), (CV, dwars_y(CV, 6)), (XS+12, dwars_y(XS+12, 6))]
    blokwand(h, XM, XS, L, K, G); plint(h, XM, XS, K, [(772, 838)]); drielicht(h, *R, 1186); portiek(h); vleugelbalkon(h)
    for x in (721.5, 889.5): lijstraampje(h, x, 1372, 19, 32)
    for a, e in ((XM+11, 776), (834, XS-11)): boogjes(h, a, e)
    for a, e in ((XM+11, R[0]-14), (R[1]+14, XS-11)): bk(h, golf(a, 1249, e, 1255, 2.4, 20, 'o'), 3.4, 0)
    geveltop_(h)


def geveltop_(h):
    """De planken en de kraagstukken in de top van de vleugel."""
    f = lambda a, e: [(a, dwars_y(a, 6)), *([(CV, dwars_y(CV, 6))] if a < CV < e else []), (e, dwars_y(e, 6))]
    for a, e, y in ((XM+12, 740, 1055), (871, XS-12, 1055), (751, 771, 1031), (840, 860, 1031), (772, 839, 984)): franje(h, a, e, y, f(a, e))
    for x in (XM+5.5, 745.5, CV, 865.5, XS-5.5):
        y = dwars_y(x, 6)+1.5; bk(h, (x-5, y, x+5, y+11), 45, -4)
        if x != CV: kraagstuk(h, x, y+11, 38, 46)
        if x in (745.5, 865.5): bk(h, golf(x-5, y+11, x+5, 1079, 1.1, LG, 'lr'), 6, 0)


def rug(g):
    """De zuidkant van de vleugel en de achterkant van het huis, naar de ramen op de platte gronden."""
    def zuid(h, l):
        W = [(46, 1329, 102, 1413), (238, 1329, 294, 1413), (240, 1160, 296, 1247)]; K = (5.5, 135, l-5.5); blokwand(h, 0, l, [(-12, 1005), (l+12, 1005)], K, W); plint(h, 0, l, K)
        for i, w in enumerate(W): raam_m(h, w, 5, 2, (w[1]+32,), 20 if i < 2 else 0)
        boogjes(h, 11, 129.5); boogjes(h, 140.5, l-11); bk(h, golf(11, 1249, 226, 1255, 2.4, 20, 'o'), 3.4, 0); franje(h, 12, l-12, 1030, [(0, 1005), (l, 1005)])
        for x in K: kraagstuk(h, x, 1030, 32, 40)
    wandvlak(g, (XS, WW), (XS, WO), zuid)
    def oost(h, l):
        n = lambda x: dwars_y(XS-x, 6); m = XS-CV; W = [(m-29, 1329, m+29, 1413), (m-29, 1160, m+29, 1247), (m-22, 1030, m+22, 1090)]; K = (5.5, l-5.5); blokwand(h, 0, l, [(-12, n(-12)), (m, n(m)), (l+12, n(l+12))], K, W); plint(h, 0, l, K); boogjes(h, 11, l-11)
        for i, w in enumerate(W): raam_m(h, w, 5, 2, (w[1]+30,) if i < 2 else (), 0 if i else 20)
        for a, e in ((12, 58), (70, m-30), (m+30, l-70), (l-58, l-12)): franje(h, a, e, 1055, [(a, n(a)), (e, n(e))])
        franje(h, m-30, m+30, 1018, [(m-30, n(m-30)), (m, n(m)), (m+30, n(m+30))])
        for x in (5.5, 64, m, l-64, l-5.5):
            y = n(x)+1.5; bk(h, (x-5, y, x+5, y+11), 45, -4); kraagstuk(h, x, y+11, 38, 46) if x != m else None
    wandvlak(g, (XS, WO), (XM, WO), oost)
    def achter(h, l):
        W = [(a-9, 1332, a+9, 1362) for a in (150, 236, 350)]+[(a-9, 1160, a+9, 1190) for a in (60, 236, 350)]; K = (l-5.5, 210); blokwand(h, 0, l, [(0, hoofd(LO, 6)), (l+12, hoofd(LO, 6))], K, [*W, (52, 1331, 92, 1424)], (0, 1)); plint(h, 0, l, K, [(50, 94)]); boogjes(h, 0, l-11)
        for a, b, c, e in W: lijstraampje(h, (a+c)/2, (b+e)/2, c-a, e-b)
        bk(h, (50, 1329, 94, 1449), 3, -9, HOUT, [(56, 1336, 88, 1449)]); bk(h, (55.9, 1335.9, 88.1, 1448.8), -1, -6); [bk(h, (60, a, 84, e), .6, -2) for a, e in ((1342, 1388), (1396, 1440))]; bk(h, (48, 1449, 96, 1459), 24, 0, N)
    wandvlak(g, (XM, LO), (XL, LO), achter)
    def hoek_(h, l): blokwand(h, 0, l, [(0, hoofd(MO, 6)), (l+12, hoofd(MO, 6))], (l-5.5,), (), (0, 1)); plint(h, 0, l, (l-5.5,)); boogjes(h, 0, l-11)
    wandvlak(g, (XL, MO), (XN, MO), hoek_)
    dwars_h(g, XM, lambda h: (blokwand(h, 0, WW, [(0, 1008), (WW+12, 1008)], (WW-5.5,), (), (0, 1)), blokwand(h, WO, LO, [(WO-12, 1008), (LO, 1008)], (WO+5.5,), (), (1, 0)), plint(h, 0, WW), plint(h, WO, LO), kraagstuk(h, WW-5.5, 1030, 32, 40), kraagstuk(h, WO+5.5, 1030, 32, 40), planken_h(h, (LO, 1005, MO, 1140), LG, 0, 1417-20*LG, 9, .8, 1.2)))


def daken(g):
    """De twee kruisende zadeldaken met ronde leien; het lange dak steekt boven de galerij en boven de uitbouw verder over."""
    for s, uit_, kort in ((1, 116, 31), (-1, -388, -311)):
        V = [(139, MID_), (690, MID_), (634, MID_+s*58), (684, MID_+s*58), (684, uit_), (232, uit_), (232, kort), (139, kort)]; schild_(g, [(x, u, hoofd(u)) for x, u in V], 20, 21.6, 5, buiten=(0, s))
        for x0, x1, u in ((232, 670, uit_), (139, 232, kort)): y = hoofd(u); lig(g, x0, x1 if u > 0 or x1 < 300 else 684, u+s*1.6, u-s*2.4, y+4, y+14); lig(g, x0-1, x1 if u > 0 or x1 < 300 else 684, u+s*5, u-s*.4, y-.6, y+4.2, LOOD)
    dwars_h(g, 139, lambda h: bk(h, [(MID_-9, NK+5), (MID_-2, NK-3), (MID_+2, NK-3), (MID_+9, NK+5), (MID_, NK+1)], .4, -550, LOOD))
    A, E = 70., -433.
    for s in (-1, 1):
        x = CV+s*172; y = dwars_y(x); hol = [[(CV-172, MID_-58, y), (CV-172, MID_+58, y), (690, MID_, dwars_y(690))]] if s < 0 else ()
        schild_(g, [(CV, A, NV), (x, A, y), (x, E, y), (CV, E, NV)], 20, 20.6, 5, hol, (s*.5, 0))
        for a, e in (((A, MID_+68), (MID_-68, E)) if s < 0 else ((A, E),)): lig(g, min(x, x-s*4), max(x, x-s*4), a, e, y+3, y+13.6); lig(g, min(x, x+s*4.4), max(x, x+s*4.4), a+1, e-1, y-.8, y+3.6, LOOD)
    bk(g, [(CV-9, NV+5), (CV-2, NV-3), (CV+2, NV-3), (CV+9, NV+5), (CV, NV+1)], A+.4, E-.4, LOOD)
    P = [(CV-172, dwars_y(CV-172)), (CV, NV), (CV+172, dwars_y(CV+172))]
    op_diepte(g, A, lambda h: top_spant(h, P, 1, (752, 860, 977), 988)); keer_h(g, 180, (CV, 0), (CV, E), lambda h: top_spant(h, P, 1, (752, 860, 977), 988, 0, 0))
    for u in (A-2, E+2): spits_naald(g, CV, u, 931, 68, 7)
    for s in (-1, 1):
        for x, y, r, t in ((14, 914, 9, 0), (9, 901, 5, 2)): steel(g, [(CV+s*(x+r*(1-i/30)*math.cos(i*.42+t)), y+r*(1-i/30)*math.sin(i*.42+t)) for i in range(24)], 1.9, 1.1, A-2, 1, HOUT)
        steel(g, [(CV+s*4, 926), (CV+s*16, 925), (CV+s*25, 921), (CV+s*28, 926)], 1.8, 1.2, A-2, 1, HOUT)


def klokkenstoel(g):
    """De open klokkenstoel op de nok, met een loden kapje, een klok en een windwijzer."""
    c, u = 459., MID_; Y = 1004.
    for a in (-1, 1):
        for b in (-1, 1): paal(g, (c+a*20, 952), (c+a*20, Y+4), 7.4, u+b*20+3.7, u+b*20-3.7, .8)
    for d in (0, 1):
        def kant(h):
            bk(h, (-24, 950, 24, 956), 24, 16); bk(h, (-16, Y-8, 16, Y-3), 22.6, 17.6); bk(h, (-24, Y-2, 24, 1016), 25, 22)
            for s in (-1, 1): bk(h, pad(f'{s*16.4},956 {s*4},956 B{s*10},957,{s*15},961,{s*16.4},970'), 22, 18); bk(h, pad(f'{s*23.6},956 {s*32},956 {s*31},960 B{s*26},962,{s*25},966,{s*23.6},972'), 22, 18)
        straal(g, c, kant, (0, 180) if d else (90, 270), u)
    romp(g, c, 4, [(2, 937), [(5, 939), (18, 944), (36, 949)], (36.6, 949.4), (36.6, 952.6), (30, 953)], LOOD, 0, u); bk(g, (c-20, 958, c+20, 962), u+2, u-2)
    hals(g, c, u, [(11, 981), (11, 979), (9, 976), (7.4, 970), (6.6, 964), (4, 961.6), (1.4, 960)], BRONS); bal(g, c, u, 983, 2.2, STAAL)
    hals(g, c, u, [(7, 938), (3, 934), (5, 931), (5, 929), (2.4, 926), (4.4, 921), (4.4, 917), (2, 914), (3, 910), (1.2, 905), (2.6, 897), (.9, 894)], LOOD); stok(g, (c, u, 896), (c, u, 846), .8, .5, STAAL)
    q = unary_union([box(c-9, 868.4, c+16, 870.6), box(c+2, 870, c+14, 877), box(c-4, 876, c+14, 878.2), Point(c-11, 868).buffer(2.4, quad_segs=4), Point(c+17, 868).buffer(2.4, quad_segs=4)]).difference(Point(c+8, 873.4).buffer(1.6, quad_segs=3)); bk(g, q, u+.7, u-.7, STAAL); bk(g, unary_union([Polygon([(c-4, 861), (c, 858), (c+4, 861), (c, 864)]), box(c-.8, 850, c+.8, 866)]), u+.6, u-.6, STAAL)


def huis_186(g):
    """Het hele buitenhuis in de maten van figuur 2."""
    west(g); op_diepte(g, WW, vleugelvoor); noordkant(g); rug(g); daken(g); klokkenstoel(g)
    V = [(XS, WO), (XS, WW), (XM, WW), (XM, 0), (XN, 0), (XN, MO), (XL, MO), (XL, LO), (XM, LO), (XM, WO)]
    ommuring(g, V, [(1, 1282.4), (10, 1283.4), (10.6, 1287), (8, 1288.6), (7, 1292), (1, 1292.4)], HOUT); W = [(773, WW), *V[2:], *V[:2], (837, WW)]; D = [(1, 1416.6), (11, 1417.6), (11.4, 1421.4), (9.6, 1422.6), (8, 1425), (1, 1425.4)][::-1]; g.zet(HOUT, 5, [round(w, 1) for x, u in W for w in (x, -u)], 0, [round(w, 2) for v, y in D+[(-6, 1416.6), (-6, 1425.4)] for w in (v, g.H-y)]); ommuring(g, V, [(7, 1448), (7.6, 1449), (7.6, 1459), (1, 1459)], N)
    for y, u in ((1284, 0), (1418, 0)): vl_ = [(x+(-9 if x in (XN, XL) else 9 if x == XS else 9 if x == XM and w > LO else 9), w) for x, w in V]; g.zet(HOUT, 2, round(g.H-y-6, 1), round(g.H-y, 1), [round(q, 1) for x, w in vl_ for q in (x, -w)])


GEBOUWD = {}


def zet_huis(g, m):
    """Het huis wordt een keer getekend en daarna met de matrix m neergezet."""
    if g.H not in GEBOUWD: w = Bouw(); w.X = 9e3; huis_186(Gevel(w, g.H)); GEBOUWD[g.H] = w.d
    for e in GEBOUWD[g.H]: g.b.d.append({'g': [los_kopie(e)], 'm': list(m)})


def fig_1(g): zet_huis(g, [0, -1, 0, 713, 1, 0, 0, -XN, 0, 0, 1, 687])
def fig_2(g): zet_huis(g, [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0])
def fig_3a(g):
    platte_grond(g, '3a', (108, 430, 262, 710), dun=2.6, fijn=1, h=16, vloer=2, lijn=0, huis=[(121, 439, 217, 617), (217, 474, 246, 617), (114, 617, 254, 702)], wis=[(152, 474, 174, 500), (155, 565, 178, 590), (224, 483, 243, 494), (224, 503, 242, 520), (224, 542, 242, 558), (226, 574, 238, 588), (244, 624, 252, 638), (120, 650, 136, 668), (198, 650, 222, 680)],
                 trap=[[steek(217.5, 594, 231, 608, 6, '>'), wentel(231, 608, 1.5, (231, 594, 244.4, 616), -90, 90, 7)], wentel(137.5, 677, 1.6, (116, 672, 139, 700.4), 180, 90, 7), [steek(147, 673, 162.6, 688, 5, '^'), wentel(145, 671, 1.5, (145, 653, 162.6, 673), 0, -90, 6)]],
                 ramen=[(136, 436, 158, 443), (178, 436, 204, 443), (118, 480, 124, 502), (118, 567, 124, 590), (130, 699, 150, 705), (197, 699, 223, 705), (252, 661, 257, 684), (243, 570, 249, 588)], deuren=[(111, 649, 117, 668)], bij=[(121, 438.6, 136, 443), (158, 438.6, 178, 443), (204, 438.6, 217, 443), (112.4, 628, 116.4, 649), *[band_h(q, 2.4) for q in ([(216, 496.6), (246, 496.6)], [(216, 530.4), (246, 530.4)], [(216, 567.6), (246, 567.6)], [(216, 592.6), (246, 592.6)], [(217, 616), (217, 642)], [(122, 465.6), (131.4, 465.6), (131.4, 442)], [(216, 465.6), (205.4, 465.6), (205.4, 442)], [(122, 523), (155, 523), (160.4, 528), (160.4, 541)], [(216, 523), (184, 523), (178.4, 528), (178.4, 541)], [(144, 652), (144, 641), (164, 641)])]], overal=1, extra=[((180, 543.6, 206.4, 554), 1.8, 7, HOUT), ((123, 563, 133.6, 602), 1.8, 7, HOUT)])


def fig_3b(g):
    platte_grond(g, '3b', (846, 430, 1022, 710), dun=2.6, fijn=1, h=16, vloer=2, lijn=0, huis=[(881, 437, 977, 614), (977, 470, 1006, 614), (872, 614, 1013, 701)], wis=[(845, 440, 878.6, 606), (846, 625, 869.6, 690), (918, 482, 938, 502), (984, 492, 1002, 512), (922, 563, 944, 580), (982, 555, 1000, 574), (958, 640, 978, 662), (1000, 450, 1008, 467)],
                 trap=[[wentel(898, 678, 2, (873.6, 675, 919.4, 699), 180, 0, 11), steek(901, 640, 919.4, 675, 8, '^')]], ramen=[(907, 434, 949, 440), (869, 636, 875, 680), (1010, 647, 1016, 669), (957, 698, 979, 704)],
                 extra=[((852.6, 465, 879.4, 600), 0, 2, HOUT), ((855, 631, 870, 684), 0, 2, HOUT), *[(v, 1.8, 9, HOUT) for v in ((852.6, 465, 856, 600), (856, 465, 879.4, 468.4), (856, 596.6, 879.4, 600), (855, 631, 857.6, 684), (857.6, 631, 870, 633.6), (857.6, 681.4, 870, 684))], *[((852, y, 857, y+4), 1.8, 14, HOUT) for y in (465, 511, 552, 596)]])


@blad(B_186, 'Buitenhuis', (-24, 14), 1585)
def _(b, H):
    g = Gevel(b, H, B_186)
    for f in (fig_1, fig_2, fig_3a, fig_3b): f(g)
