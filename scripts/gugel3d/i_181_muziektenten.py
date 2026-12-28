"""Gugel, plaat IV.43: muziektenten. Een zeskante tent op een gemetselden voet, links in opstand en rechts in doorsnede, met den platten grond;
daaronder een muziekgebouw met een grooten boog tusschen vier torentjes, met den platten grond en drie onderdeelen van het houtwerk."""
from i_59_verschillende_vloeren import *
from i_47_torendaken import straal, wanden, romp, ringlijst, vloer_47, los_kopie, dakrib, schuinvlak, hals
from i_45_erkers import rondgang
from i_161_tuinhuis import bk, paal, band_h, dwars_h
import smeed
from shapely.affinity import rotate, translate, scale
from i_78_zichtbare_kappen import rand_78
from i_96_doorsneden import snij
from i_159_geveltoppen import dwarsklos
from i_36_poorten import schijf
from i_11_kleine_vensters import kring
from i_30_borstweringen import balk
from i_06_bekleedingen import vloei

B_181 = '215L'


# --- Zaagwerk uit de tekening --------------------------------------------------------------
def zaag(blad_, naam, c, b, h, draai=0., licht=1, s=.5, niveau=.5, om=0, op=0, kwart=0, klein=2., effen=.3, steun=.1):
    """Een uitgezaagd paneel dat met arceering is geteekend: de lichte (of met licht=0 de donkere) deelen als vlakken met gaten, om het midden (0, 0)
    van een vak van b bij h rond het punt `c`. Met `om`, `op` en `kwart` worden de spiegelbeelden en kwartslagen eerst op elkaar gelegd."""
    alle = smeed.bestand(blad_); eis = json.dumps(['zaag', c, b, h, draai, licht, s, niveau, om, op, kwart, klein, effen, steun])
    if alle.get(naam, {}).get('eis') != eis:
        from skimage.measure import find_contours
        nd = smeed.nd; F = 4; r = math.hypot(b, h)/2+4; a = nd.spline_filter(smeed.foto(blad_, (c[0]-r, c[1]-r, c[0]+r, c[1]+r)), 3); n, m = int(b*F)+8, int(h*F)+8; X, Y = np.meshgrid((np.arange(n)+.5)/F-n/F/2, (np.arange(m)+.5)/F-m/F/2); L = []; ox, oy = (int(round((q-r-6)*2)) for q in c)
        for k in range(4 if kwart else 1):
            for sx in ((1, -1) if om else (1,)):
                for sy in ((1, -1) if op else (1,)):
                    t = math.radians(draai+90*k); U, V = X*sx, Y*sy; P, Q = c[0]+U*math.cos(t)-V*math.sin(t), c[1]+U*math.sin(t)+V*math.cos(t); L.append(nd.map_coordinates(a, [Q*2-oy-.5, P*2-ox-.5], order=3, prefilter=False, mode='nearest'))
        q = nd.gaussian_filter(np.mean(L, 0), s*F); q = niveau*2-q if licht else q; q[:2] = q[-2:] = 0; q[:, :2] = q[:, -2:] = 0; vol = Polygon()
        for w in sorted((w for w in find_contours(q, niveau) if len(w) > 5), key=len, reverse=True): vol = vol.symmetric_difference(Polygon([((x+.5)/F-n/F/2, (y+.5)/F-m/F/2) for y, x in w]).buffer(0))
        vol = vol.intersection(box(-b/2, -h/2, b/2, h/2)).buffer(effen).buffer(-2*effen).buffer(effen).simplify(steun); D = [d for d in delen(vol) if d.area > klein]
        alle[naam] = {'eis': eis, 'v': [[[round(v, 2) for xy in list(e.coords)[:-1] for v in xy] for e in (d.exterior, *(i for i in d.interiors if Polygon(i).area > klein/3))] for d in D]}; smeed.MAP.mkdir(exist_ok=True); (smeed.MAP/f'{blad_}.json').write_text(json.dumps(alle, separators=(',', ':'))+'\n', encoding='utf-8')
    p = lambda v: list(zip(v[::2], v[1::2])); return unary_union([Polygon(p(d[0]), [p(i) for i in d[1:]]).buffer(0) for d in alle[naam]['v']])


def leg(v, x, y, k=1., draai=0., ky=None):
    """Een vorm om (0, 0) op zijn plaats: vergroot met k (en ky), gedraaid met de klok mee en verschoven naar (x, y)."""
    return translate(rotate(scale(v, k, k if ky is None else ky, origin=(0, 0)), draai, origin=(0, 0)), x, y)


def sector(c, r0, r1, a0, a1, n=None):
    """Een stuk van een ring; de hoeken in graden, 0 is rechts en 90 boven."""
    n = n or max(2, int(abs(a1-a0)/4)); w = [math.radians(a0+(a1-a0)*i/n) for i in range(n+1)]; return Polygon([(c[0]+r1*math.cos(t), c[1]-r1*math.sin(t)) for t in w]+[(c[0]+r0*math.cos(t), c[1]-r0*math.sin(t)) for t in w[::-1]])


def gedraaid_(g, c, uit, P, mat=HOUT, n=3): hals(g, c, uit, P, mat, n)


def liggend(g, x, y, uit, draai, P, mat=HOUT, n=3):
    """Draaiwerk met de as in het vlak van de plaat: P = [(straal, afstand vanaf (x, y)), ...], wijzend naar `draai` (0 is omhoog, 90 naar rechts)."""
    t = math.radians(draai); c, s = math.cos(t), math.sin(t); k = Bouw(); k.X = 9e3; hals(Gevel(k, g.H), 0, uit, [(r, g.H-a) for r, a in P], mat, n)
    g.b.d.append({'g': k.d, 'm': [round(v, 5) for v in (c, 0, s, x, 0, 1, 0, 0, -s, 0, c, g.H-y)]})


# --- Fig. 1b en 1c: de zeskante tent ---------------------------------------------------------
C_1, U_1, KOS = 555., -60., math.cos(math.pi/6)
dak_1 = lambda r: 188+(r-9)*.2479                          # de bovenkant van het dak op afstand r langs den hoekkeper


def hoekpunten(r, H): return [(C_1+r*math.sin(math.radians(a)), -U_1-r*math.cos(math.radians(a))) for a in H]


def om_1(g, r, H, P, mat=HOUT, dik=6.):
    """Een lijst langs den zeshoek met hoekstraal r; H zijn de hoeken van rechts over voor of achter naar links, 0 en 180 liggen midden op een zijde."""
    rondgang(g, [(C_1+(r if a % 180 else r*KOS)*math.sin(math.radians(a)), -U_1-(r if a % 180 else r*KOS)*math.cos(math.radians(a))) for a in H], P, mat, dik)


def stijl_1(h):
    r = 130.; b = 5.6; kruis = unary_union([box(r-b, -b+1.5, r+b, b-1.5), box(r-b+1.5, -b, r+b-1.5, b)])
    vloer_47(h, kruis, 313, 552, 0, HOUT); vloer_47(h, kruis.buffer(-.9, join_style=2), 231, 308, 0, HOUT)
    romp(h, r, 4, [(8, 484), (7.6, 486), (7.4, 488), (7.4, 552)], HOUT); romp(h, r, 4, [(6.4, 388), (6.6, 389), (6.6, 397), (6.4, 398)], HOUT)
    romp(h, r, 4, [(11, 305.6), (12, 306.4), (12, 310), (10, 311.4), (8.6, 314), (7, 316), (7, 318), (6.4, 319), (6.4, 325)], HOUT)
    for a in (0, 90, 180, 270): t = math.radians(a); bk_(h, r, a, [(-3, 316), (3, 316), (3, 325), (1.6, 329), (0, 331), (-1.6, 329), (-3, 325)], 8.2, 5)
    # de schoor naar buiten onder den hoekkeper, en een korte schoor naar binnen
    bk(h, Polygon([(135, 306), (135, 298), *vloei([(142, 291), (164, 268), (184, 249)], 3), (191, 251), *vloei([(168, 275), (147, 297), (141, 304)], 3), (138, 309)]).buffer(0), 2.8, -2.8); bk(h, band_h([(127, 252), (97, 223)], 5.4), 2.6, -2.6)


def bk_(h, r, a, P, u0, u1, mat=HOUT):
    """Een plaatje op zijde a van een stijl die op afstand r van de as staat."""
    wanden(h, r, 0, lambda q: bk(q, P, u0, u1, mat), (a,))


def keper_1(h):
    d = lambda r: dak_1(r)+4.4; L = [(4, d(4)), (236, d(236)), (236, d(236)+4), (229, 254), (222, 252.6), (212, 252), (207, 247.6), (200, 246.6), (188, d(188)+9.6), (4, d(4)+9.6)]
    bk(h, Polygon(L), 3.6, -3.6); bk(h, (0, 207, 73, 216), 2.8, -2.8)


def raveel_1(h):
    d = lambda a: dak_1(a/KOS)+4.4; bk(h, Polygon([(62, d(62)), (204, d(204)), (204, d(204)+5), (196, d(196)+8), (62, d(62)+8)]), 2.8, -2.8)


def zijde_1(h, x0=-65., x1=65., hang=(-28, 28)):
    """De houten zijde tusschen twee stijlen: twee ringbalken, hangstijltjes met een knop en schoren."""
    bk(h, (x0, 258, x1, 266), 3.6, -3.6); bk(h, (x0, 231, x1, 242), 5, -5)
    for x in hang:
        if not x0 < x < x1: continue
        s = 1 if x > 0 else -1; bk(h, (x-3.6, 242, x+3.6, 268), 4.4, -4.4); romp(h, x, 4, [(5.4, 267), (5.4, 270), (3.6, 272), (4.6, 274), (3, 277), (.1, 281)], HOUT); bk(h, band_h([(s*61, 303), (s*31, 269)], 5.6), 2.4, -2.4)


