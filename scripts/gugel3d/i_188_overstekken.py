"""Gugel, plaat IV.50: oud-Duitse vakwerkbouw. Overstekende verdiepingen in doorsnede en van voren, met gesneden dorpels, balkkoppen, consoles en stijlen."""
from i_187_vakwerkhuis import *
import scipy.ndimage as nd
from i_20_poorten import beeld_
from i_139_balkprofielen import inkt, contouren, bewaard, vlak_uit, schijfje

B_188 = '222L'


# --- Doorsneden ------------------------------------------------------------------------------
def kopshout(g, v, D, u=0., ringen=1):
    """Een doorgezaagde balk: kops hout met een paar jaarringen, D diep."""
    v = g.vorm(v); x0, y0, x1, y1 = v.bounds; c = Point((x0+x1)/2, (y0+y1)/2); r = min(x1-x0, y1-y0)/2; [g.vlak(p, u, D, KOPS) for p in delen(v)]
    for k in (.34, .62, .88) if ringen else (): [g.vlak(p, u+.25, -u, HOUT, klein=.1) for p in delen(c.buffer(r*k, quad_segs=7).exterior.buffer(.3).intersection(v.buffer(-1.4)))]


def steenmuur(g, x0, x1, Y, D, u=0.):
    """Een doorgesneden halfsteensmuur: lagen tussen de hoogten Y, om en om een strek of twee koppen."""
    for i, (a, e) in enumerate(zip(Y, Y[1:])):
        for p, q in ([(x0, x1)] if i % 2 else [(x0, (x0+x1)/2-.7), ((x0+x1)/2+.7, x1)]): g.vlak((p, a+1, q, e-1), u, D, BAK)
    g.vlak((x0+.6, Y[0]+.4, x1-.6, Y[-1]-.4), u-1, D-.6, MORTEL)


def breukmuur(g, P, y0, laag, D, u=0.):
    """Metselwerk dat op de tekening is afgebroken: lagen binnen de omtrek P."""
    stenen_in(g, g.vorm(P), laag, 27, u, D, BAK, 1.6, y0)


def schuinplank(g, A, B, b, D, u=0.):
    """Het schuine beschot tussen de dorpel en de muurplaat, haaks doorgezaagd."""
    g.vlak(lat(A, B, b), u, D, KOPS); n = 4; [g.vlak(lat((A[0]+(B[0]-A[0])*(i+.5)/n-1, A[1]+(B[1]-A[1])*(i+.5)/n+1), (A[0]+(B[0]-A[0])*(i+.5)/n+1, A[1]+(B[1]-A[1])*(i+.5)/n-1), .5), u+.25, 0, HOUT, klein=.1) for i in range(n)]


def opzij_(g, X, kant, midden, doe):
    """Teken `doe(h)` met de voorkant naar opzij: links (-1) of rechts (1) van X; in h is x = 0 het midden, `midden` achter het snijvlak."""
    zij_(g, X, kant, lambda h: verschoven(h, midden if kant > 0 else midden, doe))


def verschoven(h, dx, doe):
    w = Bouw(); w.X = 9e3; doe(Gevel(w, h.H)); zet_om(h, (1, 0, 0, dx, 0, 1, 0, 0, 0, 0, 1, 0), lambda q: q.b.d.extend(w.d))


# --- Snijwerk --------------------------------------------------------------------------------
def lobroos(g, x, y, r, n, u=0., rand=2.4, draai=0., diep=5., vak=None, mat=HOUT):
    """Een rond veld met een ring en een drie- of vierpas, uitgediept in een vierkant."""
    R = r-rand; k = R*(.5 if n == 4 else .52); s = R-k-1.2; lob = unary_union([Point(x+s*math.sin(math.radians(draai+360*i/n)), y-s*math.cos(math.radians(draai+360*i/n))).buffer(k*.94, quad_segs=9) for i in range(n)])
    schijf = Point(x, y).buffer(r, quad_segs=16); ring = schijf.difference(Point(x, y).buffer(r-1.7, quad_segs=16)); q = vak or box(x-r-1, y-r-1, x+r+1, y+r+1); g.vlak(q.difference(schijf), u-1.6, 12, mat, klein=.4); g.vlak(ring, u, 12, mat); g.vlak(Point(x, y).buffer(r-1.5, quad_segs=16).difference(lob), u-2.6, 12, mat, klein=.4); g.vlak(schijf, u-diep-2.6, 14, mat)
    if n == 4: g.vlak(Point(x, y).buffer(R*.16, quad_segs=4), u-diep, 12, mat)
    for a in (45, 135, 225, 315): X, Y = x+math.sin(math.radians(a))*r*1.21, y-math.cos(math.radians(a))*r*1.21; h = [(X, Y), (X-(r*.42 if X > x else -r*.42), Y), (X, Y-(r*.42 if Y > y else -r*.42))]; vak is None and g.vlak(h, u, 12, mat)


def beeld_1(g, x, U, vrouw=1, y0=395., y1=500.):
    """Een gesneden beeldje op een console: een vrouw in een lang gewaad, of een man met mantel en staf."""
    u, h = U+17, y1-y0
    if vrouw:
        hals(g, x, u, [(13, y1), (12.6, y1-8), (11.6, y1-24), (11, y1-36), (10, y1-46), (7.4, y1-56)], HOUT); beeld_(g, x, y0, y1, u, -1, 'golf', (((-.16, .36), (-.05, .45)), ((.17, .35), (.07, .41))), .01, 1, 1, HOUT)
        for i in range(9): a = math.radians(-84+21*i); X = lambda q: x+q*math.sin(a)+(q-8)*.5; V = lambda q: u+q*math.cos(a); stok(g, (X(12.6), V(12.4), y1-1), (X(8.4), V(8.2), y1-54), 2, 1., HOUT)
    else:
        beeld_(g, x, y0, y1, u, 1, 'krul', (((-.17, .35), (-.13, .47)), ((.19, .33), (.1, .4))), .03, -1, 0, HOUT); stok(g, (x-13, u+7, y0+4), (x-14.6, u+7, y1-1), 1.3, 1.3, HOUT)
        hals(g, x, u, [(9, y0+h*.66), (12.4, y0+h*.63), (13.4, y0+h*.57), (12, y0+h*.51), (8.4, y0+h*.47), (9.6, y0+h*.44)], HOUT); [stok(g, (x+12.6*math.sin(e), u+12.6*math.cos(e), y0+h*.63), (x+8.6*math.sin(e), u+8.6*math.cos(e), y0+h*.47), 2, 1.4, HOUT) for e in (math.radians(-80+20*i) for i in range(9))]
        kop(g, x, y0+h*.085, h*.15, u+h*.075, 'krul', HOUT, .5, 0)


def rankblad(g, x0, x1, y0, y1, n, uit, mat=HOUT):
    """Een fries van zware krullende ranken met brede bladeren."""
    def maak():
        w = (x1-x0)/n; m = (y0+y1)/2; h = (y1-y0)/2; r = min(w*.42, h*.84); d = r*.13; W = lambda q: (x0+w*q, m+h*.72*math.cos(math.pi*q)); steel(g, [W(i/14) for i in range(n*14+1)], d, d, uit, 1.25, mat)
        for i in range(n):
            s = 1 if i % 2 == 0 else -1; c = x0+w*(i+.5); steel(g, voluut(c, m, r, s, 180, 1.35, 30, .3), d, d*.8, uit, 1.35, mat); bol(g, c, m, r*.26, r*.26, hoog=r*.3, uit=uit, mat=mat)
            for e, tilt, l in ((40, 55, .62), (-5, 60, .7), (-48, 60, .66), (-100, 62, .6)): a = math.radians(e); X, Y = c+r*.94*math.cos(a), m-s*r*.94*math.sin(a); bloemblad(g, X, Y, r*l, r*.4, 90-s*e+s*tilt, r*.24, uit, .7, mat)
            for e, tilt, l in ((95, 40, .5), (150, 30, .5), (215, -40, .5)): a = math.radians(e); X, Y = c+r*.9*math.cos(a), m-s*r*.9*math.sin(a); bloemblad(g, X, Y, r*l, r*.34, 90-s*e+s*tilt, r*.2, uit, .7, mat)
            for e in (20, 110, 200, 290): a = math.radians(e); bloemblad(g, c+r*.12*math.cos(a), m-r*.12*math.sin(a), r*.44, r*.26, 90-e, r*.2, uit, .8, mat)
    g.samen(maak)


