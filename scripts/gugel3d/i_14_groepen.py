"""Deel I, plaat 43: deur- en venstergroepen, van een open loggia tot een portaal met stoep en lantaarns."""
from i_13_tweelicht import *
from shapely.geometry import LineString


# ---- Hulpen ----
def dieper(g, f, doe, u=0., o=1.4):
    """Teken `doe` met `f` keer zoveel reliëf ten opzichte van het vlak `u`; het vooraanzicht blijft gelijk en zuilen blijven rond.
    Klein beeldhouwwerk (blad, ranken, kralen) wordt nog `o` keer zo bol, anders valt het weg."""
    i = len(g.b.d); doe(); T = lambda y: round(f*y+(f-1)*u if y <= 16-u else y+(f-1)*16, 2); M = [1, 0, 0, 0, 0, f, 0, (f-1)*u, 0, 0, 1, 0]

    def om(e):
        if isinstance(e, dict):
            m = e.get('m')
            if 'w' in e or m and m[4:8] != [0, 1, 0, 0]: return {'g': [e], 'm': M}
            return {**e, 'g': [om(q) for q in e['g']]}
        s, q = e[1], e[4]; e = list(e)
        if s == 0 and not any(e[5:7]): e[2:4] = T(e[2]), T(e[3])
        elif s == 4 and max(abs(v-q[1]) for v in q[1:-4:2]) < 3.2: a = T(q[1]); w = [round(a+(v-q[1])*f*o, 2) for v in q[1:-4:2]]; w += [max(T(v), max(w)+.4) for v in (q[-3], q[-1])]; e[4] = [v for x, y in zip(q[::2], w) for v in (x, round(y, 2))]
        elif s in (4, 7): e[4] = [T(v) if j % 2 else v for j, v in enumerate(q)]
        elif s in (6, 8, 12): e[3] = T(e[3])
        elif s in (9, 10): j = 3 if s == 9 else 2; e[4] = [*q[:j], T(q[j]), round(q[j+1]*f*(o if s == 9 and q[j+1] < 8 else 1), 2), *q[j+2:]]; e[6:] = [[round(v*f, 2) for v in e[6]] if isinstance(e[6], list) else e[6], *e[7:]] if len(e) > 6 else []
        elif s == 11: e[3] = T(e[3]); e[4] = [q[0], q[1], round((q[2] if len(q) > 2 else 1)*f*(o if max(q[:2]) < 2.6 else 1), 2), *q[3:]]
        else: return {'g': [e], 'm': M}
        return e
    g.b.d[i:] = [om(e) for e in g.b.d[i:]]


def dieper_vanaf(g, n, f, u=0.):
    """Hetzelfde voor wat er vanaf element `n` al getekend is."""
    los = g.b.d[n:]; del g.b.d[n:]; dieper(g, f, lambda: g.b.d.extend(los), u)


def vooruit(g, n, d):
    """Schuif wat er vanaf element `n` is getekend `d` naar de kijker, bijvoorbeeld een plattegrond uit de schaduw van de treden."""
    T = lambda y: round(y-d, 2)

    def om(e):
        if isinstance(e, dict): return {**e, 'g': [om(q) for q in e['g']]} if 'm' not in e and 'w' not in e else {'g': [e], 'm': [1, 0, 0, 0, 0, 1, 0, -d, 0, 0, 1, 0]}
        s, q = e[1], e[4]; e = list(e)
        if s == 0 and not any(e[5:7]): e[2:4] = T(e[2]), T(e[3])
        elif s in (4, 7): e[4] = [T(v) if j % 2 else v for j, v in enumerate(q)]
        elif s in (6, 8, 11, 12): e[3] = T(e[3])
        elif s in (9, 10): j = 3 if s == 9 else 2; e[4] = [*q[:j], T(q[j]), *q[j+1:]]
        else: return {'g': [e], 'm': [1, 0, 0, 0, 0, 1, 0, -d, 0, 0, 1, 0]}
        return e
    g.b.d[n:] = [om(e) for e in g.b.d[n:]]


def voegwerk(g, vak, lijnen, gat=None, uit=0, voeg=3., diep=4.2, bodem=3.4, rand=.9, mat=N):
    """Blokken met een schuin kantje en een open voeg: de bodem van de voeg ligt `bodem` achter het voorvlak."""
    for q in stenen_uit(vak, lijnen, gat):
        for k, v, d in ((0, uit-rand, diep), (rand, uit, .4-uit+rand)): [g.vlak(p, v, d, mat) for p in delen(q.buffer(-voeg/2-k, join_style=2))]
    m = box(*vak) if not hasattr(vak[0], '__len__') else Polygon(vak); m = m.difference(gat) if gat is not None else m; [g.vlak(d, uit-bodem, max(diep, bodem-uit+2), MORTEL) for d in delen(m.buffer(-.4, join_style=2))]


def ion(g, c, top, onder, b, uit, mat=N, diep=1, kanten=(1, -1)):
    """Ionisch kapiteel van voren: dekplaat, kussen met twee voluten en een eierlijst; b is de halve breedte van de schacht, `diep` de achterkant."""
    h = onder-top; r = h*.36; g.vlak((c-b*1.24, top, c+b*1.24, top+h*.16), uit+b*.5, diep, mat); g.vlak(Polygon([(c-b*1.2, top+h*.16), (c+b*1.2, top+h*.16), (c+b*1.1, top+h*.5), (c, top+h*.58), (c-b*1.1, top+h*.5)]), uit+b*.32, diep, mat)
    for s in kanten: krul(g, c+s*b*1.24, top+h*.16+r, r, s, 90, 2, .24, None, uit+b*.34, mat); g.knop(c+s*b*1.24, top+h*.16+r, r*.92, f'k{r*.2}+{r*.3} r{r*.7}', uit+b*.1, mat)
    n = 3 if b < 9 else 5; [bol(g, c+b*1.3*((i+.5)/n-.5), top+h*.62, b*.5/n, h*.12, h*.16, 0, b*.3, uit+b*.24, mat=mat) for i in range(n)]; g.vlak((c-b*.96, top+h*.5, c+b*.96, onder), uit, diep, mat); kap_(g, c-b*.96, c+b*.96, onder, f't{h*.12}+{h*.07}', uit, diep, mat)


def kolom(g, c, onder, top, r, orde, uit, kap, voet, rt=None, groef=0, mat=N):
    """Zuil met plint, Attische voet, schacht en kapiteel; de as staat `uit` voor de muur."""
    rt = rt or r*.86; b = r*1.34; p = voet*.34; v = voet-p; g.vlak((c-b, onder-p, c+b, onder), uit+b, min(14, b-uit), mat); g.draai(c, onder-p, r*1.16, f't{v*.36}+{r*.16} r{v*.08}-{r*.04} s{v*.2}+{r*.06} r{v*.08}-{r*.04} t{v*.28}+{r*.08}', uit, mat=mat)
    g.schacht(c, onder-voet, top+kap, r, rt, uit, groef, mat); ion(g, c, top, top+kap, rt, uit+rt*.7, mat, max(1, rt*1.2-uit)) if orde == 'ionisch' else g.kapiteel(orde, c, top+kap, top, rt, uit, mat)


def penning(g, x, y, r, uit, doe=None):
    """Een rond medaillon met een rand en eventueel een kop erin."""
    kring(g, x, y, r*.76, f'r{r*.08}+{r*.1} r{r*.16}-{r*.05}', uit); g.knop(x, y, r*.8, f'r{r*.76}+{r*.03}', uit-.4); doe and doe()


def klein_borst(g, x, y, h, kant, uit): profielkop(g, x, y-h*.12, h*.62, kant, uit, .1); bol(g, x-kant*h*.06, y+h*.36, h*.34, h*.14, h*.16, 0, h*.14, uit)


def fig_1(g):
    # 1: open boogstelling op pilasters en zuilen, met twee kandelabers op de hoeken.
    c = 165; g.vlak((66.6, 190, 263.4, 251), 0, 24, N, [poort(c-41.6, c+41.6, 252, 248.4)]); kap_(g, 66.6, 263.4, 191, 'r1.6+1 h3+4 r1+7.6 r4.4+.8 r1.2+.8 k2+2.4 r1.6+.8', 0, 24); g.boog(c, 248.4, 41.6, 'r3.6+1 r4+.8 r1+.8 h2+1.4 r1.6+.8', 0, onder=251)
    wigsteen(g, (c-8, c+8), (c-5.4, c+5.4), [(8, 185), (7.6, 190), (5.4, 207)], 22); [wigsteen(g, (c+s*4.4-1.6, c+s*4.4+1.6), (c+s*3-1, c+s*3+1), [(9, 187), (6.6, 205)], 1) for s in (1, -1)]
    for x in (91.6, 238.4): kring(g, x, 216.6, 13, 'r1+1 r1.6+.6 k1.6+.6', 0); g.knop(x, 216.6, 13.2, 'r5-1.4 r1+1.4 r1-.6 r4', .4); g.samen(lambda: [bol(g, x+10.4*math.cos(math.pi*i/6), 216.6-10.4*math.sin(math.pi*i/6), 2, 1.3, 1.3, 90-30*i, 1.4, -1) for i in range(12)]); bloem(g, x, 216.6, 7, 8, .6)
    for s in (1, -1):
        a, b = sorted((c+s*42, c+s*98.4)); g.vlak((a, 250, b, 275.4), 0, 24); kap_(g, a, b, 260.6, 'r1.2+.8 h2+1.6 r1+4.4 r2.6+.8 r.8+.8 k1.6+1.4 r1+.6', 0, 24); kap_(g, a, b, 275.2, 'r3+.6 r2+.6 r.8+.8 k1.6+1 r1+.6', 0, 24)
        x = c+s*89; g.vlak((x-8, 280, x+8, 375), 0, 22); kap_(g, x-8, x+8, 283.4, 'r1.4+1 r1.6-.6 k2.6+2 r2.4+.8', 0, 22); kap_(g, x-8, x+8, 381.4, 'r1.6+2.4 t2.4+1 r1-1 t1.8+.6 r.8-.6', 0, 22)
        x = c+s*45; g.draai(x, 381.4, 9.4, 'r1.6 t2.4+.8 r1-1.4 t1.8+.8 r.8-.8', -8); g.schacht(x, 374.6, 283.4, 7.4, 6.2, -8); ion(g, x, 275.2, 285, 6.4, -4.6); g.vlak((x-7.4, 275.2, x+7.4, 277), 2, 20)
        # het gebeeldhouwde vak ertussen
        x = c+s*67.4; g.vlak((min(x-s*20, x+s*13), 275, max(x-s*20, x+s*13), 381.4), -12, 22, N, [box(x-7.4, 281.6, x+7.4, 374)]); g.vlak((x-7.4, 281.6, x+7.4, 374), -14, 20); rand_(g, (x-7.4, 281.6, x+7.4, 374), 'r.7+.8', -12, 0)
        def rank():
            for i in range(5):
                y = 285.6+17.6*i
                for k in (1, -1):
                    krul(g, x+k*3.9, y, 2.7, k, 90, 1.4, .3, aan=[(x+k*.4, y+5.6), (x+k*.8, y)], uit=-14); steel(g, [(x+k*.2, y+3.4), (x+k*4.6, y+6.6), (x+k*5.4, y+9.4), (x+k*3, y+13.4), (x, y+16)], .9, .7, -14, 1.2); krul(g, x+k*2.4, y+8.6, 1.7, -k, 90, 1.2, .34, uit=-14)
                bloemblad(g, x, y+14, 4, 2.4, 0, None, -14, .6)
        g.samen(rank)
        # de voetstukken en de dorpel
        for x, w in ((c+s*88.6, 10.4), (c+s*45, 10)):
            g.vlak((x-w, 388, x+w, 407), 0, 24); g.vlak((x-w-.8, 406.6, x+w+.8, 418), 1, 24); kap_(g, x-w-1.4, x+w+1.4, 389.4, 'r1.4+.6 r1+.6 h1.6+1 r3+1 r1.4+.8', 0, 24)
    g.vlak((66.6, 388, 269.6, 418), -6, 24); g.kroon(44, 292, 389.4, 'r1.4+.6 r1+.6 h1.6+1 r3+1 r1.4+.8', -4, links=0, rechts=0, diep=24); g.vlak((66.6, 433, 269.6, 445), 0, 24); kap_(g, 66.6, 269.6, 434.6, 'r1.6+1 r1.4+.6 k2.4+3 r1+6.6 r4+.8 r1+.8 o4+3.6 r2+1', 0, 26)
    for x in (73, 257): kandelaar_(g, x)


