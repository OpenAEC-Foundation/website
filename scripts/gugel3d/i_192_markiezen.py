"""Gugel, plaat IV.54: markiezen. Houten luifels en portalen boven een ingang: een leien kap met klokvormige voet, twee gotische
portalen en drie luifels op houten schoren, van voren en van opzij."""
from i_161_tuinhuis import *
from i_158_woon_en_tuinhuis import gevuld, delen_h
from i_159_geveltoppen import onder_dak, strook_dak
from i_78_zichtbare_kappen import balk_78, dek_78, muur_78, diep_78, gording_78
from i_162_klokketorens import vierpas
from loof import acanthus, voluut, steel, wijnblad

B_192 = '226L'


# ---- Hulpfuncties ----
def strook_(c, L, a, b):
    """De strook langs de daklijn, zonder de staarten die ver onder de goot overblijven."""
    return strook_dak(c, L, a, b).intersection(box(-9e3, -9e3, 9e3, L[-1][1]+90))


def spits_(c, w, onder, geb, top, n=14):
    """Een opening onder een flauwe spitsboog: halve breedte w, geboorte `geb` en punt `top`."""
    h = geb-top; R = (h*h+w*w)/(2*w); a = math.asin(min(1, h/R)); P = [(R-R*math.cos(a*i/n), geb-R*math.sin(a*i/n)) for i in range(n+1)]
    return Polygon([(c-w, onder), *[(c-w+x, y) for x, y in P], *[(c+w-x, y) for x, y in P[::-1][1:]], (c+w, onder)])


def dakje(g, c, L, voor, achter, b, h, mat=LEI, vorm='recht', dik=2.4, nok=LOOD):
    """Een kap haaks op de gevel langs L = [(halve breedte, y), ...], met per knik een eigen uitsprong van de achterkant: achter(a) voor de halve breedte a."""
    for s in (-1, 1):
        for (a, y), (d, z) in zip(L, L[1:]): u = achter((a+d)/2) if callable(achter) else achter; dakschild(g, [(c+s*a, voor, y), (c+s*d, voor, z), (c+s*d, u, z), (c+s*a, u, y)], b, h, mat, vorm, dik, buiten=(s*.8, .02))
    if nok: k = (L[1][1]-L[0][1])/L[1][0]; bk(g, [(c-4, L[0][1]+4*k-1.6), (c-1.4, L[0][1]-2.6), (c+1.4, L[0][1]-2.6), (c+4, L[0][1]+4*k-1.6), (c+4, L[0][1]+4*k), (c, L[0][1]), (c-4, L[0][1]+4*k)], voor+.3, (achter(0) if callable(achter) else achter)-.3, nok)


def ranken_uit(naam, V, leeg):
    """Het getekende rankwerk in de driehoek V: alles tussen de lijnen is blad of steel, op de velden na waar een punt uit `leeg` in ligt."""
    v = Polygon(V); D = lijnwerk(B_192, naam, v.bounds, klein=.5, dik=.05); W = [d for d in delen(v.difference(unary_union(D))) if d.area > 1.2]
    return [(d.buffer(.45), d.buffer(-.55)) for d in W if d.area > 7 and not any(d.contains(Point(*p)) for p in leeg)]


def eiken_spijl(g, x, y0, y1, u, r=2.):
    """Een gedraaide spijl met bij elk eind twee kralen."""
    P = [(r*.45, y1), (r*.45, y1-3.4), (r*1.1, y1-5.2), (r*.45, y1-7), (r*.5, y1-9.5), (r, y1-11), (r, y0+11), (r*.5, y0+9.5), (r*.45, y0+7), (r*1.1, y0+5.2), (r*.45, y0+3.4), (r*.45, y0)]
    if y1-y0 < 26: P = [(r*.45, y1), (r*.45, (y0+y1)/2+2), (r*1.1, (y0+y1)/2), (r*.45, (y0+y1)/2-2), (r*.45, y0)]
    hals(g, x, u, P, HOUT, 1)


# ---- Fig. 1: de ingang met de klokvormige leien kap ----
C1, V1, D1 = 590., 95., 38.                                             # as, voorvlak van het voorgebouwtje en voorvlak van de deur
L1 = [(0, 250), (28, 306), (56, 360), (84, 410), (108, 449), (130, 480), (150, 502), (172, 522), (202, 544), (234, 565), (268, 586)]
UT = 205.                                                               # het voorste spant


def krulwerk(h, x0, x1, y0, y1, u, ring=True):
    """Het smeedwerk voor het glas van een deurvleugel: een ring met acht krullen."""
    c, m, w = (x0+x1)/2, (y0+y1)/2, (x1-x0)/2; b = lambda P, r=.9: steel(h, P, r, r, u, 1, STAAL)
    if ring: b(cirkelboog(c, m, w*.52, 0, 360, stap=12), 1.2)
    for s in (-1, 1):
        for t in (-1, 1):
            r = w*.24; Y = m+t*(y1-y0)*.36; b(voluut(c+s*w*.5, Y, r, s*t, 270 if t < 0 else 90, 1.3, 22)); b(voluut(c+s*w*.2, Y-t*(y1-y0)*.13, r*.62, -s*t, 90 if t < 0 else 270, 1.1, 18)); b(voluut(c+s*w*.78, m+t*w*.42, r*.6, s*t, 90 if t < 0 else 270, 1.1, 18)); b([(c+s*w*.5, Y+t*r), (c, y0+1 if t < 0 else y1-1)]); b([(c+s*w*.98, m+t*w*.95), (c+s*w*.5, Y+t*r)])
    for y in ([y0+1, y1-1]): b([(x0, y), (x1, y)], 1.1)
    for x in (c,): b([(x, y0), (x, m-w*.52)]); b([(x, m+w*.52), (x, y1)])


def voordeur(g):
    c, u = C1, D1; X0, X1 = c-88, c+88
    bk(g, (X0, 547, X1, 850), u, u-9, HOUT, [box(X0+7, 558, X1-7, 612), box(X0+7, 626, X1-7, 851)]); g.kroon(X0, X1, 626, 'r3+2 k4+3 r2 h3-2', u, diep=4-u, mat=HOUT, links=0, rechts=0)
    bk(g, (X0+6, 557, X1-6, 613), u-5, u-6, GLAS); k = (X1-X0-14)/4
    for i in range(1, 4): bk(g, (X0+7+i*k-1.2, 557, X0+7+i*k+1.2, 613), u-1, u-5, STAAL)
    for i in range(4): x = X0+7+i*k; krulwerk(g, x+2, x+k-2, 560, 610, u-3)
    for s in (-1, 1):
        a, e = sorted((c+s*1, c+s*81)); v = (a+9, 636, e-9, 754); p = (a+20, 774, e-20, 826); q = [(a+7, 774, a+16, 826), (e-16, 774, e-7, 826)]
        bk(g, (a, 626.4, e, 850), u-2, u-8, HOUT, [v, p, *q]); bk(g, box(*v).buffer(.3), u-6, u-7, GLAS); krulwerk(g, *(v[0], v[2]), v[1], v[3], u-4.4); g.omlijst(v, 'o2+1.6', u-2, 1, HOUT, 1)
        m = ((p[0]+p[2])/2, 800); bk(g, box(*p).buffer(.3), u-5, u-7, HOUT)
        g.samen(lambda: [bk(g, box(p[0]+j*2.2, p[1]+j*4.2, p[2]-j*2.2, p[3]-j*4.2), u-4.4+j*.9, u-6, HOUT) for j in range(5)])
        for w in q: bk(g, box(*w).buffer(.3), u-5, u-7, HOUT); x = (w[0]+w[2])/2; [bloemblad(g, x, y, 13, 6, 0, 2, u-5, .5, HOUT) for y in (789, 803, 817)]
        g.kroon(a, e, 772, 'r3+1.6 o4+2 r3 h3-2', u-2, diep=4-u, mat=HOUT, links=0, rechts=0); bk(g, (a, 832, e, 838), u-.6, u-2); g.knop(c+s*6, 768, 1.8, 'o1+2 r.8', u, STAAL)
    bk(g, (c-4, 630, c+4, 850), u+1.4, u-2); bk(g, (c-5.4, 630, c+5.4, 645), u+2.6, u-2); bk(g, (c-5.4, 754, c+5.4, 772), u+2.6, u-2); bol(g, c, 640, 4, 5, hoog=4, uit=u+2.6, mat=HOUT)