def getekend(blad_, vak, marge=1., klein=1.6, niveau=.5, glad_=1.1, dun=0.):
    """Het witte snijwerk op de donkere grond binnen een vak van de plaat, als vlakken met gaten; `dun` haalt streepjes van de arcering weg."""
    def doe():
        m = ~inkt(blad_, vak, (), niveau); h = np.zeros(m.shape, bool); i = lambda v, w: max(0, int(round((v-w+6)*4))); h[i(vak[1]+marge, vak[1]):i(vak[3]-marge, vak[1]), i(vak[0]+marge, vak[0]):i(vak[2]-marge, vak[0])] = 1; m = m & h; m = nd.binary_opening(m, schijfje(int(round(dun*4)))) if dun else m; uit = []
        for d in contouren(m, vak, klein, glad_): d = d.simplify(.14); uit += [Polygon(q.exterior, [e for e in q.interiors if Polygon(e).area > .5]) for q in delen(d) if q.area > klein]
        return [[[round(float(e), 1) for c in k.coords[:-1] for e in c] for k in (d.exterior, *d.interiors)] for d in uit]
    return [q for v in bewaard(blad_, 'snij '+' '.join(f'{v:g}' for v in vak), ['snij', list(vak), marge, klein, niveau, glad_, dun], doe) for q in delen(vlak_uit(v))]


def in_stukken(d, n=10):
    """Een vlak met veel gaten in stukken met hooguit n gaten."""
    if len(d.interiors) <= n: return [d]
    x0, y0, x1, y1 = d.bounds; c, e = (x0+x1)/2, (y0+y1)/2; W = (box(x0-1, y0-1, c, y1+1), box(c, y0-1, x1+1, y1+1)) if x1-x0 > y1-y0 else (box(x0-1, y0-1, x1+1, e), box(x0-1, e, x1+1, y1+1)); return [q for w in W for p in delen(d.intersection(w)) for q in in_stukken(p, n)]


def op_tiende(p): return Polygon([(round(x, 1), round(y, 1)) for x, y in p.exterior.coords], [[(round(x, 1), round(y, 1)) for x, y in i.coords] for i in p.interiors if Polygon(i).area > .2]).buffer(0) if p.geom_type == 'Polygon' and not p.is_empty else p


def snij(g, vak, u, h=1.6, blad_=B_188, mat=HOUT, binnen=None, om=None, trap=1, **k):
    """Snijwerk van de plaat als relief op het vlak u, met `trap` in twee hoogten; `om` rekent een punt van de plaat om naar het tekenvlak."""
    def maak():
        for d in getekend(blad_, vak, **k):
            d = d if binnen is None else d.intersection(binnen)
            for v, z in ((d, h*.55), (d.buffer(-.34, join_style=2), h)) if trap else ((d, h),):
                for q in delen(v):
                    if q.area > .8:
                        for w in in_stukken(q): w = Polygon([om(e) for e in w.exterior.coords], [[om(e) for e in i.coords] for i in w.interiors]).buffer(0) if om else w; [g.vlak(e, u+z, 1-u, mat, klein=.3) for e in delen(op_tiende(w))]
    maak()


def console_1(g, x, U, vrouw=1, b=36., mat=HOUT):
    """De console onder een balkkop: dekstuk, schuin rugblad, een beeldje en een voetstuk dat in de stijl verloopt."""
    dwarsklos(g, x, b, [(U-1, 369), (U+46, 369), (U+46, 379), (U+42, 380), (U+41, 385), (U+37, 387), (U+36, 392), (U-1, 392)], mat); dwarsklos(g, x, b+2, [(U-1, 380), (U+43.4, 380), (U+43.4, 382.4), (U-1, 382.4)], mat); dwarsklos(g, x, b-4, [(U-1, 392), (U+12.6, 392), (U+3, 548), (U-1, 551)], mat); beeld_1(g, x, U+4, vrouw)
    dwarsklos(g, x, b-5, [(U-1, 500), (U+34, 500), (U+34, 505), (U+31, 506.6), (U+31, 510), (U+26, 513), (U+26, 519), (U+21, 521), (U+12, 534), (U+12, 538), (U+9, 540), (U+2, 550), (U-1, 550)], mat)
    for y, e in ((502.6, 35), (511.6, 28.4), (536, 13.4)): dwarsklos(g, x, b-3.4, [(U, y-1.2), (U+e, y-1.2), (U+e, y+1.2), (U, y+1.2)], mat)
    for s in (1, -1): stok(g, (x+s*(b/2-3.4), U+12.6, 394), (x+s*(b/2-3.4), U+4, 498), 1.5, 1.5, mat)


def hol_(u0, u1, y0, y1, n=9):
    """Een holle kwartboog van (u1, y0) aan de voorkant naar (u0, y1) aan de muur."""
    return [(u1-(u1-u0)*math.sin(math.pi/2*i/n), y1-(y1-y0)*math.cos(math.pi/2*i/n)) for i in range(n+1)]


def balkeind(g, x, b, u, L, y0, yb, y1, a, gezicht=0, mat=HOUT):
    """Een balkkop die onder de dorpel uitsteekt: vlak tot `yb`, daaronder een holte van `a` diep met een kop erin; L is de lengte naar achteren."""
    P = [(u-L, y0), (u, y0), (u, yb), *hol_(u-a, u, yb, y1), (u-L, y1)]; dwarsklos(g, x, b, P, mat)
    for s in (1, -1):
        for r in (3.4, 6.6): Q = [(p, y-r*.7) for p, y in hol_(u-a-r, u-1, yb+1, y1)]; [stok(g, (x+s*b/2, *p), (x+s*b/2, *q), .7, .7, mat) for p, q in zip(Q, Q[1:])]
    dwarsklos(g, x, b+1.6, [(u-6, yb-4.6), (u+1.4, yb-4.6), (u+1.4, yb-1.6), (u-6, yb-1.6)], mat)
    if gezicht:
        h = (y1-yb)*.82; m = (yb+y1)/2+1; kop(g, x, m, h, u-a*.72, 'krul' if gezicht == 1 else 'blad', mat, .34 if gezicht > 1 else 0, 0); dwarsklos(g, x, h*.62, [(u-a-2, m-h*.3), (u-a*.55, m-h*.3), (u-a*.55, m+h*.36), (u-a-2, m+h*.36)], mat)


NEUS_3 = [(0, 700), (0, 716), (-3.6, 720), (-3, 727), (0, 733), (-1, 737.4), (-5.6, 738), (0, 742), (.4, 747), (-3, 751.6), (-9, 753), (-13.6, 747.4), (-17, 752.6), (-29, 750), (-35, 748.6), (-38, 753)]
NEUS_7 = [(0, 821), (0, 832.6), (-3, 834.6), (0, 838.6), (0, 844.6), (-5, 848), (-6.4, 855), (-2.4, 862), (0, 868), (-2, 875)]


def neus_(g, x, b, u, P, L, lijnen=(), mat=HOUT, dicht=0):
    """Een balkkop met een uitgezaagde onderkant; `lijnen` zijn ingestoken lijnen op de zijkanten, in dezelfde maten (uit, y)."""
    dwarsklos(g, x, b, [(u+p, y) for p, y in P], mat) if dicht else dwarsklos(g, x, b, [(u-L, P[0][1]), *[(u+p, y) for p, y in P], (u-L, P[-1][1])], mat)
    for s in (1, -1):
        for l in lijnen: q = [(u+p, y) for p, y in l]; [stok(g, (x+s*b/2, *a), (x+s*b/2, *e), .75, .75, mat) for a, e in zip(q, q[1:])]


def rol_blad(g, x, y, r, s, u, mat=HOUT):
    """Een krul met twee blaadjes."""
    krul(g, x, y, r, s, 90, 1.5, .3, None, u, mat); bloemblad(g, x+s*r*.7, y-r*.4, r*1.2, r*.6, s*70, r*.26, u, .8, mat); bloemblad(g, x-s*r*.5, y+r*.6, r*1.1, r*.6, s*-130, r*.26, u, .8, mat)


