"""Gugel, plaat IV.67: exedre en embarcadère. Een halfronde tuinbank onder een gebogen dak, en een aanlegplaats met een open hal, een loopbrug en een steiger."""
from i_161_tuinhuis import *
from i_162_klokketorens import vierpas
from shapely.geometry.polygon import orient

B_205 = '239L'


def zet_(g, graden, naar, dy, doe, spiegel=False):
    """Zet een bouwwerk met zijn oorsprong op naar = (x, uit), gedraaid om de staande as en dy lager; `spiegel` verwisselt links en rechts."""
    i = len(g.b.d); keer_h(g, graden, (0, 0), naar, doe); L = g.b.d[i:]; m = L[0]['m'][:]; m[11] -= dy
    if spiegel: m[0], m[4], m[8] = -m[0], -m[4], -m[8]
    g.b.d[i:] = [{'g': [e for w in L for e in w['g']], 'm': m}]


# ---- De exedre: een halve ring om het punt (0, 0); hoek 0 is links, 90 recht naar voren ----
RP, RB, RN_, RV, RA = 282., 149., 217., 336., 104.                          # straal van de voorste stijlen, de bankwand, de nok en de twee dakranden
YN, YG, YV = 240., 285., 494.; VAK = 180/7                                 # hoogte van nok, goot en vloer; de hoek van een vak


def pol(a, r): t = math.radians(a); return (-r*math.cos(t), r*math.sin(t))


def bogen(a0, a1, stap): n = max(1, round((a1-a0)/stap)); return [a0+(a1-a0)*i/n for i in range(n+1)]


def ring_a(g, r, P, a0, a1, mat=HOUT, einden=(0, 0), stap=2.6):
    """Een balk of lijst langs de cirkel: P = [(naar buiten, y), ...]; `einden` zijn de rechte stukken voorbij de middellijn."""
    V = [pol(a, r) for a in bogen(a0, a1, stap)]; V = ([(V[0][0], -einden[0])] if einden[0] else [])+V+([(V[-1][0], -einden[1])] if einden[1] else []); g.zet(mat, 5, [round(w, 2) for x, u in V[::-1] for w in (x, -u)], 0, [round(w, 2) for v, y in P for w in (v, g.H-y)])


def regel_a(g, r, b, y0, y1, a0, a1, mat=HOUT, einden=(0, 0)): ring_a(g, r, [(b, y1), (b, y0), (-b, y0), (-b, y1)], a0, a1, mat, einden)


def sector(r0, r1, a0, a1, stap=2.6): A = bogen(a0, a1, stap); return [pol(a, r1) for a in A]+[pol(a, r0) for a in A[::-1]]


def plaat_a(g, r0, r1, a0, a1, y0, y1, mat=N): g.zet(mat, 2, round(g.H-y1, 2), round(g.H-y0, 2), [round(w, 2) for x, u in sector(r0, r1, a0, a1)[::-1] for w in (x, -u)])


def raak(g, a, r, doe): keer_h(g, a-90, (0, 0), pol(a, r), doe)            # een stuk dat raakt aan de cirkel, met x = 0 in het raakpunt


def straal_(g, a, doe): wandvlak(g, pol(a, RV), pol(a, RA), doe)           # het staande vlak door de as; x = 0 aan de buitenste dakrand


def delen_a(g, a0, a1, r, b, doe):
    """Plankjes van ongeveer b breed langs de cirkel; doe(h, breedte, nummer, aantal)."""
    n = max(1, round(math.radians(a1-a0)*r/b)); d = (a1-a0)/n; w = 2*r*math.sin(math.radians(d/2)); [raak(g, a0+(i+.5)*d, r, lambda h: doe(h, w, i, n)) for i in range(n)]


def leuningdeel(h, x, w, u=1.4):
    """Een plank van de borstwering: een spitse boog met een blad erin, twee nopjes en een druppel."""
    boog_ = Polygon([(x-5.4, 453), *[(x-5.4*(1-t)**.8, 453-12.6*math.sin(t*math.pi/2)) for t in (i/7 for i in range(1, 7))], (x, 440), *[(x+5.4*(1-t)**.8, 453-12.6*math.sin(t*math.pi/2)) for t in (i/7 for i in range(6, 0, -1))], (x+5.4, 453), (x+4.4, 453.4), (x+3, 448.6), (x+.7, 446.4), (x+.7, 455), (x-.7, 455), (x-.7, 446.4), (x-3, 448.6), (x-4.4, 453.4)])
    bk(h, (x-w/2+.2, 437, x+w/2-.2, 460), u, -u, HOUT, [boog_.buffer(0), Point(x-2.6, 452.8).buffer(1.1, 4), Point(x+2.6, 452.8).buffer(1.1, 4), Point(x, 456.8).buffer(1.2, 4)], .1)


def friesdeel(h, x, w, diep, u=1.3):
    """Een plank van het fries onder de balk, met zandlopers op de naden en een ronde punt die `diep` onder de regel hangt."""
    P = box(x-w/2+.2, 283, x+w/2-.2, 312); G = unary_union([Point(x+s*w/2, y).buffer(r, 6) for s in (-1, 1) for y, r in ((289.4, 2.6), (305.6, 2.6), (297.5, 1.7))]+[box(x+s*w/2-.8, 289, x+s*w/2+.8, 306) for s in (-1, 1)]); [bk(h, d, u, -u, HOUT, klein=.2) for d in delen(P.difference(G))]
    bk(h, box(x-w/2+.2, 319.6, x+w/2-.2, 320+diep*.4).union(schaal_(Point(x, 320+diep*.4).buffer(1, 8), w/2-.2, diep*.6)), u, -u, HOUT)