def kandelaar_(g, x):
    """Een kandelaber op een blokje, met een schaal en twee hangende slingers."""
    g.vlak((x-8, 167.6, x+8, 177), 6, 14); piron(g, x, -4, [(9, 168), (9.2, 166.6), (8, 165.4), (7, 163), (6.4, 158), (5.4, 155.6), (5.6, 153), (4.4, 151), (4.6, 147), (6, 144), (7.2, 140), (6.8, 136.6), (4.6, 135), (4, 133), (5.2, 131), (4.4, 129), (3.6, 126), (3, 116), (3.4, 110), (6.4, 107), (9, 104.6), (10.6, 103.6), (10.6, 102.4), (0, 102.4)])
    [bloemblad(g, x+d, 165, 9, 4, d*3, 2, 2, .6) for d in (-4, 0, 4)]; [bloemblad(g, x+d, 151, 7, 3, d*2, 1.6, .6, .6) for d in (-3, 0, 3)]
    for s in (1, -1): steel(g, [(x+s*8, 103.4), (x+s*11, 103.6), (x+s*12, 106), (x+s*12, 109)], 1.3, 1.1, -4, 1.2); g.samen(lambda: [bol(g, x+s*12, 110.6+2.5*i, 1.4, 1.3, hoog=1.4, uit=-4) for i in range(7)])


def fig_2(g):
    # 2: het hoofdgestel in het groot, met het kapiteel van de zuil en dat van de pilaster, en de voet.
    L = 'r6.8 r9+1.6 r1.4+1 h3+2.2 r2.8+1 r22.4-5 r1.4+1 h3.6+3.4 r1.4+1 r8+17 r1.4+1 r1.8+1.4 o7.2+5.4 r2.4+1'
    g.kroon(105.4, 170, 523.4, L, 0, links=2, rechts=0, diep=26); g.kroon(174, 274.6, 523.4, L, 0, links=0, rechts=0, diep=26); g.vlak((104.6, 440, 143, 452.6), 0, 26); [g.vlak((a, 440, b, 452.6), 1.6, 1) for a, b in ((104.6, 117), (118.6, 131), (133, 139.4), (141, 143))]
    c = 125.6; g.vlak((106.4, 546, 145, 559), 0, 24); g.vlak((97, 522.8, 154, 526), 10, 24); kap_(g, 99, 152, 528.6, 'r1+.6 h1.8+2', 7, 24)
    for s in (1, -1):
        x = c+s*22.2; g.knop(x, 541.8, 12.4, 'k1.4+1 r9', 4, zak=22); krul(g, x, 541.8, 12.6, s, 90, 2.4, .15, None, 5, oog=1); steel(g, [(x, 529.2), (c, 531.4)], 1, 1, 5.4, 1.2)
    g.vlak(Polygon([(c-22, 528), (c+22, 528), (c+16, 535), (c, 536.4), (c-16, 535)]), 5, 24); g.vlak((c-14, 534, c+14, 543), 1.6, 24); [(bol(g, c+d*7.6, 540, 2.6, 3, 4, 0, 3, 2.6)) for d in (-1, 0, 1)]; [bloemblad(g, c+d*3.8, 536.4, 7.4, 1.8, 180, 1.8, 2.4, .8) for d in (-3, -1, 1, 3)]; kap_(g, c-15, c+15, 547.6, 't3+1.4 r1.4', 1.6, 24)
    g.vlak((217, 535, 264.6, 559), 0, 24); kap_(g, 217, 264.6, 536.4, 'r1+.6 k4.4+3 r1+1 r6.6+.8 r1.2+1.2', 0, 24); kap_(g, 217, 264.6, 549.6, 't3+1.6 r1', 0, 24)
    g.kroon(67.4, 84.6, 549.4, 'r8.4+6 r1.4 k2-1.6 h3-3.6 r1.6+.4 t6+4 r1.2+.6 h1-1 r8-.8', 0, links=2, rechts=0, diep=24)


def fig_3(g):
    # 3: poort met een grote boog en twee zijvensters boven elkaar, als een triomfboog.
    c = 515.4; X = lambda s, a, b: sorted((c+s*a, c+s*b)); r = 73.6; y = 293; boog_ = poort(c-r, c+r, 589, y); V = [box(X(s, 97, 166)[0], a, X(s, 97, 166)[1], b) for s in (1, -1) for a, b in ((196.6, 290.6), (313, 497.6))]
    g.vlak((c-190, 118, c+190, 505), 0, 26, N, [boog_, *V, *[Point(c+s*76.6, 211.6).buffer(14, quad_segs=10) for s in (1, -1)]]); [(ruit(g, q, -14, 4), g.vlak((q.bounds[0], q.bounds[1]+(q.bounds[3]-q.bounds[1])*(.36 if q.bounds[1] > 300 else .5)-1.6, q.bounds[2], q.bounds[1]+(q.bounds[3]-q.bounds[1])*(.36 if q.bounds[1] > 300 else .5)+1.6), -12.6, 18, HOUT), g.vlak((q.centroid.x-2, q.bounds[1], q.centroid.x+2, q.bounds[3]), -12, 18, HOUT)) for q in V]
    for s in (1, -1):
        for a, b in ((169.6, 192.6), (72.6, 95)):
            u, w = X(s, a, b); g.vlak((u, 193, w, 501), 4, 24) if a > 100 else g.vlak(box(u, 193, w, 501).difference(poort(c-95.6, c+95.6, 294, y)).difference(Point(c+s*76.6, 211.6).buffer(19)), 4, 24)
            kap_(g, u, w, 303.4, 'r1.4+1 h3+2.4 r2+.8 r.8+.6 k2+1.2 r1+.6', 4, 24); kap_(g, u, w, 311.4, 't2+1', 4, 24)
            # bovenin: het geprofileerde blok met een verdiept vakje en pijpen
            g.vlak((u, 146, w, 183), 5, 24, N, [box(u+3, 152, w-3, 158.4)]); verdiept(g, box(u+3, 152, w-3, 158.4), 5, 1.4); rand_(g, (u+3, 152, w-3, 158.4), 'r.8+.7', 5, 0); g.vlak((u-.4, 160.4, w+.4, 163), 6.4, 1); g.pijpen((u+.6, 163, w-.6, 181.4), 6, 7, 1.6, .16); g.vlak((u, 131, w, 142), 5, 24)
            [g.vlak(Polygon([(u+(w-u)*i/6, 181), (u+(w-u)*(i+1)/6, 181), (u+(w-u)*(i+.5)/6, 184)]), 6.6, 1) for i in range(6)]
            kap_(g, u, w, 147.6, 'r1.6+1 h2.4+2 r1+.8 r1.4+.6', 5, 24)
        # het voetstuk met een paneel
        u, w = X(s, 70, 190); g.vlak((u, 505, w, 589), 3, 24); kap_(g, u, w, 519.4, 'r12+1.4 r1-.6 h3.4-1.8 r1.6+.4', 3, 24); p = X(s, 94.6, 163.6); rand_(g, (p[0], 520.6, p[1], 558), 'r1.6-.0 h2.4+1.6 r1+.8 r1.4-.8 r1-.6', 3, 1); kap_(g, u, w, 588.6, 'r22.6+5 h4-3.4 r1.6-.6', 3, 24)
        x = c+s*76.6; kring(g, x, 211.6, 14, 'r1.4+1 h1.6+1.2 r1.6+.6', 0); g.knop(x, 211.6, 14.4, 'r14', -3)
    # doorlopende lijsten
    for a, b in ((347.4, 420), (611, 683.8)): kap_(g, a, b, 303.4, 'r1.4+1 h3+2.4 r2+.8 r.8+.6 k2+1.2 r1+.6', .6, 24, links=0, rechts=0); kap_(g, a, b, 311.4, 't2+1', .4, 24, links=0, rechts=0); g.kroon(a, b, 501.4, 'r1.6+.8 r1-.6', .4, links=0, rechts=0, diep=1)
    for a, b in ((-164.4, -99.6), (-67.4, 67.4), (99.6, 164.4)): rand_(g, (c+a, 153.4, c+b, 178.6), 'r1.6+1.4 h1.6-.4 r1.4+.6', 0, 0)
    g.kroon(c-190, c+190, 147.6, 'r1.6+1 h2.4+2 r1+.8 r1.4+.6', 0, links=0, rechts=0, diep=2); kap_(g, c-191, c+191, 193.6, 'r3.6+1.4 r1+.6 k3+2.4 r2+1', 4, 26)
    g.boog(c, y, r, 'r2+1.2 r1.6+.8 h2+1 r7.6+.6 r1+1 k2+1 h3+1.6 r2+.8', 0); g.kroon(c-190, c+190, 132, 'r1.4+1', 5, links=2, rechts=2, diep=26); kap_(g, c-193, c+193, 131.4, 'r7+2 r8.4+8 r1+1 o4.6+3.4 r2+1', 5, 26); g.tanden(c-198.6, c+198.6, 124.4, 130.4, 66, 7, 3)
    wigsteen(g, (c-9.6, c+9.6), (c-6.6, c+6.6), [(13, 194.6), (13.4, 201), (9.6, 208), (8, 219)], 20); acanthus(g, c, 197, 215, 13, 10.4, 4, omlaag=1); [krul(g, c+s*7.4, 199.4, 2.6, s, 90, 1.3, .34, uit=13) for s in (1, -1)]