# --- Fig. 1 en 1a: een overstek met beelden op de consoles -------------------------------------
def fig_1(g):
    D = 46; steenmuur(g, 272.5, 305, (200, 218, 236, 256.6), D); g.vlak((264, 196, 272.5, 257), -1, D, WIT); g.vlak((305, 196, 309, 257), -1, D, WIT); kopshout(g, (264, 257, 301, 315), D); g.vlak(box(301, 257, 309, 272), 0, D, KOPS); g.vlak([(301, 272), (309, 270), (309, 315), (301, 315)], -3, D, HOUT); [g.vlak((x, 274, x+.7, 314), -2.6, 3, ZWART) for x in (303.4, 306)]
    g.vlak((136, 301, 264, 310), 0, D, HOUT); [g.vlak((136+i*18.3, 301.4, 136.6+i*18.3, 309.6), .25, 0, ZWART) for i in range(1, 7)]; schuinplank(g, (285, 314), (218, 387), 8.6, D); kopshout(g, (176, 350.6, 218, 412), D); steenmuur(g, 181, 214, [412+17.6*i for i in range(13)], D); g.vlak((176, 412, 181, 634), -1, D, WIT); g.vlak((214, 412, 218, 642), -1, D, WIT)
    # de balk achter het snijvlak met zijn kop, en de console eronder
    zij_(g, 309, 1, lambda h: verschoven(h, 27, lambda q: balkeind(q, 0, 38, 0, 174, 310.4, 321, 369, 41, 1))); zij_(g, 218, 1, lambda h: verschoven(h, 27, lambda q: (console_1(q, 0, 0), q.vlak((-19, 412, 19, 642), .2, 40, HOUT))))


def fig_1a(g):
    V = -91; a, e = 385, 722; P1, P2 = 423.5, 628
    # bovenmuur: stijlen, schoren en metselwerk in verschillende verbanden
    st = [box(402, 194, 444, 274), box(606.6, 194, 648, 274)]; sc = [Polygon([(446, 194), (482, 194), (527, 274), (494, 274)]), Polygon([(606, 194), (606, 200), (563, 274), (529, 274), (572, 194)]), Polygon([(652, 194), (690, 194), (722, 244), (722, 274), (702, 274)])]; W = box(a, 194, e, 274)
    for v in st: g.vlak(v, 0, 44, HOUT); g.vlak((v.bounds[0], 192.4, v.bounds[2], 194), -.6, 43, KOPS)
    for v in sc: g.vlak(v, -.7, 42, HOUT)
    rest = W.difference(unary_union([*st, *sc]).buffer(.3))
    for p in delen(rest): x = p.centroid.x; visgraat(g, None, -4, 12.6, 31, 32 if x < 402 else 38 if x < 500 else 0 if 650 < x else 90 if x > 575 and p.centroid.y > 230 else 0, (), 40, BAK, 1.8, p)
    # dorpel met vierpassen en een boogveld met twee draken
    ligt_(g, a, e, -44, 2.4, 273, 281); vak = box(a, 281, e, 323); velden = [box(P1-20, 282.4, P1+20, 321), box(P2-20, 282.4, P2+20, 321)]; veld = lambda c: Polygon([(c-66, 323), *ell(c, 323, 66, 36, 180, 0, 30), (c+66, 323)]).buffer(0)
    b1, b2 = veld(526), veld(731).intersection(box(0, 0, e, 999)); g.vlak(vak.difference(unary_union([*velden, b1, b2])), 0, 44, HOUT); g.vlak(b1, -7, 44, HOUT); g.vlak(b2, -7, 44, HOUT)
    for c in (526, 731):
        for k in (3, 8): g.vlak(unary_union([Polygon([(c-66-k, 323), *ell(c, 323, 66+k, 36+k, 180, 0, 30), (c+66+k, 323)]).buffer(0).difference(Polygon([(c-64-k, 324), *ell(c, 323, 64+k, 34+k, 180, 0, 30), (c+64+k, 324)]).buffer(0))]).intersection(box(max(a, c-74), 283, min(e, c+74), 323)), 1.6, 0, HOUT, klein=.3)
        R = unary_union([box(c-74, 283, c+74, 287), box(c-74, 283, c-70, 317), box(c+70, 283, c+74, 317), box(c-37, 283, c-33, 297), box(c+33, 283, c+37, 297), box(c-37, 293, c+37, 297)]).intersection(box(a, 282, e, 323)).difference(unary_union([b1, b2])); g.vlak(R, 1.2, 0, HOUT, klein=.3)
    for x in (P1, P2): lobroos(g, x, 301.6, 19, 4)
    def draak(s, c=526):
        steel(g, vloei_([(c+s*3, 316), (c+s*9, 303), (c+s*18, 302), (c+s*24, 312), (c+s*34, 317), (c+s*46, 311), (c+s*52, 300), (c+s*42, 299)]), 4.4, 1.4, -7, 1.2, HOUT); bol(g, c+s*4, 312, 5.4, 4.4, None, s*30, 5, -6.4, .4, HOUT); bloemblad(g, c+s*3, 315, 7, 3.4, -s*60, 2.4, -6, 1, HOUT); [bloemblad(g, c+s*(26+i*4), 313, 17-i*2, 5.4, s*(2+16*i), 2.6, -6.4+i*.2, 1, HOUT) for i in range(4)]
        [bloemblad(g, c+s*(12+i*9), 318, 7, 4, s*(70+i*10), 2, -6.6, .8, HOUT) for i in range(5)]; krul(g, c+s*13, 296, 4.6, s, 90, 1.3, .3, None, -7, HOUT); bloemblad(g, c+s*20, 299, 11, 4.4, s*62, 2, -6.8, .8, HOUT)
    draak(1); draak(-1); rankblad(g, 680, 721, 297, 321, 1, -7)
    # balkkoppen met gezichten, het schuine beschot met schilderwerk in relief
    for x, k in ((P1, 2), (P2, 1)): balkeind(g, x, 40, 0, 136, 323, 330, 372, 41, k)
    A, B = (-22, 326), (V, 397); ligt_(g, a, e, -44, -12, 322.6, 328); balk(g, a, e, [A, B, (B[0]-8, B[1]), (A[0]-8, A[1]-1)], HOUT); L = math.hypot(A[0]-B[0], A[1]-B[1])
    def loof(q, f):
        for x0, x1 in ((446, 606), (650, 722)):
            y0, y1 = f((x0, *A))[1]+14, f((x0, *B))[1]-4; X0, X1 = f((x0+3, *A))[0], f((x1-3, *A))[0]; rankblad(q, min(X0, X1)+4, max(X0, X1)-8, min(y0, y1), max(y0, y1), 3 if x1 < 700 else 1, .2); [q.vlak((min(X0, X1), y-.7, max(X0, X1), y+.7), .8, 1, HOUT) for y in (min(y0, y1)-2, max(y0, y1)+2)]
    opvlak(g, [(a, *B), (e, *B), (e, *A), (a, *A)], loof, (0, 1, 1))
    g.vlak((a, 397, e, 435), V+1, -V-1+42, HOUT); ligt_(g, a, e, V-10, V+3.4, 396, 400); ligt_(g, a, e, V-10, V+2.6, 409, 411.4); console_1(g, P1, V); console_1(g, P2, V, 0)
    # benedenmuur: stijlen onder de consoles, dubbel venster met zeskante ruiten, metselwerk
    for x in (P1, P2): g.vlak((x-20, 434, x+20, 602), V, 131, HOUT)
    O = box(446, 435, 606, 602); g.vlak((444, 434, 608, 602), V-6, 128, HOUT, [box(456, 445, 518, 545), box(534, 445, 596, 545), box(456, 566, 518, 604), box(534, 566, 596, 604)])
    for v in (box(456, 445, 518, 545), box(534, 445, 596, 545), box(456, 566, 518, 602), box(534, 566, 596, 602)): rand_(g, v, 'k1.6+1.4 r1.4 k1-1', V-6, 1, HOUT); ruiten_1(g, v, V-10)
    hals(g, 526, V-5, [(5, 602), (5, 560), (6, 556), (4, 552), (5.6, 548), (4.4, 540), (3.6, 500), (4.4, 452), (6, 446), (4, 442), (6, 437)], HOUT); g.vlak((446, 545, 606, 565), V-4, 126, HOUT)
    for i in range(20): bol(g, 450+i*8, 555, 3 if i % 4 else 3.6, 2.6, hoog=2.6, uit=V-4, mat=HOUT)
    g.vlak((446, 548, 606, 550), V-2.6, 0-V, HOUT); g.vlak((446, 560, 606, 562), V-2.6, 0-V, HOUT)
    for x0, x1 in ((a, P1-20), (P2+20, e)):
        g.vlak((x0, 516, x1, 546), V-.6, 130, HOUT); visgraat(g, None, V-4, 12, 30, 45 if x0 < 500 else 0, (), 128, BAK, 1.8, box(x0, 435, x1, 516)); visgraat(g, None, V-4, 12, 30, 0 if x0 < 500 else 90, (), 128, BAK, 1.8, box(x0, 546, x1, 602))


