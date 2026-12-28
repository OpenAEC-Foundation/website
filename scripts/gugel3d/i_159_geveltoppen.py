"""Gugel, plaat IV.21: geveltoppen. Zes houten topgevels met hun overstekende kap, twee zijaanzichten en de voet van een spant."""
from i_59_verschillende_vloeren import *

B_159 = '193L'


# --- Bouwdoos voor houten huizen ------------------------------------------------------------
def lat(A, B, b): return LineString([A, B]).buffer(b/2, cap_style=2)
def ell(c, y, a, b, a0=0., a1=180., n=36): return [(c+a*math.cos(t), y-b*math.sin(t)) for t in (math.radians(a0+(a1-a0)*i/n) for i in range(n+1))]
def om_as(c, P): return Polygon([*[(c-x, y) for x, y in P], *[(c+x, y) for x, y in P[::-1]]]).buffer(0)


def boogband(c, y, a, b, t, onder=0., n=36):
    """Een halve ovale band, `t` breed binnen de straal a (breed) en b (hoog); de benen lopen `onder` recht door."""
    f = lambda a, b: Polygon([(c+a, y+onder), *ell(c, y, a, b, n=n), (c-a, y+onder)]); return f(a, b).difference(f(a-t, b-t).union(box(c-a+t, y, c+a-t, y+onder+1)))


def spitsboog(x0, x1, onder, geb, top):
    """Een opening met een spitse of tudorachtige boog."""
    c = (x0+x1)/2; h = geb-top; w = c-x0; P = [(x0+w*(1-math.cos(t)), geb-h*math.sin(t)**.85) for t in (math.pi/2*i/9 for i in range(10))]; return Polygon([(x0, onder), *P, *[(2*c-x, y) for x, y in P[::-1][1:]], (x1, onder)])


def daklijn(c, L): return [*[(c-x, y) for x, y in L[::-1]], *[(c+x, y) for x, y in L[1:]]]


def onder_dak(c, L, a=0., eind=1):
    """Alles onder de daklijn, `a` haaks daaronder; L = [(halve breedte, y), ...] van de nok naar de voet."""
    (x0, y0), (x1, y1) = L[-2:]; l = math.hypot(x1-x0, y1-y0); k = (abs(a)*4+20)/l; V = [*L[:-1], (x1+(x1-x0)*k, y1+(y1-y0)*k)]; p = LineString(daklijn(c, V)); q = p if not a else p.offset_curve(a, join_style=2, mitre_limit=20)
    C = sorted(q.coords); v = Polygon([*C, (C[-1][0], 9e3), (C[0][0], 9e3)]).buffer(0); return v.intersection(box(c-x1, -9e3, c+x1, 9e3)) if eind else v


def strook_dak(c, L, a, b, voet=None):
    """De strook langs de daklijn tussen de afstanden a en b, zoals een windveer; onder loodrecht op de helling afgesneden."""
    v = onder_dak(c, L, a, 0).difference(onder_dak(c, L, b, 0)); (x0, y0), (x1, y1) = L[-2:]; l = math.hypot(x1-x0, y1-y0); n = ((x1-x0)/l, (y1-y0)/l); e = voet or 0.; X, Y = x1+n[0]*e, y1+n[1]*e
    for s in (1, -1): v = v.difference(Polygon([(c+s*(X-n[1]*400), Y+n[0]*400), (c+s*(X+n[1]*400), Y-n[0]*400), (c+s*(X+n[1]*400+n[0]*400), Y-n[0]*400+n[1]*400), (c+s*(X-n[1]*400+n[0]*400), Y+n[0]*400+n[1]*400)]))
    return v


def dak_(g, c, L, u, d, dek=(5, 5, 'recht'), dik=2.4, mat=HOUT, nok=LOOD, r=1.6):
    """Een zadeldak haaks op de gevel: van `u` voor tot `d` achter het muurvlak, beschot met leien en een loden nok."""
    zadel(g, c, L, u, -d, dik, mat, dek); a, e = L[0], L[1]; k = (e[1]-a[1])/(e[0]-a[0]); n = math.hypot(1, k)
    if nok is not None: P = [(0, -2.2*n), (r*2/n*1.6, -2.2*n+r*2*k/n*1.6), (r*2/n*1.6-1.2, -1.2*n+r*2*k/n*1.6), (0, -1.2*n), (-r*2/n*1.6+1.2, -1.2*n+r*2*k/n*1.6), (-r*2/n*1.6, -2.2*n+r*2*k/n*1.6)]; g.vlak([(c+x, a[1]+y) for x, y in P], u+.6, d+.6, nok)


def zij_(g, X, kant, doe):
    """Teken `doe` op de zijgevel op x = X: de x van het blad is de afstand achter het muurvlak; kant -1 is links, 1 rechts."""
    zet_om(g, (0, -1, 0, X, 1, 0, 0, 0, 0, 0, 1, 0) if kant > 0 else (0, 1, 0, X, 1, 0, 0, 0, 0, 0, 1, 0), doe)


def zijden(g, x0, x1, doe):
    zij_(g, x0, -1, doe); zij_(g, x1, 1, doe)


def vakwand(h, x0, x1, y0, y1, n, b, regels=(), schoor=1, vul=WIT, u=0., d=5., terug_=1.2, mat=HOUT, boven=1, onder=1):
    """Eenvoudig vakwerk: onderligger, bovenligger, n+1 stijlen, regels op de hoogten `regels` en schoren in de eindvakken."""
    X = [x0+b/2+(x1-x0-b)*i/n for i in range(n+1)]; H_ = [y for y, k in ((y0+b/2, boven), (y1-b/2, onder)) if k]; hout_ = unary_union([box(x-b/2, y0, x+b/2, y1) for x in X]); h.vlak((x0+.4, y0, x1-.4, y1-.4), u-terug_, d-1, vul)
    for y in H_: h.vlak((x0, y-b/2, x1, y+b/2), u+.3, d, mat)
    a, e = y0+(b if boven else 0), y1-(b if onder else 0)
    for x in X: h.vlak((x-b/2, a, x+b/2, e), u, d, mat)
    for y in regels: [h.vlak((p+b/2, y-b/2, q-b/2, y+b/2), u-.2, d-.5, mat) for p, q in zip(X, X[1:])]
    if schoor and n:
        for p, q in ((X[0], X[1]), (X[-1], X[-2])): h.vlak(lat((p, e+b/2), (q, a-b/2), b*.85).intersection(box(min(p, q)+b/2, a, max(p, q)-b/2, e)), u-.4, d-.5, mat)


def planken(g, v, b, u, d, mat=HOUT, voeg=.5, x=None, liggend=0):
    """Losse planken van b breed over het vlak v, staand of liggend."""
    x0, y0, x1, y1 = v.bounds; a, e = (y0, y1) if liggend else (x0, x1); a = a if x is None else x-math.ceil((x-a)/b)*b; i = 0
    while a+i*b < e-.05:
        p, q = a+i*b, a+(i+1)*b
        for w in delen((box(x0-1, p+voeg/2, x1+1, q-voeg/2) if liggend else box(p+voeg/2, y0-1, q-voeg/2, y1+1)).intersection(v)): g.vlak(w, u, d, mat, klein=.6)
        i += 1
    g.vlak(v.buffer(-.4, join_style=2), u-.6, d-.4, mat)


def kr(g, x0, x1, y, leden_, u, d, mat=HOUT):
    """Een lijstje om een stijl of blok dat al voor de muur staat: de leden komen aan drie kanten even ver naar buiten."""
    return g.kroon(x0, x1, y, leden_, u, diep=d, mat=mat, links=2, rechts=2)