def dak_vlak_1(h, f, half=0):
    """Een dakschild: zink met roeven op een houten beschot; half = 1 laat alleen rechts van het midden staan, -1 links."""
    w = lambda y: 9+(y-188)/.2479; V = Polygon([(-w(188)/2, 188), (w(188)/2, 188), (w(248.3)/2, 248.3), (-w(248.3)/2, 248.3)]); V = V if not half else V.intersection(box(0, 0, 999, 999) if half > 0 else box(-999, 0, 0, 999))
    bk(h, f(V), 0, -1.6, LOOD); bk(h, f(V.buffer(-.3)), -1.7, -4, HOUT)
    for x in range(-108, 109, 18):
        if half and (x*half < 0): continue
        y = 188+max(0, (2*abs(x)+3-9))*.2479; bk(h, f(box(x-.9, y, x+.9, 248)), 2, 0, LOOD)


def goot_1(h, half=0):
    """De goot met den uitgezaagden lambrequin langs een zijde van het dak."""
    knip = lambda v: v if not half else v.intersection(box(0, 0, 999, 999) if half > 0 else box(-999, 0, 0, 999)); R = 240*KOS; n = 32; s = 236/n
    v = unary_union([box(-118, 249, 118, 257.6)]+[Polygon([(-118+i*s+.3, 257), (-118+(i+1)*s-.3, 257), (-118+(i+1)*s-.3, 259.6), (-118+(i+.5)*s+.9, 263), (-118+(i+.5)*s, 264.4), (-118+(i+.5)*s-.9, 263), (-118+i*s+.3, 259.6)]) for i in range(n)]+[Polygon([(k*119, 249), (k*109, 249), (k*110, 262), (k*113, 266), (k*116, 276), (k*118.4, 278), (k*119, 266)]) for k in (-1, 1)])
    v = v.difference(unary_union([Point(-118+(i+.5)*s, 256.4).buffer(1.5, 3) for i in range(1, n-1)])); bk(h, knip(v), 0, -2); bk(h, knip(box(-118, 252, 118, 253)), .7, 0)


def balus_1(h, x0, x1):
    """Borstwering: twee regels en plankjes met uitgezaagde kanten."""
    n = max(1, round((x1-x0)/10.3)); s = (x1-x0)/n; O = [(502, .1), (506, .3), (509, 1.4), (511.6, 2.4), (513.4, 2.5), (514.4, .9), (518, 1), (526, 1.9), (532, 3), (534, 3), (536, 1.2), (539, .6), (541.6, 1.8), (543.6, 1.8), (545, .5), (547, .5)]
    bk(h, (x0, 492.6, x1, 499.6), 3.4, -3.4); bk(h, (x0, 490.4, x1, 492.8), 5, -5); bk(h, (x0, 499.4, x1, 502.4), 2.4, -2.4); bk(h, (x0, 545.4, x1, 550.6), 3, -3)
    for i in range(n): a, e = x0+i*s, x0+(i+1)*s; bk(h, Polygon([*[(a+(o if i else .1), y) for y, o in O], *[(e-(o if i < n-1 else .1), y) for y, o in O[::-1]]]), 1.3, -1.3)


def paaltje_1(h, r):
    romp(h, r, 4, [(.2, 466), (1.6, 469), (3.4, 471), (3.8, 474), (2.4, 477), (8, 478.6), (8.6, 480), (8, 482.4), (5, 484), (4.6, 486), (4.6, 489), (7, 490.6), (7, 494), (5, 496), (5, 552)], HOUT)


def muur_1(h, half=0):
    """Een zijde van den gemetselden onderbouw met een getoogde opening en ijzeren vlechtwerk."""
    knip = box(0, 0, 999, 999) if half > 0 else box(-999, 0, 0, 999) if half else box(-999, 0, 999, 999); boog = lambda b, t, o: Polygon([(-b, o), *[(-b+2*b*i/12, t+12*(1-math.sin(math.pi*i/12)*.999)*(b/46)) for i in range(13)], (b, o)])
    O = boog(46, 575, 604); h.baksteen((-64, 570, 64, 624), 9, 14, [boog(50, 571, 607)], 0, 1., BAK, 15, buiten=box(-64, 570, 64, 624).intersection(knip)); bk(h, box(-64, 570, 64, 624).difference(boog(49.6, 571.4, 606.6)).intersection(knip), -.7, -14, MORTEL)
    bk(h, boog(50, 571, 607.6).difference(O).intersection(knip), 1.4, -13, N); bk(h, box(-66, 624, 66, 632).intersection(knip), 3, -14, N); T = [LineString([(x, 560), (x+s*48, 608)]).buffer(.45, cap_style=2).intersection(O).intersection(knip) for s in (1, -1) for x in range(-96, 97, 7)]
    for i, v in enumerate(T):
        if v.area > .5: bk(h, v, -6 if i < len(T)//2 else -6.9, -6.8 if i < len(T)//2 else -7.7, STAAL)


def pijler_1(h):
    """Den hoek van den onderbouw, met een console onder den vloerrand."""
    bk(h, (122, 570, 145, 624), 7, -7, N); bk(h, (120, 624, 149, 632), 9, -9, N); bk(h, Polygon([(145, 570), (170, 570), (170, 573), *vloei([(166, 575), (160, 574), (155, 578), (153, 585), (150, 592), (147, 594)], 3), (145, 600)]), 4, -4, N); bk(h, Point(163, 577).buffer(4, 8), 5, -5, N)


def trap_1(h):
    n = 6; dx, dy = 104/n, 66/n; r0 = 151
    for i in range(n): y = 556+dy*(i+1); vloer_47(h, box(r0+dx*i-2.4, -46, r0+dx*(i+1)+1, 46), y, y+3, 0, HOUT); i < n-1 and bk(h, (r0+dx*(i+1)-2.4, y+3, r0+dx*(i+1)-1, y+dy), 44, -44)
    for s in (-1, 1):
        P = [(r0-4, 557)]
        for i in range(n): P += [(r0+dx*i-3, 556+dy*(i+1)-1), (r0+dx*(i+1)+2, 556+dy*(i+1)-1)]
        bk(h, Polygon([*P, (r0+dx*n+2, 632), (r0+dx*n-12, 632), (r0-4, 574)]), s*48 if s > 0 else -44, s*44 if s > 0 else -48)


def zeshoek(r, x0, x1, y0=-999., y1=999.): return Polygon([(r*math.sin(math.radians(a)), -U_1-r*math.cos(math.radians(a))) for a in range(30, 390, 60)]).intersection(box(x0, y0, x1, y1))


def tent(g, L, R, S, H, x0, x1, y0=-999.):
    """De tent voor een deel van den omtrek: L zijn de hoeken met een stijl, S de zijden [(hoek, half)], H het pad langs den rand."""
    C, U = C_1, U_1; straal(g, C, stijl_1, L, U); straal(g, C, keper_1, L, U); straal(g, C, pijler_1, L, U); straal(g, C, raveel_1, R, U)
    for a, half in S:
        q = (a,); w = lambda r, doe: wanden(g, C, r*KOS, doe, q, U); x = (-65 if half <= 0 else 0, 65 if half >= 0 else 0)
        w(130, lambda h: zijde_1(h, *x)); w(70, lambda h: bk(h, (x[0]*.53, 206.4, x[1]*.53, 214.4), 2.6, -2.6)); schuinvlak(g, C, (9*KOS, 188), (243*KOS+.6, 248.3), lambda h, f: dak_vlak_1(h, f, half), q, U); w(240, lambda h: goot_1(h, half)); w(141, lambda h: muur_1(h, half))
        if a == 300: w(167, lambda h: [balus_1(h, -78.5, -53), balus_1(h, 53, 78.5)]); straal(g, C, trap_1, q, U); w(167, lambda h: [paaltje_1(h, -48), paaltje_1(h, 48)])
        else: w(167, lambda h: balus_1(h, -78.5 if half <= 0 else 0, 78.5 if half >= 0 else 0))
    straal(g, C, lambda h: paaltje_1(h, 167), L, U); om_1(g, 241, H, [(1, 244.6), (3.4, 245), (4, 246.6), (3, 249), (1.4, 250), (.4, 252)], LOOD, 7)
    for r, a, e, m in ((178, 551, 554, HOUT), (175, 554.2, 558, HOUT), (170, 558.2, 562, N), (164, 562.2, 570, N)):
        v = zeshoek(r, x0, x1, y0)
        if a == 551:
            for i in range(-13, 13): k = v.intersection(box(-999, -U+i*14+.2, 999, -U+(i+1)*14-.2)); k.area > 2 and vloer_47(g, k, a, e, C, m)
        else: vloer_47(g, v, a, e, C, m)
    vloer_47(g, zeshoek(196, x0, x1, y0), 632, 636, C, N)


def fig_1b(g):
    tent(g, (270, 210, 330), (300, 240, 0), [(300, 0), (240, 0), (0, -1), (180, 1)], (0, 330, 270, 210, 180), -999, 0)
    hals(g, C_1, U_1, [(12.4, 190), (11, 187), (8, 184), (6, 181), (5, 177), (7.6, 173), (8.8, 168.6), (7, 164), (3.4, 161.6), (5.6, 158), (6, 154.6), (4, 151), (2.2, 148), (2, 135), (1.2, 118), (.2, 114)], LOOD); romp(g, C_1, 6, [(8, 190), (8, 222), (5, 225), (6, 228), (4, 232), (.4, 236)], HOUT, u=U_1)


def fig_1c(g): tent(g, (90, 150), (120, 180), [(120, 0), (180, -1)], (180, 150, 90), 0, 999, -U_1)


# --- Fig. 1a: de platte grond van de tent ----------------------------------------------------
def fig_1a(g):
    c = (200., 378.); p = lambda r, a: (c[0]+r*math.sin(math.radians(a)), c[1]-r*math.cos(math.radians(a))); H = range(30, 390, 60); Z = Polygon([p(88, a) for a in H]); n = (-KOS, .5); k = p(87*KOS, 240)
    t = lambda a, l: (k[0]+l*n[0]+a*n[1], k[1]+l*n[1]-a*n[0]); bk(g, Z.buffer(2.6, join_style=2), 3, 0, N); bk(g, Z.buffer(1.4, join_style=2), 4, 3, NOTEN); poort_ = Polygon([t(-24, -9), t(24, -9), t(24, 9), t(-24, 9)])
    for i in range(6):
        A, B = p(87, 30+60*i), p(87, 90+60*i); w = LineString([A, B]); bk(g, w.buffer(1.1, cap_style=2).difference(poort_), 14, 4, HOUT); bk(g, w.buffer(1.9, cap_style=2).difference(poort_), 15.4, 14, KOPS)
    for q in [p(87, a) for a in H]+[t(-24, 0), t(24, 0)]: bk(g, leg(box(-2.8, -2.8, 2.8, 2.8), *q, draai=30 if q in (t(-24, 0), t(24, 0)) else 0), 18, 0, HOUT); g.vlak(leg(box(-1.8, -1.8, 1.8, 1.8), *q), 19, 0, KOPS)
    for a in H: bk(g, leg(box(-2.6, -2.6, 2.6, 2.6), *p(65.6, a), draai=a), 40, 4, HOUT); bk(g, leg(box(-2.6, -2.6, 2.6, 2.6), *p(65.6, a), draai=a), 40.6, 40, KOPS)
    # de verdeeling van sparren en raveelsparren als stippellijnen op den vloer
    for A, B in [((0, a), (98, a)) for a in H]+[((34*KOS, a), (96, a)) for a in range(0, 360, 60)]+[((34, a), (34, a+60)) for a in H]:
        A, B = p(*A), p(*B); L = math.dist(A, B); m = int(L/5.6)
        for i in range(m): u, v = i/m, (i+.6)/m; f = lambda s: (A[0]+(B[0]-A[0])*s, A[1]+(B[1]-A[1])*s); s_ = LineString([f(u), f(v)]).buffer(.45, cap_style=2); s_.within(Z.buffer(-2.2)) and bk(g, s_, 4.4, 4, KOPS, klein=.2)
    for i in range(6): bk(g, Polygon([t(-23, 2.4+7*i), t(23, 2.4+7*i), t(23, 9.4+7*i-.3), t(-23, 9.4+7*i-.3)]), 3.4-.52*i, 0, HOUT)


# --- Het zaagwerk van het muziekgebouw --------------------------------------------------------
def spade(n=3): P = [(6, 0), (7, 1.4), (10, 1.6), (11.4, 4), (13, 7.4), (15, 8.4), (17.6, 7), (20, 4.4), (24, 1.8), (29, 0)]; return Polygon([*vloei(P, n), *[(x, -y) for x, y in vloei(P, n)[::-1]]]).buffer(0)


def rol_181(r=1.): return unary_union([Point(0, 0).buffer(2.6*r, 6), LineString([(r*(2.4+t*.55)*math.cos(t), r*(2.4+t*.55)*math.sin(t)) for t in (i*.4 for i in range(16))]).buffer(1.1*r)])


def boogvulling():
    """Het ornament in de boogvakken: een ovale ring met vier spadebladen; x is naar buiten, y langs den boog."""
    ring = scale(Point(0, 0).buffer(1, 14), 33, 39).difference(scale(Point(0, 0).buffer(1, 14), 30, 36)); S = [scale(rotate(spade(), a, origin=(0, 0)), 1, 1.14, origin=(0, 0)) for a in (0, 90, 180, 270)]
    kruisje = unary_union([Point(x, y).buffer(2.7, 5) for x, y in ((3.4, 0), (-3.4, 0), (0, 3.4), (0, -3.4))]+[Point(0, 0).buffer(3)]); D = [translate(kruisje, a*17, b*20) for a in (-1, 1) for b in (-1, 1)]
    L = [LineString([(0, 0), (a*31, b*37)]).buffer(.9) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1), (.7, .7), (-.7, .7), (.7, -.7), (-.7, -.7))]; H_ = [translate(rotate(rol_181(1.1), w, origin=(0, 0)), a*33, b*35) for a, b, w in ((1, 1, 200), (-1, 1, 290), (1, -1, 110), (-1, -1, 20))]
    return unary_union([ring, *S, *D, *L, Point(0, 0).buffer(3.4), *H_]).buffer(.2).buffer(-.2).simplify(.12)


