"""Gugel, plaat IV.35: buvette. Een uitneembaar vakwerkgebouwtje met velden van gebakken aarde: de voorgevel, de zijgevel en de platte grond."""
from i_161_tuinhuis import *
from i_158_woon_en_tuinhuis import delen_h
from i_170_vakwerkhuizen import deur_h, dwarskap, pionnen, staaf_h
from plan import plan, recht

B_173 = '207L'
C, NOK, K, DIEP = 337., 364., 1.735, 428.                               # as, nok, helling en diepte
X0, X1, OVER = 155., 520., 32.                                          # zijwanden en overstek van de topgevels
f = lambda x, p=0.: NOK+abs(x-C)*K+p*math.hypot(1, K)
hoofd = lambda y: C-X1+(y-NOK)/K                                        # uitsprong van het dak voor de zijwand


# ---- Hulpfuncties ----
def ruitmetsel(h, v, uit=0., soort='r', laag=3.4, strek=8.4, licht=GEEL, donker=BAK):
    """Liggend metselwerk in twee kleuren: 'r' een getrapte ruit om het midden, 'k' dezelfde ruit met donkere hoeken, 'z' een zigzag over de hele breedte."""
    x0, y0, x1, y1 = v; n = round((y1-y0)/laag); laag = (y1-y0)/n; cx, m = (x0+x1)/2, (n-1)/2
    def kleur(i, x):
        d = abs(x+strek/2-cx)/strek*2
        if soort in 'rk': r = d+abs(i-m); return donker if r < 2.2 or n*.42 < r < n*.42+3 or soort == 'k' and r > n*.95 else licht
        return donker if round(2*(x-x0)/strek+(i % 6 if i % 6 < 3 else 6-i % 6)*2) % 4 < 2 else licht
    stenen_h(h, box(*v), laag, strek, uit, 2, BAK, voeg=.5, y0=y0, wissel=kleur); bk(h, v, uit-1.6, uit-4, MORTEL)


def tandrand(h, v, br, uit, steek=7.):
    """Een rand van tegels om een veld, met een rij driehoeken in de lichte kleur."""
    x0, y0, x1, y1 = v; bk(h, box(*v), uit-.8, uit-2.6, BAK, [box(x0+br, y0+br, x1-br, y1-br)])
    for a, b, l, p, q in ((x0, y0+br/2, x1-x0, 1, 0), (x0, y1-br/2, x1-x0, 1, 0), (x0+br/2, y0+br, y1-y0-2*br, 0, 1), (x1-br/2, y0+br, y1-y0-2*br, 0, 1)):
        n = max(1, round(l/steek)); w = l/n; r = br*.32
        for i in range(n): c = (i+.5)*w; bk(h, Polygon([(a+p*(c-w*.36)-q*r, b+q*(c-w*.36)+p*r), (a+p*(c+w*.36)-q*r, b+q*(c+w*.36)+p*r), (a+p*c+q*r, b+q*c-p*r)]), uit-.3, uit-.9, GEEL)


