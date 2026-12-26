"""Gugel, plaat IV.24: klokketorens. Een torentje aan de dakvoet, een klok onder een luifel (van voren en van opzij), twee dakruiters
met een wijzerplaat en de halve doorsneden ervan, en een geveltop met een klok in het midden."""
import random
from shapely.affinity import rotate, translate
from i_59_verschillende_vloeren import *
from smeed import lijnwerk
from i_78_zichtbare_kappen import rand_78
from i_159_geveltoppen import lat, om_as, daklijn, onder_dak, strook_dak, zij_, zijden, planken, karbeel, dwarsklos

B_162 = '196L'


# --- Bouwdoos voor torentjes en klokken ------------------------------------------------------
def pl(g, v, u, d, mat=HOUT, gaten=(), klein=1.):
    """Een plaat van `d` dik met de voorkant op uitsprong u."""
    g.vlak(v, u, d-u, mat, gaten, klein)


def romein(t, h):
    """Een Romeins cijfer van h hoog om (0, 0): dikke en dunne halen met schreven."""
    a, b, x, S = .15*h, .06*h, 0., []
    for i, k in enumerate(t):
        w = .27*h if k == 'I' else .62*h; m = x+w/2
        if k == 'I': S.append(box(m-a/2, -h/2, m+a/2, h/2))
        else:
            q = .27*h; o = 0 if k == 'V' else q; S += [LineString([(m-q, -h/2), (m+o, h/2)]).buffer(a/2, cap_style=2), LineString([(m+q, -h/2), (m-o, h/2)]).buffer(b/2, cap_style=2)]
        x += w
    S += [box(.02*h, -h/2-.01*h, x-.02*h, -h/2+.05*h), box(.02*h, h/2-.05*h, x-.02*h, h/2+.01*h)]; return translate(unary_union(S).intersection(box(0, -h*.52, x, h*.52)), -x/2, 0)


UREN = ('XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')


def wijzer(h, x, y, hoek, L, b, u, mat=ZWART):
    """Een uitgezaagde wijzer: een steel met knopen, een oog en een punt; `hoek` met de klok mee vanaf boven."""
    P = [(-.3, .25), (-.24, .8), (-.17, .4), (-.09, .45), (0, 1.), (.09, .45), (.3, .35), (.42, .5), (.5, 1.05), (.6, .5), (.7, .35), (.78, .8), (.84, .35), (1., .08)]
    q = Polygon([(-w*b, -t*L) for t, w in P]+[(w*b, -t*L) for t, w in P[::-1]]); pl(h, translate(rotate(q, hoek, origin=(0, 0)), x, y), u+.8, .8, mat, klein=.2)


def kring(g, x, y, r1, r0, u, d, mat=HOUT):
    """Een ronde lijst om een wijzerplaat, van straal r1 naar binnen tot r0."""
    w = r1-r0; rand_(g, Point(x, y).buffer(r1, 24), [(0, 0), (0, d*.5), (w*.18, d*.9), (w*.42, d), (w*.5, d*.66), (w*.62, d*.62), (w*.8, d*.8), (w, d*.35), (w, 0)], u, 1, mat, 1)


def klok(g, x, y, R, r0, band, wijzers, u=0., ring=3., vakken=0, mat=HOUT, dik=2.):
    """Een wijzerplaat: ronde lijst van R tot r0, cijfers tussen de stralen `band`, `wijzers` = [(hoek, lengte), ...]; met `vakken` scheiden lijnen de uren."""
    a, e = band; pl(g, Point(x, y).buffer(r0+.4, 24), u, dik, WIT); kring(g, x, y, R, r0, u, ring, mat); m, k = (a+e)/2, e-a
    for i, t in enumerate(UREN): pl(g, translate(rotate(translate(romein(t, k*(.8 if vakken else 1)), 0, -m), 30*i, origin=(0, 0)), x, y), u+.5, .4, ZWART, klein=.1)
    if vakken:
        for r in (a, e): pl(g, Point(x, y).buffer(r+.4, 24).difference(Point(x, y).buffer(r-.4, 24)), u+.5, .4, ZWART)
        for i in range(12): pl(g, translate(rotate(box(-.35, -e, .35, -a), 30*i+15, origin=(0, 0)), x, y), u+.45, .4, ZWART, klein=.1)
    for i, (w, L) in enumerate(wijzers): wijzer(g, x, y, w, L, R*.055, u+1.2+i, ZWART)
    g.knop(x, y, R*.055, [(0, 0), (0, 1.6), (R*.03, 2.6), (R*.05, 2.8)], u+2, STAAL)


def plan4(r, u=0.): return box(-r, -u-r, r, -u+r)


def om4(g, c, r, P, u, mat=HOUT, dik=4.):
    """Een lijst rondom een vierkante toren met halve breedte r en de as op uitsprong u; P = [(uitsprong, y), ...] van boven naar beneden."""
    ringlijst(g, plan4(r, u), P, mat, dik, c)


def kern4(g, c, r, y0, y1, u, mat=HOUT): vloer_47(g, plan4(r, u), y0, y1, c, mat)


def hoeken4(g, c, r, b, y0, y1, u, mat=HOUT):
    """Vier vierkante hoekstijlen van `b` dik, met de buitenkant op afstand r van de as."""
    for s in (1, -1):
        for t in (1, -1): vloer_47(g, box(min(s*r, s*(r-b)), -u+min(t*r, t*(r-b)), max(s*r, s*(r-b)), -u+max(t*r, t*(r-b))), y0, y1, c, mat)


def tentdak(g, c, u, P, X, mat=LOOD, b=3., d=2.4):
    """Een flauw hellend zinken dak met vier schilden: P = [(r, y) boven, (r, y) voet] en roeven op de afstanden X uit het midden."""
    (r0, y0), (r1, y1) = P; romp(g, c, 4, [*P, (r1, y1+1.2), (max(r0-2, .1), y0+3)], mat, u=u); f_ = lambda x: y0+max(0, abs(x)-r0)/(r1-r0)*(y1-y0)
    schuinvlak(g, c, P[0], P[1], lambda h, f: [pl(h, f(box(x-b/2, f_(abs(x)+b/2), x+b/2, y1-.4)), d, d+.6, mat) for x in X], u=u)
    dakrib(g, c, [(r0, r0, y0), (r1, r1, y1)], b*.45, mat, u=u, r1=b*.45)


def golfrand(p, q, r, steek, diep):
    """Een uitgezaagde onderrand: halve bollen met straal r op vaste steek langs de lijn van p naar q, `diep` onder die lijn."""
    L = math.dist(p, q); n = max(1, round(L/steek)); a = math.atan2(q[1]-p[1], q[0]-p[0]); f = lambda t, h: (p[0]+(q[0]-p[0])*t-math.sin(a)*h, p[1]+(q[1]-p[1])*t+math.cos(a)*h)
    return unary_union([Point(*f((i+.5)/n, diep)).buffer(r, 6) for i in range(n)]+[Polygon([f(0, -.2), f(1, -.2), f(1, diep), f(0, diep)])])


def rozet_162(g, x, y, r, u, n=8, mat=HOUT):
    """Een open rad: een ring met bladen om een knop."""
    kring(g, x, y, r, r*.8, u, 1.6, mat); [bol(g, x+r*.42*math.sin(t), y-r*.42*math.cos(t), r*.15, r*.32, draai=math.degrees(t), hoog=1.6, uit=u, mat=mat) for t in (2*math.pi*i/n for i in range(n))]; bol(g, x, y, r*.16, r*.16, hoog=2, uit=u, mat=mat)


# --- Fig. 1: een torentje aan de dakvoet ------------------------------------------------------
C_1, R_1 = 242.7, 71.5


def ruitennet(b, h, dik, licht=LOOD, donker=LEI, half=None):
    """Lichte ruiten in een donker leiendak; langs de hoekkepers (halve breedte `half(y)`) blijft een lichte strook."""
    p = ruitpatroon(b, h, licht, donker, dik); return lambda x, y: licht if half and abs(x) > half(y)-7 else p(x, y)


