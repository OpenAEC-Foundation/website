"""Gugel, plaat IV.51: wijnhuis en laiterie. Een houten wijnhuis met een spits torendak tussen twee vleugels met veranda's, en een melkhuisje
met een open loggia onder een vlakke topgevel; van allebei staat de plattegrond erbij. De huizen zijn rondom gebouwd.

De hulpfuncties bovenaan (banden om een blok, ruig metselwerk, plat snijwerk uit de foto, hekken, vakwerkwanden) dienen ook voor de volgende platen."""
import random
from shapely.affinity import translate as schuif_
from i_59_verschillende_vloeren import *
from i_06_bekleedingen import vloei as vloei_6
from i_12_dakvensters import opvlak, leien, hals, bal, waaierblad
from i_45_erkers import op_vlak as wandvlak
from i_47_torendaken import leidak, dakrib, straal, stok, wanden, romp, los_kopie, ringlijst, vloer_47
from i_85_schoorsteenen import romp as romp_85
from i_161_tuinhuis import bk, lig, dwars_h, paal, houtnet, stenen_h, vakwand, venster_h, dakschild, veer_h, trap_h, kruisblad
from i_158_woon_en_tuinhuis import delen_h
from smeed import lijnwerk
from plan import plan as grond_plan, recht, wentel, bordes, VLOER_

B_189 = '223L'


# --- Hulpen voor kleine houten gebouwen --------------------------------------------------------
def band(g, V, P, mat=HOUT, zak=3.):
    """Een lijst langs de wanden V = [(x, uit), ...] van links naar rechts; P = [(uitsprong, y), ...] van boven naar beneden."""
    romp_85(g, V, P, mat, zak, 0)


def ruig(h, v, laag, strek, u, dik=5., mat=N, voeg=.8, gaten=(), zaad=1):
    """Ruig metselwerk: lagen met stenen van wisselende lengte, een deel iets verder naar voren, met de specie erachter."""
    q = h.vorm(v)
    for w in gaten: q = q.difference(h.vorm(w))
    if q.is_empty: return
    r = random.Random(zaad); x0, y0, x1, y1 = q.bounds; n = max(1, round((y1-y0)/laag)); s = (y1-y0)/n
    for i in range(n):
        x = x0-r.random()*strek
        while x < x1:
            l = strek*(.6+.8*r.random()); e = r.random()*1.4
            for d in delen(q.intersection(box(x+voeg/2, y0+i*s+voeg/2, x+l-voeg/2, y0+(i+1)*s-voeg/2))): d.area > 2 and bk(h, d, u+e, u-dik, mat)
            x += l
    bk(h, q.buffer(-.2, join_style=2), u-.7, u-dik-.5, MORTEL)


def snijwerk(h, blad_, naam, vak, u, diep=1.6, knip=None, grond=NOTEN, mat=HOUT, dx=0., **k):
    """Plat snijwerk uit de foto: het lichte hout ligt op u, de donkere grond `diep` daarachter."""
    q = box(*vak) if knip is None else h.vorm(knip); D = unary_union(lijnwerk(blad_, naam, vak, steun=.1, **k)); los = q.difference(D).buffer(-.15).buffer(.15)
    s = lambda d: schuif_(d, dx, 0) if dx else d; bk(h, s(q), u-diep, u-diep-2, grond)
    for d in delen(los): d.area > .6 and bk(h, s(d), u, u-diep-.3, mat)


def silhouet(h, blad_, naam, vak, knip, u, dik=2.6, mat=HOUT, dicht=1.2, rel=1.1, **k):
    """Uitgezaagd en ingesneden hout uit de foto: de hele omtrek als plank, met de getekende lijnen als groeven. `vak` mag ook een rij vakken zijn, voor een lang stuk."""
    V = vak if isinstance(vak, list) else [vak]; D = unary_union([d for i, v in enumerate(V) for d in lijnwerk(blad_, f'{naam}{i}' if len(V) > 1 else naam, v, steun=.1, **k)]); D = D if knip is None else D.intersection(h.vorm(knip))
    vol = unary_union([Polygon(d.exterior) for d in delen(D.buffer(dicht))]).buffer(-dicht).buffer(0)
    bk(h, vol, u, u-dik, mat, klein=1.); los = vol.difference(D).buffer(-.12).buffer(.12)
    for d in delen(los): d.area > .7 and bk(h, d, u+rel, u-.3, mat)


def baluster(h, x, y0, y1, r, u, mat=HOUT):
    """Een gedraaide baluster van y1 (onder) tot y0 met de buik onderaan."""
    l = y1-y0; hals(h, x, u, [(r*.8, y1), (r*.8, y1-l*.07), (r*.45, y1-l*.11), (r, y1-l*.3), (r*.62, y1-l*.52), (r*.36, y1-l*.7), (r*.42, y1-l*.86), (r*.8, y1-l*.92), (r*.8, y0)], mat, 2)


def hek(h, x0, x1, y0, y1, n, r, u, boven=4., onder=4., mat=HOUT):
    """Een borstwering met een leuning, een onderregel en n balusters."""
    bk(h, (x0, y0, x1, y0+boven*.45), u+3.4, u-3.4, mat); bk(h, (x0, y0+boven*.45, x1, y0+boven), u+2.2, u-2.2, mat); bk(h, (x0, y1-onder, x1, y1), u+2.4, u-2.4, mat)
    for i in range(n): baluster(h, x0+(x1-x0)*(i+.5)/n, y0+boven-.2, y1-onder+.2, r, u, mat)


def schijf(h, x, y, r, u, mat=HOUT):
    """Een gedraaide schijf in een vierkant paneel."""
    h.knop(x, y, r, [(0, 0), (.3, 1.6), (r*.14, 2.4), (r*.24, 1.4), (r*.3, .5), (r*.4, .5), (r*.46, 1.7), (r*.56, 2.2), (r*.64, .9), (r*.7, .4), (r*.78, 1.6), (r*.9, 2.6), (r, 2.8)], u, mat)


def schuin_delen(h, vak, steek, kant, u, dik=3., mat=HOUT, naad=1.1):
    """Schuine planken onder 45 graden in een vak: kant 1 loopt op naar rechts, -1 naar links."""
    q = h.vorm(vak); x0, y0, x1, y1 = q.bounds; w = (x1-x0)*1.05; y = y0-w
    while y < y1+w:
        d = Polygon([(x0-1, y+naad/2), (x1+1, y+naad/2-kant*w), (x1+1, y+steek-naad/2-kant*w), (x0-1, y+steek-naad/2)]).intersection(q); [bk(h, e, u, u-dik, mat) for e in delen(d) if e.area > .5]; y += steek
    bk(h, q, u-1.6, u-dik-1, mat)


def klosje(g, x, b, y0, uit, h=22., mat=HOUT, nul=0.):
    """Een uitgezwenkte klos onder een overstek, van opzij gezaagd."""
    P = [(nul-1, y0), (nul+uit, y0), (nul+uit, y0+h*.16), (nul+uit*.86, y0+h*.24), (nul+uit*.8, y0+h*.36), (nul+uit*.58, y0+h*.46), (nul+uit*.42, y0+h*.56), (nul+uit*.36, y0+h*.74), (nul+uit*.16, y0+h*.84), (nul+uit*.1, y0+h), (nul-1, y0+h)]
    dwars_h(g, x, lambda d: bk(d, P, b/2, -b/2, mat))


def raamwerk(h, X, y0, y1, u, b=3., dik=4., mat=HOUT):
    """Stijltjes op de harten X."""
    for x in X: bk(h, (x-b/2, y0, x+b/2, y1), u, u-dik, mat)


def kruisjes(h, x0, x1, y0, y1, n, b, u, dik=3., knop=0., mat=HOUT, koning=0):
    """Een fries van n schuine kruisen, zo nodig met een knop op elke kruising en stijltjes ertussen."""
    s = (x1-x0)/n; vak = box(x0, y0, x1, y1)
    for i in range(n):
        a, e = x0+i*s, x0+(i+1)*s; A = LineString([(a-s*.1, y1+(y1-y0)*.1), (e+s*.1, y0-(y1-y0)*.1)]).buffer(b/2, cap_style=2).intersection(vak); E = LineString([(a-s*.1, y0-(y1-y0)*.1), (e+s*.1, y1+(y1-y0)*.1)]).buffer(b/2, cap_style=2).intersection(vak)
        bk(h, A, u, u-dik, mat); [bk(h, d, u-.35, u-dik+.35, mat) for d in delen(E.difference(A.buffer(.05)))]
        if knop: h.knop((a+e)/2, (y0+y1)/2, knop, 'o.6+1 k1+.8', u, mat)
        if koning and i: bk(h, (a-b*.45, y0, a+b*.45, y1), u-.6, u-dik, mat)


