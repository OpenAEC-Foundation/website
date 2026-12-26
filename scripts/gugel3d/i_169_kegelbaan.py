"""Gugel, plaat IV.31: kegelbaan. Een stuk van de gevel, de doorsneden over het vertrek van de kegelaars en over de baan, en de plattegrond.

Het gebouw staat een keer in zijn geheel in het model (`gebouw_169`), in de maten van de gevel: x langs de gevel, D de afstand tot de
achtermuur. `knip_x` zaagt het haaks op de gevel door; de beide doorsneden zijn dus hetzelfde gebouw, doorgezaagd en een kwartslag gedraaid."""
from i_59_verschillende_vloeren import *
from i_45_erkers import op_vlak as wandvlak
from i_47_torendaken import los_kopie
from i_161_tuinhuis import bk, paal, stenen_h, dakschild, venster_h
from plan import raam_

B_169 = '203L'


# ---- Hulpfuncties voor lange gebouwen ----
def knip_x(D, a, b):
    """Zaag een gebouw haaks op de gevel door: alles tussen x = a en x = b blijft staan. Wat langs de gevel loopt wordt afgezaagd, wat om een as of schuin staat blijft heel of valt weg."""
    uit = []; A, B = a, b
    for u in D:
        a, b = (A+.5, B-.5) if not isinstance(u, dict) and u[0] in (MORTEL, WIT) else (A, B)      # specie en pleister blijven net achter de zaagsnede van steen en hout
        if isinstance(u, dict):
            m = u.get('m')
            if 'w' not in u and (not m or (abs(m[1])+abs(m[2]) < 1e-6 and abs(abs(m[0])-1) < 1e-6)):
                g = knip_x(u['g'], *((a, b) if not m else sorted(((a-m[3])*m[0], (b-m[3])*m[0]))))
                if g: uit.append({**u, 'g': g})
                continue
            x = xen(u)
            if a <= (min(x)+max(x))/2 <= b: uit.append(u)
        elif u[1] in (0, 2):
            q = u[4]; X = (q[0], q[2]) if len(q) == 4 else q[::2]
            if min(X) >= a and max(X) <= b: uit.append(u); continue
            if max(X) <= a+.05 or min(X) >= b-.05: continue
            v = box(*q) if len(q) == 4 else Polygon(list(zip(q[::2], q[1::2]))).buffer(0)
            for d in delen(v.intersection(box(a, -9e4, b, 9e4))):
                if d.area > .3: uit.append([*u[:4], [round(w, 2) for p in list(d.exterior.coords)[:-1] for w in p], *u[5:]])
        elif u[1] == 1:
            x0, x1 = max(u[2], a), min(u[3], b)
            if x1-x0 > .05: uit.append([*u[:2], round(x0, 2), round(x1, 2), *u[4:]])
        elif u[1] == 4 and u[3] == 0 and len(u[2]) == 4 and abs(u[2][1]-u[2][3]) < .02:
            x0, x1 = sorted((u[2][0], u[2][2])); y0, y1 = max(x0, a), min(x1, b)
            if y1-y0 > .05: uit.append([*u[:2], [y0, u[2][1], y1, u[2][3]] if u[2][0] < u[2][2] else [y1, u[2][1], y0, u[2][3]], *u[3:]])
        else:
            x = xen(u)
            if a <= (min(x)+max(x))/2 <= b: uit.append(u)
    return uit


def leg_x(g, D, graden=0., om=(0., 0.), naar=(0., 0.), dy=0., k=1., sx=1):
    """Zet een gebouw neer: gedraaid om de staande as `om` = (x, uit), met die as op `naar` = (x, uit), dy lager op de plaat en k maal zo groot (gemeten
    vanaf de lijn y = 0 van het gebouw). Met sx = -1 staat er het spiegelbeeld: de andere helft van een symmetrisch gebouw."""
    t = math.radians(graden); p, s = k*math.cos(t), k*math.sin(t); (a, b), (c, d) = om, naar; b, d = -b, -d
    m = [round(v, 5) for v in (sx*p, -s, 0, c-sx*p*a+s*b, sx*s, p, 0, d-sx*s*a-p*b, 0, 0, k, g.H-dy-k*g.H)]
    for e in D: g.b.d.append({'g': [los_kopie(e)], 'm': list(m)})


def eigen(g, doe):
    """Teken `doe(h)` op een eigen blad en geef de losse stukken terug."""
    w = Bouw(); w.X = 9e3; doe(Gevel(w, g.H)); return w.d


def langs_x(g, P, x0, x1, mat=HOUT, nul=0.):
    """Een balk, lijst of plaat met de doorsnede P = [(D, y), ...] die van x0 tot x1 langs de gevel loopt; `nul` is de D van het voorvlak."""
    q = P if hasattr(P, 'geom_type') else Polygon(P).buffer(0)
    for d in zonder_gaten(q):
        d = d.simplify(.03)
        if d.area > .2: g.zet(mat, 1, round(x0, 2), round(x1, 2), [round(w, 2) for D, y in list(d.exterior.coords)[:-1] for w in (nul-D, g.H-y)])


def laag_x(g, v, x0, x1, laag, strek, mat=BAK, voeg=.6, nul=0., terug=.3):
    """Metselwerk in doorsnede dat langs de gevel doorloopt: lagen van losse stenen in halfsteensverband, met de specie ertussen."""
    q = v if hasattr(v, 'geom_type') else Polygon(v); a, b, c, e = q.bounds; n = max(1, round((e-b)/laag)); s = (e-b)/n
    for i in range(n):
        for d in delen(q.intersection(box(a, b+i*s+voeg/2, c, b+(i+1)*s-voeg/2))):
            x = x0-(strek/2 if i % 2 else 0)
            while x < x1: langs_x(g, d, max(x0, x+voeg/2), min(x1, x+strek-voeg/2), mat, nul); x += strek
    langs_x(g, q.buffer(-.7, join_style=2), x0+terug, x1-terug, MORTEL, nul)


