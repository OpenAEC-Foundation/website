"""Deel I, plaat 49: poorten en poortdeuren uit de Franse, Italiaanse en Duitse renaissance."""
from i_19_moderne_deuren import *


# ---- Hulpen ----
def halftop(g, x0, y, x1, y1, banden, sima, uit, veld=None, zak=2, mat=N):
    """Een helft van een gebroken fronton. De lijn (x0, y)-(x1, y1) ligt onder de sima; `banden` = [(leden, x van het einde), ...] van onder naar boven.
    Onderaan lopen de leden dood op de kroonlijst, bovenaan is elke band op zijn eigen plaats te lood gesneden."""
    k = lambda x: y+(y1-y)*(x-x0)/(x1-x0); w = u0 = 0; q = []
    for tekst, x in banden: l = leden(tekst, w); q.append(([(u0+u, v) for u, v in l], x)); u0 += l[-1][0]; w = l[-1][1]
    pad_l = lambda a, e: [(a, k(a)), (e, k(e))] if a < e else [(e, k(e)), (a, k(a))]; links = x1 > x0
    for l, x in q: g.lijst(pad_l(x0, x), [(u-u0, v) for u, v in l], uit, 4 if links else 5, mat, zak)
    g.lijst(pad_l(x0, sima[1]), leden(sima[0], w), uit, 7 if links else 6, mat, zak)
    if veld:
        d, r = u0/math.cos(math.atan2(abs(y1-y), abs(x1-x0))), -90 if links else 90; g.vlak(Polygon([(x0+r, y+.4), (veld[1], y+.4), (veld[1], k(veld[1])+d-1), (x0+r, k(x0+r)+d-1)]).buffer(0).intersection(box(0, 0, 3e3, y+.4)), veld[0], veld[2], mat)


def stukband(g, x0, y, x1, y1, xa, banden, sima, uit, zak, mat=N):
    """Het uitspringende deel van zo'n schuine lijst boven een zuil: te lood begonnen op xa, bovenaan per band op zijn eigen plaats gesneden."""
    k = lambda x: y+(y1-y)*(x-x0)/(x1-x0); w = u0 = 0; q = []
    for tekst, x in [*banden, sima]: l = leden(tekst, w); q.append(([(u0+u, v) for u, v in l], x)); u0 += l[-1][0]; w = l[-1][1]
    L = sum(leden(t)[-1][0] for t, _ in banden)
    for l, x in q: g.lijst(sorted([(xa, k(xa)), (x, k(x))]), [(u-L, v) for u, v in l], uit, 2, mat, zak)


def zijlijst(g, x, x1, onder, leden_, uit, diep=4, mat=N):
    """Een lijst van opzij: het profiel springt naar links uit vanaf x, het stuk loopt door tot x1."""
    q = leden(leden_); g.vlak(Polygon([(x1, onder), *[(x-v, onder-u) for u, v in q], (x1, onder-q[-1][0])]).buffer(0), uit, diep, mat)


def beeld_(g, x, top, voet, uit, kant=1, haar='krul', arm=None, been=0, doek=1, vrouw=0, mat=N):
    """Een staand beeld van voren. `arm` = twee paden (elleboog en hand) in delen van de hoogte; `doek` = de kant waar de mantel hangt (0 = geen)."""
    h = voet-top; X = lambda u, v: (x+u*h, top+v*h); B = lambda u, v, w, op, neer=None, a=0, hoog=.09, d=0: bol(g, *X(u, v), w*h, op*h, None if neer is None else neer*h, a, hoog*h, uit+d*h, 0, mat)
    S = lambda p, r0, r1, d=0, k=1.15: steel(g, vloei([X(*q) for q in p], 4) if len(p) > 2 else [X(*q) for q in p], r0*h, r1*h, uit+d*h, k, mat)
    arm = arm or (((-.165, .36), (-.12, .47)), ((.17, .36), (.13, .48)))
    def maak():
        if doek:
            for i in range(4): u = doek*(.1+.04*i); S([(doek*.12, .19), (u+doek*.03, .4), (u, .62), (u-doek*.02, .84), (u+doek*.01, .985)], .034, .03, -.02+.005*i, 1.1)
            S([(-doek*.13, .2), (0, .245), (doek*.13, .21)], .026, .026, .07)
        kop(g, *X(0, .085), h*.148, uit+h*.07, haar, mat, 0, vrouw); B(0, .175, .042, .05, hoog=.08, d=.02); B(0, .235, .13, .05, .07, hoog=.1); B(0, .29, .112, .08, .2, hoog=.12); B(0, .42, .09, .16, .12, hoog=.112); B(0, .5, .105, .09, .06, hoog=.115)
        [B(s*.05, .275, .05, .036, .04, hoog=.045, d=.09 if vrouw else .078) for s in (-1, 1)]
        for s in (-1, 1): b = been if s == kant else 0; S([(s*.055, .5), (s*(.075+b*.5), .72), (s*(.06+b), .95)], .056, .03, .01+.02*(s == kant), 1.2); B(s*(.075+b*.5), .72, .04, .035, hoog=.07, d=.03); B(s*(.066+b), .975, .036, .025, hoog=.07, d=.02)
        for s, a in zip((-1, 1), arm): S([(s*.13, .225), a[0], a[1]], .04, .026, .03, 1.2); B(*a[1], .028, .03, hoog=.06, d=.04)
    g.samen(maak)


def om_zuil(x, uit, r, n, doe, spreid=72):
    """Voer `doe(x, uit, hoek)` uit op n plaatsen rond de voorkant van een zuil."""
    for i in range(n): a = -spreid+2*spreid*i/(n-1) if n > 1 else 0; t = math.radians(a); doe(x+r*math.sin(t), uit+r*math.cos(t)-.7, a)


def nisvak(g, c, r, onder, geb, mat=N):
    """Een halfronde nis achter het muurvlak: een halve cilinder met een kwartbol als kap."""
    def ring_(ri): n = 24; return [round(v, 1) for p in [(c-r-2, 0), (c-ri, 0), *[(c-ri*math.cos(math.pi*i/n), ri*math.sin(math.pi*i/n)) for i in range(1, n)], (c+ri, 0), (c+r+2, 0), (c+r+2, r+4), (c-r-2, r+4)] for v in p]
    g.zet(mat, 2, round(g.H-onder, 1), round(g.H-geb, 1), ring_(r)); m = 9
    for i in range(m): a, e = math.sin(math.pi/2*i/m), math.sin(math.pi/2*(i+1)/m); g.zet(mat, 2, round(g.H-geb+r*a, 1), round(g.H-geb+r*e, 1), ring_(max(.6, r*math.sqrt(1-((a+e)/2)**2))))
    g.zet(mat, 2, round(g.H-geb+r, 1), round(g.H-geb+r+2, 1), [round(v, 1) for v in (c-r-2, 0, c+r+2, 0, c+r+2, r+4, c-r-2, r+4)])


def hoop(g, p, n, r, uit, seed=1, mat=N):
    """Een hoop vruchten en bladen die een vorm vult."""
    x0, y0, x1, y1 = p.bounds; R = lambda i, k: (math.sin(i*12.9898+k*78.233+seed)*43758.5453) % 1
    def maak():
        i = t = 0
        while t < n and i < n*9:
            i += 1; x, y = x0+(x1-x0)*R(i, 1), y0+(y1-y0)*R(i, 2)
            if not p.contains(Point(x, y)): continue
            t += 1; s = r*(.7+.6*R(i, 3))
            if t % 5 == 0: bol(g, x, y, s*.95, s*.95, hoog=s*1.5, uit=uit, mat=mat)
            elif t % 5 == 1: [bol(g, x+s*.55*math.cos(a), y+s*.5*math.sin(a), s*.42, s*.42, hoog=s*1.1, uit=uit+.6, mat=mat) for a in (0, 1.05, 2.1, 3.15, 4.2, 5.25)]
            else: bloemblad(g, x, y, s*2.5, s*1.05, 360*R(i, 4), s*.9, uit+.4*(t % 3), .7, mat)
    g.vlak(p.buffer(-3).buffer(1.4), uit, 2, mat); g.samen(maak)


# ---- 1 en 5: portaal met een gebroken fronton, en de deur daarin ----
A1 = 'r5+1.4 z3.6+2 r5.4+.6 k3+2 r1+.6 h3.4+2.6 r3.2+.6'; K1 = 'r1.6+1.2 h3.6+4 r1+.8 k3.8+4 r.4+13.6 r9 r1+.6 z6.6+5 r2.6+.6'
T1 = [('r1+2 h2.4+2 r5.2+.6', 169), ('r1+17 r8.8', 177), ('r1+1 z3+2.4 r.8+.6', 180)]; S1 = ('r.8+7 r11 r1+.6 h3+2.2 r2.6+.6', 186)


def zuil_1(g, x, uit, zij=0):
    """Zuil met kapiteel, gebeeldhouwde trommel en voetstuk; in de doorsnede (zij=1) loopt het voetstuk rechts in de muur."""
    e = lambda w: (x-w, min(x+w, 466) if zij else x+w); k = dict(links=2, rechts=0 if zij else 2); d = 4 if not zij else 6; g.kapiteel('korinthisch', x, 290.6, 264, 11.4, uit); g.draai(x, 293.6, 11.4, 't2+1.4 r1+.4', uit); g.schacht(x, 393, 293.4, 12.4, 11.4, uit)
    g.draai(x, 410, 16.6, 'r2+.8 r2.6-.8 r3 r1.4+1 r2+-.2 t5+1.6 r1-3.4'.replace('+-', '-'), uit); g.draai(x, 448, 16, 'r39', uit); g.draai(x, 463, 17, 'r1+3 h3-2.4 r1+.8 t4.4+1.4 r1-.8 r2.6 r1+.4 t2.6+.8', uit)
    kop(g, x, 427, 17, uit+14, 'golf'); [bol(g, x+s*4.6, 441, 4, 2.6, 3, s*16, 5, uit+12) for s in (1, -1)]
    for s in (1, -1):
        steel(g, vloei([(x, 415), (x+s*7, 419), (x+s*13, 413.4), (x+s*17, 412)], 3), 1.6, 1.1, uit+9, 1.4); steel(g, vloei([(x+s*2, 443), (x+s*8, 445), (x+s*13, 440), (x+s*17, 441.4)], 3), 1.7, 1.1, uit+9, 1.4); steel(g, [(x+s*15, 414), (x+s*15.6, 441)], 1.3, 1.3, uit+4, 1.4); bol(g, x+s*14, 428, 1.7, 2.4, hoog=4, uit=uit+8); bloemblad(g, x+s*9, 440, 14, 5, s*16, 3, uit+10, .6)
        krul(g, x+s*12.6, 421, 3, s, 270, 1.2, .34, None, uit+8)
    a, b = e(22.4); g.vlak((a, 467.6, b, 474), uit+22.4, d); kap_(g, *e(20), 468, 'r1+1.6 z4.4-1.6', uit+20, d, **k); a, b = e(21); P = box(x-13.6, 497.4, x+13.6, 542.6); g.vlak((a, 480, b, 560), uit+21, d, N, [P]); inzet(g, P, uit+21, 'r1+1.2 h3-2.6 r1-.6', uit+19, N, 2); diamantblok_(g, x-8.6, x+8.6, 502.6, 537.4, uit+19, 3)
    rand_(g, (x-17.6, 493.4, x+17.6, 546.6), 'r1+.8 r1-.6', uit+21, 1); kap_(g, *e(21), 490.4, 'r1.6+1.2 h5+3.6 r1+.6 r4.8+2.6 r1+.4 r3.4+.6', uit+21, d, **k); kap_(g, *e(21), 564, 'r1.6+7.8 r5.4 r1-1 z6-6 r1-.8', uit+21, d, **k); a, b = e(28.6); g.vlak((a, 563, b, 599), uit+28.6, d)


def diamantblok_(g, x0, x1, y0, y1, uit, hoog):
    """Een staande diamantkop met de nok van boven naar onder."""
    c = (x0+x1)/2; w = (x1-x0)/2; nokkop(g, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], (c, y0+w), (c, y1-w), uit, hoog)