def zijde_1(h):
    x_ = lambda v: v-C_1; pl(h, box(-60, 405, 60, 523), -4, 3); pl(h, box(-60, 360, 60, 395), -4, 3)
    # het timmerwerk: middenstijl, regel, schoren met een getande binnenkant, en vier driehoekige panelen
    for v in (box(-6.4, 394, 6.4, 428), box(-6.4, 499, 6.4, 523), box(-58.7, 457.6, -33, 470.6), box(33, 457.6, 58.7, 470.6), box(-6, 360, 6, 394)): pl(h, v, 0, 4)
    for s in (-1, 1):
        for t in (-1, 1):
            m = lambda P: Polygon([(s*x, 464+t*y) for x, y in P]).buffer(0); schoor = m([(6.4, -58.6), (15, -58.6), (58.6, -14.5), (58.6, -6.4), (52, -6.4)]); tand = unary_union([m([(9+7.4*i, -55+7*i), (14+7.4*i, -50.4+7*i), (9+7.4*i, -47+7*i)]) for i in range(7)])
            pl(h, schoor.union(tand).buffer(0).difference(Point(0, 464).buffer(35)), -.5, 3.5); V = m([(20, -57.4), (57.6, -57.4), (57.6, -20)]); rand_(h, V, [(0, 0), (0, 2.2), (1.2, 2.8), (2.6, 1.6), (3.6, 1), (3.6, 0)], -4, 1, HOUT, 1); pl(h, V.buffer(-7.2, join_style=2), -2.4, 1.4)
    klok(h, 0, 464, 35.8, 31.8, (24, 31.6), [(270, 20), (0, 23)], 0, 3, 1); pl(h, Point(0, 464).buffer(34, 20), -.4, 4)
    # de boogvelden met een waaier
    for x in (x_(210.6), x_(275.3)):
        boog = lambda r: Polygon([(x+r*math.cos(w), 387-r*.98*math.sin(w)) for w in (math.pi*i/24 for i in range(25))]); vak = box(x-26, 360, x+26, 387); pl(h, vak.difference(boog(25)), -1, 3); pl(h, boog(25).difference(boog(22.6)), 0, 4); pl(h, boog(13.4).difference(boog(11.6)), -1.2, 3); pl(h, box(x-26.6, 387, x+26.6, 394), -.6, 4)
        for i in range(9): w = math.pi*(i+.5)/9; bol(h, x+18*math.cos(w), 387-17.6*math.sin(w), 2.1, 3.1, draai=90-math.degrees(w), hoog=1.8, uit=-3.8, mat=HOUT)
        for i in range(7): w = math.pi*(i+.5)/7; bol(h, x+6.6*math.cos(w), 387-6.5*math.sin(w), 1.1, 4.4, draai=90-math.degrees(w), hoog=1.6, uit=-3.8, mat=HOUT)
        for s in (-1, 1): bol(h, x+s*22, 364, 2.4, 2.4, hoog=1.4, uit=-1, mat=HOUT)
        for y in (402.6, 531): pl(h, box(x-21, y-2, x+21, y+2.4), 2, 4); h.tanden(x-19, x+19, y-.9, y+1.3, 9, 2, .8, .5, HOUT)
    # de gesneden hoekstijlen
    for x in (-65, 65):
        for y, b, u in ((407, 12, .8), (414.6, 12.4, 1.4), (417.4, 12.4, 1.4), (444.4, 12, 1.2), (447.6, 12, 1.2), (463, 12.4, 1.4), (467, 12.4, 1.4), (497, 11, 1.4), (509, 12, 1.4)): pl(h, box(x-b/2, y-1, x+b/2, y+1), u, u+1)
        pl(h, box(x-5, 420, x+5, 442), .5, 1, HOUT, [box(x-3, 422, x+3, 440)]); [bol(h, x, 424.4+4.4*i, 2, 2, hoog=1.4, uit=0, mat=HOUT) for i in range(4)]; bol(h, x, 482, 4.4, 13, hoog=2.4, uit=0, mat=HOUT); bol(h, x, 455, 3.4, 5, hoog=2, uit=0, mat=HOUT); pl(h, box(x-4.4, 512, x+4.4, 520), .8, 1, HOUT, [box(x-3, 513.4, x+3, 518.6)])


def fig_1(g):
    c, R = C_1, R_1; kern4(g, c, 66, 356, 533, -R); hoeken4(g, c, R, 12.8, 394, 523, -R); hoeken4(g, c, R, 12.8, 360, 394, -R); wanden(g, c, R, zijde_1, u=-R)
    om4(g, c, R, [(.6, 394), (1.2, 394.6), (1.2, 404), (.6, 405)], -R, HOUT); om4(g, c, R, [(1, 522), (2, 523), (2, 532), (1, 533)], -R, HOUT, 30); om4(g, c, R, [(29, 339.6), (29, 341), (24, 342), (23, 345), (18, 346), (17, 349), (12, 350.4), (10, 352), (4, 352.6), (4, 358.6), (1, 360)], -R, HOUT, 8)
    wanden(g, c, R+4, lambda h: h.tanden(-73, 73, 353.4, 357.6, 26, 0, 2.2, .5, HOUT), u=-R)
    P = [(4, 4, 118), (51.5, 51.5, 290), (62, 62, 301.5), (100.5, 100.5, 338)]; half = lambda y: float(np.interp(y, [p[2] for p in P], [p[1] for p in P])); leidak(g, c, P, 7., 4.6, 'ruit', u=-R, tint=ruitennet(27, 39, .3, half=half)); dakrib(g, c, P, 1.1, LOOD, u=-R, r1=1.1); romp(g, c, 4, [(99, 337.6), (100.8, 338), (100.8, 340), (96, 340.6)], LOOD, u=-R)
    # vier dakvenstertjes met een spits
    def venster_(h):
        b = lambda r: Polygon([(r*math.cos(w), 262-r*1.02*math.sin(w)) for w in (math.pi*i/20 for i in range(21))]); pl(h, b(17.6).difference(b(14.6)), 6, 24, HOUT); pl(h, b(14.8), 1, 12, ZWART); pl(h, b(19.4).difference(b(17.6)), 8, 26, LOOD); pl(h, box(-20, 261.6, 20, 264.8), 9, 20, HOUT); hals(h, 0, 4, [(3, 244), (1.6, 241), (1.4, 239), (4.2, 236), (3, 232.6), (1.3, 230), (1.1, 222), (.4, 207)], LOOD)
    wanden(g, c, 45, venster_, u=-R)
    hals(g, c, -R, [(5.2, 119), (4, 112), (3, 100), (5.8, 95), (5.8, 91), (2, 88.6), (1.6, 78), (3.4, 74), (6.6, 69), (6.4, 63), (3, 58), (2, 54), (2.6, 50), (.6, 40)], LOOD)
    for a, y, q in ((0, 46, 11), (45, 41, 8)): haak_47(g, c, [(1, y+10), (3, y+3), (q*.7, y-1), (q, y+1)], .9, .5, tuple(a+90*i for i in range(4)), -R, LOOD)
    # het grote dak met de goot, en de muur eronder
    leidak(g, c, [(0, 147, 408), (92, 147, 514)], 7.6, 6.4, 'ruit', hoeken=(0,), u=-94, onder=3, tint=ruitennet(43, 47, .26))
    for s in (-1, 1):
        a, e = sorted((c+s*(R+.6), c+s*148)); g.vlak((a, 514.6, e, 524), 8, -.6, HOUT); g.vlak((a, 524, e, 532.6), 6, 8, HOUT); balk(g, a, e, [(-3, 533), (-3, 530), (8, 530), (8, 533)], HOUT); balk(g, a, e, [(8, 514.6), (8, 512), (10.4, 512), (10.4, 517), (8, 519)], LOOD); x = c+s*130.6
        hals(g, x, 9, [(1, 525), (3, 521), (5.6, 516), (5, 512), (2, 509), (3.6, 505), (1, 503)], LOOD)
    g.vlak((c-148, 533, c+148, 588), -30, 38, WIT)
    for x in (178, 242.3, 306.6):
        b = 6 if x != 242.3 else 6; y1 = 585 if x != 242.3 else 556; balk(g, x-b, x+b, [(-31, 533), (0, 533), (0, 545), *[(-30+30*(1-math.sin(w))*1., 545+(y1-545)*(1-math.cos(w))*1.) for w in (math.pi/2*i/8 for i in range(1, 9))], (-31, y1)][:], HOUT)
        for y in (541, 544): pl(g, box(x-b-1, y-.9, x+b+1, y+.9), 1, 20)
        if x != 242.3:
            pl(g, box(x-5, 546, x+5, 586), -24, 6); [pl(g, box(x-5.6, y-.8, x+5.6, y+.8), -23, 6) for y in (555, 558.4, 565, 568, 578, 582)]