def gemetseld(h, v, uit, gaten=(), dik=3.):
    q = h.vorm(v)
    for w in gaten: q = q.difference(h.vorm(w))
    stenen_h(h, q, 6.2, 19., uit, dik, voeg=.8, y0=190)


def gevel_1(g):
    """Het huis: het voorgebouwtje met de ingang en links en rechts een stuk van de terugliggende gevel."""
    c = C1; a = 160.
    for s in (-1, 1):
        x0, x1 = sorted((c+s*a, c+s*300)); m = c+s*228; W = box(m-31, 408, m+31, 588); K = poort(m-30, m+30, 800, 700, 684)
        gemetseld(g, (x0, 312, x1, 852), 0, [W.buffer(9), K, box(x0, 612, x1, 642)]); bk(g, (x0, 312, x1, 852), -3, -26, MORTEL, [W, K]); g.omlijst((m-31, 408, m+31, 588), 'r9 r0-3', 1.4, 1, N, 20)
        venster_h(g, W, 2, [450], -9, 9, 5, 2.2); bk(g, (m-46, 588, m+46, 596), 8, -8, N); g.boogstenen(m, 408+130, 134, 156, 9, 1.6, 111, 69, 1., N, 6)
        g.kroon(x0, x1, 642, 'r3+3 o8+4 r4 r0+2 r9 h6-6', 0, diep=8, mat=N, links=0, rechts=0); bk(g, (x0, 840, x1, 882), 5, -26, N)
        venster_h(g, K, 2, 2, -12, 7, 4); g.boogstenen(m, 684+36.1, 36.5, 46.5, 11, .8, 147, 33, .8, BAK, 6); [bk(g, (m-30+60*i/5-.9, 690, m-30+60*i/5+.9, 800), -4, -6, STAAL) for i in range(1, 5)]; bk(g, (m-35, 800, m+35, 807), 5, -10, N)
        bk(g, (x0, 306, x1, 312), 4, -26, N)
    poort_ = box(c-90, 545, c+90, 860); gemetseld(g, (c-a, 266, c+a, 852), V1, [poort_]); bk(g, (c-a+2, 266, c+a-2, 866), V1-3, V1-20, MORTEL, [poort_])
    def kant(h, l):
        W = [(37, 312, 58, 492), (37, 596, 58, 780)]; gemetseld(h, (0, 266, V1, 852), 0, W); bk(h, (.5, 266, V1-.5, 866), -3, -14, MORTEL, W)
        for v in W: bk(h, v, -8, -9, GLAS); bk(h, (v[0]-3, v[3], v[2]+3, v[3]+6), 3, -10, N)
    wandvlak(g, (c-a, 0), (c-a, V1), kant); wandvlak(g, (c+a, V1), (c+a, 0), kant)
    for A, E in (((c-90, V1-3), (c-90, D1-9)), ((c+90, D1-9), (c+90, V1-3))): wandvlak(g, A, E, lambda h, l: gemetseld(h, (0, 545, l, 852), 0))
    lig(g, c-a+3, c+a-3, V1-4, 0, 190, 266, MORTEL); ommuring(g, [(c+a, -10), (c+a, V1), (c-a, V1), (c-a, -10)], [(20, 188), (20, 203), (16, 206), (9, 213), (5, 217), (3, 219), (3, 240), (6, 243), (6, 250), (2, 256), (0, 267)], N)
    lig(g, c-a-14, c+a+14, V1+14, -10, 189, 192, LOOD); lig(g, c-96, c+96, V1-1, D1-2, 540, 546.5); lig(g, c-a-4, c+a+4, V1+4, 0, 852, 882, N)


def stoep_1(g):
    lig(g, C1-88, C1+88, V1, D1-9, 850, 856, N); lig(g, C1-126, C1+126, 172, V1+4, 852, 867, N); lig(g, C1-146, C1+146, 200, V1+4, 867.2, 882, N)


def draagstijl(g, s):
    """De gebeeldhouwde stijl op een stenen voet, met de zware schoor die het spant draagt."""
    x = C1+s*112; u = V1; f = lambda P, b, m=HOUT: dwars_h(g, x, lambda h: bk(h, P, b, -b, m))
    f([(u, 772), (u+24, 772), (u+24, 780), *[(u+24+22*math.sin(t)**2, 780+70*t/1.571) for t in (1.571*i/10 for i in range(11))], (u+50, 853), (u+50, 882), (u, 882)], 14, N)
    lig(g, x-17, x+17, u+28, u, 764, 773, N); f(pad(f'{u},545 {u+92},545 {u+92},556 B{u+60},560,{u+30},596,{u+22},646 {u+22},764 {u},764'), 8)
    lig(g, x-11, x+11, u+26, u, 628, 634); lig(g, x-10.5, x+10.5, u+25, u, 752, 764); lig(g, x-10, x+10, u+24, u, 690, 696); kop(g, x, 646, 17, u+22, 'blad', HOUT, 1, 0)
    g.lijst([(x-6, 748), (x-6, 700), (x+6, 700), (x+6, 748)], 'o1.6+1.4', u+22, 1, HOUT, 1); acanthus(g, x, 704, 746, 11, u+22, 4, HOUT)
    for t in (-1, 1): dwars_h(g, x+t*8, lambda h: (h.knop(u+80, 556, 8, 'o1.6+1.4 r1.4 k2-1.4 r2 k2+1.4', 0, HOUT) if t < 0 else None, h.krul(u+30, 618, 8, -.5, 1.6, 1, 90, HOUT)))
    g.knop(x, 556, 8, 'o1.6+1.6 r1.2 k1.6-1.4 r2 k2+1.6', u+92, HOUT)