def lobben(L, steek, diep, vol=2., gat=0., punt=0.):
    """Een gezaagde rand langs de lijn y = 0 van 0 tot L: lobben van `diep` onder een strook van `vol`; met `gat` een rond gaatje in elke lob, met `punt` spitse lobben."""
    n = max(1, round(L/steek)); s = L/n; D = [box(0, 0, L, vol)]
    for i in range(n):
        c = (i+.5)*s; D.append(Polygon([(c-s/2+.3, vol-.1), (c+s/2-.3, vol-.1), (c+s*.3, vol+(diep-vol)*.55), (c, diep), (c-s*.3, vol+(diep-vol)*.55)]) if punt else Polygon([(c+s*.47*math.cos(t), vol-.1+(diep-vol)*math.sin(t)) for t in (math.pi*k/10 for k in range(11))]))
    v = unary_union(D); return v.difference(unary_union([Point((i+.5)*s, vol+(diep-vol)*.25).buffer(gat, quad_segs=4) for i in range(n)])) if gat else v


def opzet(v, A, B):
    """Leg een rand die langs de x-as getekend is op de lijn van A naar B; wat eronder hing hangt onder die lijn."""
    from shapely.affinity import affine_transform
    L = math.dist(A, B); c, s = (B[0]-A[0])/L, (B[1]-A[1])/L; return affine_transform(v, [c, -s, s, c, A[0], A[1]])


# ---- Het gebouw ----
F, FB = 310., 233.                                                      # voorgevel van het vertrek en van de baan, gemeten vanaf de achtermuur
VLOER, GROND_ = 587., 604.
kap_v = lambda D: 259+.402*D                                            # bovenkant van het dak van het vertrek
kap_b = lambda D: 352+.174*D                                            # en van de baan
X0, XV, XR = 150., 638., 963.                                           # begin van het getekende stuk, linker- en rechterwand van het vertrek


def L_(g, P, x0, x1, mat=HOUT): langs_x(g, P, x0, x1, mat, F)
def R_(g, D0, y0, D1, y1, x0, x1, mat=HOUT): langs_x(g, box(min(D0, D1), min(y0, y1), max(D0, D1), max(y0, y1)), x0, x1, mat, F)
def vak8(x0, y0, x1, y1, r=4.): return Polygon([(x0+r, y0), (x1-r, y0), (x1, y0+r), (x1, y1-r), (x1-r, y1), (x0+r, y1), (x0, y1-r), (x0, y0+r)])


def steenvak(h, x0, y0, x1, y1, u, ruiten=0):
    """Een vak van gele en rode steen in een regelwerk met afgeschuinde hoeken; onder de ramen staan er rode ruitjes in de gele lagen."""
    q = vak8(x0, y0, x1, y1); bk(h, box(x0-.6, y0-.6, x1+.6, y1+.6), u, u-10, HOUT, [q]); r = 3.8; cy = (y0+y1)/2; n = max(2, round((x1-x0)/26)) if ruiten else 0
    M = [x0+(x1-x0)*(i+.5)/n for i in range(n)]
    def kleur(i, x):
        y = y0+(i+.5)*r; d = min((abs(x+4.4-m) for m in M), default=99); return BAK if ruiten and d+abs(y-cy)*1.1 < 9 or not ruiten and i % 2 else GEEL
    stenen_h(h, q.buffer(.4), r, 8.8, u-2.2, 6, voeg=.5, y0=y0, wissel=kleur)


def raam_169(h, x0, x1, u):
    """Een raam met een klaverbladvormige kop, een kalf en een ruitje in de roeden."""
    y0, y1 = 411., 526.; cx = (x0+x1)/2; b = x1-x0; a, e = x0+6.5, x1-6.5; r = (e-a)
    kop = unary_union([box(a, 424, e, 520), Point(cx, 424).buffer(r*.36, quad_segs=6), Point(a+r*.24, 425).buffer(r*.24, quad_segs=6), Point(e-r*.24, 425).buffer(r*.24, quad_segs=6)]).intersection(box(a, 414, e, 520))
    bk(h, (x0, y0, x1, y1), u, u-9, HOUT, [box(x0+2.4, y0+2, x1-2.4, y1-2.4)]); bk(h, (x0+2.4, y0+2, x1-2.4, y1-2.4), u-2, u-7, HOUT, [kop]); bk(h, kop.buffer(.3), u-4.4, u-5.4, GLAS)
    t = 9.; w = (e-a)/2; ro = [[(cx, 410), (cx, 463)], [(a, 433.5), (e, 433.5)], [(cx, 483), (cx, 520)], [(a, 507.5), (e, 507.5)], [(cx, 463), (cx+t, 473), (cx, 483), (cx-t, 473), (cx, 463)]]
    ro += [[(cx+s*t, 473), (cx+s*w, 473+k*(w-t)*1.1)] for s in (-1, 1) for k in (-1, 1)]
    bk(h, unary_union([LineString(l).buffer(.8, cap_style=2, join_style=2) for l in ro]).intersection(kop.buffer(.2)), u-3.4, u-6.2, HOUT, klein=.1)


def stijl_169(h, x, y0, y1, b, u, blok=()):
    """Een stijl met afgeschuinde kanten die bij de regels ophouden."""
    B_ = sorted([(y0, y0+7), *blok, (y1-7, y1)]); [bk(h, (x-b/2, a, x+b/2, e), u+.6, u-10) for a, e in B_]
    for (_, a), (e, _) in zip(B_, B_[1:]):
        if e-a > 1: paal(h, (x, a), (x, e), b, u+.6, u-10, min(1.7, b*.2))


