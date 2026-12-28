"""Deel I, plaat 38: venstertogen van de Hollandse renaissance, baksteen met blokken natuursteen."""
from i_08_togen import *


# ---- Wiggen tussen voeglijnen ----
class Ellips:
    """Boog tussen twee halve ellipsen om (c, y): binnen a1 x b1 en buiten a2 x b2; hoeken in graden, 180 is links."""
    def __init__(s, c, y, a1, b1, a2, b2): s.c, s.y, s.m = c, y, (a1, b1, a2, b2)

    def naad(s, t): a1, b1, a2, b2 = s.m; k, z = math.cos(math.radians(t)), math.sin(math.radians(t)); return (s.c+a1*k, s.y-b1*z), (s.c+a2*k, s.y-b2*z)

    def hoek(s, x, y=None): a, b = s.m[2:]; return math.degrees(math.atan2((s.y-y)/b, (x-s.c)/a)) if y is not None else math.degrees(math.acos((x-s.c)/a))

    def rand(s, buiten=1, a0=180, a1=0, n=48): return [s.naad(a0+(a1-a0)*i/n)[buiten] for i in range(n+1)]

    def vlak(s): return Polygon(s.rand(1)+s.rand(0)[::-1]).buffer(0)

    def binnen(s, onder=None): r = s.rand(0); return Polygon(r+([(r[-1][0], onder), (r[0][0], onder)] if onder else [])).buffer(0)

    def buiten(s, onder=None): r = s.rand(1); return Polygon(r+([(r[-1][0], onder), (r[0][0], onder)] if onder else [])).buffer(0)

    def groep(s, a0, a1, n):
        """n+1 voegen van hoek a0 naar a1, op gelijke afstand langs de boog."""
        p = [a0+(a1-a0)*i/60 for i in range(61)]; q = [tuple((u+v)/2 for u, v in zip(*s.naad(t))) for t in p]; l = [0]
        for a, b in zip(q, q[1:]): l.append(l[-1]+math.dist(a, b))
        return [s.naad(float(np.interp(l[-1]*i/n, l, p))) for i in range(n+1)]


def waaier(a, b, n): return [tuple((p[0]+(q[0]-p[0])*i/n, p[1]+(q[1]-p[1])*i/n) for p, q in zip(a, b)) for i in range(n+1)]


def spiegel_(groep, c): return [tuple((2*c-x, y) for x, y in v) for v in groep][::-1]


def achteruit(b, i, d): b.d[i:] = [{'g': b.d[i:], 'm': [1, 0, 0, 0, 0, 1, 0, d, 0, 0, 1, 0]}]                    # alles vanaf onderdeel i ligt d dieper


def tot_y(v, y): (a, b), (c, d) = v; return (a+(a-c)*(y-b)/(b-d), y), (c, d)               # een voeg doortrekken tot hoogte y


def stomp(g, v, uit, hoog, schuin, mat=N):
    """Een blok met schuine kanten en een vlakke kop."""
    v = g.vorm(v).simplify(.3); p = list(v.exterior.coords)[:-1]; p = p[::-1] if v.exterior.is_ccw else p; g.lijst(p, f'p{schuin}+{hoog}', uit, 1, mat); [g.vlak(d, uit+hoog, 1, mat, klein=1) for d in delen(v.buffer(-schuin+.02, join_style=2))]


def blok_(g, v, soort=1, uit=1.6, mat=N, diep=14, rand=2.):
    """Een steen in een boog: 1 met een verhoogd veld, 2 met een punt, 3 met een hoge afgeschuinde kop, 0 vlak."""
    for d in delen(v): g.vlak(d, uit, diep, mat)
    w = v.buffer(-rand, join_style=2).simplify(.4)
    if soort == 1: [g.vlak(d, uit+1.2, 1, mat) for d in delen(w)]
    if soort == 2 and w.area > 4: g.vlak(w, uit+1, 1, mat); piramide(g, w.buffer(-.8, join_style=2).simplify(.4), uit+.9, 3.4, mat)
    if soort == 3: stomp(g, w, uit-.2, 5, min(4.4, rand*2.2), mat)


def boogwerk(g, m, groepen, af=None, tot=None, kop=0, uit=.8, voeg=.9, mat=BAK, over=(0, 0), diep=14, rand=2., achter=1):
    """Stenen tussen voeglijnen. Een groep is (voeglijnen, soort): soort None zijn bakstenen, een getal is een blok natuursteen.
    `af` gaat eraf, `tot` begrenst, `kop` is de lengte van een steen zodat brede lagen stootvoegen krijgen."""
    alles = []
    def deel(v, w, s0, s1):
        k = lambda q, s: (q[0][0]+(q[1][0]-q[0][0])*s, q[0][1]+(q[1][1]-q[0][1])*s); p = Polygon([k(v, s0), k(v, s1), k(w, s1), k(w, s0)]).buffer(0); p = p.intersection(tot) if tot is not None else p
        return p.difference(af) if af is not None else p
    for naden, soort in groepen:
        for i, (v, w) in enumerate(zip(naden, naden[1:])):
            l = (math.dist(*v)+math.dist(*w))/2; snee = [-over[0], 1+over[1]]
            if soort is None and kop:
                d = kop*(.5 if i % 2 else 1)
                while d < l*(1+over[0])-kop*.2: snee.append(1-d/l); d += kop
                snee = sorted(set(snee)); snee = [q for j, q in enumerate(snee) if not j or q-snee[j-1] > .04]
            for s0, s1 in zip(snee, snee[1:]):
                p = deel(v, w, s0, s1)
                for q in delen(p):
                    if q.area < 1: continue
                    alles.append(q); q = q.buffer(-voeg/2, join_style=2)
                    if q.is_empty: continue
                    if soort is None: [g.vlak(d, uit, diep, mat, klein=1.5) for d in delen(q)]
                    else: blok_(g, q, soort, uit+1, diep=diep, rand=rand)
    heel = unary_union([q.buffer(.05) for q in alles])
    if achter: [g.vlak(d, uit-1.2, diep-1, MORTEL) for d in delen(heel.simplify(.05))]
    if m is not None: m.gat.append(heel.buffer(.3))
    return heel


def venster_(g, m, vak, ruiten, uit=-5, mat=HOUT, lijst='k1.6+1.4 r1', roede=()):
    """Kozijn met een of meer ruiten in een opening die onder open is; `roede` geeft het aantal ruitjes (breed, hoog)."""
    m is not None and m.gat.append(box(*vak)); x0, y0, x1, y1 = vak; r = [box(*q) for q in ruiten]; g.vlak(vak, uit, 14, mat, [q.buffer(0) for q in r])
    for a, b, c, d in ruiten:
        g.vlak((a-1, b-1, c+1, min(d+1, y1)), uit-5, 14, GLAS); g.lijst([(a, d), (a, b), (c, b), (c, d)], lijst, uit-1, 0, mat, 4) if lijst else None
        if roede: [g.vlak((a+(c-a)*i/roede[0]-.6, b, a+(c-a)*i/roede[0]+.6, d), uit-2.6, 12, mat) for i in range(1, roede[0])]; [g.vlak((a, y-.6, c, y+.6), uit-2.8, 12, mat) for y in roede[1:]]