def ruiten_1(g, v, u):
    """Zeskante ruiten van 22 bij 25 in lood, elk met een klein bolletje van het geblazen glas."""
    x0, y0, x1, y1 = v.bounds; g.vlak(v, u, 6-u, GLAS); b, h = (x1-x0)/2.8, 25.4; s = h*.27; H_ = h-s; L = honing(v, b, h); w = unary_union([l.buffer(.8, cap_style=2, join_style=2, quad_segs=1) for l in L]).intersection(v); X = [x0-1, *[x0+b*(i/2+.25) for i in range(int((x1-x0)/b*2)+1)], x1+1]
    for a, e in zip(X, X[1:]): [g.vlak(Polygon(d.exterior), u+1.4, 1-u, STAAL, klein=.3) for d in delen(w.intersection(box(a, 0, e, 9e3)))]


# --- Fig. 2: een overstek met een pilastertje --------------------------------------------------
NEUS_2 = [(p, -y) for p, y in list(unary_union([Polygon([(1, -300), (0, -300), (0, -328), *[(p, -y) for p, y in hol_(-42, -1, 330, 372)[::-1]][::-1], (-50, -372), (-50, -300)]).buffer(0), Polygon([(-2, -330), (-6, -352), (-20, -361), (-40, -366), (-20, -330)]), *[Point(p, -y).buffer(q, quad_segs=5) for p, y, q in ((-7.4, 337, 7.4), (-9.6, 353, 9.6), (-24, 362, 9), (-37, 364, 7))]]).buffer(-.8, quad_segs=2).buffer(.8, quad_segs=2).intersection(box(-50, -372, 0, -308)).exterior.coords)]


def console_2(g, x, b=36., mat=HOUT):
    dwarsklos(g, x, b, [(-1, 370), (45, 370), (45, 379), (38, 390), (38, 391.6), (46, 392), (46, 394.6), (41, 398), (38, 400), (38, 468), (40, 470), (40, 473), (36, 482), (30, 484), (30, 487), (26, 492), (30, 496), (24, 501), (17, 504), (23, 510), (24, 521), (28, 527), (28, 535), (22, 539), (15, 538), (13, 545), (17, 550), (2, 578), (-1, 579)], mat)
    g.vlak((x-15, 402, x+15, 466), 38.6, -36, mat, [box(x-11, 420, x-1.6, 463), box(x+1.6, 420, x+11, 463)]); [g.vlak(boogband(x+s*6.3, 420, 5.4, 6, 1.6), 39.4, -36, mat, klein=.3) for s in (1, -1)]; rozet_(g, x, 409, 5.6, 6, 38.6, 1.6, cel=.4)
    for s in (1, -1): zij_(g, x+s*(b/2-.1), s, lambda h: ([h.vlak(v, 1.6, 0, mat) for v in ((-38, 401, -35.4, 467), (-24.6, 401, -22, 467), (-35.4, 401, -24.6, 404), (-35.4, 463, -24.6, 467))], h.vlak(boogband(-30, 424, 3.6, 5, 1.6), 1.4, 0, mat, klein=.3), h.knop(-30, 411, 4.6, 'k1+1.4 r1.2 k1-1', 0, mat), [h.vlak((p-.7, 424, p+.7, 463), 1.2, 0, mat) for p in (-33, -27)]))
    for y, u in ((393.4, 46.4), (470.6, 41), (485.4, 31), (494.4, 31)): dwarsklos(g, x, b+3, [(0, y-1.6), (u, y-1.6), (u, y+1.6), (0, y+1.6)], mat)


def fig_2(g):
    D = 46; steenmuur(g, 804, 840, (190, 200, 218, 236.4, 256), D); g.vlak((800, 186, 804, 256), -1, D, WIT); g.vlak((840, 190, 844.6, 256), -1, D, WIT); kopshout(g, box(800, 256, 844.6, 315).difference(box(800, 270, 816.6, 300).buffer(-6).buffer(6).union(box(800, 270, 806, 300))), D); g.vlak(box(800, 270, 816, 300), -6, D-1, HOUT); g.vlak((800, 270, 805.4, 300), -.6, D, HOUT)
    g.vlak((844.6, 299.6, 1008, 308), 0, D, HOUT); [g.vlak((862+i*20, 300, 862.6+i*20, 307.6), .25, 0, ZWART) for i in range(8)]; schuinplank(g, (826, 314), (893, 384), 8.6, D); kopshout(g, (893, 354, 937, 409), D); steenmuur(g, 896.4, 930, [409+17.9*i for i in range(12)], D); g.vlak((893, 409, 896.4, 618), -1, D, WIT); g.vlak((930, 409, 934, 610), -1, D, WIT)
    zij_(g, 800, -1, lambda h: verschoven(h, 27, lambda q: (dwarsklos(q, 0, 38, [(-218, 308), (-49.6, 308), (-49.6, 372), (-218, 372)], HOUT), neus_(q, 0, 38, 0, NEUS_2, 0, ([(p-3*(i > 0), y) for i, (p, y) in enumerate(hol_(-42, -2, 320, 366))], [(p-7, y) for p, y in hol_(-38, 6, 324, 367)], vloei_([(-4, 334), (-12, 337), (-17, 343), (-17, 350), (-22, 352), (-30, 351), (-36, 356), (-39, 362)], 4)), HOUT, 1)))); zij_(g, 893, -1, lambda h: verschoven(h, 27, lambda q: (console_2(q, 0), q.vlak((-19, 409, 19, 618), .2, 36, HOUT))))


# --- Fig. 3 en 4: een dorpel met een trapvormige band ------------------------------------------
LIJN_3 = ([(-9, 716), (-18, 720), (-28, 728), (-34, 738), (-37, 745)], [(-9, 716), (-13, 722), (-13, 729), (-17, 726), (-25, 725)], [(-27, 727), (-26, 734), (-22, 739), (-28, 738), (-34, 741)])


def fig_3(g):
    D = 46; breukmuur(g, [(335, 606), (335, 643), (304, 643), (312, 630), (315, 620), (320, 610)], 604.6, 19, D); g.vlak((335, 604, 339, 643), -1, D, WIT)
    kopshout(g, Polygon([(304, 643.6), (341, 643.6), (341, 652), (329, 655), (326, 662), (326, 699.6), (283, 699.6), (291, 676), (297, 660)]), D, 0, 0); [g.vlak(v, -2-i*.7, D, HOUT) for i, v in enumerate(((326.4, 663, 330.6, 700), (331, 656, 334.6, 700), (335, 654, 339, 700)))]; schuinplank(g, (320, 701), (279, 742), 7.6, D)
    zij_(g, 339, 1, lambda h: verschoven(h, 27, lambda q: neus_(q, 0, 40, 0, NEUS_3, 62, LIJN_3)))


