"""Gugel, plaat IV.30: het tolhuis bij Hirschberg. De noordoostelijke vleugel met een uitkragende verdieping en een ver overstekend dak, de doorsnede over
die gevel, en de hoofddeur met zijn afdak en doorsnede. Het hout steekt voor de halfsteensvullingen uit; die zijn steen voor steen gelegd in rood en zwart."""
from i_163_loges import *
from plan import vlak_
from shapely.geometry import MultiPoint
from shapely.ops import voronoi_diagram
from smeed import lijnwerk

B_168 = '202L'
GRAN = BETON


def verband_168(g, v, u, b, l, kies=None, c=None, hoek=0., schuiven=.5, voeg=.7, diep=11.8, mortel=1):
    """Losse stenen van l bij b in halfsteensverband binnen v; `kies(x, y)` geeft het materiaal van de steen met zijn hart op (x, y)."""
    v = vlak_(v); x0, y0, x1, y1 = v.bounds; cx, cy = c or (x0, y0); R = math.hypot(x1-x0, y1-y0)+max(abs(cx-x0), abs(cx-x1), abs(cy-y0), abs(cy-y1)); a, s = math.cos(math.radians(hoek)), math.sin(math.radians(hoek))
    for i in range(-int(R/b)-1, int(R/b)+2):
        for j in range(-int(R/l)-2, int(R/l)+2):
            p, q = (j+(schuiven if i % 2 else 0))*l, i*b; h = [(cx+x*a-y*s, cy+x*s+y*a) for x, y in ((p, q), (p+l, q), (p+l, q+b), (p, q+b))]; X, Y = sum(t[0] for t in h)/4, sum(t[1] for t in h)/4
            if not (x0-l < X < x1+l and y0-l < Y < y1+l): continue
            for d in delen(Polygon(h).buffer(-voeg/2, join_style=2).intersection(v)):
                if d.area > .07*b*l: st(g, d, u-diep, u, kies(X, Y) if kies else BAK)
    if mortel: [st(g, d, u-diep, u-.7, MORTEL) for d in delen(v)]


def vis_168(g, v, u, c, w, ruiten=(), diep=11.8):
    """Visgraat onder 45 graden om het hart c; op elke ruit komt een ster van vier zwarte stenen om een lichte kern, in de maat van het verband."""
    v = vlak_(v); k = math.sqrt(.5); D = lambda x, y: (c[0]+(x-y)*k*w, c[1]+(x+y)*k*w); n = int(max(v.bounds[2]-v.bounds[0], v.bounds[3]-v.bounds[1])/w)+4; cel = lambda x, y, a, b: Polygon([D(x, y), D(x+a, y), D(x+a, y+b), D(x, y+b)]).buffer(-.35, join_style=2); S = [Polygon([(x, y-3*k*w), (x+3*k*w, y), (x, y+3*k*w), (x-3*k*w, y)]) for x, y in ruiten]; over = v.difference(unary_union(S)) if S else v
    for i in range(-n, n):
        for j in range(-n, n):
            m = (i-j) % 4
            if m not in (0, 3): continue
            for d in delen(cel(i, j, 2 if m == 0 else 1, 1 if m == 0 else 2).intersection(over)): d.area > .16*w*w and st(g, d, u-diep, u, BAK)
    for x, y in ruiten:
        E = lambda p, q: (x+(p-q)*k*w, y+(p+q)*k*w)
        for p, q, a, b, m in ((-1.5, -1.5, 2, 1, ZWART), (.5, -1.5, 1, 2, ZWART), (-.5, .5, 2, 1, ZWART), (-1.5, -.5, 1, 2, ZWART), (-.5, -.5, 1, 1, WIT)): [st(g, d, u-diep, u, m) for d in delen(Polygon([E(p, q), E(p+a, q), E(p+a, q+b), E(p, q+b)]).buffer(-.35, join_style=2).intersection(v))]
    [st(g, d, u-diep, u-.7, MORTEL) for d in delen(v)]


def lijstjes_168(g, v, u, b=1.8):
    """De lijstjes die de naad tussen hout en metselwerk dekken."""
    for d in delen(v): d.area > 30 and rand_78(g, d, b, u, 1.6)


def rol_168(g, v, u, b, kies=None, diep=11.8):
    """Een rollaag: stenen op hun kant naast elkaar."""
    x0, y0, x1, y1 = v; n = max(1, round((x1-x0)/b)); s = (x1-x0)/n; [st(g, (x0+i*s+.35, y0+.35, x0+(i+1)*s-.35, y1-.35), u-diep, u, kies(x0+(i+.5)*s, i) if kies else BAK) for i in range(n)]; st(g, v, u-diep, u-.7, MORTEL)


def stijl_168(g, x0, x1, y0, y1, u, a=0, b=0, D=17., v=2.2):
    """Een stijl; tussen a en b zijn de kanten afgeschuind, met een aanloop aan elk eind."""
    if not a: st(g, (x0, y0, x1, y1), u-D, u); return
    st(g, (x0, y0, x1, y1), u-D, u-v); st(g, [(x0, y0), (x1, y0), (x1, a), (x1-v, a+4), (x1-v, b-4), (x1, b), (x1, y1), (x0, y1), (x0, b), (x0+v, b-4), (x0+v, a+4), (x0, a)], u-v-.1, u)


def keien_168(g, v, u, b, h, zaad=1, mat=GRAN, diep=14.):
    """Ruw natuursteenwerk: onregelmatige blokken met scheve voegen."""
    v = vlak_(v); r = np.random.RandomState(zaad); x0, y0, x1, y1 = v.bounds; m = max(1, round((y1-y0)/h)); q = (y1-y0)/m; P = MultiPoint([(x0+(i+.5*(j % 2)+r.uniform(-.18, .18))*b, y0+(j+.5+r.uniform(-.14, .14))*q) for j in range(-1, m+1) for i in range(-1, int((x1-x0)/b)+3)])
    for c in voronoi_diagram(P).geoms:
        e = r.uniform(-1.4, 1.6); [st(g, d, u-diep, u+e, mat) for d in delen(c.buffer(-2.4).buffer(1.9, 3).intersection(v)) if d.area > 14]
    [st(g, d, u-diep, u-3, MORTEL) for d in delen(v)]


def raster_168(g, v, u, w, mat=HOUT, dik=1.1, rug=HOUT):
    """Een gekruist latwerk voor een schot."""
    q = box(*v); L = [LineString([(x, v[1]), (x+k*(v[3]-v[1]), v[3])]).buffer(dik, cap_style=2) for k in (-1, 1) for x in np.arange(v[0]-(v[3]-v[1]), v[2]+(v[3]-v[1]), w)]; st(g, unary_union(L).intersection(q), u-2, u, mat); st(g, q, u-4, u-3, rug); rand_78(g, q, 2, u, 1, mat)


def ruitjes_168(g, v, u, w=13.4, h=20.):
    """Glas in lood met zeshoekige ruitjes en vierkantjes ertussen."""
    x0, y0, x1, y1 = v; q = box(*v); L = []; st(g, v, u-2, u-1, GLAS)
    for i in range(int((x1-x0)/w)+3):
        for j in range(int((y1-y0)/h)+3):
            X, Y = (x0+x1)/2+(i-int((x1-x0)/w/2)-1)*w, y0+(j-.3)*h; a = w/2; L += [LineString([(X, Y-a), (X+a, Y), (X, Y+a), (X-a, Y), (X, Y-a)]), LineString([(X, Y+a), (X, Y+h-a)])]
    st(g, unary_union([l.buffer(.6, cap_style=2) for l in L]).intersection(q), u-1.2, u-.2, LOOD)