def fig_1(g):
    c = 224; O = poort(c-72.5, c+72.5, 600, 352); Z = [box(142, 267.6, c, 352).difference(Point(c, 352).buffer(95.4, quad_segs=40)).buffer(-.3).buffer(.3)]; Z.append(spieg(Z[0], c)); g.vlak((94, 219, 354, 599), 0, 36, N, [O, *Z])
    for q in Z: g.vlak(q, -2.4, 14); treden_(g, q, [(1.2, 1), (3, -1)], onder=-2.6)
    g.lijst([(c-72.5, 354), *cirkelboog(c, 352, 72.5, 180, 0, stap=4), (c+72.5, 354)], 'r3.4+2 r.8+1 r6.2 h3+2.4 r2.4+1', 0, 0)
    for a, b in ((94, 151.5), (296.5, 354)): kap_(g, a, b, 379, 'r1+.8 t2.6+.8 r1-.8 r7 r1+1 k2.6+1.8 r1+.6 h3+2.4 r.8+.6 r4.4+1 r1.2+.6', 0, 36)
    # hoofdgestel, uitspringend boven de zuilen
    H_ = ((94, 354, 0, 30), (112, 136, 32, 4), (312, 336, 32, 4))
    for a, b, u, d in H_: g.vlak((a, 188, b, 262.8), u, d); kap_(g, a, b, 263, A1, u, d); kap_(g, a, b, 217.6, K1, u, d)
    for x in (103.6, 344.4): rand_(g, (x-5.6, 219.6, x+5.6, 236), 'r1.4+1 r1-.6', 0, 1)
    for x in (124, 324):                                                                                                    # borstbeelden in de fries
        kop(g, x, 226, 9.4, 33, 'krul'); bol(g, x, 235, 6.6, 3, 2, 0, 5, 32); [krul(g, x+s*8, 224, 2.6, s, 180 if s > 0 else 0, 1.2, .36, [(x+s*8, 236), (x+s*5.4, 230)], 32) for s in (1, -1)]
    def fries(s):                                                                                                           # liggende figuur met bladstaart naast een tablet
        X = lambda d: c+s*d; steel(g, vloei([(X(78), 234), (X(66), 230), (X(54), 232.6), (X(42), 228), (X(31), 223)], 4), 1.6, 3.6, 0, 1.4); bol(g, X(35), 225, 5.6, 3.8, hoog=5, draai=-s*32, uit=1); bol(g, X(50), 231, 5.6, 3.6, hoog=5, draai=s*20, uit=.6); bol(g, X(27.4), 221.6, 3, 3.4, hoog=4.6, uit=1.6); steel(g, [(X(32), 224), (X(29), 230), (X(23), 232)], 1.4, 1, 1.6, 1.4); steel(g, [(X(33), 226), (X(40), 221), (X(47), 220.6)], 1.3, .8, 2, 1.4); krul(g, X(76), 226, 4.4, -s, 270, 1.4, .34, None, 0)
        [bloemblad(g, X(44+7*i), 229+i*.6, 12, 4.6, s*(28+9*i), 2.4, 1, .7) for i in range(5)]; [bloemblad(g, X(50+9*i), 231, 9, 4, s*(118+6*i), 2, .6, .7) for i in range(3)]
        g.vlak((X(11), 226, X(18), 236), 1.6, 1); steel(g, vloei([(X(19), 236), (X(17), 228), (X(12), 222), (X(3), 224)], 4), 1.2, .9, 1.6, 1.4)
    fries(1); fries(-1); g.vlak((c-11.4, 226.4, c+11.4, 235.6), 2.4, 1); rand_(g, (c-11.4, 226.4, c+11.4, 235.6), 'r1+.8 r.8-.6', 2.4); palmet(g, c, 226, 12, 7, 5, 1.4, N, 0)
    # het gebroken fronton: tegen de muur en, uitspringend, boven de zuilen
    m = 223; M = lambda x: 2*m-x
    halftop(g, 64, 188.4, 186, 140, T1, S1, 1, (1, 168, 20)); halftop(g, M(64), 188.4, M(186), 140, [(t, M(x)) for t, x in T1], (S1[0], M(186)), 1, (1, M(168), 20))
    stukband(g, 64, 188.4, 186, 140, 87, T1, S1, 32, 36); stukband(g, M(64), 188.4, M(186), 140, M(87), [(t, M(x)) for t, x in T1], (S1[0], M(186)), 32, 36)
    for x in (124, M(124)): q = lambda t: 188.4-48.4*(min(t, M(t))-64)/122; g.vlak([(x-13, 189), (x+13, 189), (x+13, q(x+13)+18), (x-13, q(x-13)+18)], 33, 3)
    # het beeld tussen twee voluten
    g.vlak((206, 183.4, 241, 188.4), 26, 4)
    def slang(s):
        X = lambda x: m+s*x; g.vlak(Polygon(vloei([(X(17), 188), (X(17), 166), (X(30), 164.6), (X(37), 167), (X(39.4), 176), (X(44), 184), (X(47), 188)], 3)), 10, 6); g.vlak(Point(X(50), 181.4).buffer(7), 10, 6)
        krul(g, X(24.4), 180.2, 7.4, -s, 90, 1.7, .22, [(X(17.6), 172)], 10); krul(g, X(50), 181.4, 6.6, s, 180 if s > 0 else 0, 1.6, .24, None, 10); steel(g, vloei([(X(18), 165), (X(29), 165.4), (X(36.6), 168), (X(38), 176), (X(43), 187)], 4), 1.3, 1.3, 10, 1.3)
    slang(1); slang(-1); beeld_(g, 222, 106.4, 183.6, 14, 1, 'golf', (((-.19, .33), (-.24, .42)), ((.21, .37), (.1, .5))), .04, 0); g.vlak((213, 160, 232, 183.6), 13, 0)
    steel(g, [(199.4, 97), (207.4, 149)], 3.2, 2.6, 22, 1); [bol(g, x, y, 4.2, 2.2, 2.2, -9, 5, 21) for x, y in ((199, 97), (201.4, 111.4), (204, 127))]; steel(g, vloei([(236, 152), (240, 160), (238, 170), (239, 183)], 4), 3, 3.4, 13, 1.2); steel(g, vloei([(210, 150), (207.6, 162), (209, 172), (208, 183)], 4), 2.6, 3, 13, 1.2)
    zuil_1(g, 125, 20); zuil_1(g, 325, 20); g.vlak((80, 599, 371, 602), 56, 30)
    fig_5(g)


def fig_5(g):
    # 5: de deur in de boog: jambes in kussenblokken, een getrapte strek met een masker, een attiek en een rond fronton.
    c = 226.4; w = -32; u = -26; O = box(c-36.9, 443.4, c+36.9, 571.4); g.vlak((150, 278, 298, 600), w, 38, N, [O]); g.vlak((151.5, 578.6, 296.5, 599), -10, 34); kap_(g, 151.5, 296.5, 579, 'r5+2 r1-.6 r2-.6', -10, 34, links=0, rechts=0)
    for s in (1, -1):
        X = lambda a, b: sorted((c+s*a, c+s*b)); a, b = X(36.9, 48.6); g.vlak((a, 443, b, 571.4), u, 34); [kap_(g, a, b, y+.4, 'r.4+1 t10.2+2.4 r.4-.4', u, 34) for y in [461+11.15*i for i in range(9)]]; kap_(g, a, b, 571.4, 'r8+1.4 r8 r1-.6 r3-.4', u, 34)
        a, b = X(48.6, 57.4); g.vlak((a, 434, b, 571.4), u-3, 34); kap_(g, a, b, 450.4, 'r1+.8 t2+.8 r1-.8 r3 r1+1 k3+2 r1+.6 r2.4+.4', u-3, 34); kap_(g, a, b, 571.4, 'r10.4+1.6 r1-.4 t4+1.4 r1-.4 z3-.8 r1-.4', u-3, 34)
        a, b = X(33, 47); g.vlak((a, 415, b, 436), u+2, 34); kap_(g, a, b, 435, 'r1+.8 k2.4+2 r.6+.8 r2.4 r1+1', u+2, 34); g.pijpen((a+1, 416.6, b-1, 427.4), 4, u+3.6, 2, .16)
        a, b = X(24, 48); g.vlak((a, 434, b, 443.4), u+1, 34); q = lambda *p: Polygon([(c+s*x, y) for x, y in p]).buffer(-.45, join_style=2)
        g.vlak(q((7.4, 420.4), (18.6, 420.4), (14, 443.4), (5.4, 443.4)), u+3, 34); g.vlak(q((18.6, 424.6), (32.6, 424.6), (24, 443.4), (14, 443.4)), u+2.4, 34)
    wigsteen(g, (c-7.2, c+7.2), (c-5.2, c+5.2), [(u+8, 414.6), (u+6, 443.4)], 30); kop(g, c, 429.6, 13, u+7, 'krul', baard=.3, vrouw=0)
    g.vlak((c-56, 391, c+56, 416.6), u-1, 34); kap_(g, c-56, c+56, 416.4, 'r2+1.2 k5+5.6 r1+.8 r4.6+6 r.8+.8 z2.6+2.6 r1+.6', u-1, 34); kap_(g, c-49.6, c+49.6, 399.6, 'r3+6 r1-1 z3.4-3 r1-1', u, 34)
    g.vlak((c-49.6, 370, c+49.6, 399), u-2, 34); [g.vlak((c+s*33, 372, c+s*49.6, 399), u, 34) for s in (1, -1)]; rand_(g, (c-31, 382.4, c+31, 390.4), 'r1+.8 r.8-.6', u-2, 1)
    kap_(g, c-49.6, c+49.6, 381, 'r1.2+1 h3+2.6 r1+.6 r3.4+4 r.6+.6', u, 34); rondkap(g, c-56.6, c+56.6, 371.8, 351.6, 'r1+1 h1.8+1.6 r.8+.6 r2.6+4.4', 'r.8+.6 h2+1.6 r.8+.4', u, u-1, diep=30)
    # de doorsnede over de as: gesneden metselwerk, met de zuil en het voetstuk erachter
    e = lambda y0, y1: (466, y0, 497, y1); g.vlak([(471, 97), (512, 97), (512, 269), (493, 269), (493, 280), (466, 280), (466, 215.4), (456, 208), (443, 197.6), (471, 189)], 15, 6); g.vlak((466, 279, 497, 599), 2, 6); g.vlak((497, 268, 512, 599), 1, 5); kap_(g, 466, 497, 379, 'r1+.8 t2.6+.8 r1-.8 r7 r1+1 k2.6+1.8 r1+.6 h3+2.4 r.8+.6 r4.4+1 r1.2+.6', 2, 5, rechts=0)
    k = dict(links=2, rechts=0); g.vlak((435, 188.6, 466.4, 262.8), 14, 6); kap_(g, 435, 466.4, 263, A1, 14, 6, **k); kap_(g, 435, 456, 217.6, K1, 14, 6, **k); rand_(g, (440, 219.6, 460, 235.4), 'r1.2+.8 r.8-.6', 14); kop(g, 431.6, 226, 8, 8, 'krul'); bol(g, 433, 235, 3.4, 3.4, hoog=4, uit=9)
    [g.vlak((x_, y0_, 471.4, y1_), u_, 6) for x_, y0_, y1_, u_ in ((400.6, 122, 181, -1), (410, 143, 189, 0), (430, 160, 189, 1.4), (412, 143, 159.6, 3), (411, 131, 143.4, 5), (406, 127, 131.4, 6), (400.6, 122, 127.4, 7), (414, 142.6, 145.4, 4.4), (434, 159, 161.6, 2.6), (434, 170, 189, 2.4), (436, 176, 189, 3.4))]; zuil_1(g, 446.4, 2, 1); g.vlak((400, 599, 512, 602), 30, 6)


