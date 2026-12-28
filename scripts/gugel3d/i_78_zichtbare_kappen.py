"""Gugel, plaat II.23: zichtbare kappen. Vijf kappen in doorsnede: twee hangwerken, een kap met een halfrond gewelf, een schoorwerk met bovenlicht en een gymnastiekzaal.
De kappen staan met minstens twee spanten achter elkaar; de dakbedekking begint pas achter het voorste spant, zodat sporen en gordingen vrij liggen."""
from i_59_verschillende_vloeren import *

B_78 = '112L'


# ---- timmerwerk: balken, sporen, dakbeschot, trekstangen en muren in doorsnede ----
def balk_78(g, p, q, h, voor=4., achter=-4., snee='..', op=(0., 0.), vel=0., mat=HOUT):
    """Een balk met de as van p naar q: `h` hoog in het vlak van de tekening, dik van `voor` tot `achter` (afstand voor het vlak).
    `snee` zegt per einde hoe het is afgezaagd: l te lood, w waterpas, . haaks; `op` verlengt de einden en `vel` is de afschuining van de vier kanten."""
    dx, dy = q[0]-p[0], p[1]-q[1]; L = math.hypot(dx, dy); c, s = dx/L, dy/L; k = [{'l': s/c if abs(c) > .02 else 0, 'w': -c/s if abs(s) > .02 else 0}.get(e, 0) for e in snee]
    a, b, v = -voor, -achter, vel; r = [(a, -h/2), (b, -h/2), (b, h/2), (a, h/2)] if not v else [(a+v, -h/2), (b-v, -h/2), (b, -h/2+v), (b, h/2-v), (b-v, h/2), (a+v, h/2), (a, h/2-v), (a, -h/2+v)]
    e = [mat, 1, round(-op[0], 2), round(L+op[1], 2), [round(w, 2) for y, z in r for w in (y, z)], *([round(k[0], 4), round(k[1], 4), 1] if any(k) else [])]
    g.b.d.append({'g': [e], 'm': [round(w, 5) for w in (c, 0, -s, p[0], 0, 1, 0, 0, s, 0, c, g.H-p[1])]})


def diep_78(g, D, doe):
    """Teken iets en zet het nog eens op elke afstand D (mm) naar achteren; 0 is de plaats zelf."""
    i = len(g.b.d); doe(); s = g.b.d[i:]; del g.b.d[i:]
    for d in D:
        for w in (los_kopie(e) for e in s):
            if d and isinstance(w, dict) and 'm' in w: w['m'][7] = round(w['m'][7]+d, 2)
            elif d: w = {**(w if isinstance(w, dict) else {'g': [w]}), 'm': [1, 0, 0, 0, 0, 1, 0, d, 0, 0, 1, 0]}
            g.b.d.append(w)


def helvlak_78(g, p, q, doe):
    """Teken op een schuin vlak: doe(h, L) werkt met x langs de lijn van p naar q en y haaks erop (negatief is erboven)."""
    dx, dy = q[0]-p[0], p[1]-q[1]; L = math.hypot(dx, dy); c, s = dx/L, dy/L; b = Bouw(); doe(Gevel(b, 0), L)
    for w in b.d: g.b.d.append({'g': [w], 'm': [round(v, 5) for v in (c, 0, -s, p[0], 0, 1, 0, 0, s, 0, c, g.H-p[1])]})


def dek_78(g, p, q, voor, achter, d=1.4, b=6., mat=HOUT, voeg=.3, op=0.):
    """Beschot, pannen of leien op een dakvlak: planken van b mm die de diepte in lopen, op de lijn van p naar q; `op` tilt ze op."""
    def doe(h, L): n = max(1, round(L/b)); [h.vlak((L*i/n+voeg/2, -op-d, L*(i+1)/n-voeg/2, -op), voor, -achter, mat, klein=.1) for i in range(n)]
    helvlak_78(g, p, q, doe)


def sporen_78(g, p, q, h, U, b=4., snee='..', op=(0., 0.), mat=HOUT):
    """Sporen onder de lijn van p naar q (hun bovenkant), met het hart op de diepten U."""
    dx, dy = q[0]-p[0], q[1]-p[1]; L = math.hypot(dx, dy); n = (-dy/L*h/2, dx/L*h/2) if dx > 0 else (dy/L*h/2, -dx/L*h/2)
    diep_78(g, [round(U[0]-u, 2) for u in U], lambda: balk_78(g, (p[0]+n[0], p[1]+n[1]), (q[0]+n[0], q[1]+n[1]), h, U[0]+b/2, U[0]-b/2, snee, op, 0, mat))


def gording_78(g, x, y, b, h, voor, achter, helling=0., mat=HOUT):
    """Een gording of wandplaat die de diepte in loopt: midden (x, y), b breed, h hoog en `helling` graden gekanteld (met de klok mee)."""
    c, s = math.cos(math.radians(helling)), math.sin(math.radians(helling)); g.vlak([(x+u*c-v*s, y+u*s+v*c) for u, v in ((-b/2, -h/2), (b/2, -h/2), (b/2, h/2), (-b/2, h/2))], voor, -achter, mat, klein=.1)


def stang_78(g, A, B, r, mat=STAAL, P=None):
    """Een rond gedraaide trekstang tussen twee punten (x, uit, y); P = [(afstand vanaf A, straal), ...] geeft hem knopen en moeren."""
    d = np.array([B[0]-A[0], A[1]-B[1], A[2]-B[2]], float); L = float(np.linalg.norm(d)); d /= L; a = np.array([0, 1., 0]) if abs(d[1]) < .9 else np.array([1., 0, 0]); e = np.cross(a, d); e /= np.linalg.norm(e); f = np.cross(d, e)
    q = [(0, 0), *((v, w) for w, v in (P or [(0, r), (L, r)])), (0, (P or [(L, r)])[-1][0])]
    g.b.d.append({'g': [[mat, 6, 0, 0, [round(float(v), 2) for t in q for v in t]]], 'm': [round(float(v), 5) for i, o in zip(range(3), (A[0], -A[1], g.H-A[2])) for v in (e[i], f[i], d[i], o)]})


def beugel_78(g, x0, x1, y0, y1, voor, achter, d=.8):
    """Een ijzeren beugel om een balk: een strip aan beide kanten en een plaat eronder."""
    g.vlak((x0, y0, x1, y1), voor+d, -voor, STAAL, klein=.1); g.vlak((x0, y0, x1, y1), achter, d-achter, STAAL, klein=.1); g.vlak((x0, y1, x1, y1+d), voor+d, d-achter, STAAL, klein=.1)


def muur_78(g, v, voor, achter, laag=4.4, kop=8.6, mat=BAK, voeg=.5, zij=(1, 1)):
    """Een muur in doorsnede: om en om koppen en strekken op het snijvlak, met de strekken van de zijkanten die naar achteren lopen."""
    v = g.vorm(v); x0, y0, x1, y1 = v.bounds; n = max(1, round((y1-y0)/laag)); h = (y1-y0)/n; [g.vlak(d, voor-.5, .4-achter, MORTEL) for d in delen(v.buffer(-.45, join_style=2)) if d.area > 1]
    for i in range(n):
        for d in delen(v.intersection(box(x0-1, y0+i*h+voeg/2, x1+1, y0+(i+1)*h-voeg/2))):
            if d.area < .6: continue
            a, _, e, _ = d.bounds; m = max(1, round((e-a)/kop)); w = (e-a)/m; X = [a]
            if i % 2 and m > 1: X.append(a+w)
            while X[-1] < e-.01: X.append(min(e, X[-1]+2*w) if e-X[-1] > 1.5*w else e)
            for p, q in zip(X, X[1:]):
                for s in delen(d.intersection(box(p+(voeg/2 if p > a else 0), 0, q-(voeg/2 if q < e else 0), 9e3))): s.area > .3 and g.vlak(s, voor, kop-voeg-voor, mat, klein=.2)
            u = voor-kop
            while u > achter+.6:
                l = kop if u == voor-kop and i % 2 else 2*kop; t = max(achter, u-l); b = min(kop-voeg, (e-a)/2-voeg/2)
                for k, (p, q) in enumerate(((a, a+b), (e-b, e))):
                    if zij[k]:
                        for s in delen(d.intersection(box(p, 0, q, 9e3))): s.area > .3 and g.vlak(s, u, -t-voeg, mat, klein=.2)
                u = t


def bies_78(g, p, q, b, u, stip=0., mat=NOTEN, licht=WIT, dik=.4, r=.8, rand=0.):
    """Een geschilderde bies langs de lijn van p naar q, met zo nodig een rij lichte ruitjes; b is de breedte onder de lijn, haaks gemeten."""
    def doe(h, L):
        h.vlak((0, 0, L, b), u+dik, .2-u, mat, klein=.1); rand and [h.vlak((0, y, L, y+rand), u+dik+.2, .2-u, licht, klein=.1) for y in (0, b-rand)]
        if stip: n = round(L/stip); [h.vlak([(x-r, b/2), (x, b/2-r), (x+r, b/2), (x, b/2+r)], u+dik+.25, .2-u, licht, klein=.1) for x in (L*(i+.5)/n for i in range(n))]
    helvlak_78(g, p, q, doe)


def slak_78(g, w, b, u, d=1.2, mat=HOUT):
    """Een opliggende krul langs de lijn w op het vlak u."""
    v = LineString(w).buffer(b/2, cap_style=2, join_style=2, mitre_limit=1.3); [g.vlak(d_, u+d, .3-u, mat, klein=.1) for d_ in delen(v)]


def rand_78(g, v, b, u, d=1.2, mat=HOUT, diep=0.):
    """Een opliggende rand van b mm breed langs de binnenkant van een veld, d mm voor het vlak u."""
    [g.vlak(e, u+d, diep-u+.2, mat, klein=.1) for q in delen(v.difference(v.buffer(-b, join_style=2, mitre_limit=2))) for e in ([q] if not q.interiors else stukken_(q))]


def scheef_78(g, x0, u0, k, doe):
    """Wat `doe` op het vlak 0 tekent, komt op een hellend vlak: u0 voor het muurvlak bij x0 en per mm naar rechts k verder naar voren."""
    i = len(g.b.d); doe(); s = g.b.d[i:]; del g.b.d[i:]; [g.b.d.append({'g': [w], 'm': [1, 0, 0, 0, round(-k, 5), 1, 0, round(k*x0-u0, 3), 0, 0, 1, 0]}) for w in s]


def dwars_78(g, x0, x1, P, mat=HOUT):
    """Een doorsnede P = [(y, uit), ...] die van x0 tot x1 langs de tekening doorloopt."""
    g.zet(mat, 1, round(x0, 2), round(x1, 2), [round(v, 2) for y, u in P for v in (-u, g.H-y)])


def schacht_78(g, x, y0, y1, P, u=0., mat=HOUT, b=0.):
    """Een gedraaide knop, hanger of kolom van y0 af; P = [(straal, y vanaf y0), ...]. Met b komt er een vierkante stijl van b breed boven, tot y1."""
    b and g.vlak((x-b/2, y1, x+b/2, y0), u+b/2, b/2-u, mat); gedraaid(g, x, u, [(r, y0+y) if not isinstance(r, list) else r for r, y in P], mat=mat)


# ---- figuur 1: de kap van San Miniato ----
T_1 = lambda x, o=0.: 94+.4*abs(x-555)+o                                     # de daklijn, met o mm er lood onder