def sluit(g, c, L, x0, x1, y1, D, mat=WIT):
    """De achterkant waar het huis is afgesneden: een wand onder het dak met een vakwerkspant erin."""
    S = onder_dak(c, L, 3.4).intersection(box(x0, -9e3, x1, y1)); g.vlak(S, 3-D, D-.4, mat); b = 6; q = b/2; top = S.bounds[1]
    yb = S.intersection(LineString([(x0+.5, -9e3), (x0+.5, 9e3)])).bounds[1]+3; ym = (top+yb)/2+4; yr = (yb+b+y1-b)/2; N = S.buffer(-b, join_style=2)
    def h_(v, uit=1.2):
        for d in delen(v): g.vlak(d, 2-D, D+uit, HOUT)
    for a, e in ((-9e3, c), (c, 9e3)): h_(S.difference(N).intersection(box(a, -9e3, e, yb)))
    h_(box(x0, yb, x1, yb+b), 1.5); h_(box(x0, y1-b, x1, y1), 1.5); h_(N.intersection(box(c-q, -9e3, c+q, yb))); X = [x0+q+(x1-x0-b)*i/4 for i in range(5)]
    for a, e in ((-9e3, c-q), (c+q, 9e3)): h_(N.intersection(box(a, ym-q, e, ym+q)), .9)
    for s in (-1, 1): x = c+s*(x1-x0)/4; h_(N.intersection(box(x-q, ym+q, x+q, yb)))
    for x in X: h_(box(x-q, yb+b, x+q, y1-b))
    for i, (a, e) in enumerate(zip(X, X[1:])):
        h_(box(a+q, yr-q, e-q, yr+q), .9)
        if i in (0, 3): A, B = ((a, y1-b), (e, yb+b)) if i == 0 else ((e, y1-b), (a, yb+b)); h_(lat(A, B, b*.85).intersection(box(a+q, yb+b, e-q, y1-b)), .6)


def dwarsklos(g, x, b, P, mat=HOUT):
    """Een klos of karbeel haaks op de gevel, met het zijaanzicht P = [(uit, y), ...]."""
    balk(g, x-b/2, x+b/2, P, mat)


def karbeel(g, x, b, u0, u1, y0, y1, t, mat=HOUT):
    """Een kwartronde schoor haaks op de gevel: van de muur (u0, y1) naar buiten (u1, y0), t dik."""
    a, h = u1-u0, y1-y0; f = lambda k, n=10: [(u1-(a-k)*math.cos(w), y1-(h-k)*math.sin(w)) for w in (math.pi/2*i/n for i in range(n+1))]; dwarsklos(g, x, b, [*[(u0+(u-u0), y) for u, y in f(0)], *f(t)[::-1]], mat)


def hogel(g, x, y, r, s, u, mat=HOUT):
    """Een gekrulde hogel op de windveer: de steel komt van de daklijn, de krul draait naar de voet terug; s = -1 links, 1 rechts."""
    steel(g, [(x-s*r*1.1, y+r*1.1), (x-s*r*.7, y-r*.2), *[(x+s*r*.72*math.cos(t), y-r*.72*math.sin(t)) for t in (math.radians(160-26*i) for i in range(10))]], r*.34, r*.16, u, 1.3, mat); bol(g, x, y+r*.1, r*.6, r*.34, hoog=r*.8, uit=u, mat=mat)


def openpaneel(g, v, u, d, rand, werk, mat=HOUT):
    """Een doorbroken vulling: een lijst langs de rand van v en daarbinnen het snijwerk dat `werk()` maakt."""
    v = max(delen(v), key=lambda q: q.area); g.vlak(v.difference(v.buffer(-rand, join_style=2)), u, d, mat, klein=.5); werk()


# --- Fig. 1 en 3: een balkon onder een houten topgevel ---------------------------------------
L_1 = [(0, 179.5), (45.5, 254), (71, 283.5)]
C_1 = 234.5


def huis_1(g, D):
    c = C_1; U = 30; binnen = onder_dak(c, L_1, 2.6)
    dak_(g, c, L_1, U+3, D, (6.2, 5.2, 'recht'), 2.4); g.vlak(strook_dak(c, L_1, 1.4, 6), U+2, -U+1.4, HOUT); hals(g, c, U, [(5, 181), (3.6, 172), (3, 160), (5.6, 157), (6.2, 155), (3.2, 152.6), (2, 146), (1.5, 137)], HOUT)
    # het scherm in de voorkant van de kap
    knip = lambda v: v.intersection(onder_dak(c, L_1, 5.6)); boog_ = boogband(c, 285, 47.5, 56.5, 4.2); g.vlak(knip(boog_), U-.6, 5-U, HOUT); g.vlak(knip(box(c-60, 226, c+60, 230.6)), U, 5-U, HOUT); g.vlak((c-3, 186, c+3, 226), U+.3, 5-U, HOUT)
    beide(g, c, lambda: [g.vlak(knip(box(c-60, 285, c-43, 290)), U, 5-U, HOUT), g.vlak(knip(lat((c-3, 224), (c-17, 209), 2.4)), U-.4, 6-U, HOUT), g.vlak(knip(Polygon([(c-60, 285), (c-60, 262), (c-45, 262), (c-47.5, 285)])), U-1.4, 3.4-U, HOUT)])
    # balkon: stijlen met karbelen, leuning van gezaagde planken, vloer op balken
    def stijl_(x):
        g.vlak((x-3.6, 312, x+3.6, 372), U, 7-U, HOUT); g.vlak((x-4.6, 306, x+4.6, 312), U+1, 8-U, HOUT); g.vlak((x-3.6, 290, x+3.6, 306), U, 7-U, HOUT); karbeel(g, x, 3.6, 0, U-7, 296, 322, 4)
    for s in (-1, 1):
        x = c+s*51; stijl_(x); m = lambda v, s=s: c+s*(v-c); g.vlak([(m(276), 290), (m(281), 290), (m(281), 306), (m(279), 306)], U-.6, 6-U, HOUT); g.vlak([(m(288), 312), (m(289), 290), (m(296), 290)], U-.6, 6-U, HOUT)
        for a in (0, 1): balk(g, x-3 if s < 0 else x-1, x+1 if s < 0 else x+3, [(-1, 341+a*26), (U-6, 341+a*26), (U-6, 346+a*26), (-1, 346+a*26)], HOUT)
        zij_(g, x+s*1.4, s, lambda h: [h.vlak(plank_1(-U+7+i*5.6), 0, 1.8, HOUT) for i in range(4)])
    g.vlak((c-58, 341, c+58, 345.6), U+2, 6-U, HOUT); g.vlak((c-55, 366, c+55, 370.4), U+.6, 5-U, HOUT)
    for i in range(17): g.vlak(plank_1(c-47.6+i*5.6), U-1, 3-U, HOUT)
    ligt_(g, c-56, c+56, -2, U+1.6, 370.6, 374); g.vlak((c-55, 374, c+55, 381), U, 7-U, HOUT)
    for x in (184, 210.5, 260.5, 285.5): balk(g, x-3.2, x+3.2, [(-3, 374), (U-7, 374), (U-7, 381), (-3, 381)], HOUT); karbeel(g, x, 4, 0, U-3, 381, 407, 5); g.vlak((x-3.4, 381, x+3.4, 419), 1.2, 6, HOUT)
    # de gevel achter het balkon
    muur = binnen.intersection(box(180, 0, 289, 419)); vensters = [box(209, 243, 231, 266), box(238, 243, 260, 266), box(209, 312, 230, 342), box(237.5, 312, 259, 342)]; bekl = muur.intersection(box(0, 0, 999, 370)).difference(unary_union(vensters)); planken(g, bekl.intersection(box(0, 0, 208, 999)), 5, 0, 5, x=208); planken(g, bekl.intersection(box(261.5, 0, 999, 999)), 5, 0, 5, x=261.5, liggend=0)
    g.vlak(muur.intersection(box(208, 0, 261.5, 370)), -1, 5, WIT, vensters); g.vlak(muur.intersection(box(0, 370, 999, 999)), 0, 6, WIT)
    for v in vensters: g.raam(v, 2, 2, 2, -1, HOUT, 1)
    for x in (208, 234.5, 261.5): g.vlak((x-2.6, 243, x+2.6, 370), 1, 4, HOUT)
    for y, h in ((241, 4), (267.6, 4), (287, 5), (310, 5)): g.vlak((205.4, y-h/2, 264.1, y+h/2), 1.6, 4, HOUT)
    # zijgevels met muurplaat
    zijden(g, 180, 289, lambda h: [vakwand(h, 0, D, 285, 419, 1 if D < 50 else 3, 6, (337, 372), 0, WIT, 0, 4), h.vlak((-U-1, 285, D, 291), 1.5, 5, HOUT)]); sluit(g, c, L_1, 182, 287, 419, D)