def bekleed(h, x, u):
    """Het gezaagde sierstuk met vier lobben dat voor elke stijl onder de goot hangt."""
    v = unary_union([Point(x+a, 404+b).buffer(2.7, quad_segs=5) for a, b in ((-3.4, 0), (3.4, 0), (0, -3.2), (0, 3.4))]+[box(x-1.8, 398, x+1.8, 417), Point(x, 417).buffer(2.4, quad_segs=5)]).difference(Point(x, 404).buffer(1.1))
    bk(h, v, u, u-3)


def hanger(g, x, D0, D1):
    """De klos onder de overstekende goot, met een geschulpte onderkant."""
    L_(g, [(D0-8, 394), (D1, 394), (D1, 399), (D1-3, 400.5), (D1-6, 398.6), (D1-12, 401.5), (D1-17, 399.4), (D1-24, 403), (D0+4, 403), (D0, 410), (D0-8, 410)], x-3.4, x+3.4)


def antefix(h, x, y, u):
    """Een zinken palmet op de goot."""
    v = unary_union([box(x-4.6, y-3, x+4.6, y), Point(x-3.2, y-7).buffer(3.4, quad_segs=5), Point(x+3.2, y-7).buffer(3.4, quad_segs=5), Point(x, y-13).buffer(3.2, quad_segs=5), box(x-1.6, y-20, x+1.6, y-4),
        *[Polygon([(x, y-17), (x+a*6.4, y-19-b), (x+a*2.4, y-14.6)]) for a, b in ((-1, 1), (1, 1))], Polygon([(x-2, y-17), (x, y-24), (x+2, y-17)])]).difference(unary_union([Point(x-3.2, y-7).buffer(1.3), Point(x+3.2, y-7).buffer(1.3)])); bk(h, v, u, u-2.2, LOOD)


def goot_169(g, h, x0, x1, D, y, knoppen):
    """Een bakgoot met een zinken voorrand, de lijst eronder en de gezaagde rand die eronder hangt."""
    L_(g, [(D-13, y+11), (D+.5, y+11), (D+.5, y), (D+2.4, y), (D+2.4, y+13), (D-13, y+13)], x0, x1, LOOD)
    L_(g, [(D-13, y+13.2), (D+4.4, y+13.2), (D+4.4, y+15), (D+2.6, y+15.6), (D+2, y+18), (D-13, y+18)], x0, x1)
    r = lobben(x1-x0, 14.2, 8.4, 2.4, 1.1); bk(h, schuif_169(r, x0, y+18.2), D-F-3, D-F-5.4)
    for i in range(int((x1-x0)/26)): h.knop(x0+13+i*26, y+6, .9, 'k.9+1', D-F+2.4, LOOD)
    for x in knoppen: h.lijst([(x-5.4, y+.4), *cirkelboog(x, y, 5.4, 180, 0), (x+5.4, y+.4)], 'r1.8+1.4', D-F+.6, 0, LOOD, 1); bk(h, Point(x, y).buffer(2.6, quad_segs=4).intersection(box(x-9, y-9, x+9, y+.4)), D-F+2, D-F+.6, LOOD)


def schuif_169(v, dx, dy):
    from shapely.affinity import translate
    return translate(v, dx, dy)


def windveer_169(g, x, A, B, onder):
    """De windveer langs een dakrand van A (achter, boven) naar B (de goot): een kam van golven boven het dak en lobben eronder, met een krul achteraan en een gedraaide naald op de hoek."""
    L = math.dist(A, B); kam = unary_union([box(0, -4, L, 2), *[Polygon([(i*23.6+1, -3.6), (i*23.6+3, -8), (i*23.6+9, -11.4), (i*23.6+16, -11), (i*23.6+20, -8.6), (i*23.6+22.4, -9.6), (i*23.6+23.6, -3.6)]) for i in range(int(L/23.6))], box(0, -15, 9, 0)])
    L_(g, opzet(kam, A, B), x-1.4, x+1.4)
    if onder: L_(g, opzet(schuif_169(lobben(L-8, 14., 13., 6., 1.2), 0, 1.6), A, B), x-1, x+1)
    L_(g, unary_union([LineString(spiraal_(A[0]+7, A[1]-22, 7, 1, 1.3)).buffer(1.2, quad_segs=2), LineString([(A[0]+2, A[1]-8), (A[0]+1.6, A[1]-30)]).buffer(1.4)]), x-1.2, x+1.2)
    g.draai(x, B[1]+24, .6, [(0, 0), (4, .4), (10, 1), (16, 1), (16.4, 3.4), (20, 3.4), (20.4, 5), (28, 5), (28.4, 3.4), (32, 3.4), (32.4, 1.4), (42, 1), (58, .2), (60, -.4)], B[0]-F, mat=HOUT)