def spant_1(g):
    """Het open topspant voor de kap: makelaar, trekbalk, schoren, twee stijltjes en twee gebogen karbeels."""
    c, u0, u1 = C1, UT, UT-12; D = onder_dak(c, L1, 13, 0); mak = box(c-6.5, 262, c+6.5, 560); trek = box(c-166, 526, c+166, 544)
    vol = houtnet(g, [mak, trek, *[LineString([(c, 372), (c+s*146, 528)]).buffer(6.5, cap_style=2) for s in (-1, 1)]], u0, u1, binnen=D)
    dicht_ = unary_union([mak, *[LineString([(c, 372), (c+s*146, 528)]).buffer(6.5, cap_style=2) for s in (-1, 1)]])
    for s in (-1, 1):                                                   # de gebogen karbeels boven en onder de schoren
        for P, w in (([(c+s*6, 508), (c+s*13, 494), (c+s*24, 479), (c+s*40, 464), (c+s*58, 455), (c+s*78, 450)], 9.5), ([(c+s*5, 392), (c+s*20, 397), (c+s*33, 409), (c+s*43, 426), (c+s*48, 438)], 7)): [bk(g, d, u0-.7, u1+.7) for d in delen(band_h(P, w).difference(dicht_))]
        g.krul(c+s*50, 438, 5.4, u0, 1.8, s, 200, HOUT); g.krul(c+s*13, 489, 4.6, u0, 1.6, s, 90, HOUT)
    for s in (-1, 1):                                                   # biezen op de schoren en de gezaagde einden
        for a, e in (((c+s*14, 382), (c+s*134, 511)),): bk(g, LineString([a, e]).buffer(1.5).difference(mak), u0+.8, u0-1, KOPS)
        romp(g, c+s*76, 4, [(6.6, 452), (6.6, 458), (5, 461), (5, 466)], HOUT, 0, u0-6); hals(g, c+s*76, u0-6, [(6.6, 526), (6.6, 521), (4.4, 517), (3.4, 512), (4.2, 498), (3.2, 484), (3, 478), (5.2, 474), (5.2, 470), (4, 466)], HOUT)
        for x in (52, 100): g.krul(c+s*x*1.02, 535, 6.4, u0-.4, 1.8, s, 90, HOUT) if x > 60 else g.knop(c+s*x, 535, 4, 'o1+1.2 r.8 k1+.6', u0, HOUT)
        for i in range(6): bk(g, (c+s*(60+i*6)-1.6, 532.6, c+s*(60+i*6)+1.6, 537.8), u0+.9, u0-1, KOPS)
        for i in range(5): bk(g, (c+s*(112+i*7)-1.6, 532.6, c+s*(112+i*7)+1.6, 537.8), u0+.9, u0-1, KOPS)
        g.knop(c+s*160, 535, 8.4, 'o1.6+1.6 r1.2 k1.6-1.4 r2 k2+1.6', u0, HOUT); bk(g, (c+s*166-2.5, 523, c+s*166+2.5, 547), u0+1, u1)
        for x, y in ((40, 415), (66, 443), (104, 484)): g.knop(c+s*(x+4), y+1, 3, 'o.8+1 k1+.8', u0+.6, HOUT)
    for y in (300, 330, 356): bk(g, (c-8, y-3, c+8, y+3), u0+1.6, u1)
    for i in range(7): g.knop(c, 404+i*13.5, 3.4, 'o.8+1 k1.4+.8', u0, HOUT)
    for y, r in ((378, 11), (535, 11)): g.knop(c, y, r, 'o2+2.4 r1.4 k2-1.8 r2 k3+2.2', u0, HOUT)
    hals(g, c, u0-6, [(1, 582), (3.6, 577), (5.6, 571), (3, 566), (6, 562), (6, 559)], HOUT)
    # de windveren met een lijstje en krullen bij de knik, en een schulprand op de voet
    for a, b, u in ((-1, 9, 5), (-2.4, 1.6, 7.4), (9, 12, 2.6)): [bk(g, d.intersection(box(*w)), UT+u+5, UT+3) for d in delen(strook_(c, L1, a, b)) for w in ((-9e3, -9e3, c-.05, 9e3), (c+.05, -9e3, 9e3, 9e3))]
    for s in (-1, 1):
        g.krul(c+s*150, 519, 8, UT+8, 3, -s, 120, HOUT); g.krul(c+s*196, 554, 8, UT+8, 3, -s, 120, HOUT)
        for a in (24, 60, 96, 128): steel(g, voluut(c+s*(a+9), float(np.interp(a, *zip(*L1)))+20, 5.2, -s, 180 if s < 0 else 0, 1.1, 20), 1.4, .8, UT+8, 1.2, HOUT)
    for a in (60, 118, 150, 206, 252): y = float(np.interp(a, *zip(*L1))); [lig(g, c+s*a-4, c+s*a+4, UT+3, V1 if a < 160 else 0, y+5, y+14) for s in (-1, 1)]      # de gordingen


def fig_1(g):
    gevel_1(g); voordeur(g); stoep_1(g); draagstijl(g, -1); draagstijl(g, 1); spant_1(g)
    P = [(a, y) for a, y in L1 if a < 160]+[(160, 511)]; dakje(g, C1, P, UT+12, V1, 13, 9, LEI, 'rond', 3); dakje(g, C1, [(160, 511), *[q for q in L1 if q[0] > 160]], UT+12, 0, 13, 9, LEI, 'rond', 3, None)


# ---- Fig. 2: het gotische portaal met de smalle luifel ----
def kruis_2(c):
    D = [box(c-1.3, 156, c+1.3, 203), box(c-17, 174, c+17, 176.8)]; return [unary_union(D+[Point(x+i, y+j).buffer(1.9) for x, y in ((c, 155), (c-18, 175.4), (c+18, 175.4)) for i, j in ((0, -1.6), (-1.6, 0), (1.6, 0), (0, 1.6))])]


def fig_2(g):
    c = 137.; L = [(0, 199), (77, 303)]; k = 104/77; O = poort(c-41, c+41, 470, 338, 327)
    bk(g, (62, 138, 228, 470), 0, -14, N, [O])
    for a, b, u in ((62, 85, 4), (98, 106, 5), (168, 176, 5), (189, 208, 4), (66, 70, 6), (77, 81, 6), (193, 197, 6), (201, 205, 6), (62, 66, 2), (212, 228, 2)): bk(g, (a, 138, b, 470 if a < 90 or a > 180 else 318), u, -1, N)
    for y in (153, 176, 255): g.kroon(62, 228, y+8, 'k2+2 r1 h2.4-1 r1.4 k1.2-1', 3, diep=2, mat=N, links=0, rechts=0)
    g.kroon(62, 228, 470, 'r5+4 o4-2 r2 k2-2', 3, diep=2, mat=N, links=0, rechts=0)
    for r, u in ((6, 5), (3, 2.4)): bk(g, O.buffer(r).intersection(box(0, 0, 999, 470)), u, -8, N, [O.buffer(r-3) if r > 3 else O])
    for s in (-1, 1):                                                   # deurvleugels: staande delen met regels en gehengen
        a, e = sorted((c+s*.4, c+s*41)); v = O.intersection(box(a, 0, e, 470)); delen_h(g, v, 8.2, -8, 4, HOUT, .8); bk(g, (a, 325, e, 470), -11.6, -13, HOUT)
        for y in (346, 392, 435, 462): bk(g, box(a+2, y, e-2, y+8).intersection(v), -6.6, -9, HOUT)
        for y in (353, 398, 442): bk(g, [(c+s*39, y-1.8), (c+s*12, y-1.2), (c+s*8, y-3), (c+s*5, y), (c+s*8, y+3), (c+s*12, y+1.2), (c+s*39, y+1.8)], -5.8, -8, STAAL)
    bk(g, (c-1.6, 329, c+1.6, 470), -5.6, -10); g.knop(c+5, 424, 1.9, 'o1+1.8 r.6', -7, STAAL)
    for i, w in enumerate((68, 80, 93, 106)): lig(g, c-w, c+w, 14+i*9, -14 if not i else 4, 470+i*7.4+(.1 if i else 0), 470+(i+1)*7.4, N)
    # de luifel: twee schoren tegen de muur, een spant met vierpassen en een spitse kap
    for x in (c-48, c+48):
        def schoor(h): bk(h, (6, 291, 12, 378), 4, -4); bk(h, (6, 285, 58, 292.6), 4, -4); paal(h, (10, 372), (50, 291), 6, 3.2, -3.2); bk(h, pad('12,378 12,366 B18,366,26,372,20,380 B16,384,12,382,12,378'), 3, -3); bk(h, pad('46,292 58,292 58,306 B54,302,50,300,46,292'), 3, -3)
        dwars_h(g, x, schoor); hals(g, x, 55, [(2.2, 330), (3, 326), (1.4, 322), (2.2, 316), (1.4, 308), (3, 303), (3, 300)], HOUT); romp(g, x, 4, [(4, 279), (4.6, 281), (4.6, 284), (4, 286)], HOUT, 0, 55)
    D = onder_dak(c, L, 8, 0); bk(g, (c-52, 284.6, c+52, 292), 58, 51); houtnet(g, [box(c-2.8, 206, c+2.8, 258), box(c-40, 249, c+40, 254.5)], 57, 52, binnen=D); T = onder_dak(c, L, 7, 0).intersection(box(c-40, 0, c+40, 250))
    bk(g, T, 55.6, 53, HOUT, [box(c-3, 200, c+3, 251), *[vierpas(c+s*11, 239, 7) for s in (-1, 1)], *[Polygon([(c+s*3.8, 215), (c+s*3.8, 228), (c+s*12, 229)]) for s in (-1, 1)], *[Polygon([(c+s*21, 246.5), (c+s*32, 246.5), (c+s*21.5, 233)]) for s in (-1, 1)]])
    for s in (-1, 1): g.lijst(cirkelboog(c+s*11, 239, 9.2, 0, 360, stap=15)[::-1], 'o1.6+1.2', 55.6, 1, HOUT, 1)
    romp(g, c, 4, [(3.4, 256), (3.4, 259), (1.6, 261), (1.6, 262)], HOUT, 0, 54.5); hals(g, c, 54.5, [(.3, 269), (2, 266), (3, 263), (1.6, 261)], HOUT)
    for a, b, u in ((-1, 5, 62), (-1.6, 1, 63.4), (5, 7, 60)): [bk(g, d.intersection(box(*w)), u, 57.2) for d in delen(strook_(c, L, a, b)) for w in ((-9e3, -9e3, c-.05, 9e3), (c+.05, -9e3, 9e3, 9e3))]
    dakje(g, c, L, 61, 0, 9, 6.4, LEI, 'recht', 2.2); delen_h(g, onder_dak(c, L, 6, 0).intersection(box(c-50, 0, c+50, 326)).difference(O.buffer(6)), 8.4, 7, 2, HOUT)
    for x in (c-40, c, c+40): y = 199+abs(x-c)*k; lig(g, x-2.6, x+2.6, 57, 0, y+4+2*k, y+11+2*k)
    kruisblad(g, c, 56, kruis_2(c), 1.6)