# ---- 2: portaal in bergsteen met een nis boven de deur ----
def zijde_2(g, c, s):
    """Pilaster op een voetstuk met een console in de fries en een half gebroken fronton."""
    x = c+s*(-89.4); X = lambda a: x-s*a; V = lambda a, b: sorted((X(a), X(b))); d = 14                                             # a loopt van de as van de pilaster naar buiten
    a, b = V(24.6, 14); g.vlak((a, 299, b, 484), 3, d); a, b = V(-16, 16); g.vlak((a, 296, b, 484), 8, d); [voeglijn(g, (a, y), (b, y), 8, .8) for y in (345, 381.6, 406, 430, 454, 477.8)]
    a, b = V(-16, 16); kap_(g, a, b, 300.4, 't3.4+1.4 r1-1.4 r7 r1+1 k4+4 r1+.8 r2 h2.6+2.4 r2.8+.6', 8, d); a, b = V(-17, 24); g.vlak((a, 228, b, 276.4), 8, d); voeglijn(g, (a, 268.4), (b, 268.4), 8, .8); a, b = V(-16.6, 23.4); kap_(g, a, b, 262.6, 'r3.4+2', 8, d)
    q = X(3.4); g.vlak((q-10, 230, q+10, 259.4), 10, d); g.pijpen((q-9.6, 231, q+9.6, 258.6), 3, 13, 3, .2); g.vlak([(q-10, 262.4), (q+10, 262.4), (q+8, 265.4), (q-8, 265.4)], 11, d)
    a, b = V(-17, 24); K = 'r1.6+1 h3+3 r1+.6 r2.6 k3+4 r.6+11 r3.8 r1+.6 z3+4 r1+.6'; kap_(g, a, b, 230.2, K, 8, d); o = X(24+22.4); e = X(-45.6); y1 = 209.6-.602*abs(e-o)
    halftop(g, o, 209.6, e, y1, [('r1+1 h2+1.4 r5.4+.8', X(-18)), ('r.8+8 r4.6 r1+.6 z2+2', X(-24)), ('r.8+6 r3.4', X(-36))], ('r1+.8 h2.4+2.4 r3+.8', X(-45)), 8, (8.6, X(-17), d), 18); kap_(g, min(o, X(58)), max(o, X(58)), 209.6, 'r2.6+0 z3.4+2 r2+.6', 27, 0, links=0, rechts=0)
    a, b = V(-16, 16); kap_(g, a, b, 500.6, 'r1+9 t7+2 r1-1 z5.4-4.6 r1-.8 r2.6-.6', 8, d); a, b = V(-24.6, 24.6); g.vlak((a, 500, b, 598.4), 17, d); kap_(g, a, b, 514.8, 'r1+1.6 h4.6+3.4 r1+.6 r6.4+1.4 r1.2-.6', 17, d); [voeglijn(g, (a, y), (b, y), 17, .8) for y in (521.6, 547.4, 567.4, 588.4)]


def fig_2(g):
    c = 693; J = (139, 153.6, 181.6, 208.6, 240.6, 274.6, 303, 345, 381.6, 406, 430, 454, 477.8, 500, 521.6, 547.4, 567.4, 588.4, 598.4); O = Polygon([(c-59, 547.4), (c-59, 380), *cirkelboog(c, 380, 59, 180, 0, stap=4)[1:-1], (c+59, 380), (c+59, 547.4)]); R = unary_union([Point(c, 380).buffer(73.6, quad_segs=24).intersection(box(0, 0, 2e3, 394)), box(c-73.6, 380, c+73.6, 404.6), O])
    vk = (533, 139, 853, 598.4); W = {1: (71,), 2: (116,), 3: (152,), 4: (144,), 5: (121, 51), 6: (129, 62), 7: (148, 89), 8: (122,), 9: (147, 100), 10: (121, 74), 11: (147, 100), 12: (121, 74), 13: (147, 100), 14: (121,), 15: (147, 100), 16: (121, 60), 17: (147, 100, 78), 18: (130,)}; W[0] = ()
    lijn = [(533, y, 853, y) for y in J[1:5]]+[(533, 274.6, 853, 274.6)]; f = lambda s, *p: [(c+s*x, y) for x, y in p]
    for s in (1, -1):
        lijn += [f(s, (170, 303), (58, 303), (42, 321)), f(s, (170, 345), (73, 345), (54, 355))]+[f(s, (170, y), (40, y)) for y in J[8:-1]]
        for i, y0 in enumerate(J[:-1]): lijn += [f(s, (x, y0), (x, J[i+1])) for x in W[i]]
    voegwerk(g, vk, lijn, unary_union([R, box(c-42, 130, c+42, 279), box(c-14, 270, c+14, 324)]), 0, 2.4, 30, 2.6, .7); g.vlak(R.difference(O).union(box(c-14, 270, c+14, 324)), -.4, 30, N, [O])
    # de deurboog op imposten
    w = [(c-59, 394.6), (c-59, 380), *cirkelboog(c, 380, 59, 180, 0, stap=4)[1:-1], (c+59, 380), (c+59, 394.6)]; g.lijst(w, 'r4+2 r.8+1.4 r4.4 k1.6+1.4 r1+.6 r2.8+.4', 0, 0)
    for s in (1, -1): a, b = sorted((c+s*73.4, c+s*59)); kap_(g, a, b, 404.4, 'r1+1.4 h3+2.4 r1+.6 r2 r1+.8 r2+.6', 0, 30, links=0 if s < 0 else 2, rechts=0 if s > 0 else 2)
    # het nisvenster boven de deur
    N0 = poort(c-24.4, c+24.4, 241.4, 178); g.vlak((c-42, 126, c+42, 279), 5, 30, N, [N0]); nisvak(g, c, 24.4, 241.4, 178); g.lijst([(c-24.4, 179), *cirkelboog(c, 178, 24.4, 180, 0, stap=6), (c+24.4, 179)], 'r3.6+1.4 r.8+1 r4 k1.4+1.2 r1+.6 r.8', 5, 0)
    for s in (1, -1):
        X = lambda a, b: sorted((c+s*a, c+s*b)); a, b = X(24.4, 42); g.vlak((a, 180, b, 242), 6.4, 30); kap_(g, a, b, 188.4, 'r1.2+1 k3+2 r1+.6 r3.4+1 r1.4+.6', 6.4, 30); a, b = X(37, 42); g.vlak((a, 126, b, 242), 7.4, 30)
        a, b = X(20.4, 42); g.vlak((a, 246, b, 278), 8, 30); g.pijpen((a+1.4, 257, b-1.4, 271), 5, 10.4, 2.6, .16); kap_(g, a+1, b-1, 264.4, 'r1+.6', 10.4, 2); kap_(g, a, b, 257, 'r1+1 h3+2.6 r1+.6 r2+.8 r2+.6', 8, 30); kap_(g, a, b, 275, 't3.6+2.4', 8, 30)
    kap_(g, c-42, c+42, 246, 'r1+1 r4+1.6', 8, 30); g.vlak((c-21, 246, c+21, 278), 6, 30); rand_(g, (c-20, 249.6, c+20, 273.6), 'r1+1.4 k2.4+1.6 r1 h3-2.4 r1-.4', 6, 1); kap_(g, c-42, c+42, 279, 'r1.4+1.6 r2.4+1', 8, 30)
    kap_(g, c-42, c+42, 127.4, 'r1.6+1 r1+.8 r1.6 h2.6+3 r1+.8 r3.4+4.6 r.8+.6 z2.6+4.4 r1.6+.6', 7, 30); g.vlak((c-42, 111, c+42, 128), 7, 30); g.vlak((c-41, 128, c+41, 139.4), 8, 30); kap_(g, c-41, c+41, 142.6, 'r3+1.6', 5, 30)
    rondkap(g, c-52, c+52, 112, 96.4, 'r1+1 h2.4+2.4 r.8+.6 r4.4+6', 'r1+.8 h2.6+2.4 r1.6+.6', 7, 7.6, diep=30); [kap_(g, *sorted((c+s*50, c+s*56.6)), 115, 'z2.4+1.6 r1.4+.4', 15, 0, links=0 if s > 0 else 2, rechts=0 if s < 0 else 2) for s in (1, -1)]
    wigsteen(g, (c-14, c+14), (c-7, c+7), [(16, 278.6), (12, 323)], 30); [wigsteen(g, sorted((c+s*23, c+s*14)), sorted((c+s*14, c+s*8)), [(3, 278.6), (3, 308)], 20) for s in (1, -1)]
    zijde_2(g, c, 1); zijde_2(g, c, -1)
    # treden
    for y0, y1, w, u in ((547.4, 557.6, 64.6, 12), (557.6, 567.4, 78.6, 26+12), (567.4, 578.4, 104, 64), (578.4, 588.4, 117, 90), (588.4, 598.4, 130, 116)): g.vlak((c-w, y0, c+w, 598.4), u, 30 if u == 12 else 0)
    g.vlak((533, 598.4, 853, 602), 122, 30); deur_2(g, c)


def deur_2(g, c):
    # de dubbele deur: bovenlichten, een kalf en vleugels met slanke hermen en een cartouche.
    u = -14; Y = 380; D = Polygon([(c-59.4, 548), (c-59.4, Y), *cirkelboog(c, Y, 59.4, 180, 0, stap=4)[1:-1], (c+59.4, Y), (c+59.4, 548)]); L = [Point(c, Y).buffer(46, quad_segs=24).intersection(box(*b)).buffer(-.6).buffer(.6) for b in ((0, 0, c-13, 360.6), (c+13, 0, 2e3, 360.6))]
    g.vlak(D, u, 8, HOUT, L); g.lijst([(c-46, 396), (c-46, Y), *cirkelboog(c, Y, 46, 180, 0, stap=4)[1:-1], (c+46, Y), (c+46, 396)], 'r2.6+1.6 r1-1 r4 k2+2 r1+.6 r2.6', u, 0, HOUT)
    for q in L: g.vlak(q.buffer(.4), u-5, 2, GLAS); rand_(g, q, 'k2+1.6 r1 h1.4-1.4 r.4', u, 0, HOUT)
    g.vlak((c-6.6, 322, c+6.6, 548), u+3, 8, HOUT); g.vlak((c-59, 400, c+59, 424), u+2, 8, HOUT); kap_(g, c-59, c+59, 413.6, 'r.8+1 h3.4+3.4 r1+.8 r2.6+1 r.8+.4', u+2, 6, HOUT, links=0, rechts=0); kap_(g, c-59, c+59, 423, 'r.8+1 r2.2+.6', u+2, 6, HOUT, links=0, rechts=0)
    for s in (1, -1):
        m = c+s*28.6; r = lambda a, b, e, f: (m-a, b, m+a if e is None else e, f); kap_(g, m-20.4, m+20.4, 374.8, 'r1+.8 h3+2.4 r1+.6 r1.4 z2.4+2 r1.2+.6', u, 6, HOUT); g.vlak((m-20.4, 366, m+20.4, 375), u, 4, HOUT)
        P = Polygon([(m-13, 378.4), (m+13, 378.4), (m+13, 385.4), (m+16, 385.4), (m+16, 396.4), (m-16, 396.4), (m-16, 385.4), (m-13, 385.4)]); rand_(g, P, 'r1.4+1.8 k1.6+.8 r.6', u, 0, HOUT); rand_(g, P, 'r.8+1.6 h1.6-1.4', u, 1, HOUT); [g.vlak((m+k*22-2.4, y-2.4, m+k*22+2.4, y+2.4), u+2, 1, HOUT) for k in (1, -1) for y in (379.6, 397.4)]; kap_(g, m-23, m+23, 402.4, 'r.8+.8 r.8+.4', u, 1, HOUT, links=0, rechts=0)
        for k in (1, -1):                                                                                                   # slanke hermen langs elke vleugel
            x = m+k*22.6; g.vlak([(x-2.6, 425), (x+2.6, 425), (x+2, 537), (x-2, 537)], u+3, 4, HOUT); steel(g, [(x, 454), (x, 536)], 1.8, 1.4, u+3, 1.2, HOUT); kop(g, x, 447.4, 7, u+3.6, 'krul', HOUT); bol(g, x, 454.6, 3, 2.6, hoog=2.6, uit=u+3, mat=HOUT); kap_(g, x-2.6, x+2.6, 442, 'r1+.8 h2+1.2 r1+.4', u+3, 2, HOUT); kap_(g, x-2.6, x+2.6, 548, 'r7.4+1.6 r1-.6 t2.4+.6 r1-.6', u+3, 4, HOUT)
        rand_(g, (m-14.4, 425, m+14.4, 447.4), 'r1+1.6 k2+1 r.8 h1.6-2 r.6', u, 1, HOUT); rand_(g, (m-14.4, 450.4, m+14.4, 507.6), 'r1+1.6 r1.4 h1.4-1.8 r.4', u, 1, HOUT); rand_(g, (m-14.4, 511.4, m+14.4, 534), 'r1+1.6 k2+1 r.8 h1.6-2 r.6', u, 1, HOUT); g.vlak((m-6.6, 519, m+6.6, 527), u+1.4, 1, HOUT); piramide(g, [(m-6.6, 519), (m+6.6, 519), (m+6.6, 527), (m-6.6, 527)], u+1.4, 1.4, HOUT)
        g.lijst([(m-10.4, 470.6), (m-10.4, 462), (m+10.4, 462), (m+10.4, 470.6)], 'r1.8+1.6', u+.6, 0, HOUT); g.lijst([(m+10.4, 487.6), (m+10.4, 496), (m-10.4, 496), (m-10.4, 487.6)], 'r1.8+1.6', u+.6, 0, HOUT)
        for y in (461, 497): kring(g, m, y, 2.4, 'r1+2.6 k1.6-.8 r1', u+.6, HOUT); bol(g, m, y, 2, 2, hoog=2.4, uit=u+1.6, mat=HOUT)
        for k in (1, -1): rand_(g, (m+k*11.4-3, 474.6, m+k*11.4+3, 483.4), 'r1.2+1.8 r.6-.6', u+.6, 1, HOUT)
        rand_(g, (m-5.6, 468.4, m+5.6, 489.6), 'r1.4+2 h1.4-1.4 r.4', u+.6, 1, HOUT); bol(g, m, 479, 2.2, 6, hoog=1.6, uit=u+.6, mat=HOUT)
        g.vlak((m-26, 536, m+26, 547.4), u+2, 6, HOUT)


