"""Gugel, plaat IV.53: wachthuisje en paviljoen. Het houten wachthuisje van de lange zijde, half van voren en half in doorsnede, met de plattegrond en de dakvoet, en een paviljoen met een koepel.

Het wachthuisje is een keer getekend, in de hoogtematen van fig. 1: x = 0 is de lengteas, diepte 0 het hart van de opbouw en naar voren ligt de vijfkante uitbouw.
Alleen de linkerhelft is getekend; de rechterhelft is het spiegelbeeld. In fig. 2 staat links de hele linkerhelft en rechts het achterste deel vanaf de snede door het hart.
"""
from i_161_tuinhuis import *
from i_31_balustraden import gedraaid
from i_54_kandelaren import om_54
from i_139_balkprofielen import facet
from i_156_veranda import lijst_v, zet_neer, neer, rondje, stang, keper_, spie

B_191 = '225L'
MUUR, ACHTER, VOOR_, UIT_ = 168., -305., 167., 264.                          # halve breedte, achterwand, voorwand en voorkant van de uitbouw
HART = 548.                                                                  # het hart van de opbouw in fig. 1
ONEIND = box(-9e3, -9e3, 9e3, 9e3)


def spiegel(M): return [-M[0], *M[1:4], -M[4], *M[5:8], -M[8], *M[9:]]


def zet_op(h, K):
    """Een tekenhulp die alles afsnijdt op het vlak K: doe(vorm, voor, achter, materiaal, gaten)."""
    def doe(v, u0, u1, mat=HOUT, gaten=()):
        q = h.vorm(v).intersection(K)
        if not q.is_empty and q.area > .2: bk(h, q, u0, u1, mat, gaten)
    return doe


def ringvlak(x, y, r1, r0, n=10): return rondje(x, y, r1, n).difference(rondje(x, y, r0, n))


# ---- De wanden, in de maten van fig. 1 ----
def stijl_191(b, x0, x1, y0=600, y1=786): b((x0, y0, x1, y1), 2.4, -5); b((x0+1.4, y0+4, x1-1.4, 738), 3.2, 2.3)


def delen_191(b, a, e, y0=750.4, y1=783.2, n=6):
    """Liggende delen in het vak onder de vensterbank."""
    s = (y1-y0)/n
    for i in range(n): b((a, y0+i*s+.45, e, y0+(i+1)*s-.45), -.6, -4); b((a, y0+(i+1)*s-1.7, e, y0+(i+1)*s-.45), .4, -.7)


def pilaster_191(b, x0, x1, y0=600., stijlen=5.):
    """Een smal wandvak: twee stijlen met staande delen ertussen en liggende delen onder de vensterbank."""
    for a in (x0, x1-stijlen): stijl_191(b, a, a+stijlen, y0)
    a, e = x0+stijlen, x1-stijlen; n = max(2, round((e-a)/7.6)); w = (e-a)/n
    b((a, y0, e, 786), -3.4, -6)
    for i in range(n): b((a+i*w+.35, y0, a+(i+1)*w-.35, 741), -.6, -3.5); b((a+i*w+w/2-1.1, y0+3, a+i*w+w/2+1.1, 738), .5, -.7, NOTEN)
    delen_191(b, a, e)


def rondvenster(b, x0, x1):
    """Een venster met een rond bovenlicht: de cirkel met zijn lijst, het zaagwerk eronder, een kalf en het onderraam."""
    c, r = (x0+x1)/2, min((x1-x0)/2-.6, 17.6); y = 604.6+r; b((x0, 600, x1, 651), -2, -6, HOUT, [rondje(c, y, r-3, 10), *[Polygon([(c+s*3, 646.4), (c+s*8, 641.6), (c+s*(r-3), 642), (c+s*(r-2), 648.6), (c+s*4, 648.8)]) for s in (1, -1)]])
    b(ringvlak(c, y, r, r-2), .6, -4); b(ringvlak(c, y, r-2, r-4), -1, -5); b(rondje(c, y, r-2.8, 10), -4.4, -5.4, GLAS); b((x0+1, 640, x1-1, 650), -5, -5.8, NOTEN)
    b(ringvlak(c, y, r*.44, r*.34), -3.6, -5, LOOD); [b(LineString([(c+r*.42*math.cos(t), y+r*.42*math.sin(t)), (c+(r-3)*math.cos(t), y+(r-3)*math.sin(t))]).buffer(.5, cap_style=2), -3.6, -5, LOOD) for t in (math.pi/3*i+.3 for i in range(6))]
    b((x0, 650.6, x1, 659), .6, -6); b((x0, 652.4, x1, 654), 2.2, .5); b((x0, 656.4, x1, 658.2), 2.2, .5)
    b((x0, 659, x1, 741), -1.4, -6, HOUT, [box(x0+3, 662, x1-3, 738)]); b((x0+2.6, 661.6, x1-2.6, 738.4), -4, -5, GLAS)


def zuiltje(h, x, u=1.4, y0=600.2, y1=741, r=3.):
    """Een rank half vrijstaand zuiltje met ringen tussen twee vensters."""
    gedraaid(h, x, u, [(r+.8, y0), (r+.8, y0+3), (r, y0+5), (r, y0+17), (r+1.6, y0+19), (r+1.6, y0+22), (r, y0+24), (r, y0+32), (r+1.4, y0+34), (r+1.4, y0+40), (r*.8, y0+42), (r*.8, 686), (r+1, 688), (r+1, 690), (r*.8, 692), (r*.8, 697), (r+1, 699), (r+1, 701), (r*.8, 703),
                      (r, 730), (r+1.2, 733), (r+1.2, y1)], mat=HOUT)


def fries_191(b, x0, x1, X, y0=566.):
    """Het fries met de ronde gaten, tussen een regel en de lijst boven de vensters."""
    b((x0, y0, x1, 597), -.4, -5, HOUT, [rondje(x, 582, 8, 8) for x in X]); b((x0, y0, x1, 597), -3.4, -5, NOTEN); [b(ringvlak(x, 582, 10, 8, 8), 1.2, -.5) for x in X]


LIJSTEN = [[(3, 588.6), (5, 590), (5, 592), (3, 593), (2.6, 596), (5, 597), (5, 599.4), (3, 600.4)], [(3, 741), (7, 742), (8, 743.4), (8, 746), (5, 748), (3, 750.2)], [(3, 783), (5, 784), (5, 786), (3, 786.6)]]
SOKKEL = [(4, 786.4), (8, 787.4), (8, 790.4), (6.4, 791), (6.4, 800)]


def lijsten_(h, x0, x1, L=LIJSTEN, voet=1):
    """De doorgaande lijsten en de stenen plint van x0 tot x1."""
    for P in L: stang(h, x0, x1, [*P, (-1, P[-1][1]), (-1, P[0][1])])
    if voet: stang(h, x0, x1, [*SOKKEL, (-4, 800), (-4, 786.4)], mat=N)


