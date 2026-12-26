"""Gugel, plaat IV.49: oud-Duitse vakwerkbouw. Een hoog gevelhuis met een poort, zijn doorsnede, en het snijwerk aan dorpels, stijlen en balkkoppen."""
from i_159_geveltoppen import *
from i_139_balkprofielen import inkt, contouren, strak, bewaard, schijfje, in_getallen, vlak_uit
from i_67_stuczolderingen import straalveld, kom, bladen
from i_85_schoorsteenen import visgraat

B_187 = '221L'


# --- Snijwerk en vullingen ------------------------------------------------------------------
def gevouwen(blad_, naam, vak, as_x, as_y=None, sl=1.5, op=1.7, klein=6., glad_=.7, tol=.1):
    """De donkere grond van plat snijwerk uit de foto, om zijn as gevouwen zodat beide helften gelijk zijn; `as_x` = (x boven, x onder), `as_y` vouwt ook boven op onder."""
    def doe():
        x0, y0, x1, y1 = vak; m = inkt(blad_, vak); r = lambda v: int(round(v*4)); c = nd.binary_opening(nd.binary_closing(np.pad(m, 24), schijfje(r(sl))), schijfje(r(op)))[24:-24, 24:-24].astype(np.float32)
        ty = np.arange(y0, y1+.01, .25); W = max(as_x[0]-x0, x1-as_x[0]); tx = np.arange(-W, W+.01, .25); Y, X = np.meshgrid(ty, tx, indexing='ij'); A = as_x[0]+(as_x[1]-as_x[0])*(Y-y0)/(y1-y0); v = nd.map_coordinates(c, [(Y-y0+6)*4, (X+A-x0+6)*4], order=1)
        v = np.maximum(v, v[:, ::-1])
        if as_y is not None:
            j = np.clip(np.round((2*as_y-ty-y0)*4).astype(int), 0, len(ty)-1); v = np.maximum(v, v[j])
        cx = (as_x[0]+as_x[1])/2; D = contouren(v > .5, (cx-W+6, y0+6), klein, 1.6); return in_getallen([[strak(list(q.coords)[:-1], 1, 34, .5, glad_, tol) for q in (d.exterior, *[h for h in d.interiors if Polygon(h).area > 3])] for d in D])
    return [vlak_uit(v) for v in bewaard(blad_, naam, ['gevouwen', list(vak), list(as_x), as_y, sl, op, klein, glad_, tol], doe)]


def bandwerk(g, vak, grond, u=0., diep=5., dik=16., mat=HOUT, los=()):
    """Plat bandwerk: het vlak ligt op u, de weggestoken grond `diep` lager."""
    v = g.vorm(vak); q = unary_union([d.intersection(v) for d in grond]).buffer(0); g.vlak(v.difference(q), u, diep-u+.6, mat, klein=.5); g.vlak(v, u-diep, dik-u, mat)


def rozet_(g, x, y, r, n, u, h=3., knip=None, hart=.24, cel=.6, mat=HOUT):
    """Een ronde roos met n uitgeholde bladen en een bol hart."""
    straalveld(g, x, y, r, lambda q, a: np.maximum(kom(q, [(0, h*1.2), (r*hart*.6, h), (r*hart, .3)]), bladen(q, a, n, r*hart, r*.98, h, .88, 0, .3)), u, cel, mat, .25, knip)


def pyramide_(g, v, u, h, mat=HOUT):
    """Een geslepen diamantkop op het vak v."""
    x0, y0, x1, y1 = v; w = min(x1-x0, y1-y0)/2; a, e = (x0+w, y0+w), (x1-w, y1-w)
    for P in ([(x0, y0), (x1, y0), (e[0], a[1]), a], [(x1, y0), (x1, y1), e, (e[0], a[1])], [(x1, y1), (x0, y1), (a[0], e[1]), e], [(x0, y1), (x0, y0), a, (a[0], e[1])]):
        U = [(p[0], u+(h if i > 1 else 0), p[1]) for i, p in enumerate(P)]; U = [p for i, p in enumerate(U) if math.dist(p, U[i-1]) > .05]; dakvlak(g, U, 1.2, mat, None, (0, 1, 0))


def schuitlijst(u, y, h=49., d=50.):
    """De doorsnede van een dorpel met een rondstaaf en een holte in de onderkant; de voorkant ligt op u."""
    return [(u-d, y), (u, y), (u, y+h*.43), (u-2, y+h*.45), (u-2, y+h*.55), *[(u-9.5+7.5*math.cos(a), y+h*.7-7.*math.sin(a)) for a in (math.radians(80-20*i) for i in range(9))], (u-11, y+h*.88), (u-15, y+h*.9), (u-15, y+h*.97), (u-19, y+h), (u-d, y+h)]


def tandrij(g, X, b, y0, y1, u, uit_, mat=HOUT, rond_=1):
    """Een rij klosjes met een ronde onderkant."""
    h = y1-y0; P = [(u-2, y0), (u+uit_, y0), (u+uit_, y0+h*.35), *([(u+uit_*math.cos(a), y0+h*.35+h*.65*math.sin(a)) for a in (math.pi/2*i/6 for i in range(1, 6))] if rond_ else [(u+uit_, y1)]), (u-2, y1)]
    for x in X: dwarsklos(g, x, b, P, mat)


def honing(v, b, h):
    """Een loodnet van staande zeskanten van b bij h."""
    x0, y0, x1, y1 = v.bounds; L = []; s = h*.27; H_ = h-s
    for j in range(-1, int((y1-y0)/H_)+2):
        for i in range(-1, int((x1-x0)/b)+2): x, y = x0+b*(i+(.5 if j % 2 else 0)), y0+j*H_; L.append(LineString([(x, y+s), (x+b/2, y), (x+b, y+s)])); L.append(LineString([(x, y+s), (x, y+H_)]))
    return L


def ruitwerk(v, b):
    x0, y0, x1, y1 = v.bounds; w = y1-y0; return [LineString([(x0-w+i*b, y0), (x0+i*b, y1)]) for i in range(int((x1-x0+w)/b)+2)]+[LineString([(x0+i*b, y0), (x0-w+i*b, y1)]) for i in range(int((x1-x0+w)/b)+2)]


def schijfjes(v, r):
    x0, y0, x1, y1 = v.bounds; n, m = max(1, round((x1-x0)/(2*r))), max(1, round((y1-y0)/(2*r))); a, b = (x1-x0)/n, (y1-y0)/m; return [Point(x0+a*(i+.5), y0+b*(j+.5)).buffer(min(a, b)/2-.1, quad_segs=3).exterior for i in range(n) for j in range(m)]


def loodnet_(g, q, u, soort, dik=.6):
    """Het lood van een raam, in staande stroken geknipt zodat er geen gesloten mazen overblijven."""
    dikte = lambda l: l.buffer(dik/2, cap_style=2, join_style=2, quad_segs=1).intersection(q)
    if soort == 's': [g.vlak(d, u, 2.4-u-1.6, STAAL, klein=.2) for l in schijfjes(q, 4.2) for d in delen(dikte(l))]; return
    b, L = {'r': (5.6, ruitwerk(q, 5.6)), 'z': (9.4, honing(q, 9.4, 13.4)), 'k': (7.4, honing(q, 7.4, 10.4))}[soort]; w = unary_union([dikte(l) for l in L]); x0, _, x1, _ = q.bounds; X = [x0-1, *[x0+b*(i/2+.25) for i in range(int((x1-x0)/b*2)+1)], x1+1]
    for a, e in zip(X, X[1:]): [g.vlak(Polygon(d.exterior, [h for h in d.interiors if Polygon(h).area > .5]), u, .8-u, STAAL, klein=.15) for p in delen(w.intersection(box(a, 0, e, 9e3))) for d in ([p] if Polygon([(round(x, 1), round(y, 1)) for x, y in p.exterior.coords]).is_valid else delen(p.buffer(-.1, join_style=2)))]


def loodruit(g, v, u, soort, rand=1.4, dik=.6):
    """Een raam met een houten lijst en glas in lood: ruiten (r), schijven (s) of zeskanten (z)."""
    for v in delen(g.vorm(v)):
        q = v.buffer(-rand, join_style=2)
        if q.is_empty or q.area < 12: continue
        g.vlak(v.difference(q), u, 3-u, HOUT, klein=.4); g.vlak(q.buffer(.4), u-2, 3-u, GLAS); loodnet_(g, q, u-1.6, soort, dik)


def steenvak(g, v, u, soort, b=3.6, l=10.5, d=4.):
    """Metselwerk tussen de schoren: 0 liggend, 1 keper, 2 schuin, 3 staand."""
    if v.is_empty: return
    x0, y0, x1, y1 = v.bounds; c = (x0+x1)/2; h = lambda w, a: visgraat(g, None, u, b, l, a, (), d-u, BAK, .9, w)
    if soort == 1: [h(p, a) for w, a in ((box(0, 0, c-.4, 9e3), 45), (box(c+.4, 0, 9e3, 9e3), -45)) for p in delen(v.intersection(w))]
    else: [h(p, (0, 0, -40, 90)[soort]) for p in delen(v)]