def sectie_2(g):
    # de doorsnede over de as van fig. 2: nis, sluitsteen, dagkant en treden, met het gebroken fronton en de pilaster ernaast.
    H_ = [(937, 88), (1001, 88), (1001, 312), (989, 312), (987, 318), (956, 320.4), (955.4, 283), (946.6, 277), (946.6, 272), (952.6, 268), (952.6, 252), (946, 248), (945.4, 241), (948, 239.6), (977, 239.6), (977, 178), (975, 167), (970, 159), (962, 154), (951, 153), (948, 152), (948, 136), (951, 134), (951, 119), (944, 117.4), (941, 112), (937, 110.6)]
    g.vlak(H_, 14, 4); g.vlak((950, 150, 979, 241), -2, 4); [voeglijn(g, (a, y), (1001, y), 14, .7) for a, y in ((951, 134.6), (976, 174.6))]
    k = dict(links=2, rechts=0); g.vlak((950, 143, 957, 320), -8, 9); K = 'r1.6+1 h3+3 r1+.6 r2.6 k3+4 r.6+11 r3.8 r1+.6 z3+4 r1+.6'; g.vlak((945, 230, 957, 260), -8, 9); kap_(g, 950, 957, 226.6, K, -14, 15, **k); [g.vlak((x_, y0_, 957, y1_), u_, 14+u_) for x_, y0_, y1_, u_ in ((925, 143, 201, -12), (933, 161, 210, -11), (942, 184, 222, -10), (934, 158, 165, -7), (930, 151, 158.4, -6), (925, 143, 151.4, -5), (936, 165, 184.4, -8), (945, 189, 207, -8.6), (948, 206, 222, -9.4))]
    g.vlak((956, 319, 989, 546.4), 0, 4); g.vlak((989, 311, 1001, 546.4), -2, 2); [voeglijn(g, (956, y), (989, y), 0, .8) for y in (379.4, 404, 427.6, 452, 476, 498, 519.6)]; kap_(g, 956, 989, 402, 'r1+1.4 h3+2.4 r1+.6 r2 r1+.8 r2+.6', 0, 4, rechts=0)
    zijlijst(g, 956, 960, 498.6, 'r1+9 t7+2 r1-1 z5.4-4.6 r1-.8 r2.6-.6', 6, 6); g.vlak((947, 498, 960, 546.4), 6, 6); kap_(g, 947, 958, 513, 'r1+1.4 h4.6+3.4 r1+.6 r6.4+1 r1.2-.6', 6, 6, **k)
    g.vlak([(863, 597), (865, 597), (865, 587), (891, 587), (891, 577.4), (917, 577.4), (917, 566.6), (942, 566.6), (942, 557), (969, 557), (969, 546.4), (1001, 546.4), (1001, 598.4), (863, 598.4)], 14, 4); g.vlak((942, 546.4, 970, 558), 4, 4)


# ---- 3 en 6: portaal met een schelplunet, kandelaberzuilen en een plattegrond; daarin een poort met een ovaal venster ----
def kandelaberzuil(g, x, uit):
    """Zuil uit gestapelde trommels: gegroefde schacht, vruchtenkrans, bladtrommel, gegolfde kom, figurentrommel en een vierkante voet."""
    g.kapiteel('romeins', x, 916.6, 886.4, 11.4, uit); g.draai(x, 919.6, 11.4, 't2+1.4 r1.2+.6', uit); g.schacht(x, 981, 919.4, 12.2, 11.4, uit, 18); [g.draai(x, y+.4, 11.8, 'r.8+.3', uit) for y in (972,)]
    g.draai(x, 1004, 12.4, 'r1.6+1.6 r1-.6 t18.6+2 r1+.6 r1.4-1.6', uit); om_zuil(x, uit, 14.6, 7, lambda a, u, h: (bloemblad(g, a, 1002, 11, 5.4, 24, 3, u, .5), bloemblad(g, a, 991.6, 11, 5.4, -24, 3, u, .5), bol(g, a, 992, 2, 2, hoog=3.6, uit=u))); g.draai(x, 1025, 12.4, 'r21.6', uit)
    g.draai(x, 1051, 13.6, 'h25+-1.6'.replace('+-', '-'), uit); om_zuil(x, uit, 14, 7, lambda a, u, h: acanthus(g, a, 1026, 1048.6, 8, u-1, 3)); om_zuil(x, uit, 14.4, 6, lambda a, u, h: krul(g, a, 1030.6, 2.4, 1 if h > 0 else -1, 270, 1.1, .4, None, u)); g.draai(x, 1060.6, 13, 'r4 r1+2 t5.4+2.4 r.6-2', uit)
    kom = [(0, 13), (1, 13), (4, 17.4), (8, 20), (12.6, 21), (15, 20.6), (15.4, 17.6), (17.4, 17), (17.8, 14)]; g.draai(x, 1077.6, 1, [(a, b-1) for a, b in kom], uit); om_zuil(x, uit, 18.4, 11, lambda a, u, h: bol(g, a, 1067.6, 1.7, 5.6, 9, 0, 3.4, u-1.4), 76)
    g.draai(x, 1089, 14, 't5+3 r1+1.4 t4+2.4 r1-1.4 r.8', uit); g.draai(x, 1136, 14.6, 'k3+-.6 r43.6'.replace('+-', '-'), uit)
    beeld_(g, x+.4, 1092, 1135, uit+11, 1, 'krul', None, .02, 0); [(krul(g, x+s*10, 1097, 3.6, -s, 90, 1.3, .32, [(x+s*4, 1100)], uit+10), loofblad(g, vloei([(x+s*6, 1134), (x+s*10, 1122), (x+s*8, 1110), (x+s*13, 1103)], 4), 4, 7, uit+8, 0, N, 3)) for s in (1, -1)]
    g.draai(x, 1144, 13.6, 'r1+2 t4.6+3 r.8+.6 r1.8', uit); g.draai(x, 1161, 14.6, 'r17', uit); om_zuil(x, uit, 14.4, 8, lambda a, u, h: bol(g, a, 1152, 2.2, 8, 8, 34, 3.4, u-.4), 74); g.draai(x, 1169, 14, 'r1+4 t3.6+2 r.8+.4 r1.8+.6', uit)
    e = (x-17.4, x+17.4); g.vlak((e[0], 1168, e[1], 1209), uit+17.4, 6); u = uit+17.4; cx = x                                                                              # vierkante voet met krullend blad en leeuwenpoten
    for s in (1, -1): loofblad(g, vloei([(cx+s*1.6, 1171), (cx+s*2.4, 1182), (cx+s*7, 1192), (cx+s*15, 1198)], 4), 6, 9, u, 0, N, 3); krul(g, cx+s*11, 1176, 4, s, 180 if s > 0 else 0, 1.4, .3, [(cx+s*5, 1186)], u); [bol(g, cx+s*(18+3.4*i), 1204, 2, 3, 3, s*8, 4, u-2-6*i) for i in range(2)]
    palmet(g, cx, 1207, 20, 13, 7, u, N); kop(g, cx, 1178, 9, u, 'blad')


def fries_3(g, x0, x1, uit):
    """Gevleugelde halffiguren om en om met bladmaskers, boven een golfband met rozetten."""
    c = (x0+x1)/2; g.vlak((x0, 803.6, x1, 844.4), uit, 2)
    for i, d in enumerate((-88, 0, 88)):
        x = c+d; kop(g, x, 811, 9, uit, 'krul'); bol(g, x, 819, 4.4, 3.4, 5, 0, 4, uit); [bol(g, x+s*2, 819.6, 1.6, 1.5, hoog=2, uit=uit+3) for s in (1, -1)]; [vleugel(g, x+s*3.4, 816, 27, 9, s, uit, 6, rijen=2) for s in (1, -1)]; acanthus(g, x, 822, 831, 8, uit, 3, N, 1, 1); [krul(g, x+s*10, 834, 6.4, s, 180 if s > 0 else 0, 1.9, .2, [(x+s*2, 827)], uit) for s in (1, -1)]
    for x in (c-44, c+44, c-126, c+126):
        r = [s for s in (1, -1) if x0+4 < x+s*14 < x1-4]; palmet(g, x, 823, 17, 15, 7, uit, N) if len(r) == 2 else acanthus(g, x, 806, 824, 7, uit, 3); [krul(g, x+s*8, 833.6, 5.6, -s, 180 if s < 0 else 0, 1.8, .2, [(x+s*1.6, 827)], uit) for s in r]; bol(g, x, 839, 3, 2.4, hoog=2.4, uit=uit)
    w = lambda y0, a: [(x, y0+a*math.cos((x-c)/44*math.pi)) for x in [x0+2+(x1-x0-4)*i/60 for i in range(61)]]
    for y0 in (825.4, 827.6): steel(g, w(y0, 2.4), .8, .8, uit, 1.2)
    steel(g, w(842, -1.4), 1.1, 1.1, uit, 1.2); [bloemblad(g, c+d, 842.6, 9, 4, s*68, 1.8, uit, .7) for d in range(-110, 111, 22) for s in (1, -1)]


A3 = 'r5.4 r.8+.8 r5.6 r.8+.8 r6.4 r1+1 r5.6 r1+1 h8+4.4 r2.8+.8'; K3 = 'r2.6+1 r1+.8 r6.4+.4 r1+.8 k7.6+7 r.6+12 r5.6 r1+.6 z4.2+4.6 r2.6+.8'