# --- Fig. 1: het wijnhuis --------------------------------------------------------------------
C1, WL, WR, WD = 569.5, 441., 698., -128.5                               # hart en wanden van de toren, en de diepte van zijn as
NOK, GOOT, VN = 562., 738., -228.                                       # de nok en de goot van de vleugels, en de diepte van de nok
KH = (GOOT-NOK)/-VN; diep_v = lambda y: VN+(y-NOK)/KH                    # uitsprong van het voorste dakvlak op hoogte y
VOOR, ACHTER, VER = -28., -430., -555.
PX = [447, 492, 534, 606, 647.5, 692]


def dakkant(g):
    """De goot van het torendak, onderbroken door het dakvenster."""
    P = [(22, 667), (27, 667.6), (27, 670), (25, 671), (24, 675), (19, 676.4), (8, 677.4), (7, 681), (2, 684)]
    for V in ([(WL, -110), (WL, 0), (521, 0)], [(618, 0), (WR, 0), (WR, -110)]): band(g, V, P)


def toren_band(g):
    V = [(WL, -125), (WL, 0), (WR, 0), (WR, -125)]
    for P in ([(1.4, 727), (4, 727.6), (4, 731), (2.6, 732), (2.6, 736), (0, 738)], [(1, 751.6), (4.6, 753), (4.6, 758), (3, 759), (3, 762), (0, 763.6)], [(1, 795), (3.4, 795.6), (3.4, 799), (1, 801.4)], [(2, 899), (4.6, 900), (4.6, 904), (3, 905), (3, 909), (0, 911)],
              [(3, 931.6), (6.4, 932.6), (6.4, 941), (5, 942), (5, 945.4), (8, 946), (8, 952), (6, 953), (5, 957.6)]): band(g, V, P)
    n = 60; T = [WL+6+(WR-WL-12)*(i+.5)/n for i in range(n)]
    for x in T: bk(g, (x-1.1, 947, x+1.1, 951), 9.2, 7); 540 < x < 600 or bk(g, (x-1, 684.6, x+1, 687), 1.6, -.6); bk(g, (x-1, 739.4, x+1, 741.6), 1.4, -.6)


def torenvlak(h, X, front=1):
    """Een wand van de toren tussen de harten X; `front` is de voorgevel met het dakvenster in het midden."""
    n = len(X)-1; x0, x1 = X[0]-6, X[-1]+6
    bk(h, (x0, 684, x1, 707.4), -1, -7, NOTEN, [(545, 640, 597, 727)] if front else ()); bk(h, (x0, 738, x1, 752), -1, -7, NOTEN)
    for i, x in enumerate(X):
        b = 11 if i in (0, n) else 9; dub = front and i in (2, 3)
        if dub: bk(h, (x-6, 763, x-.6, 933), 3, -8); bk(h, (x+.6, 763, x+6, 933), 3, -8); bk(h, (x-.7, 763.2, x+.7, 932.8), .5, -7.6, NOTEN); bk(h, (x-6, 684, x+6, 763), 2, -8)
        else: paal(h, (x, 684), (x, 933), b, 3, -8, 1.2)
        klosje(h, x, 6.4, 681, 19, 23, nul=3); bk(h, (x-4.6, 707, x+4.6, 712), 5.4, 2); bk(h, (x-4, 713.4, x+4, 726), 4.6, 2); bk(h, (x-3, 715.4, x+3, 724), 5.6, 4); hals(h, x, 5, [(.4, 748.6), (2.6, 745), (3.4, 741.6), (2, 739)], HOUT, 2)
        for y in (766, 806, 893, 915): h.knop(x-(3.3 if dub else 0), y, 1.7, 'k1.4+1.1', 3, HOUT); dub and h.knop(x+3.3, y, 1.7, 'k1.4+1.1', 3, HOUT)
    for i, (a, e) in enumerate(zip(X, X[1:])):
        x0, x1 = a+(5.6 if i == 0 else 6 if front and i in (2, 3) else 4.6), e-(5.6 if i == n-1 else 6 if front and i in (1, 2) else 4.6); m = (x0+x1)/2; soort = 'mid' if front and i == 2 else 'zij' if front and i in (1, 3) else 'eind'
        if soort != 'mid': bk(h, (x0, 706.6, x1, 709.6), 0, -7); venster_h(h, (x0, 709.6, x1, 727.4), 2, 1, -1, 5, 2.2, 1.2)
        if soort == 'eind':
            k = 1 if (m < C1 if front else i % 2 == 0) else -1
            for y0, y1 in ((763, 795.6), (910.6, 932)):
                r = min(15.4, (y1-y0)/2-.3, (x1-x0)/2-.3); q = box(x0, y0, x1, y1); bk(h, q, .4, -6, HOUT, [Point(m, (y0+y1)/2).buffer(r-.4, 16)]); schijf(h, m, (y0+y1)/2, r, -.6)
                for s in (-1, 1):
                    for t in (-1, 1): bloemblad(h, m+s*(x1-x0)*.46, (y0+y1)/2+t*(y1-y0)*.46, 6, 4, math.degrees(math.atan2(-s, t)), 1.2, .3, .3, HOUT)
            schuin_delen(h, (x0, 801, x1, 895), 9.4, k, .2); bk(h, (x0, 894.6, x1, 899.6), 1.6, -5)
        elif soort == 'zij':
            s = 1 if m < C1 else -1; bin_ = x1 if s > 0 else x0; w = x1-x0; q = box(x0, 763, x1, 795.4); boog = Point(bin_, 795.4).buffer(w+1, 24).intersection(q); kern = Point(bin_, 795.4).buffer(w-3.6, 24).intersection(q)
            bk(h, q.difference(boog), -1.4, -6, NOTEN); bk(h, boog.difference(kern), 1.8, -6); snijwerk(h, B_189, f'waaier{i}', (x0, 763, x1, 795.4), .2, knip=kern)
            snijwerk(h, B_189, f'rank{i}', (x0+2, 803.4, x1-2, 898), .6); bk(h, (x0, 801, x1, 899.4), 1.4, -6, HOUT, [(x0+2, 803.4, x1-2, 898)]); delen_h(h, (x0, 911, x1, 932), 21, 0, 5)
        else:
            snijwerk(h, B_189, 'midden', (x0+1, 768, x1-1, 794.4), .4); bk(h, (x0, 763, x1, 795.4), 1.4, -6, HOUT, [(x0+1, 768, x1-1, 794.4)])
            venster_h(h, (x0, 801.4, x1, 899.4), 1, 1, .6, 6, 6.4, lood=10.5)
            for j in range(18):
                for y in (805.4, 895.4): h.knop(x0+5+(x1-x0-10)*j/17, y, 1., 'k.9+.8', .6, HOUT)
            for j in range(27):
                for x in (x0+3.4, x1-3.4): h.knop(x, 808+j*3.26, 1., 'k.9+.8', .6, HOUT)
            # een rond geschilderd ruitje in een loden ring: drie bladen met kleine ranken op een donker veld
            rond_ = Point(570, 854.4).buffer(12, quad_segs=12); bk(h, rond_, .2, -1.8, STAAL); bk(h, rond_.buffer(.6).difference(rond_.buffer(-.9)), 1.2, -1.8, LOOD)
            rank = [Point(570, 848.6).buffer(2.7), Point(565.4, 858.6).buffer(3.5), Point(575, 858.6).buffer(3.5), box(569.2, 848, 570.8, 863), LineString([(565.4, 858.6), (570, 853.4), (575, 858.6)]).buffer(.8)]+[Point(570+s*x, y).buffer(r) for s in (-1, 1) for x, y, r in ((5, 846.6, 1.3), (7.8, 850.4, 1.5), (4.6, 852.4, 1), (9, 855, .9))]
            [bk(h, d, .9, .1, GEEL if d.area < 9 else WIT) for d in delen(unary_union(rank).intersection(rond_.buffer(-1.3)))]; delen_h(h, (x0, 911, x1, 932), 30, 0, 5)