def zijwand(h, K):
    """De lange wand: rechts de drie vensterpartijen van de zaal, links onder het lage dak een nis met twee vensters."""
    b = zet_op(h, K); E = [(418, 452), (646, 680)]; Z = [(490, 523.4), (530.6, 564.4), (571.4, 605)]; x1 = min(717, K.bounds[2])
    dak_y = lambda x: 497+.41*(abs(x-HART)-104)+5                                # de onderkant van het dakvlak
    b(Polygon([(381, 527), (714, 527), (714, 566), (381, 566)]), -.6, -5)
    fries_191(b, 381, 714, [399, 434.6, 470, 503, 533, 563, 592, 626, 662.6, 697])
    for a, e in ((381, 418), (452, 488), (607, 646), (680, 714)): pilaster_191(b, a, e)
    for a, e in (*E, (488, 607)): delen_191(b, a, e); b((a, 750, e, 786), -3.4, -6)
    for x in (526.6, 568): b((x-2.6, 750, x+2.6, 786), 2.4, -5)
    for a, e in (*E, *Z): rondvenster(b, a, e)
    for a, e in ((488, 490.2), (523.2, 530.8), (564.2, 571.6), (604.8, 607)): b((a, 600, e, 741), -2.4, -6)
    for x in (527, 568): K.contains(Point(x, 700)) and zuiltje(h, x)
    # het lage deel: staande delen in de punt, een getoogd raamwerk en daarachter de wand van de nis
    punt = Polygon([(243, dak_y(243)), (381, dak_y(381)), (381, 597), (243, 597)]); n = 20; w = 138/n
    for i in range(n):
        x = 243+i*w; b(unary_union([punt.intersection(box(x+.3, 0, x+w-.3, 595)), box(x+.3, 590, x+w-.3, 597), rondje(x+w/2, 597, w/2-.3, 4)]), 3.4, 1)
        if i % 2: b((x-.8, dak_y(x)+1, x+.8, 593), 4.2, 3.3)
    b(punt, 1.05, -5); boog = unary_union([box(251, 645, 379, 742), box(296, 600.6, 334, 650), rondje(296, 645.6, 45, 12), rondje(334, 645.6, 45, 12)]); b((243, 597, 381, 742), 1.2, -4, HOUT, [boog]); b(boog.buffer(2).difference(boog).intersection(box(243, 597, 381, 742)), 2.2, 1.1)
    b((243, 597, 249.6, 786), 2.6, -5); W = [(277, 316), (322, 361)]
    b((243, 597, 381, 742), -9, -12, HOUT, [box(a, 600, e, 741) for a, e in W]); [b((x+.3, 600, x+6.5, 741), -7.6, -9.1) for x in [250+6.8*i for i in range(4)]+[361.4+6.8*i for i in range(3)]]
    diep = lambda v, u0, u1, mat=HOUT, gaten=(): b(v, u0-6.4, u1-6.4, mat, gaten)
    for a, e in W: rondvenster(diep, a, e)
    b((315.8, 600, 322.2, 741), -6, -12); b((378, 597, 385, 786), -3.9, -12); b((249, 741, 381, 746), 1, -12); delen_191(b, 249, 381); b((243, 750, 381, 786), -3.4, -6)
    for x in (270, 311, 354, 378): b((x, 750, x+5, 786), 1.6, -4)
    lijsten_(h, 239, 381, LIJSTEN[1:], 0); lijsten_(h, 381, x1, voet=0); lijsten_(h, 237, min(720, K.bounds[2]), ())


def korte_wand(h, L, doe, K=ONEIND, X=()):
    """Een wandvak van de uitbouw of de voorkant met het fries, de lijsten en de plint; `doe` vult het vak."""
    b = zet_op(h, K); b((0, 527, L, 566), -.6, -5); fries_191(b, 0, L, X); doe(b, h); lijsten_(h, max(0, K.bounds[0]), min(L, K.bounds[2]))


def deurvak(b, h, c, K):
    """De deur in het midden: een halfrond bovenlicht, en eronder twee glasdeuren met zuiltjes en zijlichten; c is de as."""
    boog = lambda r: rondje(c, 627, r, 12).intersection(box(c-99, 0, c+99, 627))
    b((c-36, 600, c+36, 627), -1, -6, HOUT, [boog(22)]); b(boog(24.4).difference(boog(21.4)), 1.4, -4); b(boog(17).difference(boog(14.8)), -2.4, -5); b(boog(22), -4.4, -5.4, GLAS); b(boog(6), -2, -5)
    [b(LineString([(c+5*math.cos(t), 627-5*math.sin(t)), (c+22*math.cos(t), 627-22*math.sin(t))]).buffer(.7, cap_style=2), -2.6, -5) for t in (math.pi*i/6 for i in range(1, 6))]
    for s in (1, -1): b(Polygon([(c+s*34, 602), (c+s*22, 602), (c+s*28, 611), (c+s*31, 621), (c+s*34, 621)]), .2, -2, NOTEN); b(rondje(c+s*30.4, 606.6, 3), 1.6, -.5)
    b((c-37, 627, c+37, 636), 1, -6); b((c-37, 628.4, c+37, 630.4), 3, .9); b((c-37, 633, c+37, 635), 3, .9)
    ram = [*[unary_union([rondje(c+s*10, 647, 7.6, 8), box(c+s*10-7.6, 647, c+s*10+7.6, 741)]) for s in (1, -1)], *[box(c+s*30-5.4, 641, c+s*30+5.4, 741) for s in (1, -1)]]
    b((c-37, 636, c+37, 787), -1.6, -6, HOUT, ram); b((c-36, 638, c+36, 742), -4, -5, GLAS); b((c-.5, 636, c+.5, 787), -.9, -2, NOTEN)
    for s in (1, -1):
        b((c+s*30-6, 645.6, c+s*30+6, 648), -1, -5); b((c+s*10-8, 655, c+s*10+8, 657), -2, -5); K.contains(Point(c+s*20.4, 700)) and zuiltje(h, c+s*20.4, 0, 637, 746, 2)
        for x in (c+s*6, c+s*14, c+s*30): b((x-2.6, 757, x+2.6, 780), -.4, -2); b((x-1.2, 759, x+1.2, 778), .5, -.5, NOTEN)
        for x0, x1 in ((c+s*10-8.6, c+s*10+8.6), (c+s*30-6, c+s*30+6)): b((x0, 750.4, x1, 754), .2, -2); b((x0, 782.6, x1, 786), .2, -2)


def binnenwand(h, K):
    """De wand tussen de zaal en de achterkamers, gezien vanuit de zaal: fig. 2b."""
    c = 168.; b = zet_op(h, K); X = lambda a: c-a                                 # a is de afstand tot de as
    b((0, 516, c, 564), -2, -6, HOUT); vakken = [(X(e), X(a)) for a, e in ((39, 64), (68, 93), (111, 135), (139, 164))]
    for y0, y1, u in ((520, 526.6, 3), (533, 537.4, 4), (563, 567.4, 4)): b((0, y0, c, y1), u, -3)
    for x0, x1 in vakken: b(unary_union([LineString([(x0, 538), (x1, 563)]).buffer(1.6, cap_style=2), LineString([(x0, 563), (x1, 538)]).buffer(1.6, cap_style=2)]).intersection(box(x0, 537.4, x1, 563)), 1.4, -2.1); b((x0-3.4, 537.4, x0-.2, 563), 2.4, -3); b((x1+.2, 537.4, x1+3.4, 563), 2.4, -3)
    b(unary_union([LineString([(X(0), 551), (X(36), 539)]).buffer(1.6), LineString([(X(0), 551), (X(36), 562)]).buffer(1.6)]), 1.4, -2.1)
    fries_191(b, 0, c, [X(a) for a in (9.4, 28, 53, 80, 101, 122, 150)]); deurvak(b, h, c, K)
    for a, e in ((37, 71), (131, 168)): pilaster_191(b, X(e), X(a))
    m, p, r = X(101), X(131), X(71); b((p, 600, r, 622), -1.4, -6); [b((p+.3+i*6, 600, p+5.7+i*6, 622), -.2, -1.5) for i in range(10)]; b((p, 622, r, 634), .6, -6); b((p, 624, r, 626.4), 3, .5); b((p, 629.4, r, 632), 3, .5)
    glas = unary_union([box(m-19, 654, m+19, 741), *[unary_union([rondje(m+s*10, 647, 8.4, 8), box(m+s*10-8.4, 647, m+s*10+8.4, 652)]) for s in (1, -1)]]); b((p, 634, r, 787), -1.4, -6, HOUT, [glas]); b(glas.buffer(1), -4, -5, GLAS); b((m-20, 651, m+20, 654), .4, -5)
    for s in (1, -1): K.contains(Point(m+s*22, 700)) and zuiltje(h, m+s*22, 0, 650, 744, 2.); b((m+s*13-1.6, 757, m+s*13+1.6, 780), .4, -2)
    for x in (m-6.4, m, m+6.4): b((x-1.6, 757, x+1.6, 780), .4, -2)
    for y in (752, 782): b((m-20, y, m+20, y+2.6), 1, -2)
    lijsten_(h, max(0, K.bounds[0]), c, voet=0)