def gevel_baan(g):
    """De voorgevel van de baan, het dak, de goot, de vloer en de fundering."""
    def doe(h):
        W = [(152, 200), (203, 250), (433, 480), (485, 531), (537, 583), (589, 635)]
        for a, e in W: raam_169(h, a, e, 0)
        for x, b in ((201.5, 3), (482.5, 5), (534, 6), (586, 6)): stijl_169(h, x, 410, 530, b, 0)
        for x, b in ((253.5, 7), (306, 11), (377, 11), (430.5, 5), (637.5, 5), (151, 2)): stijl_169(h, x, 405, 587, b, 0, [(524, 535)])
        for a, e, r in ((152, 250, 1), (257, 300.5, 1), (382.5, 428, 1), (433, 531, 1), (537, 635, 1)): steenvak(h, a+2, 535, e-2, 576, 0, r)
        for a, e in ((257, 300.5), (382.5, 428)): steenvak(h, a+2, 414, e-2, 524, 0)
        for a, e in ((152, 300.5), (382.5, 638)): bk(h, (a, 525.5, e, 533.6), .8, -11); bk(h, (a, 577.4, e, 587), .8, -11)
        bk(h, (150, 404, 638, 411.4), .4, -10)
        # de plankendeur met het tweelicht erboven
        venster_h(h, (311.5, 411.4, 371.5, 427), 2, 1, -1, 6, 2, 2.4); bk(h, (311.5, 427, 371.5, 432), -.4, -9)
        for i in range(5): bk(h, (312+i*11.9+.25, 432.4, 312+(i+1)*11.9-.25, 586.6), -3, -6)
        bk(h, (312, 433, 371.4, 586), -5.6, -8)
        for y in (463, 557):
            v = unary_union([box(327, y-1.3, 368, y+1.3), *[Point(x, y).buffer(3, quad_segs=5) for x in (329, 341, 353)], *[LineString([(368, y), (367, y+s*6), (361, y+s*10), (354, y+s*10)]).buffer(1.5, quad_segs=3) for s in (-1, 1)], *[Point(354, y+s*10).buffer(2.4) for s in (-1, 1)]]); bk(h, v, -2, -3.2, STAAL)
        h.knop(320, 512, 2, 'o1+2 r1', -3, STAAL)
    d = eigen(g, doe); g.b.d.append({'g': d, 'm': [1, 0, 0, 0, 0, 1, 0, F-FB, 0, 0, 1, 0]})
    # rollaag, stoep en fundering
    n = int((XV-X0)/3.6)
    for i in range(n): R_(g, FB-12, 587.4, FB+2, 594.6, X0+i*3.6+.3, X0+(i+1)*3.6-.3, BAK)
    R_(g, FB-11, 588, FB+1, 594.4, X0, XV, MORTEL); R_(g, FB-13, 595, FB+3, 606, X0, XV, N); laag_x(g, [(FB-12, 606), (FB+2, 606), (FB+2, 613), (FB+16, 613), (FB+16, 632), (FB-26, 632), (FB-26, 613), (FB-12, 613)], X0, XV, 4.6, 13.1, nul=F, terug=.8)
    R_(g, FB+2.6, 587.6, FB+26, 599.5, 298, 384, N)
    # dak
    L_(g, [(0, kap_b(0)), (FB+20, kap_b(FB+20)), (FB+20, kap_b(FB+20)+2.6), (0, kap_b(0)+2.6)], X0, XV-3, HOUT)
    dakschild(g, [(X0, -F, kap_b(0)), (XV-3, -F, kap_b(0)), (XV-3, FB+20-F, kap_b(FB+20)), (X0, FB+20-F, kap_b(FB+20))], 21, 13, LOOD, 'ruit', .5)
    for i in range(10): x = 157+i*49.3; L_(g, [(0, kap_b(0)+2.8), (FB+14, kap_b(FB+14)+2.8), (FB+14, kap_b(FB+14)+9), (FB+2, kap_b(FB+2)+13), (0, kap_b(0)+13)], x-3, x+3)
    R_(g, 0, 352+13.4, 12, 352+22, X0, XV-5); R_(g, 113, kap_b(117)+13.2, 121, kap_b(117)+22, X0, XV-5)          # muurplaat en gording
    R_(g, FB-13, 391, FB-1, 399.6, X0, XV-5); R_(g, FB-10, 399.8, FB-1, 404, X0, XV-5)


def baan(g):
    """Wat er in de baan staat: de vloer van planken tussen de opstaande kanten, de bank langs de ramen en de goot waarin de ballen terugrollen."""
    x0, x1 = X0, XV-6
    R_(g, 137, 587, FB-12, 596, x0, x1, BETON); R_(g, 137, 596.2, FB-12, 605, x0, x1, N); R_(g, 0, 587, 26, 596, x0, x1, BETON); R_(g, 0, 596.2, 26, 605, x0, x1, N); R_(g, 33.4, 596.4, 129.6, 605, x0, x1, N)
    for i in range(7): R_(g, 33.8+i*13.7+.3, 588, 33.8+(i+1)*13.7-.3, 593.2, x0, x1)
    for i in range(9): R_(g, 33.4, 593.3, 129.6, 596.2, x0+20+i*54-4, x0+20+i*54+4)
    R_(g, 130, 569, 133, 596, x0, x1)                                     # de opstaande kant met zijn paaltjes
    for i in range(7): x = x0+32+i*70; R_(g, 133, 570, 137, 646, x-3.4, x+3.4); R_(g, 26.4, 544, 33, 640, x-3.4, x+3.4); [L_(g, [(0, a), (0, a+8.6), (39, e+8.6), (39, e)], x+3.6+3*k, x+6+3*k) for k, (a, e) in enumerate(((508, 546), (560, 526)))]
    L_(g, unary_union([LineString([(12.6, 480), (26.4, 494), (39, 480)]).buffer(1.3, join_style=2, cap_style=2), box(11.4, 480, 13.8, 524), box(37.8, 480, 40.2, 521), LineString([(12.6, 523), (26, 534), (39, 520)]).buffer(1.3, join_style=2, cap_style=2)]), x0, x1)
    R_(g, 188, 552.4, FB-10, 555.6, x0, x1)                                # de bank
    for i in range(5):
        x = x0+40+i*108; L_(g, [(FB-10, 556), (190, 556), (193, 561), (199, 564), (203, 570), (208, 572), (207, 576), (201, 579), (199, 587), (FB-10, 587)], x-2, x+2)