def fig_4(g):
    a, e = 378, 728; g.vlak((a, 633, e, 645), 0, 46, HOUT); ligt_(g, a, e, -40, 1.6, 643, 645.6); g.vlak((a, 645.6, e, 700), -9, 46, HOUT); P = (458, 649.4)
    trap_ = lambda c, s: [Polygon([(c+s*x, y) for x, y in L]) for L in ([(26, 650), (67, 650), (67, 659), (47, 659), (47, 670.6), (34, 670.6), (34, 683), (26, 683)], [(20, 700), (20, 698), (27, 698), (27, 697), (52, 697), (52, 687.6), (69, 687.6), (69, 676), (83.4, 676), (83.4, 663.4), (96, 663.4), (96, 700)])]
    bandje = lambda c, s: LineString([(c+s*x, y) for x, y in ((20, 691.6), (44.6, 691.6), (44.6, 679), (58, 679), (58, 667), (75.4, 667), (75.4, 654), (96, 654))]).buffer(3.2, cap_style=2, join_style=2)
    knip = box(a, 645.6, e, 700); T = [trap_(c, s) for c in P for s in (1, -1)]; heel = lambda L: delen(unary_union([v.buffer(.02) for v in L]).buffer(-.02).intersection(knip))
    for p in heel([v[1] for v in T]): g.vlak(p, 0, 44, HOUT)
    for p in heel([v[0] for v in T]): g.vlak(p, 0, 44, HOUT); q = p.buffer(-3.4, join_style=2); q.is_empty or [g.vlak(w.buffer(3.4, join_style=2).difference(w), 1.4, 0, HOUT, klein=.4) for w in delen(q)]
    for p in heel([bandje(c, s) for c in P for s in (1, -1)]): g.vlak(p, -4.6, 44, HOUT)
    for c in P: g.vlak((c-21, 645.6, c+21, 700), -3, 44, HOUT); lobroos(g, c, 672, 19, 4); g.vlak((c-11, 696, c+11, 701), .6, 40, HOUT); neus_(g, c, 41, 0, NEUS_3, 62, LIJN_3)
    ligt_(g, a, e, -46, -14, 699.6, 704); balk(g, a, e, [(-19, 701), (-60, 742), (-65, 737), (-24, 696)], HOUT)


# --- Fig. 5: een kleiner overstek met een kop ---------------------------------------------------
def fig_5(g):
    D = 44; breukmuur(g, [(203, 796), (212, 786), (224, 782), (236, 783), (246, 780), (246, 819), (203, 819)], 782, 18.6, D); g.vlak((246, 764, 250, 820), -1, D, WIT); g.vlak((201, 776, 203, 820), -1, D, WIT); kopshout(g, box(201, 820, 250, 876).difference(Polygon([(251, 830), (244, 832), (239, 840), (238, 850), (240, 860), (246, 864), (251, 867)])), D); g.vlak((239, 831, 249.4, 866), -9, D, HOUT)
    g.vlak((121, 864, 201, 872), 0, D, HOUT); [g.vlak((137+i*16, 864.4, 137.6+i*16, 871.6), .25, 0, ZWART) for i in range(4)]; schuinplank(g, (231, 876), (158, 949), 8.6, D); kopshout(g, (133, 910, 157, 968), D); breukmuur(g, [(133, 968), (157, 968), (157, 974), (148, 984), (133, 980)], 968, 14, D)
    zij_(g, 250, 1, lambda h: verschoven(h, 26, lambda q: balkeind(q, 0, 38, 0, 130, 872.6, 885, 929, 45, 2))); zij_(g, 157, 1, lambda h: verschoven(h, 26, lambda q: (q.vlak((-19, 929, 19, 988), .2, 28, HOUT), dwarsklos(q, 0, 34, [(-1, 929), (45, 929), (45, 939), (38, 942), (36, 946), (26, 950), (16, 962), (10, 976), (-1, 986)], HOUT), dwarsklos(q, 0, 37, [(0, 939), (43, 939), (43, 942), (0, 942)], HOUT))))


# --- Fig. 6 en 7: een dorpel met een hol veld en drielobben --------------------------------------
BOOG_7 = ([(p, y) for p, y in hol_(-32, -1, 834, 874)], [(p, y) for p, y in hol_(-35, -1, 830, 874)], [(p, y) for p, y in hol_(-30, -8, 848, 874)], [(-8, 849), (-13, 854), (-16, 862), (-16, 870), (-14, 875)])


def fig_6(g):
    a, e = 378, 730; P = (457, 650); V = [(378, 429.6), (485, 622), (678, 730)]; gat = [box(p, 776, q, 814) for p, q in V]; g.vlak(box(a, 769, e, 821).difference(unary_union([*gat, *[box(c-20, 775, c+20, 815) for c in P]])), 0, 46, HOUT); ligt_(g, a, e, -40, 1.6, 767.4, 770.4)
    for c in P: lobroos(g, c, 795, 19, 3); g.vlak((c-11, 816.6, c+11, 822), .8, 40, HOUT); neus_(g, c, 41, 0, NEUS_7, 58, BOOG_7)
    # de holle velden: een kwartrond uitgediept vak met ronde einden
    for (p, q), v in zip(V, gat):
        for y0, y1 in ((776, 784), (814, 806)): balk(g, p, q, [(0, y0), *[(-9*math.sin(t), y1-(y1-y0)*math.cos(t)) for t in (math.pi/2*i/5 for i in range(1, 6))], (-14, y1), (-14, y0)], HOUT)
        g.vlak(v, -9, 46, HOUT); rand_(g, v, 'k1.6+1.2 k1.4-1.2', 0, 0, HOUT) if p > 380 and q < 729 else None
        for x, s in ((p, 1), (q, -1)):
            if a < x < e: g.vlak(v.intersection(box(min(x, x+s*13), 0, max(x, x+s*13), 999)).difference(Point(x+s*24, 795).buffer(20.6, quad_segs=12)), -2.6, 40, HOUT)
    c = 550; krul(g, c, 795, 14, 1, 90, 1.7, .3, None, -9, HOUT); steel(g, vloei_([(c+12, 803), (c+24, 806), (c+31, 797), (c+25, 787), (c+34, 781)]), 3, 1.6, -9, 1.2, HOUT); steel(g, vloei_([(c-12, 787), (c-22, 784), (c-29, 794), (c-22, 803), (c-30, 810)]), 3, 1.6, -9, 1.2, HOUT)
    for x, y, l_, w in ((10, 806, 26, 100), (20, 808, 24, 78), (26, 790, 16, 40), (22, 786, 14, -20), (33, 800, 16, 120), (-10, 784, 26, -80), (-20, 782, 24, -102), (-26, 800, 16, -140), (-22, 804, 14, 160), (-33, 790, 16, -60)): bloemblad(g, c+x, y, l_, 7.4, w, 3, -9, .8, HOUT)
    ligt_(g, a, e, -46, -11, 820.6, 824); balk(g, a, e, [(-15, 821), (-58, 868), (-63, 863), (-20, 816)], HOUT)


def fig_7(g):
    D = 46; breukmuur(g, [(810, 738), (818, 733), (826, 735), (836, 730), (841, 742), (852, 736), (852, 768), (810, 768)], 730, 19, D); g.vlak((806, 722, 810, 768), -1, D, WIT); kopshout(g, box(806, 768, 852, 821).difference(box(805, 776, 812, 814)), D); g.vlak((806.6, 777, 812, 813), -7, D, HOUT); g.vlak([(806.4, 777), (809.4, 784), (809.4, 806), (806.4, 813)], -4, 10, HOUT)
    g.vlak((852, 811, 957, 818), 0, D, HOUT); [g.vlak((868+i*18, 811.4, 868.6+i*18, 817.6), .25, 0, ZWART) for i in range(5)]; schuinplank(g, (822, 821), (865, 869), 7.6, D); kopshout(g, (865, 863, 909, 914), D); g.vlak((865, 914, 909, 938), -1, D, HOUT)
    zij_(g, 806, -1, lambda h: verschoven(h, 27, lambda q: neus_(q, 0, 40, 0, NEUS_7, 150, BOOG_7)))