# ---- De daken ----
NOK_1, RAND, GOOT = 497., 238., 548.                                          # top van het hoofddak, halve breedte op de dakvoet, hoogte van de goot
LEI_ = (9.4, 7.4)


def draakje(q, x, u, hoek, k=.8):
    """De uitgezaagde drakenkop op de hoek van een goot, in het staande vlak onder `hoek` (0 is voor, -90 links)."""
    D_ = [schaal_(schuif_(d, -880, 0), k, k, origin=(0, 549)) for d in lijnwerk(B_191, 'draak', (877, 525, 912, 565), dik=.2, klein=2)]
    straal(q, x, lambda h: [bk(h, d, 1.5, -1.5, HOUT) for d in D_], (hoek,), u)


def kepers(q, p, r, helling, diep, X, y=GOOT, hoek=(9, 9)):
    """Kepers onder het overstek langs de goot van p naar r (van links naar rechts, van buiten gezien); `hoek` zegt hoe snel ze naar het linker- en rechtereind korter worden, tot aan de hoekkeper."""
    def doe(h, L):
        for x in X(L): d = min(diep, x*hoek[0]-6, (L-x)*hoek[1]-6); d > 8 and keper_(h, x, [(3, y+4-3*helling), (d, y+4-helling*d), (d, y+9.4-helling*d), (3, y+8.4-3*helling)], 4.4)
    wandvlak(q, p, r, doe)


def hoofddak(q, D):
    """Het schilddak om de opbouw, met het lage dakdeel achter en het dak van de uitbouw voor."""
    r, a, E = RAND, 104., -348.; dak_ = lambda *P: dakschild(q, P, *LEI_, LEI, 'recht', 2.4, beschot=HOUT); k = (GOOT-NOK_1)/(r-a); ye = NOK_1+k*(-E-a)
    dak_((-a, -a, NOK_1), (-a, 0 if D else a, NOK_1), (-r, 0 if D else r, GOOT), (-r, -r, GOOT)); dak_((-a, -a, NOK_1), (0, -a, NOK_1), (0, E, ye), (-r, E, ye), (-r, -r, GOOT))
    kepers(q, (-r, -r), (-r, r), k, 74, lambda L: [x for x in range(12, int(L), 24) if not D or x < 236], hoek=(1, 1)); kepers(q, (0, E), (-r, E), k, 48, lambda L: range(12, int(L), 24), ye)
    goot_ = [(3, GOOT-3.4), (5, GOOT-2), (5, GOOT+1), (3, GOOT+2), (3, GOOT+4.4), (0, GOOT+5)]; weg = [(-r, 0), (-r, -r)] if D else [(0, 334), (-99, 334), (-210, 238), (-r, 238), (-r, -r)]
    lijst_v(q, weg, goot_, HOUT, 3); lijst_v(q, [(-r, E), (0, E)], [(v, z-GOOT+ye) for v, z in goot_], HOUT, 3); stok(q, (-a, -a, NOK_1), (-r, -r, GOOT-1), 1.8, mat=LOOD); draakje(q, -r, -r, -128)
    wandvlak(q, (-r, -HART), (-r, 0), lambda h, L: [bk(h, [(HART+E, ye+d0), (HART-r, GOOT+d0), (HART-r, GOOT+d1), (HART+E, ye+d1)], u, -2) for d0, d1, u in ((-2.6, 2, 3.4), (2, 9, 2), (9, 12, 3))])      # de windveer van het lage deel
    if D: return
    dak_((-a, a, NOK_1), (-r, r, GOOT), (-210, 238, GOOT), (0, a, NOK_1)); dak_((0, a, NOK_1), (0, 204, NOK_1), (-210, 238, GOOT)); dak_((0, 204, NOK_1), (-210, 238, GOOT), (-99, 334, GOOT)); dak_((0, 204, NOK_1), (-99, 334, GOOT), (0, 334, GOOT))
    for A, B_, d in (((-a, a, NOK_1), (-r, r, GOOT-1), 1.8), ((0, 204, NOK_1), (-210, 238, GOOT-1), 1.6), ((0, 204, NOK_1), (-99, 334, GOOT-1), 1.6), ((0, a, NOK_1), (0, 204, NOK_1), 2.4)): stok(q, A, B_, d, mat=LOOD)
    kepers(q, (-210, 238), (-99, 334), .313, 74, lambda L: range(16, int(L), 23), hoek=(1.1, 3)); kepers(q, (-99, 334), (0, 334), .392, 74, lambda L: range(12, int(L), 24), hoek=(1.2, 9))
    for x, u, w in ((-r, r, -45), (-210, 238, -68), (-99, 334, -20)): draakje(q, x, u, w)
    kam = [schuif_(d, -HART, 0) for d in lijnwerk(B_191, 'kam2', (651, 477, 740, 497.4), dik=.12, klein=2)]; straal(q, 0, lambda h: [bk(h, d, 0, -.7, STAAL) for d in kam], (0,))


# ---- De opbouw met het kruisdak ----
NOK_2, STEIL, TOP_U = 345., 1.6, 118.


def arm(q):
    """De linkerhelft van een arm van het kruisdak: de topgevel met het ronde venster, de windveer, het kapje en het dakvlak tot de kil."""
    K = box(-200, 0, 0, 999); b = zet_op(q, K); y = lambda x: NOK_2+STEIL*abs(x); v = 72.
    dakschild(q, [(0, 0, NOK_2), (0, TOP_U, NOK_2), (-v, TOP_U, y(v)), (-v, v, y(v))], 7.4, 6., LEI, 'recht', 2., beschot=HOUT)
    kam = [schuif_(d, -HART-.2, 0) for d in lijnwerk(B_191, 'kam', (572, 334.6, 664, 347.4), dik=.12, klein=2)]; straal(q, 0, lambda h: ([bk(h, d, .6, 0, STAAL) for d in kam], bk(h, (0, 344, TOP_U+1, 347), 2, 0, LOOD)), (0,))
    # de betimmerde topgevel met het ronde venster
    gevel_ = Polygon([(0, NOK_2+4), (-v, y(v)), (-v-1, 462), (0, 462)]); rond_ = rondje(0, 420, 26, 14)
    for i in range(12): b(gevel_.intersection(box(-6.4*(i+1)+.3, 0, -6.4*i-.3, 999)).difference(rond_), 95, 92)
    b(gevel_, 92.6, 90, HOUT, [rond_]); b(ringvlak(0, 420, 28, 24, 14), 97.4, 90); b(rond_, 92, 91, GLAS); b(ringvlak(0, 420, 15.6, 13.4, 12), 94, 91, LOOD); b(ringvlak(0, 420, 6.4, 4.6, 8), 94, 91, LOOD)
    for i in range(8): t = math.pi*(i+.5)/4; b(LineString([(6*math.cos(t), 420+6*math.sin(t)), (24.4*math.cos(t), 420+24.4*math.sin(t))]).buffer(.7, cap_style=2), 93.8, 91, LOOD)
    # het spantwerk in het vlak van de windveer: ring, windveer, schoor, trekregel en een driepas in de hoek
    b(Polygon([(0, NOK_2-1), (-76, y(76)-1), (-76, y(76)+9.6), (-74, y(76)+9.6), (0, NOK_2+11)]), 119, 114); b(Polygon([(0, NOK_2-1), (-76, y(76)-1), (-76, y(76)+3), (0, NOK_2+3.4)]), 120.6, 113)
    b(ringvlak(0, 420, 33, 28, 16), 118, 114.4); b(ringvlak(0, 420, 31.4, 29.6, 16), 119, 117.9); b(Polygon([(-45.6, 421), (-41, 418), (-13, 464), (-17.6, 466.6)]).difference(rondje(0, 420, 28, 16)), 118.6, 114)
    drie = unary_union([rondje(-43, 444, 4.4), rondje(-48.4, 452.4, 4.4), rondje(-37.6, 452.4, 4.4), rondje(-43, 450, 3)]); b(Polygon([(-43, 427), (-66, 461), (-21, 461)]), 117, 115, HOUT, [drie]); b(drie.buffer(1.3).difference(drie), 118, 116.9)
    b((-120, 455, 0, 461), 119.4, 112); b((-120, 455.6, 0, 457.6), 121, 119.3); [gedraaid(q, x, 117, [(.4, 462), (2.6, 464), (3, 467), (2, 470), (.3, 471.4)], mat=HOUT) for x in (-74, -15.4)]
    # het vooruitstekende kapje met zijn schoor
    for P in ([(0, 118, NOK_2-1), (-21.4, 154, 378), (0, 154, 378)], [(0, 118, NOK_2-1), (-21.4, 118, 378), (-21.4, 154, 378)]): dakschild(q, P, 6, 5.4, LEI, 'recht', 1.6, beschot=HOUT)
    b((-22, 378, 0, 382), 155, 95); straal(q, 0, lambda h: bk(h, [(150, 382), (154.6, 382), (121, 421), (118, 417)], 2.2, 0, HOUT), (0,)); b((-2.4, 382, 0, 455), 119.6, 113)
    for a in (25, 47, 67): b((-a, y(a)+3.4, -a+5, y(a)+8.6), 117, a+.5)              # de gordingen