def opening(g):
    """Het spant tussen het vertrek en de baan: doorgaande stijlen, een trekbalk, twee schoren met gezaagde vullingen en daarboven metselwerk tot onder het dak."""
    a, e = XV-5, XV+5
    for D0, D1, y0 in ((0, 10, 285), (74, 84, 0), (149, 158, 343), (220, 230, 0), (299, 309, 0)): L_(g, [(D0, max(y0, kap_v(D0)+15)), (D1, max(y0, kap_v(D1)+15)), (D1, 397 if 74 <= D0 < 200 else 587), (D0, 397 if 74 <= D0 < 200 else 587)], a, e)
    R_(g, 10, 397, 299, 406, a, e); R_(g, 230, 526, 299, 534, a, e); R_(g, 230, 579, 299, 587, a, e); L_(g, [(10, kap_v(10)+4), (300, kap_v(300)+4), (300, kap_v(300)+15), (10, kap_v(10)+15)], a, e)
    for D0, D1 in ((10, 220),):
        for s, D in ((1, D0), (-1, D1)):
            f = lambda d: D+s*d
            L_(g, [(f(0), 429), (f(8), 429), (f(70), 406), (f(82), 406), (f(82), 406.2), (f(8), 436), (f(0), 437)], a+1, e-1); L_(g, [(f(0), 406), (f(8.4), 406), (f(8.4), 437), (f(6), 443), (f(6.6), 448), (f(2.4), 451), (f(3), 455), (f(0), 458)], a+1, e-1)
            v = Polygon([(f(9), 407), (f(66), 407), (f(9), 428)]); G = [LineString(spiraal_(f(x), y, r, k*s, 1.2)).buffer(1.1, quad_segs=2) for x, y, r, k in ((17, 416, 6.6, 1), (31, 413, 5, -1), (43, 411, 3.4, 1), (12.6, 424, 3, -1))]
            L_(g, unary_union(G+[v.boundary.buffer(1.4)]).intersection(v), XV-1.4, XV+1.4)
    R_(g, 109, 406, 121, 410, a+1, e-1); g.draai(XV, 422, .5, [(0, 0), (2, 1), (4, 2.6), (6, 1.4), (7, 4.4), (10, 5), (11, 3), (12, 3)], 115-F, mat=HOUT)
    # het bord in het middenvak en het metselwerk
    vak = [Polygon([(p, kap_v(p)+15), (q, kap_v(q)+15), (q, 397), (p, 397)]) for p, q in ((10, 74), (84, 149), (158, 220), (230, 299))]
    bord = box(88, 374, 146, 393); R_(g, 87, 373, 147, 394, XV+.6, XV+3, WIT); L_(g, bord.boundary.buffer(1.4, join_style=2), XV+2.8, XV+4.2)
    vak[1] = vak[1].difference(box(84, 371, 149, 397)); R_(g, 84, 369.4, 149, 372.4, a+.6, e-.6)
    def kant(h, l, s):                                                  # s = 1: x telt van de achtermuur af, s = -1: van de voorgevel af
        z = lambda q: Polygon([(p if s > 0 else F-p, y) for p, y in q.exterior.coords])
        for q in vak+[box(230, 406, 299, 526), box(230, 534, 299, 579)]: stenen_h(h, z(q), 3.8, 8.8, -1.6, 2.6, voeg=.5, y0=250, wissel=lambda i, x: BAK if i % 2 else GEEL)
    wandvlak(g, (a, -F), (a, 0), lambda h, l: kant(h, l, 1)); wandvlak(g, (e, 0), (e, -F), lambda h, l: kant(h, l, -1))


def zijwand(g):
    """De rechterwand van het vertrek: metselwerk tussen stijlen, met twee ramen."""
    def doe(h, l):
        z = lambda D: l-D; S = [5, 79, 125, 171, 217, 304]
        for D in S: bk(h, Polygon([(z(D)-5, kap_v(D+5)+13), (z(D)+5, kap_v(D-5)+13), (z(D)+5, 587), (z(D)-5, 587)]), 0, -10)
        for p, q in zip(S, S[1:]):
            A, E = z(q)+5, z(p)-5; raam = p in (79, 171)
            for y0, y1 in ((397, 406), (526, 534), (579, 587)): bk(h, (A, y0, E, y1), 0, -10)
            bk(h, [(A, kap_v(q-5)+4), (E, kap_v(p+5)+4), (E, kap_v(p+5)+13), (A, kap_v(q-5)+13)], 0, -10)
            O = [Polygon([(A, kap_v(q-5)+13), (E, kap_v(p+5)+13), (E, 397), (A, 397)])]+([] if raam else [box(A, 406, E, 526)])+[box(A, 534, E, 579)]
            stenen_h(h, O, 3.8, 8.8, -1.6, 7, voeg=.5, y0=250, wissel=lambda i, x: BAK if i % 2 else GEEL)
            if raam: raam_169(h, A, E, -.6)
    wandvlak(g, (XR, 0), (XR, -F), doe)