def dakvenster(g):
    """Het hoge dakvenster midden op de toren: een ronde boog onder een steile geveltop, met een spantje ervoor."""
    c, k = 569.8, 119/50.2; f = lambda x, p=0.: 553+abs(x-c)*k+p*math.hypot(1, k); q = poort(545, 597, 727.4, 665, 639.4)
    V = Polygon([(c-43, 727.4), (c-43, f(c-43, 3)), (c, f(c, 3)), (c+43, f(c+43, 3)), (c+43, 727.4)]).difference(box(0, 684, c-29.4, 740)).difference(box(c+29.4, 684, 999, 740)); bk(g, V, 6, -7, HOUT, [q]); venster_h(g, q, [559, 583], [668, 700], 2, 7, 2.6, 1.4)
    band_ = Point(c+.6, 665).buffer(33.4, 24).difference(Point(c+.6, 665).buffer(27.6, 24)).intersection(box(0, 600, 999, 665)).union(box(c-32.8, 665, c-27, 682)).union(box(c+28.2, 665, c+34, 682)); bk(g, band_, 9.4, 5.6); g.boog(c+.6, 665, 29.4, 'o1+1.2 r1.2 k1-1', 9.2, mat=HOUT)
    bk(g, (c-2.6, 628, c+2.6, 641), 11.6, 6); g.knop(c, 646.4, 2, 'k1.6+1.6', 4, HOUT)
    # het spantje onder het overstek: makelaar, trekbalk en kepers
    U0, U1 = 27, 20; spant = Polygon([(c-60, f(c-60, 8)), (c, f(c, 8)), (c+60, f(c+60, 8)), (c+60, 800), (c-60, 800)]).intersection(box(0, 0, 999, 671))
    houtnet(g, [box(c-2.4, 553, c+2.4, 608), box(c-30, 606.6, c+30, 611.6), *[LineString([(c, f(c, 11)), (x, f(x, 11))]).buffer(3, cap_style=2) for x in (c-60, c+60)]], U0, U1, binnen=spant)
    for s in (-1, 1):
        q3 = Polygon([(c+s*22.6, 612), (c+s*3, 612), (c+s*3, 629.4), (c+s*12, 632), (c+s*22, 638), (c+s*29, 646), (c+s*31.6, 640)]); snijwerk(g, B_189, f'zwik{s}', (min(c+s*3, c+s*33), 611, max(c+s*3, c+s*33), 647), 8, knip=q3, grond=NOTEN)
        g.knop(c+s*50, 669, 5, 'o1+1.6 r1 k1.4-1 r1.6', 30, HOUT); bk(g, (min(c+s*46, c+s*36), 667, max(c+s*46, c+s*36), 672), 24, 0)
    veer_h(g, [(c-50.6, f(c-50.6)), (c, 553), (c+50.6, f(c+50.6))], 5.4, 32, 28.4); veer_h(g, [(c-50.2, f(c-50.2, 4)), (c, f(c, 4)), (c+50.2, f(c+50.2, 4))], 3, 30, 26)
    for s in (-1, 1): dakschild(g, [(c, 31, 552), (c+s*51, 31, 552+51*k), (c+s*51, 8, 552+51*k), (c, -60, 552)], 9, 8, dik=2)
    stok(g, (c, 32, 552), (c, -52, 552), 1.6)


def kijkgat(g, x, y, rond_=0):
    """Een klein ventilatiegat in het dak, onder een kapje."""
    u = diep_v(y); b, t = 13, 18
    if rond_: q = poort(x-b*.8, x+b*.8, y, y-4, y-t*.8)
    else: q = Polygon([(x-b*.8, y), (x-b*.8, y-5), (x, y-t*.86), (x+b*.8, y-5), (x+b*.8, y)])
    bk(g, q, u+2, u-20, HOUT, [q.buffer(-2.4)]); bk(g, q.buffer(-2.2), u-1, u-19, ZWART); bk(g, (x-6, y-5.4, x+6, y-4.2), u+1.6, u-2)
    kap = q.buffer(3, join_style=2).difference(q).intersection(box(0, 0, 9e3, y-3)); bk(g, kap, u+5, u-24, LOOD)


def vleugeldak(g, vorm='rond'):
    """Het dak van de vleugels: links een schilddak, rechts een geveltop met een wolfseind, met de nok evenwijdig aan de voorgevel."""
    u = diep_v; a = lambda y: 2*VN-u(y)
    voor = [(304, VN, NOK), (892, VN, NOK), (949, u(625), 625), (945, u(632), 632), (945, 0, GOOT), (165, 0, GOOT), (240, u(680), 680)]
    dakschild(g, voor, 12, 8.4, vorm=vorm); dakschild(g, [(x, 2*VN-w, y) for x, w, y in voor[::-1]], 12, 8.4, vorm=vorm)
    dakschild(g, [(304, VN, NOK), (240, u(680), 680), (240, a(680), 680)], 12, 8.4, vorm=vorm, buiten=(-1, 0)); dakschild(g, [(240, u(680), 680), (165, 0, GOOT), (165, 2*VN, GOOT), (240, a(680), 680)], 12, 8.4, vorm=vorm, buiten=(-1, 0))
    dakschild(g, [(892, VN, NOK), (951, a(625), 626), (951, u(625), 626)], 12, 8.4, vorm=vorm, buiten=(1, 0))
    P = [(x, w, y-1) for x, w, y in ((304, VN, NOK), (892, VN, NOK))]; stok(g, *P, 2.4)
    for z in (u, a):
        for A, E in (((304, VN, NOK), (240, z(680), 680)), ((240, z(680), 680), (165, z(GOOT), GOOT)), ((892, VN, NOK), (950, z(625), 625))): stok(g, (A[0], A[1], A[2]-1), (E[0], E[1], E[2]-1), 1.8)
        stok(g, (945.5, z(630), 630), (945.5, z(GOOT), GOOT), 2.2, mat=HOUT)
    romp(g, 896, 4, [(4, 553), (5.4, 555), (5.4, 558), (3, 566)], LOOD, 0, VN); hals(g, 896, VN, [(3, 554), (1.6, 550), (3.6, 546), (1.4, 543), (1.2, 538), (5, 535), (5.4, 532), (1.6, 529), (1, 523), (2, 520), (.3, 505)], LOOD); straal(g, 896, lambda h: bk(h, [(-9, 532), (-4, 529), (0, 531), (4, 529), (9, 532), (4, 536), (0, 534), (-4, 536)], .6, -.6, LOOD), (0, 90), VN)
    # het blok achter de toren
    AN, h = -455., 155.; e = VER-28
    for s in (-1, 1): dakschild(g, [(C1, -180, NOK), (C1, AN, NOK), (C1+s*h, e, GOOT), (C1+s*h, -180, GOOT)], 12, 8.4, vorm=vorm, buiten=(s, 0)); stok(g, (C1, AN, NOK-1), (C1+s*h, e, GOOT-1), 1.8)
    dakschild(g, [(C1, AN, NOK), (C1+h, e, GOOT), (C1-h, e, GOOT)], 12, 8.4, vorm=vorm, buiten=(0, -1)); stok(g, (C1, -190, NOK-1), (C1, AN, NOK-1), 2.4)
    for x, y, r in ((335, 678, 0), (402, 677, 1), (741, 676, 1), (805, 677, 0), (888, 677, 0)): kijkgat(g, x, y, r)


def torendak(g):
    P = [(2, 2, 316), (28, 28, 392), (56, 56, 478), (83.6, 83.6, 560), (95, 95, 594), (105, 105, 621), (122, 122, 640), (156, 156, 667.4)]
    leidak(g, C1, P, 11, 8, 'rond', u=WD, hoeken=(90, 180, 270)); leidak(g, C1, P[:5], 11, 8, 'rond', u=WD, hoeken=(0,)); dakrib(g, C1, P, 1.4, u=WD); rand = lambda y: min(155., max(0., (y-551)*51/119+1))
    for (a, _, y0), (e, _, y1) in zip(P[4:], P[5:]):                      # de voet van het voorste dakvlak loopt aan weerszijden van het dakvenster
        for s in (-1, 1): dakschild(g, [(C1+s*rand(y0), WD+a, y0), (C1+s*a, WD+a, y0), (C1+s*e, WD+e, y1), (C1+s*rand(y1), WD+e, y1)], 11, 8, vorm='rond', dik=2, buiten=(0, 1))
    r = 157; band(g, [(C1+51, WD+r), (C1+r, WD+r), (C1+r, WD-r), (C1-r, WD-r), (C1-r, WD+r), (C1-51, WD+r)], [(-5, 666.6), (0, 667), (0, 669.6), (-8, 670.4)], zak=6)
    romp(g, C1, 8, [(3, 306), (5, 309), (5, 312), (7.4, 324), (8, 326)], LOOD, 0, WD); hals(g, C1, WD, [(4, 308), (3.4, 300), (2.6, 290), (6, 286), (2.6, 283.4), (6, 280.6), (12.4, 277.6), (12, 276), (5, 273.4), (2, 271), (1.6, 240), (1.2, 188), (4, 178), (1, 173), (1, 163), (1.8, 150), (.4, 136)], STAAL)
    K = [d for d in lijnwerk(B_189, 'kroon', (548, 238, 592, 272), dik=.15) if d.area > 3]; kruisblad(g, C1-.5, WD, K, 1.4); kruisblad(g, C1-.5, WD, lijnwerk(B_189, 'spits', (556, 155, 584, 182), dik=.1), 1.2)
    V = unary_union(lijnwerk(B_189, 'vaan', (532, 190, 626, 216), dik=.2)); bk(g, V, WD+1, WD-1, STAAL); K2 = lijnwerk(B_189, 'kraag', (556, 294, 584, 308), dik=.1); kruisblad(g, C1-.5, WD, K2, 1.4)