def goothanger(h, w, i, n):
    """Een deel van de gezaagde sierlijst onder de dakrand: bolle onderkant, een gat in het midden en twee schuine blaadjes op de naad."""
    v = box(-w/2+.15, 287, w/2-.15, 296).union(Point(0, 295.6).buffer(5.6, 8)).union(Point(-w/2+3.6, 295.4).buffer(3.4, 6)).union(Point(w/2-3.6, 295.4).buffer(3.4, 6)).intersection(box(-w/2+.15, 0, w/2-.15, 999))
    B_ = [wentel_(schaal_(Point(s*w*.28, 292.6).buffer(1, 5), 1.5, 3.8), s*32, origin=(s*w*.28, 292.6)) for s in (-1, 1)]; bk(h, v, .9, -.9, HOUT, [Point(0, 295).buffer(2, 6), *B_], .1); m = max(1, round(w/7)); [bk(h, Point(-w/2+(j+.5)*w/m, 286).buffer(w/m*.46, 5).intersection(box(-99, 284, 99, 999)), 2.6, .9) for j in range(m)]


def nokdeel(h, w, i, n):
    """Een deel van de nokkam: een plank met een krul van gaten tussen twee regels."""
    bk(h, (-w/2+.1, 224.6, w/2-.1, 238.6), .8, -.8, STAAL, [Point(0, 231.6).buffer(3.6, 7).difference(Point(0, 233.4).buffer(1.6, 5)), *[Point(s*w*.36, y).buffer(1.5, 5) for s in (-1, 1) for y in (227.8, 235.2)]], .1)


def rooster(h, x0, x1, n, u=1.):
    """Kruislings latwerk tussen x0 en x1 met n ruiten naast elkaar en elf boven elkaar."""
    s = (x1-x0)/n; t = 95/11; W = unary_union([LineString([(x0+i*s, 330), (x0+(i+(11 if k else -11))*s, 425)]).buffer(1.15, cap_style=2) for i in range(-11, n+12) for k in (0, 1)]).intersection(box(x0, 330, x1, 425)); [bk(h, d, u, -u, HOUT, klein=.1) for d in delen(W)]


def latwand(h, l, n, stijl=()):
    """De gesloten wand achter de bank en op de einden: fries, latwerk en een borstwering eronder."""
    for y0, y1, u in ((274, 283, 4), (312, 320, 3), (425, 432, 2.4), (432, 437, 3.4), (460, 468, 3)): bk(h, (0, y0, l, y1), u, -u)
    X = sorted({0, l, *stijl})
    for a, e in zip(X, X[1:]): p, q = a+(2.2 if a else 0), e-(2.2 if e < l else 0); bk(h, (p, 319.8, q, 330.2), 1.4, -1.4, HOUT, [box(p+4, 322.4, q-4, 327.6).union(box(p+6, 321.4, q-6, 323))]); rooster(h, p, q, max(1, round((q-p)/8.6)))
    for x in stijl: bk(h, (x-2.4, 283, x+2.4, 468), 2.2, -2.2)
    m = round(l/13.4); [(leuningdeel(h, (i+.5)*l/m, l/m), friesdeel(h, (i+.5)*l/m, l/m, 0.1)) for i in range(m)]


def stijl_a(g, a, r, w=9., voet=470):
    def doe(h):
        paal(h, (0, 274), (0, voet), w, w/2, -w/2, 1.2)
        for y0, y1, k in ((283, 286, 1), (311, 321, 1), (327, 330, 1.4), (430, 438, 1.4), (459.6, voet, 1.6)): bk(h, (-w/2-k, y0, w/2+k, y1), w/2+k, -w/2-k)
    raak(g, a, r, doe)


def spant_a(g, a):
    """Een spant in de straal: trekbalk, makelaar, kepers, schoren en een korbeel onder de overstek."""
    k = (YG-YN)/(RV-RN_); m = RV-RN_; dk = lambda x: YN+abs(x-m)*(k if x < m else (YG-YN)/(RN_-RA))
    def doe(h, l):
        for x0, x1 in ((5, m), (m, l-5)): bk(h, [(x0, dk(x0)+3.2), (x1, dk(x1)+3.2), (x1, dk(x1)+10.6), (x0, dk(x0)+(8.4 if x0 < m else 10.6))] if x0 < m else [(x0, dk(x0)+3.2), (x1, dk(x1)+3.2), (x1, dk(x1)+8.4), (x0, dk(x0)+10.6)], 3, -3)
        p, q = RV-RP, RV-RB; bk(h, (p-6, 273.4, q+6, 282.4), 3.6, -3.6); bk(h, (m-3.6, 246, m+3.6, 279), 4.2, -4.2)
        for s, e in ((-1, 34), (1, 30)): paal(h, (m+s*3.6, 272), (m+s*e, dk(m+s*e)+10), 5, 2.4, -2.4); bk(h, (m+s*(e+1)-2.4, dk(m+s*(e+1))+10, m+s*(e+1)+2.4, 274), 2.2, -2.2)
        for x, s in ((p, -1), (q, 1)): bk(h, pad(f'{x+s*4},286 {x+s*4},312 B{x+s*6},300,{x+s*18},292,{x+s*(38 if s < 0 else 30)},{dk(x+s*(38 if s < 0 else 30))+8:.1f} {x+s*(28 if s < 0 else 22)},{dk(x+s*(28 if s < 0 else 22))+9:.1f} B{x+s*14},286,{x+s*8},286,{x+s*4},286'), 2, -2)
    straal_(g, a, doe)