# ---- figuur 1: de noordoostelijke vleugel ----
C1_168, UB = 642.5, 14.                                                          # as van de gevel, en hoeveel de verdieping uitsteekt
f_168 = lambda x, o=0.: 239.2+abs(C1_168-x)*.305+o


def fig_1(g):
    c, L = C1_168, 126.; s = lambda x: 2*c-x
    onder_168(g); boven_168(g); kap_168(g)
    # de zijgevels, de vloeren en de achterwand: zo staat de vleugel als een gebouw
    for k, x, X in ((-1, 412, 396), (1, s(412), s(396))): zijwand_78(g, x, 0, k, lambda: zij_onder_168(g, L)); zijwand_78(g, X, UB, k, lambda: zij_boven_168(g, L+UB))
    st(g, (413, 594, s(413), 600), -L, 0); st(g, (431, 592.6, s(431), 593.8), -16, 11); st(g, (414, 600.3, s(414), 619.8), -17, -3); st(g, (398, 580, s(398), 592), -L, UB-17.4); st(g, (412, 890, s(412), 899.6), -L, -17.4); st(g, [(412, 899.6), (412, 592), (397, 592), (397, f_168(397, 19)), (c, f_168(c, 19)), (s(397), f_168(397, 19)), (s(397), 592), (s(412), 592), (s(412), 899.6)], -L-8, -L-.4, WIT)


def onder_168(g):
    """De begane grond: voet, stijlen, regels, andreaskruisen, vullingen, vensters en het bord."""
    c = C1_168; s = lambda x: 2*c-x; b = -2.6
    keien_168(g, [(408, 955.6), (s(405), 955.6), (s(404), 1004), (820, 990), (740, 984), (640, 988), (540, 980), (470, 992), (404, 1006)], 6, 42, 17, 3); st(g, (407, 938.4, s(407), 955.2), -14, 7.6, GRAN)
    rol_168(g, (469, 914.6, s(469), 938), 5, 8.9, lambda x, i: BAK if i % 5 else ZWART, 18); [keien_168(g, v, 5, 21, 11.8, z) for v, z in (((409, 914.6, 468.6, 938), 5), ((s(468.6), 914.6, s(409), 938), 8))]
    dwars_78(g, 408.4, s(408.4), [(-17, 914.2), (5.4, 914.2), (5.4, 903), (1, 898.4), (-17, 898.4)], HOUT, 1)
    for x0, x1 in ((412, 431), (501, 520), (583, 600), (s(600), s(583)), (s(520), s(501)), (s(431), s(412))): stijl_168(g, x0, x1, 640.4, 898, 0, *((733, 836) if 490 < x0 < 790 else ()))
    st(g, (412.4, 620, s(412.4), 640), -17, .6); dwars_78(g, 413, s(413), [(.6, 621), (3, 622.6), (3, 625), (.6, 627)], HOUT, 1); n = 48; w = (s(431)-431)/n; [st(g, [(431+i*w+.4, 639.6), (431+(i+.5)*w, 633), (431+(i+1)*w-.4, 639.6)], .6, 2.2) for i in range(n)]
    vakken = [(431, 501), (520, 583), (600, s(600)), (s(583), s(520)), (s(501), s(431))]
    for i, (a, d) in enumerate(vakken):                                                                                                # de vullingen onder de verdieping
        m = (a+d)/2; [verband_168(g, (a+.4, y0, d-.4, y1), b, 8, 25, None, (m, y0)) for y0, y1 in ((640.4, 648.4), (671.6, 679.8))]; q = (a+.4, 648.4, d-.4, 671.6)
        if i in (1, 3): e = Polygon([(m, 651), (m+9, 660), (m, 669), (m-9, 660)]); [st(g, t, b-11, b+.02, BAK) for j in range(9) for t in delen(box(q[0]+j*(d-a-.8)/9+.35, 652.4, q[0]+(j+1)*(d-a-.8)/9-.35, 667.6).difference(e.buffer(.6)))]; st(g, e, b-11, b, ZWART, [Point(m, 660).buffer(1.6, 4)]); [verband_168(g, (a+.4, y0, d-.4, y1), b, 4, 21, lambda x, y: ZWART, (m, y0)) for y0, y1 in ((648.4, 652.4), (667.6, 671.6))]; st(g, q, b-11, b-.7, MORTEL)
        else: vis_168(g, q, b, (m, 660), 5.5, [(m+t, 660) for t in ((0,) if i in (0, 4) else (-27, 0, 27))])
        lijstjes_168(g, box(a, 640.4, d, 680), b); st(g, (a, 680, d, 693.6), -17, 0)
    st(g, (431, 693.6, 501, 697), -17, 1.4); st(g, (s(501), 693.6, s(431), 697), -17, 1.4)
    for a, d in (vakken[0], vakken[4]):                                                                                                # de vakken met een andreaskruis
        m = (a+d)/2; kruis = unary_union([LineString([(a-6, y0), (d+6, y1)]).buffer(8, cap_style=2) for y0, y1 in ((680, 915), (915, 680))]); q = box(a+.4, 697.4, d-.4, 898); verband_168(g, q, b, 10.03, 28, lambda x, y: ZWART if y < 727 or (866 < y < 878 and abs(x-m) < 20) else BAK, (m, 697.4)); st(g, [(m, 706.6), (m+5.4, 712), (m, 717.4), (m-5.4, 712)], b-3, b+.1, WIT); [lijstjes_168(g, t, b) for t in delen(q.difference(kruis))]; kruis_163(g, a, 697.4, d, 898, 15, -15, .2)
    # de luifel op consoles en de vensters eronder
    dwars_78(g, 505, s(505), omtreklijn([(-2, 686), (12, 686), (20, 673), (21.4, 673), (21.4, 678), [(19, 681), (18, 685)], (21, 688), (21, 692), (-2, 692)]), HOUT, 1); [zijwand_78(g, x+4.4, 20, 1, lambda: st(g, omtreklijn([(4, 692.2), (20, 692.2), (20, 728), [(18, 724), (13, 722)], (12.4, 716), [(9, 713), (7, 708), (9, 703)], (5, 700)]), -8.8, 0)) for x in (510.5, 591.5, s(591.5), s(510.5))]; [st(g, (x-5.4, 720, x+5.4, 724), 0, 7) for x in (510.5, 591.5, s(591.5), s(510.5))]
    for a, d in (vakken[1], vakken[3]):
        raster_168(g, (a+2, 698, d-2, 727), -4, 9.6, HOUT, 1.1, NOTEN); st(g, (a, 727, d, 732), -17, -2); [g.raam((a+1, 732.4, d-1, 847), 2, 4, 3.4, u, BRONS, 2) for u in (-5, -14)]; st(g, (a, 847.4, d, 851.4), -17, 3.4); st(g, (a, 851.6, d, 865), -17, 0)
    a, d = vakken[2]; st(g, (a, 697.4, d, 848), -17, -9); rand_78(g, box(a+3, 698, d-3, 728), 3, -9, 6); st(g, (a+10, 703, d-10, 723), -9, -6, WIT); X = 617
    for t in ([(0, 0, 10, 2), (4, 0, 6, 12)], 'O', [(28, 0, 30, 12), (28, 10, 36, 12)], [(42, 0, 44, 12), (42, 10, 50, 12)]): st(g, Point(X+20, 713).buffer(6.2, 10), -6, -5, ZWART, [Point(X+20, 713).buffer(4, 10)]) if t == 'O' else [st(g, (X+p, 707+q, X+r, 707+z), -6, -5, ZWART) for p, q, r, z in t]
    dwars_78(g, a, d, omtreklijn([(-9, 728.4), (-1, 728.4), (-1, 730), [(-3, 732), (-5, 735)], (-9, 735)]), HOUT, 1); rand_78(g, box(a+3, 735.4, d-3, 847), 4, -9, 6); st(g, (a+10, 757, d-10, 838), -9, -7, WIT); st(g, (a+10, 740, d-10, 750), -9, -6); [st(g, Point(x, 745).buffer(3.6, 10), -6, -5, HOUT, [Point(x, 745).buffer(1.8, 8)]) for x in np.arange(a+15, d-12, 8.1)]; [st(g, (x-.5, 758, x+.5, 837), -7, -6.4) for x in (a+13, c-4, c+5, d-13)]; st(g, (a, 847.4, d, 851.4), -17, 3.4); st(g, (a, 851.6, d, 865), -17, 0)
    for a, d in vakken[1:4]: verband_168(g, (a+.4, 865.4, d-.4, 898), b, 10.8, 30, lambda x, y: BAK, ((a+d)/2, 865.4)); lijstjes_168(g, box(a, 865, d, 898), b)


