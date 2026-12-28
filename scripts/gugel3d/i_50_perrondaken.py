"""Gugel, plaat V.15: perrondaken, ijzeren kappen op gegoten kolommen."""
from i_49_marquisen import *
from loof import acanthus as blad_loof

B_50 = '083L'
BOOG_1 = (805.9, 2597.5, 1650.3)


def kruis_15(g, c, u, R, a, k, P, mat=STAAL):
    """Leden om een kolom: P = [(uitsprong, y), ...] van boven naar beneden. De plattegrond is een kruis met afgeschuinde inspringende hoeken, of met k = 0 een achtkant."""
    V = [(R, -a), (R, a), (k, a), (a, k), (a, R), (-a, R), (-a, k), (-k, a), (-R, a), (-R, -a), (-k, -a), (-a, -k), (-a, -R), (a, -R), (a, -k), (k, -a)] if k else [(R, -a), (R, a), (a, R), (-a, R), (-R, a), (-R, -a), (-a, -R), (a, -R)]
    s = R/33; V = [(c+x, -u-d) for x, d in V]; q = omtreklijn(P)[::-1]; i = min(0, min(v for v, _ in q))-3*s; d = [(v, g.H-y) for v, y in q]+[(i, g.H-q[-1][1]), (i, g.H-q[0][1])]; d = [e for j, e in enumerate(d) if math.dist(e, d[j-1]) > .005]
    g.zet(mat, 5, [round(v, 2) for p in V for v in p], 1, [round(v, 2) for e in d for v in e]); recht_15(g, Polygon(V).buffer(i+.5*s, join_style=2), q[-1][1], q[0][1], mat)


def recht_15(g, v, y0, y1, mat=STAAL):
    """Een rechtop staand lichaam met de plattegrond v = [(x, diepte), ...]."""
    for p in delen(v if hasattr(v, 'geom_type') else Polygon(v)):
        for e in ([p] if not p.interiors else stukken_(p)): g.zet(mat, 2, round(g.H-y1, 2), round(g.H-y0, 2), [round(w, 2) for q in list(e.exterior.coords)[:-1] for w in q])


def moer_15(g, x, y, r, u, h=3., a0=30, bout=1):
    """Een zeskante moer met het boutgat."""
    g.vlak([(x+r*math.cos(math.radians(a0+60*i)), y+r*math.sin(math.radians(a0+60*i))) for i in range(6)], u+h, -u, STAAL)
    if bout: schijf(g, x, y, [(r*.62, 0), (r*.62, h*.5), (r*.4, h*.5), (r*.34, h*.9), (.2, h)], u+h, STAAL)


def bol_15(g, x, y, r, u, h=None): bol(g, x, y, r, r, hoog=r*.7 if h is None else h, uit=u, mat=STAAL)


def boog_15(w, x0, x1, n=60):
    """De boogligger: punten op w mm boven den ondersten rand, van x0 tot x1."""
    c, Y, R = BOOG_1; return [(x, Y-math.sqrt((R+w)**2-(x-c)**2)) for x in [x0+(x1-x0)*i/n for i in range(n+1)]]


def klink_15(g, x, y, r, u, graden=0, h=None):
    """Een halfronde klinknagelkop op het vlak door (x, y); graden is de helling, met de klok mee (180 is ondersteboven)."""
    h = h or .82*r; rondom(g, x, y, graden, lambda: gedraaid(g, x, u, [[(max(.05, r*math.cos(math.radians(t))), y-h*math.sin(math.radians(t))) for t in range(90, -1, -10)], (r, y+.6)], None, 0, STAAL))


def golf_15(g, p, q, h, steek, voor, achter, dik=1.5, mat=LOOD, n=22):
    """Een plaat gegolfd zink van p naar q, h hoog; aan den voorkant is hij in een dal afgesneden."""
    m = max(4, round((voor-achter)/steek*n)); w = [(-voor+(voor-achter)*i/m, g.H-p[1]-dik/2-(h-dik)*(1+math.cos(2*math.pi*(voor-achter)*i/m/steek))/2) for i in range(m+1)]; L = math.dist(p, q); v = LineString(w).buffer(dik/2, cap_style=2, quad_segs=4).simplify(.01)
    doe = lambda: g.zet(mat, 1, round(p[0], 2), round(p[0]+L, 2), [round(e, 2) for c in list(v.exterior.coords)[:-1] for e in c]); a = math.degrees(math.atan2(q[1]-p[1], q[0]-p[0])); rondom(g, *p, a, doe) if abs(a) > .01 else doe()


def glasdak_15(g, p, q, d, b, voor, achter, n=3):
    """Een strook glas van p naar q, d dik, met n glasroeden van b hoog er onder."""
    g.vlak(lood_49(p, q, 0, d), voor, -achter, GLAS)
    for i in range(n): u = voor-(voor-achter-2.4)*i/max(1, n-1); door_49(g, lood_49(p, q, d, d+b), u, u-2.4, STAAL)


# figuur 1: de kap van het groote perron
def kolom_15(g, c, s, F, midden, y1=470):
    """De gegoten kolomkop. Alle maten zijn die van figuur 1b; F geeft de hoogte en s de schaal in de breedte."""
    f = lambda P: [[(v*s, F(y)) for v, y in e] if isinstance(e, list) else (e[0]*s, F(e[1])) for e in P]; k8 = lambda P: kruis_15(g, c, 0, 22*s, 14*s, 0, f(P)); k16 = lambda P: kruis_15(g, c, 0, 33*s, 20*s, 26*s, f(P))
    k8([(14, 162.6), (15.6, 164), (15.6, 170), (14, 171), (14, 172.6), [(12, 173), (6.6, 177), (3, 182), (1.6, 188)], (3, 188.6), (3, 190.6), (1.4, 191.4), (1.4, 194), (3, 194.6), (3, 197), (1.4, 198), [(4, 199), (5, 201.4), (4, 204)], (1.6, 205), (1.6, 206.6), (0, 207)])
    q = lambda *P: [(c+x*s, -u*s) for x, u in P]; acht = Polygon(q((22, -14), (22, 14), (14, 22), (-14, 22), (-22, 14), (-22, -14), (-14, -22), (14, -22))); recht_15(g, acht.difference(Polygon(q((-12.5, 9), (12.5, 9), (12.5, 40), (-12.5, 40)))), F(409), F(207)); [recht_15(g, Polygon(q((a-.9, 13), (a+.9, 13), (a+.9, 24), (a-.9, 24))), F(409), F(207)) for a in (-15.6, 15.6)]
    # de kraagstukken onder de consoles
    for m in (-1, 1): rond_ = f([(.6, 355), [(3, 355.4), (12, 356), (13.2, 359.6), (11.6, 363)], (7, 364.6), [(5.4, 366), (3.6, 369), (3, 372.6)], (.6, 375), (0, 375.4), (0, 387), (.7, 387.4), (.7, 388.8), (0, 389.2), (0, 403), (.8, 403.4), (.8, 405), (0, 405.4), (0, 409)]); X = c+m*31.4*s; W = [(v, y) for v, y in omtreklijn(rond_)]; v = [(X+m*a, y) for a, y in W]+[(c+m*20*s, W[-1][1]), (c+m*20*s, W[0][1])]; g.zet(STAAL, 0, round(-13*s, 2), round(13*s, 2), [round(e, 2) for x, y in v for e in (x, g.H-y)])
    # band, kapiteel en het begin van de gecanneleerde schacht
    k16([(1.4, 408), [(2.6, 408.6), (3, 410), (2.6, 411.6)], (1.4, 412), [(0, 413), (1, 417), (3, 420.6), (5, 423)], (5.6, 424), (5.6, 426), [(7, 427), (7.6, 428.6), (7, 430)], (5, 431), (4, 432)]); k16([[(3.6, 432), (1.4, 436), (.2, 442), (0, 449)]])
    for a in (0, 90, 180, 270):
        def blad():
            u = 33*s; h = F(449)-F(432)
            def loof():
                blad_loof(g, c, F(431), F(448.6), 17*s, .3, 3, STAAL)
                for m in (-1, 1): steel(g, vloei([(c+m*14.6*s, F(448.6)), (c+m*13.6*s, F(441)), (c+m*10*s, F(435)), (c+m*5.4*s, F(433.4)), (c+m*5*s, F(436.6))], 5), 1.3*s, .8*s, .3, 1.2, STAAL); bloemblad(g, c+m*10.4*s, F(448.8), h*.72, 5*s, m*9, 1.9*s, .3, .8, STAAL); bloemblad(g, c+m*15.6*s, F(448.8), h*.6, 4*s, m*6, 1.6*s, .3, .8, STAAL)
            leun_48(g, u, F(449), .2, loof); bol_15(g, c, F(429.4), 2.6*s, u+6.6*s, 2.4*s); [bol(g, c+m*3.6*s, F(433), 2.6*s, 2*s, hoog=2.6*s, uit=u+4.6*s, mat=STAAL) for m in (-1, 0, 1)]
            [bol(g, c+m*21.6*s, F(434.4), 2.6*s, 3.4*s, hoog=3*s, uit=u+3*s, mat=STAAL) for m in (-1, 1)]
            rod = F(454.6); steel(g, [(c-15*s, rod), (c+15*s, rod)], 2.6*s, 2.6*s, u+.7*s, 1, STAAL); [bol_15(g, c+m*15.6*s, rod, 3*s, u+.7*s, 2.8*s) for m in (-1, 1)]
        rondom_as(g, c, 0, a, blad) if a else glad(g, blad)
    k16([(0, 449), (.7, 449.4), (.7, 451), (.7, 459), (1.6, 459.6), (1.6, 461)]); schacht_15(g, c, 0, 33*s, F(461), F(y1)); midden()


def schacht_15(g, c, u, R, y0, y1):
    """De kruisvormige schacht met groeven in de vier vlakken."""
    a, k = R*20/33, R*26/33; n = 5; b = R*13.4/33; w = b/n*.92; f = .58*w; r = (w*w+f*f)/2/f; h = math.asin(w/r); e = lambda m: [(-b+b*(2*i+1)/n+r*math.sin(t), R-r*math.cos(t)+r-f) for i in range(n) for t in [h*(j/6-1) for j in range(13)]][::-1]; Z = [(a, k), (a, R), *e(0), (-a, R), (-a, k)]; P = []
    for q in range(4): w = -math.pi/2*q; P += [(x*math.cos(w)-d*math.sin(w), x*math.sin(w)+d*math.cos(w)) for x, d in Z][::1 if q >= 0 else 1]
    h = Polygon([(c+x, -u-d) for x, d in P]); recht_15(g, h if h.is_valid else h.buffer(0), y1, y0)


