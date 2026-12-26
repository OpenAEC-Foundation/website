"""Gugel, plaat IV.7: gevellijsten. Uitgezaagde planken langs de schuine rand van een overstekend dak, met hun lijsten, hangstijlen en de aansluiting van de dakbedekking."""
from i_144_tafels import *

B_145 = '179L'


# ---- Zaagwerk: de omtrek van een plank en haar openingen uit de plaat ----
def _masker(blad_, vak, gat, weg, lijn, r0, r1, glad_, sluit):
    from scipy import ndimage as nd
    from PIL import Image, ImageDraw
    from smeed import Hek, F
    a = Hek(blad_, vak, (0, 0)).cel(*vak, rand=2.); h, w = a.shape; px = lambda x, y: ((x-vak[0]+2)*F-.5, (y-vak[1]+2)*F-.5); a = nd.gaussian_filter(a, .5)

    def teken(L, dik):
        im = Image.new('L', (w, h)); t = ImageDraw.Draw(im)
        for p in L: q = [px(*c) for c in p]; t.line(q, 255, int(dik*F)) if dik else t.polygon(q, 255)
        return np.asarray(im) > 0
    inkt = (a > .5) & ~teken(weg, 0) | teken(lijn, 1.)
    if sluit: inkt = nd.binary_erosion(np.pad(nd.distance_transform_edt(~np.pad(inkt, 20)) <= sluit*F, 0), iterations=1) & True; inkt = (nd.distance_transform_edt(inkt) > sluit*F-.5)[20:-20, 20:-20]
    d = nd.distance_transform_edt(~inkt)/F; l, _ = nd.label(d > r0); rand_ = set(np.unique(np.r_[l[0], l[-1], l[:, 0], l[:, -1]]))-{0}; wit, _ = nd.label(d > r1)
    groei = lambda m, r: ~inkt & (nd.distance_transform_edt(~m)/F <= r+.3); uit = groei(np.isin(l, list(rand_)), r0); kies = set()
    for c in gat:
        if len(c) > 2: q = px(*c[:2]); Y, X = np.ogrid[:h, :w]; uit |= (X-q[0])**2+(Y-q[1])**2 <= ((c[2]+.45)*F)**2; continue
        q = px(*c); j, k = int(round(q[1])), int(round(q[0])); w_ = wit[max(j-3, 0):j+4, max(k-3, 0):k+4]; kies.add(wit[j, k] or w_.max())
        if not w_.max(): raise SystemExit(f'{blad_}: op {c} staat een lijn')
    if kies: uit |= groei(np.isin(wit, list(kies)), r1)
    return nd.gaussian_filter((~uit).astype(np.float32), glad_*F)


def _vlakken(m, x0, y0, klein, krimp):
    from skimage.measure import find_contours
    from smeed import F
    v = Polygon()
    for c in sorted((c for c in find_contours(np.pad(m, 1), .5) if len(c) > 8), key=len, reverse=True): v = v.symmetric_difference(Polygon([(x0+(x-.5)/F, y0+(y-.5)/F) for y, x in c]).buffer(0))
    v = v.buffer(-krimp); return unary_union([zonder_spikkels(d, klein) for d in delen(v) if d.area > klein])


def halfvlak(A, B, kant_=1):
    """Alles boven (1) of onder (-1) de lijn door A en B."""
    A, B = sorted((A, B)); l = math.dist(A, B); c, s = (B[0]-A[0])/l*4e3, (B[1]-A[1])/l*4e3; p, q = (A[0]-c, A[1]-s), (B[0]+c, B[1]+s); return Polygon([p, q, (q[0]+kant_*s, q[1]-kant_*c), (p[0]+kant_*s, p[1]-kant_*c)])


def zonder_spikkels(d, klein): return Polygon(d.exterior, [r for r in d.interiors if Polygon(r).area > klein*.35])


def grote(v, klein): return unary_union([d for d in delen(v) if d.area > klein])