# --- Fig. 2a en 2b: een klok onder een luifel op twee consoles --------------------------------
C_2, L_2 = 557., [(0, 147), (188, 191.4)]


def console_162(g, x, s):
    """Een stijl tegen de muur met een blok, een zolderarm en een krulconsole eronder, naar het zijaanzicht."""
    # arm onder het dak met een geprofileerde kop en verdiepte vakken opzij
    balk(g, x-10, x+10, [(0, 199), (92, 199), (93, 204), (88, 206), (90, 210), (92, 214), (86, 219), (82, 224), (78, 231), (0, 231)], HOUT)
    for k in (-1, 1): zij_(g, x+k*10, k, lambda h: [h.vlak(box(-74, 203, -4, 227), 1.4, 1, HOUT, [box(-71, 206, -54, 224), box(-51, 206, -30, 224), box(-27, 206, -7, 224)])])
    for a in (-6, 6): hals(g, x+a, 93, [(2.4, 226), (2.4, 222), (1.5, 219), (2.1, 210), (1.5, 203), (2.6, 200), (2.6, 197)], HOUT)
    g.vlak((x-13.5, 231, x+13.5, 257), 78, 0, HOUT); om_uit_(g, x-13.5, x+13.5, 78, [(0, 229), (2, 230), (2, 232), (0, 233)]); om_uit_(g, x-13.5, x+13.5, 78, [(0, 255), (2.4, 257), (3.4, 258.6), (3.4, 260.6), (0, 261)])
    rand_(g, box(x-11, 234, x+11, 254.6), [(0, 0), (0, 1.6), (1.2, 1.6), (2.6, .4), (2.6, 0)], 78, 1, HOUT, 1); [bol(g, x+3.4*math.sin(w), 244.4-3.4*math.cos(w), 1.4, 3.4, draai=math.degrees(w), hoog=1.4, uit=78, mat=HOUT) for w in (math.pi/4+math.pi/2*i for i in range(4))]; bol(g, x, 244.4, 1.5, 1.5, hoog=1.8, uit=78, mat=HOUT)
    for k in (-1, 1): zij_(g, x+k*13.5, k, lambda h: rand_(h, box(-75, 234, -4, 254.6), [(0, 0), (0, 1.4), (1.2, 1.4), (2.6, .3), (2.6, 0)], 0, 1, HOUT, 1))
    # de stijl tegen de muur, en het voetblok
    g.vlak((x-11, 260, x+11, 447), 13, 0, HOUT); g.vlak((x-15, 449, x+15, 478), 17, 0, HOUT); om_uit_(g, x-15, x+15, 17, [(-1, 446), (1.6, 447), (1.6, 449), (0, 451)]); om_uit_(g, x-15, x+15, 17, [(0, 455), (1.4, 456), (1.4, 457.6), (0, 458.4)])
    for a in (-7.6, 7.6): pl(g, box(x+a-1.4, 268, x+a+1.4, 440), 14.4, 2)
    # de krulconsole: een dunne plaat met een S-vormige band en drie ogen
    band = [(66, 262), (58, 263), (53, 275), (48.4, 290), (44.6, 305), (41, 322), (39.6, 336), (38, 350), (37, 366), (30.6, 382), (24, 398), (17.4, 413), (14.6, 430), (13, 442)]; b2 = vloei(band[1:], 4); bin_ = vloei([(47.6, 266), (43, 280), (39, 295), (35.4, 310), (32, 322), (33, 350), (28, 370), (20, 388), (13, 404)], 4)
    balk(g, x-4, x+4, [(12, 262), *[(u-1.4, y) for u, y in b2], (12, 442)], HOUT); balk(g, x-7.6, x+7.6, [*b2[:-4], (12, 424), *bin_[::-1]], HOUT)
    for k in (-1, 1): zij_(g, x+k*4, k, lambda h: rand_(h, Polygon([(-43, 266), (-16, 266), (-16, 310), (-31, 310), (-36, 292)]), [(0, 0), (0, 1.8), (1.4, 1.8), (2.6, .4), (2.6, 0)], 0, 1, HOUT, 1))
    for u, y, r in ((64, 270, 8.4), (28.6, 326, 12.6), (28.4, 359, 11.4), (17, 432, 5.4)):
        for k in (-1, 1): zij_(g, x+k*(7.6 if r > 6 else 6), k, lambda h: [schijf(h, -u, y, [(r, 0), (r, 2.4), (r*.84, 3.2), (r*.74, 1.6), (r*.4, 1.4), (r*.32, 2.6), (0, 3.2)], 0, HOUT, 1), *[bol(h, -u+r*.58*math.cos(w), y+r*.58*math.sin(w), r*.09, r*.17, draai=90+math.degrees(w), hoog=1, uit=1.4, mat=HOUT) for w in (math.pi/5*i for i in range(10))]])
        zij_(g, x-8, -1, lambda h: h.vlak(Point(-u, y).buffer(r-.3, 12), 0, 16, HOUT))
    # kralen op de band en een blad onder de onderste krul, van voren gezien
    for i in range(3, len(b2)-12, 2):
        (u0, y0) = b2[i]; bol(g, x, y0, 2.4, 1.7, hoog=1.4, uit=u0-.2, mat=HOUT)
    [bol(g, x+a, y, w, l, draai=d, hoog=2.4, uit=14, punt=1, mat=HOUT) for a, y, w, l, d in ((0, 440, 3, 8, 180), (-5, 434, 2.4, 7, 215), (5, 434, 2.4, 7, 145))]


def om_uit_(g, x0, x1, u, P, mat=HOUT):
    """Een lijst om de drie vrije zijden van een blok dat tot u voor de muur staat."""
    q = P[::-1]; d = [(a, g.H-y) for a, y in q]+[(-3, g.H-q[-1][1]), (-3, g.H-q[0][1])]; g.zet(mat, 5, [round(v, 2) for v in (x1, -.5, x1, -u, x0, -u, x0, -.5)], 0, [round(v, 2) for e in d for v in e])


def acro_162(s=1, x=0., y=0., k=.8):
    """De hoekbekroning op de goot: een half palmet met omgekrulde bladen."""
    P = [(-1, 0), (-2, -6), (-6, -12), (-10, -20), (-5, -18), (-2, -13), (0, -24), (3, -28), (4, -20), (5, -13), (8, -20), (12, -21), (10, -15), (9, -9), (14, -12), (17, -9), (13, -6), (16, -3), (19, 0)]; return Polygon([(x+s*a*k, y+b*k) for a, b in P]).buffer(.6).buffer(-.3)


def metselmuur(g, V, uit, dik, laag=5.2, strek=12.6):
    """Een gemetselde muur in halfsteensverband met de vorm V; de specie ligt aan alle kanten iets terug."""
    a, b, c, e = V.bounds; g.vlak(V.buffer(-.5, join_style=2), uit-.5, dik-.5, MORTEL)
    for i in range(math.ceil((e-b)/laag)):
        for j in range(-1, math.ceil((c-a)/strek)):
            x = a+j*strek+(strek/2 if i % 2 else 0)
            for d in delen(V.intersection(box(x+.3, b+i*laag+.3, x+strek-.3, b+(i+1)*laag-.3))): g.vlak(d, uit, dik, BAK)