def plank_1(x, y0=345.6, y1=366.):
    """Een uitgezaagde plank van de balkonleuning."""
    h = y1-y0; return Polygon([(x-2.6, y0), (x+2.6, y0), (x+2.6, y0+h*.2), (x+1.2, y0+h*.32), (x+2.6, y0+h*.46), (x+2.6, y0+h*.7), (x+1.3, y0+h*.8), (x+2.6, y1), (x-2.6, y1), (x-1.3, y0+h*.8), (x-2.6, y0+h*.7), (x-2.6, y0+h*.46), (x-1.2, y0+h*.32), (x-2.6, y0+h*.2)])


def ligt_(g, x0, x1, u0, u1, y0, y1, mat=HOUT): balk(g, x0, x1, [(u0, y0), (u1, y0), (u1, y1), (u0, y1)], mat)


def fig_1(g): huis_1(g, 80)


def fig_3(g): zet_om(g, (0, -1, 0, 924, 1, 0, 0, -182, 0, 0, 1, -529), lambda h: huis_1(h, 31))


# --- Fig. 2: een erker met een zadeldak ------------------------------------------------------
def fig_2(g):
    c = 147.5; L = [(0, 433), (45, 501), (63.5, 521)]; D, U = 80, 12; k = lambda v, a=4.6: v.intersection(onder_dak(c, L, a))
    dak_(g, c, L, U+3, D, (6.2, 5.2, 'recht'), 2.4); g.vlak(strook_dak(c, L, 1.4, 5.2), U+2, 2-U, HOUT)
    hals(g, c, U, [(4.4, 436), (3, 425), (2.6, 414), (6, 411.6), (6.4, 409.6), (2.4, 407), (1.7, 402)], LOOD); hals(g, c, U, [(1.7, 402), (7, 399), (8, 395), (6.6, 391), (1.8, 388), (1.8, 382), (5, 379), (5, 376.6), (1.4, 374), (1.4, 371), (3.6, 369.6), (0, 366)], STAAL)
    g.vlak(k(box(0, 464, 999, 468.6)), U, 4-U, HOUT); g.vlak((c-2.4, 440, c+2.4, 464), U+.2, 4-U, HOUT); g.vlak(k(boogband(c, 529, 45, 61, 3.8)), U-.5, 4-U, HOUT)
    v = k(box(95, 440, 200, 527), 2); planken(g, v, 6.4, 0, 4, x=c)
    for i in range(16): x = 97+i*6.4; g.vlak([(x-2.7, 522), (x+2.7, 522), (x+2.7, 526), (x, 530), (x-2.7, 526)], 1.6, 0, HOUT)
    beide(g, c, lambda: [g.vlak(k(Polygon([(80, 517), (108, 517), (103, 527), (86, 526)]), 3), U, 4-U, HOUT), balk(g, 94, 103, [(-1, 526), (U-1, 526), (U-1, 531), (3, 536), (-1, 536)], HOUT)])
    g.vlak((94, 527, 201, 534), 1.2, 6, HOUT)
    openingen_ = [spitsboog(a, a+18.4, 581, 545, 538) for a in (104.6, 125.2, 151.6, 172.2)]; g.vlak((95, 534, 200, 583), 0, 6, HOUT, openingen_)
    for a in (104.6, 125.2, 151.6, 172.2): g.vlak((a-.4, 555, a+18.8, 558.4), -.8, 4, HOUT); g.vlak((a-.4, 537, a+18.8, 581.4), -3.4, 4.2, GLAS); g.vlak((a+8.6, 558, a+9.8, 581), -2, 4, HOUT)
    for x in (99.6, c, 195.4): g.vlak((x-4.6, 534, x+4.6, 606), 1.6, 6, HOUT)
    g.vlak((95, 581.6, 200, 587.6), 2.4, 6, HOUT); g.vlak((96, 587, 199, 605), -1.4, 5, WIT)
    for a, e in ((104.2, 142.9), (152.1, 190.8)): m = (a+e)/2; [g.vlak(lat(A, B, 4).intersection(box(a, 587.6, e, 604.6)), .4, 5, HOUT) for A, B in (((a, 604.6), (m, 587.6)), ((m, 587.6), (e, 604.6)), ((a, 587.6), (a+9, 604.6)), ((e, 587.6), (e-9, 604.6)))]
    # vloerbalken op overstekende balkkoppen
    ligt_(g, 91, 204, -D, 4, 604.6, 611.4); beide(g, c, lambda: g.vlak([(95, 594), (95, 604.6), (88.6, 604.6)], 3, 3, HOUT)); g.vlak((97, 611.4, 198, 620), -12, 18, HOUT); g.vlak((96, 620, 199, 625.6), -8, 18, HOUT)
    for x in (99.6, c, 195.4): balk(g, x-3.4, x+3.4, [(-16, 611.4), (3, 611.4), (3, 615), (-2, 620), (-16, 620)], HOUT); g.vlak((x-4, 620, x+4, 642), -8, 16, HOUT); karbeel(g, x, 4, -8, 0, 620, 636, 3)
    zijden(g, 95, 200, lambda h: vakwand(h, 0, D, 522, 606, 3, 7, (558, 585), 1, WIT, 0, 4)); zijden(g, 99, 196, lambda h: vakwand(h, 10, D, 611.4, 642, 3, 6, (), 0, WIT, 0, 4)); sluit(g, c, L, 97, 198, 642, D)


# --- Fig. 5 en 6: een gevel met een erker onder de kap ---------------------------------------
C_6 = 538.5
L_6 = [(0, 729), (122, 894), (149, 918.5)]