def exedre(g, a0, a1, snede=False):
    """De halfronde bank van hoek a0 tot a1; met `snede` komt ook de fundering onder de grond in beeld."""
    heel = not snede; E_ = (52, 52) if heel else (0, 0); S_ = [i*VAK for i in range(8) if a0-.1 <= i*VAK <= a1+.1]; deur = (3*VAK, 4*VAK)
    vakken = [(max(a0, i*VAK), min(a1, (i+1)*VAK)) for i in range(7) if (i+1)*VAK > a0+.1 and i*VAK < a1-.1]; open_ = lambda p: p[0] >= deur[0]-.1 and p[1] <= deur[1]+.1
    # de stenen voet, de vloer met zijn ingelegde vakken, en de stoep
    uit_ = [bogen(max(a0, 0), deur[0], VAK/3)]+([bogen(deur[1], a1, VAK/3)] if a1 > deur[1] else [])
    for A in uit_: voet_a(g, [pol(a, 287) for a in A]); ring_a(g, 280, [(12, 472.4), (12, 469.4), (10, 467.6), (-10, 467.6), (-10, 472.4)], A[0], A[-1], N)
    voet_a(g, [pol(a, 144) for a in bogen(a0, a1, VAK/2)[::-1]]); ring_a(g, 149, [(8, 472.4), (8, 467.6), (-8, 467.6), (-8, 472.4)], a0, a1, N)
    if heel:
        for s in (-1, 1): P = [(s*145, 0), (s*286.6, 0)]; P = P if s < 0 else P[::-1]; voet_a(g, P); lig(g, min(p[0] for p in P), max(p[0] for p in P), 8, -5, 467.6, 472.4, N)
    plaat_a(g, 150, 281, a0, a1, YV, 500, N)
    for p, q in vakken: plaat_a(g, 194, 260, p+(2.2 if p > a0+.1 or heel else 0), q-(2.2 if q < a1-.1 or heel else 0), YV-.8, YV+.4, BAK)
    for i in range(3): r = 282+(i+1)*21; plaat_a(g, 288.3 if i else 282, r, max(a0, deur[0]+.4), min(a1, deur[1]-.4), 498+i*10.2, 508+i*10.2 if i < 2 else 528, N)
    for a in deur:
        if a0 < a < a1+.1: s = -1 if a < 90 else 1; wandvlak(g, pol(a, 356), pol(a, 281), lambda h, l: bk(h, [(0, 528), (0, 511), (22, 511), (l-20, 495), (l, 495), (l, 528)], 3 if s < 0 else 9, -9 if s < 0 else -3, N))
    if snede: plaat_a(g, 150.2, 280, a0, a1, 500.2, 557, GROND); plaat_a(g, 262, 296, a0, a1, 541, 558, BETON); plaat_a(g, 134, 162, a0, a1, 541, 558, BETON); plaat_a(g, 280.2, 288, a0, a1, 494.4, 541, N); plaat_a(g, 140, 150, a0, a1, 472, 541, N); plaat_a(g, 296.2, 372, a0, a1, 528.4, 557.6, GROND); plaat_a(g, 288.2, 296.1, a0, a1, 528.4, 540.9, GROND)
    # de voorste ring: stijlen, balk, fries en borstwering
    for a in S_: stijl_a(g, a, RP, voet=470 if not any(abs(a-d) < .1 for d in deur) else 495); stijl_a(g, a, RB, 8)
    regel_a(g, RP, 4, 274, 283, a0, a1); regel_a(g, RP, 3, 312, 320, a0, a1); regel_a(g, 324, 1.6, 283, 291, a0, a1, HOUT, E_); regel_a(g, 116, 1.6, 283, 291, a0, a1, HOUT, E_)
    for p, q in vakken:
        n = 9; hang = (9, 7.4, 4.6, 6.4, 7.6, 6.4, 4.6, 7.4, 9); delen_a(g, p, q, RP, 14, lambda h, w, i, n: friesdeel(h, 0, w, hang[min(8, i)] if q-p > 20 else hang[8-i] if i < 9 else 5))
        if not open_((p, q)) and not (snede and q > deur[0]+.1):
            d = math.degrees(6/RP); p_, q_ = p+d, q-d; delen_a(g, p_, q_, RP, 14, lambda h, w, i, n: leuningdeel(h, 0, w)); ring_a(g, RP, [(3, 437), (4.6, 435), (4.6, 432.4), (2.6, 431), (-2.6, 431), (-4.6, 432.4), (-4.6, 435), (-3, 437)], p_, q_); regel_a(g, RP, 3, 460, 467.6, p_, q_); regel_a(g, RP, 3.8, 462.4, 465, p_, q_)
    # de bankwand met latwerk, en de bank ervoor
    for p, q in vakken:
        A = bogen(p, q, VAK/4)
        for a, e in zip(A, A[1:]): wandvlak(g, pol(a, RB), pol(e, RB), lambda h, l: latwand(h, l, 2))
    if heel:
        for s in (-1, 1): P = [(s*(RB+4), 0), (s*(RP-4), 0)]; P = P if s < 0 else P[::-1]; wandvlak(g, *P, lambda h, l: latwand(h, l, 14, (l/2,)))
    plaat_a(g, 153, 186, a0, a1, 458.6, 462.6, HOUT); ring_a(g, 183, [(1.4, 468), (1.4, 462.6), (-1.4, 462.6), (-1.4, 468)], a0, a1)
    for a in bogen(a0, a1, VAK/2): a = min(max(a, a0+.7), a1-.7); wandvlak(g, pol(a, 182), pol(a, 153), lambda h, l: bk(h, pad(f'0,462.8 {l},462.8 {l},494 {l-6},494 B{l-6},486,{l-14},486,{l-15},479 B{l-16},473,6,474,0,468'), 1.6, -1.6))
    # het dak: spanten, twee gebogen schilden, de rechte einden, nok en gezaagde randen
    for a in S_+([a1] if snede and abs(S_[-1]-a1) > 1 else []): spant_a(g, min(a, a1-.7) if snede else a)
    A = bogen(a0, a1, VAK/3)
    for a, e in zip(A, A[1:]):
        b = pol((a+e)/2, 1); dakschild(g, [(*pol(a, RV), YG), (*pol(e, RV), YG), (*pol(e, RN_), YN), (*pol(a, RN_), YN)], 8.3, 6.2, LEI, 'schub', 2.4, buiten=b, beschot=HOUT); dakschild(g, [(*pol(a, RA), YG), (*pol(e, RA), YG), (*pol(e, RN_), YN), (*pol(a, RN_), YN)], 8.3, 6.2, LEI, 'schub', 2.4, buiten=(-b[0], -b[1]), beschot=HOUT)
    if heel:
        for s in (-1, 1):
            for r, t in ((RV, 1), (RA, -1)): dakschild(g, [(s*r, 0, YG), (s*r, -52, YG), (s*RN_, -52, YN), (s*RN_, 0, YN)], 8.3, 6.2, LEI, 'schub', 2.4, buiten=(s*t, 0), beschot=HOUT)
            P = [(s*RA, -52), (s*RV, -52)]; P = P if s < 0 else P[::-1]
            def eind(h, l):                                              # de windveren en het spantje op het einde
                m = RN_-RA if s < 0 else RV-RN_; k0, k1 = (YG-YN)/m, (YG-YN)/(l-m); D = Polygon([(-2, YG+2*k0), (m, YN), (l+2, YG+2*k1), (l+2, YG+2*k1+10), (m, YN+10), (-2, YG+2*k0+10)]); bk(h, D, 3, .6); bk(h, D.intersection(Polygon([(-2, YG), (m, YN), (l+2, YG), (l+2, YG+3), (m, YN+3), (-2, YG+3)])), 4.4, 3); bk(h, (30, 272.6, l-30, 279.6), .5, -3); bk(h, (m-3, YN+9, m+3, 280), 1, -3.4)
            wandvlak(g, *P, eind)
            for z in (RP, RB, RN_): lig(g, s*z-3.4, s*z+3.4, 0, -54, YN+4 if z == RN_ else 269.6, YN+12 if z == RN_ else 273.8, HOUT)
            hals(g, s*RN_, -52, [(5, 241), (5, 238), (3.4, 236), (3.4, 224), (4.6, 222.6), (2, 220), (3.6, 214), (1.8, 210), (2.6, 206), (1.2, 203), (.2, 197)], STAAL)
    for r, y, z in ((RP, 269.6, 273.8), (RB, 271, 273.8), (RN_, YN+4, YN+12)): regel_a(g, r, 3.4, y, z, a0, a1)
    ring_a(g, RN_, [(4, 241.4), (4, 239.6), (1.6, 237.8), (-1.6, 237.8), (-4, 239.6), (-4, 241.4)], a0, a1, LOOD, E_); regel_a(g, RN_, 1.4, 221.6, 224.8, a0, a1, STAAL, E_)
    delen_a(g, a0, a1, RN_, 14, nokdeel); delen_a(g, a0, a1, 331, 21.4, goothanger); delen_a(g, a0, a1, 109, 21.4, goothanger)
    if heel:
        for s in (-1, 1):
            for r, t, D, b in ((RN_, 1, nokdeel, 13), (331, 1, goothanger, 17.33), (109, -1, goothanger, 17.33)): [keer_h(g, 90*s*t, (0, 0), (s*r, -(i+.5)*b), lambda h: D(h, b, 0, 1)) for i in range(round(52/b))]