def luifel(g, S=(-1, 1), D=230.):
    """De luifel met de muur erachter; S zegt welke helften er staan en D hoe ver de daken achter de muur doorlopen."""
    c = C_2; heel = len(S) == 2; K = lambda v: v if heel else v.intersection(box(c, -9e3, 9e3, 9e3) if S[0] > 0 else box(-9e3, -9e3, c, 9e3)); hel_ = lambda u: 230-(75-u)*.435; U = 137
    for s in S:
        X = lambda a: c+s*a
        dakvlak(g, [(X(0), -7, hel_(-7)), (X(127), -7, hel_(-7)), (X(127), -D, hel_(-D)), (X(0), -D, hel_(-D))], 3, HOUT, (13, 6.4, 'recht')); dakvlak(g, [(X(127), 75, 230), (X(183.5), 75, 230), (X(183.5), -D, hel_(-D)), (X(127), -D, hel_(-D))], 3, HOUT, (13, 6.4, 'recht'))
        dakvlak(g, [(X(0), U, 147), (X(188), U, 191.4), (X(188), -min(D, 118), 191.4), (X(0), -min(D, 118), 147)], 2.6, LOOD); g.vlak(Polygon([(X(127), 229), (X(183.5), 229), (X(183.5), 234), (X(127), 234)]), 74, -70, HOUT)
        for u in (118, 34, 8): pl(g, strook_dak(c, L_2, 3, 10).intersection(box(min(X(0), X(184)), 0, max(X(0), X(184)), 999)), u, 6)
        zij_(g, X(186), s, lambda h: [h.vlak(box(-U+1, 189, min(D, 17), 199), 1, 2, HOUT), h.vlak(box(-U-1, 191.6, min(D, 17), 194.6), 3, 0, HOUT), h.vlak(acro_162(1, -U+12, 190), 2, 2, HOUT)])
        for a in (45, 98, 150): balk(g, min(X(a-3), X(a+3)), max(X(a-3), X(a+3)), [(0, 147+a*.236+10), (U-6, 147+a*.236+10), (U-6, 147+a*.236+17), (0, 147+a*.236+17)], HOUT)
        console_162(g, X(111.5), s); pl(g, acro_162(s, X(172), 187) if s < 0 else acro_162(1, X(172), 187).buffer(0), U+1, 4)
        # de betimmerde muur opzij, met een raamwerk om de planken
        V = box(min(X(98), X(184)), 203, max(X(98), X(184)), 470); planken(g, V, 9.4, 2.4, 4, x=X(127)); pl(g, V.difference(box(min(X(133), X(178)), 290, max(X(133), X(178)), 446)), 4.4, 2)
        for y in (446, 455): pl(g, box(min(X(127), X(184)), y, max(X(127), X(184)), y+2.4), 6, 2)
    M = lambda v: K(v if hasattr(v, 'area') else box(*v)); ruim = M((c-184, 196, c+184, 480)); metselmuur(g, ruim, -4, 17); g.vlak(M((c-98, 200, c+98, 470)), 1.6, 4, HOUT)
    # windveer met een uitgezaagde rand, een bekroning in de top
    pl(g, K(strook_dak(c, L_2, .4, 10.6)), U+3, 4); pl(g, K(strook_dak(c, L_2, -1.4, 2.4)), U+5, 3)
    rand = unary_union([golfrand(*sorted([(c, 158), (c+s*184, 158+184*.236)]), 3.6, 11.2, 2.6) for s in S]); pl(g, K(rand.difference(strook_dak(c, L_2, .4, 9)).buffer(0)), U-1.4, 2.4)
    top = om_as(557, [(0, 106), (5, 107), (9, 110), (12, 115), (12.6, 122), (16, 123), (18, 127), (15.6, 131), (18, 134), (22, 137), (23, 142), (21.6, 147)]).buffer(.8).buffer(-.8); gat_ = [Point(557+s*7.6, 138.4).buffer(3.1) for s in (-1, 1)]+[Point(557+s*7.6, 138.4).buffer(5.4).difference(Point(557+s*7.6, 138.4).buffer(4.6)) for s in (-1, 1)]+[Polygon([(557, 113), (563.6, 117.4), (565, 126), (560, 124), (557, 128), (554, 124), (549, 126), (550.4, 117.4)]).buffer(.3)]
    pl(g, K(top.difference(unary_union(gat_))), U+2.6, 5); pl(g, K(top.buffer(-1.4)), U, 1.4); g.vlak(K(box(539, 146, 577, 150)), U+4, -U+5, HOUT)
    if D > 100: stok(g, (c, U-3, 118), (c, 78, 146), .8, .8, STAAL)
    # het spant in de top: trekbalk, makelaar met hangende knop en een rij gezaagde spijlen
    pl(g, M((c-101, 207, c+101, 220)), 92, 9); pl(g, M((c-101, 220, c+101, 222.6)), 89.6, 5); pl(g, M((c-101, 204.4, c+101, 207)), 93.4, 11); pl(g, K(strook_dak(c, L_2, 10, 18).intersection(box(c-101, 0, c+101, 999))), 92, 9); pl(g, M((c-5, 162, c+5, 226)), 94, 13); hals(g, c, 87.6, [(5, 226), (6.4, 228), (4, 231), (5.6, 235), (4.4, 239), (.6, 242)], HOUT)
    for i in range(-13, 14):
        x = c+i*7.1
        if i and (heel or i*S[0] > 0) and 147+abs(x-c)*.236+18 < 203: y0 = 147+abs(x-c)*.236+17; m = (y0+205)/2; pl(g, Polygon([(x-1.6, y0), (x+1.6, y0), (x+1.6, m-6), (x+2.6, m), (x+1.6, m+6), (x+1.6, 205), (x-1.6, 205), (x-1.6, m+6), (x-2.6, m), (x-1.6, m-6)]), 89, 3)
    # de muur met twee omlijstingen en de klok
    if heel:
        rand_(g, box(480, 284.6, 637, 438), [(0, 0), (0, 3.4), (1.4, 4.4), (3.4, 4.4), (4.6, 2.8), (6.4, 2.6), (7.4, 1), (7.4, 0)], 1.6, 1, HOUT, 1); rand_(g, box(494, 297.4, 618, 421.4), [(0, 0), (0, 5), (1.6, 6.4), (4.4, 6.4), (6, 4), (8, 4), (9.4, 5.2), (11, 5.2), (12.6, 2), (12.6, 0)], 1.6, 1, HOUT, 1)
        pl(g, box(494, 297.4, 618, 421.4), 3.6, 2.4); klok(g, 556, 360, 52, 44, (32, 43), [(90, 36), (182, 34)], 4, 5, 1)
        g.vlak((c-98, 455, c+98, 457.4), 4, 0, HOUT); g.vlak((c-98, 440, c+98, 470), 2.6, 0, HOUT)
    dakvlak(g, [(c-184 if -1 in S else c, 0, 470), (c+184 if 1 in S else c, 0, 470), (c+184 if 1 in S else c, 60, 480), (c-184 if -1 in S else c, 60, 480)], 5, LOOD)


def fig_2a(g): luifel(g)


def fig_2b(g): zet_om(g, (0, 1, 0, 943, -1, 0, 0, 682, 0, 0, 1, 0), lambda h: luifel(h, (1,), 17.))


# --- Fig. 3: een dakruiter met een tentdak ----------------------------------------------------
C_3, R_3 = 241., 91.
KEPER = [(0, 0), (0, 9), (8, 9), (13, 6), (17, 8.6), (23, 9), (27, 6.4), (31, 9), (37, 8.4), (40, 5), (47, 4), (47, 0)]


def zijde_3(h):
    # fries met open raderen tussen klossen
    pl(h, box(-88, 745, 88, 780), -3, 3)
    for x in (-55, 0, 55):
        rand_(h, box(x-20.6, 746.6, x+20.6, 779), [(0, 0), (0, 2.4), (1, 3), (2.4, 3), (3.2, 1), (3.2, 0)], -3, 1, HOUT, 1); rozet_162(h, x, 762.6, 13.6, -3); [bol(h, x+s*14, 762.6+t*12, 1.8, 1.8, hoog=1.4, uit=-3, mat=HOUT) for s in (-1, 1) for t in (-1, 1)]
    console_47(h, (-79.6, -27.6, 27.6, 79.6), [(-3, 745), (33, 745), (33, 751), [(33, 751), (27, 754), (21, 764), (15, 774), (6, 778.6)], (4, 781), (-3, 781)], 5.4, HOUT); console_47(h, (-79.6, -27.6, 27.6, 79.6), [(29, 744), (78, 744), (78, 747), [(78, 747), (73, 753), (67, 749), (60, 752.6), (52, 750), (44, 753), (36, 749)], (29, 750)], 5.4, HOUT)
    # romp van staande delen met de klok in een vierkante lijst
    V = box(-78, 811, 77, 962); planken(h, box(-R_3, 796, R_3, 975).difference(V.buffer(-6)), 13, 0, 3); rand_(h, V, [(0, 0), (0, 4), (1.4, 5.4), (4, 5.4), (5.4, 3), (7, 3), (8, 4.2), (10, 4.2), (11.4, 1.6), (11.4, 0)], 0, 1, HOUT, 1); pl(h, V.buffer(-10, join_style=2), 1.4, 1.4)
    klok(h, 0, 887, 61.6, 54.6, (38, 53), [(17, 46), (181, 44)], 1.6, 4)
    for s in (-1, 1):
        for t in (-1, 1): q = Polygon([(s*61, 887+t*61), (s*30, 887+t*61), (s*44, 887+t*48), (s*53, 887+t*37), (s*61, 887+t*30)]).difference(Point(0, 887).buffer(62.6)); q = max(delen(q), key=lambda d: d.area); pl(h, q.difference(q.buffer(-2, join_style=2)), 3, 1.8)
    # de lambrizering: planken met een sleuf op elke naad
    X = [-93.4]+[-76+16.4*i for i in range(11)]+[91]; gat = [LineString([(x, 1012), (x, 1068)]).buffer(1.8, 6) for x in X[1:-1]]+[Polygon([(x, y-2), (x+1.6, y), (x, y+2), (x-1.6, y)]) for x in X[1:-1] for y in (1003, 1076)]+[Point((a+e)/2, y).buffer(2, 5) for a, e in zip(X, X[1:]) for y in (996, 1082)]
    gat = unary_union(gat); [pl(h, box(max(a+.3, -R_3), 988, min(e-.3, R_3), 1091).difference(gat), 0, 3) for a, e in zip(X, X[1:])]