def terracotta(h, v, uit=0., br=11.):
    """Een veld van gebakken aarde in de trant van een sgraffito: een tegelrand en een staand ornament van ranken om een vaas."""
    x0, y0, x1, y1 = v; tandrand(h, v, br, uit); a, b, c, d = x0+br, y0+br, x1-br, y1-br; bk(h, (a-.2, b-.2, c+.2, d+.2), uit-1.6, uit-2.8, GEEL); bk(h, box(a, b, c, d), uit-.8, uit-1.7, BAK, [box(a+1.6, b+1.6, c-1.6, d-1.6)])
    m, w, l = (a+c)/2, c-a, d-b; O = []
    if l > w*.8:
        y = lambda t: b+l*t; O = [box(m-.7, y(.14), m+.7, y(.5)), Polygon([(m-w*.09, y(.5)), (m+w*.09, y(.5)), (m+w*.13, y(.62)), (m+w*.05, y(.74)), (m+w*.03, y(.8)), (m+w*.1, y(.87)), (m-w*.1, y(.87)), (m-w*.03, y(.8)), (m-w*.05, y(.74)), (m-w*.13, y(.62))]), Polygon([(m, y(.07)), (m+w*.07, y(.14)), (m, y(.22)), (m-w*.07, y(.14))])]
        O += [band_h([(m, y(t)), (m+s*w*.16, y(t-.04)), (m+s*w*.3, y(t+.02))], 1.2) for t in (.3, .46) for s in (-1, 1)]; R = [(s*w*.27, t, r) for s in (-1, 1) for t, r in ((.2, .11), (.38, .13), (.6, .12), (.8, .1))]
    else: O = [Polygon([(m, b+2.4), (m+5, (b+d)/2), (m, d-2.4), (m-5, (b+d)/2)])]; R = [(s*w*q, .5, min(.12, l*.3/w)) for s in (-1, 1) for q in (.17, .36)]
    for o in O: bk(h, o, uit-.9, uit-1.7, BAK, klein=.1)
    for dx, t, r in R: h.krul(m+dx, b+l*t, w*r, uit-1.7, .8, 1 if dx > 0 else -1, 90, BAK)


def paneelwand(h, X, Y, soort, uit=0., b=9., br=8., dik=7.):
    """Een vakwerkwand waarvan elk vak (kolom, rij) een eigen vulling heeft: t gebakken aarde, r, k en z metselwerk in twee kleuren, g glas in lood, w een venster tussen tegelranden, d een deur, o open."""
    vak = lambda i, j: (X[i]+b/2, Y[j]+br/2, X[i+1]-b/2, Y[j+1]-br/2); laatste = Y[-1]
    vakwand(h, X, Y, uit, dik, b, br, vul=None, gaten=[(*vak(i, j)[:3], laatste if s in 'od' else vak(i, j)[3]) for (i, j), s in soort.items() if s in 'gwod'])
    for (i, j), s in soort.items():
        v = vak(i, j); x0, y0, x1, y1 = v; u = uit-1.2
        if s == 't': terracotta(h, v, u, min(11, (y1-y0)*.24))
        elif s in 'rkz': ruitmetsel(h, v, u, s)
        elif s == 'g': venster_h(h, v, 1, 1, u, 5, 3, 1.4, lood=6.4)
        elif s == 'w': m = 13; [tandrand(h, (a, y0, a+m, y1), 3.4, u, 7) or bk(h, (a+3, y0+3, a+m-3, y1-3), u-1.4, u-2.4, GEEL) for a in (x0, x1-m)]; venster_h(h, (x0+m, y0, x1-m, y1), 1, [y0+(y1-y0)*.34], u+.6, 5.4, 4, 2)
        elif s == 'd': deur_h(h, (x0, y0, x1, laatste), 1, u, 5, 4, .5)


def pannenvlak(g, P, buiten, b=19., h=9.6):
    """Een dakvlak met platte pannen in twee kleuren: een net van ruiten met een stip in het midden, op een effen grond."""
    def doe(q, z):
        v = Polygon([z(p) for p in P]).buffer(0); q.vlak(v, 0, 2.6, PAN); x0, y0, x1, y1 = v.bounds; r = 0; y = y1
        while y > y0-h:
            for i in range(int((x1-x0)/b)+3):
                x = x0+(i-.5-(r % 2)/2)*b; c = 2*i-(r % 2); d = min((c+r) % 14, (c-r) % 14); mat = LEI if d < 2 or ((c+r) % 14 in (7, 8) and (c-r) % 14 in (7, 8)) else PAN
                for d in delen(box(x+.16, y-h+.1, x+b-.16, y).intersection(v)):
                    if d.area > .5: q.zet(mat, 0, round(-1.5-(q.H-y)/h, 2), .2, [round(w, 2) for e in list(d.exterior.coords)[:-1] for w in (e[0], q.H-e[1])], round(1/h, 5), 0, 1)
            y -= h; r += 1
    opvlak(g, P, doe, buiten)