def waaiertje(g, x, y, r, u, soort):
    """Een halve roos aan de voet van een stijl: een rand met kralen en een waaier (0) of een drielob (1)."""
    g.vlak(boogband(x, y, r, r, r*.13, 0, 20), u+1.6, 2-u, HOUT); g.vlak(boogband(x, y, r*.8, r*.8, r*.08, 0, 16), u+1.2, 2-u, HOUT); [g.zet(HOUT, 9, round(x+r*.83*math.cos(a), 1), round(g.H-y+r*.83*math.sin(a), 1), [.7, .7, .7, -round(u, 1), 1.2]) for a in (math.radians(12+156*i/12) for i in range(13))]
    if soort: [bloemblad(g, x+math.sin(math.radians(a))*r*.12, y-r*.2, r*.52, r*.46, a, 2.2, u, -.4, HOUT, .6) for a in (-72, 0, 72)]; [bol(g, x+s*r*.32, y-r*.58, r*.1, r*.1, hoog=1.4, uit=u, mat=HOUT) for s in (1, -1)]
    else: [bloemblad(g, x, y-.6, r*.74, r*.24, -81+162*i/8, 1.8, u, -.6, HOUT, .7) for i in range(9)]
    g.vlak(Polygon(ell(x, y, r*.22, r*.22, 0, 180, 10)), u+2, 2-u, HOUT)


def masker_(g, x, y, h, u, mat=HOUT):
    """Een klein gesneden kopje op een balkkop."""
    for dx, dy, a, b, z, d in ((0, 0, .3, .42, .26, 0), (0, .06, .06, .17, .1, .22), (-.13, -.08, .07, .045, .05, .24), (.13, -.08, .07, .045, .05, .24), (0, .24, .12, .04, .05, .2)): bol(g, x+dx*h, y+dy*h, a*h, b*h, hoog=z*h, uit=u+d*h, mat=mat)
    for s in (1, -1): bloemblad(g, x+s*h*.1, y-h*.3, h*.42, h*.24, s*105, h*.16, u, .5, mat); bloemblad(g, x+s*h*.16, y+h*.3, h*.34, h*.2, s*118, h*.14, u, .5, mat)


def kopklos(g, x, b, u0, u1, y0, y1, y2, y3, gezicht=1):
    """Een balkkop van y0 tot y1 die van u0 tot u1 uitsteekt, met een gezwenkte console eronder tot y3."""
    e = u1-u0; h = y3-y2; dwarsklos(g, x, b, [(u0-4, y0), (u1, y0), (u1, y1-1.2), (u1-1.2, y1), (u0-4, y1)]); gezicht and masker_(g, x, (y0+y1)/2, y1-y0, u1)
    f = lambda t: (u0+e*(.12+.86*(1-t)**1.7), y2+h*t); P = [f(i/8) for i in range(9)]; dwarsklos(g, x, b-1.6, [(u0-4, y2), *P, (u0-4, y3)]); dwarsklos(g, x, b*.3, [(u0-4, y2), *[(u+1.2, y) for u, y in P], (u0-4, y3)]); dwarsklos(g, x, b, [(u0-3, y3-3), (u0+e*.22+1, y3-3), (u0+e*.22+1, y3), (u0-3, y3)])
    c = f(.2); r = h*.17; dwarsklos(g, x, b+.8, [(c[0]-r*.4+r*math.cos(a), c[1]+r*math.sin(a)) for a in (math.pi/8*i for i in range(16))])


def pannenrijen(q, v, b, h, mat=PAN):
    """Rijen pannen als een strook met een getande onderrand."""
    x0, y0, x1, y1 = v.bounds; y = y1; r = 0
    while y > y0-h:
        n = int((x1-x0)/b)+2; X = x0-(b/2 if r % 2 else 0); s = Polygon([(X, y-h+.1), *[p for i in range(n) for p in ((X+i*b+.15, y-b*.35), (X+(i+.2)*b, y-b*.08), (X+(i+.5)*b, y), (X+(i+.8)*b, y-b*.08), (X+(i+1)*b-.15, y-b*.35), (X+(i+1)*b, y-h*.75))], (X+n*b, y-h+.1)]).buffer(0)
        for d in delen(s.intersection(v)):
            if d.area > 1: z0, k = q.H-y, 1.2/h; q.zet(mat, 0, round(-1.6-k*z0, 2), .2, omhoog(q, d), round(k, 5), 0, 1)
        y -= h; r += 1


def pandak(g, P, b=9, h=12, dik=3., mat=PAN, buiten=None):
    """Een dakvlak met pannen op een beschot."""
    def doe(q, f): v = Polygon([f(p) for p in P]).buffer(0); q.vlak(v, 0, dik, HOUT); pannenrijen(q, v, b, h, mat)
    opvlak(g, P, doe, buiten)


def stenen_in(g, v, h, l, u, d, mat=BAK, voeg=.7, y0=None):
    """Doorgesneden metselwerk in het vlak v: losse stenen in lagen van h."""
    x0, a, x1, e = v.bounds; y = a if y0 is None else y0; i = 0; g.vlak(v.buffer(-.3), u-.8, d-.4, MORTEL)
    while y < e-.2:
        x = x0-(l/2 if i % 2 else 0)
        while x < x1: [g.vlak(p, u, d, mat, klein=.6) for p in delen(box(x+voeg/2, y+voeg/2, x+l-voeg/2, y+h-voeg/2).intersection(v))]; x += l
        y += h; i += 1


# --- Fig. 1: dorpels, balkkop en console, van voren en in doorsnede --------------------------
CONSOLE_1 = unary_union([Polygon([(-72, 399), (-28, 399), (-28, 406), (-36, 411), (-46, 414), (-40, 440), (-44, 452), (-58, 460), (-64, 470), (-63, 484), (-58, 505), (-72, 508)]), Point(-46, 433).buffer(19.6, quad_segs=9), Point(-53, 494).buffer(12, quad_segs=8)]).buffer(-1.5).buffer(3).buffer(-1.5)


def fig_1(g):
    c = 249; top = 116
    # de stijlen met hun driehoekige voetplanken, waarin een waaier is gestoken
    def bord(x, a, e):
        v = Polygon([(x-30.5, top), (x+30.5, top), (x+117, 300), (x-117, 300)]).intersection(box(a, top, e, 300)); gat = Polygon(ell(x, 300, 94.5, 94.5)); g.vlak(v.difference(gat), 0, 44, HOUT); g.vlak(boogband(x, 300, 104, 104, 9.5, 0, 48).intersection(box(a, 0, e, 300)), 1.6, 3, HOUT); g.vlak(gat.intersection(box(a, 0, e, 300)), -7.6, 44, HOUT)
        n = 21; R = 93; straalveld(g, x, 300, R, lambda r, t: np.maximum(np.maximum(bladen(r, t, 2*n, 21, R-.6, 6, .92, math.pi/(2*n)*0, .1)*(.4+.6*r/R), kom(r, [(0, .4), (12, .4), (13, 6), (19, 6), (20, .4)])), bladen(r, t, 6, 1, 12, 5, .9, 0, .5)), -7.6, .9, HOUT, .3, box(a, 0, e, 300))
        if a < x < e: g.vlak(box(x-30.5, top-1.6, x+30.5, top), -.6, 43, KOPS); [g.knop(x+dx, y, 4, 'r4+1', 0, KOPS) for dx, y in ((-20, 172), (19, 172), (-22, 249), (23, 249))]; [g.vlak((x+s*30.5-.35, top, x+s*30.5+.35, 206), .25, 0, ZWART) for s in (1, -1)]
    bord(c, 92, 424); bord(7, 92, 424); bord(491, 92, 424); g.vlak(Polygon([(92, 214), (424, 196), (424, 300), (92, 300)]), -9, 40, WIT)
    # bovendorpel met een rij klosjes en pennen
    g.vlak((92, 300, 424, 323), 0, 50, HOUT); g.vlak([(197, 322), (301, 322), (298, 338), (290, 350), (208, 350), (200, 338)], 0, 50, HOUT)
    for i in range(14): x = 104+i*24.4; g.vlak([(x+s*(4.4-1.9*math.sin(math.pi*j/6)), 303.6+14.8*(j/6 if s > 0 else 1-j/6)) for s in (1, -1) for j in range(7)], 1.8, 1, HOUT); i < 13 and g.knop(x+12.2, 311.4, 2.2, 'r2.2+1.4', 0, HOUT)
    for x in (166, 256.5, 332, 407): g.knop(x, 305.6, 3.6, 'r3.6+1', 0, KOPS)
    balk(g, 92, 209, schuitlijst(0, 300), HOUT); balk(g, 289, 424, schuitlijst(0, 300), HOUT)
    for s, x in ((-1, 197), (1, 301)):
        for k in (0, 5, 10): steel(g, vloei_([(x+s*(7+k*.4), 323), (x+s*(5+k*.7), 334), (x+s*(-1+k*.9), 344), (x-s*7+s*k, 349)]), 2.2, 1.4, -1-k*.55, 1.4, HOUT)
    # onderdorpel, 40 terug
    V = -40; g.vlak((92, 350, 424, 371), V, 90, HOUT); g.vlak([(176, 371), (322, 371), (318, 388), (308, 399), (190, 399), (180, 388)], V, 90, HOUT); balk(g, 92, 191, schuitlijst(V, 350), HOUT); balk(g, 307, 424, schuitlijst(V, 350), HOUT)
    for s, x in ((-1, 176), (1, 322)):
        for k in (0, 5, 10): steel(g, vloei_([(x+s*(7+k*.4), 373), (x+s*(5+k*.7), 384), (x+s*(-1+k*.9), 393), (x-s*7+s*k, 398)]), 2.2, 1.4, V-1-k*.55, 1.4, HOUT)
    # balkkop met snijwerk en de console
    P = [(V-8, 350), (-1, 350), (0, 356), (0, 380), *[(-13+13*math.cos(a), 382+16*math.sin(a)) for a in (math.pi/2*i/6 for i in range(1, 7))], (V-8, 398)]; balk(g, 219, 272, P, HOUT); g.omlijst((221, 354, 270, 386), 'k2+2 o2-2', 0, 1, HOUT)
    for x in (236, 255): g.vlak((x-.9 if x > 240 else x-1.2, 358, x+1.2, 384), 2, 0, HOUT); 
    for x in (228.6, 245.4, 262.6): bloemblad(g, x, 382, 24, 9.6, 0, 3, 0, .4, HOUT); bloemblad(g, x, 382, 12, 6, -28, 2.4, .6, .5, HOUT); bloemblad(g, x, 382, 12, 6, 28, 2.4, .6, .5, HOUT)
    K = CONSOLE_1; balk(g, 220, 267, list(K.exterior.coords)[:-1], HOUT)
    for a, e in ((219, 224), (229, 236), (239, 249), (252, 258), (263, 268)): balk(g, a, e, list(K.buffer(2).intersection(box(-68, 402, 0, 520)).exterior.coords)[:-1], HOUT)
    for x in (268.2, 219): zij_(g, x, 1 if x > 240 else -1, lambda h: [krul(h, 46, 433, 15, 1, 90, 1.6, .24, uit=0, mat=HOUT), krul(h, 53, 494, 9, 1, 90, 1.4, .26, uit=0, mat=HOUT)])
    for y in (420, 432, 470, 484): bloemblad(g, 244, y, 5, 3, 90, 1, {420: -30, 432: -25, 470: -60, 484: -44}[y], .5, HOUT); bloemblad(g, 244, y, 5, 3, -90, 1, {420: -30, 432: -25, 470: -60, 484: -44}[y], .5, HOUT)
    # de verdieping eronder: stijl en vakvulling
    g.vlak((204, 398, 284, 520), -68, 108, HOUT); g.vlak((92, 398, 424, 500), -74, 106, WIT)
    for s in (1, -1): g.vlak(Polygon([(244+s*39.4, 399), (244+s*122, 399), (244+s*39.4, 520)]).intersection(box(92, 0, 424, 520)), -69, 107, HOUT)
    fig_1b(g)