def fig_4(g):
    # 4: drielicht met een boog in het midden tussen pilasters vol rankwerk.
    c = 871.6; y = 200.4; r = 35.6; O = unary_union([poort(c-r, c+r, 371.6, y), box(778, 223, 825, 371.6), box(2*c-825, 223, 2*c-778, 371.6)]); g.vlak((757, 150, 986, 223.4), 0, 20, N, [O]); ruit(g, poort(c-r, c+r, 371.6, y), -12, 3); [ruit(g, q, -12, 3) for q in ((778, 223, 825, 371.6), (2*c-825, 223, 2*c-778, 371.6))]
    g.boog(c, y, r, 'r2.8+1 r1+.6 r3+.4 r1+.8 h1.6+1.2 r1.4+.6', 0, onder=205); wigsteen(g, (c-5, c+5), (c-3, c+3), [(6.4, 149), (5, 165.4)], 18); wigsteen(g, (c-1.4, c+1.4), (c-.8, c+.8), [(7.4, 151), (6, 163.6)], 1)
    for s in (1, -1):
        Z = lambda x: c+s*(x-c); K = lambda a, b: sorted((Z(a), Z(b))); a, b = K(c+r, 986)
        g.vlak((a, 204.6, b, 224), 1, 20); g.kroon(a, b, 212.6, 'r1.4+1 h2.4+2 r1+.8 r1.6+.8 r1+.6', 1, links=0 if s > 0 else 0, rechts=0, diep=20); g.kroon(a, b, 223.6, 'r3+.6 r2+.6 k1.4+1', 1, links=0, rechts=0, diep=20)
        p = [(Z(px), py) for px, py in [(979, 155), (979, 199.6), (924, 199.6), *cirkelboog(c, y, 52, 1, 61, stap=5), (897, 155)]]; q = rondpunt(p, 1.4); rand_(g, q, 'r.9+.9 r.6-.5', 0, 1); x = Z(944); kring(g, x, 178, 13, 'r1+1 h2+.4 r1+.8', 0); klein_borst(g, x, 178, 21, -s, 0)
        for x in (Z(911.6), Z(976.4)): kolom(g, x, 372, 223.4, 7.2 if abs(x-c) < 60 else 8.4, 'korinthisch', -3, 15.2, 10.6)
        a, b = K(986, 997.6); links, rechts = (2, 0) if s > 0 else (0, 2); k = dict(links=links, rechts=rechts, diep=20); m = (a+b)/2+s*1
        g.vlak((a, 104, b, 486), 4, 20, N, [box(m-3.6, 173, m+3.6, 357)]); verdiept(g, box(m-3.6, 173, m+3.6, 357), 4, 1.4); kandelaber(g, m, 176, 355, 6.6, 2.8); rand_(g, (m-3.6, 173, m+3.6, 357), 'r.7+.8', 4, 0)
        g.kroon(a, b, 168.6, 'r1.4+.8 r4-.4 r1+1 k3+2 r1+.6 r3.6+.8 r2+.8', 4, **k); g.kroon(a, b, 371.6, 'r7+2.4 h2-1.6 r1-.4', 4, **k); g.kroon(a, b, 151.4, 'r4+.6 r6.6+.8 r1+1 h2+1.6 r1.4+.8', 4, **k); g.kroon(a, b, 120.6, 'r1.4+1 h3+2.4 r1+3 r4+.8 r1+.8 o4+3 r2+1', 4, **k); bloem(g, m, 128.6, 4, 8, 4)
        g.kroon(a, b, 411.6, 'r1+.6 r1+.6', 4, **k); rand_(g, (m-3.8, 396, m+3.8, 408), 'r.8+.8', 4, 1); g.kroon(a, b, 431, 'r4.4 r5+.8 r7.4+.8 r1+1 k1.6+1', 4, **k); g.kroon(a, b, 455.4, 'r1.6+1 r2-1 r7.4 r1+1 k4.4+3 r1+.8 r4.6+1 r2+1', 4, **k); g.vlak((m-1.4, 456, m+1.4, 485), 5, 1); g.kroon(a, b, 389.6, 'r1.4+1 r2-.6 h3+2 r1+1 r5+2 r3+2 r2+1', 4, **k)
    g.vlak((986, 104, 757, 151), 0, 20); g.kroon(757, 986, 151.4, 'r4+.6 r6.6+.8 r1+1 h2+1.6 r1.4+.8', 0, links=0, rechts=0, diep=20); g.kroon(757, 986, 120.6, 'r1.4+1 h3+2.4 r1+3 r4+.8 r1+.8 o4+3 r2+1', 0, links=0, rechts=0, diep=22)
    g.vlak((757, 371, 986, 432), 0, 20); g.kroon(757, 986, 389.6, 'r1.4+1 r2-.6 h3+2 r1+1 r5+2 r3+2 r2+1', 0, links=0, rechts=0, diep=20); g.tanden(759, 984, 373.4, 376.8, 38, 8, 2, .5); n = 50; g.samen(lambda: [bloemblad(g, 759+225*(i+.5)/n, 377.6, 5, 3.6, 180, 1.4, 6, .5) for i in range(n)])
    penning(g, c, 401.6, 9, .4); bloem(g, c, 401.6, 5, 8, .6); beide(g, c, lambda: rankwerk(g, c+10, 984, 394.6, 410, 6, .2)); g.kroon(757, 986, 431, 'r4.4 r5+.8 r7.4+.8 r1+1 k1.6+1', 0, links=0, rechts=0, diep=20)


def fig_5(g):
    # 5: loggia met drie bogen tussen ionische zuilen op voetstukken.
    c = 172.6; Z = [(c-s*(c-x)) for s in (1, -1) for x in (75, 133.8)]; A = (c-68.8, c, c+68.8); y = 629.6; O = unary_union([poort(a-20, a+20, 723, y) for a in A]); romp = box(69.4, 599, 275.8, 722)
    g.vlak(romp, 0, 16, N, [O, *[box(a-24.6, 640, a+24.6, 690) for a in A]]); [g.vlak((a+s*22.3-2.3, 639, a+s*22.3+2.3, 691), -1.4, 15) for a in A for s in (1, -1)]
    for a in A: g.boog(a, y, 20, 'r2+.6 r1+.6 r1+.6 r.8+.6', 0); wigsteen(g, (a-3, a+3), (a-1.8, a+1.8), [(4, 600), (3, 609.6)], 1); [kap_(g, *sorted((a+s*20, a+s*24.6)), 641, 't1.6+.8 r2.4-.0 k2.4+1.4 r1.6+.8 r1-.4 r1.6+1', 0, 16) for s in (1, -1)]
    for s in (1, -1):
        for x in (c+s*50.6, c+s*85.6): kring(g, x, 604.6, 2.4, 'r1+1', 0); g.knop(x, 604.6, 1.4, 'k1.2+1.2', 0)
        x = c+s*24; bol(g, x+s*3, 611, 2.2, 3.4, 6, s*20, 2.4, 0); kop(g, x+s*1, 604.6, 4.6, 1, 'golf'); vleugel(g, x+s*4, 608, 9, 7, s, 0, 24, rijen=2); [bloemblad(g, x+s*(3+k), 614, 13, 4, 180-s*(k*7-6), 1.6, .4, .3) for k in (0, 1.6, 3.2)]; steel(g, [(x+s*1, 608), (x-s*4, 604), (x-s*9, 602.6)], .9, .7, .6)
        for x in (c+s*38.8, c+s*97.6): g.draai(x, 694.4, 7, 'r1 t2+.6 r.8-1 t1.6+.6 r.6-.6', 2); g.schacht(x, 688.6, 609.4, 5.7, 5, 2); ion(g, x, 600, 610.4, 5.4, 4.4)
        # het voetstuk
        a, b = sorted((c+s*31, c+s*103.4)); g.vlak((a, 697, b, 722), 1, 18); [g.vlak((min(x-7, x+7), 698, max(x-7, x+7), 722), 3.6, 1) for x in (c+s*38, c+s*96.4)]; kap_(g, a, b, 698.8, 'r1.4+1 h1.6+1.6 r1.6+.8', 3.4, 18); kap_(g, a, b, 722, 'r5+1.6 h2-1.2 r1-.4', 3.4, 18)
        a, b = sorted((c+s*16.6, c+s*31.4)); g.vlak((a, 690, b, 722), 1.6, 16); g.vlak((a-.4, 690, b+.4, 694), 2.4, 16)
    g.vlak((69.4, 577, 275.8, 600), 3, 18); kap_(g, 69.4, 275.8, 600, 'r2.4+.6 r3+.6 r.8+.6 k1.8+1.2 r1.6+.8', 3, 18); kap_(g, 69.4, 275.8, 579.6, 'r1+1 r3.6+1 r1+2.6 r3.4+1 r1+1.8 r2.4+.8 r1+.6 o3+2.4 r2+1', 3, 18); g.tanden(67.8, 277.4, 575, 578, 62, 5, 1.4); g.tanden(64.6, 280.6, 570.8, 573.8, 26, 8.4, 1.4, .7)


def rondpunt(p, r=1.): return Polygon(p).buffer(0).buffer(-r, quad_segs=4).buffer(r, quad_segs=4).simplify(.05)


def halfom(c, uit, kant, n=8):
    """Een halve cirkel in de plattegrond met een kleine straal, voor half doorgesneden zuilen; kant 1 = de rechterhelft blijft over."""
    a = [math.pi*(.5-i/n) for i in range(n+1)]; q = [(c+.4*math.cos(k), -uit+.4*math.sin(k)) for k in a]; return q if kant > 0 else [(2*c-x, y) for x, y in q[::-1]]