def console_15(g, ver=1e3, relief=1):
    """De doorbroken console onder den ligger, met lijstwerk, ranken en een krul; `ver` is waar de tekening ophoudt."""
    K = box(700, 100, ver, 400); on = lambda x, y: y-.1155*(x-801); Z = [(816.5, 357), (816.5, 335), (819, 315), (824, 297), (832, 281), (845, 263), (860, 248), (880, 234), (900, 224), (920, 217), (944, 212)]; B = vloei(Z, 6); U = 0
    def p(v, d): plaatje(g, (box(*v) if isinstance(v, tuple) else v if hasattr(v, 'geom_type') else Polygon(v)).buffer(0), d, U, STAAL, K)
    for y0, y1, x1, d in ((207, 209, 967, 15), (209, 213, 966, 9), (213, 215, 965, 13), (215, 218.6, 963, 10), (218.6, 221.4, 941, 12)): p([(800, on(800, y0)), (x1, on(x1, y0)), (x1, on(x1, y1)), (800, on(800, y1))], d)
    boog = LineString(B); vol = Polygon([(806, 221), (941, on(941, 221)), (944, 212), *B[::-1], (806, 357)]).buffer(0); p(boog.buffer(6.4, single_sided=True, cap_style=2).intersection(box(800, 150, 946, 357)), 8); p(boog.buffer(2.6, single_sided=True, cap_style=2).intersection(box(800, 150, 946, 357)), 12)
    p((800, 212, 806.6, 357), 9); p((800, 214, 802, 357), 12); p((805, 219, 806.8, 340), 11); p([(938, on(938, 220)), (942, on(942, 220)), (946, 212), (944.6, 208), (940.6, 209)], 12); p([(903, 212.6), (936, 207.6), (936.6, 204), (806, 219.6), (806, 223)], 9)
    veld = vol.difference(boog.buffer(6, single_sided=True, cap_style=2)).difference(box(700, 100, 806, 400)); p(veld.buffer(.6), 3)
    if ver > 960:
        p([(963, on(963, 207)), (967, on(967, 207)), (965.6, 188), (961, 191), (957.6, 192.6), (957, 196), (960.6, 199), (959.4, 202), (951, 205), (946, 204), (944, 190.6)], 11); w = [(961, 196), (962.6, 203), (966, 210), *voluut(953.4, 214, 12.4, 1, 350, 1.55, 40, .24)]; strip(g, w, 3.4, 9, U); p(Point(953.4, 214).buffer(3.4), 12); p(Point(954, 213).buffer(9.6), 3)
    if not relief: return
    k = Klei((806, 208, 902, 318), .42); k.beperk(veld.buffer(-.5)); V = lambda *P: vloei(list(P), 6)
    k.streng(V((810.4, 315), (811.4, 304), (818, 293), (830, 279), (842, 266), (849.6, 251), (847, 235.6), (834, 227), (820, 229), (812, 240), (813, 253), (822, 261), (833, 259.6), (839.6, 252), (838, 243)), 4.4, 3.4, .5, 3); k.streng(V((848, 242), (857, 229), (868, 222), (881, 217.4), (897, 212.8)), 4.4, 3.2, .5, 1.8); k.streng(V((822, 289), (817, 279.6), (810.6, 281), (811, 288), (815.4, 288)), 4, 3, .5, 2.6); k.streng(V((862, 226), (869, 228.6), (869.6, 234), (865.6, 234.6), (865, 231.6)), 3.6, 2.8, .5, 2.4)
    for w, b in ((V((848, 246), (848, 236), (857, 222), (858, 215)), 9), (V((850, 240), (840, 230), (831, 221), (820, 219)), 9), (V((849, 252), (856, 247), (860, 240), (859, 236)), 8), (V((822, 231), (813, 228), (809, 219)), 8), (V((812, 244), (810, 254), (809, 266)), 7), (V((824, 261), (817, 267), (812, 276)), 8), (V((842, 265), (835, 266), (828, 272), (824, 281)), 8), (V((832, 277), (828, 285), (820, 292), (817, 303)), 8), (V((815, 297), (809.6, 293), (808.6, 286)), 6), (V((811, 308), (812.6, 313), (810.4, 318)), 5), (V((864, 224), (868, 217), (876, 213.6)), 7), (V((872, 220.6), (879, 222), (884, 226), (883, 229)), 7), (V((880, 218), (885, 213), (893, 211)), 5), (V((886, 216), (892, 217.4), (896, 216)), 4.6)): k.blad(w, b, 4, .5, 1.1, .45, .36, 3)
    for t in range(0, 360, 45): e = math.radians(t+20); k.blad([(827.4+2*math.cos(e), 244.6+2*math.sin(e)), (827.4+10.4*math.cos(e), 244.6+10.4*math.sin(e))], 6.4, 4.4, .5, 1, .6, .2, 2)
    k.bol(827.4, 244.6, 3, 3, 5.6, 0, 1); k.klaar(g, 1.4, STAAL, .4, None, 1, 6, 1)
    for m in (-1, 1): [bol(g, x, y, r, r, hoog=2.4, uit=1.5, mat=STAAL) for x, y, r in ((900.4, 211.4, 2.7), (911.4, 208.4, 2.4), (922.4, 205.8, 2), (809.6, 318.6, 2.2), (809.4, 326, 2.2), (808.4, 333.4, 1.6)) if x < ver-3] if m > 0 else 0


def lelie_15(g, c, y, s=1.):
    """De lelie in de ringen van het vries: een breed middenblad en twee omkrullende zijbladen; y is de top."""
    for m in (-1, 1): p = Polygon(vloei([(c+m*x*s, y+a*s) for x, a in ((.6, 14), (1.5, 8), (3.5, 3.4), (4.2, -.2), (6.4, 2), (8.2, 5.2), (11, 7), (12, 10), (11, 13), (9.6, 12.6), (9.6, 10.2), (7.8, 8.8), (5.6, 9.2), (3.8, 11), (2.4, 14.6), (.6, 14))], 4)).buffer(0); plaatje(g, p, 4, 0); [plaatje(g, e, 5.6, 0) for e in delen(p.buffer(-.9)) if e.area > 1]
    v = Polygon(vloei([(c+x*s, y+a*s) for x, a in ((0, -.8), (2.6, .6), (3, 4), (1.6, 9), (.8, 14), (-.8, 14), (-1.6, 9), (-3, 4), (-2.6, .6), (0, -.8))], 4)).buffer(0); plaatje(g, v, 6.4, 0); bol(g, c, y+4.4*s, 2.2*s, 4*s, 8*s, hoog=1.8, uit=3.2, mat=STAAL); plaatje(g, box(c-4.6*s, y+13.4*s, c+4.6*s, y+16*s).buffer(.5), 7, 0)


FLEUR_1 = [(-1.6, 8.4), (-4.6, 12.4), (-9.6, 15.6), (-15.6, 16.2), (-21, 12.6), (-24.2, 5.6), (-23.6, -2.4), (-18.8, -10.8), (-10, -16.4), (0, -18.2)]


def krager_15(g, xe):
    """De uitkragende ligger met zijn siervries; rechts afgesneden bij xe."""
    K = box(700, 0, xe, 400); sch = lambda x, y, h: y-h*(x-801); band = lambda x0, y0, y1, h, d, mat=STAAL: plaatje(g, [(x0, sch(x0, y0, h)), (xe, sch(xe, y0, h)), (xe, sch(xe, y1, h)), (x0, sch(x0, y1, h))], d, 0, mat); h = .118
    glasdak_15(g, (801, 118.4), (xe, sch(xe, 118.4, .121)), 1.8, 2, 16, -70); band(800, 122, 125.4, h, 16); band(810, 160.6, 163.4, h, 13); band(810, 157.6, 160.6, h, 7)
    def vries():
        i = 0
        while 836.3+54.35*i-30 < xe:
            c = 836.3+54.35*i; y = 143.8; w = vloei([(x, a) for x, a in FLEUR_1]+[(-x, a) for x, a in FLEUR_1[::-1][1:]], 6); L = LineString([(c+x, y+a) for x, a in w]); plaatje(g, L.buffer(1.8, cap_style=2), 4, 0, STAAL, K); plaatje(g, L.buffer(.8, cap_style=2), 6.4, 0, STAAL, K)
            if c < xe-2:
                lelie_15(g, c, y-7, 1)
            e = c+27.2
            if e < xe-1:
                plaatje(g, [(e-5.6, y-15), (e-2.6, y-8), (e-2.4, y), (e-2.6, y+6), (e-4.4, y+16.6), (e+4.4, y+16.6), (e+2.6, y+6), (e+2.4, y), (e+2.6, y-8), (e+5.6, y-15)], 3, 0); plaatje(g, vloei([(e-6, y-20.6), (e-3, y-17.4), (e, y-20.8), (e+3, y-17.4), (e+6, y-20.6), (e+4.6, y-13), (e+1.8, y-8), (e-1.8, y-8), (e-4.6, y-13), (e-6, y-20.6)], 3), 6, 0); plaatje(g, (e-4.8, y-1.8, e+4.8, y+1.8), 8, 0, STAAL, K); bol_15(g, e, y+13.6, 2.6, 2)
            i += 1
    helling_48(g, 836.3, -h, vries)
    # het lijf met schijven, de hoekijzers en de klinknagels
    bo, on = lambda x: 167.4-.117*(x-827), lambda x: 192.4-.1665*(x-832); fl = lambda x: 203.6-.16*(x-811); eind = vloei([(822, 160), (823, 167), (829, 172), (833, 180), (831.6, 190), (826, 196), (818, 199), (811, 203)], 5)
    plaatje(g, Polygon([*eind[::-1], (xe, 164-.12*(xe-801)), (xe, fl(xe)), (811, 203.4)]).buffer(0), 3, 0, STAAL, K); plaatje(g, Polygon([(823, 162), (xe, sch(xe, 163, h)), (xe, bo(xe)), (827, 167.4)]).buffer(0), 6, 0); plaatje(g, [(826, on(826)), (xe, on(xe)), (xe, fl(xe)), (811, 203.4), (818, 199)], 6, 0); g.vlak([(811, 202), (xe, fl(xe)-1.6), (xe, fl(xe)+1.8), (811, 205.4)], 10, 10, STAAL)
    x = 826.6
    while x < xe-3: nagels_49(g, [(x, bo(x)-4.6)], 3, 1.7); x += 15.4
    x = 826.6
    while x < xe-3: nagels_49(g, [(x, on(x)+3.4)], 3, 1.7 if x < 1100 else 1.2); x += 15.1
    x = 845.4
    while x < xe-4:
        r = 9.6-(x-845)*.0195; y = (bo(x)+on(x))/2-.4; schijf(g, x, y, [(r+.4, 0), (r+.2, 1.4), (r-1, 1.8), (r-1.6, .9), (.4, 1.2)], 1.5, STAAL) if x+r < xe else 0; x += 2*r+4
    plaatje(g, LineString([(822, 161), *eind[4:]]).buffer(1.3), 6.4, 0); schijf(g, 824.4, 181, [(3.8, 0), (3.6, 1.8), (2.2, 2), (1.8, .8), (.2, .8)], 1.5, STAAL)
    for w, r in (([(803.4, 202), (803, 192), (804.4, 183), (808.6, 176), (814, 173), (819, 170.6), (819, 164)], 1.2), ([(818, 196), (814, 198.4), (808.6, 196), (807, 190), (810, 185.4), (815, 186), (816.6, 190.4), (813.6, 193), (811.4, 190.4)], 1.3), ([(809.6, 185.4), (807.6, 181), (809.6, 179.4), (812, 183), (813.4, 178), (817.6, 176.6)], 1.1)): staven_48(g, [(vloei(w, 5), r, r*.8)], 0)
    plaatje(g, Polygon(vloei([(803.4, 202), (803, 190), (806, 179), (812, 174), (819, 171), (823, 172), (826, 178), (824, 187), (819, 194), (811, 203), (803.4, 202)], 4)).buffer(0), 1.6, 0)


def goot_15(g):
    """De goot tusschen de twee dakvlakken, in doorsnee."""
    a, b = 30, -70
    for v in (Polygon([(752, 159.4), (816, 159.4), (816, 162.8), (740, 162.8), (740, 161)]), Polygon([(752, 124), (755.4, 123), (756, 160), (751, 160)]), Polygon([(752, 123.6), (752, 119), (757.6, 117), (760.4, 118), (760, 122), (756, 128), (754, 134)]), Polygon([(808, 124), (812, 126), (812.6, 146), (816, 158), (812, 160), (804, 160), (808, 152)]), Polygon([(801, 119), (805, 118.6), (812, 122), (818, 125), (815, 131), (811, 134), (808, 128), (801, 123)])): door_49(g, v.buffer(0), a, b)