# ---- Mozaiek in het boogveld ----
def tegel(g, v, veld, mat, uit=0, voeg=.7, diep=12):
    for d in delen(Polygon(v).intersection(veld)):
        e = d.buffer(-voeg/2, join_style=2); [g.vlak(q, uit, diep, mat, klein=.8) for q in delen(e)]


def cassette(g, veld, cel, uit, schuin=(3.4, 2.6), hoog=(3., 2.2), mat=N):
    """Een cel met schuin oplopende kanten, een vlakke rand en een blokje in het midden; langs de rand van het veld afgesneden."""
    v = Polygon(cel).buffer(-.25, join_style=2); a = v.buffer(-schuin[0], join_style=2); b = a.buffer(-schuin[1], join_style=2)
    if veld.contains(v): stomp(g, v, uit, hoog[0], schuin[0], mat)
    else: [g.vlak(d, u, 6, mat, klein=1) for w, u in ((v, uit+.6), (v.buffer(-schuin[0]*.5, join_style=2), uit+hoog[0]*.5), (a, uit+hoog[0])) for d in delen(w.intersection(veld))]
    [g.vlak(d, uit+hoog[0]+hoog[1], 6, mat, klein=1) for d in delen(b.intersection(veld))]


def blokjes(g, veld, x, y, s=14.5, uit=0):
    """Baksteen in een patroon van staande kubussen: ruiten van twee stenen in drie richtingen."""
    h, a, b = (s, 0), (s/2, s*.89), (-s/2, s*.89); x0, y0, x1, y1 = veld.bounds; P = lambda o, *v: (o[0]+sum(k*q[0] for k, q in v), o[1]+sum(k*q[1] for k, q in v))
    for i in range(-14, 15):
        for j in range(-14, 15):
            o = (x+1.5*s*i, y+s*.89*i+2*s*.89*j)
            if not (x0-2*s < o[0] < x1+2*s and y0-2*s < o[1] < y1+2*s): continue
            for k in (0, .5):
                tegel(g, [P(o, (k, h)), P(o, (k+.5, h)), P(o, (k+.5, h), (1, a)), P(o, (k, h), (1, a))], veld, GEEL, uit); q = P(o, (1, a)); tegel(g, [P(q, (k, b)), P(q, (k, b), (1, h)), P(q, (k+.5, b), (1, h)), P(q, (k+.5, b))], veld, GEEL, uit)
                tegel(g, [P(o, (k, a)), P(o, (k+.5, a)), P(o, (k+.5, a), (1, b)), P(o, (k, a), (1, b))], veld, BAK, uit)
    [g.vlak(d, uit-1, 13, MORTEL) for d in delen(veld)]


def masker_(g, x, y, h, uit, baard=1., ring=0, haar='krul', vrouw=0):
    """Een kop op een sluitsteen, met daaronder een baard of bladeren."""
    kop(g, x, y, h, uit, haar, baard=baard*.6 if not vrouw else 0, vrouw=vrouw); r = h*.2
    for i in range(3):
        for s in (-1, 1): bloemblad(g, x+s*h*(.14+.09*i), y+h*(.52-.03*i), h*baard*(1.05-.24*i), h*.24, 180-s*(4+9*i), h*.12, uit, .8)
    bloemblad(g, x, y+h*.5, h*baard*1.16, h*.26, 180, h*.18, uit, .8)
    if ring: g.boog(x, y+h*.62+r*.5, r, f't{h*.09}+{h*.09}', uit+h*.22, 450, 90)