def halfzuil(g, c, kant, onder, top, r, rt, uit, mat=N):
    h = onder-top; q = [(r-.4+(rt-r)*max(0, (i/9-1/3)*1.5)**1.6, g.H-onder+h*i/9) for i in range(10)]
    g.zet(mat, 5, [round(v, 1) for w in halfom(c, uit, kant) for v in w], 0, [round(v, 1) for w in [(0, g.H-onder), *q, (0, g.H-top)] for v in w])


def fig_6(g):
    # 6: arcade op ionische zuilen; de doorgang in het midden, links en rechts een borstwering.
    A = (93.6, 187, 281.4); C = (140.4, 234.4); y = 842.6; r = 39.8; g.vlak((45, 772, 329, 844), 0, 16, N, [poort(a-r, a+r, 845, y) for a in A])
    for a in A: g.boog(a, y, r, 'r1.6+.8 r2+.7 r1.2+.6 h1.6+1.2 r.8+.6', 0, onder=844); wigsteen(g, (a-6.6, a+6.6), (a-4.2, a+4.2), [(6.4, 787), (6, 793), (3.6, 800), (4.4, 803), (3.6, 805)], 14); steel(g, [(a-4, 801), (a, 799.6), (a+4, 801)], 1, 1, 3.4, .8)
    weg_ = unary_union([Point(a, y).buffer(52.4, quad_segs=16) for a in A])
    for x0, x1 in ((49.6, 87), (100, 180.4), (193.6, 274.6), (288, 324.4)):
        for q in delen(box(x0, 792, x1, 836).difference(weg_)):
            if q.area < 60: continue
            q = q.buffer(-1.1, quad_segs=4).buffer(1.1, quad_segs=4).simplify(.05); rand_(g, q, 'r.9+.9 r.7-.5', 0, 1)
    for x in C: kring(g, x, 802.4, 6.6, 'r1.6+1.6', 0); g.knop(x, 802.4, 6.6, 'r1+.4 k5.6+1.4', 0)
    g.kroon(45, 329, 786.8, 'r2.2+1.2', 0, links=0, rechts=0, diep=16); g.kroon(45, 329, 773.6, 'r1.4+.8 h2.6+2 r1+.8 r5.2+4 r1+.8 o5.8+4 r2.4+1', 0, links=0, rechts=0, diep=22)
    B = 'r1+.6 r3.6-.2 k3+2.4 r1+.6 r2.4+.8'
    for x in C:
        kap_(g, x-8.4, x+8.4, 854.4, B, 0, 16); g.vlak((x-8.4, 842.8, x+8.4, 854.4), 0, 16); ion(g, x, 854.4, 863.4, 6.8, -2, diep=16); g.schacht(x, 957, 862.6, 7.8, 6.7, -8)
        voetstuk6(g, x-10.4, x+10.4)
    for x, s in ((45, 1), (329, -1)):
        k = dict(links=0 if s > 0 else 2, rechts=2 if s > 0 else 0); a, b = sorted((x, x+s*9.6)); g.vlak((a, 842.8, b, 854.4), 0, 16); g.kroon(a, b, 854.4, B, 0, diep=16, **k); halfzuil(g, x, s, 957, 862.6, 8.6, 7.6, -8)
        krul(g, x+s*9, 858.8, 3.4, s, 90, 1.8, .24, None, 1.4); g.knop(x+s*9, 858.8, 3.2, 'k1.6+1.4 r1.4', -.6); g.vlak((min(x, x+s*9), 854.4, max(x, x+s*9), 857), 1.6, 16); g.vlak((min(x, x+s*7.4), 856, max(x, x+s*7.4), 863.4), -1, 15); bol(g, x+s*3, 859.4, 1.2, 1.5, 2, 0, 1.6, -.6)
        a, b = sorted((x, x+s*13)); voetstuk6(g, a, b, s)
    # de borstwering
    for a, b in ((58, 130), (244.8, 316)):
        m = (a+b)/2; v = box(a+3, 967, b-3, 986.6); g.vlak((a, 956.4, b, 999), 0, 13, N, [v]); verdiept(g, v, 0, 1.8); rand_(g, v, 'r.8+.6', 0, 0); g.kroon(a, b, 965.4, 'r1.4+.6 r2.6+.8 r1+.6 k2.2+1.6 r1.8+.8', 0, links=0, rechts=0, diep=14); g.kroon(a, b, 999, 'r4.6+2.2 h4.6-1.8 r1-.4', 0, links=0, rechts=0, diep=14)
        kring(g, m, 976.8, 4, 'r1+.8 k1.8+.8', -1.4); g.knop(m, 976.8, 4, 'k3+1.6 r1', -1.6)
        for s in (1, -1):
            [bloemblad(g, m+s*7, 976.8, 7 if not d else 5.4, 3, s*(90+d), 1.2, -1.8, .5) for d in (-48, 0, 48)]; [krul(g, m+s*9, 976.8+t*5.4, 2, s*t, 90 if t < 0 else 270, 1.2, .34, uit=-1.8) for t in (1, -1)]
            for t in (1, -1): steel(g, [(m+s*31, 976.8+t*8.6), (m+s*25, 976.8+t*6), (m+s*18, 976.8+t*7), (m+s*12, 976.8+t*8.8)], .8, .8, -1.8, 1.2)
            steel(g, [(m+s*32.4, 971.6), (m+s*28.6, 973.6), (m+s*27.6, 976.8), (m+s*28.6, 980), (m+s*32.4, 982)], .9, .9, -1.8, 1.4)
    g.vlak((45, 999, 329, 1010), 5, 20); g.vlak((138.6, 999, 239, 1002), 14, 1); g.vlak((141, 1002, 236.8, 1010), 12, 1)


def voetstuk6(g, x0, x1, kant=0):
    """Het voetstuk onder een zuil: gegroefd, met een dekplaat en een voet; kant 1/-1 als de linker- of rechterkant is afgesneden."""
    k = dict(links=0 if kant > 0 else 2, rechts=0 if kant < 0 else 2, diep=18); g.vlak((x0, 956.4, x1, 967), 2.4, 18); g.vlak((x0, 986, x1, 999), 2.4, 18); g.vlak((x0, 966, x1, 987), .8, 18); g.pijpen((x0, 966.6, x1, 986.6), 3 if kant else 5, 2.4, 2, .16)
    g.kroon(x0, x1, 965.4, 'r1.4+.6 r2.6+.8 r1+.6 k2.2+1.6 r1.8+.8', 2.4, **k); g.kroon(x0, x1, 999, 'r4.6+2.4 h4.6-2 r1-.4', 2.4, **k)


def fig_7(g):
    # 7: arcade op gekoppelde zuilen, met zegetekens in de zwikken en borstbeelden in cartouches; stoep en balustrades ervoor.
    P = (426.2, 621.4); A = (329.4, 524, 718.6); y = 774.6; r = 61.6; X0, X1 = 330, 718
    # het muurwerk erboven, met de voeten van vier taps toelopende stijlen
    rij = [620.6, 633.4, 644, 654.6, 666]; vk = [box(m+s*24.2-9.4, 619, m+s*24.2+9.4, 666) for m in P for s in (1, -1)]; J = [(369.6, 424.6, 480.6, 523, 564.4, 619.6, 674), (348.4, 501.4, 543.6, 695.4)]
    for i, (a, b) in enumerate(zip(rij, rij[1:])):
        k = [X0, *J[i % 2], X1]
        for u, w in zip(k, k[1:]):
            for q in delen(box(u+.9*(u > X0), a+.9, w-.9*(w < X1), b-.9).difference(unary_union(vk))): g.vlak(q, 0, 20)
    g.vlak((X0+.3, 621, X1-.3, 684), -2.4, 19, MORTEL); g.vlak((X0, 666, X1, 684), .2, 20)
    for m in P:
        g.vlak((m-34.4, 665, m+34.4, 684), 5, 20)
        for s in (1, -1):
            x = m+s*24.2; n_ = len(g.b.d); V = Polygon([(x-5.6, 620.6), (x+5.6, 620.6), (x+4, 652), (x-4, 652)]); g.vlak((x-9.4, 620.6, x+9.4, 665), 1.4, 20); g.vlak(Polygon([(x-6.8, 620.6), (x+6.8, 620.6), (x+5.2, 653), (x-5.2, 653)]).difference(V), 3.4, 1); g.vlak(V, 2.2, 1)
            kap_(g, x-6.6, x+6.6, 663, 'r1.6+2.6 t2.4+.6 r1-1.4 t2+.6 r1-.8 r2-.6', 2.2, 1); dieper_vanaf(g, n_, 2.2)
    g.vlak((X0, 683, X1, 776), 0, 22, N, [poort(a-r, a+r, 777, y) for a in A]); g.kroon(X0, X1, 702, 'r2.4+.8 r1+.6 r3.6-.4 r1+1 k2.4+1.6 r1+.6 r2.6+.6 r1+.6 o3+2 r1.6+.8', 0, links=0, rechts=0, diep=24)
    for a in A:
        a0, a1 = 90 if a < 340 else 180, 90 if a > 700 else 0; w = cirkelboog(a, y, r, a0, a1, stap=5); w = ([(a-r, 776)] if a0 == 180 else [])+w+([(a+r, 776)] if not a1 else []); g.lijst(w, 'r5.6+1 r1.2+.8 r1.6+.4 h2+1.4 r1.2+.6', 0)
    B = 'r5+.6 r1+.6 r1.6+.4 k2.4+2.6 r1+.6 r2+.8'
    for m in P:
        # het vak met het borstbeeld
        Q = box(m-26, 702.4, m+26, 777); W = box(m-16.6, 712, m+16.6, 768); g.vlak(Q, 2, 1, N, [W]); verdiept(g, W, 2, 2.4, diep=2); rand_(g, W, 'r1+.8 r2.6-.2 r1+.8', 2, 0)
        for a, b in (((m-23.4, 705), (m+23.4, 705)), ((m-23.4, 774.4), (m+23.4, 774.4)), ((m-23.4, 709), (m-23.4, 771)), ((m+23.4, 709), (m+23.4, 771))):
            n = round(math.dist(a, b)/4.4); g.samen(lambda: [g.vlak(Polygon([(x-1.9, z), (x, z-1.9), (x+1.9, z), (x, z+1.9)]), 3.2, 1, klein=.5) for i in range(n+1) for x, z in [(a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n)]])
        dieper(g, 1.6, lambda: borstbeeld(g, m, 740, 44, -.4, m < 500))
        for s in (1, -1): krul(g, m+s*12.4, 717, 3, s, 90, 1.4, .32, aan=[(m+s*4, 714.4), (m+s*9, 713.4)], uit=-.4); krul(g, m+s*12, 763, 3.2, s, 270, 1.4, .32, aan=[(m+s*2.6, 765.6), (m+s*8, 767)], uit=-.4); [bloemblad(g, m+s*15.4, z, 7, 3, -s*d_, 1.8, -.4, .6) for z, d_ in ((727, 40), (744, 24), (754, 150))]
        for s in (1, -1):
            dieper(g, 1.6, lambda: zege(g, m+s*32, 716, 30, s, 0))
            x = m+s*24.4; g.schacht(x, 928, 801.6, 9.4, 8.2, -11); g.draai(x, 935, 11, 't3+1 r1-1.4 t2.4+.6 r.6-.6', -11); g.vlak((x-13, 934.8, x+13, 941), 2, 24); g.draai(x, 803, 8.2, 't1.6+.8 r3.4-.8 r1+.8 k2.6+2.6', -11); g.vlak((x-13, 789.4, x+13, 792.6), 2, 24); g.draai(x, 794.4, 11.6, 'r2', -11)
            g.vlak((x-12.8, 945, x+12.8, 987), 3, 25); kap_(g, x-12.8, x+12.8, 945.4, 'r1.4+.8 h2+1.6 r1.6+.8', 3, 25); kap_(g, x-12.8, x+12.8, 987, 'r3+3.2 r1.6-.6 h2.4-1.8 r1-.4', 3, 25)
        a, b = m-36.6, m+36.6; g.vlak((a, 776, b, 789.6), 0, 22); kap_(g, a, b, 789.6, B, 0, 22)
    # de balustrades en de stoep
    for a, b, n in ((X0, 389, 7), (415.6, 436.8, 2), (610.8, 632, 2), (658.6, X1, 7)):
        g.kroon(a, b, 945.4, 'r1.4+.8 h2+1.6 r1.6+.8', 0, links=0, rechts=0, diep=22); g.vlak((a, 941, b, 945.4), 0, 20); g.balusters(a+(4 if a == X0 else 1), b-(4 if b == X1 else 1), n, 980, 945.4, 3, 'r3.4 r1.2-1.2 o11+1.4 r1-.6 t1.8+1 r1-1 z10+1 k3+1.4 r2', -10); g.vlak((a, 980, b, 987), 0, 20); g.kroon(a, b, 987, 'r3+2.4 r1.6-.6 h2.4-1.2 r1-.4', 0, links=0, rechts=0, diep=20)
    for a, b, D in ((X0, 469, (353.6, 386, 420, 452)), (581, X1, (613, 646, 680))):
        k = [a, *D, b]; [g.vlak((u+.4*(u > a), 987, w-.4*(w < b), 1008), 6, 26) for u, w in zip(k, k[1:])]; g.vlak((a+.3, 987.4, b-.3, 1007.6), 5.2, 25, MORTEL); k = [a, *[d+(5.4 if i % 2 == 0 else -7) for i, d in enumerate(D)], b]; [g.vlak((u+.4*(u > a), 1008.6, w-.4*(w < b), 1015.6), 8, 26) for u, w in zip(k, k[1:])]; g.vlak((a+.3, 1008, b-.3, 1015.4), 7.2, 25, MORTEL)
    for i in range(4): g.vlak((469, 986+7.4*i, 581, 1015.6), 1+9*i, 24 if not i else 1)