def lantaarnwand(b, X):
    """De lage wand van de opbouw met een rij paneeltjes."""
    ruit = lambda x, w, z: Polygon([(x, 472.4-z), (x+w, 472.4), (x, 472.4+z), (x-w, 472.4)])
    b((-97, 461, 97, 484), -1, -6, HOUT, [ruit(x, 7, 8.8) for x in X]); b((-97, 461, 97, 484), -4.6, -5.6, GLAS)
    for x in X: b(ruit(x, 8, 10).difference(ruit(x, 5.4, 6.8)), .4, -1.1); b(rondje(x, 472.4, 2.4), 0, -5, NOTEN)
    for x in [-94.6, *[(p+r)/2 for p, r in zip(X, X[1:])], 94.6]: b((x-2.4, 461, x+2.4, 484), 1, -5); b((x-.9, 463, x+.9, 482), 1.8, .9)


def piron_191(q, x, u):
    """De ijzeren lelie op het einde van een nok."""
    gedraaid(q, x, u, [(.3, 291), (.6, 294), (.8, 312), (2, 314), (2, 316), (1, 318), (1.4, 326), (3, 329), (3, 332), (1.6, 334), (1.4, 340), (2.6, 343), (2.6, 347)], mat=STAAL)
    straal(q, x, lambda h: steel(h, [(1, 332), (2.4, 325), (5, 320), (8, 316), (9.4, 315.6)], 1.3, .6, 0, 1, STAAL), (0, 90, 180, 270), u)


def opbouw(q, D):
    """De lage lantaarn met het kruisdak, de kapjes op de hoeken en de ijzeren toppen."""
    X = [-81, -54, -27, 0, 27, 54, 81]; links, r = box(-200, 0, 0, 999), 97
    for hoek, K in ((-90, links if D else ONEIND), (180, box(0, 0, 200, 999)))+(() if D else ((0, links),)): wanden(q, 0, r, lambda h: lantaarnwand(zet_op(h, K), X), (hoek,))
    weg = [(-r, 0), (-r, -r), (0, -r)] if D else [(0, r), (-r, r), (-r, -r), (0, -r)]
    for P in ([(1, 483), (5, 484.4), (6, 486), (6, 488), (4, 489.4), (4, 491), (8, 492.4), (9, 494), (9, 496.4), (5, 498)], [(1, 459), (3, 460), (3, 462.4), (1, 463)], [(0, 498), (0, 505)]): lijst_v(q, weg, P, HOUT, 5)
    M = [[0, 1, 0, 0, -1, 0, 0, 0, 0, 0, 1, 0], [1, 0, 0, 0, 0, -1, 0, 0, 0, 0, 1, 0]]    # de armen: links (achterste helft) en achter
    if not D: M += [[0, 1, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0], [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0]]
    zet_neer(q, q.H, M, arm)
    for u in (-94,) if D else (-94, 94):                                          # de kapjes op de hoeken
        vloer_47(q, box(-120, -u-25, -69, -u+25), 455.4, 459.6, 0, HOUT); romp(q, -94, 4, [(12, 437), (25.6, 455), (25.6, 457)], LOOD, u=u)
        romp(q, -94, 4, [(1, 417), (3, 419.4), (6.6, 427), (6.6, 429), (5, 429.6), (5, 433), (7, 434), (7, 437.4)], LOOD, u=u); gedraaid(q, -94, u, [(.3, 392), (.7, 396), (.9, 406), (2.2, 408), (2.2, 410), (.9, 412), (1.2, 418)], mat=STAAL)
        if D: vloer_47(q, box(-101, -u-4.4, -92, -u+4.4), 505, 552, 0, HOUT); gedraaid(q, -96.5, u, [(3, 552), (5, 554), (5, 557), (3, 560), (.4, 563)], mat=HOUT)
    for x, u in ((-117, 0), (0, -117)) if D else ((-117, 0), (0, -117), (0, 117)): piron_191(q, x, u)


def spits_191(q):
    """Het torentje in het midden: de vierkante voet, het schermdak, het blok met de rozetten en de spitse naald."""
    romp(q, 0, 4, [(21, 318), (22, 319), (22, 380)], HOUT)
    for P, d in (([(24, 318), (24, 321.6), (22, 323)], 5), ([(24, 336), (24, 338), (22, 340)], 5), ([(48, 337.4), (50, 338), (50, 340.6), (47.6, 341)], 6), ([(17, 310), (17, 312.6), (15, 313)], 4)): romp(q, 0, 4, P, HOUT, hol=d)
    leidak(q, 0, [(16, 16, 312), (49, 49, 337)], 6, 5, 'recht', LEI, onder=1.6); dakrib(q, 0, [(16, 16, 312), (49, 49, 337)], 1.2, LOOD)
    wanden(q, 0, 22, lambda h: [keper_(h, x, [(-1, 331), (-24, 339), (-24, 342), (-1, 346)], 3) for x in (-18, 0, 18)]); romp(q, 0, 4, [(15, 285), (15, 312.6)], HOUT)
    wanden(q, 0, 15, lambda h: (bk(h, (-15, 285, 15, 312), .8, 0, HOUT, [box(-11.4, 288.4, 11.4, 309)]), h.knop(0, 298.6, 9.6, [(0, 0), (0, 2), (1, 2.6), (2, 1), (3.6, .8), (4.6, 2), (5.6, 2), (6.4, 1), (9.6, 1.8)], 0, HOUT, .5)))
    leidak(q, 0, [(11, 11, 276), (25, 25, 285)], 5, 4.2, 'recht', LEI, onder=1.4); dakrib(q, 0, [(11, 11, 276), (25, 25, 285)], .9, LOOD); romp(q, 0, 4, [(24.4, 285.2), (25.6, 285.6), (25.6, 287.4), (14, 288.6)], HOUT)
    romp(q, 0, 4, [(5, 216), (5, 218), (6, 219), (11, 274), (12, 275), (12, 277.4)], LOOD); dakrib(q, 0, [(6, 6, 219), (11, 11, 274)], .7, LOOD)
    straal(q, 0, lambda h: (steel(h, [(9.4, 254), (9.6, 247), (12, 238), (14.6, 230), (16, 227.4)], 1.2, .5, 0, 1, STAAL), steel(h, [(9.6, 248), (9, 240), (7.4, 235)], .9, .5, 0, 1, STAAL)), (0, 90, 180, 270))
    gedraaid(q, 0, 0, [(.3, 118), (.6, 122), (.9, 139), (1.5, 140), (.9, 141), (1.1, 153), (4, 156), (5, 159), (4, 162), (1.4, 165), (1.2, 170), (2, 172), (3.6, 180), (3.6, 185), (1.6, 191), (1.2, 194), (3, 196), (3, 198), (1.8, 200), (4, 203), (7, 207), (7, 211), (4.6, 216), (4.6, 218)], mat=STAAL)
    straal(q, 0, lambda h: (steel(h, [(6, 211), (10, 212), (12, 208), (11, 203), (9, 201)], 1.1, .5, 0, 1, STAAL), steel(h, [(4, 161), (8, 162), (9.6, 159), (9, 155), (7.6, 153)], .9, .5, 0, 1, STAAL)), [45*i for i in range(8)])