def voet_a(g, P):
    """De gladde stenen voet: grote blokken met fijne voegen, van buiten gezien van links naar rechts."""
    for a, e in zip(P, P[1:]): wandvlak(g, a, e, lambda h, l: (stenen_h(h, box(0, 472.6, l, 527.6), 27.5, 62 if l > 60 else l*2, 0, 2, N, voeg=.6, y0=472.6), bk(h, (0, 472.6, l, 527.4), -1.6, -14, MORTEL)))


def fig_1(g): zet_(g, 0, (442, -RP), 0, lambda h: exedre(h, 0, 180))


def fig_2(g): zet_(g, -90, (872+RP, 0), 0, lambda h: exedre(h, 2*VAK, 90, True))


# ---- Fig. 3: de plattegrond, links de vloer en rechts de kap ----
def fig_3(g):
    cx, cy = 848., 617.; Q = lambda a, r: (cx-r*math.cos(math.radians(a)), cy+r*math.sin(math.radians(a))); sec = lambda r0, r1, a0, a1: Polygon([Q(a, r1) for a in bogen(a0, a1, 2.6)]+[Q(a, r0) for a in bogen(a0, a1, 2.6)[::-1]])
    # links: vloer, banden, borstwering, bankwand, bank, stijlen en stoep
    bk(g, sec(70, 146, 0, 90), 2, 0, N)
    for r0, r1 in ((131, 138), (90.4, 97)): bk(g, sec(r0, r1, 0, 90), 3, 1.8, BAK)
    for i in range(4): a = i*VAK; bk(g, sec(97.1, 130.9, a+(0 if i else .4), a+3.4) if not i else sec(97.1, 130.9, a-1.7, a+1.7), 3, 1.8, BAK); bk(g, sec(100.6, 127.4, a+(4.8 if not i else 3.3), min(90, a+VAK-3.3)), 2.8, 1.8, BAK)
    bk(g, sec(139.6, 144.4, 0, 3*VAK), 12, 1.8, HOUT); bk(g, sec(72, 76.6, 0, 90), 14, 1.8, HOUT); bk(g, sec(76.8, 89, 0, 90), 7, 5.6, HOUT); [bk(g, sec(76.8, 86, a-.8, a+.8), 5.7, 1.8, HOUT) for a in bogen(2, 88, VAK/2)]
    bk(g, (cx-144.4, 612.4, cx-71.6, 616.9), 14, 0, HOUT)
    for i in range(4):
        for r in (142, 74.4): x, y = Q(i*VAK, r); bk(g, wentel_(box(x-2.8, y-2.8, x+2.8, y+2.8), 90-i*VAK, origin=(x, y)), 18, 0, NOTEN)
    x, y = cx-108.5, 614.6; bk(g, (x-2.4, y-2.4, x+2.4, y+2.4), 17, 0, NOTEN)
    for i in range(3): bk(g, sec(145.9+i*7, 153+i*7, 3*VAK+3.4, 90), 1.7-i*.5, 0, N)
    bk(g, sec(145.9, 170, 3*VAK, 3*VAK+3.3), 3, 0, N)
    for a in range(0, 76, 3): bk(g, sec(167.4, 168.6, a, a+1.8), .8, 0, NOTEN)
    [bk(g, (cx-168.6, 592+i*5.4, cx-167.4, 595.4+i*5.4), .8, 0, NOTEN) for i in range(5)]; [bk(g, (cx-168+i*6, 591.4, cx-164.4+i*6, 592.6), .8, 0, NOTEN) for i in range(20)]
    for a in range(3, 88, 4): bk(g, sec(51.6, 52.6, a, a+2.4), .8, 0, NOTEN)
    # rechts: het beschot in visgraat, de gordingen, de overstek en de spanten
    bk(g, sec(52, 168, 90, 180), 8, 0, HOUT); bk(g, (cx+52, 591.6, cx+168, 616.9), 8, 0, HOUT)
    for k in range(3, 7):
        a, e = max(90.2, k*VAK), (k+1)*VAK; Z = sec(77, 139, a+.2, e-.2); m = math.radians((k+.5)*VAK); o = Q((k+.5)*VAK, 108)
        for t, s in ((Polygon([(cx, cy), Q((k+.5)*VAK, 260), Q(k*VAK-.1, 260)]), 1), (Polygon([(cx, cy), Q((k+.5)*VAK, 260), Q(e+.1, 260)]), -1)) if k < 6 else ((Z, 1),):
            h_ = math.pi-m+math.radians(38*s); d = (math.cos(h_), math.sin(h_)); nx = (-d[1], d[0]); G = unary_union([LineString([(o[0]+nx[0]*j*6-d[0]*90, o[1]+nx[1]*j*6-d[1]*90), (o[0]+nx[0]*j*6+d[0]*90, o[1]+nx[1]*j*6+d[1]*90)]).buffer(2.7, cap_style=2) for j in range(-14, 15)]); [bk(g, q, 10, 7.9, HOUT) for q in delen(G.intersection(Z).intersection(t.buffer(-.1))) if q.area > 1]
    for r0, n, w in ((52.4, 4, 5.9), (140.4, 5, 5.5)): [(bk(g, sec(r0+i*w, r0+(i+1)*w-.5, 90, 180), 10, 7.9, HOUT), bk(g, (cx+r0+i*w, 592, cx+r0+(i+1)*w-.5, 616.9), 10, 7.9, HOUT)) for i in range(n)]
    for i in range(3, 8):
        a = min(179.4, i*VAK)
        if i > 3: bk(g, Polygon([Q(a-1.1*60/52, 52), Q(a-.36*1.1, 168), Q(a+.36*1.1, 168), Q(a+1.1*60/52, 52)]), 15, 9.9, NOTEN); [bk(g, wentel_(box(x-2.6, y-2.6, x+2.6, y+2.6), 90-a, origin=(x, y)), 17, 9.9, NOTEN) for x, y in (Q(a, 142), Q(a, 74.4))]
        for f in (1/3, 2/3): b = i*VAK+f*VAK; 90.6 < b < 180 and [bk(g, Polygon([Q(b-.5*k, r0), Q(b-.5*k, r1), Q(b+.5*k, r1), Q(b+.5*k, r0)]), 13, 9.9, HOUT) for r0, r1, k in ((139, 167.6, 1), (52.4, 77, 2))]
    bk(g, (cx+77, 604, cx+139, 608.4), 15, 7.9, NOTEN); bk(g, (cx+106, 592, cx+110, 616), 14, 7.9, NOTEN); [bk(g, (cx+77+i*7.75, 592.4, cx+84.2+i*7.75, 616.4), 10, 7.9, HOUT) for i in range(8)]; bk(g, (cx+52, 591.4, cx+168, 594), 13, 7.9, HOUT)