def borstbeeld(g, x, y, h, uit, baard=True):
    """Een borstbeeld op een voetje, in een cartouche van rolwerk."""
    kop(g, x, y-h*.2, h*.36, uit, 'krul' if baard else 'golf', baard=baard); bol(g, x, y+h*.13, h*.24, h*.12, h*.15, 0, h*.13, uit); g.draai(x, y+h*.42, h*.12, f'r{h*.04} h{h*.08}-{h*.06} r{h*.03} h{h*.06}+{h*.07}', uit)
    for s in (1, -1):
        krul(g, x+s*h*.3, y-h*.34, h*.08, -s, 90, 1.3, .3, aan=[(x+s*h*.33, y-h*.02), (x+s*h*.36, y-h*.2), (x+s*h*.3, y-h*.42)][:2], uit=uit); krul(g, x+s*h*.28, y+h*.1, h*.07, -s, 270, 1.3, .3, uit=uit)
        steel(g, [(x+s*h*.08, y-h*.52), (x+s*h*.24, y-h*.47), (x+s*h*.33, y-h*.34), (x+s*h*.35, y-h*.16), (x+s*h*.28, y-h*.04)], 1.2, 1, uit, 1.4); steel(g, [(x+s*h*.28, y+h*.06), (x+s*h*.34, y+h*.2), (x+s*h*.32, y+h*.4), (x+s*h*.2, y+h*.5)], 1.2, 1, uit, 1.4)
        krul(g, x+s*h*.16, y+h*.5, h*.06, s, 90, 1.3, .32, uit=uit); krul(g, x+s*h*.14, y-h*.56, h*.05, -s, 270, 1.3, .32, uit=uit)
    palmet(g, x, y-h*.5, h*.22, h*.13, 5, uit)


def zege(g, x, y, h, kant, uit):
    """Een gevleugeld figuur in een boogzwik; kant 1 = de vleugel wijst naar rechts."""
    s = kant; kop(g, x, y-h*.36, h*.2, uit+1, 'golf', vrouw=True); bol(g, x-s*h*.03, y-h*.08, h*.13, h*.17, h*.16, s*14, h*.16, uit); vleugel(g, x+s*h*.1, y-h*.12, h*.62, h*.26, s, uit, 34, rijen=2)
    steel(g, [(x+s*h*.08, y-h*.14), (x+s*h*.22, y+h*.0), (x+s*h*.34, y-h*.1)], h*.04, h*.03, uit+1, 1.6); steel(g, [(x-s*h*.1, y-h*.14), (x-s*h*.18, y+h*.04), (x-s*h*.04, y+h*.14)], h*.04, h*.03, uit+1, 1.6)
    [bloemblad(g, x-s*h*(.0+.06*k), y+h*(.2+.02*k), h*(.62-.05*k), h*.15, 180+s*(26-9*k), 2, uit, .4) for k in range(4)]


def trapvenster(g, stenen, O, b=3., d=3., uit=0, diep=16, stop=None, glas=-9, profiel=None):
    """Gekoppelde vensters met een trapsgewijze omtrek: `stenen` zijn de losse blokken, O de lichten (x0, y0, x1, y1)."""
    L = [box(*o) for o in O]; ruim = unary_union([box(o[0]-b, o[1]-b, o[2]+b, stop or o[3]) for o in O]+L)
    for q in stenen:
        for k in delen(box(*q).buffer(-.25, join_style=2).difference(ruim)): g.vlak(k, uit, diep)
    g.vlak(unary_union([box(*q) for q in stenen]).buffer(-.8, join_style=2).difference(ruim.buffer(.3, join_style=2)), uit-.7, diep-1, MORTEL)
    for o in O:
        s = stop or o[3]; p = [(o[0], s), (o[0], o[1]), (o[2], o[1]), (o[2], s)]
        g.lijst(p, profiel or f'p{b}+{d}', uit-d, 0, N, diep-1); ruit(g, box(*o), glas, 1.4)


def fig_8(g):
    # 8: trapvenster van natuursteen: een hoog licht tussen twee lage; eronder de doorsnede.
    c = 870.8; L = [(c-12.8, 501, c+12.8, 646), (c-48.2, 551, c-22.8, 646), (c+22.8, 551, c+48.2, 646)]; st = [(c-41.6, 483, c+41.6, 501.4), (c-29.6, 501.4, c+29.6, 532), (c-78, 532, c+78, 550.6), (c-66, 550.6, c+66, 591.4), (c-78, 591.4, c+78, 604.6), (c-66, 604.6, c+66, 645.6), (c-78, 645.6, c+78, 668)]
    b = 13.4; r1 = box(c-26.2, 487.6, c+26.2, 660); r2 = box(c-61.6, 537.6, c+61.6, 660); ruim = unary_union([r1, r2])
    for q in st:
        for k in delen(box(*q).buffer(-.25, join_style=2).difference(ruim if q[1] < 640 else box(c-61.6, 640, c+61.6, 660))): g.vlak(k, 0, 24)
    g.vlak(unary_union([box(*q) for q in st]).buffer(-.8, join_style=2).difference(ruim), -.7, 23, MORTEL)
    # het samengestelde profiel om de drie lichten samen, in trappen naar achteren
    om = list(ruim.exterior.coords)[:-1]; W = unary_union([box(c-26.2, 487.6, c+26.2, 545), box(c-61.6, 537.6, c+61.6, 646)]); q = [(c-61.6, 646), (c-61.6, 537.6), (c-26.2, 537.6), (c-26.2, 487.6), (c+26.2, 487.6), (c+26.2, 537.6), (c+61.6, 537.6), (c+61.6, 646)]
    t0 = 0; D = 0
    for w, d in ((2, 2.4), (2, 1.4), (2.6, 3), (2.8, 1.4)):
        rand = W.difference(binnen8(c, t0+w)); D += d; [g.vlak(k, -D+.01, 23) for k in delen(rand.intersection(binnen8(c, t0) if t0 else W))]; t0 += w
    I = binnen8(c, t0); S = -D-1.6; g.vlak(I.union(box(c-48.2-4, 540, c+48.2+4, 646)).intersection(I), S, 23, N, [box(o[0]-2.8, o[1]-2.8, o[2]+2.8, 647) for o in L])
    for o in L: g.lijst([(o[0], 624), (o[0], o[1]), (o[2], o[1]), (o[2], 624)], 'p2.8+2.8', S-2.8, 0, N, 22); ruit(g, box(*o), -18, 1.6); [g.vlak((min(x, x-s*2.8), 624, max(x, x-s*2.8), 646), S, 22) for x, s in ((o[0], 1), (o[2], -1))]
    # de afwaterende dorpel
    z = lambda x: g.H-x; g.zet(N, 1, round(c-61.6, 1), round(c+61.6, 1), [0, z(660), 0, z(660), 22, z(660), 22, z(644), 16, z(646)][2:]); [g.vlak((c+s*17.8-5, 644, c+s*17.8+5, 654.6), -4, 14) for s in (1, -1)]; g.vlak((c-89, 662, c+89, 668), 1.6, 22)
    # de doorsnede over de stijlen
    for s in (1, -1):
        Z = lambda q: Polygon([(c+s*x, w) for x, w in q]); g.vlak(Z([(48.4, 672.6), (91, 672.6), (91, 697), (62, 697), (62, 692), (59, 692), (59, 690), (55, 690), (55, 688), (50.6, 684), (50.6, 678), (48.4, 678)]), 6, 2, N); g.vlak(Z([(13.2, 678), (15, 678), (15, 672.6), (20.6, 672.6), (20.6, 678), (23, 678), (23, 686), (20.4, 689), (15.8, 689), (13.2, 686)]), 6, 2, N)
    g.vlak((c-61, 690, c+61, 697.4), 2, 1); g.vlak((c-48.6, 673, c+48.6, 678), 2, 1, GLAS)