def fig_3(g):
    c, R = C_3, R_3; u = -R; kern4(g, c, R-3, 745, 1126, u, HOUT); wanden(g, c, R, zijde_3, u=u)
    tentdak(g, c, u, [(12, 684), (174, 738)], (-79, -26, 28, 83)); om4(g, c, 170, [(3, 738.6), (4, 739.4), (4, 742), (1, 744)], u, HOUT, 8); romp(g, c, 4, [(168, 742.6), (168, 744)], HOUT, u=u, hol=79)
    om4(g, c, R, [(5, 780), (8, 781), (8, 785.4), (6, 787), (5.4, 790), (3, 791), (2, 796), (0, 797)], u); wanden(g, c, R+3, lambda h: h.tanden(-92, 92, 791.4, 795.6, 38, 0, 1.6, .5, HOUT), u=u)
    om4(g, c, R, [(0, 974), (3, 975.6), (4, 977), (4, 980.6), (2.4, 981.6), (3.2, 984), (3.2, 987), (0, 989)], u); om4(g, c, R, [(0, 1089), (3, 1090.6), (3, 1093), (5.4, 1095), (5.4, 1098)], u); kern4(g, c, 95.6, 1097, 1127, u); om4(g, c, 96, [(0, 1123), (5, 1124.6), (6, 1126), (6, 1128)], u)
    # het voetstuk schrijlings op de nok van het dak
    g.vlak(Polygon([(c-102, 1127), (c+102, 1127), (c+102, 1181), (c, 1139), (c-102, 1181)]), 11, 193, HOUT)
    for s, b in ((-1, 131), (1, 101)): dakvlak(g, [(c, 15, 1137), (c+s*b, 15, 1137+b*.42), (c+s*b, -215, 1137+b*.42), (c, -215, 1137)], 10, HOUT, (9, 7, 'recht'))
    hals(g, c, u, [(12, 688), (9, 683), (7.4, 677), (11, 670), (11, 667), (6, 663), (5.6, 660), (9.4, 656), (9.6, 653), (6, 650), (7.4, 645), (6, 638), (4.6, 630), (2.6, 612), (.5, 591)], LOOD)
    haak_47(g, c, [(38, 695), (30, 689), (24, 682), (17, 679), (11, 682), (11, 688), (15, 690), (18, 687)], 1.5, .8, VIER, u, LOOD); haak_47(g, c, [(34, 693), (30, 687), (33, 683), (37, 685)], 1.1, .6, VIER, u, LOOD)


# --- Fig. 4: een dakruiter met een hangende zoom van gezaagde planken -------------------------
C_4, R_4 = 859., 96.


def kam_4(h):
    """De zinken kam op de goot: palmetjes met boogjes ertussen."""
    S = [box(-178, 659, 178, 662)]
    for i in range(-4, 5):
        x = 36*i; S.append(Polygon([(x-2.4, 660), (x-5, 656), (x-3, 654), (x-4.6, 650.6), (x-1.8, 651.6), (x, 648), (x+1.8, 651.6), (x+4.6, 650.6), (x+3, 654), (x+5, 656), (x+2.4, 660)]))
        if i < 4: S += [Point(x+a, 660).buffer(4.4, 8).difference(Point(x+a, 660).buffer(2.6, 6)).intersection(box(-999, 0, 999, 660)) for a in (12, 24)]
    pl(h, unary_union(S), 0, 1.6, LOOD, klein=.4)


def zoom_4(h, x0, x1, n, y0, y1, gat):
    """Een rij planken met een puntige onderkant; `gat` geeft de openingen om x = 0."""
    b = (x1-x0)/n; m = b/2-.25
    for i in range(n):
        x = x0+b*(i+.5); v = Polygon([(-m, y0), (m, y0), (m, y1-7), (m-1.6, y1-4.6), (m-3, y1-5.4), (m-4, y1-2.4), (1.6, y1-2.4), (0, y1), (-1.6, y1-2.4), (4-m, y1-2.4), (3-m, y1-5.4), (1.6-m, y1-4.6), (-m, y1-7)]); pl(h, translate(v if gat is None else v.difference(gat), x, 0), 0, 2.4)


def zijde_4(h):
    R = R_4; V = box(-82, 731, 83, 895); planken(h, box(-R, 700, R, 908).difference(V.buffer(-6)), 14.8, 0, 3); rand_(h, V, [(0, 0), (0, 5), (1.4, 6.4), (4.4, 6.4), (6, 3.6), (9, 3.4), (10.4, 5), (13.4, 5), (15, 2.4), (19, 2), (20, .8), (20, 0)], 0, 1, HOUT, 1)
    pl(h, V.buffer(-18, join_style=2), .8, .8); klok(h, 0, 812, 60, 55.6, (38, 54), [(42, 50), (262, 45)], 1, 4)
    hoek_ = unary_union(lijnwerk(B_162, 'hoek4', (799, 753, 824, 778), klein=1., sluit=.1)); D = Polygon([(-59.6, 753), (-34.6, 753), (-59.6, 778)]).difference(Point(0, 812).buffer(62)); blad = max(delen(D), key=lambda d: d.area).buffer(-.6).difference(translate(hoek_, -859, 0))
    for d in delen(blad.buffer(-.15).buffer(.15)):
        if d.area > 1.2:
            for s in (1, -1):
                for t in (1, -1): pl(h, Polygon([(s*x, 812+t*(y-812.5)) for x, y in d.exterior.coords]).buffer(0), 2.6, 1.9, klein=.6)
    zoom_4(h, -R-1, R+1, 12, 711, 727, None)
    # de lambrizering: gezaagde planken tussen twee hoekstijlen
    r = 87.4; w = R-r; L = unary_union(lijnwerk(B_162, 'zaag4', (785.2, 938.6, 799.7, 1054.6), klein=1., sluit=.12, om=True, cellen=[(14.52*i, 0) for i in range(10)])); L = translate(L, -792.45, 0).intersection(box(-6.5, 0, 6.5, 9e3)).buffer(0)
    for i in range(10): x = -66.2+14.52*(i+.0); pl(h, box(x-7.1, 937.6, x+7.1, 1057).difference(translate(L, x, 0)), -w-1.4, 3, klein=.4)
    for s in (-1, 1): pl(h, box(min(s*r, s*73.6), 927, max(s*r, s*73.6), 1057), -w, 6)
    pl(h, box(-73.6, 934.6, 73.6, 938), -w, 5); pl(h, box(-73.6, 927, 73.6, 935), -w-2, 3); pl(h, box(-r, 936.4, r, 938.2), -w+.8, 2)
    [pl(h, Polygon([(-70+7*i, 934), (-65+7*i, 928), (-63.4+7*i, 928), (-68.4+7*i, 934)]), -w-1, 1.4) for i in range(20)]