def fig_1b(g):
    """De doorsnede ernaast."""
    D = 58; g.vlak((447, 150, 492, 301), 0, D, HOUT); [g.vlak((x, 160+i % 3*9, x+.6, 298), .25, 0, ZWART) for i, x in enumerate((458, 466, 478, 486))]; g.vlak((447.6, 148.6, 491.4, 150), -.6, D-.6, KOPS)
    for x, y, b in ((447, 301, 50), (487, 351, 48)):
        P = schuitlijst(0, y, 49.4, b); Q = Polygon([(x-u, q) for u, q in P]).buffer(0); g.vlak(Q, 0, D, KOPS)
        for r in (7, 13, 20): g.vlak(Point(x+b*.55, y+24).buffer(r, quad_segs=6).exterior.buffer(.35).intersection(Q.buffer(-1)), .25, 0, HOUT, klein=.2)
        for i, a in enumerate((52, 74, 96)): bloemblad(g, x+3, y+47.4, 24-i*3, 8, 90-a+44, 3, -D*.35, -.5, HOUT)
        g.vlak(Polygon([(x, y+22), (x+22, y+22), (x+22, y+49.4), (x+1, y+49.4)]), -D*.35, D, HOUT)
    g.vlak((497.6, 342, 575, 350.6), -4, D, HOUT); g.vlak((535.4, 342, 575, 399.6), -4, D, HOUT); g.vlak([(486.6, 351), (456, 351), (455, 354), *ell(474, 377, 20.5, 23, 118, 270, 14), (486.6, 400)], -7, 52, HOUT)
    M = Polygon([(447-u, y) for u, y in CONSOLE_1.exterior.coords]).buffer(0).intersection(box(400, 399.6, 514.6, 600)); g.vlak(M, -7, 52, HOUT); w = M.buffer(-2.6); g.vlak(M.difference(w), -5.4, 9, HOUT, klein=.5); krul(g, 493, 433, 15, -1, 90, 1.6, .22, uit=-7, mat=HOUT); krul(g, 500, 494, 8.6, -1, 90, 1.4, .26, uit=-7, mat=HOUT); steel(g, vloei_([(482, 447), (496, 455), (505, 466), (508, 480)]), 1.6, 1, -7, 1.2, HOUT)
    stenen_in(g, Polygon([(515, 400), (575, 400), (575, 524), (560, 528), (538, 524), (515, 529)]), 9.6, 27, 0, D)


# --- Fig. 2: een borstwering met een kruis tussen gesneden stijlen ----------------------------
def fig_2(g):
    U = -8; g.vlak((117, 548, 163, 708), U, 30, HOUT); g.vlak((276, 548, 321, 708), U, 30, HOUT); g.vlak((95, 603, 340, 708), U-7, 28, WIT)
    lijst_ = lambda a, e: rand_(g, box(a, 556, e, 705.6), 'k1+1.6 k1-1.6', U, 1, HOUT)
    # linkerstrook: ringen en bladkrullen; rechterstrook: een ketting van ringen
    g.vlak((126, 556, 152, 705.6), U+.4, 3, HOUT); c = 139
    for y, r, t in ((626, 5.2, 2), (683, 4.6, 1.8), (654, 12.4, 2.6)): g.vlak(Point(c, y).buffer(r, quad_segs=12).difference(Point(c, y).buffer(r-t, quad_segs=12)), U+2, 2, HOUT)
    for y, h in ((615, 1), (638, -1), (672, 1), (694, -1), (570, -1), (566, 1)):
        for s in (1, -1): krul(g, c+s*6.4, y, 5.4, s, 90 if h > 0 else 90, 1.3, .3, None, U+.4, HOUT); bloemblad(g, c+s*2, y+h*2, 8, 4, s*(38 if h > 0 else 142), 1.6, U+.4, .8, HOUT)
    for y, h in ((606, 1), (645, -1), (664, 1), (703, -1), (586, -1)):
        bloemblad(g, c, y, 10, 6, 180 if h > 0 else 0, 1.8, U+.4, .8, HOUT)
        for s in (1, -1): steel(g, vloei_([(c+s*1.4, y+h*1), (c+s*5, y+h*2.6), (c+s*9.6, y+h*1.2), (c+s*11.6, y-h*1.6)]), 1, .7, U+.4, 1.4, HOUT); bloemblad(g, c+s*9.4, y+h*2.4, 6, 3.4, s*(150 if h > 0 else 30), 1.4, U+.4, .8, HOUT); steel(g, vloei_([(c+s*1.2, y+h*9), (c+s*7, y+h*13), (c+s*11.4, y+h*20)]), .9, .7, U+.4, 1.4, HOUT)
    g.vlak((285, 556, 310.6, 705.6), U+.4, 3, HOUT); c = 298
    for y in (625, 644, 664, 684): g.vlak(Point(c, y).buffer(6, quad_segs=10).difference(Point(c, y).buffer(4.2, quad_segs=10)), U+2, 2, HOUT); [g.vlak(Point(c+s*12.4, y).buffer(5, quad_segs=8).difference(Point(c+s*12.4, y).buffer(3.4, quad_segs=8)).intersection(box(285.4, 0, 310.2, 999)), U+1.6, 2, HOUT, klein=.3) for s in (1, -1)]
    for y in (634.5, 654, 674, 693.6, 615.4): [g.vlak(lat((c+s*4.4, y-4), (c+s*4.4, y+4), 1.5), U+1.8, 2, HOUT, klein=.3) for s in (1, -1)]
    g.vlak(boogband(c, 704, 8, 9, 2), U+2, 2, HOUT, klein=.3); g.vlak(Polygon([(2*c-x, 2*604-y-.6) for x, y in ell(c, 604, 8, 9)]).difference(Polygon([(2*c-x, 2*604-y-.6) for x, y in ell(c, 604, 6, 7)])), U+2, 2, HOUT, klein=.3); palmet(g, c, 586, 22, 26, 7, U+.4, HOUT, 1)
    lijst_(126, 152); lijst_(285, 310.6)
    # het kruis: twee schoren half in elkaar gelaten
    vak = box(163, 604, 276, 708); a = Polygon([(163, 607), (163, 636), (247, 708), (275.4, 708)]); b = Polygon([(276, 608), (276, 634), (190, 708), (164.6, 708)]); g.vlak(a.intersection(vak), U-.6, 28, HOUT); g.vlak(b.intersection(vak).difference(a.buffer(.3)), U-1.2, 28, HOUT)
    # vensterbank met klosjes, daarboven het venster
    g.vlak((163, 562, 276, 588), U-14, 26, GLAS); [g.vlak((x-1.4, 558, x+1.4, 588), U-11, 22, HOUT) for x in (191, 219.5, 248)]; ligt_(g, 95, 335, -36, 4, 586, 591); ligt_(g, 97, 333, -36, 1, 591, 593); tandrij(g, [104+i*12.4 for i in range(19)], 7.4, 592, 602, U+1, 9); g.vlak((97, 592, 333, 602), U+.6, 28, HOUT); ligt_(g, 95, 335, -36, U+4, 601.4, 604.4)
    # dorpel met de voetstukken van de stijlen
    g.vlak((97, 708, 340, 725), U+2, 32, HOUT)
    for a, e in ((122, 157), (281, 317)): kr(g, a, e, 712, 'k2.6+2 r2 k2.6-2', U+3.4, 28); kr(g, a-2, e+2, 720, 'r6+3', U+3.4, 28); kr(g, a-2, e+2, 725, 'k4+3', U+3.4, 28)
    ligt_(g, 95, 340, -36, U+6, 724, 727); X = [184, 199.8, 215.4, 231, 246.6, 262.2]; tandrij(g, X, 7.6, 727, 742, U+2, 9)
    for a, e in ((117, 168), (274, 325)):
        for x, b in ((a+5, 9), (a+20, 9), (a+31, 9), (a+46, 9)): dwarsklos(g, x, b, [(U, 727), (6, 727), (6, 731), *[(U+2+12*math.cos(t), 731+11*math.sin(t)) for t in (math.pi/2*i/6 for i in range(1, 7))], (U, 742)])
    g.vlak((100, 727, 334, 742), U+1, 30, HOUT)
    # de balk met zijn koppen en de gestoken lijst ertussen
    W = U-1; g.vlak((100, 742, 334, 766), W+2, 30, HOUT); g.vlak((100, 766, 334, 811), W-12, 30, HOUT)
    for a, e in ((126, 151), (288, 311)): g.vlak([(a-12, 764), (e+12, 764), (e+8, 774), (e+2, 781), (e, 790), (a, 790), (a-2, 781), (a-8, 774)], W+2, 30, HOUT); g.vlak((a, 790, e, 807), W+6, 28, HOUT); g.omlijst((a+1.4, 791.4, e-1.4, 805.6), 'k1.6+1.4 r1', W+6, 1, HOUT); balk(g, a-2, e+2, [(W-12, 807), (W+5, 807), *[(W-12+17*math.cos(t), 807+15*math.sin(t)) for t in (math.pi/2*i/6 for i in range(1, 7))]], HOUT)
    kraal = lambda a, e: [bol(g, a+4.4*i+2.2, 774, 1.9 if i % 3 else 2.2, 4.4, hoog=3.4, uit=W-6, mat=HOUT) for i in range(int((e-a)/4.4))]
    for a, e in ((160, 280), (100, 116), (320, 334)): ligt_(g, a, e, W-12, W-1, 766, 769); ligt_(g, a, e, W-12, W-3, 780, 783); balk(g, a, e, [(W-12, 784), *[(W-9+6.6*math.cos(t), 790.4-6.4*math.sin(t)) for t in (math.radians(90-20*i) for i in range(10))], (W-12, 797)], HOUT); tandrij(g, [x for x in range(int(a)+10, int(e)-4, 14)] or [(a+e)/2], 8, 800, 809, W-12, 8, HOUT, 0)
    for a, e in ((183, 212), (222, 252)): balk(g, a, e, [(W-12, 768.6), *[(W-9+6*math.cos(t), 774-5*math.sin(t)) for t in (math.radians(90-20*i) for i in range(10))], (W-12, 779)], HOUT)
    kraal(166, 182); kraal(212.4, 222); kraal(253, 272); kraal(101, 115); kraal(321, 334)
    for i in range(int(118/7)): steel(g, [(163+i*7, 795), (168+i*7, 786)], 1.1, 1.1, W-3, 1, HOUT)
    planken(g, box(100, 810, 334, 832), 7.4, W-12, 30, HOUT, .7, None, 1)