def kroonvulling():
    """Het ornament van het kroonvak: een roos in een krans van blokjes, met rozetten en krullen in de hoeken; het hart is (0, 0)."""
    c = (0, 0); R = zaag(B_181, 'roos', (893.5, 1341), 100, 100, s=.9, niveau=.62, om=1, op=1, kwart=1).intersection(Point(0, 0).buffer(50.4)); ring = lambda a, b: Point(0, 0).buffer(b, 20).difference(Point(0, 0).buffer(a, 20)); n = 24
    D = [R, ring(49.6, 57), ring(70, 77), *[sector(c, 60, 67.6, 360/n*i+2.6, 360/n*(i+1)-2.6, 3) for i in range(n)], *[sector(c, 56.6, 70.4, 360/n*i-.9, 360/n*i+.9, 1) for i in range(n)]]; r = lambda x, y, a, b: Point(x, y).buffer(b, 12).difference(Point(x, y).buffer(a, 12))
    for s in (-1, 1):
        x, y = s*75, 60; D += [r(x, y, 16.6, 20.4), r(x, y, 11, 13.6), Point(x, y).buffer(8.4, 8).difference(Point(x, y).buffer(2.4, 2)), *[LineString([(x+8*math.cos(t), y+8*math.sin(t)), (x+17*math.cos(t), y+17*math.sin(t))]).buffer(1.1) for t in (math.pi/4+math.pi/2*i for i in range(4))]]
        for a, b, w, k in ((s*42, 68, 0 if s > 0 else 90, 1.5), (s*86, 26, 120, 1.5), (s*78, -52, 40, 1.9), (s*62, -74, 200, 1.9), (s*92, -34, 300, 1.3)): D.append(translate(scale(rotate(rol_181(k), w, origin=(0, 0)), s, 1, origin=(0, 0)), a, b))
        D += [LineString([(s*96, -84), (s*56, -52)]).buffer(1.6), LineString([(s*96, 84), (s*56, 46)]).buffer(1.4), Point(s*92, 78).buffer(3.4, 6)]
    D += [Polygon([(-2, -84), (2, -84), (3.4, -70), (0, -62), (-3.4, -70)])]; return unary_union(D).intersection(box(-96, -84, 96, 84)).buffer(.35).buffer(-.35).simplify(.12)


def kruisvulling(): return zaag(B_181, 'kruis', (1005.5, 509), 66, 72, s=.7, niveau=.6, om=1, op=1)


def steunvulling():
    """De uitgezaagde steun met een rad: het rad is uitgepast, de rest volgt de teekening."""
    s = zaag(B_181, 'steun', (1002, 690), 74, 200, licht=0, s=1., niveau=.33).buffer(1.1).buffer(-1.1).simplify(.15).intersection(box(-34, -101, 40, 100)); rad = Point(4, -70).buffer(29, 18).difference(Point(4, -70).buffer(21, 14)); T = [translate(rotate(Polygon([(-1.6, -20.6), (1.6, -20.6), (4.4, -11), (6.6, -9), (3, -4), (-3, -4), (-6.6, -9), (-4.4, -11)]), 45*i, origin=(0, 0)), 4, -70) for i in range(8)]; s = s.difference(Point(4, -70).buffer(28.6, 18)).union(rad).union(unary_union(T)).union(Point(4, -70).buffer(8)).difference(Point(4, -70).buffer(2.4, 6)).buffer(0); return s.intersection(box(-34, -101, 40, 100))


def sterwerk(h, x0, y0, x1, y1, u, b, knop=0., d=3., mat=HOUT, vol=1, open_=None):
    """Een vak met een kruis van twee halfhouts overkeepte schoren op driehoekige paneelen, met een gedraaiden knop in het hart."""
    m = ((x0+x1)/2, (y0+y1)/2); V = box(x0, y0, x1, y1); A = LineString([(x0-9, y0-9*(y1-y0)/(x1-x0)), (x1+9, y1+9*(y1-y0)/(x1-x0))]).buffer(b/2, cap_style=2).intersection(V); B = LineString([(x0-9, y1+9*(y1-y0)/(x1-x0)), (x1+9, y0-9*(y1-y0)/(x1-x0))]).buffer(b/2, cap_style=2).intersection(V)
    bk(h, A, u, u-d); [bk(h, q, u, u-d) for q in delen(B.difference(A.buffer(.1)))]
    if vol:
        bk(h, V if open_ is None else V.difference(open_), u-d-.4, u-d-1.6, NOTEN)
        for q in delen((V if open_ is None else V.difference(open_)).difference(A.union(B).buffer(b*.22, join_style=2))): w = q.buffer(-b*.24, join_style=2); w.area > 2 and [bk(h, w, u-d+.7, u-d-.5), bk(h, w.buffer(-b*.3, join_style=2), u-d+1.4, u-d+.6)]
    if knop: schijf(h, *m, [(knop, 0), (knop, .3*knop), (knop*.86, .42*knop), (knop*.74, .2*knop), (knop*.6, .3*knop), (knop*.3, .62*knop), (0, .7*knop)], u, mat)