def huis_6(g, D):
    c = C_6; U = 51; T = [(0, 729), (52, 799.3)]; k = lambda v, a=3: v.intersection(onder_dak(c, L_6, a)); W = 16
    dak_(g, c, L_6, U, D, (8, 6.6, 'recht'), 2.6); dak_(g, c, T, 76, -U, (8, 6.6, 'recht'), 2.6); hals(g, c, 72, [(6, 733), (3.6, 724), (2.6, 712), (6.4, 708), (7, 705), (2.6, 701), (1.8, 696), (1.3, 684)], LOOD)
    g.vlak(strook_dak(c, T, 2, 7.6, -1), 75, -70, HOUT); lk = strook_dak(c, L_6, 2, 7.6); g.vlak(lk, U-1, 4-U, HOUT)
    # de kap boven het balkon: een boog op een regel, gedragen door de stijlen van de erker
    kt = lambda v, a=7: v.intersection(onder_dak(c, T, a)); g.vlak(kt(boogband(c, 800, 43, 44, 4.4)), 73.6, -69, HOUT); g.vlak(kt(box(400, 797.6, 700, 804.6), 4), 74, -68, HOUT); g.vlak(kt(box(c-2, 740, c+2, 760)), 74, -69.4, HOUT)
    for x in (499, 577): balk(g, x-3.4, x+3.4, [(W-1, 797.6), (68, 797.6), (68, 804.6), (W-1, 804.6)], HOUT); karbeel(g, x, 4.4, 45.6, 68, 804.6, 826, 4.4)
    # topgevel: vakwerk met een uitgebouwd middendeel
    g.vlak(k(box(405, 740, 673, 924), 2.6), W-1.4, 4-W, WIT, [box(500, 800, 577, 886)])
    beide(g, c, lambda: [g.vlak(k(lat(A, B, 6)).intersection(box(405, 700, 495.4, 921)), W-u, 4-W, HOUT) for A, B, u in (((448, 926), (503, 842), 0), ((493, 926), (448, 860), .6))])
    bo = Polygon([(500, 806), (497, 806), *[(x, y) for x, y in ell(500, 926, 68, 116, 90, 180)], (438, 926), *ell(500, 926, 62, 110, 180, 90)]).buffer(0)
    beide(g, c, lambda: (g.vlak(k(bo, 5), 47, -42, HOUT), balk(g, 440, 446, [(W, 915), (47, 915), (47, 921), (W, 921)], HOUT)))
    # middendeel: twee boogvensters boven een regel, daaronder twee openingen en een vak met schoren
    M = 45.6
    for x, y in ((499, 921), (c, 886), (577, 921)): g.vlak((x-3.8, 804.6, x+3.8, y), M+.6, 5-M, HOUT)
    for a, e in ((502.8, 534.7), (542.3, 573.2)):
        g.vlak((a, 804.6, e, 840), M-.4, 4-M, HOUT, [spitsboog(a+2.4, e-2.4, 840, 822, 808)]); g.vlak((a, 804, e, 840), M-22, 23-M, GLAS); g.vlak((a, 840, e, 890), M-22, 23-M, GLAS); g.raam((a, 846, e, 886), 2, 2, 2, M-20, HOUT, 1.2, None, dikte=2)
        for y in (806, 838): ligt_(g, a, e, M-24, M-20, y, y+3)
    for A, B, u in (((502, 922), (574, 892), .3), ((502, 892), (574, 922), .8)): g.vlak(lat(A, B, 5.4).intersection(box(502.8, 892, 573.2, 921)), M-u, 4-M, HOUT)
    g.vlak((502, 892, 574, 921), M-1.6, 4-M, WIT); g.vlak((492, 840, 583, 846), M+2.4, 5-M, HOUT); g.vlak((492, 886, 583, 892.6), M+2.4, 5-M, HOUT)
    ligt_(g, 495.6, 580.4, W, M, 842, 845); ligt_(g, 495.6, 580.4, W, M, 888, 891)
    zijden(g, 495.4, 581, lambda h: vakwand(h, 5-M, -W, 804, 921, 1, 5, (843, 889), 0, WIT, 0, 4))
    # de balklaag op karbelen
    g.vlak((400, 921, 677, 928), 48, 6-48, HOUT); g.vlak((403, 928, 674, 934.6), 46, 8-46, HOUT); ligt_(g, 405, 672, 0, 42, 921.6, 926); beide(g, c, lambda: g.vlak([(400, 921), (400, 928), (396, 934.6), (391, 921)], 47, -42, HOUT))
    for x in (408.6, 448, c, 626, 668.4): balk(g, x-4, x+4, [(-2, 927), (39, 927), (39, 934.6), (-2, 934.6)], HOUT)
    # onderste verdieping: uitgebouwde vensterbank met stijlen, daarachter de muur met een dubbel boogvenster
    for x in (447.5, 626): g.vlak((x-6, 934.6, x+6, 976), 35, -26, HOUT); karbeel(g, x, 6, 0, 26, 938, 972, 6)
    for x in (408.6, 668.4): g.vlak((x-3.8, 934.6, x+3.8, 1028), 2, 5, HOUT); karbeel(g, x, 5, 2, 39, 934.6, 974, 5)
    beide(g, c, lambda: g.vlak(lat((412, 968), (440, 938), 4), .7, 4, HOUT))
    bog = [spitsboog(511, 536.4, 976, 957, 942), spitsboog(541, 567, 976, 957, 942)]; g.vlak((405, 928, 672, 976), 0, 5, WIT, [box(504, 934, 573, 976)]); g.vlak((504, 934, 573, 976), 1, 5, HOUT, bog); g.vlak((505, 935, 572, 976), -3, 5, GLAS)
    for x in (455, 477, 501, 576, 600, 622): g.vlak((x-2.4, 947, x+2.4, 976), .8, 4, HOUT)
    g.vlak((452, 943, 502, 947.6), 1, 4, HOUT); g.vlak((575, 943, 624, 947.6), 1, 4, HOUT); g.vlak((405, 968, 442, 974), 1, 4, HOUT); g.vlak((632, 968, 672, 974), 1, 4, HOUT)
    ligt_(g, 412, 635, -1, 38, 976, 982.4); X = [457, 481, 503, c, 574, 598, 621]
    for x in X: g.vlak((x-3.4, 982.4, x+3.4, 1028), 35, -28, HOUT)
    for a, e in zip(X, X[1:]): g.raam((a+3.4, 982.4, e-3.4, 1026), 2 if e-a > 30 else 1, 2, 2, 32, HOUT, 1.2)
    ligt_(g, 453.6, 624.4, 0, 35, 1026, 1031); zijden(g, 453.6, 624.4, lambda h: vakwand(h, -28, -1, 982.4, 1028, 1, 5, (), 0, WIT, 0, 4)); g.vlak((405, 976, 672, 1028), 0, 5, WIT); beide(g, c, lambda: g.vlak(lat((448, 984), (424, 1026), 6), .8, 4, HOUT)); g.vlak((405, 1026, 672, 1031), 1, 5, HOUT)
    zijden(g, 405, 672, lambda h: (vakwand(h, 0, D, 921, 1031, 1 if D < 50 else 4, 7, (972,), 1, WIT, 0, 4), h.vlak((-46, 914, D, 921), 3, 5, HOUT))); sluit(g, c, L_6, 407, 670, 1031, D)


def fig_6(g): huis_6(g, 110)


def fig_5(g): zet_om(g, (0, 1, 0, 203.5, -1, 0, 0, 674, 0, 0, 1, 0), lambda h: huis_6(h, 27))


# --- Fig. 4: de voet van het spant van fig. 6 -------------------------------------------------
def fig_4(g):
    U = 0; zaag = lambda Q, d, u=0., **k: hout_4(g, Q, u, d)
    L = [(836, 164), (900, 262), (981, 322)]
    dak = Polygon([(830, 168), (840, 162), (902, 256), (982, 318), (979, 326), (962, 316), (897, 266)]); balk_vlak = Polygon([(830, 168), (840, 162), (902, 256), (982, 318), (979, 326), (897, 266)])
    g.vlak(balk_vlak, 12, 80, HOUT)
    for A, B in ((L[0], L[1]), (L[1], L[2])): dakvlak(g, [(A[0]+3.4, 13, A[1]-4), (B[0]+3.4, 13, B[1]-4), (B[0]+3.4, -80, B[1]-4), (A[0]+3.4, -80, A[1]-4)], 1.4, LOOD, (17, 15, 'recht'))
    # de spantbenen, stijlen en schoren, elk met zijn eigen diepte
    zaag([(801, 176), (822, 172), (936, 318), (936, 331), (905, 331)], 24, 4); zaag([(847, 200), (862, 214), (938, 318), (932, 318)], 20, 7)
    zaag([(828, 226), (842, 238), (850, 331), (828, 331)], 22, 0); zaag([(784, 184), (796, 180), (812, 331), (797, 331)], 26, 2)
    zaag([(752, 180), (763, 186), (780, 280), (779, 288), (784, 296), (781, 331), (770, 331), (772, 292), (776, 282)], 30, 6); zaag([(765, 186), (784, 184), (799, 331), (783, 331), (785, 296), (781, 280)], 18, -2)
    g.vlak([(766, 190), (830, 180), (905, 331), (782, 331)], -14, 20, WIT)
    # ligger en sleutelstuk, met de ronde schoren ingelaten
    B1 = pad('764,333 768,331 962,331 T-2:962,346 958,350 768,350 763,347 T3:763,356 770,358 790,359 868,359 868,347 935,347 962,347 966,352 958,358 935,358 868,358')
    boven = Polygon([(766, 331), (962, 331), (964, 338), (961, 346), (966, 350), (964, 356), (950, 358), (770, 358), (763, 354), (763, 347), (768, 344), (763, 338)]).buffer(-1.6).buffer(1.6)
    onder = Polygon([(780, 358), (956, 358), (960, 364), (957, 370), (961, 377), (784, 377), (780, 370), (784, 365)]).buffer(-1.4).buffer(1.4)
    zaag(boven, 38, 6); zaag(onder.difference(Polygon([(823, 378), (836, 362), (852, 352), (870, 366), (882, 378)])).buffer(0), 34, 2)
    zaag(Polygon(pad('820,377 A862,384,851,352,+ 868,358 A846,382,880,377,+ 866,377 A842,388,851,364,- A858,390,834,377,-')), 16, 3)
    zaag(Polygon(pad('925,377 A968,382,952,342,+ 962,346 A968,385,936,377,-')), 14, 9); zaag(Polygon(pad('935,377 A966,384,961,352,+ 966,356 A968,386,948,377,-')), 14, 6)
    for x, y in ((860, 340), (799, 340), (802, 292), (906, 296), (842, 212), (918, 314), (794, 250), (838, 290), (804, 314), (896, 280), (840, 322)): g.knop(x, y, 2, 'k1.2+1.4', 9 if y > 330 else 5 if x > 850 else 3, HOUT)
    # de korte en de lange stijl, met snijwerk
    zaag([(789, 377), (824, 377), (824, 446), (818, 440), (812, 432), (806, 437), (799, 431), (789, 434)], 30, 0)
    for y in (388, 400): g.kroon(789, 824, y+6, 'k3+3 r2 k3-3', 0, diep=28, mat=HOUT)
    zaag((880, 377, 920, 584), 34, 0)
    for y0, y1 in ((380, 390), (391, 403)): g.kroon(880, 920, y1, f'k{(y1-y0)/2}+4 k{(y1-y0)/2}-4', 0, diep=32, mat=HOUT)
    g.vlak((883, 408, 917, 552), .3, 0, HOUT, [box(886.5, 411.5, 913.5, 548.5)]); g.omlijst((886.5, 411.5, 913.5, 548.5), 'o3+2.4', 0, 1, HOUT)
    c = 900
    Y4 = [540, 516, 492, 468, 444, 422]; steel(g, vloei_([(c+(5.5 if i % 2 else -5.5), y) for i, y in enumerate(Y4)]), 2.6, 1.8, .4, 1.4, HOUT)
    for i, y in enumerate(Y4[:-1]):
        s = -1 if i % 2 else 1; krul(g, c+s*4.6, y-7, 8.4, s, 90 if s > 0 else 90, 1.5, .34, None, .4, HOUT); bloemblad(g, c-s*4, y-4, 15, 8, -s*38, 3.4, .4, 1, HOUT); bloemblad(g, c-s*5, y+4, 11, 7, -s*100, 3, .4, 1, HOUT); bloemblad(g, c+s*8, y+2, 9, 6, s*140, 2.6, .4, 1, HOUT)
    palmet(g, c, 424, 24, 12, 5, .4, HOUT, 0, 0)
    g.vlak((879, 552, 921, 556), 2, 32, HOUT)