def binnen8(c, t): return unary_union([box(c-26.2+t, 487.6+t, c+26.2-t, 646), box(c-61.6+t, 537.6+t, c+61.6-t, 646)])


def traliewerk(g, v, uit):
    ruitjes(g, v, 8, 8, uit, 1, LOOD); g.vlak(v, uit-1.4, 2-uit, GLAS)


def fig_9(g):
    # 9: vier lichten met twee bovenlichten in ruitjes.
    c = 794.4; L = [(c+a, 787, c+b, 853) for a, b in ((-28, -3.6), (3.6, 28))]+[(c+a, 796.4, c+b, 853) for a, b in ((-60.4, -35), (35, 60.4))]; T = [(c+a, 736, c+b, 781) for a, b in ((-28, -3.6), (3.6, 28))]
    st = [(c-35, 726.6, c+35, 735.6), (c-41, 735.6, c+41, 748.6), (c-35, 748.6, c+35, 778.6), (c-41, 778.6, c+41, 787), (c-67.4, 787, c+67.4, 796), (c-73, 796, c+73, 808.6), (c-67.4, 808.6, c+67.4, 824.6), (c-73, 824.6, c+73, 837), (c-67.4, 837, c+67.4, 853.4), (c-73, 853.4, c+73, 868)]
    trap_(g, c, st, L, T, 843, 768)


def fig_10(g):
    # 10: drie lichten met één bovenlicht.
    c = 941.6; L = [(c-12.2, 785.6, c+12.2, 852), (c-43.6, 795, c-19.4, 852), (c+19.4, 795, c+43.6, 852)]; T = [(c-12.2, 733.6, c+12.2, 779)]
    st = [(c-19.6, 724.6, c+19.6, 734), (c-25, 734, c+25, 746.6), (c-19.6, 746.6, c+19.6, 777.6), (c-24.6, 777.6, c+24.6, 785), (c-57.6, 785, c+57.6, 794.6), (c-51.4, 794.6, c+51.4, 818), (c-57.6, 818, c+57.6, 829.6), (c-51.4, 829.6, c+51.4, 852), (c-57.6, 852, c+57.6, 867)]
    trap_(g, c, st, L, T, 842, 768)


def trap_(g, c, st, L, T, s1, s2):
    O = L+T; b = 2.8; ruim = unary_union([box(o[0]-b, o[1]-b, o[2]+b, s1 if o in L else s2) for o in O]+[box(*o) for o in O])
    for q in st: [g.vlak(k, 0, 18) for k in delen(box(*q).buffer(-.25, join_style=2).difference(ruim))]
    g.vlak(unary_union([box(*q) for q in st]).buffer(-.8, join_style=2).difference(ruim.buffer(.3, join_style=2)), -.7, 17, MORTEL)
    for o in O:
        s = s1 if o in L else s2; g.lijst([(o[0], s), (o[0], o[1]), (o[2], o[1]), (o[2], s)], f'r.8+.8 p{b-.8}+3', -3.8, 0, N, 17)
        traliewerk(g, o, -9) if o in T else ruit(g, box(*o), -9, 1.4)
    for o in L: g.vlak((o[0], 852.6, o[2], 862), 1.2, 1)


def fig_11(g):
    # 11: winkelpui met vier pijlers, twee uitstalramen en een deur in het midden.
    c = 860; P = (735, 818, 901.4, 984.6); w = 7; ram = [(753, 939, 799.6, 1026), (919.4, 939, 966, 1026)]; deur_ = (836, 939, 883.4, 1062); g.vlak((728, 930, 992, 1062), -5, 14, N, [box(*q) for q in (*ram, deur_)])
    for x in P:
        ys = [930.6, *[942.8+12.1*i for i in range(9)], 1051.6]; [g.vlak((x-w, a+.9, x+w, b-.9), 3, 14) for a, b in zip(ys, ys[1:])]; g.vlak((x-w+.4, 931, x+w-.4, 1051), .8, 13, MORTEL); g.vlak((x-w, 919, x+w, 932), 3, 14)
        kap_(g, x-w, x+w, 931.4, 't2+1.2 r.8-.6 r3.6-.4 r.8+.6 k1.8+1.4 r2.2+1', 3, 14); g.vlak((x-w, 1050, x+w, 1062), 3, 14); kap_(g, x-w, x+w, 1062, 'r7.4+2.6 h2.4-1.8 r1-.6', 3, 14)
    for v in (*ram, deur_):
        m = (v[0]+v[2])/2; o = 1062 if v is deur_ else 1028; b = 31.4 if v is not deur_ else 30.6
        for u, k, d in ((b, 3.8, 1.4), (b-3.8, 2.8, -.4), (b-6.6, m-v[0]-b+6.6 and b-6.6-(m-v[0]), -2.4)):
            y = 931+(b-u)*1.16; g.vlak(box(m-u, y, m+u, o).difference(box(m-u+k, y+k*1.16, m+u-k, o+1)), d, 10 if d > 0 else 12)
        if v is not deur_:
            ruit(g, box(*v), -7, 1.6); g.vlak((m-32, 1026, m+32, 1051.6), 1, 14, N, [box(m-27.4, 1036, m+27.4, 1048.4).difference(Point(m, 1042.4).buffer(8.6))]); kap_(g, m-31, m+31, 1034, 'r1+.6 h2.2+1.8 r2.6+.8', 1, 14)
            g.vlak((m-28, 1035.4, m+28, 1049), -.8, 13); kring(g, m, 1042.4, 5.6, 'r1.4+1.2', 1); g.knop(m, 1042.4, 5.6, 'r1+.4 k4.6+1.6', .8); kap_(g, m-31.4, m+31.4, 1062, 'r7.4+2 h2.4-1.4 r1-.4', 1, 14, links=0, rechts=0); g.vlak((m-31.4, 1050, m+31.4, 1062), 1, 14)
            for s in (1, -1): q = delen(box(m-27.4, 1036, m+27.4, 1048.4).difference(Point(m, 1042.4).buffer(8.6)).intersection(box(min(m, m+s*30), 1030, max(m, m+s*30), 1050))); [rand_(g, k.simplify(.05), 'r1+.8', -.8, 1) for k in q if k.area > 30]
        else:
            g.vlak((v[0]-.1, 938.4, v[2]+.1, 939.4), -5, 14)
        # het gebeeldhouwde vak tussen de kapitelen
        g.vlak((m-31.4, 919, m+31.4, 931.6), 1.4, 14); kring(g, m, 925, 3.2, 'r1+.8', 1.4); bloem(g, m, 925, 2.8, 6, 1.6)
        beide(g, m, lambda: (slinger(g, m+6, 922, m+15.6, 922, 3.4, 2, 1.4, linten=0), slinger(g, m+15.6, 922, m+27.4, 922, 3.8, 2.2, 1.4, linten=0), [steel(g, [(m+x, 920.6), (m+x+.6, 925), (m+x-.4, 929.6)], .8, 1, 1.4, 1.2) for x in (6, 15.6, 28)]))
    g.vlak((728, 896, 992, 920), 3, 16); kap_(g, 728, 992, 919.8, 'r2.4 r3.4+.8 r1+.6 k1+.8 r1.4+.8', 3, 16); kap_(g, 728, 992, 898.4, 'r1.4+.8 h2.4+2.4 r1+3.4 r3+.8 r1+.6 o3.8+3 r1.8+1', 3, 18)
    for x in P: kring(g, x, 904.6, 4, 'r1+.9', 3); g.knop(x, 904.6, 4, 'k2+1.2 r2', 2.8)