def bladster(h, x, y, r, uit=0., n=8, dik=1.4, mat=STAAL):
    """Een toefje van gesmeed blad."""
    P = [(x+q*math.cos(t), y+q*math.sin(t)) for i in range(2*n) for t, q in ((math.pi*i/n+.2, r*(1 if i % 4 == 0 else .78) if i % 2 == 0 else r*.36),)]; bk(h, Polygon(P), uit+dik/2, uit-dik/2, mat); h.knop(x, y, r*.22, 'o1+1 r.4', uit, mat)


# ---- Onderdelen van het gebouwtje ----
def voetlijst(g, A, B):
    wandvlak(g, A, B, lambda h, l: (bk(h, (-3, 920, l+3, 928), 4, -7), stenen_h(h, box(-1, 928, l+1, 938), 10, 4.2, 1, 2, BAK, voeg=.6, y0=928), bk(h, (-.6, 928, l+.6, 938), -.6, -9, MORTEL)))
    wandvlak(g, A, B, lambda h, l: (stenen_h(h, box(-2.4, 938, l+2.4, 957.4), 4.85, 13, 2.4, 2, BAK, voeg=.6, y0=938), bk(h, (-1.6, 938, l+1.6, 957.4), .8, -9, MORTEL)))


def topgevel(g, uithang=1):
    """De topgevel met zijn open spant in het overstek; de wand erachter ligt gelijk met de begane grond."""
    wand = Polygon([(X0, 690), (X0, f(X0, 4)), (C, f(C, 4)), (X1, f(X1, 4)), (X1, 690)]); G = [(a, 609, e, 685.6) for a, e in ((252.4, 303), (312, 360), (369, 422.4))]
    R = [(277, 480, 331.6, 549), (342.4, 480, 397, 549)]; Z = [(210, 616, 242.4, 685.6), (431.8, 616, 464, 685.6)]
    vakwand(g, [162, 205, 247.6, 307.6, 364.6, 427, 469, 512.6], [555, 604.6, 690], 0, 7, 9, 8, vul=BAK, gaten=[*G, *R, *Z, (252.4, 560, 422.4, 600.4)], wand=wand, laag=5, strek=12); [venster_h(g, v, 1, 1, -1, 5, 3, 1.4, lood=6.4) for v in G]; [venster_h(g, v, 4, [v[1]+(v[3]-v[1])*i/5 for i in range(1, 5)], -1, 5, 3, 1.8) for v in R+Z]
    [terracotta(g, (a, 560, e, 600.4), -1.2, 7) for a, e in ((252.4, 307.2), (307.8, 364.2), (364.8, 422.4))]
    # het open spant
    spiegel = lambda P: [(2*C-x, y) for x, y in P]; boog = [(267, 552), (265, 532), (267, 512), (274, 492), (288, 472), (308, 456), (C, 446)]; schoor = [(204, 690), (203, 660), (207, 632), (216, 604), (228, 580), (242, 560)]
    onder = Polygon([(152, 690), (C, f(C, 12)), (2*C-152, 690)]).buffer(0); W = unary_union([Polygon([*boog, *spiegel(boog)[::-1]]), Polygon([(204, 691), *schoor[1:], *spiegel(schoor[1:])[::-1], (2*C-204, 691)])])
    houtnet(g, [box(C-5, 366, C+5, 574), box(230, 550, 444, 560), band_h(boog, 8), band_h(spiegel(boog), 8), band_h(schoor, 8), band_h(spiegel(schoor), 8), box(243, 560, 252, 576), box(2*C-252, 560, 2*C-243, 576)], 27, 19, binnen=onder.union(box(230, 560, 444, 577)))
    for x, y in ((C, 574), (247.5, 576), (2*C-247.5, 576)): hals(g, x, 23, [(.1, y+14), (2.4, y+11), (4, y+6), (2.6, y+3), (5, y+1), (5, y)], HOUT)
    zwik = onder.difference(W.buffer(3)); kern = zwik.buffer(-5); gat = [Point(130+i*9+(j % 2)*4.5, 370+j*7.8) for i in range(48) for j in range(42)]; bk(g, zwik, 23, 21, HOUT, [p.buffer(2.5, quad_segs=2) for p in gat if kern.contains(p)])
    for s in (-1, 1):
        a, e = sorted((C+s*(C-206), C+s*(C-150))); bk(g, (a, 688, e, 700), 28, 18); bk(g, (a+2, 700, e-2, 705), 27, 18); x = C+s*(C-160); lig(g, x-6, x+6, 28, -4, 690, 703); lig(g, C+s*(C-247.5)-4.6, C+s*(C-247.5)+4.6, 19, -4, 551, 560)
        dwars_h(g, x, lambda h: bk(h, band_h([(1, 748), (4, 726), (12, 711), (22, 703)], 6), 3, -3))
    L_ = [(C-222, f(C-222, .6)), (C, f(C, .6)), (C+222, f(C-222, .6))]; veer_h(g, L_, 13, OVER, 27.4); veer_h(g, L_, 4, OVER+1.6, OVER-.2, zak=.2); veer_h(g, L_, 1.8, OVER+1, OVER-.2, zak=8)
    for s in (-1, 1): bk(g, [(C+s*222, f(C+222)+1), (C+s*207, f(C+207, 12)), (C+s*203, f(C+207, 12)+6), (C+s*212, f(C+222)+3)], OVER, 27.4)
    bk(g, (C-7.6, 351, C+7.6, 381), OVER+2, 16, LOOD); bk(g, (C-9, 348, C+9, 352), OVER+3.4, 14.6, LOOD); pionnen(g, B_173, 'bekroning', (317, 198, 359, 350), 337.6, [(C, 25, 0)], 2., 4, 1.4)
    if uithang: dwars_h(g, C, uithangbord)