def stijl_v(h, x, b=8.5, y0=762, y1=935, u=0., mid=()):
    """Een verandastijl met afgeschuinde kanten tussen een blok boven, in het midden en onder."""
    paal(h, (x, y0), (x, y1), b, u, u-b, 1.3)
    for a, e in ((y0, y0+9), (795, 803), (900, 936), *mid): bk(h, (x-b/2-.8, a, x+b/2+.8, e), u+.8, u-b-.8)


def loggiahek(h, x0, x1, u):
    """De borstwering van de rechter veranda: ringen tussen twee regels."""
    bk(h, (x0, 905, x1, 909), u+2, u-4); bk(h, (x0, 931, x1, 935), u+1.4, u-3.4); n = max(1, round((x1-x0)/21)); s = (x1-x0)/n
    for i in range(n):
        m = x0+(i+.5)*s; r = min(s/2, 11)-.2; bk(h, Point(m, 920).buffer(r, 12).difference(Point(m, 920).buffer(r-2.4, 12)), u, u-2.4)
        for t in range(4): bloemblad(h, m, 920, r-2, 4.4, 45+90*t, 1.4, u-1.6, .4, HOUT)
        h.knop(m, 920, 2.4, 'k1.6+1.2', u-1.6, HOUT)


def veranda_links(g):
    X = [190, 276, 356, 435]; u = VOOR
    for x in X: stijl_v(g, x, u=u)
    bk(g, (183, 793, 441, 801), u+.4, u-9); bk(g, (180, 740, 441, 762), u+1, u-10, HOUT); band(g, [(183, -125), (183, u), (441, u)], [(1, 751), (4, 752.4), (4, 757), (2, 760), (1, 763)])
    for a, e in zip(X, X[1:]):
        x0, x1 = a+4.4, e-4.4; hek(g, x0, x1, 904, 935, 9, 2.4, u-4); bk(g, (x0, 763, x1, 793), u-2, u-5, NOTEN); m = (x0+x1)/2; w = (x1-x0)/2; b = Polygon([(x0, 793), *cirkelboog(m, 806, w+4, 162, 18, 40), (x1, 793)]).intersection(box(x0, 763, x1, 793)); bk(g, b.difference(b.buffer(-3.4)).difference(box(0, 789, 999, 800)), u-.6, u-4); kruisjes(g, x0, x1, 763, 793, 3, 2.6, u-1.2, 3)
        for s in (-1, 1): bk(g, [(m+s*w, 801), (m+s*(w-16), 801), (m+s*(w-9), 806), (m+s*(w-5), 813), (m+s*w, 822)], u-2, u-6)
    def zij(h, L):                                                       # de open zijkant links
        bk(h, (0, 793, L, 801), -.4, -9); bk(h, (0, 740, L, 762), 0, -10); hek(h, 6, L-8, 904, 935, 9, 2.4, -4); kruisjes(h, 6, L-8, 763, 793, 3, 2.6, -1.2, 3)
    wandvlak(g, (183, -127), (183, u), zij); bk(g, (184, 935, 441, 940), u-1, -127, HOUT); bk(g, (184, 738, 441, 741), u, -127, HOUT)
    band(g, [(183, ACHTER), (183, u), (441, u)], [(2, 935), (6, 936), (6, 944), (4, 945.4), (4, 951), (2, 953), (2, 958)])
    for i, x in enumerate(X[:-1]):
        ruig(g, (x-9, 958, x+11, 1040), 13, 18, u+3, 24, zaad=i+3)
    ruig(g, (183, 958, 441, 1040), 14, 34, -62, 6, zaad=9)
    def wand(h, L): vakwand(h, [5, 60, 80, 135, 152, 206, L-5], [742, 795, 905, 933], 0, 8, 7, 6, WIT, 1.4, {(1, 0): 'x', (3, 0): 'x', (5, 0): 'x'}, [(11, 801, 54, 899), (86, 801, 129, 899), (158, 801, 200, 899)]); [venster_h(h, v, 2, [832], -1, 6, 3) for v in ((11, 801, 54, 899), (86, 801, 129, 899), (158, 801, 200, 899))]
    wandvlak(g, (183, -127), (441, -127), wand)


def deurpui(h, x0, x1):
    """De dubbele deur met uitgesneden panelen onder een bovenlicht met gebogen kruishouten."""
    m = (x0+x1)/2; bk(h, (x0, 763, x1, 797), -2, -5, WIT); A = unary_union([LineString(cirkelboog(m, y, 31, a, e, 26)).buffer(1.7, cap_style=2) for y, a, e in ((807, 158, 22), (753, 202, 338))]).intersection(box(x0, 763, x1, 797)); bk(h, A, -.6, -4)
    bk(h, (x0, 796, x1, 804), .8, -7); bk(h, (x0, 903, x1, 909), 1.4, -6)
    for a, e in ((x0, m-.4), (m+.4, x1)):
        bk(h, (a, 804, e, 937), -1.6, -5.6, HOUT, [(a+3.6, 809, e-3.6, 832), (a+3.6, 839, e-3.6, 901)]); bk(h, (a+3, 808, e-3, 902), -4, -5.4, NOTEN); X = [a+3.6+(e-a-7.2)*(i+.5)/3 for i in range(3)]; r = (e-a-7.2)/6
        for y0, n in ((809, 3), (839, 8)):
            for x in X:
                for j in range(n): y = y0+r+(23-2*r if n == 3 else 62-2*r)*j/(n-1); bk(h, Point(x, y).buffer(r+.2, 6).difference(Point(x, y).buffer(r-1.3, 6)), -2, -4.4, HOUT); h.knop(x, y, 1.1, 'k.9+1', -4, HOUT)
        bk(h, (a+3.6, 912, e-3.6, 933), -.6, -2.6); h.omlijst((a+5.4, 914, e-5.4, 931), leden_neg('o1.4+1'), -.6, 1, HOUT, 1)
    bk(h, (m-1.6, 804, m+1.6, 937), .2, -3); h.knop(m+4.4, 872, 1.6, 'o1+1.8 r.6', -1.4, STAAL)


def veranda_rechts(g):
    u = VOOR; band(g, [(698, u), (918, u), (918, ACHTER)], [(2, 740), (2.6, 741), (2.6, 752), (5, 753), (5, 758), (3, 759), (3, 762), (0, 763)])
    for i in range(8): klosje(g, 710+i*28.4, 6, 741, 14, 12, nul=u+2)
    bk(g, (698, 740, 918, 763), u, u-9); X = [702, 800.5, 813.5, 879, 911.5]
    for x, b in zip(X, (8, 8, 8, 7, 12)): stijl_v(g, x, b, u=u)
    bk(g, (706, 793, 796.5, 801), u+.4, u-9); bk(g, (706, 763, 796.5, 793), u-2, u-5, WIT); W = LineString([(706, 772), (740, 766), (796.5, 763)]).buffer(2.4, cap_style=2).union(LineString(cirkelboog(796, 800, 32, 180, 90)).buffer(2.6, cap_style=2)).union(LineString(cirkelboog(706, 800, 32, 90, 0)).buffer(2.6, cap_style=2)).intersection(box(706, 763, 796.5, 793)); bk(g, W, u-.6, u-4)
    loggiahek(g, 706.4, 796, u-1)
    q = lambda h: deurpui(h, 818, 875); i = len(g.b.d); q(g); g.b.d[i:] = [{'g': g.b.d[i:], 'm': [1, 0, 0, 0, 0, 1, 0, -u, 0, 0, 1, 0]}]
    vakwand(g, [879, 910], [765, 798, 846, 896, 933], u-1, 7, 5, 5, WIT, 1.2)
    # de wand achter de open veranda, met een deur en een venster
    wandvlak(g, (698, -127), (808, -127), lambda h, L: (vakwand(h, [4, 52, 60, L-4], [765, 801, 933], 0, 8, 6, 6, WIT, 1.4, {(0, 0): 'x', (2, 0): 'x'}, [(8, 806, 48, 933), (64, 806, L-8, 895)]), venster_h(h, (8, 806, 48, 933), 2, [835, 893], -1, 6, 3.4), venster_h(h, (64, 806, L-8, 895), 2, [835], -1, 6, 3)))
    wandvlak(g, (808.5, u-8), (808.5, -127), lambda h, L: vakwand(h, [3, L/2, L-3], [765, 846, 933], 0, 6, 6, 6, WIT, 1.4)); bk(g, (698, 935, 916, 940), u-1, -127); bk(g, (698, 738, 916, 741), u, -127)
    band(g, [(698, u), (918, u), (918, ACHTER)], [(2, 935), (6, 936), (6, 944), (4, 945.4), (4, 951), (2, 953), (2, 958)])
    ruig(g, (698, 958, 918, 1040), 13, 30, u+2, 8, zaad=21)