def zijde_3(g, c, s):
    X = lambda a, b: sorted((c+s*a, c+s*b)); x = c+s*151.5; u = 23; d = 16                                                    # a = afstand tot de as van het portaal
    a, b = X(119.6, 186.6); g.vlak((a, 884, b, 1212), 4, d); [touw(g, [(c+s*p, 889.4), (c+s*p, 1203.6)], 2.9, 4.35, 4) for p in (125.4, 179)]
    for p in (125.4, 179): g.lijst([(c+s*p-3.6, 1206), (c+s*p-3.6, 889)], 'r.8+2.4', 4, 0); g.lijst([(c+s*p+3.6, 889), (c+s*p+3.6, 1206)], 'r.8+2.4', 4, 0); g.vlak((c+s*p-4.4, 1200.6, c+s*p+4.4, 1207), 7.6, d)
    kandelaberzuil(g, x, u)
    # het voetstuk: een smal deel tegen de muur en een breed deel onder de zuil
    C = 'r1+1 h4.6+5 r1+.6 r6+3 r1-3.4 r3.4 h5-3.6 r1+.8 t3.4+1 r1-1 r1.4+.6 r3.4-1.4'
    for (p, q), uu, l in (((181, 193.6), 25, 1), ((121, 182), 53, 2)):
        a, b = X(p, q); k = dict(links=2 if (l == 2 or s < 0) else 0, rechts=2 if (l == 2 or s > 0) else 0); P = box(*((a+4, 1243, b-4, 1301) if l == 2 else (a+2.4, 1243, b-2.4, 1301))); g.vlak((a, 1209, b, 1349), uu, d, N, [P]); inzet(g, P, uu, 'r1.4+1.2 h2.4-2 r.6-.6', uu-2, N, 2); kap_(g, a, b, 1241.4, C, uu, d, **k); kap_(g, a, b, 1316.6, 'r4+7 z8-5.4 r1.4-.8', uu, d, **k); a, b = (a-(7 if k['links'] else 0), b+(7 if k['rechts'] else 0)); g.vlak((a, 1316, b, 1349), uu+7, d)
    v = 51; y = 1270                                                                                                        # wapentropee op het voetstuk
    [steel(g, [(x-k*17, 1296), (x+k*15, 1248)], .9, .7, v, 1.3) for k in (1, -1)]; [bloemblad(g, x+k*15, 1250, 7, 3.4, k*32, 1.6, v, 1) for k in (1, -1)]; bol(g, x, y, 11, 15, 17, 0, 5.6, v); [bol(g, x+k*4.4, y-5, 4.6, 5, 5.6, 0, 3, v+4) for k in (1, -1)]; g.lijst(cirkelboog(x, y-14, 5, 0, -180, stap=20), 'r1.4+1', v+4, 0)
    [bloemblad(g, x+k*(3+3*i), y+13, 10-i, 4, 180-k*(6+12*i), 2, v+2, .4) for i in range(4) for k in (1, -1)]; [bol(g, x+k*11.6, y-9, 3.6, 4, 5, -k*24, 3.4, v+1) for k in (1, -1)]; kop(g, x, 1250, 8, v, 'leeg'); bol(g, x, 1247.4, 4.6, 3.6, hoog=5, uit=v); [bloemblad(g, x+k*2, 1246, 7, 3, k*70, 2, v+1.6, .6) for k in (1, -1)]; [hartkrul_(g, x+k*10, 1293, k, v) for k in (1, -1)]


def hartkrul_(g, x, y, k, u): krul(g, x, y, 4.4, k, 180 if k > 0 else 0, 1.4, .3, [(x-k*9, y+3)], u)


def lunet_3(g, c):
    Y = 768; g.vlak(poort(c-93, c+93, Y, Y), -15, 24); [steel(g, [(c+18*math.cos(a), Y-4-18*math.sin(a)), (c+82*math.cos(a), Y-4-82*math.sin(a))], 1.2, 5.8, -15, .8) for a in (math.radians(5+10.625*i) for i in range(17))]; w = [(c-92, Y), *cirkelboog(c, Y, 92, 180, 0, stap=4)[1:-1], (c+92, Y)]; g.lijst(w, 'r.8+8 r5.6 r1-.6 h1.4-3 r6.4 k1.4+3.4 r1+.8 r2+1.4 r.6-.6 r2', 0, 0, N, 14)
    for i in range(20): a = math.radians(4.5+9*i); q = lambda r: (c+r*math.cos(a), Y-r*math.sin(a)); bol(g, *q(102.4), 2.3, 2.3, hoog=3.6, uit=4.2); [bloemblad(g, *q(103), 8.4, 3.4, 90-math.degrees(a)+k*90, 2, 4.2, .5) for k in (1, -1)]
    g.vlak((c-20.4, 761.4, c+20.4, 768.4), 9, 20)
    # de vrouw met het kind in de schelp
    u = -2; B = lambda x, y, w_, o, n=None, a=0, h=5, d=0: bol(g, c+x, y, w_, o, n, a, h, u+d); P = lambda p, r0, r1, d=0: steel(g, vloei([(c+x, y) for x, y in p], 4), r0, r1, u+d, 1.2)
    def vrouw():
        kop(g, c+1.4, 644, 12.6, u+9, 'golf'); B(1.4, 652, 3, 4, h=9, d=2); B(1, 662, 11.6, 6, 10, 0, 11); B(1, 676, 9.6, 12, 14, 0, 12); B(0, 694, 11.4, 14, 26, 0, 9); P([(-9, 660), (-14, 672), (-9, 682), (2, 681)], 3.4, 2.4, 8); P([(11, 660), (17, 671), (14, 682), (4, 684)], 3.6, 2.4, 8)
        [P([(10-3.4*i, 668+3*i), (1-3*i, 680+3*i), (-8-1.6*i, 687+3.4*i)], 1.6, 1, 11) for i in range(4)]
        for i in range(8): x = -11+3.4*i; P([(x*.6, 690), (x*.9+(1 if i % 2 else -.6), 716), (x*1.06, 740), (x*1.12, 760.6)], 2.8, 2.6, 6-abs(x)*.3+(1.4 if i % 2 else 0))
        P([(13, 676), (18, 700), (16.6, 726), (18, 752)], 2.8, 2.6, 3); P([(-10, 684), (-13.6, 704), (-11.6, 716)], 2.6, 2.2, 4); [B(x, 760, 3.6, 2, h=4, d=12) for x in (-5, 4)]
        kop(g, c-11, 647, 8.4, u+10, 'krul'); B(-11, 658, 4.6, 6, 7, 10, 8, 6); P([(-9, 664), (-6, 671), (-10, 676)], 2, 1.4, 11); P([(-14, 663), (-15, 671), (-12, 675)], 2, 1.4, 10); P([(-8, 655), (-3, 657), (0, 654)], 1.5, 1, 12)
    g.samen(vrouw)
    # twee engelen houden een kroon boven haar hoofd
    v = 4; g.vlak(Polygon([(c-46, 663), (c-30, 651), (c-20, 640), (c, 636), (c+20, 640), (c+34, 650), (c+50, 663)]), 0, 4); bol(g, c, 623, 8.6, 7.6, 6, 0, 8, v); g.vlak((c-9.6, 627, c+9.6, 630.4), v+7, 0); [bol(g, c+3.2*i, 626.4, 1.3, 1.6, hoog=2, uit=v+7) for i in range(-2, 3)]; bol(g, c, 614.6, 1.8, 1.8, hoog=3, uit=v+2)
    for s in (1, -1):
        X = lambda a, b: (c+s*a, b); T = lambda p, r0, r1, d=0: steel(g, vloei([X(*q) for q in p], 4), r0, r1, v+d, 1.2)
        def engel():
            kop(g, *X(23, 622), 11.6, v+3, 'krul'); bol(g, *X(25.6, 637), 6.4, 8, 10, s*-24, 8, v); bol(g, *X(33.6, 651), 6.6, 6, 7, s*-50, 8, v); T([(27, 634), (18, 633), (9, 629)], 2.6, 1.8, 6); T([(21, 640), (13, 638), (8, 631)], 2.4, 1.6, 6); T([(34, 650), (43, 652), (50, 662), (56, 668)], 4, 2.2, 3); T([(31, 653), (38, 660), (45, 663)], 3.8, 2.2, 4); vleugel(g, c+s*29, 631, 25, 13, s, v, 8 if s > 0 else -10, rijen=2)
        g.samen(engel)
        # hoekkrul met een waaierblad aan de voet
        g.vlak(Point(c+s*120.6, 758).buffer(9.4, quad_segs=9), 4, 10); krul(g, c+s*120.6, 758, 8.6, s, 180 if s > 0 else 0, 1.8, .22, None, 4); bloem(g, c+s*120.6, 758, 3.6, 6, 5); [bloemblad(g, c+s*113.4, 751, 17.6, 5, s*(-6+15*i), 2.6, 3, -.4, N, .7) for i in range(6)]; g.vlak(Polygon([(c+s*108.6, 768), (c+s*108.6, 738), (c+s*114, 738), (c+s*124, 750), (c+s*114, 768)]), 2, 10)
        g.vlak((c+s*134, 761.6, c+s*167, 768.4), 34, 10); beeld_(g, c+s*150.6, 680, 761.4, 14, s, 'krul', (((-.19, .34), (-.21, .47)), ((.19, .36), (.2, .5))), .02, -1)


def fig_3(g):
    c = 306.6; M = {-1: ((767.4,), (781.6, 91), (800.4, 107), (821.6, 79.6), (838, 96.6), (864.6,), (885.4, 92), (917.4, 108), (940.4, 85), (968,), (987, 101.4), (1005.6, 82.6), (1032.8,), (1055,), (1073, 94.5), (1096.6, 79.5, 114.5), (1125, 93.6), (1153.8,), (1168.8,), (1199.8, 76.5, 97.5), (1229.2,), (1256, 88.6), (1276.6,)),
                    1: ((767.4,), (781, 520.6), (801, 534.4), (823, 512.6), (840.4, 528.6), (865, 523.4), (886, 528.4), (918, 537), (940, 513.6), (969, 530), (985.6, 535.6), (1007.4, 520.6), (1034, 532.4), (1056.2,), (1075.2, 515.5), (1101,), (1126, 525), (1143.4,), (1175.6, 525), (1191.8, 512.5), (1229.6, 525.5), (1258, 537.5), (1283.2,))}
    for s in (1, -1):
        x0, x1 = sorted((c+s*120, c+s*243)); vk = (x0, 767.4, x1, 1304.6); r_ = [*M[s], (1304.6,)]; l = [(x0, y[0], x1, y[0]) for y in r_[1:-1]]+[(a, y[0], a, e[0]) for y, e in zip(r_, r_[1:]) for a in y[1:]]+([(512.5, 1212.4, x1, 1212.4), (537.5, 1212.4, 537.5, 1229.6)] if s > 0 else []); voegwerk(g, vk, l, None, 0, 2.4, 24, 2.6, .7)
        g.vlak((x0, 1304, x1, 1349), 4, 24); kap_(g, x0, x1, 1316.4, 'r4+4.6 z6.4-4 r1.4-.6', 4, 24, links=0, rechts=0)
        a, b = sorted((c+s*107.4, c+s*119.6)); g.vlak((a, 886, b, 1313), -2, 26)
        zijde_3(g, c, s)
    # het raam om de doorgang, met rozetten in de groef
    O = [(c-107.4, 1313.6), (c-107.4, 899), (c+107.4, 899), (c+107.4, 1313.6)]; g.lijst(O, 'r1.4+2 k1.6+1.4 r1 h2-2.4 r2.6 k1.4+2.4 r1.4', -2, 0); g.vlak((c-120, 884, c+120, 900), -2, 26)
    [bloem(g, c+s*113.6, y, 2.4, 5, 0, N, 1) for s in (1, -1) for y in range(928, 1300, 36)]; [bloem(g, c+d, 892.8, 2.2, 5, 0, N, 1) for d in range(-90, 91, 36)]
    # hoofdgestel met een uitspringend deel boven elke zuil
    for a, b, u, d in ((-181.6, 181.6, 6, 26), (-166.8, -134.6, 40, 4), (134.6, 166.8, 40, 4)):
        g.vlak((c+a, 768.4, c+b, 885), u, d); kap_(g, c+a, c+b, 885, A3, u, d); kap_(g, c+a, c+b, 800.8, K3, u, d); n = round((b-a+8)/5.8); [bol(g, c+a-3+(b-a+6)*(i+.5)/n, 794.4, 1.9, 2.9, hoog=2.2, uit=u+2) for i in range(n)]
        n = round((b-a+14)/8.6); eierlijst(g, n, c+a-7, c+b+7, 790, 782.6, u+3.4, u+9.6, 2.4); n = round((b-a+14)/6); [bloemblad(g, c+a-6+(b-a+12)*(i+.5)/n, 858, 7, 4.4, 0, 1.6, u+5.2, .3) for i in range(n)]
    fries_3(g, c-129.6, c+129.6, 7); rand_(g, (c-130.4, 802.8, c+130.4, 845), 'r1+1 r.8-.6', 6, 0)
    for s in (1, -1):
        x = c+s*150.7; rand_(g, (x-12, 803.6, x+12, 844.6), 'r1+1 r.8-.6', 40, 0); kop(g, x, 815, 12, 40, 'blad'); [krul(g, x+k*5.6, 834.6, 5, k, 180 if k > 0 else 0, 1.8, .22, [(x+k*1, 826)], 40) for k in (1, -1)]; [bloemblad(g, x, 824.6, 11, 4, k*62, 2, 40, .6) for k in (1, -1)]; bloemblad(g, x, 826, 14, 4.6, 180, 2, 40, .5)
        x = c+s*174.6; rand_(g, (x-5, 803.6, x+5, 844.6), 'r1+1 r.8-.6', 6, 0); [(bloem(g, x, y, 3.4, 6, 6), [bol(g, x+k*2.6, y+4.6, 1.2, 1.2, hoog=1.4, uit=6) for k in (1, -1)]) for y in (808, 818, 828, 838)]
    lunet_3(g, c); g.vlak((c-243, 1314, c+243, 1332.4), 72, 24); g.vlak((c-243, 1332, c+243, 1349.4), 92, 24)
    fig_6(g)
    # de plattegrond op dezelfde schaal, naar voren gehaald uit de schaduw van de treden
    m = 304; n_ = len(g.b.d)
    for s in (1, -1):
        P = lambda *l: Polygon([(m+s*a, y) for a, y in l]).buffer(0); x = m+s*151
        g.vlak(P((239, 1368), (117, 1368), (117, 1381), (104, 1381), (104, 1401.6), (116.6, 1411.6), (116.6, 1420), (188, 1420), (188, 1411.6), (239, 1411.6)), 14, 2); g.vlak(Point(x, 1434.6).buffer(17, quad_segs=14), 14, 2); g.vlak(P((239, 1411), (204, 1411), (204, 1437.6), (186, 1437.6), (186, 1469), (115.4, 1469), (115.4, 1411), (110, 1411), (110, 1421.4), (239, 1421.4)), 3, 2)
        g.vlak(P((195, 1412), (195, 1430), (178, 1430), (178, 1460), (124, 1460), (124, 1412)), 5, 2); kring(g, x, 1434.6, 18.4, 't4+2.4 r1-1 r3', 5)
    g.vlak((m-239, 1411.4, m+239, 1496), 0, 2); g.vlak((m-239, 1411.4, m+239, 1486), 1.4, 2); vooruit(g, n_, 64)