SNEE_1 = [[(764, 163), (792, 163), (786, 165.4), (782.4, 170), (781.2, 178), (781.2, 192), (784, 197.6), (791, 201), (791, 208), (782, 208), (781, 214), (781, 344), (783, 350), (792, 353), (792, 357.4), (787, 360), (782.6, 366), (782, 370), (782, 388), (785, 394), (791, 398.6), (791, 402.4), (764, 402.4), (764, 398.6), (770, 394), (773, 388), (773, 370), (772.4, 366), (768, 360), (763, 357.4), (763, 353), (773, 350), (775.4, 344), (775.4, 214), (774, 208), (765, 208), (765, 201), (772, 197.6), (775, 192), (775, 178), (773.8, 170), (770, 165.4)],
          [(768, 402.4), (788, 402.4), (786, 410), (782, 415), (777.6, 416.4), (773, 415), (769.6, 410)]]


def midden_1b(g):
    for v in SNEE_1: g.vlak(v, 41, -12, STAAL)
    for x0, x1 in ((767, 774.4), (782, 789)): g.vlak((x0, 209, x1, 352), 14, -9, STAAL)
    nagels_49(g, [(x, y) for x in (770.4, 785) for y in (242, 281.4, 320)], 14, 1.6); g.vlak(Point(777.6, 405.4).buffer(1).union(box(773, 404, 782.4, 406.8)).buffer(.8), 42, -40, STAAL); schil = LineString([(766.4, 404), (767.6, 414), (771, 419.6), (778, 421.6), (784.6, 419.6), (788, 414), (789, 404)]); g.vlak(schil.buffer(1.2), 38, -20, STAAL)


def fig_1b(g, xe=1000, links=734):
    def doe():
        kolom_15(g, 778, 1, lambda y: y, lambda: midden_1b(g)); goot_15(g); krager_15(g, xe); console_15(g)
        zet_49(g, [-1, 0, 0, 2*778, 0, 1, 0, 0, 0, 0, 1, 0], lambda: console_15(g, 2*778-links, links < 700))
        if links > 700:
            for y0, y1, h, a, b, mat in ((118, 121, .11, 15, 70, HOUT), (121, 123, .08, 8, 8, STAAL), (131.6, 135.6, .06, 8, 8, STAAL), (150.4, 152, .08, 5, 5, STAAL), (158, 160.4, .05, 8, 8, STAAL)): g.vlak([(links, y0), (753, y0+h*(753-links)), (753, y1+h*(753-links)), (links, y1)], a, b, mat)
            golf_15(g, (links, 117.8), (753, 115.6), 2.6, 9, 16, -70, .8)
            g.vlak([(links, 123), (751, 124.4), (751, 159), (links, 158)], 2, 2, STAAL)
    zet_49(g, W_49, doe) if xe == 1000 else doe()


def fig_1a(g):
    H = g.H; s, t, d = .39, .41, .4; muur_49(g, box(104.6, 142, 138, 254.6), 7.4, 25, 20, -60)
    # de penant naast de opening, met kozijn en lagen steen
    Y = [254.6, 259, 264.6, 273, 284.6, 299, 333, 367.6, 402, 436.4, 471, 505.6, 543, 581, 619, 626]; [g.vlak((115, a+.5, 138, b-.5), -4, 60, N) for a, b in zip(Y, Y[1:])]; g.vlak((115, 255, 138, 626), -5, 58, MORTEL); [g.vlak((104.6, a+.5, 109.6, b-.5), -4, 60, N) for a, b in zip(Y, Y[1:])]; g.vlak((104.6, 255, 109.6, 626), -5, 58, MORTEL); g.vlak((109.6, 252, 114.8, 626), -1, 40, HOUT)
    g.vlak((138, 254, 141.6, 548), 8, 8, STAAL); plaatje(g, (140.6, 193, 144.6, 302), 9, 0); [bol(g, 146, y, 3.4, 3, hoog=4, uit=0, mat=STAAL) for y in (272.6, 294.6)]; plaatje(g, vloei([(141, 545), (144, 548), (142, 552), (144.6, 556), (143, 561), (141, 565), (140, 560), (140, 548), (141, 545)], 4), 6, 0)
    omtreklijst = [(0, 155.6), [(4, 156.4), (8, 157.6), (9.6, 160)], (11.6, 161.4), [(12.6, 163), (12, 165.6), (9, 168)], (5, 170), (5, 174), (7, 177), (0, 177)]; g.vlak([(138, 155.6), *[(138+v, y) for v, y in omtreklijn(omtreklijst)]], 24, 60, LOOD)
    # het dakvlak tusschen muur en kolom
    def dak():
        for y0, y1, a, b, mat in ((174.8, 177.8, 20, 60, HOUT), (192.6, 194.4, 6, 6, STAAL), (207, 209, 4.4, 4.4, STAAL), (209, 211.6, 7, 7, STAAL), (211.6, 214.4, 4.4, 4.4, STAAL)): g.vlak((138.4, y0, 506, y1), a, b, mat)
        golf_15(g, (138.4, 170.4), (506, 170.4), 2.4, 8, 22, -60, .8, LOOD, 14)
        for x in range(150, 506, 44): g.vlak((x, 172.6, x+4, 174.8), 18, 60, HOUT); g.vlak((x, 177.8, x+4, 181), 18, 60, HOUT)
        V = box(138.4, 181, 506, 192.6); g.vlak(V, 2, 3, HOUT); n = 0
        for x in range(138, 506, 14):
            m = 1 if n % 2 else -1; n += 1; vak = box(x+.4, 181.6, x+13.6, 192).intersection(V)
            for j in range(-3, 6):
                e = LineString([(x+j*3.4-m*8, 195), (x+j*3.4+m*8, 179)]).buffer(1.3, cap_style=2).intersection(vak); e.is_empty or [g.vlak(w, 3.6, 0, HOUT) for w in delen(e) if w.area > 1]
        g.vlak((138.4, 194.4, 506, 207), 1.4, 1.4, STAAL); g.vlak((138.4, 197.6, 506, 198.6), 3, 3, STAAL); [g.vlak((141.6+8.7*i, 194.8, 142.9+8.7*i, 197.8), 3, 0, STAAL) for i in range(42)]
        for i in range(37): schijf(g, 150.6+9.72*i, 203, [(4.5, 0), (4.4, 1), (3.5, 1.2), (3.2, .5), (.3, .7)], 1.4, STAAL) if i < 36 else 0
    helling_48(g, 140, .0972, dak)
    zet_49(g, [s, 0, 0, 517-778*s, 0, d, 0, 0, 0, 0, t, H-228-t*(H-162)], lambda: fig_1b(g, 1198, 590)); zet_49(g, [.376, 0, 0, 143.6-800*.376, 0, d, 0, 0, -.083, 0, t, H-215.6-t*(H-208)+.083*800], lambda: console_15(g))
    # de paal aan het vrije eind, de schacht en het voetstuk
    plaatje(g, vloei([(681, 177), (682.4, 188), (683, 192), (682, 197), (683, 206), (682, 214), (681.6, 224), (680.4, 224), (679.6, 214), (679, 197), (679.4, 190), (681, 177)], 3), 5, 0); g.vlak((679, 191, 683, 221), 12, 60, STAAL)
    R = 33*s; P = lambda L: kruis_15(g, 516.4, 0, R, 20*s, 26*s, L); schacht_15(g, 516.4, 0, R, 354, 567); [P([(0, y-1.6), [(1.1, y-1), (1.4, y), (1.1, y+1)], (0, y+1.6)]) for y in (423.4, 493.4)]
    P([(0, 566), (1.2, 567), (1.2, 578.6), (0, 579)]); P([(0, 579), (.6, 580), [(1.6, 580.6), (2, 582.4), (1.4, 584)], (.6, 584.4), [(.6, 585), (1.4, 587)], (1.8, 588.4), (.8, 589.6), [(0, 591), (.2, 598), (1.2, 604), (2.6, 607.6)], (3.4, 608), (3.4, 610.4), (2.4, 611), (2.4, 612.4), (3.4, 613), (3.4, 614.6), (3, 615), (3, 626)])
    for a in (0, 90, -90): kn = lambda: schijf(g, 516.4, 573, [(3.6, 0), (3.4, 1.4), (2.6, 1.6), (2.2, .6), (.3, .6)], R+1.2, STAAL); rondom_as(g, 516.4, 0, a, kn) if a else kn()
    # het perron, in lagen steen
    g.vlak([(104, 626), (543, 626), (543, 634), (585.6, 638.4), (585.6, 644), (689, 644), (689, 648), (581, 648), (581, 642), (538, 638), (538, 631), (104, 631)], 34, 60, N); g.vlak([(104, 631), (538, 631), (538, 638), (581, 642), (581, 648), (689, 648), (689, 655), (568, 655), (568, 648), (528, 644), (528, 638), (104, 638)], 32, 58, GROND)


def plankolom(g, c, y, R, u):
    """De plattegrond van de kolom: kern met rond gat en vier kistvormige pilasters."""
    f = R/20.6; kern = Polygon([(c+a*f, y+b*f) for a, b in ((13, -8), (13, 8), (8, 13), (-8, 13), (-13, 8), (-13, -8), (-8, -13), (8, -13))]); gat = Point(c, y).buffer(10.4*f, quad_segs=14); g.vlak(kern.buffer(2.4*f, join_style=2), u+3*f, 0, STAAL, [gat]); g.vlak(kern.buffer(2.6*f, join_style=2), u+6*f, 0, STAAL, [kern.buffer(-1.4*f, join_style=2)])
    for q in range(4):
        w = math.pi/2*q; p = lambda a, b: (c+(a*math.cos(w)-b*math.sin(w))*f, y+(a*math.sin(w)+b*math.cos(w))*f); g.vlak([p(-13, -20.6), p(13, -20.6), p(13, -13), p(-13, -13)], u+2*f, 0, STAAL); stomp(g, [p(-13, -20.6), p(13, -20.6), p(9.4, -13.4), p(-9.4, -13.4)][::1], u+2*f, 2*f, .9*f, STAAL)


def fig_1plan(g):
    W = box(105.6, 645.6, 136, 716); g.vlak(W, 22, 0, N); g.vlak((136, 645.6, 141.4, 716), 10, 0, STAAL); g.vlak(Polygon(vloei([(136, 667), (139, 670), (140.4, 676), (140.4, 690), (139, 695), (136, 698)], 4)), 14, 0, STAAL); g.vlak((141.4, 655, 542.4, 716), 3, 3, N); g.vlak((542.4, 655, 584.6, 718), 1.6, 3, N); g.vlak((584.6, 655, 682, 718), 0, 3, N)
    for x in (490.4, 564.4): g.vlak((x-.5, 655, x+.5, 716), 3.6, 0, MORTEL)
    for y in (679, 686.4): [g.vlak((x, y-.6, min(x+6, 676), y+.6), 5, 0, STAAL) for x in [142+8.4*i for i in range(64)] if not (497 < x < 531 or 584 < x < 616)]
    for x in (502, 527.4, 672, 677.6, 680): [g.vlak((x-.6, y, x+.6, min(y+5, 716)), 5, 0, STAAL) for y in [653+7*i for i in range(9)] if not (x < 530 and 664 < y+5 and y < 700)]
    plankolom(g, 515, 683, 15.8, 6); g.vlak((584.6, 667, 614.6, 698), 6, 0, N); kring(g, 599.6, 682.6, 6.6, [(0, 3), (1.4, 3), (1.4, 0)], 6, STAAL, 0)


def fig_1d(g): plankolom(g, 894.4, 412.6, 20.6, 4)