def achterom(g):
    """De zijgevels, de achtergevels en het blok achter de toren: eenvoudig vakwerk met vensters."""
    def rechts(h, L):
        ram = [(82, 801, 124, 899), (150, 801, 192, 899), (262, 801, 304, 899)]; vakwand(h, [6, 76, 130, 144, 198, 256, 310, L-6], [765, 795, 846, 905, 933], 0, 9, 8, 7, WIT, 1.4, {(0, 3): 'x', (3, 1): '', (4, 3): 'x', (6, 3): 'x', (0, 1): '/', (6, 1): '\\'}, ram); [venster_h(h, v, 2, [832], -1, 6, 3.4, luik=0) for v in ram]
        n = VOOR-VN; y = lambda s: NOK+7+abs(s-n)*KH; w = [(0, 745), (0, y(0)), (n-44, y(n-44)), (n+44, y(n+44)), (L, y(L)), (L, 745)]; X = [6, 62, 118, 164, n, n+36, n+82, 338, L-6]
        vol = houtnet(h, [box(0, 740, L, 748), box(0, 690, L, 696), box(n-60, 640, n+60, 646), *[box(x-3.4, 590, x+3.4, 745) for x in X], box(n-46, 606, n+46, 612)], 0, -9, binnen=Polygon(w).difference(box(n-32, 652, n+32, 690))); bk(h, Polygon(w).difference(box(n-32, 652, n+32, 690)), -1.4, -8.6, WIT); venster_h(h, (n-32, 652, n+32, 690), 3, 1, -1, 6, 3.4)
    wandvlak(g, (918, VOOR), (918, ACHTER), rechts)
    ram = lambda *X: [(x, 801, x+42, 899) for x in X]
    def wand(R, X, extra=()):
        def doe(h, L): vakwand(h, [6, *X, L-6], [743, 795, 905, 933], 0, 9, 8, 7, WIT, 1.4, dict(extra), ram(*R)); [venster_h(h, v, 2, [832], -1, 6, 3.4) for v in ram(*R)]
        return doe
    wandvlak(g, (183, ACHTER), (183, -127), wand((52, 128, 212), [46, 100, 122, 176, 206, 260], {(0, 2): 'x', (6, 2): 'x', (2, 2): 'x'})); wandvlak(g, (918, ACHTER), (WR, ACHTER), wand((36, 142), [30, 84, 136, 190], {(2, 2): 'x', (2, 1): 'x'})); wandvlak(g, (WL, ACHTER), (183, ACHTER), wand((40, 176), [34, 88, 129, 170, 224], {(2, 1): 'x', (3, 1): 'x'}))
    wandvlak(g, (WR, ACHTER), (WR, VER), wand((40,), [34, 88])); wandvlak(g, (WL, VER), (WL, ACHTER), wand((40,), [34, 88])); wandvlak(g, (WR, VER), (WL, VER), wand((30, 108, 186), [24, 78, 102, 156, 180, 234], {(2, 2): 'x', (4, 2): 'x', (0, 1): '|', (6, 1): '|'}))
    [wandvlak(g, A, E, lambda h, L: (bk(h, (-6, 935, L+6, 945), 6, -3), bk(h, (-2, 945, L+2, 958), 3, -3))) for A, E in (((918, ACHTER), (WR, ACHTER)), ((WR, ACHTER), (WR, VER)), ((WR, VER), (WL, VER)), ((WL, VER), (WL, ACHTER)), ((WL, ACHTER), (183, ACHTER)))]
    for i, (A, E) in enumerate((((918, VOOR), (918, ACHTER)), ((918, ACHTER), (WR, ACHTER)), ((WR, ACHTER), (WR, VER)), ((WR, VER), (WL, VER)), ((WL, VER), (WL, ACHTER)), ((WL, ACHTER), (183, ACHTER)), ((183, ACHTER), (183, VOOR)))): wandvlak(g, A, E, lambda h, L: ruig(h, (0, 958, L, 1040), 14, 40, 2, 7, zaad=40+i))


def trap_1(g):
    """De stoep voor de deur, met een gezwenkte leuning aan beide kanten."""
    n, y0, y1, op = 10, 938., 1036., 10.; u0 = VOOR; bk(g, (815, y0, 911, 1036), u0+18, u0, N); trap_h(g, 828, 911, u0+18, y0, y1, n, op, N)
    for x in (824, 914):
        def leuning(h):
            k = (y1-y0)/(n*op); L = [(u0+3, 906), (u0+16, 908), (u0+34, 922), (u0+70, 958), (u0+94, 978), (u0+110, 984), (u0+119, 994), (u0+113, 1003), (u0+106, 998)]; steel(h, vloei_6(L, 4), 2.4, 2.4, 0, 1, HOUT); V = Polygon([(u0+2, 938), (u0+18, 938), (u0+118, 938+100*k), (u0+118, 1040), (u0+2, 1040)]); ruig(h, V, 13, 26, 3, 6, zaad=5)
            for i in range(9): t = u0+20+i*10.4; a = np.interp(t, [u0+16, u0+34, u0+70, u0+94, u0+110], [908, 922, 958, 978, 984]); e = 938+max(0, t-u0-18)*k; paal(h, (t, a), (t, e+1), 2.2, 1.1, -1.1); i < 8 and paal(h, (t, e-4), (t+10.4, a+16), 1.6, .8, -.8)
            paal(h, (u0+112, 978), (u0+112, 1036), 8, 4, -4, 1.2); bal(h, u0+112, 0, 972, 5.4, HOUT)
        dwars_h(g, x, leuning)


def uithang(g):
    """Het gesmede uithangbord aan de rechter hoekstijl."""
    D = unary_union(lijnwerk(B_189, 'uithang', (917, 766, 1052, 894), dik=.15)); bk(g, D, VOOR-3, VOOR-5.4, STAAL); bk(g, (917.6, 800, 920.4, 890), VOOR-2.6, VOOR-5.8, STAAL)


def fig_1(g):
    torendak(g); dakvenster(g); dakkant(g); toren_band(g); torenvlak(g, PX)
    wandvlak(g, (WR, 0), (WR, -125), lambda h, L: torenvlak(h, [6, 62.5, L-6], 0)); wandvlak(g, (WL, -125), (WL, 0), lambda h, L: torenvlak(h, [6, 62.5, L-6], 0))
    ruig(g, (WL, 958, WR, 1040), 13, 32, 3, 9, zaad=2); wandvlak(g, (WR, 0), (WR, VOOR), lambda h, L: ruig(h, (-3, 958, L, 1040), 13, 26, 3, 7, zaad=3)); wandvlak(g, (WL, VOOR), (WL, 0), lambda h, L: ruig(h, (0, 958, L+3, 1040), 13, 26, 3, 7, zaad=4))
    for x, s in ((WL, -1), (WR, 1)): dwars_h(g, x-s*8, lambda h: ruig(h, [(2, 960), (7, 960), (18, 1040), (2, 1040)], 13, 30, 8, 16, zaad=6))
    bk(g, (WL+8, 936, WR-8, 940), -8, VER+8); bk(g, (WL+8, 674, WR-8, 678), -8, 2*WD+8)
    veranda_links(g); veranda_rechts(g); vleugeldak(g); achterom(g); trap_1(g); uithang(g)


def fig_1a(g): grond_plan(g, '1a', (752, 276, 922, 406), h=14, vloer=3, dun=2.3, fijn=1, wis=[(780, 284, 799.5, 297), (895.4, 284, 906.6, 311), (879.6, 372.6, 893, 387.4), (892.6, 374.4, 906.6, 402), (912, 396, 922, 402)],
    vloeren=[(VLOER_, [(895, 350), (880, 300)])], stoep=[recht(784, 289, 798.5, 297.4, 6, '>'), recht(893.4, 296, 906.4, 311, 8, 'v'), [recht(893, 387, 907.4, 399.4, 6, '^'), bordes(893, 374.4, 907.4, 387), recht(880.4, 374.4, 893, 386.6, 5, '<')]],
    extra=[((760.4, 391.6, 811, 394.6), 0, 9, N), ((757.6, 374, 760.6, 394.6), 0, 9, N), ((862, 391.4, 880.4, 394.2), 0, 9, N), ((906.8, 374, 909.4, 400), 0, 9, N), ((906.8, 294, 909.4, 330), 0, 9, N)])


# --- Fig. 2: de laiterie -----------------------------------------------------------------------
C2, B2, D2, T2, K2 = 697.5, 165., 331., 1140., .535                      # hart, halve breedte, diepte, top en helling van het dak
A2 = -117.                                                               # de wand achter de loggia
y2 = lambda x, p=0.: T2+abs(x-C2)*K2+p*math.hypot(1, K2)
BAND2 = lambda i, x: GEEL if i % 4 == 0 else BAK