# ---- Fig. 3: luifel met een lessenaarsdak, van opzij ----
KN3 = .4142; Y3 = lambda x: 900+(x-137)*KN3                              # de bovenkant van het dakje
LEEG_3A = [(q[0]/7+157.6, q[1]/7+930.6) for q in ((192, 162), (193, 255), (464, 347), (177, 362), (120, 508), (418, 505), (284, 497), (165, 610), (280, 661), (412, 684), (691, 688), (500, 625), (574, 622), (633, 640), (570, 343), (745, 402), (828, 460), (622, 517), (739, 525), (762, 648), (916, 680), (992, 556), (1097, 567), (1080, 612), (1247, 684), (1414, 673), (992, 661), (1198, 636), (165, 134), (490, 424), (560, 500), (88, 178), (64, 452), (113, 505), (78, 597), (104, 550), (1218, 664), (923, 508))]
LEEG_3B = [(q[0]/9+158.9, q[1]/9+1062.9) for q in ((217, 145), (90, 240), (95, 710), (125, 480), (105, 530), (225, 515), (520, 140), (225, 84), (155, 98), (150, 150), (322, 112))]


def zij_3(g):
    """Een schoor van opzij: muurstijl, ligger, keper, voorste stijltje, twee doorbroken driehoeken en de gezwenkte onderkant."""
    rand = [(296, 1062), (290, 1067), (285, 1073), (279, 1075), (272, 1083), (262, 1089), (254, 1096), (250, 1105), (245, 1115), (232, 1123), (228, 1131), (221, 1132), (216, 1142), (208, 1151), (200, 1157), (188, 1162), (178, 1170), (170, 1181), (164, 1188), (163, 1193), (160, 1200)]
    a, b = 8, -8; bk(g, (137, 912, 159, 1210), a, b); bk(g, [(159, 1039), (401, 1039), (402, 1035), (434, 1049), (432, 1053), (420, 1060), (412, 1057), (408, 1059), (353, 1059), (350, 1062), (159, 1062)], a-.6, b+.6); bk(g, (378, Y3(389)+16, 400, 1062), a+1, b-1)
    bk(g, [(137, Y3(137)+8.2), (481, Y3(481)+8.2), (481, Y3(481)+18), (476, Y3(476)+21), (450, Y3(450)+20), (446, Y3(446)+23), (137, Y3(137)+23)], a-.3, b+.3)
    A, E = Polygon([(159.2, 932.5), (377.8, 1022), (377.8, 1038.8), (159.2, 1038.8)]), Polygon([(159.2, 1062.2), (264, 1062.2), (159.2, 1167)]); bk(g, Polygon([(264, 1062.2), *rand, (159.2, 1200), (159.2, 1167)]), a-1, b+1)
    for v, naam, leeg, V in ((A, '3a', LEEG_3A, [(159, 932), (377, 1031), (159, 1031)]), (E, '3b', LEEG_3B, [(160, 1064), (256, 1064), (160, 1156)])):
        n = v.buffer(-5, join_style=2, mitre_limit=9); bk(g, v, 4, -4, HOUT, [n]); bk(g, n.buffer(.2), -2.6, -4, NOTEN); W = ranken_uit(naam, V, leeg); r = v.buffer(-2.4, join_style=2, mitre_limit=9); bk(g, r, 5.4, 3.6, HOUT, [n.buffer(1, join_style=2, mitre_limit=9)])
        for d, e in W: [bk(g, q, .6, -2.8, HOUT) for q in delen(d.intersection(n).buffer(-.08).buffer(.06))]; [bk(g, q, 1.8, .5, HOUT) for q in delen(e.intersection(n.buffer(-.3)).buffer(-.08).buffer(.06))]
    for x, y in ((148, 926), (389, 1026)):                                # het blaadje onder aan een stijl
        top = y+34; [bk(g, wentel_(schaal_(Point(x+i*5.6, top-15).buffer(1, quad_segs=6), 4.4, 8.4), i*-24, origin=(x, top-20)), a+3.4, a) for i in (-1, 1)]; bk(g, [(x-4, top-14), (x+4, top-14), (x+2.6, top-6), (x, top), (x-2.6, top-6)], a+4.6, a); g.knop(x, top-26, 2.6, 'o1+1.2 r.6', a, HOUT)
    bk(g, pad('137,1210.4 158,1210.4 160,1213 160,1219 156,1222.6 152,1223.4 B153,1234,149,1240,140.6,1245.4 B142.5,1251,140.5,1257,137,1257.6'), a+1, b-1, N)