def bord_191(q):
    """Het uithangbord boven de uitbouw: een ijzeren lijst met krullen en het naambord, in het vlak van de lengteas. De letters zijn op de plaat niet te lezen en staan er als twee regels blokjes."""
    D_ = [schuif_(d, -HART, 0) for d in lijnwerk(B_191, 'bord', (714, 444, 893, 520), dik=.15, klein=2)]; rand = box(752-HART, 463, 849-HART, 498); kern = rand.buffer(-2.4, join_style=2)
    def doe(h):
        for d in D_:
            for e in delen(d.difference(rand)): e.area > 2 and bk(h, e, .9, -.9, STAAL)
        bk(h, kern.buffer(.3), .5, -.5, HOUT); bk(h, rand.difference(kern), 1.4, -1.4, STAAL)
        for s in (.95, -.5):
            for y0, y1, n in ((468, 478, 13), (482.4, 493, 11)): w = 86/n; [bk(h, (206.6+i*w+.8, y0, 206.6+(i+1)*w-.8, y1), s, s-.4, LOOD) for i in range(n) if (i*5+n) % 6]
    straal(q, 0, doe, (0,)); gedraaid(q, 0, 197, [(.3, 425), (.9, 427), (2, 430), (1, 433), (1.4, 440), (2.4, 446), (1.4, 448), (1.6, 455), (3, 457), (3, 459), (1.8, 461), (2, 490), (3.4, 494), (3.4, 498)], mat=STAAL)
    straal(q, 0, lambda h: steel(h, [(1, 447), (4, 444), (7, 439), (10, 437)], 1.2, .5, 0, 1, STAAL), (0, 90, 180, 270), 197)


def achterwand_191(h, L):
    """De dichte achterwand met staande delen."""
    b = zet_op(h, ONEIND); b((0, 584, L, 742), -3, -6); [b((i*7+.3, 584, i*7+6.7, 741), -.6, -3.1) for i in range(24)]; delen_191(b, 0, L); b((0, 742, L, 786), -3.4, -6); [b((x, 584, x+5, 786), 2, -4) for x in (0, 54, 109, 163)]; lijsten_(h, 0, L, LIJSTEN[1:])


def schuine_wand(h, L):
    """De schuine zijde van de uitbouw met twee vensters."""
    def vul(b, h):
        for x0, x1 in ((0, 6.6), (L-6.6, L)): stijl_191(b, x0, x1)
        for x0, x1 in ((7, L/2-3.4), (L/2+3.4, L-7)): rondvenster(b, x0, x1)
        b((L/2-3.6, 600, L/2+3.6, 741), -2.4, -6); zuiltje(h, L/2); delen_191(b, 6, L-6); b((6, 750, L-6, 786), -3.4, -6)
    korte_wand(h, L, vul, X=[16, L/2-12, L/2+12, L-16])


def helft(q, D=0):
    """De linkerhelft van het wachthuisje; met D alleen het deel achter de dwarse snede door het hart."""
    m = MUUR; wandvlak(q, (-m, -HART), (-m, 0), lambda h, L: zijwand(h, box(0, 0, HART, 999) if D else ONEIND)); recht_ = lambda h, L: korte_wand(h, L, lambda b, h: pilaster_191(b, 0, L), X=[L/2])
    wandvlak(q, (0, ACHTER), (-m, ACHTER), achterwand_191); hoofddak(q, D); opbouw(q, D)
    V = [(-m+4, ACHTER+4), (0, ACHTER+4), (0, 0), (-m+4, 0)] if D else [(-m+4, ACHTER+4), (0, ACHTER+4), (0, UIT_-4), (-68, UIT_-4), (-136, 196), (-136, VOOR_-4), (-m+4, VOOR_-4)]; vloer_47(q, Polygon([(x, -u) for x, u in V]), 784, 799.6, 0, HOUT)
    if D: wandvlak(q, (-m, -m), (0, -m), lambda h, L: binnenwand(h, box(4, 0, 168, 999))); bk(q, (-m+2, 526, 0, 531), -92, -98); bk(q, (-97, 498, 0, 505), -92, -98); return
    wandvlak(q, (-m, VOOR_), (-140, VOOR_), recht_); wandvlak(q, (-140, VOOR_), (-140, 198), recht_); wandvlak(q, (-140, 198), (-70, UIT_), schuine_wand); K = box(-9, 0, 70, 999)
    wandvlak(q, (-70, UIT_), (70, UIT_), lambda h, L: korte_wand(h, L, lambda b, h: (pilaster_191(b, 0, 33), deurvak(b, h, 70, K)), K, X=[16, 42, 61])); bk(q, (-36, 792, 0, 800), UIT_+22, UIT_+7, N)


def heel(q):
    """Het hele wachthuisje."""
    zet_neer(q, q.H, [[1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0], [-1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0]], helft); spits_191(q); bord_191(q)


def fig_1(g): zet_neer(g, g.H, [neer(g.H, g.H, 0, HART, -90, 0, 0, 1, 90)], heel)


def fig_2a(g): zet_neer(g, g.H, [neer(g.H, g.H, 0, 365.4, -130, 0, 698)], lambda q: (helft(q), spits_191(q)))


def fig_2b(g): zet_neer(g, g.H, [spiegel(neer(g.H, g.H, 0, 365.6, -130, 0, 698))], lambda q: helft(q, 1))


def fig_3(g):
    """De plattegrond: de wanden laag afgesneden, met de vensters en deuren open tot de borstwering."""
    schuin = [((207.4, 400), (225.4, 418.4)), ((277, 400), (259, 418.4))]; vol = Polygon([(200.4, 274), (284, 274), (284, 392), (277, 392), (277, 400), (259, 418.4), (225.4, 418.4), (207.4, 400), (207.4, 392), (200.4, 392)])
    wand = unary_union([vol.buffer(.6, join_style=2).difference(vol.buffer(-3.4, join_style=2)), box(202, 306.4, 283, 310), box(257.4, 275, 261, 308), box(203, 390, 282, 393.6)]); dicht = unary_union([box(256, 286, 262, 297), box(279, 286, 288, 297), box(215, 389, 270, 395), box(233, 412, 251.4, 424)])
    ramen = unary_union([box(x-5, y-4, x+5, y+4) for x in (202, 282.4) for y in (322, 340, 351, 361.4, 380)]+[rondje(p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t, 4.2) for p, q in schuin for t in (.3, .72)]); bk(g, vol.buffer(3, join_style=2), 2, 0, N); bk(g, vol.buffer(-1, join_style=2), 3, 2.05, NOTEN)
    for p in delen(wand.difference(ramen.union(dicht))): bk(g, p, 21.4, 3.05, HOUT); bk(g, p.buffer(-.02), 22, 21.45, KOPS)
    for p in delen(wand.intersection(ramen)): bk(g, p, 9, 3.05, HOUT); bk(g, p.buffer(-1.1, join_style=2), 20, 9.05, GLAS)
    for p in delen(wand.intersection(dicht)): bk(g, p, 4, 3.05, N)