# ---- De embarcadère: x is de afstand tot de as, uit de afstand voor de nok, y de hoogte uit figuur 5 ----
UIT_4 = [(0, -150), (48, -150), (96, -104), (252, -104), (252, 108), (70, 108), (44, 136), (0, 136)]


def knop_h(h, x, u, y, hoog=16., r=3.6): k = hoog/16; hals(h, x, u, [(r+.6, y), (r+.6, y-2*k), (r*.6, y-3.4*k), (r*.9, y-6*k), (r*.5, y-8*k), (r, y-10.4*k), (r*1.06, y-12.6*k), (r*.7, y-15*k), (.2, y-16*k)], HOUT)


def hek(h, A, E, dy=0., stijlen=(1, 1), los=5.):
    """Een borstwering van uitgezaagde planken tussen twee stijlen, van buiten gezien van links naar rechts."""
    def doe(k, l):
        p, q = los, l-los; n = max(1, round((q-p)/14.3)); w = (q-p)/n; bk(k, (p, 926+dy, q, 929.4+dy), 5, -5); bk(k, (p, 929.4+dy, q, 934.4+dy), 3, -3); bk(k, (p, 991+dy, q, 995+dy), 3, -3); bk(k, (p, 995+dy, q, 1000+dy), 4, -4)
        for i in range(n):
            x = p+(i+.5)*w; G = [Point(x+s*(w/2-1.9), y+dy).buffer(2.9, 6) for s in (-1, 1) for y in (945, 963.4, 981.6)]+[box(x+s*w/2-1.9, y-1.1+dy, x+s*w/2+1.9, y+1.1+dy) for s in (-1, 1) for y in (945, 963.4, 981.6)]+[Point(x+s*w/2, y+dy).buffer(1.8, 2) for s in (-1, 1) for y in (954.4, 972.8)]
            [bk(k, d, 1.1, -1.1, HOUT, klein=.2) for d in delen(box(x-w/2+.2, 934.4+dy, x+w/2-.2, 991+dy).difference(unary_union(G)))]
    wandvlak(h, A, E, doe)
    for ja, (x, u) in zip(stijlen, (A, E)):
        if ja: stijl_e(h, x, u, 926+dy, 1000+dy); knop_h(h, x, u, 926+dy, 15)