def vertrek(g):
    """Het vertrek van de kegelaars: voorgevel met dubbele deur, zijwand, zoldering in de vorm van een zadeldak, dak en vloer."""
    h = g; opening(g); zijwand(g)
    for a, e in ((692, 738), (861, 907)): raam_169(h, a, e, 0)
    for a, e in ((646, 687), (912, 952)): steenvak(h, a, 414, e, 524, 0); steenvak(h, a, 535, e, 576, 0, 1)
    for a, e in ((694, 736), (863, 905)): steenvak(h, a, 535, e, 576, 0, 1)
    for x, b in ((689.6, 4.6), (909.4, 5)): stijl_169(h, x, 405, 587, b, 0, [(524, 535)])
    for x, b in ((638, 11), (743.5, 11), (855.5, 11), (957.5, 11)): stijl_169(h, x, 398, 587, b, .8, [(524, 535)])
    for a, e in ((643.6, 738), (861, 952)): bk(h, (a, 525.5, e, 533.6), .8, -11); bk(h, (a, 577.4, e, 587), .8, -11)
    bk(h, (643.6, 398, 952, 411.4), .2, -9.8)
    # de dubbele deur met smeedwerk voor het glas
    bk(h, (749, 411.4, 850, 424), -.4, -9); bk(h, (749, 424, 850, 431), .6, -9); venster_h(h, (749, 413, 850, 424), 2, 1, -1, 5, 1.6, 2)
    for s in (0, 1):
        a, e = (749.4, 799) if not s else (799.4, 850); q = box(a, 431, e, 586.6); lx, ld = (757, 790) if not s else (807.5, 840.5)
        r = unary_union([box(lx, 452, ld, 526), Point((lx+ld)/2, 452).buffer(16.5, quad_segs=8)]); p = vak8(lx-1, 534, ld+1, 569, 3.4)
        bk(h, q, -1.6, -6.6, HOUT, [r, p]); bk(h, r.buffer(.3), -4.6, -5.4, GLAS); bk(h, p.buffer(.3), -4, -6, HOUT); bk(h, (lx+5, 540, ld-5, 563), -3, -4.4)
        m = (lx+ld)/2; ring = lambda x, y, q, d=.9: Point(x, y).buffer(q+d, quad_segs=8).difference(Point(x, y).buffer(q-d, quad_segs=8)); IJ = [box(m-.8, 436, m+.8, 526)]     # drie ringen met een kruis en krullen ertussen
        for y in (452, 482, 511): IJ += [ring(m, y, 14), ring(m, y, 4.6), box(m-14, y-.8, m+14, y+.8), *[Point(m+a*9.4, y+b*9.4).buffer(1.6, quad_segs=3) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]]
        IJ += [LineString(spiraal_(m+a*10.4, y, 4.4, -a, 1.1, math.pi/2)).buffer(.8, quad_segs=2) for y in (467, 496.6) for a in (-1, 1)]
        for d in delen(unary_union(IJ).intersection(r.buffer(.8))): bk(h, d, -2.4, -3.6, STAAL, klein=.2)
        bk(h, (a+.4, 575, e-.4, 583), -.6, -2)
    bk(h, (796.6, 431, 801.8, 565), 0, -4); bk(h, (795, 565, 803.4, 586), .8, -3); h.knop(799.2, 508, 2, 'o1+2.4 r1', 0, STAAL)
    # dak: planken, zink in ruiten en roeven
    D1 = 336.; L_(g, [(0, kap_v(0)), (D1, kap_v(D1)), (D1, kap_v(D1)+2.8), (0, kap_v(0)+2.8)], 595, 1005)
    dakschild(g, [(595, -F, kap_v(0)), (1005, -F, kap_v(0)), (1005, D1-F, kap_v(D1)), (595, D1-F, kap_v(D1))], 23, 17, LOOD, 'ruit', .5)
    for i in range(7): x = 646+i*50.5; L_(g, [(0, kap_v(0)-6), (D1, kap_v(D1)-6), (D1, kap_v(D1)-.2), (0, kap_v(0)-.2)], x-1.5, x+1.5, LOOD); g.draai(x, 256, 1.2, [(0, 0), (4, .4), (9, -1)], 2-F, mat=LOOD)
    for i in range(9): x = 605+i*47.75; L_(g, [(0, kap_v(0)+3), (D1-8, kap_v(D1-8)+3), (D1-8, kap_v(D1-8)+9), (F, kap_v(F)+14.6), (0, kap_v(0)+14.6)], x-3.4, x+3.4)
    R_(g, 0, 274.6, 10, 285, XV, XR-10); R_(g, 149, 331, 158, 343, XV+5, XR-10); R_(g, 298, 391.4, 308, 398, XV+5, XR-10)
    i0 = len(g.b.d); goot_169(g, h, 593, 1007, D1+2, 382, [])
    for x in (640, 740, 858, 957): hanger(g, x, F, D1+2); bekleed(h, x, D1-F+4); antefix(h, x, 383, D1-F+4)
    for x in (593, 1007): windveer_169(g, x, (0, kap_v(0)), (D1+6, kap_v(D1+6)), 1)
    # de zoldering daalt vanaf het midden ook naar achteren
    L_(g, [(153, 322), (0, 384), (0, 387), (153, 325)], XV+5, XR-10)
    for i in range(7): x = 660+i*45.3; L_(g, [(153, 325.4), (0, 387.4), (0, 398), (149, 337)], x-3.4, x+3.4)
    # vloer, stoep en fundering
    [(R_(g, d, 587, e, 596, x, XR-1, BETON), R_(g, d, 596.2, e, 605, x, XR-1, N)) for d, e, x in ((0, FB-12, XV-6), (FB-12, F-12, XV-3))]
    for i in range(int((XR-XV+6)/3.6)): R_(g, F-12, 587.4, F+2, 594.6, XV-6+i*3.6+.3, XV-6+(i+1)*3.6-.3, BAK)
    R_(g, F-11, 588, F+1, 594.4, XV-5, XR-.8, MORTEL); R_(g, F-13, 595, F+3, 606, XV-6, XR+1, N); laag_x(g, [(F-12, 606), (F+2, 606), (F+2, 613), (F+18, 613), (F+18, 632), (F-24, 632), (F-24, 613), (F-12, 613)], XV-6, XR, 4.6, 13.1, nul=F, terug=.8)
    R_(g, F+2.6, 587.6, F+36, 599.5, 735, 862, N)
    for a, e, D in ((XV-6, XV+4, FB+3), (XR-10, XR+1, 0)): R_(g, D, 587.4, F-13, 594.6, a+1.4, e-1.4, MORTEL); R_(g, D, 595, F-13, 606, a, e, N); R_(g, D, 606, F-12.4, 612.6, a+1.4, e-1.4, MORTEL); R_(g, D, 612.6, F-24.4, 631.8, a+1.4, e-1.4, MORTEL)
    def voet(h, p, q, a, b, c, d): stenen_h(h, box(p, 587.6, q, 594.8), 3.6, 13., 1, 2.2, voeg=.5, y0=587.6); stenen_h(h, unary_union([box(a, 606.2, b, 613.1), box(c, 613, d, 632)]), 4.6, 13., 1, 2.2, voeg=.6, y0=608.4)
    wandvlak(g, (XR, 0), (XR, -F), lambda h, l: voet(h, 13, l, 12.3, l, 24.3, l)); wandvlak(g, (XV-5, -F), (XV-5, 0), lambda h, l: voet(h, FB+3, l-13, FB+2.3, l-12.3, FB+16.3, l-24.3))