def fig_6(g):
    # 6: poort in baksteen: halfzuilen op voetstukken, een boog met ribben en daarboven een ovaal venster tussen voluten.
    c = 306.6; w = -40; u = -34; O = poort(c-42, c+42, 1278.6, 1143); E_ = Polygon([(c+19.6*math.cos(math.radians(a)), 1023-24.2*math.sin(math.radians(a))) for a in range(0, 360, 10)])
    g.vlak((c-94, 933.6, c+94, 1278.4), w-1.6, 8, MORTEL, [O, E_]); y = 933.6; S = unary_union([box(c-54, 944, c+54, 1020), box(c-78, 1020, c+78, 1066), box(c-88, 1064, c+88, 1082), box(c-75, 1080, c+75, 1250), box(c-81, 1250, c+81, 1279)])
    while y < 1278:
        k_ = round((y-933.6)/4.05)%2/2
        for q in delen(box(c-94, y+.35, c+94, min(1278.4, y+3.75)).difference(S.buffer(-1))): [g.vlak(d, w, 6, BAK, klein=1) for x in range(-1, 20) for d in delen(q.intersection(box(c-94+10.4*(x+k_)+.25, y, c-94+10.4*(x+1+k_)-.25, y+4)))]
        y += 4.05
    g.vlak(S.difference(O).difference(E_), u-2, 8)
    # boog en stijlen
    g.lijst([(c-42, 1145), *cirkelboog(c, 1143, 42, 180, 0, stap=5), (c+42, 1145)], 'r2+2 r9.4 r1+1 r1.6+.8', u-1, 0); n = 24
    for i in range(n): a = math.radians(180*(i+.5)/n); q = lambda r: (c+r*math.cos(a), 1143-r*math.sin(a)); steel(g, [q(45), q(52)], 1.5, 1.7, u, 1.3)
    wigsteen(g, (c-6, c+6), (c-4.4, c+4.4), [(u+6, 1083), (u+4, 1102)], 40); kop(g, c, 1092, 11, u+5, 'krul', baard=.3, vrouw=0)
    for s in (1, -1):
        X = lambda a, b: sorted((c+s*a, c+s*b)); a, b = X(42, 54); g.vlak((a, 1150, b, 1252), u-1, 8); y = 1251.6
        while y > 1156: g.vlak((a+.4, y-11.4, b-.4, y-.6), u+1, 9); y -= 12.05
        kap_(g, a, b, 1153, 'r1+.6 t2+.6 r1-.6 r2.4 h2.6+2 r2.4+.6', u, 8); a, b = X(39, 66); g.vlak((a, 1251, b, 1279), u+2, 8); kap_(g, a, b, 1253.4, 'p1.6-1', u+2, 8); voeglijn(g, (a, 1265.6), (b, 1265.6), u+2, .7)
        # de halfzuil op een voetstuk
        x = c+s*66.4; z = u+4; g.kapiteel('dorisch', x, 1102, 1083, 6, z); g.draai(x, 1105.6, 6, 't2+.8 r1+.4', z); g.schacht(x, 1184.6, 1104, 6.8, 6, z, 14); g.draai(x, 1190, 7, 't2.4+1.6 r1-1 t2+.8', z); g.draai(x, 1213, 7.2, 'h24-.6', z); om_zuil(x, z, 7, 5, lambda a, uu, h: acanthus(g, a, 1192, 1210, 5, uu-1, 3)); g.draai(x, 1217.6, 7, 't4+1.6 r1-1', z)
        a, b = x-10, x+10; g.vlak((a, 1217, b, 1256), z+9, 12); kap_(g, a, b, 1225, 'r1+.6 h3.4+2.6 r3.4+.6', z+9, 12); rand_(g, (a+3, 1228.6, b-3, 1246), 'r1.4+1.4 h2.4-2 r.6-.4', z+9, 1); kap_(g, a, b, 1256, 'r2.4+3 z3-2.4 r1-.4', z+9, 12); a, b = x-14, x+14; g.vlak((a, 1255, b, 1278.6), z+13, 12); voeglijn(g, (a, 1265.6), (b, 1265.6), z+13, .7); [voeglijn(g, (min(x+s*7, x+s*9), y), (max(x+s*7, x+s*9), y), u-2, .7) for y in (1116, 1143, 1167, 1191)]
        # zwikfiguur en de band met groeven
        q = lambda a, y: (c+s*a, y); kop(g, *q(21, 1088), 6.4, u-1, 'krul'); steel(g, vloei([q(24, 1090), q(31, 1093), q(38, 1099), q(46, 1101)], 4), 2.4, 1.6, u-2, 1.4); steel(g, [q(25, 1092), q(19, 1094)], 1.2, .8, u-1, 1.4); vleugel(g, *q(28, 1090), 18, 7, s, u-2, 6, rijen=2); [bloemblad(g, *q(44+2*i, 1100+3*i), 11, 4, s*(150-14*i), 1.6, u-2, .6) for i in range(3)]
        a, b = X(22, 73); g.vlak((a, 1040, b, 1064), u, 8); g.pijpen((a+1.6, 1048.6, b-1.6, 1060.6), 10, u+2, 2, .2); kap_(g, a, b, 1047.6, 'r1+1 h3+2.4 r1+.6 r1.6+.4', u, 8)
        # urn, voluut en het oor naast het ovaal
        g.draai(c+s*66.4, 1040.4, 3, 'r2+2 h3-3 r1+1 k9+3.4 r2 h3-4 r1.6+1.6 r1-1', u+4); steel(g, vloei([q(58, 1039), q(50, 1037), q(44, 1028), q(43, 1018)], 4), 2, 1.6, u, 1.3); g.vlak(Polygon(vloei([q(60, 1041), q(48, 1037), q(42, 1026), q(41, 1010), q(48, 1002), q(48, 988), q(40, 984), q(28, 984), q(22, 1000), q(22, 1041)], 3)).buffer(0).difference(E_.buffer(3)), u, 8)
        krul(g, *q(35.6, 994.6), 8.4, s, 90, 1.9, .24, [q(20, 988), q(28, 986)], u); steel(g, vloei([q(44, 994), q(44.6, 1006), q(37, 1016), q(33, 1028), q(26, 1038)], 4), 2.4, 1.6, u, 1.3); [bloemblad(g, *q(41-2.4*i, 1004+6*i), 9, 4, s*(118+8*i), 2, u+.6, .6) for i in range(5)]; krul(g, *q(30, 1034), 3.6, -s, 0 if s < 0 else 180, 1.2, .3, None, u+.6)
        steel(g, vloei([q(24, 984.6), q(27, 976), q(33, 973), q(43, 970)], 4), 1.8, 2.6, u, 1.3); krul(g, *q(33, 976.4), 4.6, s, 90, 1.4, .3, None, u); [bloemblad(g, *q(37, 972+3*i), 7, 3, s*(70+20*i), 1.6, u, .6) for i in range(3)]
    kap_(g, c-75, c+75, 1082.4, 'r1.4+1 h3+3.4 r1+.8 r3.4+5 r.8+.8 z3.4+3.6 r1.4+.6', u+4, 8); g.vlak((c-75, 1064, c+75, 1084), u+4, 8); kap_(g, c-73, c+73, 1066, 'r3+2 h2.6-1.6', u, 8); [g.vlak((c+s*66.4-9, 1080, c+s*66.4+9, 1084), u+12, 8) for s in (1, -1)]
    o = [(c+20*math.cos(math.radians(a)), 1023-24.6*math.sin(math.radians(a))) for a in range(180, -180, -10)]; g.lijst(o, 'r2+3 r5.4-1 r1.4+1.4 r1-.6', u, 1); [bol(g, c+25*math.cos(t), 1023-29.4*math.sin(t), 1.7, 1.7, hoog=2.4, uit=u+2) for t in (math.radians(12*i+6) for i in range(30))]
    # bekroning met een segmentvormig fronton
    g.vlak((c-32, 966, c+32, 988), u, 8); kap_(g, c-42, c+42, 988.6, 'r1+.8 r1.6+.4', u, 8); g.vlak((c-24, 979, c+24, 986), u+1, 8); kap_(g, c-36, c+36, 971.6, 'r1.4+1 h2.4+2.6 r.8+3 r1.4+.8', u, 8); rondkap(g, c-43, c+43, 965.6, 949.6, 'r1+1 h1.6+1.4 r3+3', 'r.8+.6 h1.6+1.2 r.8+.4', u, u, diep=8); g.vlak((c-7.4, 947.4, c+7.4, 965.4), u+6, 8); palmet(g, c, 964.6, 13, 15, 7, u+6, N)


# ---- 4 en 7: poort met twee hermen, een gebeeldhouwde fries en een cartouche met een rond venster ----
K4 = 'r1.6+1 r1+.6 r3+.8 k9+7 r.6+6 r11.8 z9.4+10 r5.4+1.4'; A4 = 'r9.6 r11.6+1.6 k9.6+8 r5.6+2.4'