def fig_4(g):
    c, R = C_4, R_4; u = -R; kern4(g, c, 80, 672, 1086, u, HOUT); kern4(g, c, R-3, 700, 909, u, HOUT); wanden(g, c, R, zijde_4, u=u); X = [36*i for i in range(-3, 4)]
    tentdak(g, c, u, [(22, 628), (178, 657)], X); om4(g, c, 174, [(5, 660.6), (6, 662), (6, 664), (3.4, 665), (3.4, 667.4), (0, 669)], u, HOUT, 6); romp(g, c, 4, [(172, 668.6), (172, 670)], HOUT, u=u, hol=92); wanden(g, c, 178, kam_4, u=u)
    straal(g, c, lambda h: pl(h, acro_162(-1, 253, 661), 1.2, 2.4, LOOD), u=u)
    wanden(g, c, R, lambda h: console_47(h, [-90, -54, -18, 18, 54, 90], [(20, 669), (80, 669), [(80, 669), (74, 675), (68, 671.4), (61, 674), (53, 671.6), (45, 675), (36, 671.6), (28, 676)], (20, 677)], 5, HOUT), u=u)
    gat = unary_union([Polygon([(-1, 691), (1, 691), (1.6, 681), (0, 679), (-1.6, 681)]), Point(0, 697.4).buffer(1.9, 5), *[box(a-.6, 703, a+.6, 707.4) for a in (-2.4, 0, 2.4)]]); wanden(g, c, 119, lambda h: [zoom_4(h, -119, 119, 16, 674, 713, gat), pl(h, box(-119, 669.6, 119, 674.4), 1, 4), *[pl(h, box(x-4, 671.6, x+4, 674), 1.8, 1) for x in range(-108, 109, 36)]], u=u)
    om4(g, c, 87.4, [(9, 907.6), (9.4, 909.4), (7, 911), (5, 914), (3, 916), (2.4, 922), (5.4, 923), (5.4, 926), (1, 928)], u, HOUT, 8); wanden(g, c, 89.8, lambda h: h.tanden(-90, 90, 916.6, 921.4, 28, 0, 1.6, .5, HOUT), u=u)
    om4(g, c, 87.4, [(0, 1054.6), (2.6, 1056), (4, 1057.6), (4, 1060)], u, HOUT, 8); kern4(g, c, 91, 1059, 1075, u); om4(g, c, 91, [(0, 1073), (3, 1074.6), (3.4, 1078), (6.6, 1081), (6.6, 1086)], u); kern4(g, c, 97.4, 1085, 1151, u)
    for t in (1, -1): dakvlak(g, [(c-159, u, 1098), (c+157, u, 1098), (c+157, u+t*101, 1151), (c-159, u+t*101, 1151)], 6, HOUT, (10, 6.4, 'recht'))
    romp(g, c, 4, [(18, 616), (23, 623), (23, 629)], LOOD, u=u); hals(g, c, u, [(17, 617), (12, 611), (9, 602), (8, 592), (8, 584)], LOOD, 3)


# --- Fig. 3a en 4a: de halve doorsneden -------------------------------------------------------
def sn(g, v, d=46, mat=HOUT):
    """Een doorgezaagd stuk: het kopse vlak vooraan, het hout loopt `d` naar achteren door."""
    v = g.vorm(v); g.vlak(v, 0, 1.2, KOPS, klein=.5); g.vlak(v.buffer(-.02), -1.2, d, mat, klein=.5)


def fig_3a(g):
    Z = -46                                                             # het achterste raamwerk
    for v in ((471, 593, 487, 608), (471, 645, 487, 661), (471, 827, 485.6, 849), (471, 947, 481.4, 958), (471, 988, 485, 1004), (543, 577, 553.6, 595.6)): sn(g, v)
    sn(g, [(464.6, 612), (469, 612), (469, 952), (464.6, 952)]); sn(g, [(469.4, 662), (474.6, 662), (474.6, 846), (469.4, 846)]); sn(g, [(462, 957), (463.6, 954), (470.4, 952.4), (470.4, 988), (461, 988), (461, 961)]); sn(g, [(456.6, 991), (469, 991), (469, 1036), (456.6, 1036)])
    sn(g, [(458, 648), (469, 648), (469, 680), (465.4, 680), (464.4, 664), (461, 660)]); sn(g, [(463.4, 822), (469, 822), (469, 852), (464.6, 848), (461.6, 842), (461.6, 832)])
    # dak: zink op delen, keper met een gezaagd einde, console en gordijn van lijstwerk
    f = lambda x: 606-(x-380)*.3155; sn(g, [(380, f(380)), (548, f(548)), (548, f(548)+3), (381, f(380)+3)], 60, LOOD); sn(g, [(384, f(384)+3.4), (548, f(548)+3.4), (548, f(548)+8), (385, f(385)+8)], 60)
    pl(g, Polygon([(389, f(389)+8.4), (545, f(545)+8.4), (545, 574), (470, 597), (442, 610), (436, 612), (431, 609), (424, 612), (417, 609.6), (409, 613), (404, 611), (402, 617), (394, 619), (389, 614)]), -6, 9); sn(g, [(460, 603), (471, 598), (471, 612), (460, 612)])
    pl(g, Polygon([(436, 612), (464, 612), (464, 652), (460, 650), (459, 640), (455, 630), (447, 622), (438, 619)]), -4, 7); [bol(g, x, y, r, r, hoog=2, uit=-4, mat=HOUT) for x, y, r in ((444, 616, 2.4), (453, 620, 3), (459, 629, 2.6), (461, 640, 1.8))]
    # wat er achter de snede in het zicht ligt
    pl(g, box(466, 612, 556, 1036), Z-9, 4)
    for v in (box(471, 597, 487, 1036), box(487, 593, 554, 608), box(487, 645, 554, 661), box(523, 611, 533.6, 645), box(487, 827, 554, 849), box(487, 988, 554, 1004), box(548, 553, 554, 612)): pl(g, v, Z if v.bounds[0] > 480 else Z-.3, 8)
    pl(g, box(487, 662, 491, 827), Z-3, 5); pl(g, box(487, 662, 554, 667), Z-2, 5)
    for a, e in (((487, 874), (554, 919)), ((487, 960), (554, 919))): pl(g, lat(a, e, 17).intersection(box(487, 849, 554, 988)), Z-1 if a[1] < 900 else Z-1.4, 6)
    for a, e in (((487, 1036), (554, 1008)),): pl(g, lat(a, e, 9).intersection(box(487, 1004.4, 554, 1040)), Z-1, 6)
    pl(g, box(538, 734, 554, 769), Z+3, 3); pl(g, box(543.6, 1018, 554, 1039), Z+3, 3)
    for x, y in ((478.4, 870), (478.4, 968)): g.knop(x, y, 3.2, [(0, 0), (0, 1), (1, 1.6), (3, 1.8)], Z+.2, HOUT)
    halfrond(g, 554, Z+22, [(6, 553), (6, 548), (3.4, 545), (5, 540), (5, 536), (3, 533), (3, 528), (4.8, 524), (2.6, 518), (2.4, 506), (.6, 492)], -1)


def halfrond(g, c, u, P, s, mat=LOOD):
    """De linker (-1) of rechter (1) helft van een gedraaide spits, op de as doorgezaagd; het zaagvlak staat opzij."""
    q = vloei([(y, r) for r, y in P], 3); rondom_as(g, c, u, 0 if s > 0 else 180, lambda: gedraaid(g, c, u, [(max(.05, r), y) for y, r in q], (0, 0, 2), 0, mat))