def pijler_2(g, x0, s):
    """Een hoekpijler: gemetseld met lichte banden tussen twee stijlen, met een gesneden kop onder een halfronde lijst."""
    x1 = x0+38; m = (x0+x1)/2; y1 = 1483; stenen_h(g, box(x0+8, 1330, x1-8, y1), 4.04, 11., .6, 3, BAK, .5, 1329, BAND2); bk(g, (x0+1, 1290, x1-1, y1), -2.6, -16, MORTEL)
    for a in (x0, x1-8): bk(g, (a, 1293, a+8, y1), 2.4, -16); bk(g, (a+3.4, 1364, a+4.6, 1448), 2.9, 2)
    band(g, [(x0, -16), (x0, 1), (x1, 1), (x1, -16)], [(8, 1268), (8, 1272), (6, 1274), (6, 1277), (4, 1279), (4, 1282), (2, 1285), (2, 1289), (0, 1293)]); bk(g, (x0, 1262, x1, 1293), 1, -16); band(g, [(x0, -16), (x0, 1), (x1, 1), (x1, -16)], [(2, 1448), (4, 1449), (4, 1453), (1.6, 1455)])
    bk(g, box(x0+8, 1293, x1-8, 1330), 1.4, -4, NOTEN); g.boog(m, 1319, 14.6, 'o1.6+2.4 r1.4 k1.4-1.4 r1 o1.4+1.6 r1', 2.4, mat=HOUT); g.boog(m, 1319, 8, 'o1.4+2 r1', 2.4, mat=HOUT); bk(g, [(x0+1, 1316), (x0+6, 1318), (x0+6, 1322), (x0+1, 1321)], 7, 2); bk(g, [(x1-1, 1316), (x1-6, 1318), (x1-6, 1322), (x1-1, 1321)], 7, 2); g.knop(m, 1290.4, 4.4, 'o1.2+2 k3+1.6', 5, HOUT)
    # de runderkop met horens op een spits schild
    S = Polygon([(m-12.6, 1324), (m-9, 1322), (m+9, 1322), (m+12.6, 1324), (m+11, 1338), (m+5, 1352), (m, 1361), (m-5, 1352), (m-11, 1338)]); bk(g, S, 3.6, 0); bk(g, S.difference(S.buffer(-2.2)), 5.2, 3); g.samen(lambda: (bol(g, m, 1324, 7, 7, hoog=6, uit=4, mat=HOUT), bol(g, m, 1333, 4.8, 9, 12, hoog=7, uit=4, mat=HOUT), bol(g, m, 1343, 4.2, 4, hoog=6.4, uit=4.6, mat=HOUT), *[bol(g, m+t*7.6, 1325, 4, 2, draai=t*14, hoog=2.6, uit=4.6, mat=HOUT) for t in (-1, 1)]))
    for t in (-1, 1): steel(g, [(m+t*4, 1320), (m+t*8, 1317), (m+t*10, 1312), (m+t*9, 1308)], 1.7, .5, 5.4, 1, WIT); bol(g, m+t*3.4, 1328, 1.1, 1.1, hoog=1.2, uit=9.4, mat=ZWART); bol(g, m+t*1.7, 1344, .8, 1, hoog=1, uit=10.4, mat=ZWART)


def zolderrand(h, x0, x1, X):
    """Het raamwerk boven de loggia: twee balken met een fries van kruisen ertussen; X zijn de harten van de stijlen."""
    bk(h, (x0, 1270, x1, 1280), 3, -8); bk(h, (x0, 1280, x1, 1288), 0, -8, NOTEN); bk(h, (x0, 1287.4, x1, 1293), 2.6, -8); bk(h, (x0, 1322, x1, 1328), 2.6, -9); bk(h, (x0, 1293, x1, 1322), -6, -8, NOTEN)
    n = max(3, round((x1-x0)/36)); [bk(h, (x0+(x1-x0)*(i+.5)/n-2.4, 1282, x0+(x1-x0)*(i+.5)/n+2.4, 1287), 2.4, -1) for i in range(n)]
    for a, e in zip(X, X[1:]): kruisjes(h, a+4, e-4, 1293.4, 1321.6, max(1, round((e-a)/34)), 2.6, .6, 4, 2.2, koning=1)
    for x in X[1:-1]: bk(h, (x-4, 1293, x+4, 1322), 1.6, -7); bk(h, (x-.7, 1295, x+.7, 1320), 2.2, 1)


def letters(g, t, x, y0, y1, stap, u0, u1, d=1.9, mat=NOTEN):
    """Een opschrift in rechte houten kapitalen (alleen de letters van LAITERIE)."""
    h = y1-y0; m = (y0+y1)/2; w = h*.6; L = lambda *P: LineString(P).buffer(d/2, cap_style=2, join_style=2); B = lambda x0, x1, y: box(x0, y-d/2, x1, y+d/2); o, b = y0+d/2, y1-d/2
    for i, c in enumerate(t):
        a = x+i*stap+(w/2-d/2 if c == 'I' else 0); st = box(a, y0, a+d, y1); T = {'I': [st], 'L': [st, B(a, a+w, b)], 'T': [B(a-.4, a+w+.4, o), box(a+w/2-d/2, y0, a+w/2+d/2, y1)], 'E': [st, B(a, a+w, o), B(a, a+w*.82, m), B(a, a+w, b)],
            'A': [L((a+.2, y1), (a+w/2, y0+.2), (a+w-.2, y1)), B(a+w*.2, a+w*.8, m+h*.14)], 'R': [st, L((a+d/2, o), (a+w*.6, o), (a+w-d/2, y0+h*.16), (a+w-d/2, y0+h*.38), (a+w*.6, m+d*.2), (a+d/2, m+d*.2)), L((a+w*.5, m), (a+w-.3, y1))]}[c]; bk(g, unary_union(T).intersection(box(a-2, y0, a+w+2, y1)), u0, u1, mat)


def voorschot(g):
    """De borstwering van de zolder, met het opschrift, de koe in een krans en de geschulpte planken onder de dakhelling."""
    u = 4.
    for x in (643.5, 751.5): bk(g, (x-3.6, 1238 if x < C2 else 1224, x+3.6, 1270), u+2, -4)
    bk(g, (647, 1249, 748, 1268), u, -2); bk(g, (649.6, 1251, 745.4, 1266.4), u+.6, u-.4, WIT)
    letters(g, 'LAITERIE', 653.5, 1253.4, 1264.6, 11.4, u+1.8, u+.4)
    bk(g, (612, 1244, 823, 1248.4), u+1.6, -4); bk(g, (570, 1266.4, 823, 1270.4), u+1, -4)
    for s in (-1, 1):
        q = Polygon([(C2-.6, 1204), (C2+s*20, 1206), (C2+s*30, 1213), (C2+s*35, 1224), (C2+s*41, 1231), (C2+s*48, 1236), (C2+s*49, 1244.4), (C2-.6, 1244.4)]).buffer(0); bk(g, q.buffer(-1).buffer(1), u-1, u-4, NOTEN)
        for x, y, r, k, b in ((30, 1229, 6.4, 1, 60), (39.6, 1238.4, 4.8, 1, 60), (24, 1212, 4.4, 1, 60)): g.krul(C2+s*x, y, r, u-1, 2.2, -s*k, 90-s*b+90 if s > 0 else 90+b-90, HOUT, 1.4, .3)
        for x, y, l, w, d in ((36, 1230, 9, 4, 40), (31, 1220, 8, 4, 20), (47, 1243, 8, 4, 20), (33, 1243, 7, 3.6, -30), (28, 1243, 6, 3.4, -60)): bloemblad(g, C2+s*x, y, l, w, s*d, 2, u-1, .5, HOUT)
    for i in range(-3, 4): bloemblad(g, C2-.6+3*i, 1210, 9-abs(i), 4, 14*i, 2, u-1, .4, HOUT)
    g.knop(C2-.6, 1227, 22.6, 'o1.4+2.4 r1.2 k1.4-1.6 r3 o1.2+1.4 r1.2 k1.2-1.6 r3', u-1, HOUT)
    for i in range(24): t = 2*math.pi*i/24; g.knop(C2-.6+17.8*math.cos(t), 1227-17.8*math.sin(t), 1.5, 'k1.3+1.2', u+.2, HOUT)
    koe(g, C2-.6, 1227, 10, u-.6)
    for s in (-1, 1):
        a, e = (C2+58, C2+124) if s > 0 else (C2-124, C2-58); kruisjes(g, a, e, 1248.4, 1266.4, 4, 2.2, u, 3); bk(g, (a, 1248.4, e, 1266.4), u-3, u-5, NOTEN); n = 9; w = (e-a)/n
        for i in range(n):
            x = a+(i+.5)*w; t = max(1222, y2(x, 24)); d = box(x-w/2+.3, t, x+w/2-.3, 1240).union(Point(x, 1240).buffer(w/2-.3, 6)); bk(g, d.difference(Point(x, 1238.4).buffer(1.1, 5)), u-1, u-3.4)