def fig_1c(g):
    """Het vrije eind van den ligger, met den paal en de eindkrul van het vries."""
    h = .085; f = lambda x, y: y-h*(x-912); L = lambda x0, x1, y0, y1, d, mat=STAAL: plaatje(g, [(x0, f(x0, y0)), (x1, f(x1, y0)), (x1, f(x1, y1)), (x0, f(x0, y1))], d, 0, mat); K = box(907, 200, 969, 400)
    glasdak_15(g, (912, 285.4), (966, f(966, 285.4)), 2, 3.6, 16, -40, 2); L(912, 968, 291, 294, 14); L(907, 968, 331.6, 335, 12); L(907, 968, 341, 342.6, 6)
    plaatje(g, [(907, 335), (968, f(968, 335)), (968, 352), (907, 362)], 3, 0); plaatje(g, [(907, 353.4), (968, 344.6), (968, 352), (907, 362)], 6, 0); g.vlak([(907, 360), (968, 350.4), (968, 353.4), (907, 363)], 10, 10, STAAL); nagels_49(g, [(913, 337.6), (927.6, 336.4), (942, 335), (956.6, 334), (914.6, 357), (929.6, 354.4), (944.6, 352), (958.6, 349.8), (965.6, 341)], 3, 2); plaatje(g, [(961.6, 336), (968, 329), (968, 352), (961.6, 345.6)], 7, 0)
    # de krul: een ring die in een S overgaat
    for w, b in ((vloei([(941, 291.6), (930, 293), (921.6, 300), (918, 311), (920, 321), (927, 327.6), (935.6, 326.6), (940.6, 320)], 6), 4), (vloei([(941, 291.6), (948, 294), (950, 299.6), (946.6, 302), (944.4, 298.6)], 5), 3), (vloei([(938, 330), (943, 322.6), (948, 311), (953, 300), (959, 294.6), (966, 294), (968, 297)], 6), 4), (vloei([(968, 297), (966, 301), (962, 300.6), (962.6, 297.4)], 4), 2.6), (vloei([(941, 326), (949, 322.6), (957, 325), (965, 321)], 5), 3.4)): L_ = LineString(w); plaatje(g, L_.buffer(b/2, cap_style=2), 4, 0, STAAL, K); plaatje(g, L_.buffer(b/4.4, cap_style=2), 6.6, 0, STAAL, K)
    plaatje(g, Polygon(vloei([(941, 327), (940, 321), (937, 316.6), (937.6, 311), (940.6, 308.6), (943.6, 313), (944, 319), (943, 326), (941, 327)], 4)).buffer(0), 5.6, 0); plaatje(g, Polygon(vloei([(941, 327), (936, 323.6), (932, 323.6), (929.6, 321), (931, 318.6), (935, 318.6), (939, 321), (942, 325), (941, 327)], 4)).buffer(0), 4.6, 0); [bol_15(g, x, y, 3, 2) for x, y in ((947, 300), (963.6, 299), (963.6, 320))]
    e = 917
    plaatje(g, [(e-3, 303), (e-2.6, 316), (e-4, 330), (e+4, 329.4), (e+2.6, 316), (e+3, 303)], 3, 0); plaatje(g, vloei([(e-6, 294.6), (e-3, 298), (e, 294.4), (e+3, 297.4), (e+6, 294), (e+4.4, 301), (e+1.8, 306), (e-1.8, 306), (e-4.4, 301.6), (e-6, 294.6)], 3), 6, 0); plaatje(g, (e-7.4, 314.4, e+7.4, 318), 8, 0); bol_15(g, e, 328, 2.6, 2)
    strip(g, vloei([(907, 299), (911.6, 306), (913.4, 316), (911, 325), (907, 330.6)], 5), 2.6, 5, 0)
    g.vlak((966, 285, 971.6, 359), 14, 40, STAAL); gedraaid(g, 970.6, 6, [(1.4, 247), (1.6, 278), (3, 281), (4, 284)], None, 0, STAAL); plaatje(g, vloei([(968, 280), (973, 283), (977.6, 287), (978, 290.6), (973.6, 294), (972.6, 300), (975, 302), (975.6, 311), (972.4, 313), (972, 316), (975, 317), (974.6, 320), (971.4, 321.6), (971.4, 330), (967, 330), (967, 282), (968, 280)], 3), 12, 6); [bol(g, 975, y, 3.6, 3, hoog=4, uit=12, mat=STAAL) for y in (289, 306.6, 318)]


# figuur 1e: de langsligger met den boog
STRIK_1 = [(-10.6, 8.4), (-5.4, 6.2), (-4.4, 3.6), (-2, 2), (0, 1.6), (2, 2), (4.4, 3.6), (5.4, 6.2), (10.6, 8.4), (8.8, 4), (8.2, 0), (8.8, -4), (10.6, -8.4), (5.4, -6.2), (4.4, -3.6), (2, -2), (0, -1.6), (-2, -2), (-4.4, -3.6), (-5.4, -6.2), (-10.6, -8.4), (-8.8, -4), (-8.2, 0), (-8.8, 4)]


def midden_1e(g):
    g.vlak((90, 812, 99, 850), 40, 20, HOUT); g.vlak((87.6, 810.4, 101.6, 813.6), 41, 20, LOOD); g.vlak([(80, 850.4), (108, 850.4), (104, 854), (99.4, 858), (98, 864), (98, 884), (102, 890), (104, 894.6), (83.6, 894.6), (86, 890), (90, 884), (90, 864), (88.6, 858), (84, 854)], 38, -8, STAAL)
    for v, a in ((box(86.4, 894.6, 103.6, 900), 30), (box(88.4, 900, 101.4, 905), 28), (box(89, 905, 98.6, 1058), 22), (box(89, 912, 98.6, 918), 24.6), (box(91.4, 918, 96.6, 937), 24), (box(89, 937, 98.6, 939), 24.6), (box(89, 1020, 98.6, 1023), 24.6), (box(89, 1028.6, 98.6, 1031), 24.6), (box(89, 1036.6, 98.6, 1039), 24.6)): g.vlak(v, a, -8, STAAL)
    nagels_49(g, [(93.6, 1045), (93.6, 1053)], 22, 2.4); g.vlak(vloei([(80, 1072), (83, 1064), (85.6, 1057), (89.6, 1055), (98, 1055), (101.6, 1057), (104, 1064), (107, 1072)], 4), 27, -8, STAAL); g.vlak([(91.6, 1058), (96, 1058), (98, 1069), (95, 1071), (92, 1071), (89.6, 1069)], 30, -20, STAAL)