def stijl_e(h, x, u, y0, y1, w=7.6): lig(h, x-w/2, x+w/2, u+w/2, u-w/2, y0, y1); [lig(h, x-w/2-k, x+w/2+k, u+w/2+k, u-w/2-k, a, e) for a, e, k in ((y0-.4, y0+2.4, .8), (y1-9, y1+.2, .7))]


def dak_e(h, voor):
    """De helft van het lange zadeldak: schilden van leien op beschot, sporen, gordingen, nokkam, gootrand en windveren."""
    L = 286.; k = 60/121; dk = lambda u: 771+abs(u)*k
    for s in (1, -1) if voor else (-1,):
        dakschild(h, [(0, s*121, 831), (L, s*121, 831), (L, 0, 771), (0, 0, 771)], 8.6, 6.4, LEI, 'schub', 2.4, buiten=(0, s), beschot=HOUT); n = 17
        for i in range(n): x = (i+.5)*L/n; dwars_h(h, x, lambda q: bk(q, [(s*3, dk(3)+3), (s*119, dk(119)+3), (s*119, dk(119)+7.6), (s*3, dk(3)+7.6)], 2.4, -2.4))
        for u in (75, 112): lig(h, 0, L-3, s*u+3, s*u-3, dk(u)+7.7, dk(u)+14.6)
        lig(h, 0, L, s*121.6, s*119.4, 830, 838); n = 41; w = L/n; [bk(h, Point((i+.5)*w, 838).buffer(w*.47, 5).intersection(box(0, 837.9, 999, 999)).union(box(i*w+.2, 836, (i+1)*w-.2, 838)), s*121.6 if s > 0 else -119.4, 119.4 if s > 0 else -121.6) for i in range(n)]
    lig(h, 0, L-3, 3.4, -3.4, 776.6, 787); lig(h, 0, L, 3.4, -3.4, 768.6, 772.6, LOOD); lig(h, 0, L, 1.4, -1.4, 750.6, 753.4, STAAL); n = 17; w = L/n
    for i in range(n): x = (i+.5)*w; bk(h, (x-w/2+.1, 753.4, x+w/2-.1, 769), .8, -.8, STAAL, [vierpas(x, 761, 5.2), *[Point(x+s*w*.4, y).buffer(1.2, 4) for s in (-1, 1) for y in (756.6, 765.6)]], .1)
    lig(h, L-2.4, L+4, 3.4, -3.4, 750, 782, HOUT); hals(h, L+.8, 0, [(4.4, 750), (4.4, 747.6), (2.6, 746), (2.6, 741), (4.2, 738), (2, 734), (1.6, 726), (3, 723.6), (1, 721), (.2, 709)], STAAL)
    def eind(q, l):                                                      # x = 0 aan de voorkant; de nok ligt op 121
        z = lambda x: 771+abs(x-121)*k; T = [(x, z(x)+11+3.4*abs(math.sin(math.pi*(x-121)/13.4))) for x in np.linspace(0, l, 145)]; W = Polygon([(-1, z(-1)), (121, 771), (l+1, z(l+1)), *T[::-1]]); W = W if voor else W.intersection(box(121, 0, 999, 9999)); bk(q, W, 3, .4)
        R_ = Polygon([(-1, z(-1)-.6), (121, 770.4), (l+1, z(l+1)-.6), (l+1, z(l+1)+3), (121, 774), (-1, z(-1)+3)]); bk(q, R_ if voor else R_.intersection(box(121, 0, 999, 9999)), 5, .2)
    wandvlak(h, (L, 121), (L, -121), eind)


def jukken_e(h, voor):
    """De stijlen onder het dak met hun balken, schoren en trekbalken."""
    k = 60/121
    for x in (33, 96, 248):
        for u in (37, -37): stijl_e(h, x, u, 838, 1000, 8); lig(h, x-6, x+6, u+6, u-6, 990, 1000.4, N)
        def juk(q):                                                      # q.x is de afstand voor de nok
            bk(q, (-41, 838, 41, 847), 3.6, -3.6); bk(q, (-3.4, 786, 3.4, 838), 3, -3)
            for s in (1, -1) if voor else (-1,): bk(q, [(s*41, 846), (s*41, 834), (s*74, 771+74*k+8), (s*84, 771+84*k+8)], 2.6, -2.6); paal(q, (s*3, 834), (s*33, 771+33*k+7), 5, 2.2, -2.2); bk(q, [(s*3, 771+3*k+3), (s*119, 771+119*k+3), (s*119, 771+119*k+8), (s*3, 771+3*k+9)], 2.6, -2.6)
        dwars_h(h, x, juk)
        for u in (37, -37):                                              # schoortjes langs de gootbalk
            for s in (-1, 1): (x > 33 or s > 0) and bk(h, pad(f'{x+s*4},866 B{x+s*5},854,{x+s*12},849,{x+s*24},847 {x+s*4},847'), u+1.8, u-1.8)
    for u in (37, -37): lig(h, 0, 283, u+3.2, u-3.2, 838.2, 846.8)


def kiosk_e(h):
    """Het gesloten hokje in het midden: betimmering van delen, ramen en een fries met uitgezaagde planken."""
    def wand(q, l, n):
        for y0, y1, u in ((847, 850, 1.6), (876, 884, 2), (917.4, 926, 2.4), (962.6, 968, 1.8), (991, 1000, 2.4)): bk(q, (0, y0, l, y1), u, -2)
        for i in range(n+1): x = min(max(l*i/n, 1.4), l-1.4); bk(q, (x-1.4, 884, x+1.4, 917.4), 1.4, -1.8)
        bk(q, (0, 884, l, 917.4), -.4, -1.2, GLAS); m = max(1, round(l/9)); w = l/m; [bk(q, (i*w+.2, y0, (i+1)*w-.2, y1), .6, -1.6) for i in range(m) for y0, y1 in ((926, 962.6), (968, 991))]
        m = max(1, round(l/16.5)); w = l/m
        for i in range(m): x = (i+.5)*w; bk(q, (i*w+.2, 850, (i+1)*w-.2, 876), .8, -.8, HOUT, [Point(x, y).buffer(3.2, 7) for y in (857, 869)]+[Point(x, 863).buffer(1.6, 4)], .1); [q.boog(x, y, 3.2, 'o1.2+1', 0, 180, -180, mat=HOUT) for y in (857, 869)]
    wandvlak(h, (0, 36), (30, 36), lambda q, l: wand(q, l, 2)); wandvlak(h, (30, -36), (0, -36), lambda q, l: wand(q, l, 2)); wandvlak(h, (33, 33), (33, -33), lambda q, l: wand(q, l, 4)); lig(h, 0, 33, 37, -37, 836, 838, HOUT)