def hout_4(g, Q, u, d):
    """Een stuk timmerhout met afgeschuinde kanten in de voorkant."""
    v = g.vorm(Q); w = v.buffer(-1.4, join_style=2); g.vlak(v, u-1.2, d-u, HOUT); [g.zet(HOUT, 0, round(-u, 1), round(-u+2, 1), rond(Polygon([(x, g.H-y) for x, y in p.exterior.coords]))) for p in delen(w)]


# --- Fig. 7: een gevel met een breed balkon en een gebroken dak ------------------------------
def fig_7(g):
    c = 796; L = [(0, 1076), (134, 1277), (187, 1307)]; U = 52; D = 120; k = lambda v, a=6.4: v.intersection(onder_dak(c, L, a))
    dak_(g, c, L, U+3, D, (8, 7, 'recht'), 2.6); g.vlak(strook_dak(c, L, 1.6, 8), U+2, 3-U, HOUT); g.lijst(sorted(LineString(daklijn(c, L)).offset_curve(8.2, join_style=2).coords), 'k2+1.6 r1.6 k2-1.4', U+1.6, 0, HOUT)
    hals(g, c, U, [(7, 1080), (4.6, 1062), (3.4, 1045), (8, 1041), (10, 1037), (4, 1033), (2.6, 1020), (2, 1010)], LOOD); krulspits(g, c, U, 1012, 944, 1.3, (), [(1002, 4), (985, 1.8), (944, 3.4)])
    for s in (1, -1): steel(g, pad(f'{c},1024 B{c+s*4},1008,{c+s*10},1000,{c+s*17},1000 B{c+s*24},1000,{c+s*25},1008,{c+s*21},1010'), 1.7, 1, U, 1, STAAL); bol(g, c+s*21, 1006, 5, 4, hoog=3, uit=U-1, mat=STAAL)
    g.vlak([(775, 952), (822, 952), (815, 961), (812, 969), (792, 969), (790, 962), (782, 957), (774, 956)], U+.7, .7-U, STAAL)
    # het scherm: makelaar, hangstijlen, regel en grote bogen
    P = U-1; Q = 5-U; g.vlak((c-3, 1086, c+3, 1214), P+.6, Q, HOUT)
    beide(g, c, lambda: g.vlak(k(box(c-43, 1100, c-37, 1214)), P, Q, HOUT)); g.vlak(k(box(600, 1212.6, 999, 1220.4)), P+1, Q, HOUT); g.vlak(k(boogband(c, 1304, 119, 88, 6)), P-.4, Q, HOUT)
    for s in (1, -1):
        t = max(delen(k(box(c+43, 1100, 999, 1212)) if s > 0 else k(box(500, 1100, c-43, 1212))), key=lambda q: q.area); g.vlak(t.difference(t.buffer(-2, join_style=2)), P-1, Q-1, HOUT)
        for x, y, r, n in ((52, 1203, 6.6, 1), (64, 1204, 5.4, -1), (49, 1187, 5, 1)): krul(g, c+s*x, y, r, s*n, 90, 1.3, .3, None, P-3, HOUT)
    g.vlak(k(boogband(c, 1150, 38, 57, 4.4)), P-.8, Q-1, HOUT)
    licht = lambda s: spitsboog(c+s*20-13, c+s*20+13, 1207, 1156, 1132); nis = k(Polygon([(c-37, 1212), *ell(c, 1150, 36, 55, 180, 0), (c+37, 1212)])); g.vlak(nis, P-2.6, Q-2, HOUT, [licht(1), licht(-1), Point(c-10, 1120).buffer(4.6), Point(c+10, 1120).buffer(4.6)])
    for s in (1, -1):
        rand_(g, licht(s), 'k1.2+1.2 r1 k1-1.2', P-2.6, 0, HOUT)
        for i, y in enumerate((1200, 1188, 1176, 1164)): [bloemblad(g, c+s*20+q*13, y, 9, 4.6, -q*(150-i*4), 2, P-3, 1, HOUT) for q in (1, -1)]
        for x, y, l_, a in ((74, 1208, 11, -62), (57, 1176, 13, -4), (47, 1172, 9, 14), (46, 1206, 10, 40), (60, 1192, 9, -30)): bloemblad(g, c+s*x, y, l_, 5, s*a, 2, P-3, 1, HOUT)
    # achter het scherm: de bovenste nis en de wand
    v = k(box(652.4, 1080, 939.6, 1440), 2.6); g.vlak(v.intersection(box(0, 1090, 999, 1224)), 0, 6, HOUT, [box(762, 1140, 791, 1206), box(801, 1140, 830, 1206)]); [g.raam((a, 1140, a+29, 1206), 2, 4, 2, -2, HOUT, 1.2) for a in (762, 801)]
    vak = [(720, 756), (760, 795), (799, 834), (838, 874)]; g.vlak(v.intersection(box(0, 1224, 999, 1410)), -1, 6, WIT, [box(a, 1224, e, 1376) for a, e in vak]); X = (718, 758, 797, 836, 876)
    for x in X: g.vlak((x-2.6, 1222, x+2.6, 1378), 2, 5, HOUT)
    for y, h, u in ((1222, 5, 2.4), (1250, 6, 2.6), (1258.6, 5, 1.6), (1277, 6, 5), (1375, 6, 3)): g.vlak((712, y-h/2, 882, y+h/2), u, 5, HOUT)
    for a, e in vak:
        g.vlak((a, 1224, e, 1250), -1, 5, WIT); [g.vlak(lat(A, B, 4).intersection(box(a, y, e, z)), q, 4, HOUT) for A, B, y, z, q in (((a, 1250), (a+30, 1222), 1224, 1250, 1), ((a, 1316), (a+38, 1286), 1286, 1316, 1.2), ((a+18, 1298), (e+1, 1316), 1286, 1316, .8))]; g.raam((a+1, 1261, e-1, 1274), 1, 1, 2, 0, HOUT); g.vlak((a, 1288, e, 1316), -.4, 5, WIT)
        g.raam((a+1, 1316, e-1, 1372), 2, [1332], 3, 0, HOUT, 2.4)
    for i in range(19): g.vlak((712+i*9, 1281, 717+i*9, 1287.6), 4, 0, HOUT)
    beide(g, c, lambda: [g.vlak((681, 1302, 717, 1309), 2, 5, HOUT), g.vlak(k(box(681, 1262, 687, 1378), 3), 1.8, 5, HOUT), g.vlak(lat((687, 1310), (715, 1374), 4), 1, 4, HOUT), g.vlak(lat((715, 1310), (687, 1374), 4), .7, 4, HOUT), g.vlak((681, 1372, 717, 1378), 2.2, 5, HOUT)])
    # balkon met dubbele stijlen, leuning en consoles
    def helft():
        for x in (652, 679): g.vlak((x-4, 1309, x+4, 1378), P, Q-3, HOUT); kr(g, x-4, x+4, 1318, 'k3+2 r3', P, 8-P); kr(g, x-4, x+4, 1366, 'k3+1.6 r2', P, 8-P); karbeel(g, x, 4, 0, P-8, 1312, 1346, 5)
        g.vlak((612, 1301, 700, 1308.6), P+1, 6-P, HOUT); balk(g, 646, 658, [(-D, 1301), (P-6, 1301), (P-6, 1308.6), (-D, 1308.6)], HOUT)
        balk(g, 645, 652, [(-1, 1376), (P, 1376), (P, 1381), (-1, 1381)], HOUT); balk(g, 646, 650, [(-1, 1404), (P, 1404), (P, 1408), (-1, 1408)], HOUT); zij_(g, 648, -1, lambda h: [h.vlak(plank_1(-P+5+i*6, 1381, 1404), 0, 1.8, HOUT) for i in range(8)])
    beide(g, c, helft); g.vlak((644, 1376, 948, 1381.4), P+2, 6-P, HOUT); g.vlak((647, 1404, 945, 1408), P+1, 6-P, HOUT)
    for i in range(49): g.vlak(plank_1(c-144+i*6, 1381.4, 1404), P-1, 3-P, HOUT)
    ligt_(g, 644, 948, -4, P+3, 1408.6, 1413.4); g.vlak((650, 1413.4, 942, 1420), P-1, 8-P, HOUT); ligt_(g, 658, 934, -4, P-14, 1431, 1437)
    for x in (662, 681, 718, 758, 797, 836, 876, 911, 930): dwarsklos(g, x, 6, pad(f'-4,1413.4 {P-8},1413.4 {P-8},1420 B{P-10},1428,{P-18},1424,{P-20},1431 -4,1431'))
    g.vlak((656.4, 1420, 935.6, 1451.4), 2, 6, WIT); g.vlak((651.6, 1437, 940.4, 1441), 4, -.6, HOUT); g.vlak((651.6, 1448, 940.4, 1452.4), 3.4, -.6, HOUT)
    for x in (664, 682, 757, 836, 912, 928): g.vlak((x-3.4, 1441, x+3.4, 1462), 3, 6, HOUT)
    zijden(g, 652, 940, lambda h: vakwand(h, 0, D, 1302, 1452, 3, 8, (1376,), 1, WIT, 0, 5)); sluit(g, c, L, 654, 938, 1452, D)