def herme(g, x, uit, man):
    """Ionisch kapiteel, een halffiguur met gekruiste armen en een taps toelopende schacht op een dubbel voetstuk."""
    g.vlak((x-23, 998.4, x+23, 1002.4), uit+16, 34); g.vlak((x-20, 1002, x+20, 1022), uit+8, 26); eierlijst(g, 7, x-20, x+20, 1009.4, 1003, uit+9, uit+13, 2.4); [bol(g, x-18+3.6*i, 1011.4, 1.6, 1.8, hoog=2, uit=uit+9) for i in range(11)]
    g.draai(x, 1022.6, 15.4, 'r2.4+1.4 r1-1 r7 r1.4+.8', uit); om_zuil(x, uit, 15.4, 9, lambda a, u, h: steel(g, [(a, 1019), (a, 1013.4)], 1.2, 1.2, u-1, 1.4), 70)
    for s in (1, -1): krul(g, x+s*24, 1007, 7, -s, 90, 1.7, .24, [(x+s*14, 1000.6)], uit+14); bol(g, x+s*24, 1007, 1.8, 1.8, hoog=3, uit=uit+14); g.vlak(Point(x+s*24, 1007).buffer(6.6, quad_segs=6), uit+14, 24)
    B = lambda dx, y, w, o, n=None, a=0, h=14, d=0: bol(g, x+dx, y, w, o, n, a, h, uit+d); S = lambda q, r0, r1, d=0: steel(g, vloei([(x+a, y) for a, y in q], 4), r0, r1, uit+d, 1.25)
    def lijf():
        kop(g, x, 1042, 33, uit+10, 'krul' if man else 'golf', baard=.5 if man else 0, vrouw=0 if man else 1); B(0, 1062, 8.4, 9, h=13, d=4); B(0, 1078, 24, 12, 16, 0, 15, 2); B(0, 1092, 22.6, 20, 26, 0, 17); B(0, 1118, 19.4, 24, 26, 0, 16.6); B(0, 1138, 21, 18, 22, 0, 16); B(0, 1124, 1.4, 1, None, 0, 1, 16.4)
        for s in (1, -1): B(s*24.4, 1077.6, 9, 9.6, 14, 0, 14, 1); B(s*10, 1086.6, 10.6, 7 if man else 8.4, 6 if man else 8, 0, 5 if man else 11, 12.6 if man else 10)
        if man: S([(-27, 1080), (-30.6, 1094), (-27, 1107)], 7, 5.6, 4); S([(27, 1080), (31, 1095), (26, 1110)], 7, 5.6, 4); S([(26, 1110), (8, 1108), (-10, 1099), (-26, 1097)], 5.6, 4, 12); S([(-27, 1107), (-12, 1110), (4, 1101), (19, 1096)], 5.6, 4, 17); B(-28, 1097, 5, 4.6, h=8, d=13); B(21, 1096, 4.6, 4, h=7, d=20)
        else: S([(-27, 1080), (-31, 1096), (-25, 1111)], 6.4, 5, 4); S([(27, 1080), (31, 1096), (25, 1111)], 6.4, 5, 4); S([(25, 1111), (8, 1103), (-8, 1091), (-20, 1080)], 5, 3.6, 14); S([(-25, 1111), (-8, 1104), (8, 1092), (20, 1081)], 5, 3.6, 19); B(-22, 1078, 4.6, 4, h=7, d=15); B(22, 1079, 4.6, 4, h=7, d=20)
        if man: [S([(s*11, 1056), (s*13, 1066), (s*14, 1076)], 2.4, 1.6, 14) for s in (1, -1)]
        else: [S([(s*13, 1050), (s*16, 1062), (s*15, 1073)], 2.4, 1.6, 12) for s in (1, -1)]
    g.samen(lijf)
    # gordel met krullen, masker, guirlandes en kwasten op de schacht
    g.vlak([(x-24, 1158), (x+24, 1158), (x+8.4, 1282), (x-8.4, 1282)], uit+12, 30)
    for s in (1, -1): voeglijn(g, (x+s*20, 1160), (x+s*5.4, 1276), uit+12, .8); krul(g, x+s*21.5, 1161, 9.6, -s, 90, 1.6, .24, [(x+s*10, 1152.6), (x+s*2, 1156)], uit+13); g.vlak(Point(x+s*21.5, 1161).buffer(9, quad_segs=7), uit+13, 28)
    kop(g, x, 1163, 20, uit+14, 'blad'); kring(g, x, 1181, 3.6, 'r1+2 t2+1 r1-1', uit+12); steel(g, [(x, 1185), (x, 1226)], 1.4, 1.2, uit+12, 1.4)
    for s in (1, -1):
        for a, z_ in ((0, 0), (2.4, 5)): steel(g, vloei([(x+s*(21-a), 1171), (x+s*(16-a*.7), 1194+z_), (x+s*10, 1204+z_), (x+s*4, 1196+z_), (x+s*1.2, 1184)], 5), 1.7, 1.4, uit+13, 1.3)
        steel(g, [(x+s*21, 1171), (x+s*19, 1202)], 1.4, 1.4, uit+13, 1.3); tros(g, x+s*18.4, 1200, 1226, 8, uit+12)
    bloemblad(g, x, 1226, 13, 12, 180, 4, uit+12, .4); bol(g, x, 1242, 2.8, 2.6, hoog=3.4, uit=uit+12); tros(g, x, 1248, 1268, 7, uit+12)
    e = lambda w: (x-w, x+w); g.draai(x, 1284, 9, 'r3', uit); [kap_(g, *e(9), 1303, 'r1+7 z7-4 r1-.8 r5+2.6 r1-.6 r3+1 r1-4', uit+9, 24)]; a, b = e(9); g.vlak((a, 1280, b, 1318), uit+9, 24); kap_(g, *e(15), 1307.6, 'r1+.8 h3+3.4 r1.4+.6 r1.4+.6', uit+14, 28); a, b = e(15); g.vlak((a, 1302, b, 1324), uit+14, 28); kap_(g, *e(15), 1326, 'r3+6.4 z6-5.4 r1-.6', uit+14, 28)
    for y0, y1, wat in ((1323, 1381.6, 0), (1380, 1442, 1)):
        a, b = e(21.4); P = box(x-15.4, *((1328.4, x+15.4, 1357.6) if not wat else (1386, x+15.4, 1434.6))); g.vlak((a, y0, b, y1), uit+20, 34, N, [P]); inzet(g, P, uit+20, 'r1.4+1.2 h2.4-2.6 r1-.6', uit+17.6, N, 2)
    kap_(g, *e(21.4), 1382, 'r1.4+1 h7.4+7 r1+.6 r4.6+4 r2.6+.8', uit+20, 34); kap_(g, *e(21.4), 1460, 'r6+7.4 z6-4 r1-.6 t4+1.4 r1-1.6 r1.4-.6', uit+20, 34); a, b = e(34.6); g.vlak((a, 1459, b, 1472), uit+33, 48); leeuw(g, x, 1343, 9.6, uit+17.6)
    v = uit+17.6; vaas(g, x, 1431, 1392, 8.6, v, 1, 1, N, 0) if man else (acanthus(g, x, 1400, 1430, 15, v, 4), kop(g, x, 1396, 11, v, 'krul', vrouw=1)); [bloemblad(g, x+s*4, 1426, 13, 5, s*68, 2.4, v, .7) for s in (1, -1)]


def putto(g, p):
    """Een kind uit losse maten: kop, romp, armen en benen als paden met een dikte."""
    def maak():
        kop(g, *p['kop'], p['h'], p['uit']+6, 'krul'); x, y, w, h, a = p['romp']; bol(g, x, y, w, h*.6, h*.6, a, 12, p['uit']); bol(g, x+h*.2*math.sin(math.radians(a)), y+h*.24, w*1.06, h*.36, h*.34, a, 12.6, p['uit']+.6); bol(g, x, y-h*.3, w*.95, h*.2, h*.3, a, 12, p['uit']+.8)
        for weg_, r0, r1 in p['leden']: steel(g, vloei(weg_, 5), r0, r1, p['uit']+3, 1.35); bol(g, *weg_[-1], r1*1.25, r1*1.1, hoog=r1*2.2, uit=p['uit']+3)
    g.samen(maak)


def cartouche_4(g, c):
    L = [(789.5, 617.6), (780, 619), (772.6, 626), (769.6, 636), (768, 641), (757, 650), (758.6, 657), (764, 660.6), (757, 656.6), (748, 656.6), (741, 660), (737.6, 668), (738.4, 679), (745, 678), (750, 683), (751.4, 692), (746, 700), (735, 695.6), (726, 697), (719, 702), (711, 713), (703, 724), (699.6, 740), (699.6, 758), (694, 758.6), (683, 763), (683, 784), (693, 790.4), (703, 790.4), (700, 797), (699.6, 806), (706, 813.4), (720, 809), (724, 815), (721, 830), (722, 842), (730, 849), (745, 851), (744, 857), (733, 861), (733, 867.4)]
    P = Polygon([*L, *[(2*c-x, y) for x, y in L[::-1]]]).buffer(0); r = Point(c, 774).buffer(30, quad_segs=16); u = 4; g.vlak(P, u, 26, N, [r]); Q = P.buffer(-1.4).buffer(1.4)
    g.vlak(Q.difference(Q.buffer(-4.6)), u+4, 26)
    kring(g, c, 774, 30.4, 'r1.4+3 k2.6+2.4 r1+.8 r1.4-3 r8.6 r1+2.4 t2.4+1 r1.2-1.6 r1-.6', u); n = 26
    for i in range(n): a = 360*i/n; q = (c+40.4*math.cos(math.radians(a)), 774-40.4*math.sin(math.radians(a))); bloemblad(g, c+36.6*math.cos(math.radians(a)), 774-36.6*math.sin(math.radians(a)), 8.4, 5.4, 90-a, 2.4, u+3.4, .3); bol(g, *q, 1.2, 1.2, hoog=2.6, uit=u+4.4)
    [bloem(g, x, y, 5 if y == 774 else 3.6, 7, u) for x, y in ((726.6, 774), (852.4, 774), (773.4, 707.6), (805.6, 707.6), (764, 830), (815, 830))]
    # gekroond hoofd met lang haar, en een masker onder het venster
    kop(g, c, 672, 27, u+3, 'golf', vrouw=1); [steel(g, vloei([(c+s*10, 666), (c+s*13.6, 680), (c+s*10.6, 690), (c+s*12, 700)], 4), 3, 1.6, u+2, 1.4) for s in (1, -1)]; g.vlak([(c-15, 646), (c+15, 646), (c+12.6, 656), (c-12.6, 656)], u+13, 13); [bloemblad(g, c+5.6*i, 648, 14-abs(i), 6, 7*i, 3, u+11, .4) for i in range(-2, 3)]; [bol(g, c+4.4*i, 652.6, 1.7, 1.7, hoog=2, uit=u+13) for i in range(-2, 3)]
    masker_(g, c, 846, 24, u, .5, 0, 'krul', 0); [bloemblad(g, c+s*13, 852+4*i, 13, 5.4, s*(64+18*i), 2.6, u, .7) for i in range(3) for s in (1, -1)]
    for s in (1, -1):
        X = lambda a: c+s*(c-a); z = lambda *q: [(X(a), y) for a, y in q]
        # gegroefde rol en krullen van het rolwerk
        R_ = Polygon(z((708, 721), (716, 709), (727, 700.6), (737, 700), (754, 727), (746, 730), (738, 737), (733, 742))).buffer(-.6); g.vlak(R_, u+6, 26); n = 7
        for i in range(n): t = i/(n-1); steel(g, z((712+24*t, 719.6-16*t+5*t*(1-t)), (733+18*t, 737.6-10*t)), 1.6, 1.9, u+5.4, 1.5)
        steel(g, vloei(z((704, 758), (703.6, 746), (709, 738), (719, 733.6), (729, 735), (733.6, 742), (729, 749), (723.4, 746.6)), 5), 3.4, 1.7, u+4, 1.2); steel(g, vloei(z((704, 806), (714, 812), (722, 822), (732, 829), (744, 831), (752, 838), (748, 848), (739, 848.6), (736.6, 842)), 5), 3, 1.5, u+4, 1.2)
        steel(g, vloei(z((722, 806), (712, 799), (705, 794), (708, 788)), 4), 2.6, 1.4, u+4, 1.2); [bloemblad(g, X(716+5.6*i), 803+7.6*i, 14, 5.6, s*(48+5*i), 2.6, u+4, .7) for i in range(4)]
        # ovaal schild met een masker, aan het rolwerk gehaakt
        O = lambda a, b: Polygon([(X(665)+a*math.cos(math.radians(d)), 775-b*math.sin(math.radians(d))) for d in range(0, 360, 12)]); g.vlak(O(17.4, 36), u, 22); g.vlak(O(17.4, 36).difference(O(13, 31.6)), u+3, 24); g.vlak(Polygon(z((651, 763.6), (640, 764), (634, 769), (634, 779), (640, 784), (651, 784.4))), u+1, 22); g.vlak(Polygon(z((681, 764), (700, 758.6), (700, 790), (681, 784.4))), u-1, 20); krul(g, X(690), 774, 6, s, 180 if s > 0 else 0, 1.1, .26, None, u+1)
        kop(g, X(665), 768, 25, u+1, 'krul', baard=.8); [steel(g, z((665+d, 782), (665+d*.7, 797-abs(d)*.4)), 1.6, 1, u+1, 1.4) for d in (-7, -3.6, 0, 3.6, 7)]
    V = [Polygon(vloei([(566, 866), (563, 845), (572, 822), (590, 812), (606, 822), (634, 812), (660, 818), (690, 812), (712, 834), (735, 852), (736, 866)], 4)), Polygon(vloei([(842, 866), (846, 850), (866, 834), (890, 812), (920, 818), (946, 808), (974, 822), (992, 810), (1008, 826), (1014, 848), (1012, 866)], 4))]
    for i, v in enumerate(V): hoop(g, v.buffer(0).intersection(box(0, 0, 2e3, 866.8)), 150, 5.2, 2, 3+i)
    for x, y, r in ((650, 846, 9), (694, 850, 8), (872, 842, 9), (890, 854, 8), (934, 852, 7.6)): bol(g, x, y, r, r*.9, hoog=r*1.4, uit=5)
    putto(g, dict(kop=(614, 773), h=24, uit=9, romp=(621, 806, 12.4, 34, 6), leden=[([(631, 796), (646, 808), (663, 822)], 4.6, 3), ([(611, 796), (604, 810), (606, 822)], 4.6, 3), ([(616, 824), (612, 840), (622, 852), (621, 864)], 7.4, 3.6), ([(627, 824), (641, 834), (640, 850), (637, 864)], 7.4, 3.6)])); vleugel(g, 607, 797, 30, 13, -1, 6, -8, rijen=2)
    putto(g, dict(kop=(964, 771), h=24, uit=9, romp=(957, 804, 13, 36, -8), leden=[([(947, 792), (936, 784), (924, 778)], 4.6, 3), ([(969, 794), (978, 812), (962, 828)], 4.6, 3), ([(951, 824), (934, 834), (918, 848), (906, 861)], 7.6, 3.6), ([(962, 826), (966, 842), (962, 852), (971, 864)], 7.6, 3.6)])); vleugel(g, 972, 797, 30, 13, 1, 6, 8, rijen=2)