def boven_168(g):
    """De verdieping: vloerrand op balkkoppen, stijlen, kruisen in visgraat, vensters met latwerk en het wapenschild."""
    c, U = C1_168, UB; s = lambda x: 2*c-x; b = U-2.6
    P = [(396, 577), (s(396), 577), (s(396), 592.4)]; A = [(412, 592.4)]
    for x in (510.5, 591.5): A += [(x-14, 592.4), (x-12.6, 597), (x-10, 595.4), (x-9, 599), (x+9, 599), (x+10, 595.4), (x+12.6, 597), (x+14, 592.4)]
    A = A+[(s(x), y) for x, y in A[::-1]]; st(g, P+A[::-1]+[(396, 592.4)], U-17, U); st(g, (396, 577, s(396), 580), U, U+1.2)
    for x in (510.5, 591.5, s(591.5), s(510.5)):                                                                                       # de balkkoppen met hun rollen
        zijwand_78(g, x+8.6, U-1, 1, lambda: st(g, omtreklijn([(0, 599.3), (14, 599.3), (14, 619.7), (12, 619.7), [(12, 617), (9, 616)], [(6, 616), (5, 613)], [(3, 612), (2, 609)], (0, 607)]), -17.2, 0)); [st(g, (x-8.6, y, x+8.6, y+2.4), 0, u) for y, u in ((605, U+.4), (610, 11), (615, 7))]
    for a, d in ((431, 501.4), (519.6, 582.4), (600.6, s(600.6)), (s(582.4), s(519.6)), (s(501.4), s(431))):                            # de schuine schotjes tussen de balkkoppen
        n = round((d-a)/9); w = (d-a)/n; schuin_168(g, 599.4, U-2, 619.6, 1, lambda: (st(g, (a, 599.4, d, 619.6), -2, 0), st(g, Polygon([(a, 606.6), *[(a+(i+t)*w, y) for i in range(n) for t, y in ((.08, 610), (.3, 612), (.5, 617.6), (.7, 612), (.92, 610))], (d, 606.6)]), 0, 1.6), [st(g, Point(a+(i+.5)*w, 603.4).buffer(1.6, 6), 0, .8, WIT) for i in range(n)]))
    for k in (-1, 1):                                                                                                                  # de hoek: twee balkkoppen en gesneden consoles
        x = 396 if k < 0 else s(396); X = lambda a: x-k*a; st(g, [(X(0), 592.7), (X(17), 592.7), (X(17), 616), (X(0), 616)], -16, U); g.krul(X(8.6), 604, 7, U, .7, k, 90, KOPS, 2, .2)
        kar = [(0, 616.3), (15.6, 616.3), (15.6, 664), [(12, 660), (9, 656)], (8, 652), (12, 648), [(8, 646), (3, 641)], (2, 636), [(6, 634), (2, 630)], (4, 626), [(1, 623), (0, 620)]]; st(g, omtreklijn([[(X(a), y) for a, y in p] if isinstance(p, list) else (X(p[0]), p[1]) for p in kar]), -16, -1)
        xs = 421.5 if k < 0 else s(421.5); zijwand_78(g, xs+8, U-1, 1, lambda: st(g, omtreklijn([(0, 592.7), (14, 592.7), (13, 664), [(10, 660), (7, 656)], (6, 652), (10, 648), [(6, 646), (2, 641)], (1, 636), [(5, 634), (1, 630)], (3, 626), [(1, 623), (0, 620)]]), -16, 0))
    # de stijlen; de hoek is dubbel, met gesneden ornament
    for k in (-1, 1):
        x = 396 if k < 0 else s(396); y0 = f_168(396, 22); st(g, (min(x, x-k*16.4), y0, max(x, x-k*16.4), 576.7), U-17, U); st(g, (min(x-k*17.4, x-k*34.6), y0, max(x-k*17.4, x-k*34.6), 576.7), U-17, U-.4)
        for m, r in ((8.2, 5), (26, 5)): X = x-k*m; [st(g, omtreklijn([(X-r, y), [(X-r*.4, y-6), (X, y-12)], [(X+r*.4, y-6), (X+r, y)], [(X+r*.4, y+6), (X, y+12)], [(X-r*.4, y+6), (X-r, y)]]), U-.5, U+1.2) for y in (530,)]; [bloemblad(g, X, 486, 9, 4, t, 1.6, U-.2, .6, HOUT) for t in (0, 90, 180, 270)]
    for x0, x1 in ((501, 520), (s(520), s(501))): stijl_168(g, x0, x1, f_168(x0 if x0 < c else x1, 24), 576.7, U, 404, 508)
    for x0, x1 in ((583, 600), (s(600), s(583))): stijl_168(g, x0, x1, 364, 576.7, U, 404, 508); st(g, (x0+4.5, 532, x1-4.5, 538), U, U+3); st(g, (x0+4.5, 538.3, x1-4.5, 541), U, U+1.6)
    # wandplaten, een zaagtandlaag ertussen, en het schot van de topgevel met zijn uitgezaagde onderrand
    st(g, (431, 347, s(431), 363), U-17, U-1)
    for a, d in ((431, 501), (520, 583), (600, s(600)), (s(583), s(520)), (s(501), s(431))): st(g, (a, 377.4, d, 394), U-17, U-.6); n = round((d-a)/6.4); w = (d-a)/n; [st(g, [(a+i*w+.3, 376.8), (a+(i+1)*w-.3, 376.8), (a+(i+.5)*w, 366)], U-14, b, BAK) for i in range(n)]; [st(g, [(a+i*w+.3, 363.6), (a+(i+1)*w-.3, 363.6), (a+(i+.5)*w+.01, 373)] if 0 < i else [(a+.3, 363.6), (a+w*.5, 363.6), (a+w*.5, 370)], U-14, b-.8, ZWART) for i in range(n)]; st(g, (a, 363.4, d, 377), U-14, b-1.2, MORTEL)
    n = 54; x0, w = 397.4, (2*c-2*397.4)/54
    for i in range(n):
        a, d = x0+i*w+.2, x0+(i+1)*w-.2; m = (a+d)/2; st(g, Polygon([(a, f_168(a, 6)), *([(c, f_168(c, 6))] if a < c < d else []), (d, f_168(d, 6)), (d, 350), (m+1.6, 353), (m+2.6, 356), (m, 361), (m-2.6, 356), (m-1.6, 353), (a, 350)]).difference(unary_union([Point(m, 334).buffer(2.6, 6), Point(m-.01, 344).buffer(1.2, 5)]) if i % 2 else Point(m, 341).buffer(1.2, 5)), U, U+2)
    st(g, [(397.4, f_168(397.4, 6)), (c, f_168(c, 6)), (s(397.4), f_168(397.4, 6)), (s(397.4), 346.6), (397.4, 346.6)], U-4, U-.4)
    # de vakken: visgraat achter de kruisen, vensters, het schild en de borstwering
    for a, d in ((431, 501), (s(501), s(431))): m = (a+d)/2; q = box(a+.4, 394.4, d-.4, 576.6); kruis = unary_union([LineString([(a-6, y0), (d+6, y1)]).buffer(8, cap_style=2) for y0, y1 in ((379, 592), (592, 379))]); vis_168(g, q, b, (m-19.4, 485.4), 7.3, [(m-19.4, 485.4), (m+19.4, 485.4)]); [lijstjes_168(g, t, b) for t in delen(q.difference(kruis))]; kruis_163(g, a, 394.4, d, 576.6, 15, U-15, U+.2)
    for a, d in ((520, 583), (s(583), s(520))):
        m = (a+d)/2; [st(g, omtreklijn([(m+k*32, 380), (m+k*2, 380), [(m+k*3, 384), (m+k*8, 387), (m+k*12, 391)], (m+k*32, 391)]), U-.7, U+2) for k in (-1, 1)]; raster_168(g, (a+3, 395, d-3, 430), U-4, 10.6, HOUT, 1.1, NOTEN); st(g, (a, 430, d, 433), U-17, U-2); [g.raam((a+2, 433.4, d-2, 520), 2, 3, 4, u, BRONS, 2) for u in (U-5, U-14)]
    a, d = 600, s(600); [st(g, omtreklijn([(c+k*42, 380), (c+k*2, 380), [(c+k*4, 384), (c+k*10, 387), (c+k*14, 391)], (c+k*42, 391)]), U-.7, U+2) for k in (-1, 1)]; schild_168(g, (a, 394.4, d, 520), U)
    dwars_78(g, 520, s(520), [(U-17, 520.4), (U-2, 520.4), (U+2, 524.6), (U-17, 524.6)], HOUT, 1); dwars_78(g, 505, s(505), omtreklijn([(U-1, 520.4), (U+3, 525), (U+13, 528), (U+13, 530), [(U+10, 531), (U+8, 533)], (U+3, 533), (U-1, 536)]), HOUT, 1); [zijwand_78(g, x+4, U+9, 1, lambda: st(g, omtreklijn([(2, 533.3), (9, 533.3), (9, 547), [(7, 545), (4, 541)], (2, 538)]), -8, 0)) for x in (510.5, 591.5, s(591.5), s(510.5))]
    st(g, (520, 525, s(520), 531), U-17, U-1)
    for a, d in ((520, 583), (600, s(600)), (s(583), s(520))):
        q = box(a+.4, 531.4, d-.4, 576.6); m = (a+d)/2; w = d-a

        def kies(x, y):
            r = int((y-531.4)//7.53); e = abs(x-m)/w
            return BAK if (r in (1, 5) and e > .28) or (r == 3 and .14 < e < .34) or (r in (2, 4) and w > 70 and e < .16) else ZWART
        verband_168(g, q, b, 7.53, w/4.0, kies, (m, 531.4)); lijstjes_168(g, q, b)


def schild_168(g, v, U):
    """Het gebeeldhouwde vak: een schild met de adelaar (van de foto genomen) onder een kroon, op een geruit veld."""
    c = C1_168; x0, y0, x1, y1 = v; st(g, v, U-17, U-8); rand_78(g, box(*v), 3, U-8, 7); rand_78(g, box(x0+3, y0+3, x1-3, y1-1), 3, U-8, 4.6); raster_168(g, (x0+9, 398, x1-9, 436), U-5.4, 8.6, HOUT, .9, NOTEN)
    R = [(c, 440), [(c-14, 439), (c-26, 433)], [(c-34, 436), (c-35, 441)], [(c-31, 448), (c-27, 455), (c-28, 462)], [(c-31, 474), (c-36, 486), (c-36, 496)], [(c-34, 504), (c-24, 509), (c-14, 510)], [(c-6, 512), (c-2, 516), (c, 519)]]; H = omtreklijn(R); P = Polygon(H+[(2*c-x, y) for x, y in H[::-1]]); st(g, P, U-8, U-4.4); rand_78(g, P, 2, U-4.4, 1.8)
    wit = box(604, 440, 681, 510).intersection(P.buffer(-3.2)).difference(unary_union(lijnwerk(B_168, 'wapen', (602, 394, 683, 520), klein=2, sluit=0))); [st(g, d, U-4.5, U-2.6, HOUT) for e in delen(wit) for d in delen(e.buffer(-.35).buffer(.6)) if d.area > 5]
    st(g, omtreklijn([(c-16, 434), [(c-15, 429), (c-12, 426), (c, 424.6)], [(c+12, 426), (c+15, 429), (c+16, 434)], [(c+8, 431.6), (c, 431), (c-8, 431.6)]]), U-6, U-2); [st(g, LineString(vloei([(c+k*13, 427), (c+k*17, 418), (c+k*12, 411), (c, 409)], 4)).buffer(1.7), U-6, U-2.6+abs(k)*.2) for k in (-1, -.42, .42, 1)]; [bloemblad(g, c+k*t, 425, 9, 5, 18*k*t/11, 2, U-4, .6, HOUT) for k in (-1, 1) for t in (0, 11)]; bol(g, c, 406, 3, 3, hoog=3, uit=U-5, mat=HOUT); [st(g, v_, U-5, U-2.6) for v_ in ((c-1, 397, c+1, 404), (c-3.4, 399, c+3.4, 401))]


def schuin_168(g, y0, u0, y1, u1, doe):
    """Teken op een vlak dat van (y0, u0) naar (y1, u1) helt."""
    k = (u1-u0)/(y1-y0); draai_78(g, [1, 0, 0, 0, 0, 1, k, -u0-k*(g.H-y0), 0, 0, 1, 0], doe)


def zij_onder_168(g, L):
    """Een zijgevel van de begane grond, in de maten van de voorgevel."""
    b = -2.6; keien_168(g, (0, 955.6, L, 996), 6, 40, 17, 11); st(g, (-7, 938.4, L, 955.2), -14, 7.4, GRAN); rol_168(g, (0, 914.6, L, 938), 5, 8.9, None, 18); dwars_78(g, -1, L, [(-17, 914.2), (5.2, 914.2), (5.2, 903), (1, 898.4), (-17, 898.4)], HOUT, 1); st(g, (17.4, 620, L, 640), -17, .4); [stijl_168(g, x, x+17, 640.4, 898, 0, 733, 836) for x in (62, L-17.4)]
    for a, d in ((17, 62), (79, L-17.4)):
        for y0, y1 in ((640.4, 679.8), (693.6, 790), (804, 898)): verband_168(g, (a+.4, y0, d-.4, y1), b, 9.9, 28, lambda x, y: ZWART if y0 < 650 and 650 < y < 670 else BAK, (a, y0)); lijstjes_168(g, box(a, y0, d, y1), b)
        st(g, (a, 679.8, d, 693.6), -17, 0); st(g, (a, 790, d, 804), -17, 0)


def zij_boven_168(g, L):
    b = -2.6; U = 0; y = f_168(396, 22); st(g, (0, 577, L, 592.4), -17, U); [stijl_168(g, x, x+17, y, 576.7, U, 404, 508) for x in (76, L-17.4)]; st(g, (17.4, y, L, 377), -17, -.4)
    for x in (40, 84, L-18): st(g, (x, 592.7, x+17, 616), -17, 0); st(g, (x+2, 616.3, x+15, 620), -16, -4)
    for a, d in ((17, 76), (93, L-17.4)):
        for y0, y1 in ((377.4, 470), (484, 576.6)): verband_168(g, (a+.4, y0, d-.4, y1), b, 9.9, 28, None, (a, y0)); lijstjes_168(g, box(a, y0, d, y1), b)
        st(g, (a, 470, d, 484), -17, 0)


def karbeel_168(g, x, u0, dy, w=10.):
    """Een gezwaaid karbeel van de wand naar de gording; de vorm komt uit de doorsnede."""
    P = [(0, 402), [(8, 392), (18, 384), (24, 378)], (28, 372), [(32, 352), (44, 345), (50, 340)], (58, 326), (58, 316.4), (44, 316.4), [(30, 336), (14, 360), (0, 378)]]; zijwand_78(g, x+w/2, u0, 1, lambda: st(g, omtreklijn([[(-a, y+dy) for a, y in p] if isinstance(p, list) else (-p[0], p[1]+dy) for p in P]), -w, 0))


def kap_168(g):
    """Het dak: leien op beschot, sparren, gordingen op karbelen, windveren, hanebalk en makelaar."""
    c, U, V = C1_168, UB, 108.; s = lambda x: 2*c-x; f = f_168; x0 = 279.; R = lambda a, b, o0, o1: [(a, f(a, o0)), (b, f(b, o0)), (b, f(b, o1)), (a, f(a, o1))]
    P = [(x0, -138, f(x0)), (x0, V+3, f(x0)), (c, V+3, f(c)), (c, -138, f(c))]; dakvlak_12(g, P, 3.6, HOUT, (17, 18.6, 'recht')); dakvlak_12(g, [(s(x), u, y) for x, u, y in P][::-1], 3.6, HOUT, (17, 18.6, 'recht')); stang_78(g, (c, -138, f(c, -2)), (c, V-10, f(c, -2)), 2.6, LOOD)

    def helft():
        for u in (-132, -88, -44, 4, 40, 74): st(g, R(x0+4, c, 4.2, 18), u, u+9)
        for o0, o1, a, e in ((4, 6.6, V-6, V+3), (6.8, 9.6, V-6, V+1), (9.8, 25, V-8, V)): st(g, R(300, c, o0, o1), a, e)
        st(g, omtreklijn([(300.2, f(300, 4)), (300.2, f(300, 25)), [(296, 366), (290, 363)], [(284, 368), (276, 366), (271, 361)], (277, 356), (274, 350), (281, f(281, 4))]), V-8, V); st(g, omtreklijn([(281, 348), [(274, 340), (271, 330), (271, 321)], [(277, 330), (285, 333), (296, 333)], (296, f(296, 2)), (285, 345)]), V-7, V+2); [g.krul(x, y, r, V+t, 1.4, k, a, HOUT, 1.4, .24) for x, y, r, k, a, t in ((279, 358, 5, -1, 200, 0), (281, 339, 4.6, 1, 60, 2))]
        for x, y, u in ((511, 297, 1), (413, 327, 1), (351, 346, 0)): st(g, (x-8, y, x+8, y+16), -120 if not u else 0, 99)
        st(g, omtreklijn([(395.6, 408), (395.6, 388), [(388, 376), (376, 366), (366, 362.4)], (348, 362.4), (351, 369), [(357, 372), (364, 374)], (367, 383), [(375, 385), (379, 390)], (383, 399), [(389, 402), (393, 406)]]), 0, 10); st(g, omtreklijn([(395.6, 408), (395.6, 388), [(388, 376), (376, 366), (366, 362.4)], (348, 362.4), (351, 369), [(357, 372), (364, 374)], (367, 383), [(375, 385), (379, 390)], (383, 399), [(389, 402), (393, 406)]]), -112, -102)
        karbeel_168(g, 511, U, -2.6); karbeel_168(g, 413, U, 27.4)
        st(g, Polygon([(c-12, f(c-12, 25.4)), (c-60, f(c-60, 25.4)), (c-60, 283), (c-12, 283)]).difference(unary_union([Point(c-x+a*2.6, 276+b*2.6).buffer(2.1, 6) for x in (20, 32, 44) for a, b in ((0, -1), (1, .6), (-1, .6))])), V-6, V-3)
    beide(g, c, helft); st(g, (c-8, 257, c+8, 273), 0, 96); st(g, [(530, 297), (548, 283), (s(548), 283), (s(530), 297)], V-9, V-1); [st(g, omtreklijn([(c+k*12, 297.3), (c+k*88, 297.3), [(c+k*87, 300), (c+k*84, 301)], (c+k*16, 301), [(c+k*13, 304), (c+k*12, 306)]]), V-8, V-2) for k in (-1, 1)]
    # de makelaar: een gesneden kop met een kruisbloem en onderaan een hanger
    def silhouet(P): L = omtreklijn([[(-a, y) for a, y in p] if isinstance(p, list) else (-p[0], p[1]) for p in P]); return Polygon([(c+a, y) for a, y in L]+[(c-a, y) for a, y in L[::-1]])
    st(g, silhouet([(11.6, 189.4), (12.6, 189.4), (12.6, 192), (11.4, 194), (13, 200), (11.4, 206), (14, 211), (14, 217), (11, 219), (11, 222), (13.4, 226), (13.4, 231), (11, 233), (11, 298), (11.6, 301), [(9, 306), (9, 311)], (12.4, 315), (8, 319), (5, 325), (3, 329), (9.6, 332), (10.4, 337), (7, 338), (3, 337), (3, 341), (5.4, 344), (0, 351)]), V-10, V+4)
    st(g, (c-9, 234, c+9, 297), V+4, V+5.2, HOUT, [Point(c, y).buffer(2.6, 8) for y in (253, 293)]); [st(g, [(c, y-4), (c+3, y), (c, y+4), (c-3, y)], V+4, V+6) for y in (212, 201)]; [st(g, (c+k*14, 232.4, c+k*14+k*4, 246) if k > 0 else (c-18, 232.4, c-14, 246), V-6, V+2) for k in (-1, 1)]
    st(g, silhouet([(0, 153), (1.6, 159), (5, 162), (6.4, 165), (3, 167.4), (8.4, 166), (9.6, 162.6), (12, 167), (15.6, 171.6), (12, 175), (10, 180), (8, 178), (3.4, 176.6), (3, 180), (7, 182), (6, 186), (3.4, 189.3)]).buffer(.05), V-5, V-1); st(g, Point(c, 173).buffer(3, 10), V-1, V+.6)
    [bloemblad(g, c, 173, 11, 5, t, 2, V-1.4, .7, HOUT) for t in (0, 90, 270)]


# ---- figuur 2: de doorsnede over de voorgevel ----
def fig_2(g):
    """De doorsnede over de voorgevel, buiten links; achter het snijvlak staan de stijl, het karbeel en de gordingen in zicht."""
    D = 70.; sn = lambda v, mat=HOUT, kop=KOPS: (st(g, vlak_(v), -D, -1.4, mat), st(g, vlak_(v), -1.5, 0, kop)); zicht = lambda v, a=-30, b=-18, mat=HOUT: st(g, vlak_(v), a, b, mat)

    def muur(x, y0, y1, w=13.6):
        n = max(1, round((y1-y0)/9.9)); h = (y1-y0)/n
        for i in range(n): [st(g, (x+.2, y0+i*h+.5, x+w-.2, y0+(i+1)*h-.5), max(a, -D), a+28.6 if a < -28 else 0, BAK) for a in ((-29, -58.6, -88) if i % 2 else (-14.6, -44, -73.6))] if i % 2 else [st(g, (x+.2, y0+i*h+.5, x+w-.2, y0+(i+1)*h-.5), max(a, -D), min(a+28.6, 0), BAK) for a in (-14.6, -44, -73.6)]
        st(g, (x+.5, y0, x+w-.5, y1), -D, -.5, MORTEL)
    # makelaar, dakvlak, gordingen en karbelen
    [(st(g, v, -13, -1.4), st(g, v, -1.5, 0, KOPS)) for v in ((104, 155, 113.6, 163.4), (105, 168, 114, 322), (107.6, 334, 115, 352))]; [st(g, v, -13, -3.4) for v in ((105, 163.4, 113.6, 168), (107.6, 322, 114.4, 334))]; sn((114.4, 237, 262, 243.2)); sn((115, 243.6, 127, 276)); sn((108, 283.4, 126.6, 300)); sn((115, 277.6, 203.6, 283)); zicht((127.3, 243.6, 204, 258), -26, -10); zicht((127.3, 258.4, 204, 277.2), -34, -30, WIT); zicht((127, 284, 204, 299), -52, -44); zicht((115.4, 299.4, 204, 315), -26, -10); zicht((115.4, 329, 204, 345), -58, -42); zicht((115.4, 316, 204, 328.4), -66, -62); zicht((111, 346, 126, 364), -58, -44)
    K = [(207.6, 402), [(199, 392), (189, 384), (183, 378)], (179, 372), [(175, 352), (163, 345), (157, 340)], (149, 326), (149, 316), (163, 316), [(177, 336), (193, 360), (207.6, 378)]]; schuif_ = lambda P, d: [[(x, y+d) for x, y in p] if isinstance(p, list) else (p[0], p[1]+d) for p in P]; zicht(Polygon(omtreklijn(K)), -23, -13); zicht(Polygon(omtreklijn(schuif_(K, 29.6))), -55, -45)
    for i in range(9): x = 129+i*8.4; zicht((x, 348, x+7.6, 357), -64, -60)
    # de wand van de verdieping: platen, vulling, venster-onderdorpel en vloer
    sn((203.8, 243.6, 209.4, 354)); sn((210, 243.6, 219.6, 263)); sn((210, 283.4, 226.6, 302.8)); st(g, (209.8, 263.4, 224, 283), -D, -4, WIT); [muur(210.2, y0, y1) for y0, y1 in ((303.2, 346.6), (363.4, 377))]; sn((207, 347, 226.6, 363)); sn((210, 377.4, 226.6, 395)); muur(212.6, 395.4, 519.6); [zicht(v, -D, -20) for v in ((207, 363.4, 226.4, 376.8), (207, 395.4, 226.4, 519.6), (207, 538.4, 226.4, 576.6))]; sn((227, 347, 230.6, 588)); sn((210, 520, 226.6, 538)); sn(omtreklijn([(209.6, 519), (209.6, 531), (202, 533), (195.4, 533), (195.4, 529)])); zicht(Polygon(omtreklijn([(199, 533.4), (207, 533.4), (207, 547), [(204, 544), (201, 540)]])), -26, -18); muur(212.6, 538.4, 576.6); sn((207, 577, 226.6, 598.4)); sn((227, 588.4, 284, 594.4)); [sn((x, y0, x1, y1)) for x, y0, x1, y1 in ((214, 604.6, 264, 609.6), (240, 610, 256, 619))]; [sn((226, y0, 262, y0+4.6)) for y0 in (321.6, 342.6)]
    # de sprong: schuin schotje, balkkop en console in zicht, daaronder de begane grond
    sn([(207.4, 598.8), (212, 598.8), (221, 617.4), (221, 622), (218.6, 622)]); zicht(Polygon(omtreklijn([(206.6, 598.8), (221, 598.8), (221, 620), (209, 620), [(209, 617), (212, 616)], (208, 614)])), -30, -14); zicht(Polygon(omtreklijn([(207, 620.4), (221, 620.4), (221, 664), [(217, 660), (214, 656)], (213, 652), (217, 648), [(213, 646), (209, 641)], (208, 636), [(212, 634), (208, 630)], (210, 626), [(208, 623), (207, 621)]])), -30, -14)
    sn((221, 622.4, 238.6, 640)); st(g, (221.4, 600, 238.6, 622), -D, -4); muur(224.6, 640.4, 677.6); sn((221, 678, 238.6, 697)); sn(omtreklijn([(220.6, 692), (200.6, 692), (200.6, 673), (202.4, 673), [(203, 680), (207, 685)], (220.6, 685)])); zicht(Polygon(omtreklijn([(205, 692.4), (221, 692.4), (221, 729), [(218, 724), (213, 721)], (212, 716), [(208, 713), (206, 708), (208, 703)], (204, 700)])), -30, -20); muur(224.6, 697.4, 849.6); sn((221, 850, 238.6, 867)); muur(224.6, 867.4, 896.6); sn((239.4, 610, 242.6, 919)); [zicht(v, -D, -20) for v in ((221, 640.4, 238.4, 677.8), (221, 697.4, 238.4, 849.8), (221, 867.4, 238.4, 896.8))]
    sn([(221, 897), (239, 897), (239, 914), (216, 914), (216, 902)]); [st(g, (216, 914.4, 239, 937.6), -8.9*(i+1)+.4, -8.9*i, BAK) for i in range(7)]; st(g, (216.6, 914.4, 238.6, 937.6), -D, -.5, MORTEL); st(g, (214, 938, 241, 954.6), -D, 0, GRAN); st(g, [(214, 955), (241, 955), (239, 968), (232, 974), (226, 986), (214, 990)], -D, -.6, GRAN); sn((243, 919.4, 295, 926)); st(g, (243, 900, 247, 919), -D, -1)


# ---- figuur 3: de hoofddeur ----
def fig_3(g):
    """De hoofddeur onder haar afdak, met een stuk van de wand links en rechts."""
    c, b, U = 369.5, -2.6, UB; s = lambda x: 2*c-x
    # voet: maaiveldband, rollaag, onderregel, drempel en stoep
    st(g, (132, 1430.4, 690, 1440), -16, 9, GRAN); st(g, (134, 1413.4, 690, 1430), -16, 6.6, GRAN); [rol_168(g, v, 4, 8.9, lambda x, i: BAK if i % 5 else ZWART, 18) for v in ((134, 1388.6, 276.6, 1413), (462.4, 1388.6, 690, 1413))]; [dwars_78(g, x0, x1, [(-17, 1388.2), (4.4, 1388.2), (4.4, 1377), (1, 1372.4), (-17, 1372.4)], HOUT, 1) for x0, x1 in ((134, 276.6), (462.4, 690))]; st(g, (272.6, 1410.4, 464, 1431), 6.8, 31, GRAN); st(g, (298.4, 1395.6, 440.6, 1410), -17, 5, GRAN); st(g, (274, 1410.4, 465, 1413), -17, 6.6, GRAN)
    for x0, x1 in ((162, 183), (553, 574), (665, 685)): stijl_168(g, x0, x1, 1111, 1372, 0, 1208, 1288)
    for x0, x1 in ((277, 298), (441, 462)): stijl_168(g, x0, x1, 1111, 1410, 0, 1214, 1386)
    st(g, (140, 1092, 690, 1110.6), -17, .6); dwars_78(g, 140, 690, [(.6, 1094), (3, 1095.6), (3, 1098), (.6, 1100)], HOUT, 1); st(g, (150, 1049, 690, 1067.6), U-17, U); st(g, (150, 1058, 690, 1062), -17, U-17.4)
    X = (229.5, 311.5, 428.5, 510.5, 592.5, 675.5)
    for x in X: zijwand_78(g, x+8.6, U-1, 1, lambda: st(g, omtreklijn([(0, 1068), (14, 1068), (14, 1091.7), (12, 1091.7), [(12, 1088), (8, 1087)], [(6, 1086), (5, 1083)], (0, 1080)]), -17.2, 0)); st(g, (x-8.4, 1080, x+8.4, 1091.7), -1, 5)
    for a, d in zip((165, *[x+8.8 for x in X]), (*[x-8.8 for x in X], 690)):
        n = max(1, round((d-a)/11)); w = (d-a)/n; schuin_168(g, 1068, U-2, 1091.6, 1, lambda: (st(g, (a, 1068, d, 1091.6), -2, 0), [st(g, LineString([(a+i*w+.8, 1090.6), (a+(i+.5)*w, 1080), (a+(i+1)*w-.8, 1090.6)]).buffer(1.1, join_style=2, cap_style=2), 0, 1.6) for i in range(n)], st(g, unary_union([Point(a+i*w, 1077).buffer(w*.46, 6) for i in range(n+1)]).intersection(box(a, 1070, d, 1079)), 0, .8)))
    # de wand links en rechts, met een vensterstrook naast de deur
    for x0, x1, m in ((183, 277, 230), (462, 553, 509), (574, 665, 621)):
        q = (x0+.4, 1111, x1-.4, 1149.6); [verband_168(g, (q[0], y0, q[2], y1), b, 10, 29, None, (m, y0)) for y0, y1 in ((1111, 1121.4), (1139.4, 1149.6))]; e = Polygon([(m, 1121.6), (m+10, 1130.4), (m, 1139.2), (m-10, 1130.4)]); n = round((x1-x0)/8.4); w = (q[2]-q[0])/n; [st(g, t, b-11, b, BAK) for i in range(n) for t in delen(box(q[0]+i*w+.35, 1121.8, q[0]+(i+1)*w-.35, 1139).difference(e.buffer(.6)))]; st(g, e, b-11, b, ZWART); st(g, (q[0], 1121.4, q[2], 1139.4), b-11, b-.7, MORTEL); lijstjes_168(g, box(x0, 1111, x1, 1150), b); st(g, (x0, 1150, x1, 1168), -17, 0); st(g, (x0, 1323.4, x1, 1339), -17, 0); verband_168(g, (x0+.4, 1339.4, x1-.4, 1372), b, 10.8, 30, None, (m, 1339.4)); lijstjes_168(g, box(x0, 1339, x1, 1372), b)
    verband_168(g, (574.4, 1168.4, 664.6, 1323), b, 10.3, 29, lambda x, y: BAK, (621, 1168.4)); lijstjes_168(g, box(574, 1168, 665, 1323.4), b)
    anker = unary_union([box(605.4, 1219.9, 635.6, 1230.2), box(613, 1230.2, 629, 1261.1), box(605.4, 1261.1, 635.6, 1271.4)]); st(g, anker.buffer(.35, join_style=2), b, b+.3, MORTEL); [st(g, (x0+.35, y0+.35, x1-.35, y1-.35), b-1, b+1, ZWART) for x0, x1, y0, y1 in ((605.4, 620.5, 1219.9, 1230.2), (620.5, 635.6, 1219.9, 1230.2), (613, 629, 1230.2, 1240.5), (613, 621, 1240.5, 1250.8), (621, 629, 1240.5, 1250.8), (613, 629, 1250.8, 1261.1), (605.4, 620.5, 1261.1, 1271.4), (620.5, 635.6, 1261.1, 1271.4))]
    for k in (-1, 1):
        x0, x1, h0, h1, w0, w1, m0, m1 = (183, 277, 218, 238, 238, 277, 183, 218) if k < 0 else (462, 553, 505, 521, 462, 505, 521, 553); st(g, (x0, 1168.4, x1, 1181), -17, .8); stijl_168(g, h0, h1, 1181.3, 1295.6, 0, 1210, 1284); st(g, (x0, 1296, x1, 1308), -17, .6); rol_168(g, (x0+.4, 1308.4, x1-.4, 1323), b, 8.6); lijstjes_168(g, box(x0, 1308, x1, 1323.4), b, 1.2)
        verband_168(g, (m0+.4, 1181.4, m1-.4, 1295.6), b, 10.4, 26, lambda x, y: BAK, (m0, 1181.4)); lijstjes_168(g, box(m0, 1181, m1, 1296), b); raster_168(g, (w0+1.4, 1182, w1-1.4, 1207), -4, 9, HOUT, 1.1, NOTEN); st(g, (w0, 1207.4, w1, 1211), -17, -2)
        st(g, (w0+.4, 1211.4, w1-.4, 1295.6), -12, -4, BRONS, [box(w0+5, 1216, w1-5, 1291)]); ruitjes_168(g, (w0+4.6, 1215.6, w1-4.6, 1291.4), -6)
    # bovenlicht, kalf en de twee deurvleugels met hun beslag
    st(g, (298, 1111, 441, 1168), -14, -4, HOUT, [box(312, 1116, 360, 1163), box(379, 1116, 427, 1163)]); stijl_168(g, 361, 378, 1111, 1167.6, -.4, 1118, 1160); [ruitjes_168(g, (x, 1115.6, x+48.8, 1163.4), -7, 13.2, 27) for x in (311.6, 378.6)]; dwars_78(g, 298.4, 440.6, omtreklijn([(-17, 1168), (1, 1168), [(3, 1170), (8, 1172)], (8, 1175), [(4, 1177), (1, 1181)], (-3, 1183), (-17, 1183)]), HOUT, 1)
    X = [298.4, 311, 324, 336.6, 349.6, 362]
    for k in (-1, 1): Z = X if k < 0 else [s(x) for x in X][::-1]; [st(g, (p+.2, 1183.3, q-.2, 1395), -12, -8.4 if i % 2 else -8) for i, (p, q) in enumerate(zip(Z, Z[1:]))]; st(g, omtreklijn([(c-k*71.1, 1183.4), (c-k*46, 1183.4), (c-k*46, 1197), [(c-k*56, 1200), (c-k*62, 1207), (c-k*65, 1216)], (c-k*66, 1338), (c-k*71.1, 1344)]), -8.3, -1.4)
    stijl_168(g, 363, 376, 1183.4, 1395, -4.4, 1206, 1386, 8, 2); st(g, [(363, 1196), (376, 1196), (369.5, 1208)], -4.4, -2.6)
    for y in (1235, 1343): beide(g, c, lambda: hang_168(g, y))
    st(g, unary_union([Point(387+a*7, 1306+t*8).buffer(4.6, 8) for a, t in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))]).difference(Point(387, 1311).buffer(1.6, 6)), -8, -6, STAAL); stang_78(g, (387, -8, 1303), (387, 0, 1303), 2, STAAL); stang_78(g, (386, -1, 1303), (404, -1, 1303), 1.7, STAAL)
    afdak_168(g, c)


