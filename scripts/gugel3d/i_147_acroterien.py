"""Gugel, plaat IV.9: acroteriën. Doorbroken bekroningen van zaagwerk, op een liggende plank of schrijlings op de nok van een gevellijst."""
from i_146_zierplanken import *
from i_145_gevellijsten import _vlakken

B_147 = '181L'


# ---- Zaagwerk uit een gearceerde tekening ----
def acro_(blad_, naam, vak, gat=(), niet=(), weg=(), lijn=(), dicht=(), los=(), punt='', half=0, dun=2.3, glad_=.35, groei=.45, klein=2.5, zeef=0, licht=.42, kijk=None):
    """Een uitgezaagde plank, eenmalig uit de plaat gehaald. Buiten is wat van de rand af bereikbaar is; een opening is een wit veld waarin een cirkel met straal `dun` past (de arcering is smaller) of dat in `gat` staat, en niet in `niet`.
    `weg` = vlakken die niet meedoen, `lijn` = lijnen die een open rand sluiten, `dicht` en `los` = vlakken die zeker hout of zeker opening zijn, `punt` = zaagsneden waarin een opening uitloopt (`x,y x,y; …`), `half` = de helft (-1 links, 1 rechts) die gespiegeld ook de andere helft wordt. `zeef` = de straal van een cirkel die niet door de gaatjes in een bleke omtreklijn past, `licht` = vanaf welke zwarting iets inkt is. De spiegelas wordt opgezocht en komt rechtop te staan."""
    from smeed import bestand, foto, MAP, F
    alle = bestand(blad_); sleutel = json.dumps(['zaag', list(vak), gat, niet, weg, lijn, dicht, los, half, dun, glad_, groei, klein]+[punt]*bool(punt)+['zeef', zeef, licht]*bool(zeef))
    if alle.get(naam, {}).get('eis') != sleutel or kijk is not None:
        from scipy import ndimage as nd
        from scipy.optimize import minimize
        from PIL import Image, ImageDraw
        R = 4; a = foto(blad_, vak, R); h, w = (int(round((vak[i+2]-vak[i]+2*R)*F)) for i in (1, 0)); Y, X = np.meshgrid((np.arange(h)+.5)*2/F-.5, (np.arange(w)+.5)*2/F-.5, indexing='ij'); a = nd.gaussian_filter(nd.map_coordinates(a, [Y, X], order=3, mode='nearest'), .2*F); px = lambda x, y: ((x-vak[0]+R)*F-.5, (y-vak[1]+R)*F-.5)

        def teken(L, dik):
            im = Image.new('L', (w, h)); t = ImageDraw.Draw(im)
            for p in L: q = [px(*c) for c in p]; t.line(q, 255, int(dik*F)) if dik else t.polygon(q, 255)
            return np.asarray(im) > 0
        inkt = (a > licht) & ~teken(weg, 0) | teken(lijn, 1.); d = nd.distance_transform_edt(~inkt)/F; l, n = nd.label(d > max(.3, zeef)); groot = np.r_[0, nd.maximum(d, l, np.arange(1, n+1))]; rand_ = set(np.unique(np.r_[l[0], l[-1], l[:, 0], l[:, -1]]))-{0}
        def bij(c):
            i, j = (int(round(v)) for v in px(*c)); q = l[max(j-2, 0):j+3, max(i-2, 0):i+3].max()
            if not q: raise SystemExit(f'{blad_} {naam}: op {c} staat een lijn')
            return q
        uit = {i for i in range(1, n+1) if groot[i] > dun} | {bij(c) for c in gat} | rand_; uit -= {bij(c) for c in niet}-rand_; ver = nd.distance_transform_edt(~((np.isin(l, list(uit)) if zeef < .3 else (d > .3) & (nd.distance_transform_edt(~np.isin(l, list(uit)))/F < zeef+.5)) & ~teken(dicht, 0) | teken(los, 0) | teken([[tuple(map(float, c.split(','))) for c in q.split()] for q in punt.split(';') if q.strip()], .3)))/F; hout = np.clip(ver-.3-groei+.5, 0, 1)
        if kijk is not None: kijk.update(l=l, d=d, groot=groot, uit=uit, rand=rand_, R=R, F=F)
        g = nd.gaussian_filter(hout, glad_*F); cx = vak[0]
        if half:
            zw = nd.gaussian_filter(hout, 1.2*F)[::3, ::3]; yy = np.arange(zw.shape[0]); m = (zw.shape[0]-1)/2; W = np.arange(1, zw.shape[1]//2)[None, :]
            def haal(b, as_, s, W, m, order=1): c, k = as_; Y = np.arange(b.shape[0])[:, None]*1.; k_ = k/b.shape[0]; return nd.map_coordinates(b, [Y+0*W-s*W*k_, c+s*W+(Y-m)*k_], order=order, mode='nearest')
            fout = lambda q: float(((haal(zw, q, -1, W, m)-haal(zw, q, 1, W, m))**2).sum()); s0 = float((zw.sum(0)*np.arange(zw.shape[1])).sum()/zw.sum()); best = min(((fout((s0+e, k)), s0+e, k) for e in np.arange(-24, 25, 3.) for k in (-6., -3., 0., 3., 6.)))[1:]
            c, k = minimize(fout, best, method='Nelder-Mead', options={'xatol': .02, 'fatol': .01}).x; W2 = np.arange(0, g.shape[1]//2)[None, :]+.5; H_ = haal(g, (3*c+1, 3*k), half, W2, (h-1)/2, 1); g = np.concatenate([H_[:, ::-1], H_], 1); cx = vak[0]-R+(3*c+1.5)/F-W2.shape[1]/F
            spil = [round(cx+W2.shape[1]/F, 2), round(vak[1]-R+h/2/F, 2), round(k/zw.shape[0], 5)]
        else: cx, spil = vak[0]-R, []
        v = _vlakken(g, cx, vak[1]-R, klein, 0); v = max(delen(v), key=lambda d: d.area).buffer(-.22).buffer(.22); v = max(delen(v), key=lambda d: d.area).simplify(.022); alle = bestand(blad_)
        if kijk is None: alle[naam] = {'eis': sleutel, 'as': spil, 'v': [[round(z, 2) for q in list(e.coords)[:-1] for z in q] for e in (v.exterior, *v.interiors)]}; MAP.mkdir(exist_ok=True); (MAP/f'{blad_}.json').write_text(json.dumps(alle, separators=(',', ':'))+'\n', encoding='utf-8', newline='\n')
        else: return v
    p = [list(zip(e[::2], e[1::2])) for e in alle[naam]['v']]; return Polygon(p[0], [e for e in p[1:] if Polygon(e).area > klein]).buffer(0)


class Acro:
    """Een overgetrokken acroterie met haar as; `r` zet punten van een uitsnede (k, x0, y0) om naar de rechtop gezette tekening."""
    def __init__(s, naam, vel, vak, neer=0, blad_=B_147, **a):
        from smeed import bestand
        v = acro_(blad_, naam, vak, **a); s.m = vel; s.neer = neer; s.spil = bestand(blad_)[naam]['as']; s.c = s.spil[0] if s.spil else 0; s.v = translate(Polygon(v.exterior, [s.gat(e) for e in v.interiors if not Polygon(e).buffer(-.75).is_empty]), 0, neer)

    def gat(s, e):
        """Een geboord gat is zuiver rond."""
        p = Polygon(e); x, y = p.centroid.coords[0]; x0, y0, x1, y1 = p.bounds; op_as = abs(x-s.c) < 1; m = 4*math.pi*p.area/p.length**2; return Point(s.c if op_as else x, y).buffer(math.sqrt(p.area/math.pi), 16).exterior if p.area < 260 and .8 < (x1-x0)/(y1-y0) < 1.25 and m > (.84 if op_as else .93) else e

    def r(s, tekst):
        uit = []
        for x, y in s.m.p(tekst):
            if s.spil:
                c, m, k = s.spil; S, Y = x-c, y
                for _ in range(4): Y = y+S*k; S = x-c-(Y-m)*k
                x, y = c+S, Y
            uit.append((x, y+s.neer))
        return uit

    def wig(s, tekst, a=.6, b=1.6):
        """Een ingestoken groef door de punten, van breedte a naar breedte b, aan beide kanten van de as."""
        P = vloei(s.r(tekst), 5) if len(pad(tekst)) > 2 else s.r(tekst); n = len(P)-1; v = unary_union([MultiPoint([*Point(P[i]).buffer((a+(b-a)*i/n)/2, 4).exterior.coords, *Point(P[i+1]).buffer((a+(b-a)*(i+1)/n)/2, 4).exterior.coords]).convex_hull for i in range(n)]); return s.om(v)

    def om(s, v): return unary_union([v, scale(v, -1, 1, origin=(s.c, 0))]) if s.spil else v


def hoogte_(v, x):
    """De onderkant van v op x."""
    return v.intersection(LineString([(x, -9e3), (x, 9e3)])).bounds[3]


def armen_(a, h, x0, laag, hoog, tip, vul=0):
    """De voet die schrijlings op de nok staat: van x0 uit de as af loopt een strook van h hoog door naar het afgebroken einde (onder op `laag`, boven op `hoog`). Het zaagwerk houdt op `tip` uit de as op; over `vul` is de onderkant van de plank daarvoor ook dicht."""
    v, c = a.v, a.c; y1, y2 = hoogte_(v, c+45), hoogte_(v, c+.8*laag); s = (y2-y1)/(.8*laag-45); y = lambda x: y1+s*(x-45); arm = Polygon([(c+x0, y(x0)), (c+laag, y(laag)), (c+hoog, y(hoog)-h), (c+x0, y(x0)-h)])
    onder = Polygon([(c, y(0)), (c+laag, y(laag)), (c+500, y(500)), (c+500, 0), (c-500, 0), (c-500, y(500)), (c-laag, y(laag))]); L = [v.intersection(box(c-tip, 0, c+tip, 9e3)).intersection(onder), a.om(arm)]+([a.om(Polygon([(c+x, y(x)-q) for x, q in ((x0-vul, 0), (x0+1, 0), (x0+1, .75*h), (x0-vul, .75*h))]))] if vul else []); return unary_union(L).buffer(.05).buffer(-.05)


def plank_147(g, v, G=None, t=DIK_146, d=1.2):
    v = max(delen(v), key=lambda q: q.area); bord_146(g, v, G, d, 0, t)


def voet_(g, a, y, y1, links, rechts):
    """De liggende plank waar de acroterie op staat; geeft het zaagwerk erboven terug."""
    hout_(g, box(a.c-links, y, a.c+rechts, y1), 4.5, -DIK_146-4.5, ri=((0, 0), (1, 0))); L = box(a.c-links, y-.02, a.c+rechts, y1); return a.v.union(L).buffer(.7, join_style=2).buffer(-.7, join_style=2).difference(L).intersection(box(-9e3, 0, 9e3, y-.02)).buffer(-.45, join_style=2).buffer(.45, join_style=2)


A_147, B2_147, C_147, D_147, E_147, F_147, G_147, H_147, I_147, J_147 = [Vel146(*q) for q in ((3.2143, 85, 165), (3.2143, 85, 515), (3.1304, 75, 825), (3.2727, 80, 1205), (3.4615, 560, 370), (3.0769, 525, 735), (3.2432, 530, 1035), (3.7113, 610, 1420), (7.5676, 90, 110), (3.1858, 525, 115))]
vlak_ = lambda a, b, c, d: [(a, b), (c, b), (c, d), (a, d)]


# ---- 1, 6 en 7: middenacroteriën op een liggende plank ----
@van(HOUT)
def fig_1(g):
    a = Acro('f1', A_147, (92, 174, 634, 506), half=-1, weg=[vlak_(80, 160, 272, 300), vlak_(218, 280, 290, 332), [(533, 160), (645, 160), (645, 420), (533, 420)]], gat=[(351, 264), (156, 453.5), (213, 457.5)], lijn=[[(230, 466.5), (237, 468.5)]],
             dicht=[[(113, 435.5), (137, 435.5), (142, 437.6), (199, 437.6), (199, 447), (170, 447), (150, 444.5), (104.8, 444.5), (107.5, 440.5)], [(206, 440), (235, 440), (235, 449.5), (204, 449.5)], [(172, 455), (201, 455), (201, 463), (192, 464), (186, 464), (172, 458)], [(196, 465), (236, 469), (250, 472), (240, 480), (215, 481), (200, 472)]])
    ring = lambda q, r: a.om(Point(a.r([q])[0]).buffer(r, 12).difference(Point(a.r([q])[0]).buffer(r-.9, 12))); v = voet_(g, a, 487.4, 500, 266, 273)
    plank_147(g, v, unary_union([ring((772, 746), 6), ring((772, 1010), 5.4), a.wig('606,935 622,915 632,898', .5, 1), a.wig('632,900 634,925 640,936', .5, 1), a.wig('868,232 860,262', 2.2, 1)]))


@van(HOUT)
def fig_6(g):
    a = Acro('f6', F_147, (530, 739, 1104, 1056), half=1, weg=[vlak_(515, 725, 636, 882), vlak_(515, 700, 800, 742), vlak_(812, 700, 1110, 742), vlak_(930, 780, 1025, 822), vlak_(785, 1041, 835, 1062), vlak_(515, 1045, 542, 1070)], lijn=[[(1054, 995), (1054.3, 999)], [(818.5, 838), (818.5, 844)]],
             dicht=[[(801.5, 831), (818.5, 831), (820, 838), (822.5, 843), (819, 847), (802, 847), (798, 843), (800, 838)], vlak_(799, 1033.5, 822, 1041)], los=[[(836.8, 861.1), (831, 861.8), (824.7, 868.2), (820.8, 876.8), (826.6, 874.5), (831.7, 866.6)]])
    v = voet_(g, a, 1038.2, 1051.2, 268, 284); plank_147(g, v, unary_union([a.wig('905,470 898,498 908,522', 1, 2.4), a.wig('1018,366 1023,378', .6, 3.4)]))


@van(HOUT)
def fig_7(g):
    a = Acro('f7', G_147, (537, 1041, 1084, 1404), half=1, neer=11, los=[[(821.5, 1268.5), (823, 1263), (827, 1259), (831.5, 1257), (829, 1261.5), (825, 1266)]], weg=[vlak_(520, 1030, 792, 1056), vlak_(825, 1030, 1095, 1056), vlak_(780, 1030, 830, 1042.6), vlak_(520, 1035, 646, 1219), vlak_(930, 1125, 1030, 1175)],
             gat=[(841, 1119.5), (829, 1202), (935, 1322), (1006, 1327), (1027, 1337), (1030, 1367), (1008, 1374), (843, 1211), (998.5, 1338), (850, 1145.8), (866.7, 1233.4), (815.5, 1275)], dicht=[[(861.8, 1166), (879.6, 1166), (878.6, 1175), (862.2, 1175)], [(831, 1261), (853.5, 1261), (855, 1264.5), (855, 1269), (826, 1270), (828, 1265)], vlak_(1021, 1373, 1046, 1378)])
    v = voet_(g, a, 1399.4, 1408.2, 270, 270); plank_147(g, v, a.wig('1018,628 1026,604', 1.6, 3))


# ---- 2 tot 5: middenacroteriën op de nok van een flauw dak ----
@van(HOUT)
def fig_2(g):
    a = Acro('f2', B2_147, (84, 517, 634, 872), half=1, weg=[vlak_(325, 833, 390, 890), vlak_(565, 500, 650, 742), vlak_(140, 560, 225, 610)], niet=[(594, 823)], lijn=[[(631.6, 875.9), (593.7, 877.4)], [(441.5, 617.5), (446, 618.5)], [(446, 727), (451, 727.5)], [(433, 817), (437, 819)], [(493, 829), (497, 830)]],
             dicht=[[(499, 827), (514, 828), (519, 834), (519, 841), (516, 845), (508, 845), (506, 838), (501, 831)], vlak_(349, 597, 370, 601)])
    v = armen_(a, 11.1, 232, 237, 275, 253, 15); M, m = a.r([(882, 243)])[0], a.r([(880, 790)])[0]; rond = [Point(a.c, y).buffer(r, 16) for y, r in ((M[1], 7.2), (m[1], 8.6))]; v = v.union(unary_union([q.buffer(1.5) for q in rond])).difference(unary_union(rond))
    plank_147(g, v, unary_union([a.wig(q, .7, 3) for q in ('881,120 881,212', '935,186 922,190 906,214', '950,290 914,260', '1097,322 1092,374', '1033,350 1050,362 1068,386', '1248,392 1122,400', '1125,490 1105,442', '1050,482 1066,438')]))


@van(HOUT)
def fig_3(g):
    a = Acro('f3', C_147, (76, 830, 644, 1222), half=-1, weg=[vlak_(70, 820, 330, 876), vlak_(385, 820, 655, 886), [(530, 960), (655, 960), (655, 1054), (545, 1054), (543, 1040), (530, 1040)], vlak_(340, 1211, 375, 1235), vlak_(140, 925, 220, 970)], niet=[(227, 1067), (343, 1071), (245, 1103)], gat=[(238, 1105)], lijn=[[(81.4, 1203.5), (90.3, 1217.9)]])
    a.v = a.v.difference(box(a.c-25, 0, a.c+25, 857.5)).union(Polygon([(a.c+s*x/3.1304, 825+y/3.1304) for s in (1, -1) for x, y in ((0, 28), (6, 46), (16, 62), (36, 78), (27, 92), (22, 118), (0, 118))][:7]+[(a.c-x/3.1304, 825+y/3.1304) for x, y in ((22, 118), (27, 92), (36, 78), (16, 62), (6, 46))]))
    plank_147(g, armen_(a, 17.6, 239, 268.8, 277.7, 262, 30))


@van(HOUT)
def fig_4(g):
    a = Acro('f4', D_147, (80, 1210, 628, 1536), half=1, weg=[vlak_(70, 1200, 180, 1222), vlak_(540, 1200, 640, 1222), vlak_(536, 1300, 640, 1400), vlak_(610, 1420, 640, 1513), vlak_(322, 1521, 402, 1545)], gat=[(400, 1348.5), (368.7, 1254.8), (472.6, 1397.5)], lijn=[[(623.9, 1525.2), (581.1, 1531.3)]])
    plank_147(g, armen_(a, 16.6, 212, 225.5, 268, 252), unary_union([a.wig(*q) for q in (('1046,408 1050,428 1043,440 1048,458', 1, 3.4), ('1250,668 1276,640', .7, 2.2), ('1282,692 1310,670', .7, 2.2), ('1296,738 1330,728', .7, 2.2), ('1075,735 1068,770 1081,800 1062,828 1051,872', 1.4, 1.4), ('1012,188 1042,206', 1, 1), ('985,205 1000,220 1012,244', 1, 1), ('1035,808 1024,866', .8, 2))]))


@van(HOUT)
def fig_5(g):
    a = Acro('f5', E_147, (562, 374, 1082, 740), half=1, weg=[vlak_(550, 360, 756, 429), vlak_(874, 360, 1090, 420), vlak_(550, 420, 636, 508), vlak_(940, 475, 1030, 528), vlak_(795, 739, 825, 760)], gat=[(909, 663), (832, 585)], lijn=[[(964.5, 648), (966.5, 652)]])
    plank_147(g, armen_(a, 17.8, 195, 246, 258, 233, 30), unary_union([a.wig(q, .7, 3) for q in ('866,762 865,716', '912,797 931,764', '908,856 942,828')]))


def kop_(g, A, B, tekst, b, u, achter, links, rechts):
    """Een lijst langs de helling zoals `rak_`, waarvan de koppen naar een getekende omtrek zijn gezaagd (punten van boven naar beneden)."""
    l = math.dist(A, B); c, s = (B[0]-A[0])/l, (A[1]-B[1])/l; tw = lambda P: [((x-A[0])*c-(y-A[1])*s, (x-A[0])*s+(y-A[1])*c) for x, y in P]; K = [tw(links), tw(rechts)]; bij = lambda k, w: float(np.interp(w, [q[1] for q in k], [q[0] for q in k])); D = []; q = leden(tekst, 0., b)
    for (w1, u1), (w2, u2) in zip(q, q[1:]):
        if w2-w1 < 1e-6: continue
        W = sorted({w1, w2} | {e[1] for k in K for e in k if w1+.05 < e[1] < w2-.05})
        for a, e in zip(W, W[1:]):
            d = lambda w: u1+(u2-u1)*(w-w1)/(w2-w1); h = [(bij(k, a)-bij(k, e))/(e-a) for k in K]; x = [bij(k, a)+f*a for k, f in zip(K, h)]; D.append([N, 1, round(x[0], 3), round(x[1], 3), [round(z, 3) for z in (-u-d(a), -a, achter-u, -a, achter-u, -e, -u-d(e), -e)], round(h[0], 5), round(h[1], 5), 1])
    g.b.d.append({'g': D, 'm': [round(v, 5) for v in (c, 0, -s, A[0], 0, 1, 0, 0, s, 0, c, g.H-A[1])], 'n': 1})


# ---- 8 en 9: hoekacroteriën boven de kroonlijst langs de helling ----
@van(HOUT)
def fig_8(g):
    a = Acro('f8', H_147, (614, 1424, 850, 1592), punt='660.9,1485.6 667.3,1481.6; 652.8,1496.5 650.6,1501.0; 658.7,1492.1 661.8,1493.9; 685.9,1487.8 683.4,1484.1; 679.4,1509.1 676.9,1507.0; 656.4,1520.9 651.9,1516.0; 668.5,1517.3 668.5,1513.1; 689.0,1520.0 692.1,1516.8; 684.5,1534.9 689.0,1536.3; 703.5,1501.0 702.9,1496.8; 718.9,1507.0 723.6,1505.5; 703.5,1525.4 702.8,1528.2; 707.1,1490.1 703.5,1485.2; 646.8,1464.8 647.1,1468.4; 643.7,1461.1 640.6,1461.3; 663.3,1461.1 662.7,1458.1; 666.3,1461.7 669.1,1460.1; 661.8,1466.0 660.4,1467.7; 769.7,1498.7 765.6,1494.8; 746.7,1504.2 750.4,1502.0; 781.3,1506.5 779.3,1511.0; 820.0,1487.6 824.1,1484.5', dun=99, glad_=.5, weg=[vlak_(600, 1510, 625.5, 1530), vlak_(727, 1424, 808, 1459.5)], lijn=[[(847.5, 1487), (848.5, 1514)], [(812, 1474.5), (818, 1472)], [(633, 1507), (634.6, 1516), (638.5, 1526)], [(689.5, 1509.5), (693.2, 1506)], [(773.2, 1498), (774.8, 1502), (774.8, 1506), (773.4, 1510.5), (766, 1520)]], los=[[(669, 1469.3), (673.7, 1466), (675.8, 1461), (677, 1465.6), (679.8, 1469.7), (674.5, 1468.7)]], gat=[(648, 1455), (664, 1463), (656, 1490), (690, 1498), (665, 1524), (712, 1493), (705, 1515), (770, 1508), (785, 1497)])
    A, B = (665.2, 1553.9), (848.4, 1512.2); plank_147(g, a.v.intersection(halfvlak(A, B, 1))); kop_(g, A, B, 'r9.2 r3-5 k5+3 p3.6-3.4 h6-3 r3.7-1', 30.5, 5, DIK_146, H_147.p('205,497 212,535 215,540 232,545 228,553 222,560 228,570 250,580 262,588 270,600'), [(848.4, 1512.2), (848.4, 1560)])


@van(HOUT)
def fig_9(g):
    a = Acro('f9', H_147, (905, 1428, 1092, 1592), punt='1020.9,1481.2 1027.4,1479.4; 1002.8,1494.1 1000.3,1499.5; 1013.2,1490.2 1016.0,1493.8; 1048.6,1494.1 1042.9,1487.1; 1045.5,1505.2 1039.3,1506.2; 1056.1,1513.5 1056.6,1519.1; 1032.8,1525.1 1032.8,1520.2; 1024.8,1531.6 1018.9,1530.5; 1048.1,1531.0 1052.5,1528.4; 1036.4,1538.0 1036.2,1541.6; 1049.4,1456.6 1049.6,1460.7; 1035.9,1464.4 1036.2,1461.3; 1035.9,1465.7 1036.4,1468.0; 989,1481 986.1,1474.5; 989,1481 994.6,1481.4; 989,1481 990.8,1488.2; 989,1481 985.9,1483.2', dun=99, glad_=.5, weg=[vlak_(925, 1424, 1008, 1459.5)], lijn=[[(911, 1517), (909.4, 1536)], [(1016.5, 1453), (1014.8, 1460)], [(1053.4, 1550), (1055, 1555)], [(1045.6, 1490), (1046.2, 1496)], [(989, 1498), (989, 1504), (989.7, 1511)]], gat=[(988.3, 1481), (983, 1510), (1008, 1487), (1047, 1500), (1033, 1530), (1027, 1463.5), (1047, 1453)],
             los=[vloei([(1001.5, 1510.5), (1005, 1515.6), (1010.5, 1517.6), (1016, 1515.6), (1019.4, 1511)], 5)+vloei([(1019.8, 1514.5), (1016, 1519.8), (1010, 1521.3), (1004.4, 1518.6)], 5), vloei([(1035.5, 1545.5), (1038.7, 1549), (1038.8, 1553.4), (1035.6, 1556.6), (1030, 1556.4)], 5)+[(1034.5, 1554.3), (1036.2, 1551)], [(1042, 1469.8), (1048.2, 1466), (1047.1, 1470), (1048.8, 1473.8)]])
    A, B = (909.2, 1533.4), (1038, 1573.6); plank_147(g, a.v.intersection(halfvlak(A, B, 1))); kop_(g, A, B, 'r1.6 h4.4-3 r2-.6 r2.2+2 h4-2.6 r1.4-.4', 15.6, 5, DIK_146, [(909.2, 1533.4), (909.2, 1560)], [(1038, 1573.6), (1039.4, 1576), (1036, 1579.3), (1037.4, 1582), (1039.4, 1584), (1037.4, 1586), (1034.3, 1589.4)])


# ---- 10 tot 12: palmetten en een lelie, de laatste twee op de nok van een gevellijst ----
@van(HOUT)
def fig_10(g):
    a = Acro('f10', I_147, (94, 114, 274, 286), dun=99, glad_=.5, half=-1, lijn=[I_147.p(q) for q in ('60,1232 1355,1252', '500,205 545,170', '670,85 692,62', '692,68 700,75')]+[[(153, 178), (155.5, 186), (152.5, 191.5)]], gat=I_147.p('640,235 550,315 485,430 465,560 478,685 355,968 368,1150 240,1205 615,1215'), los=[I_147.p('690,702 665,735 645,780 636,818 655,850 675,890 691,940 700,940 700,702')])
    a.v = a.v.union(Polygon([(a.c+x, y) for x, y in ((-5, 123), (-2.6, 121), (0, 119.2), (2.6, 121), (5, 123), (0, 126))])); v = voet_(g, a, 273.6, 284.3, 86, 86); lijnen = ('610,290 650,440 675,612', '520,382 592,492 645,650', '475,510 560,592 612,686', '462,625 540,662 597,732', '604,772 612,718 650,655 690,632', '368,690 430,712 500,727 560,755 606,790 640,832', '306,775 342,775 365,806', '367,806 398,787 434,800', '436,800 468,764 505,756 550,776', '232,990 246,1034 288,1052 328,1022', '285,1055 330,1092 340,1115', '215,1045 222,1108 245,1155', '245,1155 280,1185 340,1200', '692,1015 670,1090 624,1163')
    plank_147(g, v, unary_union([a.wig(q, .9, .9) for q in lijnen]+[a.wig('320,816 276,862 262,942 285,1000 326,1022', 1, 2.2)]))


def nok_(g, a, s, Y, top, x0, tekst):
    """De gevellijst onder een acroterie op de nok: de plank tussen de bovenkant `top` = (x uit de as, y) en de onderste lijn, met het lijstwerk ervoor tussen de lijnen die op Y in de nok samenkomen; onder is alles waterpas afgesneden."""
    c, y1 = a.c, x0; x = lambda y: (y1-y)/s; p = [(0, Y[-1]), (x(Y[-1]), y1), (x(Y[0]), y1)]+([(top[0]+(y1-top[1])/s, y1), top] if top else [])+[(0, Y[0]-1)]; plank = a.om(Polygon([(c-u, y) for u, y in p])); b = (Y[-1]-Y[0])/math.hypot(1, s)
    plank_147(g, a.v.intersection(box(-9e3, 0, 9e3, y1)).union(plank).buffer(.05).buffer(-.45, join_style=2).buffer(.4, join_style=2)); [rak_(g, (c, Y[0]), (c+k*x(Y[0]), y1), tekst, b, 0, 0, (1, -1/s**2) if k > 0 else (-1/s**2, 1)) for k in (-1, 1)]


@van(HOUT)
def fig_11(g):
    a = Acro('f11', J_147, (530, 120, 760, 418), punt='633.5,184.9 643.7,177.4; 620.8,200.9 628.9,188.7; 615.3,221.2 617.9,206.6; 615.7,232.5 615.7,225.6; 615.7,232.5 614.1,235.6; 616.7,232.9 620.8,234.4; 637.0,233.5 634.8,234.8; 620.2,275.1 620.2,279.2; 631.9,259.9 633.5,262.4; 631.9,283.2 635.4,278.8; 625.8,285.3 622.4,284.3; 628.9,290.3 629.5,294.6; 605.9,308.1 610.3,308.1 613.2,310.3 614.4,312.7; 598.8,310.5 596.7,311.9', dun=99, glad_=.5, half=-1, weg=[[(728, 150), (815, 150), (815, 180), (728, 180)]], lijn=[J_147.p(q) for q in ('65,925 265,945 500,945 725,955', '385,755 150,949', '385,752 665,990')]+[[(642, 348), (647.5, 350)]], gat=J_147.p('385,113 265,157 220,275 215,387')+[(638.5, 181.5), (625.5, 195), (617.3, 214), (616, 232), (644, 228), (615, 262), (629, 286), (636, 306), (583, 315), (644, 331), (637, 353)], los=[vloei([(613.2, 321), (614.3, 329), (612, 337), (607, 344), (600, 348.6)], 6)+vloei([(601.4, 356), (608.5, 349), (613.5, 341.5), (616, 333), (614.4, 321)], 6)])
    a.v = a.v.difference(Polygon([(a.c-1.7, 237.5), (a.c+1.7, 237.5), (a.c+.5, 245.6), (a.c-.5, 245.6)])); nok_(g, a, .84, (352, 366.1, 378.7), (86.3, 392.8), 411.5, 'r2+4 k3+2 r1.6 h4.2-3.6 r2-.6 r3.6+1 k4-2.2')


@van(HOUT)
def fig_12(g):
    a = Acro('f12', J_147, (880, 126, 1086, 416), punt='970.3,230.4 972.0,223.5; 962.5,232.4 959.4,231.6; 964.5,242.1 962.3,244.8; 944.2,255.2 944.5,249.6; 944.2,255.2 952.1,255.0; 944.2,255.2 944.5,261.0; 944.2,255.2 934.3,255.2; 980.3,256.0 980.5,246.7; 980.3,256.0 980.3,266.4; 980.3,256.0 972.0,255.8; 963.5,269.1 959.8,264.3; 954.8,285.6 950.2,284.2; 958.1,289.4 957.3,292.3; 961.6,305.9 959.1,302.2; 938.4,308.8 937.8,305.7; 942.2,347.5 947.3,346.5; 921.9,343.6 917.9,343.6; 925.8,357.1 922.3,360.8', dun=99, glad_=.5, half=-1, weg=[[(1025, 140), (1100, 140), (1100, 180), (1025, 180)]], lijn=[J_147.p('1128,915 1250,942 1600,945 1770,912')], gat=J_147.p('1450,290 1408,385 1335,447 1450,450 1395,520 1355,645 1290,745'))
    nok_(g, a, .55, (348.8, 365.2, 378), None, 404, 'r2+4 k3.4+2 r1.8 h5-3.6 r2.4-.6 r4+1 k4.4-2.2')


@blad(B_147, 'Acroteriën', (-24, 13), 1668)
def _(b, H):
    g = Gevel(b, H, B_147)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9, fig_10, fig_11, fig_12): f(g)