def fig_4(g):
    """De dakvoet doorgesneden: de wandstijl met de beschieting, de arm met zijn schoor, het dakbeschot met de keper en de goot met de opstaande kam; de goot en het beschot lopen naar achteren door."""
    a = 70.                                                                     # zo ver loopt alles achter de snede door
    def loop(v, mat=HOUT, kop=KOPS): bk(g, v, 0, -a, mat); bk(g, g.vorm(v).buffer(-.02), .5, .05, kop)
    loop(box(958, 230.6, 970.6, 379)); loop(box(971, 230.6, 975, 379), WIT, WIT); [bk(g, Polygon([(975, y), (979.6, y+1.6), (975, y+6)]), 0, -a, WIT) for y in range(233, 374, 7)]
    loop(box(905, 224, 985, 230.4)); loop(Polygon([(862, 252.8), (975, 171), (979, 176.6), (905, 229), (870, 254)]).difference(box(905, 224, 985, 230.4)))      # zoldering en dakbeschot
    arm_ = Polygon([(892, 243), (906, 231), (957.6, 231), (957.6, 250), (893, 250.6), (874, 262.4), (872, 254)]).buffer(0)
    voet = Polygon([(869, 253), (893, 251), (943, 283.6), (957.6, 283.6), (957.6, 345), (951, 345), (944, 338), (945, 318), (942, 306), (930, 304), (928, 307), (917, 296), (914, 298), (902, 287), (899, 288), (890, 277), (887, 279.6), (884, 274), (876, 272), (868, 277), (862, 279), (858, 268), (862, 260)]).buffer(0)
    lat = [(890, 268), (903, 278), (917, 288), (931, 297), (941, 304)]; knop_ = Polygon([(957.6, 317), (944, 320), (938, 322), (934, 319.6), (931, 324), (930, 330), (933, 337), (939, 338), (942, 334), (946, 338), (957.6, 338)]); staart = Polygon([(957.6, 340), (946, 341), (943, 347), (936, 351), (937, 357), (944, 361), (948, 366), (954, 367), (957.6, 366)])
    for u in (0, -50):                                                           # twee spanten
        k = lambda v, u0, u1: bk(g, v, u+u0, u+u1, HOUT); k(Polygon([(906, 223.6), (979.6, 177), (987, 180), (917, 223.6)]), -1, -9); k(arm_, 1, -9); k(box(942.6, 250.4, 957.6, 284), .6, -9)
        k(voet, 1.6, -9.6); [k(rondje(x, y, 2.6), 3, 1.5) for x, y in ((886, 271), (900, 281), (914, 291), (929, 300))]; [k(LineString([p, q]).buffer(2.4, cap_style=2), 3, 1.5) for p, q in zip(lat, lat[1:])]; k(knop_, 3, -11); k(staart, 3, -11)
    loop(Polygon([(831, 228), (846, 228), (846, 253), (862, 253), (862, 266), (831, 266), (824, 262.6), (831, 256)])); bk(g, (846.2, 251.6, 862, 252.9), .4, -a, LOOD)
    bk(g, Polygon([(840, 228), (839.6, 219), (838, 216), (840.6, 213), (836.6, 207), (838, 201), (843, 200), (843.6, 196), (841, 193.4), (844, 190), (847.4, 194), (846.4, 200), (846.4, 228)]), .4, -a, HOUT)
    # de gesneden sterren onder de goot
    c, y = 849., 282.; ster = Polygon([(c+r*math.sin(t), y-r*math.cos(t)) for t, r in ((math.pi*i/8+math.pi/16, 16. if i % 2 else 10.6) for i in range(16))]).intersection(box(0, 266.2, 999, 999))
    for u in (-4, -34, -64): bk(g, ster, u+5, u-5, HOUT); straal(g, c, lambda h: bk(h, schuif_(ster, -c, 0), 5, -5, HOUT), (0,), u); gedraaid(g, c, u, [(9, 266), (11, 272), (11, 284), (8, 291), (3, 296), (.3, 297)], mat=HOUT)


# ---- Het paviljoen van fig. 5 ----
AS_5, GEVEL_5, TOREN = 802.6, 132., 137.                                       # de as, afstand van de gevel tot de as en hart van de hoektorentjes


def lijst4(q, r, P, mat=HOUT, dik=6., c=0., u=0.): romp(q, c, 4, [(r+a, y) for a, y in P], mat, u=u, hol=dik)


def gevel_5(h, deur=0):
    """Een van de vier gevels tussen de hoektorentjes."""
    b = zet_op(h, ONEIND); mid = box(-32, 1332, 32, 1476 if deur else 1440); ring = [unary_union([box(s*76.4-9, 1370, s*76.4+9, 1436), rondje(s*76.4, 1372, 9, 8)]) for s in (1, -1)]; open_ = [mid] if deur else ()
    b((-113, 1310, 113, 1470), -4, -9, WIT, [*ring, mid]); b((-113, 1470, 113, 1501), 0, -9, N, open_)
    for y0, y1, u in ((1465, 1471, 3), (1486, 1487.4, .8), (1494, 1501, 2.4)): b((-113, y0, 113, y1), u, -4, N, open_)
    for s, v in zip((1, -1), ring):
        x = s*76.4; R = lambda a, e: (min(s*a, s*e), max(s*a, s*e))
        for a, e in ((54, 65), (89, 101)):                                          # pijlers met banden
            x0, x1 = R(a, e); b((x0, 1345, x1, 1465), -1.6, -4.4, WIT); [b((x0-.8, y, x1+.8, y+5), .6, -4, N) for y in (1380, 1398, 1416, 1434)]; b((x0-1, 1440, x1+1, 1446), 1, -4, N)
        x0, x1 = R(101.6, 112); b((x0, 1322, x1, 1465), -2.4, -4.4, WIT)
        b(v.buffer(2.6).difference(v), -.4, -6); b(v, -7, -8, GLAS); b((x-.7, 1364, x+.7, 1436), -5.6, -8); [b((x-9, y, x+9, y+1.2), -5.6, -8) for y in (1384, 1410)]; b((x-13, 1436, x+13, 1440), 2, -6)
        b(Polygon([(x-14, 1364), (x-13, 1358), (x-6, 1354), (x-3, 1346), (x, 1343), (x+3, 1346), (x+6, 1354), (x+13, 1358), (x+14, 1364)]), .8, -4.4); b(LineString([(x-14, 1363), (x-6, 1358), (x, 1355), (x+6, 1358), (x+14, 1363)]).buffer(1.3), 2.6, .7); h.knop(x, 1352, 3, [(0, 0), (.6, 1.4), (3, 2.4)], .8, HOUT)
        b((x-23, 1322, x+23, 1333), -2.4, -4.4, HOUT); b((x-20, 1324, x+20, 1331), -1.6, -2.5, WIT)
        for a, e, u in ((33, 45, 5), (46.6, 52, 2)): x0, x1 = R(a, e); b((x0, 1347, x1, 1465), u, -6); b((x0-.7, 1341, x1+.7, 1347), u+1.6, -6); b((x0-.7, 1438, x1+.7, 1443), u+1.6, -6)
        x0, x1 = R(33, 45); b((x0+2, 1354, x1-2, 1436), 5.8, 4.9); [b((x0+4, y, x1-4, y+5), 6.4, 5.7) for y in (1360, 1370, 1380)]
    for y0, y1, u in ((1334, 1337, 1), (1337, 1341, 2.6), (1341, 1343.4, .6)): b((-113, y0, 113, y1), u, -4.4, HOUT, [box(-52, 1300, 52, 1500)])
    # de ingang: een kozijn met een bovenlicht en glasdeuren, elders een groot venster
    y1 = mid.bounds[3]; b(mid, -3, -8, HOUT, [box(-29, 1335, 29, 1354), box(-29, 1358, 29, y1-3)]); b(mid.buffer(-1), -6, -7, GLAS); [b((x-1.2, 1335, x+1.2, y1), -4, -8) for x in (-14.6, 0, 14.6)]; [b((x-.4, 1335, x+.4, 1354), -5, -6.6) for x in range(-24, 28, 6)]
    if deur: b((-29, 1440, 29, 1474), -4.4, -7.4, HOUT); [b((x-5.4, 1444, x+5.4, 1470), -3.4, -4.5, NOTEN) for x in (-21.8, -7.4, 7.4, 21.8)]