def hang_168(g, y):
    """Een gehengsel: een band met een ruit als punt en vier krullen."""
    u = -8; st(g, Polygon([(303, y-4.4), (350, y-4.4), (354, y-5), (360, y), (354, y+5), (350, y+4.4), (303, y+4.4)]).difference(unary_union([Point(x, y).buffer(2, 6) for x in (321, 336)]+[Polygon([(354, y-2), (356.4, y), (354, y+2), (351.6, y)])])), u, u+2, STAAL)
    for x, d, r, k in ((327, -10, 8, 1), (344, -8.6, 6, -1), (313, -9, 5.4, 1), (327, 10, 8, -1), (344, 8.6, 6, 1), (313, 9, 5.4, -1)): g.krul(x, y+d, r, u, 1.8, k, 90 if d < 0 else 270, STAAL, 1.5, .3)


def afdak_168(g, c):
    """Het afdak boven de deur: twee dakschilden op gordingen en karbelen, windveren en een makelaar met een ijzeren spits."""
    f = lambda x, o=0.: 1060+abs(c-x)*.39+o; s = lambda x: 2*c-x; V = 58.; R = lambda a, b, o0, o1: [(a, f(a, o0)), (b, f(b, o0)), (b, f(b, o1)), (a, f(a, o1))]; x0 = 240.
    P = [(x0, .8, f(x0)), (x0, V+4, f(x0)), (c, V+4, f(c)), (c, .8, f(c))]; dakvlak_12(g, P, 2.6, HOUT, (13, 15, 'recht')); dakvlak_12(g, [(s(x), u, y) for x, u, y in P][::-1], 2.6, HOUT, (13, 15, 'recht')); stang_78(g, (c, 14.6, f(c, -1.4)), (c, V-8, f(c, -1.4)), 1.8, LOOD)

    def helft():
        for o0, o1, a, e in ((3, 5.4, V-5, V+4), (5.6, 19, V-7, V)): st(g, R(262, c, o0, o1), a, e)
        st(g, omtreklijn([(262.2, f(262, 3)), (262.2, f(262, 19)), [(258, 1124), (253, 1121)], [(249, 1124), (243, 1121)], (240, 1114), (246, 1111), (247, f(247, 3))]), V-7, V); st(g, omtreklijn([(238, 1112), [(229, 1100), (228, 1090), (222, 1084)], [(232, 1088), (238, 1096), (254, 1097)], [(262, 1099), (262, 1101)], (256, 1105)]), V-6, V+2)
        for u in (1, 26): st(g, R(250, c, 2.8, 11), u, u+7)
        st(g, (281, 1099.6, 297, 1112), 3, V-7); st(g, (281, 1099.6, 297, 1112), V-6.8, V-1); st(g, (283, 1112.3, 295, 1116), 0, 47)
        zijwand_78(g, 294.6, 46, 1, lambda: (st(g, Polygon(omtreklijn([(45.6, 1116.3), (0, 1116.3), [(4, 1121), (7, 1127)], (6, 1150), (4, 1157), (45.6, 1157)])).difference(unary_union([Point(26+a*5, 1137+b*5).buffer(4.2, 8) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))])), -11, 0), st(g, (3, 1157.3, 45.6, 1160), -12, 1), st(g, omtreklijn([(45.6, 1160.3), (6, 1160.3), (8, 1177), [(14, 1182), (20, 1181)], [(29, 1185), (34, 1190), (35, 1199)], (36, 1205), [(41, 1208), (44, 1214)], (45.6, 1214)]), -11, 0)))
    beide(g, c, helft); st(g, (c-7, 1072, c+7, 1086), .8, V-7)
    st(g, omtreklijn([(c-10, 1040), (c+10, 1040), (c+10, 1082), [(c+12, 1086), (c+7, 1091)], [(c+11, 1096), (c+8, 1101), (c+4, 1101)], (c, 1110), [(c-4, 1101), (c-8, 1101), (c-11, 1096)], [(c-7, 1091), (c-12, 1086)], (c-10, 1082)]), V-8, V+4); st(g, [(c, 1039), (c+6, 1045), (c, 1051), (c-6, 1045)], V+4, V+6); st(g, Point(c, 1090).buffer(3, 8), V+4, V+5.4); [bloemblad(g, c, 1104, 14, 6, t, 2, V+3.6, .6, HOUT) for t in (-38, 0, 38)]
    st(g, omtreklijn([(c-10, 1039.7), [(c-13, 1034), (c-8, 1031)], [(c-13, 1026), (c-8, 1021), (c-3, 1026)], (c, 1022), [(c+3, 1026), (c+8, 1021), (c+13, 1026)], [(c+8, 1031), (c+13, 1034)], (c+10, 1039.7)]), V-7, V+2); [g.krul(c+k*7, 1027, 4.6, V+2, 1.4, k, 90, HOUT, 1.4, .26) for k in (-1, 1)]; gedraaid(g, c, V-2, [(.3, 997), (1.4, 1006), (6, 1014), (5, 1018), (2.4, 1020), (2, 1028)], mat=STAAL)