def gebouw_169(g, x0=X0, x1=1012.):
    """Alle onderdelen tussen x0 en x1."""
    def doe(h):
        gevel_baan(h); goot_169(h, h, X0, 591, FB+21, 383, [201, 305, 377, 481, 533]); baan(h); vertrek(h)
        for x in (253.5, 430.5): hanger(h, x, FB, FB+22); bekleed(h, x, FB-F+23); antefix(h, x, 384, FB-F+23)
        # de muur van het gebouw waar de kegelbaan tegenaan staat
        for a, e, y in ((X0, 645, 352), (645, 960, 262), (960, 1050, 632)):                              # binnen, onder de hoogte y, is de muur gepleisterd
            laag_x(h, unary_union([box(-15, 236, -.4, y), box(-15, 236, -3, 632)]), a, e, 6., 15., voeg=.7, nul=F, terug=.8)
            if y < 632: R_(h, -3.4, y, -.1, 632, a, e, WIT)
    return knip_x(eigen(g, doe), x0, x1)


def fig_1(g): leg_x(g, gebouw_169(g, X0, 1050))


def fig_2(g):
    """Over het vertrek, met het gezicht op de baan; de baan zelf is ingekort."""
    D = gebouw_169(g, 330, 800)
    def eind(h):
        for i in range(16): R_(h, 1+i*13.6, max(kap_b(i*13.6)+14, 300), 1+(i+1)*13.6-.4, 605, 326, 329.6)
        for c, n in zip((115, 97, 81, 65, 48), (1, 2, 3, 2, 1)):
            for j in range(n): h.draai(352+(j-(n-1)/2)*34, 588, 4.6, [(0, 0), (2, .2), (14, -1), (34, -3), (36, -3.2), (37, -1.2), (39, -.4), (41, -1.2), (43, -4)], c-F, mat=AHORN)
    leg_x(g, D+eigen(g, eind), -90, (800, -F), (506, 0), 446)


def fig_3(g): leg_x(g, gebouw_169(g, 548, 1012), 90, (548, -F), (603, 0), 446)