def bank_e(h):
    """De dubbele bank: een schot met vier panelen en gesneden kopstukken, en aan elke kant een zitting."""
    a, e = 101, 243; bk(h, (a, 936, e, 1000), 1.6, -1.6); w = (e-a)/4
    for i in range(4):
        x = a+(i+.5)*w; K = Polygon([(x-15, 936.4), (x-15, 931), (x-12.4, 928), (x-12, 922), (x-8, 921), (x-6, 916.4), (x, 914), (x+6, 916.4), (x+8, 921), (x+12, 922), (x+12.4, 928), (x+15, 931), (x+15, 936.4)]).buffer(.8); bk(h, K, 1.6, -1.6, HOUT, [Point(x, 929).buffer(5, 8).intersection(box(0, 0, 999, 930.6)), Point(x-9, 929).buffer(1.6, 5), Point(x+9, 929).buffer(1.6, 5)])
        for s in (1, -1): P = box(x-w/2+4, 941, x+w/2-4, 963); bk(h, P.buffer(2.2, join_style=2), *((3, 1.5) if s > 0 else (-1.5, -3)), HOUT, [P]); bk(h, P.buffer(-4, join_style=2), *((2.8, 1.5) if s > 0 else (-1.5, -2.8)))
    for s in (1, -1):
        lig(h, a, e, s*35, s*1.7, 968, 971.6); lig(h, a, e, s*34, s*31.6, 971.6, 976); lig(h, a+2, e-2, s*30, s*28.4, 976, 998); lig(h, a, e, s*4, s*1.7, 936.4, 940)
        for x in (a+1.4, a+w, a+2*w, a+3*w, e-1.4): dwars_h(h, x, lambda q: bk(q, pad(f'{s*1.7},971.6 {s*31},971.6 {s*31},976 B{s*24},980,{s*27},992,{s*31},1000 {s*1.7},1000'), 1.4, -1.4))
        for x in (a+1.4, e-1.4): dwars_h(h, x, lambda q: bk(q, pad(f'{s*1.7},942 B{s*12},944,{s*14},953,{s*28},952 {s*34},952 {s*34},956 {s*31},956.4 {s*31},968 {s*27.6},968 {s*27.6},956.6 B{s*14},958,{s*12},949,{s*1.7},947'), 1.6, -1.6))


def hal_e(h, voor=True, snede=False):
    """De helft van de hal met haar terras: vloer, borstwering, stijlen, dak, hokje en bank. Zonder `voor` is het deel voor de voorste stijlen weggesneden."""
    U = Polygon(UIT_4); U = U if voor else U.intersection(box(-9, -999, 999, 43)); vlak_ = lambda v, y0, y1, mat: [h.zet(mat, 2, round(h.H-y1, 2), round(h.H-y0, 2), [round(w, 2) for x, u in list(orient(d, 1).exterior.coords)[:-1] for w in (x, -u)]) for d in delen(v)]
    vlak_(U, 1000, 1008, N); [vlak_(Polygon(P).intersection(U.buffer(-.4)), 999.2, 1000.4, BAK) for P in ([(109, -90), (234, -90), (234, -47), (109, -47)], [(109, 52), (234, 52), (234, 94), (109, 94)], [(0, -134), (42, -134), (80, -96), (80, -47), (0, -47)], [(0, 52), (80, 52), (80, 92), (62, 92), (38, 120), (0, 120)], [(47, -24), (78, -24), (78, 28), (47, 28)])]
    G = box(0, -176, 296, 291) if voor else box(0, -176, 296, 40); vlak_(G, 1009, 1066, GROND); vlak_(U.buffer(3).intersection(box(0, -999, 999, 999 if voor else 43)), 1008, 1009, N)
    for x in (33, 96, 248):                                              # de poeren onder de stijlen, zichtbaar in de doorsneden
        for u in (37, -37): lig(h, 0 if x == 33 else x-19, x+19, (40.6 if not voor and u > 0 else u+18), u-18, 1020, 1057, BETON); lig(h, x-6, x+6, 41 if not voor and u > 0 else u+6, u-6, 1000.4, 1020, N)
    if snede: [lig(h, -.5, 1, u+18, u-18, 1020, 1057, BETON) for u in (37, -37)]
    P = [(252-4, -104), (96, -104), (48, -150)]; hek(h, P[0], P[1]); hek(h, P[1], P[2], stijlen=(0, 1))
    if voor: hek(h, (44, 136), (70, 108)); hek(h, (70, 108), (248, 108), stijlen=(0, 1)); hek(h, (248, 108), (248, -104), stijlen=(0, 0))
    else: hek(h, (248, 37), (248, -104), stijlen=(0, 0))
    jukken_e(h, voor); dak_e(h, voor); kiosk_e(h); bank_e(h)