def fig_4a(g):
    Z = -46
    for v in ((626, 547, 640.4, 566), (650, 554, 663, 566.6), (625, 622, 642, 640), (625, 773, 640, 790), (625, 963, 638, 982)): sn(g, v)
    sn(g, [(640.6, 588), (659, 588), (659, 594), (652, 599), (651, 622), (648, 641), (640.6, 641)]); sn(g, [(637.6, 641), (641.6, 641), (641.6, 772), (637.6, 772)]); sn(g, [(640.6, 780), (651, 780), (651, 806), (647, 812), (643, 818), (640.6, 818)]); sn(g, [(637, 818), (640.6, 818), (640.6, 958), (637, 958)]); sn(g, [(638.4, 958), (642, 960), (644, 970), (649.6, 978), (649.6, 989), (638.4, 989)]); sn(g, [(645, 989), (649.6, 989), (649.6, 1037), (645, 1037)]); sn(g, [(637, 1025), (645, 1025), (645, 1037), (637, 1037)])
    for x, d in ((644, 2.6), (648, 4)): pl(g, box(x, 641, x+2, 780), -4+d-2, 40)
    f = lambda x: 520+(x-570)*.2645; sn(g, [(570, f(570)), (725, f(725)), (724, f(724)+4), (570, f(570)+4)], 60, LOOD); sn(g, [(570, f(570)+4.4), (724, f(724)+4.4), (721, f(721)+8), (570, f(570)+8)], 60); sn(g, [(663.4, 556), (668, 557), (668, 605), (665.6, 608), (663.4, 605)])
    pl(g, Polygon([(570, 529), (722, 569), (714, 576), (706, 573), (700, 569), (690, 571), (681, 566), (672, 568), (668, 562), (570, 537)]), -6, 9)
    pl(g, Polygon([(556, 528), (570, 528), (642, 547), (642, 1036), (556, 1036)]), Z-9, 4); sn(g, [(642, 582.6), (663, 582.6), (663, 588), (642, 588)])
    for v in (box(619, 548, 640, 1030), box(556, 562, 619, 582.6), box(642, 562, 663, 582.6), box(556, 623, 619, 640), box(556, 773, 619, 790), box(556, 963, 619, 982)): pl(g, v, Z if v.bounds[0] != 619 else Z-.3, 8)
    # gebogen schoren boven, kruisschoren onder, met een toognagel in elke pen
    A = [(566, 636), (579, 641), *vloei([(579, 641), (594, 652), (606, 667), (613, 684)], 4), (624, 694), (633, 685), (620, 671), (590, 642), (584, 635), (577, 626)]; pl(g, Polygon(A).buffer(0), Z+1.4, 5); pl(g, Polygon([(x, 1403-y) for x, y in A]).buffer(0), Z+1.4, 5)
    for a, e in (((627, 802), (560, 876)), ((560, 880), (626, 957))): pl(g, lat(a, e, 13).intersection(box(556, 780, 636, 970)), Z+(1.4 if a[1] < 850 else 1), 6)
    for x, y in ((576, 636), (627, 685), (576, 768), (627, 718), (627, 806), (623, 956)): g.knop(x, y, 2, [(0, 0), (0, .8), (.8, 1.2), (2, 1.4)], Z+1.6, HOUT)
    pl(g, box(556, 689, 572, 724.6), Z+3, 3)
    for h_ in (0, 18): pl(g, lat((556, 1001+h_), (640, 1039+h_), 4).intersection(box(556, 990, 640, 1040)), Z+2, 5)
    halfrond(g, 556, -20, [(26, 520), (18, 516), (12, 507), (9, 497), (8, 488)], 1); [g.knop(x, y, 2.4, [(0, 0), (0, 1.4), (1, 2), (2.4, 2)], Z+.4, STAAL) for x, y in ((617.4, 556), (617.4, 608))]


# --- Fig. 5: een klok in een geveltop ---------------------------------------------------------
C_5, L_5 = 553., [(0, 1141), (484, 1291.5)]


def vierpas(x, y, r, n=4, a=0.): return unary_union([Point(x+r*.5*math.sin(w), y-r*.5*math.cos(w)).buffer(r*.44, 10) for w in (math.radians(a)+2*math.pi*i/n for i in range(n))]+[Point(x, y).buffer(r*.34, 8)])


def tracering_5(g, u):
    """Het opengewerkte vierkant om de klok: rondom een ring liggen in elke hoek een vierpas in een kring en dunne spaken."""
    y0 = 1276; D = []; vak = box(-78, -80, 78, 80)
    for s in (-1, 1):
        for t in (-1, 1):
            m = lambda *P: LineString([(s*x, t*y) for x, y in P]); kr_ = Point(s*55.6, t*57.4)
            D += [kr_.buffer(16, 14).difference(vierpas(s*55.6, t*57.4, 13.4, 4)), m((44, 46), (39, 41)).buffer(1.2), m((66, 69), (78, 80)).buffer(1.4), *[(m(*[(q, p) if k else (p, q) for p, q in P])).buffer(1.3, cap_style=2) for k in (0, 1) for P in (((78, 80), (6, 62)), ((6, 80), (38, 59.6)), ((68, 66), (74, 40)))]]
    return translate(unary_union(D).intersection(vak).difference(Point(0, 0).buffer(58, 24)), C_5, y0)


def zijveld_5(g, s, u):
    """Het driehoekige veld naast de klok: een vierpas en een driepas in ringen, met een open punt ernaast."""
    V = onder_dak(C_5, L_5, 25, 0).intersection(box(234, 0, 449.6, 1266)); V = max(delen(V), key=lambda d: d.area); a = Point(419, 1237).buffer(24, 20).difference(vierpas(419, 1237, 21.6)); b = Point(379.6, 1243.4).buffer(16.4, 16).difference(vierpas(379.6, 1243.4, 14, 3, 270)); bin_ = V.buffer(-5, join_style=2)
    q = unary_union([a, b, V.difference(bin_), LineString([(398, 1259), (404, 1253)]).buffer(1.3), LineString([(362, 1262), (369, 1254), (366, 1244), (360, 1236)]).buffer(1.5), LineString([(438, 1220), (446, 1212)]).buffer(1.3), LineString([(438, 1254), (446, 1262)]).buffer(1.3), LineString([(392, 1230), (400, 1224)]).buffer(1.3)]).intersection(V)
    f = (lambda v: v) if s < 0 else (lambda v: Polygon([(2*C_5-x, y) for x, y in v.exterior.coords], [[(2*C_5-x, y) for x, y in r.coords] for r in v.interiors]))
    for d in delen(q): pl(g, f(d), u, 5)
    for d in delen(V.difference(V.buffer(-3.2, join_style=2))): pl(g, f(d), u+3, 4)


def steunklos(g, x, b, y0, y1, U, uit):
    """Een korbeel haaks op de wand: een blok met een hangend blad vooraan, dat met een holle bocht naar de wand terugloopt."""
    h = y1-y0; dwarsklos(g, x, b, [(0, y0), (U, y0), (U, y0+h*.44), *[(uit+(U-uit)*(1-math.sin(w)), y0+h*.44+h*.5*(1-math.cos(w))) for w in (math.pi/2*i/10 for i in range(1, 11))], (uit, y1), (0, y1)], HOUT)
    pl(g, box(x-b/2-1.2, y0+h*.11, x+b/2+1.2, y0+h*.14), U+1.4, 6); pl(g, box(x-b/2-1.2, y0+h*.41, x+b/2+1.2, y0+h*.44), U+1.4, 6)
    for a, w, l, d in ((0, 2.6, h*.12, 180), (-3.4, 1.8, h*.07, 205), (3.4, 1.8, h*.07, 155)): bol(g, x+a, y0+h*(.28 if not a else .23), w, l*.6, l, draai=d-180, hoog=2.4, uit=U, punt=1, mat=HOUT)
    bol(g, x, y0+h*.18, 4, 2.2, hoog=2, uit=U, mat=HOUT)