# --- Fig. 8 en 10: vrijstaande stijlen met karbelen ---------------------------------------------
def fig_8(g):
    c = 178; B = 36; g.vlak((107, 1013, 345, 1058), 8, B-6, HOUT); g.vlak((107, 1060, 283, 1104), 6, B-8, HOUT); g.vlak((105.4, 1013.6, 107, 1057.4), 7.4, B-7, KOPS); g.vlak((105.4, 1060.6, 107, 1103.4), 5.4, B-9, KOPS)
    # het sleutelstuk eindigt in een schijf met een draaiende roos
    g.vlak(unary_union([box(270, 1060, 305, 1070), Point(294, 1086.6).buffer(18, quad_segs=16), box(270, 1066, 294, 1104)]).difference(box(286, 1103, 300, 1110)), 6.4, B-8, HOUT); g.vlak(Point(294, 1086.6).buffer(18.4, quad_segs=16).difference(Point(294, 1086.6).buffer(14.6, quad_segs=16)), 8.6, 0, HOUT); r = 13.6
    straalveld(g, 294, 1086.6, r, lambda q, a: np.maximum(bladen(q, a+q*.09, 8, 2.6, r-.4, 3, .8, 0, .2), kom(q, [(0, 3.2), (2.6, 2.6), (3, .4)])), 6.4, .5, HOUT)
    # stijl: vierkant bovenstuk, kraag, achtkante schacht en een vierkante voet; het midden is afgebroken
    f = lambda P: [(x, u) for x, u in P]; vier = lambda b, u: [(c-b, u), (c+b, u), (c+b, u-2*b), (c-b, u-2*b)]; acht = lambda b, k: [(c-b+k, 18), (c+b-k, 18), (c+b, 18-k), (c+b, 18-2*b+k), (c+b-k, 18-2*b), (c-b+k, 18-2*b), (c-b, 18-2*b+k), (c-b, 18-k)]
    staand_ = lambda P, y0, y1: g.zet(HOUT, 2, round(g.H-y1, 1), round(g.H-y0, 1), rond(Polygon([(x, -u) for x, u in P])))
    staand_(vier(22, 18), 1056, 1210); g.vlak([(c-22, 1056), (c-19, 1053), (c+19, 1053), (c+22, 1056)], 17, 24, HOUT)
    for y0, y1, b in ((1210, 1213, 23), (1213, 1218, 24), (1218, 1220, 22.4), (1220, 1223.6, 21.4), (1421, 1424, 21), (1424, 1429, 22.6), (1429, 1433, 21.6), (1433, 1437, 24)): staand_(vier(b, b-4), y0, y1)
    for y0, y1 in ((1223, 1300), (1325, 1422)): staand_([(x, u) for x, u in acht(20, 7)], y0, y1)
    for y, s in ((1300, 1), (1325, -1)): g.vlak(Polygon([(c-13+i*26/6, y+s*(5 if i % 2 else 1.4)) for i in range(7)]+[(c+13, y-s*2), (c-13, y-s*2)]).buffer(0), 17.6, 18, HOUT)
    staand_(vier(24, 20), 1437, 1513); g.vlak((107, 1513, 282, 1517), 40, 46, N)
    # de ronde schoren
    for s, w in ((1, 102), (-1, 71)):
        X = lambda x: c+s*x; L = [(22, 1196), (30, 1172), (44, 1146), (62, 1124), (84, 1108), (102, 1104)] if s > 0 else [(22, 1196), (34, 1166), (48, 1143), (60, 1122), (71, 1107)]; bi = [(max(22, x-9), y-26 if x < 40 else y-17) for x, y in L[:-1]]; P = Polygon([*[(X(x), y) for x, y in vloei_(L, 6)], (X(w-28), 1104), *[(X(x), y) for x, y in vloei_([(w-30, 1104), (34, 1138), (22, 1162)], 6)]]).buffer(0).intersection(box(107, 1103, 300, 1200)); [g.vlak(p, 3, 18, HOUT) for p in delen(P)]


def fig_10(g):
    c = 923; g.vlak((722, 1013, 1043, 1050), 9, 28, HOUT); g.vlak((720.4, 1013.6, 722, 1049.4), 8.4, 27, KOPS); g.vlak((1043, 1013.6, 1044.6, 1049.4), 8.4, 27, KOPS)
    for x0, x1 in ((787, 815), (908, 936.6), (1032, 1043)): g.vlak((x0, 985, x1, 1019), 16, 60, HOUT); kopshout(g, (x0+.4, 985.4, x1-.4, 1018.6), -15, 16.6, x1-x0 > 20)
    g.vlak((724, 981, 1040, 985), 14, 58, HOUT); g.vlak([(786, 1052), (1043, 1052), (1043, 1080), (800, 1080), (799, 1075), (795, 1080), (787, 1077), (784, 1072), (780, 1071), (779, 1064), (784, 1060), (777, 1058), (777, 1052)], 7, 26, HOUT)
    staand_ = lambda P, y0, y1, m=HOUT: g.zet(m, 2, round(g.H-y1, 1), round(g.H-y0, 1), rond(Polygon([(x, -u) for x, u in P]))); vier = lambda b, u=0: [(c+u-b, b-8), (c+u+b, b-8), (c+u+b, -b-8), (c+u-b, -b-8)]
    g.vlak((896, 1018, 950, 1172), 20, 34, HOUT); g.vlak([(896, 1018), (900, 1015.6), (946, 1015.6), (950, 1018)], 18, 32, HOUT)
    L = [(108, 1070), (107, 1080), (95, 1088), (83, 1094), (77, 1103), (74, 1112), (66, 1117), (61, 1125), (52, 1129), (41, 1138), (37, 1148), (36, 1155), (27, 1163)]
    for s in (1, -1): P = Polygon([(c+s*27, 1102), (c+s*56, 1079), (c+s*108, 1070), *[(c+s*x, y) for x, y in vloei_(L, 4)]]).buffer(0); g.vlak(P, 3, 22, HOUT); g.lijst([(c+s*x, y) for x, y in vloei_(L[1:], 4)][::s], 'r1.4 k1', 3, 0, HOUT)
    for x, y, u in ((922, 1031, 20), (904, 1134, 20), (943, 1134, 20), (843, 1068, 7), (1003, 1070, 7)): g.knop(x, y, 3.6, 'r3.6+1.4', u, KOPS)
    # kraag, schacht van vierkant naar achtkant en terug, geleding en voet op een steen
    for y0, y1, b in ((1172, 1176, 26.4), (1176, 1182, 27.6), (1182, 1186.6, 25)): staand_(vier(b), y0, y1)
    achtkant(g, c, -8, [(1186, 19.6, 19.6), (1200, 19.6, 19.6), (1212, 19.6, 8.2), (1244, 19.6, 8.2), (1257, 19.6, 19.6), (1273, 19.6, 19.6)], HOUT); g.vlak((c-20.2, 1227.4, c+20.2, 1230.4), 9, 24, HOUT)
    for y0, y1, b in ((1272, 1276, 21), (1276, 1280, 23.6), (1280, 1283.6, 26)): staand_(vier(b), y0, y1)
    staand_(vier(27), 1283, 1347); staand_([(881, 38), (969, 38), (969, -52), (881, -52)], 1347, 1365, N); g.vlak((780, 1365, 1043, 1369), 46, 60, N)


# --- Fig. 9 en 11: een rijke hoek met touwrollen, van voren en in doorsnede ------------------------
def touw(g, x0, x1, u, y, r, n=9, mat=HOUT):
    """Een gedraaide rol langs de muur, met n slagen."""
    balk(g, x0, x1, [(u+r*.8*math.cos(t), y+r*.8*math.sin(t)) for t in (math.pi/6*i for i in range(12))], mat); w = (x1-x0)/(n+.8); q = r*.74
    for i in range(n):
        for k in range(6): t0, t1 = (math.radians(120-230*v/6) for v in (k, k+1)); X = lambda v: x0+w*(i+.5+.8*v/6); stok(g, (X(k), u+q*math.cos(t0), y-q*math.sin(t0)), (X(k+1), u+q*math.cos(t1), y-q*math.sin(t1)), w*.44, w*.44, mat)


KOP_11 = Polygon([(0, 0), (12, 0), (16, 5), (18, 14), (18, 40), (14, 50), (6, 56), (-6, 56), (-14, 53), (-44, 52), (-44, 0)])


def kop_11(g, x, b, u, y, k=1.):
    """De balkkop met een roos op de zijkanten en touwrollen aan de voorkant; k is de schaal."""
    P = [(u+p*k, y+q*k) for p, q in list(KOP_11.exterior.coords)[:-1]]; dwarsklos(g, x, b, P, HOUT); dwarsklos(g, x, b+3, [(u-2, y+1*k), (u+16*k, y+1*k), (u+21*k, y+7*k), (u+18*k, y+13*k), (u-2, y+9*k)], HOUT)
    for p, q, r in ((17, 21, 6.4), (17.4, 34, 6.8), (10, 48, 7.4), (-5, 53, 6.4)): touw(g, x-b/2+1, x+b/2-1, u+p*k, y+q*k, r*k, max(3, round(b/5.4/k)))
    for s in (1, -1): zij_(g, x+s*b/2, s, lambda h: (h.knop(-u+12*k, y+33*k, 16*k, 'k2+2 r2 k2-2', 0, HOUT), rozet_(h, -u+12*k, y+33*k, 11.6*k, 6, .4, 3, cel=.6)))