def fig_3(g):
    muur_78(g, (100, 884, 136.8, 1290), 22, -122, 7, 12.3); zij_3(g); i = len(g.b.d); zij_3(g); g.b.d[i:] = [{'g': g.b.d[i:], 'm': [1, 0, 0, 0, 0, 1, 0, 100, 0, 0, 1, 0]}]
    dek_78(g, (137, Y3(137)+8), (499, Y3(499)+8), 14, -114, 3, 12); dek_78(g, (137, Y3(137)+5), (500, Y3(500)+5), 15.5, -115.5, 1.4, 30, LOOD, .1)
    for x in (150, 206, 262, 318, 372, 440): gording_78(g, x, Y3(x)+18, 9, 9, 14, -114, 22.5)
    v = gevuld(B_192, 'rand3', (136, 888, 512, 1064), klein=1.).intersection(Polygon([(138, Y3(138)-22), (520, Y3(520)-22), (520, Y3(520)+9), (484, Y3(484)+9), (484, Y3(484)+3), (138, Y3(138)+3)]))
    v = Polygon(max(delen(unary_union([v, box(137.4, 889, 142, Y3(138)+3), LineString([(138, Y3(138)+1.4), (505, Y3(505)+1.4)]).buffer(1.6, cap_style=2)])), key=lambda d: d.area).exterior).buffer(0).intersection(Polygon([(100, 800), (560, 800), (560, Y3(560)+2.6), (100, Y3(100)+2.6)]))
    for u in (17.6, -116): bk(g, v, u, u-2.2, HOUT); bk(g, [(137, Y3(137)), (500, Y3(500)), (497, Y3(497)+9), (137, Y3(137)+9)], u+1.2, u-2.4)


# ---- Fig. 4: het gotische portaal met de houten topgevel, en van opzij ----
C4 = 878.; L4 = [(0, 965), (162, 1199)]; P4 = 49.                          # as, daklijn en voorvlak van de muurdammen


def luifel_4(g, half=False):
    """De kap op de twee muurdammen: spant met spitse boog, makelaar en gesneden zwikken; `half` geeft alleen de rechterhelft tot de hoogte waar het zijaanzicht is afgebroken."""
    c, U = C4, P4+44; D = onder_dak(c, L4, 15, 0); kap = 1055. if half else 965.; knip = box(c if half else -9e3, kap if half else -9e3, 9e3, 9e3); t0 = 162*(kap-965)/234; S = (1,) if half else (-1, 1); z = lambda v, a, b, mat=HOUT, w=(): bk(g, g.vorm(v).intersection(knip), a, b, mat, w)
    bin_ = spits_(c, 91, 1172, 1166, 1054); rug = spits_(c, 101, 1172, 1166, 1042); z(rug.difference(bin_), U, U-14); z(rug.difference(spits_(c, 98.6, 1172, 1166, 1045)), U+1.8, U-1); z(spits_(c, 93.4, 1172, 1166, 1051.4).difference(bin_), U+1.4, U-1)
    veld = D.difference(rug.buffer(.1)).intersection(box(c-129, 0, c+129, 1171.9)); mak = Polygon([(c-6.5, 1043), (c-6.5, 1000), (c-3, 992), (c, 984), (c+3, 992), (c+6.5, 1000), (c+6.5, 1043)]); z(mak, U-1, U-11); z(box(c-1.4, 1002, c+1.4, 1038), U, U-2, NOTEN)
    R = [Point(c+s*111, 1161.5).buffer(8.6) for s in (-1, 1)]; z(veld.difference(mak), U-7, U-10, HOUT, [d for d in R]); z(veld.difference(mak).difference(veld.buffer(-2.4, join_style=2)), U-3, U-8, HOUT, [d.buffer(2) for d in R])
    for s in S:
        x = c+s*111; z(Point(x, 1161.5).buffer(11).difference(Point(x, 1161.5).buffer(8)), U-1.6, U-10); z(Point(x, 1161.5).buffer(8.4).difference(vierpas(x, 1161.5, 7.4)), U-3.6, U-7); z(Point(x, 1161.5).buffer(8.2), U-9, U-10.4, NOTEN)
        for P, k in () if half else (((20, 1036, 8, 90), 1), ((13, 1018, 5, 90), -1), ((32, 1047, 5.4, 60), -1)): steel(g, voluut(c+s*P[0], P[1], P[2], s*k, P[3], 1.4, 26), 1.7, .8, U-6, 1.2, HOUT)
        if not half: steel(g, [(c+s*9, 1041), (c+s*13, 1026), (c+s*10, 1008), (c+s*11, 1003)], 1.6, .8, U-6, 1.2, HOUT); steel(g, [(c+s*24, 1044), (c+s*33, 1046), (c+s*42, 1054), (c+s*50, 1062)], 1.6, .6, U-6, 1.2, HOUT)
        for i, a in enumerate((70, 55, 38)): x_, y_ = c+s*(62+i*16), 1078+i*20; bloemblad(g, x_, y_, 11, 4.6, s*(180-a), 2, U-6.6, .6, HOUT)
        z((x-24, 1171.9, x+24, 1175), U+4, 0); z((x-22, 1175, x+22, 1181), U+2, 0); z((x-20, 1181, x+20, 1184.4), U, 0)                 # de plaat op de muurdam
        def schoor(h): bk(h, pad(f'{P4},1184.4 {P4+42},1184.4 {P4+40},1194 {P4+36},1196 B{P4+33},1204,{P4+22},1206,{P4+20},1218 {P4+17},1222 {P4+14},1222 B{P4+12},1232,{P4+4},1234,{P4+4},1248 {P4},1250'), 7.6, -7.6)
        dwars_h(g, x, schoor); bk(g, (x-4.4, 1186, x+4.4, 1198), P4+42, P4+38); bloemblad(g, x, 1197, 10, 7, 0, 2, P4+42, .4, HOUT)
        for t in (-1, 1): g.draai(x+t*5.4, 1246, 1.7, 'r3 t1.4+.8 r14 t1.4+.8 r14 t1.4+.8 r4', P4+9, mat=HOUT)
    for a, b, u in ((-1, 7, 7), (-2, .8, 9), (9.6, 12, 4)): z(strook_(c, L4, a, b), U+u, U-2)
    z(strook_(c, L4, 7, 14.6), U-.6, U-9)
    for s in S: dakschild(g, [(c+s*t0, U+6, kap), (c+s*162, U+6, 1199), (c+s*162, 0, 1199), (c+s*t0, 0, kap)], 900, 17.6, HOUT, 'recht', 3.4, buiten=(s*.8, .02)); bk(g, [(c+s*162, 1199.4), (c+s*158.4, 1193.6), (c+s*150, 1196), (c+s*146, 1202), (c+s*152, 1204)], U+4, 0)
    if half: return
    bk(g, [(c-5, 970.6), (c-1.6, 961.6), (c+1.6, 961.6), (c+5, 970.6), (c, 965)], U+6.4, -.3, LOOD)
    for s in (-1, 1): steel(g, voluut(c+s*8.6, 967, 5, -s, 200 if s > 0 else -20, 1.3, 24), 1.5, .8, U+6, 1.3, HOUT)
    K = [max((d for d in delen(gevuld(B_192, 'kruis4', (856, 906, 900, 958), klein=.6))), key=lambda d: d.area)]; K = [schuif_(d, c-(d.bounds[0]+d.bounds[2])/2, 0).simplify(.1) for d in K]; kruisblad(g, c, U+1, K, 3, HOUT); hals(g, c, U+1, [(4.6, 968), (3, 962), (4.6, 957.6), (2.2, 953), (1.8, 935)], HOUT)