def uithangbord(h):
    """Het uithangbord aan gesmede stangen, in het vlak haaks op de topgevel."""
    u = lambda x: 917-x; stang = lambda p, q, r: bk(h, band_h([p, q], r), .9, -.9, STAAL); stang((28, 554), (u(752), 554), 2.6); stang((30, 432), (u(788), 551), 2.6); bk(h, Polygon([(u(752), 550), (u(740), 554), (u(752), 558)]), .8, -.8, STAAL)
    for x, y, r in ((855, 466, 11), (820, 510, 11), (770, 554, 9), (782, 553, 8), (758, 554, 6), (797, 556, 6), (853, 553, 6), (882, 556, 8)): bladster(h, u(x), y, r)
    stang((30, 432), (u(876), 406), 1.8); bladster(h, u(868), 403, 11); a, e = u(863), u(792); bk(h, (a, 558, e, 616), 1, -1, STAAL); bk(h, box(a, 558, e, 616), 1.6, -1.6, STAAL, [box(a+3, 561, e-3, 613)]); bk(h, (a+12, 570, e-10, 603), 1.6, -1.6, WIT); bk(h, box(a+10, 568, e-8, 605), 2.4, -2.4, LOOD, [box(a+12, 570, e-10, 603)])
    for s in (1, -1):
        for i in range(8): bk(h, Point(a+5+i*(e-a-10)/7, 564 if s > 0 else 610).buffer(2.2, quad_segs=3), 2.6, -2.6, STAAL)
        for i in range(5): bk(h, Point(a+6 if s > 0 else e-4.6, 572+i*7.4).buffer(2.2, quad_segs=3), 2.6, -2.6, STAAL)
    for x, s in ((a, -1), (e, 1)): stang((x, 615), (x+s*13, 629), 2.2); bladster(h, x+s*8, 622, 7)