# --- Fig. 3 en 5: stijlen met bandwerk --------------------------------------------------------
def fig_3(g):
    c = 164.5; v = box(117, 920, 212, 1212.6); R, w = 38.7, 24.5; lens = lambda k: Point(c-R+w, 971).buffer(R-k, quad_segs=16).intersection(Point(c+R-w, 971).buffer(R-k, quad_segs=16)); ring = lambda y: Point(c, y).buffer(24, quad_segs=14)
    werk = unary_union([box(c-4, 920, c+4, 1213), lens(0).difference(lens(6)), box(127, 967.6, 202, 973.6), *[box(c-14, y, c+14, y+6.6) for y in (1016.4, 1093.6, 1170.8)], ring(1057.4), ring(1212.6), box(139, 1111, 190, 1161), *[box(x, y-6, x+13, y+6) for y in (970.6, 1057.4, 1135) for x in (127, 189)]])
    werk = werk.difference(unary_union([Point(c+s*q, y+k*6.6).buffer(3.4, quad_segs=5) for s in (1, -1) for q in (31,) for k in (1, -1) for y in (970.6, 1057.4, 1135)])); G = [box(127, 922, 202, 1211).difference(werk), Point(c, 1057.4).buffer(17.4), Point(c, 1212.6).buffer(17.4), box(147, 1119, 182, 1153.4)]; bandwerk(g, v, [d.intersection(box(127, 922, 202, 1211)) for d in G], 0, 5, 30); g.vlak((117.6, 918.4, 211.4, 920), -.6, 29.4, KOPS); g.vlak((117.6, 1212.6, 211.4, 1214), -.6, 29.4, KOPS)
    rozet_(g, c, 1057.4, 17.4, 8, -5, 4.4); rozet_(g, c, 1212.6, 17.4, 8, -5, 4.4, box(0, 0, 999, 1212)); pyramide_(g, (147.4, 1119.4, 181.6, 1153), -4.6, 9)
    for s in (1, -1): g.vlak((164.5+s*46.6-.4, 921, 164.5+s*46.6+.4, 1212), .3, 0, ZWART)


def fig_5(g):
    c, m = 978.5, 1065; v = box(931, 914.6, 1026, 1215.4); D = [box(c-20, m-34, c+20, m+34), box(c-4.6, 914, c+4.6, 1216), *[box(c-7, y0, c+7, y1) for y0, y1 in ((914, 965), (1014, 1116), (1165, 1216))]]
    for sx in (1, -1):
        for sy in (1, -1):
            q = lambda P: [(c+sx*x, m-sy*y) for x, y in P]; lijn = lambda P, b: LineString(vloei_(q(P), 5)).buffer(b/2, quad_segs=4); D += [lijn([(4, 101.4), (11, 102.6), (18, 98.6), (21.6, 90), (19, 81.6), (17, 75), (19, 68.4), (21.6, 60), (18, 51.4), (11, 47.4), (4, 48.6)], 5), Point(q([(17, 75)])[0]).buffer(3.8)]
            D += [lijn([(19, 97 if k > 0 else 53), *[(14.4+r*math.cos(w), 75+k*15.4+k*r*math.sin(w)) for r, w in ((6-.42*i, math.radians(70-36*i)) for i in range(11))]], 2.6) for k in (1, -1)]
            D += [lijn([(3, 118.6), (8, 118.4), *[(15.6+r*math.cos(w), 129.4+r*math.sin(w)) for r, w in ((10.2-.5*i, math.radians(-90+33*i)) for i in range(11))]], 4), Polygon(q([(39, 103), (32, 105), (26, 110.4), (32, 116), (39, 118)])), *[Polygon(q([(20, y-3.4), (39, y-5.6), (39, y+5.6), (20, y+3.4)])) for y in (94, 56)]]
        D.append(box(min(c+sx*18, c+sx*39), m-5.6, max(c+sx*18, c+sx*39), m+5.6))
    werk = unary_union(D).buffer(-.8).buffer(1.6).buffer(-.8).difference(unary_union([Point(c+sx*31, m+y+k*6.6).buffer(3.2, quad_segs=5) for sx in (1, -1) for y in (0, 56, 94, -56, -94) for k in (1, -1)])); veld = box(940.6, 923, 1016.4, 1207)
    bandwerk(g, v, [veld.difference(werk)], 0, 5, 30); g.vlak((931.6, 913, 1025.4, 914.6), -.6, 29.4, KOPS); g.vlak((931.6, 1215.4, 1025.4, 1217), -.6, 29.4, KOPS); pyramide_(g, (966, 1040, 991, 1091), .1, 10); g.vlak(box(963.6, 1037.6, 993.4, 1093.4).difference(box(966, 1040, 991, 1091)), 1.6, 0, HOUT, klein=.3)