def fig_12(g):
    # 12: rijk portaal: een boogdeur tussen twee zijlichten, met hoekblokken, een balustrade en een stoep met lantaarns.
    c = 281.4; y = 1183; r = 54.8; Z = lambda s, a, b: sorted((c+s*a, c+s*b)); zij = [box(Z(s, 76, 136)[0], 1209, Z(s, 76, 136)[1], 1364) for s in (1, -1)]; O = unary_union([poort(c-r, c+r, 1379, y), *zij])
    g.vlak((c-206.4, 1083, c+206.4, 1108), 0, 30); g.vlak((c-155.6, 1107, c+155.6, 1379), 0, 30, N, [O])
    # de balustrade
    for s in (1, -1):
        for a, b in ((179.4, 205.4), (133.2, 155.6), (53, 75.4)):
            u, w = Z(s, a, b); q = box(u+4, 1035, w-4, 1050); g.vlak((u, 1031, w, 1058), 1, 18, N, [q]); verdiept(g, q, 1, 1.6, 'r1+1'); kap_(g, u, w, 1032.4, 'r1+.6 h2.4+2 r2.6+.8', 1, 18); kap_(g, u, w, 1057.4, 'r1.4+2 h2-1.6 r.8-.4', 1, 18); g.vlak((u-1.8, 1057, w+1.8, 1066), 3, 20)
        for a, b, n in ((155.6, 179.4, 3), (75.4, 133.2, 7)): u, w = Z(s, a, b); g.balusters(u, w, n, 1054, 1032, 3, None, -9)
    g.balusters(c-53, c+53, 13, 1054, 1032, 3, None, -9); g.kroon(c-205, c+205, 1032.4, 'r1+.6 h2.4+2 r2.6+.8', -2, links=0, rechts=0, diep=16); g.kroon(c-205, c+205, 1057.4, 'r1.4+1.6 h2-1.2 r.8-.4', -1, links=0, rechts=0, diep=17); g.vlak((c-205, 1057, c+205, 1066), 1, 20)
    # hoofdgestel
    kap_(g, c-206.4, c+206.4, 1084, 'r1+.6 k1.4+1 r5.6+2.4 r.8+6 r3+.8 r1+.6 o3.4+3.4 r2.4+1', 0, 30); g.tanden(c-210.6, c+210.6, 1076.4, 1081.8, 94, 3.6, 2.2); kap_(g, c-206.4, c+206.4, 1108, 'r3 r3.4+.8 r1.4+.8 r2.2+1', 0, 30)
    for s in (1, -1):
        # baksteen en hoekblokken
        u, w = Z(s, 155.6, 206); vk = box(u, 1108, w, 1379); ys = [1108.6+12.88*i for i in range(22)]; ys[-1] = 1379; B = []
        for i, (a, b) in enumerate(zip(ys, ys[1:])): p = Z(s, 171.4 if i % 2 == 0 else 180.6, 207.4); B.append(box(p[0], a, p[1], b))
        kussens(g, B, 5, 1.6, 2.2, diep=30); [g.vlak(q.buffer(-4.4, join_style=2), 5.8, 1) for q in B]; g.baksteen(vk.bounds, 84, 13, B, 0, .7, BAK, 26, rest=.02); g.vlak(vk.difference(unary_union(B)).buffer(-.3, join_style=2), -.7, 25, MORTEL); g.vlak(unary_union(B).buffer(-.4, join_style=2), 1.4, 29)
        # pilasters met hun lijsten
        for a, b in ((55.2, 75.2), (136.4, 155.4)): u, w = Z(s, a, b); g.vlak((u, 1206, w, 1379), 3, 24); kap_(g, u, w, 1213.6, 'r1.2+.8 h3+2.6 r2.4+.8', 3, 24); kap_(g, u, w, 1221.4, 't2+1 r.6', 3, 24); kap_(g, u, w, 1379, 'r6.4+4 r1.4-.6 h3-2.4 t2.4+.4 r1.4-.8', 3, 24)
        u, w = Z(s, 136.4, 155.4); g.vlak((u, 1107, w, 1184), 2, 24); u, w = Z(s, 55.2, 155.4); g.vlak((u, 1183, w, 1208), 3, 24); kap_(g, u, w, 1193.6, 'r1+.6 h3.4+3 r1.4+3 r2.4+.8 r2.4+1', 3, 24); kap_(g, u, w, 1207.6, 'r2 r2+.8 r1+.6', 3, 24)
        # het vak met de krans en het borstbeeld
        u, w = Z(s, 77.6, 132.2); x = (u+w)/2; q = box(u+5, 1118, w-5, 1168); g.vlak((u, 1113, w, 1173), 2.4, 1, N, [q]); verdiept(g, q, 2.4, 2); pw = [(u+2.5, 1115.5), (w-2.5, 1115.5), (w-2.5, 1170.5), (u+2.5, 1170.5), (u+2.5, 1115.5)]; g.samen(lambda: [g.knop(a, b, 1.3, 'k1.3+1.2', 2.4) for e, f in zip(pw, pw[1:]) for a, b in [(e[0]+(f[0]-e[0])*k/14, e[1]+(f[1]-e[1])*k/14) for k in range(14)]]); rand_(g, q, 'r.8+.8', 2.4, 0)
        dieper(g, 1.3, lambda: (krans(g, x, 1142.6, 16.4, 6, 24, .4), kring(g, x, 1142.6, 12.2, 'r1+.8', .4), klein_borst(g, x, 1142.6, 21, -s, .4)), 0, 1)
        for k in (1, -1):
            steel(g, [(x, 1123), (x+k*4, 1119.6), (x+k*8, 1121.6), (x+k*3, 1124)], .9, .7, 1, 1.2)
            for l in (1, -1): Y = lambda d: 1142.6+l*d; steel(g, [(x+k*8, Y(17.6)), (x+k*13, Y(22.6)), (x+k*17, Y(18.6)), (x+k*20.4, Y(22)), (x+k*19.6, Y(15.6)), (x+k*21.6, Y(12))], 1, .7, .4, 1.2)
        # de boogzwik
        q = delen(box(*[Z(s, 14, 72.4)[0], 1112, Z(s, 14, 72.4)[1], 1176]).difference(Point(c, y).buffer(73, quad_segs=24))); q = max(q, key=lambda k: k.area).buffer(-.3, quad_segs=3).buffer(.3, quad_segs=3).simplify(.05); treden_(g, q, [(1.2, 1), (2.6, .6), (3.6, .3)])
        # zijlicht: houten kozijn met een paneel onder het glas
        u, w = Z(s, 76, 136); zijlicht(g, (u, 1209, w, 1364)); g.vlak((u, 1363, w, 1379), -4, 24); g.kroon(u, w, 1379, 'r6.4+3 r1.4-.6 h3-1.6 r2.4-.4 r1.4-.4', -4, links=0, rechts=0, diep=1)
    g.boog(c, y, r, 'r2.4+1 r1.4+.6 r4+.6 r1.6+.6 h2.6+1.6 r2+.8', 0, onder=1184); wigsteen(g, (c-8, c+8), (c-4.6, c+4.6), [(9, 1107.4), (9.4, 1110), (6.4, 1113), (5.4, 1120), (7, 1125), (5, 1128.6)], 24); bol(g, c, 1118, 2.4, 3.4, 4, 0, 1.8, 5.6)
    portaaldeur(g, c, y, r)
    # de stoep, met de voetstukken en de lantaarns
    for i in range(10): g.vlak((c-155, 1379+7.95*i, c+155, 1458.6), 6+7*i, 24 if not i else 1)
    for s in (1, -1):
        u, w = Z(s, 159.6, 205.8); m = (u+w)/2; q = box(u+3.6, 1399, w-3.6, 1432.6); g.vlak((u, 1388, w, 1439), 70, 24, N, [q]); verdiept(g, q, 70, 1.6, 'r1+1'); rand_(g, q, 'r1.4+.8 r1-.5', 70, 0); kap_(g, u, w, 1388.6, 'r1.4+.6 h3+2.4 r1+.6 r3+.8', 70, 24); kap_(g, u, w, 1397, 'r1.6+1 r1-.6', 70, 1); g.vlak((u-3.4, 1439, w+3.4, 1450), 73, 24); g.vlak((u-4.6, 1450, w+4.6, 1458.6), 75, 24)
        a, b = sorted((c+s*205, c+s*231)); g.kroon(a, b, 1388.6, 'r1.4+.6 h3+2.4 r1+.6 r3+.8', 2, links=0, rechts=0, diep=24); g.vlak((a, 1388, b, 1458.6), 2, 24); g.vlak((a, 1440, b, 1458.6), 5, 24); g.kroon(a, b, 1396, 'r2.4+1', 2, links=0, rechts=0, diep=1); lantaarn(g, m, 1380, 48)


def zijlicht(g, v):
    """Houten kozijn met glas en een dicht paneel eronder, terug in de opening."""
    x0, y0, x1, y1 = v; r = y1-30; g.vlak(v, -9, 22, HOUT, [box(x0+6, y0+13, x1-6, r-4), box(x0+6, r+7, x1-6, y1-5)]); g.kroon(x0, x1, y0+12, 'r1.4+1 h1.6+1.4 r1+.6', -9, links=0, rechts=0, diep=10, mat=HOUT); g.vlak((x0+5, y0+12, x1-5, r-3), -13, 18, GLAS); rand_(g, (x0+6, y0+13, x1-6, r-4), 'o2+1.6', -11.4, 1, HOUT); g.vlak((x0+5, r+6, x1-5, y1-4), -12, 18, HOUT); rand_(g, (x0+6, r+7, x1-6, y1-5), 'o2+1.6', -11.4, 1, HOUT); g.vlak((x0+13, r+12, x1-13, y1-10), -10.6, 14, HOUT); g.kroon(x0, x1, r+7, 'r1+.6 h2+1.6 r2+.8', -9, links=0, rechts=0, diep=10, mat=HOUT)


def portaaldeur(g, c, y, r):
    """Dubbele paneeldeur met een rond bovenlicht; in elke vleugel een ronde rozet waar de panelen omheen lopen."""
    waaier_ = Polygon([*cirkelboog(c, y, r-6, 180, 0, stap=6)]); g.vlak(poort(c-r, c+r, 1186, y), -13, 24, HOUT, [waaier_]); g.vlak(waaier_.buffer(.6), -17, 22, GLAS); g.lijst(cirkelboog(c, y, r-6, 0, 180, stap=6), 'o2+1.6', -15.4, 5, HOUT)
    for a in (45, 90, 135): k = math.radians(a); staaf_ = [(c+12*math.cos(k), y-12*math.sin(k)), (c+(r-5)*math.cos(k), y-(r-5)*math.sin(k))]; g.vlak(LineString(staaf_).buffer(1.2, cap_style=2), -14, 18, HOUT)
    g.vlak(Polygon([*cirkelboog(c, y, 13, 180, 0, stap=9), *cirkelboog(c, y, 10, 0, 180, stap=9)]), -14, 18, HOUT)
    g.vlak((c-r, 1183, c+r, 1222), -11, 24, HOUT, [box(c-46, 1207.6, c-4.6, 1217), box(c+4.6, 1207.6, c+46, 1217)]); g.kroon(c-r, c+r, 1194, 'r1+.6 h3.4+3 r1.4+1.6 r2.4+.8 r2.4+1', -11, links=0, rechts=0, diep=12, mat=HOUT); g.kroon(c-r, c+r, 1205, 'r1.4+.8 r2+.8', -11, links=0, rechts=0, diep=12, mat=HOUT)
    for s in (1, -1):
        a, b = sorted((c+s*4.6, c+s*46)); g.vlak((a-.4, 1207, b+.4, 1217.6), -14, 20, HOUT); rand_(g, (a, 1207.6, b, 1217), 'o1.6+1.2', -13.4, 1, HOUT)
        x0, x1 = sorted((c+s*.6, c+s*r)); m = (x0+x1)/2; rond_v = Point(m, 1275).buffer(14, quad_segs=10); P = [box(p, u, q, w).difference(rond_v) for p, q in ((x0+6, m-3.4), (m+3.4, x1-6)) for u, w in ((1227, 1271.6), (1278.4, 1322))]; P = [k.simplify(.05) for k in P]
        vleugel_(g, (x0, 1222, x1, 1378.6), [*P, (x0+6, 1342, x1-6, 1368)], -13, HOUT, 2.4, 22); kring(g, m, 1275, 9, 'r1+1 h2+.8 r1+.4', -13, HOUT); bloem(g, m, 1275, 8, 8, -13, HOUT); g.kroon(x0, x1, 1337.6, 'r2+1.4 k2.4+1.6 r1.6+.6 h2.4-1.8 r1-.4', -13, links=0, rechts=0, diep=2, mat=HOUT)
        q = Polygon([(m-17, 1351), (m-13, 1347.6), (m+13, 1347.6), (m+17, 1351), (m+17, 1359), (m+13, 1362.4), (m-13, 1362.4), (m-17, 1359)]); rand_(g, q, 'r1+1', -14.4, 1, HOUT)
    g.vlak((c-1.8, 1222, c+1.8, 1378.6), -11.4, 14, HOUT)