# --- Fig. 2: het muziekgebouw -----------------------------------------------------------------
C_2 = (552.5, 935.)


def toren(g, u, vol=1):
    """Een vierkant torentje van bak- en natuursteen, met de as op uitsprong u."""
    c = 194.; W = lambda doe, r=26., H=(0, 90, 180, 270): wanden(g, c, r, doe, H if vol else (0,), u); R = lambda P, m=N: romp(g, c, 4, P, m, u=u)
    R([(33, 849.6), (33, 853), (30.4, 855), (29.6, 858), (27, 860.4), (26, 861.4), (26, 868.6), (28, 869.4), (28, 871.6), (26, 872.4), (26, 906), (28.4, 906.6), (28.4, 914), (31, 915.4), (35, 917.4), (35, 921), (31, 922.6), (30, 926), (27, 929), (26, 930.4), (26, 957.4), (30, 958), (30, 960.6), (28, 962), (27.4, 965), (26.4, 966), (26.4, 1087.6)])
    R([(31, 1087.6), (31, 1091.4), (29, 1092.4), (28.6, 1099), (27, 1100), (27, 1117.6), (30, 1120), (31, 1122.6), (35, 1123.4), (35, 1130), (31.6, 1131), (31, 1134), (29.6, 1135), (29.6, 1165.4), (32, 1167), (34, 1169.6), (34, 1180)])
    # lagen van baksteen en blokken natuursteen om en om
    for a, e in ((971.6, 981.6), (999.6, 1009.4), (1025.6, 1034.6), (1052.6, 1061.6), (1079.4, 1087.4)): n = 3; W(lambda h: [h.baksteen((-27, a+.2, 27, e-.2), n, 13.5, uit=.9, voeg=.6, diep=1)])
    W(lambda h: [bk(h, (-.4, y0+.6, .4, y1-.6), .35, -.2, MORTEL, klein=.1) for y0, y1 in ((982, 999), (1010, 1025), (1035, 1052), (1062, 1079))], 26.4)
    def attiek(h):
        for x0, x1 in ((-23.6, -12.4), (-7.4, 10), (14.4, 23.8)): rand_78(h, box(x0, 881, x1, 902.6), 1.7, 0, 1.4, N); bk(h, (x0+3.6, 884.6, x1-3.6, 899), .8, -.2, N)
        for x in (-11, 11.6): bk(h, (x-1.4, 872.4, x+1.4, 906), 1.2, -.3, N)
        h.tanden(-7, 10, 872.4, 879.4, 7, 1.4, 1, .55, N); [bk(h, (x-1, 907, x+1, 913.6), 1, -.3, N) for x in (-16, 0, 16)]
    W(attiek)
    def festoen(h): slinger(h, -18, 938, 18, 938, 8.4, 6.4, 0, N, 0); [bol(h, s*18.6, 945, 3, 8.4, hoog=2.4, uit=0, mat=N) for s in (-1, 1)]; [bol(h, s*18.6, 936.6, 2.4, 2.4, hoog=2.6, uit=0, mat=N) for s in (-1, 1)]; bol(h, 0, 951, 3, 3, hoog=2, uit=0, mat=N)
    W(festoen, 26., (0, 270, 90) if vol else (0,))
    # de ronde frontons: twee kruisende tonnen met een geprofileerden rand
    boog = lambda r, y=849.6: Polygon([(r*math.sin(t), 885.4-(r-37+52.6)*math.cos(t)) for t in (math.radians(-44+88*i/16) for i in range(17))]).intersection(box(-99, 0, 99, y))
    b0, b1, b2 = boog(37), boog(32), boog(27); W(lambda h: [bk(h, b0.difference(b1), 0, -34.4, N), bk(h, b1.difference(b2), -2, -34.4, N), bk(h, b2, -5, -34.4, N)], 34.4)
    v = Polygon([(-15, 833), (15, 833), (13, 829), (12.6, 824), (9, 821), (8, 817), (10, 813), (8, 809.4), (-8, 809.4), (-10, 813), (-8, 817), (-9, 821), (-12.6, 824), (-13, 829)]).buffer(.6); W(lambda h: bk(h, translate(v, 0, 2.6).difference(unary_union([Point(s*7.4, 828).buffer(2.6, 6) for s in (-1, 1)])), 2, -2, N), 0., (0, 90))
    hals(g, c, u, [(5, 834), (4.4, 822), (3, 811), (4, 808), (4, 804), (2.4, 801.6), (5.2, 798), (5.4, 795), (2.6, 791), (5.6, 786), (5, 782), (2.6, 778), (1.6, 768), (1, 740), (.4, 676)], STAAL)


def vleugel(g):
    """De linker vleugel: de borstwering, de gekoppelde stijlen, het fries en het zinken dak."""
    P = [(-14, 1119), (6, 1119), (6, 1122), (9, 1123), (9, 1130), (6, 1131), (5, 1134), (3, 1135), (3, 1165), (6, 1168), (6, 1180), (-14, 1180)]; balk(g, 221, 470, P, N); bk(g, (221, 1088, 472, 1092.4), 6, -4); bk(g, (221, 1115.6, 472, 1119), 5, -4); kr = kruisvulling()
    for x in (242, 277.5, 312, 346.6, 381.5, 416.5, 451.6):
        if x == 416.5: bk(g, (400, 1092, 433, 1116), 1, -2); [bk(g, (a, 1097, b, 1112), 2.4, .8) for a, b in ((404.4, 411), (413, 420), (422, 428.6))]; continue
        bk(g, (x-15.4, 1092, x+15.4, 1116), 0, -2, NOTEN); rand_78(g, box(x-15.4, 1093.4, x+15.4, 1115), 1.6, 0, 2.6); bk(g, leg(kr, x, 1104.2, .39, ky=.24), 1.6, 0, klein=.2)
    for x in (224.6, 259.6, 294.8, 329.4, 364, 399, 434.4, 469): bk(g, (x-1.9, 1092, x+1.9, 1116), 4, -3); bk(g, (x-2.6, 1102, x+2.6, 1105), 4.8, 3.8)
    # stijlen, regels en het fries
    for x0, x1 in ((224, 230), (254, 260), (396, 402.4), (431, 437.4)): paal(g, ((x0+x1)/2, 1088), ((x0+x1)/2, 934), x1-x0, 6, -6, 1.2); [bk(g, (x0-.8, y, x1+.8, y+2.6), 6.8, -6.4) for y in (950, 985, 1083)]
    bk(g, (222, 931.6, 437.6, 937), 7.4, -6); bk(g, (222, 966.4, 437.6, 971.4), 7.4, -6); balk(g, 221, 392, [(-8, 914), (17, 914), (18, 916), (18, 919), (15, 920), (13, 924), (9, 926), (8, 931.4), (-8, 931.4)], HOUT); g.tanden(224, 390, 926.4, 930, 34, 8, 2, .55, HOUT)
    for x in (226, 257, 294.8, 329.4, 364, 399): dwarsklos(g, x, 5, [(8, 921), (17, 921), (17, 925), (14, 927), (13, 931), (10, 935), (8, 936)])
    fr = kruisvulling()
    for x in (277.5, 312, 346.6, 381.5): bk(g, (x-15.4, 937, x+15.4, 966.4), 0, -2, NOTEN); rand_78(g, box(x-15.4, 937.6, x+15.4, 965.8), 1.6, 0, 3); sterwerk(g, x-13.4, 939.6, x+13.4, 963.8, 2.4, 1.8, 0, 1.6, vol=0); bk(g, leg(fr, x, 951.6, .37, ky=.3), 1.4, 0, klein=.2); schijf(g, x, 951.6, [(2.6, 0), (2.6, 1), (1.6, 2), (0, 2.2)], 2, HOUT)
    for x in (294.8, 329.4, 364): bk(g, (x-1.9, 937, x+1.9, 966.4), 5, -3)
    ko = zaag(B_181, 'kolom', (242, 1030), 31, 62, s=.35, niveau=.55, om=1, op=1, klein=.6, effen=.15).intersection(box(-13, -31, 13, 31))
    for x in (242, 416.7):
        for y0, y1 in ((937, 966.4), (971.4, 1001), (1059.4, 1088)): sterwerk(g, x-12, y0, x+12, y1, 4.4, 4.4, 2.4, 2.6)
        bk(g, (x-12, 1001, x+12, 1059.4), 0, -1.6, NOTEN); bk(g, leg(ko, x, 1030, .92, ky=.95), 2.4, 0, klein=.2)
        for y in (1001, 1059.4): bk(g, (x-12, y-1, x+12, y+1), 3, -1)
    # het hangende zaagwerk in de opening
    def half(h):
        st = steunvulling(); bk(h, leg(st, 260+.285*39, 983+.3*71, .285, ky=.3).intersection(box(260.2, 960, 299, 1050)), 2, -.6); w = vloei([(279, 985.6), (284, 984), (291, 981), (299, 979.4), (307, 981), (314, 985), (319, 990), (322, 996), (325, 999)], 3)
        v = Polygon([(262, 971.4), (326, 971.4), (326, 999), *w[::-1], (279, 976), (262, 976)]).buffer(0); b = Polygon([(302, 975), (323.4, 975), (323.4, 991), *vloei([(320, 986), (314, 980.6), (307, 977.4)], 3)]).buffer(-.7); bk(h, v.difference(b).difference(Point(272, 983).buffer(8)), 2, -.6); bk(h, LineString(w).buffer(.9), 2.8, 1.8)
    beide(g, 328.8, lambda: half(g)); bk(g, (324, 971.4, 334, 997), 5, -4); bk(g, (325.6, 973, 332.4, 995), 6, 4.8); gedraaid_(g, 329, .4, [(.2, 1014), (2, 1011), (4, 1007), (5, 1003), (3.4, 1000.6), (5.6, 998.6), (5.6, 996.4), (4, 996)])
    # het dak met roeven en den kam op de goot
    dak = lambda t: [(19, 914-t), (-150, 867-t), (-318, 914-t), (-318, 916.6-t), (-150, 869.6-t), (19, 916.6-t)]; balk(g, 221, 398, dak(0), LOOD)
    for x in (247.5, 273, 298.4, 323.8, 349.2, 374.6): balk(g, x-.8, x+.8, dak(1.8), LOOD)
    balk(g, 221, 398, [(-147, 865), (-153, 865), (-153, 869), (-147, 869)], LOOD)
    for i in range(10): bk(g, leg(KAM, 230+17.2*i, 914.4, .62), 17.6, 16)
    # de achterwand, de tusschenwand en de gaanderij opzij
    bk(g, (221, 916.6, 440, 1165), -288, -301, WIT); bk(g, (221, 1165.2, 440, 1180), -288, -304, N); bk(g, (222, 935, 426, 1118), -182, -186, WIT)
    bk(g, (221, 1118, 552.5, 1121), -5, -300, HOUT); O = [box(a, 971, a+46, 1088) for a in (52, 112, 172)]
    dwars_h(g, 217, lambda h: [bk(h, box(-250, 916.6, -36, 1180).difference(unary_union([scale(o, -1, 1, origin=(0, 0)) for o in O])), 4.4, -4.4, WIT)]); dwars_h(g, 171, lambda h: [bk(h, (-250, 1088, -36, 1180), 3, -3, N), bk(h, (-250, 916.6, -36, 935), 3, -3, HOUT), *[bk(h, (-a-3, 935, -a+3, 1088), 3, -3, HOUT) for a in (40, 95, 143, 191, 246)]])
    vloer_47(g, box(164, 36, 224, 250), 911, 916, 0, LOOD); vloer_47(g, box(168, 36, 216, 250), 1118, 1121, 0, HOUT)
    dwars_h(g, 429, lambda h: [bk(h, (-288, 935, -184, 1118), 2, -2, WIT), bk(h, (-184, 1088, -6, 1092), 3, -3), bk(h, (-184, 1115, -6, 1118), 3, -3), bk(h, (-184, 1092, -6, 1115), 1, -1), bk(h, (-288, 928, -6, 937), 3, -3), *[bk(h, (-a-3, 935, -a+3, 1118), 3, -3) for a in (70, 128, 184)]])