# ---- figuur 4: de doorsnede over de hoofddeur ----
def fig_4(g):
    """De doorsnede over de hoofddeur, buiten rechts: afdak met karbeel, bovenlicht, kalf, deur en drempel."""
    D = 60.; sn = lambda v, mat=HOUT, kop=KOPS: (st(g, vlak_(v), -D, -1.4, mat), st(g, vlak_(v), -1.5, 0, kop)); zicht = lambda v, a=-34, b=-20, mat=HOUT: st(g, vlak_(v), a, b, mat)
    [sn(v) for v in ((943.4, 997, 951.6, 1037), (943.4, 1050, 951.6, 1110))]; st(g, (944, 1037, 951, 1050), -D, -5); sn((852, 1053, 943, 1058)); dakvlak_12(g, [(852, -D, 1052.6), (852, 0, 1052.6), (943, 0, 1052), (943, -D, 1052)], .8, LOOD); sn((888, 1058.4, 900, 1073)); sn((931, 1058.4, 943, 1073)); sn((797, 1060, 867.4, 1067)); [sn(v) for v in ((867.6, 1068, 876, 1089), (880.4, 1068, 888, 1089))]; st(g, (876.2, 1070, 880.2, 1089), -D, -3, BAK); sn((866, 1089.4, 888, 1111)); zicht((888.3, 1073.4, 943, 1086), -26, -8); zicht((888.3, 1086.4, 902, 1119), -40, -26); zicht((902.3, 1100, 943, 1117), -36, -20)
    zicht([(902.3, 1099.6), (902.3, 1090), (921, 1086.4), (943, 1086.4), (943, 1099.6)], -44, -40)
    q = Polygon(omtreklijn([(890.4, 1119.4), (936, 1119.4), [(932, 1124), (929, 1130)], (930, 1153), (932, 1157), (890.4, 1157)])); zicht(q.difference(unary_union([Point(910+a*5, 1138+b*5).buffer(4.2, 8) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]+[Point(910, 1138).buffer(2.4, 6)])), -34, -23); zicht((890.4, 1157.3, 933, 1160)); zicht(Polygon(omtreklijn([(890.4, 1160.3), (930, 1160.3), (928, 1177), [(922, 1182), (916, 1181)], [(907, 1185), (902, 1190), (901, 1199)], (900, 1205), [(895, 1208), (892, 1214)], (890.4, 1214)])), -34, -23)
    # bovenlicht, kalf, deur en stijl in zicht, de drempel en de vloeren
    st(g, (875.4, 1115, 877, 1160), -D, 0, GLAS); [sn(v) for v in ((873, 1111.3, 880, 1116), (873, 1159, 880, 1164.6))]; sn(omtreklijn([(867, 1165), (885, 1165), [(889, 1168), (896, 1171)], (896, 1175), [(890, 1177), (886, 1180)], (884, 1185.6), (874, 1185.6), (867, 1180)])); sn((873.4, 1186, 879.6, 1395)); zicht((868, 1111.3, 890, 1164.6), -D, -30); zicht((868, 1186, 890, 1395), -D, -24); st(g, omtreklijn([(880, 1186), (887, 1186), (887, 1334), (883.6, 1339), (880, 1339)]), -24, -18)
    st(g, [(860, 1395.4), (883, 1395.4), (883, 1413.6), (915, 1413.6), (915, 1444), (900, 1441), (884, 1445), (872, 1440), (860, 1446)], -D, 0, GRAN); st(g, (915.4, 1432, 1008, 1441), -D, 0, GRAN); sn((780, 1395.4, 859.6, 1402)); st(g, (883.4, 1390, 890, 1413.2), -D, -24)


@blad(B_168, 'Tolhuis', (-30, 12), 1579)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4): f(g)