def console_11(g, x, b, u, y, k=1., voet_=60.):
    """De console: drie rollen boven elkaar en een schuin gesneden blad."""
    q = lambda P: [(u+p*k, y+v*k) for p, v in P]; dwarsklos(g, x, b, q([(-1, 0), (54, 0), (57, 7), (50, 18), (46, 31), (36, 44), (31, 57), (29, 68), (12, 109), (3, 128), (-1, 130)]), HOUT)
    for p, v, r in ((55, 7, 9.6), (45, 31, 10), (31, 57, 9)): dwarsklos(g, x, b+3, q([(p+r*math.cos(t), v+r*math.sin(t)) for t in (math.pi/8*i for i in range(16))]), HOUT); touw(g, x-b/2+1, x+b/2-1, u+(p-2)*k, y+(v+12.6)*k, 6.4*k, 7); [zij_(g, x+s*(b/2+1.5), s, lambda h: h.knop(-u-p*k, y+v*k, r*.72*k, 'k1.4+1 k1.4-1', 0, HOUT)) for s in (1, -1)]
    P = q([(29, 66), (39, 72), (19, 118), (11, 108)]); dwarsklos(g, x, b-6, P, HOUT); A, B = q([(39, 72), (19, 118)]); opvlak(g, [(x-b/2+4, *B), (x+b/2-4, *B), (x+b/2-4, *A), (x-b/2+4, *A)], lambda w, f: [(bloemblad(w, (f((x, *A))[0]), f((x, *A))[1]+(i+1)*9*k, 11*k, 7*k, s*62, 2.4, .2, .7, HOUT)) for i in range(4) for s in (1, -1)], (0, 1, 0)); dwarsklos(g, x, b-2, q([(-1, 112), (14, 112), (16, 118), (16, 122), (12, 126), (12, voet_+104), (-1, voet_+104)]), HOUT)


def stopschild(g, x, y0, y1, u, mat=HOUT):
    """Het einde van een holle lijst: een bol schild met een knop, dat naar de volle balk toe afrondt; y0 en y1 zijn de hoogten van de lijst."""
    s = 1; h = y1-y0; rand = Polygon([(x-s*h*.55, y0), *[(x+s*h*.62*math.sin(t), y1-h*math.cos(t)) for t in (math.pi/2*i/10 for i in range(11))], (x-s*h*.55, y1)]); bol(g, x-s*h*.02, y0+h*.62, h*.52, h*.46, h*.36, s*-18, h*.36, u-h*.34, 0, mat); g.knop(x-s*h*.02, y0+h*.6, h*.11, 'r1.6+2.4', u-h*.02, mat); steel(g, [(x+s*h*.62*math.sin(t), y1-h*math.cos(t)) for t in (math.pi/2*i/10 for i in range(11))], h*.05, h*.05, u-.6, 1.2, mat)
    return rand


def fig_9(g):
    a, e, c = 460, 648, 597; k = 1.14
    # bovenverdieping: stijl en vulling, daaronder de dorpel met tanden, een verdiept vak met een roos en holle lijsten
    g.vlak((578, 930, 617, 986), 0, 50, HOUT); g.vlak((578, 928.4, 617, 930), -.6, 49, KOPS); [stenen_in(g, box(p, 934, q, 986), 13, 34, -4, 46, BAK, 1.8) for p, q in ((a, 577.6), (617.4, e))]
    ligt_(g, a, e, -50, 5, 985, 989); balk(g, a, e, [(-4, 989), (2, 989), (4, 991), (4, 994), (2, 996), (-4, 996)], HOUT); tandrij(g, [a+6+i*11.8 for i in range(16)], 7, 997, 1007, 0, 5, HOUT, 0); L = schuitlijst(0, 1010, 42, 50); balk(g, a, 519, L, HOUT); g.vlak((a, 1006, e, 1052), -26, 24, HOUT)
    r1 = stopschild(g, 536, 1010, 1052, 0); g.vlak(Polygon([(a, 996), (e, 996), (e, 1052), (a, 1052)]).difference(unary_union([r1, box(a, 1010, 520, 1053)])), 0, 50, HOUT); g.vlak(box(578, 1010, 616, 1048).difference(box(582, 1014, 612, 1044)), 2.4, 0, HOUT); g.vlak((582, 1014, 612, 1044), .3, 0, HOUT); g.knop(c, 1029, 13.4, 'k1.6+2.4 r1.6 k1.4-2.4', 0, HOUT); rozet_(g, c, 1029, 9, 8, .4, 2.4, cel=.5)
    # balkkop, onderdorpel en console
    V = -50; kop_11(g, c, 52, 0, 1053, k); M = schuitlijst(V, 1082, 35, 48); balk(g, a, 506, M, HOUT); g.vlak((a, 1078, e, 1117), V-24, 98, HOUT); r1 = stopschild(g, 520, 1082, 1117, V); g.vlak(Polygon([(a, 1053), (e, 1053), (e, 1117), (a, 1117)]).difference(unary_union([r1, box(a, 1082, 508, 1118)])), V, 98, HOUT)
    W = V-50*.98; console_11(g, c, 46, W, 1118, k, 40); g.vlak((c-24, 1117, c+24, 1286), W, 140, HOUT); [stenen_in(g, box(p, 1150, q, 1284), 13, 34, W-4, 138, BAK, 1.8) for p, q in ((a, c-24.4), (c+24.4, e))]; g.vlak((a, 1117, e, 1150), W+.4, 139, HOUT)


def fig_11(g):
    D = 46; breukmuur(g, [(285, 1138), (304, 1138), (312, 1142), (310, 1158), (335, 1162), (335, 1165), (285, 1165)], 1138, 13.6, D); g.vlak((331, 1134, 335, 1165), -2, D, WIT)
    hol = lambda x, y: unary_union([Point(x+16, y-13.4).buffer(9, quad_segs=8), Point(x+.4, y-.4).buffer(1)]).convex_hull
    kopshout(g, box(285, 1165, 335, 1221).difference(hol(285, 1221)), D); kopshout(g, box(328, 1221, 372, 1272).difference(hol(328, 1272)), D); kopshout(g, (372, 1259, 410, 1298), D)
    for x, y in ((285, 1221), (328, 1272)): g.vlak(hol(x, y).buffer(1), -12, D-1, HOUT); [bloemblad(g, x+1, y-1, 23, 6.4, 50+(i-1.5)*13, 5, -12, -.5, HOUT) for i in range(4)]
    g.vlak((335, 1207.6, 405, 1216), 0, D, HOUT); [g.vlak((350+i*14, 1208, 350.6+i*14, 1215.6), .25, 0, ZWART) for i in range(4)]; breukmuur(g, [(372, 1298), (410, 1298), (420, 1322), (425, 1360), (422, 1400), (430, 1440), (424, 1470), (372, 1470)], 1298, 14.4, D); g.vlak((372, 1220, 410, 1259), -8, D, HOUT)
    zij_(g, 285, -1, lambda h: verschoven(h, 27, lambda q: kop_11(q, 0, 38, 0, 1221, .96))); zij_(g, 372, -1, lambda h: verschoven(h, 27, lambda q: (console_11(q, 0, 36, 0, 1274, 1., 91), q.vlak((-19, 1272, 19, 1470), .2, 36, HOUT))))


