"""Gugel, plaat IV.10: acroteriën en vullingen van dun zaagwerk, opgelegd op een sterkere plank die de achtergrond vormt."""
from i_147_acroterien import *
from i_145_gevellijsten import _vlakken

from shapely.geometry.polygon import orient

B_148 = '182L'


def diep_(naam, vak, half=0, spil=None, om=None, schuin=None, erbij=(), eraf=(), glad_=.4, open_=.95, tip_=.62, grens=.47, veld=160., klein=4., nerf=(0, 1), kijk=None):
    """De kruiselings gearceerde velden: daar ligt de achtergrondplank bloot. Een veld is inkt met de kleine witte ruitjes ertussen; losse arceerlijnen vallen weg. Bij een bleke arcering ligt `grens` lager. `nerf` = de richting van de enkele arcering (0,1 1,0 of 1,1): wat dwars daarop smaller is dan anderhalve millimeter, hoort bij het hout.
    `half` met `spil` = de helft die gespiegeld ook de andere helft wordt (zie `acro_`), `om` = (x, y, n): het gemiddelde van n slagen om een middelpunt en hun spiegelbeeld, `schuin` = (x, y, dx, dy): spiegelen in de lijn door (x, y), waarbij de kant links van de richting (dx, dy) geldt. `erbij` en `eraf` = vlakken die zeker diep of zeker niet diep zijn."""
    from smeed import bestand, foto, MAP, F
    alle = bestand(B_148); sleutel = json.dumps(['diep', list(vak), half, spil, om, schuin, erbij, eraf, glad_, open_, tip_, grens, veld, klein, nerf])
    if alle.get(naam, {}).get('eis') != sleutel or kijk is not None:
        from scipy import ndimage as nd
        from PIL import Image, ImageDraw
        R = 4; a = foto(B_148, vak, R); h, w = (int(round((vak[i+2]-vak[i]+2*R)*F)) for i in (1, 0)); Y, X = np.meshgrid((np.arange(h)+.5)*2/F-.5, (np.arange(w)+.5)*2/F-.5, indexing='ij'); a = nd.gaussian_filter(nd.map_coordinates(a, [Y, X], order=3, mode='nearest'), .15*F); px = lambda x, y: ((x-vak[0]+R)*F-.5, (y-vak[1]+R)*F-.5)

        def teken(L):
            im = Image.new('L', (w, h)); t = ImageDraw.Draw(im)
            for p in L: t.polygon([px(*c) for c in p], 255)
            return np.asarray(im) > 0
        rond = lambda b, r: nd.distance_transform_edt(~(nd.distance_transform_edt(b)/F >= r))/F <= r; ink = a > grens; l, n = nd.label(~ink); m = nd.sum(~ink, l, np.arange(n+1))/F**2
        vol = ink | (m < veld)[l] & (l > 0)
        vol = nd.binary_opening(~rond(~vol, .35), {(0, 1): np.ones((1, 7)), (1, 0): np.ones((7, 1)), (1, 1): np.eye(5)[::-1]}[tuple(nerf)]); vol = (vol | teken(erbij)) & ~teken(eraf); fijn = rond(vol, tip_); l, n = nd.label(fijn); g = np.isin(l, np.setdiff1d(np.unique(l[rond(vol, open_)]), 0))*1.
        g = nd.gaussian_filter(g, glad_*F); x0, y0 = vak[0]-R, vak[1]-R
        if kijk is not None: kijk.update(vol=vol, g=g)
        if half:
            c, ym, s = spil; W = np.arange(0, g.shape[1]//2+40)+.5; W = np.concatenate([-W[::-1], W])/F; U = half*np.abs(W); yy = y0+(np.arange(h)+.5)/F; YY, UU = np.meshgrid(yy, U, indexing='ij'); xs, ys = c+UU+(YY-ym)*s, YY-UU*s; g = nd.map_coordinates(g, [(ys-y0)*F-.5, (xs-x0)*F-.5], order=1); x0 = c-len(W)/2/F
        if schuin:
            cx, cy, dx, dy = schuin; e = math.hypot(dx, dy); nx, ny = dy/e, -dx/e; YY, XX = np.meshgrid(y0+(np.arange(h)+.5)/F, x0+(np.arange(w)+.5)/F, indexing='ij'); o = np.minimum((XX-cx)*nx+(YY-cy)*ny, 0)*2; g = nd.map_coordinates(g, [(YY-o*ny-y0)*F-.5, (XX-o*nx-x0)*F-.5], order=1)
        if om:
            cx, cy, n = om; YY, XX = np.meshgrid(y0+(np.arange(h)+.5)/F-cy, x0+(np.arange(w)+.5)/F-cx, indexing='ij'); q = 0
            for i in range(n):
                for e in (1, -1): c, s = math.cos(2*math.pi*i/n), math.sin(2*math.pi*i/n); q = q+nd.map_coordinates(g, [(cy+s*e*XX+c*YY-y0)*F-.5, (cx+c*e*XX-s*YY-x0)*F-.5], order=1)
            g = q/n/2
        v = _vlakken(g, x0, y0, klein, 0).simplify(.022); D = delen(v)
        if kijk is not None: return v
        alle = bestand(B_148); alle[naam] = {'eis': sleutel, 'v': [[[round(z, 2) for q in list(e.coords)[:-1] for z in q] for e in (p.exterior, *p.interiors)] for p in D]}; MAP.mkdir(exist_ok=True); (MAP/f'{B_148}.json').write_text(json.dumps(alle, separators=(',', ':'))+'\n', encoding='utf-8', newline='\n')
    P = lambda e: list(zip(e[::2], e[1::2])); return unary_union([Polygon(P(p[0]), [P(e) for e in p[1:]]) for p in alle[naam]['v']])


def strak_(v, s=1.05, hoek=62, stap=.25):
    """Vloeiende zaagsneden: langs elke omtrek wordt het bibberen uitgestreken, de hoeken scherper dan `hoek` graden blijven staan."""
    klok = lambda s: np.exp(-np.arange(-int(3*s/stap), int(3*s/stap)+1)**2*stap**2/2/s**2); vouw = lambda q, k: np.stack([np.convolve(q[:, c], k/k.sum(), 'valid') for c in (0, 1)], 1); k, k0 = klok(s), klok(.45); m, m0 = len(k)//2, len(k0)//2; w = 6

    def ring(e):
        l = LineString(e.coords); n = max(int(l.length/stap), 24); P = np.array([l.interpolate(i/n, True).coords[0] for i in range(n)]); Q = vouw(P[np.arange(-m0, n+m0) % n], k0); a, b = Q-np.roll(Q, w, 0), np.roll(Q, -w, 0)-Q; t = np.abs(np.degrees(np.arctan2(a[:, 0]*b[:, 1]-a[:, 1]*b[:, 0], (a*b).sum(1))))
        H = [i for i in range(n) if t[i] > hoek and t[i] >= max(t[(i+j) % n] for j in range(-w, w+1))]; H = [i for j, i in enumerate(H) if i-H[j-1] > 2 or not j]
        if not H: return [tuple(q) for q in vouw(P[np.arange(-m, n+m) % n], k)]
        uit = []
        for i, j in zip(H, H[1:]+[H[0]+n]):
            q = P[np.arange(i, j+1) % n]; r = min(m, len(q)-1); z = vouw(np.concatenate([np.repeat((2*q[0]-q[r])[None], m-r, 0), 2*q[0]-q[r:0:-1], q, 2*q[-1]-q[-2:-r-2:-1], np.repeat((2*q[-1]-q[-1-r])[None], m-r, 0)]), k); z[0], z[-1] = q[0], q[-1]; uit += [tuple(c) for c in z[:-1]]
        return uit
    return unary_union([Polygon(ring(d.exterior), [ring(e) for e in d.interiors]).buffer(0) for d in delen(v)]).simplify(.03)


def velden_(naam, vak, om_, gat=40., rand=1.6, open_rand=0, vloeiend=1.05, **a):
    """De verdiepte velden binnen de omtrek `om_`; wat alleen omtreklijn is valt weg, en in een veld blijft geen eiland kleiner dan `gat` over. Met `open_rand` loopt een veld dat tot de rand komt daar door."""
    v = diep_(naam, vak, **a); kern = unary_union([d for d in delen(v.intersection(om_.buffer(-rand))) if d.area > 10]); v = v.intersection(kern.buffer(rand+.3 if open_rand else .3)); v = unary_union([Polygon(d.exterior, [e for e in d.interiors if Polygon(e).area > gat]) for d in delen(v)]); v = strak_(v, vloeiend); return v if not open_rand else unary_union([v, om_.difference(om_.buffer(-rand)).intersection(kern.buffer(rand+.3)).intersection(v.buffer(1))])


def zuiver_(v, x=None):
    """Ronde velden zijn geboord: zuiver rond, en op de as x als ze daar bijna op liggen."""
    uit = []
    for d in delen(v):
        x0, y0, x1, y1 = d.bounds; c = d.centroid; rond = not d.interiors and 4*math.pi*d.area/d.length**2 > .9 and .87 < (x1-x0)/(y1-y0) < 1.15; uit.append(Point(x if x and abs(c.x-x) < 1 else c.x, c.y).buffer(math.sqrt(d.area/math.pi), 16) if rond else d)
    return unary_union(uit)


def nerfplank_(g, v, u1, u0, ri, mat):
    """Een plank met gaten, met de nerf langs `ri`, ook waar de plank in die richting de kortste is: daarvoor is de eigen tekening in de lengte uitgerekt en zet de matrix haar op maat terug. Alle naden lopen evenwijdig, zodat ze wegvallen."""
    v = g.vorm(v).buffer(0); (ax, ay), (bx, by) = ri; l = math.hypot(bx-ax, by-ay); c, s = (bx-ax)/l, (ay-by)/l; o = v.centroid; O = (o.x, g.H-o.y); T = lambda e: [((x-O[0])*c+(g.H-y-O[1])*s, -(x-O[0])*s+(g.H-y-O[1])*c) for x, y in e.coords]
    V = unary_union([Polygon(T(d.exterior), [T(e) for e in d.interiors]) for d in delen(v)]); x0, y0, x1, y1 = V.bounds; k = max(1, 1.03*(y1-y0)/(x1-x0)); V = affinity.scale(V, k, 1, origin=(0, 0)).simplify(.02); x0, x1 = x0*k, x1*k
    H = sorted((e.bounds[2]-.2*(e.bounds[2]-e.bounds[0]), e.bounds[0]+.2*(e.bounds[2]-e.bounds[0])) for d in delen(V) for e in d.interiors); S = []
    for b, a in H:
        if not S or a > S[-1]: S.append(round(b, 2))
    S = S or [round((x0+x1)/2, 2)]; r = lambda w: round(round(w, 6), 2); D = [d for a, b in zip([x0-1, *S], [*S, x1+1]) for d in delen(V.intersection(box(a, y0-1, b, y1+1))) if d.area > .01]
    g.b.d.append({'g': [[mat, 0, round(-u1, 2), round(-u0, 2), [r(w) for q in list(orient(d).exterior.coords)[:-1] for w in q]]+[round((i+1)*1e-7, 8)]*2 for i, d in enumerate(D)], 'n': 1, 'm': [round(q, 6) for q in (c/k, 0, -s, O[0], 0, 1, 0, 0, s/k, 0, c, O[1])]})


def opgelegd_(g, om_, velden, op=((0, 0), (0, 1)), onder=((0, 0), (1, 0)), G=None, t=4.2):
    """De sterke plank met de omtrek `om_` en daarop het dunne blad, waaruit de velden gezaagd zijn; `op` en `onder` = de richting van de nerf, G = ingestoken lijnen in het blad."""
    nerfplank_(g, om_.buffer(-.4), 0, -DIK_146, onder, HOUT); v = om_.difference(velden).buffer(-.32).buffer(.32); v = unary_union([d for d in delen(v) if d.area > 7])
    if G is None: nerfplank_(g, v, t, 0, op, AHORN)
    else: nerfplank_(g, v, t-1, 0, op, AHORN); nerfplank_(g, v.difference(G), t, t-1, op, AHORN)


def nok_acro(n, vak, tip, h=3., x0=0, laag=None, lijn=(), af=(), voet=(), **a):
    """Een acroterie schrijlings op de nok, tot `tip` uit de as: de omtrek en de velden, uit de linkerhelft overgetrokken. `af` = wat er van de omtrek links onder afgaat, `voet` = het profiel dat ervoor in de plaats komt."""
    q = Acro(f't{n}', None, vak, blad_=B_148, half=-1, dun=99, zeef=1.4, licht=.2, groei=.75, lijn=lijn); om_ = armen_(q, h, x0, laag or tip, tip, tip); om_ = strak_(om_.difference(q.om(Polygon(af))) if af else om_); om_ = om_.union(q.om(Polygon(voet))) if voet else om_; om_ = max(delen(om_), key=lambda d: d.area); return q, om_, zuiver_(velden_(f'd{n}', vak, om_, half=-1, spil=q.spil, grens=.45, **a), q.c)


A_148, B2_148, C_148, D_148, E_148, G_148, I_148 = [Vel146(*q) for q in ((3.593, 238, 236), (3.371, 604, 224), (3.727, 236, 564), (3.797, 642, 556), (4.2857, 188, 914), (3.4884, 628, 914), (3.0738, 340, 1226))]


# ---- 1 tot 4: acroteriën schrijlings op de nok ----
def fig_1(g):
    q, om_, v = nok_acro(1, (238, 236, 524, 570), 124.5, rand=2.6, open_rand=1, vloeiend=1.7, lijn=[[(380.5, 240.5), (381.6, 486.5)], [(254.7, 534.7), (255.5, 540), (257.3, 556)]], erbij=[A_148.p(q) for q in ('395,655 428,662 428,752 395,762 357,768 352,740', '232,750 262,763 300,771 340,771 380,764 420,750 400,740 300,750')], eraf=[A_148.p(q) for q in ('150,742 217,742 217,905 150,905', '222,751 262,765 300,773 340,773 380,766 422,752 430,786 222,790')]); opgelegd_(g, om_, v)


def fig_2(g):
    q, om_, v = nok_acro(2, (604, 224, 924, 580), 136.7, open_rand=1, af=[(600, 529.6), (657.6, 529.6), (657.6, 544.8), (600, 576.5)], voet=[(659, 528.6), (643.4, 537), (644.2, 541), (643.2, 545), (640, 547.6), (636.8, 549.6), (635.8, 553), (635.6, 557.6), (659, 544.7)], lijn=[[(771.7, 230.7), (772.1, 485)], [(642.8, 538.5), (637, 551), (635.6, 562.2)]], erbij=[B2_148.p(t) for t in ('382,503 415,438 452,485 420,498', '483,702 537,706 531,747 483,752', '274,788 292,792 288,816 278,812')]); opgelegd_(g, om_, v)


def fig_3(g):
    q, om_, v = nok_acro(3, (236, 564, 534, 886), 146, rand=3.2, vloeiend=1.3, af=[(230, 873), (251.2, 873), (251.2, 890), (230, 890)], eraf=[C_148.p(t) for t in ('366,441 396,441 396,462 366,468', '40,1060 127,1060 127,1135 40,1175', '440,40 480,30 480,78 440,78', '383,212 397,212 397,232 383,232', '234,555 262,549 290,549 290,556 262,556 236,562', '240,640 275,640 275,680 240,680', '95,895 155,895 155,950 95,950', '271,750 282,750 281,830 281,910 271,910 272,830')]); opgelegd_(g, om_, v)


def fig_4(g):
    q, om_, v = nok_acro(4, (642, 556, 920, 872), 129.7, rand=3.2, h=40, x0=112, laag=117, lijn=[[(774.4, 560.2), (775.8, 801)], [(647.3, 835.1), (650, 846), (658.9, 866.7)]], erbij=[D_148.p(t) for t in ('310,590 325,537 422,602 424,662 408,670', '430,278 452,283 452,324 428,316', '285,852 350,803 392,783 396,830 376,852', '436,738 468,709 485,714 485,788 478,780 468,756 448,746', '262,690 285,700 294,715 292,738 282,742 268,712')], eraf=[D_148.p(t) for t in ('280,143 296,143 296,188 280,188', '304,306 322,308 322,334 304,334')]); opgelegd_(g, om_, v)


# ---- 5 tot 9: vullingen voor driehoekige en ronde vakken ----
def fig_5(g):
    om_ = Polygon([(193.9, 919.5), (535.2, 919.5), (193.9, 1106)]); v = velden_('d5', (188, 914, 538, 1110), om_, rand=3., vloeiend=1.35, veld=5, grens=.52, nerf=(1, 0), erbij=[E_148.p(t) for t in ('600,175 680,180 702,212 620,215', '600,262 632,262 632,296 612,290', '785,78 868,78 845,90 840,110 790,100')], eraf=[E_148.p(t) for t in ('738,202 780,202 780,220 738,220', '380,580 412,580 412,600 380,600', '1320,78 1360,78 1360,98 1320,98')]); boor = Point(E_148.p('171.5,164')[0]).buffer(14.3, 24)
    opgelegd_(g, om_, v.difference(boor.buffer(1)).union(boor), op=((0, 0), (1, 0)), onder=((0, 0), (0, 1)))


def fig_6(g):
    om_ = Point(387, 1193.9).buffer(129.6, 32); opgelegd_(g, om_, velden_('d6', (252, 1058, 522, 1328), om_, rand=4., om=(387, 1193.9, 8)))


def fig_7(g):
    om_ = Polygon([(633.2, 918.6), (969.9, 918.6), (969.9, 1255.3)]); weg = [G_148.p(t) for t in ('905,210 990,285 915,293 886,335 890,390 925,420 890,448 852,412 800,455 772,520 766,600 745,560 742,520 690,440 700,330 800,260', '990,470 1050,480 1060,500 990,497', '1156,20 1200,20 1200,1190 1156,1083', '85,22 1157,1094 1200,1200 0,0', '785,700 800,695 830,735 815,745', '696,476 712,484 730,500 727,512 716,510 706,498 697,492')]
    weg += [pad(q) for q in ('886,1066 895,1063.5 900,1068 902,1072 909,1071 913,1076 912,1081 906,1083 905,1086 906,1092 903,1097 900,1104 893,1106 889,1103 881,1106 879,1103 881,1099 880,1094 884,1092 886,1085 883,1079 880,1072',
                             '925,1140 932,1136 942,1140 946,1147 952,1152 950,1158 954,1165 950,1168 957,1176 950,1182 943,1186 938,1187 934,1181 926,1185 917,1177 909,1172 910,1166 912,1157 916,1156 918,1164 925,1168 935,1168 939,1160 936,1151')]
    v = velden_('d7', (628, 914, 976, 1258), om_, rand=3., vloeiend=1.25, grens=.42, nerf=(1, 1), schuin=(969.9, 918.6, -1, 1), erbij=[G_148.p('655,588 690,605 735,640 745,665 768,700')], eraf=weg)
    nerven = unary_union([LineString(pad(q)).buffer(b/2, 6) for q, b in (('892.6,1066.8 895.2,1069.8', 1.9), ('893.6,1078 898.6,1084.6', 2.6), ('904.6,1076 908.6,1077.6', 2), ('907.6,1087 908.4,1090.6', 1.9), ('883,1097.4 886.6,1101.4', 2.8), ('942.8,1170.4 944.8,1174.4', 2.4), ('928.6,1174 931,1175.4', 1.8), ('926.4,1180 929,1182', 1.8), ('945,1158 955,1167.6', 1.7))])
    om = lambda p: Polygon([(1888.5-y, 1888.5-x) for x, y in p.exterior.coords]); opgelegd_(g, om_, unary_union([v, nerven, *(om(p) for p in delen(nerven))]), op=((0, 0), (1, 1)), onder=((0, 0), (1, -1)))


def fig_8(g):
    x, y = 780.7, 1245.; om_ = Point(x, y).buffer(79.9, 32); ring = Point(x, y).buffer(12.6, 24).difference(Point(x, y).buffer(11.9, 24)); opgelegd_(g, om_, zuiver_(velden_('d8', (694, 1160, 866, 1330), om_, rand=3., om=(x, y, 4)), x), G=ring)


def fig_9(g):
    om_ = Polygon([(584, 1233.1), (345.3, 1471.6), (822.7, 1471.6)]); opgelegd_(g, om_, velden_('d9', (340, 1226, 828, 1478), om_, rand=3., vloeiend=1.4, half=-1, spil=[584., 1352., .0042], veld=5, grens=.52, erbij=[I_148.p(t) for t in ('560,385 652,385 653,470 550,460', '660,262 685,262 690,300 665,300', '605,480 670,480 690,520 700,580 590,575')], eraf=[I_148.p(t) for t in ('0,714 760,714 760,760 0,760', '215,530 240,530 236,605 215,605', '345,395 375,395 375,435 345,435', '725,240 760,240 760,270 725,270')]))


@blad(B_148, 'Acroteriën', (-24, 13), 1634)
def _(b, H):
    g = Gevel(b, H, B_148)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9): f(g)