def tooglicht(g, u):
    """Het bovenlicht: vijf spitsboogjes met glas in lood in een houten raam."""
    c = C4; v = spits_(c, 66, 1163, 1163, 1078); X = [-58.6, -34, -11.6, 11.6, 34, 58.6]; top = [1141, 1098, 1082, 1098, 1141]; G = []
    for a, e, t in zip(X, X[1:], top): m = c+(a+e)/2; w = (e-a)/2-2.6; r = min(w*1.35, 1160-t); G.append(spits_(m, w, 1160, t+r, t))
    for s in (-1, 1): G.append(Polygon([(c+s*37, 1136), (c+s*37, 1112), (c+s*45, 1119), (c+s*52, 1130)]).buffer(-.5))
    bk(g, v, u, u-6, HOUT, G); bk(g, v.buffer(12, join_style=2).difference(v.buffer(.05)).intersection(box(c-90, 0, c+90, 1162.6)), u-1, u-5.4, HOUT); [bk(g, q.buffer(1.8).difference(q), u+1.4, u-1) for q in G]
    N_ = unary_union([LineString([(c-140+i*7.6-60*s, 1070), (c-140+i*7.6+60*s, 1166)]).buffer(.5) for i in range(-10, 48) for s in (-1, 1)])
    for q in G: bk(g, q.buffer(.3), u-4, u-4.8, GLAS); [bk(g, d, u-3, u-4.2, LOOD, klein=.1) for d in delen(N_.intersection(q))]


def deur_4(g, u):
    c = C4; bk(g, (c-66, 1163, c+66, 1185), u+4, u-6, HOUT); g.kroon(c-66, c+66, 1174, 'k3+2.4 r2 h3-2', u+4, diep=4-u, mat=HOUT, links=0, rechts=0); bk(g, (c-6, 1185, c+6, 1407), u+4, u-6); bk(g, (c-2.4, 1185, c+2.4, 1392), u+6, u+3)
    for x in (c-69, c+69): bk(g, (x-3.4, 1163, x+3.4, 1407), u+2, u-6)
    for s in (-1, 1):
        a, e = sorted((c+s*6.2, c+s*66)); v = box(a+8, 1193, e-7, 1325); v = v.difference(Polygon([(c+s*60, 1190), (c+s*60, 1207), (c+s*54, 1197), (c+s*46, 1192)])); p = (a+10, 1343, e-9, 1384)
        bk(g, (a, 1185.2, e, 1407), u, u-6, HOUT, [v, p]); bk(g, v.buffer(.3), u-4.4, u-5.2, GLAS); g.lijst([(q[0], q[1]) for q in list(v.exterior.coords)[:-1]] if v.exterior.is_ccw is False else [(q[0], q[1]) for q in list(v.exterior.coords)[:-1]][::-1], leden_neg('o2+1.4'), u, 1, HOUT, 1)
        x0, y0, x1, y1 = v.bounds; n = 4; d = (x1-x0)/n; m = round((y1-y0)/d); t = (y1-y0)/m
        L = [LineString([(x0-j*d, y0), (x0-j*d+m*d, y1)]) for j in range(-n, m+1)]+[LineString([(x0+j*d, y0), (x0+j*d-m*d, y1)]) for j in range(0, n+m+1)]
        [bk(g, k_, u-1.4, u-4) for k_ in delen(unary_union([q.buffer(1., cap_style=2) for q in L]).intersection(v.buffer(.2)))]
        for i in range(n+1):
            for j in range(m+1): (0 < i < n and 0 < j < m) and g.knop(x0+i*d, y0+j*t, 2.6, 'o.8+.9 k1.2+.7', u-1.4, HOUT)
        for i in range(n):
            for j in range(m): g.knop(x0+(i+.5)*d, y0+(j+.5)*t, 2.6, 'o.8+.9 k1.2+.7', u-1.4, HOUT)
        bk(g, box(*p).buffer(.2), u-4, u-5.6); g.omlijst(p, leden_neg('o3+1.8'), u, 1, HOUT, 1); bk(g, box(*p).buffer(-7, join_style=2), u-1.4, u-4.2); g.omlijst(box(*p).buffer(-7, join_style=2).bounds, leden_neg('o2+1.2'), u-1.4, 1, HOUT, 1)
        g.kroon(a, e, 1337, 'k2+1.6 r2 h3-1.4', u, diep=4-u, mat=HOUT, links=0, rechts=0); bk(g, (a, 1392, e, 1407), u+2, u-2); g.knop(c+s*10.5, 1290, 1.8, 'o1+2 r.6', u, STAAL)


def plan_4(g):
    """De plattegrond onder de gevel, als lage muren in het vlak van de plaat."""
    c = C4
    for s in (-1, 1): P = [(c+s*x, y) for x, y in ((73, 1457), (67, 1457), (67, 1479), (74, 1481), (76, 1487), (82, 1488), (85, 1492), (88, 1499), (98, 1499), (98, 1546), (130, 1546), (130, 1499), (156, 1499), (156, 1482), (148, 1466), (134, 1452), (112, 1444), (92, 1439), (84, 1455))]; bk(g, P, 22, 2, N)
    bk(g, (c-150, 1440, c+150, 1546), 2, 0, BETON); bk(g, (c-73, 1449.5, c+73, 1455), 14, 2, HOUT)
    for s in (-1, 1): bk(g, (c+s*16, 1455, c+s*60, 1457.6), 14, 2, HOUT); bk(g, [(c+s*4, 1449), (c+s*4, 1463), (c+s*2, 1466), (c, 1466), (c, 1446), (c+s*2, 1446)], 18, 2, HOUT)


def fig_4(g):
    c = C4; T = spits_(c, 96, 1408, 1166, 1048); M = Polygon([(722, 1420), (722, 1290), (740, 1290), (740, 1130), (770, 1130), (770, 1040), (806, 1040), (806, 985), (950, 985), (950, 1040), (986, 1040), (986, 1130), (1016, 1130), (1016, 1290), (1034, 1290), (1034, 1420)])
    stenen_h(g, M.difference(T).difference(box(752, 1184, 1007, 1420).difference(box(783, 1184, 975, 1420))), 19.4, 46., 0, 4, N, 1.2, y0=985); bk(g, M, -4.2, -66, MORTEL, [T])
    for i, (w, u) in enumerate(((96, 0), (88, -9), (81, -18), (75, -28))):  # de dagkant in vier sprongen met kwartholten en een kraal
        a, b = spits_(c, w, 1392, 1166, 1166-w*1.228), spits_(c, w-7.4 if i < 3 else 72, 1392, 1166, 1166-(w-7.4 if i < 3 else 72)*1.228); bk(g, a.difference(b), u-3, -66, N); q = [(x, y) for x, y in list(b.exterior.coords)[:-1]]
        g.lijst(q, [(0, 0), (0, 1), *[(2.4-2.4*math.cos(t), 1+2.6*math.sin(t)) for t in (math.pi*j/6 for j in range(7))], (5.4, 0)], u-3, 0, N, 4-u)
        for s in (-1, 1): bk(g, (min(c+s*w, c+s*(w-7)), 1392, max(c+s*w, c+s*(w-7)), 1408), u+3, -66, N)
    tooglicht(g, -46); deur_4(g, -46)
    for s in (-1, 1):
        x = c+s*111; stenen_h(g, box(x-15, 1184.6, x+15, 1408), 19.4, 60., P4, 6, N, 1.2, y0=1184.6); bk(g, (x-14.6, 1184.6, x+14.6, 1408), P4-1, -2, N); bk(g, (x-18, 1396, x+18, 1420), P4+4, -2, N)
    bk(g, (712, 1408.2, 1044, 1420), 66, -66, N); bk(g, (724, 1420.2, 1034, 1432), 88, -66, N); luifel_4(g); plan_4(g)


def fig_4a(g):
    def doe(h): x = C4+111; stenen_h(h, box(x-15, 1184.6, x+15, 1334), 19.4, 60., P4, 6, N, 1.2, y0=1184.6); bk(h, (x-14.6, 1184.6, x+14.6, 1334), P4-1, 2, N); luifel_4(h, True)
    keer_h(g, -90, (C4+162, 0), (680+P4, 30), doe)