def kapel(h, c):
    """De dakkapel boven de zijwand, met een eigen topgevel in het overstek."""
    k = 1.69; g_ = lambda x, p=0.: 463+abs(x-c)*k+p*1.964; bk(h, (c-38, 547, c+38, 698), 0, -6, HOUT, [box(c-30, 564, c+30, 622), box(c-30, 628, c+30, 690)]); [venster_h(h, v, 1, 1, -1, 4, 2.4, 1.2, lood=6.4) for v in ((c-30, 564, c+30, 622), (c-30, 628, c+30, 690))]
    bk(h, (c-41, 690, c+41, 698.4), 4, -5); bk(h, Polygon([(c-46, 548), (c, g_(c, 4)), (c+46, 548)]), -1, -5); delen_h(h, Polygon([(c-46, 548), (c, g_(c, 4)), (c+46, 548)]), 9, .6, 1.8)
    for s in (-1, 1):
        def wang(q): v = Polygon([(-5, 556), (hoofd(556)-1, 556), (-5, NOK+(X1-C-4)*K)]); bk(q, v, 1.6, -1.6, MORTEL); w = v.buffer(-3, join_style=2); [bk(q, d, 2.4, -2.4, BAK) for i in range(37) for j in range(20) for d in delen(box(-6-12*(j+1)-(6 if i % 2 else 0)+.3, 556+5*i+.3, -6-12*j-(6 if i % 2 else 0)-.3, 561+5*i-.3).intersection(w)) if d.area > 2]; [bk(q, d, 3, -3) for d in delen(unary_union([box(-12, 556, -5, 698), box(-80, 556, -5, 564), box(-80, 620, -5, 627)]).intersection(v))]
        dwars_h(h, c+s*35, wang)
        dwars_h(h, c+s*34, lambda q: bk(q, band_h([(1, 600), (3, 580), (10, 562), (20, 551)], 5), 2.6, -2.6)); lig(h, c+s*34-3, c+s*34+3, 24, -2, 543, 550)
    dwarskap(h, c, 463, k, 65, 25, hoofd, 14, 8, PAN, 'recht', 2.2, 1.8); V = Polygon([(c-46, 549), (c, g_(c, 7)), (c+46, 549)])
    houtnet(h, [box(c-4, 463, c+4, 549), box(c-50, 541, c+50, 548.6), band_h([(c-9, 543), (c-13, 522), (c-4, 497)], 5), band_h([(c+9, 543), (c+13, 522), (c+4, 497)], 5), band_h([(c-30, 543), (c-24, 520)], 4), band_h([(c+30, 543), (c+24, 520)], 4)], 21, 15, binnen=V)
    L_ = [(c-65, g_(c-65, .6)), (c, g_(c, .6)), (c+65, g_(c+65, .6))]; veer_h(h, L_, 9, 25, 21); veer_h(h, L_, 3, 26.4, 24.8, zak=.2); bk(h, (c-5, 452, c+5, 472), 27, 17, LOOD); pionnen(h, B_173, 'kruis', (524, 344, 558, 452), 541, [(c, 22, 0)], 2.4, 4, 1.6)


def nokkam(h, u0, u1):
    """De smeedijzeren kam op de nok: lelies met krullen tussen twee regels."""
    n = round((u1-u0)/22); w = (u1-u0)/n; bk(h, (u0, 360, u1, 362), .8, -.8, STAAL); bk(h, (u0, 349, u1, 350.2), .7, -.7, STAAL)
    for i in range(n):
        x = u0+(i+.5)*w; bk(h, unary_union([box(x-.7, 340, x+.7, 361), Polygon([(x, 331), (x+2.6, 338), (x, 343), (x-2.6, 338)]), band_h([(x-6, 339), (x-3, 344), (x, 345), (x+3, 344), (x+6, 339)], 1.2)]), .7, -.7, STAAL)
        for s in (-1, 1): h.krul(x+s*w*.25, 355.4, 4.2, -.6, 1.2, s, 90, STAAL)
        if i: bk(h, unary_union([box(x-w/2-.6, 344, x-w/2+.6, 361), Point(x-w/2, 343).buffer(2, quad_segs=3), band_h([(x-w/2-4, 342), (x-w/2, 347), (x-w/2+4, 342)], 1.1)]), .7, -.7, STAAL)


def zijwand(h, soort, c):
    paneelwand(h, [6.5, 78.6, 176.4, 247.6, 345.4, 421.5], [751, 872.5, 924], soort); bk(h, (0, 738, DIEP, 748), 2, -8); kapel(h, c)