KAM = unary_union([Point(x, y).buffer(r, 6) for x, y, r in ((0, -14, 3.4), (-3.4, -10, 2.8), (3.4, -10, 2.8), (-9, -5, 2.6), (9, -5, 2.6))]+[LineString(vloei(p, 3)).buffer(1.3) for p in ([(0, -14), (0, -7), (0, 0)], [(-14, -.8), (-9, -2), (-5, -5), (-2, -7), (0, -4)], [(14, -.8), (9, -2), (5, -5), (2, -7), (0, -4)])]+[box(-14, -1.4, 14, .6)]).buffer(.3).buffer(-.3).simplify(.1)


def boog_2(g):
    """De linker helft van den grooten boog met radiale balken, vulpaneelen en den kam."""
    c = C_2; bk(g, sector(c, 115, 121.6, 90, 180, 24), 6, -6); bk(g, sector(c, 150, 156, 103, 180, 20), 6, -6); bk(g, sector(c, 121.8, 149.8, 104, 180, 20), -1, -3, NOTEN)
    g.lijst(cirkelboog(*c, 156, 180, 102), [(0, -4), (0, 2), (2.4, 2.4), (3, 5), (5.4, 5.4), (6, 9), (8.6, 9.6), (9.4, 13), (11.6, 14), (13.6, 14), (13.6, 11), (15.6, 11), (15.6, -4)], 0, 0, HOUT, 5); K = boogvulling()
    for a in range(16): t = 178-4.72*a; bk(g, leg(KAM, c[0]+171*math.cos(math.radians(t)), c[1]-171*math.sin(math.radians(t)), .56, 90-t), 9, 7, klein=.3)
    for a in range(30): t = 179-2.55*a; bk(g, sector(c, 157, 160, t-.6, t+.6, 1), 5, 2, klein=.3)
    H = (180, 159, 139.4, 120, 104)
    for t in H[1:4]:
        x, y = c[0]+130*math.cos(math.radians(t)), c[1]-130*math.sin(math.radians(t)); q = lambda r: (c[0]+r*math.cos(math.radians(t)), c[1]-r*math.sin(math.radians(t))); paal(g, q(156), q(107), 6.4, 8.6, -5, 1); liggend(g, *q(107), 2, 270-t, [(3.6, 0), (3.6, 1.6), (2, 2.6), (3.4, 5), (3.4, 7), (1.8, 8.4), (2.2, 10), (.2, 12)])
    for i, (a, e) in enumerate(zip(H, H[1:])):
        s = [2.2 if i else .9, 2.2 if i < 3 else 1.6]; V = sector(c, 122.4, 149.2, a-s[0], e+s[1], 6); m = math.radians((a-s[0]+e+s[1])/2); b = math.radians(a-e-s[0]-s[1])*136
        rand_78(g, V, 1.7, -1, 5); rand_78(g, V.buffer(-3, join_style=2), 1.2, -1, 2.6); bk(g, leg(K, c[0]+136*math.cos(m), c[1]-136*math.sin(m), .26, -math.degrees(m), ky=min(.3, (b-9)/88)).intersection(V.buffer(-4, join_style=2)), 1.4, -1.2, klein=.2)


def kroon_2(g):
    """Het middenvak boven den boog met kroonlijst, wangen en een lier."""
    c = 552.5; K = kroonvulling(); bk(g, (513, 741, 592, 748), 9, -8); bk(g, (520, 748, 585, 812), 0, -3, NOTEN); rand_78(g, box(520, 748, 585, 806), 1.8, 0, 4); rand_78(g, box(523, 751, 582, 805), 1.4, 0, 2); bk(g, leg(K, c, 781, .29), 1.8, 0, klein=.2)
    def half(h):
        paal(h, (517, 846), (517, 741), 7, 10, -8, 1.2); [bk(h, (513-.8, y, 521.8, y+3), 11, 0) for y in (775, 800, 832)]; hals(h, 517, 2, [(.2, 858), (2, 855), (4, 851.6), (2.4, 849.6), (5, 847.6), (5, 844), (4, 843)], HOUT)
        W = Polygon([(513, 741), (508.6, 741), *vloei([(507, 744), (504.4, 748), (507, 752), (509.4, 757), (507, 762), (501, 766), (497, 770)], 3), (513, 765)]).buffer(0); bk(h, W, 6, -8); bk(h, Point(506.6, 748).buffer(2.6, 8), 7.4, 5)
        bk(h, Polygon([(538, 817), *vloei([(534, 820), (531, 824), (535, 827), (541, 824), (546, 827), (549, 833), (552.5, 836)], 3), (552.5, 814)]).buffer(0).difference(Point(537, 822.6).buffer(1.5, 6)), 3, 0)
    beide(g, c, lambda: half(g)); balk(g, 508.6, 596.4, [(-9, 723.4), (12, 723.4), (12, 726.4), (9, 727), (9, 739), (10, 741), (-9, 741)], HOUT); bk(g, (519, 728, 586, 733.4), 10.4, 8); rand_78(g, box(521, 729, 584, 732.6), .8, 10.4, 1)
    L = zaag(B_181, 'lier', (552.5, 706), 96, 50, licht=0, s=.4, niveau=.5, om=1, klein=.6, effen=.15).intersection(box(-60, -26, 60, 18.4)); vol = unary_union([Polygon(d.exterior) for d in delen(L.buffer(.25))]).buffer(-.25)
    snaar = [box(x-.7, -18, x+.7, 5) for x in (-4.4, 0, 4.4)]; open_ = Polygon([(-7.4, -14), (7.4, -14), (7, -6), (8.6, 2), (10, 9), (8, 12.6), (6, 12), (8.6, 5), (-8.6, 5), (-6, 12), (-8, 12.6), (-10, 9), (-8.6, 2), (-7, -6)]).difference(unary_union(snaar)); vol = vol.difference(open_)
    bk(g, leg(vol, c, 706), 6, 1); W = [Polygon(i) for d in delen(L) for i in d.interiors]; [bk(g, leg(w.buffer(-.1), c, 706), 7.4, 5.6, klein=.4) for w in W if w.area > .8 and w.centroid.distance(open_) > .4]; [bk(g, leg(s, c, 706), 4.6, 3.2) for s in snaar]