# ---- Fig. 5: luifel met spijlen, van opzij ----
def zij_5(g):
    a, b = 7, -7; dk = lambda x: 1080+(581-x)*.3069; rg = lambda x: 1093+(581-x)*.2944                     # dak en onderkant van de keper
    bk(g, (570, 1092, 580, 1322), a, b); bk(g, [(560, 1322), (580, 1322), (580, 1364), (577, 1357), (577, 1349), (572, 1343), (572, 1338), (565, 1336), (565, 1327)], a+2, b-2, N); balk_78(g, (221, 1190), (580, 1190), 9.4, a-.5, b+.5)
    bk(g, [(570, rg(570)-9), (330, rg(330)-3.4), (330, rg(330)+1.6), (350, rg(350)+3), (570, rg(570)+3)], a-.6, b+.6); bk(g, [(343, 1160), (351, 1159), (579.6, 1299), (579.6, 1311), (571, 1306.6)], a-1.2, b+1.2)
    bk(g, [(190, dk(190)+3), (320, dk(320)+3), (320, dk(320)+10), (236, 1186), (221, 1195), (205, 1202), (190, 1204)], a-.8, b+.8)
    # de lijstjes langs de driehoeken en de spijlen
    A = Polygon([(364, 1168), (569.8, rg(570)+3.2), (569.8, 1185), (391, 1185)]); E = Polygon([(405, 1195), (569.8, 1195), (569.8, 1292)])
    for v in (A, E): n = v.buffer(-4.4, join_style=2, mitre_limit=9); bk(g, v, 4, -4, HOUT, [n]); bk(g, n.buffer(1.4, join_style=2, mitre_limit=9), 5, -5, HOUT, [n.buffer(.1, join_style=2, mitre_limit=9)])
    for i in range(13):
        x = 391.5+i*13.75; ys = [y for y in A.buffer(-4.4, join_style=2).intersection(LineString([(x, 0), (x, 2000)])).bounds[1::2]]; ys and eiken_spijl(g, x, ys[0]-.3, ys[1]+.3, 0)
        q = E.buffer(-4.4, join_style=2).intersection(LineString([(x, 0), (x, 2000)])); not q.is_empty and q.length > 9 and eiken_spijl(g, x, q.bounds[1]-.3, q.bounds[3]+.3, 0)
    for x, y in ((243, 1190.4), (380, 1190.4), (576, 1190.4)): [g.knop(x, y, 2.8, 'k1.4+1.6', a-.4 if x < 570 else a, STAAL)]
    # korte klampen om de voorste gording
    for P in ([(293, 1184.6), (295, 1180), (314, 1174), (314, 1184.6)], [(329, 1170), (334, 1170), (353, 1182), (353, 1184.6), (329, 1184.6)]): bk(g, P, a-2, b+2)


def fig_5(g):
    muur_78(g, (581.2, 1060, 612, 1366), 24, -124, 7, 10.3); zij_5(g); i = len(g.b.d); zij_5(g); g.b.d[i:] = [{'g': g.b.d[i:], 'm': [1, 0, 0, 0, 0, 1, 0, 100, 0, 0, 1, 0]}]
    dk = lambda x: 1080+(581-x)*.3069
    for x0, y0, x1, y1 in ((571, 1088, 581, 1107), (314.5, 1172, 328.5, 1186)): v = box(x0, y0, x1, y1); v = v.difference(Polygon([(500, dk(500)+3.4), (600, dk(600)+3.4), (600, 1000), (500, 1000)])); bk(g, v, 18, -118, KOPS)
    dek_78(g, (188, dk(188)+3), (580.6, dk(580.6)+3), 18, -118, 2.4, 14); dek_78(g, (187, dk(187)+.6), (580.6, dk(580.6)+.6), 19.4, -119.4, 1.2, 49, LOOD, .1)
    for u in (19.4, -15, -50, -85, -118): balk_78(g, (187, dk(187)-1.4), (580.6, dk(580.6)-1.4), 2.6, u, u-2, mat=LOOD)
    bk(g, pad('186,1201 191,1199 191,1222 188,1222 188,1212 B184,1213,180,1208,181,1203 183,1203 B183,1207,185,1209,188,1208 188,1202'), 19.4, -119.4, LOOD)


# ---- Fig. 6: luifel met een topgevel op twee schoren ----
C6 = 387.; L6 = [(0, 1297), (327, 1456)]; U6 = 112.                      # as, daklijn en voorvlak


def zijschoor_6(h):
    """Een schoor van opzij, in dezelfde trant als figuur 3; x is de afstand tot de muur."""
    bk(h, (0, 1440, 15, 1576), 10, -10); bk(h, (15, 1447, U6-14, 1463), 8, -8); rand = pad(f'{U6-20},1463 {U6-28},1470 {U6-32},1476 B{U6-44},1480,{U6-50},1492,{U6-52},1504 {U6-58},1508 B{U6-70},1520,{U6-84},1528,{U6-90},1546 15,1566')
    bk(h, [(15, 1463), *rand], 7, -7, HOUT, [Polygon([(22, 1470), (62, 1470), (22, 1516)])]); bk(h, [(21, 1469), (63, 1469), (21, 1518)], 2, -2, NOTEN)
    steel(h, voluut(33, 1484, 8, 1, 90, 1.5, 28), 1.6, .8, 0, 2.6, HOUT)
    bk(h, pad('0,1576.4 16,1576.4 18,1579 18,1585 14,1588 B15,1594,8,1600,0,1606'), 11, -11, N)


def rank_6(g, u):
    """De rechterhelft van het gesneden veld: twee krullen met klimopblad en ranken in de hoeken."""
    c = C6; b = lambda P, r0=2.2, r1=1.2: steel(g, P, r0, r1, u, 1.2, HOUT); bl = lambda x, y, r, a, n=5: wijnblad(g, c+x, y, r, a, n, 58, u+.6, HOUT, .66)
    b([(c+66, 1440.5), (c+58, 1434), *voluut(c+38, 1403, 27.6, -1, -40, 1.25, 40)], 2.6, 1.2); b([(c+64, 1440.5), (c+72, 1432), (c+79, 1420), *voluut(c+98, 1423.5, 17.6, 1, 170, 1.2, 34)], 2.4, 1.1)
    b([(c+118, 1440.5), (c+125, 1432), *voluut(c+137, 1435, 6.6, 1, 150, 1.2, 24)], 1.8, .9); b([(c+146, 1440.4), (c+155, 1436), (c+168, 1440)], 1.4, .6); b([(c+20, 1382), (c+14, 1374), *voluut(c+15, 1384, 4.4, -1, 100, 1.1, 20)], 1.6, .8)
    b([(c+66, 1404), (c+68, 1392), (c+76, 1396), (c+86, 1404)], 1.6, .7); b([(c+14, 1434), (c+17, 1424), (c+22, 1430)], 1.4, .7); b([(c+80, 1440), (c+92, 1436)], 1.4, .7)
    for x, y, r, a, n in ((33, 1396, 13.5, -58, 5), (45, 1400, 13.5, 40, 5), (40, 1411, 13.5, 172, 5), (101, 1420, 9.6, 48, 5), (91, 1428, 9.6, -128, 5), (74, 1399, 8, 12, 3), (12, 1371, 9, 34, 3), (128, 1428, 6, 60, 3), (22, 1440, 6.4, 20, 3), (150, 1440, 5, 60, 3)): bl(x, y, r, a, n)
    for x, y in ((38, 1403), (97, 1424)): bol(g, c+x, y, 2.6, 2.6, hoog=3, uit=u, mat=HOUT)