# --- Fig. 4: een balkkop onder een dorpel met klossen ------------------------------------------
def fig_4(g):
    c = 186; g.vlak((100, 1277, 268, 1320), -10, 40, HOUT); ligt_(g, 104, 266, -20, 4, 1288, 1294); g.vlak([(144, 1277), (228, 1277), (258, 1289), (114, 1289)], -4, 30, HOUT)
    for a, e in ((118, 130), (135, 166), (207, 238), (243, 255)): balk(g, a, e, [(-12, 1294), (4, 1294), (4, 1300), *[(-10+13*math.cos(t), 1300+18*math.sin(t)) for t in (math.pi/2*i/6 for i in range(1, 7))], (-12, 1319)], HOUT)
    # het blad met bandwerk op de balkkop
    G = gevouwen(B_187, 'fig4', (154, 1323, 218, 1384), (186, 186), 1353.5, 1.3, 1.2, 4.)
    blad_ = unary_union([Polygon([(167, 1321), *vloei_([(167, 1320), (170, 1310), (180, 1306), (193, 1306), (203, 1310), (206, 1320)], 4), (206, 1321)]), box(150, 1319.6, 222, 1371), box(140, 1370.6, 231, 1400), Polygon([(150, 1336), (132, 1336), *ell(150, 1336, 17, 17, 180, 270, 8)]), Polygon([(222, 1336), (240, 1336), *ell(222, 1336, 17, 17, 0, -90, 8)])]).buffer(0).difference(unary_union([box(170, 1393, 203, 1401), *[Polygon([(c+s*39, 1339.4), (c+s*50, 1339.4), *ell(c+s*39, 1339.4, 11, 11, 0 if s > 0 else 180, -90 if s > 0 else 270, 6)]) for s in (1, -1)]]))
    grond = unary_union([d.intersection(box(156, 1325, 216, 1382)) for d in G]); g.vlak(blad_.difference(grond), 6, 4, HOUT, klein=.5); g.vlak(blad_.buffer(-1), 1, 30, HOUT)
    for s in (1, -1): g.knop(c+s*36, 1390, 6, 'k1.8+2 k1.8-2', 6, HOUT); g.knop(c+s*20, 1387, 2.6, 'r2.6+1.6', 6, HOUT)
    g.vlak((173, 1385.6, 201, 1388.4), 7.4, -5, HOUT)
    # de balk zelf, met de schuitvormige uitsteken links en rechts
    g.vlak((97, 1320, 278, 1372), -4, 40, HOUT); g.vlak((97, 1372, 278, 1400), -22, 40, HOUT)
    for s in (1, -1):
        m = lambda v, s=s: c+s*v; g.vlak(Polygon([(m(40), 1371), (m(68), 1371), *[(m(68-q), y) for q, y in ((1, 1382), (6, 1391), (14, 1397), (22, 1400))], (m(40), 1400)]), -4, 40, HOUT); balk(g, *sorted((m(69), m(91))), [(-22, 1372), (-4, 1372), (-4, 1376), *[(-11+6*math.cos(t), 1385-7*math.sin(t)) for t in (math.radians(80-20*i) for i in range(9))], (-14, 1396), (-16, 1400), (-22, 1400)], HOUT); steel(g, vloei_([(m(72), 1374), (m(70), 1386), (m(62), 1396), (m(50), 1399)]), 1.8, 1.2, -4, 1.3, HOUT)
    # de afgeronde kop daaronder
    g.vlak((97, 1400, 278, 1458), -40, 48, WIT); g.vlak([(150, 1400), (222, 1400), (222, 1410), (213, 1419), (158, 1419), (150, 1410)], 2, 44, HOUT); balk(g, 158, 213, [(-44, 1419), (0, 1419), (0, 1424), *[(-16+16*math.cos(t), 1424+34*math.sin(t)) for t in (math.pi/2*i/9 for i in range(1, 9))], (-20, 1459), (-24, 1462), *[(-34+10*math.cos(t), 1462+9*math.sin(t)) for t in (math.pi/2*i/5 for i in range(1, 6))], (-44, 1472)], HOUT); g.vlak((150, 1410, 222, 1459), -36, 46, HOUT)
    for x in (161, 210): balk(g, x-1.4, x+1.4, [(-20, 1419), (1.6, 1419), (1.6, 1424), *[(-16+17.6*math.cos(t), 1424+35.6*math.sin(t)) for t in (math.pi/2*i/9 for i in range(1, 9))], (-20, 1459)], HOUT)


# --- Fig. 6: het huis met de poort -------------------------------------------------------------
R6 = (600, 285); LL, LR = .5116, .47; D6 = 300
XL, XR = (lambda y: R6[0]-LL*(y-R6[1])), (lambda y: R6[0]+LR*(y-R6[1]))
STIJL_6 = [315, 373, 430, 489, 543, 597, 649, 704, 769, 828]


def kap_6(a, tot=930): return Polygon([R6, (XR(1200), 1200), (XL(1200), 1200)]).buffer(-a, join_style=2, mitre_limit=20).intersection(box(0, 0, 9e3, tot))


def laag_6(g, u, ub, x0, x1, knip, fr, kop_, con, rail, paneel_, dorpel, soort, tel, kalf=None):
    """Een verdieping: fries en balkkoppen onder de overkraging, stijlen met vensters, regel, borstwering met waaiers en dorpel."""
    k = lambda v: g.vorm(v).intersection(knip); zet = lambda v, *a, **q: [g.vlak(p, *a, **q) for p in delen(k(v)) if p.area > 2]; erin = lambda x, y, r=5: knip.contains(box(x-r, y-r, x+r, y+r))
    zet((x0-3, fr[0], x1+3, fr[1]), ub, 6-u, HOUT); q = [p for p in delen(k((x0-3, fr[0], x1+3, fr[1])))]; a, _, e, _ = q[0].bounds; n = round((e-a)/34); rankwerk(g, a+4, e-4, fr[0]+.6, fr[1]-.6, n, ub, HOUT); ligt_(g, a+2, e-2, u-2, ub+1.6, fr[1]-.8, fr[1]+.8); ligt_(g, a+4, e-4, u-2, ub-1, fr[1]+.4, fr[1]+2)
    X = [x for x in STIJL_6 if x0+12 < x < x1-12 and erin(x, con[1])]; zet((x0, fr[1], x1, kop_[1]+3), u+.8, 5-u, HOUT); zet((x0, kop_[1]+2, x1, dorpel[1]), u-3.4, 7-u, WIT)
    for x in X: kopklos(g, x, 11, u, ub, kop_[0], kop_[1], con[0], con[1])
    for x in X: zet((x-6.6, con[0]-1, x+6.6, rail[0]), u, 6-u, HOUT)
    # vensters tussen de stijlen
    s = sorted([*X, x0+3 if x0 else 0, x1-3 if x1 < 9e3 else 9e3])
    for i, (a, e) in enumerate(zip(s, s[1:])):
        v = knip.buffer(-13, join_style=2).intersection(box(a+8, kop_[1]+3, e-8, rail[0])) if x0 < 100 else box(max(a+8, x0+15), kop_[1]+3, min(e-8, x1-15), rail[0])
        for v in delen(v):
            if v.area < 150: continue
            c = (max(a+8, v.bounds[0])+min(e-8, v.bounds[2]))/2; D = [v] if soort == 'r' else delen(v.difference(box(c-1.2, 0, c+1.2, 9e3))); soort != 'r' and g.vlak(box(c-1.2, 0, c+1.2, 9e3).intersection(v), u+.4, 4-u, HOUT)
            for d in D:
                for w in delen(d.difference(box(0, kalf-1.2, 9e3, kalf+1.2)) if kalf else d): loodruit(g, w, u-1, soort)
                if kalf: g.vlak(box(0, kalf-1.2, 9e3, kalf+1.2).intersection(d), u+.2, 4-u, HOUT)
    # regel, borstwering en dorpel
    zet((x0-1, rail[0], x1+1, rail[1]), u+1.4, 6-u, HOUT); zet((x0-1.6, rail[0], x1+1.6, rail[0]+2), u+3.4, 2-u, HOUT); zet((x0-1.6, rail[1]-3, x1+1.6, rail[1]-1.4), u+2.8, 2-u, HOUT)
    y0, y1 = rail[1], paneel_; h = y1-y0; Y = [x for x in STIJL_6 if x0+12 < x < x1-12 and erin(x, y0+h/2, 9)]; bord = [Polygon([(x-6.6, y0), (x+6.6, y0), (x+25.4, y1), (x-25.4, y1)]) for x in Y]; r = min(18.6, h*.68)
    for i, (x, b) in enumerate(zip(Y, bord)): zet(b, u, 6-u, HOUT); waaiertje(g, x, y1, r, u, (i+tel) % 2)
    rest = k(box(x0+(12 if x0 > 100 else 0), y0, x1-(12 if x1 < 9e2 else 0), y1)).difference(unary_union(bord).buffer(.3)); rest = rest.intersection(knip.buffer(-12, join_style=2)) if x0 < 100 else rest
    for i, p in enumerate(sorted(delen(rest), key=lambda p: p.centroid.x)):
        if p.area > 25: steenvak(g, p, u-1, (0, 1, 2, 3, 0, 1, 3, 0, 2, 1)[(i*3+tel) % 10])
    zet((x0-1, paneel_, x1+1, dorpel[1]), u+1.4, 6-u, HOUT); m = (paneel_+dorpel[1])/2; zet((x0-2, m-1.2, x1+2, m+1.2), u+3.6, 2-u, HOUT)


def hoek_6(g, x0, x1, u, ub, b, y0, y1, kop_, con, over):
    """Hoekstijlen met een kop en een console op de hoek, en de zijgevels van dezelfde verdieping."""
    for s, x in ((-1, x0), (1, x1)):
        g.vlak(tuple(sorted((x, x-s*b)))[:1]+(y0,)+tuple(sorted((x, x-s*b)))[1:]+(y1,), u+.3, 6-u, HOUT); X = x-s*b/2; kopklos(g, X, b-3, u, ub, *kop_, *con); f = lambda t: (over*(.12+.86*(1-t)**1.7), con[0]+(con[1]-con[0])*t)
        P = [(x-s*2, con[0]), *[(x+s*a, y) for a, y in (f(i/8) for i in range(9))], (x-s*2, con[1])]; g.vlak(P, u-1, b-3-u, HOUT); g.vlak(tuple([min(x-s*2, x+s*over), kop_[0], max(x-s*2, x+s*over), kop_[1]]), u-.6, b-3-u, HOUT)
        zij_(g, x, s, lambda h: ([kopklos(h, v, 11, 0, over, *kop_, *con, 0) for v in range(40, D6-20, 62)], h.vlak((-u, kop_[0]-1, D6, kop_[1]+2), .6, 5, HOUT)))