def portaal(g, open_):
    """De ingang op de hoek: een getoogde opening in de voorgevel en binnen twee schuine wanden met de deur ertussen."""
    q = box(431, 737, 509.4, 762).difference(unary_union([box(440, 757, 505, 799), *[Point(x, 757).buffer(9) for x in (449, 496)], box(449, 748, 496, 799)])); bk(g, q, 0, -7)
    bk(g, (431, 709, 514, 716), 0, -7); [venster_h(g, v, 1, 1, -1, 5, 2.6, 1, lood=6) for v in ((431.6, 715.6, 468.4, 737), (471.6, 715.6, 509, 737))]; bk(g, (468, 713, 472, 738), 0, -7)
    lig(g, 431, 514, -1, -90, 920, 928, N); lig(g, 404, 514, -7, -118, 746, 750); P = [(431, -8), (403, -57), (468, -119), (513, -88)]
    for i, (a, e) in enumerate(zip(P, P[1:])):
        def schuin(h, l): v = box(0, 750, l, 921); d = box(l/2-29, 766, l/2+29, 921) if i == 1 else Polygon(); delen_h(h, v.difference(d), 8, 0, 3); bk(h, v.difference(d), -2, -5); i == 1 and deur_h(h, d.bounds, 1, 0, 5, 4, .5)
        wandvlak(g, a, e, schuin)
    paal(g, (513.6, 711), (513.6, 802), 13, 0, -13, 1.6); staaf_h(g, 513.6, -6.6, 800, 922, 3.8, kop_=6)
    if open_: dwars_h(g, 513.6, lambda h: bk(h, box(-79, 737, -12, 762).difference(unary_union([box(-70, 757, -21, 799), *[Point(x, 757).buffer(9) for x in (-61, -30)], box(-61, 748, -30, 799)])), 6, -1))


def buvette(g, open_=1):
    """Het hele gebouwtje; met `open_` heeft de rechter zijwand de deur en de portaalopening van de platte grond, anders de velden van de zijgevel."""
    paneelwand(g, [161.6, 255.6, 338, 427], [713, 752.5, 872.5, 924], {**{(i, j): 't' for i in (0, 2) for j in (0, 1)}, (1, 0): 'g', (1, 1): 'g', **{(i, 2): 'r' for i in range(3)}}); bk(g, (X0-1, 690, X1+1, 710), 3, -8); portaal(g, open_); topgevel(g)
    vast = {(0, 0): 't', (1, 0): 'w', (2, 0): 't', (3, 0): 'w', (4, 0): 't', (0, 1): 'k', (1, 1): 'z', (2, 1): 'k', (3, 1): 'z', (4, 1): 'r'}; plan_ = {(0, 0): 'o', **{(i, 0): 't' for i in (1, 2, 3)}, (1, 1): 'z', (2, 1): 'k', (3, 1): 'z', (4, 0): 'd'}
    wandvlak(g, (X1, 0), (X1, -DIEP), lambda h, l: zijwand(h, plan_ if open_ else vast, 211)); wandvlak(g, (X0, -DIEP), (X0, 0), lambda h, l: keer_x(h, l, vast))
    # achtergevel
    wandvlak(g, (X1, -DIEP), (X0, -DIEP), lambda h, l: (paneelwand(h, [6.5, 92, 182.5, 273, 358.5], [713, 752.5, 872.5, 924], {**{(i, j): 't' for i in range(4) for j in (0, 1)}, (0, 1): 'w', **{(i, 2): 'z' if i % 2 else 'r' for i in range(4)}}), bk(h, (-1, 690, l+1, 710), 3, -8))); keer_h(g, 180, (C, 0), (C, -DIEP), lambda h: topgevel(h, 0))
    # dak, nok en voet
    v, a = OVER-2, -DIEP-OVER+2
    for s in (-1, 1): pannenvlak(g, [(C, v, NOK), (C, a, NOK), (C+s*222, a, f(C+222)), (C+s*222, v, f(C+222))], (s, 0)); lig(g, *sorted((C+s*221, C+s*214)), v-1, a+1, f(C+222)-6, f(C+222)+1.4)
    bk(g, [(C-8, NOK+13), (C-3, NOK-2.4), (C+3, NOK-2.4), (C+8, NOK+13), (C, NOK)], v-10, a+10, LOOD); dwars_h(g, C, lambda h: nokkam(h, a+16, v-16))
    for A, B in (((X1, 0), (X1, -DIEP)), ((X1, -DIEP), (X0, -DIEP)), ((X0, -DIEP), (X0, 0)), ((X0, 0), (X1, 0))): voetlijst(g, A, B)
    lig(g, X0+3, X1-3, -4, -DIEP+4, 950, 956, MORTEL)
    for i, (x, e, u) in enumerate(((403, 541, 23), (375, 564, 47))): y = 928.4+i*14.4; lig(g, x, e if open_ else X1+2.6, u, -1, y, 942.4+i*14.4, N); open_ and lig(g, X1+.4, e, -1, -90-i*14, y, 942.4+i*14.4, N)
    if open_: [lig(g, X1+.4, X1+22*(i+1), -343+i*8, -418-i*4, 928.4+i*14.4, 942.4+i*14.4, N) for i in (0, 1)]