def fig_6(g):
    c = C6; k = 159/327; R_ = 253.; my = 1508+R_
    # de muur met de getoogde doorgang
    O = lambda r: Point(c, my).buffer(r, quad_segs=48).intersection(box(c-125.5-(r-R_)*.5, 0, c+125.5+(r-R_)*.5, 1541)).union(box(c-125.5-(r-R_)*.5, 1541, c+125.5+(r-R_)*.5, 1612)); boog_ = Polygon([(c, my), *cirkelboog(c, my, 289, 119.6, 60.4)]).difference(Point(c, my).buffer(R_, quad_segs=48))
    M = onder_dak(c, L6, 12, 0).intersection(box(c-268, 0, c+268, 1606)); stenen_h(g, M.difference(O(R_)).difference(boog_.buffer(.4)), 7.4, 24, 0, 3, voeg=.8, y0=1300); bk(g, M, -3.2, -26, MORTEL, [O(R_)])
    for i in range(27):
        a, e = 119.6-59.2*i/27, 119.6-59.2*(i+1)/27; f = (271, ) if i % 2 else (262, 280); G = [253.2, *f, 289]
        for r0, r1 in zip(G, G[1:]): bk(g, Polygon([*cirkelboog(c, my, r0+.4, a, e), *cirkelboog(c, my, r1-.4, e, a)]).buffer(-.35), 1, -10, BAK)
    bk(g, O(R_), -4, -16, HOUT, [O(R_-6)]); bk(g, O(R_-6), -9, -18, HOUT, [O(R_-10)]); bk(g, O(R_-10), -14, -16, HOUT); [bk(g, box(c+x-1.2, 1500, c+x+1.2, 1606).intersection(O(R_-10)), -12.6, -14.4, HOUT) for x in (-90, -60, -30, 0, 30, 60, 90)]; bk(g, (c-268, 1606, c+268, 1612), 6, -26, N)
    # het spant: stijltjes, trekbalk, makelaar, keper met rozetten en het gesneden veld
    a, b = U6, U6-14; D = onder_dak(c, L6, 4, 0); H_ = [box(c+s*235.5-9.5, 1410, c+s*235.5+9.5, 1500) for s in (-1, 1)]+[box(c-8, 1300, c+8, 1447), box(c-227, 1447, c+227, 1463)]+[LineString([(c, 1297+39), (c+s*240, 1297+39+240*k)]).buffer(14, cap_style=2) for s in (-1, 1)]; houtnet(g, H_, a, b, binnen=D)
    V = onder_dak(c, L6, 53.4, 0).intersection(box(c-230, 0, c+230, 1446.8)).difference(box(c-8.1, 0, c+8.1, 1500))
    for v in delen(V):
        n = v.buffer(-3.4, join_style=2, mitre_limit=9); bk(g, v, a-3, b+3, HOUT, [n]); bk(g, n.buffer(.3), b+4, b+3, NOTEN); bk(g, v.buffer(-1.6, join_style=2, mitre_limit=9), a-1.6, a-4, HOUT, [n.buffer(.6, join_style=2, mitre_limit=9)])
    beide(g, c, lambda: rank_6(g, b+4.4))
    for s in (-1, 1):
        for i in range(19):                                              # om en om een vierbladige bloem en een nop op de keper
            x = c+s*(20+i*11.7); y = 1297+39+abs(x-c)*k
            if i % 2 == 0: bk(g, wentel_(vierpas(x, y, 4.6), 26*s, origin=(x, y)), a+1.4, a-1); g.knop(x, y, 1.6, 'k1+1', a+1.2, HOUT)
            else: g.knop(x, y, 2.2, 'k1.6+1.4', a, HOUT)
        for o in (25.4, 50.6): paal(g, (c+s*8, 1297+o+8*k), (c+s*226, 1297+o+226*k), 2.6, a+1.6, a-1)
        x = c+s*235.5; bk(g, (x-2, 1430, x+2, 1482), a+1, a-1, NOTEN); g.knop(x, 1456, 3, 'o1+1.2 r.6', a+1, HOUT); dwars_h(g, x, zijschoor_6)
        for t in (-1, 1): bk(g, wentel_(schaal_(Point(x+t*5, 1506).buffer(1, quad_segs=6), 4.4, 8.6), -t*24, origin=(x, 1500)), a, b)
        bk(g, [(x-4, 1500), (x+4, 1500), (x+2.6, 1514), (x, 1521), (x-2.6, 1514)], a+1, b-1); g.knop(x, 1498, 3, 'o1+1.2 r.6', a, HOUT)
    bk(g, (c-1.8, 1322, c+1.8, 1366), a+1, a-1, NOTEN); g.knop(c, 1343, 2.6, 'o1+1.2 r.6', a+1, HOUT); acanthus(g, c, 1372, 1402, 13, a, 4, HOUT)
    romp(g, c, 4, [(8, 1463), (8, 1466), (4, 1469), (4, 1471)], HOUT, 0, a-7); hals(g, c, a-7, [(.4, 1502), (2, 1496), (4.6, 1488), (2.4, 1484), (6.4, 1480), (6.8, 1477), (3, 1473), (4, 1470)], HOUT)
    # de windveer, het dakje van zink op beschot en de gesneden bekroning
    for p, q, u in ((-.6, 6, 7), (6, 11, 5)): [bk(g, d.intersection(box(*w)), a+u, a+.5) for d in delen(strook_(c, L6, p, q)) for w in ((-9e3, -9e3, c-.05, 9e3), (c+.05, -9e3, 9e3, 9e3))]
    for s in (-1, 1):
        dakschild(g, [(c, a+5, 1297), (c+s*327, a+5, 1456), (c+s*327, 0, 1456), (c, 0, 1297)], 0, 0, LOOD, 'recht', 2.4, buiten=(s*.8, .02)); [paal(g, (c, 1296), (c+s*327, 1455), 2.4, u, u-2.4, 0, LOOD) for u in (84, 58, 32, 6)]
        for x in (40, 92, 144, 196, 250, 300): y = 1297+x*k; bk(g, wentel_(box(c+s*x-4, y+2.6, c+s*x+4, y+12), s*26, origin=(c+s*x, y)), b if x < 230 else a+.4, 0)
    bk(g, (c-3, 1299, c+3, 1312), b, 0)
    veld = (384, 1226, 740, 1466); K = gevuld(B_192, 'rand6', veld, klein=.8).intersection(Polygon([(c, 1226), (c+28, 1226), (c+28, 1282), (742, 1297+355*k-36), (742, 1297+355*k+12), (c+312, 1297+312*k+12), (c+312, 1297+312*k+1), (c, 1298)]))
    hart = [d for d in delen(K) if 40 < d.area < 260 and d.bounds[0] > c+14 and d.centroid.y < 1293+(d.centroid.x-c)*k]
    K = Polygon(max(delen(unary_union([K, box(c, 1231, c+1.2, 1298), Polygon([(c, 1294.6), (c+331, 1294.6+331*k), (c+331, 1299+331*k), (c, 1299)])])), key=lambda d: d.area).exterior).buffer(0).difference(unary_union(hart)).intersection(Polygon([(c, 0), (999, 0), (999, 1299+(999-c)*k), (c, 1299)])); W = unary_union(lijnwerk(B_192, 'rand6', veld, klein=.8))
    beide(g, c, lambda: ([bk(g, d, a+5, a+2.4) for d in delen(K)], [bk(g, d, a+6.4, a+4.8, klein=.8) for d in delen(K.buffer(-.4).difference(W.buffer(.1)))]))


@blad(B_192, 'Markiezen', (-26, 12), 1614)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_4a, fig_5, fig_6): f(g)