def koe(g, x, y, r, u):
    """Een staande koe in een rond veld."""
    B = lambda a, b, w, op, d=0., hg=None, k=0.: bol(g, x+a*r, y+b*r, w*r, op*r, draai=d, hoog=(hg or min(w, op)*.9)*r, uit=u+k*r, mat=HOUT)
    bk(g, Point(x, y).buffer(r*1.16, 14), u, u-2, NOTEN); g.samen(lambda: (B(.08, -.02, .6, .3), B(-.34, -.1, .3, .3), B(.5, -.06, .26, .28), B(-.62, -.3, .24, .16, -35), B(-.74, -.24, .2, .12, -50), *[B(a, .46, .085, .36, 0, .1) for a in (-.4, -.22, .4, .58)], B(.3, .3, .16, .1), B(.76, .12, .04, .34, -8, .05)))
    for s in (-1, 1): bol(g, x-.6*r+s*.1*r, y-.52*r, .04*r, .12*r, draai=s*20, hoog=.05*r, uit=u+.1*r, mat=WIT)
    bk(g, (x-r*.9, y+r*.74, x+r*.9, y+r*.86), u+1.4, u-.2)


def spant_2(g):
    """Het vrije spant onder het overstek met de gesneden kam, en de gordingen die het dragen."""
    U0, U1 = 44, 36; dakv = Polygon([(C2-217, y2(C2-217, 5)), (C2, y2(C2, 5)), (C2+217, y2(C2+217, 5)), (C2+217, 1300), (C2-217, 1300)])
    houtnet(g, [box(C2-60, 1175.6, C2+60, 1182), *[box(C2+s*129-3.6, 1210, C2+s*129+3.6, 1247) for s in (-1, 1)], *[box(min(C2+s*125, C2+s*166), 1241, max(C2+s*125, C2+s*166), 1247) for s in (-1, 1)], *[LineString([(C2, y2(C2, 12)), (x, y2(x, 12))]).buffer(4, cap_style=2) for x in (C2-216, C2+216)]], U0-2, U1, binnen=dakv)
    veer_h(g, [(C2-219, y2(C2-219, 1)), (C2, y2(C2, 1)), (C2+219, y2(C2+219, 1))], 4.6, 52, 46); veer_h(g, [(C2-216, y2(C2-216, 5.6)), (C2, y2(C2, 5.6)), (C2+216, y2(C2+216, 5.6))], 8, 49, 44)
    q = Polygon([(C2-54, y2(C2-54, 14)), (C2, y2(C2, 14)), (C2+54, y2(C2+54, 14)), (C2+54, 1175.8), (C2-54, 1175.8)]).buffer(0); snijwerk(g, B_189, 'top', (640, 1150, 756, 1177), U0-3, knip=q.difference(Point(C2-1, 1163).buffer(13.6)))
    g.knop(C2-1, 1163, 14, 'o1.4+2 r1.4 k1.2-1.4 r2.4', U0-3, HOUT)
    for i in range(6): bloemblad(g, C2-1, 1163, 9, 4.6, 60*i, 1.8, U0-3, .3, HOUT)
    g.knop(C2-1, 1163, 2.4, 'k2+1.4', U0-2, HOUT)
    for s in (-1, 1):
        V = Polygon([(C2+s*134, y2(C2+134, 15)), (C2+s*160, min(1241, y2(C2+160, 15))), (C2+s*160, 1241.2), (C2+s*134, 1241.2)]); bk(g, V, U0-4, U1, NOTEN); d = V.buffer(-4, join_style=2); d.is_empty or bk(g, d.difference(d.buffer(-1.6, join_style=2)), U0-3, U0-4.4, HOUT)
        for x in (54.5,): bk(g, (C2+s*x-10, 1182, C2+s*x+10, 1186), U0-1, U1); hals(g, C2+s*x, U0-5, [(.5, 1196.4), (3, 1194), (2, 1191), (4.6, 1188.6), (5, 1186)], HOUT)
        # gordingen van voor tot achter, en de korte balken onder de dakvoet
        for x, y, b in ((54, 1183, 9), (127, 1222, 9)): bk(g, (C2+s*x-b/2, y, C2+s*x+b/2, y+10), U1, -D2-32)
        x0, x1 = sorted((C2+s*158, C2+s*198)); bk(g, (C2+s*162-5, 1236, C2+s*162+5, 1247), U1, -D2-32); bk(g, (C2+s*190-3.4, 1246-6, C2+s*190+3.4, 1247), U1, -D2-32)
        for u in (30, -8, -92, -175, -258, -323):
            P = [(C2+s*150, 1247), (C2+s*196, 1247), (C2+s*197, 1252), (C2+s*194, 1256), (C2+s*186, 1258), (C2+s*184, 1262), (C2+s*168, 1262), (C2+s*166, 1270), (C2+s*150, 1270)] if u < 20 else [(C2+s*150, 1247), (C2+s*196, 1247), (C2+s*197, 1252), (C2+s*194, 1256), (C2+s*150, 1256)]; bk(g, P, u+4.4, u-4.4)
    # de kam langs de dakrand
    kam_2(g, 49)


def waaier_2(g, x, y, L, u, breed=4.4, hol=.8):
    """Een uitgesneden palmet: bladen L = [(hoek, lengte), ...] uit een punt, op een dunne plank met dezelfde omtrek."""
    q = unary_union([Polygon([(x, y), *[(x+l*math.sin(math.radians(h+d)), y-l*math.cos(math.radians(h+d))) for d in (-9, 0, 9)]]).buffer(1.1, 3) for h, l in L]).buffer(.6).buffer(-.6); bk(g, q, u, u-2.4, HOUT)
    g.samen(lambda: [bloemblad(g, x, y, l, max(2., l*.02*breed*2.6), h, 1.9, u, .3, HOUT, .7) for h, l in L]); g.knop(x, y, 2.2, 'k1.4+1.6', u, HOUT)


def kam_2(g, u):
    """De kam langs de dakrand: palmetten en spitse blaadjes om en om, met hoge palmetten in de top en op de hoeken."""
    k = math.degrees(math.atan(K2))
    for s in (-1, 1):
        for i in range(8): x = 32+i*22.4; waaier_2(g, C2+s*x, y2(C2+x, -1.6), [(s*k+h, l) for h, l in ((-86, 8), (-58, 9.6), (-30, 11), (0, 12), (30, 11), (58, 9.6), (86, 8))], u); X = x+11.2; bloemblad(g, C2+s*X, y2(C2+X, -1), 9, 5, s*k, 2, u-1, .8, HOUT); bk(g, Point(C2+s*X, y2(C2+X, -4)).buffer(3, 5), u-.4, u-2.4)
        A = [(C2+s*2, y2(C2+2, .3)), (C2+s*219, y2(C2+219, .3)), (C2+s*219, y2(C2+219, -3)), (C2+s*2, y2(C2+2, -3))]; bk(g, A, u+.6, u-3)
        waaier_2(g, C2+s*212, y2(C2+212, -2), [(s*3, 36), (-s*16, 30), (-s*36, 23), (-s*56, 16), (-s*76, 11)], u)
    waaier_2(g, C2, 1138, [(0, 37), (-13, 34), (13, 34), (-28, 28), (28, 28), (-46, 21), (46, 21), (-68, 16), (68, 16)], u)


def dak_2(g):
    for s in (-1, 1): dakschild(g, [(C2, 47, T2), (C2+s*218, 47, y2(C2+218)), (C2+s*218, -D2-36, y2(C2+218)), (C2, -D2-36, T2)], 13, 9, HOUT, dik=3)
    bk(g, [(C2-9, T2+5), (C2-2, T2-3), (C2+2, T2-3), (C2+9, T2+5), (C2, T2)], 46, -D2-36.4, HOUT)
    veer_h(g, [(C2-219, y2(C2-219, 1)), (C2, y2(C2, 1)), (C2+219, y2(C2+219, 1))], 11, -D2-36, -D2-41)