def ruim_2(g):
    """Wat achter den boog ligt: het gewelf met zijn zinken dak, de halfronde nis met ribben en het voorplein voor den dirigent."""
    c = C_2; T = lambda r0, r1, d0, d1, m: g.zet(m, 4, [round(v, 1) for x, y in cirkelboog(*c, r0, 180, 0) for v in (x, g.H-y)], 0, [0, d0, r1-r0, d0, r1-r0, d1, 0, d1])
    T(160, 165, 6, 300, LOOD); T(121.8, 125, 8, 299, HOUT); bk(g, sector(c, 122, 160, 0, 180, 30), -296, -304, WIT); R = 122.; F = [math.radians(a) for a in range(0, 88, 8)]+[math.radians(88)]
    schil = lambda r, d: [(r*math.cos(f)-R, 300+r*math.sin(f)+d) for f in F]; [g.zet(m, 4, [round(v, 1) for x, y in cirkelboog(*c, R, 180, 0) for v in (x, g.H-y)], 0, [round(v, 2) for q in schil(a, 0)+schil(e, 0)[::-1] for v in q]) for a, e, m in ((R, R+3, WIT), (R+3.2, R+7, LOOD))]
    w = [(c[0]+R*math.cos(math.radians(a)), 300+R*math.sin(math.radians(a))) for a in range(0, 181, 9)]; rondgang(g, w, [(0, 935), (0, 1118)], WIT, 4); w2 = [(c[0]+126.4*math.cos(math.radians(a)), 300+126.4*math.sin(math.radians(a))) for a in range(0, 181, 9)]; rondgang(g, w2, [(0, 929), (0, 1165)], WIT, 11); rondgang(g, w2, [(2, 1165.2), (2, 1180)], N, 16)
    [rondgang(g, k, [(5, 929), (5, 932), (3, 934), (3, 938), (1.6, 940), (1.6, 946), (.1, 948)], HOUT, 2) for k in (w[:8], w[13:])]
    for t in (45, 90, 135):
        s, k = math.sin(math.radians(t)), math.cos(math.radians(t)); m = [round(v, 5) for v in (k, 0, -s, c[0], 0, 1, 0, 0, s, 0, k, g.H-c[1])]; q = Bouw(); q.X = 9e3; h = Gevel(q, 0.); B = [((R+1)*math.cos(f), (R+1)*math.sin(f)) for f in F if 20 < math.degrees(f) or 1]
        P = Polygon([(a, b) for a, b in B if a > 42]+[(a*.955, b*.955) for a, b in B[::-1] if a > 42]); q.zet(HOUT, 2, -3.4, 3.4, [round(v, 2) for a, b in list(P.exterior.coords)[:-1] for v in (a, 300+b)]) if hasattr(q, 'zet') else h.zet(HOUT, 2, -3.4, 3.4, [round(v, 2) for a, b in list(P.exterior.coords)[:-1] for v in (a, 300+b)]); g.b.d.append({'g': q.d, 'm': m})
    # het nisvenster in het hart der ronding
    N_ = lambda r, y: unary_union([Point(*c).buffer(r, 16).intersection(box(0, 0, 9e3, c[1])), box(c[0]-r, c[1]-.1, c[0]+r, y)]); bk(g, N_(43, 1021).difference(N_(37, 1021)), -404, -416, HOUT); bk(g, N_(39, 1021).difference(N_(34, 1021)), -407, -416, HOUT); bk(g, N_(35, 1021), -411, -416, WIT); bk(g, (512, 1020, 593, 1026), -396, -416, HOUT); [bk(g, (a, 1026, a+9, 1031), -400, -416, HOUT) for a in (518, 578)]
    # de borstwering in het midden, het podium en de lessenaar
    P = [(-12, 1119), (4, 1119), (4, 1122), (7, 1123), (7, 1130), (4, 1131), (3, 1134), (1, 1135), (1, 1165), (4, 1168), (4, 1180), (-12, 1180)]; balk(g, 492, 613, P, N); bk(g, (492, 1088, 613, 1092), 4, -10, N); bk(g, (492, 1092, 613, 1119), 1, -8, N); bk(g, (492, 1096, 613, 1098), 2, 0, N)
    balk(g, 527, 578, [(-14, 1092), (6, 1092), (6, 1118), (9, 1121), (12, 1123), (12, 1130), (8, 1132), (6, 1135), (6, 1165), (9, 1168), (9, 1180), (-14, 1180)], N); bk(g, (525, 1088, 580, 1092.2), 10, -12, N); bk(g, (491, 1088, 614, 1121), -12, -92, HOUT)
    L = Polygon([(527, 1088), *vloei([(527.4, 1084), (530, 1081.6), (533.4, 1083), (536, 1080), (538, 1076)], 3), (538, 1072), (536, 1070.6), (536, 1069.4), (569, 1069.4), (569, 1070.6), (567, 1072), (567, 1076), *vloei([(569, 1080), (571.6, 1083), (575, 1081.6), (577.6, 1084), (578, 1088)], 3)]).buffer(0); bk(g, L.difference(unary_union([Point(c[0]+s*k, 1080).buffer(2.6, 7) for s in (-1, 1) for k in (4.4, 11)])), 3, -3); bk(g, (535, 1067, 570, 1070), 4, -14)
    for s in (0, 1):
        X = (lambda x: x) if not s else (lambda x: 1105-x)
        for i in range(5): a, e = sorted((X(424+13*i), X(437+13*i))); vloer_47(g, box(a, 14, e, 72), 1118-5.6*(i+1), 1119, 0, HOUT)


def gewas(g, x, y, u, k=1., n=9):
    """Een zeer eenvoudige plant: een bosje bladen dat over den rand hangt."""
    straal(g, x, lambda h: [steel(h, vloei([(1, y), (4*k, y-8*k), (10*k, y-11*k), (17*k, y-5*k), (20*k, y+2*k)], 3), 1.1*k, .2*k, 0, 1, GR), bol(h, 10*k, y-11*k, 2*k, 5*k, draai=95, hoog=1.4, uit=0, mat=GR), bol(h, 18*k, y-2*k, 1.8*k, 5*k, draai=150, hoog=1.4, uit=0, mat=GR)], tuple(360/n*i for i in range(n)), u)
    straal(g, x, lambda h: [steel(h, vloei([(0, y), (2*k, y-9*k), (7*k, y-17*k)], 3), 1*k, .2*k, 0, 1, GR), bol(h, 5*k, y-13*k, 1.8*k, 6*k, draai=30, hoog=1.4, uit=0, mat=GR)], tuple(360/7*i+20 for i in range(7)), u)


def poer_2(g):
    romp(g, 482.6, 4, [(13.6, 1061.6), (13.6, 1064), (12, 1066), (10.6, 1069), (9.6, 1070), (9.6, 1073.6), (10.6, 1074), (10.6, 1076), (9.6, 1077), (9.6, 1118), (11, 1119), (14.6, 1123), (14.6, 1129.4), (11.8, 1132), (11.2, 1135), (11.2, 1165), (14.6, 1169), (14.6, 1180)], N, u=8.)
    hals(g, 482.6, 8, [(7, 1062), (7, 1059), (3, 1056.6), (2.2, 1053), (3, 1051), (8, 1048), (10.6, 1044), (10.4, 1041), (12, 1039), (11, 1037.6), (4, 1038)], N); gewas(g, 482.6, 1039, 8)


def fig_2(g):
    def links(): toren(g, -10.); toren(g, -281., 0); vleugel(g); boog_2(g); poer_2(g); hals(g, 328.6, 0, [(5, 1088), (4, 1084), (2, 1081), (6, 1077), (7, 1073), (8.4, 1071), (7.6, 1070), (3, 1070)], N); gewas(g, 328.6, 1070, 0, .72, 7)
    beide(g, C_2[0], links); kroon_2(g); ruim_2(g); vloer_47(g, box(140, -40, 965, 440), 1180, 1184, 0, N)