# --- Fig. 8: de topgevel met het grote boogscherm --------------------------------------------
def griffioen(g, u):
    """De drakenkop van de topversiering, naar links kijkend: een uitgezaagd en rond geschaafd stuk hout."""
    k = Klei((500, 118, 534, 206), .7); k.vorm(Polygon(om_((524, 206, 1), (526, 190), (522, 176), (512, 164), (509, 150), (512, 140), (503, 145), (501, 142, 1), (506, 136), (513, 126), (521, 124), (526, 130), (524, 140), (528, 152), (533, 166), (533, 206, 1))), 6, 5)
    k.bol(517, 131, 3.4, 3.4, 7.4).bol(526, 156, 7, 12, 8, 20); [k.groef([(514+i*4, 150+i*7), (522+i*3, 146+i*9), (530, 150+i*9)], 1.6, 2) for i in range(4)]; k.groef([(503, 143), (510, 140), (515, 137)], 1.2, 2); k.klaar(g, u, HOUT, vloeiend=1)


def fig_8(g):
    c = 539; L = [(0, 187), (330, 674)]; U = 48; D = 190; k = lambda v, a=34: v.intersection(onder_dak(c, L, a)); P, Q = U-2, 6-U
    dak_(g, c, L, U+2, D, (13, 12, 'recht'), 4, r=2.6)
    # windveer: een breed bord met lijsten, een rij kralen en hogels langs de rand
    n = (330, 487); l = math.hypot(*n); e = (n[0]/l, n[1]/l); schuin = Polygon([(100, 762), (100, 900), (978, 900), (978, 762), (c+334, 675), (c+258, 629), (c-258, 629), (c-334, 675)]); w = sorted(LineString(daklijn(c, L)).offset_curve(34, join_style=2, mitre_limit=20).coords); w[0], w[-1] = (c-258.3, 628.8), (c+258.3, 628.8); g.vlak(strook_dak(c, L, 3, 34).difference(schuin.difference(box(c-258, 0, c+258, 900))), U-1, 6-U, HOUT); g.lijst(w, 'r3+2 k3+2 r4 h3-2 r9 o4+3 r5 k2+2', U-1, 0, HOUT)
    for s in (1, -1):
        for i in range(75): t = 28+i*6.4; x, y = c+s*(e[0]*t-e[1]*17.5), L[0][1]+e[1]*t+e[0]*17.5; g.vlak(lat((x-s*e[0]*2, y-e[1]*2), (x+s*e[0]*2, y+e[1]*2), 4), U+2.6, -U, HOUT)
        for i in range(14): x, y = 497-i*20.4, 238+i*29.4; hogel(g, c+s*(c-x), y, 8, s, U-1)
        steel(g, [(c+s*q, y) for q, y in ((324, 660), (326, 670), (333, 676), (341, 671), (347, 658), (350, 648))], 3.4, 1, U, 1, LOOD); bol(g, c+s*334, 669, 11, 6, hoog=5, uit=U-1, mat=LOOD)
    # topstuk: een stijl met twee drakenkoppen
    beide(g, c, lambda: (griffioen(g, U), griffioen_rug(g, U))); g.vlak((c-6, 134, c+6, 206), U+3, 4-U, HOUT); kr(g, c-7, c+7, 140, 'k3+3 r3 k3-3', U+3, 4-U); g.vlak([(c-3.6, 106), (c+3.6, 106), (c+5, 134), (c-5, 134)], U+2, 4-U, HOUT); kr(g, c-7, c+7, 203, 'k3+2 r2 k3-2', U+4, 4-U)
    # makelaar, hanebalk en de vullingen van de punt
    g.vlak((c-6.6, 214, c+6.6, 381), P+3, Q, HOUT); g.vlak((c-3, 226, c+3, 374), P+4.4, -P, HOUT); hals(g, c, P-3, [(6, 380), (4, 384), (6.6, 389), (5, 396), (2, 401), (0, 409)], HOUT)
    g.vlak(k(box(300, 339, 800, 350)), P+1, Q, HOUT); g.vlak(k(box(300, 350, 800, 358)), P-3, Q-6, HOUT); g.vlak(k(box(300, 358, 800, 363)), P+.6, Q, HOUT)
    def punt():
        t = k(box(400, 230, c-6.6, 339)); openpaneel(g, t, P-1, Q, 2.6, lambda: None); ring_(g, 507, 317, 21.6, 18, P, 5)
        T = Polygon([(507+17.6*math.cos(a), 317-17.6*math.sin(a)) for a in (math.radians(q) for q in (30, 150, 270))]); g.vlak(T.difference(T.buffer(-3.4, join_style=2)), P-.6, 3-P, HOUT); T2 = Polygon([(507+17.6*math.cos(a), 317-17.6*math.sin(a)) for a in (math.radians(q) for q in (90, 210, 330))]); g.vlak(T2.difference(T2.buffer(-2.6, join_style=2)), P-1.4, 3-P, HOUT)
        for x, y, r, s in ((522, 288, 7.4, 1), (513, 283, 6, -1), (525, 270, 5.6, 1), (479, 331, 5.4, -1), (527, 334, 3.6, 1), (490, 334, 3.6, 1)): krul(g, x, y, r, s, 90, 1.4, .3, None, P-4, HOUT)
        for x, y, l_, a in ((528, 262, 16, 0), (521, 262, 13, -20), (529, 296, 12, 10), (486, 300, 13, 40), (497, 292, 11, 32), (470, 334, 10, -80), (516, 336, 8, 80)): bloemblad(g, x, y, l_, 7, a, 3, P-4, 1, HOUT)
    beide(g, c, punt)
    # het boogscherm met zijn kantwerk, op stijlen met zware dwarsregels
    A, B, Y = 160, 134, 498; g.vlak(k(boogband(c, Y, A+7, B+7, 7, 92)), P+2, Q, HOUT); g.lijst([(c-A-2, 590), (c-A-2, Y), *ell(c, Y, A+2, B+2, 180, 0)[1:-1], (c+A+2, Y), (c+A+2, 590)], 'k2+2 r1.4 k2-2', P+2, 0, HOUT)
    kant = boogband(c, Y, A+1, B+1, 13, 100); pt = [(c-A+13, y) for y in range(588, 500, -17)]; e_ = LineString(ell(c, Y, A-13, B-13, 180, 0, 90)); m = round(e_.length/17); gaten = [Point(q).buffer(6.9, quad_segs=5) for q in [*pt, *[(2*c-x, y) for x, y in pt], *[e_.interpolate(i/m, normalized=True) for i in range(m+1)]]]; g.vlak(kant.difference(unary_union(gaten)), P-1, Q, HOUT)
    beide(g, c, lambda: [g.vlak(k(box(c-A-16, 440, c-A-7, 590)), P+1, Q, HOUT), g.vlak((c-A-13.6, 470, c-A-9.4, 588), P+2.4, -P, HOUT)])
    zwik = k(box(300, 363, c-6.6, 470)).difference(Polygon([(c-A-7, 700), *ell(c, Y, A+7, B+7, 180, 0), (c+A+7, 700)]))
    def zwikken():
        for q in delen(zwik):
            if q.area > 200: openpaneel(g, q, P-1, Q, 2.4, lambda: None)
        for x, y, r, s in ((478, 368, 5, 1), (466, 375, 6, -1), (452, 384, 6, 1), (440, 396, 5, -1), (429, 409, 4.4, 1), (492, 367, 3.2, -1)): krul(g, x, y, r, s, 90, 1.4, .3, None, P-4, HOUT)
        t = k(box(200, 440, c-A-16, 590)); openpaneel(g, t, P-1, Q, 2.6, lambda: None); ring_(g, 341, 567, 20, 16.4, P, 5); draakje(g, 341, 567, 14, P-4)
        for x, y, r, s in ((353, 536, 6.4, 1), (356, 521, 5, -1), (343, 540, 5, -1), (314, 583, 4.6, 1), (357, 507, 3.6, 1), (303, 586, 3, 1)): krul(g, x, y, r, s, 90, 1.4, .3, None, P-4, HOUT)
        for x, y, l_, a in ((358, 510, 14, 0), (350, 530, 12, 25), (320, 556, 12, 40), (330, 545, 10, 38), (359, 550, 8, 160)): bloemblad(g, x, y, l_, 6, a, 3, P-4, 1, HOUT)
        # regel op twee gedraaide zuiltjes, met een geschulpt sleutelstuk
        g.vlak(k(box(270, 590, 385, 601), 30), P+3, Q-3, HOUT); g.vlak(Polygon(pad('268,601 386,601 386,604 S366,607 ^2:330,604 ^2:296,612 268,612')), P+1.6, Q-3, HOUT); balk(g, 283, 296, [(-4, 590), (P-8, 590), (P-8, 601), (-4, 601)], HOUT); balk(g, 364, 376, [(-4, 590), (P-8, 590), (P-8, 601), (-4, 601)], HOUT)
        for x in (290, 348.6):
            g.vlak((x-7, 612, x+7, 618), P+1, 14-P, HOUT); g.draai(x, 682, 5, 't4+2 r2-1 t4+1 r2-2 t9+4 r1 t9+4 r1 t9+4 r1 t9+4 r2+1 t5+2 r3+1', P-6, 618, mat=HOUT); g.vlak((x-7.4, 680, x+7.4, 690), P+1.6, 15-P, HOUT)
    beide(g, c, zwikken)
    # het balkon: hoekblokken op kraagstenen en een opengewerkte borstwering
    def balkon_():
        g.vlak((276, 690, 362, 712), P+3, 20-P, N); kr(g, 276, 362, 722, 'k5+4 r5', P+3, -2, N); g.vlak((282, 722, 352, 734), P-2, 4, N)
        for x in (292, 338): dwarsklos(g, x, 20, pad(f'-4,734 {P-4},734 {P-4},739 B{P-6},750,{P-24},742,{P-30},752 -4,752'), N)
        kr(g, 284, 350, 741, 'k3+3 r4', P-8, 3, N)
        zij_(g, 283, -1, lambda h: h.vlak((16-P, 655, 4, 690), 0, 10, N, [plus_(-16, 674, 6)]))
    beide(g, c, balkon_); X = [376, 420, 460, 500]; gaten = [plus_(c+s*(c-x), 676, 7) for s in (1, -1) for x in X]; g.baksteen((356, 657, 722, 704), 9, 22, gaten, P, 1.2, BAK, 8-P); g.kroon(356, 722, 657, 'k3+3 r7', P, diep=10-P, mat=N, links=0, rechts=0); ligt_(g, 286, 792, -2, P-1, 704, 714, N); ligt_(g, 350, 728, -2, P-6, 714, 724, N)
    # de achterwand: planken, een breed venster met een kroonlijst en twee smalle zijvensters
    v = onder_dak(c, L, 6).intersection(box(292, 200, 786, 704)); gr = box(462, 484, 626, 650); zy = [box(404, 562, 441, 640), box(2*c-441, 562, 2*c-404, 640)]; planken(g, v.difference(unary_union([gr, *zy])), 13, 0, 8, x=c)
    XX = (465, 509.5, 572, 620.6)
    for x in XX: g.vlak((x-4.6, 484, x+4.6, 650), 3, 8, HOUT); g.draai(x, 642, 3.6, 't4+1.6 r2 r34 t4+2 r3 t4+1.4 r30 t4+2 r4+1', 5, 552, mat=HOUT); g.draai(x, 544, 3.6, 't4+1.6 r2 r18 t4+2 r20 t4+1.4 r4+1', 5, 494, mat=HOUT)
    for a, e in zip(XX, XX[1:]): [g.raam((a+4.6, y, e-4.6, z), 1, 1, 3, 0, HOUT) for y, z in ((493, 543), (556, 642))]
    g.kroon(461, 625, 556, 'k3+2 r4 o4+3 r2', 3, diep=8, mat=HOUT); g.vlak((461, 484, 625, 493), 4, 8, HOUT); g.kroon(456, 630, 484, 'r5+1 k4+3 r8 o6+5 r4+1 r8 k4+5 r3+1 k5-9', 2, diep=8, mat=HOUT); g.tanden(458, 628, 462, 469, 21, 9, 3.6, .55, HOUT); [(palmet(g, 470+i*17.2, 455, 12, 9, 5, 12, HOUT, 0, 0)) for i in range(9)]
    for q in zy:
        a, y, e, z = q.bounds; g.raam(q, 1, 1, 3, 0, HOUT); g.vlak((a-6, y-2, a, z), 2.6, 6, HOUT); g.vlak((e, y-2, e+6, z), 2.6, 6, HOUT); g.kroon(a-7, e+7, y, 'k3+2 r5 o4+4 r3', 2, diep=6, mat=HOUT)
    g.kroon(360, 718, 652, 'k3+3 r6 k2-2', 2, diep=8, mat=HOUT); beide(g, c, lambda: [g.vlak((452, 487, 460, 556), 2, 4, HOUT), g.vlak(Polygon(pad('460,500 452,500 B444,506,446,516,452,518 B444,524,444,534,452,536 B446,544,448,552,460,556')), 3.4, 2, HOUT)])
    # de muur eronder en de zijgevels
    bg = poort(c-158, c+158, 806, 780, 740); g.blokken((292, 724, 786, 806), 6, 46, [bg], 0, 1.4, N, 14); sluit(g, c, L, 294, 784, 712, D)
    zijden(g, 292, 786, lambda h: (vakwand(h, 0, D, 566, 704, 3, 12, (640,), 1, WIT, 0, 8), h.blokken((0, 704, D, 806), 7, 46, (), 0, 1.4, N, 10)))