def fig_1e(g):
    K = [(162, 850), (171, 859), (188, 880), (196, 886), (207, 895), (408, 1075), (412, 1080), (425, 1098), (431, 1106.4), (449, 1128), (461, 1138), (470, 1178)]
    def F(y):
        for (a, b), (c, d) in zip(K, K[1:]):
            if y <= c: return b+(d-b)*(y-a)/(c-a)
    kolom_15(g, 93.5, .9, F, lambda: midden_1e(g)); x0, x1 = 62, 787; muur = lambda a, b, P, mat=STAAL: profiel_49(g, a, b, P, mat)
    # dakrand, goot en lijst
    for a, b in ((x0, 90), (99, x1)): muur(a, b, [(16, 813), (16, 817.4), (11, 817.8), (11, 819.8), (13, 820), (13, 823), (8, 823.6), (8, 837.6), (10, 838), (10, 841), (12, 841.6), (12, 844), (13.4, 844.6), (13.4, 847.4), (11, 848), (11, 850.4), (-30, 850.4), (-30, 813)])
    for i in range(-0, 9): x = 94+55.35*i; x < 545 and (plaatje(g, [(x-3.6, 813), (x-1.2, 811), (x-.9, 808.4), (x+.9, 808.4), (x+1.2, 811), (x+3.6, 813)], 6, 12) if i else 0)
    # het fries met vakken en gekrulde lijnen, en de kleine consoles
    g.vlak((112, 850.4, x1, 890), 5, 10, STAAL); P_ = [150.6+55.35*i for i in range(12)]; muur(112, x1, [(9, 850.4), (9, 852.4), (7.4, 852.8), (7.4, 855.4), (6.4, 856), (6.4, 858), (3, 858), (3, 850.4)]); muur(118, x1, [(4, 886.4), (7.4, 887), (7.4, 889), (9.4, 889.6), (9.4, 892.6), (8, 893), (8, 895.6), (10, 896), (10, 898.4), (-6, 898.4), (-6, 886.4)])
    sier = [d for d in lijnwerk(B_50, '1e krul', (216, 862.6, 249.6, 881.6), .5, .8, 0., .05, .4, cellen=tuple((55.35*i, 0) for i in range(5)), om=True, op=True)]
    for i, a in enumerate(P_):
        v = box(a+4.8, 858.4, min(a+50.6, x1-.2), 886); rand_(g, v, [(0, 0), (0, 3), (1.6, 3.4), (3, 1.4), (4.6, 1.4), (5.2, 0)], 5, 1, STAAL, 2) if a+50 < x1+3 else None
        if a+50.6 <= x1:
            for d in sier: zet_49(g, [1, 0, 0, round(a+27.7-232.8, 2), 0, 1, 0, 0, 0, 0, 1, 0], lambda: [g.vlak(e, 6.8, -4, STAAL) for e in ([d] if not d.interiors else stukken_(d))])
        omtrek(g, a-4, a+4, -10.4, -4, [(3, 850.6), (3, 852.6), [(2.6, 854), (1, 857), (.2, 861)], (0, 862)], 1, 1, 0, STAAL); omtrek(g, a-4, a+4, -10, -4, [(.8, 862), (.8, 863.4), (0, 864), (0, 880), (.8, 881), (.8, 888)], 1, 1, 0, STAAL); [g.vlak(e, 11.4, -9, STAAL) for e in ((a-2.6, 866, a-1.4, 880), (a+1.4, 866, a+2.6, 880), (a-2.6, 866, a+2.6, 867), (a-2.6, 879, a+2.6, 880))]
    e = box(121, 860, 143, 884); g.vlak(Polygon([*vloei([(144, 858.6), (130, 859.6), (123, 864), (120.6, 871), (122, 879), (126, 885.6)], 5), (144, 885.6)]).difference(Polygon([*vloei([(141, 861.4), (131, 862.4), (125.6, 866), (123.4, 871), (124.6, 878), (128, 882.6)], 5), (141, 882.6)])), 7.4, -4, STAAL); [strip(g, vloei(w, 5), 1.8, 3, 6) for w in ([(134, 864), (136, 867.6), (133, 871), (128, 870), (126, 873)], [(126, 876), (131, 873.6), (137, 874), (141, 878)], [(130, 879), (133.6, 876.6), (135, 879)])]
    # het lijf boven den boog, met de uitgesneden ranken
    D = [Polygon(d.exterior) for d in lijnwerk(B_50, '1e gaten', (130, 907.4, 462, 1014), .5, 1.5, 0., .08, .5)]; lijf = Polygon([(118, 898), (x1, 898), (x1, 903), *boog_15(50, 118, x1)[::-1]]).buffer(0); veld = Polygon([(130.6, 907.6), (462, 907.6), (462, 940), *boog_15(72.4, 130.6, 470)[::-1]]).buffer(0); gat = unary_union([e for d in D for e in delen(d.intersection(veld).buffer(-.7).buffer(.7)) if e.area > 5]+[p for p in (Point(416, 916).buffer(6), Point(432, 914.4).buffer(5.4), Point(446.6, 912.6).buffer(4.2))]).simplify(.04)
    glad(g, lambda: [plaatje(g, d, 5, 0) for d in stukken_(lijf.difference(gat))])
    F_ = Polygon([(128.6, 906), (505, 906), *[p for p in boog_15(70, 128.6, 505)[::-1]]]).buffer(0); strook = lijf.difference(F_); glad(g, lambda: [plaatje(g, d, 8, 0) for d in stukken_(strook)]); [plaatje(g, d, 10, 0) for d in delen(F_.buffer(1.1, join_style=2).difference(F_).intersection(lijf)) if d.area > 2]
    nagels_49(g, [(123.4+18.6*i, 902) for i in range(25)]+[(123, y) for y in (919, 936.6, 955.6, 973, 991, 1008, 1024)], 4, 2.6)
    c, Y, R = BOOG_1; rad = lambda w, s: (c+(R+w)*math.sin(s/R), Y-(R+w)*math.cos(s/R)); s0 = R*math.asin((138.6-c)/(R+63)); nagels_49(g, [rad(63, s0+18.3*i) for i in range(25)], 4, 2.5)
    # de boog: lijsten evenwijdig aan den onderkant, met schijven en strikken in de holte
    L = [(0, 5), (0, 9), (2.6, 9), (3.4, 7), (7, 7), (7.4, 10.4), (9.8, 10.4), (10.4, 8), (14, 8), (14.6, 6.6), (19.6, 6.6), (20.4, 8), (21, 10), (24, 10), (24.6, 4), (42.4, 4), (43, 10), (45.4, 10), (46, 7), (49, 7), (49.6, 8.4), (51.6, 8.4), (52.2, 7), (54, 7), (54.6, 9), (56.4, 9), (56.6, 5)]
    w = boog_15(0, 130.4, x1, 70); leuning(g, w, L, 0, STAAL, 2); g.vlak([(126, 1038.4), (131, 1036.6), (131, 1068.6), (126, 1071)], 10, 10, STAAL)
    knip = box(131, 800, x1-.4, 1100); s0 = R*math.asin((164-c)/(R+33.4))
    for i in range(-1, 18):
        s = s0+38.6*i; p = lambda a, b: rad(33.4+b, s+a)
        if i >= 0 and p(8, 0)[0] < x1: schijf(g, *p(0, 0), [(7.9, 0), (7.7, 1.8), (6.6, 2.2), (6, 1), (.4, 1.5)], 4, STAAL)
        v = Polygon([p(a+19.3, b) for a, b in STRIK_1]).buffer(-.6).buffer(.6).intersection(knip); [g.vlak(e, 5.6, -3, STAAL) for e in delen(v) if e.area > 6]; [g.vlak(q, 6.6, -5, STAAL) for e in delen(v) if e.area > 30 for q in delen(e.difference(e.buffer(-1.1)))]
    g.vlak([(112, 1030), (130, 1030), (130.4, 1098), (108, 1098), (112, 1076)], 7, 12, STAAL); g.vlak((104, 1073, 130.6, 1075), 9, 10, STAAL)
    # de voorrand van het overstek met bekroning, en het hoofd van den uitkragenden ligger
    U = 46; T = [(549, 767), (556, 766.6), (561, 767.4), (566, 768), (572, 771.6), (577.4, 772.6), (580, 771), (580.6, 766), (578.6, 764)]; golf = [*vloei(T, 4), *cirkelboog(585.4, 756, 8.6, 218, -38, stap=8), *vloei([(592.4, 764), (589.6, 766), (590.6, 771), (594, 772.6), (601, 770.6), (606, 767.4), (613, 766.6)], 4)]
    for i in range(3): e = 639.6+55.35*i; golf += [*vloei([(e-20, 767), (e-13, 769), (e-7, 772), (e-3.4, 771.6), (e-2.4, 769), (e-4, 767.6)], 4), *cirkelboog(e, 768, 4, 180, 0, stap=15), *vloei([(e+4, 767.6), (e+2.4, 769), (e+3.4, 771.6), (e+7, 772), (e+13, 769), (e+20, 767)], 4)]
    golf = [p for p in golf if p[0] < x1-1]+[(x1, 766.8)]; g.vlak([*golf, (x1, 780), (549, 780)], U, 3-U, STAAL); schijf(g, 585.4, 756, [(6, 0), (5.8, 1.6), (4.6, 1.8), (4.2, .8), (1.6, .8), (1.4, 2.6), (.3, 3)], U, STAAL); [bloemblad(g, 585.4, 756, 4.6, 2.6, a, 1.4, U+.8, .8, STAAL) for a in range(0, 360, 60)]; nagels_49(g, [(639.6+55.35*i, 768) for i in range(3)], U, 2.2)
    for i in range(5):
        e = 555.6+55.35*i; g.vlak(vloei([(e, 755), (e+3, 761), (e+3.8, 765), (e+2.4, 768.6), (e+1.6, 773), (e+1.6, 777), (e, 778.4), (e-1.6, 777), (e-1.6, 773), (e-2.4, 768.6), (e-3.8, 765), (e-3, 761), (e, 755)], 3), U+2, 1-U, STAAL); bol_15(g, e, 763.6, 2, U+2); bol_15(g, e, 771, 1.6, U+2)
    muur(551, x1, [(U+2, 779), (U+2, 781), (U+.6, 781.4), (U+.6, 784), (U+3.4, 784.6), (U+5, 789), (U+5, 791), (U+3.6, 791.4), (U+3.6, 793), (U+5, 793.4), (U+5, 795.4), (U+1, 795.6), (U+1, 804.4), (U+4, 804.6), (U+4, 806.8), (U+3, 807), (U+3, 809.8), (U+1, 810), (U+1, 813.6), (U+3, 814), (U+3, 816), (U-8, 816), (U-8, 779)]); muur(549, 551.4, [(U+3, 779), (U+3, 816), (U-8, 816), (U-8, 779)])
    for i in range(4): schijf(g, 585.4+55.35*i, 799.8, [(8.4, 0), (8.2, 4), (7, 4.4), (6.4, 2), (5.4, 2), (5, 3.6), (.3, 4.4)], U+1, STAAL); [bloemblad(g, 585.4+55.35*i, 799.8, 5, 3, a, 1.6, U+4, .7, STAAL) for a in range(0, 360, 60)]
    for i in range(5):
        for k in (0, 7): [bol_15(g, 559+55.35*i+k, y, 2, U+1) for y in (797, 802.6) if 559+55.35*i+k < x1-2]
    [bol_15(g, 561+4.6*i, 811.8, 1.9, U+1) for i in range(int((x1-562)/4.6))]
    vaas = [(585.5, 851), (582, 846), (577.4, 844.6), (577, 842.6), (574.4, 842), (576.6, 839.6), (577.6, 836), (574, 832.4), (567, 830), (564, 825), (568, 824), (569, 820), (566, 816.6), (560, 815.6)]; w = vloei(vaas, 4); g.vlak([*w, *[(1171-x, y) for x, y in w[::-1]]], U-2, 30-U, STAAL); g.vlak((577, 842, 594, 894), U-6, -12, STAAL); g.vlak((584.6, 850, 586.4, 894), U-4.6, 0, STAAL); [g.vlak((x-.5, y, x+.5, y+3.4), U-5, 0, STAAL) for x in (580.6, 590.4) for y in range(858, 886, 6)]
    for m in (-1, 1): strip(g, vloei([(585.5+m*19, 819), (585.5+m*17, 823), (585.5+m*12, 827), (585.5+m*8, 833), (585.5+m*6, 841)], 5), 1.8, 4, U-2); schijf(g, 585.5+m*20, 820, [(3.2, 0), (3, 1.6), (2, 1.8), (.3, 1.8)], U-2, STAAL)


# figuur 2: een kap met vakwerkliggers op een muur en ronde kolommen
def lat_15(g, p, q, b, d=2.4, u=C):
    """Een platte staaf tusschen twee punten."""
    plaatje(g, LineString([p, q]).buffer(b/2, cap_style=2), d, u)


def fig_2a(g):
    a, b = 16, -70; u = 0; muur_49(g, box(745.4, 505, 766.6, 750), 5, 17, 14, -70); g.vlak([(734, 500), (778, 500), (776, 503.4), (770, 504), (768, 508), (766.6, 512), (745.4, 512), (742, 508), (740, 504), (734, 503.4)], 18, 70, N); g.vlak([(739, 479), (781, 491.4), (779.6, 494), (776, 503), (772.6, 503), (772.6, 493), (739, 482.6)], 18, 70, HOUT); g.vlak((734, 491.4, 773, 493), 16, 70, HOUT); g.vlak((760, 498, 765, 503.6), 19, 0, HOUT); g.vlak((761, 499, 764, 502.6), 19.6, 0, HOUT)
    # de drie over elkaar vallende dakvlakken
    golf_15(g, (767, 505.6), (831, 516.4), 4.6, 12, a, -70, 1); glasdak_15(g, (800, 509.6), (923, 530), 2, 3.4, a+1, -70, 4); golf_15(g, (915, 532), (1027, 551), 4.8, 12, a, -70, 1)
    # de vakwerkligger
    bo, on = lambda x: 516.4+(x-768)*.149, lambda x: 531.6+(x-768)*.1505
    for dy, d in ((0, 6), (3.2, 3)): plaatje(g, lood_49((767, bo(767)+dy), (1023, bo(1023)+dy), 0, 1.6 if d == 6 else 1), d, u); plaatje(g, lood_49((767, on(767)-dy), (966, on(966)-dy), 0, 1.6 if d == 6 else 1), d, u)
    plaatje(g, (964, 560, 1024, 562.6), 6, u); plaatje(g, (964, 557.4, 1024, 558.6), 3, u); plaatje(g, (767, 512, 771, 538), 8, u); plaatje(g, (1021, 554, 1024.4, 562), 7, u); lat_15(g, (978, 559), (1003, 552), 3, 3, u)
    for x0, x1 in ((771, 823), (824, 871), (872, 919), (920, 965)): lat_15(g, (x0, bo(x0)+3), (x1, on(x1)-2), 3, 1.6, u+1); lat_15(g, (x0, on(x0)-1), (x1, bo(x1)+3), 3, 1.6, u-1); m = ((x0+x1)/2, (bo(x0)+on(x1))/2+.8); schijf(g, *m, [(2.8, 0), (2.7, 1.4), (1.9, 1.5), (1.6, .5), (.3, .5)], u+1.8, STAAL)
    for x in (823, 871.4, 919): d = lambda k, y0, y1, w=1.6: plaatje(g, (x-w, y0, x+w, y1), k, u); d(8, bo(x)-6.4, on(x)+3); d(9, bo(x)+3, bo(x)+6, 3); gedraaid(g, x, u, [(1.6, on(x)+2), (3, on(x)+3.4), (2.4, on(x)+5), (1, on(x)+8), (.3, on(x)+9)], None, 0, STAAL); door_49(g, box(x-1.4, bo(x)-6.4, x+1.4, bo(x)), a-2, b); door_49(g, box(x-2, bo(x)-6.8, x+4, bo(x)-5.4), a-2, b)
    # de gegoten kolom, de schoor en de goothaak
    plaatje(g, (961, 546, 969, 553), 9, u); schijf(g, 965, 552, [(3, 0), (2.8, 2), (.3, 2.6)], 4.5, STAAL); gedraaid(g, 965, u, [(1.8, 552), (1.8, 557), (4.4, 560), (4.4, 564), (3, 566), (3, 577), (4.6, 580), (5, 582.6), (4.4, 584.6), (2.4, 586), (2.4, 588.6), (3.2, 590), (3.2, 592), (2.6, 593), (2.8, 647), (3.6, 648), (3.6, 652), (2.8, 653), (3, 706), (3.8, 707), (3.8, 711), (3.2, 712), (3.4, 720), (4.2, 721), (4.2, 726), (2.6, 727), (2.6, 740)], None, 0, STAAL)
    plaatje(g, LineString([(968, 578), (1018, 566), (1026, 563)]).buffer(1.7, cap_style=2), 4, u); plaatje(g, LineString([(968, 578), (1018, 566), (1026, 563)]).buffer(.6, cap_style=2), 5.4, u); door_49(g, lijf_49(vloei([(1020, 561), (1026, 562), (1030, 558), (1032, 552), (1036, 550)], 5), 1.6), a, b, LOOD)
    # het perron met de voeten in doorsnee
    g.vlak([(767, 720), (1016.6, 719), (1016.6, 726), (973, 726), (973, 724.6), (767, 724.6)], a+4, 70, N); g.vlak((767, 724.6, 942, 734), a+2, 70, GROND); [muur_49(g, v, 5, 17, 14, -70) for v in (box(942, 726, 957.6, 754), box(957.6, 749, 973, 754), box(1000, 731, 1016.6, 755))]; g.vlak((951, 724, 973, 730.6), a+1, 70, N); g.vlak((1000, 726, 1016.6, 731), a+1, 70, N); plaatje(g, LineString(vloei([(963, 728), (963.6, 736), (967, 743), (973, 746.4), (978, 746.6)], 5)).buffer(2.4, cap_style=2), 5, 0); g.vlak((734, 718, 745.4, 721), a+4, 70, N); g.vlak((734, 721, 745.4, 748), a+2, 70, GROND); g.vlak((767, 734, 778, 748), a+2, 70, GROND)
    g.vlak([(1016.6, 728), (1053, 728), (1053, 732), (1026.6, 732.6), (1026.6, 740), (1053, 740), (1053, 753), (1016.6, 755)], 20, 70, BETON); g.vlak((1042, 728.6, 1053, 731.4), 20.6, 0, STAAL)