def zaag_(blad_, naam, vak, gat=(), weg=(), lijn=(), stap=None, delen_=1, r0=1., r1=.45, glad_=.4, krimp=.45, klein=3., sluit=0):
    """De omtrek van een uitgezaagde plank, eenmalig uit de plaat gehaald: alles binnen de getekende rand, zonder de openingen. `gat` = punten in de openingen of ronde gaten (x, y, straal),
    `weg` = vlakken die niet meedoen, `lijn` = lijnen die een open rand sluiten, `delen_` = het aantal losse stukken.
    `stap` = (x0, dx, dy, n, A, B, kant): n gelijke motieven vanaf x0, boven (kant 1) of onder (-1) de lijn AB, worden over elkaar gelegd, en dat ene motief komt n keer terug."""
    from smeed import bestand, MAP, F
    alle = bestand(blad_); sleutel = json.dumps(['zaag', list(vak), gat, weg, lijn, r0, r1, glad_, krimp, klein, stap, sluit, delen_])
    if alle.get(naam, {}).get('eis') != sleutel:
        from scipy import ndimage as nd
        m = _masker(blad_, vak, gat, weg, lijn, r0, r1, glad_, sluit); X0, Y0 = vak[0]-2, vak[1]-2; v = _vlakken(m, X0, Y0, klein, krimp)
        if stap:
            x0, dx, dy, n, A, B, kant_ = stap; R = int(4*F); b = int(round(dx*F)); H_ = m.shape[0]
            cel = lambda k, u=0, w=0: nd.map_coordinates(m, np.meshgrid(np.arange(H_)+(k*dy+w)*F, (x0+k*dx+u-X0)*F-.5+np.arange(-R, b+R), indexing='ij'), order=1, mode='nearest')
            ref = cel((n-1)//2); s = [(0., 0.)]*n
            for bereik, st in ((1.5, .5), (.5, .25)):
                r = np.arange(-bereik, bereik+.01, st); s = [max((-float(((cel(k, a+u, c+w)-ref)**2).sum())-.01*(abs(u)+abs(w)), a+u, c+w) for u in r for w in r)[1:] for k, (a, c) in enumerate(s)]; ref = np.mean([cel(k, *q) for k, q in enumerate(s)], 0)
            schuif = lambda q, k: nd.shift(q, (k*dy*F, 0), order=1, mode='nearest'); g = ref[:, R:R+b].copy(); t = np.linspace(0, 1, R); g[:, b-R:] = g[:, b-R:]*(1-t)+schuif(ref[:, :R], 1)*t        # de laatste millimeters gaan over in het begin van het volgende motief
            wijd = np.concatenate([schuif(g[:, -R:], -1), g, schuif(g[:, :R], 1)], 1)
            motief = _vlakken(wijd, x0-R/F, Y0, klein, krimp).intersection(box(x0, -9e3, x0+dx+.02, 9e3)); half = halfvlak(A, B, kant_); veld = box(x0, -9e3, x0+n*dx, 9e3).intersection(half)
            v = unary_union([v.difference(veld).buffer(.02), *[translate(motief, k*dx, k*dy).intersection(half).buffer(.02) for k in range(n)]]).buffer(.2, join_style=2).buffer(-.4, join_style=2).buffer(.2, join_style=2)
        v = unary_union(sorted([zonder_spikkels(d, klein) for d in delen(v.simplify(.05)) if d.area > klein], key=lambda d: -d.area)[:delen_])
        alle = bestand(blad_); alle[naam] = {'eis': sleutel, 'v': [[[round(v_, 2) for xy in list(e.coords)[:-1] for v_ in xy] for e in (d.exterior, *d.interiors)] for d in delen(v)]}; MAP.mkdir(exist_ok=True); (MAP/f'{blad_}.json').write_text(json.dumps(alle, separators=(',', ':'))+'\n', encoding='utf-8', newline='\n')
    p = lambda v: list(zip(v[::2], v[1::2])); return unary_union([Polygon(p(d[0]), [p(i) for i in d[1:]]).buffer(0) for d in alle[naam]['v']])


# ---- Lijsten en planken langs de helling ----
def delen_van(m): return [d for d in getattr(m, 'geoms', [m]) if d.geom_type == 'LineString' and not d.is_empty]


def langs(A, B):
    """Punten langs de helling van A naar B: f(afstand langs de lijn, afstand haaks naar beneden)."""
    A, B = sorted((A, B)); l = math.dist(A, B); c, s = (B[0]-A[0])/l, (B[1]-A[1])/l; return lambda t, w=0.: (A[0]+c*t-s*w, A[1]+s*t+c*w)


def rak_(g, A, B, tekst, b=None, u=0., achter=8., eind=(0, 0), start=0., mat=N, v=None):
    """Een rechte lijst langs de helling: AB is de bovenkant, de leden volgen elkaar naar beneden over een breedte b; eind 1 is een rechtopstaande snede, 0 haaks. Met `v` volgen de einden die omtrek."""
    A, B = sorted((A, B)); l = math.dist(A, B); c, s = (B[0]-A[0])/l, (A[1]-B[1])/l; q = leden(tekst, start, b); P = [(-(u+v), -w) for w, v in q]+[(achter-u, -q[-1][0]), (achter-u, 0)]; P = [e for i, e in enumerate(P) if not i or math.dist(e, P[i-1]) > .01]
    W, h = q[-1][0], [e*s/c for e in eind]; a, e = 0., l
    if v is not None:                                                              # waar de omtrek de bovenste en de onderste leden snijdt
        L = langs(A, B); T = [sorted(math.dist(L(-900, w), z)-900 for k in delen_van(v.intersection(LineString([L(-900, w), L(900, w)]))) for z in k.coords) for w in (W*.15, W*.85)]
        h = [max(-.6, min(.6, (T[0][i]-T[1][i])/(W*.7))) for i in (0, -1)]; a, e = T[0][0]+h[0]*W*.15, T[0][-1]+h[1]*W*.15
    d = [mat, 1, round(a, 2), round(e, 2), [round(v, 2) for e in P for v in e]]+([round(v, 5) for v in h]+[1] if any(h) else []); g.b.d.append({'g': [d], 'm': [round(v, 5) for v in (c, 0, -s, A[0], 0, 1, 0, 0, s, 0, c, g.H-A[1])]})


def spoor_(g, v, u1, u0, ri, kantlijn=None, f=3.):
    """Een spoor of regel met een rechte onderkant; langs `kantlijn` is die afgeschuind."""
    if kantlijn is None: return hout_(g, v, u1, u0, ri=ri)
    p, q = sorted(kantlijn); L = langs(p, q); l = math.dist(p, q); v = v.difference(Polygon([L(0, 0), L(l, 0), L(l, 6), L(0, 6)])).union(Polygon([L(0, -2), L(l, -2), L(l, 0), L(0, 0)])); hout_(g, v, u1, u0, [(p, q, 'ss')], f, 0, ri)


def gl_(g, v, A, B, b, tekst, t=11., s=26., start=0., kantlijn=None, f=3.):
    """Een gevellijst uit een plank: boven de lijn AB het zaagwerk van `v`, daaronder de lijst over een breedte b, en onder de lijst het spoor dat achter de plank ligt."""
    A, B = sorted((A, B)); L = langs(A, B); hout_(g, v.intersection(halfvlak(A, B, 1)), 0, -t, ri=(A, B)); rak_(g, A, B, tekst, b, 0, t, start=start, v=v)
    spoor_(g, v.intersection(halfvlak(L(0, b*.35), L(99, b*.35), -1)), -t, -t-s, (A, B), kantlijn, f)


def kop_(g, x0, x1, y0, tekst, u, achter, mat=N):
    """De kop van een balk die naar onderen in leden terugloopt; opzij is hij vlak."""
    q = leden(tekst); g.zet(mat, 1, x0, x1, [round(w, 1) for e in [(achter, g.H-y0), *((-u-v, g.H-y0-w) for w, v in q), (achter, g.H-y0-q[-1][0])] for w in e])


def groef_in(g, v, G, u, d, diep, ri=None):
    """Een plank met ingesneden groeven G van d diep."""
    hout_(g, v, u-d, u-diep, ri=ri); hout_(g, v.difference(G), u, u-d, ri=ri)


# ---- 1: gevellijst met een draperie tussen gedraaide stijlen ----
def bord_1(g, v, cx, ay, s):
    """Een schuine plank vanaf de stijl om cx; ay is de hoogte van de bovenkant in de as, de plank loopt in de richting s naar beneden."""
    h = .275; P = lambda x, w: (cx+s*x, ay+x*h+w); x0, _, x1, _ = v.bounds; G = []
    for k in range(-1, 28):
        x = 22.3+9.02*k; p, m, n = P(x, 30), P(x-4.51, 36.6), P(x+4.51, 36.6); G += [LineString(vloei([p, P(x-1.7, 32.4), m], 5)).buffer(.55), LineString(vloei([p, P(x+1.7, 32.4), n], 5)).buffer(.55), Point(*p).buffer(1.1)]
    G += [Point(*P(18.5+18.1*k, 25.3)).buffer(1.35) for k in range(14)]; A, B = P(5, 12.6), P(250, 12.6); r = (A, B); q = v.intersection(halfvlak(A, B, -1)); groef_in(g, q, unary_union(G), 0, 1.3, 9, r)
    f = lambda x: (x, ay+abs(x-cx)*h); rak_(g, f(x0), f(x1), 'r3.4+5.4 h8.6-5.4', None, 0, 9, v=v.intersection(box(x0+.01, 0, x1-.01, 9e3)))


STIJL_1 = [(0, 0), (1.2, 2.4), [(4, 7.6), (6, 10), (8.2, 12)], (8.2, 14.4), [(6, 15), (4.4, 18), (4.6, 21)], [(6.4, 24), (9.2, 30), (12, 37), (12, 42), (9.6, 46), (6.4, 48.4)], [(4.8, 50), (4.4, 53), (5.4, 56)], [(8, 56.6), (9.2, 58), (8.6, 60), (5.4, 61.8)],
           [(6.4, 63), (11, 67), (13.4, 71.4), (15.2, 75.6)], (19, 76.6), (19.4, 78.4), (19, 80.6), [(16.4, 81.4), (15.6, 84.4), (14.6, 88)], (14, 89.4), (13.3, 90.4), (0, 90.4)]
VOET_1 = [(0, 0), (13.3, 0), (18, .6), (18.6, 2.6), (18, 5.4), [(16, 6.4), (15, 8.6), (13.6, 10.6)], (8, 11.4), [(6.4, 13), (6.4, 15), (8.2, 17)], (9.6, 17.4), (9.6, 19.6), [(6.6, 20.6), (6, 22.4), (7.6, 25)], [(9.4, 28), (10.4, 32), (9.6, 37), (6.4, 43), (4.2, 49)], [(4.4, 52), (6, 53.4), (9.6, 54)], (9.6, 56), [(6, 57), (3.6, 59), (1.6, 64), (0, 67.4)]]


@van(HOUT)
def fig_1(g):
    kap = lambda D, y: [[(a, b+y) for a, b in e] if isinstance(e, list) else (e[0], e[1]+y) for e in D]; w = [(70, 150), (115.8, 150), (115.8, 500), (70, 500)]; w2 = [(336.4, 90), (363.2, 90), (363.2, 480), (336.4, 480)]
    v = zaag_(B_145, 'fig1a', (108, 245, 205, 350), weg=[w], lijn=[[(115.8, 274.5), (115.8, 341)]], gat=[(163.3, 319), (122, 324)]); v = v.intersection(Polygon([(100, 240), (190.6, 240), (190.6, 262), (198, 360), (100, 360)]))
    bord_1(g, v, 349.8, 210.6, -1)
    v = zaag_(B_145, 'fig1b', (200, 205, 480, 330), weg=[w2], lijn=[[(336.4, 214.4), (336.4, 284)], [(363.2, 214.4), (363.2, 284)]], gat=[(248.3, 295), (291.7, 281.7), (326.7, 272.5), (373.3, 273.3), (410, 283.3)], delen_=2).intersection(box(206.6, 200, 480, 335))
    bord_1(g, v.intersection(box(200, 200, 350, 335)), 349.8, 210.6, -1); bord_1(g, v.intersection(box(350, 200, 480, 335)), 349.8, 210.6, 1)
    for x, y, o in ((102, 164.6, 400), (349.8, 106, 339.4)):                       # de schacht is een rond stuk met de nerf in de lengte
        gedraaid(g, x, -4.5, kap(STIJL_1, y), mat=N); gedraaid(g, x, -4.5, kap(VOET_1, o), mat=N); g.zet(N, 2, round(g.H-o, 1), round(g.H-y-90.4, 1), [round(w, 2) for i in range(36) for w in (x+13.3*math.cos(i*math.pi/18), 4.5+13.3*math.sin(i*math.pi/18))])


# ---- 2: dakoverstek met een gevellijst, twee hangstijlen en twee soorten dakbedekking ----
C2G = 572.
M_2 = '-17.3,315.6 -17.3,325 A-12.6,330,-17,335,- -17.6,335.4 -17.6,355 A-16.6,358.4,-14,359.4,- B-17.4,361.4,-17.4,365,-14.4,371 B-9.6,377,-6.4,381,-7.4,386.4 B-9.4,389,-12,388.4,-14.6,388.6 A-14.6,392.6,-11.6,394.2,- A-9.8,396.8,-7,396.6,- B-8.4,399.4,-7.4,402,-5.4,402.8 -.6,406.6'


def dak_2(g, half=0):
    c = C2G; H = g.H; k = .651; lijn = lambda x, w=0: 292+abs(x-c)*k+w; vak = box(160, 0, c, 9e3) if half else box(0, 0, 9e3, 9e3); T = (0, 0), (1, 0)
    v = zaag_(B_145, 'fig2', (38, 172, 690, 665), weg=[[(575, 170), (690, 170), (690, 181.5), (575, 181.5)], [(222.6, 574), (300, 574), (300, 601), (222.6, 601)], [(217.4, 625), (300, 625), (300, 650), (217.4, 650)], [(30, 170), (48, 170), (48, 670), (30, 670)]], stap=(86, 32.83, -21.33, 13, (82, 613), (572, 292), 1))
    breuk = Polygon([(600, 150), (720, 150), (720, 520), (640, 520), (650, 388), (660, 371), (664.5, 354), (680, 333.5)]); drie = lambda x, y: Polygon([(x-5, y+4), (x-.8, y-3.2), (x+6, y-3.4)]); gaten = unary_union([drie(534.8+.5-32.83*i, 298.8+21.33*i) for i in range(15)]+[Point(608.2, 297.6).buffer(2.2), Point(641.4, 320.4).buffer(2.2)])
    boven = v.intersection(box(53.4, 0, 9e3, 9e3)).difference(breuk).difference(gaten); boven = boven.intersection(unary_union([halfvlak((82, lijn(82)), (c, 292), 1).intersection(box(0, 0, c, 9e3)), halfvlak((c, 292), (900, lijn(900)), 1).intersection(box(c, 0, 9e3, 9e3))])).union(box(c-.4, 280, c+.4, 292))
    N_ = unary_union(lijnwerk(B_145, 'nok2', (530, 185, 614, 284), klein=1., sluit=.15, om=True)); hout_(g, boven.intersection(vak), -1.2, -7.6, ri=T); hout_(g, boven.difference(N_.intersection(boven.buffer(-1.3))).intersection(vak), 0, -1.2, ri=T)
    lid = 'r2.4+1.8 h3.4-2.4 r1.6-1 o5-3 r1.4-.8 k2.2-1.6'
    for s in (-1,) if half else (-1, 1):
        a = (160 if half else 87.6) if s < 0 else 672.5; rak_(g, (a, lijn(a)), (c, 292), lid, 16, 0, 7.6, (1 if half else 0, 1) if s < 0 else (1, 1))
        # de sporen: voor een spoor achter de plank, achter een tweede bij de muur
        L = pad('98.6,621 104.6,630.6 B106,625.6,111,624.4,114.6,627.4 158.4,599.4 160,596.6 A161.8,599.6,164.4,600.2,+') if s < 0 else [(746.2, 451.2), (751, 440), (757, 433), (765.3, 424.7)]; o = lambda x: 336.8+abs(x-c)*.6417
        q = Polygon([*L, (c, o(c)), (c, 300), (94, 300+478*k)]) if s < 0 else Polygon([(c, 300), (690, 300+118*k), *L[::-1], (c, o(c))]); q = q.buffer(0).intersection(vak); ri = ((0, 0), (100, 65.1*s))
        e = [((182, o(182)), (549, o(549)))] if s < 0 else [((597, o(597)), (740, o(740)))]; e = [((max(e[0][0][0], 160), o(max(e[0][0][0], 160))), e[0][1])]
        spoor_(g, q, -7.6, -29.6, ri, e[0], 3); hout_(g, q, -150, -175, ri=ri)
        if s < 0:                                                                  # links: dakbeschot in delen, met leien
            P = lambda x, w: (x, lijn(x)+w); a = 160 if half else 96; l = Polygon([P(a, 2.6), P(c, 2.6), P(c, 8.4), P(a, 8.4)]); hout_(g, l, -7.8, -185, ri=ri); n = 11
            for i in range(n):
                x, y = c-1-(c-a-2)*i/n, c-1-(c-a-2)*(i+1.5)/n; y = max(y, a+.5); m_ = Polygon([P(x, -1.4), P(x, .8), P(y, 2.2), P(y, -.9)])
                for j in range(9): d = 8+20*j+(10 if i % 2 else 0); e = min(d+19.4, 185); d < 180 and g.zet(LEI, 0, d, e, rond(Polygon([(p, H-q_) for p, q_ in m_.exterior.coords])))
        else:                                                                      # rechts: panlatten met platte pannen
            for i in range(5):
                x, y = 674.7+27.9*i-27.9*(i > 9), 366.8+18.5*i; r = lambda w, h: (x+w*.838-h*.545, y+w*.545+h*.838)
                if i < 4: hout_(g, Polygon([r(-6.6, -4.4), r(6.6, -4.4), r(6.6, 4.4), r(-6.6, 4.4)]), -8, -185, ri=((0, 0), (1, 0)))
                z = [r(-9, -9.4), r(30, -12.6), r(30, -9.4), r(-6.4, -6.4), r(-6.9, .6), r(-9.4, .6)] if i < 4 else [r(-8, -9.4), r(18, -11.6), r(18, -8.4), r(-8, -6.2)]
                for j in range(6): g.zet(PAN, 0, 8.2+29.6*j, 8.2+29.6*j+29, rond(Polygon([(p, H-q_) for p, q_ in z])))
    # nokbalk en muurplaat met hun gesneden kop, en de hangende plankjes daarvoor
    kop = lambda y0, x1, D: rond(Polygon([(d, H-y) for d, y in [(-.1, y0), *[(a-891.7, b) for a, b in pad(D)], (x1, y0)]]))
    nb = kop(335, 185, '891.6,362 B896,365,899,361,903,360 B915,358,925,369,943,370.6 B949,371.6,953,370.4,955,369 957,361.6 961.6,368.6 B967,362.6,975,362.6,981,369 985,361.6 993.6,372.4 1076.7,372.4'); g.zet(N, 1, c-17, c if half else c+17, nb)
    pl = kop(578, 160, '891.6,602 B896,606,900,600,908,599.4 B920,599,930,611,943,611.8 B949,612.6,953,611.4,955,610 957,605 961.6,611.6 B967,606.4,975,606.4,981,611.6 985,605 993.6,613.4 1051.7,613.4'); g.zet(N, 1, 185.7, 219.7, pl)
    lelie = unary_union(lijnwerk(B_145, 'lelie2', (560.6, 357, 582.6, 384), klein=.6, sluit=.15, om=True)); h_ = pad(M_2)
    for x, dy in ((c-.6, 0), (202.6, 243)):
        p = Polygon([(x+a, b+dy) for a, b in h_]+[(x-a, b+dy) for a, b in h_[::-1]]).buffer(0)
        p = p.union(box(x-17.3, 1, x+17.3, 560 if dy else 318)).intersection(halfvlak((82, lijn(82, 19)), (c, lijn(c, 19)), -1)).intersection(halfvlak((c, lijn(c, 19)), (900, lijn(900, 19)), -1) if not dy else box(0, 0, 9e3, 9e3))
        p = p.difference(Point(x, 391.6+dy).buffer(1.9)); G = translate(lelie, x-571.6, dy); groef_in(g, p.intersection(vak), G, 4.8, 1.2, 12.4, ((0, 0), (0, 1)))


def steen_145(g, P, u, a, L=26, h=7.4, sprong=0, v=.8):
    """Een stuk muur P in losse stenen: voorkant op `u`, achterkant `a` achter het muurvlak, om en om verspringend, met de voegen iets terug. Diepe muren zijn meer stenen dik."""
    P = P.buffer(0); x0, y0, x1, y1 = P.bounds; n = max(1, round((u+a)/(L/2))); d = (u+a)/n; g.vlak(P.buffer(-.6, join_style=2), u-.6, a-.6, MORTEL)
    for j in range(math.ceil((y1-y0)/h)):
        k = 0
        while k < n:                                                   # in de diepte om en om een kop en een strek
            w = 2 if n > 1 and (j+k) % 2 == 0 and k+2 <= n else 1; b = L/2 if w == 2 else L
            for i in range(-2, math.ceil((x1-x0)/b)+1):
                x = x0+sprong+(i+(.5 if j % 2 else 0))*b; a0, a1 = x+v/2, x+b-v/2
                if a0 > x1-3: continue                                 # geen voeg vlak langs de rand: de laatste steen loopt door
                if a1 > x1-3.8: a1 = x1+1
                for q in delen(box(a0, y1-(j+1)*h+v/2, a1, y1-j*h-v/2).intersection(P)):
                    if q.area > 2: g.vlak(q, u-k*d-(v/2 if k else 0), a-(n-k-w)*d-(v/2 if k+w < n else 0), BAK)
            k += w


@van(HOUT)
def fig_2a(g): dak_2(g)


def fig_2b(g):
    w = Bouw(); w.X = 9e3; h = Gevel(w, g.H); dak_2(h, 1); verf(w.d, HOUT); steen_145(h, box(430, 372.6, 572, 672), -160.6, 174.4, 23.8, 6.8); steen_145(h, box(430, 306, 572, 672), -175.2, 184.6, 23.8, 6.8, 11.9)
    g.b.d += [{'g': [e], 'm': [0, 1, 0, 891.7, -1, 0, 0, C2G, 0, 0, 1, 0]} for e in w.d]


def fig_2c(g):
    L = 72; H = g.H; st = lambda m, v, d0=0, d1=L: hout_(g, Polygon(pad(v)).buffer(0) if isinstance(v, str) else v, -d0, -d1, mat=m)
    P = Polygon(pad('730.4,170 747,170 747,256.8 739.6,256.8 739.6,248 B739,241,736.6,237.4,732.4,235.4 A730,231.4,732.4,227.4,+ 730.4,226.4')).buffer(0); st(HOUT, P.difference(box(720, 191.2, 760, 193.6)), 0, 9); st(HOUT, P, 9, L)
    [st(HOUT, box(747.2, 227.9, x, 240.7), i*24, i*24+23.8) for i, x in enumerate((854, 851, 855))]; g.zet(HOUT, 0, 0, L, [747.2, round(H-296.6, 1), 793.2, round(H-240.9, 1)])
    g.vlak(Polygon(pad('747.1,201.6 748.7,201.6 748.7,226 785.4,226 785.4,221.8 787,221.8 787,227.8 747.1,227.8')).buffer(0), 0, L, LOOD)
    for y0, y1, d in ((211, 216.4, 0), (216.6, 222, 16)):
        for a in range(-32, L, 32): p, q = max(0, a+d), min(L, a+d+31.6); q > p and g.zet(LEI, 0, p, q, [750.6, round(H-y1, 1), round(808-(a % 64)/40, 1), round(H-y0, 1)])


# ---- 3 tot 8: uitgezaagde gevellijsten ----
@van(HOUT)
def fig_3(g):
    v = zaag_(B_145, 'fig3', (106, 494, 532, 820), gat=[(178, 749.4, 2.4), (246.2, 707.4, 2.4), (313.8, 664, 2.4), (381.2, 621, 2.4), (448.2, 578, 2.4), (514.7, 535.6, 2.4)], stap=(170, 67.6, -43, 5, (170, 770), (508, 555), 1))
    gl_(g, v, (150, 785.6), (525.6, 550.3), 20, 'r2.2+2.4 h5.2-4.4 r1.6-1.2 r2.6-1 k4-2.4 r2-1 r2.4-1.4', kantlijn=((297, 763.2), (521, 619.4)))


@van(HOUT)
def fig_4(g):
    v = zaag_(B_145, 'fig4', (565, 425, 870, 710), gat=[(586.1, 516.8, 2), (642, 541.8, 2), (696.8, 567.3, 2), (751.8, 592.3, 2), (822.5, 665.7, 2), (822.5, 686.6, 2), (623, 457.3, 2.2), (693.6, 489.5, 2.2), (764.5, 521.8, 2.2)], stap=(570, 55.2, 25.2, 4, (570, 490), (790, 591), -1)).intersection(Polygon([(596, 400), (880, 400), (880, 720), (570.6, 720), (570.6, 505), (585, 490)]))
    A, B = (585, 454.7), (862, 578.5); P = v.intersection(box(500, 0, 800.2, 9e3)); Z = []; Q = langs((585.5, 486.4), (799, 581.8))
    for i in range(20): Z += [LineString([Q(2+11.7*i, 6.4), Q(7.85+11.7*i, 0), Q(13.7+11.7*i, 6.4)]).buffer(.6, join_style=2)]
    groef_in(g, P, unary_union(Z), 0, 1.2, 9, (A, B)); hout_(g, v.intersection(box(800.4, 0, 846.8, 9e3)), 1.6, -9, ri=((0, 0), (0, 1))); rak_(g, A, B, 'r3+9 o8.6-5 r2-1 r3.4-.8 k3.6-2.2', 20.6, 0, .8, v=P.union(Polygon([(700, 480), (861, 540), (861, 600), (853.4, 606), (700, 610)])))


@van(HOUT)
def fig_5(g):
    v = zaag_(B_145, 'fig5', (104, 695, 540, 1020), gat=[(167.6, 927.4, 1.7), (249.4, 875.6, 1.7), (329.4, 824.7, 1.7), (411.8, 772.4, 1.7), (491.2, 720.9, 1.7)], stap=(205, 80.4, -51.5, 3, (205, 925), (446, 771), 1))
    gl_(g, v, (147.1, 990), (535.3, 738.5), 18, 'r3.4+3 h4-4.4 r2.6-1.2 r1.6-1 o4.4-2.6 r2-1.2', kantlijn=((315, 948.4), (508, 824)))


@van(HOUT)
def fig_6(g):
    v = zaag_(B_145, 'fig6', (625, 650, 1070, 905), gat=[*[(685.5+49*k, 683.9+22.8*k) for k in range(6)], (971.8, 812), (1005.6, 813.5)], stap=(657, 49, 22.8, 6, (657, 708), (951, 845), 1)); v = v.difference(Polygon(pad('993.6,771 1007.4,763 1006.6,778.6 1002.6,784 B1003,776,999,772,993.6,771')).buffer(-.4))
    gl_(g, v, (654.1, 707.6), (1017.4, 873.8), 10.4, 'r2.4+2.6 r1.6-1 h3-3 r1.4-1 k2-1.6', kantlijn=((634, 737.2), (842, 832.4)))


@van(HOUT)
def fig_7(g):
    c = 565.8; gat = [(320+x/4.4, 740+y/4.4) for x, y in ((130, 1160), (380, 1000), (305, 1000), (245, 1080), (468, 1005), (320, 1122), (645, 845), (720, 840), (590, 920), (800, 845), (660, 970), (955, 835))]+[(480+x/12, 785+y/12) for x, y in ((420, 1570), (680, 1350), (880, 1290), (1000, 1110), (1040, 460), (910, 480), (800, 620), (720, 740), (600, 880), (1015, 1480))]
    v = zaag_(B_145, 'fig7', (328, 785, 625, 1040), gat=gat, weg=[[(565.4, 700), (625, 700), (625, 924), (565.4, 924)]], lijn=[[(565.4, 790), (565.4, 925)], [(508.4, 900.9), (512.4, 897.6)]]); L = langs((341.6, 1024), (c, 925.2))
    v = v.intersection(box(0, 0, 565, 9e3)).union(Polygon(pad('560,806 565.9,794 565.9,925.2 560,928')).difference(v.convex_hull.difference(v).buffer(.01))); ster = lambda y, a, b: Polygon(vloei([(c, y-b), (c-a*.34, y-b*.34), (c-a, y)], 6)+vloei([(c-a, y), (c-a*.34, y+b*.34), (c, y+b)], 6)+vloei([(c, y+b), (c+a*.34, y+b*.34), (c+a, y)], 6)+vloei([(c+a, y), (c+a*.34, y-b*.34), (c, y-b)], 6)).buffer(0)
    blad_ = Polygon(vloei([(c, 811), (c-2.6, 820), (c-2.4, 832), (c, 846)], 6)+vloei([(c, 846), (c+2.4, 832), (c+2.6, 820), (c, 811)], 6)).buffer(0); v = v.union(box(557, 866, 565.9, 920)).difference(unary_union([blad_, ster(877.6, 8, 8.6), ster(909.4, 3.4, 7)])); v = v.intersection(halfvlak((341.6, 1024), (c, 925.2), 1)); w = v.union(scale(v, -1, 1, origin=(c, 0)).intersection(box(c, 0, 616, 9e3))).buffer(.3, join_style=2).buffer(-.3, join_style=2)
    hout_(g, w, 0, -9, ri=((0, 0), (1, 0))); t = 'r2.4+3 r2.2-1 h3.2-3 r1.4-1 k2.2-2'; rak_(g, L(-1), (c, 925.2), t, 11.6, 0, 9, (0, 1)); rak_(g, (c, 925.2), (616, 947.4), t, 11.6, 0, 9, (1, 1))


@van(HOUT)
def fig_8(g):
    v = zaag_(B_145, 'fig8', (630, 820, 1070, 1055), gat=[(1008.5, 963.5), (1027.6, 944.4)], stap=(690, 57.7, 27.2, 4, (690, 872), (921, 981), 1))
    gl_(g, v, (648.2, 856.2), (1012.9, 1022.4), 10.6, 'r2+2.4 h3.4-3 r1.4-1 r1.6-.8 k2.2-1.6', kantlijn=((641, 894.2), (874, 998.8)))


# ---- 9: gevellijst met een krul aan de voet en geschroefde panelen ----
@van(HOUT)
def fig_9(g):
    v = zaag_(B_145, 'fig9', (92, 955, 540, 1215), weg=[[(395, 1097.6), (545, 1030), (545, 1215), (395, 1215)]]); A, B = (152, 1142.8), (513.7, 972.5); L = langs(A, B); T = lambda p: ((p[0]-A[0])*.9047-(p[1]-A[1])*.426, (p[0]-A[0])*.426+(p[1]-A[1])*.9047)
    G = unary_union(lijnwerk(B_145, 'krul9', (94, 1086, 318, 1203), klein=1.2, sluit=.12)); onder = v.intersection(halfvlak(L(0, 2), L(9, 2), -1).union(box(0, 0, 150, 9e3))).union(v.intersection(box(0, 0, 167.6, 9e3)))
    x0 = T((310, 1097))[0]; vak = Polygon([L(x0+3, 25), L(900, 25), L(900, 39.6), L(x0+3, 39.6)]); vol = v.buffer(-1.4); strook = Polygon([L(-2, -1), L(900, -1), L(900, 15), L(-2, 15)]); G = G.intersection(vol).difference(strook).difference(Polygon([L(x0-8, -9), L(900, -9), L(900, 90), L(x0-8, 90)]))
    hout_(g, onder, -1.4, -13, ri=(A, B)); q = onder.difference(G).difference(vak); hout_(g, q, 0, -1.4, ri=(A, B)); rechts = v.intersection(Polygon([L(x0-3, 15), L(900, 15), L(900, 25), L(x0+3, 25), L(x0+3, 41), L(900, 41), L(900, 43), L(x0-3, 43)])); hout_(g, rechts, 1.6, 0, ri=(A, B)); hout_(g, v.intersection(Polygon([L(x0+3, 41), L(900, 41), L(900, 42.6), L(x0+3, 42.6)])), 2.4, 1.6, ri=(A, B))
    rak_(g, A, B, 'r2+4 h4-2 r1.6-1 o4.6+0 r2-.8 k1.4-.8', 15, 0, 9, v=v.intersection(Polygon([L(0, -9), L(900, -9), L(900, 60), L(0, 60)])))
    for i in range(6):                                                             # om en om een rozetschroef en een klein gat
        t, w = T((90+959/4+34.2*i, 960+551/4-15.7*i)); x, y = L(t, w)
        if i % 2: g.knop(x, y, 6, 'r.6+3 k2.6+2.4 r2.8', -1.4, N); [g.vlak(rotate(box(x-3.4, y-.8, x+3.4, y+.8), a, origin=(x, y)), 5.2, -3, N) for a in (22, 112)]
        else: g.knop(x, y, 2.1, 'k1+1.2 r1.1', -1.4, N)


# ---- 10: gootlijst op een hoek, met de doorsnede ----
def fig_10(g):
    w = Bouw(); w.X = 9e3; h = Gevel(w, g.H); H = g.H
    v = zaag_(B_145, 'fig10', (395, 1085, 650, 1275), weg=[[(395, 1080), (408.6, 1080), (408.6, 1090.4), (395, 1090.4)], [(477, 1140), (590, 1095), (595, 1105), (479, 1153.4)]], gat=[(385+x/6.8, 1085+y/6.8) for x, y in ((278, 510), (503, 520), (693, 527), (800, 598), (455, 603), (575, 605), (648, 850), (733, 848), (680, 950), (1167, 852), (1255, 852), (1210, 950), (1702, 858), (1712, 960))])
    boven = v.intersection(box(409, 1080, 523, 1181)).difference(Polygon(pad('418,1134.4 B420.6,1138,424,1139,426.6,1138.4 B422,1141,419,1145,417.6,1150'))); Q = lambda *p: [(385+x/5.143, 1080+y/5.143) for x, y in p]; krul = LineString(vloei(Q((250, 366), (290, 362), (320, 384), (325, 414), (310, 442), (285, 449), (268, 434), (275, 419)), 6)).buffer(.9)
    boven = boven.union(box(409.3, 1178, 519, 1186)).difference(Polygon(vloei(Q((262, 358), (222, 374), (200, 409), (198, 444), (215, 474), (250, 496)), 6)+vloei(Q((250, 496), (232, 476), (217, 446), (217, 409), (235, 379), (262, 366)), 6)).buffer(0))
    groef_in(h, boven, krul, -4, 1.2, 14, ((0, 0), (1, 0))); onder = v.intersection(box(408.6, 1195, 640.8, 1275)); hout_(h, onder, 0, -8, ri=((0, 0), (1, 0)))
    # de goot: een bak met een geprofileerde voorkant, die links omkeert en rechts in de doorsnede eindigt
    P = [(0, 1203.4), (1.4, 1203.4), (1.4, 1200.8), *cirkelboog(8.6, 1200.6, 7, 180, 90)[1:], (12, 1193.4), (12, 1186.4), (0, 1180.6)]; q = [round(z, 1) for a, y in P for z in (a, H-y)]
    h.zet(N, 5, [640.8, 0, 408.8, 0, 408.8, 13], 0, q[:-2]+[-2, round(H-1183, 1), -2, round(H-1203.4, 1)]); h.vlak((410, 1183.2, 640.8, 1203.2), 1.5, 13)
    # de doorsnede: gootstuk, plank, spoor en dakschild
    hout_(h, Polygon(pad('640.9,1203.6 639.4,1203.6 639.4,1201 A633,1194.4,629,1193.6,- 629,1188.6 640.9,1183.4')), 13, 1.6, ri=((0, 0), (0, 1))); z = box(641.2, 1184, 649, 1242); hout_(h, z.difference(box(630, 1219, 660, 1233.4)), 13, 4, ri=((0, 0), (0, 1))); hout_(h, z, 4, -40, ri=((0, 0), (0, 1)))
    hout_(h, Polygon(pad('649.2,1183 753.6,1139.4 755,1152 760,1157 757.6,1166 759.4,1178.6 714.4,1200.4 B711,1194,706,1197,703,1192.4 698.6,1196 B699,1203,692,1205.6,684,1204 B672,1201,665,1196,658,1200 656.4,1203.4 649.2,1203.4')), 6, -12, ri=((0, 0), (100, -44)))
    verf(w.d, HOUT); g.b.d += w.d; g.vlak(Polygon([(620.4, 1188), (759, 1127.4), (755.4, 1137.6), (649, 1183.4), (636, 1189), (620.4, 1196)]), 13, 40, LEI)


# ---- 11: overstekende daklijst op een gecanneleerde schoor ----
def fig_11(g):
    w = Bouw(); w.X = 9e3; h = Gevel(w, g.H); A, B = (738.7, 1031.5), (1029, 1167.1); L = langs(A, B); H = g.H
    F = Polygon(pad('742.6,1044 1024,1175.4 1018.5,1172.9 1012.7,1173.8 1007,1176.7 999.2,1181.5 995.4,1186.3 991.5,1189.2 986.7,1187.3 B986,1181,980,1175.4,973,1174.8 951.2,1173.8 B945,1173,938,1169,936.7,1163 932,1167 B932,1160,927,1155.6,922.3,1155.6 916.5,1158.4 B916.6,1150,911,1147.6,905,1152.8 B904,1145,898,1141.6,893.5,1147.9 861.7,1132.8 B861.6,1127,859,1124.4,856.9,1124.8 738,1069.4 738,1050')).buffer(0)
    rand = LineString(pad('893.5,1147.9 B898,1141.6,904,1145,905,1152.8 B911,1147.6,916.6,1150,916.5,1158.4 922.3,1155.6 B927,1155.6,932,1160,932,1167 936.7,1163 B938,1169,945,1173,951.2,1173.8 973,1174.8 B980,1175.4,986,1181,986.7,1187.3')); krul = LineString(vloei([(941, 1167), (939, 1160), (942.6, 1155.6), (948, 1156.6), (949, 1161.6), (945, 1163.4), (943.6, 1160.6)], 6)); rank = LineString(vloei([(951, 1159), (955, 1164), (959, 1168), (962, 1167.6), (961.4, 1165)], 6)); kelk = LineString(vloei([(938.6, 1143), (936.6, 1149), (934, 1154), (933, 1160)], 6))
    groef_in(h, F, unary_union([rand.buffer(3).difference(rand.buffer(2)), krul.buffer(.6), rank.buffer(.6), kelk.buffer(1.1)]), 0, 1.2, 16, (A, B)); rak_(h, A, B, 'r3.4+8 r1.4-1.4 o7-4 r1.6-1 r2.2-.8 k1.8-.8', 17.4, 0, 14, (1, 0)); p, q = L(20, 35.4), L(147, 35.4); rak_(h, p, q, 'r3+3.4 k5-2.4', 8, 0, 14, (1, 0))
    hout_(h, Polygon([L(4, 40), L(300, 40), L(300, 26), L(4, 26)]).intersection(box(743, 0, 1010, 9e3)), -16.2, -46, ri=(A, B))        # de overstek achter de lijst
    # de muur: rabatdelen met een band, en een veld in een lijst onder de helling
    M = Polygon([(780, 1105), (875.8, 1149), (875.8, 1249), (780, 1249)]); h.vlak(M, -45, 20); R = lambda y0, y1: M.intersection(box(700, y0, 875.8, y1)).intersection(halfvlak((780, 1141), (877, 1186), -1))
    for i, (a, b) in enumerate(((1146, 1158.4), (1158.5, 1170.9), (1171, 1183.4), (1183.5, 1194), (1209.6, 1221), (1221.1, 1233.4), (1233.5, 1245.8))): d = R(a, b); d.area > 5 and [hout_(h, e, -42.4, -45.2, [((max(e.bounds[0], 780), b), (875.8, b), 'dd')] if i > 2 else (), 1.4, 0, ((0, 0), (1, 0))) for e in delen(d)]
    h.kroon(780, 875.8, 1209.4, 'r2+2 h3+2 r5.4+1 k3-3 r2-1', -45, None, 48, links=0, rechts=0)
    h.lijst([(780, 1127.6), (858, 1164), (858, 1136)][::-1], 'r2+2 r3-1 h4+3 r3+1 k4-2', -45, 0, N); hout_(h, Polygon([(780, 1112), (858, 1148.6), (858, 1164), (780, 1127.6)]), -43.6, -45.2, ri=(A, B))
    hout_(h, Polygon([(796.4, 1100), (825.2, 1113), (825.2, 1122.4), (796.4, 1122.4)]), -20, -45, [((796.4, 1122.4), (825.2, 1122.4), 'dd')], 1.4, 0, ((0, 0), (1, 0))); rand_(h, Polygon([(799, 1104.6), (822.4, 1115.2), (822.4, 1120.6), (799, 1120.6)]), 'r1-1.2', -18.8, 1, N, 2); kop_(h, 796.4, 825.2, 1122.5, 'r2.4+2.4 r1.4-1.6 h3.4-3 r1.6-1.4 r1.6-1', -20, 45)
    # de schoor: een ronde stijl met een band, waarboven een gecanneleerde kelk uitwaaiert
    P0, P1 = (884, 1243), (928.6, 1167.4); l = math.dist(P0, P1); rol_144(h, P0, P1, -22, [(0, 7.4), (l*.36, 7.4), (l*.37, 9), (l*.38, 10.8), [(l*.4, 11.4), (l*.43, 11.4), (l*.45, 10.4)], (l*.46, 8.8)]); rol_144(h, P0, P1, -22, [(l*.45, 8.6), [(l*.5, 8.8), (l*.62, 10), (l*.76, 12.6), (l*.9, 16.6), (l*1.03, 21)]]); h.b.d[-1]['g'][0] += [14, .2]
    verf(w.d, HOUT); g.b.d += w.d; g.vlak(Polygon(pad('978,1142.4 1045.4,1142.4 1045.4,1144.6 1040.6,1146.6 B1038,1152,1034,1157,1028,1158.6 1020,1161.6 1012,1158')).buffer(0), -4, 60, LOOD); g.b.d.append({'g': [[LOOD, 7, 1045.6, round(H-1145.4, 1), [0, -3.6, 2.4, -3.6, 2.4, 60.4, 0, 60.4]]]})


# ---- 12: zware daklijst met een acroterie op de hoek ----
@van(HOUT)
def fig_12(g):
    v = zaag_(B_145, 'fig12', (76, 1258, 170, 1355), weg=[[(104, 1343), (175, 1311.6), (175, 1360), (104, 1360)]], lijn=[[(102, 1343.6), (170, 1313.6)]]).intersection(halfvlak((104.3, 1340.4), (161.7, 1315.1), 1)).intersection(box(0, 0, 163, 9e3)); G = unary_union(lijnwerk(B_145, 'blad12', (76, 1258, 164, 1346), klein=1.2, sluit=.12)).intersection(v.buffer(-1.3))
    groef_in(g, v, G, 12, 1.6, 9, ((0, 0), (0, 1))); u = zaag_(B_145, 'onder12', (100, 1200, 395, 1392)); A, B = (104.3, 1339.6), (373.7, 1220.7); L = langs(A, B); rak_(g, L(0), L(294.4), 'r5.6+17 r1.4-1 k3.6-3 r3.4-5 h11-5 r2.4-.6 r1.4+1.2 k3-1.2 r2-1 r3-.8', 40, 0, 16, (0, 1))
    q = u.intersection(halfvlak(L(0, 38), L(9, 38), -1)); K = q.buffer(-2.6, join_style=2).buffer(-.9, join_style=2); blad = unary_union(lijnwerk(B_145, 'rank12', (202.6, 1341, 239, 1365.4), klein=1.2, sluit=.12)).difference(box(200, 1330, 213, 1349)); r = q.buffer(-2.6, join_style=2).difference(K).intersection(halfvlak(L(0, 44), L(9, 44), -1)).intersection(box(0, 0, 377, 9e3))
    groef_in(g, q, r.union(grote(blad.intersection(q.buffer(-4.6)), 2)), 0, 1.4, 16, (A, B))


# ---- 13: doorsnede over een sparrendak met een hanggoot ----
def fig_13(g):
    w = Bouw(); w.X = 9e3; h = Gevel(w, g.H); H = g.H; A, B = (703.5, 1204.6), (1019.2, 1349.4); L = langs(A, B); y = lambda x, d=0: 1204.6+(x-703.5)*.4587+d; T = 86; schuin = ((0, 0), (100, 45.87))
    S_ = Polygon(pad(f'702.6,1215 988,{y(988, 10.6):.1f} 1000,1351.4 1002,1356 B997,1355,990,1358,988.4,1367.4 910,1329.6 B908,1323,899,1320.6,897.4,1330 900.6,1332.6 698,1240.6 703,1232 699.4,1223')).buffer(0)
    for u in (-8, -62): spoor_(h, S_, u, u-15, schuin, ((913, 1331), (984, 1365)), 2.6)
    v = zaag_(B_145, 'schoor13', (742, 1290, 840, 1410), weg=[[(700, 1200), (745.6, 1200), (745.6, 1420), (700, 1420)], [(745, 1258), (845, 1304), (845, 1200), (745, 1200)]], lijn=[[(745.6, 1360), (745.6, 1410)], [(800, 1293), (840, 1307.5)]]).difference(S_.buffer(.2)).intersection(box(746, 0, 838, 9e3)); v = v.union(Polygon([(812, 1296), (834, 1306), (826, 1312), (812, 1304)]).difference(S_.buffer(.2)).intersection(v.convex_hull)); v = max(delen(v), key=lambda d: d.area)
    for u in (-9, -63): hout_(h, v, u, u-13, ri=((746, 1405), (830, 1300)))
    z = Polygon([(759.4, y(759.4, 11)), (765.6, y(765.6, 11)), (756.6, 1264.4), (750.4, 1261.6)])
    for a, b in ((0, 7.8), (23.2, 61.8), (77.2, T)): hout_(h, z, -a, -b, ri=((0, 0), (0, 1)) if b-a < 20 else None)
    # het dakbeschot loopt in de lengte van het gebouw; daarboven de leien
    n = 11; p = 299/n
    for i in range(n): h.zet(N, 0, 0, T, rond(Polygon([(a, H-b) for a, b in (L(i*p, 5.2), L((i+1)*p-.3, 5.2), L((i+1)*p-.3, 9.6), L(i*p, 9.6))])))
    hout_(h, Polygon(pad('991.6,1337 1019.6,1349.8 1017.6,1353 A1015.4,1357.4,1010.6,1355.4,+ 1006,1354 1002.6,1356 1000.4,1351.4 989,1346.2')), 0, -T)
    # het raam: kozijn onder en boven, een staande stijl en de betimmering van de dag
    for a, b in ((1302.2, 1320), (1383.6, 1401.6)): h.zet(N, 0, 0, 68, [720, round(H-b, 1), 733, round(H-a, 1)])
    hout_(h, (720.4, 1320.2, 732.6, 1383.4), -56, -67.6, ri=((0, 0), (0, 1))); hout_(h, (737, 1307, 741.4, 1401.8), -52, -68, ri=((0, 0), (0, 1))); hout_(h, (741.6, 1302, 745.6, 1406.6), -48, -68, ri=((0, 0), (0, 1)))
    verf(w.d, HOUT); g.b.d += w.d; muur = lambda v, a, b: steen_145(g, Polygon(v), -a, b); muur([(706.7, y(706.7, 37.6)), (746, y(746, 38.4)), (746, 1301.8), (706.7, 1301.8)], 0, T); muur([(706.7, 1402), (736.4, 1402), (736.4, 1407), (746, 1407), (746, 1420), (712, 1420), (706.7, 1414)], 0, T); muur([(706.7, 1301.8), (746, 1301.8), (746, 1407), (706.7, 1407)], 68.2, T)
    g.vlak((725.4, 1319, 727.4, 1384.6), -1, 57, GLAS)
    for i in range(12):
        for j in range(5): a, b = i*25.2, min(i*25.2+38, 316); d0 = j*20+(10 if i % 2 else 0)-10; p0, p1 = max(0, d0), min(T, d0+19.6); p1-p0 > 1 and g.zet(LEI, 0, p0, p1, rond(Polygon([(x, H-z_) for x, z_ in (L(a, 2.8), L(b, .2), L(b, 2.4), L(a, 5))])))
    G = LineString(vloei([L(300, 5.4), L(330, 5.2), (1021, 1351.4), (1028, 1352.4), (1035.8, 1348), (1043.4, 1337.4), (1048.6, 1334.6)], 8)[8:]).buffer(.9, cap_style=2); g.vlak(G.union(Point(1050, 1335).buffer(2.4)), 0, T, LOOD)


# ---- 14: gevel met een lopende golf, een palmet op de top en een lijst op de muur ----
@van(HOUT)
def fig_14(g):
    k = .3417; T14 = 'r2.4+4 h3.4-2.4 r1.6-1 k3-1.8 r1.4-1 r1.6-1'; FR = 'r2.4+0 r1.6-1.2 h3.6-2.4 r1.6-1 k2.6-2'
    # het linkerstuk
    v = zaag_(B_145, 'fig14a', (205, 1375, 450, 1505), lijn=[[(443.4, 1390), (443.4, 1410)]], stap=(254, 24.65, -8.4, 7, (228, 1478), (443, 1404), 1)); A, B = (228.6, 1479.5), (442.4, 1406.3); L = langs(A, B); C = [(24.65*i, -8.4*i) for i in range(7)]
    M = unary_union(lijnwerk(B_145, 'golf14', (232, 1440, 262, 1470), klein=1., sluit=.12, cellen=C)); G = unary_union([translate(M, *c) for c in [*C, (24.65*7, -8.4*7)]]).intersection(halfvlak(L(0, -2.6), L(9, -2.6), 1)); boven = v.intersection(halfvlak(A, B, 1)).intersection(box(209, 0, 442.4, 9e3)); groef_in(g, boven, grote(G.intersection(boven.buffer(-1)), 5), 0, 1.3, 8, (A, B)); rak_(g, A, B, T14, 13.4, 0, 8, (0, 1))
    S_ = Polygon([L(6, 11), L(300, 11), (442.4, 1419), (442.4, 1441.2), (409.6, 1452.4), (406, 1455.4), *pad('394,1459 372.4,1467 362,1470.4 356,1470 311.6,1486.4 B309,1481,304,1479.6,300,1479.6 B301,1489,297,1493,289,1493 252,1493.6 B248,1494,247,1497.6,246,1500 234,1498 232.4,1488')]).buffer(0).intersection(box(200, 0, 442.4, 9e3)); hout_(g, S_, -8, -30, ri=(A, B))

    def balkkop(x0, x1, y0, y1, u=-3):                                             # de kop van een gording: een glad blok, daaronder een lijstwerk dat terugloopt naar de muur
        m = y0+(y1-y0)*.36; hout_(g, (x0, y0, x1, m), u, -46, ri=((0, 0), (1, 0))); kop_(g, x0, x1, m+.1, 'r2.4-2 r1.4-1.4 h4.4-7 r2.4-2 r1.4-1.4 h4.4-8 r2.4-2.4 k2.6-3', u, 46)
    balkkop(372.4, 393.8, 1458, 1492); muur = lambda P, u: steen_145(g, Polygon(P), u, 60); lijst_ = lambda P: g.b.d.append([BAK, 4, [round(w, 1) for x, z in P[::-1] for w in (x, g.H-z)], 2, [round(w, 1) for e in [*((a, 46-b) for a, b in leden(FR, 6.6)), (11.8, 50), (0, 50)] for w in e]])
    p = [(346, 1508.6), (410.6, 1508.6), (410.6, 1478.4), (442.4, 1467.5)]; lijst_(p); muur([(346, 1470), (442.4, 1437), *p[::-1]], -39.4); muur([(351, 1510), (412, 1510), (412, 1480), (442.4, 1469.6), (442.4, 1577), (351, 1577)], -46)
    # het topstuk
    c = 562.1; v = zaag_(B_145, 'fig14b', (462, 1285, 665, 1415), lijn=[[(467, 1383), (467, 1398)], [(659.6, 1386), (659.6, 1400)]]); D = (467.4, 1396.4), (c, 1364.3); v = v.intersection(box(467.4, 0, c, 9e3)).intersection(halfvlak(*D, 1)); v = v.union(scale(v, -1, 1, origin=(c, 0))).union(box(c-.3, 1300, c+.3, 1364))
    G = unary_union(lijnwerk(B_145, 'palmet14', (459, 1286, 665.2, 1386), klein=1., sluit=.12)); G = G.intersection(box(400, 0, c-.4, 9e3)); G = G.union(scale(G, -1, 1, origin=(c, 0))).intersection(v.buffer(-1)).intersection(halfvlak((467.4, 1393), (c, 1361), 1).union(box(c, 0, 9e3, 9e3))).intersection(halfvlak((c, 1361), (2*c-467.4, 1393), 1).union(box(0, 0, c, 9e3))).difference(Point(c, 1357.7).buffer(8)); groef_in(g, v, G, 0, 1.3, 8, ((0, 0), (0, 1))); g.knop(c, 1357.7, 5.6, 'r.8+1.6 r2-1 k1.6+1.6 r1.2', 0, N)
    q = Polygon([(467.4, 1408), (c, 1375.4), (c, 1397.4), (536, 1407), (532, 1405.6), (467.4, 1431.4)]).buffer(0); q = q.union(scale(q, -1, 1, origin=(c, 0)))
    for s in (1, -1):
        h = lambda P: P if s > 0 else [(2*c-a, b) for a, b in P]; rak_(g, *h(D), T14, 13.4, 0, 8, (1, 1))
    hout_(g, q, -8, -30, ri=((0, 0), (1, 0))); balkkop(549, 575.4, 1399.4, 1436.6); r = [(467.4, 1459.6), (532.4, 1437), (532.4, 1453.4)]; r = r+[(2*c-a, b) for a, b in r[::-1]]; lijst_(r); muur([(467.4, 1428), (c, 1396), (2*c-467.4, 1428), *r[::-1]], -39.4); muur([(467.4, 1461), (533, 1439), (533, 1455), (2*c-533, 1455), (2*c-533, 1439), (2*c-467.4, 1461), (2*c-467.4, 1520), (467.4, 1520)], -46)


# ---- 15: aansluiting van een zinken dak op de gevellijst ----
def fig_15(g):
    L = 80; H = g.H; st = lambda v, m=HOUT, a=0, b=L: g.zet(m, 0, a, b, rond(Polygon([(x, H-y) for x, y in pad(v)]).buffer(0))); st('145.4,1417.6 158.8,1417.6 158.8,1477.6 157.4,1480 A156.4,1486,151.4,1486.6,- B150.6,1490,149,1494,146.8,1495.6 145.4,1495.6')
    n = 5; [st(f'{x0:.1f},1468.8 {x1:.1f},1468.8 {x1:.1f},1478.7 {x0+(2 if i == 0 else 0):.1f},1478.7') for i, (x0, x1) in enumerate((57+17.6*i, 57+17.6*(i+1)-.3) for i in range(n))]; st('107.6,1479 145,1479 145,1541 107.6,1541')
    g.vlak(Polygon(pad('55.6,1465.6 142.4,1465.6 142.4,1441.4 150,1441.4 150,1443 145.2,1443 145.2,1468.6 55.6,1468.6')).buffer(0).difference(box(145.4, 1443.2, 151, 1470)), 0, L, LOOD)


# ---- 16: doorsnede over het overstek van de gevel van fig. 14 ----
def fig_16(g):
    w = Bouw(); w.X = 9e3; h = Gevel(w, g.H); H = g.H; T = 84; L = langs((734.7, 1421.2), (904.6, 1479.9)); S_ = Polygon(pad('776.6,1446 785,1447 889.6,1483.6 887.6,1492 885.6,1497 875.6,1499.8 B875.6,1494,874,1492.9,871,1492.9 835,1492.9 B827,1492.9,824,1488,823,1480.6 B818,1477.6,813.6,1480,812.4,1487 776.6,1475.4')).buffer(0)
    for u in (-6, -60): hout_(h, S_, u, u-14, ri=((0, 0), (100, 34.5)))
    for i in range(7): p = 178/7; h.zet(N, 0, 0, T, rond(Polygon([(a, H-b) for a, b in (L(i*p, 4), L((i+1)*p-.3, 4), L((i+1)*p-.3, 8.2), L(i*p, 8.2))])))
    hout_(h, Polygon(pad('889.8,1480.4 902.8,1484 902,1486.6 A899,1490,895.6,1489,+ 894.6,1493.4 A891,1495.4,888.4,1493,+')), 0, -T); verf(w.d, HOUT); g.b.d += w.d
    steen_145(g, Polygon(pad('735,1430.4 776,1445 776,1508.6 A775.4,1513.4,772,1515.4,- 770.6,1520.6 769,1521.6 769,1578.4 745,1578.4 742,1560 745,1540 741,1500 740,1465 733.6,1436')).buffer(0), 0, T)
    for i in range(7):
        for j in range(5): a, b = i*25, min(i*25+37, 180); d0 = j*20+(10 if i % 2 else 0)-10; p0, p1 = max(0, d0), min(T, d0+19.6); p1-p0 > 1 and g.zet(LEI, 0, p0, p1, rond(Polygon([(x, H-z) for x, z in (L(a, 1.8), L(b, -.4), L(b, 1.6), L(a, 3.8))])))
    g.vlak(LineString([L(172, 2.2), L(180.4, 1.6), (908, 1487.4)]).buffer(.8, cap_style=2, join_style=2), .4, T, LOOD)


@blad(B_145, 'Gevellijsten', (-24, 13), 1653)
def _(b, H):
    g = Gevel(b, H, B_145)
    for f in (fig_1, fig_2a, fig_2b, fig_2c, fig_3, fig_4, fig_5, fig_6, fig_7, fig_8, fig_9, fig_10, fig_11, fig_12, fig_13, fig_14, fig_15, fig_16): f(g)