def consoles_1(g, s):
    """Het kraagstuk onder het einde van de trekbalk: twee lagen, elk met een krul. s = 1 is rechts, -1 links met het geschilderde snijwerk."""
    X = lambda P: [(555+s*(x-555), y) for x, y in P]
    boven = Polygon([(1042, 394), (915, 394), (917.5, 399), *vloei([(930, 401), (938, 404), (945, 415), (957, 421), (968, 419), (973, 427)], 5), (1042, 427)]).union(Point(926, 406).buffer(7.6))
    onder = Polygon([(1042, 427), (977, 427), (984, 432), *vloei([(992, 432), (1003, 435), (1018, 441), (1027, 440), (1032, 447)], 5), (1042, 447)]).union(Point(988, 435).buffer(4.4))
    draai = lambda v: Polygon(X(v.exterior.coords)); g.vlak(draai(boven), 11, 11, HOUT); g.vlak(draai(onder), 9, 9, HOUT)
    for x, y, r, u in ((926, 406, 7.6, 11), (988, 435, 4.4, 9)):
        slak_78(g, X(voluut(x, y, r*.86, -1, 80, 1.6, 34, .2)), r*.2, u); bol(g, X([(x, y)])[0][0], y, r*.24, r*.24, hoog=1.8, uit=u, mat=HOUT)
    [g.vlak(Polygon(X([(918, 394.6+a), (970, 394.6+a), (970, 395.6+a), (919, 395.6+a)])), 12, -10, HOUT, klein=.1) for a in (0, 2.4)]; [g.vlak(Polygon(X([(x, 395), (x+1.4, 395), (x+1.4, 426), (x, 424)])), 12, -10, HOUT, klein=.1) for x in (968, 972.6)]
    [g.vlak(Polygon(X([(980, y), (1034, y), (1034, y+1.2), (982, y+1.2)])), 11.8, -8, HOUT, klein=.1) for y in (424.6, 428)]
    if s > 0: return
    B = lambda p, q: (min(X([p])[0][0], X([q])[0][0]), p[1], max(X([p])[0][0], X([q])[0][0]), q[1])
    rand_(g, box(*B((973.6, 397), (1031, 426))), [(0, 0), (0, 1.6), (2.6, 1.6), (3.4, 0)], 11, 1, NOTEN, 1); c = X([(1000, 411.6)])[0][0]; k = Klei((c-14, 397, c+14, 426), .5); bloem_52(k, c, 411.6, 11, 8, 3); k.bol(c, 411.6, 3.4, 3.4, 4.4); k.klaar(g, 11, HOUT, .4, None, 1, 6, 1)
    for m in (-1, 1): e = c+m*20.6; g.vlak([(e-6, 411.6), (e, 404), (e+6, 411.6), (e, 419.2)], 12, -10, NOTEN); g.vlak([(e-3, 411.6), (e, 407.6), (e+3, 411.6), (e, 415.6)], 12.8, -10, WIT)
    k = Klei((136, 395, 180, 428), .5); V = lambda *P: vloei(list(P), 6); k.beperk(draai(boven).buffer(-.6))
    for w, b in ((V((141, 400), (150, 404), (160, 409), (172, 404)), 9), (V((142, 406), (149, 414), (160, 419), (169, 413)), 9), (V((143, 414), (149, 421), (157, 424)), 7), (V((146, 398), (156, 399.6), (166, 399), (176, 400)), 6)): k.blad(w, b, 4, .5, 1, .45, .4, 4)
    k.klaar(g, 11, HOUT, .4, None, 1, 6, 1); k = Klei((78, 428, 128, 448), .5); k.beperk(draai(onder).buffer(-.5)); [k.blad(w, 7, 3.4, .5, .9, .45, .4, 4) for w in (V((83, 431), (92, 433), (102, 434), (114, 431)), V((84, 438), (92, 441), (101, 440), (108, 436)))]; k.klaar(g, 9, HOUT, .4, None, 1, 6, 1)


def spant_1(g):
    """Een spant: trekbalk, twee spantbenen, makelaar, hangschoren en de sleutelstukken."""
    x0, x1 = 70.5, 1039.5; g.vlak((x0, 360.6, x1, 394.4), 14, 14, HOUT)
    for s in (-1, 1):
        X = lambda x: 555+s*x; P = lambda x, o: (X(x), T_1(X(x), o)); e = 484.5; f = (360.6-94-87)/.4
        g.vlak([P(9, 57), P(e, 57), (X(e), 360.4), (X(f), 360.4), P(9, 87)], 13.7, 13.7, HOUT); balk_78(g, (X(2), 344), (X(132), 239), 17.4, 10, -10, op=(0, 8))
        k = [(94, 220), *vloei([(95, 220), (98, 227), (102, 234), (107, 233.6), (110, 237)], 4), (145, 251), *vloei([(149, 249), (152, 253.4), (157, 254.6), (163, 252), (169, 248)], 4)]; g.vlak(Polygon([(X(x), y) for x, y in k]).buffer(.3), 11.4, 11.4, HOUT)
        for x in (173, 339): helvlak_78(g, P(x-9, 57), P(x+9, 57), lambda h, L: h.vlak([(0, -16), (L, -16), (L, .4), (0, .4)], 12.6, 12.6, HOUT))
        consoles_1(g, s); m = vloei([(132, 394), (124, 398), (120, 407), (113, 411.4)], 5); g.vlak([(X(x), y) for x, y in [(0, 394.2), *m, (0, 411.4)]], 12.4, 12.4, HOUT)
        n = vloei([(43, 411), (38, 418), (30, 424), (22, 422), (16, 427), (7, 427)], 5); g.vlak([(X(x), y) for x, y in [(0, 411.2), *n, (0, 427)]], 11, 11, HOUT); g.vlak(Point(X(44), 415.4).buffer(4), 11, 11, HOUT); schijf(g, X(44), 415.4, [(3.2, 0), (3, 1), (1.6, 1), (1.3, .3), (.3, 1)], 11, HOUT)
        beugel_78(g, X(107.5)-2, X(107.5)+2, 367, 411.6, 14, -14); [g.vlak((X(107.5)-2.4, y, X(107.5)+2.4, y+1), 15.4, -14, STAAL) for y in (367, 410)]
    g.vlak((546, 158, 564, 361), 13.2, 13.2, HOUT); g.vlak((545.4, 136, 564.6, 158.2), 15, 15, NOTEN); [bol(g, x, y, 2.2, 2.8, hoog=1.6, uit=15, mat=HOUT) for x in (550.6, 555, 559.4) for y in (142, 148, 154)]
    beugel_78(g, 551.6, 557.6, 263, 427.4, 14, -14); g.vlak(Point(554.6, 263).buffer(3), 14.8, -13, STAAL); nagels_49(g, [(554.6, 270+12.2*i) for i in range(13)], 14.8, 1.3); kring(g, 554.6, 434, 4.4, [(0, 0), (.9, 1.2), (1.8, 0)], 0, STAAL, 1.2)


def verf_1(g):
    """Het schilderwerk op de linkerhelft, en op de rechterhelft de lijsten."""
    P = lambda x, o: (x, T_1(x, o)); u = 14
    bies_78(g, P(71, 57.3), P(545, 57.3), 7.8, 13.7, 4.4); bies_78(g, P(110, 79.4), P(545, 79.4), 6.8, 13.7, 11, licht=HOUT, r=1); bies_78(g, (71, 361), (551, 361), 9.6, u, 5.6, r=1.3, rand=.7); bies_78(g, (71, 387.4), (551, 387.4), 6.8, u, 14, licht=HOUT, r=1.2)
    g.vlak((546.2, 158.4, 551.4, 345), 13.6, -13, NOTEN); balk = ((553, 344), (423, 239)); d = np.array([-.778, -.628]); n = np.array([.628, -.778])
    for a in (-8.4, 3.4): p, q = (np.array(balk[0])+n*(a+5)+d*(7 if a < 0 else 6), np.array(balk[0])+n*(a+5)+d*(155 if a < 0 else 152)); bies_78(g, tuple(q), tuple(p), 5, 10, 12, licht=HOUT, r=.9)
    for a, b in ((57.4, 1.6), (62.4, .9), (65.4, .9)): bies_78(g, P(564, a), P(1039, a), b, 13.7, mat=HOUT, dik=.8)
    for y, b in ((361, 1), (364.6, .8), (367.6, .8)): g.vlak((558, y, 1039, y+b), u+.8, -u, HOUT, klein=.1)
    letters = lijnwerk(B_78, '1a letters', (124, 370.6, 446, 386.4), .5, .8, 0., .06, .1)+lijnwerk(B_78, '1a letters 2', (452, 370.6, 535, 387), .5, .8, 0., .06, .1); glad(g, lambda: [g.vlak(d, u+.4, -u+.2, NOTEN, klein=.1) for d in letters])