def bus_15(g, x, y, r, u, h=2.6): schijf(g, x, y, [(r, 0), (r-.3, h*.7), (r-1.6, h), (.3, h)], u, STAAL)


def fig_2b(g):
    c, u = 933, 0; a, b = 22, -46; f = .1675
    L = lambda x0, x1, y0, y1, d, w, k=f: plaatje(g, [(x0, y0), (x1, y0+k*(x1-x0)), (x1, y1+k*(x1-x0)), (x0, y1)], d, w)
    # het dek, de haak en de gording
    g.vlak(lood_49((870, 774.6), (980, 795.6), 0, 6), a, -b, GLAS); plaatje(g, [(870, 781), (953, 797), (953, 815), (870, 801)], 3, -8); L(870, 953, 801, 806.6, 20, -8); door_49(g, lijf_49([(969, 806.6), (981, 803.6), (984.6, 800), (985, 794), (982, 791), (978, 792), (976.6, 795)], 1.8), a, b, LOOD); g.vlak([(953.4, 799), (969, 801.4), (966, 821), (951, 818)], 14, 6, STAAL); schijf(g, 960.6, 806, [(6, 0), (5.8, 1.4), (4, 1.4), (3, 3), (.3, 3.2)], 14, STAAL)
    Z = Polygon([(921, 814), (950.6, 819), (949, 836), (940.6, 895), (908, 890.6), (913, 887), (928, 888), (934, 884), (941, 830), (939, 823), (926, 819.4)]); door_49(g, Z, a-4, b)
    golf_15(g, (951, 834.4), (1001, 842), 18.4, 34, a-1, b, 2.4); door_49(g, [(947, 850), (985, 856.6), (968, 859), (955, 857.6), (946, 871), (942, 872)], a-6, b)
    [klink_15(g, x, y, 6, a-12, t) for x, y, t in ((932, 822, 189), (921.6, 888.6, 9), (919, 897, 189), (937, 862, -81), (944.6, 863, 99))]
    # de bovenrand van den ligger met de schoren
    L(870, 1001, 884, 890, 18, -4); L(870, 1001, 890, 910.6, 3, -4); L(870, 922, 902, 925, 2.4, -7.4, -.18); plaatje(g, [(947, 896), (1001, 922), (1001, 949), (944, 919)], 2.4, -7.4); [bus_15(g, x, y, 6.4, -2.4) for x, y in ((907.6, 906.4), (961.6, 915.6))]
    # de onderrand
    scheur = lambda x0, y0, y1: [(x0, y0), (x0-1.6, y0+(y1-y0)*.3), (x0+.4, y0+(y1-y0)*.55), (x0-1.4, y0+(y1-y0)*.8), (x0-1, y1)]; plaatje(g, [*scheur(813.6, 1112, 1138.6)[::-1], (1000.6, 1145.6), (1000.6, 1172.4), (812.6, 1138.6)], 3, 13.4); L(812, 1000.6, 1134.6, 1139, 14, 13.4, .1735); plaatje(g, [(818, 1073), (930, 1137), (930, 1163), (906, 1155), (808.6, 1093.6), (809, 1087), (813, 1080)], 2.4, -10.6); plaatje(g, [(1000.6, 1130), (1000.6, 1153), (946, 1165), (946, 1139.6)], 2.4, -10.6); [bus_15(g, x, y, 6.4, 14.9) for x, y in ((907, 1139), (961, 1149))]
    # de gegoten stijl
    blokje(g, c, u, 10.8, 898, 930, STAAL); blokje(g, c, u, 11.4, 1116, 1165, STAAL); moer_15(g, 933, 911, 7.6, 10.8, 4.4); moer_15(g, 933.6, 1146, 8, 15, 4.4)
    gedraaid(g, c, u, [(8, 929.6), (9.6, 930.4), [(12, 931.4), (14.6, 934)], (14.8, 936), (9, 937), [(7, 938.6), (6.8, 940.6), (8, 942.4)], (9.8, 943), (9.8, 944.6), [(10, 945), (13, 946.6), (15.4, 949.6)], (15.6, 951), (14, 951.6)], None, 0, STAAL); gedraaid(g, c, u, [[(13.4, 951.4), (10.6, 956), (8, 961), (7.2, 966)]], (10, .15), 0, STAAL); gedraaid(g, c, u, [(8.8, 965.6), (9.8, 966.6), (9.8, 970), (8.4, 971)], None, 0, STAAL); gedraaid(g, c, u, [(7, 971), (12.4, 1092)], (10, .13), 0, STAAL); gedraaid(g, c, u, [(11, 1090), [(12, 1094), (13, 1099), (13.4, 1104), (12.4, 1109)], (13.4, 1109.4), (13.6, 1113), (11, 1113.6), (10, 1117)], None, 0, STAAL)
    for t in range(0, 360, 45): rondom_as(g, c, u, t, lambda: bloemblad(g, c, 1108, 17.6, 10, 0, 2.2, 12.2, 1, STAAL)); rondom_as(g, c, u, t+22.5, lambda: bloemblad(g, c, 1107, 13, 7, 0, 1.8, 12, 1, STAAL)); rondom_as(g, c, u, t, lambda: bloemblad(g, c, 1186.6, 14, 9.6, 180, 2.4, 12.4, .8, STAAL))
    gedraaid(g, c, u, [(11, 1164), [(12, 1165), (16, 1167)], (17.6, 1169.4), (17.6, 1171.4), (10.6, 1172), [(9.4, 1174), (9.4, 1178), (10.6, 1180)], (15, 1180.6), [(15.8, 1182), (15.8, 1184), (14.6, 1186)], (12, 1186.6), [(13.4, 1189), (13.6, 1194), (11.6, 1202), (8.4, 1210), (6.4, 1216), (6, 1219)], (7, 1219.6), (7, 1221), [(4, 1222), (2.4, 1225), (.3, 1226.4)]], None, 0, STAAL)
    def ruiten(k):
        k.op(.5)
        for i in range(-4, 5):
            for m in (-1, 1): k.streng([(c+i*6.6, 1198), (c+i*6.6+m*18, 1218)], 1.5, 1.5, .3, 1)
    mantel(g, c, u, [(12.6, 1198), (11.6, 1202), (8.4, 1210), (6.4, 1216), (6.2, 1218.6)], 1198, 1218.6, ruiten, 4, .6, 0, STAAL)


def fig_2c(g):
    a, b = 24, -44; k = .1715; L = lambda x0, x1, y0, y1, d, w, mat=STAAL: plaatje(g, [(x0, y0), (x1, y0+k*(x1-x0)), (x1, y1+k*(x1-x0)), (x0, y1)], d, w, mat)
    muur_49(g, box(541, 981, 562, 1240), 13, 42, 20, b); door_49(g, (541, 995, 568, 998), 21, 10); door_49(g, (561.6, 995.6, 568, 1003.4), a, b); door_49(g, lijf_49([(563.6, 1003), *vloei([(564, 1012), (568, 1028), (576, 1042), (587, 1053), (600, 1061), (614, 1066.4)], 6), (632, 1070)], 3), a, b, LOOD)
    # de zinken golfplaat op de gordingen
    golf_15(g, (568, 1039.8), (620.6, 1049), 20, 34, a-1, b, 2.4); golf_15(g, (620.6, 1050.2), (738, 1070.8), 21.6, 34, a-1, b, 2.6); door_49(g, [(580, 1062), (617, 1067.6), (632, 1070.6), (626, 1102), (621.6, 1101.4), (623, 1079), (619, 1075), (604, 1071.6), (595, 1067.4), (583, 1065)], a-1, b)
    L(595, 738, 1073, 1092.6, 3, 5); L(595, 738, 1092.6, 1097.4, 20, 5); g.vlak((595, 1073, 603, 1092), 8, 0, STAAL); [bus_15(g, x, y, 6.8, 6.5) for x, y in ((612, 1085.6), (640, 1090))]; g.vlak([(631, 1080), (649.6, 1083.4), (646.6, 1101.4), (629.4, 1098)], 8, -4, STAAL); g.vlak([(605, 1076), (623, 1079), (621, 1098), (603.4, 1094)], 8, -4, STAAL)
    door_49(g, [(660, 1109), (688, 1114.4), (674, 1190.6), (646, 1185.6), (650, 1181), (657, 1180), (666, 1181.6), (669, 1178), (680, 1122), (678, 1118), (665, 1115.6)], a-3, b); [klink_15(g, x, y, 7, a-12, t) for x, y, t in ((672, 1117.6, 190), (661.4, 1181, 10), (659, 1193.6, 190))]
    # de onderrand met het oplegstuk en de bout in den muur
    plaatje(g, Polygon([*vloei([(562, 1184), (565, 1176), (571, 1172.4), (577, 1172)], 5), (738, 1201.6), (738, 1208), *vloei([(577, 1178.6), (572, 1180), (568.6, 1184.6)], 5), (568.4, 1228), (562, 1228)]).buffer(0), 18, 4); L(568.6, 738, 1178.6, 1203.4, 3, 4); plaatje(g, (574, 1180, 598, 1228), 3, 8); L(574, 598, 1176.6, 1180, 3, 8); [bus_15(g, x, y, 6.8, 9.5) for x, y in ((588.6, 1190.6), (577.4, 1190))]; bus_15(g, 698, 1212, 4.6, 5.5); door_49(g, (541, 1207, 575, 1218), 21, 6); g.vlak((574, 1202.6, 584, 1226), 19, -9, STAAL); g.vlak((584, 1207.4, 589.6, 1220.6), 17, -9, STAAL); g.vlak((575, 1208, 583, 1220), 20, -9, STAAL)