def griffioen_rug(g, u): g.vlak(Polygon(om_((524, 206, 1), (526, 190), (522, 176), (512, 164), (509, 150), (512, 140), (503, 145), (501, 142, 1), (506, 136), (513, 126), (521, 124), (526, 130), (524, 140), (528, 152), (533, 166), (533, 206, 1))), u+.4, 5-u, HOUT)
def ring_(g, x, y, R, r, u, d, mat=HOUT): g.vlak(Point(x, y).buffer(R, quad_segs=12).difference(Point(x, y).buffer(r, quad_segs=12)), u, d-u, mat)
def plus_(x, y, r): return box(x-r, y-r*.36, x+r, y+r*.36).union(box(x-r*.36, y-r, x+r*.36, y+r))


def draakje(g, x, y, r, u):
    """Een opgerold draakje in een ring: een lijf in een lus, een vleugel en een kop."""
    P = lambda a, b: (x+a*r, y+b*r); steel(g, vloei_([P(-.8, .5), P(-.2, .8), P(.5, .6), P(.55, .05), P(.05, -.1), P(-.1, .3), P(.2, .4)]), r*.12, r*.2, u, 1.2, HOUT); steel(g, vloei_([P(.5, .4), P(.45, -.3), P(0, -.6), P(-.45, -.5)]), r*.2, r*.13, u, 1.2, HOUT); bol(g, *P(-.55, -.45), r*.34, r*.2, draai=60, hoog=r*.3, uit=u, mat=HOUT)
    for a in (-60, -25, 10): bloemblad(g, *P(.35, -.1), r*.8, r*.26, a, r*.22, u, 1, HOUT)