def keer_x(h, l, soort):
    """De linkerwand: dezelfde indeling als rechts, met de voorkant aan de rechterhand."""
    X = [6.5, 78.6, 176.4, 247.6, 345.4, 421.5]; paneelwand(h, [l-x for x in X[::-1]], [751, 872.5, 924], {(4-i, j): s for (i, j), s in soort.items()}); bk(h, (0, 738, l, 748), 2, -8); kapel(h, l-211)


def fig_1(g): buvette(g)


def fig_2(g): keer_h(g, -90, (X1, 0), (917, 0), lambda h: buvette(h, 0))


def fig_3(g):
    plan(g, '3', (634, 711, 812, 920), dun=4.6, h=24, ramen=[(682, 888, 711, 899), (761, 712, 781, 723)], deuren=[(757, 888, 779, 899), (781, 862, 791, 889), (781, 741, 791, 762), band_h([(745.4, 868.1), (761.6, 853.5)], 3.6)], bij=[band_h([(740, 873), (756, 888.6)], 3), band_h([(767, 847), (783, 861)], 3), band_h([(739, 873.9), (745.5, 868.02)], 3.6), band_h([(761.5, 853.58), (768, 847.7)], 3.6), (748.6, 719, 751.6, 778), (751, 776, 782, 779), (781.4, 713, 790.4, 740.6), (779.4, 888.6, 790.4, 899)],
         wis=[(645.6, 720.6, 748, 742), (644, 764, 748, 803), (752.6, 720.6, 781, 775.6), (644, 780.4, 781, 846), (644, 846, 737, 888), (738.4, 877, 753, 888), (742, 864, 780.6, 887), (740, 899, 812, 925), (791, 736, 812, 925)], lijn=0, overal=1, stoep=[recht(790.6, 740, 806, 765, 2, '<')],
         extra=[(band_h([(754.8, 862), (762, 873.4)], 1.8), 3.3, 21, HOUT), ((645, 731, 748.6, 737), 3, 20, HOUT), ((645, 769, 728, 785), 3, 13, HOUT), ((644.4, 768, 729, 786), 13, 14.4, KOPS), ((767, 787, 781.6, 845), 3, 8, HOUT), ((666, 874, 738, 888.6), 3, 8, HOUT), ((645, 870, 664.6, 888.6), 3, 15, HOUT), ((761, 723, 781.6, 735), 3, 11, HOUT), *[(Polygon([(741.6, 898.4), (789.6, 898.4), (789.6, 860), (798+i*9, 860), (798+i*9, 907+i*9), (741.6, 907+i*9)]), 0, 2-i, N) for i in (0, 1)]])


@blad(B_173, 'Buvette', (-26, 12), 1099)
def _(b, H):
    g = Gevel(b, H, B_173)
    for doe in (fig_1, fig_2, fig_3): doe(g)