# --- Fig. 12: een dakvoet en een lager overstek ---------------------------------------------------
def fig_12(g):
    D = 60; A, B = (466, 1407), (657, 1287); l = math.dist(A, B); d = ((B[0]-A[0])/l, (B[1]-A[1])/l); n = (d[1], -d[0]); n = (-n[0], -n[1]) if n[1] > 0 else n; P = lambda t, h: (A[0]+d[0]*t+n[0]*h, A[1]+d[1]*t+n[1]*h)
    # sporen, tengels en leien in lagen over elkaar
    g.vlak([P(14, -7), P(l, -7), P(l, -15), P(66, -15), P(44, -12), P(38, -13.6), P(14, -13)], -4, 16, HOUT); g.vlak([P(14, -7), P(l, -7), P(l, -15), P(66, -15), P(44, -12), P(38, -13.6), P(14, -13)], -40, 52, HOUT)
    for i in range(10): t = 6+i*21.6; g.vlak([P(t, -7), P(t+9, -7), P(t+9, -2.6), P(t, -2.6)], 0, D, KOPS); a, e = t-6, min(l, t+29); g.vlak([P(a, .4), P(e, -4.6), P(e, -1.6), P(a, 4.4)], .8, D, LEI)
    # balken, vloer en de bovenste muur
    kopshout(g, (515.6, 1382, 537, 1391), D, 0, 0); g.vlak((537, 1384.6, 618, 1388), 0, D, HOUT); g.vlak([(516, 1391), (533, 1391), (533, 1411), (516, 1411)], -3, D-4, HOUT); kopshout(g, box(533, 1391, 555, 1411).difference(unary_union([Point(540, 1405).buffer(3.6, quad_segs=5), Point(533, 1411).buffer(.6)]).convex_hull), D, 0, 0); g.knop(523, 1403.6, 6.4, 'k1.4+1.6 r1.4 k1.2-1.4', -3, HOUT); rozet_(g, 523, 1403.6, 4.4, 6, -2.8, 1.4, cel=.35)
    g.vlak((555, 1405, 618, 1411), -3, D-3, HOUT); schr = lambda x0, y0, x1, y1: (g.vlak(lat((x0, y0), (x1, y1), 2.6), -5, 12, HOUT)); schr(540, 1383, 650, 1318); schr(564, 1383, 630, 1322); schr(582, 1388, 655, 1319)
    stenen_in(g, box(548, 1404.6, 569, 1471), 7.4, 21, 0, D); stenen_in(g, box(548, 1484, 569, 1514), 7.4, 21, 0, D); [g.vlak((569.4, y0, 572.4, y1), -.8, D, WIT) for y0, y1 in ((1411, 1471), (1484, 1515))]; g.vlak([(533, 1411), *vloei_([(533, 1411), (532, 1419), (538, 1423), (541, 1429), (537, 1436), (539, 1441), (545, 1443), (545, 1449), (541, 1453), (544, 1459), (547.6, 1463)], 5), (547.6, 1411)], -4, D-8, HOUT)
    # de onderste balken met hun rozet
    kopshout(g, box(548, 1514.6, 573, 1540).difference(unary_union([Point(556, 1532).buffer(4.4, quad_segs=5), Point(548, 1540).buffer(.6)]).convex_hull), D, 0, 0); g.vlak((548, 1529, 560, 1540), -10, D, HOUT); g.vlak((548, 1540, 568, 1560.6), -3, D-4, HOUT); g.knop(556, 1553.6, 6.4, 'k1.4+1.6 r1.4 k1.2-1.4', -3, HOUT); rozet_(g, 556, 1553.6, 4.4, 6, -2.8, 1.4, cel=.35); steel(g, ell(548, 1561, 17, 19, 6, 80, 8), 1, 1, -3, 1.2, HOUT)
    kopshout(g, (568.4, 1540, 594, 1561), D, 0, 0); kopshout(g, (588, 1561.4, 616, 1582), D, 0, 0); g.vlak((594, 1556, 618, 1561), 0, D, HOUT)


# --- Fig. 13: een dorpel met rankwerk en twee gebaarde koppen ---------------------------------------
def fig_13(g):
    a, e = 634, 1046; P = ((705, 672, 740), (976, 943, 1009)); V = -30
    for c, x0, x1 in P: g.vlak((x0, 1390, x1, 1424), 0, 50, HOUT); g.vlak((x0+.4, 1388.4, x1-.4, 1390), -.6, 49, KOPS)
    for p, q in ((a, 671), (741, 942), (1010, e)): stenen_in(g, box(p, 1392, q, 1424), 14, 38, -4, 44, BAK, 1.8)
    # de bovendorpel: fries met ranken, voeten van de stijlen met krullen, en een afgeschuinde onderkant
    vak = [box(746, 1432, 937, 1462), box(a, 1432, 665, 1462), box(1014, 1432, e, 1462)]; bak = lambda x0, x1, y0, y1: Polygon([(x0, y1), (x0+17, y0), (x1-17, y0), (x1, y1)]); W = [(752, 928), (560, 664), (1022, 1140)]; voet_ = [box(c-29, 1431, c+29, 1474) for c, _, _ in P]; H1 = [bak(x0, x1, 1466, 1490).intersection(box(a, 0, e, 9e3)) for x0, x1 in W]
    g.vlak(box(a, 1424, e, 1500).difference(unary_union([*vak, *H1])), 0, 50, HOUT); ligt_(g, a, e, -44, 1.6, 1423, 1426)
    for v in vak: g.vlak(v, -6, 50, HOUT); x0, _, x1, _ = v.bounds; snij(g, (744, 1430, 938, 1464), -6, 3., dun=.9, klein=9, marge=2.5) if x1-x0 > 100 else rankblad(g, x0+3, x1-3, 1434, 1460, 1, -6); rand_(g, v, 'r1.4+1', 0, 0, HOUT) if x1-x0 > 100 else None
    for v in H1: x0, _, x1, _ = v.bounds; balk(g, x0, x1, [(0, 1466), (0, 1469), (-2, 1471), (-3, 1475), (-9, 1482), (-13, 1484), (-13, 1490), (-22, 1490), (-22, 1466)], HOUT)
    for x0, x1 in W:
        for x, s in ((x0+17, 1), (x1-17, -1)):
            if a+20 < x < e-20: krul(g, x, 1478, 5, s, 90, 1.3, .32, None, -5, HOUT); steel(g, [(x, 1467), (x-s*16, 1489)], 1.4, 1.4, 0, 1.2, HOUT)
    for (c, x0, x1), v in zip(P, voet_):
        g.vlak((x0-1, 1424, x1+1, 1491), 3, 0, HOUT); g.vlak(v.buffer(2.4, join_style=2).difference(v), 5.4, -3, HOUT, klein=.4); g.vlak([(c-16, 1484), (c-12, 1478), (c+12, 1478), (c+16, 1484), (c+16, 1492), (c-16, 1492)], 4.4, -3, HOUT)
        for s in (1, -1): [rol_blad(g, c+s*15, y, 9.6, s*t, 3) for y, t in ((1443, 1), (1463, -1))]; steel(g, vloei_([(c+s*2, 1434), (c+s*5, 1446), (c+s*3, 1453), (c+s*6, 1464), (c+s*2, 1472)]), 2.2, 1.6, 3, 1.3, HOUT)
        # de balkkop met een gebaard gezicht
        g.vlak((x0+3, 1492, x1-1, 1556), -4, 60, HOUT); balk(g, x0+1, x1+1, [(-6, 1491), (6, 1491), (6, 1495), (2, 1498), (-6, 1498)], HOUT); kop(g, c, 1518, 38, -2, 'blad', HOUT, .5, 0); [bloemblad(g, c+s*q, 1542-q*.5, 21, 11, s*(168-q*2), 5, -3, .7, HOUT) for s in (1, -1) for q in (4, 12, 20)]; [bloemblad(g, c+s*24, 1500+i*14, 18, 10, s*(120+i*14), 4, -4, .7, HOUT) for s in (1, -1) for i in range(3)]
        ligt_(g, x0+8, x1+4, V, 0, 1555, 1561); ligt_(g, x0+12, x1+1, V, -4, 1561, 1566)
    # de onderdorpel ligt dieper en heeft hetzelfde afgeschuinde veld
    H2 = [bak(x0, x1, 1527, 1557).intersection(box(a, 0, e, 9e3)) for x0, x1 in ((756, 929), (560, 673), (1005, 1120))]; g.vlak(box(a, 1500, e, 1557).difference(unary_union(H2)), V, 80, HOUT)
    for v in H2: x0, _, x1, _ = v.bounds; balk(g, x0, x1, [(V, 1527), (V, 1530), (V-3, 1533), (V-4, 1537), (V-10, 1546), (V-14, 1549), (V-14, 1557), (V-24, 1557), (V-24, 1527)], HOUT)
    for x, s in ((774, 1), (909, -1)): krul(g, x, 1545, 5.4, s, 90, 1.3, .32, None, V-6, HOUT); steel(g, [(x-s*2, 1528), (x-s*17, 1556)], 1.4, 1.4, V, 1.2, HOUT)
    g.vlak((a, 1557, e, 1567), V-14, 80, HOUT)


@blad(B_188, 'Overstekken en consoles', (-26, 10), 1629)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_1a, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9, fig_10, fig_11, fig_12, fig_13): f(g)