def achterwand_2(g):
    """De wand achter de loggia: gemetselde penanten met lichte banden, met vensters en een deur ertussen."""
    u = A2; W = [(562, 1333, 623, 1452), (668, 1333, 727, 1488), (773, 1333, 834, 1452)]; muur = box(C2-B2+8, 1328, C2+B2-8, 1488)
    stenen_h(g, muur.difference(unary_union([box(*w) for w in W])), 4.04, 11., u, 3, BAK, .5, 1329, BAND2); bk(g, muur, u-2, u-9, MORTEL, W)
    for i, w in enumerate(W):
        x0, y0, x1, y1 = w; m = (x0+x1)/2; bk(g, w, u, u-7, HOUT, [(x0+4, y0+4, x1-4, 1357), (x0+4, 1370, m-2, 1448), (m+2, 1370, x1-4, 1448)]); bk(g, (x0, 1357, x1, 1370), u+1.4, u-3); bk(g, (x0+3, y0+3, x1-3, 1449), u-4, u-5, GLAS); raamwerk(g, [x0+(x1-x0)*.34, x0+(x1-x0)*.66], y0+3, 1358, u-1, 2.4)
        for a, e in ((x0+5, x0+20), (x1-20, x1-5)): bk(g, (a, y0+4, e, 1356), u-5.4, u-6, WIT); bk(g, (a, 1371, e, 1446), u-5.4, u-6, WIT)
        for a, e in ((x0+4, m-2), (m+2, x1-4)): kruisjes(g, a, e, 1409, 1440, 1, 3, u-1.4, 2); bk(g, (a, 1406, e, 1409), u-1, u-3.6); bk(g, (a, 1440, e, 1443), u-1, u-3.6)
    x0, _, x1, _ = W[1]; m = (x0+x1)/2
    for a, e in ((x0+2, m-.5), (m+.5, x1-2)): bk(g, (a, 1452, e, 1488), u+1, u-4); g.omlijst((a+3, 1455.6, e-3, 1484), leden_neg('o1.6+1.2 r1'), u+1, 1, HOUT, 1); delen_h(g, (a+6, 1458.6, e-6, 1481), 4.6, u+1.8, 1.4)
    g.knop(m+4, 1430, 1.7, 'o1+2 r.7', u, STAAL)
    P = [(C2-157, 1282), (C2-157, y2(C2-157, 8)), (C2, y2(C2, 8)), (C2+157, y2(C2+157, 8)), (C2+157, 1282)]; delen_h(g, P, 9, u, 3)
    bk(g, (C2-157, 1282, C2+157, 1286), -3, -D2+4); bk(g, (C2-160, 1483, C2+160, 1490), -2, -D2+4, HOUT)


def zijkant_2(h, L, om=0):
    """Een zijgevel: gemetseld met banden, een open vak bij de loggia en twee vensters; x loopt van voor naar achter (om=1: andersom)."""
    f = lambda a, b: (L-b, L-a) if om else (a, b); G = [(*f(20, 100), 1332, 1452), (*f(142, 196), 1340, 1444), (*f(236, 290), 1340, 1444)]; G = [(a, y0, b, y1) for a, b, y0, y1 in G]; m = box(0, 1330, L, 1483)
    stenen_h(h, m.difference(unary_union([box(*w) for w in G])), 4.04, 11., 0, 3, BAK, .5, 1329, BAND2); bk(h, m, -2, -11, MORTEL, G)
    for a, b in (f(-2, 7), f(10, 19), f(101, 110), f(L-9, L+1)): bk(h, (a, 1293, b, 1483), 2.4, -9)
    for w in G[1:]: venster_h(h, w, 2, [1366], .6, 8, 4, 1.8); bk(h, (w[0]-5, w[1]-7, w[2]+5, w[1]), 2.4, -5); bk(h, (w[0]-5, w[3], w[2]+5, w[3]+4), 4, -5, N)
    a, _, b, _ = G[0]; hek(h, a, b, 1448, 1483, 5, 3.4, -5); X = [f(5, 5)[0], f(105, 105)[0], f(217, 217)[0], f(L-4, L-4)[0]]; zolderrand(h, 0, L, sorted(X)); delen_h(h, (0, 1236, L, 1270), 9, 1, 5)


def fig_2(g):
    pijler_2(g, C2-B2, -1); pijler_2(g, C2+B2-38, 1); X = [C2-B2+34, 643.5, 749.5, C2+B2-34]; zolderrand(g, C2-B2+38, C2+B2-38, X); voorschot(g)
    for x in (642, 751): romp(g, x, 4, [(4.6, 1328), (5.4, 1329), (5.4, 1331.4), (3.4, 1333)], HOUT, 0, -5); hals(g, x, -5, [(5, 1449), (5, 1446), (3, 1443), (4.6, 1440.6), (2.6, 1438), (3, 1410), (2.3, 1346), (2, 1340), (3.4, 1337), (2.4, 1334), (3.6, 1332)], HOUT, 2); bk(g, (x-6, 1449, x+6, 1483), .6, -11); bk(g, (x-3.6, 1455, x+3.6, 1478), 1.4, .4)
    for a, e in ((C2-B2+38, 636), (757, C2+B2-38)): hek(g, a, e, 1449, 1483, 4, 4.2, -5, 6, 4)
    bk(g, (C2-B2, 1482.6, 650, 1490), 4, -12); bk(g, (742, 1482.6, C2+B2, 1490), 4, -12)
    achterwand_2(g)
    wandvlak(g, (C2+B2, -3), (C2+B2, -D2), lambda h, l: zijkant_2(h, l)); wandvlak(g, (C2-B2, -D2), (C2-B2, -3), lambda h, l: zijkant_2(h, l, 1))
    def achter(h, l):
        G = [(34, 1340, 88, 1444), (138, 1340, 192, 1444), (242, 1340, 296, 1444)]; m = box(0, 1330, l, 1483); stenen_h(h, m.difference(unary_union([box(*w) for w in G])), 4.04, 11., 0, 3, BAK, .5, 1329, BAND2); bk(h, m, -2, -11, MORTEL, G); zolderrand(h, 0, l, [4, 115, 215, l-4]); [venster_h(h, w, 2, [1366], .6, 8, 4, 1.8) or bk(h, (w[0]-5, 1444, w[2]+5, 1448), 4, -5, N) for w in G]
        c = l/2; delen_h(h, [(0, 1270), (0, T2+165*K2+9), (c, T2+9), (l, T2+165*K2+9), (l, 1270)], 9, .6, 4); bk(h, (c-20, 1190, c+20, 1236), 2, -5, HOUT, [(c-16, 1194, c+16, 1232)]); bk(h, (c-17, 1193, c+17, 1233), 1.2, -2, GLAS); raamwerk(h, [c], 1193, 1233, 1.8)
    wandvlak(g, (C2+B2, -D2), (C2-B2, -D2), achter); spant_2(g); dak_2(g)
    for a, y0, y1 in ((9, 1490, 1498), (24, 1498.2, 1506)): vloer_47(g, box(-B2-a, -a, B2+a, D2+a), y0, y1, C2, N)


def fig_2a(g):
    l, r, b, o = (192.5, 198), (355.6, 361), (1272.4, 1277), (1435, 1440); M = [(l[0], b[0], l[1], 1344), (l[0], 1368.5, l[1], o[1]), (r[0], b[0], r[1], 1293), (r[0], 1317, r[1], 1344), (r[0], 1368.5, r[1], o[1])]
    M += [(x0, b[0], x1, b[1]) for x0, x1 in ((192.5, 213.5), (236.5, 265.5), (288.5, 316), (340, 361))]+[(x0, o[0], x1, o[1]) for x0, x1 in ((192.5, 212.5), (245, 250.5), (301, 306), (339.5, 361))]+[(x0, 1379, x1, 1384) for x0, x1 in ((197, 208.4), (238, 260), (292.4, 315), (345, 356))]+[(231, 1276, 233.4, 1296), (197, 1311.4, 233.4, 1313.6)]
    grond_plan(g, '2a', (188, 1266, 365, 1443), h=20, vloer=2, dun=2, wis=[(188, 1266, 365, 1443)], bij=M, huis=[(195, 1275, 358, 1437)], ramen=[(l[0], 1344, l[1], 1368.5), (r[0], 1293, r[1], 1317), (r[0], 1344, r[1], 1368.5), (213.5, b[0], 236.5, b[1]), (265.5, b[0], 288.5, b[1]), (212.5, o[0], 245, o[1]), (306, o[0], 339.5, o[1])],
        poort=[(316, b[0], 340, b[1]), (250.5, o[0], 301, o[1])], trap=[wentel(216, 1295.4, 1.4, (198, 1277, 231, 1311.4), 0, -270, 9)],
        extra=[((246.6, 1277, 305.6, 1286.4), 0, 17, HOUT), ((246.6, 1286.6, 305.6, 1303), 0, 12, HOUT), ((246.6, 1303.2, 305.6, 1312.6), 0, 7, HOUT), ((198, 1314, 208, 1378.6), 0, 7, HOUT), ((198, 1384.4, 208, 1434.6), 0, 7, HOUT), ((345.4, 1314, 355.4, 1378.6), 0, 7, HOUT), ((345.4, 1384.4, 355.4, 1434.6), 0, 7, HOUT), ((345.4, 1277, 355.4, 1312.6), 0, 10, N), ((347.4, 1279, 353.6, 1310.6), 10, 10.5, ZWART), ((320.4, 1298, 322.4, 1312.6), 0, 20, HOUT)])


@blad(B_189, 'Wijnhuis en laiterie', (-24, 12), 1598)
def _(b, H):
    g = Gevel(b, H, B_189)
    for f in (fig_1, fig_1a, fig_2, fig_2a): f(g)