def knop_5(q, x, u, y, k=1.):
    """Een gedraaide knop waarvan de voet op y staat."""
    gedraaid(q, x, u, [(r*k, y+(v-18)*k) for r, v in ((.3, 0), (1.6, 1.4), (2.4, 3.4), (1.6, 5.4), (1, 6.4), (3.6, 8), (4.4, 10), (3.4, 12), (1.6, 13), (2.4, 15), (4, 16), (4, 18))], mat=HOUT)


def torenkant(h):
    """Een kant van een hoektorentje: het venster tussen gecanneleerde stijlen."""
    b = zet_op(h, ONEIND); gat = unary_union([box(-11.6, 1374, 11.6, 1449), box(-9, 1370, 9, 1375)]); b((-24, 1360, 24, 1454), -2, -6, WIT, [gat]); b(gat.buffer(1.8, join_style=2).difference(gat.buffer(-1, join_style=2)), -.6, -6); b(gat, -5, -5.8, GLAS); b((-.7, 1370, .7, 1449), -3.6, -5.6); b((-12, 1396, 12, 1397.4), -3.6, -5.6)
    for a in (-1, 1):
        for x0, x1 in ((19.2, 23.6), (14, 17.6)): p, r = sorted((a*x0, a*x1)); b((p, 1366, r, 1450), .6, -3); b((p+1.2, 1371, r-1.2, 1445), 1.4, .5)
        b((a*18-3.4, 1346, a*18+3.4, 1358), 1.6, -1)
    b((-11, 1458, 11, 1469), .8, -1, N); b((-12, 1347, 12, 1357), .6, -1, WIT)


def toren_5(q, s, t):
    """Een hoektorentje, met een venster naar elke kant en een laag geribd dakje."""
    c, u = s*TOREN, t*TOREN; l = lambda r, P, mat=HOUT, dik=5.: lijst4(q, r, P, mat, dik, c, u)
    for P, mat in (([(26, 1478), (27.6, 1480), (27.6, 1501)], N), ([(24, 1454), (24, 1478)], N), ([(23.4, 1340), (23.4, 1361)], HOUT)): romp(q, c, 4, P, mat, u=u)
    l(25, [(0, 1470), (2, 1471), (2, 1475), (.4, 1477)], N); l(27.6, [(.2, 1488), (.8, 1488.4), (.8, 1490), (.2, 1490.4)], N); wanden(q, c, 24.4, torenkant, u=u)
    l(24, [(.4, 1449), (3, 1450.4), (3.6, 1452), (3.6, 1455), (1, 1457)]); l(24, [(.4, 1358.6), (5, 1360), (7, 1362), (7, 1364.6), (3, 1366), (.4, 1368)]); l(24, [(8, 1326), (12.4, 1327.4), (12.4, 1330), (9, 1334), (6, 1338), (2.6, 1340), (2.6, 1344), (.4, 1346)], HOUT, 14)
    P = [(12, 12, 1310.6), (19, 19, 1311.4), (27, 27, 1315.4), (33, 33, 1321), (36, 36, 1326)]; leidak(q, c, P, 5.4, 5, 'recht', LOOD, u=u, onder=1.4); dakrib(q, c, P, 1.1, LOOD, u=u); vloer_47(q, box(c-13, -u-13, c+13, -u+13), 1309.6, 1312, 0, LOOD); knop_5(q, c+s*18, u+t*18, 1326)


def hoekblok(q, s, t):
    """Een hoekblok op de kroonlijst met zijn stijl en de balk naar de trommel."""
    c, u = s*121., t*121.; romp(q, c, 4, [(20, 1256), (20, 1297)], WIT, u=u); vloer_47(q, box(c-19, -u-19, c+19, -u+19), 1252.6, 1256, 0, LOOD)
    for P in ([(0, 1253), (2.6, 1254), (3, 1256), (3, 1258), (.6, 1260)], [(0, 1262), (.8, 1262.4), (.8, 1264.6), (0, 1265)], [(.6, 1290), (2.6, 1292), (2.6, 1297), (0, 1297.4)]): lijst4(q, 20, P, HOUT, 5, c, u)
    x, v = s*133.4, t*133.4; [romp(q, x, 4, P, HOUT, u=v) for P in ([(4.2, 1224), (4.2, 1311)], [(4.6, 1227), (11, 1229), (11, 1233.4), (4.6, 1235)], [(4.4, 1250), (7, 1252), (7, 1257), (4.4, 1259)], [(4.4, 1292), (6.6, 1294), (6.6, 1299), (4.4, 1300)])]
    gedraaid(q, x, v, [(.4, 1190), (2.4, 1191.4), (2.8, 1193), (1.4, 1196), (2, 1199), (7, 1201), (7, 1203), (2.6, 1205.6), (4.6, 1208), (2.6, 1210.4), (4, 1212.4), (11, 1215), (11, 1216.6), (4, 1219), (3.6, 1225)], mat=HOUT)

    def balk_(h, L):
        bk(h, (4, 1229.4, L, 1234.4), 2.4, -2.4); bk(h, (4, 1234.45, L, 1235.6), 3.2, -3.2); bk(h, LineString(vloei([(5, 1236), (22, 1246), (44, 1252.6), (62, 1254.6)], 5)).buffer(2).difference(box(0, 1200, 999, 1235.7)), 1.8, -1.8); bk(h, ringvlak(L-26, 1239.6, 4.4, 2.2), 1.6, -1.6)
    wandvlak(q, (x, v), (s*55., t*55.), balk_)