def fig_5(g):
    c, U = C_5, 46; K = lambda v: v.intersection(onder_dak(c, L_5, 24.6, 0)); X = lambda s, a: c+s*a
    # het dak: zink op beschot, gordingen naar de wand, sporen met windveren vooraan
    for s in (-1, 1):
        dakvlak(g, [(c, U+6, 1141), (X(s, 484), U+6, 1291.5), (X(s, 484), -60, 1291.5), (c, -60, 1141)], 4, LOOD)
        for a in (120, 235, 352, 462): y = 1141+a*.311+5; balk(g, X(s, a)-5, X(s, a)+5, [(-50, y), (U-10, y), (U-10, y+14), (-50, y+14)], HOUT)
        # bekroning: hogels, uit de plaat getrokken
    pl(g, strook_dak(c, L_5, 5.4, 23.4), U, 14); pl(g, strook_dak(c, L_5, .6, 5.6), U+5, 20); pl(g, strook_dak(c, L_5, 2, 4), U+6.4, 3); pl(g, K(strook_dak(c, L_5, 23, 28)).intersection(box(c-330, 0, c+330, 999)), U-4, 8)
    m_ = lambda v: Polygon([(2*c-x, y) for x, y in v.exterior.coords]); onder_ = Polygon([(60, 1141+493*.311+2), (c, 1143), (c, 900), (60, 900)])
    hog = Polygon(vl((134, 1280), (136, 1270), [(136, 1270), (133, 1264), (134.6, 1257)], (138, 1262.6), [(138, 1262.6), (143, 1262), (147.6, 1258.6)], (147, 1263), [(144, 1267), (151, 1265.6), (157, 1259), (160.6, 1249), (165, 1242.6), (172.6, 1240.4)], (174, 1236), [(174, 1236), (178, 1236.4), (182.6, 1233.6)], [(179, 1239), (179.6, 1244), (182.4, 1250), (181.6, 1257)], (187.6, 1255), (189, 1270))).buffer(0).intersection(onder_)
    oog = Polygon(vl([(163, 1264), (163.6, 1254), (168, 1247), (173.6, 1246), (178, 1250), (178.4, 1256), (174, 1259)])).buffer(0)
    for a in (0, 89, 178, 260):
        for w in (translate(hog, a, -a*.311), m_(translate(hog, a, -a*.311))): pl(g, w, U+3, 4)
        for w in (translate(oog, a, -a*.311), m_(translate(oog, a, -a*.311))): rand_78(g, w, 1.6, U+3, 1.1, HOUT)
        for s in (-1, 1): bol(g, X(s, 553-a-171), 1253.4-a*.311, 2, 3.4, draai=s*-24, hoog=2, uit=U+3, mat=HOUT); bol(g, X(s, 553-a-157), 1262-a*.311, 1.2, 4, draai=s*-52, hoog=1.4, uit=U+3, punt=1, mat=HOUT)
    krul_ = unary_union([Point(520, 1131).buffer(18, 14), Point(534, 1110.4).buffer(8, 10), Point(495.4, 1143).buffer(8.4, 10), Polygon([(541.4, 1112), (541.4, 1160), (484, 1170), (497, 1136), (522, 1113)])]).difference(unary_union([Point(545, 1120).buffer(6), Point(504, 1129).buffer(3.4), Point(489, 1156).buffer(3)])).intersection(onder_).intersection(box(0, 0, 542.8, 9e3))
    for w in (krul_, m_(krul_)): pl(g, w, U+3, 5)
    for s in (-1, 1):
        kring(g, X(s, 33), 1131, 17.4, 13.6, U+3, 2, HOUT)
        for a, y, r in ((19, 1110.4, 7.4), (57.6, 1143, 7.8)): schijf(g, X(s, a), y, [(r, 0), (r, 1.8), (r*.76, 2.4), (r*.6, .8), (r*.4, .8), (r*.3, 2.2), (0, 2.8)], U+3, HOUT, 1)
    for s in (-1, 1): bol(g, X(s, 33), 1131, 2.4, 2.4, hoog=2.4, uit=U+3, mat=HOUT); [bol(g, X(s, 33)+7.4*math.cos(w), 1131+7.4*math.sin(w), 1.7, 4, draai=90+math.degrees(w), hoog=1.8, uit=U+3, mat=HOUT) for w in (math.pi/3*i for i in range(6))]
    # makelaar met pinakel
    pl(g, box(c-10, 1122, c+10, 1186), U+7, 20); [pl(g, box(c-7.6+5.2*i, 1127, c-4.6+5.2*i, 1180), U+8, 2) for i in range(4)]; g.kroon(c-10, c+10, 1124, 'r1.4+1 o2+2 r1.6', U+7, diep=13-U, mat=HOUT, links=2, rechts=2)
    hals(g, c, U-3, [(11, 1119), (7, 1116), (6, 1111), (9, 1107), (7.6, 1103), (5, 1101), (6, 1098), (14, 1096), (13, 1092), (5, 1089.6), (4, 1086), (6.4, 1080), (6.8, 1072), (4.6, 1056), (3, 1045), (.6, 1042)], HOUT)
    # stijlen, trekbalken en onderregel van het klokvak
    for s in (-1, 1): pl(g, K(box(X(s, 95)-8, 1150, X(s, 95)+8, 1364)), U+1.6, 15); pl(g, K(box(min(X(s, 103), X(s, 372)), 1267, max(X(s, 103), X(s, 372)), 1279)), U, 13); zijveld_5(g, s, U-3)
    pl(g, box(c-104, 1362, c+104, 1378), U+3, 16); pl(g, box(c-104, 1378, c+104, 1381), U+1, 12); pl(g, K(box(c-88, 1176, c+88, 1190)), U+.6, 12); pl(g, box(c-88, 1187, c+88, 1190.6), U+3, 4)
    V = box(c-86.4, 1191, c+86.4, 1361); rand_(g, V, [(0, 0), (0, 5), (2.4, 5), (4, 2.6), (6.4, 2.2), (7.4, 3.4), (8.6, 1), (8.6, 0)], U-6, 1, HOUT, 1)
    pl(g, tracering_5(g, U), U-3, 5, klein=.6)
    for v in (box(c-4.6, 1196, c+4.6, 1219), box(c-4.6, 1333, c+4.6, 1357)): pl(g, v, U-1, 6)
    for s in (-1, 1): pl(g, box(min(X(s, 58), X(s, 80)), 1270.6, max(X(s, 58), X(s, 80)), 1281.4), U-1, 6); pl(g, Polygon([(X(s, 57), 1276), (X(s, 61), 1272.6), (X(s, 77), 1272.6), (X(s, 81), 1276), (X(s, 77), 1279.4), (X(s, 61), 1279.4)]), U+.6, 2)
    klok(g, c, 1276, 62, 52.6, (33, 44), [(352, 42), (90, 40)], U-3, 5)
    for i in range(4): w = math.pi/2*i; [bol(g, c+48*math.sin(w)+a*math.cos(w), 1276-48*math.cos(w)+a*math.sin(w), 1.2, 2.8, draai=math.degrees(w)+a*14, hoog=.8, uit=U-3, mat=ZWART) for a in (-2.4, 0, 2.4)]
    # de wand van staande delen met een gekruiste rand, onderaan ongelijk afgebroken
    r = random.Random(5); g.vlak(K(box(86, 1160, 1024, 1392)), -3, 6, HOUT); x = 86.
    while x < 1023:
        b = 13.4; e = min(x+b, 1024); m = abs((x+e)/2-c); y1 = 1494 if m < 104 else 1398+r.random()*(44 if m < 330 else 30); y0 = 1141+(m+b/2)*.311+18; pl(g, box(x+.4, y0, e-.4, y1), 0, 3); x += b
    for a, e in ((86, c-104), (c+104, 1024)):
        for y in (1361, 1380): g.vlak((a, y-1.5, e, y+1.5), 3, 0, HOUT)
        n = round((e-a)/16.8); b = (e-a)/n
        for i in range(n): q = box(a+b*i, 1362, a+b*(i+1), 1379); g.vlak(lat((a+b*i, 1362), (a+b*(i+1), 1379), 2).intersection(q), 1.8, 0, HOUT); g.vlak(lat((a+b*i, 1379), (a+b*(i+1), 1362), 2).intersection(q), 2.2, 0, HOUT); g.vlak((a+b*i-.8, 1362, a+b*i+.8, 1379), 2.5, 0, HOUT)
    for s in (-1, 1): steunklos(g, X(s, 353), 18, 1279, 1396, U-2, 8)
    for x in (c-95, c-2, c+95): steunklos(g, x, 16, 1381, 1495, U, 12)
    for x in (505, 596.5):
        V = box(x-26, 1398, x+26, 1492); rand_(g, V, [(0, 0), (0, 2.4), (2, 3), (4, 1.4), (6, 2.2), (8, .8), (8, 0)], 0, 1, HOUT, 1); P = Polygon([(x-16, 1482), *[(x-16*math.cos(w), 1424-14*math.sin(w)) for w in (math.pi*i/14 for i in range(15))], (x+16, 1482)]); rand_78(g, P, 1.6, 0, 1.2, HOUT)
        for a in (-1, 1): [bol(g, x+a*t, y, 1.5, l, draai=a*d, hoog=1.4, uit=0, punt=1, mat=HOUT) for t, y, l, d in ((4, 1474, 6, 30), (8, 1477, 5, 70), (3, 1466, 5, 10), (9, 1418, 4, 40))]


@blad(B_162, 'Klokketorens', (-28, 12), 1555)
def _(b, H):
    g = Gevel(b, H, B_162)
    for f in (fig_1, fig_2a, fig_2b, fig_3, fig_4, fig_3a, fig_4a, fig_5): f(g)