def dakkapel_6(g, x, y0, u, b=9., h=22., t=14.):
    """Een luikje in de pannengevel met een eigen kapje en een ijzeren krul."""
    g.vlak((x-b, y0, x+b, y0+h), u+9, -u, HOUT, [box(x-b+2, y0+2, x+b-2, y0+h-2)]); g.vlak((x-b+1, y0+1, x+b-1, y0+h-1), u+7.4, -u, GLAS); [g.vlak(box(*v), u+8.4, -u-4, HOUT) for v in ((x-.6, y0+2, x+.6, y0+h-2), (x-b+2, y0+h/2-.6, x+b-2, y0+h/2+.6))]
    g.vlak([(x-b, y0), (x, y0-t+1), (x+b, y0)], u+8.6, -u, HOUT); zadel(g, x, [(0, y0-t-2), (b+5, y0+4)], u+13, u-1, 2, HOUT, (4.4, 5, 'rond', PAN)); krulspits(g, x, u+11, y0-t-1, y0-t-15, .7, (), ((y0-t-12, 1.8),))


def uitbouw_6(g, x0, x1, ramen, dak):
    """Een uitgebouwde vensterpartij met een schilddakje."""
    U = 34; y0, y1 = 1330, 1446; gaten = [box(a, 1336, e, 1428) for a, e in ramen]; g.vlak((x0, y0, x1, y1), U, 6-U, HOUT, gaten); zijden(g, x0, x1, lambda h: (h.vlak((-U+.4, y0, 1, y1), 0, 6, HOUT, [box(-U+7, 1338, -6, 1426)]), h.vlak((-U+6, 1337, -5, 1427), -3, 5, GLAS)))
    for a, e in ramen:
        c = (a+e)/2; g.omlijst((a-3.6, 1332.6, e+3.6, 1430), 'k1.8+2.4 r1.8 k1.6-2.4', U, 1, HOUT); g.vlak([(a-3, 1339), *vloei_([(a-3, 1336), (a+6, 1331.6), (a+13, 1333.4), (c, 1330.6), (e-13, 1333.4), (e-6, 1331.6), (e+3, 1336)], 5), (e+3, 1339)], U+3, 2-U, HOUT); g.vlak((a, 1336, e, 1428), U-5, 8-U, GLAS)
        for v in ((c-1.2, 1337, c+1.2, 1428), (a, 1358, e, 1360), (a, 1400, e, 1402.4), (a, 1336, a+2.4, 1428), (e-2.4, 1336, e, 1428), (a, 1337, e, 1339.4), (a, 1425.6, e, 1428)): g.vlak(v, U-3.4, 6-U, HOUT)
        [g.vlak(v, U-4, 5-U, HOUT) for v in ((a+(c-a)/2-.4, 1339, a+(c-a)/2+.4, 1358), (e-(c-a)/2-.4, 1339, e-(c-a)/2+.4, 1358), (a, 1379, e, 1380))]
    ligt_(g, ramen[0][0]-8, ramen[-1][1]+8, U-2, U+5, 1427, 1431.4); ligt_(g, ramen[0][0]-4, ramen[-1][1]+4, U-2, U+2, 1431.4, 1435)
    ld = [(U-3, y0), (U+3, y0), (U+3, 1325), (U+7, 1322), (U+7, 1318), (U+11, 1314), (U+11, 1311), (-1, 1311), (-1, y0)]; balk(g, x0-7, x1+7, ld, HOUT)
    a, e, b, f = dak; T = [(a, U+13, 1311), (e, U+13, 1311), (f, 0, 1288), (b, 0, 1288)]; pandak(g, T, 7.4, 6.6, 2, buiten=(0, 1, 0)); pandak(g, [(e, U+13, 1311), (e, 0, 1311), (f, 0, 1288)], 7.4, 6.6, 2, buiten=(1, 0, 0)); pandak(g, [(a, 0, 1311), (a, U+13, 1311), (b, 0, 1288)], 7.4, 6.6, 2, buiten=(-1, 0, 0))
    for p in (((e, U+13, 1310), (f, 0, 1287)), ((a, U+13, 1310), (b, 0, 1287))): stok(g, *p, 1.3, mat=LOOD)


def lantaarn_6(g, x, y, s):
    """Een ijzeren lantaarn aan een gesmede arm op de hoek."""
    X = x+s*18; steel(g, vloei_([(x, y+22), (x+s*4, y+8), (x+s*9, y+1), (X, y-3)]), 1.3, .9, -20, 1, STAAL); krul(g, x+s*5, y+13, 4.4, s, 90, 1.2, .3, uit=-20, mat=STAAL); krul(g, x+s*11, y+6, 3, -s, 90, 1.2, .3, uit=-20, mat=STAAL); g.vlak((min(x, x+s*2), y+4, max(x, x+s*2), y+28), -18, 22, STAAL); hals(g, X, -20, [(.7, y+3), (.7, y-4), (1.8, y-7), (0, y-10)], STAAL)
    g.zet(GLAS, 6, round(X, 1), 20, [0, round(g.H-y-27, 1), 4.4, round(g.H-y-27, 1), 6.4, round(g.H-y-10, 1), 0, round(g.H-y-10, 1)]); g.zet(STAAL, 6, round(X, 1), 20, [round(v, 1) for v in (0, g.H-y-10, 8, g.H-y-10, 5, g.H-y-6, 2.6, g.H-y-3, 0, g.H-y-3)]); g.zet(STAAL, 6, round(X, 1), 20, [round(v, 1) for v in (0, g.H-y-34, 1.4, g.H-y-33, 1, g.H-y-31, 4.8, g.H-y-28, 4.8, g.H-y-26.6, 0, g.H-y-26.6)])
    for i in range(6): t = math.pi/3*i; stok(g, (X+4.6*math.cos(t), -20+4.6*math.sin(t), y+27), (X+6.6*math.cos(t), -20+6.6*math.sin(t), y+10), .5, mat=STAAL)


def fig_6(g):
    alles = box(0, 0, 9e3, 9e3); K = kap_6(9)
    # het dak verspringt met de overkragende verdiepingen mee; linksboven is het weggelaten tot op de vliering
    for (y0, y1, u) in ((285, 712, 114), (712, 832, 89), (832, 931, 72)):
        for X, s in ((XR, 1), (XL, -1)):
            a = max(y0, 570) if s < 0 else y0; pandak(g, [(X(a), u, a), (X(y1), u, y1), (X(y1), -D6-6, y1), (X(a), -D6-6, a)], 11, 15, 3.4, buiten=(s, 0, 1)); w = kap_6(1.4).difference(kap_6(10)).intersection(box(0, a+(3 if y0 > 300 else 0), 600, y1) if s < 0 else box(600, a, 9e3, y1)); [g.vlak(p, u, 6-u, HOUT) for p in delen(w)]
            if y1 < 931 or 1: ligt_(g, *sorted((X(y1)-s*3, X(y1)+s*8)), u-10, u-1, y1-2, y1+1.6, STAAL)
    g.vlak(K.intersection(box(0, 0, 9e3, 697)).difference(box(0, 0, 600, 570)), 105, -99, HOUT); v = K.intersection(box(0, 0, 9e3, 697)).difference(unary_union([box(0, 0, 600, 570), box(521, 612, 539, 646), box(663, 612, 681, 646), box(601, 446, 618, 480)])); q0 = len(g.b.d)
    opvlak(g, [(400, 106, 697), (800, 106, 697), (800, 106, 285), (400, 106, 285)], lambda q, f: [leien(q, p, 6.7, 18.4, 'rond', PAN) for p in delen(Polygon([f((x, 106, y)) for x, y in v.exterior.coords], [[f((x, 106, y)) for x, y in r.coords] for r in v.interiors]).buffer(0))], (0, 1, 0))
    dakkapel_6(g, 530, 622, 106); dakkapel_6(g, 672, 622, 106); dakkapel_6(g, 610, 456, 106, 8, 24, 13)
    hals(g, 600.5, 104, [(4, 300), (3.2, 284), (1.6, 262), (1, 242), (3.4, 238), (2, 233), (.8, 229), (.7, 208), (2.4, 205), (.8, 201), (.6, 170)], STAAL); g.vlak([(593, 211), (617, 211), (613, 215), (616, 220), (594, 220), (596, 215)], 104.6, -103.4, STAAL)
    zij_(g, 600, -1, lambda h: vakwand(h, -106, D6, 290, 570, 6, 8, (380, 475), 1, WIT, 0, 5))
    for i in range(11): ligt_(g, XL(570)+8+i*12, XL(570)+19.4+i*12, -D6, 104, 570, 573)
    # de verdiepingen
    laag_6(g, 84, 106, 0, 9e3, kap_6(9), (696, 704), (706, 718), (719, 736), (762, 772), 806, (806, 812), 'r', 0); laag_6(g, 67, 84, 0, 9e3, kap_6(9), (813, 821), (823, 833), (834, 855), (876, 888), 911, (911, 919), 's', 1)
    for s, X in ((1, XR), (-1, XL)):
        for u, y0, y1 in ((84, 700, 806), (67, 822, 911)): g.vlak(kap_6(9).difference(kap_6(21)).intersection(box(600, y0, 9e3, y1) if s > 0 else box(0, y0, 600, y1)), u+.5, 6-u, HOUT)
    laag_6(g, 48, 67, 274, 878, alles, (920, 928), (931, 942), (943, 965), (987, 997), 1023, (1023, 1031), 'z', 0); laag_6(g, 24, 48, 287, 861, alles, (1032, 1042), (1045, 1057), (1060, 1086), (1149, 1162), 1183, (1183, 1190), 'z', 1, 1089)
    hoek_6(g, 287, 861, 24, 48, 15, 1044, 1184, (1045, 1057), (1060, 1086), 13); hoek_6(g, 300, 843, 0, 24, 17, 1203, 1446, (1205, 1216), (1218, 1240), 13)
    for s, x in ((1, 878), (-1, 274)): g.vlak((min(x, x-s*15), 928, max(x, x-s*15), 1024), 48.4, -42, HOUT); zij_(g, x, s, lambda h: (vakwand(h, -48, D6, 928, 1031, 6, 11, (987, 997), 1, WIT, 0, 5), [kopklos(h, v, 11, 0, 14, 931, 942, 943, 965, 0) for v in range(-20, D6-20, 62)] and None, h.vlak((-66, 919, D6, 929), 1, 6, HOUT)))
    zijden(g, 287, 861, lambda h: vakwand(h, -24, D6, 1032, 1190, 6, 11, (1149, 1162), 1, WIT, 0, 5)); zijden(g, 300, 843, lambda h: (vakwand(h, 0, D6, 1190, 1446, 6, 12, (1288, 1350), 1, WIT, 0, 5), h.blokken((0, 1446, D6, 1471), 1, 44, (), 5, 1, N, 10)))
    for u, ub, x0, x1, y in ((84, 106, XL(704)+10, XR(704)-10, 704), (67, 84, XL(821)+9, XR(821)-9, 821), (48, 67, 274, 878, 929), (24, 48, 274, 878, 1042), (0, 24, 287, 861, 1202)): ligt_(g, x0+2, x1-2, u-3, ub-3, y+.2, y+2.4)
    onder_6(g)
    g.vlak(unary_union([kap_6(4).difference(box(0, 0, 600, 570)), box(274, 929, 878, 1032), box(287, 1031, 861, 1191), box(300, 1190, 843, 1446)]).difference(box(493, 1300, 693, 1500)), 3-D6, D6-.4, WIT)