def fig_4(g):
    """De plattegrond, met lage muren naar de kijker toe: onder de voorgevel, boven de muur van het hoofdgebouw."""
    Z, V = 26., 3.; zet = lambda v, z0, z1, m: bk(g, v, z1, z0, m)
    def muur(*v): zet(unary_union([box(*q) for q in v]), 0, Z, WIT); zet(unary_union([box(*q) for q in v]), Z, Z+.5, LEI)
    muur((86, 1221, 931, 1226.4), (925, 1221, 933, 1232), (960, 1221, 968, 1232), (968, 1221, 1044, 1226.4), (930, 1216, 963, 1220.8))
    muur((92, 1226.6, 97, 1310), (90, 1318, 99, 1335), (98.6, 1337, 121, 1344), (160, 1337, 180, 1344)); muur((286, 1337, 307, 1344), (347, 1337, 369, 1344)); muur((479, 1337, 500, 1344), (541, 1337, 563, 1344)); muur((673, 1337, 695, 1344), (735, 1337, 757, 1344))
    muur((863, 1345, 869, 1376), (870, 1377, 890, 1383.6), (1008, 1377, 1026, 1383.6), (1024.6, 1233, 1032, 1248), (1024.6, 1256, 1032, 1275), (1024.6, 1330, 1032, 1350), (1024.6, 1356, 1032, 1376))
    S = [(92, 1311, 98.6, 1317.6), (92, 1337, 98.4, 1344), (121.4, 1337, 125, 1344), (156, 1337, 159.6, 1344), (180.4, 1337, 185, 1344), (282, 1337, 285.6, 1344), (307.4, 1337, 312, 1344), (342, 1337, 346.6, 1344), (369.4, 1337, 374, 1344), (474, 1337, 478.6, 1344),
        (500.4, 1337, 505, 1344), (536, 1337, 540.6, 1344), (563.4, 1337, 568, 1344), (668, 1337, 672.6, 1344), (695.4, 1337, 700, 1344), (730, 1337, 734.6, 1344), (757.4, 1337, 762, 1344), (863, 1337, 869, 1344.6), (863, 1376.4, 869.6, 1383.6), (890.4, 1377, 894, 1383.6),
        (916, 1377, 919.6, 1383.6), (974.4, 1377, 978, 1383.6), (1003, 1377, 1007.6, 1383.6), (1026.4, 1376.4, 1032, 1383.6), (1024.6, 1226.8, 1032, 1232.6), (1024.6, 1248.4, 1032, 1255.6), (1024.6, 1275.4, 1032, 1279), (1024.6, 1301, 1032, 1305), (1024.6, 1326, 1032, 1329.6), (863, 1227, 869, 1233)]
    R = []
    for a, e in ((185.4, 281.6), (374.4, 473.6), (568.4, 667.6), (762.4, 862.6)):              # de vierlichten
        s = (e-a+4)/4; R += [(a+i*s, 1337, a+(i+1)*s-4, 1344) for i in range(4)]; S += [(a+i*s-3.8, 1337, a+i*s-.2, 1344) for i in range(1, 4)]
    R += [(894.4, 1377, 915.6, 1383.6), (978.4, 1377, 1002.6, 1383.6)]
    for q in S: zet(q, 0, Z+1, HOUT)
    for q in R: raam_(g, box(*q), ((q[0], q[1]), (1, 0), q[2]-q[0], (0, 1), q[3]-q[1]), V, Z, Z-V)
    for y0, y1 in ((1279.4, 1300.6), (1305.4, 1325.6)): raam_(g, box(1024.6, y0, 1032, y1), ((1024.6, y0), (0, 1), y1-y0, (1, 0), 7.4), V, Z, Z-V)
    for a, e in ((125, 156), (312, 342), (505, 536), (700, 730), (919.6, 974.4)): zet((a+.1, 1337, e-.1, 1344) if a < 900 else (a+.1, 1377, e-.1, 1383.6), 0, V+.4, N)
    for a, e, y in ((119, 161, 1344), (306, 348, 1344), (499, 542, 1344), (694, 736, 1344), (916, 979, 1383.7)): zet((a, y+.2, e, y+(9.4 if y < 1350 else 11)), 0, 2, N)
    # vloeren: planken onder de kegels en op de baan, beton in de gang en in het vertrek
    zet([(98, 1300), (180, 1300), (282, 1290), (862, 1290), (862, 1336.8), (98.8, 1336.8)], 0, V-.4, BETON); zet((869.2, 1226.6, 1024.4, 1376.8), 0, V-.4, BETON); zet((862, 1292, 869.2, 1336.8), 0, V-.4, BETON); zet((97.2, 1226.6, 868.8, 1241), 0, V-.6, BETON); zet((184, 1244.4, 868.8, 1288.4), 0, V-2, MORTEL)
    for i in range(9): zet((97.2, 1227+i*8.95+.25, 180, 1227+(i+1)*8.95-.25), V-1, V, HOUT)
    for y0, y1 in ((1244.4, 1258), (1258.4, 1271.4), (1271.8, 1288.4)): zet((180.4, y0, 868 if 1250 < y0 < 1270 else 897, y1), V-1, V, HOUT)
    zet([(180.4, 1288.8), (281, 1288.8), (180.4, 1298)], V-1, V, HOUT)
    for y0, y1 in ((1244.6, 1258.6), (1272.6, 1288.4)):                                        # het raam van regels aan het begin van de baan
        for x in (809, 831, 852, 874, 895): zet((x-1, y0, x+1, y1), V, V+1.4, NOTEN)
        for y in (y0+.8, (y0+y1)/2, y1-.8): zet((809, y-.6, 896, y+.6), V, V+1.2, NOTEN)
    zet(LineString([(181, 1299), (282, 1289.6), (898, 1289.8)]).buffer(.9, cap_style=2), V, V+6, HOUT)      # de opstaande kant met paaltjes
    for i in range(27): x = 208+i*25.2; y = 1299-(x-181)*.093+1 if x < 282 else 1290.8; zet((x-1.4, y, x+1.4, y+2.4), V, V+6, HOUT)
    zet((97.2, 1308, 180, 1311), V, Z, HOUT); zet((180.4, 1300, 183, 1336.8), V, Z, HOUT); zet((99.2, 1311.4, 111, 1336.6), V, V+9, HOUT)     # het afgeschoten hokje van de kegeljongen
    for i in range(5): zet((112, 1311.6+i*5+.2, 180, 1311.6+(i+1)*5-.2), V-.4, V, HOUT)
    zet((184, 1241.2, 898, 1244), V, V+7, HOUT)                                                 # de goot voor de ballen
    zet((184, 1229.8, 897, 1231.6), V+9, V+13, HOUT); zet((184, 1236.6, 897, 1238), V+9, V+13, HOUT); zet((184, 1231.6, 897, 1236.6), V+9, V+10, HOUT); zet((895, 1227, 898, 1241), V, V+14, HOUT)
    for i in range(14): zet((217+i*49.2-1.2, 1227, 217+i*49.2+1.2, 1241), V, V+8.9, HOUT)
    for a, e in ((186, 306), (348, 499), (542, 694), (736, 861.6)): zet(box(a, 1322, e, 1336.6), V+7.6, V+9, HOUT); [zet((x-1, 1325, x+1, 1336), V, V+7.6, HOUT) for x in (a+14, (a+e)/2, e-14)]     # de banken
    zet([(141, 1243.6), (163.4, 1265), (141.6, 1287.6), (119, 1265)], V, V+.5, AHORN)
    for x, y in ((142, 1249), (133, 1257), (149, 1257), (125.6, 1265), (141, 1265), (156.6, 1265), (133.6, 1272), (148.6, 1273), (141, 1280)): g.knop(x, y, 2.4, [(0, 0), (.4, 1), (.8, 7), (1.1, 13), (1.1, 14.4), (.6, 15.4), (.6, 17), (1.5, 18.6)], V+.5, AHORN)


@blad(B_169, 'Kegelbaan', (-26, 16), 1593)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4): f(g)