def fries_4(g, c, u):
    T = box(c-30, 922, c+30, 946.4); g.vlak((c-111, 910, c+111, 961.6), u, 2); h_ = [(0, 909.6), (4, 912), (12, 914.8), (30, 914.8), (37, 912.8), (41, 917), (49, 921.4), (52, 926), (42, 929), (42, 940), (52, 944), (45, 946.4), (38, 953.4), (35, 954), (35, 958), (24, 958), (22, 954), (17, 954), (14, 958), (7, 958), (4, 955), (0, 954)]; kr = [(c+a, y) for a, y in h_]+[(c-a, y) for a, y in h_[:0:-1]]
    K_ = Polygon(kr).buffer(1.6).buffer(-1.6); g.vlak(K_, u+2, 4, N, [T.buffer(4)]); g.vlak(K_.difference(K_.buffer(-2)), u+3.6, 4); g.vlak(T.buffer(4.2, join_style=2), u+1, 4); rand_(g, T.buffer(3.4, join_style=2).bounds, 'r1+3 h2.4-2 r.8-.6', u+1, 1)
    for s in (1, -1):
        X = lambda a: c+s*a; z = lambda *q: [(X(a), y) for a, y in q]
        def dier():                                                                                                         # zeewezen met een ringstaart dat het tablet vasthoudt
            steel(g, vloei(z((104, 941), (109, 945.6), (117, 945.4), (124.6, 939), (126, 931), (121.6, 923.4), (113, 921.4), (104.6, 925), (98.4, 934), (92, 941.6), (83, 945)), 5), 1.6, 4, u, 1.3); [bol(g, X(115.4), 934.6, r_, r_*.9, hoog=r_*1.2, uit=u) for r_ in (4.6, 2.4)]
            bol(g, X(72), 938, 11.4, 7.6, 8.6, s*-24, 9, u+1); steel(g, vloei(z((66, 938), (58, 930), (54, 921)), 4), 6.4, 4.8, u+1, 1.4); kop(g, X(55), 915, 10, u+4, 'krul'); steel(g, vloei(z((56, 922), (50, 926), (43, 919)), 4), 1.9, 1.2, u+6, 1.4); steel(g, vloei(z((60, 934), (53, 941), (46, 942)), 4), 2.2, 1.4, u+5, 1.4)
            for a, y, l, h in ((57, 946, 11, 150), (53, 947, 12, 176), (50, 945, 10, -158)): bloemblad(g, X(a), y, l, 4.4, s*h, 2.4, u+1, .7)
        g.samen(dier); vleugel(g, X(60), 921, 24, 11, s, u+3, 20 if s > 0 else -20, rijen=2); krul(g, X(85), 933, 5, s, 0 if s > 0 else 180, 1.4, .3, z((78, 940)), u+1)
        for k in range(4): steel(g, vloei(z((62, 947+1.6*k), (74, 953+1.8*k), (86, 955.6+1.4*k), (98, 950.6+2.2*k), (110, 949+2.6*k), (125, 953.6+1.7*k)), 4), 1.1, .9, u, 1.4)
        [bloemblad(g, X(100+5.4*i), 916.6-(i % 2), 10, 5, s*(-70+30*i), 2.2, u, .7) for i in range(5)]


def fig_4(g):
    # de hele poort staat naar voren: anders valt de kroon in de schaduw van de treden van fig. 2
    c = 789.5; n_ = len(g.b.d)
    for s in (1, -1):
        a, b = sorted((c+s*118.5, c+s*212)); g.vlak((a, 998, b, 1486), 0, 30); a, b = sorted((c+s*212, c+s*228)); g.vlak((a, 998, b, 1486), -6, 24); a, b = sorted((c+s*177, c+s*228)); g.vlak((a, 909, b, 998.4), -6, 24)
        for y in (909.6, 962): voeglijn(g, (min(c+s*177.6, c+s*228), y), (max(c+s*177.6, c+s*228), y), -6, .8)
        herme(g, c+s*153.4, 14, s < 0)
    for a, b, u, d in ((-177.5, 177.5, 6, 30), (-177.5, -130.5, 36, 8), (130.5, 177.5, 36, 8)): g.vlak((c+a, 867.4, c+b, 998.6), u, d); kap_(g, c+a, c+b, 998.6, A4, u, d); kap_(g, c+a, c+b, 909.4, K4, u, d)
    dieper(g, 1.5, lambda: fries_4(g, c, 6), 6)
    for s in (1, -1):
        x = c+s*154; P = (x-18, 913.6, x+18, 957.6); rand_(g, P, 'r1.2+1 h1.4-.6 r.6-.4', 36, 1); kop(g, x, 934, 13, 36, 'krul', baard=.5); [krul(g, x+k*9.6, 931, 6, k, 180 if k > 0 else 0, 1.6, .24, [(x+k*2, 945), (x+k*5, 940)], 36) for k in (1, -1)]; [bloemblad(g, x+k*3, y, 13, 5, a, 2.4, 36, .7) for k in (1, -1) for y, a in ((926, k*38), (946, k*118), (948, k*158))]; [bol(g, x+k*11, 952, 2, 2, hoog=3, uit=36) for k in (1, -1)]
    cartouche_4(g, c); g.vlak((c-194.6, 1471, c+194.6, 1486.4), 62, 90); g.vlak((560, 1486, 1019, 1490), 74, 104)
    fig_7(g); vooruit(g, n_, 55)


def fig_7(g):
    # 7: deuromlijsting met gegroefde pilasters, een fries met consoles en een spits fronton, los in de poort van fig. 4.
    c = 789.5; u = -30; J = (1141, 1168.8, 1180, 1199.6, 1221, 1230.4, 1243, 1264.6, 1286.4, 1308, 1330.4, 1353.4, 1387.6)
    for s in (1, -1):
        a, b = sorted((c+s*61, c+s*85.6)); g.vlak((a, 1132, b, 1400), u-4, 10); [voeglijn(g, (a, y), (b, y), u-4, .7) for y in J if y not in (1180, 1230.4)]
        X = lambda p, q: sorted((c+s*p, c+s*q)); x = c+s*57.6; a, b = X(40, 66); g.vlak((a, 1233, b, 1400), u, 12)
        g.vlak((x-7, 1240, x+7, 1336), u+5, 12); [g.vlak((x-7+14*i/4-.9+.9*(i == 0)*1-.9*(i == 4)*1, 1243, x-7+14*i/4+.9+.9*(i == 0)*1-.9*(i == 4)*1, 1333), u+6.4, 2) for i in range(5)]; kap_(g, x-7, x+7, 1241.6, 'r1.4+1 r3 r1+.8 k2.4+2 r1+.6 r2.6+.4', u+5, 12); kap_(g, x-7, x+7, 1352.6, 'r5.4+4.4 r1-.8 t4.4+.8 r1-.8 z3-2 r1-.8', u+5, 12)
        a, b = X(41.4, 48.4); g.vlak((a, 1234, b, 1353), u+2, 12); steel(g, [(c+s*45, 1236), (c+s*45, 1352)], 2.8, 2.8, u+1, 1.2); [bol(g, c+s*45, 1240+7*i, 3.4, 2.6, hoog=5, uit=u+1.6) for i in range(16)]
        a, b = X(49, 65); g.vlak((a, 1352, b, 1400), u+10, 16); kap_(g, a, b, 1364, 'r1.4+1 h4+4 r1+.6 r3.4+2 r1.6+.6', u+10, 16); rand_(g, (a+2, 1366, b-2, 1384.6), 'r1+1 r.8-.6', u+10, 1); piramide(g, [(a+4, 1375.4), ((a+b)/2, 1368.6), (b-4, 1375.4), ((a+b)/2, 1382.2)], u+10, 3); kap_(g, a, b, 1399.6, 'r6+7 z4-5 r1-1', u+10, 16)
        # krulconsole in de hoek van de opening
        krul(g, c+s*31, 1243, 7, -s, 90, 1.4, .24, [(c+s*40, 1236)], u); steel(g, vloei([(c+s*40, 1258), (c+s*34, 1254), (c+s*31, 1250)], 4), 1.6, 1.4, u, 1.4); g.vlak(Polygon(vloei([(c+s*41, 1233), (c+s*25, 1233), (c+s*24, 1246), (c+s*32, 1251), (c+s*41, 1260)], 4)).buffer(0), u-2, 10)
    g.vlak((c-65.6, 1166, c+65.6, 1238), u, 12); kap_(g, c-65.6, c+65.6, 1237, 'r5+0 r1+1 r4.6+0 r1+1 r2.4+1.4 r1.6+.6', u, 12); [bol(g, c-66+4.13*i, 1228.8, 1.7, 1.9, hoog=2.2, uit=u+2) for i in range(33)]
    for s in (1, -1): a, b = sorted((c+s*48, c+s*65.6)); g.vlak((a, 1181, b, 1222.4), u+2.4, 12); a, b = sorted((c+s*39, c+s*50)); g.vlak((a, 1152, b, 1168), u+6, 12); krul(g, c+s*44.5, 1160, 4.4, s, 90, 1.4, .26, None, u+6); krul(g, c+s*55, 1161, 5, -s, 90, 1.5, .26, [(c+s*49, 1153)], u); g.vlak(Polygon([(c+s*49, 1153), (c+s*56, 1155), (c+s*61, 1167), (c+s*49, 1167)]), u-1, 10)
    kap_(g, c-65.6, c+65.6, 1183, 'r1.4+1 h3+2.6 r1+.6 r4+3.4 r.8+.6 z3.4+2.4 r1.6+.6', u+2.4, 12); g.vlak((c-50, 1141, c+50, 1168), u+1, 12); [slinger(g, c-37+18.6*i, 1155, c-37+18.6*(i+1)-1, 1155, 6, 4, u+1) for i in range(4)]
    kap_(g, c-50.6, c+50.6, 1152.6, 'r1.4+1 h3+3 r1+.6 r3+3.4 r.8+.4 r1.4+.6', u+1, 12); g.geveltop(c-61.4, c+61.4, 1142, 1097.4, 'r1+1 h2+1.8 r3.4+3.4', 'r.8+.6 z2.4+2 r1.4+.6', u+1, u+2, diep=12)
    [bol(g, c+s*(4+5.2*i), 1104.4+(4+5.2*i)*.726, 1.6, 1.6, hoog=2.4, uit=u+2.4) for i in range(9) for s in (1, -1)]
    g.vlak((c-40.4, 1388, c+40.4, 1400), u, 12); g.vlak((c-72.6, 1399.4, c+72.6, 1413.4), u+26, 40); g.vlak((c-89, 1413, c+86, 1416), u+36, 50)


@blad('052L', 'Poorten en poortdeuren uit de renaissance: portalen met zuilen, beelden en hermen, met doorsneden en een plattegrond', (16, 6), 1508)
def _(b, H):
    g = Gevel(b, H)
    for f, d in ((fig_1, 1.1), (fig_2, 1.2), (sectie_2, 1), (fig_3, 1.1), (fig_4, 1.1)): dieper(g, d, lambda: f(g))