# --- Fig. 2a: de aansluiting van boog, stijlen en fries --------------------------------------
def fig_2a(g):
    c = (463., 455.); A = 30.2; bk(g, (831, 466, 963, 577), -7, -12, NOTEN)
    # de stijlen met groeven en afgeschuinde kanten
    for x0, x1, y1 in ((831, 853.4, 730), (940.6, 963, 780)):
        bk(g, (x0, 466, x1, y1), 9, -12); [bk(g, (x0+a, 466, x0+e, y1-3), 11, 9) for a, e in ((0, 6.4), (8.4, 14), (16, 22.4))]
        for y in (509, 567): schijf(g, x0+4, y, [(3.2, 0), (3.2, 1), (1.6, 2.2), (0, 2.4)], 11, HOUT); schijf(g, x1-4, y, [(3.2, 0), (3.2, 1), (1.6, 2.2), (0, 2.4)], 11, HOUT)
        for y0, y1_ in ((466, 476), (544, 588), (654, 680)): bk(g, (x0, y0, x1, y1_), 12.4, 9)
    bk(g, (963.4, 466, 968.6, 790), 4, -12); bk(g, (957, 780, 962, 815), 4, -12)
    # de regels
    for v, u in (((829, 443, 975, 466), 14), ((853.6, 553, 940.4, 576), 11), ((963.4, 553, 1034, 577), 11), ((975, 449, 1038, 463), 11)): bk(g, v, u, -12); x0, y0, x1, y1 = v; [bk(g, (x0, y, x1, y+1.6), u+1, u) for y in (y0+(y1-y0)*.33, y0+(y1-y0)*.66)]
    for x0, x1, y in ((862, 893, 460.6), (900, 931, 460.6), (862, 893, 553.4), (900, 931, 553.4), (862, 893, 573), (900, 931, 573), (978, 1002, 573), (1008, 1033, 573)): bk(g, (x0, y, x1, y+3.4), 15.4, 10); schijf(g, 897, y+1.6, [(4, 0), (4, 1.4), (2, 3), (0, 3.2)], 14, HOUT)
    liggend(g, 831, 455, 1, 270, [(12, 0), (13, 3), (9, 5), (9.4, 8), (6, 11), (10, 15), (12, 20), (10.6, 26), (6, 29), (4, 32), (6, 34), (15, 35.4), (15, 41.6), (6, 43), (8.4, 47), (7, 51), (3, 54), (4.4, 58), (3, 62), (.3, 64)])
    bk(g, (811, 555, 830.6, 577), 11, -10); bk(g, (814, 558, 828, 574), 12.4, 11); liggend(g, 811, 566, 1, 270, [(8, 0), (6, 2), (5, 4), (9, 7), (11.4, 11), (10, 16), (5, 19), (3, 21), (.3, 24)])
    # de kruisen met een bol in een ring
    for y0, y1 in ((466, 553), (576, 668)): sterwerk(g, 853.6, y0+.2, 940.4, y1-.2, 6, 14, 0, 7, open_=None if y0 < 500 else Polygon([(853, 669), (897, 622), (941, 669)]))
    for y in (509, 621):
        kring(g, 897, y, 13, [(0, 0), (0, 3), (1, 4.4), (2.4, 4.4), (3.6, 2), (3.6, 0)], 6, HOUT, 8); g.knop(897, y, 9.4, [(0, 0), (.4, 3), (1.6, 5.6), (3.6, 8), (6.4, 9.6), (9.4, 10)], 6, HOUT)
        for a, r in ((0, 19), (90, 19), (180, 19), (270, 19)): t = math.radians(a); x, z = 897+r*math.cos(t), y+r*math.sin(t); piramide(g, leg(box(-5, -5, 5, 5), x, z, 1, 45), 2.4, 3.4, HOUT)
    for x in (866.4, 927.6): schijf(g, x, 621, [(6.4, 0), (6.4, 2), (4.4, 4), (0, 4.6)], -2, HOUT)
    schijf(g, 897, 590, [(5.4, 0), (5.4, 2), (3.4, 4), (0, 4.6)], -2, HOUT)
    # de uitgezaagde vulling onder het laatste kruis
    v = zaag(B_181, 'vulling', (897, 690), 88, 100, licht=0, s=.8, niveau=.35, om=1).intersection(box(-44, -46, 44, 34.6)); bk(g, leg(v, 897, 690).intersection(Polygon([(853.6, 668), (858, 668), (897, 634), (936, 668), (940.4, 668), (940.4, 725), (853.6, 725)])), -2, -7); [bk(g, w, -2, -7) for w in (box(853.6, 725, 863, 740), box(930.6, 725, 940.4, 746))]
    # het fries rechts, met een vulling van zaagwerk
    bk(g, (969, 470, 1038, 548), -2, -10, NOTEN); k = box(963, 440, 1040, 600); bk(g, box(969, 471, 1038, 547).difference(box(972, 474, 1060, 544)), 6, -2); bk(g, box(972.2, 474.2, 1038, 543.8).difference(box(973.8, 475.8, 1060, 542.2)), 3, -2); bk(g, leg(kruisvulling(), 1005.5, 509, 1, 0, .94), 2.4, -2); schijf(g, 1005.5, 509, [(9, 0), (9, 1.6), (6, 2.6), (3.4, 1), (0, 1)], 2.4, HOUT)
    # de uitgezaagde steun met het rad
    s = steunvulling()
    bk(g, leg(s, 1002, 690).intersection(box(968.8, 588, 1041, 790)), 1, -5); bk(g, (969, 577.4, 1034, 590), 6, -8); kring(g, 1006, 620, 28, [(0, 0), (0, 1.6), (2, 2.4), (5, 2.4), (6.6, 1.4), (6.6, 0)], 1, HOUT, 4)
    # de boog: twee ribben, het vulpaneel en de profielen aan de buitenzijde
    bk(g, sector(c, 368, 388, 1.6, A, 10), 10, -12); [bk(g, sector(c, a, e, 1.6, A, 10), 12, 10) for a, e in ((368.4, 373), (375, 381), (383, 387.6))]; bk(g, sector(c, 478, 496, 1.6, A, 10), 10, -12); [bk(g, sector(c, a, e, 1.6, A, 10), 12, 10) for a, e in ((478.4, 484), (486, 490), (492, 495.6))]; bk(g, sector(c, 387, 479, 1.6, A, 10), -6, -11, NOTEN)
    t = 17.7; q = lambda r: (c[0]+r*math.cos(math.radians(t)), c[1]-r*math.sin(math.radians(t))); paal(g, q(482), q(352), 20, 15, -10, 3); [bk(g, LineString([(q(484)[0]+a*math.sin(math.radians(t)), q(484)[1]+a*math.cos(math.radians(t))), (q(355)[0]+a*math.sin(math.radians(t)), q(355)[1]+a*math.cos(math.radians(t)))]).buffer(1.2, cap_style=2), 16, 14) for a in (-4, 0, 4)]
    liggend(g, *q(353), 2, 270-t, [(9.6, 0), (9.6, 2), (6, 4), (5, 7), (10, 10), (11, 15), (9, 19), (4, 21), (2.4, 24), (.3, 27)]); K = boogvulling()
    for a0, a1 in ((3.2, 15.8), (19.6, A+12)):
        S = lambda d: sector(c, 390+d, 476-d, a0+math.degrees(d/432), a1-math.degrees(d/432), 8).intersection(sector(c, 300, 600, 0, A, 8)); m = math.radians((a0+min(a1, a0+12.6))/2)
        rand_78(g, S(0), 5, -6, 13); rand_78(g, S(6), 4, -6, 9); rand_78(g, S(11), 3, -6, 5); bk(g, leg(K, c[0]+433*math.cos(m), c[1]-433*math.sin(m), .94, -math.degrees(m), ky=.86).intersection(S(13)), -1, -6)
    F = lambda a, e, u, d=-12: bk(g, sector(c, a, e, 1.9, A, 10), u, d); F(496.4, 503, -2); F(503, 512, 1); F(512, 516, 5); F(516, 521, 9); F(521, 525, 12); F(525, 531, 15)
    for i in range(15): t = 3+1.86*i; bk(g, sector(c, 503.6, 511.4, t-.55, t+.55, 1), 6, 1)
    kam = zaag(B_181, 'kam', (985, 320), 114, 226, licht=0, s=1.1, niveau=.3).buffer(1.4).buffer(-1.4); kam = leg(unary_union([Polygon(d.exterior) for d in delen(kam)]), 985, 320).intersection(sector(c, 529, 640, 0, A, 14)).intersection(box(900, 206, 1036, 421)); [bk(g, d.simplify(.15), 9, 5) for d in delen(kam) if d.area > 60]
    # de kroonlijst rechts, die tegen den boog doodloopt
    for y0, y1, u in ((420, 425, 20), (425, 430, 18), (430, 432, 15), (432, 442, 8), (442, 446, 12), (446, 449, 9), (463.4, 470, 6)): bk(g, box(978, y0, 1037, y1).difference(sector(c, 300, 531, 0, 30)) if y0 < 449 else (975, y0, 1037, y1), u, -12)
    [bk(g, (994+7.4*i, 433, 998+7.4*i, 441), 13, 8) for i in range(6)]; bk(g, (961, 431, 980, 449), 12, -12); bk(g, (984, 436, 990, 449), 16, 0); dwarsklos(g, 1005.6, 8, [(10, 444), (18, 444), (18, 449), (15, 452), (14, 459), (11, 463)])


# --- Fig. 2b: de doorsnede over de goot en het vakwerk ----------------------------------------
def fig_2b(g):
    D = 74.; S = lambda P, d=D, m=HOUT: snij(g, Polygon(P).buffer(0) if not hasattr(P, 'area') else P, d, m, KOPS); Z = lambda P, u, d, m=HOUT: bk(g, Polygon(P).buffer(0) if not hasattr(P, 'area') else P, u, -d, m)
    golf = [(160, 1377), (170, 1379), (180, 1377), (190, 1380), (198, 1377), (205, 1373)]; breuk = Polygon([*golf, *[(x, y+5) for x, y in golf[::-1]]])
    # het beschot, de staande planken van de borstwering en het zink
    S([(110, 1233), (253, 1275), (253, 1285), (256, 1286), (107, 1242)]); S([(257, 1188), (261.4, 1188), (261.4, 1284), (257, 1284)]); S([(252, 1230), (256.7, 1230), (256.7, 1277), (252, 1275.6)]); S(Polygon([(261.7, 1272), *vloei([(268, 1272), (274, 1275), (275.4, 1280), (272, 1284)], 4), (269, 1288), (261.7, 1288)])); S([(206, 1299.6), (257, 1286.4), (257, 1290), (206, 1305)])
    z = [(252, 1230), *vloei([(250.6, 1240), (248, 1250), (241, 1260), (232, 1264.6), (220, 1263)], 4), (150, 1243)]; bk(g, LineString(z).buffer(.8, cap_style=2), 0, -D, LOOD)
    # de spar, die achter de snede doorloopt met een geprofileerden kop
    spar = Polygon([(100, 1240.6), (256, 1286.6), (264, 1290), (262, 1297), (264.6, 1303), (263, 1315.4), *vloei([(256, 1313), (250, 1308), (247, 1303.6), (243, 1306), (240.4, 1308.4)], 3), *vloei([(236, 1307), (232, 1302), (227, 1302), (223, 1305)], 3), (214, 1303), (163, 1289.6), (86, 1267.6), (93, 1258), (97, 1248)]); spar = spar.difference(box(148, 1240, 177.4, 1340)).difference(box(177, 1289, 206, 1340)); Z(spar, -9, 23); Z(spar, -51, 65)
    # de gording met lijstwerk, de balk en de staande plank
    S(Polygon([(148.6, 1254), (163.4, 1258.4), (163.4, 1287.6), (158, 1286), *vloei([(158, 1280), (154, 1277), (152, 1272), (154, 1267), (150, 1264), (150, 1258)], 3)])); S([(163.8, 1258.6), (177, 1262.4), (177, 1334.6), (170, 1334.6), (170, 1297), (166, 1293), (163.8, 1288)]); S(Polygon([(177.4, 1289.6), (192, 1289.6), (192, 1300), (205, 1300), (205, 1326), (195.6, 1327), (195.6, 1334.6), (177.4, 1334.6)])); S(Polygon([(205.4, 1301), (217, 1301), *vloei([(217, 1307), (212, 1310), (210, 1314)], 3), (205.4, 1314)]))
    # de paneelen: drie dunne planken achter elkaar met lijstjes, en de stijl in het gezicht
    P = [(171.6, 175.6), (176, 179.6), (180, 184)]
    for y0, y1 in ((1335, 1414), (1441.4, 1478)):
        for a, e in P: S(box(a, y0, e, y1).difference(breuk))
    for V in (Polygon([(165, 1335), (171.2, 1335), (171.2, 1344), (168, 1342)]), Polygon([(184.4, 1335), (194, 1335), (190, 1341), (184.4, 1344)]), Polygon([(184.4, 1414), (192, 1414), (188, 1408), (184.4, 1405)]), Polygon([(184.4, 1441.6), (194, 1441.6), (190, 1448), (184.4, 1451)])): S(V)
    Z(box(163.4, 1290, 204.6, 1478).difference(breuk), -30, 52); [Z(box(a, 1336, e, 1478).difference(breuk).difference(box(150, 1404, 210, 1450)), -28, 31) for a, e in ((164, 169), (196, 199), (201, 204))]
    # de onderregel met een ronden druiplijst
    S(Polygon([(162, 1417), *vloei([(163, 1411), (168, 1407), (170, 1403.6)], 3), (171.2, 1403.6), (171.2, 1413), (176, 1414), (176, 1447), (167, 1450), (162, 1441), (162, 1434.6), *[(162-7*math.sin(t), 1427.6+7*math.cos(t)) for t in (math.pi*i/12 for i in range(13))]])); S(Polygon([(176.4, 1414.4), (195, 1414.4), (195, 1422), (203.6, 1422), (203.6, 1433), (195, 1434), (195, 1441), (176.4, 1441)]))