@blad('041L', 'Venstertogen in de trant van de Hollandse renaissance: vierentwintig voorbeelden met blokken natuursteen en boogvelden in mozaïek', (16, -6), 1470)
def _(b, H):
    g = Gevel(b, H); W = lambda vak, n, k=3.6: Muur(g, vak, n, (vak[3]-vak[1])/n*k, BAK)

    # 1 en 2: strekken met blokken.
    c = 159; m = W((81, 101, 237, 163), 16); L = [((110.5, 145), (103, 123)), ((125.5, 145), (121, 123)), ((151.5, 145), (151, 123)), ((166.5, 145), (167, 123))]
    boogwerk(g, m, [([L[0], L[1]], 1), (waaier(L[1], L[2], 6), None), ([L[2], L[3]], 2), (spiegel_(waaier(L[1], L[2], 6), c), None), (spiegel_([L[0], L[1]], c), 1)], rand=2.4); venster_(g, m, (110.5, 145, 207.5, 164), [(117, 150.5, 202, 164)]); m.klaar()
    c = 347.5; m = W((270, 104, 425, 167), 16); x = Metsel.segment(None, 299, 396, 148.5, 137.5); onder = Polygon([*cirkelboog(x[0], x[1], x[2], 90+x[3], 90-x[3], stap=2), (396, 200), (299, 200)]); L = [((299, 150), (289, 121)), ((312, 150), (304, 121)), ((341, 150), (340, 121)), ((354, 150), (355, 121))]
    boogwerk(g, m, [([L[0], L[1]], 1), (waaier(L[1], L[2], 7), None), ([L[2], L[3]], 1), (spiegel_(waaier(L[1], L[2], 7), c), None), (spiegel_([L[0], L[1]], c), 1)], onder, over=(.3, 0)); venster_(g, m, (299, 150, 396, 168), [(305.5, 154, 390, 168)]); m.klaar()

    # 3 tot 5: segmentboog en korfbogen.
    c = 536; m = W((459, 107, 613, 169), 16); e = Ellips(c, 232, 95, 95, 97, 97); q0 = Metsel.segment(None, 488, 584, 150, 137); q1 = Metsel.segment(None, 480, 592, 138, 119.5); N_ = lambda f: tuple((a+(k-a)*f, 0) for a, k in ((488, 584), (480, 592)))
    pt = lambda q, f: (lambda t: (q[0]+q[2]*math.cos(t), q[1]-q[2]*math.sin(t)))(math.radians(90+q[3]-2*q[3]*f)); nd_ = lambda f: (pt(q0, f), pt(q1, f)); G = lambda f0, f1, n: [nd_(f0+(f1-f0)*i/n) for i in range(n+1)]
    boogwerk(g, m, [(G(0, .1, 1), 1), (G(.1, .455, 9), None), (G(.455, .545, 1), 2), (G(.545, .9, 9), None), (G(.9, 1, 1), 1)]); venster_(g, m, (488, 151, 585, 170), [(494, 156.5, 579.5, 170)]); m.klaar()
    m = W((647, 108, 803, 169), 16); e = Ellips(725.5, 139.5, 47.5, 16.5, 62, 32); boogwerk(g, m, [(e.groep(180, 94, 14), None), (e.groep(94, 86, 1), 0), (e.groep(86, 0, 14), None)]); venster_(g, m, (677, 151, 774, 170), [(681.5, 156.5, 767.5, 170)]); m.klaar()
    c = 916; m = W((836, 107, 992, 169), 16); e = Ellips(c, 150, 49, 28, 65, 44); t = [180, 163, e.hoek(873, 117), e.hoek(885, 112), e.hoek(910.5, 106), e.hoek(921.5, 106)]; half = [(e.groep(t[0], t[1], 1), 1), (e.groep(t[1], t[2], 6), None), (e.groep(t[2], t[3], 1), 1), (e.groep(t[3], t[4], 6), None)]
    boogwerk(g, m, [*half, (e.groep(t[4], t[5], 1), 2), *[(spiegel_(a, c), s) for a, s in half]]); venster_(g, m, (867, 150.5, 965, 170), [(872, 155.5, 959, 170)]); m.klaar()

    # 6 tot 8: korfbogen en een gebroken boog op aanzetstenen.
    def aanzet(m, x0, x1, y0, y1, uit=3): m.gat.append(box(x0+1, y0, x1-1, y1)); g.kroon(x0+2.4, x1-2.4, y1, f'r{y1-y0-3.4} k2+1.4 r1.4+1', uit, links=2, rechts=2, diep=14); blok_(g, box(x0+3, y0+3.6, x1-3, y1-.4), 1, uit-.4, rand=1.2)
    c = 159; m = W((81, 190, 236, 265), 20); e = Ellips(c, 243, 48, 26, 64, 43); t = [e.hoek(*q) for q in ((100, 225), (106, 216), (125, 207), (137, 203), (153, 200), (165, 200))]; half = [(e.groep(180, t[0], 4), None), (e.groep(t[0], t[1], 1), 1), (e.groep(t[1], t[2], 5), None), (e.groep(t[2], t[3], 1), 1), (e.groep(t[3], t[4], 4), None)]
    boogwerk(g, m, [*half, (e.groep(t[4], t[5], 1), 1), *[(spiegel_(a, c), s) for a, s in half]]); venster_(g, m, (111, 243.5, 207, 266), [(117, 249, 202, 266)]); aanzet(m, 93, 112.5, 243, 252); aanzet(m, 205.5, 225, 243, 252); m.klaar()
    m = W((270, 194, 612, 267), 19)
    for c, dy in ((366, 0), (520, 1.6)):
        Y = lambda *v: [tuple((c+x, y+dy) for x, y in q) for q in v]; A = Y(((-48, 238), (-65, 240)), ((-48, 232.5), (-65, 228)), ((-18, 215), (-24, 198)), ((-5, 215.4), (-8, 195)), ((5, 215.4), (8, 195)))
        tip = Polygon([p for v in (A[1], A[2]) for p in v]); boogwerk(g, m, [([A[0], A[1]], 0), (waaier(A[1], A[2], 10), None), ([A[2], A[3]], 0), ([A[3], A[4]], 1), (spiegel_([A[2], A[3]], c), 0), (spiegel_(waaier(A[1], A[2], 10), c), None), (spiegel_([A[0], A[1]], c), 0)])
        venster_(g, m, (c-48, 249+dy, c+48, 268), [(c-42, 256+dy, c+43, 268)])
        for s in (-1, 1): x0, x1 = sorted((c+s*46.5, c+s*67)); aanzet(m, x0, x1, 240+dy, 249+dy); g.kroon(x0+2, x1-2, 254+dy, 'r1.6+1', 1, links=2, rechts=2, diep=6)
    m.klaar(); m = W((647, 196, 994, 272), 20)
    for c in (742, 896):
        e = Ellips(c, 248, 48, 30, 64, 48); t = [180, e.hoek(c-61, 233), e.hoek(c-42, 212), e.hoek(c-30, 206), e.hoek(c-7, 200), e.hoek(c+7, 200)]; half = [(e.groep(t[0], t[1], 1), 1), (e.groep(t[1], t[2], 6), None), (e.groep(t[2], t[3], 1), 1), (e.groep(t[3], t[4], 5), None)]
        boogwerk(g, m, [*half, (e.groep(t[4], t[5], 1), 1), *[(spiegel_(a, c), s) for a, s in half]]); venster_(g, m, (c-48, 248, c+48, 273), [(c-43, 254, c+43, 273)]); aanzet(m, c-67, c-46.5, 248, 260); aanzet(m, c+46.5, c+67, 248, 260)
    m.klaar()

    # 9 tot 12: waaiers van stenen boven een, twee of drie kleine bogen.
    def schulp(*p): return Polygon([*p, (p[-1][0], p[-1][1]+60), (p[0][0], p[0][1]+60)]).buffer(0)
    def boogje(x0, x1, y, top, n=2.5): q = Metsel.segment(None, x0, x1, y, top); return cirkelboog(q[0], q[1], q[2], 90+q[3], 90-q[3], stap=n) if y-top < (x1-x0)/2 else cirkelboog((x0+x1)/2, y, (x1-x0)/2, 180, 0, y-top, 5)
    def lat(m, vak, y0, ruiten, leden_='r3+3 k3+2.4 r3'):
        """Een geprofileerd kozijn onder het metselwerk."""
        m.gat.append(box(*vak)); g.vlak(vak, 0, 14, N, [box(*q) for q in ruiten])
        for a, y, e_, z in ruiten: g.lijst([(a, z), (a, y), (e_, y), (e_, z)], leden_, 0, 0, N, 3); g.vlak((a-1, y-1, e_+1, z), -8, 14, GLAS); g.lijst([(a+3, z), (a+3, y+3), (e_-3, y+3), (e_-3, z)], 'r3+3', -8, 0, HOUT)
    c = 218; m = W((80, 291, 355, 402), 15); og = [(132, 402), (135, 395), (140, 389), (148, 384), (158, 381), (184, 381), (195, 378.5), (204, 373), (211, 366), (218, 357)]; onder = schulp(*og, *[(2*c-x, y) for x, y in og[::-1][1:]])
    S1, S2, S3, S4, K = ((117, 402), (91, 358)), ((131, 402), (104, 351)), ((159, 381), (143, 325)), ((177, 381), (163, 320)), ((209, 371), (206, 291)); T = lambda v, y, f=None: tot_y(v, y)
    half = [([S1, S2], 0), (waaier(S2, (S3[0], (147.5, 341)), 6), None), ([T(S3, 390), T(S4, 390)], 0), (waaier(T((S4[0], (163, 321)), 390), T((K[0], (206.8, 319)), 390), 6), None)]
    boogwerk(g, m, [*half, ([T(K, 390), T(spiegel_([K], c)[0], 390)], 0), *[(spiegel_(a, c), s) for a, s in half]], onder, kop=25); lat(m, (133, 402, 301, 421), 402, [(142, 411, 292, 421)]); m.klaar()
    c = 519.5; m = W((376, 295, 661, 405), 15); onder = box(300, 393, 800, 500); S1, S2, S3, S4, K = ((423, 405), (402, 363)), ((436, 393), (420, 357)), ((467, 393), (452, 338)), ((481.5, 393), (473, 331)), ((512, 393), (508, 295))
    half = [([S1, tot_y(S2, 405)], 0), (waaier(S2, (S3[0], (457, 351)), 5), None), ([S3, S4], 0), (waaier((S4[0], (473.4, 333)), (K[0], (509.6, 331)), 5), None)]
    boogwerk(g, m, [*half, ([K, spiegel_([K], c)[0]], 0), *[(spiegel_(a, c), s) for a, s in half]], onder, kop=25); m.gat.append(box(425, 391, 614, 406)); lat(m, (428, 394, 611, 414), 394, [(439, 404.5, 600, 414)], 'r3+2 r2.6+2 k3+2 r3'); m.klaar()
    c = 837; m = W((684, 296, 991, 407), 15); sb = boogje(749, 829, 407, 394); onder = unary_union([schulp(*sb), schulp(*[(2*c-x, y) for x, y in sb[::-1]])]); S1, S2, S3, S4, K = ((735, 407), (698, 349)), ((749, 407), (719, 349)), ((775, 396), (755, 331)), ((790, 394), (777, 334)), ((829, 407), (824.5, 296))
    half = [([S1, S2], 0), (waaier((S2[0], (720.6, 352)), tot_y((S3[0], (761.5, 352)), 407), 6), None), ([tot_y(S3, 407), tot_y(S4, 407)], 0), (waaier(tot_y((S4[0], (778, 338)), 407), (K[0], (826.2, 338)), 7), None)]
    boogwerk(g, m, [*half, ([K, spiegel_([K], c)[0]], 0), *[(spiegel_(a, c), s) for a, s in half]], onder, kop=25); lat(m, (749, 407, 925, 429), 407, [(757, 415.5, 830, 429), (844, 415.5, 917, 429)]); m.klaar()
    c = 217; m = W((80, 428, 354, 588), 21); sb = boogje(131, 209, 552, 539); onder = unary_union([schulp(*sb), schulp(*[(2*c-x, y) for x, y in sb[::-1]])]); S1, S2, S3, S4, K = ((114.5, 552), (94, 514)), ((132, 552), (109, 507)), ((160, 541), (144, 479)), ((177, 541), (163, 474)), ((209, 552), (204, 428))
    half = [([S1, S2], 0), (waaier((S2[0], (111, 507)), tot_y((S3[0], (149, 498)), 552), 7), None), ([tot_y(S3, 552), tot_y(S4, 552)], 0), (waaier(tot_y((S4[0], (163.4, 476)), 552), (K[0], (206.4, 473)), 7), None)]
    boogwerk(g, m, [*half, ([K, spiegel_([K], c)[0]], 0), *[(spiegel_(a, c), s) for a, s in half]], onder, kop=25); m.gat.append(box(114.5, 552, 318, 589)); g.vlak((114.5, 552, 318, 589), 0, 14, N, [box(130, 565, 207, 590), box(224, 565, 302, 590)]); [venster_(g, None, (a, 565, a+77.5, 589), [(a+3.6, 568.6, a+74, 589)], -5) for a in (130, 224.3)]; m.klaar()

    # 13 en 14: korfbogen met een waterlijst om een boogveld.
    c = 519; m = W((375, 430, 662, 591), 21); e = Ellips(c, 542.5, 98, 67.5, 119, 89.5); buit = Ellips(c, 542.5, 119, 89.5, 132, 102.5); th = lambda x, y: e.hoek(x, y); t = [180, 170, th(443, 476), th(452, 470), 94, 86]
    half = [(e.groep(t[0], t[1], 1), 0), (e.groep(t[1], t[2], 9), None), (e.groep(t[2], t[3], 1), 0), (e.groep(t[3], t[4], 11), None)]; boogwerk(g, m, [*half, (e.groep(t[4], t[5], 1), 0), *[(spiegel_(a, c), s) for a, s in half]], uit=0); veld = e.binnen(); m.gat += [veld, buit.vlak(), box(414, 542, 624, 592)]
    g.lijst(buit.rand(0, n=60), 'r2+3 k3+3 r2.4-1 t4+3 r1.6-1', 0, 0, BAK, 14)
    for s in (-1, 1): x = c+s*126; m.gat.append(box(x-8, 542, x+8, 557)); g.kroon(x-6, x+6, 557, 'r7 k3+2 r3+1.4', 5, links=2, rechts=2, diep=14)
    g.vlak(veld, -2, 14, MORTEL)
    for i in range(-9, 10):
        for j in range(-1, 6):
            x, y = 511.4+13.5*i, 523-13.35*j; hw, hh = 6.75, 6.68; ruit4 = [(x-hw, y), (x, y-hh), (x+hw, y), (x, y+hh)]; tegel(g, ruit4, veld, GEEL if j % 2 == 0 else BAK, -1 if j % 2 == 0 else -1.6)
            x, y = x-hw, y+hh; op = j % 2 == 0; tegel(g, [(x-hw, y), (x, y-hh), (x+hw, y)], veld, BAK if op else GEEL, -1.6 if op else -1); tegel(g, [(x-hw, y), (x+hw, y), (x, y+hh)], veld, GEEL if op else BAK, -1 if op else -1.6)
    g.vlak((414, 546, 624, 591), 0, 14, N, [box(427, 559, 609, 599)]); g.kroon(414, 624, 549, 'r2 k2+1.6 r2+1', 1, links=2, rechts=2, diep=3); g.kroon(414, 621, 560.4, 'r1.6+1.4', 0, links=2, rechts=2, diep=3); venster_(g, None, (427, 559, 609, 591), [(435, 567, 508, 591), (528, 567, 600, 591)], roede=(5, 584)); m.klaar()
    c = 834; m = W((683, 431, 986, 592), 21); e = Ellips(c, 547, 99, 73, 113, 86); buit = Ellips(c, 547, 119, 92, 135, 107); veld = e.binnen(); m.gat += [Ellips(c, 547, 1, 1, 119.6, 92.6).buiten(593), buit.vlak()]
    boogwerk(g, m, [(e.groep(180, 0, 41), None)], uit=0); R = lambda n_, y, k=0: [(c-e.m[2*k], y)]+e.rand(k, n=60)+[(c+e.m[2*k], y)]; g.lijst(R(0, 592), 't4+2.6', 0, 0, N, 8); g.lijst(R(0, 592, 1), 'r1.4-2 t4.6+4', 1, 0, N, 14); [g.baksteen((x-7, 547, x+7, 592), 6, 16, (), 0, .9, BAK, 14) for x in (c-106, c+106)]
    g.lijst(buit.rand(0, n=60), 'r2+3 h4+2 r2+1 t5+2 r2-1 r1.4-2', 0, 0, BAK, 14)
    for s in (-1, 1): x = c+s*127; g.knop(x, 554, 9, 'r1.4+7 k2.6+2 r1.4-1.4 t3+2 r.6', 0, N, 14); [bol(g, x+5*math.cos(math.radians(60*i)), 554-5*math.sin(math.radians(60*i)), 2, 2, hoog=2.2, uit=8.6) for i in range(6)]
    g.vlak(veld, -8, 16, N)
    for i in range(-5, 6):
        for j in range(4): x, y = 834+21.1*i, 538.5-20.6*j; cassette(g, veld, [(x-10.5, y-10.3), (x+10.5, y-10.3), (x+10.5, y+10.3), (x-10.5, y+10.3)], -7.4)
    g.vlak((c-99, 547, c+99, 592), -2, 14, N, [box(745, 560, 922, 599)]); g.kroon(c-99, c+99, 559, 'r1.4+1.4 r9 k2+2 r1.4', -2, links=0, rechts=0, diep=3); venster_(g, None, (745, 560, 922, 592), [(754, 567, 826, 592), (841, 567, 913, 592)], -7, roede=(5, 585)); m.klaar()

    # 15: boog in een verdiept vak tussen twee penanten, met een engelenkop.
    c = 255; y0 = 722; m = W((80, 613, 432, 783), 23); vak = box(137, 646, 372, 784); m.gat.append(vak); f = W((137, 646, 372, 783), 19)
    e = Ellips(c, y0, 92, 48, 118, 75); t = [180, e.hoek(146, 693), e.hoek(154, 682), e.hoek(191, 659), e.hoek(204, 653), e.hoek(249, 648), e.hoek(261, 648)]; half = [(e.groep(t[0], t[1], 4), None), (e.groep(t[1], t[2], 1), 1), (e.groep(t[2], t[3], 6), None), (e.groep(t[3], t[4], 1), 1), (e.groep(t[4], t[5], 7), None)]
    i0 = len(b.d); boogwerk(g, f, [*half, (e.groep(t[5], t[6], 1), 2), *[(spiegel_(a, c), s) for a, s in half]], kop=27, uit=1.4, tot=box(137.4, 640, 371.6, 800)); f.gat.append(box(163, 733, 347, 784)); f.klaar(diep=12)
    achteruit(b, i0, 6)
    venster_(g, None, (163.4, 733, 346.6, 783), [(177, 750, 247, 783), (262, 750, 333, 783)], -12, roede=(3, 771)); g.vlak((163, 733, 347, 747), -9, 14, N); g.kroon(163.4, 346.6, 749.6, 'r2+1.6 k1.6+1', -9, links=0, rechts=0, diep=12)
    for x0, x1 in ((80, 137), (372, 432)):
        for k in (0, 1): a = x0+1+k*(x1-x0)/2; m.steen((a, 674, a+(x1-x0)/2-2, 687.4), 1); g.vlak((a+1.6, 675.6, a+(x1-x0)/2-3.6, 685.8), 3, 2)
        m.gat.append(box(x0, 730, x1, 748)); g.vlak((x0, 730, x1, 748), 1, 18); g.kroon(x0, x1, 749, 'r2+1.4 r1', 1, links=2, rechts=2, diep=6)
        for xa in ([x1] if x0 < 100 else [x0+3, x1-1]): g.knop(xa, 738, 7, 't2+7 r1.4-2 r1+.6', 1); steel(g, voluut(xa, 738, 5.6, 1 if xa > x0+9 else -1, 90, 1.5, 26), 1, .7, 7.8)
        g.vlak((x0+(0 if x0 < 100 else 6), 732.6, x1-6, 742.6), 4, 6); n = int((x1-x0-9)/7); [bol(g, x0+(6 if x0 > 100 else 3)+7*(i+.5), 737.6, 1.9, 5, draai=38, hoog=2, uit=4) for i in range(n)]
    m.klaar(); u = -5.4; kop(g, 254, 694, 17, u, 'krul')
    vleugel(g, 247, 701, 38, 24, -1, u, 26); vleugel(g, 261, 701, 38, 24, 1, u, 26)
    for i in range(4):
        for s in (-1, 1): bloemblad(g, 254+s*(3+2.6*i), 703+.6*i, 25-4.6*i, 7, 180-s*(4+13*i), 3, u+.6*(3-i), .7)
    bloemblad(g, 254, 703, 29, 8, 180, 4, u+1, .7)

    # 16: boog in een geprofileerde lijst, met een gebogen en een rechte toog.
    c = 616; m = W((454, 621, 779, 790), 23); y0 = 726; e = Ellips(c, y0, 94.5, 48, 112, 66); veld = e.binnen()
    rl = [((495+105*i/11, 651), (481+105*i/11, 621)) for i in range(12)]; rl[-1] = ((611, 651), (599, 621)); boogwerk(g, m, [(rl, None), (spiegel_(rl, c), None), ([rl[-1], spiegel_([rl[-1]], c)[0]], 0)], uit=.8)
    m.gat.append(box(478, 635, 754, 651)); g.lijst([(492, 789), (492, 650), (740, 650), (740, 789)], 'r2+2 k4+3 r2-1 t3+2 r2-1.4 r1.4+1', 0, 0, BAK, 14); m.gat += [box(478, 635, 492, 790), box(740, 635, 754, 790)]
    g.vlak([(597, 621), (635, 621), (624, 652), (608, 652)], 6, 6); masker_(g, 616, 632, 17, 6, .5)
    m.gat += [e.buiten(), box(504, 726, 728, 790)]; leg = [(x0, x1) for x0, x1 in ((504, 521.6), (710.6, 728))]
    boogwerk(g, None, [(e.groep(180, 0, 31), None)], uit=0); g.lijst(e.rand(1, n=60), 'r1.8+2.4 r.6', 0, 0, BAK, 4); g.lijst([(521.5, 789), *e.rand(0, n=60), (710.5, 789)], 'r2+1 t4+3 r1.4-1.6 r2-1', 0, 0, BAK, 14)
    for x0, x1 in leg: g.baksteen((x0, 726, x1, 789), 8, 20, (), 0, .9, BAK, 14)
    g.vlak(veld, -4, 14, MORTEL); s = 14.6
    for i in range(-7, 7):
        for j in range(4):
            x, y = c+s*i, y0-s*(j+1); M = (x+s/2, y+s/2); A, B_, C, D = (x, y), (x+s, y), (x+s, y+s), (x, y+s); w = (i+j) % 2
            for k, d in enumerate(((A, B_, M), (B_, C, M), (C, D, M), (D, A, M))): tegel(g, d, veld, GEEL if k % 2 == w else BAK, -3)
    g.vlak((521.6, 726, 710.4, 789), -4, 14, N, [box(528, 761, 703, 799)]); g.kroon(521.6, 710.4, 735, 'r2+1 k3+3 r1.4+1 r1', -4, links=0, rechts=0, diep=6)
    st = [((x+17, 754), (x, 735)) for x in (522, 540, 548.4, 556.8, 565.2, 573.6, 582, 590.4, 599)]; st[-1] = ((610, 754), (600, 735)); st[0] = ((524, 754), (522, 735)); boogwerk(g, None, [([st[0], st[1]], 0), (st[1:], None), ([st[-1], spiegel_([st[-1]], c)[0]], 0), (spiegel_(st[1:], c), None), (spiegel_([st[0], st[1]], c), 0)], uit=-2.6, diep=12)
    masker_(g, 616, 741, 11, 1, .35); g.kroon(524, 708, 761, 'r2+1 k3+2.4 r2', -4, links=0, rechts=0, diep=6); venster_(g, None, (528, 761, 703, 789), [(543, 768, 608, 789), (624, 768, 689, 789)], -9, roede=(4,)); m.klaar()

    # 17 en 18: twee andere boogvelden.
    c, y0 = 893, 690; veld = Ellips(c, y0, 1, 1, 92, 55).buiten(); g.vlak(veld, -1, 10, MORTEL)
    for i in range(-4, 5):
        for j in range(5):
            x, y = 881+28*i, 682.8-13.8*j; h = 6.9; tegel(g, [(x-7, y), (x, y-h), (x+7, y)], veld, GEEL, .4); tegel(g, [(x-7, y), (x+7, y), (x, y+h)], veld, BAK); tegel(g, [(x, y-h), (x+28, y-h), (x+21, y), (x+7, y)], veld, BAK); tegel(g, [(x+7, y), (x+21, y), (x+28, y+h), (x, y+h)], veld, GEEL, .4)
    y0 = 791; veld = Ellips(c, y0, 1, 1, 92, 68).buiten(); g.vlak(veld, -1, 10)
    for i in range(-8, 9):
        for j in range(-1, 6):
            if (i+j) % 2: continue
            x, y = 879.5+13.75*i, 777.5-13.3*j; cassette(g, veld, [(x-13.7, y), (x, y-13.3), (x+13.7, y), (x, y+13.3)], -.6, (3.2, 1.8), (3, 1.6))

    # 19 en 20: grote togen met een masker op de sluitsteen, onder een kroonlijst.
    def grote(vak, lagen_, c, S1, S2, S3, S4, K, tA, tB, onder, snede, kroon_, breek, hoofd, nA=6, nB=7):
        x0, y0, x1, y1 = vak; m = W(vak, lagen_); half = [(waaier(tot_y((S2[0], tA[0]), onder.bounds[3]-20), tot_y((S3[0], tA[1]), onder.bounds[3]-20), nA), None), (waaier(tot_y((S4[0], tB[0]), onder.bounds[3]-20), tot_y((K[0], tB[1]), onder.bounds[3]-20), nB), None)]
        boogwerk(g, m, [*half, *[(spiegel_(a, c), s) for a, s in half]], onder, kop=30)
        def steen(v, w, delen_, soort):
            """Een lange steen, dwars verdeeld in blokken met een afgeschuinde kop."""
            Y = onder.bounds[3]-20; heel = Polygon([tot_y(v, Y)[0], v[1], w[1], tot_y(w, Y)[0]]).difference(onder); m.gat.append(heel.buffer(.3)); [g.vlak(d, 2, 16) for d in delen(heel.buffer(-.4, join_style=2))]; k = lambda q, s: (q[0][0]+(q[1][0]-q[0][0])*s, q[0][1]+(q[1][1]-q[0][1])*s)
            for a, e_ in delen_:
                p = Polygon([k(v, a), k(v, e_), k(w, e_), k(w, a)]).intersection(heel).buffer(-3.2, join_style=2).simplify(.4)
                if soort == 'vlak': g.vlak(p, 4.4, 1)
                else: stomp(g, p, 2, 2, 2); g.vlak(p.buffer(-3, join_style=2), 3, 1) ; stomp(g, p.buffer(-3.4, join_style=2), 4, 4, 4.6)
        for sp in (0, 1):
            sg = (lambda v: spiegel_([v], c)[0]) if sp else (lambda v: v); steen(sg(S1), sg(S2), ((-.1, snede), (snede, 1)), 'vlak'); steen(sg(S3), sg(S4), ((-.1, .5), (.5, 1)), 'kop')
        kk = spiegel_([K], c)[0]; sl = Polygon([K[0], K[1], kk[1], kk[0]]); sl = sl if hoofd == 'vrouw' else sl.union(Polygon([K[0], kk[0], (c, onder.bounds[3])]).intersection(box(0, 0, 2000, K[0][1]+9))); m.gat.append(sl.buffer(.3)); g.vlak(sl, 4, 16); p = sl.buffer(-3, join_style=2).simplify(.5); g.vlak(p, 5.4, 1); g.lijst(list(p.exterior.coords)[:-1] if not p.exterior.is_ccw else list(p.exterior.coords)[:-1][::-1], 'r1.4+1.4', 4.4, 1)
        yk, led = kroon_; g.kroon(x0, x1, yk, led, 0, links=0, rechts=0, diep=16); g.kroon(breek[0], breek[1], yk, led, 6, links=2, rechts=2, diep=6); return m
    q = boogje(158, 322, 977, 955); onder = schulp(*q, *[(644-x, y) for x, y in q[::-1][1:]]); m = grote((80, 839, 567, 1015), 20, 322, ((158, 976), (98, 874)), ((187, 963), (145, 874)), ((227, 957), (195, 860)), ((257, 957), (238, 860)), ((305, 969), (300, 839)), ((147, 876), (201, 876)), ((239, 861), (300.8, 861)), onder, .57, (839, 'r5+4 r1.6 k3+3 r1.4+2 r6+1 o6+5 r2.4+1'), (290, 356), 'baard')
    m.gat.append(box(158, 979, 486, 1031)); g.vlak((158, 979, 486, 1029), 0, 14, N, [box(178, 999, 312, 1040), box(331, 999, 467, 1040)]); [venster_(g, None, (a, 999, e_, 1029), [(a+3, 1002, e_-3, 1029)]) for a, e_ in ((178, 312), (331, 467))]; masker_(g, 322, 878, 36, 5.4, .95, 1); [bloemblad(g, 322+s*(4+4.6*i), 861+2*i, 14, 8, s*(8+17*i), 3.4, 6, .7) for i in range(3) for s in (-1, 1)]; m.klaar()
    q = boogje(176, 462, 1223, 1185); onder = schulp(*q); m = grote((78, 1066, 562, 1268), 23, 319, ((176, 1223), (107, 1112)), ((204, 1209), (160, 1112)), ((240, 1197), (206, 1097)), ((269, 1189), (252, 1097)), ((304, 1186), (301, 1066)), ((160.6, 1113), (211.4, 1113)), ((252.2, 1098), (302, 1098)), onder, .5, (1066, 'r4+4 r1.4 k2.6+3 r10+1 o5+5 r2+1'), (293, 346), 'vrouw', 6, 6)
    m.gat += [box(78, 1222, 562, 1237), box(177, 1236, 462, 1269)]; g.kroon(78, 562, 1237, 'r2+2 k3+3 r2-2 t3+3 r2-1 h3+3 r1.4', 0, links=0, rechts=0, diep=16); g.vlak((177, 1236, 462, 1268), 0, 14, N, [box(190, 1249, 311, 1290), box(326, 1249, 447, 1290)]); [venster_(g, None, (a, 1249, e_, 1268), [(a+3, 1252, e_-3, 1268)]) for a, e_ in ((190, 311), (326, 447))]
    kop(g, 319.5, 1100, 31, 5.4, 'golf'); g.lijst(cirkelboog(319.5, 1101, 16.5, 168, 12, stap=9), 'r1.4+4 t3+2 r1', 5.4)
    for i in range(3):
        for s in (-1, 1): bloemblad(g, 319.5+s*(4+4*i), 1127-3*i, 30-4*i, 9, 180-s*(3+9*i), 4, 5.4, .6)
    bloemblad(g, 319.5, 1130, 36, 9, 180, 5, 6, .8); g.boog(319.5, 1137, 5.4, 't2.6+3', 8, 450, 90); bol(g, 319.5, 1137, 4, 4, hoog=4, uit=8); m.klaar()

    # 21 tot 23: grote ellipsbogen.
    c = 317; m = W((70, 1289, 560, 1435), 20); e = Ellips(c, 1405, 162, 1, 202, 101.5); boven = e.buiten(1500); bs = [boogje(*q) for q in ((155, 262, 1405, 1368), (270, 364, 1405, 1371), (372, 479, 1405, 1368))]; onder = unary_union([schulp(*q) for q in bs]+[box(262, 1405, 270, 1500), box(364, 1405, 372, 1500), box(0, 1411, 999, 1600)])
    S1, S1b, S2, S2b, K = ((154, 1408), (115, 1403)), ((161, 1392.5), (126, 1376)), ((203, 1372), (183, 1331)), ((227, 1369), (215, 1318)), ((306.5, 1371), (301.5, 1303)); half = [([S1, S1b], 3), (waaier(S1b, S2, 9), None), ([S2, S2b], 3), (waaier(tot_y(S2b, 1405), tot_y(K, 1405), 13), None)]
    boogwerk(g, m, [*half, ([K, spiegel_([K], c)[0]], 3), *[(spiegel_(a, c), s) for a, s in half]], onder, boven, kop=29, over=(.35, .25), rand=2.6); m.gat.append(box(154, 1411, 479, 1436)); venster_(g, None, (154, 1411, 479, 1435), [(160, 1424, 255, 1435), (269, 1424, 365, 1435), (378, 1424, 472, 1435)]); m.klaar()
    c = 786.5; m = W((589, 817, 982, 968), 20); e = Ellips(c, 921.5, 123.5, 60, 151.5, 89); t = [180, e.hoek(641, 902)-1, e.hoek(688, 850), e.hoek(707, 843), e.hoek(776.5, 832.6), e.hoek(796.5, 832.6)]; half = [(e.groep(t[0], t[1], 1), 1), (e.groep(t[1], t[2], 10), None), (e.groep(t[2], t[3], 1), 1), (e.groep(t[3], t[4], 11), None)]
    boogwerk(g, m, [*half, (e.groep(t[4], t[5], 1), 3), *[(spiegel_(a, c), s) for a, s in half]], rand=2.4); veld = e.binnen(); h = m.h
    for i in range(-3, 4):
        for cx, cy in ((c+58*i, m.laag(885)+h/2), (c+29+58*i, m.laag(915)+h/2), (c+29+58*i, m.laag(855)+h/2)):
            for k, hw in ((-2, 7.4), (-1, 15), (0, 22), (1, 15), (2, 7.4)):
                q = box(cx-hw, cy+k*h-h/2, cx+hw, cy+k*h+h/2).intersection(veld)
                if q.area > 12: [m.zone(list(d.exterior.coords), mat=GEEL, uit=.6) for d in delen(q)]
    m.gat.append(box(664, 924, 910, 969)); venster_(g, None, (664, 924, 910, 968), [(678, 938, 895, 968)], roede=(4,)); m.klaar()
    c = 785; m = W((588, 993, 982, 1163), 22); e = Ellips(c, 1114, 142, 1, 183, 104.5); boven = e.buiten(1500); bs = [boogje(*q) for q in ((640, 728, 1117, 1095), (742, 828, 1117, 1099), (842, 930, 1117, 1095))]; onder = unary_union([schulp(*q) for q in bs]+[box(0, 1117, 1900, 1600)])
    S1, S1b, S2, S2b, K = ((640, 1114), (602, 1114)), ((649, 1106), (609.5, 1082)), ((677, 1097), (642, 1042)), ((692, 1095), (668, 1032)), ((776, 1099), (771.5, 1010)); half = [([S1, S1b], 1), (waaier(S1b, S2, 6), None), ([tot_y(S2, 1117), tot_y(S2b, 1117)], 1), (waaier(tot_y(S2b, 1117), tot_y(K, 1117), 14), None)]
    boogwerk(g, m, [*half, ([K, spiegel_([K], c)[0]], 1), *[(spiegel_(a, c), s) for a, s in half]], onder, boven, kop=30, over=(.35, .25), rand=2.6); m.gat.append(box(627, 1117, 942, 1164)); venster_(g, None, (627, 1117, 942, 1163), [(641, 1129, 727, 1163), (742, 1129, 828, 1163), (841, 1129, 928, 1163)], roede=(3, 1147)); m.klaar()

    # 24: een rij bogen op pijlers, met blokjesmozaiek in de boogvelden en sierankers.
    g.kroon(588, 980, 1248, 'r2+3 r4+2 k4+3 r2-1 h5+4 r3+1 r12 r2+2 k4+3 r3+1 r3+1', 0, links=0, rechts=0, diep=20); wand = box(588, 1247, 980, 1442); m = W((588, 1241, 980, 1442), 29); m.gat.append(box(588, 1230, 980, 1248))
    for c in (526.5, 782.5, 1038.5):
        E0 = Ellips(c, 1345, 106, 78, 115.5, 88); X = Ellips(c, 1345, 116, 88.5, 140, 104); helft = box(c-128, 1200, c+128, 1500).intersection(wand)
        if c < 600 or c > 1000: helft = helft.intersection(box(588, 1200, 980, 1500))
        t = [X.hoek(c-129, 1306), X.hoek(c-96.5, 1268), X.hoek(c-64, 1250), 100]; half = [(X.groep(180, t[0], 1), 0), (X.groep(t[0], t[1], 7), None), (X.groep(t[1], t[2], 1), 0), (X.groep(t[2], t[3], 6), None)]
        boogwerk(g, m, [*half, (X.groep(t[3], 80, 1), 0), *[(spiegel_(a, c), s) for a, s in half]], tot=X.vlak().buffer(.1).intersection(helft), over=(.3, .3), uit=.2, kop=22); binnen = E0.binnen(1443).intersection(wand); m.gat.append(E0.buiten(1443).intersection(wand))
        p = [(c-106, 1442), *E0.rand(0, n=60), (c+106, 1442)]; p = [q for q in p if 588 <= q[0] <= 980]
        if c < 600 or c > 1000: rand_ = 588 if c < 600 else 980; yr = 1345-78*math.sqrt(1-((rand_-c)/106)**2); p = [(588, yr), *p] if c < 600 else [*p, (980, yr)]
        g.lijst(p, 'r2+1 k3+3 r1.4-1 t3+2 r1-2', 0, 6 if c < 600 else 7 if c > 1000 else 0, N, 14); vul = binnen.intersection(box(0, 1200, 2000, 1371)); panelen = []
        for s in (-1, 1):
            cp = c+s*50; pan = Polygon([(cp+42.5*math.cos(math.radians(a)), 1339-47*math.sin(math.radians(a))) for a in range(0, 360, 6)]).intersection(box(0, 1200, 2000, 1371)); panelen.append((cp, s, pan))
        PX = unary_union([Polygon(cirkelboog(cp, 1338, 57, 450, 90, stap=6)) for cp, s, pan in panelen]); alle = unary_union([pan for _, _, pan in panelen])
        for cp, s, pan in panelen:
            if pan.intersection(wand).area < 60: continue
            N1 = lambda a: ((cp+s*38*math.cos(math.radians(a)), 1338-38*math.sin(math.radians(a))), (cp+s*95*math.cos(math.radians(a)), 1338-95*math.sin(math.radians(a)))); gr = lambda a, e_, n: [N1(a+(e_-a)*i/n) for i in range(n+1)]; kant_ = vul.difference(alle).intersection(box(c, 0, 3000, 3000) if s > 0 else box(-900, 0, c, 3000))
            boogwerk(g, None, [(gr(-70, 15, 1), 0), (gr(15, 43, 5), None), (gr(43, 58, 1), 0), (gr(58, 73, 3), None), (gr(73, 112, 1), 0)], tot=kant_.intersection(Polygon([(cp, 1338), N1(-70)[1], (cp+s*120, 1300), N1(40)[1], (cp+s*60, 1200), N1(112)[1]]).buffer(0)), uit=-3)
            boogwerk(g, None, [(gr(112, 135, 4), None), (gr(135, 150, 1), 0), (gr(150, 168, 3), None)], tot=kant_.intersection(Polygon(cirkelboog(cp, 1338, 57, 450, 90, stap=4))), uit=-3); blokjes(g, pan.intersection(wand), cp-3.5, 1299, uit=-4.4)
        voet = unary_union([Polygon([(cp, 1338), *[(cp+s*70*math.cos(math.radians(a)), 1338-70*math.sin(math.radians(a))) for a in range(168, 251, 4)]]) for cp, s, pan in panelen]).intersection(vul).intersection(box(c-30, 0, c+30, 3000)).difference(alle).buffer(.3).buffer(-.7); [g.vlak(d, -2, 14) for d in delen(voet) if d.area > 20]
        rest = vul.difference(alle).difference(PX).difference(unary_union([Polygon([(cp, 1338), (cp+s*200*math.cos(math.radians(112)), 1338-200*math.sin(math.radians(112))), (cp+s*400, 1000), (cp+s*400, 1338)]) for cp, s, pan in panelen])).intersection(box(c-60, 1200, c+60, 1335))
        if rest.area > 40:
            kp = lambda x: ((c+x*.92, 1286), (c+x, 1262)); boogwerk(g, None, [([kp(-8), kp(8)], 0), *[([kp(s*(8+(34-8)*i/4)) for i in range(5)], None) for s in (-1, 1)]], tot=rest, uit=-3); x0, y0, x1, y1 = rest.bounds; g.baksteen((x0, 1286.4, x1, 1319), 5, 22, [box(0, 1000, 2000, 1286.4)], -3, .9, BAK, 12, rest, rest=.02); [g.vlak(d, -4.2, 11, MORTEL) for d in delen(rest)]
        lijn = box(c-106, 1371, c+106, 1442).intersection(wand); x0, _, x1, _ = lijn.bounds; g.vlak(lijn, -4, 14, N, [box(c-92, 1384, c+92, 1500)])
        w = [(c-85, 1442), (c-85, 1391), (c+85, 1391), (c+85, 1442)]; w = [(min(980, max(588, x)), y) for x, y in w]; w = w if 588 < c < 980 else w[1:] if c < 588 else w[:3]; g.lijst(w, 'r2+1 k3+3 r2', -7, 0, HOUT, 14); g.vlak(box(c-86, 1390, c+86, 1442).intersection(wand), -13, 18, GLAS)
    for x in (654.5, 910.5):
        m.gat.append(Polygon([(x-22, 1306), (x+22, 1306), (x+12.6, 1345), (x+12.6, 1371), (x-12.6, 1371), (x-12.6, 1345)])); st = box(x-23, 1306, x+23, 1371).difference(unary_union([Ellips(c, 1345, 1, 1, 115.5, 88).buiten(1500) for c in (526.5, 782.5, 1038.5)])); [g.vlak(d, .6, 16) for d in delen(st)]
        u = 3; y = 1304+(4 if x > 700 else 0); I = STAAL; g.vlak((x-4, y-3, x+4, y+5), u+2, 3-u if u > 3 else 1, I); steel(g, [(x, y+4), (x, y+36)], 2.2, 1.6, u, 1.2, I); steel(g, [(x, y-2), (x, y-18)], 1.8, 1.4, u, 1.2, I)
        for s in (-1, 1):
            steel(g, f'{x+s*2},{y+4} B{x+s*4},{y+18},{x+s*5},{y+22},{x+s*11},{y+22}', 1.8, .8, u, 1.2, I); steel(g, [*pad(f'{x+s*1},{y-3} B{x+s*6},{y-9},{x+s*15},{y-12},{x+s*14.6},{y-20}'), *voluut(x+s*8.2, y-20, 6.4, -s, 0 if s > 0 else 180, 1.3, 26, .2)], 1.7, .9, u, 1.2, I); bol(g, x+s*8.2, y-20, 1.7, 1.7, hoog=2, uit=u, mat=I)
            steel(g, f'{x+s*14.4},{y-19} B{x+s*13},{y-26},{x+s*4.6},{y-28},{x+s*5.6},{y-34}', 1.7, 1.4, u, 1.2, I); steel(g, f'{x+s*5.6},{y-34} B{x+s*7},{y-39},{x+s*12},{y-39},{x+s*13},{y-34}', 1.5, .9, u, 1.2, I); bol(g, x+s*12.6, y-34, 2, 2.6, hoog=2.2, uit=u, mat=I)
    m.klaar()