def onder_6(g):
    """De onderbouw: vensters, twee uitbouwen en de poort met zijn doorgang."""
    ligt_(g, 288, 860, -2, 25.4, 1189, 1192); g.vlak((284, 1191, 864, 1201), 24, -18, HOUT); rankwerk(g, 290, 858, 1191.6, 1200.4, 17, 24, HOUT); ligt_(g, 285, 863, -2, 25.6, 1200.4, 1202)
    g.vlak((300, 1201, 843, 1220), .8, 6, HOUT); g.vlak(box(300, 1219, 843, 1446).difference(unary_union([box(478, 1251, 712, 1500), box(319, 1222, 477, 1287), box(712, 1222, 822, 1287)])), -3, 7, WIT)
    for x in STIJL_6[1:]: kopklos(g, x, 11, 0, 24, 1205, 1216, 1218, 1238); g.vlak((x-8, 1240, x+8, 1249), 3, 3, HOUT); g.vlak([(x-5, 1248), (x, 1241.6), (x+5, 1248)], 4.4, -2, HOUT); g.vlak((x-7, 1219, x+7, 1240), .4, 5, HOUT)
    for a, e in ((319, 362), (380, 420), (438, 478), (712, 760), (777, 822)):
        c = (a+e)/2; g.vlak((c-1.3, 1220, c+1.3, 1287), .4, 4, HOUT); g.vlak((a, 1239, e, 1241.6), .2, 4, HOUT); [loodruit(g, v, -1, 'k') for v in (box(a, 1220, c-1.3, 1239), box(c+1.3, 1220, e, 1239), box(a, 1241.6, c-1.3, 1287), box(c+1.3, 1241.6, e, 1287))]
    for x in (371, 429, 768.5): g.vlak((x-8, 1249, x+8, 1288), .4, 5, HOUT)
    g.vlak((317, 1287, 478, 1291), 1.4, 5, HOUT); g.vlak((712, 1287, 826, 1291), 1.4, 5, HOUT)
    for a, e in ((498, 535), (551, 589), (605, 641), (657, 694)): loodruit(g, box(a, 1220, e, 1251), -1, 'r')
    uitbouw_6(g, 317, 474, [(332, 367), (379, 414), (425, 460)], (303, 490, 340, 455)); uitbouw_6(g, 712, 823, [(726, 763), (772, 810)], (700, 838, 741, 797))
    # de poort: stijlen, boog met gesneden rand, regel met rozetten en de zwikken
    c, a, b, Y = 594, 103, 118, 1386; g.vlak((478, 1251, 712, 1256.6), 3, 5, HOUT)
    P = box(480, 1256, 709, 1446).difference(Polygon([(c-a, 1500), *ell(c, Y, a, b, 180, 0), (c+a, 1500)])); g.vlak(P, 0, 18, HOUT); g.lijst([(c+s*0+x, y) for s in (1,) for x, y in [(-a, 1446), *[(x-c, y) for x, y in ell(c, Y, a, b, 180, 0)], (a, 1446)]][::-1], 'k3+3 r2 k2-2', 0, 0, HOUT)
    g.vlak((524, 1257, 666, 1267), 3, 2, HOUT); [g.vlak((529+i*8.6, 1258.4, 535+i*8.6, 1265.6), 4.6, 0, HOUT) for i in range(16)]
    for x in (519.5, 672): g.knop(x, 1263, 8, 'k2+3 r2 k2-2', 2, HOUT); rozet_(g, x, 1263, 5, 5, 2.4, 1.6, cel=.4)
    rug = LineString(ell(c, Y, a+9, b+9, 180, 0, 60)); n = 24
    for i in range(n):
        x, y = rug.interpolate((i+.5)/n, normalized=True).coords[0]; t = richting(*(rug.interpolate(q/n, normalized=True).coords[0] for q in (i, i+1)))
        if y > 1270: bloemblad(g, x, y, 15, 7.4, t, 3, 0, .6, HOUT); bloemblad(g, x, y, 9, 5.4, t+58, 2.6, 0, .6, HOUT); bloemblad(g, x, y, 9, 5.4, t-58, 2.6, 0, .6, HOUT)
    for s in (1, -1):
        g.vlak(lat((c+s*92, 1272), (c+s*112, 1290), 4), 1.6, 0, HOUT); x = c+s*111; hals(g, x, 6, [(6, 1446), (6, 1438), (3.4, 1434), (5.6, 1424), (4, 1414), (3, 1410), (5.4, 1400), (6, 1390), (3.4, 1384), (6, 1380), (6, 1376), (3.2, 1372), (4.8, 1362), (3.6, 1352), (5.6, 1346), (5.6, 1340)], HOUT)
        g.blokken(tuple(sorted((c+s*98, c+s*118)))[:1]+(1446,)+tuple(sorted((c+s*98, c+s*118)))[1:]+(1471,), 1, 40, (), 12, 1, N, 20)
    g.blokken((296, 1446, 476, 1471), 1, 60, (), 40, 1.4, N, 46); g.blokken((712, 1446, 849, 1471), 1, 46, (), 40, 1.4, N, 46); g.vlak((294, 1443, 478, 1447), 42, 2, N); g.vlak((710, 1443, 851, 1447), 42, 2, N)
    # de doorgang met keperverband op de zijmuren en een tweede boog
    for x, s in ((493, 1), (695, -1)):
        zij_(g, x, s, lambda h: (stukjes_6(h, box(18, 1340, 118, 1412)), h.vlak((18, 1412, 120, 1418), 1.4, 6, N), h.baksteen((18, 1418, 120, 1436), 4, 13, (), 0, .9, BAK, 6), h.vlak((18, 1436, 120, 1471), 1, 6, N), h.vlak((18, 1267, 120, 1340), 0, 6, WIT), h.vlak((120, 1267, D6-1, 1471), 0, 6, WIT)))
    for i in range(9): ligt_(g, 490, 698, -18-i*32, -11-i*32, 1262, 1270)
    g.vlak((486, 1258, 702, 1262), -6, D6-6, HOUT); boog2 = Polygon([(540, 1471), (540, 1360), *ell(595, 1360, 55, 48, 180, 0), (650, 1471)]); g.vlak(box(493, 1268, 695, 1471).difference(boog2), -120, 134, WIT); g.boogstenen(595, 1360, 55, 66, 17, -118.6, voeg=1, mat=BAK, diep=122, ry=48/55); [g.vlak(v, -118.6, 122, N) for v in ((538, 1446, 545, 1471), (646, 1446, 652, 1471))]
    g.vlak((480, 1471, 712, 1475), 44, D6, N); g.vlak((290, 1471, 853, 1478), 43, D6, N)
    for s, x, y in ((-1, 300, 1232), (1, 843, 1240)): lantaarn_6(g, x, y, s)


def stukjes_6(h, v):
    """Keperverband op een muur: liggende rijen steentjes, om en om naar links en rechts."""
    x0, y0, x1, y1 = v.bounds; n = 6; b = (x1-x0)/n
    for i in range(n): visgraat(h, None, 0, 4.4, 12, 42 if i % 2 else -42, (), 6, BAK, .9, box(x0+i*b+.2, y0, x0+(i+1)*b-.2, y1))