def bovenbouw(q):
    """De kroonlijst, het holle dak met de hoekblokken en stijlen, de trommel, de koepel en de lantaarn."""
    lijst4(q, GEVEL_5, [(4, 1296.4), (11, 1297.4), (12, 1299), (12, 1301.6), (8, 1303), (6, 1306), (2, 1308.4), (2, 1311), (-2, 1312)], HOUT, 30); vloer_47(q, box(-138, -138, 138, 138), 1296.8, 1300, 0, LOOD)
    P = [(74, 74, 1257), (76, 76, 1268), (81, 81, 1280), (90, 90, 1290), (106, 106, 1297)]; leidak(q, 0, P, 7, 5.6, 'recht', LEI, onder=2); dakrib(q, 0, P, 1.4, LOOD)
    for s in (1, -1):
        for t in (1, -1): hoekblok(q, s, t); toren_5(q, s, t)
    # de trommel met vensters, de lijst met kleine toppen en de koepel met zijn ribben
    n = 16; k = math.tan(math.pi/n); H16 = [360*i/n for i in range(n)]; romp(q, 0, n, [(75, 1232), (75, 1260)], WIT)
    romp(q, 0, n, [(77, 1225.6), (83, 1227), (84, 1229), (84, 1232), (79, 1234), (75.4, 1236)], HOUT); romp(q, 0, n, [(75.4, 1254), (79, 1255), (80, 1257), (80, 1260)], HOUT)
    wanden(q, 0, 75, lambda h: (bk(h, (-10, 1238, 10, 1253), 1.6, 0, HOUT, [box(-7.6, 1240, 7.6, 1251)]), bk(h, (-7.6, 1240, 7.6, 1251), .5, 0, GLAS), bk(h, (-.6, 1240, .6, 1251), 1.2, .4, HOUT)), H16)
    om_54(q, 0, 0, [a+180/n for a in H16], lambda p: (bk(p, (-2.6, 1235, 2.6, 1255), 79, 74, HOUT), knop_5(p, 0, 81.6, 1226, .72)))
    P = [(r, r*k, y) for r, y in ((29, 1139), (38, 1149), (49, 1160.4), (57, 1170.4), (64, 1181), (70, 1192), (75, 1204), (78.6, 1215.6), (79.6, 1226))]; leidak(q, 0, P, 7.4, 6.4, 'schub', LEI, H16, onder=2); dakrib(q, 0, P, 1.5, LOOD, [a+180/n for a in H16])
    # de lantaarn: een voet met treden, een open koepeltje op acht stijltjes en de spits met de twee rozetten
    romp(q, 0, 8, [(22, 1126), (24, 1130), (29, 1132), (31, 1134), (31, 1137), (28, 1138), (30, 1140), (30, 1142)], HOUT); gedraaid(q, 0, 0, [(18, 1115), (22, 1116.6), (23.6, 1120), (22, 1124), (19, 1126), (20, 1128)], mat=HOUT)
    straal(q, 0, lambda h: steel(h, [(16.4, 1117), (16.4, 1101), (15.4, 1094), (12, 1088), (7, 1084), (2, 1082.4)], 1.7, 1.5, 0, 1, HOUT), [22.5+45*i for i in range(8)]); [romp(q, 0, 8, [(16.6, y), (18.6, y+.8), (18.6, y+3), (16.6, y+3.8)], HOUT, hol=4) for y in (1100, 1112.6)]
    straal(q, 0, lambda h: bk(h, [(18, 1101.6), (24, 1101.6), (26, 1099.6), (30, 1102.4), (30, 1103.6), (26, 1106.4), (24, 1104.4), (18, 1104.4)], 1.2, -1.2, HOUT), (0, 90, 180, 270)); gedraaid(q, 0, 0, [(2, 1086), (4, 1094), (6.4, 1100), (4, 1106), (6, 1112), (6, 1117)], mat=STAAL)
    gedraaid(q, 0, 0, [(.3, 948), (.8, 952), (2.4, 966), (4.6, 968), (4.6, 971), (2.4, 973), (3, 976), (2.6, 990), (4, 992), (8, 994), (8, 996), (4, 998), (3.6, 1002), (3.6, 1008), (6, 1010), (6, 1027), (8, 1030), (8, 1038), (5, 1040), (4.6, 1060), (6.6, 1062), (6.6, 1064.6), (4, 1067), (7, 1070), (14, 1072.4), (14, 1074.6), (7, 1077), (5, 1081), (7, 1084), (3, 1086)], mat=STAAL)
    for s in (1, -1): c = s*13.4; bk(q, Polygon([(c+r*math.cos(t), 1019+r*math.sin(t)) for t, r in ((math.pi*i/14, 9 if i % 2 else 7.6) for i in range(28))]).difference(rondje(c, 1019, 4.6)), 1.6, -1.6, STAAL); bk(q, rondje(c, 1019, 3), 1.6, -1.6, STAAL); bk(q, (min(c, s*4), 1017.6, max(c, s*4), 1020.4), .9, -.9, STAAL)


def luifel_5(q):
    """De halfronde glazen luifel boven de ingang met de spitse top erachter."""
    w = GEVEL_5; V = Polygon(spie(vloei([(-44, 1297), (-41, 1280), (-32, 1262), (-17, 1248), (-5, 1236), (0, 1227)], 5), 0)); ring = V.difference(V.buffer(-5)); bk(q, V.buffer(-.4), w-8, w-26, HOUT); bk(q, ring, w-4, w-9, HOUT); bk(q, ring.buffer(-1.6), w-3, w-4.1, NOTEN); knop_5(q, 0, w-8, 1230, 1.1)
    n = 16; k = math.tan(math.pi/n); P = [(2., 1258.2), *[(39*math.sin(t), 1297-39*math.cos(t)) for t in (math.pi/2*i/7 for i in range(1, 8))]]; u = w-6
    for (r0, y0), (r1, y1) in zip(P, P[1:]): wanden(q, 0, 0, lambda h: facet(h, [(-r0*k, y0, r0), (r0*k, y0, r0), (r1*k, y1, r1), (-r1*k, y1, r1)], 1, GLAS), [-90+22.5*i for i in range(9)], u)
    straal(q, 0, lambda h: steel(h, [(r/math.cos(math.pi/n), y) for r, y in P], 1.1, 1.1, 0, 1, HOUT), [-180+11.25+22.5*i for i in range(8)], u)
    lijst_v(q, [(41*math.sin(a), u+41*math.cos(a)) for a in (math.pi/2-math.pi*i/14 for i in range(15))], [(0, 1295), (2.4, 1296), (2.4, 1300), (0, 1302)], HOUT, 4)


def kruisvakken(h, X, y0, z=0., L=1., s=1, a=0.):
    """Een borstwering met kruisjes tussen de stijltjes X; hij zakt z over de lengte L (langs een trap) en begint op a, naar links (s = -1) of naar rechts."""
    f = lambda x, y: (s*(a+x), y+z*x/L); v = lambda x0, ya, x1, yb: Polygon([f(x0, ya), f(x1, ya), f(x1, yb), f(x0, yb)]); e = X[-1]
    for ya, yb, u in ((y0-.6, y0+3.4, 3), (y0+26.4, y0+29, 1.4), (y0+33.6, y0+36, 1.8)): bk(h, v(X[0]-1, ya, e+1, yb), u, -u)
    for x in X: bk(h, v(x-1.4, y0+3.5, x+1.4, y0+36), 1.6, -1.6)
    for p, r in zip(X, X[1:]): bk(h, unary_union([LineString([f(p, y0+3.6), f(r, y0+26.4)]).buffer(1), LineString([f(p, y0+26.4), f(r, y0+3.6)]).buffer(1), rondje(*f((p+r)/2, y0+15), 3)]), 1, -1); bk(h, v(p+3, y0+29.6, r-3, y0+33), .8, -.8, NOTEN)


def trap_5(q):
    """Het bordes met de twee opgangen, de borstwering met kruisjes en de gemetselde voet."""
    w, a, d = GEVEL_5, 52., 196.; vloer_47(q, box(-a, -d, a, -w), 1476, 1480, 0, N); vloer_47(q, box(-a+1, -d+3, a-1, -w), 1480, 1501, 0, MORTEL)
    wandvlak(q, (-a, d), (a, d), lambda h, L: [bk(h, p, .4+.5*((i*7+j*3) % 3), -4, N) for j in range(3) for i in range(-1, 9) for p in delen(box(i*13+(j % 2)*6+.5, 1480.4+7*j, i*13+(j % 2)*6+12.6, 1486.7+7*j).intersection(box(0, 1480, L, 1501)))])
    wandvlak(q, (-a, d-3), (a, d-3), lambda h, L: kruisvakken(h, [4+(L-8)*i/4 for i in range(5)], 1440))
    for s in (1, -1):
        for i in range(5): x0, x1 = sorted((s*(a+i*10.4), s*(a+(i+1)*10.4))); vloer_47(q, box(x0, -d+1, x1, -w-31), 1480.4+4.2*i, 1501, 0, N)
        for u in (d-3, w+34):
            romp(q, s*107, 4, [(4, 1463), (5.4, 1464), (5.4, 1468), (4, 1469), (4, 1497), (6, 1498), (6, 1501)], HOUT, u=u); knop_5(q, s*107, u, 1464, .9); romp(q, s*a, 4, [(3.4, 1438), (5, 1439), (5, 1443), (3.6, 1444), (3.6, 1476)], HOUT, u=u)
            zet_neer(q, q.H, [[1, 0, 0, 0, 0, 1, 0, -u, 0, 0, 1, 0]], lambda h: kruisvakken(h, [4+15*i for i in range(4)], 1440, 21.5, 53., s, a))


def fig_5(g):
    def paviljoen(q): wanden(q, 0, GEVEL_5, gevel_5, (90, 180, 270)); wanden(q, 0, GEVEL_5, lambda h: gevel_5(h, 1), (0,)); vloer_47(q, box(-124, -124, 124, 124), 1476, 1500, 0, N); bovenbouw(q); luifel_5(q); trap_5(q)
    zet_neer(g, g.H, [neer(g.H, g.H, 0, AS_5, -80, 0, 0)], paviljoen)


@blad(B_191, 'Wachthuisje en paviljoen', (-28, 11), 1586)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1, fig_2a, fig_2b, fig_3, fig_4, fig_5): f(g)