def steiger_e(h):
    """De helft van de loopbrug die naar het water afdaalt, en van de lage steiger met zijn borstwering."""
    k = 19/148; i = len(h.b.d); hek(h, (44, 284), (44, 136), stijlen=(0, 0)); L = h.b.d[i:]; h.b.d[i:] = [{'g': L, 'm': [1, 0, 0, 0, 0, 1, 0, 0, 0, round(k, 5), 1, round(k*136, 3)]}]
    def brug(q):                                                         # q.x is de afstand voor de nok
        y = lambda x: 1000+(x-136)*k
        for j in range(14): a, e = 136+j*148/14+.2, 136+(j+1)*148/14-.2; bk(q, [(a, y(a)), (e, y(e)), (e, y(e)+3), (a, y(a)+3)], -.1, -47)
        for x in (43, 16): bk(q, [(136, 1003.2), (284, y(284)+3.2), (284, y(284)+12), (136, 1012)], 3-x, -3-x)
    dwars_h(h, 0, brug)
    n = 12; [lig(h, 0, 224, 284+(j+1)*148/n-.3, 284+j*148/n+.3, 1019, 1022) for j in range(n)]
    for u in (431, 288, 336, 384): lig(h, 0, 222, u+(1 if u == 431 else 3), u-4, 1022.1, 1032)
    lig(h, 217, 222.4, 427, 291, 1022.1, 1032); [lig(h, x-4, x+4, 436.4, 428, 1010 if x > 200 else 1024, 1054) for x in (218, 131, 44)]; [lig(h, x-4, x+4, 296, 288.4, 1032.1, 1054) for x in (218, 131, 44)]
    hek(h, (218, 430), (218, 288), 19, stijlen=(0, 0)); hek(h, (218, 288), (44, 288), 19, stijlen=(1, 1)); stijl_e(h, 218, 430, 936, 1022); hals(h, 218, 430, [(5, 936), (5, 933.4), (2.6, 931), (2.6, 923), (4.4, 919), (5, 913), (3, 908), (1, 905.6), (.2, 901)], HOUT)
    lig(h, 0, 296, 452, 291.4, 1037, 1066, GLAS)


# ---- Fig. 4: de plattegrond van de embarcadère, als lage muren in het vlak van de plaat ----
def fig_4(g):
    cx, cy = 242., 816.; q = lambda P: [(cx+x/2, cy+u/2) for x, u in P]; R = lambda x0, u0, x1, u1: (cx+x0/2, cy+u0/2, cx+x1/2, cy+u1/2); S2 = lambda P: P+[(-x, u) for x, u in P[::-1]]
    bk(g, q(S2(UIT_4[1:-1])), 3, 0, N); bk(g, R(-44, 136.4, 44, 283.6), 2, 0, HOUT); bk(g, R(-222, 284, 222, 432), 1, 0, HOUT); [bk(g, R(-44, 136.8+j*148/14, 44, 136+(j+1)*148/14), 2.8, 1.9, HOUT) for j in range(14)]; [bk(g, R(-221, 284.4+j*24.6, 221, 284+(j+1)*24.6-.4), 1.8, .9, HOUT) for j in range(6)]
    for s in (-1, 1):
        for P in ([(109, -90), (234, -90), (234, -47), (109, -47)], [(109, 52), (234, 52), (234, 94), (109, 94)], [(47, -24), (78, -24), (78, 28), (47, 28)]): bk(g, q([(s*x, u) for x, u in P]), 3.6, 2.9, BAK)
        W = [((48, -150), (96, -104)), ((96, -104), (248, -104)), ((248, -104), (248, 108)), ((248, 108), (70, 108)), ((70, 108), (44, 136)), ((44, 136), (44, 284))]
        for a, e in W: bk(g, LineString(q([(s*a[0], a[1]), (s*e[0], e[1])])).buffer(1.2, cap_style=2, join_style=2), 11, 1, HOUT)
        for a, e in (((44, 284), (218, 284)), ((218, 284), (218, 430))): bk(g, LineString(q([(s*a[0], a[1]), (s*e[0], e[1])])).buffer(1.2, cap_style=2), 10, .9, HOUT)
        for x, u in ((48, -150), (96, -104), (248, -104), (248, 108), (70, 108), (44, 136), (44, 284), (218, 284), (218, 430)): bk(g, Point(cx+s*x/2, cy+u/2).buffer(3, cap_style=3), 13, .8, NOTEN)
        for x, u in ((33, -34), (33, 38), (96, -34), (96, 38), (248, -34), (248, 38)): bk(g, Point(cx+s*x/2, cy+u/2).buffer(3.2, cap_style=3), 18, 2.8, NOTEN)
        a, e = sorted((cx+s*51, cx+s*121)); bk(g, (a, 817, e, 819), 13, 2.9, HOUT); [bk(g, v, 7, 5, HOUT) for v in ((a, 802, e, 816.8), (a, 819.2, e, 834))]; [bk(g, (x-.8, 803, x+.8, 833), 5.2, 2.9, HOUT) for x in (a+2, (a+e)/2, e-2)]
        bk(g, (min(cx+s*15.4, cx+s*17.6), 802, max(cx+s*15.4, cx+s*17.6), 832), 14, 2.9, HOUT)
    for y in (799, 835): bk(g, (cx-14, y-1.1, cx+14, y+1.1), 14, 2.9, HOUT)
    bk(g, (cx-15.2, 800.2, cx+15.2, 833.8), 3.8, 2.9, HOUT)
    for P in ([(0, -134), (42, -134), (80, -96), (80, -47)], [(80, 52), (80, 92), (62, 92), (38, 120)]): V = [p for p in P if p[0] > 0]; bk(g, q(S2(V)), 3.6, 2.9, BAK)


def fig_5(g): zet_(g, 90, (577, -.5), 0, lambda h: (hal_e(h, True, True), steiger_e(h)))


def fig_6(g): zet_(g, 0, (555, -284), 420, lambda h: (hal_e(h), steiger_e(h)), spiegel=True)


def fig_7(g): zet_(g, 0, (555.4, -284), 420, lambda h: hal_e(h, False))


@blad(B_205, 'Exedre en embarcadère', (-24, 15), 1630)
def _(b, H):
    g = Gevel(b, H, B_205)
    for f in (fig_1, fig_2, fig_3, fig_4, fig_5, fig_6, fig_7): f(g)