def fig_1a(g):
    L = 165; achter = -L-14
    def werk():
        diep_78(g, (0, L), lambda: spant_1(g)); verf_1(g); U = [0]+[-33*i for i in range(1, L//33+1)]
        for s in (-1, 1):
            X = lambda x: 555+s*x; P = lambda x, o: (X(x), T_1(X(x), o)); e = 484.5
            for x in (173, 339): helvlak_78(g, P(x-9, 40), P(x+9, 40), lambda h, l: (h.vlak((0, -16, l, 0), 15, -achter, HOUT), s < 0 and h.vlak((l-3.4, -3, l, .4), 15.4, -14, NOTEN)))
            sporen_78(g, P(0 if s > 0 else 2, 12.5), P(e, 12.5), 10, U, 9.6, 'll'); dek_78(g, P(1, 12.5), P(e, 12.5), -44, achter, 2.3, 14); dek_78(g, P(2, 10), P(e, 10), -84, achter, 4.6, 5, op=0, voeg=17); dek_78(g, P(1, 5), P(e, 5), -100, achter, 4.6, 22.5, PAN, .8)
            dek_78(g, P(0, 5), P(e, 5), 14, 5, 4.6, 22.5, PAN, .8); dek_78(g, P(2, 10), P(e, 10), 13, 5, 4.7, 22.5, voeg=17); dek_78(g, P(1, 12.5), P(e, 12.5), 14, 4.6, 2.3, 200)
            g.vlak([P(12, 24), P(e, 24), P(e, 56.6), P(12, 56.6)], -3, 6, HOUT)
        g.vlak((546, 113, 564, 136.2), 15, -achter, HOUT)
        bies_78(g, (71, T_1(71, 38)), (545, T_1(545, 38)), 6.6, -3, 5, r=1); bies_78(g, (71, T_1(71, 15)), (545, T_1(545, 15)), 7, 4.8, 5, r=1)
        for a in (27, 30, 33, 39.6): bies_78(g, (564, T_1(564, a)), (1039, T_1(1039, a)), .8, -3, mat=HOUT, dik=.6)
        for x0, x1 in ((521, 530), (579, 588)): g.vlak([(x0-1, 344), (x1+1, 344), (x1, 348), (x1, 360.4), (x0, 360.4), (x0, 348)], 15, -achter, HOUT)
        g.vlak((519, 346.4, 544, 351), 13, 8, HOUT); g.vlak((566, 346.4, 591, 351), 13, 8, HOUT)
    helling_48(g, 555, -.007, werk)


def fig_1b(g):
    """De snede over de nok van een spantbeen: sporen, gording, sleutelstuk en spantbeen."""
    def werk():
        g.vlak((875, 117, 1030, 119.6), 10, 60, HOUT); [g.vlak((x-5, 119.6, x+5, 131.2), 10, 60, HOUT) for x in (885, 922.6, 951.6, 981.6, 1018.6)]
        g.vlak((875, 131.4, 1030, 152), 6, 12, HOUT); bies_78(g, (875, 131.6), (927, 131.6), 9, 6, 4.6, r=1); bies_78(g, (976, 131.6), (1030, 131.6), 9, 6, 4.6, r=1)
        for x in (930, 973.6): g.vlak([(x-2.2, 132), (x+2.2, 132), (x+1.8, 152), (x-1.8, 152)], 7.4, 0, NOTEN)
        g.vlak([(928, 131.6), (976, 131.6), (971, 168), (932.6, 168)], 6.8, 12, HOUT); [g.vlak([(951.6+s*8, 155), (951.6+s*13, 155), (951.6+s*15, 168), (951.6+s*10, 168)], 8.4, 0, NOTEN) for s in (-1, 1)]; g.vlak((938, 153, 966, 155.4), 8.4, 0, NOTEN)
        for s in (-1, 1):
            X = lambda P: [(951.6+s*(x-951.6), y) for x, y in P]; v = Polygon(X([(970, 152.2), (1003, 152.2), *vloei([(1007, 155), (1001, 158), (994, 162), (986, 167.6), (978, 168)], 5), (970, 168)])).union(Point(X([(1004.4, 159)])[0]).buffer(4)); g.vlak(v, 7, 12, HOUT)
            g.vlak(Polygon(X([(970, 152.4), (1005, 152.4), (1005, 155), (970, 155)])), 8, 0, NOTEN); a = X([(1004.4, 159)])[0]; schijf(g, *a, [(3.6, 0), (3.4, 1.2), (2, 1.2), (1.6, .3), (.3, 1.2)], 7, HOUT)
            k = Klei((min(X([(972, 0), (1002, 0)])[0][0], X([(1002, 0)])[0][0]), 154, max(X([(972, 0)])[0][0], X([(1002, 0)])[0][0]), 168.4), .42); k.beperk(v.buffer(-.4)); [k.blad(vloei(X(w), 6), b, 3, .4, .8, .45, .4, 4) for w, b in (([(973, 158), (980, 157.6), (989, 158), (999, 157)], 5), ([(973, 163), (980, 164.4), (988, 162), (994, 159)], 6))]; k.klaar(g, 7, HOUT, .3, None, 1, 6, 1)
        g.vlak((938.4, 168.2, 965, 196), 10, 60, HOUT)
    helling_48(g, 951, -.013, werk)


# ---- figuur 2: hangwerk met twee hangstijlen, naar Schinkel ----
C_2 = 414.5
R_2 = lambda x, o=0.: 429.5+.3145*abs(x-C_2)+o
KNOP_2 = [(4.4, 0), (4.6, 2), (3, 3.4), (2.6, 8), (4.4, 10), (4.6, 12), (3, 13.4), (4, 17), (4.4, 21), (2.6, 23), (4.4, 24.6), (4.4, 26), (3.4, 27.6), (1.6, 32), (.4, 34)]


def spant_2(g):
    g.vlak((117.4, 531.4, 711.6, 543.6), 4, 4, HOUT); [g.vlak((146, y, 683, y+b), 4.4, -3, NOTEN, klein=.1) for y, b in ((531.6, 1.6), (541, 2.2))]
    g.vlak((330, 476.4, 499, 486.6), 3.4, 3.4, HOUT); g.vlak((330, 476.6, 499, 479.4), 3.8, -3, NOTEN)
    for s in (-1, 1):
        X = lambda x: C_2+s*x; P = lambda x, o: (X(x), R_2(X(x), o)); g.vlak([P(94, 16), P(272.6, 16), (X(231.4), 531.5), P(94, 28)], 3.6, 3.6, HOUT); bies_78(g, *sorted((P(95, 16.4), P(262, 16.4))), 5.6, 3.6, 5, r=.7)
        x = X(89.6); g.vlak((x-5, 463.6, x+5, 545), 5, 5, HOUT); schacht_78(g, x, 545, 0, KNOP_2, 0); [g.vlak((x+m*3.6-.5, 494, x+m*3.6+.5, 531), 5.5, -4, NOTEN, klein=.1) for m in (-1, 1)]
        g.vlak((x-5.4, 486, x+5.4, 494), 5.8, 5.8, NOTEN); [bloemblad(g, x+a, 485.6, 9.6, 3.4, a*2, 1.4, 5, 1, HOUT, .5) for a in (-3, 0, 3)]
        for m in (-1, 1):
            g.vlak([(x+m*5.4, 533.6), (x+m*9, 533.6), (x+m*12.4, 537.4), (x+m*9, 541.4), (x+m*5.4, 541.4)], 5, -3, NOTEN); e = X(89.6)+m*13; g.vlak(Point(e, 474.6).buffer(5).union(box(min(x+m*6, e), 470, max(x+m*6, e), 480)), 3.4, 3.4, HOUT); slak_78(g, voluut(e, 474.6, 4, m, 90, 1.4, 24, .24), .9, 3.4)
        e = X(261); g.vlak(Point(e, 526).buffer(5).union(box(min(e, X(267)), 521, max(e, X(267)), 531)).union(Point(X(254), 527.6).buffer(3.4)), 3.8, 3.8, NOTEN); slak_78(g, voluut(e, 526, 4, s, 90, 1.4, 24, .24), .9, 3.8)


def arend_2(g):
    """Het gesneden stuk op de hanebalk: een arend tussen twee ranken, met een knop eronder."""
    c = C_2; k = Klei((c-40, 443, c+40, 480), .5); V = lambda P, s: vloei([(c+s*x, y) for x, y in P], 6)
    for s in (-1, 1):
        for i, (x, y) in enumerate(((24.6, 446), (22, 449), (18.6, 452), (14.6, 454.4))): k.blad(V([(3, 458-i*.6), (10+i, 451+i*1.4), (x, y)], s), 4.4, 3.2+.3*i, .6, .6, .5)
        k.streng(V([(3, 476), (8, 470), (13, 474), (19, 478), (26, 476), (27, 470), (22, 467.4), (18.6, 470), (20.6, 473)], s), 3.6, 3, .6, 1.8); k.streng(V([(19, 478), (28, 478.6), (33, 475), (31, 471), (28.4, 472.6)], s), 2.6, 2.4, .6, 1.6); k.blad(V([(6, 477), (7, 468), (11, 463)], s), 4.4, 3, .6, .7, .45, .3, 3)
    k.bol(c, 459, 5.4, 9, 5).bol(c, 448, 3, 3.6, 5.4).blad([(c, 466), (c, 479)], 7, 3.8, .6, .8, .5); k.vorm(box(c-34, 477, c+34, 480), 2, .6); k.klaar(g, 1.6, HOUT, .4, None, 1, 6, 1); g.vlak(Polygon(V([(0, 445), (5, 447), (6, 454), (22, 446.6), (14, 456), (5, 462), (9, 468), (16, 471), (22, 468.6), (27, 471), (32, 472), (33, 478)], 1)+V([(0, 445), (5, 447), (6, 454), (22, 446.6), (14, 456), (5, 462), (9, 468), (16, 471), (22, 468.6), (27, 471), (32, 472), (33, 478)], -1)[::-1]).buffer(-.8), 1.7, 1.4, HOUT)
    schacht_78(g, c, 479, 0, [(3.6, 0), (3, 3), (1.6, 6), (3, 8), (3.2, 10), (1.6, 11.6), (2.8, 14), (2.6, 17), (1.4, 21), (.3, 24)], 4.4)


def wand_2(g, u):
    """De eindwand: het geveldriehoek met velden, daaronder tandlijst, fries met medaillons, lopende hond en de velden van de wand."""
    g.vlak([(145, 531), (C_2-6, R_2(C_2-6, 9)), (C_2+6, R_2(C_2+6, 9)), (684, 531), (684, 648), (145, 648)], u, 8-u, WIT); L = [(0, 0), (0, 1.6), (1.4, 1.6), (2, .8), (4.2, .8), (4.6, 1.8), (5.6, 1.8), (6, .2)]; D = lambda s, P: Polygon([(C_2+s*(x-C_2), y) for x, y in P])
    rand_(g, box(333, 488.4, 496, 527.6), L, u, 1, WIT); g.vlak((341, 496, 488, 520), u+.4, -u, N)
    for s in (1, -1): rand_(g, D(s, [(209, 527.4), (313.4, 494.4), (313.4, 527.4)]), L, u, 1, WIT); g.vlak(D(s, [(244, 520), (306.6, 500), (306.6, 520)]), u+.4, -u, N)
    B = lambda y0, y1, d, m=WIT: g.vlak((146, y0, 683, y1), u+d, -u, m, klein=.1); B(543.8, 549.2, 3); B(544.8, 548.4, 3.4, NOTEN); [g.vlak((149+5.35*i, 545.6, 151+5.35*i, 547.4), u+3.8, -u, WIT, klein=.1) for i in range(100)]
    B(549.2, 556.6, 1.2, NOTEN); g.tanden(148, 681, 551.4, 555.6, 100, u+1.2, 2.4, .56, WIT); B(556.6, 557.4, 2.6); B(582, 588.6, 1.2, NOTEN); [g.vlak([(149+5.35*i, 585.3), (151.4+5.35*i, 583), (153.8+5.35*i, 585.3), (151.4+5.35*i, 587.6)], u+1.6, -u, WIT, klein=.1) for i in range(100)]
    B(581, 582, 2.4); B(588.6, 589.6, 2.4); B(592, 594, 1.6); B(594, 604.6, .3, NOTEN); B(604.6, 607, 1.6); golven(g, (147, 599.4), (682, 599.4), 46, 3.6, 9, u, .9, 1.15); B(609.6, 611.4, 2.4)
    for x in (253.4, 575.6): g.vlak((x-.4, 557.4, x+.4, 581), u+.4, -u, NOTEN, klein=.1); g.vlak((x-.4, 611, x+.4, 648), u+.4, -u, NOTEN, klein=.1)
    for x in (199, C_2, 630): schijf(g, x, 569, [(10.6, 0), (10.4, 1.8), (8.8, 1.8), (8, .5), (.4, .6)], u, N); k = Klei((x-8, 561, x+8, 577), .42); k.bol(x-.4, 566.4, 3.4, 4.2, 3).bol(x+1.2, 565, 3.6, 4, 2.6).bol(x, 574, 6, 4.4, 2).bol(x-3.4, 567, 1.2, 1, 2.2); k.beperk(Point(x, 569).buffer(7.6)); k.klaar(g, u+.6, WIT, .4, None, 1, 6, 1)
    for x0, x1 in ((148, 250.6), (257, 331), (333.6, 495.4), (498, 572), (578.4, 681)): g.vlak([(x0, 613.4), (x1, 613.4), (x1, 648), (x1-1.6, 648), (x1-1.6, 615), (x0+1.6, 615), (x0+1.6, 648), (x0, 648)], u+1.6, -u, WIT, klein=.1); g.vlak([(x0+3.4, 616.8), (x1-3.4, 616.8), (x1-3.4, 648), (x1-5.6, 648), (x1-5.6, 619.4), (x0+5.6, 619.4), (x0+5.6, 648), (x0+3.4, 648)], u+1, -u, NOTEN, klein=.1); g.vlak((x0+5.6, 619.4, x1-5.6, 648), u+.4, -u, N)


def fig_2a(g):
    L = 37.4; a = -96
    diep_78(g, (0, L, 2*L), lambda: spant_2(g)); arend_2(g); wand_2(g, a+.4)
    for s in (-1, 1):
        X = lambda x: C_2+s*x; P = lambda x, o: (X(x), R_2(X(x), o)); M = lambda Q: Polygon([(X(x), y) for x, y in Q]); g.vlak(M([(346.4, 537.6), (297.4, 537.6), (297.4, 543.8), (269.6, 543.8), (269.6, 566), (324.4, 566), (324.4, 562), (328.4, 556), (330.4, 549), (339.6, 549), (341, 542.4), (346.4, 539.6)]), 4.6, 100, N)
        muur_78(g, M([(269.6, 566.4), (324.4, 566.4), (324.4, 648), (269.6, 648)]), 4.6, -100); g.vlak(M([(268.6, 544), (269.5, 544), (269.5, 648), (268.6, 648)]), 4.4, 96, WIT, klein=.1)
        sporen_78(g, P(0, 1.9), P(343, 1.9), 6.4, [4-L/2*i for i in range(6)], 4, 'll'); dek_78(g, P(0, 1.9), P(346, 1.9), -30, a, 1.6, 7); dek_78(g, P(0, .3), P(346, .3), -46, a, 2.1, 40, LOOD); dek_78(g, P(0, 1.9), P(346, 1.9), 6.2, 2, 3.6, 400, LOOD)
        for x, y, b, h in ((89.6, 468.6, 13, 10), (272.6, 526, 10, 10.4), (307, 534.6, 7.6, 5.4), (301.4, 535.6, 3, 3)): g.vlak((X(x)-b/2, y-h/2, X(x)+b/2, y+h/2), 6, -a, HOUT)
    g.vlak((C_2-4.6, 431, C_2+4.6, 441), 6, -a, HOUT)


def fig_2b(g):
    """De zoldering van onderen: de trekbalken liggen vooraan, het beschot loopt achter hen omhoog naar de nok."""
    Y = [676.2+37.4*i for i in range(5)]; vak = box(145, 656.6, 684, 845.4); k = .3145; veld = [(656.6, Y[0]-5), *((a+5, b-5) for a, b in zip(Y, Y[1:])), (Y[4]+5, 845.4)]; cel = tuple((0, 37.4*i) for i in range(4)); L = [(0, 0), (0, 1.2), (1.2, 1.2), (2, .4), (3.4, .4), (3.8, 1.4), (4.8, 1.4), (5.2, .2)]
    sier = [(naam, x0, x1, lijnwerk(B_78, '2b '+naam, (x0, Y[0]+7.4, x1, Y[0]+30), .5, .7, .05, .06, .15, cellen=cel, om=om)) for naam, x0, x1, om in (('rank', 146.6, 163, False), ('palmet', 224.6, 241, True), ('zwik', 301.6, 318.8, False))]

    def helft():
        [g.vlak((145, 656.6+188.8*j/32+.1, C_2, 656.6+188.8*(j+1)/32-.1), 0, 1.6, HOUT) for j in range(32)]
        for i, (a, b) in enumerate(veld):
            for x0, x1 in ((165.4, 222.4), (243, 299.4), (351.4, 408)):
                if b-a > 20: rand_(g, box(x0, a+1.4, x1, b-1.4), L, 0, 1, HOUT); g.vlak((x0+5.4, a+7, x1-5.4, b-7), .5, 0, AHORN)
                else:
                    y0, y1 = (a, b-1.4) if i == 0 else (a+1.4, b); q = box(x0, y0, x1, y1); r = q.difference(box(x0+1.2, y0+(1.2 if i else -1), x1-1.2, y1-(0 if i else 1.2)+(1 if i else 0))); [g.vlak(d, 1.2, 0, HOUT, klein=.1) for d in delen(r)]; g.vlak((x0+5.4, y0+(5.4 if i else 0), x1-5.4, y1-(0 if i else 5.4)), .5, 0, AHORN)
            for naam, x0, x1, D in sier:
                for sp in ((0, 1) if naam == 'zwik' else (0,)):
                    f = (lambda x: 650.2-x) if sp else (lambda x: x); p, q = sorted((f(x0-1.2), f(x1+1.2))); [g.vlak((x, a, x+1.2, b), 1.2, 0, HOUT, klein=.1) for x in (p, q-1.2)]; dy = (Y[i-1] if i else Y[0]-37.4)-Y[0]
                    for d in D:
                        w = Polygon([(f(x), y+dy) for x, y in d.exterior.coords], [[(f(x), y+dy) for x, y in r.coords] for r in d.interiors]).intersection(box(p, a+.8, q, b-.8)); [g.vlak(e, .9, 0, NOTEN, klein=.15) for v in delen(w) for e in ([v] if not v.interiors else stukken_(v))]
        g.vlak((319.6, 656.6, 330.6, 845.4), 5, 0, HOUT); [g.vlak((x, 656.6, x+1.4, 845.4), 5.5, 0, NOTEN) for x in (319.8, 329)]; g.vlak((409.6, 656.6, C_2-.05, 845.4), 4, 0, HOUT); g.vlak((410, 656.6, 411.6, 845.4), 4.5, 0, NOTEN)
    i = len(g.b.d); scheef_78(g, 145, -8, -k, helft); spiegel_ = g.b.d[i:]
    for w in los_kopie(spiegel_): m = w['m']; g.b.d.append({'g': w['g'], 'm': [-1, 0, 0, 2*C_2, *m[4:]]})
    for j, y in enumerate(Y):
        g.vlak((145, y-4.6, 684, y+4.6), 4, 8, HOUT); [g.vlak((145, a, 684, a+1.8), 4.5, -3, NOTEN) for a in (y-4.6, y+2.8)]
        for x in (146, 683): s = 1 if x < 400 else -1; g.vlak(Polygon([(x, y-4), (x+s*8, y-3.6), (x+s*15, y-1.4), (x+s*15, y+1.4), (x+s*8, y+3.6), (x, y+4)]), 9, -3, NOTEN); steel(g, [(x+s*1, y), (x+s*13, y)], 1.4, .8, 9, .8, HOUT)
        for x in (325.1, 503.9):
            schijf(g, x, y, [(5.6, 0), (5.6, 3), (4.4, 4), (4.4, 14), (4, 15.4), (2.8, 16), (2.6, 20), (3.4, 22), (2.6, 24.6), (.4, 26)], 0, HOUT)
            if j in (0, 4):
                for m in (-1, 1): [bloemblad(g, x+m*5, y+a, 13, 4.6, m*(90+a*5), 1.6, 5, 1, NOTEN) for a in (-2, 0, 2)]; g.vlak([(x+m*17, y-3.4), (x+m*21, y), (x+m*17, y+3.4)], 5, 0, NOTEN)
                for m in (-1, 1): [bloemblad(g, x+a, y+m*5, 14 if (j == 0) == (m > 0) or j else 12, 4.4, (0 if m < 0 else 180)+a*4*-m, 1.6, 5.4, 1, NOTEN) for a in (-2, 0, 2)]
                [bol(g, x+4*math.cos(t), y+4*math.sin(t), 1.2, 1.2, hoog=1, uit=14, mat=NOTEN) for t in (math.pi/4*q for q in range(8))]
        g.vlak((C_2-3.4, y-2, C_2+3.4, y+2), 5, -3, NOTEN)
    for s, v in ((1, box(90, 656.6, 145, 845.4)), (-1, Polygon([(684, 656.6), (739, 656.6), (739, 777), (724, 792), (712, 812), (697, 845.4), (684, 845.4)]))): muur_78(g, v, 11, -14, 7, 11)


# ---- figuur 3: een halfrond houten gewelf onder een steile kap ----
C_3, Y_3, L_3 = 868.5, 909., 115.5                                          # de as, het middelpunt van de boog en de afstand der spanten (uit figuur 3b)
D_3 = lambda y: 89.5+.462*(y-748)                                            # halve breedte van het dak op hoogte y


def ring_78(c, y, r0, r1, a0, a1, n=24):
    """Een stuk van een ring; de hoeken in graden vanaf de top, met de klok mee."""
    P = lambda r, a: (c+r*math.sin(math.radians(a)), y-r*math.cos(math.radians(a))); A = [a0+(a1-a0)*i/n for i in range(n+1)]; return Polygon([P(r1, a) for a in A]+[P(r0, a) for a in A[::-1]])


def spant_3(g):
    u = 4.5
    for s in (-1, 1):
        X = lambda x: C_3+s*x; Q = lambda P: Polygon([(X(x), y) for x, y in P])
        g.vlak(Q([(D_3(748)-11, 748), (D_3(748)-17, 748), (D_3(893)-17, 893), (D_3(893)-11, 893)]), u, u, HOUT); balk_78(g, (X(1), 773), (X(137.6), 893.5), 6.2, 3, -3, op=(0, 4)); g.vlak(Q([(165, 893.4), (78, 893.4), (78, 901), (165, 901)]), u, u, HOUT); g.vlak(Q([(146, 893.6), (106, 893.6), (106, 895.4), (146, 895.4)]), u+.5, -u, NOTEN, klein=.1)
        # de boogschinkel: twee lagen planken met verspringende naden, een bies met rozetten en de ijzeren schoen
        for (a, e) in ((0, 26), (26, 52), (52, 81.3)): g.vlak(ring_78(C_3, Y_3, 85.4, 105.8, s*a, s*e-s*.15, 8), u, 0, HOUT)
        for (a, e) in ((0, 13), (13, 39), (39, 65), (65, 81.3)): g.vlak(ring_78(C_3, Y_3, 85.4, 105.8, s*a, s*e-s*.15, 8), -.1, u, HOUT)
        g.vlak(ring_78(C_3, Y_3, 103, 106.6, s*2, s*81), u+.7, -u, NOTEN); g.vlak(ring_78(C_3, Y_3, 86.6, 97, s*2, s*81), u+.4, -u, NOTEN); [g.vlak(ring_78(C_3, Y_3, r, r+.8, s*2, s*81), u+.8, -u, HOUT, klein=.1) for r in (85.4, 97.6, 100.4)]
        for i in range(11): a = s*(6+7.2*i); rondom(g, C_3, Y_3, a, lambda: ([g.vlak(Point(C_3+m*2.3, Y_3-91.8+q).buffer(1.5, quad_segs=2), u+.9, -u, WIT, klein=.1) for m, q in ((-1, 0), (1, 0), (0, -2.3), (0, 2.3))], g.vlak(Point(C_3, Y_3-91.8).buffer(1, quad_segs=2), u+1.3, -u, NOTEN, klein=.1), [g.vlak([(C_3+m*4.4, Y_3-91.8), (C_3+m*6, Y_3-94.6), (C_3+m*7.4, Y_3-91.8), (C_3+m*6, Y_3-89)], u+.8, -u, AHORN, klein=.1) for m in (-1,)]))
        g.vlak(Q([(107, 887), (98, 887), (96, 893), (81, 894), (81, 900.4), (107, 900.4)]), u+1.2, u+1.2, STAAL); nagels_49(g, [(X(x), y) for x, y in ((104, 890), (104, 897), (92, 897))], u+1.2, 1); schijf(g, X(82), 897, [(2.6, 0), (2.4, 1), (.4, 1.6)], u+1.2, STAAL)
    g.vlak((752.6, 797.6, 984.4, 803.4), u-.4, u-.4, HOUT); g.vlak((865.4, 748, 871.6, 824), u-.2, u-.2, HOUT)
    for y in (891, 897.6): stang_78(g, (786, 0, y), (951, 0, y), 1.2, P=[(0, 1.2), (3, 1.2), (3, 2), (6, 2), (6, 1.2), (159, 1.2), (159, 2), (162, 2), (162, 1.2), (165, 1.2)])
    schacht_78(g, C_3, 823, 0, [(3, 0), (3.4, 2), (1.6, 4), (2.4, 5.4), (2.4, 7), (1, 8.4)], 0, STAAL); stang_78(g, (C_3, 0, 831), (C_3, 0, 888), 1); bol(g, C_3, 894, 3.4, 5, hoog=3, uit=1, mat=STAAL); g.vlak((C_3-2, 886, C_3+2, 902), 2, 2, STAAL)


def scherm_3(g):
    """De booggaanderij onder de trekbalk: drie bogen met gesneden zwikken en ijzeren krulwerk."""
    A = [769.7, C_3, 967.3]; u, d = 3.4, 3.4; e_ = lambda c, a, b: Polygon([(c+a*math.cos(t), 955-b*math.sin(t)) for t in (math.pi*i/40 for i in range(41))]); cel = ((0, 0), (98.8, 0), (197.6, 0))
    gat = unary_union([e_(c, 43.6, 49.6) for c in A]).union(box(720, 954.8, 1018, 962)); [g.vlak(q, u-1, d-1, HOUT) for q in delen(box(722, 901.2, 1015, 955).difference(gat))]
    zwik = [q for q in delen(box(724, 902, 1013, 934).difference(unary_union([e_(c, 47.8, 53.4) for c in A])).difference(unary_union([box(x-5.6, 900, x+5.6, 940) for x in (820, 917.4)])).buffer(-.6)) if q.area > 60]
    for q in zwik: rand_78(g, q, 1.4, u-1); c = q.centroid; a = q.bounds; s = 1 if any(abs(a[2]-x+6) < 3 for x in (820, 917.4, 1019)) else -1; x = a[2]-7 if s > 0 else a[0]+7; slak_78(g, voluut(x, 910, 5.4, s, 200, 1.4, 26, .24), 1.2, u-1, 1); slak_78(g, voluut(x+s*2.4, 921, 3.4, -s, 20, 1.2, 22, .24), 1, u-1, 1); slak_78(g, voluut(x-s*11, 907.4, 3.6, -s, 150, 1.2, 22, .24), 1, u-1, 1)
    for x in (820, 917.4): g.vlak((x-4.6, 901.2, x+4.6, 934), u+.6, d, HOUT); [g.vlak((x+m*3-.6, 902, x+m*3+.6, 933), u+1.2, 0, HOUT, klein=.1) for m in (-1, 1)]; g.vlak([(x-4.6, 934), (x+4.6, 934), (x, 940)], u+.6, 0, HOUT)
    krul = lijnwerk(B_78, '3a krul', (727, 912, 763.4, 955), .5, .9, .1, .06, .2, cellen=cel)
    for c in A:
        for r, h, m in ((46.8, 52.8, NOTEN), (44.2, 50.2, HOUT)): g.vlak(e_(c, r, h).difference(e_(c, r-2.8, h-2.8)), u+(1 if m == NOTEN else .5), d-1, m)
        for m in (-1, 1):
            f = (lambda x: c+m*(A[0]-x)); veld = e_(c, 41, 47)
            for w in krul:
                for q in delen(Polygon([(f(x), y) for x, y in w.exterior.coords], [[(f(x), y) for x, y in r.coords] for r in w.interiors]).intersection(veld)): [g.vlak(z, 1, 1, STAAL, klein=.2) for z in ([q] if not q.interiors else stukken_(q))]
            g.vlak((c+m*4-1.2, 911, c+m*4+1.2, 957), 1.8, 1.8, STAAL)
        g.vlak((c-1, 908, c+1, 955), 1.4, 1.4, STAAL); schacht_78(g, c, 956, 0, [(3, 0), (2.4, 3), (1, 6), (.3, 8)], 0, STAAL); [schijf(g, c+m*4, 915, [(2.2, 0), (2, 1), (.3, 1.6)], 1.8, STAAL) for m in (-1, 1)]
        for y, b in ((954.6, 1), (959.6, 1.6)): g.vlak((c-41.6, y-b/2, c+41.6, y+b/2), 2, 2, STAAL, klein=.1)
    for x in (725.4, 820, 917.4, 1011.6): omtrek(g, x-3, x+3, -3, 3, [(6, 955.4), (6, 959.4), [(5.6, 960.4), (3.4, 963.4), (2.6, 966)], (3, 966.6), (3, 968.4), (.6, 969), (.6, 972), (1.8, 972.6), (1.8, 975), (0, 975.6)], 1, 1, 0, HOUT); gedraaid(g, x, 0, [(3, 975), (3, 983)], mat=HOUT)


def fig_3a(g):
    a = -L_3-4.5; diep_78(g, (0, L_3), lambda: spant_3(g)); scherm_3(g); n = 38; H_ = lambda y: D_3(y)
    for i in range(n): w = 162.6/n; g.vlak(ring_78(C_3, Y_3, 106.8, 108, -81.3+w*i+.08, -81.3+w*(i+1)-.08, 1), 4, -a, HOUT, klein=.1)      # het beschot van het gewelf
    for s in (-1, 1):
        X = lambda x: C_3+s*x; Q = lambda P: Polygon([(X(x), y) for x, y in P]); p, q = ((X(H_(748)), 748), (X(H_(893.4)), 893.4)); sporen_78(g, p, q, 5, [2-L_3/4*i for i in range(5)], 4.6, 'ww'); e = np.array([s*.419, .908]); dek_78(g, p, q, -42, a, 1.5, 6.4); dek_78(g, p, q, -76, a, 1.2, 9, PAN, op=1.6)
        gording_78(g, X(104.6), 795.4, 5.4, 5.8, 5, a, -s*24.8); gording_78(g, X(146.4), 903.4, 6, 4.6, 5, a); gording_78(g, X(159), 891, 6, 5, 5, a)
    muur_78(g, [(692, 851), (721.6, 829), (721.6, 862), (703.4, 862), (703.4, 901.2), (718, 901.2), (718, 983), (692, 983)], 4.6, a, 5, 9); g.vlak((718.2, 901.4, 722, 983), 3, -a, HOUT)
    g.vlak([(1015, 899.4), (1035, 899.4), (1035, 903), (1045, 904.6), (1050, 901.6), (1053.4, 902), (1053.4, 905), (1050, 908), (1047, 913), (1044, 915), (1015, 915)], 4.6, -a, N); muur_78(g, (1015, 915.4, 1043.4, 983), 4.6, a, 5, 9)


def fig_3b(g):
    """De lengtesnede door de kruin: het gewelf buigt van de kijker af naar de zijmuur."""
    x0, x1 = 787, 1018.6; r, yc = 97., 620.; P = lambda r, a: (yc-r*math.cos(math.radians(a)), -r*math.sin(math.radians(a))); boog = lambda r0, r1, a, e, n=16: [P(r1, a+(e-a)*i/n) for i in range(n+1)]+[P(r0, a+(e-a)*i/n) for i in range(n, -1, -1)]
    n = 18; [dwars_78(g, x0, x1, boog(r, r+1.4, 88*i/n+.08, 88*(i+1)/n-.08, 1)) for i in range(n)]; D = lambda y: -(89.5+.462*(y+280-748))      # het dakvlak op hoogte y
    for x in (845.4, 960.9):
        dwars_78(g, x-4.6, x+4.6, boog(78, r-.4, 0, 88)); g.vlak((x-4.6, 475, x+4.6, 517.4), 0, 6.4, HOUT); g.vlak((x-4.4, 517.4, x+4.4, 523), 0, 112, HOUT)
        for m in (-1, 1): dwars_78(g, *sorted((x+m*4.7, x+m*9)), boog(r-2, r-.2, 0, 88), NOTEN); [dwars_78(g, *sorted((x+m*4.7, x+m*6)), boog(r-9, r-2.2, 5+11*i, 9+11*i, 2), AHORN) for i in range(8)]
        dwars_78(g, x-4.4, x+4.4, [(475, D(475)+15), (475, D(475)+9), (616, D(616)+9), (616, D(616)+15)])
    dwars_78(g, 899, 907.6, boog(r-2.4, r-.2, 0, 88), NOTEN); dwars_78(g, 901.4, 905.4, boog(r-3.4, r-2, 0, 88), HOUT)
    for x in (787.6+1.6, 815, 845.4, 874.4, 903.4, 931, 960.9, 991.6, 1016.6): dwars_78(g, x-2.2, x+2.2, [(475, D(475)), (475, D(475)+6), (616, D(616)+6), (616, D(616))])
    dwars_78(g, x0, x1, [(512.6, D(512.6)+6.2), (512.6, D(512.6)+12), (518, D(518)+12), (518, D(518)+6.2)]); g.vlak((x0, 523, x1, 526), 1.2, 5, HOUT); g.vlak((x0, 522.6, x1, 523.6), 1.8, 4, NOTEN)
    # de zijmuur met blinde bogen, ranken en een vierpasvormig venster
    U = -90; g.vlak((x0, 616.6, x1, 623.4), U+4, 104, HOUT); [g.vlak((x0, y, x1, y+1.6), U+4.8, 104, NOTEN) for y in (616.8, 621.6)]; A = [787.6, 903.2, 1018.7]; e_ = lambda c, a, b: Polygon([(c+a*math.cos(t), 684-b*math.sin(t)) for t in (math.pi*i/48 for i in range(49))]); knip = box(x0, 600, x1, 684)
    pas = unary_union([Point(903.2+13*dx, 657+13*dy).buffer(8.6, quad_segs=6) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]+[box(903.2-12.6, 657-12.6, 903.2+12.6, 657+12.6)]); open_ = pas.buffer(-2.4)
    [g.vlak(d, U-1, 104, WIT) for d in stukken_(box(x0, 623.4, x1, 684).difference(open_))]; g.vlak(open_.buffer(.4), U-6, 98, GLAS); [g.vlak(d, U+2, 92, NOTEN) for d in stukken_(pas.difference(open_))]
    for q in delen(box(x0, 624, x1, 683).difference(unary_union([e_(c, 53, 60) for c in A])).difference(unary_union([box(x-5.4, 600, x+5.4, 690) for x in (845.4, 960.9)]))):
        if q.area > 30: g.vlak(q, U+.8, 92, HOUT); rand_78(g, q.buffer(-.6), 1.4, U+.8); s = 1 if min(abs(q.bounds[2]+5.4-x) for x in (845.4, 960.9)) < 2 else -1; x = q.bounds[2]-7 if s > 0 else q.bounds[0]+7; slak_78(g, voluut(x, 633, 5, s, 200, 1.4, 26, .24), 1.1, U+.8, 1); slak_78(g, voluut(x+s*2, 645, 3.6, -s, 20, 1.2, 22, .24), 1, U+.8, 1); slak_78(g, voluut(x-s*12, 630, 3.8, -s, 150, 1.2, 22, .24), 1, U+.8, 1)
    for c in A:
        for r0, h, b, m, d in ((52, 59, 2.6, NOTEN, 3), (49, 56, 2.4, HOUT, 2)): [g.vlak(q, U+d, 92, m) for q in delen(e_(c, r0, h).difference(e_(c, r0-b, h-b)).intersection(knip))]
    rank = lijnwerk(B_78, '3b rank', (858, 630, 903, 681), .5, .8, .05, .06, .15)
    for c, zijde in ((903.2, (0, 1)), (787.6, (0,)), (1018.7, (1,))):
        for sp in zijde:
            f = (lambda x: c-(x-903.2)) if not sp else (lambda x: c+(x-903.2)); veld = e_(c, 46, 53).intersection(knip).difference(pas.buffer(.6) if c == 903.2 else Polygon())
            for w in rank:
                for q in delen(Polygon([(f(x), y) for x, y in w.exterior.coords], [[(f(x), y) for x, y in r.coords] for r in w.interiors]).buffer(0).intersection(veld)): [g.vlak(z, U+.4, 91, NOTEN, klein=.2) for z in ([q] if not q.interiors else stukken_(q))]
    g.vlak((x0, 681.6, x1, 686), U+3, 104, HOUT); g.vlak((x0, 682.6, x1, 685), U+3.8, 104, HOUT)
    for x in (845.4, 960.9): g.vlak((x-4.4, 623.4, x+4.4, 683), U+5, 92, HOUT); [g.vlak((x+m*3.4-.6, 624, x+m*3.4+.6, 682), U+5.6, 92, NOTEN, klein=.1) for m in (-1, 1)]; omtrek(g, x-3.6, x+3.6, -U-5, -U+4, [(4.6, 683), (4.6, 686), [(4.2, 687), (2, 690), (1.4, 692)], (2, 692.6), (2, 696), (.6, 697), (.6, 698)], 1, 1, 0, HOUT); g.vlak((x-3.8, 698, x+3.8, 719), U+5, 88, HOUT)
    # de rondbogen van bergsteen onder de lijst
    S = [802.8, 834.6, 854.4, 886.2, 918, 949.8, 971.2, 1003]; B = [(a+e)/2 for a, e in ((802.8, 834.6), (854.4, 886.2), (886.2, 918), (918, 949.8), (971.2, 1003))]; g.vlak(box(x0, 686, x1, 706).difference(unary_union([poort(c-11.6, c+11.6, 710, 706.4) for c in (*B, 787-0, 1019)])), U-1, 104, N); [g.vlak(ring_78(c, 706.4, 11.8, 19.4, -90+36*i+1, -54+36*i-1, 6).intersection(box(x0, 686, x1, 707)), U+.4, 92, N) for c in B for i in range(5)]
    for x in S: omtrek(g, x-2.6, x+2.6, -U-1, -U+8, [(3.4, 706), (3.4, 708), (2.4, 708.6), [(2.2, 709.6), (.6, 712)], (1.6, 712.6), (1.6, 714.4), (0, 715)], 1, 1, 0, N); gedraaid(g, x, U-3, [(2.6, 714.6), (2.6, 720)], mat=N)


# ---- figuur 4: een schoorwerk met bovenlicht ----
def draai_78(g, m, doe):
    """Teken met een eigen gevel en zet het geheel met de matrix m neer."""
    i = len(g.b.d); doe(); s = g.b.d[i:]; del g.b.d[i:]; [g.b.d.append({'g': [w], 'm': [round(v, 5) for v in m]}) for w in s]


def schuin_78(g, y0, u0, y1, u1, doe):
    """Wat `doe` op het vlak 0 tekent, komt op een vlak dat van (y0, u0) naar (y1, u1) helt; u is de afstand voor het muurvlak."""
    k = (u1-u0)/(y1-y0); draai_78(g, [1, 0, 0, 0, 0, 1, k, -u0-k*(g.H-y0), 0, 0, 1, 0], doe)


def zijwand_78(g, x, u, kant, doe):
    """Een zijwand: x van de tekening loopt de diepte in vanaf u, en de voorkant kijkt naar rechts (kant 1) of naar links (kant -1)."""
    draai_78(g, [0, -kant, 0, x, 1, 0, 0, -u, 0, 0, 1, 0], doe)


def ster_4(g, x, y, r, u, fijn=1):
    """Een achtpuntige ster met een knop."""
    P = []
    for i in range(8): a = math.pi/4*i; R = r*(1.36 if i % 2 else .92); P += [(x+R*math.sin(a), y-R*math.cos(a)), (x+r*.36*math.sin(a+math.pi/8), y-r*.36*math.cos(a+math.pi/8))]
    g.vlak(P, u+.5*fijn, .1-u, AHORN, klein=.1); g.vlak(Point(x, y).buffer(r*.3, quad_segs=3), u+.9*fijn, -u, NOTEN, klein=.05)


def cassette_4(g, x, y, a, u):
    """Een klein vak van a mm met een ster."""
    b = box(x-a/2, y-a/2, x+a/2, y+a/2); g.vlak(b, u+.4, -u, NOTEN); [g.vlak(d, u+1.8, -u, HOUT, klein=.1) for d in stukken_(b.difference(b.buffer(-1.7, join_style=2)))]; ster_4(g, x, y, a*.27, u+.4)


def wand_4(g, x0, x1, U, sterren, post=()):
    """De wand onder de kap: een lijst, een rij vakken met sterren, een onderlijst en het bovenste stuk van de muur."""
    B = lambda y0, y1, d, m: g.vlak((x0, y0, x1, y1), U+d, 3-U, m, klein=.1)
    for y0, y1, d, m in ((1030.6, 1032.6, 5, NOTEN), (1032.6, 1035.4, 4.2, HOUT), (1035.4, 1037.4, 3.4, NOTEN), (1037.4, 1040, 2.6, HOUT), (1040, 1041.8, 3, NOTEN), (1041.8, 1046, 2, HOUT), (1046, 1048, 2.6, NOTEN), (1048, 1049.6, 2, HOUT), (1049.6, 1051, 2.4, NOTEN), (1051, 1057, .6, HOUT), (1057, 1083.6, 0, NOTEN), (1083.6, 1092, .6, HOUT), (1092, 1095.8, 3.2, NOTEN), (1095.8, 1098, 2.4, HOUT), (1098, 1100.4, 1.8, WIT), (1100.4, 1102.4, 1.4, NOTEN), (1102.4, 1132, .4, WIT), (1115.2, 1117.4, .9, NOTEN), (1131.2, 1132, .9, NOTEN)): B(y0, y1, d, m)
    for x, a in sterren: cassette_4(g, x, 1070.4, a, U)
    for x in post: g.vlak((x-6, 1051, x+6, 1092), U+1.6, -U, HOUT); [g.vlak((x+m-.7, 1051, x+m+.7, 1092), U+2.1, -U, NOTEN, klein=.1) for m in (-5, 5)]


def karbeel_4c(g, fijn=True):
    """De voet van het spant met wandstijl, gebogen karbeel, ijzeren oog en trekstang, op de maat van figuur 4c (de muur staat rechts)."""
    d = 6
    g.vlak([(943, 1043.4), (969.6, 1043.4), (969.6, 1172), (956, 1172), (956, 1062)], d, d, HOUT); [g.vlak((x, 1062, x+2, 1172), d+.8, -d, NOTEN, klein=.1) for x in (956.6, 960.4)]
    buiten = vloei([(858, 1046.6), (884, 1048.6), (908, 1057), (929, 1076), (944, 1102), (953.6, 1132), (956, 1163)], 10); binnen = vloei([(948, 1163), (946.6, 1138), (939, 1108), (925, 1083.6), (906, 1066), (883, 1057.6), (858, 1059.6)], 10); a = Polygon(buiten+binnen).union(Point(858, 1053).buffer(6.6, quad_segs=6)); g.vlak(a, d+1, d+1, HOUT)
    for o in ((buiten, .8, 2.4), (binnen, .8, 1.6)):
        w = LineString(o[0]); q = w.buffer(o[2], single_sided=False).intersection(a); [g.vlak(e, d+1.8, -d, NOTEN, klein=.1) for e in delen(q)]
    slak_78(g, voluut(858, 1053, 5.4, 1, 60, 1.6, 26, .24), 1.2, d+1, 1, NOTEN); g.vlak((797, 1045.4, 948, 1056.4), d-1.4, d-1.4, HOUT); [g.vlak((797, y, 852, y+1.7), d-.8, -d+2, NOTEN, klein=.1) for y in (1045.6, 1054.6)]
    veld = Polygon([(905, 1046), (956.4, 1046), (956.4, 1112), (948, 1104), (930, 1074), (909, 1055)]); g.vlak(veld, d-2.4, d-2.4, HOUT); inn = Polygon([(913.6, 1051.4), (952.6, 1051.4), (952.6, 1091.6), (949, 1091), (934, 1071), (914, 1055.6)]); rand_78(g, inn, 2, d-2.4, 1.4, NOTEN)
    # de ijzeren schoen met het oog, het driehoekige veld en de stang
    driehoek = Polygon([(850.4, 1003.4), (969, 1043.2), (850.4, 1043.2)]); gat = Polygon([(878.6, 1021.6), (914, 1033.6), (875, 1033.6)]); g_ = Point(853.4, 1025).buffer(13, quad_segs=10); [g.vlak(e, 3.4, 3.4, STAAL) for e in stukken_(driehoek.difference(gat).difference(g_).difference(box(840, 1000, 862, 1050)))]; rand_78(g, gat.buffer(5.6, join_style=2), 1.4, 3.4, 1, STAAL)
    balk_78(g, (849, 1002.6), (971, 1043.4), 3.4, d+.6, -d-.6, mat=HOUT)
    for s in (1, -1): g.b.d.append({'g': (lambda b: (kring(Gevel(b, 0), 0, 0, 14.4, [(0, 0), (0, 2.4), (1.4, 3.4), (3, 3.4), (4.4, 2.4), (4.4, 0)], 0, STAAL), b.d)[1])(Bouw()), 'm': [1, 0, 0, 853.4, 0, s, 0, -4 if s > 0 else 4, 0, 0, 1, g.H-1025]}) if s > 0 else 0
    g.vlak(Point(853.4, 1025).buffer(14.2, quad_segs=10).difference(Point(853.4, 1025).buffer(10.2, quad_segs=10)).intersection(box(853.4, 0, 9e3, 9e3)), 4, 5, STAAL); g.vlak(Point(853.4, 1025).buffer(14.2, quad_segs=10).difference(Point(853.4, 1025).buffer(10.2, quad_segs=10)).intersection(box(0, 0, 853.4, 9e3)), 4, 5, STAAL)
    for i in range(8): a_ = math.pi/4*i+math.pi/8; balk_78(g, (853.4+3*math.cos(a_), 1025+3*math.sin(a_)), (853.4+10.8*math.cos(a_), 1025+10.8*math.sin(a_)), 1.8, 2.4, -2.4, mat=STAAL)
    schijf(g, 853.4, 1025, [(4.4, 0), (4.4, 6), (3.4, 7), (.4, 7.4)], 0, STAAL)
    stang_78(g, (797, 0, 1025), (840.6, 0, 1025), 4.8, P=[(0, 4.8), (19.6, 4.8), (19.6, 5.8), (22.4, 5.8), (22.4, 4.8), (37, 4.8), (37, 6), (38.4, 7), (41, 7), (42.6, 6), (43.6, 5.2)])
    # de kraagsteen onder de stijl
    g.vlak([(942.6, 1163), (956.6, 1163), (956.6, 1172), (940.6, 1172), (940.6, 1168.6)], d+1.4, d+1.4, NOTEN); g.vlak((941, 1172.2, 963.4, 1190), d+3, d+3, N); g.vlak([(941, 1172.6), (938.6, 1172.6), (936.6, 1177.4), (931.6, 1180.6), (936.6, 1184.4), (938.6, 1189.6), (941, 1189.6)], d+3, d+3, N)


def fig_4a(g):
    c, t = 414.5, -175.; D = [0, -60]; Y0 = lambda x: 1035-.394*(x-100); S = lambda s, x: c+s*(c-x)
    for s in (1, -1):
        X = lambda x: c-s*(c-x); P = lambda x, y: (X(x), y); lij = lambda p, q: tuple(sorted((P(*p), P(*q))))
        # de spanten: spantbeen met geschilderde bovenrand, lantaarnstijl en het karbeel met de trekstang
        def spant():
            g.vlak([P(100, 1032), P(291, 957.4), P(291, 971), P(100, 1045.6)], 4, 4, HOUT); g.vlak([P(100, 1031), P(291, 956.4), P(291, 964), P(100, 1038.6)], 4.6, -3.6, NOTEN); g.vlak([P(100, 1034.4), P(291, 959.8), P(291, 960.8), P(100, 1035.4)], 5, -3.6, AHORN, klein=.1)
            g.vlak((X(297)-5.8, 936, X(297)+5.8, 971), 5, 5, HOUT); g.vlak(tuple(sorted((X(302.6), X(310)))[i//2] if i % 2 == 0 else (956, 966)[i//2] for i in range(4)), 4, 4, HOUT)
            f = .32; draai_78(g, [-s*f, 0, 0, X(100)+s*970*f, 0, f, 0, 0, 0, 0, f, (g.H-1091)-f*(g.H-1190)], lambda: karbeel_4c(g, False))
        diep_78(g, [-d for d in D], spant)
        # twee lagen beschot: het dak op de gordingen en de zoldering op het spant
        n = 26
        for i in range(n):
            u1 = 4-i*(4-t)/n; u0 = u1-(4-t)/n+.25; f = min(1., max(0., (-60-(u0+u1)/2)/(-60-t))); x1 = 291-191*f
            if x1 > 106: g.vlak([P(100, 1021), P(x1, 1021-(x1-100)*.3743), P(x1, 1023.6-(x1-100)*.3743), P(100, 1023.6)], u1, -u0, HOUT, klein=.1); g.vlak([P(100, 1045.8), P(x1, 1045.8-(x1-100)*.3906), P(x1, 1047-(x1-100)*.3906), P(100, 1047)], u1, -u0, HOUT, klein=.1)
        a, b = P(119, 1003.4), P(292, 935.4); sporen_78(g, *sorted((P(119, 1004.6), P(291, 937))), 3.6, [2-22*i for i in range(9)], 3.4, 'll'); dek_78(g, *sorted((P(119, 1003.6), P(291, 936))), -30, t-6, 1.3, 7.4); dek_78(g, *sorted((P(117, 1003.8), P(291, 935.4))), -84, t-6, .9, 14, LOOD, op=1.5); dek_78(g, *sorted((P(117, 1003.8), P(291, 935.4))), 4.6, 1.4, 1.8, 400, LOOD)
        for x, y, w, h, a_ in ((125.4, 1011, 8.8, 13, 0), (212.6, 977.4, 9.4, 13.4, 21.3), (90, 1036.4, 20, 21.4, 0)): gording_78(g, X(x), y, w, h, 5, t-6, -s*a_)
        g.vlak([P(100, 1012), P(119, 1004.6), P(119, 1007), P(100, 1022)], 4.4, -t+6, LOOD); gording_78(g, X(299.6), 927.4, 6.4, 15.4, 5, t+110)
        muur_78(g, box(*sorted((X(78), X(99.6)))[:1], 996.6, sorted((X(78), X(99.6)))[1], 1025.4), 4.6, t-6, 5, 9); muur_78(g, box(sorted((X(78), X(99.6)))[0], 1047.4, sorted((X(78), X(99.6)))[1], 1132), 4.6, t-6, 5, 9)
        zijwand_78(g, X(100), 2, s, lambda: wand_4(g, 0, -t, .4, [(26+24.6*i, 19.4) for i in range(6)]))
        # het bovenlicht: sporen met dubbel glas
        r0, r1 = P(287, 921.6), P(c, 873); sporen_78(g, *sorted((r0, P(c-1, 873.4))), 6.4, [2, -58, -30], 3, 'll', mat=HOUT); [dek_78(g, *sorted((P(287, 921.6+dy), P(c-.6, 873+dy))), 4, -62, .7, 24, GLAS, .5) for dy in (.4, 7.8)]
        g.vlak([P(303, 945), P(391, 910.4), P(c-.1, 919.8), P(c-.1, 921), P(326, 953.6), P(303, 953.6)], 1.6, 1.6, GLAS, klein=.1); balk_78(g, *sorted((P(303, 945), P(391, 910.4))), 1.6, 2.6, -2.6, mat=STAAL); balk_78(g, *sorted((P(325, 953.4), P(c, 920.4))), 1.6, 2.6, -2.6, mat=STAAL)
        for u in (0, -60): balk_78(g, *sorted((P(411, 901), P(395, 907.6))), 3, u+2, u-2, mat=STAAL)
    for y0, y1, b, m in ((953.6, 956, 5, HOUT), (956, 959.6, 4.4, NOTEN), (959.6, 962.6, 5.4, HOUT), (962.6, 965.4, 4.4, NOTEN)): diep_78(g, (0, 60), lambda: g.vlak((303, y0, 526, y1), b, b, m, klein=.1))
    [g.vlak((303+22.3*i+.3, 960.4, 303+22.3*(i+1)-.3, 961.6), -5.6, 54, GLAS) for i in range(10)]; [g.vlak((303+22.3*i-1, 958.6, 303+22.3*i+1, 963), -5.4, 54.4, HOUT) for i in range(1, 10)]
    diep_78(g, (0, 60), lambda: gedraaid(g, c, 0, [(2.6, 875), (2.6, 900), (3.6, 902), (2, 905), (3.2, 909), (1.8, 912), (3, 916), (1.6, 919), (.4, 921)], mat=STAAL)); g.vlak((c-3.4, 873.6, c+3.4, 880), 5, 64, HOUT)
    # het schuine einde van de zoldering met de hoekkepers, en daaronder de eindwand
    def einde():
        g.vlak([(100, 1045.6), (291, 971), (538, 971), (729, 1045.6)], .6, .8, NOTEN)
        for i in range(18): x = 313+11.4*i; g.vlak((x+.15, 973.6, x+11.25, 1041), 1.6, 0, HOUT)
        for m in (-1, 1):
            for i in range(14):
                x = 285-11.8*i; q = Polygon([(x-11.5, 1041), (x-11.5, 1049-(x-11.5-100)*.3906), (x-.1, 1049-(x-.1-100)*.3906), (x-.1, 1041)]); q = q if m < 0 else Polygon([(2*c-a, b) for a, b in q.exterior.coords]); q.is_valid and q.area > 4 and 1049-(x-11.5-100)*.3906 < 1041 and g.vlak(q, 1.6, 0, HOUT, klein=.1)
            X = lambda x: c+m*(c-x); g.vlak([(X(100), 1045.6), (X(100), 1040), (X(291), 966), (X(291), 974)], 4, 0, HOUT); g.vlak([(X(291), 971), (X(303), 971), (X(303), 1045), (X(291), 1045)], 3.4, 0, HOUT); [g.vlak((X(x)-.8, 971, X(x)+.8, 1045), 4, 0, NOTEN, klein=.1) for x in (293, 301)]
    schuin_78(g, 971, -60, 1045.6, t, einde); g.vlak((303, 965.6, 526, 974.6), -58, 62, HOUT); g.vlak((291, 966, 538, 969.4), -56, 60, NOTEN); [stang_78(g, (150, u, 1038.2), (679, u, 1038.2), 1.5, P=[(0, 1.5), (262, 1.5), (262, 2.6), (267, 2.6), (267, 1.5), (529, 1.5)]) for u in D]
    wand_4(g, 100, 729, t, [(120+25*i, 19.4) for i in range(7)]+[(2*c-120-25*i, 19.4) for i in range(7)]+[(322+26.4*i, 19.4) for i in range(8)], (297, 532))


def raam_4(g, c, y, u, rijk):
    """Een vak van het bovenlicht: ruiten tussen houten roeden, met een knop in het hart; `rijk` geeft de roeden met geschilderde vierblaadjes ertussen."""
    a = 52.; g.vlak((c-a-1, y-a-1, c+a+1, y+a+1), u, 1, GLAS); L = [((-17, -35), (36, 18)), ((17, -35), (-36, 18)), ((36, -17.5), (-17.5, 36)), ((-36, -17.5), (17.5, 36))]
    for sx in (-1, 1):
        for sy in (-1, 1): L += [((0, sy*52), (sx*17.4, sy*35)), ((sx*17.4, sy*35), (sx*35.6, sy*35)), ((sx*35.6, sy*35), (sx*52, sy*52)), ((sx*35.6, sy*35), (sx*35.6, sy*17.4)), ((sx*35.6, sy*17.4), (sx*52, 0))]
    w = 2.8 if rijk else 1.6; net = unary_union([LineString([(c+p[0], y+p[1]), (c+q[0], y+q[1])]).buffer(w/2, cap_style=2) for p, q in L]+[Point(c+p[0], y+p[1]).buffer(w/2, quad_segs=2) for l in L for p in l]).intersection(box(c-a, y-a, c+a, y+a)); [g.vlak(e, u+2, -u, WIT if rijk else HOUT, klein=.1) for e in stukken_(net)]
    if rijk:
        bl = lambda x, z, r: g.vlak(unary_union([Point(x+dx*r*.62, z+dy*r*.62).buffer(r*.5, quad_segs=2) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]), u+.6, -u, WIT, klein=.05)
        for sx, sy in ((0, -1), (0, 1), (1, 0), (-1, 0)): [bl(c+35*sx+7.4*dx, y+35*sy+7.4*dy, 3) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        for sx in (-1, 1):
            for sy in (-1, 1): [bl(c+18*sx+dx, y+18*sy+dy, 3.2) for dx, dy in ((8, 0), (-8, 0), (0, 8), (0, -8))]
        for s in (-1, 1): [(bl(c+7.4*m+12+5.6*i-(2*(12+5.6*i) if m < 0 else 0)-7.4*m+m*2, y+s*43.6, 2.6), bl(c+s*43.6, y+m*(14+5.6*i), 2.6)) for m in (-1, 1) for i in range(5)]
        for q in stukken_(Polygon([(c, y-17), (c+17, y), (c, y+17), (c-17, y)]).difference(Point(c, y).buffer(5))): g.vlak(q, u+.5, -u, NOTEN)
        for sx in (-1, 1):
            for sy in (-1, 1): g.vlak([(c+sx*34, y+sy*33.6), (c+sx*20, y+sy*33.6), (c+sx*34, y+sy*19.6)], u+.5, -u, NOTEN)
    schijf(g, c, y, [(8, 0), (8, 1.4), (6.4, 3), (6, 2.4), (5, 2.8), (3.6, 5.4), (.4, 6.4)], u, HOUT)


def fig_4b(g):
    """De zoldering van onderen: vier schuine vlakken met beschot tussen de spanten, en in het midden de vakken van het bovenlicht."""
    G = [177.4, 296.6, 414.4, 531, 648.6]; x0, x1, y0, y1 = 80, 748, 1161.6, 1477.6; a, b = 1259.4, 1376.4; h = 38.

    def rand_vak(v, u=0): rand_78(g, v, 4.6, u, 1.6, NOTEN); rand_78(g, v.buffer(-4.6, join_style=2), 1.2, u, 2.2, HOUT)

    def zijde(s):
        """Een lange zijde, getekend op zijn eigen vlak; s = -1 boven, 1 onder."""
        Y = lambda y: y if s < 0 else y0+y1-y
        for p, q in ((x0, G[0]), *zip(G, G[1:]), (G[-1], x1)):
            hoek = p == x0 or q == x1; v = box(p+(2.4 if p != x0 else 0), y0, q-(2.4 if q != x1 else 0), a-2.6) if not hoek else (Polygon([(x0+3, y0), (G[0]-2.4, y0), (G[0]-2.4, a-2.6)]) if p == x0 else Polygon([(x1-3, y0), (G[-1]+2.4, y0), (G[-1]+2.4, a-2.6)])); v = v if s < 0 else Polygon([(x, Y(y)) for x, y in v.exterior.coords]); e = v.bounds; n = round((e[2]-e[0])/7.7)
            for i in range(n):
                for w in delen(v.intersection(box(e[0]+(e[2]-e[0])*i/n+.15, 0, e[0]+(e[2]-e[0])*(i+1)/n-.15, 9e3))): g.vlak(w, 0, 1.4, HOUT, klein=.5)
            rand_vak(v)
        for x in G: g.vlak((x-2.3, *sorted((Y(y0), Y(a))), x+2.3)[:1]+(sorted((Y(y0), Y(a)))[0], x+2.3, sorted((Y(y0), Y(a)))[1]), 4, 2, HOUT)

    def kop(s):
        X = lambda x: x if s < 0 else x0+x1-x
        for k, v in enumerate((Polygon([(x0, y0+3), (x0, a-2.6), (G[0]-2.4, a-2.6)]), box(x0, a+2.6, G[0]-2.6, b-2.6), Polygon([(x0, y1-3), (x0, b+2.6), (G[0]-2.4, b+2.6)]))):
            v = v if s < 0 else Polygon([(X(x), y) for x, y in v.exterior.coords]); e = v.bounds; n = round((e[3]-e[1])/9.6)
            for i in range(n):
                for w in delen(v.intersection(box(0, e[1]+(e[3]-e[1])*i/n+.15, 9e3, e[1]+(e[3]-e[1])*(i+1)/n-.15))): g.vlak(w, 0, 1.4, HOUT, klein=.5)
            rand_vak(v)
        for y in (a, b): g.vlak((min(X(x0), X(G[0])), y-2.4, max(X(x0), X(G[0])), y+2.4), 4, 2, HOUT)
    schuin_78(g, y0, 0, a, -h, lambda: zijde(-1)); schuin_78(g, y1, 0, b, -h, lambda: zijde(1)); scheef_78(g, x0, 0, -h/(G[0]-x0), lambda: kop(-1)); scheef_78(g, x1, 0, h/(x1-G[-1]), lambda: kop(1))
    # de hoekkepers liggen op de vier hoeken van de zoldering
    for X, x in ((x0, G[0]), (x1, G[-1])):
        for Y, y in ((y0, a), (y1, b)): A, E = np.array([X, 0, g.H-Y]), np.array([x, h, g.H-y]); d = E-A; L = float(np.linalg.norm(d)); d /= L; n = np.array([0, -1., 0]); n = n-d*n.dot(d); n /= np.linalg.norm(n); f = np.cross(n, d); k = Bouw(); [k.d.append([m, 2, 0, round(L, 2), [p, r, q, r, q, o, p, o]]) for m, p, q, r, o in ((HOUT, -3.6, 3.6, -1, 4), (NOTEN, -2.2, -.6, 3.9, 4.6), (NOTEN, .6, 2.2, 3.9, 4.6))]; g.b.d.append({'g': k.d, 'm': [round(float(v), 5) for i in range(3) for v in (f[i], n[i], d[i], A[i])]})
    # het kozijn van het bovenlicht en de vier ramen
    U = -h-4; [g.vlak((G[0]-2.4, y-2.4, G[-1]+2.4, y+2.4), -h+4, h+5, HOUT) for y in (a, b)]; [g.vlak((x-2.3, a+2.4, x+2.3, b-2.4), -h+4, h+5, HOUT) for x in G]
    for i, (p, q) in enumerate(zip(G, G[1:])): v = box(p+2.4, a+2.5, q-2.4, b-2.5); rand_78(g, v, 4.4, -h, 1.6, NOTEN, 0); raam_4(g, (p+q)/2, (a+b)/2, U, i < 2)


def fig_4c(g):
    karbeel_4c(g); U = -26; muur_78(g, [(970, 1009.4), (1005.6, 1009.4), (1005.6, 1240.4), (976, 1240.4), (976, 1190), (970, 1190)], 7, -36, 7, 12)
    B = lambda y0, y1, d, m, x1=969.6: g.vlak((797, y0, x1, y1), U+d, 10-U, m, klein=.1)
    for y0, y1, d, m in ((1043, 1045, 6, HOUT), (1045, 1048, 5, NOTEN), (1048, 1054, 4, HOUT), (1054, 1057, 5, HOUT), (1057, 1060.4, 4, NOTEN), (1060.4, 1187.4, 0, HOUT), (1187.4, 1190.4, 3, NOTEN)): B(y0, y1, d, m)
    q = box(858, 1077.6, 943, 1162.6); rand_78(g, q, 2.2, U, 4, HOUT); rand_78(g, q.buffer(-2.2, join_style=2), 3.4, U, 2.6, HOUT); rand_78(g, box(863, 1083, 938, 1157), 4, U, 1.6, NOTEN); rand_78(g, box(873.4, 1093.6, 927.4, 1146), 1.2, U, 1.2, HOUT); rand_78(g, box(879.4, 1099.4, 921, 1140.4), 1.1, U, 1.6, NOTEN); g.vlak((880.5, 1100.5, 920, 1139.3), U+.5, -U, NOTEN); ster_4(g, 900.2, 1120, 19.4, U+.5, 2); schijf(g, 900.2, 1120, [(7, 0), (6.6, 1.6), (4, 1.4), (3, 2.8), (.4, 3.2)], U+1.4, HOUT)
    # de gesneden lijsten van de zijwand en het steenprofiel onder de kraagsteen
    g.vlak([(962, 1076), (965, 1078), (967.4, 1084), (968.6, 1090), (970, 1095), (970, 1140), (968.6, 1144), (968.4, 1152), (966, 1158), (963.6, 1161), (963.6, 1172), (970, 1172), (970, 1062), (962, 1062)], 5.4, 36, HOUT); g.vlak([(943.4, 1190.2), (976, 1190.2), (976, 1240.4), (971, 1240.4), (971, 1221), (967.4, 1217), (964, 1211), (961.6, 1207.6), (948.4, 1207.6), (948.4, 1197)], 7, 36, N)


# ---- figuur 5: de gymnastiekzaal te Brunn ----
def spant_5(g, voor=False):
    c = 900.7; d = 2.4; g.vlak((c-2.6, 1210, c+2.6, 1266), d+.4, d+.4, HOUT); gedraaid(g, c, 0, [(3, 1266), (7.4, 1267), (6.6, 1270), (3, 1272), (2, 1275), (.4, 1277.6)], mat=HOUT); [g.vlak((c+m*1.6-.4, 1214, c+m*1.6+.4, 1262), d+.8, -d, NOTEN, klein=.1) for m in (-1, 1)]
    g.vlak((850, 1255.4, 951.4, 1259.6), d-.6, d-.6, HOUT)
    for s in (-1, 1):
        X = lambda x: c-s*(c-x); P = lambda x, y: (X(x), y); L = lambda p, q, h, v, a, e='..', m=HOUT: balk_78(g, *sorted((P(*p), P(*q))), h, v, a, e if s > 0 else e[::-1], mat=m)
        L((772, 1347.6), (900.6, 1214.2), 4.2, d, -d, 'll'); L((877, 1233.6), (966, 1286), 4, d+(2 if s > 0 else -2.6), (2.6 if s > 0 else -4.4)-2.2+(0 if s > 0 else .2)); L((783.6, 1455), (851, 1262), 4.4, d+.2, -d-.2)
        bu = vloei([(828.6, 1327), (834.6, 1303), (847.4, 1284), (867, 1269.6), (884, 1262.6), (900.6, 1259.4)], 8); bi = vloei([(900.6, 1264), (886, 1267.4), (871, 1274), (852.4, 1288), (840.6, 1306), (835, 1327)], 8); w = Polygon([P(*q) for q in bu+bi]); m = Polygon([P(*q) for q in bu+vloei([(900.6, 1261), (884.8, 1264.4), (868.4, 1271.4), (849.4, 1285.8), (836.8, 1304), (831, 1327)], 8)]); g.vlak(w, d-.4, d-.4, HOUT); g.vlak(m, d+.5, d+.5, NOTEN)
        g.vlak(box(*sorted((X(808), X(812.4)))[:1], 1310, sorted((X(808), X(812.4)))[1], 1350), d-.5, d-.5, HOUT); g.vlak(box(min(X(792), X(832)), 1325, max(X(792), X(832)), 1329.4), d-.8, d-.8, HOUT); g.vlak([P(832, 1325), P(853, 1325), P(857, 1327.4), P(854, 1331), P(832, 1330)], d+.4, d+.4, NOTEN)
        kr = vloei([(812.4, 1349), (814.6, 1337), (821, 1330), (832, 1328)], 6)+vloei([(832, 1332), (824, 1334), (819, 1340), (817, 1349)], 6); g.vlak([P(*q) for q in kr], d-.2, d-.2, HOUT); g.vlak([P(*q) for q in ((762, 1351.6), (834, 1351.6), (837, 1354), (833, 1357), (766, 1357))], d+.2, d+.2, HOUT); g.vlak(box(min(X(782), X(812)), 1350, max(X(782), X(812)), 1351.6), d+.8, d+.8, NOTEN, klein=.1)
        stang_78(g, (X(830.4), 0, 1330), (X(830.4), 0, 1360), 1, P=[(0, 1), (21, 1), (21, 1.8), (24, 1.8), (24, 1), (27, 1), (28, 2), (30, .3)]); stang_78(g, (min(X(836), X(860)), 0, 1351.4), (max(X(836), X(860)), 0, 1351.4), .8)
        # de lichtkroon aan het uiteinde
        x = X(854.8); gedraaid(g, x, 0, [(.7, 1331), *[(r, 1331+i*3+q) for i in range(7) for r, q in ((.7, 0), (1.3, 1), (.7, 2))], (2.4, 1354), (3.2, 1357), (2.2, 1360), (4, 1366), (6.6, 1371.4), (12, 1373), (12.6, 1375), (9, 1377.6), (3, 1378.6), (1.4, 1382), (.3, 1384)], mat=STAAL); [bol(g, x+11.6*math.cos(t), 1372.4, 1.2, 1.6, hoog=1.2, uit=11.6*math.sin(t), mat=WIT) for t in (math.pi*i/4 for i in range(8))]
        # wandstijl, sloof, hangijzer en de galerij met karbeelen
        g.vlak(box(min(X(778.8), X(783.2)), 1357, max(X(778.8), X(783.2)), 1465), d, d, HOUT); g.vlak(box(min(X(776.6), X(786)), 1465, max(X(776.6), X(786)), 1474), d+2, d+2, NOTEN); gedraaid(g, X(810.4), 0, [(1.4, 1352), (3.6, 1354), (2, 1358), (3, 1361), (1.4, 1364), (1.4, 1378), (2.2, 1380), (1.4, 1382), (1.4, 1386), (2.2, 1388), (1.4, 1390), (1.4, 1412), (2.4, 1414), (2, 1417), (.4, 1421)], mat=STAAL)
        for a, e in ((783.4, 1), (808, -1)): g.vlak([P(a, 1357), P(a+e*14, 1357), P(a+e*7, 1361), P(a+e*3, 1367), P(a, 1370)], d-.6, d-.6, HOUT)
        g.vlak([P(812.6, 1357), P(832, 1357), P(822, 1361), P(815, 1367), P(812.6, 1371)], d-.6, d-.6, HOUT); g.vlak([P(774, 1410.6), P(823, 1410.6), P(827.6, 1412.4), P(824, 1416), P(774, 1416)], d-.2, d-.2, HOUT); L((783, 1435), (811, 1414), 3.4, d-.6, -d+.6); L((783, 1417), (797.6, 1431), 3, d-1, -d+1)
        gedraaid(g, X(820), 0, [(2, 1396), (2.4, 1397.6), (1.4, 1400), (2, 1404), (1.6, 1407), (2.4, 1410.6)], mat=HOUT)


def fig_5(g):
    c = 900.7; D = (0, 46, 92); t = -97; diep_78(g, D, lambda: spant_5(g)); g.vlak((c-2.4, 1207.6, c+2.4, 1213), 4, -t, HOUT)
    for s in (-1, 1):
        X = lambda x: c-s*(c-x); P = lambda x, y: (X(x), y); Q = lambda x0, y0, x1, y1: box(min(X(x0), X(x1)), y0, max(X(x0), X(x1)), y1); k = sorted((P(760, 1351), P(c, 1205))); sporen_78(g, *k, 2.6, [2-11.5*i for i in range(9)], 2.4, 'll'); dek_78(g, *k, -26, t, .9, 5); dek_78(g, *k, -58, t, .8, 7, LEI, op=1)
        for x, y in ((797.6, 1319), (860, 1254.4), (781, 1337)): gording_78(g, X(x), y, 3.6, 3.6, 4, t, -s*45)
        [g.vlak(Q(x-2.4, 1346.6, x+2.4, 1351.4), 4, -t, HOUT) for x in (776, 795)]; g.vlak(Q(767, 1351.6, 777, 1356.4), 3.4, -t, HOUT)
        muur_78(g, Q(768.4, 1412, 775.6, 1474), 3, t, 3.4, 7.4); muur_78(g, Q(768.4, 1357, 775.6, 1377), 3, t, 3.4, 7.4); g.vlak(Q(767.4, 1377, 776.6, 1379.4), 3.4, -t, HOUT); g.vlak(Q(766.6, 1409.4, 776.6, 1412), 3.4, -t, HOUT); g.vlak(Q(771.6, 1379.4, 772.4, 1409.4), 2, -t, GLAS); [g.vlak(Q(769.6, 1379.4, 774.6, 1409.4), 3-u, u-.4, HOUT) for u in (0, 23, 46, 69, 92)]; g.vlak(Q(770.4, 1393.6, 773.8, 1395), 2.6, -t, HOUT, klein=.1)
        # de galerij: ribben, planken, banken en de leuning
        [g.vlak(Q(x-1.6, 1407, x+1.6, 1410.6), 4, -t, HOUT) for x in (780, 790.6, 802, 811)]; [g.vlak(Q(776.4+5*i+.1, 1405.2, 776.4+5*(i+1)-.1, 1406.8), 4, -t, HOUT) for i in range(7)]
        for x in (787, 802.6): g.vlak(Q(x, 1399, x+7, 1400.2), 3, -t, HOUT); [g.vlak(Q(x+1, 1400.2, x+2.4, 1405.2), 2-u, u, HOUT, klein=.1) or g.vlak(Q(x+4.6, 1400.2, x+6, 1405.2), 2-u, u, HOUT, klein=.1) for u in (0, 31, 62, 93)]; g.vlak([P(x, 1399), P(x+1, 1399), P(x-1.4, 1392), P(x-2.4, 1392)], 3, -t, HOUT, klein=.1)
        g.vlak(Q(818.4, 1394.6, 821.6, 1396.2), 3, -t, HOUT); [gedraaid(g, X(820), -u, [(1, 1396.2), (1.4, 1400), (.8, 1403), (1.4, 1407), (1, 1410.6)], mat=HOUT) for u in range(8, 92, 8) if u % 46]
        g.vlak(Q(776.4, 1463, 788, 1464.8), 3.4, -t, HOUT)
    # het beschot van de gedrukte puntboog en van de hollen boven de galerij, tegen de achterste boogschinkels
    for s in (-1, 1):
        for w in (vloei([(828, 1327), (834, 1302.6), (847, 1283.4), (866.8, 1269), (883.8, 1262), (900.6, 1258.8)], 5), vloei([(812, 1349), (814.2, 1336.6), (820.8, 1329.4), (828, 1327)], 4), [(784, 1350), (798, 1350), (812, 1349.6)]):
            for (xa, ya), (xb, yb) in zip(w, w[1:]): l = math.hypot(xb-xa, yb-ya); nx, ny = (yb-ya)/l, -(xb-xa)/l; g.vlak([(c-s*(c-x), y) for x, y in ((xa, ya), (xb, yb), (xb+nx, yb+ny), (xa+nx, ya+ny))], -47, -t, HOUT, klein=.1)
    n = 38; [g.vlak((756+289.4*i/n+.1, 1474.2, 756+289.4*(i+1)/n-.1, 1476.4), 5, -t, HOUT) for i in range(n)]; [g.vlak((756, 1476.6, 1045.4, 1479), 3-u, u+1, HOUT) for u in (0, 46, 92)]


@blad(B_78, 'Zichtbare kappen', (-24, 10), 1554)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1a, fig_1b, fig_2a, fig_2b, fig_3a, fig_3b, fig_4a, fig_4b, fig_4c, fig_5): f(g)