def fig_2d(g):
    a, b = 24, -44; k = .165; golf_15(g, (775, 1187.6), (911, 1210.4), 18, 34, a-2, b, 2.2); door_49(g, [(770, 1205), (878, 1222.6), (878, 1225.4), (800, 1212), (792, 1258), (766, 1253.4), (770, 1250), (783, 1249.6), (787, 1245), (791.6, 1221), (788, 1217.6), (778, 1217), (773, 1213)], a-1, b); door_49(g, lijf_49([(870, 1222.4), *vloei([(877, 1224), (881, 1228), (882.6, 1235)], 5), (883.6, 1286)], 2.6), a, b, LOOD)
    [klink_15(g, x, y, 7, a-12, t) for x, y, t in ((779, 1251.6, 9), (776.6, 1259.6, 189))]
    R = lambda v, d, u: plaatje(g, v, d, u); R([(757, 1253), (876, 1270.6), (876, 1276), (757, 1258)], 22, 4); R([(757, 1258), (839, 1270.4), (839, 1294), (757, 1280)], 3, 4); R((757, 1324, 872, 1346), 3, 4); R((757, 1346, 872, 1351.4), 22, 4); R([(839, 1270.4), (872, 1275.6), (872, 1346), (839, 1346)], 4, 8); [bus_15(g, 855.6, y, 6.6, 10) for y in (1284, 1336)]
    # de goot van plaatijzer met zinken bak
    G = [(870, 1271), (876, 1271), (880.6, 1276), (880.6, 1334), *vloei([(881, 1339), (884, 1343.6), (890, 1345)], 4), (952, 1345), *vloei([(957, 1344), (960.4, 1341), (961, 1336)], 4), (961, 1290), *vloei([(961.6, 1284), (966, 1277), (970, 1270)], 4), (1001, 1214), *vloei([(1005, 1208), (1011, 1206), (1017, 1207), (1021, 1211)], 4), (1019, 1219), (1013, 1218), (1009, 1212), (1005, 1217), (975, 1277), *vloei([(971, 1284), (968.6, 1290)], 3), (968.6, 1340), *vloei([(966, 1348), (960, 1352), (953, 1353)], 4), (886, 1352.6), *vloei([(878, 1350), (873, 1345), (872, 1338)], 4), (872, 1277)]; v = Polygon(G).buffer(0); door_49(g, max(delen(v), key=lambda e: e.area), a, b)
    bol(g, 1016, 1213.6, 5.4, 5.4, hoog=3, uit=a, mat=STAAL); door_49(g, Point(1016, 1213.6).buffer(5.4), a, b); door_49(g, lijf_49([(871, 1268), *vloei([(870, 1264), (873, 1261), (878, 1262.6), (881.6, 1268)], 4), (882.4, 1335), *vloei([(884, 1338.6), (888, 1340.6)], 3), (955, 1341), *vloei([(959, 1339), (960, 1334)], 3), (960, 1296)], 2), a+.8, b, LOOD); door_49(g, lijf_49([(882.6, 1306), *vloei([(884, 1311), (888, 1312.8), (892, 1313)], 4), (956, 1314), (960, 1313)], 1.4), 2, -2)
    klink_15(g, 968.4, 1310.6, 6.6, a-12, 90); door_49(g, lijf_49(vloei([(969, 1290), (974, 1288), (977, 1284), (982, 1274), (1004, 1226)], 4), 2.2), a-6, b+4, LOOD)


# figuur 3: een kap met onderspannen spanten
def fig_3a(g):
    a, b = 14, -56; u = 0; muur_49(g, box(703, 1350, 716.6, 1502), 3.6, 12, 14, b); f = lambda x, y: y+(x-717)*.1525; L = lambda x0, x1, y0, y1, d, mat=STAAL: g.vlak([(x0, f(x0, y0)), (x1, f(x1, y0)), (x1, f(x1, y1)), (x0, f(x0, y1))], d, -b if mat != STAAL else d, mat); L(717, 1041, 1368.4, 1370.6, a, GLAS); L(717, 1040, 1370.6, 1373, 5); L(717, 1040, 1375, 1378, 5); L(717, 1040, 1378, 1382.4, 2); L(717, 1040, 1382.4, 1384, 5)
    [g.vlak([(x-3, f(x, 1372.4)), (x+3, f(x+6, 1372.4)), (x+3, f(x, 1376.4)), (x-3, f(x-6, 1376.4))], a-2, -b, STAAL) for x in (720, 780, 836, 896, 954, 1012)]; stok(g, (718, 0, 1378.6), (809, 0, 1409), 1.3, None, STAAL); stok(g, (809, 0, 1409), (899.6, 0, 1422.6), 1.3, None, STAAL); stok(g, (899.6, 0, 1422.6), (1002, 0, 1421.6), 1.3, None, STAAL)
    for x, y0, y1 in ((811, 1393, 1409), (901, 1406, 1422.6)): gedraaid(g, x-.6, 0, [(3, y0), (2.2, y0+3), (1.2, y0+5), (1.2, y1-4), (2.6, y1-1.4), (2.6, y1+1), (.4, y1+2.6)], None, 0, STAAL)
    plaatje(g, (1002, 1417, 1014, 1452), 10, 0); [plaatje(g, (x, 1418, x+2, 1476), 13, 0) for x in (1003, 1011)]; [plaatje(g, (1000.4, y, 1016, y+2.4), 15, 0) for y in (1430, 1440)]; gedraaid(g, 1008, 0, [(6, 1450), (6.4, 1456), (8.6, 1458), (8.6, 1461), (6, 1462), [(5.4, 1464), (4.8, 1470), (5, 1473)], (6, 1474), (6, 1476.4), (4.6, 1477), (4.6, 1498)], None, 0, STAAL); [bol(g, x, 1437, 3, 3.6, hoog=3, uit=2, mat=STAAL) for x in (1001, 1016)]; door_49(g, lijf_49([(1036, 1427), (1041, 1424), (1045, 1420), (1049, 1416.6)], 2), a, b, LOOD); g.vlak([(1034, 1417), (1041, 1418), (1041, 1424), (1036, 1428.6)], a-1, -b, STAAL)


def console_3(g):
    """Rechter helft van de console naast het kapiteel van figuur 3b."""
    u = 0; w = vloei([(262, 1254), (252, 1258), (242, 1264), (233, 1272), (224, 1278), (215, 1280), (207, 1277)], 6); V = Polygon([(197, 1251), (285, 1251), (276, 1253.6), (266, 1253.4), *w, (209, 1284), (200, 1290), (197, 1298)]).buffer(0); plaatje(g, V, 5, u); plaatje(g, (197, 1250, 288, 1253), 13, u); plaatje(g, LineString(w).buffer(1.4), 9, u); strip(g, [(258, 1256), (263, 1254), *voluut(265, 1259, 5, 1, 270, 1.3, 24, .25)], 2, 9, u); strip(g, [*vloei([(214, 1281), (207, 1285), (202, 1288)], 4), *voluut(205, 1291.6, 4.6, -1, 100, 1.3, 24, .25)][::1], 2, 9, u); plaatje(g, (197, 1250, 200, 1298), 9, u)
    S = lambda w, r0, r1: steel(g, vloei(w, 5), r0, r1, 2.4, 1.4, STAAL); [bloemblad(g, x, y, l, b, t, 1.8, 2.4, .9, STAAL) for x, y, l, b, t in ((229, 1262, 9, 4.6, 52), (236, 1258.6, 9, 4.4, 96), (244, 1256.6, 9, 3.6, 78), (232, 1268, 8, 4, 70), (214, 1262, 8, 5, -30), (208, 1262, 8, 5, 20), (204, 1268, 8, 4.6, -16), (203, 1276, 8, 4.4, 14), (222, 1259, 7, 4.4, 8), (201.4, 1286, 7, 4, 8), (213, 1277, 7, 4, 214))]
    S([(256, 1254.8), (244, 1257.6), (232, 1263), (226.6, 1261), (219, 1260.4), (212, 1265), (211.4, 1273), (217, 1278), (225, 1276.4), (228, 1270), (224, 1265), (218, 1266)], .8, 1.1); S([(211.4, 1270), (206, 1273), (202, 1279), (204, 1283.6), (208.6, 1281), (207, 1278)], 1.5, .7); S([(210, 1264), (204, 1258), (206, 1254.6), (210, 1256.4)], 1.3, .7); schijf(g, 220.4, 1270.4, [(3.6, 0), (3.4, 2), (2.4, 3), (.3, 3.4)], 2.4, STAAL)


def fig_3b(g):
    u = 0; pl = lambda v, d, w=0: plaatje(g, v, d, w)
    pl((66, 1183.6, 278, 1186.6), 16); pl((66, 1186.6, 285, 1197), 6); pl((64, 1236, 296, 1247), 6); pl((64, 1247, 297.6, 1250), 18)
    for x0, x1 in ((94, 150), (204, 260)):
        lat_15(g, (x0+6, 1193), (x1-6, 1240), 9.6, 2, 0); lat_15(g, (x0+6, 1240), (x1-6, 1193), 9.6, 2, 2); schijf(g, (x0+x1)/2, 1215.4, [(3, 0), (2.8, 1.4), (1.8, 1.6), (1.4, .6), (.3, .6)], 3, STAAL)
    pl((148.6, 1186, 158.6, 1248), 7); pl((196, 1186, 206.6, 1248), 7); pl((158.6, 1186.4, 196, 1248), 9)
    [moer_15(g, x, 1191, 4.8, 3, 4, 0, 0) for x in (98.6, 122.4, 144.4, 208.8, 231.6, 257.6)]; [moer_15(g, x, 1241.6, 4.8, 3, 4, 0, 0) for x in (95, 119.6, 144.6, 207, 231, 255)]
    st_ = [(171.4, 1187), (171.4, 1202), *vloei([(171, 1206), (167.6, 1210), (167, 1213.6), (168.6, 1217), (171.4, 1221)], 4), (171.4, 1241.4), (180, 1241.4), (180, 1221), *vloei([(183, 1217), (185, 1213.6), (184, 1210), (180.6, 1206)], 4), (180, 1202), (180, 1187)]; pl(st_, 14); schijf(g, 175.8, 1213.4, [(4.2, 0), (4, 1.6), (3, 1.8), (2.6, .6), (.3, .6)], 7, STAAL); [g.vlak([(x, 1187), (x+4, 1191), (x, 1195), (x-4, 1191)], 7, -4, STAAL) for x in (165.6, 187.6)]; [g.vlak((x-3.6, 1237, x+3.6, 1241.4), 7.4, -4, STAAL) for x in (164.6, 187)]; pl((158.6, 1241.4, 196, 1246), 14)
    spiegel_44(g, 177.4, lambda: console_3(g))
    # het blok met het gesneden vak, en het kapiteel
    g.vlak((158, 1250, 196.6, 1298), 14, 14, STAAL, [(163, 1255, 191.6, 1294)]); g.vlak((160, 1252, 194, 1297), 11, 11, STAAL); rand_(g, box(159, 1251.4, 195.6, 1297), [(0, 0), (0, 2), (1.6, 2), (2.4, .4), (2.6, 0)], 14, 1, STAAL, 1)
    x = 177.4; steel(g, [(x, 1293), (x, 1276), (x, 1258)], 1.5, .9, 11, 1.4, STAAL); [bloemblad(g, x, y, l, b, 0, 2, 11.6, .9, STAAL) for y, l, b in ((1264, 9, 5), (1280, 9, 5.4))]
    for m in (-1, 1):
        for y, r in ((1262, .94), (1276, 1), (1290, .96)): steel(g, vloei([(x, y+4), (x+m*5*r, y+1), (x+m*10*r, y-3), (x+m*10.6*r, y-7.4), (x+m*6.6*r, y-7.6), (x+m*6.6*r, y-4)], 5), 1.3, .8, 11, 1.4, STAAL); [bloemblad(g, x+m*a*r, y+b, l, w, m*t, 1.8, 11, .9, STAAL) for a, b, l, w, t in ((3, 2, 8, 4, 118), (6.6, 0, 7, 4, 150), (3, 1, 8, 4, 28), (9.6, -1.6, 5.4, 3.4, 112))]
    P = lambda L, gr=None: gedraaid(g, 177.4, u, L, gr, 0, STAAL)
    omtrek(g, 157, 198, -20, 20, [(0, 1297), (2, 1297.6), (2.6, 1299), (2.6, 1301.6), (1, 1302)], 1, 1, 0, STAAL); P([(20, 1301.6), [(24, 1302), (26, 1304.6), (24, 1307)], (21, 1307.4)]); [rondom_as(g, 177.4, u, t, lambda: bol(g, 177.4, 1304.6, 2.3, 2.3, hoog=2.2, uit=24.4, mat=STAAL)) for t in range(0, 360, 15)]
    P([[(20.4, 1307.4), (18, 1314), (15.8, 1322), (14.4, 1332), (14, 1341)]], (16, .07)); P([(14, 1340), (15.4, 1340.6), [(16.4, 1341.6), (16.4, 1343)], (15, 1344), (15, 1345.4), (13.4, 1346)]); P([(13.4, 1345.6), (13.4, 1367)])
    for t in range(0, 360, 45): rondom_as(g, 177.4, u, t, lambda: leun_48(g, 14.2, 1340.6, .1, lambda: blad_loof(g, 177.4, 1320, 1340.6, 9.4, .2, 3, STAAL))); rondom_as(g, 177.4, u, t+22.5, lambda: leun_48(g, 14.2, 1340.6, .16, lambda: bloemblad(g, 177.4, 1340.6, 31, 4.6, 0, 1.4, .4, .5, STAAL)))