# --- Fig. 9: een gemetselde topgevel met een houten scherm ------------------------------------
def fig_9(g):
    c = 281; L = [(0, 1071), (180, 1345)]; U = 34; D = 130; P, Q = U-1, 5-U; k = lambda v, a=6: v.intersection(onder_dak(c, L, a))
    dak_(g, c, L, U+2, D, (9, 8, 'recht'), 3); g.vlak(strook_dak(c, L, 2, 7.4), U, 4-U, HOUT); g.lijst(sorted(LineString(daklijn(c, [L[0], (183, 1349.6)])).offset_curve(7.4, join_style=2, mitre_limit=20).coords), 'k1.6+1.4 r3 k1.6-1.4', U, 0, HOUT)
    hals(g, c, U-2, [(6, 1076), (3.6, 1060), (2.8, 1044), (6, 1040), (9, 1035), (4, 1030), (2.6, 1020), (2, 1005), (3.4, 1002), (1.4, 998)], LOOD); krulspits(g, c, U-2, 1004, 948, 1.1, (), [(983, 2.4), (975, 3.4), (966, 2.8)])
    for s in (1, -1): steel(g, pad(f'{c},1016 B{c+s*3},1004,{c+s*8},1006,{c+s*17},998'), 1.5, .7, U-2, 1, STAAL); bloemblad(g, c+s*8, 1005, 12, 6, s*50, 2, U-3, 1, STAAL)
    g.vlak((c-3, 1086, c+3, 1112), P+.6, Q, HOUT); g.vlak(k(box(200, 1110, 360, 1117)), P, Q, HOUT); g.vlak(k(boogband(c, 1198, 61, 80, 5)), P-.5, Q, HOUT)
    beide(g, c, lambda: [g.vlak(k(box(c-61, 1160, c-56, 1204), 7), P, Q, HOUT), g.vlak(k(box(150, 1198, c-48, 1204), 7), P, Q, HOUT)])
    def helft():
        g.vlak(k(Polygon([(226, 1204), *ell(226, 1276, 57, 72, 90, 180, 14), (169, 1330), (163, 1330), *ell(226, 1276, 63, 78, 180, 90, 14), (226, 1198)]), 7), P-.5, Q, HOUT); g.vlak(k(box(159, 1240, 167.4, 1330), 7), P, Q, HOUT); g.vlak(k(box(110, 1328, 172, 1334), 3), P+.6, Q-1, HOUT)
        for x in (135.6, 163.4): g.vlak((x-3.4, 1334, x+3.4, 1350), P, Q-2, HOUT); (balk(g, x-3.4, x+3.4, [(-2, 1334), (P-7, 1334), (P-7, 1341), (-2, 1341)], HOUT), karbeel(g, x, 6, 0, P-3, 1341, 1384, 5.4), g.vlak((x-3.4, 1341, x+3.4, 1388), 3, 4, HOUT))
    beide(g, c, helft)
    # metselwerk met banden van natuursteen, een ruitenfries, twee spitsboogvensters en drie boogvensters
    ven = [spitsboog(238, 256, 1286, 1222, 1204), spitsboog(304, 322, 1286, 1222, 1204)]; drie = [poort(a, a+28, 1412, 1348, 1334) for a in (232, 267, 302)]; vier = unary_union([Point(283+9*x, 1163+9*y).buffer(8, quad_segs=6) for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1))]).union(box(276, 1156, 290, 1170))
    vlak_9 = onder_dak(c, L, 4).intersection(box(121, 1080, 437, 1443)); ban = [box(100, y-h/2, 460, y+h/2) for y, h in ((1184.5, 5), (1199, 5), (1231.5, 5), (1240, 5), (1278.5, 5), (1295, 6), (1329, 5), (1346.6, 6))]; gat = unary_union([*ven, *drie, vier]); B_ = unary_union(ban); rf = box(100, 1298, 460, 1326.5)
    g.baksteen((121, 1080, 437, 1443), 74, 15, [gat.buffer(2.6), B_.difference(gat.buffer(2)), rf], 0, .7, BAK, 9, vlak_9)
    for b in ban:
        for q in delen(b.intersection(vlak_9).difference(gat.buffer(2.6))): g.vlak(q, 1.4, 9, N)
    fr = rf.intersection(vlak_9); h = 28.5/7; g.vlak(fr, -1, 9, MORTEL)
    for i in range(7):
        for j in range(-28, 29):
            x = c+j*6.2; d = (abs(i-3)+abs(j % 8-4)) % 4
            for q in delen(box(x-2.9, 1298+i*h+.2, x+2.9, 1298+(i+1)*h-.2).intersection(fr)): g.vlak(q, .8 if d < 2 else 0, 8, GEEL if d < 2 else BAK, klein=1)
    for q in [*ven, *drie, vier]: g.vlak(q.buffer(2.8).difference(q), 1.8, 9, N); g.vlak(q.buffer(.4), -5, 9, GLAS)
    for q in ven: a, y, e, z = q.bounds; g.raam(q, 1, [1240, 1262], 2, -2, HOUT, 1.2, None)
    for q in drie: a, y, e, z = q.bounds; g.raam(q, 2, [1368, 1390], 2.4, -2, HOUT, 1.4, None)
    g.vlak((232, 1286, 328, 1291), 3, 9, N); g.vlak(vier.difference(vier.buffer(-1.6)), -1, 5, N)
    for x in (263.5, 298.5): g.vlak((x-2.4, 1348, x+2.4, 1412), 1, 9, N)
    zijden(g, 121, 437, lambda h: h.baksteen((0, 1318, D, 1443), 26, 15, (), 0, .7, BAK, 8)); sluit(g, c, L, 123, 435, 1443, D, BAK)


@blad(B_159, 'Geveltoppen', (-26, 10), 1550)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9): f(g)