# --- Fig. 7: de doorsnede van hetzelfde huis, op kleinere schaal -------------------------------
def fig_7(g):
    y0, y1, W = 208, 473, 128; diep = lambda y: max(0, min(W, W*(y-y0)/(y1-y0)))
    # het achterste dakschild met sporen, windschoor en pannen
    for (a, e, x) in ((208, 380, 859), (380, 427, 870), (427, 473, 878)): pandak(g, [(x, -diep(a)-6, a), (1050, -diep(a)-6, a), (1050, -diep(e)-6, e), (x, -diep(e)-6, e)], 6, 8, 2, buiten=(0, -1, 1))
    for x in (913, 941, 969, 997, 1025): balk(g, x-2.2, x+2.2, [(-diep(210)-.4, 210), (-diep(210)-5, 208), (-W-5, 473), (-W-.4, 475)], HOUT)
    stok(g, (866, -diep(253)+2, 253), (985, -diep(427)+2, 427), 2.4, mat=HOUT); ligt_(g, 862, 1050, -5, .4, 207, 210.6); g.vlak((862, 207, 1050, 210.6), 1, -.2, KOPS)
    hals(g, 865, -2.4, [(4, 209), (2.6, 194), (1.2, 180), (2.4, 178), (1.6, 174), (.7, 172), (.7, 150)], STAAL); g.vlak([(860, 161), (877, 161), (873, 166), (862, 166)], -2, 2.8, STAAL)
    # schoorsteen
    g.baksteen((1000, 210, 1008, 339), 32, 6, (), -14, .5, BAK, 26); g.vlak((1000, 202, 1008, 210), -14, 26, BAK); g.vlak((997, 193.6, 1011, 197), -10, 30, N); g.vlak((999, 197, 1009, 202.6), -12, 28, BAK)
    # voorgevel, per verdieping verder terug, van opzij gezien en aan het snijvlak
    L = ((208, 380, 861, 5), (380, 427, 872, 5), (427, 473, 880, 5), (473, 521, 888, 4.6), (521, 586, 897, 5), (586, 698, 906, 5))
    for i, (a, e, x, d) in enumerate(L):
        A, E = diep(a), diep(e)
        if not i: zij_(g, x, -1, lambda h, E=E, a=a, e=e, d=d: (h.vlak([(0, a), (E, e), (0, e)], -1.4, d, HOUT), leien(h, Polygon([(0, a+2), (E, e), (0, e)]), 3.4, 8, 'rond', PAN)))
        else:
            zij_(g, x, -1, lambda h, A=A, E=E, a=a, e=e, d=d: (h.vlak([(0, a), (A, a), (E, e), (0, e)], -1, d-1, WIT), [h.vlak(v, 0, d, HOUT) for v in ((0, a, A, a+4), (0, a+(e-a)*.5, (A+E)/2, a+(e-a)*.5+2.4), (0, e-4, E, e))], [h.vlak((t-2, a+3, t+2, e-3), .2, d, HOUT) for t in range(8, int(A)-1, 21)], [h.vlak(box(t+2.4, a+5, t+18.6, a+(e-a)*.5), .4, d-1.4, GLAS) for t in range(8, int(A)-20, 21)] if i < 5 else None, [kopklos(h, t, 4.2, 0, 9, a+.6, a+5, a+5.4, a+14, 0) for t in range(8, int(A)-1, 21)]))
        g.vlak((x-.4, a, x+d, a+4), .8, 6, KOPS); g.vlak((x-.4, e-4, x+d+.4, e), .8, 6, KOPS)
        if i: m = a+(e-a)*.5; g.vlak((x+.2, m, x+d-.2, m+3), .8, 6, KOPS); g.vlak((x+.6, m+3, x+d-.6, e-4), .4, 4, BAK) if i < 5 else None; g.vlak((x+1.6, a+4, x+2.6, m), .3, 4, GLAS)
        if i: P = [(L[i-1][2], a+1), (x+6, a+1), (x+6, a+5), (x, a+7), (x-.4, a+15), *[(x-1-(x-L[i-1][2]-1)*(1-math.cos(t)), a+15-10*math.sin(t)) for t in (math.pi/2*j/5 for j in range(1, 6))]]; g.vlak(P, .2, 5, HOUT)
    # vloeren met hun balken
    for i, y in enumerate((380, 427, 473, 521, 586)):
        x = L[i][2]; w = diep(y); g.vlak((x, y-2, 1050, y+1), .5, w, HOUT); g.vlak((x+12, y+5.4, 1046, y+9), -7, 11, HOUT)
        for q in (912, 940, 969, 997, 1025) if i < 4 else (912, 940, 955, 970, 984, 999, 1010, 1025): g.vlak((q-2.6, y+1, q+2.6, y+6.4), .9, w, HOUT); g.vlak((q-2.4, y+1.2, q+2.4, y+6.2), 1.3, 0, KOPS)
    g.vlak((866, 336, 1044, 341), -3, 8, HOUT); [g.vlak((q-2.6, 332, q+2.6, 338), 1, diep(335), KOPS) for q in (912, 940, 969, 997)]
    # stijlen, karbelen en gordingen
    for x, a, e in ((940.4, 341, 586), (997.4, 341, 521), (939, 592, 698), (1010, 521, 586)): g.vlak((x-2.4, a, x+2.4, e), -2, 7, HOUT)
    for x, s, y in ((943, 1, 341), (995, -1, 341), (1000, 1, 341), (943, 1, 388), (995, -1, 388), (943, 1, 436), (995, -1, 438), (995, -1, 482), (1000, 1, 482), (891.6, 1, 479), (866, 1, 341)): g.vlak(lat((x, y+15), (x+s*15, y), 2.6), -2.4, 6.4, HOUT)
    for y in (386, 434, 480): g.vlak((938, y, 1046, y+3), -2.8, 7, HOUT)
    # onderste verdieping: deuropening, lambrizering, uitbouw
    g.vlak((911, 590, 1040, 698), -W, W+5, WIT); g.vlak((911, 640, 938, 644), -4, 9, HOUT); g.vlak((911, 625, 938, 630), -4, 9, HOUT); [g.vlak((x, 644, x+2.4, 698), -4, 9, HOUT) for x in (912, 935)]; g.vlak((914, 646, 935, 698), -30, 33, HOUT)
    g.vlak((941, 626, 1040, 698), -44, 48, HOUT); g.vlak((941, 626, 1042, 629), -40, 44, HOUT); [g.zet(HOUT, 9, 943+i*4, round(g.H-630.6, 1), [1.3, 1.3, 1.3, 43.6, 1.6]) for i in range(24)]
    for y in (633, 640.6, 673.4, 681): g.vlak((941, y-1, 1040, y+1.2), -42, 46, HOUT)
    for x in (954, 969.6, 984.6, 999.6, 1014.6, 1030): g.vlak((x-1.8, 633, x+1.8, 681), -42.6, 46, HOUT)
    g.vlak((893, 640, 906, 690), -10, 56, HOUT, [box(896, 646, 904, 680)]); g.vlak((895, 645, 905, 681), -13, 54, GLAS); g.vlak((890.6, 632, 907, 640), -8, 58, HOUT); pandak(g, [(906, -7, 620), (906, -60, 620), (887.6, -60, 632), (887.6, -7, 632)], 5, 5, 1.6, buiten=(-1, 0, 1)); g.vlak([(906, 620.6), (906, 632), (888.6, 632)], -7.4, 58, HOUT); g.vlak((890, 688, 906, 698), -7, 60, N)
    g.vlak((841, 697, 1024, 700), 1, W, N)
    # kelder: gemetselde voet, gewelf en grond
    s = Polygon([(925, 745), *ell(965.6, 748, 40.6, 34, 180, 0), (1006, 745), (1006, 752), (925, 752)]); boog = Polygon([(919, 752), *ell(965.6, 748, 46.6, 40, 180, 0), (1012, 752)]).difference(s); voet = unary_union([box(902, 700, 918, 716), Polygon([(902, 712), (940, 712), (925, 740), (927, 788), (900, 788)]), Polygon([(990, 716), (1008, 716), (1008, 704), (1019, 704), (1019, 716), (1036, 716), (1041, 719), (1030, 728), (1022, 744), (1022, 788), (1006, 788)])]).buffer(0).difference(unary_union([s, boog]))
    for p in delen(voet): stenen_in(g, p, 4.6, 12, 1, 40, BAK, .5, 700)
    g.boogstenen(965.6, 748, 40.8, 46.4, 34, 1, voeg=.6, mat=BAK, diep=40, ry=34/40.6); g.vlak(s, -38, 41, WIT); g.vlak((925, 748.6, 1008, 752.6), 1.4, 40, N); g.vlak((918, 704, 1008, 707), -1, 40, HOUT); g.vlak((920, 707, 1006, 718), -30, 40, GROND)
    for P in ([(850, 700), (902, 700), (900, 788), (893, 792), (884, 752), (876, 728), (858, 718)], [(927, 752.6), (1006, 752.6), (1006, 788), (996, 797), (988, 764), (950, 768), (936, 790), (927, 788)], [(1022, 756), (1052, 756), (1040, 778), (1030, 797), (1022, 790)]): g.vlak(P, -2, 38, GROND)
    g.vlak((1022, 752, 1052, 756), 1, 40, N)


@blad(B_187, 'Vakwerkhuis met een poort', (-24, 10), 1601)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7): f(g)