def lantaarn(g, x, onder, uit):
    """Een ijzeren kandelaber met vier glazen bollen op een voet van bladkrullen."""
    piron(g, x, uit, [(6, onder), (6.4, onder-4), (4, onder-7), (3, onder-14), (4.6, onder-18), (3.4, onder-24), (2, onder-32), (3.6, onder-36), (5.4, onder-44), (5.8, onder-52), (4.4, onder-60), (2.4, onder-72), (1.8, onder-84), (3, onder-87), (3.4, onder-90), (1.8, onder-93), (1.6, onder-104), (2.6, onder-106), (2.6, onder-109), (0, onder-109)], STAAL)
    for s in (1, -1):
        steel(g, [(x+s*1, onder-90), (x+s*6, onder-86), (x+s*12, onder-87), (x+s*16.4, onder-93), (x+s*17.8, onder-101)], 1.5, 1.2, uit-1.5, 1.6, STAAL); krul(g, x+s*8, onder-93, 3.4, s, 180, 1.5, .3, uit=uit-1.4, mat=STAAL); g.draai(x+s*17.8, onder-101, 1.8, 'r1.4+1 r1.4+.8', uit, mat=STAAL); [bloemblad(g, x+s*1.4*k, onder-46, 14, 4, 180+s*12*k, 2, uit+4, .5, STAAL) for k in (0, 1)]
        steel(g, [(x+s*3, onder-22), (x+s*7, onder-18), (x+s*9, onder-10), (x+s*13.6, onder-4), (x+s*17.6, onder-3)], 2, 1.4, uit, 1.4, STAAL); krul(g, x+s*15.6, onder-5, 3.2, s, 270, 1.4, .34, uit=uit, mat=STAAL); [bloemblad(g, x+s*a, onder-b, l, 5, s*h, 2, uit+3, .5, STAAL) for a, b, l, h in ((4, 24, 13, 150), (7, 14, 11, 130), (2, 12, 11, 165))]
    for a, b in ((0, 109), (0, 123.4), (-17.8, 109.6), (17.8, 109.6)): bal(g, x+a, uit+(7 if (a, b) == (0, 109) else 0), onder-b, 6.9, WIT)
    bloemblad(g, x, onder-3, 16, 6, 0, 2.4, uit+5, .5, STAAL)


def fig_13(g):
    # 13: portaal met een boog in het vooruitspringende midden en twee deuren opzij, met zuilen op voetstukken.
    c = 758; y = 1268.6; r = 63.4; Z = lambda s, a, b: sorted((c+s*a, c+s*b)); D = [box(Z(s, 118, 178)[0], 1303, Z(s, 118, 178)[1], 1437) for s in (1, -1)]; N_ = [box(Z(s, 126, 172)[0], 1210, Z(s, 126, 172)[1], 1244.6) for s in (1, -1)]
    g.vlak((c-219, 1170, c+219, 1437), 0, 28, N, [box(c-98, 1100, c+98, 1500), *D, *N_]); g.vlak((c-98, 1185, c+98, 1437), 12, 28, N, [poort(c-r, c+r, 1438, y)])
    g.boog(c, y, r, 'r2+.8 r1.2+.6 r3+.4 r1.2+.8 r2.4+.4 h2+1.4 r1.6+.8', 12, onder=1270); wigsteen(g, (c-7, c+7), (c-4.6, c+4.6), [(20, 1184), (17, 1204)], 1); wigsteen(g, (c-2, c+2), (c-1.4, c+1.4), [(21, 1187), (18.4, 1202)], 1)
    for s in (1, -1):
        q = delen(box(Z(s, 14, 75)[0], 1189, Z(s, 14, 75)[1], 1242).difference(Point(c, y).buffer(82, quad_segs=24))); q = max(q, key=lambda k: k.area).buffer(-1, quad_segs=4).buffer(1, quad_segs=4).simplify(.05); rand_(g, q, 'r1.4+1 r1-.6', 12, 1)
        a, b = Z(s, r, 78); kap_(g, a, b, 1277, 'r1.6+.8 h3+2.6 r1+.8 r3+.8', 12, 28); kap_(g, a, b, 1286, 't3+1.4', 12, 28); a, b = Z(s, 62.6, 88); g.vlak((a, 1437, b, 1455.4), 14, 28)
        # zijvak
        a, b = Z(s, 98, 199); [g.kroon(a, b, h, l, 0, links=0, rechts=0, diep=2) for h, l in ((1278, 'r1.6+.8 h3+2.4 r1+.8 r4+.8'), (1287, 't3+1.2'))]
        x = c+s*149; rand_(g, oren(x, 34, 1200, 1253, 2.6, 0, 5, 14), 'r1.4+2.4 r1-.6', 0, 1); g.vlak(Polygon(oren(x, 33, 1201, 1252, 2.6, 0, 5, 13)).difference(box(x-26, 1207, x+26, 1247.6)), 1.6, 1); rand_(g, (x-23, 1210, x+23, 1244.6), 'r1.4+.8 h1.6+.8', 0, 0); verdiept(g, box(x-23, 1210, x+23, 1244.6), 0, 4); kap_(g, x-34, x+34, 1201, 'r1.4+1 h2.6+2.4 r2+1', 2.4, 1)
        a, b = Z(s, 118, 178); g.omlijst((a, 1303, b, 1437), 'r1.4+1 h1.4+.8 r3.4+.4 r1.2+.8 h2+1 r2+.8', 0); [g.vlak(Z(s, 107, 189)[:1]+[1437+6.1*i]+Z(s, 107, 189)[1:]+[1455.4], 6+9*i, 26 if not i else 1) for i in range(3)]
        # zuilen op voetstukken
        for x, U in ((c+s*209, 2), (c+s*88, 16)):
            g.draai(x, 1380.6, 12.4, 't3.2+1.4 r1-1.8 t2.4+.6 r.6-.6', U); g.vlak((x-14, 1380.4, x+14, 1386.4), U+14, 14); g.schacht(x, 1373.6, 1201.4, 10.4, 9.6, U); g.draai(x, 1201.8, 9.6, 't2+1 r6-1 r1+1 k3.6+3.4', U); g.vlak((x-14.6, 1184.8, x+14.6, 1189.6), U+14.6, 14)
            g.vlak((x-14, 1393, x+14, 1426), U+14, 14); kap_(g, x-14, x+14, 1394, 'r1.4+.8 h3+2.4 r3+1', U+14, 14); g.vlak((x-14, 1425, x+14, 1437.4), U+14, 14); kap_(g, x-14, x+14, 1437, 'r8.4+3 h3-2.4 r1-.4', U+14, 14); g.vlak((x-18.4, 1437, x+18.4, 1455.4), U+18.4, 14)
    # hoofdgestel: opzij en het vooruitspringende midden
    A, B, K = 'r3.4 r4.4+.8 r1.2+.8 k2.6+1.8 r3.6+1', 'r1.4+.8 h2.6+2 r6.4+1 r1+4 r4+.8 r1+.8 o4.6+4 r2+1', dict(diep=26)
    for a, b, U, l, w in ((539, 661, 12, 2, 0), (855, 977, 12, 0, 2), (660, 856, 26, 2, 2)):
        g.vlak((a, 1150, b, 1186), U, 26); g.kroon(a, b, 1185.4, A, U, links=l, rechts=w, **K); g.kroon(a, b, 1154.4, B, U, links=l, rechts=w, **K)
        a1, b1 = a-(3 if l else 0), b+(3 if w else 0); g.tanden(a1, b1, 1144.6, 1149.8, round((b1-a1)/3.9), U+3.2, 2)
    for x, U in ((549, 12), (670, 26), (758, 26), (846, 26), (967, 12)): kring(g, x, 1162, 4.4, 'r1.2+2.2 k2+1.4 r1.2-2', U); g.knop(x, 1162, 4.6, 'r4.4', U-.4)
    # de attiek met ruiten en een balustrade
    R_ = 'r1.4+.8 h2.6+2 r1+.6 r2.6+.8'
    for s in (1, -1):
        a, b = Z(s, 98, 200); g.vlak((a, 1092, b, 1131.4), 4, 20); g.kroon(a, b, 1094.6, R_, 4, links=0, rechts=0, diep=20); g.kroon(a, b, 1131.4, 'r7+1 r1.4-.4', 4, links=0, rechts=0, diep=1)
        x = c+s*149; ru = Polygon([(x-15, 1109), (x, 1095.6), (x+15, 1109), (x, 1122.4)]); [rand_(g, k, 'r1.6+2.8 r1.2-1.4 r.4-1.4', 4, 1) for k in delen(box(x-49, 1099.6, x+49, 1118.6).difference(ru))]; piramide(g, [(x-10, 1109), (x, 1099.6), (x+10, 1109), (x, 1118.4)], 4, 4.4)
        for x, U in ((c+s*209, 10), (c+s*88, 22)): g.vlak((x-8.6, 1092, x+8.6, 1131.4), U, 22); kap_(g, x-8.6, x+8.6, 1094.6, R_, U, 22); kap_(g, x-8.6, x+8.6, 1131.4, 'r7+1.2 r1.4-.4', U, 22); g.vlak((x-8.6, 1081.4, x+8.6, 1087.4), U, 22)
    g.kroon(c-80, c+80, 1094.6, R_, 14, links=0, rechts=0, diep=6); g.vlak((c-80, 1121.6, c+80, 1131.4), 14, 6); g.kroon(c-80, c+80, 1131.4, 'r7+1 r1.4-.4', 14, links=0, rechts=0, diep=1); g.balusters(c-78.6, c+78.6, 11, 1122, 1094.6, 3.2, None, 4)
    g.vlak((c-240, 1455.4, c+240, 1459), 42, 26)


@blad('046L', 'Deur- en venstergroepen: dertien loggia\'s, poorten, drielichten en winkelpuien, met kapitelen en voeten in het groot', (16, 6), 1475)
def _(b, H):
    g = Gevel(b, H)
    for f, d in ((fig_1, 1.4), (fig_2, 1.2), (fig_3, 1.6), (fig_4, 1.7), (fig_5, 1.4), (fig_6, 1.3), (fig_7, 1.35), (fig_8, 1.6), (fig_9, 1.6), (fig_10, 1.6), (fig_11, 1.8), (fig_12, 1.25), (fig_13, 1.4)): dieper(g, d, lambda: f(g))