def ring_15(g, c, r0, v, mat=STAAL):
    """De achterste helft van een hol omwentelingslichaam; v is de doorsnede rechts van de as c, die in het vlak van de tekening ligt."""
    w = [(c-r0*math.cos(math.pi*i/18), r0*math.sin(math.pi*i/18)) for i in range(19)]; d = Polygon(v); p = list(d.exterior.coords)[:-1]; p = p if d.exterior.is_ccw else p[::-1]; g.zet(mat, 5, [round(e, 2) for q in w for e in q], 0, [round(e, 2) for x, y in p for e in (x-c-r0, g.H-y)][::1])


def fig_3b2(g):
    c = 338.4; a = 6
    for x0, x1 in ((334.6, 336), (337, 338), (339.4, 340.4), (341.6, 343)): door_49(g, box(x0, 1182, x1, 1249), a, -40)
    for m in (-1, 1):
        q = lambda P: [(c+m*x, y) for x, y in P]; door_49(g, q([(3.6, 1182), (4.6, 1182), (4.6, 1232), (7.6, 1240), (8.6, 1249.6), (1.6, 1249.6), (1.6, 1240), (3.6, 1234)]), a, -40); door_49(g, q([(11.6, 1183), (13, 1183), (13, 1249.6), (11.6, 1249.6)]), a, -40); door_49(g, q([(4, 1203.6), (24, 1203.6), (24, 1217), (4, 1217)]), 2, 0)
        for x, y, l, b, t in ((13, 1207, 9, 6, 60), (13, 1213, 9, 6, 120), (13, 1210, 14, 7, 90), (17, 1206, 8, 5, 20), (17, 1214, 8, 5, 160)): bloemblad(g, c+m*x, y, l, b, m*t, 3, 2, .8, STAAL)
        door_49(g, q([(8, 1249.6), (15.6, 1249.6), (15.6, 1253), (8, 1253)]), a+1, -42); g.vlak(q([(9.6, 1244.6), (15, 1244.6), (15, 1249.6), (9.6, 1249.6)]), a+1, 0, STAAL); bol(g, c+m*13.4, 1255, 3.6, 4, hoog=3, uit=3, mat=STAAL); door_49(g, q([(8.6, 1253), (21, 1253), (21.6, 1256), (19, 1258.6), (16, 1261), (13, 1259), (9.6, 1258)][:3]+[(15, 1258.6), (9.6, 1258)]), a, -42)
        door_49(g, q([(3, 1253), (9.4, 1253), (9.4, 1283), (12.6, 1290), (12.6, 1296), (3, 1296)]), a, -40)
    door_49(g, box(c-3.4, 1253, c+3.4, 1271), a-2, -40); door_49(g, box(c-3.4, 1273, c+3.4, 1284), a-3, -40); door_49(g, box(c-3.4, 1285, c+3.4, 1297), a-2, -40); door_49(g, [(c-28, 1296), (c+28, 1296), (c+27, 1300), (c+24, 1303), (c-24, 1303), (c-27, 1300)], a, -44)
    ring_15(g, c, 14, [(c+12, 1303), (c+23, 1303), (c+26, 1305), (c+24, 1308), (c+20, 1309), (c+16.4, 1315), (c+14.6, 1323), (c+14, 1332), (c+14, 1336.6), (c+16, 1337.4), (c+16, 1341), (c+14, 1342), (c+14, 1364), (c+8, 1364), (c+8, 1330), (c+9, 1318), (c+12, 1309)])


def fig_3c(g):
    a, b = 20, -46; muur_49(g, Polygon([(421, 1224), (453, 1223), (453, 1245), (449, 1245), (449, 1350), (463, 1350), (463, 1370), (423, 1371), (420, 1356), (419, 1330), (417, 1304), (419, 1285), (422, 1270), (421, 1246)]), 12.4, 40, a-2, b); door_49(g, [(449, 1245), (456, 1245), (456, 1271), (472, 1274), (472, 1278), (468, 1279), *vloei([(466, 1282), (464.6, 1287), (464.6, 1293)], 4), (460.6, 1293), (460.6, 1324), (474, 1326), (474, 1330), *vloei([(469.6, 1332), (467, 1336), (466.6, 1339)], 4), (468, 1340), (467, 1342), (463.6, 1342.6), (463.6, 1350), (449, 1350)], a, b, N)
    k = .1365; f = lambda x, y: y+k*(x-456); g.vlak([(456, 1245), (568, 1261), (566, 1266), (562, 1270), (560.6, 1275.6), (456, 1261.6)], a-6, 40, STAAL); g.vlak([(456, 1261.6), (560.6, 1275.6), (560, 1280.6), (456, 1267.6)], a, 46, GLAS); g.vlak([(456, 1267.6), (560, 1280.6), (558, 1285.6), (456, 1271.6)], a-3, 40, STAAL)
    plaatje(g, [(461, 1293), (553.6, 1304), (553.6, 1309), (461, 1298)], 22, 2); plaatje(g, [(461, 1298), (553.6, 1309), (555, 1315), (554, 1322), (556, 1330), (555.6, 1336), (487, 1327.6), (461, 1324)], 3, 2); plaatje(g, [(468, 1299), (488, 1301.4), (488, 1328), (468, 1325)], 4, 6); plaatje(g, (461, 1298, 468, 1324), 18, 2); [bus_15(g, x, y, 4.6, 8) for x, y in ((481.4, 1305.4), (480.6, 1319.6))]; g.vlak((468, 1302.6, 474, 1316), 13, 0, STAAL); g.vlak((474, 1306, 477, 1312.6), 12, 0, STAAL); door_49(g, (417, 1306.4, 461, 1312), a+1, 8)


def fig_3d(g):
    k = .13; f = lambda x, y: y+k*(x-91); L = lambda x0, x1, y0, y1: [(x0, f(x0, y0)), (x1, f(x1, y0)), (x1, f(x1, y1)), (x0, f(x0, y1))]; a, b = 18, -40
    g.vlak([(93, 1398), (150, 1405.4), (150, 1416), (90.6, 1409), (92, 1403)], a-5, 40, STAAL); g.vlak([(152, 1405.8), (196, 1411.6), (197, 1420), (196, 1428), (152, 1421)], a-5, 40, STAAL); g.vlak([(90.6, 1409), (150, 1416.6), (150, 1422), (90, 1414)], a, 40, GLAS); g.vlak([(126, 1418.4), (196, 1428), (197, 1434.6), (126, 1424.6)], a+1, 40, GLAS); g.vlak([(90, 1414), (126, 1419), (126, 1424.6), (197, 1434.6), (198, 1438), (90, 1423.6)], a-3, 38, STAAL)
    plaatje(g, [(152, 1406.4), (168, 1408.6), (166, 1423.4), (150.6, 1421)], 3, a-3); bus_15(g, 158.6, 1416, 4, a-1.5); bol_15(g, 137, 1412.6, 2.6, a-5)
    door_49(g, [(130, 1430), (137, 1430.6), (156, 1433), (157, 1435), (151, 1437.6), (147, 1435.4), (143, 1436), (138, 1449), (133, 1448.4), (131.6, 1445), (117, 1445.4), (121, 1441.6), (127, 1441.6), (130, 1439)], a-4, b); klink_15(g, 148, 1436, 4.6, a-10, 187); klink_15(g, 126, 1452.6, 4.6, a-10, 187)
    plaatje(g, [(90, 1443), (195.6, 1457), (195.6, 1462), (90, 1448)], 24, 2); plaatje(g, [(90, 1448), (195.6, 1462), (195, 1470), (197, 1478), (197.6, 1490), (90.6, 1474), (89, 1462), (88, 1456)], 4, 2)


def fig_3e(g, dx=0):
    c = 272.6+dx; a, b = 18, -40; P = lambda L: [(c+x, y) for x, y in L]
    for m in (-1, 1): Q = lambda L: [(c+m*x, y) for x, y in L]; g.vlak(Q([(8, 1418), (44, 1418), (43, 1421), (43.6, 1424.6), (7, 1424.6)]), a, 40, GLAS); g.vlak(Q([(6, 1424.6), (43.6, 1424.6), (42, 1428.6), (6, 1428.6)]), a-3, 38, STAAL); g.vlak(Q([(16, 1428.6), (42, 1428.6), (43, 1436), (41.6, 1441), (42, 1448.6), (16, 1448.6)]), 4, 0, STAAL); bus_15(g, c+m*9.4, 1434.6, 3.6, 9); klink_15(g, c+m*10.4, 1443.6, 4.6, a-7); klink_15(g, c+m*10.4, 1451.4, 4.6, a-7, 180)
    door_49(g, P([(0, 1403.6), (1.6, 1405), (7.6, 1416), (8.4, 1418), (4.6, 1417.6), (4.6, 1425), (9, 1428.6), (-9, 1428.6), (-4.6, 1425), (-4.6, 1417.6), (-8.4, 1418), (-7.6, 1416), (-1.6, 1405)]), a+2, b); [door_49(g, box(c+m*3.1-1.1, 1417, c+m*3.1+1.1, 1424), a+2.4, b, MORTEL) for m in (-1, 1)]; g.vlak(P([(-17, 1428.6), (17, 1428.6), (17, 1443.6), (-17, 1443.6)]), 9, 0, STAAL); g.vlak(P([(-17, 1443.6), (17, 1443.6), (17, 1448), (-17, 1448)]), 14, 14, STAAL)
    door_49(g, P([(-17, 1448), (17, 1448), (16, 1452), (6, 1454), (3.4, 1457), (3, 1476), (2, 1480), (-2, 1480), (-3, 1476), (-3.4, 1457), (-6, 1454), (-16, 1452)]), a, b)


def fig_3f(g):
    a, b = 18, -42; g.vlak([(493, 1408), (566, 1418.4), (563.4, 1434), (493, 1424)], a-5, 40, STAAL); g.vlak([(494, 1424), (563, 1434), (563, 1440.4), (492, 1431)], a, 40, GLAS); g.vlak([(492, 1431), (587, 1444), (587, 1447.6), (492, 1434.6)], a-3, 38, STAAL)
    door_49(g, Polygon([(562, 1433), (595, 1437.6), (596, 1441), (595.6, 1459), (617, 1459.6), (617, 1463.6), (588, 1463.6), (588, 1446), (586, 1443), (562, 1440)]), a, b); door_49(g, lijf_49(vloei([(615, 1461), (619, 1457), (622, 1451), (623.6, 1443), (627, 1439), (627.6, 1433)], 5), 3), a, b); [klink_15(g, x, y, 4.8, a-9, t) for x, y, t in ((577, 1435.4, 7), (576, 1444, 187), (588.4, 1454.6, -90), (595.4, 1454.6, 90))]


@blad(B_50, 'Perrondaken', (14, 6), 1562)
def _(b, H):
    g = Gevel(b, H)
    for f in (fig_1a, fig_1plan, fig_1b, fig_1c, fig_1d, fig_1e, fig_2a, fig_2b, fig_2c, fig_2d, fig_3a, fig_3b, fig_3b2, fig_3c, fig_3d, fig_3e, lambda g: fig_3e(g, 104.4), fig_3f): f(g)