# --- Fig. 2c: de platte grond van het muziekgebouw --------------------------------------------
def fig_2c(g):
    M = 549.5; z, h = 3., 17.; W = lambda v, H=h, m=WIT, k=LEI: [bk(g, v, z+H, 0, m, klein=.1), bk(g, v, z+H+.5, z+H, k, klein=.1)] if v.area > .1 else 0; vl = box
    def links():
        t = unary_union([vl(355, 1417, 387, 1449).difference(vl(362, 1424, 380.4, 1441)), vl(357, 1288, 388, 1319).difference(vl(363.6, 1295, 381, 1311.6))]).difference(vl(381, 1427, 387.4, 1438)).difference(vl(366.6, 1313, 377, 1318)); W(t); W(vl(388, 1294, 497, 1300)); W(vl(388, 1350, 487, 1353.4)); W(unary_union([vl(381, y, 388, y+7) for y in (1319, 1348, 1379.6, 1410)]))
        for y0, y1 in ((1326, 1348), (1355, 1379.6), (1386.6, 1410)): W(vl(381, y0, 383, y1).union(vl(386, y0, 388, y1)), 7, WIT, N); bk(g, vl(383, y0, 386, y1), z+4, 0, N)
        for y0, y1 in ((1322, 1352), (1355, 1383), (1386, 1415)): bk(g, vl(357.6, y0, 361, y1), z+7, 0, N); W(vl(357, y1-.2, 361.6, y1+3), 13)
        W(vl(487, 1300, 490, 1351), 17); bk(g, vl(487, 1353.4, 490, 1402), z+7, 0, HOUT); W(vl(486.4, 1402, 490.6, 1407), 17, HOUT, KOPS); W(vl(486.6, 1436, 490.4, 1444), 17, HOUT, KOPS)
        bk(g, vl(388, 1440, 512, 1443), z+7, 0, HOUT); [W(vl(x-2, 1439.4, x+2, 1443.6), 17, HOUT, KOPS) for x in (407, 469)]; W(vl(511.6, 1440.4, 519, 1448.6), 9, N, N)
        for i in range(6): bk(g, vl(490.6+5.4*i, 1409.6, 495.8+5.4*i, 1437), z+.9*(i+1), 0, HOUT)
        bk(g, vl(487, 1405, 518, 1409.4), z+5, 0, N); W(vl(517.6, 1395, 520, 1440), 8, N, N); W(vl(519, 1395, 539, 1397.4), 8, N, N)
        bk(g, vl(355, 1288, 388, 1449).buffer(1.6, join_style=2), z-1.4, 0, N); bk(g, vl(357, 1290, 386, 1447), z, z-1.4, HOUT)
    beide(g, M, links); c = (M, 1294.); bk(g, vl(389.7, 1292.4, 709.3, 1444.6), z-1.4, 0, N); bk(g, vl(386.2, 1294.2, 712.8, 1441), z, z-1.4, HOUT); W(sector(c, 57.6, 63.4, 0, 180, 40)); bk(g, sector(c, 0, 58, 0, 180, 40), z, 0, HOUT); bk(g, sector(c, 57, 65, 2, 178, 40), z-1.4, 0, N); W(sector((M, 1397.), 8.6, 11, 180, 360, 16), 8, N, N)
    bk(g, vl(520, 1397.6, 579, 1440).difference(Point(M, 1397).buffer(11, 12)), z+5.4, 0, HOUT); bk(g, vl(519, 1438, 580, 1448), z+8, 0, N); [bk(g, vl(519, y, 580, y+1), z+8.6, z+8, N) for y in (1438, 1443, 1447.4)]


# --- Fig. 2d: het kroonvak boven den boog -----------------------------------------------------
def fig_2d(g):
    c = 893.5; boog = lambda y, d: [(x, y+d*((x-c)/108)**2) for x in np.linspace(770, 1017, 25)]; bk(g, (786, 1240, 1002, 1452), -8, -13, NOTEN)
    bk(g, box(760, 1221, 1027.4, 1310).difference(box(766, 1227, 1021.6, 1400)), 8, -12); bk(g, box(762, 1310, 1025.4, 1445).difference(box(766, 1227, 1021.6, 1500)), 4, -12); bk(g, (766.4, 1227, 1021, 1241), 11, -12); [bk(g, (786, y, 1001, y+1.8), 12, 11) for y in (1230.6, 1235.4)]
    for s in (0, 1):
        X = (lambda a, e: (a, e)) if not s else (lambda a, e: (2*c-e, 2*c-a)); x0, x1 = X(766.4, 785.6); bk(g, (x0, 1227, x1, 1346), 14, -12); [bk(g, (*[X(a, e) for a, e in (p,)][0][:1], 1228, X(*p)[1], 1345), 15.4, 14) for p in ((768, 773), (775, 779), (781, 784.4))]
        bk(g, (x0, 1346, x1, 1480), 9, -12)
        for y0, y1, u, k in ((1346, 1352, 17, 0), (1353, 1357, 14, 0), (1368, 1378, 15, 1.6), (1386, 1401, 16, 1.6), (1405, 1414, 15, 1.6), (1423, 1433, 15, 1.6), (1435, 1478, 13, 2.4)): bk(g, (x0+k, y0, x1-k, y1), u, 8)
        x0, x1 = X(740, 764); h = Polygon([(x0, 1310), (x1, 1310), (x1, 1352), (x0, 1352)])
        for p, u in (([(748, 1310), (766, 1305), (766, 1312), (748, 1318)], 6), ([(746, 1318), (766, 1313), (766, 1334), (752, 1338)], 1), ([(746, 1345), (766, 1334), (766, 1352), (748, 1358)], 8), ([(746, 1450), (766, 1444), (766, 1470), (740, 1474)], 8)): bk(g, Polygon([(a if not s else 2*c-a, b) for a, b in p]), u, -12)
    # de gebogen onderregel, die op den boog doorloopt
    b0, b1, b2 = boog(1424, 18), boog(1446, 20), boog(1452, 18); V = box(785.8, 1300, 1001.4, 1500); bk(g, Polygon([*b0, *b1[::-1]]).intersection(V), 11, -12); [bk(g, LineString(boog(y, 19)).buffer(.9, cap_style=2).intersection(V), 12, 11) for y in (1429, 1434, 1439)]; bk(g, Polygon([*b1, *b2[::-1]]).buffer(.1).intersection(V), 3, -12); schijf(g, c, 1447.6, [(4.4, 0), (4.4, 2), (2.6, 4), (0, 4.6)], 9, HOUT)
    # de sponning om het vak met tandlijst, en de vulling
    F = box(786, 1241, 1001, 1436).difference(Polygon([*boog(1423, 18), (1030, 1600), (760, 1600)])); rand_78(g, F, 5.4, -8, 13); rand_78(g, F.buffer(-6, join_style=2), 4, -8, 8); g.tanden(797, 990, 1254.6, 1259, 38, -1, 2.4, .6, HOUT); bk(g, (888, 1241, 899, 1246), 13, 0)
    K = leg(kroonvulling(), c, 1341, 1, ky=.98).intersection(F.buffer(-9, join_style=2)); bk(g, K, -2.6, -8.2); g.knop(c, 1341, 13, [(0, 0), (0, 2), (2, 3.4), (4.6, 3), (6, 1), (8, 2), (10.4, 4), (13, 4.6)], -2.6, HOUT)
    for s in (-1, 1): schijf(g, c+s*75, 1341+58.8, [(8, 0), (8, 1.6), (5, 2.6), (3, 1), (0, 1)], -2.6, HOUT)


@blad(B_181, 'Muziektenten', (-26, 14), 1588)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1a, fig_1b, fig_1c, fig_2, fig_2a, fig_2b, fig_2c, fig_2d): f(g)
